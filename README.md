# MT5-INTELLIGENCE

![MT5-INTELLIGENCE architecture](docs/assets/architecture.svg)

> این تصویر نمای کلی معماری است؛ جزئیات الزام‌آور، قراردادها و وضعیت تصمیم‌ها در اسناد پروژه تعریف می‌شوند.

تحلیل‌گر هوشمند MetaTrader 5 برای دریافت داده بازار، تحلیل چندتایم‌فریمی، شناسایی ساختار و سطوح مهم، تولید وضعیت‌های WATCH / CONFIRMED / NO TRADE، رسم تحلیل روی چارت و ارسال اعلان به تلگرام.

## اسناد اصلی

- [مشخصات پروژه](docs/PROJECT_SPECIFICATION.md)
- [ثبت تصمیم‌ها و پارامترهای Phase 0](docs/PHASE_0_DECISION_REGISTER.md)
- [گزارش Phase 0](docs/PHASE0_REPORT.md)
- [نقشه راه](docs/ROADMAP.md)
- [نصب و بازیابی](docs/INSTALL_AND_RECOVERY.md)
- [تغییرات نسخه‌ها](docs/CHANGELOG.md)

## محدوده و اصول غیرقابل‌مذاکره

- نسخه اول فقط داده را از MetaTrader 5 می‌خواند، تحلیل می‌کند، روی چارت نمایش می‌دهد و اعلان می‌فرستد.
- هیچ سفارش معاملاتی ایجاد، تغییر یا بسته نمی‌شود؛ اتصال معاملاتی برای اجرای سفارش در محدوده پروژه نیست.
- داده کندل باز یا داده آینده‌نگر نباید مبنای سیگنال تأییدشده باشد.
- در صورت داده ناکافی، کهنگی داده، تضاد تایم‌فریم‌ها یا نبود شواهد کافی، خروجی باید صریحاً NO TRADE / WAIT باشد.
- رسیدن قیمت به ناحیه فقط می‌تواند هشدار WATCH ایجاد کند؛ ورود فقط پس از عبور از تمام شروط تأیید مجاز است.
- هر تصمیم باید قابل‌ردیابی باشد: داده‌های ورودی، نسخه تنظیمات، شواهد، قواعد اعمال‌شده و علت خروجی ثبت شوند.
- ارسال اعلان باید پایدار، تکرارپذیر و قابل‌بازیابی باشد؛ وضعیت UNKNOWN نباید بدون reconciliation دوباره ارسال شود.
- وجود فایل یا تست در ساختار هدف به معنی پیاده‌سازی یا موفقیت آن نیست. وضعیت واقعی هر قابلیت از طریق کد، تست‌های اجراشده و نقشه راه مشخص می‌شود.

## ساختار معماری هدف

ساختار زیر معماری هدف مخزن را مشخص می‌کند. ایجاد فایل‌ها و پیاده‌سازی آن‌ها باید طبق فازهای ROADMAP و تصمیم‌های مصوب Phase 0 انجام شود؛ بنابراین نمایش یک مسیر در این درخت به‌تنهایی به معنی موجود یا تکمیل‌شده بودن آن نیست.

