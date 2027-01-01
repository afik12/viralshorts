"""kit3d.py - the toy studio. Everything a scene in scenes.py can use. Runs inside Blender 5.x (bpy), here or on the person's computer.

One unit is the radius of the host cookie. The camera looks along +Y, X goes right, Z goes up, the floor is z = 0.
Times are seconds from the start of the scene, or the same words as in scenes.html: 0.4, "word", "word-0.1", "word#2", "end-0.5".
"""
import bpy, bmesh, math, os, re
import numpy as np
from mathutils import Vector, Matrix, Euler

PAD = 3                                         # frames kept before and after a scene, for motion blur
rad = math.radians


# ------------------------------------------------------------------ small maths
def clamp(x, a=0.0, b=1.0): return np.clip(x, a, b)
def lerp(a, b, k): return a + (b - a) * k
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)


EASE = dict(
    lin=lambda p: p, out=lambda p: 1 - (1 - p) ** 3, io=lambda p: np.where(p < .5, 4 * p ** 3, 1 - (-2 * p + 2) ** 3 / 2),
    back=lambda p: 1 + 2.9 * (p - 1) ** 3 + 1.9 * (p - 1) ** 2, spring=lambda p: np.where(p >= 1, 1, 1 - np.exp(-6 * p) * np.cos(12 * p)))
EASE['in'] = lambda p: p ** 3
EASE['in2'] = lambda p: p ** 2


def rnd(*seed):
    x = math.sin(sum(s * k for s, k in zip(seed, (127.1, 311.7, 74.7, 53.3))) + 311.7) * 43758.5453
    return x - math.floor(x)


def lin(c):
    """'#e8a33d', 'teal' or (r, g, b) -> linear RGB"""
    if not isinstance(c, str): return tuple(c)[:3]
    c = PALETTE.get(c, c).lstrip('#'); c = ''.join(q * 2 for q in c) if len(c) == 3 else c
    if not re.fullmatch(r'[0-9a-fA-F]{6}', c): raise SystemExit(f'no colour "{c}"; use a hex colour or one of: ' + ', '.join(PALETTE))
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)


# the channel's own colours come first: teal, cookie, cream, chocolate, orange
PALETTE = dict(teal='#0e8c86', mint='#39c6b2', deepteal='#0b4f52', cookie='#eba23c', cream='#fff0d6', choc='#3b1c12', orange='#ff8a1f', red='#e8322b', brick='#a83a26', pink='#ff7fa8', purple='#6a3fd1',
               blue='#2b6fe8', sky='#6fc3ff', navy='#101a3c', night='#070b1c', yellow='#ffc91f', lime='#9fdc3b', green='#2f9e4f', forest='#1c5a38', grass='#6da544', white='#f7f5f0', grey='#8d93a0', stone='#b9b1a3', steel='#9fb0c0',
               black='#121218', wood='#a8683a', darkwood='#5a3220', sand='#e6c48a', gold='#f3b53a', paper='#f4e6c8', skin='#f2b98c', skin2='#c98a5b', skin3='#8a5636', snow='#eef5ff', sea='#1d8fc4')


# ------------------------------------------------------------------ materials
_mats = {}
def mat(color='cream', kind='plastic', **kw):
    """kind: plastic, gloss, clay, matte, rubber, metal, gold, glass, glow, choc, fabric, wood, planks, paper. kw overrides rough, metal, coat, glow, bump."""
    key = (str(color), kind, tuple(sorted(kw.items())))
    if key in _mats: return _mats[key]
    p = dict(rough=.34, metal=0, coat=.35, glow=0, sheen=0, bump=0, scale=8, trans=0, spec=.5)
    p.update(dict(plastic={}, gloss=dict(rough=.12, coat=1), clay=dict(rough=.62, coat=.08, bump=.12, scale=5), matte=dict(rough=.85, coat=0), rubber=dict(rough=.55, coat=.05), metal=dict(rough=.26, metal=1, coat=0),
                  gold=dict(rough=.2, metal=1, coat=.2), glass=dict(rough=.03, trans=1, coat=1), glow=dict(glow=4, coat=0, rough=.6), choc=dict(rough=.22, coat=.8, bump=.05, scale=4), fabric=dict(rough=.95, coat=0, sheen=.5, bump=.25, scale=60),
                  wood=dict(rough=.42, coat=.3), planks=dict(rough=.33, coat=.35), paper=dict(rough=.9, coat=0, bump=.05, scale=30))[kind]); p.update(kw)
    m = bpy.data.materials.new(f'{color}-{kind}'); nt = m.node_tree; b = nt.nodes['Principled BSDF']; c = (*lin(color), 1); I = b.inputs
    I['Base Color'].default_value = c; I['Roughness'].default_value = p['rough']; I['Metallic'].default_value = p['metal']; I['Coat Weight'].default_value = p['coat']; I['Coat Roughness'].default_value = .08
    I['Sheen Weight'].default_value = p['sheen']; I['Transmission Weight'].default_value = p['trans']
    if p['glow']: I['Emission Color'].default_value = c; I['Emission Strength'].default_value = p['glow']
    if p['trans']: I['Transmission Weight'].default_value = 0; I['Alpha'].default_value = p.get('alpha', .14); m.surface_render_method = 'BLENDED'       # clear, without bending what is behind it
    if kind in ('wood', 'planks'):                                       # grain along the longest direction; planks: boards that run away from the camera
        g = Nodes(nt); co = g('TexCoord').outputs['Object']; x, y, z = g('SeparateXYZ', co).outputs; q = [k * .62 for k in c[:3]]; pk = kind == 'planks'
        i = g.math('FLOOR', g.math('MULTIPLY', x, 1.45)) if pk else g.math('MULTIPLY', x, 0.0); v = g('CombineXYZ', g.math('MULTIPLY', x, 9 if pk else 6), g.math('ADD', g.math('MULTIPLY', y, .55 if pk else 6), g.math('MULTIPLY', i, 7.3)), g.math('MULTIPLY', z, 1.1)); n = g('TexNoise', Scale=1.0, Detail=5, Distortion=.35); g.link(v.outputs[0], n.inputs['Vector'])
        col = g.mix(g.step(n.outputs[0], .36, .66), tuple(q), c[:3])
        if pk:
            w = g('TexWhiteNoise', noise_dimensions='1D'); g.link(i, w.inputs['W']); col = g.mix(g.math('MULTIPLY', w.outputs[0], .45), col, tuple(k * .45 for k in c[:3])); f = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', x, 1.45)), .5)); col = g.mix(g.step(f, .480, .497), col, tuple(k * .12 for k in c[:3]))
        g.link(col, I['Base Color'])
    if p['bump']:
        g = Nodes(nt); n = g('TexNoise', Scale=p['scale'], Detail=3); g.link(g('TexCoord').outputs['Object'], n.inputs['Vector']); bp = g('Bump', Strength=p['bump'], Distance=.05); g.link(n.outputs[0], bp.inputs['Height']); g.link(bp.outputs[0], I['Normal'])
    _mats[key] = m; return m


