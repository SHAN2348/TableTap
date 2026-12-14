import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ApiError, getMyTable, placeOrder } from '../api'
import { useCart } from '../useCart'
import { formatRupees } from '../format'
import { loadTableToken } from '../tableSession'

export default function Cart() {
  const cart = useCart()
  const navigate = useNavigate()
  const [sessionId, setSessionId] = useState(null)
  const [sessionStatus, setSessionStatus] = useState(null)
  const [error, setError] = useState(() =>
    loadTableToken() ? '' : 'Scan the QR code on your table to order.'
  )
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    const token = loadTableToken()
    if (!token) return
    getMyTable(token)
      .then((info) => {
        setSessionId(info.session_id)
        setSessionStatus(info.session_status)
      })
      .catch((err) => setError(err instanceof ApiError ? err.message : 'Could not load your table.'))
  }, [])

  const billOpen = sessionStatus === 'active'

  async function handlePlaceOrder() {
    setError('')
    const token = loadTableToken()
    if (!token) {
      setError('Scan the QR code on your table to order.')
      return
    }
    if (!billOpen || !sessionId) {
      setError('This bill is closed. Scan the table QR code to start a new bill.')
      return
    }
    setBusy(true)
    try {
      await placeOrder(
        token,
        sessionId,
        cart.lines.map((line) => ({ menu_item_id: line.item.id, quantity: line.quantity }))
      )
      cart.clear()
      navigate('/orders')
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not send your order. Please try again.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="mx-auto max-w-xl px-4 pb-10 pt-4">
      <h1 className="font-display text-2xl font-semibold">Your order</h1>

      {sessionStatus && !billOpen && (
        <p className="mt-4 rounded-2xl bg-chili/10 p-4 font-semibold text-chili">
          This bill is closed. Scan the table QR code to start a new bill.
        </p>
      )}

      {cart.lines.length === 0 ? (
        <p className="py-10 text-center text-muted">Nothing here yet. Add dishes from the menu.</p>
      ) : (
        <>
          <ul className="mt-4 divide-y divide-ink/10">
            {cart.lines.map((line) => (
              <li key={line.item.id} className="flex items-center justify-between py-3">
                <div>
                  <p className="font-semibold">{line.item.name_en}</p>
                  <p className="text-sm text-muted">{formatRupees(line.item.price_paise)} each</p>
                </div>
                <div className="flex items-center gap-3">
                  <button
                    type="button"
                    onClick={() => cart.remove(line.item)}
                    aria-label={`Remove one ${line.item.name_en}`}
                    className="h-8 w-8 rounded-full bg-ink/10 font-semibold"
                  >
                    −
                  </button>
                  <span className="w-6 text-center font-semibold">{line.quantity}</span>
                  <button
                    type="button"
                    onClick={() => cart.add(line.item)}
                    aria-label={`Add one ${line.item.name_en}`}
                    className="h-8 w-8 rounded-full bg-chili font-semibold text-paper"
                  >
                    +
                  </button>
                </div>
              </li>
            ))}
          </ul>
          <p className="mt-4 text-sm text-muted">
            Estimated total: <span className="font-semibold text-ink">{formatRupees(cart.totalPaise)}</span>.
            The final bill is calculated by the restaurant.
          </p>
        </>
      )}

      {error && <p role="alert" className="mt-4 text-chili">{error}</p>}

      <div className="mt-6 flex gap-3">
        <button
          type="button"
          onClick={() => navigate('/menu')}
          className="flex-1 rounded-xl border-2 border-ink/20 py-3 font-semibold"
        >
          Back to menu
        </button>
        <button
          type="button"
          onClick={handlePlaceOrder}
          disabled={busy || cart.lines.length === 0 || (sessionStatus !== null && !billOpen)}
          className="flex-1 rounded-xl bg-chili py-3 font-semibold text-paper disabled:opacity-40"
        >
          {busy ? 'Sending…' : 'Send to kitchen'}
        </button>
      </div>
    </main>
  )
}