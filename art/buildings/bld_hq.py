"""Chaos Daemons HQ: a floating copper gate ring round a warp swirl, six slabs of flesh leading up to it, six obelisks.

build: a rift tears open in the ground, obelisks, slabs and the three rings come out of it one after the other, the swirl last. door: gate and swirl sink until one can walk out of
the swirl, the slabs come down and lie as scales on a tongue of flesh that swells out of the ground on the game's ramp; the swirl blazes. work: the middle ring turns against the
others, veins in the slabs, panels and caps of the obelisks burn. make: a fire on one obelisk after the other. study: the panels of the obelisks pulse slowly."""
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


K = S("daemons", "bld_hq", box=((-5.79, -8.75, -.47), (5.84, 4.44, 11.23)))       # (longer in front: the tongue that comes out of the ground with the door)
palette(K, "copper_dk", "void", "stone", "gore_bone", "bone", "flesh", "sinew", "ember")
fires(K, k=.8)
CX, CZ = .08, 7.21


def swirl(n, l, col):
    s = Sh(n, l)
    x, z = s.add(s.x, -CX), s.add(s.z, -CZ)
    r = s.m("SQRT", s.add(s.mul(x, x), s.mul(z, z)))
    a = s.m("ARCTAN2", z, x)
    w = s.mul(s.noise(.9, 4, None, .5), 3.0)
    arm = s.m("SINE", s.add(s.add(s.mul(a, 2), s.mul(r, 3.1)), w))
    fine = s.m("SINE", s.add(s.add(s.mul(a, 5), s.mul(r, 6.5)), s.mul(w, 1.6)))
    thin = s.m("SINE", s.add(s.add(s.mul(a, 9), s.mul(r, 11)), s.mul(w, 3.2)))
    c = s.mix(s.ramp(arm, -.8, .9), (104, 6, 20), (204, 24, 54))
    c = s.mix(s.ramp(fine, .3, 1.0, 0, .5), c, (232, 66, 96))
    c = s.mix(s.mul(s.ramp(arm, .80, 1.0, 0, .85), s.ramp(r, .6, 1.4)), c, (226, 128, 74))
    c = s.mix(s.ramp(fine, -.5, -1.0, 0, .75), c, (96, 4, 20))
    c = s.mix(s.ramp(thin, .55, 1.0, 0, .35), c, (226, 84, 88))
    c = s.mix(s.ramp(thin, -.6, -1.0, 0, .4), c, (110, 6, 22))
    c = s.mix(s.ramp(r, .75, .05, 0, .8), c, (250, 122, 140))
    return s.mix(s.ramp(r, 2.1, 2.75, 0, .75), c, (92, 6, 18))


K.mat("portal", (230, 40, 70), rough=.35, wear=0, dirt=0, bump=.2, glow=.26, extra=swirl)

SEC = 16
DOWN = CZ - 2.60                                                    # how far the gate comes down for its units (lower = more room for feet beside the middle, less for heads)
K.part("down", (CX, -6.4, CZ))
K.key("build", "down", (0, {}), (BT, {}))
K.key("door", "down", (0, {}), (.85, dict(move=(0, 0, -DOWN))))
K.mover("gate", (CX, -6.4, CZ), axis=(0, 1, 0), turns=1, bob=.2, seconds=SEC)
K.mover("swirl", (CX, -6.4, CZ), axis=(0, 1, 0), turns=-2, bob=.2, seconds=SEC)
K.under("gate", "down"); K.under("swirl", "down")
for i, (a, b) in enumerate(((.55, .68), (.64, .76), (.72, .83))):        # the three rings: out of the ground one after the other, turning
    K.part(f"ring{i}", (CX, -6.4, CZ))
    K.under(f"ring{i}", "gate")
    low = dict(move=(0, 0, -12.2), turn=(150, -150, 150)[i], axis=(0, 1, 0))
    K.key("build", f"ring{i}", (0, low), (a * BT, low), (b * BT, dict(axis=(0, 1, 0))))
K.key("work", "ring1", *[(k * .25, dict(turn=-180 * k * .25, axis=(0, 1, 0))) for k in range(33)], ease=False)
for name, on, k, back in (("fang0", "ring0", 1.20, 0), ("fang2", "ring2", 1.29, .62)):        # the maw: its fangs draw back into the ring
    K.part(name, (CX, -6.4, CZ))
    K.under(name, on)
    K.key("door", name, (0, {}), (.6, dict(move=(0, back, 0), size=(k, 1, k))))
    K.key("build", name, (0, dict(size=(k, 1, k), move=(0, back, 0))), (.82 * BT, dict(size=(k, 1, k), move=(0, back, 0))), (.88 * BT, {}))
