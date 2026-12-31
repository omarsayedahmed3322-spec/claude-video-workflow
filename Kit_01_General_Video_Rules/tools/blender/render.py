"""render.py - render a Blender scene script from the command line: short turns under the shared lock, resumable, then encode or composite.

    python -I -X utf8 render.py SCENE.py OUTDIR 0-89 --preview                         # quarter size, 16 samples, MP4 beside the frames
    python -I -X utf8 render.py SCENE.py OUTDIR 0-89 --mp4 shot.mp4                    # full size
    python -I -X utf8 render.py SCENE.py OUTDIR 0-89 --alpha --over plate.mp4 --mp4 comp.mp4   # transparent, laid on a picture or clip
    python -I -X utf8 render.py SCENE.py OUTDIR 0-89 --alpha --mov layer.mov           # ProRes 4444 with alpha for AE / Premiere
    python -I -X utf8 render.py SCENE.py OUTDIR 0-29 --alpha --over a.mp4 --swap b.mp4 --mp4 cut.mp4   # the object wipes from clip a to clip b
    ... --save scene.blend   also writes the scene so it can be opened by hand.   Anything after `--` goes to the scene script.

The same command again renders only what is missing. After a change in the scene use a new OUTDIR (or delete the changed frames)."""
import argparse, ctypes, glob, os, pathlib, random, re, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
LOCK = os.environ.get('HEAVY_LOCK', 'D:/AI/_locks/heavy_lock.py')


def blender():
    c = [os.environ.get('BLENDER', '')] + sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender *\blender.exe'), key=lambda p: [int(n) for n in re.findall(r'\d+', p)], reverse=True)
    for p in c:
        if p and os.path.exists(p):
            return p
    sys.exit('Blender not found (set BLENDER=<path to blender.exe>)')


def parse(text):
    o = []
    for p in text.split(','):
        if '-' in p:
            a, _, b = p.partition('-'); b, _, s = b.partition(':'); o += range(int(a), int(b) + 1, int(s or 1))
        else:
            o.append(int(p))
    return sorted(set(o))


def free_commit_gb():
    "RAM + pagefile Windows can still promise. When it runs out Blender dies with 'Out of memory' even with a free card."
    class M(ctypes.Structure):
        _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('tp', 'ap', 'tc', 'ac', 'tv', 'av', 'x')]
    m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ac / 2 ** 30


def lock(verb, name, job=''):
    if os.path.exists(LOCK):
        subprocess.run([sys.executable, '-I', LOCK, verb, name] + ([job] if job else []), stdout=subprocess.DEVNULL, check=verb == 'acquire')


def ff(cmd):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + cmd, check=True)


def encode(a, out, want):
    "frames -> MP4, MP4 over a picture or clip, ProRes 4444 with alpha; runs inside the lock turn that finished the frames"
    if not (a.mp4 or a.mov):
        return
    if want != list(range(want[0], want[-1] + 1)):
        sys.exit('frames are not a full run, so no video was made')
    seq = ['-framerate', str(a.fps), '-start_number', str(want[0]), '-i', str(out / 'f%04d.png')]
    yuv = 'scale=out_color_matrix=bt709:out_range=tv'; tag = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    if a.mov:
        ff(seq + ['-vf', yuv + ',format=yuva444p10le', '-c:v', 'prores_ks', '-profile:v', '4444', '-alpha_bits', '16', '-vendor', 'apl0'] + tag + [a.mov])
    if a.mp4:
        nv = ['-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '16', '-b:v', '0'] + tag + ['-movflags', '+faststart', a.mp4]
        if a.over:
            from PIL import Image
            w, h = Image.open(out / f'f{want[0]:04d}.png').size; still = a.over.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
            fit = f'fps={a.fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=gbrp'; end = f'overlay=format=gbrp:shortest=1,{yuv},format=yuv420p[v]'
            src = (['-loop', '1', '-framerate', str(a.fps)] if still else []) + ['-i', a.over]
            if a.swap:                                                                # the cut hides under the frame that the object covers completely
                full = [i for i, f in enumerate(want) if Image.open(out / f'f{f:04d}.png').getchannel('A').getextrema()[0] >= 250]
                if not full:
                    sys.exit('--swap: no frame is completely covered, bring the object closer to the camera')
                c = full[len(full) // 2]; print(f'{len(full)} covered frames, the cut is on frame {want[c]}')
                src += (['-loop', '1', '-framerate', str(a.fps)] if a.swap.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) else []) + ['-i', a.swap]
                g = f'[0:v]{fit},trim=end_frame={c},setpts=PTS-STARTPTS[p];[1:v]{fit},trim=end_frame={len(want) - c},setpts=PTS-STARTPTS[q];[p][q]concat=n=2:v=1[b];[b][2:v]{end}'
            else:
                g = f'[0:v]{fit}[b];[b][1:v]{end}'
            ff(src + seq + ['-filter_complex', g, '-map', '[v]'] + nv)
        else:
            ff(seq + ['-vf', yuv + ',format=yuv420p'] + nv)
    for f in filter(None, (a.mp4, a.mov)):
        k = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().strip(',') or 0)
        print(f'{f}: {k} frames' + ('' if k == len(want) else f'  <- WRONG, should be {len(want)}'))


