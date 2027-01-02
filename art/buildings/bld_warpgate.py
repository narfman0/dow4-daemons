"""Chaos Daemons warp gate: two halves of a broken arch of pale stone, clasped in slotted copper with inward spikes, each
on a blood-red plinth with a small brick shrine; behind it a rack of poles carrying spears."""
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



BACK_Y = 2.0                                                        # the whole gate stands so much further back than the old model: engines appear at the origin, before the arch
K = S("daemons", "bld_warpgate", box=((-6.45, -1.88 + BACK_Y, -.98), (6.61, 5.52 + BACK_Y, 8.52)))
palette(K, "void", "bone", "flesh")
fires(K, k=1.5)
SD, SG = 0, 1                                                       # the half being built: 0 = right, 1 = left (mirrored: turns change their sign, SG)


def arch_skin(n, l, col):                                           # pale streaked stone, sooty, a little green in the pits
    s = Sh(n, l)
    v = s.noise(2.6, 6, s.warp(.4, 2.0), .6)
    col = s.mix(s.ramp(v, .46, .62, 0, .85), col, (80, 70, 59))
    col = s.mix(s.ramp(s.cells(1.7, vec=s.warp(.5, 2.2)), .022, .0, 0, .8), col, (52, 44, 38))
    return s.mix(s.ramp(s.noise(1.1, 3), .58, .72, 0, .22), col, (96, 94, 70))


def bricks(n, l, col):
    s = Sh(n, l)
    b = n.new("ShaderNodeTexBrick")
    l.new(s.vec(s.add(s.x, s.mul(s.y, 1.0)), s.z, 0.0), b.inputs["Vector"])
    for k, v in (("Scale", 1.0), ("Brick Width", .24), ("Row Height", .105), ("Mortar Size", .010), ("Mortar Smooth", .3)):
        b.inputs[k].default_value = v
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value = (.62, .62, .62, 1), (1.25, 1.2, 1.15, 1)
    b.inputs["Mortar"].default_value = (.28, .25, .24, 1)
    return s.mix(.85, col, b.outputs["Color"], "MULTIPLY")


def mossy(n, l, col):
    s = Sh(n, l)
    g = n.new("ShaderNodeNewGeometry")
    x = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], x.inputs[0])
    return s.mix(s.ramp(s.add(s.mul(x.outputs[2], .35), s.noise(3.0, 4)), .42, .68, .1, .95), col, (72, 78, 46))


def chipped(n, l, col):                                             # red lacquer over pale metal, knocked off in places
    s = Sh(n, l)
    v = s.noise(3.2, 6, None, .5)
    col = s.mix(s.ramp(v, .56, .70, 0, .8), col, (58, 16, 16))
    return s.mix(s.ramp(v, .32, .27, 0, .75), col, (176, 112, 100))


K.mat("arch", (146, 134, 117), (92, 79, 66), (206, 194, 174), rough=.7, scale=1.3, bump=.7, extra=arch_skin)
K.mat("joint", (74, 62, 52), (46, 38, 33), (128, 112, 96), rough=.8, scale=2)
K.mat("copper", (186, 112, 84), (116, 64, 48), (248, 188, 156), rough=.42, metal=.2, scale=1.5, bump=.35, wear=1.0)
K.mat("thorn", (214, 154, 124), (150, 90, 70), (246, 204, 178), rough=.4, scale=2, wear=1.0)
K.mat("brick", (150, 80, 60), (108, 54, 42), (206, 130, 104), rough=.8, scale=1.6, bump=.6, extra=bricks)
K.mat("coping", (160, 92, 70), (98, 54, 42), (224, 156, 126), rough=.6, scale=1.8, bump=.5, wear=1.0)
K.mat("mossy", (160, 142, 112), (104, 90, 68), (206, 190, 158), rough=.75, scale=2, bump=.6, extra=mossy)
K.mat("red", (126, 26, 25), (80, 19, 18), (208, 104, 90), rough=.45, metal=.1, scale=1.4, bump=.5, wear=1.0, extra=chipped)
K.mat("pole", (110, 88, 68), (66, 52, 41), (164, 138, 112), rough=.75, scale=2.5, grain=(3, 1, 1), bump=.6)
K.mat("pipe", (104, 92, 80), (62, 54, 48), (158, 142, 126), rough=.55, metal=.2, scale=3, bump=.4)

