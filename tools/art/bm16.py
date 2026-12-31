#!/usr/bin/env python3
"""CPA_own v1.9.16 (the owner, 2026-12-14 15:05-18:55; v1.9.18: 21:48-22:43): the HUD's bitmap guidance (cell 44, 184 x 89) pieces, as coverage masks
that hud.h colours and puts together on the head unit (src/hudbg.h). Do not edit the header by hand:

    python3 tools/art/bm16.py src/hudbm16.h [sheet.png]

A piece is one colour's shape: w x h coverage bytes (0 nothing .. 255 full), run-length coded (a byte c < 0x80: c + 1 bytes as
they are follow; c >= 0x80: the next byte c - 0x7f times), with its offset (dx, dy) from where it is put and, for a glyph, its
advance. Two-tone drawings (an arrow's route and its side roads, a lane's way to take and its other ways) are two pieces, put
side road / other ways first.

Pieces:
  turn     the turn pictures (tools/art/turn_px.py, the cluster's 158 px drawing) at 60 px (main screen) and 36 px (the turn after;
           30 px until v1.9.17), route and side roads; one per drawing (hud.h mirrors at run time)
  rb       the roundabouts, one per exit angle of hudart.h kRbAngle, the same two sizes; and the ring's centre at each size
  lane     every lane cell of hudart.h kLaneCell (tools/art/lanes_px.py 'cluster', 40 rows) at 26, 25 and 22 rows (up to 6 lanes,
           7 lanes, 8 lanes; the owner 16:02): way to take and other ways
  glyphs   Inter Display ExtraBold (OFL; v1.9.18, the owner 22:01: SemiBold looked thin on the HUD): digits, ':' and '.' with
           their own advances (v1.9.18; tabular before) at 28 px (the side screen's two lines, the drive's time and distance), 22 px
           (the next turn's distance: the stock distance's 16 px digit height), 36 px (the exit number), 11 px (the number in the
           ring); the units km m mi ft yd at 13 and 11 px; the tape's N E S W at 23 px and NE SE SW NW at 17 px, centred on their
           place (v1.9.18: in the tick row, between the ticks); the tape's pointer, 13 x 8 (v1.9.18; the labels' words are gone)
  needle   v1.9.18 (the owner 22:33-22:43): the north mark without a route, a navigation arrow (tip, two back corners and a notch),
           one colour, the tip rounded 2 px and the back corners 3 px, in 32 directions (11.25 degrees apart), centred on its 60 px
           square
  v2.4     the extended layouts (src/hudbgx.h; cells 44 / 45 of 184 x 89 and of 286 x 115), after all the others so the numbers of the
           older pieces stay: the turns and roundabouts at 67, 39, 46, 72 and 84 px, the destination's flags at 100 px, the lanes at
           27, 34 and 32 rows, digits from 56 down to 14 px with units of 19, 17 and 15 px, the heading arrow at 66 and 78 px in the 16
           directions the compass has, the tape's letters at 29 px and a pointer of 17 x 10
The drawings are the cluster's, made smaller with smooth edges (the bitmap carries the edge's coverage), so each size keeps the
shapes the owner chose for the cluster.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lanes_px  # noqa: E402
import turn_px  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ID = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
TURN = {0: ('straight', 0), 1: ('right', 1), 2: ('right', 0), 3: ('straight', 0), 4: ('uturn', 0), 5: ('straight', 0), 8: ('exit', 0),
        9: ('onramp', 0), 10: ('dest', 0), 11: ('start', 0), 12: ('arrive', 0), 13: ('keep', 1), 14: ('keep', 0), 15: ('ferry', 0),
        16: ('ferry', 0), 17: ('ferry', 0), 18: ('uturn', 0), 20: ('right', 1), 21: ('right', 0), 22: ('exit', 1), 23: ('exit', 0),
        24: ('arrive_r', 1), 25: ('arrive_r', 0), 26: ('uturn', 0), 27: ('dest', 0), 47: ('sharp', 1), 48: ('sharp', 0),
        49: ('slight', 1), 50: ('slight', 0), 51: ('straight', 0), 52: ('keep', 1), 53: ('keep', 0)}   # tools/hud_art.py TURN
ARROW = (60, 36)
ARROW_X = (67, 39, 46, 72, 84)   # v2.4: sizes 2..6
PIN_X = 100                      # v2.4: size 7, the destination's flags alone
PINS = ('dest', 'arrive', 'arrive_r')
LANE_H = (26, 25, 22)
LANE_HX = (27, 34, 32)                # v2.4: sizes 3..5
UNITS = ('km', 'mi', 'm', 'yd', 'ft')   # iAP2 units 0..4
DIGITS = '0123456789:.'
NUM_SIZES = (28, 22, 36, 11)
NUM_X = (56, 42, 38, 34, 32, 30, 26, 24, 20, 18, 16, 14)   # v2.4: sizes 4..15
UNIT_SIZES = (13, 11)
UNIT_X = (19, 17, 15)                 # v2.4: sizes 2..4
DIRS = ('N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW')
NEEDLE = ((0, -27), (-17, 22), (0, 13), (17, 22))   # v1.9.18: in the 60 px square, from its centre
NEEDLE_N = 32
NEEDLE_X = (66, 78, 54)               # v2.4: 16 directions (v2.6: 54 px for the 6WA's)
GEAR = 'PRNDSM'                       # v3.0: the gear's letters, at the trip digits' size
GEAR_PX = 26
GEAR_SM_PX = 22                        # v3.0: beside a 6WA's km/h
MODES = ('S', 'S+', 'E', 'C')  # v3.0 (SPT SPT+ ECO CMF): the driving mode in one letter: SPORT, SPORT+, ECO PRO, COMFORT


def lane_cells():
    s = (ROOT / 'src/hudart.h').read_text()
    return re.findall(r'\{"([^"]*)", "([^"]*)", \{\d+, \d+\}', s)


def rb_angles():
    s = (ROOT / 'src/hudart.h').read_text()
    return [int(v) for v in re.search(r'kRbAngle\[kRbN\] = \{([^}]*)\}', s).group(1).split(',')]


class Pieces:
    def __init__(s):
        s.data, s.list = bytearray(), []

    def add(s, cov, dx=0, dy=0, adv=0):
        """cov: uint8 array h x w; -> the piece's index"""
        h, w = cov.shape
        assert w <= 255 and h <= 255
        flat = cov.reshape(-1).tolist()
        out, i = bytearray(), 0
        while i < len(flat):
            j = i
            while j < len(flat) and j - i < 128 and flat[j] == flat[i]:
                j += 1
            if j - i >= 3:
                out += bytes((0x7f + (j - i), flat[i]))
                i = j
                continue
            k = i
            while k < len(flat) and k - i < 128:
                if k + 2 < len(flat) and flat[k] == flat[k + 1] == flat[k + 2]:
                    break
                k += 1
            out.append(k - i - 1)
            out += bytes(flat[i:k])
            i = k
        s.list.append((w, h, dx, dy, adv, len(s.data), len(out)))
        s.data += out
        return len(s.list) - 1


