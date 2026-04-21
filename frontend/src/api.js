// frontend/src/api.js
// Fix #18 — single source of truth for the API base URL.
// Fix (auth) — every authenticated request automatically carries the Bearer token.

export const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * Authenticated fetch wrapper.
 *
 * @param {string}  path   API path e.g. '/queries/EMP-001?role=employee'
 *                         OR a full URL — detected automatically.
 * @param {object}  opts   Standard fetch init (method, headers, body …)
 * @param {string}  token  Bearer token from user.token (null = public endpoint)
 */
export async function authFetch(path, opts = {}, token = null) {
  const url = path.startsWith('http') ? path : `${API_BASE}${path}`;
  const headers = { ...(opts.headers || {}) };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return fetch(url, { ...opts, headers });
}
