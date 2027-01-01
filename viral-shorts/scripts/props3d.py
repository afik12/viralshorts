"""props3d.py - toys to put around the host. Each returns a Thing (or a group) that can move. For anything that is not here: cutout()."""
import math, bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from kit3d import *
from kit3d import Nodes


def sign(st, txt, at=(0, 0, 0), size=.34, color='cream', board='red', post=1.1, w=None, parent=None, font='head'):
    """a board with words, on a post (post=0: only the board)"""
    lines = txt.split('\n'); g = st.group(at=at, parent=parent); w = w or max(len(l) for l in lines) * size * .62 + size * .9; h = len(lines) * size * 1.12 + size * .55; g.add(plate(rrect(w, h, size * .35), .14, .035), board, at=(0, 0, post + h / 2))
    for i, l in enumerate(lines): g.add(text_mesh(l, size, .07, font=font), color, at=(0, -.09, post + h - size * (.82 + 1.12 * i)))
    if post: g.add(cyl(.05, post + .05, soft=.02), 'wood', 'wood', at=(0, .02, 0))
    g.w, g.h = w, h; st.labels.append((g, txt)); return g


def tag(st, txt, at=(0, 0, 2), size=.3, color='white', back='black', parent=None):
    """floating pill with words, always facing the front: names, years, numbers"""
    g = st.group(at=at, parent=parent); w = len(txt) * size * .60 + size * 1.1; g.add(plate(rrect(w, size * 1.65, size * .8), .1, .03), back); g.add(text_mesh(txt, size, .05), color, at=(0, -.07, -.01)); g.w = w; st.labels.append((g, txt)); return g


def paper(st, lines=6, at=(0, 0, 0), w=1.1, h=1.45, title=None, color='paper', stamp=None, ink='#4a3a2a'):
    """a letter, a law, a list"""
    g = st.group(at=at); n, m = 14, 16; v = [((i / n - .5) * w, .05 * math.sin(i / n * 5) + .03 * math.sin(j / m * 6), j / m * h) for i in range(n + 1) for j in range(m + 1)]; f = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]; g.add(bake_mods(mesh(v, f), ('SOLIDIFY', dict(thickness=.02))), color, 'paper'); top = h - .2
    if title: g.add(text_mesh(title, .2, .02), ink, 'matte', at=(0, -.09, h - .24)); top = h - .48
    for i in range(lines): q = w * (.76 if i % 3 != 2 else .5); g.add(rbox(q, .015, .035, .007), ink, 'matte', at=(-(w * .76 - q) / 2, -.085, top - i * (top - .16) / max(1, lines - 1 + .001)))
    if stamp: s = g.group(at=(w * .2, -.11, .34), rot=(0, 14, 0)); s.add(plate(rrect(len(stamp) * .15 + .2, .34, .06), .02, .005, [rrect(len(stamp) * .15 + .14, .28, .04)[::-1]]), 'red', 'matte'); s.add(text_mesh(stamp, .2, .02), 'red', 'matte'); g.stamp = s
    return g


def calendar(st, month='JAN', day='1', at=(0, 0, 0), size=1.0, color='red'):
    g = st.group(at=at, size=size); g.add(rbox(1.1, .2, 1.2, .07), 'white'); g.add(rbox(1.14, .24, .36, .07), color, at=(0, 0, .9)); g.add(text_mesh(month, .27, .04), 'white', at=(0, -.13, 1.07)); g.num = g.add(text_mesh(str(day), .68, .06), 'black', at=(0, -.12, .46)); [g.add(ring(.07, .025), 'steel', 'metal', rot=(0, 90, 0), at=(x, 0, 1.27)) for x in (-.3, .3)]; return g


def clock(st, at=(0, 0, 1.2), r=.7, time=(10, 10), color='wood', speed=0):
    """a wall clock; .minute and .hour can turn: c.minute.turn(t, 360, dur=2, axis=1)"""
    g = st.group(at=at); g.add(ring(r, .09), color, 'wood' if color == 'wood' else 'plastic', rot=(90, 0, 0)); g.add(cyl(r, .08, soft=.02), 'cream', rot=(90, 0, 0), at=(0, .06, 0))
    for i in range(12): a = i * math.pi / 6; g.add(rbox(.05, .03, .15 if i % 3 == 0 else .08, .015), 'black', at=(math.sin(a) * r * .8, -.03, math.cos(a) * r * .8), rot=(0, math.degrees(a), 0))
    g.hour = g.group(at=(0, -.05, 0), rot=(0, 30 * (time[0] + time[1] / 60), 0)); g.hour.add(rbox(.07, .03, r * .5, .02), 'black', at=(0, 0, -.05)); g.minute = g.group(at=(0, -.08, 0), rot=(0, 6 * time[1], 0)); g.minute.add(rbox(.05, .03, r * .76, .02), 'red', at=(0, 0, -.06)); g.add(ball(.06), 'black', at=(0, -.09, 0))
    if speed: g.minute.spin(speed, 1); g.hour.spin(speed / 12, 1)
    return g


