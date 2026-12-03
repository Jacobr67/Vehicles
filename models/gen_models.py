"""Vehicles: original 3D models, written in the game's compiled model format (see meshlib.py).

All three vehicles use the game's own land-vehicle code (the rover class): driving physics, hangar charging, storage
and its headlights. That code puts its two headlights at (+-0.94, 1.0, 1.84) and its tail lights at
(+-0.93, 1.12, -1.94) in vehicle space, so every model has its lamp housings exactly there.
Units: metres, Y up, origin on the ground at the vehicle centre, +Z = front. Main parts use OffsetY 0, so model
space = vehicle space. Wheels are separate models (children) with the origin at the hub, axle along X: the game turns
them with the speed (and steers the front pair).
Faces only use regions of the game's own texture atlas (sampled at runtime); nothing from the game is copied.

Usage: python3 models/gen_models.py <output folder>     (Python 3 + numpy)
"""
import sys, os, math, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meshlib
from meshlib import quad, allf, reset, verts, tris, pack_dir, half_bits, R, PANEL, METAL, ACCENT, YELLOW
import numpy as np

WHITE = (5, 0); RED = (5, 1); AMBER = (5, 10); GREY = (5, 12); DGREY = (6, 14); BLACK = (6, 15)
GLASS = (5, 8); GLASS_TILE = GLASS[0] + GLASS[1] * 8
LAMP_F = [(sx * 0.94, 1.0, 1.84) for sx in (-1, 1)]        # game headlight positions (rover class)
LAMP_R = [(sx * 0.93, 1.12, -1.94) for sx in (-1, 1)]      # game tail light positions

def box(x0, x1, y0, y1, z0, z1, faces):
    meshlib.box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1), faces)

def tri(p0, p1, p2, region, style):
    layer, x0, y0, x1, y1 = R[region]; ttid, ctid = style
    p = [np.array(q, float) for q in (p0, p1, p2)]
    n = np.cross(p[1] - p[0], p[2] - p[0]); ln = np.linalg.norm(n)
    if ln < 1e-9: return
    n /= ln
    t = p[1] - p[0]; t /= np.linalg.norm(t); b = np.cross(n, t)
    base = len(verts)
    for q, (s, tt) in zip(p, [(0, 0), (1, 0), (0.5, 1)]):
        u = (x0 + s * (x1 - x0)) / meshlib.ATLAS; v = 1.0 - (y1 - tt * (y1 - y0)) / meshlib.ATLAS
        verts.append(dict(pos=q, n=n, uv=(u, v), tile=ttid + ctid * 8, layer=layer, t=t, b=b))
    tris.append((base, base + 1, base + 2))

def face(pts, region, style, centre):
    """planar quad (4 points, any order around the rim) facing away from centre"""
    p = [np.array(q, float) for q in pts]
    n = np.cross(p[1] - p[0], p[3] - p[0])
    if np.linalg.norm(n) < 1e-9: n = np.cross(p[2] - p[1], p[0] - p[1])
    if np.dot(n, np.mean(p, 0) - np.asarray(centre, float)) < 0: p = p[::-1]
    quad(*[tuple(q) for q in p], region, style)

def hexa(c, faces, skip=()):
    """8-corner block. c = [b0,b1,b2,b3,t0,t1,t2,t3] with bottom and top rims in the same order
    (b0 = -x-z, b1 = +x-z, b2 = +x+z, b3 = -x+z). faces: region/style for all sides, or dict side -> (region, style)."""
    c = [np.array(q, float) for q in c]; ctr = np.mean(c, 0)
    sides = {'-y': (0, 1, 2, 3), '+y': (4, 5, 6, 7), '-z': (0, 1, 5, 4), '+x': (1, 2, 6, 5), '+z': (2, 3, 7, 6), '-x': (3, 0, 4, 7)}
    for s, idx in sides.items():
        if s in skip: continue
        rs = faces.get(s) if isinstance(faces, dict) else faces
        if rs is None: continue
        face([c[i] for i in idx], rs[0], rs[1], ctr)

