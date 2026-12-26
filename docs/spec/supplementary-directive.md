# LLM COURT — SUPPLEMENTARY IMPLEMENTATION, EXPERIENCE AND ENGINEERING DIRECTIVE

## 1. Role and relationship with the master plan

Act as a Principal AI Research Engineer, Senior Full-Stack Engineer, Software Architect, AI Reliability Researcher, Security Engineer, Product Designer and Interaction Design Specialist.

You have been provided with the following primary specification:

`LLM_COURT_CODEX_MASTER_PLAN.md`

This document contains the complete backend architecture, AI research mechanisms, frontend specification, design language, implementation milestones, security requirements and acceptance criteria for upgrading my existing LLM Court project.

Repository:

https://github.com/rudra-swnt-12/llm_court

The master plan remains the primary architectural specification.

This supplementary directive exists to:

- Address gaps in the master plan.
- Resolve implementation ambiguities.
- Strengthen frontend design quality and interaction.
- Establish additional practical user workflows.
- Improve research validity.
- Strengthen backend reliability and security.
- Ensure the completed project feels cohesive rather than like a collection of independently implemented features.

Do not interpret this directive as a replacement for the master plan.

Do not remove existing requirements from the master plan simply because they are not repeated here.

Where this directive strengthens an existing requirement, implement the stronger requirement. Where it introduces a genuine conflict, preserve the master plan's security and judicial invariants, document the conflict and resolve it conservatively.

The project name must remain **LLM Court**.

Do not rename, rebrand or recreate the project as LLM Court 2.0.

The objective is to develop an exceptional engineering and research-oriented portfolio project, not a commercial SaaS platform.

---

# PART I — IMPLEMENTATION GOVERNANCE

## 2. Integrate this directive into the repository

Before beginning implementation:

1. Read the master plan's governing sections.
2. Inspect the existing repository.
3. Identify requirements already implemented.
4. Identify requirements already covered by the master plan.
5. Identify genuinely new or strengthened requirements from this directive.
6. Integrate these requirements into the existing M0–M12 milestone structure.

Create:

`docs/spec/supplementary-directive.md`

Store this directive in that file.

Update `AGENTS.md` so future coding-agent sessions know that both specifications exist.

Extend the existing traceability system to include:

- Requirement identifier.
- Source specification.
- Relevant milestone.
- Implementation files.
- Associated tests.
- Implementation status.
- Validation status.
- Known limitations.

Do not create duplicate systems merely because the same requirement appears in multiple specifications.

Where functionality already exists, improve and validate it rather than rebuilding it unnecessarily.

## 3. Implementation autonomy

Implement the entire master plan and this supplementary directive.

Do not stop after:

- Repository inspection.
- Architecture planning.
- Creating an ExecPlan.
- Generating frontend mockups.
- Creating directory structures.
- Implementing placeholder interfaces.
- Completing only M0 or M1.

Use the master plan's milestone structure internally.

Proceed autonomously through M0–M12, subject to the defined security constraints, external-service approvals and genuine implementation blockers.

At each milestone:

1. Create or update its ExecPlan.
2. Implement the required functionality.
3. Execute relevant tests.
4. Resolve discovered defects.
5. Update documentation.
6. Record architectural decisions.
7. Update implementation status.
8. Commit completed work where repository permissions allow.
9. Continue to the next milestone.

Do not request routine approval for ordinary engineering or design decisions.

If a remote provider, API credential, paid service or deployment approval is unavailable, implement the necessary contracts, safe fallback behavior and offline tests. Clearly document the blocker and continue with independent work.

Never fabricate successful execution or external-service integration.

---

# PART II — FRONTEND DESIGN EXCELLENCE

## 4. Strengthen the Computational Judicial Brutalism design language

The frontend must follow the design language already established in Appendix B of the master plan.

The design is a deliberate combination of:

- Computational Judicial Modernism.
- Computational Neo-Brutalism.
- Editorial typography.
- Scientific information visualization.
- Structured investigative interfaces.
- Mechanical Intelligence Interaction.

The objective is to create an interface that communicates intelligence, authority, transparency, computational structure and investigative depth.

It must not resemble a generic AI SaaS dashboard.

The design should feel like an original software product built specifically for LLM Court.

### 4.1 Landing page design direction

The landing page should lean toward the editorial and architectural qualities of Computational Judicial Modernism, while incorporating the structural expressiveness of Computational Neo-Brutalism.

Prioritize:

- Oversized editorial typography.
- Deliberate asymmetric compositions.
- Strong alignment systems.
- Exposed structural grids.
- Flat surfaces.
- Fine structural borders.
- Architectural divisions.
- Restrained use of brass.
- Large areas of intentional negative space.
- Technical annotations.
- Section numbering.
- Interactive computational diagrams.
- Visually distinctive transitions between sections.

The landing page should feel closer to an interactive research publication or an exhibition of computational intelligence than a conventional software marketing website.

Avoid repetitive sections consisting of a heading, paragraph and three identical feature cards.

Every major section should have a distinct composition while remaining part of the same visual system.

### 4.2 Application design direction

The application should retain the same visual identity while emphasizing usability, information density and investigative efficiency.

The application must feel:

- Precise.
- Responsive.
- Intelligent.
- Structured.
- Expressive.
- Discoverable.
- Calm during complex investigations.

Use the established dark theme as the default and retain the complete ivory light theme.

The application should incorporate Neo-Brutalist structural elements through:

- Clearly defined panel boundaries.
- Visible information hierarchy.
- Strong typographic contrast.
- Geometric agent identifiers.
- Functional borders.
- Exposed relationships.
- Deliberate use of labels and metadata.

Do not use Neo-Brutalism as an excuse for visual clutter, unnecessarily thick borders or uncomfortable layouts.

### 4.3 Design anti-patterns

Avoid:

- Generic shadcn dashboards.
- Excessively rounded cards.
- Gradient-heavy AI landing pages.
- Glassmorphism.
- Neon cyberpunk interfaces.
- Unnecessary glowing elements.
- Generic chatbot layouts.
- Repetitive card grids.
- Excessive pill-shaped controls.
- Decorative graphs that do not represent information.
- Stock courtroom photographs.
- Gavels, wigs, scales and other literal courtroom clichés.
- Excessive animation.
- Interfaces that resemble developer logs rather than a usable application.

Radix and shadcn may be used as accessible component foundations, but their default visual appearance must be adapted to the LLM Court design system.

## 5. Establish a formal visual quality gate

Automated functional tests are insufficient to establish visual design quality.

An interface may pass every Playwright test and still have poor composition, weak hierarchy and generic styling.

Introduce a separate visual acceptance process for every major frontend milestone.

### 5.1 Visual evaluation dimensions

Evaluate each major page against:

| Dimension | Requirement |
|---|---|
| Composition | Intentional and balanced arrangement of information |
| Typography | Clear editorial, interface and technical hierarchy |
| Originality | Distinctive LLM Court visual identity |
| Information density | Appropriate amount of visible information |
| Visual hierarchy | Important information receives appropriate emphasis |
| Interaction | Controls communicate their purpose and state |
| Consistency | Shared visual language across all pages |
| Accessibility | Readable and navigable without unnecessary barriers |
| Responsiveness | Layout adapts without losing essential functionality |
| Motion | Purposeful and connected to system behavior |
| Graph readability | Relationships remain understandable |
| Polish | No visibly unfinished or placeholder experiences |

### 5.2 Mandatory visual inspection

For every major frontend milestone:

- Run the application.
- Open the actual rendered pages.
- Capture screenshots.
- Inspect the screenshots.
- Identify visual defects.
- Correct those defects.
- Repeat until the page satisfies the design requirements.

Test at minimum:

- 1440px desktop.
- 1280px laptop.
- 768px tablet.
- 390px mobile.

Inspect both light and dark themes.

Do not claim visual inspection occurred if screenshots or browser rendering were unavailable.

### 5.3 Design system documentation

Create a development-only component showcase or design-system reference using the existing frontend stack.

Include:

- Typography.
- Semantic colors.
- Buttons.
- Inputs.
- Navigation.
- Agent identifiers.
- Evidence states.
- Verdict states.
- Graph nodes.
- Graph edges.
- Inspector sections.
- Loading states.
- Error states.
- Empty states.
- Motion examples.
- Density variations.

Do not introduce a large additional component-development framework unless necessary.

The objective is to ensure visual consistency across the application.

---

# PART III — INTUITIVENESS AND INTERACTION

## 6. Make complexity progressively discoverable

LLM Court contains advanced technical concepts, but understanding those concepts must not be a prerequisite for using the application.

The interface must support three broad levels of understanding.

### Level 1 — Immediate understanding

The user should immediately understand:

- What is happening?
- Which agent is currently active?
- Why is it active?
- What has been discovered?
- What happens next?
- Does anything require my attention?

Use natural-language explanations.

Do not expose raw infrastructure terminology as the primary experience.

### Level 2 — Investigation

Users who want more detail should be able to inspect:

- Agent submissions.
- Model identities when disclosure is permitted.
- Evidence.
- Claims.
- Arguments.
- Tests.
- Code revisions.
- Relevant laws.
- Knowledge graph relationships.
- Routing decisions.

These details should be available through contextual interactions rather than requiring navigation through multiple unrelated pages.

### Level 3 — Research and engineering

Advanced users should be able to inspect:

- Formal rule derivations.
- Ontological assertions.
- Defeasible reasoning.
- Argumentation semantics.
- Bayesian distributions.
- Counterfactual sensitivity.
- Execution traces.
- Provider usage.
- Experimental configurations.
- Statistical uncertainty.

Keep this information accessible but do not force it into the default proceedings view.

The existing density modes must support this hierarchy.

## 7. Introduce Guided Investigation Mode

Implement an optional Guided Investigation Mode for first-time users and portfolio reviewers.

This is an interactive educational walkthrough built on the existing recorded-trial architecture.

It must not be a separate fake application.

### 7.1 Guided experience

A user should be able to select:

**Explore a Guided Trial**

The experience should guide them through a representative recorded investigation.

Suggested stages:

1. Understand the original requirement.
2. Inspect the Defense's proposed implementation.
3. Observe independent model deliberation.
4. Discover a disputed claim.
5. Examine deterministic evidence.
6. Explore the relevant ontology relationship.
7. Inspect a symbolic rule derivation.
8. Observe the resulting verdict.
9. Compare the repaired revision.
10. Understand the final assurance and remaining limitations.

Each stage should:

- Highlight the relevant interface element.
- Explain its purpose in plain language.
- Allow the user to inspect the underlying entity.
- Preserve access to the normal application.
- Support previous and next navigation.
- Allow skipping or exiting at any time.

Do not automatically play lengthy tutorials when the user first opens the application.

The guided mode should be optional, discoverable and resumable.

### 7.2 Recruiter-oriented demonstration

Provide a short demonstration path that can be understood in approximately two to five minutes.

It should demonstrate the central architectural distinction:

**Model agreement does not establish correctness. Independently verified evidence can overrule model consensus.**

The guided demonstration should require:

- No API credentials.
- No inference credits.
- No local AI computation.
- No live sandbox execution.
- No backend connection when using the static public demo.

Use actual recorded cases where available. Clearly identify synthetic cases and simulated model responses.

## 8. Strengthen contextual intelligence explanations

Every meaningful entity in LLM Court should be inspectable through a consistent explanation interface.

For each applicable entity, provide:

- What is this?
- Why does it exist?
- Why is it relevant to this case?
- What information created it?
- What does it affect?
- What supports or contradicts it?
- What can the user do with it?
- What remains uncertain?

Apply this to:

- Agents.
- Models.
- Execution nodes.
- Routing decisions.
- Claims.
- Evidence.
- Tests.
- Laws.
- Ontology relationships.
- Precedents.
- Jury assessments.
- Code revisions.
- Appeals.
- Verdicts.

Use existing structured backend records to generate these explanations.

Prefer deterministic explanation templates for deterministic operations.

Do not make an additional LLM request every time a user clicks a graph node.

Do not expose or fabricate hidden model chain-of-thought.

The objective is transparent, recorded decision-making and evidence provenance.

## 9. Strengthen graph-native interaction

The master plan already specifies the four principal graph systems. Preserve them.

This directive strengthens how they interact with one another and with the rest of the application.

### 9.1 Semantic navigation

Users should be able to navigate relationships through contextual actions.

Examples:

- Select a verdict and reveal its acceptance gates.
- Select a gate and reveal its applicable laws.
- Select a law and reveal the ontology classifications that made it applicable.
- Select a confirmed defect and reveal the verification evidence.
- Select evidence and navigate to the exact code revision and source range.
- Select an argument and reveal supporting and opposing arguments.
- Select a precedent and reveal the semantic retrieval path.
- Select a model assessment and reveal the associated reliability profile, where permitted.

The user should not lose their current investigative context while navigating these relationships.

### 9.2 Graph exploration controls

In addition to the existing graph requirements, support:

- Focus on selected entity.
- Expand immediate relationships.
- Collapse expanded branches.
- Filter by relationship type.
- Filter by entity type.
- Filter by verification status.
- Highlight paths between connected entities.
- Search within the current graph.
- Return to the original investigation focus.
- Breadcrumb navigation through explored entities.

Graph layouts should remain reasonably stable when new nodes are added.

Do not completely rearrange the entire graph whenever a single relationship appears.

### 9.3 Explain relationships, not only nodes

Every meaningful graph edge must communicate why the relationship exists.

For example:

