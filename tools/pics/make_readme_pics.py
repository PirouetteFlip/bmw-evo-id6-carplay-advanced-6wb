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
Older (English only, linked from the changelog): lanes (v1.5-lanes.png), roundabout (roundabout-straight-v1.5.png), menu
(menu-v1.5.png).

After a change to the pictures (src/hudartpx.h, hud.h's lanes), run it and look at the files before committing them. The picture
names carry the version the README links; rename both together for a new look.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hudsim import draw, draw8, up, DAY  # noqa: E402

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


JOBS = {'lanes': lanes, 'roundabout': roundabout, 'camera': camera, 'menu': menu, 'lanes8': lanes8, 'arrows8': arrows8,
        'menu8': menu8, 'colours': colours, 'lanearrows8': lane_glyphs8}

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for LANG in ['ko'] if '--ko' in sys.argv else ['en'] if '--en' in sys.argv else ['en', 'ko']:
        for name in args or JOBS:
            if name not in JOBS:
                sys.exit('unknown picture %s (%s)' % (name, ', '.join(JOBS)))
            JOBS[name]()
            print('made', name, LANG)
