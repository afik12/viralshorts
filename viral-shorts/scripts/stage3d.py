"""stage3d.py - builds the scenes of scenes.py in Blender and renders them. short.py calls it; nobody needs to run it by hand.

  python3 stage3d.py JOB.json                                   here, with the bpy module
  blender -b --factory-startup -P stage3d.py -- JOB.json        on the person's computer

A job: dir, timelines, scenes [{id, tl, out, frames}] (no frames = the whole scene as a video, or a list of frame numbers as pictures), w, h, engine, samples, blur, step, view, blend, dry, events, status.
"""
import functools, inspect, json, os, sys, time, traceback
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import numpy as np


def library():
    """names that scenes.py can use without importing anything"""
    import kit3d, sets3d, host3d, props3d, wardrobe3d
    ns = {}

    def either(f):                                                       # props can be called with s= or size=
        q = inspect.signature(f).parameters if inspect.isfunction(f) else ()
        if 's' not in q or 'size' in q: return f
        @functools.wraps(f)
        def g(*a, size=None, **k): return f(*a, **(k if size is None else dict(k, s=size)))
        return g
    for m in (kit3d, sets3d, props3d, host3d, wardrobe3d): ns.update({k: either(v) for k, v in vars(m).items() if not k.startswith('_')})
    return ns


def load(path):
    found, ns = {}, library()
    def scene(name):
        def keep(fn): found[name] = fn; return fn
        return keep
    ns.update(scene=scene, __file__=path); exec(compile(open(path, encoding='utf-8').read(), path, 'exec'), ns); return found


def fresh(job):
    """an empty Blender, with the fonts of the video"""
    import kit3d, host3d
    bpy.ops.wm.read_factory_settings(use_empty=True); kit3d._mats.clear(); host3d._paws.clear(); kit3d.FONT.clear()
    for k, f in job.get('fonts', {}).items():
        f = f if os.path.isabs(f) else os.path.join(job['dir'], f)
        if os.path.exists(f): kit3d.FONT[k] = bpy.data.fonts.load(f)


def settings(sc, job, fps):
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = job['w'], job['h'], 100; r.fps = fps; look = job.get('view', {}); n = job.get('samples', 32); r.use_motion_blur = bool(job.get('blur')); r.motion_blur_shutter = .45
    sc.view_settings.view_transform = look.get('view', 'Khronos PBR Neutral'); sc.view_settings.look = look.get('contrast', 'Medium High Contrast'); sc.view_settings.exposure = look.get('exposure', 0.0)
    if job['engine'] == 'cycles':
        r.engine = 'CYCLES'; c = sc.cycles; c.samples = n; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 3; r.use_persistent_data = True
        try: c.denoising_prefilter, c.denoising_quality = 'FAST', 'BALANCED'
        except TypeError: pass
    else:
        r.engine = 'BLENDER_EEVEE'; e = sc.eevee; e.taa_render_samples = n; e.use_raytracing = bool(job.get('rays', True)); e.motion_blur_steps = 1; e.shadow_ray_count = 1; e.shadow_step_count = 6; e.use_shadow_jitter_viewport = False; e.fast_gi_method = 'GLOBAL_ILLUMINATION'; o = e.ray_tracing_options; o.resolution_scale = '2'; o.trace_max_roughness = .5
        try: e.shadow_pool_size = '1024' if job.get('gpu') else '128'
        except TypeError: pass
    if look.get('bloom', .25):                                           # a soft glow around bright things
        g = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a, b, c = (g.nodes.new(k) for k in ('CompositorNodeRLayers', 'CompositorNodeGlare', 'NodeGroupOutput'))
        for k, v in dict(Type='Bloom', Quality='Medium', Threshold=1.1, Strength=look.get('bloom', .25), Size=.55, Maximum=6.0).items(): b.inputs[k].default_value = v
        g.links.new(a.outputs[0], b.inputs[0]); g.links.new(b.outputs[0], c.inputs[0])
        try: r.compositor_device = 'GPU' if job.get('gpu') else 'CPU'
        except TypeError: pass


