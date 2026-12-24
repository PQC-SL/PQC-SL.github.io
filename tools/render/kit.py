"""Small modelling kit on top of Blender's Python module (pip install bpy). 1 unit = 10 SVG units."""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise as mnoise

FAST = os.environ.get("FAST")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()

MATS = {}
def hexc(h, a=1):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c) + (a,)

def mat(name, color="#ffffff", rough=.4, metal=0, bump=0, bscale=8, emit=0, trans=0, ior=1.45, coat=0, film=0, sss=0, vary=0, sheen=0, alpha=1):
    if name in MATS: return MATS[name]
    m = MATS[name] = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; s = lambda k, v: k in b.inputs and setattr(b.inputs[k], "default_value", v)
    col = hexc(color); s("Base Color", col); s("Roughness", rough); s("Metallic", metal); s("IOR", ior)
    s("Transmission Weight", trans); s("Coat Weight", coat); s("Coat Roughness", .08); s("Alpha", alpha)
    if film: s("Thin Film Thickness", film); s("Thin Film IOR", 1.6)
    if sss: s("Subsurface Weight", sss); s("Subsurface Radius", (.9, .35, .25)); s("Subsurface Scale", .35)
    if sheen: s("Sheen Weight", sheen)
    if emit: s("Emission Color", col); s("Emission Strength", emit)
    if bump or vary:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = .62
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .12
            nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
        if vary:
            r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
            r.color_ramp.elements[0].color = tuple(c * (1 - vary) for c in col[:3]) + (1,); r.color_ramp.elements[1].color = tuple(min(1, c * (1 + vary * .5)) for c in col[:3]) + (1,)
            nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m

def link(me, m=None, smooth=False, name="o"):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth and hasattr(me, "polygons"):
        for p in me.polygons: p.use_smooth = True
    return o

def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o

def mod(o, kind, **k):
    x = o.modifiers.new(kind, kind)
    for a, v in k.items(): setattr(x, a, v)
    return o

