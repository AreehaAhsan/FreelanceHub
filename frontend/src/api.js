
const API_BASE_URL = '/api/v1'

export async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    }
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const message = Array.isArray(data.detail)
      ? data.detail.map(error => error.msg).join(', ')
      : data.detail || 'Something went wrong'

    throw new Error(message)
  }

  return data
}
