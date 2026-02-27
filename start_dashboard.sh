#!/bin/bash
# Start Contrarian-Hybrid Real-Time Dashboard

set -euo pipefail

echo "🎯 STARTING CONTRARIAN-HYBRID DASHBOARD"
echo "======================================="

# Deploy everything to VPS
echo "📤 Deploying dashboard to VPS..."
sshpass -p 'iJ8#VKp%o,f=DMHb' scp dashboard_api.py root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp dashboard.html root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp dashboard_requirements.txt root@45.77.66.201:/home/botuser/contrarian-system/

# Install dependencies and start dashboard
echo "🔧 Installing dependencies and starting dashboard..."
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
cd /home/botuser/contrarian-system &&
chown -R botuser:botuser . &&
chmod +x *.py *.sh &&

# Install dashboard dependencies in EVClaw virtual env
su - botuser -c '
cd /home/botuser/EVClaw &&
source .venv/bin/activate &&
pip install -r /home/botuser/contrarian-system/dashboard_requirements.txt
'
"

# Start dashboard server
echo "🚀 Starting dashboard server..."
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
su - botuser -c '
cd /home/botuser/contrarian-system &&
tmux new-session -d -s contrarian-dashboard \"cd /home/botuser/EVClaw && source .venv/bin/activate && cd /home/botuser/contrarian-system && python3 dashboard_api.py\"
'
"

echo ""
echo "✅ DASHBOARD STARTED!"
echo "📊 Access dashboard: http://45.77.66.201:8001"
echo "📺 Monitor: ssh root@45.77.66.201 'su - botuser -c \"tmux attach -t contrarian-dashboard\"'"
echo ""

# Show all active sessions
echo "🔍 Active tmux sessions:"
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "su - botuser -c 'tmux list-sessions'"

echo ""
echo "⚡ Real-time dashboard is LIVE!"
echo "   - WebSocket updates every 5 seconds"  
echo "   - Shows wallet balance, positions, logs"
echo "   - Performance tracking vs backtest"
echo ""