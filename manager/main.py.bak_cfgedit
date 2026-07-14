import os
import re
import json
import glob
import secrets
import hmac
import hashlib
import subprocess
from datetime import datetime, date

from fastapi import FastAPI, Request, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = "/opt/grok_reg-protocol_cpa"
MANAGER = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(MANAGER, "frontend", "dist")
LOGS = os.path.join(ROOT, "logs")
ACCOUNTS = os.path.join(ROOT, "accounts_cli.txt")
CPA = os.path.join(ROOT, "cpa_auths")
CONFIG = os.path.join(ROOT, "config.json")
NOTIFY = os.path.join(ROOT, "notify.json")
LAST = os.path.join(LOGS, "last_run.json")
CPA_HOTLOAD = "/root/CLIProxyAPI/auths"

# ---- 简单口令登录：常量比较 + httpOnly cookie ----
ADMIN_PASS = os.environ.get("GROK_ADMIN_PASS")
_ap = os.path.join(MANAGER, ".adminpass")
if not ADMIN_PASS:
    if os.path.exists(_ap):
        ADMIN_PASS = open(_ap).read().strip()
    else:
        ADMIN_PASS = secrets.token_hex(12)
        with open(_ap, "w") as f:
            f.write(ADMIN_PASS)
        os.chmod(_ap, 0o600)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- helpers ----------
def safe_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def is_running():
    try:
        out = subprocess.run(["pgrep", "-f", "register_cli.py"], capture_output=True, text=True).stdout
        return bool(out.strip())
    except Exception:
        return False


def mask_email(e):
    if not e or "@" not in e:
        return e
    local, domain = e.split("@", 1)
    if len(local) > 3:
        return local[:3] + "***@" + domain
    return "***@" + domain


SENSITIVE = ("password", "secret", "token", "key", "authorization", "client_secret", "api_key", "apikey", "refresh", "access")


def _redact_value(k, v):
    if isinstance(k, str) and any(s in k.lower() for s in SENSITIVE):
        return "***redacted***"
    # 代理可能含 user:pass@host
    if isinstance(k, str) and "proxy" in k.lower() and isinstance(v, str) and "@" in v:
        return re.sub(r"//[^@/]+@".replace("/", r"\/"), "//***@", v)
    if isinstance(v, dict):
        return {kk: _redact_value(kk, vv) for kk, vv in v.items()}
    if isinstance(v, list):
        return [_redact_value(k, x) for x in v]
    return v


def redact_config(obj):
    if not isinstance(obj, dict):
        return obj
    out = {}
    for k, v in obj.items():
        if isinstance(k, str) and (k.startswith("//") or k.startswith("#")):
            continue  # 注释键
        out[k] = _redact_value(k, v)
    return out


def parse_register_counts():
    """从 logs/register_*.log 的 '=== 完成:' 行统计 注册成功 N。"""
    total = 0
    today = 0
    today_file = os.path.join(LOGS, "register_%s.log" % date.today().strftime("%Y%m%d"))
    pat = re.compile(r"注册成功\s+(\d+)")
    files = sorted(glob.glob(os.path.join(LOGS, "register_*.log")))
    for p in files:
        try:
            txt = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for line in txt.splitlines():
            if "=== 完成:" in line:
                m = pat.search(line)
                if m:
                    n = int(m.group(1))
                    total += n
                    if p == today_file:
                        today += n
    return today, total


def count_files(d, ext=".json"):
    if not os.path.isdir(d):
        return 0
    return len([x for x in glob.glob(os.path.join(d, "*" + ext))])


def _make_sid():
    # 无状态会话：cookie 值由 admin 密码经 HMAC 派生，任意 worker 都能本地校验，
    # 不再依赖进程内存中的 SESSIONS 集合（--workers N 时登录与后续请求可能落到不同 worker）。
    return hmac.new(b"grok_mgr_session", ADMIN_PASS.encode("utf-8"), hashlib.sha256).hexdigest()


def require_auth(request: Request):
    tok = request.cookies.get("sid")
    if not tok or not secrets.compare_digest(tok, _make_sid()):
        raise HTTPException(401, "unauthorized")
    return True


# ---------- auth ----------
class LoginReq(BaseModel):
    password: str


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/me")
def me(request: Request):
    try:
        require_auth(request)
        return {"authed": True}
    except HTTPException:
        return {"authed": False}


@app.post("/api/login")
def login(req: LoginReq, response: Response):
    if not secrets.compare_digest(req.password, ADMIN_PASS):
        raise HTTPException(401, "unauthorized")
    response.set_cookie("sid", _make_sid(), httponly=True, samesite="lax", path="/")
    return {"ok": True}


@app.post("/api/logout")
def logout(request: Request, response: Response):
    response.delete_cookie("sid")
    return {"ok": True}


# ---------- data ----------
@app.get("/api/overview")
def overview(request: Request):
    require_auth(request)
    today, total = parse_register_counts()
    last = safe_json(LAST, {})
    notify = safe_json(NOTIFY, {})
    cron_raw = ""
    try:
        cron_raw = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    except Exception:
        pass
    return {
        "running": is_running(),
        "registered_today": today,
        "registered_total": total,
        "accounts_total": sum(1 for _ in open(ACCOUNTS, errors="ignore")) if os.path.exists(ACCOUNTS) else 0,
        "cpa_local": count_files(CPA),
        "cpa_hotload": count_files(CPA_HOTLOAD),
        "last_run": {
            "start": last.get("start"),
            "end": last.get("end"),
            "exit": last.get("exit"),
            "stats": last.get("stats"),
        },
        "wechat_enabled": bool(notify.get("enabled")),
        "cron_next": "每日 06:00" if "register_daily" in cron_raw else "（未配置每日任务）",
    }


