
const API_BASE_URL = 'http://127.0.0.1:8000/api/v1'

export interface Investigation {
  id: string
  request: string
  task_type: string
  plan: string[]
  analysis: Record<string, any>
  validation: Record<string, any>
  report: string
  created_at: string
}

export interface InvestigationList {
  items: Investigation[]
  total: number
  limit: number
  offset: number
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`

    try {
      const error = await response.json()
      message = error.detail || message
    } catch {
      // Keep the default error message.
    }

    throw new Error(message)
  }

  return response.json() as Promise<T>
}

export const api = {
  createInvestigation: (requestText: string) =>
    request<Investigation>('/investigations', {
      method: 'POST',
      body: JSON.stringify({ request: requestText }),
    }),

  getInvestigations: (limit = 10, offset = 0) =>
    request<InvestigationList>(
      `/investigations?limit=${limit}&offset=${offset}`,
    ),

  getInvestigation: (id: string) =>
    request<Investigation>(
      `/investigations/${encodeURIComponent(id)}`,
    ),
}
