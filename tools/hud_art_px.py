#!/usr/bin/env python3
"""v1.6: the pictures drawn at each terminal's own pixels (tools/art/turn_px.py, tools/art/lanes_px.py) -> src/hudartpx.h.

    python3 tools/hud_art_px.py src/hudartpx.h

A 6WB whose arrow square is 158 px (the cluster's 158 px box) or 72 px (the HUD's 72 px box; v1.7.06, before 105 / 48: 2/3 of
the box), and whose lane cells are 40 / 21 px high (v1.7.06: the cluster's lane row; before 43), gets these instead of src/hudart.h's drawing scaled in the car; every other size keeps the scaled drawing.
Each picture is a list of slots, grey first: a slot holds the scaled drawing's polygon (kPolys of hudart.h, for a terminal of
another size) and the pixel polygon of each size, so one AddPolygon call serves both terminals (hud.h mapFine swaps the points).
Where the sets differ in their number of polygons, the shorter repeats its last polygon of that tone (drawn twice: harmless).
Pixel polygons: corners on whole pixels, the outline's pixels included (as PIL's polygon with its outline): checked here, every
polygon set drawn back must give the bitmap exactly."""
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent / 'art'))
sys.path.insert(0, str(Path(__file__).parent))
import lanes_px  # noqa: E402
import turn_px  # noqa: E402
import big2  # noqa: E402
import digits  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MAXP = 96
SIZES = ('cluster', 'hud')
# hud_art.py's table: iAP2 maneuver type -> (drawing, mirrored)
TURN = {0: ('straight', 0), 1: ('right', 1), 2: ('right', 0), 3: ('straight', 0), 4: ('uturn', 0), 5: ('straight', 0), 8: ('exit', 0),
        9: ('onramp', 0), 10: ('dest', 0), 11: ('start', 0), 12: ('arrive', 0), 13: ('keep', 1), 14: ('keep', 0), 15: ('ferry', 0),
        16: ('ferry', 0), 17: ('ferry', 0), 18: ('uturn', 0), 20: ('right', 1), 21: ('right', 0), 22: ('exit', 1), 23: ('exit', 0),
        24: ('arrive_r', 1), 25: ('arrive_r', 0), 26: ('uturn', 0), 27: ('dest', 0), 47: ('sharp', 1), 48: ('sharp', 0),
        49: ('slight', 1), 50: ('slight', 0), 51: ('straight', 0), 52: ('keep', 1), 53: ('keep', 0)}


