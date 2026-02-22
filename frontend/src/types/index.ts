/** Shared TypeScript types — mirrors the Pydantic schemas in the backend. */

export interface AccountType {
  id: number
  code: string
  name: string
  normal_balance: 'DEBIT' | 'CREDIT'
}

export interface Account {
  id: number
  code: string
  name: string
  currency: 'NTD' | 'USD'
  is_active: boolean
  description: string | null
  parent_id: number | null
  account_type_id: number
  account_type: AccountType
  balance_native: number | null
  balance_ntd: number | null
}

export interface JournalLine {
  id: number
  journal_entry_id: number
  account_id: number
  debit_amount: number
  credit_amount: number
  debit_amount_ntd: number
  credit_amount_ntd: number
  exchange_rate_id: number | null
  category_id: number | null
  memo: string | null
  line_order: number
}

export interface JournalEntry {
  id: number
  entry_date: string
  billing_date: string | null
  description: string
  reference_no: string | null
  is_reconciled: boolean
  is_voided: boolean
  tags: string | null
  source: string
  created_at: string
  lines: JournalLine[]
}

export interface Category {
  id: number
  name: string
  parent_id: number | null
  level: number
  color_hex: string | null
  icon: string | null
}

export interface AccountSummary {
  account_id: number
  code: string
  name: string
  currency: string
  account_type: string
  balance_ntd: number
}

export interface NetWorthPoint {
  year: number
  month: number
  assets_ntd: number
  liabilities_ntd: number
  net_worth_ntd: number
}

export interface CashflowPoint {
  year: number
  month: number
  income_ntd: number
  expenses_ntd: number
  net_ntd: number
}

export interface CategorySpending {
  category_id: number
  name: string
  color_hex: string | null
  total_ntd: number
}
