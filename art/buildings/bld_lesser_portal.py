"""Chaos Daemons lesser portal: a warp pool in a stepped copper well (the steps turn), five iron-grey pylons with red leather,
hanging dead and a daemon's head, two stone fire bowls.

build: cracks of fire in the ground, the steps of the well come up through each other, pylons and bowls grow, last the dead and the pool. door: the steps sink and the whole well tips
forward (6 degrees) until their tops lie in the plane the game's units walk on, the pool wells up over them; a low stair leads from there to the ground. work: steps and pool spin fast, a second
fire breathes in the pool, the bowls blaze, the dead sway. make: the red strips of the pylons catch fire from bottom to top, one pylon after the other. study: bowls and pool pulse slowly."""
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


K = S("daemons", "bld_lesser_portal")
palette(K, "copper_dk", "void", "bone", "iron", "ember")
cast(K)
vortex(K, "portal", 1.5)
fires(K, k=1.3)


def plating(n, l, col):                                             # grey plate: soot running down, rust at the seams
    s = Sh(n, l)
    v = s.noise(1.0, 5, s.vec(s.mul(s.x, 3), s.mul(s.y, 3), s.mul(s.z, .8)), .4)
    col = s.mix(s.ramp(v, .47, .64, 0, .85), col, (70, 60, 52))
    return s.mix(s.ramp(s.noise(2.4, 5), .60, .70, 0, .5), col, (132, 78, 56))


def leather(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.cells(9), .05, .0, 0, .7), col, (62, 14, 14))


def slate(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(3, 5, None, .6), .52, .68, 0, .7), col, (96, 92, 84))


def bowlstone(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.cells(2.2, vec=s.warp(.4, 2)), .02, .0, 0, .7), s.mix(s.ramp(s.noise(3, 6), .5, .66, 0, .6), col, (92, 82, 68)), (54, 46, 38))


K.mat("plate", (140, 130, 118), (92, 82, 72), (212, 202, 188), rough=.55, metal=.15, scale=1.2, bump=.5, wear=1.0, extra=plating)
K.mat("cap", (152, 143, 130), (100, 90, 79), (216, 208, 193), rough=.5, metal=.15, scale=1.2, bump=.5, wear=1.0, extra=plating)
K.mat("leather", (128, 22, 25), (84, 16, 18), (188, 66, 58), rough=.5, scale=2, bump=.8, extra=leather)
K.mat("slate", (62, 58, 53), (42, 39, 36), (126, 120, 110), rough=.75, scale=2, bump=.6, extra=slate)
K.mat("bowl", (130, 119, 102), (88, 77, 63), (200, 190, 170), rough=.75, scale=1.5, bump=.7, extra=bowlstone)


def rot(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(5, 5, None, .6), .50, .62, 0, .8), col, (92, 44, 34))


K.mat("corpse", (146, 120, 94), (92, 66, 50), (226, 206, 176), rough=.55, scale=3, bump=.6, wear=1.0, extra=rot)
K.mat("hide", (174, 100, 74), (112, 58, 42), (240, 190, 160), rough=.45, scale=2.2, bump=.6, wear=1.0)

K.mat("char", (52, 45, 40), (34, 30, 28), (96, 86, 76), rough=.9, scale=4, wear=1.0)


ROUND = lambda R, z, k: [((R - .165) * cos(2 * pi * (i + .5) / k), (R - .165) * sin(2 * pi * (i + .5) / k), z) for i in range(k)]


def studs(pts, r, mat):                                             # rivets of 15 triangles, open behind
    for p in pts:
        with K.at(T(*p)):
            K.revolve([(r, -r * .3), (r * .55, r * .6)], mat, 5)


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


SEC = 24
RAMP = [(-7.7, 0), (-6.2, .19), (-5, .342), (-3.6, .484), (-2.2, .632), (-.9, .774), (.85, .955), (2.6, 1.142)]     # the floor the game's units walk on
TIP, FLOOR = 6.05, .865                                             # ... over the well a plane: so steep, so high in the middle


