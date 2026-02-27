#!/bin/bash
# Contrarian-Hybrid Watchdog - Auto-restart system

set -euo pipefail

SCRIPT_DIR="/home/botuser/contrarian-system"
LOG_FILE="$SCRIPT_DIR/watchdog.log"
PID_FILE="$SCRIPT_DIR/contrarian.pid"
PYTHON_SCRIPT="$SCRIPT_DIR/contrarian_stable.py"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

is_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            rm -f "$PID_FILE"
            return 1
        fi
    fi
    return 1
}

start_contrarian() {
    if is_running; then
        log "✅ Contrarian system already running (PID: $(cat $PID_FILE))"
        return 0
    fi
    
    log "🚀 Starting Contrarian-Hybrid system..."
    cd "$SCRIPT_DIR"
    
    # Kill any orphaned processes
    pkill -f "python3.*contrarian_stable.py" 2>/dev/null || true
    sleep 2
    
    # Start new process
    nohup python3 "$PYTHON_SCRIPT" > contrarian_output.log 2>&1 &
    local new_pid=$!
    echo "$new_pid" > "$PID_FILE"
    
    sleep 3
    
    if is_running; then
        log "✅ Contrarian system started successfully (PID: $new_pid)"
        return 0
    else
        log "❌ Failed to start contrarian system"
        return 1
    fi
}

stop_contrarian() {
    if is_running; then
        local pid=$(cat "$PID_FILE")
        log "🛑 Stopping contrarian system (PID: $pid)..."
        kill "$pid" 2>/dev/null || true
        sleep 5
        
        # Force kill if still running
        if ps -p "$pid" > /dev/null 2>&1; then
            kill -9 "$pid" 2>/dev/null || true
        fi
        
        rm -f "$PID_FILE"
        log "✅ Contrarian system stopped"
    else
        log "⚪ Contrarian system not running"
    fi
}

restart_contrarian() {
    log "🔄 Restarting contrarian system..."
    stop_contrarian
    sleep 3
    start_contrarian
}

check_health() {
    if ! is_running; then
        log "❌ Contrarian system is not running"
        return 1
    fi
    
    local pid=$(cat "$PID_FILE")
    local log_file="$SCRIPT_DIR/contrarian_output.log"
    
    # Check if log file has recent activity (within 5 minutes)
    if [ -f "$log_file" ]; then
        local last_log_time=$(stat -c %Y "$log_file" 2>/dev/null || echo 0)
        local current_time=$(date +%s)
        local age=$((current_time - last_log_time))
        
        if [ $age -gt 300 ]; then  # 5 minutes
            log "⚠️  No recent activity in log file (${age}s old)"
            return 1
        fi
    fi
    
    # Check process memory usage
    local mem_usage=$(ps -p "$pid" -o %mem --no-headers 2>/dev/null | tr -d ' ' || echo "0")
    if (( $(echo "$mem_usage > 50.0" | bc -l) )); then
        log "⚠️  High memory usage: ${mem_usage}%"
    fi
    
    log "✅ Health check passed (PID: $pid, MEM: ${mem_usage}%)"
    return 0
}

watchdog_loop() {
    log "🔄 Starting Contrarian-Hybrid Watchdog"
    log "📍 Script: $PYTHON_SCRIPT"
    log "📋 Log: $LOG_FILE"
    
    while true; do
        if check_health; then
            log "💓 System healthy"
        else
            log "🚨 System unhealthy - restarting..."
            restart_contrarian
        fi
        
        # Wait 2 minutes before next check
        sleep 120
    done
}

show_status() {
    echo "🎯 CONTRARIAN-HYBRID STATUS"
    echo "=========================="
    
    if is_running; then
        local pid=$(cat "$PID_FILE")
        echo "✅ Status: RUNNING (PID: $pid)"
        
        local mem_usage=$(ps -p "$pid" -o %mem --no-headers 2>/dev/null | tr -d ' ' || echo "0")
        local cpu_usage=$(ps -p "$pid" -o %cpu --no-headers 2>/dev/null | tr -d ' ' || echo "0")
        echo "📊 Memory: ${mem_usage}%, CPU: ${cpu_usage}%"
        
        local uptime=$(ps -p "$pid" -o etime --no-headers 2>/dev/null | tr -d ' ' || echo "unknown")
        echo "⏱️  Uptime: $uptime"
        
        if [ -f "$SCRIPT_DIR/stable.log" ]; then
            echo ""
            echo "📋 Recent activity:"
            tail -3 "$SCRIPT_DIR/stable.log" 2>/dev/null | sed 's/^/   /'
        fi
    else
        echo "❌ Status: STOPPED"
    fi
    
    echo ""
    echo "💾 Portfolio status:"
    if [ -f "$SCRIPT_DIR/stable_positions.db" ]; then
        local db_size=$(ls -lh "$SCRIPT_DIR/stable_positions.db" | awk '{print $5}')
        echo "   Database: $db_size"
    else
        echo "   Database: Not created yet"
    fi
}

case "${1:-status}" in
    start)
        start_contrarian
        ;;
    stop)
        stop_contrarian
        ;;
    restart)
        restart_contrarian
        ;;
    status)
        show_status
        ;;
    watchdog)
        watchdog_loop
        ;;
    health)
        if check_health; then
            echo "✅ System is healthy"
            exit 0
        else
            echo "❌ System is unhealthy"
            exit 1
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|watchdog|health}"
        exit 1
        ;;
esac