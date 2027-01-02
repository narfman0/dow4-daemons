"""Chaos Daemons gateway: a great eight-pointed wheel of stone and rusted copper with an iris of eight blades in its middle and six
towers on its rim; at its corners two shrines of howling skulls, a brazier and a black needle with floating crowns of thorns."""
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


K = S("daemons", "bld_gateway")
palette(K, "void", "bone")
fires(K, k=1.3)


def rusty(n, l, col):
    s = Sh(n, l)
    col = s.mix(s.ramp(s.noise(1.6, 6, s.warp(.3, 2), .5), .56, .66, 0, .7), col, (120, 70, 51))
    return s.mix(s.ramp(s.noise(3.5, 5), .54, .66, 0, .7), col, (62, 54, 48))


def verdigris(n, l, col):
    s = Sh(n, l)
    col = s.mix(s.ramp(s.noise(2.6, 6, None, .7), .50, .64, 0, .8), col, (84, 44, 32))
    return s.mix(s.ramp(s.noise(1.5, 4), .62, .74, 0, .35), col, (124, 108, 96))


def old_stone(n, l, col):
    s = Sh(n, l)
    col = s.mix(s.ramp(s.noise(2.2, 6, s.warp(.4, 2)), .50, .66, 0, .75), col, (72, 65, 58))
    return s.mix(s.ramp(s.cells(1.5, vec=s.warp(.5, 2.0)), .018, .0, 0, .8), col, (40, 35, 31))


def slime(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(3, 5), .48, .66, 0, .8), col, (60, 56, 44))


K.mat("stone", (128, 117, 104), (88, 78, 68), (188, 176, 160), rough=.75, scale=1.2, bump=.6, wear=1.0, extra=old_stone)
K.mat("carve", (92, 83, 73), (66, 59, 52), (150, 138, 122), rough=.8, scale=2)
K.mat("dark", (54, 47, 42), (36, 32, 29), (104, 92, 80), rough=.8, scale=1.5, bump=.6, wear=1.0)
K.mat("steel", (122, 114, 104), (80, 72, 65), (186, 176, 162), rough=.5, metal=.2, scale=1.4, bump=.4, wear=1.0, extra=rusty)
K.mat("copper", (134, 80, 58), (92, 53, 39), (196, 132, 102), rough=.5, metal=.2, scale=1.4, bump=.45, wear=1.0, extra=verdigris)
K.mat("trim", (152, 92, 67), (104, 61, 45), (214, 150, 118), rough=.45, metal=.2, scale=2, bump=.35, wear=1.0)
K.mat("skull", (126, 119, 98), (78, 72, 58), (198, 190, 164), rough=.5, scale=1.6, bump=.5, wear=1.0, extra=slime)
K.mat("black", (40, 38, 38), (28, 27, 27), (104, 100, 98), rough=.4, metal=.3, scale=1, bump=.1, dirt=.3, wear=1.0)
K.mat("crown", (102, 22, 22), (72, 16, 16), (178, 66, 58), rough=.45, scale=3, bump=.5, wear=1.0)
K.mat("barb", (84, 80, 78), (52, 49, 48), (160, 156, 150), rough=.4, metal=.3, scale=3, wear=1.0)


