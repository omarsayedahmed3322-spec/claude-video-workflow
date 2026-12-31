"""bl_fluid.py - liquid and smoke for a scene script (Blender's own Mantaflow, baked from the command line, no window). Used after `from bl_kit import *`.

    from bl_fluid import *
    def build():                                             # runs once, only when the cache is not there
        dom = domain('LIQUID', size=(2, 2, 3), at=(0, 0, 0), res=128)
        pour(ball(.12, (0, 0, 2.6)), 'LIQUID', speed=(0, 0, -6), stop=45); wall_of(glass)
        return dom
    dom = fluid(W / 'pour', build, 1, 90)                    # bakes, or takes the baked one; then give it a material

Sizes: work at 10 x the real size (a 12 cm glass = 1.2) and call real(10), so it falls as fast as the small real thing does.
The bake is saved with its domain in <folder>/baked.blend, so render.py can stop and go on. Delete the folder after changing the physics."""
from bl_kit import *
import shutil


def real(times, slow=1.):
    "the scene is built `times` bigger than life: gravity grows with it, or a glass of juice pours like a waterfall in slow motion. slow = 4 is a slow-motion camera (120 fps played at 30): a splash is over in half a second, so ads always slow it"
    g = 9.81 * times / slow ** 2; bpy.context.scene.gravity = (0, 0, -g); return g


def domain(kind, size, at=(0, 0, 0), res=96, mesh=2, noise=0, dissolve=0, surface=0.):
    "the box the fluid lives in, standing on `at`. kind LIQUID or GAS, res = cells on the longest side (time grows with its cube)"
    m = mat('fluid', '#FFFFFF'); o = box(size, m, 0); o.location = at; k = o.modifiers.new('fluid', 'FLUID'); k.fluid_type = 'DOMAIN'; d = k.domain_settings; d.domain_type = kind; d.resolution_max = res; d.cache_type = 'ALL'; d.use_adaptive_timesteps = True; d.timesteps_min, d.timesteps_max = 2, 8
    if kind == 'LIQUID':
        d.use_mesh = True; d.mesh_scale = mesh; d.use_speed_vectors = True; d.surface_tension = surface
        for s in ('front', 'back', 'left', 'right', 'top', 'bottom'):
            setattr(d, f'use_collision_border_{s}', False)
    else:
        d.use_noise = noise > 0; d.noise_scale = max(1, noise)
        if dissolve:
            d.use_dissolve_smoke = True; d.dissolve_speed = dissolve; d.use_dissolve_smoke_log = True
    return o


def ball(r, at):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=24, ring_count=12); return bpy.context.object


def pour(o, kind, speed=(0, 0, 0), stop=None, density=1., heat=1., behavior='INFLOW', first=1):
    "o becomes the source; speed in the scene's units a second; stop = frame it ends on; behavior GEOMETRY = a body of liquid that is there from the start"
    k = o.modifiers.new('fluid', 'FLUID'); k.fluid_type = 'FLOW'; f = k.flow_settings; f.flow_type = kind; f.flow_behavior = behavior; o.hide_render = True
    if any(speed):
        f.use_initial_velocity = True; f.velocity_coord = [v / FPS for v in speed]
    if kind == 'SMOKE':
        f.density = density; f.temperature = heat
    if stop and behavior == 'INFLOW':
        for fr, on in ((first, True), (stop, True), (stop + 1, False)):
            f.use_inflow = on; f.keyframe_insert('use_inflow', frame=fr)
    return o


def wall_of(o, thick=.02):
    "o holds the fluid back (glass, product, table)"
    k = o.modifiers.new('fluid', 'FLUID'); k.fluid_type = 'EFFECTOR'; e = k.effector_settings; e.effector_type = 'COLLISION'; e.surface_distance = thick; e.use_plane_init = False; e.subframes = 2; return o


def fluid(folder, build, f0, f1):
    folder = pathlib.Path(folder).resolve(); done = folder / 'baked.blend'; sc = bpy.context.scene; sc.frame_start, sc.frame_end = f0, f1
    if done.exists():
        with D.libraries.load(str(done)) as (src, dst):
            dst.objects = ['FLUID_DOMAIN']
        o = link(dst.objects[0]); print('fluid taken from the cache', flush=True); return _smoke(o, folder, f0, f1)
    shutil.rmtree(folder, ignore_errors=True); folder.mkdir(parents=True); o = build(); o.name = 'FLUID_DOMAIN'; d = o.modifiers['fluid'].domain_settings; d.cache_directory = str(folder); d.cache_frame_start, d.cache_frame_end = f0, f1; bpy.context.view_layer.update(); t = time.time()
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.context.view_layer.objects.active = o; r = bpy.ops.fluid.bake_all()
    print(f'BAKE {r} {time.time() - t:.0f} s for {f1 - f0 + 1} frames', flush=True); bpy.ops.wm.save_as_mainfile(filepath=str(done), copy=True); return _smoke(o, folder, f0, f1)


