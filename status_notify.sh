#!/bin/bash
# 每 30 分钟查询状态并推送微信群：bash /opt/grok_reg-protocol_cpa/status_notify.sh
# 用途：替代「在群里发 /status 看注册了多少个」（群机器人无法收消息，故用定时任务触发推送）
set -u

PROJ=/opt/grok_reg-protocol_cpa
LOGDIR=$PROJ/logs
LAST=$LOGDIR/last_run.json
CPA_DIR=/root/CLIProxyAPI/auths
HASH=$LOGDIR/.status_hash
ALWAYS_PUSH=false   # true=每轮必推(可能刷屏); false=空闲且无变化则跳过(推荐)

notify() { python3 "$PROJ/notify.py" "$1" >/dev/null 2>&1 || true; }

# 是否正在注册
RUNNING=false
if pgrep -f "register_cli.py" >/dev/null 2>&1; then RUNNING=true; fi

# 本定时任务累计注册成功数（来自各日日志的统计行）
TOTAL=$(grep -hE '=== 完成:' "$LOGDIR"/register_*.log 2>/dev/null \
        | grep -oE '注册成功 [0-9]+' | grep -oE '[0-9]+' \
        | awk '{s+=$1} END{print s+0}')

# 已注册账号总数（CPA 导出文件，实时）
CPA_COUNT=$(ls "$CPA_DIR" 2>/dev/null | grep -cE '\.json$' || echo 0)

# 最近一次运行信息
if [ -f "$LAST" ]; then
  LAST_INFO=$(python3 -c "
import json
d=json.load(open('$LAST'))
print('开始 %s / 结束 %s / exit %s' % (d.get('start'), d.get('end'), d.get('exit')))
print(d.get('stats') or '（无统计行）')
" 2>/dev/null)
else
  LAST_INFO="（无运行记录）"
fi

STATE=$([ "$RUNNING" = true ] && echo "🔄 注册进行中" || echo "空闲")
MSG="$(printf '【Grok注册】状态查询\n状态: %s\n已注册账号总数(CPA文件): %s 个\n本定时任务累计注册成功: %s 个\n最近一次:\n%s' "$STATE" "$CPA_COUNT" "$TOTAL" "$LAST_INFO")"

# 去重：空闲且内容与上次相同则跳过推送（手动跑仍打印）
if [ "$ALWAYS_PUSH" != true ] && [ "$RUNNING" != true ]; then
  NEW=$(printf '%s' "$MSG" | md5sum | awk '{print $1}')
  OLD=$(cat "$HASH" 2>/dev/null || echo "")
  if [ "$NEW" = "$OLD" ]; then
    echo "[skip-nochange] $MSG" >&2
    echo "$MSG"
    exit 0
  fi
  printf '%s' "$NEW" > "$HASH"
fi

echo "$MSG"
notify "$MSG"
