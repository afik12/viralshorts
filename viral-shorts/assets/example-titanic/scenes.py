# The Titanic cracker. One function per scene id; times are words that are spoken.
WINE, CRUST = '#6d1a2c', '#edd29c'


def cracker(s, at=(0, 0, 0), size=1.0, rot=(0, 0, 0), parent=None, word=True):
    """the hero: a ship's biscuit, stands on its edge, one unit wide"""
    g = s.group(at=at, rot=rot, size=size, parent=parent); o = [(x * (1 + .014 * math.sin(i * 1.9)), z * (1 + .014 * math.cos(i * 1.7))) for i, (x, z) in enumerate(rrect(1, 1, .2, 9))]
    g.add(plate(o, .2, .06), CRUST, 'clay', bump=.4, scale=9, at=(0, 0, .5)); g.add(plate([(x * 1.012, z * 1.012) for x, z in o], .06, .02), '#b9793a', 'clay', at=(0, 0, .5))
    for z in ((-.33, -.17, .19, .34) if word else (-.32, -.11, .11, .32)):
        for x in (-.32, -.11, .11, .32): g.add(ball(.032, 1, .5, 1, 12), '#7a4a22', 'matte', at=(x, -.095, .5 + z))
    if word: g.add(text_mesh('PILOT', .21, .03), '#9a6229', 'clay', at=(0, -.1, .51))
    return g


def auction(s, price=True, key=.8):
    """the room of the auction: wallpaper, a plinth with a cushion under a glass dome, a light from above"""
    room(s, WINE, 'diamond', second='#82263a', rim='#ffc37a', key=key, y=3.2); p = plinth(s, at=(-.72, .3, 0), w=1.7, h=.85, color='#2c4a4a'); z = p.top
    s.add(ball(.62, 1.05, .9, .3), 'purple', 'fabric', at=(-.72, .3, z + .16)); c = cracker(s, at=(-.72, .28, z + .27), size=1.12, rot=(-13, 0, 0)); d = bell_jar(s, at=(-.72, .3, z), r=.88, h=1.95); beam_cone(s, (-1.6, .6, 7.4), (-.72, .3, z), 1.25, '#ffeec8', .16); s.light((-1.5, -1.4, 6.2), (-.72, .3, 1.6), 900, '#fff0cf', .8, 'SPOT', spot=26)
    s.price = None
    if price: s.price = s.text('$23,000', .86, 'yellow', at=(0, .9, 3.42), depth=.2, glow=.45)
    return c


@scene('hook')
def hook(s):
    auction(s); h = s.host(x=1.12, y=-.45, size=.80, turn=-20, mood='curious', hands='rest', look=(-1, -.1), hat='bowler')
    s.price.jelly(.08, .16); h.hop(.1, .2, .3); h.mood(.12, 'excited'); s.price.jelly('$23,000', .28); s.price.wobble('$23,000', 3); s.sfx('coin', '$23,000'); h.mood('$23,000', 'shocked'); h.hands('$23,000', 'cheek'); h.hop('$23,000', .3); h.look('for', (-1, .0)); h.mood('for', 'suspicious'); h.hands('for-0.1', 'think'); h.tilt('for', side=-7, fwd=6)
    for i, (x, w, n) in enumerate(((-.82, 'did', '7'), (.28, 'someone', '12'), (.84, 'pay', '3'), (-.27, '$23,000', '9'))):                      # bidders in the front row, seen from behind
        b = peg(s, (x, -7.0, 0), .78, ('#20485a', '#5a2f5e', '#2f5a3c', '#6b4a22')[i], ('skin', 'skin3', 'skin2', 'skin')[i], ('tophat', None, 'bowler', None)[i], turn=180, hair=(None, '#2a1a12', None, '#8a4a22')[i]); b.hop(w, .06, .3); s.sfx('pop', w)
        q = paddle(s, n, at=(x + .2, -7.15, -.5), color=('red', 'teal', 'orange', 'blue')[i]); q.K[:] = .5; q.to(w, pos=(x + .2, -7.15, .62), dur=.2, ease='back')
    s.shot(0, on=(.02, 0, 1.62), w=4.5, pitch=4); s.cam.push(.10)


