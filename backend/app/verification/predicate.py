"""A finite-domain interpreter for explicitly supported pure Boolean predicates."""

import ast
import operator
from collections.abc import Callable

from app.court.verdict import GateStatus, adjudicate
from app.verification.boundary import (
    MAX_CASES,
    BoundaryCriterion,
    Evidence,
    Observation,
    Verification,
    verify_boundary,
)
from app.verification.locals_profile import PROFILE, verify_locals
from app.verification.parsing import parse_source

type Integer = Callable[[int], int]
type Predicate = Callable[[int], bool]
COMPARISONS = {
    ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
    ast.Eq: operator.eq, ast.NotEq: operator.ne,
}


class UnsupportedPredicate(ValueError):
    pass


def integer(expression: ast.AST, parameter: str) -> Integer:
    match expression:
        case ast.Name(id=name) if name == parameter:
            return lambda value: value
        case ast.Constant(value=int() as literal) if type(literal) is int and abs(literal) <= 1_000_000:
            return lambda _value: literal
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            evaluate = integer(operand, parameter)
            return lambda value: -evaluate(value)
        case ast.BinOp(left=left_node, op=ast.Add() | ast.Sub() as operation, right=right_node):
            left, right = integer(left_node, parameter), integer(right_node, parameter)
            if isinstance(operation, ast.Add):
                return lambda value: left(value) + right(value)
            return lambda value: left(value) - right(value)
        case _:
            raise UnsupportedPredicate


def predicate(expression: ast.AST, parameter: str, allow_membership: bool) -> Predicate:
    match expression:
        case ast.Compare(left=left, ops=[ast.In() | ast.NotIn() as operation],
                         comparators=[ast.Tuple(elts=items) | ast.List(elts=items)]) if allow_membership:
            if len(items) > MAX_CASES:
                raise UnsupportedPredicate
            literals = []
            for item in items:
                if any(isinstance(node, ast.Name) for node in ast.walk(item)):
                    raise UnsupportedPredicate
                literals.append(integer(item, parameter)(0))
            member = integer(left, parameter)
            expected = isinstance(operation, ast.In)
            return lambda value: (member(value) in literals) == expected
        case ast.Compare(left=left, ops=operations, comparators=rest) if all(type(op) in COMPARISONS for op in operations):
            operands = tuple(integer(item, parameter) for item in (left, *rest))
            pairs = tuple(zip(operands[:-1], (COMPARISONS[type(op)] for op in operations), operands[1:], strict=True))
            return lambda value: all(compare(a(value), b(value)) for a, compare, b in pairs)
        case ast.IfExp(test=condition, body=when_true, orelse=when_false):
            test, yes, no = predicate(condition, parameter, allow_membership), predicate(when_true, parameter, allow_membership), predicate(when_false, parameter, allow_membership)
            return lambda value: yes(value) if test(value) else no(value)
        case ast.Constant(value=bool() as literal):
            return lambda _value: literal
        case ast.UnaryOp(op=ast.Not(), operand=operand):
            evaluate = predicate(operand, parameter, allow_membership)
            return lambda value: not evaluate(value)
        case ast.BoolOp(op=ast.And() | ast.Or() as logic, values=values):
            operands = tuple(predicate(value, parameter, allow_membership) for value in values)
            if isinstance(logic, ast.And):
                return lambda value: all(operand(value) for operand in operands)
            return lambda value: any(operand(value) for operand in operands)
        case _:
            raise UnsupportedPredicate


def pattern_literals(pattern: ast.pattern) -> tuple[int, ...]:
    match pattern:
        case ast.MatchOr(patterns=parts):
            return tuple(value for part in parts for value in pattern_literals(part))
        case ast.MatchValue(value=ast.Constant(value=int() as value)) if type(value) is int and abs(value) <= 1_000_000:
            return (value,)
        case ast.MatchValue(value=ast.UnaryOp(op=ast.USub(), operand=ast.Constant(value=int() as value))) if type(value) is int and abs(value) <= 1_000_000:
            return (-value,)
        case _:
            raise UnsupportedPredicate


