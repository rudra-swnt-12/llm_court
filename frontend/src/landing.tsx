import { useState } from 'react'

const architecture = [
  { title: 'Independent assessments', mark: '◇', role: 'Defense · Prosecutor · Jury', detail: 'Models review the same requirement independently. The blinded Jury receives candidate aliases and records support, objection or abstention.' },
  { title: 'Verified evidence', mark: '⊡', role: 'Examiner · Forensic Expert · Lex', detail: 'The verifier checks declared inputs against the requirement. Lex identifies applicable law and the policy engine records how it applies.' },
  { title: 'Accountable judgment', mark: '⊞', role: 'Judge · Deterministic policy', detail: 'The advisory Judge submits an assessment. A failed mandatory gate still requires a revision, with a record linking the decision back to the evidence.' },
]

const pillars = [
  ['Ontology and precedent', 'Classify the case and resolve applicable laws. Precedent retrieval stays within the authorized case scope.'],
  ['Defeasible policy reasoning', 'Resolve competing rules and record which strict or defeasible rule applied.'],
  ['Computational argumentation', 'Keep claims, objections and their supporting evidence individually traceable.'],
  ['Deterministic and symbolic verification', 'Check a declared input domain and retain counterexamples alongside the source revision.'],
  ['Bayesian reliability and sensitivity', 'Compare blinded assessments and identical repeats. Reliability stays unweighted until independently verified observations qualify.'],
]

export function Landing({ resume, replay, reference }: { resume: boolean; replay: () => void; reference: () => void }) {
  const [active, setActive] = useState(1)
  return <main id="main" className="landing editorial-landing">
    <section className="court-hero" aria-labelledby="landing-title">
      <div className="hero-copy">
        <p className="label brass">Evidence-grounded software investigation</p>
        <h1 id="landing-title">Intelligence <span className="hero-statement"><em>deserves</em> scrutiny<span>.</span></span></h1>
        <p className="court-deck">Multiple minds. Independent evidence. Accountable judgment.</p>
        <div className="court-actions">
          <button className="primary" onClick={reference}>Inspect the recorded trial <span aria-hidden="true">↗</span></button>
          <button className="plain" onClick={replay}>{resume ? 'Resume guided trial' : 'Explore a guided trial'} <span aria-hidden="true">→</span></button>
        </div>
      </div>
      <div className="court-specimen">
        <div className="specimen-heading label"><span>Boundary evidence</span><span>REV-001 / line 02</span></div>
        <code className="specimen-code">return n <b>&lt;</b> 18</code>
        <div className="specimen-axis" aria-label="Declared range 14 through 21, with the failed check at 18">
          {[14, 15, 16, 17, 18, 19, 20, 21].map(n => <span key={n} className={n === 18 ? 'specimen-boundary' : ''}>{n === 18 && <i aria-hidden="true">×</i>}{n}</span>)}
        </div>
        <div className="specimen-result"><span><small>EXPECTED AT 18</small><strong>true</strong></span><span><small>OBSERVED AT 18</small><strong>false</strong></span></div>
        <p className="specimen-foot"><span aria-hidden="true">⊡</span> A failed mandatory check requires a revision.</p>
        <button className="plain specimen-link" onClick={reference}>Trace this finding <span aria-hidden="true">↗</span></button>
      </div>
    </section>
    <section className="court-section" aria-labelledby="method-title">
      <p className="label brass">The architecture</p>
      <div><h2 id="method-title">From assessment to verdict.</h2>
        <div className="architecture-selector" aria-label="Architecture stages">{architecture.map((item, i) => <button key={item.title} aria-pressed={active === i} onClick={() => setActive(i)}><span aria-hidden="true">{item.mark}</span>{item.title}</button>)}</div>
        <div className="architecture-explanation" aria-live="polite"><span className="label brass">{architecture[active].role}</span><p>{architecture[active].detail}</p></div>
      </div>
    </section>
    <section className="court-section" aria-labelledby="research-title">
      <p className="label brass">Research methods</p><div><h2 id="research-title">Five mechanisms. One record.</h2>
        <ul className="pillar-index">{pillars.map(([title, detail]) => <li key={title}><strong>{title}</strong><p>{detail}</p></li>)}</ul>
      </div>
    </section>
    <section className="court-section court-entry"><p className="label brass">Recorded live trial</p><div><h2>Follow the evidence.</h2><p>Inspect the failing submission, the repaired revision, and the independent record that led to each verdict.</p><button className="primary" onClick={reference}>Open the investigation <span aria-hidden="true">↗</span></button></div></section>
  </main>
}