@scene('cookie')
def cookie(s):
    auction(s, price=False, key=.7); h = s.host(x=.35, y=-1.9, size=.92, turn=-6, mood='happy', hands='down', hat='bowler', look=(0, 0)); t = h.body.group(at=(0, -.32, .62)); t.add(tube([(-.5, .04, .62), (-.25, 0, .22), (0, 0, .12), (.25, 0, .22), (.5, .04, .62)], .014, 6), 'white', 'fabric'); q = t.group(at=(0, -.02, .1)); q.add(plate(rrect(.62, .36, .08), .05, .015, [circle(.035, 12, 0, .12)[::-1]]), 'cream', at=(0, 0, -.12)); q.add(text_mesh('$1', .26, .03), 'red', at=(0, -.04, -.15)); q.wobble(.1, 14, 1.4, 1, 9)
    h.point('cookie', 'left', side='L'); h.hands('cookie', 'mouth', side='L', dur=.2); h.look('cookie+0.15', 'down'); h.mood('took', 'suspicious'); h.look('took', 'camera'); h.hands('took', 'hips'); h.mood('personally', 'furious'); h.tilt('personally', fwd=9); h.shiver('personally', .7, 1.6); s.sfx('scratch', 'took'); s.cam.shake('personally', .03)
    s.shot(0, on=(.35, -1.9, 1.18), w=3.3, pitch=2, blur=.35); s.shot('personally-0.05', w=2.45, dur=.22, ease='out')


@scene('recipe')
def recipe(s):
    studio(s, '#f0a92c', rim='#fff2c8', key=.85, glow=.6); h = s.host(y=1.0, z=.0, size=.86, mood='happy', hands='rest', hat='chef')
    f = s.group(at=(-1.12, -.5, 0)); f.add(rbox(.95, .6, 1.25, .16), '#f3ead8', 'fabric', bump=.12); f.add(rbox(.8, .5, .22, .09), '#f3ead8', 'fabric', at=(0, 0, 1.18), bump=.12); f.add(text_mesh('FLOUR', .25, .02), '#3a5fa8', 'matte', at=(0, -.32, .66)); f.drop('flour', 5); smoke(s, 'flour', at=(-1.12, -.75, .05), color='#fffaf0', n=10, size=.17)
    w = s.group(at=(1.12, -.5, 0)); w.add(lathe(round_profile([(.001, 0), (.33, 0), (.4, 1.05), (.36, 1.05), (.3, .09), (.001, .09)], .02), 40), '#dff4ff', 'glass'); w.add(cyl(.3, .68, .35, soft=.02), '#3fb2ee', 'gloss', at=(0, 0, .09)); w.drop('water', 5, sfx='splash')
    h.look('flour', (-.9, -.7)); h.look('water', (.9, -.7)); h.mood('water', 'curious')
    c = cutout(s, 'chocolate-bar', 1.15, at=(-1.12, -.9, .12)); b = s.group(at=(1.12, -.9, .1)); [b.add(rbox(.42, .42, .42, .05), 'white', 'clay', bump=.5, scale=40, at=(x, y, z), rot=(0, 0, r)) for x, y, z, r in ((-.24, 0, 0, 6), (.24, .02, 0, -9), (.0, 0, .43, 14))]
    f.away('No', .16); w.away('No', .16); c.pop('chocolate-0.08'); b.pop('sugar-0.08')
    for t, x in (('chocolate+0.3', -1.12), ('sugar+0.22', 1.12)): X = cutout(s, 'cross-mark', 1.5, at=(x, -1.35, -.02), depth=.2); X.pop(t, .2, sfx='hit'); X.away('Nothing', .15)
    c.away('Nothing', .15); b.away('Nothing', .15); h.point('chocolate', 'left', side='L'); h.mood('chocolate', 'sad'); h.look('sugar', (.9, -.6)); h.point('sugar', 'right', side='R'); h.mood('Nothing', 'suspicious'); h.hands('Nothing', 'shrug'); h.look('Nothing', 'camera'); s.sfx('stop', 'Nothing')
    s.shot(0, on=(0, 0, 1.25), w=4.3, pitch=8); s.shot('Nothing-0.05', on=(0, 1, 1.35), w=3.7, dur=.3)


