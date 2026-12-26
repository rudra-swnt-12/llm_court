"""Public trial event contract shared by recorded replay and live projections."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TrialEvent(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    event_id: str
    case_id: str
    sequence: int = Field(ge=1)
    type: str
    summary: str
    synthetic: bool
    schema_version: Literal[1] = 1
    timestamp: int | None = None
    revision_id: str | None = None
    detail: str | None = None
