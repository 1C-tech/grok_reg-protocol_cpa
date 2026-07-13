#!/usr/bin/env python3
import os, json, glob, yaml

# Check all yaml configs
for f in ["/root/CLIProxyAPI/config.yaml", "/root/CLIProxyAPI/config.yml"]:
    if os.path.exists(f):
        print(f"=== {f} ===")
        with open(f) as fh:
            if f.endswith(".yaml") or f.endswith(".yml"):
                try:
                    d = yaml.safe_load(fh)
                    print(json.dumps(d, indent=2, ensure_ascii=False)[:2000])
                except:
                    fh.seek(0)
                    print(fh.read()[:2000])
            else:
                print(fh.read()[:2000])

# Check docker-compose
for f in glob.glob("/root/CLIProxyAPI/docker-compose*"):
    print(f"\n=== {f} ===")
    with open(f) as fh:
        if "docker-compose" in f:
            try:
                d = yaml.safe_load(fh)
                print(json.dumps(d, indent=2, ensure_ascii=False)[:2000])
            except:
                fh.seek(0)
                print(fh.read()[:2000])

# Check if CLIProxyAPI is running and what port
import subprocess
result = subprocess.run(["ss", "-tlnp"], capture_output=True, text=True)
print(f"\n=== Listening ports ===")
print(result.stdout)

# Check if process running
result = subprocess.run(["ps", "aux"], capture_output=True, text=True)
for line in result.stdout.split("\n"):
    if any(k in line.lower() for k in ["cli-proxy", "cliproxy"]):
        print(f"\n=== Process ===")
        print(line)

# Check env file
for f in ["/root/CLIProxyAPI/.env", "/root/CLIProxyAPI/.env.example"]:
    if os.path.exists(f):
        print(f"\n=== {f} ===")
        with open(f) as fh:
            print(fh.read()[:1000])
