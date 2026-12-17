import { apiRequest } from './api'
import type { DashboardData } from '../types/analytics'
import type { Incident } from '../types/incidents'

export async function getDashboard(
  token: string
): Promise<DashboardData> {

  return apiRequest<DashboardData>(
    '/analytics/dashboard',
    {},
    token
  )
}


export function getSlaIncidents(
  token: string,
  mode: 'overdue' | 'due-soon',
  skip = 0,
  limit = 20
) {

  const params = new URLSearchParams({
    skip: String(skip),
    limit: String(limit)
  })

  return apiRequest<Incident[]>(
    `/analytics/${mode}?${params.toString()}`,
    {},
    token
  )
}