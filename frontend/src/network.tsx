import { useEffect, useRef, useState } from 'react'
import cytoscape, { type Core, type LayoutOptions } from 'cytoscape'
import { agentColor, edgeLabel, nodeKey, nodeLabel, type CaseGraph, type GraphEdge, type GraphNode, type GraphView } from './graph-model'

function graphLayout(graph: CaseGraph, view: GraphView, width: number): LayoutOptions {
  if (view === 'Execution' && graph.nodes.length > 1 && graph.nodes.length <= 12) {
    const targets = new Set(graph.edges.map(edge => edge.target))
    const first = graph.nodes.find(node => !targets.has(node.id) && graph.edges.some(edge => edge.source === node.id))
    const successor = new Map(graph.edges.map(edge => [edge.source, edge.target]))
    const position = new Map<string, { x: number; y: number }>()
    const columns = width < 485 ? 2 : 4
    function place(id: string) {
      const index = position.size
      const row = Math.floor(index / columns)
      const col = index % columns
      position.set(id, { x: 195 * (row % 2 ? columns - col - 1 : col), y: 106 * row })
    }
    let id = first?.id
    while (id && !position.has(id)) {
      place(id)
      id = successor.get(id)
    }
    graph.nodes.filter(node => !position.has(node.id)).forEach(node => place(node.id))
    return { name: 'preset', positions: Object.fromEntries(position), padding: 26 }
  }
  const revisions = graph.nodes.filter(node => node.kind === 'revision')
  if (view === 'Revision' && revisions.length === 2 && graph.nodes.length <= 11) {
    const positions: Record<string, { x: number; y: number }> = {}
    const narrow = width < 485
    const distance = narrow ? 180 : 390
    revisions.forEach((revision, i) => {
      const x = i * distance
      positions[revision.id] = { x, y: narrow ? 250 : 214 }
      graph.nodes.filter(node => node.revision_id === revision.revision_id && node.kind !== 'revision').forEach((node, index) => {
        positions[node.id] = node.kind === 'verdict'
          ? { x, y: narrow ? 335 : 305 }
          : narrow ? { x, y: 78 + 76 * index } : { x: x - 83 + 166 * index, y: 105 }
      })
    })
    const unplaced = graph.nodes.filter(node => !positions[node.id])
    if (unplaced.length <= 1 && Object.keys(positions).length + unplaced.length === graph.nodes.length) {
      if (unplaced[0]) positions[unplaced[0].id] = { x: distance / 2, y: 0 }
      return { name: 'preset', positions, padding: 24 }
    }
  }
  if (width < 485 && graph.nodes.length <= 16) {
    return { name: 'grid', cols: 2, padding: 18, avoidOverlap: true, condense: true, nodeDimensionsIncludeLabels: true }
  }
  return { name: 'breadthfirst', directed: true, padding: 24, spacingFactor: 1.25, avoidOverlap: true, nodeDimensionsIncludeLabels: true }
}

