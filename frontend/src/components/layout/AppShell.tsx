import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'

/** AppShell wraps every page — sidebar on the left, page content on the right. */
export function AppShell() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8 bg-slate-50">
        <Outlet />
      </main>
    </div>
  )
}
