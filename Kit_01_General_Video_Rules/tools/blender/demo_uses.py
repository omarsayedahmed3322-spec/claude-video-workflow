"""demo_uses.py - small working scenes for the uses that come up most in reels. Copy the one you need.  W = work folder.

    python -I -X utf8 render.py demo_uses.py W/cloth 0-44 --mp4 W/cloth.mp4 -- --use cloth --work W                          cover pulled off a product
    python -I -X utf8 render.py demo_uses.py W/phone 0-44 --mp4 W/phone.mp4 -- --use phone --work W --clip app.mp4           app recording on a turning phone
    python -I -X utf8 render.py demo_uses.py W/wipe 0-29 --alpha --over a.mp4 --swap b.mp4 --mp4 W/wipe.mp4 -- --use wipe --work W    the object hides the cut
    python -I -X utf8 track_camera.py clip.mp4 W/cam.json --height 1.5   then   render.py demo_uses.py W/tracked 0-59 --alpha --over clip.mp4 --mp4 W/tracked.mp4 -- --use tracked --work W --at 540,1500    product standing in a handheld clip
    someone walks in front of the product in a sunny clip: matte.py + light_match.py, then   render.py demo_uses.py W/behind 0-59 --alpha -- --use behind --work W --at 540,1500 --atf 0   and   front.py clip.mp4 W/behind 0-59 W/behind.mp4 --matte W/matte
W/label.png comes from: python -X utf8 ar_outline.py "منتج" W/label.png --size 900x1200 --px 330"""
from bl_kit import *

W = pathlib.Path(opt('--work', '.')); USE = opt('--use', 'cloth')
start(view='AgX' if USE == 'cloth' else 'Standard', blur=.5)


def pack(size):
    return box(size, mat('pack', '#F4F1EA', .45), .018, img_mat('label', W / 'label.png', .45))


if USE == 'cloth':                                                                # settles on the product before frame 0, then a pinch at the top lifts it away
    hdri('studio', .5, 120); area((-3, -2.4, 3.6), (0, 0, .4), 260, 1.2, '#FFF1DF'); floor = sweep(mat('floor', '#B9B4AC', .6))
    p = pack((.42, .3, .56)); p.rotation_euler[2] = math.radians(14)
    c = cloth_grid(1.5, 1.5, mat('satin', '#8E1B2C', .38, coat=.15), z=.585, n=90)
    for o in (floor, p):
        k = o.modifiers.new('hit', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 12
    c.shape_key_add(name='rest'); up = c.shape_key_add(name='up'); up.data.foreach_set('co', [q for v in c.data.vertices for q in (v.co.x + .1, v.co.y + .35, v.co.z + 2.6)])
    bake(c.data.shape_keys, 'key_blocks["up"].value', lambda t: ease((t - .25) / 1.1), 0, 1.5)
    g = c.vertex_groups.new(name='pinch'); g.add([v.index for v in c.data.vertices if v.co.xy.length < .035], 1, 'REPLACE')
    s = c.modifiers.new('cloth', 'CLOTH'); s.settings.vertex_group_mass = 'pinch'; s.settings.quality = 10; s.settings.mass = .25; s.settings.bending_stiffness = .3; s.settings.air_damping = 1
    s.collision_settings.distance_min = .008; s.collision_settings.use_self_collision = True; s.collision_settings.self_distance_min = .006; s.collision_settings.collision_quality = 4
    freeze(c, -50, 45, W / 'cloth.pc2'); c.modifiers.new('smooth', 'SUBSURF').render_levels = 1; c.modifiers.new('thick', 'SOLIDIFY').thickness = .004
    camera((0, -5.2, 1.75), (0, 0, .42), lens=72)

if USE == 'phone':
    hdri('studio', .45, 120); area((-2.5, -2.2, 3), (0, 0, .6), 110, 1.4); sweep(mat('floor', '#C9CED6', .5))
    body = slab(.56, 1.16, .085, mat('body', '#20242B', .3, metal=1), depth=.06, bevel=.012); screen = card(.52, 1.12, .066, movie_mat('app', opt('--clip', ''))); screen.parent = body; screen.location = (0, -.0305, .02)
    bake(body, 'rotation_euler', lambda t: (0, 0, math.radians(58 - 74 * out(t / 1.3))), 0, 1.5)
    camera((0, -5.4, 1.1), (0, 0, .6), lens=72)
    pins(W / 'phone_pins.json', {'top_right': (body, (.28, -.03, 1.16))}, 0, 44)

if USE == 'wipe':                                                                 # near the lens the product is wider than the picture for a few frames
    hdri('studio', .35, 120); area((-1.6, -8.4, 2.6), (0, -5.6, 1.2), 26, 1.2); camera((0, -7.2, 1.2), (0, 0, 1.2), lens=72)
    p = pack((1.15, .1, 1.5)); bake(p, 'location', lambda t: (1.35 - 2.7 * ease(t / 1.), -5.6, .45), 0, 1); bake(p, 'rotation_euler', lambda t: (0, 0, math.radians(26 - 52 * ease(t / 1.))), 0, 1)

if USE == 'tracked':                                                              # --at = pixel of the clip where it stands, --size = height in metres, --power until its white matches a white in the clip, --side = where the light of the clip comes from
    cam = W / opt('--cam', 'cam.json'); place_light(cam, opt('--power', 1.)); sun(opt('--side', 300.), opt('--up', 35.), opt('--sun', 1.), opt('--soft', 30.)); plane(60, catcher=True); s = opt('--size', .7)
    p = pack((s * .72, s * .5, s)); p.location = on_floor(cam, *map(float, opt('--at', '540,1500').split(','))); p.rotation_euler[2] = math.radians(18); tracked(cam)

if USE == 'behind':                                                               # sun, sky and shadow read from the clip by light_match.py; --wall 1 = the shadow may also fall on the wall behind it
    cam = W / opt('--cam', 'cam.json'); m = match_light(W / 'light.json'); plane(60, m, catcher=True); s = opt('--size', .7)
    if opt('--wall', 0):
        wall_catcher(cam, m)
    p = pack((s * .72, s * .5, s)); p.location = on_floor(cam, *map(float, opt('--at', '540,1500').split(',')), opt('--atf', 0)); p.rotation_euler[2] = math.radians(18); tracked(cam)
run()
