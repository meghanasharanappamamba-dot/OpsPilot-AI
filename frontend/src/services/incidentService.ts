import { apiRequest } from './api'

import type {
  Incident,
  IncidentCreate,
  IncidentUpdate,
  Category
} from '../types/incidents'


export function getIncidents(
  token: string,
  skip = 0,
  limit = 20,
  search = '',
  status = '',
  priority = ''
) {

  const params = new URLSearchParams({

    skip: String(skip),
    limit: String(limit)

  })

  if (search.trim()) {
    params.set('search', search.trim())
  }

  if (status) {
    params.set('status', status)
  }

  if (priority) {
    params.set('priority', priority)
  }

  return apiRequest<Incident[]>(
    `/incidents/?${params.toString()}`,
    {},
    token
  )
}


export function getIncident(
  id: number,
  token: string
) {

  return apiRequest<Incident>(
    `/incidents/${id}`,
    {},
    token
  )
}


export function createIncident(
  data: IncidentCreate,
  token: string
) {

  return apiRequest<Incident>(
    '/incidents/',
    {
      method: 'POST',

      headers: {
        'Content-Type': 'application/json'
      },

      body: JSON.stringify(data)
    },
    token
  )
}


export function getCategories(token: string) {

  return apiRequest<Category[]>(
    '/categories/',
    {},
    token
  )
}


export function getIncidentUpdates(
  id: number,
  token: string
) {

  return apiRequest<IncidentUpdate[]>(
    `/incidents/${id}/updates`,
    {},
    token
  )
}