def video(r, crf=13):
    i = r.image_settings
    if hasattr(i, 'media_type'): i.media_type = 'VIDEO'
    i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = 'CUSTOM'
    try: f.custom_constant_rate_factor = crf
    except AttributeError: f.constant_rate_factor = 'PERC_LOSSLESS'
    f.ffmpeg_preset = 'REALTIME'; f.gopsize = 15; f.audio_codec = 'NONE'; r.use_file_extension = False


def run(job):
    from kit3d import Stage
    from host3d import Host
    D = job['dir']; at = lambda p: p if os.path.isabs(p) else os.path.join(D, p); tls = job['timelines']; fns = load(at('scenes.py')); told = {}; step = job.get('step', 1); find = lambda j: next(k for k, s in enumerate(tls[j.get('tl', 0)]['scenes']) if s['id'] == j['id'])
    size = lambda j: len(j['frames']) if j.get('frames') is not None else -(-round((lambda s: s['end'] - s['start'])(tls[j.get('tl', 0)]['scenes'][find(j)]) * tls[j.get('tl', 0)]['fps']) // step); t0 = time.time(); done = 0; status = dict(state='running', done=0, total=sum(map(size, job['scenes'])) or 1)
    def report(**k):
        status.update(k, seconds=round(time.time() - t0, 1)); p = job.get('status')
        if p: open(at(p) + '.tmp', 'w').write(json.dumps(status)); os.replace(at(p) + '.tmp', at(p))
    report()
    for j in job['scenes']:
        if j['id'] not in fns: raise SystemExit(f'scenes.py has no @scene("{j["id"]}")')
        tl = tls[j.get('tl', 0)]; fresh(job); st = Stage(tl, find(j), Host); st.dir = D
        try: fns[j['id']](st); st.finish()
        except Exception: raise SystemExit(f'scene "{j["id"]}": ' + '\n'.join(traceback.format_exc().splitlines()[-9:]))
        sc = bpy.context.scene; settings(sc, job, tl['fps']); r = sc.render; out = at(j['out']); told[j['id']] = dict(events=[dict(e, t=round(e['t'] - st.start, 3)) for e in st.events], notes=st.notes + st.watch())
        if job.get('dry'): continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if job.get('blend'): bpy.ops.wm.save_as_mainfile(filepath=at(j['id'] + '.blend'), compress=True)
        if j.get('frames') is None:
            if os.path.exists(out): done += size(j); report(scene=j['id'], done=done); continue      # finished before an interruption
            video(r); sc.frame_start, sc.frame_end, sc.frame_step = 0, st.n - 1, step; r.fps = tl['fps'] // step; tmp = out[:-4] + '.part.mp4'; r.filepath = tmp; base = done
            def tick(*_): report(scene=j['id'], done=base + sc.frame_current // step + 1)
            bpy.app.handlers.render_write.append(tick); bpy.ops.render.render(animation=True); bpy.app.handlers.render_write.clear(); os.replace(tmp, out); done += size(j); report(done=done)
        else:
            r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
            for f in j['frames']: sc.frame_set(int(f)); r.filepath = os.path.join(out, f'{int(f) + 1:05d}.jpg'); bpy.ops.render.render(write_still=True); done += 1; report(scene=j['id'], done=done)
    if job.get('events'): open(at(job['events']), 'w').write(json.dumps(told))
    report(state='done')


if __name__ == '__main__':
    path = (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])[0]; job = json.load(open(path, encoding='utf-8')); job['dir'] = job.get('dir') or os.path.dirname(os.path.abspath(path)); st = job.get('status'); st = st and (st if os.path.isabs(st) else os.path.join(job['dir'], st))
    try: run(job)
    except BaseException as e:
        msg = str(e) if isinstance(e, SystemExit) else traceback.format_exc(limit=-4)
        if st: open(st, 'w').write(json.dumps(dict(state='failed', error=msg[-1500:])))
        print('STOP: ' + msg, file=sys.stderr); sys.stdout.flush(); sys.stderr.flush(); os._exit(1)
    sys.stdout.flush(); os._exit(0)
