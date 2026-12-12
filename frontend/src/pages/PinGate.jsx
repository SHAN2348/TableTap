import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, unlockTable } from '../api'
import { saveTableToken } from '../tableSession'

export default function PinGate() {
  const { qrToken } = useParams()
  const navigate = useNavigate()
  const [pin, setPin] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const result = await unlockTable(qrToken, pin)
      saveTableToken(result.access_token)
      navigate('/menu')
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not connect. Check your internet and try again.')
      setPin('')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="flex min-h-dvh flex-col">
      <header
        className="relative h-56 bg-cover bg-center"
        style={{ backgroundImage: 'url(/images/welcome.webp)' }}
      >
        <div className="absolute inset-0 bg-ink/40" />
        <div className="relative p-6 text-paper">
          <p className="font-display text-3xl font-semibold">Welcome</p>
          <p className="text-sm opacity-90">Enter the 4-digit PIN on your table stand to see the menu.</p>
        </div>
      </header>

      <form onSubmit={handleSubmit} className="flex flex-1 flex-col items-center gap-6 p-6">
        <label htmlFor="pin" className="text-lg font-semibold">Table PIN</label>
        <input
          id="pin"
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={4}
          value={pin}
          onChange={(e) => setPin(e.target.value.replace(/\D/g, ''))}
          placeholder="••••"
          className="w-44 rounded-xl border-2 border-ink/20 bg-paper px-4 py-3 text-center font-display text-4xl tracking-[0.5em] focus:border-chili focus:outline-none"
        />
        {error && <p role="alert" className="text-center text-chili">{error}</p>}
        <button
          type="submit"
          disabled={busy || pin.length !== 4}
          className="w-full max-w-xs rounded-xl bg-chili py-3 font-semibold text-paper disabled:opacity-40"
        >
          {busy ? 'Checking…' : 'Open menu'}
        </button>
      </form>
    </main>
  )
}