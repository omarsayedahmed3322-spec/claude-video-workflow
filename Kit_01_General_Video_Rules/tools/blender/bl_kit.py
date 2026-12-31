"""bl_kit.py - helpers for a scene script that render.py starts inside Blender (5.3, Cycles on the GPU).

    from bl_kit import *
    start(view='Standard')                       # first line: empties the file, sets GPU, size, blur, noise
    box = ...; bake(box, 'location', lambda t: (0, 0, ease(t / .8)), 0, 1.5)
    camera((0, -6, 1.6), (0, 0, .8), lens=50)
    run()                                        # last line: renders only the frames that are missing

Units: metres, z up, frame = seconds * fps, frame 0 = 0 s. Every movement is a function of time baked into keys on half
frames, so motion blur is real and any frame can be rendered alone (that is what makes stopping and resuming safe).
"""
import bpy, sys, os, json, math, struct, time, pathlib
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

A = sys.argv[sys.argv.index('--') + 1:]
OUT = pathlib.Path(A[0]).resolve()
D = bpy.data
FPS = 30


def opt(name, default):
    "value of an extra option given after the frames: opt('--spp', 48)"
    return type(default)(A[A.index(name) + 1]) if name in A else default


def frames(text):
    "'0-44', '0-44:5', '0,12,30' -> list"
    out = []
    for p in text.split(','):
        if '-' in p:
            a, _, b = p.partition('-'); b, _, s = b.partition(':'); out += range(int(a), int(b) + 1, int(s or 1))
        elif p.strip():
            out.append(int(p))
    return out


def start(w=1080, h=1920, fps=30, view='Standard', look='None', blur=.5, noise=.02, bounces=6, engine='CYCLES'):
    """view: 'Standard' keeps brand colours exact on emission/flat things; 'AgX' or 'Khronos PBR Neutral' for realistic light.
    engine: 'EEVEE' (or `-- --engine EEVEE`) is the fast one: no shadow catcher, reflections only of what the camera sees."""
    global FPS
    FPS = fps
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; r = sc.render; c = sc.cycles
    fast = opt('--engine', engine).upper() == 'EEVEE'; r.engine = 'BLENDER_EEVEE' if fast else 'CYCLES'
    if fast:
        e = sc.eevee; e.taa_render_samples = opt('--spp', 48); e.use_raytracing = True; e.shadow_ray_count = 2; e.shadow_step_count = 8; e.use_overscan = True
        if '--alpha' in A:
            print('NOTE: EEVEE has no shadow catcher, the layer comes out without its shadow', flush=True)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            break
    else:
        raise SystemExit('no OPTIX/CUDA card: Cycles would fall back to the CPU and take hours')
    for d in prefs.devices:
        d.use = d.type == kind
    c.device = 'GPU'; c.samples = opt('--spp', 48); c.use_adaptive_sampling = True; c.adaptive_threshold = noise
    c.use_denoising = True; c.denoiser = opt('--denoiser', 'OPENIMAGEDENOISE')
    if c.denoiser == 'OPENIMAGEDENOISE':
        c.denoising_use_gpu = True
    c.max_bounces = bounces; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, opt('--scale', 100)
    r.fps = fps; r.use_persistent_data = True; r.use_motion_blur = blur > 0; r.motion_blur_shutter = blur or .5
    r.film_transparent = '--alpha' in A
    s = r.image_settings; s.file_format = 'PNG'; s.color_mode = 'RGBA' if '--alpha' in A else 'RGB'; s.color_depth = '8'; s.compression = 30
    sc.view_settings.view_transform = view; sc.view_settings.look = look
    w_ = D.worlds.new('w'); sc.world = w_
    return sc


def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob


# ---------------------------------------------------------------- movement
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)          # soft start, soft stop
def out(x, p=4): return 1 - (1 - clamp(x)) ** p                                  # fast start, long soft stop


def bake(block, path, fn, t0, t1):
    "block = object, light data or camera data; fn(seconds) -> number or tuple. Keys sit on half frames and are linear."
    f = np.arange(math.floor(t0 * FPS * 2), math.ceil(t1 * FPS * 2) + 1) / 2
    v = np.array([np.atleast_1d(np.asarray(fn(x / FPS), float)) for x in f])
    ad = block.animation_data or block.animation_data_create()
    ad.action = ad.action or D.actions.new(block.name)
    for i in range(v.shape[1]):
        fc = ad.action.fcurve_ensure_for_datablock(block, path, index=i)
        fc.keyframe_points.add(len(f)); co = np.empty(2 * len(f)); co[0::2] = f; co[1::2] = v[:, i]
        fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', [1] * len(f)); fc.update()


