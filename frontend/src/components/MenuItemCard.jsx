import { formatRupees } from '../format'

export default function MenuItemCard({ item, showLocal, quantity, onAdd, onRemove }) {
  const name = showLocal && item.name_local ? item.name_local : item.name_en

  return (
    <article className="flex gap-4 border-b border-ink/10 py-4">
      <div className="flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span
            aria-label={item.is_veg ? 'Veg' : 'Non-veg'}
            className={`inline-block h-3 w-3 rounded-sm border-2 ${
              item.is_veg ? 'border-herb bg-herb' : 'border-chili bg-chili'
            }`}
          />
          <h3 className="font-display text-lg font-semibold">{name}</h3>
          {item.is_bestseller && (
            <span className="rounded-full bg-saffron px-2 py-0.5 text-xs font-semibold text-ink">
              Bestseller
            </span>
          )}
        </div>
        {item.description && <p className="mt-1 text-sm text-muted">{item.description}</p>}
        <p className="mt-2 font-semibold text-chili">{formatRupees(item.price_paise)}</p>

        <div className="mt-3">
          {quantity === 0 ? (
            <button
              type="button"
              onClick={onAdd}
              className="rounded-full bg-chili px-4 py-1.5 text-sm font-semibold text-paper"
            >
              Add
            </button>
          ) : (
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={onRemove}
                aria-label={`Remove one ${item.name_en}`}
                className="h-8 w-8 rounded-full bg-ink/10 font-semibold"
              >
                −
              </button>
              <span className="w-6 text-center font-semibold">{quantity}</span>
              <button
                type="button"
                onClick={onAdd}
                aria-label={`Add one ${item.name_en}`}
                className="h-8 w-8 rounded-full bg-chili font-semibold text-paper"
              >
                +
              </button>
            </div>
          )}
        </div>
      </div>
      {item.image_url && (
        <img
          src={item.image_url}
          alt=""
          loading="lazy"
          className="h-20 w-20 flex-none rounded-xl object-cover"
        />
      )}
    </article>
  )
}