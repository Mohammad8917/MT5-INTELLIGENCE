# قرارداد هویت و منشأ شواهد تحلیلی — پیش‌نویس

**مالکیت سند:** مرز هویت، وابستگی و provenance شواهد برای BASE-008، ADAPT-001 و مصرف‌کنندگان بعدی؛ نه الگوریتم تشخیص بازار یا امتیازدهی سیگنال.

## EVID-C01 — مراجع و دامنه
- PROJECT_SPECIFICATION بخش ۳، قرارداد جلوگیری از دوباره‌شماری شواهد.
- BASE-008: سطوح مرجع و هم‌پوشانی شواهد.
- ADAPT-001: انتخاب ابزار و کنترل هم‌پوشانی.
- SIG-001/SIG-002: امتیاز و تعارض.
- DATA-001: schema و شناسه‌ها.
- بخش ۲۵.۹ بسته Runtime: قواعد انتقال شواهد.

## EVID-C02 — تطبیق با درخت هدف
درخت هدف مسیرهای analysis/evidence/registry.py، graph.py و provenance.py را نشان می‌دهد. این سه نامزد باید در مرزهای زیر بررسی شوند؛ این تفکیک هنوز تصمیم Approved نیست:
- Registry: هویت/ثبت canonical evidence.
- Graph: رابطه parent/derived-from/family و وابستگی.
- Provenance: منبع داده، زمان، نسخه موتور و بازه ورودی.
هیچ registry یا graph موازی در ADAPT، Orchestrator، Signal یا Backtest ساخته نشود.

## EVID-C03 — اصول هویت شواهد
- evidence_id، evidence_family_id و parent reference مفاهیم جدا هستند؛ جایگزینی یکدیگر ممنوع.
- خروجی مشتق‌شده از یک رویداد مشترک بدون اثبات استقلال، شاهد مستقل شمرده نمی‌شود.
- نام ابزار، نام timeframe یا نوع الگوریتم به‌تنهایی هویت شاهد نیست.
- شناسه باید پایدار، یکتا و قابل بازسازی باشد؛ قواعد تولید و lifecycle تابع DATA-001 و BASE-008 هستند.
- نبود provenance یا family identity باید آشکار شود؛ مصرف‌کننده حق ساخت شناسه جعلی ندارد.

## EVID-C04 — زمان و بازسازی
برای هر شاهد، زمان رخداد، دریافت/مشاهده، تأیید و محاسبه باید قابل تفکیک باشد. داده‌ای که بعد از cutoff تصمیم در دسترس شده، نباید در بازسازی تاریخی آن تصمیم مصرف شود. schema و cutoff رسمی هنوز باز است.

## EVID-C05 — مالکیت مصرف‌کنندگان
- موتور تخصصی: تولید خروجی و ارجاع به شواهد.
- ADAPT-001: انتخاب/رد و ارجاع؛ نه ساخت شاهد جدید.
- Orchestrator: انتقال و تطبیق هویت؛ نه ساخت identity/family/parent.
- SIG-001: امتیازدهی طبق قواعد مصوب؛ نه شمارش تکراری family.
- SIG-002: تعارض؛ نه ایجاد evidence.
- Backtest: replay provenance؛ نه بازنویسی هویت شواهد.
- Signal record / SIG-003: حفظ ارجاع به evidenceهای مصرف‌شده؛ signal_id و lifecycle سیگنال را مالک است، نه evidence_id/family/parent.
- Chart: نمایش و ارجاع به provenance رکورد canonical؛ نه تولید یا تغییر هویت شاهد.
- IPC: انتقال فیلدهای evidence در payload طبق DATA-001؛ نه تفسیر یا تولید هویت.
- Persistence: نگهداری evidence reference و provenance؛ نه تولید identity/family/parent جدید.
- Market Data و Calendar: مالک source provenance خام خود هستند؛ Evidence فقط هویت شواهد تحلیلی مشتق‌شده از آن منابع را طبق BASE-008 مدیریت می‌کند.
- Telegram: signal_id و canonical event/version را طبق SIG/TG/DATA ارجاع می‌دهد؛ تا وقتی evidence_id/family در payload مصوب نشده، مالک/مصرف‌کننده مستقیم Evidence محسوب نمی‌شود.

## EVID-C06 — شکاف‌ها و معیار پذیرش
مالک نهایی registry/graph/provenance، تولیدکننده شناسه، parent/family semantics، اصلاح شواهد پس از history correction، late-arriving data، cutoff، versioning و snapshot هنوز باید در BASE-008/DATA-001 تعیین شوند.

آزمون‌ها باید pivot→trendline/channel، level→touch/BOS، event→sweep/OB/FVG، چند timeframe هم‌پوشان، duplicate family، missing provenance، revised history و replay تاریخی را پوشش دهند.

**وضعیت:** پیش‌نویس؛ هیچ schema، الگوریتم grouping، family rule یا مالک رسمی جدیدی تصویب نمی‌شود.
