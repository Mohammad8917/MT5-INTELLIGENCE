# BASE-001 — مشخصات تشخیص Swing High / Swing Low

- نسخه سند: **0.3**
- وضعیت: **پیش‌نویس اصلاحی؛ تأییدنشده**
- دامنه: طراحی و اعتبارسنجی الگوریتم؛ بدون پیاده‌سازی موتور
- مخزن مرجع: `Mohammad8917/MT5-INTELLIGENCE`
- شاخه مبنا هنگام ایجاد: `main` در commit `da82fb70ce96d22176e7d401c244924d75be1a3b`

> این سند تصمیم BASE-001 را نهایی نمی‌کند. مقادیر L/R، قرارداد بسته‌شدن کندل، سیاست Tick و معیارهای پذیرش هنوز باز هستند. درج این سند به معنی تأیید الگوریتم یا بازشدن مجوز Phase 2 نیست.

## 1. هدف و مرز مسئولیت

BASE-001 فقط اکسترمم‌های هندسی OHLC را به‌صورت Pivot Candidate و سپس Confirmed Pivot تشخیص می‌دهد. تشخیص اهمیت ساختاری، فیلتر نویز، انتخاب Swingهای مناسب برای HH/HL/LH/LL و تولید سیگنال در دامنه این تصمیم نیست.

تفکیک الزامی:

1. **Pivot Detection:** آیا یک کندل طبق قاعده هندسی، کاندید سقف یا کف است؟
2. **Pivot Confirmation:** آیا تمام کندل‌های لازم سمت راست طبق قرارداد داده، بسته و معتبر و قابل مشاهده شده‌اند؟
3. **Pivot Qualification:** آیا پیوت از فیلتر اهمیت/نویز عبور می‌کند؟ این مرحله خارج از BASE-001 و وابسته به تصمیم‌های بعدی، به‌ویژه BASE-004 است.

پیوتی که از فیلتر Qualification عبور نکند، نباید از تاریخچه تشخیص هندسی حذف شود؛ نتیجه هر مرحله جداگانه نگهداری می‌شود.

## 2. ورودی و پیش‌شرط‌ها

ورودی مفهومی شامل این موارد است:

- نماد و هویت دقیق نماد بروکر؛
- تایم‌فریم؛
- توالی کندل‌های OHLC با کلید زمانی پایدار؛
- وضعیت کیفیت/کامل‌بودن هر کندل؛
- مشخصات نماد، از جمله Tick Size، در صورت نیاز به اعتبارسنجی قیمت؛
- پارامترهای نسخه‌دار L و R؛
- نسخه قواعد و نسخه/شناسه مجموعه داده.

کلید پایدار کندل باید با قرارداد DATA-001 سازگار باشد. تا تصویب DATA-001، نام فیلد زمانی و معنای دقیق timestamp نهایی نیست. برای بحث ترتیبی، کندل‌ها را با کلید پایدار منبع مرتب می‌کنیم، نه با index قابل تغییر در آرایه.

هیچ کندل باز، آینده، نامرتب، تکراری یا نامعتبر نباید به‌عنوان شاهد تأیید استفاده شود. تعریف دقیق این وضعیت‌ها و Gap وابسته به DATA-001 و HIST-002 است.

## 3. تعریف ریاضی کاندیدا

فرض کنید کندل کاندید (i) و دو پارامتر صحیح مثبت (L) و (R) باشند. پنجره هندسی شامل کندل‌های ([i-L, i+R]) است. کندل (i) از این پنجره حذف نمی‌شود و مقایسه‌ها فقط با همسایه‌ها انجام می‌شوند.

### 3.1 Swing High Candidate

[
H_i \geq H_{i-k}\quad \forall k\in\{1,\ldots,L\}
]

و

[
H_i > H_{i+k}\quad \forall k\in\{1,\ldots,R\}
]

یعنی High کاندید از تمام Highهای سمت راست اکیداً بیشتر و از Highهای سمت چپ بزرگ‌تر یا مساوی است.

### 3.2 Swing Low Candidate

[
Low_i \leq Low_{i-k}\quad \forall k\in\{1,\ldots,L\}
]

و

[
Low_i < Low_{i+k}\quad \forall k\in\{1,\ldots,R\}
]

یعنی Low کاندید از تمام Lowهای سمت راست اکیداً کمتر و از Lowهای سمت چپ کوچک‌تر یا مساوی است.

### 3.3 سیاست تساوی پیشنهادی

نامتقارن‌بودن مقایسه‌ها عمدی است: در یک plateau متوالی با مقدار اکسترمم برابر، آخرین کندل plateau که شرایط سمت راست را دارد نماینده می‌شود. این سیاست باید برای High و Low به‌صورت متقارن اعمال شود.

این سیاست هنوز **پیشنهاد** است و نیازمند تصویب نگه‌دارنده پروژه است. اگر داده/کندل‌های لازم ناقص باشند، نتیجه «عدم پیوت» نیست؛ نتیجه نامشخص/مسدود است.

### 3.4 بررسی مستقل High و Low

High و Low هر کندل مستقل بررسی می‌شوند. یک کندل بزرگ ممکن است هم‌زمان کاندید Swing High و Swing Low باشد. BASE-001 هیچ‌یک را صرفاً به علت رنگ یا جهت بدنه کندل حذف نمی‌کند. نحوه استفاده بعدی از دو پیوت هم‌زمان خارج از این تصمیم است.

## 4. Candidate، Pending و Confirmation

وضعیت محاسباتی یک پنجره باید دست‌کم میان این حالت‌ها تمایز بگذارد:

- `CANDIDATE`: مرحله آغازین stream ارزیابی پس از اعتبارسنجی مرکز و L شاهد چپ و برقرار بودن هندسه سمت چپ است؛ هنوز هیچ مشاهدهٔ slot سمت راست در stream این Pivot ثبت نشده است. وجود slot یا کندل راست در snapshot منبع با این وضعیت تناقض ندارد؛ تعریف دقیق در بخش 4.1 آمده است.
- `PENDING_CONFIRMATION`: مشاهدهٔ دست‌کم یک slot سمت راست در stream ثبت شده است، اما هنوز R شاهد متوالیِ بسته و معتبر تکمیل نشده‌اند؛ slot باز فقط وضعیت انتظار را ثبت می‌کند و شاهد هندسی محسوب نمی‌شود؛ جزئیات در بخش 4.1 آمده است.
- `CONFIRMED`: شرط هندسی برقرار است و همه شواهد لازم معتبر و واجد شرایط‌اند.
- `NO_PIVOT`: پنجره کامل و معتبر بررسی شده، اما شرط هندسی برقرار نیست.
- `WAITING_FOR_CENTER_CLOSE`: منبع lifecycle کندل مبدأ را صریحاً `OPEN` اعلام کرده و کیفیت داده موقت قابل‌اعتماد است؛ تا بسته‌شدن کندل ارزیابی هندسی قطعی انجام نمی‌شود. این وضعیت به‌خودی‌خود داده خراب نیست.
- `BLOCKED_DATA`: داده مفقود، ناسازگار، تکراری، نامرتب، کیفیت نامعتبر یا Gap مانع نتیجه قطعی است؛ علت دقیق جداگانه ثبت می‌شود و الزاماً به معنی خرابی داده نیست.
- `INSUFFICIENT_HISTORY`: کندل‌های لازم سمت چپ یا سابقه موردنیاز در دسترس نیستند.

این‌ها وضعیت ارزیابی‌اند؛ وضعیت جاری از تاریخچه رویدادها و نسخه داده بازسازی می‌شود. تعریف نهایی status code و علت‌های مسدودشدن به DATA-001/HIST-002 وابسته است.


### 4.1 قرارداد عملیاتی Candidate و Pending Confirmation

برای جلوگیری از ابهام، «کاندیدا» فقط یک حدس ناشی از دیدن یک سقف/کف موقت نیست. وضعیت‌ها با این قرارداد ارزیابی می‌شوند:

**پیش‌شرط ارزیابی مرکز و تفکیک وضعیت باز از کیفیت داده:**

- اگر منبع DATA-001 lifecycle کندل مبدأ را صریحاً `OPEN` اعلام کند، کیفیت داده موقت قابل‌اعتماد باشد، L تاریخچه چپ کافی باشد و مانع کیفیت/Gap/ترتیب وجود نداشته باشد، وضعیت ارزیابی `WAITING_FOR_CENTER_CLOSE` است. اگر L ناکافی باشد `INSUFFICIENT_HISTORY` و اگر مانع داده‌ای وجود داشته باشد `BLOCKED_DATA` طبق تقدم بخش 6.5 انتخاب می‌شود. هیچ Candidate هندسی منتشر نمی‌شود و High/Low موقت مصرف نمی‌شود؛ این وضعیت مستقل از `BLOCKED_DATA` است.
- lifecycle کندل و کیفیت داده دو محور مستقل‌اند: `bar_state=OPEN` و `data_quality=VALID_PARTIAL` در برابر `bar_state=CLOSED` و `data_quality=VALID_FINAL`. نام دقیق فیلدها تا DATA-001 باز است.
- اگر OHLC ناقص/نامعتبر، timestamp ناسازگار، ترتیب خراب یا metadata نامعتبر باشد، وضعیت `BLOCKED_DATA` با علت دقیق مانند `INVALID_OHLC`، `INVALID_TIMESTAMP` یا `INVALID_METADATA` است؛ نباید با برچسب انتظار بسته‌شدن پنهان شود.
- اگر کندل مورد انتظار اصلاً وجود ندارد، مسئله Gap/داده مفقود است، نه کندل باز؛ علت مربوط به `MISSING_EXPECTED_BAR` یا `GAP_UNRESOLVED` در `BLOCKED_DATA` ثبت می‌شود. پیش از موعد انتظار، پنجره می‌تواند Pending بماند.
- اگر وضعیت OPEN و کیفیت نامعتبر هم‌زمان گزارش شوند، کیفیت نامعتبر اولویت مانع استفاده دارد: خروجی `BLOCKED_DATA` با علت کیفیت نامعتبر است و lifecycle=OPEN نیز metadata مستقل می‌ماند.
- پس از اعلام بسته‌شدن، کندل باید با OHLC نهایی و metadata نهایی دوباره اعتبارسنجی شود. تغییر وضعیت OPEN به CLOSED به‌تنهایی تضمین‌کننده معتبر بودن کندل نیست.
- تا زمانی که lifecycle یا quality از منبع قابل تشخیص نباشد، وضعیت `BLOCKED_DATA` با علت `BAR_STATE_OR_QUALITY_UNKNOWN` مناسب‌تر از حدس‌زدن `WAITING_FOR_CENTER_CLOSE` است.

با بسته‌شدن کندل مبدأ، `WAITING_FOR_CENTER_CLOSE` خاتمه می‌یابد و OHLC نهایی دوباره اعتبارسنجی می‌شود. اگر معتبر باشد ارزیابی هندسی آغاز می‌شود؛ در غیر این صورت `BLOCKED_DATA` با علت کیفیت ثبت می‌شود.

**مثال تفکیک وضعیت مرکز:**

فرض کنید کندل C3 قرار است مرکز Pivot باشد:
- حالت A: منبع صریحاً C3 را `OPEN` گزارش می‌کند و OHLC موقت قابل‌خواندن است. خروجی `WAITING_FOR_CENTER_CLOSE` است؛ High/Low موقت C3 مصرف نمی‌شود.
- حالت B: منبع C3 را `CLOSED` گزارش می‌کند، اما High برابر NaN یا timestamp آن ناسازگار است. خروجی `BLOCKED_DATA/INVALID_OHLC` یا `BLOCKED_DATA/INVALID_TIMESTAMP` است؛ هرگز `WAITING_FOR_CENTER_CLOSE` نیست.
- حالت C: C3 بسته و معتبر است، اما کندل مورد انتظار بعدی در توالی وجود ندارد. پیش از موعد مورد انتظار وضعیت می‌تواند `PENDING_CONFIRMATION` باشد؛ پس از عبور از موعد مصوب، `BLOCKED_DATA/MISSING_EXPECTED_BAR` یا `GAP_UNRESOLVED` است.

این سه حالت نباید با یک status/reason واحد ادغام شوند.

**CANDIDATE (مرحله آغازین کاندیدای موقت):**
- کندل مبدأ و L کندل سمت چپ بسته و معتبرند و شرط هندسی سمت چپ برقرار است.
- در این وضعیت هنوز هیچ مشاهدهٔ slot سمت راستی در stream ارزیابی این Pivot ثبت نشده است؛ بنابراین CANDIDATE مرحله آغازین ثبت/ارزیابی است، نه ادعای نبودن داده سمت راست در منبع.
- داده سمت راست ممکن است از قبل در snapshot منبع موجود باشد؛ تا زمانی که مشاهدهٔ lifecycle اولین slot راست با انتقال مستقل M10 در stream ثبت نشده، وضعیت آغازین CANDIDATE مجاز است. M10 این مشاهده را حتی اگر slot صریحاً OPEN باشد ثبت می‌کند؛ OPEN بودن به معنی مصرف OHLC برای هندسه نیست.
- هیچ شاهد راستِ بسته و معتبرِ شناخته‌شده‌ای نباید شرط هندسی را نقض کرده باشد. اگر چنین شاهد ناقضی از قبل در ورودی ارزیابی شناخته شده است، مسیر رد متناظر باید اجرا شود و CANDIDATE ثبت نشود.
- CANDIDATE مرحله‌ای گذرا در زنجیره append است؛ با ثبت مشاهدهٔ اولین slot راست، از طریق M10 به PENDING_CONFIRMATION می‌رود. اگر slot بسته و معتبر باشد، در شمار شاهدهای واجد شرایط منظور می‌شود؛ اگر OPEN باشد، فقط انتظار را ثبت می‌کند و شمار شاهدهای واجد شرایط را افزایش نمی‌دهد.

**PENDING_CONFIRMATION:**
- مشاهدهٔ lifecycle حداقل یک slot سمت راست در stream ارزیابی Pivot ثبت شده، اما هنوز R شاهد متوالیِ بسته و معتبر تکمیل نشده‌اند. slot بسته و معتبر یک شاهد واجد شرایط است؛ slot صریحاً OPEN فقط وضعیت Pending را ایجاد/حفظ می‌کند و High/Low آن برای رد یا تأیید هندسی مصرف نمی‌شود.
- CANDIDATE و PENDING_CONFIRMATION هر دو غیرقطعی‌اند و هیچ‌کدام نباید به‌عنوان Swing تأییدشده، مبنای سطح قطعی یا سیگنال ورود استفاده شوند.
- «مشاهده‌شدن slot» یعنی ثبت وضعیت lifecycle آن در زنجیره ارزیابی، نه صرفاً وجود رکورد در snapshot؛ این ثبت می‌تواند OPEN یا CLOSED باشد. فقط slot بسته و معتبر به‌عنوان شاهد هندسی پذیرفته و در شمار R منظور می‌شود. بنابراین M04 می‌تواند مرحله آغازین را ثبت کند و M10 مشاهدهٔ نخستین slot را حتی در حالت OPEN به Pending ببرد؛ M14 فقط پس از تکمیل R شاهد واجد شرایط، تأیید می‌کند.

**رد فوری کاندیدا:** هر شاهد سمت راست که بسته و معتبر باشد و نامساوی لازم را نقض کند، همان لحظه کاندیدا را به `NO_PIVOT` می‌برد؛ منتظر تکمیل بقیه R کندل نمی‌مانیم. برای Swing High، هر High سمت راست بزرگ‌تر یا مساوی High کاندید، شرط اکید سمت راست را نقض می‌کند. برای Swing Low، هر Low سمت راست کوچک‌تر یا مساوی Low کاندید شرط اکید سمت راست را نقض می‌کند. برابری در سمت چپ طبق فرمول مجاز است.

**کندل باز سمت راست:** High/Low کندل باز هرگز برای رد یا تأیید هندسی مصرف نمی‌شود؛ آن کندل فقط شاهدِ هنوز واجد شرایط نشده است و وضعیت را Pending نگه می‌دارد. اگر یک کندل باز پس از بسته‌شدن به تناقض برسد، کاندید در همان ارزیابی به `NO_PIVOT` می‌رود. اگر بسته و معتبر شود و شرط را حفظ کند، شمار شاهدهای واجد شرایط افزایش می‌یابد.

**داده سمت راست مفقود یا نامعتبر:** نبودن کندل بعدی قبل از آن‌که طبق قرارداد منبع انتظار بسته‌شدنش برسد، کمبود شاهد و Pending است. اگر طبق DATA-001/HIST-002 زمان/ترتیب مورد انتظار گذشته باشد و کندل لازم موجود نباشد، یا timestamp/ترتیب/OHLC آن نامعتبر باشد، نتیجه `BLOCKED_DATA` است، نه Pending و نه NO_PIVOT. تعیین اینکه «زمان انتظار گذشته» دقیقاً چه زمانی است، وابسته به DATA-001/HIST-002 می‌ماند.

**تکمیل تأیید:** فقط وقتی دقیقاً R کندل سمت راستِ متوالی در توالی canonical، بسته، معتبر و واجد شرایط باشند و هیچ‌یک نامساوی را نقض نکند، Candidate به `CONFIRMED` می‌رود. وجود کندل باز بعد از آن‌ها مانع تأیید نیست؛ اما جایگزین هیچ‌یک از R شاهد لازم نمی‌شود. اگر Gap یا کندل حذف‌شده پیوستگی توالی را مبهم کند، تأیید ممنوع و وضعیت BLOCKED_DATA است.

#### مثال عملی Candidate / Pending

