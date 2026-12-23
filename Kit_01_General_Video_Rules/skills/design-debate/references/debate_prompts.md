# برومبتات الديبيت مع نيون

> البرومبت بالإنجليزي، وبين `<>` اللي بيتملي. كل جولة ملف `<name>.md` في فولدر الشغل، و`neon.sh` بيحط قبله `role.md` و`taste.md` لوحده.
> الأمر: `bash scripts/neon.sh <work-folder> r1x history.jpg real.jpg grid_now.jpg ref.jpg` في الخلفية. المسارين بتوع نفس الجولة يتبعتوا مع بعض.

## الصور اللي بتتبعت مع كل جولة
- **`history.jpg`:** المرجع وكل النسخ اللي اتسلّمت بأرقام، عشان يشوف اللي اترفض.
- **`real.jpg`:** اللقطات الحقيقية اللي عندنا، وتحت كل واحدة اسمها.
- **`grid_now.jpg`:** الجريد الحالي. **`approved.jpg`:** بوستات العميل المقبولة. **`ref.jpg`:** المرجع كبير.

## `role.md`
```
You are the second artist on this post. I am the art director: I weigh your view, then decide. Judge only through this client's taste file below and the pixels you see. Be blunt and specific, give numbers I can type (px, %, hex), and do not praise.
```

## `taste.md`
```
CLIENT TASTE FILE (<client>). Notes are the designer's own log of every design round with this client. "سينيور" = <senior designer>. "عميل" = the client.
JUDGING SCALE, use it for every image, yes or no with the pixel evidence:
 T1 <one line the client really said, with its measured number>
 ... T8-T10
=== COMPANY LEVEL TASTE ===      <company file, design parts>
=== DESIGN HISTORY OF THE ACCOUNT ===      <client design file>
=== THIS DESIGN, ALL FEEDBACK ROUNDS ===      <every note, version by version>
```

## السياق المشترك (أول كل جولة)
```
CONTEXT (shared by all rounds)
Client: <who, city, what they sell>. One static <post/story> <1080x1350>. Layout, text, cards, gradients are built in HTML/CSS. Photographs come from our real footage, or from <allowed generator>.
EXACT COPY (word for word, nothing added, nothing removed):
<copy>
WHERE WE ARE (<date>). <N> rounds were delivered. Today's note, translated: "<quote>". So these routes are open: ROUTE 1 <...>; ROUTE 2 <...>; ROUTE 3 <...>.
FEEDBACK HISTORY (numbers match history.jpg): 1 <version: what was refused, what was loved> ...
HARD RULES
- <type, colours, headline line, safe zone, readable at grid size>
- Nothing that looks AI. No fake people presented as the team. No fake room presented as the real one. Relighting a real frame is fine.
- Do not repeat pictures already on the live grid.
FILES: <what each picture is>
Look at the images before answering. Refer to frames by name. Plain simple English, short lines, no marketing talk.
```

## جولة 1: عصف أول، مسارين
```
ROUND 1 of 5, BRAINSTORM, LANE X = <whole new concept, or one single image>. Quantity first, no filtering, no safe repeats of the delivered versions.
Give 18 ideas, X1-X18, at least 6 built on a REAL frame that you name. Push different mechanisms: point of view, light, a threshold, one hero object, type inside the scene, scale, sequence, framing, invitation, time, blurred against sharp.
Each idea, max 45 words: name; what the eye sees in the first second; how the copy is carried; source of the image (real frame / generator / code); the biggest risk.
End with your three favourites, one line why, and one thing in the brief you think we are all getting wrong.
```
```
ROUND 1 of 5, BRAINSTORM, LANE Y = keep the approved parts <list>, solve only <the element that failed>. 18 ideas, Y1-Y18, from different families: a real place, an object, a trace of people, changing the system (sizes, order, merging, removing it), light, brand, type, an honest tease.
Each idea, max 45 words: name; what it shows; why it says <meaning> in one second; why it does NOT say <the bad reading>; source; the biggest risk.
End with your three favourites, and say plainly why the last version failed as design, in three points.
```

**قبل ما تقرا الرد:** اكتب في `mine.md` من 10 لـ 14 فكرة منك بأرقام `C1..`، في كل واحدة اللي العين بتشوفه الأول.

