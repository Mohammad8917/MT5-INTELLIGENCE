# قرارداد رابط موتورهای تحلیل تخصصی — پیش‌نویس

**مالکیت سند:** رابط مشترک موتورهای BASE و ADV و مرز آن‌ها با ADAPT، Evidence و Signal؛ نه فرمول الگوریتم هر موتور.

## AN-C01 — مراجع و دامنه
- رفتار الگوریتم‌ها: PROJECT_SPECIFICATION بخش ۳.
- مقدارها، پارامترها و آزمون‌های تصمیمی: Decision Register، ردیف‌های BASE-001 تا BASE-008 و ADV-001 تا ADV-004.
- انتخاب موتور/رژیم: ADAPT-001.
- هویت و provenance شواهد: قرارداد Evidence و BASE-008.
- اجرای موتور و statusهای عمومی: Core contracts بخش ۲.

این قرارداد فقط رابط مشترک را تعریف می‌کند؛ هر الگوریتم و معیار پذیرش اختصاصی همچنان در تصمیم مالک خودش باقی می‌ماند.

## AN-C02 — اصل یک موتور، یک مسئولیت
هر موتور باید یک قابلیت تشخیصی مشخص و قابل آزمون را مالک باشد. موتور نباید:
- محاسبه موتور دیگر را کپی یا بازنویسی کند؛
- کیفیت کل سری یا دریافت MT5 را مالک شود؛
- امتیاز نهایی سیگنال یا تعارض تایم‌فریم را مستقلاً تعیین کند؛
- خروجی موتور دیگر را به‌عنوان شاهد مستقل دوباره بشمارد؛
- به Telegram، Chart، Storage یا IPC وابستگی مستقیم داشته باشد.

## AN-C03 — رابط مشترک ورودی
هر موتور فقط ورودی canonical و نسخه‌دار مصرف می‌کند:
- BrokerContext، SymbolIdentity و timeframe معتبر؛
- Candle/Tick یا ساختارهای مشتق‌شده با provenance؛
- DataQuality و محدودیت‌های آن؛
- نسخه قرارداد/الگوریتم و پارامترهای مصوب؛
- زمان cutoff و اطلاعاتی که در آن لحظه واقعاً در دسترس بوده‌اند.

موتور نباید داده stale، نامعتبر یا ناکافی را بی‌صدا معتبر فرض کند. schema و زمان‌بندی دقیق تابع DATA-001/HIST-002 است.

## AN-C04 — رابط مشترک خروجی
هر خروجی باید:
- شناسه و نوع موتور/الگوریتم و نسخه را مشخص کند؛
- به symbol/timeframe و بازه داده متصل باشد؛
- نتیجه و status اجرا/تحلیل را از هم جدا کند؛
- شواهد/provenance را ارجاع دهد، نه اینکه شناسه جعلی بسازد؛
- زمان رخداد، مشاهده/دریافت و محاسبه را قابل تفکیک کند؛
- reason و محدودیت داده را قابل ممیزی ارائه کند.

فیلدهای canonical و schema فقط در DATA-001 تثبیت می‌شوند.

## AN-C05 — نگاشت موتورهای موجود در درخت هدف

| تصمیم | مسیر هدف فعلی | مرز مسئولیت پیشنهادی |
|---|---|---|
| BASE-001 | analysis/swings/pivots.py | pivot/swing و خروجی ساختاری |
| BASE-002 | analysis/levels/clustering.py و zones.py | cluster و zone سطح |
| BASE-003 | analysis/levels/breakouts.py | شکست و شکست کاذب |
| BASE-004 | analysis/common/atr.py و mt5/market_data/validator.py | ATR feature و اعتبار ساختاری قیمت؛ مالکیت normalization باید روشن شود |
| BASE-005 | analysis/levels/touches.py | تشخیص لمس مستقل |
| BASE-006 | analysis/trendlines/trendline.py | ساخت/اعتبار trendline |
| BASE-007 | analysis/trendlines/channel.py | ساخت/اعتبار channel |
| BASE-008 | analysis/levels/reference_levels.py و analysis/evidence/* | سطح مرجع و provenance/overlap |
| ADV-001 | analysis/structure/bos_choch.py | BOS/CHoCH |
| ADV-002 | analysis/liquidity/sweeps.py | liquidity sweep |
| ADV-003 | analysis/order_blocks/detector.py | order block |
| ADV-004 | analysis/fair_value_gaps/detector.py | fair value gap |

این نگاشت با درخت هدف فعلی سازگار است؛ فایل جدید یا انتقال مسئولیت بدون بازنگری درخت هدف مجاز نیست.

## AN-C06 — مرز ADAPT و Evidence
- موتور تخصصی خروجی و شواهد خود را تولید می‌کند.
- Evidence subsystem هویت، family و provenance را طبق قرارداد خودش مدیریت می‌کند.
- ADAPT-001 انتخاب/رد و reason را ثبت می‌کند؛ الگوریتم موتور را دوباره اجرا نمی‌کند.
- Orchestrator فقط انتقال/تطبیق هویت را انجام می‌دهد.
- SIG-001 کیفیت سیگنال را طبق قواعد مصوب ارزیابی می‌کند؛ موتور تخصصی score نهایی نمی‌سازد.

## AN-C07 — خطا، تکرارپذیری و آزمون
- خطا از قرارداد مادر بخش ۳ پیروی می‌کند.
- داده نامعتبر/ناکافی باید status و reason متناسب داشته باشد؛ fallback یا substitution ضمنی ممنوع است.
- الگوریتم باید deterministic/reproducible در ورودی و نسخه یکسان باشد، مگر عدم قطعیت صریحاً مدل شود.
- تست‌های مثبت/منفی/مرزی، no-lookahead، repaint، duplicate evidence، version change و data-quality failure لازم‌اند.
- آزمون اختصاصی هر الگوریتم در ردیف Register همان موتور تعریف می‌شود؛ این سند تست‌های الگوریتمی موازی ایجاد نمی‌کند.

## AN-C08 — موارد باز
- مالکیت normalization قیمت و ATR در BASE-004.
- مرز خروجی‌های مشتق‌شده بین pivot، trendline، channel و levels.
- identity/family/parent در BASE-008.
- ماتریس regime-to-tool و fallback در ADAPT-001.
- قرارداد versioning و schema در DATA-001.
- آزمون استقلال شواهد بین ابزارها و timeframeها.

**وضعیت:** پیش‌نویس؛ هیچ الگوریتم، آستانه، وزن یا وضعیت تصمیم BASE/ADV/ADAPT تصویب نمی‌شود.