برای Swing High با (L=2)، (R=2)، Highهای C1..C3 برابر `[100, 104, 110]) و هر سه کندل بسته و معتبرند:
- تا پیش از بسته‌شدن C3: وضعیت `WAITING_FOR_CENTER_CLOSE` است و C3 قابل Candidate شدن نیست.
- پس از بسته‌شدن C3 و پیش از مشاهده C4: C3 در وضعیت `CANDIDATE` است.
- اگر C4 باز باشد و High موقت آن 108 باشد: C3 در `PENDING_CONFIRMATION` می‌ماند؛ مقدار 108 برای رد/تأیید مصرف نمی‌شود.
- اگر C4 بسته شود و High آن 109 باشد: یک شاهد معتبر سمت راست داریم؛ C3 Pending می‌ماند.
- اگر C5 بسته شود و High آن 107 باشد: دو شاهد معتبر سمت راست کامل‌اند؛ C3 Confirmed می‌شود.
- اگر High بسته‌شده C4 برابر 110 یا 111 باشد: شرط اکید سمت راست نقض شده و C3 فوراً `NO_PIVOT` می‌شود؛ منتظر C5 نمی‌مانیم.
- اگر C4 بسته‌شده 109 باشد ولی C5 مورد انتظار طبق قرارداد داده مفقود/نامعتبر باشد: C3 `BLOCKED_DATA` می‌شود، نه Confirmed.

برای Swing Low، مثال قرینه است: Low کاندید 98؛ هر Low سمت راستِ بسته و معتبر با مقدار 98 یا کمتر، کاندید را فوراً رد می‌کند.

## 5. زمان‌ها: وقوع، مرز اسمی، دسترسی و مشاهده

این زمان‌ها نباید یکی فرض شوند:

| فیلد مفهومی | معنا |
|---|---|
| `pivot_bar_key` | شناسه پایدار کندلی که اکسترمم در آن رخ داده است؛ قالب نهایی تابع DATA-001 |
| `event_time` | زمان وقوع/زمان کندل مبدأ طبق معنای timestamp مصوب DATA-001 |
| `nominal_bar_close_time` | مرز پایان اسمی کندل طبق تقویم تایم‌فریم/سشن |
| `source_available_time` | زمان اعلام‌شده یا قابل اثباتی که داده بسته از منبع قابل دریافت شده است |
| `observed_time` | زمان دریافت/مشاهده داده توسط برنامه |
| `confirmation_recorded_at` | زمان ثبت رویداد تأیید در سیستم |

`nominal_bar_close_time` به‌تنهایی اثبات نمی‌کند که داده در همان لحظه در دسترس بوده است. دریافت کندل بعدی نیز بدون قرارداد کیفیت و وضعیت بسته‌شدن، به‌تنهایی اثبات کافی نیست.

**ممنوع:** استفاده از رابطه ساده `confirming_bar_time + timeframe` به‌عنوان زمان قطعی تأیید در بک‌تست یا اجرای زنده.

تا تعیین قرارداد بسته‌شدن/دسترس‌پذیری در DATA-001 و قواعد Gap و داده دیررس در HIST-002، زمان قطعی تأیید و `earliest_known_time` تصویب نمی‌شوند. در داده تاریخی فاقد timestamp دریافت، زمان واقعی دسترسی نباید جعل یا از OHLC استنتاج شود.

## 6. اصلاح داده و تاریخچه Append-only

### 6.1 رویدادها تغییرناپذیرند

رکورد رویداد پس از ثبت قابل ویرایش یا حذف نیست. وضعیت جاری از کاهش/بازپخش رویدادها (event projection) ساخته می‌شود؛ نه با تغییر رکورد قدیمی.

انواع رویداد پیشنهادی:

- `PIVOT_HISTORY_INSUFFICIENT` — ورود به `INSUFFICIENT_HISTORY`؛ کمبود تاریخچه چپ، نه Gap داخلی.
- `PIVOT_CANDIDATE_OBSERVED`
- `PIVOT_CONFIRMATION_PENDING`
- `PIVOT_CONFIRMED`
- `PIVOT_REJECTED` — رد Pivot تأییدنشده و انتقال به `NO_PIVOT`؛ از `UNSEEN` فقط در صورت وجود دست‌کم یک شاهد چپ یا راستِ بسته/معتبر که نامساوی متناظر را نقض کند (M42)، یا از وضعیت‌های دیگر طبق ماتریس مجاز است.
- `PIVOT_EVALUATION_BLOCKED` — انتقال به `BLOCKED_DATA` با reason مشخص.
- `PIVOT_WAITING_FOR_CENTER_CLOSE` — انتقال به وضعیت انتظار lifecycle.
- `DATA_REVISION_DETECTED`
- `PIVOT_REEVALUATION_COMPLETED` — رویداد audit-only و بدون تغییر projection.
- `PIVOT_INVALIDATED` — فقط باطل‌کردن Pivotی که پیش‌تر در وضعیت جاری `CONFIRMED` بوده است.
- `PIVOT_GENERATION_REOPENED` — آغاز generation تازه با وضعیت اولیه غیرنهایی مشخص.
- `PIVOT_GENERATION_REJECTED` — آغاز و خاتمه اتمیک generation تازه با `NO_PIVOT`، وقتی داده مؤثر جدید و معتبر از وضعیت terminal نشان می‌دهد شرط هندسی برقرار نیست (M43/M44).
- `PIVOT_GENERATION_CONFIRMED` — آغاز اتمیک generation تازه از `NO_PIVOT` با داده مؤثر جدید و معتبر، وقتی L و R کامل و تمام شروط هندسی برقرارند؛ همان رویداد generation جدید را در `CONFIRMED` قرار می‌دهد (M46).
- `PIVOT_RECONFIRMED` — تأیید Pivot در یک generation پس از invalidation؛ این رویداد هم برای آغاز اتمیک نسل جدید در حالت تأیید مستقیم از INVALIDATED و هم برای تکمیل همان نسلِ قبلاً بازشده از PENDING_CONFIRMATION استفاده می‌شود.
- `PIVOT_SUPERSEDED` — پایان وضعیت جاری با رابطه جانشینی صریح.

`DATA_REVISION_DETECTED` فقط در جریان مستقل revision داده ثبت می‌شود و رویداد انتقال وضعیت Pivot نیست؛ بنابراین `stream_sequence` یا `state_version` هیچ Pivot را تغییر نمی‌دهد. این رویداد شناسه revision و provenance منبع را ثبت می‌کند و می‌تواند trigger بازبینی پنجره‌های متأثر باشد. در جریان هر Pivot، نتیجه بازبینی با `PIVOT_REEVALUATION_COMPLETED` (audit-only) یا یکی از رویدادهای انتقال ماتریس ثبت می‌شود. نام `PIVOT_REVISION_DETECTED` در این قرارداد استفاده نمی‌شود. شناسه revision سراسری به‌تنهایی هویت رویداد Pivot را تغییر نمی‌دهد.

- `PIVOT_REJECTED` از `UNSEEN` فقط در M42 و با وجود دست‌کم یک شاهد چپ یا راستِ بسته/معتبرِ ناقض نامساوی هندسی متناظر مجاز است؛ همچنین از وضعیت‌های دیگر فقط طبق ماتریس به `NO_PIVOT` می‌رود. این رویداد فقط رد Pivot تأییدنشده است و invalidation نیست.
- `PIVOT_INVALIDATED` فقط از وضعیت جاری `CONFIRMED` به `INVALIDATED` مجاز است و به confirmation/generation باطل‌شده ارجاع می‌دهد. استفاده از آن برای `PENDING_CONFIRMATION` ممنوع است.
- `PIVOT_RECONFIRMED` فقط برای تأیید یک generation پس از invalidation مجاز است: یا مستقیم از `INVALIDATED` به `CONFIRMED` با ایجاد اتمیک generation بعدی (M34)، یا از `PENDING_CONFIRMATION` در generationای که قبلاً با `PIVOT_GENERATION_REOPENED` آغاز شده به `CONFIRMED` بدون افزایش دوباره generation_no (M41). در هر دو حالت شرط هندسی L سمت چپ و R شاهد راست باید کامل، متوالی، بسته، معتبر و بدون نقض باشد و رویداد به generation/confirmation باطل‌شده متصل شود.
- `PIVOT_GENERATION_REJECTED` فقط در M43/M44 از `INVALIDATED` یا `NO_PIVOT`، با fingerprint مؤثر جدید و داده معتبر، هنگامی مجاز است که نامساوی هندسی سمت چپ یا راست نقض شده باشد؛ همان append نسل جدید را ایجاد و با NO_PIVOT خاتمه می‌دهد.
- `PIVOT_GENERATION_CONFIRMED` فقط در M46 از `NO_PIVOT` با fingerprint مؤثر جدید، داده معتبر، مرکز بسته و L/R کامل و بدون نقض مجاز است؛ همان append generation تازه را ایجاد و در `CONFIRMED` قرار می‌دهد، `parent_generation_id` را به generation ردشده قبلی و `invalidates_generation_id` را به null متصل می‌کند.
- `PIVOT_SUPERSEDED` فقط با رابطه جانشینی صریح و مرجع به Pivot جانشین پذیرفته می‌شود.
- باطل‌شدن یک پیوت الزاماً به معنی وجود پیوت جایگزین نیست.
- رکورد `PIVOT_CONFIRMED` اولیه دست‌نخورده می‌ماند؛ رویدادهای بعدی وضعیت جاری را تغییر می‌دهند.

### 6.2 هویت و نسخه‌ها

حداقل باید این شناسه‌ها از هم تفکیک شوند:

- `pivot_id`: هویت منطقی کاندید (نماد، تایم‌فریم، کلید کندل مبدأ، نوع High/Low و نسخه قواعد؛ روش دقیق تولید شناسه باید deterministic باشد).
- `event_id`: شناسه یکتای هر رویداد append-only.
- `data_revision_id`: نسخه مجموعه داده‌ای که ارزیابی بر اساس آن انجام شده است.
- `algorithm_version`: نسخه دقیق قواعد/پارامترهای تشخیص.

اگر یک کاندید با داده اصلاح‌شده دوباره تأیید شود، رویداد تأیید جدید ثبت می‌شود؛ رویداد قدیمی بازنویسی نمی‌شود. اگر کاندید مبدأ تغییر کند، پیوت جدید هویت منطقی جدید می‌گیرد.


### 6.2.1 قرارداد هویت منطقی Pivot و پارامترها

`pivot_id` باید deterministic و وابسته به تنظیمات هندسی باشد. دو اجرای متفاوت با L/R یا سیاست‌های هندسی متفاوت نباید یک هویت منطقی مشترک تولید کنند.

تعریف پیشنهادی:

```text
parameter_set_id = SHA256(canonical_parameter_manifest)

