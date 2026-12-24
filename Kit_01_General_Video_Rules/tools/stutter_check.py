#!/usr/bin/env python3
"""Find repeated / skipped frames in a finished video (a frame held every other frame looks like stutter in pans).

python -I -X utf8 stutter_check.py VIDEO [--parts 6]

Compares even and odd frame differences in the left and right half of the picture. A window is reported only when
one parity is almost still while the other moves. One lone hit on a scene change is normal; a run of hits is a fault.
Exit 2 when a run of 3 or more neighbouring hits is found. Needs cv2 and numpy.
"""
import argparse, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np


def part(job):
    path, k, n = job
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    a, b = total * k // n, total * (k + 1) // n
    start = max(a - 1, 0)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    prev, out = None, []
    for i in range(start, b):
        ok, x = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(x, None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.int16)
        if prev is not None:
            d, w = np.abs(g - prev), g.shape[1]
            out.append((i, d[:, :w // 2].mean(), d[:, w // 2:].mean()))
        prev = g
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--parts", type=int, default=6)
    o = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    fps = cv2.VideoCapture(o.video).get(cv2.CAP_PROP_FPS) or 30
    with ProcessPoolExecutor(o.parts) as ex:
        rows = np.array(sum(ex.map(part, [(o.video, k, o.parts) for k in range(o.parts)]), []))
    if len(rows) < 20:
        print("video too short or unreadable"); return 1
    bad = False
    for col, side in ((1, "left"), (2, "right")):
        v, hits = rows[:, col], []
        for i in range(8, len(v) - 8, 4):
            w = v[i - 8:i + 8]
            lo, hi = sorted((float(np.median(w[::2])), float(np.median(w[1::2]))))
            if hi > 1.2 and lo < .35 * hi:
                hits.append(rows[i, 0] / fps)
        runs = []
        for t in hits:
            if runs and t - runs[-1][-1] <= 8.5 / fps:
                runs[-1].append(t)
            else:
                runs.append([t])
        for r in runs:
            fault = len(r) >= 3
            bad |= fault
            print("%s | %s | %.2f-%.2f s | %d hits" % ("STUTTER" if fault else "single (scene change?)", side, r[0], r[-1], len(r)))
    print("frames checked: %d | %s" % (len(rows), "FAULT" if bad else "clean"))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