def cyl_x(cx, cy, cz, r, x0, x1, style, n=20, region='strip', caps=True, cap_region=None, cap_style=None):
    """cylinder along X (wheel, drum); outward faces"""
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        p = lambda x, a: (x, cy + r * math.cos(a), cz + r * math.sin(a))
        face([p(x0, a0), p(x1, a0), p(x1, a1), p(x0, a1)], region, style, (cx if cx is not None else (x0 + x1) / 2, cy, cz))
        if caps:
            for x, sgn in ((x0, -1), (x1, 1)):
                pts = [(x, cy, cz), p(x, a0), p(x, a1)]
                q = [np.array(v, float) for v in pts]
                nn = np.cross(q[1] - q[0], q[2] - q[0])
                if nn[0] * sgn < 0: pts = [pts[0], pts[2], pts[1]]
                tri(*pts, cap_region or region, cap_style or style)

def cyl_z(cx, cy, r, z0, z1, style, n=16, region='strip', caps=True, r1=None):
    r1 = r if r1 is None else r1
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        face([(cx + r * math.cos(a0), cy + r * math.sin(a0), z0), (cx + r * math.cos(a1), cy + r * math.sin(a1), z0),
              (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z1)],
             region, style, (cx, cy, (z0 + z1) / 2))
        if caps:
            tri((cx, cy, z1), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z1), (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1), region, style)
            tri((cx, cy, z0), (cx + r * math.cos(a1), cy + r * math.sin(a1), z0), (cx + r * math.cos(a0), cy + r * math.sin(a0), z0), region, style)

