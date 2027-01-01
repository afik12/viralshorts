"""sets3d.py - places for the host to stand in, each with its light. Call one first in a scene, then add things to it.
Every set takes colours, so two videos never have to share a look. rim is the colour of the light from behind."""
import bpy, math
import numpy as np
from kit3d import *
from kit3d import Nodes


def shade(c, k):
    """darker (k < 1) or lighter (k > 1) version of a colour"""
    v = lin(c); return tuple(min(1, x * k) for x in v) if k <= 1 else tuple(x + (1 - x) * (k - 1) for x in v)


def curve_wall(st, color, y=5.5, r=3.5, width=60, height=26, kind='matte', **kw):
    """floor and wall in one sweep, without a corner"""
    pts = [(-40, 0)] + [(y - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(y, height)]
    v = [(x, b, z) for b, z in pts for x in (-width / 2, width / 2)]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]; return st.ground(mesh(v, f), color, kind, **kw)


def rig(st, key=1.0, fill=.3, rim='#ffd9a0', rim_power=1.0, warm='#fff0dc', cool='#cfe6ff', at=(0, 0, 1.2), from_=-1, soft=3.2):
    """three lights: a big soft one in front, a weak one on the other side, and two from behind that draw the edges"""
    x, y, z = at; k = 620; L = dict(key=st.light((x + 4.6 * from_, y - 6, z + 4.6), at, k * key, warm, soft), fill=st.light((x - 5.5 * from_, y - 5, z + .6), at, k * fill, cool, 4))
    L['rim'] = st.light((x - 3.4 * from_, y + 3.6, z + 3.4), at, 520 * rim_power, rim, 1.8); L['rim2'] = st.light((x + 3.8 * from_, y + 3.4, z + 2.2), at, 300 * rim_power, rim, 1.6); st.rims += [L['rim'], L['rim2']]; return L


def studio(st, color='teal', floor=None, rim='#fff2d8', key=1.0, glow=1.0):
    """one bright colour from floor to wall: clean, cheerful, good for objects and explanations"""
    st.sky('white', .42 * key); curve_wall(st, color, rough=.7); st.lights = rig(st, .95 * key, .28, rim, .8)
    st.lights['wall'] = st.light((0, 1.5, 7.5), (0, 5.5, 3.6), 420 * glow, '#ffffff', 2); return st


def night(st, color='navy', rim='#4fd8ff', rim2='#ff8a3c', shiny=True, stars=0, key=.75, floor=None):
    """dark and glossy, the host cut out by coloured light from behind: mystery, drama, danger"""
    st.sky(shade(color, .22), .8, shade(color, .7)); st.ground(rbox(80, 80, .2, .01), floor or color if not isinstance(color, tuple) else color, 'plastic', at=(0, 20, -.2), rough=.16 if shiny else .6, coat=.6 if shiny else 0); 
    L = st.lights = rig(st, key, .12, rim, 1.5); L['rim2'].o.data.color = lin(rim2); back = st.add(rbox(60, .2, 30, .01), shade(color, .5), 'matte', at=(0, 11, -2)); L['wall'] = st.light((0, 5, 1), (0, 11, 3), 900, color if isinstance(color, str) else '#5577ff', 4)
    if stars: motes(st, stars, spread=(9, 1.5, 9), y=9.5, z=4.5, size=.03, color='#fff2d0', drift=0)
    return st


