import { useEffect, useState } from 'react'
import { api, AuthError } from '../lib/api'
import { Card, Button, Spinner, useToast } from '../components/ui'
import { Save } from 'lucide-react'

export default function Cron({ onExpired }: { onExpired: () => void }) {
  const [raw, setRaw] = useState('')
  const [busy, setBusy] = useState(false)
  const toast = useToast()

  useEffect(() => {
    api
      .cron()
      .then((r) => setRaw(r.raw))
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }, [onExpired])

  const save = async () => {
    setBusy(true)
    try {
      await api.saveCron(raw)
      toast.show('定时任务已保存', 'success')
    } catch (e: any) {
      toast.show('保存失败：' + (e?.message || e), 'error')
    } finally {
      setBusy(false)
    }
  }

  if (raw === '' && busy === false) {
    // still loading on first mount; show spinner only if truly empty after load
  }

  return (
    <Card title="定时任务 (crontab -l)">
      {raw === '' ? (
        <div className="center-box" style={{ padding: 40 }}>
          <Spinner large />
        </div>
      ) : (
        <textarea className="input" value={raw} onChange={(e) => setRaw(e.target.value)} />
      )}
      <div className="inline wrap" style={{ marginTop: 14, justifyContent: 'space-between' }}>
        <span className="hint">修改后点击保存将写入系统 crontab（每日注册 / 状态推送在此配置）。</span>
        <Button icon={<Save size={16} />} disabled={busy} onClick={save}>
          保存
        </Button>
      </div>
    </Card>
  )
}
