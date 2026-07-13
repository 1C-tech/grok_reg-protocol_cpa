#!/usr/bin/env python3
import os
os.chdir("/opt/grok_reg-protocol_cpa")
import glob

# Find all mint-related files
for f in sorted(glob.glob("**/*.py", recursive=True)):
    with open(f) as fh:
        c = fh.read()
        if "protocol" in c.lower() and ("mint" in c.lower() or "curl" in c.lower()):
            print(f"=== {f} ===")
            # Show lines with protocol/curl/ssl/verify
            for i, line in enumerate(c.split("\n"), 1):
                l = line.lower()
                if any(kw in l for kw in ["protocol", "curl", "ssl", "verify", "mint", "insecure"]):
                    print(f"  L{i}: {line.strip()[:200]}")
            print()