pivot_id = SHA256(canonical_pivot_identity)
```

`canonical_parameter_manifest` حداقل شامل این موارد است:
- `L` و `R` به‌صورت عدد صحیح؛
- شناسه/نسخه سیاست تساوی High و Low؛
- شناسه سیاست نمایش و مقایسه قیمت؛
- شناسه نسخه قواعد هندسی و semantics مربوط به Candidate/Confirmation.

اگر پارامترها جداگانه نگهداری شوند، مقدارهای L و R باید مستقیماً در هویت Pivot وارد شوند. اگر `parameter_set_id` استفاده شود، باید content-addressed باشد؛ یعنی هر تغییر در L، R یا هر پارامتر مؤثر، شناسه جدید بسازد. شناسه دستی قابل‌تغییر یا نامی مانند `default` کافی نیست.

`canonical_pivot_identity` حداقل شامل شناسه canonical نماد بروکر، timeframe، کلید پایدار کندل مبدأ، نوع Pivot (`HIGH` یا `LOW`)، `parameter_set_id` و نسخه الگوریتم هندسی است. `data_revision_id` در هویت منطقی Pivot قرار نمی‌گیرد؛ اصلاح داده باید همان کاندید منطقی را در تاریخچه رویدادها اصلاح/باطل کند، نه اینکه با هر revision هویت تازه بسازد.

**مثال:** نماد و کندل مبدأ و نوع Pivot یکسان باشند:
- اجرای A با (L=2,R=2) شناسه `parameter_set_id=A) و `pivot_id=P_A) تولید می‌کند.
- اجرای B با (L=3,R=2) شناسه `parameter_set_id=B) و `pivot_id=P_B) تولید می‌کند.
- چون manifest متفاوت است، (P_A \ne P_B). نتیجه دو اجرا نباید با هم overwrite یا به‌عنوان یک Pivot واحد deduplicate شود.

**آزمون مورد انتظار T29:** اجرای fixture یکسان با L/R یکسان و manifest یکسان در دو process باید `parameter_set_id` و `pivot_id` یکسان تولید کند. تغییر فقط L از 2 به 3، یا تغییر فقط R از 2 به 3، یا تغییر سیاست تساوی/مقایسه باید هر دو شناسه مرتبط را تغییر دهد. تغییر صرفاً data_revision نباید pivot_id را تغییر دهد.

### 6.2.2 قرارداد generation و چرخه عمر آن

این بخش قرارداد پیشنهادی است و هیچ تصمیم وابسته‌ای را تصویب نمی‌کند.

- `pivot_id` هویت منطقی ثابتِ نماد canonical، timeframe، کلید کندل مبدأ، نوع HIGH/LOW، parameter_set_id و algorithm_version است؛ revision داده یا generation آن را تغییر نمی‌دهد.
- هر `pivot_id` دنباله generation مستقل دارد. `generation_no` از 1 شروع و فقط در append اتمیکِ آغاز generation افزایش می‌یابد؛ شمارنده محلی worker و زمان دیواری ممنوع است.
- generation نخست با اولین رویداد ارزیابی state-changing پذیرفته‌شده برای Pivot ایجاد می‌شود؛ از جمله `PIVOT_HISTORY_INSUFFICIENT`، `PIVOT_WAITING_FOR_CENTER_CLOSE`، `PIVOT_EVALUATION_BLOCKED`، `PIVOT_CANDIDATE_OBSERVED` یا `PIVOT_REJECTED` در مسیر M42. generationهای بعدی فقط از مسیرهای آغاز generation در ماتریس ساخته می‌شوند: M29–M38 و M43–M46. در M42، M43 و M44 generation ایجاد و در همان event با `NO_PIVOT` پایان می‌یابد؛ در M46 generation ایجاد و در همان event به `CONFIRMED` می‌رسد. `generation_created_at` و زمان پایان در مسیرهای terminal هر دو زمان ثبت همان event هستند. `PIVOT_REEVALUATION_COMPLETED` audit-only generation ایجاد نمی‌کند. زمان generation زمان ثبت event آغازگر است، نه زمان وقوع بازار یا revision_effective_time.
- `triggering_transition_identity` ابتدا و با domain prefix مستقل از canonical tuple قصد انتقال ساخته می‌شود: `event_type`، `pivot_id`، `from_state`/`to_state`، `algorithm_version`، `parameter_set_id`، expected previous state/transition و `effective_window_fingerprint`. این identity نباید شامل `generation_id`، `event_id`، `idempotency_key`، stream sequence، زمان اجرا یا provenance باشد.
- هنگام آغاز generation، `generation_id` از SHA-256 با domain prefix مستقل و canonical tuple شامل `pivot_id`، `generation_no`، `parent_generation_id` (برای نسل اول null)، `triggering_transition_identity` و `effective_window_fingerprint` ساخته می‌شود. سپس `canonical_event_identity` با درج generation_id نهایی ساخته و `idempotency_key`/`event_id` از آن مشتق می‌شوند. در M34 و M42 این ترتیب مانع چرخه وابستگی است؛ در انتقال‌های generation موجود، همان generation_id جاری در event identity استفاده می‌شود.
- generation تا وقتی وضعیت آن `CANDIDATE`، `PENDING_CONFIRMATION`، `WAITING_FOR_CENTER_CLOSE`، `INSUFFICIENT_HISTORY`، `BLOCKED_DATA` یا `CONFIRMED` است فعال می‌ماند. چند اصلاح تاریخی در یک generation فعال، همان نسل را reevaluate می‌کند؛ هر revision یا worker run به‌تنهایی نسل جدید نمی‌سازد.
- generation فقط با انتقال پذیرفته‌شده به `NO_PIVOT`، `INVALIDATED` یا `SUPERSEDED` پایان می‌یابد. `generation_ended_at` زمان ثبت همان رویداد پایانی است. eventهای نسل پایان‌یافته immutable هستند.
- `PIVOT_REJECTED` از UNSEEN فقط در مسیر M42 یک generation را ایجاد و همان لحظه با `NO_PIVOT` خاتمه می‌دهد؛ در M09/M11/M15/M22/M27 نیز generation فعال جاری را با `NO_PIVOT` خاتمه می‌دهد. اگر بعداً داده مؤثر تغییر کند، generation بعدی با `PIVOT_GENERATION_REOPENED` یا در صورت اثبات فوری عدم Pivot با `PIVOT_GENERATION_REJECTED` آغاز می‌شود؛ رویداد رد قبلی حذف یا بازنویسی نمی‌شود.
- `PIVOT_INVALIDATED` فقط generation جاری CONFIRMED را خاتمه می‌دهد و باید `invalidates_generation_id` و confirmation event/generation دقیق را ارجاع دهد؛ pivot_id ثابت می‌ماند.
- پس از INVALIDATED، ابتدا کیفیت و قابلیت ارزیابی ورودی نسل تازه تعیین می‌شود: اگر مانع داده‌ای قطعی وجود دارد، `PIVOT_GENERATION_REOPENED` نسل N+1 را در `BLOCKED_DATA` آغاز می‌کند (M31)؛ اگر داده قابل ارزیابی است و هندسه نقض شده، `PIVOT_GENERATION_REJECTED` نسل N+1 را ایجاد و همان‌جا با `NO_PIVOT` خاتمه می‌دهد (M43). در داده قابل ارزیابی، اگر history چپ ناکافی باشد M32، مرکز صریحاً OPEN و کیفیت موقت معتبر باشد M33، هندسه سمت چپ برقرار و هیچ slot راست مشاهده نشده باشد M29، یا slot راست مشاهده شده ولی R شاهد معتبر کامل نشده باشد M30 اجرا می‌شود. اگر L و R کامل و معتبرند، `PIVOT_RECONFIRMED` در همان append نسل N+1 را ایجاد و آن را `CONFIRMED` می‌کند (M34).
- برای تمام نسل‌های تازه‌ای که از `INVALIDATED` آغاز می‌شوند (M29–M34 و M43)، `parent_generation_id` و `invalidates_generation_id` باید هر دو به generation باطل‌شده قبلی اشاره کنند. اگر نسل N+1 قبلاً از مسیر M30 در وضعیت PENDING_CONFIRMATION ایجاد شده باشد، تکمیل R شاهد با `PIVOT_RECONFIRMED` انجام می‌شود؛ این رویداد همان نسل موجود را CONFIRMED می‌کند و generation_no را افزایش نمی‌دهد (M41)؛ پیوندهای parent/invalidation همان نسل باید حفظ شوند.
- نسل‌های تازه‌ای که از `NO_PIVOT` آغاز می‌شوند (M35–M38 و M44–M46)، `parent_generation_id` را به generation ردشده قبلی متصل می‌کنند و `invalidates_generation_id` آن‌ها صریحاً null است؛ این‌ها invalidation از CONFIRMED نیستند.
- پس از `NO_PIVOT` و تغییر fingerprint مؤثر، ابتدا کیفیت و قابلیت ارزیابی ورودی نسل تازه تعیین می‌شود: اگر مانع داده‌ای قطعی وجود دارد، `PIVOT_GENERATION_REOPENED` نسل تازه را در `BLOCKED_DATA` آغاز می‌کند (M37)؛ اگر history چپ ناکافی و ناشی از مرز پوشش معتبر باشد M38؛ اگر داده قابل ارزیابی است و هندسه همچنان نقض شده، `PIVOT_GENERATION_REJECTED` نسل تازه را ایجاد و در همان event با `NO_PIVOT` خاتمه می‌دهد (M44). در غیر این صورت، اگر مرکز صریحاً OPEN و کیفیت موقت معتبر است M45؛ اگر مرکز بسته و هندسه سمت چپ برقرار است اما R کامل نیست، M35 یا M36 طبق مشاهده slot راست اجرا می‌شود؛ اگر L و R کامل، متوالی، بسته، معتبر و بدون نقض‌اند، `PIVOT_GENERATION_CONFIRMED` نسل تازه را در همان append به `CONFIRMED` می‌برد (M46). اصلاح‌های متعدد پیش از پایان generation فعال، fingerprint را به‌روزرسانی می‌کنند اما generation_no ثابت می‌ماند. پس از پایان نسل با NO_PIVOT یا INVALIDATED، اولین تغییر مؤثر قابل ارزیابی نسل تازه می‌سازد. revision نامرتبط، encoding معادل و retry نسل جدید نمی‌سازند.
- اگر ترتیب علّی اصلاحات طبق HIST-002 قابل اثبات نیست، انتخاب «آخرین» revision مجاز نیست؛ پنجره با `BLOCKED_DATA/REVISION_ORDER_UNRESOLVED` مسدود می‌شود. قواعد ordering همچنان وابسته به HIST-002 و OPEN است.

### 6.3 سه زمان اصلاح

برای تغییر داده، این زمان‌ها جدا ثبت شوند:

- `revision_effective_time`: زمان/بازه‌ای که تغییر از نظر منبع به آن مربوط است؛ اگر منبع ارائه نکند، نامعلوم می‌ماند.
- `revision_observed_time`: زمان مشاهده اصلاح توسط برنامه.
- `revision_recorded_at`: زمان ثبت رویداد اصلاح.

### 6.4 محدوده بازبینی مجدد

برای تغییر مقدار کندل (j)، در یک توالی ثابت و بدون درج/حذف، پنجره کاندید (i) شامل (j) است اگر:

[
j-R \leq i \leq j+L
]

بنابراین تمام کاندیدهای این بازه باید دوباره ارزیابی شوند؛ نه فقط پیوت‌های CONFIRMED.

مجموعه ارزیابی مجدد باید شامل این موارد باشد:

- پیوت‌های CONFIRMED؛
- کاندیدهای PENDING_CONFIRMATION؛
- پنجره‌های BLOCKED_DATA؛
- پنجره‌های NO_PIVOT که تغییر ورودی می‌تواند نتیجه آن‌ها را عوض کند؛
- پنجره‌های INVALIDATED/SUPERSEDED که وابستگی داده‌ای آن‌ها دوباره تغییر کرده است.

برای درج/حذف کندل تاریخی، index آرایه پایدار نیست. موتور باید توالی قدیم و جدید را با کلید پایدار کندل مقایسه کند و اجتماع پنجره‌هایی را بازبینی کند که عضویت همسایه‌ها یا وضعیت Gap آن‌ها در هر یک از دو توالی تغییر کرده است. محدوده نهایی بازبینی Gap و داده ناقص تا تصویب HIST-002 باز است؛ فرمول بازه بالا به‌تنهایی برای درج/حذف یا تغییر تقویم کافی نیست.

### 6.5 تفاوت APPEND و تغییر تاریخی

- `APPEND`: کندل جدید در انتهای توالی canonical اضافه می‌شود. پنجره‌های Pending ممکن است با تکمیل شواهد تأیید شوند. پیوت‌های قبلی که داده ورودی‌شان تغییر نکرده نباید صرفاً به علت آینده جدید تغییر کنند.
- `HISTORICAL_INSERT`: کندل قدیمی که قبلاً در توالی وجود نداشته اضافه می‌شود؛ ممکن است Gap و عضویت پنجره‌ها را تغییر دهد و ارزیابی مجدد گسترده‌تری لازم داشته باشد.
- `HISTORICAL_CORRECTION`: OHLC/metadata کندل موجود اصلاح می‌شود؛ تمام پنجره‌های وابسته باید بازبینی شوند.
- `HISTORICAL_DELETION`: کندل حذف/غیرقابل‌دسترسی می‌شود؛ پنجره‌های وابسته و کیفیت تاریخچه باید بازبینی شوند.

این چهار نوع تغییر نباید به یک مسیر یکسان و بدون تشخیص تبدیل شوند. قواعد تشخیص قطعی آن‌ها به DATA-001/HIST-002 وابسته است.


### 6.5 قرارداد قطعی Event Idempotency

هدف این قرارداد آن است که retry، restart، replay یا اجرای مجدد یک ورودی یکسان، رویداد دامنه‌ای تکراری نسازد؛ به‌خصوص یک `PIVOT_CONFIRMED` دوم برای همان انتقال وضعیت ایجاد نکند.

**کلید یکتای رویداد:** هر رویداد دامنه‌ای باید `idempotency_key` deterministic داشته باشد و `event_id` از همان کلید یا به‌صورت deterministic از آن ساخته شود. پیشنهاد:

```text
idempotency_key = SHA256(canonical_event_identity)
event_id = idempotency_key
```

`canonical_event_identity` باید حداقل شامل موارد زیر باشد:
- schema نسخه‌دار serialization؛
- `event_type`؛
- `pivot_id`؛
- `algorithm_version` و `parameter_set_id`؛
- `effective_window_fingerprint` بند بعدی تنها fingerprint محتوایی پنجره است؛ hash جداگانه و هم‌پوشان دیگری برای همان OHLC/کلیدهای کندل‌ها ساخته نمی‌شود؛
- `effective_window_fingerprint`: fingerprint deterministic از محتوای canonical وابستگی‌های محلی مؤثر و manifest همسایگی/Gap سازگار با HIST-002: کلید مرکز و هر یک از L/R slotهای موردنیاز؛ ترتیب slotها؛ برای هر slot یکی از bar-key مشاهده‌شده، history-boundary (پوشش تاریخچه صریحاً در همین مرز آغاز می‌شود)، missing-expected، unresolved یا non-trading/closed طبق semantics مصوب HIST-002؛ history-boundary با missing-expected داخلی یکی نیست؛ کلید predecessor/successor و رابطه adjacency بین slotهای متوالی؛ مرز/بازه Gap و status/reason آن؛ lifecycle و quality هر کندل؛ OHLC و مشخصات قیمتی مؤثر. فقط slotها و رابطه‌هایی وارد fingerprint می‌شوند که برای همین Pivot در L/R یا تشخیص پیوستگی لازم‌اند؛ کل تاریخچه یا revision سراسری وارد نمی‌شود. اگر HIST-002 هنوز missing expected bar را از non-trading interval تشخیص ندهد، پنجره BLOCKED_DATA می‌ماند و حالت unresolved ثبت می‌شود، نه اینکه تقویم یا فاصله مجاز حدس زده شود؛
- شناسه‌های revision سراسری یا محلی می‌توانند در envelope ممیزی/provenance نگهداری شوند، اما به‌خودی‌خود جزء `canonical_event_identity` نیستند. اگر metadata نسخه‌دار واقعاً بر معنای محاسبه اثر دارد (برای مثال نسخه مشخصات نماد یا قواعد quality)، خودِ مقدار/نسخه مؤثر آن باید در `effective_window_fingerprint` بیاید؛ نه شناسه revision تصادفی یا سراسری؛
- **قواعد همسایگی و Gap:** برای HISTORICAL_INSERT/DELETION/CORRECTION، توالی canonical قدیم و جدید با bar-key و slotهای مورد انتظار تعریف‌شده در HIST-002 diff می‌شود. همه Pivotهایی که عضویت هر L/R neighbor slot، predecessor/successor، adjacency edge یا classification یک Gap آن‌ها تغییر کرده reevaluate می‌شوند. تغییر کندل خارج از این مجموعه، حتی با تغییر data_revision_id سراسری، fingerprint را عوض نمی‌کند. یک Gap با slotها، مرزها و status محلی یکسان در دو revision سراسری مختلف fingerprint یکسان دارد. Gap unresolved، Gap رفع‌شده و تعطیلی مجاز وضعیت‌های معنایی جدا هستند؛ تشخیص تقویم/تعطیلی و مهلت expected bar تا تصویب HIST-002 در BASE-001 عددگذاری یا فرض نمی‌شود.
- `previous_state_version` و `previous_transition_id`/نسل انتقال، برای اتصال رویداد به وضعیت علّی قبلی و تمایز تأیید مجدد واقعی پس از invalidation؛
- `generation_id` در event identity فقط پس از محاسبه قطعی طبق بخش 6.2.2 درج می‌شود: برای رویداد آغازگر، ابتدا `triggering_transition_identity` و سپس `generation_id` ساخته می‌شوند؛ برای نسل فعال، همان `active_generation_id` جاری درج می‌شود؛ برای audit-only در UNSEEN مقدار آن تهی است. `generation_id` هرگز داخل triggering_transition_identity قرار نمی‌گیرد. شناسه/نسل ارزیابی دیگر فقط در صورتی مجاز است که deterministic و تابع ورودی مؤثر و وضعیت قبلی باشد؛ شناسه اجرای تصادفی یا شمارنده محلی process ممنوع است.
- **هویت عملیات M39:** پیش از ساخت event idها، `supersession_operation_id` با domain prefix نسخه‌دار `BASE001:SUPERSESSION:v1\0` و SHA-256 از canonical tuple شامل schema نسخه‌دار، source `pivot_id`، source `active_generation_id`، source `expected_previous_state_version` و `previous_event_id`، successor `pivot_id`، نوع/وضعیت آغازین رویداد successor، `algorithm_version`، `parameter_set_id`، `source_effective_window_fingerprint` و `successor_effective_window_fingerprint` ساخته می‌شود. این tuple هیچ `event_id`، `idempotency_key`، زمان اجرا، شناسه تصادفی یا provenance ندارد و به event identity وابسته نیست؛ بنابراین چرخه hash ایجاد نمی‌شود. `supersession_operation_id` و شناسه Pivot طرف مقابل باید در canonical identity/payload رویدادهای دو طرف M39 ثبت شوند: source با successor و successor با source. retry همان tuple همان شناسه می‌سازد؛ successor متفاوت برای همان predecessor عملیات متفاوت و در رقابت CAS فقط یک جانشینی پذیرفته‌شده خواهد بود.

**مواردی که نباید وارد کلید شوند:** زمان اجرای process، زمان retry، زمان دریافت مجدد یک پاسخ یکسان، شناسه تصادفی اجرا، PID، زمان دیواری ثبت‌شده توسط ماشین و ترتیب رسیدن threadها. این موارد باعث می‌شوند replay یک ورودی یکسان کلید تازه تولید کند. زمان‌های مشاهده و ثبت همچنان می‌توانند در payload ممیزی ثبت شوند، اما هویت رویداد را تعیین نمی‌کنند.

**ماتریس انتقال وضعیت Pivot (قرارداد پیشنهادی، کامل‌شده):**

هر ردیف یک انتقال مستقل Mxx است. انتقال خارج از جدول ممنوع است. `INSUFFICIENT_HISTORY` فقط نبود تاریخچه چپ در مرز/ابتدای داده است؛ کندل مورد انتظارِ مفقود درون توالی، Gap و BLOCKED_DATA است.

| ID | وضعیت قبلی | رویداد | وضعیت بعدی | شرط |
|---|---|---|---|---|
| M01 | UNSEEN | PIVOT_HISTORY_INSUFFICIENT | INSUFFICIENT_HISTORY | کیفیت/ترتیب معتبر و Gap داخلی وجود ندارد؛ کمتر از L کندل چپ در مرز تاریخچه در دسترس است |
| M02 | UNSEEN | PIVOT_WAITING_FOR_CENTER_CLOSE | WAITING_FOR_CENTER_CLOSE | کیفیت/ترتیب/Gap مانع نیست؛ L تاریخچه چپ کافی است؛ lifecycle مرکز صریحاً OPEN و کیفیت موقت معتبر است |
| M03 | UNSEEN | PIVOT_EVALUATION_BLOCKED | BLOCKED_DATA | دست‌کم یک مانع داده‌ای قطعی وجود دارد: کیفیت/OHLC نامعتبر، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود. مانع داده‌ای بر history و lifecycle مقدم است؛ OPEN همراه کیفیت نامعتبر BLOCKED است، نه WAITING |
| M04 | UNSEEN | PIVOT_CANDIDATE_OBSERVED | CANDIDATE | کیفیت/ترتیب معتبر؛ L شاهد چپ کافی؛ مرکز CLOSED و معتبر؛ شرط هندسی سمت چپ برقرار و هیچ شاهد راستِ بسته/معتبرِ ناقضی در داده مؤثر شناخته نشده است؛ M04 فقط مرحله آغازین stream را ثبت می‌کند و وجود slotهای راست در snapshot را انکار نمی‌کند؛ مشاهدهٔ lifecycle هر slot راست در append مستقل بعدی با M10 ثبت می‌شود و OPEN بودن آن به‌تنهایی شاهد هندسی نیست |
| M05 | INSUFFICIENT_HISTORY | PIVOT_CANDIDATE_OBSERVED | CANDIDATE | L تاریخچه چپ تکمیل، شرط هندسی سمت چپ برقرار، داده معتبر و مرکز CLOSED/نهایی است؛ هیچ کندل سمت راست هنوز مشاهده نشده است |
| M06 | INSUFFICIENT_HISTORY | PIVOT_CONFIRMATION_PENDING | PENDING_CONFIRMATION | L تاریخچه چپ تکمیل و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر است؛ lifecycle حداقل یک slot راست ثبت شده است؛ slotهای OPEN شاهد هندسی نیستند و R شاهد بسته/معتبر کامل نشده؛ هیچ شاهد بسته/معتبر نامساوی متناظر را نقض نمی‌کند |
| M07 | INSUFFICIENT_HISTORY | PIVOT_EVALUATION_BLOCKED | BLOCKED_DATA | پس از INSUFFICIENT_HISTORY، هر مانع داده‌ای قطعی در ورودی مؤثر وجود داشته باشد: کیفیت/OHLC، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود |
| M08 | INSUFFICIENT_HISTORY | PIVOT_WAITING_FOR_CENTER_CLOSE | WAITING_FOR_CENTER_CLOSE | تاریخچه چپ اکنون L کافی است، کیفیت موقت معتبر و هیچ مانع کیفیت/Gap/ترتیب/metadata وجود ندارد؛ lifecycle مرکز صریحاً OPEN است |
| M09 | INSUFFICIENT_HISTORY | PIVOT_REJECTED | NO_PIVOT | L تاریخچه چپ تکمیل، مرکز CLOSED/معتبر و کیفیت/ترتیب معتبر است؛ دست‌کم یک شاهد معتبر شرط هندسی را نقض می‌کند |
| M10 | CANDIDATE | PIVOT_CONFIRMATION_PENDING | PENDING_CONFIRMATION | شرط هندسی سمت چپ برقرار؛ lifecycle حداقل یک slot راست در stream ثبت شده است؛ slot می‌تواند صریحاً OPEN باشد یا CLOSED/VALID؛ اگر OPEN است OHLC آن مصرف نمی‌شود و اگر CLOSED/VALID است در شمار R منظور می‌شود؛ R کامل نیست و هیچ شاهد بسته/معتبر نامساوی متناظر را نقض نمی‌کند |
| M11 | CANDIDATE | PIVOT_REJECTED | NO_PIVOT | دست‌کم یک شاهد چپ یا راستِ بسته/معتبر نامساوی هندسی متناظر را نقض می‌کند؛ داده و lifecycle معتبرند |
| M12 | CANDIDATE | PIVOT_EVALUATION_BLOCKED | BLOCKED_DATA | پس از Candidate شدن، یک مانع داده‌ای در ورودی مؤثر پدیدار/کشف شده است: کیفیت/OHLC، timestamp، ترتیب یا metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود |
| M13 | CANDIDATE | PIVOT_HISTORY_INSUFFICIENT | INSUFFICIENT_HISTORY | تغییر معتبرِ source-coverage/history boundary باعث شده کمتر از L کندل چپ در ابتدای پوشش باقی بماند؛ هیچ slot موردانتظار داخلی مفقود نیست |
| M14 | PENDING_CONFIRMATION | PIVOT_CONFIRMED | CONFIRMED | شرط هندسی تمام L شاهد چپ برقرار است و دقیقاً R شاهد راست متوالی، بسته، معتبر و بدون نقض کامل است |
| M15 | PENDING_CONFIRMATION | PIVOT_REJECTED | NO_PIVOT | دست‌کم یک شاهد چپ یا راستِ بسته/معتبر نامساوی هندسی متناظر را نقض می‌کند؛ داده و lifecycle معتبرند |
| M16 | PENDING_CONFIRMATION | PIVOT_EVALUATION_BLOCKED | BLOCKED_DATA | پس از Pending شدن، یک مانع داده‌ای در slot/metadata مؤثر آشکار شده است: کیفیت/OHLC، timestamp، ترتیب یا metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود |
| M17 | PENDING_CONFIRMATION | PIVOT_HISTORY_INSUFFICIENT | INSUFFICIENT_HISTORY | تغییر معتبرِ source-coverage/history boundary باعث شده کمتر از L کندل چپ در ابتدای پوشش باقی بماند؛ هیچ slot موردانتظار داخلی مفقود نیست |
| M18 | WAITING_FOR_CENTER_CLOSE | PIVOT_CANDIDATE_OBSERVED | CANDIDATE | مرکز CLOSED و نهایی/معتبر، L کافی و شرط هندسی سمت چپ برقرار است؛ هیچ کندل سمت راست هنوز مشاهده نشده است |
| M19 | WAITING_FOR_CENTER_CLOSE | PIVOT_CONFIRMATION_PENDING | PENDING_CONFIRMATION | مرکز CLOSED/معتبر، L کافی و شرط هندسی سمت چپ برقرار است؛ lifecycle حداقل یک slot راست ثبت شده، slotهای OPEN شاهد هندسی نیستند و R شاهد بسته/معتبر کامل نشده؛ هیچ شاهد بسته/معتبر نامساوی متناظر را نقض نمی‌کند |
| M20 | WAITING_FOR_CENTER_CLOSE | PIVOT_EVALUATION_BLOCKED | BLOCKED_DATA | در هر lifecycle مرکز، مانع داده‌ای قطعی آشکار شود: کیفیت/OHLC نامعتبر (از جمله OPEN همراه کیفیت نامعتبر)، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود و OPEN بودن مانع ثبت BLOCKED نیست |
| M21 | WAITING_FOR_CENTER_CLOSE | PIVOT_HISTORY_INSUFFICIENT | INSUFFICIENT_HISTORY | تغییر معتبرِ source-coverage/history boundary پس از ورود به WAITING، L کندل چپ را در ابتدای پوشش ناکافی کرده؛ quality معتبر و هیچ slot موردانتظار داخلی مفقود نیست |
| M22 | WAITING_FOR_CENTER_CLOSE | PIVOT_REJECTED | NO_PIVOT | پس از بسته‌شدن و اعتبارسنجی، هندسه شرط را نقض می‌کند |
| M23 | BLOCKED_DATA | PIVOT_WAITING_FOR_CENTER_CLOSE | WAITING_FOR_CENTER_CLOSE | علت Block رفع شده، L تاریخچه کافی است، quality موقت معتبر و lifecycle مرکز صریحاً OPEN است |
| M24 | BLOCKED_DATA | PIVOT_HISTORY_INSUFFICIENT | INSUFFICIENT_HISTORY | علت داده‌ای قبلی رفع شده و اکنون تنها مانع، history-boundary صریح با کمتر از L کندل چپ است؛ slot داخلی مفقود نیست |
| M25 | BLOCKED_DATA | PIVOT_CANDIDATE_OBSERVED | CANDIDATE | علت Block رفع، L کافی و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر و داده معتبر است؛ هیچ کندل سمت راست هنوز مشاهده نشده است |
| M26 | BLOCKED_DATA | PIVOT_CONFIRMATION_PENDING | PENDING_CONFIRMATION | علت Block رفع، L کافی و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر است؛ lifecycle حداقل یک slot راست ثبت شده، slot OPEN شاهد هندسی نیست و R شاهد بسته/معتبر کامل نشده؛ هیچ شاهد بسته/معتبر نامساوی را نقض نمی‌کند |
| M27 | BLOCKED_DATA | PIVOT_REJECTED | NO_PIVOT | علت Block رفع، L کافی و مرکز CLOSED/معتبر است؛ یک شاهد بسته/معتبر شرط هندسی را نقض می‌کند |
| M28 | CONFIRMED | PIVOT_INVALIDATED | INVALIDATED | تغییر مؤثر، confirmation نسل جاری را باطل می‌کند |
| M29 | INVALIDATED | PIVOT_GENERATION_REOPENED | CANDIDATE | نسل قبلی پایان یافته؛ fingerprint مؤثر جدید، L کافی و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر و داده معتبر است؛ هیچ کندل سمت راست هنوز مشاهده نشده است |
| M30 | INVALIDATED | PIVOT_GENERATION_REOPENED | PENDING_CONFIRMATION | fingerprint مؤثر جدید، L کافی و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر و داده معتبر است؛ lifecycle حداقل یک slot راست ثبت شده، slotهای OPEN شاهد هندسی نیستند و R شاهد بسته/معتبر کامل نشده؛ هیچ شاهد بسته/معتبر نامساوی را نقض نمی‌کند |
| M31 | INVALIDATED | PIVOT_GENERATION_REOPENED | BLOCKED_DATA | fingerprint مؤثر جدید است و یک مانع داده‌ای قطعی وجود دارد: کیفیت/OHLC، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود و generation جدید در BLOCKED_DATA فعال می‌ماند |
| M32 | INVALIDATED | PIVOT_GENERATION_REOPENED | INSUFFICIENT_HISTORY | نسل جدید با source-coverage/history boundary صریح کمتر از L کندل چپ دارد؛ هیچ slot موردانتظار داخلی مفقود نیست |
| M33 | INVALIDATED | PIVOT_GENERATION_REOPENED | WAITING_FOR_CENTER_CLOSE | fingerprint مؤثر جدید، L تاریخچه کافی، کیفیت موقت معتبر و بدون مانع Gap/ترتیب/metadata است؛ lifecycle مرکز صریحاً OPEN است و High/Low موقت مصرف نمی‌شود |
| M34 | INVALIDATED | PIVOT_RECONFIRMED | CONFIRMED | نسل جدید از ابتدا شرط هندسی L سمت چپ و R شاهد راست متوالی، بسته و معتبر بدون نقض را دارد؛ parent_generation_id و invalidates_generation_id هر دو به generation باطل‌شده قبلی اشاره می‌کنند |
| M35 | NO_PIVOT | PIVOT_GENERATION_REOPENED | CANDIDATE | داده مؤثر پس از نسل ردشده تغییر کرده؛ L کافی و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر و داده معتبر است و هیچ کندل سمت راست هنوز مشاهده نشده است |
| M36 | NO_PIVOT | PIVOT_GENERATION_REOPENED | PENDING_CONFIRMATION | تغییر مؤثر، L کافی و شرط هندسی سمت چپ برقرار، مرکز CLOSED/معتبر و داده معتبر؛ lifecycle حداقل یک slot راست ثبت شده، slotهای OPEN شاهد هندسی نیستند و R شاهد بسته/معتبر کامل نشده؛ هیچ شاهد بسته/معتبر نامساوی را نقض نمی‌کند |
| M37 | NO_PIVOT | PIVOT_GENERATION_REOPENED | BLOCKED_DATA | fingerprint مؤثر جدید است و یک مانع داده‌ای قطعی وجود دارد: کیفیت/OHLC، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved یا missing-expected پس از مهلت مصوب؛ علت دقیق ثبت می‌شود و generation جدید در BLOCKED_DATA فعال می‌ماند |
| M38 | NO_PIVOT | PIVOT_GENERATION_REOPENED | INSUFFICIENT_HISTORY | تغییر مؤثر رخ داده و source-coverage/history boundary کمتر از L کندل چپ فراهم می‌کند؛ هیچ slot موردانتظار داخلی مفقود نیست |
| M39 | یکی از CANDIDATE، PENDING_CONFIRMATION، WAITING_FOR_CENTER_CLOSE، INSUFFICIENT_HISTORY، BLOCKED_DATA یا CONFIRMED | PIVOT_SUPERSEDED | SUPERSEDED | برای هر وضعیت مبدأ به‌صورت مستقل؛ successor با pivot_id مستقل و رابطه جانشینی صریح ثبت شده است |
| M40 | هر وضعیت شامل UNSEEN و وضعیت‌های terminal | PIVOT_REEVALUATION_COMPLETED | بدون تغییر | audit-only؛ stream_sequence افزایش، state_version ثابت؛ generation_id برای UNSEEN تهی و برای وضعیت‌های دارای generation مطابق head جاری است |
| M41 | PENDING_CONFIRMATION در generation بازشده پس از INVALIDATED | PIVOT_RECONFIRMED | CONFIRMED | R شاهد راست متوالی، بسته، معتبر و بدون نقض کامل است؛ parent_generation_id و invalidates_generation_id به نسل باطل‌شده متصل‌اند؛ generation_no ثابت می‌ماند |
| M42 | UNSEEN | PIVOT_REJECTED | NO_PIVOT | کیفیت/ترتیب معتبر، L تاریخچه کافی، مرکز CLOSED و معتبر؛ دست‌کم یک شاهد چپ یا راستِ بسته و معتبر شرط هندسی متناظر را نقض می‌کند |
| M43 | INVALIDATED | PIVOT_GENERATION_REJECTED | NO_PIVOT | fingerprint مؤثر جدید، کیفیت/ترتیب معتبر، L کافی و مرکز CLOSED/معتبر است؛ داده جدید شرط هندسی سمت چپ یا راست را نقض می‌کند؛ parent_generation_id و invalidates_generation_id به generation باطل‌شده قبلی اشاره دارند؛ generation جدید در همان رویداد ایجاد و با NO_PIVOT خاتمه می‌یابد |
| M44 | NO_PIVOT | PIVOT_GENERATION_REJECTED | NO_PIVOT | fingerprint مؤثر نسبت به generation ردشده جدید است، کیفیت/ترتیب معتبر، L کافی و مرکز CLOSED/معتبر است؛ داده جدید همچنان شرط هندسی سمت چپ یا راست را نقض می‌کند؛ parent_generation_id به generation ردشده قبلی اشاره دارد و invalidates_generation_id صریحاً null است؛ generation جدید در همان رویداد ایجاد و با NO_PIVOT خاتمه می‌یابد |
| M45 | NO_PIVOT | PIVOT_GENERATION_REOPENED | WAITING_FOR_CENTER_CLOSE | fingerprint مؤثر جدید، کیفیت موقت معتبر، L کافی و lifecycle مرکز صریحاً OPEN است؛ مانع کیفیت/Gap/ترتیب وجود ندارد؛ parent_generation_id به generation ردشده قبلی اشاره دارد و invalidates_generation_id صریحاً null است |
| M46 | NO_PIVOT | PIVOT_GENERATION_CONFIRMED | CONFIRMED | fingerprint مؤثر جدید؛ داده و metadata معتبر؛ مرکز CLOSED؛ L شاهد چپ و R شاهد راست متوالی، بسته، معتبر و بدون نقض کامل‌اند؛ parent_generation_id به generation ردشده قبلی اشاره دارد و invalidates_generation_id صریحاً null است؛ generation جدید در همان event ایجاد و تأیید می‌شود |

**اولویت قطعی ارزیابی اولیه از UNSEEN:**

برای هر ارزیابی اولیه، اولین شرط برقرار در ترتیب زیر تعیین‌کننده است:

1. کیفیت/ترتیب/metadata نامعتبر یا Gap داخلی unresolved → `BLOCKED_DATA` (M03).
2. در نبود مانع بالا، اگر L تاریخچه چپ در مرز داده کافی نیست → `INSUFFICIENT_HISTORY` (M01)، حتی اگر lifecycle مرکز OPEN باشد.
3. در نبود دو شرط بالا، اگر مرکز صریحاً OPEN و کیفیت موقت معتبر است → `WAITING_FOR_CENTER_CLOSE` (M02).
4. اگر مرکز CLOSED/نهایی/معتبر و L کافی است و دست‌کم یک شاهد چپ یا راستِ بسته/معتبر شرط هندسی متناظر را نقض می‌کند → `NO_PIVOT` مستقیم (M42).
5. اگر مرکز CLOSED/معتبر و L کافی است و هیچ شاهد راست ناقضی وجود ندارد، ابتدا M04 به CANDIDATE ثبت می‌شود. اگر حداقل یک شاهد راست واجد شرایط موجود است، M10 جداگانه CANDIDATE را به PENDING_CONFIRMATION می‌برد؛ اگر R شاهد کامل است، سپس M14 جداگانه PENDING_CONFIRMATION را به CONFIRMED می‌برد. این رویدادها به‌ترتیب و با CAS/sequence مستقل append می‌شوند؛ هیچ پرش مستقیم از UNSEEN به CONFIRMED مجاز نیست.

quality نامعتبر یا Gap هرگز با برچسب کمبود history یا انتظار مرکز پوشانده نمی‌شود.

**مسیرهای عمداً ممنوع و جایگزین:**

- INVALIDATED → PIVOT_CONFIRMED ممنوع است؛ اگر شواهد کامل‌اند PIVOT_RECONFIRMED و اگر ناقص‌اند PIVOT_GENERATION_REOPENED با وضعیت متناظر استفاده می‌شود.
- INVALIDATED → PIVOT_INVALIDATED ممنوع است؛ generation قبلی پایان یافته و reevaluation باید نسل تازه بسازد.
- INSUFFICIENT_HISTORY → CONFIRMED ممنوع است؛ ابتدا history تکمیل و وضعیت از Candidate/Pending عبور می‌کند.
- WAITING_FOR_CENTER_CLOSE → CONFIRMED ممنوع است؛ ابتدا مرکز بسته، OHLC نهایی اعتبارسنجی و Candidate/Pending ایجاد می‌شود.
- BLOCKED_DATA → CONFIRMED ممنوع است؛ ابتدا علت Block رفع و وضعیت به Candidate/Pending برمی‌گردد.
- CANDIDATE → CONFIRMED ممنوع است؛ R شاهد باید از مسیر Pending تکمیل شود.
- PENDING_CONFIRMATION → WAITING_FOR_CENTER_CLOSE ممنوع است؛ مرکز باید قبل از ایجاد Candidate/Pending بسته شده باشد. گزارش دیرهنگام OPEN پس از ورود به Pending، ابتدا با PIVOT_EVALUATION_BLOCKED و reason ناسازگاری lifecycle مسدود می‌شود.
- NO_PIVOT → PIVOT_CONFIRMED ممنوع است؛ فقط generation تازه از مسیر Candidate/Pending مجاز است.
- SUPERSEDED terminal است؛ خروجی از آن در BASE-001 تعریف نمی‌شود.
- نبود تاریخچه چپ در ابتدای داده با Gap داخلی یکی نیست؛ اگر انتظار slot طبق HIST-002 وجود دارد ولی داده مفقود است، BLOCKED_DATA ثبت می‌شود.

**قواعد مشترک جدول:**

- هر transition باید from_state، event_type، to_state، generation فعال و fingerprint مؤثر را با هم اعتبارسنجی کند؛ عدم تطابق transition conflict است و هیچ event دامنه‌ای پذیرفته نمی‌شود.
- برای M29–M38 و M43–M46، generation_no دقیقاً یک واحد افزایش می‌یابد؛ M34 generation جدید را در همان append رویداد PIVOT_RECONFIRMED ایجاد می‌کند؛ M43 و M44 نسل جدید را در همان append با NO_PIVOT ایجاد و خاتمه می‌دهند؛ M46 نسل جدید را در همان append با CONFIRMED آغاز می‌کند. برای M41 نسل جدید قبلاً در M30 آغاز شده و generation_no ثابت می‌ماند؛ در سایر انتقال‌ها نیز ثابت است.
- هر Mxx آزمون مثبت و منفی مستقل دارد: آزمون منفی از همان fixture مثبت ساخته می‌شود و فقط یک guard مشخص را تغییر می‌دهد؛ سایر پیش‌شرط‌ها و شناسه‌های مرجع ثابت می‌مانند. اگر توضیح منفی چند بدیل دارد، هر بدیل یک subcase جداگانه است و هرگز چند guard در یک آزمون واحد نقض نمی‌شوند. در تمام آزمون‌های منفی، event log، stream_sequence، state_version، stream_head و projection بدون تغییر می‌مانند. M39 و M40 پارامتری‌اند و باید برای تک‌تک وضعیت‌های مبدأ فهرست‌شده اجرا شوند. T163/T164، T165/T166 و T167/T168 به‌ترتیب زوج مثبت/منفی M43، M44 و M45 هستند.
- `PIVOT_REJECTED` فقط رد Pivot تأییدنشده است (از UNSEEN فقط طبق M42)؛ `PIVOT_INVALIDATED` فقط پایان generation جاری Confirmed است؛ `PIVOT_RECONFIRMED` فقط تأیید generation پس از invalidation است و بسته به مبدأ، یا generation جدید را همان‌جا می‌سازد (M34) یا generation از قبل بازشده را تکمیل می‌کند (M41).

**معنای دقیق sequence و version:**

- هر رویداد پذیرفته‌شده، اعم از وضعیت‌گذار یا audit-only، `stream_sequence` را دقیقاً یک واحد افزایش می‌دهد.
- فقط رویدادی که projection را تغییر می‌دهد `state_version` را دقیقاً یک واحد افزایش می‌دهد. رویداد audit-only مانند `PIVOT_REEVALUATION_COMPLETED` یا ثبت provenance، state_version را ثابت نگه می‌دارد.
- هر append، اعم از state-changing و audit-only، باید `expected_previous_state_version`، `expected_previous_stream_sequence` و `previous_event_id` آخرین رویداد پذیرفته‌شده را در head پایدار جریان کنترل کند. کنترل هر سه مقدار، تخصیص sequence و درج event در Event Log در یک تراکنش اتمیک انجام می‌شوند؛ state_version برای audit-only ثابت و برای رویداد state-changing یک واحد افزایش می‌یابد.
- رویداد audit-only state_version قبلی/بعدی برابر دارد ولی sequence جدید می‌گیرد؛ رویداد بعدی به event_id آن متصل می‌شود. این قاعده در UNSEEN نیز برقرار است: اولین رویداد audit-only می‌تواند با generation_id تهی ثبت شود؛ generation فقط با اولین رویداد ارزیابی state-changing طبق قرارداد 6.2.2 ساخته می‌شود.
- رویداد stale در sequence/version یا زنجیره previous_event_id رد می‌شود؛ expectedها خودکار بازنویسی نمی‌شوند.

**قرارداد append/projection و بازیابی پس از Crash:**

- Event Log پایدار منبع حقیقت است؛ projection فقط نمای مشتق‌شده و قابل بازسازی است. هر Pivot یک `stream_head` پایدار دارد که آخرین `stream_sequence`، `state_version`، `current_state`، `active_generation_id` و `last_event_id` را نگه می‌دارد.
- append در یک تراکنش اتمیک Event Store انجام می‌شود: CAS روی stream_head، کنترل `expected_previous_state_version` و `expected_previous_stream_sequence` و `previous_event_id`، قید یکتایی `idempotency_key`، تخصیص sequence، محاسبه resulting_state_version، درج event و به‌روزرسانی stream_head (شامل current_state و generation جاری) همگی با هم commit می‌شوند.
- projection در تراکنشی جدا از append به‌روزرسانی می‌شود. projector فقط eventهای پذیرفته‌شده را به ترتیب stream_sequence می‌خواند؛ اعمال هر event و به‌روزرسانی `last_applied_stream_sequence`/`last_applied_event_id` باید در یک تراکنش اتمیک projection انجام شود. قید یکتایی applied event/sequence مانع double-apply است.
- crash پیش از commit append یعنی نه event و نه تغییر stream_head پذیرفته نشده است؛ retry می‌تواند همان transition را append کند. crash پس از commit append و پیش از projection یعنی event و stream_head پایدارند، projection عقب است و پس از restart از cursor ادامه می‌دهد. crash پس از commit projection و پیش از acknowledgement یعنی cursor نیز جلو رفته و retry/replay همان event_id در projector no-op است.
- CAS append بر اساس stream_head پایدار Event Store انجام می‌شود، نه projection احتمالا عقب‌مانده. worker حق ندارد از projection عقب‌مانده transition بسازد.
- **اتمیک‌بودن جانشینی M39 بین دو Pivot:** ثبت `PIVOT_SUPERSEDED` در stream مبدأ و ایجاد/ثبت اولین رویداد پذیرفته‌شده successor در stream مستقل آن، همراه با رابطه supersedes دوطرفه و شناسه عملیات جانشینی، یک واحد منطقیِ غیرقابل‌تفکیک است. این عملیات باید یک commit اتمیک مشترک داشته باشد؛ اگر backend چنین تراکنشی را پشتیبانی نمی‌کند، M39 تا تعریف و تصویب پروتکل durable-coordinator با وضعیت‌های قابل‌بازیابی و قواعد visibility صریح، قابل اجرا/تصویب نیست. در هیچ حالت، source نباید به‌صورت پذیرفته‌شده یا در projection به SUPERSEDED دیده شود مگر آنکه successor و پیوندهای مرجعش durable و قابل بازیابی باشند؛ همچنین successor نباید بدون رابطه معتبر با source به‌عنوان جانشین فعال منتشر شود. شناسه عملیات جانشینی باید deterministic و مستقل از زمان/worker باشد؛ retry همان عملیات باید همان نتیجه no-op کند و هر payload یا رابطه متعارض integrity conflict باشد. دو stream باید CAS و uniqueness مستقل خود را حفظ کنند و commit نهایی، هر دو predecessor/head را در برابر مقدار مورد انتظار کنترل کند.
- این قرارداد معماری دو تراکنشی Event Store و Projection را مشخص می‌کند؛ ادغام آن‌ها در یک تراکنش مشترک با سناریوی crash مستقل T141 سازگار نیست.
- دو worker با expected state_version، expected stream_sequence و previous_event_id یکسان و fingerprintهای متفاوت نمی‌توانند هر دو از یک predecessor transition متعارض append کنند. CAS/unique stream append فقط یک برنده دارد؛ بازنده باید state و ورودی authoritative را reload و reevaluate کند.
- در لحظه append، ورودی worker باید با revision/sequence مرجع authoritative که DATA-001/HIST-002 تعریف می‌کنند سازگار باشد؛ CAS به‌تنهایی مجوز پذیرش revision قدیمی نیست. اگر ورودی قدیمی پیش از معلوم‌شدن revision جدید به‌طور معتبر commit شده باشد، event آن immutable می‌ماند و revision جدید بعداً reevaluation/transition بعدی می‌سازد؛ اگر revision جدید در همان لحظه authoritative است، worker قدیمی stale است و رد می‌شود.
- ترتیب authoritative اصلاح‌های تاریخی از worker arrival time یا ترتیب threadها استنتاج نمی‌شود؛ باید از sequence/revision semantics مصوب DATA-001/HIST-002 بیاید. اگر تقدم دو ورودی متفاوت قابل تعیین نیست، هیچ‌کدام نباید به‌عنوان حقیقت نهایی انتخاب شود و ارزیابی BLOCKED_DATA/REVISION_ORDER_UNRESOLVED می‌ماند.
- اگر worker قدیمی بعد از پذیرش ورودی جدید برسد، stale است و رد می‌شود؛ تنها retry همان event_id قبلاً پذیرفته‌شده می‌تواند no-op باشد.

**قرارداد byte-level canonical serialization و Hash:**

1. UTF-8 بدون BOM و بدون whitespace خارج از رشته‌ها؛ serialization نسخه‌دار با `canonicalization_schema` اجباری است.
2. JSON canonical با کلیدهای object مرتب‌شده بر اساس ترتیب Unicode scalar code point پس از NFC است. همه کلیدها ابتدا NFC می‌شوند؛ اگر دو کلید پس از NFC یکسان شوند، ورودی رد می‌شود. رشته‌ها NFC می‌شوند و raw source جداگانه حفظ می‌شود.
3. قیمت و اعداد اعشاری هرگز JSON number یا binary float نیستند؛ به‌صورت رشته Decimal canonical با نقطه اعشاری `.`، بدون exponent، علامت مثبت، leading zero غیرضروری یا trailing zero غیرمعنادار serialise می‌شوند؛ صفر `"0"` و `-0` نیز `"0"` است. JSON number فقط برای integerهای در بازه signed 64-bit مجاز است؛ نمایش آن base-10، بدون leading zero، بدون exponent و با `-0` canonical برابر `0` است. integer خارج از این بازه باید به رشته decimal schema-defined تبدیل شود.
4. `null` با فیلد غایب متفاوت است: nullable صریح با null serialise می‌شود و فیلد غایب حذف می‌شود؛ schema اجباری/اختیاری/nullable را تعیین می‌کند.
5. قواعد دقیق escape رشته: `"` و `\\` escape می‌شوند؛ کنترل‌کاراکترهای U+0000 تا U+001F با escape کوتاه استاندارد (`\\b`, `\\f`, `\\n`, `\\r`, `\\t`) یا `\\u00xx` با hex کوچک‌حرف serialise می‌شوند؛ سایر Unicodeها مستقیم به UTF-8 نوشته می‌شوند؛ `/` escape نمی‌شود. هیچ فضای خالی بین tokenهای JSON مجاز نیست.
6. timestampها UTC و RFC 3339 با precision ثابت schema هستند؛ timezoneهای معادل یک نمایش canonical دارند و precision بی‌صدا تغییر نمی‌کند.
7. آرایه‌ها ترتیب معنایی خود را حفظ می‌کنند؛ setهای بدون ترتیب با مرتب‌سازی lexicographic بایت‌های canonical هر عضو مرتب می‌شوند؛ عضو تکراری در set رد می‌شود؛ iteration order یک set/map ممنوع است.
8. Boolean/null با literalهای استاندارد JSON؛ NaN و Infinity ممنوع.
9. SHA-256 روی domain prefix نسخه‌دار و canonical bytes؛ digest به hex کوچک‌حرف ذخیره می‌شود. نمونه prefixها: `BASE001:PIVOT_ID:v1\0`، `BASE001:EVENT_IDENTITY:v1\0`، `BASE001:EFFECTIVE_WINDOW:v1\0`.
10. event identity/payload، parameter manifest، pivot identity و effective window fingerprint همین قواعد را با schema و domain prefix مختص خود استفاده می‌کنند؛
11. raw source value و canonical representation هر دو برای ممیزی نگهداری می‌شوند؛ canonicalization مقدار خام را overwrite نمی‌کند.

