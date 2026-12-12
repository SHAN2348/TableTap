import { useEffect, useMemo, useState } from 'react'
import { CartContext } from './cartState'

const KEY = 'tabletap.cart'

function loadCart() {
  try {
    return JSON.parse(sessionStorage.getItem(KEY)) || {}
  } catch {
    return {}
  }
}

export function CartProvider({ children }) {
  // Maps a menu item id to { item, quantity }. The prices here are for display only.
  const [cart, setCart] = useState(loadCart)

  useEffect(() => {
    try {
      sessionStorage.setItem(KEY, JSON.stringify(cart))
    } catch {
      // Storage can be blocked. The cart then lasts only while this page stays open.
    }
  }, [cart])

  const value = useMemo(() => {
    const lines = Object.values(cart)
    const count = lines.reduce((sum, line) => sum + line.quantity, 0)
    const totalPaise = lines.reduce((sum, line) => sum + line.item.price_paise * line.quantity, 0)

    return {
      lines,
      count,
      totalPaise,
      quantityOf: (itemId) => cart[itemId]?.quantity || 0,
      add(item) {
        setCart((c) => ({
          ...c,
          [item.id]: { item, quantity: (c[item.id]?.quantity || 0) + 1 },
        }))
      },
      remove(item) {
        setCart((c) => {
          const current = c[item.id]?.quantity || 0
          const next = { ...c }
          if (current <= 1) {
            delete next[item.id]
          } else {
            next[item.id] = { item: c[item.id].item, quantity: current - 1 }
          }
          return next
        })
      },
      clear() {
        setCart({})
      },
    }
  }, [cart])

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>
}