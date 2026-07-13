#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Search for model registration / client registration for xai
print("=== Search RegisterClient with xai/models ===")
go_files = glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True)
for f in go_files:
    if "examples" in f or "test" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if "RegisterClient" in stripped or "GlobalModelRegistry" in stripped or "RegisterModels" in stripped:
                print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {stripped[:180]}")

# Also find auth_unavailable to trace the error
print("\n=== Search auth_unavailable ===")
for f in go_files:
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        if "auth_unavailable" in content:
            for ln, line in enumerate(content.split("\n"), 1):
                if "auth_unavailable" in line or "no auth available" in line:
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:200]}")

# Check how auth files from auth-dir are loaded into providers
print("\n=== Search for watcher/auth loading ===")
watcher_dir = "/root/CLIProxyAPI/internal/watcher"
for f in glob.glob(f"{watcher_dir}/**/*.go", recursive=True):
    if "_test" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        # Find struct definitions and key logic
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if any(kw in stripped for kw in ["type ", "func (", "Provider", "provider", "AuthEntry", "authEntry"]):
                if not stripped.startswith("//"):
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {stripped[:150]}")
