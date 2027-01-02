"""Shared parts of the Chaos Daemons remakes: palette, shader patterns, small shapes. Import after kit:

    from kit import *
    from common_daemons import *
    K = DKit("daemons", "bld_hq"); palette(K, "copper", "stone")
"""
import bpy, math, random
from math import sin, cos, pi, radians, degrees, sqrt, atan2, exp
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
from kit import *


class DKit(Kit):
    """Kit with phase per mover, and own clips whose turning parts do not whip back at 180 degrees (the kit writes
    quaternions from matrices, whose sign flips there)."""

    def mover(self, name, pivot, phase=0.0, **k):
        Kit.mover(self, name, pivot, **k)
        self.movers[name]["phase"] = phase
        return name

    def _own_clip(self, arm):
        fps, sec = 30, max(v["seconds"] for v in self.movers.values())
        self.S.render.fps = fps
        N = int(sec * fps)
        arm.animation_data_create()
        act = bpy.data.actions.new(self.idle or "idle_1")
        arm.animation_data.action = act
        for k, v in self.movers.items():
            pb = arm.pose.bones[k]
            pb.rotation_mode = "QUATERNION"
            R = pb.bone.matrix_local.to_3x3()
            ax, last = R.inverted() @ v["axis"], None
            cyc = max(1, round(sec / v["seconds"]))
            for f in range(0, N + 1, max(1, N // (24 * max(1, abs(int(v["turns"])), cyc)))):
                t = f / N
                w = sin(2 * pi * (t * cyc + v.get("phase", 0)))
                q = Matrix.Rotation(2 * pi * v["turns"] * t + radians(v["sway"]) * w, 3, ax).to_quaternion()
                if last:
                    q.make_compatible(last)
                last = q
                pb.rotation_quaternion = q
                pb.location = R.inverted() @ Vector((0, 0, v["bob"] * .5 * w))
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
        self.clips = [act.name]


# ---- shader patterns --------------------------------------------------------------------------------------------------
class Sh:
    """Short hand for node maths inside mat(extra=...)."""

    def __init__(s, n, l):
        s.n, s.l = n, l
        s.co = n.new("ShaderNodeTexCoord").outputs["Object"]
        x = n.new("ShaderNodeSeparateXYZ")
        l.new(s.co, x.inputs[0])
        s.x, s.y, s.z = x.outputs

    def put(s, v, sock):
        if hasattr(v, "is_output"):
            s.l.new(v, sock)
        else:
            sock.default_value = v

    def m(s, op, a, b=None, c=None):
        x = s.n.new("ShaderNodeMath")
        x.operation = op
        for i, v in enumerate((a, b, c)):
            if v is not None:
                s.put(v, x.inputs[i])
        return x.outputs[0]

    def add(s, a, b): return s.m("ADD", a, b)
    def mul(s, a, b): return s.m("MULTIPLY", a, b)

    def ramp(s, v, lo, hi, a=0.0, b=1.0):
        r = s.n.new("ShaderNodeMapRange")
        s.put(v, r.inputs[0])
        for i, k in enumerate((lo, hi, a, b)):
            r.inputs[i + 1].default_value = k
        return r.outputs[0]

    def vec(s, x, y, z):
        c = s.n.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            s.put(v, c.inputs[i])
        return c.outputs[0]

    def noise(s, scale=1.0, detail=4.0, vec=None, distort=0.0):
        t = s.n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        t.inputs["Distortion"].default_value = distort
        s.l.new(vec or s.co, t.inputs["Vector"])
        return t.outputs[0]

    def cells(s, scale=1.0, feature="DISTANCE_TO_EDGE", vec=None):
        t = s.n.new("ShaderNodeTexVoronoi")
        t.feature = feature
        t.inputs["Scale"].default_value = scale
        s.l.new(vec or s.co, t.inputs["Vector"])
        return t.outputs["Distance"]

    def warp(s, amount, scale=1.0, vec=None):
        """Coordinates pushed about by noise, so straight patterns turn ragged."""
        t = s.n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale
        s.l.new(vec or s.co, t.inputs["Vector"])
        a = s.n.new("ShaderNodeVectorMath"); a.operation = "MULTIPLY_ADD"
        s.l.new(t.outputs[1], a.inputs[0])
        a.inputs[1].default_value = (amount,) * 3
        s.l.new(vec or s.co, a.inputs[2])
        return a.outputs[0]

    def mix(s, fac, a, b, kind="MIX"):
        x = s.n.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", kind
        for sock, v in ((x.inputs[0], fac), (x.inputs[6], a), (x.inputs[7], b)):
            s.put(srgb(v) if isinstance(v, tuple) else v, sock)
        return x.outputs[2]


def glow_only(K, name, sock, strength=1.0):
    """Only `sock` (a colour socket) shines in material `name`, not the whole of it."""
    m = K.mats[K.mat_index[name]]
    b = m.node_tree.nodes["Principled BSDF"]
    m.node_tree.links.new(sock, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength


def relief(K, name, height, dist=.03, strength=.8):
    """More bump on a finished material: `height` = a value socket made in its extra pattern."""
    t = K.mats[K.mat_index[name]].node_tree
    b = t.nodes["Principled BSDF"].inputs["Normal"]
    u = t.nodes.new("ShaderNodeBump")
    u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = strength, dist
    t.links.new(b.links[0].from_socket, u.inputs["Normal"])
    t.links.new(height, u.inputs["Height"])
    t.links.new(u.outputs[0], b)


HEIGHT = {}


# ---- palette ----------------------------------------------------------------------------------------------------------
def palette(K, *names):
    def copper(n="copper", base=(168, 104, 78), low=(98, 56, 43), high=(244, 184, 152)):
        K.mat(n, base, low, high, rough=.42, metal=.25, scale=.9, bump=.3, wear=1.0)

    def copper_dk():
        K.mat("copper_dk", (104, 65, 52), (62, 39, 33), (178, 118, 94), rough=.55, metal=.2, scale=1.2, bump=.35, wear=.8)

    def void():
        K.mat("void", (30, 25, 24), (20, 17, 17), (44, 36, 34), rough=.8, wear=0, dirt=.3)

    def stone():                                                    # the dark, streaked rock of the obelisks
        def f(n, l, col):
            s = Sh(n, l)
            st = s.noise(1.0, 5, s.vec(s.mul(s.x, 5), s.mul(s.y, 5), s.mul(s.z, .7)))
            col = s.mix(s.ramp(st, .50, .70, 0, .55), col, (112, 101, 90))
            ck = s.cells(.8, vec=s.warp(.5, 1.6))
            return s.mix(s.ramp(ck, .018, .0, 0, .85), col, (30, 26, 23))
        K.mat("stone", (70, 62, 55), (45, 40, 36), (138, 124, 110), rough=.8, scale=.8, bump=.6, extra=f)

    def gore_bone():                                                # pale bone, blood running down it from above
        def f(n, l, col):
            s = Sh(n, l)
            drip = s.noise(1.0, 4, s.vec(s.mul(s.x, 6), s.mul(s.y, 6), s.mul(s.z, 1.5)), .4)
            hi = s.ramp(s.z, -.45, 1.2, .02, .19)
            v = s.add(drip, hi)
            col = s.mix(s.ramp(v, .555, .60), col, (150, 78, 58))
            return s.mix(s.ramp(v, .61, .66), col, (74, 28, 24))
        K.mat("gore_bone", (206, 192, 180), (164, 140, 126), (232, 222, 212), rough=.5, scale=1.2, bump=.4, dirt=.8, extra=f)

    def bone():
        K.mat("bone", (196, 176, 152), (134, 104, 82), (232, 218, 198), rough=.45, scale=1.4, grain=(1, 1, .4), dirt=.9)

    def flesh():
        def f(n, l, col):
            s = Sh(n, l)
            v = s.noise(2.2, 5, s.warp(.5, 1.5), 1.2)
            col = s.mix(s.ramp(v, .52, .64, 0, .85), col, (58, 17, 19))
            return s.mix(s.ramp(v, .40, .30, 0, .6), col, (184, 50, 48))
        K.mat("flesh", (140, 22, 26), (80, 16, 18), (196, 62, 56), rough=.52, scale=1.3, bump=.7, wear=.8, extra=f)

    def sinew():
        K.mat("sinew", (188, 92, 78), (120, 40, 38), (236, 156, 138), rough=.4, scale=2.5, wear=1.0)

    def iron():
        K.mat("iron", (76, 78, 83), (46, 46, 49), (134, 136, 140), rough=.5, metal=.35, scale=2.2, bump=.6, wear=1.0)

    def rock():                                                     # near-black temple stone, brown where it flakes
        def f(n, l, col):
            s = Sh(n, l)
            v = s.noise(.9, 6, s.warp(.5, 1.6), .5)
            col = s.mix(s.ramp(v, .49, .55, 0, .85), col, (50, 48, 46))
            fl = s.noise(1.0, 6, s.vec(s.mul(s.add(s.x, s.mul(s.z, .6)), 5), s.mul(s.add(s.y, s.mul(s.z, .6)), 5), s.mul(s.z, 9)), .9)
            col = s.mix(s.mul(s.ramp(fl, .54, .64, 0, .8), s.ramp(v, .54, .48)), col, (92, 77, 59))
            col = s.mix(s.ramp(s.cells(1.1, vec=s.warp(.6, 1.8)), .020, .004, 0, .8), col, (22, 20, 18))
            HEIGHT["rock"] = s.add(s.mul(s.ramp(v, .47, .55), .9), s.mul(fl, .9))
            return col
        K.mat("rock", (66, 57, 48), (42, 37, 31), (132, 117, 97), rough=.72, scale=1.1, bump=.6, wear=1.0, extra=f)
        relief(K, "rock", HEIGHT["rock"], .06, .8)

    def lacquer():                                                  # old red paint on stone
        def f(n, l, col):
            s = Sh(n, l)
            v = s.noise(2.8, 6, None, .7)
            col = s.mix(s.ramp(v, .54, .66, 0, .8), col, (78, 20, 18))
            return s.mix(s.ramp(v, .34, .27, 0, .7), col, (214, 112, 92))
        K.mat("lacquer", (134, 38, 33), (94, 26, 22), (226, 128, 106), rough=.5, scale=1.6, bump=.5, wear=1.0, extra=f)

    def marble():
        def f(n, l, col):
            s = Sh(n, l)
            v = s.noise(1.5, 7, s.warp(.5, 2.2), .8)
            col = s.mix(s.ramp(v, .53, .62, 0, .85), col, (92, 84, 82))
            return s.mix(s.ramp(s.noise(5, 6), .60, .68, 0, .7), col, (70, 62, 58))
        K.mat("marble", (188, 180, 174), (142, 132, 126), (226, 220, 214), rough=.4, scale=1.5, bump=.3, wear=.6, extra=f)

    def steel():
        def f(n, l, col):
            s = Sh(n, l)
            return s.mix(s.ramp(s.noise(3.5, 6, None, .8), .50, .60, 0, .85), col, (52, 49, 49))
        K.mat("steel", (124, 121, 120), (74, 72, 73), (212, 210, 206), rough=.4, metal=.3, scale=2, bump=.4, wear=1.0, extra=f)

    def ember():
        def f(n, l, col):
            s = Sh(n, l)
            return s.mix(s.ramp(s.noise(5, 3), .42, .62), (96, 14, 10), (232, 92, 34))
        K.mat("ember", (230, 70, 30), glow=1.0, wear=0, dirt=0, extra=f)
    for n in names:
        locals()[n]()


# ---- shapes -----------------------------------------------------------------------------------------------------------
def lathe(K, prof, mat, n=64):
    """Ring with a closed section: prof = [(radius, z, material of the band leading here)], joined up at the end."""
    p = list(prof) + [prof[0]]
    K.loft([[(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)] for r, z, *_ in p],
           [(q[2] if len(q) > 2 and q[2] else mat) for q in p[1:]], caps=(False, False))


def frame(K, w, h, mat, dark, rim=.08, d=.14, floor=.03):
    """Raised picture frame round a dark hole, on the local xy plane, growing along +z."""
    L = [[(x, y, z) for x, y in rect(w - 2 * i, h - 2 * i)] for i, z in
         ((0, -.03), (0, d * .7), (rim * .3, d), (rim * .75, d), (rim, d * .75), (rim * 1.1, floor))]
    K.loft(L, [mat] * 4 + [dark], caps=(False, False))
    a = w / 2 - rim * 1.1, h / 2 - rim * 1.1
    K.emit([(-a[0], -a[1], floor), (a[0], -a[1], floor), (a[0], a[1], floor), (-a[0], a[1], floor)], [(0, 1, 2, 3)], dark)


def arcplate(K, r0, r1, z0, z1, a0, a1, mat, bevel=.03, steps=5):
    """Curved plate on a drum: radius r0 (sunk) to r1 (face), angles in degrees."""
    def sec(a, e):
        a = radians(a)
        return [(r * cos(a), r * sin(a), z) for r, z in
                ((r0, z0 + e), (r1 - bevel - e, z0 + e), (r1 - e, z0 + bevel + e), (r1 - e, z1 - bevel - e), (r1 - bevel - e, z1 - e), (r0, z1 - e))]
    e = math.degrees(bevel / r1)
    K.loft([sec(a0, bevel * .8)] + [sec(a0 + e + (a1 - a0 - 2 * e) * i / steps, 0) for i in range(steps + 1)] + [sec(a1, bevel * .8)], mat)


def carved(K, levels, mat, dark=None):
    """Square pillar in one piece with a sunk panel in each face. levels = [(z, half width, chamfer, panel half width, panel depth[, material])]."""
    L, M = [], []
    for z, h, c, p, d, *m in levels:
        s = []
        for k in range(4):
            q = [(-h + c, -h), (-p, -h), (-p + min(d, p * .3), -h + d), (p - min(d, p * .3), -h + d), (p, -h), (h - c, -h)]
            for _ in range(k):
                q = [(-y, x) for x, y in q]
            s += q
        L.append([(x, y, z) for x, y in s])
        M.append(m[0] if m else mat)
    K.loft(L, M[1:])


def link_chain(K, pts, link, mat, wide=.62, thick=.13, n=12, ns=6):
    """Heavy forged links; pts = one curve, links overlap like a real chain."""
    L = sum((Vector(q) - Vector(p)).length for p, q in zip(pts, pts[1:]))
    k = max(2, round(L / (link * .72)))
    P = [spline(pts, i / k) if len(pts) > 2 else Vector(pts[0]).lerp(Vector(pts[1]), i / k) for i in range(k + 1)]
    r = link * thick
    for i in range(k):
        a, b = P[i], P[i + 1]
        with K.at(aim(a, b), rz(90 * (i % 2) + 20), T(0, 0, (b - a).length / 2)):
            H, W = link / 2 - r, link * wide / 2 - r                 # stadium in the xz plane
            C = []
            for j in range(n):
                t = 2 * pi * j / n + pi / n
                C.append(Vector((W * cos(t), 0, W * sin(t) + math.copysign(H - W, sin(t)))))
            loops = []
            for j in range(n):
                d = (C[(j + 1) % n] - C[j - 1]).normalized()
                o = Vector((d.z, 0, -d.x))
                loops.append([C[j] + (o * cos(2 * pi * q / ns + pi / ns) + Vector((0, 1, 0)) * sin(2 * pi * q / ns + pi / ns)) * r for q in range(ns)])
            K.loft(loops + [loops[0]], mat, caps=(False, False))


def skull_lo(K, c, s, mat, dark, face=(0, -1, 0), horns=None):
    """Skull of about 300 triangles, s high, looking along face."""
    with K.at(aim(c, Vector(c) + Vector(face)), scale(s)):
        K.ball((0, .1, -.05), (.37, .37, .42), mat, 9, 5)
        K.box((0, -.18, .15), (.46, .2, .3), mat, .07)
        K.box((0, -.37, .13), (.32, .2, .28), mat, 0, taper=.85)
        for x in (-1, 1):
            K.ball((x * .155, .0, .3), (.12, .115, .08), dark, 6, 2)
            K.box((x * .05, -.42, .28), (.035, .12, .02), dark, 0)
            if horns:
                K.tube([(x * .3, .25, 0), (x * .55, .4, .1), (x * .62, .75, .3)], [.11, .08, .01], horns, 6, 5)
        K.prism([(-.06, -.2), (.06, -.2), (0, -.05)], .27, .325, dark, 0)


def surface(K, start):
    """Tree of the faces made since `start` (= len(K.bm.faces) before), to lay cracks and roots on."""
    K.bm.faces.ensure_lookup_table(); K.bm.verts.index_update()
    F = K.bm.faces[start:]
    idx, V, P = {}, [], []
    for f in F:
        q = []
        for v in f.verts:
            if v not in idx:
                idx[v] = len(V); V.append(v.co.copy())
            q.append(idx[v])
        P.append(q)
    return BVHTree.FromPolygons(V, P)


def star(K, r, mat, d=.06, w=.07):
    """Eight-pointed star of chaos in relief on the local xy plane."""
    K.ring((0, 0, d * .5), r * .52, w * .55, mat, n=10, ns=3)
    for k in range(8):
        with K.at(rz(45 * k)):                                      # an arrow in one piece, roof-shaped
            P = [(0, -w * .5), (r * .70, -w * .5), (r * .70, -w * 1.5), (r, 0), (r * .70, w * 1.5), (r * .70, w * .5), (0, w * .5)]
            K.emit([(x, y, -.01) for x, y in P] + [(x if i == 3 else x + .01, y * .45, d) for i, (x, y) in enumerate(P)],
                   [(i, i + 1, i + 8, i + 7) for i in range(6)] + [(7, 8, 12, 13), (9, 10, 11), (8, 9, 11, 12)], mat, False)


# ---- second wave ------------------------------------------------------------------------------------------------------
def vortex(K, name, R, cx=0.0, cy=0.0, glow=.26, ca=(104, 6, 20), cb=(204, 24, 54), hi=(232, 66, 96), gold=(226, 128, 74), core=(255, 158, 172)):
    """Material of a warp pool lying flat, R = its radius, centre cx, cy."""
    def f(n, l, col):
        s = Sh(n, l)
        q = 2.75 / R
        x, y = s.mul(s.add(s.x, -cx), q), s.mul(s.add(s.y, -cy), q)
        r = s.m("SQRT", s.add(s.mul(x, x), s.mul(y, y)))
        a = s.m("ARCTAN2", y, x)
        w = s.mul(s.noise(.9 * q, 4, None, .5), 3.0)
        arm = s.m("SINE", s.add(s.add(s.mul(a, 2), s.mul(r, 3.1)), w))
        fine = s.m("SINE", s.add(s.add(s.mul(a, 5), s.mul(r, 6.5)), s.mul(w, 1.6)))
        thin = s.m("SINE", s.add(s.add(s.mul(a, 9), s.mul(r, 11)), s.mul(w, 3.2)))
        c = s.mix(s.ramp(arm, -.8, .9), ca, cb)
        c = s.mix(s.ramp(fine, .3, 1.0, 0, .5), c, hi)
        c = s.mix(s.mul(s.ramp(arm, .80, 1.0, 0, .85), s.ramp(r, .6, 1.4)), c, gold)
        c = s.mix(s.ramp(fine, -.5, -1.0, 0, .75), c, (96, 4, 20))
        c = s.mix(s.ramp(thin, .55, 1.0, 0, .35), c, (226, 84, 88))
        c = s.mix(s.ramp(thin, -.6, -1.0, 0, .4), c, (110, 6, 22))
        c = s.mix(s.ramp(r, .75, .05, 0, .8), c, core)
        return s.mix(s.ramp(r, 2.1, 2.75, 0, .75), c, (92, 6, 18))
    K.mat(name, cb, rough=.35, wear=0, dirt=0, bump=.2, glow=glow, extra=f)


def pool(K, R, z, mat, relief=.05, dip=.10, n=44, h=8):
    """Swirling surface with arms in relief; a closed lens."""
    L = [[((R - .1) * cos(2 * pi * i / n), (R - .1) * sin(2 * pi * i / n), z - .2) for i in range(n)]]
    for j in range(h + 1):
        r = R * (1 - j / h) ** .85 + .02
        q = r * 2.75 / R
        L.append([(r * cos(a), r * sin(a), z + relief * sin(2 * a + 3.1 * q) * min(1, (2.8 - q) * 1.2, q * 1.5) - dip * exp(-(q / .75) ** 2))
                  for a in (2 * pi * i / n for i in range(n))])
    K.loft(L, mat)


def cast(K, cx=0.0, cy=0.0, step=10.0, name="cast"):
    """Copper of the gate rings with joints every `step` degrees round a vertical axis, and the light metal of its edges."""
    def f(n, l, col):
        s = Sh(n, l)
        a = s.m("ARCTAN2", s.add(s.y, -cy), s.add(s.x, -cx))
        g = s.m("PINGPONG", s.mul(a, 180 / step / pi), .5)
        col = s.mix(s.ramp(s.cells(3.2, "F1"), .1, .5, 0, .22), col, (112, 62, 46))
        return s.mix(s.ramp(g, .07, .04), col, (44, 26, 22))
    K.mat(name, (164, 98, 74), (122, 70, 53), (250, 190, 158), rough=.42, metal=.25, scale=1.4, bump=.5, wear=1.0, extra=f)
    K.mat("edge", (212, 142, 112), (160, 94, 72), (250, 200, 170), rough=.38, metal=.2, scale=1.2, dirt=.6)


def tier(K, R, z0, z1, rin, k, off=0.0, n=48, C="cast", D="copper_dk", E="edge", V="void", riv=24, hatch=.36):
    """One step of a round copper stair: rolled rims, a sunk wall with plates and dark hatches, a grooved tread."""
    b = min(.12, (z1 - z0) * .27)
    lathe(K, [(rin, z0, D), (R - .06, z0, C), (R, z0 + .05, E), (R, z0 + b - .03, C), (R - .04, z0 + b, E), (R - .13, z0 + b + .02, C), (R - .13, z1 - b - .02, V),
              (R - .04, z1 - b, C), (R, z1 - b + .03, E), (R, z1 - .05, C), (R - .06, z1, E), (R - .27, z1, C), (R - .30, z1 - .05, E), (rin, z1 - .06, V)], C, n)
    a, c = z0 + b + .015, z1 - b - .015
    for i in range(k):
        t = off + 360 * i / k
        g = math.degrees(hatch / 2 / R)
        w = 360 / k - 2 * g
        for j in range(2):                                          # two wall plates between hatches
            arcplate(K, R - .16, R - .045, a, c, t + g + w * j / 2 + .5, t + g + w * (j + 1) / 2 - .5, C if j else D, .02, 2)
        for q in (-1, 1):                                           # posts of the hatch
            with K.at(rz(t + q * g)):
                K.box((R - .07, 0, (a + c) / 2), (.12, .05, c - a + .04), E, 0)
    if riv:
        K.rivets([((R - .165) * cos(2 * pi * (i + .5) / riv), (R - .165) * sin(2 * pi * (i + .5) / riv), z1) for i in range(riv)], .042, E)


def daemon_head(K, mat, horn, dark, eye, horns, tris=2000, voxel=.032, r=.13):
    """Grinning daemon face looking along -y, about 1 high round the origin. horns = point lists for the +x side."""
    P = [("ball", (0, .14, .12), (.36, .42, .36)), ("ball", (0, -.20, -.14), (.24, .22, .13)), ("ball", (0, -.34, .02), (.065, .10, .12)), ("ball", (0, .1, -.2), (.28, .34, .24))]
    for q in (-1, 1):
        P += [("limb", [(q * .02, -.32, .14), (q * .17, -.30, .22), (q * .36, -.10, .36)], [.07, .085, .06]),
              ("limb", [(q * .10, -.32, -.06), (q * .27, -.24, .0), (q * .40, .0, .04)], [.055, .08, .06]),
              ("limb", [(q * .34, .04, -.10), (q * .27, -.16, -.36), (0, -.36, -.50)], [.09, .085, .10]),
              ("limb", [(q * .09, -.22, .34), (q * .15, .05, .50), (q * .12, .40, .42)], [.045, .06, .05])]
    P += [("limb", [(0, -.34, -.48), (0, -.40, -.60), (0, -.42, -.70)], [.07, .05, .035])]
    P += [("cut", (q * .165, -.38, .075), (.105, .13, .052)) for q in (-1, 1)]
    P += [("cut", (0, -.36, -.27), (.23, .24, .10)), ("cut", (-.20, -.26, -.20), (.09, .16, .08)), ("cut", (.20, -.26, -.20), (.09, .16, .08))]
    K.organic(P, mat, voxel=voxel, tris=tris, bumps=.02, bump_size=.16, smooth=2)
    K.ball((0, -.10, -.26), (.27, .22, .14), dark, 8, 4)
    for q in (-1, 1):
        K.ball((q * .165, -.255, .08), (.07, .05, .04), eye, 7, 4)
        for i in range(4):
            x = q * (.03 + .058 * i)
            y = -.38 + 1.7 * x * x
            K.spike((x, y + .02, -.17), (x, y - .01, -.29 - .03 * (i == 1)), .026, horn, (0, -.01, 0), 4, 2)
            K.spike((x + q * .025, y + .03, -.40), (x + q * .025, y + .0, -.28), .024, horn, (0, -.01, 0), 4, 2)
        for h in horns:
            m = len(h) - 1
            K.tube([(q * x, y, z) for x, y, z in h], [max(r * (1 - i / m) ** .75, .008) for i in range(m + 1)], horn, 8, 4 * m)
            a, b = Vector(h[0]), Vector(h[1])
            K.ring((q * h[0][0] * .6 + q * h[1][0] * .4, h[0][1] * .6 + h[1][1] * .4, h[0][2] * .6 + h[1][2] * .4), r * .95, r * .22, horn, (q * (b - a).x, (b - a).y, (b - a).z), 9, 4)


def corpse(K, mat, dark, h=2.25, tris=900, bone=None):
    """Flayed body hung by its wrists at the origin, facing -y, h down to the stumps of its legs."""
    k = h / 2.25
    with K.at(scale(k)):
        P = [("ball", (0, .04, -1.10), (.20, .145, .27)), ("ball", (0, .06, -1.62), (.15, .11, .13)), ("limb", [(0, .07, -1.25), (0, .08, -1.45), (0, .06, -1.62)], [.10, .085, .10]),
             ("limb", [(-.24, .03, -.92), (0, .02, -.90), (.24, .03, -.92)], [.07, .08, .07])]
        for q in (-1, 1):
            P += [("limb", [(q * .08, .02, .0), (q * .34, -.02, -.44), (q * .24, .02, -.92)], [.042, .055, .075]),
                  ("limb", [(q * .09, .05, -1.66), (q * .12, -.05, -1.98), (q * .08, .07, -2.25)], [.085, .06, .035]),
                  ("limb", [(q * .05, .05, -1.68), (q * .02, -.02, -1.95), (q * .03, .02, -2.12)], [.07, .05, .03])]
        P += [("limb", [(0, -.02, -.90), (0, -.10, -.84)], [.06, .06])]

        def ribs(c):
            if -1.38 < c.z < -.96 and abs(c.x) < .25:
                return .014 * sin((c.z + abs(c.x) * .5) * 2 * pi / .085)
            return .012 * noise.noise(c * 12)
        K.organic(P, mat, voxel=.030, tris=tris, bumps=1.0, smooth=2, spine=ribs)
        skull_lo(K, (0, -.13, -.80), .30, bone or mat, dark, (0, -1, -.35))
        K.ring((0, .02, -.02), .13, .035, dark, n=8, ns=4)


def meat_slab(K, L, W, H, mat, seed, bone=None, n=9, amp=.03, sharp=.45):
    """Slab of raw meat, top at z = 0, lumpy and rounded; 330 triangles. sharp = smaller for squarer edges."""
    m, S = 14, []
    for i in range(n + 1):
        t = i / n
        e = min(1, min(t, 1 - t) * n / 1.1 + .55)                   # rounded ends
        x = (t - .5) * L
        row = []
        for k in range(m):
            a = 2 * pi * (k + .5) / m
            y, z = spow(cos(a), sharp) * W / 2 * (e * .25 + .75), spow(sin(a), sharp * 1.2) * H / 2 * e
            q = Vector((x * 1.5, y * 2.2, z + seed * 3.7))
            d = amp * noise.fractal(q, 1.0, 2.0, 2)
            row.append((x + d * (.8 if 0 < i < n else 1.6), y * (1 + d * 1.2), z - H / 2 + d * (1.6 if sin(a) > 0 else 1)))
        S.append(row)
    K.loft(S, mat)
    if bone:
        rnd = random.Random(seed)
        for q in (-1, 1):
            for y in (-W * .22, W * .24):
                if rnd.random() < .7:
                    K.tube([(q * (L / 2 - .12), y, -H * .5), (q * (L / 2 + .05), y, -H * .48), (q * (L / 2 + .09), y + .02, -H * 1.05)], [.075, .06, .008], bone, 5, 4)


def arcwall(K, prof, a0, a1, mat, steps=None, taper=0.0):
    """Closed section prof = [(r, z), ...] swept round the z axis from a0 to a1 degrees, ends closed (taper = metres they are drawn in)."""
    steps = steps or max(1, round((a1 - a0) / 7))
    cr, cz = sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)

    def sec(a, e):
        a = radians(a)
        return [(q * cos(a), q * sin(a), w) for q, w in ((r - math.copysign(min(e, abs(r - cr)), r - cr), z - math.copysign(min(e, abs(z - cz)), z - cz)) for r, z in prof)]
    A = [(a0 + (a1 - a0) * i / steps, 0) for i in range(steps + 1)]
    if taper:
        g = min(degrees(taper / max(p[0] for p in prof)), (a1 - a0) / 4)
        A = [(a0, taper), (a0 + g, 0)] + [(a0 + g + (a1 - a0 - 2 * g) * i / steps, 0) for i in range(1, steps)] + [(a1 - g, 0), (a1, taper)]
    K.loft([sec(*q) for q in A], mat)


def howl(K, mat, dark, tooth, eye=None, tris=750, voxel=.04, gape=0.0):
    """Skull with its jaw torn wide open, looking along -y, 1.6 high and 1 wide round the origin; its back is open to a wall.
    gape 0..1 = wider mouth in a broader jaw."""
    P = [("ball", (0, .10, .36), (.41, .38, .43)), ("ball", (0, .06, -.32), (.40 + .05 * gape, .33, .46 + .03 * gape)), ("ball", (0, -.14, .08), (.29, .17, .22)), ("ball", (0, .0, -.70), (.22, .28, .10))]
    for q in (-1, 1):
        P += [("limb", [(q * .02, -.34, .24), (q * .20, -.35, .31), (q * .40, -.14, .40)], [.055, .062, .05]),
              ("limb", [(q * .10, -.32, -.05), (q * .28, -.27, -.02), (q * .43, .0, .06)], [.05, .065, .055]),
              ("limb", [(q * .40, .0, -.02), (q * .37, -.12, -.36), (q * .20, -.29, -.68)], [.08, .095, .10])]
    P += [("limb", [(-.20, -.29, -.68), (0, -.34, -.74), (.20, -.29, -.68)], [.10, .10, .10]), ("limb", [(0, -.35, .24), (0, -.37, .10)], [.045, .035])]
    P += [("cut", (q * .185, -.40, .145), (.135, .21, .095)) for q in (-1, 1)]
    P += [("cut", (q * .04, -.38, .0), (.038, .12, .075)) for q in (-1, 1)]
    P += [("cut", (0, -.36, -.36), (.255 + .055 * gape, .42 + .04 * gape, .30 + .05 * gape))]
    K.organic(P, mat, voxel=voxel, tris=tris, bumps=.018, bump_size=.2, smooth=1)
    K.box((0, .10, -.36), (.52, .14, .62), dark, 0)
    for q in (-1, 1):
        K.ball((q * .18, -.215, .135), (.08, .05, .045), eye or dark, 6, 3)
        for i in range(3):
            x = q * (.04 + .075 * i)
            y = -.31 + 1.4 * x * x
            K.spike((x, y, -.09), (x, y - .01, -.19 - .05 * (i == 1)), .034, tooth, (0, 0, 0), 4, 1)
            K.spike((x, y + .0, -.66), (x, y + .01, -.55 + .05 * (i == 1)), .034, tooth, (0, 0, 0), 4, 1)


def thorn_ring(K, R, r, z, mat, thorn, k=16, n=32, length=.42, wave=.03):
    """Floating crown of thorns: a gnarled hoop with barbed darts, every other one long."""
    L = []
    for i in range(n + 1):
        a = 2 * pi * i / n
        q = R + wave * sin(5 * a)
        w = z + wave * cos(7 * a)
        g = r * (1 + .28 * (i % 2))
        L.append([((q + g * cos(b)) * cos(a), (q + g * cos(b)) * sin(a), w + g * sin(b)) for b in (2 * pi * j / 6 + .3 * i for j in range(6))])
    K.loft([[p for p in l] for l in L[:-1]] + [L[0]], mat, caps=(False, False))
    for i in range(k):
        s = length * (1 if i % 2 == 0 else .55)
        with K.at(rz(360 * i / k), T(R - .02, 0, z)):
            K.loft([[(x * s, y * s * .12, 0), (x * s, 0, y * s * .09), (x * s, -y * s * .12, 0), (x * s, 0, -y * s * .09)] for x, y in ((0, .45), (.52, .32), (.46, 1.0), (1.05, .03))], thorn)


def slab_xz(K, P, t, mat, bevel=.025):
    """Outline in the xz plane, 2 t thick."""
    with K.at(rx(90)):
        K.prism(P, -t, t, mat, bevel)


def edging(K, P, y, r, mat, closed=False):
    """Square bead along an outline in the xz plane, on both faces of a slab of half thickness y."""
    for s in (-1, 1):
        K.sweep([(x, s * y, z) for x, z in P], [(-r, -r), (r, -r), (r, r), (-r, r)], mat, closed=closed, up=(0, s, 0))


def needle(K, mat, barb, foot):
    """Black needle of four blades, 6.4 high, with two crossed hook bars; stands in a shrine."""
    K.cyl((0, 0, .9), (0, 0, 1.2), .50, foot, n=12, bevel=.03)
    def blade(L, w0):
        K.loft([[(x0, -w, z), (r - .03, -w, z), (r, -w * .7, z), (r, w * .7, z), (r - .03, w, z), (x0, w, z)] for z, r, w, x0 in L], mat)
    for M in radial(4, 45):
        with K.at(M):
            blade([(1.0, .60, .16, .02), (2.46, .52, .15, .02), (2.60, .45, .12, .02)], 0)
            blade([(2.4, .20, .10, .02), (3.3, .18, .09, .02)], 0)
            blade([(2.98, .38, .13, .02), (3.10, .52, .165, .02), (4.56, .41, .135, .02), (4.64, .36, .10, .02)], 0)
            K.box((.465, 0, 3.84), (.05, .10, 1.16), mat, 0, ry(-4.3))       # raised panel on each blade
    K.loft([[(r * cos(pi * k / 4), r * sin(pi * k / 4), z) for k in range(8)] for r, z in ((.24, 4.5), (.16, 4.72), (.065, 4.86), (.05, 5.70))], mat)
    K.loft([[(w, 0, z), (0, w * .4, z), (-w, 0, z), (0, -w * .4, z)] for w, z in ((.05, 5.70), (.17, 5.64), (.11, 5.92), (.055, 6.15), (.003, 6.40))], mat)
    for a in (46, 136):                                             # crossed bars with hooked ends
        with K.at(rz(a)):
            for s in (-1, 1):
                K.loft([[(s * x, -w, z - h), (s * x, w, z - h), (s * x, w * .5, z + h), (s * x, -w * .5, z + h)] for x, z, w, h in
                        ((-.03, 4.92, .045, .045), (.55, 4.905, .04, .04), (.98, 4.89, .032, .032), (1.04, 4.82, .03, .03), (1.13, 4.82, .03, .03), (1.23, 5.02, .004, .004))], barb)


def shrine(K, kind, m, seed_tris=500, face=(1.0, .66, 0.0), torus=(.44, 1.0)):
    """Star-footed shrine, 2.6 to its points: kind = "bowl" (brazier), "skulls", "needle", "icon" (skulls and needle).
    face = size of the skulls, their distance from the middle, gape; torus = height and flatness of the stone ring.
    m = names of materials: dark stone rib face trim wall skull void tooth eye black barb."""
    lathe(K, [(.3, -.44), (1.60, -.44), (1.60, -.30), (1.52, -.26), (1.52, .28), (1.58, .31), (1.58, .38), (.3, .38)], m["dark"], 32)
    for i in range(24):
        with K.at(rz(15 * i + 7.5)):
            K.box((1.53, 0, .01), (.09, .11, .52), m["dark"], 0)
    for M in radial(4):                                             # star points
        with K.at(M):
            B = [(1.28, -.68), (1.74, -.28), (2.62, 0), (1.74, .28), (1.28, .68)]
            up = lambda k, z, f=1.0: [(x * f, y * k, z) for x, y in B]
            K.loft([up(1, -.48), up(1, .06)], m["wall"])
            K.loft([up(.97, -.02), up(1.04, .06, 1.003), up(1.04, .19, 1.003), up(.94, .24, .99)], m["trim"])
            K.loft([[(x, y, z) for x, y in ((1.30, -.55 * k), (1.72, -.19 * k), (2.36, 0), (1.72, .19 * k), (1.30, .55 * k))] for z, k in ((.20, 1), (.285, .93))], m["face"])
    F = [(.78, -.44), (2.07, -.44), (2.04, .05), (1.20, 1.90), (1.13, 2.28), (.78, 2.28)]
    for M in radial(4, 45):                                         # four fins
        with K.at(M):
            slab_xz(K, F, .115, m["rib"], .02)
            slab_xz(K, [(1.98, -.44), (2.12, -.44), (2.09, .08), (1.25, 1.93), (1.17, 2.24), (1.10, 2.24), (1.16, 1.88), (1.98, .03)], .125, m["face"], 0)
            for s in (-1, 1):                                       # rims along the outer face
                K.sweep([(x, s * .145, z) for x, z in ((2.06, -.44), (2.03, .05), (1.19, 1.90), (1.11, 2.24))], [(-.07, -.035), (.075, -.035), (.075, .035), (-.07, .035)], m["trim"], up=(0, s, 0))
            edging(K, [(.83, 2.24), (.83, .40)], .115, .045, m["trim"])
            K.box((.97, 0, 2.27), (.44, .36, .10), m["trim"], .025)
            for i in range(5):
                z = .25 + .38 * i
                x = 2.05 - (z - .05) * .454 + .02
                K.spike((x - .03, 0, z), (x + .16, 0, z + .09), .048, m["trim"], (0, 0, 0), 5, 1)
    if kind in ("skulls", "icon"):
        K.ring((0, 0, torus[0]), 1.20, .23, m["stone"], n=32, ns=8, flat=torus[1])
        for i in range(8):
            with K.at(rz(45 * i + 22.5), T(1.20, 0, torus[0]), scale(1, 1, torus[1]), rx(90)):
                K.ring((0, 0, 0), .228, .028, m["stone"], n=8, ns=3)
        K.cyl((0, 0, .3), (0, 0, 2.1 if kind == "icon" else 1.92), .62, m["void"], .42, 12, .02)
        for M in radial(4):
            with K.at(M, T(0, -face[1], 1.24), scale(face[0])):
                howl(K, m["skull"], m["void"], m["tooth"], m["eye"], seed_tris, gape=face[2])
        lathe(K, [(.44, 1.88), (.56, 1.88), (.66, 2.00), (.66, 2.10), (.60, 2.15), (.50, 2.15), (.44, 2.09)], m["trim"], 24)
        K.cyl((0, 0, 1.86), (0, 0, 2.00), .48, m["wall"], n=20, bevel=.01)
    else:
        for r, z0, z1 in ((1.44, .30, .56), (1.20, .50, .78), (.98, .72, .98)):
            lathe(K, [(.3, z0), (r - .05, z0), (r - .05, z1 - .11), (r, z1 - .09), (r, z1 - .03), (r - .03, z1), (.3, z1)], m["stone"], 32)
        lathe(K, [(.60, .90), (.76, .90), (.80, 1.00), (.80, 1.16), (.76, 1.21), (.64, 1.21), (.60, 1.15)], m["trim"], 28)
        K.cyl((0, 0, .85), (0, 0, 1.03), .64, m["wall"], n=24, bevel=.01)
        for i in range(8):
            with K.at(rz(45 * i + 22.5)):
                K.box((.80, 0, 1.06), (.08, .16, .22), m["trim"], 0)
    if kind in ("needle", "icon"):
        needle(K, m["black"], m["barb"], m["trim"])


def furstone(K, name, base=(74, 65, 57), low=(52, 45, 39), pale=(128, 114, 100), dark=(38, 32, 28), fine=22.0, snow=None, contrast=.6):
    """The old rock of the obelisks: dark brown-grey with cloudy darker patches and a fine grain of short pale streaks running
    down it. snow = (z0, z1): paler from z1 down to z0. Judge it at PX=2048, a fast bake blurs the grain into spots."""
    def f(n, l, col):
        s = Sh(n, l)
        v = s.noise(1.0, 6, s.vec(s.mul(s.add(s.x, s.mul(s.z, .10)), fine), s.mul(s.add(s.y, s.mul(s.z, .06)), fine), s.mul(s.z, fine * .30)), .3)
        cloud = s.noise(1.0, 6, s.vec(s.mul(s.x, 2.6), s.mul(s.y, 2.6), s.mul(s.z, 1.1)), .5)
        col = s.mix(s.ramp(cloud, .48, .62, 0, .7), col, dark)
        w = s.add(v, s.ramp(cloud, .38, .60, .05, -.05))
        if snow:
            w = s.add(w, s.ramp(s.z, snow[1], snow[0], 0, .07))
        col = s.mix(s.ramp(w, .50, .74, 0, contrast), col, pale)
        col = s.mix(s.ramp(w, .48, .30, 0, contrast), col, dark)
        HEIGHT[name] = v
        return s.mix(s.ramp(s.cells(.9, vec=s.warp(.5, 1.6)), .009, .0, 0, .6), col, (28, 24, 21))
    K.mat(name, base, low, (176, 164, 148), rough=.8, scale=1.0, bump=.3, wear=1.0, extra=f)
    relief(K, name, HEIGHT[name], .020, .6)


def hewn(K, levels, per=6, dz=.32, amp=.03, seed=0, chip=.05):
    """Rough-hewn square pillar in one skin: levels = [(z, half width, material of the band leading here)]. Bands taller than
    dz are cut up and roughened, the corners chipped; short bands stay crisp."""
    L, M = [], []

    def ring(z, h, r):
        out = []
        for k in range(4):
            for i in range(per):
                t = -1 + 2 * i / per
                x, y = t * h, -h
                q = Vector((x, y, z)) if k == 0 else Vector((-y, x, z)) if k == 1 else Vector((-x, -y, z)) if k == 2 else Vector((y, -x, z))
                d = amp * r * noise.fractal(q * 1.7 + Vector((seed, 0, 0)), 1.0, 2.0, 3)
                e = 1 + d / h
                if i == 0:
                    e -= (chip * (.35 + max(0, noise.noise(q * 2.3 + Vector((seed * 3, 0, 0)))) * 1.6 * r)) / h * .7
                out.append(Vector((q.x * e, q.y * e, z)))
        return out
    for j, (z, h, m) in enumerate(levels):
        if j:
            z0, h0, _ = levels[j - 1]
            k = max(1, round(abs(z - z0) / dz)) if abs(z - z0) > dz * 1.2 else 1
            for i in range(1, k):
                t = i / k
                L.append(ring(z0 + (z - z0) * t, h0 + (h - h0) * t, 1.0)); M.append(m)
        L.append(ring(z, h, .5)); M.append(m)
    K.loft(L, M[1:])


def ram_skull(K, bone, horn, dark, s=1.0, tris=640, eye=None):
    """Skull of a ram seen from the front: local x across, y up, z out of the wall; about 1.25 wide, .95 high."""
    with K.at(scale(s)):
        P = [("ball", (0, .22, .10), (.17, .17, .17)), ("limb", [(0, .22, .14), (0, -.05, .21), (0, -.40, .15)], [.15, .115, .065]), ("limb", [(-.16, .30, .08), (0, .33, .12), (.16, .30, .08)], [.09, .10, .09]),
             ("limb", [(0, .26, .24), (0, -.08, .30), (0, -.32, .225)], [.05, .045, .03])]
        for q in (-1, 1):
            P += [("limb", [(q * .05, .24, .22), (q * .17, .19, .16), (q * .15, .02, .13), (q * .07, -.20, .17)], [.05, .06, .045, .035])]
        P += [("cut", (q * .125, .10, .235), (.052, .075, .09)) for q in (-1, 1)]
        P += [("cut", (q * .035, -.30, .27), (.022, .075, .07)) for q in (-1, 1)]
        K.organic(P, bone, voxel=.024, tris=tris, bumps=.008, bump_size=.08, smooth=1)
        for q in (-1, 1):
            K.ball((q * .115, .10, .16), (.05, .06, .04), eye or dark, 6, 3)
            K.box((q * .035, -.42, .15), (.045, .07, .05), bone, 0)
            C = [(q * .10, .34, .10), (q * .30, .43, .13), (q * .50, .30, .16), (q * .575, .04, .15), (q * .53, -.22, .13), (q * .42, -.42, .16)]
            n = 22                                                  # horn in growth rings
            rs = [.105 * (1 - i / n) ** .7 * (1 + .13 * (i % 2)) + .004 for i in range(n + 1)]
            Q = [spline(C, i / n) for i in range(n + 1)]
            L = []
            for i, c in enumerate(Q):
                d = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized()
                u = (Vector((0, 0, 1)) - d * d.z).normalized(); w = d.cross(u)
                L.append([c + (u * cos(2 * pi * k / 7) + w * sin(2 * pi * k / 7)) * rs[i] for k in range(7)])
            K.loft(L, horn)


def tally(K):
    """Prints where the triangles go, per material."""
    P = {}
    for f in K.bm.faces:
        k = K.mats[f.material_index].name; P[k] = P.get(k, 0) + len(f.verts) - 2
    print("GATE info", sum(P.values()), sorted(P.items(), key=lambda q: -q[1]))
