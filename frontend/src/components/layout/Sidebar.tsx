import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  ArrowLeftRight,
  Wallet,
  BarChart2,
  Home,
  Target,
  Settings,
  Upload,
} from 'lucide-react'

const navItems = [
  { to: '/',            icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/transactions',icon: ArrowLeftRight,  label: 'Transactions' },
  { to: '/accounts',    icon: Wallet,          label: 'Accounts' },
  { to: '/property',    icon: Home,            label: 'Property & Loans' },
  { to: '/analytics',   icon: BarChart2,       label: 'Analytics' },
  { to: '/budgets',     icon: Target,          label: 'Budgets' },
]

const bottomItems = [
  { to: '/import',   icon: Upload,   label: 'Import Data' },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

export function Sidebar() {
  return (
    <aside className="w-56 shrink-0 flex flex-col bg-slate-900 text-slate-200 min-h-screen">
      {/* Logo */}
      <div className="px-5 py-6 border-b border-slate-700">
        <h1 className="font-bold text-lg tracking-tight text-white">
          Taipei Finance
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">Personal tracker</p>
      </div>

      {/* Main nav */}
      <nav className="flex-1 px-3 py-4 space-y-0.5">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-sky-600 text-white'
                  : 'text-slate-300 hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            <Icon size={16} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Bottom nav */}
      <div className="px-3 py-4 border-t border-slate-700 space-y-0.5">
        {bottomItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-sky-600 text-white'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            <Icon size={16} />
            {label}
          </NavLink>
        ))}
      </div>
    </aside>
  )
}
