const KEY = 'tabletap.tableToken'

export function saveTableToken(token) {
  try {
    sessionStorage.setItem(KEY, token)
  } catch {
    // Private browsing can block storage. The token then lasts only until the next page load.
  }
}

export function loadTableToken() {
  try {
    return sessionStorage.getItem(KEY)
  } catch {
    return null
  }
}