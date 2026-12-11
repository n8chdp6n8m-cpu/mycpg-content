# Blender 5.3 (pip bpy) script: detailed 3D illustrations, one per section, transparent PNG.
# Usage: /opt/bpyenv/bin/python scenes3d_v2.py OUTDIR [scene ...]   env: SAMPLES, RES
import bpy, bmesh, math, sys, os, random
from mathutils import Vector

OUT = sys.argv[1]; WANT = sys.argv[2:]
os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FONT_MED = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
R = math.radians

# ---------------------------------------------------------------- setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 160))
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10; sc.cycles.glossy_bounces = 6
    sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get("RES", 1000))
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w
    nt = w.node_tree; nodes = nt.nodes
    bg = nodes["Background"]
    # soft studio gradient: brighter from above
    tc = nodes.new("ShaderNodeTexCoord"); sep = nodes.new("ShaderNodeSeparateXYZ"); ramp = nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (0.55, 0.6, 0.65, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.55
    return sc

def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def mat(name, color, rough=0.35, metal=0.0, coat=0.0, transm=0.0, emit=None, emit_str=0.0,
        sss=0.0, ior=1.45, bump=0.0, bump_scale=60.0, thin_film=0.0, sheen=0.0, wave_bump=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*color, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = 0.06
    I["Transmission Weight"].default_value = transm; I["IOR"].default_value = ior
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (0.6, 0.2, 0.15); I["Subsurface Scale"].default_value = 0.08
    if emit: I["Emission Color"].default_value = (*emit, 1); I["Emission Strength"].default_value = emit_str
    if thin_film: I["Thin Film Thickness"].default_value = thin_film
    if sheen: I["Sheen Weight"].default_value = sheen
    if bump or wave_bump:
        bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = bump or wave_bump
        if wave_bump:
            tex = nt.nodes.new("ShaderNodeTexWave"); tex.inputs["Scale"].default_value = bump_scale
            tex.inputs["Distortion"].default_value = 0.0
        else:
            tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = bump_scale
        nt.links.new(tex.outputs["Fac"], bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], I["Normal"])
    return m

def finish(o, m=None, smooth=True, bevel=0.0, seg=4, subsurf=0, angle=None):
    if m is not None and hasattr(o.data, "materials"): o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = "ANGLE"
        md.harden_normals = False
    if subsurf:
        md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = subsurf
    if smooth and o.type == "MESH":
        if angle:
            try: bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_auto_smooth(angle=R(angle))
            except Exception: o.data.shade_smooth()
        else: o.data.shade_smooth()
    return o

def cube(loc, size, m, bevel=0.06, rot=(0, 0, 0), seg=5):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel=bevel, seg=seg)

