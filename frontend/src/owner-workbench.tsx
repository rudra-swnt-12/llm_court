import { useEffect, useState, type ReactNode } from 'react'
import type { components } from './api-schema'
import { CaseGraphs } from './case-graph'
import { AgentName, AgentRoster, CourtPanels, ReceiptDetail, useInspectorNavigation } from './court-workspace'
import { formatState, juryPresentation, nodeKey, nodeLabel, verdictLabel, type AssessmentSlot, type CaseGraph, type GraphNode, type GraphView } from './graph-model'

type LiveReceipt = components['schemas']['LiveReceipt']
type Candidate = {
  revision_id: string; source: string; content_hash: string; outcome: string;
  evidence: { id: string; summary: string; source_line: number | null; observations: { input: number; expected: boolean; observed: boolean }[] }[];
}

export function OwnerWorkbench({ caseId, candidates, account, theme, children }: {
  caseId: string; candidates: Candidate[]; account: boolean; theme: string;
  children: (jury?: ReturnType<typeof juryPresentation>, refresh?: () => void) => ReactNode;
}) {
  const inspectorNav = useInspectorNavigation()
  const [graph, setGraph] = useState<CaseGraph>()
  const [receipt, setReceipt] = useState<LiveReceipt>()
  const [notice, setNotice] = useState('')
  const [received, setReceived] = useState(false)
  const [attempt, setAttempt] = useState(0)
  const [section, setSection] = useState<'Proceedings' | 'Graphs' | 'Receipts'>('Proceedings')
  const [view, setView] = useState<GraphView>('Execution')
  const [selected, setSelected] = useState<GraphNode>()
  const [slot, setSlot] = useState<AssessmentSlot>()
  const [revision, setRevision] = useState(candidates[0]?.revision_id ?? '')
  const candidate = candidates.find(item => item.revision_id === revision)
  const evidence = candidate?.evidence.find(item => item.id === nodeKey(selected?.id ?? ''))
  const juryNode = graph?.nodes.find(node => node.kind === 'agent' && nodeKey(node.id) === 'jury')
  const jury = juryNode || receipt ? juryPresentation(juryNode, receipt?.receipt ?? []) : undefined

  useEffect(() => {
    const controller = new AbortController()
    const options = { cache: 'no-store' as const, signal: controller.signal }
    setNotice('')
    setReceived(false)
    async function get<T>(suffix: string): Promise<T | undefined> {
      const response = await fetch(`/api/v1/cases/${caseId}/${suffix}`, options)
      if (response.status === 404) return undefined
      if (!response.ok) throw new Error('Case records could not be loaded. Check your session and try again.')
      return await response.json() as T
    }
    void Promise.all([get<CaseGraph>('graph'), account ? get<LiveReceipt>('live') : Promise.resolve(undefined)])
      .then(([nextGraph, nextReceipt]) => {
        if (controller.signal.aborted) return
        setGraph(nextGraph)
        setReceipt(nextReceipt?.case_id === caseId && nextReceipt.synthetic === false ? nextReceipt : undefined)
      })
      .catch((error: Error) => { if (!controller.signal.aborted) setNotice(error.message) })
      .finally(() => { if (!controller.signal.aborted) setReceived(true) })
    return () => controller.abort()
  }, [caseId, account, attempt])

  function selectNode(node: GraphNode) {
    setSlot(undefined)
    setSelected(node)
    if (node.revision_id) setRevision(node.revision_id)
    inspectorNav.open()
  }

  return <CourtPanels navigation={inspectorNav} rail={<>
    <p className="label brass">Case navigation</p>
    <nav aria-label="Owner investigation views">{(['Proceedings', 'Graphs', 'Receipts'] as const).map(item =>
      (item !== 'Receipts' || account) && <button key={item} aria-current={section === item ? 'page' : undefined} onClick={() => setSection(item)}>{item}<span aria-hidden="true">↗</span></button>,
    )}</nav>
    <p className="label brass">Retained revisions</p><div className="revision-picks">{candidates.map(item =>
      <button key={item.revision_id} aria-pressed={item.revision_id === revision} onClick={() => { setRevision(item.revision_id); setSelected(undefined); setSlot(undefined) }}>{item.revision_id}<small>{verdictLabel(item.outcome)}</small></button>,
    )}</div>
    {!!graph?.nodes.some(node => node.kind === 'agent') && <AgentRoster>{graph.nodes.filter(node => node.kind === 'agent').map(node => <li key={node.id}>
        <button className="plain" onClick={() => selectNode(node)}><AgentName role={nodeKey(node.id)}>{node.label}</AgentName></button>
      </li>)}</AgentRoster>}
  </>} inspector={<>
    <p className="label brass">Context inspector</p>
    {slot ? <ReceiptDetail slot={slot} showReason /> : <>
      {selected && <div className="node-inspection"><p className="label brass">{selected.kind}</p><h3>{nodeLabel(selected)}</h3>
        <p className="caption">{selected.id}</p>
        {nodeKey(selected.id) === 'jury' && jury ? <p>{jury.localText}. {jury.externalText}.</p> : selected.state && <p>{formatState(selected.state)}</p>}
        {graph && <ul>{graph.edges.filter(edge => edge.source === selected.id || edge.target === selected.id).map((edge, i) => {
          const peer = graph.nodes.find(node => node.id === (edge.source === selected.id ? edge.target : edge.source))
          return peer && <li key={i}>{edge.relationship} · <button className="plain" onClick={() => selectNode(peer)}>{nodeLabel(peer)}</button></li>
        })}</ul>}
      </div>}
      {candidate && <>
        <h3>{candidate.revision_id}</h3>
        <p>{verdictLabel(candidate.outcome)}</p>
        {evidence && <p>{evidence.summary}{evidence.source_line && ` Line ${evidence.source_line}.`}</p>}
        {evidence?.observations.length ? <table className="evidence-table"><caption className="label">Independent observations</caption><thead><tr><th scope="col">Input</th><th scope="col">Expected</th><th scope="col">Observed</th></tr></thead>
          <tbody>{evidence.observations.map(item => <tr key={item.input} className={item.expected !== item.observed ? 'failed-check' : ''}><th scope="row">{item.input}</th><td>{String(item.expected)}</td><td>{String(item.observed)}{item.expected !== item.observed && ' · Fail'}</td></tr>)}</tbody>
        </table> : null}
        <div className="source-card"><div className="label">Revision source</div><pre><code>{candidate.source.trimEnd().split('\n').map((line, index) =>
          <span className={index + 1 === evidence?.source_line ? 'highlight-line' : ''} key={index}><i aria-hidden="true">{index + 1}</i>{line}</span>,
        )}</code></pre></div>
        <p className="caption">{candidate.content_hash}</p>
      </>}
      {!selected && !candidate && <p>Select a graph node or recorded receipt to inspect it.</p>}
    </>}
  </>}>
    {notice && <p role="alert">{notice} <button onClick={() => setAttempt(value => value + 1)}>Retry loading records</button></p>}
    <div hidden={section !== 'Proceedings'}>
      {jury?.jury.length ? <div className="graph-note"><span>{jury.localText}</span><span>{jury.externalText}</span></div> : null}
      {children(jury, () => setAttempt(value => value + 1))}
    </div>
    {section === 'Graphs' && (!received ? <p role="status">Loading case relationships…</p> : graph
      ? <CaseGraphs graph={graph} view={view} revision={revision} selected={selected?.id ?? ''} theme={theme} onView={setView} onSelect={selectNode} jury={jury} />
      : !notice && <p>No sealed graph is available for this case.</p>)}
    {section === 'Receipts' && <section aria-label="External inference receipts">
      <h2>External inference receipts</h2>
      {!received ? <p role="status">Loading receipts…</p> : receipt ? <>
        <p>{jury?.externalText}. {receipt.reported_tokens} reported tokens · {receipt.held_tokens} held.</p>
        {receipt.receipt.map(item => <button className="submission-row receipt-row" key={item.slot} onClick={() => { setSlot(item); inspectorNav.open() }}><strong>{item.slot}</strong><span>{item.model} · {formatState(item.state)}</span><span aria-hidden="true">↗</span></button>)}
      </> : !notice && <p>No owner-scoped live receipt is available for this case.</p>}
    </section>}
  </CourtPanels>
}
