# قرارداد امنیت و حفاظت اطلاعات — پیش‌نویس

**مالکیت سند:** مرزهای امنیتی سراسری SEC-001؛ نه انتخاب نهایی فناوری یا تغییر وضعیت تصمیم رسمی.

## SEC-C01 — مراجع و دامنه
- SEC-001 در Decision Register مرجع یگانه تصمیم امنیتی و Gate 0A است.
- Specification، رفتار محصول و محدودیت read-only را تعیین می‌کند.
- Core contracts بخش ۳ قرارداد خطا/انتشار را تعریف می‌کند؛ این سند مرزهای امنیتی آن را تکمیل می‌کند.
- TG-001، IPC-001، OPS-001 و OPS-003 مصرف‌کننده سیاست امنیت‌اند و نباید policy موازی بسازند.

## SEC-C02 — مالکیت یگانه امنیت
SEC-001 مالک سیاست‌های زیر است:
1. ممنوعیت درخواست، دریافت، ذخیره، پردازش، log و انتشار password حساب MT5.
2. طبقه‌بندی داده‌های هویتی/تشخیصی، مسیرها، server/company/login و secretها.
3. redaction و رفتار fail-closed در تمام کانال‌های انتشار.
4. secret storage، access control و least privilege.
5. threat model و محدوده تضمین.
6. آزمون افشای تصادفی، بررسی فایل‌ها و Git history و شواهد پذیرش Gate 0A.

مصرف‌کننده‌ها مسئول اجرای policy در مرز خود هستند؛ مالک policy جدید نیستند.

## SEC-C03 — مرز کانال‌ها
سیاست واحد SEC-001 باید بر Console، Log، Exception، Traceback، JSON، Markdown، IPC، Telegram، diagnostic artifact، test output و گزارش CI اعمال شود. تبدیل به string، serialization یا mask جزئی login به‌تنهایی تضمین redaction نیست. هر مسیر خروجی باید allowlist/classification و آزمون synthetic داشته باشد.

## SEC-C04 — ذخیره secret و بازیابی
- Credential Manager و DPAPI گزینه‌های بررسی‌اند؛ انتخاب نهایی تا تصمیم رسمی باز است.
- حساب اجرای برنامه طبق انتخاب کاربر حساب معمولی Windows است؛ سطح Administrator فرض نمی‌شود.
- پیشنهاد بازیابی ایمیلی و کد اضطراری آفلاین، انتخاب طراحی اولیه است و هنوز Approved نیست.
- ایمیل نباید password MT5 یا کلید اصلی بازیابی را به‌صورت آشکار ارسال کند؛ هر recovery token باید محدود، قابل ابطال و یک‌بارمصرف باشد.
- از دست‌رفتن هم‌زمان تمام مسیرهای بازیابی نباید با تضمین بازیابی ساختگی پوشانده شود.

## SEC-C05 — جداسازی تصمیم‌ها
- SEC-001 مالک policy secret/classification/redaction/access است؛ مالک کامل Application Instance Guard نیست.
- قید حداکثر یک نمونه فعال، انتخاب کاربر است؛ دامنه، lock، stale-lock و رفتار اجرای دوم نیازمند تصمیم/مالک رسمی جداگانه است.
- OPS-001 مالک durability داده؛ OPS-002 مالک observability عملیاتی؛ IPC-001 مالک کانال Python/MQL5؛ TG-001 مالک مقصد/پیام Telegram است.
- این تصمیم‌ها SEC-001 را جایگزین نمی‌کنند و SEC-001 نیز مالک رفتار اختصاصی آن‌ها نمی‌شود.

## SEC-C06 — Threat model و محدوده تضمین
تهدیدها باید حداقل افشای تصادفی، دسترسی غیرمجاز، سوءاستفاده از فرایندها، دستکاری داده/کانال، crash و recovery را پوشش دهند. اگر threat scope استاندارد انتخاب شود، تضمین در برابر Administrator مخرب، malware هم‌سطح همان کاربر، keylogger، compromise سیستم‌عامل یا supply chain ادعا نمی‌شود. Windows ACL به‌تنهایی جداسازی کامل فرایندهای هم‌سطح با همان حساب نیست.

## SEC-C07 — Fail-closed و شواهد
در شکست detection/redaction، داده مشکوک نباید منتشر شود؛ رفتار دقیق کانال باید در SEC-001 تعیین و آزموده شود. پذیرش باید شامل synthetic secret در همه کانال‌ها، بررسی history، permission/process access، least privilege، عدم password، fail behavior و بازبینی مستقل باشد.

## SEC-C08 — موارد باز و معیار پذیرش
- انتخاب Credential Manager در برابر DPAPI و مدل کلید.
- طبقه‌بندی فیلدها و allowlist دقیق.
- policy نهایی redaction failure و کانال‌های خروجی.
- ACL، storage/access، threat boundary و recovery.
- scope/owner رسمی Application Instance Guard.
- روش قابل تکرار Git history review و محدودیت‌های آن.

**معیار پذیرش:** هیچ password حساب MT5 در هیچ مسیر دریافت/ذخیره/انتشار وجود نداشته باشد؛ synthetic secrets در تمام کانال‌ها کشف و مسدود شوند؛ شکست redaction fail-closed باشد؛ دسترسی و recovery با threat model مصوب آزموده شوند.

**وضعیت:** پیش‌نویس؛ SEC-001 باز است و Gate 0A بسته نشده است. هیچ فناوری، کلید، credential، ACL یا recovery policy نهایی انتخاب نشده است.
