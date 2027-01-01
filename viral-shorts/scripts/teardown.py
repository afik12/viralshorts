#!/usr/bin/env python3
"""teardown.py - look inside a short video that worked (or flopped): opening frames, shots, pace, words.

  teardown.py CLIP DIR      prints the measurements, writes DIR/teardown.jpg (the opening second by second, then one frame per shot)

For learning how a video is built. Its footage, music and wording stay with whoever made it.
"""
import json, re, subprocess, sys
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from short import CACHE, HERE, die


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    from PIL import Image, ImageDraw, ImageFont
    src, d = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); d.mkdir(parents=True, exist_ok=True)
    if not src.exists(): die(f'no file {src}')
    p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height', '-of', 'json', str(src)], capture_output=True, text=True).stdout)
    v = next((s for s in p.get('streams', []) if s.get('codec_type') == 'video'), None)
    if not v: die('this file has no picture')
    dur = float(p['format']['duration'])
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', str(src), '-t', '180', '-vf', "scale=192:-2,select='gt(scene,0.22)',metadata=print:file=-", '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
    cuts = [0.0]
    for t in map(float, re.findall(r'pts_time:([\d.]+)', r)):
        if t - cuts[-1] > .25: cuts.append(t)
    shots = [b - a for a, b in zip(cuts, cuts[1:] + [min(dur, 180)])]
    print(f"{v['width']}x{v['height']}, {dur:.1f} s, {len(shots)} shots: one every {min(dur, 180) / len(shots):.1f} s, longest {max(shots):.1f} s (at {cuts[shots.index(max(shots))]:.1f} s), {sum(1 for c in cuts if 0 < c <= 3)} cuts in the first 3 s")
    print('cuts at: ' + ' '.join(f'{c:.1f}' for c in cuts[1:40]))
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', str(src), '-af', 'silencedetect=n=-38dB:d=0.35', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    if 'Audio:' in r:
        gaps = re.findall(r'silence_start: (-?[\d.]+)', r); print(f'sound: {len(gaps)} silent gaps' + (f', first at {float(gaps[0]):.1f} s' if gaps else ', it never drops'))
    if (CACHE / 'stt').exists():
        from footage import lines, words_of
        w = words_of(src)['words']
        if w:
            print(f"speech: first word at {w[0]['s']:.1f} s, {len(w)} words, {len(w) / max(1, w[-1]['e'] - w[0]['s']) * 60:.0f} a minute")
            for l in lines(w): print(f"  {l[0]['s']:5.1f}  {' '.join(x['w'] for x in l)}")
        else: print('speech: none heard')
    else: print(f'speech: not read; run bash {HERE}/setup.sh --footage first if it talks')
    at = [t for t in (0, .4, .8, 1.3, 2, 3) if t < dur] + [c + min(.3, s / 2) for c, s in zip(cuts, shots) if c > 3][:18]
    tw = 300; th = min(560, round(tw * v['height'] / v['width'])); cols = 6; rows = -(-len(at) // cols); sheet = Image.new('RGB', (cols * (tw + 10) + 10, rows * (th + 40) + 10), '#202028'); dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(HERE.parent / 'assets' / 'fonts' / 'Montserrat-VF.ttf'), 20)
    for i, t in enumerate(at):
        j = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t:.2f}', '-i', str(src), '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', '3', '-'], capture_output=True).stdout
        if j: x, y = 10 + i % cols * (tw + 10), 34 + i // cols * (th + 40); sheet.paste(Image.open(BytesIO(j)), (x, y)); dr.text((x, y - 26), f'{t:.1f}s', font=font, fill='#fff')
    sheet.save(d / 'teardown.jpg', quality=88); print(d / 'teardown.jpg')


if __name__ == '__main__':
    main()
