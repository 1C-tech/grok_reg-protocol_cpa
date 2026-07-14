export interface Overview {
  running: boolean
  registered_today: number
  registered_total: number
  accounts_total: number
  cpa_local: number
  cpa_hotload: number
  last_run: { start?: string; end?: string; exit?: number; stats?: string }
  wechat_enabled: boolean
  cron_next: string
}

export interface Account {
  email_masked: string
  alias: string
}

export interface CpaItem {
  file: string
  valid: boolean
  type?: string
}

export interface LogFile {
  name: string
  size: number
  mtime: number
}

export interface LogLines {
  lines: string[]
  file: string
}

export interface CronData {
  raw: string
}

export interface CronItem {
  kind: 'system' | 'job'
  raw?: string
  enabled?: boolean
  schedule?: string[]
  command?: string
}
