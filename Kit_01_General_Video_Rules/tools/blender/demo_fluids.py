"""demo_fluids.py - pour, splash, steam and smoke, small and working. W = work folder.

    python -I -X utf8 render.py demo_fluids.py W/pour 0-74 --mp4 W/pour.mp4 -- --use pour --work W         juice into a glass
    ... --use splash    a ball drops into milk          ... --use steam    coffee steam, nothing to bake          ... --use smoke    smoke rolling round a product
Extra: --res 96 = finer fluid (bake time grows with the cube)"""
from bl_kit import *
from bl_fluid import *

W = pathlib.Path(opt('--work', '.')); USE = opt('--use', 'steam'); RES = opt('--res', 96); start(view='AgX', blur=.5, bounces=12 if USE == 'pour' else 6)
glass = lambda: _glass()


def _glass():
    m = mat('glass', '#FFFFFF', .0); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs; b['Transmission Weight'].default_value = 1; b['IOR'].default_value = 1.45; return m


if USE == 'pour':                                                                 # 10 x life: the glass is 12 cm
    real(10); hdri('studio', .7, 120, back='#E9C9A4'); area((-3, 4, 5), (0, 0, .8), 900, 2.5, '#FFF1DF'); sweep(mat('floor', '#E2B98C', .5))
    cup = lathe([(.36, 0), (.47, 1.25), (.43, 1.25), (.33, .09)], _glass())
    def build():
        o = domain('LIQUID', (1.1, 1.1, 3.2), (0, 0, .02), RES); pour(ball(.085, (0, 0, 3.05)), 'LIQUID', (0, 0, -9), stop=58); wall_of(cup, .01); return o
    d = fluid(W / f'pour_{RES}', build, 0, 75); liquid_mat(d, '#F08A24', .8, .02); camera((0, -5.2, 2.2), (0, 0, .95), lens=66)

if USE == 'splash':                                                               # 10 x life in slow motion: an 8 cm fruit dropped into milk. Gives a hole and a jet; the crown splash of ads did not come out in 3 tries (thin layer, faster hit, --res 128)
    g = real(10, 4); hdri('studio', .55, 90, back='#8E1B2C'); area((-3, 3, 5), (0, 0, .3), 700, 2, '#FFFFFF'); area((3.5, -2, 3), (0, 0, .3), 160, 1.5, '#FFE0D0'); HIT, V0 = .35, -4.
    ob = ball(.42, (0, 0, 2)); ob.data.materials.append(mat('fruit', '#D9480F', .3, coat=.6)); ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons)); bake(ob, 'location', lambda t: (0, 0, max(-.75, .42 + V0 * (t - HIT) - (.5 * g * (t - HIT) ** 2 if t < HIT else 0))), 0, 4)
    def build():
        o = domain('LIQUID', (4.4, 4.4, 3.4), (0, 0, -1.3), RES); s = o.modifiers['fluid'].domain_settings; [setattr(s, f'use_collision_border_{k}', True) for k in ('front', 'back', 'left', 'right', 'bottom')]
        pour(box((4.6, 4.6, 1.3), mat('p', '#FFFFFF'), 0), 'LIQUID', behavior='GEOMETRY').location = (0, 0, -1.3); wall_of(ob, .01); return o
    d = fluid(W / f'splash_{RES}', build, 0, 60); liquid_mat(d, '#FBF6EC', 0, .15); camera((0, -3.6, 2.7), (0, 0, .25), lens=62)

if USE == 'steam':
    hdri('night', .25, 60, back='#17110D'); area((1.6, 2.6, 2.2), (0, 0, 1.2), 160, .8, '#FFE2BD'); area((-2.5, -2, 2.5), (0, 0, .4), 45, 1.2); sweep(mat('table', '#3A2418', .45))
    lathe([(.3, 0), (.34, .04), (.5, .7), (.46, .7), (.3, .08)], mat('cup', '#F3EEE4', .25, coat=.5)); c = lathe([(.44, .6), (.445, .601)], mat('coffee', '#1C0D06', .08)); steam((0, 0, .6), .75, 2.1); camera((0, -5.4, 2.3), (0, 0, 1.05), lens=62)

if USE == 'smoke':
    hdri('studio', .15, 60, back='#0E1116'); area((2.2, 2.6, 2.6), (0, 0, .6), 420, 1, '#BFD8FF'); area((-2.6, -3, 2.4), (0, 0, .5), 260, 1.2, '#FFE6C8'); plane(30, mat('floor', '#15181D', .25))
    p = box((.55, .4, 1.1), mat('pack', '#C9A24B', .3, metal=1), .02)
    def build():
        o = domain('GAS', (4.4, 3, 2.6), (0, 0, 0), RES, noise=2, dissolve=90); wall_of(p, .02)
        for x in (-1.75, 1.75):
            pour(ball(.24, (x, -.25, .28)), 'SMOKE', (-x * 40, 0, 0), stop=40, density=1., heat=-.45)
        return o
    d = fluid(W / f'smoke_{RES}', build, 0, 75); smoke_mat(d, 2.6); camera((0, -5.6, 1.5), (0, 0, .75), lens=62)
run()
