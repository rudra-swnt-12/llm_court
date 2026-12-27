import { lazy, Suspense, useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import type { components } from './api-schema'
import { api, errorMessage, investigationModes, values } from './account-api'
import { projectTimeline } from './trial-events'
import { graphSlice, type GraphView } from './graph-model'

import { LoadBoundary } from './load-boundary'

const Network = lazy(() => import('./network'))

type PublicCase = components['schemas']['PublicCase']
type Summary = components['schemas']['PublicCaseSummary']
type Graph = components['schemas']['TrialGraphView']
type Entry = components['schemas']['CommunityRecord']
type Profile = components['schemas']['Profile']
type Section = keyof typeof graphGroups

const graphGroups = {
  Execution: ['agent'],
  Knowledge: ['criterion', 'knowledge', 'policy', 'derivation'],
  Argument: ['claim', 'argument', 'evidence', 'community', 'verdict'],
  Revision: ['revision'],
}

export function CaseGraph({ record, graph, theme }: { record: PublicCase; graph: Graph; theme: string }) {
  const [drawing, setDrawing] = useState(false)
  const [group, setGroup] = useState<Section>('Execution')
  const [selection, setSelection] = useState('')
  const view: GraphView = group === 'Argument' ? 'Argumentation' : group
  const slice = useMemo(() => graphSlice(graph, view, ''), [graph, view])
  const nodes = graph.nodes.filter(node => graphGroups[group].includes(node.kind))
  const selected = graph.nodes.find(node => node.id === selection)
  const edges = graph.edges.filter(edge => edge.source === selection || edge.target === selection)
  const byId = new Map(graph.nodes.map(node => [node.id, node]))
  function inspect(id: string) {
    const entity = byId.get(id)
    if (!entity) return
    if (!graphGroups[group].includes(entity.kind)) {
      const relatedGroup = (Object.keys(graphGroups) as Section[]).find(view => graphGroups[view].includes(entity.kind))
      if (relatedGroup) setGroup(relatedGroup)
    }
    setSelection(id)
  }
  const provenance = selected?.kind === 'evidence'
    ? record.evidence.find(item => `${graph.trial_id}/evidence/${item.id}` === selected.id) : undefined

  return <section className="community-panel">
    <h2>Case graphs</h2>
    <div className="controls" aria-label="Graph views">{(Object.keys(graphGroups) as Section[]).map(label =>
      <button key={label} aria-pressed={group === label} type="button" onClick={() => setGroup(label)}>{label} graph</button>,
    )}</div>
    <details onToggle={event => setDrawing(event.currentTarget.open)}><summary>Interactive graph drawing</summary>
      {drawing && (slice.nodes.length ? <LoadBoundary fallback={<p role="status">Interactive drawing unavailable. Use the entity selector below.</p>}><Suspense fallback={<p role="status">Loading interactive graph…</p>}>
        <Network graph={slice} view={view} theme={theme} selected={selection} onSelect={node => inspect(node.id)} />
      </Suspense></LoadBoundary> : <p>No retained relationships in this public snapshot.</p>)}
    </details>
    <label>{group} entities<select value={nodes.some(node => node.id === selection) ? selection : ''} onChange={event => setSelection(event.target.value)}>
      <option value="">Select an entity</option>
      {nodes.map(node => <option key={node.id} value={node.id}>{node.label}{node.revision_id ? ` · ${node.revision_id}` : ''}</option>)}
    </select></label>
    {selected && <article>
      <h3>{selected.label}</h3>
      <p>{selected.kind}{selected.state ? ` · ${selected.state}` : ''}</p>
      <p className="caption entity-identifier">{selected.id}</p>
      {provenance && <p>{provenance.gate_id} · {provenance.oracle} · {provenance.state} · {provenance.result}</p>}
      {edges.length ? <ul>{edges.map((edge, index) => {
        const adjacent = edge.source === selection ? edge.target : edge.source
        return <li key={`${edge.source}/${edge.target}/${index}`}>{edge.relationship} <button onClick={() => inspect(adjacent)}>{byId.get(adjacent)?.label}</button></li>
      })}</ul> : <p>No recorded relationships for this entity.</p>}
    </article>}
  </section>
}

export function PublicCases({ caseId, openCase, closeCase, account, theme }: {
  caseId: string | null; openCase: (id: string) => void; closeCase: () => void; account: () => void; theme: string;
}) {
  const [cases, setCases] = useState<Summary[]>([])
  const [query, setQuery] = useState('')
  const [offset, setOffset] = useState(0)
  const [failure, setFailure] = useState('')
  useEffect(() => {
    if (caseId) return
    let active = true
    const params = new URLSearchParams(query)
    params.set('offset', String(offset))
    setFailure('')
    api<Summary[]>(`/public-cases?${params}`).then(data => { if (active) setCases(data) })
      .catch(error => { if (active) setFailure(errorMessage(error)) })
    return () => { active = false }
  }, [caseId, query, offset])

  if (caseId) return <PublicWorkspace key={caseId} caseId={caseId} back={closeCase} account={account} theme={theme} />
  return <main id="main" className="trial owner registry court-registry">
    <h1>Public Cases</h1>
    <section className="owner-content community-panel">
      <form className="court-filters" onSubmit={event => {
        event.preventDefault()
        const { since, ...data } = values(event.currentTarget)
        const params = new URLSearchParams(Object.entries(data).filter(([, value]) => value))
        if (since) params.set('published_since', String(Math.floor(Date.parse(since) / 1000)))
        setCases([])
        setOffset(0)
        setQuery(params.toString())
      }}>
        <label>Search public cases<input name="q" type="search" maxLength={80} /></label>
        <label>Mode<select name="mode"><option value="">Any</option>{investigationModes.map(mode => <option key={mode}>{mode}</option>)}</select></label>
        <label>Verdict<select name="verdict"><option value="">Any</option>
          <option value="ACQUITTED">Acquitted within scope</option><option value="GUILTY_REVISION_REQUIRED">Revision required</option><option>INCONCLUSIVE</option>
        </select></label>
        <label>Published on or after<input name="since" type="date" /></label>
        <button>Filter public cases</button>
      </form>
      {failure && <p role="alert">{failure}</p>}
      {cases.length ? <ul className="case-list">{cases.map(item => <li key={item.id}>
        <button onClick={() => openCase(item.id)}>{item.title}</button>
        <span>{item.mode} · {item.verdicts.map(outcome => outcome.replaceAll('_', ' ')).join(', ')} · {new Date(item.published_at * 1000).toLocaleDateString()}</span>
        {item.description && <p>{item.description}</p>}
      </li>)}</ul> : <p>No matching public cases.</p>}
      <div className="controls">
        {offset > 0 && <button onClick={() => setOffset(offset - 30)}>Previous public cases</button>}
        {cases.length === 30 && <button onClick={() => setOffset(offset + 30)}>More public cases</button>}
      </div>
    </section>
  </main>
}

function PublicWorkspace({ caseId, back, account, theme }: { caseId: string; back: () => void; account: () => void; theme: string }) {
  const base = `/public-cases/${caseId}`
  const [record, setRecord] = useState<PublicCase | null>(null)
  const [graph, setGraph] = useState<Graph | null>(null)
  const [entries, setEntries] = useState<Entry[]>([])
  const [profile, setProfile] = useState<Profile | null>(null)
  const [failure, setFailure] = useState('')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [kind, setKind] = useState('jury')
  const [evidenceCategory, setEvidenceCategory] = useState('counterexample')
  const [revision, setRevision] = useState('')
  const [target, setTarget] = useState('')
  const [reviewRound, setReviewRound] = useState(0)
  const group = kind === 'jury' ? ['claim', 'criterion']
    : kind === 'evidence' ? ['claim', 'criterion', 'revision', 'evidence']
      : ['claim', 'criterion', 'argument', 'evidence', 'policy', 'derivation', 'revision', 'verdict']

  useEffect(() => {
    let active = true
    api<Profile>('/account').then(data => { if (active) setProfile(data) }).catch(() => undefined)
    Promise.all([api<PublicCase>(base), api<Graph>(base + '/graph'), api<Entry[]>(base + '/community')])
      .then(([data, graphData, community]) => {
        if (!active) return
        setRecord(data)
        setRevision(data.revisions[0]?.id ?? '')
        setGraph(graphData)
        setEntries(community)
      })
      .catch(error => { if (active) setFailure(errorMessage(error)) })
    return () => { active = false }
  }, [base])

  useEffect(() => {
    setReviewRound(0)
    if (!profile || kind !== 'jury' || !revision || !target) return
    let active = true
    const params = new URLSearchParams({ target_id: target, revision_id: revision })
    api<number>(base + '/jury-round?' + params).then(data => { if (active) setReviewRound(data) })
      .catch(error => { if (active) setFailure(errorMessage(error)) })
    return () => { active = false }
  }, [base, profile, kind, revision, target])

  async function perform(action: () => Promise<void>) {
    setBusy(true)
    setFailure('')
    setMessage('')
    try {
      await action()
      const [graphData, community] = await Promise.all([api<Graph>(base + '/graph'), api<Entry[]>(base + '/community')])
      setGraph(graphData)
      setEntries(community)
    } catch (error) { setFailure(errorMessage(error)) }
    finally { setBusy(false) }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const data = values(form)
    const references = new FormData(form).getAll('evidence_reference').map(String)
    const scope = { target_id: target, revision_id: revision }
    let body: object = { ...scope, explanation: data.text, category: data.category, evidence: references }
    if (kind === 'jury') body = { ...scope, rationale: data.text, outcome: data.outcome, round: reviewRound, evidence: references }
    if (kind === 'evidence') body = {
      ...scope, explanation: data.text, category: evidenceCategory, criterion_digest: data.criterion,
      input_value: data.input ? Number(data.input) : null, expected: data.expected ? data.expected === 'true' : null,
      source_line: data.line ? Number(data.line) : null,
    }
    void perform(async () => {
      await api(base + '/' + kind, 'POST', body)
      form.reset()
      setMessage('Community record submitted.')
    })
  }

  return <main id="main" className="trial owner registry court-public-case">
    <button onClick={back}>Back to public cases</button>
    {record ? <><h1>{record.title}</h1><p>{record.description}</p>
      <section className="owner-content community-panel">
        <h2>Verdict and scope</h2>
        <p>{record.mode} · {record.verdicts.map(outcome => outcome.replaceAll('_', ' ')).join(', ')}</p>
        <ul>{record.criteria.map(criterion => <li key={criterion.digest}>
          {criterion.value.function}, inputs {criterion.value.first_input}–{criterion.value.last_input}, true at or below {criterion.value.inclusive_upper}.
        </li>)}</ul>
        <a href={`/api/v1${base}/export`} download>Download public case</a>
        {record.revisions.filter(item => item.source).map(item =>
          <details key={item.id}><summary>Published source · {item.id}</summary><pre>{item.source}</pre></details>,
        )}
        <details><summary>Replay activity</summary><ol>{projectTimeline(record.timeline).map(event => <li key={event.event_id}>{event.summary}</li>)}</ol></details>
        {graph && <CaseGraph record={record} graph={graph} theme={theme} />}
        <h2>Community contributions</h2>
        <p>Human assessments and community submissions are advisory. Jury assessments for a round become visible after you submit your own.</p>
        {entries.length ? <ul className="case-list">{entries.map(entry => <li key={entry.id}>
          <strong>{entry.kind.replaceAll('_', ' ')} · {entry.outcome ?? entry.state} · {entry.author}</strong>
          <p>{entry.text}</p>
          {entry.resolution && <p>{entry.resolution}</p>}
          {entry.validation_evidence_id && <p>Corroborated by {entry.validation_evidence_id}</p>}
          {profile && <details className="contribution-report"><summary>Report contribution</summary><form onSubmit={event => {
            event.preventDefault()
            const form = event.currentTarget
            const data = values(form)
            void perform(async () => {
              await api(base + `/community/${entry.id}/report`, 'POST', { reason: data.report })
              form.reset()
              setMessage('Report submitted for moderation.')
            })
          }}>
            <label>Report reason<input name="report" required maxLength={1000} /></label>
            <button disabled={busy}>Submit report</button>
          </form></details>}
        </li>)}</ul> : <p>No contributions available to this viewer.</p>}
        {profile ? <form onSubmit={submit}>
          <label>Contribution type<select value={kind} onChange={event => { setKind(event.target.value); setTarget('') }}>
            <option value="jury">Human Jury</option><option value="objections">Community objection</option><option value="evidence">Proposed evidence</option>
          </select></label>
          <label>Target revision<select value={revision} onChange={event => { setRevision(event.target.value); setTarget('') }} required>
            {record.revisions.map(item => <option key={item.id}>{item.id}</option>)}
          </select></label>
          <label>Target entity<select value={target} onChange={event => setTarget(event.target.value)} required>
            <option value="">Select an entity</option>
            {record.graph.nodes.filter(node => group.includes(node.kind) && (!node.revision_id || node.revision_id === revision)).map(node =>
              <option key={node.id} value={node.id}>{node.kind} · {node.label}</option>,
            )}
          </select></label>
          {kind === 'jury' && <>
            {reviewRound > 0 && <p>Assessment round {reviewRound}</p>}
            <label>Human assessment<select name="outcome"><option>SUPPORT</option><option>OBJECT</option><option>ABSTAIN</option></select></label>
          </>}
          {kind === 'objections' && <label>Objection category<select name="category">
            {['scope', 'verification', 'argument', 'policy', 'revision', 'verdict'].map(category => <option key={category}>{category}</option>)}
          </select></label>}
          {kind === 'evidence' ? <>
            <label>Evidence category<select value={evidenceCategory} onChange={event => setEvidenceCategory(event.target.value)}>
              {['counterexample', 'test_case', 'expected_output', 'source_observation', 'explanation'].map(category => <option key={category}>{category}</option>)}
            </select></label>
            <label>Criterion<select name="criterion">
              {record.criteria.map(item => <option key={item.digest} value={item.digest}>{item.value.function} · upper bound {item.value.inclusive_upper}</option>)}
            </select></label>
            {['counterexample', 'test_case', 'expected_output'].includes(evidenceCategory) && <>
              <label>Integer input<input name="input" type="number" min={-1000000} max={1000000} required /></label>
              <label>Expected value<select name="expected"><option>true</option><option>false</option></select></label>
            </>}
            {evidenceCategory === 'source_observation' && <label>Source line<input name="line" type="number" min={1} max={16384} required /></label>}
          </> : <label>Supporting evidence (optional)<select multiple name="evidence_reference" key={revision}>
            {record.evidence.filter(item => item.revision_id === revision).map(item =>
              <option key={item.id} value={`${record.graph.trial_id}/evidence/${item.id}`}>{item.gate_id} · {item.result}</option>,
            )}
          </select></label>}
          <label>Supporting explanation<textarea name="text" maxLength={2000} required /></label>
          <button className="primary" disabled={busy || (kind === 'jury' && !reviewRound)}>Submit contribution</button>
        </form> : <button onClick={account}>Sign in to participate</button>}
        {message && <p role="status">{message}</p>}
      </section>
    </> : <p>Public investigation</p>}
    {failure && <p role="alert">{failure}</p>}
  </main>
}
