#!/bin/bash
# Launch Contrarian-Hybrid System for LIVE TRADING

set -eo pipefail

echo "🎯 LAUNCHING CONTRARIAN-HYBRID SYSTEM - LIVE TRADING MODE"
echo "⚠️  WARNING: This will trade with REAL MONEY"
echo "💰 Expected balance: ~$200 USDT"
echo ""

# Check if user confirms
read -p "🤔 Are you ready to start LIVE trading? (yes/no): " confirm
if [[ $confirm != "yes" ]]; then
    echo "❌ Aborted by user"
    exit 1
fi

echo ""
echo "🚀 Starting system..."

# Deploy to VPS
echo "📤 Deploying to VPS..."
sshpass -p 'iJ8#VKp%o,f=DMHb' scp contrarian_engine.py root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp position_manager.py root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp evclaw_integration.py root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp contrarian_config.json root@45.77.66.201:/home/botuser/contrarian-system/

# Set permissions
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
cd /home/botuser/contrarian-system && 
chown -R botuser:botuser . && 
chmod +x *.py
"

echo "✅ Files deployed"

# Check wallet balance first
echo "💰 Checking wallet balance..."
BALANCE=$(sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
su - botuser -c 'cd /home/botuser/EVClaw && .venv/bin/python3 -c \"
import os
from executor import Executor
exec_config = dict(line.strip().split(\"=\", 1) for line in open(\".env\") if \"=\" in line and not line.strip().startswith(\"#\"))
os.environ.update(exec_config)
try:
    executor = Executor()
    state = executor.exchange.get_clearinghouse_state()
    balance = float(state[\"marginSummary\"][\"accountValue\"]) 
    print(f\"{balance:.2f}\")
except Exception as e:
    print(f\"ERROR: {e}\")
\"'
")

echo "💰 Current wallet balance: \$$BALANCE USDT"

if (( $(echo "$BALANCE < 50" | bc -l) )); then
    echo "⚠️  WARNING: Balance too low for safe trading. Consider funding more."
    read -p "Continue anyway? (yes/no): " continue_low_balance
    if [[ $continue_low_balance != "yes" ]]; then
        echo "❌ Aborted due to low balance"
        exit 1
    fi
fi

# Start Contrarian-Hybrid system  
echo "🎯 Starting Contrarian-Hybrid Bot..."
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
su - botuser -c '
cd /home/botuser/EVClaw &&
tmux new-session -d -s contrarian-hybrid \"python3 /home/botuser/contrarian-system/evclaw_integration.py\"
'
"

echo ""
echo "🎯 ✅ CONTRARIAN-HYBRID SYSTEM IS LIVE!"
echo ""
echo "📊 Monitor commands:"
echo "   📺 Watch live: ssh root@45.77.66.201 'su - botuser -c \"tmux attach -t contrarian-hybrid\"'"
echo "   📋 Check logs: ssh root@45.77.66.201 'tail -f /home/botuser/contrarian-system/bot.log'"
echo "   📍 Positions DB: ssh root@45.77.66.201 'sqlite3 /home/botuser/contrarian-system/positions.db \"SELECT * FROM positions;\"'"
echo ""
echo "⚠️  LIVE TRADING ACTIVE - Monitor closely!"

# Show current sessions
echo ""
echo "🔍 Active sessions:"
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "su - botuser -c 'tmux list-sessions | grep -E \"(evclaw|contrarian)\"'"

echo ""
echo "⚡ System ready for signals from ai.evplus.ai"