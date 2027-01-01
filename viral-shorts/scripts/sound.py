"""Music beds and sound effects, synthesised here so nothing needs a licence."""
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly

SR = 44100
rng = np.random.default_rng(7)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=.005, r=.05):
    e = np.ones(n); a = min(n, max(1, int(a * SR))); r = min(n, max(1, int(r * SR)))
    e[:a] *= np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r)
    return e


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- effects
def whoosh(d=.42):
    t = t_(d); n = rng.standard_normal(len(t)); out = np.zeros(len(t)); p = t / d
    for i, f in enumerate([350, 700, 1300, 2400, 4200]):
        c = .18 + .14 * i if i < 3 else .46 + .05 * (i - 3)
        out += filt(n, 'bandpass', [f * .7, f * 1.4]) * np.exp(-((p - c) / .2) ** 2)
    return out * np.sin(np.pi * p) ** 1.3 * .5


def hit(d=.7):
    t = t_(d); f = 48 + 110 * np.exp(-t * 26)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    snap = filt(rng.standard_normal(len(t)), 'lowpass', 2600) * np.exp(-t * 55)
    return np.tanh(1.5 * body + .5 * snap) * .75


def pop(d=.09):
    t = t_(d); f = 380 + 720 * (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 42) * env(len(t), .002, .02) * .55


def ding(d=1.1):
    t = t_(d)
    return sum(a * np.sin(2 * np.pi * 1318.5 * k * t) * np.exp(-t * q) for k, a, q in [(1, .5, 4.5), (2.01, .22, 6), (2.76, .14, 9), (5.4, .06, 14)]) * env(len(t), .002, .1) * .6


def tick(d=.03):
    t = t_(d)
    return (np.sin(2 * np.pi * 2300 * t) * .5 + filt(rng.standard_normal(len(t)), 'highpass', 4000) * .3) * np.exp(-t * 190)


def click(d=.05):
    t = t_(d)
    return filt(rng.standard_normal(len(t)), 'bandpass', [1200, 5200]) * np.exp(-t * 150) * .8


def riser(d=1.3):
    t = t_(d); p = t / d; f = 140 * 2 ** (2.2 * p)
    return (filt(rng.standard_normal(len(t)), 'highpass', 1800) * p ** 2.4 * .3 + np.sin(2 * np.pi * np.cumsum(f) / SR) * p ** 2 * .18) * env(len(t), .05, .02)


def heart(d=.62):
    t = t_(d)
    def thump(at, a):
        u = np.clip(t - at, 0, None); f = 44 + 38 * np.exp(-u * 30)
        return (t >= at) * a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 17)
    return np.tanh(1.9 * (thump(0, 1) + thump(.2, .72))) * .8


def stop(d=.55):
    t = t_(d); f = 300 * (1 - t / d) ** 1.7 + 30
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .14 * (1 - t / d) + .3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / d)


def glitch(d=.24):
    t = t_(d); step = np.floor(t * 46)
    return np.sign(np.sin(2 * np.pi * (180 + 900 * ((step * 7919) % 13) / 13) * t)) * ((step * 31) % 5 > 1) * .2 * env(len(t), .001, .02)


def noise(d): return rng.standard_normal(int(d * SR))
def tone(f, t, k=0.0): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR + k)


def boing(d=.5):
    t = t_(d); f = 170 + 260 * (1 - np.exp(-t * 9)) + 90 * np.exp(-t * 6) * np.sin(2 * np.pi * 13 * t)
    return (tone(f, t) + .35 * tone(2 * f, t) + .15 * tone(3 * f, t)) * np.exp(-t * 7) * env(len(t), .004, .05) * .5


def crunch(d=.34):
    t = t_(d); out = np.zeros(len(t)); n = filt(noise(d), 'bandpass', [1100, 6500])
    for i in range(11): at = .012 + .20 * rng.random() ** 1.3; out += n * (t >= at) * np.exp(-np.clip(t - at, 0, None) * (90 + 120 * rng.random())) * (.4 + .8 * rng.random())
    return np.tanh(out * .9 + .5 * tone(90 * np.exp(-t * 8) + 60, t) * np.exp(-t * 26)) * .7


