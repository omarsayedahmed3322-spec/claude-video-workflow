---
name: mogrt-builder
description: Convert an After Effects comp or template into a clean, Premiere-editable Motion Graphics Template (.mogrt) with Essential Graphics groups, flexible Arabic/English auto-sizing boxes via sourceRectAtTime, gradient-safe color controls, responsive duration, and automated definition.json verification. Use when asked to build or fix a MOGRT for Premiere Pro.
---

# بناء موجرت للبريمير (`mogrt-builder`)

> الهدف: المونتير يفتح الموجرت في `Premiere Pro` يلاقي كنترولز قليلة ومفهومة بتشتغل، والشكل بيتمدد لوحده مع العربي الطويل والقصير، والحركة ما بتتكسرش لما المدة تتغير.
> المراجع الكاملة: `Creative_Library\MOGRT\` (`rules-identity-controls.md` · `build-methods.md` · `recipes-issues-smart-rules.md` · `locations-and-log.md`).

---

## 0. قبل أي بناء (إلزامي)
اقرا `Creative_Library\MOGRT\rules-identity-controls.md` و`Creative_Library\MOGRT\build-methods.md` (ومعاهم `Creative_Library\Tools-and-Presets\highlighter.md` لو الشغل `Highlighter 2.0`) **قبل أول سطر كود**، وجهّز لستة فحص `definition.json` من الأول.

## 1. اختار الطريق
- **البناء بالسكربت عبر `Claude Runner` (`tools\ae_run.ps1`):** الأسرع والأدق لبناء الكنترولز والـ `Essential Graphics` والتصدير بدون `alert()`.
- **بوكس تحديد وكيرسر بـ `Highlighter 2.0` (مرخّص رسميًا):** `Shift + Control` من البانل بيحط الكنترولز ولاير النص في `Essential Graphics`، وبعدها نضّف ورتّب بالقواعد تحت (`highlighter.md` §7).
- **تعديل بسيط أو يدوي بالـ `UI`:** اتبع الوصفة اليدوية (~15 دقيقة) في `MOGRT\build-methods.md`.
- **موجرت طرف تالت متشفّر:** استخدمه زي ما هو وماتكسرش حمايته (`MOGRT\encrypted-third-party-mogrts.md`).

## 2. الـ 14 قاعدة الذهبية (مرتّبة ونضيفة)
1. **متصدّرش غير لما المستخدم يطلب:** احفظ الكومب الأول، والتصدير (`exportAsMotionGraphicsTemplate`) عند الطلب أو التأكيد.
2. **متلمسش الكومب الأصلي:** اعمل `Duplicate` دايمًا (و`Claude Runner` بيحفظ نسخة `_versions\` تلقائيًا).
3. **الشكل يتمدد مع طول النص:** استخدم `sourceRectAtTime()` + سلايدرز padding، مش مقاس ثابت. لو خط، عرضه وسُمكه كنترولين منفصلين.
4. **حماية النص الطويل (`Max Width`):** حط كنترول أقصى عرض — لو النص عدّاه: يا `Paragraph Text` يلف سطرين والكارت يطول، يا `Scale` بإكسبريشن (`Math.min(100, maxW/width*100)`) بحد أدنى مقروء.
5. **تغيير اللون يحافظ على التدرج والستروك:** استخدم `Hue/Saturation → Colorize` أو `Color Control` مربوط، مش `Fill` سوليد يبوّظ الجريدينت.
6. **المدة المتغيرة بدون تكسير الحركة:** متستخدمش `Time Remap` لتجميد الهولد (بيوقف الحركة) — استخدم `Responsive Design - Time` (`Protected Regions`) تحمي الدخول والخروج وتمد الهولد، والخروج معكوس من الدخول.
7. **الجروبات تتعمل من بانل `Essential Graphics` في `AE`:** الجروب اللي يتعمل في `definition.json` بس بيضيع مع أي تصدير جديد. ترتيب البانل: الميديا ← النصوص ← إظهار وإخفاء ← البوكس/الشكل ← الألوان ← الحركة والإفكتات ← الكومنت.
8. **العربي والـ `Ligatures`:** خط هوية العميل (أو `Thmanyah Sans` / `Cairo` للأساسي و`Amira Typo` للكلمة الخاصة)، `UNIVERSAL_TYPE_ENGINE` + `DIRECTION_RIGHT_TO_LEFT` + `Ligatures` شغالة (عشان الكشيدة) + بدون `Stroke` على العربي.
9. **`Source Text > Edit Properties` مفعّلة بالكامل:** `Custom Font Selection` و`Font Size Adjustment` و`Faux Styles` (`capPropFontEdit / FontSizeEdit / FauxStyleEdit = true`).
10. **الإفكتات جوه الموجرت `Native` فقط (للموجرتات اللي هتتوزّع لعملاء/مونتيرين):** أي بلاجن طرف تالت (`Deep Glow 2` / `Sapphire`) بيخلّي الموجرت محتاج `AE` والبلاجن على جهاز المونتير؛ لو الموجرت هيتوزّع على فريق من غير البلاجنز، استخدم `Glow` الأساسي و`CC Light Sweep` المدمج (إلا لو الفريق كله عنده نفس البلاجنز المرخّصة).
11. **مدى السلايدرز (`Edit Range`):** بانل `EG` بيصدّر السلايدر بمدى `0–100` افتراضيًا؛ عدّل الـ `min/max` في `Edit Range` أو `definition.json` لو القيمة أكبر.
12. **`capsuleID` جديد في كل تسليم:** وإلا `Premiere` هيعرض النسخة القديمة من الكاش.
13. **كنترولز ذكية افتراضيًا:** Checkbox إظهار/إخفاء لكل جزء اختياري، أقصى عرض، وقوة الباونس (`قوي / ناعم / بدون`) والجلو واللمعة.
14. **هوية القالب القابلة للتخصيص:** اسم القالب `<Brand/Client> Mogrts - <English Name>` (افتراضيًا اسم العميل أو براند عمر حسب المشروع)، وآخر كنترول كومنت اختياري باسم العميل أو المشروع. (في `UI` افتر: اتأكد الفوكس في خانة الكتابة قبل الكتابة عشان الحروف ما تشغّلش شورتكتات).

## 3. الاختبار الإلزامي قبل التسليم
- **افحص `definition.json` بسكربت قبل التسليم:** الاسم، الفونتات، `Ligatures`، خصائص تعديل الفونت، الجروبات، مدى السلايدرز، `usedEffects` (`Native` عند التوزيع الخارجي)، و`capsuleID` جديد.
- اختبر في `AE`: كلمة عربي قصيرة + سطر طويل (الشكل اتمدد، العربي متصل، مفيش قص)، وتغيير المدة أقصر وأطول، وتغيير اللون (التدرج محفوظ).
- اختبر في `Premiere` (لو اتصدّر) وسجّل القالب في `Creative_Library\MOGRT\locations-and-log.md`.
