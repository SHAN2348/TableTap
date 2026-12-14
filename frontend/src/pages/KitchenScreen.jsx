import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  ApiError,
  kitchenOrders,
  kitchenServiceRequests,
  kitchenSocketUrl,
  resolveServiceRequest,
  setOrderStatus,
} from '../api'
import { clearKitchenSession, loadKitchenSession } from '../kitchenSession'

const NEXT_STATUS = { pending: 'preparing', preparing: 'served' }
const NEXT_LABEL = { pending: 'Start cooking', preparing: 'Mark served' }
const SERVICE_LABEL = { water: 'Water', cleaning: 'Clean table', waiter: 'Call waiter' }

function beep() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)()
    const osc = ctx.createOscillator()
    const gain = ctx.createGain()
    osc.frequency.value = 880
    gain.gain.value = 0.2
    osc.connect(gain)
    gain.connect(ctx.destination)
    osc.start()
    osc.stop(ctx.currentTime + 0.25)
  } catch {
    // Some browsers block sound. The board still works without it.
  }
}

export default function KitchenScreen() {
  const navigate = useNavigate()
  const [session] = useState(() => loadKitchenSession())
  const [orders, setOrders] = useState([])
  const [requests, setRequests] = useState([])
  const [connected, setConnected] = useState(false)
  const [soundOn, setSoundOn] = useState(false)
  const [message, setMessage] = useState('')
  const seenRef = useRef(null)
  const soundRef = useRef(false)

  useEffect(() => {
    soundRef.current = soundOn
  }, [soundOn])

  const signOut = useCallback(() => {
    clearKitchenSession()
    navigate('/kitchen/login')
  }, [navigate])

  // Reload the full board. The server sends only what the screen needs, so this is safe to repeat.
  const sync = useCallback(async () => {
    if (!session) return
    try {
      const [nextOrders, nextRequests] = await Promise.all([
        kitchenOrders(session.token, session.restaurantId, 0),
        kitchenServiceRequests(session.token, session.restaurantId),
      ])
      setOrders(nextOrders)
      setRequests(nextRequests)
      setMessage('')

      // Beep only for items that weren't on the board at the last refresh.
      const ids = new Set([
        ...nextOrders.map((o) => `order-${o.id}`),
        ...nextRequests.map((r) => `request-${r.id}`),
      ])
      const hasNew = seenRef.current !== null && [...ids].some((id) => !seenRef.current.has(id))
      if (hasNew && soundRef.current) beep()
      seenRef.current = ids
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        signOut()
        return
      }
      setMessage(err instanceof ApiError ? err.message : 'Could not refresh. Retrying…')
    }
  }, [session, signOut])

  useEffect(() => {
    if (!session) navigate('/kitchen/login')
  }, [session, navigate])

  useEffect(() => {
    if (!session) return undefined

    let socket = null
    let retryTimer = null
    let retryDelay = 1000
    let stopped = false

    function connect() {
      socket = new WebSocket(kitchenSocketUrl(session.restaurantId, session.token))
      socket.onopen = () => {
        retryDelay = 1000
        setConnected(true)
        sync() // catch up on anything missed while the connection was down
      }
      socket.onmessage = () => sync()
      socket.onclose = (event) => {
        setConnected(false)
        if (stopped) return
        if (event.code === 1008) {
          // The server rejected the token, so ask for the password again.
          signOut()
          return
        }
        retryTimer = setTimeout(connect, retryDelay)
        retryDelay = Math.min(retryDelay * 2, 10000)
      }
    }

    connect()
    // Load once, even if the socket never opens. The timer keeps this call out of the effect body.
    const firstLoad = setTimeout(sync, 0)
    const poll = setInterval(sync, 30000) // safety net in case an event is missed

    return () => {
      stopped = true
      clearTimeout(firstLoad)
      clearTimeout(retryTimer)
      clearInterval(poll)
      if (socket) socket.close()
    }
  }, [session, sync, signOut])

  async function advance(order) {
    const next = NEXT_STATUS[order.kitchen_status]
    if (!next) return
    try {
      await setOrderStatus(session.token, order.id, next)
      await sync()
    } catch (err) {
      setMessage(err instanceof ApiError ? err.message : 'Could not update the order.')
    }
  }

  async function finishRequest(request) {
    try {
      await resolveServiceRequest(session.token, request.id)
      await sync()
    } catch (err) {
      setMessage(err instanceof ApiError ? err.message : 'Could not mark it done.')
    }
  }

  if (!session) return null

  const openOrders = orders.filter((o) => o.kitchen_status !== 'served')

  return (
    <main className="mx-auto max-w-5xl px-4 pb-10 pt-4">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-display text-3xl font-semibold">Kitchen</h1>
        <div className="flex flex-wrap items-center gap-3 text-sm">
          <span className={`font-semibold ${connected ? 'text-herb' : 'text-chili'}`}>
            {connected ? '● Live' : '● Reconnecting…'}
          </span>
          <button
            type="button"
            onClick={() => {
              setSoundOn(true)
              beep()
            }}
            className="rounded-full border-2 border-ink/20 px-3 py-1 font-semibold"
          >
            {soundOn ? 'Sound on' : 'Turn on sound'}
          </button>
          <button type="button" onClick={signOut} className="rounded-full px-3 py-1 font-semibold text-muted">
            Sign out
          </button>
        </div>
      </header>

      {message && <p role="alert" className="mt-3 text-chili">{message}</p>}

      <section className="mt-6">
        <h2 className="font-semibold">Service requests</h2>
        {requests.length === 0 ? (
          <p className="mt-2 text-muted">None right now.</p>
        ) : (
          <ul className="mt-2 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {requests.map((request) => (
              <li key={request.id} className="flex items-center justify-between rounded-2xl bg-saffron/30 p-4">
                <div>
                  <p className="font-display text-lg font-semibold">{request.table_number}</p>
                  <p>{SERVICE_LABEL[request.request_type] || request.request_type}</p>
                </div>
                <button
                  type="button"
                  onClick={() => finishRequest(request)}
                  className="rounded-xl bg-ink px-4 py-2 font-semibold text-paper"
                >
                  Done
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="mt-8">
        <h2 className="font-semibold">Orders</h2>
        {openOrders.length === 0 ? (
          <p className="mt-2 text-muted">No open orders.</p>
        ) : (
          <ul className="mt-2 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {openOrders.map((order) => (
              <li key={order.id} className="rounded-2xl bg-ink/5 p-4 ring-1 ring-ink/10">
                <div className="flex items-center justify-between">
                  <p className="font-display text-xl font-semibold">{order.table_number}</p>
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
                      order.kitchen_status === 'pending' ? 'bg-saffron' : 'bg-herb text-paper'
                    }`}
                  >
                    {order.kitchen_status === 'pending' ? 'New' : 'Cooking'}
                  </span>
                </div>
                <p className="mt-1 text-xs text-muted">
                  Order #{order.id}
                  {order.is_add_on ? ' · add-on' : ''}
                </p>
                <ul className="mt-3 space-y-1">
                  {order.items.map((line, index) => (
                    <li key={index}>
                      {line.quantity} × {line.name}
                    </li>
                  ))}
                </ul>
                {NEXT_LABEL[order.kitchen_status] && (
                  <button
                    type="button"
                    onClick={() => advance(order)}
                    className="mt-4 w-full rounded-xl bg-chili py-2 font-semibold text-paper"
                  >
                    {NEXT_LABEL[order.kitchen_status]}
                  </button>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  )
}