def room(st, wall='deepteal', pattern='diamond', second=None, wood='darkwood', floor='wood', rim='#ffc37a', key=.95, panel=1.9, y=2.6):
    """a room with wallpaper, wooden panels and floorboards: museums, homes, courts, hotels. pattern: diamond, stripe, dots, None"""
    st.sky('#fff0dc', .26 * key); w = bpy.data.materials.new('wallpaper'); g = Nodes(w.node_tree); I = w.node_tree.nodes['Principled BSDF'].inputs; x, _, z = g('SeparateXYZ', g('TexCoord').outputs['Object']).outputs; a = shade(wall, 1); b = shade(second, 1) if second else shade(wall, 1.05)
    if pattern:
        fr = lambda q, k, o=0.0: g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('ADD', g.math('MULTIPLY', q, k), 50 + o)), .5))
        if pattern == 'diamond': d = lambda o: g.math('ADD', g.math('MULTIPLY', fr(x, 1.35, o), 1.5), fr(z, .95, o)); m = g.math('MAXIMUM', g.step(d(0.0), .20, .185), g.step(d(.5), .20, .185))
        elif pattern == 'stripe': m = g.step(fr(x, 1.5), .25, .24)
        else: d = lambda o: g.math('SQRT', g.math('ADD', g.math('POWER', fr(x, 1.7, o), 2), g.math('POWER', fr(z, 1.7, o), 2))); m = g.math('MAXIMUM', g.step(d(0.0), .15, .135), g.step(d(.5), .15, .135))
        g.link(g.mix(m, a, b), I['Base Color'])
    else: I['Base Color'].default_value = (*a, 1)
    I['Roughness'].default_value = .75; me = rbox(30, .2, 18, .01); me.materials.append(w); st.add(me, at=(0, y + .1, 0)); st.ground(rbox(34, 34, .2, .01), floor, 'planks', at=(0, y - 17, -.2))
    if panel:
        st.add(rbox(30, .12, panel, .01), wood, 'wood', at=(0, y - .02, 0)); st.add(rbox(30, .26, .13, .05), wood, 'wood', at=(0, y - .06, panel)); st.add(rbox(30, .22, .3, .05), wood, 'wood', at=(0, y - .05, 0))
        for i in range(-6, 7): st.add(soften(mesh_frame(1.35, panel - .75, .1, .05), .02), wood, 'wood', at=(i * 1.75, y - .1, .52))
    st.lights = rig(st, key, .22, rim, .85); st.lights['wall'] = st.light((-1.2, y - 2.6, 6.2), (0, y, 3), 220 * key, '#ffdcae', 1.2); return st


def mesh_frame(w, h, t, d):
    """a picture frame shape: outer w x h, border t, depth d, standing on z = 0"""
    v, f = [], []
    for y in (-d / 2, d / 2): v += [(-w / 2, y, 0), (w / 2, y, 0), (w / 2, y, h), (-w / 2, y, h), (-w / 2 + t, y, t), (w / 2 - t, y, t), (w / 2 - t, y, h - t), (-w / 2 + t, y, h - t)]
    for i in range(4): j = (i + 1) % 4; f += [(i, j, 4 + j, 4 + i), (8 + j, 8 + i, 12 + i, 12 + j), (i, 8 + i, 8 + j, j), (4 + i, 4 + j, 12 + j, 12 + i)]
    return mesh(v, f, sharp=True)