K.key("build", "swirl", (0, dict(size=NO)), (.87 * BT, dict(size=NO)), (.95 * BT, dict(size=(1.04, 1, 1.04), turn=300, axis=(0, 1, 0))), (.97 * BT, dict(turn=360, axis=(0, 1, 0))))

RAMP = [(-8.56, .0), (-7.66, .45), (-6.53, .766), (-5.59, 1.126), (-4.5, 1.351), (-3.6, 1.486), (-2.07, 1.667), (-.5, 1.85)]      # the floor the game's units walk on


def floor(y):
    for (a, p), (b, q) in zip(RAMP, RAMP[1:]):
        if y <= b or b == RAMP[-1][0]:
            return p + (q - p) * (y - a) / (b - a)


LIE = {1: (.95, 1.30), 2: (-.95, None), 3: (-2.28, None), 4: (-3.60, None), 5: (-4.92, None)}      # where the slabs lie when the gate is open: y, top
for i in range(1, 6):
    y, z = 3.65 - 1.57 * i, .24 + .94 * i
    K.part(f"lift{i}", (0, y, z))
    K.mover(f"step{i}", (0, y, z), bob=.16, sway=1.2, axis=(0, 1, 0), phase=.37 * i, seconds=8)
    K.under(f"step{i}", f"lift{i}")
    to, top = LIE[i]
    a = degrees(atan2(floor(to + .6) - floor(to - .6), 1.2)) if i > 1 else 4
    K.key("door", f"lift{i}", (0, {}), (.8, dict(move=(0, to - y, (top or floor(to) - .10) - (z + .24)), turn=a, axis=(1, 0, 0))))
    t = .42 + .035 * i
    low = dict(move=(0, 0, -z - 2.0))
    K.key("build", f"lift{i}", (0, low), (t * BT, low), ((t + .09) * BT, {}))

# ---- the gate: local x = x, y = up, z = towards the front -------------------------------------------------------------
GATE = T(CX, 0, CZ) @ rx(90)


def seams(n, l, col):                                               # joints between the cast pieces, every 10 degrees, and a hammered skin
    s = Sh(n, l)
    a = s.m("ARCTAN2", s.add(s.z, -CZ), s.add(s.x, -CX))
    f = s.m("PINGPONG", s.mul(a, 18 / pi), .5)
    col = s.mix(s.ramp(s.cells(3.2, "F1"), .1, .5, 0, .22), col, (112, 62, 46))
    return s.mix(s.ramp(f, .085, .045), col, (44, 26, 22))


K.mat("edge", (226, 158, 126), (170, 102, 78), (250, 200, 170), rough=.38, metal=.2, scale=.8, dirt=.6)
K.mat("cast", (164, 98, 74), (122, 70, 53), (250, 190, 158), rough=.42, metal=.25, scale=.9, bump=.5, wear=1.0, extra=seams)
C, D, E = "cast", "copper_dk", "edge"


def drum(R, z0, z1, rin, step, n=44):
    """One of the three stepped rings: two rolled rims, a sunk drum between them, faces with a raised border."""
    b, c = .2, .15                                                  # rim width, depth of the drum
    lathe(K, [(rin, z0 + .16, D), (rin + .05, z0 + .08, C), (R - step, z0 + .08, D), (R - step + .05, z0, C), (R - .06, z0, C), (R, z0 + .06, E),
              (R, z0 + b - .05, C), (R - .05, z0 + b, E), (R - c, z0 + b + .01, C), (R - c, z1 - b - .01, D), (R - .05, z1 - b, C), (R, z1 - b + .05, E),
              (R, z1 - .06, C), (R - .06, z1, E), (R - step + .05, z1, C), (R - step, z1 - .08, C), (rin + .05, z1 - .08, D), (rin, z1 - .16, C)], C, n)