@scene('stale')
def stale(s):
    studio(s, 'teal', rim='#ffd9a0', key=.85, glow=.6); h = s.host(y=0, mood='excited', hands='front', hat='chef', look=(0, -.8)); c = cracker(s, at=(0, -.95, .70), size=.62, parent=h.body, word=False)
    c.to('stale-0.12', pos=(0, -.78, .80), dur=.12, ease='in'); h.tilt('stale-0.2', fwd=10, dur=.2); h.mood('stale-0.05', 'grin'); h.bite('stale+0.08'); h.mood('stale+0.12', 'shocked'); h.look('stale+0.15', (-1, 0)); h.tilt('stale+0.14', fwd=-6, side=5); s.cam.shake('stale+0.08', .09); c.to('stale+0.12', pos=(.0, -.95, .52), dur=.2)
    y = sign(s, '1912', at=(0, -.1, 2.34), size=.66, board='red', post=0); y.drop('1912', 6, sfx='hit'); s.cam.shake('1912', .1); h.hat.to('1912', size=(1.12, .9, .42), dur=.06, ease='out'); h.squash -= .22 * np.exp(-np.maximum(0, s.T - s.at('1912')) * 7) * (s.T >= s.at('1912')); h.mood('1912', 'hurt'); h.hands('1912', 'cheek'); h.look('1912+0.45', 'up'); h.mood('1912+0.45', 'suspicious')
    s.shot(0, on=(0, 0, 1.2), w=3.5, pitch=5); s.shot('1912-0.1', on=(0, 0, 1.68), w=4.2, dur=.22)


@scene('honeymoon')
def honeymoon(s):
    sea(s, sky='sunset', waves=5, height=.12); s.lights['rim'].set(-1, 0, .01); s.light((4.6, 1.5, 6.5), (.6, -1.8, 1.8), 330, '#ffc48a', 1.6); s.ground(rbox(12, 2.6, .3, .04), 'wood', 'planks', at=(0, -1.6, .62)); D = .92                  # the deck
    for x in np.arange(-4.5, 4.6, .75): s.add(cyl(.045, .8, soft=.01), 'white', at=(x, -.42, D))
    for z in (.4, .8): s.add(rbox(12, .07, .07, .03), 'wood' if z > .5 else 'white', 'wood' if z > .5 else 'plastic', at=(0, -.42, D + z))
    r = s.group(at=(1.55, -.62, D + .42), rot=(90, 0, 0)); r.add(ring(.34, .1), 'white'); [r.add(ring(.34, .104, 12), 'red', at=(0, 0, 0)) if False else r.add(rbox(.22, .24, .24, .05), 'red', at=(.34 * math.cos(a), .34 * math.sin(a), -.12), rot=(0, 0, math.degrees(a))) for a in (.8, 2.36, 3.94, 5.5)]
    m = peg(s, (-1.15, -1.7, D), 1.55, '#23314f', 'skin', 'tophat', turn=14); w = peg(s, (.02, -1.62, D), 1.45, '#fbf6ea', 'skin', None, turn=-14, hair='#7a4a26'); w.head.add(ball(.31, 1.05, 1.0, .9, 24), '#ffffff', 'fabric', at=(0, .09, .25)); w.head.add(rbox(.5, .05, .75, .02), '#ffffff', 'fabric', at=(0, .3, -.4))
    m.hop('honeymoon', .16, .3); w.hop('honeymoon+0.12', .16, .3); burst(s, 'honeymoon', at=(-.55, -1.8, D + 1.7), n=14, kind='hearts', colors=('red', 'pink'), power=.55, gravity=-.6, sfx='sparkle')
    e = envelope(s, at=(-.5, -2.5, D + .01), s=1.2, txt='Pilot biscuit\nApril 1912'); c = cracker(s, at=(-.5, -2.5, D + 1.75), size=.72); e.pop('saved-0.15'); c.pop('saved'); c.wobble('saved', 8); c.to('envelope-0.1', pos=(-.5, -2.5, D - .26), dur=.36, ease='in', sfx='paper'); e.flap.turn('envelope+0.3', 176, .25, axis=0, ease='in'); e.jelly('envelope+0.5', .1); s.sfx('thud', 'envelope+0.5')
    h = s.host(x=1.35, y=-1.9, z=D, size=.66, turn=-14, mood='love', hands='cheek', hat='sailor', look=(-1, .1)); h.mood('saved', 'curious'); h.look('saved', (-1, -.4)); h.hands('saved', 'rest'); h.mood('Not', 'disgusted'); h.look('Not', 'camera'); h.shake_head('Not', 3, 14); h.hands('Not', 'shrug'); s.sfx('squeak', 'taste')
    s.shot(0, on=(0, -1.7, D + .9), w=4.5, pitch=5); s.cam.push(.06); s.shot('Not', on=(.55, -1.8, D + .8), w=3.6, dur=.35)