- Claim C-04 is supported by Evidence E-07.
- Evidence E-07 verifies Revision REV-002.
- Finding F-03 is classified as a SecurityDefect.
- Law SEC-001 applies because F-03 is a confirmed blocking security defect.

Distinguish:

- Asserted relationships.
- Inferred relationships.
- Model-proposed relationships.
- Verified relationships.
- Disputed relationships.

Do not create semantic connections merely to make graphs appear more populated.

### 9.4 Graph accessibility

All essential graph information must also be available through accessible relationship lists or tables.

The user must be able to complete an investigation without relying exclusively on visual graph interaction.

## 10. Strengthen interaction feedback

Every user action must provide appropriate feedback.

This includes:

- Submitting a case.
- Confirming acceptance criteria.
- Requesting additional verification.
- Challenging a claim.
- Expanding a graph.
- Selecting an agent.
- Requesting an appeal.
- Pausing a trial.
- Cancelling a trial.
- Exporting a report.
- Changing a configuration.

Clearly distinguish:

- Action accepted.
- Action queued.
- Action executing.
- Action completed.
- Action rejected.
- Action unavailable.
- Action blocked by policy.
- Action waiting for resources.

Do not display optimistic success for judicial operations that have not actually completed.

### 10.1 Mechanical Intelligence Interaction

Use motion to communicate computational activity.

Examples:

- A relationship becomes highlighted when evidence supports a claim.
- An execution edge briefly activates when orchestration moves between nodes.
- A new argument branch appears when an objection is submitted.
- A confirmed defect receives a distinct state transition.
- A revision graph expands when a new immutable revision is created.
- A verdict becomes available when all required adjudication steps finish.

Animations should correspond to real state changes.

Do not invent fake progress or artificial delays to make the system appear more intelligent.

---

# PART IV — PRACTICAL APPLICATION WORKFLOWS

## 11. Establish distinct investigation modes

The master plan provides the underlying architecture for code generation, verification and repair.

Make the following modes explicit end-to-end workflows rather than variations of an unspecified case submission.

### 11.1 Generate

Purpose:

Generate a new implementation from user requirements and independently verify it.

Inputs:

- Natural-language requirements.
- Programming language.
- Acceptance criteria.
- Constraints.
- Optional examples.
- Optional user tests.
- Applicable policies.

Outputs:

- Generated implementation.
- Revision history.
- Verified findings.
- Verification report.
- Scoped verdict.

### 11.2 Audit

Purpose:

Investigate existing code without automatically modifying it.

Inputs:

- Existing code or selected files.
- Intended behavior.
- Verification scope.
- Applicable policies.
- Optional tests.

Outputs:

- Findings.
- Evidence.
- Risk classifications.
- Affected code locations.
- Recommended remediation.
- Scoped verdict.

The original code must remain unchanged.

The Defense may provide explanations or suggested fixes, but must not automatically create a replacement implementation in Audit mode.

Allow the user to explicitly transition an audited case into Repair mode.

### 11.3 Repair

Purpose:

Investigate existing code, produce corrective revisions and independently verify the changes.

Requirements:

- Preserve the original artifact.
- Diagnose before modifying.
- Associate every proposed repair with relevant findings.
- Generate minimal, justified changes where practical.
- Re-run mandatory checks against the new revision.
- Run applicable regression tests.
- Present a side-by-side diff.
- Identify unresolved defects.
- Allow exporting the repair.

Do not claim that a repair is successful merely because the model believes it fixed the problem.

### 11.4 Compare

Purpose:

Compare two or more candidate implementations against the same requirements.

Support a small, configurable number of candidates.

Evaluate candidates independently against:

- Mandatory correctness requirements.
- Security policies.
- Relevant performance constraints.
- Maintainability preferences.
- Verification evidence.

Only compare performance when measurements use compatible environments and conditions.

Use anonymous candidate identifiers during blind evaluation.

The system must be allowed to conclude:

- Candidate A is preferable.
- Candidate B is preferable.
- Both satisfy the defined requirements.
- Neither satisfies the requirements.
- Insufficient evidence exists to establish a preference.

Do not force a winner.

### 11.5 Policy Review

Purpose:

Evaluate existing code against a selected versioned set of engineering policies.

Examples:

- Secure coding.
- Input validation.
- Type safety.
- Maintainability.
- Dependency restrictions.
- Resource constraints.
- Project-specific engineering rules.

Use the existing Lex and Constitution architecture.

Clearly distinguish policy compliance from general functional correctness.

Passing a selected policy review must not imply that the implementation is bug-free.

## 12. Implement mode-aware backend contracts

Extend the existing case contracts with an explicit investigation mode.

Suggested values:

- `GENERATE`
- `AUDIT`
- `REPAIR`
- `COMPARE`
- `POLICY_REVIEW`

The selected mode must influence:

- Required input artifacts.
- Applicable acceptance gates.
- Agent activation.
- Whether code modification is permitted.
- Verification scope.
- Routing decisions.
- Budget estimation.
- Available user interventions.
- Final report contents.

Maintain one unified judicial architecture.

Do not build five independent orchestration systems.

Extend the existing adaptive orchestrator using mode-aware configuration and typed routing decisions.

For existing cases, introduce a safe migration or backward-compatible default.

Document the behavior.

## 13. Improve case intake

Create an intuitive case creation experience.

The user should first select what they want to accomplish rather than being presented with all possible technical settings.

Use progressive disclosure.

Suggested flow:

1. Select investigation mode.
2. Provide requirements or code.
3. Review the proposed acceptance criteria.
4. Select investigation depth.
5. Review provider permissions and estimated resource requirements.
6. Submit the case.

Advanced settings should be available but collapsed by default.

### 13.1 Acceptance criteria management

Extend the existing oracle-tier intake architecture to support:

- Confirmed criteria.
- Unconfirmed criteria.
- Ambiguous criteria.
- Contradictory criteria.
- Optional criteria.
- Mandatory criteria.
- Unsupported criteria.

If requirements conflict, identify the conflict and ask the user to resolve it before claiming that all requirements are satisfied.

The user may choose to proceed with incomplete requirements, but the attainable assurance must be reduced accordingly.

Every change to acceptance criteria must be versioned.

If criteria change after a trial begins, determine which evidence remains applicable and which checks must be repeated.

Do not silently evaluate a revision against outdated requirements.

---

# PART V — BOUNDED REPOSITORY INTELLIGENCE

## 14. Introduce repository-level investigation

Extend the existing code artifact and file navigation architecture to support small, bounded repository investigations.

This is not intended to turn LLM Court into a complete autonomous software development environment.

The objective is to investigate relationships and defects that cannot be understood from isolated code snippets.

### 14.1 Repository intake

Support:

- Multiple selected source files.
- Small ZIP archives.
- Directory selection where browser support permits.
- Manually supplied project context.

