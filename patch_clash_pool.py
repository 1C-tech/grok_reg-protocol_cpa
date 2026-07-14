import json, os

BASE = "/opt/grok_reg-protocol_cpa"
T = os.path.join(BASE, "grok_register_ttk.py")
C = os.path.join(BASE, "register_cli.py")
CFG = os.path.join(BASE, "config.json")


def read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


def apply(path, reps):
    s = read(path)
    for old, new, expect in reps:
        n = s.count(old)
        if n != expect:
            raise SystemExit("EXPECT %d got %d for:\n%s" % (expect, n, old[:200]))
        s = s.replace(old, new, 1) if expect == 1 else s.replace(old, new)
    write(path, s)
    print("patched", path, "(%d edits)" % len(reps))


# ---------------- grok_register_ttk.py ----------------
ttk = []

# A) get_clash_pool: add pool fields + insert two helpers before clash_switch_node
ttk.append((
'''        "secret": cfg.get("secret") or "",
        "blacklist": cfg.get("blacklist") or [],
    }


def clash_switch_node(account_idx=None, node=None):''',
'''        "secret": cfg.get("secret") or "",
        "blacklist": cfg.get("blacklist") or [],
        "pool_mode": bool(cfg.get("pool_mode", False)),
        "pool_endpoints": [str(e).strip() for e in (cfg.get("pool_endpoints") or []) if str(e).strip()],
    }


def clash_api_url_for_proxy(proxy_url):
    """openaicpa 模型：每个容器暴露 mixed-port 4100i 与 external-controller 4200i(port+1000)。
    将 worker 的 mixed-port 映射到该容器自己的 API，使节点切换不再触碰全局策略组。"""
    pool = get_clash_pool()
    if not pool.get("pool_mode") or not proxy_url:
        return pool["api_url"]
    try:
        from urllib.parse import urlparse
        pp = urlparse(proxy_url)
        port = pp.port
        if port and 41000 < port <= 41050:
            host = pp.hostname or "127.0.0.1"
            return "http://%s:%d" % (host, port + 1000)
    except Exception:
        pass
    return pool["api_url"]


def clash_endpoint_for_worker(worker_id):
    """返回该 worker 独占的容器 mixed-port（无则回退空串）。"""
    pool = get_clash_pool()
    if not pool.get("pool_mode"):
        return ""
    eps = pool.get("pool_endpoints") or []
    if not eps:
        return ""
    return eps[(max(1, int(worker_id)) - 1) % len(eps)]


def clash_switch_node(account_idx=None, node=None):''',
1))

# B) clash_switch_node signature + api_url line
ttk.append((
'''def clash_switch_node(account_idx=None, node=None):
    """Switch the clash Selector group to a node.

    - account_idx: pick node by round-robin / modulo (registration time).
    - node: pin to an explicit node name (same-source re-pin at export time).
    Returns the node name actually selected, or None on failure / disabled.
    """
    pool = get_clash_pool()
    if not pool.get("enable"):
        return None
    import urllib.request as _ur, urllib.parse as _up, json as _js, re as _re''',
'''def clash_switch_node(account_idx=None, node=None, proxy_url=None):
    """Switch the clash Selector group to a node.

    - account_idx: pick node by round-robin / modulo (registration time).
    - node: pin to an explicit node name (same-source re-pin at export time).
    - proxy_url: when pool_mode, target this worker's container API (port+1000)
      instead of the global api_url, so concurrent workers never race one group.
    Returns the node name actually selected, or None on failure / disabled.
    """
    pool = get_clash_pool()
    if not pool.get("enable"):
        return None
    api_url = clash_api_url_for_proxy(proxy_url) if (proxy_url and pool.get("pool_mode")) else pool["api_url"]
    import urllib.request as _ur, urllib.parse as _up, json as _js, re as _re''',
1))

# C) clash_get_current_node signature + api_url line
ttk.append((
'''def clash_get_current_node():
    """Return the node name currently selected in the clash Selector group (or None)."""
    pool = get_clash_pool()
    if not pool.get("enable"):
        return None
    import urllib.request as _ur, urllib.parse as _up, json as _js, re as _re''',
'''def clash_get_current_node(proxy_url=None):
    """Return the node name currently selected in the clash Selector group (or None)."""
    pool = get_clash_pool()
    if not pool.get("enable"):
        return None
    api_url = clash_api_url_for_proxy(proxy_url) if (proxy_url and pool.get("pool_mode")) else pool["api_url"]
    import urllib.request as _ur, urllib.parse as _up, json as _js, re as _re''',
1))

