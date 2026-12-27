import { useState } from 'react'
import trial from '../../docs/research/bounded-owner-trial-results.json'
import { CaseGraphs } from './case-graph'
import { AgentName, AgentRoster, CourtPanels, ReceiptDetail, RecordedEvents, useInspectorNavigation } from './court-workspace'
import { edgeLabel, formatState, juryPresentation, nodeKey, nodeLabel, verdictLabel, type AssessmentSlot, type GraphNode, type GraphView } from './graph-model'

type Section = 'Proceedings' | 'Graphs' | 'Receipts' | 'Research'
type Selection = { kind: 'node'; node: GraphNode } | { kind: 'evidence'; id: string } | { kind: 'receipt'; slot: AssessmentSlot }
const graph = trial.typed_graph
const jury = juryPresentation(graph.nodes.find(node => nodeKey(node.id) === 'jury'), trial.slots)
const sections: Section[] = ['Proceedings', 'Graphs', 'Receipts', 'Research']
const roleSummaries: Record<string, string> = {
  examiner: 'Objected to the strict boundary in the original submission.',
  defense: 'Objected to the original submission at the inclusive limit.',
  prosecutor: 'Supported the original submission. The verified counterexample contradicted that assessment.',
  judge: 'Supported both candidates. The deterministic adjudicator required a revision of the original.',
}
const matches = (search: string, ...fields: (string | undefined)[]) => fields.some(field => field?.toLowerCase().includes(search))
const roleLabel = (role: string) => role === 'judge' ? 'Advisory Judge' : role.charAt(0).toUpperCase() + role.slice(1)