def thud(d=.28):
    t = t_(d); return np.tanh(1.3 * tone(62 + 70 * np.exp(-t * 40), t) * np.exp(-t * 17) + .4 * filt(noise(d), 'lowpass', 900) * np.exp(-t * 45)) * .8


def boom(d=1.7):
    t = t_(d); n = filt(noise(d), 'lowpass', 420) * np.exp(-t * 2.6) * 2.2 + filt(noise(d), 'bandpass', [500, 2600]) * np.exp(-t * 9) * .7
    return np.tanh(n + 1.3 * tone(34 + 60 * np.exp(-t * 9), t) * np.exp(-t * 3.2)) * env(len(t), .002, .3) * .8


def splash(d=.8):
    t = t_(d); out = filt(noise(d), 'bandpass', [700, 7000]) * np.exp(-t * 7) * np.clip(t * 60, 0, 1) * .7
    for i in range(9): at = .05 + .5 * rng.random(); u = np.clip(t - at, 0, None); f = 500 + 900 * rng.random(); out += .16 * (t >= at) * np.sin(2 * np.pi * (f * u + 1800 * u * u)) * np.exp(-u * 38)
    return out * env(len(t), .002, .1)


def bell(d=2.0):
    t = t_(d); return sum(a * np.sin(2 * np.pi * 523 * k * t) * np.exp(-t * q) for k, a, q in [(.5, .25, 1.4), (1, .4, 1.9), (1.19, .22, 2.4), (1.5, .16, 3), (2, .3, 3.2), (2.74, .14, 5), (3.76, .08, 8)]) * env(len(t), .001, .2) * .6


def squeak(d=.16):
    t = t_(d); f = 780 + 900 * (t / d) ** .6 + 60 * np.sin(2 * np.pi * 42 * t); return (tone(f, t) + .3 * tone(2 * f, t)) * np.sin(np.pi * t / d) ** .7 * .3


def sparkle(d=.9):
    t = t_(d); out = np.zeros(len(t))
    for i, k in enumerate((0, 4, 7, 12, 16, 19)): u = np.clip(t - i * .055, 0, None); f = 1568 * 2 ** (k / 12); out += (t >= i * .055) * (np.sin(2 * np.pi * f * u) + .3 * np.sin(2 * np.pi * f * 2.76 * u)) * np.exp(-u * 8)
    return out * .16 * env(len(t), .001, .1)


def shutter(d=.16):
    t = t_(d); n = filt(noise(d), 'bandpass', [1500, 7000]); return (n * np.exp(-t * 130) + n * (t > .07) * np.exp(-np.clip(t - .07, 0, None) * 90) * .8) * .8


def drum(d=1.1):
    """a snare roll that ends at the given moment"""
    t = t_(d); out = np.zeros(len(t)); n = filt(noise(d), 'bandpass', [900, 7000])
    for i in range(int(d * 21)): at = i / 21; u = np.clip(t - at, 0, None); out += (t >= at) * (n * np.exp(-u * 60) + .5 * np.sin(2 * np.pi * 190 * u) * np.exp(-u * 45)) * (.25 + .75 * (at / d) ** 1.6)
    return out * .38 * env(len(t), .01, .01)


def knock(d=.42):
    t = t_(d); hit1 = lambda at: (t >= at) * (np.sin(2 * np.pi * 340 * np.clip(t - at, 0, None)) + .6 * np.sin(2 * np.pi * 790 * np.clip(t - at, 0, None))) * np.exp(-np.clip(t - at, 0, None) * 48); return (hit1(0) + hit1(.17)) * .6


def paper(d=.42):
    t = t_(d); m = np.interp(t, np.linspace(0, d, 26), rng.random(26) ** 2); return filt(noise(d), 'bandpass', [2200, 9000]) * m * np.sin(np.pi * t / d) ** .5 * .55


