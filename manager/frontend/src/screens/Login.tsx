import { useState } from 'react'
import { api } from '../lib/api'
import { Button, Spinner } from '../components/ui'
import { Lock } from 'lucide-react'

export default function Login({ onOk }: { onOk: () => void }) {
  const [pw, setPw] = useState('')
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setErr('')
    try {
      await api.login(pw)
      onOk()
    } catch {
      setErr('口令错误，请重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-wrap">
      <form className="login-card" onSubmit={submit}>
        <span className="logo-big">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <rect x="3" y="11" width="18" height="11" rx="2" />
            <path d="M7 11V7a5 5 0 0 1 10 0v4" />
          </svg>
        </span>
        <h1>Grok 注册管理</h1>
        <div className="sub">请输入管理口令</div>
        <div className="field">
          <label>口令</label>
          <input
            className="input"
            type="password"
            value={pw}
            onChange={(e) => setPw(e.target.value)}
            placeholder="管理口令"
            autoFocus
          />
        </div>
        {err && <div style={{ color: 'var(--red)', fontSize: 13 }}>{err}</div>}
        <Button type="submit" disabled={loading || !pw} icon={loading ? <Spinner /> : <Lock size={16} />}>
          登录
        </Button>
      </form>
    </div>
  )
}