# ---- the arch: middle line of the right half in the x-z plane, x counted from the mirror plane ------------------------
PATH = [(2.62, -.62), (3.42, .30), (4.18, 1.34), (4.53, 2.40), (4.57, 3.52), (4.32, 4.97), (3.56, 6.52), (2.66, 7.40), (1.80, 7.86), (1.34, 7.99)]
Y, R, H = -.265, .345, .385
LUT = [0.0]
for i in range(300):
    LUT.append(LUT[-1] + (spline(PATH, (i + 1) / 300) - spline(PATH, i / 300)).length)


def at_len(q):
    """q 0..1 of the true length -> parameter of the spline."""
    q = max(0, min(1, q)) * LUT[-1]
    i = min(max(k for k in range(301) if LUT[k] <= q), 299)
    return (i + (q - LUT[i]) / (LUT[i + 1] - LUT[i])) / 300


def nearest(x, z):
    return min((i / 400 for i in range(401)), key=lambda q: (spline(PATH, at_len(q)) - Vector((x, z))).length)


def fr(q):
    """Frame on the arch: x = outwards, y = world y, z = up along the arch."""
    t = at_len(q)
    p, d = spline(PATH, t), (spline(PATH, min(t + .004, 1)) - spline(PATH, max(t - .004, 0))).normalized()
    M = Matrix(((d.y, 0, d.x), (0, 1, 0), (-d.x, 0, d.y))).to_4x4()
    M.translation = (p.x, Y, p.y)
    return M


def section(k, notch=.07, c=.055):
    r, h = R * k, H * k
    P = [(-r + c, -h), (-.055, -h), (0, -h + notch), (.055, -h), (r - c, -h), (r, -h + c), (r, 0), (r, h - c), (r - c, h), (.055, h), (0, h - notch), (-.055, h), (-r + c, h), (-r, h - c), (-r, 0), (-r, -h + c)]
    return P


CUT = [0] + [round(nearest(x, z) * 19) for x, z in ((4.55, 3.95), (4.25, 5.38), (3.24, 6.95))] + [19]      # stones at which the arch bends


def seg(q):
    return max(k for k in range(4) if q * 19 >= CUT[k] - 1e-6)


def sub(name, parent, pivot):
    """A joint of this half that goes along with another."""
    K.part(f"{name}_{SD}", pivot); K.under(f"{name}_{SD}", f"{parent}_{SD}")
    return f"{name}_{SD}"


def sprout(name, parent, pivot, a, b):
    """... and grows at its pivot between these shares of the construction."""
    return grow(K, sub(name, parent, pivot), a, b, new=False)


def stones():
    n, rnd = 19, random.Random(4)
    for k, (t0, t1) in enumerate(((.12, .32), (.30, .44), (.42, .54), (.52, .64))):
        F = fr(CUT[k] / n)
        name = sub(f"a{k}", f"a{k - 1}" if k else "h", F.translation)
        with grow(K, name, t0, t1, new=False):
            if k < 3:                                               # raw flesh in the joint
                with K.at(fr(CUT[k + 1] / n)):
                    K.ball((0, 0, 0), (.30, .335, .30), "flesh", 8, 5)
            L, M = [], []
            for i in range(CUT[k], CUT[k + 1]):
                a, b = i / n, (i + 1) / n
                e = .005
                big = 1 + rnd.uniform(-.02, .035)
                for q, f, m in ((a, .90, "joint"), (a + e, big - .035, "joint"), (a + e + .003, big, "arch"), (b - .004, big, "arch"), (b - .001, big - .035, "arch")):
                    F = fr(q)
                    L.append([F @ Vector((x, y, 0)) for x, y in section(f)]); M.append(m)
            K.loft(L, M[1:])
            q0, q1 = CUT[k] / n, CUT[k + 1] / n
            for s in (-1, 1):                                       # the red seam down both faces, stapled shut
                K.tube([fr(q0 + (q1 - q0) * j / 8) @ Vector((0, s * (H - .035), 0)) for j in range(9)], .04, "flesh", 5, 9)
                for j in range(26):
                    q = (j + .5) / 26
                    if q0 <= q < q1:
                        with K.at(fr(q)):
                            K.box((0, s * (H + .012), 0), (.17, .035, .035), "thorn", 0, ry(rnd.uniform(-14, 14)))
            if k == 0:
                with K.at(fr(0)):                                   # the broken foot
                    for x, y, h, r in ((-.17, -.18, .24, .17), (.16, -.12, .34, .18), (.02, .2, .28, .19), (-.2, .16, .16, .15)):
                        K.tube([(x, y, .12), (x, y, -.02), (x * 1.15, y * 1.1, -h)], [r, r * .85, .02], "arch", 5, 3)
            for q in [j / 19 + .026 for j in range(4, 18)]:         # a crest of small thorns on the back of the arch
                if q0 <= q < q1:
                    with K.at(fr(q)):
                        K.spike((R - .03, 0, -.06), (R + .15, 0, .10), .075, "bone", (.03, 0, -.02), 5, 3)
            if k == 3:
                with K.at(fr(1), T(0, 0, .13)):                     # mossy knuckle on the broken end
                    K.box((0, 0, 0), (.50, .56, .38), "mossy", .10)
                    K.box((.02, 0, .14), (.34, .40, .24), "mossy", .09)
                K.tube([(1.15, -.33, 8.14), (.62, -.32, 8.17), (.02, -.31, 8.03)], [.05, .035, .008], "thorn", 6, 8)
    for k, top in ((1, 5.0), (2, 6.0), (3, 7.0)):                   # work: the ribs breathe, each joint a little later than the one below it
        K.key("work", f"a{k}_{SD}", *[(.5 * j, dict(turn=SG * (1.2 + top * sin(2 * pi * (j / 12 - .07 * k))), axis=(0, 1, 0))) for j in range(13)], ease=False)


