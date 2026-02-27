# ⚡ Contrarian-Hybrid Signal System

**AI-Powered Cryptocurrency Trading System with Contrarian Strategy**

[![Status](https://img.shields.io/badge/Status-Production%20Ready-green)](http://45.77.66.201:8003)
[![Python](https://img.shields.io/badge/Python-3.9+-blue)](https://python.org)
[![Win Rate](https://img.shields.io/badge/Backtested%20Win%20Rate-78.4%25-brightgreen)](docs/CONTRARIAN_HYBRID_TECHNICAL_SPEC.md)
[![Profit Factor](https://img.shields.io/badge/Profit%20Factor-13.9x-gold)](docs/CONTRARIAN_HYBRID_TECHNICAL_SPEC.md)

## 🎯 Overview

The Contrarian-Hybrid Signal System is an autonomous cryptocurrency trading system that applies a contrarian approach to AI-generated signals from EVPlus.AI. Instead of blindly following AI recommendations, the system leverages statistical analysis showing that AI LONG signals fail ~79% of the time, while high-confidence SHORT signals succeed ~80% of the time.

**Live Dashboard**: [http://45.77.66.201:8003](http://45.77.66.201:8003)

## 📊 Core Trading Strategy

### The 5 Trading Rules

| Rule | Trigger | Action | Hold Time | Win Rate |
|------|---------|--------|-----------|----------|
| **Rule 1** | AI suggests LONG (R/R < 0.65) | Open SHORT (Fade) | 30 min | 79% |
| **Rule 2** | AI suggests SHORT (Conf ≥ 50%) | Open SHORT (Follow) | 60 min | 80% |
| **Rule 3** | AI suggests SHORT (Conf < 50%) | SKIP | - | - |
| **Rule 4** | AI suggests LONG (R/R ≥ 0.65) | SKIP | - | - |
| **Rule 5** | BTC/FOGO LONG signals | SKIP (Never fade) | - | - |

### Position Sizing
- **FADE_LONG**: 1.0x base size
- **STANDARD_SHORT**: 1.0x base size
- **HIGH_CONVICTION**: 2.0x base size (Conf ≥50% + R/R ≥2.0)
- **MAXIMUM_CONVICTION**: 3.0x base size (Conf ≥70% + R/R ≥2.0)

## ⏰ Time Management

**Fast Timer System** (Updated Feb 27, 2026):
- **FADE_LONG**: 30 minutes (quick reversals)
- **STANDARD_SHORT**: 60 minutes (trend following)
- **HIGH_CONVICTION**: 60 minutes
- **MAX_CONVICTION**: 60 minutes
- **Auto-check**: Every 3 minutes

## 🏗️ Architecture

```
EVPlus.AI Signals → Contrarian Engine → Position Manager → SQLite DB
                                            ↓
Dashboard ← HTTP API ← Watchdog ← Main Trading Loop
```

### Core Components
- **contrarian_stable.py**: Main trading engine
- **contrarian_watchdog.sh**: Process supervision & auto-restart
- **stable_dashboard.py**: Real-time monitoring interface
- **stable_positions.db**: SQLite database for position tracking

## 🚀 Features

### ✅ Trading Features
- **5-Rule Contrarian Strategy**: Based on statistical analysis
- **Fast Time Limits**: 30-60 minute position holds
- **Risk Management**: 1.5% risk per trade, max 5 positions
- **Auto-Closure**: Positions automatically close on expiry
- **Position Sizing**: Dynamic sizing based on conviction level

### ✅ System Features  
- **Auto-Restart**: Watchdog ensures 99%+ uptime
- **Real-Time Dashboard**: Live monitoring and control
- **Minimal Dependencies**: Stable, lightweight system
- **Low Resource Usage**: 0.4% memory usage
- **SQLite Database**: Reliable position and PnL tracking

### ✅ Monitoring Features
- **Live Dashboard**: System status and performance metrics
- **Portfolio Tracking**: Real-time PnL and win rate
- **Health Monitoring**: Process supervision and alerts
- **API Endpoints**: JSON endpoints for status and metrics

## 📈 Performance

### Backtesting Results
- **Dataset**: 367 EVPlus.AI signals
- **Win Rate**: 78.4%
- **Profit Factor**: 13.9x
- **Strategy**: Contrarian-Hybrid approach
- **Risk-Adjusted**: 1.5% risk per trade

### Live System Performance
- **Memory Usage**: ~0.4% of 4GB RAM
- **CPU Usage**: ~0.1% of 2 cores  
- **Response Time**: <100ms dashboard
- **Uptime**: >99% with auto-restart

## 🛠️ Installation

### Prerequisites
- Python 3.9+
- SQLite3
- Linux/Ubuntu VPS
- 4GB+ RAM recommended

### Quick Setup
```bash
# Clone repository
git clone https://github.com/your-repo/contrarian-hybrid-system.git
cd contrarian-hybrid-system

# Configure settings
cp contrarian_config.example.json contrarian_config.json
# Edit configuration as needed

# Start system
chmod +x contrarian_watchdog.sh
./contrarian_watchdog.sh start

# Check status
./contrarian_watchdog.sh status

# Access dashboard
# Open http://your-server-ip:8003
```

## ⚙️ Configuration

### Basic Configuration (`contrarian_config.json`)
```json
{
  "risk_management": {
    "risk_per_trade_pct": 1.5,
    "max_positions": 5,
    "max_daily_loss_pct": 5.0
  },
  "execution": {
    "dry_run_mode": false,
    "min_trade_size_usd": 10.0,
    "max_trade_size_usd": 50.0,
    "portfolio_size_usd": 200.0
  },
  "time_management": {
    "default_hold_minutes": 30,
    "fade_long_hold_minutes": 30,
    "short_hold_minutes": 60,
    "max_conviction_hold_minutes": 60
  }
}
```

## 📊 Dashboard

The system includes a real-time web dashboard accessible at port 8003:

### Features
- **System Status**: Process status, uptime, memory usage
- **Portfolio Metrics**: Total trades, win rate, PnL, open positions
- **Trading Rules**: Visual display of active rules
- **Controls**: Manual system restart capability
- **Auto-Refresh**: Updates every 10 seconds

### API Endpoints
- `GET /api/status` - System status JSON
- `GET /api/portfolio` - Portfolio metrics JSON
- `GET /health` - Health check

## 🛡️ Risk Management

### Position Limits
- **Max Simultaneous**: 5 positions
- **Position Size**: $10-50 per trade
- **Risk per Trade**: 1.5% of account
- **Daily Loss Limit**: 5% of account

### Time Limits
- **FADE_LONG**: 30 minutes max hold
- **SHORT positions**: 60 minutes max hold
- **Force Close**: Automatic closure on expiry
- **Overnight Risk**: Minimal due to short holds

## 🔧 Operations

### System Control
```bash
# Start/stop/restart system
./contrarian_watchdog.sh {start|stop|restart|status|health}

# Monitor resources  
./resource_monitor.sh trend

# Check logs
tail -f stable.log

# Test time management
python3 time_patch.py
```

### Health Monitoring
- **Watchdog**: Checks every 2 minutes
- **Auto-Restart**: On process failures
- **Memory Alerts**: At 85% usage
- **Log Rotation**: Automatic cleanup

## 📚 Documentation

- **[Technical Specification](docs/CONTRARIAN_HYBRID_TECHNICAL_SPEC.md)**: Complete technical documentation
- **[Time Management](docs/time_settings_summary.md)**: Time-based position management
- **[Configuration Guide](docs/configuration.md)**: Detailed configuration options
- **[API Reference](docs/api.md)**: Dashboard API documentation

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- **Live Dashboard**: [http://45.77.66.201:8003](http://45.77.66.201:8003)
- **Signal Source**: [EVPlus.AI](https://ai.evplus.ai/)
- **Discord Community**: [OpenClaw Discord](https://discord.com/invite/clawd)

## ⚠️ Disclaimer

This software is for educational and research purposes. Cryptocurrency trading involves significant risk. Past performance does not guarantee future results. Use at your own risk and never invest more than you can afford to lose.

---

**Created by**: ПроБро (@Pr0br0) with AI Assistant Пикачу ⚡  
**Status**: 🟢 Production Ready  
**Version**: 1.0  
**Last Updated**: February 27, 2026