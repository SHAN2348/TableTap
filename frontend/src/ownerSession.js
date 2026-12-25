const KEY = 'tabletap.owner'

export function saveOwnerSession(token, restaurantId) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify({ token, restaurantId }))
  } catch {
    // Storage can be blocked. The owner simply logs in again.
  }
}

export function loadOwnerSession() {
  try {
    const raw = sessionStorage.getItem(KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function clearOwnerSession() {
  try {
    sessionStorage.removeItem(KEY)
  } catch {
    // Nothing to clear if storage is blocked.
  }
}