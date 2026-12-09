"""v1.8.02 (CPA_own): the time left and the route's first screen (hud.h routeScreen), the session's c07 before its first text, the
Get of the position, the BMW navigation's GPS (c17) and the speed camera warning's end by it (barGps), the compass without a route
(compassStep, src/hudcompass.h), Test: v1.8.02 (v1802test), and rghook's arrival time / NowPlaying lines; on
test_hud_6wb_path.py's fake cluster."""
import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p6', ROOT / 'tests' / 'test_hud_6wb_path.py')
p6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p6)
spec1 = importlib.util.spec_from_file_location('v1801', ROOT / 'tests' / 'test_hud_v1801.py')
v1801 = importlib.util.module_from_spec(spec1)
spec1.loader.exec_module(v1801)
pos_bytes, text_of = v1801.pos_bytes, v1801.text_of

EXTRA = r"""
    else if (!strcmp(cmd, "car6")) { g_car = kCar6wbHud; g_hostOf[1] = 0x0102; g_mirror = 1; use6wb("test"); }
    else if (!strcmp(cmd, "mark")) printf("MARK\n");
    else if (!strcmp(cmd, "pos") || !strcmp(cmd, "gps")) {  // pos / gps <hex bytes>: a 27b / c17 from 52/00 (200d) to the HMI
      unsigned char d[200]; unsigned n = 0; const char *q = line + 3;
      while (*q && n < sizeof d) { unsigned v; int k; if (sscanf(q, " %x%n", &v, &k) != 1) break; d[n++] = (unsigned char)v; q += k; }
      inject(0x52, 0, 0x200d, 0x2022, cmd[0] == 'p' ? 0x27b : 0xc17, 0xC, d, n);
    }
    else if (!strcmp(cmd, "addr")) { addrStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "utc")) g_fakeUtc = (unsigned)strtoul(line + 4, 0, 10);
    else if (!strcmp(cmd, "night")) g_night = (int)a;
    else if (!strcmp(cmd, "navdev")) g_navDev = 0x200d;
    else if (!strcmp(cmd, "listen")) g_listenOnly = a != 0;
    else if (!strcmp(cmd, "forget")) { memset(&g_pos, 0, sizeof g_pos); g_posSeq = 0; }
    else if (!strcmp(cmd, "ask")) { posAskStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "rs")) {  // the worker's reading of the route file and the route screen
      Guide g; bool got = readGuide(g); if (got) composeStreet(g);
      bool have = routeScreen(g, got, got && g.active);
      char dn[9], du[8]; splitDist(g, dn, du);
      printf("RS have %d type %u index %u road [%s] dist [%s] unit [%s]\n", have, g.type, g.index, g.road, dn, du);
      if (have) { drawManeuver(g, dn, du, 0); printf("SCENE\n"); }
    }
    else if (!strcmp(cmd, "hold")) { g_barMs = nowMs() ? nowMs() : 1; g_barSince = g_barMs; }
    else if (!strcmp(cmd, "unhold")) { g_barMs = 0; g_tailFrom = 0; }
    else if (!strcmp(cmd, "bargps")) printf("BARGPS %d\n", barGps(a != 0));
    else if (!strcmp(cmd, "state")) printf("STATE odo %u hdg %u spd %u fix %u live %d dir %d want %d lost %d\n", g_odoCm, g_gpsHdg, g_gpsSpd, g_gpsFix, gpsLive(), g_cmpDir, g_cmpWant, g_cmpLost);
    else if (!strcmp(cmd, "sttask")) { g_scKind = 6; g_scStep = 0; g_scAt = 1; scriptStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "scstep")) { u32 s0 = g_scStep, a0 = g_scAt; bool r = scriptStep(); if (g_scStep != s0 || (a0 && !g_scAt)) printf("SCENE\n"); printf("RUN %d\n", r); }
"""
F, STREET, DIST, UNIT, BUFA, BUFB, LA, LB = 0x17, 0x1A, 0x1B, 0x1C, 0x1F, 0x20, 0x23, 0x24
DOT = ' · '
NAMUM = '남음'