def coin(d=.8):
    t = t_(d); out = 0
    for at, f in ((0, 2093), (.07, 2794)): u = np.clip(t - at, 0, None); out = out + (t >= at) * (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 1.504 * u) + .25 * np.sin(2 * np.pi * f * 2.31 * u)) * np.exp(-u * 9)
    return out * .22 * env(len(t), .001, .1)


def trumpet(d=1.05):
    t = t_(d); out = np.zeros(len(t))
    for at, l, m in ((0, .13, 67), (.16, .13, 67), (.32, .7, 72)): u = np.clip(t - at, 0, None); on = (u > 0) & (u < l); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5.5 * u) * (u > .25)); w = sum(np.sin(2 * np.pi * f * k * u) / k ** .8 for k in range(1, 9)); out += w * on * np.clip(u * 45, 0, 1) * np.clip((l - u) * 25, 0, 1)
    return filt(out, 'lowpass', 4200) * .12


def gulp(d=.26):
    t = t_(d); f = np.where(t < .12, 420 - 2300 * t, 150 + 1500 * (t - .12)); return tone(f, t) * np.exp(-((t - .06) / .05) ** 2) * .7 + tone(f, t) * np.exp(-((t - .17) / .035) ** 2) * .5


def wind(d=1.4):
    t = t_(d); return filt(noise(d), 'bandpass', [300, 1100]) * np.sin(np.pi * t / d) ** 1.5 * (1 + .4 * np.sin(2 * np.pi * 2.3 * t)) * .6


def ticktock(d=1.0):
    t = t_(d); k = lambda at, f: (t >= at) * np.sin(2 * np.pi * f * np.clip(t - at, 0, None)) * np.exp(-np.clip(t - at, 0, None) * 95); return (k(0, 1900) + k(.5, 1420)) * .5


def applause(d=1.7):
    t = t_(d); out = np.zeros(len(t))
    for i in range(170): at = int(rng.random() * (d - .1) * SR); c = filt(noise(.05), 'bandpass', [700 + 900 * rng.random(), 3400]) * np.exp(-t_(.05) * 95); out[at:at + len(c)] += c * (.3 + .7 * rng.random())
    return out * np.sin(np.pi * t / d) ** .6 * .5


def fall(d=.75):
    """slide whistle down, ends at the given moment"""
    t = t_(d); f = 1500 - 1050 * (t / d) ** 1.2 + 22 * np.sin(2 * np.pi * 7 * t); return (tone(f, t) + .12 * tone(2 * f, t)) * env(len(t), .03, .04) * .2


def zip_(d=.2):
    t = t_(d); return (tone(320 + 1500 * (t / d) ** 1.4, t) * .3 + filt(noise(d), 'highpass', 3000) * .12) * np.sin(np.pi * t / d)


def scratch(d=.36):
    t = t_(d); m = np.abs(np.sin(2 * np.pi * 4.2 * t)) ** .6; return filt(np.sign(tone(260 + 900 * m, t)) * .4 + noise(d) * .5, 'bandpass', [500, 4200]) * m * env(len(t), .003, .05) * .5


def morse(d=1.5):
    """· · · — — — · · ·"""
    t = t_(d); out = np.zeros(len(t)); at = .02
    for u in (1, 1, 1, 3, 3, 3, 1, 1, 1): l = .052 * u; out += ((t >= at) & (t < at + l)) * np.sin(2 * np.pi * 690 * t); at += l + .052
    return np.convolve(out, np.hanning(90) / np.hanning(90).sum(), 'same') * .4


def horn(d=1.6):
    """a ship's horn"""
    t = t_(d); return np.tanh(1.6 * sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 3 * t) * .05) for f in (110, 138.6, 220, 330)) / 3) * env(len(t), .12, .4) * .45


