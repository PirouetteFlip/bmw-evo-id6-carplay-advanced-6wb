#!/usr/bin/env python3
"""CPA_own v1.8.02 (v1.8.03: the cluster's card and tape): the compass shown without a route, 16 directions, at each terminal's own pixels -> src/hudcompass.h.

    python3 tools/art/compass_px.py src/hudcompass.h [sheet.png]

v2.1 (the owner, 2026-12-18): cells 0 and 2 are the HUD bitmap's arrow instead of the card: north up, pointing the way the
car goes, about 95 px long as seen on the cluster, 40 px on the HUD (heading_arrow); the card (rose) stays for cell 4 and the description below.
Four cells, drawn for each of the 16 headings (0, 22.5, .. 337.5 degrees; the owner's design of 2026-12-09):
  0 the cluster's picture cell, the 158 x 158 box (x 31..188 of its 221): a card that turns (N E S W upright, N in colour 8, the others
    4), ticks every 22.5 degrees (N E S W and 45 degrees colour 2, 22.5 degrees 3), a fixed pointer at the top (4); v1.8.03: the
    whole box, the pointer's tip at row 0 and the ring at row 157 (radius 69.6 px, letters 20 px; the owner: room enough there)
  1 the cluster's lane cell 283 x 40: a tape, 150 degrees across; v1.8.03 in the HUD's look (the owner): N E S W letters 23 px high
    at mid height (N in 8), 45 degrees a long bar (2, rows 7..33), 22.5 degrees a short one (3, rows 12..28), 5 px wide, no pointer
  2 the HUD's picture cell, the 72 x 72 box (x 24..95 of its 120): the card without the 22.5 degree ticks
  3 the HUD's lane cell 184 x 17 (its own rows 0..16; drawn at 73..89): N E S W only, 45 degrees a long bar (2), 22.5 degrees a
    short one (3), no pointer and no mark in the middle (the card's pointer above it is the reference)
  4 v1.9.04: the 6WA layout's picture, its box (70,20)-(170,120): cell 0's card at 100 x 100 px, letters 13 px (20 * 100 / 158).
    hud.h draws it through polygon(), so a MINI's or a fitted box gets it scaled as the old arrows are (the owner, 2026-12-11)
Each cell is drawn as a bitmap first (letters: Inter Display Bold, SIL OFL 1.1, 8x supersampled, half coverage), then every
4-connected part of a colour becomes polygons with corners on whole pixels that draw exactly it, the outline's pixels included
(tools/hud_art_px.py's comp_polys, checked by drawing them back). The pieces of one colour are listed in chain order with their
first corner where the chain enters them, so hud.h can send them one by one (the car-verified way) or join a colour's pieces into
one polygon with zero-width bridges (Test: v1.8.02's bridge scenes). Flags: 1 the pointer (left out while GPS is lost), 2 the
letter N (the HUD at night: colour 6, its 8 being orange like 4 there)."""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hud_art_px import comp_polys, draw_back, MAXP  # noqa: E402

INTER = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
SS = 8
PTR = 14    # the pointer's label: colour 4, flag 1
LAB16 = {0: 'N', 45: 'NE', 90: 'E', 135: 'SE', 180: 'S', 225: 'SW', 270: 'W', 315: 'NW'}

_fonts = {}


def font_for_cap(cap):
    if cap not in _fonts:
        size = cap * SS * 2
        f = ImageFont.truetype(INTER, size)
        b = f.getbbox('H')
        _fonts[cap] = ImageFont.truetype(INTER, int(round(size * cap * SS / (b[3] - b[1]))))
    return _fonts[cap]


def glyph_mask(text, cap):
    f = font_for_cap(cap)
    b = f.getbbox(text)
    W = ((b[2] - b[0]) // SS + 4) * SS
    H = (cap + 6) * SS
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((2 * SS - b[0], 2 * SS - f.getbbox('H')[1]), text, font=f, fill=255)
    a = np.array(im, dtype=np.float32).reshape(H // SS, SS, W // SS, SS).mean(axis=(1, 3))
    m = a >= 127.5
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


class Cell:
    def __init__(s, W, H):
        s.W, s.H = W, H
        s.lab = np.zeros((H, W), np.uint8)

    def poly(s, pts, col):
        im = Image.new('L', (s.W, s.H), 0)
        ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=1, outline=1)
        s.lab[np.array(im) > 0] = col

    def rect(s, x0, y0, x1, y1, col):
        s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col)

    def text(s, t, cap, cx, cy, col):
        m = glyph_mask(t, cap)
        h, w = m.shape
        x0, y0 = int(round(cx - (w - 1) / 2)), int(round(cy - (h - 1) / 2))
        for yy in range(h):
            for xx in range(w):
                X, Y = x0 + xx, y0 + yy
                if m[yy, xx] and 0 <= X < s.W and 0 <= Y < s.H:
                    s.lab[Y, X] = col

    def tick(s, cx, cy, ang, r0, r1, wd, col):
        a = math.radians(ang - 90)
        dx, dy = math.cos(a), math.sin(a)
        k = (wd - 1) / wd   # the outline's pixels are filled too: a band half a pixel narrower stays wd px wide
        nx, ny = -dy * wd / 2 * k, dx * wd / 2 * k
        s.poly([(cx + dx * r0 + nx, cy + dy * r0 + ny), (cx + dx * r1 + nx, cy + dy * r1 + ny),
                (cx + dx * r1 - nx, cy + dy * r1 - ny), (cx + dx * r0 - nx, cy + dy * r0 - ny)], col)


