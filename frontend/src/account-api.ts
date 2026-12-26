export async function api<T>(path: string, method = 'GET', data?: unknown, headers?: HeadersInit): Promise<T> {
  const requestHeaders = new Headers(headers)
  if (data !== undefined) requestHeaders.set('Content-Type', 'application/json')
  const response = await fetch(`/api/v1${path}`, {
    method,
    headers: requestHeaders,
    body: data === undefined ? undefined : JSON.stringify(data),
    cache: 'no-store',
  })
  if (!response.ok) {
    const problem = await response.json().catch(() => ({}))
    throw new Error(typeof problem.detail === 'string' ? problem.detail : 'Check the submitted information and try again.')
  }
  return response.status === 204 ? undefined as T : await response.json() as T
}

export const investigationModes = ['AUDIT', 'GENERATE', 'REPAIR', 'COMPARE', 'POLICY_REVIEW'] as const

export function values(form: HTMLFormElement): Record<string, string> {
  return Object.fromEntries(Array.from(new FormData(form).entries(), ([key, value]) => [key, String(value)]))
}

export function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'The request could not be completed.'
}
