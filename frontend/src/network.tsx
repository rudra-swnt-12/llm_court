import { useEffect, useRef, useState } from 'react'
import cytoscape, { type Core, type LayoutOptions } from 'cytoscape'
import { agentColor, edgeLabel, nodeKey, nodeLabel, type CaseGraph, type GraphNode, type GraphView } from './graph-model'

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
  return { name: 'breadthfirst', directed: true, padding: 24, spacingFactor: 1.25, avoidOverlap: true, nodeDimensionsIncludeLabels: true }
}

export default function Network({ graph, view, theme, selected, onSelect }: {
  graph: CaseGraph; view: GraphView; theme: string; selected: string; onSelect: (node: GraphNode) => void;
}) {
  const canvas = useRef<HTMLDivElement>(null)
  const core = useRef<Core>(null)
  const select = useRef(onSelect)
  const [failed, setFailed] = useState(false)
  select.current = onSelect
  const signature = JSON.stringify(graph)
  const highlighted = useRef(selected)
  highlighted.current = selected

  useEffect(() => {
    if (!canvas.current) return
    const host = canvas.current
    const content: CaseGraph = JSON.parse(signature)
    const computed = getComputedStyle(host)
    const color = (token: string) => computed.getPropertyValue(token).trim()
    const nodeMap = new Map(content.nodes.map(node => [node.id, node]))
    let instance: Core
    try {
      instance = cytoscape({
        container: host, minZoom: .14, maxZoom: 4, userZoomingEnabled: false, boxSelectionEnabled: false,
        elements: [
          ...content.nodes.map(node => ({ data: { id: node.id, label: nodeLabel(node), color: color(agentColor[nodeKey(node.id)] ?? '--brass') } })),
          ...content.edges.map((edge, index) => ({ data: { id: `relationship-${index}`, source: edge.source, target: edge.target, label: view === 'Execution' && edge.relationship === 'trial_stage' ? '' : edgeLabel(edge) } })),
        ],
        layout: graphLayout(content, view, host.clientWidth),
        style: [
          { selector: 'node', style: {
            shape: 'rectangle', width: 148, height: 42, label: 'data(label)', color: color('--text'), 'font-family': 'Geist',
            'font-size': 13, 'text-valign': 'center', 'text-halign': 'center', 'text-wrap': 'wrap', 'text-max-width': '135px',
            'background-color': color('--panel'), 'border-width': 2, 'border-color': 'data(color)',
          } },
          { selector: 'edge', style: { width: 1.5, 'line-color': color('--graph-line'), 'target-arrow-color': color('--graph-line'),
            'target-arrow-shape': 'triangle', 'curve-style': 'bezier', label: 'data(label)', color: color('--muted'),
            'font-size': 9, 'font-family': 'IBM Plex Mono', 'text-background-opacity': 1, 'text-background-color': color('--paper'),
            'text-background-padding': '2px',
          } },
          { selector: '.focused', style: { 'border-width': 4, 'background-color': color('--raised') } },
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
    const resize = new ResizeObserver(() => instance.resize())
    resize.observe(host)
    return () => { resize.disconnect(); instance.destroy(); core.current = null }
  }, [signature, theme, view])

  useEffect(() => {
    core.current?.nodes().removeClass('focused')
    core.current?.getElementById(selected).addClass('focused')
  }, [selected])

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
