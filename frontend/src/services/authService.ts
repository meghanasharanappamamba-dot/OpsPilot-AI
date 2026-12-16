import { apiRequest } from './api'

import type {
  LoginResponse,
  User
} from '../types/auth'


export async function login(
  email: string,
  password: string
): Promise<LoginResponse> {

  const formData = new URLSearchParams()

  formData.append('username', email)
  formData.append('password', password)

  return apiRequest<LoginResponse>(
    '/auth/login',
    {
      method: 'POST',
      body: formData
    }
  )
}


export async function getProfile(
  token: string
): Promise<User> {

  return apiRequest<User>(
    '/auth/me',
    {},
    token
  )
}