```text
MT5-INTELLIGENCE/
├── README.md
├── pyproject.toml
├── .gitignore
├── .env.example
├── .github/
│   └── workflows/
│       └── ci.yml
├── config/
│   ├── default.yaml
│   ├── symbols.yaml
│   ├── timeframes.yaml
│   └── logging.yaml
├── docs/
│   ├── PROJECT_SPECIFICATION.md
│   ├── PHASE_0_DECISION_REGISTER.md
│   ├── PHASE0_REPORT.md
│   ├── ROADMAP.md
│   ├── INSTALL_AND_RECOVERY.md
│   └── CHANGELOG.md
├── scripts/
│   ├── probe_mt5.py
│   ├── probe_symbols.py
│   ├── probe_history.py
│   ├── probe_timezone.py
│   ├── run_live.py
│   └── run_backtest.py
├── core/
│   ├── __init__.py
│   ├── contracts.py
│   ├── errors.py
│   ├── status.py
│   └── events.py
├── mt5/
│   ├── __init__.py
│   ├── connection/
│   │   ├── __init__.py
│   │   ├── client.py
│   │   └── reconnect.py
│   ├── symbol_metadata/
│   │   ├── models.py
│   │   └── discovery.py
│   └── market_data/
│       ├── timeframes.py
│       ├── timeutil.py
│       ├── candles.py
│       ├── ticks.py
│       ├── validator.py
│       └── adaptive_lookback.py
├── mql5/
│   ├── Experts/
│   │   └── MT5IntelligenceBridge.mq5
│   └── Include/
│       ├── Bridge.mqh
│       └── ChartObjects.mqh
├── analysis/
│   ├── __init__.py
│   ├── common/
│   │   ├── atr.py
│   │   └── indicators.py
│   ├── swings/
│   │   └── pivots.py
│   ├── structure/
│   │   ├── trend.py
│   │   └── bos_choch.py
│   ├── levels/
│   │   ├── clustering.py
│   │   ├── touches.py
│   │   ├── zones.py
│   │   ├── breakouts.py
│   │   └── reference_levels.py
│   ├── trendlines/
│   │   ├── trendline.py
│   │   └── channel.py
│   ├── liquidity/
│   │   ├── equal_levels.py
│   │   └── sweeps.py
│   ├── order_blocks/
│   │   └── detector.py
│   ├── fair_value_gaps/
│   │   └── detector.py
│   ├── momentum/
│   │   └── candle_strength.py
│   ├── multi_timeframe/
│   │   └── alignment.py
│   ├── regime/
│   │   ├── detector.py
│   │   └── tool_selector.py
│   └── evidence/
│       ├── registry.py
│       ├── graph.py
│       └── provenance.py
├── signals/
│   ├── entry_paths.py
│   ├── scoring.py
│   ├── late_entry.py
│   ├── validation.py
│   ├── engine.py
│   ├── lifecycle.py
│   └── decision_trace.py
├── chart/
│   ├── adapter.py
│   ├── object_ids.py
│   └── layers.py
├── telegram/
│   ├── notifier.py
│   ├── formatter.py
│   ├── outbox.py
│   └── reconciliation.py
├── storage/
│   ├── db.py
│   ├── schema.sql
│   ├── repository.py
│   ├── checkpoints.py
│   ├── integrity.py
│   └── migrations/
│       └── 001_initial.sql
├── monitoring/
│   ├── health.py
│   ├── heartbeat.py
│   └── logging_setup.py
├── backtesting/
│   ├── data_source.py
│   ├── replay.py
│   ├── costs.py
│   ├── walk_forward.py
│   ├── metrics.py
│   ├── baseline_random.py
│   └── report.py
└── tests/
    ├── conftest.py
    ├── fixtures/
    │   ├── candles_valid.json
    │   ├── candles_gap.json
    │   ├── candles_duplicate.json
    │   ├── candles_future.json
    │   └── candles_stale.json
    ├── scenarios/
    │   ├── test_false_breakout.py
    │   ├── test_late_entry_after_spike.py
    │   ├── test_w1_h4_conflict.py
    │   ├── test_no_trend_market.py
    │   ├── test_mt5_disconnect_mid_analysis.py
    │   ├── test_telegram_disconnect_mid_send.py
    │   ├── test_restart_after_crash.py
    │   └── test_broker_dst_change.py
    ├── test_no_orders.py
    ├── test_no_secrets.py
    ├── test_single_time_source.py
    ├── mt5/
    │   ├── test_connection.py
    │   ├── test_symbol_discovery.py
    │   ├── test_timeutil.py
    │   └── test_candles_validator.py
    ├── analysis/
    │   ├── test_pivots.py
    │   ├── test_structure.py
    │   ├── test_clustering_touches.py
    │   ├── test_zones_breakouts.py
    │   ├── test_reference_levels.py
    │   ├── test_trendlines.py
    │   ├── test_liquidity.py
    │   ├── test_order_blocks_fvg.py
    │   ├── test_multi_timeframe.py
    │   ├── test_regime_selector.py
    │   ├── test_evidence_graph.py
    │   └── test_no_lookahead.py
    ├── signals/
    │   ├── test_engine.py
    │   ├── test_validation.py
    │   ├── test_late_entry.py
    │   ├── test_lifecycle.py
    │   └── test_decision_trace.py
    ├── chart/
    │   └── test_object_ids.py
    ├── telegram/
    │   ├── test_formatter.py
    │   ├── test_outbox.py
    │   └── test_retry_unknown.py
    ├── storage/
    │   ├── test_repository.py
    │   ├── test_integrity.py
    │   └── test_recovery.py
    ├── backtesting/
    │   ├── test_costs.py
    │   ├── test_walk_forward.py
    │   └── test_metrics.py
    ├── integration/
    │   └── test_live_pipeline.py
    ├── regression/
    │   └── test_tool_matrix_regression.py
    └── property/
        ├── test_pivot_no_repaint.py
        └── test_no_lookahead_property.py
```

