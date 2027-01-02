"""Chaos Daemons turret: three claws of cracked, burning rock closing to a point, held by heavy iron chains."""
from kit import *
from common_daemons import *
from staged import *


class S(SKit, DKit):
    """Stage clips (staged.SKit) together with movers that have a phase (DKit). Order: emit, finish, _rig, door = SKit, then Kit; mover = SKit (puts aim aside), then DKit (phase).
    _own_clip has to be its own: Kit's writes the stage clips but knows no phase, DKit's knows the phase but no stage clips, and divides by the 0 seconds of a part()."""

    def _own_clip(self, arm):
        if self.childs:
            bpy.ops.object.mode_set(mode="EDIT")
            for a, b in self.childs.items():
                arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
            bpy.ops.object.mode_set(mode="OBJECT")
        self.S.render.fps = 30                                      # (importing the old model leaves 24, and the clips would come out a quarter too long)
        arm.animation_data_create()
        self.clips = []
        for name, keys in self.stages.items():
            self._stage_clip(arm, name, keys, 30)
        clips, every = self.clips, self.movers
        self.movers = {k: v for k, v in every.items() if v["turns"] or v["bob"] or v["sway"]}
        if self.movers:
            DKit._own_clip(self, arm)                               # (leaves only the idle clip's name in self.clips)
            clips = clips + self.clips
        else:                                                       # no idle clip: without this the exporter writes the first frame of the last stage clip into the joints as their rest
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                pb.matrix_basis = Matrix()
        self.movers, self.clips = every, clips


@contextmanager
def cut(K, name, cell, act):
    """Like staged.pieces(), but each piece moves in its own way: act(part, cell, centre) keys it."""
    old, K._split = K._split, dict(name=f"piece_{name}", cell=cell, had={})
    yield
    had, K._split = K._split["had"], old
    for i, c in enumerate(had):
        act(f"piece_{name}{i}", c, had[c])
    print("NEW pieces", name, len(had))


K = S("daemons", "bld_turret")
palette(K, "iron", "bone")
GLOW = {}


def magma_rock(n, l, col):
    """Dark purple rock, crimson streaks along the claw, grey tips, fine burning cracks."""
    s = Sh(n, l)
    streak = s.noise(1.0, 6, s.vec(s.mul(s.x, 3.2), s.mul(s.y, 3.2), s.mul(s.z, 1.1)), .6)
    col = s.mix(s.ramp(streak, .50, .66, 0, .85), col, (142, 40, 34))
    col = s.mix(s.ramp(streak, .42, .30, 0, .7), col, (44, 36, 40))
    tip = s.ramp(s.add(s.z, s.mul(s.noise(1.6, 4), 1.6)), 5.0, 7.0)
    col = s.mix(s.mul(tip, .9), col, (80, 77, 77))
    GLOW["rough"] = s.add(s.mul(streak, 1.4), s.mul(s.noise(7, 5), .5))
    where = s.mul(s.ramp(s.noise(1.1, 2), .47, .60), s.ramp(tip, .7, .1))
    fil = s.m("ABSOLUTE", s.add(s.noise(1.0, 5, s.vec(s.mul(s.x, 2.4), s.mul(s.y, 2.4), s.mul(s.z, .9)), 1.0), -.5))
    col = s.mix(s.mul(s.ramp(fil, .035, .006, 0, .8), where), col, (132, 24, 16))     # burning threads along the claw
    hot = s.mul(s.ramp(fil, .010, .003), where)
    GLOW["rock"] = s.mix(hot, (0, 0, 0), (240, 80, 26))
    return s.mix(hot, col, (244, 96, 36))


def magma(n, l, col):
    """What shows between the plates: hot in patches, dull red elsewhere."""
    s = Sh(n, l)
    hot = s.ramp(s.noise(.8, 3), .44, .60)
    GLOW["core"] = s.mix(hot, (70, 10, 6), s.mix(s.ramp(s.noise(3, 3), .40, .62), (214, 48, 16), (255, 138, 46)))
    return s.mix(hot, (72, 18, 16), (232, 84, 30))


K.mat("rock", (92, 62, 64), (56, 42, 46), (164, 116, 108), rough=.75, scale=1.0, bump=.8, glow=1, extra=magma_rock)
glow_only(K, "rock", GLOW["rock"], .9)
relief(K, "rock", GLOW["rough"], .10, .9)
K.mat("core", (240, 90, 34), glow=1, wear=0, dirt=0, extra=magma)
glow_only(K, "core", GLOW["core"], 1.0)

