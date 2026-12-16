const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000'

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
  token?: string
): Promise<T> {

  const headers = new Headers(options.headers)

  if (token) {
    headers.set(
      'Authorization',
      `Bearer ${token}`
    )
  }

  const response = await fetch(
    `${API_BASE_URL}${endpoint}`,
    {
      ...options,
      headers
    }
  )

  if (!response.ok) {

    const error = await response.json()
      .catch(() => null)

    throw new Error(
      typeof error?.detail === 'string'
        ? error.detail
        : 'Something went wrong'
    )
  }

  return response.json() as Promise<T>
}