# ---------------------------------------------------------------- materials, light, camera
def lin(hexcol):
    "'#F38613' -> linear RGBA (Blender colours are linear; an sRGB hex typed straight in comes out washed)"
    v = [int(hexcol.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v], 1.)


def _mat(name):
    m = D.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    return m, m.node_tree, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def mat(name, col, rough=.5, metal=0., coat=0., glow=0.):
    m, _, b = _mat(name); i = b.inputs
    i['Base Color'].default_value = lin(col); i['Roughness'].default_value = rough; i['Metallic'].default_value = metal; i['Coat Weight'].default_value = coat
    if glow:
        i['Emission Color'].default_value = lin(col); i['Emission Strength'].default_value = glow
    return m


def img_mat(name, png, rough=.5, flat=False):
    "picture on a face (Arabic labels, logos, screens). flat=True shows the exact pixels, not touched by the light"
    m, t, b = _mat(name); x = t.nodes.new('ShaderNodeTexImage'); x.image = D.images.load(str(pathlib.Path(png).resolve())); x.extension = 'EXTEND'
    if flat:
        e = t.nodes.new('ShaderNodeEmission'); t.links.new(x.outputs['Color'], e.inputs['Color'])
        o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); t.links.new(e.outputs[0], o.inputs['Surface'])
    else:
        t.links.new(x.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    return m


def movie_mat(name, clip, start=0., flat=True, rough=.3, glow=1.):
    "a clip playing on a face (app recording on a phone, video on a billboard). The clip must have the fps of the scene; start = second it begins"
    m = img_mat(name, clip, rough, flat); n = next(x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE'); n.image.source = 'MOVIE'; u = n.image_user
    u.frame_duration = max(1, n.image.frame_duration); u.frame_start = round(start * FPS); u.frame_offset = 0; u.use_auto_refresh = True
    if flat:
        next(x for x in m.node_tree.nodes if x.type == 'EMISSION').inputs['Strength'].default_value = glow
    return m


def world(col='#FFFFFF', strength=.4):
    w = bpy.context.scene.world
    if w.node_tree is None:
        w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = lin(col); b.inputs[1].default_value = strength


def tracked(cam_json, start=0., near=.05):
    "camera that moves like the one that filmed the clip (from track_camera.py). start = second of the scene where the clip begins. Use with --alpha --over CLIP"
    d = json.load(open(cam_json, encoding='utf8')); c = D.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = d['focal_px'] / d['h'] * 36; c.clip_start = near
    o = link(D.objects.new('cam', c)); o.rotation_mode = 'QUATERNION'; fr = np.array(d['frames'])
    for i in range(1, len(fr)):
        if fr[i, 3:] @ fr[i - 1, 3:] < 0:
            fr[i, 3:] *= -1
    def at(t):
        x = clamp((t - start) * d['fps'], 0, len(fr) - 1); i = min(int(x), len(fr) - 2); return fr[i] + (fr[i + 1] - fr[i]) * (x - i)
    end = start + (len(fr) - 1) / d['fps']; bake(o, 'location', lambda t: at(t)[:3], start, end); bake(o, 'rotation_quaternion', lambda t: at(t)[3:], start, end)
    bpy.context.scene.camera = o; return o


def on_floor(cam_json, px, py, frame=0):
    "(x, y, 0) of the floor point that sits at pixel (px, py) of that frame of the clip: where to put the object"
    d = json.load(open(cam_json, encoding='utf8')); l = d['frames'][frame]; r = Quaternion(l[3:]) @ Vector(((px - d['w'] / 2) / d['focal_px'], (d['h'] / 2 - py) / d['focal_px'], -1))
    if r.z >= 0:
        raise SystemExit('that pixel is above the horizon, not on the floor')
    k = -l[2] / r.z; return l[0] + r.x * k, l[1] + r.y * k, 0.


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler(); return ob


HDRI = pathlib.Path(bpy.utils.resource_path('LOCAL')) / 'datafiles/studiolights/world'


def hdri(name='studio', strength=1., turn=0., back=None):
    "real light all around, and something for metal and glass to reflect. name = one of the 8 that ship with Blender (city courtyard forest\n    interior night studio sunrise sunset, CC0) or a path to .hdr/.exr; turn = degrees. back = '#hex' the camera sees behind everything instead of the (small, blurry) picture"
    w = bpy.context.scene.world
    if w.node_tree is None:
        w.use_nodes = True
    t = w.node_tree; b = next(n for n in t.nodes if n.type == 'BACKGROUND'); e = t.nodes.new('ShaderNodeTexEnvironment'); m = t.nodes.new('ShaderNodeMapping'); c = t.nodes.new('ShaderNodeTexCoord')
    p = pathlib.Path(name) if '.' in str(name) else HDRI / f'{name}.exr'; e.image = D.images.load(str(p.resolve())); m.inputs['Rotation'].default_value = (0, 0, math.radians(turn))
    t.links.new(c.outputs['Generated'], m.inputs['Vector']); t.links.new(m.outputs['Vector'], e.inputs['Vector']); t.links.new(e.outputs['Color'], b.inputs[0]); b.inputs[1].default_value = strength
    if back:
        k = t.nodes.new('ShaderNodeBackground'); k.inputs[0].default_value = lin(back); x = t.nodes.new('ShaderNodeMixShader'); l = t.nodes.new('ShaderNodeLightPath'); o = next(n for n in t.nodes if n.type == 'OUTPUT_WORLD')
        t.links.new(l.outputs['Is Camera Ray'], x.inputs[0]); t.links.new(b.outputs[0], x.inputs[1]); t.links.new(k.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs['Surface'])


def place_light(cam_json, strength=1., soft=.25):
    "soft light in the colours of the clip itself: its top shines from above, its bottom bounces from below. Add sun() from the side the light of the clip comes from: without it the object floats"
    d = json.load(open(cam_json, encoding='utf8')); w = bpy.context.scene.world
    if w.node_tree is None:
        w.use_nodes = True
    t = w.node_tree; b = next(n for n in t.nodes if n.type == 'BACKGROUND'); c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeMapRange'); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'
    r.inputs['From Min'].default_value = -soft; r.inputs['From Max'].default_value = soft; g = lin(d['ground']); m.inputs[6].default_value = (*[v * .5 for v in g[:3]], 1); m.inputs[7].default_value = lin(d['sky'])
    t.links.new(c.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs['Z'], r.inputs['Value']); t.links.new(r.outputs[0], m.inputs[0]); t.links.new(m.outputs[2], b.inputs[0]); b.inputs[1].default_value = strength


def sun(side, up=35., power=2., soft=20., col='#FFF1DF'):
    "side = where it comes from, degrees clockwise from the way the camera looks: 0 behind the object, 90 right, 180 behind the camera, 270 left.\n    up = height above the horizon, soft = 1 clear sun with hard shadows, 20 haze, 50 dusk or cloud"
    l = D.lights.new('sun', 'SUN'); l.energy = power; l.angle = math.radians(soft); l.color = lin(col)[:3]; o = link(D.objects.new('sun', l)); a, e = math.radians(side), math.radians(up)
    o.location = (math.sin(a) * math.cos(e) * 10, math.cos(a) * math.cos(e) * 10, math.sin(e) * 10); return aim(o, (0, 0, 0))


def match_light(light_json, soft=1.):
    """the sun and sky that light_match.py read from a real shadow in the clip, in place of place_light() + sun(). Object, shadow and floor bounce then come out
    at the brightness of the clip. Returns the floor material: plane(60, match_light(...), catcher=True). soft = 1 clear sun, 5 thin haze"""
    d = json.load(open(light_json, encoding='utf8')); world('#FFFFFF', 1.); b = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*d['sky'], 1)
    l = D.lights.new('sun', 'SUN'); l.energy = d['sun']; l.angle = math.radians(soft); o = link(D.objects.new('sun', l)); o.location = Vector(d['dir']) * 10; aim(o, (0, 0, 0))
    m, _, p = _mat('floor'); p.inputs['Base Color'].default_value = (*d['floor'], 1); p.inputs['Roughness'].default_value = .9; return m


def wall_catcher(cam_json, m=None, above=.3):
    "invisible wall that catches the shadow, standing where the tracked points say the biggest wall of the clip is. Without it the shadow of an object near a wall runs on along the floor behind the wall"
    P = np.array(json.load(open(cam_json, encoding='utf8'))['points']); P = P[P[:, 2] > above]; rng = np.random.default_rng(1); best = (0, None, 0)
    for _ in range(3000 if len(P) > 7 else 0):
        a, b = P[rng.choice(len(P), 2, replace=False)][:, :2]; e = b - a; k = np.hypot(*e)
        if k > .3:
            n = np.array([-e[1], e[0]]) / k; c = int((abs((P[:, :2] - a) @ n) < .05).sum())
            if c > best[0]:
                best = (c, n, float(a @ n))
    if best[0] < 8:
        raise SystemExit('no wall among the tracked points')
    n, c = best[1:]; n, c = (n, c) if c > 0 else (-n, -c); o = plane(40, m, True); o.rotation_euler = (math.pi / 2, 0, math.atan2(n[1], n[0]) - math.pi / 2); o.location = (n[0] * c, n[1] * c, 0); print(f'wall from {best[0]} of {len(P)} points, {c:.2f} m away', flush=True); return o


def area(loc, target, power, size=1.5, col='#FFFFFF'):
    l = D.lights.new('area', 'AREA'); l.energy = power; l.size = size; l.color = lin(col)[:3]
    o = link(D.objects.new('area', l)); o.location = loc; return aim(o, target)


def camera(loc, target, lens=50, fstop=0, focus=None):
    c = D.cameras.new('cam'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
    if fstop:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    o = link(D.objects.new('cam', c)); o.location = loc; aim(o, target); bpy.context.scene.camera = o; return o


# ---------------------------------------------------------------- objects
def plane(size, m=None, catcher=False):
    "floor. catcher=True + --alpha: invisible, but the shadow that falls on it is kept in the transparent PNG"
    h = size / 2; me = D.meshes.new('plane'); me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    o = link(D.objects.new('plane', me)); o.is_shadow_catcher = catcher; o.hide_render = catcher and bpy.context.scene.render.engine != 'CYCLES'      # EEVEE would draw it as a solid floor
    if m:
        me.materials.append(m)
    return o


def sweep(m, back=2.5, r=1.5, w=30, top=8):
    "photo studio floor: runs back, curves up and becomes the wall, so there is no horizon line"
    p = [(-14, 0), (back, 0)] + [(back + r * math.sin(a), r - r * math.cos(a)) for a in (i / 24 * math.pi / 2 for i in range(1, 25))] + [(back + r, top)]; n = len(p); me = D.meshes.new('sweep')
    me.from_pydata([(sx * w / 2, y, z) for sx in (-1, 1) for y, z in p], [], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * (n - 1)); return link(D.objects.new('sweep', me))


def box(size, m, bevel=.01, front=None):
    "box standing on z=0; front = second material for the side that looks at -y (label), picture fills it exactly"
    x, y, z = (s / 2 for s in size); me = D.meshes.new('box')
    me.from_pydata([(sx * x, sy * y, z + sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)], [], [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6), (2, 3, 1, 0)])
    me.materials.append(m); uv = me.uv_layers.new(name='uv')
    for p in me.polygons:
        for li, c in zip(p.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[li].uv = c
    if front:
        me.materials.append(front); me.polygons[0].material_index = 1
    o = link(D.objects.new('box', me))
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 4; b.harden_normals = True; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def arabic(outline_json, m, height=1., depth=.18, bevel=.012):
    "solid Arabic letters from ar_outline.py, standing on z=0 and facing -y. Blender's own Text object breaks Arabic."
    d = json.load(open(outline_json, encoding='utf8')); k = height / d['h']
    return _solid([[(x * k, y * k) for x, y in loop] for loop in d['loops']], m, depth, bevel)


def _solid(loops, m, depth, bevel):
    cu = D.curves.new('ar', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth / 2 - bevel; cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.offset = -bevel
    for loop in loops:
        s = cu.splines.new('POLY'); s.points.add(len(loop) - 1); s.points.foreach_set('co', [q for x, y in loop for q in (x, y, 0, 1)]); s.use_cyclic_u = True
    tmp = link(D.objects.new('tmp', cu)); bpy.context.view_layer.update()
    me = D.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(tmp)
    me.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); me.materials.clear(); me.materials.append(m)
    if hasattr(me, 'set_sharp_from_angle'):
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35))   # smooth curves, crisp corners
    o = link(D.objects.new('ar', me)); n = o.modifiers.new('normals', 'WEIGHTED_NORMAL'); n.keep_sharp = True; n.weight = 100   # flat faces stay flat, no creases at the corners
    return o


