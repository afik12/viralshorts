#!/usr/bin/env python3
"""footage.py - turn the person's own English clip into scenes: speech to text, pauses and fillers cut out.

  footage.py CLIP DIR [--from S] [--to S] [--gap 0.38]    a short clip, or one part of a long one
  footage.py CLIP DIR --list                              only the transcript with times, to choose moments from a long video

Writes DIR/takes.json (every phrase with its times) and, if DIR has none yet, a script.json that keeps all of them in order.
Then drop, reorder or trim scenes in script.json. Each scene keeps its own words, so captions stay in sync.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from short import CACHE, die, sha

SR = 16000
FILLER = {'um', 'uh', 'uhm', 'umm', 'erm', 'hmm', 'mm', 'mhm'}


def sound(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def transcribe(wav):
    m = CACHE / 'stt'
    if not m.exists(): die(f'speech to text is not installed; run: bash {Path(__file__).parent}/setup.sh --footage')
    import sherpa_onnx
    pick = lambda k: str(next(m.glob(f'{k}*.onnx')))
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=pick('encoder'), decoder=pick('decoder'), joiner=pick('joiner'), tokens=str(m / 'tokens.txt'), num_threads=2, model_type='nemo_transducer')
    # cut into pieces of at most 40 s, at the quietest moment near the limit
    hop = SR // 50; rms = np.sqrt(np.convolve(wav ** 2, np.ones(hop * 5) / (hop * 5), 'same')[::hop] + 1e-12); words, a = [], 0
    while a < len(wav):
        b = min(len(wav), a + 40 * SR)
        if b < len(wav): lo, hi = (b - 12 * SR) // hop, b // hop; b = (lo + int(np.argmin(rms[lo:hi]))) * hop
        s = rec.create_stream(); s.accept_waveform(SR, wav[a:b]); rec.decode_stream(s); r = s.result; cur = None
        for tok, t in zip(r.tokens, r.timestamps):
            t = a / SR + t
            if tok[:1] in ' ▁' or cur is None:
                cur = dict(w=tok.lstrip(' ▁'), s=t, e=t + .08); words.append(cur)
            else:
                cur['w'] += tok
                if re.search(r'\w', tok): cur['e'] = t + .08      # the full stop is reported late, near the next word
        a = b
    words = [w for w in words if w['w'].strip()]
    # the model gives starts; end each word where the sound drops, or where the next one begins
    floor = np.percentile(rms, 12) * 2.2 + 1e-4
    for i, w in enumerate(words):
        lim = words[i + 1]['s'] if i + 1 < len(words) else len(wav) / SR; k = int(w['e'] * 50)
        while k < len(rms) and k / 50 < min(lim, w['e'] + .7) and rms[k] > floor: k += 1
        w['e'] = round(min(max(k / 50, w['s'] + .08), lim), 3); w['s'] = round(w['s'], 3)
    return words


def words_of(path):
    """Transcript of a file, kept, so a long video is only listened to once."""
    f = CACHE / 'words' / (sha(str(Path(path).stat().st_size), Path(path).name) + '.json')
    if f.exists(): return json.loads(f.read_text())
    wav = sound(path)
    if not len(wav): return dict(words=[], end=0)
    out = dict(words=transcribe(wav), end=len(wav) / SR); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(out)); return out


def lines(words, most=16):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        if re.search(r'[.!?]$', w['w']) or len(cur) >= most or i + 1 < len(words) and words[i + 1]['s'] - w['e'] > .9: out.append(cur); cur = []
    return out + ([cur] if cur else [])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('clip'); a.add_argument('dir')
    a.add_argument('--gap', type=float, default=.38); a.add_argument('--from', dest='lo', type=float, default=0); a.add_argument('--to', dest='hi', type=float, default=1e9); a.add_argument('--list', action='store_true'); x = a.parse_args()
    src, d = Path(x.clip).resolve(), Path(x.dir).resolve()
    if not src.exists(): die(f'no file {src}')
    got = words_of(src)
    if not got['words']: die('no speech found in this clip; use it as a silent picture: a scene with "say" and "clip"')
    if x.list:
        for l in lines(got['words']): print(f"{int(l[0]['s'] // 60):02}:{l[0]['s'] % 60:04.1f}  ({l[0]['s']:.1f}-{l[-1]['e']:.1f})  {' '.join(w['w'] for w in l)}")
        print(f"\n{got['end'] / 60:.1f} minutes. Pick moments that make sense on their own, then: footage.py CLIP DIR --from S --to S"); return
    (d / 'assets').mkdir(parents=True, exist_ok=True); dst = d / 'assets' / ('clip' + src.suffix.lower())
    if not dst.exists(): shutil.copy(src, dst)
    words = [w for w in got['words'] if x.lo - .05 <= w['s'] and w['e'] <= x.hi + .05]; end = min(got['end'], x.hi)
    if not words: die('nobody speaks in that part')
    takes, cur = [], []; clean = [w for w in words if re.sub(r'\W', '', w['w'].lower()) not in FILLER]; cut = [w for w in words if w not in clean]
    for w in clean:
        if cur and (w['s'] - cur[-1]['e'] > x.gap or any(cur[-1]['e'] <= f['s'] < w['s'] for f in cut)): takes.append(cur); cur = []
        cur.append(w)
    if cur: takes.append(cur)
    out = []
    for i, t in enumerate(takes):
        lo = max(takes[i - 1][-1]['e'] if i else 0, t[0]['s'] - .07); hi = min(takes[i + 1][0]['s'] if i + 1 < len(takes) else got['end'], t[-1]['e'] + .1)
        out.append(dict(id=f't{i + 1}', clip=f'assets/{dst.name}', **{'from': round(lo, 3), 'to': round(hi, 3)}, words=[dict(w=w['w'], s=round(w['s'] - lo, 3), e=round(w['e'] - lo, 3)) for w in t]))
    (d / 'takes.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    if not (d / 'script.json').exists():
        sc = [dict(o, **({'cut': 'punch'} if i == 0 else {}), **({'zoom': 1.14} if i % 2 else {})) for i, o in enumerate(out)]
        (d / 'script.json').write_text(json.dumps(dict(look='ink', music='none', captions=dict(style='pop'), scenes=sc), indent=1, ensure_ascii=False)); (d / 'scenes.html').touch()
    for o in out: print(f"{o['id']:<4} {o['from']:7.2f}-{o['to']:7.2f}  {' '.join(w['w'] for w in o['words'])}")
    print(f"\n{end - x.lo:.1f} s of footage -> {sum(o['to'] - o['from'] for o in out):.1f} s without pauses, {len(out)} pieces")


if __name__ == '__main__':
    main()