# the middle line of one claw: (angle, distance from the axis, height), then its half width and half thickness
LINE = [(-64, 1.70, -1.02), (-62, 1.86, -.2), (-54, 2.05, .9), (-42, 2.12, 2.0), (-28, 2.05, 3.1), (-18, 1.80, 4.2), (-12, 1.32, 5.3), (-8, .72, 6.15), (-5, .30, 6.62)]
WIDE = [1.06, 1.06, 1.02, .92, .78, .60, .40, .20, .02]
THICK = [.58, .62, .64, .62, .58, .50, .37, .20, .02]


def skin(t, f, off=0.0):
    """Point on the skin of the claw: t along it, f = angle round it (90 = the outer ridge), off = out of the skin."""
    a, r, z = spline(LINE, t)
    w, h = spline([(x, 0) for x in WIDE], t)[0], spline([(x, 0) for x in THICK], t)[0]
    d = (Vector(mid(min(t + .02, 1))) - Vector(mid(max(t - .02, 0)))).normalized()
    a = radians(a)
    s = Vector((-sin(a), cos(a), 0)); s = (s - d * s.dot(d)).normalized()
    o = s.cross(d)
    if o.dot(Vector((cos(a), sin(a), 0))) < 0:
        o = -o
    c, q = cos(f), sin(f)
    ridge = 1 + .16 * max(0, q) ** 6 - .22 * max(0, -q) ** 3        # a keel on the back, a hollow inside
    n = (s * (c * h) + o * (q * w)).normalized()
    return Vector((r * cos(a), r * sin(a), z)) + s * (w * spow(c, .85)) + o * (h * q * ridge) + n * off


def mid(t):
    a, r, z = spline(LINE, t)
    return r * cos(radians(a)), r * sin(radians(a)), z


LUT = [0.0]                                                         # length along the middle line, to spread the plates evenly
for i in range(200):
    LUT.append(LUT[-1] + (Vector(mid((i + 1) / 200)) - Vector(mid(i / 200))).length)


def even(q):
    q = max(0, min(1, q)) * LUT[-1]
    i = min(max(k for k in range(201) if LUT[k] <= q), 199)
    return (i + (q - LUT[i]) / (LUT[i + 1] - LUT[i])) / 200


AROUND, ALONG, TOP = 4.8, 5.8, .84                                  # the skin rolled out flat; ALONG is squeezed, so plates come out long


def cells(rnd, n):
    """Broken plates: Voronoi cells on the rolled-out skin, closed round the claw, each with a gap to its neighbours."""
    S = []
    while len(S) < n:                                               # the best of a few throws keeps them of like size
        c = max(((rnd.uniform(0, AROUND), rnd.uniform(0, ALONG * TOP)) for _ in range(9)),
                key=lambda p: min([min((p[0] - q[0] + k) ** 2 for k in (-AROUND, 0, AROUND)) + (p[1] - q[1]) ** 2 for q in S] or [0]))
        S.append(c)
    A = [(x + k, y) for x, y in S for k in (-AROUND, 0, AROUND)]
    for c in S:
        P = [Vector((c[0] + x, y)) for x, y in ((-2.4, 0), (2.4, 0), (2.4, ALONG * TOP), (-2.4, ALONG * TOP))]
        gap = rnd.uniform(.022, .042)
        for q in A:
            d = Vector(q) - Vector(c)
            if .001 < d.length < 3:
                u = d.normalized(); lim = u.dot(Vector(c)) + d.length / 2 - gap
                out = []
                for i in range(len(P)):
                    e, f = P[i - 1], P[i]
                    de, df = u.dot(e) - lim, u.dot(f) - lim
                    if (de < 0) != (df < 0):
                        out.append(e.lerp(f, de / (de - df)))
                    if df <= 0:
                        out.append(f)
                P = out
        yield Vector(c), P


BANDS, SIDES = 5, 3                                                 # the plates of one claw close in groups: bands along it, sides round it
AXIS = lambda t, off=0.0: (skin(t, pi / 2, off) + skin(t, -pi / 2, off)) / 2


def group(k, x, y):
    """The part that carries the plates at x, y on the rolled-out skin of claw k: they swell out of the burning core, stand off a little and close on it."""
    b, q = min(int(y / (ALONG * TOP) * BANDS), BANDS - 1), int(x / AROUND * SIDES) % SIDES
    n = f"plates{k}_{b}{q}"
    if n not in K.movers:
        t = even((b + .5) / BANDS * TOP)
        m, out = AXIS(t), skin(t, 2 * pi * (q + .5) / SIDES, .30)
        out = (out - m).normalized() * .55
        K.part(n, m)
        a = .22 + .50 * (b + (q + (k * 2 % 3) / 3) / SIDES) / BANDS
        K.key("build", n, (0, dict(size=NO)), (a * BT, dict(size=NO)), ((a + .055) * BT, dict(move=out, size=1.0)), ((a + .075) * BT, dict(move=out * .8)), ((a + .10) * BT, {}))
    return n


