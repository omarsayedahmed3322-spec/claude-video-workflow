---
name: film-director
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Runs the full build of one short AI film in fixed order — film-plan, film-assets, film-previz (optional), film-shot-prompt, film-take-check, film-edit. Use when the user brings a one-line idea, or a half-finished project folder, and wants a supervised build that stops for an explicit yes after every stage. Keeps one folder per film, resumes from the files that already exist, and never triggers a paid generation without asking first.
---

# film-director

## تشغيل المسار ده جوه ورك فلو عمر (اقراه الأول)
- ده «المسار التاني» لأفلام الـ AI: طريقة ورشة `Higgsfield` كاملة زي ما هي (7 سكيلز `film-*` + `edit.py`). المسار الأول طريقة عمر في `reel-ai-film-vo`. السؤال بينهم في `START-HERE.md` قسم 3، ومحدش يختار بداله.
- المصدر: ريبو `aelgazar1998-byte/ai-film-skills` (اتضاف 19 ديسمبر 2026). الـ README الأصلي وسكريبت التسطيب في `references/`، والكلام جوه السكيلز ما اتغيّرش غير سطر البوابة في الوصف والقسم ده.
- لو فيه تعارض، `START-HERE.md` و`VIDEO-SESSIONS.md` وملف العميل فوق السكيلز دي (قسم 5).
- فولدر الفيلم: الملفات من `01-plan.md` لـ `06-edit.json` تتحط في `film\` جوه فولدر الريل نفسه، مش `film/<project>/` في مكان تاني. و`PROJECT_STATE.md` يتحدّث بعد كل مرحلة عشان أي أداة تكمّل.
- الأكونت حسب ملف العميل وقاعدة 3 في `reel-ai-film-vo` (`Magnific` أو `Flow` لAG1 بالتبادل حسب الرصيد، و`Higgsfield` لـ `AG2` بس). أسامي الموديلات في الورشة (`Soul Cinema`، `Seedream`، `Seed Audio`، `Arena`) من منصة `Higgsfield`: في أكونت تاني اسأل عمر عن المقابل.
- قاعدة «المستخدم هو اللي بيلزق البرومبت» تفضل الأصل. لو عمر طلب التوليد بالـ `MCP` يبقى مسموح بقاعدة الكريدت (`get_cost` / `simulate_cost` وموافقته).
- المقاس والـ fps بيتسألوا (ريلز عمر غالبًا `9:16`)، و`edit.py` بياخدهم من `size` و`fps` في الـ JSON.
- على الويندوز الأمر `python` مش `python3`. والسكريبت في `<Claude-Workflow>\Kit_01_General_Video_Rules\skills\film-edit\scripts\edit.py` لأي أداة، أو نسخته المتزامنة في فولدر سكيلز الأداة. اختباره `test_edit.py` كله نجح على الجهاز ده (19 ديسمبر 2026) ما عدا رقم 7، ودي حدود ويندوز مش عيب في السكريبت: بيعمل فولدر اسمه فيه `:`، ولما اتشالت النقطتين نجح.
- قبل ما تقول «خلص»: مراجعة الميديا في `VIDEO-SESSIONS.md`، وأسامي التسليم والتنضيف حسب `01_workflow.md` قسم E.

## What this does
Directs one short AI film from a one-line idea to a finished edit by running six stages
in order. Each stage is handled by its own skill, and each stage ends in a hard stop for
the user's approval. This skill is the conductor: it keeps the folder tidy, keeps the
order, and keeps the credits under control.

## Input
- A one-line idea from the user (a longer brief is welcome), or
- an existing `film/<project>/` folder to resume.
- Everything the user has already decided along the way is fixed and never re-litigated.

## Hard rules
- Order is fixed: plan → assets → previz → shot prompts → take check → edit.
  Previz is the only optional stage; the other five always run.
- After each stage: give a short summary of what was decided, then ask for a yes.
  No yes, no next stage.
- Credits: image and video generation spend the user's real credits on their platform
  (e.g. on Higgsfield, from the site or through its MCP connector). Before any
  generating step, state what will be generated, how many, on which model — and wait.
- The user pastes the prompts into their tool. Never say or imply that you generated
  an image or clip yourself.
- Never invent a setting the user has not chosen: aspect ratio, resolution, seeds,
  variant counts, model version. If it was not said, ask.
- One project = one folder and one long-lived chat, so context carries the specs.

## Project folder
Created on first run under `film/<project>/`:

| File | Stage | Skill |
|---|---|---|
| `01-plan.md` | scene plan | film-plan |
| `02-assets.md` | locked assets | film-assets |
| `03-previz.md` | camera map / previz decision | film-previz (optional) |
| `04-prompts.md` | video prompts | film-shot-prompt |
| `05-takes.md` | take verdicts | film-take-check |
| `06-edit.json` | edit decisions | film-edit |

## Starting or resuming
1. Ask the project name if not given; the folder is `film/<project>/`.
2. List which of the six files exist.
3. Resume from the first missing stage. A file that exists and that the user still
   stands behind counts as done — do not redo it.
4. If a file exists but the user wants changes, reopen that stage, edit its file,
   and re-approve before moving on.

## Stage 1 — film-plan → `01-plan.md`
Input: the user's idea; defaults 30 seconds / 3 shots / 1 character / 1 location.
Output: log line, beats, screenplay-format script, floor plan, shot list with seconds.
Check: every shot field filled; total seconds fit the video model's clip limit;
the user said yes.

## Stage 2 — film-assets → `02-assets.md`
Input: approved plan.
Output: face cast, character sheets (one per state), voice, locations, texture
swatches, props, named elements — gated by an 8-second test clip.
Check: the test clip shows no morphing and correct textures; every recurring element
saved under a name.

## Stage 3 — film-previz → `03-previz.md` (optional)
Run only when a shot needs a camera move prompts keep missing (orbits, continuous
sweeps) or blocking keeps failing.
Output: top-down map with a clock-position camera path and/or a grey-block previz —
or a written decision that previz hurts this location and was dropped.
Check: previz v2 verified, or the drop decision recorded.

## Stage 4 — film-shot-prompt → `04-prompts.md`
Input: the plan, the locked element names, the previz decision.
Output: one prompt per generation — model → shots in this generation → seconds per
shot → who and where as @tags → the action → the spoken line in quotation marks →
a short tone note.
Check: shot seconds fit the clip limit; every prompt references only locked elements.

## Stage 5 — film-take-check → `05-takes.md`
Input: the takes the user generated and brought back.
Output: a verdict per take — keep, regenerate, or fix — with the problem named and its
source identified (asset, prompt, or continuity), changing one thing at a time.
Check: every shot in the plan has a take marked keep.

## Stage 6 — film-edit → `06-edit.json`
Input: the kept takes.
Output: edit decisions as JSON — shot order, in/out points, where generations join,
plus sound and grade notes. Post chain: pick takes → cut → SFX → music → grade →
upscale; iterate in draft resolution and upscale only locked takes.
Check: the cut plays through with a keep for every planned shot.

## Choosing models
The landscape moves too fast to assume: check the current leaderboard (e.g. Higgsfield
Arena) before locking a video or image model, and let clip limits drive the generation
split — current leaders cap around 30–45 seconds per clip.

## Done
All six decision files exist (03 optional), each passed its own stage check, and the
user approved the final cut.
