#!/usr/bin/env python3
"""
Contrarian-Hybrid Signal System v1.0
Statistical trading system based on AI analyst signal analysis
Author: ПроБро & Pikachu
"""

import json
import logging
import requests
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
import time

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Signal:
    """EVPlus.AI signal structure"""
    asset: str
    direction: str  # LONG or SHORT
    entry_price: float
    current_price: float
    target: float  # TP
    stop: float    # SL
    confidence: float  # 0.0 - 1.0
    reward_risk: float  # col6 equivalent
    timestamp: str
    
@dataclass 
class TradeDecision:
    """Trade decision output"""
    action: str  # OPEN_SHORT, SKIP
    asset: str
    conviction: str  # MAXIMUM, HIGH, STRONG, STANDARD, FADE_LONG, SKIP
    size_multiplier: float  # 0, 1.0, 1.5, 2.0, 3.0
    entry: float
    tp: float
    sl: float
    rr_ratio: float
    reason: str
    warnings: str = ""

class ContrarianHybridEngine:
    """Core engine implementing the 5 rules system"""
    
    # Asset lists from backtest
    NEVER_FADE_LONG = ["BTC", "FOGO"]
    TIER1_SHORT_ASSETS = ["ETH", "SOL", "BTC", "SUI", "ONDO", "CC", "RESOLV"]
    ALWAYS_FADE_LONG = ["FARTCOIN", "TAO", "VIRTUAL", "ZEC", "SOL", "MON", "ASTER", "ADA", "XRP"]
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.risk_per_trade = config.get('risk_per_trade_pct', 1.5)
        self.max_positions = config.get('max_positions', 5)
        self.max_daily_loss = config.get('max_daily_loss_pct', 5.0)
        
        logger.info(f"ContrarianHybrid Engine initialized. Risk per trade: {self.risk_per_trade}%")
    
    def process_signal(self, signal: Signal) -> TradeDecision:
        """Main signal processing logic - implements the 5 core rules"""
        
        logger.info(f"Processing signal: {signal.asset} {signal.direction} conf={signal.confidence:.2f} R/R={signal.reward_risk:.2f}")
        
        # Rule validation
        if signal.direction == "LONG":
            return self._process_long_signal(signal)
        elif signal.direction == "SHORT":
            return self._process_short_signal(signal)
        else:
            return self._create_skip_decision(signal, f"Unknown direction: {signal.direction}")
    
    def _process_long_signal(self, signal: Signal) -> TradeDecision:
        """Process LONG signals - Rules 1, 4, 5"""
        
        # RULE 5: Never fade LONG on specific assets
        if signal.asset in self.NEVER_FADE_LONG:
            return self._create_skip_decision(
                signal, 
                f"RULE 5 - {signal.asset} in NEVER_FADE list. Analyst has accuracy on LONG for this asset."
            )
        
        # RULE 4: Skip high col6 (reward/risk) LONGs  
        if signal.reward_risk >= 0.65:
            return self._create_skip_decision(
                signal,
                f"RULE 4 - R/R={signal.reward_risk:.2f} >= 0.65. Analyst accuracy improves when R/R is high."
            )
        
        # RULE 1: Fade LONG (open SHORT)
        return self._create_fade_long_decision(signal)
    
    def _process_short_signal(self, signal: Signal) -> TradeDecision:
        """Process SHORT signals - Rules 2, 3"""
        
        # RULE 3: Skip low-confidence SHORTs
        if signal.confidence < 0.50:
            return self._create_skip_decision(
                signal,
                f"RULE 3 - SHORT confidence={signal.confidence:.2f} < 0.50. Insufficient edge."
            )
        
        # RULE 2: Follow HIGH-confidence SHORT
        return self._create_follow_short_decision(signal)
    
    def _create_fade_long_decision(self, signal: Signal) -> TradeDecision:
        """Create FADE_LONG trade decision - swap TP/SL"""
        
        # Position sizing for fade
        size_multiplier = 1.0
        conviction = "FADE_LONG"
        
        # Entry = current or signal entry
        entry = signal.current_price or signal.entry_price
        tp = signal.stop     # Analyst's SL becomes our TP
        sl = signal.target   # Analyst's TP becomes our SL
        
        rr_ratio = abs(tp - entry) / abs(sl - entry) if sl != entry else 0
        
        warnings = ""
        if signal.asset in self.ALWAYS_FADE_LONG:
            warnings = f"{signal.asset} = 100% historical fade win rate"
        
        return TradeDecision(
            action="OPEN_SHORT",
            asset=signal.asset,
            conviction=conviction,
            size_multiplier=size_multiplier,
            entry=entry,
            tp=tp,
            sl=sl,
            rr_ratio=rr_ratio,
            reason=f"RULE 1 - Fade LONG. conf={signal.confidence:.2f}, R/R={signal.reward_risk:.2f} < 0.65. Historical fade WR: 79%",
            warnings=warnings
        )
    
    def _create_follow_short_decision(self, signal: Signal) -> TradeDecision:
        """Create FOLLOW_SHORT trade decision with dynamic sizing"""
        
        # Position sizing matrix
        size_multiplier, conviction = self._calculate_short_sizing(signal)
        
        # Use analyst's levels as-is
        entry = signal.current_price or signal.entry_price
        tp = signal.target   # Analyst's TP
        sl = signal.stop     # Analyst's SL
        
        rr_ratio = abs(tp - entry) / abs(sl - entry) if sl != entry else 0
        
        warnings = ""
        if signal.asset in self.TIER1_SHORT_ASSETS:
            warnings = f"{signal.asset} = Tier 1 SHORT asset (highest alpha)"
        
        return TradeDecision(
            action="OPEN_SHORT",
            asset=signal.asset,
            conviction=conviction,
            size_multiplier=size_multiplier,
            entry=entry,
            tp=tp,
            sl=sl,
            rr_ratio=rr_ratio,
            reason=f"RULE 2 - Follow SHORT. conf={signal.confidence:.2f} >= 0.50, R/R={signal.reward_risk:.2f}. {conviction} tier.",
            warnings=warnings
        )
    
    def _calculate_short_sizing(self, signal: Signal) -> tuple[float, str]:
        """Calculate position size multiplier for SHORT signals"""
        
        conf = signal.confidence
        rr = signal.reward_risk
        
        # MAXIMUM_CONVICTION: 3x size
        if conf >= 0.70 and rr >= 2.0:
            return 3.0, "MAXIMUM_CONVICTION"
        
        # HIGH_CONVICTION: 2x size  
        if conf >= 0.50 and rr >= 2.0:
            return 2.0, "HIGH_CONVICTION"
        
        # STRONG: 1.5x size
        if conf >= 0.70:
            return 1.5, "STRONG"
        
        # STANDARD: 1x size
        return 1.0, "STANDARD_SHORT"
    
    def _create_skip_decision(self, signal: Signal, reason: str) -> TradeDecision:
        """Create SKIP decision"""
        return TradeDecision(
            action="SKIP",
            asset=signal.asset,
            conviction="SKIP", 
            size_multiplier=0,
            entry=0,
            tp=0,
            sl=0,
            rr_ratio=0,
            reason=reason
        )

