#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

go_files = glob.glob("/root/CLIProxyAPI/**/*.go", recursive=True)

# Find where auth.Provider or a.Provider is set from the auth JSON files
print("=== Search for .Provider = assignment in auth loading ===")
for f in go_files:
    if "test" in f or "examples" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if ".Provider =" in stripped or `"Provider"` in stripped:
                if not stripped.startswith("//"):
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {stripped[:180]}")

print("\n=== Search for auth type->provider mapping ===")
for f in go_files:
    if "test" in f or "examples" in f:
        continue
    with open(f, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        for ln, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if `"type":` in stripped or `"type": ` in stripped or `"type":` in stripped:
                # This is JSON-related, not header file
                continue
            if `type == "xai"` in stripped or `"xai"` in stripped.lower():
                if not stripped.startswith("//"):
                    print(f"  {os.path.relpath(f, '/root/CLIProxyAPI')}:{ln}: {stripped[:180]}")
