#!/usr/bin/env python3
import os, json
os.chdir("/opt/grok_reg-protocol_cpa")

# Check one CPA json
import glob
files = glob.glob("cpa_auths/*.json")
if files:
    with open(files[0]) as f:
        d = json.load(f)
    print("=== CPA JSON sample ===")
    for k, v in d.items():
        if k in ("access_token", "id_token", "refresh_token"):
            print(f"  {k}: {str(v)[:40]}...")
        elif isinstance(v, dict):
            print(f"  {k}: {json.dumps(v)[:100]}")
        else:
            print(f"  {k}: {v}")

# Check if there's any ccswitch config
for f in glob.glob("*switch*") + glob.glob("**/*switch*", recursive=True):
    print(f"\nSwitch file: {f}")
    with open(f) as fh:
        print(fh.read()[:500])

# Check config for any relevant sections
with open("config.json") as f:
    cfg = json.load(f)
print("\n=== Config keys ===")
for k in sorted(cfg.keys()):
    v = cfg[k]
    if isinstance(v, str) and len(v) > 60:
        print(f"  {k}: {v[:60]}...")
    else:
        print(f"  {k}: {v}")

# Check CLIProxyAPI
px = "/root/CLIProxyAPI"
if os.path.isdir(px):
    print(f"\n=== CLIProxyAPI ===")
    for f in os.listdir(px):
        fp = os.path.join(px, f)
        if os.path.isfile(fp):
            with open(fp) as fh:
                print(f"  {f}: {fh.read()[:200]}")
        else:
            print(f"  {f}/")
