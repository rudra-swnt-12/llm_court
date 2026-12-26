from typing import Literal

from langgraph.graph import START, StateGraph

from app.court.roles import archivist, investigator, judge, proposer, prosecutor
from app.court.state import CaseFile

MAX_ROUNDS = 3


def route_evidence(state: CaseFile) -> Literal["investigator", "defense"]:
    return "investigator" if state.get("image_url") else "defense"


def route_revision(state: CaseFile) -> Literal["defense", "__end__"]:
    if state.get("revision_requested") and state["revision_count"] < MAX_ROUNDS:
        return "defense"
    return "__end__"


def build_court_graph():
    workflow = StateGraph(CaseFile)
    workflow.add_node("archivist", archivist.recall_precedents)
    workflow.add_node("investigator", investigator.analyze_evidence)
    workflow.add_node("defense", proposer.draft_solution)
    workflow.add_node("prosecution", prosecutor.cross_examine)
    workflow.add_node("bench", judge.issue_verdict)

    workflow.add_edge(START, "archivist")
    workflow.add_conditional_edges("archivist", route_evidence)
    workflow.add_edge("investigator", "defense")
    workflow.add_edge("defense", "prosecution")
    workflow.add_edge("prosecution", "bench")
    workflow.add_conditional_edges("bench", route_revision)
    return workflow.compile()


court_graph = build_court_graph()
