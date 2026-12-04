# قرارداد مرز موتور سیگنال — پیش‌نویس

**مالکیت سند:** رابط‌ها و مرز مسئولیت SIG-001 تا SIG-004؛ نه تکرار قواعد رفتاری Specification و نه تصویب مقادیر Decision Register.

## SIG-C01 — مراجع و دامنه
- رفتار سیگنال و چرخه عمر: PROJECT_SPECIFICATION بخش ۴.
- تصمیم‌های رسمی: SIG-001، SIG-002، SIG-003 و SIG-004 در Decision Register.
- ورودی داده/وضعیت: قراردادهای هسته و داده، بخش‌های ۲، ۱۱ تا ۲۳.
- تحویل: قراردادهای Chart و Telegram در اسناد تخصصی خودشان.

این سند فقط مرز تولید خروجی canonical سیگنال را تعیین می‌کند. هیچ فیلد رفتاری یا enum جدیدی را جایگزین Specification نمی‌کند.

## SIG-C02 — مالکیت یگانه پیشنهادی

| تصمیم | مالکیت | خارج از مسئولیت |
|---|---|---|
| SIG-001 | محاسبه کیفیت/امتیاز و توضیح ویژگی‌های امتیازپذیر طبق قواعد مصوب | محاسبه Entry/SL/TP یا حل تعارض تایم‌فریم |
| SIG-002 | اعمال ماتریس نسخه‌دار تعارض تایم‌فریم | تغییر نقش تایم‌فریم یا امتیازدهی کیفیت |
| SIG-003 | قیمت‌های Entry/Zone، SL، invalidation، TPها، R:R، signal_id و انتقال چرخه عمر | تشخیص مستقل late-entry یا امتیازدهی کیفیت |
| SIG-004 | پایش setup، زمان‌بندی، فاصله/حرکت طی‌شده و تشخیص late-entry | محاسبه مجدد قیمت‌های SIG-003 یا مالکیت enum چرخه عمر |

نام فایل‌های target tree فقط محل‌های فعلی‌اند: signals/scoring.py، validation.py، engine.py، lifecycle.py، late_entry.py و decision_trace.py. نگاشت نهایی هر مسئولیت به فایل دقیق باید در بازبینی درخت هدف تأیید شود؛ فایل موازی ساخته نشود.

## SIG-C03 — جریان داده و رابط

1. موتورهای تخصصی، خروجی canonical و provenance خود را ارائه می‌کنند؛ هویت evidence_id/family/parent و قواعد provenance فقط متعلق به Evidence Contract، بخش‌های EVID-C03/C04 و BASE-008 است. Signal فقط ارجاع می‌دهد و هویت/گراف موازی نمی‌سازد.
2. ADAPT-001 فقط خروجی‌های مجاز را انتخاب/ارجاع می‌دهد؛ محاسبه ابزار یا امتیاز نهایی سیگنال را تکرار نمی‌کند.
3. SIG-002 تعارض را طبق ماتریس مصوب ارزیابی می‌کند.
4. SIG-001 فقط شواهد واجد شرایط را امتیازدهی می‌کند.
5. SIG-004 فرصت و زمان‌بندی را پایش می‌کند و قیمت‌های canonical SIG-003 را مصرف می‌کند.
6. SIG-003 تنها مالک رکورد canonical سیگنال و lifecycle آن است.
7. Chart و Telegram همان رکورد/رویداد canonical را مصرف می‌کنند؛ خروجی موازی یا محاسبه مجدد ممنوع است.

schema و فیلدهای نهایی تابع DATA-001 هستند؛ فهرست فیلدهای رفتاری در Specification بخش ۴ مرجع است.

