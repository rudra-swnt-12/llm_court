<!-- BEGIN APPENDIX A -->

# LLM COURT — MASTER BACKEND, AI ARCHITECTURE AND JUDICIAL INTELLIGENCE IMPLEMENTATION PLAN

## 1. Role and implementation objective

Act as a Principal AI Research Engineer, Senior Backend Architect, Neurosymbolic AI Engineer, Distributed Systems Engineer and AI Reliability Researcher.

You are responsible for comprehensively upgrading my existing project, **LLM Court**, into an advanced, provider-independent, evidence-grounded, neurosymbolic multi-agent software verification and autonomous repair system.

Existing repository:

https://github.com/rudra-swnt-12/llm_court

The project is inspired by Andrej Karpathy's LLM Council, particularly its principles of independent model participation, anonymous peer evaluation and collective deliberation.

However, LLM Court must evolve beyond conventional LLM councils, agent debate frameworks and LLM-as-a-judge architectures.

It must combine adversarial AI collaboration with deterministic software verification, ontological knowledge representation, counterfactual bias detection, defeasible reasoning, Bayesian model reliability calibration and computational argumentation.

The project name must remain **LLM Court**.

Do not rename it LLM Court 2.0 or create an unrelated replacement project.

This is primarily an advanced engineering and research-oriented portfolio project intended to demonstrate substantial knowledge of AI/ML, Agentic AI, Neurosymbolic AI, backend engineering, AI reliability, knowledge representation, distributed inference and software architecture.

It is not intended to become a commercial SaaS platform at this stage.

Prioritize architectural correctness, technical depth, reproducibility, usability, maintainability and meaningful research value over unnecessary commercial infrastructure.

---

## 2. Core architectural philosophy

The system must follow the principle:

> Intelligence proposes. Evidence verifies. Knowledge contextualizes. Logic adjudicates.

The underlying language models must not be treated as inherently trustworthy authorities.

Different models may exhibit different biases because of training data, alignment strategies, model architecture, evaluation preferences and provider-side modifications.

The objective is not to claim that LLM Court eliminates all model bias.

The objective is to detect, measure, mitigate and constrain the influence of model bias on judicial outcomes.

Establish the following architectural separation:

- Language models generate hypotheses, code, claims, counterarguments and proposed interpretations.
- Deterministic tools independently verify machine-checkable claims.
- Ontological knowledge establishes semantic context and applicable policies.
- Counterfactual evaluation investigates judgment sensitivity.
- Bayesian reliability profiles establish empirical model trustworthiness.
- Computational argumentation represents disagreements and supporting evidence.
- Defeasible reasoning resolves applicable rules, priorities and exceptions.
- A deterministic verdict engine enforces mandatory acceptance conditions.

No individual LLM, including the Judge, must have unrestricted authority over the final verdict.

---

## 3. Existing system audit and preservation

Before implementing changes, inspect the entire existing repository.

Review:

- Repository structure.
- Existing LangGraph implementation.
- Agent definitions.
- State management.
- Existing FastAPI endpoints.
- Database models.
- PostgreSQL and pgvector integration.
- Existing embedding and memory mechanisms.
- Docker configuration.
- Dependency management.
- Environment variables.
- Model configuration.
- Error handling.
- Existing documentation.
- Existing tests, if any.

Do not assume that documentation perfectly reflects the implementation.

Identify discrepancies between the README, actual source code and runtime behavior.

### 3.1 Existing capabilities to preserve and improve

The existing system includes or is intended to include:

- Defense agent for code generation and revision.
- Prosecutor agent for adversarial code critique.
- Judge agent for evaluation and routing.
- Archivist for historical case retrieval.
- Investigator for visual input interpretation.
- LangGraph-based cyclic orchestration.
- Groq-based remote inference.
- FastAPI backend.
- PostgreSQL persistence.
- pgvector semantic retrieval.
- FastEmbed-based embeddings.
- Docker-based infrastructure.
- Iterative code correction.

Preserve functional components where appropriate.

Refactor rather than unnecessarily rewrite.

### 3.2 Known architectural concerns requiring verification

Previous source inspection identified potential issues including:

- The Archivist may not be reachable through the primary execution graph.
- The maximum revision count may terminate cases without distinguishing successful verification from unresolved failure.
- Historical memory may store unverified or unsuccessful code as reusable precedent.
- The Judge may rely primarily on subjective model-generated critiques.
- Case submission may wait for the entire trial before returning.
- The existing laws.py file may not contain a functional law engine.
- Independent deterministic verification may be missing.
- Agent outputs may lack sufficient structured evidence and provenance.

Verify each issue against the current repository before modifying it.

Fix confirmed issues and document the changes.

Do not silently remove existing capabilities.

---

## 4. Mandatory system requirements

### 4.1 Compute constraints

Neither the developer nor the end user should be required to execute computationally expensive language models locally.

The developer's primary machine is a MacBook Air M2 with 8 GB of unified memory.

The system must not require:

- Local LLM weight downloads.
- Ollama installation.
- Local GPU inference.
- CUDA.
- Local model fine-tuning.
- Multiple simultaneously loaded language models.
- Dedicated GPU infrastructure on the user's computer.
- Heavy browser-based inference.

All computationally expensive model inference must be performed remotely.

Use remotely hosted open-weight models where practical, while retaining compatibility with proprietary models if explicitly configured.

The browser must remain a lightweight presentation and interaction layer.

Production-style code execution, embedding generation, ontology reasoning and benchmarking should occur on appropriate backend infrastructure.

Lightweight local development of the backend is acceptable, but heavy workloads must not be mandatory.

### 4.2 Cost and infrastructure constraints

Prefer open-source software and free-tier-compatible services where practical.

Do not assume that remote inference, cloud execution or database hosting is permanently free.

Implement:

- Per-case inference budgets.
- Maximum token budgets.
- Maximum execution duration.
- Maximum revision rounds.
- Maximum appeal depth.
- Counterfactual evaluation budgets.
- Request caching.
- Context compression.
- Adaptive agent activation.
- Rate-limit handling.
- Provider failure handling.
- Replayable demonstration cases.

Avoid unnecessary infrastructure such as Kubernetes, Kafka, distributed GPU clusters or numerous independently deployed microservices.

Use a modular monolith with clearly isolated subsystems and a separately isolated execution worker.

### 4.3 Engineering integrity

Never fabricate:

- Verification results.
- Benchmark scores.
- Model reliability scores.
- Test execution results.
- Evidence.
- Ontological relationships.
- Agent execution traces.
- Security guarantees.
- Confidence measurements.

Synthetic demonstration data must be clearly identified as demonstration data.

A failed or unavailable verification tool must never be represented as a successful check.

---

# 5. Core research and intelligence architecture

Implement the following five interconnected technical mechanisms.

## 5.1 Ontology-Grounded Retrieval-Augmented Generation — OG-RAG

Responsibility:

Persistent semantic knowledge, domain understanding, judicial context and model-independent precedent retrieval.

## 5.2 Counterfactual Debiasing

Responsibility:

Detecting and mitigating judgment sensitivity to irrelevant attributes.

## 5.3 Neurosymbolic Reasoning with Defeasible Logic

Responsibility:

Independent policy enforcement, rule prioritization, exception handling and conflict resolution.

## 5.4 Dynamic Bayesian Reliability Calibration

Responsibility:

Maintaining empirically grounded, evolving model reliability profiles.

## 5.5 Computational Argumentation Theory

Responsibility:

Representing claims, objections, supporting evidence, contradictions, rebuttals and judicial resolutions as structured graphs.

These mechanisms must not operate as disconnected features.

They must share:

- A common semantic vocabulary.
- Stable entity identifiers.
- Versioned case state.
- Structured agent contracts.
- Evidence provenance.
- Persistent event records.
- Model execution metadata.
- A common judicial knowledge representation.

Every mechanism must contribute to the same case lifecycle.

---

# 6. High-level system architecture

Organize the backend into the following logical layers.

## Layer 1 — API and interaction layer

Responsibilities:

- Case submission.
- Case management.
- User interventions.
- Live event streaming.
- Graph retrieval.
- Code and revision retrieval.
- Evidence inspection.
- Model configuration.
- Precedent exploration.
- Research and benchmarking.

Use FastAPI.

## Layer 2 — Application and orchestration layer

Responsibilities:

- Case lifecycle management.
- Adaptive trial selection.
- LangGraph execution.
- Agent scheduling.
- Parallel execution where appropriate.
- Budget enforcement.
- Retry handling.
- Checkpointing.
- Pause and resume.
- Appeal and retrial management.

## Layer 3 — Agent intelligence layer

Contains:

- Archivist.
- Investigator.
- Defense.
- Prosecutor.
- Examiner.
- Jury members.
- Judge.

Agents communicate using structured contracts rather than relying exclusively on natural-language conversations.

## Layer 4 — Judicial intelligence layer

Contains:

- Ontology-Grounded RAG.
- Lex Ontological Engine.
- Counterfactual Debiasing Engine.
- Bayesian Reliability Engine.
- Computational Argumentation Engine.
- Defeasible Reasoning Engine.
- Evidence Hierarchy Engine.
- Deterministic Verdict Engine.

## Layer 5 — Verification layer

Contains:

- Static analysis.
- Syntax validation.
- Type checking.
- Security analysis.
- Unit testing.
- Property-based testing.
- Regression testing.
- Resource profiling.
- Selected symbolic verification.
- Isolated execution.

