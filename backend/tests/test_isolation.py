from app.verification.isolation import (
    DisabledIsolation,
    ExecutionReceipt,
    ExecutionRequest,
    ExecutionState,
    RecordedIsolation,
)


def test_runtime_is_disabled_and_recordings_cannot_be_moved_to_another_revision():
    request = ExecutionRequest(
        run_id="t:1:runtime", trial_id="t", revision_id="1", content_hash="a", criterion_digest="c",
    )
    assert DisabledIsolation().verify(request).state is ExecutionState.NOT_RUN
    provider = RecordedIsolation((ExecutionReceipt(
        request=request, state=ExecutionState.COMPLETED, adapter="fixture", synthetic=False, reason="Fixture",
    ),))
    assert provider.verify(request).synthetic
    assert provider.verify(request.model_copy(update={"content_hash": "changed"})).state is ExecutionState.NOT_RUN
