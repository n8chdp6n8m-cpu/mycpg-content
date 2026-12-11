# Blender script: renders one stylised 3D illustration per section (transparent PNG).
# Usage: blender -b -P scenes3d.py -- OUTDIR [scene ...]
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; WANT = argv[1:]
os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get('SAMPLES', 160))
    sc.cycles.use_denoising = False
    sc.cycles.filter_width = 1.2
    sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('RES', 1000))
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.85, 0.9, 0.95, 1); bg.inputs[1].default_value = 0.6
    return sc

def mat(name, color, rough=0.35, metal=0.0, coat=0.6, transm=0.0, emit=None, emit_str=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    def setin(names, v):
        for n in names:
            if n in b.inputs: b.inputs[n].default_value = v; return
    setin(["Base Color"], (*color, 1))
    setin(["Roughness"], rough); setin(["Metallic"], metal)
    setin(["Coat Weight", "Clearcoat"], coat); setin(["Coat Roughness", "Clearcoat Roughness"], 0.08)
    setin(["Transmission Weight", "Transmission"], transm)
    if transm: setin(["IOR"], 1.45)
    if emit:
        setin(["Emission Color", "Emission"], (*emit, 1)); setin(["Emission Strength"], emit_str)
    return m

def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def obj_set(o, m=None, smooth=True, bevel=0.0, seg=4, subsurf=0):
    if m:
        o.data.materials.clear() if hasattr(o.data, "materials") else None
        o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = "ANGLE"
    if subsurf:
        md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = subsurf
    if smooth and o.type == "MESH":
        for p in o.data.polygons: p.use_smooth = True
    return o

def cube(loc, size, m, bevel=0.08, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    obj_set(o, m, smooth=True, bevel=bevel, seg=5)
    return o

def cyl(loc, r, depth, m, rot=(0, 0, 0), bevel=0.0, verts=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; obj_set(o, m, smooth=True, bevel=bevel, seg=4)
    if bevel: o.data.use_auto_smooth = True if hasattr(o.data, "use_auto_smooth") else None
    return o

def sphere(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=64, ring_count=32)
    o = bpy.context.object; o.scale = scale; obj_set(o, m); return o

def text(body, loc, size, m, rot=(math.radians(90), 0, 0), extrude=0.04, align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object
    o.data.body = body; o.data.size = size; o.data.extrude = extrude
    o.data.bevel_depth = extrude * 0.25; o.data.bevel_resolution = 2
    o.data.align_x = align; o.data.align_y = "CENTER"
    try: o.data.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    o.data.materials.append(m); return o

def capsule(loc, r, length, m1, m2, rot):
    # two-tone capsule built from two half capsules
    parts = []
    for i, m in enumerate((m1, m2)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length / 2, location=(0, 0, (length / 4) * (1 if i == 0 else -1)), vertices=48)
        c = bpy.context.object; obj_set(c, m)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, (length / 2) * (1 if i == 0 else -1)), segments=48, ring_count=24)
        s = bpy.context.object; obj_set(s, m)
        parts += [c, s]
    e = bpy.data.objects.new("cap", None); bpy.context.collection.objects.link(e)
    for p in parts: p.parent = e
    e.location = loc; e.rotation_euler = rot
    return e

def heart_mesh(loc, size, m, depth=0.55):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=64, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co
        rxz = math.hypot(x, z); t = math.atan2(x, z)
        px = 16 * math.sin(t) ** 3 / 16
        pz = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
        v.co = Vector((px * rxz, y * depth * (0.6 + 0.4 * rxz), pz * rxz))
    obj_set(o, m, subsurf=1)
    o.location = loc; o.scale = (size, size, size)
    return o

def ground(z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, z)); g = bpy.context.object
    g.is_shadow_catcher = True
    return g

def lights_camera(target=(0, 0, 0.8), dist=7.5, elev=18, azim=-28, lens=55):
    sc = bpy.context.scene
    e = bpy.data.objects.new("tgt", None); sc.collection.objects.link(e); e.location = target
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    el, az = math.radians(elev), math.radians(azim)
    cam.location = (target[0] + dist * math.cos(el) * math.sin(az), target[1] - dist * math.cos(el) * math.cos(az), target[2] + dist * math.sin(el))
    cam.data.lens = lens
    c = cam.constraints.new("TRACK_TO"); c.target = e; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    def area(loc, energy, size, color=(1, 1, 1)):
        bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
        l.data.energy = energy; l.data.size = size; l.data.color = color
        t = l.constraints.new("TRACK_TO"); t.target = e; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    area((-4, -5, 6), 900, 4)                       # key
    area((5, -3, 3), 350, 5, (0.8, 0.9, 1.0))       # fill
    area((0, 5, 5), 600, 4, (1.0, 0.95, 0.9))       # rim

# ---------- palette
RED, RED2 = hexc("#D64545"), hexc("#B0303A")
TEAL, TEAL2 = hexc("#0A8FA8"), hexc("#27B3A6")
NAVY = hexc("#12324A"); WHITE = hexc("#F7F7FA"); AMBER = hexc("#F2A93B"); GREEN = hexc("#3BB273")
SILVER = hexc("#C9CED6"); DARK = hexc("#1D2430")

def scene_heart():
    heart_mesh((0, 0, 2.0), 1.15, mat("h", RED, 0.25, coat=1.0))
    # orbiting ECG ring
    bpy.ops.curve.primitive_bezier_circle_add(radius=1.75, location=(0, 0, 2.0), rotation=(math.radians(72), 0, math.radians(-12)))
    r = bpy.context.object; r.data.bevel_depth = 0.035; r.data.materials.append(mat("ring", TEAL2, 0.2, emit=TEAL2, emit_str=1.5))
    for i, a in enumerate((40, 160, 280)):
        x, z = 1.75 * math.cos(math.radians(a)), 1.75 * math.sin(math.radians(a))
        sphere((x, -z * 0.95, 2.0 + z * 0.3), 0.11, mat(f"d{i}", WHITE, 0.2, emit=WHITE, emit_str=0.6))
    ground(0); lights_camera((0, 0, 1.8), 8.4, 12, -20)

def scene_monitor():
    body = cube((0, 0, 1.1), (2.2, 0.9, 2.6), mat("body", WHITE, 0.4), bevel=0.25)
    cube((0, -0.42, 1.45), (1.7, 0.1, 1.3), mat("scr", DARK, 0.15, emit=hexc("#0B1620"), emit_str=0.3), bevel=0.08)
    em = mat("digits", hexc("#7FF2E0"), 0.3, emit=hexc("#7FF2E0"), emit_str=3.0)
    text("142", (-0.1, -0.49, 1.68), 0.55, em, extrude=0.01)
    text("92", (0.05, -0.49, 1.18), 0.45, em, extrude=0.01)
    text("mmHg", (0.6, -0.49, 0.92), 0.14, em, extrude=0.005)
    cyl((0, -0.45, 0.45), 0.28, 0.12, mat("btn", TEAL, 0.3), rot=(math.radians(90), 0, 0), bevel=0.03)
    # cuff tube + cuff
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); cv = bpy.context.object
    sp = cv.data.splines[0]; pts = sp.bezier_points
    pts[0].co = (1.1, 0, 1.6); pts[0].handle_left = (1.0, 0, 1.6); pts[0].handle_right = (1.9, 0, 1.9)
    pts[1].co = (2.1, -0.7, 0.4); pts[1].handle_left = (2.6, -0.4, 1.3); pts[1].handle_right = (1.9, -0.8, -0.2)
    cv.data.bevel_depth = 0.06; cv.data.materials.append(mat("tube", NAVY, 0.4))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.22, location=(2.1, -0.7, 0.22), rotation=(0, 0, 0))
    t = bpy.context.object; t.scale = (1.3, 1, 1); obj_set(t, mat("cuff", TEAL, 0.6, coat=0.2))
    ground(0); lights_camera((0.6, 0, 1.2), 8.2, 14, -22)

