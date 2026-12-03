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
11. هر قرارداد باید ۱۳ بُعد پذیرش را پوشش دهد: scope، owner، inputs، outputs، invariants، status domain، errors، security، versioning، dependencies، evidence، tests و open items. پوشش می‌تواند با تعریف در مرجع مالک یا ارجاع دقیق به آن باشد؛ اگر بُعدی واقعاً خارج از دامنه است، باید با N/A و دلیل صریح مشخص شود. حذف خاموش یا تعریف موازی مجاز نیست.
12. یک فایل فقط یک حوزه مسئولیت را مالک می‌شود؛ حوزه‌های مستقل به فایل‌های مستقل تقسیم می‌شوند.

### 4.1. نگاشت چک‌لیست ۱۳‌گانه (GAP-13)

این جدول فقط ردیابی محل پوشش است، نه تعریف دوم قرارداد. شناسه‌های سراسری و حوزه‌ای به بخش‌های فایل مالک اشاره می‌کنند.

**ابعاد مشترک و مرجع یگانه:**
- Status domain: Core §§2.1–2.3 مرجع statusهای مشترک است؛ هر ردیف باید status domain اختصاصی خود را نیز ارجاع دهد، اگر واقعاً تولید/مصرف می‌کند. statusهای Session، کیفیت داده، سیگنال، تحویل و health نباید ادغام شوند. اگر دامنه status اختصاصی ندارد، N/A با دلیل ثبت شود؛ هیچ enum جدیدی برای پرکردن جدول ساخته نشود.
- Errors: Core §3 مرجع مشترک taxonomy/serialization خطاست؛ هر قرارداد بخش خطا/آزمون دامنه‌ای خود را جداگانه ارجاع می‌دهد. طبقه‌بندی، مجازبودن انتشار و fail-closed فقط در Security Contract، SEC-C02 تا SEC-C07 باقی می‌ماند.
- Security: Security Contract، بخش‌های SEC-C02 تا SEC-C07؛ سایر قراردادها مصرف‌کننده‌اند و policy موازی نمی‌سازند.
- Versioning: قرارداد Core، بخش ۴ و DATA-001؛ نسخه اختصاصی الگوریتم/دامنه فقط در مرجع تصمیم مربوط.
- Evidence identity/provenance: Evidence Contract، بخش‌های EVID-C03 و EVID-C04؛ مصرف‌کنندگان فقط ارجاع می‌دهند و شناسه یا family موازی نمی‌سازند. source provenance خام Market Data/Calendar و canonical event/signal ID مالکیت جداگانه دارند؛ آن‌ها را با evidence_id/family یکی نگیرید.

**نگاشت ۱۳ بُعد:** ستون Owner فقط مالک قراردادی/مرجع مسئولیت را نشان می‌دهد؛ مالک رسمی تصمیم از Register و مالک اجرای فنی باید جداگانه تعیین شوند.
Status domain، Errors، Security و Versioning در هر ردیف به مرجع مشترک ارجاع داده شده‌اند؛ این ارجاع به معنی تصویب تصمیم یا انتقال مالکیت نیست. applicability هر status و نسخه اختصاصی باید در بازبینی مستقل همان قرارداد تأیید شود.

