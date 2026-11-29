#!/usr/bin/env python3
"""v1.1 (personal build): the turn pictures and lane arrows drawn after the navigation app's look, as whole polygons for the HUD.

    python3 tools/hud_art.py src/hudart.h [sheet.png]

The drawings are in tools/art: big2.py (turn pictures, 158 x 158 design box), digits.py (roundabout exit numbers), lanes3.py (lane
arrows, 34 x 38 cells). Each picture is drawn at 16 sub-units per 6WA box unit (the head unit's box is 100 units; the cluster box
hud_box_1 is 158 px), its outline traced (cv2), simplified to a fraction of a pixel and cut into simple polygons the HUDTerminal
takes (no holes, at most 96 points). hud.h maps those sub-units into each terminal's box itself (hud_box_1, hud_box_2, the lane
rows), so the cluster gets them at its own pixels instead of whole box units. The optional sheet draws the tables back as the
polygons say (a check that nothing was lost)."""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent / 'art'))
import big2  # noqa: E402
import digits  # noqa: E402
import lanes3  # noqa: E402

F = 16                 # sub-units per box unit (turn pictures) / per pixel (lane cells)
BOX = 100 * F          # the 6WA box in sub-units
KF = BOX / big2.B      # render scale: sub-units per design pixel
EPS = 1.5              # simplification, sub-units (about 0.15 px on the cluster)
MAXP = 96              # points per polygon (the cluster takes up to 99)
G = big2.G


class Layer:
    """an ImageDraw stand-in drawing only one tone: 'white' (fill 255), 'grey' (fill G); fill 0 (cut-outs) always"""

    def __init__(self, im, tone):
        self.d, self.tone = ImageDraw.Draw(im), tone

    def _f(self, fill):
        if fill == 0:
            return 0
        if (fill == 255) == (self.tone == 'white'):
            return 255
        return None

    def polygon(self, p, fill=255, **kw):
        f = self._f(fill)
        if f is not None:
            self.d.polygon(p, fill=f)

    def ellipse(self, b, fill=255, **kw):
        f = self._f(fill)
        if f is not None:
            self.d.ellipse(b, fill=f)

    def rectangle(self, b, fill=255, **kw):
        f = self._f(fill)
        if f is not None:
            self.d.rectangle(b, fill=f)


def extra(kind, dr, k):
    S = big2.S * (0.78 if kind == 'ferry' else 1)
    if kind == 'dest':
        cx, cy, r = 300, 300, 1.9 * S
        dr.polygon([((cx - r * 0.86) * k, (cy + r * 0.5) * k), ((cx + r * 0.86) * k, (cy + r * 0.5) * k), (cx * k, (cy + 3.4 * S) * k)], fill=255)
        big2.dot(dr, cx, cy, r, k)
        big2.dot(dr, cx, cy, 0.75 * S, k, 0)
    elif kind == 'ferry':
        x, y = 300, 300
        P = [(x - 3.6 * S, y), (x + 3.6 * S, y), (x + 2.7 * S, y + 1.6 * S), (x - 2.7 * S, y + 1.6 * S)]
        dr.polygon([(a * k, b * k) for a, b in big2.rounded(P, {0, 1, 2, 3}, big2.RC)], fill=255)
        P = [(x - 2.2 * S, y - 0.25 * S), (x - 2.2 * S, y - 1.7 * S), (x + 2.2 * S, y - 1.7 * S), (x + 2.2 * S, y - 0.25 * S)]
        dr.polygon([(a * k, b * k) for a, b in big2.rounded(P, {1, 2}, big2.RC * 2)], fill=255)
        dr.rectangle([(x - 0.9 * S) * k, (y - 2.9 * S) * k, (x + 0.1 * S) * k, (y - 1.7 * S) * k], fill=255)
        for i in (-1, 0, 1):
            dr.rectangle([(x + i * 1.3 * S - 0.4 * S) * k, (y - 1.3 * S) * k, (x + i * 1.3 * S + 0.4 * S) * k, (y - 0.7 * S) * k], fill=0)
        w = big2.T(x - 3.6 * S, y + 2.6 * S, 60)
        for i in range(4):
            w.fwd(1.0 * S).arc(0.4 * S, 60).fwd(1.0 * S).arc(0.4 * S, -60)
        big2.stroke(dr, w.p, k, 255, w=0.45 * S, cap=True)


def draw_kind(kind, dr, k, arg=None):
    if kind in ('dest', 'ferry'):
        extra(kind, dr, k)
    elif kind == 'rbn':
        big2.rb(dr, k, arg)
    else:
        big2.draw(kind, dr, k)


