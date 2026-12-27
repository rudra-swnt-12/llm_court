export type GraphNode = { id: string; kind: string; label: string; state?: string | null; revision_id?: string | null }
export type GraphEdge = { source: string; target: string; relationship: string }
export type CaseGraph = { trial_id: string; nodes: GraphNode[]; edges: GraphEdge[] }

export const graphViews = ['Execution', 'Knowledge', 'Argumentation', 'Revision'] as const
export type GraphView = (typeof graphViews)[number]

const kinds: Record<GraphView, readonly string[]> = {
  Execution: ['agent'],
  Knowledge: ['knowledge', 'policy', 'precedent', 'criterion'],
  Argumentation: ['claim', 'argument', 'evidence', 'objection', 'filing', 'community', 'derivation', 'policy', 'verdict'],
  Revision: ['revision', 'evidence', 'verdict', 'criterion'],
}

export const nodeKey = (id: string) => id.split('/').at(-1) ?? id

export function graphSlice(graph: CaseGraph, view: GraphView, revision: string): CaseGraph {
  const nodes = graph.nodes.filter(node =>
    kinds[view].includes(node.kind) && (view === 'Revision' || !revision || !node.revision_id || node.revision_id === revision))
  const ids = new Set(nodes.map(node => node.id))
  return { trial_id: graph.trial_id, nodes, edges: graph.edges.filter(edge => ids.has(edge.source) && ids.has(edge.target)) }
}

export const edgeLabel = (edge: GraphEdge) => edge.relationship.replace(/^.*[:#]/, '').replaceAll('_', ' ')

export const formatState = (state: string) => state.replaceAll('_', ' ').toLowerCase()

export function nodeLabel(node: GraphNode): string {
  if (node.label.startsWith('urn:')) return node.label.split(':').at(-1) ?? node.label
  if (node.kind === 'verdict') return verdictLabel(node.label)
  return node.label
}

export function verdictLabel(value: string): string {
  if (value === 'GUILTY_REVISION_REQUIRED') return 'Revision required'
  if (value === 'ACQUITTED') return 'Acquitted within scope'
  if (value === 'INCONCLUSIVE') return 'Inconclusive'
  return formatState(value)
}

export const agentColor: Record<string, string> = {
  defense: '--agent-defense', prosecutor: '--agent-prosecutor', examiner: '--agent-examiner',
  criteria: '--agent-examiner', forensic: '--agent-forensic', archivist: '--agent-archivist',
  investigator: '--agent-investigator', judge: '--agent-judge', jury: '--agent-jury', lex: '--agent-lex',
}

export type AssessmentSlot = {
  slot: string
  model: string
  state: string
  elapsed_ms?: number | null
  response?: {
    usage?: { total_tokens: number } | null
    retry_after?: number | null
    assessment?: { assessments: { alias: string; decision: string; reason?: string }[] } | null
  } | null
}

export function juryPresentation(local: GraphNode | undefined, slots: readonly AssessmentSlot[]) {
  const jury = slots.filter(slot => /^jury(?:-|$)/.test(slot.slot))
  const completed = jury.filter(slot => slot.state.toUpperCase() === 'COMPLETED').length
  const skipped = local?.state?.toLowerCase() === 'skipped'
  const localText = skipped && jury.length ? 'Synthetic Jury path skipped'
    : local?.state ? `Local Jury stage ${formatState(local.state)}` : 'Local Jury stage status unavailable'
  const externalText = jury.length ? `Live Jury assessments completed · ${completed} of ${jury.length}` : 'No live Jury receipts available'
  return { localText, externalText, jury, completed }
}

export const isJuryCheckpoint = (summary: string) => summary === 'Saved the jury stage checkpoint.'
