export function DesignReference() {
  return (
    <main id="main" className="trial owner">
      <div className="trial-title"><div><p className="label brass">DEVELOPMENT REFERENCE</p><h1>Design system</h1></div></div>
      <section className="owner-content">
        <h2>Typography</h2>
        <p>Editorial headings, interface text and technical metadata use separate type scales.</p>
        <p className="label">REV-001 / EVIDENCE RECORDED</p>
        <h2>Controls</h2>
        <div className="controls"><button className="primary">Confirm</button><button>Previous</button><button disabled>Unavailable</button></div>
        <label>Acceptance criterion<input placeholder="Describe the behavior to verify" /></label>
        <h2>Agent and evidence states</h2>
        <div className="diagram-node"><span className="node-symbol" aria-hidden="true">◇</span><div><span className="label">JURY</span><strong>Assessment recorded</strong></div><span className="chip">ADVISORY</span></div>
        <div className="diagram-connector" aria-hidden="true"></div>
        <div className="diagram-node measured"><span className="node-symbol" aria-hidden="true">⊡</span><div><span className="label">VERIFIER</span><strong>Mandatory gate</strong></div><span className="chip alert">FAIL</span></div>
        <h2>Inspector states</h2>
        <p>Queued for verification</p>
        <p className="owner-error">Verification storage unavailable.</p>
        <p className="caption">No evidence has been recorded for this revision.</p>
      </section>
    </main>
  )
}
