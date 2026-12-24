from creatures import *

def salt(name="salt", color="#f3b9a8", deep=.55):
    """Halite: slightly translucent rock with darker bands."""
    if name in MATS: return MATS[name]
    m = mat(name, color, .38, bump=.55, bscale=1.6, vary=.35, sss=.25, coat=.25); return m

def crystal(c, s, color="#fff3ee", rot=(0, 0, 0), h=1, m=None):
    """Halite grows as cubes with stepped faces."""
    m = m or mat("cr" + color, color, .06, trans=.72, ior=1.54, coat=.6, bump=.04, bscale=3)
    e = bpy.data.objects.new("cr", None); bpy.context.scene.collection.objects.link(e); parts = [box((0, 0, 0), (s, s, s * h), m, s * .035, seg=3)]
    parts.append(box((s * .12, -s * .1, s * h * .9), (s * .55, s * .5, s * .22), m, s * .025, seg=3)); parts.append(box((-s * .42, -s * .34, 0), (s * .45, s * .5, s * .5 * h), m, s * .025, seg=3))
    for o in parts: o.parent = e
    return place(e, c, rot)

def cavern(floor=0, seed=1):
    m = salt()
    n = 160; vs, fs = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            x = (i / n - .5) * 60; y = (j / n) * 34 - 12; back = max(0, y - 9); z = floor + (back ** 1.7) * .32
            p = Vector((x * .22 + seed * 9, y * .22, z * .22)); f = mnoise.fractal(p, .8, 2, 6); amp = .14 + min(1, back * .25) * 1.5
            step = round(f * 3) / 3; vs.append((x, y - back * .0 + (f * amp if back else 0), z + (f * .5 + step * .5) * amp))
    for i in range(n):
        for j in range(n): a = i * (n + 1) + j; fs.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new("cave"); me.from_pydata(vs, [], fs); me.update(); link(me, m, True)
    rng = random.Random(seed)
    for k in range(26):
        x = rng.uniform(-15, 15); y = rng.uniform(5, 9.5); s = rng.uniform(.35, 1.3); crystal((x, y, floor - .15), s, rng.choice(["#fff3ee", "#ffd9cd", "#ffc2b2"]), (rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(0, 90)), rng.uniform(.7, 1.5))
    world("#5a2430", .5); area((-9, -9, 13), 5, 2300, "#ffdcc0", (0, 2, 1)); area((13, -2, 9), 6, 700, "#ff9f8a", (0, 4, 1)); area((3, 9, 12), 4, 1500, "#6ff0e0", (0, 3, 1))

def lantern(c, s=1):
    me = mat("lamet", "#c79a52", .28, 1, bump=.05); x, y, z = c
    cyl((x, y, z), .55 * s, .22 * s, me); cyl((x, y, z + .22 * s), .42 * s, .12 * s, me); cyl((x, y, z + .34 * s), .36 * s, .95 * s, mat("lglass", "#fff4e0", .02, trans=1, ior=1.4)); ball((x, y, z + .75 * s), .15 * s, mat("flame", "#ffb44a", .3, emit=60), (1, 1, 1.9)); cyl((x, y, z + 1.29 * s), .42 * s, .35 * s, me, r2=.16 * s)
    for a in range(4): r = a * math.pi / 2 + .5; tube([(x + math.cos(r) * .42 * s, y + math.sin(r) * .42 * s, z + .3 * s), (x + math.cos(r) * .5 * s, y + math.sin(r) * .5 * s, z + .8 * s), (x + math.cos(r) * .42 * s, y + math.sin(r) * .42 * s, z + 1.3 * s)], .025 * s, me)
    tube([(x - .42 * s, y, z + 1.4 * s), (x, y, z + 2.2 * s), (x + .42 * s, y, z + 1.4 * s)], .03 * s, me)
    l = bpy.data.lights.new("p", "POINT"); l.energy = 260 * s * s; l.color = hexc("#ffb36b")[:3]; l.shadow_soft_size = .2; o = bpy.data.objects.new("p", l); bpy.context.scene.collection.objects.link(o); o.location = (x, y - .7 * s, z + 1.1 * s)