FX = dict(morse=morse, horn=horn, whoosh=whoosh, hit=hit, pop=pop, ding=ding, tick=tick, click=click, riser=riser, heart=heart, stop=stop, glitch=glitch, boing=boing, crunch=crunch, thud=thud, boom=boom, splash=splash, bell=bell, squeak=squeak, sparkle=sparkle, shutter=shutter, drum=drum,
          knock=knock, paper=paper, coin=coin, trumpet=trumpet, gulp=gulp, wind=wind, ticktock=ticktock, applause=applause, fall=fall, zip=zip_, scratch=scratch)
LEVEL = dict(morse=.6, horn=.55, whoosh=.34, hit=.6, pop=.5, ding=.34, tick=.4, click=.5, riser=.5, heart=.9, stop=.7, glitch=.5, boing=.42, crunch=.95, thud=.75, boom=.8, splash=.6, bell=.45, squeak=.5, sparkle=.6, shutter=.6, drum=.7, knock=.8, paper=.7, coin=.55, trumpet=.8, gulp=.7, wind=.5, ticktock=.6, applause=.6, fall=.55, zip=.6, scratch=.6)
EARLY = dict(riser=1.3, drum=1.1, fall=.75)        # these build up and end at their moment


# ---------------------------------------------------------------- music
def put(buf, x, at, pan=0.0, g=1.0):
    i = int(at * SR)
    if i >= buf.shape[0] or i < 0: return
    x = x[:buf.shape[0] - i]
    buf[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414
    buf[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414


def saw(f, t, det=.004):
    return sum(2 * ((f * k * t + ph) % 1) - 1 for k, ph in ((1, 0), (1 + det, .31), (1 - det, .67))) / 3


def pad(notes, d, cut):
    t = t_(d + .5); x = sum(saw(hz(n), t) for n in notes) / len(notes)
    return filt(x, 'lowpass', cut) * env(len(t), min(.5, d * .3), .5)


def pluck(n, d=.5, bright=1.0):
    t = t_(d); f = hz(n)
    return (np.sin(2 * np.pi * f * t + 1.6 * bright * np.exp(-t * 14) * np.sin(4 * np.pi * f * t)) * np.exp(-t * 6)) * env(len(t), .003, .05)


def ep(n, d):
    t = t_(d); f = hz(n)
    return (np.sin(2 * np.pi * f * t + .9 * np.exp(-t * 4) * np.sin(2 * np.pi * f * t)) + .16 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9)) * np.exp(-t * 1.7) * (1 + .1 * np.sin(2 * np.pi * 5 * t)) * env(len(t), .006, .08)


def bass(n, d):
    t = t_(d); f = hz(n)
    return np.tanh(1.7 * (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t))) * env(len(t), .006, .06) * np.exp(-t * 1.2)


def kick():
    t = t_(.32); f = 46 + 120 * np.exp(-t * 36)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)


def clap():
    t = t_(.22); return filt(rng.standard_normal(len(t)), 'bandpass', [900, 3800]) * (np.exp(-t * 26) + .6 * np.exp(-np.abs(t - .012) * 260)) * .5


def hat(o=False):
    t = t_(.22 if o else .06); return filt(rng.standard_normal(len(t)), 'highpass', 7600) * np.exp(-t * (18 if o else 75)) * .32


def pizz(n, d=.32):
    """a plucked string: short, woody, a little cheeky"""
    t = t_(d); f = hz(n); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (9 + 5 * k)) / k ** 1.1 for k in range(1, 7)) * env(len(t), .002, .04) * .8


def box(n, d=1.6):
    """a music box note"""
    t = t_(d); f = hz(n); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + .4 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 7) + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)) * env(len(t), .002, .2) * .6


