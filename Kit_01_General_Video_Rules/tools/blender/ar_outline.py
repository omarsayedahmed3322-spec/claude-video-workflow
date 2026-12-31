"""ar_outline.py - Arabic (or any) text -> clean outlines for solid 3D letters in Blender (bl_kit.arabic).

    python -X utf8 ar_outline.py "النص" OUT.json [--font C:/path/font.otf] [--weight 900] [--round .028]
    python -X utf8 ar_outline.py "النص" OUT.png --size 1200x900 [--px 300] [--bg "#ffffff"] [--color "#111111"]     flat label for img_mat

Blender 5.3 does not join Arabic letters. Chromium does, so the word is drawn there very large and traced (0.35 px of 1400);
joined letters come out as one shape, with no seams where glyphs overlap. --round = corner radius as a part of the word height;
it has to stay wider than the bevel in bl_kit.arabic, or the bevel folds over itself at every sharp corner."""
import argparse, io, json, pathlib
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from scipy.ndimage import gaussian_filter
from skimage.measure import approximate_polygon, find_contours

ap = argparse.ArgumentParser(); ap.add_argument('text'); ap.add_argument('out'); ap.add_argument('--weight', default='900'); ap.add_argument('--round', type=float, default=.028)
ap.add_argument('--size', default='1200x900'); ap.add_argument('--px', type=int, default=300); ap.add_argument('--bg', default='#ffffff'); ap.add_argument('--color', default='#111111')
ap.add_argument('--font', default=str(pathlib.Path.home() / 'AppData/Local/Microsoft/Windows/Fonts/Cairo-Black.ttf')); a = ap.parse_args()
PX = 1400; FLAT = a.out.lower().endswith('.png')
font = pathlib.Path(a.font).resolve()
if not font.exists():
    raise SystemExit(f'font not found: {font}')
page_html = f"""<!doctype html><meta charset=utf-8><style>@font-face{{font-family:T;src:url({font.as_uri()})}}*{{margin:0}}body{{background:#fff}}
#t{{font:{a.weight} {PX}px/2 T;direction:rtl;white-space:nowrap;display:inline-block;padding:0 200px;color:#000}}</style><div id=t></div>"""
if FLAT:
    W, H = map(int, a.size.split('x'))
    page_html = page_html.replace('</style>', f'body{{background:{a.bg};width:{W}px;height:{H}px;display:grid;place-items:center}}#t{{font-size:{a.px}px;line-height:1.5;padding:0;color:{a.color}}}</style>')
tmp = pathlib.Path(a.out).resolve().with_suffix('.tmp.html'); tmp.write_text(page_html, encoding='utf8')
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1200, 'height': 3000}); g.goto(tmp.as_uri())
    g.evaluate('t=>{document.getElementById("t").textContent=t}', a.text)
    ok = g.evaluate(f'document.fonts.load("{a.weight} 40px T","ابج").then(r=>r.length>0)')
    if FLAT:
        g.set_viewport_size({'width': W, 'height': H}); g.screenshot(path=a.out); b.close(); tmp.unlink(); print(a.out if ok else 'the font did not load'); raise SystemExit(0 if ok else 1)
    w = int(g.evaluate('document.getElementById("t").getBoundingClientRect().width')) + 2; g.set_viewport_size({'width': w, 'height': 3000})
    png = g.locator('#t').screenshot(); b.close()
tmp.unlink()
if not ok:
    raise SystemExit('the font did not load')
im = 1 - np.asarray(Image.open(io.BytesIO(png)).convert('L'), float) / 255
ys, xs = np.where(im > .5)
if not len(xs):
    raise SystemExit('nothing was drawn')
x0, x1, y1 = xs.min(), xs.max(), ys.max(); loops = []
for c in find_contours(gaussian_filter(np.pad(im, 60), a.round * (y1 - ys.min()) / 1.86), .5):      # a blur of s px turns a corner into a radius of 1.86 s
    c = approximate_polygon(c - 60, .35)[:-1]
    if len(c) > 3:
        loops.append([[round((x - (x0 + x1) / 2) / PX, 5), round((y1 - y) / PX, 5)] for y, x in c])
h = (ys.max() - ys.min()) / PX
json.dump({'text': a.text, 'h': round(h, 5), 'w': round((x1 - x0) / PX, 5), 'loops': loops}, open(a.out, 'w', encoding='utf8'), ensure_ascii=False)
print(f'{a.out}: {len(loops)} shapes, {sum(map(len, loops))} points, width/height {(x1 - x0) / PX / h:.2f}')
