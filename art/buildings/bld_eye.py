"""Chaos Daemons eye: a floating eye of flesh with six great horns, a trailing nerve and three hooked chains. Follows the old skeleton
(the eye bobs, nerve and chains swing), so every part is built in the rest pose and carried into the shown one."""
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


class EyeKit(S):
    def _rig(self, ob, bone):
        """The kit ties a point to one bone, which kinks the nerve at every joint: share its points between neighbours."""
        super()._rig(ob, bone)
        ys = [REST[b].y for b in NERVE] + [1.68]
        mid = [(a + b) / 2 for a, b in zip(ys, ys[1:])]
        for i, b in enumerate(self.bones):
            if b not in NERVE:
                continue
            for k in np.nonzero(bone == i)[0]:
                k = int(k)
                y = ob.data.vertices[k].co.y
                j = max([n for n, m in enumerate(mid) if m <= y] or [0])
                t = min(max((y - mid[j]) / (mid[j + 1] - mid[j]), 0), 1) if j + 1 < len(mid) else 0
                ob.vertex_groups[b].remove([k])
                ob.vertex_groups[NERVE[j]].add([k], 1 - t, "REPLACE")
                if t > 0:
                    ob.vertex_groups[NERVE[j + 1]].add([k], t, "REPLACE")


K = EyeKit("daemons", "bld_eye")
K.clips = list(K.clips)
REST = {b.name: (K.arm.matrix_world @ b.matrix_local).translation.copy() for b in K.arm.data.bones}
HEAT = {}


def meatskin(n, l, col):
    s = Sh(n, l)
    v = s.noise(9, 6, s.warp(.06, 9), 1.0)
    HEAT["v"] = v
    col = s.mix(s.ramp(v, .50, .62, 0, .85), col, (46, 14, 17))
    return s.mix(s.ramp(v, .42, .32, 0, .7), col, (186, 52, 44))


def pitted(n, l, col):
    s = Sh(n, l)
    v = s.cells(26, "F1", s.warp(.03, 12))
    HEAT["p"] = v
    return s.mix(s.ramp(v, .28, .62, 0, .8), col, (54, 18, 19))


def fire(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(16, 4), .40, .62), (214, 104, 20), (248, 190, 56))


K.mat("skin", (142, 28, 28), (84, 19, 21), (196, 70, 60), rough=.58, scale=5, bump=.5, wear=.8, extra=meatskin)
relief(K, "skin", HEAT["v"], .012, .9)
K.mat("horn", (112, 32, 31), (68, 22, 23), (188, 80, 70), rough=.55, scale=6, bump=.4, wear=1.0, extra=pitted)
relief(K, "horn", HEAT["p"], .010, .9)
K.mat("nerve", (138, 46, 45), (90, 28, 30), (196, 96, 86), rough=.55, scale=7, bump=.6, wear=.8)
K.mat("thorn", (92, 28, 28), (54, 19, 20), (176, 78, 68), rough=.45, scale=8, wear=1.0)
K.mat("lash", (60, 16, 18), (40, 14, 15), (150, 40, 32), rough=.45, scale=10, wear=1.0)
K.mat("iris", (244, 170, 50), rough=.25, glow=.6, wear=0, dirt=0, extra=fire)
K.mat("rim", (196, 58, 22), (150, 32, 18), rough=.3, glow=.45, wear=0, dirt=0)
K.mat("pupil", (46, 12, 14), (32, 10, 12), rough=.15, wear=0, dirt=0)
K.mat("glint", (250, 240, 214), rough=.2, glow=.5, wear=0, dirt=0)
K.mat("chain", (92, 74, 76), (52, 38, 40), (164, 152, 150), rough=.5, metal=.35, scale=9, bump=.7, wear=1.0)
C = Vector((0, .015, 1.63))
fires(K, k=12)