def shot(path, target, d, lens=60, dist=22, w=768, h=432, ex=.35, s=96):
    camera(target, d, lens=lens, dist=dist); bpy.context.scene.camera.data.dof.use_dof = True; bpy.context.scene.camera.data.dof.focus_distance = dist; bpy.context.scene.camera.data.dof.aperture_fstop = .9; render(path, w, h, s, False, exposure=ex)

def s_magpie(p):
    cavern(seed=1); rng = random.Random(5)
    for k in range(15): a = rng.uniform(0, 6.3); r = rng.uniform(0, 2.2); envelope((-4.2 + math.cos(a) * r, .4 + math.sin(a) * r * .8, .12 + (2.4 - r) * .55 * rng.random()), (rng.uniform(-16, 16), rng.uniform(-16, 16), rng.uniform(0, 360)), .62, rng.choice(["#fff4e8", "#ffe9d8", "#ffd8ca"]))
    crystal((2.3, .4, -.1), 1.7, "#ffd9cd", (0, 0, 20), .75); pose(magpie, (2.35, .35, 1.32), 12, .78); lantern((-7.2, 1.5, .1), 1.15); shot(p, (-.6, .3, 1.9), (.12, -1, .3), 62)
def s_lattice(p):
    cavern(seed=2); g1, g2 = (2.35, .25), (.35, 2.05); C = ["#fff3ee", "#ffe2d8"]
    for i in range(-5, 6):
        for j in range(-2, 5):
            x, y = i * g1[0] + j * g2[0] - .6, i * g1[1] + j * g2[1] + .2
            if (i, j) != (-1, 0) and abs(x) < 13: crystal((x, y, -.05), .62, "#19c2b0" if (i, j) in ((0, 0), (1, 0), (1, 1), (2, 1)) else C[(i + j) % 2], (0, 0, 8), 1)
    pose(mole, (-3.0, -.1, 0), 24, .5); envelope((5.0, 2.1, 1.5), (68, 0, -10), .6); shot(p, (.6, .8, .8), (.1, -1, .55), 58)
def gauge(face=True):
    br = mat("brass", "#cf9a4d", .24, 1, bump=.03, bscale=20); lathe([(4.75, .0), (5.15, .05), (5.3, .35), (5.15, .7), (4.9, .78), (4.72, .62), (4.7, .3)], br, seg=160); lathe([(0, 0), (4.8, 0), (4.8, .3), (0, .3)], mat("dface", "#4a1423", .5, bump=.05, bscale=6, coat=.15), seg=160)
    n = 32; vs = [(0, 0, .312)] + [(4.68 * math.cos(math.pi + i / n * math.pi), 4.68 * math.sin(math.pi + i / n * math.pi), .312) for i in range(n + 1)]; me = bpy.data.meshes.new("half"); me.from_pydata(vs, [], [(0, i, i + 1) for i in range(1, n + 1)]); link(me, mat("dface2", "#8b3046", .5, bump=.05, bscale=6, coat=.15))
    box((0, 0, .3), (9.35, .06, .05), br, .02)
    for i in range(48): a = i / 48 * 2 * math.pi; L = .5 if i % 12 == 0 else .22; box((math.cos(a) * (4.55 - L / 2), math.sin(a) * (4.55 - L / 2), .31), (L, .09 if i % 12 == 0 else .05, .04), br, .015, (0, 0, math.degrees(a)), 2)
    cyl((0, 0, .3), .42, .3, br); ball((0, 0, .6), .24, br, (1, 1, .5))
def s_noise(p):
    cavern(seed=3); e = pose(gauge, (0, 1.2, 3.1), (72, 0, 0), .62); br = MATS["brass"]
    nd = box((0, 0, .5), (.16, 3.4, .1), br, .04); nd.parent = e; nd.location = (.62, 1.55, .5); nd.rotation_euler = (0, 0, -.38)
    rng = random.Random(8)
    for k in range(20): a = (math.pi / 2 if k % 2 else -math.pi / 2) + rng.gauss(0, .3); r = rng.uniform(3.0, 4.0); b = ball((math.cos(a) * r, math.sin(a) * r, .48), .24, mat("bead", "#19c2b0", .1, coat=1, trans=.3)); b.parent = e
    cyl((0, 1.9, -.2), .22, 2.0, br); box((0, 1.9, -.05), (3.2, 1.6, .3), mat("wood", "#6b3a26", .5, bump=.3, bscale=3, vary=.4), .08)
    tube([(3.0, 1.6, 2.4), (4.6, 1.7, 1.0), (7, 2.4, .4), (11, 3, .3)], .16, br); tube([(-3.0, 1.6, 2.4), (-4.6, 1.7, 1.0), (-7, 2.4, .4), (-11, 3, .3)], .16, br); lantern((5.0, -.2, .05), 1); shot(p, (0, 1, 2.75), (.16, -1, .2), 50)
