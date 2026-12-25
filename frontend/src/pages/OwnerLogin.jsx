import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ApiError, ownerLogin } from '../api'
import { saveOwnerSession } from '../ownerSession'

export default function OwnerLogin() {
  const navigate = useNavigate()
  const [ownerEmail, setOwnerEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const result = await ownerLogin(ownerEmail, password)
      saveOwnerSession(result.access_token, result.restaurant_id)
      navigate('/owner')
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not log in. Please try again.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="mx-auto flex min-h-dvh max-w-sm flex-col justify-center px-6">
      <h1 className="font-display text-3xl font-semibold">Owner login</h1>
      <p className="mt-2 text-muted">For the owner and cashier only.</p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <label className="block">
          <span className="text-sm font-semibold">Owner email</span>
          <input
            type="email"
            value={ownerEmail}
            onChange={(e) => setOwnerEmail(e.target.value)}
            className="mt-1 w-full rounded-xl border-2 border-ink/20 bg-paper px-4 py-3"
            autoComplete="username"
            required
          />
        </label>
        <label className="block">
          <span className="text-sm font-semibold">Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-xl border-2 border-ink/20 bg-paper px-4 py-3"
            autoComplete="current-password"
            required
          />
        </label>
        <button
          type="submit"
          disabled={busy || !password}
          className="w-full rounded-xl bg-chili py-3 font-semibold text-paper disabled:opacity-40"
        >
          {busy ? 'Logging in…' : 'Log in'}
        </button>
        {error && <p role="alert" className="text-sm text-chili">{error}</p>}
      </form>
    </main>
  )
}