def c17(hdg10, kmh=30, fix=4):
    """a c17's bytes: position, fix byte 8, speed (cm/s) at 12-13, heading (bearing = 360 - v * 360 / 65536) at 14-15"""
    raw = round((3600 - hdg10) % 3600 * 65536 / 3600) & 0xffff
    spd = round(kmh / 3.6 * 100)
    b = bytes([0x5a, 0x96, 0x24, 0xf7, 0x19, 0xd7, 0xf1, 0x3b, fix, 0x13, 0x11, 0x10, spd >> 8, spd & 0xff, raw >> 8, raw & 0xff,
               0x00, 0x06, 0x07, 0xea, 0x0c, 0x09, 0x05, 0x10])
    return 'gps ' + ' '.join('%02x' % x for x in b)


def polys(calls, inst, h):
    """the AddPolygon calls of a terminal on a handle: their corners"""
    out = []
    for i, f, d in calls:
        if i == inst and f == 0x21D and d[0] << 8 | d[1] == h:
            k = d[5]
            out.append([(d[6 + 4 * j] << 8 | d[7 + 4 * j], d[8 + 4 * j] << 8 | d[9 + 4 * j]) for j in range(k)])
    return out


def fills(calls, inst, h):
    return [d[2] for i, f, d in calls if i == inst and f == 0x21B and d[0] << 8 | d[1] == h]


