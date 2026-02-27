#!/usr/bin/env python3
"""
Contrarian-Hybrid STABLE v2 - With Time-Based Order Management
Enhanced with order expiration and time-based risk management
"""

import os
import sys
import json
import time
import sqlite3
import logging
import subprocess
import signal
from datetime import datetime, timedelta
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
    """Enhanced position tracking with time management"""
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
    expiry_time: str = ""           # NEW: When position expires
    max_hold_minutes: int = 240     # NEW: Default 4 hours
    last_price_check: str = ""      # NEW: Last price update time

class StableContrarianEngine:
    """Enhanced contrarian engine with time-based management"""
    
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
        self._load_open_positions()
        logger.info("✅ Stable Contrarian Engine v2 initialized with time management")
        
        # Graceful shutdown
        signal.signal(signal.SIGINT, self._shutdown)
        signal.signal(signal.SIGTERM, self._shutdown)
    
    def load_config(self):
        """Load configuration with time-based settings"""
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
                },
                "time_management": {
                    "default_hold_minutes": 240,     # 4 hours default
                    "fade_long_hold_minutes": 180,   # 3 hours for fading LONG
                    "short_hold_minutes": 360,       # 6 hours for following SHORT
                    "max_conviction_hold_minutes": 480, # 8 hours for max conviction
                    "check_expiry_interval": 300     # Check every 5 minutes
                }
            }
    
    def _init_database(self):
        """Initialize enhanced SQLite database"""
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
                        expiry_time TEXT,
                        max_hold_minutes INTEGER DEFAULT 240,
                        last_price_check TEXT,
                        close_reason TEXT DEFAULT '',
                        data TEXT
                    )
                """)
                
                # Add new columns if they don't exist (migration)
                try:
                    conn.execute("ALTER TABLE positions ADD COLUMN expiry_time TEXT")
                except sqlite3.OperationalError:
                    pass  # Column already exists
                
                try:
                    conn.execute("ALTER TABLE positions ADD COLUMN max_hold_minutes INTEGER DEFAULT 240")
                except sqlite3.OperationalError:
                    pass
                
                try:
                    conn.execute("ALTER TABLE positions ADD COLUMN last_price_check TEXT")
                except sqlite3.OperationalError:
                    pass
                
                try:
                    conn.execute("ALTER TABLE positions ADD COLUMN close_reason TEXT DEFAULT ''")
                except sqlite3.OperationalError:
                    pass
                
                conn.commit()
            logger.info("✅ Enhanced database initialized with time management")
        except Exception as e:
            logger.error(f"Database init failed: {e}")
    
    def _load_open_positions(self):
        """Load open positions from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("SELECT * FROM positions WHERE status = 'OPEN'")
                
                for row in cursor.fetchall():
                    position = Position(
                        id=row['id'],
                        asset=row['asset'],
                        direction=row['direction'],
                        entry_price=row['entry_price'],
                        size_usd=row['size_usd'],
                        tp_price=row['tp_price'],
                        sl_price=row['sl_price'],
                        conviction=row['conviction'],
                        multiplier=row['multiplier'],
                        status=row['status'],
                        pnl_usd=row['pnl_usd'] or 0.0,
                        open_time=row['open_time'],
                        expiry_time=row['expiry_time'] or "",
                        max_hold_minutes=row['max_hold_minutes'] or 240,
                        last_price_check=row['last_price_check'] or ""
                    )
                    self.positions[position.id] = position
                
                logger.info(f"📂 Loaded {len(self.positions)} open positions")
        except Exception as e:
            logger.error(f"Failed to load positions: {e}")
    
    def _calculate_hold_time(self, conviction: str) -> int:
        """Calculate hold time based on conviction level"""
        time_config = self.config.get("time_management", {})
        
        if conviction == "FADE_LONG":
            return time_config.get("fade_long_hold_minutes", 180)
        elif conviction == "MAXIMUM_CONVICTION":
            return time_config.get("max_conviction_hold_minutes", 480)
        elif conviction in ["HIGH_CONVICTION", "STRONG"]:
            return time_config.get("short_hold_minutes", 360)
        else:
            return time_config.get("default_hold_minutes", 240)
    
    def process_signal(self, signal: Signal) -> Dict:
        """Process signal using 5 rules with time management"""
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
        hold_minutes = self._calculate_hold_time("FADE_LONG")
        
        return {
            "action": "OPEN_SHORT",
            "conviction": "FADE_LONG",
            "size_multiplier": 1.0,
            "entry": signal.current_price or signal.entry_price,
            "tp": signal.stop,    # Analyst's SL becomes our TP
            "sl": signal.target,  # Analyst's TP becomes our SL
            "hold_minutes": hold_minutes,
            "reason": f"RULE 1 - Fade LONG. Hold for {hold_minutes}min (3h). Historical fade WR: 79%"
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
        hold_minutes = self._calculate_hold_time(conviction)
        
        return {
            "action": "OPEN_SHORT",
            "conviction": conviction,
            "size_multiplier": size_multiplier,
            "entry": signal.current_price or signal.entry_price,
            "tp": signal.target,  # Use analyst's TP
            "sl": signal.stop,    # Use analyst's SL
            "hold_minutes": hold_minutes,
            "reason": f"RULE 2 - Follow SHORT. {conviction} tier. Hold for {hold_minutes}min"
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
        """Execute trade decision with time management"""
        if decision["action"] == "SKIP":
            logger.info(f"⏭️  SKIP: {signal.asset} - {decision['reason']}")
            return False
        
        # Position sizing
        base_size = self.config["execution"]["min_trade_size_usd"]
        position_size = base_size * decision["size_multiplier"]
        
        # Time management
        hold_minutes = decision.get("hold_minutes", 240)
        open_time = datetime.now()
        expiry_time = open_time + timedelta(minutes=hold_minutes)
        
        logger.info(f"🎯 TRADE: {decision['action']} {signal.asset}")
        logger.info(f"   Size: ${position_size:.2f} ({decision['size_multiplier']}x)")
        logger.info(f"   Entry: {decision['entry']:.4f}, TP: {decision['tp']:.4f}, SL: {decision['sl']:.4f}")
        logger.info(f"   Hold Time: {hold_minutes}min (until {expiry_time.strftime('%H:%M:%S')})")
        logger.info(f"   Reason: {decision['reason']}")
        
        # Create position with expiry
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
            open_time=open_time.isoformat(),
            expiry_time=expiry_time.isoformat(),
            max_hold_minutes=hold_minutes,
            last_price_check=open_time.isoformat()
        )
        
        # Save to database and memory
        self._save_position(position)
        self.positions[position.id] = position
        
        if self.config["execution"]["dry_run_mode"]:
            logger.info("📝 DRY RUN - Position logged but not executed")
        else:
            logger.info("💰 LIVE MODE - Position would be executed via API")
            # TODO: Implement actual execution
        
        return True
    
    def check_expired_positions(self) -> List[str]:
        """Check and close expired positions"""
        expired_closures = []
        current_time = datetime.now()
        
        for pos_id, position in list(self.positions.items()):
            try:
                if position.expiry_time:
                    expiry = datetime.fromisoformat(position.expiry_time)
                    
                    if current_time >= expiry:
                        # Position expired - force close
                        logger.info(f"⏰ EXPIRED: {position.asset} position held for {position.max_hold_minutes}min")
                        
                        # Simulate current price (in production, get real price)
                        current_price = position.entry_price * 0.995  # Assume small loss
                        
                        self._close_position(position.id, current_price, "TIME_EXPIRED")
                        expired_closures.append(f"⏰ {position.asset} closed after {position.max_hold_minutes}min")
                        
            except Exception as e:
                logger.error(f"Error checking expiry for {pos_id}: {e}")
        
        return expired_closures
    
    def _close_position(self, position_id: str, close_price: float, reason: str):
        """Close position and update database"""
        if position_id not in self.positions:
            return
        
        position = self.positions[position_id]
        close_time = datetime.now()
        
        # Calculate PnL for SHORT position
        pnl_per_token = position.entry_price - close_price
        final_pnl = pnl_per_token * (position.size_usd / position.entry_price)
        
        # Update database
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    UPDATE positions 
                    SET status = ?, pnl_usd = ?, last_price_check = ?, close_reason = ?
                    WHERE id = ?
                """, (reason, final_pnl, close_time.isoformat(), reason, position_id))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to update closed position: {e}")
        
        # Remove from active tracking
        del self.positions[position_id]
        
        logger.info(f"💰 CLOSED: {position.asset} @ {close_price:.4f}")
        logger.info(f"   Reason: {reason}")
        logger.info(f"   PnL: ${final_pnl:.2f} ({(final_pnl/position.size_usd)*100:.2f}%)")
        logger.info(f"   Hold Duration: {position.max_hold_minutes}min")
    
    def _save_position(self, position: Position):
        """Save position to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO positions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    position.id, position.asset, position.direction,
                    position.entry_price, position.size_usd, position.tp_price,
                    position.sl_price, position.conviction, position.multiplier,
                    position.status, position.pnl_usd, position.open_time,
                    position.expiry_time, position.max_hold_minutes,
                    position.last_price_check, "", json.dumps(asdict(position))
                ))
                conn.commit()
            logger.info(f"💾 Position saved: {position.id} (expires in {position.max_hold_minutes}min)")
        except Exception as e:
            logger.error(f"Failed to save position: {e}")
    
    def get_portfolio_summary(self) -> Dict:
        """Get enhanced portfolio summary"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT COUNT(*) as total,
                           SUM(CASE WHEN pnl_usd > 0 AND status != 'OPEN' THEN 1 ELSE 0 END) as wins,
                           SUM(CASE WHEN status != 'OPEN' THEN pnl_usd ELSE 0 END) as realized_pnl,
                           SUM(CASE WHEN status = 'OPEN' THEN 1 ELSE 0 END) as open_count,
                           SUM(CASE WHEN status = 'TIME_EXPIRED' THEN 1 ELSE 0 END) as expired_count,
                           AVG(CASE WHEN status != 'OPEN' AND max_hold_minutes IS NOT NULL 
                               THEN max_hold_minutes ELSE NULL END) as avg_hold_minutes
                    FROM positions
                """)
                stats = cursor.fetchone()
                
                closed_trades = stats[0] - stats[3]
                win_rate = (stats[1] / closed_trades * 100) if closed_trades > 0 else 0
                
                return {
                    "total_trades": stats[0],
                    "open_positions": stats[3],
                    "expired_positions": stats[4],
                    "win_rate": win_rate,
                    "realized_pnl": stats[2] or 0.0,
                    "closed_trades": closed_trades,
                    "avg_hold_time_minutes": stats[5] or 0.0
                }
        except Exception as e:
            logger.error(f"Portfolio summary failed: {e}")
            return {"error": str(e)}
    
    def run_continuous(self, check_interval: int = 30):
        """Main loop with time-based position management"""
        logger.info(f"🚀 Starting Stable Contrarian System v2 (check every {check_interval}s)")
        logger.info(f"⏰ Time management: Default hold {self.config.get('time_management', {}).get('default_hold_minutes', 240)}min")
        
        self.is_running = True
        last_expiry_check = 0
        
        while self.is_running:
            try:
                self.last_heartbeat = time.time()
                
                # Check expired positions every 5 minutes
                if time.time() - last_expiry_check > 300:  # 5 minutes
                    expired_closures = self.check_expired_positions()
                    for closure in expired_closures:
                        logger.info(f"⏰ {closure}")
                    last_expiry_check = time.time()
                
                # Check for new signals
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
                    
                    # Log open positions with expiry times
                    if self.positions:
                        logger.info(f"📍 Open positions ({len(self.positions)}):")
                        for pos in self.positions.values():
                            if pos.expiry_time:
                                expiry = datetime.fromisoformat(pos.expiry_time)
                                time_left = expiry - datetime.now()
                                hours_left = time_left.total_seconds() / 3600
                                logger.info(f"   {pos.asset}: {hours_left:.1f}h remaining")
                
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("🛑 Shutdown requested")
                break
            except Exception as e:
                logger.error(f"❌ Error in main loop: {e}")
                time.sleep(60)
        
        logger.info("✅ Contrarian system v2 stopped")
    
    def _fetch_signals(self) -> List[Dict]:
        """Fetch signals from EVPlus.AI (placeholder)"""
        # TODO: Implement actual signal fetching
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