@scene('night')
def night_(s):
    sea(s, sky='night', color='#1c4f86', waves=7, height=.12, speed=1.1); motes(s, 150, (11, 2, 8), y=20, z=9.5, size=.05, color='#fff2d0', drift=0); moon(s, at=(-3.2, 18, 9.2), r=1.0)
    S = steamer(s, at=(.35, .55, .28), s=1.05, funnels=1, stripe='#8f1f24', funnel='#d2452f'); S.bob(.06, 1.8); S.smoke(0, None, 5); h = s.host(size=.44, mood='proud', hands='salute', hat='captain', turn=-10, look=(-1, .1)); h.o.parent = S.o; h.P[:] = (-.42, -.36, 1.2); h.R[:] = 0
    m = S.mast; r = [S.add(ring(1, .035, 48, 10), '#8fe8ff', 'glow', glow=5, at=(m[0], 0, m[2]), rot=(90, 0, 0)) for _ in range(4)]
    for i, q in enumerate(r): k = (s.T - s.at('call') - i * .28) / 1.1; q.mK *= (.05 + 1.7 * np.clip(k, 0, 1))[:, None]; q.V = np.where((k > 0) & (k < 1), 1.0, 0)
    s.sfx('morse', 'call'); h.mood('call', 'shocked'); h.look('call', (-.5, 1)); h.hands('call', 'cheek'); h.mood('help', 'worried'); h.point('help', 'left', side='L'); h.look('help', 'left'); s.sfx('horn', 'help+0.15')
    s.light((-2.5, -4, 4.5), (-.1, 0, 1.8), 300, '#ffe2b8', 1.2, 'SPOT', spot=24)
    s.shot(0, on=(-.1, 0, 1.35), w=6.3, pitch=4); s.shot(.2, w=5.2, dur=1.9); s.shot('call-0.15', on=(-.75, 0, 2.0), w=3.6, dur=.4)