def theatre(st, curtain='#b3202e', floor='wood', rim='#ffcf8a', back='#1a0c12', open_=1.75, beam=True, key=.9):
    """a small stage with curtains, boards and a spotlight: case files, trials, announcements, reveals"""
    st.sky(back, .5); st.ground(rbox(30, 10, .5, .06), floor, 'planks', at=(0, 2.6, -.5)); st.add(rbox(30, .1, .16, .04), 'gold', 'gold', at=(0, -2.44, -.2)); st.add(rbox(30, .1, 3, .02), curtain, 'fabric', at=(0, -2.3, -3.3), bump=.05)
    for i in range(-5, 6): st.add(ball(.13), '#ffdf9a', 'glow', at=(i * .8, -2.3, .02), glow=5)
    st.add(rbox(30, .2, 18, .01), back, 'matte', at=(0, 5, -1)); st.curtains = []
    for sx in (-1, 1):
        n, h = 90, 12; w = 5; v, f = [], []
        for i in range(n):
            u = i / (n - 1); x = sx * (open_ + u * w); d = .17 * math.sin(u * 38) + .05 * math.sin(u * 91)
            for k in range(12): q = k / 11; pinch = .55 * math.exp(-((q - .36) / .12) ** 2) * (1 - u); v.append((x + sx * pinch * .9, 1.2 + d * (1 - .5 * pinch), q * h))
        for i in range(n - 1):
            for k in range(11): c = (i * 12 + k, (i + 1) * 12 + k, (i + 1) * 12 + k + 1, i * 12 + k + 1); f.append(c if sx > 0 else c[::-1])
        c = st.add(mesh(v, f), curtain, 'fabric', bump=.05); st.curtains.append(c); st.add(ring(.34, .06), 'gold', 'gold', at=(sx * (open_ + .62), 1.0, .36 * h), rot=(78, 0, sx * 12))
    n = 160; v = [(x, 1.0 + .13 * math.sin(x * 9), z + .22 * abs(math.sin(x * 1.25)) * (z < 9)) for x in np.linspace(-7, 7, n) for z in (6.4, 6.9, 14)]; f = [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(n - 1) for k in (0, 1)]; st.add(mesh(v, f), curtain, 'fabric', bump=.05)
    L = st.lights = rig(st, .35 * key, .15, rim, 1.0); L['spot'] = st.light((-1.4, -5, 8.5), (0, 0, .9), 2600 * key, '#fff0d0', 1.2, 'SPOT', spot=30, soft=.35)
    if beam: beam_cone(st, (-1.4, -1.2, 9.5), (0, .3, 0), 1.9, '#ffe9bd', .10)
    return st


def outdoors(st, ground='grass', sky='day', hills=True, clouds=5, hill=None, sun=1.0, rim=None, bits=True):
    """ground and sky. ground: grass, sand, snow, street or any colour. sky: day, sunset, night, storm. bits: flowers, stones or mounds lying around"""
    S = dict(day=('#bfe9ff', '#3f9fe8', '#fff3da', 3.4, 1.0), sunset=('#ffb36b', '#7a4fa8', '#ffc48a', 2.6, .75), night=('#2a3f86', '#070b1c', '#a9c4ff', 1.1, .4), storm=('#8fa3b3', '#46566a', '#dfe9f2', 1.5, .8))[sky]; col = dict(grass='grass', sand='sand', snow='snow', street='#6b6a75').get(ground, ground)
    st.sky(S[0], S[4], S[1]); n = 90; Y = np.linspace(-44, 26, 170); v = [(x, y, .06 * math.sin(x * 1.1 + 1) * math.sin(y * .9) * (abs(y) > 1.2 and ground != 'street')) for y in Y for x in np.linspace(-22, 22, n)]; f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(Y) - 1) for j in range(n - 1)]; st.ground(mesh(v, f), col, 'clay', bump=.25, scale=3)
    if hills:
        h = hill or col
        for i, (x, y, r, k) in enumerate(((-6.5, 14, 6.5, .92), (6, 17, 8, .8), (-1, 22, 9, .7), (12, 14, 5, .9), (-14, 18, 7, .82))): st.add(ball(r, 1.5, 1, .55), shade(h, k), 'clay', at=(x, y, -.8), rough=.95, coat=0)
    if bits: scatter(st, ground, col)
    st.clouds = [cloud(st, at=(-7 + 14 * rnd(i, 1), 12 + 6 * rnd(i, 2), 5.5 + 5.5 * rnd(i, 3)), size=1.1 + .9 * rnd(i, 4), color='white' if sky != 'night' else '#5a6da8').drive('x', lambda t, i=i: .12 * t * (1 + rnd(i))) for i in range(clouds)]
    st.lights = dict(sun=st.light((-7, -9, 11), (0, 0, 0), S[3] * sun, S[2], 4, 'SUN'), key=st.light((-4, -6, 5), (0, 0, 1.2), 220 * sun, S[2], 3), rim=st.light((3.5, 4, 4), (0, 0, 1.3), 420, rim or S[2], 2)); st.rims.append(st.lights['rim']); return st


