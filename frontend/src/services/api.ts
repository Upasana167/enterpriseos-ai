import { demoInvestigations } from '../data/demoInvestigations'

const IS_DEMO_MODE = import.meta.env.VITE_DEMO_MODE === 'true'

const API_BASE_URL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1'

export const isDemoMode = IS_DEMO_MODE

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
  createInvestigation: async (requestText: string): Promise<Investigation> => {
    if (IS_DEMO_MODE) {
      throw new Error(
        'Live investigation execution is disabled in the public demo. You can explore the pre-generated sample reports instead.',
      )
    }

    return request<Investigation>('/investigations', {
      method: 'POST',
      body: JSON.stringify({ request: requestText }),
    })
  },

  getInvestigations: async (
    limit = 10,
    offset = 0,
  ): Promise<InvestigationList> => {
    if (IS_DEMO_MODE) {
      const items = demoInvestigations.slice(offset, offset + limit)

      return {
        items,
        total: demoInvestigations.length,
        limit,
        offset,
      }
    }

    return request<InvestigationList>(
      `/investigations?limit=${limit}&offset=${offset}`,
    )
  },

  getInvestigation: async (id: string): Promise<Investigation> => {
    if (IS_DEMO_MODE) {
      const item = demoInvestigations.find((record) => record.id === id)

      if (!item) {
        throw new Error('Demo investigation not found.')
      }

      return item
    }

    return request<Investigation>(
      `/investigations/${encodeURIComponent(id)}`,
    )
  },
}

console.log('DEMO MODE CHECK:', import.meta.env.VITE_DEMO_MODE)
