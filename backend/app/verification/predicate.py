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


def predicate(expression: ast.AST, parameter: str) -> Predicate:
    match expression:
        case ast.Compare(left=left_node, ops=[operation], comparators=[right_node]) if type(operation) in COMPARISONS:
            left, right = integer(left_node, parameter), integer(right_node, parameter)
            compare = COMPARISONS[type(operation)]
            return lambda value: compare(left(value), right(value))
        case ast.UnaryOp(op=ast.Not(), operand=operand):
            evaluate = predicate(operand, parameter)
            return lambda value: not evaluate(value)
        case ast.BoolOp(op=ast.And() | ast.Or() as logic, values=values):
            operands = tuple(predicate(value, parameter) for value in values)
            if isinstance(logic, ast.And):
                return lambda value: all(operand(value) for operand in operands)
            return lambda value: any(operand(value) for operand in operands)
        case _:
            raise UnsupportedPredicate


def interpret(source: str, function: str) -> Predicate:
    tree = ast.parse(source)
    if sum(1 for _ in ast.walk(tree)) > 96:
        raise UnsupportedPredicate
    match tree.body:
        case [ast.FunctionDef(name=name, decorator_list=[], returns=None, type_params=[],
                              args=ast.arguments(posonlyargs=[], args=[ast.arg(arg=arg, annotation=None)],
                                                 vararg=None, kwonlyargs=[], kwarg=None, defaults=[]),
                              body=[ast.Return(value=expression)])] if name == function and expression is not None:
            return predicate(expression, arg)
        case _:
            raise UnsupportedPredicate


def verify_predicate(source: str, revision_id: str, criterion: BoundaryCriterion) -> Verification:
    baseline = verify_boundary(source, revision_id, criterion)
    syntax, boundary = baseline.gates
    if syntax.status is not GateStatus.PASS or boundary.status is not GateStatus.UNKNOWN:
        return baseline
    if not 0 <= criterion.last_input - criterion.first_input < MAX_CASES:
        return baseline
    try:
        evaluate = interpret(source, criterion.function)
    except (UnsupportedPredicate, RecursionError):
        return baseline

    observations = tuple(Observation(
        input=value, expected=value <= criterion.inclusive_upper, observed=evaluate(value),
    ) for value in range(criterion.first_input, criterion.last_input + 1))
    failures = sum(row.expected != row.observed for row in observations)
    evidence = Evidence(
        id=f"{revision_id}:predicate", revision_id=baseline.revision_id, content_hash=baseline.content_hash,
        tool="python-ast-predicate/v1", summary=f"{failures} mismatches over {len(observations)} confirmed inputs.",
        observations=observations,
    )
    gates = (syntax, boundary.model_copy(update={
        "status": GateStatus.FAIL if failures else GateStatus.PASS, "evidence_ids": (evidence.id,),
    }))
    return baseline.model_copy(update={
        "gates": gates, "evidence": (*baseline.evidence, evidence), "outcome": adjudicate(gates),
    })
