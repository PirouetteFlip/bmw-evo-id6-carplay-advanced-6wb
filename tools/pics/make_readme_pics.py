#!/usr/bin/env python3
"""Makes the README's pictures in docs/design from the code (hudsim.py draws what hud.h sends), each in English and in
Korean (<name>-ko.png, for the README's Korean half; --en / --ko makes one language).

    python3 tools/pics/make_readme_pics.py                    # all of them, both languages
    python3 tools/pics/make_readme_pics.py lanes8 menu8 --ko  # some, one language

The README's (v1.8):
lanes8      v1.8-lanes.png                  the cluster's and the HUD's picture and lane cells for three cases, day colours
arrows8     compare-turn-by-turn-v1.8.png   eight turn pictures, original (ghackt) above v1.8
lanearrows8 compare-lane-arrows-v1.8.png    lane arrows: the original's in the picture, v1.8's cluster lane row and HUD lane cell
camera      camera-warning-timeline.png     what the HUD and the cluster show during a speed-camera warning (a drawing, not the code)
menu8       menu-v1.8.png                   an illustration of the menu (not a screenshot)
colours     findings/colours-6wb.png        SetFillColor's numbers on this car (findings/colours.md)
The README's (v1.9):
screens9    v1.9-screens.png                the cluster and the HUD while guiding, at a departure, on a new song, at a route's end and
                                            without a route (cells from the code, texts in a stand-in font cut at each screen's width)
compass9    v1.9-compass.png                the compass without a route: by day, at night up to v1.8.03 and from v1.8.04
menu9       menu-setup-v2.9.png             an illustration of Setup's rows (v2.0; v1.9: menu-setup-v1.9.png, four options)
(v1.9-no-route-cluster-hud.jpg is a car photo with the street line blurred, not made here.)
Older (English only, linked from the changelog): lanes (v1.5-lanes.png), roundabout (roundabout-straight-v1.5.png), menu
(menu-v1.5.png).

After a change to the pictures (src/hudartpx.h, hud.h's lanes), run it and look at the files before committing them. The picture
names carry the version the README links; rename both together for a new look.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hudsim import draw, draw8, draw9, up, DAY  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs' / 'design'
BG, PANEL, TXT, SUB = (24, 27, 33), (38, 42, 50), (235, 235, 235), (165, 170, 180)
FONTS = [  # regular, bold: Linux (fonts-noto-cjk), macOS
    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),
    ('/System/Library/Fonts/AppleSDGothicNeo.ttc', '/System/Library/Fonts/AppleSDGothicNeo.ttc'),
    ('/Library/Fonts/Arial Unicode.ttf', '/Library/Fonts/Arial Unicode.ttf'),
]


LANG = 'en'  # 'ko': Korean labels, saved as <name>-ko.png (the README's Korean half links those)


def T(en, ko):
    return ko if LANG == 'ko' else en


def save(S, name, out=None):
    S.save((out or OUT) / (name.replace('.png', '-ko.png') if LANG == 'ko' else name))


def f(n, bold=False):
    for reg, b in FONTS:
        p = b if bold else reg
        if Path(p).exists():
            idx = 6 if bold and 'AppleSDGothic' in p else (1 if LANG == 'ko' and p.endswith('.ttc') and 'Noto' in p else 0)
            return ImageFont.truetype(p, n, index=idx)  # Noto CJK: 0 JP, 1 KR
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
    for i, (im, t) in enumerate([(a, 'Original (ghackt): straight arrow'), (b, 'This build: roundabout')]):
        x = 20 + i * (W + 20)
        S.paste(up(im, sc), (x, 60))
        d.text((x + W // 2, 15), t, font=f(26, True), fill=(255, 255, 255), anchor='ma')
    S.save(OUT / 'roundabout-straight-v1.5.png')


def camera():
    W, H = 1100, 560
    S = Image.new('RGB', (W, H), (30, 34, 40))
    d = ImageDraw.Draw(S)
    d.text((20, 15), T('During a speed-camera warning (time →)', '단속카메라 경고 중 (시간 →)'), font=f(30, True), fill=(255, 255, 255))
    CP, CAM = (40, 90, 160), (170, 40, 40)

    def lane(y, label, segs):
        d.text((20, y + 12), label, font=f(22), fill=(220, 220, 220))
        x = 200
        for w, txt, col in segs:
            d.rounded_rectangle((x, y, x + w - 6, y + 50), 8, fill=col)
            d.text((x + (w - 6) // 2, y + 25), txt, font=f(20), fill=(255, 255, 255), anchor='mm')
            x += w
    G, WA = T('Directions', '길 안내'), T('Warning', '경고')
    flick = [(220, G, CP), (120, WA, CAM), (120, G, CP), (120, WA, CAM), (120, G, CP), (200, G, CP)]
    d.text((20, 70), T('Original (ghackt)', '원본 (ghackt)'), font=f(26, True), fill=(255, 200, 120))
    lane(110, 'HUD', flick)
    lane(170, T('Cluster', '계기판'), flick)
    d.text((200, 232), T('They overwrite each other: the distance flickers', '서로 덮어써서 거리 숫자가 번갈아 바뀜'), font=f(20), fill=(200, 200, 200))
    d.text((20, 290), T('This build', '이 수정판'), font=f(26, True), fill=(150, 220, 150))
    lane(330, 'HUD', [(220, G, CP), (480, T('Warning (kept up, lanes go on)', '경고 (끝까지 유지, 차선은 계속 바뀜)'), CAM), (200, G, CP)])
    lane(390, T('Cluster', '계기판'), [(220, G, CP), (480, T('Directions (go on)', '길 안내 (계속)'), CP), (200, G, CP)])
    d.text((200, 452), T('HUD: the warning until it is over (the lanes still change), then the directions. Cluster: the directions go on',
             'HUD: 경고가 끝날 때까지 경고(차선은 계속 바뀜), 그다음 길 안내. 계기판: 길 안내가 계속 나옴'), font=f(18), fill=(200, 200, 200))
    for x, t in [(420, T('Warning starts', '경고 시작')), (900, T('Warning ends', '경고 끝'))]:
        d.line((x, 100, x, 445), fill=(255, 255, 255), width=2)
        d.text((x, 490), t, font=f(20), fill=(255, 255, 255), anchor='ma')
    save(S, 'camera-warning-timeline.png')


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


# v1.8: the pictures as driving draws them (drawManeuver: the picture filling its cell, the lanes in the lane cells)
LANES8 = [(('Turn right, 3 lanes', '우회전, 3차선'), ('the right lane turns right', '오른쪽 차선에서 우회전'), 2, 0,
           '0/1000/0;0/1000/0;2/90/0,90'),
          (('Straight on, 4 lanes', '직진, 4차선'), ('lanes 2 to 4 go straight; the 3rd is recommended', '2~4차선 직진, 3차선 추천'), 3, 0,
           '0/1000/-90;1/0/0;2/0/0;1/0/0,90'),
          (('Keep left, 6 lanes', '왼쪽 유지, 6차선'), ('the two left lanes', '왼쪽 두 차선'), 13, 0,
           '2/-45/-45;1/-45/-45,0;0/1000/0;0/1000/0;0/1000/0;0/1000/0,90')]


def screen(o, sc, hud):
    """a screen of the car as v1.8 fills it: the picture and, under it, the lane cell (cluster: 31 px wider each side, right under the
    picture; HUD: 32 px wider each side, in the rows below the picture, y 73-89)"""
    pic, lane = o[(2 if hud else 0, 'pic')], o.get((2 if hud else 0, 'lane'))
    side = 32 if hud else 31
    W, top = pic.size[0] + 2 * side, (73 if hud else pic.size[1] + 4)
    S = Image.new('RGB', (W, top + 17 + (0 if hud else 23)), (0, 0, 0))
    S.paste(pic, (side, 0))
    if lane:
        S.paste(lane, (0, top))
    return up(S, sc)


def lanes8():
    C, H3 = 2, 3
    rows = []
    for title, sub, t, a, ln in LANES8:
        o = draw8('drawm %d %d %s' % (t, a, ln), DAY)
        rows.append((T(*title), T(*sub), screen(o, C, False), screen(o, H3, True)))
    pad, gap = 36, 50
    cw, hw = rows[0][2].size[0], rows[0][3].size[0]
    W = pad + cw + gap + hw + pad
    rowh = 70 + rows[0][2].size[1] + 40
    S = Image.new('RGB', (W, 150 + len(rows) * rowh), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 24), T('CarPlay directions with lanes (v1.8, day colours)', 'CarPlay 길 안내와 차선 (v1.8, 낮 색)'), font=f(34, True), fill=(255, 255, 255))
    x, y = pad, 84
    for col, t in [(DAY[4], T('the way to go (the recommended lane alone, if sent)', '갈 방향 (추천 차선이 오면 그 차선만)')), (DAY[3], T('not this way', '가지 않는 방향'))]:
        d.rectangle((x, y + 4, x + 22, y + 26), fill=col)
        d.text((x + 32, y + 15), t, font=f(20), fill=SUB, anchor='lm')
        x += int(d.textlength(t, font=f(20))) + 80
    y = 150
    for title, sub, cl, hu in rows:
        d.text((pad, y), title, font=f(26, True), fill=TXT)
        d.text((pad + int(d.textlength(title, font=f(26, True))) + 18, y + 16), sub, font=f(20), fill=SUB, anchor='lm')
        y0 = y + 70
        d.rounded_rectangle((pad - 12, y0 - 28, pad + cw + 12, y0 + cl.size[1] + 12), 12, fill=PANEL)
        d.text((pad, y0 - 14), T('Cluster: picture and lane row', '계기판: 그림 칸과 차선 줄'), font=f(18, True), fill=SUB, anchor='lm')
        S.paste(cl, (pad, y0 + 4))
        hx = pad + cw + gap
        d.rounded_rectangle((hx - 12, y0 - 28, hx + hw + 12, y0 + hu.size[1] + 12), 12, fill=PANEL)
        d.text((hx, y0 - 14), T('HUD: picture and lane cell (enlarged)', 'HUD: 그림 칸과 차선 칸 (확대)'), font=f(18, True), fill=SUB, anchor='lm')
        S.paste(hu, (hx, y0 + 4))
        y += rowh
    save(S, 'v1.8-lanes.png')


ARROWS8 = [(1, 0, ('Left', '좌회전')), (2, 0, ('Right', '우회전')), (49, 0, ('Slight left', '왼쪽 방향')), (50, 0, ('Slight right', '오른쪽 방향')),
           (4, 0, ('U-turn', '유턴')), (23, 45, ('Off-ramp', '나가는 길')), (6, 90, ('Roundabout', '회전교차로')), (12, 0, ('Destination', '목적지'))]


def arrows8():
    sc, pad = 1, 24
    W = pad + len(ARROWS8) * (221 * sc + 16) + pad
    S = Image.new('RGB', (W, 150 + 2 * (158 * sc + 60)), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 18), T('Turn pictures on the cluster: original (ghackt) and v1.8', '계기판 길 안내 그림: 원본(ghackt)과 v1.8'), font=f(30, True), fill=(255, 255, 255))
    for i, (t, a, name) in enumerate(ARROWS8):
        d.text((pad + i * (221 * sc + 16) + 221 * sc // 2, 88), T(*name), font=f(18), fill=SUB, anchor='mm')
    for r, (old, label) in enumerate([(True, T('Original (ghackt)', '원본 (ghackt)')), (False, T('This build v1.8', '이 수정판 v1.8'))]):
        y = 110 + r * (158 * sc + 60)
        d.text((pad, y), label, font=f(22, True), fill=(255, 200, 120) if old else (150, 220, 150))
        for i, (t, a, name) in enumerate(ARROWS8):
            o = draw8('drawm %d %d ' % (t, a), DAY, old=old)
            x = pad + i * (221 * sc + 16)
            S.paste(up(o[(0, 'pic')], sc), (x, y + 34))
    save(S, 'compare-turn-by-turn-v1.8.png')


def menu8():
    W, H = 760, 640
    S = Image.new('RGB', (W, H), (22, 26, 32))
    d = ImageDraw.Draw(S)
    d.text((30, 20), 'CarPlay Advanced Settings', font=f(30, True), fill=(255, 255, 255))
    rows = ['CarPlay directions in HUD', '> Setup', 'Copy logs to USB', 'Install update from USB', 'Restart head unit',
            'Version: CPA_own v1.8']
    for i, r in enumerate(rows):
        y = 80 + i * 72
        last = i == len(rows) - 1
        d.rounded_rectangle((25, y, W - 25, y + 60), 8, fill=(45, 60, 85) if 2 <= i < len(rows) - 1 else (36, 40, 48))
        box = i not in (1, len(rows) - 1)
        if box:
            d.rectangle((45, y + 18, 69, y + 42), outline=(220, 220, 220), width=2)
        if i == 0:
            d.line((49, y + 30, 56, y + 38, 66, y + 22), fill=(255, 255, 255), width=3)
        d.text((90 if box else 50, y + 30), r, font=f(24), fill=(180, 185, 195) if last else (255, 255, 255), anchor='lm')
    d.text((30, H - 70), T('Blue rows: a USB stick and the head unit only (no phone app, no laptop).',
                         '파란 줄: USB 메모리와 헤드유닛만으로 됨 (휴대폰 앱·노트북 필요 없음)'), font=f(19), fill=(220, 220, 220))
    d.text((30, H - 36), T('Illustration (the car looks different). Restart head unit needs CarPlay connected.',
                         '예시 그림 (실제 화면과 다름). Restart head unit은 CarPlay 연결 중에 동작'), font=f(18), fill=(180, 180, 180))
    save(S, 'menu-v1.8.png')


# findings/colours-6wb.png: SetFillColor 0x21B's numbers on a BMW F33 LCI 6WB + HUD (car photos 2026-11-29, 2026-12-01; findings/colours.md)
CNAMES = {'or': ((251, 116, 59), 'orange', '주황'), 'dr': ((149, 39, 27), 'dark red', '진빨'), 'wh': ((248, 248, 245), 'white', '흰색'),
          'lg': ((205, 205, 200), 'light grey', '연회색'), 'dg': ((110, 106, 100), 'dark grey', '진회색'),
          're': ((225, 45, 40), 'red', '빨강'), 'bk': ((0, 0, 0), 'black', '검정')}
CROWS = [('0, 1', ['t'] * 4, None), ('2', ['or', 'lg', 'or', 'lg'], None),
         ('3', ['dr', 'dg', 'dr', 'dg'], ('not this way (lanes, branches)', '가지 않는 차선·갈래')),
         ('4', ['or', 'wh', 'or', 'wh'], ('the way to go, the arrow', '갈 방향, 길 안내 화살표')),
         ('5', ['re', 'or', 're', 'or'], ('not used since v1.7.07', 'v1.7.07부터 안 씀')), ('6', ['wh'] * 4, None),
         ('7', ['bk', 'bk', 'n', 'n'], None), ('8', ['re', 're', 'or', 'or'], None), ('9', ['bk', 'bk', 'n', 'n'], None),
         ('10', ['t'] * 4, None), ('11', ['or'] * 4, None), ('12-31', ['t'] * 4, None)]


def colours():
    cw, ch, gap, lx = 190, 90, 16, 150
    W, top = lx + 4 * (cw + gap) + 340, 140
    H = top + len(CROWS) * (ch + gap) + 170
    S = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(S)
    d.text((40, 30), T('Colour numbers (the same in every driving mode; day and night differ)',
                       '색 번호별 색 (주행 모드와 상관없음, 낮/밤에 따라 다름)'), font=f(30, True), fill=(255, 255, 255))
    for i, t in enumerate([T('Cluster night', '계기판 야간'), T('Cluster day', '계기판 낮'), T('HUD night', 'HUD 야간'), T('HUD day', 'HUD 낮'),
                           T('Used for (v1.8)', '쓰는 곳 (v1.8)')]):
        d.text((lx + i * (cw + gap) + (cw // 2 if i < 4 else 0), 108), t, font=f(22), fill=TXT, anchor='mm' if i < 4 else 'lm')
    for r, (num, cells, use) in enumerate(CROWS):
        y = top + r * (ch + gap)
        d.text((lx - 30, y + ch // 2), num if LANG != 'ko' else num.replace(', ', '·') + '번', font=f(28, True), fill=TXT, anchor='rm')
        for i, c in enumerate(cells):
            x = lx + i * (cw + gap)
            box = (x, y, x + cw, y + ch)
            if c in ('t', 'n'):
                d.rounded_rectangle(box, 6, outline=(90, 94, 102), width=2)
                d.text((x + cw // 2, y + ch // 2), T('clear', '투명') if c == 't' else T('not shown', '안 보임'), font=f(22),
                       fill=(130, 134, 142), anchor='mm')
            else:
                d.rounded_rectangle(box, 6, fill=CNAMES[c][0], outline=(90, 94, 102) if c == 'bk' else None, width=2)
        if use:
            x = lx + 4 * (cw + gap) + 4
            d.rounded_rectangle((x, y + 22, W - 20, y + ch - 22), 8, outline=(220, 220, 220), width=2)
            d.text(((x + W - 20) // 2, y + ch // 2), T(*use), font=f(19), fill=(235, 235, 235), anchor='mm')
    y = top + len(CROWS) * (ch + gap) + 20
    d.text((40, y), T('Colour names', '색 이름'), font=f(19), fill=SUB)
    x = 40
    for k in ['or', 'dr', 'wh', 'lg', 'dg', 're', 'bk']:
        col, en, ko = CNAMES[k]
        d.rounded_rectangle((x, y + 32, x + 46, y + 78), 6, fill=col, outline=(90, 94, 102), width=2)
        d.text((x + 56, y + 55), T(en, ko), font=f(21), fill=TXT, anchor='lm')
        x += 70 + int(d.textlength(T(en, ko), font=f(21))) + 40
    d.text((40, y + 110), T('Clear = the background shows through. The HUD cannot show black (7, 9). Orange as the HUD shows 2 at night.',
                            '투명 = 바탕이 그대로 보임. HUD는 검정(7·9번)을 표시하지 못해 투명하게 나옴. 주황은 HUD 야간 2번 기준.'),
           font=f(18), fill=SUB)
    save(S, 'colours-6wb.png', ROOT / 'findings')


# v1.8: the lane drawings themselves, original (ghackt: in the picture, under the arrow) against v1.8's lane cells
LANEGLYPHS8 = [(('Straight, left, right, U-turn', '직진·좌·우·유턴'), '2/-180/-180;2/-90/-90;2/0/0;2/90/90'),
               (('Slight left and right', '약한 좌·우'), '2/-45/-45;2/45/45'),
               (('Lanes with two or three ways', '갈래가 둘·셋인 차선'), '2/0/-90,0;2/0/0,90;2/-90/-90,90;2/0/-90,0,90'),
               (('Lanes not to take (dark)', '가지 않는 차선 (어둡게)'), '0/1000/-90;2/0/0;2/0/0;0/1000/0,90')]


def xcrop(im, y0=0, y1=None, pad=8):
    """the columns of im that are not black (rows y0..y1), padded; the full height of those rows"""
    c = im.crop((0, y0, im.size[0], y1 or im.size[1]))
    b = c.convert('L').point(lambda v: 255 if v > 12 else 0).getbbox()
    if not b:
        return c
    return c.crop((max(0, b[0] - pad), 0, min(c.size[0], b[2] + pad), c.size[1]))


def lane_glyphs8():
    sc, pad, lw = 3, 30, 300
    rows = []
    for name, ln in LANEGLYPHS8:
        old = draw8('drawm 3 0 %s' % ln, DAY, old=True)[(0, 'pic')]
        new = draw8('drawm 3 0 %s' % ln, DAY)
        rows.append((T(*name), up(xcrop(old, 96, 146), sc), up(xcrop(new[(0, 'lane')]), sc), up(xcrop(new[(2, 'lane')]), sc)))
    cols = [max(r[i].size[0] for r in rows) for i in (1, 2, 3)]
    W = pad + lw + sum(cols) + 2 * 40 + pad
    rowh = [max(r[i].size[1] for i in (1, 2, 3)) + 40 for r in rows]
    S = Image.new('RGB', (W, 150 + sum(rowh)), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 22), T('Lane arrows: original (ghackt) and v1.8 (day colours, 3x)', '차선 화살표: 원본(ghackt)과 v1.8 (낮 색, 3배)'),
           font=f(30, True), fill=(255, 255, 255))
    heads = [T('Original (ghackt): in the picture', '원본(ghackt): 그림 칸 안'), T('v1.8 cluster: lane row', 'v1.8 계기판: 차선 줄'),
             T('v1.8 HUD: lane cell', 'v1.8 HUD: 차선 칸')]
    x = pad + lw
    xs = []
    for i, h in enumerate(heads):
        xs.append(x)
        d.text((x, 92), h, font=f(20, True), fill=(255, 200, 120) if i == 0 else (150, 220, 150), anchor='lm')
        x += cols[i] + 40
    y = 130
    for (label, a, b, c), h in zip(rows, rowh):
        d.text((pad, y + (h - 40) // 2), label, font=f(21), fill=TXT, anchor='lm')
        for im, x0 in zip((a, b, c), xs):
            S.paste(im, (x0, y + (h - 40 - im.size[1]) // 2))
        y += h
    save(S, 'compare-lane-arrows-v1.8.png')


# ---- v1.9 ----------------------------------------------------------------------------------------------------------------------
POS9 = ('가나', '가나구', '가나다동', '가나로')  # made-up names (no real street in the repository)
LIMIT9 = {0: 10.0, 2: 12.0}  # the street cell's width in Hangul (findings/hud-texts.md: cluster 10.0-10.6, HUD 12.0-13.0)


def _v1802():
    import importlib.util
    sys.path.insert(0, str(ROOT / 'tests'))
    spec = importlib.util.spec_from_file_location('v1802', ROOT / 'tests' / 'test_hud_v1802.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cut9(text, inst, font):
    """the street line as the screen shows it: whole characters while the width (one Hangul = 1) stays within the cell's"""
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    one = d.textlength('가', font=font)
    out = ''
    for ch in text:
        if d.textlength(out + ch, font=font) / one > LIMIT9[inst]:
            break
        out += ch
    return out.rstrip()