## Layer 6 — Model inference layer

Contains:

- Provider-independent inference gateway.
- Model registry.
- Provider adapters.
- Model routing.
- Request scheduling.
- Rate-limit management.
- Usage tracking.
- Capability discovery.

## Layer 7 — Persistence and observability layer

Contains:

- PostgreSQL.
- pgvector.
- Semantic graph storage.
- Evidence ledger.
- Argument graph persistence.
- Model reliability profiles.
- Trial checkpoints.
- Append-only execution events.
- Metrics and traces.
- Artifact storage.

---

# 7. Ontology-Grounded RAG and Lex Ontological Engine

## 7.1 Objective

Upgrade the existing Archivist and memory infrastructure into a semantic, ontology-grounded knowledge system.

Conventional vector retrieval is insufficient because semantically similar cases are not necessarily logically relevant.

The system must combine:

- Semantic similarity.
- Ontological relationships.
- Subsumption reasoning.
- Metadata filtering.
- Verified precedent retrieval.
- Policy applicability.
- Evidence provenance.
- Context-aware reranking.

Call the ontological subsystem **Lex**.

Lex must provide a model-independent representation of judicial and software engineering knowledge.

## 7.2 Technology stack

Prefer:

- RDF.
- OWL 2 RL.
- RDFLib.
- OWL-RL.
- SHACL.
- pySHACL.
- SPARQL.
- PostgreSQL.
- pgvector.
- Pydantic.

Do not introduce a dedicated graph database unless justified by demonstrated requirements.

Persist graph assertions and their provenance in PostgreSQL or versioned RDF artifacts, with an appropriate RDFLib-backed reasoning layer.

The initial implementation must remain lightweight.

## 7.3 Ontology structure

Create modular ontologies covering the following domains.

### Judicial ontology

Classes:

- Case.
- Trial.
- Hearing.
- Appeal.
- Verdict.
- JudicialDecision.
- Precedent.
- AcceptanceGate.
- PolicyViolation.

### Agent and model ontology

Classes:

- Agent.
- LanguageModel.
- ModelFamily.
- InferenceProvider.
- AgentExecution.
- JuryMember.
- ModelAssessment.
- ReliabilityProfile.

### Software ontology

Classes:

- CodeArtifact.
- CodeRevision.
- Repository.
- Module.
- Function.
- Class.
- Dependency.
- Requirement.
- SoftwareDefect.
- FunctionalDefect.
- SecurityDefect.
- PerformanceDefect.
- MaintainabilityDefect.

### Evidence ontology

Classes:

- Evidence.
- ExecutionEvidence.
- StaticAnalysisEvidence.
- TestEvidence.
- Counterexample.
- SymbolicEvidence.
- HistoricalEvidence.
- ModelOpinion.
- VerificationRun.
- VerificationScope.

### Argumentation ontology

Classes:

- Claim.
- Argument.
- Counterargument.
- Objection.
- Rebuttal.
- Undercut.
- SupportingArgument.
- DisputedClaim.
- ResolvedClaim.
- UnverifiedClaim.

### Governance ontology

Classes:

- Law.
- Rule.
- StrictRule.
- DefeasibleRule.
- Constraint.
- Exception.
- RulePriority.
- Policy.
- MandatoryRequirement.
- AdvisoryRequirement.

### Reliability and bias ontology

Classes:

- ReliabilityObservation.
- CounterfactualVariant.
- BiasEvaluation.
- BiasIndicator.
- CalibrationSnapshot.
- BenchmarkCase.
- VerifiedOutcome.

## 7.4 Semantic relationships

Implement relationships including:

- generatedBy.
- evaluatedBy.
- verifiedBy.
- supportedBy.
- contradictedBy.
- attacks.
- rebuts.
- undercuts.
- challenges.
- resolves.
- appliesTo.
- violates.
- governedBy.
- derivedFrom.
- citesPrecedent.
- supersedes.
- referencesArtifact.
- referencesCodeLocation.
- requiresVerification.
- hasVerificationScope.
- hasReliabilityProfile.
- evaluatedUnderPolicy.
- inferredFrom.
- hasCounterfactualVariant.
- hasEvidence.
- hasVerdict.

Every important relationship must have a stable identifier or traceable provenance.

Distinguish asserted facts from inferred relationships.

Do not represent model-generated allegations as verified facts.

## 7.5 Subsumption reasoning

Support hierarchical semantic reasoning.

Example:

SQLInjection is a subclass of InjectionVulnerability.

InjectionVulnerability is a subclass of SecurityDefect.

SecurityDefect is a subclass of SoftwareDefect.

If a policy prohibits confirmed blocking security defects, the system must be capable of identifying an independently verified SQL injection finding as falling under that policy.

The policy engine must not require every possible vulnerability subtype to be manually enumerated.

## 7.6 OG-RAG retrieval pipeline

When a case is submitted:

1. Extract structured requirements and relevant software concepts.
2. Map concepts to ontology entities.
3. Identify relevant domain classes.
4. Expand the retrieval scope using semantic relationships.
5. Identify applicable laws and constraints.
6. Perform semantic vector retrieval.
7. Filter results using ontology compatibility and verification status.
8. Retrieve relevant successful and unsuccessful historical cases.
9. Rerank candidates using relevance, applicability and provenance.
10. Construct a bounded structured context package.
11. Supply the context package to authorized agents.
12. Record the retrieval process and selected precedent identifiers.

Implement hybrid retrieval combining vector similarity, lexical search, metadata filtering and semantic graph traversal.

A historical case must not be retrieved solely because its embedding is similar.

Consider:

- Programming language.
- Defect category.
- Applicable policy.
- Framework.
- Verification scope.
- Model and tool versions.
- Historical outcome.
- Evidence quality.
- Temporal relevance.

## 7.7 Advanced precedent memory

Store:

- Independently verified successful repairs.
- Confirmed historical defects.
- Failed repair strategies.
- Reproducible counterexamples.
- Validated regression tests.
- Resolved objections.
- Applicable policies.
- Judicial outcomes.
- Verification limitations.
- Relevant model assessments.

Distinguish:

- Verified positive precedents.
- Verified negative precedents.
- Unverified historical cases.
- Superseded precedents.
- Invalidated precedents.

Only appropriately verified information should be used as authoritative precedent.

Unverified cases may be retained for historical inspection but must not be presented as validated engineering knowledge.

Implement deduplication, versioning, invalidation and provenance tracking.

## 7.8 Integration with laws.py

Do not place the entire ontology in laws.py.

Convert the existing file into a stable interface for Lex.

Expose operations such as:

- get_applicable_laws.
- classify_finding.
- retrieve_semantic_context.
- validate_evidence_structure.
- infer_policy_relationships.
- resolve_rule_conflicts.
- evaluate_acceptance_gates.
- retrieve_verified_precedents.
- explain_policy_application.

Keep ontology definitions, reasoning, graph persistence, validation and queries in dedicated modules.

## 7.9 Semantic correctness

OWL reasoning follows an open-world assumption.

The absence of a known violation does not establish compliance.

SHACL validation establishes whether graph structures satisfy configured shapes; it does not independently prove software correctness.

Use explicit verification states and deterministic acceptance gates for mandatory checks.

---

# 8. Counterfactual Debiasing Engine

## 8.1 Objective

Investigate whether a model's assessment changes when irrelevant attributes are modified while substantive evidence remains unchanged.

Do not assume that using different models automatically eliminates bias.

Implement counterfactual evaluation as an independent judicial auditing mechanism.

## 8.2 Double-blind deliberation

Inspired by LLM Council.

Before an assessment reaches a juror:

- Remove unnecessary model identity information.
- Remove provider branding.
- Replace candidate identifiers with anonymous identifiers.
- Remove unnecessary agent identity references.
- Normalize presentation formatting.
- Randomize candidate ordering.
- Prevent jurors from viewing other jurors' initial assessments.
- Prevent unnecessary exposure to historical popularity or reputation information.

The backend must retain the original identity mapping for provenance.

The user may inspect model identities after independent assessments are recorded.

Blindness applies to evaluation inputs, not to user-facing transparency.

Do not claim perfect anonymity, because stylistic patterns may reveal model identity.

## 8.3 Counterfactual transformation categories

Implement controlled transformations targeting:

### Identity bias

Change or remove irrelevant model and provider labels.

### Position bias

Change the ordering of candidate solutions, arguments or evidence items.

### Verbosity bias

Normalize non-substantive presentation differences without changing the actual argument.

### Authority bias

Remove unsupported authority cues, prestige labels or reputation claims.

### Anchoring bias

Compare independent evaluation with evaluation influenced by prior opinions.

### Framing sensitivity

Use validated, semantically equivalent presentation variants where practical.

### Self-preference bias

Investigate whether a model disproportionately favors its own outputs or outputs from its model family.

Do not modify substantive code behavior, requirements, evidence, policy applicability or the actual correctness of a candidate.

Treat transformations that cannot be established as meaning-preserving as exploratory rather than valid counterfactual tests.

## 8.4 Counterfactual evaluation protocol

For an eligible assessment:

1. Construct a canonical assessment package.
2. Identify irrelevant attributes.
3. Generate one or more controlled variants.
4. Preserve the underlying evidence and requirements.
5. Evaluate variants using the same model configuration.
6. Compare structured judgments.
7. Record judgment changes.
8. Compare against repeated unchanged-input evaluations when needed to estimate ordinary model variability.
9. Classify observed sensitivity.
10. Escalate significant discrepancies for independent evaluation.

Use deterministic transformations wherever possible.

Record randomization seeds and transformation metadata.

## 8.5 Counterfactual sensitivity metrics

Implement a judgment flip rate:

Flip Rate = Number of changed categorical judgments / Number of valid paired evaluations.

Implement an assessment deviation metric for structured numerical assessments.

For bounded scores, calculate the absolute difference between original and counterfactual assessments.

Track:

- Identity sensitivity.
- Position sensitivity.
- Framing sensitivity.
- Authority sensitivity.
- Assessment variance.
- Unchanged-input repeatability.
- Counterfactual judgment flip rate.

Do not interpret a single changed response as conclusive proof of systematic bias.

Report sample sizes, uncertainty and transformation validity.

## 8.6 Bias mitigation actions

When material sensitivity is detected:

- Request an additional independent assessment.
- Reduce reliance on the affected subjective assessment.
- Increase verification requirements where appropriate.
- Preserve contradictory assessments.
- Record the sensitivity in the case.
- Escalate unresolved claims.
- Return an inconclusive assessment when necessary.

Never automatically declare a model's assessment incorrect merely because it is sensitive to a transformation.

Bias detection must guide investigation, not replace correctness verification.

## 8.7 Adaptive execution

Counterfactual evaluation must not run exhaustively for every agent output.

Activate it when:

- A claim is materially disputed.
- A judgment affects a blocking decision.
- Jurors disagree significantly.
- A model exhibits historical sensitivity.
- The case is selected for research evaluation.
- The user requests an impartiality audit.
- The configured trial profile requires it.

Respect the case's inference and time budgets.

---

# 9. Neurosymbolic Reasoning with Defeasible Logic

## 9.1 Objective

Separate language-model interpretation from enforceable judicial reasoning.

The system must combine:

- Neural hypothesis generation.
- Ontological classification.
- Deterministic evidence.
- Strict rules.
- Defeasible rules.
- Exceptions.
- Rule priorities.
- Explicit conflict resolution.

Do not implement this as merely a collection of hardcoded if-else statements described as neurosymbolic reasoning.

Use a clearly defined rule representation and an inspectable inference mechanism.

## 9.2 Rule categories

### Strict rules

Rules that cannot be overridden within the configured policy.

Example:

A confirmed mandatory security violation prevents acquittal.

### Defeasible rules

Rules that normally apply but may be defeated by a stronger applicable rule or valid exception.

Example:

Prefer a solution with lower computational complexity when functional correctness is equivalent.

### Exceptions

Explicitly represented circumstances that defeat an applicable defeasible rule.

Example:

A more memory-intensive implementation may be acceptable when a mandatory latency requirement takes precedence and the configured memory budget is still satisfied.

### Rule priorities

Represent which rules take precedence when applicable conclusions conflict.

### Defeaters

Represent conditions that prevent a conclusion from being established without necessarily establishing its opposite.

Example:

An unreliable or invalid test oracle may prevent a failed test from establishing a confirmed defect.

## 9.3 Formal representation

Use a structured rule schema containing:

- Rule identifier.
- Rule version.
- Rule category.
- Antecedents.
- Conclusion.
- Applicable ontology classes.
- Required evidence types.
- Priority relationships.
- Exceptions.
- Severity.
- Enforcement scope.
- Human-readable explanation.

Represent strict and defeasible inference explicitly.

For example:

Strict rule:

ConfirmedBlockingDefect implies AcquittalProhibited.

Defeasible rule:

HigherMaintainability normally implies PreferredCandidate.

Exception:

MandatoryLatencyRequirement may defeat a maintainability preference when supported by valid performance evidence.

A defeasible preference must never override a mandatory strict acceptance gate.

## 9.4 Reasoning implementation

Implement a bounded, documented defeasible rule engine.

The engine must support:

- Forward inference.
- Applicability evaluation.
- Rule conflict detection.
- Priority resolution.
- Exception handling.
- Defeater evaluation.
- Explicit unknown states.
- Derivation traces.
- Rule-cycle detection.
- Termination guarantees within configured bounds.

Choose and document a specific defeasible reasoning semantics.

Do not claim support for a complete formal defeasible logic system unless the implementation actually provides it.

Use OWL-RL for monotonic semantic classification and a separate reasoning layer for defeasible conclusions.

Do not attempt to encode non-monotonic reasoning entirely through ordinary OWL subclass inference.

## 9.5 Selected symbolic verification

Integrate Z3 where appropriate for bounded and supported program properties.

Examples:

- Integer range constraints.
- Arithmetic invariants.
- Input-output conditions.
- Selected logical properties.
- Supported preconditions and postconditions.

Do not claim arbitrary Python program verification.

Record the assumptions, supported language subset, solver result and verification scope.

A solver timeout or unknown result must remain unknown.

## 9.6 Judicial derivation traces

Every policy conclusion must produce an inspectable derivation containing:

- Applied rule.
- Triggering facts.
- Evidence identifiers.
- Ontological classification.
- Conflicting rules.
- Applied exceptions.
- Priority resolution.
- Final conclusion.
- Unresolved assumptions.

These derivations must be available to the frontend as structured graph entities.

---

# 10. Dynamic Bayesian Reliability Calibration

## 10.1 Objective

Replace arbitrary model confidence and manually assigned trust scores with empirically grounded reliability estimates.

The system must maintain evolving reliability profiles for participating models.

Reliability must be contextual rather than a single universal model score.

## 10.2 Reliability dimensions

Maintain profiles by:

- Model identifier.
- Model version.
- Model family.
- Inference provider where relevant.
- Agent role.
- Programming language.
- Defect category.
- Task type.
- Verification domain.
- Evaluation configuration.

Example:

A model may perform well at identifying functional defects but poorly at evaluating security findings.

Do not generalize reliability across unrelated domains without sufficient evidence.

## 10.3 Beta-Bernoulli reliability model

For binary correctness observations, use a Beta prior:

Theta follows Beta(alpha, beta).

Where:

- Alpha represents accumulated success evidence plus prior strength.
- Beta represents accumulated failure evidence plus prior strength.

Initialize a documented weak prior, such as Beta(1,1), unless benchmark-derived priors are justified.

For independently verified correct assessments:

Alpha_new = Alpha_old + 1.

For independently verified incorrect assessments:

Beta_new = Beta_old + 1.

Posterior expected reliability:

E[Theta] = Alpha / (Alpha + Beta).

Compute credible intervals using the posterior distribution.

Store sample counts alongside all reliability estimates.

## 10.4 Reliability observation validity

Only update reliability using independently established outcomes.

Acceptable sources include:

- Labeled benchmark cases.
- Validated test oracles.
- Reproducible counterexamples.
- Independently confirmed defects.
- Appropriate symbolic verification.
- Reviewed ground-truth assessments.

Do not update model reliability based solely on:

- Majority jury agreement.
- Judge preference.
- Model self-reported confidence.
- Unverified historical verdicts.
- Agreement with another language model.
- Successful completion of an inference request.

Avoid circular evaluation.

The model must not establish its own ground truth.

## 10.5 Observation handling

Prevent duplicate observations from artificially inflating reliability.

Group correlated evaluations appropriately.

Track:

- Observation identifier.
- Ground-truth source.
- Case identifier.
- Model version.
- Role.
- Domain.
- Predicted assessment.
- Verified outcome.
- Observation validity.
- Timestamp.
- Evidence provenance.

Do not count repeated assessments of the same underlying case as independent observations without justification.

## 10.6 Dynamic calibration

Support versioned calibration snapshots.

When model versions or evaluation conditions change:

- Create a new reliability profile or appropriately separated version.
- Preserve historical observations.
- Avoid silently transferring all historical trust to a changed model.
- Consider hierarchical priors or controlled decay only as documented extensions.

Use the reliability snapshot available at the beginning of an assessment.

Apply new verified observations after the relevant evaluation is completed.

This prevents the current judgment from influencing its own weighting.

## 10.7 Jury weighting

Use contextual reliability to inform subjective assessment aggregation.

A possible aggregation mechanism is:

WeightedAssessment = Sum(weight_i × assessment_i) / Sum(weight_i).

Weights must consider:

- Relevant posterior reliability.
- Available sample size.
- Uncertainty.
- Model-family correlation.
- Domain compatibility.

Use conservative weighting when observations are sparse.

Never allow reliability weighting to override verified blocking evidence.

A highly reliable model can still be wrong in an individual case.

## 10.8 Calibration evaluation

Distinguish historical correctness estimation from probability calibration.

If models emit meaningful probabilistic predictions, evaluate those predictions separately using appropriate metrics such as:

- Brier score.
- Expected calibration error.
- Reliability diagrams.

Do not claim that a Beta posterior over historical correctness automatically calibrates all model-generated confidence scores.

## 10.9 Frontend requirements

Expose:

- Posterior mean.
- Credible interval.
- Verified observation count.
- Domain.
- Model version.
- Historical reliability progression.
- Correct and incorrect observations.
- Relevant bias measurements.
- Calibration snapshot identifier.

Never display invented reliability percentages.

For insufficient data, display an explicit insufficient-evidence state.

