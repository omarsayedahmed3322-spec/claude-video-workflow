---
name: film-take-check
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Judges every generated take and writes a keep, re-roll, or rewrite verdict to 05-takes.md. Use each time a generation lands, before spending more credits on variants. Applies the slop ladder in strict order — integrity, then logic, then cinema — with a symptom table that names the likely cause (asset, prompt, or continuity) and the smallest fix, one change at a time. Keeps drafts at 480p and upscales only locked takes, so a beginner fixes the cheapest problem first instead of re-rolling blind.
---

# film-take-check

Grade every take against the ladder, name the problem and its source, apply
the smallest fix, and record the verdict. What separates good AI filmmakers
from bad ones is spotting what looks off and knowing the fix.

## Input

- The generated take(s) for one generation from `04-prompts.md`, at draft
  quality (480p).
- The prompt block that produced them, and the shot list.
- The locked asset elements, so a suspect shot can be compared against the
  source sheet or location image.

## Output

`05-takes.md` — one row per take: verdict (keep / re-roll / rewrite prompt),
the worst defect and its ladder level, the one change to make, and the
in/out slice boundaries worth keeping for the edit.

## The ladder — check in this order, fix bottom-up

1. **Integrity**: morphing, broken physics, size drift. Integrity failures
   cannot be saved by directing — re-roll or replace the asset.
2. **Logic**: impossible behavior, continuity breaks — a wound that
   vanishes, a spoiler visible before its reveal, the same wrong hand in
   every take. Fixes are cheap: correct sheet, corrected prompt field.
3. **Cinema**: acting, framing, light, generic look. Last, and the level you
   can also accept or direct in the edit under deadline.

Never judge cinema while an integrity failure is still open.

## Steps

1. Preview every clip before anything else and screen for disallowed
   content; reject what cannot be shown.
2. Walk the ladder bottom-up on each take, worst level first.
3. Name the problem and its source — asset, prompt, or continuity — then
   change **one thing at a time**. Two changes and you cannot know which
   one worked.
4. Decide the verdict using the symptom table below.
5. Check whether the start frame matches across generations of the same
   shot — a prompt-adherence signal.
6. Save the best take immediately; do not wait for the full scene.
7. In the asset test-clip phase, judge only stability — location constant,
   face sound, no morphing, textures as intended — not directing, shot
   size, angle, or sound. Those are judged at the take stage.
8. Write the row to `05-takes.md`.

## Symptom table

| Symptom | Ladder | Likely cause | Smallest fix |
|---|---|---|---|
| Morphing faces or limbs, broken physics, objects drift in size | integrity | weak asset or model limit | re-roll; if it repeats, rebuild the sheet or location image |
| Oversharp, plasticky, or rubbery skin that ruins the video | integrity | wrong image model upstream | rebase on Soul Cinema — it shoots cinematic by default; Seedream preserves textures through edits, GPT Image over-sharpens, Nano Banana goes rubbery |
| Impossible behavior, wound vanishes, state regresses | logic | wrong element or stale continuity | use the correct per-state element; one prompt field |
| Spoiler visible before its reveal | logic | prompt order | re-roll; keep the take where nothing was visible beforehand |
| The same wrong hand or detail in every take | logic | prompt wording | rewrite that one field of the prompt |
| Wrong hand once, item returns later | — | model slip | accept — minor errors are not worth a re-roll |
| Location or texture jumps between shots | logic | reference input constraining the model | drop the reference and let the model invent those details |
| Weird background sounds, uninvited music | sound | sound unnamed in the prompt | add "natural footsteps, minimum sound effects"; strip music in the edit |
| Generic acting, flat framing, unmotivated light | cinema | thin tone/context fields | accept or direct in the edit; spending more credits does not buy a better film |
| Neon-cyberpunk cast, flat fill, everything in focus | cinema | slop giveaways | check the ladder below it first, then the upstream image model |

## Re-roll or rewrite

- **Re-roll** for integrity failures and wrong content (spoiler shots).
  Keep the clean take, discard the rest.
- **Rewrite one prompt field** when the same error repeats across takes —
  that is a wording problem, not luck.
- **Accept** single small slips (a wrong hand once) and, under deadline,
  leftover cinema slop. Note both in `05-takes.md` so the edit knows.
- After every change, regenerate and re-walk the ladder. One change per
  round, always.

## Draft economics

- Iterate in 480p draft mode. Upscale **only** locked takes — and only
  after the takes are chosen. A 4K upscale of a take you later discard is
  credits burned.
- Cap iterations deliberately: deeper per-shot polish costs time; decide
  how much this scene is worth before the third re-roll.

## Check before moving on

- Every take has a verdict, a ladder level for its worst defect, and at most
  one change in flight.
- The kept slice boundaries (in/out seconds) are noted per take for the edit.
- No take was upscaled before the verdict "keep".
- `05-takes.md` is written.