class Nodes:
    """Short way to build shader nodes: g('Math', 'ADD', a, b) returns the node, g.v(...) its first output."""
    def __init__(s, nt): s.nt = nt
    def __call__(s, kind, *args, **sockets):
        n = s.nt.nodes.new('ShaderNode' + kind); args = list(args)
        if args and isinstance(args[0], str) and hasattr(n, 'operation'): n.operation = args.pop(0)
        for i, a in enumerate(args): s.put(n.inputs[i], a)
        for k, v in sockets.items():
            if k in n.inputs: s.put(n.inputs[k], v)
            else: setattr(n, k, v)
        return n
    def put(s, sock, v):
        if hasattr(v, 'is_output'): s.nt.links.new(v, sock)
        else: sock.default_value = v
    def v(s, *a, **k): return s(*a, **k).outputs[0]
    def link(s, a, b): s.nt.links.new(a, b)
    def math(s, op, a, b=0.0, c=0.0): return s.v('Math', op, a, b, c)
    def prop(s, name):
        n = s.nt.nodes.new('ShaderNodeAttribute'); n.attribute_type = 'OBJECT'; n.attribute_name = name; return n.outputs['Fac']
    def step(s, x, a, b): return s.v('MapRange', interpolation_type='SMOOTHSTEP', Value=x, **{'From Min': a, 'From Max': b})
    def mix(s, k, a, b):
        n = s.nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; s.put(n.inputs[0], k); s.put(n.inputs[6], a if hasattr(a, 'is_output') else (*lin(a), 1)); s.put(n.inputs[7], b if hasattr(b, 'is_output') else (*lin(b), 1)); return n.outputs[2]


# ------------------------------------------------------------------ shapes: every function returns a mesh
def mesh(verts, faces, name='m', sharp=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.update()
    if not sharp: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    return me


def fuse(parts):
    """several meshes as one: [(mesh, at, rot in degrees, size), ...]"""
    bm = bmesh.new()
    for me, at, rot, k in parts: q = me.copy(); q.transform(Matrix.Translation(at) @ Euler([rad(r) for r in rot]).to_matrix().to_4x4() @ Matrix.Scale(k, 4)); bm.from_mesh(q); bpy.data.meshes.remove(q)
    out = bpy.data.meshes.new('fused'); bm.to_mesh(out); bm.free(); return shade_auto(out, 60)


def many(st, me, places, color, kind='plastic', **kw):
    """lots of copies of one small thing as a single object, for a field of tents or a street of lamps: places = [(x, y, z, size, turn), ...]"""
    V = np.array([tuple(v.co) for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; v, f = [], []
    for x, y, z, k, a in places:
        c, q, m = math.cos(rad(a)), math.sin(rad(a)), len(v); v += [(x + k * (c * i - q * j), y + k * (q * i + c * j), z + k * h) for i, j, h in V]; f += [tuple(i + m for i in p) for p in F]
    return st.add(mesh(v, f), color, kind, **kw)


def bake_mods(me, *mods):
    """Apply modifiers to a mesh and return the result: ('BEVEL', dict(width=.1))"""
    o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o)
    for kind, kw in mods:
        m = o.modifiers.new(kind, kind)
        for k, v in kw.items(): setattr(m, k, v)
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); out.polygons.foreach_set('use_smooth', np.ones(len(out.polygons), bool)); return out


def soften(me, r, seg=5, angle=35):
    return bake_mods(me, ('BEVEL', dict(width=r, segments=seg, limit_method='ANGLE', angle_limit=rad(angle), harden_normals=True)))


def rbox(w=1, d=1, h=1, r=.08):
    """box with soft edges, standing on z = 0"""
    v = [(x * w / 2, y * d / 2, z * h) for x in (-1, 1) for y in (-1, 1) for z in (0, 1)]
    return soften(mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], sharp=True), min(r, w * .49, d * .49, h * .49))