مثال: `110.0` و `110.00` هر دو به `"110"` می‌رسند؛ null و absence متفاوت‌اند؛ objectهای دارای ترتیب کلید ورودی متفاوت canonical bytes یکسان دارند؛ آرایه‌ها فقط در صورت تعریف set بدون ترتیب canonical-sort می‌شوند.

**تفکیک Revision سراسری از Revision مؤثر پنجره:**

1. `data_revision_id` سراسری فقط در envelope ممیزی/provenance نگهداری می‌شود و به‌تنهایی جزء `canonical_event_identity`، `idempotency_key` یا `canonical_event_payload` نیست. envelope ممیزی از payload canonical رویداد جداست؛ بنابراین تغییر شناسه snapshot سراسری نباید باعث تغییر کلید یا integrity conflict برای payload معنایی یکسان شود.
2. هر ارزیابی باید `effective_window_fingerprint` را از محتوای canonical تمام ورودی‌هایی بسازد که واقعاً در نتیجه همان Pivot دخیل‌اند. تغییر revision سراسری بدون تغییر fingerprint پنجره، کلید رویداد را تغییر نمی‌دهد. برای ورودی‌ای که به علت quality/OHLC، timestamp، ترتیب یا metadata نامعتبر است، قرارداد byte-level ساخت fingerprint از raw source و validation outcome هنوز تصویب نشده است: مقدار نامعتبر نباید به‌صورت JSON number از نوع NaN/Infinity وارد canonical JSON شود (بند 8). بنابراین M03/M07/M12/M16/M20/M31/M37 تا تعیین encoding قطعی و deterministic برای envelope داده نامعتبر، از نظر idempotency/fingerprint کاملاً بسته‌شده محسوب نمی‌شوند؛ DATA-001/HIST-002 باید raw representation، reason و provenance لازم را تعریف کنند.
3. اگر شناسه revision محلی/دامنه‌ای برای پنجره وجود دارد، فقط وقتی در هویت رویداد مجاز است که تغییرش معادل تغییر مؤثر داده/metadata پنجره باشد؛ شناسه‌ای که صرفاً به علت انتشار snapshot جدید عوض شده، بی‌اثر و خارج از کلید است.
4. اگر اصلاح داده خارج از پنجره رخ دهد و هیچ وابستگی مؤثر (از جمله همسایگی، Gap یا مشخصات قیمت) را تغییر ندهد، اجرای مجدد نباید `PIVOT_CONFIRMED` تازه بسازد. اگر پنجره دوباره ارزیابی شد و همچنان همان وضعیت Confirmed را دارد، رویداد وضعیت‌گذار جدید لازم نیست؛ در صورت نیاز فقط رویداد ارزیابی/ممیزی مستقل با قرارداد خودش ثبت می‌شود.
5. اگر ورودی مؤثر پنجره تغییر کند، fingerprint پنجره تغییر می‌کند؛ اما این تغییر به‌تنهایی مجوز ساخت Confirmed دوم نیست. ابتدا باید وضعیت جاری و نسخه علّی Pivot بررسی شود. Confirmed جدید فقط پس از یک انتقال معتبر جدید، معمولاً پس از invalidation و سپس reconfirmation، مجاز است.

**ترتیب علّی و کنترل نسخه وضعیت برای هر `pivot_id`:**

