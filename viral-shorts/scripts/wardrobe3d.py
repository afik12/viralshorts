"""wardrobe3d.py - what the host can wear. h.wear('tophat') or s.host(hat='tophat', wear=['moustache']). Every hat takes a colour."""
import math
import numpy as np
from mathutils import Matrix, Vector
from kit3d import *

TOP = 1.24 + .80           # where hats sit
FACE = -.21                # the front of the cookie
MID = 1.24


def brim(r, up=0.0, t=.035, w=1.0, lift=0.0):
    """a round brim; up bends the rim upwards, lift raises the sides"""
    n = 72; R = np.linspace(.02, r, 10); v, f = [], []
    for s in (0, 1):
        for q in R:
            for i in range(n): a = 2 * math.pi * i / n; v.append((q * math.cos(a) * w, q * math.sin(a), up * (q / r) ** 3 + lift * abs(math.cos(a)) ** 2 * (q / r) ** 2 + (t if s else 0)))
    k = len(R) * n
    for j in range(len(R) - 1):
        for i in range(n): l = (i + 1) % n; c = (j * n + i, j * n + l, (j + 1) * n + l, (j + 1) * n + i); f += [c[::-1], tuple(x + k for x in c)]
    e = (len(R) - 1) * n
    for i in range(n): l = (i + 1) % n; f.append((e + i, e + l, k + e + l, k + e + i))
    return mesh(v, f)


def prof(*p, r=.05): return lathe(round_profile(p, r), 56)
def dome(r, h=None): h = h or r; return lathe([(r, -.03)] + [(max(1e-3, r * math.cos(t)), h * math.sin(t)) for t in np.linspace(0, math.pi / 2, 18)], 56)


def tophat(g, c): g.add(brim(.66, .06), c); g.add(prof((.001, 0), (.42, 0), (.46, .72), (.001, .74)), c); g.add(prof((.43, .02), (.445, .02), (.45, .16), (.43, .16)), 'red', 'fabric')
def bowler(g, c): g.add(brim(.62, .10, lift=.05), c, 'fabric'); g.add(dome(.45, .46), c, 'fabric', at=(0, 0, .05)); g.add(ring(.455, .035), 'black', at=(0, 0, .08))
def fedora(g, c): g.add(brim(.68, .02, lift=.04), c, 'fabric'); g.add(prof((.001, 0), (.44, 0), (.37, .42), (.2, .50), (.001, .40), r=.08), c, 'fabric'); g.add(prof((.44, .01), (.455, .01), (.44, .13), (.42, .13)), 'black', 'fabric')
def cowboy(g, c): g.add(brim(.80, .0, lift=.24), c, 'clay'); g.add(prof((.001, 0), (.42, 0), (.36, .44), (.2, .52), (.001, .42), r=.08), c, 'clay'); g.add(prof((.42, .01), (.44, .01), (.43, .09), (.40, .09)), 'darkwood')
def pith(g, c): g.add(brim(.68, -.10), c, 'matte', at=(0, 0, .06)); g.add(dome(.48, .44), c, 'matte', at=(0, 0, .05)); g.add(prof((.46, .07), (.50, .07), (.49, .16), (.44, .16)), 'wood'); g.add(ball(.05), c, 'matte', at=(0, 0, .46))
def crown(g, c):
    n = 120; v, f = [], []; tip = lambda a: .34 + .20 * max(0, math.cos(a * 6)) ** 1.4
    for i in range(n): a = 2 * math.pi * i / n; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in ((.46, 0), (.49 + .04, tip(a)), (.45 + .04, tip(a)), (.42, 0))]
    for i in range(n): j = (i + 1) % n; f += [(4 * i + k, 4 * j + k, 4 * j + (k + 1) % 4, 4 * i + (k + 1) % 4) for k in range(4)]
    g.add(shade_auto(mesh(v, f)), c, 'gold'); g.add(ring(.47, .035), c, 'gold', at=(0, 0, .02)); g.add(dome(.41, .36), 'red', 'fabric', at=(0, 0, .04))
    for i in range(12): a = math.pi * i / 6; (i % 2 == 0) and g.add(ball(.05), c, 'gold', at=(.51 * math.cos(a), .51 * math.sin(a), .55)); g.add(ball(.045), ('red', 'blue')[i % 2], 'gloss', at=(.485 * math.cos(a), .485 * math.sin(a), .15))