def scene_bars():
    cube((0, 0, 0.1), (4.2, 1.6, 0.2), mat("base", WHITE, 0.4), bevel=0.08)
    for i, (h, c, lab) in enumerate(((1.2, GREEN, "1"), (2.0, AMBER, "2"), (2.9, RED, "3"))):
        x = -1.3 + i * 1.3
        cube((x, 0, 0.2 + h / 2), (0.9, 0.9, h), mat(f"b{i}", c, 0.3), bevel=0.1)
        text(lab, (x, -0.47, 0.2 + h - 0.45), 0.55, mat(f"l{i}", WHITE, 0.3), extrude=0.03)
    # arrow rising
    bpy.ops.curve.primitive_bezier_curve_add(); cv = bpy.context.object; p = cv.data.splines[0].bezier_points
    p[0].co = (-2.0, -0.9, 1.0); p[0].handle_right = (-0.8, -0.9, 1.4); p[0].handle_left = (-2.4, -0.9, 0.9)
    p[1].co = (1.5, -0.9, 3.6); p[1].handle_left = (0.6, -0.9, 3.0); p[1].handle_right = (1.9, -0.9, 3.9)
    cv.data.bevel_depth = 0.05; cv.data.materials.append(mat("arr", NAVY, 0.3))
    bpy.ops.mesh.primitive_cone_add(radius1=0.18, depth=0.4, location=(1.6, -0.9, 3.7), rotation=(0, math.radians(38), 0))
    obj_set(bpy.context.object, mat("arrh", NAVY, 0.3))
    ground(0); lights_camera((0, 0, 1.6), 9.0, 12, -24)

