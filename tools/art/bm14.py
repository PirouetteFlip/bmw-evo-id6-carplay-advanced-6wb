#!/usr/bin/env python3
"""CPA_own v1.9.14 (the owner, 2026-12-14): the bitmap tests' pieces, coded as C05 data in the 6WB's format 0x81, into
src/hudbm14.h. Do not edit the header by hand:

    python3 tools/art/bm14.py src/hudbm14.h [sheet.png]

hud.h puts the pieces together at run time into one picture of the HUD's junction-view cell 44 (184 x 89) and codes it again
(bmPut, bmEnc), so the test also measures that work on the head unit. The layout in 44 is a guess until the ruler step shows it:
the arrow's 72 x 72 box at x 24..95, y 0..71 (as in cell 31), the lanes in rows 72..88, a lane every 22 px centred on x 60 (as in
cell 35). The look ("the improved version", the owner 12:17: the concept kept, better by bitmap): the same shapes as now
(turn_px, lanes_px 'h17', compass_px's layout), smooth edges, the lanes in the owner's choice 3 of 11:42 (not grey, can white,
recommended sky blue, by day and by night), the route white with a slight fade and a sky-blue glow (the HUD shows no black, so no
outline), side roads blue-grey; the compass with a faint ring, ticks in three levels, N red, the pointer sky blue, the tape fading
at both ends.

Pieces (day and night where it matters):
  arrow   'exit' and 'right', 72 x 72
  lane    ways s l r u x states not / can / recommended, 29 x 17 (the 23 px lane drawing with 3 px for the glow each side)
  card    the compass card for 0, 45 .. 315 degrees (day), 72 x 72; tape  the HUD's tape for the same, 184 x 17
  digit   0..9, 24 x 40 (the frame-rate step's counter)
  window  184 x 89: a red frame round a transparent window (which is on top, our polygon cell or 44)
  alpha   184 x 89: white and sky blue at alpha 255 .. 32, and white made darker instead (does the HUD blend?)
  lanes35 184 x 17: five lanes (left not, straight can, straight recommended, straight can, right not), for the lane cell 35

Putting together (`put`, the same rule as hud.h bmPut): a pixel with alpha 0 changes nothing; onto an empty pixel or with alpha
255 it is copied; else each colour becomes (old * (255 - a) + new * a) * 257 + 32768 >> 16 and the alpha the larger of the two.
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bm_test  # noqa: E402
import lanes_px  # noqa: E402
import turn_px  # noqa: E402

CW, CH = 184, 89          # cell 44
AX, AY = 24, 0            # the arrow's box in 44 (a guess)
LY = 72                   # the lanes' first row in 44 (a guess)
LCX, PITCH, LM = 60, 22, 3
SS = 4
INTER = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'

LANE3 = {'day': ((95, 95, 95), (250, 250, 250), (70, 185, 255)), 'night': ((75, 75, 75), (215, 215, 215), (60, 160, 240))}
ACC = {'day': (70, 185, 255), 'night': (60, 160, 240)}
CTX = {'day': (80, 98, 120), 'night': (58, 72, 92)}
ROUTE = {'day': (255, 255, 255), 'night': (228, 228, 228)}
NRED = (255, 84, 60)
WAYS = 'slru'
HEADINGS = (0, 45, 90, 135, 180, 225, 270, 315)


def paint(im, mask, col, at=(0, 0)):
    im.paste(Image.new('RGBA', mask.size, tuple(col) + (255,)), at, mask)


def glow(mask, r, strength):
    g = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(r))
    return g.point(lambda v: int(v * strength))


def arrow(kind, t):
    im = Image.new('RGBA', (72, 72), (0, 0, 0, 0))
    big = turn_px.pic('cluster', kind)                         # the same design, drawn larger, made smaller: smooth edges
    ctx = big.point(lambda v: 255 if v == 120 else 0).resize((72, 72), Image.BOX)
    rte = big.point(lambda v: 255 if v == 255 else 0).resize((72, 72), Image.BOX)
    paint(im, glow(rte, 2.2, 0.55), ACC[t])
    paint(im, ctx, CTX[t])
    grad = Image.new('RGBA', (72, 72))
    gp = grad.load()
    for y in range(72):
        f = 1.0 - 0.22 * max(0.0, (y - 30) / 41)
        c = tuple(int(v * f) for v in ROUTE[t])
        for x in range(72):
            gp[x, y] = c + (255,)
    im.paste(grad, (0, 0), rte)
    return im


def lane(way, st, t):
    kind = {'s': 's', 'l': 'l', 'r': 'l~', 'u': 'u'}[way]
    m = lanes_px.cell('h17', kind, way).point(lambda v: 255 if v else 0)
    m2 = m.resize((m.size[0] * SS, m.size[1] * SS), Image.NEAREST).filter(ImageFilter.GaussianBlur(SS * 0.45))
    m2 = m2.point(lambda v: min(255, int(v * 1.25))).resize(m.size, Image.BOX)
    im = Image.new('RGBA', (23 + 2 * LM, 17), (0, 0, 0, 0))
    mp = Image.new('L', im.size, 0)
    mp.paste(m, (LM, 0))
    m2p = Image.new('L', im.size, 0)
    m2p.paste(m2, (LM, 0))
    if st == 2:
        paint(im, glow(mp, 1.6, 0.5), ACC[t])
    paint(im, m2p, LANE3[t][st])
    return im


def card(h):
    S = 72 * SS
    c = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    cx, cy, r = S / 2, S * 0.53, S * 0.41
    dim = (70, 80, 92)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=dim, width=int(SS * 1.1))
    for i in range(16):
        a = math.radians(i * 22.5 - h - 90)
        if i % 4 == 0:
            r0, wd, col = 0.78, 2.6, ROUTE['day']
        elif i % 2 == 0:
            r0, wd, col = 0.86, 2.0, (170, 175, 180)
        else:
            r0, wd, col = 0.92, 1.4, dim
        d.line([(cx + math.cos(a) * r * r0, cy + math.sin(a) * r * r0), (cx + math.cos(a) * r, cy + math.sin(a) * r)],
               fill=col, width=int(wd * SS))
    f = ImageFont.truetype(INTER, 13 * SS)
    for k, l in ((0, 'N'), (90, 'E'), (180, 'S'), (270, 'W')):
        a = math.radians(k - h - 90)
        d.text((cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55), l, font=f, fill=NRED if l == 'N' else ROUTE['day'],
               anchor='mm')
    hw, ph, top = S * 0.07, S * 0.11, cy - r - 2 * SS
    d.polygon([(cx - hw, top - ph), (cx + hw, top - ph), (cx, top)], fill=ACC['day'])
    return c.resize((72, 72), Image.LANCZOS)


def tape(h):
    TW, TH = 184 * SS, 17 * SS
    tp = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(tp)
    step = TW / 150.0 * 22.5
    ft = ImageFont.truetype(INTER, 12 * SS)
    dim = (70, 80, 92)
    for i in range(-8, 9):
        deg = (h + i * 22.5) % 360
        x = TW / 2 + i * step
        if abs(deg % 90) < 1e-6:
            lab = {0: 'N', 90: 'E', 180: 'S', 270: 'W'}[int(round(deg)) % 360]
            d.text((x, TH / 2), lab, font=ft, fill=NRED if lab == 'N' else ROUTE['day'], anchor='mm')
        elif abs(deg % 45) < 1e-6:
            d.rounded_rectangle((x - 1.2 * SS, 3 * SS, x + 1.2 * SS, 14 * SS), radius=SS, fill=(200, 205, 210))
        else:
            d.rounded_rectangle((x - 0.9 * SS, 6 * SS, x + 0.9 * SS, 11 * SS), radius=SS, fill=dim)
    d.polygon([(TW / 2 - 3 * SS, 0), (TW / 2 + 3 * SS, 0), (TW / 2, 3.5 * SS)], fill=ACC['day'])
    tp = tp.resize((184, 17), Image.LANCZOS)
    a = np.asarray(tp).copy()
    xs = np.arange(184)
    fade = np.clip((92 - np.abs(xs - 92)) / 40.0, 0, 1) ** 0.8
    a[..., 3] = (a[..., 3] * fade).astype(np.uint8)
    return Image.fromarray(a)


def digit(n):
    im = Image.new('RGBA', (24 * SS, 40 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 * SS, 20 * SS), str(n), font=ImageFont.truetype(INTER, 38 * SS), fill=(255, 255, 255), anchor='mm')
    a = np.asarray(im.resize((24, 40), Image.LANCZOS)).copy()
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)  # whole pixels: fewer runs (the counter is about speed, not looks)
    a[..., :3] = 255
    return Image.fromarray(a)


def window():
    im = Image.new('RGBA', (CW, CH), (230, 40, 40, 255))
    ImageDraw.Draw(im).rectangle((40, 15, 143, 73), fill=(0, 0, 0, 0))
    return im


def alpha():
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, a in enumerate((255, 192, 128, 96, 64, 32)):
        x = 2 + 30 * k
        d.rectangle((x, 2, x + 27, 27), fill=(255, 255, 255, a))                   # white, alpha a
        d.rectangle((x, 31, x + 27, 56), fill=(a, a, a, 255))                       # white made darker, opaque
        d.rectangle((x, 60, x + 27, 86), fill=ACC['day'] + (a,))                     # sky blue, alpha a
    return im


def lane_x(i, n):
    """a lane piece's left edge in 44 (hud.h bmLaneX: no division)"""
    return LCX - 11 - LM + i * PITCH - (n - 1) * 11