def music(mood, dur):
    """tense | upbeat | chill | epic | sneaky | wonder -> stereo bed"""
    n = int((dur + 1) * SR); b = np.zeros((n, 2)); drums = np.zeros((n, 2))
    bpm, chords, roots = dict(
        tense=(100, [[57, 60, 64], [57, 60, 65], [53, 57, 60], [52, 56, 59]], [33, 33, 29, 28]),
        upbeat=(118, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67]], [36, 33, 29, 31]),
        chill=(84, [[62, 65, 69, 72], [59, 65, 67, 71], [60, 64, 67, 71], [57, 60, 64, 67]], [38, 31, 36, 33]),
        epic=(80, [[50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [48, 55, 60, 64]], [26, 22, 29, 24]),
        sneaky=(108, [[57, 60, 64, 69], [57, 60, 65, 69], [55, 59, 62, 65], [52, 56, 59, 64]], [33, 29, 31, 28]),
        wonder=(76, [[60, 64, 67, 72], [57, 60, 64, 72], [53, 57, 60, 69], [55, 59, 62, 71]], [24, 21, 29, 31]),
    )[mood]
    beat = 60 / bpm; bar = beat * 4; K, CL = kick(), clap(); i = 0
    while i * bar < dur:
        at = i * bar; ch = chords[i % 4]; root = roots[i % 4]
        if mood == 'tense':
            put(b, pad([c - 12 for c in ch], bar, 620), at, g=.34)
            for k in range(8): put(b, bass(root + 12, beat * .42), at + k * beat / 2, g=.36 if k % 4 else .5)
            for k in range(16): put(drums, hat(), at + k * beat / 4, .3 * (-1) ** k, .22 + .16 * rng.random() + (.2 if k % 4 == 2 else 0))
            for k in (0, 2.5): put(drums, K, at + k * beat, g=.62)
            if i % 2: put(drums, CL, at + 3 * beat, g=.24)
        elif mood == 'upbeat':
            put(b, pad(ch, bar, 1500), at, g=.17)
            for k in range(8): put(b, pluck(ch[(k * 3 + i) % len(ch)] + 12, .4), at + k * beat / 2, .5 * (-1) ** k, .2)
            for k in (0, .75, 1.5, 2.5, 3): put(b, bass(root + 12, beat * .5), at + k * beat, g=.4)
            for k in range(4): put(drums, K, at + k * beat, g=.62); put(drums, hat(True), at + (k + .5) * beat, g=.32)
            for k in (1, 3): put(drums, CL, at + k * beat, g=.42)
        elif mood == 'chill':
            for j, c in enumerate(ch): put(b, ep(c, bar * .98), at + j * .012, (j - 1.5) * .3, .2)
            put(b, ep(ch[(i * 2) % 4] + 12, beat), at + 2.5 * beat, .4, .1)
            put(b, bass(root + 12, beat * 1.4), at, g=.42); put(b, bass(root + 12, beat * .7), at + 2.5 * beat, g=.34)
            for k in (0, 2.62): put(drums, K, at + k * beat, g=.5)
            for k in (1, 3): put(drums, filt(CL, 'lowpass', 2600), at + k * beat, g=.44)
            for k in range(8): put(drums, hat(), at + (k + (.12 if k % 2 else 0)) * beat / 2, .25, .3 if k % 2 else .2)
        elif mood == 'sneaky':                                           # tiptoe: plucked strings, a walking bass, brushes
            for k, (n_, g) in enumerate(((0, .5), (2, .3), (1, .34), (3, .3), (2, .44), (1, .28), (3, .36), (None, 0))):
                if n_ is not None: put(b, pizz(ch[n_] + (12 if i % 2 and k in (3, 6) else 0)), at + k * beat / 2, .35 * (-1) ** k, g)
            for k, st in enumerate((0, 7, 12, 11 if i % 4 != 3 else 7)): put(b, pizz(root + 12 + st, .42), at + k * beat, -.1, .62)
            if i % 4 == 3: [put(b, pizz(ch[3] + 12 - q, .2), at + (3 + q / 3) * beat, .2, .3) for q in range(3)]
            for k in range(8): put(drums, filt(hat(), 'lowpass', 9000), at + (k + (.16 if k % 2 else 0)) * beat / 2, .3, .5 if k % 2 else .26)
            for k in (1, 3): put(drums, click(), at + k * beat, -.2, .2)
        elif mood == 'wonder':                                           # a music box over slow strings: night, awe, something that matters
            put(b, pad([c - 12 for c in ch], bar, 900), at, g=.34); put(b, bass(root + 24, bar * .9), at, g=.16)
            for k, n_ in enumerate((0, 2, 3, 2, 1, 2, 3, 1)): put(b, box(ch[n_] + 12), at + k * beat / 2, .4 * (-1) ** k, .30 if k % 4 == 0 else .2)
        else:
            lift = min(1, .45 + i * bar / dur)
            put(b, pad(ch, bar, 500 + 1500 * lift), at, g=.3 * lift + .06); put(b, bass(root + 12, bar * .9), at, g=.4)
            put(drums, hit(1.1), at, g=.5)
            for k in (1.5, 2, 3, 3.5): put(drums, K, at + k * beat, .3, .4 * lift)
        i += 1
    if mood == 'chill':
        crackle = rng.standard_normal(n) * (rng.random(n) > .9996) * .5 + rng.standard_normal(n) * .0035
        b += filt(crackle, 'highpass', 900)[:, None]
    out = (b + drums)[:int(dur * SR)]
    return out / (np.sqrt((out ** 2).mean()) + 1e-9) * .1