1. هر Pivot یک جریان مستقل با `state_version` و `stream_sequence` دارد. هر رویداد پذیرفته‌شده شامل `pivot_id`، `stream_sequence`، `expected_previous_state_version`، `resulting_state_version`، `expected_previous_stream_sequence`، `previous_event_id`، `from_state`، `to_state` و `transition_id` است. `UNSEEN` با state_version اولیه صفر و بدون generation فعال نمایش داده می‌شود.
2. مرجع CAS، stream_head پایدار Event Store است، نه projection. رویداد جدید فقط وقتی append می‌شود که expected state_version، expected stream_sequence و previous_event_id دقیقاً با stream_head برابر باشند. همه appendها، از جمله audit-only، این سه کنترل را انجام می‌دهند.
3. قید یکتایی `idempotency_key` فقط duplicate یک رویداد را مهار می‌کند؛ جایگزین کنترل نسخه/ترتیب نیست. append باید uniqueness و compare-and-swap stream_head را در همان تراکنش اعمال کند؛ قفل/serialization per-pivot یا optimistic concurrency با CAS قابل قبول است.
4. ترتیب معتبر هر Pivot با `stream_sequence` و زنجیره `previous_event_id` تعیین می‌شود، نه timestamp دیواری، زمان رسیدن worker یا ترتیب فایل‌ها. replay باید همین ترتیب را بازسازی و هر زنجیره شکسته/دوشاخه را integrity conflict تلقی کند.
5. رویداد stale که بر اساس نسخه قبلی محاسبه شده، پس از تغییر نسخه جاری نباید append یا روی projection اعمال شود. worker باید conflict بگیرد، وضعیت جاری و ورودی مؤثر را دوباره بخواند و از ابتدا ارزیابی کند؛ رویداد stale را نمی‌توان با تغییر خودکار previous_version به رویداد جدید تبدیل کرد.
6. برای دو worker هم‌زمان `PIVOT_CONFIRMED` و `PIVOT_INVALIDATED`: هر دو ممکن است نسخه N را خوانده باشند، اما فقط یکی اجازه CAS از N به N+1 دارد. اگر Confirmed اول برنده شود، Invalidation فقط پس از خواندن نسخه N+1 و اثبات تناقض مؤثر می‌تواند به N+2 منتقل شود. اگر Invalidation اول برنده شود، Confirmed قدیمی با expected=N رد می‌شود و حق ندارد پس از آن به‌عنوان رویداد جدید append شود؛ باید روی داده/نسخه جاری دوباره ارزیابی شود. اگر نتیجه جاری هنوز نامعتبر است، Confirmed ساخته نمی‌شود.
7. اگر رویداد Confirmed قدیمی پس از Invalidation به دلیل retry/replay برسد، نسخه قبلی مورد انتظارش دیگر جاری نیست؛ باید no-op فقط در صورت وجود همان event_id قبلی در log باشد، وگرنه stale-transition conflict شود. رویداد تاریخی قبلی حذف نمی‌شود و projection آن را به‌عنوان وضعیت جاری نادیده می‌گیرد.
8. برای reconfirmation واقعی پس از invalidation، transition جدید باید به آخرین نسخه وضعیت و نسل جدید متصل شود. generation/transition identity باید deterministic از زنجیره علّی و fingerprint مؤثر جدید ساخته شود؛ صرف تغییر data_revision سراسری نسل جدید نمی‌سازد.
9. رویدادهای متفاوت در Pivotهای متفاوت الزاماً ترتیب کلی مشترک ندارند؛ فقط وابستگی‌های صریح باید با شناسه مرجع ثبت شوند. این سند ترتیب سراسری بین همه Pivotها را فرض نمی‌کند.

**قواعد ذخیره‌سازی/تکرار:**
1. درج event در Event Log و به‌روزرسانی stream_head/نسخه وضعیت در همان تراکنش اتمیک Event Store انجام می‌شود؛ projection در تراکنش جداگانه و همراه cursor خودش به‌روزرسانی می‌شود. uniqueness روی `idempotency_key` و CAS روی stream_head هر دو الزامی‌اند.
2. تشخیص duplicate بر اساس `idempotency_key` پیش از CAS روی stream_head انجام می‌شود: اگر کلید از قبل وجود داشته باشد و `canonical_event_payload` یکسان باشد، عملیات no-op است و هیچ sequence/version جدیدی تخصیص نمی‌یابد، حتی اگر expected head مربوط به retry قدیمی باشد یا envelope provenance متفاوت باشد؛ اگر کلید یکسان و payload canonical متفاوت باشد، integrity conflict و بدون overwrite. فقط اگر کلید قبلاً وجود نداشته باشد، کنترل CAS و append جدید اجرا می‌شود. payload معنایی، شناسه snapshot سراسری، زمان مشاهده مجدد، زمان retry و سایر metadata صرفاً ممیزی را کنار می‌گذارد.
3. replay فقط event log پذیرفته‌شده را با `stream_sequence` بازسازی می‌کند؛ replay هیچ رویدادی را دوباره append نمی‌کند.
4. رویدادهای تأیید (`PIVOT_CONFIRMED`، `PIVOT_RECONFIRMED` و `PIVOT_GENERATION_CONFIRMED`) برای هر transition مشخص فقط یک `idempotency_key` دارند. تکرار همان transition همان کلید و همان predecessor/generation را می‌سازد؛ رویداد تکراری یا transition موازی پذیرفته نمی‌شود. M46 نیز با وجود ایجاد generation تازه در همان append، از همین قاعده پیروی می‌کند.
5. `PIVOT_INVALIDATED` فقط با expected version جاری و شواهد مؤثرِ ناسازگار پذیرفته می‌شود. ثبت Invalidation قدیمی پس از یک انتقال جدید ممنوع است.
6. در رقابت workerها، worker بازنده باید نسخه جاری را دوباره بخواند و reevaluate کند؛ ترتیب winner/loser نباید از زمان سیستم استنتاج شود.
7. event log append-only است؛ رویداد پذیرفته‌شده هرگز update/delete نمی‌شود. رویداد stale ردشده، رویداد دامنه‌ای محسوب نمی‌شود و نباید در زنجیره پذیرفته‌شده وارد شود.

**مثال Revision نامرتبط و مؤثر:**

- در snapshot سراسری `DATA-R100` پنجره Pivot=P شامل کندل‌های C1..C5 با fingerprint برابر `W-A` است و رویداد Confirmed با کلید `K-A` ثبت می‌شود.
- منبع snapshot جدید `DATA-R101` را منتشر می‌کند، اما فقط کندل‌های نماد/تاریخ دیگری تغییر کرده‌اند؛ C1..C5 و metadata مؤثر آن‌ها دقیقاً همان‌اند و fingerprint همچنان `W-A` است. اجرای مجدد باید همان کلید `K-A` را تولید کند؛ event جدیدی ساخته نمی‌شود و فقط provenance اجرای تازه می‌تواند به‌صورت metadata غیرهویتی ثبت شود.
- اگر High کندل C4 از 109 به 111 اصلاح شود، fingerprint پنجره از `W-A` به `W-B` تغییر می‌کند. این تغییر باعث reevaluation می‌شود؛ اگر Pivot=P دیگر معتبر نباشد، Invalidation با expected state version جاری ثبت می‌شود. اگر پس از اصلاح بعدی دوباره معتبر شود، Confirmed جدید به transition/generation بعد از Invalidation متصل می‌شود.

**مثال رقابت علّی:**

وضعیت Pivot=P در نسخه N برابر `PENDING_CONFIRMATION` است. Worker-A با دو شاهد معتبر درخواست `PIVOT_CONFIRMED` می‌دهد. هم‌زمان Worker-B شاهد بسته و معتبری می‌بیند که شرط هندسی را نقض می‌کند؛ درخواست درست Worker-B در این وضعیت `PIVOT_REJECTED` و انتقال به `NO_PIVOT` است، نه `PIVOT_INVALIDATED`. هر دو درخواست با expected=N رقابت CAS دارند و حداکثر یکی پذیرفته می‌شود. اگر A اول برنده شود، B باید stream_head و revision مؤثر را دوباره بخواند. فقط اگر ورودی B طبق ترتیب authoritative تعریف‌شده در HIST-002 از ورودی A جدیدتر باشد، fingerprint مؤثر تغییر کرده باشد و reevaluation مستقل تناقض را تأیید کند، می‌تواند انتقال جداگانه `CONFIRMED → INVALIDATED` را ثبت کند. اگر fingerprint یکسان ولی دو worker به نتایج متناقض رسیده باشند، این اختلاف integrity/determinism conflict است و نباید با invalidation پنهان شود؛ اگر ترتیب revisionها نامعلوم باشد، نتیجه `BLOCKED_DATA/REVISION_ORDER_UNRESOLVED` است و invalidation قطعی مجاز نیست. اگر B اول برنده شود، A stale است و رد می‌شود. در هیچ حالت Pivot تأییدنشده با رویداد invalidation باطل نمی‌شود.

**آزمون مورد انتظار T30:** اجرای دوباره همان fixture و replay event log نباید تعداد `PIVOT_CONFIRMED` را افزایش دهد؛ کلید و payload canonical یکسان باشند و یک رویداد باقی بماند.

**آزمون مورد انتظار T31:** اجرای هم‌زمان دو worker برای همان انتقال Confirmed باید فقط یک event row ایجاد کند؛ worker دیگر باید نتیجه idempotent no-op بگیرد.

**آزمون مورد انتظار T32:** یکسان بودن idempotency_key با payload متفاوت باید integrity error بدهد و هیچ payload قبلی را تغییر ندهد.

**آزمون مورد انتظار T33:** پس از Invalidation واقعی، generation قبلی پایان یابد. با داده مؤثر جدید، نسل بعدی با identity جدید ساخته شود؛ اگر شواهد کامل است PIVOT_RECONFIRMED و اگر ناقص است PIVOT_GENERATION_REOPENED به وضعیت Pending/Candidate/Blocked/Insufficient/Waiting ثبت شود. replay هر انتقال duplicate نسازد.

**آزمون مورد انتظار T152 — Revision سراسری نامرتبط:** یک Pivot Confirmed با `effective_window_fingerprint=W-A` در `data_revision_id=R100` ثبت شود. سپس revision سراسری به R101 تغییر کند، در حالی که تمام داده و metadata مؤثر پنجره بدون تغییر مانده‌اند. اجرای مجدد باید همان `idempotency_key` و همان `canonical_event_payload` را تولید کند؛ فقط envelope provenance می‌تواند R101 را نشان دهد. عملیات باید no-op باشد، integrity conflict رخ ندهد و تعداد `PIVOT_CONFIRMED` افزایش نیابد.

**آزمون مورد انتظار T153 — Revision مؤثر پنجره:** پس از T152، OHLC یا کیفیت یکی از کندل‌های مؤثر پنجره تغییر کند و fingerprint به W-B تبدیل شود. سیستم باید reevaluation را اجرا کند؛ اگر انتقال وضعیت جاری تغییر نمی‌کند، Confirmed تکراری نسازد. اگر ابتدا Invalidation و سپس reconfirmation واقعی رخ دهد، Confirmed جدید باید transition_id و previous_state_version جدید داشته باشد و replay آن duplicate نسازد.

**آزمون مورد انتظار T154 — رقابت Confirmation/Reject:** دو worker با `expected_previous_state_version=N` و وضعیت جاری `PENDING_CONFIRMATION` هم‌زمان درخواست Confirmed و `PIVOT_REJECTED` با fingerprintهای مؤثر متفاوت بدهند. حداکثر یکی CAS موفق دارد. اگر Reject برنده شود، Confirmed stale رد می‌شود. اگر Confirmed برنده شود، worker ردکننده باید stream_head و revision را دوباره بخواند؛ فقط در صورت جدیدتر بودن revision طبق HIST-002 و تأیید مجدد تناقض روی fingerprint جدید، `PIVOT_INVALIDATED` مجاز است. fingerprint یکسان با verdict متناقض باید integrity conflict باشد؛ ترتیب revision نامعلوم باید `BLOCKED_DATA/REVISION_ORDER_UNRESOLVED` بدهد، نه invalidation. هیچ دو رویدادی با predecessor/sequence متناقض پذیرفته نشوند.

**آزمون مورد انتظار T155 — رویداد قدیمی پس از رویداد جدید:** ابتدا Invalidation با نسخه N+1 پذیرفته شود؛ سپس retry/replay یک Confirmed قدیمی که expected=N دارد برسد. اگر همان event_id قبلاً در log است، no-op؛ در غیر این صورت stale-transition conflict و عدم تغییر projection. وضعیت جاری نباید به Confirmed قدیمی برگردد.

**آزمون مورد انتظار T156 — تفکیک lifecycle از کیفیت:** کندل مبدأ OPEN با کیفیت موقت قابل‌اعتماد باید `WAITING_FOR_CENTER_CLOSE` بدهد. fixture جدا با CLOSED و High نامعتبر/NaN یا timestamp ناسازگار باید `BLOCKED_DATA` با علت دقیق بدهد. پس از بسته‌شدن کندل اول، OHLC نهایی دوباره اعتبارسنجی شود.

**آزمون مورد انتظار T157 — تفکیک Gap از کندل باز:** اگر کندل مورد انتظار در توالی وجود ندارد، علت `MISSING_EXPECTED_BAR`/`GAP_UNRESOLVED` باشد، نه CENTER_BAR_OPEN. پیش از موعد مورد انتظار، Pending مجاز است؛ پس از موعد مصوب DATA-001/HIST-002، BLOCKED_DATA با علت Gap ثبت می‌شود.

**آزمون‌های تکمیلی:**
- **T158 — نمونه‌های ماتریس انتقال:** `PENDING_CONFIRMATION → PIVOT_INVALIDATED` و `CANDIDATE → PIVOT_CONFIRMED` رد شوند؛ این دو نمونه به‌تنهایی جایگزین آزمون جامع guard نیستند.
- **T169 — exhaustive transition guard:** دامنه نسخه‌دارِ تمام stateها و event_typeهای تعریف‌شده در M01–M46 ساخته و کل حاصل‌ضرب دکارتی آن‌ها enumerate شود. برای انتقال‌های معمولی، فقط سه‌تایی `(from_state, event_type, to_state)` که دقیقاً با یک ردیف ماتریس منطبق است و تمام guardهای آن برقرارند مجاز است. دو ردیف ویژه باید با semantics مستقل مدل شوند: (الف) M39 در stream Pivot مبدأ دقیقاً با `to_state=SUPERSEDED` ثبت می‌شود؛ در همان عملیات جانشینی، successor باید `pivot_id` مستقل و رابطه supersedes صریح داشته باشد و در stream مستقل خودش ایجاد/ارجاع شود؛ وضعیت successor جزئی از `to_state` جریان مبدأ نیست. (ب) M40 فقط یک رویداد audit-only با معنای `SAME_STATE` می‌پذیرد، `stream_sequence` را یک واحد افزایش می‌دهد و `state_version` و `current_state` را ثابت نگه می‌دارد. همه ترکیب‌های ناموجود، مبهم/چندتطبیقی، state/event ناشناخته و guardهای generation/fingerprint ناسازگار باید رد شوند. برای هر رد، Event Log، stream_head، stream_sequence، state_version، generation association و projection بدون تغییر بمانند. آزمون مثبت باید تمام ردیف‌های M01–M46 را پوشش دهد؛ M39 برای تک‌تک وضعیت‌های مبدأ مجاز و M40 برای UNSEEN و تمام وضعیت‌های فهرست‌شده در ماتریس جداگانه اجرا شوند.

- **T170 — Unicode NFC value:** مقدار ورودی با توالی decomposed برابر cafe\u0301 و مقدار composed برابر café باید به canonical value یکسان و bytes/hash یکسان برسند؛ raw source برای audit جداگانه حفظ شود.
- **T171 — Unicode key collision:** object دارای دو کلید متمایز در ورودی خام، é و e\u0301، پس از NFC به یک کلید می‌رسد؛ کل object پیش از serialization/hash رد شود و هیچ قاعده last-write-wins مجاز نیست.
- **T172 — Decimal negative zero/equivalence:** ورودی‌های Decimal متنی -0، -0.000 و 0.000 باید به رشته canonical "0" برسند؛ binary float در هیچ مرحله پذیرفته نشود.
- **T173 — signed int64 boundaries:** مقادیر -9223372036854775808 و 9223372036854775807 به‌صورت JSON integer مجاز و byte-exact باشند؛ مقادیر -9223372036854775809 و 9223372036854775808 باید طبق schema به رشته decimal canonical تبدیل شوند و هرگز به JSON number تبدیل/گرد نشوند.
- **T174 — timestamp normalization fixture:** دو timestamp هم‌ارز 2026-11-28T15:34:56.123456+03:00 و 2026-11-28T12:34:56.123456Z در fixture پروفایل microsecond به یک نمایش UTC یکسان برسند. این fixture فقط رفتار تبدیل timezone و precision مشخص همین نمونه را می‌آزماید و به‌تنهایی precision نهایی داده بازار را که به DATA-001 وابسته است تصویب نمی‌کند.
- **T175 — control-character escaping:** رشته شامل U+0000، newline، tab، quote و backslash باید دقیقاً مطابق escapeهای کوتاه/استاندارد سند serialize شود؛ سایر Unicodeهای مجاز UTF-8 مستقیم بمانند.
- **T176 — deterministic set ordering:** set ورودی ["z","a"] باید به آرایه canonical ["a","z"] تبدیل شود؛ ترتیب iteration ورودی نباید اثر بگذارد.
- **T177 — duplicate set member rejection:** set دارای عضو canonical تکراری، از جمله دو رشته که پس از NFC یکسان می‌شوند، باید پیش از hash رد شود؛ حذف خاموش duplicate مجاز نیست.
- **T178 — off-grid Tick guard:** قیمت Decimal خام 110.04 با Tick Size برابر 0.10 باید بدون گردکردن به 110.0 از مسیر مقایسه هندسی/تولید Pivot کنار گذاشته شود؛ raw value حفظ و علت رد/Block ثبت شود. این آزمون مکمل T35 است و canonical serialization را با پذیرش قیمت اشتباه نمی‌گیرد.
- **T159 — audit-only:** `PIVOT_REEVALUATION_COMPLETED`، stream_sequence را افزایش دهد اما state_version را ثابت نگه دارد؛ رویداد بعدی به event_id آن متصل شود.
- **T160 — canonicalization:** object با ترتیب کلید متفاوت، Decimalهای معادل و timestampهای UTC معادل باید canonical bytes و SHA-256 یکسان بسازند؛ raw values حفظ شوند.
- **T161 — null/absence و collection:** فیلد غایب با null متفاوت باشد؛ آرایه مرتب و set بدون ترتیب مطابق schema canonical شوند؛ payload معنایی متفاوت Hash متفاوت بسازد.
- **T162 — رقابت sequence/version:** دو worker هم‌زمان، یکی وضعیت‌گذار و دیگری audit-only، باید append اتمیک و زنجیره previous_event_id یکتا بسازند؛ state_version فقط برای transition افزایش یابد.


جزئیات فنی atomic uniqueness، serialization و ذخیره‌سازی در این سند قرارداد رفتاری است، نه انتخاب فناوری یا طراحی کد؛ انتخاب backend و schema ذخیره‌سازی خارج از دامنه BASE-001 است.

## 7. اعتبارسنجی قیمت و Tick

استفاده از `round(price / tick_size)` برای نرمال‌سازی خاموش ممنوع است.

ترتیب پیشنهادی:

1. مقدار خام OHLC بدون تغییر حفظ شود.
2. Tick Size و مشخصات نماد از منبع مصوب دریافت و با نسخه/زمان اعتبارشان ثبت شوند؛ این مشخصات به SYM-001 و BASE-004 وابسته‌اند.
3. اعتبار قیمت نسبت به شبکه Tick بررسی شود؛ هیچ قیمت خارج از شبکه نباید بی‌صدا به نزدیک‌ترین Tick تبدیل شود.
4. اگر اختلاف فقط ناشی از نمایش/انتقال عدد شناور باشد، پذیرش آن فقط با تلورانس عددی مصوب، ثبت مقدار خام و ثبت اختلاف مجاز است.
5. قیمت واقعاً خارج از شبکه باید طبق سیاست مصوب رد یا INVALID_DATA شود؛ تبدیل خودکار ممنوع است.

برای نمونه با Tick Size برابر 0.10:
- `2700.00` روی شبکه است.
- `2700.04` خارج از شبکه است و نباید بی‌صدا به `2700.00` تبدیل شود.
- `2700.0000000001` تنها در صورت اثبات اینکه اختلاف از نمایش عدد شناور است و در تلورانس از پیش مصوب قرار دارد می‌تواند پذیرفته شود؛ مقدار خام باید حفظ شود.

Digits با Tick Size یکی نیست. Decimal یا integer-scaled می‌تواند ابزار محاسباتی باشد، اما روش تبدیل باید دقت منبع را در نظر بگیرد. اگر API فقط float بدهد، `Decimal(str(value))` نمایش اعشاری قابل بازتولید از مقدار ارائه‌شده را می‌سازد، نه لزوماً مقدار ده‌دهی اصلی منبع را. سیاست نهایی، تلورانس و رفتار رد/پذیرش تا بررسی مشخصات واقعی نماد و DATA-001/BASE-004 باز است.


### 7.1 نمایش عددی مرجع برای مقایسه هندسی High / Low

**پیشنهاد این نسخه:** مقایسه هندسی High و Low روی مقدار اعشاری canonical و اعتبارسنجی‌شده انجام شود؛ نه روی binary floating-point خام و نه با گردکردن به Tick.

قرارداد پیشنهادی:

1. مقدار خام دریافتی منبع (`raw_price`) بدون تغییر نگهداری شود.
2. DATA-001 باید نمایش ورودی deterministic و بدون ابهام را مشخص کند؛ ترجیحاً رشته اعشاری canonical یا encoding دقیق معادل آن. تبدیل یک float به رشته نمایشی به‌تنهایی اثبات نمی‌کند که مقدار اعشاری اصلی منبع بازیابی شده است.
3. مقدار canonical با Decimal با precision کافی برای ورودی منبع parse شود. مقایسه (>)، (<)، (=)، (geq) و (leq) روی همین Decimal معتبرشده انجام شود. مقایسه با epsilon شناور یا tolerance تقریبی ممنوع است.
4. مقدار Decimal باید با مشخصات نماد معتبر از SYM-001، از جمله Tick Size و قواعد دقت منبع، اعتبارسنجی شود. اعتبارسنجی به معنی گردکردن/تغییر مقدار نیست.
5. اگر مقدار روی شبکه Tick نیست، تا زمانی که SYM-001 و DATA-001 ثابت نکرده‌اند این اختلاف صرفاً artefact نمایش/انتقال است، ورودی باید `INVALID_DATA` یا `BLOCKED_DATA` شود؛ مقدار نباید به نزدیک‌ترین Tick تبدیل شود.
6. Tick-integer representation فقط زمانی مجاز است که مقدار Decimal معتبرشده دقیقاً روی شبکه Tick باشد و تبدیل به integer بدون باقیمانده انجام شود. در آن حالت مقایسه integer باید دقیقاً معادل مقایسه Decimal باشد. Tick-integer یک بهینه‌سازی/نمایش معادل پس از اعتبارسنجی است، نه مجوز گردکردن.
7. Digits به‌تنهایی جایگزین Tick Size نیست. اگر Tick Size نامعلوم، صفر، ناسازگار یا revision مشخصات نامشخص باشد، مقایسه قطعی و تأیید Pivot متوقف می‌شود.

**مثال با Tick Size = 0.10:**
- `110.00` و `109.90` پس از اعتبارسنجی، Decimal معتبرند؛ مقایسه High دقیقاً انجام می‌شود و 110.00 بزرگ‌تر است.
- `110.04` خارج از شبکه 0.10 است. الگوریتم حق ندارد آن را به 110.00 گرد کند. تا روشن‌شدن علت و سیاست منبع، پنجره معتبر نیست.
- `110.0000000001` نیز خودکار برابر 110.00 فرض نمی‌شود. فقط اگر قرارداد داده ثابت کند منبع مقدار 110.00 را با artefact انتقال نمایش داده و قاعده پذیرش نسخه‌دار/قابل ممیزی وجود داشته باشد، می‌توان raw را حفظ و مقدار canonical اصلاح‌شده را با provenance جداگانه تولید کرد؛ این تبدیل بخشی از BASE-001 نیست و فعلاً OPEN است.

**آزمون مورد انتظار T34:** با Decimalهای canonical `110.00` و `109.90`، مقایسه High باید دقیقاً True باشد؛ نتیجه در اجراهای تکراری یکسان باشد.

**آزمون مورد انتظار T35:** مقدار `110.04` با Tick Size=0.10 نباید گرد شود و نباید وارد مقایسه Pivot به‌عنوان قیمت معتبر شود؛ خروجی مورد انتظار INVALID_DATA/BLOCKED_DATA طبق قرارداد داده است.

**آزمون مورد انتظار T36:** تغییر فقط encoding خام به شکلی که همان مقدار Decimal canonical را بدون از دست‌دادن دقت نشان دهد (مثلاً `110.0` در برابر `110.00`، در صورتی که DATA-001 آن‌ها را معادل تعریف کند) نباید نتیجه هندسی را تغییر دهد؛ fingerprint ورودی canonical باید یکسان باشد و raw representation برای ممیزی باقی بماند.

**آزمون مورد انتظار T37:** Tick-integer فقط برای قیمت‌های دقیقاً روی شبکه قابل ساخت است؛ برای `110.04` در Tick=0.10 تبدیل integer باید رد شود، نه گرد شود.

این پیشنهاد تا زمانی که DATA-001 نمایش عددی ورودی و SYM-001 مشخصات واقعی Tick را تصویب نکنند، تصمیم نهایی نیست. در صورت عدم امکان بازیابی مقدار اعشاری canonical قابل اعتماد از API، BASE-001 باید در حالت OPEN بماند و از ادعای مقایسه دقیق خودداری کند.

## 8. مثال‌های عددی مرجع

در مثال‌های زیر، مگر آنجا که خلافش ذکر شود، (L=2) و (R=2) صرفاً برای نمایش‌اند و مقدار مصوب پروژه نیستند. فرض بسته‌بودن و اعتبار کندل‌ها نیز فقط در مثال‌های هندسی اعمال شده است.

### مثال 1 — سقف عادی

Highها: `[100, 104, 110, 106, 103]`

انتظار: کندل سوم کاندید Swing High است؛ پس از معتبر و بسته شناخته‌شدن دو کندل سمت راست، CONFIRMED می‌شود. قیمت 110 است.

### مثال 2 — کف عادی

Lowها: `[105, 102, 98, 101, 104]`

انتظار: کندل سوم کاندید Swing Low است؛ پس از معتبر و بسته‌شدن دو کندل سمت راست، CONFIRMED می‌شود. قیمت 98 است.

### مثال 3 — دو سقف مساوی متوالی

Highها: `[100, 110, 110, 105, 103]`

انتظار با سیاست تساوی پیشنهادی: کندل دوم به علت High مساوی در سمت راست رد می‌شود؛ کندل سوم نماینده plateau و کاندید سقف است. پس از بسته‌شدن پنجره سمت راست تأیید می‌شود.

### مثال 4 — دو کف مساوی متوالی

Lowها: `[105, 100, 100, 104, 107]`

انتظار: کندل دوم رد؛ کندل سوم نماینده plateau و کاندید کف است.

### مثال 5 — سقف بالاتر در سمت راست

Highها: `[100, 104, 110, 111, 103]`

انتظار: کندل سوم Swing High نیست، زیرا High کندل چهارم بیشتر است. کندل چهارم فقط با یک کندل راست موجود، در حالت `PENDING_CONFIRMATION` می‌ماند؛ تا تکمیل دو کندل راست نتیجه قطعی ندارد.

### مثال 6 — کف پایین‌تر در سمت راست

Lowها: `[105, 102, 98, 97, 104]`

انتظار: کندل سوم Swing Low نیست؛ کندل چهارم با یک کندل راست، Pending است.

### مثال 7 — سمت راست ناقص

Highها: `[100, 104, 110, 106]` و کندل راست دوم هنوز دریافت/تأیید نشده است.

انتظار: کندل سوم حداکثر Pending است؛ CONFIRMED ممنوع.

### مثال 8 — تاریخچه چپ ناکافی

اگر برای کندل کاندید دو کندل چپ معتبر در دسترس نباشد، خروجی `INSUFFICIENT_HISTORY` است؛ L به‌طور خودکار کاهش نمی‌یابد.

### مثال 9 — بازار تخت

اگر همه Highها برابر باشند، شرط اکید سمت راست برای Swing High برقرار نیست؛ هیچ Swing High اجباری تولید نمی‌شود. همین منطق به‌صورت متقارن برای Low اعمال می‌شود.

### مثال 10 — یک کندل می‌تواند هر دو اکسترمم را داشته باشد

Highها و Lowها باید مستقل ارزیابی شوند. اگر هر دو فرمول برای همان کندل برقرار باشند، هر دو کاندید ثبت می‌شوند؛ انتخاب ساختاری بعدی خارج از BASE-001 است.

### مثال 11 — رفع داده تاریخی گمشده

اگر کندل 13:00 قبلاً وجود نداشته و پنجره‌های وابسته به علت Gap در BLOCKED_DATA بوده‌اند، ورود تاریخی آن باید نوع `HISTORICAL_INSERT` داشته باشد و همه پنجره‌های متأثر از توالی قدیم/جدید دوباره ارزیابی شوند. زمان تأیید محاسبه‌شده از زمان کشف اصلاح جدا است. بدون قرارداد HIST-002، نتیجه نهایی آن پنجره‌ها از پیش تعیین نمی‌شود.

### مثال 12 — اصلاح High و Pending شدن کاندید جدید

داده اولیه: Highهای C1..C5 برابر `[100, 104, 110, 106, 103]`. با فرض معتبر و بسته‌بودن همه این کندل‌ها، C3 تأیید شده است.

سپس High کندل C4 از 106 به 111 اصلاح می‌شود:
- C3 دیگر کاندید Swing High نیست؛ رویدادهای revision و invalidation جدید ثبت می‌شوند و رویداد تأیید اولیه C3 حفظ می‌شود.
- C4 اکنون از نظر دو کندل چپ و یک کندل راست موجود، کاندید است.
- چون کندل راست دوم C6 هنوز موجود/واجد شرایط نیست، C4 برابر `PENDING_CONFIRMATION` است، نه CONFIRMED.
- `revision_observed_time` و `revision_recorded_at` زمان‌های اصلاح‌اند و با زمان تأیید تاریخی C3 یکی نیستند.

## 9. انتخاب L و R — پروتکل پیش‌ثبت

هیچ مقدار L/R در این سند انتخاب نشده است. پیش از اجرای آزمایش باید یک پروتکل ثبت‌شده شامل موارد زیر تکمیل و نسخه‌گذاری شود:

1. دامنه جست‌وجوی زوج‌های L/R و دلیل محدودیت آن؛
2. نمادها، تایم‌فریم‌ها، دوره‌ها و منبع/نسخه داده؛
3. تقسیم زمانی Development / Validation / Out-of-Sample و قواعد جلوگیری از نشت اطلاعات در مرزها؛
4. تعریف ground truth و روش برچسب‌گذاری مستقل برای False Pivot و Missed Pivot؛
5. تعریف محاسباتی Pivot Density، Detection Delay، False Pivot Rate، Missed Pivot Rate، Parameter Stability و Structural Utility؛
6. معیارهای پذیرش، حد هم‌ارزی، وزن‌ها (اگر امتیاز ترکیبی استفاده شود) و معیار رد؛
7. حداقل کفایت نمونه و روش گزارش عدم قطعیت؛
8. قاعده انتخاب و tie-break قبل از مشاهده نتایج.

### قاعده مقایسه پیشنهادی

- ابتدا زوج‌هایی که معیارهای پذیرش پیش‌ثبت‌شده را نمی‌گذرانند حذف شوند.
- زوج‌های باقی‌مانده با معیارهای اصلی و عدم‌قطعیت مقایسه شوند؛ انتخاب بر اساس یک امتیاز پسینی یا یک دوره دلخواه ممنوع است.
- اگر چند زوج در محدوده هم‌ارزی از پیش ثبت‌شده باشند، زوجی ترجیح داده شود که در همسایگی پارامتری خود روی ناحیه پایدار بزرگ‌تری قرار دارد (مرکز plateau پایدار)، نه زوجی که فقط در یک نقطه منفرد بهترین نتیجه داده است.
- اگر چند زوج همچنان هم‌ارز و از نظر پایداری یکسان باشند، tie-break صرفاً برای تکرارپذیری به ترتیب صعودی `(L, R)` اعمال می‌شود؛ این tie-break ادعای برتری معاملاتی ندارد.
- اگر هیچ زوجی معیارها را نگذرانَد یا شواهد کافی نباشد، تصمیم OPEN/عدم انتخاب باقی می‌ماند.
- نگه‌دارنده پروژه پس از مشاهده گزارش کامل و شواهد، انتخاب را تصویب یا رد می‌کند.

آستانه‌ها، حد هم‌ارزی، وزن‌ها، دامنه جست‌وجو و کف نمونه عمداً در این سند عددگذاری نشده‌اند؛ باید پیش از آزمایش و با دلیل ثبت شوند.

## 10. آزمون‌های قابل اجرا و خروجی مورد انتظار

هر fixture باید شامل symbol/timeframe، کلید کندل‌ها، OHLC خام، وضعیت بسته/کیفیت، L/R، نسخه الگوریتم و نسخه داده باشد. در آزمون‌های زیر L=2 و R=2 فقط پارامتر fixture است.

| ID | Fixture / اقدام | خروجی مورد انتظار |
|---|---|---|
| T01 | High `[100,104,110,106,103]` | C3 Swing High؛ پس از بسته/معتبر بودن C4,C5 تأیید |
| T02 | Low `[105,102,98,101,104]` | C3 Swing Low؛ پس از بسته/معتبر بودن C4,C5 تأیید |
| T03 | High `[100,110,110,105,103]` | C2 رد؛ C3 نماینده plateau طبق سیاست پیشنهادی |
| T04 | Low `[105,100,100,104,107]` | C2 رد؛ C3 نماینده plateau |
| T05 | High `[100,104,110,111,103]` | C3 رد؛ C4 با فقط یک کندل راست Pending |
| T06 | Low `[105,102,98,97,104]` | C3 رد؛ C4 Pending |
| T07 | فقط C1..C4 از fixture T01 | C3 نباید Confirmed شود |
| T08 | کمتر از L کندل معتبر در چپ | INSUFFICIENT_HISTORY |
| T09 | تمام Highها مساوی | NO_PIVOT برای Swing High |
| T10 | کندل واجد هر دو فرمول | دو کاندید مستقل؛ حذف یکی ممنوع |
| T11 | اصلاح C4 از 106 به 111 در مثال 12 | C3 invalidated؛ C4 Pending؛ رویداد C3 اولیه immutable |
| T12 | درج تاریخی کندل گمشده در پنجره BLOCKED_DATA | تمام پنجره‌های متأثر قدیم/جدید re-evaluate |
| T13 | تغییر کندل j در توالی ثابت | همه iهای بازه `[j-R, j+L]` دوباره ارزیابی شوند |
| T14 | تغییر داده‌ای خارج از پنجره وابستگی | نتیجه پنجره‌های مستقل نباید تغییر کند |
| T15 | اجرای دوباره همان داده و همان نسخه قواعد | projection و نتایج یکسان؛ رویداد تکراری بی‌دلیل ایجاد نشود |
| T16 | Append کندل جدید بدون تغییر داده قبلی | پیوت Confirmed قبلی ثابت؛ Pending می‌تواند پیشرفت کند |
| T17 | Historical correction | رویداد Revision جدید؛ سابقه قبلی حفظ شود |
| T18 | Historical deletion | پنجره‌های وابسته و کیفیت داده دوباره ارزیابی شوند |
| T19 | replay کامل event log | وضعیت جاری دقیقاً بازسازی شود |
| T20 | OHLC با Tick=0.10 و قیمت 2700.04 | رد/INVALID_DATA طبق سیاست نهایی؛ گردکردن خاموش ممنوع |
| T21 | OHLC با Tick=0.10 و قیمت 2700.00 | از نظر شبکه Tick معتبر |
| T22 | قیمت شناور نزدیک Tick | پذیرش فقط با تلورانس مصوب و حفظ raw value |
| T23 | پایان اسمی کندل بدون داده قابل دریافت | CONFIRMED ممنوع |
| T24 | داده تاریخی بدون زمان دریافت واقعی | زمان واقعی دریافت/تأیید جعل یا استنتاج نشود |
| T25 | اجرای Prefix تا زمان T و مقایسه با projection همان زمان از اجرای کامل | رویدادهای قابل مشاهده تا T یکسان باشند |
| T26 | Append داده آینده پس از پیوت Confirmed | قیمت، pivot_bar_key، algorithm_version و event اولیه تغییر نکنند |
| T27 | تغییر revision داده و replay با همان revision | نتیجه قابل بازتولید باشد |
| T28 | Gap/تعطیلی/DST/کندل کوتاه‌شده | تا تعیین DATA-001/HIST-002 نتیجه قطعی ساخته نشود؛ fixture باید status مسدود/نامعین مورد انتظار را کنترل کند |

| T29 | همان نماد/کندل/نوع با L/R یکسان و سپس تغییر L یا R | شناسه‌ها برای تنظیم یکسان پایدار؛ تغییر هر پارامتر مؤثر parameter_set_id و pivot_id را تغییر دهد |
| T30 | اجرای دوباره Confirmed و replay با ورودی/قواعد یکسان | همان idempotency_key؛ فقط یک PIVOT_CONFIRMED برای همان انتقال |
| T31 | دو worker هم‌زمان یک Confirmed را append کنند | قید یکتایی اتمیک؛ فقط یک رویداد |
| T32 | کلید تکراری با payload متفاوت | integrity error؛ رویداد قبلی بدون تغییر |
| T33 | Invalidation و تأیید مجدد واقعی پس از revision | نسل انتقال جدید؛ event جدید مجاز، replay هر نسل بدون duplicate |
| T34 | مقایسه Decimal canonical 110.00 و 109.90 | مقایسه دقیق و قطعی؛ High اول بزرگ‌تر |
| T35 | قیمت 110.04 با Tick=0.10 | رد/Blocked؛ هیچ rounding یا ورود به مقایسه هندسی |
| T36 | encodingهای 110.0 و 110.00 با مقدار canonical یکسان | نتیجه و fingerprint canonical یکسان؛ raw محفوظ |
| T37 | تبدیل قیمت روی شبکه به Tick integer و قیمت خارج شبکه | تبدیل دقیق فقط روی شبکه؛ خارج شبکه رد شود |
| T38 | کندل مبدأ با lifecycle صریح OPEN و کیفیت موقت قابل‌اعتماد | WAITING_FOR_CENTER_CLOSE؛ Candidate منتشر نشود و OHLC موقت مصرف نشود |
| T39 | کاندید High=110 و کندل سمت راست بسته با High=110 | رد فوری NO_PIVOT؛ تساوی سمت راست مجاز نیست |
| T40 | کاندید High=110 و کندل سمت چپ برابر 110 | شرط سمت چپ برقرار؛ به‌تنهایی کاندید را رد نکند |
| T41 | کندل سمت راست باز با High موقت 111 | High موقت مصرف نشود؛ Pending تا بسته‌شدن |
| T42 | کندل سمت راست باز بعداً با High=111 بسته شود | پس از بسته‌شدن، کاندید فوراً NO_PIVOT شود |
| T43 | کندل سمت راست لازم پس از زمان مورد انتظار داده مفقود باشد | BLOCKED_DATA طبق قرارداد DATA-001/HIST-002، نه Confirmed |
| T44 | R شاهد سمت راست بسته و معتبر بدون نقض شرط | فقط پس از تکمیل R شاهد، یک Confirmed ثبت شود |
| T45 | ارزیابی UNSEEN با کیفیت نامعتبر و lifecycle=OPEN | BLOCKED_DATA بر WAITING_FOR_CENTER_CLOSE اولویت دارد |
| T46 | ارزیابی UNSEEN با L ناکافی و مرکز OPEN معتبر | INSUFFICIENT_HISTORY بر WAITING_FOR_CENTER_CLOSE اولویت دارد |
| T47 | ارزیابی UNSEEN با L کافی، مرکز CLOSED و شاهد راست ناقض | PIVOT_REJECTED → NO_PIVOT از مسیر M42؛ generation همان event ایجاد و خاتمه می‌یابد |
| T48 | ارزیابی UNSEEN با R=2 شاهد کامل و بدون تناقض از قبل موجود در snapshot منبع | M04 ابتدا فقط مرحله آغازین CANDIDATE را ثبت کند؛ M10 نخستین شاهد راست را پردازش کند و چون فقط 1 از 2 شاهد تکمیل شده، PENDING بسازد؛ M14 پس از پردازش شاهد دوم، CONFIRMED را ثبت کند؛ سه append ترتیبی و بدون ادعای نبود داده راست در منبع |
| T49 | ثبت audit-only در UNSEEN | stream_sequence افزایش، state_version صفر و generation_id تهی باقی بماند |
| T50 | audit-only و سپس رویداد state-changing | event دوم به previous_event_id audit وصل شود؛ expected sequence افزایش یابد و state_version فقط در رویداد دوم تغییر کند |
| T51 | crash قبل از commit Event Store | نه event و نه stream_head تغییر کند؛ retry یک append موفق داشته باشد |
| T52 | crash بعد از commit Event Store و قبل از projection | event و stream_head پایدار بمانند؛ projector پس از restart یک بار اعمال کند |
| T53 | crash پس از commit projection/cursor و قبل از acknowledgement | replay همان event_id در projector no-op باشد |
| T54 | دو worker با head یکسان و fingerprint متفاوت | CAS فقط یک append را بپذیرد؛ بازنده reload و reevaluate کند |
| T55 | audit-only و state-changing هم‌زمان با head یکسان | کنترل stream_sequence و previous_event_id هر دو را serialize کند؛ حداکثر یکی append اولیه را بپذیرد |

**آزمون‌های مثبت/منفی ماتریس انتقال (T56–T135 و T148–T151):**

پوشش آزمون‌های ماتریس انتقال به‌صورت بخش‌بندی‌شده است: T56–T95 آزمون‌های مثبت و T96–T135 آزمون‌های منفی M01–M40 را پوشش می‌دهند؛ T148/T149 و T150/T151 زوج‌های مثبت/منفی M41 و M42 هستند؛ T163/T164، T165/T166 و T167/T168 زوج‌های M43، M44 و M45 هستند؛ T194/T195 زوج M46 هستند. بنابراین T56–T135 به‌تنهایی پوشش M01–M46 محسوب نمی‌شود و ردیف‌های M41–M46 با زوج‌های اختصاصی یادشده پوشش داده می‌شوند. T179–T193 آزمون‌های تکمیلی و زوجی برای علت‌های BLOCKED_DATA و slot راست OPEN هستند؛ T196–T199 نیز اتمیک‌بودن، هویت deterministic و بازیابی دو stream در M39 را می‌سنجند. تعریف fixture مثبت از شرط همان ردیف ماتریس و fixture منفی از همان fixture با نقض تنها guard مشخص‌شده در ستون انتظار منفی ساخته می‌شود؛ هر بدیل جداگانه یک subcase مستقل است و چند guard در یک subcase با هم نقض نمی‌شوند. در همه آزمون‌های منفی، Event Log، stream_head، stream_sequence، state_version و projection بدون تغییر می‌مانند. M39 و M40 پارامتری‌اند و باید برای تک‌تک وضعیت‌های مبدأ مجاز فهرست‌شده اجرا شوند؛ نتیجه یک نمونه نماینده کافی نیست.

