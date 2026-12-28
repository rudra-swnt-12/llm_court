import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { OwnerWorkbench } from './owner-workbench'
import type { juryPresentation } from './graph-model'
import { LiveApproval, LiveReceipts } from './live-inference'
import { CasePublication } from './case-publication'
import { TrialTimeline } from './trial-events'
import { IntelligencePanel, OfflineResearchSummary, TrialRelationships } from './intelligence'

type Mode = 'GENERATE' | 'AUDIT' | 'REPAIR' | 'COMPARE' | 'POLICY_REVIEW'
const statusPollMs = import.meta.env.VITE_SERVERLESS_EXECUTION === 'true' ? 4_000 : 1_200

type CaseState = 'awaiting_confirmation' | 'queued' | 'running' | 'completed' | 'failed' | 'paused' | 'cancelled'
type Criterion = { function: string; first_input: number; last_input: number; inclusive_upper: number }
type Gate = { id: string; label: string; status: string; evidence_ids: string[] }
type Observation = { input: number; expected: boolean; observed: boolean }
type RepositoryFile = {
  path: string
  source: string
  sha256: string
  status: string
  symbols: { name: string; line: number; kind: string }[]
  imports: { name: string; line: number }[]
}
type RepositoryInventory = { files: RepositoryFile[]; skipped: { path: string; reason: string }[] }
type Evidence = { id: string; summary: string; source_line: number | null; observations: Observation[] }
type Verification = {
  revision_id: string
  content_hash: string
  source: string
  gates: Gate[]
  outcome: string
  evidence: Evidence[]
  source_path?: string | null
  provenance?: { derivations: { claim_id: string; rule: string; classification: string; evidence_ids: string[] }[] }
}
type Investigation = {
  id: string
  state: CaseState
  supersedes_id: string | null
  request: { mode: Mode; criterion: Criterion; additional_criteria?: Criterion[]; candidates: string[] }
  result: null | {
    candidates: Verification[]
    comparison?: { summary: string; preferred_revision: string | null }
    policy_version?: string
    patch?: string
    repair_note?: string
  }
}

const stateLabels: Record<CaseState, string> = {
  awaiting_confirmation: 'Awaiting criteria confirmation',
  queued: 'Queued for verification',
  running: 'Verification in progress',
  completed: 'Verification completed',
  failed: 'Verification failed',
  paused: 'Investigation paused',
  cancelled: 'Investigation cancelled',
}