def lathe(profile, seg=48, cap=True):
    """turn a profile [(radius, z), ...] around the Z axis"""
    P = np.array(profile, float); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); n = len(P); v, f = [], []
    for r, z in P: v += [(r * math.cos(t), r * math.sin(t), z) for t in a]
    for i in range(n - 1):
        for j in range(seg): k = (j + 1) % seg; f.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j))
    if cap: f.append(tuple(range(seg))[::-1]); f.append(tuple((n - 1) * seg + j for j in range(seg)))
    return mesh(v, f)


def round_profile(pts, r=.05, seg=5):
    """round the corners of a lathe profile"""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        k = min(r, (a - b).length * .49, (c - b).length * .49); u, w = b + (a - b).normalized() * k, b + (c - b).normalized() * k
        out += [u.lerp(b, t).lerp(b.lerp(w, t), t) for t in np.linspace(0, 1, seg + 1)]
    return [tuple(p) for p in out + [P[-1]]]


def cyl(r=.5, h=1, r2=None, soft=.05, seg=48):
    """cylinder or cone standing on z = 0"""
    r2 = r if r2 is None else r2
    return lathe(round_profile([(1e-3, 0), (r, 0), (max(r2, 1e-3), h), (1e-3, h)], min(soft, h * .45, r * .9)), seg)


def ball(r=.5, sx=1, sy=1, sz=1, seg=40):
    a = np.linspace(-np.pi / 2, np.pi / 2, seg // 2 + 1); me = lathe([(max(1e-4, r * math.cos(t)), r * math.sin(t)) for t in a], seg); me.transform(Matrix.Diagonal((sx, sy, sz, 1))); return me


def pill(r=.2, h=1, seg=32):
    """capsule standing on z = 0, h = whole length"""
    a = np.linspace(-np.pi / 2, 0, 10); b = np.linspace(0, np.pi / 2, 10)
    return lathe([(max(1e-4, r * math.cos(t)), r + r * math.sin(t)) for t in a] + [(max(1e-4, r * math.cos(t)), h - r + r * math.sin(t)) for t in b], seg)


def ring(R=.5, r=.1, seg=64, sides=20):
    v, f = [], []
    for i in range(seg):
        t = 2 * np.pi * i / seg
        for j in range(sides): p = 2 * np.pi * j / sides; c = R + r * math.cos(p); v.append((c * math.cos(t), c * math.sin(t), r * math.sin(p)))
    for i in range(seg):
        for j in range(sides): k, l = (i + 1) % seg, (j + 1) % sides; f.append((i * sides + j, k * sides + j, k * sides + l, i * sides + l))
    return mesh(v, f)


def tube(points, r=.05, sides=16, closed=False, taper=None):
    """pipe along points; r may be a list with one radius per point"""
    P = [Vector(p) for p in points]; R = list(r) if hasattr(r, '__len__') else [r] * len(P); v, f = [], []; up = Vector((0, 0, 1)); last = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = (last - d * last.dot(d)) if last else d.cross(up if abs(d.z) < .95 else Vector((1, 0, 0)))
        n.normalize(); last = n; b = d.cross(n)
        v += [p + (n * math.cos(a) + b * math.sin(a)) * R[i] for a in np.linspace(0, 2 * np.pi, sides, endpoint=False)]
    for i in range(len(P) - 1):
        for j in range(sides): k = (j + 1) % sides; f.append((i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j))
    f.append(tuple(range(sides))[::-1]); f.append(tuple((len(P) - 1) * sides + j for j in range(sides))); return mesh(v, f)


def plate(outline, depth=.2, soft=.04, holes=()):
    """thick cut-out of a flat outline [(x, z), ...], facing the camera"""
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(0, depth / 2 - soft); cu.bevel_depth = soft; cu.bevel_resolution = 3; cu.offset = -soft
    for o in (outline, *holes):
        o = [p for i, p in enumerate(o) if math.dist(p, o[i - 1]) > soft * .12] or o; s = cu.splines.new('POLY'); s.points.add(len(o) - 1); s.points.foreach_set('co', np.array([(x, z, 0, 1) for x, z in o], np.float32).ravel()); s.use_cyclic_u = True
    me = from_curve(cu); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); P = np.array(outline); v[:, 0] = np.clip(v[:, 0], P[:, 0].min(), P[:, 0].max()); v[:, 2] = np.clip(v[:, 2], P[:, 1].min(), P[:, 1].max()); me.vertices.foreach_set('co', v.ravel()); return me


