import { useEffect, useState } from 'react'
import { api, AuthError } from '../lib/api'
import { Account } from '../lib/types'
import { Card, Spinner } from '../components/ui'

export default function Accounts({ onExpired }: { onExpired: () => void }) {
  const [rows, setRows] = useState<Account[] | null>(null)
  useEffect(() => {
    api
      .accounts()
      .then(setRows)
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }, [onExpired])

  if (!rows) return <div className="center-box"><Spinner large /></div>

  return (
    <Card title={`账号账本（${rows.length}）`}>
      <table className="table">
        <thead>
          <tr>
            <th>邮箱（脱敏）</th>
            <th>别名</th>
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 && (
            <tr>
              <td colSpan={2} className="muted">
                空
              </td>
            </tr>
          )}
          {rows.map((r, i) => (
            <tr key={i}>
              <td className="mono">{r.email_masked}</td>
              <td>{r.alias || '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  )
}
