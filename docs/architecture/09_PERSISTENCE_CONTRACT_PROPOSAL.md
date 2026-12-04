# قرارداد ذخیره‌سازی پایدار — پیش‌نویس

**مالکیت سند:** دوام داده، schema ذخیره‌سازی، transaction و recovery طبق OPS-001؛ نه مالکیت Session یا عملیات زنده.

## OPS1-C01 — مراجع و دامنه
- PROJECT_SPECIFICATION بخش ۸: ذخیره‌سازی و بازیابی.
- OPS-001 در Decision Register: ذخیره‌سازی پایدار.
- DATA-001: schema canonical پیام/داده.
- Evidence Contract، EVID-C03/C04 و BASE-008: هویت/provenance شواهد تحلیلی؛ Persistence فقط reference و metadata را نگهداری می‌کند و identity/family/parent نمی‌سازد.
- SEC-001: طبقه‌بندی و دسترسی.
- Roadmap: Phase 7–8.

## OPS1-C02 — مالکیت یگانه پیشنهادی
- db.py: اتصال/چرخه دسترسی پایگاه داده طبق انتخاب مصوب.
- schema.sql و migrations/: تعریف و تغییر schema ذخیره‌سازی.
- repository.py: عملیات persistence روی مدل canonical.
- checkpoints.py: checkpoint و نقطه بازیابی.
- integrity.py: کنترل سازگاری و تمامیت ذخیره‌شده.

درخت هدف مسیرهای storage/db.py، schema.sql، repository.py، checkpoints.py، integrity.py و migrations/ را دارد. فناوری پایگاه داده تا تصویب OPS-001 انتخاب‌شده تلقی نمی‌شود.

## OPS1-C03 — مرز داده و transaction
- فقط داده canonical و metadata/provenance موردنیاز ذخیره می‌شود.
- schema ذخیره‌سازی نباید مالک schema پیام DATA-001 شود؛ persistence schema آن را مصرف/نگاشت می‌کند.
- transaction، atomicity، uniqueness، migration، rollback و recovery باید صریح باشند.
- duplicate event و replay باید با idempotency و شناسه‌های مصوب کنترل شوند.
- تاریخچه خام، snapshot مشتق‌شده و نتیجه تحلیل از نظر provenance قابل تفکیک باشند.

## OPS1-C04 — امنیت
- secret، رمز MT5 و token در storage عمومی یا backup قابل انتشار قرار نمی‌گیرند.
- ACL، encryption-at-rest، key management، retention و deletion تابع SEC-001 و OPS-001 هستند؛ این سند روش انتخاب نمی‌کند.
- backup نباید تنها نسخه secret یا داده حساس بدون کنترل دسترسی باشد.

## OPS1-C05 — شکاف‌ها و آزمون‌ها
فناوری و schema، migration، crash در transaction، corruption، partial write، backup/restore، retention، disk full، permission denied، idempotent replay و version upgrade باید معیار پذیرش داشته باشند.

**وضعیت:** پیش‌نویس؛ OPS-001 باز است. هیچ database engine، retention یا recovery policy تصویب نمی‌شود.
