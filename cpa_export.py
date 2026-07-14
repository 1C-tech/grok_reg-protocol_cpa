"""Register-machine hook: mint CPA xai auth after successful registration.

OIDC package lives at ./cpa_xai (bundled with this project).
Optional override: config `api_reverse_tools` / env `API_REVERSE_TOOLS`
points at a directory that *contains* the `cpa_xai` package.

CPA pushing strategies (in order of priority):
1. API push (cpa_api_push_url + cpa_api_push_token) → POST /v0/management/auth-files
2. File copy (cpa_copy_to_hotload + cpa_hotload_dir) → legacy fs hotload
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any, Callable

_REG_DIR = Path(__file__).resolve().parent
_DEFAULT_OUT = _REG_DIR / "cpa_auths"
_DEFAULT_CPA = Path("")  # empty = do not assume a machine-local CPA path


def _ensure_cpa_xai_on_path(tools_dir: str | Path | None = None) -> Path:
    """Put the parent of `cpa_xai` on sys.path. Default: this project root."""
    if tools_dir:
        tools = Path(tools_dir).expanduser().resolve()
    else:
        env = (os.environ.get("API_REVERSE_TOOLS") or "").strip()
        tools = Path(env).expanduser().resolve() if env else _REG_DIR
    # If user pointed at .../cpa_xai itself, use its parent
    if tools.name == "cpa_xai" and (tools / "__init__.py").is_file():
        tools = tools.parent
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    return tools


def _normalize_cpa_auth_files_url(api_url: str) -> str:
    """Normalize a CPA base URL to the full auth-files management endpoint.

    Accepts:
      http://host:8317
      http://host:8317/v0/management
      http://host:8317/v0/management/auth-files
    Returns the full /v0/management/auth-files path.
    """
    normalized = (api_url or "").strip().rstrip("/")
    lower = normalized.lower()
    if not normalized:
        return ""
    if lower.endswith("/auth-files"):
        return normalized
    if lower.endswith("/v0/management") or lower.endswith("/management"):
        return f"{normalized}/auth-files"
    if lower.endswith("/v0"):
        return f"{normalized}/management/auth-files"
    return f"{normalized}/v0/management/auth-files"


def _api_push_to_cliproxy(
    token_data: dict,
    api_url: str,
    api_token: str,
    filename: str | None = None,
    log: Callable[[str], None] = print,
) -> bool:
    """Push CPA auth file to CLIProxyAPI via Management API POST /auth-files.

    Tries multipart upload first; falls back to raw JSON upload for
    servers that reject multipart (404/405/415).

    Reference: openai-cpa project core_engine.upload_to_cpa_integrated()
    """
    upload_url = _normalize_cpa_auth_files_url(api_url)
    if not upload_url:
        log("[cpa] api push skipped: empty api_url")
        return False

    fname = filename or f"{token_data.get('email', 'unknown')}.json"
    file_content = json.dumps(token_data, ensure_ascii=False, indent=2).encode("utf-8")

    try:
        from curl_cffi import CurlMime
        from curl_cffi import requests as cffi_requests

        mime = CurlMime()
        mime.addpart(
            name="file",
            data=file_content,
            filename=fname,
            content_type="application/json",
        )
        resp = cffi_requests.post(
            upload_url,
            multipart=mime,
            headers={"Authorization": f"Bearer {api_token}"},
            timeout=30,
            impersonate="chrome",
        )
        if resp.status_code in (200, 201):
            log(f"[cpa] api push OK -> {upload_url} ({fname})")
            return True

        # Fallback: raw JSON upload for servers that don't support multipart
        if resp.status_code in (404, 405, 415):
            raw_url = f"{upload_url}?name={urllib.parse.quote(fname)}"
            fb = cffi_requests.post(
                raw_url,
                data=file_content,
                headers={
                    "Authorization": f"Bearer {api_token}",
                    "Content-Type": "application/json",
                },
                timeout=30,
                impersonate="chrome",
            )
            if fb.status_code in (200, 201):
                log(f"[cpa] api push OK (raw fallback) -> {raw_url}")
                return True
            resp = fb

        log(f"[cpa] api push failed: HTTP {resp.status_code} {resp.text[:200]}")
        return False
    except Exception as e:
        log(f"[cpa] api push exception: {e}")
        return False


def export_cookies_from_page(page: Any) -> list[dict]:
    """Best-effort export of cookies from a DrissionPage tab/browser."""
    if page is None:
        return []
    cookies = None
    for getter in (
        lambda: page.cookies(all_domains=True, all_info=True),
        lambda: page.cookies(all_domains=True),
        lambda: page.cookies(),
    ):
        try:
            cookies = getter()
            if cookies:
                break
        except TypeError:
            continue
        except Exception:
            continue
    if not cookies:
        try:
            browser = getattr(page, "browser", None)
            if browser is not None:
                cookies = browser.cookies()
        except Exception:
            cookies = None
    if isinstance(cookies, list):
        return [c for c in cookies if isinstance(c, dict)]
    return []


def export_cpa_xai_for_account(
    email: str,
    password: str,
    *,
    page: Any | None = None,
    cookies: Any | None = None,
    sso: str | None = None,
    config: dict | None = None,
    log_callback: Callable[[str], None] | None = None,
    reg_proxy: str | None = None,
    reg_node: str | None = None,
) -> dict:
    """Mint OIDC + write xai-<email>.json under register cpa_auths (and optional CPA auth-dir)."""
    cfg = config or {}
    log = log_callback or (lambda m: print(m, flush=True))

    if not cfg.get("cpa_export_enabled", True):
        log("[cpa] export disabled")
        return {"ok": False, "skipped": True, "reason": "disabled"}

    tools_dir = cfg.get("api_reverse_tools") or cfg.get("cpa_xai_parent") or None
    _ensure_cpa_xai_on_path(tools_dir)

    try:
        from cpa_xai import mint_and_export  # type: ignore
    except Exception as e:  # noqa: BLE001
        log(f"[cpa] import cpa_xai failed: {e}")
        return {"ok": False, "error": f"import: {e}"}

    out_dir = Path(cfg.get("cpa_auth_dir") or _DEFAULT_OUT).expanduser()
    if not out_dir.is_absolute():
        out_dir = (_REG_DIR / out_dir).resolve()

    hotload_raw = (cfg.get("cpa_hotload_dir") or "").strip()
    cpa_dir = Path(hotload_raw).expanduser() if hotload_raw else None
    if cpa_dir and not cpa_dir.is_absolute():
        cpa_dir = (_REG_DIR / cpa_dir).resolve()

    # Priority: reg_proxy (same-source egress as registration) > cpa_proxy > proxy > env.
    # reg_proxy is captured at registration time so the mint uses the identical IP.
    # Exception: if reg_proxy is a local SOCKS5 forwarder (b2proxy local_forwarder mode,
    # socks5://127.0.0.1:<port>), curl_cffi's protocol mint frequently fails with TLS
    # resets through the forwarder -> HTTP CONVERT chain. Fall through to the HTTP proxy.
    proxy = (reg_proxy or "").strip()
    if proxy.startswith("socks5://127.0.0.1"):
        proxy = (cfg.get("cpa_proxy") or cfg.get("proxy") or "").strip()
    else:
        proxy = proxy or (cfg.get("cpa_proxy") or cfg.get("proxy") or "").strip()
    if not proxy:
        proxy = (
            os.environ.get("https_proxy")
            or os.environ.get("HTTPS_PROXY")
            or os.environ.get("http_proxy")
            or ""
        ).strip()
    # Default headed: headless is frequently Cloudflare-blocked on accounts.x.ai
    headless = bool(cfg.get("cpa_headless", False))
    probe = bool(cfg.get("cpa_probe_after_write", True))
    probe_chat = bool(cfg.get("cpa_probe_chat", False))
    timeout = float(cfg.get("cpa_mint_timeout_sec", 240))
    base_url = cfg.get("cpa_base_url") or "https://cli-chat-proxy.grok.com/v1"
    force_standalone = bool(cfg.get("cpa_force_standalone", True))
    cookie_inject = bool(cfg.get("cpa_mint_cookie_inject", True))
    reuse_browser = bool(cfg.get("cpa_mint_browser_reuse", True))
    recycle_every = int(cfg.get("cpa_mint_browser_recycle_every", 15) or 0)
    # Protocol (pure HTTP SSO device flow) first; browser only on failure.
    prefer_protocol = bool(cfg.get("cpa_prefer_protocol", True))
    protocol_only = bool(cfg.get("cpa_protocol_only", False))
    protocol_poll_timeout = float(cfg.get("cpa_protocol_poll_timeout_sec", 90) or 90)

    # cookies: explicit arg > page export > none
    use_cookies = cookies
    if use_cookies is None and cookie_inject and page is not None:
        use_cookies = export_cookies_from_page(page)
    if not cookie_inject:
        use_cookies = None
    else:
        # Always attach SSO cookie clones — register cookies alone often miss accounts.x.ai host
        sso_val = (sso or "").strip()
        if not sso_val and isinstance(use_cookies, list):
            for c in use_cookies:
                if isinstance(c, dict) and c.get("name") in ("sso", "sso-rw") and c.get("value"):
                    sso_val = str(c.get("value"))
                    break
        if sso_val:
            base = list(use_cookies) if isinstance(use_cookies, list) else []
            for name in ("sso", "sso-rw"):
                for dom in (".x.ai", "accounts.x.ai", ".accounts.x.ai", "auth.x.ai", "grok.com", ".grok.com"):
                    base.append({
                        "name": name,
                        "value": sso_val,
                        "domain": dom,
                        "path": "/",
                        "secure": True,
                        "httpOnly": True,
                    })
            use_cookies = base

    sso_val = (sso or "").strip()
    if not sso_val and isinstance(use_cookies, list):
        for c in use_cookies:
            if isinstance(c, dict) and c.get("name") in ("sso", "sso-rw") and c.get("value"):
                sso_val = str(c.get("value"))
                break

    out_dir.mkdir(parents=True, exist_ok=True)
    log(
        f"[cpa] mint OIDC for {email} -> {out_dir} proxy={proxy or '(none)'} "
        f"cookies={len(use_cookies) if isinstance(use_cookies, list) else (1 if use_cookies else 0)} "
        f"reuse={reuse_browser} protocol={prefer_protocol}"
        f"{' only' if protocol_only else ''} sso={'yes' if sso_val else 'no'}"
    )

    def _log(msg: str) -> None:
        log(f"[cpa] {msg}")

    result = mint_and_export(
        email=email,
        password=password,
        auth_dir=out_dir,
        page=None if force_standalone else page,
        proxy=proxy or None,
        headless=headless,
        base_url=base_url,
        probe=probe,
        probe_chat=probe_chat,
        browser_timeout_sec=timeout,
        force_standalone=force_standalone,
        cookies=use_cookies,
        sso=sso_val or None,
        reuse_browser=reuse_browser,
        recycle_every=recycle_every,
        prefer_protocol=prefer_protocol,
        protocol_only=protocol_only,
        protocol_poll_timeout_sec=protocol_poll_timeout,
        log=_log,
    )
    if result.get("mint_method"):
        log(f"[cpa] mint_method={result.get('mint_method')}")

    # By default, a failed post-write probe is only a warning: the CPA auth file
    # has already been minted and written. Set cpa_probe_required=true to make
    # missing /models grok-4.5 fail the export.
    if (
        not result.get("ok")
        and result.get("path")
        and str(result.get("error") or "").startswith("token ok but grok-4.5 not listed")
        and not cfg.get("cpa_probe_required", False)
    ):
        result["ok"] = True
        result["probe_warning"] = result.pop("error", "probe failed")
        log(f"[cpa] probe warning ignored (file already written): {result.get('probe_warning')}")

    # ── CPA push strategy ──────────────────────────────────────────────
    # Priority: API push > file hotload (legacy)
    api_push_url = (cfg.get("cpa_api_push_url") or "").strip()
    api_push_token = (cfg.get("cpa_api_push_token") or "").strip()
    api_push_enabled = bool(api_push_url and api_push_token)

    if result.get("ok") and result.get("path") and api_push_enabled:
        # Strategy 1: API push to CLIProxyAPI Management API
        try:
            src = Path(result["path"])
            data = json.loads(src.read_text(encoding="utf-8"))
            ok = _api_push_to_cliproxy(
                data,
                api_url=api_push_url,
                api_token=api_push_token,
                filename=src.name,
                log=log,
            )
            result["cpa_api_push"] = "ok" if ok else "failed"
            if ok:
                log(f"[cpa] api push succeeded for {src.name}")
            else:
                log(f"[cpa] api push failed for {src.name}")
        except Exception as e:  # noqa: BLE001
            log(f"[cpa] api push exception: {e}")
            result["cpa_api_push_error"] = str(e)

    elif result.get("ok") and result.get("path") and cfg.get("cpa_copy_to_hotload", False) and cpa_dir:
        # Strategy 2: legacy file-copy hotload (fallback)
        try:
            cpa_dir.mkdir(parents=True, exist_ok=True)
            src = Path(result["path"])
            dst = cpa_dir / src.name
            shutil.copy2(src, dst)
            os.chmod(dst, 0o600)
            result["cpa_path"] = str(dst)
            log(f"[cpa] hotload copy -> {dst}")
        except Exception as e:  # noqa: BLE001
            log(f"[cpa] hotload copy failed: {e}")
            result["cpa_copy_error"] = str(e)

    # failure log under register dir
    if not result.get("ok"):
        fail_path = out_dir / "cpa_auth_failed.txt"
        with open(fail_path, "a", encoding="utf-8") as f:
            f.write(f"{email}----{result.get('error') or 'unknown'}----{int(time.time())}\n")
        if cfg.get("cpa_mint_required", False):
            raise RuntimeError(f"CPA mint required but failed: {result.get('error')}")

    return result