def decode(data, at, n, w, h):   # the same as hud.h bgPut, for the tests and the sheet
    out, p = [], at
    while p < at + n:
        c = data[p]
        p += 1
        if c >= 0x80:
            out += [data[p]] * (c - 0x7f)
            p += 1
        else:
            out += list(data[p:p + c + 1])
            p += c + 1
    assert len(out) == w * h
    return np.array(out, dtype=np.uint8).reshape(h, w)


def shrink(mask, w, h):
    """a 0/255 mask to w x h, the edge's coverage kept"""
    return np.array(Image.fromarray(mask).resize((w, h), Image.BOX))


def two(img, w, h):
    a = np.array(img)
    route = shrink(np.where(a == 255, 255, 0).astype(np.uint8), w, h)
    side = shrink(np.where(a == 120, 255, 0).astype(np.uint8), w, h)
    return route, side


def crop(cov):
    ys, xs = np.nonzero(cov)
    if not len(xs):
        return cov[:1, :1] * 0, 0, 0
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return cov[y0:y1, x0:x1], int(x0), int(y0)


def add2(P, img, size):
    """a two-tone drawing at size x size: (route, side) pieces, each cropped (its offset in the square)"""
    r, s = two(img, size, size)
    out = []
    for m in (r, s):
        c, x0, y0 = crop(m)
        out.append(P.add(c, x0, y0))
    return out


