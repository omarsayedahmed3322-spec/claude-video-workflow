---
name: film-plan
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Turns a one-line idea into an approved scene plan before anything is generated — log line, story beats, a screenplay-format script, a simple floor plan, and a shot list where every shot carries number, size, angle, action, the exact line and seconds. Default shape is 30 seconds, 3 shots, 1 character, 1 location, with durations budgeted against the video model's clip limit. Use at the start of a film project, or whenever a scene needs planning. Writes 01-plan.md and spends no credits.
---

# film-plan

## Input
- A one-line idea from the user. Anything longer is welcome.
- Anything the user has already decided (character, location, lines, duration) is
  fixed — never overwritten.
- Defaults, applied only to what the user has not said: 30 seconds total, 3 shots,
  1 character, 1 location.

## Output
`film/<project>/01-plan.md` containing: log line, beats, script, floor plan,
shot list, generation split.

## Steps

### 1. Log line
Rewrite the idea as one sentence stating who, where, what happens.
Check: the user recognizes their idea in it.

### 2. Beats
Break the scene into 2–4 ordered beats: the state we open on, the change, the beat
we go out on.
One location by default. If the idea forces more, flag it and ask before continuing.

### 3. Script (screenplay format)
- Scene heading: INT. or EXT. — LOCATION — TIME OF DAY.
- Action lines in present tense; dialogue with a character name, indented toward
  center; back to action.
- Time of day and indoor/outdoor are real decisions. Take them from the user;
  if not said, ask — do not pick silently.
Check: the page reads like a script, not a summary.

### 4. Floor plan
Before any shot is written, describe the location spatially:
- What stands on which side (e.g. bar against the back wall, door on the left).
- Named anchor objects that blocking and camera talk can refer to later.
- Where the character starts and moves.
- Where a camera could physically stand.
Check: you could place five shots on it without re-describing the room.

### 5. Shot list
A table, one row per shot. A new number every time the camera changes.
Per shot, all fields:
- number
- size (extreme wide / wide / medium / close-up)
- angle (and camera side or position)
- action — what happens, what the camera does, any speed effect
- the exact spoken line in quotation marks, or "silent"
- seconds
Alternate sizes: open extreme wide to establish the place; carry emotion and
dialogue in medium and close-up.
Write action so a stranger could film it.
Check: zero empty fields — an underscribed shot is not ready to film.

### 6. Budget against the clip limit
- Confirm the target model's maximum clip length (ask the user, or check the current
  leaderboard — leaders cap around 30–45 seconds).
- Sum the seconds. Fits → one generation.
- Over → split at a natural cut point into multiple generations that join in the
  edit, and record which shots go in which generation.

## Check before moving on
- Every shot field filled; every spoken line in quotes.
- Total seconds fit the clip limit, or the split is written down.
- The user said yes to the whole plan. That yes is what lets film-assets start.

## Rules
- This stage generates nothing and spends no credits.
- Never invent settings the user has not chosen: aspect ratio, resolution, model,
  seeds — ask instead.
- Do not write "a cool atmospheric shot". Sizes, positions and full context are the
  job; a vague plan makes every take random and different.
