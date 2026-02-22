/**
 * NewTransaction.tsx — Double-entry transaction entry form.
 *
 * This is the most important UI in the app. It teaches double-entry accounting
 * by showing a real-time balance indicator that turns green when debits == credits.
 *
 * Layout:
 *  Date | Description
 *  ─────────────────────────────────────────────────────────────
 *  Account        | Category | Debit (NTD) | Credit (NTD) | Memo
 *  ...more lines...
 *  [+ Add Line]
 *  ─────────────────────────────────────────────────────────────
 *  Totals: Debits X | Credits X | Difference: 0 ✓ BALANCED
 *                                              [Cancel] [Save]
 */
import { useEffect, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Plus, Trash2, CheckCircle2, AlertCircle } from 'lucide-react'
import { accountsApi, transactionsApi } from '../lib/api'
import { formatNTD } from '../lib/formatters'
import type { Account } from '../types'

interface LineForm {
  account_id: string
  debit_amount_ntd: string
  credit_amount_ntd: string
  memo: string
}

const emptyLine = (): LineForm => ({
  account_id: '',
  debit_amount_ntd: '',
  credit_amount_ntd: '',
  memo: '',
})

export function NewTransaction() {
  const navigate = useNavigate()
  const [accounts, setAccounts] = useState<Account[]>([])
  const [date, setDate] = useState(new Date().toISOString().split('T')[0])
  const [description, setDescription] = useState('')
  const [lines, setLines] = useState<LineForm[]>([emptyLine(), emptyLine()])
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    accountsApi.list().then(r => setAccounts(r.data))
  }, [])

  const totalDebit = lines.reduce((s, l) => s + (parseFloat(l.debit_amount_ntd) || 0), 0)
  const totalCredit = lines.reduce((s, l) => s + (parseFloat(l.credit_amount_ntd) || 0), 0)
  const difference = Math.abs(totalDebit - totalCredit)
  const isBalanced = difference < 0.01 && totalDebit > 0

  const updateLine = (i: number, field: keyof LineForm, value: string) => {
    setLines(prev => prev.map((l, idx) => idx === i ? { ...l, [field]: value } : l))
  }

  const removeLine = (i: number) => {
    if (lines.length <= 2) return  // minimum 2 lines
    setLines(prev => prev.filter((_, idx) => idx !== i))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!isBalanced) { setError('The entry does not balance. Adjust your amounts.'); return }
    setError(null)
    setSaving(true)
    try {
      await transactionsApi.create({
        entry_date: date,
        description,
        lines: lines
          .filter(l => l.account_id)
          .map((l, i) => ({
            account_id: parseInt(l.account_id),
            debit_amount: parseFloat(l.debit_amount_ntd) || 0,
            credit_amount: parseFloat(l.credit_amount_ntd) || 0,
            debit_amount_ntd: parseFloat(l.debit_amount_ntd) || 0,
            credit_amount_ntd: parseFloat(l.credit_amount_ntd) || 0,
            memo: l.memo || null,
            line_order: i,
          })),
      })
      navigate('/transactions')
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Failed to save transaction')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">New Transaction</h2>
        <p className="text-slate-500 text-sm mt-1">
          Every entry must have equal debits and credits — the golden rule of double-entry accounting
        </p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-slate-100 shadow-sm p-6 space-y-6">
        {/* Header fields */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-xs font-semibold text-slate-500 uppercase tracking-wide block mb-1">Date</label>
            <input
              type="date"
              value={date}
              onChange={e => setDate(e.target.value)}
              required
              className="w-full border border-slate-200 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500 uppercase tracking-wide block mb-1">Description</label>
            <input
              type="text"
              value={description}
              onChange={e => setDescription(e.target.value)}
              required
              placeholder="e.g. January 2026 Rent"
              className="w-full border border-slate-200 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
        </div>

        {/* Journal lines table */}
        <div>
          <div className="grid grid-cols-[2fr_1fr_1fr_1fr_auto] gap-2 text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2 px-1">
            <span>Account</span>
            <span>Debit (NTD)</span>
            <span>Credit (NTD)</span>
            <span>Memo</span>
            <span />
          </div>

          <div className="space-y-2">
            {lines.map((line, i) => (
              <div key={i} className="grid grid-cols-[2fr_1fr_1fr_1fr_auto] gap-2 items-center">
                <select
                  value={line.account_id}
                  onChange={e => updateLine(i, 'account_id', e.target.value)}
                  className="border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
                >
                  <option value="">— Select account —</option>
                  {accounts
                    .filter(a => a.is_active && !['1000','2000','3000','4000','5000'].includes(a.code))
                    .map(a => (
                      <option key={a.id} value={a.id}>
                        {a.code} {a.name}
                      </option>
                    ))}
                </select>
                <input
                  type="number"
                  min="0"
                  step="1"
                  placeholder="0"
                  value={line.debit_amount_ntd}
                  onChange={e => updateLine(i, 'debit_amount_ntd', e.target.value)}
                  className="border border-slate-200 rounded-lg px-3 py-2 text-sm text-right focus:outline-none focus:ring-2 focus:ring-sky-500"
                />
                <input
                  type="number"
                  min="0"
                  step="1"
                  placeholder="0"
                  value={line.credit_amount_ntd}
                  onChange={e => updateLine(i, 'credit_amount_ntd', e.target.value)}
                  className="border border-slate-200 rounded-lg px-3 py-2 text-sm text-right focus:outline-none focus:ring-2 focus:ring-sky-500"
                />
                <input
                  type="text"
                  placeholder="optional note"
                  value={line.memo}
                  onChange={e => updateLine(i, 'memo', e.target.value)}
                  className="border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
                />
                <button
                  type="button"
                  onClick={() => removeLine(i)}
                  disabled={lines.length <= 2}
                  className="p-2 text-slate-300 hover:text-red-400 disabled:opacity-20 transition-colors"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
          </div>

          <button
            type="button"
            onClick={() => setLines(prev => [...prev, emptyLine()])}
            className="mt-3 flex items-center gap-2 text-sm text-sky-600 hover:text-sky-700 font-medium"
          >
            <Plus size={15} /> Add line
          </button>
        </div>

        {/* Balance indicator — the teaching moment */}
        <div className={`flex items-center justify-between rounded-xl p-4 border ${
          isBalanced
            ? 'bg-emerald-50 border-emerald-200'
            : totalDebit > 0 || totalCredit > 0
              ? 'bg-red-50 border-red-200'
              : 'bg-slate-50 border-slate-200'
        }`}>
          <div className="flex items-center gap-6 text-sm">
            <span className="text-slate-600">
              Total Debits: <strong className="text-slate-800">{formatNTD(totalDebit)}</strong>
            </span>
            <span className="text-slate-600">
              Total Credits: <strong className="text-slate-800">{formatNTD(totalCredit)}</strong>
            </span>
            {(totalDebit > 0 || totalCredit > 0) && !isBalanced && (
              <span className="text-red-600 font-medium">
                Difference: {formatNTD(difference)}
              </span>
            )}
          </div>
          {isBalanced ? (
            <span className="flex items-center gap-1.5 text-emerald-700 font-semibold text-sm">
              <CheckCircle2 size={18} /> BALANCED
            </span>
          ) : (totalDebit > 0 || totalCredit > 0) ? (
            <span className="flex items-center gap-1.5 text-red-600 font-semibold text-sm">
              <AlertCircle size={18} /> OUT OF BALANCE
            </span>
          ) : null}
        </div>

        {error && (
          <p className="text-red-600 text-sm bg-red-50 rounded-lg px-4 py-3">{error}</p>
        )}

        {/* Actions */}
        <div className="flex items-center justify-end gap-3 pt-2">
          <Link
            to="/transactions"
            className="px-4 py-2 text-sm text-slate-600 hover:text-slate-800 font-medium"
          >
            Cancel
          </Link>
          <button
            type="submit"
            disabled={!isBalanced || saving}
            className="px-5 py-2 bg-sky-600 text-white rounded-lg text-sm font-medium hover:bg-sky-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            {saving ? 'Saving...' : 'Save Entry'}
          </button>
        </div>
      </form>

      {/* Accounting tip */}
      <div className="bg-sky-50 border border-sky-200 rounded-xl p-5 text-sm text-sky-800">
        <strong>Double-entry tip:</strong> Every transaction touches at least two accounts.
        Money doesn't disappear — it moves from one account to another (or changes form).
        Debits increase Assets and Expenses. Credits increase Liabilities, Equity, and Revenue.
        The entry can only be saved when debits exactly equal credits.
      </div>
    </div>
  )
}