def floor(y):
    for (a, p), (b, q) in zip(RAMP, RAMP[1:]):
        if y <= b or b == RAMP[-1][0]:
            return p + (q - p) * (y - a) / (b - a)


def sinks(name, top, under):
    """Joint of a part of the well: it sinks with the door until its top lies `under` the floor."""
    K.part(name, (0, 0, top))
    K.key("door", name, (0, {}), (.75, dict(move=(0, 0, FLOOR - under - top), turn=TIP, axis=(1, 0, 0))))


def up(name, a, b, depth, turn=0):
    low = dict(move=(0, 0, -depth), turn=turn)
    K.key("build", name, (0, low), (a * BT, low), (b * BT, {}))


for i, d, top, a in ((3, 1, .94, .16), (2, -1, 1.27, .22), (1, 1, 1.53, .28)):
    sinks(f"sink{i}", top, .025 + .018 * i)
    up(f"sink{i}", a, a + .10, top + .8, 70 * d)
    K.mover(f"tier{i}", (-.03, -.02, .8), turns=d, seconds=SEC)
    K.under(f"tier{i}", f"sink{i}")
sinks("lining", 1.61, .02)
up("lining", .36, .46, 2.4)
sinks("basin", .86, .075)
K.key("build", "basin", (0, dict(move=(0, 0, -.4), size=NO)), (.84 * BT, dict(move=(0, 0, -.4), size=NO)), (.85 * BT, dict(move=(0, 0, -.4), size=(.3, .3, 1))), (.92 * BT, {}))
K.mover("pool", (0, 0, .7), turns=-2, seconds=SEC)
K.under("pool", "basin")

# ---- the well ---------------------------------------------------------------------------------------------------------
with pieces(K, "base", .08, .18, sink=1.4, dur=.10):
    tier(K, 3.19, -.03, .52, 2.3, 12, 0, 44, riv=0)
    studs(ROUND(3.19, .52, 32), .05, "edge")
for i, R, z0, z1, rin, k in ((3, 2.71, .36, .94, 1.95, 12), (2, 2.27, .74, 1.27, 1.7, 10), (1, 1.86, 1.08, 1.53, 1.60, 8)):
    with K.on(f"tier{i}"):
        tier(K, R, z0, z1, rin, k, 9 * i, 40, riv=0, hatch=.32)
        studs(ROUND(R, z1, 24), .05, "edge")
with K.on("lining"):
    for i in range(16):                                             # lining of dressed blocks
        arcplate(K, 1.44, 1.66, .45, 1.60, 22.5 * i + .8, 22.5 * i + 21.7, "slate", .035, 2)
        if i % 2:
            with K.at(rz(22.5 * i + 11.25), T(1.55, 0, 1.59)):
                K.box((0, 0, 0), (.12, .22, .05), "iron", 0)
    lathe(K, [(1.50, .42), (1.62, .42), (1.62, 1.52), (1.50, 1.52)], "void", 32)
with K.on("pool"):
    pool(K, 1.49, .86, "portal", .035, .08)
for name, r, z in (("deep", 1.36, .90), ("flood", 2.38, FLOOR - .055)):      # fire on the pool while something is made or studied; and what wells up over the steps for its units
    K.part(name, (0, 0, z))
    K.hold(name, size=NO)
    with K.on(name), K.at(T(0, 0, z)):
        spiral(r, .05, 20 if r < 2 else 30)
K.under("deep", "basin")
b = lambda q, t, z=.01: dict(size=(q, q, 1), turn=t, move=(0, 0, z))
K.key("work", "deep", *[(k * .5, b(1 if k % 2 else .80, -360 * k / 16)) for k in range(17)])
K.key("study", "deep", (0, b(.30, 0)), (3, b(.95, -130)), (4, b(.95, -175)), (8, b(.30, -360)))
K.key("door", "flood", (0, dict(size=NO)), (.15, dict(size=(.3, .3, 1), turn=TIP * .2, axis=(1, 0, 0))), (.8, dict(size=(1.03, 1.03, 1), turn=TIP, axis=(1, 0, 0))), (.9, dict(turn=TIP, axis=(1, 0, 0))))

