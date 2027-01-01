#!/usr/bin/env python3
"""short.py - script.json + scenes.py (Blender) -> a finished vertical video (1080x1920, voice, captions, music, sounds).

  short.py new    DIR [--flat] [--look ink|paper|...]      starter project to edit (--flat: drawn in scenes.html, without Blender)
  short.py prop   DIR name [name ...] | --find WORD        toys for cutout(), cut from flat drawings, into DIR/assets
  short.py map    DIR FILE place [place ...]               countries and US states (state:Ohio) as one toy map for cutout(), with place=#colour
  short.py icon   DIR name [name ...] | --find WORD        the same drawings as pictures for scenes.html
  short.py voice  DIR                                      speak the script, time every word
  short.py stills DIR [seconds ...] [--only ID ...]        contact sheet + automatic checks (quick preview in Blender, no render)
  short.py motion DIR [--only ID ...]                      the acting at a glance: five rough pictures a second of every 3D scene
  short.py pack   DIR [--pick ID | --all]                  the 3D work as one zip for Blender on the person's computer
  short.py render DIR [--pick ID | --all] [--from FOLDER] [--here]     out/short.mp4, out/cover.jpg, out/short.srt + final checks
                                                           --pick: the opening that won (an id from "hooks"; without it the first one). --all: every version
                                                           --from: where the clips from the computer are. --here: render the 3D in this machine (slow)

A project with scenes.py is 3D: Blender makes the pictures, and scenes.html only holds what floats on top of them (numbers, labels), if anything.
script.json holds "hooks": other versions of the first scene, each with an optional "last" (its own final scene).
stills then also writes out/hooks.jpg, all openings side by side. pack and render make the one you pick, as out/short-<id>.mp4.
Only scenes that changed are made again.
"""
import argparse, ast, base64, hashlib, json, math, multiprocessing as mp, os, re, shutil, subprocess, sys, tarfile, tempfile, time, zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import blend3d as b3
CACHE = Path(os.environ.get('VIRAL_SHORTS_CACHE', Path.home() / '.cache' / 'viral-shorts'))
W, H, FPS, VSR = 1080, 1920, 30, 24000
LANG = dict(a='en-us', b='en-gb', e='es', f='fr-fr', h='hi', i='it', p='pt-br')


def die(msg):
    sys.exit('STOP: ' + msg)