def coin(st, at=(0, 0, .3), r=.3, mark='$', color='gold'): g = st.group(at=at); g.add(cyl(r, .08, soft=.025), color, 'gold', rot=(90, 0, 0), at=(0, .04, 0)); g.add(ring(r * .82, .018), color, 'gold', rot=(90, 0, 0), at=(0, -.04, 0)); g.add(text_mesh(mark, r * 1.05, .03), '#c98a1a', 'gold', at=(0, -.05, 0)); return g
def crate(st, at=(0, 0, 0), s=1.0, color='wood', label=None):
    g = st.group(at=at, size=s); g.add(rbox(.9, .9, .9, .02), color, 'wood', at=(0, 0, .03)); [g.add(rbox(1, .06, .13, .02), '#8a5229', 'wood', at=(0, y, z)) for y in (-.46, .46) for z in (.02, .81)]; [g.add(rbox(.13, .06, .94, .02), '#8a5229', 'wood', at=(x, y, 0)) for y in (-.47, .47) for x in (-.43, .43)]
    if label: g.add(text_mesh(label, .26, .03), 'black', 'matte', at=(0, -.46, .47))
    return g
def barrel(st, at=(0, 0, 0), s=1.0, color='wood'): g = st.group(at=at, size=s); g.add(lathe(round_profile([(.001, 0), (.34, 0), (.42, .5), (.34, 1), (.001, 1)], .12, 10), 40), color, 'wood'); [g.add(ring(r, .03), 'steel', 'metal', at=(0, 0, z)) for r, z in ((.365, .14), (.405, .36), (.405, .64), (.365, .86))]; return g
def plinth(st, at=(0, 0, 0), w=1.5, h=.7, color='cream', trim='gold'): g = st.group(at=at); g.add(rbox(w, w * .8, h, .04), color); g.add(rbox(w * 1.12, w * .9, .12, .04), color, at=(0, 0, h - .06)); g.add(rbox(w * 1.12, w * .9, .12, .04), color); g.add(rbox(w * .6, .03, .22, .02), trim, 'gold', at=(0, -w * .4, h * .42)); g.top = h + .06; return g
def tombstone(st, txt='R.I.P.', at=(0, 0, 0), color='stone', size=.26):
    g = st.group(at=at); o = [(-.62, 0), (.62, 0), (.62, 1.0)] + [(.62 * math.cos(a), 1.0 + .62 * math.sin(a)) for a in np.linspace(0, math.pi, 24)][1:-1] + [(-.62, 1.0)]; g.add(plate(o, .32, .05), color, 'clay', bump=.3); g.add(rbox(1.6, .6, .16, .05), color, 'clay', bump=.3)
    for i, l in enumerate(txt.split('\n')): g.add(text_mesh(l, size, .03), '#4a463f', 'matte', at=(0, -.18, 1.22 - i * size * 1.15))
    return g
def tree(st, at=(0, 2, 0), s=1.0, kind='round', color=None): 
    g = st.group(at=at, size=s); g.add(cyl(.12, .8, .09, soft=.02), 'darkwood', 'wood')
    if kind == 'pine': [g.add(cyl(.62 - .14 * i, .75, .02, soft=.05), color or 'forest', 'clay', at=(0, 0, .5 + .42 * i)) for i in range(4)]
    else: [g.add(ball(r), color or 'green', 'clay', at=p, bump=.3) for p, r in (((0, 0, 1.25), .58), ((-.38, -.1, 1.0), .38), ((.4, .05, 1.05), .4), ((.08, -.1, 1.65), .38))]
    return g
def house(st, at=(0, 3, 0), s=1.0, wall='cream', roof='brick', door='teal', lit=False): 
    g = st.group(at=at, size=s); g.add(rbox(1.5, 1.2, 1.2, .03), wall, 'clay'); g.add(plate([(-.95, 0), (.95, 0), (0, .85)], 1.4, .05), roof, 'clay', at=(0, 0, 1.18)); g.add(rbox(.34, .06, .62, .03), door, at=(-.35, -.62, 0)); g.add(rbox(.22, .22, .5, .02), roof, 'clay', at=(.45, .1, 1.5))
    g.add(rbox(.36, .05, .36, .03), '#ffd873' if lit else 'sky', 'glow' if lit else 'gloss', at=(.32, -.61, .5)); g.add(rbox(.42, .06, .05, .01), 'white', at=(.32, -.63, .46)); g.add(rbox(.04, .06, .36, .01), 'white', at=(.32, -.63, .5))
    return g
def rock(st, at=(0, 0, 0), s=.6, color='stone', seed=1):
    me = ball(1, seg=24)
    for v in me.vertices: d = v.co.normalized(); v.co *= 1 + .22 * math.sin(d.x * 3.1 + seed) * math.sin(d.y * 2.7 + seed * 2) + .14 * math.sin(d.z * 5 + seed) ; v.co.z *= .72
    return st.add(me, color, 'clay', at=at, size=s, bump=.35)