def glyph(P, ch, font, adv=None):
    """one glyph, its offset from the pen at the baseline"""
    S = 4
    f = ImageFont.truetype(font.path, font.size * S)
    im = Image.new('L', (font.size * S * 3, font.size * S * 3), 0)
    ImageDraw.Draw(im).text((font.size * S, font.size * S * 2), ch, font=f, fill=255, anchor='ls')
    im = im.resize((font.size * 3, font.size * 3), Image.LANCZOS)
    c, x0, y0 = crop(np.array(im))
    a = adv if adv is not None else round(f.getlength(ch) / S)
    return P.add(c, x0 - font.size, y0 - font.size * 2, a)


def word(P, s, font, track):
    """a word in one piece, its letters set track px apart; offset from its left end at the baseline"""
    S = 4
    f = ImageFont.truetype(font.path, font.size * S)
    W = int(f.getlength(s) / S + track * len(s) + font.size * 2)
    im = Image.new('L', (W * S, font.size * 3 * S), 0)
    d = ImageDraw.Draw(im)
    x = font.size * S
    for ch in s:
        d.text((x, font.size * 2 * S), ch, font=f, fill=255, anchor='ls')
        x += f.getlength(ch) + track * S
    im = im.resize((W, font.size * 3), Image.LANCZOS)
    c, x0, y0 = crop(np.array(im))
    return P.add(c, x0 - font.size, y0 - font.size * 2, int(round((x - font.size * S - track * S) / S)))


