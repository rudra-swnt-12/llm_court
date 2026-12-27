from app.court.lex import COURT, Precedent, context_for, retrieve
from app.investigations.contracts import InvestigationRequest
from app.investigations.service import verify_request
from app.verification.record_demo import CRITERION, REVISIONS


def test_owl_property_chain_and_subsumption_are_used():
    context = context_for("t1", "eligible", 16, 20, 18, policy_only=False)
    assert context.policy_ids == (str(COURT.RequiredBoundaryEvidence),)
    assert {(edge.target, edge.origin) for edge in context.edges} >= {
        (str(COURT.Investigation), "owl-rl"),
        (str(COURT.RequiredBoundaryEvidence), "owl-rl"),
        (str(COURT.FunctionalBoundary), "asserted"),
    }
    result = verify_request(InvestigationRequest(mode="AUDIT", criterion=CRITERION, candidates=(REVISIONS[1][1],)))
    assert result["knowledge"]["policy_ids"] == [str(COURT.RequiredBoundaryEvidence)]


def test_hybrid_retrieval_filters_scope_and_tolerates_missing_embeddings():
    precedent = Precedent(
        case_id="prior", revision_id="REV-001", evidence_id="REV-001:boundary", evidence_label="FAIL",
        function="eligible", first_input=16, last_input=20, inclusive_upper=18, vector=(1.0, 0.0),
    )
    other = precedent.model_copy(update={"case_id": "other", "first_input": 17})
    hits = retrieve("is_eligible", 16, 20, 18, (other, precedent))
    assert len(hits) == 1 and hits[0].channels == ("lexical",)
    vector_hits = retrieve("is_eligible", 16, 20, 18, (other, precedent), query_vector=(1.0, 0.0))
    assert vector_hits[0].channels == ("lexical", "vector")

def test_ranking_keeps_positive_evidence_without_id_order_distractors():
    def record(case_id, function, first_input=16):
        return Precedent(case_id=case_id, revision_id="REV-001", evidence_id=f"{case_id}:boundary",
                         evidence_label="PASS", function=function, first_input=first_input,
                         last_input=20, inclusive_upper=18)
    cases = (record("a", "billing"), record("b", "is_eligible"), record("c", "eligible"),
             record("d", "eligible", 17))
    assert [hit.case_id for hit in retrieve("eligible", 16, 20, 18, cases)] == ["c", "b"]
    assert not retrieve("eligibility", 16, 20, 18, cases)
