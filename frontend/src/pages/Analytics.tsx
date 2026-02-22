import { useEffect, useState } from 'react'
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Legend,
} from 'recharts'
import { analyticsApi } from '../lib/api'
import { formatNTD, formatMonthYear } from '../lib/formatters'
import type { NetWorthPoint, CashflowPoint } from '../types'

export function Analytics() {
  const [netWorth, setNetWorth] = useState<NetWorthPoint[]>([])
  const [cashflow, setCashflow] = useState<CashflowPoint[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      analyticsApi.netWorth(24),
      analyticsApi.cashflow(),
    ]).then(([nw, cf]) => {
      setNetWorth(nw.data)
      setCashflow(cf.data)
    }).finally(() => setLoading(false))
  }, [])

  const nwData = netWorth.map(p => ({
    label: formatMonthYear(p.year, p.month),
    'Net Worth': Math.round(p.net_worth_ntd),
    Assets: Math.round(p.assets_ntd),
  }))

  const cfData = cashflow.slice(-12).map(p => ({
    label: formatMonthYear(p.year, p.month),
    Income: Math.round(p.income_ntd),
    Expenses: Math.round(p.expenses_ntd),
  }))

  const formatAxis = (v: number | undefined) => {
    if (v === undefined) return ''
    if (v >= 1_000_000) return `${(v / 1_000_000).toFixed(1)}M`
    if (v >= 1_000) return `${(v / 1_000).toFixed(0)}K`
    return String(v)
  }

  if (loading) return <div className="text-slate-400">Loading...</div>

  return (
    <div className="max-w-5xl space-y-10">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Analytics</h2>
        <p className="text-slate-500 text-sm mt-1">Charts and trends from your financial history</p>
      </div>

      {/* Net Worth Over Time */}
      <section className="bg-white rounded-2xl border border-slate-100 shadow-sm p-6">
        <h3 className="text-base font-semibold text-slate-800 mb-6">Net Worth Over Time</h3>
        {nwData.length === 0 ? (
          <p className="text-slate-400 text-sm text-center py-16">
            No data yet — add transactions to see your net worth history.
          </p>
        ) : (
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={nwData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="label" tick={{ fontSize: 12 }} />
              <YAxis tickFormatter={formatAxis} tick={{ fontSize: 12 }} />
              <Tooltip formatter={(v: number | undefined) => v !== undefined ? formatNTD(v) : ''} />
              <Legend />
              <Line type="monotone" dataKey="Net Worth" stroke="#0ea5e9" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="Assets" stroke="#10b981" strokeWidth={2} dot={false} strokeDasharray="5 5" />
            </LineChart>
          </ResponsiveContainer>
        )}
      </section>

      {/* Monthly Cashflow */}
      <section className="bg-white rounded-2xl border border-slate-100 shadow-sm p-6">
        <h3 className="text-base font-semibold text-slate-800 mb-6">Monthly Cashflow (last 12 months)</h3>
        {cfData.length === 0 ? (
          <p className="text-slate-400 text-sm text-center py-16">
            No cashflow data yet.
          </p>
        ) : (
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={cfData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="label" tick={{ fontSize: 12 }} />
              <YAxis tickFormatter={formatAxis} tick={{ fontSize: 12 }} />
              <Tooltip formatter={(v: number | undefined) => v !== undefined ? formatNTD(v) : ''} />
              <Legend />
              <Bar dataKey="Income" fill="#10b981" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Expenses" fill="#ef4444" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        )}
      </section>
    </div>
  )
}
