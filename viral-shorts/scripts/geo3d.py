"""geo3d.py - countries and US states as outlines that Blender cuts out of thick plastic. Plain Python.
Shapes: Natural Earth (public domain) and the US Census Bureau, as packaged in world-atlas and us-atlas (ISC)."""
import difflib, json, math, subprocess, tarfile, tempfile
from pathlib import Path

SRC = dict(world=('world-atlas', 'package/countries-50m.json', 'countries'), us=('us-atlas', 'package/states-10m.json', 'states'))
COLOURS = ['#ffc91f', '#e8322b', '#39c6b2', '#6a3fd1', '#ff8a1f', '#2b6fe8', '#9fdc3b', '#ff7fa8']
SHORT = {'usa': 'United States of America', 'united states': 'United States of America', 'us': 'United States of America', 'uk': 'United Kingdom', 'britain': 'United Kingdom', 'great britain': 'United Kingdom', 'holland': 'Netherlands', 'czech republic': 'Czechia', 'bosnia': 'Bosnia and Herz.', 'south korea': 'South Korea', 'dominican republic': 'Dominican Rep.', 'congo': 'Congo'}


def topo(which, cache):
    pk, member, obj = SRC[which]; f = Path(cache) / 'maps' / f'{which}.json'
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['npm', 'pack', '--silent', pk], cwd=t, check=True, stdout=subprocess.DEVNULL)
            with tarfile.open(next(Path(t).glob('*.tgz'))) as z: f.write_bytes(z.extractfile(member).read())
    t = json.loads(f.read_text()); (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']; arcs = []
    for a in t['arcs']:
        x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x * sx + tx, y * sy + ty))
        arcs.append(o)
    return {g['properties']['name']: g for g in t['objects'][obj]['geometries']}, arcs


def outlines(g, arcs):
    """list of polygons, each a list of rings of (lon, lat)"""
    def ring(ids):
        o = []
        for i in ids: a = arcs[i] if i >= 0 else arcs[~i][::-1]; o += a[1:] if o else a
        return o[:-1] if o[0] == o[-1] else o
    P = [g['arcs']] if g['type'] == 'Polygon' else g['arcs']; return [[ring(r) for r in p] for p in P]


def vec(p): a, b = math.radians(p[0]), math.radians(p[1]); return (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))
def middle(R): v = [vec(p) for p in R]; m = [sum(q[i] for q in v) for i in range(3)]; n = math.sqrt(sum(q * q for q in m)) or 1; return tuple(q / n for q in m)
def angle(a, b): return math.acos(max(-1, min(1, sum(p * q for p, q in zip(a, b)))))
def lonlat(v): return math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2]))
def area(o): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))) / 2


def project(lon, lat, lon0, lat0):
    a, b, c = math.radians(lon - lon0), math.radians(lat), math.radians(lat0); k = math.sqrt(2 / max(1e-6, 1 + math.sin(c) * math.sin(b) + math.cos(c) * math.cos(b) * math.cos(a)))
    return k * math.cos(b) * math.sin(a), k * (math.cos(c) * math.sin(b) - math.sin(c) * math.cos(b) * math.cos(a))


def thin(o, e):
    """fewer points, same shape"""
    if len(o) < 5: return o
    def dp(s):
        if len(s) < 3: return s
        (ax, ay), (bx, by) = s[0], s[-1]; L = math.hypot(bx - ax, by - ay); d = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / L if L > 1e-9 else math.hypot(x - ax, y - ay) for x, y in s[1:-1]]; i = max(range(len(d)), key=d.__getitem__)
        return [s[0], s[-1]] if d[i] < e else dp(s[:i + 2])[:-1] + dp(s[i + 1:])
    k = max(range(len(o)), key=lambda i: math.dist(o[0], o[i])); return dp(o[:k + 1])[:-1] + dp(o[k:] + o[:1])[:-1]


def build(places, cache, everything=False):
    """places: names, 'state:Ohio', or 'Canada=#e8322b'. Returns the same kind of data as a drawing, plus where every lon/lat ends up"""
    got = []
    for i, p in enumerate(places):
        p, _, col = p.partition('='); st = p.lower().startswith('state:'); n = p[6:] if st else SHORT.get(p.lower(), p); G, arcs = topo('us' if st else 'world', cache); hit = next((k for k in G if k.lower() == n.lower()), None)
        if not hit: raise SystemExit(f'STOP: no place called "{p}". Close: ' + ', '.join(difflib.get_close_matches(n, G, 6, .4) or list(G)[:12]))
        P = outlines(G[hit], arcs); big = max(P, key=lambda q: len(q[0])); m = middle(big[0]); r = max(angle(m, vec(q)) for q in big[0]); got.append((col or COLOURS[i % len(COLOURS)], [q for q in P if everything or angle(m, middle(q[0])) < 1.25 * r]))
    lon0, lat0 = lonlat(middle([q for _, P in got for p in P for q in p[0]])); L = [(c, [[[project(*q, lon0, lat0) for q in r] for r in p] for p in P]) for c, P in got]; A = [q for _, P in L for p in P for q in p[0]]; x0, x1, y0, y1 = min(q[0] for q in A), max(q[0] for q in A), min(q[1] for q in A), max(q[1] for q in A); k = 1 / max(x1 - x0, y1 - y0); out = []
    for c, P in L:
        for p in sorted(P, key=lambda p: -area(p[0])):
            R = [thin([((x - (x0 + x1) / 2) * k, (y - y0) * k) for x, y in r], .0035) for r in p]
            if len(R[0]) > 3 and area(R[0]) > .00012: out.append([c, [[(round(x, 4), round(y, 4)) for x, y in r] for r in R if len(r) > 3 and area(r) > .0001]])
    return dict(w=round((x1 - x0) * k, 4), h=round((y1 - y0) * k, 4), layers=out, flat=True, geo=dict(lon0=lon0, lat0=lat0, x=(x0 + x1) / 2, y=y0, k=k))
