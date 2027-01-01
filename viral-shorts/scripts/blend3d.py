"""blend3d.py - the bridge between short.py and Blender: what has to be drawn again, quick previews here, and the package for the person's computer."""
import ast, hashlib, json, os, re, shutil, subprocess, sys, time, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = ['kit3d.py', 'sets3d.py', 'props3d.py', 'host3d.py', 'wardrobe3d.py', 'stage3d.py', 'geo3d.py']
FONTS = dict(head='LilitaOne-Regular.ttf', tall='Anton-Regular.ttf', serif='InstrumentSerif-Regular.ttf')
OUT = Path(os.environ.get('SHORTS_OUTPUTS', '/mnt/user-data/outputs')) / '_blender'
PC = os.environ.get('SHORTS_PC', r'C:\Users\menah\Videos\Snackumentary')              # the folder on the person's computer that is connected to the chat


def die(m): sys.exit('STOP: ' + m)
def sha(*x): return hashlib.sha1(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()[:12]
def is3d(d): return (d / 'scenes.py').exists()


def python():
    """the Python that has Blender inside"""
    own = Path(os.environ.get('VIRAL_SHORTS_CACHE', Path.home() / '.cache' / 'viral-shorts')) / 'bpy' / 'bin' / 'python'
    if own.exists(): return str(own)
    if subprocess.run([sys.executable, '-c', 'import importlib.util,sys; sys.exit(importlib.util.find_spec("bpy") is None)']).returncode: die(f'Blender is not installed here; run: bash {HERE}/setup.sh')
    return sys.executable


def sources(d):
    """the code of every scene, and everything they share"""
    src = (d / 'scenes.py').read_text(); per, common = {}, []
    try: tree = ast.parse(src)
    except SyntaxError as e: die(f'scenes.py line {e.lineno}: {e.msg}: {(e.text or "").strip()[:120]}')
    for n in tree.body:
        ids = [q.args[0].value for q in getattr(n, 'decorator_list', []) if isinstance(q, ast.Call) and getattr(q.func, 'id', '') == 'scene' and q.args]
        seg = ast.get_source_segment(src, n)
        if ids: [per.__setitem__(i, seg) for i in ids]
        else: common.append(seg)
    return per, common


def keys(d, sp, tl):
    """a name for every 3D scene that changes when its picture would change"""
    per, common = sources(d); kit = sha(*[(HERE / f).read_text() for f in KIT]); files = [(f.name, f.stat().st_size, hashlib.sha1(f.read_bytes()).hexdigest()[:8]) for f in sorted((d / 'assets').glob('*')) if f.is_file() and f.suffix in ('.json', '.png', '.jpg', '.glb')]; out = {}
    for s, n in zip(tl['scenes'], tl['scenes'][1:] + [{}]):
        if s['id'] in per: words = [[w['w'], w['em'], round(w['s'] - s['start'], 3), round(w['e'] - s['start'], 3)] for w in s['words']]; out[s['id']] = sha(kit, common, per[s['id']], files, sp.get('view'), round(s['end'] - s['start'], 3), words, s.get('vis'), s.get('cut'), n.get('cut'))
        elif not s.get('clip') and f'id="{s["id"]}"' not in ((d / 'scenes.html').read_text() if (d / 'scenes.html').exists() else ''): die(f'scenes.py has no @scene("{s["id"]}")')
    return out


def job(d, sp, tls, scenes, **kw): return dict(dir=str(d), timelines=tls, scenes=scenes, view=sp.get('view', {}), fonts={k: str(HERE.parent / 'assets' / 'fonts' / v) for k, v in FONTS.items()}, **kw)


def run(d, j, label=''):
    """Blender in this machine"""
    b = d / 'build' / '3d'; b.mkdir(parents=True, exist_ok=True); f = b / 'job.json'; j['status'] = str(b / 'status.json'); f.write_text(json.dumps(j)); p = subprocess.Popen([python(), str(HERE / 'stage3d.py'), str(f)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); t0 = last = time.time()
    import threading; err = []; th = threading.Thread(target=lambda: err.append(p.stderr.read())); th.start()
    while p.poll() is None:
        time.sleep(.3)
        if time.time() - last > 25:
            last = time.time()
            try: s = json.loads((b / 'status.json').read_text()); left = (last - t0) / max(1, s['done']) * (s['total'] - s['done']); print(f'  {label} {s["done"]}/{s["total"]} pictures, about {left / 60:.0f} min left', flush=True)
            except (OSError, ValueError, KeyError): pass
    th.join()
    if p.returncode: die((re.search(r'STOP: (.*)', err[0], re.S) or [0, err[0][-1500:]])[1].strip())


def keep(d, ks, data):
    """sounds and notes of every scene, stored under its key"""
    for i, v in data.items(): (d / 'build' / '3d' / f'{i}-{ks[i]}.json').write_text(json.dumps(v))


def info(d, sp, tag_tl, ks):
    """events and notes of all 3D scenes; scenes that were never built are built once without rendering"""
    miss = [(k, s['id']) for k, (tl, q) in enumerate(zip(tag_tl, ks)) for s in tl['scenes'] if s['id'] in q and not (d / 'build' / '3d' / f'{s["id"]}-{q[s["id"]]}.json').exists()]; seen = {}
    [seen.setdefault((i, ks[k][i]), k) for k, i in miss]
    if seen: run(d, job(d, sp, tag_tl, [dict(id=i, tl=k, out='x', frames=[]) for (i, _), k in seen.items()], w=360, h=640, engine='cycles', samples=1, dry=True, events='build/3d/events.json')); keep(d, {i: q for (i, q) in seen}, json.loads((d / 'build' / '3d' / 'events.json').read_text()))
    return [{i: json.loads((d / 'build' / '3d' / f'{i}-{q[i]}.json').read_text()) for i in q} for q in ks]


def previews(d, sp, tls, ks, want):
    """small pictures of the asked frames: want = [(version, scene id, [frame, ...])]"""
    todo = []
    for k, i, fr in want:
        out = d / 'build' / '3d' / 'pic' / f'{i}-{ks[k][i]}'; miss = [f for f in sorted(set(fr)) if not (out / f'{f + 1:05d}.jpg').exists()]
        if miss: todo.append(dict(id=i, tl=k, out=str(out.relative_to(d)), frames=miss))
    if todo:
        n = sum(len(t['frames']) for t in todo); print(f'Blender draws {n} preview pictures ...', flush=True); run(d, job(d, sp, tls, todo, w=360, h=640, engine=os.environ.get('SHORTS_PREVIEW', 'cycles'), samples=6, blur=False, events='build/3d/events.json'), 'preview:'); [keep(d, {t['id']: ks[t['tl']][t['id']]}, {i: v for i, v in json.loads((d / 'build' / '3d' / 'events.json').read_text()).items() if i == t['id']}) for t in todo]


def motion(d, sp, tls, ks, only=(), rate=5, w=150):
    """the acting at a glance: small rough pictures, five a second, one sheet for every 65"""
    from PIL import Image, ImageDraw
    sc, order, seen = [], [], set(); h = w * 16 // 9
    for k, (tl, q) in enumerate(zip(tls, ks)):
        for s in tl['scenes']:
            if s['id'] in seen or s['id'] not in q or only and s['id'] not in only: continue
            seen.add(s['id']); n = round((s['end'] - s['start']) * tl['fps']); fr = [f for f in range(0, n, tl['fps'] // rate)]; sc.append(dict(id=s['id'], tl=k, out=f'build/3d/motion/{s["id"]}', frames=fr)); order += [(s['id'], f, f / tl['fps']) for f in fr]
    if not order: die('no such 3D scene')
    shutil.rmtree(d / 'build' / '3d' / 'motion', ignore_errors=True); print(f'{len(order)} rough pictures ...', flush=True); run(d, job(d, sp, tls, sc, w=w, h=h, engine='cycles', samples=3, blur=False), 'motion:'); [f.unlink() for f in (d / 'out').glob('motion*.jpg')]; (d / 'out').mkdir(exist_ok=True)
    for p in range(0, len(order), 65):
        part = order[p:p + 65]; S = Image.new('RGB', (13 * w, -(-len(part) // 13) * h)); D = ImageDraw.Draw(S)
        for j, (i, f, t) in enumerate(part): S.paste(Image.open(d / 'build' / '3d' / 'motion' / i / f'{f + 1:05d}.jpg'), (j % 13 * w, j // 13 * h)); D.text((j % 13 * w + 4, j // 13 * h + 2), f'{i} {t:.1f}', fill='white')
        o = d / 'out' / f'motion-{p // 65 + 1}.jpg'; S.save(o, quality=88); print(o)


def attach(d, tl, ks, still=False):
    """put the 3D pictures behind the captions"""
    for s in tl['scenes']:
        if s['id'] not in ks: continue
        s['is3d'] = True; n = f'{s["id"]}-{ks[s["id"]]}'
        if still: p = d / 'build' / '3d' / 'pic' / n; have = sorted(int(f.stem) for f in p.glob('*.jpg')); have and s.update(clip='3d', clipDir=str(p.relative_to(d)), still=have, frames=9999)
        else: s.update(clip=f'build/3d/{n}.mp4', **{'from': 0}); [s.pop(k, None) for k in ('to', 'fit', 'focus', 'zoom')]


def missing(d, tls, ks):
    out = {}
    for k, (tl, q) in enumerate(zip(tls, ks)):
        for s in tl['scenes']:
            if s['id'] in q and not (d / 'build' / '3d' / f'{s["id"]}-{q[s["id"]]}.mp4').exists(): out.setdefault((s['id'], q[s['id']]), (k, round((s['end'] - s['start']) * tl['fps'])))
    return out


def pack(d, sp, tls, ks, pick=''):
    """everything Blender on the person's computer needs, in one file"""
    m = missing(d, tls, ks)
    if not m: print('Nothing to render: every 3D scene is ready. Go on with: short.py render ' + str(d)); return
    sc = [dict(id=i, tl=k, out=f'out/{i}-{q}.mp4') for (i, q), (k, _) in m.items()]; j = job(d, sp, tls, sc, w=1080, h=1920, engine='eevee', samples=int(sp.get('samples', 32)), blur=True, rays=True, gpu=True, status='status.json', blend=True); j['dir'] = ''; j['fonts'] = {k: 'kit/' + v for k, v in FONTS.items()}; OUT.mkdir(parents=True, exist_ok=True); name = re.sub(r'[^\w-]+', '-', d.name); z = OUT / f'{name}.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
        f.writestr('job.json', json.dumps(j)); f.write(HERE / 'start3d.py', 'start.py'); f.write(d / 'scenes.py', 'scenes.py'); [f.write(HERE / k, 'kit/' + k) for k in KIT]; [f.write(HERE.parent / 'assets' / 'fonts' / v, 'kit/' + v) for v in FONTS.values()]; [f.write(a, 'assets/' + a.name) for a in (d / 'assets').glob('*') if a.is_file()]
    n = sum(v for _, v in m.values()); w = PC + r'\_blender'; print(f"""{z}  ({z.stat().st_size / 1e3:.0f} kB, {len(m)} scenes, {n} pictures: about {n * 1.1 / 60:.0f} minutes on an RTX 3050)

How it goes on (references/computer.md explains each step):
1  device_commit_files   {json.dumps(dict(files=[dict(stagedPath=str(z), devicePath=f'{w}\\{name}.zip')], force=True))}
2  execute_blender_code  import zipfile; z = r"{w}\\{name}.zip"; exec(zipfile.ZipFile(z).read("start.py"))
3  execute_blender_code  import json; result = json.load(open(r"{w}\\{name}\\status.json"))          again every few minutes, until state is done
4  device_stage_files    {json.dumps(dict(paths=[f'{w}\\{name}\\out\\{i}-{q}.mp4' for i, q in m]))}
5  short.py render {d}{pick and ' ' + pick} --from /mnt/user-data/uploads/{PC.replace(chr(92), '/').rstrip('/').split('/')[-1]}/_blender/{name}/out""")


def take(d, folder, tls, ks):
    """bring in the clips that came back"""
    f = Path(folder); b = d / 'build' / '3d'; b.mkdir(parents=True, exist_ok=True); got = [shutil.copy(p, b / p.name) for p in sorted({*f.glob('*.mp4'), *f.glob('out/*.mp4')}) if not p.name.endswith('.part.mp4')]; m = missing(d, tls, ks); print(f'{len(got)} clips taken' + (f'; still missing: {", ".join(i for i, _ in m)}' if m else ''))


def here(d, sp, tls, ks):
    """the slow way, without the person's computer: smaller pictures, 15 a second"""
    m = missing(d, tls, ks)
    if m: n = sum(v for _, v in m.values()) // 2; print(f'Rendering {n} pictures in this machine, about {n * 7 / 60:.0f} minutes', flush=True); run(d, job(d, sp, tls, [dict(id=i, tl=k, out=f'build/3d/{i}-{q}.mp4') for (i, q), (k, _) in m.items()], w=576, h=1024, engine='cycles', samples=4, step=2, blur=False), 'render:')
