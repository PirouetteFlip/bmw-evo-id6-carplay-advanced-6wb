"""1.5.4 (ghackt/Carplay-advanced-installer issue #44: BMW F31 320d, NBT Evo retrofit with a G30 screen, 6WA cluster with a windscreen
HUD, Korea): the next turn before the street (the 6WB HUD in the issue's photo: "↱ 2.0km 별내역/상하"), long street names fitted, and
larger lane arrows.
  * librghook (src/rghook.c publish): next_maneuver_* for the maneuver after the one shown, once the iPhone sent it (after the
    start marker skip too), last in the record; not for a start marker or one not sent yet;
  * hud.h: readGuide reads it; composeStreet (switches hud_next, hud_next "ascii", hud_street_max, hud_street_ruler) builds the street
    line; nextArrow per maneuver type; fitStreetCp's stages; setText sends the arrow as UTF-16 on a 6WA and a 6WB;
  * hudshapes.h: the lane strip unchanged (CPA_own v1.5 leaves upstream's hud_lanes_large out: our own lanes on a 6WB);
  * the menu (CPA_own v1.5): Setup > Show the next turn, Shorten long street names (hud_street_fit), in both menus."""
import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    from test_rghook_lanes import HARNESS as RG_HARNESS, ROOT, tlv
    from test_rghook_reroute import maneuver, update
except ImportError:
    from tests.test_rghook_lanes import HARNESS as RG_HARNESS, ROOT, tlv
    from tests.test_rghook_reroute import maneuver, update

HUD_HARNESS = r'''
#include <cstdio>
#include <cstdlib>
#include <cstring>
extern "C" {
int open(const char *, int, ...);
long read(int, void *, unsigned long);
long write(int, const void *, unsigned long);
int close(int);
int unlink(const char *);
int usleep(unsigned) { return 0; }
}
#include "src/hud.h"
using namespace hud;
static unsigned g_id;
static void sCtor(void *, void *, void *, int, unsigned, unsigned, unsigned id, const void *, const void *, int) { g_id = id; }
static void sWrite(void *, const void *pv, unsigned n) {
  const unsigned char *p = (const unsigned char *)pv;
  if (g_id != kReqProcessMessage || n < 36) return;
  unsigned short fkt = p[22] | p[23] << 8;
  unsigned dn = p[32] | p[33] << 8 | p[34] << 16 | (unsigned)p[35] << 24;
  printf("CALL %03x", fkt);
  for (unsigned i = 0; i < dn && 36 + i < n; i++) printf(" %02x", p[36 + i]);
  printf("\n");
}
static int sSend(void *, int) { return 0; }
static void sDtor(void *) {}
static void logLine(const char *m) { printf("# %s\n", m); }
static void bounds(const Shape &s, unsigned from, unsigned to, const char *what) {
  int x0 = 9999, y0 = 9999, x1 = -9999, y1 = -9999;
  for (unsigned i = from; i < to; i++)
    for (unsigned j = 0; j < s.k[i]; j++) {
      Pt q = s.p[i][j];
      if (q.x < x0) x0 = q.x;
      if (q.x > x1) x1 = q.x;
      if (q.y < y0) y0 = q.y;
      if (q.y > y1) y1 = q.y;
    }
  printf("%s %d %d %d %d\n", what, x0, y0, x1, y1);
}
int main() {
  g_log = logLine;
  S.streamCtor = sCtor; S.streamWrite = sWrite; S.streamSend = sSend; S.streamDtor = sDtor;
  static char cli[0x400];
  g_cli = cli; g_attached = 1; g_registered = 1; g_client = 7; g_self = 0x205b; g_host = 0x0101; g_hostOf[0] = 0x0101;
  char line[512];
  while (fgets(line, sizeof line, stdin)) {
    line[strcspn(line, "\n")] = 0;
    char cmd[16] = "";
    sscanf(line, "%15s", cmd);
    if (!strcmp(cmd, "switches")) readStreetSwitches();
    else if (!strcmp(cmd, "6wb")) g_6wb = true;
    else if (!strcmp(cmd, "arrow")) {  // arrow <type> <angle> <lht> <ascii>
      unsigned t; int a, l, as;
      sscanf(line + 6, "%u %d %d %d", &t, &a, &l, &as);
      printf("ARROW %x\n", nextArrow(t, a, l != 0, as != 0));
    } else if (!strcmp(cmd, "guide")) {  // the routeguidance file -> the street line
      static Guide g;
      bool ok = readGuide(g);
      composeStreet(g);
      printf("GUIDE %d NEXT %d %u %d %u %u [%s] ROAD [%s]\n", ok, g.hasNext, g.nType, g.nAngle, g.nSide, g.nStep, g.nStr, g.road);
    } else if (!strcmp(cmd, "send")) {  // the street line as setText sends it
      static Guide g;
      readGuide(g);
      composeStreet(g);
      setText(hStreet, g.road);
    } else if (!strcmp(cmd, "fit")) {  // fit <budget> <text>
      unsigned b = (unsigned)atoi(line + 4);
      const char *t = strchr(line + 4, ' ');
      u32 cp[64], n = utf8Dec(t ? t + 1 : "", cp, 64);
      fitStreetCp(cp, n, b);
      char o[200];
      utf8Enc(cp, n, o, sizeof o);
      printf("FIT %u [%s]\n", cpsWidth(cp, n), o);
    } else if (!strcmp(cmd, "lanes")) {  // lanes <n>: the strip of n straight lanes under a right turn
      int n = atoi(line + 6);
      Lane L[8];
      memset(L, 0, sizeof L);
      for (int i = 0; i < n; i++) { L[i].status = 1; L[i].hl = 1000; L[i].na = 1; L[i].ang[0] = i == n - 1 ? 90 : 0; }
      static Shape a, b;
      a = shapeOf(2, 0, 0);
      shrinkPicture(a);
      unsigned n0 = a.n;
      b = shapeOf(2, 0, 0);
      addLanes(b, L, (u32)n);
      bounds(b, 0, n0, "PICTURE");
      bounds(b, n0, b.n, "LANES");
    }
    fflush(stdout);
  }
}
'''


