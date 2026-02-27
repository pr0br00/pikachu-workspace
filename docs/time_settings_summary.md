# Time Management Settings - Contrarian System

## ⏰ UPDATED FAST TIMERS (Feb 27, 2026)

### Position Hold Times:
- **FADE_LONG**: 30 minutes (быстрые развороты)
- **STANDARD_SHORT**: 60 minutes (1 час стандарт)  
- **HIGH_CONVICTION**: 60 minutes (1 час высокая уверенность)
- **MAXIMUM_CONVICTION**: 60 minutes (1 час максимум)

### Technical Settings:
- **Check interval**: 3 minutes (180 seconds)
- **Default fallback**: 30 minutes
- **Auto-close on expiry**: Yes

### Benefits:
✅ Быстрый turnover позиций
✅ Меньше overnight риска  
✅ Более частые сделки
✅ Быстрая реакция на рынок
✅ Меньше времени на ошибочных позициях

### Strategy Logic:
- **30 min FADE_LONG**: Ожидаем быстрый разворот
- **60 min SHORT**: Достаточно для краткосрочного тренда
- **60 min MAX_CONVICTION**: Даже при высокой уверенности держим не долго

### Implementation:
- File: `/home/botuser/contrarian-system/contrarian_config.json`
- Active since: 2026-02-27 13:30:06
- Status: ✅ RUNNING with fast timers