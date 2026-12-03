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

## AN-C03 — مرز ورودی موتور تخصصی

قالب، schema، version و status ورودی از قرارداد مادر بخش ۲، قراردادهای Market Data بخش‌های ۱۱ تا ۲۳ و DATA-001 می‌آیند؛ این سند schema دوم تعریف نمی‌کند.

قید اختصاصی موتور:
- فقط داده canonical و خروجی‌های معتبرِ قابل ردیابی را مصرف کند؛ دسترسی مستقیم به API MT5 یا داده خام خارج از Adapter ممنوع است.
- DataQuality و محدودیت‌های آن را حفظ کند؛ quality policy را دوباره محاسبه یا override نکند.
- ورودی را نسبت به symbol/timeframe/context و cutoff معتبر تطبیق دهد؛ substitution خاموش ممنوع است.

## AN-C04 — مرز خروجی موتور تخصصی

ساختار عمومی خروجی از قرارداد مادر بخش ۲ و schema از DATA-001 می‌آید؛ این بند فقط قیود مصرف‌کننده را مشخص می‌کند:
- خروجی فقط یافته/تشخیص تخصصی همان موتور است، نه تصمیم نهایی BUY/SELL/NO TRADE.
- provenance/evidence identity باید از Evidence Contract پیروی کند؛ موتور یا مصرف‌کننده حق جعل ID/family/parent ندارد.
- Analysis Status و Execution Status از هم جدا می‌مانند؛ SUCCESS به معنی CONFIRMED نیست.
- ADAPT و Orchestrator فقط خروجی canonical را انتخاب/انتقال می‌دهند و محاسبه موتور را تکرار نمی‌کنند.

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

## AN-C06 — مرز موتور با انتخاب و تجمیع

موتور تخصصی فقط خروجی خود را تولید می‌کند و به provenance معتبر ارجاع می‌دهد. مالکیت انتخاب، تجمیع، هویت شواهد و امتیازدهی در این سند بازتعریف نمی‌شود:
- ضد دوباره‌شماری، ADAPT و Orchestrator: Runtime، بخش ۲۵.۹.
- evidence_id/family/parent و provenance: Evidence Contract و BASE-008.
- scoring/conflict و signal decision: Signal Contract و SIG-001/SIG-002.
- موتور تخصصی حق ساخت ID/family جعلی، امتیاز نهایی یا رأی مستقل برای موتور دیگر را ندارد.

## AN-C07 — خطا، نسخه و آزمون‌های اختصاصی

خطا و امنیت از بخش ۳ و SEC-001؛ versioning از بخش ۴ و DATA-001 پیروی می‌کنند. این قرارداد taxonomy یا policy موازی ایجاد نمی‌کند.

آزمون‌های اختصاصی باید فقط رفتار الگوریتم همان موتور را پوشش دهند: deterministic/reproducible بودن، no-lookahead، repaint، duplicate evidence، version change و واکنش به DataQuality نامعتبر/ناکافی. معیار و fixture هر موتور در ردیف Register همان موتور تثبیت می‌شود؛ آزمون مشترک جدیدی در این سند جایگزین آن‌ها نیست.

## AN-C08 — موارد باز
- مالکیت normalization قیمت و ATR در BASE-004.
- مرز خروجی‌های مشتق‌شده بین pivot، trendline، channel و levels.
- identity/family/parent در BASE-008.
- ماتریس regime-to-tool و fallback در ADAPT-001.
- قرارداد versioning و schema در DATA-001.
- آزمون استقلال شواهد بین ابزارها و timeframeها.

**وضعیت:** پیش‌نویس؛ هیچ الگوریتم، آستانه، وزن یا وضعیت تصمیم BASE/ADV/ADAPT تصویب نمی‌شود.
