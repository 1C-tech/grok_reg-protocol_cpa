import React, { createContext, useContext, useState, ReactNode } from 'react'
import { Moon, Sun, LogOut, Loader2 } from 'lucide-react'

/* ---------- Spinner ---------- */
export function Spinner({ large = false }: { large?: boolean }) {
  return <span className={large ? 'spinner spinner-lg' : 'spinner'} />
}

/* ---------- Button ---------- */
type Variant = 'primary' | 'secondary' | 'danger' | 'ghost'
export function Button({
  variant = 'primary',
  icon,
  children,
  className = '',
  ...props
}: {
  variant?: Variant
  icon?: ReactNode
  children?: ReactNode
} & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button className={`btn btn-${variant} ${className}`} {...props}>
      {icon}
      {children}
    </button>
  )
}

/* ---------- Card ---------- */
export function Card({
  title,
  action,
  children,
}: {
  title?: ReactNode
  action?: ReactNode
  children: ReactNode
}) {
  return (
    <div className="card">
      {(title || action) && (
        <div className="inline" style={{ justifyContent: 'space-between', marginBottom: 16 }}>
          {title && <strong style={{ fontSize: 16 }}>{title}</strong>}
          {action}
        </div>
      )}
      {children}
    </div>
  )
}

/* ---------- StatCard ---------- */
export function StatCard({
  icon,
  label,
  value,
  sub,
}: {
  icon: ReactNode
  label: string
  value: ReactNode
  sub?: ReactNode
}) {
  return (
    <div className="stat-card">
      <div className="label">
        <span style={{ color: 'var(--accent)' }}>{icon}</span>
        {label}
      </div>
      <div className="value">{value}</div>
      {sub && <div className="sub">{sub}</div>}
    </div>
  )
}

/* ---------- Badge ---------- */
export function Badge({
  tone = 'gray',
  dot = false,
  children,
}: {
  tone?: 'green' | 'red' | 'orange' | 'gray'
  dot?: boolean
  children: ReactNode
}) {
  const dotClass = tone === 'green' ? 'dot-green' : tone === 'red' ? 'dot-red' : tone === 'orange' ? 'dot-orange' : ''
  return (
    <span className={`badge badge-${tone}`}>
      {dot && <span className={`dot ${dotClass}`} />}
      {children}
    </span>
  )
}

/* ---------- Toast ---------- */
type ToastTone = 'default' | 'error' | 'success'
interface ToastItem {
  id: number
  msg: string
  tone: ToastTone
}
interface ToastCtx {
  show: (msg: string, tone?: ToastTone) => void
}
const TCtx = createContext<ToastCtx>({ show: () => {} })

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<ToastItem[]>([])
  const show = (msg: string, tone: ToastTone = 'default') => {
    const id = Date.now() + Math.random()
    setItems((s) => [...s, { id, msg, tone }])
    setTimeout(() => setItems((s) => s.filter((t) => t.id !== id)), 3200)
  }
  return (
    <TCtx.Provider value={{ show }}>
      {children}
      <div className="toast-wrap">
        {items.map((t) => (
          <div key={t.id} className={`toast ${t.tone === 'default' ? '' : t.tone}`}>
            {t.msg}
          </div>
        ))}
      </div>
    </TCtx.Provider>
  )
}
export function useToast() {
  return useContext(TCtx)
}

/* ---------- Sidebar ---------- */
export function Sidebar({
  items,
  active,
  onSelect,
  onLogout,
}: {
  items: { key: string; label: string; icon: ReactNode }[]
  active: string
  onSelect: (k: string) => void
  onLogout: () => void
}) {
  const { theme, toggle } = useThemeSafe()
  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="logo">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
            <path d="M12 2 2 7l10 5 10-5-10-5Z" />
            <path d="m2 17 10 5 10-5" />
            <path d="m2 12 10 5 10-5" />
          </svg>
        </span>
        Grok 管理
      </div>
      {items.map((it) => (
        <button
          key={it.key}
          className={`nav-item ${active === it.key ? 'active' : ''}`}
          onClick={() => onSelect(it.key)}
        >
          {it.icon}
          {it.label}
        </button>
      ))}
      <div className="spacer" />
      <button className="nav-item" onClick={toggle} title="切换主题">
        {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
        切换{theme === 'dark' ? '浅色' : '深色'}
      </button>
      <button className="nav-item" onClick={onLogout}>
        <LogOut size={18} />
        退出登录
      </button>
    </aside>
  )
}

/* small helper so Sidebar can use theme without prop drilling */
import { useTheme } from '../theme'
function useThemeSafe() {
  return useTheme()
}

export { Loader2 }
