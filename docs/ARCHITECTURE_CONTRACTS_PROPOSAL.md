# بسته قراردادهای معماری MT5-INTELLIGENCE

**وضعیت: پیش‌نویس غیرمصوب — Phase 0**

این فایل فهرست و درگاه ورود به بسته قراردادهای معماری است؛ محل تعریف جزئیات فنی نیست. متن بخش‌های سراسری ۱ تا ۲۵ از پیش‌نویس قبلی بدون حذف به سه سند تخصصی منتقل شده است. قراردادهای دامنه‌ای جدید با شناسه‌های بند یکتا و prefix حوزه تعریف می‌شوند تا شماره‌بندی تکراری بین فایل‌ها ایجاد نشود.

## 1. مرجعیت اسناد

| سند | تنها مالکیت آن | خارج از مسئولیت |
|---|---|---|
| README.md | معرفی و نمای کلی | تصمیم فنی و الزام جزئی |
| PROJECT_SPECIFICATION.md | رفتار مورد انتظار محصول | مقدار و وضعیت تصمیم‌های شناسه‌دار |
| PHASE_0_DECISION_REGISTER.md | مقدار، وضعیت، مالک، شواهد و تصویب تصمیم رسمی | تعریف دوباره نیازمندی یا برنامه فاز |
| ROADMAP.md | ترتیب فاز، وابستگی و Gate | تعیین مقدار تصمیم یا schema |
| این بسته قراردادها | مرز اجزا، مالکیت داده، رابط‌ها و قواعد معماری پیشنهادی | تصویب تصمیم رسمی، تغییر نیازمندی یا بستن Gate |
| PHASE0_REPORT.md | گزارش شواهد و ممیزی در زمان ثبت | منبع تصمیم یا قرارداد محصول |
| ARCHITECTURE_TRACEABILITY_MATRIX.md | نقشه ارتباط تصمیم/نیازمندی/قرارداد/فاز و ثبت شکاف | کپی وضعیت تصمیم‌ها یا ایجاد مالک رسمی |
| ARCHITECTURE_REVIEW_REGISTER.md | یافته ممیزی، تعارض، شکاف و پیشنهاد اصلاح | تعریف دوم قرارداد یا تغییر وضعیت تصمیم |

در صورت اختلاف، مرجع مالک همان حوزه حاکم است. اجرای مورد متأثر تا رفع تعارض از مسیر PR مستنداتی متوقف می‌شود. هیچ پیش‌نویسی بر چهار سند Frozen اولویت ندارد.

## 2. قراردادهای سراسری ۱ تا ۲۵

| فایل | محدوده | شناسه بخش |
|---|---|---:|
| [هسته، هویت و اصول مشترک](architecture/01_CORE_CONTRACTS_PROPOSAL.md) | اصول، قرارداد مادر موتور، statusها، خطا، versioning، BrokerContext، SymbolIdentity، مرز لایه‌ها | ۱–۱۰ |
| [داده بازار، تاریخچه و کیفیت](architecture/02_MARKET_DATA_CONTRACTS_PROPOSAL.md) | Timeframe، Candle/OHLC، Tick، DataQuality، HistoryRequest/Response و Adapter | ۱۱–۲۳ |
| [چرخه اتصال و Orchestration](architecture/03_RUNTIME_CONTRACTS_PROPOSAL.md) | Session، مالکیت اتصال، استقلال Task، پاسخ دیررس، تحویل و تجمیع شواهد | ۲۴–۲۵ |

## 3. قراردادهای دامنه‌ای تکمیلی

هر فایل فقط یک مرز حوزه را مالک است. رفتار محصول و مقدار تصمیم‌ها همچنان از Specification و Register می‌آیند.

| فایل | حوزه/تصمیم‌های مرتبط | مالکیت یگانه |
|---|---|---|
| [Signal Contracts](architecture/04_SIGNAL_CONTRACTS_PROPOSAL.md) | SIG-001 تا SIG-004 | رابط موتور سیگنال و تفکیک scoring/conflict/price-lifecycle/timing |
| [Backtest Contracts](architecture/05_BACKTEST_CONTRACTS_PROPOSAL.md) | BT-001 تا BT-004 | replay، cost model، split/walk-forward، metrics و sample adequacy |
| [Chart Consumer](architecture/06_CHART_CONSUMER_CONTRACT_PROPOSAL.md) | CHART-001/002 | نمایش خروجی canonical و مالکیت اشیای چارت |
| [Python/MQL5 IPC](architecture/07_IPC_CONTRACT_PROPOSAL.md) | IPC-001 | transport و مرز اعتماد ارتباط Phase 6 |
| [Telegram Delivery](architecture/08_TELEGRAM_DELIVERY_CONTRACT_PROPOSAL.md) | TG-001 | قالب، outbox، ارسال و reconciliation |
| [Persistence](architecture/09_PERSISTENCE_CONTRACT_PROPOSAL.md) | OPS-001 | ذخیره‌سازی، migration، integrity و recovery داده |
| [Observability](architecture/10_OBSERVABILITY_CONTRACT_PROPOSAL.md) | OPS-002 | پایش عملیاتی بلندمدت؛ جدا از Session Phase 1 |
| [Installation and Recovery](architecture/11_INSTALLATION_AND_RECOVERY_CONTRACT_PROPOSAL.md) | OPS-003 | نصب، پیکربندی امن و runbook بازیابی |
| [Calendar Integration](architecture/12_CALENDAR_INTEGRATION_CONTRACT_PROPOSAL.md) | CAL-001 | provider، event time، freshness و unavailable boundary |
| [Evidence Identity and Provenance](architecture/13_EVIDENCE_CONTRACT_PROPOSAL.md) | BASE-008 و مصرف‌کنندگان | هویت، family، graph و provenance شواهد |
| [Security Contract](architecture/14_SECURITY_CONTRACT_PROPOSAL.md) | SEC-001 | طبقه‌بندی، secret، redaction، access و threat boundary |
| [Analysis Engine Interface](architecture/15_ANALYSIS_ENGINE_INTERFACE_CONTRACT_PROPOSAL.md) | BASE-001..008 و ADV-001..004 | رابط مشترک موتورهای تخصصی بدون تکرار الگوریتم‌ها |