def band(R, z0, z1, k, off, inward=False):
    """k dark hatches in frames round a drum, a curved plate with a strap between each two."""
    w, h = min(.72, 2 * pi * R / k * .44), z1 - z0
    for i in range(k):
        a = off + 360 * i / k
        with K.at(rz(a), T(R, 0, (z0 + z1) / 2), ry(90 if not inward else -90)):
            frame(K, h + .06, w, E, "void", rim=.075, d=.17, floor=.02)
        if not inward:
            g = math.degrees((w / 2 + .05) / R)
            span = 360 / k - 2 * g
            arcplate(K, R - .02, R + .09, z0 + .03, z1 - .03, a + g + .4, a + g + span - .4, C, .035, 3)


def studs(pts, r, mat, up):                                         # rivets of 15 triangles, open behind
    for p in pts:
        with K.at(aim(p, Vector(p) + Vector((0, 0, up)))):
            K.revolve([(r, -r * .3), (r * .55, r * .6)], mat, 5)


ROUND = lambda R, z, k: [(R * cos(2 * pi * (i + .5) / k), R * sin(2 * pi * (i + .5) / k), z) for i in range(k)]
with K.on("ring0"), K.at(GATE):
    drum(4.0, 5.59, 6.31, 3.05, .42)
    band(3.85, 5.80, 6.10, 12, 0)
    studs(ROUND(3.76, 6.31, 24), .07, C, 1); studs(ROUND(3.76, 5.59, 12), .07, C, -1)
    for M in radial(12, 15):                                        # straps over the faces
        with K.at(M):
            K.box((3.70, 0, 6.32), (.5, .16, .1), C, 0)
            K.box((3.70, 0, 5.58), (.5, .16, .1), C, 0)
    for i in range(8):                                              # swept horns on the outline
        with K.at(rz(45 * i + 22.5)):
            K.tube([(3.88, -.1, 5.95), (4.14, .06, 5.95), (4.22, .46, 5.95)], [.17, .12, .01], "bone", 7, 5)
            K.tube([(3.88, -.1, 5.95), (4.04, -.02, 5.95)], [.23, .19], C, 8, 2)
with K.on("ring1"), K.at(GATE):
    drum(3.40, 6.02, 6.95, 2.72, .36)
    band(3.25, 6.35, 6.74, 12, 15)
    band(2.70, 6.02, 6.30, 12, 0, True)
    studs(ROUND(3.21, 6.95, 24), .07, C, 1)
    for M in radial(12, 15):
        with K.at(M):
            K.box((3.14, 0, 6.96), (.42, .14, .1), C, 0)
with K.on("ring2"), K.at(GATE):
    drum(2.86, 6.62, 7.36, 2.28, .30, 40)
    band(2.71, 6.96, 7.15, 12, 0)
    studs(ROUND(2.70, 7.36, 12), .07, C, 1)
with K.on("fang2"), K.at(GATE):                                     # the maw: fangs round the inner lip, front and back
    for i in range(24):
        with K.at(rz(15 * i + 7.5)):
            big = i % 2 == 0
            K.spike((2.40, 0, 7.24), (1.78 if big else 2.02, .06, 7.30), .10 if big else .075, "bone", (.02, 0, .13), 5, 3)
with K.on("fang0"), K.at(GATE):
    for i in range(12):
        with K.at(rz(30 * i + 15)):
            K.spike((3.16, 0, 5.80), (2.56, -.05, 5.84), .095, "bone", (.02, 0, -.12), 5, 3)

with K.on("swirl"), K.at(GATE):                                     # a lens of warp stuff with arms in relief, seen from both sides
    N, H = 44, 7
    for side in (1, -1):
        L = []
        for j in range(H + 1):
            r = 2.8 * (1 - j / H) ** .85 + .02
            row = []
            for i in range(N):
                a = 2 * pi * i / N
                h = .10 * sin(2 * a + 3.1 * r) * min(1, (2.8 - r) * 1.2) * min(1, r * 1.5)
                dip = .20 * exp(-(r / .75) ** 2)
                row.append((r * cos(a), r * sin(a), 6.46 + side * (.05 + .16 * (1 - (r / 2.82) ** 2) - dip) + h))
            L.append(row)
        K.loft(L if side > 0 else L[::1], "portal", caps=(False, True))

