import { useState } from 'react'
import recording from './boundary-replay.json'
import { projectTimeline } from './trial-events'

type Detail = 'verdict' | 'gate' | 'rule' | 'claim' | 'evidence' | 'revision' | 'source'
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

function outcomeLabel(outcome: string) {
  if (outcome === 'GUILTY_REVISION_REQUIRED') return 'Revision required'
  if (outcome === 'ACQUITTED') return 'Acquitted within scope'
  return 'Inconclusive'
}

export default function GuidedReplay({ start, onStep }: { start: number; onStep: (next: number) => void }) {
  const [step, setStep] = useState(start)
  const [guided, setGuided] = useState(true)
  const [detail, setDetail] = useState<Detail>(() => stages[start - 1].detail)
  const event = replayEvents[step - 1]
  const revision = recording.revisions.find(item => item.revision_id === event.revision_id)!
  const verdictVisible = step === 5 || step === 8
  const evidenceVisible = step === 4 || step === 5 || step >= 7
  const boundary = revision.evidence.find(item => item.observations.length > 0)
  const boundaryGate = revision.gates.find(gate => gate.id === 'boundary')
  const derivation = revision.provenance.derivations.find(item => item.gate_id === 'boundary')

  function changeStep(next: number) {
    setStep(next)
    setDetail(stages[next - 1].detail)
    onStep(next)
  }

  return (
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
  )
}
