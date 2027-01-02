"""Chaos Daemons listening post: a rough obelisk of dark rock with a brass wheel of chaos and a ram's skull on every side and a ruby in its tip."""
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


K = S("daemons", "bld_listening_post")
palette(K, "void")
furstone(K, "rock", (74, 64, 55), pale=(134, 119, 103), fine=28, snow=(-1.5, 2.6))
furstone(K, "ledge", (124, 114, 103), (92, 82, 72), (176, 168, 157), (80, 71, 63), fine=28, contrast=.5)
K.mat("brass", (186, 176, 112), (134, 120, 68), (240, 234, 178), rough=.4, metal=.3, scale=3, bump=.4, wear=1.0)
K.mat("tip", (142, 134, 130), (92, 82, 80), (222, 214, 208), rough=.35, metal=.3, scale=4, wear=1.0)


def bloodied(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(6, 4), .52, .60, 0, .8), col, (150, 52, 50))


def cream(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(4, 5), .54, .66, 0, .75), col, (142, 92, 64))


K.mat("point", (164, 150, 146), (112, 84, 82), (226, 216, 212), rough=.4, metal=.2, scale=4, wear=1.0, extra=bloodied)
K.mat("bone", (204, 188, 158), (146, 112, 82), (234, 224, 202), rough=.5, scale=3, bump=.4, wear=1.0, extra=cream)
K.mat("horn", (190, 172, 146), (126, 100, 76), (232, 222, 202), rough=.5, scale=4, bump=.5, wear=1.0)
K.mat("skull", (150, 146, 142), (92, 88, 85), (212, 208, 204), rough=.5, scale=4, wear=1.0)


def ruby(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(5, 3), .40, .62), (150, 14, 40), (226, 50, 82))


K.mat("ruby", (190, 26, 56), glow=.35, wear=0, dirt=0, extra=ruby)
A, B = "rock", "ledge"
fires(K, k=7)
LIT.add("ruby")


def courses(levels, cuts, per, dz, amp, seed, chip):
    """common_daemons.hewn() in several blocks that stand on each other (cuts = heights between them): each rises turning out of the one below, on which it hangs."""
    rings, M = [], []

    def ring(z, h, r):
        out = []
        for k in range(4):
            for i in range(per):
                t = -1 + 2 * i / per
                x, y = t * h, -h
                q = Vector((x, y, z)) if k == 0 else Vector((-y, x, z)) if k == 1 else Vector((-x, -y, z)) if k == 2 else Vector((y, -x, z))
                e = 1 + amp * r * noise.fractal(q * 1.7 + Vector((seed, 0, 0)), 1.0, 2.0, 3) / h
                if i == 0:
                    e -= (chip * (.35 + max(0, noise.noise(q * 2.3 + Vector((seed * 3, 0, 0)))) * 1.6 * r)) / h * .7
                out.append(Vector((q.x * e, q.y * e, z)))
        return out
    for j, (z, h, m) in enumerate(levels):
        if j:
            z0, h0, _ = levels[j - 1]
            k = max(1, round(abs(z - z0) / dz)) if abs(z - z0) > dz * 1.2 else 1
            for i in range(1, k):
                rings.append(ring(z0 + (z - z0) * i / k, h0 + (h - h0) * i / k, 1.0)); M.append(m)
        rings.append(ring(z, h, .5)); M.append(m)
    at = [0] + [min(range(len(levels) * 9), key=lambda i: abs(rings[i][0].z - c) if i < len(rings) else 99) for c in cuts] + [len(rings) - 1]
    for n, (a, b) in enumerate(zip(at, at[1:])):
        name, z0, z1 = f"piece_block{n}", rings[a][0].z, max(r[0].z for r in rings[a:b + 1])
        K.part(name, (0, 0, z0))
        down = z1 - z0 + (.15 if n == 0 else .08)
        t, d = .01 + .100 * n, .13
        low = dict(move=(0, 0, -down), size=(.62, .62, 1), turn=(-135, 135)[n % 2]) if n else dict(move=(0, 0, -down))
        K.key("build", name, (0, low), (t * BT, low), ((t + d * .8) * BT, dict(turn=low.get("turn", 0) * .10)), ((t + d) * BT, {}))
        if n:
            K.under(name, f"piece_block{n - 1}")
        foot = [[(p.x * .992, p.y * .992, p.z - .03) for p in rings[a]]] if n else []      # (no corner in common with the block below)
        with K.on(name):
            K.loft(foot + rings[a + bool(n):b + 1], M[a + 1:b + 1])
    return len(at) - 2


