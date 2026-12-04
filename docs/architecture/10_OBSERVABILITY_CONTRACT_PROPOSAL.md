# قرارداد پایش و مشاهده‌پذیری عملیاتی — پیش‌نویس

**مالکیت سند:** پایش عملیاتی بلندمدت طبق OPS-002؛ نه مالکیت اتصال اولیه MT5 در Phase 1.

## OPS2-C01 — مراجع و مرز
- PROJECT_SPECIFICATION بخش‌های ۱ و ۹: heartbeat/reconnect پایه و پایش سلامت.
- ROADMAP، Phase 1: اتصال read-only، heartbeat، reconnect و گزارش سلامت.
- OPS-002: اجرای دائمی و observability تکمیلی در Phase 7–8.
- Session lifecycle بخش ۲۴: مالک حقیقت اتصال و وضعیت Session MT5.
- SEC-001: قواعد log، classification و redaction.

الزامات پایه Phase 1 باید طبق Specification و Roadmap اجرا شوند؛ OPS-002 مالک انحصاری یا مجوز تعویق آن‌ها نیست و فقط لایه عملیات دائمی Phase 7–8 را تکمیل می‌کند.

## OPS2-C02 — مالکیت پیشنهادی
- monitoring/health.py: تجمیع و ارائه سلامت سرویس از منابع مالک، بدون بازنویسی وضعیت آن‌ها.
- monitoring/heartbeat.py: انتشار/ثبت heartbeat فرایند/سرویس؛ این ماژول مالک heartbeat یا حقیقت اتصال MT5 نیست.
- monitoring/logging_setup.py: تنظیم logging و اتصال به redaction/classification.
- Session Owner در بخش ۲۴: مالک حقیقت اتصال MT5 و وضعیت liveness همان Session؛ monitoring فقط آن را مشاهده و گزارش می‌کند.
- heartbeat فرایند/سرویس و heartbeat/liveness اتصال MT5 دو سیگنال جدا هستند؛ cadence و معنا نباید در یک status ادغام شوند.
- این پیش‌نویس OPS-002 را مالک فاز ۱ برای heartbeat فرایند/گزارش سلامت فرض نمی‌کند؛ با وجود الزام Phase 1 در Specification و Roadmap، مالک اجرایی و معیار پذیرش آن باید صریحاً در مسیر رسمی تعیین/ردیابی شود. وجود `monitoring/heartbeat.py` در Target Tree به‌تنهایی تعیین مالک یا تصویب رفتار نیست.
- Task/Engine: مالک وضعیت تخصصی خود؛ monitoring حق بازنویسی status آن‌ها را ندارد.

## OPS2-C03 — مرز وضعیت
Session health، application process health، data freshness، task health، storage health و delivery health ابعاد جدا هستند. داشبورد یا health summary می‌تواند آن‌ها را جمع‌بندی کند، اما یک status واحد جایگزین مالک‌های اصلی نمی‌شود.

## OPS2-C04 — شکاف‌ها و معیار پذیرش
cadence، timeout، restart policy، alert threshold، log retention، metrics، degraded mode، process crash و recovery بلندمدت سرویس در OPS-002 تعیین می‌شوند. این موارد نباید الزام heartbeat/reconnect و گزارش سلامت پایه Phase 1 را به Phase 7–8 موکول کنند؛ مرز مالک Session liveness با process/service heartbeat باید در معیارهای Phase 1 و OPS-002 قابل ردیابی باشد. مالک اجرایی heartbeat فرایند/گزارش سلامت پایه Phase 1 هنوز در این بسته تعیین نشده و نباید با OPS-002 یا Session Owner به‌صورت ضمنی پر شود. وضعیت Application Instance Guard فقط از مالک خود مشاهده/گزارش می‌شود؛ scope، lock، رفتار اجرای دوم و stale-lock recovery در GAP-02 پیگیری می‌شوند و OPS-002 مالک سیاست یا سازوکار آن‌ها نیست. آزمون‌ها باید عدم تبدیل failure محلی به healthy کلی و عدم تبدیل یک subsystem failure به shutdown بی‌دلیل را اثبات کنند.

**وضعیت:** پیش‌نویس؛ OPS-002 باز است و مالک اتصال Phase 1 را جایگزین نمی‌کند.
