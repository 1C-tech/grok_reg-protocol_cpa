#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Check auth dirs
print("=== Auth dir: /root/.cli-proxy-api ===")
if os.path.isdir("/root/.cli-proxy-api"):
    for fname in os.listdir("/root/.cli-proxy-api"):
        fp = os.path.join("/root/.cli-proxy-api", fname)
        try:
            with open(fp) as fh:
                d = json.load(fh)
                if "access_token" in d:
                    print(f"  {fname}: type={d.get('type')} email={d.get('email')} base_url={d.get('base_url')}")
                    print(f"    access_token={d.get('access_token','')[:40]}...")
                    print(f"    headers={json.dumps(d.get('headers',{}))[:200]}")
                elif "api-key" in d or "api_key" in d:
                    print(f"  {fname}: api-key entry")
                    print(f"    {json.dumps(d, indent=2)[:300]}")
                else:
                    print(f"  {fname}: {json.dumps(d, indent=2)[:300]}")
        except:
            pass
else:
    print(f"  NOT FOUND")

print("\n=== Auth dir: /root/CLIProxyAPI/auths ===")
if os.path.isdir("/root/CLIProxyAPI/auths"):
    for fname in os.listdir("/root/CLIProxyAPI/auths"):
        fp = os.path.join("/root/CLIProxyAPI/auths", fname)
        try:
            with open(fp) as fh:
                d = json.load(fh)
                if "access_token" in d:
                    print(f"  {fname}: type={d.get('type')} email={d.get('email')} base_url={d.get('base_url')}")
                elif "api-key" in d or "api_key" in d:
                    print(f"  {fname}: api-key entry")
                else:
                    print(f"  {fname}: {json.dumps(d, indent=2)[:300]}")
        except:
            pass

# Check if there's a way to map API keys to auths
# Look at how CLIProxyAPI handles /v1/messages
print("\n=== Test CLIProxyAPI directly ===")
result = subprocess.run([
    "curl", "-s", "-w", "\\nHTTP_CODE:%{http_code}",
    "http://127.0.0.1:8317/v1/messages",
    "-H", "Content-Type: application/json",
    "-H", "x-api-key: BkX6CfhHOzdpIZLgTcdDDjMLmnTI8lyc",
    "-H", "anthropic-version: 2023-06-01",
    "-d", '{"model":"grok-4.5","max_tokens":10,"messages":[{"role":"user","content":"hi"}]}'
], capture_output=True, text=True, timeout=10)
print(result.stdout[:1000])
print("STDERR:", result.stderr[:300] if result.stderr else "")

print("\n=== Check CLIProxyAPI Go source for auth handling ===")
# Find go files that handle auth
go_dirs = glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True)
for f in go_dirs:
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        if "x-api-key" in content or "ANTHROPIC" in content or "apiKey" in content.lower():
            # Find the relevant lines
            for ln, line in enumerate(content.split("\n"), 1):
                if any(kw in line for kw in ["x-api-key", "ANTHROPIC", "apiKey", "api_key", "auth-dir", "authDir", "AuthDir"]):
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:120]}")