LAST = courses([(-.26, 1.385, A), (1.86, 1.275, A), (1.93, 1.25, B), (2.32, .97, B), (2.35, .93, A), (2.45, .925, A), (2.46, 1.10, A), (2.52, 1.135, A), (3.22, 1.035, A), (3.25, 1.075, B), (3.30, 1.085, B), (3.44, 1.07, B),
         (3.49, 1.045, B), (3.50, 1.005, A), (6.38, .785, A), (6.41, .80, B), (6.51, .795, B), (6.55, .765, B), (6.56, .63, "void"), (6.66, .62, "void"), (6.67, .72, A), (6.73, .755, A), (8.90, .59, A), (8.97, .57, B),
         (9.27, .285, B), (9.34, .235, B), (9.33, .175, B), (9.12, .15, "void")],
               (.80, 2.35, 3.50, 5.0, 6.56, 7.90), 7, .30, .028, 2, .05)
LIGHTS(K, "lamp", .945)
with K.on("lamp"):
    K.loft([[(x * r, y * r, z) for x, y in ((-1, -1), (0, -1.12), (1, -1), (1.12, 0), (1, 1), (0, 1.12), (-1, 1), (-1.12, 0))] for r, z in ((.15, 9.05), (.155, 9.24), (.10, 9.31), (.01, 9.335))], "ruby")
with K.on(f"piece_block{LAST}"):
    for M in radial(4, 45):                                         # claws round the stone
        with K.at(M):
            K.spike((.33, 0, 9.22), (.13, 0, 9.33), .055, B, (0, 0, .06), 5, 3)


def wheel():
    """Eight-spoked wheel of chaos, local x across, y up, z out."""
    n = 32
    L = []
    for r, z in ((.355, -.03), (.355, .055), (.375, .075), (.395, .05), (.42, .05), (.44, .08), (.465, .06), (.465, -.03)):
        L.append([(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)])
    K.loft(L, "brass", caps=(False, False))
    lathe(K, [(.03, -.03), (.115, -.03), (.115, .06), (.085, .09), (.06, .075), (.045, .115), (.005, .13), (.004, .0)], "brass", 14)
    for k in range(8):
        with K.at(rz(45 * k + 90)):
            K.box((.235, 0, .02), (.27, .062, .07), "brass", 0)
            K.box((.235, 0, .055), (.27, .024, .03), "brass", 0)
            top = k == 0
            a, b = (.92, 1.32) if top else (.50, .82)
            if top:
                K.tube([(.42, 0, .02), (1.05, 0, .02)], .03, "brass", 6, 1)
            else:
                K.box((.485, 0, .02), (.09, .09, .08), "brass", 0)
            w = b - a
            K.loft([[(a + x * w, -y, .015), (a + x * w, 0, .015 + z), (a + x * w, y, .015), (a + x * w, 0, .015 - z)] for x, y, z in ((0, .028, .03), (.26, .024, .028), (.20, .10, .035), (.55, .056, .045), (1, .003, .003))], "point")
    for y, s in ((.61, .235), (.80, .22)):
        skull_lo(K, (0, y, .055), s, "skull", "void", (0, 0, 1))


def crack(P, w, mat):
    """A jagged crack along P on the local xy plane, hidden .12 under the face of the stone."""
    n = len(P) - 1
    L = []
    for i, (x, y) in enumerate(P):
        a = Vector(P[min(i + 1, n)]) - Vector(P[max(i - 1, 0)])
        u = Vector((-a.y, a.x)).normalized() * max(w * (1 - (i / n) ** 2), .006)
        L.append([(x - u.x, y - u.y, -.135), (x + u.x, y + u.y, -.135), (x, y, -.095)])
    K.loft(L, mat)