def slab(outline, depth=.2, holes=()):
    """like plate() for a ragged outline such as a coast: straight sides and never a broken fill"""
    from mathutils.geometry import delaunay_2d_cdt
    rings = [outline, *holes]; V, E = [], []
    for o in rings: k = len(V); V += [Vector(p) for p in o]; E += [(k + i, k + (i + 1) % len(o)) for i in range(len(o))]
    v, _, f, *_ = delaunay_2d_cdt(V, E, [], 1, 1e-6); H = [np.array(h) for h in holes]

    def inside(x, y, h): a, b = h, np.roll(h, -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y); d = b[:, 1] - a[:, 1]; return bool(np.count_nonzero(c & (x < a[:, 0] + (y - a[:, 1]) / np.where(d == 0, 1e-9, d) * (b[:, 0] - a[:, 0]))) % 2)
    keep = [t for t in f if len(t) == 3 and inside(*(sum((v[i] for i in t), Vector((0, 0))) / 3), np.array(outline)) and not any(inside(*(sum((v[i] for i in t), Vector((0, 0))) / 3), h) for h in H)]
    bm = bmesh.new(); B = [bm.verts.new((p.x, -depth / 2, p.y)) for p in v]
    for t in keep:
        a, b, c = (v[i] for i in t); q = t if (b - a).cross(c - a) > 0 else t[::-1]
        try: bm.faces.new([B[i] for i in q])
        except ValueError: pass
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); g = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, verts=[x for x in g['geom'] if isinstance(x, bmesh.types.BMVert)], vec=(0, depth, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('slab'); bm.to_mesh(me); bm.free(); return shade_auto(me, 30)


def from_curve(cu):
    o = bpy.data.objects.new('tmp', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.transform(Matrix.Rotation(rad(90), 4, 'X')); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); return shade_auto(me)


def shade_auto(me, angle=38):
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=rad(angle)); return me