def cyl(loc, r, depth, m, rot=(0, 0, 0), bevel=0.0, verts=96, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    return finish(bpy.context.object, m, bevel=bevel, seg=4, smooth=smooth)

def sphere(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=96, ring_count=48)
    o = bpy.context.object; o.scale = scale; return finish(o, m)

def lathe(profile, m, loc=(0, 0, 0), segs=96, subsurf=1, rot=(0, 0, 0), name="lathe"):
    """profile: list of (radius, z) bottom->top; radius 0 closes at the axis."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for r_, z in profile:
        if r_ <= 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r_ * math.cos(2 * math.pi * i / segs), r_ * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1:
            for i in range(segs): bm.faces.new((a[0], b[i], b[(i + 1) % segs]))
        elif len(b) == 1:
            for i in range(segs): bm.faces.new((a[(i + 1) % segs], a[i], b[0]))
        else:
            for i in range(segs): bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return finish(o, m, subsurf=subsurf)

def curve(points, m, bevel=0.05, loc=(0, 0, 0), smooth_pts=True, res=24, cyclic=False):
    cd = bpy.data.curves.new("c", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = bevel; cd.bevel_resolution = 6
    cd.resolution_u = res
    if smooth_pts:
        sp = cd.splines.new("NURBS"); sp.points.add(len(points) - 1)
        for i, p in enumerate(points): sp.points[i].co = (*p, 1)
        sp.use_endpoint_u = not cyclic; sp.order_u = 4 if len(points) >= 4 else len(points); sp.use_cyclic_u = cyclic
    else:
        sp = cd.splines.new("POLY"); sp.points.add(len(points) - 1)
        for i, p in enumerate(points): sp.points[i].co = (*p, 1)
        sp.use_cyclic_u = cyclic
    cd.use_fill_caps = True
    o = bpy.data.objects.new("curve", cd); bpy.context.collection.objects.link(o); o.location = loc
    cd.materials.append(m); return o

def text(body, loc, size, m, rot=(R(90), 0, 0), extrude=0.03, align="CENTER", font=FONT):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object
    o.data.body = body; o.data.size = size; o.data.extrude = extrude
    o.data.bevel_depth = min(extrude * 0.3, 0.012); o.data.bevel_resolution = 3
    o.data.align_x = align; o.data.align_y = "CENTER"
    o.data.font = bpy.data.fonts.load(font, check_existing=True)
    o.data.materials.append(m); return o

def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    e = bpy.data.objects.new("grp", None); bpy.context.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = (scale,) * 3
    return e

def boolean(target, cutter, op="DIFFERENCE"):
    md = target.modifiers.new("bool", "BOOLEAN"); md.object = cutter; md.operation = op; md.solver = "EXACT"
    cutter.hide_render = True; cutter.hide_viewport = True
    return target

def ground():
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); g = bpy.context.object
    g.is_shadow_catcher = True

def rig(target=(0, 0, 0.8), dist=7.5, elev=18, azim=-28, lens=60, key=1000, warm=True):
    sc = bpy.context.scene
    e = bpy.data.objects.new("tgt", None); sc.collection.objects.link(e); e.location = target
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    el, az = R(elev), R(azim)
    cam.location = (target[0] + dist * math.cos(el) * math.sin(az), target[1] - dist * math.cos(el) * math.cos(az), target[2] + dist * math.sin(el))
    cam.data.lens = lens
    c = cam.constraints.new("TRACK_TO"); c.target = e; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    def area(loc, energy, size, color):
        bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
        l.data.energy = energy; l.data.shape = "RECTANGLE"; l.data.size = size; l.data.size_y = size * 0.6; l.data.color = color
        t = l.constraints.new("TRACK_TO"); t.target = e; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    area((-5, -6, 7), key, 5, (1.0, 0.97, 0.93) if warm else (1, 1, 1))     # key softbox
    area((6, -4, 3), key * 0.35, 6, (0.85, 0.92, 1.0))                     # fill
    area((1, 6, 6), key * 0.8, 4, (1.0, 1.0, 1.0))                          # rim
    area((0, -3, -0.2), key * 0.08, 6, (1, 1, 1))                           # low bounce

# ---------------------------------------------------------------- palette
RED, RED2, CRIMSON = hexc("#D93A3A"), hexc("#A8232E"), hexc("#7E1424")
TEAL, TEAL2, TEAL_D = hexc("#0A8FA8"), hexc("#27B3A6"), hexc("#06627A")
NAVY = hexc("#12324A"); WHITE = hexc("#F5F6F8"); AMBER = hexc("#F2A93B"); GREEN = hexc("#36A96A")
SILVER = hexc("#D5D9DF"); DARK = hexc("#151B24"); BLUEV = hexc("#3E5FA8"); YEL = hexc("#F4D35E")

CHROME = lambda: mat("chrome", SILVER, 0.12, metal=1.0)
GLASS = lambda n="glass": mat(n, (0.97, 0.99, 1.0), 0.02, transm=1.0, ior=1.47)

# ================================================================ scenes
def scene_heart():
    # stylised heart body with anatomical great vessels
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=128, ring_count=96)
    o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co; rxz = math.hypot(x, z); t = math.atan2(x, z)
        px = math.sin(t) ** 3
        pz = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
        v.co = Vector((px * rxz, y * 0.62 * (0.55 + 0.45 * rxz), pz * rxz))
    heart_m = mat("heart", RED, 0.32, coat=0.8, sss=0.25, bump=0.08, bump_scale=8)
    finish(o, heart_m, subsurf=1); o.location = (0, 0, 2.0); o.scale = (1.15,) * 3; o.rotation_euler = (0, R(-12), 0)
    aorta_m = mat("aorta", CRIMSON, 0.3, coat=0.6, sss=0.2)
    vein_m = mat("vein", BLUEV, 0.32, coat=0.6, sss=0.2)
    # aortic arch + branches
    curve([(0.0, 0.0, 2.75), (0.0, 0.05, 3.2), (-0.15, 0.2, 3.55), (-0.55, 0.35, 3.6), (-0.8, 0.45, 3.3), (-0.85, 0.5, 2.9)], aorta_m, 0.19)
    for x, h in ((-0.12, 4.05), (-0.38, 4.1), (-0.62, 3.95)):
        curve([(x, 0.3, 3.55), (x, 0.3, 3.75), (x - 0.04, 0.3, h)], aorta_m, 0.06)
    # pulmonary trunk
    curve([(0.3, -0.2, 2.7), (0.38, -0.2, 3.05), (0.62, -0.05, 3.25), (0.9, 0.1, 3.2)], vein_m, 0.15)
    # superior vena cava
    curve([(0.55, 0.3, 2.6), (0.6, 0.3, 3.0), (0.62, 0.3, 3.65)], vein_m, 0.13)
    # ECG waveform ring
    pts = []
    for i in range(240):
        a = 2 * math.pi * i / 240; ph = (i % 60) / 60
        spike = 0.0
        if 0.40 < ph < 0.44: spike = -0.08
        elif 0.44 < ph < 0.50: spike = 0.42 * math.sin((ph - 0.44) / 0.06 * math.pi)
        elif 0.50 < ph < 0.54: spike = -0.12
        elif 0.65 < ph < 0.80: spike = 0.1 * math.sin((ph - 0.65) / 0.15 * math.pi)
        rr = 2.15
        pts.append((rr * math.cos(a), rr * math.sin(a) * 0.32, 2.05 + spike + rr * math.sin(a) * 0.12))
    curve(pts, mat("ecg", TEAL2, 0.2, emit=hexc("#5FF0DF"), emit_str=2.5), 0.03, smooth_pts=False, cyclic=True)
    ground(); rig((0, 0, 2.15), 9.6, 10, -18, lens=60)

def scene_monitor():
    plast = mat("plast", WHITE, 0.32, coat=0.3, bump=0.02, bump_scale=300)
    # body with slanted top face
    me = bpy.data.meshes.new("body"); bm = bmesh.new()
    W_, D_, Hf, Hb = 2.6, 1.9, 0.75, 1.25
    pts = [(-W_/2, -D_/2, 0), (W_/2, -D_/2, 0), (W_/2, D_/2, 0), (-W_/2, D_/2, 0),
           (-W_/2, -D_/2, Hf), (W_/2, -D_/2, Hf), (W_/2, D_/2, Hb), (-W_/2, D_/2, Hb)]
    v = [bm.verts.new(p) for p in pts]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f])
    bm.normal_update(); bm.to_mesh(me); bm.free()
    body = bpy.data.objects.new("body", me); bpy.context.collection.objects.link(body)
    finish(body, plast, bevel=0.22, seg=8, smooth=False); body.data.shade_smooth()
    slope = math.atan2(Hb - Hf, D_)
    def on_top(x, yfrac, lift=0.0):
        y = -D_/2 + D_ * yfrac; z = Hf + (Hb - Hf) * yfrac + lift
        return (x, y, z)
    # screen panel
    rot = (slope, 0, 0)
    cube(on_top(0, 0.58, 0.02), (2.05, 1.05, 0.06), mat("bezel", DARK, 0.35, coat=0.2), bevel=0.05, rot=rot)
    cube(on_top(0, 0.58, 0.05), (1.85, 0.9, 0.02), mat("lcd", hexc("#0E2235"), 0.4, emit=hexc("#0B2A40"), emit_str=0.6), bevel=0.01, rot=rot)
    digit = mat("digit", hexc("#E8FBFF"), 0.3, emit=hexc("#BFF6FF"), emit_str=6.0)
    lab = mat("lab", hexc("#7FD6E8"), 0.3, emit=hexc("#9FE6F5"), emit_str=4.0)
    trot = (slope, 0, 0)
    def tp(x, yfrac, s, body_, m, align="CENTER", font=FONT):
        t = text(body_, on_top(x, yfrac, 0.065), s, m, rot=trot, extrude=0.004, align=align, font=font)
        return t
    tp(0.25, 0.73, 0.38, "142", digit); tp(0.25, 0.47, 0.38, "92", digit)
    tp(-0.62, 0.76, 0.14, "SYS", lab, font=FONT_MED); tp(-0.62, 0.68, 0.09, "mmHg", lab, font=FONT_MED)
    tp(-0.62, 0.50, 0.14, "DIA", lab, font=FONT_MED); tp(-0.62, 0.42, 0.09, "mmHg", lab, font=FONT_MED)
    tp(0.7, 0.28, 0.12, "PULSE 72", lab, font=FONT_MED)
    # buttons on the front lip
    cyl(on_top(0.0, 0.12, 0.02), 0.2, 0.08, mat("start", TEAL, 0.25, coat=0.8), rot=rot, bevel=0.03)
    for x in (-0.65, 0.65):
        b = cyl(on_top(x, 0.12, 0.01), 0.11, 0.06, mat("btn", hexc("#C9CED6"), 0.3), rot=rot, bevel=0.02); b.scale = (1.6, 1, 1)
    # side port + tube + cuff
    cyl((1.35, 0.3, 0.55), 0.09, 0.15, CHROME(), rot=(0, R(90), 0))
    tube = mat("tube", hexc("#2A3B4D"), 0.45)
    curve([(1.42, 0.3, 0.55), (1.9, 0.3, 0.6), (2.5, 0.0, 0.45), (2.7, -0.6, 0.35), (2.55, -1.1, 0.5)], tube, 0.055)
    fabric = mat("cuff", NAVY, 0.75, wave_bump=0.25, bump_scale=120, sheen=0.4)
    cuff = lathe([(0.62, -0.42), (0.66, -0.4), (0.66, 0.4), (0.62, 0.42), (0.55, 0.42), (0.55, -0.42), (0.62, -0.42)], fabric,
                 loc=(2.35, -1.25, 0.42), subsurf=1, rot=(0, R(90), R(18)))
    cuff.scale = (1, 1.15, 1)
    velcro = mat("velcro", hexc("#D9DDE3"), 0.9, bump=0.4, bump_scale=400)
    v2 = lathe([(0.665, -0.18), (0.675, -0.18), (0.675, 0.18), (0.665, 0.18)], velcro, loc=(2.35, -1.25, 0.42), subsurf=0, rot=(0, R(90), R(18)))
    v2.scale = (1, 1.15, 1)
    ground(); rig((0.95, -0.3, 0.75), 9.4, 22, -20, lens=62)

def scene_bars():
    base = mat("base", WHITE, 0.25, coat=0.6)
    cyl((0, 0, 0.1), 2.6, 0.2, base, bevel=0.06)
    cyl((0, 0, 0.23), 2.45, 0.06, mat("ring", hexc("#E6EBF0"), 0.3), bevel=0.02)
    cols = (GREEN, AMBER, RED)
    for i, (h, c) in enumerate(zip((1.1, 1.9, 2.8), cols)):
        x = -1.3 + i * 1.3
        shell = cube((x, 0, 0.26 + h / 2), (0.95, 0.95, h), mat(f"glass{i}", (0.97, 0.99, 1.0), 0.03, transm=1.0), bevel=0.14, seg=6)
        cube((x, 0, 0.26 + (h - 0.12) / 2 + 0.03), (0.78, 0.78, h - 0.12), mat(f"core{i}", c, 0.25, coat=0.6, sss=0.3), bevel=0.1, seg=5)
        text(str(i + 1), (x, 0, 0.26 + h + 0.55), 0.6, mat(f"n{i}", c, 0.3, coat=0.5), rot=(R(90), 0, R(0)), extrude=0.08)
        text(("140–159", "160–179", "≥180")[i], (x, -0.5, 0.26 + 0.25), 0.16, mat(f"lt{i}", WHITE, 0.3), extrude=0.01, font=FONT_MED)
    arrow = mat("arrow", NAVY, 0.3, coat=0.6)
    curve([(-2.2, -0.9, 0.9), (-1.2, -0.9, 1.4), (0.0, -0.9, 2.2), (1.0, -0.9, 3.3), (1.6, -0.9, 4.0)], arrow, 0.06)
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, depth=0.45, location=(1.72, -0.9, 4.2), rotation=(0, R(35), 0), vertices=64)
    finish(bpy.context.object, arrow)
    ground(); rig((0, 0, 1.9), 10.0, 14, -22, lens=60)

def scene_lab():
    rack_m = mat("rack", TEAL, 0.35, coat=0.4)
    top = cube((0, 0.3, 1.2), (3.4, 0.9, 0.12), rack_m, bevel=0.04)
    cube((0, 0.3, 0.06), (3.4, 0.9, 0.12), rack_m, bevel=0.04)
    for x in (-1.6, 1.6): cube((x, 0.3, 0.63), (0.12, 0.8, 1.05), rack_m, bevel=0.03)
    liquids = [(YEL, "urine", NAVY), (RED2, "blood", hexc("#7B3FBF")), (hexc("#F0B6C8"), "serum", hexc("#E5C02A")), (hexc("#9FD0F5"), "edta", hexc("#2E7DD7"))]
    for i, (lc, nm, capc) in enumerate(liquids):
        x = -1.15 + i * 0.77
        prof = [(0, 0.2), (0.12, 0.23), (0.2, 0.32), (0.24, 0.48), (0.24, 2.3), (0.26, 2.32), (0.26, 2.36), (0.22, 2.36), (0.22, 0.48), (0.18, 0.34), (0.1, 0.27), (0, 0.25)]
        lathe(prof, GLASS(f"tube{i}"), loc=(x, 0.3, 0), subsurf=1)
        lv = 1.25 + (i % 2) * 0.35
        lathe([(0, 0.255), (0.1, 0.275), (0.17, 0.35), (0.215, 0.5), (0.215, lv), (0, lv)], mat(f"liq{i}", lc, 0.1, transm=0.6, sss=0.4, ior=1.34), loc=(x, 0.3, 0), subsurf=1)
        lathe([(0, 2.25), (0.25, 2.25), (0.27, 2.3)] + [(0.27 + (0.02 if k % 2 else 0), 2.32 + k * 0.035) for k in range(10)] + [(0.25, 2.7), (0.2, 2.73), (0, 2.73)],
              mat(f"cap{i}", capc, 0.35, coat=0.3), loc=(x, 0.3, 0), subsurf=1, segs=64)
        cube((x, 0.06, 1.55), (0.36, 0.01, 0.55), mat(f"label{i}", WHITE, 0.6), bevel=0.0)
    # urine dipstick
    strip = cube((0.9, -1.1, 0.03), (1.9, 0.18, 0.02), mat("strip", WHITE, 0.6), bevel=0.005, rot=(0, 0, R(-12)))
    pads = [hexc(c) for c in ("#F2E35A", "#8FD18C", "#E4A35A", "#9B7BD1", "#5AB0E4", "#E46A8A")]
    for k, c in enumerate(pads):
        d = -0.55 + k * 0.22
        cube((0.9 + d * math.cos(R(-12)), -1.1 + d * math.sin(R(-12)), 0.05), (0.14, 0.14, 0.02), mat(f"pad{k}", c, 0.7), bevel=0.003, rot=(0, 0, R(-12)))
    # ECG tablet
    cube((-1.0, -1.25, 0.06), (2.2, 1.3, 0.1), mat("tab", DARK, 0.15, coat=1), bevel=0.08)
    cube((-1.0, -1.25, 0.115), (2.0, 1.1, 0.01), mat("tabscr", hexc("#0D1A12"), 0.2, emit=hexc("#0B2214"), emit_str=0.6), bevel=0.0)
    gridm = mat("grid", hexc("#1F5A35"), 0.5, emit=hexc("#1F5A35"), emit_str=0.8)
    for gx in range(-9, 10): cube((-1.0 + gx * 0.1, -1.25, 0.122), (0.006, 1.06, 0.002), gridm, bevel=0)
    for gy in range(-5, 6): cube((-1.0, -1.25 + gy * 0.1, 0.122), (1.96, 0.006, 0.002), gridm, bevel=0)
    pts = []
    for i in range(200):
        t = i / 199; xx = -1.95 + 1.9 * t; ph = (t * 3) % 1; yv = 0
        if 0.10 < ph < 0.18: yv = 0.06 * math.sin((ph - 0.1) / 0.08 * math.pi)
        elif 0.26 < ph < 0.28: yv = -0.06
        elif 0.28 < ph < 0.32: yv = 0.38 * math.sin((ph - 0.28) / 0.04 * math.pi)
        elif 0.32 < ph < 0.35: yv = -0.1
        elif 0.5 < ph < 0.64: yv = 0.1 * math.sin((ph - 0.5) / 0.14 * math.pi)
        pts.append((xx, -1.3 + yv, 0.13))
    curve(pts, mat("trace", hexc("#6CFF9A"), 0.3, emit=hexc("#6CFF9A"), emit_str=5), 0.012, smooth_pts=False)
    ground(); rig((0, -0.35, 1.0), 9.0, 30, -18, lens=58)

def scene_lifestyle():
    # salt shaker (glass body, salt, chrome cap with holes)
    g = lathe([(0, 0), (0.42, 0), (0.46, 0.05), (0.48, 0.3), (0.42, 1.0), (0.4, 1.35), (0.41, 1.4), (0, 1.4)], GLASS("shaker"), loc=(-1.3, 0.2, 0))
    lathe([(0, 0.04), (0.42, 0.04), (0.44, 0.3), (0.4, 0.85), (0, 0.85)], mat("salt", WHITE, 0.9, bump=0.6, bump_scale=200, sss=0.3), loc=(-1.3, 0.2, 0))
    cap = lathe([(0.41, 1.35), (0.43, 1.38), (0.43, 1.62), (0.38, 1.72), (0.2, 1.78), (0, 1.79)], CHROME(), loc=(-1.3, 0.2, 0))
    holes = mat("hole", DARK, 0.6)
    for k in range(7):
        a = 2 * math.pi * k / 6; rr = 0 if k == 6 else 0.17
        cyl((-1.3 + rr * math.cos(a), 0.2 + rr * math.sin(a), 1.785), 0.035, 0.02, holes, verts=24)
    random.seed(4)
    for k in range(60):
        cube((-0.9 + random.uniform(-0.5, 0.6), -0.45 + random.uniform(-0.35, 0.3), 0.02), (0.035, 0.035, 0.035), mat("cr", WHITE, 0.1, transm=0.7), bevel=0.004, rot=(random.random(), random.random(), random.random()))
    # "no" sign
    nom = mat("no", RED, 0.25, coat=0.8)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.09, location=(-1.3, -0.45, 0.95), rotation=(R(90), 0, 0), major_segments=128, minor_segments=24)
    finish(bpy.context.object, nom)
    cube((-1.3, -0.45, 0.95), (1.95, 0.16, 0.16), nom, bevel=0.07, rot=(0, R(45), 0))
    # hex dumbbell
    rub = mat("rubber", hexc("#22272E"), 0.55, bump=0.05, bump_scale=150)
    knurl = mat("knurl", SILVER, 0.3, metal=1.0, bump=0.3, bump_scale=500)
    parts = [cyl((0, 0, 0), 0.08, 1.1, knurl, rot=(0, R(90), 0))]
    for s in (-1, 1):
        parts.append(cyl((s * 0.72, 0, 0), 0.33, 0.36, rub, rot=(0, R(90), 0), verts=6, bevel=0.04, smooth=False))
        parts.append(cyl((s * 0.53, 0, 0), 0.12, 0.05, CHROME(), rot=(0, R(90), 0)))
    group(parts, loc=(1.0, 0.25, 0.33), rot=(0, 0, R(-20)))
    # apple
    apple = lathe([(0, 0.06), (0.12, 0.02), (0.32, 0.05), (0.46, 0.2), (0.52, 0.42), (0.5, 0.62), (0.4, 0.78), (0.22, 0.82), (0.08, 0.74), (0, 0.7)],
                  mat("apple", hexc("#C8202E"), 0.22, coat=0.9, sss=0.15, bump=0.03, bump_scale=30), loc=(0.1, -1.15, 0), subsurf=2)
    curve([(0.1, -1.15, 0.72), (0.12, -1.15, 0.9), (0.17, -1.15, 1.02)], mat("stem", hexc("#5B3A1E"), 0.6), 0.025)
    leaf = sphere((0.3, -1.15, 0.98), 0.14, mat("leaf", hexc("#3FA34D"), 0.35, sss=0.3), scale=(1.5, 0.35, 0.6)); leaf.rotation_euler = (0, R(-25), 0)
    # sneaker-free: water bottle
    lathe([(0, 0), (0.28, 0), (0.3, 0.05), (0.3, 1.1), (0.22, 1.3), (0.13, 1.4), (0.13, 1.5), (0, 1.5)], mat("bottle", hexc("#BFE6FF"), 0.05, transm=0.95), loc=(2.0, -0.6, 0))
    lathe([(0, 0.02), (0.27, 0.02), (0.27, 0.8), (0, 0.8)], mat("water", hexc("#7CC8F2"), 0.05, transm=0.9, ior=1.33), loc=(2.0, -0.6, 0))
    lathe([(0.135, 1.45), (0.15, 1.46), (0.15, 1.68), (0.0, 1.7)], mat("bcap", TEAL, 0.3), loc=(2.0, -0.6, 0))
    ground(); rig((0.25, -0.2, 0.75), 9.0, 22, -12, lens=55)

def scene_pills():
    def capsule(loc, rot, c1, c2, r=0.27, L=1.15):
        m1 = mat("c1", c1, 0.22, coat=1.0); m2 = mat("c2", c2, 0.22, coat=1.0)
        prof_top = [(0.0, L / 2)] + [(r * math.sin(R(a)), L / 2 - r + r * math.cos(R(a))) for a in range(10, 91, 10)] + [(r, 0.0)]
        prof_bot = [(r * 1.02, -0.02)] + [(r * 1.02, -(L / 2 - r) + 0.06)] + [(r * 1.02 * math.sin(R(a)), -(L / 2 - r) - r * math.cos(R(a))) for a in range(90, -1, -10)]
        a = lathe(list(reversed(prof_top)), m1, subsurf=1); b = lathe(prof_bot, m2, subsurf=1)
        return group([a, b], loc, rot)
    capsule((-1.4, -0.4, 0.28), (0, R(90), R(25)), RED, WHITE)
    capsule((-0.3, -1.1, 0.28), (0, R(90), R(-40)), TEAL, WHITE)
    capsule((1.1, -0.6, 0.28), (0, R(90), R(70)), AMBER, NAVY)
    capsule((0.3, 0.3, 0.28), (0, R(90), R(5)), hexc("#7B61FF"), WHITE)
    capsule((-0.2, -0.3, 0.72), (R(25), R(75), R(50)), GREEN, WHITE)
    # scored tablets
    for i, (x, y, c) in enumerate(((-1.0, -1.5, WHITE), (0.9, -1.55, hexc("#FFD9D9")), (-1.9, 0.6, hexc("#DDEBFF")), (1.9, 0.3, WHITE), (0.35, -1.9, WHITE))):
        t = lathe([(0, 0), (0.28, 0), (0.33, 0.04), (0.34, 0.1), (0.33, 0.16), (0.28, 0.2), (0, 0.22)], mat(f"tab{i}", c, 0.55, bump=0.15, bump_scale=200), loc=(x, y, 0), subsurf=1)
        cut = cube((x, y, 0.235), (0.8, 0.035, 0.06), None, bevel=0); cut.rotation_euler = (0, 0, R(30 * i)); boolean(t, cut)
    # blister pack
    cube((0.2, 1.6, 0.04), (3.2, 1.5, 0.05), mat("foil", SILVER, 0.22, metal=1.0, bump=0.08, bump_scale=40), bevel=0.02)
    for r_ in range(2):
        for c_ in range(5):
            x, y = -1.25 + c_ * 0.72, 1.3 + r_ * 0.6
            sphere((x, y, 0.07), 0.24, mat("dome", (0.97, 0.99, 1.0), 0.04, transm=1.0), scale=(1, 1, 0.45))
            if not (r_ == 0 and c_ == 4): sphere((x, y, 0.1), 0.17, mat("pin", WHITE, 0.5), scale=(1, 1, 0.45))
    # amber pill bottle
    lathe([(0, 0), (0.55, 0), (0.6, 0.06), (0.6, 1.5), (0.52, 1.58), (0, 1.58)], mat("amber", hexc("#C0661C"), 0.05, transm=0.9, ior=1.5), loc=(2.0, 1.4, 0))
    lathe([(0.6, 1.5), (0.64, 1.52)] + [(0.64 + (0.015 if k % 2 else 0), 1.55 + k * 0.03) for k in range(12)] + [(0.6, 1.95), (0, 1.97)], mat("bcap", WHITE, 0.4), loc=(2.0, 1.4, 0), segs=96)
    lab = lathe([(0.605, 0.35), (0.605, 1.2)], mat("blabel", WHITE, 0.6), loc=(2.0, 1.4, 0), subsurf=0)
    text("Rx", (2.0, 1.4 - 0.62, 0.85), 0.32, mat("rx", TEAL_D, 0.4), extrude=0.01)
    ground(); rig((0.3, 0.1, 0.5), 8.6, 36, -14, lens=55)

def scene_target():
    board_y = 0
    side = mat("side", hexc("#2A2F38"), 0.5)
    cyl((0, board_y + 0.12, 1.9), 1.7, 0.24, side, rot=(R(90), 0, 0), bevel=0.04)
    cols = [RED, WHITE, RED, WHITE, RED]
    for i, c in enumerate(cols):
        r_ = 1.6 - i * 0.32
        cyl((0, board_y - 0.01 - i * 0.012, 1.9), r_, 0.04, mat(f"r{i}", c, 0.45, bump=0.1, bump_scale=120), rot=(R(90), 0, 0), bevel=0.01)
    # easel
    wood = mat("wood", hexc("#B07A47"), 0.5, wave_bump=0.08, bump_scale=8)
    for s in (-1, 1): cube((s * 0.7, 0.45, 0.85), (0.12, 0.12, 2.0), wood, bevel=0.02, rot=(R(-10), R(s * 12), 0))
    cube((0, 0.85, 0.95), (0.12, 0.12, 2.0), wood, bevel=0.02, rot=(R(28), 0, 0))
    def dart(tip, yaw, flight):
        steel = CHROME(); brass = mat("brass", hexc("#C9A227"), 0.25, metal=1.0, bump=0.3, bump_scale=300)
        parts = [lathe([(0, 0.0), (0.02, 0.05), (0.03, 0.5), (0, 0.5)], steel, subsurf=0),
                 lathe([(0.03, 0.5), (0.07, 0.6), (0.085, 0.8), (0.085, 1.05), (0.06, 1.2), (0.03, 1.25)], brass),
                 lathe([(0.03, 1.25), (0.035, 1.25), (0.03, 1.85), (0.0, 1.86)], mat("shaft", DARK, 0.3))]
        fm = mat("flight", flight, 0.35, coat=0.4)
        for a in (0, 90):
            me = bpy.data.meshes.new("fl"); bm = bmesh.new()
            vs = [bm.verts.new(p) for p in ((0, 0, 1.45), (0.26, 0, 1.6), (0.26, 0, 2.0), (0, 0, 1.92), (-0.26, 0, 2.0), (-0.26, 0, 1.6))]
            bm.faces.new(vs); bm.to_mesh(me); bm.free()
            f = bpy.data.objects.new("fl", me); bpy.context.collection.objects.link(f); f.rotation_euler = (0, 0, R(a))
            md = f.modifiers.new("sol", "SOLIDIFY"); md.thickness = 0.015; f.data.materials.append(fm); parts.append(f)
        g = group(parts, (0, 0, 0)); g.rotation_euler = (R(100), 0, R(yaw)); g.location = tip; g.scale = (0.95,) * 3
    dart((0.05, -0.05, 1.95), 18, TEAL)
    dart((0.4, -0.05, 2.15), 32, AMBER)
    dart((-0.55, -0.05, 1.55), -15, hexc("#7B61FF"))
    text("<140/90", (0, -0.2, 4.0), 0.62, mat("tt", NAVY, 0.25, coat=0.8), extrude=0.03)
    ground(); rig((0.1, 0, 2.15), 10.0, 10, -24, lens=58)

def scene_warning():
    def tri(r_, depth, m, y, z0=0.35):
        me = bpy.data.meshes.new("tri"); bm = bmesh.new()
        pts = [(-r_, 0.0), (r_, 0.0), (0.0, r_ * 1.72)]
        vf = [bm.verts.new((x, y - depth / 2, z + z0)) for x, z in pts]; vb = [bm.verts.new((x, y + depth / 2, z + z0)) for x, z in pts]
        bm.faces.new(vf[::-1]); bm.faces.new(vb)
        for i in range(3): bm.faces.new((vf[i], vf[(i + 1) % 3], vb[(i + 1) % 3], vb[i]))
        bm.normal_update(); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("tri", me); bpy.context.collection.objects.link(o)
        return finish(o, m, smooth=False, bevel=0.12, seg=8)
    tri(1.7, 0.3, mat("border", RED, 0.3, coat=0.8), 0)
    tri(1.3, 0.1, mat("inner", hexc("#FFF6E5"), 0.4), -0.17, z0=0.35 + 0.28)
    text("!", (0, -0.24, 1.55), 1.35, mat("ex", DARK, 0.3, coat=0.5), extrude=0.05)
    cyl((0, 0.25, 0.25), 0.07, 0.5, CHROME())
    # emergency beacon
    lathe([(0, 0), (0.55, 0), (0.58, 0.05), (0.58, 0.3), (0.5, 0.35), (0, 0.35)], mat("bbase", hexc("#2A2F38"), 0.35), loc=(2.1, -0.6, 0))
    lathe([(0.48, 0.34), (0.48, 0.9), (0.42, 1.15), (0.25, 1.3), (0, 1.33)], mat("dome", hexc("#FF2A2A"), 0.05, transm=0.92, ior=1.5), loc=(2.1, -0.6, 0))
    lathe([(0.12, 0.35), (0.12, 0.9), (0, 0.95)], mat("lamp", (1, 0.3, 0.2), 0.3, emit=(1, 0.15, 0.08), emit_str=25), loc=(2.1, -0.6, 0))
    bpy.ops.object.light_add(type="POINT", location=(2.1, -0.6, 0.75)); l = bpy.context.object; l.data.energy = 60; l.data.color = (1, 0.2, 0.1); l.data.shadow_soft_size = 0.1
    # heart with ECG spike
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=64); h = bpy.context.object
    for v in h.data.vertices:
        x, y, z = v.co; rxz = math.hypot(x, z); t = math.atan2(x, z)
        v.co = Vector((math.sin(t) ** 3 * rxz, y * 0.6 * (0.55 + 0.45 * rxz), (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * rxz))
    finish(h, mat("h2", RED, 0.3, coat=0.8, sss=0.2), subsurf=1); h.location = (-2.15, -1.2, 0.62); h.scale = (0.5,) * 3
    ground(); rig((0.0, 0, 1.4), 10.0, 12, -20, lens=58)

def scene_bulb():
    glass = mat("bulbglass", (1, 0.99, 0.96), 0.01, transm=1.0, ior=1.5)
    prof = [(0.32, 0.9), (0.36, 1.05), (0.55, 1.4), (0.82, 1.85), (0.9, 2.2), (0.82, 2.6), (0.55, 2.9), (0.25, 3.02), (0, 3.04)]
    lathe(prof, glass, subsurf=2)
    # filament supports + coil
    wire = mat("wire", SILVER, 0.2, metal=1.0)
    lathe([(0, 1.0), (0.12, 1.0), (0.1, 1.5), (0.05, 1.6), (0, 1.6)], mat("stem", (1, 1, 1), 0.02, transm=1.0), subsurf=1)
    for s in (-1, 1): curve([(s * 0.06, 0, 1.55), (s * 0.2, 0, 1.9), (s * 0.34, 0, 2.15)], wire, 0.012)
    coil = []
    for i in range(400):
        t = i / 399; x = -0.34 + 0.68 * t; a = t * 2 * math.pi * 16
        coil.append((x, 0.04 * math.cos(a), 2.18 + 0.04 * math.sin(a) + 0.08 * math.sin(t * math.pi)))
    curve(coil, mat("fil", (1, 0.7, 0.3), 0.3, emit=(1, 0.62, 0.25), emit_str=60), 0.012, smooth_pts=False)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 2.2)); l = bpy.context.object; l.data.energy = 120; l.data.color = (1, 0.75, 0.45); l.data.shadow_soft_size = 0.2
    # threaded base
    thread = [(0.33, 0.92)]
    for k in range(9): thread += [(0.36, 0.88 - k * 0.07), (0.32, 0.85 - k * 0.07)]
    thread += [(0.3, 0.25), (0.22, 0.2)]
    lathe(thread, mat("brass", hexc("#C8CBD0"), 0.2, metal=1.0), subsurf=1)
    lathe([(0.22, 0.2), (0.16, 0.12), (0, 0.1)], mat("glassblack", DARK, 0.2), subsurf=1)
    lathe([(0, 0.1), (0.1, 0.1), (0.08, 0.04), (0, 0.03)], mat("tip", hexc("#C8CBD0"), 0.2, metal=1.0), subsurf=1)
    # pedestal with iridescent pearls
    lathe([(0, -0.0), (1.9, 0), (1.95, 0.05), (1.95, 0.1), (1.85, 0.15), (0, 0.15)], mat("disc", TEAL, 0.3, coat=0.8), subsurf=1)
    for o in [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.name not in ("disc",)]:
        if o.location.z == 0 and o.data and o.name.startswith(("lathe", "curve")): o.location.z += 0.15
    pearl = mat("pearl", (0.96, 0.94, 0.92), 0.12, coat=1.0, thin_film=380)
    for a in (205, 245, 295, 335):
        sphere((1.45 * math.cos(R(a)), 1.45 * math.sin(R(a)), 0.4), 0.25, pearl)
    ground(); rig((0, 0, 1.55), 9.0, 14, -18, lens=58)

SCENES = {k[6:]: v for k, v in list(globals().items()) if k.startswith("scene_")}
for name in (WANT or SCENES):
    reset(); SCENES[name]()
    bpy.context.scene.render.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, flush=True)
