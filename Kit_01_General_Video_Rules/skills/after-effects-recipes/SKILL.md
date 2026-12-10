---
name: after-effects-recipes
description: Execute advanced After Effects motion graphics recipes and licensed pro plugins (Deep Glow 2, Shadow Studio 3, Boris FX Sapphire/BCC/Mocha, Foldspace, LightSweepPro, Animation Composer 4, BOUNCr, Motion Tools Pro, Highlighter 2.0, Overlord 2, Polite After Pro, SaveObjects, vahid_graph, Morpho.jsx) using Omar's automated Claude Runner, ctrl_rig, and ae_render pipeline. Use when building complex AE scenes, 3D UI, glass UI, paper reels, morphs, Apple-style motion, logo motion, or using pro AE plugins.
---

# وصفات `After Effects` والبلاجنز الاحترافية (`after-effects-recipes`)

> السكيل دي بتربط **موسوعة وصفات `After Effects` الـ 20+ والبلاجنز المدفوعة المرخّصة رسميًا** في `Creative_Library\After-Effects\` و`Creative_Library\Tools-and-Presets\` بمصنع التنفيذ الآلي بتاع عمر (`Claude Runner` + `ctrl_rig.jsx` + `ae_render.ps1` + `qc_reel.py`).

---

## 1. افتح الوصفة المطلوبة بس (من غير ما تقرا المكتبة كلها)
- ابحث بـ `Grep` بالاحتياج في `Creative_Library\NEEDS.md` أو افتح جدول «ابدأ هنا» في `Creative_Library\INDEX.md`.
- الوصفات الكبيرة متقسمة لأجزاء (ملف الوصفة = خريطة أقسام + فولدر بنفس الاسم فيه ملف لكل قسم): **افتح القسم اللي محتاجه بس**.
- **أبرز الوصفات المتاحة جاهزة بالقيم:**
  - متكلم إيديتوريال بصفحات وبوستر: `Creative_Library\After-Effects\recipe-editorial-talking-head.md`
  - متكلم على ست غامق + `UI` وكروت جلاس: `Creative_Library\After-Effects\recipe-dark-ui-talking-head.md`
  - جلاس فوق متكلم / كروما وعوالم متبدلة: `Creative_Library\After-Effects\recipe-glass-ui-over-speaker.md` · `glass-caption-text-behind.md`
  - مشهد واجهة تطبيق على كانفاس `3D` وكيرسر: `Creative_Library\After-Effects\recipe-app-ui-scene-3d-canvas.md`
  - مشهد `3D` ديناميك (مكتب/غرفة/كروت/مورف): `Creative_Library\After-Effects\recipe-dynamic-3d-ui-scene.md`
  - قطعة موشن لمنتج برمجي (`SaaS`) بدون متكلم: `Creative_Library\After-Effects\recipe-product-ui-motion-piece.md`
  - ستايل `Apple` النضيف: `Creative_Library\After-Effects\recipe-clean-apple-style.md`
  - ريل نص `3D` بكاميرا وعمق مجال وورق (`Foldspace` / `CC Cylinder`): `Creative_Library\After-Effects\recipe-3d-text-camera-paper-reel.md`
  - عجلة اختيار وموبايل `3D` بكروت مرقمة: `Creative_Library\After-Effects\recipe-selector-wheel-phone-cards.md`
  - شاشة مقسومة بفاصل زجزاج وكت-أوت ورا المتكلم: `Creative_Library\After-Effects\recipe-split-screen-cutouts-behind-speaker.md`
  - هوك متتبع على راس المتكلم + شيب بار: `Creative_Library\After-Effects\recipe-tracked-hook-title-and-chip.md`
  - ريل براند بكادرات وأرقام وعدّاد: `Creative_Library\After-Effects\recipe-brand-palette-frames-reel.md`
  - عرض بعالمين / كروت مربوطة بالمنتج / عالم شيبات وهولوجرام / لوجو موشن `Native`: `recipe-offer-two-worlds.md` · `recipe-product-linked-cards.md` · `recipe-shape-world-hologram.md` · `logo-animation-native.md`
  - مورفينج + كاميرا `3D` + فيجما لافتر + إكسبريشنز السبرينج: `morphing.md` · `camera-3d.md` · `figma-to-ae.md` · `rhythm-easing-expressions.md`

---

## 2. البلاجنز المرخّصة رسميًا (استخدمها فورًا حسب الحاجة!)
كل البلاجنز التالية مرخّصة تجاريًا للشغل عبر الشركة (المسارات في `Creative_Library\Tools-and-Presets\LOCATIONS.md` والتفاصيل في `PLUGINS-AND-LICENSES.md` و`plugins-by-need.md`):
- **إضاءة وظل ولمعة:** `Deep Glow 2` (همس `0.05–0.10` · أكسنت `0.10–0.20` · ذروة `0.6` · و`Radius ≈ 140` + إكسبريشن إطفاء عند `Exposure 0` في `Dynamic Link`) · `Shadow Studio 3` · `LightSweepPro`.
- **إفكتات وتراكينج وترانزيشنز:** `Boris FX Suite` (`Sapphire` + `Continuum BCC` + `Mocha Pro`) · `Animation Composer 4 Pro`.
- **طي وأسطح `3D` وتظليل ومورف:** `Foldspace` (`Creative_Library\Tools-and-Presets\foldspace.md`) · `Highlighter 2.0` (`highlighter.md`) · `ProximityPro` · `Morph Studio` · `Morpho.jsx` · `Num`.
- **حركة وتصميم `UI`:** `BOUNCr` + `Motion Tools Pro` + `Overlord 2` (من `Figma`/`Illustrator` لـ `AE` مباشرة) + `Un-PreCompose` + `Presetify` + `Polite After Pro` + مكتبات `SaveObjects` و`vahid_graph`.
- **ترتيب التفضيل:** أصل/عنصر جاهز من الباكات ← بريست/بلاجن مرخّص ← بناء `Native` قابل للتعديل (دايمًا حافظ على البديل `Native` لو مشروع هيخرج برا الجهاز).

---

## 3. قواعد التنفيذ الإلزامية في نظام عمر (مهم جدًا!)
- **التشغيل عبر `Claude Runner` بس:** نفّذ كل سكربت `JSX` بـ `tools\ae_run.ps1 -Jsx "<reel>\scripts\<file>.jsx"` (بيحفظ نسخة `_versions\` تلقائيًا، وبيدعم العربي مباشر `UTF-8 BOM`). **ممنوع `alert()` نهائيًا** — سجّل النتيجة بـ `clog()` وملف `_result.txt`.
- **طبقة التحكم `CTRL`:** ضمّن `// claude-include: <Claude-Workflow>\Kit_01_General_Video_Rules\tools\ctrl_rig.jsx` و`ae_helpers.jsx` عشان تعديلات عمر اليدوية ما تضيعش عند إعادة البناء.
- **قواعد السكربت والـ `JSX`:** `ES3` (`var` بس)، `beginUndoGroup`/`endUndoGroup`، `dimensionsSeparated = true` للـ Position، `applySmoothEase` (ممنوع `LINEAR`)، وكل القيم القابلة للتعديل في `CONFIG` أو `CTRL`. اقرأ فخاخ `AE 2027` في `Kit_01\04_ae_mcp_playbook.md` §7 و`Creative_Library\After-Effects\jsx-editable-builds.md`.
- **مفتاح «الباونس» حسب الخطة (مش إجباري أعمى):**
  - باونس قوي: `BOUNCr` أو سبرينج فيزيائي `100/10` للصغير و`136/14` للكروت مع فرق 3–4 فريم بين المحورين (`rhythm-easing-expressions.md`).
  - باونس ناعم: `85/15` (`02_motion_laws.md`).
  - بدون باونس: للشركات المالتي ناشيونال الهادية والطبي والوثائقي والكاميرا والزوم.
- **العربي في `AE`:** `UNIVERSAL_TYPE_ENGINE` + `DIRECTION_RIGHT_TO_LEFT` + اسم الخط الـ `PostScript` + بدون `Stroke` + بدون `RLM` + كلمة كلمة (`Kit_01\03_arabic_typography.md`).
- **الرندر والفحص:** رندر عبر `tools\ae_render.ps1 -Type <type>` (بيشغّل `qc_reel.py` ويخرج بكود `2` عند «سقط»)، وبعدها `tools\review_reel.py` (`Gemini Paid API` بـ `10 fps`) + فحص شيت الموبايل بنص الحجم.
