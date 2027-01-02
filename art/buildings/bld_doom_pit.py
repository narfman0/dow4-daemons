"""Chaos Daemons doom pit: six huge horns grown out of a root of burning rock round a well of blood, ringed by drifting slabs of meat."""
from common_daemons import *
from staged import *


class S(SKit, DKit):
    """Stage clips (staged.py) and movers with a phase (common_daemons.py) in one kit. Order of the methods: SKit, DKit, Kit. emit, finish, door, key are SKit's; mover goes
    SKit -> DKit -> Kit and keeps its phase; only the clips need a hand: DKit writes the idle clip alone and divides by the seconds of every mover, which are 0 for parts."""

    def _own_clip(self, arm):
        if self.childs:
            bpy.ops.object.mode_set(mode="EDIT")
            for a, b in self.childs.items():
                arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
            bpy.ops.object.mode_set(mode="OBJECT")
        arm.animation_data_create()
        self.S.render.fps = 30
        for name, parts in self.stages.items():
            self._stage_clip(arm, name, parts, 30)
        every, clips = self.movers, list(self.stages)
        self.movers = {k: v for k, v in every.items() if v["turns"] or v["bob"] or v["sway"]}
        if self.movers:
            DKit._own_clip(self, arm)
            clips += self.clips
        self.movers, self.clips = every, clips


def disc(K, name, c, r, mat="rift", n=22, h=(0, .03, .04, .05), seed=1):
    """A ragged disc of warp light, flat at c, hidden there inside something solid; the clips carry it out and make it large (move, size)."""
    K.part(name, c)
    rnd = random.Random(seed)
    R = [r * (1 + (.11 if i % 2 else -.09) + rnd.uniform(-.05, .05)) for i in range(n)]
    P = lambda k, z: [(c[0] + R[i] * k * cos(2 * pi * i / n), c[1] + R[i] * k * sin(2 * pi * i / n), c[2] + z) for i in range(n)]
    with K.on(name):
        K.loft([P(1, h[0]), P(.74, h[1]), P(.48, h[2]), P(.16, h[3])], mat)
    K.aside.add(name)
    return name


K = S("daemons", "bld_doom_pit")
palette(K, "copper_dk", "void", "bone", "iron")
cast(K, step=22.5)
fires(K, k=1.6)
OUT = {}


def horn(n, l, col):
    """Fibrous grey-brown hide: long wrinkles along the horn, black in patches, glowing dull orange at the root."""
    s = Sh(n, l)
    fib = s.noise(1.0, 6, s.vec(s.mul(s.add(s.x, s.mul(s.z, .35)), 6.5), s.mul(s.y, 6.5), s.mul(s.z, 3.0)), 1.4)
    col = s.mix(s.ramp(fib, .50, .66, 0, .9), col, (156, 146, 130))
    col = s.mix(s.ramp(fib, .47, .34, 0, .85), col, (52, 46, 41))
    burnt = s.mul(s.ramp(s.noise(.38, 2), .52, .56), s.ramp(s.z, 4.0, 4.6))
    col = s.mix(s.mul(burnt, .85), col, (32, 30, 30))
    root = s.ramp(s.add(s.z, s.mul(s.noise(1.0, 4), 2.2)), 2.7, 1.2)
    vein = s.m("ABSOLUTE", s.add(s.noise(1.0, 5, s.vec(s.mul(s.x, 1.5), s.mul(s.y, 1.5), s.mul(s.z, 1.1)), 1.2), -.5))
    col = s.mix(s.mul(s.ramp(vein, .16, .03, 0, .95), root), col, (170, 74, 42))
    hot = s.mul(s.ramp(vein, .030, .006), root)
    OUT["hot"] = s.mix(hot, (0, 0, 0), (214, 78, 30))
    OUT["fib"] = fib
    return s.mix(hot, col, (226, 104, 48))


