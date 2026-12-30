import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { ApiError, ownerCreateDish, ownerMenu, ownerUpdateDish } from '../api'
import { clearOwnerSession, loadOwnerSession } from '../ownerSession'

const EMPTY_FORM = {
  name_en: '',
  name_local: '',
  category: '',
  price: '',
  description: '',
  is_veg: true,
  is_bestseller: false,
}

// "149.50" -> 14950 paise. Anything that is not a price above zero gives null.
function toPaise(text) {
  const value = Number(text)
  if (!Number.isFinite(value) || value <= 0) return null
  return Math.round(value * 100)
}


function MenuRow({ item, busy, onSavePrice, onToggle }) {
  const [price, setPrice] = useState((item.price_paise / 100).toString())
  const paise = toPaise(price)
  const priceChanged = paise !== null && paise !== item.price_paise

  return (
    <li className="flex flex-wrap items-center gap-3 py-3">
      <div className="min-w-0 flex-1">
        <p className={`font-semibold ${item.is_available ? '' : 'text-muted line-through'}`}>
          {item.name_en}
        </p>
        <p className="text-sm text-muted">
          {[item.name_local, item.is_veg ? 'Veg' : 'Non-veg', item.is_bestseller && 'Bestseller']
            .filter(Boolean)
            .join(' · ')}
        </p>
      </div>

      <div className="flex items-center gap-2">
        <span className="text-muted">₹</span>
        <input
          type="number"
          min="1"
          step="0.01"
          value={price}
          onChange={(e) => setPrice(e.target.value)}
          aria-label={`Price for ${item.name_en}`}
          className="w-24 rounded-lg border-2 border-ink/20 bg-paper px-2 py-1"
        />
        <button
          onClick={() => onSavePrice(item, paise)}
          disabled={busy || !priceChanged}
          className="rounded-lg bg-herb px-3 py-1 text-sm font-semibold text-paper disabled:opacity-40"
        >
          Save price
        </button>
      </div>

      <button
        onClick={() => onToggle(item)}
        disabled={busy}
        className={`rounded-lg border-2 px-3 py-1 text-sm font-semibold disabled:opacity-40 ${
          item.is_available ? 'border-chili text-chili' : 'border-herb text-herb'
        }`}
      >
        {item.is_available ? 'Mark sold out' : 'Mark in stock'}
      </button>
    </li>
  )
}