def box(c, size, m, r=.06, rot=(0, 0, 0), seg=4):
    """Rounded box. c is the centre of its base."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], (v.co.z + .5) * size[2]))
    r = min(r, min(size) * .49)
    if r > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new("box"); bm.to_mesh(me); bm.free()
    o = place(link(me, m, True), c, rot); return mod(o, "WEIGHTED_NORMAL", keep_sharp=True)

def cyl(c, rad, h, m, rot=(0, 0, 0), r2=None, seg=64, r=.03):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad if r2 is None else r2, depth=h)
    for v in bm.verts: v.co.z += h / 2
    if r: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)], offset=min(r, h * .4), segments=3, affect="EDGES")
    me = bpy.data.meshes.new("cyl"); bm.to_mesh(me); bm.free()
    return mod(place(link(me, m, True), c, rot), "WEIGHTED_NORMAL")

def ball(c, rad, m, scale=1, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=rad)
    me = bpy.data.meshes.new("ball"); bm.to_mesh(me); bm.free()
    return place(link(me, m, True), c, rot, scale)

def lathe(profile, m, c=(0, 0, 0), rot=(0, 0, 0), seg=96, smooth=True):
    vs, fs = [], []; n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in profile: vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        for j in range(n - 1): fs.append((i * n + j, ((i + 1) % seg) * n + j, ((i + 1) % seg) * n + j + 1, i * n + j + 1))
    me = bpy.data.meshes.new("lathe"); me.from_pydata(vs, [], fs); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return place(link(me, m, smooth), c, rot)

def tube(pts, rad, m, taper=None):
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 6; cu.resolution_u = 16; cu.use_fill_caps = True
    s = cu.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        b = s.bezier_points[i]; b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
        if taper: b.radius = taper[i]
    return link(cu, m)

def loft(rings, m, seg=32, sub=2):
    """rings: (centre, half-width, half-height, direction). Closed smooth skin through ellipses."""
    vs, fs = [], []
    for c, w, h, d in rings:
        d = Vector(d).normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d).normalized()
        for i in range(seg):
            a = 2 * math.pi * i / seg; vs.append(Vector(c) + side * w * math.cos(a) + up * h * math.sin(a))
    n = len(rings)
    for j in range(n - 1):
        for i in range(seg): k = (i + 1) % seg; fs.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    fs += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    me = bpy.data.meshes.new("loft"); me.from_pydata(vs, [], fs); me.update()
    return mod(link(me, m, True), "SUBSURF", levels=sub, render_levels=sub)

def rock(c, rad, m, seed=0, rough=.35, scale=(1, 1, 1), sub=4, freq=.9, facet=False):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    for v in bm.verts:
        p = v.co * freq + off; v.co *= 1 + rough * mnoise.fractal(p, .7, 2.1, 5)
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) * rad
    me = bpy.data.meshes.new("rock"); bm.to_mesh(me); bm.free()
    return place(link(me, m, not facet), c)

def fur(o, length=.12, count=9000, m=None, comb=(0, 0, -1), rnd=.25, rad=.012, clump=.25, group=None):
    """Hair as real tapered curves, combed along the surface."""
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world.copy()
    me.calc_loop_triangles(); tris = me.loop_triangles; areas = [t.area for t in tris]
    rng = random.Random(4); picks = rng.choices(range(len(tris)), areas, k=count)
    cv = bpy.data.hair_curves.new("fur"); keep = []
    for t in picks:
        tr = tris[t]; a, b = rng.random(), rng.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        p0, p1, p2 = (me.vertices[i].co for i in tr.vertices); p = mw @ (p0 + (p1 - p0) * a + (p2 - p0) * b)
        nm = (mw.to_3x3() @ tr.normal).normalized()
        if group and not group(p, nm): continue
        keep.append((p, nm))
    N = 5; cv.add_curves([N] * len(keep)); pos = cv.points; radii = []
    co = []
    for p, nm in keep:
        d = Vector(comb(p) if callable(comb) else comb); d = (d - nm * d.dot(nm)); d = d.normalized() if d.length > 1e-4 else nm
        L = length * (1 - rnd + 2 * rnd * rng.random()); j = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * clump
        for i in range(N):
            t = i / (N - 1); dirv = (nm * (.75 - .5 * t) + d * (.5 + .7 * t) + j * t * .5); co.append(p + dirv * L * t); radii.append(rad * (1 - t * .85))
    cv.attributes["position"].data.foreach_set("vector", [x for v in co for x in v])
    at = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT"); at.data.foreach_set("value", radii)
    ob = bpy.data.objects.new("fur", cv); bpy.context.scene.collection.objects.link(ob); cv.materials.append(m or o.active_material); ev.to_mesh_clear(); return ob

def area(loc, size, power, color="#ffffff", target=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = hexc(color)[:3]
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def world(color="#ffe4da", strength=.5):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    # soft studio gradient, so metal has something to reflect
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements; e[0].color = tuple(c * .12 for c in hexc(color)[:3]) + (1,); e[1].color = hexc(color); e[0].position = .25; e[1].position = .85
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -1
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength

def catcher(z=0, size=60):
    me = bpy.data.meshes.new("floor"); s = size; me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)]); o = link(me, mat("floor", "#6b2a3a", .8)); o.is_shadow_catcher = True; return o

def camera(target, direction, ortho=None, lens=None, dist=40):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc = bpy.context.scene; sc.collection.objects.link(o); sc.camera = o
    d = Vector(direction).normalized(); o.location = Vector(target) + d * dist; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    else: c.lens = lens or 50
    c.clip_end = 500; return o

ISO = (1, 1, math.tan(math.radians(35.264)) * math.sqrt(2))

def render(path, w, h, samples=128, transparent=True, look="AgX - Medium High Contrast", exposure=0):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"
    c.samples = 24 if FAST else samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 10; c.sample_clamp_indirect = 6
    sc.render.film_transparent = transparent; k = .5 if FAST else 1
    sc.render.resolution_x = int(w * k); sc.render.resolution_y = int(h * k); sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = exposure
    try: sc.view_settings.look = look
    except TypeError: pass
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
