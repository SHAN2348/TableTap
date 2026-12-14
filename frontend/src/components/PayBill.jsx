import { useState } from 'react'
import { load } from '@cashfreepayments/cashfree-js'
import { ApiError, startOnlinePayment } from '../api'
import { loadTableToken } from '../tableSession'

const PHONE_PATTERN = /^\+?\d{10,15}$/

export default function PayBill({ sessionId }) {
  const [phone, setPhone] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function handlePay() {
    setError('')
    const token = loadTableToken()
    if (!token || !sessionId) return

    // Remove spaces and dashes so "98765 43210" works.
    const cleanedPhone = phone.replace(/[\s-]/g, '')
    if (!PHONE_PATTERN.test(cleanedPhone)) {
      setError('Enter a valid mobile number with 10 digits.')
      return
    }

    setBusy(true)
    try {
      // The server calculates the amount and creates the Cashfree payment.
      const payment = await startOnlinePayment(token, sessionId, cleanedPhone)
      const cashfree = await load({ mode: 'sandbox' })
      // This redirects the page to Cashfree's secure payment screen.
      await cashfree.checkout({
        paymentSessionId: payment.payment_session_id,
        redirectTarget: '_self',
      })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not start payment. Please try again.')
      setBusy(false)
    }
  }

  return (
    <section className="mt-8 rounded-2xl bg-ink/5 p-4 ring-1 ring-ink/10">
      <h2 className="font-semibold">Ready to pay?</h2>
      <p className="mt-1 text-sm text-muted">
        The total is calculated by the restaurant. You will go to a secure Cashfree page to pay.
      </p>

      <input
        type="tel"
        inputMode="tel"
        value={phone}
        onChange={(e) => setPhone(e.target.value)}
        placeholder="Mobile number"
        autoComplete="tel"
        className="mt-3 w-full rounded-xl border-2 border-ink/20 bg-paper px-4 py-3"
      />

      <button
        type="button"
        onClick={handlePay}
        disabled={busy || !sessionId}
        className="mt-3 w-full rounded-xl bg-chili py-3 font-semibold text-paper disabled:opacity-40"
      >
        {busy ? 'Opening payment…' : 'Pay bill online'}
      </button>
      {error && <p role="alert" className="mt-3 text-sm text-chili">{error}</p>}
    </section>
  )
}