def rose(S, h, hud, cap=None):
    hw, ph = round(S * 0.06), S * 0.10
    if hud:
        c, cy, r = S // 2, round(S * 0.53), S * 0.41
        cap = 10
    else:   # v1.8.03: the cluster's card fills its box top to bottom (the pointer's tip at row 0, the ring at row S - 1)
        c = S // 2
        r = (S - 1 - ph - 2) / 2
        cy = S - 1 - r
        cap = cap or round(19 * r / (S * 0.41))
    C = Cell(S, S)
    for i in range(16):
        a = i * 22.5 - h
        if i % 4 == 0:
            C.tick(c, cy, a, r * 0.80, r, 3 if hud else 4, 2)
        elif i % 2 == 0:
            C.tick(c, cy, a, r * 0.86, r, 3, 2)
        elif not hud:
            C.tick(c, cy, a, r * 0.92, r, 3, 3)
    for k, l in ((0, 'N'), (90, 'E'), (180, 'S'), (270, 'W')):
        a = math.radians(k - h - 90)
        C.text(l, cap, c + math.cos(a) * r * 0.56, cy + math.sin(a) * r * 0.56, 8 if l == 'N' else 4)
    t = cy - r - 2
    C.poly([(c - hw, max(0, round(t - ph))), (c + hw, max(0, round(t - ph))), (c, round(t))], PTR)
    return C, (lambda x, y: math.atan2(x - c, -(y - cy)) % (2 * math.pi))


