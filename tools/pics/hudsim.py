#!/usr/bin/env python3
"""Draws what hud.h sends, without a car: the cluster's picture (221 x 158) and the HUD's picture (120 x 72).

hud.h is built for this computer with tests/test_hud_6wb_path.py's harness (a fake 6WB cluster with its windscreen HUD), plus the
commands below; every AddPolygon it sends is drawn into an image per screen. make_readme_pics.py uses it for the README's pictures.

    from hudsim import draw
    shots = draw('drawl 2 0 0/1000/-90;0/1000/0;2/90/0,90')       # turn right, 3 lanes: {(0,'pic'): Image, (2,'pic'): Image}
    python3 tools/pics/hudsim.py 'drawl 3 0 1/0/0;2/0/0' out.png   # a quick look

Commands (one per call, after the set-up): "drawl TYPE ANGLE LANES" (LANES as rghook.c publishes them, "status/highlight/a,a;...";
status 0 not, 1 can, 2 recommended; highlight 1000 = none), "knobs 0 ART_BIG" (hud_art_big). The set-up is a 6WB with the new
pictures, the plane 221 x 158 and the HUD's picture 120 x 72, as in the F33 (v1.5: the cluster's lane row is gone, the lanes are in the
picture under the arrow).
"""
import os
import subprocess
import sys
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'out' / 'pics'
SETUP = ['layout6wb', 'art', 'size 1f 221 158 2', 'size 1f 120 72 2']
# the car's night palette (fill colours 2..5 as the 6WB shows them at night); 4 is white by day
NIGHT = {2: (255, 140, 0), 3: (110, 20, 20), 4: (255, 150, 40), 5: (230, 0, 0)}
DAY = {2: (205, 205, 200), 3: (110, 106, 100), 4: (248, 248, 245), 5: (251, 116, 59)}  # findings/colours.md (car photos, 2026-12-01)
SIZES = {(0, 'pic'): (221, 158), (0, 'lane'): (283, 40), (2, 'pic'): (120, 72), (2, 'lane'): (184, 17)}

EXTRA = r'''
    else if (!strcmp(cmd, "art")) { g_box1 = {37, 0, 195, 158}; g_box2 = {24, 0, 96, 72}; g_box2Mode = 1; g_hostOf[1] = 0x0102; g_mirror = 1; }
    else if (!strcmp(cmd, "drawt")) { int t=0,an=0,nl=0; sscanf(line+6, "%d %d %d", &t, &an, &nl);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.nl = nl;
      for (int i = 0; i < nl; i++) { g.lanes[i].status = i == 1 ? 2 : 0; g.lanes[i].hl = i == 1 ? -90 : 1000; g.lanes[i].na = 2; g.lanes[i].ang[0] = -90; g.lanes[i].ang[1] = 0; }
      g_box1.x1 = 195; drawPicture(0x1f, g, 0, false); printf("END\n"); }
    else if (!strcmp(cmd, "drawl")) { int t=0,an=0,off=0; sscanf(line+6, "%d %d %n", &t, &an, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an;
      char *q = line + 6 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawPicture(0x1f, g, 0, false); printf("END\n"); }
    else if (!strcmp(cmd, "car8")) { g_car = kCar6wbHud; g_hostOf[1] = 0x0102; g_mirror = 1; use6wb("pics"); }
    else if (!strcmp(cmd, "art0")) { g_artSwitch = 0; }
    else if (!strcmp(cmd, "drawm")) { int t=0,an=0,off=0; sscanf(line+6, "%d %d %n", &t, &an, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.index = 7; strcpy(g.road, "Main St");
      char *q = line + 6 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawManeuver(g, "300", "m", 0); printf("END\n"); }
    else if (!strcmp(cmd, "knobs")) { unsigned a=0,b=0; sscanf(line+6, "%u %u", &a, &b); g_artBig = b; }
    else if (!strcmp(cmd, "mirror")) { g_hostOf[1] = 0x0102; g_mirror = 1; }
    else if (!strcmp(cmd, "bar")) { unsigned v = (unsigned)strtoul(line + 4, 0, 10); unsigned char d[6] = {0,0x2b,0,0,(unsigned char)(v>>8),(unsigned char)v}; inject(0x82, 0, 0x0101, 0x2001, 0x227, 0xD, d, 6); printf("HELD %d MH %04x\n", held(), mirrorHost()); }
    else if (!strcmp(cmd, "text")) { setText(hDist, line + 5); }
    else if (!strcmp(cmd, "size")) { unsigned hh=0,w=0,ht=0,ins=0; sscanf(line+5, "%x %u %u %u", &hh,&w,&ht,&ins); const unsigned char a[7]={0,(unsigned char)hh,1,(unsigned char)(w>>8),(unsigned char)w,(unsigned char)(ht>>8),(unsigned char)ht}; inject(0x82,(unsigned char)ins,g_host,g_self,0xC04,0xD,a,7); }
    else if (!strcmp(cmd, "cmd")) { FILE *f = fopen("/dev/shmem/carplaymenu-hudcmd","w"); for (char *q = line + 4; *q; q++) fputc(*q == '|' ? '\n' : *q, f); fclose(f); runCmds(); }
'''