def flag(st, at=(0, 0, 0), colors=('red', 'white', 'blue'), h=2.2, w=1.1, vertical=False, txt=None):
    """a waving flag with stripes; the pole stands at at"""
    g = st.group(at=at); g.add(cyl(.035, h, soft=.01), 'steel', 'metal'); g.add(ball(.07), 'gold', 'gold', at=(0, 0, h)); k = len(colors); H = w * .66; n = 20; g.cloth = []
    for q, c in enumerate(colors):
        if vertical: v = [(x0 + (w / k) * i / n, 0, h - .06 - H * j) for x0 in (w * q / k,) for i in range(n + 1) for j in (0, 1)]
        else: v = [(w * i / n, 0, h - .06 - H * (q + j) / k) for i in range(n + 1) for j in (0, 1)]
        me = mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); t = g.add(me, c, 'fabric', bump=.02); t.o.modifiers.new('s', 'SOLIDIFY').thickness = .02; wavy(st, t, .09, 5.5, 7); g.cloth.append(t)
    if txt: wavy(st, g.add(text_mesh(txt, H * .5, .02), 'black', at=(w / 2, -.03, h - .06 - H / 2)), .09, 5.5, 7, w / 2)
    return g
def wavy(st, t, amp=.1, k=5, speed=6, off=0, axis=1):
    """ripple a thin mesh like cloth in the wind"""
    me = t.o.data; t.o.shape_key_add(name='b'); n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); x = co[:, 0] + off; a = amp * np.clip(np.abs(x) * 1.6, 0, 1)
    for nm, fn, tm in (('s', np.sin, np.cos), ('c', np.cos, np.sin)):
        q = t.o.shape_key_add(name=nm); w = co.copy(); w[:, axis] += a * fn(k * x); q.slider_min = -1; q.data.foreach_set('co', w.ravel()); st.key(q, 'value', tm(st.G * speed) * (1 if nm == 's' else -1), owner=me.shape_keys, full=f'key_blocks["{nm}"].value')
    return t
def cannon(st, at=(0, 0, 0), s=1.0, turn=0): g = st.group(at=at, size=s, rot=(0, 0, turn)); b = g.group(at=(0, 0, .55), rot=(0, 78, 0)); b.add(lathe(round_profile([(.001, -.5), (.27, -.5), (.25, 0), (.17, .9), (.22, .92), (.22, 1.02), (.13, 1.02), (.13, .7), (.001, .7)], .03)), '#2b2d33', 'metal', rough=.45); b.add(ball(.1), '#2b2d33', 'metal', at=(0, 0, -.58)); [(g.add(ring(.38, .06), 'wood', 'wood', rot=(90, 0, 0), at=(-.05, y, .42)), [g.add(rbox(.05, .05, .72, .01), 'wood', 'wood', rot=(0, a, 0), at=(-.05 - .36 * math.sin(rad(a)), y, .42 - .36 * math.cos(rad(a)))) for a in (0, 45, 90, 135)]) for y in (-.34, .34)]; g.add(rbox(1.1, .3, .16, .04), 'wood', 'wood', at=(-.4, 0, .3), rot=(0, -12, 0)); g.barrel = b; return g
def bed(st, at=(0, 0, 0), s=1.0, blanket='blue'): g = st.group(at=at, size=s); g.add(rbox(1.6, 2.6, .3, .06), 'wood', 'wood', at=(0, 0, .2)); g.add(rbox(1.5, 2.5, .3, .12), 'white', 'fabric', at=(0, 0, .45)); g.add(rbox(1.62, 1.7, .22, .1), blanket, 'fabric', at=(0, -.45, .62)); g.add(rbox(1.7, .14, 1.4, .1), 'wood', 'wood', at=(0, 1.3, 0)); g.add(ball(.5, 1.2, .6, .4), 'white', 'fabric', at=(0, .85, .8)); return g
def desk(st, at=(0, 0, 0), w=2.4, h=.9, color='wood', front=True): g = st.group(at=at); g.add(rbox(w, 1.0, .12, .04), color, 'wood', at=(0, 0, h - .12)); g.add(rbox(w * .92, .8, h - .1, .03), 'darkwood', 'wood') if front else [g.add(rbox(.12, .12, h - .1, .02), color, 'wood', at=(x * w * .44, y * .38, 0)) for x in (-1, 1) for y in (-1, 1)]; g.top = h; return g
def lamp(st, at=(0, 0, 0), h=1.4, shade_='#ffcf7a', power=120): g = st.group(at=at); g.add(cyl(.22, .08, soft=.03), 'gold', 'gold'); g.add(cyl(.03, h, soft=.01), 'gold', 'gold'); g.add(cyl(.42, .5, .26, soft=.02), shade_, 'glow', at=(0, 0, h - .1), glow=2.2); p = g.where(0); g.light = st.light((p[0], p[1] - .1, p[2] + h + .1), (p[0], p[1], 0), power, shade_, .3, 'POINT'); return g
def moon(st, at=(2, 14, 9), r=1.3, color='#fff3d0', glow=1.6): g = st.group(at=at); g.add(ball(r), color, 'glow', glow=glow); return g
def hat(st, name, at=(0, 0, 0), size=1.0, color=None):
    """any hat from the host's wardrobe as a thing of its own: a crown on a cushion, a helmet on the ground"""
    import wardrobe3d as w; g = st.group(at=at, size=size); getattr(w, name)(g, color or w.HATS[name]); return g
