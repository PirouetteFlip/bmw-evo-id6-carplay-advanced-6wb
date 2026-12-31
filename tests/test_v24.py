"""v2.4: the extended bitmap (hudbgx.h) on cells of 184 x 89 (two parts and the number in cell 39) and of 286 x 115 (one picture), its
fall-back to the standard bitmap, the three choices (extended by default, hud_bitmap_basic, hud_polygon), green from 150 m, hidden during
a camera warning, the HUD's own distance, unit and bar out of its way; the road sign cells hidden before a street text (issue #16); the
song's mark by the car's font; CarPlay Home (cphome.h) and the menu's side of it."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import hud_screen
import test_hud_v1916_bitmap as B

ROOT = Path(__file__).resolve().parents[1]
GREEN, WHITE, GREY = (70, 230, 140), (250, 250, 250), (95, 95, 95)
EIGHT = '0/1000/-90;0/1000/-90;0/1000/0;1/1000/0;1/1000/0;2/90/0,90;2/90/90;0/1000/90'
A = '    else if (!strcmp(cmd, "dtext"))'
HARNESS = B.HARNESS.replace('#include "src/hud.h"', '#define HUD_CPHOME HUD_SWITCHES "cphome"\n#include "src/hud.h"').replace(A, r'''
    else if (!strcmp(cmd, "touch") || !strcmp(cmd, "rmf")) {  // a switch file made or removed
      char p[300]; snprintf(p, sizeof p, HUD_SWITCHES "%s", line + (cmd[0] == 't' ? 6 : 4));
      if (cmd[0] == 't') { FILE *f = fopen(p, "w"); fputs("1", f); fclose(f); } else remove(p);
    }
    else if (!strcmp(cmd, "bar")) { static Guide g; g.active = true; g.arrived = false; g.dist = (unsigned)atoi(line + 4); routeBar(g); }
    else if (!strcmp(cmd, "onscreen")) g_onScreen = a != 0;
    else if (!strcmp(cmd, "street")) setText(hStreet, line + 7);
    else if (!strcmp(cmd, "navdrew")) g_navMs = g_fakeMs;
    else if (!strcmp(cmd, "roman")) textRefused(g_fakeMs);
    else if (!strcmp(cmd, "hangul")) printf("HANGUL %d\n", hangulCar() ? 1 : 0);
    else if (!strcmp(cmd, "cpdev")) g_cpDev = (unsigned short)a;
    else if (!strcmp(cmd, "cpstep")) cpHomeStep();
    else if (!strcmp(cmd, "cprun")) { g_cpWant = 1; g_cpBusy = 1; g_cpOn = a ? 1 : -1; cpHomeThread(0); }  // (its times: test_carplay_home.py)
''' + A, 1)


class V24Ext(B.HudV1916Guide):
    @classmethod
    def setUpClass(cls):
        keep = B.HARNESS
        B.HARNESS = HARNESS
        try:
            super().setUpClass()
        finally:
            B.HARNESS = keep

    def run_x(self, cmds, route=None, big=False, **k):
        Path('/dev/shmem/carplaymenu-odo').unlink(missing_ok=True)   # the drive's metres of the run before
        return self.run_g(('bigcells 1\n' if big else '') + 'noecho\nfull\nbgon\n' + cmds, route=route or dict(ms=2, dist=300), ext=True, **k)

    def screen(self, out, big=False):
        return hud_screen.Screen(*((0, 0, 286, 115) if big else ())).feed(out)

    def shot(self, cmds, route=None, big=False, **k):
        return self.screen(self.run_x(cmds, route, big, **k), big).picture()

    def same(self, a, b):
        self.assertEqual(a.size, b.size)
        self.assertEqual(a.tobytes(), b.tobytes())

    def to_hud(self, out, fkt, handle):
        return [l for l in self.sent(out) if l.split()[1:4] == ['82', '02', fkt] and l.split()[4:6] == ['00', handle]]

    # ---- 184 x 89 cells
    def test_small_two_parts_and_the_number(self):
        out = self.run_x('bgroute')
        self.assertIn('v2.4 extended bitmap: 250 x 89 in cells 45 and 44, the distance\'s number in cell 39', out)
        s = self.screen(out)
        self.assertEqual([z[:5] for z in s.sizes], [(0x2d, -66, 0, 184, 89), (0x2c, 118, 0, 66, 89), (0x27, 74, 37, 108, 31)])
        self.assertTrue(all(s.on[c] for c in (0x2c, 0x2d, 0x27)))  # (cell 40: test_hud_gear.py)
        im = s.picture()
        self.assertGreater(self.count(im, (0, 0, 62, 62), WHITE), 300)             # the arrow
        self.assertGreater(self.count(im, (74, 10, 182, 41), WHITE), 300)          # 300 m
        self.assertGreater(self.count(im, (74, 50, 138, 56), WHITE), 300)          # the bar: 300 of 500 m
        self.assertGreater(self.count(im, (140, 50, 182, 56), GREY, 10), 200)
        self.assertGreater(self.count(im, (196, 0, 250, 42), (215, 215, 215), 30), 100)  # the turn after
        self.assertGreater(self.count(im, (150, 62, 210, 89), GREEN), 30)          # the recommended lane

    def test_no_picture_past_the_cells_size(self):
        """the HUD refreshes only a cell's own size from a picture's corner"""
        for r in (dict(ms=0, dist=1000), dict(ms=2, dist=300, lanes=EIGHT), dict(ms=2, dist=88, lanes='')):
            for c, x, y, w, h, n in self.screen(self.run_x('bgroute', r)).sizes:
                lim = (250, 31) if c == 0x27 else (184, 89)
                self.assertTrue(w <= lim[0] and h <= lim[1], (c, w, h))

    def test_only_the_number_when_the_metres_change(self):
        out = self.run_x('bgroute\nclock 101000\ndist 290\nbgroute\nclock 102000\ndist 270\nbgroute')
        s = self.screen(out)
        self.assertEqual([z[0] for z in s.sizes], [0x2d, 0x2c, 0x27, 0x27, 0x27])  # the bar's step (300 m) stays
        self.assertFalse(self.to_hud(out, '220', '27')[1:])                          # in place, not emptied
        self.same(s.picture(), self.shot('dist 270\nbgroute'))

    def test_the_bar_step_sends_one_part(self):
        s = self.screen(self.run_x('bgroute\nclock 101000\ndist 240\nbgroute'))
        self.assertEqual([z[0] for z in s.sizes], [0x2d, 0x2c, 0x27, 0x27, 0x2d])
        self.same(s.picture(), self.shot('dist 240\nbgroute'))

    def test_nothing_left_of_the_picture_before(self):
        """the number's row moves when the bar comes (45 -> 41): its old place is emptied"""
        s = self.screen(self.run_x('dist 1000\nbgroute\nclock 101000\ndist 480\nbgroute\nclock 102000\ndist 90\nbgroute'))
        self.same(s.picture(), self.shot('dist 90\nbgroute'))

    def test_nothing_again_when_nothing_changed(self):
        p = self.pics(self.run_x('bgroute\nclock 101000\nbgroute'))
        self.assertEqual([x[1] for x in p], ['1', '0'])

    def test_green_from_150(self):
        for big in (False, True):
            box = (0, 0, 74, 74) if big else (0, 0, 62, 62)
            far, near = self.shot('dist 151\nbgroute', big=big), self.shot('dist 150\nbgroute', big=big)
            self.assertEqual(self.count(far, box, GREEN), 0)
            self.assertGreater(self.count(near, box, GREEN), 300)

    def test_green_from_150_in_the_standard_bitmap(self):
        for d, st, g in ((151, 3, False), (150, 0, True), (150, 2, True)):
            im = self.image(self.pics(self.run_g('bgon\nbgroute', route=dict(ms=st, dist=d)))[0])
            self.assertEqual(self.count(im, (31, 0, 91, 60), GREEN) > 300, g, (d, st))

    def test_number_in_the_picture_without_cell_39(self):
        whole = self.shot('bgroute')
        for v in (1, 2):  # refused / another size
            out = self.run_g('noecho\nnonum %d\nfull\nbgon\nbgroute\nbgroute' % v, route=dict(ms=2, dist=300), ext=True)
            s = self.screen(out)
            self.assertFalse(s.on[0x27])
            im = s.picture()
            for box in ((0, 0, 62, 62), (74, 10, 182, 41), (196, 0, 250, 42)):
                self.assertEqual(self.count(im, box, WHITE), self.count(whole, box, WHITE))

    def test_refused_goes_back_to_the_standard_one(self):
        out = self.run_g('noecho\nrefusebig\nfull\nbgon\nbgroute\nbgroute', route=dict(ms=2, dist=300), ext=True)
        # the left part is 184 wide and is taken; the right one (66) is refused
        self.assertIn('a picture was refused: the standard bitmap for this connection', out)
        s = self.screen(out)
        self.assertEqual(s.sizes[-1][1:5], (0, 0, 184, 89))
        self.assertEqual([s.on[c] for c in (0x2c, 0x2d, 0x27)].count(True), 1)
        self.assertIn('BGON 1', out)

    def test_camera_warning_hides_all_three(self):
        out = self.run_x('bgroute\nhold 1\nbgroute\nbgroute')
        self.assertFalse(any(self.screen(out).on.values()))
        n = len(self.screen(out).sizes)
        self.assertEqual(n, 3)                                                       # nothing sent meanwhile
        out = self.run_x('bgroute\nhold 1\nbgroute\nhold 0\nbgroute')
        self.same(self.screen(out).picture(), self.shot('bgroute'))                  # and drawn again after it

    def test_without_a_route(self):
        for big in (False, True):
            im = self.shot('gps 1c2 4\nodo 2af8\nbgoff 1 1', big=big)
            w, h = im.size
            self.assertGreater(self.count(im, (w // 2, 0, w, 60), WHITE), 300)       # the drive's time and distance
            self.assertGreater(self.count(im, (0, h - 24, w, h), (255, 25, 25)), 20)  # N
            self.assertGreater(self.count(im, (0, 0, w // 2, h - 30), WHITE), 300)   # the heading arrow

    def test_route_then_none_leaves_nothing(self):
        out = self.run_x('gps 1c2 4\nodo 2af8\nbgroute\nclock 103000\nbgoff 1 1')
        s = self.screen(out)
        self.assertFalse(s.on[0x27])
        self.same(s.picture(), self.shot('clock 103000\ngps 1c2 4\nodo 2af8\nbgoff 1 1'))

    # ---- 286 x 115
    def test_large_one_picture(self):
        out = self.run_x('bgroute\nclock 101000\ndist 280\nbgroute', big=True)
        s = self.screen(out, True)
        self.assertEqual([z[:5] for z in s.sizes], [(0x2c, 0, 0, 286, 115), (0x2d, 0, 0, 286, 115)])
        self.assertEqual([s.on[c] for c in (0x2c, 0x2d, 0x27)], [False, True, False])

    def test_large_refused_scaled_then(self):
        out = self.run_x('bgroute\nbgroute', big=True)
        self.assertNotIn('refused', out)
        out = self.run_g('noecho\nbigcells 1\nrefusebig\nfull\nbgon\nbgroute\nbgroute\nbgroute', route=dict(ms=2, dist=300), ext=True)
        self.assertIn('a picture was refused: the standard bitmap for this connection', out)
        self.assertEqual(self.screen(out, True).sizes[-1][3:5], (184, 89))

    # ---- what the HUD shows of its own
    def test_the_huds_distance_unit_and_bar(self):
        out = self.run_x('onscreen 1\nbgroute\ndtext\nbar 300')
        texts = ' '.join(' '.join(l.split()[4:]) for l in self.sent(out) if l.split()[1:4] == ['82', '02', '210'])
        self.assertNotIn('33 30 30', texts)
        self.assertIn('00 1b 01 00', texts)
        self.assertFalse([l for l in self.to_hud(out, '204', '35') if l.split()[6] == '01'])
        self.assertFalse(self.to_hud(out, '227', '35') + self.to_hud(out, '229', '35'))
        self.assertTrue([l for l in self.sent(out) if l.split()[1:6] == ['82', '00', '227', '00', '35']])  # the cluster's stays
        out = self.run_g('bgon\nonscreen 1\nbgroute\nbar 300', route=dict(ms=2, dist=300))
        self.assertTrue(self.to_hud(out, '227', '35'))                              # as before with the standard bitmap

    def test_bar_hidden_when_it_comes_on_not_in_a_warning(self):
        self.assertFalse(self.to_hud(self.run_x('hold 1\nbgon'), '204', '35'))
        self.assertTrue(self.to_hud(self.run_x('hold 1\nbgon\nhold 0\nbgon'), '204', '35'))

    # ---- the choice
    def test_three_choices(self):
        self.assertIn('BGON 0', self.run_g('bgon', bitmap=False, route={}, ext=True))
        self.assertIn('BGON 1', self.run_g('bgon', route={}))
        self.assertNotIn('v2.4 extended bitmap:', self.run_g('bgon\nbgroute', route={}))
        self.assertIn('v2.4 extended bitmap:', self.run_x('bgroute'))

    def test_changed_while_driving(self):
        out = self.run_x('bgroute\ntouch hud_bitmap_basic\nbgon\nclock 102000\nbgroute')
        s = self.screen(out)
        self.assertEqual([s.on[c] for c in (0x2c, 0x2d, 0x27)].count(True), 1)
        self.assertEqual(s.sizes[-1][1:5], (0, 0, 184, 89))
        out = self.run_x('bgroute\ntouch hud_bitmap_basic\nbgon\nclock 102000\nbgroute\nrmf hud_bitmap_basic\nbgon\nclock 104000\nbgroute')
        self.same(self.screen(out).picture(), self.shot('bgroute'))
        out = self.run_x('bgroute\ntouch hud_polygon\nbgon')
        self.assertIn('BGON 0', out)
        self.assertFalse(any(self.screen(out).on.values()))

    # ---- issue #16
    def test_road_sign_cells_hidden_before_the_street(self):
        out = self.run_g('street Rue du Moulin\nstreet Main St\nnavdrew\nstreet Main St', route={}, ext=True)
        lines = self.sent(out)
        for inst in ('00', '02'):
            seq = [' '.join(l.split()[3:7]) for l in lines if l.split()[2] == inst and (l.split()[4:6] in (['00', '18'], ['00', '19'], ['00', '1a']))]
            kinds = ['s' if q.startswith('204') else 't' for q in seq]
            self.assertEqual(''.join(kinds), 'sstt' + 'sst', (inst, seq))
            self.assertTrue(all(q.endswith(' 00') for q in seq if q.startswith('204')))

    def test_street_empty_sends_nothing_more(self):
        out = self.run_g('street ', route={}, ext=True)
        self.assertFalse([l for l in self.sent(out) if l.split()[3] == '204' and l.split()[4:6] == ['00', '18']])

    # ---- the song's mark
    def test_mark_by_the_font(self):
        self.assertIn('HANGUL 0', self.run_g('street Main St\nclock 110000\nhangul', route={}))
        self.assertIn('HANGUL 1', self.run_g('street 강남대로\nclock 110000\nhangul', route={}))
        self.assertTrue((self.dir / 'hud_hangul').exists())                        # kept for the next connections
        self.assertIn('HANGUL 0', self.run_g('street 강남대로\nclock 101000\nroman\nclock 110000\nhangul', route={}))
        out = self.run_g('street \xbb Song - Band\nstreet \xabRue\xbb', route={})
        t = [' '.join(l.split()[4:]) for l in self.sent(out) if l.split()[1:4] == ['82', '00', '210']]
        self.assertTrue(t[-2].startswith('00 1a 01 bb 20 53'), t)                   # the mark itself
        self.assertTrue(t[-1].startswith('00 1a 01 22 52'), t)                      # a street's quotes as before

    # ---- CarPlay Home
    def test_carplay_home(self):
        out = self.run_g('cpdev 170\ncprun 1', route={})
        got = [l.split() for l in out.splitlines() if ' 24 70 ' in l]
        self.assertEqual([(g[3], ' '.join(g[4:])) for g in got],
                         [('ccf', '01 6d 61 70 73 3a 00'), ('cd3', '00 00 01 00 00 00 00 00'), ('cd3', '00 00 00 00 00 00 00 00'),
                          ('cd3', '00 00 00 00 00 01 00 00'), ('cd3', '00 00 00 00 00 00 00 00')])   # v2.9: and the tilt to the left
        self.assertIn('v3.0 CarPlay Home', out)
        self.assertNotIn(' 24 70 ', self.run_g('cprun 1', route={}))                 # no 24/70: nothing sent

    def test_carplay_home_left_over_is_dropped(self):
        self.run_g('cpdev 170\ntouch cphome\ncpstep', route={})
        self.assertFalse((self.dir / 'cphome').exists())

    def test_menu_side(self):
        s = (ROOT / 'src' / 'cpm.cpp').read_text()
        h = (ROOT / 'src' / 'cphome.h').read_text()
        self.assertEqual(re.search(r'kCpHomeFile = "([^"]+)"', s).group(1), re.search(r'#define HUD_CPHOME "([^"]+)"', h).group(1))
        for x in ('CarPlayMenu.xml', 'CarPlayMenu-hud.xml'):
            t = (ROOT / 'plugin' / x).read_text()
            for k in ('action="734"', 'action="736"', '<raAction id="702"', 'imageId="56002"'):
                self.assertIn(k, t, x)


# the base classes' own tests run in their files
for _n in dir(V24Ext):
    if _n.startswith('test_') and _n not in V24Ext.__dict__:
        setattr(V24Ext, _n, None)


if __name__ == '__main__':
    unittest.main()
