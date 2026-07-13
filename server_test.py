#!/usr/bin/env python3
import json, subprocess, os

# Read one xai auth
with open('/root/CLIProxyAPI/auths/xai-tmpbbixcgzflrf@ikunai.cyou.json') as f:
    a = json.load(f)

token = a['access_token']
headers = a.get('headers', {})
base_url = a['base_url']

print(f"base_url: {base_url}")
print(f"token: {token[:40]}...")

# 1) Test /messages endpoint (Anthropic format)
print("\n=== POST /messages ===")
curl = ['curl', '-s', '-w', '\nHTTP_CODE:%{http_code}',
    base_url + '/messages',
    '-H', 'Content-Type: application/json',
    '-H', 'anthropic-version: 2023-06-01',
    '-H', f'Authorization: Bearer {token}',
]
for k, v in headers.items():
    curl.extend(['-H', f'{k}: {v}'])
curl.extend(['-d', json.dumps({"model":"grok-4.5","max_tokens":10,"messages":[{"role":"user","content":"hi"}]})])

result = subprocess.run(curl, capture_output=True, text=True, timeout=30)
print(result.stdout[:2000])
if result.stderr:
    errs = [l for l in result.stderr.split('\n') if 'error' in l.lower()]
    if errs: print("STDERR (errors):", errs[:3])

# 2) Test /chat/completions (OpenAI format)
print("\n=== POST /chat/completions ===")
curl2 = ['curl', '-s', '-w', '\nHTTP_CODE:%{http_code}',
    base_url + '/chat/completions',
    '-H', 'Content-Type: application/json',
    '-H', f'Authorization: Bearer {token}',
]
for k, v in headers.items():
    curl2.extend(['-H', f'{k}: {v}'])
curl2.extend(['-d', json.dumps({"model":"grok-4.5","max_tokens":10,"messages":[{"role":"user","content":"hi"}]})])

result2 = subprocess.run(curl2, capture_output=True, text=True, timeout=30)
print(result2.stdout[:2000])