class EVPlusSignalMonitor:
    """Monitor EVPlus.AI signals and process them"""
    
    def __init__(self, engine: ContrarianHybridEngine):
        self.engine = engine
        self.processed_signals = set()  # Avoid duplicate processing
        
    def parse_evplus_signal(self, raw_signal: Dict[str, Any]) -> Optional[Signal]:
        """Parse raw EVPlus.AI signal into Signal object"""
        try:
            return Signal(
                asset=raw_signal.get('asset', ''),
                direction=raw_signal.get('direction', ''),
                entry_price=float(raw_signal.get('entry_price', 0)),
                current_price=float(raw_signal.get('current_price', 0)),
                target=float(raw_signal.get('target', 0)),
                stop=float(raw_signal.get('stop', 0)),
                confidence=float(raw_signal.get('confidence', 0)) / 100.0,  # Convert % to decimal
                reward_risk=float(raw_signal.get('reward_risk', 0)),
                timestamp=raw_signal.get('timestamp', datetime.now().isoformat())
            )
        except (ValueError, KeyError) as e:
            logger.error(f"Failed to parse signal: {e}")
            return None
    
    def process_new_signals(self, signals: list[Dict[str, Any]]):
        """Process list of new signals"""
        for raw_signal in signals:
            signal = self.parse_evplus_signal(raw_signal)
            if signal:
                # Create unique ID to avoid reprocessing  
                signal_id = f"{signal.asset}_{signal.direction}_{signal.timestamp}"
                
                if signal_id not in self.processed_signals:
                    decision = self.engine.process_signal(signal)
                    self._handle_decision(decision)
                    self.processed_signals.add(signal_id)

    def _handle_decision(self, decision: TradeDecision):
        """Handle trade decision - log and potentially execute"""
        logger.info(f"DECISION: {decision.action} {decision.asset} {decision.conviction} {decision.size_multiplier}x")
        logger.info(f"Reason: {decision.reason}")
        
        if decision.action == "OPEN_SHORT":
            logger.info(f"Trade: SHORT {decision.asset} @ {decision.entry:.4f} TP={decision.tp:.4f} SL={decision.sl:.4f} R:R={decision.rr_ratio:.2f}")
            # TODO: Send to EVClaw execution engine
            
        if decision.warnings:
            logger.info(f"Warnings: {decision.warnings}")

if __name__ == "__main__":
    # Test configuration
    config = {
        "risk_per_trade_pct": 1.5,
        "max_positions": 5,
        "max_daily_loss_pct": 5.0
    }
    
    # Initialize system
    engine = ContrarianHybridEngine(config)
    monitor = EVPlusSignalMonitor(engine)
    
    # Test with sample signal (from your screenshot)
    test_signals = [
        {  # XRP SHORT - should follow
            "asset": "XRP",
            "direction": "SHORT", 
            "entry_price": 1.3921,
            "current_price": 1.3921,
            "target": 1.3624,
            "stop": 1.4130,
            "confidence": 46.0,  # Will be converted to 0.46
            "reward_risk": 0.56,
            "timestamp": "2026-02-27T12:00:00"
        },
        {  # XRP LONG - should fade
            "asset": "XRP",
            "direction": "LONG", 
            "entry_price": 1.3633,
            "current_price": 1.3633,
            "target": 1.3974,
            "stop": 1.3239,
            "confidence": 75.0,  # Will be converted to 0.75
            "reward_risk": 0.83,  # >= 0.65, so should SKIP
            "timestamp": "2026-02-27T12:01:00"
        }
    ]
    
    logger.info("Testing Contrarian-Hybrid Engine with EVPlus.AI signals...")
    monitor.process_new_signals(test_signals)