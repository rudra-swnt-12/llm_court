from app.research.experiment import evaluate, read_protocol


def test_frozen_offline_experiment_is_paired_and_reports_ablation_usage():
    protocol = read_protocol()
    assert set(protocol["splits"]) == {"development", "calibration", "held_out"}
    report = evaluate("held_out")
    assert report["manifest"]["live_calls"] == 0
    assert report["manifest"]["synthetic"] is True
    arms = report["arms"]
    assert all(arm["denominator"] == 3 for arm in arms.values())
    assert arms["integrated_offline"]["matching"] == 3
    assert arms["integrated_offline"]["synthetic_calls"] == 18
    assert arms["without_counterfactual"]["synthetic_calls"] == 6
    assert all(profile["status"] == "INSUFFICIENT_EVIDENCE" for profile in report["calibration_profiles"])


def test_owner_summary_omits_per_case_held_out_labels(monkeypatch):
    from fastapi.testclient import TestClient
    from pydantic import SecretStr

    from app.core.config import settings
    from app.main import app

    monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("research-owner"))
    with TestClient(app) as client:
        assert client.get("/api/v1/research/offline").status_code == 401
        response = client.get("/api/v1/research/offline", headers={"Authorization": "Bearer research-owner"})
    assert response.status_code == 200
    assert response.json()["live_calls"] == 0
    assert "rows" not in response.json()["arms"]["integrated_offline"]
