"""svg3d.py - turns a flat drawing (SVG) into outlines that Blender can cut out of thick plastic. Plain Python, no Blender needed."""
import json, math, re
from xml.etree import ElementTree as ET

NUM = r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?'
NAMED = dict(white='#ffffff', black='#000000', red='#ff0000', none=None)


def arc(x1, y1, rx, ry, phi, large, sweep, x2, y2, n=10):
    if not rx or not ry: return [(x2, y2)]
    p = math.radians(phi); c, s = math.cos(p), math.sin(p); dx, dy = (x1 - x2) / 2, (y1 - y2) / 2; a, b = c * dx + s * dy, -s * dx + c * dy; rx, ry = abs(rx), abs(ry); l = (a / rx) ** 2 + (b / ry) ** 2
    if l > 1: rx *= l ** .5; ry *= l ** .5
    q = max(0, (rx * rx * ry * ry - rx * rx * b * b - ry * ry * a * a) / ((rx * rx * b * b + ry * ry * a * a) or 1e-12)) ** .5 * (-1 if large == sweep else 1); cx, cy = q * rx * b / ry, -q * ry * a / rx
    ox, oy = c * cx - s * cy + (x1 + x2) / 2, s * cx + c * cy + (y1 + y2) / 2; t1 = math.atan2((b - cy) / ry, (a - cx) / rx); d = math.atan2((-b - cy) / ry, (-a - cx) / rx) - t1
    if sweep and d < 0: d += 2 * math.pi
    if not sweep and d > 0: d -= 2 * math.pi
    n = max(3, int(n * abs(d) / math.pi) + 2); return [(ox + c * rx * math.cos(t1 + d * i / n) - s * ry * math.sin(t1 + d * i / n), oy + s * rx * math.cos(t1 + d * i / n) + c * ry * math.sin(t1 + d * i / n)) for i in range(1, n + 1)]


def rings(d, n=7):
    """path data -> list of closed outlines"""
    tok = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|' + NUM, re.sub(r'([Aa])([^MmLlHhVvCcSsQqTtAaZz]*)', lambda m: m[1] + flags(m[2]), d)); out, cur, i, cmd = [], [], 0, ''; x = y = sx = sy = 0.0; lc = None
    def take(k):
        nonlocal i; v = [float(t) for t in tok[i:i + k]]; i += k; return v
    while i < len(tok):
        if tok[i].isalpha(): cmd = tok[i]; i += 1
        r = cmd.islower(); c = cmd.lower(); ox, oy = (x, y) if r else (0, 0)
        if c == 'm':
            if len(cur) > 2: out.append(cur)
            a, b = take(2); x, y = ox + a, oy + b; sx, sy = x, y; cur = [(x, y)]; cmd = 'l' if r else 'L'; lc = None
        elif c == 'z':
            if len(cur) > 2: out.append(cur)
            x, y = sx, sy; cur = [(x, y)]; lc = None
        elif c in 'lhv':
            if c == 'l': a, b = take(2); x, y = ox + a, oy + b
            elif c == 'h': x = ox + take(1)[0]
            else: y = oy + take(1)[0]
            cur.append((x, y)); lc = None
        elif c in 'cs':
            if c == 'c': a, b, e, f, g, h = take(6); p1 = (ox + a, oy + b)
            else: e, f, g, h = take(4); p1 = (2 * x - lc[0], 2 * y - lc[1]) if lc and lc[2] == 'c' else (x, y)
            p2, p3 = (ox + e, oy + f), (ox + g, oy + h); cur += [bez((x, y), p1, p2, p3, k / n) for k in range(1, n + 1)]; x, y = p3; lc = (*p2, 'c')
        elif c in 'qt':
            if c == 'q': a, b, g, h = take(4); p1 = (ox + a, oy + b)
            else: g, h = take(2); p1 = (2 * x - lc[0], 2 * y - lc[1]) if lc and lc[2] == 'q' else (x, y)
            p3 = (ox + g, oy + h); q1 = (x + (p1[0] - x) * 2 / 3, y + (p1[1] - y) * 2 / 3); q2 = (p3[0] + (p1[0] - p3[0]) * 2 / 3, p3[1] + (p1[1] - p3[1]) * 2 / 3); cur += [bez((x, y), q1, q2, p3, k / n) for k in range(1, n + 1)]; x, y = p3; lc = (*p1, 'q')
        elif c == 'a': rx, ry, ph, la, sw, a, b = take(7); x2, y2 = ox + a, oy + b; cur += arc(x, y, rx, ry, ph, la > .5, sw > .5, x2, y2); x, y = x2, y2; lc = None
        else: break
    if len(cur) > 2: out.append(cur)
    return [clean(o) for o in out if len(clean(o)) > 2]


