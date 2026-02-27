#!/usr/bin/env python3
"""
Contrarian-Hybrid System Monitor
Real-time monitoring script for all system components
"""

import subprocess
import time
import json
import os
from datetime import datetime

class ContrarianMonitor:
    """Monitor all system components"""
    
    def __init__(self):
        self.vps_host = "45.77.66.201"
        self.vps_pass = "iJ8#VKp%o,f=DMHb"
        
    def run_vps_command(self, command):
        """Execute command on VPS"""
        try:
            full_command = f"sshpass -p '{self.vps_pass}' ssh root@{self.vps_host} \"{command}\""
            result = subprocess.run(full_command, shell=True, capture_output=True, text=True, timeout=15)
            return result.stdout.strip(), result.returncode
        except subprocess.TimeoutExpired:
            return "TIMEOUT", 1
        except Exception as e:
            return f"ERROR: {e}", 1
    
    def check_wallet_balance(self):
        """Check wallet balance"""
        print("💰 WALLET BALANCE:")
        print("-" * 40)
        
        output, code = self.run_vps_command(
            "su - botuser -c 'cd /home/botuser/EVClaw && .venv/bin/python3 cli.py positions 2>/dev/null'"
        )
        
        if code == 0:
            if "No open positions" in output:
                print("   ✅ EVClaw connected - No open positions")
            else:
                print(f"   ✅ EVClaw data: {output[:100]}...")
        else:
            print(f"   ❌ EVClaw CLI failed: {output}")
        
        # Check via wallet_checker
        output, code = self.run_vps_command(
            "su - botuser -c 'cd /home/botuser/contrarian-system && python3 wallet_checker.py 2>/dev/null'"
        )
        
        if code == 0:
            try:
                wallet_data = json.loads(output)
                balance = wallet_data.get('balance', 0)
                address = wallet_data.get('address', 'Unknown')[:20] + "..."
                status = wallet_data.get('status', 'unknown')
                print(f"   💵 Balance: ${balance:.2f} USDT")
                print(f"   🔑 Address: {address}")
                print(f"   📡 Status: {status}")
            except json.JSONDecodeError:
                print(f"   ❌ Wallet data parse error: {output}")
        else:
            print(f"   ❌ Wallet checker failed")
    
    def check_positions(self):
        """Check open positions"""
        print("\n📍 POSITIONS:")
        print("-" * 40)
        
        output, code = self.run_vps_command(
            "su - botuser -c 'cd /home/botuser/contrarian-system && python3 monitor_positions.py 2>/dev/null'"
        )
        
        if code == 0:
            # Show only summary lines
            lines = output.split('\n')
            for line in lines:
                if any(keyword in line for keyword in ['Total trades:', 'Win rate:', 'Total PnL:', 'Open positions:', 'OPEN POSITIONS:', 'No open positions', 'No closed positions']):
                    print(f"   {line}")
        else:
            print(f"   ❌ Position check failed")
    
    def check_system_status(self):
        """Check system processes"""
        print("\n⚙️  SYSTEM STATUS:")
        print("-" * 40)
        
        # Check tmux sessions
        output, code = self.run_vps_command(
            "su - botuser -c 'tmux list-sessions 2>/dev/null | grep -E \"(contrarian|evclaw)\"'"
        )
        
        if code == 0:
            sessions = output.split('\n')
            contrarian_active = any('contrarian' in s for s in sessions)
            evclaw_count = len([s for s in sessions if 'evclaw' in s])
            
            print(f"   🎯 Contrarian System: {'✅ ACTIVE' if contrarian_active else '❌ INACTIVE'}")
            print(f"   ⚙️  EVClaw Components: {evclaw_count} running")
            
            for session in sessions[:8]:  # Show first 8 sessions
                if session.strip():
                    name = session.split(':')[0]
                    print(f"      • {name}")
        else:
            print(f"   ❌ Tmux check failed")
        
        # Check dashboard
        output, code = self.run_vps_command("ps aux | grep 'python3 quick_dashboard.py' | grep -v grep")
        dashboard_running = code == 0 and output
        print(f"   📊 Dashboard: {'✅ RUNNING' if dashboard_running else '❌ STOPPED'}")
        
        if dashboard_running:
            print(f"   🌐 URL: http://45.77.66.201:8001")
    
    def check_recent_activity(self):
        """Check recent logs"""
        print("\n📋 RECENT ACTIVITY:")
        print("-" * 40)
        
        # Check contrarian system logs
        output, code = self.run_vps_command(
            "su - botuser -c 'cd /home/botuser/contrarian-system && tail -5 bot.log 2>/dev/null'"
        )
        
        if code == 0 and output:
            print("   📝 Recent contrarian logs:")
            for line in output.split('\n')[-3:]:
                if line.strip():
                    timestamp = line[:19] if len(line) > 19 else line
                    print(f"      {timestamp}")
        else:
            print("   📝 No contrarian logs yet")
        
        # Check EVClaw live-monitor
        output, code = self.run_vps_command(
            "su - botuser -c 'tmux capture-pane -t evclaw-live-monitor -p 2>/dev/null | tail -3'"
        )
        
        if code == 0 and output:
            print("   🔍 EVClaw monitor:")
            for line in output.split('\n')[-2:]:
                if line.strip():
                    print(f"      {line[:60]}...")
    
    def run_full_check(self):
        """Run complete system check"""
        print(f"⚡ CONTRARIAN-HYBRID SYSTEM STATUS")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
        try:
            self.check_wallet_balance()
            self.check_positions()
            self.check_system_status()
            self.check_recent_activity()
            
            print("\n" + "=" * 50)
            print("✅ System check completed")
            
        except KeyboardInterrupt:
            print("\n🛑 Check interrupted")
        except Exception as e:
            print(f"\n❌ Check failed: {e}")
    
    def run_continuous(self, interval=60):
        """Run continuous monitoring"""
        print(f"🚀 Starting continuous monitoring (every {interval}s)")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                self.run_full_check()
                print(f"\n⏰ Next check in {interval} seconds...\n")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped")

if __name__ == "__main__":
    import sys
    
    monitor = ContrarianMonitor()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        monitor.run_continuous()
    else:
        monitor.run_full_check()