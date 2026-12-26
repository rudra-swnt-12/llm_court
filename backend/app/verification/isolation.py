"""Bounded request/receipt interface for a future approved isolation service."""

from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field


class ExecutionState(StrEnum):
    NOT_RUN = "NOT_RUN"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ExecutionRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    run_id: str
    trial_id: str
    revision_id: str
    content_hash: str
    criterion_digest: str
    timeout_seconds: int = Field(default=2, gt=0, le=10)
    output_bytes: int = Field(default=4096, gt=0, le=32_768)


class ExecutionReceipt(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    request: ExecutionRequest
    state: ExecutionState
    adapter: str
    synthetic: bool
    reason: str


class IsolationAdapter(Protocol):
    def verify(self, request: ExecutionRequest) -> ExecutionReceipt: ...


class DisabledIsolation:
    def verify(self, request: ExecutionRequest) -> ExecutionReceipt:
        return ExecutionReceipt(
            request=request, state=ExecutionState.NOT_RUN, adapter="disabled", synthetic=False,
            reason="No approved runtime isolation service is active.",
        )


class RecordedIsolation:
    """Protocol-only receipts are always synthetic and never authoritative."""

    def __init__(self, receipts: tuple[ExecutionReceipt, ...]):
        self.receipts = {receipt.request.run_id: receipt for receipt in receipts}

    def verify(self, request: ExecutionRequest) -> ExecutionReceipt:
        receipt = self.receipts.get(request.run_id)
        if receipt is None or receipt.request != request:
            return ExecutionReceipt(
                request=request, state=ExecutionState.NOT_RUN, adapter="recording", synthetic=True,
                reason="No receipt matches the bound run, source and criterion.",
            )
        return receipt.model_copy(update={"adapter": "recording", "synthetic": True})