# global: pool["api_url"] + path -> api_url + path  (switch _get/_put + get_current _get)
ttk.append((
    'pool["api_url"] + path',
    'api_url + path',
    3))

# D) create_browser_options proxy (pool mode uses thread-local worker container)
ttk.append((
'''    # Apply config.json "proxy" to Chromium. Without this, only HTTP helpers
    # used get_proxies(); the browser itself fell through to system/env proxy.
    pool = get_clash_pool()
    proxy = (pool["test_proxy_url"] if pool.get("enable") else (config.get("proxy") or "")).strip()''',
'''    # Apply config.json "proxy" to Chromium. Without this, only HTTP helpers
    # used get_proxies(); the browser itself fell through to system/env proxy.
    # Pool mode: use this worker's dedicated container mixed-port (NO global fallback).
    pool = get_clash_pool()
    if pool.get("pool_mode"):
        proxy = getattr(_thread_ctx, "proxy", "") or ""
    else:
        proxy = (pool["test_proxy_url"] if pool.get("enable") else (config.get("proxy") or "")).strip()''',
1))

# E) _run_single_registration signature + pool-aware proxy capture
ttk.append((
'''    def _run_single_registration(self, idx, total, logf):
        email = ""
        dev_token = ""
        code = ""
        mail_ok = False
        max_mail_retry = 3
        # Capture the SAME-source proxy/node for this registration so the CPA
        # mint re-pins mihomo to the identical egress IP used to create the account.
        # reg_proxy is captured UNCONDITIONALLY (get_proxies() returns the correct
        # egress for both clash and static modes); reg_node only under clash.
        reg_node = None
        reg_proxy = None
        if get_clash_pool().get("enable"):
            reg_node = clash_switch_node(idx)
        px = get_proxies()
        if isinstance(px, dict):
            reg_proxy = px.get("http")''',
'''    def _run_single_registration(self, worker_id, idx, total, logf):
        email = ""
        dev_token = ""
        code = ""
        mail_ok = False
        max_mail_retry = 3
        # Capture the SAME-source proxy/node for this registration so the CPA
        # mint re-pins mihomo to the identical egress IP used to create the account.
        # Pool mode: each worker owns a dedicated container (4100i mixed + 4200i API),
        # so reg_proxy = that container's mixed-port and node switching stays local.
        reg_node = None
        reg_proxy = getattr(_thread_ctx, "proxy", "") or ""
        pool = get_clash_pool()
        if pool.get("pool_mode"):
            if reg_proxy:
                reg_node = clash_switch_node(idx, proxy_url=reg_proxy)
            else:
                print("[proxy] clash 池模式已启用但无可用 pool_endpoints，跳过代理")
        elif pool.get("enable"):
            reg_node = clash_switch_node(idx)
            px = get_proxies()
            if isinstance(px, dict):
                reg_proxy = px.get("http")''',
1))

# F) _worker_loop: set thread-local proxy before starting browser
ttk.append((
'''    def _worker_loop(self, worker_id, total, task_queue):
        prefix = f"[T{worker_id}]"
        logf = lambda m: self.log(f"{prefix} {m}")
        try:
            start_browser(log_callback=logf)''',
'''    def _worker_loop(self, worker_id, total, task_queue):
        prefix = f"[T{worker_id}]"
        logf = lambda m: self.log(f"{prefix} {m}")
        # Pool mode: pin this worker to its own container so the browser egress
        # matches the clash node used for registration (strict same-source).
        _thread_ctx.proxy = clash_endpoint_for_worker(worker_id)
        try:
            start_browser(log_callback=logf)''',
1))

# F2) call site inside _worker_loop
ttk.append((
'''                    self._run_single_registration(idx, total, logf)''',
'''                    self._run_single_registration(worker_id, idx, total, logf)''',
1))

# G) export_cpa_after_success re-pin on the worker's container
ttk.append((
'''    # Re-pin mihomo to the SAME node used during registration (clash pool).
    if reg_node:
        try:
            clash_switch_node(node=reg_node)
        except Exception as exc:
            log(f"[cpa] 回切 clash 节点失败: {exc}")''',
'''    # Re-pin mihomo to the SAME node used during registration (clash pool).
    if reg_node:
        try:
            clash_switch_node(node=reg_node, proxy_url=reg_proxy)
        except Exception as exc:
            log(f"[cpa] 回切 clash 节点失败: {exc}")''',
1))

