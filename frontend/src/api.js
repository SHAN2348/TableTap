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

function authed(token) {
  return { Authorization: `Bearer ${token}` }
}

export function placeOrder(token, sessionId, items) {
  return request(`/sessions/${sessionId}/orders`, {
    method: 'POST',
    headers: authed(token),
    body: JSON.stringify({ items }),
  })
}

export function getMyOrders(token, sessionId) {
  return request(`/sessions/${sessionId}/orders`, { headers: authed(token) })
}

export function requestService(token, sessionId, requestType) {
  return request(`/sessions/${sessionId}/service-requests`, {
    method: 'POST',
    headers: authed(token),
    body: JSON.stringify({ request_type: requestType }),
  })
}

export function startOnlinePayment(token, sessionId, customerPhone) {
  return request(`/sessions/${sessionId}/payments/online`, {
    method: 'POST',
    headers: authed(token),
    body: JSON.stringify({ customer_phone: customerPhone }),
  })
}

export function kitchenLogin(restaurantId, password) {
  return request('/auth/kitchen/login', {
    method: 'POST',
    body: JSON.stringify({ restaurant_id: restaurantId, password }),
  })
}

export function kitchenOrders(token, restaurantId, after = 0) {
  return request(`/kitchen/${restaurantId}/orders?after=${after}`, { headers: authed(token) })
}

export function kitchenServiceRequests(token, restaurantId) {
  return request(`/kitchen/${restaurantId}/service-requests`, { headers: authed(token) })
}

export function setOrderStatus(token, orderId, kitchenStatus) {
  return request(`/kitchen/orders/${orderId}/status`, {
    method: 'PATCH',
    headers: authed(token),
    body: JSON.stringify({ kitchen_status: kitchenStatus }),
  })
}

export function resolveServiceRequest(token, requestId) {
  return request(`/kitchen/service-requests/${requestId}/resolve`, {
    method: 'PATCH',
    headers: authed(token),
  })
}

export function kitchenSocketUrl(restaurantId, token) {
  // Same address as the API, with ws:// instead of http://.
  const wsBase = API_URL.replace(/^http/, 'ws')
  return `${wsBase}/kitchen/${restaurantId}/ws?token=${encodeURIComponent(token)}`
}


export function ownerLogin(ownerEmail, password) {
  return request('/auth/admin/login', {
    method: 'POST',
    body: JSON.stringify({ owner_email: ownerEmail, password }),
  })
}

export function ownerFloor(token) {
  return request('/owner/floor', { headers: authed(token) })
}

export function ownerCloseCash(token, sessionId) {
  return request(`/owner/sessions/${sessionId}/close-cash`, {
    method: 'POST',
    headers: authed(token),
  })
}

export function ownerCancelPayment(token, paymentId) {
  return request(`/owner/payments/${paymentId}/cancel`, {
    method: 'POST',
    headers: authed(token),
  })
}

export function ownerSummary(token, day) {
  const query = day ? `?day=${day}` : ''
  return request(`/owner/summary${query}`, { headers: authed(token) })
}


export function ownerMenu(token) {
  return request('/owner/menu', { headers: authed(token) })
}

export function ownerCreateDish(token, dish) {
  return request('/owner/menu', {
    method: 'POST',
    headers: authed(token),
    body: JSON.stringify(dish),
  })
}

export function ownerUpdateDish(token, itemId, changes) {
  return request(`/owner/menu/${itemId}`, {
    method: 'PATCH',
    headers: authed(token),
    body: JSON.stringify(changes),
  })
}