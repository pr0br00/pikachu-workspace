#!/bin/bash
# Contrarian-Hybrid System Startup Script

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🎯 Starting Contrarian-Hybrid Signal System"
echo "Time: $(date)"
echo "Directory: $PWD"

# Copy to VPS
echo "📤 Deploying to VPS..."
sshpass -p 'iJ8#VKp%o,f=DMHb' scp contrarian_engine.py root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp contrarian_config.json root@45.77.66.201:/home/botuser/contrarian-system/
sshpass -p 'iJ8#VKp%o,f=DMHb' scp evclaw_integration.py root@45.77.66.201:/home/botuser/contrarian-system/

# Set permissions
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
cd /home/botuser/contrarian-system && 
chown -R botuser:botuser . && 
chmod +x *.py
"

echo "✅ Files deployed to VPS"

# Start in tmux session
echo "🚀 Starting Contrarian-Hybrid Bot in tmux..."
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "
su - botuser -c '
cd /home/botuser/contrarian-system &&
tmux new-session -d -s contrarian-hybrid \"cd /home/botuser/EVClaw && python3 /home/botuser/contrarian-system/evclaw_integration.py\"
'
"

echo "🎯 Contrarian-Hybrid System started!"
echo "📊 Monitor: ssh root@45.77.66.201 'su - botuser -c \"tmux attach -t contrarian-hybrid\"'"
echo "📈 Logs: ssh root@45.77.66.201 'tail -f /home/botuser/contrarian-system/bot.log'"

# Show status
echo ""
echo "🔍 Current EVClaw sessions:"
sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 "su - botuser -c 'tmux list-sessions | grep -E \"(evclaw|contrarian)\"'"

echo ""
echo "⚡ Contrarian-Hybrid System is LIVE!"