def meat(n, l, col):
    """Raw red, dark pits, the rounded edges scraped pale."""
    s = Sh(n, l)
    col = s.mix(s.ramp(s.cells(3.4, "F1", s.warp(.16, 6)), .30, .16, 0, .9), col, (52, 13, 17))
    col = s.mix(s.ramp(s.noise(5, 4), .52, .62, 0, .6), col, (84, 14, 18))
    g = n.new("ShaderNodeNewGeometry")
    x = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], x.inputs[0])
    rim = s.mul(s.ramp(x.outputs[2], .93, .72), s.ramp(x.outputs[2], .05, .35))
    return s.mix(s.mul(rim, s.ramp(s.noise(6, 4), .46, .58, 0, .8)), col, (232, 168, 158))


def blood(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(1.4, 5, None, 1.5), .42, .62), col, (62, 8, 12))


K.mat("horn", (108, 98, 86), (72, 63, 55), (172, 160, 142), rough=.75, scale=1.2, bump=.6, glow=1, wear=.8, extra=horn)
glow_only(K, "horn", OUT["hot"], .55)
relief(K, "horn", OUT["fib"], .07, .9)
K.mat("meat", (140, 20, 26), (108, 14, 19), (222, 120, 110), rough=.38, scale=1.0, bump=.6, wear=.6, extra=meat)
K.mat("blood", (112, 14, 18), (78, 8, 12), (170, 40, 40), rough=.12, scale=1, wear=0, extra=blood)
K.mat("gut", (74, 24, 22), (36, 20, 19), (128, 58, 50), rough=.5, scale=2, bump=.7)

SLABS = [(1.03, -5.53, 11, 2.45), (4.93, -4.2, 50, 2.12), (0.08, -7.33, 1, 1.79), (-5.59, 0.41, 86, 2.45), (-5.46, 3.43, 58, 2.12),
         (-0.7, 3.83, 10, 3.1), (3.5, 5.4, 147, 2.12), (3.78, 0.99, 105, 3.1), (-7.27, 0.78, 84, 1.79), (-6.41, -0.84, 97, 2.12),
         (-6.25, 1.6, 75, 2.12), (-6.7, 2.91, 66, 1.79), (-5.45, 4.85, 48, 1.79), (-5.05, 2.42, 64, 2.45), (-3.45, -3.29, 133, 2.78),
         (-4.73, 0.49, 84, 2.78), (-3.07, -5.7, 152, 2.12), (-3.7, 4.2, 41, 2.45), (-4.94, -4.18, 130, 2.12), (-3.0, -4.75, 148, 2.45),
         (-2.5, 1.73, 55, 3.43), (-2.28, -3.18, 144, 3.1), (-3.76, 1.01, 75, 3.1), (-3.96, 2.61, 57, 2.78), (-3.98, -6.15, 147, 1.79),
         (-1.94, -7.07, 165, 1.79), (-3.05, -0.12, 92, 3.43), (-0.82, -2.96, 164, 3.43), (-0.61, -6.45, 175, 2.12), (0.05, 7.3, 0, 1.79),
         (-1.35, -4.58, 163, 2.78), (0.93, 4.65, 169, 2.78), (-1.04, -5.53, 169, 2.45), (-0.97, 6.37, 9, 2.12), (1.56, 6.25, 166, 2.12),
         (-0.21, -3.92, 177, 3.1), (-0.12, 3.03, 2, 3.43), (1.52, 3.58, 157, 3.1), (-0.05, 5.59, 1, 2.45), (2.58, 4.97, 153, 2.45),
         (1.77, 2.48, 145, 3.43), (3.06, 0.13, 93, 3.43), (2.55, -1.71, 56, 3.43), (2.69, -2.85, 44, 3.1), (3.26, 6.53, 154, 1.79),
         (3.77, -1.08, 74, 3.1), (4.26, -2.15, 63, 2.78), (4.76, -0.02, 90, 2.78), (5.46, 4.85, 132, 1.79), (5.54, -0.94, 81, 2.45),
         (5.49, 1.18, 102, 2.45), (4.76, -3.0, 58, 2.45), (6.0, -2.43, 68, 2.12), (6.26, -3.81, 59, 1.79), (7.22, -1.23, 80, 1.79),
         (6.46, 0.21, 92, 2.12), (7.14, 1.58, 103, 1.79)]


