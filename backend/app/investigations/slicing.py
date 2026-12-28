"""Bound fresh work per invocation while leaving persisted stage replay free."""

from time import monotonic


class SliceDeferred(RuntimeError):
    def __init__(self, resume_at: int | None = None):
        super().__init__("The investigation will continue in a later invocation.")
        self.resume_at = resume_at


class SliceBudget:
    def __init__(self, nodes: int = 2):
        self.nodes = nodes
        self.provider_available = True
        self.deadline = monotonic() + 20

    def start_node(self) -> None:
        if self.nodes <= 0 or monotonic() >= self.deadline:
            raise SliceDeferred
        self.nodes -= 1

    def start_provider(self) -> None:
        if not self.provider_available or monotonic() >= self.deadline:
            raise SliceDeferred
        self.provider_available = False
