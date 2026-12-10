# ريل المتكلم من الخام للتسليم (مرجع مكمّل)

- **الاستخدام:** هذا الملف يشاور مباشرة على السكيل الميدانية الكاملة في النظام الموحد: `Kit_01_General_Video_Rules\skills\reel-talking-head\SKILL.md`.
- **المكان:** نصي
- **المتطلبات:** `ffmpeg` و`ffprobe` و`Python 3` و`After Effects` (عبر `Claude Runner`) و`Adobe Podcast`
- **البديل Native:** قص السكوت يدويًا في `Premiere` أو عبر `Polite After Pro`
- **الفهرس:** [INDEX](../INDEX.md)

---

## ليه نروح لسكيل `reel-talking-head`؟
سكيل `Kit_01_General_Video_Rules\skills\reel-talking-head\SKILL.md` فيها المسار التنفيذي المتجرّب بالكامل مع سكريبتاته الجاهزة (`plan_talking.py` و`mix_talking.py` و`build_talking.jsx`)، والربط رايح-جاي مع `Premiere` بـ `edl_to_premiere_xml.py` و`xml_to_edl.py`، وفحص الرندر التلقائي بـ `tools\qc_reel.py --type talking` (بتمريرة `ffmpeg` واحدة + فحص `dual-mono` و`dhash` ومقارنة `EDL`) ومراجعة `tools\review_reel.py`.

## اللي بيكمّله من `Creative_Library`
- لو محتاج اتجاهات وصفات بصرية تقيلة للمتكلم (إيديتوريال بصفحات ورق، ست غامق بـ `UI`، شاشة مقسومة، جلاس فوق المتكلم، تايتل متتبّع على الراس): افتح الوصفة المناسبة من [INDEX](../INDEX.md).
- لقواعد اختيار الـ `Selects` والـ `J-cut` وعرض البي-رول: [cutting-and-selects](cutting-and-selects.md).
- لقواعد الكادرات والترانزيشنز: [framing-and-cut-transitions](../Visual-Direction/framing-and-cut-transitions.md).