def floor(y):
    """The height the game's units walk at, in model units (scale 1.21), y = place along the lane."""
    P = [(0, .33), (4.2, .36), (4.7, .74), (8.3, .76), (9.5, .58), (10.7, 0)]
    d = max(-y, 0)
    for (a, p), (c, q) in zip(P, P[1:]):
        if d <= c:
            return p + (q - p) * (d - a) / (c - a)
    return 0


def slabs():
    """Every slab that hangs over the two front lanes has a joint of its own: the clip "door" lets it down to the floor the units walk on, or into the rift. The others rise in groups."""
    G = {}
    for i, (x, y, yaw, z) in enumerate(SLABS):
        r = sqrt(x * x + y * y)
        lane = (y < 1.0 and abs(x) < 5.6) or (y < -1.5 and abs(x) < 6.1)
        G.setdefault(("lane", i) if lane else ("rest", round(degrees(atan2(y, x)) / 30), r > 5.3), []).append(i)
    R = lambda k: min(sqrt(SLABS[i][0] ** 2 + SLABS[i][1] ** 2) for i in G[k])
    for n, k in enumerate(sorted(G, key=R)):
        name, t = f"slab{n}", .50 + .40 * n / (len(G) - 1)
        x, y, yaw, z = SLABS[G[k][0]]
        with rise(K, name, t, t + .06, z + 1.15, (x, y, z)):
            for i in G[k]:
                x, y, yaw, z = SLABS[i]
                with K.at(T(x, y, z), rz(yaw + (180 if i % 2 else 0))):
                    meat_slab(K, 1.99, 1.03, .32, "meat", i + 1, None, 8, .024, .30)
        if k[0] == "lane":
            gone = sqrt(x * x + y * y) < 3.95                       # (over the rift: it is swallowed)
            K.door(name, move=(0, 0, (-1.35 if gone else floor(y) - .03) - z), at=(.0 if gone else .12, .75 if gone else .95))
    print("NEW slabs", len(G), "groups,", sum(k[0] == "lane" for k in G), "in the lanes")


slabs()

# ---- the six horns: (x, y, z, radius) ---------------------------------------------------------------------------------
HORNS = [[(1.55, 1.15, 1.9, .80), (1.82, 1.24, 3.3, .60), (1.92, 1.24, 4.6, .46), (2.07, 1.18, 6.1, .36), (1.80, 1.17, 7.75, .27), (1.39, .94, 9.3, .18), (.86, .51, 10.8, .10), (.12, -.10, 12.05, .008)],
         [(1.80, -.65, 1.9, .82), (2.18, -.80, 3.3, .60), (2.24, -.82, 4.6, .46), (2.26, -.86, 6.2, .36), (2.00, -.73, 7.74, .27), (1.32, -.57, 9.2, .17), (.52, -.45, 10.5, .06), (.22, -.42, 10.85, .008)],
         [(1.00, -1.80, 1.9, .80), (1.16, -2.18, 3.3, .60), (1.22, -2.26, 4.6, .47), (1.19, -2.21, 5.9, .38), (1.07, -2.00, 7.27, .29), (.64, -1.53, 8.45, .19), (.26, -1.01, 9.65, .10), (.05, -.45, 10.7, .008)],
         [(-1.70, -1.35, 1.9, .84), (-2.10, -1.65, 3.3, .62), (-2.20, -1.62, 4.6, .47), (-2.14, -1.49, 6.0, .37), (-1.97, -1.21, 7.3, .27), (-1.62, -.98, 8.3, .19), (-1.07, -.47, 9.5, .10), (-.49, -.14, 11.48, .008)],
         [(-1.50, 1.20, 1.9, .84), (-1.80, 1.50, 3.3, .60), (-1.92, 1.66, 4.6, .47), (-2.04, 1.77, 6.2, .38), (-1.96, 1.70, 7.8, .28), (-1.66, 1.43, 9.35, .18), (-1.21, 1.00, 10.9, .10), (-.37, .59, 12.26, .008)],
         [(-.55, 1.60, 1.9, .76), (-.72, 2.02, 3.3, .56), (-.76, 2.12, 4.5, .44), (-.78, 2.16, 5.6, .36), (-.82, 2.05, 7.0, .29), (-.57, 1.42, 8.4, .18), (-.23, .50, 9.6, .08), (-.10, .10, 10.1, .008)]]



