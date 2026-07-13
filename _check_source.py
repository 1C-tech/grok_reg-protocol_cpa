#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Check Go source for model matching logic
go_files = []
for f in glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True):
    go_files.append(f)

print("=== Searching for model/provider matching logic ===")
for kw in ["provider", "getProvider", "getAuth", "matchModel", "modelMatch", "findAuth", "routing", "xai", "authEntry"]:
    for f in go_files:
        with open(f, encoding='utf-8', errors='ignore') as fh:
            content = fh.read()
            if kw.lower() in content.lower():
                for ln, line in enumerate(content.split("\n"), 1):
                    if kw.lower() in line.lower() and not line.strip().startswith("//") and not line.strip().startswith("*"):
                        print(f"  [{kw}] {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:150]}")

print("\n=== Check xai specific handling ===")
for f in go_files:
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        if '"xai"' in content.lower() or '"xai"' in content or "'xai'" in content:
            for ln, line in enumerate(content.split("\n"), 1):
                if 'xai' in line.lower():
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:150]}")

print("\n=== Check auth file loading directory ===")
for f in go_files:
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        if "authDir" in content or "auth-dir" in content or "auth_dir" in content:
            for ln, line in enumerate(content.split("\n"), 1):
                if "authDir" in line or "auth-dir" in line or "auth_dir" in line:
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:150]}")
