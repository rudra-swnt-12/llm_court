import { lazy, Suspense } from 'react'
import { edgeLabel, graphSlice, graphViews, nodeLabel, type CaseGraph, type GraphNode, type GraphView } from './graph-model'

import { LoadBoundary } from './load-boundary'

const Network = lazy(() => import('./network'))

export function CaseGraphs({ graph, view, revision, theme, selected, onView, onSelect, jury }: {
  graph: CaseGraph; view: GraphView; revision: string; theme: string; selected: string;
  onView: (view: GraphView) => void; onSelect: (node: GraphNode) => void;
  jury?: { localText: string; externalText: string };
}) {
  const sliced = graphSlice(graph, view, revision)
  const nodeById = new Map(sliced.nodes.map(node => [node.id, node]))
  return <section className="court-graphs" aria-label="Case graphs">
    <div className="court-switches" aria-label="Graph views">{graphViews.map(item =>
      <button key={item} aria-pressed={item === view} onClick={() => onView(item)}>{item} Graph</button>,
    )}</div>
    <div className="graph-heading"><h2>{view} Graph</h2><span className="label">{sliced.nodes.length} nodes / {sliced.edges.length} links</span></div>
    {view === 'Execution' && jury && <div className="graph-note"><span>{jury.localText}</span><span>{jury.externalText}</span></div>}
    {view === 'Execution' && sliced.edges.length > 0 && <p className="caption graph-key">Arrows follow recorded local stage links.</p>}
    {sliced.nodes.length ? <LoadBoundary fallback={<p className="graph-status" role="status">Interactive drawing unavailable. Use the node and relationship list below.</p>}><Suspense fallback={<p className="graph-status" role="status">Loading interactive graph…</p>}>
      <Network graph={sliced} view={view} theme={theme} selected={selected} onSelect={onSelect} />
    </Suspense></LoadBoundary> : <p className="graph-status">No retained {view.toLowerCase()} relationships for this selection.</p>}
    <details className="graph-list"><summary>Accessible node and relationship list</summary>
      <ul>{sliced.nodes.map(node => <li key={node.id}><button className="plain" aria-pressed={selected === node.id} onClick={() => onSelect(node)}>{nodeLabel(node)}{node.revision_id && ` · ${node.revision_id}`}</button></li>)}</ul>
      {sliced.edges.length > 0 && <ul>{sliced.edges.map((edge, index) =>
        <li key={index}>{nodeLabel(nodeById.get(edge.source)!)} → {nodeLabel(nodeById.get(edge.target)!)} · {edgeLabel(edge)}</li>,
      )}</ul>}
    </details>
  </section>
}
