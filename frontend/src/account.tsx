import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import type { components } from './api-schema'
import { api, errorMessage, investigationModes, values } from './account-api'

type Profile = components['schemas']['Profile']
type Provider = components['schemas']['ProviderState']
type PersonalCase = components['schemas']['PersonalCase']
type ModerationReport = components['schemas']['ReportView']

export function AccountPanel({ openCase, newCase }: { openCase: (id: string) => void; newCase: () => void }) {
  const [profile, setProfile] = useState<Profile | null>(null)
  const [provider, setProvider] = useState<Provider | null>(null)
  const [cases, setCases] = useState<PersonalCase[]>([])
  const [message, setMessage] = useState('')
  const [failure, setFailure] = useState('')
  const [busy, setBusy] = useState(false)
  const [register, setRegister] = useState(false)
  const [reports, setReports] = useState<ModerationReport[]>([])
  const [offset, setOffset] = useState(0)
  const [query, setQuery] = useState('')

  useEffect(() => {
    let active = true
    api<Profile>('/account').then(data => { if (active) setProfile(data) }).catch(() => undefined)
    return () => { active = false }
  }, [])

  useEffect(() => {
    if (!profile) return
    let active = true
    api<Provider>('/account/providers/groq').then(data => { if (active) setProvider(data) })
      .catch(error => { if (active) setFailure(errorMessage(error)) })
    return () => { active = false }
  }, [profile])

  useEffect(() => {
    if (!profile) return
    let active = true
    const filters = new URLSearchParams(query)
    filters.set('offset', String(offset))
    api<PersonalCase[]>(`/my-cases?${filters}`).then(data => { if (active) setCases(data) })
      .catch(error => { if (active) setFailure(errorMessage(error)) })
    return () => { active = false }
  }, [profile, query, offset])

  async function perform(action: () => Promise<void>) {
    setBusy(true)
    setFailure('')
    setMessage('')
    try { await action() } catch (error) { setFailure(errorMessage(error)) }
    finally { setBusy(false) }
  }

  function authenticate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const login = values(form)
    form.reset()
    void perform(async () => {
      await api(register ? '/account/register' : '/account/login', 'POST', login)
      if (register) {
        setMessage('If registration was available for this address, check your email for a confirmation link.')
        setRegister(false)
      } else {
        setProfile(await api<Profile>('/account'))
      }
    })
  }

  return <main id="main" className={`trial owner registry ${profile ? 'court-account' : 'court-signin'}`}>
    <h1>{profile ? 'My Cases' : 'Account'}</h1>
    <section className="owner-content community-panel">
      {!profile ? <>
        <h2>{register ? 'Register by email' : 'Sign in by email'}</h2>
        <form onSubmit={authenticate}>
          <label>Email<input name="email" type="email" required autoComplete="email" /></label>
          <label>Password<input name="password" type="password" required minLength={register ? 12 : 1}
            maxLength={128} autoComplete={register ? 'new-password' : 'current-password'} /></label>
          <div className="controls">
            <button className="primary" disabled={busy}>{register ? 'Register' : 'Sign in'}</button>
            <button type="button" onClick={() => setRegister(!register)}>{register ? 'Use an existing account' : 'Create an account'}</button>
          </div>
        </form>
      </> : <>
        <div className="controls">
          <button className="primary" type="button" onClick={newCase}>New investigation</button>
          <button type="button" disabled={busy} onClick={() => void perform(async () => {
            await api('/account/session', 'DELETE')
            setProfile(null)
            setCases([])
            setProvider(null)
            setOffset(0)
          })}>Sign out</button>
        </div>
        <form className="court-filters" onSubmit={event => {
          event.preventDefault()
          const data = Object.entries(values(event.currentTarget)).filter(([, value]) => value)
          setCases([])
          setOffset(0)
          setQuery(new URLSearchParams(data).toString())
        }}>
          <label>Search my cases<input name="q" type="search" maxLength={80} /></label>
          <label>Mode<select name="mode"><option value="">Any</option>{investigationModes.map(mode => <option key={mode}>{mode}</option>)}</select></label>
          <label>State<select name="state"><option value="">Any</option>{['awaiting_confirmation', 'queued', 'running', 'completed', 'failed', 'paused', 'cancelled'].map(state => <option key={state}>{state}</option>)}</select></label>
          <label>Visibility<select name="visibility"><option value="">Any</option><option>PRIVATE</option><option>PUBLIC</option></select></label>
          <button>Filter my cases</button>
        </form>
        {cases.length ? <ul className="case-list">{cases.map(item => <li key={item.id}>
          <button type="button" onClick={() => openCase(item.id)}>{item.label}</button>
          <span>{item.mode} · {item.state.replaceAll('_', ' ')} · {item.visibility}</span>
        </li>)}</ul> : <p>No matching cases.</p>}
        <div className="controls">
          {offset > 0 && <button onClick={() => setOffset(offset - 30)}>Previous cases</button>}
          {cases.length === 30 && <button onClick={() => setOffset(offset + 30)}>More cases</button>}
        </div>
        <details>
          <summary>Profile settings</summary>
          <form onSubmit={event => {
            event.preventDefault()
            const data = values(event.currentTarget)
            void perform(async () => {
              setProfile(await api<Profile>('/account', 'PUT', {
                username: data.username || null,
                display_name: data.display_name || null,
              }))
              setMessage('Profile saved.')
            })
          }}>
            <label>Username<input name="username" defaultValue={profile.username ?? ''} pattern="[a-z0-9_]{3,32}" /></label>
            <label>Display name<input name="display_name" maxLength={80} defaultValue={profile.display_name ?? ''} /></label>
            <button disabled={busy}>Save profile</button>
          </form>
        </details>
        {profile.role === 'administrator' && <details>
          <summary>Moderation reports</summary>
          <button disabled={busy} onClick={() => void perform(async () => {
            setReports(await api<ModerationReport[]>('/moderation/reports'))
          })}>Load moderation reports</button>
          <ul className="case-list">{reports.map((report, index) => <li key={`${report.entry_id}-${index}`}>
            <p>{report.reason}</p>
            <div className="controls">
              {[true, false].map(hide => <button key={String(hide)} disabled={busy} onClick={() => void perform(async () => {
                await api(`/moderation/cases/${report.case_id}/entries/${report.entry_id}`, 'PUT', { hide })
                setReports(await api<ModerationReport[]>('/moderation/reports'))
              })}>{hide ? 'Hide contribution' : 'Resolve without hiding'}</button>)}
            </div>
          </li>)}</ul>
        </details>}
        {provider && <details>
          <summary>Groq provider settings</summary>
          <p>{provider.configured ? 'Credential configured' : 'No credential configured'} · {provider.metadata_checks_today} credential checks today.</p>
          {provider.last_validation && <p>Last check: {provider.last_validation}</p>}
          <form onSubmit={event => {
            event.preventDefault()
            const form = event.currentTarget
            const data = values(form)
            const key = form.elements.namedItem('api_key') as HTMLInputElement
            key.value = ''
            void perform(async () => {
              setProvider(await api<Provider>('/account/providers/groq', 'PUT', {
                api_key: data.api_key, model: data.model,
                request_budget: Number(data.request_budget), token_budget: Number(data.token_budget),
              }))
              setMessage('Provider settings saved.')
            })
          }}>
            <label>Groq API key<input type="password" name="api_key" required maxLength={256} autoComplete="off" /></label>
            <label>Preferred model<select name="model" defaultValue={provider.model ?? undefined}>
              {provider.available_models.map(model => <option key={model}>{model}</option>)}
            </select></label>
            <label>Daily inference request budget<input name="request_budget" type="number" min={0} max={24} defaultValue={provider.request_budget} required /></label>
            <label>Daily inference token budget<input name="token_budget" type="number" min={0} max={47616} defaultValue={provider.token_budget} required /></label>
            <button disabled={busy}>Save or replace credential</button>
          </form>
          {provider.configured && <div className="controls">
            <button disabled={busy} onClick={() => void perform(async () => {
              await api('/account/providers/groq', 'DELETE')
              setProvider(await api<Provider>('/account/providers/groq'))
              setMessage('Credential removed.')
            })}>Remove credential</button>
            {provider.metadata_validation_enabled && <button disabled={busy} onClick={() => {
              if (window.confirm('Send this key and the selected model ID to Groq for a model metadata check? This uses zero inference tokens.')) {
                void perform(async () => setProvider(await api<Provider>('/account/providers/groq/validate', 'POST', { confirm: true })))
              }
            }}>Validate with Groq</button>}
          </div>}
        </details>}
      </>}
      {failure && <p role="alert">{failure}</p>}
      {message && <p role="status">{message}</p>}
    </section>
  </main>
}