def scene_lab():
    cube((0, 0.2, 0.35), (3.0, 1.0, 0.7), mat("rack", TEAL, 0.45), bevel=0.08)
    glass = mat("glass", (0.95, 0.97, 1.0), 0.03, coat=0.0, transm=1.0)
    for i, c in enumerate((hexc("#F4D35E"), RED2, hexc("#7FB8F0"))):
        x = -0.9 + i * 0.9
        cyl((x, 0.2, 1.25), 0.28, 2.0, glass)
        cyl((x, 0.2, 0.75), 0.24, 1.1 - i * 0.15, mat(f"liq{i}", c, 0.2))
        sphere((x, 0.2, 2.3), 0.3, mat(f"cap{i}", [NAVY, RED, TEAL2][i], 0.4), scale=(1, 1, 0.5))
    # ECG card
    cube((0.3, -1.2, 0.08), (3.4, 1.4, 0.12), mat("card", DARK, 0.3), bevel=0.06)
    pts = [(-1.2, 0), (-0.6, 0), (-0.45, 0.15), (-0.3, 0), (-0.15, 0), (0.0, -0.18), (0.12, 0.55), (0.25, -0.3), (0.38, 0), (0.7, 0), (0.85, 0.2), (1.0, 0), (1.6, 0)]
    cvd = bpy.data.curves.new("ecg", "CURVE"); cvd.dimensions = "3D"; sp = cvd.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts): sp.points[i].co = (x + 0.15, -1.2 + y, 0.16, 1)
    cvd.bevel_depth = 0.035; o = bpy.data.objects.new("ecg", cvd); bpy.context.collection.objects.link(o)
    cvd.materials.append(mat("ecgm", hexc("#FF6B6B"), 0.3, emit=hexc("#FF6B6B"), emit_str=4))
    ground(0); lights_camera((0, -0.4, 0.9), 8.0, 28, -18)

