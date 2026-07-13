import { useEffect, useState } from 'react'
import { api, AuthError } from '../lib/api'
import { CpaItem } from '../lib/types'
import { Card, Spinner, Badge } from '../components/ui'
import { KeyRound } from 'lucide-react'

export default function Cpa({ onExpired }: { onExpired: () => void }) {
  const [rows, setRows] = useState<CpaItem[] | null>(null)
  useEffect(() => {
    api
      .cpa()
      .then(setRows)
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }, [onExpired])

  if (!rows) return <div className="center-box"><Spinner large /></div>

  return (
    <Card title={`CPA 凭证（${rows.length}）`}>
      <div className="hint" style={{ marginBottom: 12 }}>
        仅展示文件名与有效性，凭证内容（token / refresh_token）不会下发到前端。
      </div>
      <table className="table">
        <thead>
          <tr>
            <th>文件</th>
            <th>类型</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 && (
            <tr>
              <td colSpan={3} className="muted">
                空
              </td>
            </tr>
          )}
          {rows.map((r) => (
            <tr key={r.file}>
              <td className="mono">
                <span style={{ color: 'var(--accent)', marginRight: 8 }}>
                  <KeyRound size={14} />
                </span>
                {r.file}
              </td>
              <td>{r.type || '-'}</td>
              <td>
                {r.valid ? (
                  <Badge tone="green" dot>
                    有效
                  </Badge>
                ) : (
                  <Badge tone="red" dot>
                    解析失败
                  </Badge>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  )
}