def swirl(R, forge=(255, 76, 10), glow=(255, 170, 84)):
    """Material "swirl": arms of fire round the middle of the discs (radius R), embers between them, a bright heart, burnt out towards the torn edge. Only the two hues of fires()."""
    dark, deep = tuple(x * .30 for x in forge), tuple(x * .13 for x in forge)

    def f(n, l, col):
        s = Sh(n, l)
        q = 2.75 / R
        x, y = s.mul(s.add(s.x, -.02), q), s.mul(s.add(s.y, -.04 - 150), q)          # (SKit._bake paints what is hidden at rest 150 further back)
        r = s.m("SQRT", s.add(s.mul(x, x), s.mul(y, y)))
        a = s.m("ARCTAN2", y, x)
        flat = s.vec(x, y, 0.0)
        w = s.mul(s.noise(.8, 5, flat, .6), 5.0)
        arm = s.m("SINE", s.add(s.add(s.mul(a, 3), s.mul(r, 2.9)), w))
        fine = s.m("SINE", s.add(s.add(s.mul(a, 7), s.mul(r, 6.0)), s.mul(w, 2.2)))
        c = s.mix(s.ramp(arm, -.75, .55), dark, forge)
        c = s.mix(s.ramp(fine, .1, 1.0, 0, .55), c, dark)
        c = s.mix(s.mul(s.ramp(arm, .45, 1.0), s.ramp(s.noise(2.2, 5, flat, 1.5), .46, .62)), c, glow)
        c = s.mix(s.ramp(r, 1.05, .15, 0, .95), c, glow)
        return s.mix(s.ramp(s.add(r, s.mul(s.noise(1.6, 5, flat, .8), 1.4)), 2.55, 3.45, 0, 1), c, deep)
    K.mat("swirl", forge, rough=.4, bump=0, glow=1.0, dirt=0, wear=0, extra=f)


swirl(2.6)


def whirl(name, c, r, seed, way, h, n=36):
    """A torn disc of warp light, flat at c inside something solid, on a mover that turns in the idle clip; name + "c" carries it. h = heights from the edge inwards."""
    K.part(name + "c", c)
    K.mover(name, c, turns=way, seconds=12)
    K.under(name, name + "c")
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    E, A = [], []
    for i in range(n):                                              # tongues of different length, bent the way it turns
        a = 2 * pi * i / n
        t = max(0, sin(4 * a + ph[0] + .9 * sin(a + ph[1]))) ** 3 * .16 + max(0, sin(9 * a + ph[2] + 1.3 * sin(2 * a + ph[3]))) ** 2 * .11
        E.append(r * (.86 + t + rnd.uniform(-.018, .018))); A.append(a + way * 1.1 * t)
    P = lambda k, z: [(c[0] + E[i] * k * cos(A[i]), c[1] + E[i] * k * sin(A[i]), c[2] + z) for i in range(n)]
    with K.on(name):
        K.loft([P(1, 0), P(.97, h[0]), P(.55, h[1]), P(.12, h[2])], "swirl")
    K.aside |= {name, name + "c"}


def slab(P, t, mat, bevel=.025):
    slab_xz(K, P, t, mat, bevel)


