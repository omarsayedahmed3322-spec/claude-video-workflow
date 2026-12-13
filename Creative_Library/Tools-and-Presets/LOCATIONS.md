# أماكن البلاجنز والباكات والأصول على جهاز عمر

- **الاستخدام:** المكان الوحيد لمسارات البلاجنز والباكات الخاصة بـ `Creative_Library`. المسارات العامة للنظام والعملاء والبرامج موجودة في `THIS-PC.md` في روت `<Claude-Workflow>`.
- **المكان:** نصي
- **المتطلبات:** كل البلاجنز والتراخيص المذكورة هنا **مرخّصة ومشترَك فيها رسميًا عبر الشركة** (التفاصيل وخطوات التفعيل في `PLUGINS-AND-LICENSES.md`).
- **البديل Native:** مكتوب لكل بند احتياطيًا لو المشروع اتفتح على جهاز تاني.
- **الفهرس:** [INDEX](../INDEX.md)

---

## الجذور على جهاز عمر
| الجذر | المسار |
|---|---|
| `<REPO>` / `<Claude-Workflow>` | `D:\AI\Omar-Workflow-Unified` (متغير البيئة `CLAUDE_WORKFLOW`) |
| `<ASSETS>` | `D:\AI\Post-Production-Assets` (فولدر الباكات والقوالب والأصول الثقيلة على جهاز عمر) |
| `<DOCS>` | `C:\Users\PC\OneDrive\Documents` |
| `<AE>` | أحدث نسخة `Adobe After Effects` متسطبة (`C:\Program Files\Adobe\Adobe After Effects 2027\Support Files` — يكتشفه `ae_run.ps1` تلقائيًا) |

---

## بلاجنز وإضافات `After Effects` (مرخّصة ومُفعّلة رسميًا)
| الأداة / البلاجن | الدور | المكان الافتراضي | البديل Native |
|---|---|---|---|
| **Deep Glow 2** | الجلو الأساسي (همس `0.05–0.10` · أكسنت `0.10–0.20` · ذروة `0.6`) | `<AE>\Plug-ins` | Glow الأساسي |
| **Shadow Studio 3** | الظلال الفاخرة والعمق الواقعي | `<AE>\Plug-ins` | Drop Shadow / Radial Shadow |
| **Boris FX Suite (`Sapphire` + `Continuum BCC` + `Mocha Pro`)** | ترانزيشنز، Halftone، Prism، S_Glow، S_Shake، S_QuadTone، وتراكينج متقدم | `<AE>\Plug-ins` | CC Halftone / Curves / Native |
| **Foldspace** | طي وأسطح `3D` وورق وبانرات منحنية | `<AE>\Plug-ins` | CC Cylinder / CC Page Turn |
| **LightSweepPro** | لمعة وبيفل احترافي على النصوص والـ `UI` | `<AE>\Plug-ins` | CC Light Sweep + Bevel Alpha |
| **Animation Composer 4 Pro** | ترانزيشنز وبريستات حركة جاهزة | `<AE>\Scripts\ScriptUI Panels` | كيفريمز يدوي |
| **BOUNCr + Motion Tools Pro** | باونس فيزيائي سريع وأدوات أنيميشن | `<AE>\Scripts\ScriptUI Panels` | إكسبريشن السبرينج (`100/10` و`136/14`) |
| **Highlighter 2.0** | بوكس تحديد وكيرسر وموجرتات تظليل | `<AE>\Scripts\ScriptUI Panels` | Shape `sourceRectAtTime()` + Trim Paths |
| **Overlord 2** | نقل مباشر بين `Figma` / `Illustrator` و`After Effects` | `<AE>\Scripts\ScriptUI Panels` | AEUX / Copy as PNG |
| **ProximityPro / Morph Studio / Num** | تفاعل بالقرب، مورفينج، عدادات أرقام متقدمة | `<AE>\Plug-ins` و`ScriptUI Panels` | Shape Path + Slider + `Math.round()` |
| **Polite After Pro (+ مكتبة `Wife`)** | أدوات مونتاج وجلاس وأصول جاهزة (`213` `.aep` + `160` أيقونة) | مفهرس وموجود في `LOCAL-ASSETS-INDEX.md` (`THIS-PC.md` §3) | Whisper + Native Glass |
| **Captioneer** | كابشن `MOGRT` في `Premiere` من `SRT` | `<ASSETS>\Captioneer` | HyperFrames / Remotion / Premiere Captions |
| **Un-PreCompose / Presetify / `Morpho.jsx`** | فك بري-كومب، Text Animator سريع، تجميع عناصر | `<AE>\Plug-ins` و`Creative_Library\Tools-and-Presets\scripts\Morpho.jsx` | يدوي |

---

## باكات الأصول وتنظيم المشاريع والكود
| المرجع | المكان المقترح على جهاز عمر | البديل |
|---|---|---|
| نظام ترتيب المشاريع `boim studio` (مرخّص) | `<ASSETS>\Templates\boim-studio` | فولدرات `Kit_04_Clients` |
| مكتبات `SaveObjects` (`Motions Essences` + `Wife` + `Text Presets` + `Transition_fit` + `Color & Skin` + `Shake` + `Music`) و`AE-Mogrts` (`114` موجرت) | مفهرس كامل في `LOCAL-ASSETS-INDEX.md` والمسارات الفعلية في `THIS-PC.md` §3 (باقي الباكات مثل `vahid_graph` و`Apple PF` في `<ASSETS>\Packs\`) | القيم المكتوبة في ملفات `Tools-and-Presets/` |
| ستارتر `Remotion` بالعربي | `<Claude-Workflow>\Creative_Library\Code-Built-Motion\remotion-starter` | `HyperFrames` |
| فولدر مشاريع `Remotion` | `D:\AI\remotion-projects` | — |
| موجرتات بريمير المتسطبة | `%AppData%\Adobe\Common\Motion Graphics Templates` | — |
| مكتبة الصوت الأساسية (339 ملف) | `<Claude-Workflow>\SFX_Library` (مربوط بـ `Junction`) + اشتراك `Epidemic Sound` / `Artlist` | — |
