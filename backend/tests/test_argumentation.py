import pytest

from app.court.argumentation import Argument, ArgumentLabel, Rebuttal, grounded_labels
from app.verification.record_demo import build_recording


def argument(identifier: str) -> Argument:
    return Argument(id=identifier, claim=identifier, evidence_ids=(), evidence_rank=3)


def attack(source: str, target: str) -> Rebuttal:
    return Rebuttal(source=source, target=target)


def test_grounded_extension_reinstatement_and_cycles():
    arguments = tuple(argument(identifier) for identifier in ('a', 'b', 'c'))
    edges = (attack('a', 'b'), attack('b', 'c'))
    labels = {'a': ArgumentLabel.IN, 'b': ArgumentLabel.OUT, 'c': ArgumentLabel.IN}
    assert grounded_labels(arguments, edges) == labels
    assert grounded_labels(arguments[::-1], edges[::-1]) == labels
    undecided = dict.fromkeys(('a', 'b', 'c'), ArgumentLabel.UNDECIDED)
    assert grounded_labels(arguments, (*edges, attack('c', 'a'))) == undecided
    assert grounded_labels((), ()) == {}


def test_unresolvable_edges_are_rejected():
    with pytest.raises(ValueError, match='unknown argument'):
        grounded_labels((argument('a'),), (attack('a', 'b'),))


def test_simulated_majority_is_defeated_by_relevant_evidence():
    original = build_recording()["revisions"][0]
    arguments = {item["id"]: item for item in original["provenance"]["arguments"]}
    assert arguments["REV-001:jury:claim"]["label"] is ArgumentLabel.OUT
    assert arguments["REV-001:boundary:claim"]["label"] is ArgumentLabel.IN