GitHub integration may be added later through an approved read-only mechanism if it does not introduce unnecessary complexity.

Do not make GitHub OAuth, organization administration or repository write access mandatory.

### 14.2 Repository safety

Before accepting uploaded content:

- Validate file types.
- Enforce configurable file-count limits.
- Enforce compressed and uncompressed size limits.
- Reject archive path traversal.
- Reject unsafe symbolic links.
- Prevent decompression bombs.
- Reject nested archives by default.
- Ignore binary files unless explicitly supported.
- Exclude credentials and environment files.
- Exclude generated dependency directories.
- Exclude build artifacts.

Do not automatically execute uploaded project setup scripts.

Do not automatically install dependencies.

### 14.3 Lightweight structural analysis

For supported Python repositories, derive a bounded structural representation using deterministic analysis.

Represent:

- Files.
- Modules.
- Classes.
- Functions.
- Imports.
- Declared dependencies.
- Statically identifiable references.
- Tests.
- Relevant configuration files.

Use Python AST and existing analysis tools.

Avoid introducing another heavyweight language model or graph database.

Clearly distinguish statically resolved relationships from uncertain or dynamically resolved relationships.

### 14.4 Integration with Lex

Connect repository entities to the existing knowledge representation.

Examples:

- A module imports another module.
- A function belongs to a file.
- A claim concerns a function.
- Evidence verifies a particular revision.
- A law applies to a confirmed defect.
- A test covers a declared requirement.

Use the existing entity identifiers and relationship vocabulary.

Do not create a separate incompatible repository graph architecture.

### 14.5 Scoped investigation

Allow the user to select:

- Entire supported repository.
- Selected files.
- Selected modules.
- Selected functions.
- Relevant dependency neighborhood.

Only send necessary context to remote models.

Display the scope of the investigation.

If a repository exceeds supported limits, allow the user to narrow the scope rather than attempting unrestricted analysis.

### 14.6 Repair export

For supported repository repairs:

- Generate a unified diff.
- Associate changes with findings.
- Preserve original file paths.
- Provide changed files.
- Validate the patch against the original artifact.
- Clearly identify unsupported changes.

Do not automatically push changes to a GitHub repository.

---

# PART VI — REPORTING AND PORTFOLIO DEMONSTRATION

## 15. Introduce human-readable engineering reports

The master plan already includes replay bundle and research exports.

Extend this functionality with a structured engineering report that can be understood without opening LLM Court.

Support:

- Markdown.
- Structured JSON.

PDF export is optional and must not require unnecessary infrastructure.

### 15.1 Report structure

Every applicable case report should include:

1. Case identifier and investigation mode.
2. Original requirements.
3. Confirmed acceptance criteria.
4. Verification scope.
5. Participating agents and models.
6. Model versions and provider disclosures.
7. Code artifacts and revision identifiers.
8. Confirmed findings.
9. Disputed and unverified findings.
10. Verification methods.
11. Test execution results.
12. Applicable policies and law versions.
13. Relevant ontology classifications.
14. Important argumentation outcomes.
15. Appeals and their resolutions.
16. Final computed verdict.
17. Mandatory gate results.
18. Remaining uncertainties.
19. Known limitations.
20. Recommended next actions.

Where appropriate, include measured latency, token usage and estimated costs.

Do not include fabricated values or unsupported reliability claims.

### 15.2 Export integrity

Every report must reference the exact case state and verdict version from which it was generated.

Include:

- Schema version.
- Generation timestamp.
- Case revision.
- Policy version.
- Artifact hashes.
- Verification environment identifiers.
- Evidence identifiers.

The report should distinguish:

- Actual recorded evidence.
- Model-generated opinions.
- Inferred relationships.
- User-provided assertions.
- Synthetic demonstration content.

### 15.3 Export privacy

Before creating a public replay bundle or shareable report:

- Remove credentials.
- Remove sensitive provider metadata.
- Apply artifact-sharing permissions.
- Inspect for accidental secret exposure.
- Respect blind-deliberation disclosure rules.
- Exclude private source code unless explicitly authorized.

Public demonstration bundles must be explicitly designated as safe for public distribution.

## 16. Create a coherent demonstration collection

Provide several representative recorded investigations.

Suggested cases:

### Case A — Consensus versus evidence

Multiple model assessments approve an implementation, but a deterministic check establishes a blocking defect.

Demonstrates:

- Evidence hierarchy.
- Forensic Expert.
- Deterministic adjudication.

### Case B — Counterexample-guided repair

A proposed implementation fails a valid test, receives a repair and is independently re-evaluated.

Demonstrates:

- Examiner.
- Forensic Expert.
- Revision graph.
- Regression verification.

### Case C — Ontological policy application

A specific confirmed defect activates a more general policy through ontology subsumption.

Demonstrates:

- Lex.
- Ontological inference.
- Defeasible reasoning.
- Rule derivation.

### Case D — Disagreement and uncertainty

Independent assessments disagree, evidence is incomplete and the system refuses to issue an unjustified acquittal.

Demonstrates:

- Jury.
- Argumentation.
- Evidence limitations.
- Abstention.

### Case E — Counterfactual sensitivity

A controlled evaluation investigates whether irrelevant changes influence model judgment.

Demonstrates:

- Counterfactual auditing.
- Noise-floor comparison.
- Statistical uncertainty.

### Case F — Appeal

An appeal challenges a previous finding or oracle and results in a new adjudication.

Demonstrates:

- Appeals.
- Evidence correction.
- Immutable historical records.
- Verdict supersession.

These are demonstration scenarios, not instructions to fabricate particular experimental outcomes.

Where actual live behavior does not produce the desired scenario, use explicitly labeled synthetic fixtures or recorded controlled tests.

---

# PART VII — BACKEND RELIABILITY

## 17. Strengthen durable execution and crash recovery

The existing PostgreSQL job queue, LangGraph checkpointer and event architecture must have explicit failure semantics.

A worker may fail:

- Before sending an inference request.
- After sending a request but before receiving a response.
- After receiving a response but before persisting it.
- After recording evidence.
- During a database transaction.
- During verification.
- While publishing events.
- During an appeal.

Design for these situations.

### 17.1 Execution identity

Assign stable identifiers to:

- Trial executions.
- Agent executions.
- Model requests.
- Verification runs.
- Intervention requests.
- Event records.

Use these identifiers for deduplication and recovery.

### 17.2 Idempotency

Repeated execution must not accidentally:

- Create duplicate evidence.
- Create duplicate verdicts.
- Apply reliability updates twice.
- Consume the same internal budget reservation twice.
- Apply the same intervention multiple times.
- Create duplicate authoritative precedents.

Use database constraints and transactional operations where appropriate.

Do not rely exclusively on in-memory deduplication.

### 17.3 External request limitations

Exactly-once external inference cannot generally be guaranteed when a provider does not support idempotency.