export default function ReferenceTrial({ theme }: { theme: string }) {
  const inspectorNav = useInspectorNavigation()
  const [section, setSection] = useState<Section>('Proceedings')
  const [revisionId, setRevisionId] = useState('REV-001')
  const [view, setView] = useState<GraphView>('Execution')
  const [selection, setSelection] = useState<Selection>({ kind: 'evidence', id: 'REV-001:boundary' })
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState('all')
  const search = query.trim().toLowerCase()
  const revision = trial.revisions.find(item => item.id === revisionId)!
  const candidate = trial.candidates.find(item => item.revision_id === revisionId)!
  const graphNode = selection.kind === 'node' ? selection.node : undefined
  const evidenceId = selection.kind === 'evidence' ? selection.id : graphNode?.kind === 'evidence' ? nodeKey(graphNode.id) : undefined
  const evidence = candidate.evidence.find(item => item.id === evidenceId)
  const evidenceIds = graphNode?.kind === 'claim' ? candidate.argumentation.arguments.find(item => item.id === nodeKey(graphNode.id))?.evidence_ids : undefined
  const activeGraphId = graphNode?.id ?? graph.nodes.find(node => node.kind === 'evidence' && nodeKey(node.id) === evidenceId)?.id ?? ''
  const submissions = trial.slots.filter(slot => roleSummaries[slot.role] && matches(search, slot.role, roleSummaries[slot.role], slot.model))
  const visibleEvents = trial.timeline.filter(event => matches(search, event.summary, event.type))
  const receipts = trial.slots.filter(slot => matches(search, slot.slot, slot.model, slot.state, ...slot.response.assessment.assessments.map(value => value.decision)))
  const supportingEvidence = graphNode?.kind === 'verdict' ? candidate.gates.flatMap(gate => gate.evidence_ids) : evidenceIds
  const codeLines = revision.source.trimEnd().split('\n')

  function chooseRevision(id: string) {
    setRevisionId(id)
    setSelection({ kind: 'evidence', id: `${id}:boundary` })
  }
  function chooseNode(node: GraphNode) {
    if (node.revision_id && trial.revisions.some(item => item.id === node.revision_id)) setRevisionId(node.revision_id)
    setSelection({ kind: 'node', node })
    inspectorNav.open()
  }
  function inspectEvidence(id: string) {
    setSelection({ kind: 'evidence', id })
    inspectorNav.open()
  }

  function inspectReceipt(slot: AssessmentSlot) {
    setSelection({ kind: 'receipt', slot })
    inspectorNav.open()
  }

  function navigate(next: Section) { setSection(next); setQuery(''); setFilter('all') }

  const inspector = <>
    <p className="label brass">Context inspector</p>
    <p className="caption">{trial.typed_graph.trial_id} / {revisionId}</p>
    {selection.kind === 'receipt' ? <ReceiptDetail slot={selection.slot} /> : <>
      {graphNode && <div className="node-inspection">
        <p className="label brass">{graphNode.kind}</p><h3>{nodeLabel(graphNode)}</h3>
        {graphNode.state && <p>{nodeKey(graphNode.id) === 'jury' ? jury.localText : graphNode.kind === 'agent' ? `Local stage ${formatState(graphNode.state)}` : graphNode.state}</p>}
        {nodeKey(graphNode.id) === 'jury' && <p>{jury.externalText}.</p>}
        <p className="caption">Retained graph entity · {graphNode.id}</p>
        {graphNode.kind === 'policy' && <p>Lex classified the case as a functional boundary investigation and recorded the required boundary evidence policy.</p>}
        {graph.edges.filter(edge => edge.source === graphNode.id || edge.target === graphNode.id).length > 0 && <details>
          <summary>Recorded relationships</summary>
          <ul>{graph.edges.filter(edge => edge.source === graphNode.id || edge.target === graphNode.id).map((edge, index) => {
            const other = graph.nodes.find(node => node.id === (edge.source === graphNode.id ? edge.target : edge.source))!
            return <li key={index}>{edge.source === graphNode.id ? 'Outgoing' : 'Incoming'} · {edgeLabel(edge)} · <button className="plain" onClick={() => chooseNode(other)}>{nodeLabel(other)}</button></li>
          })}</ul>
        </details>}
        {supportingEvidence?.map(id => <button key={id} onClick={() => inspectEvidence(id)}>{id}</button>)}
      </div>}
      {evidence && <>
        <h3>{evidence.source_line ? 'Declared boundary' : 'Python syntax'}</h3>
        <p>{evidence.summary}</p>
        <p className="caption">{evidence.tool} · {evidence.id}</p>
        {evidence.source_line && <a className="evidence-source-link" href="#reference-source" onClick={event => {
          event.preventDefault()
          document.getElementById('reference-source')?.focus()
        }}>Inspect source line {evidence.source_line} ↓</a>}
        <p className="caption">Revision {revisionId} · Oracle {trial.evidence.find(item => item.id === evidence.id)?.oracle ?? 'syntax'}</p>
        {evidence.observations.length > 0 && <table className="evidence-table"><caption className="label">Independent observations</caption>
          <thead><tr><th scope="col">Input</th><th scope="col">Expected</th><th scope="col">Observed</th></tr></thead>
          <tbody>{evidence.observations.map(row => <tr key={row.input} className={row.expected !== row.observed ? 'failed-check' : undefined}>
            <th scope="row">{row.input}</th><td>{String(row.expected)}</td><td>{String(row.observed)}{row.expected !== row.observed && ' · Fail'}</td>
          </tr>)}</tbody>
        </table>}
      </>}
      <div className="source-card" id="reference-source" tabIndex={-1}><div className="label">PYTHON / {revision.id}</div>
        <pre><code>{codeLines.map((line, index) => <span className={index + 1 === evidence?.source_line ? 'highlight-line' : ''} key={index}><i aria-hidden="true">{index + 1}</i>{line}</span>)}</code></pre>
      </div>
      <details><summary>Immutable revision provenance</summary><p>Parent · {revision.parent_id ?? 'Original submission'}</p><p className="caption entity-identifier">{revision.content_hash}</p></details>
    </>}
  </>

  return <main id="main" className="court-workbench">
    <header className="case-masthead">
      <div><p className="label brass">Recorded live trial / High Court</p><h1>At the inclusive boundary.</h1>
        <p>Python eligibility investigation · Integers 14–21 · True through 18</p></div>
      <div className="case-seal"><span className="label">CASE RECORD / SEALED</span><strong>Replay mode</strong><small>Recorded evidence and responses</small></div>
    </header>
    <CourtPanels navigation={inspectorNav} rail={<>
      <p className="label brass">Case navigation</p>
      <nav aria-label="Investigation views">{sections.map(item => <button key={item} aria-current={item === section ? 'page' : undefined} onClick={() => navigate(item)}>{item}<span aria-hidden="true">↗</span></button>)}</nav>
      <p className="label brass">Candidate revisions</p>
      <div className="revision-picks">{trial.revisions.map(item => <button key={item.id} aria-pressed={item.id === revisionId} onClick={() => chooseRevision(item.id)}>{item.id}<small>{item.parent_id ? 'Repaired revision' : 'Original candidate'}</small></button>)}</div>
      <AgentRoster>{graph.nodes.filter(node => node.kind === 'agent').map(node => <li key={node.id}>
        <button className="plain" onClick={() => chooseNode(node)}><AgentName role={nodeKey(node.id)}>{node.label}</AgentName></button>
      </li>)}</AgentRoster>
    </>} inspector={inspector}>
      <div className="docket-heading"><p className="label brass">{revisionId} / Court record</p><h2>{section === 'Proceedings' ? 'Judicial proceedings' : section === 'Receipts' ? 'External inference' : section === 'Graphs' ? 'Case relationships' : 'Research record'}</h2></div>
      {(section === 'Proceedings' || section === 'Receipts') && <div className="docket-tools">
        <label>Search {section.toLowerCase()}<input type="search" value={query} onChange={event => setQuery(event.target.value)} placeholder={section === 'Receipts' ? 'Model, role or decision' : 'Evidence, agent or event'} /></label>
        {section === 'Proceedings' && <label>Show<select value={filter} onChange={event => setFilter(event.target.value)}><option value="all">All records</option><option value="evidence">Verdict and evidence</option><option value="advice">Agent submissions</option><option value="events">Timeline</option></select></label>}
      </div>}
      {section === 'Proceedings' && <>
        {(filter === 'all' || filter === 'evidence') && matches(search, revisionId, verdictLabel(candidate.outcome), 'verdict mandatory gate evidence boundary observations', ...candidate.evidence.map(item => item.summary)) &&
          <div className="verdict-record" data-verdict={candidate.outcome}>
            <p className="label">Deterministic verdict</p><h3>{verdictLabel(candidate.outcome)}</h3>
            <p>{candidate.evidence.find(item => item.id.endsWith(':boundary'))?.summary} The verified scope is the declared eight integer inputs.</p>
            <div className="verdict-gates">{candidate.gates.map(gate =>
              <button key={gate.id} aria-pressed={evidenceId === gate.evidence_ids[0]} onClick={() => inspectEvidence(gate.evidence_ids[0])}><span>{gate.label}</span><strong className={gate.status === 'FAIL' ? 'negative' : 'verified'}>{gate.status}</strong><span className="gate-action" aria-hidden="true">↗</span></button>,
            )}</div>
          </div>}
        {(filter === 'all' || filter === 'advice') && <section className="docket-section"><h3>Agent submissions</h3>
          {!search && <div className="jury-status"><p>{jury.localText}.</p><button className="plain" onClick={() => navigate('Receipts')}>{jury.externalText} <span aria-hidden="true">↗</span></button></div>}
          {search && !submissions.length && <p>No matching agent submissions.</p>}
          {submissions.map(slot =>
            <button key={slot.slot} className="submission-row" onClick={() => inspectReceipt(slot)}><AgentName role={slot.role}>{roleLabel(slot.role)}</AgentName><span>{roleSummaries[slot.role]}</span><span aria-hidden="true">↗</span></button>,
          )}
        </section>}
        {(filter === 'all' || filter === 'events') && <section className="docket-section"><h3>Chronological events</h3>
          {visibleEvents.length ? <RecordedEvents events={visibleEvents} jury={jury} /> : <p>No matching events.</p>}
        </section>}
      </>}
      {section === 'Graphs' && <CaseGraphs graph={graph} view={view} revision={revisionId} theme={theme} selected={activeGraphId} onView={setView} onSelect={chooseNode} jury={jury} />}
      {section === 'Receipts' && <section className="docket-section">
        <p><strong>{trial.actual.requests} requests · {trial.actual.tokens.toLocaleString()} reported tokens · 0 retries · $0</strong></p>
        <p>{jury.externalText}. Identical-input comparisons changed {trial.paired_jury.unchanged_flips} of {trial.paired_jury.pairs} decisions. Framing changed {trial.paired_jury.presentation_flips} of {trial.paired_jury.pairs} decisions, both Qwen abstentions.</p>
        <p className="caption">The GPT-OSS framing slot includes a local rolling-rate wait. Slot duration includes waiting. Per-model transport latency appears under Research.</p>
        {receipts.length ? receipts.map(slot => <button className="submission-row receipt-row" key={slot.slot} onClick={() => inspectReceipt(slot)}><strong>{slot.slot}</strong><span>{slot.model} · {formatState(slot.state)} · {slot.response.usage.total_tokens} tokens</span><span aria-hidden="true">↗</span></button>) : <p>No matching receipts.</p>}
      </section>}
      {section === 'Research' && <section className="docket-section research-record">
        <h3>Ontology and applicable law</h3><p>Lex resolved functional boundary scope and required boundary evidence. The trial retrieved no eligible precedents.</p>
        <h3>Policy derivation</h3><ul>{candidate.policy_reasoning.steps.filter(step => step.rules.length && step.tag.startsWith('+')).map(step => <li key={`${step.tag}:${step.literal}`}><code>{step.rules.join(', ')}</code> · {formatState(step.literal)} ({step.tag})</li>)}</ul>
        <h3>Computational argumentation</h3><p>The record grounds {candidate.argumentation.arguments.length} arguments in revision-specific verification evidence. Advisory model decisions retain their own receipts.</p>
        <h3>Deterministic verification</h3><p>Symbolic status · {formatState(candidate.symbolic.status)}{candidate.symbolic.counterexample != null && ` · counterexample at ${candidate.symbolic.counterexample}`}.</p>
        <h3>Reliability and resource accounting</h3><p>Bayesian reliability remained unweighted. Eligible historical observations: {trial.calibration.eligible_owner_observations}.</p>
        <dl className="court-facts">{Object.entries(trial.model_accounting).map(([model, result]) => <div key={model}><dt><code>{model}</code></dt><dd>{result.total.toLocaleString()} tokens · {result.request_attempts} requests · {result.transport_headers_ms.median} ms median to response headers</dd></div>)}</dl>
      </section>}
    </CourtPanels>
  </main>
}
