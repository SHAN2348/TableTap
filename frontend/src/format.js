const rupees = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2 })

// Prices are stored in paise. Convert to rupees only for display.
export function formatRupees(paise) {
  return `₹${rupees.format(paise / 100)}`
}