def flags(s):
    """arc flags may be glued together: 'a1 1 0 012 2' means flags 0 and 1"""
    out, k = [], 0; t = s.strip(' ,')
    while t:
        m = re.match(r'[01]' if k % 7 in (3, 4) else NUM, t)
        if not m: break
        out.append(m[0]); t = t[m.end():].lstrip(' ,\n\t'); k += 1
    return ' '.join(out) + ' '


def bez(a, b, c, d, t): u = 1 - t; return tuple(u ** 3 * p + 3 * u * u * t * q + 3 * u * t * t * r + t ** 3 * s for p, q, r, s in zip(a, b, c, d))
def clean(o):
    r = [o[0]]
    for p in o[1:]:
        if math.dist(p, r[-1]) > 1e-3: r.append(p)
    return r[:-1] if len(r) > 1 and math.dist(r[0], r[-1]) < 1e-3 else r


def shapes(el, fill, tf=(1, 0, 0, 1, 0, 0), grads=None):
    for e in el:
        t = e.tag.split('}')[-1]; f = e.get('fill', fill); m = tf
        if e.get('transform'): m = mul(tf, matrix(e.get('transform')))
        if t in ('defs', 'clipPath', 'mask'): continue
        if t == 'g': yield from shapes(e, f, m, grads); continue
        g = lambda k, d=0.0: float(e.get(k, d) or 0); R = []
        if t == 'path': R = rings(e.get('d', ''))
        elif t in ('circle', 'ellipse'): rx, ry = (g('r'), g('r')) if t == 'circle' else (g('rx'), g('ry')); R = [[(g('cx') + rx * math.cos(a * math.pi / 20), g('cy') + ry * math.sin(a * math.pi / 20)) for a in range(40)]]
        elif t == 'rect': x, y, w, h, r = g('x'), g('y'), g('width'), g('height'), min(g('rx', e.get('ry', 0)), g('width') / 2, g('height') / 2); R = [[(x + (w - r if sx else r) + r * math.cos(a), y + (h - r if sy else r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (0, 1, 1), (0, 0, 2), (1, 0, 3)) for a in (math.pi / 2 * (a0 + k / 5) for k in range(6))]] if r else [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
        elif t == 'polygon': v = [float(q) for q in re.findall(NUM, e.get('points', ''))]; R = [list(zip(v[::2], v[1::2]))]
        if f and f.startswith('url'): f = (grads or {}).get(re.search(r'#([^)"\']+)', f)[1], '#cccccc')
        f = NAMED.get(f, f)
        if f and R: yield f, [[(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in o] for o in R]


def matrix(s):
    m = (1, 0, 0, 1, 0, 0)
    for k, v in re.findall(r'(\w+)\(([^)]*)\)', s):
        v = [float(q) for q in re.findall(NUM, v)]
        if k == 'matrix': n = tuple(v)
        elif k == 'translate': n = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif k == 'scale': n = (v[0], 0, 0, v[-1], 0, 0)
        elif k == 'rotate': a = math.radians(v[0]); c, q = math.cos(a), math.sin(a); n = (c, q, -q, c, 0, 0); n = mul(mul((1, 0, 0, 1, v[1], v[2]), n), (1, 0, 0, 1, -v[1], -v[2])) if len(v) > 2 else n
        else: n = (1, 0, 0, 1, 0, 0)
        m = mul(m, n)
    return m
def mul(a, b): return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3], a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def convert(svg):
    """SVG text -> {'layers': [[colour, [outline, ...]], ...]}, one unit high, standing on 0, centred"""
    root = ET.fromstring(svg); grads = {}
    for g in root.iter():
        if g.tag.split('}')[-1] in ('linearGradient', 'radialGradient') and g.get('id'):
            st = [q.get('stop-color') for q in g if q.get('stop-color')]
            if st: grads[g.get('id')] = st[len(st) // 2]
    L = list(shapes(root, root.get('fill') or '#222222', grads=grads)); P = [p for _, R in L for o in R for p in o]
    if not P: raise SystemExit('nothing to cut out in this drawing')
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); k = 1 / max(x1 - x0, y1 - y0)
    return dict(w=round((x1 - x0) * k, 4), h=round((y1 - y0) * k, 4), layers=[[f, [[(round((x - (x0 + x1) / 2) * k, 4), round((y1 - y) * k, 4)) for x, y in o] for o in R]] for f, R in L])


if __name__ == '__main__':
    import sys; print(json.dumps(convert(open(sys.argv[1]).read())))