def tricorne(g, c):
    n = 90; v, f = [], []
    for j, q in enumerate((.02, .3, .42, .55, .72)):
        for i in range(n): a = 2 * math.pi * i / n + math.pi / 2; w = .5 + .5 * math.cos(3 * a + math.pi / 2); k = q * (1 - (.20 * (1 - w)) * (q > .4)); v.append((k * math.cos(a), k * math.sin(a), .02 + max(0, q - .42) * 1.5 * (1 - w) ** .8))
    for j in range(4):
        for i in range(n): l = (i + 1) % n; f.append((j * n + i, j * n + l, (j + 1) * n + l, (j + 1) * n + i))
    g.add(bake_mods(mesh(v, f), ('SOLIDIFY', dict(thickness=.045, offset=0))), c, 'fabric', bump=.05); g.add(dome(.42, .36), c, 'fabric', at=(0, 0, .03), bump=.05); g.add(tube([Vector(p) + Vector((0, 0, .02)) for p in v[-n:]] + [Vector(v[-n]) + Vector((0, 0, .02))], .022, 8), 'gold', 'gold')
def bicorne(g, c): g.add(plate([(.74 * math.sin(t), .12 + .50 * math.cos(t) * (1 if abs(t) < math.pi / 2 else .22)) for t in np.linspace(-math.pi, math.pi, 60, endpoint=False)], .36, .1), c, 'fabric', bump=.05); g.add(ring(.09, .03), 'gold', 'gold', rot=(90, 0, 0), at=(.0, -.2, .36)); g.add(ball(.075, 1, .4, 1), 'red', at=(0, -.2, .36))
def helmet(g, c): g.add(prof((.001, .46), (.2, .42), (.40, .26), (.47, .06), (.56, -.03), (.575, -.03), (.5, .09), (.42, .30), (.2, .46), (.001, .5), r=.04), c, 'matte', rough=.5)
def knight(g, c):
    g.add(dome(.60, .56), c, 'metal', at=(0, .02, -.02)); g.add(ring(.60, .045), 'gold', 'gold', at=(0, .02, -.02)); g.add(tube([(0, .60 * math.cos(t) + .02, .57 * math.sin(t)) for t in np.linspace(.1, 3.0, 20)], .04, 10), c, 'metal')
    for i in range(7): t = .5 + i * .33; g.add(ball(.12 - .006 * i, .55, 1, 1.3), 'red', 'fabric', at=(0, -.30 + .15 * i, .72 + .16 * math.sin(t * 1.1)), bump=.3)
def aviator(g, c):
    g.add(dome(.68, .46), c, 'clay', at=(0, .02, -.10))
    for sx in (-1, 1): g.add(ball(.22, .5, .9, 1.5), c, 'clay', at=(sx * .80, .02, -.42), rot=(0, sx * -28, 0)); g.add(ring(.17, .045), 'gold', 'gold', rot=(70, 0, 0), at=(sx * .2, -.50, .12)); g.add(ball(.16, 1, .4, 1), '#9fd8ff', 'gloss', rot=(-20, 0, 0), at=(sx * .2, -.49, .12))
    g.add(ring(.665, .035), 'black', at=(0, .02, .06), size=(1, 1, 1.4))
def sailor(g, c): g.add(prof((.001, 0), (.42, 0), (.5, .22), (.46, .26), (.40, .1), (.001, .1), r=.04), c, 'fabric', bump=.04); g.add(dome(.41, .22), c, 'fabric', at=(0, 0, .1), bump=.04)
def captain(g, c): g.add(prof((.001, .1), (.42, .1), (.6, .34), (.52, .44), (.001, .46), r=.06), c, 'fabric', bump=.04); g.add(prof((.40, 0), (.44, 0), (.45, .16), (.40, .16)), 'black'); g.add(plate([(.42 * math.cos(t), .20 * math.sin(t)) for t in np.linspace(0, -math.pi, 24)], .04, .015), 'black', 'gloss', rot=(-62, 0, 0), at=(0, -.36, .02)); g.add(ball(.075, 1, .5, 1), 'gold', 'gold', at=(0, -.45, .18))
def police(g, c): captain(g, c); g.add(plate(star(5, .1), .04, .01), 'gold', 'gold', at=(0, -.5, .27))
def chef(g, c):
    g.add(prof((.001, 0), (.42, 0), (.44, .34), (.001, .34)), c, 'fabric', bump=.04)
    for i in range(7): a = 2 * math.pi * i / 7; g.add(ball(.23), c, 'fabric', at=(.27 * math.cos(a), .27 * math.sin(a), .46), bump=.04)
    g.add(ball(.32), c, 'fabric', at=(0, 0, .54), bump=.04)
