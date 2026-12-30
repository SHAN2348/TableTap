import { useEffect, useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { QRCodeSVG } from 'qrcode.react'
import { ApiError, ownerFloor } from '../api'
import { clearOwnerSession, loadOwnerSession } from '../ownerSession'

export default function OwnerQrSheet() {
  const navigate = useNavigate()
  const [session] = useState(() => loadOwnerSession())
  const token = session?.token
  const [tables, setTables] = useState([])
  const [error, setError] = useState('')

  const origin = window.location.origin
  const isLocal = ['localhost', '127.0.0.1'].includes(window.location.hostname)

  // Load the tables once. The first load waits a tick, so no setState runs
  // synchronously inside the effect body.
  useEffect(() => {
    if (!token) return undefined
    let cancelled = false

    async function load() {
      try {
        const floor = await ownerFloor(token)
        if (!cancelled) setTables(floor)
      } catch (err) {
        if (cancelled) return
        if (err instanceof ApiError && err.status === 401) {
          clearOwnerSession()
          navigate('/owner/login')
          return
        }
        setError(err instanceof ApiError ? err.message : 'Could not load tables. Please try again.')
      }
    }

    const first = setTimeout(load, 0)
    return () => {
      cancelled = true
      clearTimeout(first)
    }
  }, [token, navigate])

  if (!token) return <Navigate to="/owner/login" replace />

  return (
    <main className="mx-auto max-w-5xl px-4 py-6 print:max-w-none print:px-0 print:py-0">
      <header className="flex flex-wrap items-center justify-between gap-3 print:hidden">
        <div>
          <Link to="/owner" className="text-sm font-semibold text-muted underline">
            ← Back to dashboard
          </Link>
          <h1 className="font-display text-3xl font-semibold">Table QR codes</h1>
        </div>
        <button
          onClick={() => window.print()}
          disabled={tables.length === 0}
          className="rounded-xl bg-chili px-4 py-2 font-semibold text-paper disabled:opacity-40"
        >
          Print
        </button>
      </header>

      {isLocal && (
        <p className="mt-4 rounded-xl bg-saffron/25 p-3 text-sm print:hidden">
          These codes point to {origin}. A phone can scan them only after the app is deployed, so print
          after deployment.
        </p>
      )}

      {error && (
        <p role="alert" className="mt-4 text-sm text-chili print:hidden">
          {error}
        </p>
      )}

      <ul className="mt-6 grid grid-cols-2 gap-4 print:mt-0 print:gap-6 lg:grid-cols-3">
        {tables.map((table) => {
          const url = `${origin}/t/${table.qr_token}`
          return (
            <li
              key={table.table_id}
              className="flex break-inside-avoid flex-col items-center rounded-2xl border-2 border-ink/10 p-4 text-center print:border-ink"
            >
              <p className="font-display text-3xl font-semibold">Table {table.table_number}</p>
              <div className="mt-3 bg-white p-2">
                <QRCodeSVG value={url} size={180} level="M" />
              </div>
              <p className="mt-3 text-sm font-semibold">Scan to order</p>
              <p className="mt-1 break-all text-xs text-muted">{url}</p>
            </li>
          )
        })}
      </ul>
    </main>
  )
}