HOLD = [(4.18, 1.34, 0), (4.57, 3.52, 0), (4.33, 4.97, 0), (3.56, 6.55, 0), (1.72, 7.92, 0), (4.20, 5.80, 1), (2.70, 7.45, 1)]      # clasps and straps


def vertebrae():
    """Bands of light inside the stones, which swell through them from the feet to the gap: clip "make"; the lowest ones pulse in "study"."""
    at = [nearest(x, z) for x, z, _ in HOLD]
    Q = [q for q in (.13 + .0098 * i for i in range(88)) if min(abs(q - p) for p in at) > .034 and min(abs(q * 19 - c) for c in CUT) > .45]
    P = []
    for q in Q:                                                     # as many as there is room for
        if not P or q - P[-1] > .060:
            P.append(q)
    on = dict(size=(1.27, 1.43, 1.27))
    for k, q in enumerate(P):
        F = fr(q)
        name = sub(f"v{k}", f"a{seg(q)}", F.translation)
        with K.on(name), K.at(F):
            K.box((0, 0, 0), (R * 1.76, .600, .25), "forge", 0)
            K.box((0, 0, 0), (R * 1.80, .612, .08), "glow", 0)
        K.aside.add(name)
        K.key("make", name, (0, {}), (k * .5, {}), (k * .5 + .5, on), (len(P) * .5, on), ease=False)
        if k < 3:
            K.key("study", name, *[(.5 * j, dict(size=(1 + .27 * w, 1 + .43 * w, 1 + .27 * w))) for j in range(13) for w in [max(0, sin(2 * pi * (j / 12 - .06 * k))) ** .5]], ease=False)
    print("NEW bands of light", len(P))


def slots(w, h, n, dist):
    for i in range(n):
        with K.at(T((i - (n - 1) / 2) * dist, 0, 0)):
            frame(K, w, h, "copper", "void", rim=.022, d=.035, floor=.004)


def clasp(x, z, spike=1.0, lift=.0):
    """Copper sleeve with three slots in each face and a long thorn on the inside."""
    q = nearest(x, z)
    with sprout(f"clasp{int(z * 10)}", f"a{seg(q)}", fr(q).translation, .62 + .24 * q, .68 + .24 * q), K.at(fr(q)):
        K.box((0, 0, 0), (.83, .90, .36), "copper", .03)
        for s in (-1, 1):
            K.box((0, 0, s * .175), (.90, .97, .075), "copper", .028)
        for M in (rx(90), rx(-90)):
            with K.at(M, T(0, 0, .45), rz(0)):
                slots(.11, .20, 3, .20)
        with K.at(ry(90), T(0, 0, .415), rz(90)):
            slots(.11, .20, 3, .22)
        for y in (-.40, .40):
            K.rivets([(-.40, y, .213)], .035, "thorn", (0, 0, 1))
        K.cyl((-.40, 0, 0), (-.50, 0, 0), .20, "copper", .16, 10, .03)
        K.tube([(-.42, 0, 0), (-.42 - spike * .5, 0, .02 + lift * .4), (-.42 - spike, 0, lift)], [.135, .085, .006], "thorn", 8, 6)
        K.ring((-.52, 0, 0), .125, .03, "copper", (1, 0, 0), 10, 5)