def s_signing(p):
    cavern(seed=4); wd = mat("wood", "#6b3a26", .5, bump=.3, bscale=3, vary=.4); box((0, 0, -.1), (15, 7, .5), wd, .1)
    box((-.6, .1, .42), (5.4, 4.0, .05), mat("paperA", "#fbeedd", .8, bump=.15, bscale=8, vary=.06), .02, (0, 0, 7)); ink = mat("ink", "#3b1a22", .5)
    rng = random.Random(2)
    for k in range(8):
        x = -2.6
        while x < (1.4 if k < 6 else -.6): L = rng.uniform(.25, .8); q = box((0, 0, 0), (L, .07, .004), ink, .001, seg=1); a = math.radians(7); u, v = x + L / 2, 1.5 - k * .32; place(q, (-.6 + (u + .3) * math.cos(a) - v * math.sin(a), .1 + (u + .3) * math.sin(a) + v * math.cos(a), .474), (0, 0, 7)); x += L + .14
    w = mat("waxT", "#0f9f91", .25, coat=.7, sss=.15); rock((1.15, -1.0, .5), .78, w, 3, .06, (1, 1, .28), 4); lathe([(0, .02), (.42, .02), (.48, .12), (.56, .14), (.6, .1), (.62, 0)], w, (1.15, -1.0, .66), seg=64)
    tick = w; box((1.02, -1.08, .7), (.3, .1, .08), tick, .02, (0, 0, -45)); box((1.26, -.96, .7), (.55, .1, .08), tick, .02, (0, 0, 48))
    hd = mat("handle", "#3a1c16", .25, coat=.8, vary=.3); e = pose(lambda: (cyl((0, 0, 0), .62, .35, mat("brass", "#cf9a4d", .24, 1)), lathe([(0, .35), (.3, .35), (.24, .7), (.42, 1.4), (.46, 2.0), (.3, 2.5), (0, 2.6)], hd)), (3.5, -.5, .95), (0, 78, 25), 1)
    for k in range(3): feather(4.6, .42, barbs("quill", "#0a2b3c", 380, .22), (3.0 + k * .02, 1.4, .6 + k * .03), (12, -38, 28), -.05, .75)
    rng = random.Random(4)
    for k in range(3): envelope((-5.2 + k * .5, .2 + k * .3, .42 + k * .1), (0, 0, 20 + k * 25), .6, "#ffd8ca")
    lantern((-4.2, 2.4, .4), 1.2); shot(p, (-.1, 0, .9), (.1, -1, .62), 62)
def s_assay(p):
    cavern(seed=5); wd = mat("wood", "#6b3a26", .5, bump=.3, bscale=3, vary=.4); box((0, 0, -.1), (17, 6, .5), wd, .1); gl = mat("glassF", "#f4fffd", .01, trans=1, ior=1.45)
    out = [(0, .02), (1.5, .02), (1.72, .12), (1.74, .3), (1.55, .75), (.62, 2.75), (.5, 3.1), (.5, 4.3), (.66, 4.42)]; inn = [(.6, 4.4), (.43, 4.3), (.43, 3.08), (.55, 2.72), (1.47, .75), (1.63, .32), (1.6, .18), (0, .12)]
    g = lathe(out + inn, gl, (0, 0, .4)); lathe([(0, .13), (1.58, .19), (1.61, .32), (1.45, .75), (1.0, 1.72), (0, 1.72)], mat("liq", "#0fae9d", .02, trans=.75, ior=1.33, emit=.35), (0, 0, .4)); rng = random.Random(3)
    for k in range(14): r = rng.uniform(0, .9); a = rng.uniform(0, 6.3); ball((r * math.cos(a), r * math.sin(a), .7 + rng.random() * 1.25), rng.uniform(.04, .11), mat("bub", "#d6fff9", .05, trans=.6, emit=.6))
    crystal((3.4, .1, .4), 1.25, "#ffb0a0", (0, 0, 28)); crystal((4.9, .8, .4), .8, "#fff3ee", (0, 0, 60)); crystal((-3.4, .5, .4), 1.1, "#19c2b0", (0, 0, 15)); crystal((-4.6, -.4, .4), .65, "#fff3ee", (0, 0, 50))
    br = mat("brass", "#cf9a4d", .24, 1); cyl((-6.2, .3, .4), 1.0, .16, br); cyl((-6.2, .3, .5), .1, 3.6, br); box((-6.2, .3, 3.9), (3.2, .14, .14), br, .04)
    for s in (-1, 1):
        x = -6.2 + s * 1.5; lathe([(0, 0), (.6, .1), (.78, .3), (.74, .3), (.58, .15), (0, .05)], br, (x, .3, 1.7 + s * .25))
        for a in (0, 2.1, 4.2): tube([(x + .74 * math.cos(a), .3 + .74 * math.sin(a), 2.0 + s * .25), (x, .3, 3.95)], .015, br)
    lantern((6.6, .6, .4), 1.1); shot(p, (0, 0, 2.0), (.1, -1, .22), 60)
