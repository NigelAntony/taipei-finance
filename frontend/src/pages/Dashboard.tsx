import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { TrendingUp, TrendingDown, ArrowRight } from 'lucide-react'
import { analyticsApi, transactionsApi } from '../lib/api'
import { formatNTD, formatDate } from '../lib/formatters'
import type { AccountSummary, NetWorthPoint, CashflowPoint, JournalEntry } from '../types'

export function Dashboard() {
  const [accounts, setAccounts] = useState<AccountSummary[]>([])
  const [netWorth, setNetWorth] = useState<NetWorthPoint[]>([])
  const [cashflow, setCashflow] = useState<CashflowPoint[]>([])
  const [recentTx, setRecentTx] = useState<JournalEntry[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      analyticsApi.accountsSummary(),
      analyticsApi.netWorth(24),
      analyticsApi.cashflow(),
      transactionsApi.list({ limit: 8 }),
    ]).then(([accts, nw, cf, tx]) => {
      setAccounts(accts.data)
      setNetWorth(nw.data)
      setCashflow(cf.data)
      setRecentTx(tx.data)
    }).finally(() => setLoading(false))
  }, [])

  const latestNetWorth = netWorth[netWorth.length - 1]
  const prevNetWorth = netWorth[netWorth.length - 2]
  const netWorthValue = latestNetWorth?.net_worth_ntd ?? 0
  const netWorthChange = latestNetWorth && prevNetWorth
    ? latestNetWorth.net_worth_ntd - prevNetWorth.net_worth_ntd
    : 0

  const thisMonth = cashflow[cashflow.length - 1]
  const totalAssets = accounts
    .filter(a => a.account_type === 'ASSET')
    .reduce((s, a) => s + a.balance_ntd, 0)
  const totalLiabilities = accounts
    .filter(a => a.account_type === 'LIABILITY')
    .reduce((s, a) => s + a.balance_ntd, 0)

  const bankAccounts = accounts.filter(a =>
    ['1100', '1200', '1300', '1400'].includes(a.code)
  )
  const creditCards = accounts.filter(a => a.account_type === 'LIABILITY')

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 text-slate-400">
        Loading...
      </div>
    )
  }

  return (
    <div className="space-y-8 max-w-6xl">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Dashboard</h2>
        <p className="text-slate-500 text-sm mt-1">Your financial picture at a glance</p>
      </div>

      {/* ── Net worth card ─────────────────────────────────────────────── */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-8">
        <p className="text-sm font-medium text-slate-500 uppercase tracking-wide">Net Worth</p>
        <p className="text-5xl font-bold text-slate-900 mt-2">{formatNTD(netWorthValue)}</p>
        <div className="flex items-center gap-6 mt-4 text-sm">
          <span className="text-slate-400">
            Assets: <span className="font-semibold text-slate-700">{formatNTD(totalAssets)}</span>
          </span>
          <span className="text-slate-400">
            Liabilities: <span className="font-semibold text-red-600">{formatNTD(totalLiabilities)}</span>
          </span>
          {netWorthChange !== 0 && (
            <span className={`flex items-center gap-1 font-medium ${netWorthChange > 0 ? 'text-emerald-600' : 'text-red-500'}`}>
              {netWorthChange > 0 ? <TrendingUp size={14} /> : <TrendingDown size={14} />}
              {netWorthChange > 0 ? '+' : ''}{formatNTD(netWorthChange)} vs last month
            </span>
          )}
        </div>
      </div>

      {/* ── Account balance cards ──────────────────────────────────────── */}
      <div>
        <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wide mb-3">Accounts</h3>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {bankAccounts.map(account => (
            <div key={account.account_id} className="bg-white rounded-xl border border-slate-100 shadow-sm p-5">
              <p className="text-xs font-medium text-slate-400 uppercase">{account.name}</p>
              <p className="text-xl font-bold text-slate-800 mt-1">{formatNTD(account.balance_ntd)}</p>
              {account.currency === 'USD' && (
                <p className="text-xs text-slate-400 mt-0.5">USD account</p>
              )}
            </div>
          ))}
        </div>
        {creditCards.length > 0 && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-4">
            {creditCards.map(account => (
              <div key={account.account_id} className="bg-red-50 rounded-xl border border-red-100 shadow-sm p-5">
                <p className="text-xs font-medium text-red-400 uppercase">{account.name}</p>
                <p className="text-xl font-bold text-red-600 mt-1">−{formatNTD(account.balance_ntd)}</p>
                <p className="text-xs text-red-400 mt-0.5">Balance owing</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* ── This month cashflow ───────────────────────────────────────── */}
      {thisMonth && (
        <div>
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wide mb-3">This Month</h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-emerald-50 rounded-xl border border-emerald-100 p-5">
              <p className="text-xs font-medium text-emerald-600 uppercase">Income</p>
              <p className="text-2xl font-bold text-emerald-700 mt-1">{formatNTD(thisMonth.income_ntd)}</p>
            </div>
            <div className="bg-red-50 rounded-xl border border-red-100 p-5">
              <p className="text-xs font-medium text-red-500 uppercase">Expenses</p>
              <p className="text-2xl font-bold text-red-600 mt-1">{formatNTD(thisMonth.expenses_ntd)}</p>
            </div>
            <div className={`rounded-xl border p-5 ${thisMonth.net_ntd >= 0 ? 'bg-emerald-50 border-emerald-100' : 'bg-amber-50 border-amber-100'}`}>
              <p className="text-xs font-medium text-slate-500 uppercase">Net Cashflow</p>
              <p className={`text-2xl font-bold mt-1 ${thisMonth.net_ntd >= 0 ? 'text-emerald-700' : 'text-amber-700'}`}>
                {thisMonth.net_ntd >= 0 ? '+' : ''}{formatNTD(thisMonth.net_ntd)}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ── Recent transactions ───────────────────────────────────────── */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wide">Recent Transactions</h3>
          <Link to="/transactions" className="text-sm text-sky-600 hover:text-sky-700 flex items-center gap-1">
            View all <ArrowRight size={14} />
          </Link>
        </div>
        {recentTx.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-100 p-8 text-center text-slate-400">
            <p>No transactions yet.</p>
            <Link to="/transactions/new" className="text-sky-600 hover:underline text-sm mt-2 block">
              Add your first transaction →
            </Link>
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-slate-100 divide-y divide-slate-50">
            {recentTx.map(tx => {
              // Find the largest amount line to show as the summary amount
              const maxLine = tx.lines.reduce((max, l) =>
                (l.debit_amount_ntd + l.credit_amount_ntd) > (max.debit_amount_ntd + max.credit_amount_ntd)
                  ? l : max, tx.lines[0])
              const amount = maxLine
                ? (maxLine.debit_amount_ntd || maxLine.credit_amount_ntd)
                : 0

              return (
                <div key={tx.id} className="flex items-center justify-between px-5 py-3.5">
                  <div>
                    <p className="text-sm font-medium text-slate-800">{tx.description}</p>
                    <p className="text-xs text-slate-400 mt-0.5">{formatDate(tx.entry_date)}</p>
                  </div>
                  <span className="text-sm font-semibold text-slate-700">{formatNTD(amount)}</span>
                </div>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}