# iAP2 maneuver type -> (drawing, mirrored); roundabouts (6, 7, 19, 28..46) come from the ring table
TURN = {0: ('straight', 0), 1: ('right', 1), 2: ('right', 0), 3: ('straight', 0), 4: ('uturn', 0), 5: ('straight', 0), 8: ('exit', 0),
        9: ('onramp', 0), 10: ('dest', 0), 11: ('start', 0), 12: ('arrive', 0), 13: ('keep', 1), 14: ('keep', 0), 15: ('ferry', 0),
        16: ('ferry', 0), 17: ('ferry', 0), 18: ('uturn', 0), 20: ('right', 1), 21: ('right', 0), 22: ('exit', 1), 23: ('exit', 0),
        24: ('arrive_r', 1), 25: ('arrive_r', 0), 26: ('uturn', 0), 27: ('dest', 0), 47: ('sharp', 1), 48: ('sharp', 0),
        49: ('slight', 1), 50: ('slight', 0), 51: ('straight', 0), 52: ('keep', 1), 53: ('keep', 0)}
RB_ANGLES = list(range(-150, 151, 15)) + [-140]   # exit angles (degrees, 0 straight on, 90 right); -140: the U-turn's (19)


def render_turn(kind, mirror=False, arg=None):
    """-> {'white': mask, 'grey': mask} in the 1600 x 1600 box, and the shift that put design (x, y) at (x*KF + sx, y*KF + sy)"""
    n = int(600 * KF)
    ims = {}
    for tone in ('white', 'grey'):
        im = Image.new('L', (n, n), 0)
        draw_kind(kind, Layer(im, tone), KF, arg)
        ims[tone] = np.array(im) > 127
    both = ims['white'] | ims['grey']
    ys, xs = np.nonzero(both)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    w, h = x1 - x0, y1 - y0
    assert w <= BOX and h <= BOX, (kind, w, h)
    ox, oy = (BOX - w) // 2, (BOX - h) // 2
    out = {}
    for tone, m in ims.items():
        c = m[y0:y1, x0:x1]
        if mirror:
            c = c[:, ::-1]
        b = np.zeros((BOX, BOX), bool)
        b[oy:oy + h, ox:ox + w] = c
        out[tone] = b
    return out, (ox - x0, oy - y0)


def render_number(n):
    """the exit number around design (300, 300), as offsets in sub-units from that point"""
    k = KF
    size = int(160 * KF)
    im = Image.new('L', (size, size), 0)
    dr = ImageDraw.Draw(im)
    # drawn around (80, 80) of a small canvas, then the offsets are taken from that centre
    digits.number(dr, n, 80, 80, (1.5 if n < 10 else 1.15) * big2.S, k)
    return np.array(im) > 127, 80 * k


def polys_of(mask, maxp=MAXP, eps=None):
    """simple polygons (no holes, at most maxp points) covering the mask: [(x, y), ...] in mask pixels"""
    out = []
    n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)
    global EPS
    keep = EPS
    if eps:
        EPS = eps
    try:
        for i in range(1, n):
            comp = lab == i
            out += comp_polys(comp, maxp, 0)
    finally:
        EPS = keep
    return out


