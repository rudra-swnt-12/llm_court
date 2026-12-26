import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import recording from './boundary-replay.json'
import { projectTimeline } from './trial-events'
import { DesignReference } from './design'
import { OwnerInvestigation } from './owner'
import { AccountPanel } from './account'
import { PublicCases } from './public-cases'
import './style.css'

const ownerEnabled = import.meta.env.VITE_ENABLE_OWNER_UI === 'true'

type Detail = 'verdict' | 'gate' | 'rule' | 'claim' | 'evidence' | 'revision' | 'source'
type Theme = 'dark' | 'light'
type Screen = 'home' | 'trial' | 'owner' | 'design' | 'account' | 'public'

function fromHash(): { screen: Screen; id?: string } {
  const [route, id] = location.hash.slice(1).split('/')
  if (import.meta.env.DEV && route === 'design') return { screen: 'design' }
  if (ownerEnabled && (route === 'owner' || route === 'public' || route === 'account')) {
    return { screen: route, id: id && /^[0-9a-f-]{36}$/i.test(id) ? id : undefined }
  }
  return { screen: route === 'trial' ? 'trial' : 'home' }
}

const replayEvents = projectTimeline(recording.events.map(event => ({ ...event, schema_version: 1 as const })))

const stages = [
  { title: 'Read the requirement', body: 'The stipulated range is 16 through 20. The function must return true through age 18, including 18 itself.', detail: 'rule' },
  { title: 'Inspect the submission', body: 'The Defense uses a strict comparison. Read line 2 and decide what happens at the boundary.', detail: 'source' },
  { title: 'Review the jury assessment', body: 'Three simulated jurors supported the first draft. Their recorded opinions provide context for the investigation.', detail: 'claim' },
  { title: 'Open the evidence', body: 'The verifier interpreted the comparison and checked all five declared inputs. At age 18, the expected and observed results differ.', detail: 'evidence' },
  { title: 'Trace the verdict', body: 'The failed mandatory gate requires another revision. Follow the provenance links to the exact source line.', detail: 'verdict' },
  { title: 'Inspect the repair', body: 'The new revision includes age 18. It has its own content hash and must earn its own passing evidence.', detail: 'source' },
  { title: 'Check fresh evidence', body: 'The verifier repeated the same checks against the new revision. All five inputs now match the requirement.', detail: 'evidence' },
  { title: 'Read the assurance scope', body: 'The final outcome covers Python syntax and a five-input integer domain. Other behavior remains unverified.', detail: 'verdict' },
] as const

const provenance: { key: Detail; label: string; id: string }[] = [
  { key: 'verdict', label: 'Verdict', id: 'Outcome' },
  { key: 'gate', label: 'Acceptance gate', id: 'Boundary' },
  { key: 'rule', label: 'Rule application', id: 'Mandatory' },
  { key: 'claim', label: 'Claim', id: 'Inclusive limit' },
  { key: 'evidence', label: 'Evidence & run', id: 'AST verifier' },
  { key: 'revision', label: 'Code revision', id: 'Content hash' },
  { key: 'source', label: 'Source location', id: 'Line 2' },
]

function loadPreference(key: string) {
  try { return localStorage.getItem(key) } catch { return null }
}

function savePreference(key: string, value: string) {
  try { localStorage.setItem(key, value) } catch { /* Storage is optional in replay. */ }
}

function savedStep() {
  const value = Number(loadPreference('llm-court-step') ?? 1)
  return Number.isInteger(value) && value >= 1 && value <= replayEvents.length ? value : 1
}

function outcomeLabel(outcome: string) {
  if (outcome === 'GUILTY_REVISION_REQUIRED') return 'Revision required'
  if (outcome === 'ACQUITTED') return 'Acquitted within scope'
  return 'Inconclusive'
}

