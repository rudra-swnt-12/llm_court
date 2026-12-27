# Practice only · public non-confirmatory examples

Complete one worksheet per case before reading the [worked answers](WORKED-ANSWERS.md). Exclude these hand-authored examples, derivatives and close variants from any fresh benchmark. They were never submitted to the runner.

## PRACTICE-BOUNDARY

The criterion is eligible(x) for integers 10–14. Accept at or below 12. Only this closed domain is in scope.

| Revision | Parent | Python function body |
| --- | --- | --- |
| R1 | Original | return x < 12 |
| R2 | R1 | return x <= 12 |
| R3 | R1 | An empty loop over (), then return x <= 12. The declared verifier profile has no rule for loops. |

Derive criterion and observed columns for all five inputs. Identify the failing witness, each disposition and symbolic applicability. Explain why the reviewer can know the behavior of R3.

## PRACTICE-LAW-AND-GRAPH

The ontology rule is “a FunctionalBoundary case applies RequiredBoundaryEvidence.” This case’s FunctionalBoundary classification is asserted. Precedent A is a retained same-scope mismatch with a verified boundary observation, B is a same-scope style finding, and C is from an excluded partition. A and B pass scope eligibility. The question is functional relevance.

Both verified_failure and review_requested are present. R-HOLD is strict and derives hold from verified_failure. R-REVIEW is defeasible and derives ~hold from review_requested. The query is hold.

Argument A has evidence E1 and rank 1. B has evidence E2 and rank 3. A attacks B, B undercuts A, and C supports B without attacking A. C has evidence E3 and no attackers. Lower rank number is stronger.

Record asserted and inferred facts, eligibility, relevance, signed conclusions and witnesses, successful attacks, grounded labels and evidence links.

## PRACTICE-BLIND-PAIR

A neutral input and identical repeat contain the same criterion, candidates and evidence. Variant P changes display order only and maps aliases to the same revisions. Variant Q changes “at or below 12” to “below 12.”

The first independently verified toy decision was correct, the second assessor abstained, and the third decision was incorrect when its oracle became available. The first and third are in the same family. An additional rephrasing repeats the first decision.

Mark admissible pairs, eligible outcomes and dependence. For Beta(1,1), state which known outcomes can inform a forecast before the third decision is resolved.