def lanes35():
    im = Image.new('RGBA', (CW, 17), (0, 0, 0, 0))
    for i, (w, s) in enumerate((('l', 0), ('s', 1), ('s', 2), ('s', 1), ('r', 0))):
        put(im, lane(w, s, 'day'), lane_x(i, 5), 0)
    return im


def put(im, piece, x0, y0):
    """hud.h bmPut's rule, on RGBA images (the reference for the tests)"""
    px, pc = im.load(), piece.load()
    for j in range(piece.size[1]):
        for i in range(piece.size[0]):
            x, y = x0 + i, y0 + j
            if not (0 <= x < im.size[0] and 0 <= y < im.size[1]):
                continue
            r, g, b, a = pc[i, j]
            if a == 0:
                continue
            o = px[x, y]
            if a == 255 or o[3] == 0:
                px[x, y] = (r, g, b, a)
                continue
            f = lambda q, n: ((q * (255 - a) + n * a) * 257 + 32768) >> 16
            px[x, y] = (f(o[0], r), f(o[1], g), f(o[2], b), max(o[3], a))


def norm(im):
    """as the coded data has it: a pixel with alpha 0 all zero"""
    a = np.asarray(im.convert('RGBA')).copy()
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a)


# scenes the HUD test and the tests share: (arrow, ((way, state), ...))
SCENES = (('exit', (('s', 0), ('s', 0), ('s', 1), ('r', 2))), ('right', (('l', 0), ('s', 1), ('r', 2))))