def strap(x, z):
    q = nearest(x, z)
    with sprout(f"strap{int(z * 10)}", f"a{seg(q)}", fr(q).translation, .62 + .24 * q, .68 + .24 * q), K.at(fr(q)):
        K.box((.27, 0, 0), (.30, .92, .30), "copper", .04)
        for s in (-1, 1):
            K.box((.29, 0, s * .15), (.33, .97, .06), "copper", .02)
        with K.at(ry(90), T(0, 0, .42), rz(90)):
            slots(.11, .17, 3, .22)
        K.spike((.40, 0, .0), (.62, 0, .16), .08, "thorn", (.02, 0, -.04), 6, 3)


def cube(c, s, rot=None):
    with K.at(T(*c), rot or Matrix()):
        K.box((0, 0, 0), (s, s, s * .74), "mossy", .05)
        for z in (-1, 1):
            K.box((0, 0, z * s * .42), (s * 1.12, s * 1.12, s * .20), "mossy", .035)


# ---- the rack behind: poles, clamps, spears ---------------------------------------------------------------------------
KNOT = [(4.36, 5.70), (3.78, 6.65), (2.82, 7.56), (1.80, 8.08), (1.00, 8.36)]
BACK = 1.46


def spear(a, b, r, head):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    K.tube([a, b], [r, r * (.75 if head else .10)], "pole", 7, 3)
    if head:
        with K.at(aim(b - d * .10, b), rz(45 if head == 2 else 0)):
            K.cyl((0, 0, -.05), (0, 0, .10), .058, "copper", .05, 8, .012)
            L = [(.03, .03, .06), (.105, .035, .20), (.085, .03, .34), (.004, .004, .66)]
            K.loft([[(w, 0, z), (0, t, z), (-w, 0, z), (0, -t, z)] for w, t, z in L], "thorn")
            for s in (-1, 1):
                K.spike((s * .05, 0, .16), (s * .19, 0, .06), .03, "thorn", (0, 0, .03), 4, 2)


def rack():
    """Poles and spears behind the arch: three parts, each on the piece of the arch it is tied to."""
    P = [(4.25, 5.74), (3.72, 6.70), (2.76, 7.52), (1.86, 8.02)]

    def clamp(i):                                                   # two cheeks, cord on both sides
        x, z = KNOT[i]
        a, b = KNOT[i - 1], KNOT[min(i + 1, 4)]
        with K.at(T(x, BACK, z), ry(degrees(atan2(b[0] - a[0], b[1] - a[1])))):
            K.box((0, 0, 0), (.24, .25, .22), "pole", .045)
            for s in (-1, 1):
                K.ring((0, 0, s * .15), .088, .028, "joint", n=8, ns=4)
            K.rivets([(-.05, -.125, .05), (.05, -.125, -.05)], .03, "copper", (0, -1, 0))

    def stays(i):                                                   # crossed, between arch and pole
        for a, b in ((i, i + 1), (i + 1, i)):
            K.tube([(P[a][0], .10, P[a][1]), (KNOT[b][0], BACK - .06, KNOT[b][1])], .020, "copper", 5, 1)
    with sprout("rack1", "a1", (4.42, .12, 3.50), .60, .74):
        K.tube([(4.42, .08, 3.42), (4.45, .78, 4.52), (4.40, BACK, 5.52)], [.10, .082, .085], "pole", 9, 8)
        with K.at(T(4.42, .12, 3.50), rx(-32)):
            K.box((0, 0, 0), (.30, .26, .26), "copper", .04)
        cube((KNOT[0][0], BACK, KNOT[0][1]), .42)
        spear((4.36, .10, 5.70), (4.36, 4.40, 5.65), .058, 1)
        C = [(4.36, .68, 5.66), (4.40, 1.0, 5.22), (4.42, 1.52, 5.05), (4.40, 2.06, 5.22), (4.36, 2.44, 5.62)]
        for i in range(11):
            a, b = spline(C, i / 11), spline(C, (i + 1) / 11)
            with K.at(aim(a, b), rz(90 * (i % 2)), T(0, 0, (b - a).length / 2), rx(90), scale(.55, 1, 1)):
                K.ring((0, 0, 0), .145, .032, "pipe", n=8, ns=4)
        for y in (.68, 2.44):
            K.ring((4.36, y, 5.69), .075, .028, "copper", (0, 1, 0), 10, 5)
    with sprout("rack2", "a2", (4.1, .1, 6.1), .68, .80):
        K.tube([(KNOT[0][0], BACK, 5.5)] + [(x, BACK, z) for x, z in (KNOT[0], KNOT[1], KNOT[2])], [.085, .085, .08, .078], "pole", 7, 11)
        clamp(1)
        spear((3.70, .05, 6.70), (3.92, 4.40, 6.70), .058, 0)
        stays(0); stays(1)
    with sprout("rack3", "a3", (2.7, .1, 7.5), .74, .86):
        K.tube([(x, BACK, z) for x, z in KNOT[2:]] + [(.62, BACK, 8.44)], [.078, .075, .07, .06], "pole", 7, 9)
        for i in (2, 3, 4):
            clamp(i)
        spear((2.74, .05, 7.53), (2.87, 5.52, 7.53), .058, 0)
        spear((1.85, .05, 8.05), (1.75, 4.58, 8.14), .058, 1)
        spear((1.46, .0, 8.12), (.79, 2.04, 8.45), .055, 2)
        stays(2)


