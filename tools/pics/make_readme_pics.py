#!/usr/bin/env python3
"""Makes the README's pictures in docs/design from the code (hudsim.py draws what hud.h sends). Labels in English.

    python3 tools/pics/make_readme_pics.py              # all of them
    python3 tools/pics/make_readme_pics.py lanes menu   # some: lanes, lanes_all, roundabout, camera, menu

lanes       v1.4-lanes.png              the cluster (arrow + lane row) and the HUD for 3, 4 and 7 lanes, night colours
lanes_all   lanes-all-v1.4-night.png    every lane arrow and the colours by state (lanes-all-v1.4-day.png with --day)
roundabout  roundabout-straight-v1.4.png  upstream's straight arrow next to the roundabout drawn from the description
camera      camera-warning-timeline.png what the HUD and the cluster show during a speed-camera warning (a drawing, not the code)
menu        menu-usb-v1.4.png           an illustration of the menu with the two USB rows (not a screenshot)

After a change to the pictures (src/hudart.h, hud.h's lanes), run it and look at the files before committing them. The picture names
keep "v1.4" because the README links them; rename both together for a new look.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hudsim import draw, up, NIGHT, DAY  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs' / 'design'
BG, PANEL, TXT, SUB = (24, 27, 33), (38, 42, 50), (235, 235, 235), (165, 170, 180)
FONTS = [  # regular, bold: Linux (fonts-noto-cjk), macOS
    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),
    ('/System/Library/Fonts/AppleSDGothicNeo.ttc', '/System/Library/Fonts/AppleSDGothicNeo.ttc'),
    ('/Library/Fonts/Arial Unicode.ttf', '/Library/Fonts/Arial Unicode.ttf'),
]


def f(n, bold=False):
    for reg, b in FONTS:
        p = b if bold else reg
        if Path(p).exists():
            return ImageFont.truetype(p, n, index=6 if bold and 'AppleSDGothic' in p else 0)
    return ImageFont.load_default()


def lanes():
    cases = [('Turn right, 3 lanes', 'take the right lane', '2 0 0/1000/-90;0/1000/0;2/90/0,90'),
             ('Straight on, 4 lanes', 'lanes 2 to 4 go straight; the 3rd is recommended', '3 0 0/1000/-90;1/0/0;2/0/0;1/0/0,90'),
             ('Straight on, 7 lanes', 'the like lanes in the middle become one "…" box', '3 0 0/1000/-90;1/0/0;1/0/0;1/0/0;1/0/0;1/0/0;0/1000/90')]
    C, H3 = 2, 3  # cluster x2, HUD x3
    cw, hw, gap, pad = 283 * C, 120 * H3, 40, 36
    W = pad + cw + gap + hw + pad
    rowh = 80 + 158 * C + 14 + 40 * C + 50
    S = Image.new('RGB', (W, 150 + len(cases) * rowh + 20), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 24), 'CarPlay directions with lanes (v1.4, night colours)', font=f(34, True), fill=(255, 255, 255))
    x, y = pad, 84
    for col, t in [(NIGHT[5], 'recommended lane'), (NIGHT[4], 'can take'), (NIGHT[3], 'not this way')]:
        d.rectangle((x, y + 4, x + 22, y + 26), fill=col)
        d.text((x + 32, y + 15), t, font=f(20), fill=SUB, anchor='lm')
        x += int(d.textlength(t, font=f(20))) + 80
    y = 150
    for title, sub, cmd in cases:
        o = draw('drawl ' + cmd)
        d.text((pad, y), title, font=f(26, True), fill=TXT)
        d.text((pad + int(d.textlength(title, font=f(26, True))) + 18, y + 16), sub, font=f(20), fill=SUB, anchor='lm')
        y0 = y + 80
        d.rounded_rectangle((pad - 12, y0 - 28, pad + cw + 12, y0 + 158 * C + 14 + 40 * C + 12), 12, fill=PANEL)
        d.text((pad, y0 - 14), 'Cluster: turn arrow and lane row', font=f(18, True), fill=SUB, anchor='lm')
        S.paste(up(o[(0, 'pic')], C), (pad + (cw - 221 * C) // 2, y0 + 4))
        if (0, 'lane') in o:
            S.paste(up(o[(0, 'lane')], C), (pad, y0 + 158 * C + 14))
        hx = pad + cw + gap
        d.rounded_rectangle((hx - 12, y0 - 28, hx + hw + 12, y0 + 72 * H3 + 12), 12, fill=PANEL)
        d.text((hx, y0 - 14), 'HUD (enlarged)', font=f(18, True), fill=SUB, anchor='lm')
        if (2, 'pic') in o:
            S.paste(up(o[(2, 'pic')], H3), (hx, y0 + 4))
        y += rowh
    S.crop((0, 0, W, y)).save(OUT / 'v1.4-lanes.png')


NAMES = {0: 'U-turn', 1: 'U-turn', 2: 'Left', 3: 'Left', 4: 'Right', 5: 'Right', 6: 'Slight\nleft', 7: 'Slight\nleft',
         8: 'Slight\nright', 9: 'Slight\nright', 10: 'Straight', 11: 'Straight', 12: 'U+L', 13: 'U+L\n→ U', 14: 'U+L\n→ L',
         15: 'U+S', 16: 'U+S\n→ U', 17: 'U+S\n→ S', 18: 'U+L+S', 19: 'U+L+S\n→ U', 20: 'U+L+S\n→ L', 21: 'U+L+S\n→ S', 22: 'L+S',
         23: 'L+S\n→ L', 24: 'L+S\n→ S', 25: 'S+R', 26: 'S+R\n→ S', 27: 'S+R\n→ R', 28: 'L+S+R', 29: 'L+S+R\n→ L', 30: 'L+S+R\n→ S',
         31: 'L+S+R\n→ R', 32: 'L+R', 33: 'L+R\n→ L', 34: 'L+R\n→ R', 99: '…'}


def lanes_all(day=False):
    cols = DAY if day else NIGHT
    groups = [('One way', [0, 2, 4, 6, 8, 10]), ('Two ways (the way to take highlighted)', [13, 14, 16, 17, 23, 24]), ('', [26, 27, 33, 34]),
              ('Three ways (the way to take highlighted)', [19, 20, 21, 29, 30, 31]), ('Several ways, none highlighted', [12, 15, 18, 22, 25, 28]),
              ('', [32])]
    states = [('Recommended (red, 5)', 2, [10, 24, 27, 14]), ('Can take (4)', 1, [10, 24, 27, 14]), ('Not to take (3)', 0, [10, 22, 25, 12]),
              ('7+ lanes: a "…" box (in the colour of the lanes it stands for)', 1, [2, 10, 99, 10, 4])]
    rows = [(g, c, 1) for g, c in groups] + [('Colours by state', None, None)] + [(g, c, s) for g, s, c in states]
    sc = 3
    W = 283 * sc + 40
    y, items = 80, []
    for g, cells, st in rows:
        if cells is None:
            items.append(('hdr', g, y))
            y += 50
            continue
        o = draw('cellrow %d %s' % (st, ' '.join(map(str, cells))), colours=cols)
        items.append(('row', (g, cells, o.get((0, 'lane'))), y))
        y += 40 * sc + (40 if g else 10) + 60
    S = Image.new('RGB', (W, y + 20), (30, 34, 40))
    d = ImageDraw.Draw(S)
    d.text((20, 15), 'Cluster lane arrows (v1.4, %s)' % ('day' if day else 'night'), font=f(34), fill=(255, 255, 255))
    d.text((W - 20, 28), 'U U-turn · L left · S straight · R right', font=f(18), fill=(180, 180, 180), anchor='ra')
    for kind, v, yy in items:
        if kind == 'hdr':
            d.text((20, yy + 5), v, font=f(34), fill=(255, 220, 120))
            continue
        g, cells, im = v
        if g:
            d.text((20, yy), g, font=f(26), fill=(230, 230, 230))
            yy += 36
        if im:
            S.paste(up(im, sc), (20, yy))
        rx = (276 - 40 * len(cells)) // 2 + 3
        for i, c in enumerate(cells):
            d.multiline_text((20 + (rx + 40 * i + 20) * sc, yy + 40 * sc + 4), NAMES[c], font=f(18), fill=(200, 200, 200), anchor='ma',
                             align='center', spacing=2)
    S.save(OUT / ('lanes-all-v1.4-%s.png' % ('day' if day else 'night')))


def roundabout():
    a = draw('drawl 3 0 ')[(0, 'pic')]  # what upstream shows: the straight maneuver Naver Map sends
    b = draw('drawl 6 0 ')[(0, 'pic')]  # what v1.4 draws when the description says "회전교차로"
    sc = 2
    W, H = 221 * sc, 158 * sc
    S = Image.new('RGB', (W * 2 + 60, H + 90), (30, 34, 40))
    d = ImageDraw.Draw(S)
    for i, (im, t) in enumerate([(a, 'Upstream: straight arrow'), (b, 'This build: roundabout')]):
        x = 20 + i * (W + 20)
        S.paste(up(im, sc), (x, 60))
        d.text((x + W // 2, 15), t, font=f(26, True), fill=(255, 255, 255), anchor='ma')
    S.save(OUT / 'roundabout-straight-v1.4.png')


def camera():
    W, H = 1100, 560
    S = Image.new('RGB', (W, H), (30, 34, 40))
    d = ImageDraw.Draw(S)
    d.text((20, 15), 'During a speed-camera warning (time →)', font=f(30, True), fill=(255, 255, 255))
    CP, CAM = (40, 90, 160), (170, 40, 40)

    def lane(y, label, segs):
        d.text((20, y + 12), label, font=f(22), fill=(220, 220, 220))
        x = 200
        for w, txt, col in segs:
            d.rounded_rectangle((x, y, x + w - 6, y + 50), 8, fill=col)
            d.text((x + (w - 6) // 2, y + 25), txt, font=f(20), fill=(255, 255, 255), anchor='mm')
            x += w
    flick = [(220, 'Directions', CP), (120, 'Warning', CAM), (120, 'Directions', CP), (120, 'Warning', CAM), (120, 'Directions', CP),
             (200, 'Directions', CP)]
    d.text((20, 70), 'Upstream', font=f(26, True), fill=(255, 200, 120))
    lane(110, 'HUD', flick)
    lane(170, 'Cluster', flick)
    d.text((200, 232), 'They overwrite each other: the distance flickers', font=f(20), fill=(200, 200, 200))
    d.text((20, 290), 'This build', font=f(26, True), fill=(150, 220, 150))
    lane(330, 'HUD', [(220, 'Directions', CP), (480, 'Warning (kept up)', CAM), (200, 'Directions', CP)])
    lane(390, 'Cluster', [(220, 'Directions', CP), (480, 'Directions (go on)', CP), (200, 'Directions', CP)])
    d.text((200, 452), 'HUD: the warning alone, then the directions. Cluster: the directions go on', font=f(20), fill=(200, 200, 200))
    for x, t in [(420, 'Warning starts'), (900, 'Warning ends')]:
        d.line((x, 100, x, 445), fill=(255, 255, 255), width=2)
        d.text((x, 490), t, font=f(20), fill=(255, 255, 255), anchor='ma')
    S.save(OUT / 'camera-warning-timeline.png')


def menu():
    W, H = 760, 520
    S = Image.new('RGB', (W, H), (22, 26, 32))
    d = ImageDraw.Draw(S)
    d.text((30, 20), 'CarPlay Advanced Settings', font=f(30, True), fill=(255, 255, 255))
    rows = ['CarPlay directions in HUD', 'Debug logs  ›', 'Car and HUD type  ›', 'Restart CarPlay (Setup)', 'Copy logs to USB', 'Install update from USB']
    for i, r in enumerate(rows):
        y = 80 + i * 68
        d.rounded_rectangle((25, y, W - 25, y + 58), 8, fill=(45, 60, 85) if i >= 4 else (36, 40, 48))
        box = i in (0, 4, 5)
        if box:
            d.rectangle((45, y + 17, 69, y + 41), outline=(220, 220, 220), width=2)
        if i == 0:
            d.line((49, y + 29, 56, y + 37, 66, y + 21), fill=(255, 255, 255), width=3)
        d.text((90 if box else 50, y + 29), r, font=f(24), fill=(255, 255, 255), anchor='lm')
    d.text((30, H - 28), 'Illustration (the car looks different). Bottom two rows: USB buttons, new in v1.4', font=f(18), fill=(180, 180, 180))
    S.save(OUT / 'menu-usb-v1.4.png')


JOBS = {'lanes': lanes, 'lanes_all': lanes_all, 'roundabout': roundabout, 'camera': camera, 'menu': menu}

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for name in args or JOBS:
        if name not in JOBS:
            sys.exit('unknown picture %s (%s)' % (name, ', '.join(JOBS)))
        JOBS[name](True) if name == 'lanes_all' and '--day' in sys.argv else JOBS[name]()
        print('made', name)