def judge(g, c):
    g.add(ball(.60, 1, .55, .7), c, 'fabric', at=(0, .05, -.10), bump=.04)
    for sx in (-1, 1):
        for i in range(5): g.add(pill(.085, .42, 20), c, 'fabric', rot=(0, 90, 0), at=(sx * .80 - .21, -.10, -.12 - .17 * i), bump=.04)
    for i in range(5): g.add(ball(.13, 1, .8, .8), c, 'fabric', at=((i - 2) * .2, -.24, .1 + .1 * (1 - ((i - 2) / 2) ** 2)), bump=.04)
def viking(g, c):
    g.add(prof((.54, -.02), (.54, .05), (.42, .30), (.2, .44), (.001, .48), r=.05), c, 'metal'); g.add(ring(.54, .04), 'gold', 'gold', at=(0, 0, .02)); g.add(rbox(.09, .04, .42, .02), c, 'metal', at=(0, -.53, -.32)); g.add(tube([(0, .52 * math.cos(t), .48 * math.sin(t)) for t in np.linspace(.05, 3.1, 20)], .035, 10), 'gold', 'gold')
def graduate(g, c): g.add(rbox(1.05, 1.05, .05, .02), c, 'fabric', rot=(8, 0, 45), at=(0, 0, .28), bump=.03); g.add(prof((.40, -.05), (.44, -.05), (.44, .28), (.001, .28)), c, 'fabric', bump=.03); g.add(tube([(0, 0, .35), (.3, -.32, .34), (.5, -.5, .28), (.51, -.51, .0)], .02), 'gold', 'fabric'); g.add(pill(.05, .2), 'gold', 'fabric', at=(.51, -.51, -.18))
def santa(g, c):
    P = [(0, 0, 0), (.02, 0, .25), (.1, 0, .48), (.28, -.02, .62), (.48, -.05, .55), (.58, -.08, .34)]; g.add(tube([Vector(p) for p in P], [.45, .38, .29, .2, .12, .06], 28), c, 'fabric'); g.add(ring(.45, .1), 'white', 'fabric', bump=.5, at=(0, 0, .02)); g.add(ball(.12), 'white', 'fabric', bump=.5, at=(.6, -.09, .26))
def nightcap(g, c): santa(g, c)
def party(g, c):
    g.add(prof((.001, 0), (.33, 0), (.02, .78), (.001, .78), r=.02), c); g.add(ball(.09), 'yellow', 'fabric', at=(0, 0, .8))
    for i in range(12): a = i * 2.4; z = .08 + i * .05; r = .33 * (1 - z / .78) + .01; g.add(ball(.045), ('yellow', 'white', 'sky')[i % 3], at=(r * math.cos(a), r * math.sin(a), z))
def hardhat(g, c): g.add(brim(.6, -.02, .045), c, at=(0, 0, 0)); g.add(dome(.49, .43), c, at=(0, 0, .03)); g.add(tube([(0, .48 * math.cos(t), .02 + .42 * math.sin(t)) for t in np.linspace(.05, 3.1, 20)], .05, 10), c)
def beret(g, c): g.add(ball(.6, 1.05, .8, .3), c, 'fabric', rot=(0, 12, 0), at=(.1, 0, .14), bump=.04); g.add(pill(.03, .13), c, 'fabric', at=(.12, 0, .29)); g.add(ring(.42, .04), 'black', 'fabric', at=(0, 0, .02))
def detective(g, c):
    g.add(dome(.52, .42), c, 'fabric', at=(0, .0, .02))
    for sy in (-1, 1): g.add(ball(.32, 1, .85, .16), c, 'fabric', rot=(sy * 14, 0, 0), at=(0, sy * .46, .05))
    for sx in (-1, 1): g.add(ball(.2, .35, .7, 1), c, 'fabric', rot=(0, sx * -14, 0), at=(sx * .44, 0, .22))
    g.add(ball(.05), 'red', 'fabric', at=(0, 0, .43)); g.add(ball(.09, 1.7, .5, .6), 'red', 'fabric', at=(0, 0, .41))