# ---- the wheel --------------------------------------------------------------------------------------------------------
def wheel():
    with rise(K, "base", .04, .20, 1.4):                            # (the floor of the pit, a closed disc, hides the rift and the teeth)
        lathe(K, [(3.02, -.40, "dark"), (4.94, -.76, "dark"), (4.94, -.58, "dark"), (4.84, -.52, "dark"), (4.84, .04, "dark"), (4.93, .08, "stone"), (4.93, .17, "stone"), (3.02, .17, "stone")], "dark", 56)
        lathe(K, [(3.02, .10), (3.20, .10), (3.20, .36), (3.02, .36)], "dark", 48)
        K.cyl((0, 0, -.1), (0, 0, .09), 3.05, "void", n=32, bevel=.01)
        for i in range(48):                                             # ribs of the dark outer wall
            if i % 6:
                with K.at(rz(7.5 * i), T(4.85, 0, -.24)):
                    K.box((0, 0, 0), (.12, .16, .56), "dark", 0)
    with pieces(K, "stone", .16, .36, sectors(8, start=22.5), sink=1.9, dur=.08):
        A = [(3.12, .12), (3.12, .34), (3.34, .53), (3.65, .66), (3.98, .70), (4.32, .64), (4.66, .46), (4.90, .22), (4.90, .12)]
        for k in range(8):
            a = 45 * k + 22.5
            if k in (0, 1, 2, 3, 4):                                    # cushion of three blocks with carved squares
                for j in range(3):
                    b = a + (j - 1) * 10.9
                    arcwall(K, A, b - 5.3, b + 5.3, "stone", 2, .03)
                    with K.at(rz(b), T(3.97, 0, .685)):
                        frame(K, .54, .54, "stone", "carve", rim=.06, d=.07, floor=.018)
                        if 1:
                            K.box((0, 0, .02), (.30, .08, .07), "stone", 0, rz(45 if j != 1 else 0)); K.box((0, 0, .02), (.08, .30, .065), "stone", 0, rz(45 if j != 1 else 0))
            else:                                                       # three steps
                for r0, r1, z in ((4.40, 4.90, .30), (3.98, 4.46, .46), (3.12, 4.04, .64)):
                    for j in range(2):
                        b = a + (j - .5) * 16.4
                        q = [(r0, .1), (r0, z)] if r0 > 3.2 else [(r0, .1), (r0, .36), (3.45, z)]
                        arcwall(K, q + [(r1 - .05, z), (r1, z - .05), (r1, z - .14), (r1 - .04, z - .16), (r1 - .04, .1)], b - 8.1, b + 8.1, "stone", 3, .025)
    with pieces(K, "arm", .24, .46, sectors(8), sink=2.0, dur=.08):
        for k in range(8):
            with K.at(rz(45 * k)):
                band(k); hinge(); point(k % 2 == 0, k)
    for k in range(8):
        with K.at(rz(45 * k)):
            petal(k)
            if k not in (5, 7):
                with grow(K, f"tower{k}", .46 + .016 * k, .60 + .016 * k, (3.8, 0, .35)):
                    tower()


def band(k):
    P = [(3.06, .1), (3.06, .42), (3.36, .61), (3.68, .745), (4.0, .785), (4.36, .725), (4.72, .54), (5.0, .27), (5.0, -.12), (4.6, -.12)]
    slab(P, .46, "steel", .02)
    top = P[1:9]
    for s in (-1, 1):
        K.sweep([(x, s * .43, z) for x, z in top], [(-.05, -.04), (.05, -.04), (.05, .05), (-.05, .05)], "trim", up=(0, 0, 1))
    if k in (5, 7):                                                 # plain bands: two rusted plates
        for (x0, z0), (x1, z1) in ((P[3], P[5]), (P[5], P[7])):
            with K.at(aim(((x0 + x1) / 2, 0, (z0 + z1) / 2 + (.045 if x0 < 4 else .02)), ((x0 + x1) / 2 - (z1 - z0), 0, (z0 + z1) / 2 + .02 + (x1 - x0)), (1, 0, 0))):
                K.box((0, 0, .01), (.66, .56, .07), "copper", .025)
                K.box((0, 0, .04), (.44, .36, .05), "copper", .015)
                K.rivets([(s * .27, 0, .045) for s in (-1, 1)], .035, "trim")


OPEN, SHUT = .80, .97                                               # shares of the construction between which the hatch stands open


def hinge():
    for s in (-1, 1):
        K.box((3.14, s * .38, .53), (.36, .30, .27), "copper", .035)
        K.box((3.14, s * .38, .67), (.22, .18, .06), "trim", 0)
    K.cyl((3.14, -.62, .52), (3.14, .62, .52), .07, "trim", n=8, bevel=.015)


def petal(k):
    """A leaf of the hatch; its hinge lies at the rim of the pit. Open, the eight lie round it like the leaves of a flower, brass side up."""
    name = f"petal{k}"
    K.part(name, (3.14, 0, .52))
    q = (rz(22.5).to_3x3() @ Matrix.Rotation(radians(166), 3, "Y")).to_quaternion()       # round by half a leaf, between the towers, and over on its back
    p = Vector((3.14, 0, .52))
    up = dict(move=rz(22.5) @ p - p + Vector((0, 0, .33)), turn=degrees(q.angle), axis=q.axis)
    K.key("door", name, (0, {}), (.05 * (k % 2), {}), (.80 + .05 * (k % 2), up), (.9, up))
    low = dict(move=(0, 0, -.9))
    t = .44 + .012 * k
    K.key("build", name, (0, low), (t * BT, low), ((t + .05) * BT, {}), (OPEN * BT, {}), ((OPEN + .06 + .01 * (k % 2)) * BT, up), (SHUT * BT, up), (.997 * BT, {}))
    with K.on(name):
        leaf()


