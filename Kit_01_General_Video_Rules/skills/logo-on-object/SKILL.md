---
name: logo-on-object
description: Put a client logo on a real-looking object in an AI shot (van, car, door, product, sign, phone screen) so it looks printed on, stays in one place and one size across the campaign, and keeps its letters; also remove or move a logo in a finished clip. Use when Omar says «حط اللوجو على العربية», «لوجو على الباب», «اللوجو بيتنقل», «اللوجو مايل», «اللوجو باين لازق», «شيل اللوجو», «Veo كتب كلام», logo on van/product/sign.
---

# اللوجو على أي حاجة (Logo on an object)

> Moved here from `01_workflow.md` §D on 2026-11-11 (plan phase 2). Source reels: CLC R1 + R3 (CLC van campaign), Omar 2026-11-08.
> Prompts: `references/prompts.md`. Tool commands and their gotchas: `references/tools.md`.

## القاعدة الأساسية
- **A logo on any object (van, product, sign) goes in at the image step, never pasted on after** (Omar, 2026-11-08). CLC R1: our per-frame replacement (`logo_replace.py`) turned the logo with the disc's tilt, the client saw the stickers as «مايلة بشكل غريب»; 3 shots were remade at the image step.
- **Client asks for one small logo fix on an existing clip** («اللوجو بيتنقل»، «مايل»): try the smallest fix inside the edit first (move/turn the logo on the existing clip, `references/tools.md`). Regenerating is a proposal only (START-HERE §2).

## الخطوات (Codex pipeline, one step per request — CLC R1+R3 were rejected by the client)
1. **Flat logo, once.** Same artwork, no gloss/shadow, transparent PNG. Codex left a dark smudge in it (CLC), so check it zoomed, or build it in code from the master: one solid colour from the median of the circle, white from low-saturation/high-value pixels, alpha from a clean fitted circle. Attach only that file in every later request.
2. **Frame that already has a logo:** request A removes every logo/decal, request B adds the flat logo. A clean frame needs only B.
3. **One position for the whole campaign** (the client noticed the logo jumping front door ↔ sliding door): write it in words in request B (CLC: centred on the front door, below the window). Make one side-view frame first, then attach it as image 3 «position and size reference» to every other request. Pick a panel no shot opens (CLC: the sliding door opens in two shots, so the front door).
4. **Size and perspective in numbers, or each shot invents its own** (client: «moving forward and back, growing and shrinking»): give the physical size against a part every shot shows (CLC: ≈45 cm, ≈2.8× the door handle's length, ≈⅔ of the front door's width, «use the handle as your ruler»), and say it is printed on that surface. On an angled door it becomes an ellipse squeezed like the handle and door gaps; a flat circle facing the camera on an angled door is what reads as pasted.
5. **One Codex image request at a time; send the next only when the last one finishes** `[ذوق عمر]` (Omar, CLC R4, 2026-11-14: «بعد كده تبعت طلب لصوره، لما تخلص تبعت الي بعدها»). Four requests sent together all died with `workspace routing discovery timed out` and no image came out. Check each output matches its source frame (mean-pixel diff against the inputs) before using it.
5b. **Omar's method: the flat logo is composited onto the CLEAN car image with `Nano Banana 2.1` BEFORE animation, and the animation runs from the image that already carries the logo** `[ذوق عمر]` (CLC R4, 2026-11-14). Each step is its own request (flat logo, then clean image, then the compositing). Claude went another way (placing the logo in code with `tools/place_clean.py`), the result read «بدائي جدًا» and Omar said «مش انا علمتك الخطوات؟»: don't place the logo in code for a new shot. **Omar judges tilt against the van's lower grey line, not the screen:** Codex gave ~20° one way, then «NO TILT» the other way; both «مايل». Size from the APPROVED shots only: width ≈ 95% of the front door, height ≈ 0.8 of the door (window bottom → grey line), centred on the door. Every new shot is measured against those, never against an earlier rejected version.
6. **Who makes the image:**
   - Omar in Flow: every shot with the logo in its prompt list says «ارفق اللوجو PNG مع البرومبت» (the flat logo file, with the printed-on wording in the prompt). That is how a logo lands in a realistic scene.
   - **When Codex struggles:** Omar does the compositing himself in `Nano Banana` and saves the images in `Downloads`; Claude takes them (crop) and puts them in `assets` under the usual name, then animates with `Kling 2.5 720p` unlimited on the Magnific site from Claude's browser (the unlimited rule is in `01_workflow.md` §D, not repeated here) (Omar, CLC R4, 2026-11-14).
   - Claude: ChatGPT image, `free_llm.py image ... --ref <shot frame> --ref <flat logo>`. The flat file, not the glossy master object, or the shine comes along and it reads as a stuck-on sticker. Wording: `references/prompts.md`. A first pass that only asked for an upright decal still looked pasted (Omar: «مش شايف فرق»). With the full wording it comes out blended and spelled right.
