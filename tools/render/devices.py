from kit import *

ALU = lambda: mat("alu", "#d9d4d3", .28, 1, bump=.03, bscale=60)
WHITE = lambda: mat("white", "#efe6e1", .42, coat=.15)
DARK = lambda: mat("dark", "#1b1216", .45)
RUB = lambda: mat("rubber", "#241a1e", .7)
TEAL = lambda: mat("teal", "#0f9f91", .35, coat=.3)
def LED(c="#19e6cf", e=9): return mat("led" + c, c, .4, emit=e)

def screen(c, w, h, rot, rows):
    """A lit display with a few interface blocks; lies in local x/z."""
    parent = bpy.data.objects.new("s", None); bpy.context.scene.collection.objects.link(parent)
    p = [box((0, 0, 0), (w, .02, h), mat("disp", "#0b3b3a", .12, emit=.9, coat=.6), .05)]
    for x, z, ww, hh, col, e in rows: p.append(box((x, .018, z), (ww, .012, hh), mat("ui" + col, col, .3, emit=e), .02))
    for o in p: o.parent = parent
    return place(parent, c, rot)

UI = [(-1.3, 2.55, 3.0, .28, "#d8fff9", 2.2), (-1.7, 1.2, 2.2, 1.0, "#19c2b0", 1.8), (1.0, 1.75, 2.0, .16, "#a8f3ea", 1.6), (1.0, 1.42, 1.6, .16, "#a8f3ea", 1.6), (.75, 1.09, 1.5, .16, "#5fd0c4", 1.4), (-.1, .5, 5.2, .2, "#ff9f90", 1.6)]

def laptop():
    box((0, 0, .06), (7.4, 5.2, .26), ALU(), .12, seg=6)
    box((0, -.55, .315), (6.5, 2.5, .02), mat("well", "#2a2024", .5), .05)
    key = mat("key", "#120c0f", .5)
    for r in range(5):
        n = 13
        for i in range(n):
            if r == 4 and 3 < i < 9: continue
            box((-3.0 + i * .5, -1.56 + r * .5, .32), (.42, .42, .06), key, .05, seg=2)
    box((0, .44, .32), (2.4, .42, .06), key, .05, seg=2)
    box((0, 1.62, .318), (2.6, 1.5, .012), mat("pad", "#c9c3c2", .3, .9), .05)
    lid = [box((0, 0, 0), (7.4, .17, 4.9), ALU(), .08, seg=6), box((0, .085, .1), (7.2, .02, 4.7), mat("bezel", "#0c080a", .25, coat=.5), .05), screen((0, .1, .32), 6.7, 4.2, (0, 0, 0), [(x * 1.12, z * 1.35 + .1, w * 1.1, h * 1.2, c, e) for x, z, w, h, c, e in UI])]
    e = bpy.data.objects.new("lid", None); bpy.context.scene.collection.objects.link(e)
    for o in lid: o.parent = e
    place(e, (0, -2.62, .3), (14, 0, 0))
    cyl((-2.6, -2.62, .3), .12, 5.2, RUB(), (0, 90, 0))
    return 2.6

def slots(y, z, n, w, m, dz=.12, x0=0):
    for i in range(n): box((x0, y, z + i * dz), (w, .04, .05), m, .015, seg=2)

def server():
    H = 9.4; box((0, 0, .15), (5.2, 5.4, H), WHITE(), .16, seg=6)
    for sx in (-2.1, 2.1):
        for sy in (-2.1, 2.1): cyl((sx, sy, 0), .28, .2, RUB())
    box((0, 2.68, .45), (4.6, .08, H - .6), mat("frontp", "#251a1f", .35, .4), .06)
    for i in range(6):
        z = .65 + i * 1.42; box((0, 2.72, z), (4.3, .16, 1.22), mat("bay", "#3a2b31", .32, .7), .05)
        for k in range(4): box((-1.45 + k * .72, 2.81, z + .15), (.62, .06, .92), mat("drive", "#55434a", .3, .85), .04); slots(2.85, z + .3 , 5, .42, DARK(), .12, -1.45 + k * .72)
        for k in range(4): ball((-1.45 + k * .72, 2.86, z + .96), .05, LED() if (i + k) % 5 else LED("#ffb52e", 8))
        cyl((1.72, 2.79, z + .62), .2, .08, mat("chrome", "#e8e2e0", .15, 1), (-90, 0, 0)); box((1.72, 2.82, z + .22), (.5, .04, .08), LED("#19e6cf", 6), .02)
    for i in range(11): box((2.6, .2, 1.1 + i * .62), (.05, 3.6, .2), DARK(), .02)
    box((0, 0, H + .14), (3.6, 3.6, .04), DARK(), .05)
    for i in range(9): box((0, -1.6 + i * .4, H + .16), (3.4, .16, .05), mat("grill", "#8d7d80", .3, .9), .02)
    return 4.8

def stack():
    for u in range(3):
        z = .15 + u * 2.35; box((0, 0, z), (6.4, 5.2, 2.05), ALU() if u != 1 else TEAL(), .16, seg=6)
        box((0, 2.58, z + .25), (5.8, .08, 1.55), mat("frontp", "#251a1f", .35, .4), .05)
        for k in range(8): box((-2.35 + k * .52, 2.64, z + .4), (.42, .06, .42), mat("port", "#0a0608", .6), .03); box((-2.35 + k * .52, 2.66, z + .9), (.2, .03, .07), LED() if (k * 3 + u) % 4 else LED("#ffb52e", 8), .01)
        box((2.2, 2.64, z + .45), (.95, .05, .95), mat("lcd", "#0c4a47", .15, emit=1.6), .03); box((2.1, 2.67, z + 1.05), (.5, .02, .1), LED("#d8fff9", 3), .01); box((2.15, 2.67, z + .75), (.6, .02, .08), LED("#19c2b0", 3), .01)
        for i in range(6): box((3.2, .1, z + .4 + i * .22), (.05, 3.4, .1), DARK(), .02)
        if u: 
            for sx in (-2.6, 2.6): cyl((sx, 2, z - .3), .22, .3, RUB()); cyl((sx, -2, z - .3), .22, .3, RUB())
    return 3.6