## مسئولیت لایه‌ها

| لایه | مسئولیت |
|---|---|
| `core/` | قراردادهای مشترک، خطاها، وضعیت‌ها و رویدادها |
| `mt5/` | اتصال فقط‌خواندنی، شناسایی نماد و دریافت/اعتبارسنجی داده |
| `mql5/` | پل ارتباطی با ترمینال و اشیای چارت؛ بدون منطق ارسال سفارش |
| `analysis/` | استخراج ویژگی‌ها، ساختار بازار، سطوح، رژیم و شواهد |
| `signals/` | ارزیابی شواهد، اعتبارسنجی، تصمیم و چرخه عمر سیگنال |
| `chart/` | تبدیل خروجی تحلیل به اشیای قابل‌رسم روی چارت |
| `telegram/` | قالب‌بندی، صف پایدار اعلان و تطبیق وضعیت ارسال |
| `storage/` | ذخیره‌سازی، مهاجرت، checkpoint و کنترل یکپارچگی |
| `monitoring/` | سلامت سرویس، heartbeat و ثبت رویدادها |
| `backtesting/` | بازپخش تاریخی، هزینه‌ها، walk-forward و گزارش معیارها |
| `tests/` | تست واحد، سناریویی، یکپارچه، رگرسیون و property-based |

## جریان منطقی داده

```text
MetaTrader 5
    ↓
Connection + Symbol Metadata
    ↓
Market Data → Validation → Time/Quality Checks
    ↓
Analysis Modules → Evidence Registry/Graph
    ↓
Multi-Timeframe + Regime Selection
    ↓
Signal Validation → Decision Engine → Decision Trace
    ↓
    ├── Chart Adapter → MQL5 Bridge → MT5 Chart
    ├── Telegram Outbox → Notifier → Reconciliation
    └── Storage + Monitoring
```

Backtesting باید از همان قواعد تحلیل و تصمیم‌گیری نسخه زنده استفاده کند، اما منبع داده و ساعت اجرای آن کنترل‌شده و تاریخی باشد. هیچ داده آینده‌ای نباید به تصمیم زمان گذشته راه پیدا کند.

## قواعد توسعه

1. پیش از پیاده‌سازی هر ماژول، قرارداد ورودی/خروجی و وابستگی‌های آن مشخص شود.
2. منطق تحلیل در لایه `analysis/` نباید به تلگرام، چارت یا API اجرای سفارش وابسته باشد.
3. موتور سیگنال فقط از خروجی‌های معتبر و شواهد قابل‌ردیابی استفاده کند.
4. هر تغییر در قواعد یا پارامترها باید نسخه‌پذیر و قابل‌بازتولید باشد.
5. تست‌های عدم نگاه به آینده، عدم repaint، عدم ارسال سفارش و بازیابی اعلان‌ها جزو کنترل‌های حیاتی هستند.
6. تغییرات باید مرحله‌ای و مطابق [نقشه راه](docs/ROADMAP.md) انجام شوند؛ سبز شدن CI به‌تنهایی اثبات کیفیت سیگنال یا سودآوری نیست.