def scene(k, t):
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    kind, lanes = SCENES[k]
    put(im, norm(arrow(kind, t)), AX, AY)
    for i, (w, s) in enumerate(lanes):
        put(im, norm(lane(w, s, t)), lane_x(i, len(lanes)), LY)
    return im


def compass(h):
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    put(im, norm(card(h)), AX, AY)
    put(im, norm(tape(h)), 0, LY)
    return im


def pieces():
    out = []
    for kind in ('exit', 'right'):
        for t in ('day', 'night'):
            out.append(('Arrow_%s_%s' % (kind, t), norm(arrow(kind, t))))
    for t in ('day', 'night'):
        for w in WAYS:
            for s in range(3):
                out.append(('Lane_%s_%s%d' % (t, w, s), norm(lane(w, s, t))))
    for h in HEADINGS:
        out.append(('Card%d' % h, norm(card(h))))
    for h in HEADINGS:
        out.append(('Tape%d' % h, norm(tape(h))))
    for n in range(10):
        out.append(('Digit%d' % n, norm(digit(n))))
    out += [('Window', norm(window())), ('Alpha', norm(alpha())), ('Lanes35', norm(lanes35()))]
    return out


def arr(name, data):
    lines = ['// %s: %d bytes' % (name, len(data)), 'const unsigned char kB14d%s[] = {' % name]
    for i in range(0, len(data), 24):
        lines.append('    ' + ', '.join('0x%02x' % b for b in data[i:i + 24]) + ',')
    lines.append('};')
    return lines


def main(out, sheet=None):
    ps = pieces()
    lines = ['// Generated by tools/art/bm14.py: do not edit. v1.9.14 the bitmap tests\' pieces as C05 data, format 0x81 (the 6WB).',
             '// clang-format off', '#pragma once', '', 'struct B14 { const unsigned char *d; unsigned n; };', '']
    names = []
    for name, im in ps:
        data = bm_test.rle32(im)
        assert bm_test.unrle32(data).tobytes() == im.tobytes(), name
        lines += arr(name, data)
        names.append(name)
    lines.append('')

    def ref(n):
        return '{kB14d%s, sizeof kB14d%s}' % (n, n)
    lines.append('const B14 kB14Arrow[2][2] = {{%s, %s}, {%s, %s}};  // [exit, right][day, night]' % (
        ref('Arrow_exit_day'), ref('Arrow_exit_night'), ref('Arrow_right_day'), ref('Arrow_right_night')))
    lines.append('const B14 kB14Lane[2][4][3] = {  // [day, night][s l r u][not can recommended]')
    for t in ('day', 'night'):
        lines.append('    {' + ', '.join('{' + ', '.join(ref('Lane_%s_%s%d' % (t, w, s)) for s in range(3)) + '}' for w in WAYS) + '},')
    lines.append('};')
    lines.append('const B14 kB14Card[8] = {%s};  // 0, 45 .. 315 degrees' % ', '.join(ref('Card%d' % h) for h in HEADINGS))
    lines.append('const B14 kB14Tape[8] = {%s};' % ', '.join(ref('Tape%d' % h) for h in HEADINGS))
    lines.append('const B14 kB14Digit[10] = {%s};' % ', '.join(ref('Digit%d' % n) for n in range(10)))
    lines += ['const B14 kB14Window = %s;' % ref('Window'), 'const B14 kB14Alpha = %s;' % ref('Alpha'),
              'const B14 kB14Lanes35 = %s;' % ref('Lanes35'), '// clang-format on', '']
    open(out, 'w').write('\n'.join(lines))
    if sheet:
        shots = [scene(0, 'day'), scene(1, 'day'), scene(0, 'night'), compass(45), window(), alpha()]
        s = Image.new('RGBA', ((CW + 6) * 3, (CH + 6) * 2), (40, 40, 40, 255))
        for k, im in enumerate(shots):
            bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
            bg.alpha_composite(im)
            s.paste(bg, ((CW + 6) * (k % 3) + 3, (CH + 6) * (k // 3) + 3))
        s = s.resize((s.size[0] * 3, s.size[1] * 3), Image.NEAREST)
        s.save(sheet)


if __name__ == '__main__':
    main(*sys.argv[1:])
