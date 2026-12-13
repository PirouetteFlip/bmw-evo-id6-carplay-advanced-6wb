#!/usr/bin/env python3
"""v1.9.12 Test: bitmap (the owner, 2026-12-14): the test pictures, coded as C05 picture data in the 6WB's format 0x81, into
src/hudbmtest.h. Do not edit the header by hand:

    python3 tools/art/bm_test.py src/hudbmtest.h [sheet.png]

Format 0x81 (the 6WB HUD, as clusterhud's src/render/c05.c, MIT, and nbtevo-carplay-advanced's tools/hud_c05.py write it; seen
there in emulation only): [width u16 BE][height u16 BE] + per row run-length coded pixels of 4 bytes in the order A, B, G, R (alpha 0
= nothing drawn): 0x80 | n then one pixel = that pixel n times (2..127), or n then n pixels as they are (1..127); runs never cross a
row; the whole padded to 8 bytes. Alpha is sent as it is (not cut to 0 / 255): the colour bands' last rows ask whether the HUD
blends.

Pictures (all 120 x 72, the HUD's picture buffer, except the first):
  small   40 x 24: white with a red, a green and a blue square (which cells take a bitmap)
  bands   12 hues x 6 brightness levels, a grey ramp, white at alpha 255 / 192 / 128 / 64
  mono    the right turn of tools/art/turn_px.py (HUD 72 px) in the polygons' own colours: route white, context dark brown
  colour  the same turn, route a yellow-to-red gradient with a light outline, context light blue
  colourL the same, mirrored (the left turn: two pictures to swap)
  smooth  an antialiased ring, line and disc (drawn at 4x, downscaled over black)
  half    the left half transparent, the right half colour stripes
"""
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import turn_px  # noqa: E402

W, H = 120, 72


def rle32(img):
    """img: RGBA -> the 0x81 data"""
    w, h = img.size
    px = img.load()
    d = bytearray([w >> 8, w & 255, h >> 8, h & 255])

    def word(i, j):
        r, g, b, a = px[i, j]
        return bytes((0, 0, 0, 0)) if a == 0 else bytes((a, b, g, r))
    for j in range(h):
        row = [word(i, j) for i in range(w)]
        i = 0
        while i < w:
            n = 1
            while i + n < w and row[i + n] == row[i] and n < 127:
                n += 1
            if n >= 2:
                d.append(0x80 | n)
                d += row[i]
                i += n
                continue
            n = 1
            while i + n < w and n < 127 and (i + n + 1 >= w or row[i + n] != row[i + n + 1]):
                n += 1
            d.append(n)
            for q in row[i:i + n]:
                d += q
            i += n
    d += bytes(-len(d) % 8)
    return bytes(d)


def unrle32(data):
    """the other way (tests): -> RGBA image"""
    w, h = data[0] << 8 | data[1], data[2] << 8 | data[3]
    img = Image.new('RGBA', (w, h))
    px = img.load()
    p = 4
    for j in range(h):
        i = 0
        while i < w:
            c = data[p]
            p += 1
            if c & 0x80:
                a, b, g, r = data[p:p + 4]
                p += 4
                for _ in range(c & 0x7f):
                    px[i, j] = (r, g, b, a)
                    i += 1
            else:
                for _ in range(c):
                    a, b, g, r = data[p:p + 4]
                    p += 4
                    px[i, j] = (r, g, b, a)
                    i += 1
        if i != w:
            raise ValueError('row %d: %d pixels' % (j, i))
    return img


def hsv(h, v):
    """hue 0..11 (30 degrees each) at full saturation, value v 0..1"""
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h / 12.0, 1.0, v)
    return (round(r * 255), round(g * 255), round(b * 255), 255)


