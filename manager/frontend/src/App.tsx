import { useEffect, useState } from 'react'
import { ThemeProvider } from './theme'
import { ToastProvider, useToast, Spinner, Sidebar } from './components/ui'
import { LayoutDashboard, Users, KeyRound, FileCog, ScrollText, CalendarClock, ShieldCheck } from 'lucide-react'
import { api, AuthError } from './lib/api'
import Login from './screens/Login'
import Dashboard from './screens/Dashboard'
import Accounts from './screens/Accounts'
import Cpa from './screens/Cpa'
import Config from './screens/Config'
import Logs from './screens/Logs'
import Cron from './screens/Cron'

function Root() {
  const [authed, setAuthed] = useState<boolean | null>(null)
  useEffect(() => {
    api
      .me()
      .then((r) => setAuthed(r.authed))
      .catch(() => setAuthed(false))
  }, [])
  if (authed === null) {
    return (
      <div className="center-box">
        <Spinner large />
      </div>
    )
  }
  if (!authed) return <Login onOk={() => setAuthed(true)} />
  return <Shell onLogout={() => setAuthed(false)} />
}

function Shell({ onLogout }: { onLogout: () => void }) {
  const [view, setView] = useState('dashboard')
  const toast = useToast()

  const items = [
    { key: 'dashboard', label: '总览', icon: <LayoutDashboard size={18} /> },
    { key: 'accounts', label: '账号账本', icon: <Users size={18} /> },
    { key: 'cpa', label: 'CPA 凭证', icon: <KeyRound size={18} /> },
    { key: 'config', label: '配置', icon: <FileCog size={18} /> },
    { key: 'logs', label: '运行日志', icon: <ScrollText size={18} /> },
    { key: 'cron', label: '定时任务', icon: <CalendarClock size={18} /> },
  ]
  const titles: Record<string, string> = {
    dashboard: '总览',
    accounts: '账号账本',
    cpa: 'CPA 凭证',
    config: '配置',
    logs: '运行日志',
    cron: '定时任务',
  }

  const handleLogout = async () => {
    try {
      await api.logout()
    } catch {}
    onLogout()
  }

  const handleExpired = () => {
    toast.show('会话已失效，请重新登录', 'error')
    onLogout()
  }

  return (
    <div className="app">
      <Sidebar items={items} active={view} onSelect={setView} onLogout={handleLogout} />
      <div className="main">
        <div className="topbar">
          <div className="title">{titles[view]}</div>
          <div className="actions">
            <span className="badge badge-gray">
              <ShieldCheck size={14} /> 本地管理
            </span>
          </div>
        </div>
        <div className="content">
          {view === 'dashboard' && <Dashboard onExpired={handleExpired} onGotoLogs={() => setView('logs')} />}
          {view === 'accounts' && <Accounts onExpired={handleExpired} />}
          {view === 'cpa' && <Cpa onExpired={handleExpired} />}
          {view === 'config' && <Config onExpired={handleExpired} />}
          {view === 'logs' && <Logs onExpired={handleExpired} />}
          {view === 'cron' && <Cron onExpired={handleExpired} />}
        </div>
      </div>
    </div>
  )
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <Root />
      </ToastProvider>
    </ThemeProvider>
  )
}