# ---- a low stair from the well to the ground ------------------------------------------------------------------------------
with pieces(K, "stair", .44, .56, lambda c: (0, round(-c.y / .53)), sink=1.4, dur=.06, order=lambda c, p: -p.y):
    for k in range(5):
        y, w = -3.22 - .53 * k, 1.30 + .03 * k
        z = floor(y) - .03
        K.box((0, y, z - .32), (2 * w, .56, .56), "copper_dk", 0)
        K.box((0, y - .01, z - .045), (2 * w + .08, .52, .09), "cast", .025)
        K.box((0, y - .235, z - .01), (2 * w + .12, .07, .06), "edge", 0)
        for x in (-.66, 0, .66):                                    # dark plates let into the tread
            K.box((x * w, y + .02, z - .003), (.56 * w, .30, .02), "void", 0)
        for s in (-1, 1):
            K.tube([(s * (w - .05), y + .05, z - .30), (s * (w + .17), y, z - .05), (s * (w + .22), y - .10, z + .20), (s * (w + .12), y - .24, z + .36)], [.10, .10, .07, .01], "bone", 6, 5)

# ---- pylons: local x = outwards, z = up -------------------------------------------------------------------------------
UP = rx(90)                                                         # prism outline (x, z), thickness along y


def slab(P, t, mat, bevel=.03):
    with K.at(UP):
        K.prism(P, -t, t, mat, bevel)


def lit(name, q, j, out):
    """Fire inside pylon q that comes out as part j of five of its share of the progress (clip "make")."""
    K.part(name)
    K.aside.add(name)
    K.key("make", name, (0, {}), (5 * q + j, {}), (5 * q + j + .8, dict(move=out)), (25, dict(move=out)), ease=False)


@contextmanager
def hang(q, sway):
    """What hangs on pylon q from the origin of the current frame: grows late, swings while something is made."""
    K.part(f"hang{q}")
    a = dict(axis=(.25, 1, 0))
    K.key("work", f"hang{q}", *[(k * .5, dict(a, turn=sway * sin(pi * k / 2 + q) + .01)) for k in range(17)])
    grow(K, f"hang{q}", .64 + .02 * q, .74 + .02 * q, new=False)
    with K.on(f"hang{q}"):
        yield