# ---- plinth and shrine ------------------------------------------------------------------------------------------------
BX, BY = 5.23, -.20


def buttress(px, py, turn, reach):
    """Gabled brick wall running out from the shrine, a coping on its slope and a pointed niche in its end."""
    with K.at(T(px, py, 0), rz(turn)):                              # local +x = outwards
        W = [(0, .78), (reach, .78), (reach, 1.10), (reach - .07, 1.17), (reach - .07, 2.02), (reach, 2.10), (reach, 2.20), (0, 2.90)]
        with K.at(rx(90)):
            K.prism(W, -.20, .20, "brick", .02)
        a = atan2(.70, reach)
        L = sqrt(reach ** 2 + .70 ** 2) + .16
        with K.at(T(reach / 2 + .04, 0, 2.60), ry(degrees(a))):
            K.box((0, 0, 0), (L, .54, .10), "coping", .025)
            K.box((0, 0, .08), (L - .04, .26, .09), "coping", .025)
        K.box((reach / 2, 0, .86), (reach + .10, .52, .16), "coping", .03)
        K.box((reach - .02, 0, 2.11), (.14, .50, .13), "coping", .025)
        for j in range(4):                                          # quoins
            for s in (-1, 1):
                K.box((reach - .10, s * .19, 1.18 + .22 * j), (.13 if j % 2 else .20, .08, .13), "coping", 0)
        with K.at(T(reach - .055, 0, 1.14), rz(90)):
            K.arch(.20, .62, .028, "coping", True, 4)
            with K.at(rx(90)):
                K.prism([(-.10, 0), (.10, 0), (.10, .44), (.05, .55), (0, .62), (-.05, .55), (-.10, .44)], -.012, .025, "void", 0)
        K.spike((reach + .02, 0, 2.20), (reach + .16, 0, 2.62), .075, "bone", (.06, 0, -.03), 6, 4)