def book(st, at=(0, 0, 0), s=1.0, color='brick', txt=None, open_=False):
    g = st.group(at=at, size=s)
    if open_: [(g.add(rbox(.8, 1.05, .06, .02), color, at=(sx * .41, 0, 0), rot=(0, sx * 5, 0)), g.add(rbox(.74, .98, .10, .03), 'paper', 'paper', at=(sx * .39, 0, .05), rot=(0, sx * 5, 0))) for sx in (-1, 1)]
    else: g.add(rbox(.9, .3, 1.2, .03), color); g.add(rbox(.82, .24, 1.12, .01), 'paper', 'paper', at=(.06, 0, .04)); g.add(rbox(.92, .06, 1.2, .02), color, at=(0, -.14, 0)); txt and g.add(text_mesh(txt, .2, .03), 'gold', 'gold', at=(.02, -.19, .8))
    return g
def bars(st, w=3.4, h=3.4, at=(0, -1.0, 0), n=6, color='#3a3d46'): g = st.group(at=at); [g.add(cyl(.055, h, soft=.01), color, 'metal', at=(-w / 2 + w * i / (n - 1), 0, 0)) for i in range(n)]; [g.add(rbox(w + .2, .14, .12, .03), color, 'metal', at=(0, 0, z)) for z in (.0, h * .5, h)]; return g
def frame(st, at=(0, 2.4, 2.6), w=1.4, h=1.7, color='gold', canvas='#2f5d62'):
    """a picture frame; add things to it, for example a peg or a cutout at (0, -.05, .2)"""
    from sets3d import mesh_frame
    g = st.group(at=at); g.add(soften(mesh_frame(w, h, .15, .14), .035), color, 'gold'); g.add(rbox(w - .2, .04, h - .2, .01), canvas, 'matte', at=(0, .04, .1)); return g


def steamer(st, at=(0, 0, 0), s=1.0, funnels=1, hull='#22242c', stripe='#a3262a', deck='cream', funnel='#d2452f', lit=True, glow=3.0, windows=9, length=4.4, top='black'):
    """a toy ocean liner that points to the left. .smoke(t0, t1) makes it work hard, .lights is the material of its windows. Give it .bob()"""
    g = st.group(at=at, size=s); L = length; o = [(-L * .5, .62), (-L * .44, .0), (-L * .38, -.35), (L * .42, -.35), (L * .49, .1), (L * .5, .58)]; g.add(plate(o[::-1], .92, .1), hull, 'plastic'); g.add(plate([(-L * .455, .1), (-L * .43, -.04), (L * .475, -.04), (L * .487, .1)][::-1], .95, .02), stripe, 'plastic'); g.add(rbox(L * .97, .8, .07, .03), 'wood', 'wood', at=(L * .005, 0, .56))
    g.add(rbox(L * .66, .62, .34, .05), deck, 'plastic', at=(L * .03, 0, .6)); g.add(rbox(L * .56, .52, .26, .05), deck, 'plastic', at=(L * .04, 0, .93)); g.add(rbox(.5, .56, .3, .06), deck, 'plastic', at=(-L * .25, 0, .94)); w = g.lights = mat('#ffdf8a' if lit else '#28324a', 'glow' if lit else 'gloss', **(dict(glow=glow) if lit else {})) if lit is not None else None
    for r, (z, x0, x1, n) in enumerate(((.77, -.27, .33, windows), (1.06, -.2, .29, windows - 1), (.27, -.38, .42, windows + 3))): [g.add(ball(.05, 1, .5, 1, 12), w, at=(L * (x0 + (x1 - x0) * i / (n - 1)), (-.31, -.26, -.47)[r], z)) for i in range(n)]
    g.tops = []; span = L * .46 / max(1, funnels)
    for i in range(funnels): x = L * .04 + (i - (funnels - 1) / 2) * (span if funnels > 1 else 0); g.add(cyl(.17, .72, .155, soft=.02), funnel, 'plastic', at=(x, 0, 1.15), rot=(0, 7, 0)); g.add(cyl(.165, .2, .158, soft=.02), top, 'plastic', at=(x + .078, 0, 1.76), rot=(0, 7, 0)); g.tops.append((x + .1, 0, 1.98))
    for x in (-L * .36, L * .4): g.add(cyl(.028, 1.7, .012, soft=.005), 'wood', 'wood', at=(x, 0, .6))
    g.mast = (-L * .36, 0, 2.3); g.add(tube([(-L * .49, 0, .66), (-L * .36, 0, 2.25), (0, 0, 2.05), (L * .4, 0, 2.25), (L * .49, 0, .62)], .008, 6), 'black')
    def smoke_(t0=0, t1=None, rate=5, color='#cfcad2', size=.26):
        a0, a1 = st.at(t0), st.at(t1) if t1 is not None else st.dur + 1; me = ball(1, seg=16); me.materials.append(mat(color, 'matte'))
        for k, tp in enumerate(g.tops):
            for i in range(int((min(a1, st.dur) + 2.4 - a0) * rate)):
                b = a0 - 2.4 + i / rate + .07 * rnd(i, k); q = np.clip((st.T - b) / 2.4, 0, 1); p = g.add(me, at=tp); p.dP += np.stack([.2 * q + 1.9 * q ** 1.3, .3 * (rnd(i, k, 2) - .5) * q, .55 * q ** .7 + .25 * q], 1); p.mK *= np.maximum(1e-4, size * (.35 + .9 * q) * np.sin(np.pi * np.clip(q, 0, 1) ** .55))[:, None]; p.V = np.where((q > 0) & (q < 1) & (b < a1), 1.0, 0)
        return g
    g.smoke = smoke_; g.bob = lambda amp=.07, deg=2.2, speed=1.6, ph=0.0: g.drive('z', lambda t: amp * np.sin((t + st.start) * speed + ph)).drive('ry', lambda t: deg * np.sin((t + st.start) * speed * .8 + 1 + ph)); return g


