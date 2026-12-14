import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ApiError, getMyOrders, getMyTable, requestService } from '../api'
import { loadTableToken } from '../tableSession'
import PayBill from '../components/PayBill'

const STEPS = [
  { key: 'pending', label: 'Sent to kitchen' },
  { key: 'preparing', label: 'Cooking' },
  { key: 'served', label: 'Served' },
]

const SERVICES = [
  { type: 'water', label: 'Water' },
  { type: 'cleaning', label: 'Clean table' },
  { type: 'waiter', label: 'Call waiter' },
]

function StatusSteps({ status }) {
  const current = STEPS.findIndex((step) => step.key === status)
  return (
    <ol className="mt-3 flex gap-2 text-xs">
      {STEPS.map((step, index) => (
        <li
          key={step.key}
          className={`flex-1 rounded-full px-2 py-1 text-center font-semibold ${
            index <= current ? 'bg-herb text-paper' : 'bg-ink/10 text-muted'
          }`}
        >
          {step.label}
        </li>
      ))}
    </ol>
  )
}

export default function OrderTracker() {
  const [sessionId, setSessionId] = useState(null)
  const [sessionStatus, setSessionStatus] = useState(null)
  const [orders, setOrders] = useState([])
  const [error, setError] = useState(() =>
    loadTableToken() ? '' : 'Scan the QR code on your table to see your orders.'
  )
  const [sent, setSent] = useState({})
  const [busyType, setBusyType] = useState('')

  // Check the table and its orders every five seconds. Live updates come in Module 9.
  useEffect(() => {
    const token = loadTableToken()
    if (!token) return

    async function load() {
      try {
        // Ask for the table every time, so a bill paid on this page updates here.
        const info = await getMyTable(token)
        setSessionId(info.session_id)
        setSessionStatus(info.session_status)
        if (info.session_id) {
          setOrders(await getMyOrders(token, info.session_id))
        }
        setError('')
      } catch (err) {
        setError(err instanceof ApiError ? err.message : 'Connection lost. Retrying…')
      }
    }

    load()
    const timer = setInterval(load, 5000)
    return () => clearInterval(timer)
  }, [])

  const billOpen = sessionStatus === 'active'

  async function askForService(type) {
    const token = loadTableToken()
    if (!token || !billOpen || !sessionId) return
    setBusyType(type)
    try {
      await requestService(token, sessionId, type)
      setSent((s) => ({ ...s, [type]: true }))
      setTimeout(() => setSent((s) => ({ ...s, [type]: false })), 8000)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not send the request.')
    } finally {
      setBusyType('')
    }
  }

  return (
    <main className="mx-auto max-w-xl px-4 pb-10 pt-4">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-semibold">Your orders</h1>
        <Link to="/menu" className="text-sm font-semibold text-chili">Back to menu</Link>
      </div>

      {sessionStatus === 'closed' && (
        <p className="mt-4 rounded-2xl bg-herb/15 p-4 font-semibold text-herb">
          Bill paid. Thank you! Scan the table QR code to start a new bill.
        </p>
      )}
      {sessionStatus === 'cash_pending' && (
        <p className="mt-4 rounded-2xl bg-saffron/30 p-4 font-semibold">
          Please pay at the counter. A staff member will close your bill.
        </p>
      )}

      {orders.length === 0 ? (
        <p className="py-10 text-center text-muted">No orders yet.</p>
      ) : (
        <ul className="mt-4 space-y-4">
          {orders.map((order) => (
            <li key={order.id} className="rounded-2xl bg-ink/5 p-4 ring-1 ring-ink/10">
              <p className="text-sm text-muted">{order.is_add_on ? 'Added on' : 'First order'}</p>
              <ul className="mt-1">
                {order.items.map((line, index) => (
                  <li key={index}>
                    {line.quantity} × {line.name}
                  </li>
                ))}
              </ul>
              <StatusSteps status={order.kitchen_status} />
            </li>
          ))}
        </ul>
      )}

      {billOpen && (
        <>
          <section className="mt-8">
            <h2 className="font-semibold">Need something?</h2>
            <div className="mt-3 grid grid-cols-3 gap-3">
              {SERVICES.map((service) => (
                <button
                  key={service.type}
                  type="button"
                  onClick={() => askForService(service.type)}
                  disabled={busyType !== ''}
                  className={`rounded-xl py-3 text-sm font-semibold disabled:opacity-40 ${
                    sent[service.type] ? 'bg-herb text-paper' : 'border-2 border-ink/20'
                  }`}
                >
                  {sent[service.type] ? 'Requested ✓' : service.label}
                </button>
              ))}
            </div>
          </section>

          <PayBill sessionId={sessionId} />
        </>
      )}

      {error && <p role="alert" className="mt-4 text-chili">{error}</p>}
    </main>
  )
}