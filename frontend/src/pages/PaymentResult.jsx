import { Link } from 'react-router-dom'

export default function PaymentResult() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-xl flex-col items-center justify-center px-6 text-center">
      <h1 className="font-display text-2xl font-semibold">Thank you</h1>
      <p className="mt-3 text-muted">
        We are confirming your payment. This can take a few seconds.
      </p>
      <Link to="/orders" className="mt-6 rounded-xl border-2 border-ink/20 px-5 py-2 font-semibold">
        Back to my orders
      </Link>
    </main>
  )
}