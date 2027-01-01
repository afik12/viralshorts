# One function per scene id in script.json. Times are seconds or spoken words: 0.4, 'word', 'word-0.1', 'end-0.5'.
# Everything there is to use: references/blender.md. A complete video: assets/example-titanic.


@scene('hook')
def hook(s):
    room(s, 'deepteal', 'diamond'); c = clock(s, at=(-1.0, .6, 2.1), r=.85, speed=240); s.text('50%', .8, 'yellow', at=(0, .8, 3.7), glow=.45).jelly('half', .3)
    h = s.host(x=1.0, y=-.3, size=.85, turn=-18, mood='curious', look=(-1, .3)); h.hop(.25, .2); h.mood('forget', 'shocked'); h.hands('forget', 'cheek'); h.look('one', c); h.mood('one', 'worried'); s.sfx('ticktock', 'one')
    s.shot(0, on=(0, 0, 1.65), w=4.6, pitch=4); s.cam.push(.08)


@scene('why')
def why(s):
    studio(s, 'orange'); b = bin_(s, at=(1.15, 0, 0)); b.lid.turn(-.1, -98, .01, axis=0); h = s.host(x=-.75, size=.9, turn=14, mood='smug', hands='hold', look=(.8, -.2))
    for i, w in enumerate(('brain', 'throws', 'never')): p = paper(s, lines=4, at=(-.1, -.6, 1.2), w=.6, h=.75); p.pop(max(0, s.at(w) - .3)); p.to(w, pos=(1.15, -.1, 1.0), rot=(0, 200, 40), size=.5, dur=.35, arc=1.2, sfx='paper'); p.hide(s.at(w) + .36)
    h.hands('throws', 'side', side='R'); s.shot(0, on=(.1, 0, 1.3), w=4.4)


@scene('fix')
def fix(s):
    night(s, 'navy', stars=90); h = s.host(mood='proud', hands='pointup'); h.mood('loud', 'excited'); h.hands('loud', 'up'); h.look('ask', 'camera'); h.mood('ask', 'suspicious'); h.hands('ask', 'think')
    for i in range(3): r = s.add(ring(1, .04), 'teal', 'glow', glow=3, at=(0, .5, 1.2), rot=(90, 0, 0)); k = (s.T - s.at('loud') - i * .2) / .8; r.mK *= (.05 + 2.4 * np.clip(k, 0, 1))[:, None]; r.V = np.where((k > 0) & (k < 1), 1.0, 0)
    s.shot(0, w=4.2); s.shot('ask', w=3.0, dur=.4)


# ---- the two other openings ("hooks" in script.json): another first scene over the same video
@scene('hook-b')
def hook_b(s):
    studio(s, 'purple'); h = s.host(size=.9, mood='thinking', hands='think'); s.text('?', 1.6, 'yellow', at=(1.3, .3, 2.6), glow=.4).sway(8).pulse(.05); h.point('you', 'camera'); h.mood('remember', 'suspicious'); s.shot(0, on=(.2, 0, 1.4), w=4.4); s.cam.push(.1)


@scene('hook-c')
def hook_c(s):
    night(s, 'brick', rim='#ff6a3a'); b = bin_(s, at=(0, 0, 0), s=2.15); b.lid.turn(-.1, -100, .01, axis=0); h = s.host(y=-.05, z=1.85, size=.82, mood='scared', hands='cheek', look=(0, 0))
    h.shiver('throw', .6); h.look('away-0.3', 'up'); b.lid.turn('away-0.05', 78, .14, axis=0, ease='in', sfx='thud'); h.to('away-0.03', pos=(0, -.05, 1.25), dur=.1, ease='in'); s.cam.shake('away', .06); s.shot(0, on=(0, 0, 2.2), w=4.8, pitch=6)
