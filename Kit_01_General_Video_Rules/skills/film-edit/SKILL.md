---
name: film-edit
description: Higgsfield workshop path (Omar's second path for AI films). Use only after Omar picked «طريقة ورشة Higgsfield» for this film; otherwise use reel-ai-film-vo. Turns the kept slices from 05-takes.md into a finished cut by writing 06-edit.json and rendering it with `python3 ~/.claude/skills/film-edit/scripts/edit.py 06-edit.json out.mp4` — no mouse, no editor GUI. Picks the best slice of each take, cuts dead space and stray frames, retimes with speed ramps, layers music and sound effects, applies the LUT, then walks a frame-level QC list on the render. Use once takes are locked. The script runs locally on already-downloaded files and spends no credits; regenerating a missing shot does, so it asks first.
---

# film-edit

Build the cut as data, not as a timeline you touch. Every edit decision
lives in `06-edit.json`; the script renders it. Never move the mouse or open
an editor.

## Input

- `05-takes.md`: verdicts and the in/out slice boundaries per take.
- The downloaded take files at draft resolution.
- Optional: a music file, sound-effect files, a LUT file. If any of them is
  missing, leave the field empty or `null` — do not invent a file name.
  The LUT is the user's grade choice.

## Output

`06-edit.json` — the full cut decision, renderable with:

```bash
python3 ~/.claude/skills/film-edit/scripts/edit.py 06-edit.json out.mp4
```

## Schema

```json
{"fps":24,"size":[1920,1080],"lut":null,"music":{"file":"","gain_db":-12},"clips":[{"file":"","in":0.0,"out":4.0,"speed":[[0,1.0],[2.0,0.5]],"gain_db":0}],"sfx":[{"file":"","at":1.2,"gain_db":-6}]}
```

- `clips[].in` / `clips[].out` — the slice of the take, in seconds.
- `clips[].speed` — speed ramps: a list of `[seconds from clip in, factor]`
  pairs. The example runs normal speed, then half speed from second 2.
- `gain_db` — negative is quieter; music sits below dialogue.
- `sfx[].at` — seconds from the start of the final cut.

## Steps

1. Pick the best slice of each take — in and out seconds — and intercut
   winners across takes, like picking takes in traditional post. A 30-second
   generation yields a few usable seconds; that is expected.
2. Cut dead space. Cut the action short so the beat lands immediately —
   films do this even when physically unrealistic (a scope zoom hits at
   once). Remove stray extra frames left over from cutting dialogue, and cut
   a shot early when the action drifts where you do not want it.
3. Add speed ramps where pacing reads too fast, or for emphasis.
4. Sound: layer the pre-chosen music on its own gain, add sound effects at
   time points, keep generation audio below it — audio from separate
   generations does not cut cleanly.
5. Apply the LUT if the user supplied one; `null` otherwise.
6. Write `06-edit.json`, then run the render command above.
7. Walk the frame-level QC list on the render (below).
8. **Redo the sound after every cut.** Any change to clip boundaries makes
   the audio stale — re-run the sound pass and re-render.
9. Upscale only the locked cut — the last step, after QC passes.

## Frame-level QC list

Walk the render shot by shot, frame by frame at every cut:

- Extra frame at a cut point.
- Missed frames around dialogue trims.
- The slow-mo actually helps the beat, or is a taste mistake.
- Angles match their neighbors; no jump that reads as an error.
- No artifact carried over from a different generation.
- Audio is not stale: re-mixed after the final cut, not the one before.
- The scene stands alone out of context — judged as a standalone post.
- Anything debatable you cannot fix in one JSON round: accept it under
  deadline and note it in the delivery message instead.

If QC finds a problem, change `06-edit.json` and re-render — never fix it
on a timeline by hand.

## Credits rule

The render runs locally on already-downloaded files: no credits. If QC
shows a shot is unusable and needs regeneration, that spends credits —
state the shot, the rewritten prompt, and the expected cost, and wait for
the user's go-ahead.

## Check before moving on

- The script exits cleanly and `out.mp4` plays start to finish at the
  expected total duration.
- Every QC item above was walked on the final render, not an earlier one.
- The sound pass ran after the last cut.
- No upscale happened before the cut was locked.
- `06-edit.json` is written and matches what was rendered.