# ---- the steps: slabs of living meat over a rib cage ------------------------------------------------------------------
for i in range(6):
    y, z = 3.65 - 1.57 * i, .48 + .94 * i                           # top of the slab
    cx = .01 + .008 * i
    ph = i * 5.3

    def slab():
        rnd = random.Random(40 + i)
        parts = [("box", (cx, y, z - .21), (2.94, 1.30, .38))]
        for k in range(5):                                          # muscle strands along the slab
            yy = y - .50 + .25 * k
            parts.append(("limb", [(cx - 1.42, yy + rnd.uniform(-.08, .08), z - .15), (cx - .5, yy + rnd.uniform(-.12, .12), z - .10),
                                   (cx + .5, yy + rnd.uniform(-.12, .12), z - .10), (cx + 1.42, yy + rnd.uniform(-.08, .08), z - .15)], [.10, .15, .15, .10]))
        if i:
            for k in range(7):                                      # torn strings hanging below
                px, py = cx + rnd.uniform(-1.25, 1.25), y + rnd.uniform(-.5, .5)
                h = rnd.uniform(.3, .7)
                parts.append(("limb", [(px, py, z - .3), (px + .03, py, z - .45 - h * .4), (px + rnd.uniform(-.1, .1), py, z - .42 - h)], [.17, .09, .035]))
        K.organic(parts, "flesh", voxel=.05, tris=480, bumps=.05, bump_size=.3, smooth=2)
        o = [(cx + p.x, y + p.y, z - .13 + .025 * sin(p.x * 5 + i)) for p in rounded(rect(2.98, 1.38), .16, 2)]
        o = [Vector(o[k]).lerp(Vector(o[(k + 1) % 12]), t) for k in range(12) for t in ((0, .33, .67) if k in (2, 8) else (0, .5) if k in (5, 11) else (0,))]
        K.sweep(o, [(.07 * cos(a), .06 * sin(a)) for a in (0, 1.257, 2.513, 3.77, 5.027)], "sinew", closed=True)    # gristle hem
        for s in (-1, 1):                                           # ends of ribs
            for k in range(2):
                yy = y + (k - .5) * .7
                K.tube([(cx + s * 1.30, yy, z - .18), (cx + s * 1.50, yy, z - .20), (cx + s * 1.54, yy, z - .42)], [.09, .075, .01], "bone", 5, 4)
    vein = f"vein{i}"                                               # fire under the meat: rises to the surface while something is made
    K.part(vein, (cx, y, z))
    up = lambda q: dict(move=(0, 0, q))
    K.key("work", vein, *[(k, up(.20 if (k + i) % 2 else .135)) for k in range(9)])
    with K.on(vein):
        rv = random.Random(70 + i)
        for q in (-1, 1):
            y0 = y + q * .30
            V = [(cx + x, y0 + rv.uniform(-.17, .17), z - .13) for x in (-1.25, -.85, -.5, -.1, .3, .7, 1.25)]
            K.sweep(V, [(-.085, -.04), (.085, -.04), (0, .045)], "forge" if q < 0 else "rift")
            p = Vector(V[2 if q < 0 else 4])
            K.sweep([p + Vector((0, 0, -.006)), p + Vector((.22, -q * .2, 0)), p + Vector((.30, -q * .42, -.01))], [(-.05, -.04), (.05, -.04), (0, .04)], "glow")
    K.aside.add(vein)
    if i:
        K.under(vein, f"step{i}")
        with K.on(f"step{i}"):
            slab()
    else:
        with pieces(K, "step", .40, .47, sink=1.9, dur=.07):
            slab()

# ---- the tongue: swells out of the ground when the gate comes down, on the game's ramp ----------------------------------


def tongue(name, ys, width, seed):
    """Body of flesh from the ground up to the ramp: a groove along its middle, strands, a hem of gristle, ribs that carry it. ys = from behind to the front; width(y) = half."""
    L, rt = [], random.Random(seed)
    X = (-1, -.93, -.62, -.34, 0, .34, .62, .93, 1)
    n = len(ys) - 1
    for k, y in enumerate(ys):
        w, t = width(y), max(floor(y), .0) - .09
        drop = .55 if k in (0, n) else 0
        row = []
        for q, x in enumerate(X):
            r = .05 * sin(x * 9 + y * 1.3) + .05 * noise.noise((x * 3, y * 1.7, seed)) - (.07 if q == 4 else 0)
            row.append((x * w, y, max(-.40, t - .05 + min(.05, r) - (.13 if q in (0, 8) else 0) - drop * (t + .4))))
        row += [(w + .22, y, max(-.43, t * .35 - .2)), (w + .12, y, -.46), (-w - .12, y, -.46), (-w - .22, y, max(-.43, t * .35 - .2))]
        L.append(row)
    K.loft(L, "flesh")
    for s in (-1, 1):
        K.tube([(s * (width(y) - .02), y, max(-.36, floor(y) - .17)) for y in ys[1:-1]], .075, "sinew", 5, 2 * n)
        for y in ys[1:-1:2]:                                        # ribs: out of the meat, down to the ground
            w, t = width(y), max(floor(y), 0)
            if t > .3:
                K.tube([(s * (w - .25), y, t - .12), (s * (w + .20), y + .03, t - .16), (s * (w + .46), y + .08, t * .5 - .2), (s * (w + .40), y + .05, -.44)], [.08, .12, .10, .03], "bone", 5, 4)


