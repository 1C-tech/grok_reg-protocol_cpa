#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Focus on the conductor.go around line 1393 and model registration
go_files = glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True)

print("=== conductor.go auth_unavailable context ===")
fp = "/root/CLIProxyAPI/sdk/cliproxy/auth/conductor.go"
with open(fp, encoding='utf-8', errors='ignore') as fh:
    lines = fh.read().split("\n")
# Show lines 1370-1420
for i in range(1370, min(1420, len(lines))):
    print(f"  L{i+1}: {lines[i][:150]}")

# Then look at model/normalizedModels extraction from auth files
print("\n=== Find where normalizedModels is created from auth entries ===")
service_fp = "/root/CLIProxyAPI/sdk/cliproxy/service.go"
with open(service_fp, encoding='utf-8', errors='ignore') as fh:
    lines = fh.read().split("\n")
for i, line in enumerate(lines, 1):
    stripped = line.strip()
    if "normalizedModels" in stripped or "models" == stripped.split(" ")[0]:
        if "function" in line or "func " in line:
            continue
        # Show context around model registration
        if any(kw in stripped for kw in ["function", "normalizedModels", "RegisterClient", "modelList", "getModels"]):
            start = max(0, i-3)
            end = min(len(lines), i+8)
            print(f"\n  L{i}: {stripped[:200]}")
            for j in range(start, end):
                if j != i-1:
                    print(f"    {lines[j][:150]}")
            break

# Also look for where auth files from auth-dir are loaded
print("\n=== Search for auth dir loading and model extraction ===")
for f in go_files:
    if "test" in f or "examples" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        # Find "auth-dir" or "authDir" loading
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if "authDir" in stripped or "auth-dir" in stripped or "auth_dir" in stripped:
                print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {stripped[:150]}")
