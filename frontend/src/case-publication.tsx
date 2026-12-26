import { useState } from 'react'
import type { components } from './api-schema'
import { api, errorMessage, values } from './account-api'

type Preview = components['schemas']['CasePreview']
type PublicCase = components['schemas']['PublicCase']
type Entry = components['schemas']['CommunityRecord']

export function CasePublication({ caseId }: { caseId: string }) {
  const base = `/cases/${caseId}`
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [source, setSource] = useState(false)
  const [preview, setPreview] = useState<Preview | null>(null)
  const [published, setPublished] = useState<PublicCase | null>(null)
  const [entries, setEntries] = useState<Entry[]>([])
  const [notice, setNotice] = useState('')
  const [failure, setFailure] = useState('')
  const [busy, setBusy] = useState(false)
  const content = { title, description, include_source: source }

  async function perform(action: () => Promise<void>) {
    setBusy(true)
    setFailure('')
    setNotice('')
    try { await action() } catch (error) { setFailure(errorMessage(error)) }
    finally { setBusy(false) }
  }

  async function loadEntries() {
    setEntries(await api<Entry[]>(base + '/community'))
  }

  return <details className="intelligence-panel">
    <summary>Publication and community review</summary>
    <form onSubmit={event => {
      event.preventDefault()
      void perform(async () => setPreview(await api<Preview>(base + '/publication/preview', 'POST', content)))
    }}>
      <label>Public title<input value={title} maxLength={120} required onChange={event => { setTitle(event.target.value); setPreview(null) }} /></label>
      <label>Public description<textarea value={description} maxLength={1000}
        onChange={event => { setDescription(event.target.value); setPreview(null) }} /></label>
      <label className="offline-choice"><input type="checkbox" checked={source}
        onChange={event => { setSource(event.target.checked); setPreview(null) }} /> Include recorded source and revisions</label>
      <button disabled={busy}>Preview public case</button>
    </form>
    {preview && <section aria-label="Publication preview">
      <h3>Public preview</h3>
      <p>{preview.case.title} · {preview.case.mode} · {preview.case.verdicts.join(', ')}</p>
      <p>{preview.case.description}</p>
      <p>Visitors can inspect and download this projection. Withdrawing it cannot recall copies they already downloaded.</p>
      <details><summary>Inspect the exact downloadable record</summary><pre>{JSON.stringify(preview.case, null, 2)}</pre></details>
      <button disabled={busy} className="primary" onClick={() => void perform(async () => {
        const next = await api<PublicCase>(base + '/publication', 'PUT', { ...content, confirm: true, digest: preview.digest })
        setPublished(next)
        setPreview(null)
        setNotice('Case is now public.')
      })}>Confirm publication</button>
    </section>}
    <div className="controls">
      <button disabled={busy} onClick={() => void perform(async () => {
        await api(base + '/publication', 'DELETE')
        setPublished(null)
        setPreview(null)
        setNotice('Public access withdrawn. Previously downloaded or copied records can still exist.')
      })}>Make case private</button>
      <button disabled={busy} onClick={() => void perform(async () => {
        setPublished(await api<PublicCase>(`/public-cases/${caseId}`))
      })}>Load published case</button>
      <button disabled={busy} onClick={() => void perform(loadEntries)}>Load community review</button>
    </div>
    {published && <section>
      <a href={`#public/${caseId}`}>Open public case</a>
      <form onSubmit={event => {
        event.preventDefault()
        const data = values(event.currentTarget)
        void perform(async () => {
          const round = await api<number>(base + '/community/jury-round', 'POST', data)
          setNotice(`Opened independent jury round ${round}.`)
        })
      }}>
        <label>Jury question<select name="target_id" required>
          {published.graph.nodes.filter(node => node.kind === 'criterion' || node.kind === 'claim').map(node =>
            <option key={node.id} value={node.id}>{node.label}</option>,
          )}
        </select></label>
        <label>Jury revision<select name="revision_id">
          {published.revisions.map(revision => <option key={revision.id}>{revision.id}</option>)}
        </select></label>
        <button disabled={busy}>Open next Jury round</button>
      </form>
    </section>}
    {entries.map(entry => <article key={entry.id}>
      <h3>{entry.kind} · {entry.state}</h3>
      <p>{entry.text}</p>
      {entry.resolution && <p>{entry.resolution}</p>}
      {entry.kind === 'objection' && ['SUBMITTED', 'UNDER_REVIEW', 'UNRESOLVED'].includes(entry.state) && <form onSubmit={event => {
        event.preventDefault()
        const data = values(event.currentTarget)
        void perform(async () => {
          await api(base + '/community/objections/' + entry.id, 'PUT', data)
          await loadEntries()
        })
      }}>
        <label>Review decision<select name="state">
          {(entry.state === 'UNDER_REVIEW' ? ['ACCEPTED', 'REJECTED', 'UNRESOLVED'] : ['UNDER_REVIEW']).map(state =>
            <option key={state}>{state}</option>,
          )}
        </select></label>
        <label>Review reason<input name="reason" required maxLength={2000} /></label>
        <button disabled={busy}>Record objection review</button>
      </form>}
      {entry.kind === 'objection' && entry.state === 'ACCEPTED' && <form onSubmit={event => {
        event.preventDefault()
        const data = values(event.currentTarget)
        void perform(async () => {
          const successor = await api<{id: string}>(base + '/appeals', 'POST', {
            category: 'objection_review', target_id: entry.id, reason: data.reason,
          }, { 'Idempotency-Key': crypto.randomUUID() })
          location.hash = `owner/${successor.id}`
        })
      }}>
        <label>Linked trial reason<input name="reason" required maxLength={500} /></label>
        <button disabled={busy}>Prepare linked trial</button>
      </form>}
      {entry.kind === 'evidence' && entry.state === 'PROPOSED' && <button disabled={busy} onClick={() => void perform(async () => {
        await api(base + '/community/evidence/' + entry.id + '/verify', 'POST')
        await loadEntries()
      })}>Check against sealed evidence</button>}
      {entry.validation_evidence_id && <p>Independent evidence: {entry.validation_evidence_id}</p>}
    </article>)}
    {notice && <p role="status">{notice}</p>}
    {failure && <p role="alert">{failure}</p>}
  </details>
}