---

# 11. Computational Argumentation Theory

## 11.1 Objective

Replace unstructured agent conversations with a formal, persistent representation of judicial arguments.

Every substantive claim, objection, supporting argument and rebuttal should be represented as a structured entity.

The argumentation system must support both machine reasoning and interactive visualization.

## 11.2 Argument schema

Each argument should contain:

- Argument identifier.
- Case identifier.
- Trial round.
- Authoring agent.
- Model execution identifier.
- Target claim.
- Argument type.
- Premises.
- Conclusion.
- Supporting evidence.
- Referenced laws.
- Referenced code locations.
- Verification status.
- Creation timestamp.
- Provenance.

## 11.3 Argument relationships

Implement:

- Supports.
- Attacks.
- Rebuts.
- Undercuts.
- Contradicts.
- Challenges.
- Defends.
- Resolves.
- RequiresVerification.
- Supersedes.

Distinguish:

- Rebuttal: challenges an argument's conclusion.
- Undercut: challenges the validity of the inference or supporting evidence.
- Premise attack: challenges an argument's underlying assumptions.

## 11.4 Formal argumentation framework

Implement a documented argumentation framework inspired by Dung-style abstract argumentation.

Represent:

AF = (A, R)

Where:

- A is the set of arguments.
- R is the attack relation between arguments.

Use grounded semantics as an initial conservative acceptance mechanism for the abstract attack graph.

Represent argument labels such as:

- IN.
- OUT.
- UNDECIDED.

Maintain evidence support and semantic relationships in the richer argument graph.

Do not claim that a standard Dung attack-only framework directly models all support relationships.

If bipolar or structured argumentation is introduced, define its semantics separately.

An accepted argument is not automatically a proven software fact.

Argument acceptance must remain distinct from deterministic verification.

## 11.5 Evidence-grounded argument evaluation

Before an argument can establish a confirmed finding:

- Validate its premises.
- Check evidence provenance.
- Verify the referenced code revision.
- Evaluate the applicable policy.
- Determine whether the evidence actually supports the conclusion.
- Resolve valid objections.
- Record unresolved uncertainty.

The argumentation engine should inform judicial deliberation and identify unresolved disputes.

The verdict engine remains responsible for mandatory acceptance conditions.

## 11.6 Argument graph generation

Generate graph nodes for:

- Claims.
- Counterclaims.
- Evidence.
- Tests.
- Laws.
- Agents.
- Code artifacts.
- Objections.
- Rebuttals.
- Judicial resolutions.

Generate meaningful directed edges.

Every graph edge must explain the relationship it represents.

Do not generate decorative or fictional connections.

Graphs must derive from actual persisted case data.

---

# 12. Evidence hierarchy and evidence ledger

## 12.1 Objective

Establish a consistent mechanism for distinguishing verified facts from subjective model opinions.

Implement an evidence hierarchy that prioritizes appropriate independently verified evidence.

Suggested categories:

1. Formal verification within explicit assumptions.
2. Reproducible execution with validated test oracles.
3. Deterministic analysis with documented limitations.
4. Relevant verified precedents.
5. Independent model corroboration.
6. Individual model opinion.

This is a contextual hierarchy, not an unconditional numerical ranking.

A proof of an irrelevant property must not override a valid test demonstrating a required behavior failure.

A static analyzer warning must not automatically establish exploitability.

Evidence authority depends on relevance, validity, scope and provenance.

## 12.2 Evidence schema

Each evidence record must contain:

- Evidence identifier.
- Case identifier.
- Trial round.
- Artifact identifier.
- Artifact content hash.
- Code revision identifier.
- Claim identifier.
- Evidence type.
- Tool or model identifier.
- Tool version.
- Verification method.
- Input parameters.
- Execution environment.
- Observed result.
- Expected result where applicable.
- Verification status.
- Scope.
- Limitations.
- Timestamp.
- Provenance.
- Supporting artifacts.

## 12.3 Evidence states

Support:

- Submitted.
- Pending verification.
- Verified.
- Refuted.
- Disputed.
- Invalidated.
- Superseded.
- Inconclusive.
- Execution failed.
- Not applicable.

Never conflate execution failure with test failure or successful verification.

## 12.4 Evidence integrity

Use append-only evidence records or versioned corrections.

Do not overwrite historical evidence when a case is revised.

Link every verification result to the exact code revision that was tested.

If the code changes, identify which earlier evidence remains applicable and which must be regenerated.

---

# 13. Agent architecture

Retain existing agent identities and introduce the selected new agents.

Not every backend subsystem should be implemented as an LLM agent.

Deterministic responsibilities must remain deterministic.

## 13.1 Archivist — Semantic knowledge and precedent retrieval

Type:

Primarily retrieval and symbolic processing, with optional bounded LLM assistance.

Responsibilities:

- Retrieve relevant verified precedents.
- Query Lex.
- Identify applicable laws.
- Retrieve historical defects.
- Retrieve successful repair strategies.
- Retrieve validated counterexamples.
- Construct structured context packages.
- Record retrieval provenance.

Inputs:

- Case requirements.
- Code metadata.
- Ontological concepts.
- Verification domain.

Outputs:

- Context package.
- Applicable laws.
- Relevant precedent identifiers.
- Retrieval explanations.
- Known limitations.

The Archivist must execute at an appropriate point in the primary workflow.

It must not retrieve irrelevant context merely to increase prompt size.

## 13.2 Investigator — Input interpretation

Type:

Optional multimodal agent.

Responsibilities:

- Interpret uploaded screenshots or supported artifacts.
- Extract relevant information.
- Identify ambiguity.
- Convert observations into structured case context.

Activate only when required.

Do not send unnecessary visual artifacts to remote providers.

Clearly distinguish extracted observations from verified facts.

## 13.3 Defense — Code generation and repair

Type:

Remote language-model agent.

Responsibilities:

- Generate candidate implementations.
- Repair submitted code.
- Respond to confirmed findings.
- Submit counterarguments.
- Explain changes.
- Produce structured revisions.
- Address applicable requirements.

Inputs:

- Case requirements.
- Relevant laws.
- Retrieved precedents.
- Current code revision.
- Confirmed findings.
- Judicial instructions.

Outputs:

- Candidate artifact.
- Structured change summary.
- Requirement mapping.
- Counterarguments.
- Declared assumptions.

The Defense must not mark its own code as independently verified.

## 13.4 Prosecutor — Adversarial analysis

Type:

Independent remote language-model agent.

Responsibilities:

- Identify potential defects.
- Challenge implementation assumptions.
- Examine requirement coverage.
- Identify potential security and performance concerns.
- Submit structured claims.
- Request verification.

Each accusation must include:

- Claim identifier.
- Defect category.
- Referenced code location.
- Explanation.
- Suspected severity.
- Relevant requirement or law.
- Suggested verification method.

A prosecution claim is an allegation until independently supported.

## 13.5 Examiner — Adversarial test generation

Type:

Remote language-model agent combined with deterministic test-generation utilities.

Responsibilities:

- Generate unit tests.
- Generate boundary-condition tests.
- Generate property-based tests.
- Construct adversarial inputs.
- Generate regression tests.
- Investigate disputed claims.
- Propose counterexamples.

Use Hypothesis where appropriate.

Validate generated tests and their expected outcomes before treating them as authoritative evidence.

The Examiner must not be allowed to manufacture arbitrary expected results and use them to falsely convict a valid implementation.

Distinguish generated test hypotheses from validated test oracles.

## 13.6 Forensic Expert — Independent verification

Type:

Deterministic verification subsystem with optional LLM-assisted interpretation.

The Forensic Expert is not primarily another language model.

Responsibilities:

- Execute approved tests.
- Perform syntax validation.
- Perform static analysis.
- Perform security analysis.
- Perform type checking.
- Verify reproducible counterexamples.
- Measure selected performance characteristics.
- Produce structured evidence.
- Validate claim applicability.

Suggested tools:

- Python AST.
- Pytest.
- Hypothesis.
- Ruff.
- Bandit.
- Semgrep.
- mypy.
- Radon.
- timeit.
- tracemalloc.
- Z3 for supported properties.

Select tools according to case requirements and trial budgets.

The Forensic Expert must not fabricate or infer execution results when a tool cannot run.

## 13.7 Jury — Independent deliberation

Type:

Multiple independent remote language-model evaluators.

Responsibilities:

- Evaluate disputed claims.
- Evaluate ambiguous evidence.
- Assess competing interpretations.
- Participate in double-blind deliberation.
- Perform eligible counterfactual assessments.
- Submit independent structured evaluations.
- Preserve minority opinions.

Prefer diversity across model families where available.

Do not treat different providers serving the same model as independent model families.

Jurors must initially evaluate independently.

After initial assessments are recorded, optional peer review may occur.

Use Bayesian reliability profiles to inform subjective aggregation.

Jurors cannot override mandatory verified violations.

## 13.8 Judge — Evidence-grounded judicial synthesis

Type:

Remote language-model agent constrained by deterministic judicial infrastructure.

Responsibilities:

- Summarize relevant arguments.
- Interpret structured evidence.
- Explain applicable laws.
- Propose a judicial outcome.
- Identify unresolved disputes.
- Request additional verification.
- Recommend revisions.
- Produce a readable judicial explanation.

The Judge must not independently establish final acceptance.

