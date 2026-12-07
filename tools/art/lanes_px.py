"""v1.6 (design stage, not used by the build yet): the lane arrows drawn on the pixel grid, one set per terminal at the size the car
shows them (cluster cell 38 x 43, HUD cell 18 x 21; up to 5 lanes), instead of one drawing scaled in the car. Stems and bars lie on
whole pixels, heads are 45-degree steps mirrored about their axis, a later way's head is kept apart by a 1 px gap.
cell(size, kind, go) -> PIL 'L' image (0 black, 120 context, 255 the way to take)."""
import math
from PIL import Image, ImageDraw

SS = 8
SIZES = {   # a way: (steps, head width; the slight turn: the head's legs). One head size per terminal (the owner, 2026-12-03)
    'cluster': dict(W=38, H=43, S=7, ways={
        's':   {'s': ([('f', 32)], 23)},
        'l':   {'l': ([('f', 27), ('a', 5.5, -90), ('f', 9)], 23)},
        'u':   {'u': ([('f', 27), ('a', 8.5, -180), ('f', 5)], 23)},
        'x':   {'x': ([('f', 17), ('a', 12.5, -45), ('f', 9)], 17)},
        'ul':  {'l': ([('f', 27), ('a', 5.5, -90), ('f', 9)], 23), 'u': ([('f', 11), ('a', 7.5, -180)], 23)},
        'us':  {'s': ([('f', 32)], 23), 'u': ([('f', 11), ('a', 7.5, -180)], 23)},
        'uls': {'s': ([('f', 32)], 23), 'l': ([('f', 30), ('a', 2.5, -90), ('f', 7)], 23), 'u': ([('f', 11), ('a', 7.5, -180)], 23)},
        'ls':  {'s': ([('f', 32)], 23), 'l': ([('f', 17), ('a', 2.5, -90), ('f', 9)], 23)},
        'lsr': {'s': ([('f', 32)], 23), 'l': ([('f', 17), ('a', 2.5, -90), ('f', 4)], 23)},
        'lr':  {'l': ([('f', 28), ('a', 4.5, -90), ('f', 2)], 23)},
    }),
    'hud': dict(W=18, H=21, S=4, ways={
        's':   {'s': ([('f', 16)], 10)},
        'l':   {'l': ([('f', 13), ('a', 3, -90), ('f', 4)], 10)},
        'u':   {'u': ([('f', 12), ('a', 5, -180), ('f', 2)], 10)},
        'x':   {'x': ([('f', 8), ('a', 6, -45), ('f', 4)], 8)},
        'ul':  {'l': ([('f', 13), ('a', 3, -90), ('f', 4)], 10), 'u': ([('f', 5), ('a', 4, -180)], 10)},
        'us':  {'s': ([('f', 16)], 10), 'u': ([('f', 5), ('a', 4, -180)], 10)},
        'uls': {'s': ([('f', 16)], 10), 'l': ([('f', 14), ('a', 2, -90), ('f', 2)], 10), 'u': ([('f', 5), ('a', 4, -180)], 10)},
        'ls':  {'s': ([('f', 16)], 10), 'l': ([('f', 8), ('a', 2, -90), ('f', 4)], 10)},
        'lsr': {'s': ([('f', 16)], 10), 'l': ([('f', 8), ('a', 2, -90), ('f', 2)], 10)},
        'lr':  {'l': ([('f', 13), ('a', 3, -90), ('f', 1)], 10)},
    }),
}
# v1.7.06: the cluster's lane row (cell 35, 283 x 40): the same cells 40 rows high, the long stems 3 px shorter (a way's first
# straight of 15 px or more; the short ones, a U-turn hook on a stem, stay where they are). v1.7.10 (the owner, 2026-12-07): the
# heads 23 px (before 21; the slight turn's legs 17, before 15), so the long stems 1 px shorter again (4 in all: the head is a row
# longer), and the side ways of left+straight+right and left+right 1 px shorter (their last straight), all 35 within 38 px; the
# curves drawn by pixel centres (smooth, _arc)
SIZES['cluster'] = dict(SIZES['cluster'], H=40, smooth=True, ways={k: {w: ([('f', st[0][1] - 4)] + st[1:] if st[0][0] == 'f' and st[0][1] >= 15 else st, n)
                                                         for w, (st, n) in ws.items()} for k, ws in SIZES['cluster']['ways'].items()})
