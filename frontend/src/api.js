const API_URL = import.meta.env.VITE_API_URL

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
  })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    // FastAPI puts our messages in "detail". Validation errors send a list instead.
    const message = Array.isArray(data.detail)
      ? 'Please enter a 4-digit PIN.'
      : data.detail || 'Something went wrong. Please try again.'
    throw new ApiError(response.status, message)
  }
  return data
}

export function unlockTable(qrToken, pin) {
  return request('/tables/unlock', {
    method: 'POST',
    body: JSON.stringify({ qr_token: qrToken, pin }),
  })
}

export function getMyTable(tableToken) {
  return request('/tables/me', {
    headers: { Authorization: `Bearer ${tableToken}` },
  })
}

export function getMenu(restaurantId) {
  return request(`/menu/${restaurantId}`)
}