class RgHookNext(unittest.TestCase):
    """librghook publishes the maneuver after the one shown"""
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang'):
            raise unittest.SkipTest('clang not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='rghook-44-')
        d = Path(cls.tmp.name)
        (d / 'h.c').write_text(RG_HARNESS)
        cls.exe = d / 'h'
        subprocess.run(['clang', '-w', '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.c')], check=True)
        cls.cfg = d / 'cfg'
        cls.cfg.mkdir()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_msgs(self, *msgs):
        pps = Path(self.tmp.name) / 'routeguidance'
        if pps.exists():
            pps.unlink()
        args = [str(self.exe)]
        for mid, payload in msgs:
            args += ['%x' % mid, payload.hex()]
        subprocess.run(args, check=True, env=dict(os.environ, RGHOOK_PPS=str(pps), RGHOOK_CFG=str(self.cfg)))
        text = pps.read_text(errors='replace').split('\0')[0]
        return text, dict(l.split(':', 2)[0::2] for l in text.splitlines() if l.count(':') >= 2)

    def test_next_maneuver_published(self):
        text, out = self.run_msgs((0x5202, maneuver(1, 1, 300)), (0x5202, maneuver(2, 2, 2000, b'Byeollae')),
                                  (0x5201, update([1, 2], 120, b'120 m')))
        self.assertEqual(out['maneuver_index'], '1')
        self.assertEqual((out['next_maneuver_index'], out['next_maneuver_type'], out['next_maneuver_step_length']), ('2', '2', '2000'))
        self.assertEqual(out['next_maneuver_step_string'], '2.0 km')
        self.assertEqual(out['next_maneuver_driving_side'], '0')
        self.assertEqual(text.splitlines()[-1], 'next_maneuver_step_string::2.0 km')  # last in the record
        _, out = self.run_msgs((0x5202, maneuver(1, 1, 300)), (0x5202, maneuver(2, 2, 450)), (0x5201, update([1, 2], 120, b'120 m')))
        self.assertEqual(out['next_maneuver_step_string'], '450 m')

    def test_after_the_start_marker_skip(self):
        _, out = self.run_msgs((0x5202, maneuver(0, 11, 0)), (0x5202, maneuver(1, 1, 160)), (0x5202, maneuver(2, 2, 900)),
                               (0x5201, update([0, 1], 0, b'0 m')))
        self.assertEqual(out['maneuver_index'], '1')       # the start marker skipped (cur_view)
        self.assertEqual(out['next_maneuver_index'], '2')  # the one after the shown one
        self.assertEqual(out['next_maneuver_step_string'], '900 m')

    def test_not_sent_or_a_start_marker(self):
        _, out = self.run_msgs((0x5202, maneuver(1, 1, 300)), (0x5201, update([1, 2], 120, b'120 m')))
        self.assertNotIn('next_maneuver_index', out)
        _, out = self.run_msgs((0x5202, maneuver(1, 1, 300)), (0x5202, maneuver(2, 11, 0)), (0x5201, update([1, 2], 120, b'120 m')))
        self.assertNotIn('next_maneuver_index', out)
        _, out = self.run_msgs((0x5202, maneuver(1, 1, 300)), (0x5202, maneuver(2, 2, 0)), (0x5201, update([1, 2], 120, b'120 m')))
        self.assertEqual((out['next_maneuver_type'], out['next_maneuver_step_string']), ('2', ''))  # no step length: no distance


