# قرارداد مصرف‌کننده چارت MT5 — پیش‌نویس

**مالکیت سند:** مرز Chart Adapter و اشیای نمایشی برای CHART-001/CHART-002؛ نه الگوریتم تحلیل.

## CHART-C01 — مراجع و دامنه
- رفتار نمای چارت و رسم: PROJECT_SPECIFICATION بخش ۵.
- منبع داده/کندل چارت: CHART-002 در Decision Register.
- انتخاب چارت و رفتار نمای کاربر: CHART-001.
- زمان اجرا: Roadmap Phase 6؛ پس از Gate بک‌تست Phase 5.
- ارتباط Python/MQL5: فقط IPC-001 و قرارداد مستقل IPC.

## CHART-C02 — مالکیت یگانه پیشنهادی
- Chart Adapter فقط خروجی canonical را به اشیای چارت تبدیل می‌کند.
- Object ID module فقط هویت/namespace و جلوگیری از duplicate را مدیریت می‌کند.
- Layers فقط گروه‌بندی/نمایش لایه‌ها را مدیریت می‌کند.
- منبع کندل و پنجره داده تابع CHART-002 است؛ Chart Adapter منبع تحلیلی موازی نمی‌سازد.
- محاسبه سیگنال، Entry/SL/TP و ساختار بازار متعلق به موتورهای اصلی است؛ چارت آن‌ها را دوباره محاسبه نمی‌کند.

درخت هدف فعلی: chart/adapter.py، chart/object_ids.py و chart/layers.py. مسیر جدید بدون بازنگری درخت ایجاد نشود.

## CHART-C03 — ورودی و خروجی
ورودی: canonical signal/analysis records، نسخه‌ها، provenance، وضعیت‌ها و زمان‌های معتبر. هویت evidence_id/family/parent و provenance تحلیلی تابع Evidence Contract، EVID-C03/C04 و BASE-008 است؛ Chart فقط ارجاع می‌دهد و شناسه یا family موازی نمی‌سازد.
خروجی: اشیای نمایشی با reference به رکورد منبع، object identity پایدار، نوع لایه و نتیجه عملیات نمایش.

فیلدهای canonical و شناسه‌ها از DATA-001 و قرارداد Signal می‌آیند؛ این سند schema دوم تعریف نمی‌کند.

## CHART-C04 — مالکیت اشیای چارت
- فقط اشیایی که برنامه مالکیت آن‌ها را با namespace و ID قابل تشخیص ثبت کرده مجاز به update/delete هستند.
- اشیای دستی کاربر خارج از مالکیت برنامه‌اند و نباید تغییر/حذف شوند.
- restart نباید object duplicate بسازد؛ reconciliation باید بر اساس ID canonical انجام شود.
- خطای رسم، status سیگنال یا تحلیل را تغییر نمی‌دهد؛ failure نمایش جداگانه ثبت می‌شود.
- تغییر timeframe/scroll/zoom/selection تابع رفتار و اجازه صریح مشخص‌شده در Specification و CHART-001 است.

## CHART-C05 — منبع داده و زمان
Chart display data با analytical source data یکی فرض نمی‌شود. هر خروجی باید به symbol/timeframe/snapshot/candle source معتبر متصل باشد. تغییر پنجره چارت نباید داده تحلیل را بی‌صدا تغییر دهد. قواعد CHART-002 و DATA-001 تعیین‌کننده‌اند.

## CHART-C06 — امنیت و خطا
- خطای Chart API نباید موجب تغییر یا حذف canonical signal شود.
- خطاها ساخت‌یافته و بدون secret/اطلاعات حساس طبق SEC-001 گزارش شوند.
- Chart Adapter حق ارسال سفارش ندارد؛ فقط نمایش read-only.

## CHART-C07 — شکاف‌ها و آزمون‌ها
- CHART-001: ownership چارت، انتخاب chart، اجازه کنترل view و restore.
- CHART-002: منبع کندل، snapshot، پنجره تحلیل و هماهنگی با API.
- namespace، ID collision، object ownership و reconciliation پس از restart.
- تغییر دستی کاربر حین اجرای برنامه و جلوگیری از overwrite.
- آزمون‌های duplicate draw، chart switch، missing chart، stale signal و object preservation.

**وضعیت:** پیش‌نویس؛ CHART-001/002 و Phase 6 همچنان تابع Register/Roadmap هستند. هیچ Chart API یا اختیار کنترلی جدید Approved نمی‌شود.