# v1.7.06: the HUD's lane cell (cells 35 / 36, 184 x 17): one way a lane (the owner, 2026-12-06), 17 rows, a large head and a short,
# thick stem; four ways: straight, left (right is its mirror image), U-turn (slight turns drawn as the turns)
SIZES['h17'] = dict(W=23, H=17, S=5, ways={
    's': {'s': ([('f', 9)], 15)},
    'l': {'l': ([('f', 7), ('a', 2.5, -90), ('f', 4)], 15)},
    'u': {'u': ([('f', 9), ('a', 5.5, -180), ('f', 2)], 11)}})
ORDER = {'s': 's', 'l': 'l', 'u': 'u', 'x': 'x', 'ul': 'lu', 'us': 'su', 'ls': 'sl', 'uls': 'slu', 'lsr': 'slr', 'lr': 'lr'}
CW = 90   # the working canvas


def _rows(hw, S):   # a head from its tip: blunt tip, 45-degree steps; a barb of 4 px or more gets one full row more at its back
    # (v1.6.09, the owner: square back corners; before, that row was 2 px short, the corners cut: rounded)
    r = list(range(3 if hw % 2 else 2, hw + 1, 2))
    return r + [hw] if (hw - S) // 2 >= 4 else r


def _way(P, steps, hw, flip):
    """one way -> (mask, head mask) on the working canvas, pixels 0/1"""
    S, H = P['S'], P['H']
    OX = 45.5 if S % 2 else 45.0   # the stem's edges on whole pixels
    big = Image.new('L', (CW * SS, H * SS), 0)
    d = ImageDraw.Draw(big)
    x, y, h = 0.0, 0.0, 0.0   # way space: x right, y up from the foot, heading clockwise from up
    arcs = []
    px = lambda a, b: ((OX + a) * SS, (H - b) * SS)
    for st in steps:
        r = math.radians(h)
        dx, dy = math.sin(r), math.cos(r)
        if st[0] == 'f':
            nx, ny = dy * S / 2, -dx * S / 2
            x1, y1 = x + dx * st[1], y + dy * st[1]
            d.polygon([px(x + nx, y + ny), px(x1 + nx, y1 + ny), px(x1 - nx, y1 - ny), px(x - nx, y - ny)], fill=255)
            x, y = x1, y1
        else:
            R, a = st[1], st[2]   # a < 0: to the left
            cx, cy = x - dy * R, y + dx * R
            a0 = math.atan2(y - cy, x - cx)
            k = max(8, int(abs(a)))
            ro, ri = R + S / 2, max(0.0, R - S / 2)
            out = [(cx + ro * math.cos(a0 - math.radians(a) * i / k), cy + ro * math.sin(a0 - math.radians(a) * i / k)) for i in range(k + 1)]
            inn = [(cx + ri * math.cos(a0 - math.radians(a) * i / k), cy + ri * math.sin(a0 - math.radians(a) * i / k)) for i in range(k + 1)]
            d.polygon([px(*p) for p in out + inn[::-1]], fill=255)
            arcs.append((cx, cy, R, a0, a))
            x, y = cx + R * math.cos(a0 - math.radians(a)), cy + R * math.sin(a0 - math.radians(a))
            h += a
    m = big.resize((CW, H), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    if P.get('smooth'):
        for arc in arcs:
            _arc(m, P, OX, *arc)
    hd = Image.new('L', (CW, H), 0)
    X, Y = OX + x, H - y
    hh = round(h) % 360
    if hh == 315:    # up and left: a square corner at the tip (the owner, 2026-12-03); v1.6.09: the barbs' ends whole (square, the owner)
        n = hw
        tx, ty = round(X - n / 2), round(Y - n / 2)
        for i in range(n):
            for j in range(n - i):
                _put(hd, tx + i, ty + j)
    else:
        rows = _rows(hw, S); n = len(rows)
        for k, w in enumerate(rows):   # k from the tip
            if hh in (0, 180):
                c0 = round(X - w / 2); yy = round(Y) - n + k if hh == 0 else round(Y) + n - 1 - k
                for c in range(c0, c0 + w): _put(hd, c, yy)
            elif hh == 270:
                c0 = round(Y - w / 2); xx = round(X) - n + k
                for c in range(c0, c0 + w): _put(hd, xx, c)
            else:
                raise ValueError(h)
    m.paste(255, (0, 0), hd)
    if flip:   # about the stem's own middle
        m2 = Image.new('L', (CW, H), 0); h2 = Image.new('L', (CW, H), 0)
        for src, dst in ((m, m2), (hd, h2)):
            for yy in range(H):
                for xx in range(CW):
                    if src.getpixel((xx, yy)): _put(dst, int(2 * OX) - 1 - xx, yy)
        m, hd = m2, h2
    return m, hd


# v1.7.10 (the owner, 2026-12-07): a curve's pixels by their centres: a pixel inside the arc's sweep is in when its centre lies in
# the ring, the radius nudged a little per radius so that the steps run evenly (from the top 2, 2, 1, 1, 0, 1, 0 ...; the area
# rule left the U-turn's outer curve a 2 px step and then none). The arcs' centres lie on pixel corners (R k + 1/2, odd stem).
ARC_OUT = {6: 0.05, 8: -0.05, 9: -0.1, 11: 0.1, 12: 0.2, 16: 0.15}
ARC_IN = {1: -0.25, 2: -0.3, 4: 0.0, 5: -0.2, 9: -0.1}


def _arc(m, P, OX, cx, cy, R, a0, a):
    S, H = P['S'], P['H']
    ro, ri = int(R + S / 2), max(0, int(R - S / 2))
    reo = ro + ARC_OUT.get(ro, 0)
    rei = ri + ARC_IN.get(ri, 0) if ri else 0
    dirn, span = (1 if a < 0 else -1), math.radians(abs(a))
    for j in range(H):
        for i in range(m.width):
            dx, dy = i + 0.5 - OX - cx, H - (j + 0.5) - cy
            dist = math.hypot(dx, dy)
            if dist > ro + 2:
                continue
            u = ((math.atan2(dy, dx) - a0) * dirn) % (2 * math.pi)
            if u <= span + 1e-6 or u >= 2 * math.pi - 1e-6:
                m.putpixel((i, j), 255 if rei <= dist <= reo else 0)


def _put(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), 255)


def _grow(im):
    out = im.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            sh = Image.new('L', im.size, 0); sh.paste(im, (dx, dy)); out.paste(255, (0, 0), sh)
    return out


def cell(size, kind, go):
    P = SIZES[size]
    mir = kind.endswith('~'); k = kind[:-1] if mir else kind
    if mir: go = {'l': 'r', 'r': 'l'}.get(go, go)
    ws = [w for w in ORDER[k] if w != go] + ([go] if go else [])
    cv = Image.new('L', (CW, P['H']), 0)
    for i, w in enumerate(ws):
        steps, n = P['ways'][k]['l' if w == 'r' else w]
        m, hd = _way(P, steps, n, w == 'r')
        if i: cv.paste(0, (0, 0), _grow(hd))   # the gap around a later way's head
        cv.paste(255 if w == go else 120, (0, 0), m)
    bb = cv.getbbox()
    assert bb[2] - bb[0] <= P['W'] and bb[1] >= 0, (size, kind, go, bb)
    x0 = bb[0] - (P['W'] - (bb[2] - bb[0])) // 2
    out = cv.crop((x0, 0, x0 + P['W'], P['H']))
    return out.transpose(Image.FLIP_LEFT_RIGHT) if mir else out
