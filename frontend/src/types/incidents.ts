export type Priority =
  | 'low'
  | 'medium'
  | 'high'
  | 'critical'

export type IncidentStatus =
  | 'open'
  | 'assigned'
  | 'in_progress'
  | 'resolved'
  | 'closed'

export type ImpactLevel =
  | 'low'
  | 'medium'
  | 'high'


export interface Category {
  id: number
  name: string
  description: string | null
}


export interface Incident {

  id: number
  title: string
  description: string

  category_id: number | null

  reported_by: number
  assigned_to: number | null

  priority: Priority
  status: IncidentStatus

  resolution: string | null

  created_at: string
  updated_at: string

  deadline: string | null
  resolved_at: string | null
}


export interface IncidentCreate {

  title: string
  description: string

  category_id: number | null

  impact: ImpactLevel
  urgency: ImpactLevel

}


export interface IncidentUpdate {

  id: number
  incident_id: number
  user_id: number

  action: string
  message: string

  created_at: string
}

export interface CategorySuggestionRequest {

  title: string
  description: string

}


export interface CategorySuggestionResponse {

  category_id: number | null

  category: string | null

  model_score: number | null

  message: string

}

export interface SimilarIncident {

  incident_id: number

  title: string

  category_id: number | null

  resolution: string

  similarity: number

}


export interface ResolutionRecommendationResponse {

  searched_count: number

  matches: SimilarIncident[]

  message: string

}