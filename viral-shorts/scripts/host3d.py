"""host3d.py - the channel's own host: the Snackumentary cookie (a cookie that is also a film reel), with a face that acts and talks, and a wardrobe."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from kit3d import *
from kit3d import Nodes, _mats

H = .21                    # half the thickness of the cookie
C = 1.24                   # height of its middle above the floor
BITES = [[(.70, .80, .19), (.90, .62, .17), (.53, .97, .16)], [(-.99, -.12, .2), (-1.0, .16, .17), (-.95, -.36, .15)], [(.02, 1.06, .2), (-.24, 1.03, .17), (.24, 1.05, .14)], [(.62, -.86, .21), (.86, -.66, .17), (.40, -1.0, .16)]]


def outline(a, bites):
    """distance from the middle to the edge at angle a, with bites taken out"""
    r = 1 + .010 * np.sin(5 * a + 1) + .008 * np.sin(9 * a + 2.3) + .005 * np.sin(17 * a); d = np.stack([np.cos(a), np.sin(a)], -1)
    for x, z, q in (c for b in bites for c in b):
        b = d[..., 0] * x + d[..., 1] * z; c = x * x + z * z - q * q; disc = b * b - c; near = b - np.sqrt(np.maximum(disc, 0)); r = np.where((disc > 0) & (b > 0) & (near < r), near, r)
    return r


def cookie_mesh(bites):
    na, nr = 288, 30; a = np.linspace(0, 2 * np.pi, na, endpoint=False); R = outline(a, bites); q = np.sin(np.linspace(0, np.pi / 2, nr)) ** .82; v, f = [], []
    for side in (-1, 1):
        for i, p in enumerate(q):
            y = side * H * (1 - p ** 4.2) ** (1 / 2.6); x, z = R * p * np.cos(a), R * p * np.sin(a); bump = .010 * np.sin(x * 7 + 1) * np.sin(z * 8 + 2) + .006 * np.sin(x * 17 + z * 13) * (p < .97)
            v += list(zip(x, np.full(na, y) + side * bump * (1 - p ** 6), z))
        k = 0 if side < 0 else na * nr
        for i in range(nr - 1):
            for j in range(na): l = (j + 1) % na; c = (k + i * na + j, k + i * na + l, k + (i + 1) * na + l, k + (i + 1) * na + j); f.append(c if side < 0 else c[::-1])
    for j in range(na): l = (j + 1) % na; f.append(((nr - 1) * na + j, (nr - 1) * na + l, na * nr + (nr - 1) * na + l, na * nr + (nr - 1) * na + j))
    me = mesh(v, f, 'cookie'); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); return me


def cookie_mat(bites):
    m = bpy.data.materials.new('dough'); g = Nodes(m.node_tree); b = m.node_tree.nodes['Principled BSDF']; I = b.inputs; co = g('TexCoord').outputs['Object']; xyz = g('SeparateXYZ', co); x, y, z = xyz.outputs
    n = g('TexNoise', Scale=3.2, Detail=4, Roughness=.6); g.link(co, n.inputs['Vector']); r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', x, x), g.math('MULTIPLY', z, z)))
    edge = g.step(g.math('ADD', r, g.math('MULTIPLY', g.math('SUBTRACT', n.outputs[0], .5), .22)), .72, 1.0); col = g.mix(edge, '#f0ab45', '#c9741f'); spots = g.step(n.outputs[0], .55, .75); col = g.mix(g.math('MULTIPLY', spots, .35), col, '#d98a2b')
    for q in (c for b_ in bites for c in b_):                            # fresh crumb inside a bite
        d = g.math('SQRT', g.math('ADD', g.math('POWER', g.math('SUBTRACT', x, q[0]), 2), g.math('POWER', g.math('SUBTRACT', z, q[1]), 2))); col = g.mix(g.step(d, q[2] + .055, q[2] + .02), col, '#ffd592')
    for sx in (-1, 1):                                                    # cheeks
        d = g.math('SQRT', g.math('ADD', g.math('POWER', g.math('SUBTRACT', x, sx * .55), 2), g.math('POWER', g.math('SUBTRACT', z, -.12), 2))); col = g.mix(g.math('MULTIPLY', g.math('MULTIPLY', g.step(d, .16, .03), .55), g.step(y, .05, -.05)), col, '#f0603a')
    g.link(col, I['Base Color']); I['Roughness'].default_value = .5; I['Coat Weight'].default_value = .18; I['Coat Roughness'].default_value = .25; I['Subsurface Weight'].default_value = .0
    n2 = g('TexNoise', Scale=26, Detail=2); g.link(co, n2.inputs['Vector']); bp = g('Bump', Strength=.16, Distance=.03); g.link(n2.outputs[0], bp.inputs['Height']); bp2 = g('Bump', Strength=.3, Distance=.06); g.link(n.outputs[0], bp2.inputs['Height']); g.link(bp.outputs[0], bp2.inputs['Normal']); g.link(bp2.outputs[0], I['Normal']); return m


def eye_mat():
    """the pupil, its highlight and the ring around the eye are painted by the shader, so the eye can look anywhere"""
    m = bpy.data.materials.new('eye'); g = Nodes(m.node_tree); I = m.node_tree.nodes['Principled BSDF'].inputs; x, y, z = g('SeparateXYZ', g('TexCoord').outputs['Object']).outputs; px, py, ps = g.prop('px'), g.prop('py'), g.prop('ps')
    dist = lambda cx, cz: g.math('SQRT', g.math('ADD', g.math('POWER', g.math('SUBTRACT', x, cx), 2), g.math('POWER', g.math('SUBTRACT', z, cz), 2)))
    size = g.math('MULTIPLY', ps, .125); d = dist(px, py); col = g.mix(g.step(d, g.math('ADD', size, .012), size), '#fffaf0', '#1d0d08')
    hl = g.step(dist(g.math('ADD', px, g.math('MULTIPLY', size, .36)), g.math('ADD', py, g.math('MULTIPLY', size, .42))), g.math('MULTIPLY', size, .36), g.math('MULTIPLY', size, .26)); hl2 = g.step(dist(g.math('SUBTRACT', px, g.math('MULTIPLY', size, .34)), g.math('SUBTRACT', py, g.math('MULTIPLY', size, .4))), g.math('MULTIPLY', size, .2), g.math('MULTIPLY', size, .12))
    hl = g.math('MAXIMUM', hl, g.math('MULTIPLY', hl2, .7)); col = g.mix(hl, col, '#ffffff'); g.link(col, I['Base Color']); I['Roughness'].default_value = .12; I['Coat Weight'].default_value = 1; g.link(g.mix(hl, '#000000', '#ffffff'), I['Emission Color']); I['Emission Strength'].default_value = 1; return m


def mouth_mesh():
    """a closed line that shape keys open, widen, round and bend"""
    nu, nv = 41, 11; W = .2; T = .021; v, f, U = [], [], []
    for y in (0, .05):
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1); e = (1 - abs(u) ** 3) ** .5
            for j in range(nv): k = j / (nv - 1); v.append((W * u, y, (2 * k - 1) * T * max(.0, e))); U.append((u, k, e))
    for s in (0, 1):
        o = s * nu * nv
        for i in range(nu - 1):
            for j in range(nv - 1): c = (o + i * nv + j, o + (i + 1) * nv + j, o + (i + 1) * nv + j + 1, o + i * nv + j + 1); f.append(c if s == 0 else c[::-1])
    for i in range(nu - 1):
        for j in (0, nv - 1): c = (i * nv + j, (i + 1) * nv + j, nu * nv + (i + 1) * nv + j, nu * nv + i * nv + j); f.append(c[::-1] if j == 0 else c)
    me = mesh(v, f, 'mouth'); o = bpy.data.objects.new('mouth', me); o.shape_key_add(name='base'); V, U = np.array(v), np.array(U); u, k, e = U.T; bow = np.sqrt(np.maximum(0, 1 - u * u))
    def key(name, dx=0, dz=0):
        q = o.shape_key_add(name=name); q.slider_min, q.slider_max = -2, 2; w = V.copy(); w[:, 0] += dx; w[:, 2] += dz; q.data.foreach_set('co', w.astype(np.float32).ravel())
    key('open', 0, bow * lerp(-.27, .03, k)); key('wide', V[:, 0] * .5); key('smile', V[:, 0] * .08, .13 * u * u - .06); key('round', V[:, 0] * -.45, bow * lerp(-.02, .05, k)); key('skew', 0, .07 * u); return o


def mouth_mat():
    m = bpy.data.materials.new('mouth'); g = Nodes(m.node_tree); I = m.node_tree.nodes['Principled BSDF'].inputs; x, y, z = g('SeparateXYZ', g('TexCoord').outputs['Object']).outputs; op = g.prop('op'); te = g.prop('te')
    zb = g.math('MULTIPLY', op, -.27); d = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', x, x), g.math('POWER', g.math('SUBTRACT', z, g.math('ADD', zb, .015)), 2)))
    col = g.mix(g.math('MULTIPLY', g.step(d, .125, .11), g.step(op, .2, .4)), '#2a0d0c', '#ff6f7d'); zt = g.math('ADD', g.math('MULTIPLY', op, .03), -.028); top = g.math('MULTIPLY', g.step(z, zt, g.math('ADD', zt, .008)), g.step(op, .3, .5)); top = g.math('MULTIPLY', top, g.step(g.math('ABSOLUTE', x), .16, .14))
    col = g.mix(top, col, '#fffaf0'); grid = g.step(g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', x, 13)), .5)), .06, .1); col = g.mix(te, col, g.mix(grid, '#7a5a48', '#fffaf0'))
    g.link(col, I['Base Color']); I['Roughness'].default_value = .25; I['Coat Weight'].default_value = .6; return m


HANDS = dict(
    mitt=[((0, 0, .15), .125), ((-.05, -.01, .13), (-.045, -.02, .33), .075), ((.055, -.01, .13), (.05, -.02, .32), .073), ((-.09, -.04, .1), (-.18, -.07, .21), .052)],
    open=[((0, 0, .15), .125), ((-.07, 0, .18), (-.13, 0, .39), .05), ((0, 0, .2), (0, 0, .43), .052), ((.07, 0, .18), (.13, 0, .38), .049), ((-.08, -.03, .1), (-.24, -.04, .19), .05)],
    fist=[((0, 0, .17), .145), ((-.07, -.07, .22), (.07, -.08, .22), .07), ((-.07, -.06, .13), (.07, -.07, .13), .065), ((-.1, -.06, .1), (.0, -.14, .16), .05)],
    point=[((0, 0, .15), .13), ((-.045, 0, .2), (-.045, -.01, .47), .053), ((.02, -.07, .21), (.09, -.06, .2), .062), ((.02, -.07, .12), (.09, -.06, .12), .058), ((-.1, -.05, .1), (-.0, -.13, .15), .048)],
    thumb=[((0, 0, .17), .145), ((-.07, -.07, .22), (.07, -.08, .22), .07), ((-.07, -.06, .13), (.07, -.07, .13), .065), ((-.12, -.01, .15), (-.2, -.01, .36), .056)],
    grip=[((0, .02, .13), .12), ((-.05, 0, .17), (-.05, -.15, .26), .055), ((.04, 0, .17), (.04, -.15, .26), .054), ((-.09, -.03, .1), (-.09, -.17, .13), .05)])

#            brow height   brow angle   lid closed    lower lid  lid slant   pupil  smile  open  wide round teeth  where the eyes drift
MOODS = dict(
    neutral=dict(), happy=dict(bz=.05, br=5, ld=.14, sm=.85, op=.22, wd=.25), excited=dict(bz=.13, sm=.9, op=.85, wd=.35, ps=1.18), proud=dict(bz=.04, lu=.38, ld=.12, sm=.8, wd=.1), smug=dict(bz=(-.02, .09), br=(-8, 6), lu=.4, ld=.16, sm=.6, sk=.9, wd=-.1),
    worried=dict(bz=.05, br=20, lr=8, sm=-.55, wd=-.3), scared=dict(bz=.12, br=24, sm=-.7, op=.3, wd=.35, ps=.5, te=1), sad=dict(br=22, lu=.34, lr=14, sm=-.85, wd=-.25, py=-.03), angry=dict(bz=-.07, br=-24, lu=.3, lr=-16, sm=-.65, wd=.05), furious=dict(bz=-.08, br=-28, lu=.26, lr=-20, sm=-.5, op=.4, wd=.4, te=1, ps=.7),
    suspicious=dict(bz=(-.05, .06), br=(-14, -4), lu=.48, ld=.2, sm=-.2, wd=-.35, sk=.3), shocked=dict(bz=.17, br=6, sm=-.1, op=.9, wd=-.2, rd=.5, ps=.55), curious=dict(bz=(.02, .13), br=(-3, 8), lu=.05, sm=.15, wd=-.4, ps=1.12), thinking=dict(bz=(.1, -.02), br=(6, -8), lu=.18, sm=-.15, wd=-.5, sk=-.5, px=.05, py=.07),
    sleepy=dict(bz=-.02, lu=.72, sm=.05, wd=-.4), asleep=dict(bz=-.02, lu=1, sm=.15, wd=-.5), disgusted=dict(bz=(-.04, .02), br=(-10, 4), lu=.35, ld=.3, sm=-.75, sk=.5, wd=-.05), innocent=dict(bz=.1, br=16, sm=.35, wd=-.45, ps=1.3), love=dict(bz=.08, br=8, ld=.1, sm=.8, op=.15, ps=1.45), grin=dict(bz=.05, ld=.2, sm=.8, op=.32, wd=.45, te=1), laughing=dict(bz=.08, br=8, lu=1, ld=.0, sm=.9, op=.9, wd=.35), hurt=dict(bz=-.03, br=18, lu=.8, ld=.3, sm=-.6, op=.25, wd=.3, te=1))
BASE = dict(bz=0, br=0, lu=.06, ld=0, lr=0, ps=1, sm=.35, op=0, wd=0, rd=0, sk=0, te=0, px=0, py=0)

#            out, forward, up from the middle of the cookie, roll (0 = fingers up, + = outwards), hand shape
POSES = dict(
    rest=(1.13, .18, -.32, 155, 'mitt'), down=(1.06, .1, -.55, 172, 'mitt'), up=(1.2, .22, .62, 14, 'open'), cheer=(1.08, .16, 1.0, 8, 'fist'), shrug=(1.34, .34, -.02, 62, 'open'), hips=(1.0, .24, -.42, -118, 'fist'), think=(.34, .56, -.62, -22, 'fist'), cheek=(.66, .44, -.38, -16, 'open'), cover=(.36, .5, .0, -14, 'open'),
    front=(.5, .66, -.42, -40, 'grip'), side=(1.4, .3, .02, 84, 'open'), point=(1.36, .3, .12, 88, 'point'), pointup=(1.02, .4, .5, 4, 'point'), camera=(.86, .8, -.1, 6, 'point'), wave=(1.24, .24, .58, 12, 'open'), thumb=(.98, .5, -.05, 6, 'thumb'), salute=(.62, .42, .5, -52, 'mitt'), fists=(.72, .6, -.18, -8, 'fist'), hold=(.9, .5, -.2, 20, 'grip'), mouth=(.2, .5, -.62, -8, 'open'), behind=(.7, -.5, -.3, 170, 'mitt'))


class Host(Thing):
    def __init__(s, st, x=0, y=0, z=0, size=1, turn=0, mood='neutral', hands='rest', hat=None, wear=(), talk=True, bites=1, look=(0, 0), hidden=False):
        super().__init__(st, None, at=(x, y, z), rot=(0, 0, turn), size=size, name='host'); N = st.N; s.talking = talk
        s.ch = {k: np.full((N, 2) if k in ('bz', 'br', 'lu', 'ld', 'lr') else N, float(v)) for k, v in BASE.items()}; s.ch['br'][:, 1] = 0; s.look_ = np.tile(np.array(look, float), (N, 1)); s.blinks = np.zeros(N); s.lean = np.zeros((N, 2)); s.squash = np.ones(N); s.body_z = np.zeros(N); s.steps = np.zeros((N, 2)); s.stepx = np.zeros((N, 2)); s.accents = np.zeros(N)
        s.hp = np.zeros((N, 2, 3)); s.hr = np.zeros((N, 2)); s.shape = [np.full(N, 'mitt', dtype=object) for _ in range(2)]; s.hn = np.ones(N); s.hands(-1, hands, dur=0)
        s.body = s.group(); s.face_y = -H; choc = mat('choc', 'choc'); s.shells = []; s.chewed = min(bites, len(BITES)); s.eaten = []
        for n in range(s.chewed, len(BITES) + 1): s.shells.append(None)
        s._shell(s.chewed, 0)
        for i, a in enumerate((90, 162, 234, 306, 18)): c = s.body.add(ball(.15, 1, .46, 1), choc, at=(.73 * math.cos(rad(a)), -H + .012, C + .73 * math.sin(rad(a))))
        s.body.add(ball(.062, 1, .8, 1), choc, at=(0, -H - .005, C - .055)); em = eye_mat(); s.eyes, s.lids, s.brows = [], [], []; lid = mat('#dc9434', 'clay', bump=.05, rough=.5)
        for i, sx in enumerate((-1, 1)):
            e = s.body.group(at=(sx * .285, -H + .005, C + .215), size=(1, .52, 1)); b = e.add(ball(.262, seg=48), em); s.eyes.append(b); up = e.group(); dn = e.group(); r = up.group(); r2 = dn.group(); r.add(half(.282), lid); r2.add(half(.276), lid); s.lids.append((up, r, r2)); br = s.body.add(pill(.036, .25), choc, at=(sx * .285, -H - .13, C + .53)); br.o.data.transform(Matrix.Translation((0, 0, -.125))); s.brows.append(br)
        s.mouth = Thing(st, mouth_mesh(), at=(0, -H - .02, C - .31), parent=s.body); s.mouth.o.data.materials.append(mouth_mat()); s.arms, s.legs, s.paws, s.shoes = [], [], [], []; glove = mat('#fff4e2', 'clay', rough=.45, bump=.03); limb = mat('#4a2417', 'plastic', rough=.4); boot = mat('teal', 'plastic')
        for i, sx in enumerate((-1, 1)):
            s.arms.append(limb_curve(s, .05, limb)); s.legs.append(limb_curve(s, .058, limb)); p = s.group(); s.paws.append((p, {k: p.add(paw(k, sx), glove) for k in HANDS})); p.add(ring(.085, .036), glove, at=(0, 0, .015))
            f = s.group(); f.add(blob([((0, .02, .13), .14), ((0, -.04, .11), (0, -.2, .095), .125)], .025, 6), boot); f.add(ring(.085, .036), glove, at=(0, .02, .235)); s.shoes.append(f)
        if mood != 'neutral': s.mood(-1, mood, 0)
        s.hat = s.wear(hat) if hat else None
        for w in ([wear] if isinstance(wear, str) else wear): s.wear(w)
        if hidden: s.V[:] = 0
        t = .9 + rnd(st.i, 4) * .8
        while t < st.dur: s.blink(t); t += 1.6 + 2.2 * rnd(t, st.i)
        st.after.insert(0, s._pose)

    def _shell(s, n, t):
        me = cookie_mesh(BITES[:n]); me.materials.append(cookie_mat(BITES[:n])); b = s.body.add(me, at=(0, 0, C)); 
        if t > 0: b.show(t)
        s.shells[n - s.chewed if n - s.chewed < len(s.shells) else -1] = b; s.cur = b; s.ncur = n; return b

    # --- acting
    def _set(s, k, t, v, dur, ease='out'):
        q = s._p(t, dur, ease) if dur else (s.st.T >= s.st.at(t) - 1e-6) * 1.0; a = s.ch[k]; v = np.asarray(v, float); s.ch[k] = lerp(a, v, q[:, None] if a.ndim == 2 else q)
    def mood(s, t, name, dur=.16, **more):
        """change the face: see MOODS"""
        if name not in MOODS: raise SystemExit(f'no mood "{name}"; have: {", ".join(MOODS)}')
        for k, v in {**BASE, **MOODS[name], **more}.items():
            if s.ch[k].ndim == 2: v = v if hasattr(v, '__len__') else (v, v)
            s._set(k, t, v, dur)
        if dur: s.body.jelly(t, .05, .4)
        return s
    def look(s, t, to='camera', dur=.12):
        """left, right, up, down, camera, a pair (x, z) from -1 to 1, or a Thing"""
        d = dict(camera=(0, 0), left=(-1, 0), right=(1, 0), up=(0, 1), down=(0, -1), upleft=(-.8, .8), upright=(.8, .8), downleft=(-.8, -.8), downright=(.8, -.8))
        if isinstance(to, Thing): a, b = np.array(to.where(t)), np.array(s.where(t)) + (0, 0, C * s.K[0, 2] + .2); v = (a - b)[[0, 2]]; v = v / max(.9, np.linalg.norm(v))
        else: v = np.array(d[to] if isinstance(to, str) else to, float)
        q = s._p(t, dur, 'out') if dur else (s.st.T >= s.st.at(t) - 1e-6) * 1.0; s.look_ = lerp(s.look_, v, q[:, None]); return s
    def blink(s, t, dur=.15): a = np.abs(s.st.T - s.st.at(t)) / (dur / 2); s.blinks = np.maximum(s.blinks, clamp(1.25 - a)); return s
    def hands(s, t, pose, dur=.26, ease='back', side='both', to=None):
        """a pose for both hands, or side='L' / 'R' (as seen on screen). to=(x, z) or a Thing sends the hand there"""
        if pose not in POSES: raise SystemExit(f'no hand pose "{pose}"; have: {", ".join(POSES)}')
        o, f, u, r, sh = POSES[pose]; q = s._p(t, dur, ease) if dur else (s.st.T >= s.st.at(t) - 1e-6) * 1.0
        for i, sx in enumerate((-1, 1)):
            if side != 'both' and 'LR'[i] != side: continue
            p = np.array([sx * o, -f, C + u]); roll = r
            if to is not None:
                w = np.array(to.where(t)) if isinstance(to, Thing) else np.array([to[0], 0, to[1]], float); b = np.array(s.where(t)); d = (w - b) / s.K[0, 0]; d = np.array([d[0], 0, d[2] - C]); n = np.linalg.norm(d) or 1; reach = min(1.45, max(.75, n - .55)); p = np.array([d[0] / n * reach, -.45, C + d[2] / n * reach]); roll = math.degrees(math.atan2(d[0], d[2])) * sx
            s.hp[:, i] = lerp(s.hp[:, i], p, q[:, None]); s.hr[:, i] = lerp(s.hr[:, i], roll, q); s.shape[i][s.st.T >= s.st.at(t) + dur * .3] = sh
        return s
    def point(s, t, to='right', side=None, dur=.26, sfx=None):
        """point left, right, up, at the camera, at a place (x, z) or at a Thing; the eyes follow"""
        if isinstance(to, str): side = side or ('L' if to == 'left' else 'R'); s.hands(t, dict(up='pointup', camera='camera').get(to, 'point'), dur, side=side); s.look(t, to)
        else: w = to.where(t) if isinstance(to, Thing) else (to[0], 0, to[1]); side = side or ('L' if w[0] < s.where(t)[0] else 'R'); s.hands(t, 'point', dur, side=side, to=to); s.look(t, to if isinstance(to, Thing) else ((w[0] - s.where(t)[0]) / 1.5, (w[2] - C) / 1.5))
        return s._snd(sfx, t)
    def tilt(s, t, side=0, fwd=0, dur=.25, ease='back'): q = s._p(t, dur, ease)[:, None]; s.lean = lerp(s.lean, np.array([fwd, side], float), q); return s
    def nod(s, t, times=2, deg=9): a = s.st.T - s.st.at(t); s.lean[:, 0] += np.where((a > 0) & (a < times * .26), deg * np.sin(a / .26 * np.pi) ** 2, 0); return s
    def shake_head(s, t, times=2, deg=16): a = s.st.T - s.st.at(t); s.dR[:, 2] += np.where((a > 0) & (a < times * .3), rad(deg) * np.sin(a / .3 * 2 * np.pi), 0); return s
    def shiver(s, t, dur=.8, deg=3): a = s.st.T - s.st.at(t); s.lean[:, 1] += np.where((a > 0) & (a < dur), deg * np.sin(a * 70), 0); return s
    def wave(s, t, dur=1.2, side='R'): s.hands(t, 'wave', side=side); a = s.st.T - s.st.at(t) - .15; s.hr[:, 'LR'.index(side)] += np.where((a > 0) & (a < dur), 24 * np.sin(a * 15), 0); return s
    def clap(s, t, times=3): a = s.st.T - s.st.at(t); s.hands(t, 'front', .15); k = np.where((a > 0) & (a < times * .24), .16 * np.cos(a / .24 * 2 * np.pi), 0); s.hp[:, 0, 0] -= k; s.hp[:, 1, 0] += k; return s
    def hop(s, t, h=.45, dur=.4, sfx='boing'):
        """crouch, jump, land and wobble"""
        t = s.st.at(t); a = (s.st.T - t) / dur; s.dP[:, 2] += np.where((a > 0) & (a < 1), h * 4 * a * (1 - a), 0); s.squash += np.where((a > -.35) & (a <= 0), -.16 * np.sin((a + .35) / .35 * np.pi), 0) + np.where((a > 0) & (a < 1), .1 * np.sin(a * np.pi), 0); s.body.jelly(t + dur, .2); return s._snd(sfx, t)
    def walk(s, t, to, dur=1.0, bounce=.09):
        """waddle to x or (x, y)"""
        t = s.st.at(t); p = s.P[s.st.frame(t)].copy(); q = np.array([to, p[1]] if not hasattr(to, '__len__') else to, float); k = lerp(p[:2], q, s._p(t, dur, 'io')[:, None]); on = s.st.T >= t; s.P[on, :2] = k[on]; a = (s.st.T - t) / dur; go = np.where((a > 0) & (a < 1), np.sin(np.pi * clamp(a)) ** .5, 0); ph = (s.st.T - t) * 13
        s.dP[:, 2] += go * bounce * np.abs(np.sin(ph)); s.lean[:, 1] += go * 7 * np.sin(ph); s.steps[:, 0] += go * .16 * np.maximum(0, np.sin(ph)); s.steps[:, 1] += go * .16 * np.maximum(0, -np.sin(ph)); d = np.sign(q[0] - p[0]) if abs(q[0] - p[0]) > .05 else 0; s.dR[:, 2] += go * rad(24) * d; return s
    def enter(s, t, how='left', dur=.5, sfx='whoosh'):
        """come in from left, right, below or above; not there before"""
        t0 = s.st.at(t); s.V = np.where(s.st.T < t0, 0, s.V)
        if how == 'above': s.V[:] = 1; return s.drop(t0 + .32, 6)
        v = dict(left=(-5, 0, 0), right=(5, 0, 0), below=(0, 0, -3.4))[how]; s.dP += np.array(v, float) * (1 - s._p(t0, dur, 'back' if how == 'below' else 'out'))[:, None]; s.lean[:, 1] += (1 - s._p(t0, dur * 1.3, 'back')) * v[0] * 4; s.body.jelly(t0 + dur * .8, .14); return s._snd(sfx, t0)
    def bite(s, t, crumbs=26):
        """someone takes a bite out of the host"""
        if s.ncur >= len(BITES): return s
        t = s.st.at(t); old, b = s.cur, BITES[s.ncur]; old.hide(t); s._shell(s.ncur + 1, max(t, .001)); s.st.sfx('crunch', t); x, z, _ = b[0]; s.crumbs(t, (x, z), crumbs); s.body.jelly(t, .16); return s
    def crumbs(s, t, at=(0, 0), n=20, power=1.0):
        m = [mat('#f0ab45', 'clay'), mat('#ffd592', 'clay'), mat('choc', 'choc')]; t = s.st.at(t); a = s.st.T - t
        for i in range(n):
            c = s.add(ball(.02 + .035 * rnd(i, 1), 1, 1, .8, seg=10), m[i % 7 // 3], at=(at[0], -H, C + at[1]), rot=(360 * rnd(i, 7), 0, 90 * rnd(i, 8))); vx, vy, vz = (rnd(i, 2) - .5) * 3.4 * power + at[0] * 1.2, -.4 - 1.6 * rnd(i, 3), 1.2 + 2.6 * rnd(i, 4) * power; g = 9.0; h0 = C + at[1]; land = (vz + math.sqrt(vz * vz + 2 * g * h0)) / g; b = clamp(a, 0, land)
            c.dP += np.stack([vx * b, vy * b, vz * b - g * b * b / 2], 1); c.V = np.where(a < 0, 0, 1.0); c.dR[:, 0] += b * 9
        return s
    def wear(s, name, color=None, tilt=0):
        import wardrobe3d; return wardrobe3d.dress(s, name, color, tilt)

    # --- put everything together, frame by frame
    def _pose(s):
        st, T, G, c = s.st, s.st.T, s.st.G, s.ch; vo, vw, vr = visemes(st) if s.talking else (np.zeros(st.N),) * 3; quiet = 1 - .75 * c['te']; big = c['op'] > .5
        op = np.maximum(c['op'] * np.where(vo + vw + vr > .02, .35 if s.talking else 1, 1) if s.talking and not big.any() else c['op'] * (1 - .45 * clamp(vo.max() and _talk(st) * 1.0)), vo * .85 * quiet) if s.talking else c['op']
        if s.talking:                                                    # lean into the words that matter
            for w in st.words:
                if w.get('em'): a = T - w['s']; s.accents += np.where((a > -.06) & (a < .34), np.sin((a + .06) / .4 * np.pi), 0)
        ac = clamp(s.accents); s.lean[:, 0] += 5 * ac; bz = c['bz'] + (.045 * ac)[:, None]; idle = np.sin(G * 2.1); sq = s.squash + .010 * idle + .03 * ac * np.sin(T * 18) * 0 - .035 * ac; lean = s.lean + np.stack([np.zeros_like(G), 1.3 * np.sin(G * 1.15)], 1)
        s.body.mK *= np.stack([1 / np.sqrt(sq), 1 / np.sqrt(sq), sq], 1); s.body.dR[:, 0] += np.radians(lean[:, 0]); s.body.dR[:, 1] += np.radians(lean[:, 1])
        lx, lz = s.look_[:, 0] * .092 + c['px'], s.look_[:, 1] * .085 + c['py']; dart = np.array([(rnd(int(g * .9), 1) - .5, rnd(int(g * .9), 2) - .5) for g in G]) * .012
        for i, sx in enumerate((-1, 1)):
            e = s.eyes[i]
            for k, v in (('px', lx + dart[:, 0]), ('py', lz + dart[:, 1]), ('ps', c['ps'])): e.o[k] = 0.0; st.key(e.o, f'["{k}"]', v)
            up, r, r2 = s.lids[i]; close = clamp(c['lu'][:, i] + s.blinks * (1 - c['lu'][:, i])); up.dR[:, 1] += np.radians(sx * c["lr"][:, i]); r.dR[:, 0] += np.radians(lerp(-62, 88, close)); r2.dR[:, 0] += np.radians(lerp(62, 0, clamp(c['ld'][:, i] * 1.6 + s.blinks * .12)) + 180)
            b = s.brows[i]; b.dP[:, 2] += bz[:, i] - .35 * np.maximum(0, close - .3) * .12; b.dR[:, 1] += np.radians(90 + sx * c['br'][:, i])
        m = s.mouth.o; K = m.data.shape_keys
        for k, v in (('open', op), ('wide', c['wd'] + .35 * vw), ('smile', c['sm'] * (1 - .35 * clamp(vo + vr))), ('round', c['rd'] + .9 * vr), ('skew', c['sk'])): st.key(K.key_blocks[k], 'value', v, owner=K, full=f'key_blocks["{k}"].value')
        for k, v in (('op', op), ('te', c['te'])): m[k] = 0.0; st.key(m, f'["{k}"]', v)
        ls, lf = np.radians(lean[:, 1]), np.radians(lean[:, 0]); kx, kz = (s.body.mK * s.body.K)[:, 0], (s.body.mK * s.body.K)[:, 2]
        def on_body(x, y, z):
            X, Y, Z = x * kx, y * kx, z * kz; Y, Z = Y * np.cos(lf) - Z * np.sin(lf), Y * np.sin(lf) + Z * np.cos(lf); return np.stack([X * np.cos(ls) + Z * np.sin(ls), Y, -X * np.sin(ls) + Z * np.cos(ls)], 1)
        for i, sx in enumerate((-1, 1)):
            p, kinds = s.paws[i]; q = on_body(*(s.hp[:, i, j] for j in range(3))) + np.stack([.018 * np.sin(G * 1.9 + i), 0 * G, .03 * np.sin(G * 2.3 + 1.7 * i)], 1); q[:, 2] -= .05 * ac; roll = np.radians(s.hr[:, i]) * sx + ls; p.dP += q; p.dR[:, 1] += roll; p.mK *= s.hn[:, None]
            for k, o in kinds.items(): o.V = (s.shape[i] == k) * 1.0
            d = np.stack([np.sin(roll), 0 * roll, np.cos(roll)], 1); a = on_body(np.full(st.N, sx * .93), 0 * G + .02, np.full(st.N, C - .12)); w = q + d * .0; u = w - a; L = np.linalg.norm(u, axis=1)[:, None]; bend = np.maximum(.08, .34 - .2 * L) * np.array([sx * .75, -.15, -.65]); e = a + u * .45 + bend; g = w - d * np.minimum(.2, L * .3)
            s.arms[i].keys([a, e, g, w]); f = np.stack([sx * .33 + s.stepx[:, i] + 0 * G, -.04 + 0 * G, s.steps[:, i]], 1); s.shoes[i].dP += f; h = on_body(np.full(st.N, sx * .3), 0 * G + .02, np.full(st.N, C - .88)); ank = f + np.array([0, .02, .2]); s.legs[i].keys([h, (h + ank) / 2 + np.array([sx * .03, -.03, 0]), ank])


def half(r):
    """half a sphere shell around +Z, for the eyelids"""
    a = np.linspace(0, np.pi / 2, 14); o = [(max(1e-4, r * math.sin(t)), r * math.cos(t)) for t in a]; i = [(max(1e-4, (r - .012) * math.sin(t)), (r - .012) * math.cos(t)) for t in a[::-1]]; return lathe(o[::1] + i, 40, cap=False)


_paws = {}
def paw(kind, sx):
    k = (kind, sx)
    if k not in _paws or not _alive(_paws[k]): me = blob([tuple((tuple(np.array(q) * ((-sx) if False else 1)) if isinstance(q, tuple) else q) for q in p) for p in HANDS[kind]], .022, 5); me.transform(Matrix.Diagonal((sx, 1, 1, 1))); (sx < 0) and me.flip_normals(); _paws[k] = me
    return _paws[k].copy()


def _alive(d):
    try: d.name; return True
    except ReferenceError: return False


class limb_curve:
    def __init__(s, h, r, m):
        cu = bpy.data.curves.new('limb', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.resolution_u = 14; cu.materials.append(m); s.cu, s.st, s.r = cu, h.st, r; s.o = bpy.data.objects.new('limb', cu); h.st.sc.collection.objects.link(s.o); s.o.parent = h.o
    def keys(s, pts):
        """smooth curve through moving points"""
        cu = s.cu; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); P = np.stack(pts, 1); n = P.shape[1]
        for i in range(n):
            a, b = P[:, max(i - 1, 0)], P[:, min(i + 1, n - 1)]; t = (b - a) * (.33 if 0 < i < n - 1 else .33); d1 = np.linalg.norm(P[:, i] - a, axis=1)[:, None]; d2 = np.linalg.norm(b - P[:, i], axis=1)[:, None]; u = t / np.maximum(1e-6, np.linalg.norm(t, axis=1)[:, None]); bp = sp.bezier_points[i]; bp.handle_left_type = bp.handle_right_type = 'FREE'
            for nm, v in (('co', P[:, i]), ('handle_left', P[:, i] - u * d1 * .33), ('handle_right', P[:, i] + u * d2 * .33)): s.st.key(bp, nm, v, owner=cu, full=f'splines[0].bezier_points[{i}].{nm}')


def _talk(st):
    on = np.zeros(st.N)
    for w in st.words: on[(st.T > w['s'] - .05) & (st.T < w['e'] + .05)] = 1
    return on


OPEN = {**dict.fromkeys('ɑaæʌɐɒ', (.95, .1, 0)), **dict.fromkeys('ɔoO', (.75, 0, .75)), **dict.fromkeys('eɛAI', (.6, .7, 0)), **dict.fromkeys('iɪᵻ', (.36, 1, 0)), **dict.fromkeys('uʊwQWY', (.34, 0, 1)), **dict.fromkeys('əɚɜɝɹ', (.42, .1, .25)), **dict.fromkeys('mbp', (0, 0, 0)), **dict.fromkeys('fv', (.1, .3, 0)), **dict.fromkeys('θð', (.2, .3, 0)), **dict.fromkeys('ʃʒʧʤ', (.24, 0, .6)), **dict.fromkeys('lnɾtdszkgŋhjɡ', (.24, .35, 0))}
def visemes(st):
    """how far the mouth is open, wide and round at every frame, from the sounds the voice really makes"""
    if hasattr(st, '_vis'): return st._vis
    out = np.zeros((3, st.N)); src = [(p, a, b) for p, a, b in st.vis if p in OPEN] or [(q, w['s'] + (w['e'] - w['s']) * i / 4, w['s'] + (w['e'] - w['s']) * (i + 1) / 4) for w in st.words for i, q in enumerate('mɑle')]
    for p, a, b in src:
        m = (st.T >= a - .02) & (st.T < b)
        for i in range(3): out[i, m] = OPEN[p][i]
    k = np.array([.2, .6, .2]); st._vis = tuple(np.convolve(o, k, 'same') for o in out); return st._vis
