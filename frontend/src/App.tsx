import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AppShell } from './components/layout/AppShell'
import { Dashboard } from './pages/Dashboard'
import { Transactions } from './pages/Transactions'
import { NewTransaction } from './pages/NewTransaction'
import { Accounts } from './pages/Accounts'
import { Property } from './pages/Property'
import { Analytics } from './pages/Analytics'
import { Budgets } from './pages/Budgets'
import { Settings } from './pages/Settings'
import { Import } from './pages/Import'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/"                  element={<Dashboard />} />
          <Route path="/transactions"      element={<Transactions />} />
          <Route path="/transactions/new"  element={<NewTransaction />} />
          <Route path="/accounts"          element={<Accounts />} />
          <Route path="/property"          element={<Property />} />
          <Route path="/analytics"         element={<Analytics />} />
          <Route path="/budgets"           element={<Budgets />} />
          <Route path="/settings"          element={<Settings />} />
          <Route path="/import"            element={<Import />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