def tape(W, H, h, hud):
    cx, step = W // 2, W / 150.0 * 22.5
    C = Cell(W, H)
    for i in range(-8, 9):
        d = (h + i * 22.5) % 360
        x = int(round(cx + i * step))
        if x < 3 or x > W - 4:
            continue
        lab = LAB16.get(int(d)) if d == int(d) else None
        if hud:
            if lab and d % 90 == 0:
                C.text(lab, 11, x, 8, 8 if lab == 'N' else 4)
            else:
                y0, y1 = (3, 13) if d % 45 == 0 else (5, 11)
                C.rect(x - 1, y0, x + 1, y1, 2 if d % 45 == 0 else 3)
        else:   # v1.8.03 (the owner): the HUD's look, larger: N E S W letters, 45 degrees a long bar, 22.5 degrees a short one
            if lab and d % 90 == 0:
                C.text(lab, 23, x, H // 2, 8 if lab == 'N' else 4)
            else:
                y0, y1 = (7, 33) if d % 45 == 0 else (12, 28)
                C.rect(x - 2, y0, x + 2, y1, 2 if d % 45 == 0 else 3)
    return C, (lambda x, y: x)


NEEDLE = ((0, -27), (-17, 22), (0, 13), (17, 22))   # bm16.py's navigation arrow (v1.9.18), 49 px long, from its centre


def heading_arrow(S, h, L):
    """v2.1 (the owner, 2026-12-18): the HUD bitmap's arrow without a route, as polygons: north up, the arrow pointing the way
    the car goes (h degrees clockwise from north), L px long as drawn (the rounded tip and back corners make it about 7/8 of that
    as seen), centred on the box; tip rounded 2 px and back corners 3 px at 49 px
    (bm16.py's needle), scaled with it; colour 4, grey (3) while the GPS is lost (hud.h cmpCell)"""
    from scipy.ndimage import distance_transform_edt as edt
    k, Z = L / 49.0, S * SS
    c = S / 2.0
    im = Image.new('L', (Z, Z), 0)
    ImageDraw.Draw(im).polygon([((c + x * k) * SS, (c + y * k) * SS) for x, y in NEEDLE], fill=255)
    m = np.array(im) > 0

    def opened(r):
        inner = edt(m) > r
        return edt(~inner) <= r
    base, tip = opened(3 * k * SS), opened(2 * k * SS)
    cut = int((c - 10 * k) * SS)   # the tip's part: above the back corners
    base[:cut] = base[:cut] | tip[:cut]
    big = Image.fromarray((base * 255).astype(np.uint8)).rotate(-h, resample=Image.BICUBIC, center=(c * SS, c * SS))
    a = np.array(big, dtype=np.float32).reshape(S, SS, S, SS).mean(axis=(1, 3))
    C = Cell(S, S)
    C.lab[a >= 127.5] = 4
    return C, (lambda x, y: math.atan2(x - c, -(y - c)) % (2 * math.pi))


CELLS = [  # (name, W, H, drawing)
    ('cluster arrow', 158, 158, lambda h: heading_arrow(158, h, 112)),  # v2.1: was rose(158, h, False)
    ('cluster tape', 283, 40, lambda h: tape(283, 40, h, False)),
    ('HUD arrow', 72, 72, lambda h: heading_arrow(72, h, 46)),          # v2.1: was rose(72, h, True)
    ('HUD tape', 184, 17, lambda h: tape(184, 17, h, True)),
    ('6WA card', 100, 100, lambda h: rose(100, h, False, 13)),  # v1.9.04
]
ORDER = (3, 2, PTR, 4, 8)   # dark first


def pieces_of(C, key):
    """[(colour, flag, points)] in drawing order: by colour, each colour's parts in chain order, each rotated to its entry corner"""
    out = []
    for lab in ORDER:
        mask = C.lab == lab
        if not mask.any():
            continue
        parts = []
        n, comp = cv2.connectedComponents(mask.astype(np.uint8), connectivity=4)
        for i in range(1, n):
            m = comp == i
            ys, xs = np.nonzero(m)
            for p in comp_polys(m):
                parts.append((key(xs.mean(), ys.mean()), p))
        parts.sort(key=lambda t: t[0])
        polys = [p for _, p in parts]
        assert np.array_equal(draw_back(polys, mask.shape), mask)
        prev = None
        for i, p in enumerate(polys):
            assert 3 <= len(p) <= MAXP
            if prev is None:
                nxt = polys[i + 1] if i + 1 < len(polys) else p
                ci = min(range(len(p)), key=lambda k: min(math.dist(p[k], v) for v in nxt))
            else:
                ci = min(range(len(p)), key=lambda k: math.dist(p[k], prev))
            p = p[ci:] + p[:ci]
            prev = p[0]
            col = 4 if lab == PTR else lab
            flag = 1 if lab == PTR else 2 if lab == 8 else 0
            out.append((col, flag, p))
    return out


def build():
    return [[pieces_of(*fn(i * 22.5)) for i in range(16)] for _, _, _, fn in CELLS]


def header(sets):
    pts, pcs, idx = [], [], []
    for cell in sets:
        row = []
        for dirn in cell:
            row.append((len(pcs), len(dirn)))
            for col, flag, p in dirn:
                pcs.append((col, flag, len(p), len(pts)))
                pts += p
        idx.append(row)
    L = ['// Generated by tools/art/compass_px.py (CPA_own v1.8.03): do not edit. The compass without a route, 16 headings, at each',
         '// terminal\'s pixels; letters from Inter Display Bold (SIL Open Font License 1.1). See that tool for the layout.',
         '#pragma once', 'namespace compass {', 'struct Piece {', '  unsigned char col, flag, n;  // flag 1 the pointer, 2 the letter N',
         '  unsigned short at;           // its first corner in kPts (corner = 2 shorts)', '};',
         'struct Dir {', '  unsigned short at;  // its first piece in kPiece', '  unsigned char n;', '};',
         'const int kCells = %d, kDirs = 16;' % len(sets),
         '// clang-format off',
         'const short kPts[] = {']
    flat = [v for p in pts for v in p]
    for i in range(0, len(flat), 24):
        L.append('  ' + ', '.join(str(v) for v in flat[i:i + 24]) + ',')
    L.append('};')
    L.append('const Piece kPiece[] = {')
    for i in range(0, len(pcs), 8):
        L.append('  ' + ' '.join('{%d, %d, %d, %d},' % p for p in pcs[i:i + 8]))
    L.append('};')
    L.append('const Dir kDir[kCells][kDirs] = {')
    for row in idx:
        L.append('  {' + ' '.join('{%d, %d},' % d for d in row) + '},')
    L.append('};')
    L += ['// clang-format on', '}  // namespace compass', '']
    return '\n'.join(L), len(pts), len(pcs)


PAL = {0: (16, 18, 22), 2: (205, 205, 200), 3: (110, 106, 100), 4: (248, 248, 244), 6: (248, 248, 244), 8: (225, 45, 40)}


def sheet(sets, path):
    tiles = []
    for ci, (name, W, H, _) in enumerate(CELLS):
        k = 2 if W > 100 else 4
        row = []
        for d in sets[ci]:
            im = Image.new('RGB', (W, H), PAL[0])
            for col, flag, p in d:
                m = Image.new('1', (W, H), 0)
                ImageDraw.Draw(m).polygon(p, fill=1, outline=1)
                im.paste(PAL[col], mask=m)
            row.append(im.resize((W * k, H * k), Image.NEAREST))
        tiles.append(row)
    Wt = max(sum(t.width + 8 for t in r[:8]) for r in tiles) + 8
    Ht = sum(r[0].height * 2 + 24 for r in tiles) + 8
    out = Image.new('RGB', (Wt, Ht), (52, 52, 56))
    y = 8
    for r in tiles:
        for half in (0, 1):
            x = 8
            for t in r[half * 8:half * 8 + 8]:
                out.paste(t, (x, y))
                x += t.width + 8
            y += t.height + 8
        y += 8
    out.save(path)


def main(out, png=None):
    sets = build()
    text, npts, npcs = header(sets)
    Path(out).write_text(text)
    print('%s: %d pieces, %d corners' % (out, npcs, npts))
    if png:
        sheet(sets, png)


if __name__ == '__main__':
    main(*sys.argv[1:])