def main():
    argv = sys.argv[1:]; extra = []
    if '--' in argv:
        i = argv.index('--'); argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scene'); ap.add_argument('out'); ap.add_argument('frames')
    ap.add_argument('--scale', type=int, default=100); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--alpha', action='store_true'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--turn', type=int, default=300, help='seconds per turn of the shared lock, then the other sessions go first')
    ap.add_argument('--name', default='blender'); ap.add_argument('--denoiser', default='OPENIMAGEDENOISE', choices=['OPENIMAGEDENOISE', 'OPTIX']); ap.add_argument('--save')
    ap.add_argument('--mp4'); ap.add_argument('--mov'); ap.add_argument('--over'); ap.add_argument('--swap', help='second clip: the cut from --over to it hides behind the object')
    a = ap.parse_args(argv); out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True); want = parse(a.frames)
    if a.preview:
        a.scale, a.spp = 25, 16; a.mp4 = a.mp4 or str(out) + '_preview.mp4'
    if (a.mov or a.over) and not a.alpha:
        sys.exit('--mov and --over need --alpha')
    if a.mp4 and a.alpha and not a.over:
        sys.exit('an MP4 has no transparency: add --over <picture or clip>, or use --mov')
    exe = blender(); log = out / '_blender.log'; left = lambda: [f for f in want if not (out / f'f{f:04d}.png').exists()]
    todo = left(); print(f'{len(want)} frames, {len(want) - len(todo)} already there, {free_commit_gb():.1f} GB memory free', flush=True)
    if not todo and not (a.mp4 or a.mov):
        return
    fails = 0; spent = done = 0.
    while True:
        name = f'{a.name}-{random.randrange(10 ** 6)}'; lock('acquire', name, f'blender frames {todo[0]}-{todo[-1]}' if todo else 'encode'); t0 = time.time()
        try:
            while todo and time.time() - t0 < a.turn:
                t = time.time()
                cmd = [exe, '-b', '--factory-startup', '--python-exit-code', '3', '--python-expr', f'import sys;sys.path[:0]=[{str(HERE)!r},{str(pathlib.Path(a.scene).resolve().parent)!r}]', '-P', a.scene, '--',
                       str(out), ','.join(map(str, todo)), '--scale', str(a.scale), '--spp', str(a.spp), '--denoiser', a.denoiser, '--budget', f'{a.turn - (t - t0):.0f}']
                r = subprocess.run(cmd + (['--alpha'] if a.alpha else []) + (['--save', a.save] if a.save else []) + extra, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                text = r.stdout.decode('utf8', 'replace'); log.write_text(text, encoding='utf8'); a.save = None
                now = left(); got = len(todo) - len(now); todo = now; dt = time.time() - t; spent += dt; done += got; sec = [float(x) for x in re.findall(r'^FRAME \d+ ([\d.]+)', text, re.M)]
                print(f'{time.strftime("%H:%M:%S")} +{got} frames in {dt:.0f} s ({sum(sec) / len(sec) if sec else 0:.2f} s a frame), {len(todo)} left' + (f', about {len(todo) * spent / done / 60:.0f} min' if todo and done else ''), flush=True)
                if r.returncode == 3:
                    print('\n'.join(text.splitlines()[-25:])); sys.exit('the scene script has an error (above): fix it first, no retry')
                fails = 0 if got else fails + 1
                if todo and 'BUDGET' not in text:                                  # it died; nearly always memory taken by other programs, so wait and go on from the missing frame
                    why = sorted(set(re.findall(r'.*(?:[Oo]ut of|returns null|Error).*', text)))[:2]; print('  stopped early:', (' | '.join(why))[:240] or f'exit {r.returncode}', f'- {free_commit_gb():.1f} GB memory free', flush=True)
                    if fails == 6:
                        sys.exit(f'gave up after 6 tries without a frame, see {log}')
                    time.sleep(15)
            if not todo:
                print(f'ALL {len(want)} FRAMES in {out}' + (f', {spent / 60:.1f} min of render' if done else ''), flush=True); encode(a, out, want); return
        finally:
            lock('release', name)


if __name__ == '__main__':
    main()
