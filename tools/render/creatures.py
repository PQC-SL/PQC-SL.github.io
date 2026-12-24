from kit import *

def envelope(c=(0, 0, 0), rot=(0, 0, 0), scale=1, paper="#fff4e8", seal="#b3263a", back=True):
    """Letter lying in local x/y, flap side up, with a pressed wax seal."""
    e = bpy.data.objects.new("env", None); bpy.context.scene.collection.objects.link(e)
    p = mat("paper" + paper, paper, .75, bump=.12, bscale=14, vary=.06); p2 = mat("paperf" + paper, paper, .7, bump=.12, bscale=9, vary=.1)
    parts = [box((0, 0, 0), (4.4, 3.0, .1), p, .04)]
    def tri(pts, z, t=.03):
        bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in pts]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(v, "co", v.co + Vector((0, 0, t))) for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.012, segments=2, affect="EDGES"); me = bpy.data.meshes.new("tri"); bm.to_mesh(me); bm.free(); return link(me, p2)
    parts += [tri([(-2.18, -1.45), (-2.18, 1.45), (-.1, -.05)], .1), tri([(2.18, 1.45), (2.18, -1.45), (.1, -.05)], .1), tri([(-2.18, -1.47), (0, .12), (2.18, -1.47)], .125), tri([(-2.18, 1.47), (-.22, -.3), (0, -.42), (.22, -.3), (2.18, 1.47)], .155)]
    w = mat("wax" + seal, seal, .28, coat=.6, sss=.15); s = rock((0, -.28, .2), .5, w, 3, .05, (1, 1, .3), 4); parts += [s, lathe([(0, .02), (.26, .02), (.3, .07), (.34, .09), (.38, .07), (.4, 0)], w, (0, -.28, .3), seg=48)]
    for a in range(3): parts.append(box((0, -.28, .31), (.32, .05, .05), w, .02, (0, 0, a * 60)))
    for o in parts: o.parent = e
    return place(e, c, rot, scale)

def feather(L, W, m, c, rot, curve=.12, pointed=.55, thick=.018):
    """One vane with a shaft: a long leaf, cambered and slightly curved down its length."""
    n, k = 26, 6; vs, fs = [], []
    for i in range(n + 1):
        t = i / n; w = W * min(1, (t / .12) ** .6 if t < .12 else 1) * (1 - max(0, (t - pointed) / (1 - pointed)) ** 2.4) ** .5 + .004
        for j in range(-k, k + 1):
            s = j / k; vs.append((L * t, w * s * (1.15 if s > 0 else .85), -.16 * w * s * s - curve * L * t * t * .5 + (.012 if abs(s) < .01 else 0)))
    r = 2 * k + 1
    for i in range(n):
        for j in range(r - 1): fs.append((i * r + j, i * r + j + 1, (i + 1) * r + j + 1, (i + 1) * r + j))
    me = bpy.data.meshes.new("f"); me.from_pydata(vs, [], fs); me.update(); o = link(me, m, True); mod(o, "SOLIDIFY", thickness=thick)
    return place(o, c, rot)

