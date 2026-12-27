"""Versioned, typed interpretation of a small loop-free Python grammar."""

import ast
import operator
from collections.abc import Callable
from typing import Literal

from app.court.verdict import GateStatus, adjudicate
from app.verification.boundary import (
    MAX_CASES,
    BoundaryCriterion,
    Evidence,
    Observation,
    Verification,
    verify_boundary,
)
from app.verification.parsing import parse_source

PROFILE = "predicate_locals"
TOOL = "python-ast-locals/v1"
MAX_NODES = 96
MAX_LOWERING_STEPS = 512
MAX_INTEGER = 1_000_000_000
type Kind = Literal["integer", "boolean"]
type Value = int | bool
type Environment = dict[str, Value]
type Expression = tuple[Kind, Callable[[Environment], Value]]
type Program = Callable[[Environment], bool]

OPERATIONS = {
    ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt,
    ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne,
}


class UnsupportedLocals(ValueError):
    pass


def integer(value: Value) -> int:
    if type(value) is not int or abs(value) > MAX_INTEGER:
        raise UnsupportedLocals("Integer type or magnitude limit.")
    return value


def boolean(expression: Expression) -> Callable[[Environment], bool]:
    kind, read = expression
    if kind != "boolean":
        raise UnsupportedLocals("Expected a Boolean expression.")
    return lambda env: read(env) is True


def function_body(source: str, name: str) -> tuple[str, list[ast.stmt]]:
    tree = parse_source(source)
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise UnsupportedLocals("Profile node limit.")
    match tree.body:
        case [ast.FunctionDef(name=actual, decorator_list=[], returns=None, type_params=[],
                              args=ast.arguments(posonlyargs=[], args=[ast.arg(arg=param, annotation=None)],
                                                 vararg=None, kwonlyargs=[], kwarg=None, defaults=[]),
                              body=body)] if actual == name:
            if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                body = body[1:]
            return param, body
        case _:
            raise UnsupportedLocals("Expected one plain function taking one parameter.")


def expression(node: ast.expr, types: dict[str, Kind]) -> Expression:
    match node:
        case ast.Constant(value=bool() as value):
            return "boolean", lambda _: value
        case ast.Constant(value=int() as value):
            bounded = integer(value)
            return "integer", lambda _: bounded
        case ast.Name(id=name) if name in types:
            return types[name], lambda env: env[name]
        case ast.UnaryOp(op=ast.Not(), operand=operand):
            negative = boolean(expression(operand, types))
            return "boolean", lambda env: not negative(env)
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            kind, read = expression(operand, types)
            if kind == "integer":
                return "integer", lambda env: integer(-integer(read(env)))
        case ast.BinOp(op=ast.Add() | ast.Sub() as op, left=left, right=right):
            left_kind, a = expression(left, types)
            right_kind, b = expression(right, types)
            if left_kind == right_kind == "integer":
                operation = operator.add if isinstance(op, ast.Add) else operator.sub
                return "integer", lambda env: integer(operation(integer(a(env)), integer(b(env))))
        case ast.Compare(left=left, ops=ops, comparators=rest) if all(type(op) in OPERATIONS for op in ops):
            operands = [expression(item, types) for item in (left, *rest)]
            if all(kind == "integer" for kind, _ in operands):
                def compare(env: Environment) -> bool:
                    prior = integer(operands[0][1](env))
                    for op, (_, read) in zip(ops, operands[1:], strict=True):
                        current = integer(read(env))
                        if not OPERATIONS[type(op)](prior, current):
                            return False
                        prior = current
                    return True
                return "boolean", compare
        case ast.BoolOp(op=ast.And() | ast.Or() as op, values=values):
            reads = [boolean(expression(value, types)) for value in values]
            combine = all if isinstance(op, ast.And) else any
            return "boolean", lambda env: combine(read(env) for read in reads)
        case ast.IfExp(test=test, body=yes, orelse=no):
            condition = boolean(expression(test, types))
            yes_kind, a = expression(yes, types)
            no_kind, b = expression(no, types)
            if yes_kind == no_kind:
                return yes_kind, lambda env: a(env) if condition(env) else b(env)
    raise UnsupportedLocals("Expression or operand type is outside this profile.")


def lower(source: str, name: str) -> Callable[[int], bool]:
    parameter, body = function_body(source, name)
    remaining = MAX_LOWERING_STEPS

    def block(statements: list[ast.stmt], types: dict[str, Kind]) -> Program:
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise UnsupportedLocals("Branch expansion limit.")
        match statements:
            case [ast.Return(value=value)] if value is not None:
                return boolean(expression(value, types))
            case [ast.Assign(targets=[ast.Name(id=local)], value=value), *rest] if local not in types:
                kind, read = expression(value, types)
                continuation = block(rest, {**types, local: kind})

                def bind(env: Environment) -> bool:
                    env[local] = read(env)
                    return continuation(env)

                return bind
            case [ast.If(test=test, body=yes, orelse=no), *rest]:
                condition = boolean(expression(test, types))
                true_path = block(extend(yes, rest), types)
                false_path = block(extend(no, rest), types)
                return lambda env: true_path(env) if condition(env) else false_path(env)
            case _:
                raise UnsupportedLocals("Expected definite binding and a Boolean return on every path.")

    evaluate = block(body, {parameter: "integer"})
    return lambda value: evaluate({parameter: value})


def extend(branch: list[ast.stmt], continuation: list[ast.stmt]) -> list[ast.stmt]:
    # Preserve legal early returns without analyzing the unreachable continuation.
    return branch if branch and isinstance(branch[-1], ast.Return) else [*branch, *continuation]


def verify_locals(source: str, revision_id: str, criterion: BoundaryCriterion) -> Verification:
    baseline = verify_boundary(source, revision_id, criterion)
    syntax, behavior = baseline.gates
    if syntax.status is not GateStatus.PASS or not 0 <= criterion.last_input - criterion.first_input < MAX_CASES:
        return baseline
    try:
        evaluate = lower(source, criterion.function)
        observations = tuple(
            Observation(input=value, expected=value <= criterion.inclusive_upper, observed=evaluate(value))
            for value in range(criterion.first_input, criterion.last_input + 1)
        )
    except (ValueError, RecursionError):
        gates = syntax, behavior.model_copy(update={"status": GateStatus.UNKNOWN, "evidence_ids": ()})
        return baseline.model_copy(update={"gates": gates, "outcome": adjudicate(gates),
                                           "evidence": tuple(item for item in baseline.evidence
                                                             if item.id not in behavior.evidence_ids)})
    failures = sum(row.expected != row.observed for row in observations)
    evidence = Evidence(
        id=f"{revision_id}:locals", revision_id=revision_id, content_hash=baseline.content_hash, tool=TOOL,
        summary=f"{failures} mismatches over {len(observations)} confirmed inputs.", observations=observations,
    )
    gates = syntax, behavior.model_copy(update={
        "status": GateStatus.FAIL if failures else GateStatus.PASS, "evidence_ids": (evidence.id,),
    })
    return baseline.model_copy(update={"gates": gates, "outcome": adjudicate(gates),
                                       "evidence": (*tuple(item for item in baseline.evidence
                                                           if item.id not in behavior.evidence_ids), evidence)})
