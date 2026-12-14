const KEY = 'tabletap.kitchen'

export function saveKitchenSession(token, restaurantId) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify({ token, restaurantId }))
  } catch {
    // Storage can be blocked. The staff member will just log in again.
  }
}

export function loadKitchenSession() {
  try {
    return JSON.parse(sessionStorage.getItem(KEY))
  } catch {
    return null
  }
}

export function clearKitchenSession() {
  try {
    sessionStorage.removeItem(KEY)
  } catch {
    // Nothing to clear if storage is blocked.
  }
}