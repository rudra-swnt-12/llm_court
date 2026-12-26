# Requirement traceability

The master plan §14 maps Appendix A and B requirements to milestones. This matrix adds implementation and validation status as work is integrated.

| ID | Source | Milestone | Implementation | Tests | Implementation status | Validation status | Limitations |
|---|---|---|---|---|---|---|---|
| A-1 | Appendix A §1 | all; §1, §2 | — | — | Not implemented | Pending | Open |
| A-2 | Appendix A §2 | all; §1, §2 | — | — | Not implemented | Pending | Open |
| A-3 | Appendix A §3 | §3, M0, M1 | docs/architecture/AUDIT.md | test_legacy_case.py | Partially implemented | Local | Stubbed graph and code audit |
| A-4 | Appendix A §4 | §2, M3 | — | — | Not implemented | Pending | Open |
| A-5 | Appendix A §5 | §5, §8 | — | — | Not implemented | Pending | Open |
| A-6 | Appendix A §6 | §5, §8 | — | — | Not implemented | Pending | Open |
| A-7 | Appendix A §7 | M6 | court/roles/archivist.py | test_legacy_case.py | Partially implemented | Local | Eligibility filter only |
| A-8 | Appendix A §8 | M8 | — | — | Not implemented | Pending | Open |
| A-9 | Appendix A §9 | M7 | — | — | Not implemented | Pending | Open |
| A-10 | Appendix A §10 | M8 | — | — | Not implemented | Pending | Open |
| A-11 | Appendix A §11 | M7 | court/argumentation.py | test_argumentation.py | Partially implemented | Local | Grounded rebuttal subset |
| A-12 | Appendix A §12 | M4 | verification/boundary.py | test_verification.py | Partially implemented | Local | Revision-bound AST evidence |
| A-13 | Appendix A §13 | M1, M4, M8 | — | — | Not implemented | Pending | Open |
| A-14 | Appendix A §14 | M9 | — | — | Not implemented | Pending | Open |
| A-15 | Appendix A §15 | M9 | — | — | Not implemented | Pending | Open |
| A-16 | Appendix A §16 | M7 | investigations/service.py | test_investigation.py; owner.spec.ts | Partially implemented | Local | One corrected-criterion appeal |
| A-17 | Appendix A §17 | M4 | court/verdict.py | test_verification.py | Partially implemented | Local | Deterministic gate engine |
| A-18 | Appendix A §18 | M3 | — | — | Not implemented | Pending | Open |
| A-19 | Appendix A §19 | M4 | — | — | Not implemented | Pending | Open |
| A-20 | Appendix A §20 | §5 | — | — | Not implemented | Pending | Open |
| A-21 | Appendix A §21 | M2 | investigations/models.py | test_investigation.py | Partially implemented | Local | Bounded cases and events |
| A-22 | Appendix A §22 | M2 | investigations/contracts.py | test_investigation.py | Partially implemented | Local | Case contracts |
| A-23 | Appendix A §23 | M2 | api/v1/endpoints/investigations.py | test_investigation.py; owner.spec.ts | Partially implemented | Local | Owner endpoint subset |
| A-24 | Appendix A §24 | M2 | investigations/service.py | test_investigation.py | Partially implemented | Local | Confirmed case event lifecycle |
| A-25 | Appendix A §25 | M2, M9, M10 | — | — | Not implemented | Pending | Open |
| A-26 | Appendix A §26 | M11 | research/smoke.py | make eval-smoke | Partially implemented | Local | Synthetic development corpus |
| A-27 | Appendix A §27 | §10, all | — | — | Not implemented | Pending | Open |
| A-28 | Appendix A §28 | M12 | — | — | Not implemented | Pending | Open |
| A-29 | Appendix A §29 | §9 (reordered, §4.9) | — | — | Not implemented | Pending | Open |
| A-30 | Appendix A §30 | M5, M10 | — | — | Not implemented | Pending | Open |
| A-31 | Appendix A §31 | §12, M12 | — | — | Not implemented | Pending | Open |
| A-32 | Appendix A §32 | §12, M12 | — | — | Not implemented | Pending | Open |
| B-1-3 | Appendix B §1-3 | all | — | — | Not implemented | Pending | Open |
| B-4-5 | Appendix B §4-5 | M5, M10 | frontend/src/style.css | visual.spec.ts | Partially implemented | Local | Both themes and responsive replay |
| B-6 | Appendix B §6 | M10c | frontend/src/main.tsx | replay.spec.ts; visual.spec.ts | Partially implemented | Local | One focused landing narrative |
| B-7 | Appendix B §7 | M5, M10d | — | — | Not implemented | Pending | Open |
| B-8 | Appendix B §8 | M5, M10a-b | — | — | Not implemented | Pending | Open |
| B-9 | Appendix B §9 | M5, M10a-b | — | — | Not implemented | Pending | Open |
| B-10-11 | Appendix B §10-11 | M10a | — | — | Not implemented | Pending | Open |
| B-12 | Appendix B §12 | M5, M10b | — | — | Not implemented | Pending | Open |
| B-13 | Appendix B §13 | M10b | — | — | Not implemented | Pending | Open |
| B-14 | Appendix B §14 | M10b | — | — | Not implemented | Pending | Open |
| B-15 | Appendix B §15 | M10b | — | — | Not implemented | Pending | Open |
| B-16 | Appendix B §16 | M10d | — | — | Not implemented | Pending | Open |
| B-17 | Appendix B §17 | M10d | — | — | Not implemented | Pending | Open |
| B-18 | Appendix B §18 | M10d | — | — | Not implemented | Pending | Open |
| B-19 | Appendix B §19 | M10d | — | — | Not implemented | Pending | Open |
| B-20 | Appendix B §20 | M10d | — | — | Not implemented | Pending | Open |
| B-21 | Appendix B §21 | M5, M10a | frontend/src/main.tsx; owner.tsx | replay.spec.ts; owner.spec.ts | Partially implemented | Local | Revision source and patch |
| B-22 | Appendix B §22 | M5, M10e | frontend/src/main.tsx | replay.spec.ts | Partially implemented | Local | One synthetic recorded trial |
| B-23 | Appendix B §23 | M10b | frontend/src/owner.tsx | owner.spec.ts | Partially implemented | Local | Corrected criterion only |
| B-24 | Appendix B §24 | M10e | — | — | Not implemented | Pending | Open |
| B-25 | Appendix B §25 | M10e | — | — | Not implemented | Pending | Open |
| B-26 | Appendix B §26 | M10e | — | — | Not implemented | Pending | Open |
| B-27 | Appendix B §27 | §11.1; use B §28 tree | — | — | Not implemented | Pending | Open |
| B-28 | Appendix B §28 | §11.1; use B §28 tree | — | — | Not implemented | Pending | Open |
| B-29 | Appendix B §29 | M2, M5 | — | — | Not implemented | Pending | Open |
| B-30 | Appendix B §30 | §11.6, M12 | — | — | Not implemented | Pending | Open |
| B-31 | Appendix B §31 | §11.6, M12 | — | — | Not implemented | Pending | Open |
| B-32 | Appendix B §32 | §11.6, M12 | — | — | Not implemented | Pending | Open |
| B-33 | Appendix B §33 | all UI work | — | — | Not implemented | Pending | Open |
| B-34 | Appendix B §34 | §9 | — | — | Not implemented | Pending | Open |
| B-35 | Appendix B §35 | M12 | — | — | Not implemented | Pending | Open |
| B-36 | Appendix B §36 | M12 | — | — | Not implemented | Pending | Open |
| S-1 | Supplement §1, Role and relationship with the master plan | M0 | — | — | Not implemented | Pending | Open |
| S-2 | Supplement §2, Integrate this directive into the repository | M0 | docs/spec/; AGENTS.md | git diff --check | Implemented and validated | Local | Both specifications stored |
| S-3 | Supplement §3, Implementation autonomy | M0 | — | — | Not implemented | Pending | Open |
| S-4 | Supplement §4, Strengthen the Computational Judicial Brutalism design language | M5 | — | — | Not implemented | Pending | Open |
| S-5 | Supplement §5, Establish a formal visual quality gate | M5 | frontend/src/design.tsx; docs/plans/VISUAL-ACCEPTANCE.md | visual.spec.ts | Partially implemented | Local | Completed screens captured |
| S-6 | Supplement §6, Make complexity progressively discoverable | M10 | — | — | Not implemented | Pending | Open |
| S-7 | Supplement §7, Introduce Guided Investigation Mode | M5 | frontend/src/main.tsx | replay.spec.ts | Implemented and validated | Local | One representative case |
| S-8 | Supplement §8, Strengthen contextual intelligence explanations | M10 | — | — | Not implemented | Pending | Open |
| S-9 | Supplement §9, Strengthen graph-native interaction | M10 | — | — | Not implemented | Pending | Open |
| S-10 | Supplement §10, Strengthen interaction feedback | M10 | — | — | Not implemented | Pending | Open |
| S-11 | Supplement §11, Establish distinct investigation modes | M9 | investigations/service.py; frontend/src/owner.tsx | test_investigation.py; owner.spec.ts | Partially implemented | Local | Five modes share bounded verification |
| S-12 | Supplement §12, Implement mode-aware backend contracts | M2 | investigations/contracts.py | test_investigation.py | Partially implemented | Local | Unified bounded worker |
| S-13 | Supplement §13, Improve case intake | M5 | frontend/src/owner.tsx | owner.spec.ts | Partially implemented | Local | One confirmed immutable criterion |
| S-14 | Supplement §14, Introduce repository-level investigation | M6 | verification/repository.py | test_repository.py; owner.spec.ts | Partially implemented | Local | ZIP inventory and source selection |
| S-15 | Supplement §15, Introduce human-readable engineering reports | M10 | frontend/src/owner.tsx | owner.spec.ts | Partially implemented | Local | Plain-text report and patch |
| S-16 | Supplement §16, Create a coherent demonstration collection | M11 | verification/record_demo.py | test_verification.py | Partially implemented | Local | One synthetic case |
| S-17 | Supplement §17, Strengthen durable execution and crash recovery | M2 | investigations/service.py | test_investigation.py | Partially implemented | Local | Fenced leases and idempotency |
| S-18 | Supplement §18, Strengthen inference caching | M3 | — | — | Not implemented | Pending | Open |
| S-19 | Supplement §19, Strengthen event streaming and replay | M2 | api/v1/endpoints/investigations.py | test_investigation.py; replay.spec.ts | Partially implemented | Local | Finite event stream and static replay |
| S-20 | Supplement §20, Introduce a formal case state machine | M1 | investigations/contracts.py | test_investigation.py | Partially implemented | Local | Bounded case lifecycle |
| S-21 | Supplement §21, Strengthen sandbox result integrity | M4 | — | — | Not implemented | Pending | Open |
| S-22 | Supplement §22, Strengthen owner authentication | M2 | core/auth.py | test_legacy_case.py; test_investigation.py | Partially implemented | Local | One configured owner identity |
| S-23 | Supplement §23, Strengthen blind-deliberation information isolation | M8 | — | — | Not implemented | Pending | Open |
| S-24 | Supplement §24, Strengthen prompt-injection resistance | M4 | — | — | Not implemented | Pending | Open |
| S-25 | Supplement §25, Strengthen data lifecycle management | M6 | — | — | Not implemented | Pending | Open |
| S-26 | Supplement §26, Strengthen counterfactual semantic preservation | M8 | — | — | Not implemented | Pending | Open |
| S-27 | Supplement §27, Strengthen Bayesian reliability under sparse observations | M8 | — | — | Not implemented | Pending | Open |
| S-28 | Supplement §28, Strengthen research experiment design | M11 | — | — | Not implemented | Pending | Open |
| S-29 | Supplement §29, Prevent disconnected feature implementation | M9 | court/provenance.py | test_argumentation.py | Partially implemented | Local | Grounded claims and verifier evidence |
| S-30 | Supplement §30, Introduce a verdict provenance explorer | M7 | frontend/src/main.tsx | replay.spec.ts | Partially implemented | Local | Recorded traversal to source |
| S-31 | Supplement §31, Introduce assurance scope visualization | M7 | frontend/src/main.tsx; owner.tsx | replay.spec.ts; owner.spec.ts | Partially implemented | Local | Bounded scope shown |
| S-32 | Supplement §32, Preserve the lightweight compute requirement | M3 | — | — | Not implemented | Pending | Open |
| S-33 | Supplement §33, Introduce explicit development profiles | M0 | README.md; docs/architecture/OPERATING-LIMITS.md | make ci; make eval-smoke | Partially implemented | Local | Offline profiles runnable |
| S-34 | Supplement §34, Strengthen resource budgeting | M3 | — | — | Not implemented | Pending | Open |
| S-35 | Supplement §35, Strengthen bounded computation | M9 | verification/boundary.py; repository.py | test_verification.py; test_repository.py | Partially implemented | Local | Verification and archive bounds |
| S-36 | Supplement §36, Add end-to-end workflow acceptance tests | M12 | frontend/tests/ | npm test | Partially implemented | Local | Browser tests for implemented flows |
| S-37 | Supplement §37, Add adversarial system tests | M12 | backend/tests/ | make ci | Partially implemented | Local | Lease, request key, archive and replay checks |
| S-38 | Supplement §38, Define a genuine completion standard | M0 | — | — | Not implemented | Pending | Open |
| S-39 | Supplement §39, Incorporate these requirements into M0–M12 | M0 | docs/plans/STATUS.md | git diff --check | Implemented and validated | Local | Work and limitations mapped to M0–M12 |
| S-40 | Supplement §40, Additional required deliverables | M0 | — | — | Not implemented | Pending | Open |
| S-41 | Supplement §41, Final implementation report | M0 | — | — | Not implemented | Pending | Open |
| S-42 | Supplement §42, Final execution instructions | M0 | — | — | Not implemented | Pending | Open |