class HudIssue44(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-44-')
        cls.dir = Path(cls.tmp.name)
        (cls.dir / 'h.cpp').write_text(HUD_HARNESS)
        cls.exe = cls.dir / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % cls.dir,
                        '-DHUD_PPS="%s/routeguidance"' % cls.dir, '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe),
                        str(cls.dir / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for f in ('hud_next', 'hud_street_max', 'hud_street_fit', 'hud_street_ruler', 'hud_lanes_large', 'routeguidance'):
            (self.dir / f).unlink(missing_ok=True)

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input=('\n'.join(cmds) + '\n').encode('utf-8'), capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.decode('utf-8').splitlines()

    def route(self, road='서하남IC', next_type=2, step=2000, step_s='2.0 km', angle=0, side=0, current='', desc=''):
        lines = ['@routeguidance', 'route_state:n:1', 'dist_to_maneuver:n:90', 'dist_to_maneuver_string::90 m', 'current_road::' + current,
                 'maneuver_index:n:4', 'maneuver_type:n:1', 'maneuver_road::' + road, 'maneuver_description::' + desc]
        if next_type is not None:
            lines += ['next_maneuver_index:n:5', 'next_maneuver_type:n:%d' % next_type, 'next_maneuver_exit_angle:n:%d' % angle,
                      'next_maneuver_driving_side:n:%d' % side, 'next_maneuver_step_length:n:%d' % step,
                      'next_maneuver_step_string::' + step_s]
        (self.dir / 'routeguidance').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    def road(self, *cmds):
        out = self.run_h('switches', *cmds)
        return [l.split(' ROAD [', 1)[1][:-1] for l in out if l.startswith('GUIDE ')]

    # ---- the next turn ----
    def test_next_turn_before_the_street(self):
        self.route()
        self.assertEqual(self.road('guide'), ['서하남IC'])  # off: as before
        (self.dir / 'hud_next').write_text('1\n')  # the menu writes "1"; v1.5.02: the plain arrows by default
        self.assertEqual(self.road('guide'), ['→ 2.0km 서하남IC'])
        self.route(next_type=1, step=450, step_s='450 m')
        self.assertEqual(self.road('guide'), ['← 450m 서하남IC'])
        self.route(next_type=1, step=0, step_s='')
        self.assertEqual(self.road('guide'), ['← 서하남IC'])  # no step length: the arrow alone
        self.route(road='', next_type=2)
        self.assertEqual(self.road('guide'), ['→ 2.0km'])   # no street: the prefix alone
        self.route(next_type=None)
        self.assertEqual(self.road('guide'), ['서하남IC'])  # no next maneuver sent
        self.route(next_type=12)
        self.assertEqual(self.road('guide'), ['서하남IC'])  # an arrival next: nothing in front

    def test_next_turn_parsed(self):
        self.route(next_type=28, angle=-90, side=1, step=1234, step_s='1.2 km')
        out = self.run_h('guide')
        self.assertIn('GUIDE 1 NEXT 1 28 -90 1 1234 [1.2 km]', out[-1])

    def test_ascii_arrows(self):
        (self.dir / 'hud_next').write_text('ascii\n')
        self.route(next_type=2)
        self.assertEqual(self.road('guide'), ['> 2.0km 서하남IC'])
        out = self.run_h('switches')
        self.assertTrue(any('as < > ^ U (switch hud_next ascii)' in l for l in out), out)

    def test_basic_arrows(self):
        # CPA_own v1.5 car test (2026-12-01): the 6WB showed '?' for the bent arrows; "basic" uses the plain ones
        (self.dir / 'hud_next').write_text('basic\n')
        for t, want in ((2, '\u2192'), (1, '\u2190'), (50, '\u2197'), (49, '\u2196'), (0, '\u2191'), (4, 'U')):
            self.route(next_type=t)
            self.assertEqual(self.road('guide'), [want + ' 2.0km 서하남IC'], t)
        out = self.run_h('switches')
        self.assertTrue(any('plain arrows U+2190-2197 and U (switch hud_next;' in l for l in out), out)

    def test_unicode_arrows(self):
        # v1.5.02: the bent arrows only with "unicode" (the default "1" and "basic" are the plain ones)
        (self.dir / 'hud_next').write_text('unicode\n')
        for t, want in ((2, '\u21b1'), (1, '\u21b0'), (4, '\u21b6')):
            self.route(next_type=t)
            self.assertEqual(self.road('guide'), [want + ' 2.0km 서하남IC'], t)
        out = self.run_h('switches')
        self.assertTrue(any('as the bent arrows (switch hud_next unicode)' in l for l in out), out)

    def test_arrows_per_type(self):
        cases = [  # type, angle, left-hand traffic -> arrow
            (1, 0, 0, 0x21B0), (20, 0, 0, 0x21B0), (47, 0, 0, 0x21B0), (2, 0, 0, 0x21B1), (21, 0, 0, 0x21B1), (48, 0, 0, 0x21B1),
            (49, 0, 0, 0x2196), (13, 0, 0, 0x2196), (22, 0, 0, 0x2196), (52, 0, 0, 0x2196),
            (50, 0, 0, 0x2197), (14, 0, 0, 0x2197), (23, 0, 0, 0x2197), (53, 0, 0, 0x2197),
            (0, 0, 0, 0x2191), (3, 0, 0, 0x2191), (5, 0, 0, 0x2191), (51, 0, 0, 0x2191),
            (4, 0, 0, 0x21B6), (4, 0, 1, 0x21B7), (19, 0, 0, 0x21B6), (26, 0, 1, 0x21B7),
            (8, -40, 0, 0x2196), (8, 40, 0, 0x2197), (8, 0, 0, 0x2197), (8, 0, 1, 0x2196), (9, 0, 0, 0x2191), (9, -30, 0, 0x2196),
            (28, 0, 0, 0x2191), (29, -90, 0, 0x21B0), (30, 90, 0, 0x21B1), (31, 175, 0, 0x21B6), (6, 15, 0, 0x2191),
            (10, 0, 0, 0), (11, 0, 0, 0), (12, 0, 0, 0), (15, 0, 0, 0), (24, 0, 0, 0), (27, 0, 0, 0),
        ]
        out = self.run_h(*['arrow %d %d %d 0' % c[:3] for c in cases])
        self.assertEqual([int(l.split()[1], 16) for l in out if l.startswith('ARROW')], [c[3] for c in cases])
        out = self.run_h('arrow 1 0 0 1', 'arrow 50 0 0 1', 'arrow 3 0 0 1', 'arrow 4 0 0 1', 'arrow 12 0 0 1')
        self.assertEqual([l.split()[1] for l in out if l.startswith('ARROW')], ['3c', '3e', '5e', '55', '0'])

    def test_arrow_goes_as_utf16_on_6wa_and_6wb(self):
        (self.dir / 'hud_next').write_text('unicode\n')
        self.route(road='Main St')
        for extra in ([], ['6wb']):
            out = self.run_h('switches', *extra, 'send')
            calls = [l.split()[2:] for l in out if l.startswith('CALL 210')]
            self.assertEqual(len(calls), 1, out)
            d = bytes(int(x, 16) for x in calls[0])
            self.assertEqual(d[2], 0)  # coding 00: UTF-16BE (a 6WB too: the arrow is not ISO-8859-15)
            self.assertEqual(d[3:].decode('utf-16-be').rstrip('\0'), '↱ 2.0km Main St')

    # ---- the street fitted ----
    def fit(self, budget, text):
        out = self.run_h('fit %d %s' % (budget, text))
        (l,) = [l for l in out if l.startswith('FIT ')]
        w, rest = l[4:].split(' ', 1)
        return int(w), rest[1:-1]

    def test_fit_stages(self):
        self.assertEqual(self.fit(20, 'Main Street'), (11, 'Main Street'))                     # fits: as it is
        self.assertEqual(self.fit(14, 'Olympic-daero (Jamsil)'), (13, 'Olympic-daero'))       # 1: brackets first
        self.assertEqual(self.fit(16, '별내역/상하/구리'), (16, '별내역/상하/구리'))                # 6 + 1 + 4 + 1 + 4: fits
        self.assertEqual(self.fit(12, '별내역/상하/구리'), (11, '별내역/상하'))                   # 2: list items (Hangul counts 2)
        self.assertEqual(self.fit(10, '별내역/상하/구리'), (6, '별내역'))
        self.assertEqual(self.fit(12, 'Seoul Ring Expressway'), (10, 'Seoul Ring'))           # 3: trailing words
        self.assertEqual(self.fit(12, '서울외곽순환고속도로'), (12, '서울외곽순환'))              # 4: cut (one word)
        self.assertEqual(self.fit(9, '서울외곽순환고속도로'), (8, '서울외곽'))
        self.assertEqual(self.fit(8, '(Jamsil)'), (8, '(Jamsil)'))                             # all in brackets: kept
        self.assertEqual(self.fit(6, 'A  B   (x) C'), (5, 'A B C'))

    def test_street_max_keeps_the_prefix(self):
        (self.dir / 'hud_next').write_text('unicode\n')
        (self.dir / 'hud_street_max').write_text('18\n')
        self.route(road='서울외곽순환고속도로 판교방면')
        # prefix "↱ 2.0km " = 2 + 1 + 5 + 1 = 9; the street gets 9: "서울외곽" (8)
        self.assertEqual(self.road('guide'), ['↱ 2.0km 서울외곽'])
        (self.dir / 'hud_next').unlink()
        self.assertEqual(self.road('guide'), ['서울외곽순환고속도'])  # 18 alone: 9 syllables
        self.route(road='Main St')
        self.assertEqual(self.road('guide'), ['Main St'])            # short: untouched

    def test_street_max_range_and_ruler(self):
        (self.dir / 'hud_street_max').write_text('3\n')
        out = self.run_h('switches')
        self.assertTrue(any('hud_street_max 3: 6..64 only, ignored' in l for l in out), out)
        self.route(road='서울외곽순환고속도로')
        self.assertEqual(self.road('guide'), ['서울외곽순환고속도로'])
        (self.dir / 'hud_street_ruler').write_text('')
        (self.dir / 'hud_next').write_text('1\n')
        self.assertEqual(self.road('guide'), ['1234567890123456789012345678901'])  # the ruler alone, no prefix

    # ---- lanes (CPA_own v1.5: upstream's large lane arrows left out) ----
    def lanes(self, n, large=False):
        if large:
            (self.dir / 'hud_lanes_large').write_text('1\n')
        out = self.run_h('switches', 'lanes %d' % n)
        res = {}
        for l in out:
            p = l.split()
            if p and p[0] in ('PICTURE', 'LANES'):
                res[p[0]] = [int(x) for x in p[1:]]
        return res, out

    def test_normal_strip_unchanged(self):
        r, _ = self.lanes(3)
        self.assertLessEqual(r['PICTURE'][3], 83)
        self.assertGreaterEqual(r['LANES'][1], 84)

    def test_large_lane_arrows_left_out(self):
        normal, _ = self.lanes(3)
        large, out = self.lanes(3, large=True)
        self.assertEqual(normal, large)  # hud_lanes_large changes nothing
        self.assertFalse(any('large lane arrows' in l for l in out), out)

    def test_street_fit_switch(self):  # CPA_own v1.5: Setup > Shorten long street names
        (self.dir / 'hud_street_fit').write_text('1\n')
        out = self.run_h('switches')
        self.assertTrue(any('fitted to 24 half-width characters (switch hud_street_fit' in l for l in out), out)
        (self.dir / 'hud_street_max').write_text('18\n')
        out = self.run_h('switches')
        self.assertTrue(any('fitted to 18 half-width characters (switch hud_street_max)' in l for l in out), out)
        self.assertFalse(any('switch hud_street_fit' in l for l in out), out)

    # ---- wiring ----
    def test_worker_composes_the_street(self):
        hud = (ROOT / 'src' / 'hud.h').read_text()
        w = hud[hud.index('void *worker(void *) {'):]
        self.assertLess(w.index('bool got = g_enabled && readGuide(g);'), w.index('composeStreet(g);'))
        self.assertLess(w.index('composeStreet(g);'), w.index('bool have = got && g.active;'))
        self.assertIn('readStreetSwitches();', hud[hud.index('void chooseBox() {'):])

    def test_menu_rows(self):  # CPA_own v1.5: in the Setup page (159), in both menus
        for f in ('CarPlayMenu.xml', 'CarPlayMenu-hud.xml'):
            t = (ROOT / 'plugin' / f).read_text()
            app = ET.fromstring(t[t.index('<pluginApps'):]).find('pluginApp')
            rows = [(c.tag, c.get('action'), c.get('model')) for c in app.find("hmiStates/hmiState[@id='159']/components")]
            self.assertIn(('checkbox', '167', '168'), rows, f)
            self.assertIn(('checkbox', '171', '172'), rows, f)
            tid = {m.get('id'): m.get('textId') for m in app.find('models') if m.get('textId')}
            self.assertEqual((tid['169'], tid['173']), ('38', '39'), f)
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        self.assertIn('{ "hud_next", 167, 168, "Show the next turn", false }', cpm)
        self.assertIn('{ "hud_street_fit", 171, 172, "Shorten long street names", false }', cpm)
        self.assertNotIn('hud_lanes_large', cpm[cpm.index('Option g_options[OPT_N]'):][:2000])
        self.assertIn('i == OPT_NEXT || i == OPT_FIT', cpm[cpm.index('inline bool inHudMenu(int i) {'):][:200])

    def test_next_turn_not_during_a_camera_warning(self):  # CPA_own v1.5
        hud = (ROOT / 'src' / 'hud.h').read_text()
        c = hud[hud.index('void composeStreet(Guide &g) {'):]
        self.assertIn('if (g_nextOn && g.hasNext && !held())', c[:600])

if __name__ == '__main__':
    unittest.main()