def plinth():
    P = [(-1.06, -1.12), (-.80, -1.40), (.80, -1.40), (1.06, -1.12), (1.06, 1.12), (.80, 1.40), (-.80, 1.40), (-1.06, 1.12)]
    with rise(K, sub("plinth", "h", (BX, BY, 0)), .05, .18, 2.0, new=False), K.at(T(BX, BY, 0)):
        K.plate(P, [(0, -.04, "red"), (0, .13, "red"), (.05, .18, "red"), (.09, .19, "void"), (.09, .52, "red"), (.05, .53, "void"), (0, .58, "red"), (0, .70, "red"),
                    (.06, .77, "red"), (.22, .77, "red"), (.25, .72, "red"), (.44, .72, "red"), (.47, .80, "red")], r=.05, seg=1)
        for sx in (-1, 1):                                          # clawed corners
            for sy in (-1, 1):
                a = atan2(1.29 * sy, 1.0 * sx)
                with K.at(T(.93 * sx, 1.26 * sy, 0), rz(degrees(a))):
                    K.tube([(-.30, 0, .76), (.02, 0, .80), (.17, 0, .55), (.24, 0, -.02)], [.12, .19, .20, .15], "red", 4, 7, flat=1.35)
                    for s in (-1, 0, 1):
                        K.spike((.28, s * .11, .20), (.38, s * .15, -.04), .065, "bone", (.05, 0, .02), 5, 3)
                    K.ball((.13, 0, .79), .08, "copper", 8, 5)
        for sy, n in ((-1, "front"), (1, "back")):                  # winged skull on both long faces
            with K.at(rz(0 if sy < 0 else 180), T(0, -1.33, .36)):
                skull_lo(K, (0, 0, .01), .34, "bone", "void")
                for s in (-1, 1):
                    for j in range(3):
                        K.tube([(s * .10, -.0, .07 - .05 * j), (s * (.40 - .03 * j), -.03, .12 - .085 * j), (s * (.66 - .10 * j), .0, .15 - .12 * j)], [.035, .04, .008], "bone", 5, 4)
        for sy in (-1, 1):                                          # hatches on the outer side
            with K.at(T(.97, .42 * sy, .35), ry(90)):
                frame(K, .26, .52, "red", "void", rim=.05, d=.09, floor=.01)
                K.box((0, 0, .04), (.025, .44, .04), "copper", 0)
        K.box((.02, 1.36, .40), (.62, .16, .30), "red", .04)
    with sprout("hoses", "h", (4.95, .2, .40), .34, .46):
        for x in (5.36, 5.76):
            hose([(x, 1.10, .42), (x, 1.42, .44), (x, 1.70, .28), (x + .02, 1.76, -.36)], .085)
        for x in (4.72, 5.04):
            hose([(x, 1.02, .62), (x, 1.30, .60), (x, 1.44, .36), (x, 1.46, -.10)], .065)
        for y in (-.80, -1.13):
            hose([(4.28, y, .38), (3.95, y, .42), (3.72, y, .24), (3.70, y, -.38)], .075)
    # light in the foot: a band in the groove round it and a pane under the groove on top; clip "study"
    for name, d, z0, z1 in (("band", .13, .25, .46), ("top", .30, .58, .69)):
        part = sub(name, "plinth", (BX, BY, (z0 + z1) / 2))
        with K.on(part), K.at(T(BX, BY, 0)):
            K.prism(inset(P, d), z0, z1, "forge", 0)
            if name == "band":
                K.prism(inset(P, d - .006), .33, .38, "glow", 0)
        K.aside.add(part)
        beat = [(.5 * j, max(0, .5 - .5 * cos(2 * pi * j / 12))) for j in range(13)]
        K.key("study", part, *[(t, dict(size=(1 + .086 * min(1, 1.6 * w), 1 + .064 * min(1, 1.6 * w), 1 + .25 * w)) if name == "band" else dict(move=(0, 0, .055 * min(1, 1.8 * w)))) for t, w in beat], ease=False)


def hose(P, r):
    K.tube(P, r, "pipe", 7, 7)
    for i in range(1, 5):
        a, b = spline(P, i / 5), spline(P, i / 5 + .02)
        K.ring(a, r, r * .34, "pipe", b - a, 6, 3)


