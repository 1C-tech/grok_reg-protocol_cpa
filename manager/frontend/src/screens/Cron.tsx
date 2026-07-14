import { useEffect, useState } from 'react'
import { api, AuthError } from '../lib/api'
import { Card, Button, Spinner, useToast } from '../components/ui'
import { Save } from 'lucide-react'
import type { CronItem } from '../lib/types'

const FIELDS = ['分', '时', '日', '月', '周'] as const
const PRESETS: { label: string; sched: string[] }[] = [
  { label: '每天 06:00', sched: ['0', '6', '*', '*', '*'] },
  { label: '每 30 分钟', sched: ['*/30', '*', '*', '*', '*'] },
  { label: '每小时', sched: ['0', '*', '*', '*', '*'] },
  { label: '每周一 03:00', sched: ['0', '3', '*', '*', '1'] },
  { label: '自定义', sched: ['*', '*', '*', '*', '*'] },
]
const schedKey = (s?: string[]) => (s || []).join(' ')

function jobTitle(cmd: string) {
  if (cmd.includes('register_daily')) return '每日注册 (register_daily.sh)'
  if (cmd.includes('status_notify')) return '状态推送 (status_notify.sh)'
  return '项目任务'
}

export default function Cron({ onExpired }: { onExpired: () => void }) {
  const [items, setItems] = useState<CronItem[] | null>(null)
  const [busy, setBusy] = useState(false)
  const toast = useToast()

  function load() {
    api
      .cronManaged()
      .then((r) => setItems(r.items))
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }
  useEffect(load, [onExpired])

  function patchJob(gi: number, patch: Partial<CronItem>) {
    if (!items) return
    const next = items.slice()
    next[gi] = { ...next[gi], ...patch }
    setItems(next)
  }
  function setSched(gi: number, fi: number, v: string) {
    const it = items![gi]
    const sched = (it.schedule || ['*', '*', '*', '*', '*']).slice()
    sched[fi] = v.trim() || '*'
    patchJob(gi, { schedule: sched })
  }
  function applyPreset(gi: number, sched: string[]) {
    patchJob(gi, { schedule: sched.slice() })
  }

  async function save() {
    if (!items) return
    setBusy(true)
    try {
      await api.saveCronManaged(items)
      toast.show('定时任务已保存', 'success')
    } catch (e: any) {
      toast.show('保存失败：' + (e?.message || e), 'error')
    } finally {
      setBusy(false)
    }
  }

  if (items === null) {
    return (
      <Card title="定时任务">
        <div className="center-box" style={{ padding: 40 }}>
          <Spinner large />
        </div>
      </Card>
    )
  }

  const jobs = items.filter((it) => it.kind === 'job')
  const systems = items.filter((it) => it.kind === 'system')

  return (
    <Card title="定时任务（仅管理本项目，系统任务受保护）">
      <p className="hint" style={{ marginBottom: 14 }}>
        本界面只编辑属于本项目的定时任务（注册 / 状态推送）；系统任务（certbot、stargate、qcloud 等）保持原样、不可在此修改。停用某任务仅将其注释掉，不会删除。
      </p>

      {jobs.length === 0 && (
        <div className="hint" style={{ marginBottom: 12 }}>
          未检测到本项目的定时任务。
        </div>
      )}

      {jobs.map((it) => {
        const gi = items!.indexOf(it)
        const sched = it.schedule || ['*', '*', '*', '*', '*']
        const preset = PRESETS.find((p) => schedKey(p.sched) === schedKey(sched))?.label || '自定义'
        return (
          <div
            key={gi}
            style={{ border: '1px solid var(--border)', borderRadius: 8, padding: 14, marginBottom: 14 }}
          >
            <div className="inline wrap" style={{ justifyContent: 'space-between', marginBottom: 10 }}>
              <label className="inline" style={{ gap: 8 }}>
                <input
                  type="checkbox"
                  checked={!!it.enabled}
                  onChange={(e) => patchJob(gi, { enabled: e.target.checked })}
                />
                <b>{it.enabled ? '已启用' : '已停用'}</b>
              </label>
              <span className="hint">{jobTitle(it.command || '')}</span>
            </div>

            <div className="inline wrap" style={{ gap: 10, marginBottom: 10 }}>
              <span className="hint">快捷调度：</span>
              <select
                className="input"
                style={{ width: 'auto' }}
                value={preset}
                onChange={(e) => {
                  const p = PRESETS.find((x) => x.label === e.target.value)
                  if (p) applyPreset(gi, p.sched)
                }}
              >
                {PRESETS.map((p) => (
                  <option key={p.label} value={p.label}>
                    {p.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="inline wrap" style={{ gap: 8, marginBottom: 10 }}>
              {FIELDS.map((lab, fi) => (
                <div key={fi} style={{ textAlign: 'center' }}>
                  <div className="hint" style={{ fontSize: 11 }}>
                    {lab}
                  </div>
                  <input
                    className="input"
                    style={{ width: 72, textAlign: 'center' }}
                    value={sched[fi] ?? '*'}
                    onChange={(e) => setSched(gi, fi, e.target.value)}
                  />
                </div>
              ))}
            </div>

            <div className="cfg-row" style={{ display: 'contents' }}>
              <div className="k">
                <div>命令</div>
                <div style={{ fontSize: 12, opacity: 0.6, marginTop: 4, fontWeight: 'normal' }}>
                  {'重定向（>/dev/null 2>&1 等）请保留，一般无需修改'}
                </div>
              </div>
              <div className="v">
                <input
                  className="input"
                  type="text"
                  value={it.command || ''}
                  onChange={(e) => patchJob(gi, { command: e.target.value })}
                />
              </div>
            </div>
          </div>
        )
      })}

      {systems.length > 0 && (
        <details style={{ marginTop: 4 }}>
          <summary className="hint" style={{ cursor: 'pointer' }}>
            {'系统任务（受保护，不在此编辑，共 ' + systems.length + ' 行）'}
          </summary>
          <pre style={{ whiteSpace: 'pre-wrap', opacity: 0.7, fontSize: 12, marginTop: 8 }}>
            {systems.map((s) => s.raw).join('\n')}
          </pre>
        </details>
      )}

      <div className="inline wrap" style={{ marginTop: 14, justifyContent: 'flex-end' }}>
        <Button icon={<Save size={16} />} disabled={busy} onClick={save}>
          {busy ? '保存中…' : '保存'}
        </Button>
      </div>
    </Card>
  )
}
