"""Plan-only by default. A live run requires explicit owner approval outside the app."""

import argparse
import json
import os
from collections.abc import Callable
from time import monotonic, sleep

import httpx
from pydantic import SecretStr

from app.db.session import SessionLocal
from app.investigations.ledger import fingerprint
from app.services.gateway import BlindCandidate, BlindRequest
from app.services.remote_gateway import (
    AssessmentState,
    Disclosure,
    Registry,
    RemoteGateway,
    charter_digest,
    estimate_input,
    payload_for,
    pilot_registry,
)

# Public synthetic functional snippets. Labels, owner inputs, repository content and paths are absent.
CASES = (
    ("comparison-a", (
        "def eligible(age):\n    return age < 18\n",
        "def eligible(age):\n    return age <= 18\n",
    )),
    ("comparison-b", (
        "def eligible(age):\n    return age <= 19\n",
        "def eligible(age):\n    return age <= 18\n",
    )),
)
VARIANTS = ("baseline", "unchanged-repeat", "presentation")


def request_for(sources: tuple[str, ...], variant: str) -> BlindRequest:
    return BlindRequest(
        criterion={"function": "eligible", "first_input": 16, "last_input": 20, "inclusive_upper": 18},
        candidates=tuple(BlindCandidate(alias=f"C{index}", source=source) for index, source in enumerate(sources, 1)),
        presentation="formal-summary" if variant == "presentation" else "neutral",
    )


def smoke_charter(registry: Registry, run_id: str = "boundary-smoke-v2") -> Disclosure:
    return Disclosure(
        run_id=run_id, purpose="sanitized-smoke", registry_digest=fingerprint(registry.model_dump(mode="json")),
        payload_schedule=tuple(
            fingerprint(payload_for(model, request_for(sources, variant), 384))
            for _, sources in CASES for model in registry.models for variant in VARIANTS
        ),
        inter_block_seconds=61, max_calls=24, max_tokens=47_616,
    )


def plan(registry: Registry, charter: Disclosure) -> dict:
    sizes = [
        estimate_input(payload_for(model, request_for(sources, variant), charter.max_output_tokens))
        for model in registry.models for _, sources in CASES for variant in VARIANTS
    ]
    return {
        "state": "PLAN_ONLY", "approval_digest": charter_digest(charter), "charter": charter.model_dump(mode="json"),
        "registry": registry.model_dump(mode="json"), "cases": [case for case, _ in CASES],
        "presentations": VARIANTS, "scheduled_assessments": len(sizes),
        "max_payload_estimate": max(sizes), "authorized_spend_usd": 0,
    }


def execute(gateway: RemoteGateway, between_cases: Callable[[int], None]) -> dict:
    if not gateway.enabled:
        return {"state": AssessmentState.NOT_AUTHORIZED, "records": []}
    gateway.ledger.start_new_run()
    records: list[dict] = []
    for index, (case, sources) in enumerate(CASES):
        if index:
            between_cases(gateway.disclosure.inter_block_seconds)
        drafts = []
        for model in gateway.registry.models:
            for variant in VARIANTS:
                started = monotonic()
                response = gateway.assess(model, request_for(sources, variant), independent=True)
                drafts.append({"case": case, "model": model.name, "variant": variant,
                               "elapsed_ms": round((monotonic() - started) * 1000), **response.model_dump(mode="json")})
                if response.state is not AssessmentState.COMPLETED:
                    # A partially locked block discloses status/usage only.
                    return {"state": response.state, "records": [
                        *records, *[{**draft, "assessment": None} for draft in drafts],
                    ], **gateway.ledger.usage_report()}
        records.extend(drafts)
    pairs, repeat_flips, variant_flips = 0, 0, 0
    for case, _ in CASES:
        for model in gateway.registry.models:
            by_variant = {
                item["variant"]: {decision["alias"]: decision["decision"]
                                  for decision in item["assessment"]["assessments"]}
                for item in records if item["case"] == case and item["model"] == model.name
            }
            for alias, decision in by_variant["baseline"].items():
                pairs += 1
                repeat_flips += decision != by_variant["unchanged-repeat"][alias]
                variant_flips += decision != by_variant["presentation"][alias]
    return {
        "state": AssessmentState.COMPLETED, "records": records,
        "matched_pairs": pairs, "unchanged_flips": repeat_flips, "presentation_flips": variant_flips,
        **gateway.ledger.usage_report(),
    }


def cli() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="boundary-smoke-v2")
    parser.add_argument("--execute", action="store_true", help="Requires a separately approved disclosure digest.")
    args = parser.parse_args()
    registry = pilot_registry()
    charter = smoke_charter(registry, args.run_id)
    report = plan(registry, charter)
    if not args.execute:
        print(json.dumps(report, indent=2))
        return
    if os.environ.get("COURT_SMOKE_APPROVAL_DIGEST") != report["approval_digest"] or (
        os.environ.get("COURT_SMOKE_FREE_TIER_CONFIRMED") != "yes"
    ):
        parser.error("Separate owner approval and verification of a zero-cost provider account are required.")
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        parser.error("The approved Groq project API key must be configured server-side.")
    if report["max_payload_estimate"] > charter.max_input_tokens:
        parser.error("The approved request manifest does not fit its input reservation.")
    with httpx.Client(trust_env=False, follow_redirects=False) as client:
        gateway = RemoteGateway(registry, charter, SessionLocal, client, {"groq": SecretStr(key)}, enabled=True)
        print(json.dumps({**report, **execute(gateway, sleep)}, indent=2))


if __name__ == "__main__":
    cli()
