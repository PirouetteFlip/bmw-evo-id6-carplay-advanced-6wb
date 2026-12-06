"""v1.6 (design stage, not used by the build yet): the turn pictures of tools/art/big2.py (the navigation app's look: swept head,
round corners, round joints) drawn at each terminal's own pixels (cluster 105 x 105, HUD 48 x 48: the arrow's square of the
158 / 72 box) instead of one drawing scaled in the car. Same shapes and sizes as v1.5.02's fit (basic x1.3, keep x1.12, exits
x1.1); what is snapped: stem and bar widths whole pixels, their edges on pixel edges, straight lengths whole pixels, so heads are
mirror images about their axis and nothing depends on the car's rounding.
pic(size, kind, mirror=False) -> PIL 'L' image side x side (0, 120 context, 255 route)."""
import math
from PIL import Image, ImageDraw
import big2
import digits

SS = 8
SIDE = {'cluster': 158, 'hud': 72}   # v1.7.06: the whole box (the lanes went to the lane cell); v1.6-v1.7.05: 105 / 48, 2/3 of it
RATIO = {'straight': 1.3, 'right': 1.3, 'uturn': 1.3, 'slight': 1.3, 'sharp': 1.3, 'keep': 1.12, 'exit': 1.1}
BOTTOM = ('sharp', 'exit')
C = 300


class Lay:   # one tone of the drawing, moved half a pixel for an odd stem
    def __init__(s, im, white, off): s.d, s.white, s.off = ImageDraw.Draw(im), white, off
    def _ok(s, fill): return fill == 0 or (fill == 255) == s.white
    def polygon(s, p, fill=255, **k):
        if s._ok(fill): s.d.polygon([(x + s.off, y) for x, y in p], fill=255 if fill else 0)
    def rectangle(s, b, fill=255, **k):
        if s._ok(fill): s.d.rectangle([b[0] + s.off, b[1], b[2] + s.off, b[3]], fill=255 if fill else 0)
    def ellipse(s, b, fill=255, **k):
        if s._ok(fill): s.d.ellipse([b[0] + s.off, b[1], b[2] + s.off, b[3]], fill=255 if fill else 0)


def _extra(kind, dr, k):   # tools/hud_art.py extra(): the pin and the ferry
    S = big2.S * (0.78 if kind == 'ferry' else 1)
    if kind == 'dest':
        cx, cy, r = C, C, 1.9 * S
        dr.polygon([((cx - r * 0.86) * k, (cy + r * 0.5) * k), ((cx + r * 0.86) * k, (cy + r * 0.5) * k), (cx * k, (cy + 3.4 * S) * k)], fill=255)
        big2.dot(dr, cx, cy, r, k); big2.dot(dr, cx, cy, 0.75 * S, k, 0)
    else:
        x, y = C, C
        P = [(x - 3.6 * S, y), (x + 3.6 * S, y), (x + 2.7 * S, y + 1.6 * S), (x - 2.7 * S, y + 1.6 * S)]
        dr.polygon([(a * k, b * k) for a, b in big2.rounded(P, {0, 1, 2, 3}, big2.RC)], fill=255)
        P = [(x - 2.2 * S, y - 0.25 * S), (x - 2.2 * S, y - 1.7 * S), (x + 2.2 * S, y - 1.7 * S), (x + 2.2 * S, y - 0.25 * S)]
        dr.polygon([(a * k, b * k) for a, b in big2.rounded(P, {1, 2}, big2.RC * 2)], fill=255)
        dr.rectangle([(x - 0.9 * S) * k, (y - 2.9 * S) * k, (x + 0.1 * S) * k, (y - 1.7 * S) * k], fill=255)
        for i in (-1, 0, 1):
            dr.rectangle([(x + i * 1.3 * S - 0.4 * S) * k, (y - 1.3 * S) * k, (x + i * 1.3 * S + 0.4 * S) * k, (y - 0.7 * S) * k], fill=0)
        w = big2.T(x - 3.6 * S, y + 2.6 * S, 60)
        for i in range(4): w.fwd(1.0 * S).arc(0.4 * S, 60).fwd(1.0 * S).arc(0.4 * S, -60)
        big2.stroke(dr, w.p, k, 255, w=0.45 * S, cap=True)


def _nubs(im):
    """a single pixel standing out of a flat or round edge (a curve's top at 48 px) is taken off; an arrow's tip is not one:
    the row under a nub is at least 5 wide"""
    w, h = im.size; g = lambda x, y: im.getpixel((x, y)) if 0 <= x < w and 0 <= y < h else 0
    for (ux, uy) in ((0, -1), (0, 1), (-1, 0), (1, 0)):   # the side it stands out to
        sx, sy = (1, 0) if ux == 0 else (0, 1)
        for y in range(h):
            for x in range(w):
                if not g(x, y) or g(x + ux, y + uy) or g(x + sx, y + sy) or g(x - sx, y - sy): continue
                bx, by = x - ux, y - uy
                if all(g(bx + sx * i, by + sy * i) for i in (-2, -1, 0, 1, 2)): im.putpixel((x, y), 0)


