export class AuthError extends Error {}

const BASE = import.meta.env.BASE_URL.replace(/\/$/, '')

async function req<T>(path: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(BASE + path, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts,
  })
  if (res.status === 401) {
    throw new AuthError('unauthorized')
  }
  if (!res.ok) {
    const text = await res.text().catch(() => res.statusText)
    throw new Error(text || `HTTP ${res.status}`)
  }
  if (res.status === 204) return undefined as T
  return res.json() as Promise<T>
}

export const api = {
  me: () => req<{ authed: boolean }>('/api/me'),
  login: (password: string) =>
    req<{ ok: true }>('/api/login', { method: 'POST', body: JSON.stringify({ password }) }),
  logout: () => req('/api/logout', { method: 'POST' }),

  overview: () => req<Overview>('/api/overview'),
  accounts: () => req<Account[]>('/api/accounts'),
  cpa: () => req<CpaItem[]>('/api/cpa'),
  config: () => req<Record<string, any>>('/api/config'),
  saveConfig: (cfg: Record<string, any>) =>
    req('/api/config', { method: 'PUT', body: JSON.stringify({ config: cfg }) }),
  proxyPoolTest: () =>
    req<{ ok: boolean; count?: number; nodes?: string[]; now?: string; error?: string }>(
      '/api/proxy-pool-test',
    ),

  logfiles: () => req<LogFile[]>('/api/logfiles'),
  logs: (file: string, tail = 200) =>
    req<LogLines>(`/api/logs?file=${encodeURIComponent(file)}&tail=${tail}`),

  cron: () => req<{ raw: string }>('/api/cron'),
  saveCron: (raw: string) => req('/api/cron', { method: 'PUT', body: JSON.stringify({ raw }) }),

  register: (extra: number, threads: number) =>
    req('/api/register', { method: 'POST', body: JSON.stringify({ extra, threads }) }),
  stop: () => req('/api/register/stop', { method: 'POST' }),
  wechatTest: () => req<{ enabled: boolean; ok: boolean; output: string }>('/api/wechat/test'),

  cronManaged: () =>
    req<{ items: CronItem[] }>('/api/cron/managed'),
  saveCronManaged: (items: CronItem[]) =>
    req('/api/cron/managed', { method: 'PUT', body: JSON.stringify({ items }) }),
}

import type { Overview, Account, CpaItem, LogFile, LogLines, CronItem } from './types'
