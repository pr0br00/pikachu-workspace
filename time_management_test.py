#!/usr/bin/env python3
"""
Test Time Management Features
Демонстрация работы с временными ограничениями
"""

import sys
import json
from datetime import datetime, timedelta

# Mock the contrarian_stable_v2 classes for testing
class MockSignal:
    def __init__(self, asset, direction, confidence, reward_risk):
        self.asset = asset
        self.direction = direction
        self.confidence = confidence
        self.reward_risk = reward_risk
        self.entry_price = 100.0
        self.current_price = 100.0
        self.target = 95.0 if direction == "LONG" else 105.0
        self.stop = 105.0 if direction == "LONG" else 95.0
        self.timestamp = datetime.now().isoformat()

def test_time_management():
    """Test time management configuration"""
    print("🕐 TIME MANAGEMENT TEST")
    print("=" * 50)
    
    # Load config
    try:
        with open("/home/botuser/contrarian-system/contrarian_config.json", 'r') as f:
            config = json.load(f)
        time_config = config.get("time_management", {})
    except:
        time_config = {
            "default_hold_minutes": 240,
            "fade_long_hold_minutes": 180, 
            "short_hold_minutes": 360,
            "max_conviction_hold_minutes": 480
        }
    
    print("⚙️  Time Configuration:")
    print(f"   Default hold time: {time_config.get('default_hold_minutes', 240)} minutes")
    print(f"   Fade LONG hold time: {time_config.get('fade_long_hold_minutes', 180)} minutes (3 hours)")
    print(f"   SHORT hold time: {time_config.get('short_hold_minutes', 360)} minutes (6 hours)")
    print(f"   Max conviction hold time: {time_config.get('max_conviction_hold_minutes', 480)} minutes (8 hours)")
    print()
    
    # Test different signal scenarios
    test_signals = [
        ("SOL LONG fade", MockSignal("SOL", "LONG", 0.75, 0.45)),
        ("ETH SHORT high conf", MockSignal("ETH", "SHORT", 0.80, 2.5)),
        ("BTC SHORT standard", MockSignal("BTC", "SHORT", 0.65, 1.2)),
        ("ADA LONG high R/R", MockSignal("ADA", "LONG", 0.60, 0.80))
    ]
    
    print("🎯 SIGNAL PROCESSING WITH TIME LIMITS:")
    print("-" * 40)
    
    for name, signal in test_signals:
        print(f"\n📊 {name}:")
        print(f"   Asset: {signal.asset} {signal.direction}")
        print(f"   Confidence: {signal.confidence:.2f}, R/R: {signal.reward_risk:.2f}")
        
        # Determine action and hold time
        if signal.direction == "LONG":
            if signal.asset in ["BTC", "FOGO"]:
                action = "SKIP"
                reason = "NEVER_FADE list"
                hold_time = 0
            elif signal.reward_risk >= 0.65:
                action = "SKIP"
                reason = "High R/R"
                hold_time = 0
            else:
                action = "OPEN_SHORT (Fade LONG)"
                reason = "Rule 1"
                hold_time = time_config.get('fade_long_hold_minutes', 180)
        else:  # SHORT
            if signal.confidence < 0.50:
                action = "SKIP"
                reason = "Low confidence"
                hold_time = 0
            else:
                # Determine conviction level
                if signal.confidence >= 0.70 and signal.reward_risk >= 2.0:
                    conviction = "MAXIMUM_CONVICTION"
                    hold_time = time_config.get('max_conviction_hold_minutes', 480)
                elif signal.confidence >= 0.50 and signal.reward_risk >= 2.0:
                    conviction = "HIGH_CONVICTION"
                    hold_time = time_config.get('short_hold_minutes', 360)
                elif signal.confidence >= 0.70:
                    conviction = "STRONG"
                    hold_time = time_config.get('short_hold_minutes', 360)
                else:
                    conviction = "STANDARD_SHORT"
                    hold_time = time_config.get('short_hold_minutes', 360)
                
                action = f"OPEN_SHORT ({conviction})"
                reason = "Rule 2"
        
        print(f"   → Action: {action}")
        print(f"   → Reason: {reason}")
        
        if hold_time > 0:
            hours = hold_time / 60
            expiry_time = datetime.now() + timedelta(minutes=hold_time)
            print(f"   ⏰ Hold Time: {hold_time} minutes ({hours:.1f} hours)")
            print(f"   📅 Expires at: {expiry_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print(f"   ⏭️  No position opened")
    
    print("\n" + "=" * 50)
    print("🎯 TIME MANAGEMENT BENEFITS:")
    print("✅ Prevents positions from running indefinitely")
    print("✅ Different hold times based on strategy confidence")
    print("✅ Automatic closure after expiry")
    print("✅ Reduces overnight risk")
    print("✅ Forces re-evaluation of market conditions")
    print()
    print("📋 HOLD TIME STRATEGY:")
    print("   • FADE_LONG: 3 hours (quick reversal expected)")
    print("   • STANDARD_SHORT: 6 hours (normal trend following)")
    print("   • MAX_CONVICTION: 8 hours (high confidence trades)")
    print("   • System checks expiry every 5 minutes")

if __name__ == "__main__":
    test_time_management()