Its proposed decision must be evaluated by the deterministic verdict engine.

If the proposed decision conflicts with mandatory verified evidence, reject or correct the proposed decision and record the conflict.

---

# 14. Adaptive Trial Orchestrator

## 14.1 Objective

Use LangGraph to dynamically determine which agents and mechanisms are necessary.

Do not execute the maximum-complexity workflow for every case.

## 14.2 Trial profiles

### Summary Trial

For simple, low-risk tasks.

Typical workflow:

- Context retrieval where relevant.
- Defense or submitted artifact.
- Prosecutor.
- Mandatory deterministic verification.
- Judge.
- Verdict engine.

### Standard Trial

For ordinary code generation, auditing and repair.

Typical workflow:

- Archivist.
- Investigator if required.
- Defense.
- Prosecutor.
- Examiner.
- Forensic Expert.
- Lex.
- Argumentation.
- Judge.
- Verdict engine.

### High Court

For complex, security-sensitive or materially disputed cases.

Typical workflow:

- Full semantic context retrieval.
- Adversarial analysis.
- Expanded test generation.
- Deterministic verification.
- Independent jury deliberation.
- Counterfactual bias evaluation.
- Bayesian-weighted subjective aggregation.
- Defeasible reasoning.
- Appeals where justified.
- Evidence-grounded adjudication.

### Custom Trial

Allow explicitly configured agent and verification selections.

Custom configuration must not bypass mandatory acceptance gates.

## 14.3 Routing criteria

Determine workflow using:

- Task type.
- Code complexity.
- Risk category.
- Applicable laws.
- Security sensitivity.
- Existing evidence.
- Claim severity.
- Disagreement.
- Verification coverage.
- Model availability.
- Remaining inference budget.
- Remaining execution budget.
- User preferences.

Use deterministic routing rules wherever possible.

If an LLM assists in classification, validate the result against configured constraints.

## 14.4 Dynamic graph execution

The workflow must support:

- Conditional branching.
- Parallel independent evaluations.
- Synchronization barriers.
- Retrial loops.
- Claim-specific investigation.
- Counterfactual evaluation branches.
- Jury escalation.
- Appeal handling.
- Safe early termination.
- Checkpointing.
- Pause and resume.
- Cancellation.

Every routing decision must emit an event containing:

- Source node.
- Destination node.
- Trigger.
- Decision reason.
- Relevant evidence.
- Applicable policy.
- Budget impact.
- Timestamp.

The frontend must be able to visualize the actual executed graph, not merely a static predefined workflow.

---

# 15. Complete case lifecycle

## Stage 1 — Case intake

Accept:

- Natural-language software requirements.
- Existing source code.
- Repair requests.
- Supported files.
- Supported visual artifacts.

Create a persistent case identifier.

Validate input size and supported formats.

## Stage 2 — Requirement normalization

Convert the request into:

- Functional requirements.
- Non-functional requirements.
- Constraints.
- Acceptance criteria.
- Verification scope.
- Declared assumptions.

Identify material ambiguity.

Do not silently invent requirements.

## Stage 3 — Context and ontology retrieval

The Archivist and Lex identify:

- Relevant concepts.
- Applicable laws.
- Historical precedents.
- Verification requirements.
- Known defect categories.

## Stage 4 — Trial selection

Select the appropriate trial profile.

Record the reason and resource budget.

## Stage 5 — Candidate preparation

For generation cases, the Defense creates an implementation.

For audit cases, preserve the submitted code as the initial artifact.

For repair cases, establish the original revision before generating changes.

## Stage 6 — Adversarial analysis

The Prosecutor submits structured claims.

The argumentation graph records the allegations and their relationships.

## Stage 7 — Examination

The Examiner generates relevant tests and counterexamples.

Validate test assumptions and expected outcomes.

## Stage 8 — Forensic verification

Execute appropriate deterministic tools in an isolated environment.

Record evidence linked to the exact artifact revision.

## Stage 9 — Ontological classification

Lex classifies confirmed and disputed findings.

Identify applicable policies and semantic relationships.

## Stage 10 — Argumentation and objections

The Defense may challenge allegations.

The argumentation engine records attacks, rebuttals, undercuts and supporting evidence.

Additional verification may be requested.

## Stage 11 — Jury escalation

Activate independent jury evaluation when required.

Anonymize evaluation packages.

Preserve independent initial assessments.

## Stage 12 — Counterfactual auditing

Run controlled counterfactual evaluations on eligible subjective judgments.

Record observed sensitivity and uncertainty.

## Stage 13 — Reliability-informed aggregation

Retrieve relevant Bayesian reliability snapshots.

Aggregate subjective assessments conservatively.

Preserve disagreement and minority opinions.

## Stage 14 — Defeasible reasoning

Evaluate applicable strict rules, defeasible rules, exceptions and priorities.

Generate inspectable derivation traces.

## Stage 15 — Judicial synthesis

The Judge proposes a decision and readable explanation.

## Stage 16 — Deterministic adjudication

Evaluate mandatory acceptance gates.

Determine the authoritative case outcome.

## Stage 17 — Retrial or appeal

If a repairable blocking defect exists, return the case to the Defense within the configured budget.

If a claim is disputed, initiate targeted investigation or appeal.

## Stage 18 — Finalization

Persist:

- Final artifact.
- Verdict.
- Verification scope.
- Unresolved findings.
- Evidence.
- Arguments.
- Rule derivations.
- Execution graph.
- Knowledge graph.
- Revision history.
- Model configurations.
- Resource consumption.

## Stage 19 — Memory and reliability updates

Update verified precedent memory only when appropriate.

Update model reliability only using independently verified observations.

Do not treat the final verdict itself as automatic ground truth.

---

# 16. Appeals and counterarguments

Implement appeals as structured judicial operations rather than arbitrary additional conversation.

An appeal must contain:

- Appeal identifier.
- Target claim or ruling.
- Appealing party.
- Grounds for appeal.
- Supporting argument.
- Referenced evidence.
- Requested action.
- Status.
- Resolution.

Supported appeal categories:

- Incorrect finding.
- Invalid evidence.
- Incorrect test oracle.
- Misapplied policy.
- Invalid rule priority.
- Unsupported conclusion.
- Missing contextual information.
- Alternative repair strategy.

Appeals may trigger:

- Targeted forensic verification.
- Additional Examiner tests.
- Ontological reclassification.
- Rule conflict reevaluation.
- Independent jury review.
- Revised judicial explanation.

Enforce maximum appeal depth and resource budgets.

Preserve all historical rulings.

A successful appeal must supersede the relevant ruling without deleting its historical record.

---

# 17. Deterministic Verdict Engine

The final verdict engine must be separate from the Judge LLM.

Support the following outcomes.

## Acquitted

All configured mandatory acceptance gates are satisfied within the explicitly declared verification scope.

This does not mean the software is universally bug-free.

## Conditionally Approved

Mandatory acceptance requirements are satisfied, but non-blocking findings or explicitly permitted conditions remain.

## Guilty / Revision Required

One or more independently confirmed blocking defects or mandatory policy violations exist.

## Inconclusive

The available evidence is insufficient to establish a required conclusion.

## Mistrial

The case cannot be completed reliably because of infrastructure failure, invalid execution conditions, irrecoverable state or another documented operational issue.

## Cancelled

The user or system explicitly cancelled the trial.

Mandatory acceptance gates may include:

- Valid artifact.
- Required syntax checks.
- Mandatory test execution.
- Required test outcomes.
- Applicable security policies.
- Required verification scope.
- No unresolved confirmed blocking defects.
- Valid evidence provenance.

Maximum revision count must never imply acquittal.

Budget exhaustion must result in an appropriate unresolved outcome.

Every final verdict must include:

- Verdict category.
- Supporting evidence identifiers.
- Applied law identifiers.
- Satisfied gates.
- Failed gates.
- Unknown gates.
- Unresolved findings.
- Verification scope.
- Limitations.
- Judge explanation.
- Deterministic decision trace.

---

# 18. Provider-independent remote inference gateway

## 18.1 Objective

Remove direct dependency between agent implementations and a particular inference provider.

Retain the existing Groq integration as a supported adapter.

Introduce an extensible model runtime abstraction.

Potential providers include:

- Groq.
- Hugging Face Inference Providers.
- OpenRouter.
- Together AI.
- Fireworks AI.

Do not integrate every provider unnecessarily.

Initially implement the existing provider and one additional configurable adapter where feasible.

## 18.2 Model registry

Each model profile should include:

- Model identifier.
- Model family.
- Model version.
- Provider.
- Open-weight or proprietary classification.
- License information where available.
- Supported capabilities.
- Context limitations.
- Structured-output support.
- Vision support.
- Rate-limit information where available.
- Configured agent roles.
- Reliability profile references.

Do not hardcode assumptions about provider availability.

## 18.3 Inference interface

Define a common asynchronous interface supporting:

- Structured generation.
- Text generation.
- Streaming where supported.
- Model configuration.
- Timeout handling.
- Token usage.
- Request metadata.
- Cancellation where supported.
- Error normalization.

Use provider-independent Pydantic response contracts.

Validate all model outputs before they enter judicial state.

## 18.4 Model assignment

Assign models based on:

- Role requirements.
- Supported capabilities.
- Relevant reliability.
- Model-family diversity.
- Availability.
- Cost.
- Latency.
- Context requirements.