FLAT = dict(move=(0, 0, -.06), size=(1, 1, .01))                    # at rest: flat in the ground
for name, ys, width, at in (("tongue0", [-1.35, -1.6, -2.3, -3.1, -3.9, -4.7, -5.5, -6.3, -6.45], lambda y: 1.92 if y < -1.5 else 1.6, 0),
                            ("tongue1", [-6.2, -6.4, -6.9, -7.4, -7.9, -8.3, -8.6, -8.75], lambda y: 1.90 if y > -7.95 else 1.90 * sqrt(max(.12, 1 - ((-7.95 - y) / .95) ** 2)), .12)):
    K.part(name, (0, -5, -.47))
    K.hold(name, **FLAT)
    K.key("door", name, (0, FLAT), (at, FLAT), (.70 + at, dict(size=(1, 1, 1.04))), (.9, {}))
    with K.on(name):
        tongue(name, ys, width, len(ys))

# ---- the obelisks -----------------------------------------------------------------------------------------------------


def skull(K, c, s, mat, dark):
    """skull_lo with a plainer jaw (the corners were 64 triangles)."""
    with K.at(aim(c, Vector(c) + Vector((0, -1, 0))), scale(s)):
        K.ball((0, .1, -.05), (.37, .37, .42), mat, 8, 4)
        K.box((0, -.18, .15), (.46, .2, .3), mat, 0)
        K.box((0, -.37, .13), (.32, .2, .28), mat, 0, taper=.85)
        for x in (-1, 1):
            K.ball((x * .155, .0, .3), (.12, .115, .08), dark, 6, 2)
            K.box((x * .05, -.42, .28), (.035, .12, .02), dark, 0)
        K.prism([(-.06, -.2), (.06, -.2), (0, -.05)], .27, .325, dark, 0)


def obelisk(tusks):
    G, S, V = "gore_bone", "stone", "void"
    carved(K, [(-.47, 1.00, .10, .6, 0), (-.28, 1.00, .10, .6, 0, G), (-.22, .94, .10, .6, 0, G), (-.10, .94, .10, .66, 0, G), (-.04, .94, .10, .62, .07, G),
               (.72, .92, .10, .62, .07, G), (.78, .92, .10, .66, 0, G), (.95, .99, .10, .6, 0, G), (1.08, .97, .10, .6, 0, G),
               (1.10, .80, .10, .5, 0, V), (1.36, .78, .10, .5, 0, S), (1.42, .93, .10, .5, 0, S), (1.66, .85, .10, .5, 0, S),
               (2.00, .88, .10, .52, 0, S), (2.22, .80, .12, .52, 0, S),
               (2.48, .78, .12, .50, .08, S), (4.02, .68, .12, .42, .08, S), (4.30, .665, .12, .42, 0, S), (4.34, .59, .10, .40, 0, V), (4.46, .585, .10, .40, 0, V), (4.50, .655, .12, .40, 0, S),
               (4.75, .635, .12, .38, .06, S), (5.78, .565, .12, .33, .06, S), (6.12, .54, .12, .30, 0, S), (6.17, .57, .12, .30, 0, S), (6.27, .56, .12, .30, 0, S), (6.52, .41, .10, .2, 0, S), (6.57, .37, .09, .2, 0, S),
               (6.55, .29, .08, .14, 0, S), (6.16, .23, .07, .14, 0, V), (6.18, .10, .03, .06, 0, "ember")], S)
    for M in radial(4):
        with K.at(M):
            skull(K, (0, -.88, .42), .92, G, V)
            with K.on(tusks):
                K.tube([(.84, -.84, .98), (.99, -.99, 1.30), (.93, -.93, 1.85), (.80, -.80, 2.45)], [.13, .12, .08, .01], "bone", 6, 5)
            with K.at(T(0, -.655, 3.25), rx(90 - 3.6)):             # star of chaos in the long panel
                star(K, .46, S, .08, .085)
            with K.at(T(0, -.55, 5.28), rx(90 - 3.8)):              # three claw cuts above it
                for q in (-1, 0, 1):
                    K.box((q * .15, 0, .0), (.05, .62 - abs(q) * .16, .05), V, 0, rz(-8))


