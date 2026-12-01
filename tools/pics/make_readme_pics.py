#!/usr/bin/env python3
"""Makes the README's pictures in docs/design from the code (hudsim.py draws what hud.h sends). Labels in English.

    python3 tools/pics/make_readme_pics.py              # all of them
    python3 tools/pics/make_readme_pics.py lanes menu   # some: lanes, roundabout, camera, menu

lanes       v1.5-lanes.png              the cluster's picture and the HUD's for 3, 4 and 8 lanes, day colours (the owner's choice)
roundabout  roundabout-straight-v1.5.png  upstream's straight arrow next to the roundabout drawn from the description
camera      camera-warning-timeline.png what the HUD and the cluster show during a speed-camera warning (a drawing, not the code)
menu        menu-v1.5.png               an illustration of the menu: the USB rows and Restart head unit (not a screenshot)

After a change to the pictures (src/hudart.h, hud.h's lanes), run it and look at the files before committing them. The picture names
carry the version the README links; rename both together for a new look. (v1.4's lane row pictures went with the lane row in v1.5.)
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hudsim import draw, up, DAY  # noqa: E402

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
             ('Straight on, 8 lanes', 'every lane drawn, smaller', '3 0 0/1000/-90;0/1000/-90;1/0/0;2/0/0;2/0/0;1/0/0;1/0/0,90;0/1000/90')]
    C, H3 = 2, 3  # cluster x2, HUD x3
    cw, hw, gap, pad = 221 * C, 120 * H3, 40, 36
    W = pad + cw + gap + hw + pad
    rowh = 80 + 158 * C + 50
    S = Image.new('RGB', (W, 150 + len(cases) * rowh + 20), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 24), 'CarPlay directions with lanes (v1.5, day colours)', font=f(34, True), fill=(255, 255, 255))
    x, y = pad, 84
    for col, t in [(DAY[5], 'recommended lane'), (DAY[4], 'can take'), (DAY[3], 'not this way')]:
        d.rectangle((x, y + 4, x + 22, y + 26), fill=col)
        d.text((x + 32, y + 15), t, font=f(20), fill=SUB, anchor='lm')
        x += int(d.textlength(t, font=f(20))) + 80
    y = 150
    for title, sub, cmd in cases:
        o = draw('drawl ' + cmd, colours=DAY)
        d.text((pad, y), title, font=f(26, True), fill=TXT)
        d.text((pad + int(d.textlength(title, font=f(26, True))) + 18, y + 16), sub, font=f(20), fill=SUB, anchor='lm')
        y0 = y + 80
        d.rounded_rectangle((pad - 12, y0 - 28, pad + cw + 12, y0 + 158 * C + 12), 12, fill=PANEL)
        d.text((pad, y0 - 14), 'Cluster', font=f(18, True), fill=SUB, anchor='lm')
        S.paste(up(o[(0, 'pic')], C), (pad, y0 + 4))
        hx = pad + cw + gap
        d.rounded_rectangle((hx - 12, y0 - 28, hx + hw + 12, y0 + 72 * H3 + 12), 12, fill=PANEL)
        d.text((hx, y0 - 14), 'HUD (enlarged)', font=f(18, True), fill=SUB, anchor='lm')
        if (2, 'pic') in o:
            S.paste(up(o[(2, 'pic')], H3), (hx, y0 + 4))
        y += rowh
    S.crop((0, 0, W, y)).save(OUT / 'v1.5-lanes.png')


def roundabout():
    a = draw('drawl 3 0 ', colours=DAY)[(0, 'pic')]  # what upstream shows: the straight maneuver Naver Map sends
    b = draw('drawl 6 0 ', colours=DAY)[(0, 'pic')]  # what this build draws when the description says "회전교차로" (v1.4)
    sc = 2
    W, H = 221 * sc, 158 * sc
    S = Image.new('RGB', (W * 2 + 60, H + 90), (30, 34, 40))
    d = ImageDraw.Draw(S)
    for i, (im, t) in enumerate([(a, 'Upstream: straight arrow'), (b, 'This build: roundabout')]):
        x = 20 + i * (W + 20)
        S.paste(up(im, sc), (x, 60))
        d.text((x + W // 2, 15), t, font=f(26, True), fill=(255, 255, 255), anchor='ma')
    S.save(OUT / 'roundabout-straight-v1.5.png')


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
    W, H = 760, 560
    S = Image.new('RGB', (W, H), (22, 26, 32))
    d = ImageDraw.Draw(S)
    d.text((30, 20), 'CarPlay Advanced Settings', font=f(30, True), fill=(255, 255, 255))
    rows = ['CarPlay directions in HUD', '> Setup', 'Copy logs to USB', 'Install update from USB', 'Restart head unit']
    for i, r in enumerate(rows):
        y = 80 + i * 72
        d.rounded_rectangle((25, y, W - 25, y + 60), 8, fill=(45, 60, 85) if i >= 2 else (36, 40, 48))
        box = i != 1
        if box:
            d.rectangle((45, y + 18, 69, y + 42), outline=(220, 220, 220), width=2)
        if i == 0:
            d.line((49, y + 30, 56, y + 38, 66, y + 22), fill=(255, 255, 255), width=3)
        d.text((90 if box else 50, y + 30), r, font=f(24), fill=(255, 255, 255), anchor='lm')
    d.text((30, H - 70), 'Blue rows: a USB stick and the head unit only (no phone app, no laptop).', font=f(19), fill=(220, 220, 220))
    d.text((30, H - 36), 'Illustration (the car looks different). Restart head unit needs CarPlay connected.', font=f(18), fill=(180, 180, 180))
    S.save(OUT / 'menu-v1.5.png')


JOBS = {'lanes': lanes, 'roundabout': roundabout, 'camera': camera, 'menu': menu}

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for name in args or JOBS:
        if name not in JOBS:
            sys.exit('unknown picture %s (%s)' % (name, ', '.join(JOBS)))
        JOBS[name]()
        print('made', name)
