import { useEffect, useState } from 'react'

import type { juryPresentation } from './graph-model'
import type { components } from './api-schema'

type IntelligenceRecord = components['schemas']['InvestigationIntelligence']
type OfflineSummary = components['schemas']['OfflineSummary']

const short = (name: string) => name.split(':').at(-1)
const percent = (value: number) => `${(value * 100).toFixed(1)}%`

export function IntelligencePanel({ caseId, jury: juryStatus }: { caseId: string; jury?: ReturnType<typeof juryPresentation> }) {
  const [record, setRecord] = useState<IntelligenceRecord | null>(null)
  const [error, setError] = useState('')
  const [selection, setSelection] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    setRecord(null)
    setError('')
    setSelection('')
    fetch(`/api/v1/cases/${caseId}/intelligence`, { signal: controller.signal })
      .then(async response => {
        if (response.status === 404) return null
        if (!response.ok) throw new Error('Intelligence record could not be loaded.')
        return await response.json() as IntelligenceRecord
      })
      .then(data => { if (!controller.signal.aborted) setRecord(data) })
      .catch((problem: Error) => { if (!controller.signal.aborted) setError(problem.message) })
    return () => controller.abort()
  }, [caseId])
  if (error) return <p className="owner-error" role="alert">{error}</p>
  if (!record) return null
  const candidate = record.candidates.find(item => item.revision_id === selection) ?? record.candidates[0]
  const jury = record.deliberation
  return (
    <section className="intelligence-panel" aria-label="Investigation intelligence">
      <h3>Investigation intelligence</h3>
      <p className="caption">{record.route.profile} · criterion version {record.ledger.trial.criterion.revision}</p>
      <details>
        <summary>Execution activity</summary>
        {record.route.judicial_policy && <p>{record.route.judicial_policy.reason}</p>}
        <ul>{record.route.activity.map(item => <li key={item.id}><strong>{item.actor}</strong> · {item.id === 'jury' && juryStatus?.jury.length ? `${juryStatus.localText}. ${juryStatus.externalText}.` : `${item.state} · ${item.summary}`}</li>)}</ul>
        <ul>{(record.route.edges ?? []).map(edge =>
          <li key={`${edge.source}:${edge.target}:${edge.kind}`}>{edge.source} → {edge.target} · {edge.kind}</li>,
        )}</ul>
      </details>
      <details>
        <summary>Lex knowledge and precedents</summary>
        <p>{record.knowledge.ontology_version}</p>
        <ul>{record.knowledge.edges.map(edge =>
          <li key={`${edge.source}/${edge.relationship}/${edge.target}`}>
            {short(edge.relationship)} · {short(edge.target)} · {edge.origin}
          </li>,
        )}</ul>
        {record.knowledge.precedents.length
          ? <ul>{record.knowledge.precedents.map(item =>
            <li key={`${item.case_id}/${item.evidence_id}`}>
              {item.case_id} · {item.evidence_id} · {item.channels.join(', ')}
            </li>,
          )}</ul>
          : <p>No eligible precedent was retrieved.</p>}
      </details>
      {record.legacy_advice && <details>
        <summary>Legacy model advice</summary>
        <p>Case {record.legacy_advice.case_id} · {record.legacy_advice.rounds} rounds · advisory only</p>
        {record.legacy_advice.summary && <p>{record.legacy_advice.summary}</p>}
      </details>}
      {candidate && <>
        <label>Active intelligence revision
          <select value={candidate.revision_id} onChange={event => setSelection(event.target.value)}>
            {record.candidates.map(item => <option key={item.revision_id}>{item.revision_id}</option>)}
          </select>
        </label>
        <details>
          <summary>Evidence ledger and revision</summary>
          <p>{record.ledger.revisions.find(item => item.id === candidate.revision_id)?.content_hash}</p>
          <ul>{record.ledger.evidence.filter(item => item.revision_id === candidate.revision_id).map(item =>
            <li key={item.id}>{item.id} · {item.oracle} · {item.run_status} · {item.observation}{item.source_line ? ` · line ${item.source_line}` : ''}</li>,
          )}</ul>
        </details>
        <details>
          <summary>Policy derivation and symbolic check</summary>
          {candidate.symbolic && <p>{candidate.symbolic.status}{candidate.symbolic.counterexample !== null
            ? ` · counterexample at ${candidate.symbolic.counterexample}` : ''}</p>}
          {candidate.isolation && <p>Runtime isolation · {candidate.isolation.state} · {candidate.isolation.reason}</p>}
          <ul>{candidate.policy_reasoning.steps.filter(step => step.rules.length && step.tag.startsWith('+')).map(step =>
            <li key={`${step.tag}:${step.literal}`}>{step.tag} · {step.literal} · {step.rules.join(', ')}</li>,
          )}</ul>
        </details>
        <details>
          <summary>Arguments and objections</summary>
          <ul>{candidate.argumentation.arguments.map(argument =>
            <li key={argument.id}>{argument.label} · {argument.claim}</li>,
          )}</ul>
          <ul>{candidate.argumentation.links.map((link, index) =>
            <li key={index}>{link.source} · {link.kind} · {link.target}</li>,
          )}</ul>
          {candidate.argumentation.objections.map(item => <p key={item.id}>{item.kind} · {item.resolution}</p>)}
          <p className="caption">Argument labels describe the grounded graph. Evidence gates determine the verdict.</p>
        </details>
      </>}
      {jury && <details>
        <summary>Blinded comparisons and reliability</summary>
        <p>Synthetic assessments · {jury.disclosure} · {jury.mitigation.replaceAll('_', ' ').toLowerCase()}</p>
        <p>{Number(jury.metrics.counterfactual_flips)} presentation {Number(jury.metrics.counterfactual_flips) === 1 ? 'flip' : 'flips'} and {Number(jury.metrics.unchanged_flips)} unchanged-input flips across {Number(jury.metrics.pairs)} pairs.</p>
        <p className="caption">{String(jury.metrics.interval_interpretation)}</p>
        <ul>{jury.judgements.filter(item => item.revision_id === candidate?.revision_id).map(item =>
          <li key={item.assessor}>{item.assessor} · {item.decision} · repeat {item.baseline_repeat} · variant {item.counterfactual}</li>,
        )}</ul>
        <ul>{jury.profiles.map(profile =>
          <li key={profile.model.name}>{profile.model.name} {profile.model.version} · {profile.status} · {profile.successes} correct / {profile.failures} incorrect · 95% interval {percent(profile.interval_95[0])}–{percent(profile.interval_95[1])}</li>,
        )}</ul>
      </details>}
    </section>
  )
}