# ---------------------------------------------------------------- mix
def bed(moods, dur):
    """one mood, or [(start, mood), ...] that change with the story"""
    if isinstance(moods, str): return music(moods, dur) if moods != 'none' else np.zeros((int(dur * SR), 2))
    out = np.zeros((int(dur * SR), 2)); f = int(.35 * SR)
    for (a, m), (e, _) in zip(moods, moods[1:] + [(dur, None)]):
        i, j = int(a * SR), int(e * SR)
        if m == 'none' or j <= i: continue
        x = music(m, e - a)[:j - i]; k = min(f, len(x) // 2)
        if i: x[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
        if e < dur: x[-k:] *= np.linspace(1, 0, k)[:, None]
        out[i:i + len(x)] += x
    return out


def mix(voice24, dur, mood, events, music_db=-15.0, fx_db=0.0):
    """voice24: mono at 24 kHz, already laid out on the timeline. Returns stereo at 44.1 kHz."""
    n = int(round(dur * SR)); v = np.zeros(n)
    x = resample_poly(voice24, 147, 80)[:n]; v[:len(x)] = x
    talk = np.abs(v).max() > .01
    if talk:
        v = filt(v, 'highpass', 85)
        e = np.sqrt(sosfilt(butter(1, 9, 'lowpass', fs=SR, output='sos'), v ** 2).clip(1e-9))
        thr = np.percentile(e[e > .01], 60) if (e > .01).any() else .1
        v = v * np.where(e > thr, (e / thr) ** -.4, 1.0)            # gentle levelling
        v = v / np.sqrt((v[e > .01] ** 2).mean()) * .15
        duck = np.clip(e / (thr * .5), 0, 1)
        duck = sosfilt(butter(1, 3, 'lowpass', fs=SR, output='sos'), duck)
    else:
        duck = np.zeros(n)
    out = np.repeat(v[:, None], 2, 1)
    if mood and mood != 'none':
        m = bed(mood, dur); g = 10 ** ((music_db if talk else -3) / 20) * 1.5
        k = int(.12 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
        out[:len(m)] += m * g * (1 - .5 * duck[:len(m), None])
    last = {}
    for ev in events:
        name = ev['n']
        if name not in FX: raise SystemExit(f'unknown sound "{name}"; have: {", ".join(FX)}')
        times = [ev['t']]
        if name == 'tick' and ev.get('d', 0) > .35: times = [ev['t'] + ev['d'] * (i / 11) ** 1.6 for i in range(12)]
        if name in EARLY: times = [ev['t'] - EARLY[name]]
        if ev['t'] - last.get(name, -9) < (.3 if name in ('whoosh', 'hit', 'boom') else .06): continue
        last[name] = ev['t']
        for at in times: put(out, FX[name](), max(0, at), g=LEVEL[name] * .42 * 10 ** (fx_db / 20))
    return out[:n]
