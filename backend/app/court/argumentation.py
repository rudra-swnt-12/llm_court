from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class ArgumentLabel(StrEnum):
    IN = "IN"
    OUT = "OUT"
    UNDECIDED = "UNDECIDED"


class Argument(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    claim: str
    evidence_ids: tuple[str, ...]
    evidence_rank: int


class Rebuttal(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    target: str


def grounded_labels(
    arguments: tuple[Argument, ...], rebuttals: tuple[Rebuttal, ...],
) -> dict[str, ArgumentLabel]:
    """Grounded semantics over rebuttals between arguments for the same revision."""
    if len(arguments) > 256 or len(rebuttals) > 1024:
        raise ValueError("Argument graph exceeds its reasoning envelope.")
    ranks = {argument.id: argument.evidence_rank for argument in arguments}
    if len(ranks) != len(arguments):
        raise ValueError("Duplicate argument identifier")
    incoming: dict[str, set[str]] = {argument_id: set() for argument_id in ranks}
    for rebuttal in rebuttals:
        if rebuttal.source not in ranks or rebuttal.target not in ranks:
            raise ValueError("Rebuttal references an unknown argument")
        if ranks[rebuttal.source] <= ranks[rebuttal.target]:
            incoming[rebuttal.target].add(rebuttal.source)
    accepted: set[str] = set()
    rejected: set[str] = set()
    while True:
        decided = accepted | rejected
        added = {argument for argument, attackers in incoming.items() if argument not in decided and attackers <= rejected}
        if not added:
            break
        accepted.update(added)
        rejected.update(argument for argument, attackers in incoming.items() if attackers & added)
    return {
        argument: ArgumentLabel.IN if argument in accepted else (
            ArgumentLabel.OUT if argument in rejected else ArgumentLabel.UNDECIDED
        )
        for argument in incoming
    }