def scene_lifestyle():
    # salt shaker with "no" ring
    cyl((-1.2, 0, 0.8), 0.45, 1.6, mat("glass2", (0.95, 0.97, 1.0), 0.05, transm=0.9))
    cyl((-1.2, 0, 0.55), 0.4, 1.0, mat("salt", WHITE, 0.8, coat=0))
    sphere((-1.2, 0, 1.6), 0.46, mat("capm", SILVER, 0.2, metal=1.0), scale=(1, 1, 0.55))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.95, minor_radius=0.08, location=(-1.2, -0.6, 1.0), rotation=(math.radians(90), 0, 0))
    obj_set(bpy.context.object, mat("no", RED, 0.3))
    cube((-1.2, -0.6, 1.0), (1.8, 0.14, 0.15), mat("no2", RED, 0.3), bevel=0.06, rot=(0, math.radians(45), 0))
    # dumbbell
    dm = mat("db", NAVY, 0.35); cyl((1.2, -0.2, 0.35), 0.09, 1.8, mat("bar", SILVER, 0.2, metal=1), rot=(0, math.radians(90), math.radians(20)))
    for s in (-1, 1):
        dx, dy = math.cos(math.radians(20)) * 0.75 * s, math.sin(math.radians(20)) * 0.75 * s
        cyl((1.2 + dx, -0.2 + dy, 0.35), 0.35, 0.3, dm, rot=(0, math.radians(90), math.radians(20)), bevel=0.05)
    # apple
    sphere((0.0, -1.3, 0.42), 0.42, mat("apple", GREEN, 0.25, coat=1), scale=(1, 1, 0.92))
    cyl((0.0, -1.3, 0.9), 0.03, 0.25, mat("stem", hexc("#6B4226"), 0.6))
    sphere((0.15, -1.3, 0.95), 0.12, mat("leaf", hexc("#2E8B57"), 0.4), scale=(1.6, 0.4, 0.7))
    ground(0); lights_camera((0, -0.3, 0.8), 7.4, 20, -15)

def scene_pills():
    cols = [(RED, WHITE), (TEAL, WHITE), (AMBER, NAVY), (hexc("#7B61FF"), WHITE), (GREEN, WHITE)]
    caps = [((-1.4, -0.3, 0.3), (0, math.radians(90), 0.4)), ((-0.2, -1.0, 0.3), (0, math.radians(90), -0.7)),
            ((1.3, -0.5, 0.3), (0, math.radians(90), 1.2)), ((0.6, 0.6, 0.3), (0, math.radians(90), 0.1)),
            ((0.2, -0.1, 0.8), (math.radians(30), math.radians(70), 0.9))]
    for i, (loc, rot) in enumerate(caps):
        a, b = cols[i]; capsule(loc, 0.28, 1.1, mat(f"ca{i}", a, 0.25, coat=1), mat(f"cb{i}", b, 0.25, coat=1), rot)
    for i, (x, y) in enumerate(((-0.9, -1.4), (1.0, -1.5), (-1.7, 0.8), (1.9, 0.5))):
        cyl((x, y, 0.12), 0.32, 0.22, mat(f"t{i}", WHITE if i % 2 else hexc("#FFD6D6"), 0.5, coat=0.3), bevel=0.08)
    # blister pack
    bl = cube((0.0, 1.4, 0.05), (3.0, 1.4, 0.06), mat("foil", SILVER, 0.25, metal=1.0), bevel=0.02)
    for r in range(2):
        for c in range(4):
            sphere((-1.05 + c * 0.7, 1.15 + r * 0.5, 0.08), 0.2, mat("dome", (0.95, 0.97, 1.0), 0.05, transm=1.0), scale=(1, 1, 0.5))
    ground(0); lights_camera((0, 0, 0.3), 7.0, 38, -10)