def fire(seed):
    """Flames over a cap: tongues round a white-hot heart."""
    rf = random.Random(seed)
    for k in range(5):
        a = 72 * k + rf.uniform(-14, 14)
        h = (1.75, 1.05, 1.35, .95, 1.25)[k]
        with K.at(rz(a)):
            K.tube([(.17, 0, -.30), (.34, .05, h * .28), (.20, .16, h * .66), (.27, .10, h)], [.17, .215, .115, .01], "rift" if k % 2 == 0 else "forge", 5, 5)
    K.ball((0, 0, .18), (.24, .24, .62), "glow", 6, 4)


WHERE = ((-4.755, -3.61), (4.86, -3.53), (-4.785, -.13), (4.83, -.05), (-4.815, 3.20), (4.80, 3.29))      # from the front to the back
turn = {(-4.785, -0.13): 1, (-4.755, -3.61): 1, (-4.815, 3.2): 3, (4.86, -3.53): 0, (4.83, -0.05): 3, (4.8, 3.29): 1}
SIDE = ((0, -1), (1, 0), (0, 1), (-1, 0))
for g, (x, y) in enumerate(SIDE):                                   # burning panels, one joint for each side all obelisks have in common
    K.part(f"burn{g}")
    o = lambda q: dict(move=(x * q, y * q, 0))
    K.key("work", f"burn{g}", *[(k, o(.125 if k % 2 else .105)) for k in range(5)])
    K.key("study", f"burn{g}", (0, o(.02)), (1, o(.02)), (3, o(.12)), (4, o(.12)), (6, o(.02)))
    K.aside.add(f"burn{g}")
K.part("caps")                                                      # the embers in the open tops, heaved up
K.key("work", "caps", *[(k, dict(move=(0, 0, .40 if k % 2 else .33))) for k in range(5)])
K.key("study", "caps", (0, {}), (1, {}), (3, dict(move=(0, 0, .34))), (4, dict(move=(0, 0, .34))), (6, {}))
K.aside.add("caps")
K.part("fires", (0, 0, 6.35))                                       # all flames flicker together
K.key("build", "fires", (0, {}), (BT, {}))
K.key("work", "fires", *[(k * .5, dict(move=(0, 0, .01), size=(1, 1, (1.0, 1.16, .94, 1.10)[k % 4]))) for k in range(9)])
LIGHTS(K, "lamp", .95)
wholes("star skull", globals(), vars(CD))
for i, (x, y) in enumerate(WHERE):
    q = turn[(x, y)]
    t = .05 + .055 * [4, 5, 2, 3, 0, 1].index(i)
    with K.at(T(x, y, 0)):
        grow(K, f"tusk{i}", t + .12, t + .20, (0, 0, .9))
        K.part(f"fire{i}", (0, 0, 6.35))
        K.under(f"fire{i}", "fires")
        K.hold(f"fire{i}", size=NO)
        off = dict(size=NO)
        K.key("make", f"fire{i}", (0, off), (i, off), (i + .45, dict(size=(.8, .8, .45), turn=-40)), (i + .9, dict(size=1, move=(0, 0, .01))), (6, dict(size=1, move=(0, 0, .01))), ease=False)
        with K.on(f"fire{i}"), K.at(T(0, 0, 6.35)):
            fire(i)
        with K.on("caps"):
            K.box((0, 0, 6.02), (.40, .40, .12), "rift", 0)
            K.ball((0, 0, 6.06), (.15, .15, .09), "glow", 6, 3)
        for g, M in enumerate(radial(4)):
            with K.on(f"burn{g}"), K.at(M):
                for h0, h1, r0, r1, p in ((2.62, 3.90, .78 - .08, .68 - .08, .43), (4.90, 5.66, .635 - .06, .565 - .06, .29)):
                    z0, z1 = (2.48, 4.02) if h0 < 4 else (4.75, 5.78)
                    d = lambda h: -(r0 + (r1 - r0) * (h - z0) / (z1 - z0)) + .065
                    K.emit([(sx * p * (1 if h == h0 else .9), d(h) + b, h) for b in (0, .05) for h in (h0, h1) for sx in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], "rift", False)
        with lamps(K, "lamp"), pieces(K, f"obelisk{i}", t, t + .15, sink=7.4, dur=.15), K.at(rz(90 * q)):
            obelisk(f"tusk{i}")

