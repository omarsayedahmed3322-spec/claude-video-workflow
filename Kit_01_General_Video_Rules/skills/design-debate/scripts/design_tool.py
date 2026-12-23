"""Render, measure and preview a static design built in HTML. Nothing is written next to the source.

python -I -X utf8 design_tool.py render  post.html OUT_DIR --ids a b --name CLA_Post01_V5 [--size 1080x1350]
python -I -X utf8 design_tool.py check   post.html --ids a b --copy copy.txt [--safe 86,135,994,1215] [--headline-y 1036] [--ref live_post.png]
python -I -X utf8 design_tool.py grid    out.jpg new.png neighbour1.png neighbour2.png [...]     (3 per row, 3:4 crop like the live grid)
python -I -X utf8 design_tool.py zoom    out.jpg design.png x,y,w,h [x,y,w,h ...]               (hands, small text, cut edges)
python -I -X utf8 design_tool.py diff    new.png old.png [x0,y0,x1,y1]                          (what moved outside the area you meant to change)

The page shows one version at a time: <section id="a"> ... picked by the #a in the address.
check renders every version twice, with and without its text, so the text area and the real contrast behind it are measured, not guessed.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import numpy as np
from PIL import Image
EDGE = [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Google\Chrome\Application\chrome.exe']
HIDE = '<style>*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}</style>'
def shot(html, vid, out, size, hide=False):
    exe = next((e for e in EDGE if os.path.exists(e)), None) or sys.exit('no Edge or Chrome found')
    tmp = tempfile.mkdtemp(); src = os.path.abspath(html); page = os.path.join(tmp, 'p.html')
    t = open(src, encoding='utf-8').read(); base = 'file:///' + os.path.dirname(src).replace('\\', '/') + '/'
    head = f'<base href="{base}">' + (HIDE if hide else ''); m = re.search(r'<head[^>]*>|<html[^>]*>', t, re.I)
    t = t[:m.end()] + head + t[m.end():] if m else head + t
    if hide: t += HIDE
    open(page, 'w', encoding='utf-8').write(t)
    try:
        subprocess.run([exe, '--headless=new', '--disable-gpu', f'--user-data-dir={tmp}/u', f'--window-size={size[0]},{size[1]}', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--virtual-time-budget=4000', f'--screenshot={os.path.abspath(out)}', 'file:///' + page.replace('\\', '/') + '#' + vid], capture_output=True, timeout=60)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    if not os.path.exists(out): sys.exit(f'render failed: {vid}')
    if Image.open(out).size != tuple(size): sys.exit(f'{out}: size {Image.open(out).size}, wanted {size}')
    return out
class Text(HTMLParser):
    VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source'}
    def __init__(s, vid): super().__init__(); s.vid, s.d, s.out, s.skip = vid, 0, [], 0
    def handle_starttag(s, t, a):
        if t in s.VOID: return
        if s.d or dict(a).get('id') == s.vid: s.d += 1
        if t in ('style', 'script'): s.skip += 1
    def handle_endtag(s, t):
        if t in s.VOID: return
        if s.d: s.d -= 1
        if t in ('style', 'script'): s.skip -= 1
    def handle_data(s, x):
        if s.d and not s.skip and x.strip(): s.out.append(' '.join(x.split()))
def lum(a):
    c = a / 255.; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4); return c @ np.array([.2126, .7152, .0722])
def runs(v, gap):
    i = np.flatnonzero(v); return [] if not len(i) else [(int(g[0]), int(g[-1])) for g in np.split(i, np.flatnonzero(np.diff(i) > gap) + 1)]
def rgb(p, size=None):
    im = Image.open(p).convert('RGB'); return np.asarray(im.resize(size, Image.LANCZOS) if size and im.size != tuple(size) else im).astype(np.float32)
def bands(a):
    h = a.shape[0]; return [int(np.median(a[int(h * t):int(h * (t + .05))].mean(2))) for t in (.02, .15, .30, .45, .60, .65, .70, .75, .80, .90, .95)]
def check(o):
    size = o.size; tmp = tempfile.mkdtemp(); bad = 0; x0, y0, x1, y1 = o.safe
    try:
        with ThreadPoolExecutor(4) as ex:
            jobs = {(v, h): ex.submit(shot, o.html, v, f'{tmp}/{v}{int(h)}.png', size, h) for v in o.ids for h in (False, True)}
            f = {k: j.result() for k, j in jobs.items()}
        want = re.sub(r'\s+', '', open(o.copy, encoding='utf-8-sig').read()) if o.copy else None
        for v in o.ids:
            a, b = rgb(f[v, False]), rgb(f[v, True]); m = abs(a - b).max(2) > 60; print(f'== {v}  {size[0]}x{size[1]}')
            p = Text(v); p.feed(open(o.html, encoding='utf-8').read()); got = re.sub(r'\s+', '', ''.join(p.out))
            if want is not None:
                ok = got == want; bad += not ok; print('  copy', 'EXACT' if ok else 'DIFFERENT', '|', ' / '.join(p.out))
            if not m.any(): print('  no text found'); bad += 1; continue
            xs, ys = np.flatnonzero(m.any(0)), np.flatnonzero(m.any(1)); ok = xs[0] >= x0 and xs[-1] <= x1 and ys[0] >= y0 and ys[-1] <= y1; bad += not ok
            print(f'  text area x {xs[0]}-{xs[-1]}  y {ys[0]}-{ys[-1]}  safe zone', 'OK' if ok else 'OUT'); big = 0, 0
            for s, e in runs(m.sum(1) > 1, 2):
                if e - s < 6: continue
                z = m[s:e + 1]; ink = np.percentile(lum(a[s:e + 1][z]), 85); back = np.percentile(lum(b[s:e + 1][z]), 90); hi, lo = max(ink, back), min(ink, back); c = (hi + .05) / (lo + .05)
                q = np.flatnonzero(z.any(0)); low = c < (3 if e - s >= 24 else 4.5); bad += low; print(f'  line y {s}-{e}  x {q[0]}-{q[-1]}  contrast {c:.1f}' + ('  LOW' if low else ''))
                if e - s >= big[1] - big[0]: big = s, e
            if o.headline_y: d = big[1] - o.headline_y; far = abs(d) > 6; bad += far; print(f'  tallest line ends y {big[1]}, wanted {o.headline_y}', 'OFF' if far else 'OK')
            print('  brightness top to bottom', bands(a))
        if o.ref: print('  brightness of reference ', bands(rgb(o.ref, size)))
    finally: shutil.rmtree(tmp, ignore_errors=True)
    print('RESULT', 'PASS, now look at the exported file with your own eyes' if not bad else f'{bad} thing(s) to fix'); return 1 if bad else 0
def grid(out, *ps):
    W, H = 311, 414; n = -(-len(ps) // 3); s = Image.new('RGB', (3 * W + 2, n * (H + 1)), 'white')
    for i, p in enumerate(ps):
        im = Image.open(p).convert('RGB'); w, h = im.size; k = min(w, h * 3 / 4); hh = k * 4 / 3
        s.paste(im.crop((int((w - k) / 2), int((h - hh) / 2), int((w + k) / 2), int((h + hh) / 2))).resize((W, H), Image.LANCZOS), (i % 3 * (W + 1), i // 3 * (H + 1)))
    s.save(out, quality=92); print(out)
def zoom(out, p, *boxes):
    im = Image.open(p).convert('RGB'); t = []
    for b in boxes:
        x, y, w, h = map(int, b.split(',')); k = min(900 / w, 900 / h); t.append(im.crop((x, y, x + w, y + h)).resize((round(w * k), round(h * k)), Image.LANCZOS))
    s = Image.new('RGB', (sum(i.width + 8 for i in t), max(i.height for i in t)), 'white'); x = 0
    for i in t: s.paste(i, (x, 0)); x += i.width + 8
    s.save(out, quality=93); print(out)
def diff(new, old, box=None):
    a, b = rgb(new), rgb(old)
    if a.shape != b.shape: sys.exit(f'sizes differ: {a.shape} {b.shape}')
    d = abs(a - b).max(2)
    if box: x0, y0, x1, y1 = map(int, box.split(',')); d[y0:y1, x0:x1] = 0
    print(f'outside the box: {(d > 0).mean() * 100:.2f}% of pixels changed, {(d > 12).mean() * 100:.2f}% visibly, biggest {int(d.max())}, mean {d.mean():.2f}')
def main():
    nums = lambda s: tuple(int(v) for v in re.split('[,x]', s)); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest='cmd', required=True)
    for c in ('render', 'check'):
        s = q.add_parser(c); s.add_argument('html')
        if c == 'render': s.add_argument('out'); s.add_argument('--name', required=True)
        else: s.add_argument('--copy'); s.add_argument('--safe', type=nums, default=(86, 135, 994, 1215)); s.add_argument('--headline-y', type=int); s.add_argument('--ref')
        s.add_argument('--ids', nargs='+', required=True); s.add_argument('--size', type=nums, default=(1080, 1350))
    for c in ('grid', 'zoom', 'diff'): q.add_parser(c).add_argument('args', nargs='+')
    o = p.parse_args()
    if o.cmd == 'check': sys.exit(check(o))
    if o.cmd == 'render':
        os.makedirs(o.out, exist_ok=True)
        for v in o.ids:
            f = f'{o.out}/{o.name}_{v.upper()}.png'
            if os.path.exists(f): sys.exit(f'{f} exists: a delivered version is never overwritten, use the next V number')
        with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(lambda v: shot(o.html, v, f'{o.out}/{o.name}_{v.upper()}.png', o.size), o.ids)))
    else: globals()[o.cmd](*o.args)
if __name__ == '__main__': main()
