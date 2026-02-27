#!/usr/bin/env python3
"""
Contrarian-Hybrid STABLE Standalone System
Minimal dependencies, auto-recovery, self-contained
"""

import os
import sys
import json
import time
import sqlite3
import logging
import subprocess
import signal
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('/home/botuser/contrarian-system/stable.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class Signal:
    """EVPlus.AI signal structure"""
    asset: str
    direction: str
    entry_price: float
    current_price: float
    target: float
    stop: float
    confidence: float
    reward_risk: float
    timestamp: str

@dataclass
class Position:
    """Simple position tracking"""
    id: str
    asset: str
    direction: str  
    entry_price: float
    size_usd: float
    tp_price: float
    sl_price: float
    conviction: str
    multiplier: float
    status: str = "OPEN"
    pnl_usd: float = 0.0
    open_time: str = ""

class StableContrarianEngine:
    """Stable contrarian engine - minimal dependencies"""
    
    NEVER_FADE_LONG = ["BTC", "FOGO"]
    TIER1_SHORT_ASSETS = ["ETH", "SOL", "BTC", "SUI", "ONDO", "CC", "RESOLV"]
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.load_config()
        self.db_path = "/home/botuser/contrarian-system/stable_positions.db"
        self.positions = {}
        self.is_running = False
        self.last_heartbeat = time.time()
        
        self._init_database()
        logger.info("✅ Stable Contrarian Engine initialized")
        
        # Graceful shutdown
        signal.signal(signal.SIGINT, self._shutdown)
        signal.signal(signal.SIGTERM, self._shutdown)
    
    def load_config(self):
        """Load configuration"""
        try:
            with open(self.config_path, 'r') as f:
                self.config = json.load(f)
            logger.info(f"Config loaded from {self.config_path}")
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            self.config = {
                "risk_management": {
                    "risk_per_trade_pct": 1.5,
                    "max_positions": 5,
                    "max_daily_loss_pct": 5.0
                },
                "execution": {
                    "dry_run_mode": False,
                    "min_trade_size_usd": 10.0,
                    "max_trade_size_usd": 50.0
                }
            }
    
    def _init_database(self):
        """Initialize SQLite database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS positions (
                        id TEXT PRIMARY KEY,
                        asset TEXT,
                        direction TEXT,
                        entry_price REAL,
                        size_usd REAL,
                        tp_price REAL,
                        sl_price REAL,
                        conviction TEXT,
                        multiplier REAL,
                        status TEXT DEFAULT 'OPEN',
                        pnl_usd REAL DEFAULT 0.0,
                        open_time TEXT,
                        data TEXT
                    )
                """)
                conn.commit()
            logger.info("✅ Database initialized")
        except Exception as e:
            logger.error(f"Database init failed: {e}")
    
    def process_signal(self, signal: Signal) -> Dict:
        """Process signal using 5 rules"""
        logger.info(f"📊 Processing: {signal.asset} {signal.direction} conf={signal.confidence:.2f} R/R={signal.reward_risk:.2f}")
        
        if signal.direction == "LONG":
            return self._process_long_signal(signal)
        elif signal.direction == "SHORT":
            return self._process_short_signal(signal)
        else:
            return {"action": "SKIP", "reason": f"Unknown direction: {signal.direction}"}
    
    def _process_long_signal(self, signal: Signal) -> Dict:
        """Process LONG signals - Rules 1, 4, 5"""
        
        # RULE 5: Never fade LONG on specific assets
        if signal.asset in self.NEVER_FADE_LONG:
            return {
                "action": "SKIP",
                "reason": f"RULE 5 - {signal.asset} in NEVER_FADE list"
            }
        
        # RULE 4: Skip high R/R LONGs
        if signal.reward_risk >= 0.65:
            return {
                "action": "SKIP", 
                "reason": f"RULE 4 - R/R={signal.reward_risk:.2f} >= 0.65"
            }
        
        # RULE 1: Fade LONG (open SHORT)
        return {
            "action": "OPEN_SHORT",
            "conviction": "FADE_LONG",
            "size_multiplier": 1.0,
            "entry": signal.current_price or signal.entry_price,
            "tp": signal.stop,    # Analyst's SL becomes our TP
            "sl": signal.target,  # Analyst's TP becomes our SL
            "reason": f"RULE 1 - Fade LONG. Historical fade WR: 79%"
        }
    
    def _process_short_signal(self, signal: Signal) -> Dict:
        """Process SHORT signals - Rules 2, 3"""
        
        # RULE 3: Skip low-confidence SHORTs
        if signal.confidence < 0.50:
            return {
                "action": "SKIP",
                "reason": f"RULE 3 - SHORT confidence={signal.confidence:.2f} < 0.50"
            }
        
        # RULE 2: Follow HIGH-confidence SHORT with sizing
        size_multiplier, conviction = self._calculate_short_sizing(signal)
        
        return {
            "action": "OPEN_SHORT",
            "conviction": conviction,
            "size_multiplier": size_multiplier,
            "entry": signal.current_price or signal.entry_price,
            "tp": signal.target,  # Use analyst's TP
            "sl": signal.stop,    # Use analyst's SL
            "reason": f"RULE 2 - Follow SHORT. {conviction} tier"
        }
    
    def _calculate_short_sizing(self, signal: Signal) -> tuple:
        """Calculate position size for SHORT signals"""
        conf = signal.confidence
        rr = signal.reward_risk
        
        if conf >= 0.70 and rr >= 2.0:
            return 3.0, "MAXIMUM_CONVICTION"
        elif conf >= 0.50 and rr >= 2.0:
            return 2.0, "HIGH_CONVICTION"
        elif conf >= 0.70:
            return 1.5, "STRONG"
        else:
            return 1.0, "STANDARD_SHORT"
    
    def execute_decision(self, decision: Dict, signal: Signal) -> bool:
        """Execute trade decision - simplified for stability"""
        if decision["action"] == "SKIP":
            logger.info(f"⏭️  SKIP: {signal.asset} - {decision['reason']}")
            return False
        
        # Position sizing
        base_size = self.config["execution"]["min_trade_size_usd"]
        position_size = base_size * decision["size_multiplier"]
        
        logger.info(f"🎯 TRADE: {decision['action']} {signal.asset}")
        logger.info(f"   Size: ${position_size:.2f} ({decision['size_multiplier']}x)")
        logger.info(f"   Entry: {decision['entry']:.4f}, TP: {decision['tp']:.4f}, SL: {decision['sl']:.4f}")
        logger.info(f"   Reason: {decision['reason']}")
        
        # Create position
        position = Position(
            id=f"{signal.asset}_{int(time.time())}",
            asset=signal.asset,
            direction="SHORT",
            entry_price=decision['entry'],
            size_usd=position_size,
            tp_price=decision['tp'],
            sl_price=decision['sl'],
            conviction=decision['conviction'],
            multiplier=decision['size_multiplier'],
            open_time=datetime.now().isoformat()
        )
        
        # Save to database
        self._save_position(position)
        
        if self.config["execution"]["dry_run_mode"]:
            logger.info("📝 DRY RUN - Position logged but not executed")
        else:
            logger.info("💰 LIVE MODE - Position would be executed via API")
            # TODO: Implement actual execution
        
        return True
    
    def _save_position(self, position: Position):
        """Save position to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO positions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    position.id, position.asset, position.direction,
                    position.entry_price, position.size_usd, position.tp_price,
                    position.sl_price, position.conviction, position.multiplier,
                    position.status, position.pnl_usd, position.open_time,
                    json.dumps(asdict(position))
                ))
                conn.commit()
            logger.info(f"💾 Position saved: {position.id}")
        except Exception as e:
            logger.error(f"Failed to save position: {e}")
    
    def get_portfolio_summary(self) -> Dict:
        """Get portfolio summary"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT COUNT(*) as total,
                           SUM(CASE WHEN pnl_usd > 0 AND status != 'OPEN' THEN 1 ELSE 0 END) as wins,
                           SUM(CASE WHEN status != 'OPEN' THEN pnl_usd ELSE 0 END) as realized_pnl,
                           SUM(CASE WHEN status = 'OPEN' THEN 1 ELSE 0 END) as open_count
                    FROM positions
                """)
                stats = cursor.fetchone()
                
                closed_trades = stats[0] - stats[3]
                win_rate = (stats[1] / closed_trades * 100) if closed_trades > 0 else 0
                
                return {
                    "total_trades": stats[0],
                    "open_positions": stats[3],
                    "win_rate": win_rate,
                    "realized_pnl": stats[2] or 0.0,
                    "closed_trades": closed_trades
                }
        except Exception as e:
            logger.error(f"Portfolio summary failed: {e}")
            return {"error": str(e)}
    
    def run_continuous(self, check_interval: int = 30):
        """Main loop - stable continuous operation"""
        logger.info(f"🚀 Starting Stable Contrarian System (check every {check_interval}s)")
        self.is_running = True
        
        while self.is_running:
            try:
                self.last_heartbeat = time.time()
                
                # Check for new signals (mock for now)
                signals = self._fetch_signals()
                
                if signals:
                    logger.info(f"📊 Processing {len(signals)} signals")
                    for signal_data in signals:
                        signal = self._parse_signal(signal_data)
                        if signal:
                            decision = self.process_signal(signal)
                            self.execute_decision(decision, signal)
                
                # Log status every 10 cycles
                cycle_count = getattr(self, '_cycle_count', 0) + 1
                self._cycle_count = cycle_count
                
                if cycle_count % 10 == 0:
                    summary = self.get_portfolio_summary()
                    logger.info(f"📈 Portfolio: {summary}")
                
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("🛑 Shutdown requested")
                break
            except Exception as e:
                logger.error(f"❌ Error in main loop: {e}")
                time.sleep(60)  # Wait before retry
        
        logger.info("✅ Contrarian system stopped")
    
    def _fetch_signals(self) -> List[Dict]:
        """Fetch signals from EVPlus.AI (placeholder)"""
        # TODO: Implement actual signal fetching
        # For now, return empty to avoid spam
        return []
    
    def _parse_signal(self, raw_signal: Dict) -> Optional[Signal]:
        """Parse raw signal data"""
        try:
            return Signal(
                asset=raw_signal.get('asset', ''),
                direction=raw_signal.get('direction', ''),
                entry_price=float(raw_signal.get('entry_price', 0)),
                current_price=float(raw_signal.get('current_price', 0)),
                target=float(raw_signal.get('target', 0)),
                stop=float(raw_signal.get('stop', 0)),
                confidence=float(raw_signal.get('confidence', 0)) / 100.0,
                reward_risk=float(raw_signal.get('reward_risk', 0)),
                timestamp=raw_signal.get('timestamp', datetime.now().isoformat())
            )
        except Exception as e:
            logger.error(f"Failed to parse signal: {e}")
            return None
    
    def _shutdown(self, signum, frame):
        """Graceful shutdown"""
        logger.info(f"🛑 Received signal {signum}, shutting down...")
        self.is_running = False

def main():
    """Entry point"""
    config_path = "/home/botuser/contrarian-system/contrarian_config.json"
    
    try:
        engine = StableContrarianEngine(config_path)
        engine.run_continuous(check_interval=30)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()