Document this limitation.

When an external request may have completed but its result was lost:

- Record the execution as uncertain.
- Reconcile provider metadata where possible.
- Conservatively account for potentially consumed quota.
- Avoid unlimited retries.

Do not claim that an inference request was never charged merely because its response was unavailable.

### 17.4 Worker leases

Strengthen job leases with a fencing mechanism or equivalent ownership validation.

An expired worker must not be able to commit authoritative results after another worker has taken ownership of the job.

Test concurrent workers, lease expiration and interrupted execution.

## 18. Strengthen inference caching

The existing inference cache must distinguish genuinely equivalent requests from superficially similar requests.

Cache identity should account for relevant values including:

- Provider.
- Model identifier.
- Model version or provider revision where available.
- Agent role.
- System prompt version.
- Prompt template version.
- Response schema version.
- Input artifact hashes.
- Acceptance criteria version.
- Policy version.
- Retrieved context.
- Model parameters.
- Tool configuration.
- Data-sharing policy.
- Execution purpose.

Do not reuse a cached response when a changed configuration could alter the result.

### 18.1 Separate caching from experimental sampling

Counterfactual evaluations and repeated reliability experiments may intentionally require independent model samples.

Such requests must bypass response caching where independent sampling is necessary.

Record whether a response was:

- Live.
- Cached.
- Replayed.
- Mocked.

A cached response must not count as a new independent reliability observation.

### 18.2 Cache privacy

Do not allow cached private code or model outputs to cross unauthorized data scopes.

Define retention and invalidation behavior.

Cache metadata must not expose sensitive prompts or credentials.

## 19. Strengthen event streaming and replay

The master plan already specifies ordered SSE events and a shared frontend reducer.

Extend this architecture to handle:

- Initial snapshot loading.
- Snapshot and event-stream race conditions.
- Duplicate delivery.
- Missing events.
- Reconnection.
- Out-of-order arrival.
- Slow consumers.
- Large historical cases.
- Unsupported event schema versions.

Use a snapshot sequence or equivalent consistent watermark.

After obtaining a snapshot, the client should receive all subsequent applicable events without missing state changes.

### 19.1 Replay correctness

Replaying a trial at an earlier timestamp must not expose information that became available only later.

For example:

- A future verdict must not appear in an earlier round.
- A later code revision must not replace the revision available at that point.
- A jury identity must not be revealed before its permitted disclosure event.
- An appeal must not retroactively erase the original ruling.

Test historical state reconstruction.

Live and replay modes should use the same event semantics without assuming that historical events can be mutated.

## 20. Introduce a formal case state machine

The existing case lifecycle should have explicit legal state transitions.

Keep execution status, verification status and judicial verdict separate.

Define transitions for applicable states such as:

- Draft.
- Awaiting criteria confirmation.
- Queued.
- Running.
- Waiting for quota.
- Pausing.
- Paused.
- Awaiting user input.
- Under verification.
- Under deliberation.
- Under appeal.
- Completed.
- Failed.
- Cancelled.

The exact naming should remain compatible with the master plan.

Define:

- Which operations are allowed in each state.
- Which actor can trigger each transition.
- Which events are emitted.
- Which transitions require a new trial or appeal.
- Which transitions are irreversible.

Do not allow the frontend to directly set authoritative case state.

---

# PART VIII — SECURITY AND TRUST BOUNDARIES

## 21. Strengthen sandbox result integrity

The master plan establishes isolated code execution and a separate verification harness.

A child process and a nonce alone do not establish a secure trust boundary.

Ensure that untrusted candidate code cannot:

- Access harness credentials.
- Read hidden expected outputs.
- Modify trusted test definitions.
- Write authoritative verification records.
- Access result-authentication material.
- Impersonate the verification harness.
- Access application database credentials.
- Communicate with unrestricted external services.

Where necessary, place the trusted controller and candidate execution in separate security contexts.

The authoritative verification result must originate from a trusted controller, not from candidate stdout or self-reported success.

The trusted controller should validate:

- Execution identity.
- Artifact hash.
- Test identity.
- Process termination state.
- Output format.
- Timeout state.
- Applicable resource limits.
- Result provenance.

Missing or invalid results must remain unknown or execution failures.

If the available sandbox cannot enforce the required trust boundary, disable the affected verification capability.

## 22. Strengthen owner authentication

The master plan uses a single-owner live application and a public replay-only demonstration.

Preserve that architecture.

Do not introduce a full multi-tenant identity platform.

Strengthen owner authentication with:

- Secure session establishment.
- HTTP-only cookies where applicable.
- Secure cookie settings in production.
- Appropriate SameSite configuration.
- CSRF protection for state-changing requests.
- Session expiration.
- Session revocation.
- Owner-token rotation.
- Authentication attempt rate limiting.
- Explicit CORS allow-lists.
- Server-side authorization.

All live execution, provider usage and mutable case operations must require appropriate authorization.

Public static replay must not require access to the private backend.

Do not expose the owner token in URLs, browser storage, frontend bundles or logs.

## 23. Strengthen blind-deliberation information isolation

The existing double-blind architecture must protect information across every relevant surface.

Test for premature disclosure through:

- API responses.
- SSE events.
- Graph nodes.
- Graph metadata.
- Model execution records.
- Observability endpoints.
- Error messages.
- Cache metadata.
- Search results.
- Exports.
- Replay bundles.
- Browser state.
- Accessibility labels.
- Tooltips.

Do not rely on hiding model identities using frontend styling.

Use server-side disclosure policies.

Separate privileged operational metadata from blind-deliberation packages.

If a live owner requires privileged diagnostic access, clearly distinguish that from the blind evaluation environment and ensure the metadata is never included in another juror's context.

Document that writing style and other behavioral signals may still permit model identity inference.

Do not claim perfect anonymity.

## 24. Strengthen prompt-injection resistance

Treat all externally supplied content as untrusted data, including:

- Source code.
- Comments.
- README files.
- Images.
- Retrieved precedents.
- Test descriptions.
- Repository configuration.
- Model-generated arguments.
- User-provided artifacts.

Such content must not acquire authority merely because it is included in an agent prompt.

Use:

- Explicit data boundaries.
- Structured agent contracts.
- Allow-listed tool operations.
- Deterministic policy enforcement.
- Strict output validation.
- Limited tool permissions.
- Appropriate context filtering.

An LLM must not be able to authorize its own access to restricted tools or resources.

Test cases where untrusted artifacts attempt to:

- Override judicial rules.
- Reveal credentials.
- Suppress evidence.
- Force acquittal.
- Change provider configuration.
- Trigger unauthorized external requests.

The final verdict engine must remain independent of such instructions.

## 25. Strengthen data lifecycle management

Define a clear lifecycle for:

- Uploaded source code.
- Images.
- Model requests.
- Model responses.
- Verification artifacts.
- Embeddings.
- Precedents.
- Execution traces.
- Cached responses.
- Replay bundles.

Provide configurable retention limits where appropriate.

Support owner-controlled case deletion or archival.

Where deletion is requested, account for associated embeddings, caches and stored artifacts.

Do not leave deleted private code accessible through precedent retrieval.

If historical records must be retained for integrity, document that behavior and provide an appropriate redaction or tombstone mechanism.

Do not claim that local deletion removes information already retained by external inference providers.

Record provider data-sharing permissions and relevant retention information when available.

---

# PART IX — RESEARCH AND DEBIASING VALIDITY

## 26. Strengthen counterfactual semantic preservation

The master plan already requires substantive payload hashing.

However, identical hashes for code, evidence and requirements do not automatically establish that every surrounding prompt transformation preserves meaning.

Extend counterfactual transformations with explicit validity classes.

### Class A — Mechanically equivalent

Examples:

- Candidate identifier substitution.
- Candidate ordering.
- Whitespace changes.
- Non-semantic formatting.

These can generally be validated through deterministic transformations.

### Class B — Potentially equivalent

Examples:

- Rephrased instructions.
- Changes in verbosity.
- Alternative framing.
- Reorganized contextual descriptions.

These require additional semantic validation.

### Class C — Substantively different

Examples:

- Adding new evidence.
- Changing requirements.
- Introducing new constraints.
- Altering policy interpretation.

These must not be included in the primary counterfactual bias metric.

Treat them as separate exploratory experiments.

### 26.1 Counterfactual validity records

Record:

- Transformation identifier.
- Original payload.
- Transformed payload.
- Changed attributes.
- Validation method.
- Validity classification.
- Experimental inclusion decision.
- Known limitations.

Do not rely solely on an LLM's assertion that two prompts are semantically identical.

Prefer constrained, deterministic transformations for primary measurements.

### 26.2 Interpret sensitivity correctly

A changed judgment is not automatically evidence of systematic bias.

Distinguish:

- Ordinary sampling variability.
- Ordering sensitivity.
- Identity sensitivity.
- Framing sensitivity.
- Authority sensitivity.
- Self-preference.
- Genuine changes in relevant information.

Retain the master plan's unchanged-input noise-floor comparison.

Report sample sizes and uncertainty.

## 27. Strengthen Bayesian reliability under sparse observations

The master plan defines detailed reliability profiles across model, provider, role, domain and task dimensions.

This creates a potential sparsity problem.

Many combinations may have insufficient observations for meaningful estimation.

### 27.1 Reliability fallback hierarchy

Implement a documented fallback hierarchy.

For example:

1. Exact model-version, role and defect-category profile.
2. Model-version and role profile.
3. Model-family and role profile, if empirically justified.
4. Uninformative prior or equal weighting.

Only use broader profiles when their applicability is documented.

Do not combine unrelated domains merely to increase sample size.

The UI must identify whether a reliability estimate is:

- Directly observed.
- Based on a broader fallback profile.
- Insufficiently supported.
- Unavailable.

### 27.2 Prevent observation duplication

Repeated evaluation of the same underlying case must not automatically create multiple independent observations.

Account for:

- Cached responses.
- Replayed trials.
- Repeated prompts.
- Counterfactual variants.
- Closely related revisions.
- Correlated benchmark tasks.

Define observation identity and clustering.

Where independence assumptions are not justified, report the limitation rather than presenting overly narrow uncertainty intervals.

### 27.3 Model version changes

A provider may modify a hosted model without exposing a precise new version identifier.

Record:

- Available model version metadata.
- Provider revision or fingerprint when available.
- Observation date.
- Configuration.
- Version uncertainty.

Do not assume that a stable model name guarantees an unchanged model.

## 28. Strengthen research experiment design

Preserve all baselines and ablations defined in the master plan.

Extend the evaluation framework with multiple comparison protocols.

### 28.1 Equal-token-budget comparisons

Compare architectures under approximately equivalent token budgets.

This evaluates resource efficiency.

### 28.2 Equal-model-call comparisons

Where practical, compare systems under equivalent numbers of inference calls.

This helps isolate the value of orchestration and verification from simply invoking more models.

### 28.3 Natural-configuration comparisons

Compare each architecture using its intended operating configuration.

This measures practical end-to-end behavior.

Report these protocols separately.

Do not combine them into a single unexplained ranking.

### 28.4 Ground-truth isolation

Maintain separation between:

- Development cases.
- Calibration cases.
- Held-out evaluation cases.
- Demonstration cases.

Ensure held-out expected outputs and hidden tests are not included in:

- Agent prompts.
- Precedent memory.
- Ontology context.
- Retrieval indexes.
- Counterfactual packages.
- Model-generated test context.

Prevent evaluation contamination from historical memory.

### 28.5 Experiment manifests

Each experiment should have a reproducible manifest containing:

- Dataset identifier and version.
- Dataset split.
- Model configuration.
- Provider configuration.
- Prompt versions.
- Ontology version.
- Policy version.
- Verification tool versions.
- Sandbox environment.
- Random seeds where supported.
- Budget configuration.
- Enabled mechanisms.
- Disabled mechanisms.
- Evaluation metric definitions.
- Repository commit.

Where providers do not guarantee deterministic sampling, explicitly state that limitation.

### 28.6 Failure analysis

Do not report only aggregate success rates.

Record representative failure categories:

- Incorrect generated implementation.
- Missed defect.
- False accusation.
- Invalid oracle.
- Incorrect policy application.
- Unresolved argumentation.
- Provider failure.
- Budget exhaustion.
- Unsupported verification.
- Infrastructure failure.
- Inconclusive adjudication.

Include denominators and distinguish failed, incomplete and excluded experiments.

### 28.7 Research claims

Do not claim that LLM Court is:

- Completely unbiased.
- Mathematically guaranteed to produce correct code.
- Universally more reliable than existing systems.
- The first system of its kind.
- Production-secure.
- Superior to another architecture without supporting measurements.

The research objective is to investigate whether the proposed mechanisms improve reliability and constrain unsupported judgment under defined conditions.

---

# PART X — INTELLIGENCE INTEGRATION AND EXPLAINABILITY

## 29. Prevent disconnected feature implementation

The five foundational research mechanisms must contribute to a coherent case lifecycle.

Do not implement them as isolated demonstrations that never influence actual trials.

For every mechanism, document:

- Inputs.
- Outputs.
- Invocation conditions.
- Downstream consumers.
- Persistent records.
- Relevant events.
- Frontend representation.
- Failure behavior.
- Ablation behavior.

Demonstrate their integration through end-to-end tests.

### 29.1 Example integrated lifecycle

A representative investigation should be capable of the following:

1. The Archivist retrieves eligible precedents.
2. Lex determines applicable semantic classifications and policies.
3. The Defense proposes an implementation.
4. The Prosecutor identifies potential defects.
5. The Examiner proposes relevant verification cases.
6. The Forensic Expert executes supported checks.
7. The evidence ledger records independently verified observations.
8. The argumentation engine represents competing claims.
9. The Jury independently evaluates unresolved questions where appropriate.
10. Counterfactual auditing investigates relevant judgment sensitivity.
11. Reliability profiles inform deliberation within permitted limits.
12. Defeasible reasoning resolves applicable rules and exceptions.
13. The deterministic verdict engine computes the scoped outcome.
14. The adaptive orchestrator determines whether repair, appeal or termination is appropriate.
15. Verified outcomes become eligible for precedent memory.

This is a representative lifecycle, not a requirement to activate every mechanism for every case.

The adaptive orchestrator must remain responsible for bounded activation.

## 30. Introduce a verdict provenance explorer

Extend the existing verdict view with a navigable provenance representation.

The user should be able to trace:

Verdict → Acceptance gate → Rule application → Claim → Evidence → Verification run → Code revision → Source location.

Where relevant, include:

- Ontology classification.
- Rule priority.
- Oracle tier.
- Argumentation state.
- Appeal history.
- Evidence correction history.

The provenance explorer should answer:

**Why did the system reach this outcome?**

This must be derived from actual recorded adjudication data.

Do not ask an LLM to invent a plausible explanation after the verdict has already been computed.

The Judge's natural-language proposal and the deterministic verdict explanation must remain visibly distinct.

## 31. Introduce assurance scope visualization

A verdict must communicate what was verified and what was not.

Add a clear assurance summary covering applicable categories such as:

- Functional requirements.
- Syntax.
- Declared type constraints.
- Security policies.
- Regression behavior.
- Performance requirements.
- Dependency constraints.
- Symbolic invariants.

Each category should communicate:

- Passed within scope.
- Failed.
- Unknown.
- Not applicable.
- Not executed.
- Unsupported.

Do not create an arbitrary overall percentage representing code correctness.

A numerical score may only be displayed if it has a defined interpretation, denominator and supporting evidence.

Prefer transparent scope-based assurance over misleading confidence meters.

---

# PART XI — RESOURCE AND COST OPTIMIZATION

## 32. Preserve the lightweight compute requirement

My primary development machine is a MacBook Air M2 with 8 GB of unified memory.

Neither my machine nor the end user's machine should be required to perform heavy AI workloads.

Do not introduce:

- Local LLM inference.
- Local LLM weight downloads.
- Ollama.
- CUDA.
- Local model training.
- Heavy browser-based inference.
- Mandatory local benchmark execution.
- Unnecessary infrastructure services.

Retain the master plan's remote inference and isolated verification architecture.

The small backend embedding model remains permitted, but it must not become a mandatory browser or end-user workload.

## 33. Introduce explicit development profiles

Provide practical development configurations using the existing infrastructure.

### Profile A — Frontend and replay

Requires:

- Frontend development environment.
- Recorded fixtures.

Does not require:

- Database.
- Provider keys.
- Live inference.
- Sandbox.
- Embedding model.

### Profile B — Backend development

Requires:

- Backend.
- Database where applicable.
- Mocked or recorded inference responses.

Supports deterministic testing without consuming credits.

### Profile C — Live investigation

Requires:

- Configured remote inference provider.
- Appropriate backend services.
- Approved remote sandbox where execution is needed.
- Owner authentication.

### Profile D — Research evaluation

Supports:

- Resumable experiments.
- Explicit budgets.
- Controlled concurrency.
- Remote or CI-based execution where appropriate.

Document how to start each profile.

Do not create unnecessary deployment systems merely to implement these configurations.

## 34. Strengthen resource budgeting

Before starting an investigation, estimate where possible:

- Expected inference calls.
- Approximate token consumption.
- Maximum revision rounds.
- Expected verification workload.
- Maximum counterfactual evaluations.
- Appeal limits.

Clearly distinguish estimates from actual measurements.

Reserve budget before expensive operations.

Prevent concurrent tasks from independently assuming the same remaining budget is available.

Where resource limits are reached:

- Pause or terminate appropriately.
- Preserve existing evidence.
- Explain which operations were not performed.
- Produce an honest scoped outcome.
- Never bypass mandatory verification to obtain acquittal.

## 35. Strengthen bounded computation

Set configurable limits for:

- Artifact size.
- Repository size.
- Number of source files.
- Graph expansion depth.
- Ontology assertion count.
- Rule grounding size.
- Symbolic verification time.
- Number of arguments.
- Number of tests.
- Verification output size.
- Historical event retrieval.
- Export size.

Where a limit is reached, expose an explicit partial or unsupported state.

Do not silently truncate information that is required for a valid verdict.

Avoid introducing additional databases, message brokers or microservices unless the existing architecture demonstrably cannot satisfy a requirement.

---

# PART XII — QUALITY ASSURANCE

## 36. Add end-to-end workflow acceptance tests

In addition to the master plan's existing tests, create complete workflow tests for the new and strengthened capabilities.

### Workflow A — First-time user

Verify that a new user can:

- Open the landing page.
- Understand the purpose of LLM Court.
- Start a guided investigation.
- Inspect a claim.
- Inspect its evidence.
- Trace the final verdict.
- Complete the demonstration without inference credits.

### Workflow B — Code generation

Verify:

- Requirement intake.
- Criteria confirmation.
- Candidate generation.
- Independent verification.
- Revision handling.
- Scoped verdict.
- Report export.

### Workflow C — Code audit

Verify:

- Existing code submission.
- Findings.
- Evidence inspection.
- Original artifact preservation.
- No unauthorized code modification.

### Workflow D — Code repair

Verify:

- Original defect identification.
- Corrective revision.
- Regression verification.
- Diff inspection.
- Repair export.

### Workflow E — Candidate comparison

Verify:

- Shared acceptance criteria.
- Independent candidate evaluation.
- Blind assessment where configured.
- Evidence-based comparison.
- Ability to return no justified preference.

### Workflow F — Repository investigation

Verify:

- Safe file intake.
- Structural extraction.
- Scope selection.
- Cross-file relationship inspection.
- Evidence-linked source locations.

### Workflow G — Policy review

Verify:

- Versioned policy selection.
- Ontological applicability.
- Rule derivation.
- Scoped compliance outcome.

### Workflow H — Historical replay

Verify:

- Timeline scrubbing.
- Historical state reconstruction.
- Correct revision selection.
- No premature disclosure.
- No live inference calls.

### Workflow I — Appeal

Verify:

- Appeal creation.
- Relevant evidence review.
- New adjudication.
- Historical verdict preservation.
- Updated provenance.

## 37. Add adversarial system tests

Extend existing security and reliability tests to cover:

- Duplicate job execution.
- Expired worker leases.
- Stale worker result submission.
- Provider response loss.
- Invalid cached response reuse.
- Counterfactual cache contamination.
- Hidden benchmark data leakage.
- Premature jury identity disclosure.
- Conflicting acceptance criteria.
- Evidence associated with an obsolete revision.
- Candidate attempts to forge verification results.
- Malicious archive uploads.
- Unauthorized live execution.
- Unauthorized report publication.
- Graph relationships referencing nonexistent entities.
- Replay revealing future state.

Each failure must produce an explicit, safe outcome.

## 38. Define a genuine completion standard

A feature is not complete merely because:

- A route exists.
- A component renders.
- A class has been created.
- An API returns placeholder data.
- A mocked test passes.
- A graph contains nodes.
- Documentation describes the intended behavior.

A feature is complete when its applicable:

- Backend logic.
- Persistence.
- API contract.
- Event behavior.
- Frontend interaction.
- Security controls.
- Error handling.
- Automated tests.
- Documentation.

are integrated and validated.

Use explicit statuses:

- Implemented and validated.
- Implemented with mocked dependencies.
- Implemented but awaiting live validation.
- Partially implemented.
- Blocked by external dependency.
- Not implemented.

Do not describe a mocked integration as a verified live integration.

---

# PART XIII — MILESTONE INTEGRATION

## 39. Incorporate these requirements into M0–M12

Do not create an entirely separate implementation roadmap.

Extend the existing milestones as follows.

| Milestone | Supplementary responsibilities |
|---|---|
| M0 | Persist this directive, extend traceability, define development profiles and acceptance standards |
| M1 | Stabilize existing behavior and establish explicit lifecycle transitions |
| M2 | Strengthen execution identity, idempotency, worker fencing, event consistency and mode-aware contracts |
| M3 | Strengthen cache identity, experimental sampling isolation, provider privacy and budget reservations |
| M4 | Strengthen oracle handling, trusted verification boundaries and Generate/Audit/Repair behavior |
| M5 | Establish visual quality gates, guided replay foundation and intuitive case intake |
| M6 | Integrate bounded repository entities, semantic relationships and precedent data lifecycle |
| M7 | Extend provenance exploration, policy review and appeal correctness |
| M8 | Strengthen blind information isolation, counterfactual validity and sparse reliability handling |
| M9 | Integrate all investigation modes, resource limits and adaptive routing |
| M10 | Complete expressive frontend, guided investigation, contextual graph navigation, report interfaces and visual refinement |
| M11 | Strengthen research protocols, experiment manifests, failure analysis and demonstration validation |
| M12 | Complete security hardening, data lifecycle, exports, documentation and final acceptance |

Adjust the precise placement of implementation tasks when dependencies require it.

Document any changes.

Do not delay all frontend quality improvements until M10.

Do not delay fundamental security invariants until M12.

---

# PART XIV — FINAL DELIVERABLES

## 40. Additional required deliverables

In addition to every deliverable in the master plan, provide:

1. Supplementary specification stored in the repository.
2. Extended requirement traceability matrix.
3. Formal visual quality acceptance process.
4. Design-system reference.
5. Guided Investigation Mode.
6. Explicit Generate, Audit, Repair, Compare and Policy Review workflows.
7. Mode-aware orchestration contracts.
8. Bounded repository investigation.
9. Repository repair patch export.
10. Human-readable engineering reports.
11. Verdict provenance explorer.
12. Assurance scope visualization.
13. Representative recorded demonstration collection.
14. Hardened execution recovery and idempotency.
15. Strengthened cache and experimental isolation.
16. Complete blind-deliberation disclosure controls.
17. Documented data lifecycle management.
18. Improved counterfactual validity checks.
19. Sparse Bayesian reliability handling.
20. Reproducible experiment manifests.
21. Separate evaluation comparison protocols.
22. Lightweight development profiles.
23. End-to-end workflow tests.
24. Adversarial reliability and security tests.
25. Actual visual inspection artifacts.
26. Final limitations and external dependency report.

## 41. Final implementation report

At the end of the complete implementation, provide a consolidated report containing:

### Existing functionality

- Preserved features.
- Repaired features.
- Refactored components.
- Removed components and justification.

### New functionality

- AI research mechanisms.
- Agent capabilities.
- Backend systems.
- Investigation workflows.
- Frontend pages.
- Interaction systems.
- Security mechanisms.
- Research capabilities.

### Validation

- Commands executed.
- Actual test results.
- Actual frontend screenshots.
- Measured performance.
- Live integration results.
- Mocked integration results.
- Research experiments actually executed.

### Operational readiness

- Local development instructions.
- Replay-only instructions.
- Live configuration instructions.
- Required credentials.
- Required external approvals.
- Known hosting requirements.
- Resource limitations.

### Remaining limitations

- Unsupported programming languages.
- Unsupported verification capabilities.
- Sandbox limitations.
- Provider limitations.
- Research limitations.
- Statistical limitations.
- Incomplete features.
- External blockers.

Do not conceal unfinished work.

---

# 42. Final execution instructions

You are being provided with exactly two governing specifications:

1. `LLM_COURT_CODEX_MASTER_PLAN.md`
2. This supplementary implementation directive.

Together, they contain the intended requirements for LLM Court.

You do not require access to my previous ChatGPT conversations.

Your responsibility is to translate these specifications into a cohesive, functioning and maintainable project.

Do not prioritize feature count over engineering correctness.

Do not prioritize technical complexity over intuitive interaction.

Do not prioritize attractive visualizations over truthful information.

Do not prioritize model consensus over verified evidence.

Do not introduce unnecessary local computation.

Do not add commercial SaaS infrastructure.

Do not replace the existing project with an unrelated implementation.

Do not introduce additional foundational AI research mechanisms unless required to correctly implement the existing five mechanisms.

Preserve the established Computational Judicial Brutalism design identity.

Ensure the landing page and application feel like two expressions of the same software product.

Ensure every major AI capability has an understandable, interactive representation.

Ensure the user can investigate decisions, evidence, relationships and uncertainty without navigating unnecessarily deep into the interface.

Ensure the project demonstrates genuine expertise in AI reliability, Agentic AI, Neurosymbolic AI, knowledge representation, computational argumentation, statistical reasoning, software engineering and interactive intelligence systems.

Proceed through the complete implementation autonomously.

Do not stop at the planning stage.

Do not stop after the first milestone.

Continue until the master plan and this supplementary directive have been implemented to the extent permitted by the available environment, credentials, permissions and approved external services.

Where genuine blockers remain, provide working safe fallbacks, document the limitations and continue with independent tasks.

The final outcome must be a technically credible, visually distinctive, intuitive, graph-native and research-oriented LLM Court application.

**Intelligence proposes. Evidence verifies. Knowledge contextualizes. Logic adjudicates.**