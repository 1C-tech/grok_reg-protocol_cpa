#!/usr/bin/env python3
import os, json, glob, yaml

# Read CLIProxyAPI README_CN.md for integration docs
readme_cn = "/root/CLIProxyAPI/README_CN.md"
with open(readme_cn) as f:
    text = f.read()
# Find relevant sections about Claude Code and integration
lines = text.split("\n")
for i, l in enumerate(lines):
    if any(kw in l.lower() for kw in ["claude", "switch", "openai", "兼容", "配置", "endpoint", "base_url", "接入"]):
        start = max(0,i-1)
        end = min(len(lines), i+6)
        print("\n".join(lines[start:end]))
        print("---")
