# Independent evaluation implementation and synthetic pilot

Runner and scored pilot pinned to `6322d505f8e4cecd0d45c4edaabdc3a0031c044b` on the existing development branch. The [approved direction](INDEPENDENT-EVALUATION-PLAN.md), [as-built audit](INDEPENDENT-EVALUATION-AUDIT.md) and [independent reviewer handoff](INDEPENDENT-REVIEWER-HANDOFF.md) explain the study design, limits and custody.

## Verified infrastructure

- `app.research.independent_v1` is a separate command-line pathway. Existing API, worker, frontend, verdict rules, tenant access, publication and model settings are unchanged. The previous v1/v2 runner still runs its published cases. V2’s twelve published holdout cases remain regression data.
- Input, truth-table oracle, graph and custody formats are typed and versioned. The pilot each checks exact case membership, family and source-origin overlap, approximate renaming normalization, ordered domain coverage, per-revision source hashes and independently checkable counterexamples. Near-duplicate family and semantic screening on unseen material remains a custodian responsibility.
- Prediction consumes input and split manifests. Its process audit hook denies label-directory access, environment files, socket connections, DNS, binding and child processes. Scoring verifies manifest, code, input and prediction digests before opening labels. A modified prediction fails the integrity gate. The graph adapter alone produces integrated verdicts. All research comparisons are detached from production. A mismatched gate, invalid witness, ineligible precedent or changed verdict in the no-symbolic run stops the study.
- The scorer separates natural cost, matched synthetic observations and unavailable matched tokens. It exposes raw cases, disagreement and abstention counts, paired differences, a cluster-aware estimator and deterministic resampling when there are enough families for a descriptive interval. The fixture runner emits a power limitation instead of running a confirmatory hypothesis test.
- The independent reviewer and custodian have templates for both gold and approval records. The current CLI refuses confirmatory inputs. A future approved unlock requires verification of the independent review and release authorization. A receipt-shaped file by itself conveys no authority.

## Synthetic development and calibration pilot

There were **24 development cases with 26 revisions** and **40 calibration cases with 43 revisions**. Each split contains four authored template families. Candidate, repeat and model-level counts are descriptive, including when an exact result is observed on every fixture.

| Natural comparison | Development three-way agreement | Calibration three-way agreement | Key diagnostic |
| --- | ---: | ---: | --- |
| Bounded comparison verifier | 14/26 | 23/43 | Decided 8/26 and 13/43. Most differences were coverage of the larger grammar rather than wrong decisions in supported cases. |
| Extended predicate verifier | 26/26 | 43/43 | Tied the integrated outcome on every paired revision. |
| Static policy with the corresponding verified evidence | 26/26 | 43/43 | Tied on every paired revision. The declarations fit a fixed functional-policy mapping. |
| Integrated offline path | 26/26 | 43/43 | Decided 20/26 and 33/43, with six and ten inconclusive outcomes. No false acquittal was observed among the 13 and 19 failing reference revisions. |
| Integrated path with symbolic certification removed | 26/26 | 43/43 | Tied on every revision. The runner verified identical mandatory gate and outcome records. |

The integrated versus bounded comparisons had 12 improvements and 14 ties in development, and 20 improvements and 23 ties in calibration. The cluster-weighted difference was +0.50 in each synthetic split. No paired comparison reached the protocol’s eight-family threshold for an exploratory cluster interval. Statistical power for an independent benchmark has not been established.

| Pillar | Observed diagnostic | Interpretation |
| --- | --- | --- |
| Lex and ontology-grounded retrieval | Inferred policy and the static baseline each matched 24/24 and 40/40. Fused retrieval found all 16 and 28 relevant records but had precision 16/32 and 28/56. The lexical baseline found the same relevant records with precision 16/16 and 28/28. Both returned empty for 8/8 and 12/12 empty queries. | The fused configuration retained eligible but irrelevant distractors in these fixtures. This is a specific precision limitation. The experiment did not exercise a meaningful vector or graph-neighborhood ranker. |
| Counterfactual auditing | Framing changed 5/52 and 7/86 synthetic judgments. Unchanged repeats changed 0/52 and 0/86. Sensitivity filtering and unfiltered voting tied on all 18 and 30 eligible matched case-level comparisons. | The fixtures intentionally include a framing-sensitive simulator. The result exercises detection and demonstrates no observed accuracy difference from filtering on these cases. It says nothing about real model effects. |
| Neurosymbolic and defeasible reasoning | Symbolic status matched 26/26 and 43/43. Nine proofs and twelve refutations were checked across the two splits. Forty-eight certificates were explicitly unsupported. Defeasible signed conclusions and rule witnesses matched 24/24 and 40/40 versus 16/24 and 28/40 for either simple rules baseline. | Certificates were checked against authored finite-domain truth rows in those grammars. Defeasible scenarios were deliberately constructed with conflicts and ties. No tested certificate or scope witness was unsound. |
| Dynamic Bayesian calibration | Twenty synthetic first-revision forecasts scored across two profiles and one eligible family per profile. Sixty were omitted as unsupported or abstaining entries. Brier losses were 0.25000 for the constant prior, 0.02500 for the sequential empirical baseline and 0.05580 for the dynamic posterior. Equal and weighted voting tied across 30 matched cases. | Every scored simulated decision in that family was correct, so the empirical rate became extreme after its first observation. The proper scores are descriptive and the effective diversity is one family. Both profiles stayed under the weighting threshold. No real calibration or weight promotion was evaluated. |
| Computational argumentation | Evidence-preferred grounded labels, successful attacks and evidence links all matched 24/24 and 40/40. Plain grounded semantics without evidence preference matched 16/24 and 24/40. The flat claim list matched 0/24 and 0/40 under the exact graph endpoint. | The structured fixtures distinguish rank-blocked attacks from equal-rank cycles and keep support edges outside the attack set. The flat comparison is an intentionally low-capability comparator on this endpoint. |

