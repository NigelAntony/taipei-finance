export function Settings() {
  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Settings</h2>
        <p className="text-slate-500 text-sm mt-1">Exchange rates, account management</p>
      </div>
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-6 text-sm text-slate-600">
        Settings will be expanded in later phases. For now, use the seed script
        to modify accounts and the Alembic CLI to manage the database schema.
      </div>
    </div>
  )
}