def scatter(st, ground, col):
    """small things on the ground, never where the host stands and only a few behind the captions"""
    def places(n, seed, lo, hi):
        P = [((rnd(i, seed) - .5) * 15, -5 + 15 * rnd(i, seed + 1), 0, lo + (hi - lo) * rnd(i, seed + 2), 360 * rnd(i, seed + 3)) for i in range(n * 2)]
        return [p for i, p in enumerate(P) if not (abs(p[0]) < 1.9 and -1.6 < p[1] < 1.4) and (p[1] > -1.6 or i % 4 == 0)][:n]
    stone = fuse([(ball(.5, 1, .8, .55, 14), (0, 0, .1), (0, 0, 0), 1), (ball(.3, 1, .9, .6, 12), (.45, -.2, .05), (0, 0, 20), 1)])
    if ground == 'grass':
        many(st, fuse([(cyl(.045, .42, .006, soft=.004, seg=8), (.05 * k, .03 * (k % 2), 0), (12 * (k % 2) - 6, 17 * k, 0), 1 - .12 * abs(k)) for k in (-2, -1, 0, 1, 2)]), places(110, 20, .5, 1.15), shade(col, .8), 'matte')
        for k, c in enumerate(('white', 'yellow', 'pink')): q = places(13, 30 + 7 * k, .7, 1.2); many(st, cyl(.02, .3, .02, soft=.004, seg=6), q, 'forest', 'matte'); many(st, fuse([(ball(.075, 1, 1, .6, 10), (.085 * math.cos(a), .085 * math.sin(a), .31), (0, 0, 0), 1) for a in np.arange(5) * 1.2566]), q, c, 'matte'); many(st, fuse([(ball(.06, 1, 1, .8, 10), (0, 0, .34), (0, 0, 0), 1)]), q, 'orange' if c != 'yellow' else 'choc', 'matte')
        many(st, stone, places(9, 60, .2, .5), 'stone', 'matte')
    elif ground == 'snow': many(st, ball(.5, 1.5, 1.1, .62, 28), places(30, 70, .4, 1.5), col, 'clay'); many(st, stone, places(7, 60, .2, .45), 'stone', 'matte')
    elif ground == 'street': many(st, rbox(.62, .3, .05, .02), [(x + (.36 if j % 2 else 0), y, -.015, 1, 0) for j, y in enumerate(np.arange(-14.04, 9, .36)) for x in np.arange(-7.2, 7, .72) if y > -5 or abs(x) < 4], shade(col, 1.12), 'clay')
    else: many(st, stone, places(34, 60, .12, .5), shade(col, .74), 'matte'); many(st, ball(.5, 1.6, 1, .24, 20), places(16, 80, .6, 2.2), shade(col, 1.04), 'clay')


def cloud(st, at=(0, 6, 6), size=1.0, color='white', seed=0):
    g = st.group(at=at, size=size)
    for x, z, r in ((-.75, 0, .42), (-.25, .22, .56), (.35, .12, .5), (.85, -.02, .36), (0, -.08, .5)): g.add(ball(r, 1, .7, .85), color, 'matte', at=(x, 0, z)).o.visible_shadow = False
    return g


