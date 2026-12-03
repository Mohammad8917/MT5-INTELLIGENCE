# قرارداد یکپارچگی تقویم اقتصادی — پیش‌نویس

**مالکیت سند:** مرز منبع تقویم اقتصادی و تحویل رویداد به تحلیل طبق CAL-001؛ نه تعیین منبع یا پنجره عددی.

## CAL-C01 — مراجع و دامنه
- PROJECT_SPECIFICATION بخش ۳، بندهای بررسی دسترسی و رفتار فیلتر خبر.
- CAL-001 در Decision Register.
- DATA-001: schema/time/versioning.
- SEC-001: امنیت و classification.
- Roadmap: Phase 3.

## CAL-C02 — مالکیت پیشنهادی
- Calendar Provider Adapter: دریافت و تبدیل منبع انتخاب‌شده به مدل داخلی.
- Calendar Event Model: هویت رویداد، زمان، منطقه زمانی، اهمیت، ارز/بازار مرتبط، provenance و source status.
- Calendar Availability/Quality: تازگی، پوشش، unavailable و عدم قطعیت داده.
- Analysis/Signal: مصرف eventهای معتبر طبق policy مصوب؛ مالک provider یا timezone conversion نیست.

درخت هدف فعلی ماژول Calendar مستقل ندارد؛ هر مسیر جدید باید در بازنگری درخت هدف تصویب شود.

## CAL-C03 — مرز زمان و کیفیت
زمان رویداد، زمان انتشار منبع، زمان دریافت و زمان قابل‌دسترسی برای تصمیم باید از هم قابل تفکیک باشند. منطقه زمانی منبع و تبدیل UTC باید provenance داشته باشد. داده کهنه، ناقص یا unavailable نباید معادل «نبود رویداد» تلقی شود.

## CAL-C04 — سیاست مصرف
پنجره قبل/بعد، اهمیت رویداد، ارزهای مرتبط، رفتار unavailable و اثر بر NO TRADE فقط از CAL-001 و تصمیم‌های مرتبط می‌آیند. هیچ پنجره یا threshold عددی در این سند انتخاب نمی‌شود.

## CAL-C05 — امنیت و پذیرش
منبع و ارتباط خارجی باید طبق SEC-001 بررسی شود؛ secret provider در log یا گزارش قرار نگیرد. آزمون‌ها باید timezone/DST، duplicate event، late update، unavailable provider، stale feed، اصلاح رویداد و no-look-ahead را پوشش دهند.

**وضعیت:** پیش‌نویس؛ CAL-001 باز است و provider یا policy خبر تصویب نشده است.
