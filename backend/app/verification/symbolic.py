"""Closed-form certificate for the explicitly supported integer comparison."""

import ast
from hashlib import sha256

from pydantic import BaseModel, ConfigDict

from app.verification.boundary import (
    MAX_SOURCE_BYTES,
    BoundaryCriterion,
    Verification,
    comparison,
)
from app.verification.locals_profile import TOOL, function_body
from app.verification.parsing import parse_source


class BoundaryCertificate(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: str
    property: str = "integer boundary equivalence over the confirmed closed interval"
    checked_range: tuple[int, int]
    expected_last_true: int | None = None
    observed_last_true: int | None = None
    counterexample: int | None = None


def prove_boundary(source: str, criterion: BoundaryCriterion) -> BoundaryCertificate:
    domain = (criterion.first_input, criterion.last_input)
    unsupported = BoundaryCertificate(status="UNSUPPORTED", checked_range=domain)
    if len(source.encode()) > MAX_SOURCE_BYTES or domain[0] > domain[1]:
        return unsupported
    try:
        expression = comparison(parse_source(source), criterion.function)
    except (SyntaxError, ValueError, RecursionError):
        return unsupported
    if expression is None:
        return unsupported
    operation, constant = expression
    cutoff = constant - isinstance(operation.ops[0], ast.Lt)
    expected = min(domain[1], max(domain[0] - 1, criterion.inclusive_upper))
    observed = min(domain[1], max(domain[0] - 1, cutoff))
    witness = min(expected, observed) + 1 if expected != observed else None
    return BoundaryCertificate(
        status="REFUTED" if witness is not None else "PROVED", checked_range=domain,
        expected_last_true=expected, observed_last_true=observed, counterexample=witness,
    )


def prove_affine_locals(
    source: str, criterion: BoundaryCriterion, report: Verification,
) -> BoundaryCertificate:
    """Check a positive-slope cutoff algebraically, then cross-check all retained observations."""
    domain = (criterion.first_input, criterion.last_input)
    unsupported = BoundaryCertificate(status="UNSUPPORTED", checked_range=domain)
    try:
        parameter, statements = function_body(source, criterion.function)
        names = {parameter: (1, 0)}
        for node in statements[:-1]:
            if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                return unsupported
            target = node.targets[0].id
            if target in names:
                return unsupported
            names[target] = affine(node.value, names)
        final = statements[-1]
        if (not isinstance(final, ast.Return) or not isinstance(final.value, ast.Compare)
                or len(final.value.ops) != 1 or not isinstance(final.value.ops[0], (ast.Lt, ast.LtE))):
            return unsupported
        expression = final.value
        a, b = affine(expression.left, names)
        c, d = affine(expression.comparators[0], names)
        if a <= c:
            return unsupported
        cutoff = (d - b - isinstance(expression.ops[0], ast.Lt)) // (a - c)
    except (ValueError, SyntaxError, RecursionError, IndexError):
        return unsupported

    primary = next((gate for gate in report.gates if gate.id == "boundary"), None)
    rows = next((item.observations for item in report.evidence if primary and item.id in primary.evidence_ids
                 and item.tool == TOOL and item.revision_id == report.revision_id
                 and item.content_hash == report.content_hash == sha256(source.encode()).hexdigest()), ())
    if (tuple(row.input for row in rows) != tuple(range(domain[0], domain[1] + 1))
            or any(row.expected != (row.input <= criterion.inclusive_upper)
                   or row.observed != (row.input <= cutoff) for row in rows) or not rows):
        return unsupported
    expected = min(domain[1], max(domain[0] - 1, criterion.inclusive_upper))
    observed = min(domain[1], max(domain[0] - 1, cutoff))
    witness = min(expected, observed) + 1 if expected != observed else None
    return BoundaryCertificate(
        status="REFUTED" if witness is not None else "PROVED", checked_range=domain,
        expected_last_true=expected, observed_last_true=observed, counterexample=witness,
    )


def affine(node: ast.expr, names: dict[str, tuple[int, int]]) -> tuple[int, int]:
    match node:
        case ast.Constant(value=int() as literal) if type(literal) is int:
            return 0, literal
        case ast.Name(id=name) if name in names:
            return names[name]
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            a, b = affine(operand, names)
            return -a, -b
        case ast.BinOp(left=left, op=ast.Add() | ast.Sub() as operation, right=right):
            a, b = affine(left, names)
            c, d = affine(right, names)
            return (a + c, b + d) if isinstance(operation, ast.Add) else (a - c, b - d)
        case _:
            raise ValueError("Expression outside affine fragment.")