def sea(st, color='sea', sky='day', waves=7, foam=True, speed=1.0, height=.16):
    """toy-theatre waves, rows of them, rolling sideways. Put a ship at y = 0 with .bob()"""
    S = dict(day=('#c9efff', '#4aa8ea', '#fff3da', 3.2, 1.0), sunset=('#ffb36b', '#8a4fa8', '#ffc48a', 2.4, .75), night=('#22356e', '#060a1a', '#a9c4ff', .9, .4), storm=('#7f93a3', '#36465a', '#dfe9f2', 1.3, .7))[sky]; st.sky(S[0], S[4], S[1])
    for i in range(waves):
        y = -2.6 + i * 1.05; k = 1 - .09 * i; L = 2.1; x = np.linspace(-14, 14, 340); a = np.abs(np.sin(x * math.pi / L)) ** .72; z = -height * 2.4 * a + .10 * i; low = -4 if i else -20; out = [(-14, low)] + list(zip(x, z)) + [(14, low)]
        c = shade(color, .62 + .11 * i) if i < 4 else shade(color, min(1.6, .98 + .11 * (i - 3))); w = st.add(plate(out[::-1], .34, .05), c, 'plastic', at=(0, y, 0)); d = 1 if i % 2 else -1; w.drive('x', lambda t, d=d, i=i: d * ((t + st.start) * .55 * speed % 2.1) - d * 1.0).drive('z', lambda t, i=i: .07 * np.sin((t + st.start) * 2.0 * speed + i * 1.1))
        if foam: st.add(tube([(p, -.02, q + .0) for p, q in zip(x, z)], .035, 8), 'white', 'matte', at=(0, y - .15, 0), parent=None).drive('x', lambda t, d=d: d * ((t + st.start) * .55 * speed % 2.1) - d * 1.0).drive('z', lambda t, i=i: .07 * np.sin((t + st.start) * 2.0 * speed + i * 1.1))
    st.clouds = [cloud(st, at=(-6 + 12 * rnd(i, 1), 9 + 4 * rnd(i, 2), 5 + 5 * rnd(i, 3)), size=1 + rnd(i, 4), color='white' if sky in ('day', 'sunset') else '#66789a').drive('x', lambda t: .12 * t) for i in range(5)]
    st.lights = dict(sun=st.light((-7, -9, 10), (0, 0, 0), S[3], S[2], 4, 'SUN'), key=st.light((-4, -7, 5), (0, 0, 1.2), 260, S[2], 3), rim=st.light((3.5, 5, 4), (0, 0, 1.3), 500, S[2], 2)); return st


def space(st, color='#0a0f2a', glow='#3b2a8a', stars=260, rim='#6fd0ff'):
    st.sky(shade(color, .35), 1.0, shade(color, .6)); motes(st, stars, spread=(16, 3, 22), y=16, z=1, size=.035, color='#ffffff', drift=0); L = st.lights = rig(st, .8, .08, rim, 1.6); glow_disc(st, (1.5, 30, 5), 15, glow, 1.1); return st


def table(st, top='wood', back='navy', bokeh=26, lamp=True, rim='#ff9a4a', key=.8, cloth=None):
    """a table top in a dark room with lights out of focus behind it: intimate, night, a desk, a kitchen, a bar. Use shot(blur=.5)"""
    st.sky(shade(back, .4), .55, shade(back, .8)); st.ground(rbox(16, 7, .35, .08), cloth or top, 'fabric' if cloth else 'wood', at=(0, .6, -.35), rough=.3); L = st.lights = rig(st, key, .14, rim, 1.2)
    if bokeh: motes(st, bokeh, spread=(12, 3, 7), y=12, z=3.4, size=.09, color=('#ffb45a', '#ff7a4a', '#7ad0ff'), drift=.1, power=9)
    if lamp: L['lamp'] = st.light((2.6, 1.6, 3.6), (0, 0, .6), 260, '#ffb566', .5, 'POINT')
    return st


