#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Read the full Provider interface and manager
for fname in ["manager.go", "registry.go"]:
    fp = f"/root/CLIProxyAPI/sdk/access/{fname}"
    print(f"\n=== {fname} ===")
    with open(fp, encoding='utf-8', errors='ignore') as fh:
        print(fh.read())

# Read the full reconcile.go
print("\n=== reconcile.go (full) ===")
with open("/root/CLIProxyAPI/internal/access/reconcile.go", encoding='utf-8', errors='ignore') as fh:
    print(fh.read())

# Read config_access/provider.go to understand auth header handling
print("\n=== config_access/provider.go (full) ===")
with open("/root/CLIProxyAPI/internal/access/config_access/provider.go", encoding='utf-8', errors='ignore') as fh:
    print(fh.read())
