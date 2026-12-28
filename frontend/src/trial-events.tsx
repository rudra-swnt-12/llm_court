import { useEffect, useState } from 'react'
import { RecordedEvents } from './court-workspace'
import type { juryPresentation } from './graph-model'
import type { components } from './api-schema'

const timelinePollMs = import.meta.env.VITE_SERVERLESS_EXECUTION === 'true' ? 5_000 : 900

type TrialEvent = components['schemas']['TrialEvent']

export function projectTimeline<T extends TrialEvent>(events: readonly T[]): T[] {
  const distinct = new Map(events.map(event => [event.event_id, event]))
  return Array.from(distinct.values()).sort((a, b) => a.sequence - b.sequence)
}

export function TrialTimeline({ caseId, state, jury }: { caseId: string; state: string; jury?: ReturnType<typeof juryPresentation> }) {
  const [events, setEvents] = useState<TrialEvent[]>([])
  const [visible, setVisible] = useState(false)
  const [error, setError] = useState('')
  useEffect(() => {
    if (!visible) return
    const controller = new AbortController()
    let cursor = 0
    let timer: number | undefined
    setEvents([])
    setError('')
    async function refresh() {
      try {
        const response = await fetch(`/api/v1/cases/${caseId}/timeline?after=${cursor}`, { signal: controller.signal })
        if (!response.ok) throw new Error('Timeline was unavailable.')
        const incoming = await response.json() as TrialEvent[]
        if (controller.signal.aborted) return
        cursor = incoming.at(-1)?.sequence ?? cursor
        setEvents(previous => projectTimeline([...previous, ...incoming]))
        if (state === 'queued' || state === 'running' || incoming.length === 128) {
          timer = window.setTimeout(refresh, incoming.length === 128 ? 0 : timelinePollMs)
        }
      } catch (problem) {
        if (!controller.signal.aborted) setError(problem instanceof Error ? problem.message : 'Timeline was unavailable.')
      }
    }
    void refresh()
    return () => {
      controller.abort()
      window.clearTimeout(timer)
    }
  }, [caseId, visible, state])
  return (
    <details onToggle={event => setVisible(event.currentTarget.open)}>
      <summary>Retained trial timeline</summary>
      {error && <p role="alert">{error}</p>}
      <RecordedEvents events={events} jury={jury?.jury.length ? jury : undefined} />
    </details>
  )
}