def leaf():
    P = [(.62, -.19), (2.48, -.82), (3.10, -.50), (3.10, .50), (2.48, .82), (.62, .19)]
    K.plate(P, [(.02, .24, "copper"), (0, .30, "copper"), (0, .42, "trim"), (.025, .47, "trim"), (.065, .47, "trim"), (.085, .42, "trim")], .02, 1)
    I = inset(P, .075)
    loops = [[(p.x, p.y, .41) for p in I], [(p.x * .94 + .10, p.y * .5, .475) for p in I], [(p.x * .9 + .18, p.y * .10, .50) for p in I]]
    K.loft(loops, "steel")                                          # blade, folded up to a ridge
    for s in (-1, 1):                                               # arrow of rust on the blade
        K.prism([(1.05, s * .002), (1.05, s * .035), (2.10, s * .05), (1.90, s * .24), (2.20, s * .19), (2.60, s * .002)], .44, .52, "copper", 0)
        K.prism([(1.30, s * .05), (1.52, s * .20), (1.62, s * .05)], .43, .515, "copper", 0)
        K.box((.80, s * .115, .485), (.30, .045, .03), "void", 0, rz(s * 10))
        K.spike((.66, s * .10, .40), (.46, s * .06, .44), .045, "trim", (0, 0, .04), 5, 2)
    K.prism(inset(P, .05), .225, .30, "copper", 0)                  # its underside, seen when it stands: a plate with a brass spine and ribs
    K.prism([(.95, -.07), (2.95, -.13), (2.95, .13), (.95, .07)], .17, .24, "trim", 0)
    for x, h in ((1.45, .30), (2.00, .48), (2.55, .66)):
        K.box((x, 0, .205), (.10, 2 * h, .05), "trim", 0)


def point(big, k):
    if big:
        P = [(4.7, -.42), (5.66, -.42), (5.50, -.80), (7.22, 0), (5.50, .80), (5.66, .42), (4.7, .42)]
        I = [(4.9, -.28), (5.80, -.28), (5.74, -.53), (6.90, 0), (5.74, .53), (5.80, .28), (4.9, .28)]
    else:
        P = [(4.55, -.86), (6.50, 0), (4.55, .86)]
        I = [(4.85, -.50), (6.10, 0), (4.85, .50)]
    K.prism(P, -.76, .20, "stone" if big else "copper", .04)
    K.prism([(x + (.02 if x > 6.4 else 0), y * 1.02) for x, y in P], .15, .30, "trim", .035)
    K.prism(I, .27, .37, "steel", .02)
    if big:
        K.box((6.25, 0, .37), (.70, .07, .05), "copper", 0)


