"""matte.py - cuts out whoever passes in front of the 3D object (person, machine, car), one grey picture per frame: white = in front. Then front.py lays the object behind them.

    python -X utf8 matte.py CLIP.mp4 W/matte [--lite] [--box x0,y0,x1,y1] [--keep x,y]

BiRefNet (MIT licence, fine for client work) looks at every frame alone, so its edge jumps a little. Every frame then takes the weighted median of itself
and its 4 neighbours carried over by optical flow: a frame that disagrees is outvoted. Prints how far the edge still jumps, before and after.
--box  = only this part of the clip is looked at (smaller part = finer edge, and nothing outside it can be picked by mistake), pixels of the clip
--keep = a pixel on the thing that passes, first frame: parts that never touch it are dropped
--lite = smaller model. The same command again goes on where it stopped. Take the shared lock around it: it needs the card."""
import argparse, glob, os, pathlib, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np

ORT, MODELS = os.environ.get('ORT_CUDA', 'D:/AI/_tools/ort-cuda'), os.environ.get('BIREFNET', 'D:/AI/Models/Matting/BiRefNet-rembg')


def session(lite):
    d = glob.glob(ORT + '/nvidia/*/bin') + glob.glob(sys.prefix + '/Lib/site-packages/nvidia/*/bin'); sys.path.insert(0, ORT)        # both places are needed, or it falls back to the processor: 10 s a frame
    for x in d:
        os.add_dll_directory(x)
    os.environ['PATH'] = ';'.join(d) + ';' + os.environ['PATH']; import onnxruntime as ort
    o = ort.SessionOptions(); o.enable_mem_pattern = False; o.log_severity_level = 3; n = 'birefnet-general' + ('-lite' if lite else '')
    s = ort.InferenceSession(f'{MODELS}/{n}/{n}.onnx', o, providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])
    if s.get_providers()[0] != 'CUDAExecutionProvider':
        sys.exit('the card was not used (CUDA files missing): it would take 25 times longer')
    return s


def grey(im):
    return cv2.cvtColor(cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)


def warp(a, u):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(a, x + u[..., 0], y + u[..., 1], 1, borderMode=1)


