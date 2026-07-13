#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

go_files = glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True)

# Focus on: access/config_access, internal/access, providers
print("=== Access provider files ===")
for f in sorted(go_files):
    if "access" in f.lower() or "provider" in f.lower() or "auth" in f.lower():
        if "examples" not in f and "plugin" not in f:
            print(f)
            with open(f, encoding='utf-8', errors='ignore') as fh:
                content = fh.read()
                # Print functions
                for ln, line in enumerate(content.split("\n"), 1):
                    stripped = line.strip()
                    if stripped.startswith("func ") and ("Load" in stripped or "load" in stripped or "GetAuth" in stripped or "getAuth" in stripped or "Match" in stripped or "match" in stripped):
                        print(f"  L{ln}: {stripped[:120]}")
            print()

print("\n=== Search for auth JSON file loading ===")
for f in go_files:
    if "examples" in f or "plugin" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if ("json.Decode" in stripped or "json.Unmarshal" in stripped or ".json" in stripped or "ReadFile" in stripped) and ("auth" in stripped.lower() or "Auth" in stripped):
                print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {stripped[:150]}")

print("\n=== Model registry / client registration ===")
for f in go_files:
    if "examples" in f or "plugin" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        for ln, line in enumerate(content.split("\n"), 1):
            if "RegisterClient" in line:
                print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {line.strip()[:150]}")

print("\n=== Read config_access/provider.go ===")
provider_file = "/root/CLIProxyAPI/internal/access/config_access/provider.go"
if os.path.exists(provider_file):
    with open(provider_file, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if stripped and not stripped.startswith("//") and not stripped.startswith("package") and not stripped.startswith("import"):
                print(f"  L{ln}: {stripped[:130]}")