def shrine():
    x, y = 5.02, -.30
    with rise(K, sub("shrine", "h", (x, y, 0)), .16, .32, 4.3, new=False):
        K.box((x + .02, y, 1.62), (.62, .62, 1.86), "brick", .04)
        K.box((x - .32, y, 1.95), (.60, .44, 2.3), "brick", .04)    # tied into the arch
        K.box((x, y, 2.98), (.46, .46, .22), "coping", .04)
        K.box((x, y, 3.14), (.34, .34, .20), "copper", .03)
    with rise(K, sub("chapel", "h", (x, y, 0)), .20, .34, 3.5, new=False):
        K.box((x + .20, y, 1.50), (.62, 1.02, 1.50), "brick", .03)  # low chapels in the corners
        K.box((x + .20, y, 2.27), (.74, 1.14, .10), "coping", .025)
        for s in (-1, 1):
            with K.at(T(x + .515, y + s * .365, 1.62), ry(90)):
                frame(K, .46, .20, "coping", "void", rim=.04, d=.07, floor=.01)
    for k, (px, turn, reach) in enumerate(((x + .10, 0, .86), (x - .02, 90, 1.06), (x - .02, -90, 1.06))):
        with rise(K, sub(f"wall{k}", "h", (px, y, 0)), .26 + .04 * k, .38 + .04 * k, 4.1, new=False):
            buttress(px, y + .012 * turn / 90, turn, reach)          # (two of them would share their inner corners)
    with sprout("cube", "h", (x, y, 3.25), .46, .56):
        cube((x, y, 3.53), .56)
        skull_lo(K, (x + .30, y, 3.50), .40, "bone", "void", (1, 0, 0), "bone")


def growth(rnd):
    """Cords of flesh creeping from the plinth up the arch and over the shrine."""
    with sprout("cords", "h", (4.75, -.35, .78), .82, .94):
        for k in range(4):
            q0, turn, ph = .14 + .015 * k, rnd.uniform(.5, .9), 1.6 * k
            P = []
            for i in range(8):
                f = ph + i * turn
                P.append(fr(q0 + .022 * i + .006 * k) @ Vector((spow(cos(f), .6) * (R + .03), spow(sin(f), .6) * (H + .03), 0)))
            K.tube(P, [.085, .08, .075, .07, .06, .05, .035, .008], "flesh", 5, 16)
        for a, b, c, d in (((4.45, -1.2, .76), (4.62, -.80, .84), (4.70, -.56, 1.25), (4.72, -.55, 1.95)), ((4.50, .70, .76), (4.66, .32, .84), (4.72, -.02, 1.35), (4.76, -.04, 2.2)),
                           ((5.95, .55, .76), (5.70, .32, .82), (5.60, .26, 1.2), (5.58, .24, 1.8)), ((6.0, -1.0, .76), (5.75, -.90, .82), (5.62, -.86, 1.15), (5.58, -.84, 1.7))):
            K.tube([a, b, c, d], [.07, .085, .06, .008], "flesh", 5, 8)


def half():
    K.part(f"h_{SD}", (4.30, BY, 0))
    K.key("build", f"h_{SD}", (0, {}), (BT, {}))                    # (there from the start: its pieces come one by one)
    K.key("door", f"h_{SD}", (0, {}), (.75, dict(move=(.42, 0, 0), turn=5 * SG, axis=(0, 1, 0))), (.9, dict(move=(.42, 0, 0), turn=5 * SG, axis=(0, 1, 0))))
    stones()
    vertebrae()
    for (x, z, kind), (spike, lift) in zip(HOLD, ((.74, .16), (.82, 0), (.98, -.05), (1.05, -.06), (1.05, -.10), (0, 0), (0, 0))):
        strap(x, z) if kind else clasp(x, z, spike, lift)
    rack()
    plinth()
    shrine()
    growth(random.Random(8))


for SD, SG in ((0, 1), (1, -1)):
    with K.at(T(.08, BACK_Y, 0), *([MIRROR_X] if SD else [])):
        half()


# ---- the lid on the shaft: the game cuts a hole of 7.57 x 13 m, 6 m deep, into the ground at the middle of this building (FloorCutout of the Ork workshop's lift) ----------
with rise(K, "piece_lid", .0, .08, 1.3):
    K.box((0, 0, -.22), (5.50, 9.20, .44), "joint", 0)
    for sx in (-1, 1):
        K.box((sx * 2.72, 0, -.19), (.34, 9.50, .50), "copper", 0)
        K.box((0, sx * 4.60, -.19), (5.08, .34, .50), "copper", 0)
    for i in range(5):
        K.box((0, -3.1 + 1.55 * i, -.20), (5.06, .30, .46), "arch", 0)


# ---- the warp light: flat discs under the ground between the feet; carried out, stood up and made large by the clips, always turning ----------
MID = (0, BACK_Y + Y, K.lo.z + .002)