def _binary():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'h'
    deps = [Path(__file__), ROOT / 'tests' / 'test_hud_6wb_path.py'] + list((ROOT / 'src').glob('*.h'))
    if exe.exists() and exe.stat().st_mtime > max(p.stat().st_mtime for p in deps):
        return exe
    spec = importlib.util.spec_from_file_location('t', ROOT / 'tests' / 'test_hud_6wb_path.py')
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    anchor = '    else if (!strcmp(cmd, "shown"))'
    assert anchor in t.HARNESS, 'tests/test_hud_6wb_path.py changed: put the commands before another one'
    (WORK / 'h.cpp').write_text(t.HARNESS.replace(anchor, EXTRA + anchor, 1))
    subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % WORK, '-DHUD_PPS="%s/routeguidance"' % WORK,
                    '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(exe), str(WORK / 'h.cpp')], check=True)
    return exe


def render(lines, colours, exact=False):
    """AddPolygon (21d) calls -> one image per screen, at the screen's own pixels (drawn at 8x, then averaged down; exact: at 1x with
    the edge pixels filled, as the cluster fills them, v1.8)"""
    ims, fill = {}, {}
    for l in lines:
        p = l.split()
        if len(p) < 4 or not p[0].isdigit() or len(p[1]) != 2 or len(p[2]) != 3:
            continue
        inst, f, b = int(p[1], 16), int(p[2], 16), bytes(int(x, 16) for x in p[3:])
        key = (inst, 'lane' if (b[0] << 8 | b[1]) in (0x23, 0x24) else 'pic')
        if f == 0x21b:
            fill[key] = b[2]
        if f == 0x21d:
            if key not in ims:
                w, h = SIZES[key]
                ims[key] = Image.new('RGB', (w, h) if exact else (w * 8, h * 8), (0, 0, 0))
            k = b[5]
            dy = 73 if key == (2, 'lane') else 0  # v1.8: the HUD's lane cell takes the rows below its picture (y 73-89)
            sy = lambda v: (v - 0x10000 if v & 0x8000 else v) - dy
            pts = [((b[6 + 4 * i] << 8 | b[7 + 4 * i]) * 8, sy(b[8 + 4 * i] << 8 | b[9 + 4 * i]) * 8) for i in range(k)]
            col = colours.get(fill.get(key, 4), (255, 0, 255))
            if exact:
                ImageDraw.Draw(ims[key]).polygon([(x // 8, y // 8) for x, y in pts], fill=col, outline=col)
            else:
                ImageDraw.Draw(ims[key]).polygon(pts, fill=col)
    if exact:
        return ims
    return {k: im.resize((im.size[0] // 8, im.size[1] // 8), Image.BOX) for k, im in ims.items()}


SETUP8 = ['layout6wb', 'car8', 'size 1f 221 158 2', 'size 1f 120 72 2']  # v1.8: the menu's 6WB + HUD (fixed cells, lane cells)


def draw8(cmd, colours=NIGHT, old=False):
    """v1.8 as driving draws it (drawManeuver): {(0|2, 'pic'|'lane'): Image}; old: upstream's pictures (hud_art 0)"""
    os.makedirs('/dev/shmem', exist_ok=True) if sys.platform.startswith('linux') else None
    r = subprocess.run([str(_binary())], input='\n'.join(SETUP8 + (['art0'] if old else []) + [cmd]) + '\n', capture_output=True,
                       text=True, timeout=60)
    return render(r.stdout.splitlines(), colours, exact=not old)


def draw(cmd, knobs='0 0', colours=NIGHT):
    os.makedirs('/dev/shmem', exist_ok=True) if sys.platform.startswith('linux') else None
    r = subprocess.run([str(_binary())], input='\n'.join(SETUP + ['knobs ' + knobs, cmd]) + '\n', capture_output=True, text=True,
                       timeout=60)
    return render(r.stdout.splitlines(), colours)


# v1.9: the screen without a route (the position, the compass and its tape) as hud.h draws it, on tests/test_hud_v1803.py's harness
# (pos / gps / night / addr), and each screen's own palette for the compass's colours 6 and 8 (findings/colours.md)
PAL9 = {  # (terminal, night): SetFillColor -> RGB
    (0, 0): {2: (205, 205, 200), 3: (110, 106, 100), 4: (248, 248, 245), 6: (248, 248, 245), 8: (225, 45, 40)},
    (0, 1): {2: (251, 116, 59), 3: (149, 39, 27), 4: (251, 116, 59), 6: (248, 248, 245), 8: (225, 45, 40)},
    (2, 0): {2: (205, 205, 200), 3: (110, 106, 100), 4: (248, 248, 245), 6: (248, 248, 245), 8: (251, 116, 59)},
    (2, 1): {2: (251, 116, 59), 3: (149, 39, 27), 4: (251, 116, 59), 6: (248, 248, 245), 8: (251, 116, 59)},
}


def _binary9():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'h9'
    tests = ROOT / 'tests'
    deps = [Path(__file__)] + [tests / n for n in ('test_hud_6wb_path.py', 'test_hud_v1801.py', 'test_hud_v1802.py', 'test_hud_v1803.py')]
    deps += list((ROOT / 'src').glob('*.h'))
    if exe.exists() and exe.stat().st_mtime > max(p.stat().st_mtime for p in deps):
        return exe
    sys.path.insert(0, str(tests))
    spec = importlib.util.spec_from_file_location('v1803', tests / 'test_hud_v1803.py')
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    h = v.p6.HARNESS
    anchor = '    else if (!strcmp(cmd, "shown"))'
    h = h.replace(anchor, v.v1802.EXTRA + v.EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]')
    main = 'int main() {\n  g_log = logLine;'
    h = h.replace(main, v.FAKE + main + '\n  g_song = fakeSong;', 1)
    (WORK / 'h9.cpp').write_text(h)
    subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % WORK, '-DHUD_PPS="%s/rg9"' % WORK,
                    '-DHUD_POS="%s/pos9"' % WORK, '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(exe), str(WORK / 'h9.cpp')],
                   check=True)
    return exe


def draw9(cmds, night=0):
    """v1.9's screen without a route: {(0|2, 'pic'|'lane'): Image} and the texts written {(inst, handle): text}"""
    r = subprocess.run([str(_binary9())], input='\n'.join(['clock 20000', 'car6', 'night %d' % night] + cmds) + '\n',
                       capture_output=True, text=True, timeout=60)
    lines = r.stdout.splitlines()
    ims = {}
    for inst in (0, 2):
        part = [l for l in lines if len(l.split()) > 1 and l.split()[1] == '%02x' % inst]
        for k, im in render(part, PAL9[(inst, night)], exact=True).items():
            ims[k] = im
    texts = {}
    for l in lines:
        p = l.split()
        if len(p) > 4 and p[0].isdigit() and len(p[1]) == 2 and p[2] == '210':
            b = bytes(int(x, 16) for x in p[3:])
            h, enc, body = b[0] << 8 | b[1], b[2], b[3:]
            t = body.decode('utf-16-be' if enc == 0 else 'latin-1' if enc == 1 else 'utf-8', 'replace').split('\x00')[0]
            texts[(int(p[1], 16), h)] = t
    return ims, texts


def up(im, s):
    return im.resize((im.size[0] * s, im.size[1] * s), Image.NEAREST)


if __name__ == '__main__':
    o = draw(sys.argv[1])
    sc = 3
    W = sum(im.size[0] * sc + 10 for im in o.values()) + 10
    sheet = Image.new('RGB', (W, 158 * sc + 20), (30, 34, 40))
    x = 10
    for k in [(0, 'pic'), (2, 'pic')]:
        if k in o:
            sheet.paste(up(o[k], sc), (x, 10))
            x += o[k].size[0] * sc + 10
    sheet.save(sys.argv[2] if len(sys.argv) > 2 else 'hudsim.png')
