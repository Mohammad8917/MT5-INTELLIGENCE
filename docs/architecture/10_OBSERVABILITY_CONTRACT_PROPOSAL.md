# قرارداد پایش و مشاهده‌پذیری عملیاتی — پیش‌نویس

**مالکیت سند:** پایش عملیاتی بلندمدت طبق OPS-002؛ نه مالکیت اتصال اولیه MT5 در Phase 1.

## OPS2-C01 — مراجع و مرز
- PROJECT_SPECIFICATION بخش ۹: پایش سلامت.
- OPS-002: اجرای دائمی، restart و observability در Phase 7–8.
- Session lifecycle بخش ۲۴: مالک تشخیص و وضعیت اتصال MT5.
- SEC-001: قواعد log، classification و redaction.

اتصال اولیه، heartbeat و reconnect پایه در Phase 1 از Specification و Roadmap پیروی می‌کنند؛ OPS-002 نباید موعد آن‌ها را به Phase 7–8 منتقل کند.

## OPS2-C02 — مالکیت پیشنهادی
- monitoring/health.py: تجمیع و ارائه سلامت سرویس از منابع مالک.
- monitoring/heartbeat.py: انتشار/ثبت heartbeat طبق cadence مصوب.
- monitoring/logging_setup.py: تنظیم logging و اتصال به redaction/classification.
- Session Owner: مالک حقیقت اتصال MT5؛ monitoring فقط آن را مشاهده و گزارش می‌کند.
- Task/Engine: مالک وضعیت تخصصی خود؛ monitoring حق بازنویسی status آن‌ها را ندارد.

## OPS2-C03 — مرز وضعیت
Session health، application process health، data freshness، task health، storage health و delivery health ابعاد جدا هستند. داشبورد یا health summary می‌تواند آن‌ها را جمع‌بندی کند، اما یک status واحد جایگزین مالک‌های اصلی نمی‌شود.

## OPS2-C04 — شکاف‌ها و معیار پذیرش
cadence، timeout، restart policy، alert threshold، log retention، metrics، degraded mode، process crash و recovery عملیاتی سرویس باید در OPS-002 تعیین شوند. وضعیت Application Instance Guard فقط از مالک خود مشاهده/گزارش می‌شود؛ scope، lock، رفتار اجرای دوم و stale-lock recovery در GAP-02 پیگیری می‌شوند و OPS-002 مالک سیاست یا سازوکار آن‌ها نیست. آزمون‌ها باید عدم تبدیل failure محلی به healthy کلی و عدم تبدیل یک subsystem failure به shutdown بی‌دلیل را اثبات کنند.

**وضعیت:** پیش‌نویس؛ OPS-002 باز است و مالک اتصال Phase 1 را جایگزین نمی‌کند.
