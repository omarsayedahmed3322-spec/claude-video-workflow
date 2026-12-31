"""track_camera.py - finds how the real camera moved in a clip (phone, handheld, gimbal), so a 3D object can stand in it. No window needed.

    python -X utf8 track_camera.py CLIP.mp4 WORK/cam.json [--height 1.5] [--focal 26]

--height = metres from the floor to the camera (sets the real scale; light_match.py tells you how tall a person in the clip comes out, so you can correct it), --focal = lens in 35 mm terms (phone main camera 24-26, it is refined anyway).
Then in the scene:  tracked(W / 'cam.json')  instead of camera(...).  The floor of the clip becomes z=0; the first camera stands over (0, 0) and looks to +y.
Cut the clip first to the exact part used in the reel, and lay the render over that same cut file.
Good clip: the camera walks or slides (turning on the spot gives no depth), things with detail in view, no zoom, no cut, little blur.
OpenCV follows the points (seconds), Blender's own solver finds the camera. Points on people and cars that move are thrown out by their error;
when they fill a big part of the picture give --matte W/matte (from matte.py). --floor x0,y0,x1,y1 = where only floor is seen, when it says WRONG FLOOR."""
import json, math, os, pathlib, re, sys

if not os.environ.get('TRACK_CAMERA'):                                              # first run, plain Python: points, then Blender on this same file
    import argparse, subprocess
    import cv2, numpy as np
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from render import blender
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('clip'); ap.add_argument('out')
    ap.add_argument('--height', type=float, default=1.5)
    ap.add_argument('--focal', type=float, default=26); ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--floor', help='x0,y0,x1,y1 in pixels of the clip: a box where only floor is seen'); ap.add_argument('--matte', help='folder of matte.py pictures: points on whoever moves are left out'); a = ap.parse_args()
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation', '-of', 'json', a.clip], capture_output=True, text=True, check=True).stdout)['streams'][0]
    W, H = pr['width'], pr['height']; rot = next((d['rotation'] for d in pr.get('side_data_list', []) if 'rotation' in d), 0)
    if abs(int(rot)) % 180 == 90:
        W, H = H, W
    k = min(1, 1280 / max(W, H)); w, h = round(W * k / 2) * 2, round(H * k / 2) * 2
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.clip, '-vf', f'fps={a.fps:g},scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    M = sorted(p for p in pathlib.Path(a.matte).iterdir() if p.suffix == '.png' and p.stem.isdigit()) if a.matte else []
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w); n = len(F); lk = dict(winSize=(25, 25), maxLevel=4, criteria=(3, 40, .005)); gap = max(h, w) / 34

    def points(even):
        "even = every part of the picture gives its own points, or a busy wall takes them all and the plain floor gets none. Not even = the strongest points of the whole picture"
        live, done = [], []
        for f in range(n):
            if f and live:
                p = np.float32([t[-1][1:] for t in live]).reshape(-1, 1, 2); q, ok, _ = cv2.calcOpticalFlowPyrLK(F[f - 1], F[f], p, None, **lk); r, ok2, _ = cv2.calcOpticalFlowPyrLK(F[f], F[f - 1], q, None, **lk)
                good = (ok[:, 0] & ok2[:, 0]).astype(bool) & (np.linalg.norm(p - r, axis=2)[:, 0] < .4) & (q[:, 0] > 8).all(1) & (q[:, 0, 0] < w - 8) & (q[:, 0, 1] < h - 8); keep = []       # there and back again must land on the same spot
                for t, g, c in zip(live, good, q[:, 0]):
                    (keep.append(t), t.append((f, float(c[0]), float(c[1])))) if g else done.append(t)
                live = keep
            if f % 5 == 0 and f < n - 8:
                mask = np.full((h, w), 255, np.uint8)
                for t in live:
                    cv2.circle(mask, (int(t[-1][1]), int(t[-1][2])), int(gap), 0, -1)
                if M:
                    m = cv2.imread(str(M[min(round(f * len(M) / n), len(M) - 1)]), 0); mask[cv2.dilate(cv2.resize(m, (w, h)), np.ones((15, 15), np.uint8)) > 25] = 0
                for y0, x0, ch, cw, most, q in ([(y, x, h // 6 + 1, w // 4 + 1, 18, .03) for y in range(0, h, h // 6 + 1) for x in range(0, w, w // 4 + 1)] if even else [(0, 0, h, w, 400, .008)]):
                    cell = np.s_[y0:y0 + ch, x0:x0 + cw]; new = cv2.goodFeaturesToTrack(F[f][cell], most, q, gap, mask=mask[cell], blockSize=9)
                    live += [[(f, float(x) + x0, float(y) + y0)] for x, y in (new[:, 0] if new is not None else [])]
        return sorted((t for t in done + live if len(t) >= 12), key=len, reverse=True)[:450]

    out = pathlib.Path(a.out).resolve(); out.parent.mkdir(parents=True, exist_ok=True); pts = out.with_suffix('.points'); still = out.with_suffix('.jpg'); cv2.imwrite(str(still), F[0])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.clip, '-vf', f'scale=60:-2:flags=area', '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; C = np.frombuffer(raw, np.uint8).reshape(-1, 60, 3)
    tone = lambda part: '#%02x%02x%02x' % tuple(int(v) for v in np.median(part.reshape(-1, 3), 0)); q = len(C) // 6                  # light of the place: what is above and what is below
    for even in (False, True):                                                           # the strongest points first; if that takes a wall for the floor or finds no camera, points spread evenly
        T = points(even)
        if len(T) < 30:
            t, bad = f'TRACK only {len(T)} points could be followed: too blurred, too plain or too short', True; continue
        json.dump({'n': n, 'w': w, 'h': h, 'full': [W, H], 'fps': a.fps, 'height': a.height, 'focal': a.focal, 'floor': [float(v) * w / W for v in a.floor.split(',')] if a.floor else None, 'T': T, 'sky': tone(C[:q]), 'ground': tone(C[-q:])}, open(pts, 'w'))
        r = subprocess.run([blender(), '-b', '--factory-startup', '--python-exit-code', '3', '-P', str(pathlib.Path(__file__).resolve()), '--', str(pts), str(still), str(out)], capture_output=True, env={**os.environ, 'TRACK_CAMERA': '1'})
        t = r.stdout.decode('utf8', 'replace') + r.stderr.decode('utf8', 'replace')
        bad = r.returncode or 'WRONG FLOOR' in t or not re.search(r'error 0\.\d', t)
        if not bad:
            break
    print('\n'.join(x[6:] for x in t.splitlines() if x.startswith('TRACK ')) or t[-1500:]); pts.unlink(missing_ok=True); still.unlink(); sys.exit(3 if bad else 0)

import bpy, numpy as np
from mathutils import Matrix, Vector
pts, still, out = sys.argv[sys.argv.index('--') + 1:]; d = json.load(open(pts)); n, w, h = d['n'], d['w'], d['h']; say = lambda *x: print('TRACK', *x, flush=True)
clip = bpy.data.movieclips.load(still); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, n; tr = clip.tracking; st = tr.settings; cam = tr.camera
cam.sensor_width = 36; cam.units = 'PIXELS'; cam.focal_length_pixels = d['focal'] / 43.27 * math.hypot(w, h); cam.principal_point_pixels = (w / 2, h / 2)      # 35 mm terms go by the diagonal
for i, t in enumerate(d['T']):
    k = tr.tracks.new(name=f'p{i}', frame=t[0][0] + 1)
    for f, x, y in t:
        k.markers.insert_frame(f + 1, co=((x + .5) / w, 1 - (y + .5) / h))
    k.markers.insert_frame(t[-1][0] + 2, co=(t[-1][1] / w, 1 - t[-1][2] / h)).mute = True
win = bpy.context.window_manager.windows[0]; area = win.screen.areas[0]; area.type = 'CLIP_EDITOR'; sp = area.spaces.active; sp.clip = clip; sp.mode = 'TRACKING'; reg = next(r for r in area.regions if r.type == 'WINDOW')


def solve(refine):
    st.refine_intrinsics_focal_length = refine
    with bpy.context.temp_override(window=win, area=area, region=reg, space_data=sp):
        bpy.ops.clip.solve_camera()
    return tr.reconstruction


def drop(limit):
    bad = [t for t in tr.tracks if not t.has_bundle or t.average_error > limit]
    if len(tr.tracks) - len(bad) < 24:
        return
    with bpy.context.temp_override(window=win, area=area, region=reg, space_data=sp):
        for t in tr.tracks:
            t.select = t in bad
        if bad:
            bpy.ops.clip.delete_track()


best = None                                                                          # the two frames the solver starts from decide everything: try a few pairs, keep the lowest error
ob = tr.objects[0]; st.use_keyframe_selection = False
for a, b in ((.0, .35), (.1, .6), (.3, .8), (.0, .95)):
    ob.keyframe_a, ob.keyframe_b = 1 + int(a * (n - 1)), 1 + int(b * (n - 1)); rec = solve(False)
    if rec.is_valid and len(rec.cameras) > n * .9 and (best is None or rec.average_error < best[0]):
        best = (rec.average_error, ob.keyframe_a, ob.keyframe_b)
if not best:
    say('FAILED: no camera found. Try a shorter part, or one where the camera really moves sideways'); sys.exit(3)
ob.keyframe_a, ob.keyframe_b = best[1:]; solve(False)
for limit in (4., 2., 1.2):
    drop(limit); rec = solve(True)
if not rec.is_valid or len(rec.cameras) < n * .9:
    say(f'FAILED: solved {len(rec.cameras)} of {n} frames. Try a shorter part, or one where the camera really moves sideways'); sys.exit(3)
M = {c.frame: Matrix(c.matrix) for c in rec.cameras}; P = np.array([t.bundle[:] for t in tr.tracks if t.has_bundle]); on = np.ones(len(P), bool)
if d['floor']:                                                                       # points that were first seen inside the --floor box
    b = d['floor']; at = [d['T'][int(t.name[1:])][0] for t in tr.tracks if t.has_bundle]; on = np.array([b[0] <= x <= b[2] and b[1] <= y <= b[3] for _, x, y in at])
    if on.sum() < 6:
        say(f'FAILED: only {on.sum()} points inside --floor, give a bigger box'); sys.exit(3)
Q = P[on]; first = M[min(M)]
up0 = np.array((first.to_3x3() @ Vector((0, 1, 0)))[:]); eye = np.array(first.translation[:]); rng = np.random.default_rng(1); top = (0, None, None); size = np.median(np.linalg.norm(P - eye, axis=1))
for _ in range(4000):                                                                # floor = the plane under the camera that holds the most points
    a, b, c = Q[rng.choice(len(Q), 3, replace=False)]; nn = np.cross(b - a, c - a); L = np.linalg.norm(nn)
    if L < 1e-9:
        continue
    nn /= L; nn = nn if nn @ up0 > 0 else -nn
    if nn @ up0 < .5 or (eye - a) @ nn <= .1 * size:
        continue
    k = int((abs((Q - a) @ nn) < .012 * size).sum())
    if k > top[0]:
        top = (k, tuple(nn), tuple(a))
if top[1] is None:
    say('FAILED: no floor found among the points'); sys.exit(3)
nn = Vector(top[1]); dist = (Vector(eye) - Vector(top[2])).dot(nn); s = d['height'] / dist; look = first.to_3x3() @ Vector((0, 0, -1)); y = (look - nn * look.dot(nn)).normalized(); x = y.cross(nn); foot = Vector(eye) - nn * dist
A = Matrix.Scale(s, 4) @ Matrix((x, y, nn)).to_4x4() @ Matrix.Translation(-foot); fr = []
for f in range(1, n + 1):
    l, q, _ = (A @ M.get(f, M[min(M, key=lambda q: abs(q - f))])).decompose(); fr.append([*l, *q])
low = sum((A @ Vector(p)).z < -.08 * d['height'] for p in P) / len(P)
if low > .04:                                                                        # nothing real lies under the floor: a wall was taken for the floor, and the small error in pixels does not show it
    say(f'WRONG FLOOR: {100 * low:.0f}% of the points lie under it. Run again with --floor x0,y0,x1,y1 = a box of the first frames where only floor is seen')
lens = cam.focal_length_pixels / math.hypot(w, h) * 43.27
json.dump({'fps': d['fps'], 'w': d['full'][0], 'h': d['full'][1], 'focal_px': cam.focal_length_pixels * d['full'][1] / h, 'error_px': rec.average_error, 'sky': d['sky'], 'ground': d['ground'], 'frames': fr, 'points': [list((A @ Vector(p))[:]) for p in P]}, open(out, 'w'))
say(f'{n} frames, {len(M)} solved from {len(P)} points, error {rec.average_error:.2f} px at {w}x{h} (under 1 is good), lens {lens:.0f} mm, floor from {top[0]} points -> {out}')
