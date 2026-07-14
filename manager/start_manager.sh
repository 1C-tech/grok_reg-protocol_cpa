#!/bin/bash
cd /opt/grok_reg-protocol_cpa/manager
export PATH=/root/.local/bin:$PATH
exec uv run --no-sync --directory /opt/grok_reg-protocol_cpa/manager uvicorn main:app --host 0.0.0.0 --port 8080 --workers 2