def claw(seed):
    rnd = random.Random(seed + 5)
    pos = lambda p, off: skin(even(p.y / ALONG), 2 * pi * p.x / AROUND, off)
    with K.at(rz(120 * seed)):
        n = f"heart{seed}"                                          # the core comes up burning out of the ground
        K.part(n, AXIS(0))
        a = .0 + .05 * seed
        K.key("build", n, (0, dict(move=(0, 0, -7.2))), (a * BT, dict(move=(0, 0, -7.2))), ((a + .22) * BT, {}))
        with K.on(n):
            K.loft([[skin(even(TOP * 1.04 * i / 20), 2 * pi * k / 18, -.10) for k in range(18)] for i in range(21)], "core")
        for c, P in cells(rnd, 62):
            Q = []                                                  # outline with enough points to follow the curve, slightly ragged
            for i in range(len(P)):
                e, f = P[i - 1], P[i]
                k = max(1, round((f - e).length / .42))
                Q += [e.lerp(f, j / k) + Vector((rnd.uniform(-.018, .018), rnd.uniform(-.018, .018))) * (j > 0) for j in range(k)]
            c = sum(Q, Vector((0, 0))) / len(Q)
            back = max(0, sin(2 * pi * c.x / AROUND))
            h, tilt = rnd.uniform(.02, .11) + .05 * back, rnd.uniform(.04, .20) * (.4 + back)
            up = lambda p, e: h + tilt * (p.y - c.y) - e
            ring = lambda g, e, ns: [pos(p, up(p, e) + ns * noise.noise((p.x * 3, p.y * 3, seed * 9))) for p in [c + (p - c) * (1 - min(g / max((p - c).length, .01), .9)) for p in Q]]
            low = [pos(p, -.16) for p in Q]
            with K.on(group(seed, c.x % AROUND, c.y)):
                K.loft([low, ring(0, .05, 0), ring(.07, 0, .05), ring(.24, -.03, .16), [pos(c + (p - c) * .06, h + .05) for p in Q]], "rock")
        n = f"tip{seed}"
        t = even(TOP - .07)
        K.part(n, AXIS(t))
        a = .72 + .035 * seed
        K.key("build", n, (0, dict(size=NO)), (a * BT, dict(size=NO)), ((a + .08) * BT, dict(size=1.05)), ((a + .10) * BT, {}))
        with K.on(n):
            K.loft([[skin(even(TOP - .07 + (1.07 - TOP) * i / 9), 2 * pi * (k + .25 * i) / 16, ((.10 if k % 2 else -.03) + .07 * noise.noise((k * 1.3, i * .9, seed * 7))) * (1 - i / 9) ** .7) for k in range(16)] for i in range(10)], "rock")
        for i in range(8):                                          # splinters standing off the back and the flanks
            q = .08 + .66 * i / 8 + rnd.uniform(-.02, .02)
            t = even(q)
            f = radians(90 + rnd.choice((-1, 1)) * rnd.uniform(10, 85))
            L = rnd.uniform(.10, .15)
            with K.on(group(seed, f / (2 * pi) * AROUND, q * ALONG)):
                K.tube([skin(t, f, -.24), skin(t + L * .5, f + .04, .06), skin(t + L, f + .05, .30 + .12 * rnd.random())], [.10, .21, .01], "rock", 5, 4, flat=1.5)
        # ---- study: a hotter skin lies inside the core and swells up into the cracks, the lower pieces a little before the upper ones ----
        for j in range(SHELL):
            t0, t1 = j / SHELL * TOP * 1.02, (j + 1) / SHELL * TOP * 1.02
            m = AXIS(even((t0 + t1) / 2))
            n = f"blaze{seed}{j}"
            K.part(n, m)
            hot = lambda q: dict(size=1.16 + .11 * q)
            K.key("study", n, *[(6 * i / 8, hot(.5 - .5 * cos(2 * pi * (i / 8 - j * .07)))) for i in range(9)])
            with K.on(n):
                K.loft([[m + (skin(even(t0 + (t1 - t0) * i / 2), 2 * pi * k / 12, -.035) - m) / 1.25 for k in range(12)] for i in range(3)], ["glow" if j % 2 == 0 else "forge", "forge" if j % 2 == 0 else "glow"])
            K.aside.add(n)