def _round(w, h, r, n=12):
    return [(sx * (w / 2 - r) + r * math.cos(t), h / 2 + sy * (h / 2 - r) + r * math.sin(t)) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for t in ((i + j / n) * math.pi / 2 for j in range(n + 1))]


def slab(w, h, r, m, depth=.02, bevel=.004):
    "solid with round corners, standing on z=0 and facing -y: phone body, bank card, app tile, sign"
    return _solid([_round(w, h, r)], m, depth, bevel)


def card(w, h, r, m):
    "flat face with round corners and the picture or clip of m filling it: phone screen, poster. Parent it to a slab, a hair in front of it"
    p = _round(w, h, r); me = D.meshes.new('card'); me.from_pydata([(x, 0, z) for x, z in p], [], [range(len(p))]); uv = me.uv_layers.new(name='uv')
    for li, (x, z) in enumerate(p):
        uv.data[li].uv = (x / w + .5, z / h)
    me.materials.append(m); return link(D.objects.new('card', me))


def cloth_grid(w, h, m, z=1., n=70):
    "flat sheet of n x n squares lying at height z, ready for a cloth modifier"
    v = [((i / n - .5) * w, (j / n - .5) * h, z) for j in range(n + 1) for i in range(n + 1)]; k = n + 1
    me = D.meshes.new('cloth'); me.from_pydata(v, [], [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n) for i in range(n)])
    me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return link(D.objects.new('cloth', me))