def pointer(P, w=13, h=8):
    """v1.9.18: 13 x 8 (11 x 7 before), pointing down, its tip on the column it is put at"""
    S = 8
    im = Image.new('L', (w * S, h * S), 0)
    ImageDraw.Draw(im).polygon([(0, 0), (w * S, 0), (w / 2 * S, h * S)], fill=255)
    return P.add(np.array(im.resize((w, h), Image.BOX)), -(w // 2), 0)


def centred(P, cov):
    """a piece put by its centre"""
    c, _, _ = crop(cov)
    h, w = c.shape
    return P.add(c, -(w // 2), -(h // 2))


def opened(mask, r):
    """the mask's corners rounded with radius r (px): what discs of radius r inside it cover"""
    from scipy.ndimage import distance_transform_edt as edt
    inner = edt(mask > 0) > r
    return np.where(edt(~inner) <= r, 255, 0).astype(np.uint8)


def needles(P, Z=60, N=NEEDLE_N):
    """v1.9.18: the north mark in N directions, clockwise from up, each centred on the 60 px square's centre (v2.4: of Z px)"""
    S = 8
    im = Image.new('L', (Z * S, Z * S), 0)
    ImageDraw.Draw(im).polygon([((Z / 2 + x * Z / 60) * S, (Z / 2 + y * Z / 60) * S) for x, y in NEEDLE], fill=255)
    m = np.array(im)
    base, tip = opened(m, 3 * S), opened(m, 2 * S)
    cut = int((Z / 2 - Z / 6) * S)   # the tip's part: above the back corners
    base[:cut] = np.maximum(base[:cut], tip[:cut])
    big = Image.fromarray(base)
    out = []
    for k in range(N):
        r = big.rotate(-k * 360.0 / N, resample=Image.BICUBIC)
        c, x0, y0 = crop(np.array(r.resize((Z, Z), Image.BOX)))
        out.append(P.add(c, x0 - Z // 2, y0 - Z // 2))
    return out


def build():
    P = Pieces()
    kept = {}

    def pic(*a, **k):   # each drawing made once (they take most of the time)
        q = (a, tuple(sorted(k.items())))
        if q not in kept:
            kept[q] = turn_px.pic(*a, **k)
        return kept[q]

    kinds = sorted({k for k, _ in TURN.values()})
    turn = {}
    for z, size in enumerate(ARROW):
        for k in kinds:
            turn[z, k] = add2(P, pic('cluster', k), size)
    turn_tab = [(kinds.index(TURN[t][0]), TURN[t][1]) if t in TURN else (kinds.index('straight'), 0) for t in range(54)]
    angles = rb_angles()
    rb, rbc = {}, []
    for i, a in enumerate(angles):
        im, (cx, cy, mx) = pic('cluster', 'rbn', arg=a, centre=True)
        for z, size in enumerate(ARROW):
            rb[z, i] = add2(P, im, size)
        rbc.append([round((cx + 0.5) * ARROW[0] / 158), round((cy + 0.5) * ARROW[0] / 158),
                    round((mx + 0.5) * ARROW[0] / 158)])
    cells = lane_cells()
    lanes = {}
    for z, h in enumerate(LANE_H):
        w = round(38 * h / 40)
        for i, (k, g) in enumerate(cells):
            r, s = two(lanes_px.cell('cluster', k, g), w, h)
            lanes[z, i] = (P.add(r), P.add(s))
    fnt = lambda wt, sz: ImageFont.truetype(ID % wt, sz)
    nums = {}
    for z, sz in enumerate(NUM_SIZES):
        f = fnt('ExtraBold', sz)
        for ch in DIGITS:
            nums[z, ch] = glyph(P, ch, f)   # v1.9.18: each digit its own advance
    units = {}
    for z, sz in enumerate(UNIT_SIZES):
        for u in UNITS:
            units[z, u] = word(P, u, fnt('ExtraBold', sz), 0)
    dirs = []
    for d in DIRS:
        f = fnt('ExtraBold', 23 if len(d) == 1 else 17)
        dirs.append(centred(P, dir_mask(d, f)))
    ptr = pointer(P)
    ndl = needles(P)
    # v2.4: the extended layouts' sizes, after everything else
    for z, size in enumerate(ARROW_X, len(ARROW)):
        for k in kinds:
            turn[z, k] = add2(P, pic('cluster', k), size)
        for i, a in enumerate(angles):
            rb[z, i] = add2(P, pic('cluster', 'rbn', arg=a), size)
    zp = len(ARROW) + len(ARROW_X)
    for k in kinds:
        turn[zp, k] = add2(P, pic('cluster', k), PIN_X) if k in PINS else (65535, 65535)
    for z, h in enumerate(LANE_HX, len(LANE_H)):
        w = round(38 * h / 40)
        for i, (k, g) in enumerate(cells):
            r, s = two(lanes_px.cell('cluster', k, g), w, h)
            lanes[z, i] = (P.add(r), P.add(s))
    for z, sz in enumerate(NUM_X, len(NUM_SIZES)):
        f = fnt('ExtraBold', sz)
        for ch in DIGITS:
            nums[z, ch] = glyph(P, ch, f)
    for z, sz in enumerate(UNIT_X, len(UNIT_SIZES)):
        for u in UNITS:
            units[z, u] = word(P, u, fnt('ExtraBold', sz), 0)
    dirsx = [centred(P, dir_mask(d, fnt('ExtraBold', 29))) for d in ('N', 'E', 'S', 'W')]
    ptrx = pointer(P, 17, 10)
    ndlx = [needles(P, z, 16) for z in NEEDLE_X]
    gear = [glyph(P, ch, fnt('ExtraBold', GEAR_PX)) for ch in GEAR]   # v3.0: after everything else
    modes = [word(P, m, fnt('ExtraBold', GEAR_PX), 0) for m in MODES]
    gear_sm = [glyph(P, ch, fnt('ExtraBold', GEAR_SM_PX)) for ch in GEAR]   # v3.0
    modes_sm = [word(P, m, fnt('ExtraBold', GEAR_SM_PX), 0) for m in MODES]
    return dict(P=P, kinds=kinds, turn=turn, turn_tab=turn_tab, angles=angles, rb=rb, rbc=rbc, cells=cells, lanes=lanes,
                nums=nums, units=units, dirs=dirs, ptr=ptr, ndl=ndl, dirsx=dirsx, ptrx=ptrx, ndlx=ndlx,
                gear=gear, modes=modes, gear_sm=gear_sm, modes_sm=modes_sm)


def dir_mask(s, font):
    S = 4
    f = ImageFont.truetype(font.path, font.size * S)
    im = Image.new('L', (font.size * S * 4, font.size * S * 3), 0)
    ImageDraw.Draw(im).text((font.size * S * 2, font.size * S * 1.5), s, font=f, fill=255, anchor='mm')
    return np.array(im.resize((font.size * 4, font.size * 3), Image.LANCZOS))


def header(B):
    P = B['P']
    lh, ns, us, na = LANE_H + LANE_HX, NUM_SIZES + NUM_X, UNIT_SIZES + UNIT_X, len(ARROW + ARROW_X)
    w = ['// generated by tools/art/bm16.py (CPA_own v1.9.16, v1.9.18, v2.4): the HUD bitmap guidance\'s pieces, coverage masks run-length coded.',
         '// Do not edit by hand.', '// clang-format off', '#pragma once', 'namespace hud {', 'namespace bg {',
         'struct Pc {', '  unsigned char w, h;', '  signed char dx, dy;  // from where it is put (a glyph: the pen at the baseline)',
         '  unsigned char adv;     // a glyph\'s advance', '  unsigned int at;', '  unsigned short n;', '};',
         'const int kArrowPx[%d] = {%s}, kLaneH[%d] = {%s}, kLaneW[%d] = {%s}, kNeedleN = %d;' % (
             len(ARROW + ARROW_X) + 1, ', '.join(map(str, ARROW + ARROW_X + (PIN_X,))), len(lh), ', '.join(map(str, lh)), len(lh),
             ', '.join(str(round(38 * h / 40)) for h in lh), NEEDLE_N)]
    flat = list(P.data)
    w.append('const unsigned char kData[%d] = {' % len(flat))
    for i in range(0, len(flat), 32):
        w.append('  ' + ', '.join(str(v) for v in flat[i:i + 32]) + ',')
    w.append('};')
    w.append('const Pc kPc[%d] = {' % len(P.list))
    for i in range(0, len(P.list), 4):
        w.append('  ' + ' '.join('{%d, %d, %d, %d, %d, %d, %d},' % p for p in P.list[i:i + 4]))
    w.append('};')
    nk = len(B['kinds'])
    w.append('// the turn pictures: [size, kArrowPx][drawing] = {route, side roads}; drawings: %s' % ', '.join(B['kinds']))
    w.append('const unsigned short kTurn[%d][%d][2] = {' % (na + 1, nk))
    for z in range(na + 1):
        w.append('  {' + ' '.join('{%d, %d},' % tuple(B['turn'][z, k]) for k in B['kinds']) + '},')
    w.append('};')
    w.append('// iAP2 maneuver type -> {drawing, mirrored} (tools/hud_art.py TURN; the roundabouts 6, 7, 19, 28-46 by kRb)')
    w.append('const unsigned char kTurnOf[54][2] = {' + ' '.join('{%d, %d},' % v for v in B['turn_tab']) + '};')
    nr = len(B['angles'])
    w.append('const unsigned short kRb[%d][%d][2] = {' % (na, nr))
    for z in range(na):
        w.append('  {' + ' '.join('{%d, %d},' % tuple(B['rb'][z, i]) for i in range(nr)) + '},')
    w.append('};')
    w.append('// the ring\'s centre in the 60 px square: x, y, and x when mirrored')
    w.append('const unsigned char kRbCentre[%d][3] = {' % nr + ' '.join('{%d, %d, %d},' % tuple(c) for c in B['rbc']) + '};')
    nc = len(B['cells'])
    w.append('// the lane cells (hudart.h kLaneCell order): [size, kLaneH][cell] = {way to take, other ways}')
    w.append('const unsigned short kLane[%d][%d][2] = {' % (len(lh), nc))
    for z in range(len(lh)):
        w.append('  {' + ' '.join('{%d, %d},' % tuple(B['lanes'][z, i]) for i in range(nc)) + '},')
    w.append('};')
    w.append('// digits, \':\' and \'.\' (index 10, 11) at %s px' % ', '.join(map(str, ns)))
    w.append('const unsigned short kNum[%d][12] = {' % len(ns))
    for z in range(len(ns)):
        w.append('  {' + ', '.join(str(B['nums'][z, ch]) for ch in DIGITS) + '},')
    w.append('};')
    w.append('const unsigned short kUnit[%d][5] = {  // km mi m yd ft (iAP2 units 0..4) at %s px' % (len(us), ', '.join(map(str, us))))
    for z in range(len(us)):
        w.append('  {' + ', '.join(str(B['units'][z, u]) for u in UNITS) + '},')
    w.append('};')
    w.append('const unsigned short kDir[8] = {%s};  // N NE E SE S SW W NW, put by their centre' % ', '.join(map(str, B['dirs'])))
    w.append('const unsigned short kPointer = %d;' % B['ptr'])
    w.append('// the north mark, clockwise from up in %d steps, put by the centre of its 60 px square' % NEEDLE_N)
    w.append('const unsigned short kNeedle[%d] = {%s};' % (NEEDLE_N, ', '.join(map(str, B['ndl']))))
    w.append('// v2.4: the extended layouts: N E S W at 29 px, the pointer 17 x 10, the heading arrow in 16 directions at %s px' % ' and '.join(map(str, NEEDLE_X)))
    w.append('const unsigned short kDirX[4] = {%s}, kPointerX = %d;' % (', '.join(map(str, B['dirsx'])), B['ptrx']))
    w.append('const unsigned short kNeedleX[3][16] = {%s};' % ', '.join('{' + ', '.join(map(str, n)) + '}' for n in B['ndlx']))
    w.append('const unsigned short kGear[%d] = {%s};  // v3.0: %s at %d px, glyphs (the pen at the baseline)' % (
        len(GEAR), ', '.join(map(str, B['gear'])), ' '.join(GEAR), GEAR_PX))
    w.append('const unsigned short kMode[%d] = {%s};  // v3.0: %s at %d px, words by their left end at the baseline' % (
        len(MODES), ', '.join(map(str, B['modes'])), ' '.join(MODES), GEAR_PX))
    w.append('const unsigned short kGearSm[%d] = {%s};  // v3.0: the same at %d px (a 6WA)' % (
        len(GEAR), ', '.join(map(str, B['gear_sm'])), GEAR_SM_PX))
    w.append('const unsigned short kModeSm[%d] = {%s};' % (len(MODES), ', '.join(map(str, B['modes_sm']))))
    w += ['}  // namespace bg', '}  // namespace hud', '']
    return '\n'.join(w)


def piece(B, i):
    P = B['P']
    w, h, dx, dy, adv, at, n = P.list[i]
    return decode(P.data, at, n, w, h), dx, dy


def sheet(B, path):
    """every piece once, white on dark, for a look"""
    P = B['P']
    W, x, y, rowh = 1200, 4, 4, 0
    im = Image.new('L', (W, 2000), 30)
    for i in range(len(P.list)):
        c, _, _ = piece(B, i)
        h, w = c.shape
        if x + w + 4 > W:
            x, y, rowh = 4, y + rowh + 4, 0
        im.paste(Image.fromarray(np.maximum(c, 30).astype(np.uint8)), (x, y))
        x += w + 4
        rowh = max(rowh, h)
    im.crop((0, 0, W, y + rowh + 4)).save(path)


def main(out, sh=None):
    B = build()
    Path(out).write_text(header(B))
    print('%s: %d pieces, %d bytes' % (out, len(B['P'].list), len(B['P'].data)))
    if sh:
        sheet(B, sh)


if __name__ == '__main__':
    main(*sys.argv[1:])
