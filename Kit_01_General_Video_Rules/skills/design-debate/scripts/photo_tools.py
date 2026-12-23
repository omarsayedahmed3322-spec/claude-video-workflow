"""Photo helpers for static designs. Import what you need:  sys.path.insert(0, r'<this folder>'); from photo_tools import *
Every function takes and returns a PIL RGB image and never touches the source file. Boxes and polygons are in pixels of the image you pass.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
W = np.array((.2126, .7152, .0722), np.float32)
arr = lambda im: np.asarray(im.convert('RGB')).astype(np.float32)
img = lambda a: Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))
def soft(size, poly=None, box=None, feather=10):
    """soft mask 0..1 from a polygon [(x,y),...] or a box (x0,y0,x1,y1)"""
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m); d.polygon(poly, fill=255) if poly else d.rectangle(box, fill=255)
    return gaussian_filter(np.asarray(m).astype(np.float32) / 255, feather)[..., None]
def grade(im, rgb=(1, 1, 1), gamma=1., hi=1., lift=0., sat=1., con=0.):
    a = np.clip(arr(im) / 255 * np.array(rgb, np.float32), 0, 1) ** (1 / gamma); a = a + con * (a * a * (3 - 2 * a) - a)
    y = (a * W).sum(2, keepdims=True); return img((lift + (y + (a - y) * sat) * (hi - lift)) * 255)
def patch_only(real, edited, poly=None, box=None, feather=6):
    """keep ONLY the edited area of an AI edit, every other pixel stays the camera's own. Prints the drift outside."""
    e = arr(edited.resize(real.size, Image.LANCZOS)); r = arr(real); m = soft(real.size, poly, box, feather)
    d = abs(e - r).max(2)[m[..., 0] < .01]; print(f'outside the patch the AI changed: mean {d.mean():.1f}, 99% under {np.percentile(d, 99):.0f} (thrown away)')
    return img(np.where(m < .002, r, r + (e - r) * m))
def real_detail(camera, relit, poly=None, box=None, feather=10, light=22, tone=60):
    """the AI relight garbles small print (book covers, signs): bring the camera's detail back under the new light"""
    A = arr(camera.resize(relit.size, Image.LANCZOS)) + 6; B = arr(relit) + 6; f = lambda x, s: gaussian_filter(x, (s, s, 0), truncate=2.5); lum = lambda x: np.repeat((x * W).sum(2, keepdims=True), 3, 2)
    out = A * f(lum(B), light) / f(lum(A), light) * (f(B, tone) / f(lum(B), tone)) / (f(A, tone) / f(lum(A), tone))
    m = soft(relit.size, poly, box or (0, 0, *relit.size), feather) if poly or box else 1.; return img(B - 6 + (out - B) * m)
def calm(im, box, sat, dark=1., feather=14):
    """quieten one loud spot (a painting, a bright spine)"""
    a = arr(im); y = (a * W).sum(2, keepdims=True); b = (y + (a - y) * sat) * dark; return img(a + (b - a) * soft(im.size, box=box, feather=feather))
def airy(im, h, sat=.30, up=46, k=.92):
    """pale, calm wood in the top h pixels, so a mint glow on top stays mint and does not turn olive"""
    a = arr(im); t = (np.clip(1 - np.arange(a.shape[0], dtype=np.float32) / h, 0, 1) ** .8 * k)[:, None, None]; y = (a * W).sum(2, keepdims=True)
    return img(a + (y * .86 + up + (a - y) * sat - a) * t)
def lens(im, near_poly, y_far, y_near, radius=11, feather=5):
    """depth of field: full blur above y_far, sharp below y_near, the subject inside near_poly always sharp"""
    a = arr(im); y = np.arange(a.shape[0], dtype=np.float32)[:, None]; b = np.clip((y_near - y) / (y_near - y_far), 0, 1)[..., None] * (1 - soft(im.size, near_poly, feather=feather))
    g1, g2 = (gaussian_filter(a, (s, s, 0)) for s in (radius * .45, radius)); t = np.clip(b * 2, 0, 1); u = np.clip(b * 2 - 1, 0, 1); return img(a * (1 - t) + (g1 * (1 - u) + g2 * u) * t)
def quiet_under_text(im, y, ramp=90, radius=14):
    """melt busy lines (chair legs, tiles) behind the headline"""
    a = arr(im); t = np.clip((np.arange(a.shape[0], dtype=np.float32) - y) / ramp, 0, 1)[:, None, None]; return img(a * (1 - t) + gaussian_filter(a, (radius, radius, 0)) * t)
def same_shoot(a, box_a, b, box_b):
    """average colour of the same material in two photos, to match them by numbers"""
    p, q = (arr(i.crop(x)).reshape(-1, 3).mean(0) for i, x in ((a, box_a), (b, box_b))); print('first', p.round(), 'second', q.round(), 'multiply the first by', (q / p).round(3)); return tuple(q / p)
if __name__ == '__main__':                                                # self test on drawn images
    rng = np.random.default_rng(1); n = (900, 700); base = Image.fromarray(rng.integers(60, 200, (700, 900, 3), dtype=np.uint8)).resize(n); e = grade(base, gamma=1.1); box = (300, 200, 500, 400)
    p = patch_only(base, e, box=box); d = abs(arr(p) - arr(base)).max(2); assert d[:150].max() == 0 and d[:, 560:].max() == 0 and d[300, 400] > 0
    cam = img(gaussian_filter(arr(base), (2, 2, 0))); lit = grade(img(gaussian_filter(arr(cam), (6, 6, 0))), (1.1, 1., .9), 1.2); r = real_detail(cam, lit); hp = lambda i: (arr(i) - gaussian_filter(arr(i), (6, 6, 0))).std()
    assert hp(r) > 2 * hp(lit) and abs(arr(r).mean((0, 1)) - arr(lit).mean((0, 1))).max() < 6
    s = lens(base, [(600, 400), (850, 400), (850, 650), (600, 650)], 200, 400); assert arr(s)[:150].std() < .5 * arr(base)[:150].std() and abs(arr(s) - arr(base))[450:, 640:800].max() <= 1
    q = quiet_under_text(base, 500); assert abs(arr(q) - arr(base))[:495].max() <= 1; w = airy(Image.new('RGB', n, (190, 120, 50)), 400); assert np.ptp(arr(w)[5, 5]) < .5 * np.ptp(arr(w)[600, 5])
    calm(base, box, .3); k = same_shoot(base, box, e, box); assert min(k) > 1; print('self test ok')