function AddDishForm({ categories, busy, onSubmit }) {
  const [form, setForm] = useState(EMPTY_FORM)
  const [formError, setFormError] = useState('')

  function update(field, value) {
    setForm((current) => ({ ...current, [field]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setFormError('')

    const price = toPaise(form.price)
    if (!form.name_en.trim()) {
      setFormError('Enter the dish name in English.')
      return
    }
    if (!form.category.trim()) {
      setFormError('Enter a category, for example Starters.')
      return
    }
    if (price === null) {
      setFormError('Enter a price above 0, for example 150 or 149.50.')
      return
    }

    await onSubmit({
      name_en: form.name_en.trim(),
      name_local: form.name_local.trim() || null,
      description: form.description.trim() || null,
      price_paise: price,
      category: form.category.trim(),
      is_veg: form.is_veg,
      is_bestseller: form.is_bestseller,
    })
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mt-4 grid gap-3 rounded-2xl border-2 border-ink/10 p-4 sm:grid-cols-2"
    >
      <label className="block">
        <span className="text-sm font-semibold">Name (English)</span>
        <input
          value={form.name_en}
          onChange={(e) => update('name_en', e.target.value)}
          maxLength={150}
          className="mt-1 w-full rounded-lg border-2 border-ink/20 bg-paper px-3 py-2"
          required
        />
      </label>
      <label className="block">
        <span className="text-sm font-semibold">Name (local language, optional)</span>
        <input
          value={form.name_local}
          onChange={(e) => update('name_local', e.target.value)}
          maxLength={150}
          className="mt-1 w-full rounded-lg border-2 border-ink/20 bg-paper px-3 py-2"
        />
      </label>
      <label className="block">
        <span className="text-sm font-semibold">Category</span>
        <input
          value={form.category}
          onChange={(e) => update('category', e.target.value)}
          list="menu-categories"
          maxLength={50}
          className="mt-1 w-full rounded-lg border-2 border-ink/20 bg-paper px-3 py-2"
          required
        />
        <datalist id="menu-categories">
          {categories.map((name) => (
            <option key={name} value={name} />
          ))}
        </datalist>
      </label>
      <label className="block">
        <span className="text-sm font-semibold">Price (₹)</span>
        <input
          type="number"
          min="1"
          step="0.01"
          value={form.price}
          onChange={(e) => update('price', e.target.value)}
          className="mt-1 w-full rounded-lg border-2 border-ink/20 bg-paper px-3 py-2"
          required
        />
      </label>
      <label className="block sm:col-span-2">
        <span className="text-sm font-semibold">Description (optional)</span>
        <input
          value={form.description}
          onChange={(e) => update('description', e.target.value)}
          className="mt-1 w-full rounded-lg border-2 border-ink/20 bg-paper px-3 py-2"
        />
      </label>
      <div className="flex gap-6 sm:col-span-2">
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={form.is_veg}
            onChange={(e) => update('is_veg', e.target.checked)}
          />
          Veg
        </label>
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={form.is_bestseller}
            onChange={(e) => update('is_bestseller', e.target.checked)}
          />
          Bestseller
        </label>
      </div>
      {formError && (
        <p role="alert" className="text-sm text-chili sm:col-span-2">
          {formError}
        </p>
      )}
      <button
        type="submit"
        disabled={busy}
        className="rounded-xl bg-chili py-2 font-semibold text-paper disabled:opacity-40 sm:col-span-2"
      >
        Add dish
      </button>
    </form>
  )
}

export default function OwnerMenu() {
  const navigate = useNavigate()
  const [session] = useState(() => loadOwnerSession())
  const token = session?.token
  const [items, setItems] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [showAdd, setShowAdd] = useState(false)
  const [reloadKey, setReloadKey] = useState(0)

  const signOut = useCallback(() => {
    clearOwnerSession()
    navigate('/owner/login')
  }, [navigate])

  const handleError = useCallback(
    (err) => {
      if (err instanceof ApiError && err.status === 401) {
        signOut()
        return
      }
      setError(err instanceof ApiError ? err.message : 'Something went wrong. Please try again.')
    },
    [signOut],
  )

  // Load the menu on mount and after every change. The first load waits a tick,
  // so no setState runs synchronously inside the effect body.
  useEffect(() => {
    if (!token) return undefined
    let cancelled = false

    async function load() {
      try {
        const list = await ownerMenu(token)
        if (cancelled) return
        setItems(list)
        setError('')
      } catch (err) {
        if (!cancelled) handleError(err)
      }
    }

    const first = setTimeout(load, 0)
    return () => {
      cancelled = true
      clearTimeout(first)
    }
  }, [token, reloadKey, handleError])

  // Group dishes by category, keeping the server's order inside each group.
  const groups = useMemo(() => {
    const byCategory = new Map()
    for (const item of items) {
      if (!byCategory.has(item.category)) byCategory.set(item.category, [])
      byCategory.get(item.category).push(item)
    }
    return [...byCategory.entries()]
  }, [items])

  const categories = groups.map(([name]) => name)

  if (!token) return <Navigate to="/owner/login" replace />

  // Runs one change, then reloads the menu. Returns true when the change saved.
  async function run(action) {
    setBusy(true)
    setError('')
    try {
      await action()
      setReloadKey((k) => k + 1)
      return true
    } catch (err) {
      handleError(err)
      return false
    } finally {
      setBusy(false)
    }
  }

  function savePrice(item, paise) {
    run(() => ownerUpdateDish(token, item.id, { price_paise: paise }))
  }

  function toggleAvailable(item) {
    run(() => ownerUpdateDish(token, item.id, { is_available: !item.is_available }))
  }

  async function addDish(dish) {
    const saved = await run(() => ownerCreateDish(token, dish))
    if (saved) setShowAdd(false)
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-6">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link to="/owner" className="text-sm font-semibold text-muted underline">
            ← Back to dashboard
          </Link>
          <h1 className="font-display text-3xl font-semibold">Menu manager</h1>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setShowAdd((open) => !open)}
            className="rounded-xl bg-chili px-4 py-2 font-semibold text-paper"
          >
            {showAdd ? 'Close' : 'Add dish'}
          </button>
          <button
            onClick={signOut}
            className="rounded-xl border-2 border-ink/20 px-4 py-2 font-semibold"
          >
            Sign out
          </button>
        </div>
      </header>

      {error && (
        <p role="alert" className="mt-4 text-sm text-chili">
          {error}
        </p>
      )}

      {showAdd && <AddDishForm categories={categories} busy={busy} onSubmit={addDish} />}

      {groups.length === 0 && <p className="mt-6 text-muted">No dishes yet. Add the first one.</p>}

      {groups.map(([category, dishes]) => (
        <section key={category} className="mt-6">
          <h2 className="font-display text-xl font-semibold">{category}</h2>
          <ul className="mt-2 divide-y divide-ink/10">
            {dishes.map((item) => (
              <MenuRow
                key={`${item.id}-${item.price_paise}`}
                item={item}
                busy={busy}
                onSavePrice={savePrice}
                onToggle={toggleAvailable}
              />
            ))}
          </ul>
        </section>
      ))}
    </main>
  )
}