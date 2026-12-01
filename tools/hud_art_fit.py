"""v1.5.02 (personal build): the turn pictures resized after tools/hud_art.py, by the owner's choice (2026-12-01):

    python3 tools/hud_art.py src/hudart.h && python3 tools/hud_art_fit.py src/hudart.h

In the 158 x 158 design box (1600 sub-units a side, kTurn pictures only; lanes, roundabouts and digits are not touched):
  * the basic arrows (straight 0 3 5 51, left / right 1 2 20 21, U-turns 4 18 26, slight 49 50, sharp 47 48) all x1.3, the one
    ratio that brings left / right, U-turn and slight from 1.5 px under the top to 10 px over the bottom; centred across, the top at
    1.5 px (the cluster shows its plane from y 1: colour test photos, 2026-12-01);
  * straight: its stem's flat foot moved up to the 10 px bottom margin (only straight is cut);
  * sharp turns: on the 10 px bottom margin (the gap to the lanes as the others');
  * keep / change highway 13 14 52 53: as large as they fit uncut between the two margins (x1.12);
  * exits 8 22 23: x1.1, on the 10 px bottom margin;
  * the rest (roundabouts, on-ramp, pins, ferries) as they are.
Refuses a file it has already fitted (the marker line), so it is run once on hud_art.py's output.
"""
import re
import sys

MARK = '// fitted by tools/hud_art_fit.py (v1.5.02)'
F, FR = 16, 1600
OX, OY = 70 * F, 20 * F
P = lambda v: v / 158 * FR
TOP, BOT, SIDE = P(1.5), P(10), P(2)
STRAIGHT = {0, 3, 5, 51}
KEEP = {13, 14, 52, 53}
EXITS = {8, 22, 23}
BOTTOM = {47, 48} | EXITS
BASIC = {1, 2, 20, 21, 4, 18, 26, 49, 50, 47, 48} | STRAIGHT


def main(path):
    s = open(path).read()
    if MARK in s:
        sys.exit('%s: already fitted' % path)
    m = re.search(r'(const short kPts\[\d+\] = \{)(.*?)(\};)', s, re.S)
    pts = list(map(int, re.findall(r'-?\d+', m.group(2))))
    polys = [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+), (\d+)\}', re.search(r'kPolys\[\d+\] = \{(.*?)\};', s, re.S).group(1))]
    turn = [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', re.search(r'kTurn\[54\] = \{(.*?)\};', s, re.S).group(1))]

    def bbox(at, n):
        idx = [i for p in polys[at:at + n] for i in range(p[0], p[0] + p[1])]
        xs = [pts[2 * i] - OX for i in idx]
        ys = [pts[2 * i + 1] - OY for i in idx]
        return idx, min(xs), max(xs), min(ys), max(ys)

    fit = lambda b: min((FR - TOP - BOT) / (b[4] - b[3]), (FR - 2 * SIDE) / (b[2] - b[1]))
    ratio = min(fit(bbox(*turn[t])) for t in BASIC - STRAIGHT)
    done = set()
    for t, (at, n) in enumerate(turn):
        if t not in BASIC | KEEP | EXITS or (at, n) in done or not n:
            continue
        done.add((at, n))
        b = bbox(at, n)
        idx, x0, x1, y0, y1 = b
        r = 1.1 if t in EXITS else fit(b) if t in KEEP else ratio
        h = (y1 - y0) * r
        top = FR - BOT - h if t in BOTTOM else TOP
        cx = (x0 + x1) / 2
        for i in idx:
            x, y = pts[2 * i] - OX, pts[2 * i + 1] - OY
            pts[2 * i] = round(FR / 2 + (x - cx) * r) + OX
            pts[2 * i + 1] = round(top + (y - y0) * r) + OY
        if t in STRAIGHT:  # the stem's flat foot (corners near the bottom on a flat edge) up to the bottom margin
            ny1 = top + h
            ext = round((FR - BOT - 6) - ny1)
            for p in polys[at:at + n]:
                ids = list(range(p[0], p[0] + p[1]))
                k = len(ids)
                foot = set()
                for j, i in enumerate(ids):
                    if pts[2 * i + 1] - OY < ny1 - 24:
                        continue
                    for nb in (ids[j - 1], ids[(j + 1) % k]):
                        if pts[2 * nb + 1] - OY >= ny1 - 24 and abs(pts[2 * nb] - pts[2 * i]) >= 32:
                            foot.add(i)
                for i in foot:
                    pts[2 * i + 1] += ext
        print('type %2d x%.3f' % (t, r))
    s = s[:m.start(2)] + ', '.join(map(str, pts)) + ',' + s[m.end(2):]
    s = s.replace('#pragma once', MARK + '\n#pragma once', 1)
    open(path, 'w').write(s)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'src/hudart.h')
