const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${BASE}${path}`, { headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) }, ...init });
  if (!r.ok) throw new Error(`${r.status}: ${await r.text()}`);
  return r.json();
}

export const api = {
  health: () => request<{ status: string }>('/health'),
  importCV: (file: File) => { const fd = new FormData(); fd.append('file', file); return fetch(`${BASE}/profile/import`, { method: 'POST', body: fd }).then(r => r.json()); },
  syncJobs: () => request<{ added: number; skipped_duplicates: number }>('/jobs/sync', { method: 'POST' }),
  listJobs: () => request<any[]>('/jobs'),
  runMatches: () => request<{ evaluated: number; above_threshold: number }>('/matches/run', { method: 'POST' }),
  listMatches: (min = 0.0) => request<any[]>(`/matches?min_score=${min}`),
  listContacts: () => request<any[]>('/contacts'),
  addContact: (c: any) => request<any>('/contacts', { method: 'POST', body: JSON.stringify(c) }),
  deleteContact: (id: string) => request<any>(`/contacts/${id}`, { method: 'DELETE' }),
  generateDraft: (match_id: string, contact_id: string) => request<any>('/outreach/generate', { method: 'POST', body: JSON.stringify({ match_id, contact_id }) }),
  queue: () => request<any[]>('/outreach/queue'),
  approve: (id: string, body: string, subject?: string) => request<any>(`/outreach/${id}/approve`, { method: 'POST', body: JSON.stringify({ body, subject }) }),
  send: (id: string) => request<any>(`/outreach/${id}/send`, { method: 'POST' }),
  gmailAuth: () => request<{ auth_url: string }>('/outreach/gmail/auth'),
  analytics: () => request<any>('/analytics/summary'),
};