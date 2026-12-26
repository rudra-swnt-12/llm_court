from enum import StrEnum


class ExecutionStatus(StrEnum):
    RUNNING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


def finish_execution(current: str | None, target: ExecutionStatus) -> ExecutionStatus:
    if current != ExecutionStatus.RUNNING or target not in (ExecutionStatus.COMPLETED, ExecutionStatus.FAILED):
        raise ValueError("Invalid execution transition")
    return target
