import { useState } from 'react'
import type { components } from './api-schema'
import { juryPresentation } from './graph-model'
import { api, errorMessage } from './account-api'

type Preview = components['schemas']['LivePreview']
type Receipt = components['schemas']['LiveReceipt']

export function LiveApproval({ caseId, refresh }: { caseId: string; refresh: () => Promise<void> }) {
  const [preview, setPreview] = useState<Preview | null>(null)
  const [free, setFree] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function run(action: () => Promise<void>) {
    setBusy(true)
    setError('')
    try { await action() } catch (problem) { setError(errorMessage(problem)) }
    finally { setBusy(false) }
  }

  return <details className="intelligence-panel">
    <summary>Optional Groq advisory trial</summary>
    <p>The approved case data goes to Groq using your personal key. The verdict still comes from independent verification and policy.</p>
    <button disabled={busy} type="button" onClick={() => void run(async () => {
      setFree(false)
      setPreview(await api<Preview>(`/cases/${caseId}/live/preview`))
    })}>Preview external disclosure</button>
    {preview && <>
      <p>{preview.max_requests} requests · {preview.max_reserved_tokens} reserved tokens · {preview.max_retries} retries</p>
      <p className="caption entity-identifier">Approval digest {preview.digest}</p>
      <ul>{preview.calls.map(call => <li key={call.slot}>{call.slot} · {call.model} · {call.input_estimate} estimated input tokens</li>)}</ul>
      <details><summary>Inspect exact outbound payloads</summary><pre>{JSON.stringify(preview.calls, null, 2)}</pre></details>
      {preview.enabled ? <>
        <label className="offline-choice">
          <input type="checkbox" checked={free} onChange={event => setFree(event.target.checked)} />
          I verified sufficient free-only quota and no paid fallback for my Groq key.
        </label>
        <button disabled={busy || !free} type="button" onClick={() => void run(async () => {
          await api(`/cases/${caseId}/live/authorize`, 'POST', {
            digest: preview.digest, confirm_disclosure: true, confirm_free_only: true,
          })
          await refresh()
        })}>Authorize disclosure and queue live advisory trial</button>
      </> : <p>Account live inference is disabled on this server.</p>}
    </>}
    {error && <p role="alert">{error}</p>}
  </details>
}

export function LiveReceipts({ caseId }: { caseId: string }) {
  const [receipt, setReceipt] = useState<Receipt | null>(null)
  const [error, setError] = useState('')
  return <details className="intelligence-panel">
    <summary>Live advisory receipt</summary>
    <button type="button" onClick={async () => {
      setError('')
      try { setReceipt(await api<Receipt>(`/cases/${caseId}/live`)) }
      catch (problem) { setError(errorMessage(problem)) }
    }}>Load live advisory receipt</button>
    {receipt && <>
      <p>{receipt.request_attempts} chargeable attempts · {receipt.reported_tokens} provider-reported tokens · {receipt.held_tokens} uncertain tokens held</p>
      {juryPresentation(undefined, receipt.receipt).jury.length > 0 && <p>{juryPresentation(undefined, receipt.receipt).externalText}.</p>}
      {receipt.paired_jury && <p>Live Jury comparisons: {receipt.paired_jury.pairs} matched pairs · {receipt.paired_jury.presentation_flips} presentation changes · {receipt.paired_jury.unchanged_flips} repeat changes</p>}
      <ul>{receipt.receipt.map(call => <li key={call.slot}>
        {call.slot} · {call.model} · {call.state}
        {call.response?.assessment?.assessments.map(value => <p key={value.alias}>{value.alias} · {value.decision} · {value.reason}</p>)}
      </li>)}</ul>
    </>}
    {error && <p role="alert">{error}</p>}
  </details>
}
