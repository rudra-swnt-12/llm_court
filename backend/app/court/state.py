from typing import NotRequired, TypedDict


class CaseFile(TypedDict):
    original_query: str
    image_url: NotRequired[str | None]
    relevant_context: NotRequired[str]
    visual_analysis: NotRequired[str]
    proposed_solution: NotRequired[str]
    prosecutor_critique: NotRequired[str]
    judge_proposal: NotRequired[str]
    revision_requested: NotRequired[bool]
    revision_count: int
