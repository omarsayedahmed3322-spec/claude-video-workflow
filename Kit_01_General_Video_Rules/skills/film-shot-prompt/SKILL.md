---
name: film-shot-prompt
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Turns an approved script, shot list, and saved element assets into paste-ready video-generation prompts written to 04-prompts.md. Use after character sheets, location images, and named elements are locked, and before any generation is run. Sizes shots against the model clip limit, splits over-budget shot lists into separate generations, and writes model, length, shots, @tags, action, quoted lines, tone, camera, light, sound, blocking, and the 2-second wide opener into every prompt. Every generation spends credits, so it never generates — it asks before you paste and spend.
---

# film-shot-prompt

Write the prompts a beginner pastes into their video tool. The skill never
generates anything itself: generation runs in the user's tool, costs credits,
and is confirmed with the user before every batch.

## Input

- Approved assets, each saved as a named element invocable with `@`:
  character sheet(s), location image(s), prop images. Assets come first —
  roughly 70% of video quality comes from the input images, and only saved
  elements give shot-to-shot consistency.
- The script or scene description: who is in it, where, what happens, the
  exact spoken lines, roughly how long the scene runs.
- The video model, chosen against a leaderboard first because the field moves
  too fast to assume: Seedance does about 30-second clips, the Wan-family
  leader up to 45 seconds. Aspect ratio, resolution, seeds, and variant
  counts are the user's choice: ask, never assume.

## Output

`04-prompts.md` — one numbered, paste-ready block per generation, plus the
shot list and the split decision.

## Steps

1. List the shots. A new shot begins at every camera change. Per shot record:
   number, shot size, camera position and side, the action, the spoken line
   in quotation marks, and its seconds. A shot you cannot fully describe is
   not ready to film.
2. Do the clip math. Sum the shot seconds and compare against the model's
   maximum clip length. Under the limit → one generation. Over the limit
   (for example 8 + 10 + 15 = 33 seconds on a 30-second model) → split into
   two or more generations and join them later in the edit.
3. For each generation write the request in this field order:
   1. model name
   2. number of shots in this generation
   3. seconds per shot
   4. who and where in tag form — `@character` at `@place`
   5. the action
   6. the character's line, always in quotation marks
   7. a short tone note, for example "quiet and unhurried"
4. Open every generation with the 2-second wide context shot: a static
   extreme-wide that seats every person and object in place. It fixes
   misplacement (a bartender standing outside the bar) and lets placement,
   location, and lighting hold for the rest of the clip.
5. State blocking explicitly: who stands left or right of which object, and
   keep those positions identical across all shots of the scene.
6. Camera per shot: size and angle, three-quarter over dead-on where a
   choice exists, alternated — extreme wide establishes, medium and close-up
   carry emotion and dialogue.
7. Light: all light motivated by a visible source. Unexplained brightness is
   slop that ruins the video.
8. Sound: name it or the model invents something strange — natural
   footsteps, room tone, minimum sound effects. Some models add background
   music even when told not to; plan to strip it in the edit.
9. Emotion: give the general scene context and why the character feels it —
   not muscle-level micro-direction, which current models do not need.
10. Storyboard drawings are never fed to the video model. They go through
    the LLM and come out as text.
11. Save `04-prompts.md`.

## Example generation prompt

```text
Model: Wan-family video model (45-second clips), draft quality.

This generation: 2 shots, 12 seconds total.

Shot 1 (2 seconds, extreme wide, static camera) — context shot:
the whole dock bar at night. @Mara behind the counter,
@Theo at the far end of the bar, one stool between them.
A single lantern above the counter is the only light source.

Shot 2 (10 seconds, medium close-up, three-quarter angle
from @Mara's left): @Mara slides a dented flask across the
counter without looking up and says "You drink here, you
leave your name." @Theo keeps one hand on the door.

Blocking, identical in both shots: @Mara never leaves the
counter; @Theo never leaves the doorway; the stool stays
between them.

Sound: quiet room tone, natural footsteps on wood, no music.
Tone: quiet and unhurried.
```

## Rules

- The skill writes prompts only. The user pastes them into the tool.
  Generation spends credits — confirm before every batch, and expect dozens
  of takes before one scene is usable.
- A generation is not a finished take. Generate the scene, keep the good
  slice; the creative decisions happen in the edit.
- Iterate on images, not video — images are dramatically cheaper.
- Do not ask generically for "a cool film". Without shot sizes, camera
  positions, and context every take comes back random and different.
- Same prompt twice does not give the same people; consistency comes only
  from the named `@` elements.

## Check before moving on

- Every shot has all six fields filled: number, size, camera, action, line,
  seconds. An underscribed shot is not ready.
- Total seconds per generation sit under the model's clip limit; over-budget
  lists are split and marked as separate generations.
- Every recurring character, location, and prop appears as an `@tag`, not
  re-described in prose.
- All spoken lines are in quotation marks; blocking is stated once and held
  constant; each generation opens with the 2-second wide context shot;
  light and sound are named.
- `04-prompts.md` is written.
