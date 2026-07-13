#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Read full README for Claude Code integration section
with open("/root/CLIProxyAPI/README_CN.md") as f:
    text = f.read()

# Find "Claude Code" or "claude" sections
lines = text.split("\n")
for i, l in enumerate(lines):
    if "claude" in l.lower() or "Claude" in l:
        start = max(0, i-1)
        end = min(len(lines), i+15)
        print(f"--- L{i} ---")
        print("\n".join(lines[start:end]))
        print()

print("\n\n=== Check CLIProxyAPI actual routes/handlers ===")
# Check if there's a compiled binary, routes source
for f in glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True):
    with open(f) as fh:
        content = fh.read()
        if "anthropic" in content.lower() or "claude" in content.lower() or "messages" in content.lower() or "v1/messages" in content.lower():
            print(f"\n{f}:")
            # Show key lines
            for ln, line in enumerate(content.split("\n"), 1):
                if any(kw in line.lower() for kw in ["anthropic", "claude", "v1/messages", "messages", "auth-dir", "x-api-key"]):
                    print(f"  L{ln}: {line.strip()[:120]}")

# Check auth dirs - what's in each
print("\n\n=== Auth dirs ===")
auth_dirs = ["/root/.cli-proxy-api", "/root/CLIProxyAPI/auths"]
for d in auth_dirs:
    if os.path.isdir(d):
        files = os.listdir(d)
        print(f"{d}: {len(files)} files")
        for fname in files[:5]:
            fp = os.path.join(d, fname)
            try:
                with open(fp) as fh:
                    d2 = json.load(fh)
                    if "access_token" in d2:
                        print(f"  {fname}: access_token=..., base_url={d2.get('base_url')}, email={d2.get('email')}")
                    else:
                        print(f"  {fname}: {json.dumps(d2, indent=2)[:200]}")
            except:
                print(f"  {fname}: <non-json>")
    else:
        print(f"{d}: NOT FOUND")

# Check grok2api config to see what models it exposes
print("\n\n=== grok2api info ===")
result = subprocess.run(["curl", "-s", "http://127.0.0.1:8002/v1/models", "-H", "Authorization: Bearer 123456"], capture_output=True, text=True, timeout=5)
if result.stdout:
    try:
        d = json.loads(result.stdout)
        print(json.dumps(d, indent=2, ensure_ascii=False)[:1000])
    except:
        print(result.stdout[:1000])
else:
    print("No response from grok2api")
    print("stderr:", result.stderr[:300])