| انتقال | مثبت | منفی | انتظار منفی |
|---|---:|---:|---|
| M01 | T56 | T96 | در T96 فقط تعداد کندل‌های چپ از کمتر از L به L تغییر کند؛ quality معتبر و نبود Gap ثابت بماند |
| M02 | T57 | T97 | در T97 فقط lifecycle مرکز از OPEN صریح به CLOSED تغییر کند؛ quality موقت و L تاریخچه کافی ثابت بمانند |
| M03 | T58 | T98 | در T98 فقط علت داده‌ایِ fixture مثبت رفع شود؛ برای هر subcase فقط همان علت (quality، timestamp/ترتیب/metadata، Gap یا missing-expected) تغییر کند و سایر شروط ثابت بمانند؛ T179/T180 subcaseهای تکمیلی Gap و metadata را پوشش می‌دهند |
| M04 | T59 | T99 | در T99 فقط lifecycle مرکز از CLOSED به OPEN تغییر کند؛ کیفیت و تمام شاهدهای دیگر ثابت بمانند |
| M05 | T60 | T100 | در T100 فقط L تاریخچه چپ ناکافی باقی بماند؛ داده/مرکز/سایر شروط fixture مثبت M05 ثابت بمانند |
| M06 | T61 | T101 | در T101 فقط هیچ شاهد راست واجد شرایطی مشاهده نشده باشد؛ L تکمیل و داده معتبر بمانند |
| M07 | T62 | T102 | در T102 فقط علت داده‌ایِ fixture مثبت رفع شود؛ history boundary و سایر شروط ثابت بمانند؛ T179/T180 subcaseهای تکمیلی علت‌های غیرکیفیتی را پوشش می‌دهند |
| M08 | T63 | T103 | در T103 فقط مرکز CLOSED باشد؛ L کافی و quality موقت معتبر ثابت بمانند |
| M09 | T64 | T104 | در T104 فقط شرط هندسی ردکننده برقرار نباشد؛ کامل‌بودن و کیفیت داده ثابت بمانند |
| M10 | T65 | T105 | در T105 فقط مشاهدهٔ slot راست حذف شود؛ هندسه و سایر شروط ثابت بمانند. T187/T188 به‌طور مستقل OPEN بودن slot و عدم مصرف OHLC آن را می‌آزمایند |
| M11 | T66 | T106 | در T106 فقط شاهد راست بسته/معتبر به مقداری تغییر کند که نامساوی اکید سمت راست را نقض نکند |
| M12 | T67 | T107 | در T107 فقط مانع داده‌ای fixture مثبت رفع شود؛ T181/T182 زیرحالت‌های کیفیت/metadata و Gap را جداگانه پوشش می‌دهند |
| M13 | T68 | T108 | در T108 فقط source-coverage/history boundary به عقب برگردد تا L کندل چپ دوباره در دسترس باشد؛ هیچ slot داخلی مفقود نشود و سایر ورودی‌ها ثابت بمانند |
| M14 | T69 | T109 | در T109 فقط یکی از R شاهدها OPEN شود؛ تعداد، مقادیر و اعتبار سایر شاهدها ثابت بمانند |
| M15 | T70 | T110 | در T110 فقط شاهد ناقض به مقداری تغییر کند که نامساوی هندسی مربوط را رعایت کند |
| M16 | T71 | T111 | در T111 فقط مانع داده‌ای fixture مثبت رفع شود؛ T183/T184 زیرحالت‌های کیفیت/metadata و Gap را جداگانه پوشش می‌دهند |
| M17 | T72 | T112 | در T112 فقط source-coverage/history boundary به عقب برگردد تا L کندل چپ دوباره در دسترس باشد؛ هیچ slot داخلی مفقود نشود و سایر ورودی‌ها ثابت بمانند |
| M18 | T73 | T113 | در T113 فقط lifecycle مرکز OPEN باقی بماند؛ کیفیت موقت و L کافی ثابت بمانند |
| M19 | T74 | T114 | در T114 فقط هیچ شاهد راست واجد شرایطی موجود نباشد؛ مرکز CLOSED/معتبر و سایر شروط ثابت بمانند |
| M20 | T75 | T115 | در T115 فقط علت داده‌ای fixture مثبت رفع شود؛ T185/T186 به‌طور مستقل OPEN همراه quality نامعتبر را می‌آزمایند |
| M21 | T76 | T116 | در T116 فقط source-coverage/history boundary به عقب برگردد تا L کندل چپ دوباره در دسترس باشد؛ مرکز بسته و نبود slot داخلی مفقود ثابت بمانند |
| M22 | T77 | T117 | در T117 فقط شرط هندسی نقض نشود؛ مرکز CLOSED و معتبر باقی بماند |
| M23 | T78 | T118 | در T118 فقط lifecycle مرکز CLOSED باشد؛ علت قبلی Block رفع و کیفیت موقت معتبر باقی بماند |
| M24 | T79 | T119 | در T119 فقط source-coverage/history boundary به عقب برگردد تا L کندل چپ فراهم شود؛ علت قبلی Block رفع و نبود slot داخلی مفقود ثابت بماند |
| M25 | T80 | T120 | در T120 فقط یک شاهد راست غیرناقضِ واجد شرایط موجود باشد؛ علت Block رفع و سایر شروط ثابت بمانند |
| M26 | T81 | T121 | در T121 فقط R شاهد کامل شود؛ کیفیت معتبر و نبود تناقض ثابت بمانند |
| M27 | T82 | T122 | در T122 فقط شاهد ناقض به مقداری تغییر کند که شرط هندسی را نقض نکند؛ علت Block رفع و سایر شروط ثابت بمانند |
| M28 | T83 | T123 | در T123 فقط داده مؤثر جدید شرط هندسی را نقض نکند؛ predecessor همچنان CONFIRMED و revision معتبر باشد |
| M29 | T84 | T124 | در T124 فقط fingerprint مؤثر نسبت به نسل NO_PIVOT تغییر نکرده باشد؛ سایر شروط Candidate ثابت بمانند |
| M30 | T85 | T125 | در T125 فقط هیچ شاهد راست واجد شرایطی وجود نداشته باشد؛ fingerprint جدید، داده معتبر و مرکز بسته ثابت بمانند |
| M31 | T86 | T126 | در T126 فقط مانع داده‌ای fixture مثبت رفع شود؛ fingerprint مؤثر جدید و سایر شروط ثابت بمانند؛ T189/T190 زیرحالت‌های کیفیت و علت‌های غیرکیفیتی را پوشش می‌دهند |
| M32 | T87 | T127 | در T127 فقط source-coverage/history boundary به عقب برگردد تا L کندل چپ فراهم شود؛ fingerprint مؤثر جدید و نبود slot داخلی مفقود ثابت بمانند |
| M33 | T88 | T128 | در T128 فقط lifecycle مرکز CLOSED باشد؛ fingerprint جدید و کیفیت موقت معتبر ثابت بمانند |
| M34 | T89 | T129 | در T129 فقط invalidates_generation_id به نسل دیگری اشاره کند؛ R کامل و سایر پیوندهای generation معتبر بمانند |
| M35 | T90 | T130 | در T130 فقط داده مؤثر نسبت به نسل NO_PIVOT تغییر نکرده باشد؛ سایر شروط Candidate ثابت بمانند |
| M36 | T91 | T131 | در T131 فقط هیچ شاهد راست واجد شرایطی وجود نداشته باشد؛ تغییر مؤثر و اعتبار داده ثابت بمانند |
| M37 | T92 | T132 | در T132 فقط مانع داده‌ای fixture مثبت رفع شود؛ fingerprint مؤثر جدید و سایر شروط ثابت بمانند؛ T191/T192 زیرحالت‌های کیفیت و علت‌های غیرکیفیتی را پوشش می‌دهند |
| M38 | T93 | T133 | در T133 فقط source-coverage/history boundary به عقب برگردد تا L کندل چپ فراهم شود؛ تغییر مؤثر و نبود slot داخلی مفقود ثابت بمانند |
| M39 | T94 | T134 | در T134 به‌صورت subcaseهای مستقل، هر بار فقط یکی از این guardها نقض شود: successor وجود نداشته باشد؛ یا pivot_id جانشین مستقل نباشد؛ یا رابطه supersedes صریح وجود نداشته باشد. سایر دو guard در هر subcase معتبر بمانند؛ T196–T198 اتمیک‌بودن دو stream، crash/retry و پیوندهای مرجع را تکمیل می‌کنند |
| M40 | T95 | T135 | کنترل منفی: درخواست ثبت `PIVOT_REEVALUATION_COMPLETED` با resulting_state_version = expected_previous_state_version + 1، درحالی‌که سایر فیلدها و head معتبرند. append باید به‌علت تغییر غیرمجاز state_version رد شود؛ هیچ event یا تغییر stream_head/stream_sequence/state_version/projection/applied-cursor پذیرفته نشود. آزمون مثبت T95 باید در مقابل ثابت‌ماندن state_version و افزایش دقیقاً یک‌واحدی stream_sequence را اثبات کند |
| M41 | T148 | T149 | در T149 فقط شرط R کامل نقض شود؛ parent_generation_id و invalidates_generation_id معتبر بمانند |
| M42 | T47, T150 | T151 | T47 شاهد راست ناقض را می‌آزماید؛ T150 دو fixture مثبت مستقل برای نقض فقط سمت چپ و فقط سمت راست دارد؛ T151 برای هر fixture فقط همان شاهد ناقض را به مقدار غیرناقض تغییر می‌دهد و سایر داده‌ها ثابت می‌مانند |
| M43 | T163 | T164 | در T164 فقط شاهد هندسی ناقض به مقداری تغییر کند که نامساوی متناظر را رعایت کند؛ fingerprint جدید و سایر شروط ثابت بمانند |
| M44 | T165 | T166 | در T166 فقط شاهد هندسی ناقض به مقداری تغییر کند که نامساوی متناظر را رعایت کند؛ fingerprint جدید و سایر شروط ثابت بمانند |
| M45 | T167 | T168 | در T168 فقط lifecycle مرکز از OPEN به CLOSED تغییر کند؛ fingerprint جدید، L کافی و quality معتبر ثابت بمانند |
| M46 | T194 | T195 | در T195 فقط یکی از شروط لازم برای تأیید مستقیم نسل تازه نقض شود (هر guard در subcase مستقل)؛ سایر داده‌ها، fingerprint و پیوند parent ثابت بمانند |

**آزمون‌های مستقل اصلاح تاریخی، Gap، crash و رقابت:**

- **T136 — چند اصلاح تاریخی در یک generation فعال:** پس از شروع G1 سه اصلاح مؤثر متوالی روی کندل‌های همسایه اعمال شود؛ پنجره‌های وابسته هر بار reevaluate و fingerprint مطابق ورودی جاری تغییر کند، اما generation_no تا پایان G1 ثابت بماند. eventها append-only و replay deterministic باشند.
- **T137 — بازگشت از INVALIDATED به Pending:** G1 invalidated شود؛ اصلاح مؤثر بعدی G2 را با PIVOT_GENERATION_REOPENED → PENDING_CONFIRMATION آغاز کند. تا تکمیل R شاهد Confirmed ممنوع؛ پس از تکمیل شواهد، PIVOT_RECONFIRMED همان G2 را Confirmed کند.
- **T138 — رفع Gap با درج تاریخی:** پنجره BLOCKED_DATA/GAP_UNRESOLVED باشد؛ HISTORICAL_INSERT مطابق HIST-002 انجام شود؛ fingerprint همسایگی/Gap تغییر و تمام پنجره‌های affected از توالی قدیم و جدید reevaluate شوند. نتیجه بر اساس داده نهایی و قرارداد HIST-002 تعیین شود.
- **T139 — رفع Gap با اصلاح/حذف رکورد نامعتبر:** رکورد مانع پیوستگی اصلاح/حذف شود؛ fingerprint پنجره‌های متأثر تغییر کند، پنجره‌های نامرتبط ثابت بمانند و global revision نامرتبط وارد هویت رویداد نشود.
- **T140 — crash قبل از commit append:** worker پیش از commit پایدار متوقف شود؛ پس از restart event پذیرفته‌شده وجود نداشته باشد و retry همان transition را یک‌بار ثبت کند.
- **T141 — crash پس از append و پیش از projection:** تراکنش Event Store شامل event و stream_head پایدار commit شده ولی projector event را اعمال نکرده باشد؛ پس از restart projector از آخرین applied sequence ادامه دهد و event را دقیقاً یک‌بار در projection مؤثر کند. applied_event_id/sequence از double-apply جلوگیری کند. این crash point باید قابل مشاهده باشد و با تراکنش مشترک append/projection حذف نشود.
- **T142 — crash پس از projection و پیش از acknowledgement:** projection و cursor در تراکنش اتمیک خود commit شده‌اند؛ retry همان event_id باید در Event Store duplicate/no-op و در projector already-applied/no-op باشد؛ projection و log دوبل نشوند.
- **T143 — رقابت Workerها با ورودی‌های متفاوت:** دو worker با expected state_version، expected stream_sequence و previous_event_id یکسان و fingerprintهای W-A/W-B متفاوت append بخواهند. stream_head CAS فقط یکی را می‌پذیرد؛ بازنده reload و reevaluate کند. اگر ordering ورودی‌ها طبق HIST-002 قابل تعیین نیست، هیچ‌کدام به‌عنوان revision نهایی انتخاب نشود و ارزیابی با BLOCKED_DATA/REVISION_ORDER_UNRESOLVED باقی بماند.
- **T144 — worker قدیمی پس از worker جدید:** worker با revision/sequence قدیمی پس از پذیرش ورودی جدید append بخواهد؛ stale در CAS stream_head رد شود، مگر همان event_id قبلاً ثبت شده باشد که در آن صورت فقط no-op است.
- **T145 — fingerprint همسایگی و Gap:** درج/حذف/اصلاح کندل در neighbor slots مؤثر یا تغییر classification/adjacency یک Gap، fingerprint را تغییر دهد؛ تغییر دور از پنجره که همسایگی/Gap را عوض نمی‌کند fingerprint را ثابت نگه دارد.
- **T146 — golden fixture canonical JSON:** canonical JSON دقیق fixture باید byte-for-byte برابر expected باشد؛ مقایسه صرف Hash کافی نیست.

```json
{
  "canonicalization_schema": "BASE001-CJ-1",
  "decimal_price": "110",
  "event_type": "PIVOT_CONFIRMED",
  "nullable_note": null,
  "pivot_id": "P-1"
}
```

Expected canonical JSON (بدون whitespace):
```text
{"canonicalization_schema":"BASE001-CJ-1","decimal_price":"110","event_type":"PIVOT_CONFIRMED","nullable_note":null,"pivot_id":"P-1"}
```

Expected canonical UTF-8 bytes (Hex، بدون BOM):
```text
7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c22646563696d616c5f7072696365223a22313130222c226576656e745f74797065223a225049564f545f434f4e4649524d4544222c226e756c6c61626c655f6e6f7465223a6e756c6c2c227069766f745f6964223a22502d31227d
```

Hash input prefix: UTF-8 `BASE001:GOLDEN_FIXTURE:v1` followed by one NUL byte. Expected prefix Hex:
```text
424153453030313a474f4c44454e5f464958545552453a763100
```

Expected SHA-256 of (prefix bytes || canonical JSON bytes):
```text
7a4c29014382ce90db1f0e035300697db1cd8836032a8a41fc7ea0dfe74df2c4
```

T146 باید canonical JSON، canonical bytes/Hex و SHA-256 را مستقل assert کند. جابه‌جایی ترتیب کلیدهای ورودی باید همین expectedها را بسازد؛ تغییر null به absence باید JSON/bytes/hash را تغییر دهد.

- **T147 — golden fixture negative control:** تغییر یک byte، حذف null، تغییر Decimal یا prefix باید expected JSON/bytes یا digest را تغییر دهد؛ مقایسه صرف دو Hash تولیدشده توسط خود implementation کافی نیست.

### بردارهای تکمیلی Canonicalization (Expected مستقل)

تمام SHAهای این بخش با prefix باینری مشترک UTF-8 برابر BASE001:GOLDEN_FIXTURE:v1 به‌علاوه یک NUL محاسبه شده‌اند. JSONها بدون whitespace و با UTF-8 هستند. این بردارها expected مستقل‌اند؛ implementation نباید expected را در زمان آزمون از همان serializer مورد آزمون تولید کند.

**V1 — Unicode NFC value**
- ورودی label: cafe\u0301 (decomposed)
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","label":"café"}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c226c6162656c223a22636166c3a9227d
- Expected SHA-256: 3bd284a2722f5a0e129a2e1d86ddeb01f0d02ca5345dac21c7b214fcc0bf4263

**V2 — Decimal negative zero**
- ورودی‌های هم‌ارز: -0، -0.000 و 0.000
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","decimal_price":"0"}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c22646563696d616c5f7072696365223a2230227d
- Expected SHA-256: 7a2c3dea802d58bbacfd621db90b88411d98202c5b50efa6f35923804c1f56bb

**V3 — signed int64 boundaries**
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","max_int64":9223372036854775807,"min_int64":-9223372036854775808}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c226d61785f696e743634223a393232333337323033363835343737353830372c226d696e5f696e743634223a2d393232333337323033363835343737353830387d
- Expected SHA-256: 363156a1254b5fac2ade658525af29300d4310d8eaa5cf816cc52399bf00e2fa

**V4 — positive integer outside signed int64 as schema-defined decimal string**
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","outside_int64":"9223372036854775808"}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c226f7574736964655f696e743634223a2239323233333732303336383534373735383038227d
- Expected SHA-256: 363098f34f7eaa9e8f1a777a362d4a7ab86e5fcb2a1a36741e961e864eca5358

**V8 — negative integer outside signed int64 as schema-defined decimal string**
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","outside_int64":"-9223372036854775809"}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c226f7574736964655f696e743634223a222d39323233333732303336383534373735383039227d
- Expected SHA-256: 3e07553836a82c5c347d90fbb4c7c79f7d1f810fd63ee09e4205ae0ac60cda25

**V5 — UTC timestamp, microsecond fixture profile**
- ورودی‌های هم‌ارز: 2026-11-28T15:34:56.123456+03:00 و 2026-11-28T12:34:56.123456Z
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","timestamp":"2026-11-28T12:34:56.123456Z"}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c2274696d657374616d70223a22323032362d31312d32385431323a33343a35362e3132333435365a227d
- Expected SHA-256: efa742f9752e4d0c4be3df8de75b4f6bad54928461073785aca082889476375c

**V6 — control-character escaping**
- مقدار متن شامل NUL، newline، tab، quote و backslash است.
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","text":"A\u0000\n\t\"\\Z"}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c2274657874223a22415c75303030305c6e5c745c225c5c5a227d
- Expected SHA-256: 096353820dd68eaea9e04f27b3c1f77f72577545e3b99d26dd8b3ef82bd6b1a2

**V7 — deterministic set ordering**
- ورودی set: ["z","a"]
- Expected JSON: {"canonicalization_schema":"BASE001-CJ-1","members":["a","z"]}
- Expected bytes hex: 7b2263616e6f6e6963616c697a6174696f6e5f736368656d61223a22424153453030312d434a2d31222c226d656d62657273223a5b2261222c227a225d7d
- Expected SHA-256: 28b305e498390cce455db6c20e21e24b585e5e447f89f53139fbeacb2007733d

برای V1 تا V8، آزمون باید هر سه مورد JSON/bytes/hash را دقیقاً با expected بالا مقایسه کند. V1 باید از ورودی decomposed به خروجی composed برسد؛ V2 باید هر سه ورودی را به یک بردار برساند؛ V3/V4/V8 مرز integer و نوع رشته را در هر دو سمت مثبت و منفی رعایت کنند؛ V5 فقط معادل‌بودن timezoneها را در پروفایل microsecond ثابت کند؛ V6 escapeها را byte-for-byte بسنجد؛ V7 مستقل از ترتیب iteration ورودی مرتب شود. این بردارها تصمیمی درباره precision نهایی timestampهای بازار یا سیاست Tick ایجاد نمی‌کنند.

**بردارهای رد بدون digest:**
- **R1 — NFC key collision:** object با کلیدهای خام é و e\u0301 پس از NFC دارای کلید تکراری است؛ ورودی باید پیش از canonical JSON و hash رد شود.
- **R2 — duplicate set member:** مجموعه‌ای که دو عضو آن پس از canonicalization یکسان‌اند باید پیش از hash رد شود؛ حذف عضو تکراری مجاز نیست.