AWAY = [158, 133, 107, -107, -142, -179]                            # where each horn stands when the pit is open: degrees from the front, + = towards +x
LEVELS = 3


def horn_part(P, seed, n=12, steps=26):
    """One horn: flattened, with a keel outside, layered sheaths low down and wrinkles running up it. Three stiff pieces, one growing out of the other:
    joints d0 (door: to the side and over) > w1 (work) > d1 (door) > w2 (work) > d2 (door)."""
    C = [spline(P, i / steps) for i in range(steps + 1)]
    pos, O, W, out = [Vector(c[:3]) for c in C], [], [], None
    for i, c in enumerate(C):
        d = (pos[min(i + 1, steps)] - pos[max(i - 1, 0)]).normalized()
        out = Vector((c[0], c[1], 0)).normalized() if i < steps * .8 else out
        out = (out - d * out.dot(d)).normalized()
        O.append(out); W.append(d.cross(out))

    def rad(i, a, ridge=0.0):
        t, z = i / steps, C[i][2]
        lip = 1 + .13 * ((t * 13 + seed * .37) % 1) * max(0, 1 - t * 1.3)
        r = max(C[i][3], .006) * lip * (1 - .17 * min(1, max(0, (z - 3.4) / 1.5)))
        return r * (1 + .15 * max(0, cos(a)) ** 4 + .11 * noise.noise((cos(a) * 1.6 + seed * 5, sin(a) * 1.6, t * 7)) + ridge)

    def point(i, a, r):
        return pos[i] + (O[i] * cos(a) + W[i] * sin(a) * .92) * r

    def row(i, k=1.0):
        L = []
        for j in range(n):
            a = 2 * pi * j / n + .5 * i / steps
            v = point(i, a, rad(i, a, .05 * (j % 2)) * k)
            f = Vector((v.x - .01, v.y + .03))
            if v.z < 3.6 and f.length < 1.76:                       # keep out of the well
                f = f.normalized() * 1.76
                v = Vector((f.x + .01, f.y - .03, v.z))
            L.append(v)
        return L
    at = lambda z: min(range(steps), key=lambda i: abs(C[i][2] - z))
    i1, i2 = at(4.9), at(P[-1][2] * .68)
    a = Vector(P[0][:3])
    o = Vector((a.x, a.y, 0)).normalized()
    side = Vector((-o.y, o.x, 0))                                   # turning about it leans the horn outwards
    N = [f"{k}_{seed}" for k in ("d0", "w1", "d1", "w2", "d2")]
    foot = Vector((a.x, a.y, 1.3))
    for name, p in zip(N, (foot, foot, pos[i1], pos[i1], pos[i2])):
        K.part(name, p)
    for child, parent in zip(N[1:], N):
        K.under(child, parent)
    with K.on(N[1]):
        K.loft([row(i) for i in range(i1 + 1)] + [row(i1, .7)], "horn")
        K.ball(pos[i1], C[i1][3] * .78, "gut", 8, 5)
        b, c = Vector(P[1][:3]), Vector(P[2][:3])
        K.organic([("limb", [a * .62 - Vector((0, 0, .7)), a, b, b.lerp(c, .4)], [.74, .98, .68, .42]),
                   ("limb", [a + o * .30 + Vector((0, 0, .7)), a + o * .42 - Vector((0, 0, .1)), a * .9 + o * .15 - Vector((0, 0, 1.3))], [.26, .55, .30]),
                   ("cut", (0, -.03, 2.9), (1.72, 1.72, 1.6))], "horn", voxel=.10, tris=560, bumps=.09, bump_size=.45, smooth=2)
    with K.on(N[3]):
        K.loft([row(i1, .72), row(i1, 1.05)] + [row(i) for i in range(i1 + 1, i2 + 1)] + [row(i2, .7)], "horn")
        K.ball(pos[i2], C[i2][3] * .78, "gut", 8, 5)
    with K.on(N[4]):
        K.loft([row(i2, .72), row(i2, 1.06)] + [row(i) for i in range(i2 + 1, steps + 1)], "horn")

    # fire climbing up the inside: clip "make"
    for lev, (z0, z1, host) in enumerate(((3.75, 4.75, N[1]), (5.25, C[i2][2] - .35, N[3]), (C[i2][2] + .30, C[-1][2] - 1.5, N[4]))):
        j0, j1 = at(z0), max(at(z1), at(z0) + 2)
        d = O[(j0 + j1) // 2] * C[j1][3] * .50
        name = f"fire{lev}_{seed}"
        K.part(name, pos[(j0 + j1) // 2] + d); K.under(name, host)
        with K.on(name):
            for mat, half, r0, r1 in (("forge", 50, .78, 1.07), ("glow", 19, .80, 1.13)):
                L = []
                for i in [*range(j0, j1, 1 if j1 - j0 < 4 else 2), j1]:
                    h = radians(half) * (.22 + .88 * sin(pi * (i - j0 + .25) / (j1 - j0 + .5))) * (1 + .16 * (i // 2 % 2))
                    A = [pi + h * q for q in ((-1, 0, 1) if half < 30 else (-1, -.4, .4, 1))]
                    L.append([point(i, q, rad(i, q) * r1) + d for q in A] + [point(i, q, rad(i, q) * r0) + d for q in A[::-1]])
                K.loft(L, mat)
        K.aside.add(name)
        step, last = lev * 6 + (seed * 5 + 2) % 6, LEVELS * 6
        K.key("make", name, (0, {}), (step * .3, {}), ((step + 1) * .3, dict(move=-d)), (last * .3, dict(move=-d)), ease=False)

    # door: round to its side of the pit, over and down like a petal
    f0, f1 = degrees(atan2(a.x, -a.y)), AWAY[seed]
    turn = ((f1 - f0 + 180) % 360) - 180
    q = (rz(turn).to_3x3() @ Matrix.Rotation(radians(36), 3, side)).to_quaternion()
    to = Vector((2.95 * sin(radians(f1)), -2.95 * cos(radians(f1)), .75))
    K.door(N[0], move=to - foot, turn=degrees(q.angle), axis=q.axis, at=(0, .95))
    K.door(N[2], turn=66, axis=side, at=(.05, 1))
    K.door(N[4], turn=62, axis=side, at=(.10, 1))
    # work: a slow breath, each horn a little after the one beside it
    w = lambda t: .5 - .5 * cos(2 * pi * (t - .05 * seed))
    K.key("work", N[1], *[(.5 * k, dict(turn=15 * w(k / 12), axis=side)) for k in range(13)], ease=False)
    K.key("work", N[3], *[(.5 * k, dict(turn=-13 * w(k / 12 - .08), axis=side)) for k in range(13)], ease=False)
    t = .17 + .035 * seed
    for name, x, y in ((N[0], t, t + .16), (N[2], t + .13, t + .28), (N[4], t + .25, t + .40)):
        grow(K, name, x, y, new=False)


for i, P in enumerate(HORNS):
    horn_part(P, i)

# ---- the well ---------------------------------------------------------------------------------------------------------
WELL = Vector((.01, -.03, 0))
SINK = -4.6


def arclathe(prof, a0, a1, mat, n):
    """Part of a ring with a closed section and a material per band: prof as for lathe()."""
    m, V, F, M = len(prof), [], [], []
    for j in range(n + 1):
        a = radians(a0 + (a1 - a0) * j / n)
        V += [(r * cos(a), r * sin(a), z) for r, z, *_ in prof]
    for j in range(n):
        for k in range(m):
            q = prof[(k + 1) % m]
            F.append((j * m + k, j * m + (k + 1) % m, (j + 1) * m + (k + 1) % m, (j + 1) * m + k)); M.append(q[2] if len(q) > 2 else mat)
    F += [tuple(range(m))[::-1], tuple(range(n * m, n * m + m))]; M += ["gut", "gut"]
    K.emit(V, F, M)


with K.at(Matrix.Translation(WELL)):
    with rise(K, "bowl", .03, .24, 4.6, (0, 0, 1)):
        with K.at(Matrix.Translation(-WELL)):
            K.organic([("ball", (0, -.05, 1.25), (2.05, 2.0, 1.25)), ("limb", [(.05, -.15, 1.0), (.05, -.12, 0), (.08, -.1, -.45)], [1.75, 1.25, .55]),
                       ("limb", [(.9, .1, .9), (.75, .02, -.40)], [.9, .30]), ("limb", [(-.9, -.4, .9), (-.7, -.3, -.42)], [.9, .30]),
                       ("cut", (0, -.03, 2.45), (1.72, 1.72, 1.15)), ("cut", (0, -.03, 3.3), (1.72, 1.72, 1.3))], "horn", voxel=.10, tris=1300, bumps=.09, bump_size=.45, smooth=2)
        lathe(K, [(1.46, 1.3, "gut"), (1.72, 1.3, "copper_dk"), (1.72, 3.24, "copper_dk"), (1.46, 3.24, "gut")], "gut", 40)
        for i in range(20):                                         # staves inside, wet and dark
            with K.at(rz(18 * i), T(1.44, 0, 2.62)):
                K.box((0, 0, 0), (.14, .22, 1.20), "gut", 0, ry(3))
        L = []                                                      # the blood: slow rings, a little higher at the edge
        for r in (1.47, 1.40, 1.2, 1.0, .8, .6, .4, .2, .02):
            L.append([(r * cos(2 * pi * i / 32), r * sin(2 * pi * i / 32), 1.99 + .025 * cos(r * 13) + .03 * noise.noise((r * cos(2 * pi * i / 32) * 2, r * sin(2 * pi * i / 32) * 2, 1))) for i in range(32)])
        K.loft([[(1.47 * cos(2 * pi * i / 32), 1.47 * sin(2 * pi * i / 32), 1.7) for i in range(32)]] + L, "blood")
        for x, y, s, f in ((.55, .35, .42, (-.4, -.6, .5)), (-.6, .1, .38, (.5, -.7, .3)), (.1, -.75, .36, (.1, .5, .8))):
            skull_lo(K, (x, y, 2.03), s, "bone", "void", f)
        for x, y, a in ((-.2, .75, 30), (.75, -.35, 110), (-.65, -.5, 160)):
            with K.at(T(x, y, 2.02), rz(a)):
                K.tube([(-.26, 0, .0), (0, .05, .07), (.26, 0, .02)], [.05, .035, .05], "bone", 6, 5)
    K.door("bowl", move=(0, 0, SINK), at=(0, .8))

    RIM = [(1.44, 3.42, "edge"), (1.44, 3.20, "copper_dk"), (1.88, 3.20, "cast"), (1.99, 3.27, "edge"), (1.99, 3.36, "cast"), (1.94, 3.41, "edge"), (1.84, 3.42, "cast"), (1.82, 3.385, "cast"),
           (1.60, 3.385, "copper_dk"), (1.58, 3.44, "edge"), (1.50, 3.46, "cast")]
    for k in range(8):                                              # the lip: eight pieces that fly apart
        a = 45 * k + 23
        u = Vector((cos(radians(a)), sin(radians(a)), 0))
        front = u.y < -.10
        with grow(K, f"lip{k}", .22 + .01 * k, .33 + .01 * k, u * 1.72 + Vector((0, 0, 3.3))):
            arclathe(RIM, a - 22.42, a + 22.42, "cast", 6)
            for q in (-14, 8.5):                                    # row of teeth let into the rim, a barbed nail between each two
                with K.at(rz(a + q)):
                    K.prism([(1.83, -.20), (1.83, .20), (1.62, 0)], 3.37, 3.425, "edge", .012)
                with K.at(rz(a + q + 11.25)):
                    K.cyl((1.86, 0, 3.38), (1.86, 0, 3.47), .085, "iron", .065, 8, .015)
                    K.spike((1.86, 0, 3.44), (1.80, 0, 3.92), .055, "iron", (.02, 0, 0), 6, 3)
        K.key("door", f"lip{k}", (0, {}), (.80, dict(move=u * 2.25 + Vector((0, 0, (-1.35 if front else .10) - 3.3)), size=1.7)), (.9, dict(move=u * 2.25 + Vector((0, 0, (-1.35 if front else .10) - 3.3)), size=1.7)))

    for k, (z, m, way) in enumerate(((3.17, 12, 1), (2.80, 12, -1))):       # two rings of fangs that grind against each other
        K.part(f"grind{k}", (0, 0, z)); K.under(f"grind{k}", "bowl")
        with K.on(f"grind{k}"):
            for i in range(m):
                with K.at(rz(360 * (i + .5 * k) / m)):
                    K.spike((1.47, 0, z), (.86 if i % 2 else 1.0, 0, z + .10), .125, "bone", (0, 0, -.05), 5, 3)
        K.key("work", f"grind{k}", (0, {}), (6, dict(turn=way * 120)), ease=False)

    disc(K, "fire", (0, 0, 1.80), 1.27, seed=3); K.under("fire", "bowl")
    K.key("work", "fire", *[(.5 * k, dict(move=(0, 0, .72 + .10 * (k % 2)), size=(1.0 - .05 * (k % 2), 1.0 - .05 * (k % 2), 5), turn=-60 * k, axis=(0, 0, 1))) for k in range(13)])
    K.key("study", "fire", *[(.75 * k, dict(move=(0, 0, .40 + .25 * w), size=(.45 + .50 * w, .45 + .50 * w, 3), turn=-45 * k, axis=(0, 0, 1))) for k in range(9) for w in [.5 - .5 * cos(2 * pi * k / 8)]])

    # the great maw under it, small inside the rock until the door opens
    disc(K, "rift", (0, 0, .42), 1.05, seed=5)
    K.part("jaw", (0, 0, .80)); K.aside.add("jaw")
    with K.on("jaw"):
        K.loft([[((1.15 + (.085 + .02 * (i % 2)) * cos(b) + .02 * sin(5 * t)) * cos(t), (1.15 + (.085 + .02 * (i % 2)) * cos(b) + .02 * sin(5 * t)) * sin(t), .80 + .085 * sin(b)) for b in (2 * pi * j / 6 for j in range(6))]
                for i in range(33) for t in [2 * pi * (i % 32) / 32]], "meat", caps=(False, False))
        for i in range(18):
            with K.at(rz(20 * i)):
                K.spike((1.14, 0, .83), (.70 if i % 2 else .84, 0, .86), .062, "bone", (0, 0, .05), 5, 3)
    at = lambda z, r, h: dict(move=(0, 0, z), size=(r, r, h))
    K.key("door", "rift", (0, {}), (.12, {}), (.75, at(-.22, 3.0, 1.6)), (.9, at(-.22, 3.15, 1.6)))
    K.key("door", "jaw", (0, {}), (.16, {}), (.80, at(-.60, 2.95, 2.0)), (.9, at(-.60, 3.05, 2.0)))
    for name, z, r, h, t in (("rift", -.22, 3.15, 1.6, .0), ("jaw", -.60, 3.05, 2.0, .02)):            # the ground opens first, and closes round the foot of the horns
        K.key("build", name, (0, at(z, .02, .1)), (t * BT, at(z, .02, .1)), ((t + .07) * BT, at(z, r, h)), (.46 * BT, at(z, r, h)), (.58 * BT, {}))
tally(K)
finish(K, tris=(2000, 34548))
