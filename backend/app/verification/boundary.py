"""Interpret a deliberately small subset of Python ASTs without executing source."""

import ast
import keyword
from hashlib import sha256

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.court.verdict import Gate, GateStatus, Outcome, adjudicate
from app.verification.parsing import MAX_SOURCE_BYTES, parse_source

MAX_CASES = 128
BOUNDARY_POLICY = "boundary-function/v1"


class BoundaryCriterion(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    function: str = Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")
    first_input: int = Field(ge=-1_000_000, le=1_000_000)
    last_input: int = Field(ge=-1_000_000, le=1_000_000)
    inclusive_upper: int = Field(ge=-1_000_000, le=1_000_000)

    @field_validator("function")
    @classmethod
    def validate_function_name(cls, value: str) -> str:
        if keyword.iskeyword(value):
            raise ValueError("Use a Python identifier that is not a keyword.")
        return value


class Observation(BaseModel):
    model_config = ConfigDict(frozen=True)

    input: int
    expected: bool
    observed: bool


class Evidence(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    revision_id: str
    content_hash: str
    tool: str = "python-ast-boundary/v1"
    source_line: int | None = None
    summary: str
    observations: tuple[Observation, ...] = ()


class Verification(BaseModel):
    model_config = ConfigDict(frozen=True)

    revision_id: str
    content_hash: str
    gates: tuple[Gate, ...]
    evidence: tuple[Evidence, ...]
    outcome: Outcome


def comparison(tree: ast.Module, name: str) -> tuple[ast.Compare, int] | None:
    match tree.body:
        case [ast.FunctionDef(name=fn, decorator_list=[], type_params=[], returns=None,
                              args=ast.arguments(posonlyargs=[], args=[ast.arg(arg=param, annotation=None)],
                                                 vararg=None, kwonlyargs=[], kwarg=None, defaults=[]),
                              body=[ast.Return(value=ast.Compare(
                                  left=ast.Name(id=operand), ops=[ast.Lt() | ast.LtE()],
                                  comparators=[ast.Constant(value=int() as limit)]
                              ) as expression)])] if fn == name and param == operand and type(limit) is int:
            return expression, limit
        case _:
            return None


def verify_boundary(
    source: str, revision_id: str, criterion: BoundaryCriterion, *, policy_review: bool = False,
) -> Verification:
    encoded = source.encode("utf-8")
    digest = sha256(encoded).hexdigest()
    evidence: list[Evidence] = []

    def record(suffix: str, summary: str, line: int | None = None, observations=()) -> str:
        item = Evidence(
            id=f"{revision_id}:{suffix}", revision_id=revision_id, content_hash=digest,
            summary=summary, source_line=line, observations=observations,
        )
        evidence.append(item)
        return item.id

    syntax = Gate(id="syntax", label="Python syntax", status=GateStatus.UNKNOWN)
    behavior = Gate(id="boundary", label="Declared integer boundary", status=GateStatus.UNKNOWN)
    if policy_review:
        behavior = Gate(id=BOUNDARY_POLICY, label="Single side-effect-free comparison", status=GateStatus.UNKNOWN)
    if not source.strip():
        evidence_id = record("empty", "The candidate contains no source.")
        syntax = Gate(id=syntax.id, label=syntax.label, status=GateStatus.FAIL, evidence_ids=(evidence_id,))
    elif len(encoded) <= MAX_SOURCE_BYTES:
        try:
            tree = parse_source(source)
            compile(tree, "<candidate>", "exec")
        except SyntaxError as error:
            evidence_id = record("syntax", "Python rejected the source.", error.lineno)
            syntax = Gate(id=syntax.id, label=syntax.label, status=GateStatus.FAIL, evidence_ids=(evidence_id,))
        except (ValueError, RecursionError, OverflowError):
            record("syntax-limit", "Source exceeded parser limits.")
        else:
            evidence_id = record("syntax", "Python accepted the source without executing it.")
            syntax = Gate(id=syntax.id, label=syntax.label, status=GateStatus.PASS, evidence_ids=(evidence_id,))
            matched = comparison(tree, criterion.function)
            size = criterion.last_input - criterion.first_input + 1
            if policy_review:
                verified = matched is not None
                evidence_id = record(
                    "policy-shape", "The AST matches the required pure comparison."
                    if verified else "The AST has a shape forbidden by the selected policy.",
                    matched[0].lineno if matched else None,
                )
                behavior = Gate(
                    id=behavior.id, label=behavior.label, status=GateStatus.PASS if verified else GateStatus.FAIL,
                    evidence_ids=(evidence_id,),
                )
            elif matched is not None and 0 < size <= MAX_CASES:
                expression, limit = matched
                inclusive = isinstance(expression.ops[0], ast.LtE)
                observations = tuple(
                    Observation(
                        input=value,
                        expected=value <= criterion.inclusive_upper,
                        observed=value <= limit if inclusive else value < limit,
                    )
                    for value in range(criterion.first_input, criterion.last_input + 1)
                )
                failures = sum(item.expected != item.observed for item in observations)
                mismatch = "mismatch" if failures == 1 else "mismatches"
                description = f"{failures} {mismatch} across {size} declared inputs."
                evidence_id = record("boundary", description, expression.lineno, observations)
                behavior = Gate(
                    id=behavior.id, label=behavior.label, status=GateStatus.FAIL if failures else GateStatus.PASS,
                    evidence_ids=(evidence_id,),
                )
            else:
                record("boundary-limit", "The source shape or declared domain is outside the supported verification scope.")
    else:
        record("source-limit", "Source exceeds the verifier size limit.")

    gates = (syntax, behavior)
    return Verification(
        revision_id=revision_id, content_hash=digest, gates=gates,
        evidence=tuple(evidence), outcome=adjudicate(gates),
    )


def propose_boundary_repair(source: str, criterion: BoundaryCriterion, original: Verification) -> str | None:
    """Make an evidence-directed edit to the recognized comparison expression."""
    if original.outcome is not Outcome.REVISION_REQUIRED or not any(
        item.expected != item.observed for evidence in original.evidence for item in evidence.observations
    ):
        return None
    if original.content_hash != sha256(source.encode("utf-8")).hexdigest():
        return None
    matched = comparison(parse_source(source), criterion.function)
    if matched is None:
        return None
    expression = matched[0]
    if expression.end_lineno != expression.lineno or expression.end_col_offset is None:
        return None
    lines = source.encode("utf-8").splitlines(keepends=True)
    row = expression.lineno - 1
    operand = ast.unparse(expression.left)
    replacement = f"{operand} <= {criterion.inclusive_upper}".encode()
    lines[row] = lines[row][:expression.col_offset] + replacement + lines[row][expression.end_col_offset:]
    return b"".join(lines).decode("utf-8")