SHELL = 6
fires(K, k=2)
for k in range(3):
    claw(k)


def chained(n, a, d, pivot):
    """A chain that grows link by link from its anchor."""
    K.part(n, pivot)
    K.key("build", n, (0, dict(size=NO)), (a * BT, dict(size=NO)), ((a + d) * BT, {}))
    return K.on(n)


for k in range(3):
    with K.at(rz(120 * k)):                                         # the long chain down to a stake in the ground
        with chained(f"chain{k}", .74 + .05 * k, .12, (-3.30, 1.58, -.60)):
            link_chain(K, [(-.62, 1.95, 4.15), (-1.35, 1.93, 2.80), (-2.10, 1.86, 1.62), (-2.85, 1.70, .35), (-3.32, 1.58, -.52)], 1.10, "iron", .55, .125, 14, 6)
            K.ring((-.62, 2.02, 4.12), .30, .085, "iron", axis=(.3, .9, .5), n=14, ns=6)
            K.cyl((-3.30, 1.58, -.60), (-3.16, 1.62, .10), .17, "iron", .13, 8, .03)

for k, P in enumerate(([(-1.98, -.10, 1.45), (-1.45, .55, 2.45), (-1.08, 1.05, 3.20), (-.72, 1.55, 4.02)], [(-1.72, -1.72, 3.98), (-.75, -1.45, 3.62), (.45, -1.25, 3.02), (1.62, -1.12, 2.55)],
                       [(2.02, -.55, 3.25), (1.45, .30, 3.42), (.75, 1.0, 3.72), (-.10, 1.52, 4.02)])):
    with chained(f"bond{k}", .80 + .05 * k, .08, P[0]):
        link_chain(K, P, 1.12, "iron", .52, .12, 14, 6)

FORGE, GLOW = (255, 76, 10), (255, 170, 84)                         # the hues of fires()


def maelstrom(name, home, R, hot):
    """A pool of warp light with torn arms that sink into burnt earth at the rim; R = its radius at rest, hot = how far the bright middle reaches."""
    def f(n, l, col):
        s = Sh(n, l)
        x, y = s.mul(s.add(s.x, -home[0]), 1 / R), s.mul(s.add(s.y, -home[1]), 1 / R)
        r, a = s.m("SQRT", s.add(s.mul(x, x), s.mul(y, y))), s.m("ARCTAN2", y, x)
        w = s.mul(s.add(s.noise(2.2 / R, 5, None, .4), -.5), 5.0)
        arm = s.m("SINE", s.add(s.add(s.mul(a, 3), s.mul(r, 7.5)), w))
        fine = s.m("SINE", s.add(s.add(s.mul(a, 7), s.mul(r, 15)), s.mul(w, 1.8)))
        c = s.mix(s.ramp(arm, -.55, .55), tuple(x * .16 for x in FORGE), tuple(x * .85 for x in FORGE))
        c = s.mix(s.ramp(fine, .1, 1.0, 0, .55), c, tuple(x * .30 for x in FORGE))
        c = s.mix(s.mul(s.ramp(arm, .45, .95), s.ramp(r, .95, .55)), c, GLOW)
        c = s.mix(s.ramp(s.add(r, s.mul(w, .05)), hot, hot * .35), c, GLOW)
        return s.mix(s.ramp(s.add(r, s.mul(w, .07)), .66, .90), c, (26, 12, 8))
    K.mat(name, FORGE, rough=.95, bump=0, wear=0, dirt=0, glow=1.0, extra=f)


# ---- study: a fire in the ground between the claws; at rest it lies small inside the first one
HOME = AXIS(even(.10))
K.part("pit", HOME)
K.key("study", "pit", *[(6 * i / 8, dict(move=(-HOME.x, -HOME.y, K.lo.z + .05 - HOME.z), turn=360 * i / 8, size=((1 - .10 * (i % 2)) * 2.9,) * 2 + (1,))) for i in range(9)], ease=False)
maelstrom("pit", HOME, .42, .45)
q = random.Random(5)
RIM = [.42 * (.88 + .10 * sin(6 * pi * i / 22) + q.uniform(-.08, .08)) for i in range(22)]
with K.on("pit"):
    K.loft([[(HOME.x + RIM[i] * f * cos(2 * pi * i / 22), HOME.y + RIM[i] * f * sin(2 * pi * i / 22), HOME.z + z) for i in range(22)] for f, z in ((1, 0), (.55, .03), (.2, .05))], "pit")
                                                                    # (not in K.aside: the bake would carry it off and its pattern with it)
tally(K)
finish(K, tris=(3000, 24220))