def barbs(name, color, film, rough=.32):
    """Iridescent black with fine diagonal ridges, like real vanes."""
    if name in MATS: return MATS[name]
    m = mat(name, color, rough, .25, film=film, coat=.25); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 9; w.inputs["Distortion"].default_value = 1.2; mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, .7)
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .02
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], w.inputs[0]); nt.links.new(w.outputs[1], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m

def eye(c, r, iris="#1a0d08", m=None):
    ball(c, r, mat("eye" + iris, iris, .04, coat=1)); return ball(c, r * 1.0, mat("cornea", "#050203", .02, coat=1), 1)

def magpie(letter=True, legs=True):
    """Side view, facing -x. The camera looks from -y."""
    skin = mat("under", "#0a070b", .8)
    body = loft([((-3.0, 0, 3.05), .06, .06, (1, 0, -.1)), ((-2.92, 0, 3.05), .42, .42, (1, 0, -.1)), ((-2.5, 0, 3.12), .82, .84, (1, 0, -.12)), ((-1.95, 0, 3.02), .92, .95, (1, 0, -.35)), ((-1.35, 0, 2.55), .98, 1.02, (1, 0, -.6)), ((-.55, 0, 2.0), 1.22, 1.3, (1, 0, -.42)), ((.5, 0, 1.7), 1.22, 1.24, (1, 0, -.2)), ((1.5, 0, 1.55), .85, .82, (1, 0, -.12)), ((2.3, 0, 1.45), .42, .36, (1, 0, -.1)), ((2.7, 0, 1.4), .1, .1, (1, 0, -.1))], skin)
    bpy.context.view_layer.update()
    black = mat("fb", "#0b0910", .34, .1, film=330, coat=.1); white = mat("fw", "#fbf4ee", .8, sheen=.3)
    def belly(p): return p.z < 1.98 + (p.x + .2) * -.16 and p.x < 1.95 and p.x > -1.0 + max(0, p.z - 1.1) * .75
    flow = lambda p: (1, 0, -.35 if p.x < 0 else -.1)
    fur(body, .3, 34000, black, flow, .25, .02, .1, lambda p, n: not belly(p)); und = ball((.42, 0, 1.6), 1, mat("undw", "#f3e9e2", .9), (1.5, 1.18, 1.2), (0, 7, 0)); bpy.context.view_layer.update(); fur(und, .26, 16000, white, flow, .25, .028, .08, lambda p, n: p.z < 1.75); fur(body, .34, 34000, white, flow, .25, .03, .08, lambda p, n: belly(p))
    # shoulder patch, then coverts, then the long flight feathers
    blue = barbs("wing", "#0c1c46", 420, .22); dk = barbs("wingd", "#0b0c18", 380, .3); wt = mat("fw2", "#fffaf4", .7, sheen=.2, bump=.1, bscale=20)
    for side in (-1, 1):
        y = side * 1.16
        for i in range(9): t = i / 8; feather(3.0 - t * 1.0, .2, dk if i < 4 else blue, (-.15 + t * .5, y * (1.0 + .015 * i), 1.84 + t * .8), (side * -(78 - t * 14), 9 - t * 7, side * -(2 + t * 2)), .1, .7)
        for i in range(11): t = i / 10; feather(1.55 - .4 * t, .19, blue, (-.7 + t * 1.0, y * 1.07, 1.93 + t * .7), (side * -(76 - 14 * t), 12 - t * 10, side * -3), .16, .5)
        for i in range(12): t = i / 11; feather(1.25, .17, wt, (-1.12 + t * .95, y * (1.0 + .05 * math.sin(t * 3)), 2.1 + t * .62), (side * -(72 - 20 * t), 16 - 9 * t, side * -4), .18, .5)
        for i in range(8): t = i / 7; feather(.75, .15, dk, (-1.32 + t * .8, y * (.93 + .04 * math.sin(t * 3)), 2.2 + t * .6), (side * -(66 - 20 * t), 20 - 10 * t, side * -6), .2, .5)
    gr = [barbs("tail%d" % i, c, f, .2) for i, (c, f) in enumerate([("#0a2b2c", 300), ("#0b2140", 440), ("#122a1f", 520)])]
    for i in range(11): s = (i - 5) / 5; feather(5.7 - abs(s) * 2.3, .3, gr[i % 3], (1.7, s * .3, 1.62 - abs(s) * .1), (14 + s * 20, 5 + s * 5, s * 9), .05, .82)
    horn = mat("beak", "#141014", .22, .1, coat=.5, bump=.03, bscale=10)
    loft([((-3.02, 0, 3.12), .3, .24, (-1, 0, -.08)), ((-3.4, 0, 3.12), .23, .2, (-1, 0, -.1)), ((-3.9, 0, 3.04), .13, .13, (-1, 0, -.2)), ((-4.22, 0, 2.9), .03, .04, (-1, 0, -.4))], horn)
    loft([((-3.02, 0, 2.86), .26, .13, (-1, 0, 0)), ((-3.5, 0, 2.84), .17, .09, (-1, 0, 0)), ((-4.05, 0, 2.82), .03, .03, (-1, 0, .1))], horn)
    for side in (-1,): ball((-2.72, side * .69, 3.34), .2, mat("eyew", "#2a1309", .03, coat=1)); ball((-2.735, side * .765, 3.345), .15, mat("pupil", "#010101", .02, coat=1)); ball((-2.79, side * .9, 3.41), .036, mat("glint", "#ffffff", .1, emit=6))
    if legs:
        leg = mat("leg", "#1d171a", .45, bump=.25, bscale=14)
        for y, dx in ((-.45, 0), (.45, .25)):
            x = .15 + dx; ball((x + .05, y, .95), .36, black, (1, .8, 1.3)); tube([(x + .08, y, .9), (x + .22, y, .5), (x, y, .06)], .11, leg)
            for a in (-28, 0, 28, 180): r = math.radians(180 + a); L = .72 if a != 180 else .5; tube([(x, y, .08), (x + math.cos(r) * L * .5, y + math.sin(r) * L * .5, .13), (x + math.cos(r) * L, y + math.sin(r) * L, .05), (x + math.cos(r) * (L + .16), y + math.sin(r) * (L + .16), -.03)], .078, leg, [1.1, 1, .8, .1])
    if letter: envelope((-4.35, -.12, 2.2), (82, 7, 6), .52)

def mole(lamp=9):
    """Front view, facing -y."""
    hide = mat("hide", "#4a3038", .8); f1 = mat("furm", "#74505a", .5, sheen=.4); f2 = mat("furb", "#dcb3a2", .6, sheen=.4); pink = mat("pink", "#f29a8e", .42, sss=.5, coat=.25, bump=.08, bscale=12)
    body = lathe([(0, 0), (1.5, .02), (2.25, .5), (2.5, 1.5), (2.42, 2.7), (2.15, 3.7), (1.98, 4.4), (1.85, 5.1), (1.45, 5.8), (.7, 6.25), (0, 6.35)], hide); mod(body, "SUBSURF", levels=1, render_levels=1); bpy.context.view_layer.update()
    front = lambda p: p.y < -.2 and (p.x / 1.55) ** 2 + ((p.z - 1.7) / 1.75) ** 2 < 1
    comb = lambda p: (p.x * .12, 0, -1)
    fur(body, .3, 60000, f1, comb, .3, .013, .13, lambda p, n: not front(p) and p.y < 1.4 and p.z > .1); fur(body, .3, 30000, f2, comb, .3, .012, .13, lambda p, n: front(p) and p.z > .1)
    muz = ball((0, -1.72, 4.12), .92, hide, (1.05, 1, .74)); bpy.context.view_layer.update(); fur(muz, .16, 9000, mat("furz", "#b98a7e", .6, sheen=.4), lambda p: (p.x * .6, .8, (p.z - 4.1) * .5), .3, .013, .16)
    ball((0, -2.68, 4.3), .42, pink, (1.15, .85, .85))
    for s in (-1, 1): ball((s * .16, -3.0, 4.24), .075, mat("nos", "#7a2f35", .5))
    tube([(-.42, -2.36, 3.68), (0, -2.52, 3.55), (.42, -2.36, 3.68)], .035, mat("mouth", "#3a1218", .6))
    for s in (-1, 1):
        ball((s * .82, -1.72, 4.78), .25, mat("eyem", "#120608", .03, coat=1)); ball((s * .82 - .08, -1.95, 4.87), .05, mat("glint", "#ffffff", .1, emit=5))
        for k in range(4): tube([(s * .55, -2.35, 3.95 + k * .1), (s * 1.3, -2.6, 3.95 + k * .2), (s * 1.95, -2.35, 3.8 + k * .3)], .012, mat("whisk", "#f3ddd2", .4), [1, .7, .15])
        arm = loft([((s * 1.9, -.7, 3.0), .5, .5, (s * .3, -.6, -.6)), ((s * 2.2, -1.35, 2.45), .5, .5, (s * .1, -.7, -.5)), ((s * 2.05, -1.9, 2.1), .42, .4, (-s * .2, -.8, -.3))], hide); bpy.context.view_layer.update(); fur(arm, .24, 6000, f1, (0, -1, -.6), .3, .015, .16)
        ball((s * 1.95, -2.3, 1.98), .56, pink, (1.05, .6, .85), (0, 0, s * 12))
        for k in range(5):
            a = (k - 2) * .27; x0 = s * 1.95 + math.sin(a) * .5; tube([(x0, -2.42, 1.75 + abs(a) * .25), (s * 1.95 + math.sin(a) * .8, -2.72, 1.42 + abs(a) * .3), (s * 1.95 + math.sin(a) * .95, -2.75, 1.05 + abs(a) * .35)], .105, mat("claw", "#f6e4d6", .3, coat=.4, sss=.2), [1.15, .95, .15])
        ball((s * 1.05, -1.95, .3), .7, pink, (.95, 1.25, .5))
        for k in range(4): tube([(s * 1.05 + (k - 1.5) * .28, -2.6, .3), (s * 1.05 + (k - 1.5) * .32, -2.92, .28), (s * 1.05 + (k - 1.5) * .34, -3.14, .1)], .09, mat("claw", "#f6e4d6", .3), [1.1, .9, .15])
    # helmet
    sh = mat("helmet", "#12a899", .22, coat=.8, bump=.015, bscale=6); lathe([(0, 7.35), (.7, 7.28), (1.35, 7.0), (1.85, 6.5), (2.1, 5.9), (2.16, 5.45), (2.7, 5.28), (2.78, 5.2), (2.7, 5.13), (2.1, 5.28), (2.02, 5.45), (1.95, 5.9)], sh, (0, -.12, 0), (-4, 0, 0)); mod(bpy.context.scene.collection.objects[-1], "SUBSURF", levels=2, render_levels=2)
    for x in (-.55, 0, .55): tube([(x, -2.12 + abs(x) * .1, 5.75), (x, -1.62, 6.72), (x, -.4, 7.36 - abs(x) * .12), (x, .9, 7.0)], .1, sh)
    met = mat("lampm", "#d8d0cd", .22, 1); cyl((0, -1.95, 6.2), .62, .5, mat("rub", "#1b1216", .6), (90, 0, 0)); cyl((0, -2.32, 6.2), .58, .22, met, (90, 0, 0)); ball((0, -2.5, 6.2), .47, mat("lens", "#fff1cf", .1, emit=lamp, coat=1), (1, .4, 1))
    tube([(-2.05, -.9, 5.3), (-1.75, -1.7, 4.2), (-.9, -1.95, 3.35), (0, -2.05, 3.2), (.9, -1.95, 3.35), (1.75, -1.7, 4.2), (2.05, -.9, 5.3)], .05, mat("strap", "#2b1a1f", .7))

def pose(fn, loc, rot=0, scale=1, **k):
    """Build a creature and move the whole of it; fur is world-space, so parent everything."""
    before = set(bpy.data.objects); fn(**k); bpy.context.view_layer.update()
    e = bpy.data.objects.new("pose", None); bpy.context.scene.collection.objects.link(e)
    for o in set(bpy.data.objects) - before - {e}:
        if o.parent is None: o.parent = e
    return place(e, loc, (0, 0, rot) if isinstance(rot, (int, float)) else rot, scale)

def lights(k=1): world("#ffe9df", .55 * k); area((-9, -13, 14), 8, 3200 * k, "#fff3ea", (0, 0, 3)); area((12, -7, 5), 8, 900 * k, "#ffb3a2", (0, 0, 3)); area((5, 12, 10), 6, 2600 * k, "#8ff5e8", (0, 0, 3)); area((-8, 10, 8), 5, 1300 * k, "#ffd2c4", (0, 0, 3))

if __name__ == "__main__":
    out = sys.argv[1]
    for name in sys.argv[2:]:
        reset(); lights()
        if name == "magpie": magpie(); camera((.85, 0, 1.75), (-.28, -1, .3), ortho=12.9); render(f"{out}/magpie.png", 900, 520, exposure=.35)
        if name == "mole": catcher(); mole(); camera((0, 0, 3.55), (.22, -1, .24), ortho=8.4); render(f"{out}/mole.png", 720, 780, exposure=.2)
        if name == "seal":
            w = mat("wax", "#a81f33", .28, coat=.6, sss=.15); rock((0, 0, 0), .95, w, 3, .05, (1, 1, .3), 4); lathe([(0, .02), (.5, .02), (.58, .14), (.66, .18), (.74, .14), (.77, 0)], w, (0, 0, .2), seg=64); box((-.12, -.08, .24), (.34, .12, .1), w, .03, (0, 0, -45)); box((.12, .04, .24), (.62, .12, .1), w, .03, (0, 0, 48)); camera((0, 0, .1), (0, -.0002, 1), ortho=2.5); render(f"{out}/seal.png", 200, 200)
        if name == "letters":
            for k, c in {"setup": "#d2b0a7", "key": "#ff6f58", "proof": "#ffb700", "data": "#04a894"}.items():
                reset(); lights(); envelope((0, 0, 0), (0, 0, 0), 1, c, "#5b1426"); camera((0, 0, .1), (0, -.35, 1), ortho=4.8); render(f"{out}/letter-{k}.png", 260, 200, exposure=-.35)
