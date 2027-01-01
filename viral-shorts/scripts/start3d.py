"""start3d.py - runs inside the Blender that is open on the person's computer: unpacks the job next to its zip and starts a second, hidden Blender that renders it.
Whatever is open in the first Blender stays untouched. Expects `z`, the path of the zip. Leaves `result`."""
import bpy, json, os, shutil, subprocess, time, zipfile
d = os.path.splitext(z)[0]; root = os.path.dirname(z); mark = os.path.join(root, 'made-by-viral-shorts.txt')
open(mark, 'w').write('Work files of the viral-shorts skill: scenes, renders and .blend files. Folders older than 21 days are removed by the skill.\n')
for n in os.listdir(root):                                               # only this skill's own old jobs
    p = os.path.join(root, n)
    if os.path.isfile(os.path.join(p, 'job.json')) and time.time() - os.path.getmtime(os.path.join(p, 'job.json')) > 21 * 86400: shutil.rmtree(p, ignore_errors=True); os.path.exists(p + '.zip') and os.remove(p + '.zip')
os.makedirs(d, exist_ok=True); zipfile.ZipFile(z).extractall(d); st = os.path.join(d, 'status.json'); os.path.exists(st) and os.remove(st)
kw = dict(creationflags=0x08000000 | 0x00004000) if os.name == 'nt' else {}   # no window, and the person's own programs come first
p = subprocess.Popen([bpy.app.binary_path, '-b', '--factory-startup', '-P', os.path.join(d, 'kit', 'stage3d.py'), '--', os.path.join(d, 'job.json')], cwd=d, stdout=open(os.path.join(d, 'log.txt'), 'w'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kw)
result = dict(started=p.pid, folder=d, blender=bpy.app.version_string, scenes=len(json.load(open(os.path.join(d, 'job.json')))['scenes']))