def mock9(inst, pic, lane, street, dist='', unit='', sc=2):
    """an illustration of one screen: the street line, the distance and unit, the picture and its lane cell (cells from hudsim,
    texts in a stand-in font, cut as the screen cuts them)"""
    if inst == 0:  # the cluster: the street on top, the distance right above the picture's right edge, the lane row below
        fs, fd, fu = f(25 * sc, True), f(21 * sc, True), f(13 * sc, True)
        W, top = 300 * sc, 74 * sc
        S = Image.new('RGB', (W, top + 158 * sc + 50 * sc), (0, 0, 0))
        d = ImageDraw.Draw(S)
        d.text((W // 2, 18 * sc), cut9(street, 0, fs), font=fs, fill=(250, 250, 250), anchor='mm')
        px = (W - 221 * sc) // 2
        right = px + 205 * sc
        if dist or unit:
            uw = d.textlength(unit, font=fu)
            d.text((right - uw - (3 * sc if unit else 0), 52 * sc), dist, font=fd, fill=(250, 250, 250), anchor='rs')
            d.text((right - uw, 52 * sc), unit, font=fu, fill=(250, 250, 250), anchor='ls')
        S.paste(up(pic, sc), (px, top))
        if lane:
            S.paste(up(lane, sc), ((W - 283 * sc) // 2, top + 158 * sc + 6 * sc))
        return S
    # the HUD: the street on top, the distance left of the picture, the lane cell under the picture (32 px wider each side)
    fs, fd, fu = f(17 * sc, True), f(19 * sc, True), f(13 * sc, True)
    W, top, px = 300 * sc, 34 * sc, 150 * sc
    S = Image.new('RGB', (W, top + 92 * sc), (0, 0, 0))
    d = ImageDraw.Draw(S)
    d.text((W // 2, 14 * sc), cut9(street, 2, fs), font=fs, fill=(250, 250, 250), anchor='mm')
    if dist or unit:
        uw = d.textlength(unit, font=fu)
        d.text((px - 8 * sc - uw - (2 * sc if unit else 0), top + 36 * sc), dist, font=fd, fill=(250, 250, 250), anchor='rs')
        d.text((px - 8 * sc - uw, top + 36 * sc), unit, font=fu, fill=(250, 250, 250), anchor='ls')
    S.paste(up(pic, sc), (px, top))
    if lane:
        S.paste(up(lane, sc), (px - 32 * sc, top + 73 * sc))
    return S


def nav9(cmd):
    o = draw8(cmd, DAY)
    return o[(0, 'pic')], o.get((0, 'lane')), o[(2, 'pic')], o.get((2, 'lane'))


def screens9():
    v = _v1802()
    ims, texts = draw9(['clock 320000', 'pos ' + v.pos_bytes(*POS9), v.c17(300, 30), 'addr'])  # driven 5 min, a GPS fix
    blank = lambda inst: Image.new('RGB', (221, 158) if inst == 0 else (120, 72), (0, 0, 0))
    turn = nav9('drawm 2 0 0/1000/-90;0/1000/0;2/90/0,90')
    start = nav9('drawm 11 0 ')
    flag = nav9('drawm 10 0 ')
    rows = [
        (T('Guiding', '길 안내 중'), T('time left before the street (an option)', '길 이름 앞에 남은 시간 (옵션)'),
         turn, '0:12 · 가나로', '300', 'm'),
        (T('Departure, 10 s', '출발 안내 10초'), T('a new route, before the GPS fix', '새 경로, GPS 잡기 전'),
         start, '0:12 · 3.2km 남음 · 가나다공원', '', ''),
        (T('A new song, 5 s', '곡이 바뀜 5초'), T('then the street line again', '그 뒤 다시 길 이름 줄'), turn, '♬ 노래 제목 - 가수', '300', 'm'),
        (T('The route ends', '길 안내 끝'), T('near the destination, then cleared', '목적지 근처, 5초 뒤 비움'), flag, '목적지 도착', '', ''),
        (T('No route', '경로 없을 때'), T('district · road, drive time, compass', '동 · 도로, 주행 시간, 나침반'),
         (ims[(0, 'pic')], ims[(0, 'lane')], ims[(2, 'pic')], ims[(2, 'lane')]), texts[(0, 0x1a)], texts[(0, 0x1b)], ''),
    ]
    sc, pad, gap = 1.5, 36, 40
    sc2 = 3  # drawn at 3x, shown at 1.5x
    built = [(t, sub, mock9(0, c[0], c[1], st, di, un, sc2), mock9(2, c[2], c[3], st, di, un, sc2)) for t, sub, c, st, di, un in rows]
    half = lambda im: im.resize((round(im.size[0] * sc / sc2), round(im.size[1] * sc / sc2)), Image.LANCZOS)
    built = [(t, sub, half(c), half(h)) for t, sub, c, h in built]
    cw, ch, hh = built[0][2].size[0], built[0][2].size[1], built[0][3].size[1]
    colw = cw + gap
    W = pad + 3 * colw - gap + pad
    grouph = 70 + ch + 46 + hh + 50
    S = Image.new('RGB', (W, 130 + 2 * grouph + 10), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 24), T('What the cluster and the HUD show (v1.9, day colours)', '계기판과 HUD에 나오는 것 (v1.9, 낮 색)'), font=f(34, True),
           fill=(255, 255, 255))
    d.text((pad, 80), T('Drawn from the code: the cells as hud.h sends them; the texts in a stand-in font, cut where each screen cuts them.',
                        '코드로 그린 예시: 칸 그림은 hud.h가 보내는 그대로, 글자는 비슷한 글꼴로 각 화면이 자르는 곳에서 잘라 그렸습니다.'),
           font=f(19), fill=SUB)
    for k, (title, sub, cl, hu) in enumerate(built):
        x, y = pad + (k % 3) * colw, 130 + (k // 3) * grouph
        d.text((x, y + 6), title, font=f(25, True), fill=TXT)
        d.text((x, y + 42), sub, font=f(17), fill=SUB)
        y0 = y + 70
        for im, lab in ((cl, T('Cluster', '계기판')), (hu, T('HUD (enlarged)', 'HUD (확대)'))):
            d.rounded_rectangle((x - 8, y0 - 4, x + im.size[0] + 8, y0 + im.size[1] + 26), 10, fill=PANEL)
            S.paste(im, (x, y0))
            d.text((x + 4, y0 + im.size[1] + 12), lab, font=f(15, True), fill=SUB, anchor='lm')
            y0 += im.size[1] + 46
    x, y = pad + 2 * colw, 130 + grouph + 70
    for line in (T('Made-up names.', '이름은 지어낸 것입니다.'),
                 T('A long street line is cut at the', '긴 길 이름 줄은 화면 폭에서'),
                 T('screen\'s width: cluster about 10', '잘립니다: 계기판 한글 약 10자,'),
                 T('Hangul, HUD about 12.', 'HUD 약 12자.'),
                 '', T('The departure line: the destination', '출발 안내: 계기판에서는 목적지가'),
                 T('is mostly cut on the cluster.', '거의 잘립니다.')):
        d.text((x, y), line, font=f(19), fill=SUB)
        y += 30
    save(S, 'v1.9-screens.png')


def compass9():
    """the compass without a route: by day, and at night before v1.8.04 (the cluster's N red among orange) and from it (white)"""
    v = _v1802()
    cmds = ['pos ' + v.pos_bytes(*POS9), v.c17(300, 30), 'addr']
    day, _ = draw9(cmds, 0)
    night, _ = draw9(cmds, 1)
    old = {k: im.copy() for k, im in night.items()}
    for k in ((0, 'pic'), (0, 'lane')):  # before v1.8.04 the cluster's N stayed colour 8 at night (red): white now -> red again
        px = old[k].load()
        for x in range(old[k].size[0]):
            for y in range(old[k].size[1]):
                if px[x, y] == (248, 248, 245):
                    px[x, y] = (225, 45, 40)
    cols = [(T('Day', '낮'), day), (T('Night, up to v1.8.03', '밤, v1.8.03까지'), old), (T('Night, v1.9', '밤, v1.9'), night)]
    sc, hs, pad, gap = 1, 2, 36, 36
    cells = []
    for title, o in cols:
        c = Image.new('RGB', (283 * sc, (158 + 46) * sc), (0, 0, 0))
        c.paste(up(o[(0, 'pic')], sc), ((283 - 221) * sc // 2, 0))
        c.paste(up(o[(0, 'lane')], sc), (0, (158 + 6) * sc))
        h = Image.new('RGB', (184 * hs, 92 * hs), (0, 0, 0))
        h.paste(up(o[(2, 'pic')], hs), (32 * hs, 0))
        h.paste(up(o[(2, 'lane')], hs), (0, 73 * hs))
        cells.append((title, c, h))
    cw = max(cells[0][1].size[0], cells[0][2].size[0])
    W = pad + len(cells) * (cw + gap) - gap + pad
    H = 130 + cells[0][1].size[1] + 40 + cells[0][2].size[1] + 90
    S = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 22), T('Compass without a route: cluster (top) and HUD (bottom, 2x)', '경로 없을 때 나침반: 계기판(위)과 HUD(아래, 2배)'),
           font=f(30, True), fill=(255, 255, 255))
    for i, (title, c, h) in enumerate(cells):
        x = pad + i * (cw + gap)
        d.text((x + cw // 2, 92), title, font=f(22, True), fill=(150, 220, 150) if i == 2 else TXT, anchor='mm')
        S.paste(c, (x + (cw - c.size[0]) // 2, 120))
        S.paste(h, (x + (cw - h.size[0]) // 2, 120 + c.size[1] + 40))
    d.text((pad, H - 52), T('Colours as photographed (findings/colours.md). From v1.8.04 the N is white at night on both screens.',
                            '색은 사진에 맞춘 대표 색(findings/colours.md). v1.8.04부터 밤에는 두 화면 모두 N이 흰색입니다.'),
           font=f(18), fill=SUB)
    save(S, 'v1.9-compass.png')


# v2.4: the HUD's three pictures and the extended bitmap's screens, as the program sends them (tests/test_v24.py's harness and
# tests/hud_screen.py put its calls together); the street, the speed and the HUD's own distance are drawn here with a plain font
L24, L24_8 = '0/1000/-90;1/1000/0;2/90/0,90', '0/1000/-90;0/1000/-90;0/1000/0;1/1000/0;1/1000/0;2/90/0,90;2/90/90;0/1000/90'
_t24 = None


def shot24(cmds, big=False, basic=False, **route):
    global _t24
    if _t24 is None:
        sys.path.insert(0, str(ROOT / 'tests'))
        import test_v24
        test_v24.V24Ext.setUpClass()
        _t24 = test_v24.V24Ext('test_three_choices')
    import hud_screen
    r = dict(ms=0, dist=1200, lanes=L24)
    Path('/dev/shmem/carplaymenu-odo').unlink(missing_ok=True)
    r.update(route)
    out = _t24.run_g('noecho\n%sfull\nutc 693e80b4\nbgon\n%s' % ('bigcells 1\n' if big else '', cmds), route=r, ext=not basic)
    return hud_screen.Screen(*((0, 0, 286, 115) if big else ())).feed(out).picture()


def on24(im, sc=2):
    o = Image.new('RGB', im.size, (0, 0, 0))
    o.paste(im, (0, 0), im)
    return up(o, sc)


def hud24():
    """the three choices at the same moment, about where a 184 x 89 HUD has them"""
    W, H, sc = 350, 118, 3
    kinds = [(T('(beta) Extended bitmap (default)', '(beta) 비트맵 확장 (처음 설정)'), 'x'),
             (T('Standard bitmap', '기존 비트맵'), 'b'), (T('Polygon', '폴리곤'), 'p')]
    cases = [(T('300 m before the turn', '회전 300 m 전'), dict(ms=2, dist=300)), (T('100 m before the turn', '회전 100 m 전'), dict(ms=2, dist=100))]
    pad, gap = 30, 26
    S = Image.new('RGB', (pad * 2 + W * 2 * len(cases) + gap, 96 + len(kinds) * (H * 2 + 56) + 50), BG)
    d = ImageDraw.Draw(S)
    for j, (name, _) in enumerate(cases):
        d.text((pad + j * (W * 2 + gap), 24), name, font=f(26, True), fill=TXT)
    for i, (name, kind) in enumerate(kinds):
        for j, (_, r) in enumerate(cases):
            o = Image.new('RGB', (W * sc, H * sc), (0, 0, 0))
            q = ImageDraw.Draw(o)
            w = (245, 245, 245)
            q.text((172 * sc, 9 * sc), 'Main Street', font=f(17 * sc), fill=w, anchor='mm')
            q.text((52 * sc, 98 * sc), '80', font=f(44 * sc, True), fill=w, anchor='ms')
            m = r['dist']
            if kind == 'x':
                q.text((84 * sc, 98 * sc), 'km/h', font=f(11 * sc), fill=w, anchor='ls')
                im = shot24('bgroute', **r)
                o.paste(up(im.convert('RGB'), sc), (106 * sc, 22 * sc), im.resize((im.width * sc, im.height * sc), 0).getchannel('A'))
            else:
                q.text((187 * sc, 38 * sc), '%d m' % m, font=f(17 * sc), fill=w, anchor='rm')
                q.rounded_rectangle((100 * sc, 52 * sc, 109 * sc, 100 * sc), 2 * sc, outline=(150, 165, 175), width=sc)
                q.rectangle((102 * sc, (98 - 44 * m // 500) * sc, 107 * sc, 98 * sc), fill=w)
                if kind == 'b':
                    im = shot24('bgroute', basic=True, **r).crop((66, 0, 250, 89))
                    o.paste(up(im.convert('RGB'), sc), (172 * sc, 22 * sc), im.resize((im.width * sc, im.height * sc), 0).getchannel('A'))
                else:
                    a = draw8('drawm 2 0 ' + L24, DAY)
                    o.paste(up(a[2, 'pic'], sc), (204 * sc, 22 * sc))
                    o.paste(up(a[2, 'lane'], sc), (172 * sc, 95 * sc))
            x, y = pad + j * (W * 2 + gap), 76 + i * (H * 2 + 56)
            d.text((x, y), name, font=f(21, True), fill=(120, 215, 160) if kind == 'x' else SUB)
            S.paste(o.resize((W * 2, H * 2), Image.LANCZOS), (x, y + 32))
    d.text((pad, S.height - 40), T('Expected look (not a photo). The guidance pictures are what the program sends; the street, the speed and the HUD\'s own distance are drawn for illustration.',
                                  '예상 그림입니다(사진 아님). 길 안내 그림은 프로그램이 보내는 그대로이고, 길 이름·속도·순정 거리 글자는 보기로 그렸습니다.'),
           font=f(18), fill=SUB)
    save(S, 'v2.4-hud-choices.png')


def screens24():
    """the extended bitmap's screens, for both cell sizes"""
    off = 'clock 1580000\ngps e1 4\nodo 4a38\nbgoff 1 1'
    arr = 'odo 0\nbgroute\nclock 960000\nodo 2af8\nbgarrive'
    scenes = [(T('Far: time and distance left', '먼 단계: 남은 시간·거리'), 'bgroute', dict()),
              (T('Near: the bar and the turn after', '가까운 단계: 거리 막대, 그다음 회전'), 'bgroute', dict(ms=2, dist=300)),
              (T('From 150 m: green', '150 m부터: 초록'), 'bgroute', dict(ms=2, dist=140)),
              (T('Eight lanes', '8차선'), 'bgroute', dict(ms=2, dist=300, lanes=L24_8)),
              (T('Roundabout: the exit', '회전교차로: 출구 번호'), 'bgroute', dict(ms=2, dist=200, type=30)),
              (T('No lanes', '차선 정보가 없을 때'), 'bgroute', dict(ms=2, dist=400, lanes='')),
              (T('Arrival: the trip', '도착: 걸린 시간·달린 거리'), arr, dict()),
              (T('No route: north, drive, tape', '경로 없음: 북쪽·운행 시간·거리'), off, dict()),
              (T('Night', '밤 (전조등 켜짐)'), 'night 1\nbgroute', dict(ms=2, dist=300))]
    pad, cols = 24, 3
    y = 20
    blocks = []
    for big, title in ((False, T('Most 6WB HUDs (picture cell 184 x 89, e.g. F33)', '대부분의 6WB HUD (그림 칸 184×89, 예: F33)')),
                       (True, T('Larger HUDs (picture cell 286 x 115, e.g. F10)', '칸이 큰 HUD (그림 칸 286×115, 예: F10)'))):
        blocks.append((title, [(n, on24(shot24(c, big, **r))) for n, c, r in scenes]))
    cw = max(im.width for _, b in blocks for _, im in b) + 22
    W = pad * 2 + cols * cw - 22
    hh = sum(56 + 3 * (b[0][1].height + 50) for _, b in blocks) + 60
    S = Image.new('RGB', (W, hh), BG)
    d = ImageDraw.Draw(S)
    for title, b in blocks:
        d.text((pad, y), title, font=f(25, True), fill=TXT)
        y += 48
        for k, (n, im) in enumerate(b):
            x = pad + (k % cols) * cw
            d.text((x, y), n, font=f(19, True), fill=SUB)
            S.paste(im, (x, y + 28))
            if k % cols == cols - 1:
                y += im.height + 50
        y += 8
    d.text((pad, hh - 40), T('Drawn by this build\'s own code, enlarged twice. On the HUD the black is transparent.', '이 수정판의 코드가 그린 그림 그대로, 2배 확대. 실제 HUD는 검은 곳이 투명합니다.'),
           font=f(18), fill=SUB)
    save(S, 'v2.4-hud-screens.png')



_t26 = None


def screens26():
    """v2.6: the 6WA's colour bitmap, its screens"""
    global _t26
    if _t26 is None:
        sys.path.insert(0, str(ROOT / 'tests'))
        import test_v26_6wa
        test_v26_6wa.V26Wa.setUpClass()
        _t26 = test_v26_6wa.V26Wa('test_no_hud')
    off = 'clock 1580000\ngps e1 4\nodo 4a38\nbgoff 1 1'
    arr = 'odo 0\nbgroute\nclock 960000\nodo 2af8\nbgarrive'
    scenes = [(T('Far: time and distance left', '먼 단계: 남은 시간·거리'), 'bgroute', dict(ms=0, dist=1200)),
              (T('Near: the bar and the turn after', '가까운 단계: 거리 막대, 그다음 회전'), 'bgroute', dict()),
              (T('From 150 m: green', '150 m부터: 초록'), 'bgroute', dict(dist=140)),
              (T('Eight lanes', '8차선'), 'bgroute', dict(lanes=L24_8)),
              (T('Roundabout: the exit', '회전교차로: 출구 번호'), 'bgroute', dict(dist=200, type=30)),
              (T('No lanes', '차선 정보가 없을 때'), 'bgroute', dict(dist=400, lanes='')),
              (T('Arrival: the trip', '도착: 걸린 시간·달린 거리'), arr, dict()),
              (T('No route: north, drive, tape', '경로 없음: 북쪽·운행 시간·거리'), off, dict()),
              (T('Night', '밤 (전조등 켜짐)'), 'night 1\nbgroute', dict())]
    pad, cw, ch = 24, 248 * 2 + 22, 77 * 2 + 50
    S = Image.new('RGB', (pad * 2 + 3 * cw - 22, 20 + 3 * ch + 50), BG)
    d = ImageDraw.Draw(S)
    for k, (n, c, r) in enumerate(scenes):
        im = _t26.shot('utc 693e80b4\n' + c, dict(dict(lanes=L24), **r))
        x, y = pad + (k % 3) * cw, 20 + (k // 3) * ch
        d.text((x, y), n, font=f(19, True), fill=SUB)
        S.paste(up(im, 2), (x, y + 28))
    d.text((pad, S.height - 40), T('Drawn by this build\'s own code, enlarged twice. On the HUD the black is transparent.', '이 수정판의 코드가 그린 그림 그대로, 2배 확대. 실제 HUD는 검은 곳이 투명합니다.'),
           font=f(18), fill=SUB)
    save(S, 'v2.6-6wa-screens.png')


def menu9():  # v2.9: as a car set to 6WB sees it (rows by car, the song title and the touchpad pages); v2.6: the HUD's picture by car; v2.4: the HUD's picture is a page of three; v2.0: Setup's rows (the street line's time out, the HUD's two rows in)
    W, H = 760, 880
    S = Image.new('RGB', (W, H), (22, 26, 32))
    d = ImageDraw.Draw(S)
    d.text((30, 20), 'Setup', font=f(30, True), fill=(255, 255, 255))
    rows = [('> Car and HUD type', None, None),
            ('> 6WB cluster + HUD', None, None), ('> Touchpad', None, None), (T('Display', '표시'), 0, None), ('> Song title', None, None),
            ('> Compass (off navi)', None, None),
            ('Street name and drive time (off navi)', True, T('district · road, 0:05', '동 · 도로, 0:05')),
            ('Debug log', True, T('for bug reports (on after the first install)', '문제 보고용 (처음 설치하면 켜짐)'))]
    y = 80 - 92
    for r, box, note in rows:
        y += 92
        if box == 0:  # the header, in half a row
            d.line((25, y + 4, W - 25, y + 4), fill=(90, 98, 110), width=2)
            d.text((30, y + 30), r, font=f(19, True), fill=(185, 195, 210), anchor='lm')
            y -= 42
            continue
        d.rounded_rectangle((25, y, W - 25, y + 76), 8, fill=(45, 60, 85) if box else (36, 40, 48))
        if box is not None:
            d.rectangle((45, y + 26, 69, y + 50), outline=(220, 220, 220), width=2)
            if box:
                d.line((49, y + 38, 56, y + 46, 66, y + 30), fill=(255, 255, 255), width=3)
            d.text((90, y + 26), r, font=f(23), fill=(255, 255, 255), anchor='lm')
            d.text((90, y + 54), note, font=f(17), fill=(185, 195, 210), anchor='lm')
        else:
            d.text((50, y + 38), r, font=f(23), fill=(255, 255, 255), anchor='lm')
    d.text((30, H - 76), T('Ticked rows: on from the start; a change applies within 5 s.',
                         '체크된 줄: 처음부터 켜져 있고, 바꾸면 5초 안에 적용됩니다.'), font=f(19), fill=(220, 220, 220))
    d.text((30, H - 42), T('Illustration, car type 6WB (the car looks different). Media/Radio -> CarPlay Advanced Settings',
                         '예시 그림, 차종 6WB (실제 화면과 다름). Media/Radio → CarPlay Advanced Settings'), font=f(18), fill=(180, 180, 180))
    save(S, 'menu-setup-v2.9.png')


JOBS = {'lanes': lanes, 'roundabout': roundabout, 'camera': camera, 'menu': menu, 'lanes8': lanes8, 'arrows8': arrows8,
        'menu8': menu8, 'colours': colours, 'lanearrows8': lane_glyphs8,
        'screens9': screens9, 'compass9': compass9, 'menu9': menu9, 'hud24': hud24, 'screens24': screens24, 'screens26': screens26}

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for LANG in ['ko'] if '--ko' in sys.argv else ['en'] if '--en' in sys.argv else ['en', 'ko']:
        for name in args or JOBS:
            if name not in JOBS:
                sys.exit('unknown picture %s (%s)' % (name, ', '.join(JOBS)))
            JOBS[name]()
            print('made', name, LANG)
