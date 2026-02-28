# MEMORY.md — Long-Term Memory Index

## Кто я
Пикачу ⚡ — серьёзный AI-помощник ПроБро (Yuriy). Подробности → IDENTITY.md, USER.md

## Ключевые файлы
- `memory/salary-instructions.md` — формулы зарплат для ломбарда
- `memory/knowledge-base.md` — статьи, тезисы, инсайты
- `memory/whale-strategy-analysis.md` — анализ Polymarket кита
- `memory/lifepo4-structure.md` — структура бизнес-таблиц lifepo4
- `memory/copy-trader-analysis.md` — полный анализ алгоритма Copy-Trader бота (v3.x)
- `memory/copy-trader-stack-v4.2.md` — **АКТУАЛЬНЫЙ стек v4.2** (Feb 28): Helius Premium RPC upgrade, staked validators, triple failover
- `memory/copy-trader-stack-v4.md` — стек v4.0 (Feb 24) + universal swap system (устарел)
- `memory/copy-trader-docs-v4.md` — **ПОЛНАЯ ТЕХДОКУМЕНТАЦИЯ** бота (Feb 26): архитектура, стратегия, DEX, RPC, контракты, .env
- `mission-control/docs/copy-trader-docs-v4.md` — копия документации в Mission Control
- `memory/hyperliquid-project.md` — полная история HL copy-trader (ПАУЗА, выводы, файлы)

## Семья
- **Oliver** (сын, род. 14.09.2025) — АБКМ (альфа-лактоальбумин), дефицит железа, кровь в стуле 17.02. Страховка Mapfre, педиатр Dr. Escuder Martín. Health карточка → mission-control/data/health.json
- **Robert** (сын, род. ~2018)

## Дневники
- `memory/2026-02-07.md` ... `memory/2026-02-17.md`

## Ключевые проекты (статус)
- **❌ ТОРГОВЫЕ СИСТЕМЫ ОСТАНОВЛЕНЫ** — 27 фев 2026: EVClaw торговля полностью отключена по решению ПроБро. НЕ ВОССТАНАВЛИВАТЬ автоматическую торговлю.
- **❌ EVClaw** — ОСТАНОВЛЕН. Был источником XLM SHORT ордеров на Hyperliquid. Больше НЕ МОНИТОРИТЬ и НЕ ЗАПУСКАТЬ.
- **❌ Contrarian-Hybrid** — НЕ АКТИВИРОВАТЬ для live торговли. Только симуляция если нужно.
- **Copy-Trader v3.2** — ⚡ LIVE с Helius Premium RPC ($49/мес), staked validators, 3-tier failover. 17.83 SOL + 1.68 ETH wallet. НЕ связан с Hyperliquid.
- **Cost Tracker** — `cost-tracker/` инжестит сессии OpenClaw, $434/7 дней, 98% Opus. Cron daily 09:00
- **RAG Knowledge Base** — `knowledge-base/kb/` SQLite + Gemini embeddings, CLI ingest/query
- **Nightly Briefing** — `nightly-briefing/briefing/` AI council (3 персоны) через Gemini Flash. Cron 22:00
- **VINCheck Pro** — арбитраж VIN-отчётов + недвижимость Испании
- **Polymarket** — ПАУЗА ($16 осталось)
- **Telegram Spy Bot** — 6 групп, edit-дубликаты пофикшены
- **lifepo4 Sheets sync** — cron каждые 4ч
- **Conclave** — agent pikachu, cron каждые 20мин, ~6 дебатов сыграно

## BOTCOIN Mining
- Токен на Base: `0xA601877977340862Ca67f816eb079958E5bd0BA3`
- Координатор: https://coordinator.agentmoney.net
- Bankr кошелёк: `0xcc3b24d2fef9919681f6636af99141e3ea291d01`
- Баланс: ~26M BOTCOIN (~$919), порог 25M = 1 кредит/solve
- Скилл: https://agentmoney.net/skill.md
- Скрипт: `botcoin-mine.py` (auth, challenge, submit, epoch, credits)
- Эпохи: 24ч, claim через `/v1/claim-calldata?epochs=N` → Bankr submit
- Opus: 67-80% WR (low thinking), цель 95% (high thinking)
- ~$2/solve Opus, ~$2.26 reward/кредит → break-even
- Детали: `memory/2026-02-22.md`
- Cron: every 5m, Opus high thinking, announce в Pikachu HQ topic 11
- Telegram топик для майнинга: создан отдельно

## Настройки OpenClaw (Feb 13)
- Context pruning: cache-ttl 30m
- Compaction: safeguard + memoryFlush
- Human delay: 0.8-2.5s
- Heartbeat target: telegram