lean = degrees(atan2(1.005 - .785, 6.38 - 3.5))
FRONT = T(0, -(1.005 - (4.93 - 3.5) * .0764) - .02, 4.93), rx(90 - lean)
for k, M in enumerate(radial(4)):
    with K.at(M):
        with K.at(*FRONT):                                          # the wheel whirls out of the stone
            n = f"wheel{k}"
            a = .70 + .035 * k
            K.part(n, (0, 0, -.05))
            K.key("build", n, (0, dict(size=NO)), (a * BT, dict(size=NO, turn=-270)), ((a + .10) * BT, dict(size=1.08, turn=12)), ((a + .13) * BT, {}))
            with K.on(n):
                wheel()
        with K.at(T(0, -(.755 - (7.60 - 6.73) * .076) + .03, 7.62), rx(90 - lean)):
            n = f"ram{k}"
            a = .80 + .025 * k
            K.part(n, (0, .1, -.15))
            K.key("build", n, (0, dict(size=NO)), (a * BT, dict(size=NO)), ((a + .07) * BT, dict(size=1.07)), ((a + .10) * BT, {}))
            with K.on(n):
                ram_skull(K, "bone", "horn", "void", .96, 820)
        with K.on("piece_block2"):
            for x in (-1, 1):                                       # nails of the ledges
                K.rivets([(x * .82, -1.08, 3.365)], .045, "tip", (0, -1, 0))
        # ---- study: fire behind the spokes of the wheel, and cracks that run over the stone; at rest both lie in it ----
        n = f"glow{k}"
        K.part(n, (0, -.9, 4.93))
        with K.at(*FRONT), K.on(n):
            K.key("study", n, *[(s, dict(move=(0, 0, z))) for s, z in ((0, .105), (3, .150), (6, .105))])
            K.loft([[(r * cos(2 * pi * i / 20), r * sin(2 * pi * i / 20), z) for i in range(20)] for r, z in ((.352, -.155), (.352, -.115), (.25, -.112), (.13, -.109))], ["forge", "rift", "glow"])
            for q in (-1, 1):
                crack([(q * x, y) for x, y in ((.44, -.40), (.55, -.60), (.49, -.78), (.66, -1.00), (.59, -1.16), (.72, -1.38))], .042, "rift")
                crack([(q * x, y) for x, y in ((.45, .34), (.60, .52), (.52, .74), (.64, .92), (.56, 1.12), (.60, 1.36))], .040, "rift")
                crack([(q * x, y) for x, y in ((.62, -.94), (.72, -.84), (.70, -.66), (.77, -.52))], .026, "forge")
                crack([(q * x, y) for x, y in ((.55, .80), (.38, .96), (.34, 1.14), (.20, 1.24))], .026, "forge")
        n = f"foot{k}"
        K.part(n, (0, -1.2, .8))
        with K.at(T(0, -1.335, .80), rx(90 - 3)), K.on(n):
            K.key("study", n, *[(s, dict(move=(0, 0, z))) for s, z in ((0, .100), (3, .150), (6, .100))])
            crack([(-.05, .98), (.10, .66), (-.08, .40), (.12, .10), (-.02, -.22), (.16, -.50), (.06, -.86)], .055, "rift")
            crack([(.13, .12), (.38, .24), (.52, .08), (.80, .20), (1.05, .10)], .040, "rift")
            crack([(-.09, .38), (-.34, .22), (-.50, .36), (-.78, .16), (-1.02, .28)], .040, "rift")
            crack([(.03, -.24), (-.20, -.38), (-.28, -.60), (-.52, -.70)], .030, "forge")
            crack([(.50, .10), (.58, -.16), (.76, -.30), (.74, -.54)], .030, "forge")
        K.aside.update((f"glow{k}", f"foot{k}"))
K.part("spark", (0, 0, 8.6))                                        # the stone in the tip flares up
K.key("study", "spark", *[(s, dict(move=(0, 0, .60), size=(q, q, 1))) for s, q in ((0, .92), (3, 1.25), (6, .92))])
with K.on("spark"):
    K.loft([[(x * r, y * r, z) for x, y in ((-1, -1), (0, -1.12), (1, -1), (1.12, 0), (1, 1), (0, 1.12), (-1, 1), (-1.12, 0))] for r, z in ((.16, 8.45), (.168, 8.66), (.11, 8.73), (.01, 8.765))], "glow")
K.aside.add("spark")
tally(K)
finish(K, tris=(2000, 19100))
