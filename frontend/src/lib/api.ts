/**
 * api.ts — Axios HTTP client configured to talk to the FastAPI backend.
 *
 * All API calls go through this client so the base URL is set in one place.
 * In development, Vite proxies /api/* to http://localhost:8000 (see vite.config.ts).
 */
import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// ── Accounts ──────────────────────────────────────────────────────────────────
export const accountsApi = {
  list: () => api.get('/accounts/'),
  get: (id: number) => api.get(`/accounts/${id}`),
  create: (data: unknown) => api.post('/accounts/', data),
  update: (id: number, data: unknown) => api.put(`/accounts/${id}`, data),
}

// ── Transactions ──────────────────────────────────────────────────────────────
export const transactionsApi = {
  list: (params?: Record<string, unknown>) => api.get('/transactions/', { params }),
  get: (id: number) => api.get(`/transactions/${id}`),
  create: (data: unknown) => api.post('/transactions/', data),
  update: (id: number, data: unknown) => api.put(`/transactions/${id}`, data),
  void: (id: number) => api.delete(`/transactions/${id}`),
}

// ── Analytics ─────────────────────────────────────────────────────────────────
export const analyticsApi = {
  accountsSummary: () => api.get('/analytics/accounts-summary'),
  netWorth: (months?: number) => api.get('/analytics/net-worth', { params: { months } }),
  cashflow: (params?: { start_date?: string; end_date?: string }) =>
    api.get('/analytics/cashflow', { params }),
  categories: (params?: { start_date?: string; end_date?: string }) =>
    api.get('/analytics/categories', { params }),
}

export default api
