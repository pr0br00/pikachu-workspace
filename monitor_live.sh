#!/bin/bash
# Live monitoring commands for Contrarian-Hybrid

echo "🎯 CONTRARIAN-HYBRID LIVE MONITORING"
echo "===================================="
echo ""

echo "📺 Watch live trading (tmux):"
echo "ssh root@45.77.66.201"
echo "su - botuser"
echo "tmux attach -t contrarian-hybrid"
echo ""

echo "📊 System status check:"
echo "python3 final_status.py"
echo ""

echo "📍 Position monitoring:"
echo "sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 'su - botuser -c \"python3 /home/botuser/contrarian-system/monitor_positions.py\"'"
echo ""

echo "📋 Recent logs:"
echo "sshpass -p 'iJ8#VKp%o,f=DMHb' ssh root@45.77.66.201 'su - botuser -c \"tail -20 /home/botuser/contrarian-system/bot.log\"'"
echo ""

echo "🌐 Dashboard (via VPS):"
echo "curl http://45.77.66.201:8001/api/data | jq"
echo ""

echo "⚡ All systems operational. Happy trading!"