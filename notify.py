#!/usr/bin/env python3
# 微信推送钩子：读 /opt/grok_reg-protocol_cpa/notify.json，按 type 推送。
# 支持三种渠道：wecom(企业微信机器人) / serverchan( server酱 ) / pushplus
# 出网优先直连，失败依次回落 7890(mihomo) / 1080(docker socks5)。
# 任何失败都静默（不影响主任务）。
import sys, json
import urllib.request, urllib.parse

MSG = sys.argv[1] if len(sys.argv) > 1 else ""
CONF = "/opt/grok_reg-protocol_cpa/notify.json"


def load_conf():
    try:
        return json.load(open(CONF, encoding="utf-8"))
    except Exception:
        return {}


def post(url, data=None, headers=None, proxy=None):
    headers = headers or {}
    if isinstance(data, dict):
        data = json.dumps(data).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    handlers = []
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    opener = urllib.request.build_opener(*handlers)
    method = "POST" if data is not None else "GET"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        opener.open(req, timeout=15)
        return True
    except Exception as e:
        sys.stderr.write("notify post failed: %s\n" % e)
        return False


def main():
    c = load_conf()
    if not c.get("enabled"):
        return
    t = c.get("type")
    proxies = [None, "http://127.0.0.1:7890", "socks5://127.0.0.1:1080"]
    if t == "wecom":
        wh = c.get("webhook", "")
        if not wh:
            return
        payload = {"msgtype": "markdown", "markdown": {"content": MSG}}
        for p in proxies:
            if post(wh, payload, proxy=p):
                return
    elif t == "serverchan":
        key = c.get("key", "")
        if not key:
            return
        q = urllib.parse.urlencode({"title": "Grok注册任务", "desp": MSG})
        url = "https://sctapi.ftqq.com/%s.send?%s" % (key, q)
        for p in proxies:
            if post(url, data=None, proxy=p):
                return
    elif t == "pushplus":
        token = c.get("token", "")
        if not token:
            return
        payload = {"token": token, "title": "Grok注册任务", "content": MSG}
        for p in proxies:
            if post("https://www.pushplus.plus/send", payload, proxy=p):
                return


if __name__ == "__main__":
    main()