def swirl(R, forge=(255, 76, 10), glow=(255, 170, 84)):
    """Material "swirl": arms of fire round the middle of the discs (radius R), embers between them, a bright heart, burnt out towards the torn edge. Only the two hues of fires()."""
    dark, deep = tuple(x * .30 for x in forge), tuple(x * .13 for x in forge)

    def f(n, l, col):
        s = Sh(n, l)
        q = 2.75 / R
        x, y = s.mul(s.add(s.x, -MID[0]), q), s.mul(s.add(s.y, -MID[1] - 150), q)          # (SKit._bake paints what is hidden at rest 150 further back)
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
    K.mat("swirl", forge, rough=1.0, bump=0, glow=1.0, dirt=0, wear=0, extra=f)
    t = K.mats[K.mat_index["swirl"]].node_tree                      # it shines and takes no light: the sun would draw the folds of the thin disc on it
    b = t.nodes["Principled BSDF"].inputs["Base Color"]
    t.links.remove(b.links[0]); b.default_value = srgb(deep)


swirl(2.0)


def whirl(name, seed, way, lift, r=2.0, n=34):
    """A torn disc, hollow like a funnel, 12 mm thick at rest (the clips stretch it), on a mover that turns in the idle clip; name + "c" carries it."""
    K.part(name + "c", MID)
    K.mover(name, MID, turns=way, seconds=10)
    K.under(name, name + "c")
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    E, A = [], []
    for i in range(n):                                              # tongues of different length, bent the way it turns
        a = 2 * pi * i / n
        t = max(0, sin(4 * a + ph[0] + .9 * sin(a + ph[1]))) ** 3 * .16 + max(0, sin(9 * a + ph[2] + 1.3 * sin(2 * a + ph[3]))) ** 2 * .11
        E.append(r * (.80 + t + rnd.uniform(-.018, .018))); A.append(a + way * 1.1 * t)
    def P(k, z, e=1.0):
        R = [(r * .80 * (1 - e) + E[i] * e) * k for i in range(n)]
        return [(MID[0] + R[i] * cos(A[i]), MID[1] + R[i] * sin(A[i]), MID[2] + lift + z) for i in range(n)]
    with K.on(name):
        K.loft([P(.06, 0, 0), P(.50, .0048, .15), P(1, .0112), P(.985, .012), P(.80, .0102, .5), P(.50, .0060, .15), P(.20, .0024, 0), P(.05, .0014, 0)], "swirl")
    K.aside |= {name, name + "c"}


whirl("tear", 4, 1, 0); whirl("small", 7, 1, .0004); whirl("pool", 9, -1, .0008)      # (one above the other: points in the same place would be joined)


def stand(r, z, y=0.0, of=1.88, thick=75):
    """Upright in the plane of the arch, radius r, its middle at height z."""
    return dict(move=(0, y, z - K.lo.z), turn=90, axis=(1, 0, 0), size=(r / of, r / of, thick))


def lie(r, y=-1.05, of=1.88, z=.08):
    """Flat on the ground before the arch."""
    return dict(move=(0, y - (BACK_Y + Y), z - K.lo.z), size=(r / of, r / of, 12))


K.key("door", "tearc", (0, {}), (.04, stand(.05, .4)), (.62, stand(3.3, 3.30)), (.9, stand(3.60, 3.52)))
K.key("door", "poolc", (0, {}), (.04, lie(.05)), (.70, lie(3.2)), (.9, lie(3.5)))
K.key("work", "smallc", *[(.75 * k, stand(2.25 + .25 * (k % 2), 3.45, -.45)) for k in range(9)])
off = dict(size=NO)
K.key("build", "poolc", (0, lie(.02)), (.005 * BT, lie(.02)), (.08 * BT, lie(3.4)), (.80 * BT, lie(3.4)), (.90 * BT, lie(.02)), (.91 * BT, off), (.96 * BT, off), (.965 * BT, {}))
K.key("build", "tearc", (0, off), (.85 * BT, off), (.855 * BT, stand(.03, .4)), (.93 * BT, stand(3.5, 3.45)), (.98 * BT, stand(.03, 3.4)), (.985 * BT, off), (.995 * BT, {}))
P = {}
for f in K.bm.faces:
    k = K.mats[f.material_index].name; P[k] = P.get(k, 0) + len(f.verts) - 2
print("GATE info", sorted(P.items(), key=lambda q: -q[1]))
finish(K, tris=(3000, 45000))