function App() {
  const [theme, setTheme] = useState<Theme>(() => loadPreference('llm-court-theme') === 'light' ? 'light' : 'dark')
  const [{ screen, id }, setRoute] = useState(fromHash)
  useEffect(() => {
    const onHash = () => { if (location.hash !== '#main') setRoute(fromHash()) }
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])
  const [step, setStep] = useState(savedStep)
  const [guided, setGuided] = useState(true)
  const [detail, setDetail] = useState<Detail>(() => stages[savedStep() - 1].detail)
  const event = replayEvents[step - 1]
  const revision = recording.revisions.find(item => item.revision_id === event.revision_id)!
  const verdictVisible = step === 5 || step === 8
  const evidenceVisible = step === 4 || step === 5 || step >= 7
  const boundary = revision.evidence.find(item => item.observations.length > 0)
  const boundaryGate = revision.gates.find(gate => gate.id === 'boundary')
  const derivation = revision.provenance.derivations.find(item => item.gate_id === 'boundary')

  document.documentElement.dataset.theme = theme

  function changeStep(next: number) {
    setStep(next)
    setDetail(stages[next - 1].detail)
    savePreference('llm-court-step', String(next))
  }

  function navigate(next: Screen, caseId?: string) {
    history.replaceState(null, '', next === 'home' ? location.pathname : `#${next}${caseId ? '/' + caseId : ''}`)
    setRoute({ screen: next, id: caseId })
    window.scrollTo(0, 0)
  }

  function toggleTheme() {
    const next = theme === 'dark' ? 'light' : 'dark'
    setTheme(next)
    savePreference('llm-court-theme', next)
  }

  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <header className="topbar">
        <button className="brand plain" onClick={() => navigate('home')}>
          <span className="brand-mark" aria-hidden="true">◫</span> LLM COURT
        </button>
        <nav aria-label="Main navigation">
          <button className="plain theme" onClick={toggleTheme}>{theme === 'dark' ? 'Light theme' : 'Dark theme'}</button>
          {ownerEnabled && screen !== 'trial' && screen !== 'design' && <>
            <button className="plain" onClick={() => navigate('public')}>Public Cases</button>
            <button className="plain" onClick={() => navigate('account')}>My Cases / Account</button>
          </>}
          {ownerEnabled && screen === 'home' && <button className="nav-trial" onClick={() => navigate('owner')}>Investigate</button>}
          {screen === 'owner' && <button className="nav-trial" onClick={() => navigate('home')}>Exit workspace</button>}
          {screen === 'home' && <button className="nav-trial" onClick={() => navigate('trial')}>Open trial <span aria-hidden="true">↗</span></button>}
          {screen === 'trial' && <button className="nav-trial" onClick={() => navigate('home')}>Exit replay</button>}
        </nav>
      </header>
      {screen === 'design' ? <DesignReference /> : screen === 'owner' ? <OwnerInvestigation key={id ?? 'new'} initialCase={id} />
        : screen === 'account' ? <AccountPanel openCase={caseId => navigate('owner', caseId)} newCase={() => navigate('owner')} />
          : screen === 'public' ? <PublicCases caseId={id ?? null} openCase={caseId => navigate('public', caseId)}
            closeCase={() => navigate('public')} account={() => navigate('account')} />
            : screen === 'home' ? (
        <main id="main" className="landing">
          <section className="hero">
            <div className="hero-copy">
              <p className="label brass">SOFTWARE VERIFICATION / RECORDED TRIAL</p>
              <h1>Put the code<br />on trial<span className="brass">.</span></h1>
              <p className="intro">Follow a software investigation from the first model assessment to the line of code that decides the verdict.</p>
              <button className="primary" onClick={() => navigate('trial')}>
                {step === 1 ? 'Explore a guided trial' : 'Resume guided trial'} <span aria-hidden="true">↗</span>
              </button>
              <p className="caption">3-minute walkthrough · Synthetic case · No account required</p>
            </div>
            <div className="hero-diagram" aria-label="Recorded trial evidence at a glance">
              <div className="diagram-header label"><span>DEMO-001</span><span>BOUNDARY CHECK</span></div>
              <div className="diagram-node"><span className="node-symbol" aria-hidden="true">◇</span><div><span className="label">ASSESSMENT</span><strong>Jury favors the draft</strong></div><span className="chip">3 / 3</span></div>
              <div className="diagram-connector" aria-hidden="true"></div>
              <div className="diagram-node measured"><span className="node-symbol" aria-hidden="true">⊡</span><div><span className="label">VERIFIED EVIDENCE</span><strong>Age 18 fails</strong></div><span className="chip alert">FAIL</span></div>
              <div className="diagram-connector" aria-hidden="true"></div>
              <div className="diagram-node"><span className="node-symbol" aria-hidden="true">⊞</span><div><span className="label">DETERMINISTIC VERDICT</span><strong>Revision required</strong></div></div>
              <p className="diagram-footer label">RECORDED SOURCE · LINE 02</p>
            </div>
          </section>
          <section className="landing-note">
            <p className="label brass">THE CASE</p>
            <h2>The missing boundary</h2>
            <p>A function excludes one eligible age. Follow the failed check through to the repaired revision and see exactly what the final result covers.</p>
          </section>
        </main>
      ) : (
        <main id="main" className="trial">
          <div className="trial-title">
            <div><p className="label brass">{recording.case_id} / SYNTHETIC REPLAY</p><h1>{recording.title}</h1></div>
            <div className="trial-status"><span className="label">REPLAY POSITION</span><strong>{String(step).padStart(2, '0')} <span>/ 08</span></strong></div>
          </div>
          <div className="workspace">
            <aside className="timeline" aria-label="Trial timeline">
              <h2 className="label">Proceedings</h2>
              <ol>{replayEvents.map(item =>
                <li key={item.event_id}>
                  <button aria-current={item.sequence === step ? 'step' : undefined}
                    disabled={item.sequence > step}
                    onClick={() => changeStep(item.sequence)}>
                    <span>{String(item.sequence).padStart(2, '0')}</span>
                    {item.sequence <= step ? item.summary : 'Upcoming event'}
                  </button>
                </li>,
              )}</ol>
            </aside>
            <section className="proceedings" aria-label="Current trial step">
              <div className="entry" aria-live="polite">
                <p className="label brass">{guided ? 'GUIDED INVESTIGATION' : 'RECORDED EVENT'}</p>
                <h2>{guided ? stages[step - 1].title : event.summary}</h2>
                <p>{guided ? stages[step - 1].body : event.detail}</p>
              </div>
              <div className="controls">
                <button disabled={step === 1} onClick={() => changeStep(step - 1)}>← Previous</button>
                {step < replayEvents.length
                  ? <button className="primary" onClick={() => changeStep(step + 1)}>Next step →</button>
                  : <button className="primary" onClick={() => changeStep(1)}>Restart trial</button>}
              </div>
              <button className="plain guide-toggle" onClick={() => setGuided(!guided)}>{guided ? 'Hide guide' : 'Show guide'}</button>
              {verdictVisible && (
                <section className="provenance">
                  <h3 className="label">Verdict provenance</h3>
                  <ol>{provenance.map(item =>
                    <li key={item.key}><button aria-pressed={detail === item.key} onClick={() => setDetail(item.key)}>
                      <strong>{item.label}</strong><span>{item.id}</span>
                    </button></li>,
                  )}</ol>
                </section>
              )}
            </section>
            <aside className="inspector" aria-label="Context inspector">
              <p className="label brass">CONTEXT INSPECTOR</p>
              {detail === 'rule' && <>
                <h2>Inclusive upper limit</h2><p>Inputs 16–20. Return true when age is less than or equal to 18. The check is mandatory in this case.</p>
                {verdictVisible && derivation && <><p className="label">{derivation.rule}</p><p>{derivation.classification} · {derivation.conclusion.replaceAll('_', ' ')}</p></>}
              </>}
              {detail === 'claim' && <>
                <h2>Candidate assessment</h2>
                {verdictVisible
                  ? <ul>{revision.provenance.arguments.map(argument => <li key={argument.id}><strong>{argument.label}</strong> · {argument.claim}</li>)}</ul>
                  : <p>Three simulated jurors approved the first implementation. Their assessments are advisory.</p>}
              </>}
              {detail === 'source' && <><h2>Source / {revision.revision_id}</h2><pre>{revision.source.trimEnd().split('\n').map((line, index) => <code key={index}><span aria-hidden="true">{index + 1}</span>{line}{'\n'}</code>)}</pre></>}
              {detail === 'revision' && <><h2>{revision.revision_id}</h2><p className="label">SHA-256</p><code className="digest">{revision.content_hash}</code></>}
              {detail === 'gate' && evidenceVisible && <><h2>Mandatory boundary gate</h2><p>{boundaryGate?.status}. The verdict requires recorded evidence for every mandatory gate.</p></>}
              {detail === 'evidence' && evidenceVisible && boundary && (
                <>
                  <h2>Boundary verification</h2>
                  <p>{boundary.summary}</p>
                  <table><caption className="label">Observed results</caption><thead><tr><th scope="col">Age</th><th scope="col">Expected</th><th scope="col">Observed</th></tr></thead>
                    <tbody>{boundary.observations.map(item =>
                      <tr className={item.expected === item.observed ? '' : 'mismatch'} key={item.input}><th scope="row">{item.input}</th><td>{String(item.expected)}</td><td>{String(item.observed)}{item.expected !== item.observed && ' · mismatch'}</td></tr>,
                    )}</tbody>
                  </table>
                  <p className="caption">{boundary.tool} · {boundary.revision_id} · Line {boundary.source_line}</p>
                </>
              )}
              {detail === 'verdict' && verdictVisible && (
                <>
                  <h2>{outcomeLabel(revision.outcome)}</h2>
                  <dl className="gates">{revision.gates.map(gate => <div key={gate.id}><dt>{gate.label}</dt><dd>{gate.status}</dd></div>)}
                    <div><dt>Other requirements</dt><dd>NOT RUN</dd></div>
                  </dl>
                  <p className="caption">This result applies to {revision.revision_id} and the declared verification scope.</p>
                </>
              )}
            </aside>
          </div>
        </main>
      )}
      <footer><span>LLM COURT</span><span>EVIDENCE-GROUNDED CODE REVIEW</span></footer>
    </>
  )
}

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