def s_migration(p):
    cavern(seed=6); wd = mat("wood", "#6b3a26", .55, bump=.35, bscale=3, vary=.45); st = mat("rail", "#b9a7a2", .3, 1, bump=.1, bscale=8); iron = mat("iron", "#7a4a3a", .5, .75, bump=.35, bscale=5, vary=.5)
    for k in range(-9, 10): box((k * 1.25, 0, -.05), (.5, 4.6, .22), wd, .05, (0, 0, (k * 37 % 7) - 3))
    for y in (-1.45, 1.45): box((0, y, .17), (30, .34, .06), st, .02); box((0, y, .2), (30, .1, .3), st, .02); box((0, y, .48), (30, .22, .12), st, .04)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: top = v.co.z > 0; v.co = Vector((v.co.x * (6.4 if top else 4.5), v.co.y * (3.7 if top else 2.7), 1.75 + v.co.z * 1.9))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > .9 or f.calc_center_median().z > 2.6], context="FACES"); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if not e.is_boundary], offset=.12, segments=4, affect="EDGES"); me = bpy.data.meshes.new("tub"); bm.to_mesh(me); bm.free(); mod(link(me, iron, True), "SOLIDIFY", thickness=.12)
    for y in (-1.86, 1.86): box((0, y, 2.6), (6.7, .2, .24), iron, .06)
    for x in (-3.22, 3.22): box((x, 0, 2.6), (.2, 3.9, .24), iron, .06)
    for x in (-2.4, -1.2, 0, 1.2, 2.4):
        for z in (1.15, 2.35): ball((x * (1 + (z - 1.7) * .12), -1.36 - (z - .8) * .265, z), .09, st)
    box((0, 0, .62), (5.2, 1.9, .3), iron, .06)
    for x in (-1.6, 1.6):
        for y in (-1.45, 1.45): cyl((x, y - .14, .98), .5, .28, st, (-90, 0, 0)); cyl((x, y - .22, .98), .16, .44, iron, (-90, 0, 0))
    rng = random.Random(9)
    for k in range(24): crystal((rng.uniform(-2.4, 2.4), rng.uniform(-1.1, 1.1), 2.0 + rng.random() * .9), rng.uniform(.75, 1.25), ["#19c2b0", "#fff3ee", "#19c2b0", "#ffb0a0"][k % 4], (rng.uniform(-28, 28), rng.uniform(-28, 28), rng.uniform(0, 90)))
    lantern((-5.4, -.6, .1), 1.1); shot(p, (0, 0, 1.75), (.42, -1, .3), 60)

