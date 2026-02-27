#!/bin/bash
# VPS Resource Monitor - track if upgrade needed

LOG_FILE="/home/botuser/contrarian-system/resource_usage.log"

log_resources() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $(free -m | grep 'Mem:' | awk '{print "MEM: " $3 "MB/" $2 "MB (" int($3/$2*100) "%)"}') $(uptime | awk '{print "LOAD: " $10 $11 $12}')" >> "$LOG_FILE"
}

show_trend() {
    echo "📊 RESOURCE USAGE TREND (Last 24h):"
    echo "================================="
    tail -50 "$LOG_FILE" 2>/dev/null | tail -10 || echo "No data yet"
    
    echo ""
    echo "🎯 CONTRARIAN SYSTEM STATUS:"
    /home/botuser/contrarian-system/contrarian_watchdog.sh status | grep -E "(Status|Memory|Uptime)"
    
    # Check if upgrade needed
    MEM_PERCENT=$(free | grep Mem | awk '{printf "%.1f", $3/$2 * 100.0}')
    if (( $(echo "$MEM_PERCENT > 85.0" | bc -l) )); then
        echo "⚠️  WARNING: Memory usage high (${MEM_PERCENT}%) - consider upgrade"
    else
        echo "✅ Memory usage healthy (${MEM_PERCENT}%)"
    fi
}

case "${1:-log}" in
    log)
        log_resources
        ;;
    trend)
        show_trend
        ;;
    *)
        echo "Usage: $0 {log|trend}"
        ;;
esac