def match_statements(cases: list[ast.match_case], parameter: str, allow_membership: bool) -> Predicate:
    default = cases[-1]
    if (not isinstance(default.pattern, ast.MatchAs) or default.pattern.pattern is not None
            or default.pattern.name is not None or any(case.guard is not None for case in cases)):
        raise UnsupportedPredicate
    fallback = return_statements(default.body, parameter, allow_membership, allow_match=True)
    choices: dict[int, Predicate] = {}
    for case in cases[:-1]:
        evaluate = return_statements(case.body, parameter, allow_membership, allow_match=True)
        for value in pattern_literals(case.pattern):
            choices.setdefault(value, evaluate)
    return lambda value: choices.get(value, fallback)(value)


def return_statements(body: list[ast.stmt], parameter: str, allow_membership: bool, allow_match: bool) -> Predicate:
    match body:
        case [ast.Return(value=expression)] if expression is not None:
            return predicate(expression, parameter, allow_membership)
        case [ast.If(test=condition, body=when_true, orelse=otherwise), *remaining]:
            if otherwise and remaining:
                raise UnsupportedPredicate
            test = predicate(condition, parameter, allow_membership)
            yes = return_statements(when_true, parameter, allow_membership, allow_match)
            no = return_statements(otherwise or remaining, parameter, allow_membership, allow_match)
            return lambda value: yes(value) if test(value) else no(value)
        case [ast.Match(subject=ast.Name(id=name), cases=cases)] if allow_match and name == parameter:
            return match_statements(cases, parameter, allow_membership)
        case _:
            raise UnsupportedPredicate


def interpret(source: str, function: str, allow_membership: bool, allow_match: bool) -> Predicate:
    tree = parse_source(source)
    if sum(1 for _ in ast.walk(tree)) > 96:
        raise UnsupportedPredicate
    match tree.body:
        case [ast.FunctionDef(name=name, decorator_list=[], returns=None, type_params=[],
                              args=ast.arguments(posonlyargs=[], args=[ast.arg(arg=arg, annotation=None)],
                                                 vararg=None, kwonlyargs=[], kwarg=None, defaults=[]),
                              body=body)] if name == function:
            if (
                body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                body = body[1:]
            return return_statements(body, arg, allow_membership, allow_match)
        case _:
            raise UnsupportedPredicate


def verify_predicate(
    source: str, revision_id: str, criterion: BoundaryCriterion, *, allow_membership: bool = False, allow_match: bool = False,
) -> Verification:
    baseline = verify_boundary(source, revision_id, criterion)
    syntax, boundary = baseline.gates
    if syntax.status is not GateStatus.PASS or boundary.status is not GateStatus.UNKNOWN:
        return baseline
    if not 0 <= criterion.last_input - criterion.first_input < MAX_CASES:
        return baseline
    try:
        evaluate = interpret(source, criterion.function, allow_membership, allow_match)
    except (ValueError, RecursionError):
        return baseline

    observations = tuple(Observation(
        input=value, expected=value <= criterion.inclusive_upper, observed=evaluate(value),
    ) for value in range(criterion.first_input, criterion.last_input + 1))
    failures = sum(row.expected != row.observed for row in observations)
    version = 3 if allow_match else 2 if allow_membership else 1
    evidence = Evidence(
        id=f"{revision_id}:predicate", revision_id=baseline.revision_id, content_hash=baseline.content_hash,
        tool=f"python-ast-predicate/v{version}", summary=f"{failures} mismatches over {len(observations)} confirmed inputs.",
        observations=observations,
    )
    gates = (syntax, boundary.model_copy(update={
        "status": GateStatus.FAIL if failures else GateStatus.PASS, "evidence_ids": (evidence.id,),
    }))
    return baseline.model_copy(update={
        "gates": gates, "evidence": (*baseline.evidence, evidence), "outcome": adjudicate(gates),
    })


def verify_profile(source: str, revision_id: str, criterion: BoundaryCriterion, profile: str) -> Verification:
    if profile == PROFILE:
        return verify_locals(source, revision_id, criterion)
    if profile in {"predicate", "predicate_membership", "predicate_literal_match"}:
        return verify_predicate(source, revision_id, criterion,
                                allow_membership=profile != "predicate", allow_match=profile == "predicate_literal_match")
    return verify_boundary(source, revision_id, criterion)
