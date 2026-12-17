export type UserRole =
  | 'admin'
  | 'engineer'
  | 'employee'

export interface User {
  id: number
  name: string
  email: string
  role: UserRole
  is_active: boolean
}

export interface LoginResponse {
  access_token: string
  token_type: string
}

export interface EngineerCreate {
  name: string
  email: string
  password: string
}


export interface EngineerWorkload {
  engineer_id: number
  name: string
  email: string
  active_incidents: number
}