# H) run_registration: cap worker_count at pool size when pool_mode
ttk.append((
'''    def run_registration(self, count, worker_count):
        task_queue = queue.Queue()
        for i in range(1, count + 1):
            task_queue.put(i)
        workers = []''',
'''    def run_registration(self, count, worker_count):
        pool = get_clash_pool()
        if pool.get("pool_mode") and pool.get("enable"):
            max_pool = len(pool.get("pool_endpoints") or [])
            if max_pool and worker_count > max_pool:
                self.log(f"[*] 并发线程 {worker_count} 超过 clash 池容量 {max_pool}，已封顶为 {max_pool}（每 worker 独占容器保证同源）")
                worker_count = max_pool
        task_queue = queue.Queue()
        for i in range(1, count + 1):
            task_queue.put(i)
        workers = []''',
1))

apply(T, ttk)

# ---------------- register_cli.py ----------------
cli = []

# I) register_one pool-aware proxy capture + thread-local for browser
cli.append((
'''    # Capture the SAME-source proxy/node used for this registration so the
    # async CPA mint re-pins mihomo to the identical egress IP.
    # reg_proxy is captured UNCONDITIONALLY: get_proxies() already returns the
    # correct egress for BOTH modes (mihomo mixed-port in clash, config.proxy in
    # static). This is what keeps export == registration egress in static mode
    # too. reg_node only applies under clash (per-account node selection).
    reg_node = None
    reg_proxy = None
    if reg.get_clash_pool().get("enable"):
        reg_node = reg.clash_switch_node(idx)
    px = reg.get_proxies()
    if isinstance(px, dict):
        reg_proxy = px.get("http")''',
'''    # Capture the SAME-source proxy/node used for this registration so the
    # async CPA mint re-pins mihomo to the identical egress IP.
    # Pool mode: this worker owns a dedicated container (4100i mixed + 4200i API),
    # so reg_proxy = that container's mixed-port and node switching stays local.
    reg_node = None
    reg_proxy = reg.clash_endpoint_for_worker(worker_id)
    pool = reg.get_clash_pool()
    if pool.get("pool_mode"):
        if reg_proxy:
            reg_node = reg.clash_switch_node(idx, proxy_url=reg_proxy)
        else:
            print("[proxy] clash 池模式已启用但无可用 pool_endpoints，跳过代理")
    elif pool.get("enable"):
        reg_node = reg.clash_switch_node(idx)
        px = reg.get_proxies()
        if isinstance(px, dict):
            reg_proxy = px.get("http")
    # Browser egress must match the clash node; stash on thread-local so
    # create_browser_options() uses the worker's container (pool mode: no global fallback).
    reg._thread_ctx.proxy = reg_proxy''',
1))

# J) CLI threads cap
cli.append((
'''    threads = max(1, min(args.threads, 10))
    if reg.get_clash_pool().get("enable"):
        threads = 1
        print("[*] clash_proxy_pool 已启用：强制单线程轮换节点", flush=True)''',
'''    threads = max(1, min(args.threads, 10))
    pool = reg.get_clash_pool()
    if pool.get("enable"):
        if pool.get("pool_mode"):
            max_pool = len(pool.get("pool_endpoints") or [])
            if max_pool and threads > max_pool:
                threads = max_pool
                print(f"[*] clash 池模式：并发 {threads} 超过池容量 {max_pool}，已封顶为 {max_pool}", flush=True)
            print("[*] clash_proxy_pool 池模式已启用：每 worker 独占容器（同源）", flush=True)
        else:
            threads = 1
            print("[*] clash_proxy_pool 单例模式：强制单线程轮换节点", flush=True)''',
1))

apply(C, cli)

# ---------------- config.json ----------------
d = json.load(open(CFG, "r", encoding="utf-8"))
cp = d.setdefault("clash_proxy_pool", {})
cp["pool_mode"] = True
cp["pool_endpoints"] = [
    "http://127.0.0.1:41001",
    "http://127.0.0.1:41002",
    "http://127.0.0.1:41003",
    "http://127.0.0.1:41004",
    "http://127.0.0.1:41005",
]
json.dump(d, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("config.json patched: pool_mode + pool_endpoints")
print("ALL DONE")
