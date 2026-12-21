---
name: reel-motion-remotion
description: Build code-driven motion graphics, transparent ProRes 4444 overlays, Arabic letter-by-letter kinetic typography (ZWJ-safe), data counters, UI demos, and multi-variant campaign templates in Remotion using the unified Arabic starter. Use when Omar asks for Remotion, code-built motion, Arabic letter-by-letter animation, reusable multi-branch templates, or a stable alternative to HyperFrames.
---

# الموشن بالكود عبر `Remotion` بالعربي (`reel-motion-remotion`)

> السكيل دي بتربط محرك **`Remotion`** (مرخّص رسميًا للشركة بـ `Remotion Company License`) وستارتر العربي المتجرّب في `Creative_Library\Code-Built-Motion\remotion-starter\` بنظام الفحص والمراجعة بتاع عمر (`qc_reel.py` + `VIDEO-SESSIONS.md`).

---

## 1. إمتى نختار `Remotion` مقابل `HyperFrames` مقابل `After Effects`؟
- **`Remotion` يكسب في:**
  - قوالب حملات متعددة الفروع أو الألوان (نفس الهيكل بـ `props` مختلفة لـ 5 فروع في دقائق!).
  - **تحريك العربي حرف بحرف بدون ما الحروف تتفكك** (كود `splitJoinedLetters` بالـ `Zero Width Joiner` في `src/house/arabic.ts`!).
  - أوفرلاي كابشن أو عدادات أو شاشات `UI` أو خرايط (`MapLibre`/`Mapbox`) أو بوست `Before/After` بـ `ProRes 4444` شفاف فوق الفوتدج في `AE`/`Premiere`.
  - موشن جرافيك طويل ومعقّد محتاج بريفيو حي (`Remotion Studio`) وثبات أعلى من `HyperFrames 0.9.x`.
- **`HyperFrames` يكسب في:** ريلز الموشن الفلات السريعة اللي عندك قوالبها الجاهزة في `reel-motion-graphics-hf`.
- **`After Effects` يكسب في:** التراكينج على الفوتدج، بلاجنز الـ `VFX` المرخّصة (`Deep Glow 2`، `Foldspace`، `Boris FX Suite`، `Shadow Studio 3`)، أو أي مشروع عمر هيعدّله بإيده في `AE`.

---

## 2. المراجع والستارتر الجاهز (اتجرّب على `Remotion 4.0.547`)
- **الدليل الكامل (الـ 18 أساس والتحديثات والتسليم):** `Creative_Library\Code-Built-Motion\remotion-engine.md`
- **مبادئ وقوالب الموشن بالكود (الخطة بالكلمة، الشاشة في أوضة، نسخ 1:1):** `Creative_Library\Code-Built-Motion\code-built-motion-edits.md` · `code-built-motion-prompts.md`
- **الستارتر الجاهز:** `Creative_Library\Code-Built-Motion\remotion-starter\`
  - انسخه لفولدر مشروع جديد في `D:\AI\remotion-projects\<CODE>_R<N>\` (أبدًا ما تشتغلش جوه `<Claude-Workflow>`).
  - جواه جاهز:
    - `src/house/arabic.ts`: اتجاه `RTL` بأغلبية الكلمات + `splitJoinedLetters()` بالـ `ZWJ` للحفاظ على الوصل و«لا» والتشكيل والأرقام اللاتينية.
    - `src/house/bounce.ts` و`src/house/config.ts`: سبرينج فيزيائي مطابق لإكسبريشن `AE` فريم بفريم (`small: 100/10`، `card: 136/14`، **`none: 100/20`** للشغل المالتي ناشيونال/الفاخر/الطبي).
    - `src/house/CaptionLine.tsx` · `LetterReveal.tsx` · `Card.tsx` · `fonts.ts`.

---

## 3. خطوات البناء والتسليم في نظام عمر

- لو الحركة معتمدة وحاسسها تقيلة، خفّف البلور المتراكم بين الكاميرا والعناصر وخليه يختفي بدري، مع تثبيت الكيرف وتوقيت التسارع والتباطؤ. في الستوب موشن نعّم الكاميرا بس وسيب العناصر على فريمين [ذوق عمر، AG1 ريل ٨، 19 ديسمبر 2026]. والبلور نفسه بيتحسب من سرعة العنصر الفعلية بين الفريمات (الإزاحة والمقاس والدوران)، صفر والعنصر ثابت، ومفيش قيمة بالإيد (`poseBlur` و`Mover` في `ريل 8\motion\src\lib.tsx`) [ذوق عمر، AG1 R8، 19 ديسمبر 2026: «يظهر وقت الحركه بس وتزيد حدته مع زياده قوة الحركه»].
1. **الخطة والفويس المقاس الأول:** فرّغ الكلام حسب VIDEO-SESSIONS.md والتوقيت بـ `tools\hf_captions\whisper_gpu.py` (أو `stable-ts --align` مع سكريبت معتمد).
2. **ضبط `src/house/config.ts`:** ألوان البراند، الخطوط، منطقة الأمان (`Kit_01\02_motion_laws.md` §6: `y 250–1420`, `x 60–950`)، ومفتاح الباونس المختار في الخطة (`small` / `card` / `none`).
3. **مشهد نموذج واحد (`Styleframe`) وبريفيو Studio:** افتح `npm run dev` وطلّع ستيلز عند الهوك وأول بيت للموافقة قبل بناء كامل الريل. ريل عرض موقع: متسجّلش شاشة؛ `Playwright` + `page.clock` مزيّفة، وإيقاف `document.getAnimations()` وضبط `currentTime` على وقت كل فريم، والضغطات بالماوس الحقيقي على دقات `timing.json`، ومسار الماوس يتسجّل في `meta.json` ويترسم في الكومب `[تقني]` (AG1 R10، 21 ديسمبر 2026؛ النموذج `ريل 10\motion\record_site.cjs`).
4. **تجنّب الفخاخ الـ 4 في الرندر (`remotion-engine.md` §3):**
   - كل حركة دالة في `useCurrentFrame()`، وممنوع `CSS transition/animation`.
   - كل `interpolate` بـ `extrapolateLeft/Right: 'clamp'`. ولو مدى الدخل صفر الطول (قطع صريح من غير ديزولف) الـ `interpolate` بيرمي Error ← ضبّط القيمة مباشرة (`opacity = 1`) `[تقني]` (AG1 R9، 20 ديسمبر 2026).
   - الصور والماسكات بتدخل بـ `<Img>` مش `CSS mask-image url()`، والأرقام داخل العربي بـ `direction:ltr; unicode-bidi:isolate`.
   - `<HtmlInCanvasMotionBlur>` بدل `<CameraMotionBlur>` على الأوفرلاي الشفاف، وأزل `setProResProfile` لو الكومب بيترندر `h264 MP4`.
5. **التسليم والفحص الإلزامي:**
   - كأوفرلاي فوق الفوتدج: رندر `ProRes 4444` شفاف (`yuva444p12le`) واركبه في `AE`/`Premiere` (أو استيراد `OTIO` عند الحاجة).
   - كفيديو كامل: رندر `MP4` ← شغّل **`tools\qc_reel.py <mp4> --type mg`** (ممنوع التسليم مع «سقط») ← ثم مراجعة الصورة والصوت حسب VIDEO-SESSIONS.md.