def _smoke(o, folder, f0, f1):
    "smoke is read back from its .vdb files as a plain volume: rendered through the domain it came out empty in 5.3.1 without a window"
    d = o.modifiers['fluid'].domain_settings
    if d.domain_type != 'GAS':
        return o
    v = D.volumes.new('smoke'); n = folder / 'noise' / f'fluid_noise_{f0:04d}.vdb'; n = n if d.use_noise and n.exists() else folder / 'data' / f'fluid_data_{f0:04d}.vdb'; v.filepath = str(n); v.is_sequence = True; v.frame_start = f0; v.frame_duration = f1 - f0 + 1; v.frame_offset = f0 - 1; v.sequence_mode = 'CLIP'
    k = link(D.objects.new('smoke', v)); bpy.context.view_layer.update(); k.location = o.matrix_world @ Vector(o.bound_box[0]); o.hide_render = True; return k


def liquid_mat(o, col, clear=.0, rough=.05, ior=1.35):
    "col = colour, clear 0 = milk, paint, chocolate; 1 = water; .85 + a deep colour = juice, tea, coffee against the light"
    m, t, b = _m('liquid'); i = b.inputs; i['Base Color'].default_value = lin(col); i['Roughness'].default_value = rough; i['IOR'].default_value = ior; i['Transmission Weight'].default_value = clear; o.data.materials.clear(); o.data.materials.append(m); return m


def smoke_mat(o, density=5., col='#FFFFFF', glow=0.):
    n = 'density_noise' if o.type == 'VOLUME' and 'fluid_noise' in o.data.filepath else 'density'                       # the finer file has another name for it
    m = D.materials.new('smoke'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumePrincipled'); u = t.nodes.new('ShaderNodeOutputMaterial'); v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = lin(col); v.inputs['Anisotropy'].default_value = .3; v.inputs['Emission Strength'].default_value = glow; v.inputs['Density Attribute'].default_value = n
    t.links.new(v.outputs[0], u.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m); c = bpy.context.scene.cycles; c.volume_bounces = 2; return m


def steam(at, w=.5, h=1.6, density=2.2, speed=.55, twist=1.6, col='#FFFFFF', seed=0.):
    """steam over a cup, or a wisp of smoke, with no simulation: noise that climbs through a soft column. Nothing to bake, any frame alone, loops never jump.
    at = middle of the liquid surface, w = width of the cup, h = how high it reaches, speed = metres a second"""
    o = box((w * 2.4, w * 2.4, h), None or mat('x', '#FFFFFF'), 0); o.location = at; m = D.materials.new('steam'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    def math_(op, a, b=None, c=None, clampit=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clampit
        for k, v in enumerate((a, b, c)):
            if v is not None:
                L(v, n.inputs[k]) if hasattr(v, 'is_output') else setattr(n.inputs[k], 'default_value', v)
        return n.outputs[0]
    g = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Object'], s.inputs[0]); X, Y, Z = s.outputs; up = math_('DIVIDE', Z, h)
    tm = N('ShaderNodeValue'); bake(m.node_tree, f'nodes["{tm.name}"].outputs[0].default_value', lambda q: q * speed + seed, 0, 20); T = tm.outputs[0]; climb = math_('SUBTRACT', Z, T)
    def noise(scale, zmul, detail, off):
        c = N('ShaderNodeCombineXYZ'); L(math_('ADD', X, off), c.inputs[0]); L(Y, c.inputs[1]); L(math_('MULTIPLY', climb, zmul), c.inputs[2]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale / w; n.inputs['Detail'].default_value = detail; L(c.outputs[0], n.inputs['Vector']); return n.outputs[0]
    sway = math_('MULTIPLY', up, w * twist); dx = math_('MULTIPLY', math_('SUBTRACT', noise(.55, .8, 1, 3.1), .5), sway); dy = math_('MULTIPLY', math_('SUBTRACT', noise(.55, .8, 1, 9.7), .5), sway)
    x, y = math_('SUBTRACT', X, dx), math_('SUBTRACT', Y, dy); r = math_('SQRT', math_('ADD', math_('MULTIPLY', x, x), math_('MULTIPLY', y, y))); edge = math_('MULTIPLY_ADD', up, w * .25, w * .32); body = math_('SUBTRACT', 1., math_('DIVIDE', r, edge), clampit=True)
    wisps = math_('MULTIPLY', math_('SUBTRACT', noise(1.5, .45, 5, 0.), .5, clampit=True), 6.); fade = math_('MULTIPLY', math_('MULTIPLY', up, 9., clampit=True), math_('POWER', math_('SUBTRACT', 1., up, clampit=True), 1.3)); den = math_('MULTIPLY', math_('MULTIPLY', math_('MULTIPLY', body, wisps), fade), density / w)
    v = N('ShaderNodeVolumePrincipled'); L(den, v.inputs['Density']); v.inputs['Color'].default_value = lin(col); v.inputs['Anisotropy'].default_value = .35; u = N('ShaderNodeOutputMaterial'); L(v.outputs[0], u.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m); return o


def _m(name):
    import bl_kit; return bl_kit._mat(name)


def lathe(profile, m, n=96):
    """round solid from (radius, height) points: cup, glass, bottle, bowl. Go up the outside, over the rim and down the inside.
    Its corners stay sharp: smoothed across them, glass comes out black"""
    v = [(r * math.cos(a), r * math.sin(a), z) for r, z in profile for a in (i / n * math.tau for i in range(n))]; k = len(profile)
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    me = D.meshes.new('lathe'); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35)); o = link(D.objects.new('lathe', me)); bpy.context.view_layer.update(); return o