def router():
    box((0, 0, .15), (6.8, 5.0, 1.35), WHITE(), .38, seg=8); box((0, 0, .1), (6.5, 4.7, .3), RUB(), .1)
    box((0, 2.47, .5), (5.6, .08, .7), mat("frontp2", "#1b1216", .2, coat=.6), .05)
    for i in range(6): box((-2.2 + i * .55, 2.52, .78), (.2, .03, .1), LED() if i != 3 else LED("#ffb52e", 9), .02)
    for i in range(9): box((0, -1.5 + i * .3, 1.49), (3.6, .1, .03), DARK(), .02)
    for x in (-2.6, 2.6):
        cyl((x, -2.0, 1.3), .26, .5, RUB()); cyl((x, -2.0, 1.75), .17, 4.3, mat("ant", "#e4d9d5", .5), r2=.13)
        ball((x, -2.0, 6.05), .15, mat("ant", "#e4d9d5", .5))
    return 2.4

def phone():
    # stands on a small dock, tilted back a little
    box((0, -.2, 0), (3.0, 2.0, .32), ALU(), .14, seg=6)
    e = bpy.data.objects.new("ph", None); bpy.context.scene.collection.objects.link(e)
    parts = [box((0, 0, 0), (4.0, .42, 8.0), mat("frame", "#cfc8c6", .2, 1), .2, seg=8), box((0, .2, .08), (3.84, .05, 7.84), mat("glass", "#070405", .05, coat=1), .16, seg=6),
             screen((0, .225, .3), 3.5, 7.35, (0, 0, 0), [(0, 6.4, 3.0, .3, "#d8fff9", 1.8), (-.5, 5.2, 2.1, .75, "#eafffc", 1.5), (.5, 4.15, 2.1, .75, "#19c2b0", 2), (-.6, 3.1, 1.9, .75, "#eafffc", 1.5), (.4, 2.05, 2.3, .75, "#19c2b0", 2), (0, .5, 3.0, .5, "#0f6b64", 1.2)]),
             box((0, .235, 7.62), (.9, .02, .12), mat("cam", "#000000", .1), .05)]
    for o in parts: o.parent = e
    place(e, (0, -.1, .22), (6, 0, 0)); return 3.9

def chip():
    pcb = mat("pcb", "#0d6b5f", .38, coat=.5, vary=.25, bscale=1.2); gold = mat("gold", "#e9b765", .25, 1)
    box((0, 0, .2), (7.2, 7.2, .28), pcb, .06)
    for sx in (-3.1, 3.1):
        for sy in (-3.1, 3.1): cyl((sx, sy, 0), .22, .75, mat("brass", "#d2a24e", .25, 1), seg=6); cyl((sx, sy, .46), .34, .1, gold)
    box((0, 0, .5), (3.2, 3.2, .42), mat("ic", "#17100f", .35, bump=.05, bscale=50), .06); box((0, 0, .92), (2.0, 2.0, .05), mat("lidm", "#c9c2c0", .22, 1), .03)
    for i in range(12):
        t = -1.43 + i * .26
        for a in (0, 90, 180, 270):
            r = math.radians(a); x, y = t, 1.75; box((x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r), .47), (.12, .36, .06), gold, .015, (0, 0, a), 1)
    rng = random.Random(3)
    for i in range(26):
        x, y = rng.uniform(-3, 3), rng.uniform(-3, 3)
        if max(abs(x), abs(y)) < 2.25 or (abs(x) > 2.6 and abs(y) > 2.6): continue
        box((x, y, .48), (.34, .2, .14), mat("smd%d" % (i % 3), ["#2b2024", "#b89a7a", "#6f5a52"][i % 3], .4), .02, (0, 0, 90 * (i % 2)), 2)
    for k in range(3): cyl((-2.6, -1.4 + k * 1.0, .48), .34, .85, mat("cap", "#cfc8c6", .2, 1)); cyl((-2.6, -1.4 + k * 1.0, 1.3), .3, .05, DARK())
    box((2.7, .2, .48), (1.0, 2.6, .7), WHITE(), .06)
    for k in range(5): box((2.7, -.75 + k * .47, 1.12), (.4, .26, .1), DARK(), .03)
    for k in range(6): tube([(1.8, -1 + k * .16, .49), (2.1, -1.1 + k * .16, .49), (3.0, -1.9 + k * .16, .49), (3.5, -2.0 + k * .16, .49)], .02, gold)
    ball((-.9, 2.75, .56), .12, LED("#19e6cf", 14))
    return 1.0

def studio():
    world(); area((9, 14, 18), 9, 3600, "#fff1ea"); area((-16, 4, 9), 8, 900, "#ffb3a2"); area((6, -14, 10), 7, 1500, "#7ff0e2"); catcher()

if __name__ == "__main__":
    out = sys.argv[1]
    for name in sys.argv[2:]:
        reset(); studio(); aim = globals()[name](); camera((0, 0, aim), ISO, ortho=15); render(f"{out}/{name}.png", 560, 560, exposure=.5)
