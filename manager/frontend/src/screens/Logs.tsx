import { useEffect, useState, useCallback, useRef } from 'react'
import { api, AuthError } from '../lib/api'
import { LogFile } from '../lib/types'
import { Card, Spinner, Button, useToast } from '../components/ui'
import { RefreshCw } from 'lucide-react'

function pickLatest(files: LogFile[]): string {
  const regs = files.filter((f) => f.name.startsWith('register_') && f.name.endsWith('.log'))
  if (regs.length) return regs.sort((a, b) => b.name.localeCompare(a.name))[0].name
  return 'status.log'
}

export default function Logs({ onExpired }: { onExpired: () => void }) {
  const [files, setFiles] = useState<LogFile[]>([])
  const [file, setFile] = useState('status.log')
  const [follow, setFollow] = useState(true) // 跟随最新运行日志
  const [tail, setTail] = useState(200)
  const [lines, setLines] = useState<string[]>([])
  const [auto, setAuto] = useState(true)
  const [loading, setLoading] = useState(false)
  const toast = useToast()

  const fileRef = useRef(file)
  useEffect(() => {
    fileRef.current = file
  }, [file])

  // 单次刷新：重新拉文件列表（捕捉刚新建的 register_*.log），再取日志
  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      const fs = await api.logfiles()
      setFiles(fs)
      const target = follow ? pickLatest(fs) : fileRef.current
      setFile(target)
      const r = await api.logs(target, tail)
      setLines(r.lines)
    } catch (e: any) {
      if (e instanceof AuthError) onExpired()
      else toast.show('读取失败', 'error')
    } finally {
      setLoading(false)
    }
  }, [follow, tail, onExpired, toast])

  useEffect(() => {
    refresh()
  }, [refresh])

  useEffect(() => {
    if (!auto) return
    const t = setInterval(refresh, 3000)
    return () => clearInterval(t)
  }, [auto, refresh])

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
          <select
            className="input"
            value={file}
            onChange={(e) => {
              setFollow(false)
              setFile(e.target.value)
            }}
          >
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
          <label className="inline" style={{ fontSize: 13, marginRight: 10 }}>
            <input type="checkbox" checked={follow} onChange={(e) => setFollow(e.target.checked)} /> 跟随最新
          </label>
          <Button variant="secondary" icon={<RefreshCw size={16} />} onClick={refresh} disabled={loading}>
            刷新
          </Button>
        </div>
      </div>
      <div className="log-box">{lines.length ? lines.join('\n') : '（空）'}</div>
    </Card>
  )
}