def motes(st, n=60, spread=(6, 3, 6), y=3, z=2.5, size=.03, color='#ffe9c0', drift=.25, power=5):
    """small lights in the air: stars, dust, fireflies, city lights"""
    cols = color if isinstance(color, (tuple, list)) else (color,); base = [ball(1, seg=8) for _ in cols]; [b.materials.append(mat(c, 'glow', glow=power)) for b, c in zip(base, cols)]; out = []
    if n > 90 or not drift:                                             # one mesh per colour when they do not move
        for k, c in enumerate(cols):
            v, f = [], []; b = [tuple(q.co) for q in base[k].vertices]; bf = [tuple(p.vertices) for p in base[k].polygons]
            for i in range(k, n, len(cols)): r = size * (.4 + 1.2 * rnd(i, 4) ** 2); o = np.array([(rnd(i, 1) - .5) * 2 * spread[0], y + (rnd(i, 2) - .5) * 2 * spread[1], z + (rnd(i, 3) - .5) * 2 * spread[2]]); m = len(v); v += [tuple(np.array(q) * r + o) for q in b]; f += [tuple(j + m for j in p) for p in bf]
            me = mesh(v, f); me.materials.append(base[k].materials[0]); out.append(st.add(me))
        return out
    for i in range(n):
        r = size * (.5 + rnd(i, 4)); m = st.add(base[i % len(cols)], at=((rnd(i, 1) - .5) * 2 * spread[0], y + (rnd(i, 2) - .5) * 2 * spread[1], z + (rnd(i, 3) - .5) * 2 * spread[2]), size=r); ph = 6.3 * rnd(i, 5); m.drive('x', lambda t, ph=ph: drift * np.sin((t + st.start) * .7 + ph)).drive('z', lambda t, ph=ph: drift * np.sin((t + st.start) * .5 + ph * 2)); out.append(m)
    return out


def glow_disc(st, at=(0, 6, 3), r=4, color='#ffd9a0', strength=1.0):
    """a soft round glow facing the camera: a halo behind the host, a nebula, a street light"""
    me = mesh([(-r, 0, -r), (r, 0, -r), (r, 0, r), (-r, 0, r)], [(0, 1, 2, 3)]); m = bpy.data.materials.new('halo'); m.surface_render_method = 'BLENDED'; nt = m.node_tree; nt.nodes.clear(); g = Nodes(nt); x, y, z = g('SeparateXYZ', g('TexCoord').outputs['Object']).outputs
    d = g.math('DIVIDE', g.math('SQRT', g.math('ADD', g.math('MULTIPLY', x, x), g.math('MULTIPLY', z, z))), r); k = g.math('POWER', g.step(d, 1, 0), 1.6); mx = g('MixShader'); e = g('Emission', Color=(*lin(color), 1), Strength=strength); g.link(k, mx.inputs[0]); g.link(g('BsdfTransparent').outputs[0], mx.inputs[1]); g.link(e.outputs[0], mx.inputs[2]); g.link(mx.outputs[0], g('OutputMaterial').inputs[0]); me.materials.append(m); t = st.add(me, at=at); t.o.visible_shadow = False; return t


def beam_cone(st, a, b, r=1.2, color='#fff0c8', strength=.12, r0=.12):
    """light you can see in the air, from a down to b"""
    A, B = Vector(a), Vector(b); L = (B - A).length; me = lathe([(r0, 0), (r, L)], 48, cap=False); m = bpy.data.materials.new('beam'); m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; nt = m.node_tree; nt.nodes.clear(); g = Nodes(nt); z = g('SeparateXYZ', g('TexCoord').outputs['Object']).outputs[2]; f = g('LayerWeight', Blend=.32).outputs['Facing']
    k = g.math('MULTIPLY', g.math('MULTIPLY', g.math('POWER', g.math('SUBTRACT', 1.0, f), 2.2), g.step(z, L, L * .15)), strength); mx = g('MixShader'); e = g('Emission', Color=(*lin(color), 1), Strength=1.6); g.link(k, mx.inputs[0]); g.link(g('BsdfTransparent').outputs[0], mx.inputs[1]); g.link(e.outputs[0], mx.inputs[2]); g.link(mx.outputs[0], g('OutputMaterial').inputs[0]); me.materials.append(m)
    t = st.add(me, at=a); t.o.visible_shadow = False; t.R[:] = np.array((B - A).to_track_quat('Z', 'Y').to_euler()); return t