def pharaoh(g, c):
    g.add(plate([(-.62, .1), (-.42, .36), (0, .48), (.42, .36), (.62, .1), (1.42, -1.0), (1.12, -1.22), (.86, -.45), (.62, -.10), (-.62, -.10), (-.86, -.45), (-1.12, -1.22), (-1.42, -1.0)][::-1], .5, .06), 'gold', 'gold', at=(0, .06, 0)); 
    for i in range(6): z = -.16 - i * .17; k = .82 + i * .082; [g.add(rbox(.34, .06, .07, .02), 'blue', at=(sx * k, -.2, z), rot=(0, sx * 32, 0)) for sx in (-1, 1)]
    g.add(pill(.06, .34), 'gold', 'gold', at=(0, -.24, .12), rot=(18, 0, 0)); g.add(ball(.07), 'red', 'gloss', at=(0, -.32, .42))
def laurel(g, c):
    for sx in (-1, 1):
        for i in range(9): a = math.pi / 2 + sx * (.12 + i * .16); g.add(ball(.13, .42, .3, 1), c, 'plastic', at=(1.03 * math.cos(a) * .92, -.2, 1.03 * math.sin(a) * .98 - .8), rot=(0, sx * (62 + i * 9), 0))
def astronaut(g, c): g.add(ball(1.34, 1, .72, 1, 64), '#dff2ff', 'glass', at=(0, 0, -.78)).o.visible_shadow = False; g.add(ring(.62, .11), 'white', at=(0, 0, -1.92), size=(1, .8, 1)); g.add(ball(.13), 'red', 'gloss', at=(1.28, 0, -.7)); g.add(ball(.13), 'red', 'gloss', at=(-1.28, 0, -.7))
def headphones(g, c):
    g.add(tube([(1.08 * math.cos(t), 0, 1.13 * math.sin(t) - .80) for t in np.linspace(.12, math.pi - .12, 30)], .06), c)
    for sx in (-1, 1): g.add(cyl(.27, .2, soft=.06), c, rot=(0, sx * 90, 0), at=(sx * .98, 0, -.62)); g.add(cyl(.22, .06, soft=.02), 'orange', rot=(0, sx * 90, 0), at=(sx * 1.17, 0, -.62))