def comp_polys(comp, maxp, depth):
    m = comp.astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if not cs:
        return []
    holes = [c for c, hh in zip(cs, hier[0]) if hh[3] >= 0]
    small = [c for c in holes if cv2.contourArea(c) < 200 or np.ptp(c[:, 0, 0]) < 8 or depth > 30]
    if small:  # specks: filled
        comp = comp.copy()
        m2 = comp.astype(np.uint8)
        cv2.drawContours(m2, small, -1, 1, -1)
        return comp_polys(m2 > 0, maxp, depth + 1)
    if holes:  # cut through the first hole's middle, the halves overlapping by 2 sub-units
        hx = int(round(holes[0][:, 0, 0].mean()))
        return split(comp, hx, maxp, depth)
    outer = max(cs, key=cv2.contourArea)
    ap = cv2.approxPolyDP(outer, EPS, True)[:, 0, :]
    if len(ap) > maxp or depth > 12 and len(ap) > maxp:
        ys, xs = np.nonzero(comp)
        if xs.max() - xs.min() >= ys.max() - ys.min():
            return split(comp, (xs.min() + xs.max()) // 2, maxp, depth)
        return split(comp, (ys.min() + ys.max()) // 2, maxp, depth, axis=0)
    return [[(int(x), int(y)) for x, y in ap]]


def split(comp, c, maxp, depth, axis=1):
    a = comp.copy()
    b = comp.copy()
    if axis == 1:
        a[:, c + 2:] = False
        b[:, :c - 1] = False
    else:
        a[c + 2:, :] = False
        b[:c - 1, :] = False
    out = []
    for part in (a, b):
        n, lab = cv2.connectedComponents(part.astype(np.uint8), connectivity=8)
        for i in range(1, n):
            out += comp_polys(lab == i, maxp, depth + 1)
    return out


def area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


class Tables:
    def __init__(self):
        self.pts, self.polys = [], []

    def pic(self, layers):
        """layers: [(tone, [poly, ...])] (grey first) -> (first poly, count)"""
        first = len(self.polys)
        for tone, ps in layers:
            for p in ps:
                if len(p) < 3 or abs(area2(p)) < 4:
                    continue
                self.polys.append((len(self.pts), len(p), tone))
                self.pts += p
        return first, len(self.polys) - first


def main(out, sheet=None):
    T = Tables()
    box = (70 * F, 20 * F)
    turn = {}
    for t, (kind, mir) in TURN.items():
        m, _ = render_turn(kind, bool(mir))
        lay = [(1, [[(x + box[0], y + box[1]) for x, y in p] for p in polys_of(m['grey'])]),
               (0, [[(x + box[0], y + box[1]) for x, y in p] for p in polys_of(m['white'])])]
        turn[t] = T.pic(lay)
    rb, rbc = [], []
    for a in RB_ANGLES:
        m, (sx, sy) = render_turn('rbn', False, a)
        lay = [(1, [[(x + box[0], y + box[1]) for x, y in p] for p in polys_of(m['grey'])]),
               (0, [[(x + box[0], y + box[1]) for x, y in p] for p in polys_of(m['white'])])]
        rb.append(T.pic(lay))
        rbc.append((int(round(300 * KF + sx)) + box[0], int(round(300 * KF + sy)) + box[1]))
    num = [(0, 0)]
    for n in range(1, 20):
        m, c = render_number(n)
        cc = int(round(c))
        num.append(T.pic([(0, [[(x - cc, y - cc) for x, y in p] for p in polys_of(m)])]))
    lanes = []
    kinds = [('u', ['', 'u']), ('l', ['', 'l']), ('l~', ['', 'r']), ('x', ['', 'x']), ('x~', ['', 'x']), ('s', ['', 's']),
             ('ul', ['', 'u', 'l']), ('us', ['', 'u', 's']), ('uls', ['', 'u', 'l', 's']), ('ls', ['', 'l', 's']),
             ('ls~', ['', 's', 'r']), ('lsr', ['', 'l', 's', 'r']), ('lr', ['', 'l', 'r'])]
    for kind, gos in kinds:
        for go in gos:
            ls = lanes3.layers(kind, go)
            lay = []
            for tone, ps in ls:
                im = Image.new('L', (lanes3.W * F, lanes3.H * F), 0)
                d = ImageDraw.Draw(im)
                for p in ps:
                    d.polygon([(x * F, y * F) for x, y in p], fill=255)
                lay.append((tone, polys_of(np.array(im) > 127, eps=3.0)))  # 0.19 px
            lay.sort(key=lambda v: -v[0])  # grey (1) first
            lanes.append((kind, go, T.pic(lay)))
    w = []
    w.append('// generated by tools/hud_art.py (v1.1, personal build): the turn pictures and lane arrows after the navigation app\'s look')
    w.append('// (drawings in tools/art). Points in 1/%d of a 6WA box unit (turn pictures, box (70,20)-(170,120)) or of a lane cell pixel' % F)
    w.append('// (34 x 38 cells): hud.h maps them into each terminal\'s box. Do not edit by hand.')
    w.append('#pragma once')
    w.append('namespace hud {')
    w.append('namespace art {')
    w.append('const int kF = %d;' % F)
    w.append('struct Poly {')
    w.append('  unsigned short at;  // first point in kPts (x, y pairs)')
    w.append('  unsigned char n, tone;  // points; 0 the route (white), 1 the context (grey)')
    w.append('};')
    w.append('struct Pic {')
    w.append('  unsigned short at, n;  // polygons kPolys[at .. at + n)')
    w.append('};')
    flat = [v for p in T.pts for v in p]
    w.append('const short kPts[%d] = {' % len(flat))
    for i in range(0, len(flat), 24):
        w.append('  ' + ', '.join(str(v) for v in flat[i:i + 24]) + ',')
    w.append('};')
    w.append('const Poly kPolys[%d] = {' % len(T.polys))
    for i in range(0, len(T.polys), 8):
        w.append('  ' + ' '.join('{%d, %d, %d},' % p for p in T.polys[i:i + 8]))
    w.append('};')
    w.append('// by iAP2 maneuver type 0..53; n = 0: a roundabout (kRb) or none')
    w.append('const Pic kTurn[54] = {')
    w.append('  ' + ' '.join('{%d, %d},' % turn.get(t, (0, 0)) for t in range(54)))
    w.append('};')
    w.append('const int kRbN = %d;' % len(RB_ANGLES))
    w.append('const short kRbAngle[kRbN] = {%s};' % ', '.join(str(a) for a in RB_ANGLES))
    w.append('const Pic kRb[kRbN] = {%s};' % ' '.join('{%d, %d},' % p for p in rb))
    w.append('const short kRbCentre[kRbN][2] = {%s};  // where the exit number goes' % ' '.join('{%d, %d},' % c for c in rbc))
    w.append('const Pic kNumber[20] = {%s};  // around the ring\'s centre' % ' '.join('{%d, %d},' % p for p in num))
    w.append('// lane cells: kind (u l x s and combinations; "~" mirrored), the way to take ("" none)')
    w.append('struct LaneCell {')
    w.append('  const char *kind, *go;')
    w.append('  Pic pic;')
    w.append('};')
    w.append('const int kLaneCellN = %d;' % len(lanes))
    w.append('const LaneCell kLaneCell[kLaneCellN] = {')
    for kind, go, p in lanes:
        w.append('  {"%s", "%s", {%d, %d}},' % (kind, go, p[0], p[1]))
    w.append('};')
    w.append('const int kLaneW = %d, kLaneH = %d;  // a cell in pixels' % (lanes3.W, lanes3.H))
    w.append('}  // namespace art')
    w.append('}  // namespace hud')
    Path(out).write_text('\n'.join(w) + '\n')
    npts = [n for _, n, _ in T.polys]
    print('%d polygons, %d points (largest %d); turn pictures: %s' % (len(T.polys), len(T.pts), max(npts),
          ' '.join('%d:%d' % (t, turn[t][1]) for t in sorted(turn))))
    if sheet:
        draw_sheet(T, turn, rb, rbc, num, lanes, sheet)


def draw_sheet(T, turn, rb, rbc, num, lanes, path):
    """the tables drawn back at the cluster's 158 px (turn pictures) and 1:1 (lanes), as the polygons say"""
    sc = 158 / BOX
    cw, chh = 168, 168
    cols = 9
    items = [(t, turn[t], None) for t in sorted(turn)]
    for i, a in enumerate(RB_ANGLES):
        items.append(('rb%d' % a, rb[i], (rbc[i], num[min(19, i % 19 + 1)])))
    rows = (len(items) + cols - 1) // cols
    lrows = (len(lanes) + 17) // 18
    img = Image.new('RGB', (cols * cw + 10, rows * chh + 10 + lrows * 50 + 20), (16, 18, 24))
    d = ImageDraw.Draw(img)
    col = {0: (255, 255, 255), 1: (120, 120, 120)}
    for i, (name, (a, n), extra_) in enumerate(items):
        x0, y0 = 10 + (i % cols) * cw, 10 + (i // cols) * chh
        im = Image.new('RGB', (158 * 4, 158 * 4), (0, 0, 0))
        di = ImageDraw.Draw(im)
        for j in range(a, a + n):
            at, k, tone = T.polys[j]
            di.polygon([((x - 70 * F) * sc * 4, (y - 20 * F) * sc * 4) for x, y in T.pts[at:at + k]], fill=col[tone])
        if extra_:
            (cx, cy), (na, nn) = extra_
            for j in range(na, na + nn):
                at, k, tone = T.polys[j]
                di.polygon([((x + cx - 70 * F) * sc * 4, (y + cy - 20 * F) * sc * 4) for x, y in T.pts[at:at + k]], fill=col[tone])
        img.paste(im.resize((158, 158), Image.LANCZOS), (x0, y0))
        d.text((x0 + 2, y0 + 2), str(name), fill=(255, 210, 0))
    y = 10 + rows * chh + 10
    for i, (kind, go, (a, n)) in enumerate(lanes):
        x0, y0 = 10 + (i % 18) * 48, y + (i // 18) * 50
        im = Image.new('RGB', (34 * 4, 38 * 4), (0, 0, 0))
        di = ImageDraw.Draw(im)
        for j in range(a, a + n):
            at, k, tone = T.polys[j]
            di.polygon([(x / F * 4, yy / F * 4) for x, yy in T.pts[at:at + k]], fill=col[tone])
        img.paste(im.resize((34, 38), Image.LANCZOS), (x0, y0))
    img.save(path)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