def freeze(ob, f0, f1, cache):
    """runs the physics of ob once from frame f0 to f1, writes it to `cache` (.pc2) and swaps it for plain playback. Later starts read the file,
    so stopping, resuming and rendering one frame alone stay safe, and the motion blur is right. Delete the file after changing the physics."""
    cache = pathlib.Path(cache).resolve(); sc = bpy.context.scene
    if not cache.exists():
        for mod in ob.modifiers:
            if hasattr(mod, 'point_cache'):
                mod.point_cache.frame_start, mod.point_cache.frame_end = f0, f1
        sc.frame_start, sc.frame_end = f0, f1; n = len(ob.data.vertices); rows = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co = np.empty(n * 3, np.float32); e.vertices.foreach_get('co', co); rows.append(co)
        cache.parent.mkdir(parents=True, exist_ok=True); tmp = cache.with_suffix('.part')
        tmp.write_bytes(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, n, 0., 1., len(rows)) + np.concatenate(rows).tobytes()); os.replace(tmp, cache)
    ob.modifiers.clear()
    if ob.data.shape_keys:
        ob.shape_key_clear()
    p = ob.modifiers.new('play', 'MESH_CACHE'); p.cache_format = 'PC2'; p.filepath = str(cache); p.interpolation = 'LINEAR'; p.frame_start = f0; return p