def tower():
    with K.at(T(3.73, 0, 0), scale(1.30, .84, 1)):
        carved(K, [(.40, .37, .03, .2, 0), (.72, .37, .03, .2, 0, "copper"), (.80, .32, .03, .2, 0, "copper"), (.90, .30, .03, .19, 0, "copper"), (.94, .295, .03, .19, .05, "copper"),
                   (2.70, .195, .03, .12, .045, "copper"), (2.76, .19, .03, .12, 0, "copper"), (2.90, .19, .03, .1, 0, "copper"), (2.93, .212, .03, .1, 0, "trim"), (3.17, .205, .03, .1, 0, "trim"),
                   (3.19, .19, .02, .08, 0, "trim")], "copper")
        for M in radial(4):
            with K.at(M):
                for z in (1.55, 2.1):
                    w = .295 - .057 * (z - .94)
                    K.box((0, -w + .02, z), (.24, .05, .06), "copper", 0)
    K.box((3.80, 0, 1.18), (.42, .60, .50), "copper", .04)
    for s in (-1, 1):
        with K.at(T(3.80, s * .30, 1.18), rx(-90 * s)):
            frame(K, .28, .34, "trim", "void", rim=.04, d=.05, floor=.01)
    K.tube([(3.73, 0, 3.12), (3.73, 0, 3.62)], [.05, .035], "trim", 6, 1)           # halberd on the top
    with K.at(T(3.73, 0, 3.58)):
        K.loft([[(w, 0, z), (0, t, z), (-w * q, 0, z), (0, -t, z)] for w, t, z, q in ((.03, .03, -.06, 1), (.10, .035, .02, .4), (.07, .03, .14, .9), (.05, .025, .26, 1), (.004, .004, .46, 1))], "copper")
    F = [(3.80, 2.56), (5.30, 1.98), (5.42, 1.86), (5.83, .25), (5.44, .25), (5.10, 1.66), (3.80, 2.16)]    # flying buttress
    slab(F, .105, "steel", .02)
    edging(K, F[:4], .105, .04, "trim")
    edging(K, F[4:], .105, .030, "trim")
    K.box((5.63, 0, .36), (.52, .36, .16), "copper", .03)
    for i in range(9):
        t = i / 8
        x, z = 3.98 + 1.28 * t, 2.50 - .50 * t
        K.spike((x, 0, z - .03), (x + .10, 0, z + .19), .038, "trim", (.01, 0, 0), 4, 1)
    for i in range(3):
        p = Vector((5.50 + .115 * i, 0, 1.54 - .44 * i))
        K.spike(p - Vector((.03, 0, 0)), p + Vector((.17, 0, .10)), .038, "trim", (0, 0, 0), 4, 1)


# ---- the four corner shrines ------------------------------------------------------------------------------------------
M4 = dict(dark="dark", stone="stone", rib="stone", face="steel", trim="trim", wall="copper", skull="skull", void="void", tooth="bone", eye="crown", black="black", barb="barb")


K.mover("low1", (-6.56, 6.34, 3.05), turns=1, bob=.08, seconds=24)
K.mover("top1", (-6.56, 6.34, 3.53), turns=-1, bob=.12, seconds=24)
K.mover("low2", (6.66, -5.69, 3.05), turns=-1, bob=.08, seconds=24)
K.mover("top2", (6.66, -5.69, 5.33), turns=1, bob=.08, seconds=24)
with K.at(T(.02, .04, 0)):
    wheel()
SH = ((-6.58, 6.36, "bowl"), (6.62, 6.36, "skulls"), (-6.95, -5.46, "skulls"), (6.66, -5.69, "needle"))
for n, (x, y, kind) in enumerate(SH):
    with K.at(T(x, y, 0)):
        t = .42 + .045 * n
        with pieces(K, f"shrine{n}_", t, t + .20, sectors(1, (.246, 2.3)), sink=7.3 if kind == "needle" else 3.6, dur=.09, mid=(x, y)):
            shrine(K, kind, M4, 585)
        h = 1.90 if kind == "skulls" else .93                       # a fire that lies hidden in the top of the shrine
        disc(K, f"flame{n}", (0, 0, h), .40 if kind == "skulls" else .55, n=9, seed=n + 2)
        on = lambda q: dict(move=(0, 0, .14), size=(q, q, 4))
        K.key("study", f"flame{n}", *[(.5 * j, on(.45 + .55 * (.5 - .5 * cos(2 * pi * j / 12)))) for j in range(13)], ease=False)
        K.key("build", f"flame{n}", (0, dict(size=NO)), (.72 * BT, dict(size=NO)), (.73 * BT, {}), (.78 * BT, {}), (.82 * BT, on(1)), (SHUT * BT, on(1)), (.985 * BT, {}))
        i = {"bowl": 1, "needle": 2}.get(kind)
        if i:
            with K.on(f"low{i}"):
                thorn_ring(K, .80, .07, 3.05, "crown", "barb", 16, 30, .44)
            with K.on(f"top{i}"):
                thorn_ring(K, .46, .055, 3.53 if i == 1 else 5.33, "crown", "barb", 16, 24, .28, .02)