Do not permanently assign a model to a role solely based on reputation.

Allow configurable assignments.

## 18.5 Provider security and privacy

Keep provider credentials server-side.

Never expose API keys to the frontend.

Do not silently transmit user code to additional providers during failover.

Provider routing must respect the configured data-sharing policy.

Implement secret detection and appropriate redaction where practical.

Record which provider received which authorized artifact.

---

# 19. Remote isolated verification infrastructure

The Forensic Expert must execute untrusted code only in an appropriately isolated environment.

Do not execute arbitrary user-generated code directly inside the FastAPI process.

Use a dedicated sandbox worker or a suitable managed sandbox service.

Required controls:

- Network disabled by default.
- CPU limits.
- Memory limits.
- Execution timeout.
- Process limits.
- Restricted filesystem.
- Temporary execution directories.
- No access to application credentials.
- No host Docker socket exposure.
- No privileged execution.
- Controlled dependency availability.
- Output size limits.
- Cleanup after execution.

Use stronger isolation appropriate to the threat model.

Ordinary Docker isolation alone must not be represented as a complete security boundary for hostile multi-tenant workloads.

Do not automatically install arbitrary dependencies requested by untrusted code.

Record the execution environment and tool versions.

If secure remote execution is unavailable, disable live untrusted-code execution and provide clearly labeled replayable demonstrations until a suitable sandbox is configured.

---

# 20. Recommended backend directory structure

Use the existing repository conventions where practical.

The following is the target logical structure, not a requirement to unnecessarily split every small function into a separate file.

```text
llm_court/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── api/
│   │   │   ├── dependencies.py
│   │   │   └── v1/
│   │   │       ├── router.py
│   │   │       └── endpoints/
│   │   │           ├── cases.py
│   │   │           ├── trials.py
│   │   │           ├── events.py
│   │   │           ├── evidence.py
│   │   │           ├── arguments.py
│   │   │           ├── appeals.py
│   │   │           ├── graphs.py
│   │   │           ├── precedents.py
│   │   │           ├── constitution.py
│   │   │           ├── models.py
│   │   │           ├── reliability.py
│   │   │           └── research.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── exceptions.py
│   │   │   ├── logging.py
│   │   │   └── limits.py
│   │   │
│   │   ├── court/
│   │   │   ├── graph.py
│   │   │   ├── state.py
│   │   │   ├── contracts.py
│   │   │   │
│   │   │   ├── orchestration/
│   │   │   │   ├── orchestrator.py
│   │   │   │   ├── routing.py
│   │   │   │   ├── trial_profiles.py
│   │   │   │   ├── budgets.py
│   │   │   │   ├── checkpoints.py
│   │   │   │   └── lifecycle.py
│   │   │   │
│   │   │   ├── roles/
│   │   │   │   ├── base.py
│   │   │   │   ├── archivist.py
│   │   │   │   ├── investigator.py
│   │   │   │   ├── defense.py
│   │   │   │   ├── prosecutor.py
│   │   │   │   ├── examiner.py
│   │   │   │   ├── forensic_expert.py
│   │   │   │   ├── juror.py
│   │   │   │   └── judge.py
│   │   │   │
│   │   │   ├── tools/
│   │   │   │   └── laws.py
│   │   │   │
│   │   │   ├── ontology/
│   │   │   │   ├── definitions/
│   │   │   │   │   ├── court.ttl
│   │   │   │   │   ├── software.ttl
│   │   │   │   │   ├── evidence.ttl
│   │   │   │   │   ├── argumentation.ttl
│   │   │   │   │   ├── governance.ttl
│   │   │   │   │   └── reliability.ttl
│   │   │   │   ├── shapes/
│   │   │   │   │   └── validation.ttl
│   │   │   │   ├── reasoner.py
│   │   │   │   ├── graph_store.py
│   │   │   │   ├── validator.py
│   │   │   │   ├── queries.py
│   │   │   │   └── entity_mapper.py
│   │   │   │
│   │   │   ├── retrieval/
│   │   │   │   ├── og_rag.py
│   │   │   │   ├── semantic_search.py
│   │   │   │   ├── graph_retrieval.py
│   │   │   │   ├── reranker.py
│   │   │   │   ├── context_builder.py
│   │   │   │   └── precedent_manager.py
│   │   │   │
│   │   │   ├── debiasing/
│   │   │   │   ├── anonymizer.py
│   │   │   │   ├── transformations.py
│   │   │   │   ├── counterfactuals.py
│   │   │   │   ├── evaluator.py
│   │   │   │   ├── metrics.py
│   │   │   │   └── mitigation.py
│   │   │   │
│   │   │   ├── reliability/
│   │   │   │   ├── bayesian.py
│   │   │   │   ├── observations.py
│   │   │   │   ├── calibration.py
│   │   │   │   ├── weighting.py
│   │   │   │   └── snapshots.py
│   │   │   │
│   │   │   ├── argumentation/
│   │   │   │   ├── graph.py
│   │   │   │   ├── semantics.py
│   │   │   │   ├── attacks.py
│   │   │   │   ├── evaluation.py
│   │   │   │   └── resolution.py
│   │   │   │
│   │   │   ├── reasoning/
│   │   │   │   ├── rules/
│   │   │   │   │   ├── security.yaml
│   │   │   │   │   ├── correctness.yaml
│   │   │   │   │   └── performance.yaml
│   │   │   │   ├── defeasible.py
│   │   │   │   ├── priorities.py
│   │   │   │   ├── exceptions.py
│   │   │   │   ├── conflicts.py
│   │   │   │   └── derivations.py
│   │   │   │
│   │   │   ├── verification/
│   │   │   │   ├── registry.py
│   │   │   │   ├── static_analysis.py
│   │   │   │   ├── security_analysis.py
│   │   │   │   ├── type_checking.py
│   │   │   │   ├── test_execution.py
│   │   │   │   ├── property_testing.py
│   │   │   │   ├── symbolic.py
│   │   │   │   ├── profiling.py
│   │   │   │   └── sandbox_client.py
│   │   │   │
│   │   │   └── adjudication/
│   │   │       ├── evidence_ledger.py
│   │   │       ├── evidence_hierarchy.py
│   │   │       ├── jury_consensus.py
│   │   │       ├── acceptance_gates.py
│   │   │       ├── appeals.py
│   │   │       ├── verdict.py
│   │   │       └── explanations.py
│   │   │
│   │   ├── inference/
│   │   │   ├── gateway.py
│   │   │   ├── registry.py
│   │   │   ├── routing.py
│   │   │   ├── contracts.py
│   │   │   ├── usage.py
│   │   │   ├── cache.py
│   │   │   └── providers/
│   │   │       ├── base.py
│   │   │       ├── groq.py
│   │   │       └── secondary.py
│   │   │
│   │   ├── services/
│   │   │   ├── case_service.py
│   │   │   ├── trial_service.py
│   │   │   ├── artifact_service.py
│   │   │   ├── memory_service.py
│   │   │   ├── graph_service.py
│   │   │   └── event_service.py
│   │   │
│   │   ├── db/
│   │   │   ├── session.py
│   │   │   ├── models/
│   │   │   └── repositories/
│   │   │
│   │   ├── schemas/
│   │   │   ├── cases.py
│   │   │   ├── agents.py
│   │   │   ├── evidence.py
│   │   │   ├── arguments.py
│   │   │   ├── verdicts.py
│   │   │   ├── graphs.py
│   │   │   └── events.py
│   │   │
│   │   ├── observability/
│   │   │   ├── events.py
│   │   │   ├── tracing.py
│   │   │   └── metrics.py
│   │   │
│   │   └── research/
│   │       ├── benchmarks.py
│   │       ├── baselines.py
│   │       ├── experiments.py
│   │       ├── ablations.py
│   │       └── evaluation_metrics.py
│   │
│   ├── migrations/
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── security/
│   │   ├── evaluation/
│   │   └── fixtures/
│   ├── pyproject.toml
│   └── Dockerfile
│
├── sandbox_worker/
│   ├── worker.py
│   ├── execution.py
│   ├── isolation.py
│   ├── contracts.py
│   └── Dockerfile
│
├── frontend/
│
├── docs/
│   ├── architecture/
│   ├── ontology/
│   ├── reasoning/
│   ├── api/
│   ├── security/
│   └── research/
│
├── examples/
│   ├── cases/
│   └── recorded_trials/
│
├── .github/workflows/
├── docker-compose.yml
├── .env.example
└── README.md
```

Consolidate modules where it improves maintainability.

Do not create empty placeholder files simply to match the proposed directory tree.

---

# 21. Persistent data architecture

Use PostgreSQL as the primary transactional database.

Use pgvector for semantic retrieval.

Implement appropriate relational entities for:

- Cases.
- Case requirements.
- Trials.
- Trial rounds.
- Agent executions.
- Model executions.
- Code artifacts.
- Code revisions.
- Claims.
- Arguments.
- Argument relationships.
- Evidence.
- Verification runs.
- Test cases.
- Policy definitions.
- Rule versions.
- Rule derivations.
- Ontology assertions.
- Appeals.
- Verdicts.
- Precedents.
- Embeddings.
- Model profiles.
- Reliability observations.
- Calibration snapshots.
- Counterfactual evaluations.
- Execution events.
- Research experiments.

Use stable identifiers and foreign-key relationships.

