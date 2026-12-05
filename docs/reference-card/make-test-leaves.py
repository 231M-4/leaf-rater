#!/usr/bin/env python3
"""Builds LeafRater-test-leaves-v1.pdf: a healthy and a diseased synthetic leaf with exactly known areas.

Vector only (no images), so the printed areas follow the geometry below. Run: python3 make-test-leaves.py
Expected areas are geometric. Printers spread ink by roughly 0.05-0.1 mm, which makes small dark spots read larger.
"""
import math, json

MM = 72 / 25.4                      # PDF points per mm
PW, PH = 210.0, 297.0               # A4 in mm; all content stays inside 180 x 250 mm so it also fits US Letter

# ---------- colours: CIELAB targets -> sRGB ----------
def lab2rgb(L, a, b):
    fy = (L + 16) / 116; fx = fy + a / 500; fz = fy - b / 200
    finv = lambda t: t ** 3 if t ** 3 > 0.008856 else (t - 16 / 116) / 7.787
    X, Y, Z = 0.95047 * finv(fx), finv(fy), 1.08883 * finv(fz)
    r = 3.2406 * X - 1.5372 * Y - 0.4986 * Z; g = -0.9689 * X + 1.8758 * Y + 0.0415 * Z; bl = 0.0557 * X - 0.2040 * Y + 1.0570 * Z
    enc = lambda v: max(0.0, min(1.0, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    return tuple(round(enc(v), 4) for v in (r, g, bl))

HEALTHY = lab2rgb(40, -22, 28)      # close to the real control leaf (L* 37-39, a* -20, b* 23-32)
VEIN = lab2rgb(56, -20, 36)
CHLOROTIC = lab2rgb(76, -4, 62)
NECROTIC = lab2rgb(30, 9, 17)

# ---------- leaf outline (mm, leaf coordinates: y along the leaf from base 0 to tip L, x across) ----------
L, WMAX, N = 110.0, 70.0, 400
def half(s):  # s in [0,1]
    return math.sin(math.pi * s) ** 0.75 * (1 - 0.3 * s)
peak = max(half(i / 2000) for i in range(2001))
outline = [(WMAX / 2 * half(i / N) / peak, L * i / N) for i in range(N + 1)]
outline = outline + [(-x, y) for (x, y) in reversed(outline[1:-1])]
def poly_area(P):
    return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
def halfwidth_at(y):
    s = y / L
    return WMAX / 2 * half(s) / peak if 0 <= s <= 1 else 0
LEAF_AREA = poly_area(outline)

# ---------- lesions on the diseased leaf ----------
# necrotic core of diameter d with a 1.0 mm chlorotic halo; necrotic-only spots; chlorotic blotches (ellipses)
HALO = 1.0
haloed = [(-14, 30, 6), (14, 46, 4), (-8, 60, 4), (18, 66, 3), (-20, 48, 3), (4, 84, 2), (-8, 92, 2)]  # (x, y, d)
necrotic_only = [(10, 24, 5), (-2, 40, 2.5)]
chlorotic_patches = [(22, 36, 5, 3.5), (-18, 74, 4, 2.5), (4, 96, 3, 2)]  # (x, y, semi-axis a, semi-axis b)

shapes = [(x, y, d / 2 + HALO) for x, y, d in haloed] + [(x, y, d / 2) for x, y, d in necrotic_only] + [(x, y, max(a, b)) for x, y, a, b in chlorotic_patches]
for i, (x, y, r) in enumerate(shapes):   # checks: inside the leaf with 3 mm to spare, 3 mm between shapes
    assert abs(x) + r + 3 <= halfwidth_at(y) and abs(x) + r + 3 <= halfwidth_at(y - r) and abs(x) + r + 3 <= halfwidth_at(y + r), (x, y, r)
    for (x2, y2, r2) in shapes[i + 1:]:
        assert math.hypot(x - x2, y - y2) >= r + r2 + 3, ((x, y), (x2, y2))

nec = sum(math.pi * (d / 2) ** 2 for _, _, d in haloed) + sum(math.pi * (d / 2) ** 2 for _, _, d in necrotic_only)
chl = sum(math.pi * ((d / 2 + HALO) ** 2 - (d / 2) ** 2) for _, _, d in haloed) + sum(math.pi * a * b for _, _, a, b in chlorotic_patches)
key = {
    'leaf_area_mm2': round(LEAF_AREA, 1),
    'diseased': {'necrotic_mm2': round(nec, 2), 'chlorotic_mm2': round(chl, 2),
                 'pct_necrotic': round(100 * nec / LEAF_AREA, 3), 'pct_chlorotic': round(100 * chl / LEAF_AREA, 3), 'pct_diseased': round(100 * (nec + chl) / LEAF_AREA, 3),
                 'lesions_necrotic_plus_1mm_halo': len(haloed) + len(necrotic_only), 'lesions_necrotic_only': len(haloed) + len(necrotic_only),
                 'lesion_areas_mm2_core_plus_halo': sorted([round(math.pi * (d / 2 + HALO) ** 2, 2) for _, _, d in haloed] + [round(math.pi * (d / 2) ** 2, 2) for _, _, d in necrotic_only], reverse=True)},
    'healthy': {'pct_diseased': 0.0},
}

# ---------- PDF drawing ----------
ops = []
def rg(c): ops.append('%.4f %.4f %.4f rg' % c)
def RG(c): ops.append('%.4f %.4f %.4f RG' % c)
def P(x, y): return '%.3f %.3f' % (x * MM, (PH - y) * MM)   # mm, y down on the page
def polygon(pts):
    ops.append(P(*pts[0]) + ' m'); ops.extend(P(*p) + ' l' for p in pts[1:]); ops.append('h f')
def ellipse(cx, cy, a, b):
    k = 0.5522847498
    ops.append(P(cx + a, cy) + ' m')
    for (x1, y1, x2, y2, x3, y3) in [(cx + a, cy + k * b, cx + k * a, cy + b, cx, cy + b), (cx - k * a, cy + b, cx - a, cy + k * b, cx - a, cy),
                                     (cx - a, cy - k * b, cx - k * a, cy - b, cx, cy - b), (cx + k * a, cy - b, cx + a, cy - k * b, cx + a, cy)]:
        ops.append('%s %s %s c' % (P(x1, y1), P(x2, y2), P(x3, y3)))
    ops.append('h f')
def line(x1, y1, x2, y2, w):
    ops.append('%.3f w %s m %s l S' % (w * MM, P(x1, y1), P(x2, y2)))
def text(x, y, s, size=9, bold=False):
    s = s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
    ops.append('BT /%s %.1f Tf %s Td (%s) Tj ET' % ('F2' if bold else 'F1', size, P(x, y), s))

def draw_leaf(ox, oy, diseased):
    # leaf base at the bottom, tip at the top; page point = (ox + x, oy - y)
    tp = lambda x, y: (ox + x, oy - y)
    rg(HEALTHY); polygon([tp(x, y) for x, y in outline])
    RG(VEIN); ops.append('1 J')
    line(*tp(0, 0), *tp(0, L - 4), 0.9)
    for y0 in (18, 32, 46, 60, 74, 88):
        for sgn in (-1, 1):
            hw = halfwidth_at(y0 + 12)
            line(*tp(0, y0), *tp(sgn * 0.8 * hw, y0 + 12), 0.45)
    if diseased:
        for x, y, d in haloed:
            rg(CHLOROTIC); ellipse(*tp(x, y), d / 2 + HALO, d / 2 + HALO)
            rg(NECROTIC); ellipse(*tp(x, y), d / 2, d / 2)
        rg(NECROTIC)
        for x, y, d in necrotic_only: ellipse(*tp(x, y), d / 2, d / 2)
        rg(CHLOROTIC)
        for x, y, a, b in chlorotic_patches: ellipse(*tp(x, y), a, b)

BLACK = (0, 0, 0)
rg(BLACK)
text(15, 22, 'Leaf Rater test leaves v1', 14, True)
text(15, 29, 'Print at 100 % / Actual size, in colour, on plain matte paper. The line below must measure 100 mm.', 8.5)
text(15, 34, 'Lay the reference card on this sheet next to one leaf, so card and leaf are in the same plane. Photograph from about 20-30 cm.', 8.5)
RG(BLACK); line(15, 40, 115, 40, 0.3)
for k in range(11): line(15 + 10 * k, 40, 15 + 10 * k, 37.5 if k % 5 else 36.5, 0.3)
text(15, 44.5, '0', 7); text(62.5, 44.5, '50', 7); text(110, 44.5, '100 mm', 7)

LEFT, RIGHT, BASE = 15 + WMAX / 2 + 3, 210 - 15 - WMAX / 2 - 3, 182
draw_leaf(LEFT, BASE, False); draw_leaf(RIGHT, BASE, True)
rg(BLACK)
text(LEFT - 18, BASE + 7, 'H  healthy control', 9, True)
text(RIGHT - 18, BASE + 7, 'D  diseased', 9, True)

d = key['diseased']
lines = [
    ('Expected values (geometry; both leaves have the same outline)', True),
    ('Leaf area: %.0f mm2 each.' % key['leaf_area_mm2'], False),
    ('H: 0 % diseased.', False),
    ('D: necrotic %.1f mm2 (%.2f %%), chlorotic %.1f mm2 (%.2f %%), diseased %.2f %% of leaf area.' % (d['necrotic_mm2'], d['pct_necrotic'], d['chlorotic_mm2'], d['pct_chlorotic'], d['pct_diseased']), False),
    ('D lesions: %d necrotic spots, 7 of them with a 1.0 mm chlorotic halo (cores 6, 4, 4, 3, 3, 2, 2 mm), 2 without (5 and 2.5 mm).' % d['lesions_necrotic_only'], False),
    ('Lesion count %d with either lesion definition. The 3 yellow blotches are chlorotic tissue but not lesions (no necrotic core).' % d['lesions_necrotic_plus_1mm_halo'], False),
    ('Ink spread makes small dark spots print slightly larger than drawn (about 0.1 mm around each edge on the disc sheet).', False),
]
y = 200
for s, b in lines:
    text(15, y, s, 8.5 if not b else 9, b); y += 5.2

content = '\n'.join(ops).encode('latin-1')
objs = [
    b'<< /Type /Catalog /Pages 2 0 R >>',
    b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    ('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.2f %.2f] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>' % (PW * MM, PH * MM)).encode(),
    b'<< /Length %d >>\nstream\n' % len(content) + content + b'\nendstream',
    b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
    b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>',
]
out = bytearray(b'%PDF-1.4\n'); offs = []
for i, o in enumerate(objs):
    offs.append(len(out)); out += b'%d 0 obj\n' % (i + 1) + o + b'\nendobj\n'
xref = len(out)
out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % o for o in offs)
out += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xref)
open('LeafRater-test-leaves-v1.pdf', 'wb').write(out)
json.dump(key, open('LeafRater-test-leaves-v1.json', 'w'), indent=1)
print(json.dumps(key, indent=1)); print('colours', {'healthy': HEALTHY, 'vein': VEIN, 'chlorotic': CHLOROTIC, 'necrotic': NECROTIC})
