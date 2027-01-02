"""Chaos Daemons obelisks: the six of the HQ, standing alone: dark rock on a base of blood-spattered bone, hollow tops with embers."""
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


K = S("daemons", "bld_obelisks")
palette(K, "void", "bone", "ember")
furstone(K, "stone", (76, 66, 56), fine=20, snow=(1.4, 3.6))


def spatter(n, l, col):
    """Pale bone, dark drops with rusty edges, thicker towards the top."""
    s = Sh(n, l)
    d = s.cells(1.0, "F1", s.warp(.25, 1.2, s.vec(s.mul(s.x, 7.5), s.mul(s.y, 7.5), s.mul(s.z, 3.6))))
    e = s.add(d, s.ramp(s.z, -.45, 1.0, -.25, -.52))
    col = s.mix(s.ramp(e, .19, .03), col, (212, 126, 92))
    return s.mix(s.ramp(e, .0, -.07), col, (80, 36, 29))


K.mat("gore_bone", (204, 192, 181), (170, 148, 134), (232, 224, 214), rough=.5, scale=1.2, bump=.4, dirt=.8, extra=spatter)


fires(K, k=3.5)
LIT.add("ember")
GROUND = K.lo.z
FORGE, GLOW = (255, 76, 10), (255, 170, 84)                         # the hues of fires()


def obelisk(i, a):
    """Obelisk i in three pieces that rise out of each other from share a of the construction on (each hangs on the one below), then its horns."""
    G, S, V = "gore_bone", "stone", "void"
    base, shaft, top, horns = (f"piece_{n}{i}" for n in ("base", "shaft", "top", "horns"))
    for n, z in ((base, 0), (shaft, 1.1), (top, 4.4), (horns, 1.3)):
        K.part(n, (0, 0, z))
    K.under(shaft, base); K.under(top, shaft)
    up = lambda n, t0, t1, z, k=1.0: K.key("build", n, (0, dict(move=(0, 0, -z), size=(k, k, 1))), (t0 * BT, dict(move=(0, 0, -z), size=(k, k, 1))), (t1 * BT, {}))
    up(base, a, a + .10, 1.80)
    up(shaft, a + .08, a + .22, 3.45, .86)
    up(top, a + .19, a + .31, 2.40, .90)
    K.key("build", horns, (0, dict(size=NO)), ((a + .24) * BT, dict(size=NO)), ((a + .32) * BT, dict(size=1.06)), ((a + .34) * BT, {}))
    with K.on(base):
        carved(K, [(-.47, 1.00, .10, .6, 0), (-.28, 1.00, .10, .6, 0, G), (-.22, .94, .10, .6, 0, G), (-.10, .94, .10, .66, 0, G), (-.04, .94, .10, .62, .07, G),
                   (.72, .92, .10, .62, .07, G), (.78, .92, .10, .66, 0, G), (.90, .97, .10, .6, 0, G), (1.08, .97, .10, .6, 0, G), (1.10, .80, .10, .5, 0, V)], V)
    with K.on(shaft):
        carved(K, [(1.00, .76, .10, .5, 0), (1.36, .78, .10, .5, 0, V), (1.42, .93, .10, .5, 0, S), (1.94, .85, .10, .5, 0, S),
                   (2.00, .88, .10, .52, 0, S), (2.16, .87, .10, .52, 0, S), (2.22, .80, .12, .52, 0, S),
                   (2.48, .78, .12, .50, .08, S), (4.02, .68, .12, .42, .08, S), (4.30, .665, .12, .42, 0, S), (4.34, .59, .10, .40, 0, V)], S)
    with K.on(top), lamps(K, "lamp"):
        carved(K, [(4.24, .57, .10, .40, 0), (4.46, .585, .10, .40, 0, V), (4.50, .655, .12, .40, 0, S),
                   (4.75, .635, .12, .38, .06, S), (5.78, .565, .12, .33, .06, S), (6.10, .55, .12, .30, 0, S), (6.24, .545, .12, .30, 0, S), (6.55, .37, .09, .2, 0, S),
                   (6.55, .235, .06, .12, 0, S), (6.20, .20, .06, .12, 0, V), (6.18, .10, .03, .06, 0, "ember")], S)
    for M in radial(4):
        with K.at(M):
            with K.on(base):
                skull_lo(K, (0, -.88, .42), .92, G, V)
            with K.on(horns):
                K.tube([(.84, -.84, .98), (.99, -.99, 1.30), (.93, -.93, 1.85), (.80, -.80, 2.45)], [.13, .12, .08, .01], "bone", 6, 6)
            with K.on(shaft), K.at(T(0, -.655, 3.25), rx(90 - 3.6)):    # star of chaos in the long panel
                star(K, .46, S, .08, .085)
            with K.on(top), K.at(T(0, -.55, 5.28), rx(90 - 3.8)):       # claw cuts above it
                for q in (-1, 0, 1):
                    K.box((q * .15, 0, .0), (.05, .62 - abs(q) * .16, .05), V, 0, rz(-8))


def flame(name, z0, z1):
    """Fire that is bright at its foot (z0) and sinks to dark red at its points (z1)."""
    def f(n, l, col):
        s = Sh(n, l)
        h = s.add(s.ramp(s.z, z0, z1), s.mul(s.add(s.noise(7, 3), -.5), .5))
        c = s.mix(s.ramp(h, .22, .62), GLOW, FORGE)
        return s.mix(s.ramp(h, .70, 1.1), c, tuple(x * .45 for x in FORGE))
    K.mat(name, FORGE, rough=.4, bump=0, wear=0, dirt=0, glow=1.0, extra=f)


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


