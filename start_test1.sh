#!/bin/bash
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/root/.local/bin:$PATH
export DISPLAY=:99
cd /opt/grok_reg-protocol_cpa
mkdir -p logs
nohup uv run python -u register_cli.py --extra 1 --threads 1 > logs/test_run2.log 2>&1 &
echo "STARTED pid $!"
sleep 4
echo "--- pgrep ---"
pgrep -af "register_cli.py" || echo "NOT RUNNING"
echo "--- log head ---"
tail -n 15 logs/test_run2.log 2>/dev/null
