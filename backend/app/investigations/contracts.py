from enum import StrEnum
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.verification.boundary import (
    BOUNDARY_POLICY,
    MAX_CASES,
    MAX_SOURCE_BYTES,
    BoundaryCriterion,
)
from app.verification.repository import safe_archive_path


class Mode(StrEnum):
    GENERATE = "GENERATE"
    AUDIT = "AUDIT"
    REPAIR = "REPAIR"
    COMPARE = "COMPARE"
    POLICY_REVIEW = "POLICY_REVIEW"


class TrialProfile(StrEnum):
    SUMMARY = "summary"
    STANDARD = "standard"
    HIGH_COURT = "high_court"
    CUSTOM = "custom"


class State(StrEnum):
    AWAITING_CONFIRMATION = "awaiting_confirmation"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class InvestigationRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    mode: Mode
    criterion: BoundaryCriterion
    additional_criteria: tuple[BoundaryCriterion, ...] = Field(default=(), max_length=3)
    candidates: tuple[str, ...] = Field(default=(), max_length=4)
    policy_version: str | None = None
    source_path: str | None = None
    legacy_case_id: int | None = Field(default=None, ge=1)
    offline_deliberation: bool = False
    trial_profile: TrialProfile = TrialProfile.SUMMARY
    advisory_call_cap: int | None = Field(default=None, ge=0, le=6)
    verifier_profile: Literal["comparison", "predicate", "predicate_membership", "predicate_literal_match", "predicate_locals"] = "comparison"

    @field_validator("source_path")
    @classmethod
    def validate_source_path(cls, value: str | None) -> str | None:
        return str(safe_archive_path(value)) if value is not None else None

    @model_validator(mode="after")
    def check_scope(self):
        count = len(self.candidates)
        criteria = (self.criterion, *self.additional_criteria)
        if any(not 0 <= item.last_input - item.first_input < MAX_CASES for item in criteria):
            raise ValueError("Declare an integer input range of 1–128 values per criterion.")
        if len(set(criteria)) != len(criteria):
            raise ValueError("Acceptance criteria must be distinct.")
        if self.additional_criteria and (
            self.mode is Mode.POLICY_REVIEW or any(item.function != self.criterion.function for item in criteria)
        ):
            raise ValueError("Multiple functional criteria must test the same named function.")
        if (self.trial_profile is TrialProfile.CUSTOM) != (self.advisory_call_cap is not None):
            raise ValueError("Custom trials require an explicit advisory call cap from 0 to 6.")
        if self.verifier_profile != "comparison" and self.mode is Mode.POLICY_REVIEW:
            raise ValueError("Policy Review uses the comparison-shape verifier.")
        if self.offline_deliberation and self.mode is Mode.POLICY_REVIEW:
            raise ValueError("Offline deliberation currently assesses functional criteria only.")
        if self.legacy_case_id is not None and self.mode not in (Mode.AUDIT, Mode.REPAIR):
            raise ValueError("Legacy advice may be attached to one Audit or Repair candidate.")
        if self.source_path is not None and self.mode is Mode.GENERATE:
            raise ValueError("Generated candidates do not have a repository source path.")
        if self.mode is Mode.GENERATE and count:
            raise ValueError("Generate takes a criterion without existing source.")
        if self.mode in (Mode.AUDIT, Mode.REPAIR, Mode.POLICY_REVIEW) and count != 1:
            raise ValueError("The selected investigation requires one candidate.")
        if self.mode is Mode.COMPARE and count < 2:
            raise ValueError("Compare requires at least two candidates.")
        if self.mode is Mode.POLICY_REVIEW and self.policy_version != BOUNDARY_POLICY:
            raise ValueError("Select the supported boundary-function/v1 policy.")
        if self.mode is not Mode.POLICY_REVIEW and self.policy_version is not None:
            raise ValueError("Policy selection applies to Policy Review.")
        if not 0 <= self.criterion.last_input - self.criterion.first_input < MAX_CASES:
            raise ValueError(f"Declare an integer input range of 1–{MAX_CASES} values.")
        if any(not code.strip() or len(code.encode("utf-8")) > MAX_SOURCE_BYTES for code in self.candidates):
            raise ValueError(f"Each candidate must contain 1–{MAX_SOURCE_BYTES} bytes of Python source.")
        return self


class AppealRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    category: Literal["corrected_criterion", "evidence_review", "objection_review"] = "corrected_criterion"
    inclusive_upper: int | None = Field(default=None, ge=-1_000_000, le=1_000_000)
    criterion_number: int = Field(default=1, ge=1, le=4)
    target_id: str | None = Field(default=None, min_length=1, max_length=180)
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]

    @model_validator(mode="after")
    def validate_category(self):
        if self.category == "corrected_criterion":
            if self.inclusive_upper is None or self.target_id is not None:
                raise ValueError("A corrected-criterion appeal requires a new cutoff.")
        elif self.target_id is None or self.inclusive_upper is not None or self.criterion_number != 1:
            raise ValueError("A review appeal refers to a single retained item and preserves all criteria.")
        return self


class TrialAction(StrEnum):
    PAUSE = "pause"
    RESUME = "resume"
    CANCEL = "cancel"


class TrialControl(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: TrialAction


def request_from_snapshot(payload: dict) -> InvestigationRequest:
    return InvestigationRequest.model_validate({
        key: value for key, value in payload.items() if key not in {"appeal", "legacy_advice"}
    })
