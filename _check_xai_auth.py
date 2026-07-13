#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Read the xai auth files 
xai_dir = "/root/CLIProxyAPI/internal/auth/xai"
for fname in sorted(os.listdir(xai_dir)):
    fp = os.path.join(xai_dir, fname)
    with open(fp, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        lines = content.split("\n")
        print(f"\n=== {fname} ({len(lines)} lines) ===")
        # Show structs, interfaces, and key functions
        in_func = False
        for ln, line in enumerate(lines, 1):
            stripped = line.strip()
            if any(stripped.startswith(x) for x in ["type ", "func ", "const ", "var "]):
                print(f"  L{ln}: {stripped[:130]}")
            elif "AuthFile" in stripped or "authFile" in stripped or "xaiAuth" in stripped:
                print(f"  L{ln}: {stripped[:130]}")

# Read access reconcile.go  
print("\n\n=== reconcile.go ===")
fp = "/root/CLIProxyAPI/internal/access/reconcile.go"
if os.path.exists(fp):
    with open(fp, encoding='utf-8', errors='ignore') as fh:
        for ln, line in enumerate(fh, 1):
            stripped = line.strip()
            if stripped and not stripped.startswith("//") and not stripped.startswith("package") and not stripped.startswith("import"):
                if any(kw in stripped for kw in ["authDir", "auth-dir", "load", "reconcile", "AuthEntry", "authEntry", "xai", "type", "map"]):
                    print(f"  L{ln}: {stripped[:150]}")

print("\n\n=== sdk/access files ===")
sdk_dir = "/root/CLIProxyAPI/sdk/access"
for fname in sorted(os.listdir(sdk_dir)):
    fp = os.path.join(sdk_dir, fname)
    with open(fp, encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
        lines = content.split("\n")
        for ln, line in enumerate(lines, 1):
            stripped = line.strip()
            if any(kw in stripped for kw in ["type Auth", "type Provider", "func Load", "func Reconcile", "authDir", "models", "Register"]):
                if not stripped.startswith("//"):
                    print(f"  {fname}:L{ln}: {stripped[:150]}")
