#!/usr/bin/env python3
import os, json, glob

# Check ccswitch
for loc in ["/root", "/opt", "/etc", "/home"]:
    for f in glob.glob(f"{loc}/**/*ccswitch*", recursive=True) + glob.glob(f"{loc}/**/*switch*", recursive=True):
        if os.path.isfile(f) and os.path.getsize(f) < 50000:
            print(f"=== {f} ===")
            with open(f) as fh:
                print(fh.read()[:500])
            print()

# Check CLIProxyAPI config
pxconfigs = glob.glob("/root/CLIProxyAPI/*.yaml") + glob.glob("/root/CLIProxyAPI/*.yml") + glob.glob("/root/CLIProxyAPI/.env*")
for f in pxconfigs:
    print(f"=== {f} ===")
    with open(f) as fh:
        print(fh.read()[:1000])
    print()

# Check auths dir
auths = glob.glob("/root/CLIProxyAPI/auths/*.json")
print(f"\nAuths dir: {len(auths)} files")
if auths:
    with open(auths[0]) as f:
        print("Sample:", json.dumps({k:v for k,v in json.load(f).items() if k != "access_token" and k != "id_token"}, indent=2)[:500])

# Check docker compose
for f in glob.glob("/root/CLIProxyAPI/docker-compose*"):
    print(f"\n=== {f} ===")
    with open(f) as fh:
        print(fh.read()[:1000])
