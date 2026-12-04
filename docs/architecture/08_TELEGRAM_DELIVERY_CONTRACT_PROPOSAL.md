# قرارداد تحویل اعلان Telegram — پیش‌نویس

**مالکیت سند:** تحویل پایدار و idempotent اعلان طبق TG-001؛ نه تولید یا تغییر سیگنال.

## TG-C01 — مراجع و دامنه
- رفتار پیام‌ها و پیگیری‌ها: PROJECT_SPECIFICATION بخش‌های ۶ و ۷.
- TG-001: تنظیمات و سیاست اعلان.
- SEC-001: حفاظت از token و داده‌های حساس.
- Signal contract: مرجع رکورد و lifecycle canonical.
- Roadmap: Phase 7.

## TG-C02 — مالکیت یگانه پیشنهادی
- Formatter: تبدیل canonical event به متن؛ بدون محاسبه یا تغییر status.
- Notifier: ارسال به Telegram API؛ بدون تصمیم درباره معتبر بودن سیگنال.
- Outbox: نگهداری پایدار رویدادهای قابل ارسال و وضعیت تحویل.
- Reconciliation: بررسی وضعیت UNKNOWN پیش از هر ارسال مجدد.
- Signal Engine: تنها مالک signal_id و lifecycle؛ Telegram مالک lifecycle سیگنال نیست.

درخت هدف: telegram/formatter.py، notifier.py، outbox.py و reconciliation.py. هر مسئولیت باید به یکی از این مسیرها متصل باشد؛ فایل موازی ساخته نشود.

## TG-C03 — قرارداد رویداد
هر پیام باید به signal_id و canonical event/version مربوط ارجاع دهد. Formatter فقط فیلدهای مجاز را نمایش می‌دهد. تغییر قیمت/status در متن پیام، بدون تغییر در canonical source، ممنوع است. قالب دقیق پیام تابع Specification و TG-001 است.

## TG-C04 — تحویل و تکرار
- وضعیت‌های تحویل از Specification بخش ۶ گرفته می‌شوند؛ status تحویل با lifecycle سیگنال یکی نیست.
- هر event یک idempotency key پایدار دارد؛ قواعد تولید/نگهداری تابع DATA-001 و TG-001.
- SENT دوباره ارسال نمی‌شود.
- UNKNOWN پیش از reconciliation مجدد ارسال کور نمی‌شود.
- retry/backoff و rate limit تابع policy مصوب TG-001 است؛ در این سند مقدار عددی تعیین نمی‌شود.
- failure ارسال، وضعیت canonical signal را تغییر نمی‌دهد؛ فقط delivery status را تغییر می‌دهد.

## TG-C05 — امنیت و حریم داده
- BOT_TOKEN و secretها خارج از Git و پیام‌ها نگهداری می‌شوند.
- chat_id، متن پیام، log و diagnostic تابع classification/redaction SEC-001 و تنظیمات TG-001 هستند.
- هیچ رمز حساب MT5 یا secret دیگری در اعلان یا exception درج نشود.

## TG-C06 — شکاف‌ها و آزمون‌ها
تضمین event durability، crash بین persist/send، timeout پس از ارسال موفق، 429، 5xx، reconciliation UNKNOWN، restart، duplicate event، تغییر chat configuration و عدم افشای secret باید با fault injection پوشش داده شوند.

**وضعیت:** پیش‌نویس؛ TG-001 باز است. هیچ مقصد، token، cadence یا retry policy در این سند تصویب نمی‌شود.
