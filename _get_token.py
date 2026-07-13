import json

with open('/root/CLIProxyAPI/auths/xai-tmpbbixcgzflrf@ikunai.cyou.json') as f:
    auth = json.load(f)
token = auth['access_token']
print(f'TOKEN:{token}')
