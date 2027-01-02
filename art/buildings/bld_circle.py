"""Chaos Daemons summoning circle: a dark round temple wall with a marble coping, open on one side over red steps, a pit ringed with
red in its floor, and five obelisks chained to it.

build: cracks of fire in the ground, floor and steps, the wall grows round it sector by sector, piers and low coping, the obelisks one after the other, their chains, last the high crescent.
study: a warp pool rises in the pit and turns, the kerb and the four red loops glow with it, all in one slow pulse. It makes no units: no door, no work."""
from kit import *
from common_daemons import *
import common_daemons as CD
from staged import *


class S(SKit, DKit):
    """The stage kit (staged.py) together with the daemons' movers, which have a phase of their own (common_daemons.py). Order of the methods: S, SKit, DKit, Kit: emit and finish are
    SKit's, mover goes through both, _own_clip writes the stage clips, then SKit's parents and DKit's idle loop for what really moves in it."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.held = {}

    def hold(self, name, build=True, **k):
        """This part lies so (move, turn, size) while the building is idle or going up; only its clips bring it out. Built where it shows itself."""
        self.key("idle", name, (0, k))
        self.held[name] = self.stages.pop("idle")[name][0][0]
        if build:
            self.key("build", name, (0, k), (BT, k))
        self.aside.add(name)

    def _own_clip(self, arm):
        self.S.render.fps, self.clips = 30, []
        arm.animation_data_create()
        for name, parts in self.stages.items():
            self._stage_clip(arm, name, parts, 30)
        stages, every = self.clips, self.movers
        self.movers = {k: v for k, v in every.items() if v["turns"] or v["bob"] or v["sway"]} or {STATIC: dict(seconds=2.0, axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0)}
        super()._own_clip(arm)                                # (the idle clip is the one left active)
        self.movers, self.clips = every, stages + self.clips
        for name, (_, move, turn, axis, size) in self.held.items():
            pb = arm.pose.bones[name]
            pb.rotation_mode = "QUATERNION"
            R = pb.bone.matrix_local.to_3x3().inverted()
            pb.location, pb.rotation_quaternion = R @ move, Matrix.Rotation(radians(turn), 3, R @ axis).to_quaternion()
            pb.scale = [max(1e-3, abs(sum(R[j][r] * size[r] * R[j][r] for r in range(3)))) for j in range(3)]
            for path in ("rotation_quaternion", "location", "scale"):
                for f in (0, 30):
                    pb.keyframe_insert(path, frame=f)


K = S("daemons", "bld_circle")
palette(K, "void", "rock", "lacquer", "marble", "steel")
fires(K, k=1.3)
K.mat("iron", (62, 57, 53), (40, 37, 34), (128, 120, 110), rough=.5, metal=.35, scale=2.2, bump=.6, wear=1.0)
K.mat("slab", (62, 55, 47), (40, 36, 31), (124, 110, 92), rough=.7, scale=1.6, bump=.6, wear=1.0)
K.mat("line", (158, 50, 42), (112, 34, 28), (222, 122, 100), rough=.5, scale=2, glow=.05)
K.mat("mossy", (52, 74, 58), (36, 48, 40), (100, 140, 108), rough=.5, scale=3)
UX, UY = cos(radians(143)), sin(radians(143))
C = (-.07, .10)
A0, A1, H0, H1 = 194, 451, 263, 382                                # wall, and its high part, degrees round C

def arcs(prof, a0, a1, mat, n, steps):
    """arcwall in n lengths, so that it can grow bit by bit (a hair apart, or finish() would weld them)."""
    for i in range(n):
        q = (a1 - a0) / n
        arcwall(K, prof, a0 + q * i + .02, a0 + q * (i + 1) - .02, mat, steps)


def along(a0, a1, n):
    """Piece by direction, seen from the middle of the wall: n of them between a0 and a1 degrees."""
    def cell(c):
        a = (degrees(atan2(c.y - C[1], c.x - C[0])) - a0 + 60) % 360 - 60
        return max(0, min(n - 1, int(a / (a1 - a0) * n)))
    return cell


AROUND = lambda c, p: c
rnd = random.Random(5)


def panels(high):
    """Pilasters of the inner wall with a cut sign between each two; the high ones belong to the crescent."""
    k = 22
    for i in range(k + 1):
        a = A0 + 4 + (A1 - A0 - 8) * i / k
        top = 2.44 if H0 < a < H1 else 1.78
        if (top > 2) == high:
            with K.at(rz(a), T(2.72, 0, 0)):
                K.box((0, 0, (1 + top) / 2), (.13, .13, top - 1), "rock", .02)
                K.box((-.03, 0, 1.06), (.16, .20, .14), "slab", 0)
                if high:
                    K.box((-.03, 0, 1.86), (.15, .19, .09), "slab", 0)
                    K.box((-.03, 0, 2.38), (.16, .20, .12), "slab", 0)
        for z in (1.40, 2.10):
            if i < k and z < top and (z > 2) == high:
                with K.at(rz(a + (A1 - A0 - 8) / k / 2), T(2.76, 0, z), ry(-90)):
                    (w, h, t), x, y = SIGNS[i, z]
                    K.box((0, 0, 0), (w, h, .07), "slab", 0, rz(t))
                    K.box((x, y, 0), (.07, .12, .06), "slab", 0)


with K.at(T(C[0], C[1], 0)):
    with pieces(K, "foot", .05, .13, sink=.8, dur=.08):             # base ring
        arcwall(K, [(3.3, -.12), (4.08, -.12), (4.13, -.05), (4.13, .10), (4.05, .20), (3.3, .22)], A0, A1, "lacquer", 40)
        arcwall(K, [(3.4, .15), (3.92, .15), (3.92, .28), (3.84, .34), (3.4, .34)], A0, A1, "rock", 40)
    with pieces(K, "wall", .18, .50, along(A0, A1, 10), sink=2.75, dur=.10, order=AROUND):
        arcs([(2.76, .2), (3.76, .2), (3.36, 1.80), (2.76, 1.80)], A0, A1, "slab", 10, 4)
        n = 16
        for i in range(n):                                              # facing of big rough blocks, lying back with the wall
            a, b = A0 + (A1 - A0) * i / n, A0 + (A1 - A0) * (i + 1) / n
            for z0, z1 in ((.32, 1.78),):
                sh = (b - a) * .5 if z0 > 1 else 0
                d = .035 + rnd.uniform(0, .03)
                r = lambda z, o: 3.76 - .25 * (z - .2) + o
                q0, q1 = max(A0, a + sh) + .16, min(A1, b + sh) - .16
                if q1 > q0 + 2:
                    arcwall(K, [(r(z0, -.1), z0 + .012), (r(z0, d - .02), z0 + .012), (r(z0, d), z0 + .05), (r(z1, d), z1 - .05), (r(z1, d - .02), z1 - .012), (r(z1, -.1), z1 - .012)], q0, q1, "rock", 3, .03)
        SIGNS = {(i, z): (rnd.choice(((.30, .05, 0), (.05, .22, 0), (.22, .05, 35), (.22, .05, -35))), rnd.uniform(-.1, .1), rnd.uniform(-.07, .07))
                 for i in range(22) for z in (1.40, 2.10) if z < (2.44 if H0 < A0 + 4 + (A1 - A0 - 8) * i / 22 < H1 else 1.78)}
        panels(False)
        for a, s in ((H0, -1), (H1, 1)):                                # shoulders carrying the ends of the high coping
            with K.at(rz(a), rx(90)):
                K.prism([(2.72, 1.8), (3.42, 1.8), (3.24, 2.5), (2.72, 2.5)], -.22 * s - .10, -.22 * s + .10, "rock", .02)
                K.prism([(2.80, 1.95), (3.24, 1.95), (3.14, 2.36), (2.80, 2.36)], -.32 * s - .03, -.32 * s + .03, "slab", .015)
    with pieces(K, "coping", .50, .60, along(A0, A1, 16), sink=2.2, dur=.05, order=AROUND):
        for a0, a1 in ((A0, H0), (H1, A1)):                         # low coping: stone bed, marble slabs
            arcs([(2.64, 1.76), (3.44, 1.76), (3.48, 1.80), (3.48, 1.88), (3.40, 1.92), (2.70, 1.92), (2.64, 1.88)], a0 - 1, a1 + 1, "slab", 4, 3)
            k = 4
            for i in range(k):
                a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
                arcwall(K, [(2.68, 1.90), (3.42, 1.90), (3.42, 1.975), (3.39, 2.0), (2.71, 2.0), (2.68, 1.975)], a + .25, b - .25, "marble", 3, .025)
    with pieces(K, "crescent", .78, .94, along(H0, H1, 7), sink=3.1, dur=.07, order=lambda c, p: abs(c - 3)):
        arcs([(2.76, 1.7), (3.38, 1.7), (3.18, 2.54), (2.76, 2.54)], H0, H1, "slab", 7, 3)
        panels(True)
        m = 7
        for i in range(m):
            a, b = H0 + (H1 - H0) * i / m, H0 + (H1 - H0) * (i + 1) / m
            arcwall(K, [(3.1, 1.92), (3.36, 1.92), (3.38, 1.96), (3.24, 2.44), (3.20, 2.48), (2.9, 2.48)], a + .2, b - .2, "rock", 3, .03)
        arcs([(2.60, 2.44), (3.34, 2.44), (3.52, 2.56), (3.52, 2.63), (2.50, 2.63), (2.50, 2.56)], H0 - 2.6, H1 + 2.6, "slab", 7, 3)
        for i in range(7):
            a, b = H0 - 1.4 + (H1 - H0 + 2.8) * i / 7, H0 - 1.4 + (H1 - H0 + 2.8) * (i + 1) / 7
            arcwall(K, [(2.62, 2.60), (3.40, 2.60), (3.40, 2.695), (3.37, 2.72), (2.65, 2.72), (2.62, 2.695)], a + .22, b - .22, "marble", 3, .025)
        for r in (2.565, 3.455):                                        # red seam round the high coping
            arcs([(r - .035, 2.61), (r + .035, 2.61), (r + .025, 2.672), (r - .025, 2.672)], H0 - 2.2, H1 + 2.2, "line", 7, 3)
        for a in (H0 - 1.95, H1 + 1.95):
            with K.at(rz(a), T(3.01, 0, 2.64)):
                K.box((0, 0, 0), (.90, .055, .064), "line", 0)
    wholes("star link_chain", globals(), vars(CD))
    with pieces(K, "floor", .08, .24, sectors(8, mid=C, rs=(1.0,)), sink=1.5, dur=.07, order=lambda c, p: (c[1], c[2])):
        # floor: paving in two rings, pit with a red kerb, four red loops let into the floor
        lathe(K, [(1.32, .2), (2.80, .2), (2.80, .93), (1.32, .93)], "slab", 44)
        for r0, r1, cnt, o in ((1.60, 2.16, 18, 4), (2.18, 2.80, 24, 0)):
            for i in range(cnt):
                a = o + 360 * i / cnt
                h = .985 + rnd.uniform(-.008, .012)
                arcwall(K, [(r0 + .012, .90), (r1 - .012, .90), (r1 - .012, h - .02), (r1 - .035, h), (r0 + .035, h), (r0 + .012, h - .02)], a + .5, a + 360 / cnt - .5, "slab", 2)
        lathe(K, [(1.26, .85, "void"), (1.62, .85, "lacquer"), (1.62, 1.08, "lacquer"), (1.58, 1.13, "lacquer"), (1.32, 1.13, "lacquer"), (1.26, 1.07, "lacquer")], "lacquer", 44)
        lathe(K, [(1.41, 1.12), (1.47, 1.12), (1.46, 1.155), (1.42, 1.155)], "line", 44)
        for a in (8, 98, 188, 278):
            with K.at(rz(a)):
                P = []
                for i in range(15):
                    t = radians(-118 + 236 * i / 14)
                    P.append((1.40 + .80 * cos(t), .80 * sin(t), 1.0))
                K.sweep([p for p in P if sqrt(p[0] ** 2 + p[1] ** 2) > 1.5], [(-.032, -.05), (.032, -.05), (.024, .028), (-.024, .028)], "line")
        lathe(K, [(1.28, .22), (1.50, .22), (1.50, .9), (1.28, .9)], "slab", 32)
        for i in range(16):                                             # ribs down the pit
            with K.at(rz(22.5 * i), T(1.28, 0, .62)):
                K.box((0, 0, 0), (.10, .12, .72), "rock", 0)
        K.cyl((0, 0, .10), (0, 0, .30), 1.36, "slab", n=32, bevel=.02)
        lathe(K, [(1.0, .28), (1.08, .28), (1.07, .33), (1.01, .33)], "slab", 32)
        with K.at(T(0, 0, .295)):
            star(K, .98, "slab", .05, .10)

def spiral(r, h, n=20, arms=3):
    """A disc of warp fire round the local z axis, its white arms winding into the middle; h = how thick."""
    P = lambda f, z: [(r * f * (1 + (.018 if k % 2 else -.018) * (f == 1)) * cos(2 * pi * k / n), r * f * (1 + (.018 if k % 2 else -.018) * (f == 1)) * sin(2 * pi * k / n), z) for k in range(n)]
    K.loft([P(1, 0), P(.55, h * .7), P(.16, h)], "rift")
    for arm in range(arms):
        L = []
        for k in range(11):
            t = k / 10
            a, q, w = 2 * pi * arm / arms - 3.6 * t, r * (.94 - .90 * t), r * (.02 + .14 * sin(pi * min(1, t * 1.25)) ** .8 * (1 - .45 * t))
            L.append([((q + w * e) * cos(a), (q + w * e) * sin(a), h * (.25 + .75 * t) + z) for e, z in ((-.5, .0), (.1, .03), (.5, .0))])
        K.loft(L, "glow")



# ---- what glows while something is studied ------------------------------------------------------------------------------
with K.at(T(C[0], C[1], 0)):
    for name, z in (("warp", .22), ("kerb", 1.06), ("loops", .88)):
        K.part(name, (0, 0, z))
        K.aside.add(name)
    beat = lambda *v: [(s, dict(move=(0, 0, z), size=(q, q, 1), turn=t)) for s, z, q, t in zip((0, 3, 4, 7, 8), *v)]
    K.key("study", "warp", *beat((.40, .66, .66, .40, .40), (.93, 1, 1, .93, .93), (0, -130, -175, -310, -360)))
    K.key("study", "kerb", *beat((.022, .07, .07, .022, .022), (1,) * 5, (0,) * 5))
    K.key("study", "loops", *beat((.10, .147, .147, .10, .10), (1,) * 5, (0,) * 5))
    with K.on("warp"), K.at(T(0, 0, .17)):                          # lies in the floor of the pit
        spiral(1.29, .06, 24)
    with K.on("kerb"):
        lathe(K, [(1.35, 1.03), (1.55, 1.03), (1.55, 1.09), (1.53, 1.105), (1.37, 1.105), (1.35, 1.09)], "rift", 44)
    with K.on("loops"):
        for a in (8, 98, 188, 278):
            with K.at(rz(a)):
                P = [(1.40 + .80 * cos(radians(-118 + 236 * i / 14)), .80 * sin(radians(-118 + 236 * i / 14)), .88) for i in range(15)]
                K.sweep([p for p in P if sqrt(p[0] ** 2 + p[1] ** 2) > 1.6], [(-.045, -.03), (.045, -.03), (.03, .03), (-.03, .03)], "rift")

# ---- steps, each a disc slipped towards the opening -------------------------------------------------------------------
with pieces(K, "steps", .26, .40, lambda c: 0 if c.z < .12 else 1 if c.z < .5 else 2, sink=1.2, dur=.07, order=AROUND):
    for t, r, z0, z1 in ((1.35, 2.65, -.10, .30), (.73, 2.67, .15, .64)):
        with K.at(T(.21 + UX * t, -.12 + UY * t, 0), rz(143)):
            arcwall(K, [(1.2, z0), (r - .05, z0), (r - .03, z1 - .15), (r - .08, z1 - .13), (r - .08, z1 - .11), (r, z1 - .09), (r + .01, z1 - .03), (r - .03, z1), (1.2, z1)], -74, 74, "lacquer", 26)
            for i in range(9):                                          # joints of the treads
                with K.at(rz(-60 + 15 * i)):
                    K.box((r - .18, 0, z1 - .035), (.42, .025, .085), "void", 0)
    with K.at(T(C[0], C[1], 0)):
        arcwall(K, [(2.5, .5), (2.80, .5), (2.80, .86), (2.86, .89), (2.87, .97), (2.83, 1.0), (2.5, 1.0)], 86, 200, "lacquer", 18)

# ---- piers at the ends of the wall: local x = outwards ----------------------------------------------------------------
for x, y, a in ((-3.61, -.37, 192), (-.55, 3.64, 94)):
    t = .42 if a > 100 else .52
    with pieces(K, f"pier{a}", t, t + .10, sink=2.7, dur=.10), K.at(T(x, y, 0), rz(a)):
        with K.at(rx(90)):
            K.prism([(-1.10, -.11), (1.12, -.11), (1.12, .02), (.10, 2.22), (-1.10, 2.22)], -.33, .33, "rock", .03)
            K.prism([(-1.12, 2.12), (.16, 2.12), (.06, 2.39), (-1.12, 2.39)], -.37, .37, "slab", .04)
            for s in (-1, 1):                                       # raised border on the flanks
                P = [(-1.02, .02), (.96, .02), (.02, 2.08), (-1.02, 2.08)]
                for i in range(4):
                    p, q = Vector(P[i]), Vector(P[(i + 1) % 4])
                    d = (q - p).normalized()
                    w = Vector((-d.y, d.x)) * .045
                    K.prism([p - w - d * .04, q - w + d * .04, q + w + d * .04, p + w - d * .04], *sorted((s * .31, s * (.375 - .004 * (i % 2)))), "slab", 0)
        p, q = Vector((1.13, 0, .0)), Vector((.12, 0, 2.18))
        d = (q - p).normalized()
        M = Matrix((d, (0, 1, 0), d.cross(Vector((0, 1, 0))))).transposed().to_4x4()
        if M.to_3x3().col[2].x < 0:
            M = M @ rx(180)
        M.translation = p
        L = (q - p).length
        with K.at(M):                                               # slope: x = up along it, z = out of it
            for s in (-1, 1):
                K.box((L / 2, s * .30, .01), (L, .13, .10), "slab", .02)
            K.box((.10, 0, .01), (.20, .60, .095), "slab", .02)
            K.ring((1.72, 0, .015), .20, .045, "line", n=20, ns=6)
            K.box((.90, 0, .012), (1.22, .055, .05), "line", 0)
            K.ball((1.50, 0, .02), (.085, .085, .06), "line", 10, 6)
            K.ball((.27, 0, .02), (.105, .105, .07), "line", 10, 6)


# ---- obelisks ---------------------------------------------------------------------------------------------------------
def obelisk(seed):
    rnd = random.Random(seed)
    B, S = "rock", "slab"
    carved(K, [(-.12, .645, .03, .3, 0), (.02, .645, .03, .3, 0, "lacquer"), (.07, .60, .03, .3, 0, "lacquer"), (.075, .575, .03, .3, 0, S), (.22, .545, .03, .3, 0, S), (.36, .47, .03, .28, 0, S),
               (.40, .40, .03, .26, 0, S), (.62, .385, .03, .24, 0, S), (.63, .355, .03, .22, 0, "void"), (.70, .35, .03, .22, 0, "mossy"), (.71, .345, .04, .21, 0, S),
               (.80, .325, .04, .20, 0, S), (.84, .322, .04, .19, .055, S), (3.02, .222, .035, .115, .045, B), (3.06, .22, .035, .115, 0, S),
               (3.17, .215, .035, .1, 0, S), (3.20, .262, .03, .1, 0, S), (3.30, .268, .03, .1, 0, S), (3.32, .228, .03, .1, 0, S), (3.40, .218, .025, .08, 0, "steel"), (3.75, .110, .012, .04, 0, "steel"), (4.05, .006, .001, .002, 0, "steel")], B)
    for M in radial(4):
        with K.at(M, T(0, -.322 + .055, .84), rx(-2.65)):           # signs cut in relief, one above another
            z = .12
            while z < 2.02:
                w = .17 - .038 * z
                k = rnd.randrange(4)
                h = rnd.uniform(.10, .17)
                if k == 0:
                    K.box((0, 0, z + h / 2), (w * 1.7, .05, .035), "slab", 0); K.box((rnd.choice((-1, 1)) * w * .5, 0, z + h / 2), (.04, .05, h), "slab", 0)
                elif k == 1:
                    K.cyl((0, .01, z + h / 2), (0, -.03, z + h / 2), h * .48, "slab", n=8, bevel=.01)
                elif k == 2:
                    for s in (-1, 1):
                        K.box((s * w * .5, 0, z + h / 2), (.04, .05, h), "slab", 0, ry(s * 18))
                else:
                    K.box((0, 0, z + h / 2), (w * 1.4, .05, .035), "slab", 0, ry(32)); K.box((-w * .5, 0, z + h * .8), (.05, .05, .05), "slab", 0)
                z += h + .06


for i, (x, y, yaw) in enumerate(((4.9, -3.44, 143), (-3.86, -4.4, 53), (3.24, 4.82, 53), (5.77, 1.17, 98), (.61, -5.77, 8))):
    t = .54 + .035 * (2, 0, 4, 3, 1)[i]
    with pieces(K, f"obelisk{i}", t, t + .11, sink=4.4, dur=.11), K.at(T(x, y, 0), rz(yaw)):
        obelisk(i)
    d = Vector((x - C[0], y - C[1] - .3)); D = d.length
    with K.at(T(C[0], C[1] + .3, 0), rz(degrees(atan2(d.y, d.x)))):
        e = 3.42 if i in (0, 3) else 3.50
        t = .69 + .025 * (2, 0, 4, 3, 1)[i]
        CHAIN = grow(K, f"chain{i}", t, t + .08, (D - .30, 0, 2.12))
        with CHAIN:
            link_chain(K, [(e - .02, 0, 1.62), (e + .7, 0, 1.38), (e + 1.45, 0, 1.52), (D - .30, 0, 2.12)], .60, "iron", .58, .135, 10, 5)
            K.box((D - .30, 0, 2.12), (.12, .22, .22), "iron", .03)
            K.ring((e + .0, 0, 1.62), .15, .045, "iron", (0, 1, 0), 10, 5)
            K.box((e - .10, 0, 1.62), (.22, .30, .30), "iron", .04)

# ---- the cracks it all comes out of ------------------------------------------------------------------------------------
K.part("rift", (0, 0, .02))
K.hold("rift", build=False, size=NO)
K.key("build", "rift", (0, dict(size=NO)), (.05, dict(size=(.1, .1, 1))), (.06 * BT, {}), (.72 * BT, {}), (.80 * BT, dict(size=(.4, .4, 1))), (.81 * BT, dict(size=NO)))
rr = random.Random(9)
with K.on("rift"):
    n = 18
    R = [2.7 * (1 + (.14 if k % 2 else -.10) + rr.uniform(-.06, .06)) for k in range(n)]
    for mat, f, z in (("void", 1.12, .01), ("rift", 1.0, .06), ("glow", .30, .11)):
        K.loft([[(R[k] * q * f * cos(2 * pi * k / n), R[k] * q * f * sin(2 * pi * k / n), z + h) for k in range(n)] for q, h in ((1, 0), (.5, .03))], mat, caps=(False, True))
    for x, y in ((4.9, -3.44), (-3.86, -4.4), (3.24, 4.82), (5.77, 1.17), (.61, -5.77), (-3.6, 2.9), (-4.6, -.5), (-.7, 4.6)):
        b = Vector((x, y, 0)); d = b.normalized(); a = d * 2.3; o = Vector((-d.y, d.x, 0))
        P = [a.lerp(b, k / 4) + o * (rr.uniform(.12, .28) * (1 if k % 2 else -1) * (0 if k in (0, 4) else 1)) for k in range(5)]
        for mat, f, z in (("void", 1.0, .0), ("rift", .66, .05)):
            K.loft([[p - o * w + Vector((0, 0, z)), p + o * w + Vector((0, 0, z)), p + Vector((0, 0, z + .05))] for p, w in ((p, (.46 - .07 * k) * f * (1 if k < 4 else .15)) for k, p in enumerate(P))], mat)
tally(K)
finish(K, tris=(2000, 45000))
