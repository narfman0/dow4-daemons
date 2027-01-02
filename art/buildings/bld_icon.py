"""Chaos Daemons icon: shrine of four howling skulls between pale fins, a black needle with two floating crowns of thorns on it."""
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


K = S("daemons", "bld_icon")
palette(K, "void")


def ivory(n, l, col):
    s = Sh(n, l)
    return s.mix(s.ramp(s.noise(3, 6, s.warp(.3, 2.5)), .50, .64, 0, .75), col, (120, 96, 84))


def hide(n, l, col):                                                # pitted, veined skin of the fins
    s = Sh(n, l)
    HEIGHT["hide"] = s.cells(9, "F1", s.warp(.1, 5))
    col = s.mix(s.ramp(s.cells(9, "F1", s.warp(.1, 5)), .10, .02, 0, .5), col, (70, 54, 48))
    return s.mix(s.ramp(s.noise(3, 5), .52, .66, 0, .7), col, (92, 74, 66))


def rot(n, l, col):
    s = Sh(n, l)
    col = s.mix(s.ramp(s.noise(3.2, 6, None, .6), .46, .62, 0, .85), col, (58, 54, 42))
    return s.mix(s.ramp(s.z, 1.35, .75, 0, .7), col, (40, 37, 31))


K.mat("dark", (44, 39, 36), (30, 28, 26), (92, 82, 74), rough=.8, scale=2, bump=.6, wear=1.0)
K.mat("stone", (166, 149, 134), (122, 105, 93), (218, 204, 190), rough=.7, scale=1.8, bump=.3, wear=1.0, extra=ivory)
K.mat("rib", (160, 143, 132), (120, 103, 94), (210, 192, 180), rough=.65, scale=2.5, bump=.6, wear=1.0, extra=hide)
relief(K, "rib", HEIGHT["hide"], .03, .8)
K.mat("face", (164, 142, 130), (116, 95, 85), (216, 196, 182), rough=.55, scale=2, bump=.4, wear=1.0, extra=ivory)
K.mat("trim", (200, 164, 144), (150, 112, 95), (236, 210, 194), rough=.45, scale=2.5, bump=.35, wear=1.0)
K.mat("wall", (168, 128, 106), (116, 82, 66), (218, 182, 160), rough=.6, scale=2, bump=.5, wear=1.0)
K.mat("skull", (130, 123, 98), (78, 73, 58), (200, 192, 158), rough=.45, scale=2, bump=.5, wear=1.0, extra=rot)
K.mat("tooth", (196, 150, 104), (130, 84, 54), (232, 206, 164), rough=.4, scale=3)
K.mat("eye", (170, 26, 22), glow=.45, wear=0, dirt=0)
K.mat("black", (42, 41, 41), (30, 30, 30), (128, 126, 124), rough=.35, metal=.3, scale=1, bump=.1, dirt=.3, wear=1.0)
K.mat("crown", (110, 24, 24), (70, 16, 16), (178, 64, 56), rough=.45, scale=4, bump=.6, wear=1.0)
K.mat("barb", (92, 90, 88), (58, 56, 54), (176, 174, 170), rough=.35, metal=.35, scale=4, wear=1.0)
M = dict(dark="dark", stone="stone", rib="rib", face="face", trim="trim", wall="wall", skull="skull", void="void", tooth="tooth", eye="eye", black="black", barb="barb")

fires(K, k=2.5)
LIT.add("eye")

# ---- going up: a bud of four petals opens, fins and skulls grow round the core, the needle turns out of it, the crowns float down ----------------------------
K.part("low_way", (0, -.02, 3.05)); K.part("top_way", (0, -.02, 5.33))        # the crowns go on turning while these bring them down
K.mover("low", (0, -.02, 3.05), turns=1, bob=.10, seconds=24)
K.mover("top", (0, -.02, 5.33), turns=-1, bob=.10, seconds=24)
K.under("low", "low_way"); K.under("top", "top_way")
for n, a, b, h in (("low_way", .64, .77, 2.6), ("top_way", .85, .94, 1.7)):
    K.key("build", n, (0, dict(move=(0, 0, h), size=NO)), (a * BT, dict(move=(0, 0, h), size=NO)), ((a * .7 + b * .3) * BT, dict(move=(0, 0, h * .85), size=1.15)), (b * BT, {}))