def s_hero(p):
    """Dusk outside the mine."""
    n = 220; vs, fs = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            x = (i / n - .5) * 150; y = (j / n) ** 1.6 * 130 - 9; q = Vector((x * .035, y * .035, 3)); hill = max(0, y - 14) * .16; z = mnoise.fractal(q, .9, 2, 6) * (.25 + hill * .85) + hill * .35
            vs.append((x, y, z - (.0 if y > 6 else .0)))
    for i in range(n):
        for j in range(n): a = i * (n + 1) + j; fs.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new("land"); me.from_pydata(vs, [], fs); me.update(); link(me, mat("land", "#d98a78", .85, bump=.5, bscale=1.2, vary=.35), True)
    # headframe
    st = mat("steel", "#43202a", .45, .6, bump=.2, bscale=4, vary=.3); X, Y = 6.2, 10.5
    def beam(a, b, r=.17): a, b = Vector(a), Vector(b); d = b - a; o = box((0, 0, 0), (r * 2, r * 2, d.length), st, .03, seg=2); o.location = a; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    L = lambda s, t, z: (X + s * (2.1 - z * .13), Y + t * (2.1 - z * .13), z)
    for s in (-1, 1):
        for t in (-1, 1): beam(L(s, t, -.3), L(s, t, 10.2), .2)
    for z in (0.6, 3.6, 6.6, 9.6):
        for s in (-1, 1): beam(L(s, -1, z), L(s, 1, z), .11); beam(L(-1, s, z), L(1, s, z), .11)
        if z < 9:
            for s in (-1, 1): beam(L(-1, s, z), L(1, s, z + 3), .08); beam(L(1, s, z), L(-1, s, z + 3), .08); beam(L(s, -1, z), L(s, 1, z + 3), .08); beam(L(s, 1, z), L(s, -1, z + 3), .08)
    box((X, Y, 10.1), (2.9, 2.9, .22), st, .04); 
    for dx in (-.55, .55):
        lathe([(1.55, -.12), (1.8, -.16), (1.72, 0), (1.8, .16), (1.55, .12), (1.55, -.12)], st, (X + dx * .2, Y - .3 + dx * .8, 11.9), (90, 0, 0))
        for k in range(8): a = k * math.pi / 4; beam((X + dx * .2, Y - .3 + dx * .8, 11.9), (X + dx * .2 + 1.6 * math.cos(a), Y - .3 + dx * .8, 11.9 + 1.6 * math.sin(a)), .05)
    beam((X - .9, Y - 1, 10.2), (X, Y - .7, 11.9), .1); beam((X + .9, Y - 1, 10.2), (X, Y - .7, 11.9), .1); beam((X + 6.5, Y + 1.5, -.3), (X + .6, Y, 10.2), .2); beam((X + 6.5, Y - 1.5, -.3), (X + .6, Y - .4, 10.2), .2); tube([(X - 1.7, Y - .3, 11.9), (X - 1.6, Y - .3, 0)], .04, st); tube([(X + 1.2, Y - .3, 13.1), (13.8, Y + 1, 2.0)], .04, st)
    # hoist house
    pl = mat("plank", "#e9c7b6", .7, bump=.3, bscale=2.5, vary=.25); box((13.6, 11.5, -.2), (4.6, 4.2, 3.3), pl, .05); rf = mat("roof", "#6d2331", .55, .3, bump=.2)
    for s in (-1, 1): box((13.6, 11.5 + s * 1.2, 3.55), (5.4, 3.0, .16), rf, .03, (s * -30, 0, 0))
    for k in range(9): box((11.5 + k * .52, 9.37, -.1), (.04, .05, 3.1), rf, .01, seg=1)
    glow = mat("win", "#ffc777", .3, emit=7); box((12.6, 9.36, 1.3), (.95, .08, 1.0), glow, .02); box((14.7, 9.36, -.1), (1.1, .1, 2.3), mat("door", "#0f8f82", .45), .03)
    rng = random.Random(7)
    for k in range(34): x = rng.uniform(-9, 11); y = rng.uniform(1.5, 8); s = rng.uniform(.3, 1.15); crystal((x, y, -.15), s, rng.choice(["#fff3ee", "#ffd9cd", "#ffc2b2", "#fff3ee"]), (rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 90)), rng.uniform(.7, 1.6))
    pose(mole, (-3.3, 2.0, 0), 16, .74); box((1.6, 2.6, -.1), (.34, .34, 3.2), mat("wood", "#6b3a26", .55, bump=.35, bscale=3, vary=.45), .05); box((1.6, 2.4, 2.2), (3.3, .18, .8), MATS["wood"], .05, (0, 0, 0)); pose(magpie, (1.55, 2.5, 3.0), 10, .6); tx = bpy.data.curves.new("t", "FONT"); tx.body = "SALT MINE"; tx.size = .52; tx.align_x = "CENTER"; tx.extrude = .02; place(link(tx, mat("paintw", "#fff0e2", .6)), (1.6, 2.3, 2.42), (90, 0, 0)); lantern((-6.6, 2.2, 0), 1.15)
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = hexc("#ff9d80"); e[1].position = .5; e[1].color = hexc("#6a3550"); a = e.new(.16); a.color = hexc("#f58a7c"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .85
    ball((9, 120, 19), 9.5, mat("sun", "#ffd9a8", 1, emit=3.2)); area((-14, -12, 14), 9, 5200, "#ffd9c4", (0, 4, 2)); area((14, 26, 12), 8, 6000, "#ff9d74", (0, 5, 3)); area((-12, 16, 9), 6, 2600, "#7ff0e2", (0, 4, 3))
    camera((3.6, 4, 5.75), (.02, -1, .05), lens=41, dist=24); render(p, 1320, 920, 96, False, exposure=.1)

def floor(p, w, h):
    """The dark polished rock the network stands on, seen from the isometric camera."""
    m = mat("fl", "#6a222b", .75, bump=.5, bscale=.5, vary=.4); s = 90; me = bpy.data.meshes.new("f"); me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); link(me, m)
    gr = mat("groove", "#22060f", .7)
    for k in range(-20, 21): box((k * 6, 0, -.055), (.07, 180, .07), gr, 0); box((0, k * 6, -.055), (180, .07, .07), gr, 0)
    rng = random.Random(1); world("#7a3040", .3); area((8, 8, 46), 26, 150000, "#ffcdbd"); area((40, -34, 16), 18, 110000, "#5fe8d8", (0, 0, 0)); camera((0, 0, 0), ISO, ortho=(w if w > h else h) / 10 * .8165, dist=100); render(p, int(w * 1.6), int(h * 1.6), 64, False, exposure=-2.2)

