#!/usr/bin/env python3
import os, json, glob, yaml, subprocess

# Read service.go around line 1090-1150 to see model extraction from auth
fp = "/root/CLIProxyAPI/sdk/cliproxy/service.go"
with open(fp, encoding='utf-8', errors='ignore') as fh:
    lines = fh.read().split("\n")
for i in range(1080, min(1200, len(lines))):
    stripped = lines[i].strip()
    if stripped:
        print(f"L{i+1}: {stripped[:180]}")

# Also read model_registry.go to see RegisterClient and GetAvailableModelsByProvider
print("\n\n=== model_registry.go ===")
fp = "/root/CLIProxyAPI/internal/registry/model_registry.go"
with open(fp, encoding='utf-8', errors='ignore') as fh:
    print(fh.read()[:3000])