@scene('ice')
def ice(s):
    sea(s, sky='night', color='#2a5f92', waves=8, height=.10, speed=1.5); glow = glow_disc(s, (4.0, 26, 1.0), 17, '#ff9a5a', 1.3); glow.mK *= smooth((s.T - s.at('sunrise') + .5) / 1.3)[:, None]; sun = s.light((7, 9, 4), (0, 0, .5), 0.0, '#ffb27a', 3); sun.set('sunrise-0.3', 1500, 1.0)
    S = steamer(s, at=(.4, .9, .25), s=.92, funnels=1, stripe='#8f1f24'); S.bob(.07, 2.4, 2.2); S.smoke(0, None, 7); S.to('sunrise-0.2', pos=(-1.3, 3.4, .25), dur=1.1)
    for i, (x, y, k, v) in enumerate(((-3.2, 3.0, 2.0, 2.1), (1.5, 4.4, 2.6, 1.5), (4.6, 2.3, 1.7, 2.3), (-6.2, 5.2, 3.4, 1.2), (8, 4, 2.8, 1.6), (-2.0, -1.4, .8, 3.4), (3.4, -1.5, .9, 3.4))): b = iceberg(s, (x, y, -.15), k, i + 1); b.drive('x', lambda t, v=v: v * np.minimum(t, s.at('sunrise')) + .25 * t); b.drive('rz', lambda t, i=i: 3 * np.sin(t + i))
    boats = [rowboat(s, at=(x, y, z), s=k, people=n, turn=r) for x, y, z, k, n, r in ((.15, -1.15, -.02, 1.25, 5, 10), (2.35, .25, .12, .95, 4, -14), (-2.2, .3, .10, .9, 4, 20))]
    for i, b in enumerate(boats): b.bob(.05, 2.6, 1.5, i * 1.7); k = -6.5 * (1 - EASE['out'](clamp((s.T - s.at('sunrise') - .25 - .1 * i) / 1.5))); b.dP[:, 0] += k; L = b.lamp.o.location.copy(); s.after.append(lambda b=b, k=k, L=L: s.key(b.lamp.o, 'location', np.stack([L.x + k, 0 * k + L.y, 0 * k + L.z], 1)))
    s.sfx('wind', .3); s.shot(0, on=(.1, .6, 1.1), w=5.4, pitch=5); s.shot('found-0.2', on=(.15, -1.1, .75), w=4.3, pitch=7, dur=1.0)


@scene('answer')
def answer(s):
    night(s, 'navy', rim='#6fb8ff', rim2='#ff9d5c', stars=170, key=.5); c = cracker(s, at=(-.62, -.2, .55), size=1.35); c.float(.05, 1.6).sway(4, 1.1, axis=2); s.light((-2.2, -3.4, 5), (-.62, 0, 1.2), 420, '#ffe9c4', .8, 'SPOT', spot=30)
    T = steamer(s, at=(.35, 8.6, 1.35), s=1.9, funnels=4, hull='#10131f', stripe='#5a1a20', deck='#d8cfc0', funnel='#e09a3e', top='#565d70', lit=True, glow=0.0, windows=15, length=5.6); T.bob(.05, .8); T.show('Titanic-0.12'); m = T.lights.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e = 7.0 * smooth((s.T - s.at('Titanic')) / .5); s.after.append(lambda: s.key(m, 'default_value', e, owner=T.lights.node_tree, full='nodes["Principled BSDF"].inputs["Emission Strength"].default_value'))
    k = s.light((-1.5, 4.4, 6.5), (0.4, 8.6, 3.0), 0.0, '#ffd9a8', 4); k.set('Titanic-0.1', 620, .6)
    h = s.host(x=1.0, y=-.5, size=.74, turn=-20, mood='sad', hands='down', look=(-1, .1), talk=True); hat = h.wear('bowler'); hat.to('one', pos=(.62, -.62, .20), rot=(14, 10, 0), dur=.55, arc=.2); h.hands('one-0.05', 'front', side='R', dur=.4); h.look('Titanic', (-.7, 1)); h.mood('Titanic', 'sad', py=0); s.sfx('bell', 'Titanic')
    s.shot(0, on=(.05, 0, 1.35), w=4.2, pitch=2); s.shot('from', on=(.05, 0, 1.75), w=4.9, dur=.9)