class HudV1802(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1802-')
        d = Path(cls.tmp.name)
        cls.dir = d
        cls.posfile = d / 'pos'
        cls.rg = d / 'routeguidance'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        (d / 'h.cpp').write_text(h.replace(anchor, EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]'))
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s"' % cls.rg,
                        '-DHUD_POS="%s"' % cls.posfile, '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.cpp')],
                       check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for f in (self.posfile, self.rg):
            if f.exists():
                f.unlink()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def scenes(self, *cmds):
        out = self.run_h('clock 20000', 'car6', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append([(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(cur)])
                cur = []
            elif not l.startswith('RUN'):
                cur.append(l)
        return parts, out

    @staticmethod
    def texts(calls, inst, h):
        return [text_of(d) for i, f, d in calls if f == 0x210 and i == inst and d[1] == h]

    def route(self, state=1, man=None, eta=0, dest='가나다수영장', rem='3.2', units=0, road='가나로'):
        t = ('@routeguidance\nroute_state:n:%u\nmaneuver_state:n:0\ndist_to_maneuver:n:450\ndist_to_maneuver_units:n:2\n'
             'dist_to_maneuver_string::450\ndistance_remaining:n:3200\ndistance_remaining_string::%s\ncurrent_road::\n'
             'destination::%s\nsource::\neta:n:%u\ndistance_remaining_units:n:%u\n') % (state, rem, dest, eta, units)
        if man is not None:
            t += ('maneuver_index:n:%u\nmaneuver_type:n:2\nmaneuver_exit_angle:n:90\nmaneuver_driving_side:n:0\nmaneuver_road::%s\n'
                  'maneuver_description::\nmaneuver_step_length:n:500\n') % (man, road)
        self.rg.write_text(t)

    # ---- the time left and the route's first screen ----
    def test_route_first_screen_before_a_turn(self):
        """route state 1 without a maneuver: the start marker's picture, "0:14 남음 · destination" (13 min 1 s rounded up), the
        remaining distance and its units in the distance and unit cells"""
        self.route(eta=1000000000 + 13 * 60 + 1)
        sc, out = self.scenes('utc 1000000000', 'rs')
        rs = [l for l in out if l.startswith('RS')][0]
        self.assertIn('have 1 type 11 index 65533', rs)
        self.assertIn('road [0:14 %s%s가나다수영장]' % (NAMUM, DOT), rs)
        self.assertIn('dist [3.2] unit [km]', rs)
        for inst in (0, 2):
            self.assertIn('0:14 %s%s가나다수영장' % (NAMUM, DOT), self.texts(sc[0], inst, STREET))
            self.assertIn('3.2', self.texts(sc[0], inst, DIST))
        self.assertIn("v1.8.02 the route's first screen (no turn yet)", '\n'.join(out))

    def test_route_first_screen_rounding(self):
        """59 s left: 0:01; past the arrival: 0:00; 1 h 5 min: 1:05; no arrival time: the destination alone"""
        for left, want in ((59, '0:01 '), (-30, '0:00 '), (65 * 60, '1:05 ')):
            self.route(eta=1000000000 + left)
            out = self.run_h('clock 20000', 'car6', 'utc 1000000000', 'rs')
            self.assertIn('road [%s%s' % (want, NAMUM), [l for l in out if l.startswith('RS')][0])
        self.route(eta=0)
        out = self.run_h('clock 20000', 'car6', 'utc 1000000000', 'rs')
        self.assertIn('road [가나다수영장]', [l for l in out if l.startswith('RS')][0])

    def test_turn_already_there_five_seconds(self):
        """a maneuver at the route's start: the first screen for 5 s, then the turn with "0:14 · road" """
        self.route(man=3, eta=1000000000 + 14 * 60)
        out = self.run_h('clock 20000', 'car6', 'utc 1000000000', 'rs', 'clock 24000', 'rs', 'clock 25100', 'rs')
        rs = [l for l in out if l.startswith('RS')]
        self.assertIn('type 11', rs[0])
        self.assertIn('type 11', rs[1])
        self.assertIn('type 2 index 3 road [0:14%s가나로]' % DOT, rs[2])
        self.assertIn('a turn already there: for 5 s', '\n'.join(out))

    def test_no_time_without_the_menu_6wb(self):
        """another car type (not the menu's 6WB): no first screen, the street as before"""
        self.route(man=3, eta=1000000000 + 14 * 60)
        out = self.run_h('clock 20000', 'utc 1000000000', 'rs')
        self.assertIn('road [가나로]', [l for l in out if l.startswith('RS')][0])

    # ---- the text shift fix, the Get ----
    def test_c07_before_the_first_text(self):
        """the session's first text to the HUD: a c07 first, once; not while the HUD yields to a warning"""
        out = self.run_h('clock 20000', 'car6', 'mark', 'street 가나로', 'street 다라로')
        calls = [(i, f) for _, i, f, d in p6.Hud6wbPath.calls(out[out.index('MARK'):])]
        self.assertEqual(calls[0], (2, 0xC07))
        self.assertEqual(calls.count((2, 0xC07)), 1)
        out = self.run_h('clock 20000', 'car6', 'hold', 'mark', 'street 가나로')
        self.assertFalse([1 for _, i, f, d in p6.Hud6wbPath.calls(out[out.index('MARK'):]) if f == 0xC07])

    def test_get_position(self):
        """no position: Get 52/00 27b 3 s after the start, again after 30 s; none once a position came; not by the menu"""
        sc, out = self.scenes('navdev', 'ask', 'clock 23100', 'ask', 'clock 40000', 'ask', 'clock 53200', 'ask',
                              'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로'), 'clock 90000', 'ask')
        self.assertEqual(len([l for l in out if 'Get 52/00 fkt 27b sent' in l]), 2)
        sc, out = self.scenes('navdev', 'listen 1', 'ask', 'clock 23100', 'ask')
        self.assertFalse([l for l in out if 'Get 52/00' in l])

    # ---- the GPS and the speed camera warning ----
    def test_gps_parse(self):
        """c17: heading, speed, fix; the metres summed between two c17s"""
        out = self.run_h('clock 20000', 'car6', c17(170, 36), 'clock 21000', c17(170, 36), 'clock 22000', c17(3020, 36, 2), 'state')
        st = [l for l in out if l.startswith('STATE')][0]
        self.assertIn('odo 2000 hdg 3020 spd 1000 fix 2 live 1', st)

    def test_warning_ends_after_100_m(self):
        """no bar value for 100 m by the GPS: over (gone on); standing still keeps it"""
        cmds = ['clock 20000', 'car6', c17(170, 0), 'hold', 'bargps 1']
        t = 20000
        for k in range(30):  # standing: no metres
            t += 1000
            cmds += ['clock %d' % t, c17(170, 0), 'bargps 0']
        for k in range(11):  # 10 m/s
            t += 1000
            cmds += ['clock %d' % t, c17(170, 36), 'bargps 0']
        r = [l for l in self.run_h(*cmds) if l.startswith('BARGPS') or 'warning over by the GPS' in l]
        self.assertTrue(all(l == 'BARGPS 0' for l in r[:40]), r)
        self.assertIn('BARGPS 4', r)
        self.assertRegex('\n'.join(r), r'\(gone on\): 10\d m')

    def test_warning_ends_on_turning_off(self):
        """heading 60 degrees away for 2 s, the road another, 15 m gone: over (turned off); a curve on the same road: not"""
        base = ['clock 20000', 'car6', 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로'), c17(170, 30), 'hold', 'bargps 1']
        turn = ['clock 21000', c17(1000, 30), 'bargps 0', 'clock 22000', c17(3020, 30), 'bargps 0', 'clock 23000', c17(3020, 30),
                'bargps 0', 'clock 24100', c17(3020, 30), 'bargps 0']
        r = [l for l in self.run_h(*base + turn) if l.startswith('BARGPS')]
        self.assertNotIn('BARGPS 5', r)  # the same road: a curve
        newroad = ['pos ' + pos_bytes('가나', '가나구', '가나다동', '다라로')]
        out = self.run_h(*base + newroad + turn)
        r = [l for l in out if l.startswith('BARGPS')]
        self.assertEqual([x for x in r if x != 'BARGPS 0'][0], 'BARGPS 5')  # the worker ends the hold at the first
        self.assertIn('(turned off)', '\n'.join(out))
        self.assertIn('road "가나로" then, "다라로" now', '\n'.join(out))
        # no road at the bar, none after: not another road
        base0 = ['clock 20000', 'car6', 'pos ' + pos_bytes('가나', '가나구', '가나다동'), c17(170, 30), 'hold', 'bargps 1']
        r = [l for l in self.run_h(*base0 + turn) if l.startswith('BARGPS')]
        self.assertNotIn('BARGPS 5', r)

    def test_warning_without_gps(self):
        """no c17: -1 (the old rules: CarPlay's distance, the wait after a new maneuver)"""
        r = [l for l in self.run_h('clock 20000', 'car6', 'hold', 'bargps 1', 'clock 30000', 'bargps 0') if l.startswith('BARGPS')]
        self.assertEqual(r, ['BARGPS -1', 'BARGPS -1'])

    # ---- the compass ----
    def test_compass_drawn_without_route(self):
        """the screen without a route: the card in the picture buffer not shown on both terminals (its box's x), the tape in a
        lane cell on both (the HUD's at y 73..89), the driving time in the distance cell; the pieces of hudcompass.h exactly"""
        sc, out = self.scenes('pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로'), c17(0, 30), 'addr')
        s = sc[0]
        src = (ROOT / 'src' / 'hudcompass.h').read_text()
        for inst, cell, ox in ((0, 0, 31), (2, 2, 24)):
            card = polys(s, inst, BUFA) or polys(s, inst, BUFB)
            self.assertTrue(card)
            xs = [x for p in card for x, y in p]
            self.assertTrue(min(xs) >= ox and max(xs) < ox + (158 if inst == 0 else 72), (min(xs), max(xs)))
        tape0 = polys(s, 0, LA) + polys(s, 0, LB)
        tape2 = polys(s, 2, LA) + polys(s, 2, LB)
        self.assertTrue(tape0 and tape2)
        self.assertTrue(all(73 <= y <= 89 for p in tape2 for x, y in p))
        self.assertTrue(all(len(p) <= 96 for p in tape0 + tape2))
        self.assertEqual(set(fills(s, 0, LA) + fills(s, 0, LB)), {2, 3, 4, 8})  # N, the pointer, the ticks, the letters
        self.assertIn('0:00', self.texts(s, 0, DIST))
        self.assertIn('v1.8.02 compass: heading 0.0', '\n'.join(out))

    def test_compass_heading_rules(self):
        """a new direction past the sector's edge + 3 degrees, at 5 km/h or more; slower or nearer: kept; GPS lost: grey (colour 3
        only, no pointer), kept where it was"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        out = self.run_h('clock 20000', 'car6', pos, c17(0, 30), 'addr', 'clock 21000', c17(130, 30), 'addr', 'state',
                         'clock 22000', c17(150, 30), 'addr', 'state', 'clock 23000', c17(450, 3), 'addr', 'state',
                         'clock 24000', c17(450, 30), 'addr', 'state')
        st = [l for l in out if l.startswith('STATE')]
        self.assertIn('dir 0 want 0', st[0])   # 13 degrees: inside 11.25 + 3
        self.assertIn('dir 1 want 1', st[1])   # 15 degrees: past it
        self.assertIn('dir 1 want 1', st[2])   # 3 km/h: kept
        self.assertIn('dir 2 want 2', st[3])
        sc, out = self.scenes(pos, c17(900, 30), 'addr', 'clock 21000', c17(900, 30, 2), 'addr', 'clock 22000', c17(1800, 30, 2), 'addr')
        self.assertEqual(set(fills(sc[1], 0, BUFA) + fills(sc[1], 0, BUFB)), {3})
        self.assertIn('GPS lost', '\n'.join(out))
        self.assertEqual(sc[2], [])  # lost: kept where it was, nothing drawn again
        # the pointer left out: fewer pieces than with it
        self.assertLess(len(polys(sc[1], 0, BUFA) + polys(sc[1], 0, BUFB)), len(polys(sc[0], 0, BUFA) + polys(sc[0], 0, BUFB)))

    def test_compass_night_hud(self):
        """the HUD at night: the N in colour 6 (the cluster's stays 8); a day / night change draws it again"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, _ = self.scenes(pos, c17(0, 30), 'addr', 'night 1', 'clock 21000', c17(0, 30), 'addr')
        self.assertIn(8, fills(sc[0], 2, BUFA) + fills(sc[0], 2, BUFB))
        hud = fills(sc[1], 2, BUFA) + fills(sc[1], 2, BUFB)
        self.assertIn(6, hud)
        self.assertNotIn(8, hud)
        self.assertIn(8, fills(sc[1], 0, BUFA) + fills(sc[1], 0, BUFB))

    def test_compass_during_warning(self):
        """during a speed camera warning only the cluster's compass; after it all again on both"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, _ = self.scenes(pos, c17(0, 30), 'addr', 'hold', 'clock 21000', c17(900, 30), 'addr', 'unhold', 'clock 22000',
                            c17(900, 30), 'addr')
        self.assertTrue(polys(sc[1], 0, BUFA) + polys(sc[1], 0, BUFB))
        self.assertFalse([1 for i, f, d in sc[1] if i == 2])
        self.assertTrue(polys(sc[2], 2, BUFA) + polys(sc[2], 2, BUFB))  # after it: both again
        self.assertTrue(polys(sc[2], 2, LA) + polys(sc[2], 2, LB))

    def test_compass_header(self):
        """hudcompass.h: 4 cells x 16 headings, every piece 3..96 corners within its cell"""
        src = (ROOT / 'src' / 'hudcompass.h').read_text()
        pts = [int(x) for x in re.search(r'const short kPts\[\] = \{(.*?)\};', src, re.S).group(1).replace(',', ' ').split()]
        pcs = [tuple(int(v) for v in m) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+)\}', re.search(r'const Piece kPiece\[\] = \{(.*?)\n\};', src, re.S).group(1))]
        dirs = re.findall(r'\{(\d+), (\d+)\}', re.search(r'const Dir kDir\[kCells\]\[kDirs\] = \{(.*?)\n\};', src, re.S).group(1))
        self.assertEqual(len(dirs), 64)
        size = [(158, 158), (283, 40), (72, 72), (184, 17)]
        for c in range(4):
            for k in range(16):
                at, n = (int(v) for v in dirs[c * 16 + k])
                self.assertGreater(n, 0)
                for col, flag, cn, cat in pcs[at:at + n]:
                    self.assertTrue(3 <= cn <= 96)
                    self.assertIn(col, (2, 3, 4, 8))
                    for j in range(cn):
                        x, y = pts[2 * (cat + j)], pts[2 * (cat + j) + 1]
                        self.assertTrue(0 <= x < size[c][0] and 0 <= y < size[c][1], (c, k, x, y))
            self.assertTrue(any(f == 1 for col, f, cn, cat in pcs[int(dirs[c * 16][0]):int(dirs[c * 16][0]) + int(dirs[c * 16][1])]) or c == 3)

    # ---- Test: v1.8.02 ----
    def test_v1802_test(self):
        """26 numbered steps: the colon and its fall-backs, the notes (🎵 as a UTF-16 pair), the compass alone and joined (every
        joined polygon 96 corners or fewer, fewer polygons than alone), all 16 headings twice; then cleared"""
        src = (ROOT / 'src' / 'hud.h').read_text()
        body = re.search(r'const StScene kSt\[\] = \{(.*?)\n\};', src, re.S).group(1)
        labels = [int(x) for x in re.findall(r'^\s*\{(\d+), \d', body, re.M)]
        self.assertEqual(labels, list(range(1, 27)))
        cmds, t = [c17(450, 30), 'sttask'], 20000
        for k in range(len(labels)):
            t += 7000
            cmds += ['clock %d' % t, 'scstep']
        sc, out = self.scenes(*cmds)
        text = '\n'.join(out)
        self.assertIn('v1.8.02 test: over', text)
        self.assertIn('0:14', self.texts(sc[0], 2, DIST))
        self.assertIn('0h12', self.texts(sc[8], 0, DIST))
        self.assertIn('m', self.texts(sc[8], 0, UNIT))
        self.assertIn('♪♫♬♩▶►▷•', self.texts(sc[9], 2, STREET))
        self.assertIn('🎵 가나다라 · 마바사', self.texts(sc[14], 0, STREET))
        self.assertIn('가나다라 · 마바사', self.texts(sc[19], 0, STREET))
        alone = polys(sc[20], 0, BUFA) + polys(sc[20], 0, BUFB)
        joined = polys(sc[21], 0, BUFA) + polys(sc[21], 0, BUFB)
        self.assertLess(len(joined), len(alone))
        self.assertTrue(all(len(p) <= 96 for k in (21, 22, 23, 25) for p in polys(sc[k], 0, BUFA) + polys(sc[k], 0, BUFB) +
                            polys(sc[k], 2, BUFA) + polys(sc[k], 2, BUFB) + polys(sc[k], 0, LA) + polys(sc[k], 0, LB)))
        self.assertEqual(set(fills(sc[23], 0, BUFA) + fills(sc[23], 0, BUFB)), {3})  # GPS lost
        self.assertEqual(len([l for l in out if re.search(r'step 25: heading \d+, alone', l)]), 16)
        self.assertEqual(len([l for l in out if re.search(r'step 26: heading \d+, joined', l)]), 16)
        self.assertIn('16 headings joined', text)
        # a joined polygon draws its pieces: corners of the joined ones are those of the pieces alone
        self.assertEqual({c for p in joined for c in p}, {c for p in alone for c in p})


class RghookV1802(unittest.TestCase):
    def test_source(self):
        """the arrival time and the remaining distance's units in the route file; NowPlaying (5001) whole, 18-byte ones not"""
        src = (ROOT / 'src' / 'rghook.c').read_text()
        self.assertIn('"eta:n:%u\\ndistance_remaining_units:n:%u\\n", st.eta, st.rem_units', src)
        self.assertIn("mid == 0x5001 && dir[0] == 'i' && ml != 18", src)
        self.assertIn('np_lines < 2000', src)


if __name__ == '__main__':
    unittest.main()