def steady(job):
    "weighted median over 5 frames for the frames a..b-1; returns how far the edge jumps away from both neighbours, raw and steady, in % of the edge band"
    raw, out, clip, a, b, n = job; cv2.setNumThreads(1); D = cv2.DISOpticalFlow_create(1); fs = range(max(0, a - 2), min(n, b + 2)); R = {f: cv2.imread(f'{raw}/{f:04d}.png', 0).astype(np.float32) for f in fs}; G = {f: grey(cv2.imread(f'{clip}/{f:04d}.jpg')) for f in fs}; h, w = R[a].shape; O, J = {}, []
    for f in range(a, b):
        V, W = [R[f]], [np.full((h, w), 1.4, np.float32)]; near = {}
        for k in (f - 2, f - 1, f + 1, f + 2):
            if k in R:
                u = D.calc(G[f], G[k], None); e = cv2.blur(np.abs(warp(G[k].astype(np.float32), u) - G[f]), (7, 7)); near[k] = u
                V.append(warp(R[k], cv2.resize(u, (w, h)) * 2)); W.append(cv2.resize(np.exp(-e / 9.) / (1 + .35 * abs(k - f)), (w, h)) + 1e-4)
        V, W = np.stack(V), np.stack(W); o = np.argsort(V, 0); c = np.cumsum(np.take_along_axis(W, o, 0), 0); i = (c < .5 * c[-1]).sum(0); O[f] = np.take_along_axis(np.take_along_axis(V, o, 0), i[None], 0)[0]
        cv2.imwrite(f'{out}/{f:04d}.png', np.clip(O[f] + .5, 0, 255).astype(np.uint8)); R[f, 'u'] = near
    def jump(A, f):
        s = lambda m: cv2.resize(m, (w // 2, h // 2), interpolation=cv2.INTER_AREA); p, q, m = warp(s(A[f - 1]), R[f, 'u'][f - 1]), warp(s(A[f + 1]), R[f, 'u'][f + 1]), s(A[f]); e = np.maximum(0, np.maximum(m - np.maximum(p, q), np.minimum(p, q) - m)); band = cv2.dilate(((m > 20) & (m < 235)).astype(np.uint8), np.ones((9, 9))) > 0; return float(e[band].mean() / 2.55) if band.any() else 0.
    return [(f, jump(R, f), jump(O, f)) for f in range(a + 1, b - 1)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('clip'); ap.add_argument('out'); ap.add_argument('--fps', type=float, default=30); ap.add_argument('--lite', action='store_true'); ap.add_argument('--box'); ap.add_argument('--keep'); a = ap.parse_args()
    out = pathlib.Path(a.out).resolve(); raw, im = out / 'raw', out / 'clip'; raw.mkdir(parents=True, exist_ok=True); im.mkdir(exist_ok=True)
    if not (im / '0000.jpg').exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-i', a.clip, '-vf', f'fps={a.fps:g}', '-q:v', '2', '-start_number', '0', str(im / '%04d.jpg')], check=True)
    P = sorted(im.glob('*.jpg')); n = len(P); todo = [p for p in P if not (raw / (p.stem + '.png')).exists()]; t = time.time()
    if todo:
        s = session(a.lite); name = s.get_inputs()[0].name; H, W = cv2.imread(str(P[0])).shape[:2]; x0, y0, x1, y1 = map(int, a.box.split(',')) if a.box else (0, 0, W, H)
        for k, p in enumerate(todo):
            i = cv2.imread(str(p))[y0:y1, x0:x1, ::-1]; v = (cv2.resize(i, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 - (.485, .456, .406)) / (.229, .224, .225)
            y = np.squeeze(s.run(None, {name: v.transpose(2, 0, 1)[None].astype(np.float32)})[0]).astype(np.float32); y = 255 / (1 + np.exp(-y)); m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = np.clip(cv2.resize(y, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC), 0, 255)
            q = raw / (p.stem + '.part.png'); cv2.imwrite(str(q), m); os.replace(q, raw / (p.stem + '.png'))
            if k == 0:
                print(f'first frame {time.time() - t:.0f} s (loading)', flush=True); t = time.time()
        print(f'{len(todo)} cut out, {(time.time() - t) / max(1, len(todo) - 1):.2f} s a frame', flush=True)
    if a.keep:                                                                       # follow the piece under --keep from frame to frame
        x, y = map(int, a.keep.split(',')); last = None
        for p in P:
            f = str(raw / (p.stem + '.png')); m = cv2.imread(f, 0); c, l = cv2.connectedComponents((m > 60).astype(np.uint8)); ids = set(np.unique(l[max(0, y - 12):y + 12, max(0, x - 12):x + 12] if last is None else l[last])) - {0}; on = np.isin(l, list(ids)); last = on if on.any() else last; cv2.imwrite(f, m * (cv2.dilate(on.astype(np.uint8), np.ones((9, 9))) > 0))
    t = time.time(); c = np.linspace(0, n, max(2, min(9, n // 12 + 1))).astype(int); jobs = [(str(raw), str(out), str(im), int(p), int(q), n) for p, q in zip(c, c[1:])]
    with ProcessPoolExecutor(4) as x:
        J = [r for j in x.map(steady, jobs) for r in j]
    size = np.array([(cv2.resize(cv2.imread(str(out / (p.stem + '.png')), 0), (270, 480), interpolation=cv2.INTER_AREA) > 128).sum() for p in P], float) + 200; gone = [int(i) + 1 for i in np.where(abs(np.diff(size)) / size[:-1] > .05)[0]]
    if gone:                                                                         # edge jump does not see this: a whole piece (a bag, a machine, an arm) that is cut out in one frame and not in the next
        print('A WHOLE PART COMES OR GOES at frames', gone[:20], '-> run again with --box around that part into a second folder and give both to front.py')
    print(f'{n} frames in {out}, steadied in {time.time() - t:.0f} s | edge jump {np.mean([r[1] for r in J]):.2f}% -> {np.mean([r[2] for r in J]):.2f}% | look at frames', [r[0] for r in sorted(J, key=lambda r: -r[2])[:4]])


if __name__ == '__main__':
    main()
