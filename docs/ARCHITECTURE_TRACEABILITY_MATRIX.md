# ماتریس ردیابی تصمیم‌ها، نیازمندی‌ها و قراردادهای معماری

**وضعیت:** ابزار کنترل پوشش؛ غیرمرجع برای تصمیم، الزام، وضعیت یا زمان‌بندی.

**قاعده:** وضعیت هر شناسه فقط از [Decision Register](PHASE_0_DECISION_REGISTER.md) خوانده می‌شود؛ در این ماتریس عمداً کپی نشده است. Specification مالک رفتار، Register مالک تصمیم و Roadmap مالک فاز/Gate است. ارجاع معماری فقط مرز فنی را نشان می‌دهد و تصمیم را تصویب نمی‌کند.

## 1. ماتریس کامل شناسه‌های رسمی

| شناسه | مرجع رفتار/دامنه | مرجع معماری موجود | فاز در Roadmap | پوشش یا شکاف قابل پیگیری |
|---|---|---|---|---|
| ENV-001 | PHASE0_REPORT بخش ۱۷؛ Specification بخش ۱ | Runtime، بخش ۲۴ فقط مرز مصرف Session | Phase 0/1 | شواهد محیط محدود به همان محیط آزمون‌شده است؛ شواهد اتصال واقعی را با قرارداد runtime یا تأیید سایر محیط‌ها یکی نکنید. |
| DATA-001 | Specification بخش‌های ۱، ۲ و ۱۴ | Core، بخش‌های ۲–۴؛ Market Data، بخش‌های ۱۲، ۱۶، ۲۰–۲۳ | Phase 1 / Gate 0A | schema نهایی، numeric policy، unknown-field policy، ID lifecycle، compatibility و fixtures هنوز باید در تصمیم مالک تثبیت شوند. |
| SYM-001 | Specification بخش ۱ | Core، بخش‌های ۵–۷؛ Runtime، بخش ۲۴ | Phase 1 / Gate 0A | نام دقیق بروکر، metadata، mapping، transitionها و سیاست Market Watch باید با درخت هدف و API evidence تطبیق داده شوند. |
| TF-001 | Specification بخش ۲ | Market Data، بخش ۱۱؛ Runtime، بخش ۲۵ | Phase 1 / Gate 0A | مجموعه نهایی، نقش‌ها، mapping رسمی MT5 و قواعد session/DST هنوز تصمیم‌گیری می‌شوند. |
| HIST-001 | Specification بخش‌های ۱ و ۲ | Market Data، بخش‌های ۲۰–۲۳ | Phase 1 / Gate 0A | API method، pagination، سقف تاریخچه، oldest available و شواهد پوشش باید مصوب/آزموده شوند. |
| SEC-001 | Specification بخش‌های ۱، ۶، ۸ و ۱۴ | Core، بخش ۳ و ۵؛ Runtime، بخش ۲۴ | Phase 1 / Gate 0A | secret storage، classification، redaction، access، fail-closed و history review هنوز مانع Gate هستند. |
| HIST-002 | Specification بخش ۲ | Market Data، بخش‌های ۱۷–۱۹ | Phase 2 / Gate 0B | thresholdهای freshness/gap/sufficiency و تفاوت بازار بسته/داده مفقود باید با شواهد تعیین شوند. |
| LOOK-001 | Specification بخش ۲؛ target tree: mt5/market_data/adaptive_lookback.py | Market Data، بخش‌های ۱۱ و ۲۰–۲۳ (ارتباط غیرمستقیم) | Phase 2 / Gate 0B | قرارداد مستقل ورودی/خروجی و مرز آن با HIST-001 و HIST-002 در بسته فعلی صریح نیست؛ GAP-03. |
| BASE-001 | Specification بخش ۳؛ target tree: analysis/swings/pivots.py | Core، بخش ۲؛ Runtime، بخش ۲۵.۹ فقط provenance | Phase 2 / Gate 0B | قرارداد اختصاصی pivot/swing، تأیید و repaint هنوز در قرارداد معماری تخصصی تعریف نشده؛ فرمول‌ها فقط در Register/Spec تثبیت می‌شوند. |
| BASE-002 | Specification بخش ۳؛ target tree: analysis/levels/clustering.py, zones.py | Runtime، بخش ۲۵.۹ فقط شواهد | Phase 2 / Gate 0B | مالکیت zone، cluster و provenance باید در قرارداد موتور سطح‌ها تکمیل شود؛ تکرار رأی/شاهد ممنوع. |
| BASE-003 | Specification بخش ۳؛ target tree: analysis/levels/breakouts.py | Runtime، بخش ۲۵.۹ فقط شواهد | Phase 2 / Gate 0B | مرز شکست/شکست کاذب، تأیید و ارتباط با ساختار باید به قرارداد تخصصی متصل شود. |
| BASE-004 | Specification بخش ۳؛ target tree: analysis/common/atr.py, mt5/market_data/validator.py | Market Data، بخش ۱۲؛ Core، بخش ۲ | Phase 2 / Gate 0B | مالک تبدیل قیمت به tick-size و قواعد rounding باید یکتا شود؛ اعتبار ساختاری OHLC با نرمال‌سازی الگوریتمی یکی نیست. |
| BASE-005 | Specification بخش ۳؛ target tree: analysis/levels/touches.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 2 / Gate 0B | هویت لمس مستقل، dedup و ارتباط با سطح مرجع نیازمند قرارداد تخصصی است. |
| BASE-006 | Specification بخش ۳؛ target tree: analysis/trendlines/trendline.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 2 / Gate 0B | اتصال swingها، اعتبار خط و invalidation باید در قرارداد موتور مستقل تعریف شود. |
| BASE-007 | Specification بخش ۳؛ target tree: analysis/trendlines/channel.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 2 / Gate 0B | مالک channel و وابستگی آن به trendline/pivot باید روشن شود؛ یک محاسبه در دو موتور تکرار نشود. |
| BASE-008 | Specification بخش ۳، قرارداد جلوگیری از دوباره‌شماری شواهد؛ target tree: analysis/evidence/* | Runtime، بخش ۲۵.۹ | Phase 2 / Gate 0B | مالک رسمی evidence_id/family/parent و چرخه عمر گراف هنوز باز است؛ GAP-05. |
| ADV-001 | Specification بخش ۳؛ target tree: analysis/structure/bos_choch.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 3 | قرارداد تخصصی BOS/CHoCH و مرز آن با BASE-003 باید تعریف شود. |
| ADV-002 | Specification بخش ۳؛ target tree: analysis/liquidity/sweeps.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 3 | قرارداد sweep و ارتباط آن با liquidity levels باید مستقل و قابل ردیابی شود. |
| ADV-003 | Specification بخش ۳؛ target tree: analysis/order_blocks/detector.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 3 | قرارداد OB و منشأ رویداد/ناحیه باید تکمیل شود؛ از FVG یا sweep مالکیت مشترک نسازد. |
| ADV-004 | Specification بخش ۳؛ target tree: analysis/fair_value_gaps/detector.py | Runtime، بخش ۲۵.۹ فقط provenance | Phase 3 | قرارداد FVG و قواعد اعتبار/ابطال هنوز باید در تصمیم مالک تعیین شوند. |
| ADAPT-001 | Specification بخش ۳، ماتریس انتخاب ابزار و ضد دوباره‌شماری | Runtime، بخش ۲۵.۹ | Phase 3 | selector فقط انتخاب/ارجاع می‌دهد؛ مالک regime/tool matrix، reason codes و fallback باید با موتورهای تخصصی تفکیک شود. |
| CAL-001 | Specification بخش ۳، بندهای تقویم اقتصادی؛ Decision Register ردیف CAL-001 | در بسته معماری قرارداد مستقیمی ندارد | Phase 3 | Specification بررسی دسترسی، timezone، کیفیت/پوشش و رفتار unavailable را الزام می‌کند؛ مرز provider و failure policy باید در قرارداد مستقل تکمیل شود؛ GAP-06. |
| SIG-001 | Specification بخش ۴؛ target tree: signals/scoring.py | Runtime، بخش ۲۵.۹ فقط مرز امتیاز | Phase 4 | scoring feature/weight ownership و عدم دوباره‌شماری باید به قرارداد سیگنال وصل شود؛ GAP-07. |
| SIG-002 | Specification بخش ۴؛ target tree: analysis/multi_timeframe/alignment.py و signals/validation.py | Market Data، بخش ۱۱؛ Runtime، بخش ۲۵.۹ | Phase 4 | باید روشن شود alignment ساختاری با تصمیم conflict matrix چه مرزی دارد؛ GAP-07. |
| SIG-003 | Specification بخش ۴؛ target tree: signals/engine.py, lifecycle.py, validation.py | Runtime، بخش ۲۵.۹؛ Review Register، A.4 | Phase 4 | مالکیت قیمت Entry/SL/TP، signal_id، transition و وضعیت‌های پایانی باید در قرارداد سیگنال واحد تثبیت شود؛ GAP-07/A.4. |
| SIG-004 | Specification بخش ۴؛ target tree: signals/late_entry.py | Runtime، بخش ۲۵.۹؛ Review Register، A.4 | Phase 4 | LATE_ENTRY، WATCH/PREPARING، پیش‌سیگنال و expiry هنوز مرز وضعیت/رویداد و انتقال به SIG-003 می‌خواهد؛ GAP-07/A.4. |
| BT-001 | Specification بخش ۱۰؛ target tree: backtesting/metrics.py | در بسته معماری قرارداد مستقیمی ندارد | Phase 5 | مالک محاسبه metricها و داده ورودی باید از signal engine جدا شود؛ GAP-08. |
| BT-002 | Specification بخش ۱۰؛ target tree: backtesting/costs.py | Core، بخش ۲؛ Review Register، A.4 فقط مرز هزینه | Phase 5 | یک مالک واحد برای spread/commission/swap/slippage و جلوگیری از کسر تکراری لازم است؛ GAP-08. |
| BT-003 | Specification بخش ۱۰؛ target tree: backtesting/walk_forward.py | در بسته معماری قرارداد مستقیمی ندارد | Phase 5 | جداسازی datasetها، leakage، versioning و reproducibility نیازمند قرارداد بک‌تست است؛ GAP-08. |
| BT-004 | Specification بخش ۱۰؛ target tree: backtesting/metrics.py | در بسته معماری قرارداد مستقیمی ندارد | Phase 5 | sample adequacy و رد نتایج ضعیف باید به معیار رسمی Register متصل شود؛ GAP-08. |
| CHART-001 | Specification بخش ۵؛ target tree: chart/adapter.py, object_ids.py, layers.py | در بسته معماری قرارداد مستقیمی ندارد | Phase 6 | ownership چارت، object namespace، عدم دستکاری اشیای دستی و انتخاب چارت نیازمند قرارداد مصرف‌کننده است؛ GAP-09. |
| CHART-002 | Specification بخش ۵؛ target tree: chart/adapter.py و منبع کندل | Market Data، بخش ۱۲؛ Review Register، A.3 | Phase 6 | مرز منبع کندل تحلیل با داده چارت و snapshot/time window باید صریح شود؛ GAP-09. |
| IPC-001 | Specification بخش‌های ۵ و ۷؛ target tree: mql5/Experts, mql5/Include | در بسته معماری قرارداد مستقیمی ندارد | Phase 6 | transport/framing/schema handshake/timeout/reconnect/idempotency و trust boundary باید در قرارداد IPC جدا شود؛ GAP-10. |
| TG-001 | Specification بخش‌های ۶ و ۷؛ target tree: telegram/* | در بسته معماری قرارداد مستقیمی ندارد | Phase 7 | outbox، idempotency، UNKNOWN reconciliation، retry/429 و secret boundary باید به قرارداد تحویل مستقل متصل شوند؛ GAP-11. |
| OPS-001 | Specification بخش ۸؛ target tree: storage/* | در بسته معماری قرارداد مستقیمی ندارد | Phase 7–8 | persistence schema، transaction، migration، integrity، retention و recovery نیازمند قرارداد ذخیره‌سازی است؛ GAP-12. |
| OPS-002 | Specification بخش ۹؛ target tree: monitoring/* و راه‌اندازی برنامه | Runtime، بخش ۲۴ فقط Session boundary | Phase 7–8 | monitoring عملیاتی را از health اتصال Phase 1 تفکیک کنید؛ metrics/logging/alert/restart ownership نیازمند قرارداد است؛ GAP-12. |
| OPS-003 | Specification بخش ۱۲ و اسناد نصب/عملیات موردنیاز | در بسته معماری قرارداد مستقیمی ندارد | Phase 7–8 | نصب، پیکربندی امن، بازیابی و پشتیبانی نیازمند runbook مستقل است؛ GAP-12. |

## 2. شکاف‌های معماری پیشنهادی

شناسه‌های GAP در این ماتریس محلی‌اند و Decision Register ID نیستند. هیچ موردی در این جدول Approved یا مجوز شروع فاز نیست.

| شناسه | شکاف واقعی | پیشنهاد تکمیل | مالک پیشنهادی | وابستگی | معیار بسته‌شدن |
|---|---|---|---|---|---|
| GAP-01 | نامزدهای ماژول در بخش ۷ با درخت هدف Specification هم‌تراز نشده‌اند؛ بعضی فایل‌ها در درخت نیستند و بعضی مسئولیت‌ها با هم قاطی شده‌اند. | ماتریس تطبیق مسئولیت به مسیر موجود در درخت هدف و ثبت شکاف/نیاز به تصمیم؛ هیچ فایل تازه‌ای Approved فرض نشود. | Architecture / SYM-001, DATA-001 | SYM-001, DATA-001, TF-001, HIST-001 | هر مسئولیت یک محل یکتا یا یک شکاف صریح داشته باشد؛ نامزد بدون مالک یا دو مالک متعارض باقی نماند. |
| GAP-02 | Application Instance Guard در درخت هدف و Register مالک رسمی ندارد. | دامنه singleton، رفتار اجرای دوم، scope، lock، stale-lock، crash recovery و owner/due phase به‌عنوان پیشنهاد تصمیم مستقل تعریف شود. | مالک معماری OPS/SEC باید تعیین شود | SEC-001, OPS-002 | یک تصمیم رسمی با مالک، فاز، threat model و آزمون‌های process/crash/lock ثبت شود. |
| GAP-03 | مرز LOOK-001 با دریافت تاریخچه و کیفیت داده صریح نیست. | قرارداد مصرف adaptive lookback را از API pagination و quality evaluator جدا کنید؛ یک owner برای محاسبه window، adapter برای دریافت و quality برای سنجش کفایت. | Market Data / LOOK-001 | HIST-001, HIST-002, DATA-001 | ورودی/خروجی، عدم تغییر خاموش count/range و تست‌های history cap/insufficient data روشن باشد. |
| GAP-04 | Tick quality در برابر DataQuality/History Quality مالک مشخص ندارد. | مدل canonical quality و evaluator مجموعه را از record validator جدا کنید؛ یک evaluator مشترک برای سری‌های candle/tick یا تفکیک مستدل با owner روشن. | Market Data / DATA-001 | DATA-001, HIST-002 | فقط یک schema owner و یک evaluator owner برای هر نوع quality؛ بدون ماژول‌های موازی با مسئولیت تکراری. |
| GAP-05 | evidence_id/evidence_family_id/parent و چرخه عمر provenance در درخت هدف دیده می‌شوند ولی قرارداد نهایی آن‌ها تعیین نشده است. | قرارداد Evidence Identity/Provenance/Graph را پیش از scoring رسمی کنید؛ ساخت شناسه در selector/orchestrator ممنوع بماند. | Evidence subsystem / BASE-008 | DATA-001, BASE-008, ADAPT-001, SIG-001, SIG-002 | identity، parent/family، time semantics، versioning و replay با fixture مستقل آزموده شوند. |
| GAP-06 | CAL-001 در Spec/Architecture پیوند روشن provider و failure boundary ندارد. | قرارداد Calendar Provider و اثر داده موجود/قدیمی/ناموجود را پیشنهاد دهید؛ هیچ provider یا window زمانی را حدس نزنید. | مالک Calendar integration باید تعیین شود | CAL-001, DATA-001, SEC-001 | timezone, provenance, freshness, unavailable behavior و policy مصرف مصوب شوند. |
| GAP-07 | قرارداد سیگنال در معماری فقط به شکل ownership audit آمده است. | قرارداد واحد interface سیگنال بسازید که SIG-001 scoring، SIG-002 conflict، SIG-003 price/lifecycle و SIG-004 timing را جدا کند؛ Spec مرجع رفتار بماند. | Signal Engine / SIG-001..004 | DATA-001, TF-001, HIST-002, ADAPT-001, SIG-001..004 | هر فیلد/status/event یک owner؛ LATE_ENTRY و pre-signal مرزبندی؛ signal_id و lifecycle بدون enum موازی. |
| GAP-08 | بک‌تست contract ندارد و هزینه‌ها ممکن است دوباره محاسبه شوند. | قرارداد data replay, cost model, metrics, split/OOS/walk-forward و sample adequacy بسازید؛ بک‌تست مصرف‌کننده خروجی canonical سیگنال باشد. | Backtesting / BT-001..004 | SIG-001..004, BT-001..004, DATA-001 | یک owner برای هر هزینه/metric؛ عدم look-ahead، provenance و reproducible split آزموده شود. |
| GAP-09 | قرارداد Chart consumer و منبع داده chart در معماری وجود ندارد. | قرارداد Chart Adapter، object identity، manual object protection و source/snapshot boundary بسازید؛ الگوریتم تحلیل در Chart تکرار نشود. | Chart / CHART-001/002 | SIG-003, CHART-001/002, DATA-001 | هر object به canonical output وصل؛ عدم دستکاری اشیای دستی و replay بدون duplicate آزموده شود. |
| GAP-10 | IPC مستقل Python/MQL5 قرارداد transport ندارد. | قرارداد framing، version handshake، correlation, timeout, reconnect, duplicate, partial message و trust boundary بسازید؛ فقط Phase 6. | IPC / IPC-001 | DATA-001, SEC-001, IPC-001 | PoC و fault injection با پیام ناقص/تکراری/دیررس و قطع/وصل؛ schema واحد و no-order boundary. |
| GAP-11 | قرارداد Telegram delivery در معماری موجود نیست. | outbox state, idempotency, UNKNOWN reconciliation, rate-limit/backoff, secret boundary و canonical signal reference را در سند مستقل تعریف کنید. | Delivery / TG-001 | SIG-003, DATA-001, SEC-001, TG-001 | عدم تکرار SENT، reconciliation قبل retry UNKNOWN، تطابق پیام با signal canonical. |
| GAP-12 | storage, operations, installation در معماری از هم تفکیک نشده‌اند. | سه قرارداد مجزا پیشنهاد دهید: persistence/recovery (OPS-001)، runtime observability (OPS-002)، install/runbook (OPS-003). اتصال Phase 1 را با OPS-002 Phase 7–8 یکی نکنید. | مالک‌های Storage/Operations باید تعیین شوند | OPS-001..003, SEC-001, DATA-001 | migration/integrity/recovery، metrics/health، secure install/recovery هرکدام مالک و پذیرش مستقل داشته باشند. |
| GAP-13 | بسته معماری هنوز معیار یکنواخت برای هر قرارداد ندارد. | برای هر قرارداد: scope, owner, inputs, outputs, invariants, status domain, errors, security, versioning, dependencies, evidence, tests, open items. | Architecture governance | DATA-001, SEC-001, all decisions | checklist یکسان، traceable requirement IDs و بازبینی مستقل قبل از پذیرش. |
| GAP-14 | درخت هدف، محل مسئولیت orchestration، Task lifecycle و هماهنگی چندتایم‌فریمی را مشخص نکرده است. | پیش از Phase 1/2 یک application/orchestration boundary طراحی شود؛ مسئولیت scheduler، Task identity، cancellation و event fan-out از MT5 adapter و analysis engine جدا بماند. | Architecture / TF-001 و DATA-001 | TF-001, DATA-001, HIST-001, HIST-002 | هر Task یک مالک lifecycle؛ Session Owner تنها مالک اتصال؛ هیچ فایل یا scheduler موازی بدون اصلاح درخت هدف ایجاد نشود. |

## 3. قاعده نگهداری

- ماتریس، وضعیت رسمی تصمیم‌ها را تکرار نمی‌کند؛ وضعیت فقط در Register است.
- اگر مرجع رفتاری تغییر کند، ماتریس صرفاً لینک/ارجاع را به‌روزرسانی می‌کند.
- اگر قرارداد تصویب شود، قاعده در فایل مالک آن قرار می‌گیرد و این ماتریس فقط ردیابی را حفظ می‌کند.
- هر تغییر باید هم‌زمان ارجاع‌های ورودی/خروجی، target tree و Roadmap را بررسی کند.
- نبودن قرارداد معماری برای یک شناسه به معنی نبود نیازمندی یا مجوز ساخت قرارداد بدون اثرسنجی نیست.
