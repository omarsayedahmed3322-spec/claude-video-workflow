---
name: film-previz
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Optional stage between assets and shot prompts for camera work a text prompt keeps missing. Builds a top-down location map with named anchors and a camera path written in clock positions, and/or a grey-block previz the user approves before it is rendered as a generation input. Fixes go into the previz, never into re-rolling the video model — and when a previz starts hurting the location, it gets dropped on purpose. Use only after plan and assets are locked. Writes 03-previz.md.
---

# film-previz

## When to run this
- Only for shots that need a precise camera path: an orbit, one continuous sweep,
  a move prompts cannot describe.
- Try the prompt first. Hard camera moves brute-forced through prompts have a record
  of dozens of failed tries — that failure pattern is the signal to build a map or
  a previz instead.
- Plan (`01-plan.md`) and assets (`02-assets.md`) must be locked first.
- Skip this stage entirely for static or simply described shots.

## Input
- The approved plan, specifically the shots that keep failing.
- The locked location image and the element names from the assets file.

## Credit rule
Rendering the previz and generating from it spend the user's credits; building the
map and the grey-block scene do not. Announce each paid step and wait for the yes.
The user pastes the prompts into their tool; you never generate or claim to have
generated anything.

## Steps

### 1. Top-down map
- Attach the locked location image; ask for a simple top-down view of it.
- Define anchors as named colored boxes ("red box top-right", "speakers along the
  left wall").
- Write the camera path in clock positions: "starts at five o'clock, goes around
  the arena, ends at twelve."
- The finished map goes in as a generation input alongside the prompt.
Check: you can trace the path with a finger and say where the camera is at every
moment.

### 2. Grey-block previz
- Gray blocks only — no textures, no polish. Any 3D tool works (Blender: how to run it is in the `blender-3d` skill; Three.js);
  the tool does not matter, blocking and camera do.
- Describe in chat: who stands where (blocking) plus one continuous camera move from
  start to end — start position, tilts and sweeps, who passes the camera doing what,
  where the camera ends.
- Build for approval first; render only after the user approves the blocked scene.
- Optional handheld feel: a phone-as-camera pass over the previz.
- The rendered previz video becomes an input to the video generation.
Check: the user approved the blocked scene before anything was rendered.

### 3. Fix the previz, not the video model
When the generated video does not match, diagnose in this order: if the previz is
wrong, fix the previz and re-render it — then regenerate. Never re-roll the video
model and hope.
Critique v1 in directing terms: did the subject move toward or away from camera? Is
the transition too long? Is the camera too close to a surface? Direct the previz like
a shot, render v2, verify direction and distances, and only then generate.
Previz exists to give control and minimize randomness; re-rolling throws that away.

### 4. Blocking for the whole scene
- Open the generation with a ~2-second wide "context shot" that seats everyone in
  the space. It fixes misplacement (a bartender standing outside the bar), and the
  placement, location and lighting then hold for the rest of the generation.
- State blocking explicitly — who stands left or right of which object — and keep it
  identical across all shots of the scene.
Check: the positions written in the plan survive into every shot.

### 5. When previz hurts, drop it
Feeding a previz as a hard reference can constrain the model into an inconsistent
location: details drift, holes wander, textures jump, guide lines leak into the frame.
If that shows up: remove the previz and its guide lines from the inputs and let the
model invent those details from the locked assets instead. Write the drop and the
reason in the output file. That is a decision, not a failure.

## Check before moving on
One of two endings, written in the file:
- Previz v2 verified — the camera follows the path and placement holds → proceed to
  shot prompts with the previz as an input.
- Previz dropped for this shot or location, reason recorded → proceed prompt-only,
  using the map or the blocking text.

## File written
`film/<project>/03-previz.md` — anchors and their positions · the clock-position
camera path per hard shot · the blocking list · which previz version was used, or
"dropped, because…".
