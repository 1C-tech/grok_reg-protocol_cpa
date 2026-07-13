import { useEffect, useState, useCallback } from 'react'
import { api, AuthError } from '../lib/api'
import { Overview } from '../lib/types'
import { StatCard, Badge, Button, Spinner, Card, useToast } from '../components/ui'
import {
  Activity,
  CalendarDays,
  Database,
  KeyRound,
  Send,
  Play,
  Square,
  CheckCircle2,
} from 'lucide-react'

export default function Dashboard({ onExpired, onGotoLogs }: { onExpired: () => void; onGotoLogs?: () => void }) {
  const [data, setData] = useState<Overview | null>(null)
  const [loading, setLoading] = useState(true)
  const [extra, setExtra] = useState(5)
  const [threads, setThreads] = useState(2)
  const [busy, setBusy] = useState(false)
  const toast = useToast()

  const load = useCallback(async () => {
    try {
      const r = await api.overview()
      setData(r)
    } catch (e) {
      if (e instanceof AuthError) onExpired()
    } finally {
      setLoading(false)
    }
  }, [onExpired])

  useEffect(() => {
    load()
    const t = setInterval(load, 5000)
    return () => clearInterval(t)
  }, [load])

  const start = async () => {
    setBusy(true)
    try {
      await api.register(extra, threads)
      toast.show(`已启动注册：+${extra} / 并发${threads}`, 'success')
      load()
      onGotoLogs?.()
    } catch (e: any) {
      toast.show('启动失败：' + (e?.message || e), 'error')
    } finally {
      setBusy(false)
    }
  }
  const stop = async () => {
    setBusy(true)
    try {
      await api.stop()
      toast.show('已发送停止信号', 'success')
      load()
    } catch (e: any) {
      toast.show('停止失败：' + (e?.message || e), 'error')
    } finally {
      setBusy(false)
    }
  }
  const testWx = async () => {
    setBusy(true)
    try {
      const r = await api.wechatTest()
      toast.show(r.ok ? '微信测试推送已发送' : '未发送（可能未启用微信）', r.ok ? 'success' : 'error')
    } catch (e: any) {
      toast.show('测试失败：' + (e?.message || e), 'error')
    } finally {
      setBusy(false)
    }
  }

  if (loading && !data) return <div className="center-box"><Spinner large /></div>

  return (
    <div className="stack">
      <div className="stat-grid">
        <StatCard
          icon={<Activity size={18} />}
          label="注册状态"
          value={
            data?.running ? (
              <Badge tone="orange" dot>
                进行中
              </Badge>
            ) : (
              <Badge tone="green" dot>
                空闲
              </Badge>
            )
          }
        />
        <StatCard icon={<CalendarDays size={18} />} label="今日注册成功" value={data?.registered_today} />
        <StatCard
          icon={<CheckCircle2 size={18} />}
          label="累计注册成功"
          value={data?.registered_total}
          sub="来自各日运行日志"
        />
        <StatCard icon={<Database size={18} />} label="账号总数" value={data?.accounts_total} sub="accounts_cli.txt" />
        <StatCard
          icon={<KeyRound size={18} />}
          label="CPA 凭证"
          value={data?.cpa_local}
          sub={data ? `热加载 ${data.cpa_hotload}` : ''}
        />
        <StatCard
          icon={<Send size={18} />}
          label="微信推送"
          value={
            data?.wechat_enabled ? (
              <Badge tone="green">已启用</Badge>
            ) : (
              <Badge tone="gray">未启用</Badge>
            )
          }
        />
      </div>

      <div className="section-title">最近运行</div>
      <Card>
        {data?.last_run?.stats ? (
          <div className="kv">
            <div className="k">开始</div>
            <div className="v">{data.last_run.start || '-'}</div>
            <div className="k">结束</div>
            <div className="v">{data.last_run.end || '-'}</div>
            <div className="k">退出码</div>
            <div className="v">{data.last_run.exit ?? '-'}</div>
            <div className="k">统计</div>
            <div className="v">{data.last_run.stats}</div>
          </div>
        ) : (
          <div className="muted">暂无运行记录</div>
        )}
        <div className="muted" style={{ marginTop: 10 }}>
          下次定时：{data?.cron_next}
        </div>
      </Card>

      <div className="section-title">快捷操作</div>
      <Card title="启动一次注册">
        <div className="row">
          <div className="field">
            <label>新增数量 (--extra)</label>
            <input
              className="input"
              type="number"
              min={1}
              value={extra}
              onChange={(e) => setExtra(Number(e.target.value))}
            />
          </div>
          <div className="field">
            <label>并发线程 (--threads)</label>
            <input
              className="input"
              type="number"
              min={1}
              max={10}
              value={threads}
              onChange={(e) => setThreads(Number(e.target.value))}
            />
          </div>
          <div className="inline wrap" style={{ alignSelf: 'flex-end' }}>
            <Button icon={<Play size={16} />} disabled={busy || data?.running} onClick={start}>
              开始注册
            </Button>
            <Button variant="danger" icon={<Square size={16} />} disabled={busy || !data?.running} onClick={stop}>
              停止
            </Button>
            <Button variant="secondary" icon={<Send size={16} />} disabled={busy} onClick={testWx}>
              测试微信
            </Button>
          </div>
        </div>
        {data?.running && (
          <div className="hint" style={{ marginTop: 12 }}>
            注册进行中，操作已禁用；可点「停止」中断。
          </div>
        )}
      </Card>
    </div>
  )
}