@app.get("/api/accounts")
def accounts(request: Request):
    require_auth(request)
    if not os.path.exists(ACCOUNTS):
        return []
    out = []
    with open(ACCOUNTS, encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("----")
            email = parts[0] if parts else ""
            alias = parts[3] if len(parts) > 3 else ""
            out.append({"email_masked": mask_email(email), "alias": alias})
    return out


@app.get("/api/cpa")
def cpa(request: Request):
    require_auth(request)
    files = [p for p in glob.glob(os.path.join(CPA, "*.json"))]
    out = []
    for p in files:
        valid = False
        ctype = None
        try:
            d = json.load(open(p, encoding="utf-8"))
            valid = True
            ctype = d.get("type")
        except Exception:
            pass
        out.append({"file": os.path.basename(p), "valid": valid, "type": ctype})
    return out


@app.get("/api/config")
def config(request: Request):
    require_auth(request)
    return redact_config(safe_json(CONFIG, {}))


@app.get("/api/logfiles")
def logfiles(request: Request):
    require_auth(request)
    names = []
    for p in sorted(glob.glob(os.path.join(LOGS, "register_*.log")) + [os.path.join(LOGS, "status.log")]):
        if os.path.exists(p):
            st = os.stat(p)
            names.append({"name": os.path.basename(p), "size": st.st_size, "mtime": st.st_mtime})
    return names


@app.get("/api/logs")
def logs(request: Request, file: str = "status.log", tail: int = 200):
    require_auth(request)
    path = os.path.join(LOGS, os.path.basename(file))
    if not os.path.exists(path):
        return {"lines": [], "file": file}
    with open(path, encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()
    return {"lines": lines[-tail:], "file": file}


@app.get("/api/cron")
def cron(request: Request):
    require_auth(request)
    try:
        raw = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    except Exception:
        raw = ""
    return {"raw": raw}


class CronReq(BaseModel):
    raw: str


@app.put("/api/cron")
def cron_put(request: Request, req: CronReq):
    require_auth(request)
    p = subprocess.run(["crontab", "-"], input=req.raw, capture_output=True, text=True)
    if p.returncode != 0:
        raise HTTPException(400, p.stderr or "crontab failed")
    return {"ok": True}


class RegisterReq(BaseModel):
    extra: int = 5
    threads: int = 2


@app.post("/api/register")
def register(request: Request, req: RegisterReq):
    require_auth(request)
    if is_running():
        raise HTTPException(409, "already running")
    log_path = os.path.join(LOGS, "register_%s.log" % date.today().strftime("%Y%m%d"))
    env = dict(os.environ)
    env["PATH"] = "/root/.local/bin:" + env.get("PATH", "")
    env["DISPLAY"] = ":99"
    # 把子进程输出重定向到当日运行日志（与 register_daily.sh 一致），
    # 供前端“运行日志”页实时跟随查看；否则日志会被丢进 DEVNULL 而看不到任何输出。
    lf = open(log_path, "ab")
    lf.write(
        ("\n[%s] === 手动启动注册 EXTRA=%s THREADS=%s ===\n"
         % (datetime.now().strftime("%F %T"), req.extra, req.threads)).encode("utf-8")
    )
    lf.flush()
    proc = subprocess.Popen(
        ["uv", "run", "python", "-u", "register_cli.py", "--extra", str(req.extra), "--threads", str(req.threads)],
        cwd=ROOT,
        env=env,
        stdout=lf,
        stderr=subprocess.STDOUT,
    )
    try:
        lf.close()
    except Exception:
        pass
    # 记录起始状态，供总览“最近运行”展示
    try:
        with open(LAST, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "start": datetime.now().strftime("%F %T"),
                    "end": "",
                    "exit": None,
                    "extra": req.extra,
                    "threads": req.threads,
                    "stats": "注册进行中…",
                },
                f,
                ensure_ascii=False,
                indent=2,
            )
    except Exception:
        pass
    return {"task": "started", "extra": req.extra, "threads": req.threads}


@app.post("/api/register/stop")
def register_stop(request: Request):
    require_auth(request)
    r = subprocess.run(["pkill", "-f", "register_cli.py"], capture_output=True, text=True)
    return {"ok": True, "stopped": r.returncode == 0}


@app.post("/api/wechat/test")
def wechat_test(request: Request):
    require_auth(request)
    notify = safe_json(NOTIFY, {})
    enabled = bool(notify.get("enabled"))
    try:
        r = subprocess.run(
            ["python3", os.path.join(ROOT, "notify.py"), "【管理界面】微信推送测试"],
            capture_output=True,
            text=True,
            timeout=20,
        )
        return {"enabled": enabled, "ok": enabled and r.returncode == 0, "output": (r.stdout + r.stderr)[-400:]}
    except Exception as e:
        return {"enabled": enabled, "ok": False, "output": str(e)}


# ---------- 静态前端 ----------
if os.path.isdir(DIST):
    app.mount("/", StaticFiles(directory=DIST, html=True), name="spa")