def rowboat(st, at=(0, 0, 0), s=1.0, color='white', people=4, lantern=True, turn=0, bodies=('#3b4a66', '#6d3f4b', '#4f5b46', '#5b5470', '#7a5a3c'), face='sad', hats=(None, 'bowler', None, 'sailor')):
    """a lifeboat with peg people. .bob() like the steamer"""
    g = st.group(at=at, size=s, rot=(0, 0, turn)); n = 40; v, f = [], []; rows = 7
    for i in range(n):
        u = i / (n - 1) * 2 - 1; w = .44 * (1 - abs(u) ** 2.6) ** .7 + .015; rise = .16 * abs(u) ** 3
        for j in range(rows * 2 - 1): a = (j / (rows * 2 - 2)) * math.pi; v.append((u * 1.25, -w * math.cos(a), .46 + rise - .46 * math.sin(a) ** .75 * (1 - .25 * abs(u) ** 4)))
    for i in range(n - 1):
        for j in range(rows * 2 - 2): k = rows * 2 - 1; f.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
    g.add(bake_mods(mesh(v, f), ('SOLIDIFY', dict(thickness=.05, offset=0))), color, 'plastic'); rim = [(v[i * (rows * 2 - 1)]) for i in range(n)] + [v[i * (rows * 2 - 1) + rows * 2 - 2] for i in range(n - 1, -1, -1)]; g.add(tube([Vector(p) for p in rim], .035, 8), 'wood', 'wood'); g.crew = []
    for i in range(people): x = -.72 + 1.44 * (i + .5) / people; g.crew.append(peg(st, (x, .06 * (-1) ** i, .16), .62, bodies[i % len(bodies)], ('skin', 'skin2', 'skin')[i % 3], hats[i % len(hats)], face, turn=-turn * .8, parent=g).sway(3, 1.4, i))
    if lantern: g.add(cyl(.02, .62, soft=.005), 'wood', 'wood', at=(-1.0, 0, .4)); g.add(ball(.085), '#ffcf70', 'glow', glow=14, at=(-1.0, 0, 1.06)); g.lamp = st.light((at[0] - 1.0 * s, at[1] - .25, at[2] + 1.15 * s), (at[0], at[1], at[2]), 26 * s * s, '#ffb347', .15, 'POINT')
    for sy in (-1, 1): g.add(pill(.022, 1.5, 10), 'wood', 'wood', at=(.25, sy * .3, .52), rot=(sy * 112, 0, 14))
    g.bob = lambda amp=.05, deg=3.0, speed=1.7, ph=0.0: g.drive('z', lambda t: amp * np.sin((t + st.start) * speed + ph)).drive('ry', lambda t: deg * np.sin((t + st.start) * speed * .8 + 1 + ph)); return g


def iceberg(st, at=(0, 0, 0), s=1.0, seed=1, color='#dff1ff'):
    """a sharp-edged block of ice"""
    bm = bmesh.new(); pts = [bm.verts.new((( .5 + .5 * rnd(i, seed)) * math.cos(i * 2.4 + seed) * (1.1 - .75 * (i / 26)), (.35 + .4 * rnd(i, seed, 2)) * math.sin(i * 2.4 + seed) * (1 - .7 * (i / 26)), -.5 + 2.1 * (i / 26) ** 1.15 * (.8 + .4 * rnd(i, seed, 3)))) for i in range(27)]; bmesh.ops.convex_hull(bm, input=pts); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); me = bpy.data.meshes.new('ice'); bm.to_mesh(me); bm.free(); me = bake_mods(me, ('BEVEL', dict(width=.035, segments=2, limit_method='ANGLE', angle_limit=rad(12)))); me.set_sharp_from_angle(angle=rad(22)); return st.add(me, color, 'gloss', at=at, size=s, rough=.22)