## جولة 2: هجوم متبادل + أفكار جديدة
```
<paste X, Y and C lists>
ROUND 2 of 5, LANE A = CROSS ATTACK. My objections to your ideas; answer each with "agree" or a real counter-argument, one or two lines: O1 <...> O2 <...>
Now attack my C list the same way: score each 1-10 for (stops the scroll / honest / the client says yes), one line on the fatal flaw, one line on how to save it.
Then give 8 COMBINATIONS that take a part from one idea and a part from another, K1-K8, max 45 words each, and say which two you would show the client tomorrow.
```
```
ROUND 2 of 5, LANE B = NEW IDEAS ONLY. Do not repeat or lightly rename anything above. Use these forced lenses, two ideas each, N1-N16: cropping / light only / repetition and rhythm / the number in the copy / depth / the card system turned inside out / human presence without people we must explain / what would a luxury hotel, a museum or an architecture magazine do with this copy.
End with your three strongest and why each beats <the best delivered version>.
```

## جولة 3: دمج وتصفية (بعد ما المسودات تتبني)
```
ROUND 3 of 5, MERGE AND FILTER. We have <N> ideas. I built <n> quick code roughs from our own pictures so we judge with eyes, not words: <files>. Props are flat placeholders; judge the idea and the composition.
What I see: <one honest line per rough, including the weak point of my own favourite>
My proposal: finalists <...>; reserve <...>; drop the rest.
 1. Score each from 1 to 10 on: understood in one second / warm and appealing / answers today's note / honest / sequel to the reference / survives the grid thumbnail / low risk of looking AI / effort.
 2. Attack my proposal. Is there any combination of parts that beats my finalists? Describe it exactly or say no.
 3. For each finalist: the single weakest point as you see it, and the exact fix.
 4. Final list: two finalists plus one reserve, in order, one line why. No diplomacy.
```

## جولة 4: التفاصيل وشجرة التنفيذ، مسارين
```
ROUND 4 of 5, FINAL DETAILS. I took your fixes and rebuilt the roughs: <file>. <one line per option, what changed, what I kept against your advice and why>
For each option: (1) exact layout numbers at <1080x1350>; (2) crop intent for every photo: what must be inside, what must be out, where the eye lands first, second, third; (3) light and colour with numeric hints; (4) one small touch that makes it feel designed and not a template, without adding copy, boxes or objects; (5) AI work needed, with the full prompt in plain English, change-only-this style, and how to check that nothing else moved; (6) EXECUTION TREE as an indented tree: root goal, branches (image, layout, checks, delivery), leaves are single actions with a pass/fail test and an "if it fails do this"; (7) the three things most likely to make the client say no, and the pre-emptive fix.
```

## جولة 5: المراجعة بأربع أشخاص
```
ROUND 5 of 5, FINAL REVIEW. <options and file>
Decisions I already took, tell me if any is wrong: a <...> b <...>
Review as four people, five short lines each, blunt: <ACCOUNT LEAD who refused the last one>, <SENIOR DESIGNER>, <REAL AUDIENCE scrolling on a phone>, and a PRODUCTION CHECKER (rules, copy, grid, honesty).
 1. Final ranking with a score out of 100 and the probability that the client says yes at first sight.
 2. For each: must-fix before showing (max 3) and nice-to-have (max 2).
 3. How many options to show and which; too many looks unsure.
 4. One last blind spot that both of us missed.
```

## مراجعة خطوة أثناء التنفيذ
```
=== STEP <n> REVIEW ===
Image 1 = <...>. Image 2 = the client's own posts. Image 3 = the live grid.
Done from your last review: <...>. Not taken, by my decision: <what and why>. Closed by the client, do not reopen: <...>
 1. T1 to T10, pass or fail with evidence, one line each. Fail only what this client would really send back.
 2. The 3 changes with the biggest visible gain, with numbers. If it is ready, say ready and stop.
 3. Anything that looks AI, pasted, cut badly or physically wrong: hands, small print, blur edges.
 4. First impression in one second on the grid at 300 px wide.
```

## دروس من البرومبتات
- **السلّم بأرقامه وبكلام العميل أنفع من «نقد كفنان»:** الرد بقى بنود بنعم ولأ بدل اقتراحات عامة.
- **«ready and stop»** بتوقف سيل الملاحظات. من غيرها دايمًا هيلاقي حاجة.
- **«Fail only what this client would really send back»** بتقلل الملاحظات الصغيرة.
- **سؤال «إيه اللي إحنا الاتنين مفوّتينه»** طلّع أوضة حقيقية كنا ناسيينها. اتجرّبت ووقعت، بس كان لازم تتشاف.