def pins(out_json, points, f0, f1):
    """where 3D points land in the picture, in pixels of the full size, frame by frame: an HTML or AE caption can stick to the object.
    points = {'name': (object, (x, y, z) in its own space)} -> {'name': [[x, y, distance], ...]}"""
    from bpy_extras.object_utils import world_to_camera_view as see
    sc = bpy.context.scene; r = sc.render; o = {k: [] for k in points}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for k, (ob, co) in points.items():
            v = see(sc, sc.camera, ob.matrix_world @ Vector(co)); o[k].append([round(v.x * r.resolution_x, 2), round((1 - v.y) * r.resolution_y, 2), round(v.z, 4)])
    json.dump({'first': f0, 'points': o}, open(out_json, 'w'))


def ae_camera(out_jsx, f0, f1, points=None, scale=100.):
    """the camera of the scene for After Effects: a script (File > Scripts > Run Script File) that makes a comp with the same camera, frame by frame, and a 3D null at every point.
    points = {'name': (object, (x, y, z) in its own space)}. Titles and flat layers parented to a null then stand in the 3D scene, over the layer from --mov. scale = AE pixels for one metre"""
    sc = bpy.context.scene; r = sc.render; c = sc.camera; w, h = r.resolution_x, r.resolution_y; C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); K = Matrix.Diagonal((1, -1, -1)); pos, rot, zoom, pt = [], [], [], {k: [] for k in points or {}}; last = None
    for f in range(f0, f1 + 1):
        sc.frame_set(f); m = c.matrix_world; e = (C @ m.to_3x3().normalized() @ K).to_euler('ZYX', last) if last else (C @ m.to_3x3().normalized() @ K).to_euler('ZYX'); last = e
        pos.append([round(v * scale, 3) for v in C @ m.translation]); rot.append([round(math.degrees(v), 4) for v in e]); zoom.append(round(h / (2 * math.tan(c.data.angle_y / 2)), 3))
        for k, (o, q) in (points or {}).items():
            pt[k].append([round(v * scale, 3) for v in C @ (o.matrix_world @ Vector(q))])
    body = """(function () { app.beginUndoGroup('blender camera'); var D = %s;
var c = app.project.items.addComp('blender_camera', D.w, D.h, 1, D.n / D.fps, D.fps), T = [], i, k; for (i = 0; i < D.n; i++) T.push(i / D.fps);
var cam = c.layers.addCamera('blender', [D.w / 2, D.h / 2]); cam.autoOrient = AutoOrientType.NO_AUTO_ORIENT; var t = cam.property('ADBE Transform Group'), ax = ['ADBE Rotate X', 'ADBE Rotate Y', 'ADBE Rotate Z'];
t.property('ADBE Position').setValuesAtTimes(T, D.pos); for (k = 0; k < 3; k++) { var v = []; for (i = 0; i < D.n; i++) v.push(D.rot[i][k]); t.property(ax[k]).setValuesAtTimes(T, v); }
cam.property('ADBE Camera Options Group').property('ADBE Camera Zoom').setValuesAtTimes(T, D.zoom);
for (k in D.points) { var n = c.layers.addNull(); n.name = k; n.threeDLayer = true; n.property('ADBE Transform Group').property('ADBE Anchor Point').setValue([50, 50, 0]); n.property('ADBE Transform Group').property('ADBE Position').setValuesAtTimes(T, D.points[k]); }
app.endUndoGroup(); return c.name; })();""" % json.dumps({'w': w, 'h': h, 'fps': FPS, 'n': f1 - f0 + 1, 'pos': pos, 'rot': rot, 'zoom': zoom, 'points': pt})
    pathlib.Path(out_jsx).write_text(body, encoding='utf8')