export default function Network({ graph, view, theme, selected, onSelect, onEdge, matching, selectedEdge }: {
  graph: CaseGraph; view: GraphView; theme: string; selected: string; onSelect: (node: GraphNode) => void;
  onEdge?: (edge: GraphEdge) => void; matching?: string[]; selectedEdge?: GraphEdge;
}) {
  const canvas = useRef<HTMLDivElement>(null)
  const core = useRef<Core>(null)
  const select = useRef(onSelect)
  const inspectEdge = useRef(onEdge)
  const [failed, setFailed] = useState(false)
  select.current = onSelect
  inspectEdge.current = onEdge
  const highlighted = useRef(selected)
  highlighted.current = selected

  useEffect(() => {
    if (!canvas.current) return
    const host = canvas.current
    const content = graph
    const computed = getComputedStyle(host)
    const color = (token: string) => computed.getPropertyValue(token).trim()
    const nodeMap = new Map(content.nodes.map(node => [node.id, node]))
    let instance: Core
    try {
      instance = cytoscape({
        container: host, minZoom: .14, maxZoom: 4, userZoomingEnabled: false, boxSelectionEnabled: false,
        elements: [
          ...content.nodes.map(node => ({ data: { id: node.id, label: nodeLabel(node).replace(/([a-z])([A-Z])/g, '$1 $2'), color: color(
            agentColor[node.kind === 'agent' ? nodeKey(node.id) : ''] ?? (node.kind === 'evidence' ? '--pass' : node.kind === 'claim' ? '--agent-examiner' : node.kind === 'verdict' || node.kind === 'policy' ? '--brass' : '--graph-line')) } })),
          ...content.edges.map((edge, index) => ({ data: { id: `relationship-${index}`, source: edge.source, target: edge.target, label: view === 'Execution' || host.clientWidth < 485 || (view === 'Revision' && edge.relationship !== 'revised_as') ? '' : edgeLabel(edge) } })),
        ],
        layout: graphLayout(content, view, host.clientWidth),
        style: [
          { selector: 'node', style: {
            shape: 'rectangle', width: 148, height: 42, label: 'data(label)', color: color('--text'), 'font-family': 'Geist',
            'font-size': 14, 'text-valign': 'center', 'text-halign': 'center', 'text-wrap': 'wrap', 'text-max-width': '135px',
            'background-color': color('--panel'), 'border-width': 2, 'border-color': 'data(color)',
          } },
          { selector: 'edge', style: { width: 1.5, 'line-color': color('--graph-line'), 'target-arrow-color': color('--graph-line'),
            'target-arrow-shape': 'triangle', 'underlay-padding': 8, 'curve-style': 'bezier', label: 'data(label)', color: color('--muted'),
            'font-size': 9, 'font-family': 'IBM Plex Mono', 'text-background-opacity': 1, 'text-background-color': color('--paper'),
            'text-background-padding': '2px',
          } },
          { selector: 'node.focused', style: { 'border-width': 4, 'background-color': color('--raised') } },
          { selector: 'edge.focused-edge', style: { width: 3, 'line-color': color('--brass'), 'target-arrow-color': color('--brass') } },
          { selector: 'node.dimmed', style: { opacity: .36 } },
        ],
      })
    } catch {
      host.replaceChildren()
      setFailed(true)
      return
    }
    setFailed(false)
    core.current = instance
    instance.getElementById(highlighted.current).addClass('focused')
    instance.on('tap', 'node', event => {
      const node = nodeMap.get(event.target.id())
      if (node) select.current(node)
    })
    instance.on('tap', 'edge', event => {
      const edge = content.edges[Number(event.target.id().slice('relationship-'.length))]
      if (edge) inspectEdge.current?.(edge)
    })
    let width = host.clientWidth
    const resize = new ResizeObserver(() => {
      const nextWidth = host.clientWidth
      instance.resize()
      if ((width < 485) !== (nextWidth < 485)) instance.layout(graphLayout(content, view, nextWidth)).run()
      width = nextWidth
    })
    resize.observe(host)
    return () => { resize.disconnect(); instance.destroy(); core.current = null }
  }, [graph, theme, view])

  useEffect(() => {
    core.current?.nodes().removeClass('focused')
    core.current?.getElementById(selected).addClass('focused')
  }, [selected, graph, theme, view])

  useEffect(() => {
    const ids = matching && new Set(matching)
    core.current?.nodes().forEach(node => { node.toggleClass('dimmed', !!ids && !ids.has(node.id())) })
    core.current?.edges().removeClass('focused-edge')
    if (selectedEdge) {
      const index = graph.edges.indexOf(selectedEdge)
      core.current?.getElementById(`relationship-${index}`).addClass('focused-edge')
    }
  }, [graph, matching, selectedEdge, theme, view])

  function zoom(multiplier: number) {
    const instance = core.current
    if (instance) instance.zoom({ level: instance.zoom() * multiplier, renderedPosition: { x: instance.width() / 2, y: instance.height() / 2 } })
  }

  return <div className="network-frame">
    <div className="network-canvas" ref={canvas} aria-hidden="true" />
    {failed ? <p role="status">Interactive drawing unavailable. Use the node and relationship list below.</p> :
      <div className="network-controls" aria-label="Graph zoom">
        <button onClick={() => zoom(.8)} aria-label="Zoom out">−</button>
        <button onClick={() => core.current?.fit(undefined, 24)}>Fit</button>
        <button onClick={() => zoom(1.25)} aria-label="Zoom in">+</button>
      </div>}
  </div>
}
