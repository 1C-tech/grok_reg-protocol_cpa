#!/bin/bash
set -e
cd /opt/grok_reg-protocol_cpa/manager
export PATH=/root/.local/bin:$PATH
exec python3 -m uvicorn main:app --host 127.0.0.1 --port 8080
