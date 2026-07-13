import { useEffect, useState } from 'react'
import { api, AuthError } from '../lib/api'
import { Card, Spinner } from '../components/ui'

function fmt(v: any): string {
  if (typeof v === 'boolean') return v ? 'true' : 'false'
  if (v == null) return '（空）'
  if (Array.isArray(v)) return `[${v.length} 项]`
  if (typeof v === 'object') return JSON.stringify(v)
  return String(v)
}

export default function Config({ onExpired }: { onExpired: () => void }) {
  const [cfg, setCfg] = useState<Record<string, any> | null>(null)
  useEffect(() => {
    api
      .config()
      .then(setCfg)
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }, [onExpired])

  if (!cfg) return <div className="center-box"><Spinner large /></div>

  const rows: JSX.Element[] = []
  for (const [k, v] of Object.entries(cfg)) {
    if (v && typeof v === 'object' && !Array.isArray(v)) {
      rows.push(
        <div className="k" key={k + '-k'} style={{ color: 'var(--accent)' }}>
          {k}
        </div>,
      )
      rows.push(
        <div className="v" key={k + '-v'} style={{ color: 'var(--text-tertiary)' }}>
          （对象 {Object.keys(v).length} 项）
        </div>,
      )
      for (const [k2, v2] of Object.entries(v as Record<string, any>)) {
        rows.push(
          <div className="k" key={k + '.' + k2} style={{ paddingLeft: 16 }}>
            {k2}
          </div>,
        )
        rows.push(
          <div className="v" key={k + '.' + k2 + '-v'}>
            {fmt(v2)}
          </div>,
        )
      }
    } else {
      rows.push(
        <div className="k" key={k}>
          {k}
        </div>,
      )
      rows.push(
        <div className="v" key={k + '-v'}>
          {fmt(v)}
        </div>,
      )
    }
  }

  return (
    <Card title="运行配置（敏感字段已脱敏）">
      <div className="kv">{rows}</div>
      <div className="hint" style={{ marginTop: 14 }}>
        数据来自 config.json，密码 / token / secret / key / 含凭据的代理 均已被屏蔽。
      </div>
    </Card>
  )
}