# ---- the stages: the old skeleton and its idle clip stay (SKit._rig does that for a model that "aims"), every piece hangs on the bobbing eye ----------------
K.aim = ["bone02"]


def piece(name, pivot, *keys, over="bip01", of=()):
    """A part that goes along with the old bone `over`, built like its neighbours in the rest pose; `of` = old bones that hang on it from now on. keys = (share of the construction, ...)."""
    K.part(name, pivot)
    K.pose[name] = K.pose[over]
    K.under(name, over)
    for b in of:
        K.under(b, name)
    K.key("build", name, (0, keys[0][1]), *[(a * BT, k) for a, k in keys])
    return name


def swell(name, pivot, a, b, **k):
    return piece(name, pivot, (a, dict(size=NO)), (a * .3 + b * .7, dict(size=1.07)), (b, {}), **k)


swell("ball", (0, .015, 1.42), .26, .48)
piece("iris", (0, -.28, 1.62), (.47, dict(move=(0, .20, 0), size=NO)), (.52, dict(move=(0, .05, 0), size=(1, 1, .02))), (.86, dict(size=(1, 1, .02))), (.90, dict(size=(1, 1, .30))), (.92, dict(size=(1, 1, .18))), (.97, {}))
piece("lids", (0, -.27, 1.62), (.48, dict(size=NO)), (.52, {}))
swell("thorns", C, .70, .82)
swell("nerve", (0, .22, 1.60), .36, .60, of=["bone02"])
for i, (b, x, y) in enumerate((("bone28", -.18, .10), ("bone15", -.015, -.10), ("bone22", .15, .0))):
    low = dict(move=(0, 0, -1.25))
    piece(f"chain{i}", (x, y, 1.38), (.0 + .05 * i, low), (.20 + .05 * i, {}), of=[b])