def star(points=5, r=.5, inner=.45): return [(r * (1 if i % 2 == 0 else inner) * math.sin(i * math.pi / points), r * (1 if i % 2 == 0 else inner) * math.cos(i * math.pi / points)) for i in range(points * 2)]
def circle(r=.5, n=64, x=0, z=0): return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def heart(r=.5): return [(r * 16 * math.sin(t) ** 3 / 16, r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
def arrow(l=1, w=.5, shaft=.22): return [(-shaft / 2, -l / 2), (shaft / 2, -l / 2), (shaft / 2, l / 2 - w * .6), (w / 2, l / 2 - w * .6), (0, l / 2), (-w / 2, l / 2 - w * .6), (-shaft / 2, l / 2 - w * .6)]
def rrect(w, h, r=.1, n=8):
    r = min(r, w / 2, h / 2); return [(sx * (w / 2 - r) + r * math.cos(a + k * math.pi / 2), sz * (h / 2 - r) + r * math.sin(a + k * math.pi / 2)) for k, (sx, sz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]) for a in np.linspace(0, math.pi / 2, n)]


def blob(parts, voxel=.02, smooth=8):
    """melt balls ((x,y,z), r) and capsules (a, b, r) into one soft shape"""
    v, f = [], []
    for p in parts:
        me = ball(p[1], seg=20) if len(p) == 2 else tube([Vector(p[0]).lerp(Vector(p[1]), t) for t in np.linspace(0, 1, 6)], p[2], 14)
        if len(p) == 2: me.transform(Matrix.Translation(p[0]))
        for q in ([] if len(p) == 2 else [p[0], p[1]]):
            b = ball(p[2], seg=16); b.transform(Matrix.Translation(q)); k = len(v); v += [tuple(x.co) for x in b.vertices]; f += [tuple(i + k for i in x.vertices) for x in b.polygons]
        k = len(v); v += [tuple(x.co) for x in me.vertices]; f += [tuple(i + k for i in x.vertices) for x in me.polygons]
    return bake_mods(mesh(v, f), ('REMESH', dict(mode='VOXEL', voxel_size=voxel, use_smooth_shade=True)), ('SMOOTH', dict(factor=.5, iterations=smooth)))


FONT = {}
def text_mesh(txt, size=.5, depth=.08, soft=None, font='head', align='CENTER', spacing=1.0):
    soft = min(.014, size * .022, depth * .3) if soft is None else soft; cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.extrude = max(0, depth / 2 - soft); cu.bevel_depth = soft; cu.bevel_resolution = 2; cu.align_x = align; cu.align_y = 'CENTER'; cu.space_character = spacing
    if font in FONT: cu.font = FONT[font]
    return from_curve(cu)


# ------------------------------------------------------------------ things that move
class Thing:
    """An object with a position, a rotation and a size for every frame. Call its moves in the order they happen."""
    def __init__(s, st, data=None, color=None, kind='plastic', at=(0, 0, 0), rot=(0, 0, 0), size=1, parent=None, name='thing', **kw):
        s.st = st; s.o = data if isinstance(data, bpy.types.Object) else bpy.data.objects.new(name, data); st.sc.collection.objects.link(s.o) if s.o.name not in st.sc.collection.objects else None
        if color is not None and hasattr(data, 'materials'): data.materials.clear(); data.materials.append(color if isinstance(color, bpy.types.Material) else mat(color, kind, **kw))
        if parent is not None: s.o.parent = parent.o if isinstance(parent, Thing) else parent
        N = st.N; full = lambda v, n=3: np.tile(np.asarray(v if hasattr(v, '__len__') else (v,) * n, float), (N, 1))
        s.P, s.R, s.K, s.V = full(at), np.radians(full(rot)), full(size), np.ones(N); s.dP, s.dR, s.mK = np.zeros((N, 3)), np.zeros((N, 3)), np.ones((N, 3)); st.things.append(s)

    # --- building
    def add(s, data, color=None, kind='plastic', at=(0, 0, 0), rot=(0, 0, 0), size=1, **kw): return Thing(s.st, data, color, kind, at, rot, size, s, **kw)
    def group(s, at=(0, 0, 0), rot=(0, 0, 0), size=1): return Thing(s.st, None, at=at, rot=rot, size=size, parent=s)

    # --- moves
    def _p(s, t, dur, ease): return EASE[ease](clamp((s.st.T - s.st.at(t)) / max(dur, 1e-3)))
    def _snd(s, name, t): name and s.st.sfx(name, t); return s
    def to(s, t, pos=None, rot=None, size=None, dur=.5, ease='io', arc=0, sfx=None):
        """glide to a new place, turn or size; arc lifts the path"""
        k = s._p(t, dur, ease)[:, None]
        if pos is not None: s.P = lerp(s.P, np.asarray(pos, float), k); s.P[:, 2] += arc * np.sin(np.pi * clamp((s.st.T - s.st.at(t)) / dur))
        if rot is not None: s.R = lerp(s.R, np.radians(np.asarray(rot, float)), k)
        if size is not None: s.K = lerp(s.K, np.asarray(size if hasattr(size, '__len__') else (size,) * 3, float), k)
        return s._snd(sfx, t)
    def pop(s, t=0, dur=.32, sfx='pop'):
        """not there before t, then springs into place"""
        t0 = s.st.at(t); s.V = np.where(s.st.T < t0, 0, s.V); s.mK *= lerp(.12, 1, s._p(t, dur, 'back'))[:, None]; return s._snd(sfx, t)
    def show(s, t): s.V = np.where(s.st.T < s.st.at(t) - 1e-6, 0, 1); return s
    def hide(s, t): s.V = np.where(s.st.T >= s.st.at(t) - 1e-6, 0, s.V); return s
    def away(s, t, dur=.22, sfx=None): s.mK *= (1 - s._p(t, dur, 'in2'))[:, None]; return s.hide(s.st.at(t) + dur)._snd(sfx, t)
    def drop(s, t, h=5, bounce=.22, sfx='thud'):
        """falls from above, lands at t, bounces and squashes"""
        t = s.st.at(t); T = s.st.T; f = .32; k = clamp((t - T) / f); s.V = np.where(T < t - f, 0, s.V); z = h * k ** 1.0 * (k > 0); b, d = t, .34
        for i in range(3): u = (T - b) / d; z = np.where((u >= 0) & (u < 1), bounce * .42 ** i * 4 * u * (1 - u) * h / 4, z); b += d; d *= .62
        s.dP[:, 2] += z; return s.jelly(t, .22)._snd(sfx, t)
    def jelly(s, t, amount=.2, dur=.6):
        """squash and wobble, as if made of rubber"""
        a = s.st.T - s.st.at(t); q = np.where(a >= 0, amount * np.exp(-a * 5 / dur * 1.1) * np.cos(a * 22 / (dur / .6)), 0) * clamp(a / .03); s.mK[:, 2] *= 1 - q; s.mK[:, :2] *= (1 + q * .55)[:, None]; return s
    def hop(s, t, h=.5, dur=.42, sfx=None):
        a = clamp((s.st.T - s.st.at(t)) / dur); s.dP[:, 2] += h * 4 * a * (1 - a); s.jelly(s.st.at(t) + dur, .16); return s._snd(sfx, t)
    def wobble(s, t, deg=12, dur=.8, axis=1, speed=16): a = s.st.T - s.st.at(t); s.dR[:, axis] += np.where(a >= 0, rad(deg) * np.exp(-a * 3.2 / dur) * np.sin(a * speed), 0); return s
    def shake(s, t, dur=.5, amp=.06, seed=1):
        a = s.st.T - s.st.at(t); on = (a >= 0) & (a < dur); k = amp * clamp((dur - a) / .15) * on
        for i in range(3): s.dP[:, i] += k * (np.array([rnd(f, i, seed) for f in range(s.st.N)]) - .5) * 2
        return s
    def turn(s, t, deg, dur=.6, axis=2, ease='io', sfx=None): s.R[:, axis] += rad(deg) * s._p(t, dur, ease); return s._snd(sfx, t)
    def spin(s, per_sec=90, axis=2, t=0): s.dR[:, axis] += rad(per_sec) * np.maximum(0, s.st.T - s.st.at(t)); return s
    def float(s, amp=.08, speed=2.2, phase=0): s.dP[:, 2] += amp * np.sin(s.st.G * speed + phase); return s
    def sway(s, deg=4, speed=2, phase=0, axis=1): s.dR[:, axis] += rad(deg) * np.sin(s.st.G * speed + phase); return s
    def pulse(s, amount=.05, speed=7): s.mK *= (1 + amount * np.sin(s.st.G * speed))[:, None]; return s
    def drive(s, what, fn):
        """fn gets the array of times and returns the offset: what is x, y, z, rx, ry, rz (degrees), size"""
        v = np.asarray(fn(s.st.T), float)
        if what == 'size': s.mK *= v[:, None]
        elif what[0] == 'r': s.dR[:, 'xyz'.index(what[1])] += np.radians(v)
        else: s.dP[:, 'xyz'.index(what)] += v
        return s
    def where(s, t): return tuple((s.P + s.dP)[s.st.frame(t)])

    def bake(s):
        s.st.key(s.o, 'location', s.P + s.dP); s.st.key(s.o, 'rotation_euler', s.R + s.dR); s.st.key(s.o, 'scale', np.maximum(1e-4, s.K * s.mK * s.V[:, None]))


# ------------------------------------------------------------------ the camera
class Camera:
    """shot(t, on=(x, y, z), w=4) : what to look at, and how many units fit across the picture there. dur=0 cuts, dur>0 moves."""
    def __init__(s, st):
        s.st = st; c = bpy.data.cameras.new('cam'); s.o = bpy.data.objects.new('cam', c); st.sc.collection.objects.link(s.o); st.sc.camera = s.o; c.sensor_width = 36; c.clip_end = 400
        s.v = dict(x=0., y=0., z=1.15, w=3.6, yaw=0., pitch=7., roll=0., lens=60., at=.42, blur=0., focus=0.); s.v = {k: np.full(st.N, v) for k, v in s.v.items()}; s.sh = np.zeros((st.N, 3)); s.hand = .6
    def shot(s, t=0, on=None, w=None, dur=0, ease='io', **kw):
        """also yaw, pitch, roll (degrees), lens, at (height in the picture, 0 top), blur (0 sharp to 1 strong background blur), focus (units in front of or behind the subject)"""
        T = s.st.T; t0 = s.st.at(t); k = EASE[ease](clamp((T - t0) / dur)) if dur else (T >= t0 - 1e-6) * 1.0
        if t0 <= 0 and not dur: k = np.ones_like(T)
        if on is not None: kw.update(zip('xyz', on.where(t) if isinstance(on, Thing) else on))
        if w is not None: kw['w'] = w
        for a, b in kw.items():
            if a not in s.v: raise SystemExit(f'shot() does not know "{a}"')
            s.v[a] = np.exp(lerp(np.log(s.v[a]), math.log(b), k)) if a == 'w' else lerp(s.v[a], b, k)
        return s
    def push(s, amount=.08, t=0, dur=None): d = dur or s.st.dur; s.v['w'] *= 1 - amount * smooth((s.st.T - s.st.at(t)) / d * .5 + .0) * 2 * .5 if False else 1 - amount * clamp((s.st.T - s.st.at(t)) / d); return s
    def orbit(s, deg=10, t=0, dur=None): d = dur or s.st.dur; s.v['yaw'] += deg * (clamp((s.st.T - s.st.at(t)) / d) - .5); return s
    def shake(s, t, amp=.12, dur=.4):
        a = s.st.T - s.st.at(t); k = amp * np.exp(-a * 7 / dur * .6) * (a >= 0)
        for i in range(3): s.sh[:, i] += k * (np.array([rnd(f, i, 5) for f in range(s.st.N)]) - .5) * 2
        return s
    def bake(s):
        v, T = s.v, s.st.T; G = s.st.G; w = v['w']; d = w / 2 / (18 * 9 / 16 / v['lens']); yaw, pit = np.radians(v['yaw']), np.radians(v['pitch'])
        for how, sign in ((s.st.cut, 1), (s.st.next_cut, -1)):          # a whip starts in one scene and ends in the next
            if how not in ('whip', 'up', 'zoom'): continue
            a = clamp(1 - T / .22) if sign > 0 else clamp(1 - (s.st.dur - T) / .16); a = a ** 2.2
            if how == 'whip': yaw = yaw + sign * rad(52) * a
            elif how == 'up': pit = pit - sign * rad(40) * a
            else: d = d * (1 + sign * .75 * a) if sign > 0 else d * (1 - .5 * a)
        h = s.hand * w * .0016; o = np.stack([v['x'], v['y'], v['z']], 1) + s.sh
        o[:, 0] += h * (np.sin(G * 1.3) + .6 * np.sin(G * 2.9 + 1)); o[:, 2] += h * (np.sin(G * 1.7 + 2) + .5 * np.sin(G * 3.7))
        pos = o + np.stack([np.sin(yaw) * np.cos(pit), -np.cos(yaw) * np.cos(pit), np.sin(pit)], 1) * d[:, None]
        if how_whip(s.st):                                              # turn on the spot instead of flying around the subject
            y0, p0 = np.radians(v['yaw']), np.radians(v['pitch']); base = o + np.stack([np.sin(y0) * np.cos(p0), -np.cos(y0) * np.cos(p0), np.sin(p0)], 1) * d[:, None]; pos = base
        s.st.key(s.o, 'location', pos); s.st.key(s.o, 'rotation_euler', np.stack([np.pi / 2 - pit, np.radians(v['roll']), yaw], 1))
        c = s.o.data; s.st.key(c, 'lens', v['lens']); s.st.key(c, 'shift_y', -(.5 - v['at'])); c.dof.use_dof = bool((v['blur'] > .01).any())
        if c.dof.use_dof: s.st.key(c.dof, 'focus_distance', d + v['focus'], owner=c, full='dof.focus_distance'); s.st.key(c.dof, 'aperture_fstop', (v['lens'] / 1000) ** 2 / (d * np.maximum(.002, .12 * v['blur']) * .036), owner=c, full='dof.aperture_fstop')


def how_whip(st): return st.cut in ('whip', 'up') or st.next_cut in ('whip', 'up')


# ------------------------------------------------------------------ the stage of one scene
class Stage:
    def __init__(s, tl, i, host=None):
        sc = tl['scenes'][i]; s.sc = bpy.context.scene; s.tl, s.id, s.i = tl, sc['id'], i; s.fps = tl['fps']; s.start = sc['start']; s.dur = sc['end'] - sc['start']; s.n = round(s.dur * s.fps); s.N = s.n + 2 * PAD
        s.words = [dict(w, s=w['s'] - s.start, e=w['e'] - s.start) for w in sc['words']]; s.vis = sc.get('vis', []); s.T = (np.arange(s.N) - PAD) / s.fps
        s.G = s.T + s.start                                             # time in the whole video, so that idle motion runs through the cuts
        s.cut = sc.get('cut'); nxt = tl['scenes'][i + 1] if i + 1 < len(tl['scenes']) else None; s.next_cut = nxt.get('cut') if nxt else None
        s.things, s.grounds, s.rims, s.events, s.notes, s.after, s.hosts, s.labels = [], [], [], [], [], [], [], []; s.cam = Camera(s); s.shot = s.cam.shot; s.make_host = host

    # --- time
    def frame(s, t): return int(np.clip(round(s.at(t) * s.fps) + PAD, 0, s.N - 1))
    def at(s, x):
        if not isinstance(x, str): return float(x)
        m = re.fullmatch(r'\s*(?:word:)?(.*?)(?:#(\d+))?\s*([+-]\s*\d*\.?\d+)?\s*', x); w, n, d = m[1], int(m[2] or 1), float((m[3] or '0').replace(' ', ''))
        norm = lambda q: re.sub(r"[^\w%$]+", '', q.lower()); hit = [q for q in s.words if norm(w) and norm(q['w']).startswith(norm(w))] if w != 'end' else []
        if w == 'end': return s.dur + d
        if not hit and re.fullmatch(r'\d*\.?\d+', w): return float(w) + d
        if len(hit) < n: raise SystemExit(f'{s.id}: the word "{w}" is not spoken in this scene. Spoken: ' + ' '.join(q['w'] for q in s.words))
        return max(0.0, hit[n - 1]['s'] + d)
    def sfx(s, name, t=0, dur=None): s.events.append(dict(t=s.start + s.at(t), n=name, **({'d': dur} if dur else {}))); return s

    # --- things
    def add(s, data, color=None, kind='plastic', at=(0, 0, 0), rot=(0, 0, 0), size=1, parent=None, **kw): return Thing(s, data, color, kind, at, rot, size, parent, **kw)
    def group(s, at=(0, 0, 0), rot=(0, 0, 0), size=1, parent=None): return Thing(s, None, at=at, rot=rot, size=size, parent=parent)
    def ground(s, *a, **k): t = s.add(*a, **k); s.grounds.append(t); return t
    def text(s, txt, size=.5, color='cream', at=(0, 0, 0), rot=(0, 0, 0), kind='plastic', depth=.1, font='head', align='CENTER', parent=None, **kw):
        """big words standing in the scene; glow=.5 makes them shine by themselves"""
        t = Thing(s, text_mesh(txt, size, depth, font=font, align=align), color, kind, at, rot, 1, parent, **kw); s.labels.append((t, txt)); return t
    def host(s, *a, **k): h = s.make_host(s, *a, **k); s.hosts.append(h); return h

    # --- light
    def light(s, at=(-4, -5, 6), to=(0, 0, 1), power=400, color='#ffffff', size=2.5, kind='AREA', spot=40, soft=.4):
        l = bpy.data.lights.new('l', kind); l.energy = power; l.color = lin(color)
        if kind == 'AREA': l.shape = 'DISK'; l.size = size
        elif kind == 'SPOT': l.spot_size = rad(spot); l.spot_blend = soft; l.shadow_soft_size = size * .2
        elif kind == 'SUN': l.angle = rad(size)
        else: l.shadow_soft_size = size
        o = bpy.data.objects.new('l', l); s.sc.collection.objects.link(o); o.visible_camera = False; o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return Light(s, o)
    def sky(s, color='navy', strength=.35, top=None):
        """the light that comes from everywhere, and what is seen behind everything"""
        w = bpy.data.worlds.new('w'); s.sc.world = w; g = Nodes(w.node_tree); b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[1].default_value = strength
        if top is None: b.inputs[0].default_value = (*lin(color), 1)
        else: z = g.v('SeparateXYZ', g('TexCoord').outputs['Generated']); n = w.node_tree.nodes[-1]; g.link(g.mix(g.step(n.outputs[2], -.12, .45), color, top), b.inputs[0])
        return s

    # --- keyframes
    def key(s, idb, path, arr, owner=None, index=None, full=None):
        arr = np.asarray(arr, float); owner = owner or idb; full = full or path
        if arr.ndim == 1: arr = arr[:, None]; idx = [index if index is not None else -1]
        else: idx = range(arr.shape[1])
        for j, i in enumerate(idx):
            v = arr[:, j]; q = v[PAD]
            if np.ptp(v) < 1e-6:
                if path.startswith('['): idb[path[2:-2]] = float(q)
                elif i < 0: setattr(idb, path, float(q))
                else: getattr(idb, path)[i] = float(q)
                continue
            ad = owner.animation_data or owner.animation_data_create()
            if not ad.action: ad.action = bpy.data.actions.new('a')
            fc = ad.action.fcurve_ensure_for_datablock(owner, full, **({'index': i} if i >= 0 else {})); n = len(v); co = np.empty(2 * n, np.float32); co[0::2] = np.arange(n) - PAD; co[1::2] = v
            fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.full(n, 1, np.uint8)); fc.update()

    def finish(s):
        for f in s.after: f()
        for t in s.things: t.bake()
        s.cam.bake()
        if s.rims and s.grounds:                                        # light from behind draws edges, it should not glare on the floor
            c = bpy.data.collections.new('grounds'); [c.objects.link(t.o) for t in s.grounds]
            for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'
            for l in s.rims: l.o.light_linking.receiver_collection = c


    def watch(s):
        """look at the finished scene like a viewer: is the face in the picture, are the words readable, do the captions cover anything?"""
        from bpy_extras.object_utils import world_to_camera_view as view
        cap = next((q for q in (s.tl['scenes'][s.i].get('capY'), (s.tl.get('captions') or {}).get('y')) if q), .69); talk = bool(s.words) and s.tl['scenes'][s.i].get('captions') is not False and (s.tl.get('captions') or {}).get('style') != 'none'; seen = {}; times = [k * .4 for k in range(int(s.dur / .4) + 1)]
        def flat(o, p): q = view(s.sc, s.cam.o, o.matrix_world @ Vector(p)); return q.x, 1 - q.y, q.z
        for t in times:
            if (s.cut and t < .3) or (s.next_cut and s.dur - t < .2): continue
            f = s.frame(t); s.sc.frame_set(f - PAD)
            for k, h in enumerate(s.hosts):
                if h.V[f] < .5: continue
                x, y, z = flat(h.body.o, (0, -.2, 1.35)); say = lambda m: seen.setdefault((f'the face of the host {m}', k), []).append(t)
                if not (.04 < x < .96 and .05 < y < .95) or z < 0: say('is outside the picture')
                elif talk and abs(y - cap) < .055: say('is under the captions')
            for g, txt in s.labels:
                if g.V[f] < .5 or min(g.o.matrix_world.to_scale()) < .3 * max(1e-6, max(g.K[f])): continue
                B = [flat(o, c) for o in [g.o, *g.o.children_recursive] if o.type == 'MESH' for c in o.bound_box]; X, Y = [b[0] for b in B], [b[1] for b in B]; say = lambda m: seen.setdefault((f'the words "{txt[:24]}" {m}', txt), []).append(t)
                if min(X) < .02 or max(X) > .98: say(f'run off the side (x {min(X):.2f} to {max(X):.2f})'.split(' (')[0])
                elif min(Y) < .10: say('are under the top bar of the app')
                elif talk and max(Y) > cap - .035 and min(Y) < cap + .035 and max(X) > .2 and min(X) < .8: say('are under the captions')
                elif (max(Y) - min(Y)) / max(1, txt.count('\n') + 1) < .024: say('are too small for a phone')
        return [f'{s.id} @{s.start + ts[0]:.1f}s {m}' for (m, _), ts in seen.items() if len(ts) > 1 or len(times) < 4]


