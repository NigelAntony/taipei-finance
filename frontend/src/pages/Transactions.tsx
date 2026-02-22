import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { transactionsApi } from '../lib/api'
import { formatNTD, formatDate } from '../lib/formatters'
import type { JournalEntry } from '../types'

export function Transactions() {
  const [entries, setEntries] = useState<JournalEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')

  const load = (s?: string) => {
    setLoading(true)
    transactionsApi.list({ limit: 100, search: s || undefined })
      .then(r => setEntries(r.data))
      .finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [])

  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Transactions</h2>
          <p className="text-slate-500 text-sm mt-1">All journal entries, newest first</p>
        </div>
        <Link
          to="/transactions/new"
          className="flex items-center gap-2 bg-sky-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-sky-700 transition-colors"
        >
          <Plus size={16} /> New Transaction
        </Link>
      </div>

      {/* Search */}
      <input
        type="text"
        placeholder="Search by description..."
        value={search}
        onChange={e => { setSearch(e.target.value); load(e.target.value) }}
        className="w-full border border-slate-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
      />

      {loading ? (
        <div className="text-slate-400 py-8 text-center">Loading...</div>
      ) : entries.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-100 p-12 text-center">
          <p className="text-slate-400">No transactions found.</p>
          <Link to="/transactions/new" className="text-sky-600 hover:underline text-sm mt-2 block">
            Add your first transaction →
          </Link>
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-slate-100 divide-y divide-slate-50">
          {entries.map(tx => {
            const totalDebit = tx.lines.reduce((s, l) => s + l.debit_amount_ntd, 0)
            return (
              <div key={tx.id} className="px-5 py-4">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm font-medium text-slate-800">{tx.description}</p>
                    <p className="text-xs text-slate-400 mt-0.5">{formatDate(tx.entry_date)}</p>
                  </div>
                  <span className="text-sm font-semibold text-slate-700">{formatNTD(totalDebit)}</span>
                </div>
                {/* Journal lines summary */}
                <div className="mt-2 space-y-0.5">
                  {tx.lines.map(line => (
                    <div key={line.id} className="flex justify-between text-xs text-slate-500">
                      <span className="ml-4">
                        {line.debit_amount_ntd > 0 ? '↳ DR' : '↳ CR'} Account #{line.account_id}
                        {line.memo && ` — ${line.memo}`}
                      </span>
                      <span className="font-mono">
                        {line.debit_amount_ntd > 0
                          ? formatNTD(line.debit_amount_ntd)
                          : formatNTD(line.credit_amount_ntd)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
