# إيه اللي اتغير في الورك فلو الموحد (`WHAT-CHANGED.md`)

> الفولدر ده (`D:\AI\Omar-Workflow-Unified`) نسخة مستقلة وكاملة وموحدة جمعت فيها **100% من مصنع التنفيذ بتاعك** (بعد آخر تعديلات `Claude` في `a7edf93` و`17b4962`) + **100% من مكتبة الإخراج والوصفات والبلاجنز بتاعة عبد الله** (بعد تنقيتها من العيوب الحقيقية بس).
> **الأمان:** لا `D:\AI\Claude-Workflow` ولا `D:\AI\abdullah-workflow` ولا إعدادات `~\.claude\` اتلمسوا نهائي.

---

## ملخص المكاسب بالأرقام
- **حجم `01_workflow.md`:** نزل من `52.2 KB` لأقل من `13 KB` (توفير ~75% في كل جلسة!) بنقل قسم التوليد (`§D`) لسكيل `reel-ai-film-vo` مقسّمة ملف لكل أداة.
- **حجم `TALK-TO-ME.md` (بيتحمّل في كل شات):** نزل من `15.7 KB` لحوالي `4.5 KB` (توفير ~70% في كل محادثة عادية) بنقل قواعد جلسات الفيديو والمنتور لـ `VIDEO-SESSIONS.md`.
- **ملف CLA (`Kit_04_Clients\CLA - CLA.md`):** نزل من `38 KB` لخريطة صغيرة + 4 ملفات منفصلة في `Kit_04_Clients\CLA\` (فيديو، أكاديمية، عيادة، كاروسيلات).
- **المكتبة الإبداعية (`Creative_Library\`):** كل الـ `362` ملف/عنصر من عبد الله موجودين 100% (36 ستايل، 20+ وصفة `AE` عميقة، كل مراجع البلاجنز المرخّصة، `Remotion` بالعربي، `MOGRT`، الطبي، ساوند `s12.md`) لكن بقت **كسولة (`lazy`) بصفر توكنز في البداية**.
- **السكيلات النشطة (15 سكيل نضيفة):** 10 من عندك (شاملة `reel-ai-film-vo` الجديدة) + 5 سكيلات موحدة من عبد الله (`creative-direction`، `after-effects-recipes`، `mogrt-builder`، `social-captions-ar`، `reel-motion-remotion`)، ونقلنا الـ 5 سكيلات الثقيلة بتاعة `*-delegate` (`250+ KB`) لـ `Kit_01_General_Video_Rules\_optional_skills\` احتياطيًا.
- **مكتبة الأصوات (`SFX_Library\`):** مربوطة بـ `Junction` لنفس فولدر `D:\AI\Claude-Workflow\SFX_Library` (339 ملف بصفر مساحة مكررة).

---

## العيوب الحقيقية اللي اتصلّحت في النسخة الموحدة
1. **الباونس بقى مفتاح تحكم (`قوي سبرينج 100/10` · `ناعم 85/15` · `بدون`):** احتفظنا بكل رياضيات السبرينج و`BOUNCr` بتاعة عبد الله، وشيلنا الإجبار الأعمى على الفاخر والطبي والمالتي ناشيونال.
2. **إلغاء `alert()` و`AfterFX.exe -r` من وصفات عبد الله:** كل وصفات الـ `JSX` بقت بتشتغل عبر `Claude Runner` (`ae_run.ps1` + `ctrl_rig.jsx` + `_versions\`) وترندر عبر `ae_render.ps1` (`qc_reel.py` + `exit 2`).
3. **اكتشاف تلقائي لمسار `After Effects`:** في `ae_run.ps1` و`ae_render.ps1` بدل مسار `2027` الثابت.
4. **تنقية المسارات والبراند والتراخيص:** شيلنا مسارات جهاز عبد الله (`Gimco Media 3` / `Cluade` / `H:\`) وبراند `Abdallah Mogrts` وجمل «غير مرخص»، واعتمدنا كل البلاجنز والـ `APIs` الرسمية اللي الشركة اشتركت فيها (`PLUGINS-AND-LICENSES.md`)، وفعّلنا `Gemini Paid API` كافتراضي لمراجعة الفيديو بـ `10 fps` وخصوصية تجارية.
5. **فحص آلي موحد (`tools\check_kit.py` + `pre-commit`):** بيجمع فحوصات عبد الله الـ 13 (روابط، فهارس، أحجام، frontmatter، تسريب مسارات) مع فحص الحروف المخفية والـ `TAB` وفحص البنود الجديدة في `git diff --cached` بترميز `UTF-8` سليم على ويندوز.
6. **أداة `tools\update_metrics.py` + تحديث `kit_review_hook.py`:** لمتابعة وتعبئة أرقام النسخ في `METRICS.csv` وتقليل الخانات الفاضية.
7. **بوابة `Styleframe` / صفحة الاتجاه:** مدمجة في `01_workflow.md` و`creative-direction` لكلاس `A`/`A+` وعملاء الرفض العالي (`CLJ` / `CLA` / `CLB`).
8. **تصليح أخطاء صغيرة:** حرف الـ `TAB` البايظ في `free-llm-delegate/SKILL.md:44`، وترقيم `mogrt-builder`، ومسارات `THIS-PC.md` الميتة، و`-I -X utf8` لهوك `Stop` في `install.py`.

---

## إزاي تجرّب أو تفعّل الفولدر الموحد وقت ما تقرر؟
1. **التجربة من غير ما تلمس إعداداتك الحالية:** افتح سيشن `Claude Code` جوه `D:\AI\Omar-Workflow-Unified` وقوله يقرا `START-HERE.md` وجرّب عليه ريل واحد.
2. **التفعيل الكامل على الجهاز (لما تعتمده رسميًا):**
   - اختبر الأول بـ dry-run: `python -I -X utf8 D:\AI\Omar-Workflow-Unified\install.py --dry-run`
   - لو الناتج عجبك شغّل: `python -I -X utf8 D:\AI\Omar-Workflow-Unified\install.py` (بياخد باك أب تلقائي من `settings.json` و`CLAUDE.md` قبل أي تعديل، وينسخ الـ 15 سكيل، ويربط `CLAUDE_WORKFLOW` والهوكس بـ `D:\AI\Omar-Workflow-Unified`).
   - حدّث `GEMINI_PAID_API_KEY` في `D:\AI\keys\free-llm.env` وفعّل التراخيص من `PLUGINS-AND-LICENSES.md`.