- **T148 — تکمیل generation بازشده:** پس از M30 و تکمیل R شاهد، PIVOT_RECONFIRMED از PENDING_CONFIRMATION به CONFIRMED در همان generation پذیرفته شود؛ generation_no افزایش اضافی نداشته باشد و invalidates_generation_id به نسل قبلی متصل بماند.
- **T149 — رد Reconfirmed زودرس:** همان fixture T148 با R ناقص (تنها guard نقض‌شده) اجرا شود؛ parent_generation_id و invalidates_generation_id معتبر بمانند؛ هیچ event پذیرفته‌شده و هیچ تغییر sequence/version/projection رخ ندهد.
- **T150 — UNSEEN مستقیم به NO_PIVOT:** دو fixture مثبت مستقل اجرا شود؛ در هر دو، مرکز CLOSED/نهایی/معتبر، L تاریخچه کافی، کیفیت/ترتیب معتبر و نبود Gap برقرار باشد. (A) فقط یک شاهد چپ بسته/معتبر نامساوی سمت چپ را نقض کند و تمام شاهدهای راست موجود نامساوی سمت راست را رعایت کنند؛ (B) فقط یک شاهد راست بسته/معتبر نامساوی اکید سمت راست را نقض کند و تمام شاهدهای چپ نامساوی سمت چپ را رعایت کنند. هر fixture باید PIVOT_REJECTED → NO_PIVOT را از UNSEEN بپذیرد و generation را در همان event ایجاد و خاتمه دهد. این قاعده برای Swing High و Swing Low با نامساوی‌های قرینه آزموده شود؛ در هر fixture فقط یک شاهد سمت چپ ناقض است و تمام شاهدهای چپ دیگر و همه شاهدهای راست نامساوی خود را رعایت می‌کنند، یا برعکس فقط یک شاهد سمت راست ناقض است و تمام شاهدهای دیگر compliant هستند.
- **T151 — رد M42 با کنترل منفی:** دو کنترل منفی متناظر با T150 اجرا شود. در کنترل A فقط همان شاهد چپِ ناقض به مقداری تغییر کند که نامساوی سمت چپ را رعایت کند؛ در کنترل B فقط همان شاهد راستِ ناقض به مقداری تغییر کند که نامساوی اکید سمت راست را رعایت کند. همه پیش‌شرط‌ها و سایر شاهدها ثابت بمانند؛ M42 در هر دو کنترل رد شود و هیچ event، stream_head، sequence، state_version یا projection تغییر نکند. هر دو کنترل برای Swing High و Swing Low با نامساوی قرینه اجرا شوند.
- **T163 — INVALIDATED به NO_PIVOT:** با fingerprint مؤثر جدید و داده/مرکز/L معتبر، یک شاهد چپ یا راست نامساوی متناظر را نقض کند؛ PIVOT_GENERATION_REJECTED یک generation تازه ایجاد و همان رویداد آن را در NO_PIVOT خاتمه دهد؛ parent_generation_id و invalidates_generation_id هر دو به نسل قبلی متصل باشند.
- **T164 — رد M43:** همان fixture T163 با تغییر تنها شاهد ناقض به مقدار compliant اجرا شود؛ M43 رد شود و هیچ event/sequence/version/projection تغییر نکند.
- **T165 — NO_PIVOT به generation تازه NO_PIVOT:** پس از تغییر مؤثر fingerprint، داده معتبر و مرکز بسته، شاهد هندسی همچنان شرط سمت چپ یا راست را نقض کند؛ PIVOT_GENERATION_REJECTED نسل تازه را در همان رویداد ایجاد و خاتمه دهد؛ parent_generation_id به نسل ردشده قبلی و invalidates_generation_id به null متصل باشد.
- **T166 — رد M44:** همان fixture T165 با تغییر تنها شاهد ناقض به مقدار compliant اجرا شود؛ M44 رد شود و هیچ event/sequence/version/projection تغییر نکند.
- **T167 — NO_PIVOT به WAITING:** fingerprint مؤثر جدید، L کافی، quality موقت معتبر و lifecycle مرکز صریحاً OPEN باشد؛ generation جدید با PIVOT_GENERATION_REOPENED در WAITING_FOR_CENTER_CLOSE آغاز شود؛ parent_generation_id به نسل ردشده قبلی و invalidates_generation_id به null متصل باشد.
- **T168 — رد M45:** همان fixture T167 با تغییر تنها lifecycle مرکز از OPEN به CLOSED اجرا شود؛ M45 رد شود و هیچ event/sequence/version/projection تغییر نکند.

- **T179 — UNSEEN/INSUFFICIENT_HISTORY به BLOCKED_DATA برای علت‌های غیرکیفیتی:** برای M03 و M07، subcaseهای مستقلِ Gap داخلی unresolved، timestamp/ترتیب/metadata نامعتبر و missing-expected پس از مهلت مصوب اجرا شوند؛ هر subcase باید با reason دقیق به BLOCKED_DATA برسد و هیچ‌کدام با INSUFFICIENT_HISTORY یا WAITING اشتباه نشود.
- **T180 — کنترل منفی T179:** در هر subcase فقط همان مانع داده‌ای رفع شود؛ M03/M07 نباید پذیرفته شوند و هیچ event، sequence، version یا projection تغییر نکند.
- **T181 — CANDIDATE به BLOCKED_DATA با افت کیفیت/اعتبار:** از CANDIDATE، subcaseهای مستقلِ invalid OHLC/quality، timestamp نامعتبر، ترتیب/metadata نامعتبر، Gap unresolved و missing-expected پس از مهلت اجرا شوند؛ هرکدام M12 را با reason دقیق فعال کنند.
- **T182 — کنترل منفی T181:** در هر subcase فقط همان مانع رفع شود؛ M12 رد شود و هیچ event، sequence، version یا projection تغییر نکند.
- **T183 — PENDING_CONFIRMATION به BLOCKED_DATA:** همان مجموعه علت‌های مستقل T181 از وضعیت PENDING_CONFIRMATION اجرا شود؛ M16 باید BLOCKED_DATA را ثبت کند و Pending را برای داده نامعتبر حفظ نکند.
- **T184 — کنترل منفی T183:** در هر subcase فقط همان مانع رفع شود؛ M16 رد شود و هیچ event، sequence، version یا projection تغییر نکند.
- **T185 — WAITING_FOR_CENTER_CLOSE به BLOCKED_DATA در حالی که مرکز هنوز OPEN است:** کیفیت موقت معتبر به نامعتبر تبدیل شود؛ M20 باید BLOCKED_DATA با reason کیفیت را ثبت کند و lifecycle=OPEN را به‌عنوان metadata نگه دارد. زیرحالت‌های Gap و metadata نامعتبر نیز جداگانه اجرا شوند.
- **T186 — کنترل منفی T185:** فقط همان علت داده‌ای رفع شود و کیفیت موقت معتبر گردد؛ M20 رد شود و هیچ event، sequence، version یا projection تغییر نکند.
- **T187 — slot راست OPEN به Pending:** پس از CANDIDATE، مشاهدهٔ اولین slot راست با lifecycle صریح OPEN باید از طریق M10 به PENDING_CONFIRMATION برسد؛ High/Low موقت نباید خوانده یا با Pivot مقایسه شود و تعداد شاهدهای واجد شرایط R افزایش نیابد.
- **T188 — کنترل منفی T187:** فقط مشاهدهٔ slot راست حذف شود؛ M10 رد شود و هیچ event، sequence، version یا projection تغییر نکند.
- **T189 — INVALIDATED به BLOCKED_DATA:** با fingerprint مؤثر جدید، M31 باید برای subcaseهای مستقلِ quality/OHLC نامعتبر، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved و missing-expected پس از مهلت مصوب، generation تازه را در BLOCKED_DATA آغاز کند؛ علت دقیق و پیوند generation حفظ شود.
- **T190 — کنترل منفی T189:** در هر subcase فقط همان مانع داده‌ای رفع شود؛ M31 رد شود و هیچ event، sequence، version یا projection تغییر نکند.
- **T191 — NO_PIVOT به BLOCKED_DATA:** پس از تغییر fingerprint مؤثر، M37 باید برای subcaseهای مستقلِ quality/OHLC نامعتبر، timestamp/ترتیب/metadata نامعتبر، Gap داخلی unresolved و missing-expected پس از مهلت مصوب، generation تازه را در BLOCKED_DATA آغاز کند؛ parent_generation_id به نسل ردشده و invalidates_generation_id به null متصل بماند.
- **T192 — کنترل منفی T191:** در هر subcase فقط همان مانع داده‌ای رفع شود؛ M37 رد شود و هیچ event، sequence، version یا projection تغییر نکند.

- **T193 — deterministic fingerprint برای ورودی نامعتبر:** پس از تصویب encoding در DATA-001/HIST-002، fixtureهای مستقل INVALID_OHLC (از جمله NaN/Infinity در ورودی خام)، INVALID_TIMESTAMP، INVALID_METADATA و GAP/MISSING_EXPECTED باید validation outcome و raw representation را بدون serialise کردن NaN/Infinity به‌عنوان JSON number به fingerprint قطعی تبدیل کنند؛ retry/replay همان ورودی باید همان fingerprint و idempotency key را بدهد، و تغییر مؤثر raw input یا reason باید fingerprint را تغییر دهد. تا تصویب byte-level encoding، این آزمون BLOCKED/NOT IMPLEMENTED است و نباید PASS فرض شود.

- **T194 — تأیید مستقیم generation تازه پس از NO_PIVOT:** پس از M46، fingerprint مؤثر جدید و معتبر باشد؛ مرکز CLOSED و L/R کامل، متوالی و معتبر و تمام نامساوی‌ها برقرار باشند. `PIVOT_GENERATION_CONFIRMED` باید generation_no را دقیقاً یک واحد افزایش دهد، parent_generation_id را به generation ردشده قبلی وصل کند، invalidates_generation_id را null نگه دارد و همان event را در CONFIRMED ثبت کند؛ رویداد `PIVOT_RECONFIRMED` نباید استفاده شود.
- **T195 — کنترل منفی M46:** برای هر guard M46 یک subcase مستقل بساز؛ fingerprint جدید، داده معتبر و سایر شروط ثابت بمانند و فقط همان guard (مانند R ناقص/OPEN، L ناکافی، نقض هندسی، مرکز OPEN یا parent link نامعتبر) نقض شود. M46 رد شود و هیچ event، sequence، state_version، generation association یا projection تغییر نکند.
- **T196 — M39 اتمیک بین دو stream:** عملیات جانشینی را با source و successor دارای headهای مستقل اجرا کن. در یک commit پذیرفته‌شده باید eventِ SUPERSEDED مبدأ، اولین event پذیرفته‌شده successor و رابطه supersedes با شناسه عملیات deterministic همگی durable شوند؛ هیچ حالت میانی نباید در streamها یا projection به‌عنوان جانشینی نهایی قابل مشاهده باشد.
- **T197 — crash/retry در M39:** اجرای M39 را در هر مرز پیش از commit و پس از commit، ولی پیش از acknowledgement، متوقف و بازیابی کن. پیش از commit هیچ‌یک از دو stream نباید تغییر پذیرفته‌شده داشته باشد؛ پس از commit، retry همان operation_id باید no-op باشد و دقیقاً یک source event، یک successor initial event و یک رابطه معتبر باقی بماند؛ duplicate یا orphan ممنوع است.
- **T198 — کنترل منفی/تعارض M39:** اگر یکی از دو expected head stale باشد، successor با source ناسازگار باشد، operation_id یکسان با payload/رابطه متفاوت برسد، یا هر یک از دو قید یکتایی نقض شود، کل عملیات باید بدون تغییر در هر دو stream، head، generation association و projection رد شود؛ commit یک‌طرفه ممنوع است.
- **T199 — هویت deterministic عملیات M39:** اجرای fixture جانشینی یکسان در processهای مستقل باید `supersession_operation_id` یکسان و byte-exact تولید کند؛ تغییر source generation/version/last_event_id، successor pivot_id، event آغازین successor یا هر یک از دو fingerprint مؤثر باید شناسه را تغییر دهد؛ تغییر زمان اجرا یا provenance نباید اثر بگذارد. هیچ event_id یا idempotency_key نباید ورودی محاسبه operation_id باشد.

### خواص سراسری (Property / Regression)

- **Prefix causality:** اجرای الگوریتم فقط با داده قابل مشاهده تا T نباید از داده بعد از T استفاده کند.
- **Append invariance:** append آینده، رویدادهای تأییدشده قبلی را بازنویسی نمی‌کند؛ فقط وضعیت‌های Pending می‌توانند با شواهد جدید پیشرفت کنند.
- **Event immutability:** هیچ event ثبت‌شده update/delete نمی‌شود.
- **Revision reproducibility:** با یکسان بودن داده نسخه‌دار، الگوریتم و پارامترها، projection بازسازی‌شده یکسان است.
- **Affected-window completeness:** هیچ پنجره‌ای که ورودی یا عضویت همسایه‌هایش تغییر کرده از بازبینی جا نمی‌ماند.
- **No silent normalization:** مقدار خام قیمت و اختلاف نرمال‌سازی قابل مشاهده و ممیزی باقی می‌مانند.

## 11. تصمیم‌ها و وابستگی‌های باز

| شناسه | موضوع | وضعیت |
|---|---|---|
| D01 | تعداد L | OPEN؛ باید با پروتکل آزمایش انتخاب شود |
| D02 | تعداد R | OPEN؛ باید با پروتکل آزمایش انتخاب شود |
| D03 | انتخاب آخرین اکسترمم مساوی | پیشنهاد؛ نیازمند تصویب |
| D04 | رفتار plateauهای طولانی/تخت | نیازمند تصویب و fixture تکمیلی |
| D05 | تفکیک Detection از Qualification | پیشنهاد معماری؛ نیازمند تصویب |
| D06 | status code و علت‌های BLOCKED | وابسته به DATA-001/HIST-002 |
| D07 | تعریف بسته‌شدن کندل و source availability | وابسته به DATA-001 |
| D08 | Gap، تعطیلی، داده دیررس و حذف تاریخی | وابسته به HIST-002 |
| D09 | کلید زمانی پایدار کندل | وابسته به DATA-001 |
| D10 | Tick Size و مشخصات معتبر نماد | وابسته به SYM-001 |
| D11 | تلورانس عددی و نمایش دقیق قیمت | وابسته به DATA-001/SYM-001/BASE-004 |
| D12 | رویدادها، projection و شناسه‌های پایدار | پیشنهاد معماری؛ نیازمند تصویب |
| D13 | محدوده کامل re-evaluation برای insert/delete و Gap | وابسته به HIST-002 |
| D14 | دامنه جست‌وجو و معیارهای پذیرش L/R | OPEN؛ پیش‌ثبت قبل از آزمایش |
| D15 | قاعده انتخاب نهایی و tie-break | پیشنهاد در بخش 9؛ نیازمند تصویب |
| D16 | نسخه الگوریتم و روش ثبت fixtureها | OPEN |

| D17 | تعریف عملیاتی CANDIDATE/PENDING و رفتار کندل باز/مفقود | پیشنهاد در بخش 4.1؛ نیازمند تصویب و قرارداد DATA-001/HIST-002 |
| D18 | parameter_set_id و وابستگی pivot_id به L/R و سیاست‌های مؤثر | پیشنهاد deterministic در بخش 6.2.1؛ نیازمند تصویب |
| D19 | Event Idempotency، fingerprint مؤثر پنجره، کنترل نسخه وضعیت و ترتیب علّی | پیشنهاد در بخش 6.5؛ نیازمند تصویب و هم‌راستاسازی با schema ذخیره‌سازی |
| D20 | نمایش عددی مقایسه High/Low | پیشنهاد Decimal canonical پس از اعتبارسنجی؛ وابسته به DATA-001/SYM-001، OPEN |
| D21 | جداسازی lifecycle کندل از data quality و تعریف WAITING_FOR_CENTER_CLOSE | پیشنهاد در بخش 4.1؛ وابسته به DATA-001/HIST-002، OPEN |
| D22 | ماتریس انتقال وضعیت و معنای رویدادهای رد/ابطال/تأیید مجدد | پیشنهاد در بخش 6.1 و 6.5؛ OPEN |
| D23 | قرارداد canonical serialization و fingerprint/hash | پیشنهاد در بخش 6.5؛ OPEN |
| D24 | تفکیک stream_sequence از state_version و رفتار رویدادهای audit-only | پیشنهاد در بخش 6.5؛ OPEN |
| D25 | قرارداد generation، پایان/بازگشایی و پیوند invalidation/reconfirmation | پیشنهاد در بخش 6.2.2 و ماتریس؛ OPEN |
| D26 | تکمیل ماتریس انتقال و آزمون مثبت/منفی تمام ردیف‌ها | پیشنهاد در بخش 6.5 و آزمون‌ها؛ OPEN |
| D27 | قرارداد همسایگی/GAP در effective_window_fingerprint و هم‌راستایی با HIST-002 | وابسته به HIST-002؛ OPEN |
| D28 | بازیابی crash میان append/projection و golden serialization fixtures | پیشنهاد در آزمون‌ها؛ OPEN |
| D29 | byte-level fingerprint و idempotency برای ورودی‌های نامعتبر/غیرقابل canonicalize | وابسته به DATA-001/HIST-002؛ OPEN |

### وابستگی‌ها

- **DATA-001:** schema کندل، کلید زمانی، ترتیب، وضعیت بسته، زمان منبع/مشاهده، نسخه داده و semantics پیام.
- **HIST-002:** Gap، تاریخچه ناقص، کندل دیررس، بازار بسته، حذف/درج تاریخی و محدوده بازبینی مجدد.
- **SYM-001:** مشخصات واقعی نماد و Tick Size.
- **BASE-004:** ATR، تلورانس و نرمال‌سازی قیمت.

هیچ‌یک از این وابستگی‌ها در این سند به‌صورت فرضی حل نشده‌اند.

## 12. معیار خروج از پیش‌نویس

BASE-001 فقط زمانی برای تصویب نهایی آماده است که:

- تعریف ریاضی و سیاست تساوی تصویب شود؛
- قرارداد عملیاتی CANDIDATE/PENDING، کندل مبدأ باز، شاهد سمت راست باز/مفقود و رد فوری بر اثر High/Low بالاتر یا مساوی تصویب شود؛
- هویت pivot_id به L/R یا parameter_set_id content-addressed وابسته و با fixture اثبات شود؛
- Event Idempotency برای retry، restart، replay و worker هم‌زمان با fingerprint مؤثر پنجره، uniqueness اتمیک، کنترل نسخه قبلی/CAS و ترتیب علّی per-pivot اثبات شود؛
- Revision سراسری از revision مؤثر پنجره تفکیک شود و شناسه revision نامرتبط نتواند کلید Confirmed را تغییر دهد؛
- lifecycle بازبودن کندل به‌صورت `WAITING_FOR_CENTER_CLOSE` از `BLOCKED_DATA`، کیفیت نامعتبر و Gap مستقل و قابل تشخیص باشد؛
- مسیرهای خروج از INSUFFICIENT_HISTORY و WAITING_FOR_CENTER_CLOSE، بازیابی INVALIDATED، انتقال‌های ممنوع و آزمون مثبت/منفی متناظر هر ردیف تصویب شوند؛
- generation lifecycle، generation_id، زمان ایجاد/پایان، رفتار اصلاح‌های تاریخی متوالی و پیوند PIVOT_REJECTED/PIVOT_INVALIDATED/PIVOT_RECONFIRMED تصویب و آزمون شوند؛
- effective_window_fingerprint با HIST-002 برای neighbor slots، adjacency و Gap هماهنگ شود؛
- crash recovery میان append/projection و مجموعه golden canonical JSON/bytes/Hex/SHA-256 با fixtureهای مستقل آزمون شوند;
- encoding قطعی raw input و validation outcome برای fingerprint/idempotency داده نامعتبر تصویب و آزمون شود؛ NaN/Infinity نباید به JSON number تبدیل شوند؛
- قرارداد byte-level serialization و semantics دقیق `stream_sequence`/`state_version` تصویب شود;
- نمایش عددی مقایسه High/Low با DATA-001 و SYM-001 هماهنگ و بدون نرمال‌سازی خاموش تصویب شود؛
- رفتار plateau، هم‌زمانی High/Low و داده ناکافی بدون ابهام باشد؛
- قرارداد کندل بسته و زمان دسترسی از DATA-001 روشن باشد؛
- Gap و اصلاح داده از HIST-002 روشن باشد؛
- رویدادهای Append-only و بازبینی تمام پنجره‌های متأثر تصویب شوند؛
- سیاست Tick و دقت قیمت با SYM-001/BASE-004 هماهنگ شود؛
- پروتکل انتخاب L/R پیش از مشاهده نتایج ثبت شود؛
- fixtureها و آزمون‌های این سند پیاده‌سازی و اجرا شوند و شواهد مستقل بازبینی شوند؛
- عدم Look-ahead، عدم بازنویسی تاریخچه و بازیابی deterministic اثبات شود.

**وضعیت نهایی این نسخه: OPEN / NOT APPROVED.** این سند فقط مشخصات طراحی را ثبت می‌کند؛ هیچ کد موتور Swing، وابستگی اجرایی یا قابلیت معامله ایجاد نمی‌کند.