def pylon(gift, q):
    slab([(4.36, -.7), (5.50, -.7), (5.50, 1.1), (4.96, 2.9), (4.88, 3.75), (4.42, 3.9)], .20, "void", 0)
    for s in (-1, 1):                                               # cheeks, stepped back at the red strip
        P = [(4.18, -.7), (5.60, -.7), (5.60, 1.25), (5.44, 1.45), (5.00, 2.80), (5.02, 3.4), (4.72, 3.92), (4.32, 3.92), (4.32, 1.35), (4.18, 1.15)]
        with K.at(UP):
            K.prism(P, *sorted((-s * .17, -s * .315)), "plate", .025)
        K.tube([(4.41, s * .315, 3.62), (4.41, s * .315, 2.58), (4.56, s * .315, 2.34), (4.56, s * .315, .92), (4.41, s * .315, .74)][:2], .032, "cast", 5, 1)
        K.sweep([(4.41, s * .32, 3.62), (4.41, s * .32, 2.55), (4.58, s * .32, 2.32), (4.58, s * .32, 1.02), (4.95, s * .32, .74), (4.95, s * .32, -.6)],
                [(-.028, -.02), (.028, -.02), (.028, .03), (-.028, .03)], "cast", up=(0, s, 0))
        with K.at(T(4.60, s * .315, .02), rx(90 if s < 0 else -90)):       # red niche with a death's head
            frame(K, .62, 1.10, "cast", "leather", rim=.05, d=.07, floor=.015)
        skull_lo(K, (4.60, s * .33, .10), .36, "plate", "void", (0, s, 0))
        for z in (2.05, 2.17, 2.29):                                # vents
            with K.at(T(4.72, s * .315, z + .55), rx(90 if s < 0 else -90)):
                frame(K, .20, .075, "plate", "void", rim=.018, d=.035, floor=.004)
        K.rivets([(4.46, s * .315, 1.12), (4.78, s * .315, 1.12), (4.70, s * .315, 2.36)], .035, "cap", (0, s, 0))
    slab([(5.02, -.7), (5.86, -.7), (5.86, 1.02), (5.70, 1.30), (5.40, 1.40), (5.02, 1.02)], .39, "plate", .05)        # heel
    slab([(4.98, -.72), (5.90, -.72), (5.90, -.38), (4.98, -.38)], .42, "plate", .03)
    for s in (-1, 1):
        for z in (.05, .19, .33):
            K.box((5.66, s * .39, z), (.20, .05, .07), "void", 0)
            K.box((5.66, s * .395, z + .06), (.24, .06, .035), "cap", 0)
        K.rivets([(5.18, s * .39, 1.0), (5.68, s * .39, 1.0)], .04, "cap", (0, s, 0))
    with K.at(T(5.86, 0, .30), ry(90)):
        frame(K, .70, .46, "plate", "void", rim=.06, d=.06, floor=-.01)
        star(K, .19, "plate", .06, .05)
    a, b = Vector((5.62, 0, 1.30)), Vector((5.17, 0, 2.86))         # leather strip with studs
    with K.at(aim(a, b, (1, 0, 0))):
        L = (b - a).length
        K.box((0, -.06, L / 2), (.44, .20, L), "leather", .04)
        for s in (-1, 1):
            K.box((s * .245, -.05, L / 2), (.05, .22, L), "cast", 0)
        for i in range(5):
            with K.at(T(0, .04, L * (i + .55) / 5.1), rx(-90), rz(45)):
                frame(K, .17, .17, "leather", "void", rim=.035, d=.05, floor=.006)
        for j in range(3):                                          # fire under the leather, a third of the strip each
            lit(f"strip{q}_{j}", q, j, (0, .125, 0))
            with K.on(f"strip{q}_{j}"):
                K.box((0, -.08, L * (j + .5) / 3), (.37, .05, L / 3 * (.97 if j < 2 else .90)), "rift", 0)
                K.box((0, -.07, L * (j + .5) / 3), (.10, .05, L / 3 * .80), "glow", 0)
    slab([(4.24, 3.62), (4.58, 3.62), (4.80, 3.28), (4.92, 2.72), (5.36, 2.72), (5.20, 3.46), (4.86, 4.05), (4.24, 4.05)], .40, "cap", .045)
    slab([(4.90, 2.66), (5.40, 2.66), (5.37, 2.82), (4.90, 2.82)], .425, "cap", .02)
    with K.at(aim((5.03, 0, 3.76), (5.03 + .59, 0, 3.76 + .34), (-.5, 0, .86))):                                        # sunk shield on the slope
        frame(K, .50, .56, "cap", "void", rim=.06, d=.05, floor=.0)
        star(K, .21, "cap", .05, .055)
        lit(f"strip{q}_3", q, 3, (0, 0, .09))
        with K.on(f"strip{q}_3"):
            K.box((0, 0, -.07), (.37, .43, .05), "rift", 0)
    with K.at(T(4.55, 0, 2.80)):                                    # and a fire on top (lies in the pylon, or it would set the height of the building)
        name = f"fire{q}"
        K.part(name)
        K.hold(name, size=NO)
        on = dict(size=1, move=(0, 0, 1.25))
        K.key("make", name, (0, dict(size=NO)), (5 * q + 4, dict(size=NO, move=(0, 0, 1.25))), (5 * q + 4.5, dict(size=(.8, .8, .4), turn=-50, move=(0, 0, 1.25))), (5 * q + 5, on), (25, on), ease=False)
        rf = random.Random(q)
        with K.on(name):
            for k, h in enumerate((1.15, .75, .9)):
                with K.at(rz(120 * k + rf.uniform(-20, 20))):
                    K.tube([(.10, 0, -.12), (.24, .03, h * .28), (.12, .11, h * .66), (.18, .07, h)], [.13, .165, .085, .01], "rift" if k != 1 else "forge", 5, 5)
            K.ball((0, 0, .10), (.17, .17, .42), "glow", 6, 4)
    for s in (-1, 1):
        K.rivets([(4.40, s * .40, 3.90), (4.76, s * .40, 3.90), (5.02, s * .40, 3.40), (5.10, s * .40, 2.95)], .042, "plate", (0, s, 0))
    for i in range(7):                                              # rungs in the dark inner face
        K.box((4.37, 0, 1.02 + .32 * i), (.09, .36, .055), "iron", 0)
    if gift == "corpse":
        K.tube([(4.30, 0, 3.98), (4.10, 0, 3.96), (4.04, 0, 3.84)], [.05, .045, .03], "iron", 6, 4)
        with K.at(T(4.10, 0, 3.84), rz(-90)), hang(q, 9):
            K._m = K._m @ scale(1.25, 1.1, 1.02)
            corpse(K, "corpse", "void", 2.25, 690)
    grow(K, f"chain{q}", .70 + .015 * q, .78 + .015 * q, (4.30, 0, .84))
    with K.on(f"chain{q}"):
        chained()