def glasses(g, c): [g.add(ring(.275, .03), c, 'gloss', rot=(90, 0, 0), at=(sx * .285, FACE - .15, MID + .215)) for sx in (-1, 1)]; g.add(tube([(-.05, FACE - .16, MID + .24), (0, FACE - .17, MID + .27), (.05, FACE - .16, MID + .24)], .025), c, 'gloss')
def shades(g, c): [g.add(plate(rrect(.52, .36, .14), .06, .02), 'black', 'gloss', at=(sx * .29, FACE - .17, MID + .2)) for sx in (-1, 1)]; g.add(rbox(.2, .05, .06, .02), 'black', at=(0, FACE - .17, MID + .27))
def monocle(g, c): g.add(ring(.285, .032), 'gold', 'gold', rot=(90, 0, 0), at=(.285, FACE - .15, MID + .215)); g.add(tube([(.55, FACE - .13, MID + .12), (.66, FACE - .1, MID - .12), (.66, FACE - .06, MID - .42), (.6, FACE, MID - .62)], .012), 'gold', 'gold')
def moustache(g, c): [g.add(tube([(0, 0, 0), (sx * .12, -.03, .02), (sx * .25, -.02, -.04), (sx * .36, 0, .03), (sx * .40, .01, .10)], [.055, .07, .055, .03, .008]), c, 'fabric', at=(0, FACE - .06, MID - .17)) for sx in (-1, 1)]
def beard(g, c): [g.add(ball(.19 - .012 * abs(i), 1, .55, 1), c, 'fabric', bump=.5, at=(.125 * i, FACE - .05, MID - .50 - .16 * math.cos(i * .28) - .05 * (i % 2))) for i in range(-5, 6)]
def bowtie(g, c): [g.add(blob([((sx * .07, 0, 0), .07), ((sx * .25, 0, .09), .10), ((sx * .25, 0, -.09), .10)], .02, 5), c, 'fabric', bump=.04, at=(0, FACE - .07, MID - .76)) for sx in (-1, 1)]; g.add(ball(.085, 1, .8, 1), c, 'fabric', bump=.04, at=(0, FACE - .11, MID - .76))
def tie(g, c): g.add(plate([(-.05, 0), (.05, 0), (.1, -.36), (0, -.46), (-.1, -.36)][::-1], .06, .02), c, 'fabric', bump=.04, at=(0, FACE - .06, MID - .62)); g.add(ball(.075, 1, .6, .8), c, 'fabric', bump=.04, at=(0, FACE - .08, MID - .6))
def scarf(g, c): g.add(tube([(.86 * math.sin(t), FACE * 1.35 * math.cos(t) * 1.2, MID - .60 - .16 * math.cos(t)) for t in np.linspace(-math.pi, math.pi, 40)], .12, 14), c, 'fabric', bump=.3); g.add(rbox(.22, .08, .5, .04), c, 'fabric', bump=.3, at=(.34, FACE - .16, MID - 1.14), rot=(0, 8, 0))
def medal(g, c): g.add(plate([(-.1, .0), (.1, 0), (.07, -.2), (-.07, -.2)][::-1], .03, .01), 'red', 'fabric', at=(-.62, FACE - .05, MID - .28)); g.add(cyl(.11, .04, soft=.015), 'gold', 'gold', rot=(90, 0, 0), at=(-.62, FACE - .05, MID - .56)); g.add(plate(star(5, .07), .03, .008), 'gold', 'gold', at=(-.62, FACE - .10, MID - .56))
def eyepatch(g, c): g.add(ball(.29, 1, .3, 1), 'black', 'clay', at=(-.285, FACE - .13, MID + .215)); g.add(tube([(-.95, FACE * .9, MID + .02), (-.6, FACE - .03, MID + .13), (0, FACE - .03, MID + .34), (.5, FACE - .03, MID + .53), (.72, FACE * .8, MID + .62)], .022), 'black')
def cape(g, c):
    n, h = 60, 14; v, f = [], []
    for i in range(n): u = i / (n - 1) * 2 - 1; v += [(u * (.72 + .75 * q), .28 + .42 * q + .07 * math.sin(u * 15) * q, MID + .45 - 1.62 * q) for q in np.linspace(0, 1, h)]
    for i in range(n - 1): f += [(i * h + k, (i + 1) * h + k, (i + 1) * h + k + 1, i * h + k + 1) for k in range(h - 1)]
    g.add(mesh(v, f), c, 'fabric', bump=.04)


HATS = dict(tophat='black', bowler='#4a3428', fedora='#6b5a48', cowboy='#9a6335', pith='#efe2c0', crown='gold', tricorne='#2b2230', bicorne='#1f2a52', helmet='#6d7548', knight='steel', aviator='#7a4a2c', sailor='white', captain='white', police='#1f2f5e', chef='white', judge='#e9e4d8', viking='steel', graduate='black', santa='red', nightcap='#5a7fc0',
            party='pink', hardhat='yellow', beret='#a81f2d', detective='#9a7a4f', pharaoh='gold', laurel='#4fae4a', astronaut='white', headphones='cream')
EXTRAS = dict(glasses='black', shades='black', monocle='gold', moustache='#5a2f1c', beard='#d9d2c6', bowtie='red', tie='red', scarf='red', medal='gold', eyepatch='black', cape='red')


def dress(h, name, color=None, tilt=0):
    """puts it on and returns it as a Thing, so it can pop, drop or fly off"""
    if name in HATS: g = h.body.group(at=(0, 0, TOP), rot=(0, tilt, 0), size=(1.02, .82, 1.0)); globals()[name](g, color or HATS[name])
    elif name in EXTRAS: g = h.body.group(); globals()[name](g, color or EXTRAS[name])
    else: raise SystemExit(f'the wardrobe has no "{name}"; hats: {", ".join(HATS)}; more: {", ".join(EXTRAS)}')
    return g