def draw_back(polys, shape):
    im = Image.new('L', (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        if len(p) == 1:
            d.point(p[0], fill=1)
        elif len(p) == 2:
            d.line(p, fill=1)
        else:
            d.polygon(p, fill=1, outline=1)
    return np.array(im) > 0


def simplify(p, target):
    """corners taken out while the polygon still draws exactly its part of the bitmap"""
    p = list(p)
    i = 0
    while len(p) > 3 and i < len(p):
        q = p[:i] + p[i + 1:]
        if np.array_equal(draw_back([q], target.shape), target):
            p = q
        else:
            i += 1
    return p


def comp_polys(comp, depth=0):
    """one connected part -> polygons that draw exactly it (no holes, at most MAXP corners)"""
    m = comp.astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    ys, xs = np.nonzero(comp)
    holes = [c for c, hh in zip(cs, hier[0]) if hh[3] >= 0]

    def split(c, axis):
        a, b = comp.copy(), comp.copy()
        if axis:
            a[:, c + 1:] = False
            b[:, :c + 1] = False
        else:
            a[c + 1:, :] = False
            b[:c + 1, :] = False
        out = []
        for part in (a, b):
            n, lab = cv2.connectedComponents(part.astype(np.uint8), connectivity=4)
            for i in range(1, n):
                out += comp_polys(lab == i, depth + 1)
        return out
    assert depth < 40
    if holes:
        return split(int(round(holes[0][:, 0, 0].mean())), 1)
    p = [(int(x), int(y)) for x, y in max(cs, key=cv2.contourArea)[:, 0, :]] if len(cs) > 1 else [(int(x), int(y)) for x, y in cs[0][:, 0, :]]
    ok = np.array_equal(draw_back([p], comp.shape), comp)
    if ok:
        p = simplify(p, comp)
    if not ok or len(p) > MAXP:
        if xs.max() - xs.min() >= ys.max() - ys.min():
            return split(int((xs.min() + xs.max()) // 2), 1)
        return split(int((ys.min() + ys.max()) // 2), 0)
    while len(p) < 3:   # a single pixel or a 1 px line: still a polygon of three corners
        p.append(p[-1])
    return [p]


def polys_of(mask):
    out = []
    n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=4)
    for i in range(1, n):
        out += comp_polys(lab == i)
    assert np.array_equal(draw_back(out, mask.shape), mask)
    return out


def tones(im):
    """a picture -> {1: grey polygons, 0: white polygons}"""
    a = np.array(im)
    return {1: polys_of(a == 120), 0: polys_of(a == 255)}


# v1.7.10: the cluster's lane cell loses the top 2-3 rows of a polygon with slanted edges that touches its line 0 (the blunt tips;
# 2026-12-07 Test: lane probe: the same arrow 3 rows lower is sharp, and the tip's top rows drawn again as a polygon with level and
# upright edges only make it sharp, from 2 rows on). So each part of a lane picture that touches line 0 gets its top CAP rows again
# as such a staircase, in its tone, after the picture's polygons of that tone (the owner, 2026-12-07: drawn over, size and place
# kept).
CAP = 3


def stair(runs):
    """runs (line, first, last) of consecutive lines -> a polygon of level and upright edges through the pixel centres (hud.h
    pbStair: the terminal fills a polygon's edge pixels)"""
    p = []

    def put(x, y):
        if not p or p[-1] != (x, y):
            p.append((x, y))
    put(runs[0][1], runs[0][0])
    put(runs[0][2], runs[0][0])
    for i in range(1, len(runs)):
        if runs[i][2] != runs[i - 1][2]:
            put(runs[i - 1][2], runs[i][0])
            put(runs[i][2], runs[i][0])
    put(runs[-1][2], runs[-1][0])
    put(runs[-1][1], runs[-1][0])
    for i in range(len(runs) - 1, 0, -1):
        if runs[i - 1][1] != runs[i][1]:
            put(runs[i][1], runs[i][0])
            put(runs[i - 1][1], runs[i][0])
    return p


def caps(mask):
    """the parts of one tone that touch line 0 -> their top CAP rows as staircase polygons (each drawing exactly those pixels)"""
    top = mask.copy()
    top[CAP:, :] = False
    out = []
    n, lab = cv2.connectedComponents(top.astype(np.uint8), connectivity=4)
    for i in range(1, n):
        part = lab == i
        if not part[0].any():
            continue
        runs = []
        for y in range(CAP):
            xs = np.nonzero(part[y])[0]
            if not len(xs):
                break
            assert xs.max() - xs.min() + 1 == len(xs), ('a cap line of two runs', y)
            runs.append((y, int(xs.min()), int(xs.max())))
        part[len(runs):, :] = False
        assert len(runs) >= 2, 'a cap of one line (zero area: not drawn)'
        q = stair(runs)
        assert np.array_equal(draw_back([q], mask.shape), part), ('a cap that does not draw its pixels', runs)
        out.append(q)
    return out


def lane_tones(size, k, g):
    t = tones(lanes_px.cell(size, k, g))
    if size == 'cluster':
        a = np.array(lanes_px.cell(size, k, g))
        t[1] += caps(a == 120)
        t[0] += caps(a == 255)
    return t


def number_px(size, n):
    """an exit number alone, as offsets from the ring's centre pixel"""
    side = turn_px.SIDE[size]
    sc = 18 * side / 158
    W = turn_px.stem(size, sc)
    im = Image.new('L', (200 * turn_px.SS, 200 * turn_px.SS), 0)
    dr = turn_px.Lay(im, True, turn_px.SS / 2 if W % 2 else 0)
    digits.number(dr, n, 100, 100, (1.5 if n < 10 else 1.15) * sc, turn_px.SS)
    m = np.array(im.resize((200, 200), Image.BOX)) > 127
    return [[(x - 100, y - 100) for x, y in p] for p in polys_of(m)]


def parse_base():
    s = (ROOT / 'src' / 'hudart.h').read_text()
    polys = [tuple(map(int, m)) for m in re.findall(r'\{(\d+), (\d+), (\d+)\}', s[s.index('kPolys['):s.index('kTurn[')])]
    pic = lambda name: [tuple(map(int, m)) for m in re.findall(r'\{(\d+), (\d+)\}', re.search(name + r'\[\w+\] = \{(.*?)\};', s, re.S).group(1))]
    lanes = [(k, g, int(a), int(n)) for k, g, a, n in re.findall(r'\{"([^"]*)", "([^"]*)", \{(\d+), (\d+)\}\}', s)]
    ang = [int(v) for v in re.findall(r'-?\d+', re.search(r'kRbAngle\[kRbN\] = \{(.*?)\}', s).group(1))]
    return polys, pic('kTurn'), pic('kRb'), pic('kNumber'), lanes, ang


class Out:
    def __init__(self, base_polys):
        self.base = base_polys
        self.pts = {s: [] for s in SIZES}
        self.slots = []

    def pic(self, at, n, px):
        """the scaled picture kPolys[at .. at + n) and its pixel polygons px[size][tone] -> (first slot, slots)"""
        first = len(self.slots)
        for tone in (1, 0):
            b = [j for j in range(at, at + n) if self.base[j][2] == tone]
            cnt = max([len(b)] + [len(px[s][tone]) for s in SIZES])
            if not cnt:
                continue
            assert b and all(px[s][tone] for s in SIZES), ('a tone missing in one set', at, n, tone)
            for i in range(cnt):
                slot = [b[min(i, len(b) - 1)]]
                for s in SIZES:
                    p = px[s][tone][min(i, len(px[s][tone]) - 1)]
                    assert len(p) <= MAXP and all(-32768 <= v <= 32767 for q in p for v in q)
                    slot += [len(self.pts[s]), len(p)]
                    if i < len(px[s][tone]):
                        self.pts[s] += p
                    else:   # the repeat: the same points again
                        slot[-2] = self.last[s]
                    self.last = dict(getattr(self, 'last', {}), **{s: slot[-2]})
                self.slots.append(tuple(slot))
        return first, len(self.slots) - first


def main(out):
    base, bturn, brb, bnum, blanes, angles = parse_base()
    O = Out(base)
    turn, seen = {}, {}
    for t, (kind, mir) in sorted(TURN.items()):
        if (kind, mir) not in seen:
            seen[kind, mir] = O.pic(*bturn[t], {s: tones(turn_px.pic(s, kind, bool(mir))) for s in SIZES})
        turn[t] = seen[kind, mir]
    rb, rbc = [], []
    for i, a in enumerate(angles):
        px, cen = {}, []
        for s in SIZES:
            im, c = turn_px.pic(s, 'rbn', arg=a, centre=True)
            px[s] = tones(im)
            cen += list(c)
        rb.append(O.pic(*brb[i], px))
        rbc.append(cen)
    num = [(0, 0)]
    for n in range(1, 20):
        num.append(O.pic(*bnum[n], {s: {1: [], 0: number_px(s, n)} for s in SIZES}))
    lanes = [O.pic(a, n, {s: lane_tones(s, k, g) for s in SIZES}) for k, g, a, n in blanes]
    # v1.7.06: the HUD lane cell's one-way arrows (lanes_px 'h17'): straight, left, right (left mirrored), U-turn; cropped across
    simple, spts, spolys, sw = [], [], [], []
    for k in ('s', 'l', 'r', 'u'):
        im = lanes_px.cell('h17', 'l' if k == 'r' else k, 'l' if k == 'r' else k)
        if k == 'r':
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        bb = im.getbbox()
        im = im.crop((bb[0], 0, bb[2], im.height))
        ps = polys_of(np.array(im) == 255)
        simple.append((len(spolys), len(ps)))
        for q in ps:
            assert len(q) <= MAXP
            spolys.append((len(spts), len(q)))
            spts += q
        sw.append(im.width)
    w = ['// generated by tools/hud_art_px.py (v1.6, personal build): the pictures drawn at each terminal\'s own pixels (tools/art/turn_px.py,',
         '// tools/art/lanes_px.py). Used where a terminal\'s sizes are exactly these (hud.h mapFine); else hudart.h\'s drawing is scaled.',
         '// Do not edit by hand.', '#pragma once', 'namespace hud {', 'namespace art {', 'namespace px {',
         'const int kSide[2] = {%d, %d};    // the arrow\'s square: the cluster\'s, the HUD\'s' % tuple(turn_px.SIDE[s] for s in SIZES),
         'const int kLaneH[2] = {%d, %d}, kLaneW[2] = {%d, %d};  // a lane cell' % tuple([lanes_px.SIZES[s]['H'] for s in SIZES] + [lanes_px.SIZES[s]['W'] for s in SIZES]),
         'struct Slot {', '  unsigned short base;      // hudart.h kPolys: the scaled drawing\'s polygon (and the tone)',
         '  unsigned short at[2];     // first point in kPts0 / kPts1 (x, y pairs)', '  unsigned char n[2];       // points', '};']
    for k, s in enumerate(SIZES):
        flat = [v for p in O.pts[s] for v in p]
        w.append('const short kPts%d[%d] = {  // %s (v1.7.06: short, the 158 px pictures)' % (k, len(flat), s))
        for i in range(0, len(flat), 40):
            w.append('  ' + ', '.join(str(v) for v in flat[i:i + 40]) + ',')
        w.append('};')
    w.append('const Slot kSlot[%d] = {' % len(O.slots))
    for i in range(0, len(O.slots), 6):
        w.append('  ' + ' '.join('{%d, {%d, %d}, {%d, %d}},' % (b, c0, h0, c1, h1) for b, c0, c1, h0, h1 in O.slots[i:i + 6]))
    w.append('};')
    w.append('const Pic kTurn[54] = {' + ' '.join('{%d, %d},' % turn.get(t, (0, 0)) for t in range(54)) + '};')
    w.append('const Pic kRb[kRbN] = {' + ' '.join('{%d, %d},' % p for p in rb) + '};')
    w.append('// the ring\'s centre pixel per size: x, y, and x when the ring is mirrored (left-hand traffic); the number\'s points are offsets from it')
    w.append('const unsigned char kRbCentre[kRbN][6] = {' + ' '.join('{%d, %d, %d, %d, %d, %d},' % tuple(c) for c in rbc) + '};')
    w.append('const Pic kNumber[20] = {' + ' '.join('{%d, %d},' % p for p in num) + '};')
    w.append('const Pic kLane[kLaneCellN] = {' + ' '.join('{%d, %d},' % p for p in lanes) + '};')
    w.append('// v1.7.06: the HUD lane cell\'s one-way arrows, %d rows high: 0 straight, 1 left, 2 right, 3 U-turn (kSimple: its polygons in'
             % lanes_px.SIZES['h17']['H'])
    w.append('// kSimplePoly; a polygon: its first point in kPtsS and its points; kSimpleW: its width)')
    w.append('const int kSimpleH = %d;' % lanes_px.SIZES['h17']['H'])
    w.append('const unsigned char kSimpleW[4] = {%s};' % ', '.join(map(str, sw)))
    flat = [v for q in spts for v in q]
    w.append('const short kPtsS[%d] = {%s};' % (len(flat), ', '.join(map(str, flat))))
    w.append('const Pic kSimplePoly[%d] = {%s};' % (len(spolys), ' '.join('{%d, %d},' % q for q in spolys)))
    w.append('const Pic kSimple[4] = {%s};' % ' '.join('{%d, %d},' % q for q in simple))
    w += ['}  // namespace px', '}  // namespace art', '}  // namespace hud']
    Path(out).write_text('\n'.join(w) + '\n')
    per = lambda ps: max(n for _, n in ps)
    print('%d slots; points %s; most slots in a picture: turn %d, roundabout %d, number %d, lane %d' % (
        len(O.slots), {s: len(O.pts[s]) for s in SIZES}, per(turn.values()), per(rb), per(num[1:]), per(lanes)))
    print('scaled drawing alone: turn %d, roundabout %d, lane %d' % (max(n for _, n in bturn), max(n for _, n in brb), max(n for _, _, _, n in blanes)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'src' / 'hudartpx.h'))
