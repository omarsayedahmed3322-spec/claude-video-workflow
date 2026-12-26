---
name: reel-motion-graphics-hf
description: Omar's current look and checks for a full motion-graphics reel built in HyperFrames with no footage (business explainers, app or service ads, offers) - flat light design, fixed zones for title / stage / caption, minimum text sizes, words entering just before they are spoken, solid colours instead of transparency, and the frame-by-frame QC. Use when Omar says «موشن جرافيك», «ريل موشن», «موشن احترافي», «ستايل CLU», «فلات وفاتح», motion graphics reel, HyperFrames explainer.
---

# Motion-graphics reel in HyperFrames (flat and light)

> Settled across 3 clients in 24–25 Nov 2026: `CLU` R1 (the reference Omar points to), `CLJ` R12, `AG1` R8–R10.
> Omar on the old navy / grid / glass look: «مش شغل موشن جرافيكس احترافي… ستايل قديم» `[ذوق عمر]`.
> Build with the HyperFrames skills (`hyperframes`, `hyperframes-cli`); Arabic text rules stay in `03_arabic_typography.md`.

## What it looks like (the fingerprint)
- **Flat and light:** light backgrounds, solid shapes, the client's colours; no glass cards, no glow, no dark navy grid.
- **Zones (1080×1920):** title y 280–640, stage (the illustration / UI / object) y 660–1240, caption y 1290–1400.
  Everything that matters inside x 60–950, y 250–1420.
- **Sizes:** body text ≥ 40 px, titles 76–96 px; anything that must read on a phone ≥ 640 px wide.
- **No empty space taller than ~250 px, and no empty frame inside a transition.**

## Timing
- Each word or element enters 2–5 frames **before** it is spoken (measured VO, `05` §1).
- The old caption leaves fully (0.12 s) before the new one enters; never two captions on screen.
- An «icon opens into the next scene» transition: 12 frames with `sine.in` (`power3.in` sits still for its first 4 frames).
- Back-to-back `<video>` / image clips: run each one 0.1 s under the next. Rounded starts left a one-frame hole that flashed the layer behind, and `qc_reel.py` passed it `[تقني]` (CLT R13, 2026-12-26).
- Line drawings that draw themselves (`strokeDashoffset`): one `<path>` per stroke. A path with several `M` parts shows stray dots first `[تقني]` (CLT R13).

## Do / Don't
- Do: dim or «not yet spoken» text = a **solid lighter colour**.
- Don't: `opacity` or `text-shadow` on text — in `AG1` R9 v3 a faded copy read as «two versions» of the text `[ذوق عمر]`.
- Don't: a first state set with `tl.set(...)` at t = 0 — use `fromTo` (and `immediateRender:false` where it must wait, `04` gotchas).
- Don't: photoreal human faces in business reels (`AG1` R8–R10, «متطلعش وشوش حقيقية»).

## Checks before sending to Omar
0. Render to the scratchpad, never straight into `exports`: a version enters the delivery folder only after steps 1–4. CLO Prince (24 Dec 2026): Omar delivered `v1` from `exports` while its review was still running, with a cutout flaw in it `[تقني]`.
1. Review the whole MP4 with audio per VIDEO-SESSIONS.md.
2. Revisit each transition at high temporal resolution. Check for blanks and early elements.
3. A table: word / spoken at / appears at (each appears 2–5 frames before).
4. `tools\qc_reel.py --type mg` (via `ae_render.ps1 -Type mg` or directly on the MP4).
5. Mentor review in class `A+`: big mistakes only; ≤ 4 frames off the plan is accepted and written down (`TALK-TO-ME`).

## References
- Shop reel from product photos (wall, shelves, hanging frames, one camera, QR end card): the template and its rules are in `Kit_04_Clients\CLO - تم.md`, «ريلز المتاجر».
- The November folders (`CLU` R1, `CLJ` R12, `AG1` R8–R10) were deleted with `AG1\شهر 11` on 8 Dec 2026; the numbers above are what's left of them.
- Closest live HyperFrames project in the same look: `CLU` R6 `<Clients>\AG1\شهر 12\CLU\reel-06\` (`PROJECT_STATE.md` + `hf\`).