def chained():
    link_chain(K, [(2.96, 0, .44), (3.35, 0, .27), (3.85, 0, .42), (4.32, 0, .82)], .42, "iron", .62, .14, 10, 5)
    K.ring((2.98, 0, .44), .10, .035, "iron", (0, 1, 0), 9, 5)
    K.ring((4.22, 0, .84), .13, .04, "iron", (0, 1, .0), 9, 5)


SPOTS = ((-3.31, -3.76, "corpse"), (2.42, -4.34, "corpse"), (4.28, -2.93, "head"), (5.02, 1.01, "corpse"), (2.76, 4.12, "corpse"))      # (the second one stood at (.54, -4.94), in the way out)
wholes("skull_lo star frame link_chain", globals(), vars(CD))
for q, (x, y, g) in enumerate(SPOTS):
    t = (.40, .46, .34, .28, .22)[q]
    with K.at(rz(degrees(atan2(y, x))), T(sqrt(x * x + y * y) - 5.02, 0, 0), scale(1, .86, 1)), pieces(K, f"pylon{q}", t, t + .16, sink=5.2, dur=.16):
        pylon(g, q)
        if g == "head":
            with K.at(T(3.93, 0, 3.26), rz(-90), rx(8), scale(1.18 / .86, 1.18, 1.18)), K.at(T(0, .4, .6)), hang(q, 7), K.at(T(0, -.4, -.6)):
                daemon_head(K, "hide", "hide", "void", "ember", [[(.24, .10, .22), (.62, .22, .34), (.93, .20, .10), (1.0, -.02, -.28), (.86, -.30, -.52), (.66, -.42, -.55)]], 1900, r=.19)

