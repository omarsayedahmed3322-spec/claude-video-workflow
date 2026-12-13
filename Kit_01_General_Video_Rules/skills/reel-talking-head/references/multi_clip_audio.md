# Multi-clip reel audio (CLA R17, 11 Dec 2026)

- **Per-clip speech leveling for a multi-clip reel** `[تقني]` (CLA R17 v2A3, 2026-12-11): aim −19 LUFS after the limiter (limiter −7.4, max +8 dB per clip). At −17 the limiter squashed the laughs by 14 dB. The spread dropped from 9.4 to 1.9 LU. Lifting quiet clips raised the room noise (−30.6 dBFS), so check it by ear. When only the order changes, pin each clip's gain from the previous version so the mix doesn't drift.
- **Cutting the music to a new reel length** `[تقني]` (CLA R17 v2A7): cut on whole bars with a 30 ms crossfade and end on the song's real ending. Check the detected tempo against that ending (R17: 103.4 was wrong, 105 was right).
