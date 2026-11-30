const csrfMethods = new Set(['POST', 'PUT', 'PATCH', 'DELETE'])

export async function apiFetch(path, options = {}) {
  const method = (options.method ?? 'GET').toUpperCase()
  const headers = new Headers(options.headers)

  if (csrfMethods.has(method)) {
    const tokenResponse = await fetch('/api/csrf-token', {
      credentials: 'include',
    })
    const tokenResult = await tokenResponse.json()
    if (!tokenResponse.ok || !tokenResult.csrf_token) {
      throw new Error(tokenResult.error || 'Could not initialize request security.')
    }
    headers.set('X-CSRFToken', tokenResult.csrf_token)
  }

  return fetch(path, {
    ...options,
    headers,
    credentials: 'include',
  })
}