A preliminary, separately retained synthetic run exposed a fixture authoring error. The intended simple calibration comparison used negative literals, which parse as a shape the symbolic module does not support. It produced no eligible calibration forecasts and 13 symbolic expectation mismatches. The corrected calibration family uses literals in the supported grammar, a regression tests chronological forecasting, and the entire corrected pilot was rerun and reproduced. The initial run is excluded from the table and remains included in budget accounting.

## Historical real-model evidence

The approved real Jury smoke and one owner trial remain historical, already examined observations. This evaluation did not replay them as unseen predictions or fit weights to them. No independent model-quality, debiasing, calibration, model-family or token-efficiency claim follows from the synthetic pilot. Matched token comparisons need independently admissible matched real responses and separate authorization for any additional inference.

## Reproduction and budget

The corrected run generated versioned JSON Schemas, input and oracle artifacts, split manifest, checksummed prediction and scoring manifests, human reports, and one same-operator reproduction certificate for each split. Both repeats matched semantic predictions, score rows and the rendered reports. Semantic checks exclude per-case CPU timing. Independent operator reproduction is still outstanding.

From the pinned checkout with the locked backend environment installed, use a new private directory and run these commands serially. A future independent operator must coordinate CPU charging against the same project allocation.

```sh
cd backend
export PYTHONHASHSEED=0
runner_commit="$(git rev-parse HEAD)"
research_workspace="$(mktemp -d)"
.venv/bin/python -m app.research.independent_v1 --workspace "$research_workspace" fixtures
for split in development calibration; do
  for run_name in "$split" "$split-repeat"; do
    .venv/bin/python -m app.research.independent_v1 --workspace "$research_workspace" predict --split "$split" --commit "$runner_commit" --run "$run_name"
    .venv/bin/python -m app.research.independent_v1 --workspace "$research_workspace" score --run "$run_name"
  done
  .venv/bin/python -m app.research.independent_v1 --workspace "$research_workspace" reproduce --run "$split" --repeat "$split-repeat"
done
```

| Resource | Reconciliation |
| --- | --- |
| Provider or paid resources | USD 0, zero network inference requests and zero provider tokens. No GPU or model download. |
| CPU | Corrected pilot plus both same-operator repeats and checks used 9.99 CPU seconds across 11 serial CLI commands. The earlier full staging run and preflight used an additional 11.51 CPU seconds. Three measured backend/regression pipelines together used 48.01 CPU seconds. Combined measured total was about 69.51 CPU seconds. Standalone inspection and focused test diagnostics were outside this metered subtotal. |
| Memory | Corrected-run peak process RSS was 110,804,992 bytes. The CLI checks peak RSS on each checkpoint and every 50 ms. On Linux it also sets an address-space limit. macOS does not accept that kernel limit in this environment, so the runtime watchdog and bounded inputs are the local mechanisms. |
| Artifacts | The corrected ledger recorded 1,027,111 bytes before its final completion record. The original and preflight workspaces together occupy under 1.5 MB on disk. Both research workspaces and a compressed shareable package remain below 500 MB. |
| Resource safety | Exclusive workspace lock, CPU reservation and kernel CPU deadline, denied child execution and external sockets, serial commands, artifact preflight and a durable stop after a failed or interrupted reservation. No budget breach occurred. |

## Acceptance and remaining gates

The final backend pipeline passed **67 tests**, including six new research tests. Ruff and mypy passed, the five reference smoke cases still matched, and the frozen v2 regression ran with zero provider calls. Credential scans covered staged/outgoing commits and both generated research artifact sets. No schema or frontend change was required.

**Confirmatory evaluation has not run.** A custodian and an independent reviewer must approve fresh ground truth before any confirmatory scoring, and the owner must separately authorize release. Existing Firefox and manual screen-reader checks remain tracked as release work outside this research phase. The visually approved Stage 9 design at `74b3917` remains frozen.