def stem(size, sc):
    W = max(2, round(sc))                       # the stem: whole pixels
    if size == 'hud' and W % 2: W += 1 if sc > W else -1 if W > 6 else 1   # HUD: even, so it sits on the 48 px box's middle
    return W


def pic(size, kind, mirror=False, arg=None, number=0, centre=False):
    """arg: a roundabout's exit angle ('rbn'), number: its exit number drawn in; centre: also the ring's centre pixel (x, y, and x
    when the ring is mirrored, where the number's own points go)"""
    side = SIDE[size]
    sc = 18 * side / 158 * RATIO.get(kind, 1.0)          # the design's unit (its stroke) in this terminal's pixels
    W = stem(size, sc)
    hw = round(3.95 * sc); hw += (hw - W) % 2   # the head's width: the stem's parity
    keep = {k: getattr(big2, k) for k in ('S', 'HW', 'HL', 'SW', 'RC', 'T', 'stroke', 'head')}

    class T(keep['T']):
        def fwd(s, n):
            if abs(s.h) % 90 < 1e-6: n = round(n)
            return keep['T'].fwd(s, n)
        def arc(s, r, a):
            if abs(s.h) % 90 < 1e-6 and abs(s.h + a) % 90 < 1e-6: r = max(W / 2, round(r - W / 2) + W / 2)
            return keep['T'].arc(s, r, a)

    def stroke(dr, pts, k, col, w=None, cap=False): keep['stroke'](dr, pts, k, col, w or W, cap)

    def head(dr, t, k, col, f=1.0):
        dx, dy = t.d(); px, py = -dy, dx; ex, ey = t.x, t.y; hl = big2.HL * f; h2 = hw * f; sw = big2.SW * f
        tip = (ex + dx * (hl - sw), ey + dy * (hl - sw)); bx, by = tip[0] - dx * hl, tip[1] - dy * hl
        P = [tip, (bx + px * h2 / 2, by + py * h2 / 2), (ex + px * W / 2, ey + py * W / 2), (ex - px * W / 2, ey - py * W / 2), (bx - px * h2 / 2, by - py * h2 / 2)]
        dr.polygon([(x * k, y * k) for x, y in big2.rounded(P, {0, 1, 4}, big2.RC)], fill=col)

    big2.S, big2.HW, big2.HL, big2.SW, big2.RC = sc, 3.95 * sc, 2.85 * sc, 0.365 * sc, 0.22 * sc
    big2.T, big2.stroke, big2.head = T, stroke, head
    try:
        out = {}
        for white in (False, True):
            im = Image.new('L', (600 * SS, 600 * SS), 0)
            dr = Lay(im, white, SS / 2 if W % 2 else 0)
            if kind == 'straight': big2.arrow(dr, big2.T(C, C + side).fwd(2 * side), SS)   # v1.7.06: from lower down (158: off the canvas's top)
            elif kind == 'rbn':
                big2.rb(dr, SS, arg)
                if number: digits.number(dr, number, C, C, (1.5 if number < 10 else 1.15) * sc, SS)
            elif kind in ('dest', 'ferry'): _extra(kind, dr, SS)
            elif kind == 'start':   # big2's pointer is in design pixels: to this terminal's
                P = [(C + (x - 300) * sc / 18, C + (y - 300) * sc / 18) for x, y in ((300, 200), (349, 306), (300, 278), (251, 306))]
                dr.polygon([(x * SS, y * SS) for x, y in big2.rounded(P, {0, 1, 3}, big2.RC)], fill=255)
            else: big2.draw(kind, dr, SS)
            out[white] = im.resize((600, 600), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    finally:
        for k, v in keep.items(): setattr(big2, k, v)
    both = Image.new('L', (600, 600), 0); both.paste(120, (0, 0), out[False]); both.paste(255, (0, 0), out[True])
    _nubs(both)
    x0, y0, x1, y1 = both.getbbox()
    top = round(1.5 / 158 * side); bot = side - round(10 / 158 * side)
    res = Image.new('L', (side, side), 0)
    ox = (side - (x1 - x0)) // 2
    if kind == 'straight': res.paste(both.crop((x0, y0, x1, y0 + bot - top)), (ox, top))
    elif kind in BOTTOM: res.paste(both.crop((x0, y0, x1, y1)), (ox, bot - (y1 - y0)))
    elif kind in RATIO: res.paste(both.crop((x0, y0, x1, y1)), (ox, top))
    else: res.paste(both.crop((x0, y0, x1, y1)), (ox, (side - (y1 - y0)) // 2))   # the rest: in the middle, as they were
    if centre:   # design (C, C): the pixel right of / under it (an odd stem: the pixel it is the middle of)
        cx, cy = C - x0 + ox, C - y0 + (side - (y1 - y0)) // 2
        return res, (cx, cy, side - 1 - cx + (0 if W % 2 else 1))
    return res.transpose(Image.FLIP_LEFT_RIGHT) if mirror else res