def small():
    im = Image.new('RGBA', (40, 24), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for k, c in enumerate(((255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255))):
        d.rectangle((4 + 12 * k, 8, 11 + 12 * k, 15), fill=c)
    return im


def bands():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, v in enumerate((1.0, 0.8, 0.6, 0.4, 0.25, 0.12)):
        for k in range(12):
            d.rectangle((10 * k, 10 * r, 10 * k + 9, 10 * r + 9), fill=hsv(k, v))
    for k in range(12):
        g = 255 - k * 21
        d.rectangle((10 * k, 60, 10 * k + 9, 65), fill=(g, g, g, 255))
    for k, a in enumerate((255, 192, 128, 64)):
        d.rectangle((30 * k, 66, 30 * k + 29, 71), fill=(255, 255, 255, a))
    return im


def arrow(colour, mirror=False):
    t = turn_px.pic('hud', 'right', mirror=mirror)  # 72 x 72: 0 nothing, 120 context, 255 route
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    src = t.load()
    px = im.load()
    for j in range(72):
        for i in range(72):
            v = src[i, j]
            if not v:
                continue
            if not colour:
                c = (252, 252, 252, 255) if v == 255 else (72, 20, 0, 255)
            elif v == 255:
                f = j / 71.0
                c = (255, round(224 - 176 * f), round(32 * (1 - f)), 255)
            else:
                c = (90, 170, 255, 255)
            px[24 + i, j] = c
    if colour:  # a light outline around the route
        out = im.copy()
        po = out.load()
        for j in range(H):
            for i in range(W):
                if px[i, j][3]:
                    continue
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = i + di, j + dj
                    if 0 <= a < W and 0 <= b < H and src_route(src, a - 24, b):
                        po[i, j] = (255, 255, 230, 255)
                        break
        im = out
    return im


def src_route(src, i, j):
    return 0 <= i < 72 and 0 <= j < 72 and src[i, j] == 255


def smooth():
    k = 4
    big = Image.new('RGB', (W * k, H * k), (0, 0, 0))
    d = ImageDraw.Draw(big)
    d.ellipse((8 * k, 6 * k, 68 * k, 66 * k), outline=(0, 255, 120), width=6 * k)
    d.line((74 * k, 66 * k, 116 * k, 6 * k), fill=(255, 0, 200), width=3 * k)
    for r in range(14, 0, -1):  # a disc that gets brighter to its middle
        g = 255 - r * 12
        d.ellipse(((95 - r) * k, (40 - r) * k, (95 + r) * k, (40 + r) * k), fill=(g, g, 255))
    sm = big.resize((W, H), Image.LANCZOS)
    im = Image.new('RGBA', (W, H))
    for j in range(H):
        for i in range(W):
            r, g, b = sm.getpixel((i, j))
            im.putpixel((i, j), (r, g, b, 255 if r + g + b > 6 else 0))
    return im


def half():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(6):
        d.rectangle((60 + 10 * k, 0, 69 + 10 * k, H - 1), fill=hsv(2 * k, 1.0))
    return im


def pictures():
    return [('Small', small()), ('Bands', bands()), ('Mono', arrow(False)), ('ColourR', arrow(True)),
            ('ColourL', arrow(True, True)), ('Smooth', smooth()), ('Half', half())]


def main(out, sheet=None):
    pics = pictures()
    lines = ['// Generated by tools/art/bm_test.py: do not edit. v1.9.12 Test: bitmap\'s pictures as C05 data, format 0x81 (the 6WB).',
             '#pragma once', '']
    for name, im in pics:
        data = rle32(im)
        want = b''.join(bytes((0, 0, 0, 0)) if p[3] == 0 else bytes(p) for p in im.getdata())
        assert unrle32(data).tobytes() == want, name
        lines.append('// %s: %d x %d, %d bytes' % (name, im.size[0], im.size[1], len(data)))
        lines.append('const unsigned char kBm%s[] = {' % name)
        for i in range(0, len(data), 24):
            lines.append('    ' + ', '.join('0x%02x' % b for b in data[i:i + 24]) + ',')
        lines.append('};')
        lines.append('const unsigned kBm%sLen = %d;' % (name, len(data)))
        lines.append('')
    open(out, 'w').write('\n'.join(lines))
    if sheet:
        s = Image.new('RGBA', (130 * len(pics), 90), (40, 40, 40, 255))
        for k, (name, im) in enumerate(pics):
            bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
            bg.alpha_composite(im)
            s.paste(bg, (130 * k + 5, 5))
        s.save(sheet)


if __name__ == '__main__':
    main(*sys.argv[1:])