class Light:
    def __init__(s, st, o): s.st, s.o = st, o; s.e = np.full(st.N, o.data.energy); s.st.after.append(lambda: st.key(o.data, 'energy', s.e))
    def set(s, t, power, dur=.15): s.e = lerp(s.e, power, smooth((s.st.T - s.st.at(t)) / max(dur, 1e-3))); return s
    def flicker(s, amount=.3, speed=11): s.e = s.e * (1 - amount * np.array([rnd(int(g * speed), 3) for g in s.st.G])); return s
    def move(s, fn): P = np.array([fn(t) for t in s.st.T]); s.st.after.append(lambda: s.st.key(s.o, 'location', P)); return s


# ------------------------------------------------------------------ drawings cut out of thick plastic
def cutout(st, name, size=1.5, depth=.16, at=(0, 0, 0), rot=(0, 0, 0), kind='plastic', parent=None, layer=.028, colors=None):
    """a prop from any flat drawing: short.py prop DIR cow  ->  cutout(s, 'cow', 1.6), or a map: short.py map DIR border Canada usa. It stands on its lower edge. colors swaps colours: {'#9b9b9b': 'red'}"""
    import json; f = os.path.join(st.dir, 'assets', name + '.json')
    if not os.path.exists(f): raise SystemExit(f'{st.id}: no assets/{name}.json; run: short.py prop DIR {name}')
    j = json.load(open(f)); g = Thing(st, None, at=at, rot=rot, size=size, parent=parent, name=name); d = depth / size; l = layer / size
    for i, (c, R) in enumerate(j['layers']):
        t = d if j.get('flat') else d + i * l; me = slab(R[0], t, R[1:]) if j.get('flat') else plate(R[0], t, min(.018, d * .2), R[1:]); me.transform(Matrix.Translation((0, d / 2 - t / 2, 0))); g.add(me, (colors or {}).get(c, c), kind)
    g.h = j['h'] * size; g.w = j['w'] * size
    if 'geo' in j:                                                      # a map: g.spot(lon, lat) is where a city lies, for pins, flags and trails
        from geo3d import project
        q = j['geo']; g.spot = lambda lon, lat, y=-.12: (at[0] + ((lambda p: p[0])(project(lon, lat, q['lon0'], q['lat0'])) - q['x']) * q['k'] * size, at[1] - depth / 2 + y, at[2] + (project(lon, lat, q['lon0'], q['lat0'])[1] - q['y']) * q['k'] * size)
    return g
