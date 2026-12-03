# قرارداد ارتباط Python/MQL5 — پیش‌نویس

**مالکیت سند:** مرز transport و پیام بین Python و MQL5 طبق IPC-001؛ فقط Phase 6.

## IPC-C01 — مراجع و دامنه
- IPC-001 در Decision Register مرجع انتخاب روش ارتباط است.
- CHART-001/CHART-002 و Chart Consumer Contract مالک نیاز نمایشی، منبع کندل و رفتار chart-side هستند؛ IPC فقط transport این رابط را فراهم می‌کند.
- DATA-001 مالک schema canonical و versioning پیام است.
- Evidence Contract، EVID-C03/C04 و BASE-008 مالک هویت/provenance شواهد تحلیلی‌اند؛ IPC فقط reference موجود را بدون تفسیر/تولید هویت منتقل می‌کند.
- SEC-001 مالک طبقه‌بندی، secret و کنترل انتشار.
- Roadmap Phase 6 موعد ارتباط مستقل را تعیین می‌کند.

در Phase 1 تا Phase 5 اتصال و دریافت داده فقط از بسته رسمی Python MetaTrader5 است؛ این سند مجوز ساخت Bridge زودهنگام نیست.

## IPC-C02 — مالکیت یگانه پیشنهادی
- Python endpoint: تولید/مصرف پیام طبق schema مشترک.
- MQL5 endpoint: دریافت/ارسال پیام و تبدیل به عملیات مجاز Chart.
- Transport adapter: framing، انتقال، timeout و خطاهای کانال.
- Contract/schema: فقط DATA-001؛ IPC نباید envelope یا status موازی بسازد.
- Chart Adapter: مالک نمایش؛ IPC مالک رسم و تحلیل نیست.

## IPC-C03 — مرز امنیتی
- هیچ رمز MT5، BOT_TOKEN یا secret در payload، log یا diagnostic پیام قرار نگیرد.
- داده هویتی و مسیرها تابع SEC-001 هستند.
- IPC فقط قابلیت‌های مجاز و read-only را حمل می‌کند؛ هر API سفارش معاملاتی خارج از دامنه است.
- پیام ناشناس، ناقص، نسخه ناسازگار یا فاقد correlation معتبر نباید اجرا/مصرف شود.

## IPC-C04 — مواردی که باید در IPC-001 تعیین شوند
- روش transport و framing.
- message size/encoding و boundary.
- schema/version handshake و unknown-version behavior.
- correlation، sequence، duplicate و idempotency.
- timeout، partial message، reconnect و recovery.
- authentication/authorization بین دو endpoint و سطح اعتماد process.
- shutdown و orphaned request handling.
- سازگاری نسخه Python/MQL5 و rollout.

هیچ گزینه‌ای در این فهرست انتخاب نشده است؛ تصمیم فقط پس از PoC و آزمون‌های IPC-001 انجام می‌شود.

## IPC-C05 — آزمون پذیرش پیشنهادی
قطع/وصل، پیام ناقص، پیام تکراری، پاسخ دیررس، version mismatch، payload بزرگ، crash یک endpoint، shutdown، دسترسی غیرمجاز، عدم افشای secret و اثبات نبود مسیر order execution.

**وضعیت:** پیش‌نویس؛ IPC-001 باز است و این سند مجوز ایجاد ارتباط مستقل پیش از Phase 6 نیست.
