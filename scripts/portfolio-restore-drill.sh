#!/usr/bin/env sh
# Run only against the dedicated disposable local Compose project.
set -eu
compose() { docker compose -p court-portfolio "$@"; }
scratch=$(mktemp -d)
restore_db="portfolio_restore_$(date +%s)_$$"
compose exec -T backend python - <<'PY'
from time import monotonic, sleep

from app.core.config import settings
from app.db.session import SessionLocal
from app.investigations.contracts import InvestigationRequest
from app.investigations.models import Investigation
from app.investigations.service import confirm, submit
from app.verification.boundary import BoundaryCriterion

assert not settings.ENABLE_ACCOUNT_LIVE_INFERENCE and not settings.ENABLE_LEGACY_REMOTE_INFERENCE
request = InvestigationRequest(
    mode="AUDIT", verifier_profile="predicate_locals",
    criterion=BoundaryCriterion(function="eligible", first_input=15, last_input=21, inclusive_upper=18),
    candidates=("def eligible(x):\n    limit = 18\n    return x <= limit\n",),
)
with SessionLocal() as db:
    case_id = submit(db, request, "portfolio-fixed-restore-fixture").id
    confirm(db, case_id)
until = monotonic() + 20
while monotonic() < until:
    with SessionLocal() as db:
        case = db.get(Investigation, case_id)
        assert case is not None
        if case.state == "completed":
            assert case.result["candidates"][0]["outcome"] == "ACQUITTED"
            break
        assert case.state in ("queued", "running")
    sleep(.25)
else:
    raise SystemExit("Worker did not seal the fixture.")
print("Real worker sealed the local deterministic fixture.")
PY
compose exec -T db pg_dump -U judge --format=custom --no-owner llm_court > "$scratch/synthetic.dump"
compose exec -T db createdb -U judge "$restore_db"
trap 'compose exec -T db dropdb -U judge "$restore_db" >/dev/null' EXIT
compose exec -T db pg_restore -U judge --exit-on-error --no-owner --dbname="$restore_db" < "$scratch/synthetic.dump"
digest_rows() {
  compose exec -T db psql -U judge -d "$1" -At --set ON_ERROR_STOP=on <<'SQL'
SELECT 'schema', version_num FROM alembic_version;
SELECT 'trial', count(*), md5(COALESCE(jsonb_agg(to_jsonb(t) ORDER BY id)::text, '')) FROM investigation_trials t;
SELECT 'revision', count(*), md5(COALESCE(jsonb_agg(to_jsonb(t) ORDER BY trial_id, id)::text, '')) FROM trial_revisions t;
SELECT 'evidence', count(*), md5(COALESCE(jsonb_agg(to_jsonb(t) ORDER BY trial_id, id)::text, '')) FROM trial_observations t;
SELECT 'events', count(*), md5(COALESCE(jsonb_agg(to_jsonb(t) ORDER BY case_id, sequence)::text, '')) FROM investigation_events t;
SQL
}
digest_rows llm_court > "$scratch/source"
digest_rows "$restore_db" > "$scratch/restored"
diff -u "$scratch/source" "$scratch/restored"
cat "$scratch/restored"
printf '%s\n' 'Restore matched version, trial, revision, evidence and event digests.'
