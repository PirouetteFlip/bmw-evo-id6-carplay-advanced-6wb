# Lane arrows drawn as strokes with fitted heads, fitted on the navigation app's own lane icons (cell 34 x 38).
import math
from PIL import Image, ImageDraw
W, H = 34, 38
class St:  # a style: shaft, head width, head length (tip to barbs), sweep (barbs behind the notch), corner rounding
    def __init__(s, S, hw, hl, sw, rc): s.S, s.hw, s.hl, s.sw, s.rc = S, hw, hl, sw, rc
GREY = St(6, 15.6, 11.7, 1.6, 1.0); BOLD = St(7, 22, 15.5, 2.0, 1.2)
class T:
    def __init__(s, x, y, h=0): s.x, s.y, s.h, s.p = x, y, h, [(x, y)]
    def d(s): r = math.radians(s.h); return (math.sin(r), -math.cos(r))
    def fwd(s, n):
        dx, dy = s.d(); s.x += dx * n; s.y += dy * n; s.p.append((s.x, s.y)); return s
    def arc(s, r, a):
        n = max(2, int(abs(a) / 2))
        for i in range(n):
            st = a / n; ch = 2 * r * math.sin(math.radians(abs(st)) / 2)
            s.h += st / 2; dx, dy = s.d(); s.x += dx * ch; s.y += dy * ch; s.h += st / 2; s.p.append((s.x, s.y))
        return s
def rounded(P, idx, r):
    out = []; n = len(P)
    for i, (x, y) in enumerate(P):
        if i not in idx or r <= 0: out.append((x, y)); continue
        ax, ay = P[i - 1]; bx, by = P[(i + 1) % n]
        la = math.hypot(ax - x, ay - y); lb = math.hypot(bx - x, by - y)
        ua = ((ax - x) / la, (ay - y) / la); ub = ((bx - x) / lb, (by - y) / lb)
        th = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))); dd = min(r / math.tan(th / 2), la * .45, lb * .45)
        p0 = (x + ua[0] * dd, y + ua[1] * dd); p1 = (x + ub[0] * dd, y + ub[1] * dd)
        for j in range(5):
            t = j / 4; out.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * x + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * y + t * t * p1[1]))
    return out
