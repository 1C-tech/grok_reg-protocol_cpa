#!/bin/bash
# 每日 06:00 定时注册 500 个 Grok 免费账号（新增 500）
set -u

PROJ=/opt/grok_reg-protocol_cpa
LOGDIR=$PROJ/logs
mkdir -p "$LOGDIR"
LOG=$LOGDIR/register_$(date +%Y%m%d).log
STATUS=$LOGDIR/status.log
LAST=$LOGDIR/last_run.json

# 发微信（读 notify.json；未启用或非致命失败均不影响注册）
notify() { python3 "$PROJ/notify.py" "$1" >/dev/null 2>&1 || true; }

# 防重叠：上一次还没跑完就跳过，并推一条提醒（避免 6 点无感知）
if pgrep -f "register_cli.py" >/dev/null 2>&1; then
  MSG="【Grok注册】今日任务被跳过 - 上次注册仍在运行（$(date '+%F %T')）"
  echo "[$(date '+%F %T')] SKIP: register_cli.py 仍在运行，本次跳过" | tee -a "$LOG" "$STATUS"
  notify "$MSG"
  exit 0
fi

# 运行环境（宝塔 cron 环境较干净，必须显式设）
export DISPLAY=:99
export PATH=/root/.local/bin:$PATH
cd "$PROJ" || { echo "[$(date '+%F %T')] ERROR: 无法进入 $PROJ" >> "$LOG"; exit 1; }

EXTRA=500
THREADS=2

START=$(date '+%F %T')
echo "[$START] === 开始每日注册 EXTRA=$EXTRA THREADS=$THREADS ===" | tee -a "$LOG" "$STATUS"
notify "【Grok注册】每日任务启动 目标+${EXTRA} 并发${THREADS}"

uv run python -u register_cli.py --extra "$EXTRA" --threads "$THREADS" >> "$LOG" 2>&1
RC=$?

END=$(date '+%F %T')
STATS=$(grep -E '=== 完成:' "$LOG" | tail -1)
echo "[$END] === 结束 (exit=$RC) ===" | tee -a "$LOG" "$STATUS"

# 写结构化状态文件（last_run.json）
{
  echo "{"
  echo "  \"start\": \"$START\","
  echo "  \"end\": \"$END\","
  echo "  \"exit\": $RC,"
  echo "  \"extra\": $EXTRA,"
  echo "  \"threads\": $THREADS,"
  echo "  \"stats\": \"$STATS\""
  echo "}"
} > "$LAST"

notify "$(printf '【Grok注册】任务结束 exit=%s\n%s' "$RC" "$STATS")"

exit $RC