def scene_target():
    cols = [RED, WHITE, RED, WHITE, RED]
    for i, c in enumerate(cols):
        r = 1.6 - i * 0.32
        cyl((0, 0, 1.7), r, 0.2 + i * 0.03, mat(f"r{i}", c, 0.35), rot=(math.radians(90), 0, 0), bevel=0.03)
    cyl((0, 0.35, 0.8), 0.12, 1.6, mat("leg", NAVY, 0.4))
    cube((0, 0.35, 0.05), (1.6, 1.0, 0.1), mat("foot", NAVY, 0.4), bevel=0.04)
    # dart
    dart = bpy.data.objects.new("dart", None); bpy.context.collection.objects.link(dart)
    parts = []
    bpy.ops.mesh.primitive_cone_add(radius1=0.07, depth=0.5, location=(0, 0, 0.25)); parts.append(obj_set(bpy.context.object, mat("tip", SILVER, 0.15, metal=1)))
    parts.append(cyl((0, 0, -0.45), 0.09, 0.9, mat("shaft", TEAL, 0.3)))
    for a in range(3):
        bpy.ops.mesh.primitive_cube_add(location=(0, 0, -1.05)); f = bpy.context.object
        f.scale = (0.2, 0.01, 0.18); f.rotation_euler = (0, 0, math.radians(a * 60)); obj_set(f, mat(f"fin{a}", AMBER, 0.4)); parts.append(f)
    for p in parts: p.parent = dart
    dart.scale = (1.2, 1.2, 1.2); dart.location = (0.49, -0.64, 1.85); dart.rotation_euler = (math.radians(-90), 0, math.radians(35))
    text("<140/90", (0, -0.3, 3.8), 0.6, mat("tt", NAVY, 0.3), extrude=0.025)
    ground(0); lights_camera((0.35, 0, 1.9), 9.0, 12, -26)

def scene_warning():
    me = bpy.data.meshes.new("tri"); bm = bmesh.new()
    pts = [(-1.6, 0.0), (1.6, 0.0), (0.0, 2.75)]
    vf = [bm.verts.new((x, -0.17, z)) for x, z in pts]; vb = [bm.verts.new((x, 0.17, z)) for x, z in pts]
    bm.faces.new(vf[::-1]); bm.faces.new(vb)
    for i in range(3): bm.faces.new((vf[i], vf[(i + 1) % 3], vb[(i + 1) % 3], vb[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    tri = bpy.data.objects.new("tri", me); bpy.context.collection.objects.link(tri); tri.location = (0, 0, 0.35)
    obj_set(tri, mat("tri", AMBER, 0.3, coat=1), smooth=False, bevel=0.22, seg=6)
    text("!", (0, -0.2, 1.25), 1.4, mat("ex", DARK, 0.3), extrude=0.08)
    heart_mesh((1.9, -0.9, 0.6), 0.5, mat("h2", RED, 0.25, coat=1))
    # pulse rings
    for i, r in enumerate((0.8, 1.15)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.03, location=(1.9, -0.9, 0.6), rotation=(math.radians(90), 0, 0))
        obj_set(bpy.context.object, mat(f"pr{i}", RED, 0.3, emit=RED, emit_str=2.0 - i))
    ground(0); lights_camera((0.4, 0, 1.3), 8.4, 12, -22)

def scene_bulb():
    sphere((0, 0, 2.0), 0.9, mat("bulb", (1, 0.98, 0.9), 0.02, transm=1.0))
    sphere((0, 0, 2.0), 0.25, mat("glow", (1, 0.85, 0.5), 0.3, emit=(1, 0.75, 0.35), emit_str=8))
    for i in range(4):
        cyl((0, 0, 0.95 + i * 0.13), 0.42 - i * 0.01, 0.11, mat(f"sc{i}", SILVER, 0.25, metal=1), bevel=0.04)
    sphere((0, 0, 0.75), 0.2, mat("tip2", DARK, 0.4))
    pearl = mat("pearl", (0.95, 0.93, 0.9), 0.15, coat=1.0)
    for i, a in enumerate((200, 250, 290, 340)):
        sphere((1.5 * math.cos(math.radians(a)), 1.5 * math.sin(math.radians(a)), 0.25), 0.25, pearl)
    cyl((0, 0, 0.05), 2.0, 0.1, mat("disc", TEAL, 0.4), bevel=0.04)
    ground(0); lights_camera((0, 0, 1.3), 8.0, 16, -18)

SCENES = {k[6:]: v for k, v in globals().items() if k.startswith("scene_")}
for name in (WANT or SCENES):
    reset(); SCENES[name]()
    bpy.context.scene.render.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)
