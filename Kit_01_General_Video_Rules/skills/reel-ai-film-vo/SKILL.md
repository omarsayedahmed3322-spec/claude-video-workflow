---
name: reel-ai-film-vo
description: Build and manage AI-generated video + voice-over reels end to end — asset sourcing, AI image/video prompting, Start->End transitions, Magnific/Higgsfield/Google Flow/Firefly/MiniMax/Topaz operational rules, footage & Drive/Dropbox intake, visual logic QA, and credit control. Use when building an AI film / VO reel, generating AI scenes, writing Flow/Kling/Nano Banana prompts, or downloading client footage.
---

# ريل فيلم الـ AI والفويس أوفر (`reel-ai-film-vo`)

> السكيل دي بتجمع خبرة أكتر من 27 ريل فعلي (`01_workflow.md §D` سابقًا) + مبادئ التوليد والترانزيشن في `Creative_Library\Generation\`.
> **فيه مسارين لأفلام الـ AI:** السكيل دي طريقة عمر، ومسار ورشة `Higgsfield` في سكيل `film-director` (و`film-*`). اسأل عمر يختار أنهي واحد قبل البداية (`START-HERE.md` قسم 3 بند 6)، ولو اختار الورشة اقفل السكيل دي وافتح `film-director`.
> **قاعدة التوكنز:** افتح بس ملف المرجع بتاع الأداة اللي شغال عليها في الجلسة دي من الجدول تحت، ما تقراش الأربع ملفات مع بعض!

---

## افتح المرجع اللي محتاجه بس

| لو شغال على إيه | افتح |
|---|---|
| `Magnific` (الموقع، `Unlimited`، طابور الـ `Relax`، الـ `MCP`، `Kling 2.5 / 4.0`) | [references/magnific.md](references/magnific.md) |
| `Higgsfield` (`Kling 2.5 / 3.0 / 4.0`، `Start→End`، رفع الصور، `get_cost`، `multi-shot`) | [references/higgsfield.md](references/higgsfield.md) |
| `Google Flow` (`Omni 1.2 Flash` / `Veo` / `Nano Banana`)، `Firefly`، `MiniMax H3`، `ChatGPT/Codex`، `Topaz Video AI`، وجدول مصادر كل أسيت | [references/flow_and_others.md](references/flow_and_others.md) |
| **أي بي رول AI في ريل متكلم أو فيلم: قاعدة 70/30 الرمزية، التعليمات العشرة، وقالب البرومبت** `[ذوق عمر]` | [references/cinematic_broll.md](references/cinematic_broll.md) |
| تنزيل خامات `Dropbox` و`Google Drive`، فحص الفوتيج (`ffprobe`/`rotation`/`exposure`)، إزالة اللوجو أو الشوائب، استخراج النصوص من `PDF`/`DOCX`/`PPTX` | [references/footage_and_downloads.md](references/footage_and_downloads.md) |
| قواعد البرومبت السينمائي، ترانزيشن `Start→End`، عائلات الترانزيشن الـ 12 خطوة، الأيقونات الجلاس الشفافة، والاستعارة البصرية (`جملة = صورة`) | `Creative_Library\Generation\` (`cinematic-style-block.md` · `start-end-transitions.md` · `transition-families-and-prompt-structure.md` · `icons-and-transparency.md` · `brand-motion-flow.md`) |

---

## القواعد الذهبية الثابتة في أي ريل AI + VO

1. **صورة الأول ← موافقة (أو Styleframe واحد) ← حركة:** متحرّكش صورة قبل ما تتأكد من المنطق البصري فيها (الأيدي، عدد الأصابع، تلامس الأجسام، الجاذبية، النسبة، اللبس الثقافي بدون أخطاء). والموافقة على الصور **كتتابع** مش واحدة واحدة: شيت بكل اللقطات بالترتيب يتفحص للراكور (المكان، الاتجاه، وضع الجسم، التعبير، النور) بين كل لقطتين جنب بعض `[ذوق عمر]` (CLB ديسمبر R1، 8 ديسمبر 2026، وCLA R18).
2. **في كلاس `A` و`A+` وعملاء الرفض العالي (`CLJ` · `CLA` · `CLB`):** اعمل **مشهد نموذج واحد (`Styleframe`)** وخد عليه موافقة قبل توليد كل الكليبات عشان ما تتهدرش كريدتس على اتجاه مرفوض.
3. **حماية الكريدت وحساب كل شركة:**
   - افتراضيًا: `Magnific` أو `Flow` لAG1 بالتبادل حسب الرصيد (`Magnific` لحد ما يخلص، وبعدها `Flow` لما الـ 1000 كريدت الشهرية تتجدد)، فاتأكد من الرصيد أو اسأل عمر أنهي شغال قبل التوليد `[ذوق عمر]` (19 ديسمبر 2026)، `Higgsfield` لـ `AG2`، وحسابات الشركة المالتي ناشيونال في ملف العميل — وعمر هو اللي بيقرر لو هيبدّل بينهم.
   - `credit_guard_hook.py` بيحمي كل أدوات الـ `MCP` (بما فيها أرقام الـ `UUID` في تطبيق الديسكتوب). اعمل `get_cost` أو `simulate_cost` قبل أي توليد مدفوع، واسأل عمر قبل أي خطوة بتصرف كريدت، إلا جوه سقف مفوّض منه (شوف `VIDEO-SESSIONS.md`).
4. **مفيش كليب AI يبدأ من فريم `0` أبدًا:** اعمل شريط 5 فريمات لكل كليب وافحصه من أوله لآخره (النص التاني في كليبات الـ AI كتير بيبوظ أو بيطلع فيه قطع مخفي — شغّل `scene detect` عليه). ولو فيه حركة قفلة حلوة في آخر الكليب (سلام/إشارة)، قص من الأول مش من الآخر. وعلى شريط `5 fps` للخام لازم وضع جسم أو راس البني آدم يتغيّر بوضوح بين كل خانة والتانية؛ حركة الكاميرا لوحدها = «باينة صورة» ومرفوضة `[ذوق عمر]` (CLB ديسمبر R1، 9 ديسمبر 2026).
5. **البرومبتات في الشات ومربوطة ببعضها:** كل مشهد في مكان واحد — برومبت الصورة وتحته على طول برومبت الفيديو وإعداداته ومسار الحفظ، كل واحد في مربع كود منفصل.
6. **اللوجو على أي جسم (عربية، منتج، يافطة):** بيدخل في مرحلة الصورة مش باللصق بعدين (شوف سكيل `logo-on-object`). وتنضيف/رسم اللوجوهات والأوترو شغل `Codex` (`free_llm.py image --ref`) أو أصل فيكتور، مش رسم `Claude` بالكود.
7. **التكرار بالعين مش بالاسم:** كليب AI أول فريم فيه لقطة حقيقية بيعتبر تكرار لو اتحط جنبها.
8. **الصوت والفويس (`ElevenLabs Paid` مرخّص رسميًا):** استخدم الأصوات الاحترافية والسعودية/العربية مباشرة عبر الـ `MCP` (`eleven_v4` فقط)، وقيس الفويس دايمًا (`05_audio_sfx.md` §1) قبل أي قطع.
9. **التسليم والـ QC:** كل رندر عبر `tools\ae_render.ps1 -Type ai-film` (بيشغّل `qc_reel.py` ويخرج بكود `2` لو فيه «سقط»)، وبعدها راجع الصورة والصوت حسب VIDEO-SESSIONS.md.
10. **ريل الـ AI السينمائي يتبني بالاشتقاق مش صورة لكل لقطة لوحدها:** كتاب مكان (المكان فاضي ← زوايا ← ماسترز `9:16`) وماستر شخصية، ومنهم صور اللقطات، وبعدها الفيديو؛ والخطة رود ماب بمراحل وبوابات قبل التنفيذ `[ذوق عمر]` (CLB ديسمبر R1، 9 ديسمبر 2026).
