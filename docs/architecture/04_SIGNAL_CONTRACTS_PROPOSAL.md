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

1. موتورهای تخصصی، خروجی canonical و provenance خود را ارائه می‌کنند.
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

## SIG-C05 — مرز قیمت و هزینه
- SIG-003 مالک محاسبه قیمت‌های سیگنال و R:R طبق SIG-003 است.
- BT-002 مالک مدل هزینه بک‌تست است؛ هزینه‌های تاریخی نباید دوباره در SIG-003 یا موتور دیگر کسر شوند.
- نمایش قیمت در Chart و قالب‌بندی Telegram محاسبه قیمت مستقل ایجاد نمی‌کند.
- rounding، tick-size validation و spread semantics فقط در مرجع رسمی مربوط تصویب می‌شوند.

## SIG-C06 — خطا، امنیت و نسخه‌بندی
- خطا از قرارداد مادر بخش ۳ و DATA-001 تبعیت می‌کند.
- secret و داده هویتی تابع SEC-001 است؛ هیچ credential وارد Signal Record نمی‌شود.
- نسخه قرارداد، الگوریتم، پارامتر و منبع شواهد باید قابل ردیابی باشند؛ schema نهایی تابع DATA-001.
- سیگنال با داده ناکافی/نامعتبر یا provenance ناقص نباید با حدس تکمیل شود.

## SIG-C07 — شکاف‌های باز
1. مرز ایجاد signal_id نسبت به WATCH/PREPARING/CANDIDATE.
2. تعریف رسمی LATE_ENTRY و نگاشت آن به outcome/event/lifecycle.
3. ماتریس کامل transitionهای SIG-003 و قواعد terminal state.
4. مالک واحد R:R، rounding و price validation در کنار BT-002.
5. مرز route selection بین ADAPT-001 و SIG-004.
6. evidence identity/family و as-of cutoff طبق DATA-001 و BASE-008.
7. رفتار دیررسیدن داده و بازسازی تصمیم تاریخی.

## SIG-C08 — معیار پذیرش پیشنهادی
- هر فیلد، status، event و transition دقیقاً یک مالک داشته باشد.
- SIG-004 قیمت‌های SIG-003 را مصرف کند و آن‌ها را دوباره محاسبه نکند.
- هیچ WATCH/PREPARING/TOUCH به CONFIRMED تبدیل نشود.
- LATE_ENTRY تا تصویب نگاشت رسمی، به enum دیگری تبدیل نشود.
- یک رویداد canonical برای Chart و Telegram مصرف شود.
- تست‌های lifecycle، idempotency، duplicate setup، دیررسیدن داده و جداسازی هزینه با fixture مستقل پوشش داده شوند.

**وضعیت:** پیش‌نویس پیشنهادی؛ SIG-001..004 همچنان فقط از Decision Register وضعیت می‌گیرند. هیچ فرمول، threshold، وزن، transition یا Gate تصویب نمی‌شود.
