/**
 * formatters.ts — Currency and number formatting utilities.
 *
 * Taiwan uses NTD (New Taiwan Dollar) as the base currency.
 * All cross-currency values are stored and displayed in NTD.
 */

/** Format a number as NTD currency: 1234567 → "NT$1,234,567" */
export function formatNTD(amount: number, showDecimals = false): string {
  return new Intl.NumberFormat('zh-TW', {
    style: 'currency',
    currency: 'TWD',
    minimumFractionDigits: showDecimals ? 2 : 0,
    maximumFractionDigits: showDecimals ? 2 : 0,
  }).format(amount)
}

/** Format a number as USD currency: 1234.5 → "US$1,234.50" */
export function formatUSD(amount: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
  }).format(amount)
}

/** Format a date string for display: "2026-02-22" → "22 Feb 2026" */
export function formatDate(dateStr: string): string {
  return new Date(dateStr + 'T00:00:00').toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

/** Format a date as month + year: "2026-02" → "Feb 2026" */
export function formatMonthYear(year: number, month: number): string {
  return new Date(year, month - 1).toLocaleDateString('en-GB', {
    month: 'short',
    year: 'numeric',
  })
}

/**
 * Format a balance with appropriate sign indicator.
 * Positive amounts get a "+" prefix for clarity in reports.
 */
export function formatBalanceNTD(amount: number): string {
  const formatted = formatNTD(Math.abs(amount))
  if (amount > 0) return `+${formatted}`
  if (amount < 0) return `-${formatted}`
  return formatted
}

/** Return the CSS class for coloring an amount (green=positive, red=negative) */
export function amountColorClass(amount: number): string {
  if (amount > 0) return 'amount-positive'
  if (amount < 0) return 'amount-negative'
  return 'amount-neutral'
}