export function OfflineResearchSummary() {
  const [data, setData] = useState<OfflineSummary | null>(null)
  const [error, setError] = useState('')
  async function load() {
    try {
      const response = await fetch('/api/v1/research/offline')
      if (!response.ok) throw new Error('The offline research summary is unavailable.')
      setData(await response.json() as OfflineSummary)
      setError('')
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'The offline research summary is unavailable.')
    }
  }
  return (
    <details className="intelligence-panel">
      <summary>Offline research results</summary>
      {!data && <button onClick={() => void load()}>Load aggregate results</button>}
      {error && <p role="alert">{error}</p>}
      {data && <>
        <p>{data.protocol_id} · {data.split} · {data.live_calls} live calls</p>
        <p>{data.interpretation}</p>
        <ul>{Object.entries(data.arms).map(([name, arm]) =>
          <li key={name}>{name.replaceAll('_', ' ')} · {arm.matching}/{arm.denominator} scoped outcomes · {arm.synthetic_calls} synthetic calls</li>,
        )}</ul>
      </>}
    </details>
  )
}

type TrialGraphView = components['schemas']['TrialGraphView']
type Filing = components['schemas']['OwnerFiling']

export function TrialRelationships({ caseId, onFiling }: { caseId: string; onFiling?: () => void }) {
  const [graph, setGraph] = useState<TrialGraphView | null>(null)
  const [filings, setFilings] = useState<Filing[]>([])
  const [kind, setKind] = useState<'objection' | 'counterargument'>('objection')
  const [failure, setFailure] = useState('')
  async function load() {
    try {
      const [graphResponse, filingsResponse] = await Promise.all([
        fetch(`/api/v1/cases/${caseId}/graph`),
        fetch(`/api/v1/cases/${caseId}/filings`),
      ])
      if (!graphResponse.ok || !filingsResponse.ok) throw new Error('Trial relationships are unavailable.')
      setGraph(await graphResponse.json() as TrialGraphView)
      setFilings(await filingsResponse.json() as Filing[])
      setFailure('')
    } catch (problem) {
      setFailure(problem instanceof Error ? problem.message : 'Trial relationships are unavailable.')
    }
  }
  return (
    <details className="intelligence-panel">
      <summary>Typed relationship and filing records</summary>
      {!graph && <button type="button" onClick={() => void load()}>Load graph and filings</button>}
      {failure && <p role="alert">{failure}</p>}
      {graph && <>
        <p>{graph.nodes.length} entities · {graph.edges.length} relationships</p>
        <details><summary>Inspect relationships</summary>
          <ul>{graph.edges.map((edge, index) =>
            <li key={`${edge.source}/${edge.target}/${index}`}>{edge.relationship} · {edge.source.split('/').at(-1)} → {edge.target.split('/').at(-1)}</li>,
          )}</ul>
        </details>
        <ul>{filings.map(filing => <li key={filing.id}>{filing.kind} · {filing.statement}</li>)}</ul>
        <form onSubmit={async event => {
          event.preventDefault()
          const form = event.currentTarget
          const data = new FormData(form)
          const target = String(data.get('target'))
          const split = target.indexOf('|')
          if (split < 0) return
          try {
            const response = await fetch(`/api/v1/cases/${caseId}/filings`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json', 'Idempotency-Key': crypto.randomUUID() },
              body: JSON.stringify({ kind, target_kind: target.slice(0, split), target_id: target.slice(split + 1),
                statement: String(data.get('statement')) }),
            })
            if (!response.ok) {
              const body = await response.json()
              throw new Error(typeof body.detail === 'string' ? body.detail : 'Filing was rejected.')
            }
            form.reset()
            onFiling?.()
            await load()
          } catch (problem) {
            setFailure(problem instanceof Error ? problem.message : 'Filing was rejected.')
          }
        }}>
          <label>Filing type<select value={kind} onChange={event => setKind(event.target.value as typeof kind)}>
            <option value="objection">Objection</option>
            <option value="counterargument">Counterargument</option>
          </select></label>
          <label>Referenced item<select key={kind} name="target" required>
            <option value="">Select a retained item</option>
            {kind === 'objection'
              ? graph.nodes.filter(node => ['revision', 'evidence', 'claim', 'argument'].includes(node.kind)).map(node =>
                <option key={node.id} value={`${node.kind === 'claim' ? 'argument' : node.kind}|${node.id.split('/').at(-1)}`}>{node.kind} · {node.label}</option>,
              )
              : filings.filter(item => item.kind === 'objection').map(item =>
                <option key={item.id} value={`filing|${item.id}`}>{item.statement}</option>,
              )}
          </select></label>
          <label>Owner statement<textarea name="statement" required maxLength={1200} /></label>
          <button type="submit">File statement</button>
        </form>
      </>}
    </details>
  )
}
