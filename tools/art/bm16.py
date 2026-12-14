#!/usr/bin/env python3
"""CPA_own v1.9.16 (the owner, 2026-12-14 15:05-18:55): the HUD's bitmap guidance (cell 44, 184 x 89) pieces, as coverage masks
that hud.h colours and puts together on the head unit (src/hudbg.h). Do not edit the header by hand:

    python3 tools/art/bm16.py src/hudbm16.h [sheet.png]

A piece is one colour's shape: w x h coverage bytes (0 nothing .. 255 full), run-length coded (a byte c < 0x80: c + 1 bytes as
they are follow; c >= 0x80: the next byte c - 0x7f times), with its offset (dx, dy) from where it is put and, for a glyph, its
advance. Two-tone drawings (an arrow's route and its side roads, a lane's way to take and its other ways) are two pieces, put
side road / other ways first.

Pieces:
  turn     the turn pictures (tools/art/turn_px.py, the cluster's 158 px drawing) at 60 px (main screen) and 30 px (the turn after),
           route and side roads; one per drawing (hud.h mirrors at run time)
  rb       the roundabouts, one per exit angle of hudart.h kRbAngle, the same two sizes; and the ring's centre at each size
  lane     every lane cell of hudart.h kLaneCell (tools/art/lanes_px.py 'cluster', 40 rows) at 26, 25 and 22 rows (up to 6 lanes,
           7 lanes, 8 lanes; the owner 16:02): way to take and other ways
  glyphs   Inter Display (OFL; the owner 18:39 chose it): digits, ':' and '.' with one advance (tabular) at 23 px (drive time and
           distance), 18 px (the side screen's values), 36 px (the exit number), 11 px (the number in the ring); the units km m mi
           ft yd at 10 and 9 px; the words DRIVE TIME, DISTANCE, ARRIVAL, THEN, EXIT at 8 px, letters set apart; the tape's
           N E S W at 15 px and NE SE SW NW at 11 px; the tape's pointer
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
ARROW = (60, 30)
LANE_H = (26, 25, 22)
WORDS = ('DRIVE TIME', 'DISTANCE', 'ARRIVAL', 'THEN', 'EXIT')
UNITS = ('km', 'mi', 'm', 'yd', 'ft')   # iAP2 units 0..4
DIGITS = '0123456789:.'
NUM_SIZES = (23, 18, 36, 11)
UNIT_SIZES = (10, 9)
DIRS = ('N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW')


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


def pointer(P):
    S = 8
    im = Image.new('L', (11 * S, 7 * S), 0)
    ImageDraw.Draw(im).polygon([(0, 0), (11 * S, 0), (5.5 * S, 7 * S)], fill=255)
    return P.add(np.array(im.resize((11, 7), Image.BOX)), -5, 0)


def build():
    P = Pieces()
    kinds = sorted({k for k, _ in TURN.values()})
    turn = {}
    for z, size in enumerate(ARROW):
        for k in kinds:
            turn[z, k] = add2(P, turn_px.pic('cluster', k), size)
    turn_tab = [(kinds.index(TURN[t][0]), TURN[t][1]) if t in TURN else (kinds.index('straight'), 0) for t in range(54)]
    angles = rb_angles()
    rb, rbc = {}, []
    for i, a in enumerate(angles):
        im, (cx, cy, mx) = turn_px.pic('cluster', 'rbn', arg=a, centre=True)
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
        f = fnt('SemiBold', sz)
        adv = max(round(f.getlength(d)) for d in '0123456789')
        for ch in DIGITS:
            nums[z, ch] = glyph(P, ch, f, adv if ch.isdigit() else None)
    units = {}
    for z, sz in enumerate(UNIT_SIZES):
        for u in UNITS:
            units[z, u] = word(P, u, fnt('Medium', sz), 0)
    words = [word(P, w, fnt('SemiBold', 8), 0.9) for w in WORDS]
    dirs = [word(P, d, fnt('SemiBold', 15 if len(d) == 1 else 11), 0) for d in DIRS]
    ptr = pointer(P)
    return dict(P=P, kinds=kinds, turn=turn, turn_tab=turn_tab, angles=angles, rb=rb, rbc=rbc, cells=cells, lanes=lanes,
                nums=nums, units=units, words=words, dirs=dirs, ptr=ptr)


def header(B):
    P = B['P']
    w = ['// generated by tools/art/bm16.py (CPA_own v1.9.16): the HUD bitmap guidance\'s pieces, coverage masks run-length coded.',
         '// Do not edit by hand.', '// clang-format off', '#pragma once', 'namespace hud {', 'namespace bg {',
         'struct Pc {', '  unsigned char w, h;', '  signed char dx, dy;  // from where it is put (a glyph: the pen at the baseline)',
         '  unsigned char adv;     // a glyph\'s advance', '  unsigned int at;', '  unsigned short n;', '};',
         'const int kArrowPx[2] = {%d, %d}, kLaneH[3] = {%d, %d, %d}, kLaneW[3] = {%s};' % (
             *ARROW, *LANE_H, ', '.join(str(round(38 * h / 40)) for h in LANE_H))]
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
    w.append('// the turn pictures: [size 60 / 30][drawing] = {route, side roads}; drawings: %s' % ', '.join(B['kinds']))
    w.append('const unsigned short kTurn[2][%d][2] = {' % nk)
    for z in range(2):
        w.append('  {' + ' '.join('{%d, %d},' % tuple(B['turn'][z, k]) for k in B['kinds']) + '},')
    w.append('};')
    w.append('// iAP2 maneuver type -> {drawing, mirrored} (tools/hud_art.py TURN; the roundabouts 6, 7, 19, 28-46 by kRb)')
    w.append('const unsigned char kTurnOf[54][2] = {' + ' '.join('{%d, %d},' % v for v in B['turn_tab']) + '};')
    nr = len(B['angles'])
    w.append('const unsigned short kRb[2][%d][2] = {' % nr)
    for z in range(2):
        w.append('  {' + ' '.join('{%d, %d},' % tuple(B['rb'][z, i]) for i in range(nr)) + '},')
    w.append('};')
    w.append('// the ring\'s centre in the 60 px square: x, y, and x when mirrored')
    w.append('const unsigned char kRbCentre[%d][3] = {' % nr + ' '.join('{%d, %d, %d},' % tuple(c) for c in B['rbc']) + '};')
    nc = len(B['cells'])
    w.append('// the lane cells (hudart.h kLaneCell order): [26 / 25 / 22 rows][cell] = {way to take, other ways}')
    w.append('const unsigned short kLane[3][%d][2] = {' % nc)
    for z in range(3):
        w.append('  {' + ' '.join('{%d, %d},' % tuple(B['lanes'][z, i]) for i in range(nc)) + '},')
    w.append('};')
    w.append('// digits, \':\' and \'.\' (index 10, 11) at %s px' % ', '.join(map(str, NUM_SIZES)))
    w.append('const unsigned short kNum[%d][12] = {' % len(NUM_SIZES))
    for z in range(len(NUM_SIZES)):
        w.append('  {' + ', '.join(str(B['nums'][z, ch]) for ch in DIGITS) + '},')
    w.append('};')
    w.append('const unsigned short kUnit[%d][5] = {  // km mi m yd ft (iAP2 units 0..4) at %s px' % (len(UNIT_SIZES), ', '.join(map(str, UNIT_SIZES))))
    for z in range(len(UNIT_SIZES)):
        w.append('  {' + ', '.join(str(B['units'][z, u]) for u in UNITS) + '},')
    w.append('};')
    w.append('enum { kWDriveTime, kWDistance, kWArrival, kWThen, kWExit };')
    w.append('const unsigned short kWord[%d] = {%s};' % (len(WORDS), ', '.join(map(str, B['words']))))
    w.append('const unsigned short kDir[8] = {%s};  // N NE E SE S SW W NW' % ', '.join(map(str, B['dirs'])))
    w.append('const unsigned short kPointer = %d;' % B['ptr'])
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
