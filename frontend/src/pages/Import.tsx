export function Import() {
  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Import Data</h2>
        <p className="text-slate-500 text-sm mt-1">Import your Excel spreadsheet history — Phase 3</p>
      </div>
      <div className="bg-purple-50 border border-purple-200 rounded-xl p-6 text-sm text-purple-800">
        <strong>Coming in Phase 3:</strong> Upload your <code>Taipei Finances v2.xlsx</code> file here.
        The importer will preview all transactions, let you review and confirm, then load
        everything into the database as balanced double-entry journal entries.
      </div>
    </div>
  )
}