async function requestCase(path = '', init?: RequestInit) {
  const response = await fetch(`/api/v1/cases${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  })
  if (!response.ok) {
    const error: { detail?: unknown } = await response.json().catch(() => ({}))
    throw new Error(
      typeof error.detail === 'string' ? error.detail : `Request failed (HTTP ${response.status}). Check the declared scope and input.`,
    )
  }
  return await response.json() as Investigation
}

function downloadText(filename: string, contents: string) {
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([contents], { type: 'text/plain;charset=utf-8' }))
  link.download = filename
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 1000)
}

function exportReport(investigation: Investigation) {
  const criterion = investigation.request.criterion
  const lines = [
    'LLM Court — investigation report',
    `Case ${investigation.id}`,
    investigation.request.mode,
    `${criterion.function}(x), inputs ${criterion.first_input}–${criterion.last_input}; expected true through ${criterion.inclusive_upper}.`,
    '',
  ]
  for (const report of investigation.result?.candidates ?? []) {
    lines.push(`${report.revision_id} / ${report.outcome}`, `SHA-256 ${report.content_hash}`)
    if (report.source_path) lines.push(`Repository source: ${report.source_path}`)
    for (const gate of report.gates) lines.push(`  ${gate.label}: ${gate.status}`)
    for (const item of report.evidence) {
      lines.push(`  ${item.summary}${item.source_line ? ` Line ${item.source_line}.` : ''}`)
      for (const row of item.observations.filter(value => value.expected !== value.observed)) {
        lines.push(`    Input ${row.input}: expected ${row.expected}, observed ${row.observed}`)
      }
    }
    lines.push('')
  }
  if (investigation.result?.comparison) lines.push(investigation.result.comparison.summary)
  if (investigation.result?.policy_version) {
    lines.push(`Scope: Python syntax and policy ${investigation.result.policy_version}.`)
  } else {
    lines.push('Scope: Python syntax and the declared integer domain. Other checks were not run.')
  }
  downloadText(`llm-court-${investigation.id}.txt`, lines.join('\n'))
}

export function OwnerInvestigation({ initialCase, theme }: { initialCase?: string; theme: string }) {
  const [token, setToken] = useState('')
  const [session, setSession] = useState(false)
  const [account, setAccount] = useState(false)
  const [offlineDeliberation, setOfflineDeliberation] = useState(false)
  const [extendedPredicate, setExtendedPredicate] = useState(false)
  const [mode, setMode] = useState<Mode>('AUDIT')
  const [trialProfile, setTrialProfile] = useState('summary')
  const [extraCriteria, setExtraCriteria] = useState(0)
  const [repository, setRepository] = useState<RepositoryInventory | null>(null)
  const [selectedFile, setSelectedFile] = useState<RepositoryFile | null>(null)
  const [candidate, setCandidate] = useState('')
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)
  const [previousCase, setPreviousCase] = useState<Investigation | null>(null)
  const [appealCategory, setAppealCategory] = useState('corrected_criterion')
  const [appealRetry, setAppealRetry] = useState<{ key: string; body: string } | null>(null)
  const [investigation, setInvestigation] = useState<Investigation | null>(null)
  const [retry, setRetry] = useState<{ key: string; body: string } | null>(null)
  const id = investigation?.id
  const state = investigation?.state

  useEffect(() => {
    const controller = new AbortController()
    async function restore() {
      try {
        const response = await fetch('/api/v1/account', { signal: controller.signal })
        if (response.ok) {
          setSession(true)
          setAccount((await response.json()).role === 'user')
        }
        if (initialCase) setInvestigation(await requestCase(`/${initialCase}`, { signal: controller.signal }))
      } catch (problem) {
        if (!controller.signal.aborted) setError(problem instanceof Error ? problem.message : 'The case is unavailable.')
      }
    }
    void restore()
    return () => controller.abort()
  }, [initialCase])

  useEffect(() => {
    if (!id || (state !== 'queued' && state !== 'running')) return
    const controller = new AbortController()
    let next: number
    let failures = 0
    async function poll() {
      try {
        const result = await requestCase(`/${id}`, { signal: controller.signal })
        if (controller.signal.aborted) return
        setInvestigation(result)
        setError('')
        failures = 0
        if (result.state !== 'queued' && result.state !== 'running') return
      } catch (problem) {
        if (controller.signal.aborted) return
        failures++
        setError(problem instanceof Error ? problem.message : 'Status is temporarily unavailable.')
      }
      next = window.setTimeout(poll, failures ? Math.max(statusPollMs, 4_000) : statusPollMs)
    }
    next = window.setTimeout(poll, statusPollMs)
    return () => {
      controller.abort()
      window.clearTimeout(next)
    }
  }, [id, state])

  async function ensureSession() {
    if (session) return
    const response = await fetch('/api/v1/session', {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    })
    if (!response.ok) throw new Error('Could not start an owner session. Check the token and browser origin.')
    setSession(true)
    setToken('')
  }

  async function endSession() {
    try {
      const response = await fetch(account ? '/api/v1/account/session' : '/api/v1/session', { method: 'DELETE' })
      if (!response.ok) throw new Error('Could not end the owner session.')
      setSession(false)
      setAccount(false)
      setToken('')
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Could not end the owner session.')
    }
  }

  async function inspectRepository(file: File | undefined) {
    if (!file) return
    setPending(true)
    setError('')
    setSelectedFile(null)
    setRepository(null)
    try {
      await ensureSession()
      const result = await fetch('/api/v1/repositories/inspect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/zip' },
        body: file,
      })
      if (!result.ok) {
        const problem = await result.json().catch(() => ({}))
        throw new Error(typeof problem.detail === 'string' ? problem.detail : 'Repository inspection failed.')
      }
      setRepository(await result.json() as RepositoryInventory)
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Unable to inspect the archive.')
    } finally {
      setPending(false)
    }
  }

  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    const body = JSON.stringify({
      mode,
      trial_profile: trialProfile,
      ...(trialProfile === 'custom' ? { advisory_call_cap: Number(data.get('advisoryCap')) } : {}),
      ...(mode !== 'POLICY_REVIEW' && extraCriteria ? { additional_criteria: Array.from(
        { length: extraCriteria }, (_, index) => ({
          function: String(data.get('function')),
          first_input: Number(data.get(`extra-first-${index}`)),
          last_input: Number(data.get(`extra-last-${index}`)),
          inclusive_upper: Number(data.get(`extra-upper-${index}`)),
        }),
      ) } : {}),
      criterion: {
        function: String(data.get('function')),
        first_input: Number(data.get('first')),
        last_input: Number(data.get('last')),
        inclusive_upper: Number(data.get('upper')),
      },
      candidates: mode === 'GENERATE' ? [] : [
        String(data.get('firstCandidate')),
        ...(mode === 'COMPARE' ? [String(data.get('secondCandidate'))] : []),
      ],
      ...(mode !== 'GENERATE' && selectedFile && candidate === selectedFile.source ? { source_path: selectedFile.path } : {}),
      ...(mode === 'POLICY_REVIEW' ? { policy_version: 'boundary-function/v1' } : {}),
      ...(offlineDeliberation && mode !== 'POLICY_REVIEW' ? { offline_deliberation: true } : {}),
      ...(extendedPredicate && mode !== 'POLICY_REVIEW' ? { verifier_profile: 'predicate_literal_match' } : {}),
      ...((mode === 'AUDIT' || mode === 'REPAIR') && data.get('legacyCase')
        ? { legacy_case_id: Number(data.get('legacyCase')) } : {}),
    })
    const key = retry?.body === body ? retry.key : crypto.randomUUID()
    setRetry({ key, body })
    setPending(true)
    setError('')
    try {
      await ensureSession()
      setInvestigation(await requestCase('', {
        method: 'POST', headers: { 'Idempotency-Key': key }, body,
      }))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Unable to submit investigation.')
    } finally {
      setPending(false)
    }
  }

  async function confirm() {
    setPending(true)
    setError('')
    try {
      setInvestigation(await requestCase(`/${id}/criteria/confirm`, { method: 'POST' }))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Unable to confirm the criterion.')
    } finally {
      setPending(false)
    }
  }

  async function control(action: 'pause' | 'resume' | 'cancel') {
    setPending(true)
    setError('')
    try {
      setInvestigation(await requestCase(`/${id}/control`, {
        method: 'POST', body: JSON.stringify({ action }),
      }))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'The investigation action was unavailable.')
    } finally {
      setPending(false)
    }
  }

  async function appeal(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    const body = JSON.stringify({
      category: appealCategory, reason: String(fields.get('reason')),
      ...(appealCategory === 'corrected_criterion'
        ? { inclusive_upper: Number(fields.get('limit')), criterion_number: Number(fields.get('criterionNumber') ?? 1) }
        : { target_id: String(fields.get('target')) }),
    })
    const key = appealRetry?.body === body ? appealRetry.key : crypto.randomUUID()
    setAppealRetry({ key, body })
    setPending(true)
    setError('')
    try {
      setInvestigation(await requestCase(`/${id}/appeals`, {
        method: 'POST', headers: { 'Idempotency-Key': key }, body,
      }))
      setPreviousCase(null)
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Unable to open the appeal.')
    } finally {
      setPending(false)
    }
  }

  async function loadOriginal() {
    if (!investigation?.supersedes_id) return
    setError('')
    try {
      setPreviousCase(await requestCase(`/${investigation.supersedes_id}`))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Unable to retrieve the original outcome.')
    }
  }

  function renderInvestigation(render: (jury?: ReturnType<typeof juryPresentation>, refresh?: () => void) => React.ReactNode) {
    if (!investigation || investigation.state !== 'completed') return render()
    return <OwnerWorkbench key={investigation.id} caseId={investigation.id} candidates={investigation.result?.candidates ?? []} account={Boolean(account)} theme={theme}>{render}</OwnerWorkbench>
  }

  return (
    <main id="main" className="trial owner">
      <div className="trial-title">
        <div><p className="label brass">OWNER WORKSPACE</p><h1>Investigate code</h1></div>
      </div>
      {!investigation && (
        <form className="owner-content" onSubmit={create}>
          {session ? <div><p className="caption">{account ? 'Account session active' : 'Owner session active'}</p>
            <button type="button" onClick={endSession}>End owner session</button></div>
            : <label>Owner token<input type="password" required autoComplete="off" value={token}
              onChange={event => setToken(event.target.value)} /></label>}
          <label>Mode<select value={mode} onChange={event => setMode(event.target.value as Mode)}>
            <option value="AUDIT">Audit one candidate</option>
            <option value="GENERATE">Generate a boundary function</option>
            <option value="REPAIR">Repair a boundary function</option>
            <option value="COMPARE">Compare two candidates</option>
            <option value="POLICY_REVIEW">Review against a policy</option>
          </select></label>
          <label>Trial profile<select value={trialProfile} onChange={event => setTrialProfile(event.target.value)}>
            <option value="summary">Summary</option>
            <option value="standard">Standard</option>
            <option value="high_court">High Court</option>
            <option value="custom">Custom</option>
          </select></label>
          {trialProfile === 'custom' && <label>Advisory call cap<input type="number" name="advisoryCap" min={0} max={6} defaultValue={6} required /></label>}
          {mode !== 'POLICY_REVIEW' && <label className="offline-choice">
            <input type="checkbox" checked={offlineDeliberation}
              onChange={event => setOfflineDeliberation(event.target.checked)} />
            Include synthetic blinded deliberation
          </label>}
          {mode !== 'POLICY_REVIEW' && <label className="offline-choice">
            <input type="checkbox" checked={extendedPredicate}
              onChange={event => setExtendedPredicate(event.target.checked)} />
            Allow bounded Boolean predicates
          </label>}
          {!account && (mode === 'AUDIT' || mode === 'REPAIR') && <details>
            <summary>Attach a legacy advisory draft</summary>
            <label>Legacy case ID<input name="legacyCase" type="number" min={1} step={1} /></label>
            <p className="caption">Candidate A must exactly match the saved draft. The advice has no verdict authority.</p>
          </details>}
          <fieldset><legend>Acceptance criterion</legend>
            <p>{mode === 'GENERATE'
              ? 'Generation uses the declared boundary to build and verify a Python function.'
              : 'Supply a simple Python function that compares its integer input with an integer constant using < or <=.'}</p>
            <div className="criteria-inputs">
              <label>Function name<input name="function" required defaultValue="eligible" pattern="[A-Za-z_][A-Za-z0-9_]{0,63}" /></label>
              <label>First input<input name="first" required type="number" defaultValue={16} /></label>
              <label>Last input<input name="last" required type="number" defaultValue={20} /></label>
              <label>Inclusive upper limit<input name="upper" required type="number" defaultValue={18} /></label>
            </div>
          </fieldset>
          {mode !== 'POLICY_REVIEW' && <div>
            {Array.from({ length: extraCriteria }, (_, index) => <fieldset key={index}>
              <legend>Supplemental criterion {index + 2}</legend>
              <div className="criteria-inputs">
                <label>Additional first input<input name={`extra-first-${index}`} type="number" required defaultValue={16} /></label>
                <label>Additional last input<input name={`extra-last-${index}`} type="number" required defaultValue={20} /></label>
                <label>Additional cutoff<input name={`extra-upper-${index}`} type="number" required defaultValue={17} /></label>
              </div>
            </fieldset>)}
            {extraCriteria < 3 && <button type="button" onClick={() => setExtraCriteria(extraCriteria + 1)}>Add criterion</button>}
            {extraCriteria > 0 && <button type="button" onClick={() => setExtraCriteria(extraCriteria - 1)}>Remove last criterion</button>}
          </div>}
          {mode === 'POLICY_REVIEW' && <p>Selected policy <strong>boundary-function/v1</strong> requires a single side-effect-free comparison.</p>}
          {mode !== 'GENERATE' && <>
            <details><summary>Inspect a repository ZIP</summary>
              <label>Repository archive<input type="file" accept=".zip,application/zip" disabled={(!token && !session) || pending}
                onChange={event => void inspectRepository(event.target.files?.[0])} /></label>
              {repository && <>
                <label>File to investigate<select defaultValue="" onChange={event => {
                  const file = repository.files.find(item => item.path === event.target.value) ?? null
                  setSelectedFile(file)
                  if (file) setCandidate(file.source)
                }}>
                  <option value="">Select a Python file</option>
                  {repository.files.map(file => <option key={file.path}>{file.path}</option>)}
                </select></label>
                {selectedFile && <ul>{[...selectedFile.symbols, ...selectedFile.imports].map((item, index) =>
                  <li key={index}>{item.name} · line {item.line}</li>)}</ul>}
                {repository.skipped.length > 0 && <p>{repository.skipped.length} Python files exceeded scope.</p>}
              </>}
            </details>
            <label>Candidate A<textarea name="firstCandidate" required rows={5} spellCheck={false}
              value={candidate} onChange={event => setCandidate(event.target.value)} /></label>
          </>}
          {mode === 'COMPARE' && <label>Candidate B<textarea name="secondCandidate" required rows={5} spellCheck={false} /></label>}
          <button className="primary" disabled={pending}>{pending ? 'Submitting…' : 'Review criterion'}</button>
        </form>
      )}
      {investigation && (
        <section className={investigation.state === 'completed' ? 'owner-content owner-workspace' : 'owner-content'}>
          <h2 aria-live="polite">{stateLabels[investigation.state]}</h2>
          <p className="caption entity-identifier">CASE {investigation.id}</p>
          {renderInvestigation((jury, refreshGraph) => <>
          {investigation.state === 'awaiting_confirmation' && (
            <>
              {investigation.request.mode === 'POLICY_REVIEW'
                ? <p>Apply policy boundary-function/v1. Check Python syntax and the supported comparison shape.</p>
                : <p>Check {investigation.request.criterion.function} from {investigation.request.criterion.first_input} through {investigation.request.criterion.last_input}. The result must be true at or below {investigation.request.criterion.inclusive_upper}.</p>}
              {investigation.request.additional_criteria?.map((criterion, index) => <p key={index}>
                Criterion {index + 2}: {criterion.first_input} through {criterion.last_input}, true at or below {criterion.inclusive_upper}.
              </p>)}
              <button className="primary" onClick={confirm} disabled={pending}>{pending ? 'Confirming…' : 'Confirm and queue'}</button>
              {account && <LiveApproval caseId={investigation.id}
                refresh={async () => setInvestigation(await requestCase(`/${investigation.id}`))} />}
            </>
          )}
          {investigation.supersedes_id && <div>
            <button onClick={loadOriginal}>Show original verdict</button>
            {previousCase?.result && <p>Original outcome: {previousCase.result.candidates.map(candidate => candidate.outcome.replaceAll('_', ' ')).join(', ')}</p>}
          </div>}
          {(state === 'queued' || state === 'running' || state === 'paused') && <div className="controls">
            {state === 'paused'
              ? <button disabled={pending} onClick={() => control('resume')}>Resume investigation</button>
              : <button disabled={pending} onClick={() => control('pause')}>Pause investigation</button>}
            <button disabled={pending} onClick={() => control('cancel')}>Cancel investigation</button>
          </div>}
          <TrialTimeline caseId={investigation.id} state={investigation.state} jury={jury} />
          {account && investigation.state !== 'awaiting_confirmation' && <LiveReceipts key={investigation.id} caseId={investigation.id} />}
          {investigation.state === 'completed' && <>
            <IntelligencePanel caseId={investigation.id} jury={jury} />
            <TrialRelationships caseId={investigation.id} onFiling={refreshGraph} />
            <CasePublication key={investigation.id} caseId={investigation.id} />
            <OfflineResearchSummary />
          </>}
          {investigation.result?.comparison && <p>{investigation.result.comparison.summary}</p>}
          {investigation.result?.policy_version && <p>Policy scope {investigation.result.policy_version}</p>}
          {investigation.result?.repair_note && <p>{investigation.result.repair_note}</p>}
          {investigation.result?.patch && <details><summary>Repair patch</summary><pre>{investigation.result.patch}</pre>
            <button onClick={() => downloadText('llm-court-repair.patch', investigation.result?.patch ?? '')}>Download patch</button>
          </details>}
          {investigation.result?.candidates.map(candidate => (
            <article className="candidate-result" key={candidate.revision_id}>
              <h3>{candidate.revision_id} · {candidate.outcome.replaceAll('_', ' ')}</h3>
              {candidate.source_path && <p className="caption">{candidate.source_path}</p>}
              <dl className="gates">{candidate.gates.map(gate => <div key={gate.id}><dt>{gate.label}</dt><dd>{gate.status}</dd></div>)}</dl>
              <ul>{candidate.evidence.map(item => <li key={item.id}>{item.summary} {item.source_line && `Line ${item.source_line}.`}</li>)}</ul>
              <details><summary>Source and content hash</summary>
                <pre>{candidate.source}</pre>
                <code className="digest">{candidate.content_hash}</code>
              </details>
              {candidate.provenance && candidate.provenance.derivations.length > 0 && <details><summary>Rule provenance</summary>
                <ul>{candidate.provenance.derivations.map(item => <li key={item.claim_id}>
                  {item.rule} · {item.classification} · {item.evidence_ids.join(', ')}
                </li>)}</ul>
              </details>}
            </article>
          ))}
          {investigation.result && <>
            <button className="primary" onClick={() => exportReport(investigation)}>Export engineering report</button>
            <a href={`/api/v1/cases/${investigation.id}/export`}>Download redacted JSON</a>
          </>}
          {investigation.state === 'completed' && !investigation.supersedes_id && <details>
            <summary>Appeal the confirmed criterion or request review</summary>
            <form className="appeal-form" onSubmit={appeal}>
              <label>Appeal category<select value={appealCategory} onChange={event => setAppealCategory(event.target.value)}>
                {(investigation.request.mode === 'AUDIT' || investigation.request.mode === 'COMPARE')
                  ? <option value="corrected_criterion">Corrected criterion</option>
                  : <option value="corrected_criterion" disabled>Corrected criterion requires Audit or Compare</option>}
                <option value="evidence_review">Evidence review</option>
                <option value="objection_review">Objection review</option>
              </select></label>
              {appealCategory === 'corrected_criterion' ? <>
                <label>Corrected upper limit<input name="limit" type="number" required /></label>
                {!!investigation.request.additional_criteria?.length && <label>Criterion number
                  <input name="criterionNumber" type="number" min={1} max={1 + investigation.request.additional_criteria.length}
                    defaultValue={1} required />
                </label>}
              </> : <label>Retained evidence or objection ID<input name="target" required maxLength={180} /></label>}
              <label>Reason<textarea name="reason" required maxLength={1000} /></label>
              <button disabled={pending}>{pending ? 'Opening appeal…' : 'Open appeal'}</button>
            </form>
          </details>}
          <button onClick={() => { setInvestigation(null); setRetry(null); setError(''); setPreviousCase(null); setAppealRetry(null); setAppealCategory('corrected_criterion') }}>Start another case</button>
          </>)}
        </section>
      )}
      {error && <p role="alert" className="owner-error">{error}</p>}
    </main>
  )
}
