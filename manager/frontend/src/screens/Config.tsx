import { useEffect, useState } from 'react'
import { api, AuthError } from '../lib/api'
import { Card, Spinner } from '../components/ui'
import { CONFIG_LABELS } from '../configLabels'

const POOL_DEFAULT = {
  enable: false,
  api_url: 'http://127.0.0.1:9090',
  test_proxy_url: 'http://127.0.0.1:7890',
  group_name: '🚀 节点选择',
  secret: '',
  blacklist: [] as string[],
}

// 这些 key 不再走通用键值渲染，改由下方专用「代理 / 节点池」区块处理
const PROXY_KEYS = ['proxy', 'clash_proxy_pool']

function normPool(p: any) {
  const d = { ...POOL_DEFAULT }
  if (p && typeof p === 'object') {
    for (const k of Object.keys(d)) if (p[k] === undefined) p[k] = (d as any)[k]
    if (!Array.isArray(p.blacklist)) p.blacklist = []
  } else {
    p = { ...d }
  }
  return p
}

function isSecretKey(k: string) {
  return /password|secret|token|key|authorization|授权|client_secret|api_key|apikey|refresh|access/i.test(k)
}

export default function Config({ onExpired }: { onExpired: () => void }) {
  const [cfg, setCfg] = useState<Record<string, any> | null>(null)
  const [types, setTypes] = useState<Record<string, string>>({})
  const [msg, setMsg] = useState<{ text: string; ok: boolean } | null>(null)
  const [busy, setBusy] = useState(false)
  const [poolTest, setPoolTest] = useState<{ loading: boolean; data?: any; error?: string }>({
    loading: false,
  })
  const [reveal, setReveal] = useState<Record<string, boolean>>({})

  function load() {
    setMsg(null)
    api
      .config()
      .then((c) => {
        const t: Record<string, string> = {}
        for (const [k, v] of Object.entries(c)) t[k] = typeof v
        ;(c as any).clash_proxy_pool = normPool((c as any).clash_proxy_pool)
        setTypes(t)
        setCfg(c)
      })
      .catch((e) => {
        if (e instanceof AuthError) onExpired()
      })
  }

  useEffect(load, [onExpired])

  if (!cfg) return <div className="center-box"><Spinner large /></div>

  const keys = Object.keys(cfg).filter(
    (k) => !k.startsWith('//') && !PROXY_KEYS.includes(k),
  )

  function setVal(k: string, v: any) {
    setMsg(null)
    setCfg({ ...cfg, [k]: v })
  }

  function getPool(): any {
    return cfg.clash_proxy_pool || POOL_DEFAULT
  }
  function setPool(patch: any) {
    setVal('clash_proxy_pool', { ...getPool(), ...patch })
  }

  async function save() {
    setBusy(true)
    setMsg(null)
    try {
      const r: any = await api.saveConfig(cfg)
      setMsg({
        text: '已保存（共 ' + (r?.keys ?? '') + ' 项），下次注册 / 重启注册进程后生效',
        ok: true,
      })
    } catch (e: any) {
      setMsg({ text: '保存失败：' + (e?.message || e), ok: false })
    } finally {
      setBusy(false)
    }
  }

  async function testPool() {
    setPoolTest({ loading: true })
    try {
      const r: any = await api.proxyPoolTest()
      setPoolTest({ loading: false, data: r })
    } catch (e: any) {
      setPoolTest({ loading: false, error: e?.message || String(e) })
    }
  }

  const pool = getPool()
  const blStr = (pool.blacklist || []).join(', ')

  return (
    <Card title="运行配置（可直接编辑，保存后立即写入 config.json）">
      {/* ===== 代理与 mihomo 节点池（专用交互区） ===== */}
      <div style={{ fontWeight: 600, marginBottom: 10 }}>代理与 mihomo 节点池</div>

      <div className="cfg-row" style={{ display: 'contents' }}>
        <div className="k">
          <div>注册代理（静态）</div>
          <div style={{ fontSize: 12, opacity: 0.6, marginTop: 4, fontWeight: 'normal' }}>
            未启用节点池时使用的固定代理，如 socks5://127.0.0.1:1080
          </div>
        </div>
        <div className="v">
          <input
            className="input"
            type="text"
            value={cfg.proxy == null ? '' : String(cfg.proxy)}
            onChange={(e) => setVal('proxy', e.target.value)}
          />
        </div>
      </div>

      <div style={{ borderTop: '1px solid var(--border)', margin: '14px 0' }} />

      <div className="cfg-row" style={{ display: 'contents' }}>
        <div className="k">
          <div>启用 mihomo 节点池轮换</div>
          <div style={{ fontSize: 12, opacity: 0.6, marginTop: 4, fontWeight: 'normal' }}>
            开启后，注册出口改为「出口代理」并按账号轮换节点，自动单线程运行
          </div>
        </div>
        <div className="v">
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
            <input
              type="checkbox"
              checked={!!pool.enable}
              onChange={(e) => setPool({ enable: e.target.checked })}
            />
            <span>{pool.enable ? '已启用' : '未启用'}</span>
          </label>
        </div>
      </div>

      {pool.enable && (
        <div
          style={{
            margin: '8px 0 4px',
            padding: '12px 14px',
            border: '1px solid var(--border)',
            borderRadius: 8,
          }}
        >
          <div className="cfg-row" style={{ display: 'contents' }}>
            <div className="k"><div>控制口地址</div></div>
            <div className="v">
              <input
                className="input"
                type="text"
                value={pool.api_url}
                onChange={(e) => setPool({ api_url: e.target.value })}
              />
            </div>
          </div>
          <div className="cfg-row" style={{ display: 'contents' }}>
            <div className="k"><div>出口代理地址</div></div>
            <div className="v">
              <input
                className="input"
                type="text"
                value={pool.test_proxy_url}
                onChange={(e) => setPool({ test_proxy_url: e.target.value })}
              />
            </div>
          </div>
          <div className="cfg-row" style={{ display: 'contents' }}>
            <div className="k"><div>策略组名称</div></div>
            <div className="v">
              <input
                className="input"
                type="text"
                value={pool.group_name}
                onChange={(e) => setPool({ group_name: e.target.value })}
              />
            </div>
          </div>
          <div className="cfg-row" style={{ display: 'contents' }}>
            <div className="k">
              <div>密钥 (secret)</div>
              <div style={{ fontSize: 12, opacity: 0.6, marginTop: 4, fontWeight: 'normal' }}>
                mihomo external-controller 未设密码时留空
              </div>
            </div>
            <div className="v">
              <div style={{ display: 'flex', gap: 8 }}>
                <input
                  className="input"
                  style={{ flex: 1 }}
                  type={reveal['pool_secret'] ? 'text' : 'password'}
                  value={pool.secret || ''}
                  onChange={(e) => setPool({ secret: e.target.value })}
                />
                <button
                  type="button"
                  className="btn btn-ghost"
                  onClick={() => setReveal({ ...reveal, pool_secret: !reveal['pool_secret'] })}
                >
                  {reveal['pool_secret'] ? '隐藏' : '显示'}
                </button>
              </div>
            </div>
          </div>
          <div className="cfg-row" style={{ display: 'contents' }}>
            <div className="k">
              <div>黑名单节点（逗号分隔）</div>
              <div style={{ fontSize: 12, opacity: 0.6, marginTop: 4, fontWeight: 'normal' }}>
                这些节点名不会被选作出口
              </div>
            </div>
            <div className="v">
              <input
                className="input"
                type="text"
                value={blStr}
                onChange={(e) =>
                  setPool({
                    blacklist: e.target.value
                      .split(',')
                      .map((s) => s.trim())
                      .filter(Boolean),
                  })
                }
              />
            </div>
          </div>
          <div className="inline" style={{ marginTop: 10, gap: 12 }}>
            <button className="btn btn-ghost" onClick={testPool} disabled={poolTest.loading}>
              {poolTest.loading ? '测试中…' : '测试节点池'}
            </button>
            {poolTest.data && poolTest.data.ok && (
              <span className="hint" style={{ color: 'var(--green)' }}>
                可用节点 {poolTest.data.count} 个；当前：{poolTest.data.now}；示例：
                {(poolTest.data.nodes || []).slice(0, 6).join(' / ')}
              </span>
            )}
            {poolTest.data && !poolTest.data.ok && (
              <span className="hint" style={{ color: 'var(--red)' }}>连接失败：{poolTest.data.error}</span>
            )}
            {poolTest.error && (
              <span className="hint" style={{ color: 'var(--red)' }}>{poolTest.error}</span>
            )}
          </div>
        </div>
      )}

      <div style={{ borderTop: '1px solid var(--border)', margin: '16px 0' }} />

      {/* ===== 其余配置（通用键值） ===== */}
      <div className="kv">
        {keys.map((k) => {
          const v = cfg[k]
          const t = types[k] || typeof v
          return (
            <div className="cfg-row" key={k} style={{ display: 'contents' }}>
              <div className="k">
                <div>{CONFIG_LABELS[k]?.label ?? k}</div>
                {CONFIG_LABELS[k]?.desc && (
                  <div style={{ fontSize: 12, opacity: 0.6, marginTop: 4, fontWeight: 'normal' }}>
                    {CONFIG_LABELS[k]?.desc}
                  </div>
                )}
              </div>
              <div className="v">
                {t === 'boolean' ? (
                  <select
                    className="input"
                    value={v ? 'true' : 'false'}
                    onChange={(e) => setVal(k, e.target.value === 'true')}
                  >
                    <option value="true">true</option>
                    <option value="false">false</option>
                  </select>
                ) : t === 'number' ? (
                  <input
                    className="input"
                    type="number"
                    value={v as number}
                    onChange={(e) => setVal(k, e.target.value)}
                  />
                ) : t === 'object' && v !== null ? (
                  <input
                    className="input"
                    type="text"
                    value={JSON.stringify(v)}
                    onChange={(e) => {
                      try {
                        setVal(k, JSON.parse(e.target.value))
                      } catch {
                        setVal(k, e.target.value)
                      }
                    }}
                  />
                ) : isSecretKey(k) ? (
                  <div style={{ display: 'flex', gap: 8 }}>
                    <input
                      className="input"
                      style={{ flex: 1 }}
                      type={reveal[k] ? 'text' : 'password'}
                      value={v == null ? '' : String(v)}
                      onChange={(e) => setVal(k, e.target.value)}
                    />
                    <button
                      type="button"
                      className="btn btn-ghost"
                      onClick={() => setReveal({ ...reveal, [k]: !reveal[k] })}
                    >
                      {reveal[k] ? '隐藏' : '显示'}
                    </button>
                  </div>
                ) : (
                  <input
                    className="input"
                    type="text"
                    value={v == null ? '' : String(v)}
                    onChange={(e) => setVal(k, e.target.value)}
                  />
                )}
              </div>
            </div>
          )
        })}
      </div>
      <div className="hint" style={{ marginTop: 14 }}>
        敏感字段（password / token / secret / key / 授权 等）为可编辑明文，点击「显示 / 隐藏」可切换可见性；保存后明文写入 config.json。
      </div>
      <div className="inline" style={{ marginTop: 16, gap: 12 }}>
        <button className="btn btn-primary" onClick={save} disabled={busy}>
          {busy ? '保存中…' : '保存'}
        </button>
        <button className="btn btn-ghost" onClick={load} disabled={busy}>
          重置
        </button>
        {msg && (
          <span className="hint" style={{ color: msg.ok ? 'var(--green)' : 'var(--red)' }}>
            {msg.text}
          </span>
        )}
      </div>
    </Card>
  )
}