def polys(t, st, hf=1.0, ext=0.0):  # the arrow along the turtle's path: stroke pieces, round joints, the head
    out = []; w = st.S; p = t.p
    for i in range(len(p) - 1):
        (x0, y0), (x1, y1) = p[i], p[i + 1]; L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6: continue
        nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
        if ext and i > 0: x0 -= (x1 - x0) / L * ext; y0 -= (y1 - y0) / L * ext   # overlap the piece before: no pin holes on a slant
        out.append([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    for i in range(1, len(p) - 1):   # v1.5.02 round joints: the pieces left slits on a bend's outer side (notches in the car)
        cx, cy = p[i]; r = w / 2
        out.append([(cx + r * math.cos(a * math.pi / 8), cy + r * math.sin(a * math.pi / 8)) for a in range(16)])
    dx, dy = t.d(); px, py = -dy, dx; ex, ey = t.x, t.y; hl, hw, sw = st.hl * hf, st.hw * hf, st.sw * hf
    tip = (ex + dx * (hl - sw), ey + dy * (hl - sw)); bx, by = tip[0] - dx * hl, tip[1] - dy * hl
    P = [tip, (bx + px * hw / 2, by + py * hw / 2), (ex + px * w / 2, ey + py * w / 2), (ex - px * w / 2, ey - py * w / 2), (bx - px * hw / 2, by - py * hw / 2)]
    out.append(rounded(P, {0, 1, 4}, st.rc)); return out
def mirror(ps): return [[(W - x, y) for x, y in p] for p in ps]
def raster(layers, k=1, ss=4, w=W, h=H, off=(0, 0)):  # layers: [(value, polys)] -> image, as the cluster would show it (no blending)
    im = Image.new('L', (w * ss * k, h * ss * k), 0); d = ImageDraw.Draw(im)
    for v, ps in layers:
        for p in ps: d.polygon([((x + off[0]) * ss * k, (y + off[1]) * ss * k) for x, y in p], fill=v)
    return im

# ---- the lane glyphs --------------------------------------------------------------------------------------------------------------------
GREY = St(6, 20.2, 12.45, 1.6, 1.75); BOLD = St(7, 23.1, 17.5, 1.2, 1.05)
def reach(st, f=1.0): return (st.hl - st.sw) * f
def way(kind, w, st, x0):  # one way of a glyph, the stem's foot at (x0, 0), y up negative
    hb = 0 if st is GREY else 0.5   # a bold bar's middle on the half pixel, so its edges are whole pixels
    R = lambda lim, r, f=1.0: max(0.0, lim - r - reach(st, f))   # the bar that still fits
    if kind == 's':   return {'s': polys(T(x0, 0).fwd(37.4 - reach(st)), st)}[w]
    if kind == 'l':   return polys(T(x0, 0).fwd(21.5 + hb).arc(6.5, -90).fwd(min(8.75, R(30, 6.5))), st)
    if kind == 'u':   return polys(T(x0, 0).fwd(24.5).arc(8.5, -180).fwd(6.0 if st is GREY else 2.0), st)
    if kind == 'x':   return polys(T(x0, 0).fwd(14).arc(12, -45).fwd(3 if st is GREY else 0), st, 1.0, 0.8)
    if kind == 'ul':
        if w == 'l': return polys(T(x0, 0).fwd(21.5 + hb).arc(6.5, -90).fwd(min(8.75, R(30, 6.5))), st)
        return polys(T(x0, 0).fwd(9).arc(8.5, -180).fwd(0), st, 0.85 if st is GREY else 0.75)
    if kind == 'us':
        if w == 's': return polys(T(x0, 0).fwd(37.4 - reach(st)), st)
        return polys(T(x0, 0).fwd(11).arc(7.5, -180).fwd(1.5 if st is GREY else 0), st, 0.85 if st is GREY else 0.75)
    if kind == 'ls':
        if w == 's': return polys(T(x0, 0).fwd(37.4 - reach(st)), st)
        return polys(T(x0, 0).fwd(14.38 + hb).arc(2.62, -90).fwd(min(9.88, R(23.5, 2.62, .97))), st, 0.97)
    if kind == 'ulsT':
        g = st is GREY
        if w == 's': f = .8 if g else .85; return polys(T(x0, 0).fwd(37.4 - reach(st, f)), st, f)
        if w == 'l': f = .7 if g else .75; return polys(T(x0, 0).fwd(23 - 2.62).arc(2.62, -90).fwd(8 if g else 4), st, f)
        f = .7; return polys(T(x0, 0).fwd(7 if g else 11.5).arc(6.5, -180).fwd(0), st, f)
    if kind == 'lsrT':
        g = st is GREY
        if w == 's': f = .8 if g else .85; return polys(T(x0, 0).fwd(37.4 - reach(st, f)), st, f)
        f = .7 if g else .75
        p = polys(T(x0, 0).fwd(15 - 2.62 + hb).arc(2.62, -90).fwd(6 if g else 2), st, f)
        return p if w == 'l' else [[(2 * x0 - x, y) for x, y in q] for q in p]
    if kind in ('uls0', 'uls'):   # the trimmed one above is not used
        if w == 's': return polys(T(x0, 0).fwd(37.4 - reach(st)), st)
        if w == 'l': return polys(T(x0, 0).fwd(23.38 + hb).arc(2.62, -90).fwd(min(8, R(22, 2.62, .9))), st, 0.9)
        return polys(T(x0, 0).fwd(9.5).arc(6.5, -180).fwd(0.5), st, 0.8 if st is GREY else 0.7)
    if kind in ('lsr0', 'lsr'):
        if w == 's': return polys(T(x0, 0).fwd(37.4 - reach(st)), st)
        p = polys(T(x0, 0).fwd(14.38 + hb).arc(2.62, -90).fwd(min(3.5, R(16.5, 2.62, .9))), st, 0.9 if st is GREY else 0.8)
        return p if w == 'l' else [[(2 * x0 - x, y) for x, y in q] for q in p]
    if kind in ('lr0', 'lr'):   # left + right: one size, the way to take only whiter
        p = polys(T(x0, 0).fwd(24).arc(4, -90).fwd(min(2.5, R(16.5, 4, .95))), st, 0.95 if st is GREY else 0.8)
        return p if w == 'l' else [[(2 * x0 - x, y) for x, y in q] for q in p]
    if kind == 'lrT':
        g = st is GREY; f = .75 if g else .8
        p = polys(T(x0, 0).fwd(25).arc(3, -90).fwd((1.5 if CUR_GO else 5.5) if g else 5), st, f)
        return p if w == 'l' else [[(2 * x0 - x, y) for x, y in q] for q in p]
    raise KeyError(kind)
WAYS = {'s': 's', 'l': 'l', 'u': 'u', 'x': 'x', 'ul': 'lu', 'us': 'su', 'ls': 'sl', 'uls': 'slu', 'lsr': 'slr', 'lr': 'lr', 'uls0': 'slu', 'lsr0': 'slr', 'lr0': 'lr', 'lsrT': 'slr'}
CUR_GO = ''
def layers(kind, go):  # -> [(tone, polys)] in cell coordinates: grey (1) first, the way to take (0, bold) last
    # v1.5.02 (owner's choice): the U-turn of U + left and U + left + straight is only coloured when taken, not drawn bold
    mir = kind.endswith('~'); k = kind[:-1] if mir else kind
    if mir: go = {'l': 'r', 'r': 'l'}.get(go, go)
    global CUR_GO; CUR_GO = go
    out = []
    for w in WAYS[k]:
        if w != go: out.append((1, way(k, w, GREY, 0)))
    if go: out.append((0, way(k, go, GREY, 0) if k == 'lr' or (k == 'lsr' and go in ('l', 'r')) or (k in ('ul', 'uls') and go == 'u') else way(k, go, BOLD, 0.5)))
    xs = [x for _, ps in out for p in ps for x, _ in p]; ys = [y for _, ps in out for p in ps for _, y in p]
    dx = round((W - (min(xs) + max(xs))) / 2); dy = H - max(ys)
    if min(ys) + dy < 0: dy = round(-min(ys))   # too tall: the foot is cut
    out = [(t, [[(x + dx, y + dy) for x, y in p] for p in ps]) for t, ps in out]
    return [(t, mirror(ps)) for t, ps in out] if mir else out
def cell(kind, go, ss=4):
    ls = layers(kind, go); out = Image.new('L', (W, H), 0)
    for t, ps in ls:
        m = raster([(255, ps)], ss=ss).resize((W, H), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0)
        out.paste({1: 120, 0: 255}[t], (0, 0), m)
    return out