for i in range(6):
    swell(f"horn{i}", ((.20, .05, 1.52), (.18, .04, 1.66), (.11, .05, 1.74))[i % 3], .50 + .05 * (i % 3) + .02 * (i // 3), .62 + .05 * (i % 3) + .02 * (i // 3))
    if i > 2:
        K.movers[f"horn{i}"]["pivot"].x *= -1
# study: a ring of fire in the iris and burning veins over the ball; at rest both are inside the flesh
for n in ("halo", "flare"):
    K.part(n, C)
    K.pose[n] = K.pose["bip01"]
    K.under(n, "bip01")
    K.key("build", n, (0, dict(size=NO)), (.97 * BT, dict(size=NO)), (.975 * BT, {}))
    K.aside.add(n)
K.key("study", "halo", *[(s, dict(move=(0, -.290 - .006 * q, -.01), size=(.97 + .11 * q, 1, .97 + .11 * q))) for s, q in ((0, 0), (3, 1), (6, 0))])
K.key("study", "flare", *[(s, dict(size=q)) for s, q in ((0, 1.160), (3, 1.195), (6, 1.160))])

def veins():
    """Laid on the finished skin of the ball (shown pose), then drawn in towards its middle."""
    ball = surface(K, START)
    M, rnd = K.pose["bip01"], random.Random(7)
    m = M @ C
    for i in range(12):
        a, P = 2 * pi * (i + .5 + rnd.uniform(-.2, .2)) / 12, []
        for j in range(5):
            r = .235 + .062 * j * (1.25 if abs(cos(a)) > .7 else 1)
            w = a + (.11 if j % 2 else -.07) * (j > 0) + rnd.uniform(-.05, .05)
            o = M @ Vector((r * cos(w), -.60, 1.62 + r * .92 * sin(w)))
            d = (M @ Vector((r * .55 * cos(w), .0, 1.62 + r * .55 * sin(w))) - o).normalized()
            hit = ball.ray_cast(o, d)[0]
            if hit is None:
                break
            P.append(m + (hit - m) / 1.19)
        if len(P) > 2:
            with K.on("flare"):
                K.tube(P, [.0115 * (1 - q / (len(P) - 1)) ** .7 + .003 for q in range(len(P))], "forge", 4, len(P) - 1)


START = len(K.bm.faces)
with K.on("ball"), K.at(K.pose["bip01"]):
    # ---- the ball: pointed at the corners, folds of flesh round the opening
    P = [("ball", C, (.36, .315, .312)), ("limb", [(-.455, .0, 1.60), (-.28, .0, 1.62), (0, .02, 1.63), (.28, .0, 1.62), (.455, .0, 1.60)], [.055, .20, .27, .20, .055])]
    for a in range(0, 360, 20):                                     # swollen lid
        r = radians(a)
        q = radians(a + 20)
        p = [Vector((.215 * cos(t) * (1 + .12 * abs(cos(t))), -.272 + .03 * abs(cos(t)), 1.62 + .195 * sin(t))) for t in (r, (r + q) / 2, q)]
        P.append(("limb", p, [.032, .038, .032]))
    P.append(("cut", (0, -.42, 1.62), (.160, .20, .155)))
    K.organic(P, "skin", voxel=.017, tris=2480, bumps=.013, bump_size=.075, smooth=1)
    with K.at(K.pose["bip01"].inverted()):
        veins()
    with K.on("iris"):
        N = 28                                                          # the iris: a dome in rings, the pupil sunk in it
        prof = [(.175, -.215, "rim"), (.168, -.275, "rim"), (.150, -.297, "rim"), (.143, -.306, "iris"), (.105, -.322, "iris"), (.066, -.330, "iris"), (.060, -.323, "pupil"), (.035, -.318, "pupil"), (.004, -.316, "pupil")]
        K.loft([[(r * cos(2 * pi * i / N), y, 1.62 + r * sin(2 * pi * i / N)) for i in range(N)] for r, y, _ in prof], [m for _, _, m in prof[1:]], caps=(True, True))
        for x, z, r in ((-.05, 1.525, .022), (-.018, 1.512, .012)):
            K.ball((x, -.312, z), (r, .012, r * .8), "glint", 7, 4)
    with K.on("lids"):
        rnd = random.Random(2)
        for i in range(26):                                             # dark lashes of flesh reaching over the fire
            a = 2 * pi * i / 26 + rnd.uniform(-.05, .05)
            r0, r1 = rnd.uniform(.115, .138), rnd.uniform(.205, .235)
            K.tube([(r1 * cos(a), -.240, 1.62 + r1 * sin(a)), (.178 * cos(a), -.312, 1.62 + .178 * sin(a)), (r0 * cos(a), -.317, 1.62 + r0 * sin(a))], [.012, .014, .003], "lash", 5, 3)
    for x, y, z, r in ((-.37, -.10, 1.60, .055), (-.35, -.13, 1.53, .035), (.37, -.10, 1.53, .05), (.36, -.12, 1.60, .032), (-.31, -.14, 1.47, .028)):
        K.ball((x, y, z), r, "skin", 8, 5)                          # boils
    # ---- six great horns with a frilled root
    for q in (-1, 1):
        for m, (B, r) in enumerate(((((.27, .06, 1.49), (.42, .03, 1.45), (.57, -.12, 1.53), (.69, -.32, 1.69), (.75, -.45, 1.88)), .115), (((.24, .04, 1.68), (.36, .02, 1.72), (.48, -.09, 1.83), (.54, -.26, 1.98), (.525, -.42, 2.12)), .105),
                     (((.14, .05, 1.80), (.22, .05, 1.90), (.325, -.04, 2.01), (.35, -.18, 2.12), (.275, -.32, 2.21)), .098))):
          with K.on(f"horn{m + (0 if q > 0 else 3)}"):
            n, L = 13, []
            Q = [spline(B, i / n) for i in range(n + 1)]
            for i, c in enumerate(Q):
                d = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized()
                u = (Vector((0, -1, 0)) + d * d.y).normalized(); w = d.cross(u)
                t = i / n
                k = r * (1 - t) ** .75 * (1 + .07 * (i % 2) * (1 - t)) + .002
                L.append([Vector((q * p.x, p.y, p.z)) for p in (c + (u * cos(2 * pi * j / 9) * .85 + w * sin(2 * pi * j / 9)) * k * (1 + .10 * noise.noise((j * 1.3, i * .7, r * 90))) for j in range(9))])
            K.loft(L, "horn")
            d = (Q[3] - Q[1]).normalized(); c = Q[2]
            for j in range(7):                                      # flaps of skin where it breaks out
                a = 2 * pi * j / 7
                u = (Vector((0, -1, 0)) + d * d.y).normalized(); w = d.cross(u)
                o = u * cos(a) + w * sin(a)
                p0, p1, p2 = c - d * .09 + o * r * .80, c + o * r * .98, c + d * .075 + o * r * .93
                K.tube([(q * p.x, p.y, p.z) for p in (p0, p1, p2)], [.034, .030, .004], "skin", 5, 3)
    # ---- small thorns, standing out from the ball
    for x, y, z, L in ((-.225, -.165, 1.38, .16), (-.245, .055, 1.355, .19), (-.195, .375, 1.625, .17), (-.18, .25, 1.43, .20), (-.135, .225, 1.89, .16), (-.13, .055, 1.975, .18), (-.115, -.16, 1.945, .18), (-.02, -.165, 1.30, .20),
                       (-.02, .055, 1.27, .21), (-.01, .25, 1.365, .21), (-.005, .25, 1.905, .18), (-.005, -.16, 1.96, .18), (-.005, .055, 2.0, .19), (.11, -.16, 1.945, .18), (.12, .055, 1.975, .18), (.14, .225, 1.89, .16), (.18, .25, 1.435, .20),
                       (.175, .38, 1.62, .17), (.22, -.165, 1.39, .16), (.245, .055, 1.365, .19)):
        m = Vector((x, y, z))
        d = (m - C).normalized()
        with K.on("thorns"):
            K.spike(m - d * L * .55, m + d * L * .5, .021, "thorn", (0, 0, .0), 5, 3)
    with K.on("halo"):
        n = 16
        L = [[(r * cos(2 * pi * i / n), y, 1.63 + r * sin(2 * pi * i / n)) for i in range(n)] for r, y in ((.064, -.020), (.072, -.034), (.108, -.030), (.142, -.016), (.190, .010), (.100, .025), (.064, -.020))]
        K.loft(L, ["glow", "glow", "rift", "forge", "forge", "forge"], caps=(False, False))


def bend(path, radii, bones, mat, n=9, wob=0.0):
    """Tube in the rest pose whose rings each follow the bone nearest along the chain."""
    k, L = len(path) - 1, []
    m = len(radii) - 1
    Q = [spline(path, i / m) for i in range(m + 1)]
    start = len(K.bm.verts)
    for i, c in enumerate(Q):
        d = (Q[min(i + 1, m)] - Q[max(i - 1, 0)]).normalized()
        u = (Vector((0, 0, 1)) - d * d.z).normalized(); w = d.cross(u)
        L.append([c + (u * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * radii[i] * (1 + wob * noise.noise((j * 1.7, i * .9, 3))) for j in range(n)])
    with K.on(bones[0]):
        K.loft(L, mat)
    for b in bones:
        if b not in K.bones:
            K.bones.append(b)
    K.bm.verts.ensure_lookup_table()
    for v in list(K.bm.verts)[start:]:
        b = nearest(v.co, bones)
        v[K.lay] = K.bones.index(b)
        v.co = K.pose[b] @ v.co


def nearest(p, bones):
    """The bone whose stretch (its root to the next root) holds p; the pieces hang along the chain."""
    ax = (REST[bones[-1]] - REST[bones[0]]).normalized()
    t = p.dot(ax)
    best = bones[0]
    for b in bones:
        if REST[b].dot(ax) <= t + 1e-4:
            best = b
    return best


NERVE = [f"bone0{i}" for i in range(2, 10)]
n = 30
bend([(0, .24, 1.60), (0, .55, 1.60), (0, .95, 1.605), (0, 1.35, 1.615), (0, 1.54, 1.655), (0, 1.63, 1.74)],
     [(.088 if i else .11) * (1 - (i / n)) ** .8 * (1 + .09 * (i % 2)) + .003 for i in range(n + 1)], NERVE, "nerve", 9, .12)
for q in (-1, 1):
    for y, l in ((.49, .15), (.69, .14), (.90, .125), (1.10, .115), (1.29, .09)):
        b = nearest(Vector((0, y, 1.6)), NERVE)
        with K.on(b), K.at(K.pose[b]):
            K.spike((q * .045, y, 1.605), (q * (.05 + l * .62), y + l * .75, 1.63), .020, "thorn", (0, 0, 0), 5, 3)
        with K.on(b), K.at(K.pose[b]):
            K.spike((0, y + .05, 1.66 - (y - .5) * .02), (0, y + .05 + l * .6, 1.60 + .13 - (y - .5) * .05), .018, "thorn", (0, 0, 0), 5, 2)


def one_link(c, h, w, r, turn, mat, tilt=0):
    """A forged link, h high round the point c."""
    n, ns = 10, 5
    with K.at(T(*c), rz(turn), rx(tilt)):
        Q = []
        for j in range(n):
            t = 2 * pi * j / n + pi / n
            Q.append(Vector(((w / 2 - r) * cos(t), 0, (w / 2 - r) * sin(t) + math.copysign(h / 2 - w / 2, sin(t)))))
        L = []
        for j in range(n):
            d = (Q[(j + 1) % n] - Q[j - 1]).normalized()
            o = Vector((d.z, 0, -d.x))
            L.append([Q[j] + (o * cos(2 * pi * q / ns) + Vector((0, 1, 0)) * sin(2 * pi * q / ns)) * r for q in range(ns)])
        K.loft(L + [L[0]], mat, caps=(False, False))


CHAINS = [([f"bone{i}" for i in range(28, 33)], (-.18, .10), (1.28, 1.125, .97), .80, 60),
          ([f"bone{i}" for i in range(22, 28)], (-.015, -.10), (1.28, 1.125, .97, .81, .66), .49, -90),
          ([f"bone{i}" for i in range(15, 22)], (.15, .0), (1.305, 1.15, .99, .84), .66, -90)]
print("GATE info rest", {b: [round(x, 2) for x in REST[b]] for c in CHAINS for b in c[0]})
for bones, (x, y), zs, zh, face in sorted(CHAINS, key=lambda c: 0):
    # which chain of bones hangs here: the one whose first root is nearest
    bones = min((c[0] for c in CHAINS), key=lambda b: (REST[b[0]].xy - Vector((x, y))).length)
    for i, z in enumerate(zs):
        b = nearest(Vector((x, y, z + .05)), bones)
        with K.on(b), K.at(K.pose[b]):
            one_link((x, y, z), .245, .125, .024, 90 * (i % 2) + 20, "chain")
    b = nearest(Vector((x, y, zh + .05)), bones)
    with K.on(b), K.at(K.pose[b], T(x, y, zh), rz(face)):           # meat hook
        K.ring((0, 0, .10), .045, .020, "chain", (0, 1, 0), 9, 5)
        K.tube([(0, 0, .06), (0, 0, -.03), (.02, 0, -.11), (.085, 0, -.145), (.145, 0, -.10), (.155, 0, -.04)], [.026, .026, .028, .026, .017, .003], "chain", 7, 14)
tally(K)
finish(K, tris=(2000, 12000))
