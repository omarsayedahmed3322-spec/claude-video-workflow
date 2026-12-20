---
name: film-assets
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Builds every reusable visual asset before any video is generated — face casting, outfits, 3-panel character sheets with the face only in the close-up, one sheet per state, voice, locations (motivated light, anchor object, three-quarter angle), texture swatches, props, and named elements — and gates the lock behind an 8-second test clip. Use after film-plan is approved. Every generation spends the user's credits, so each batch is announced and approved first. Writes 02-assets.md.
---

# film-assets

## Input
- Approved `film/<project>/01-plan.md`.
- From it: every character, location and prop that appears in more than two shots.
  Each one gets its own image — nothing recurring may live only inside a video prompt.

## Why assets come first
- The same prompt run twice gives different people. Only saved assets give consistency.
- Roughly 70% of video quality comes from the input images; the video model carries
  flaws forward, it never fixes bad input.
- Iterate on images, not video — images are dramatically cheaper to redo.

## Credit rule
Every step below that generates (casting batches, sheets, layouts, swatches, test
clips) spends the user's credits on their platform. Before each batch: say what will
be generated, how many options, on which model — and wait for the yes. The user
pastes the prompts into their tool; you never claim a generation happened.
Working defaults: ~100 options for casting passes, ~20 for layouts, 4 video variants
for tests; drop to 1–2 variants when credits are low.

## Steps

### 1. Face casting
Brief = the film's logline + what the user wants made specific (age, ethnicity
options, hair, demeanor, a distinguishing mark). Whatever is not specified comes back
as variety — say so beforehand.
Prompt shape: model (Soul Cinema — cinematic base, cheap and fast) → the person →
framing: close-up of the face only → neutral gray background → logline → option
count (~100).
Pick like a casting director: scan for variety, then lock one face.
Check: real skin texture, not plastic.

### 2. Lock and name
One face locked, the character named. This face anchors everything downstream.

### 3. Outfits
Same cheap model, ~100 options, "outfit only", gray background, plus the world
context (e.g. post-apocalyptic raves). If the user has no preference, hand the
creative choice over explicitly and record that they did.

### 4. Character sheet (image)
Three panels, in this order: face close-up · full-body front · full-body back.
- The face appears only in the close-up — one face total. The small low-res face on
  a body panel gets grabbed in wide shots and drifts shot to shot.
- Neutral background, so nothing from it bleeds into video.
- Maximum resolution (4K) — the video model needs that detail.
- Deliberately imperfect features: perfectly symmetrical faces fall into the
  uncanny valley and break immersion.
Check: no face on the body panels, same person in all three, outfit consistent.

### 5. One sheet per state
A character who changes (injured, scarred, transformed, suited up) gets a separate
sheet per state, and the sheet matching the current story phase is the one referenced
from that point on. Video generations have no memory — the sheets are the continuity.

### 6. Video character sheet (recurring characters)
Inputs: face close-up + outfit (+ the chosen voice). Two panels: speaking close-up ·
silent full-body turn. 1080p.
- This locks voice, mimicry and quirks a still sheet cannot; attach it wherever the
  character speaks.
- Never fifteen panels — the model overloads ("which face do I use?"). Two is enough.
- A generic side character does not need this; the image sheet suffices.
Check: speech behavior, face, layout and outfit all correct in both panels.

### 7. Voice (speaking characters)
Seed Audio. Four voice options generated from scratch — personality adjectives only,
never presets, no technical parameters (pitch, tonality). Describe the end goal,
not the dials.
Check: listen to all four reading the same test line; pick one.

### 8. Location layout (gray clay first)
Describe the scene: the space and its key property, what it connects to, mood
adjectives, "no people". Generate ~20 gray-clay options — no texture, no color.
Check: layout logic (stage on the left, installation on the right) before any
texture exists.

### 9. Texture swatches, then combine
- A separate texture swatch for everything on the chosen layout: sand, wall
  paintings, cables, stones.
- Rebuild: swatches + gray layout as inputs → the final location image.
Why two steps: a location generated with texture in one go tends to come out
oversharpened or plasticky, and that flaw carries straight into video.

### 10. Location QC — three rules, then a video test
- Motivated light: every source of brightness is visible in frame. Unexplained
  light reads as slop and ruins the video.
- Anchor object: at least one prominent object, or placement cannot be directed
  ("to the right of the couch").
- Three-quarter angle, never dead-on: more depth, less for the video model to
  invent. Build the back view too.
- Mask-clean background noise out of the existing image before video, or blocking
  breaks.
- Video test: a few shots and angles inside the location. Objects stay in place,
  lighting consistent, textures do not jump.

### 11. Props
- Its own image for anything in more than two shots.
- Prop sheet: one image showing the prop from many angles — photograph it if it
  physically exists, generate it if not. This stops product morphing.
- A prop that cannot be described gets a short explainer video used as an input
  wherever it appears.

### 12. Element naming
Save every approved asset as a named element, invoked later with @ instead of
re-uploading.
Name = character or thing + state or version, and the name must say what changed:
`@Leo_flamethrower`, `@Leo_V7`. One element per state.

### 13. Edits — one pass, from the original only
Edit prompt = verb + attribute changes, all in a single pass, applied as a mask to
the existing image.
Unhappy? Re-edit the original. Never stack a second pass on an already-edited image:
five passes wreck textures and colors, and even reverting passes degrade.
Check after any edit: textures and eye color unchanged.

### 14. The gate — 8-second test clip
Before anything locks: one 8-second clip, character in location, close-up then cut
to a medium walking shot. ~4 variants.
Judge consistency only: location steady, face clean, no morphing, nothing breaking
between generations, textures as intended. Directing, shot size, angle and sound are
judged later — not here.
Pass → assets locked. Fail → fix the asset (an image), regenerate the gate.

## Check before moving on
The gate passed, and every recurring element is named, saved and listed in the file.
Broken assets are nearly unfixable downstream — no gate, no video stage.

## File written
`film/<project>/02-assets.md` — one row per asset: element name (@handle) · what it
is · state · source image · notes (voice choice, accepted flaws such as a prop
detail that looks off but does its job).

## Model notes
- Soul Cinema: base for cinematic stills; cheap and fast — use it for volume casting
  and swatches.
- Seedream: keeps textures alive through edits — character sheets, layouts, combines.
- Final assets must not carry over-sharpened or rubbery-smooth textures; those
  fingerprints transfer into the video and ruin it.