def bell_jar(st, at=(0, 0, 0), r=.8, h=1.7, base='gold'):
    """a glass dome for something precious"""
    g = st.group(at=at); g.add(cyl(r * 1.12, .1, soft=.04), base, 'gold'); d = g.glass = g.add(lathe([(r, .08)] + [(r * math.cos(t) if t > 0 else r, h - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 20)], 56, cap=False), '#e8f6ff', 'glass'); d.o.visible_shadow = False; g.add(ball(.07), base, 'gold', at=(0, 0, h + .04)); return g


def envelope(st, at=(0, 0, 0), s=1.0, color='#e8d3a8', txt=None, rot=(0, 0, 0)):
    """open envelope, seen from the back. .flap.turn(t, -170, axis=0) closes it; things at y > 0 slide in behind the front"""
    g = st.group(at=at, size=s, rot=rot); g.add(rbox(1.5, .03, 1.0, .01), shade_(color, .8), 'paper', at=(0, .12, 0)); g.add(plate([(-.75, 0), (.75, 0), (.75, .98), (0, .42), (-.75, .98)][::-1], .035, .008), color, 'paper', at=(0, -.12, 0)); f = g.flap = g.group(at=(0, .11, .99), rot=(0, 0, 0)); f.add(plate([(-.75, 0), (.75, 0), (.06, .56), (-.06, .56)][::-1], .03, .008), color, 'paper')
    if txt: [g.add(text_mesh(l, .17, .012), '#4a3020', 'matte', at=(0, -.15, .29 - .18 * i)) for i, l in enumerate(txt.split('\n'))]
    return g


def shade_(c, k): v = lin(c); return tuple(x * k for x in v)


def balance(st, at=(0, 0, 0), s=1.0, color='gold', w=3.0, h=2.6):
    """a weighing scale. b.tip(t, deg) leans it (positive: the right side sinks); put things on b.left and b.right"""
    g = st.group(at=at, size=s); g.add(cyl(.55, .14, .45, soft=.05), color, 'gold'); g.add(cyl(.07, h, .05, soft=.02), color, 'gold'); g.add(ball(.12), color, 'gold', at=(0, 0, h + .06)); g.beam = g.group(at=(0, 0, h - .05)); g.beam.add(tube([(-w / 2, 0, .0), (-w / 4, 0, .1), (0, 0, .02), (w / 4, 0, .1), (w / 2, 0, .0)], .05), color, 'gold'); g.pans = []
    for sx in (-1, 1): p = g.group(at=(sx * w / 2, 0, h - .05)); p.add(cyl(.55, .07, .62, soft=.03), color, 'gold', at=(0, 0, -1.25)); [p.add(tube([(0, 0, 0), (.52 * math.cos(a), .52 * math.sin(a), -1.2)], .012, 6), color, 'gold') for a in (.5, 2.6, 4.7)]; q = p.group(at=(0, 0, -1.17)); g.pans.append((p, q, sx))
    g.left, g.right = g.pans[0][1], g.pans[1][1]; ang = [np.zeros(st.N)]
    def tip(t, deg, dur=.7): a = st.T - st.at(t); ang[0] = ang[0] + np.where(a > 0, (deg - ang[0][st.frame(t)]) * (1 - np.exp(-a * 4.2 / dur) * np.cos(a * 9 / dur)), 0); return g
    def done():
        a = np.radians(ang[0]); g.beam.dR[:, 1] += a
        for p, q, sx in g.pans: p.dP[:, 2] += -sx * np.sin(a) * w / 2; p.dP[:, 0] += sx * (np.cos(a) - 1) * w / 2
    g.tip = tip; st.after.append(done); return g


def bin_(st, at=(0, 0, 0), s=1.0, color='steel'): g = st.group(at=at, size=s); g.add(lathe(round_profile([(.001, 0), (.42, 0), (.5, 1.15), (.46, 1.15), (.4, .1), (.001, .1)], .03), 40), color, 'metal'); [g.add(ring(r, .025), color, 'metal', at=(0, 0, z)) for r, z in ((.445, .3), (.475, .75), (.505, 1.15))]; g.lid = g.group(at=(0, .48, 1.2)); g.lid.add(lathe(round_profile([(.001, .085), (.3, .065), (.47, -.02), (.55, -.02), (.55, .035), (.5, .05), (.3, .14), (.001, .165)], .03), 48), color, 'metal', at=(0, -.48, 0)); g.lid.add(ring(.09, .025), color, 'metal', at=(0, -.48, .17), rot=(90, 0, 0)); return g
def gavel(st, at=(0, 0, 0), s=1.0): g = st.group(at=at, size=s); g.add(cyl(.045, .95, soft=.02), 'wood', 'wood', rot=(0, 90, 0)); h = g.add(cyl(.17, .52, soft=.05), 'darkwood', 'wood', at=(.95, 0, -.26)); g.add(ring(.172, .025), 'gold', 'gold', at=(.95, 0, -.12)); g.add(ring(.172, .025), 'gold', 'gold', at=(.95, 0, .12)); return g
def paddle(st, txt, at=(0, 0, 0), color='red', parent=None): g = st.group(at=at, parent=parent); g.add(cyl(.028, .5, soft=.01), 'wood', 'wood'); g.add(cyl(.26, .05, soft=.02), color, rot=(90, 0, 0), at=(0, .025, .72)); g.add(text_mesh(txt, .26, .03), 'cream', at=(0, -.04, .72)); return g