def tongues(r, z, h, seed, n, mat):
    """A fire of n + 1 pointed flames, r wide, h high, its foot at z."""
    q = random.Random(seed)
    lick = lambda x, y, r0, h, bx, by, k: K.tube([(x, y, z), (x * 1.25 + bx, y * 1.25 + by, z + h * .42), (x * .9 - bx, y * .9 - by, z + h)], [r0, r0 * .72, .006], mat, k, 2)
    lick(0, 0, r * .62, h, r * .12, -r * .10, 5)
    for k in range(n):
        a = 2 * pi * (k + q.uniform(-.2, .2)) / n
        lick(cos(a) * r * .50, sin(a) * r * .50, r * .46, h * q.uniform(.48, .80), -sin(a) * r * .22, cos(a) * r * .22, 4)


def fire(i):
    """What shines at obelisk i; at rest all of it lies inside the stone of its upper part. Each clip has parts of its own."""
    K.part(f"heat{i}", (0, 0, 5.75))                                # work: embers flare up in the hollow top
    f = lambda q: dict(move=(0, 0, .60 + .26 * q), size=(1.6 + .5 * q,) * 2 + (1.0 + .6 * q,))
    w = [.5 + .5 * sin(2 * pi * (k / 8 + i / 3)) for k in range(8)]
    K.key("work", f"heat{i}", *[(6 * k / 8, f(w[k % 8])) for k in range(9)])
    with K.on(f"heat{i}"):
        tongues(.19, 5.62, .36, i, 2, "embers")
    k = ORDER.index(i)                                              # make: a tall fire on one top after the other, and its seams light up
    K.part(f"fire{i}", (0, 0, 5.3)); K.part(f"seam{i}", (0, 0, 2.5))
    lit = dict(move=(0, 0, 1.66), size=(1.35, 1.35, 1.5))
    K.key("make", f"fire{i}", (0, {}), (k, {}), (k + 1, lit), (6, lit), ease=False)
    K.key("make", f"seam{i}", (0, {}), (k, {}), (k + .5, dict(size=(1.25, 1.25, 1))), (6, dict(size=(1.25, 1.25, 1))), ease=False)
    with K.on(f"fire{i}"):
        tongues(.36, 4.72, .95, i + 9, 4, "fire")
    with K.on(f"seam{i}"):
        K.box((0, 0, 4.405), (.965, .965, .07), "glow", 0); K.box((0, 0, 1.235), (1.29, 1.29, .20), "forge", 0)
    K.part(f"cuts{i}", (0, 0, 5.28))                                # study: the claw cuts glow, slowly
    K.key("study", f"cuts{i}", *[(s, dict(size=(k, k, 1))) for s, k in ((0, 1.135), (3, 1.18), (6, 1.135))])
    with K.on(f"cuts{i}"):
        for M in radial(4):
            with K.at(M, T(0, -.55 + .075, 5.28), rx(90 - 3.8)):
                for q in (-1, 0, 1):
                    with K.at(T(q * .14, 0, 0), rz(-8)):
                        b = .33 - abs(q) * .08
                        K.loft([[(-.042, y, -.03), (.042, y, -.03), (0, y, .026)] for y in (-b, b)], "glow" if q == 0 else "forge")
    for n in ("heat", "fire", "seam", "cuts"):
        K.aside.add(f"{n}{i}")


def tear(name, home, r, rest, mat, seed, n, z):
    """A rent in the ground, lying `rest` times as large in the foot of the obelisk at `home` until a clip lays it out between the rows."""
    K.part(name, (*home, .2))
    q = random.Random(seed)
    R = [rest * r * (.90 + .10 * sin(3 * 2 * pi * i / n + seed) + q.uniform(-.09, .07)) for i in range(n)]
    L = [[(home[0] + R[i] * k * cos(2 * pi * i / n), home[1] + R[i] * k * sin(2 * pi * i / n), .2 + h) for i in range(n)] for k, h in ((1, 0), (.7, z), (.2, z * .6))]
    with K.on(name):                                                # (not in K.aside: the bake would carry it off and its pattern with it; inside the solid foot it stains nothing)
        K.loft(L, mat)


rnd = random.Random(3)
SPOTS = ((-4.785, -.13), (-4.755, -3.61), (-4.815, 3.20), (4.86, -3.53), (4.83, -.05), (4.80, 3.29))
ORDER = [2, 5, 0, 4, 1, 3]                                          # from the back to the front
LIGHTS(K, "lamp", .945)
flame("embers", 5.62, 5.98); flame("fire", 4.72, 5.67)
for i, (x, y) in enumerate(SPOTS):
    with K.at(T(x, y, 0), rz(90 * rnd.randrange(4))):
        rnd.random()
        obelisk(i, .01 + .115 * ORDER.index(i))
        fire(i)
MID = Vector((0, -.15))
maelstrom("storm", SPOTS[0], 3.5 * .25, .30)
tear("rift_work", SPOTS[0], 3.5, .25, "storm", 4, 26, .020)
at = lambda home, z: (MID.x - home[0], MID.y - home[1], GROUND + z - .2)
K.key("work", "rift_work", *[(6 * i / 12, dict(move=at(SPOTS[0], .025), turn=360 * i / 12, size=((1 - .13 * (i % 4 in (1, 2))) / .25,) * 2 + (1,))) for i in range(13)], ease=False)
maelstrom("gape", SPOTS[4], 1.85 * .45, .78)
tear("rift_door", SPOTS[4], 1.85, .45, "gape", 8, 20, .015)
slit = lambda a, b, **k: dict(move=at(SPOTS[4], .060), size=(a / .45, b / .45, 1), **k)
K.key("door", "rift_door", (0, dict(size=.05)), (.034, slit(.03, .05)), (.30, slit(.16, .80)), (.72, slit(.92, .94)), (.9, slit(1, 1)))
tally(K)
finish(K, tris=(2000, 22440))
