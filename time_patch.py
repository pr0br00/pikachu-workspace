#!/usr/bin/env python3
"""
Time Management Patch for Stable System
Добавляет управление временем в рабочую систему
"""

# Простое дополнение к основной системе
TIME_CONFIG = {
    "FADE_LONG": 30,            # 30 minutes
    "STANDARD_SHORT": 60,       # 1 hour  
    "HIGH_CONVICTION": 60,      # 1 hour
    "MAXIMUM_CONVICTION": 60,   # 1 hour
    "DEFAULT": 30               # 30 minutes
}

def get_hold_time_minutes(conviction_level):
    """Получить время удержания позиции в минутах"""
    return TIME_CONFIG.get(conviction_level, TIME_CONFIG["DEFAULT"])

def get_expiry_time(conviction_level):
    """Получить время истечения позиции"""
    from datetime import datetime, timedelta
    hold_minutes = get_hold_time_minutes(conviction_level)
    return (datetime.now() + timedelta(minutes=hold_minutes)).isoformat()

def is_position_expired(expiry_time_iso):
    """Проверить истек ли срок позиции"""
    from datetime import datetime
    if not expiry_time_iso:
        return False
    
    try:
        expiry = datetime.fromisoformat(expiry_time_iso)
        return datetime.now() >= expiry
    except:
        return False

def format_time_remaining(expiry_time_iso):
    """Форматировать оставшееся время"""
    from datetime import datetime
    if not expiry_time_iso:
        return "No expiry"
    
    try:
        expiry = datetime.fromisoformat(expiry_time_iso)
        remaining = expiry - datetime.now()
        
        if remaining.total_seconds() <= 0:
            return "EXPIRED"
        
        hours = remaining.total_seconds() / 3600
        if hours >= 1:
            return f"{hours:.1f}h"
        else:
            minutes = remaining.total_seconds() / 60
            return f"{minutes:.0f}m"
    except:
        return "Invalid time"

if __name__ == "__main__":
    # Test time management
    from datetime import datetime, timedelta
    
    print("🕐 TIME MANAGEMENT PATCH")
    print("=" * 40)
    
    test_cases = [
        "FADE_LONG",
        "STANDARD_SHORT", 
        "HIGH_CONVICTION",
        "MAXIMUM_CONVICTION"
    ]
    
    for case in test_cases:
        hold_time = get_hold_time_minutes(case)
        expiry_time = get_expiry_time(case)
        hours = hold_time / 60
        
        print(f"{case}: {hold_time}min ({hours:.1f}h)")
        print(f"  Expires: {expiry_time}")
        print(f"  Remaining: {format_time_remaining(expiry_time)}")
        print()
    
    # Test expiry check
    past_time = (datetime.now() - timedelta(minutes=10)).isoformat()
    future_time = (datetime.now() + timedelta(minutes=30)).isoformat()
    
    print(f"Past time expired: {is_position_expired(past_time)}")
    print(f"Future time expired: {is_position_expired(future_time)}")