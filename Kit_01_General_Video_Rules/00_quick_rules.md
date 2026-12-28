# 00 — القواعد السريعة (اقرا ده بس في أول أي فيديو)

> صفحة واحدة بدل ما تقرا `01`–`05` كاملين في أول الجلسة. افتح الملف الكامل **في المرحلة اللي محتاجاه بس**، والقسم المطلوب بس (الجدول تحت).
> لو قاعدة هنا عكس الملف الكامل، الملف الكامل هو الأصل — صلّح هنا.

## Every video
- Kick-off: class `A/B/C/D` + client + reel + format/fps/length + VO + reference (`START-HERE` §3). Brief vs kit conflict → ask once.
- Work goes in the client's reel folder (`Kit_04_Clients\README.md`). `PROJECT_STATE.md` there = handoff; read it instead of re-exploring.
- One scene per session on long projects. Beats Plan second-by-second → **stop for approval** (A/B).
- Cuts come from the **measured VO**, never from brief timecodes. Cut 1 frame inside the silence gap. Caption line leaves 0.12s after its last word; captions carry key words only and never repeat on-screen text (`03`).
- Nothing is built before references + assets are in: kick-off asks for references + existing files; after the Beats Plan, one request for everything to be made, each with tool + prompt (code block) + settings + save path (`01` §A, sources table `01` §D). Check every AI clip end to end; never start at its first frame. Every AI image/clip is read for real-world logic in every detail (hands, contact, gravity, counts) before it is called OK (`01` §A). A gesture or payoff near a clip's end (thumbs up, handshake) stays in: trim the start, not the end (Omar, CLI R3 2026-11-12). **Before any paid generation (Higgsfield, Flow, Codex image) read the credits rules in `01` (Higgsfield MCP / Flow bullets) first:** cheap models at 720p, one shot at a time, `get_cost` first, ask above ~30 credits (CLA R1 burned ≈358 credits on Seedance because that section wasn't read).
- Omar says «unlimited» or «ولّد على ماجنيفك» → the Magnific **site** only, never `images_generate` / `video_generate` from the MCP (real credits: 980 CLM R3, 260 CLA carousel, 274 CLC R5; `01` §D).
- VO to be made → Claude writes it ready to paste in ElevenLabs v4 (never v3) with audio tags (`05` §3b).
- Client footage (UGC/ready edits): check for burned-in titles before captioning and hide captions over them (`01` §D). **Spoken text: VIDEO-SESSIONS.md (مراجعة الميديا) for all agents. Whisper for timing.**
- Whisper on Windows needs `PYTHONIOENCODING=utf-8` (`03`) and runs on the GPU through `tools/hf_captions/whisper_gpu.py` (`large-v3-turbo`, `03`); the `whisper` / `stable-ts` commands are CPU-only, so with them `small` only: `medium` isn't cached and silently starts a 1.4 GB download; with `python -I` that variable is ignored, so call `sys.stdout.reconfigure(encoding='utf-8')`.
- Don't force `--language ar` before knowing the language: CLA's doctor spoke English and `ar` returned a garbled translation. ffmpeg `drawtext` needs `fontfile='C\:/Windows/Fonts/arial.ttf'` or it segfaults on Fontconfig `[تقني]`.
- Editing `PROJECT_STATE`/`STATUS` through python: write Windows paths as `r'...'` or with `/`; otherwise `\t`, `\a`, `\v`, `\r` become control characters inside paths. After writing, grep the file for `[\x00-\x08\x0b-\x1f]` `[تقني]` (CLO R3, 19 Dec 2026).
- B-roll from event shoots / client sites: skip frames with crew, rigs or script notes in hand, and web banners with baked-in buttons («ORDER NOW») or callouts — agy flagged both as amateur (CLA R1). Use the clean product render or an AI shot made from it.
- Any ffmpeg (prep, grade, sheets, final) runs on the GPU: `-hwaccel cuda` + `hevc_nvenc` / `h264_nvenc`, never `prores_ks` or numpy per frame (`04` §1).
- Review = **MP4 with VO**. Never say "done/fixed" before seeing it in the MP4.
- Every render → `tools\qc_reel.py` (`ae_render.ps1 -Type` runs it). **No version goes to Omar with a «سقط»** (`01` §E).
- Use the actual reel folder for all work and delivery. Link the original directly. Never mirror into an agent workspace, outputs, or C:\ae_jx\out. Use tools/reel_scratch.py for disposable intermediates. Follow 01 §E after verification. Never clear a generic work folder. Global cache cleanup is a separate scheduled job.
- Anything reused across a client's reels (approved logo, raw music track, upscaled footage) lives in that client's `Master Assets` from the first reel, because old month folders get wiped except `Master Assets` `[تقني]` (CLT R5, 2026-12-08).
- Omar's Desktop = `C:\Users\PC\OneDrive\Desktop\` (`[Environment]::GetFolderPath('Desktop')`), never `C:\Users\PC\Desktop`; check the copy is there before saying so `[تقني]` (CLH R8, CLE R6, 2026-11-22: «مش لاقياه عالدسكتوب»).