# ------------------------------------------------------------------ people and crowds
def peg(st, at=(0, 0, 0), s=1.0, body='blue', skin='skin', hat=None, face='smile', hair=None, turn=0, parent=None):
    """a wooden peg person. face: smile, sad, angry, shock, none. hat: any hat of the host. Has .head"""
    g = st.group(at=at, size=s, rot=(0, 0, turn), parent=parent); g.add(lathe(round_profile([(.001, 0), (.34, 0), (.31, .35), (.2, .82), (.001, .84)], .07, 6), 36), body, 'plastic'); h = g.head = g.group(at=(0, 0, .80)); h.add(ball(.27, seg=32), skin, 'plastic', at=(0, 0, .2), coat=.15)
    if face != 'none':
        for sx in (-1, 1): h.add(ball(.036, 1, .5, 1.25, 12), 'black', 'gloss', at=(sx * .095, -.252, .235))
        if face in ('angry', 'sad', 'shock'): [h.add(pill(.014, .1, 10), 'black', at=(sx * .10, -.25, .33 + (.02 if face == 'shock' else 0)), rot=(0, 90 + sx * dict(angry=-24, sad=24, shock=0)[face], 0)).o.data.transform(Matrix.Translation((0, 0, -.05))) for sx in (-1, 1)]
        if face == 'shock': h.add(ball(.05, 1, .4, 1.3, 16), '#5a1f1f', at=(0, -.255, .10))
        else: k = 1 if face == 'smile' else -1; h.add(tube([(.085 * math.sin(a), -.262 + .02 * abs(math.sin(a)), .115 - k * .045 * math.cos(a) + k * .02) for a in np.linspace(-1.2, 1.2, 10)], .013, 8), '#5a1f1f')
    if hair: h.add(ball(.29, 1, 1, .8, 24), hair, 'clay', at=(0, .045, .27))
    if hat:
        import wardrobe3d as w; q = h.group(at=(0, .01, .33), size=.52); getattr(w, hat)(q, w.HATS[hat])
    return g