@scene('loop')
def loop(s):
    room(s, 'mint', 'dots', second='#e9fff8', wood='cream', floor='sand', rim='#fff0c8', key=.85, panel=1.2); b = bin_(s, at=(-.95, -.35, 0), s=1.05); b.lid.turn(-.1, -98, .01, axis=0)
    h = s.host(x=.72, y=-.5, size=.9, turn=-14, mood='neutral', hands='rest', look=(-1, -.5)); c = cracker(s, at=(-.55, -.9, 1.75), size=.6, rot=(0, -18, 0)); h.hands(-1, 'point', side='L', dur=0, to=(-.5, 1.9)); h.shape[0][:] = 'grip'
    c.to('before', pos=(-.82, -.6, 1.95), dur=.35); c.to('old', pos=(-.6, -.95, 1.72), rot=(0, 0, 0), dur=.3, ease='back'); h.mood('old', 'curious'); h.look('old', (-1, .1)); h.mood('ask', 'suspicious'); h.look('ask', 'camera'); h.hands('ask', 'think', side='R'); s.sfx('squeak', 'before')
    s.shot(0, on=(0, 0, 1.3), w=4.3, pitch=6); s.shot('ask', on=(.1, -.9, 1.5), w=3.55, dur=.7)


@scene('hook-b')
def hook_b(s):
    studio(s, 'purple', rim='#ffd9a0', key=.85, glow=.7); b = balance(s, at=(0, .4, 0), s=1.05, w=2.35, h=3.1); car = cutout(s, 'automobile', 1.12, at=(0, 0, .02), depth=.45, parent=b.left); c = cracker(s, at=(0, 0, .0), size=.72, parent=b.right); b.tip(-1, -13, .01); b.tip('cracker', 15, .8); car.jelly('cracker', .12); s.sfx('thud', 'cracker')
    h = s.host(y=-.75, size=.74, mood='suspicious', hands='hips', look=(1, .4)); h.look('cracker', (-1, .5)); h.mood('sold', 'curious'); h.mood('car', 'shocked'); h.hands('car', 'up'); h.look('car', 'camera'); h.hop('car', .25)
    s.shot(0, on=(0, 0, 1.75), w=4.6, pitch=4); s.cam.push(.08)


@scene('hook-c')
def hook_c(s):
    night(s, '#5a0f1c', rim='#ff4a3a', rim2='#ff9a4a', key=.75, shiny=True); red = s.light((0, -3, 5), (0, 0, 1), 500, '#ff2a1a', 2); red.e *= .35 + .65 * (np.sin(s.T * 11) > 0)
    h = s.host(x=-.1, mood='excited', hands='front', look=(0, -.8), hat='bowler', talk=False); c = cracker(s, at=(0, -.92, .34), size=.6, parent=h.body, word=False); c.to(.1, pos=(0, -.84, .66), dur=.55); h.tilt(.1, fwd=8, dur=.5)
    h.talking = True; h.mood('and', 'worried'); h.look('and', 'camera'); h.tilt('and', fwd=0); c.to('and', pos=(0, -.95, .30), dur=.25); s.sfx('scratch', 'and'); h.P[:, 0] = lerp(h.P[:, 0], -.85, smooth((s.T - s.at('and')) / .4))
    p = paper(s, lines=4, at=(4.6, -.6, .25), w=1.75, h=2.3, title='YOU OWE'); p.add(text_mesh('$23,000', .42, .05), '#d8201c', at=(0, -.12, .42)); p.to('owe-0.1', pos=(1.12, -.6, .25), dur=.35, ease='back', sfx='paper'); p.wobble('owe+0.2', 5, 1.0); h.look('owe', 'right'); h.mood('$23,000', 'shocked'); h.hands('$23,000', 'cheek'); s.cam.shake('$23,000', .05); s.sfx('coin', '$23,000')
    s.shot(0, on=(-.1, 0, 1.25), w=3.2, pitch=3); s.shot('owe-0.1', on=(0, 0, 1.4), w=4.5, dur=.35)
