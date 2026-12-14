import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ApiError, getMenu, getMyTable } from '../api'
import MenuItemCard from '../components/MenuItemCard'
import { useCart } from '../useCart'
import { formatRupees } from '../format'
import { loadTableToken } from '../tableSession'

const DIET_FILTERS = [
  { value: 'all', label: 'All' },
  { value: 'veg', label: 'Veg' },
  { value: 'nonveg', label: 'Non-veg' },
]

function Message({ text }) {
  return <main className="flex min-h-dvh items-center justify-center p-6 text-center text-muted">{text}</main>
}

export default function Menu() {
  const cart = useCart()
  const [table, setTable] = useState(null)
  const [items, setItems] = useState([])
  const [error, setError] = useState(() =>
  loadTableToken() ? '' : 'Scan the QR code on your table to open the menu.'
)
  const [category, setCategory] = useState('All')
  const [diet, setDiet] = useState('all')
  const [showLocal, setShowLocal] = useState(false)

  useEffect(() => {
    const token = loadTableToken()
    if (!token) return

    // "cancelled" stops a slow response from updating the page after it has unmounted.
    let cancelled = false
    async function load() {
      try {
        const tableInfo = await getMyTable(token)
        const menu = await getMenu(tableInfo.restaurant_id)
        if (!cancelled) {
          setTable(tableInfo)
          setItems(menu)
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : 'Could not load the menu. Please try again.')
        }
      }
    }
    load()
    return () => {
      cancelled = true
    }
  }, [])

  const categories = useMemo(
    () => ['All', ...new Set(items.map((item) => item.category))],
    [items]
  )

  const visible = useMemo(
    () =>
      items.filter((item) => {
        if (category !== 'All' && item.category !== category) return false
        if (diet === 'veg' && !item.is_veg) return false
        if (diet === 'nonveg' && item.is_veg) return false
        return true
      }),
    [items, category, diet]
  )

  if (error) return <Message text={error} />
  if (!table) return <Message text="Loading the menu…" />

  return (
    <main className="mx-auto max-w-xl px-4 pb-28">
      <header className="sticky top-0 z-10 -mx-4 bg-paper/95 px-4 pb-3 pt-4 backdrop-blur">
        <div className="flex items-center justify-between">
          <p className="font-display text-2xl font-semibold">Table {table.table_number}</p>
          <div className="flex items-center gap-3">
            <Link to="/orders" className="text-sm font-semibold text-chili">My orders</Link>
            <button
              type="button"
              onClick={() => setShowLocal((on) => !on)}
              className="rounded-full border-2 border-ink/20 px-3 py-1 text-sm font-semibold"
            >
              {showLocal ? 'English' : 'Local'}
            </button>
          </div>
        </div>

        <div className="mt-3 flex gap-2 overflow-x-auto pb-1">
          {categories.map((name) => (
            <button
              key={name}
              type="button"
              onClick={() => setCategory(name)}
              className={`whitespace-nowrap rounded-full px-4 py-1.5 text-sm font-semibold ${
                category === name ? 'bg-ink text-paper' : 'bg-ink/10'
              }`}
            >
              {name}
            </button>
          ))}
        </div>

        <div className="mt-2 flex gap-2">
          {DIET_FILTERS.map((filter) => (
            <button
              key={filter.value}
              type="button"
              onClick={() => setDiet(filter.value)}
              className={`rounded-full px-3 py-1 text-sm font-semibold ${
                diet === filter.value ? 'bg-herb text-paper' : 'bg-ink/10'
              }`}
            >
              {filter.label}
            </button>
          ))}
        </div>
      </header>

      {visible.length === 0 ? (
        <p className="py-10 text-center text-muted">No dishes match these filters.</p>
      ) : (
        visible.map((item) => (
          <MenuItemCard
            key={item.id}
            item={item}
            showLocal={showLocal}
            quantity={cart.quantityOf(item.id)}
            onAdd={() => cart.add(item)}
            onRemove={() => cart.remove(item)}
          />
        ))
      )}

      {cart.count > 0 && (
        <Link
          to="/cart"
          className="fixed bottom-4 left-4 right-4 mx-auto flex max-w-xl items-center justify-between rounded-2xl bg-ink px-5 py-4 text-paper shadow-lg"
        >
          <span>
            {cart.count} item{cart.count === 1 ? '' : 's'} · {formatRupees(cart.totalPaise)}
          </span>
          <span className="font-semibold">View order →</span>
        </Link>
      )}
    </main>
  )
}