# ---- fire bowls -------------------------------------------------------------------------------------------------------
LIGHTS(K, "lamp", .95)
K.part("coals")                                                     # the fire in both bowls, heaved up through the coals
c = lambda z: dict(move=(0, 0, z))
K.key("work", "coals", *[(k * .5, c((.20, .235, .21, .25)[k % 4])) for k in range(17)])
K.key("study", "coals", (0, c(.04)), (3, c(.22)), (4, c(.22)), (8, c(.04)))
K.aside.add("coals")
for q, (x, y) in enumerate(((-4.73, .97), (-2.18, 4.21))):
    with K.at(T(x, y, 0)), K.on("coals"):
        K.loft([[(r * (1 + .08 * (k % 2)) * cos(2 * pi * k / 14), r * (1 + .08 * (k % 2)) * sin(2 * pi * k / 14), z) for k in range(14)] for r, z in ((.47, -.05), (.30, .05), (.10, .09))], "rift")
        K.loft([[(r * (1 + .25 * (k % 2)) * cos(2 * pi * k / 10), r * (1 + .25 * (k % 2)) * sin(2 * pi * k / 10), z) for k in range(10)] for r, z in ((.15, .07), (.05, .13))], "glow")
    with lamps(K, "lamp"), pieces(K, f"bowl{q}", .56 + .05 * q, .66 + .05 * q, sink=1.5, dur=.10), K.at(T(x, y, 0), rz(17 + 40 * q)):
        n = 20
        L = []
        for r, z, a in ((.30, -.16, .02), (.62, -.05, .03), (.80, .14, .02), (.90, .22, .015), (.945, .30, .012), (.945, .42, .012), (.90, .49, .012), (.76, .49, .012), (.70, .43, .01), (.58, .18, .01), (.42, .08, .01)):
            L.append([((r + a * noise.noise((i * 1.1, z * 4, q * 5))) * cos(2 * pi * i / n), (r + a * noise.noise((i * 1.1, z * 4, q * 5 + 2))) * sin(2 * pi * i / n), z + .012 * noise.noise((i * .9, r * 5, q))) for i in range(n)])
        K.loft(L, "bowl")
        for M in radial(4, 20):
            with K.at(M):
                K.loft([[(cx + sx * w, sy * d, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for cx, w, d, z in ((.60, .06, .05, -.62), (.56, .13, .12, -.34), (.55, .20, .19, -.02), (.62, .18, .17, .14))], "bowl")
        for i in range(8):                                          # notches of the rim
            with K.at(rz(45 * i)):
                K.box((.925, 0, .36), (.07, .10, .20), "bowl", 0)
        rnd = random.Random(q)
        K.ball((0, 0, .02), (.56, .56, .13), "ember", 12, 5)
        for i in range(26):
            a, r = rnd.uniform(0, 6.28), .5 * sqrt(rnd.random())
            K.box((r * cos(a), r * sin(a), .16 + .05 * (1 - r)), (.20, .15, .10), "char", 0, rz(rnd.uniform(0, 180)) @ rx(rnd.uniform(-30, 30)))

# ---- the cracks it all comes out of ------------------------------------------------------------------------------------
K.part("rift", (0, 0, .02))
K.hold("rift", build=False, size=NO)
K.key("build", "rift", (0, dict(size=NO)), (.05, dict(size=(.1, .1, 1))), (.07 * BT, {}), (.80 * BT, {}), (.88 * BT, dict(size=(.4, .4, 1))), (.89 * BT, dict(size=NO)))
rr = random.Random(4)
with K.on("rift"):
    n = 18
    R = [2.5 * (1 + (.14 if k % 2 else -.10) + rr.uniform(-.06, .06)) for k in range(n)]
    for mat, f, z in (("void", 1.12, .01), ("rift", 1.0, .06), ("glow", .30, .11)):
        K.loft([[(R[k] * q * f * cos(2 * pi * k / n), R[k] * q * f * sin(2 * pi * k / n), z + h) for k in range(n)] for q, h in ((1, 0), (.5, .03))], mat, caps=(False, True))
    for x, y in [p[:2] for p in SPOTS] + [(-4.6, .95), (-2.15, 4.1), (.1, -5.5)]:
        b = Vector((x, y, 0)); d = b.normalized(); a = d * 2.1; o = Vector((-d.y, d.x, 0))
        P = [a.lerp(b, k / 4) + o * (rr.uniform(.12, .28) * (1 if k % 2 else -1) * (0 if k in (0, 4) else 1)) for k in range(5)]
        for mat, f, z in (("void", 1.0, .0), ("rift", .66, .05)):
            K.loft([[p - o * w + Vector((0, 0, z)), p + o * w + Vector((0, 0, z)), p + Vector((0, 0, z + .05))] for p, w in ((p, (.44 - .07 * k) * f * (1 if k < 4 else .15)) for k, p in enumerate(P))], mat)
tally(K)
finish(K, tris=(2000, 45000))
