"""front.py - lays the rendered object BEHIND whoever passes in front of it, and mixes shadows the way light does.

    python -X utf8 front.py CLIP.mp4 FRAMES_DIR 0-149 OUT.mp4 [--matte W/matte] [--matte W/matte_machine] [--fps 30]

FRAMES_DIR = transparent frames of render.py --alpha. --matte = folder(s) of matte.py: with more than one, the strongest wins in every pixel.
--matte W/matte_left@0-62 = this one only counts in those frames (matte.py names the frames where it stops being sure)
Two things a plain overlay gets wrong, fixed here:
- it mixes in screen values, so a shadow that keeps 40% of the light comes out much too dark. Here it is mixed in light values
- the soft edge of the person still holds the colour of the old background (a pale line around a dark shirt). Here that part is replaced by the object behind it"""
import argparse, pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('clip'); ap.add_argument('layer'); ap.add_argument('frames'); ap.add_argument('out'); ap.add_argument('--matte', action='append', default=[]); ap.add_argument('--fps', type=float, default=30); a = ap.parse_args()
A, B = map(int, a.frames.split('-')); L = pathlib.Path(a.layer); h, w = cv2.imread(str(L / f'f{A:04d}.png'), -1).shape[:2]; x = np.arange(256, dtype=np.float32) / 255
DEC = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32); cv2.setNumThreads(1)


def enc(v):
    v = np.clip(v, 0, 1); return (np.where(v <= .0031308, v * 12.92, 1.055 * np.power(np.maximum(v, 1e-8), 1 / 2.4) - .055) * 255 + .5).astype(np.uint8)


def one(job):
    f, p = job; r = cv2.imread(str(L / f'f{f:04d}.png'), -1); la = r[..., 3:].astype(np.float32) / 255; P = DEC[p]; m = None
    if a.matte:
        for k in a.matte:
            k, _, span = k.partition('@'); lo, hi = map(int, span.split('-')) if span else (0, 10 ** 9)
            if not lo <= f <= hi:
                continue
            q = cv2.imread(f'{k}/{f:04d}.png', 0)
            if q is None:
                raise SystemExit(f'no matte for frame {f} in {k}')
            q = q if q.shape == (h, w) else cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); m = q if m is None else np.maximum(m, q)
        m = np.zeros((h, w), np.uint8) if m is None else m; m = m.astype(np.float32) / 255; k3 = np.ones((3, 3), np.uint8); out, inn = cv2.dilate(m, k3) <= .02, cv2.erode(m, k3) >= .98; soft = ~out & ~inn; bg, fg = P.copy(), P.copy()
        for side, c in ((bg, out), (fg, inn)):                              # clean colour on each side of the soft edge = the closest clean pixels, from outside and from inside
            c = c.astype(np.float32)[..., None]
            for s in (91, 31, 11):
                wt = cv2.blur(c, (s, s)); v = cv2.blur(P * c, (s, s)) / np.maximum(wt, 1e-6)[..., None]; g = soft & (wt > .03); side[g] = v[g]
        d = fg - bg; q = (d * d).sum(-1); real = np.clip(((P - bg) * d).sum(-1) / np.maximum(q, 1e-6), 0, 1); sure = np.clip((np.sqrt(q) - .06) / .15, 0, 1) * soft      # how much of the person this pixel really holds, read from its colour. The matte alone is a little off there and leaves a dark broken line
        m = m + (np.clip(real, m - .5, m + .5) - m) * sure; m = np.where(soft, cv2.GaussianBlur(m, (3, 3), 0), m)[..., None]; t = np.clip((m - .8) / .2, 0, 1)
        light = m * (fg + (P - fg) * t) + (1 - m) * DEC[r[..., :3]]                     # edge = clean colour of the person mixed with the object, never the old background
    else:
        light = DEC[r[..., :3]]
    return enc(P * (1 - la) + la * light).tobytes()


src = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.clip, '-vf', f'fps={a.fps:g},trim=start_frame={A}:end_frame={B + 1},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
dst = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', f'{a.fps:g}', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '16', '-b:v', '0', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
n = 0
with ThreadPoolExecutor(6) as pool:
    while n <= B - A:
        jobs = []
        while len(jobs) < 12 and n + len(jobs) <= B - A:
            b = src.stdout.read(w * h * 3)
            if len(b) < w * h * 3:
                break
            jobs.append((A + n + len(jobs), np.frombuffer(b, np.uint8).reshape(h, w, 3)))
        if not jobs:
            break
        for o in pool.map(one, jobs):
            dst.stdin.write(o)
        n += len(jobs)
dst.stdin.close(); bad = dst.wait(); src.kill(); print(f'{n} frames -> {a.out}' + ('' if n == B - A + 1 and not bad else f'  <- WRONG, should be {B - A + 1}'))