## SIG-C04 — تفکیک دامنه وضعیت
- Execution Status، Analysis Status و Decision Status از قرارداد مادر بخش ۲ می‌آیند.
- lifecycle سیگنال فقط از Specification بخش ۴ و SIG-003 پیروی می‌کند.
- WATCH، PREPARING و TOUCH_ENTRY_ZONE رویداد/وضعیت پایش پیش از تأیید هستند؛ به‌خودی‌خود lifecycle نهایی یا CONFIRMED نیستند.
- LATE_ENTRY در SIG-004 و Specification مطرح است، اما نگاشت رسمی آن به lifecycle یا outcome مستقل هنوز باز است؛ تبدیل ضمنی آن به EXPIRED، INVALIDATED یا CANCELLED ممنوع است.
- SIG-004 علت و شواهد دیررسیدن را تحویل می‌دهد؛ SIG-003 انتقال lifecycle را فقط طبق قواعد مصوب اعمال می‌کند.

## SIG-C05 — مرز قیمت سیگنال در برابر نمایش و بک‌تست
- SIG-003 مالک محاسبه قیمت‌های سیگنال و R:R است؛ مرجع قیمت و قواعد نهایی در Specification و Register باقی می‌مانند.
- Chart و Telegram فقط قیمت canonical را مصرف/نمایش می‌دهند و محاسبه مستقل ندارند.
- مدل هزینه بک‌تست فقط در Backtest Contract، بند BT-C05 و مالکیت BT-002 تعریف می‌شود؛ این سند cost model را بازنویسی نمی‌کند.
- rounding، tick-size validation و spread semantics فقط در مرجع رسمی مربوط تصویب می‌شوند.

## SIG-C06 — خطا، امنیت و نسخه‌بندی

خطا و retry از بخش ۳؛ نسخه قرارداد/الگوریتم از بخش ۴ و DATA-001؛ secret/classification/redaction از SEC-001 و Security Contract پیروی می‌کنند. این سند هیچ taxonomy، policy امنیت یا versioning موازی تعریف نمی‌کند.

هیچ credential یا secret وارد Signal Record نمی‌شود. سیگنال با داده ناکافی/نامعتبر یا provenance ناقص نباید با حدس تکمیل شود.

## SIG-C07 — ارجاع به شکاف‌های باز

جزئیات شکاف‌ها در یک محل نگهداری می‌شوند تا قرارداد و دفتر ممیزی فهرست موازی نسازند:

- S3S4-G01 تا S3S4-G08 و S3S4-G10: [ماتریس ردیابی، بخش ۳](../ARCHITECTURE_TRACEABILITY_MATRIX.md).
- S3S4-G09 با DEL-G09 ادغام شده است؛ فقط DEL-G09 مرجع پیگیری زمان و cutoff است.
- شکاف‌های انتقال اعلان/چارت و پایداری تحویل: DEL-G03 تا DEL-G08 در همان ماتریس.
- یافته ممیزی و شواهد منشأ: [دفتر ممیزی، A.4](../ARCHITECTURE_REVIEW_REGISTER.md).

**مرز Expiry:** انقضای فرصت/setup پیش از ایجاد lifecycle در حوزه پایش SIG-004 است؛ انقضای lifecycle سیگنال موجود فقط توسط SIG-003 اعمال می‌شود. اگر signal_id/lifecycle وجود ندارد، SIG-004 نباید شناسه جعلی بسازد. جزئیات باز در S3S4-G06 ثبت شده‌اند.

## SIG-C08 — معیار پذیرش پیشنهادی
- هر فیلد، status، event و transition دقیقاً یک مالک داشته باشد.
- SIG-004 قیمت‌های SIG-003 را مصرف کند و آن‌ها را دوباره محاسبه نکند.
- هیچ WATCH/PREPARING/TOUCH به CONFIRMED تبدیل نشود.
- LATE_ENTRY تا تصویب نگاشت رسمی، به enum دیگری تبدیل نشود.
- یک رویداد canonical برای Chart و Telegram مصرف شود.
- تست‌های lifecycle، idempotency، duplicate setup، دیررسیدن داده و جداسازی هزینه با fixture مستقل پوشش داده شوند.

**وضعیت:** پیش‌نویس پیشنهادی؛ SIG-001..004 همچنان فقط از Decision Register وضعیت می‌گیرند. هیچ فرمول، threshold، وزن، transition یا Gate تصویب نمی‌شود.
