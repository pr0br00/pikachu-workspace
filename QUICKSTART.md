# 🚀 Quick Start Guide

Get the Contrarian-Hybrid Signal System running in 5 minutes.

## Prerequisites

- Linux VPS with 4GB+ RAM
- Python 3.9+
- SSH access to your server

## 1. Download & Setup

```bash
# Clone the repository
git clone https://github.com/your-repo/contrarian-hybrid-system.git
cd contrarian-hybrid-system

# Copy example configuration
cp examples/contrarian_config.example.json contrarian_config.json

# Make scripts executable
chmod +x contrarian_watchdog.sh
chmod +x *.py
```

## 2. Configure System

Edit `contrarian_config.json` with your settings:

```bash
nano contrarian_config.json
```

Key settings to modify:
- `portfolio_size_usd`: Your account balance
- `dry_run_mode`: Set to `true` for testing, `false` for live trading
- `risk_per_trade_pct`: Risk per trade (default: 1.5%)
- `max_positions`: Maximum simultaneous positions (default: 5)

## 3. Start the System

```bash
# Start the trading system
./contrarian_watchdog.sh start

# Check status
./contrarian_watchdog.sh status

# View logs
tail -f stable.log
```

## 4. Access Dashboard

Open your browser and go to:
```
http://YOUR-SERVER-IP:8003
```

You should see the real-time dashboard with:
- System status
- Portfolio metrics
- Trading rules
- Auto-refresh every 10 seconds

## 5. Monitor Performance

### Check System Health
```bash
# System status
./contrarian_watchdog.sh status

# Resource usage
./resource_monitor.sh trend

# Recent activity
tail -20 stable.log
```

### Dashboard Features
- **System Status**: Process uptime, memory usage
- **Portfolio**: Win rate, total trades, PnL
- **Controls**: Manual restart button
- **Real-time**: Auto-updates every 10 seconds

## 6. Control Commands

```bash
# Start system
./contrarian_watchdog.sh start

# Stop system  
./contrarian_watchdog.sh stop

# Restart system
./contrarian_watchdog.sh restart

# Check health
./contrarian_watchdog.sh health

# View status
./contrarian_watchdog.sh status
```

## 7. Understanding the Strategy

The system implements 5 trading rules:

### ✅ Active Rules
1. **FADE LONG** → Open SHORT when AI suggests LONG (30min hold)
2. **FOLLOW SHORT** → Open SHORT when AI has high confidence (60min hold)
3. **SKIP LOW-CONF SHORT** → Ignore low confidence SHORT signals
4. **SKIP HIGH R/R LONG** → Ignore high reward/risk LONG signals  
5. **NEVER FADE BTC/FOGO** → Never fade LONG on these assets

### Position Sizing
- **Base size**: $10-50 per position
- **Risk**: 1.5% of account per trade
- **Max positions**: 5 simultaneous
- **Hold times**: 30-60 minutes (automatic closure)

## 8. Safety First

### Recommended Settings for Beginners
```json
{
  "risk_management": {
    "risk_per_trade_pct": 1.0,
    "max_positions": 3,
    "max_daily_loss_pct": 3.0
  },
  "execution": {
    "dry_run_mode": true,
    "min_trade_size_usd": 10.0,
    "max_trade_size_usd": 25.0
  }
}
```

### Start with Paper Trading
1. Set `"dry_run_mode": true` in config
2. Run for 1-2 weeks to verify strategy
3. Monitor win rate and performance
4. Only switch to live trading when confident

## 9. Troubleshooting

### System Won't Start
```bash
# Check Python version
python3 --version

# Check permissions
ls -la contrarian_watchdog.sh

# Check logs for errors
tail -20 stable.log
```

### Dashboard Not Loading
```bash
# Check if port 8003 is open
sudo ufw status

# Open port if needed
sudo ufw allow 8003

# Check dashboard process
ps aux | grep stable_dashboard
```

### Low Performance
```bash
# Check system resources
free -h
df -h

# Monitor resource usage
./resource_monitor.sh trend
```

## 10. Next Steps

Once your system is running:

1. **Monitor Performance**: Watch win rate and PnL
2. **Adjust Settings**: Fine-tune risk parameters
3. **Scale Up**: Increase position sizes gradually
4. **Optimize**: Analyze performance and adjust rules

## 📞 Support

- **Live Dashboard**: Monitor at `http://your-ip:8003`
- **Logs**: Check `stable.log` for detailed activity
- **Documentation**: See `docs/` folder for complete specs
- **Issues**: Create GitHub issue for problems

## ⚠️ Important Notes

- **Start Small**: Begin with small position sizes
- **Paper Trade First**: Use dry run mode initially  
- **Monitor Closely**: Watch system performance
- **Risk Management**: Never risk more than you can afford to lose

---

**Total Setup Time**: ~5 minutes  
**Recommended Test Period**: 1-2 weeks in dry run mode  
**Status Check**: Visit dashboard every few hours initially  

🎯 **Goal**: Achieve 70%+ win rate with controlled risk management