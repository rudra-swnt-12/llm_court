import { lazy, Suspense, useMemo, useRef, useState } from 'react'
import { edgeLabel, formatState, graphSlice, graphViews, nodeLabel, type CaseGraph, type GraphEdge, type GraphNode, type GraphView } from './graph-model'
import { LoadBoundary } from './load-boundary'

const Network = lazy(() => import('./network'))

const descriptions: Record<GraphView, string> = {
  Execution: 'Follow the retained local stages in execution order. External calls have separate receipts.',
  Knowledge: 'Follow the recorded scope, ontology classifications and applicable rules.',
  Argumentation: 'Trace verified evidence to the claims it supports and the rules applied to the verdict.',
  Revision: 'Follow revision lineage, attached evidence and each candidate’s verdict.',
}

export function CaseGraphs({ graph, view, revision, theme, selected, onView, onSelect, jury }: {
  graph: CaseGraph; view: GraphView; revision: string; theme: string; selected: string;
  onView: (view: GraphView) => void; onSelect: (node: GraphNode) => void;
  jury?: { localText: string; externalText: string };
}) {
  const [query, setQuery] = useState('')
  const relationship = useRef<HTMLDivElement>(null)
  const relationshipTrigger = useRef<HTMLButtonElement>(null)
  const [edge, setEdge] = useState<GraphEdge>()
  const sliced = useMemo(() => graphSlice(graph, view, revision), [graph, view, revision])
  const nodeById = new Map(sliced.nodes.map(node => [node.id, node]))
  const search = query.trim().toLowerCase()
  const matches = sliced.nodes.filter(node =>
    [nodeLabel(node), node.kind, node.state, node.revision_id].some(value => value?.toLowerCase().includes(search)))
  const activeEdge = sliced.edges.find(item => edge && item.source === edge.source && item.target === edge.target && item.relationship === edge.relationship)

  function inspectNode(node: GraphNode) { setEdge(undefined); onSelect(node) }

  return <section className="court-graphs" aria-label="Case graphs">
    <div className="court-switches" role="group" aria-label="Graph views">{graphViews.map(item =>
      <button key={item} aria-pressed={item === view} onClick={() => { onView(item); setEdge(undefined); setQuery('') }}>{item} Graph</button>,
    )}</div>
    <div className="graph-heading"><h2>{view} Graph</h2><span className="label">{sliced.nodes.length} nodes / {sliced.edges.length} links</span></div>
    <p className="graph-key">{descriptions[view]}</p>
    {view === 'Execution' && jury && <div className="graph-note"><span>{jury.localText}</span><span>{jury.externalText}</span></div>}
    {sliced.nodes.length > 0 && <div className="graph-search">
      <label htmlFor="case-graph-search">Find graph nodes</label>
      <input id="case-graph-search" type="search" placeholder="Name, type, status or revision" value={query} onChange={event => setQuery(event.target.value)} />
      {search && <p role="status">{matches.length ? `${matches.length} matching ${matches.length === 1 ? 'node' : 'nodes'}` : 'No matching nodes'}</p>}
      {search && matches.length > 0 && <ul>{matches.map(node =>
        <li key={node.id}><button aria-pressed={selected === node.id} onClick={() => inspectNode(node)}>{nodeLabel(node)}{node.revision_id && ` · ${node.revision_id}`}</button></li>,
      )}</ul>}
    </div>}
    {sliced.nodes.length ? <LoadBoundary fallback={<p className="graph-status" role="status">Interactive drawing unavailable. Use the node and relationship list below.</p>}><Suspense fallback={<p className="graph-status" role="status">Loading interactive graph…</p>}>
      <Network graph={sliced} view={view} theme={theme} selected={selected} onSelect={inspectNode} onEdge={setEdge}
        matching={search ? matches.map(node => node.id) : undefined} selectedEdge={activeEdge} />
    </Suspense></LoadBoundary> : <p className="graph-status">No retained {view.toLowerCase()} relationships for this selection.</p>}
    {activeEdge && <div className="graph-edge-inspector" aria-label="Selected relationship" role="region" ref={relationship} tabIndex={-1}>
      <p className="label brass">Selected relationship</p>
      <strong>{edgeLabel(activeEdge)}</strong>
      <dl>
        <div><dt>Source</dt><dd><button onClick={() => inspectNode(nodeById.get(activeEdge.source)!)}>{nodeLabel(nodeById.get(activeEdge.source)!)}</button></dd></div>
        <div><dt>Target</dt><dd><button onClick={() => inspectNode(nodeById.get(activeEdge.target)!)}>{nodeLabel(nodeById.get(activeEdge.target)!)}</button></dd></div>
      </dl>
      <p className="caption">Retained relationship in {graph.trial_id}</p>
      <button className="plain" onClick={() => relationshipTrigger.current?.focus()} hidden={!relationshipTrigger.current}>Return to relationship list</button>
    </div>}
    <details className="graph-list"><summary>Accessible node and relationship list</summary>
      <h3>Nodes</h3>
      <ul>{sliced.nodes.map(node => <li key={node.id}><button className="plain" aria-pressed={selected === node.id} onClick={() => inspectNode(node)}>{nodeLabel(node)}{node.revision_id && ` · ${node.revision_id}`}</button>
        <span className="caption"> {node.kind}{node.state && ` · ${node.kind === 'agent' ? 'local ' : ''}${formatState(node.state)}`}</span>
      </li>)}</ul>
      {sliced.edges.length > 0 && <><h3>Relationships</h3><ul>{sliced.edges.map((item, index) =>
        <li key={index}><button className="plain" aria-pressed={activeEdge === item} onClick={event => {
          relationshipTrigger.current = event.currentTarget
          setEdge(item)
          requestAnimationFrame(() => relationship.current?.focus())
        }}>{nodeLabel(nodeById.get(item.source)!)} → {nodeLabel(nodeById.get(item.target)!)} · {edgeLabel(item)}</button></li>,
      )}</ul></>}
    </details>
  </section>
}