| قرارداد | Scope | Owner (مالک قراردادی) | Inputs | Outputs | Invariants | Status domain | Errors | Security | Versioning | Dependencies | Evidence | Tests | Open items |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Core 01 | §§1–2 | §7 (مرز مسئولیت لایه‌ها) | §2، §§5–6 | §2، §§5–6 | §§1–7 | Core §§2.1–2.3؛ §5 connection_status؛ §6.1 چرخه Symbol | Core §3؛ SEC-C07 فقط برای fail-closed/انتشار حساس | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001 | §§7–8 | §7، EVID-C03–C04 (مرجع یگانه هویت/گراف/provenance) | §§2، 10 | §9 |
| Market Data 02 | §§11–13 | §§13، 18، 22 (مالکیت ماژول، validation و adapter) | §§20، 22 | §§21–23 | §§11–12، 16–18، 22 | Core §§2.1–2.3؛ §§17.1–17.4 (Record Validation/Series Quality/Task Execution؛ نگاشت enum تابع DATA-001) | Core §3؛ §§17.4، 21.2، 22.2، 23.2 (خطای منبع/رکورد/کیفیت و محدودیت Adapter) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ §§12.4، 20–21 (مدل/درخواست/پاسخ نسخه‌پذیر) | §§15، 19، 23 | §§12، 17، 21 | §23.2 | §§14، 19، 23.1 |
| Runtime 03 | §§24.1–24.2، 25.1–25.2 | §§24.2، 25.2، 25.8 (Session و Task ownership) | §24.4، §§25.2–25.4 | §24.4، §§25.3–25.4، 25.9 | §24.3، §§25.3–25.6، 25.9 | Core §§2.1–2.3؛ §§24.3، 25.3–25.6، 25.8–25.9 (Session/Task مستقل؛ بدون enum موازی) | Core §3؛ §§24.3–24.6، 25.3–25.7 (خطای Session/Task و پاسخ دیررس) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ §25.9 (انتقال نسخه قرارداد/الگوریتم) | §§24.5، 25.8 | §25.9، EVID-C03–C04 (Orchestrator فقط ارجاع می‌دهد؛ مالک Evidence نیست) | §§24.6، 25.7، 25.10 | §§24.5، 25.8 |
| Signal 04 | SIG-C01–C02 | SIG-C02 | SIG-C03 | SIG-C03 | SIG-C04–C05 | Core §§2.1–2.3؛ SIG-C04 (lifecycle و pre-signal؛ نگاشت نهایی تابع SIG-003/004) | Core §3؛ SIG-C06، C08 (خطا و مرز مصرف/انتقال) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ SIG-C06 | SIG-C01، C07 | SIG-C03، C07؛ EVID-C03–C04 (مالک هویت/provenance؛ Signal فقط مصرف‌کننده) | SIG-C08 | SIG-C07 |
| Backtest 05 | BT-C01–C02 | BT-C02 | BT-C03 | BT-C04 | BT-C05–C06 | Core §2.1 برای وضعیت اجرای run؛ N/A برای lifecycle اختصاصی بک‌تست (در این پیش‌نویس تعریف نشده) | Core §3؛ BT-C03، C07، C08 (ورودی ناقص، محدودیت run و پذیرش) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ BT-C06 (نسخه داده/الگوریتم/پارامتر/run) | BT-C01، C03، C07 | BT-C03، C06؛ EVID-C03–C04 (حفظ provenance سیگنال؛ بدون ساخت هویت موازی) | BT-C08 | BT-C07 |
| Chart 06 | CHART-C01–C02 | CHART-C02 | CHART-C03 | CHART-C03–C04 | CHART-C04–C05 | Core §§2.1–2.3؛ CHART-C04/C06 (خطای نمایش مستقل؛ حق تغییر status canonical ندارد) | Core §3؛ CHART-C06/C07 (خطای نمایش مستقل از canonical signal) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ CHART-C03/C05 (نسخه رکورد و snapshot منبع) | CHART-C01، C05 | CHART-C03، C05؛ EVID-C03–C04 (ارجاع به provenance منبع؛ بدون ساخت هویت موازی) | CHART-C07 | CHART-C07 |
| IPC 07 | IPC-C01–C02 | IPC-C02 | IPC-C02، C04 | IPC-C02، C04 | IPC-C03–C04 | Core §2.1 و Error Contract §3؛ IPC-C02/C04 (transport/version failure؛ status مستقل تعریف نشده) | Core §3؛ IPC-C03–C05 (پیام ناقص/ناسازگار، transport و trust failure) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ IPC-C04 (version handshake و compatibility) | IPC-C01، C04 | EVID-C03–C04 (فقط payload؛ مالکیت با Evidence) | IPC-C05 | IPC-C04 |
| Telegram 08 | TG-C01–C02 | TG-C02 | TG-C03 | TG-C03–C04 | TG-C04–C05 | Core §§2.1–2.3؛ TG-C04 (delivery status مستقل از signal lifecycle) | Core §3؛ TG-C04–C06 (timeout، 429/5xx، UNKNOWN و reconciliation) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ TG-C03/C04 (canonical event/version و idempotency) | TG-C01، C03 | N/A — پیام فعلی signal_id و canonical event/version را ارجاع می‌دهد؛ evidence_id/family در payload آن تعریف نشده است | TG-C06 | TG-C06 |
| Persistence 09 | OPS1-C01–C02 | OPS1-C02 | OPS1-C03 | OPS1-C03 | OPS1-C03–C04 | N/A — status پایدار اختصاصی تعریف نشده؛ خطاها تابع Core §3 و معیارهای OPS1-C05 هستند | Core §3؛ OPS1-C03–C05 (transaction، corruption، partial write و recovery) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ OPS1-C03 (schema/migration version) | OPS1-C01، C03 | EVID-C03–C04 (فقط نگهداری provenance) | OPS1-C05 | OPS1-C05 |
| Observability 10 | OPS2-C01–C02 | OPS2-C02 | OPS2-C02 | OPS2-C02–C03 | OPS2-C03 | OPS2-C03 (ابعاد health مستقل؛ status تجمیعی جایگزین مالک‌ها نیست)؛ status منابع تابع مالک هر زیرسیستم | Core §3؛ OPS2-C02–C04 (health failure، subsystem degradation و logging) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ N/A برای schema/version اختصاصی telemetry در این پیش‌نویس؛ در صورت تعریف تابع OPS-002/DATA-001 | OPS2-C01، C03 | N/A — telemetry عملیاتی مالک هویت شواهد تحلیلی نیست | OPS2-C04 | OPS2-C04 |
| Installation 11 | OPS3-C01–C02 | OPS3-C02 | N/A — runbook رابط داده‌ای runtime نیست | N/A — خروجی آن دستورالعمل اجرایی است، نه payload دامنه | OPS3-C04 | N/A — runbook status runtime تعریف نمی‌کند؛ وضعیت‌ها از مالک Session/Service/Storage خوانده می‌شوند | Core §3؛ OPS3-C04/C05 (خطای راهنما/نصب/بازیابی و گزارش امن) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | OPS3-C03 (نسخه محیط/پیش‌نیازهای راهنما)؛ نسخه schema/runtime نزد مالک مربوط | OPS3-C01–C03 | N/A — runbook منشأ شواهد تحلیلی تولید نمی‌کند | OPS3-C05 | N/A — این پیش‌نویس ساختار راهنمای نهایی را تعیین نمی‌کند؛ محدودیت آن در OPS3-C01 آمده است |
| Calendar 12 | CAL-C01–C02 | CAL-C02 | CAL-C02–C03 | CAL-C02–C03 | CAL-C03–C04 | CAL-C02–C04 (source_status، availability/freshness/unavailable؛ نگاشت دقیق تابع CAL-001 و DATA-001) | Core §3؛ CAL-C03–C05 (unavailable، stale، late update و provider failure) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ CAL-C02/C03 (نسخه/منشأ provider و زمان) | CAL-C01، C04 | CAL-C02–C03 | CAL-C05 | CAL-C04 |
| Evidence 13 | EVID-C01–C02 | EVID-C03، EVID-C05 (هویت و مالکیت مصرف‌کنندگان) | EVID-C03–C05 | EVID-C03–C05 | EVID-C03–C04 | N/A — هویت/provenance شاهد lifecycle status نیست؛ status منبع/مصرف‌کننده نزد مالک همان دامنه می‌ماند | Core §3؛ EVID-C03/C04/C06 (missing provenance، identity و cutoff) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ EVID-C04/C06 (version/cutoff/snapshot؛ جزئیات رسمی هنوز باز) | EVID-C01، C05–C06 | EVID-C03–C04 | EVID-C06 | EVID-C06 |
| Security 14 | SEC-C01–C02 | SEC-C02 | SEC-C03–C04 | SEC-C03، C07 | SEC-C02–C03، C06–C07 | N/A — status امنیتی موازی تعریف نمی‌شود؛ fail-closed در SEC-C07 و خطا در Core §3 | Core §3؛ SEC-C03/C07 (fail-closed و انتشار/عدم انتشار) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ N/A برای schema/version اختصاصی policy امنیتی؛ نسخه تصمیم رسمی در Register | SEC-C01، C05 | SEC-C07 | SEC-C07 | SEC-C08 |
| Analysis Engine 15 | AN-C01–C02 | AN-C02 | AN-C03 | AN-C04 | AN-C02–C04 | Core §§2.1–2.3؛ AN-C03/C04 فقط statusهای مالک را مصرف/منتقل می‌کند | Core §3؛ AN-C07 (خطا و محدودیت موتور تخصصی) | SEC-C02–C07؛ مصرف سیاست مشترک، بدون تعریف محلی | Core §4؛ DATA-001؛ AN-C07 | AN-C01، C06 | AN-C04، EVID-C03–C04 | AN-C07 | AN-C08 |

**قید تکمیل:** N/A فقط برای بُعدی مجاز است که واقعاً در مسئولیت آن قرارداد نیست؛ این مقدار به معنی حذف کنترل نیست. هرجا بُعدی به مرجع مشترک ارجاع داده شده، همان مرجع مالک باقی می‌ماند. این نگاشت تا بازبینی مستقل همه ارجاع‌ها و تأیید پوشش واقعی، به‌تنهایی معیار بستن GAP-13 یا تأیید قراردادها نیست.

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
