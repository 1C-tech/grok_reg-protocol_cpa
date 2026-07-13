#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Check CLIProxyAPI container logs for auth loading errors
result = subprocess.run(["docker", "logs", "cli-proxy-api", "--tail", "200"], capture_output=True, text=True)
out = result.stdout
err = result.stderr
if out:
    # Find lines about auth, xai, loading
    for line in out.split("\n"):
        if any(kw in line.lower() for kw in ["auth", "xai", "grok", "load", "error", "warn", "fail", "no auth"]):
            print(line[:200])
print("\n=== STDERR ===")
if err:
    for line in err.split("\n"):
        if any(kw in line.lower() for kw in ["auth", "xai", "grok", "load", "error", "warn", "fail"]):
            print(line[:200])

# Check one xai auth file
with open("/root/CLIProxyAPI/auths/xai-tmpbbixcgzflrf@ikunai.cyou.json") as f:
    d = json.load(f)
print(f"\n=== xai auth file ===")
print(json.dumps(d, indent=2))

# Check a codex auth file for comparison  
with open("/root/CLIProxyAPI/auths/pefng840@huhube.dpdns.org.json") as f:
    d2 = json.load(f)
print(f"\n=== codex auth file ===")
print(json.dumps(d2, indent=2))

# Check if there's any reload mechanism
print("\n=== Check hotload mechanism in Go source ===")
go_files = []
for f in glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True):
    go_files.append(f)
for f in go_files:
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        if "hotload" in content.lower() or "fsnotify" in content.lower() or "inotify" in content.lower():
            for ln, line in enumerate(content.split("\n"), 1):
                if "hotload" in line.lower() or "fsnotify" in line or "inotify" in line:
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:120]}")

# Also print a few more lines around key auth handling
print(f"\n=== Auth provider logic ===")
for f in go_files:
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        if "auth_unavailable" in content or "no auth available" in content:
            for ln, line in enumerate(content.split("\n"), 1):
                if "auth_unavailable" in line or "no auth" in line:
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:150]}")
