import { useEffect, useState } from 'react'
import { accountsApi } from '../lib/api'
import { formatNTD } from '../lib/formatters'
import type { Account } from '../types'

const TYPE_ORDER = ['ASSET', 'LIABILITY', 'EQUITY', 'REVENUE', 'EXPENSE']
const TYPE_LABELS: Record<string, string> = {
  ASSET: 'Assets', LIABILITY: 'Liabilities', EQUITY: 'Equity',
  REVENUE: 'Revenue', EXPENSE: 'Expenses',
}
const TYPE_COLORS: Record<string, string> = {
  ASSET: 'bg-sky-50 border-sky-200 text-sky-700',
  LIABILITY: 'bg-red-50 border-red-200 text-red-700',
  EQUITY: 'bg-purple-50 border-purple-200 text-purple-700',
  REVENUE: 'bg-emerald-50 border-emerald-200 text-emerald-700',
  EXPENSE: 'bg-amber-50 border-amber-200 text-amber-700',
}

export function Accounts() {
  const [accounts, setAccounts] = useState<Account[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    accountsApi.list().then(r => setAccounts(r.data)).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-slate-400">Loading...</div>

  // Group by account type
  const grouped = TYPE_ORDER.reduce((acc, typeCode) => {
    acc[typeCode] = accounts.filter(a => a.account_type.code === typeCode && !a.parent_id)
    return acc
  }, {} as Record<string, Account[]>)

  return (
    <div className="max-w-4xl space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Accounts</h2>
        <p className="text-slate-500 text-sm mt-1">
          Your chart of accounts — the backbone of double-entry bookkeeping
        </p>
      </div>

      {TYPE_ORDER.map(typeCode => {
        const group = grouped[typeCode]?.filter(a => a.is_active) ?? []
        if (group.length === 0) return null

        const total = group.reduce((s, a) => s + (a.balance_ntd ?? 0), 0)

        return (
          <section key={typeCode}>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wide">
                {TYPE_LABELS[typeCode]}
              </h3>
              <span className="text-sm font-semibold text-slate-700">{formatNTD(total)}</span>
            </div>
            <div className="bg-white rounded-xl border border-slate-100 divide-y divide-slate-50">
              {group.map(account => (
                <div key={account.id} className="flex items-center justify-between px-5 py-4">
                  <div className="flex items-center gap-3">
                    <span className={`text-xs font-mono px-2 py-0.5 rounded border font-semibold ${TYPE_COLORS[typeCode]}`}>
                      {account.code}
                    </span>
                    <div>
                      <p className="text-sm font-medium text-slate-800">{account.name}</p>
                      {account.description && (
                        <p className="text-xs text-slate-400 mt-0.5">{account.description}</p>
                      )}
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold text-slate-800">
                      {formatNTD(account.balance_ntd ?? 0)}
                    </p>
                    {account.currency === 'USD' && (
                      <p className="text-xs text-slate-400">USD account</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </section>
        )
      })}
    </div>
  )
}
