import { useEffect, useState, useCallback } from 'react'
import { api, AuthError } from '../lib/api'
import { LogFile } from '../lib/types'
import { Card, Spinner, Button, useToast } from '../components/ui'
import { RefreshCw } from 'lucide-react'

export default function Logs({ onExpired }: { onExpired: () => void }) {
  const [files, setFiles] = useState<LogFile[]>([])
  const [file, setFile] = useState('status.log')
  const [tail, setTail] = useState(200)
  const [lines, setLines] = useState<string[]>([])
  const [auto, setAuto] = useState(false)
  const [loading, setLoading] = useState(false)
  const toast = useToast()

  const loadFiles = useCallback(() => {
    api
      .logfiles()
      .then(setFiles)
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }, [onExpired])

  const loadLogs = useCallback(() => {
    setLoading(true)
    api
      .logs(file, tail)
      .then((r) => setLines(r.lines))
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
        else toast.show('读取失败', 'error')
      })
      .finally(() => setLoading(false))
  }, [file, tail, onExpired, toast])

  useEffect(() => {
    loadFiles()
  }, [loadFiles])
  useEffect(() => {
    loadLogs()
  }, [loadLogs])
  useEffect(() => {
    if (!auto) return
    const t = setInterval(loadLogs, 3000)
    return () => clearInterval(t)
  }, [auto, loadLogs])

  return (
    <Card
      title="运行日志"
      action={
        <label className="inline" style={{ fontSize: 13 }}>
          <input type="checkbox" checked={auto} onChange={(e) => setAuto(e.target.checked)} /> 自动刷新 (3s)
        </label>
      }
    >
      <div className="row" style={{ marginBottom: 14 }}>
        <div className="field">
          <label>日志文件</label>
          <select className="input" value={file} onChange={(e) => setFile(e.target.value)}>
            {files.length === 0 && <option value="status.log">status.log</option>}
            {files.map((f) => (
              <option key={f.name} value={f.name}>
                {f.name} ({(f.size / 1024).toFixed(1)}KB)
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>行数</label>
          <input
            className="input"
            type="number"
            min={10}
            value={tail}
            onChange={(e) => setTail(Number(e.target.value))}
          />
        </div>
        <div className="inline" style={{ alignSelf: 'flex-end' }}>
          <Button variant="secondary" icon={<RefreshCw size={16} />} onClick={loadLogs} disabled={loading}>
            刷新
          </Button>
        </div>
      </div>
      <div className="log-box">{lines.length ? lines.join('\n') : '（空）'}</div>
    </Card>
  )
}