## Building in AE
- Which engine (ffmpeg / HyperFrames / AE / Premiere XML) for which job: the table in `04` §0.
- Run scripts: `tools/ae_run.ps1 -Jsx <file>` (runner saves + versions first). Render: `tools/ae_render.ps1` (`-Preview` for timing). No `alert()`.
- Every scene comp: `CTRL` null via `// claude-include: ...\tools\ctrl_rig.jsx`; user tweaks live there.
- Motion: never LINEAR; snappy in 85/15, S-curve 80/80, whip 15/85; overlap 2–4 frames; bounce only on icons/cards/logos. Default per reel type (talking head, music montage, UI motion, documentary): the table in `02` §0. "Nothing fully static" and "no plain opacity fades (motion + blur)" are the fast motion-graphics default, not every reel.
- Safe zone 1080×1920: y 250–1420, x 60–950; captions centred y≈1330; max text width ~880.
- No emoji in on-screen text, in any client video, unless Omar asks (`03`).
- **AI B-roll = 70% the line, 30% ambiguous:** it hints at the meaning like a film shot and never spells the sentence out (no exact amounts, no written screens), and it is shot wide or medium with objects at natural size; a close-up only when the detail is the point. The picture follows what the phrase MEANS in its field, never the dictionary word (a frozen account is not ice, closing an account is not a door) `[ذوق عمر]` (28 Dec 2026). Rules and prompt template: `skills\reel-ai-film-vo\references\cinematic_broll.md`.
- **Never `« »` on screen in any video:** it reads as AI. Use a designed quotation mark (bigger, brand colour, fitted to the line) `[ذوق عمر]` (CLV R12, 28 Dec 2026).
- **Icon + caption = one alignment:** icon on the right means both lines start from the same right edge beside it; centred lines take the icon above or below. Mix the two in one reel `[ذوق عمر]` (CLV R12, 28 Dec 2026). An icon holds still for at least 1 full second between its entrance and its exit: let it stay while the line beside it changes, or drop it `[ذوق عمر]` (CLV R15, 28 Dec 2026).
- Arabic in AE: PostScript font name, no stroke on Arabic, no RLM, kashida only between joined letters. Word-by-word captions can be a HyperFrames overlay (`03` last section).

## Sound
- Library first (`SFX_Library`, `Epidemic Sound`/`Artlist Business`, earshot `sfx_render`). **ElevenLabs is for `text_to_speech` (VO) ONLY** — every other ElevenLabs tool that spends is denied by `credit_guard_hook.py` (Omar, 30 Nov 2026); read-only lookups (`search_voices`, `search_voice_library`, `get_voice`, `check_subscription`, `list_models`) are allowed (`05` line 3).
- Levels per reel type (VO, seated talking head, client clip, music only): the table in `05` §6. Any recorded voice of a person: peaks −8…−6 dBFS, cleaned in Adobe Podcast by Omar first (`05` §5b).

## Open the full file only when
| When | Open |
|---|---|
| **Any class `A+` reel, before the first idea is pitched** (how we think: client line → one visual game → footage check → music → continuity → test the hard part) | `06_aplus_thinking.md` (all of it) |
| Planning phases, state hygiene, Styleframe gate, deliverables | `01_workflow.md` (§A–E) |
| AI film + VO reels, Magnific / Higgsfield / Flow / Firefly / MiniMax / Topaz, Dropbox / Drive downloads | skill `reel-ai-film-vo` (open only the needed tool file in `references\`) |
| New visual direction, no reference, class `A+` concept, 36 style cards, sentence-to-technique, medical guardrails, mobile critique | skill `creative-direction` (`Creative_Library\INDEX.md` on demand) |
| An important static design (post, carousel, story, cover), one the client refused, or a design debate with Neon | skill `design-debate` |
| Complex AE recipes (3D UI, glass, paper, Apple style, morphs) & licensed pro plugins (`Deep Glow 2`, `Boris FX`, `Foldspace`, `Shadow Studio 3`, `Highlighter`, `Overlord`) | skill `after-effects-recipes` |
| Writing motion / camera / layout code | `02_motion_laws.md` (§0 = default per reel type) |
| Logo on a van / product / sign, or removing / moving a logo in a clip | skill `logo-on-object` |
| A reel of a real person talking (seated speaker, presenter, doctor, interview) | skill `reel-talking-head` |
| A reel cut to music with no VO (showcase, cut on the beat, rough cut, colour, crash-zoom burst) | skill `reel-music-montage` |
| A flat light motion-graphics reel in HyperFrames | skill `reel-motion-graphics-hf` |
| Code-built motion, Arabic letter-by-letter (`ZWJ`), transparent ProRes 4444 overlays, or multi-branch templates in Remotion | skill `reel-motion-remotion` |
| Building a Premiere-editable `.mogrt` template | skill `mogrt-builder` |
| Writing social post captions & hashtags (IG / TikTok / Shorts) | skill `social-captions-ar` |
| Arabic text in AE (kashida, alignment, typewriter) or HF captions | `03_arabic_typography.md` |
| Running / rendering / debugging AE, a script error | `04_ae_mcp_playbook.md` (§5–7 gotchas) |
| VO measuring, SFX, mix, pro SFX numbers | `05_audio_sfx.md` + skill `reel-sound-design` |
| Video/audio review | VIDEO-SESSIONS.md → مراجعة الميديا. Use the current host. |
| Checking kit integrity before committing | `python -I -X utf8 tools/check_kit.py` |