def cell(c):
    """Which piece of the shrine a solid belongs to."""
    x, y, z = c.x + .015, c.y + .02, c.z
    r, a = sqrt(x * x + y * y), degrees(atan2(y, x))
    k = round(a / 90) % 4
    if z < 2.5 and r > .55 and abs(a - 90 * round(a / 90)) > 24 and not (r < 1.25 and abs(z - .42) < .04) and z > -.1:
        if r < 1.45 or z > .1:
            return "fin", int(a // 90) % 4
    if z < .36 and 1.3 < r and not abs(r - 1.53) < .03:
        return "petal", k
    if z < .2:
        return "drum", 0
    if abs(z - .42) < .04:
        return "torus", 0
    if r > .45 and z < 1.9:
        return "skull", k
    if 1.9 < z < 2.1 and r < .1:
        return "collar", 0
    return ("core", 0) if z < 2.3 else ("blades", 0) if z < 4.3 else ("spire", 0)


def grown(part, c, m):
    """Times and ways of the pieces."""
    kind, k = c
    a = {"drum": .0, "petal": .03 + .03 * k, "torus": .13, "core": .20, "fin": .24 + .045 * k, "skull": .44 + .035 * k, "collar": .52, "blades": .54, "spire": .76}[kind]
    d = {"drum": .09, "petal": .17, "torus": .10, "core": .14, "fin": .12, "skull": .11, "collar": .06, "blades": .12, "spire": .09}[kind]
    key = lambda *ks: K.key("build", part, (0, ks[0][1]), *[((a + d * t) * BT, v) for t, v in ks])
    pivot = lambda *p: K.movers[part].update(pivot=Vector(p))
    if kind == "petal":                                             # comes up closed like a bud and lays itself down
        n = Vector((cos(k * pi / 2), sin(k * pi / 2), 0))
        ax = (-n.y, n.x, 0)
        pivot(n.x * 1.30, n.y * 1.30, -.1)
        key((0, dict(move=(0, 0, -2.1), turn=-78, axis=ax)), (.5, dict(turn=-78, axis=ax)), (1, dict(axis=ax)))
    elif kind in ("skull", "collar", "spire"):
        pivot(*((m.x * .3, m.y * .3, 1.1) if kind == "skull" else (0, -.02, 1.9) if kind == "collar" else (0, -.02, 4.45)))
        key((0, dict(size=NO)), (.75, dict(size=1.08)), (1, {}))
    elif kind == "blades":                                          # turns up out of the core
        pivot(-.015, -.02, 3.4)
        low = dict(move=(0, 0, -2.75), size=(.72, .72, 1), turn=135)
        K.key("build", part, (0, dict(low, move=(0, 0, -5.4))), (.42 * BT, dict(low, move=(0, 0, -5.4))), (.50 * BT, low), (a * BT, low), ((a + d) * BT, {}))
    else:
        key((0, dict(move=(0, 0, {"drum": -1.1, "torus": -1.3, "core": -3.2, "fin": -3.1}[kind]))), (1, {}))


LIGHTS(K, "lamp", .945)
with K.at(T(-.015, -.02, 0)):
    with lamps(K, "lamp"), cut(K, "s", cell, lambda p, c, m: todo.append((p, c, m))):
        todo = []
        shrine(K, "icon", M, 1500, (1.10, .78, 1.0), (.42, .72))
    with K.on("low"):
        thorn_ring(K, .82, .075, 3.05, "crown", "barb", 16, 36, .58)
    with K.on("top"):
        thorn_ring(K, .46, .055, 5.33, "crown", "barb", 16, 28, .40, .02)
    # ---- study: fire breathes in the four maws and in the collar and climbs the blades of the needle; at rest all of it lies inside the core and the blades ----
    for k, Q in enumerate(radial(4)):
        with K.at(Q):
            n = f"maw{k}"
            K.part(n, (0, -.34, .86))
            K.key("study", n, *[(s, dict(move=(0, -.40 - .06 * q, 0), size=.80 + .25 * q)) for s, q in ((0, 0), (3, 1), (6, 0))])
            with K.on(n):
                K.ball((0, -.34, .86), (.26, .11, .30), "forge", 12, 6)
                K.ball((0, -.40, .84), (.15, .10, .19), "glow", 10, 5)
            K.aside.add(n)
        with K.at(Q, rz(45)):
            n = f"vein{k}"
            K.part(n, (.385, 0, 3.28))
            K.key("study", n, *[(s, dict(move=(.115, 0, 0), size=(1, 1, .25 + .75 * q))) for s, q in ((0, 0), (1, .15), (4, 1), (6, 0))])
            with K.on(n):
                K.box((.38, 0, 3.84), (.05, .18, 1.16), "rift", 0, ry(-4.3))
                K.box((.395, 0, 3.80), (.04, .07, 1.00), "glow", 0, ry(-4.3))
            K.aside.add(n)
    K.part("well", (0, 0, 1.9))
    K.key("study", "well", *[(s, dict(move=(0, 0, .12 + .05 * q), size=(.9 + .1 * q, .9 + .1 * q, 1))) for s, q in ((0, 0), (3, 1), (6, 0))])
    with K.on("well"):
        K.cyl((0, 0, 1.86), (0, 0, 1.93), .475, "glow", n=20, bevel=.01)
    K.aside.add("well")
for q in todo:
    grown(*q)
tally(K)
finish(K, tris=(2000, 15000))
