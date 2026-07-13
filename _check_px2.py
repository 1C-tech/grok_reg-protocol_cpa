#!/usr/bin/env python3
import os, json, glob
import yaml

# Read the English README for integration details
with open("/root/CLIProxyAPI/README.md") as f:
    text = f.read()
lines = text.split("\n")

# Find sections about auth, claude, anthropic, routes
in_section = False
section_lines = []
for i, l in enumerate(lines):
    lower = l.lower()
    if l.startswith("## ") and any(kw in lower for kw in ["config", "usage", "auth", "deploy", "route", "anthropic", "claude", "setup"]):
        in_section = True
        section_lines = [l]
        continue
    if l.startswith("## ") and in_section:
        in_section = False
        print("\n".join(section_lines))
        print("===")
    if in_section:
        section_lines.append(l)
if in_section:
    print("\n".join(section_lines))

print("\n\n=== Search for key terms ===")
for kw in ["anthropic", "claude", "v1/messages", "auth-dir", "oauth", "bearer", "token", "mapping"]:
    for i, l in enumerate(lines):
        if kw in l.lower():
            start = max(0, i-1)
            end = min(len(lines), i+3)
            ctx = "\n".join(lines[start:end])
            print(f"--- [{kw}] L{i} ---\n{ctx}\n")
            break

# Check if CLIProxyAPI is running in docker and check logs
import subprocess
result = subprocess.run(["docker", "ps", "--format", "{{.Names}} {{.Status}} {{.Ports}}"], capture_output=True, text=True)
print(f"\n=== Docker containers ===")
print(result.stdout)

# Check grok2api container
result = subprocess.run(["docker", "logs", "cli-proxy-api", "--tail", "50"], capture_output=True, text=True)
out = result.stdout
err_out = result.stderr
if out:
    print(f"\n=== CLIProxyAPI logs (stdout) ===\n{out[-2000:]}")
if err_out:
    print(f"\n=== CLIProxyAPI logs (stderr) ===\n{err_out[-2000:]}")
