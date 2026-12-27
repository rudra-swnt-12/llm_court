"""Closed-form certificate for the explicitly supported integer comparison."""

import ast

from pydantic import BaseModel, ConfigDict

from app.verification.boundary import MAX_SOURCE_BYTES, BoundaryCriterion, comparison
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
