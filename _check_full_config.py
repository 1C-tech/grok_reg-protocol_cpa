#!/usr/bin/env python3
import json, subprocess

# Full config.yaml
with open("/root/CLIProxyAPI/config.yaml") as f:
    import yaml
    d = yaml.safe_load(f)

# Print full config
print("=== Full config.yaml ===")
print(json.dumps(d, indent=2, ensure_ascii=False))