if __name__ == "__main__":
    out = sys.argv[1]
    for name in sys.argv[2:]:
        reset()
        if name == "floor": floor(f"{out}/floor-wide.png", 900, 470); reset(); floor(f"{out}/floor-tall.png", 460, 560)
        elif name == "gauge": world("#ffd8c8", .6); area((-7, 8, 14), 7, 1900, "#fff1ea"); area((10, -4, 9), 6, 600, "#7ff0e2"); gauge(); camera((0, 0, 0), (0, -.0001, 1), ortho=11); render(f"{out}/gauge.png", 760, 760)
        elif name in ("gem", "gemoff", "salt"):
            world("#ffe9df", .22); area((1, 3, 13), 2.5, 1500, "#fff6ee"); area((13, 2, 3), 2.5, 700, "#d8fff9"); area((-3, 14, 1), 3, 110, "#ffb3a2")
            m = {"gem": mat("g1", "#12bfac", .12, trans=.12, coat=1, sss=.2, bump=.06, bscale=2, vary=.18, emit=.05), "gemoff": mat("g2", "#a8837b", .35, coat=.2), "salt": mat("g3", "#ffe3d8", .15, trans=.12, coat=.8, sss=.2, bump=.06, bscale=2)}[name]
            crystal((0, 0, -1), 2, rot=(0, 0, 0), m=m) if name != "salt" else box((0, 0, -1), (2, 2, 2), m, .12); camera((0, 0, .12 if name != "salt" else 0), ISO, ortho=4.0); render(f"{out}/{name}.png", 192, 192, 128, exposure=.3)
        elif name == "icon": world("#c98b80", .25); area((1, 3, 13), 2.5, 1700, "#fff6ee"); area((13, 2, 3), 2.5, 800, "#d8fff9"); area((-3, 14, 1), 3, 130, "#ffb3a2"); s = 60; me = bpy.data.meshes.new("f"); me.from_pydata([(-s, -s, -1), (s, -s, -1), (s, s, -1), (-s, s, -1)], [], [(0, 1, 2, 3)]); link(me, mat("ib", "#4a1222", .5, coat=.3)); crystal((0, 0, -1), 2, m=mat("g1", "#12bfac", .12, trans=.12, coat=1, sss=.2, bump=.06, bscale=2, vary=.18, emit=.05)); camera((0, 0, .1), ISO, ortho=4.9); render(f"{out}/icon.png", 512, 512, 128, False, exposure=.1)
        else: globals()["s_" + name](f"{out}/{name if name != 'magpie' else 'magpie-room'}.png")
