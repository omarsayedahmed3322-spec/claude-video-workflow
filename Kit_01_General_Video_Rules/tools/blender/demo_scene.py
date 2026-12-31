"""demo_scene.py - example and starting point for a new scene (rendered and checked 29 Dec 2026, 45 frames in about 80 s): solid Arabic word + labelled box, 1.5 s.
Make the two inputs first (W = any work folder), then render:

    python -X utf8 ar_outline.py "ثري دي" W/word.json ;  python -X utf8 ar_outline.py "منتج" W/label.png --size 900x1200 --px 330
    python -I -X utf8 render.py demo_scene.py W/frames 0-44 --alpha --over plate.jpg --mp4 W/comp.mp4 -- --work W"""
from bl_kit import *

W = pathlib.Path(opt('--work', '.'))
start(view='Standard', blur=.45)
world('#DCE6F2', .4)                                                              # soft fill; metal and gloss need something to reflect
area((-3.2, -2.6, 4.2), (0, 0, .5), 230, 1.6, '#FFF1DF')                          # key, upper left
area((3.4, -1.2, 2.4), (0, 0, .6), 50, 2.5, '#D6E6FF')                            # cool side fill

if '--alpha' in A:
    plane(30, catcher=True)
else:
    plane(30, mat('floor', '#C9CDD3', .6))

word = arabic(W / 'word.json', mat('word', '#F07B1A', .28, coat=.6), height=.6, depth=.18, bevel=.012)      # height x width/height printed by ar_outline = 1.56 m wide
word.location = (0, .35, 0)
bake(word, 'rotation_euler', lambda t: (0, 0, math.radians(-62 + 50 * out(t / 1.15))), 0, 1.5)
bake(word, 'scale', lambda t: (.86 + .14 * out(t / .7),) * 3, 0, 1.5)

pack = box((.36, .26, .48), mat('pack', '#F4F1EA', .45), .018, img_mat('label', W / 'label.png', .45))
pack.rotation_euler = (0, 0, math.radians(16))
bake(pack, 'location', lambda t: (.42 + 1.4 * (1 - out((t - .1) / .9)), -1.1, 0), 0, 1.5)     # slides along the floor and stops

camera((0, -7.2, 3), (0, -.3, .34), lens=72)                                      # frame width at the word = distance x 36 / lens x 9 / 16 = 2.1 m
run()
