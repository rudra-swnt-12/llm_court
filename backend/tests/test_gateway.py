from dataclasses import dataclass

import pytest

from app.services.gateway import (
    BlindCandidate,
    BlindRequest,
    BudgetExceeded,
    CompatibleProvider,
    Gateway,
    ModelRef,
    ProviderDisabled,
    TrialBudget,
)

MODEL = ModelRef(provider="fixture", name="juror", version="1", family="fixture", synthetic=True)
REQUEST = BlindRequest(criterion={}, candidates=(BlindCandidate(alias="B", source="x"),), presentation="neutral")


@dataclass
class MockProvider:
    model: ModelRef = MODEL
    calls: int = 0
    invalid: bool = False

    def assess(self, request):
        self.calls += 1
        return {"assessments": [{
            "alias": "unknown" if self.invalid else request.candidates[0].alias,
            "decision": "ABSTAIN", "reason": "No applicable fixture.",
        }]}


def test_gateway_separates_independent_repetitions_from_cache_and_reserves_budget():
    provider = MockProvider()
    gateway = Gateway(TrialBudget(max_calls=2, max_input_bytes=10_000))
    gateway.assess(provider, REQUEST, independent=False)
    gateway.assess(provider, REQUEST, independent=False)
    gateway.assess(provider, REQUEST, independent=True)
    assert provider.calls == 2
    with pytest.raises(BudgetExceeded):
        gateway.assess(provider, REQUEST)
    assert gateway.budget.usage()["completed_calls"] == 2


def test_gateway_validates_anonymous_coverage_and_denies_live_provider_before_transport():
    gateway = Gateway(TrialBudget(2, 10_000))
    with pytest.raises(ValueError, match="anonymous"):
        gateway.assess(MockProvider(invalid=True), REQUEST)
    assert gateway.budget.usage()["failed_calls"] == 1
    def deny_transport(*_):
        pytest.fail("A live transport cannot be called by the offline gateway.")

    with pytest.raises(ProviderDisabled):
        gateway.assess(CompatibleProvider(MODEL.model_copy(update={"synthetic": False}), deny_transport), REQUEST)


def test_compatible_transport_contract_accepts_typed_json_without_live_calls():
    import json

    def transport(payload, deadline):
        assert payload["model"] == MODEL.name
        assert deadline == 10.0
        assert payload["response_format"]["json_schema"]["strict"] is True
        data = {"assessments": [{"alias": "B", "decision": "SUPPORT", "reason": "Recorded fixture."}]}
        return {"choices": [{"message": {"content": json.dumps(data)}}]}

    gateway = Gateway(TrialBudget(1, 10_000))
    response = gateway.assess(CompatibleProvider(MODEL, transport), REQUEST)
    assert response.assessments[0].reason == "Recorded fixture."
    assert gateway.budget.usage()["external_calls"] == 0