for name, way, up, wide in (("low1", 1, 1.9, 1.7), ("top1", -1, 3.1, 1.9), ("low2", -1, .9, 1.9), ("top2", 1, 2.0, 2.1)):           # the crowns of thorns climb and whirl
    z = (0, 0, 1)
    K.key("build", name, (0, dict(size=NO)), (.70 * BT, dict(size=NO)), (.77 * BT, {}), (.80 * BT, dict(axis=z)), (.88 * BT, dict(move=(0, 0, up), size=wide, turn=way * 400, axis=z)),
          (SHUT * BT, dict(move=(0, 0, up + .3), size=wide, turn=way * 1100, axis=z)), (.997 * BT, dict(turn=way * 1440, axis=z)))

# ---- what lies in the pit: a rift and two rows of brass teeth, hidden in its floor ---------------------------------------
with K.at(T(.02, .04, 0)):
    whirl("rift", (0, 0, -.07), 2.72, 8, 1, (.02, .045, .055))
    up = lambda q, z=.24, t=0.0: dict(move=(0, 0, z), size=(q, q, 2.0), turn=t, axis=(0, 0, 1))
    K.part("teeth", (0, 0, .03)); K.aside.add("teeth")
    with K.on("teeth"):
        for i in range(16):
            with K.at(rz(22.5 * i + 11.25)):
                q = 1.75 if i % 2 else 2.15
                K.loft([[(2.98, -.30, .0), (2.98, .30, .0), (2.98, .30, .05), (2.98, -.30, .05)], [(q, -.02, .0), (q, .02, .0), (q, .01, .07), (q, -.01, .07)]], "trim")
    bite = lambda t=0.0: dict(move=(0, 0, .30), size=(1, 1, 2.2), turn=t, axis=(0, 0, 1))
    K.key("door", "riftc", (0, {}), (.10, up(.3)), (.75, up(1.0)), (.9, up(1.04)))
    K.key("door", "teeth", (0, {}), (.20, {}), (.85, bite(45)), (.9, bite(45)))
    K.key("study", "riftc", *[(.5 * j, up(.35 + .65 * w, .14)) for j in range(13) for w in [.5 - .5 * cos(2 * pi * j / 12)]], ease=False)
    lo = dict(move=(0, 0, -1.4))                                    # (they come up inside the floor)
    K.key("build", "riftc", (0, lo), (.04 * BT, lo), (.20 * BT, {}), (.79 * BT, {}), (.80 * BT, up(.3)), (.86 * BT, up(1.0)), (.91 * BT, up(.94)), (SHUT * BT, up(1.04)), (.985 * BT, up(.3, .12)), (.99 * BT, {}))
    K.key("build", "teeth", (0, lo), (.04 * BT, lo), (.20 * BT, {}), (.80 * BT, {}), (.87 * BT, bite(0)), (SHUT * BT, bite(180)), (.99 * BT, dict(turn=180)))
    whirl("birth", (0, 0, -.50), 2.72, 12, -1, (.02, .03, .03))          # the ground opens first and the whole wheel comes up out of it
    big = lambda q: dict(move=(0, 0, .55), size=(q, q, 2.0))
    K.key("build", "birthc", (0, big(.02)), (.005 * BT, big(.02)), (.07 * BT, big(2.45)), (.46 * BT, big(2.5)), (.60 * BT, big(1.2)), (.61 * BT, {}))
tally(K)
finish(K, tris=(2000, 45000))
