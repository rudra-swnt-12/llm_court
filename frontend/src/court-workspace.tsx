import { useRef, useState, type ReactNode } from 'react'
import { agentColor, formatState, isJuryCheckpoint, type AssessmentSlot } from './graph-model'

export function useInspectorNavigation() {
  const panel = useRef<HTMLElement>(null)
  const trigger = useRef<HTMLElement>(null)
  function open(mobileOnly = true) {
    if (mobileOnly && !window.matchMedia('(max-width: 670px)').matches) return
    const active = document.activeElement
    if (active instanceof HTMLElement && !panel.current?.contains(active)) trigger.current = active
    panel.current?.focus()
  }
  function back() {
    if (trigger.current?.isConnected) trigger.current.focus()
    else panel.current?.closest('.court-panels')?.querySelector<HTMLButtonElement>('.inspector-jump')?.focus()
  }
  return { panel, open, back }
}

export function CourtPanels({ rail, children, inspector, navigation }: {
  rail: ReactNode; children: ReactNode; inspector: ReactNode; navigation?: ReturnType<typeof useInspectorNavigation>;
}) {
  const [width, setWidth] = useState(25)
  const fallback = useInspectorNavigation()
  const { panel, open, back } = navigation ?? fallback
  return <div className="court-panels" style={{ '--inspector-width': `${width}%` } as React.CSSProperties}>
    <aside className="court-rail" aria-label="Case navigation">{rail}</aside>
    <section className="court-docket" aria-label="Case proceedings"><button className="plain inspector-jump" onClick={() => open(false)}>Go to context inspector ↓</button>{children}</section>
    <aside className="court-inspect" aria-label="Context inspector" ref={panel} tabIndex={-1}>
      <button className="plain inspector-jump" onClick={back}>↑ Return to dossier</button>
      <details className="panel-sizing"><summary>Resize inspector</summary>
        <label>Inspector width <input aria-label="Inspector width" type="range" min="22" max="38" value={width} onChange={event => setWidth(Number(event.target.value))} /></label>
      </details>
      {inspector}
    </aside>
  </div>
}

export function AgentRoster({ children }: { children: ReactNode }) {
  const [initiallyOpen] = useState(() => window.matchMedia('(min-width: 1001px)').matches)
  return <details className="case-agent-roster" open={initiallyOpen}>
    <summary className="label brass">Agent roster</summary><ul className="agent-roster">{children}</ul>
  </details>
}

export function AgentName({ role, children }: { role: string; children: ReactNode }) {
  return <span className="agent-name" style={{ '--agent': `var(${agentColor[role] ?? '--brass'})` } as React.CSSProperties}>{children}</span>
}

export function RecordedEvents({ events, jury }: {
  events: readonly { sequence: number; type: string; summary: string }[];
  jury?: { localText: string; externalText: string }
}) {
  return <ol className="court-events">{events.map(event => <li key={event.sequence}>
    <span className="label">{String(event.sequence).padStart(2, '0')}</span>
    <div>{event.summary}
      <span className="caption">{event.type === 'trial.node.completed' ? 'Local checkpoint' : event.type}</span>
      {jury && isJuryCheckpoint(event.summary) && <p className="checkpoint-context">{jury.localText}. {jury.externalText} in separate receipts.</p>}
    </div>
  </li>)}</ol>
}

export function ReceiptDetail({ slot, showReason = false }: { slot: AssessmentSlot; showReason?: boolean }) {
  return <div className="receipt-detail">
    <p className="label brass">External inference receipt</p>
    <h3>{slot.slot}</h3>
    <p><code>{slot.model}</code></p>
    <dl className="court-facts">
      <dt>Status</dt><dd>{formatState(slot.state)}</dd>
      {slot.response?.usage && <><dt>Tokens</dt><dd>{slot.response.usage.total_tokens}</dd></>}
      {slot.elapsed_ms != null && <><dt>Slot duration</dt><dd>{(slot.elapsed_ms / 1000).toFixed(3)} s</dd></>}
      {slot.response?.retry_after != null && <><dt>Provider retry-after</dt><dd>{slot.response.retry_after} s</dd></>}
    </dl>
    {slot.response?.assessment?.assessments.map(item => <p key={item.alias}><strong>{item.alias} · {formatState(item.decision)}</strong>{showReason && item.reason && <> · {item.reason}</>}</p>)}
    <p className="caption">Structured advisory output. Deterministic evidence controls the verdict.</p>
  </div>
}