7. **Animate from `First frame`:** Flow `Omni 1.2 Flash` (Veo did it in CLC, but Veo now only with Omar's OK, `01_workflow.md` §D table). Video models redraw the logo from frame 0: Omni kept it on the right door but turned the English into a plain sans and the Arabic «ق» into «ب» (CLC R1 L01/L06 close-ups).
   - Logo shots: **locked-off camera, no zoom** (a push-in enlarged the logo and its redrawn letters) and **one continuous shot, no cuts or angle change** (Omni jumped to a new angle mid-shot in a 4 s door-opening take).
   - **Kling slid the logo along the van** (CLC R4 S07: 116 px over 5 s while the camera drifted) → `patch_track.py` + inpaint the pink leftovers, then `tools/logo_track.py` (our logo, affine ECC on the van body, hidden behind anything passing in front).

## الفحص (every take)
- **Before any animation:** the scene image without the logo, then the version with it; review both versions per VIDEO-SESSIONS.md (the full image + a zoomed crop of the door): logo size against the door, tilt against the grey line, light and reflection, colours against the original, letters intact, no men. No animation until both views look «واقعية». After the animation, the same check at 0, 2 and 4 s with the logo position measured `[ذوق عمر]` (Omar, CLC R5, 2026-11-18).
- **A clip from Gemini that brings its own sound** is muted if the reel is «من غير موسيقى». **A clip with a model mistake** (CLC R4 v3) is never sent to the client and doesn't stay on the Desktop after Omar rejects it `[تقني]` (CLC R4, 2026-11-14).
- Letters on a native-resolution crop at **0, 2, 4 s**; worst in close-ups.
- Logo width/height should follow the door's angle (CLC: side view 0.99, three-quarter 0.6–0.84, steep close-up 0.45).
- Size **against the van, not the screen:** logo height / door-panel height (window bottom → body crease) must match across shots (CLC R3: 0.62 vs 0.78 read as «not the same size»; L05 scaled ×0.8).
- Removing text or a logo: check a frame from the middle and the end, not only the first (CLC R3 L05: «Qalviing» appeared after 1 s).

## إصلاح كليب خلصان (details in `references/tools.md`)
- **Remove** a logo or Veo's invented text: clean frame 0 with ChatGPT image, then `tools/patch_track.py` (or `self` when the text appears mid-clip).
- **Move** a logo to the right panel: `patch_track.py` to remove, then `tools/logo_place.py` to place it tracked.
- **Add** a name or UI onto a blank sign, sticker or screen in a clip (no regeneration): 4-corner perspective warp fitted over time, and a matte that keeps hands on top `[ذوق عمر]` (AG1 R3, 2026-12-06). Details: `references/tools.md` § Tracked inserts.
- **Brand-identity PDF mockups usually hold a clean plate with the logo as a vector on top** `[تقني]` (AG1 Dec R9, 2026-12-20): extract the page image (`pymupdf` `extract_image`), generate from that blank plate with «no text, no logo» in the prompt, then composite the real SVG logo tracked to the surface. 6 Flow clips passed on the first take, 54 credits, and no Arabic calligraphy was ever shown to the model.
- **Big close-up where the logo already sits right:** don't swap it for the flat one. A flat, upright, evenly lit disc filling half the frame read as «مش واقعي خالص» next to the original's shine and light, worse than its −1.4° tilt (CLC R3 L01, reverted). Fix a small tilt only by turning the existing logo, or leave it.
- **Never freeze part of an AI clip on frame 0** (logo or background) to hide a problem `[ذوق عمر]` (CLC R4 S04, 2026-11-14): the Kling take wobbles (van ±2 px, ground warping), the frozen part doesn't, and the shot read as «كل حاجة بترقص». Omar took the untouched take, even with a tiny man far back. Fix with a tracked patch, a still, or a new take.
- **Flat UI only** (chat avatar): `tools/logo_replace.py ... rigid`.
- **Text added onto a phone screen** reads as pasted unless it follows the screen with an affine track (move + zoom, not translation only), is softened like the footage (~1 px blur at 720p), lit by the screen around it and given grain (`CLC R1 scripts\chat_edit.py`). Check a crop of each clip after.
- **Words on a card or paper held in the shot** are never a motion-graphics text layer on top (CLC R8, 2026-11-25: «الكلام على الورقة مش واقعي»): a handwritten marker PNG from Codex, baked into the source frames with `Multiply` and tracked from the first frame (`Clients\AG1\CLC\ريل 8\scripts\bake_names.py`, `track_cards.py`).

## قريب منها (stays in `01_workflow.md` §D)
- Typing / text on a phone screen (first + last frame, `Frames to Video`).
- Camera move across a real logo / sign from the client's 4K footage (no generated letters).
