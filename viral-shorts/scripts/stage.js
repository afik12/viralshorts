// viral-shorts stage: the picture is a pure function of time. STAGE.seek(t) draws the frame at t seconds.
'use strict';
(() => {
const TL = window.TL;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, p) => a + (b - a) * p;
const ease = {
  lin: p => p, in: p => p ** 3, out: p => 1 - (1 - p) ** 3,
  io: p => p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2,
  back: p => 1 + 2.9 * (p - 1) ** 3 + 1.9 * (p - 1) ** 2,
  spring: p => p >= 1 ? 1 : 1 - Math.exp(-6 * p) * Math.cos(12 * p),
};
const rnd = seed => { const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = s => s.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}%$]+/gu, '');
const problems = new Set(), customs = {}, scenes = TL.scenes, items = [];
let stage, world, flash, cap, guides, showGuides = false;

// ---- time anchors: "0.4", "word:three", "word:three#2-0.1", "end-0.5" -> seconds from the scene start
function wordAt(sc, key, nth = 1) {
  const k = norm(key); let n = 0;
  for (const w of sc.words) if (norm(w.w).startsWith(k) && ++n === nth) return w.s - sc.start;
  return null;
}
function when(str, sc, fallback = 0) {
  if (str == null || str === '') return fallback;
  let m = /^word:(.+?)(?:#(\d+))?([+-]\d*\.?\d+)?$/.exec(str);
  if (m) {
    const t = wordAt(sc, m[1], +(m[2] || 1));
    if (t == null) { problems.add(`${sc.id}: the word "${m[1]}" is not spoken in this scene (data-at="${str}")`); return fallback; }
    return Math.max(0, t + +(m[3] || 0));
  }
  m = /^end([+-]\d*\.?\d+)?$/.exec(str);
  if (m) return sc.end - sc.start + +(m[1] || 0);
  const v = parseFloat(str);
  if (Number.isNaN(v)) { problems.add(`${sc.id}: cannot read data-at="${str}"`); return fallback; }
  return v;
}

// ---- set-up
const DUR = { pop: .34, slam: .2, rise: .4, drop: .4, left: .4, right: .4, fade: .3, wipe: .45, grow: .6, growy: .6, draw: .8, zoom: .4, spin: .5, type: 0, words: .2 };
function wrap(el, unit) {
  const out = [], walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = [];
  while (walk.nextNode()) nodes.push(walk.currentNode);
  for (const n of nodes) {
    const f = document.createDocumentFragment();
    for (const part of n.textContent.split(unit === 'char' ? /(?:)/u : /(\s+)/)) {
      if (!part) continue;
      if (/^\s+$/.test(part)) { f.append(' '); continue; }
      const s = document.createElement('span');
      if (unit !== 'char') s.className = 'w';
      s.textContent = part; f.append(s); out.push(s);
    }
    n.replaceWith(f);
  }
  return out;
}
function add(el, sc, o) { items.push({ el, sc, at: 0, dur: .3, ...o }); }
function setup(sc) {
  let sec = document.getElementById(sc.id);
  if (!sec) { sec = document.createElement('section'); sec.id = sc.id; world.append(sec); if (!sc.clip && !sc.is3d) problems.add(`scenes.html has no <section id="${sc.id}">`); }
  sc.el = sec;
  if (sc.clip) {
    const i = document.createElement('img'); i.className = 'clip'; sec.prepend(i); sc.img = i;
  }
  for (const el of sec.querySelectorAll('[data-in],[data-out],[data-loop],[data-count],[data-sfx]')) {
    const d = el.dataset, par = el.parentElement.closest('[data-stagger]');
    let at = when(d.at, sc);
    if (d.at == null && par && par.contains(el)) {
      const sibs = [...par.querySelectorAll('[data-in]')];
      at = when(par.dataset.at, sc) + sibs.indexOf(el) * +par.dataset.stagger;
    }
    const kind = d.in;
    if (kind && !(kind in DUR)) problems.add(`${sc.id}: unknown data-in="${kind}"`);
    const cs0 = getComputedStyle(el), base = { r0: parseFloat(cs0.rotate) || 0, o0: +cs0.opacity, out: d.out, outAt: d.out ? when(d.outAt, sc, sc.end - sc.start - .25) : null, loop: (d.loop || '').split(/\s+/).filter(Boolean), bpm: +(d.bpm || 72), sfx: d.sfx };
    if (d.count) {
      const [a, b] = d.count.split(':').map(Number), dec = (d.count.split(':')[1].split('.')[1] || '').length;
      base.count = { a, b, dec, dur: +(d.countDur || 1), pre: d.prefix || '', suf: d.suffix || '' };
    }
    if (kind === 'words') {
      let from = 0, last = at;
      wrap(el, 'word').forEach((s, i) => {
        const k = norm(s.textContent); let t = null;
        for (let j = from; k && j < sc.words.length; j++) if (norm(sc.words[j].w) === k) { t = sc.words[j].s - sc.start; from = j + 1; break; }
        last = t == null ? last + (i ? .1 : 0) : Math.max(t, 0);
        add(s, sc, { kind: 'pop', at: last, dur: .2, loop: [] });
      });
      if (base.loop.length || base.out || base.sfx) add(el, sc, { at, ...base });
    } else if (kind === 'type') {
      const chars = wrap(el, 'char'), cps = +(d.cps || 32);
      add(el, sc, { kind: 'type', chars, at, dur: +(d.dur || chars.length / cps), ...base });
    } else {
      if (kind === 'draw') { const L = el.getTotalLength(); el.style.strokeDasharray = L; add(el, sc, { kind, L, at, dur: +(d.dur || DUR.draw), ...base }); }
      else add(el, sc, { kind, at, dur: +(d.dur || DUR[kind] || .3), ...base });
    }
  }
}

// ---- captions: up to N words at a time, the spoken word lit
const C = Object.assign({ style: 'pop', y: .69, words: 3, chars: 15, upper: TL.captions?.style !== 'pill', size: 92 }, TL.captions);
const groups = [];
function buildCaptions() {
  if (C.style === 'none') return;
  cap.dataset.style = C.style;
  for (const sc of scenes) {
    if (sc.captions === false) continue;
    let g = null, prev = null;
    for (const w of sc.words) {
      const len = w.w.length;
      if (!g || g.words.length >= C.words || g.len + len + 1 > C.chars || w.s - prev.e > .4 || /[.,!?;:…—]$/.test(prev.w)) {
        g = { words: [], len: 0, sc }; groups.push(g);
      }
      g.words.push(w); g.len += len + 1; prev = w;
    }
  }
  groups.forEach((g, i) => {
    const n = groups[i + 1], last = g.words.at(-1);
    g.s = i ? g.words[0].s - .04 : Math.min(g.words[0].s - .04, g.sc.start);
    g.e = Math.min(g.sc.end, n && n.sc === g.sc ? n.s ?? n.words[0].s - .04 : last.e + .35);
    if (n && n.sc === g.sc && n.words[0].s - last.e > .6) g.e = last.e + .35;
    g.html = g.words.map(w => `<b${w.em ? ' class="em"' : ''}>${(C.upper ? w.w.toUpperCase() : w.w).replace(/[,;:]$/, '').replace(/&/g, '&amp;').replace(/</g, '&lt;')}</b>`).join(' ');
    cap.style.fontSize = C.size + 'px'; cap.innerHTML = g.html;
    const r = document.createRange(); r.selectNodeContents(cap);
    g.size = Math.floor(C.size * Math.min(1, (C.style === 'box' || C.style === 'pill' ? 780 : 820) / r.getBoundingClientRect().width));
  });
  cap.innerHTML = '';
}
let shown = null;
function drawCaption(t) {
  const g = groups.find(g => t >= g.s && t < g.e);
  if (!g) { if (shown) { cap.innerHTML = ''; shown = null; } return; }
  if (shown !== g) { cap.innerHTML = g.html; shown = g; }
  const y = g.sc.capY ?? C.y, p = clamp((t - g.s) / .12);
  cap.style.fontSize = g.size + 'px';
  cap.style.top = y * 1920 - g.size * .56 + 'px';
  cap.style.scale = lerp(.8, 1, ease.back(p));
  let on = 0; g.words.forEach((w, i) => { if (t >= w.s - .03) on = i; });
  [...cap.children].forEach((b, i) => {
    b.classList.toggle('on', i === on);
    if (C.style === 'pill') { b.style.visibility = i > on ? 'hidden' : ''; b.style.scale = i === on ? lerp(.72, b.classList.contains('em') ? 1.1 : 1, ease.back(clamp((t - g.words[i].s + .03) / .12))) : ''; }   // words arrive as they are spoken
  });
}

// ---- one frame
function drawItem(it, lt, sc, frame) {
  const { el } = it, d = sc.end - sc.start;
  let tx = 0, ty = 0, s = 1, sx = 1, sy = 1, r = 0, o = 1, clip = '';
  if (it.kind) {
    if (lt < it.at) { el.style.visibility = 'hidden'; return; }
    el.style.visibility = '';
    const p = clamp((lt - it.at) / it.dur), q = ease.out(p);
    switch (it.kind) {
      case 'pop': s = lerp(.3, 1, ease.back(p)); o = clamp(p * 4); break;
      case 'zoom': s = lerp(1.7, 1, q); o = clamp(p * 3); break;
      case 'slam': s = lerp(2.4, 1, ease.in(p)); o = clamp(p * 3); break;
      case 'spin': s = q; r = lerp(-200, 0, ease.back(p)); break;
      case 'rise': ty = lerp(110, 0, q); o = clamp(p * 2.4); break;
      case 'drop': ty = lerp(-140, 0, ease.back(p)); o = clamp(p * 3); break;
      case 'left': tx = lerp(-260, 0, ease.back(p)); o = clamp(p * 3); break;
      case 'right': tx = lerp(260, 0, ease.back(p)); o = clamp(p * 3); break;
      case 'fade': o = p; break;
      case 'wipe': clip = `inset(-20% ${(1 - q) * 100}% -20% -2%)`; break;
      case 'grow': sx = q; break;
      case 'growy': sy = q; break;
      case 'draw': el.style.strokeDashoffset = it.L * (1 - ease.io(p)); break;
      case 'type': { const n = Math.floor(p * it.chars.length + 1e-6); it.chars.forEach((c, i) => { c.style.visibility = i < n ? '' : 'hidden'; }); break; }
    }
  }
  if (it.out && lt > it.outAt) {
    const p = clamp((lt - it.outAt) / .22), q = ease.in(p);
    if (it.out === 'pop') s *= 1 - q; else if (it.out === 'rise') ty -= q * 160; else if (it.out === 'drop') ty += q * 1400;
    else if (it.out === 'left') tx -= q * 1200; else if (it.out === 'right') tx += q * 1200;
    o *= it.out === 'drop' ? 1 : 1 - p;
  }
  r += it.r0 || 0; o *= it.o0 ?? 1; el._busy = it.kind && lt < it.at + it.dur || it.out && lt > it.outAt;
  const a = lt - it.at;
  for (const l of it.loop) {
    if (l === 'float') ty += Math.sin(a * 2.2) * 16;
    else if (l === 'pulse') s *= 1 + .04 * Math.sin(a * 7);
    else if (l === 'beat') { const k = ((a * it.bpm / 60) % 1 + 1) % 1; s *= 1 + .17 * Math.exp(-k * 10) + (k > .26 ? .1 * Math.exp(-(k - .26) * 12) : 0); }
    else if (l === 'sway') r += Math.sin(a * 2.1) * 5;
    else if (l === 'spin') r += a * 45;
    else if (l === 'shake') { tx += (rnd(frame) - .5) * 16; ty += (rnd(frame + 99) - .5) * 16; }
    else if (l === 'wiggle') r += (rnd(Math.floor(a * 8)) - .5) * 9;
    else if (l === 'kb') s *= lerp(1.04, 1.2, clamp(lt / d));
    else if (l === 'drift') tx += lerp(40, -40, clamp(lt / d));
    else problems.add(`${sc.id}: unknown data-loop="${l}"`);
  }
  if (it.count) {
    const c = it.count, v = lerp(c.a, c.b, ease.out(clamp((lt - it.at) / c.dur)));
    el.textContent = c.pre + v.toLocaleString('en-US', { minimumFractionDigits: c.dec, maximumFractionDigits: c.dec }) + c.suf;
  }
  el.style.translate = `${tx.toFixed(2)}px ${ty.toFixed(2)}px`;
  el.style.scale = `${(s * sx).toFixed(4)} ${(s * sy).toFixed(4)}`;
  if (r) el.style.rotate = r.toFixed(2) + 'deg'; else el.style.rotate = '';
  el.style.opacity = o.toFixed(3); el.style.clipPath = clip;
}
function camera(sc, lt, frame) {
  const d = sc.end - sc.start, c = clamp(lt / .28), q = ease.out(c);
  let s = 1 + (sc.push ?? (sc.is3d ? 0 : .035)) * clamp(lt / d), tx = 0, ty = 0, f = 0, blur = 0;
  switch (sc.is3d && ['whip', 'up', 'zoom'].includes(sc.cut) ? '' : sc.cut) {    // in 3D the camera itself does these
    case 'punch': s *= lerp(1.18, 1, q); break;
    case 'zoom': s *= lerp(1.6, 1, q); blur = (1 - q) * 10; break;
    case 'whip': case 'up': if (c < 1) { s = 1; blur = Math.sin(Math.PI * Math.min(1, c * 1.15)) * 9; } break;
    case 'flash': f = (1 - clamp(lt / .24)) * .9; s *= lerp(1.08, 1, q); break;
    case 'glitch': if (lt < .26) { tx = (rnd(frame) - .5) * 90; s *= 1.05; f = rnd(frame + 7) > .72 ? .35 : 0; } break;
  }
  for (const it of items) if (it.sc === sc && it.kind === 'slam') { const k = lt - it.at - it.dur; if (k >= 0 && k < .3) { const a = (1 - k / .3) * 22; tx += (rnd(frame * 3) - .5) * a; ty += (rnd(frame * 3 + 1) - .5) * a; } }
  world.style.transform = `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) scale(${s.toFixed(4)})`;
  world.style.filter = blur > .5 ? `blur(${blur.toFixed(1)}px)` : '';
  flash.style.opacity = f.toFixed(3);
}
async function seek(t) {
  const frame = Math.round(t * TL.fps); t = frame / TL.fps + 1e-4;
  stage.style.setProperty('--t', t.toFixed(4));
  const sc = scenes.find(s => t >= s.start && t < s.end) || scenes.at(-1), lt = t - sc.start, wait = [];
  const before = scenes[scenes.indexOf(sc) - 1], slide = before && lt < .28 && (sc.cut === 'whip' || sc.cut === 'up') && !sc.is3d;
  for (const s of scenes) { s.el.style.display = s === sc || slide && s === before ? 'block' : 'none'; s.el.style.translate = ''; }
  camera(sc, lt, frame);
  if (slide) {
    drawScene(before, before.end - before.start - .001, t, frame, wait);
    const k = 1 - ease.out(lt / .28), up = sc.cut === 'up', full = up ? 1920 : 1080, at = v => up ? `0 ${v.toFixed(1)}px` : `${v.toFixed(1)}px 0`;
    sc.el.style.translate = at(k * full); before.el.style.translate = at((k - 1) * full);
  }
  drawScene(sc, lt, t, frame, wait);
  drawCaption(t);
  if (wait.length) await Promise.all(wait);
}
function drawScene(sc, lt, t, frame, wait) {
  for (const it of items) if (it.sc === sc) drawItem(it, lt, sc, frame);
  if (sc.img) {
    let n = Math.min(sc.frames, Math.floor(lt * TL.fps) + 1); if (sc.still) n = sc.still.reduce((a, b) => Math.abs(b - n) < Math.abs(a - n) ? b : a, sc.still[0]); const src = `${sc.clipDir}/${String(n).padStart(5, '0')}.jpg`;
    if (sc.img.dataset.n !== src) { sc.img.dataset.n = src; sc.img.src = src; wait.push(sc.img.decode().catch(() => problems.add(`${sc.id}: frame missing ${src}`))); }
    if (sc.zoom) sc.img.style.scale = sc.zoom;
  }
  for (const fn of customs[sc.id] || [])
    fn({ t: lt, T: t, d: sc.end - sc.start, p: clamp(lt / (sc.end - sc.start)), frame, el: sc.el, word: (k, n) => { const w = wordAt(sc, k, n); if (w == null) problems.add(`${sc.id}: the word "${k}" is not spoken in this scene`); return w ?? 0; }, ease, lerp, clamp, rnd });
}

// ---- sounds asked for by the picture
const CUT = { whip: 'whoosh', up: 'whoosh', zoom: 'whoosh', flash: 'hit', glitch: 'glitch' };
function events() {
  const ev = [];
  for (const sc of scenes) if (CUT[sc.cut] && sc.start > .05) ev.push({ t: sc.start - (CUT[sc.cut] === 'whoosh' ? .14 : 0), n: CUT[sc.cut] });
  for (const it of items) {
    if (it.sfx && it.sfx !== 'none') for (const n of it.sfx.split(/\s+/)) ev.push({ t: it.sc.start + it.at + (it.kind === 'slam' ? it.dur : 0), n, d: it.count ? it.count.dur : it.dur });
    else if (it.kind === 'slam' && it.sfx !== 'none') ev.push({ t: it.sc.start + it.at + it.dur, n: 'hit' });
  }
  return ev.sort((a, b) => a.t - b.t);
}

// ---- automatic checks of the frame on screen
function check(t) {
  const sc = scenes.find(s => t >= s.start && t < s.end) || scenes.at(-1), out = [], lt = t - sc.start;
  const capBox = shown ? (() => { const r = document.createRange(); r.selectNodeContents(cap); return r.getBoundingClientRect(); })() : null;
  const walk = document.createTreeWalker(sc.el, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const n = walk.currentNode, el = n.parentElement;
    if (!n.textContent.trim() || el.closest('script,style,[data-bleed]')) continue;
    const st = getComputedStyle(el); if (st.visibility === 'hidden' || st.display === 'none') continue;
    let o = 1, busy = false; for (let e = el; e && e !== sc.el; e = e.parentElement) { o *= +getComputedStyle(e).opacity; busy ||= e._busy; }
    if (o < .5 || busy || lt < .3 && sc.cut) continue;
    const r = document.createRange(); r.selectNodeContents(n); const R = [...r.getClientRects()].filter(q => q.width > 1); if (!R.length) continue;
    const mid = q => (q.top + q.bottom) / 2, h = Math.min(R[0].height, parseFloat(st.fontSize)) * .46;
    const b = { left: Math.min(...R.map(q => q.left)), right: Math.max(...R.map(q => q.right)), top: Math.min(...R.map(mid)) - h, bottom: Math.max(...R.map(mid)) + h };
    const say = m => out.push(`${sc.id} @${t.toFixed(1)}s "${n.textContent.trim().slice(0, 28)}" ${m}`);
    if (b.left < 40 || b.right > 1040) say(`runs off the sides (x ${b.left | 0}..${b.right | 0})`);
    else if (b.right > 950 && b.bottom > 1010) say('sits under the like/share buttons');
    if (b.top < 220) say('sits under the top bar'); if (b.bottom > 1560) say('sits under the post caption');
    if (parseFloat(st.fontSize) < 36) say(`is too small for a phone (${st.fontSize})`);
    if (capBox && b.bottom > capBox.top + 8 && b.top < capBox.bottom - 8 && b.right > capBox.left && b.left < capBox.right) say('collides with the captions');
  }
  if (t < .02 && !sc.img) {
    const shows = [...sc.el.querySelectorAll('*')].some(e => {
      if (e.closest('.bg,script,style') || !(e.matches('img,svg,canvas,video') || [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()))) return false;
      const st = getComputedStyle(e), b = e.getBoundingClientRect(); return st.visibility !== 'hidden' && +st.opacity > .5 && b.width * b.height > 20000;
    });
    if (!shows) out.push(`${sc.id} @0.0s the very first frame is empty: leave data-in off the main hook element so it is there at once`);
  }
  return out;
}
async function init() {
  stage = document.getElementById('stage'); world = document.getElementById('world'); flash = document.getElementById('flash'); cap = document.getElementById('cap'); guides = document.getElementById('guides');
  await Promise.all(['400 40px Anton', '900 40px Montserrat', '700 40px Montserrat', '400 40px "Instrument Serif"', '400 40px "Lilita One"'].map(f => document.fonts.load(f)));
  await document.fonts.ready;
  for (const sc of scenes) { setup(sc); sc.el.style.display = 'block'; }
  await Promise.all([...document.images].filter(i => !i.classList.contains('clip')).map(i => i.decode().catch(() => problems.add(`image did not load: ${i.getAttribute('src')}`))));
  buildCaptions(); await seek(0);
}
window.scene = (id, fn) => { (customs[id] ||= []).push(fn); };
window.STAGE = { init, seek, events, check, problems: () => [...problems], guides: on => { guides.style.display = on ? 'block' : 'none'; } };
})();