# ---- the rift it all comes out of: a torn star with an arm to every obelisk and one to the gate ---------------------------
mid = Vector((0, -1.3))
K.part("rift", (mid.x, mid.y, .02))
K.hold("rift", build=False, size=NO)
K.key("build", "rift", (0, dict(size=NO)), (.05, dict(size=(.1, .06, 1))), (.07 * BT, dict(size=(1, .92, 1))), (.40 * BT, dict(size=(.94, 1, 1))), (.80 * BT, {}), (.90 * BT, dict(size=(.05, .05, 1))), (.91 * BT, dict(size=NO)))
rr = random.Random(12)


def crack(a, b, w0, w1, n):
    """A zigzag tear in the ground from a to b: scorched lips, fire between them, its heart hotter."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = (b - a).normalized()
    o = Vector((-d.y, d.x, 0))
    P = [a.lerp(b, k / n) + o * (rr.uniform(.16, .34) * (1 if k % 2 else -1) * (0 if k in (0, n) else 1)) for k in range(n + 1)]
    for mat, f, z in (("void", 1.0, .0), ("rift", .68, .05), ("glow", .20, .085)):
        L = []
        for k, p in enumerate(P):
            w = (w0 + (w1 - w0) * k / n) * f * (1 if k < n else .1) * (1.15 if k % 2 else .85)
            L.append([p - o * w + Vector((0, 0, z)), p + o * w + Vector((0, 0, z)), p + Vector((0, 0, z + .05))])
        K.loft(L, mat)


with K.on("rift"):
    n = 18
    R = [1.75 * (1 + (.20 if k % 2 else -.14) + rr.uniform(-.08, .08)) for k in range(n)]
    for mat, f, z in (("void", 1.22, .01), ("rift", 1.0, .075), ("glow", .30, .12)):
        K.loft([[(mid.x + R[k] * q * f * cos(2 * pi * k / n), mid.y + 1.25 * R[k] * q * f * sin(2 * pi * k / n), z + h) for k in range(n)] for q, h in ((1, 0), (.5, .03))], mat, caps=(False, True))
    for x, y in WHERE + ((.1, -7.9), (-.2, 4.3)):
        crack(mid, (x, y), .62, .30, 5)
    for p, q in (((1.9, -3.4), (2.9, -5.6)), ((-1.8, -3.3), (-2.9, -5.4)), ((2.2, 1.0), (1.7, 3.1)), ((-2.3, 1.2), (-1.9, 3.3))):
        crack(mid.lerp(Vector(p), .5), q, .34, .12, 4)

# ---- the blaze of the open gate: a disc before each face of the swirl ------------------------------------------------------
for name, z, r, face in (("blaze0", 6.90, 2.42, 1), ("blaze1", 6.03, 2.62, -1)):
    with K.at(GATE, T(0, 0, z)):
        K.part(name)
        K.under(name, "down")
        K.hold(name, size=NO)
        s0 = lambda q, t: dict(size=(q, 1, q), turn=t, axis=(0, 0, 1), move=(0, 0, .002 * t))
        K.key("door", name, (0, dict(size=NO)), (.25, s0(.15, 30)), (.75, s0(.95, 110)), (.9, s0(1, 130)))
        n = 20
        P = lambda f, h: [(r * f * cos(2 * pi * k / n), r * f * sin(2 * pi * k / n), h * face) for k in range(n)]
        with K.on(name):
            K.loft([P(1, 0), P(.5, .05), P(.16, .07)], "rift")
            for arm in range(3):                                    # arms of white fire, winding into the middle
                L = []
                for k in range(11):
                    t = k / 10
                    a, q, w = 2 * pi * arm / 3 - 3.6 * t * face, r * (.97 - .93 * t), .05 + .34 * sin(pi * min(1, t * 1.25)) ** .8 * (1 - .45 * t)
                    L.append([((q + w * e) * cos(a), (q + w * e) * sin(a), (.05 + .03 * t + h) * face) for e, h in ((-.5, .0), (.1, .09), (.5, .0))])
                K.loft(L, "glow")
tally(K)
finish(K, tris=(2000, 45000))