def bar(p0, p1, w, style, region='strip'):
    """square tube between two points (roll cage, rails)"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; d /= np.linalg.norm(d)
    up = np.array([0, 1, 0.0]) if abs(d[1]) < 0.9 else np.array([1, 0, 0.0])
    a = np.cross(d, up); a /= np.linalg.norm(a); b = np.cross(d, a)
    h = w / 2
    c = [p0 - a * h - b * h, p0 + a * h - b * h, p0 + a * h + b * h, p0 - a * h + b * h]
    e = [q + (p1 - p0) for q in c]
    ctr = (p0 + p1) / 2
    for i in range(4):
        face([c[i], c[(i + 1) % 4], e[(i + 1) % 4], e[i]], region, style, ctr)

def lamp(x, y, z, facing, style, w=0.30, h=0.16, depth=0.12):
    """lamp housing centred on a game light position; lit lens on the facing side (+1 front, -1 rear)"""
    zf = z - facing * 0.02                       # lens 2 cm behind the light point, so the light and its glow show
    box(x - w / 2 - 0.03, x + w / 2 + 0.03, y - h / 2 - 0.03, y + h / 2 + 0.03, zf - facing * depth, zf - facing * 0.01,
        allf('strip', BLACK))
    box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, zf - facing * 0.012, zf, {('+z' if facing > 0 else '-z'): ('plain1', style)})

def write(path):
    gl = [t for t in tris if all(verts[i]['tile'] == GLASS_TILE for i in t)]
    op = [t for t in tris if not all(verts[i]['tile'] == GLASS_TILE for i in t)]
    for t in gl:
        for i in t: verts[i]['tile'] = 0; verts[i]['layer'] = 5
    if not op: op = [(0, 0, 0)]
    pos = np.array([v['pos'] for v in verts]); mn = pos.min(0); mx = pos.max(0)
    out = bytearray()
    out += struct.pack('>b', 2)
    out += struct.pack('>4i', len(verts), len(op), len(gl), 0)
    out += struct.pack('>3f', *mn) + struct.pack('>3f', *mx)
    out += struct.pack('>4i', 0, 0, 0, 0)
    out += struct.pack('>16f', *[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])
    for v in verts:
        out += struct.pack('>3f', *v['pos'])
        out += struct.pack('>I', pack_dir(v['n']))
        out += struct.pack('>I', half_bits(v['uv'][0]) | half_bits(v['uv'][1]) << 16)
        out += struct.pack('>I', (v['tile'] & 0xFF) | 255 << 8 | (v['layer'] & 0xFF) << 16 | 255 << 24)
        out += struct.pack('>I', pack_dir(v['t']))
        out += struct.pack('>I', pack_dir(v['b']))
    for a, b, c in op: out += struct.pack('>3h', a, b, c)
    for a, b, c in gl: out += struct.pack('>3h', a, b, c)
    open(path, 'wb').write(out)
    return mn, mx, len(op), len(gl)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
def save(name, colliders=None):
    assert len(verts) < 32000, name
    mn, mx, nop, ngl = write(os.path.join(OUT, name + '.model'))
    if colliders is not None:
        with open(os.path.join(OUT, name + '.colliders'), 'w') as f:
            f.write('# collision points (x y z); the game puts a sphere around each\n')
            f.writelines(f'{x:.3f} {y:.3f} {z:.3f}\n' for x, y, z in colliders)
    print(f'{name}: {len(verts)} vertices, {nop} opaque + {ngl} glass triangles, bounds {mn.round(2)} .. {mx.round(2)}')
    reset()

def seat(x, y, z, back=True, style=DGREY):
    """seat cushion top at y; backrest towards -z"""
    box(x - 0.24, x + 0.24, y - 0.10, y, z - 0.25, z + 0.22, allf('wall5', style))
    if back: hexa([(x - 0.24, y, z - 0.33), (x + 0.24, y, z - 0.33), (x + 0.24, y, z - 0.21), (x - 0.24, y, z - 0.21),
                   (x - 0.22, y + 0.62, z - 0.42), (x + 0.22, y + 0.62, z - 0.42), (x + 0.22, y + 0.62, z - 0.32), (x - 0.22, y + 0.62, z - 0.32)],
                  ('wall5', style))

def wheel(name, r, w, hub_style=GREY, n=24):
    """tyre (tread atlas region) + rim; origin = hub, axle along X"""
    cyl_x(0, 0, 0, r, -w / 2, w / 2, BLACK, n=n, region='tread3', caps=False)
    # sidewalls as rings, rim discs
    for x, sg in ((-w / 2, -1), (w / 2, 1)):
        for i in range(n):
            a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
            ri = r * 0.62
            face([(x, r * math.cos(a0), r * math.sin(a0)), (x, r * math.cos(a1), r * math.sin(a1)),
                  (x, ri * math.cos(a1), ri * math.sin(a1)), (x, ri * math.cos(a0), ri * math.sin(a0))], 'strip', BLACK, (x - sg, 0, 0))
        cyl_x(None, 0, 0, r * 0.62, x - sg * 0.001, x - sg * 0.05, hub_style, n=n, region='strip', caps=True)
        for k in range(6):                                   # wheel nuts / spokes
            a = 2 * math.pi * k / 6
            box(x - sg * 0.06, x - sg * 0.075, 0.18 * r * math.cos(a) - 0.03, 0.18 * r * math.cos(a) + 0.03,
                0.18 * r * math.sin(a) - 0.03, 0.18 * r * math.sin(a) + 0.03, allf('strip', DGREY))
    save(name)

reset()
# ================================================================== wheels
wheel('VhRoverWheel', 0.48, 0.38)
wheel('VhTruckWheel', 0.55, 0.42, hub_style=DGREY)

# ================================================================== Expedition Rover (open-frame explorer)
WX, WZF, WZR, WR = 1.18, 1.30, -1.30, 0.48
# chassis tub
hexa([(-0.92, 0.42, -1.95), (0.92, 0.42, -1.95), (0.92, 0.42, 1.80), (-0.92, 0.42, 1.80),
      (-0.98, 0.80, -2.00), (0.98, 0.80, -2.00), (0.98, 0.80, 1.88), (-0.98, 0.80, 1.88)], ('wall5', DGREY))
# side skirts in the vehicle colour (ACCENT = the game's per-vehicle paint)
for sx in (-1, 1):
    box(sx * 0.98, sx * 1.0, 0.50, 0.95, -0.80, 0.80, {'+x' if sx > 0 else '-x': ('panelA', ACCENT)})
    # fenders over each wheel: angled plates
    for wz in (WZF, WZR):
        hexa([(sx * 0.96, 1.00, wz - 0.62), (sx * 1.40, 1.00, wz - 0.62), (sx * 1.40, 1.00, wz + 0.62), (sx * 0.96, 1.00, wz + 0.62),
              (sx * 0.96, 1.06, wz - 0.50), (sx * 1.40, 1.06, wz - 0.50), (sx * 1.40, 1.06, wz + 0.50), (sx * 0.96, 1.06, wz + 0.50)],
             ('strip', ACCENT))
    # suspension arms to the wheels
    for wz in (WZF, WZR):
        bar((sx * 0.9, 0.55, wz), (sx * (WX - 0.2), WR, wz), 0.08, DGREY)
# hood (sloped) and front bumper with the headlight housings
hexa([(-0.95, 0.80, 0.70), (0.95, 0.80, 0.70), (0.95, 0.80, 1.88), (-0.95, 0.80, 1.88),
      (-0.90, 1.12, 0.75), (0.90, 1.12, 0.75), (0.90, 1.02, 1.82), (-0.90, 1.02, 1.82)],
     {'+y': ('vent5', ACCENT), '+z': ('panelB', DGREY), '+x': ('strip', ACCENT), '-x': ('strip', ACCENT), '-z': ('strip', DGREY)})
box(-1.10, 1.10, 0.55, 0.80, 1.86, 2.02, {'+z': ('tread3', METAL), '+y': ('strip', METAL), '+x': ('strip', METAL), '-x': ('strip', METAL), '-y': ('strip', METAL)})
for x, y, z in LAMP_F: lamp(x, y, z, +1, WHITE, w=0.26, h=0.18)
bar((-0.75, 0.80, 2.02), (-0.75, 1.10, 2.10), 0.06, METAL); bar((0.75, 0.80, 2.02), (0.75, 1.10, 2.10), 0.06, METAL)
bar((-0.78, 1.10, 2.10), (0.78, 1.10, 2.10), 0.06, METAL)                      # bull bar
# dashboard, steering column (driver on +x, like the game's rover seats)
box(-0.85, 0.85, 0.80, 1.15, 0.55, 0.72, {'-z': ('dial', PANEL), '+y': ('strip', BLACK), '+x': ('strip', DGREY), '-x': ('strip', DGREY)})
bar((0.48, 0.95, 0.55), (0.48, 1.10, 0.28), 0.05, BLACK)
cyl_z(0.48, 1.12, 0.17, 0.24, 0.27, BLACK, n=14)
# seats (driver +x, passenger -x)
seat(0.48, 0.54, -0.05); seat(-0.48, 0.54, -0.15)
# windscreen frame + glass
for sx in (-1, 1): bar((sx * 0.9, 1.12, 0.74), (sx * 0.88, 1.75, 0.45), 0.06, DGREY)
bar((-0.88, 1.75, 0.45), (0.88, 1.75, 0.45), 0.06, DGREY)
face([(-0.86, 1.13, 0.73), (0.86, 1.13, 0.73), (0.85, 1.72, 0.47), (-0.85, 1.72, 0.47)], 'plain1', GLASS, (0, 1.4, 0))
face([(-0.86, 1.13, 0.73), (0.86, 1.13, 0.73), (0.85, 1.72, 0.47), (-0.85, 1.72, 0.47)], 'plain1', GLASS, (0, 1.4, 2))
# roll cage
for sx in (-1, 1):
    bar((sx * 0.92, 0.80, -0.75), (sx * 0.86, 1.95, -0.62), 0.08, BLACK)
    bar((sx * 0.86, 1.95, -0.62), (sx * 0.88, 1.75, 0.45), 0.07, BLACK)
    bar((sx * 0.92, 0.80, -1.85), (sx * 0.86, 1.55, -1.70), 0.07, BLACK)
    bar((sx * 0.86, 1.55, -1.70), (sx * 0.86, 1.95, -0.62), 0.07, BLACK)
bar((-0.86, 1.95, -0.62), (0.86, 1.95, -0.62), 0.08, BLACK)
# roof rack with gear (crate, jerry cans) and a light bar
box(-0.82, 0.82, 1.96, 2.00, -0.62, 0.42, {'+y': ('tread3', METAL), '-y': ('strip', DGREY), '+x': ('strip', DGREY), '-x': ('strip', DGREY), '+z': ('strip', DGREY), '-z': ('strip', DGREY)})
box(-0.70, 0.70, 2.00, 2.10, 0.30, 0.40, {'+z': ('lightsSmall', WHITE), '+y': ('strip', BLACK), '-z': ('strip', BLACK), '+x': ('strip', BLACK), '-x': ('strip', BLACK)})
# rear cargo bed: floor, sides, tail lights, spare wheel
box(-0.95, 0.95, 0.80, 0.86, -1.98, -0.80, {'+y': ('tread3', METAL)})
for sx in (-1, 1): box(sx * 0.98, sx * 0.90, 0.80, 1.22, -1.98, -0.80, allf('strip', ACCENT, skip=('-y',)))
box(-0.98, 0.98, 0.80, 1.22, -2.02, -1.94, {'-z': ('wall5', DGREY), '+z': ('strip', DGREY), '+y': ('strip', ACCENT)})
for x, y, z in LAMP_R: lamp(x, y, z, -1, RED, w=0.22, h=0.12, depth=0.08)
box(-0.55, 0.15, 0.86, 1.30, -1.85, -1.20, allf('wall5', PANEL, skip=('-y',)))      # supply crate
box(-0.50, 0.10, 1.10, 1.16, -1.851, -1.85, {'-z': ('caution2', (0, 0))})
box(0.30, 0.75, 0.86, 1.36, -1.70, -1.40, allf('strip', RED, skip=('-y',)))            # jerry cans
box(0.30, 0.75, 0.86, 1.36, -1.35, -1.05, allf('strip', RED, skip=('-y',)))
# underbody
box(-0.7, 0.7, 0.32, 0.42, -1.6, 1.6, allf('strip', BLACK))
cols = [(sx * 0.75, 0.75, z) for sx in (-1, 1) for z in (-1.6, -0.5, 0.6, 1.6)] + [(0, 1.3, 1.4), (0, 1.9, -0.6), (0, 1.0, -1.5)]
save('VhRoverBody', colliders=cols)

# ================================================================== Cargo Truck (cab-forward, box body)
TWX, TR = 1.06, 0.55
# chassis rails
box(-0.70, 0.70, 0.45, 0.68, -2.0, 1.95, allf('strip', BLACK))
# cab: lower body, sloped windscreen, roof
hexa([(-1.05, 0.68, 0.55), (1.05, 0.68, 0.55), (1.05, 0.68, 1.92), (-1.05, 0.68, 1.92),
      (-1.05, 1.40, 0.55), (1.05, 1.40, 0.55), (1.05, 1.40, 1.92), (-1.05, 1.40, 1.92)],
     {'+z': ('panelB', ACCENT), '+x': ('panelA', ACCENT), '-x': ('panelA', ACCENT), '-z': ('strip', ACCENT), '-y': ('strip', DGREY)})
# windscreen + side windows (glass, both faces) inside a frame
F = 0.07
for sx in (-1, 1):
    bar((sx * 1.02, 1.40, 1.88), (sx * 0.98, 2.35, 1.55), F, ACCENT)               # A pillars
    bar((sx * 1.02, 1.40, 0.57), (sx * 1.0, 2.35, 0.57), F, ACCENT)                 # B pillars
    bar((sx * 1.02, 1.40, 1.88), (sx * 1.02, 1.40, 0.57), F, ACCENT)
    for dx in (0.0, 0.02):
        x = sx * (1.0 - dx)
        face([(x, 1.42, 1.84), (x, 1.42, 0.60), (x, 2.32, 0.60), (x, 2.32, 1.56)], 'plain1', GLASS, (0, 1.8, 1.2))
        face([(x, 1.42, 1.84), (x, 1.42, 0.60), (x, 2.32, 0.60), (x, 2.32, 1.56)], 'plain1', GLASS, (sx * 3, 1.8, 1.2))
face([(-0.98, 1.42, 1.86), (0.98, 1.42, 1.86), (0.96, 2.33, 1.56), (-0.96, 2.33, 1.56)], 'plain1', GLASS, (0, 1.8, 0.5))
face([(-0.98, 1.42, 1.86), (0.98, 1.42, 1.86), (0.96, 2.33, 1.56), (-0.96, 2.33, 1.56)], 'plain1', GLASS, (0, 1.8, 3.0))
hexa([(-1.04, 2.35, 0.52), (1.04, 2.35, 0.52), (1.04, 2.35, 1.58), (-1.04, 2.35, 1.58),
      (-1.0, 2.48, 0.55), (1.0, 2.48, 0.55), (1.0, 2.45, 1.50), (-1.0, 2.45, 1.50)], ('wall5', ACCENT))
box(-0.7, 0.7, 2.45, 2.55, 1.20, 1.40, {'+z': ('lightsSmall', AMBER), '+y': ('strip', BLACK), '-z': ('strip', BLACK), '+x': ('strip', BLACK), '-x': ('strip', BLACK)})
# cab back wall (inside) and interior
box(-1.0, 1.0, 1.04, 2.35, 0.52, 0.57, {'+z': ('intwall', PANEL), '-z': ('strip', DGREY)})
box(-0.98, 0.98, 1.40, 1.72, 1.55, 1.82, {'-z': ('dial', PANEL), '+y': ('strip', BLACK)})
bar((0.48, 1.55, 1.55), (0.48, 1.78, 1.25), 0.05, BLACK); cyl_z(0.48, 1.80, 0.18, 1.20, 1.23, BLACK, n=14)
# 1.1.0: the cab floor sits lower (inside the lower body) so you sit IN the seat under the roof: cushion 1.36,
# floor 1.08 (like the game's rover: cushion 0.29 m above the floor), roof inside at 2.35
box(-1.0, 1.0, 1.04, 1.08, 0.57, 1.86, {'+y': ('tread3', DGREY)})
for sx in (-1, 1): box(sx * 0.97, sx * 1.0, 1.04, 1.40, 0.57, 1.86, {'-x' if sx > 0 else '+x': ('strip', DGREY)})   # inner side walls
box(-0.98, 0.98, 1.04, 1.40, 1.80, 1.86, {'-z': ('strip', DGREY)})                                               # footwell front
for sx in (-1, 1):
    x = sx * 0.45
    box(x - 0.18, x + 0.18, 1.08, 1.26, 0.78, 1.10, allf('strip', BLACK, skip=('-y',)))                       # seat bases
seat(0.45, 1.36, 0.95); seat(-0.45, 1.36, 0.95)
# grille, bumper, headlights at the game's light positions, steps
box(-0.80, 0.80, 0.80, 1.30, 1.92, 1.95, {'+z': ('vent5', DGREY)})
box(-1.12, 1.12, 0.48, 0.80, 1.90, 2.05, {'+z': ('tread3', METAL), '+y': ('strip', METAL), '+x': ('strip', METAL), '-x': ('strip', METAL), '-y': ('strip', DGREY)})
for x, y, z in LAMP_F: lamp(x, y, z, +1, WHITE, w=0.24, h=0.16)
for sx in (-1, 1): box(sx * 1.05, sx * 1.15, 0.55, 0.62, 0.62, 1.00, allf('tread3', METAL))
# cargo box
hexa([(-1.10, 0.70, -2.02), (1.10, 0.70, -2.02), (1.10, 0.70, 0.45), (-1.10, 0.70, 0.45),
      (-1.10, 2.70, -2.02), (1.10, 2.70, -2.02), (1.10, 2.70, 0.45), (-1.10, 2.70, 0.45)],
     {'+x': ('wall5', PANEL), '-x': ('wall5', PANEL), '+y': ('vent5', GREY), '+z': ('strip', DGREY), '-z': ('wall5screen', PANEL), '-y': ('strip', DGREY)})
for sx in (-1, 1):                                                         # coloured band + corner posts
    box(sx * 1.10, sx * 1.115, 1.55, 1.85, -1.95, 0.40, {'+x' if sx > 0 else '-x': ('strip', ACCENT)})
    for z in (-2.02, 0.45):
        box(sx * 1.13, sx * 1.04, 0.70, 2.72, z - 0.05, z + 0.05, allf('strip', DGREY))
box(-0.9, 0.9, 0.95, 1.05, -2.03, -2.02, {'-z': ('caution2', (0, 0))})
box(-1.05, 1.05, 0.50, 0.72, -2.08, -1.96, allf('tread3', METAL, skip=('+y',)))        # rear bumper
for x, y, z in LAMP_R: lamp(x, y, z, -1, RED, w=0.20, h=0.12, depth=0.06)
# fuel tank + battery box between the axles
for sx in (-1, 1): box(sx * 0.72, sx * 1.0, 0.50, 0.82, -0.55, 0.35, allf('strip', DGREY))
# collision: chassis and cargo box only. 1.1.0 removed the point inside the cab (0, 2.3, 1.0) and moved the two
# cab-side points down to the chassis, so nothing pushes you up out of the seat; the cargo box keeps its points.
cols = [(sx * 0.85, 1.0, z) for sx in (-1, 1) for z in (-1.8, -0.7)] + [(sx * 0.85, 0.6, z) for sx in (-1, 1) for z in (0.6, 1.7)] \
       + [(sx * 0.8, 2.2, z) for sx in (-1, 1) for z in (-1.7, -0.3)]
save('VhTruckBody', colliders=cols)

# ================================================================== Hover Bike (twin-nacelle hover sled)
HB = 0.55                                    # body underside height: it floats this high
# central hull: tapered nose, saddle, tail
hexa([(-0.40, HB, -1.70), (0.40, HB, -1.70), (0.30, HB + 0.05, 1.60), (-0.30, HB + 0.05, 1.60),
      (-0.45, 0.98, -1.80), (0.45, 0.98, -1.80), (0.25, 0.95, 1.85), (-0.25, 0.95, 1.85)],
     {'+y': ('vent5', ACCENT), '+x': ('panelA', ACCENT), '-x': ('panelA', ACCENT), '+z': ('strip', DGREY), '-z': ('wall5screen', DGREY), '-y': ('strip', DGREY)})
# nose cone / windscreen
hexa([(-0.25, 0.95, 0.70), (0.25, 0.95, 0.70), (0.22, 0.95, 1.60), (-0.22, 0.95, 1.60),
      (-0.18, 1.30, 0.75), (0.18, 1.30, 0.75), (0.08, 1.02, 1.55), (-0.08, 1.02, 1.55)], ('strip', DGREY))
face([(-0.18, 1.30, 0.75), (0.18, 1.30, 0.75), (0.16, 1.55, 0.55), (-0.16, 1.55, 0.55)], 'plain1', GLASS, (0, 1.0, 0.0))
face([(-0.18, 1.30, 0.75), (0.18, 1.30, 0.75), (0.16, 1.55, 0.55), (-0.16, 1.55, 0.55)], 'plain1', GLASS, (0, 2.0, 2.0))
# saddle (rider + passenger, centre line) and handlebars
box(-0.24, 0.24, 0.98, 1.08, -1.05, 0.40, allf('wall5', BLACK, skip=('-y',)))
hexa([(-0.22, 1.08, -1.05), (0.22, 1.08, -1.05), (0.22, 1.08, -0.92), (-0.22, 1.08, -0.92),
      (-0.20, 1.40, -1.12), (0.20, 1.40, -1.12), (0.20, 1.40, -1.02), (-0.20, 1.40, -1.02)], ('wall5', BLACK))
bar((0, 1.0, 0.70), (0, 1.32, 0.52), 0.06, BLACK); bar((-0.42, 1.34, 0.50), (0.42, 1.34, 0.50), 0.05, BLACK)
for sx in (-1, 1): box(sx * 0.42 - 0.05, sx * 0.42 + 0.05, 1.30, 1.38, 0.44, 0.56, allf('strip', DGREY))
box(-0.12, 0.12, 1.30, 1.36, 0.58, 0.70, {'+y': ('dial', PANEL)})
# side nacelles: lamps in front at the game's headlight positions, tail lights at the back
for sx in (-1, 1):
    x = sx * 0.94
    cyl_z(x, 1.0, 0.20, -1.75, 1.70, ACCENT, n=14, region='strip', caps=False)
    cyl_z(x, 1.0, 0.20, 1.70, 1.78, DGREY, n=14, r1=0.17)
    box(x - 0.13, x + 0.13, 0.92, 1.08, 1.76, 1.82, {'+z': ('plain1', WHITE), '+y': ('strip', BLACK), '-y': ('strip', BLACK), '+x': ('strip', BLACK), '-x': ('strip', BLACK)})
    cyl_z(x, 1.0, 0.18, -1.88, -1.75, DGREY, n=14, r1=0.21)
    box(x - 0.10, x + 0.10, 1.07, 1.17, -1.92, -1.88, {'-z': ('plain1', RED)})
    # struts to the hull and hover emitters underneath (glowing strips)
    bar((sx * 0.40, 0.85, 0.6), (x, 0.95, 0.6), 0.09, DGREY); bar((sx * 0.40, 0.85, -1.0), (x, 0.95, -1.0), 0.09, DGREY)
    box(x - 0.12, x + 0.12, 0.74, 0.80, -1.4, 1.3, {'-y': ('plain1', WHITE), '+x': ('strip', BLACK), '-x': ('strip', BLACK)})
    # fins at the back
    hexa([(x - 0.03, 1.15, -1.75), (x + 0.03, 1.15, -1.75), (x + 0.03, 1.15, -1.20), (x - 0.03, 1.15, -1.20),
          (x - 0.02, 1.55, -1.85), (x + 0.02, 1.55, -1.85), (x + 0.02, 1.25, -1.55), (x - 0.02, 1.25, -1.55)], ('strip', DGREY))
# hull hover emitters
box(-0.25, 0.25, HB - 0.03, HB, -1.4, 1.3, {'-y': ('plain1', WHITE)})
cols = [(0, 0.8, z) for z in (-1.5, -0.6, 0.3, 1.2)] + [(sx * 0.94, 1.0, z) for sx in (-1, 1) for z in (-1.5, 0.0, 1.5)]
save('VhHoverBody', colliders=cols)