def model(path):
    "client or generated 3D file (.glb .gltf .obj .fbx .stl) under one empty that you move, turn and scale"
    old = set(D.objects); p = str(pathlib.Path(path).resolve()); e = p.lower().rsplit('.', 1)[-1]
    {'glb': bpy.ops.import_scene.gltf, 'gltf': bpy.ops.import_scene.gltf, 'fbx': bpy.ops.import_scene.fbx, 'obj': bpy.ops.wm.obj_import, 'stl': bpy.ops.wm.stl_import}[e](filepath=p)
    new = [o for o in D.objects if o not in old]; root = link(D.objects.new('model', None))
    for o in new:
        if o.parent is None:
            o.parent = root
    return root


# ---------------------------------------------------------------- render
def run():
    "renders the missing frames; --budget N = stop by itself after N seconds (render.py then gives the lock back and comes again)"
    began, budget = time.time(), opt('--budget', 0.)
    sc = bpy.context.scene; OUT.mkdir(parents=True, exist_ok=True)
    if '--save' in A:
        bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(opt('--save', '')).resolve()), copy=True)
    for f in frames(A[1]):
        p = OUT / f'f{f:04d}.png'
        if p.exists():
            continue
        if budget and time.time() - began > budget:
            print('BUDGET', flush=True); return
        t = time.time(); tmp = OUT / f'_part_{f:04d}.png'; sc.frame_set(f); sc.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        os.replace(tmp, p)                                                       # a killed render never leaves half a picture under the real name
        print(f'FRAME {f} {time.time() - t:.2f}', flush=True)
