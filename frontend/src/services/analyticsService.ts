import { apiRequest } from './api'
import type { DashboardData } from '../types/analytics'

export async function getDashboard(
  token: string
): Promise<DashboardData> {

  return apiRequest<DashboardData>(
    '/analytics/dashboard',
    {},
    token
  )
}
