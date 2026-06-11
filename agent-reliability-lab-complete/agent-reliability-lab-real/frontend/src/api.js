const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${text}`);
  }
  return res.json();
}

export const apiBase = API_BASE;
export const api = {
  health: () => request('/api/health'),
  providers: () => request('/api/providers'),
  benchmarks: () => request('/api/benchmarks'),
  runs: () => request('/api/runs'),
  run: (id) => request(`/api/runs/${id}`),
  createRun: (payload) => request('/api/runs', { method: 'POST', body: JSON.stringify(payload) }),
  compareGuardrails: (payload) => request('/api/guardrail-comparison', { method: 'POST', body: JSON.stringify(payload) }),
  clearRuns: () => request('/api/runs', { method: 'DELETE' }),
};
