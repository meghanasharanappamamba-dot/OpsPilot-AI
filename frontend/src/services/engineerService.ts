import { apiRequest } from './api'

import type {
  User,
  EngineerCreate,
  EngineerWorkload
} from '../types/auth'

import type {
  EngineerRecommendationResponse
} from '../types/auth'


export function createEngineer(
  data: EngineerCreate,
  token: string
) {

  return apiRequest<User>(
    '/auth/engineers',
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


export function getEngineerWorkload(
  token: string
) {

  return apiRequest<EngineerWorkload[]>(
    '/incidents/engineers/workload',
    {},
    token
  )
}

export function getEngineerRecommendations(

  incidentId: number,

  token: string

) {

  return apiRequest<EngineerRecommendationResponse>(

    `/ml/incidents/${incidentId}/recommend-engineers`,

    {},

    token

  )

}