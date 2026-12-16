export interface CategoryCount {
  category: string
  count: number
}

export interface DashboardData {

  total_incidents: number
  active_incidents: number
  completed_incidents: number

  overdue_incidents: number
  due_soon_incidents: number

  resolved_within_sla: number
  resolved_after_sla: number

  sla_compliance_rate: number | null
  average_resolution_hours: number | null

  by_status: Record<string, number>
  by_priority: Record<string, number>
  by_category: CategoryCount[]
}