Use JSONB where flexible structured payloads are appropriate, but do not store the entire system as unstructured JSON.

Ensure transactional consistency.

Persist state changes and corresponding execution events reliably.

Implement database migrations using the repository's existing migration framework.

---

# 22. Structured agent communication

All agents must communicate using validated structured outputs.

Define Pydantic contracts for:

- CaseContext.
- RequirementSet.
- CandidateArtifact.
- AgentExecution.
- Claim.
- Counterargument.
- TestProposal.
- VerificationRequest.
- EvidenceRecord.
- JuryAssessment.
- CounterfactualAssessment.
- RuleDerivation.
- AppealRequest.
- ProposedVerdict.
- FinalVerdict.

Every agent response must be validated.

Invalid responses must trigger bounded recovery or an explicit failure state.

Do not allow arbitrary model output to directly modify database state, invoke unrestricted tools or change mandatory policies.

Use typed LangGraph state.

Keep large artifacts outside graph state where practical and reference them through stable identifiers.

---

# 23. API architecture

Implement versioned REST APIs and real-time event streaming.

Suggested endpoints:

### Cases

- POST /api/v1/cases
- GET /api/v1/cases
- GET /api/v1/cases/{case_id}
- GET /api/v1/cases/{case_id}/summary

### Trials

- POST /api/v1/cases/{case_id}/trials
- GET /api/v1/trials/{trial_id}
- POST /api/v1/trials/{trial_id}/pause
- POST /api/v1/trials/{trial_id}/resume
- POST /api/v1/trials/{trial_id}/cancel

### Evidence and artifacts

- GET /api/v1/cases/{case_id}/evidence
- GET /api/v1/evidence/{evidence_id}
- GET /api/v1/cases/{case_id}/revisions
- GET /api/v1/revisions/{revision_id}
- GET /api/v1/revisions/{revision_id}/diff

### Arguments and appeals

- GET /api/v1/cases/{case_id}/arguments
- GET /api/v1/arguments/{argument_id}
- POST /api/v1/cases/{case_id}/appeals
- GET /api/v1/appeals/{appeal_id}

### Graphs

- GET /api/v1/cases/{case_id}/graphs/execution
- GET /api/v1/cases/{case_id}/graphs/knowledge
- GET /api/v1/cases/{case_id}/graphs/arguments
- GET /api/v1/cases/{case_id}/graphs/revisions
- GET /api/v1/graphs/entities/{entity_id}/neighbors

### Intelligence

- GET /api/v1/models
- GET /api/v1/models/{model_id}
- GET /api/v1/models/{model_id}/reliability
- GET /api/v1/models/{model_id}/bias-evaluations

### Knowledge and constitution

- GET /api/v1/precedents
- POST /api/v1/precedents/search
- GET /api/v1/constitution/laws
- GET /api/v1/constitution/graph
- GET /api/v1/constitution/laws/{law_id}

### Events

- GET /api/v1/cases/{case_id}/events
- GET /api/v1/cases/{case_id}/events/stream

### Research

- POST /api/v1/research/experiments
- GET /api/v1/research/experiments
- GET /api/v1/research/experiments/{experiment_id}

Long-running trial execution must not block the initial case submission response.

Return a case identifier and execution status promptly.

Use a durable background execution mechanism appropriate to the deployment environment.

Do not rely exclusively on an in-memory background task for recoverable long-running trials.

---

# 24. Event-driven observability

The future frontend must be capable of displaying every meaningful system action.

Implement a persistent event stream using Server-Sent Events or an appropriate equivalent.

Each event must contain:

- Event identifier.
- Sequence number.
- Case identifier.
- Trial identifier.
- Trial round.
- Event type.
- Actor.
- Model identifier where applicable.
- Related entity identifiers.
- Human-readable summary.
- Structured technical payload.
- Timestamp.
- Execution status.

Supported event types should include:

- Case created.
- Requirements normalized.
- Trial selected.
- Agent started.
- Agent completed.
- Agent failed.
- Precedent retrieved.
- Law applied.
- Candidate generated.
- Claim submitted.
- Objection raised.
- Test generated.
- Verification started.
- Evidence recorded.
- Finding confirmed.
- Finding refuted.
- Jury activated.
- Independent assessment submitted.
- Counterfactual generated.
- Sensitivity detected.
- Reliability snapshot selected.
- Rule conflict detected.
- Exception applied.
- Rule derivation completed.
- Appeal submitted.
- Appeal resolved.
- Revision requested.
- Revision generated.
- Verdict proposed.
- Verdict finalized.
- Budget exhausted.
- Trial paused.
- Trial resumed.
- Trial cancelled.

Support event replay and reconnection.

The frontend must be able to reconstruct a historical trial from persisted events.

Expose concise decision explanations, tool results, structured arguments and derivation traces.

Do not fabricate or claim access to hidden model chain-of-thought.

---

# 25. Graph-native backend contracts

The future frontend will use a graph-native architecture.

Provide four synchronized graph representations for each case.

## 25.1 Execution graph

Represents actual agent execution, system components, conditional branches, routing decisions, parallel operations and retrial loops.

Each node must explain:

- What it does.
- Why it was activated.
- Its inputs.
- Its outputs.
- Its execution status.
- Its model or tool.
- Its relationship to the case.

Each edge must explain why execution transitioned between nodes.

## 25.2 Knowledge graph

Represents semantic relationships between:

- Cases.
- Requirements.
- Agents.
- Models.
- Code artifacts.
- Code revisions.
- Functions.
- Claims.
- Evidence.
- Tests.
- Laws.
- Precedents.
- Arguments.
- Verdicts.

Code-related nodes must reference the exact file, revision and relevant source range where available.

## 25.3 Argument graph

Represents:

- Claims.
- Supporting arguments.
- Counterarguments.
- Attacks.
- Rebuttals.
- Undercuts.
- Objections.
- Evidence.
- Judicial resolutions.

Expose argumentation labels and verification states separately.

## 25.4 Revision graph

Represents:

- Original code.
- Candidate revisions.
- Confirmed findings.
- Repair attempts.
- Rejected revisions.
- Alternative proposals.
- Appeals.
- Accepted revisions.

## 25.5 Common graph schema

Each node should contain:

- Stable identifier.
- Entity type.
- Display label.
- Concise explanation.
- Purpose.
- Status.
- Related artifact identifiers.
- Metadata.
- Provenance.
- Available inspection actions.

Each edge should contain:

- Stable identifier.
- Source.
- Target.
- Relationship type.
- Human-readable relationship label.
- Explanation.
- Direction.
- Provenance.
- Asserted or inferred classification.

All graphs must derive from real backend state.

Support bounded subgraph retrieval, filtering and neighborhood expansion.

Do not send the entire historical knowledge graph to the browser unnecessarily.

The graph infrastructure must support the future UI's synchronized center workspace and contextual right-side inspector.

---

# 26. Research and evaluation framework

The project must demonstrate measurable engineering and research value.

Implement a reproducible evaluation framework.

## 26.1 Baselines

Compare:

- Single-model code generation.
- Single-model self-reflection.
- Conventional LLM-as-a-judge.
- LLM Council-inspired peer evaluation.
- Existing LLM Court architecture.
- LLM Court with deterministic verification.
- LLM Court with the complete judicial intelligence architecture.

Where possible, compare systems under equivalent model configurations, task sets and resource budgets.

## 26.2 Ablation studies

Evaluate the contribution of:

- Ontology-Grounded RAG.
- Counterfactual debiasing.
- Defeasible reasoning.
- Bayesian reliability weighting.
- Computational argumentation.
- Examiner-generated tests.
- Deterministic verification.
- Independent jury deliberation.
- Verified precedent memory.

Do not assume that every mechanism improves every metric.

Record negative and inconclusive results.

## 26.3 Benchmark candidates

Consider:

- HumanEval.
- HumanEval+.
- MBPP.
- MBPP+.
- Selected EvalPlus benchmarks.
- Curated security cases.
- Curated policy conflict cases.
- Synthetic counterfactual evaluation cases.
- Hand-validated adversarial software defects.

Separate development cases, calibration cases and held-out evaluation cases.

Prevent benchmark leakage into precedent memory during evaluation.

## 26.4 Correctness metrics

Measure:

- Functional correctness.
- Defect detection precision.
- Defect detection recall.
- False acquittal rate.
- False conviction rate.
- Repair success rate.
- Regression rate.
- Verification coverage.
- Inconclusive outcome rate.

Define each metric precisely.

Report denominators and verification scope.

## 26.5 Bias metrics

Measure:

- Counterfactual judgment flip rate.
- Position sensitivity.
- Identity sensitivity.
- Framing sensitivity.
- Self-preference indicators.
- Unchanged-input assessment variability.
- Inter-model disagreement.
- Minority opinion preservation.

## 26.6 Reliability metrics

Measure:

- Posterior reliability.
- Credible intervals.
- Verified observation count.
- Domain-specific correctness.
- Reliability progression.
- Calibration error where applicable.
- Performance under sparse observations.

## 26.7 System metrics

Measure:

- End-to-end latency.
- Agent execution latency.
- Number of inference calls.
- Token consumption.
- Estimated inference cost where known.
- Verification execution time.
- Ontology reasoning time.
- Retrieval latency.
- Resource consumption.
- Failure recovery.
- Trial completion rate.

## 26.8 Research integrity

