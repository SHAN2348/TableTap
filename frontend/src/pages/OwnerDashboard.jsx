import { useCallback, useEffect, useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { QRCodeSVG } from 'qrcode.react'
import {
  ApiError,
  ownerCancelPayment,
  ownerCloseCash,
  ownerFloor,
  ownerSummary,
} from '../api'
import { clearOwnerSession, loadOwnerSession } from '../ownerSession'

const REFRESH_MS = 10000

// Shows paise as rupees, e.g. 72000 -> ₹720.
function rupees(paise) {
  if (paise == null) return '—'
  return `₹${(paise / 100).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`
}

// Today's date in India as YYYY-MM-DD (the server also uses the Indian day).
function todayIST() {
  return new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' })
}

function tableStatus(table) {
  if (!table.session_id || table.session_status === 'closed') {
    return { label: 'Available', tone: 'bg-herb/15 text-herb' }
  }
  if (table.session_status === 'cash_pending') {
    return { label: 'Cash pending', tone: 'bg-chili/15 text-chili' }
  }
  return { label: 'Occupied', tone: 'bg-saffron/25 text-ink' }
}

function Stat({ label, value }) {
  return (
    <div className="rounded-xl bg-paper p-3">
      <dt className="text-sm text-muted">{label}</dt>
      <dd className="font-display text-xl font-semibold">{value}</dd>
    </div>
  )
}

export default function OwnerDashboard() {
  const navigate = useNavigate()
  const [session] = useState(() => loadOwnerSession())
  const [tables, setTables] = useState([])
  const [summary, setSummary] = useState(null)
  const [day, setDay] = useState(todayIST)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [openQrFor, setOpenQrFor] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)

  const token = session?.token

  const signOut = useCallback(() => {
    clearOwnerSession()
    navigate('/owner/login')
  }, [navigate])

  const handleError = useCallback(
    (err) => {
      // An expired or invalid token means the owner must log in again.
      if (err instanceof ApiError && err.status === 401) {
        signOut()
        return
      }
      setError(err instanceof ApiError ? err.message : 'Something went wrong. Please try again.')
    },
    [signOut],
  )

  // Load now, then every 10 seconds. The first load waits a tick so no setState runs
  // synchronously inside the effect body.
  useEffect(() => {
    if (!token) return undefined
    let cancelled = false

    async function load() {
      try {
        const [floor, totals] = await Promise.all([ownerFloor(token), ownerSummary(token, day)])
        if (cancelled) return
        setTables(floor)
        setSummary(totals)
        setError('')
      } catch (err) {
        if (!cancelled) handleError(err)
      }
    }

    const first = setTimeout(load, 0)
    const timer = setInterval(load, REFRESH_MS)
    return () => {
      cancelled = true
      clearTimeout(first)
      clearInterval(timer)
    }
  }, [token, day, reloadKey, handleError])

  if (!token) return <Navigate to="/owner/login" replace />

  async function runAction(action) {
    setBusy(true)
    setError('')
    try {
      await action()
      setReloadKey((k) => k + 1)
    } catch (err) {
      handleError(err)
    } finally {
      setBusy(false)
    }
  }

  function closeCash(table) {
    const ok = window.confirm(
      `Close table T${table.table_number} as paid in cash?\nBill: ${rupees(table.bill_total_paise)}`,
    )
    if (ok) runAction(() => ownerCloseCash(token, table.session_id))
  }

  function cancelPayment(table) {
    const ok = window.confirm(
      `Stop waiting for the online payment on table T${table.table_number}?\n` +
        'If the customer still pays, the bill is still completed.',
    )
    if (ok) runAction(() => ownerCancelPayment(token, table.pending_payment_id))
  }

  const origin = window.location.origin

  return (
    <main className="mx-auto max-w-5xl px-4 py-6">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-3xl font-semibold">Owner dashboard</h1>
          <p className="text-muted">Restaurant {session.restaurantId}</p>
        </div>
        <div className="flex gap-2">
          <Link to="/owner/menu" className="rounded-xl bg-chili px-4 py-2 font-semibold text-paper">
            Menu manager
          </Link>
            <Link
              to="/owner/qr"
              className="rounded-xl border-2 border-ink/20 px-4 py-2 font-semibold"
            >
              QR sheet
            </Link>
          <button
            onClick={signOut}
            className="rounded-xl border-2 border-ink/20 px-4 py-2 font-semibold"
          >
            Sign out
          </button>
        </div>
      </header>

      <section className="mt-6 rounded-2xl border-2 border-ink/10 p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-display text-xl font-semibold">Daily totals</h2>
          <input
            type="date"
            value={day}
            onChange={(e) => setDay(e.target.value)}
            className="rounded-lg border-2 border-ink/20 bg-paper px-3 py-2"
          />
        </div>
        {summary && (
          <dl className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Stat label="Total" value={rupees(summary.total_paise)} />
            <Stat label="Online" value={rupees(summary.online_paise)} />
            <Stat label="Cash" value={rupees(summary.cash_paise)} />
            <Stat label="Bills paid" value={summary.bills_paid} />
          </dl>
        )}
      </section>

      <section className="mt-6">
        <h2 className="font-display text-xl font-semibold">Floor</h2>
        {error && (
          <p role="alert" className="mt-2 text-sm text-chili">
            {error}
          </p>
        )}

        <ul className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {tables.map((table) => {
            const status = tableStatus(table)
            const open = table.session_id && table.session_status !== 'closed'
            const qrUrl = `${origin}/t/${table.qr_token}`
            const showQr = openQrFor === table.table_id

            return (
              <li key={table.table_id} className="rounded-2xl border-2 border-ink/10 p-4">
                <div className="flex items-center justify-between">
                  <span className="font-display text-2xl font-semibold">T{table.table_number}</span>
                  <span className={`rounded-full px-3 py-1 text-sm font-semibold ${status.tone}`}>
                    {status.label}
                  </span>
                </div>

                {open && (
                  <p className="mt-2 text-muted">
                    Bill so far:{' '}
                    <span className="font-semibold text-ink">{rupees(table.bill_total_paise)}</span>
                  </p>
                )}
                {table.pending_payment_id && (
                  <p className="mt-1 text-sm text-chili">An online payment is waiting.</p>
                )}

                <div className="mt-4 flex flex-col gap-2">
                  {open && (
                    <button
                      onClick={() => closeCash(table)}
                      disabled={busy || table.pending_payment_id != null}
                      className="rounded-xl bg-herb py-2 font-semibold text-paper disabled:opacity-40"
                    >
                      Mark cash paid and close
                    </button>
                  )}
                  {table.pending_payment_id && (
                    <button
                      onClick={() => cancelPayment(table)}
                      disabled={busy}
                      className="rounded-xl border-2 border-chili py-2 font-semibold text-chili disabled:opacity-40"
                    >
                      Cancel waiting online payment
                    </button>
                  )}
                  <button
                    onClick={() => setOpenQrFor(showQr ? null : table.table_id)}
                    className="rounded-xl border-2 border-ink/20 py-2 font-semibold"
                  >
                    {showQr ? 'Hide QR code' : 'Show QR code'}
                  </button>
                </div>

                {showQr && (
                  <div className="mt-4 flex flex-col items-center gap-2">
                    <QRCodeSVG value={qrUrl} size={180} />
                    <p className="break-all text-center text-xs text-muted">{qrUrl}</p>
                  </div>
                )}
              </li>
            )
          })}
        </ul>
      </section>
    </main>
  )
}