def sha(*x):
    return hashlib.sha1(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()[:16]


def load(d):
    f = d / 'script.json'
    if not f.exists(): die(f'no {f}; start with: short.py new {d}')
    try: sp = json.loads(f.read_text())
    except json.JSONDecodeError as e: die(f'script.json is not valid JSON: {e}')
    ids = [s.get('id', '') for s in sp['scenes'] + sp.get('hooks', []) + [h['last'] for h in sp.get('hooks', []) if 'last' in h]]
    for i in ids:
        if not re.fullmatch(r'[A-Za-z][\w-]*', i) or ids.count(i) > 1 or i in ('stage', 'world', 'cap', 'flash', 'guides'):
            die(f'scene id "{i}" must be unique, start with a letter and use only letters, digits, - and _')
    return sp


# ------------------------------------------------------------------ voice
def tokens(say):
    """Words to show and to speak. [show|speak] says one thing and shows another; *word* marks emphasis."""
    out, em = [], False
    for m in re.finditer(r'(\*?)\[([^\]|]+)\|([^\]]+)\](\*?)([.,!?;:…]*)(\*?)|(\S+)', say):
        if m[2]:
            parts = m[2].split(); e = em or bool(m[1])
            em = (em or bool(m[1])) and not (m[4] or m[6])
            out.append(dict(w=' '.join(parts) + m[5], say=m[3] + m[5], em=e)); continue
        x = m[7]
        if x.startswith('*'): em = True
        e = em
        if x.count('*') and re.search(r'\*[.,!?;:…]*$', x): em = False
        x = x.replace('*', '')
        if not re.search(r'\w', x):
            if out and x: out[-1]['say'] += ' ' + x
            continue
        out.append(dict(w=x, say=x, em=e))
    return out


_k = None
def kokoro():
    global _k
    if _k is None:
        f = CACHE / 'kokoro-timed.onnx'
        if not f.exists(): die(f'the voice is not installed; run: bash {HERE}/setup.sh')
        import logging; logging.disable(logging.WARNING)
        from kokoro_onnx import Kokoro
        _k = Kokoro(str(f), str(CACHE / 'voices-v1.0.bin'))
    return _k


SKIP = set('ˈˌː .,!?;:—…"“”‘’\'()-')
VOWEL = set('aeiouɑɒɔəɚɛɜɝɪʊʌæɐᵻɵøyɨ')


def align(k, toks, timing, lang):
    """Match the model's own phoneme times to the written words (they are phonemised differently in a sentence)."""
    ref = [(c, i) for i, t in enumerate(toks) for c in k.tokenizer.phonemize(t['say'], lang) if c not in SKIP and not c.isspace()]
    hyp = [(x.phoneme, x.start, x.end) for x in timing if x.phoneme not in SKIP and x.phoneme.strip()]
    n, m = len(ref), len(hyp); D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    cost = lambda a, b: 0 if a == b else (.6 if a in VOWEL and b in VOWEL else 1.2)
    for i in range(1, n + 1):
        a, row, up = ref[i - 1][0], D[i], D[i - 1]
        for j in range(1, m + 1): row[j] = min(up[j - 1] + cost(a, hyp[j - 1][0]), up[j] + 1, row[j - 1] + 1)
    span = [None] * len(toks); i, j = n, m
    while i and j:
        if abs(D[i][j] - D[i - 1][j - 1] - cost(ref[i - 1][0], hyp[j - 1][0])) < 1e-9:
            w = ref[i - 1][1]; s, e = hyp[j - 1][1:]
            span[w] = (min(s, span[w][0]), max(e, span[w][1])) if span[w] else (s, e); i -= 1; j -= 1
        elif abs(D[i][j] - D[i - 1][j] - 1) < 1e-9: i -= 1
        else: j -= 1
    for w in range(len(span)):
        if span[w] is None:
            a = span[w - 1][1] if w and span[w - 1] else 0.0
            b = next((x[0] for x in span[w + 1:] if x), a + .2)
            span[w] = (a, max(b, a + .05))
    return [[s, min(e, span[w + 1][0]) if w + 1 < len(span) and span[w + 1][0] > s else e] for w, (s, e) in enumerate(span)]


def speak(toks, voice, speed):
    lang = LANG.get(voice[0], 'en-us'); text = ' '.join(t['say'] for t in toks)
    f = CACHE / 'lines' / (sha(text, voice, speed, [t['say'] for t in toks], 3) + '.npz')
    if not f.exists():
        k = kokoro(); names = voice.split('+'); have = set(k.get_voices())
        for v in names:
            if v not in have: die(f'no voice "{v}"; have: {", ".join(sorted(have))}')
        style = sum(k.get_voice_style(v) for v in names) / len(names)
        a, _, tm = k.create_timed(text, voice=style, speed=speed, lang=lang, sentence_pause=.16, clause_pause=.05)
        f.parent.mkdir(parents=True, exist_ok=True); ph = [(x.phoneme, x.start, x.end) for x in tm if x.phoneme not in SKIP and x.phoneme.strip()]; np.savez(f, a=a.astype(np.float32), t=np.array(align(k, toks, tm, lang)), p=np.array([x[0] for x in ph]), q=np.array([x[1:] for x in ph], float).reshape(-1, 2))
    z = np.load(f); return z['a'], z['t'].tolist(), [[str(p), round(float(x), 3), round(float(y), 3)] for p, (x, y) in zip(z['p'], z['q'])]


def clip_audio(path, a, d):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', str(path), '-vn', '-ac', '1', '-ar', str(VSR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def versions(sp):
    """The video itself, then one version per alternative hook: its first scene, and its last one if it brings one."""
    out = [('', sp)]
    for h in sp.get('hooks', []):
        first = {k: v for k, v in h.items() if k != 'last'}; body = sp['scenes'][1:]
        out.append(('-' + h['id'], {**sp, 'scenes': [first] + (body[:-1] + [h['last']] if 'last' in h else body)}))
    return out


def few(sp):
    n = len(sp.get('hooks', []))
    if n < 2: print(f'NOTE {n + 1} of 3 openings: write {2 - n} more in "hooks", so there is something to choose from')


def cmd_voice(d):
    base = None
    for tag, sp in versions(load(d)):
        tl = build(d, sp, tag, quiet=bool(tag)); base = base or tl
        if tag:
            own = [s for s in (tl['scenes'][0], tl['scenes'][-1]) if s['id'] not in {x['id'] for x in base['scenes']}]
            print(f"\nversion {tag[1:]}, {tl['total']:.1f} s"); [print(f"{s['start']:6.2f}-{s['end']:5.2f}  {s['id']:<12} {' '.join(w['w'] for w in s['words'])}") for s in own]


def build(d, sp, tag='', quiet=False):
    voice, speed = sp.get('voice', 'am_michael'), float(sp.get('speed', 1.1)); fr, scenes, parts = 0, [], []
    n = len(sp['scenes'])
    for i, sc in enumerate(sp['scenes']):
        at = fr / FPS; lead = 0 if i == 0 else .04; hold = float(sc.get('hold', .3 if i == n - 1 else .1)); words = []; vis = []; own = sc.get('clip') and not sc.get('say')
        if own:
            if 'from' not in sc or 'to' not in sc: die(f'scene "{sc["id"]}": a clip that keeps its own sound needs "from" and "to"')
            length = sc['to'] - sc['from']; a = clip_audio(d / sc['clip'], sc['from'], length); lead = 0; hold = 0
            if len(a) and not sc.get('mute'):
                k = min(len(a) // 2, 240); a[:k] *= np.linspace(0, 1, k); a[-k:] *= np.linspace(1, 0, k); parts.append((at, a))
            words = [dict(w=w['w'], em=w.get('em', False), s=at + w['s'], e=at + w['e']) for w in sc.get('words', [])]
        elif sc.get('say'):
            toks = tokens(sc['say']); a, tm, ph = speak(toks, voice, float(sc.get('speed', speed))); length = len(a) / VSR; parts.append((at + lead, a)); vis = [[p, round(lead + x, 3), round(lead + y, 3)] for p, x, y in ph]
            for t, (s, e) in zip(toks, tm):
                shown = t['w'].split(); step = (e - s) / len(shown)
                for j, w in enumerate(shown): words.append(dict(w=w, em=t['em'], s=at + round(lead + s + j * step, 3), e=at + round(lead + s + (j + 1) * step, 3)))
        else: length = float(sc.get('dur') or die(f'scene "{sc["id"]}" needs "say", "clip" or "dur"'))
        frames = max(int(float(sc.get('dur', 0)) * FPS), math.ceil((lead + length + hold) * FPS))
        out = dict(id=sc['id'], start=at, end=(fr + frames) / FPS, frames=frames, words=words, vis=vis)
        for k in ('cut', 'push', 'captions', 'capY', 'zoom', 'clip', 'from', 'to', 'fit', 'focus', 'speed', 'clock'):
            if k in sc: out[k] = sc[k]
        scenes.append(out); fr += frames
    total = fr / FPS; track = np.zeros(int(total * VSR) + VSR, np.float32)
    for at, a in parts:
        p = int(at * VSR); a = a[:len(track) - p]; track[p:p + len(a)] += a
    b = d / 'build'; b.mkdir(exist_ok=True); np.save(b / f'voice{tag}.npy', track[:int(total * VSR)])
    tl = dict(fps=FPS, total=total, scenes=scenes, captions=sp.get('captions', {}), key=sha(sp['scenes'], voice, speed))
    (b / f'timeline{tag}.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    if not quiet:
        nw = sum(len(s['words']) for s in scenes)
        for s in scenes: print(f"{s['start']:6.2f}-{s['end']:5.2f}  {s['id']:<12} {' '.join(w['w'] for w in s['words'])}")
        print(f'\n{total:.1f} s, {nw} words, {nw / total * 60:.0f} words a minute')
        if nw > 12 and nw / total * 60 < 148: print(f'NOTE that is slow for a short; aim for 155 to 190 words a minute (this voice needs a higher "speed", now {speed})')
        if scenes[0]['words'] and scenes[0]['end'] > 3.6: print(f"NOTE the first scene runs {scenes[0]['end']:.1f} s; a hook should land inside 3 s")
    return tl


def timeline(d, sp, tag=''):
    f = d / 'build' / f'timeline{tag}.json'
    if f.exists():
        tl = json.loads(f.read_text())
        if tl['key'] == sha(sp['scenes'], sp.get('voice', 'am_michael'), float(sp.get('speed', 1.1))): tl['captions'] = sp.get('captions', {}); return tl
    return build(d, sp, tag, quiet=True)


# ------------------------------------------------------------------ page
def clip_frames(d, tl):
    for sc in tl['scenes']:
        if not sc.get('clip') or 'still' in sc: continue
        src = d / sc['clip']
        if not src.exists(): die(f'no clip {src}')
        a = float(sc.get('from', 0)); fit = sc.get('fit', 'cover'); fx = float(sc.get('focus', .5)); length = sc['end'] - sc['start']
        key = sha(str(src), src.stat().st_mtime, a, length, fit, fx); out = d / 'build' / 'clips' / key; sc['clipDir'] = f'build/clips/{key}'
        if not (out / 'done').exists():
            shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
            tr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', str(src)], capture_output=True, text=True).stdout
            hdr = 'zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:p=bt709:r=tv,format=yuv420p,' if re.search('smpte2084|arib', tr) else ''
            vf = f'{hdr}fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)*{fx}:(ih-oh)/2'
            if fit == 'blur': vf = f'{hdr}fps={FPS},split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=9,eq=brightness=-.12,scale={W}:{H}[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)*.42'
            r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{length + .1:.3f}', '-i', str(src), '-an', '-vf', vf, '-q:v', '3', str(out / '%05d.jpg')], capture_output=True, text=True)
            if r.returncode: die(f'cannot read {src}: {r.stderr[-300:]}')
            (out / 'done').touch()
        sc['frames'] = len(list(out.glob('*.jpg')))
        if not sc['frames']: die(f'scene "{sc["id"]}": the clip has no picture at {a} s')


def sections(html):
    found = {m[1]: m[0] for m in re.finditer(r'<section\b[^>]*?\bid="([^"]+)"[^>]*>.*?</section>', html, re.S)}
    rest = re.sub(r'<section\b[^>]*?\bid="([^"]+)"[^>]*>.*?</section>', '', html, flags=re.S)
    return found, rest


def page(d, sp, tl, tag='', ks=None, still=False):
    if ks: b3.attach(d, tl, ks, still)
    clip_frames(d, tl); [s.pop('vis', None) for s in tl['scenes']]; html = (d / 'scenes.html').read_text() if (d / 'scenes.html').exists() else ''
    fd = (HERE.parent / 'assets' / 'fonts').as_uri()
    faces = ''.join(f'@font-face{{font-family:"{n}";src:url("{fd}/{f}");font-weight:{w}}}' for n, f, w in [('Anton', 'Anton-Regular.ttf', '400'), ('Montserrat', 'Montserrat-VF.ttf', '100 900'), ('Instrument Serif', 'InstrumentSerif-Regular.ttf', '400'), ('Lilita One', 'LilitaOne-Regular.ttf', '400')])
    theme = ';'.join(f'{k if k.startswith("--") else "--" + k}:{v}' for k, v in sp.get('theme', {}).items()).replace('"', "'")
    g = '<i style="left:0;right:0;top:0;height:220px"></i><i style="left:0;right:0;top:1560px;bottom:0"></i><i style="right:0;width:130px;top:1010px;height:550px"></i>'
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><base href="{d.as_uri()}/"><style>{faces}{(HERE / "stage.css").read_text()}</style>'
           f'<script>window.TL={json.dumps(tl, ensure_ascii=False).replace("</", "<\\/")}</script><script>{(HERE / "stage.js").read_text()}</script></head>'
           f'<body><div id="stage" data-look="{sp.get("look", "toy" if ks is not None else "ink")}" style="{theme}"><div id="world">{html}</div><div id="flash"></div><div id="cap"></div><div id="guides">{g}</div></div></body></html>')
    f = d / 'build' / f'stage{tag}.html'; f.write_text(doc)
    sec, rest = sections(html); common = sha(rest, theme, sp.get('look'), tl['captions'], (HERE / 'stage.css').read_text(), (HERE / 'stage.js').read_text())
    # a scene is redrawn only if its own words, picture or settings changed; where it sits in the video matters only with "clock": true
    keys = {s['id']: sha(common, sec.get(s['id']), {**s, 'start': s['start'] if s.get('clock') else 0, 'end': 0, 'words': [[w['w'], w['em'], round(w['s'] - s['start'], 3), round(w['e'] - s['start'], 3)] for w in s['words']]}) for s in tl['scenes']}
    for a, b in zip(tl['scenes'], tl['scenes'][1:]):
        if b.get('cut') in ('whip', 'up'): keys[b['id']] = sha(keys[b['id']], keys[a['id']])
    return f, keys


class Stage:
    def __init__(self, f):
        from playwright.sync_api import sync_playwright
        self.p = sync_playwright().start(); args = ['--allow-file-access-from-files', '--force-color-profile=srgb', '--hide-scrollbars', '--font-render-hinting=none', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-default-apps', '--no-first-run', '--proxy-server=direct://', '--host-resolver-rules=MAP * ~NOTFOUND']
        exe = os.environ.get('CHROME') or next((x for x in map(shutil.which, ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser')) if x), None)
        self.b = self.p.chromium.launch(args=args, **({'executable_path': exe} if exe else {})); self.errors = []
        self.pg = self.b.new_page(viewport=dict(width=W, height=H)); self.pg.on('pageerror', lambda e: self.errors.append(str(e)[:300]))
        self.pg.goto(f.as_uri()); self.pg.evaluate('STAGE.init()'); self.c = self.pg.context.new_cdp_session(self.pg)

    def js(self, code):
        r = self.c.send('Runtime.evaluate', dict(expression=code, awaitPromise=True, returnByValue=True))
        if 'exceptionDetails' in r: die('scenes.html: ' + str(r['exceptionDetails'].get('exception', {}).get('description', r['exceptionDetails']))[:500])
        return r['result'].get('value')

    def jpg(self, t, q=92):
        self.js(f'STAGE.seek({t:.5f})')
        return base64.b64decode(self.c.send('Page.captureScreenshot', dict(format='jpeg', quality=q, optimizeForSpeed=True))['data'])

    def close(self):
        self.b.close(); self.p.stop()


# ------------------------------------------------------------------ stills
def sheet(f, pics, cols, tw=360, th=640):
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont
    rows = math.ceil(len(pics) / cols); im = Image.new('RGB', (cols * (tw + 12) + 12, rows * (th + 48) + 12), '#202028'); dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(str(HERE.parent / 'assets' / 'fonts' / 'Montserrat-VF.ttf'), 22)
    for i, (name, jpg) in enumerate(pics):
        x, y = 12 + i % cols * (tw + 12), 44 + i // cols * (th + 48); im.paste(Image.open(BytesIO(jpg)).resize((tw, th), Image.LANCZOS), (x, y)); dr.text((x, y - 32), name, font=font, fill='#fff')
    f.parent.mkdir(exist_ok=True); im.save(f, quality=88); return f


def cmd_stills(d, times, only=()):
    vs = versions(load(d)); tls = [timeline(d, sp, tag) for tag, sp in vs]; pics, hooks, issues, base, plan = [], [], [], set(), []; three = b3.is3d(d); ks = [b3.keys(d, sp, tl) for (_, sp), tl in zip(vs, tls)] if three else [None] * len(vs)
    for (tag, sp), tl in zip(vs, tls):
        new = [s for s in tl['scenes'] if s['id'] not in base and (not only or s['id'] in only)]; base |= {s['id'] for s in tl['scenes']}; h = tl['scenes'][0]
        tail = {a['id']: .28 if three and b.get('cut') in ('whip', 'up', 'zoom') else .1 for a, b in zip(tl['scenes'], tl['scenes'][1:] + [{}])}     # before the camera swings away
        at = times if times and not tag else [0.0] * (h in new) + [t for s in new for t in ([s['start'] + (s['end'] - s['start']) * .45, s['end'] - tail[s['id']]] if s['end'] - s['start'] > 1.6 else [s['end'] - tail[s['id']]])]
        plan.append((new, at, [] if only and h['id'] not in only else [0.0, h['end'] * .5, h['end'] - .1]))
    if three:
        find = lambda tl, t: next((s for s in tl['scenes'] if s['start'] <= t + 1e-6 < s['end']), tl['scenes'][-1]); want = [(k, s['id'], [int((t - s['start']) * FPS + 1e-3)]) for k, (tl, (_, at, hk)) in enumerate(zip(tls, plan)) for t in at + hk for s in [find(tl, t)] if s['id'] in ks[k]]; b3.previews(d, vs[0][1], tls, ks, want); issues += [f'{n}' for q in b3.info(d, vs[0][1], tls, ks) for v in q.values() for n in v['notes']]; import sound; issues += [f'unknown sound "{e["n"]}"; have: {", ".join(sound.FX)}' for q in b3.info(d, vs[0][1], tls, ks) for v in q.values() for e in v['events'] if e['n'] not in sound.FX]
    for (tag, sp), tl, (new, at, hk), k in zip(vs, tls, plan, ks):
        if not new and not hk: continue
        f, _ = page(d, sp, tl, tag, k, still=three); st = Stage(f); seen = {}
        for s in new:
            for q in range(math.ceil(s['start'] * 5), int(s['end'] * 5)):
                st.js(f'STAGE.seek({q / 5})')
                for x in st.js(f'STAGE.check({q / 5})'): seen.setdefault(re.sub(r' @[\d.]+s|\(x .*?\)', '', x), x)
        name = lambda t: next((s['id'] for s in tl['scenes'] if s['start'] <= t < s['end']), ''); hooks += [(f"{'A' if not tag else tl['scenes'][0]['id']}  {t:.1f}s", st.jpg(t)) for t in hk]
        st.js('STAGE.guides(true)'); pics += [(f'{t:.2f}s  {name(t)}', st.jpg(t)) for t in at]
        ids = {s['id'] for s in new}; issues += [*(x for x in st.js('STAGE.problems()') if not tag or any(i in x for i in ids)), *st.errors, *seen.values()]; st.close()
    print(f"{sheet(d / 'out' / 'sheet.jpg', pics, min(6, len(pics)))}  (red zones are covered by the apps' own buttons and text)")
    if len(hooks) > 3: print(f"{sheet(d / 'out' / 'hooks.jpg', hooks, 3)}  (one row per version: judge them against each other)")
    few(load(d))
    print('\n'.join('FIX ' + x for x in dict.fromkeys(issues)) or 'No layout problems found.')


# ------------------------------------------------------------------ render
def film(job):
    f, d, jobs = job; st = Stage(Path(f)); d = Path(d)
    for s, key in jobs:
        out = d / 'build' / 'scenes' / f'{s["id"]}-{key}.mp4'; tmp = out.with_name('tmp-' + out.name)
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(tmp)], stdin=subprocess.PIPE)
        first = round(s['start'] * FPS)
        for k in range(round((s['end'] - s['start']) * FPS)): ff.stdin.write(st.jpg((first + k) / FPS))
        ff.stdin.close()
        if ff.wait(): die(f'encoding scene {s["id"]} failed')
        tmp.rename(out)
    err = st.errors; st.close(); return err


def srt(tl, f):
    ts = lambda t: f'{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02},{int(t % 1 * 1000):03}'; out, buf = [], []
    ws = [w for s in tl['scenes'] for w in s['words']]
    for i, w in enumerate(ws):
        buf.append(w)
        if len(buf) >= 7 or re.search(r'[.!?…]$', w['w']) or i == len(ws) - 1: out.append(f"{len(out) + 1}\n{ts(buf[0]['s'])} --> {ts(buf[-1]['e'])}\n{' '.join(x['w'] for x in buf)}\n"); buf = []
    f.write_text('\n'.join(out))


def picked(d, pick='', every=False):
    vs = versions(load(d)); out = vs if every else [v for v in vs if v[0] == (f'-{pick}' if pick else '')]
    return out or die(f'no opening "{pick}"; have: ' + ', '.join(t[1:] for t, _ in vs if t))


def three_d(d, vs=None):
    vs = vs or versions(load(d)); tls = [timeline(d, sp, tag) for tag, sp in vs]; return vs, tls, [b3.keys(d, sp, tl) for (_, sp), tl in zip(vs, tls)]


def cmd_pack(d, pick, every):
    if not b3.is3d(d): die('this project has no scenes.py, so there is nothing for Blender')
    vs, tls, ks = three_d(d, picked(d, pick, every)); b3.pack(d, vs[0][1], tls, ks, f'--pick {pick}' if pick else '--all' if every else '')


def cmd_motion(d, only):
    vs, tls, ks = three_d(d); b3.motion(d, vs[0][1], tls, ks, only)


def cmd_render(d, pick='', every=False, folder=None, here=False):
    vs, info, ks = picked(d, pick, every), None, None
    if b3.is3d(d):
        vs, tls, ks = three_d(d, vs)
        if folder: b3.take(d, folder, tls, ks)
        if here: b3.here(d, vs[0][1], tls, ks)
        m = b3.missing(d, tls, ks)
        if m: die(f'{len(m)} scenes have no 3D pictures yet: {", ".join(i for i, _ in m)}. Render them on the computer (short.py pack {d}, references/computer.md), or slowly in this machine: short.py render {d} --here')
        info = b3.info(d, vs[0][1], tls, ks)
    for n, (tag, sp) in enumerate(vs): render(d, sp, tag, ks and ks[n], info and info[n])
    few(load(d))


def render(d, sp, tag, ks=None, info=None):
    import soundfile as sf
    sys.path.insert(0, str(HERE)); import sound
    t0 = time.time(); tl = timeline(d, sp, tag); f, keys = page(d, sp, tl, tag, ks); (d / 'build' / 'scenes').mkdir(exist_ok=True); (d / 'out').mkdir(exist_ok=True)
    st = Stage(f); ev = [] if sp.get('sfx') == 'none' else sorted(st.js('STAGE.events()') + [dict(e, t=e['t'] + s['start']) for s in tl['scenes'] for e in (info or {}).get(s['id'], {}).get('events', [])], key=lambda e: e['t']); cover = float(sp.get('cover', min(1.0, tl['scenes'][0]['end'] * .7)))
    (d / 'out' / f'cover{tag}.jpg').write_bytes(st.jpg(cover, 94)); issues = [*st.js('STAGE.problems()'), *st.errors]; st.close()
    todo = sorted([(s, keys[s['id']]) for s in tl['scenes'] if not (d / 'build' / 'scenes' / f"{s['id']}-{keys[s['id']]}.mp4").exists()], key=lambda x: x[0]['start'] - x[0]['end'])
    if todo:
        n = min(len(todo), max(1, min(4, os.cpu_count() or 1))); bins = [[] for _ in range(n)]
        for x in todo: min(bins, key=lambda b: sum(y[0]['end'] - y[0]['start'] for y in b)).append(x)
        with mp.get_context('spawn').Pool(n) as pool:
            for e in pool.map(film, [(str(f), str(d), b) for b in bins]): issues += e
    lst = d / 'build' / 'list.txt'; lst.write_text(''.join(f"file 'scenes/{s['id']}-{keys[s['id']]}.mp4'\n" for s in tl['scenes']))
    music = sp.get('music', 'tense'); m = music if isinstance(music, dict) else dict(mood=music); at = {s['id']: s['start'] for s in tl['scenes']}; turns = sorted((at[k], v) for k, v in m.get('change', {}).items() if k in at); mood = [(0.0, m.get('mood', 'none')), *turns] if turns else m.get('mood', 'none')
    a = sound.mix(np.load(d / 'build' / f'voice{tag}.npy'), tl['total'], mood, ev, float(m.get('db', -15)), float(sp.get('sfx_db', 0)))
    wav = d / 'build' / 'mix.wav'; sf.write(wav, (a / max(1, np.abs(a).max() * 1.02)).astype(np.float32), sound.SR, subtype='FLOAT')
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', str(wav), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); out = d / 'out' / f'short{tag}.mp4'
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample=48000,alimiter=limit=0.79:level=false:attack=2:release=60"
    r = subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', str(out)], capture_output=True, text=True)
    if r.returncode: die('joining failed: ' + r.stderr[-400:])
    srt(tl, d / 'out' / f'short{tag}.srt'); report(d, out, tl, issues, time.time() - t0)


def report(d, out, tl, issues, took):
    p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration,size', '-of', 'json', str(out)], capture_output=True, text=True).stdout)
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', str(out), '-vf', 'scale=270:-2,freezedetect=n=0.0006:d=1.6,blackdetect=d=0.12:pix_th=0.06', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    v = next(s for s in p['streams'] if 'width' in s); dur = float(p['format']['duration'])
    for m in re.finditer(r'freeze_start: ([\d.]+)', r): issues.append(f'nothing moves for 1.6 s or more from {float(m[1]):.1f} s: add a change there')
    for m in re.finditer(r'black_start:([\d.]+)', r): issues.append(f'black picture at {float(m[1]):.1f} s')
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); peak = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)
    if abs(dur - tl['total']) > .12: issues.append(f'the file is {dur:.2f} s but the timeline is {tl["total"]:.2f} s')
    print(f"{out}\n{v['width']}x{v['height']}  {dur:.1f} s  {int(p['format']['size']) / 1e6:.1f} MB  {lufs[-1] if lufs else '?'} LUFS  peak {peak[-1] if peak else '?'} dB  (rendered in {took:.0f} s)")
    print('\n'.join('FIX ' + x for x in dict.fromkeys(issues)) or 'All final checks passed.')


# ------------------------------------------------------------------ drawings
SETS = {'fluent-emoji': 'MIT', 'fluent-emoji-flat': 'MIT', 'noto': 'Apache-2.0', 'lucide': 'ISC', 'ph': 'MIT', 'tabler': 'MIT'}


def icons(s):
    if s not in SETS: die(f'icon set "{s}" is not one of {", ".join(SETS)}')
    f = CACHE / 'icons' / f'{s}.json'
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['npm', 'pack', '--silent', f'@iconify-json/{s}'], cwd=t, check=True, stdout=subprocess.DEVNULL)
            with tarfile.open(next(Path(t).glob('*.tgz'))) as z: f.write_bytes(z.extractfile('package/icons.json').read())
    return json.loads(f.read_text())


def cmd_prop(d, names, find):
    """flat drawings -> outlines that Blender cuts out of thick plastic"""
    import svg3d
    (d / 'assets').mkdir(parents=True, exist_ok=True); j = icons('fluent-emoji-flat'); ic, al = j['icons'], j.get('aliases', {})
    if find:
        for w in find: print(f'{w}: ' + (', '.join(k for k in ic if w.lower() in k and not re.search(r'-(light|dark|medium)', k))[:900] or 'nothing'))
        return
    for n in names:
        i = ic.get(n) or ic.get(al.get(n, {}).get('parent'))
        if not i: die(f'no drawing called "{n}"; try: short.py prop {d} --find {n.split("-")[0]}')
        r = svg3d.convert(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">{i["body"]}</svg>'); (d / 'assets' / f'{n}.json').write_text(json.dumps(r)); print(f"assets/{n}.json   cutout(s, '{n}')   colours: {', '.join(dict.fromkeys(c for c, _ in r['layers']))}")


def cmd_map(d, rest, every):
    import geo3d
    if len(rest) < 2: die('short.py map DIR FILE place [place ...], for example: short.py map DIR border Canada usa')
    (d / 'assets').mkdir(parents=True, exist_ok=True); r = geo3d.build(rest[1:], CACHE, every); (d / 'assets' / f'{rest[0]}.json').write_text(json.dumps(r)); print(f"assets/{rest[0]}.json   m = cutout(s, '{rest[0]}', 4)   m.spot(lon, lat) gives the place of a city   ({r['w']} x {r['h']}, {len(r['layers'])} pieces)")


def cmd_icon(d, names, find):
    (d / 'assets').mkdir(parents=True, exist_ok=True)
    if find:
        ic = icons('fluent-emoji')['icons']
        for w in find: print(f'{w}: ' + (', '.join(k for k in ic if w.lower() in k and not re.search(r'-(light|dark|medium)', k))[:900] or 'nothing'))
        return
    for n in names:
        s, _, k = n.rpartition(':'); s = s or 'fluent-emoji'; j = icons(s)
        if k not in j['icons']: die(f'{s} has no "{k}"; try: short.py icon {d} --find {k.split("-")[0]}')
        i = j['icons'][k]; w, h = i.get('width', j.get('width', 16)), i.get('height', j.get('height', 16))
        (d / 'assets' / f'{k}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 20}" height="{h * 20}">{i["body"].replace("currentColor", "#fff")}</svg>'); print(f'assets/{k}.svg')


def cmd_new(d, look, flat):
    if (d / 'script.json').exists(): die(f'{d} already holds a project')
    d.mkdir(parents=True, exist_ok=True); (d / 'assets').mkdir(exist_ok=True); t = HERE.parent / 'assets' / ('starter-flat' if flat else 'starter')
    for f in t.iterdir(): shutil.copy(f, d / f.name)
    if flat: sp = json.loads((d / 'script.json').read_text()); sp['look'] = look; (d / 'script.json').write_text(json.dumps(sp, indent=2, ensure_ascii=False))
    print(f"{d}/script.json and {d}/{'scenes.html' if flat else 'scenes.py'} are ready to edit")


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('cmd', choices=['new', 'prop', 'map', 'icon', 'voice', 'stills', 'motion', 'pack', 'render']); a.add_argument('dir'); a.add_argument('rest', nargs='*')
    a.add_argument('--look', default='ink'); a.add_argument('--flat', action='store_true'); a.add_argument('--find', nargs='+'); a.add_argument('--only', nargs='+', default=[]); a.add_argument('--from', dest='folder'); a.add_argument('--here', action='store_true'); a.add_argument('--pick', default=''); a.add_argument('--all', dest='every', action='store_true'); x = a.parse_args(); d = Path(x.dir).resolve()
    dict(new=lambda: cmd_new(d, x.look, x.flat), prop=lambda: cmd_prop(d, x.rest, x.find), map=lambda: cmd_map(d, x.rest, x.every), icon=lambda: cmd_icon(d, x.rest, x.find), voice=lambda: cmd_voice(d), stills=lambda: cmd_stills(d, [float(t) for t in x.rest], x.only), motion=lambda: cmd_motion(d, x.only), pack=lambda: cmd_pack(d, x.pick, x.every), render=lambda: cmd_render(d, x.pick, x.every, x.folder, x.here))[x.cmd]()