Do not populate the Research Lab with fabricated benchmark results.

Provide actual measured results or clearly labeled example fixtures.

The central research question is:

Can an evidence-grounded, ontology-aware, bias-audited multi-agent judicial architecture improve software verification reliability and reduce the influence of subjective model judgment compared with conventional multi-model deliberation?

---

# 27. Testing requirements

Implement comprehensive automated tests.

## Unit tests

Cover:

- Ontology classification.
- Semantic retrieval filtering.
- SHACL validation.
- Defeasible rule applicability.
- Rule priorities.
- Exceptions.
- Defeaters.
- Rule conflict resolution.
- Bayesian updates.
- Credible interval calculation.
- Observation deduplication.
- Counterfactual transformations.
- Bias metric calculation.
- Argumentation semantics.
- Evidence validation.
- Acceptance gates.
- Trial routing.

## Integration tests

Cover:

- Complete case lifecycle.
- Agent communication.
- Provider adapters.
- Database persistence.
- Graph generation.
- Event streaming.
- Retrial loops.
- Appeals.
- Checkpoint recovery.
- Precedent updates.
- Reliability updates.

## Security tests

Cover:

- Untrusted code execution restrictions.
- Credential isolation.
- Input validation.
- Unauthorized tool invocation.
- Prompt injection through code and retrieved documents.
- Oversized artifacts.
- Malicious dependency requests.
- Invalid model output.
- Provider credential exposure.

## Critical judicial invariants

Explicitly test:

- A verified blocking violation prevents acquittal.
- Missing mandatory evidence cannot establish successful verification.
- Revision exhaustion does not imply acquittal.
- Majority opinion cannot override mandatory verified evidence.
- Unverified historical cases cannot become authoritative precedents.
- Model reliability cannot be updated from unsupported model opinions.
- Counterfactual transformations preserve substantive case information.
- Evidence cannot be incorrectly transferred between incompatible code revisions.
- Rule exceptions cannot override non-defeasible mandatory constraints.
- Failed verification infrastructure cannot be represented as a passed test.
- Historical arguments and rulings remain inspectable after revisions.

Use mocked providers for deterministic automated tests.

Clearly separate mocked integration tests from actual live inference evaluations.

---

# 28. Deployment and infrastructure

Prefer a lightweight cloud-compatible architecture.

Suggested deployment:

- Frontend: React-based static web application.
- API: FastAPI on a suitable managed CPU hosting platform.
- Database: Managed PostgreSQL with pgvector.
- Model inference: Remote managed providers.
- Verification: Dedicated isolated remote execution infrastructure.
- Event streaming: FastAPI SSE.
- Artifact storage: Appropriate persistent object storage or bounded database-backed storage.

Do not require GPU hosting for the core backend.

Keep provider configuration modular.

Use environment variables and documented configuration.

Provide:

- .env.example.
- Docker-based development setup.
- Database migrations.
- Deployment documentation.
- Health checks.
- Readiness checks.
- Configuration validation.
- Resource limits.
- Secure defaults.

Provide a lightweight demonstration mode that replays actual recorded or explicitly synthetic trial fixtures without consuming inference credits.

---

# 29. Implementation sequence

Implement the entire architecture through internally managed milestones.

## Milestone 1 — Existing system stabilization

- Audit the repository.
- Fix graph reachability.
- Fix case termination semantics.
- Fix unverified memory persistence.
- Introduce structured contracts.
- Establish baseline tests.

## Milestone 2 — Inference and execution infrastructure

- Implement provider abstraction.
- Implement model registry.
- Implement resource budgets.
- Implement durable case execution.
- Implement event persistence and streaming.
- Establish isolated verification interfaces.

## Milestone 3 — Semantic intelligence

- Implement Lex.
- Implement ontology definitions.
- Implement laws.py integration.
- Implement OG-RAG.
- Implement verified precedent memory.
- Implement semantic graph persistence.

## Milestone 4 — Evidence and judicial verification

- Implement Examiner.
- Implement Forensic Expert.
- Implement evidence ledger.
- Implement evidence hierarchy.
- Implement deterministic acceptance gates.

## Milestone 5 — Formal judicial intelligence

- Implement computational argumentation.
- Implement defeasible reasoning.
- Implement rule priorities and exceptions.
- Implement derivation traces.
- Implement appeals.

## Milestone 6 — Impartiality and reliability

- Implement independent Jury.
- Implement double-blind evaluation.
- Implement counterfactual debiasing.
- Implement Bayesian reliability calibration.
- Implement reliability-informed aggregation.

## Milestone 7 — Unified adaptive orchestration

- Integrate all mechanisms into LangGraph.
- Implement adaptive trial profiles.
- Implement retrial and appeal routing.
- Implement checkpointing.
- Implement pause, resume and cancellation.
- Validate end-to-end judicial invariants.

## Milestone 8 — Frontend integration contracts

- Implement all required APIs.
- Implement graph endpoints.
- Implement contextual entity inspection.
- Implement replayable trial events.
- Implement model and reliability endpoints.
- Implement research endpoints.

## Milestone 9 — Research and validation

- Implement benchmark harness.
- Implement baselines.
- Implement ablations.
- Execute feasible experiments.
- Document actual results.
- Document unresolved limitations.

## Milestone 10 — Documentation and final stabilization

- Review architecture.
- Review security.
- Review dependency footprint.
- Review error handling.
- Complete documentation.
- Run available tests.
- Validate deployment configuration.

---

# 30. Frontend compatibility requirements

Do not independently invent a complete frontend visual identity during this backend implementation.

A separate detailed UI/UX specification will establish the final visual design.

However, ensure the backend supports the agreed interface direction.

The application will contain:

- A dedicated landing page.
- Overview.
- Cases.
- Unified case workspace.
- Precedents.
- Constitution.
- Intelligence.
- Research Lab.
- Settings.

The case workspace will contain:

- Collapsible left navigation.
- Interactive center proceedings.
- Contextual right inspector.
- Execution graph.
- Knowledge graph.
- Argument graph.
- Revision graph.
- Code inspection.
- Evidence inspection.
- Agent inspection.
- Trial replay.
- Human intervention.

The center panel must receive concise, understandable descriptions rather than raw technical logs.

Technical details must remain available through contextual inspection.

All visualizations must reflect real backend events and persistent entities.

Every graph node and relationship must have an understandable purpose and explanation.

---

# 31. Final implementation deliverables

Provide:

1. Updated working repository.
2. Refactored backend architecture.
3. Provider-independent inference gateway.
4. Complete agent architecture.
5. Lex ontological subsystem.
6. Ontology-Grounded RAG.
7. Advanced verified precedent memory.
8. Counterfactual Debiasing Engine.
9. Defeasible Reasoning Engine.
10. Bayesian Reliability Engine.
11. Computational Argumentation Engine.
12. Examiner and Forensic Expert.
13. Independent Jury.
14. Appeals and counterarguments.
15. Adaptive Trial Orchestrator.
16. Deterministic Verdict Engine.
17. Persistent evidence ledger.
18. Graph-native API contracts.
19. Event streaming and replay.
20. Database migrations.
21. Automated tests.
22. Research evaluation framework.
23. Deployment configuration.
24. Updated README.
25. Architecture and data-flow documentation.
26. Security and limitation documentation.
27. Recorded demonstration cases.
28. Final implementation report.

The final implementation report must distinguish:

- Existing functionality preserved.
- Existing functionality upgraded.
- New functionality implemented.
- Tests executed.
- Actual benchmark results.
- Mocked or demonstration-only functionality.
- Unavailable external dependencies.
- Remaining limitations.
- Deferred functionality.

---

# 32. Final execution instructions

Begin by auditing the existing repository.

Use the actual implementation as the source of truth.

Then proceed through all implementation milestones autonomously.

Do not stop after producing an architecture plan.

Do not stop after completing the first milestone.

Do not request routine approval between implementation phases.

Make reasonable engineering decisions when the requirements are sufficiently clear.

Document material architectural decisions and deviations.

Only request clarification when an essential requirement cannot be resolved from the repository or this specification.

Do not perform irreversible external deployment, incur charges, expose credentials or transmit private code to unauthorized providers without explicit authorization.

Implement real functionality rather than superficial scaffolding.

Avoid unnecessary abstractions and excessive architectural fragmentation.

Do not add features merely to increase the number of technologies used.

Where an external service, credential or secure execution environment is unavailable, implement and test the corresponding integration contract, provide an explicitly labeled safe fallback, and document the blocker.

Do not pretend that an unavailable integration has been successfully tested.

Ensure the final architecture remains lightweight for the developer and end user.

The completed system should demonstrate a coherent integration of:

- Agentic AI.
- Adversarial intelligence.
- Ontology-Grounded RAG.
- Knowledge representation.
- Neurosymbolic reasoning.
- Defeasible logic.
- Counterfactual bias auditing.
- Bayesian reliability estimation.
- Computational argumentation.
- Deterministic software verification.
- Distributed remote inference.
- Graph-native explainability.
- Persistent verified engineering knowledge.

The ultimate objective is not to build a system in which multiple language models simply agree with each other.

The objective is to build a judicial intelligence system in which language models can disagree, challenge assumptions, present evidence, expose uncertainty, learn from verified historical outcomes and operate under independent, inspectable constraints.

Build LLM Court accordingly.

<!-- END APPENDIX A -->

---