بندهای دامنه‌ای شناسه‌های یکتا مانند SIG-C01 و BT-C01 دارند؛ این شناسه‌ها شناسه رسمی Decision Register نیستند و وضعیت تصمیم را تغییر نمی‌دهند.

## 4. قواعد مالکیت و جلوگیری از هم‌پوشانی

1. هر مفهوم دقیقاً یک مرجع تعریف و یک مالک قراردادی دارد.
2. مصرف‌کننده‌ها فقط به مرجع مالک ارجاع می‌دهند؛ تعریف، enum، schema یا الگوریتم را بازنویسی نمی‌کنند.
3. مالک داده، مالک محاسبه، مالک تصمیم، مالک انتقال وضعیت و مالک نمایش/تحویل مفاهیم جدا هستند.
4. Decision Register مالک رسمی تصمیم است؛ قرارداد معماری نمی‌تواند وضعیت OPEN را به Approved تبدیل کند.
5. Specification مالک رفتار محصول است؛ قرارداد معماری نباید متن رفتاری آن را به شکل نسخه دوم بازنویسی کند.
6. Roadmap مالک تقدم اجراست؛ قرارداد معماری نمی‌تواند موعد فاز یا Gate را تغییر دهد.
7. هر فیلد canonical فقط یک schema owner دارد؛ Adapter فقط تبدیل/اعتبارسنجی در مرز را انجام می‌دهد و schema موازی نمی‌سازد.
8. هر status متعلق به یک دامنه مشخص است؛ وضعیت اجرای موتور، اعتبار رکورد، کیفیت سری، وضعیت تحلیل، تصمیم سیگنال، Session و تحویل اعلان با هم یکی نیستند.
9. نام ماژول پیشنهادی تا زمانی که با درخت هدف Specification تطبیق داده نشده، مجوز ایجاد فایل نیست.
10. هر شکاف باید شناسه ممیزی محلی، مرجع، مالک پیشنهادی، وابستگی، ریسک و معیار بسته‌شدن داشته باشد؛ شناسه محلی، شناسه رسمی Decision Register نیست.
11. هر قرارداد باید scope، owner، inputs، outputs، invariants، status domain، errors، security, versioning، dependencies، evidence، tests و open items داشته باشد.
12. یک فایل فقط یک حوزه مسئولیت را مالک می‌شود؛ حوزه‌های مستقل به فایل‌های مستقل تقسیم می‌شوند.

## 5. بسته‌های پشتیبان ممیزی

- [ماتریس ردیابی تصمیم‌ها و پوشش معماری](ARCHITECTURE_TRACEABILITY_MATRIX.md)
- [دفتر ممیزی هم‌پوشانی و شکاف‌ها](ARCHITECTURE_REVIEW_REGISTER.md)

این دو فایل مکمل‌اند و مالک قرارداد یا تصمیم نیستند. پس از تصویب هر قاعده، متن هنجاری باید فقط در مرجع مالک باقی بماند و این دو فایل صرفاً نتیجه ممیزی و ارجاع را نگه دارند.

## 6. وضعیت و محدودیت تغییر

- این بسته پیش‌نویس است؛ تمام تصمیم‌های OPEN همچنان OPEN می‌مانند.
- هیچ‌یک از چهار سند Frozen، کد، تست، Workflow، Branch Protection، main یا Gateها با این بازآرایی تغییر نمی‌کنند.
- هیچ اتصال، نصب یا Probe واقعی MT5 انجام نشده است.
- انتقال متن به فایل تخصصی به معنی حذف نیست؛ محتوای قبلی در فایل مالک جدید حفظ شده است.
- پذیرش نهایی منوط به بررسی مستقل، تطبیق ارجاع‌ها، ثبت تصمیم‌های رسمی لازم و شواهد پذیرش است.
