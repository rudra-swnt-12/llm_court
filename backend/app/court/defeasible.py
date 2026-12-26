"""Finite ambiguity-blocking defeasible logic with team defeat."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class RuleKind(StrEnum):
    STRICT = "strict"
    DEFEASIBLE = "defeasible"
    DEFEATER = "defeater"


class Rule(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    kind: RuleKind
    premises: tuple[str, ...] = ()
    conclusion: str


class Step(BaseModel):
    model_config = ConfigDict(frozen=True)

    tag: str
    literal: str
    rules: tuple[str, ...] = ()


def opposite(literal: str) -> str:
    return literal[1:] if literal.startswith("~") else f"~{literal}"


def prefer(rules: tuple[Rule, ...], pairs: tuple[tuple[str, str], ...]) -> dict[str, set[str]]:
    identifiers = {rule.id for rule in rules}
    if len(identifiers) != len(rules):
        raise ValueError("Duplicate policy rule identifier.")
    superior: dict[str, set[str]] = {identifier: set() for identifier in identifiers}
    for stronger, weaker in pairs:
        if stronger not in superior or weaker not in superior:
            raise ValueError("Rule priority references an unknown rule.")
        superior[stronger].add(weaker)
    for _ in rules:
        for parents in superior.values():
            parents.update(ancestor for parent in tuple(parents) for ancestor in superior[parent])
    if any(identifier in parents for identifier, parents in superior.items()):
        raise ValueError("Cyclic rule priorities.")
    return superior


def evaluate(
    facts: frozenset[str], rules: tuple[Rule, ...], priorities: tuple[tuple[str, str], ...] = (),
) -> tuple[Step, ...]:
    if len(rules) > 64 or len(facts) > 128 or any(len(rule.premises) > 12 for rule in rules):
        raise ValueError("Rule evaluation exceeds the bounded policy envelope.")
    superior = prefer(rules, priorities)
    atoms = facts | {literal for rule in rules for literal in (*rule.premises, rule.conclusion)}
    atoms |= {opposite(literal) for literal in atoms}
    if len(atoms) > 256 or any(opposite(literal) in facts for literal in facts):
        raise ValueError("Inconsistent facts or unbounded policy vocabulary.")
    strict = {atom: tuple(r for r in rules if r.conclusion == atom and r.kind is RuleKind.STRICT) for atom in atoms}
    all_rules = {atom: tuple(r for r in rules if r.conclusion == atom) for atom in atoms}
    supporters = {atom: tuple(r for r in all_rules[atom] if r.kind is not RuleKind.DEFEATER) for atom in atoms}
    known: dict[str, set[str]] = {tag: set() for tag in ("+D", "-D", "+d", "-d")}
    reasoning: list[Step] = []

    def add(tag: str, atom: str, witnesses: tuple[Rule, ...] = ()) -> None:
        if atom not in known[tag]:
            known[tag].add(atom)
            reasoning.append(Step(tag=tag, literal=atom, rules=tuple(r.id for r in witnesses)))

    # Monotone proof tags over a finite literal vocabulary always stabilize.
    while True:
        before = len(reasoning)
        for atom in sorted(atoms):
            opposing = opposite(atom)
            definite = tuple(r for r in strict[atom] if set(r.premises) <= known["+D"])
            if atom in facts or definite:
                add("+D", atom, definite)
            if atom not in facts and all(set(r.premises) & known["-D"] for r in strict[atom]):
                add("-D", atom, strict[atom])

            applicable = tuple(r for r in supporters[atom] if set(r.premises) <= known["+d"])
            attacks = tuple(r for r in all_rules[opposing] if not set(r.premises) & known["-d"])
            if atom in known["+D"]:
                add("+d", atom, definite)
            elif (
                opposing in known["-D"] and applicable
                and all(any(a.id in superior[p.id] for p in applicable) for a in attacks)
            ):
                add("+d", atom, applicable)

            undefeated = tuple(a for a in attacks if set(a.premises) <= known["+d"] and all(
                set(s.premises) & known["-d"] or a.id not in superior[s.id] for s in supporters[atom]
            ))
            if atom in known["-D"] and (
                all(set(s.premises) & known["-d"] for s in supporters[atom])
                or opposing in known["+D"] or undefeated
            ):
                add("-d", atom, undefeated or supporters[atom])
        if len(reasoning) == before:
            return tuple(reasoning)