def crowd(st, n=24, at=(0, 2.2, 0), w=6, rows=3, bodies=('red', 'blue', 'green', 'yellow', 'purple', 'orange'), skins=('skin', 'skin2', 'skin3'), face='smile', hats=(), s=.8, jump=0.0, seed=1):
    """peg people in rows; jump makes them bounce"""
    out = []; per = max(1, n // rows)
    for i in range(n):
        r, c = i // per, i % per; p = peg(st, (at[0] + (c + .5 - per / 2 + (.5 if r % 2 else 0)) * w / per + .1 * rnd(i, 9), at[1] + r * .75, at[2]), s * (.92 + .16 * rnd(i, 2, seed)), bodies[int(rnd(i, 3, seed) * len(bodies))], skins[int(rnd(i, 4, seed) * len(skins))], hats[int(rnd(i, 5, seed) * len(hats))] if hats and rnd(i, 6) > .35 else None, face); ph = 6.3 * rnd(i, 7)
        if jump: p.drive('z', lambda t, ph=ph: jump * np.abs(np.sin((t + st.start) * 6.5 + ph)))
        else: p.sway(2.5, 1.7, ph)
        out.append(p)
    return out


# ------------------------------------------------------------------ things in the air
def burst(st, t, at=(0, -.3, 1.4), n=46, colors=('red', 'yellow', 'teal', 'orange', 'pink', 'blue'), power=1.0, kind='confetti', gravity=5.0, sfx='pop'):
    """confetti, coins, crumbs, stars or dust thrown out from one point"""
    t0 = st.at(t); a = st.T - t0; shapes = dict(confetti=lambda: rbox(.11, .012, .075, .004), coins=lambda: cyl(.1, .03, soft=.01, seg=20), stars=lambda: plate(star(5, .1), .04, .01), dust=lambda: ball(.16, seg=16), sparks=lambda: ball(.025, seg=8), hearts=lambda: plate(heart(.1), .04, .012)); base = {}
    for i in range(n):
        c = colors[i % len(colors)] if kind in ('confetti', 'hearts', 'stars') else dict(coins='gold', dust='#cfc4b4', sparks='#ffd36b')[kind]
        if c not in base: base[c] = shapes[kind](); base[c].materials.append(mat(c, dict(coins='gold', dust='matte', sparks='glow').get(kind, 'plastic')))
        an, el = 6.283 * rnd(i, 1), .25 + 1.2 * rnd(i, 2); v = (1.6 + 2.9 * rnd(i, 3)) * power; d = np.array([math.cos(an) * math.cos(el), .5 * math.sin(an) * math.cos(el) - .25, math.sin(el)]) * v; q = np.maximum(a, 0); drag = 1.8 if kind in ('confetti', 'dust') else .5; k = (1 - np.exp(-drag * q)) / drag; p = st.add(base[c], at=at, rot=(360 * rnd(i, 4), 360 * rnd(i, 5), 0)); g = .25 if kind == 'dust' else gravity * (.45 if kind == 'confetti' else 1)
        p.dP += np.stack([d[0] * k, d[1] * k, np.maximum(d[2] * k - g * q * q / 2, -at[2] + .03)], 1); p.dR[:, 0] += q * (4 + 9 * rnd(i, 6)); p.dR[:, 1] += q * (3 + 6 * rnd(i, 7)); life = 1.0 if kind != 'dust' else np.clip(1 - q / .8, 0, 1); p.V = np.where(a < 0, 0, 1.0); p.mK *= (np.ones(st.N) * life * (np.minimum(1, q * 8 + .3) if kind == 'dust' else 1))[:, None]
    return st.sfx(sfx, t0) if sfx else st


def fall(st, n=90, kind='snow', w=9, h=9, y=(-1.5, 6), speed=None, wind=.3, colors=None):
    """snow, rain, leaves or money coming down all the time"""
    sp = speed or dict(snow=1.1, rain=11, leaves=1.3, money=1.6)[kind]; mk = dict(snow=lambda: ball(.045, seg=8), rain=lambda: cyl(.009, .55, soft=.003, seg=6), leaves=lambda: plate([(0, -.13), (.07, 0), (0, .13), (-.07, 0)], .015, .004), money=lambda: rbox(.34, .015, .17, .005))[kind]; cols = colors or dict(snow=('snow',), rain=('#a9c8e8',), leaves=('orange', 'brick', 'yellow'), money=('#7fbf7a',))[kind]; base = []
    for c in cols: me = mk(); me.materials.append(mat(c, 'glow' if kind == 'rain' else 'matte', **(dict(glow=.5) if kind == 'rain' else {}))); base.append(me)
    for i in range(n):
        x, yy, z = (rnd(i, 1) - .5) * 2 * w * .5, lerp(y[0], y[1], rnd(i, 2)), rnd(i, 3) * h; v = sp * (.75 + .5 * rnd(i, 4)); p = st.add(base[i % len(base)], at=(x, yy, 0), rot=(0, 8 * wind if kind == 'rain' else 360 * rnd(i, 5), 0)); q = (z - v * st.G) % h; p.dP[:, 2] += q; p.dP[:, 0] += wind * (h - q) * .3 + (0 if kind == 'rain' else .22 * np.sin(st.G * (1 + rnd(i, 6)) + 6 * rnd(i, 7)))
        jump = np.abs(np.diff(q, prepend=q[0])) > h * .5; p.V = np.where(jump, 0, 1.0)
        if kind in ('leaves', 'money'): p.dR[:, 0] += st.G * (2 + 3 * rnd(i, 8)); p.dR[:, 1] += st.G * (1 + 2 * rnd(i, 9))
    return st


def smoke(st, t, at=(0, 0, .2), n=12, color='#e9e2d6', size=.2, rise=1.0, dur=.8, spread=1.0):
    """a soft puff: landing, vanishing, cannon fire"""
    t0 = st.at(t); a = (st.T - t0) / dur; me = ball(1, seg=20); me.materials.append(mat(color, 'matte'))
    for i in range(n):
        an = 6.283 * rnd(i, 1); r = spread * (.4 + .6 * rnd(i, 2)); q = np.clip(a - .12 * rnd(i, 3), 0, 1); k = 1 - (1 - q) ** 3; p = st.add(me, at=at); p.dP += np.stack([math.cos(an) * r * k, math.sin(an) * r * .5 * k - .2 * k, rise * k * (.3 + .7 * rnd(i, 4))], 1); p.mK *= (np.maximum(1e-4, size * (.6 + .8 * rnd(i, 5)) * np.sin(np.pi * np.clip(q, 0, 1) ** .6)))[:, None]; p.V = np.where((a > 0) & (q < 1), 1.0, 0)
    return st


def trail(st, points, t, dur=1.0, color='red', r=.05, dash=False, kind='glow', **kw):
    """a line that draws itself: routes, wires, rays, arrows on a map"""
    P = [Vector(p) for p in points]; cu = bpy.data.curves.new('trail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.materials.append(mat(color, kind, **({'glow': 1.3, **kw} if kind == 'glow' else kw))); s = cu.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(P)]; cu.use_fill_caps = True; o = bpy.data.objects.new('trail', cu); g = Thing(st, o); st.key(cu, 'bevel_factor_end', EASE['io'](clamp((st.T - st.at(t)) / dur))); g.V = np.where(st.T < st.at(t), 0, 1.0); return g
