"""v2.6: the colour bitmap of a BMW 6WA cluster with a HUD (hudwa.h): on only while cells 0x13 / 0x14 answer their size (the guidance goes
to the HUD), the picture's place, format and size, swapped cells, the original arrow and texts empty under it, the original arrows without
a HUD, with the HUD switched off on the road, with pictures refused and with the menu's choice; a camera warning; nothing new on a 6WB."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image

import test_hud_v1916_bitmap as B

GREEN, WHITE, GREY = (70, 230, 140), (250, 250, 250), (95, 95, 95)
EIGHT = '0/1000/-90;0/1000/-90;0/1000/0;1/1000/0;1/1000/0;2/90/0,90;2/90/90;0/1000/90'
A = '    else if (!strcmp(cmd, "dtext"))'
M = '  bool silent = (g_model == 5'
HARNESS = B.HARNESS.replace('i < dn && i < 16 &&', 'i < dn && (i < 16 || g_full) &&', 1).replace('static int g_model = 1;', 'static int g_model = 1, g_waOnHud = 1, g_waRefuse, g_waNoT1, g_waNoWhole, g_waMute, g_waNoLanes;', 1).replace(M, r'''
  if (g_model == 8) {  // v2.6: a 6WA: one terminal, the size question with two bytes only, 0 x 0 while the guidance is not on the HUD
    if (fkt == 0xC04) {
      if (g_waMute) return;
      if (dn != 2) {
        const unsigned char e[3] = { d[0], d[1], 0x05 };
        inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
        return;
      }
      unsigned w = 0, ht = 0;
      if (h == 0x13 || h == 0x14) w = g_waOnHud ? 250 : 0, ht = g_waOnHud ? 116 : 0;
      if (h == 5 || h == 6) w = g_waOnHud ? 126 : 176, ht = g_waOnHud ? 77 : 126;
      if (h == 9 || h == 10) w = g_waNoLanes ? 0 : 184, ht = g_waNoLanes ? 0 : 17;
      const unsigned char a[6] = { d[0], d[1], (unsigned char)(w >> 8), (unsigned char)w, (unsigned char)(ht >> 8), (unsigned char)ht };
      inject(0, 0x82, inst, dst, g_self, fkt, 0xD, a, 6);
      return;
    }
    if (fkt == 0xC05 && (g_waRefuse || (g_waNoT1 && tx == 1) || (g_waNoWhole && dn > 448))) {
      const unsigned char e[3] = { d[0], d[1], 0x0c };
      inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
      return;
    }
    inject(0, 0x82, inst, dst, g_self, fkt, 0xD, d, dn < 8 ? dn : 8);
    return;
  }
''' + M, 1).replace(A, r'''
    else if (!strcmp(cmd, "touch") || !strcmp(cmd, "rmf")) {
      char p[300]; snprintf(p, sizeof p, HUD_SWITCHES "%s", line + (cmd[0] == 't' ? 6 : 4));
      if (cmd[0] == 't') { FILE *f = fopen(p, "w"); fputs("1", f); fclose(f); } else remove(p);
    }
    else if (!strcmp(cmd, "onhud")) g_waOnHud = (int)a;
    else if (!strcmp(cmd, "refuse")) g_waRefuse = (int)a;
    else if (!strcmp(cmd, "not1")) g_waNoT1 = 1;
    else if (!strcmp(cmd, "nowhole")) g_waNoWhole = 1;
    else if (!strcmp(cmd, "mute")) g_waMute = (int)a;
    else if (!strcmp(cmd, "nolanes")) g_waNoLanes = 1;
    else if (!strcmp(cmd, "newlanes")) {  // other lanes in the route file
      static char f[4096]; FILE *h = fopen(HUD_PPS, "r"); size_t k = fread(f, 1, sizeof f - 1, h); fclose(h); f[k] = 0;
      char *q = strstr(f, "lanes::"), *e = strchr(q, '\n');
      h = fopen(HUD_PPS, "w"); fwrite(f, 1, q + 7 - f, h); fputs(strlen(line) > 9 ? line + 9 : "", h); fputs(e, h); fclose(h);
    }
    else if (!strcmp(cmd, "heldlanes")) { static Guide g; if (waPoly() && g_onScreen && readGuide(g)) { g.active = true; waLanesHeld(g); } }
    else if (!strcmp(cmd, "adds")) g_fakeMs += (unsigned)atoi(line + 5) * 1000;
    else if (!strcmp(cmd, "check")) { optRead(); bgCheck(); g_fakeMs += 10; bgCheck(); printf("WA %d ON %d SHOWN %d\n", g_bgWa ? 1 : 0, g_bgOn ? 1 : 0, g_shown ? 1 : 0); }
    else if (!strcmp(cmd, "held")) { bool r = waitAll(a != 0); printf("WAIT %d\n", r ? 1 : 0); }
    else if (!strcmp(cmd, "man")) { static Guide g; readGuide(g); g.active = true; drawManeuver(g, "300", "m"); }
    else if (!strcmp(cmd, "left")) { drawClear(); waLeft(); }
    else if (!strcmp(cmd, "navpic")) {  // the BMW navigation swaps its picture in: the answer to it
      const unsigned char d[4] = { 0, (unsigned char)b, 0, (unsigned char)a };
      inject(0, 0x82, 0, 0x0101, 0x200d, 0x20E, 0xD, d, 4);
    }
    else if (!strcmp(cmd, "nav")) { g_navMs = g_fakeMs; bgHide(false); g_bgDirty = true; }
    else if (!strcmp(cmd, "addrstep")) { g_optAddr = g_optCompass = true; addrStep(0); }
''' + A, 1)


def rle16(b):
    """the C05 format 0x83 as a 6WA reads it -> an RGB picture; every row must end where a run ends. v2.7: after the first word (width and
    height) each 32-bit word's last byte first"""
    assert len(b) % 4 == 0
    b = b[:4] + b''.join(b[i:i + 4][::-1] for i in range(4, len(b), 4))
    w, h, p, out = b[0] << 8 | b[1], b[2] << 8 | b[3], 4, []
    for _ in range(h):
        row = []
        while len(row) < w:
            c = b[p]
            n = (c & 0x7f) + 1
            p += 1
            if c & 0x80:
                row += [b[p] << 8 | b[p + 1]] * n
                p += 2
            else:
                row += [b[p + 2 * i] << 8 | b[p + 2 * i + 1] for i in range(n)]
                p += 2 * n
        assert len(row) == w, 'a run over a row\'s end'
        out += [row[i ^ 1] for i in range(w)]
    assert 0 <= len(b) - p < 4 and len(b) % 4 == 0 and all(v & 0x8000 or (v == 0 and i >= 77 * w) for i, v in enumerate(out))  # v3.0: the gear's rows are clear
    im = Image.new('RGB', (w, h))
    im.putdata([((v >> 10 & 31) << 3, (v >> 5 & 31) << 3, (v & 31) << 3) for v in out])
    return im


class V26Wa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        keep = B.HARNESS
        B.HARNESS = HARNESS
        try:
            B.HudV1915Bitmap.setUpClass.__func__(cls)
        finally:
            B.HARNESS = keep

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_w(self, cmds, route=None, car='6wa', reg='101 0', model=8, files=()):
        Path('/dev/shmem/carplaymenu-odo').unlink(missing_ok=True)
        for f in self.dir.glob('hud_*'):
            f.unlink()
        (self.dir / 'hud_car').write_text(car)
        for f in files:  # there before the terminals are chosen
            (self.dir / f).write_text('1')
        d = dict(ms=2, dist=300, type=2, lanes='0/1000/-90;1/1000/0;2/90/0,90')
        d.update(route or {})
        (self.dir / 'routeguidance').write_text(B.ROUTE % d)
        return subprocess.run([str(self.exe)], input='model %d\nnoecho\nfull\nswitches\nregistry %s\ndetect\nclock 100000\n%s\n' % (
            model, reg, cmds), capture_output=True, text=True, timeout=300).stdout

    @staticmethod
    def pics(out):
        """[(cell, x, y, picture)] of the C05 calls"""
        got, cur = [], b''
        for l in out.splitlines():
            if l.startswith('C05F '):
                b = bytes.fromhex(l[5:])
                assert b[6] == 0x83 and b[9] == 0 and len(b) <= 57344
                cur = (b'' if b[7] == 1 else cur) + b[10:]
                if b[7] == b[8]:
                    got.append((b[0] << 8 | b[1], b[2] << 8 | b[3], b[4] << 8 | b[5], rle16(cur)))
        return got

    @staticmethod
    def calls(out, fkt, cell=None):
        L = [l.split() for l in out.splitlines() if l[:1].isdigit()]
        return [l[4:] for l in L if l[3] == fkt and (cell is None or int(l[4] + l[5], 16) == cell)]

    @staticmethod
    def count(im, box, near, tol=24):
        return sum(all(abs(a - b) <= tol for a, b in zip(im.getpixel((x, y)), near)) for y in range(box[1], box[3]) for x in range(box[0], box[2]))

    def shot(self, cmds, route=None):
        return self.pics(self.run_w('check\n' + cmds, route))[-1][3]

    def test_on_when_the_hud_has_it(self):
        out = self.run_w('check\nbgroute')
        self.assertIn('WA 1 ON 1', out)
        self.assertIn('v2.6 6WA bitmap: cells 0x13/0x14 are 250 x 116 / 250 x 116: the guidance goes to the HUD', out)
        (cell, x, y, im), = self.pics(out)
        self.assertEqual((cell, x, y, im.size), (0x13, 0, 22, (248, 77)))      # rows 22..98: over the dark strip at 99
        self.assertGreater(self.count(im, (0, 3, 62, 48), WHITE), 300)          # the turn
        self.assertGreater(self.count(im, (74, 3, 180, 34), WHITE), 200)        # 300 m
        self.assertGreater(self.count(im, (74, 38, 134, 44), WHITE), 250)       # the bar, 300 of 500 m
        self.assertGreater(self.count(im, (140, 38, 175, 44), GREY), 150)
        self.assertGreater(self.count(im, (100, 50, 230, 77), GREEN), 30)       # the recommended lane
        for c in (0x10, 0x13):
            self.assertEqual(self.calls(out, '204', c)[-1][2], '01')
        self.assertEqual(self.calls(out, '20e')[-1], ['00', '14', '00', '13'])

    def test_the_question_has_two_bytes(self):
        for c in self.calls(self.run_w('check'), 'c04', 0x13):
            self.assertEqual(len(c), 2)

    def test_original_arrow_and_texts_empty_under_it(self):
        out = self.run_w('check\nbgroute\nman')
        for c in (5, 6):                                                         # hidden: an emptied cell covers the picture
            self.assertEqual(self.calls(out, '204', c)[-1][2], '00')
        self.assertFalse(self.calls(out, '21d'))                                 # no polygon
        for c in (3, 4):
            self.assertEqual({tuple(t[2:]) for t in self.calls(out, '210', c)}, {('00', '00', '00')})
        self.assertEqual(self.calls(out, '204', 0x16)[-1][2], '00')
        self.assertTrue([t for t in self.calls(out, '210', 2) if len(t) > 5])    # the street line is the cluster's own text

    def test_cells_in_turn(self):
        out = self.run_w('check\nbgroute\nadds 2\ndist 200\nbgroute\nadds 2\ndist 140\nbgroute\nadds 2\nbgroute')
        self.assertEqual([p[0] for p in self.pics(out)], [0x13, 0x14, 0x13])     # and nothing again when nothing changed
        self.assertEqual([c for c in self.calls(out, '20e')][-2:], [['00', '13', '00', '14'], ['00', '14', '00', '13']])
        ims = [p[3] for p in self.pics(out)]
        self.assertEqual(self.count(ims[1], (0, 0, 62, 48), GREEN), 0)
        self.assertGreater(self.count(ims[2], (0, 0, 62, 48), GREEN), 300)       # green from 150 m

    def test_a_picture_a_second_for_the_distance(self):
        out = self.run_w('check\nbgroute\ndist 290\nbgroute\ndist 280\nbgroute\nadds 1\nbgroute')
        self.assertEqual(len(self.pics(out)), 2)

    def test_no_hud(self):
        out = self.run_w('onhud 0\ncheck\nbgroute\nman')
        self.assertIn('WA 0 ON 0', out)
        self.assertIn('no picture there (no HUD, or it is off)', out)
        self.assertFalse(self.pics(out))
        self.assertTrue(self.calls(out, '21d'))                                  # the original arrow
        self.assertTrue([t for t in self.calls(out, '210', 3) if len(t) > 5])    # and its distance

    def test_hud_switched_off_on_the_road_and_on_again(self):
        out = self.run_w('check\nbgroute\nman\nonhud 0\nadds 4\ncheck\nman')
        self.assertIn('v2.6 6WA bitmap off: the guidance no longer goes to the HUD: the original arrows', out)
        self.assertEqual(self.calls(out, '204', 0x10)[-1][2], '00')
        self.assertEqual(self.calls(out, '204', 0x13)[-1][2], '00')
        self.assertTrue(self.calls(out, '21d'))
        self.assertEqual(sorted(self.calls(out, '204', c)[-1][2] for c in (5, 6)), ['00', '01'])
        self.assertIn('picture buffer 176 x 126 holds the 6WA box', out)         # its cell measured again
        self.assertIn('WA 0 ON 0 SHOWN 0', out)                                  # the worker draws the whole picture again
        out = self.run_w('onhud 0\ncheck\nman\nonhud 1\nadds 4\ncheck\nbgroute')
        self.assertEqual(len(self.pics(out)), 1)

    def test_no_answer(self):
        self.assertIn('WA 0', self.run_w('mute 1\ncheck'))
        out = self.run_w('check\nmute 1' + '\nadds 4\ncheck' * 6)
        self.assertIn('the size question is not answered any more', out)

    def test_refused(self):
        out = self.run_w('check\nrefuse 1' + '\nbgroute\nadds 11' * 3 + '\ncheck\nman')
        self.assertIn('v2.6 6WA bitmap off: 3 pictures in a row not taken: the original arrows', out)
        self.assertTrue(self.calls(out, '21d'))
        self.assertFalse([c for c in self.calls(out, '204', 0x13) if c[2] == '01'])

    @staticmethod
    def sizes(out):
        """[(bytes of the call, its number, of how many)] of the C05 calls"""
        return [(len(b), b[7], b[8]) for b in (bytes.fromhex(l[5:]) for l in out.splitlines() if l.startswith('C05F '))]

    def test_a_picture_in_one_call(self):
        out = self.run_w('check\nbgroute')
        got = self.sizes(out)
        self.assertTrue(got)
        self.assertEqual({(k, n) for _, k, n in got}, {(1, 1)})
        self.assertGreater(max(s for s, _, _ in got), 448)
        self.assertNotIn('not taken', out)

    def test_a_hud_that_refuses_a_whole_picture(self):
        out = self.run_w('nowhole\ncheck\nbgroute\nadds 2\nbgroute')
        self.assertEqual(out.count('v3.0 6WA bitmap: not taken in one call'), 1)
        self.assertNotIn('not taken as type 1', out)
        got = self.sizes(out)
        self.assertEqual(len([s for s in got if s[0] > 448]), 1)  # tried once, then pieces only
        self.assertGreaterEqual(len(self.pics(out)), 2)
        self.assertTrue([c for c in self.calls(out, '204', 0x13) + self.calls(out, '204', 0x14) if c[2] == '01'])

    def test_a_hud_that_refuses_type_1(self):
        out = self.run_w('not1\ncheck\nbgroute')
        self.assertIn('v3.0 6WA bitmap: not taken as type 1', out)
        self.assertEqual(len(self.pics(out)) >= 1, True)
        self.assertTrue([c for c in self.calls(out, '204', 0x13) + self.calls(out, '204', 0x14) if c[2] == '01'])

    def test_show_on_the_hud_off_draws_nothing(self):
        out = self.run_w('man\ncheck\nman\nbgroute', files=['hud_side_off'])
        self.assertFalse(self.pics(out))
        self.assertFalse(self.calls(out, '21d'))
        self.assertFalse([c for c in self.calls(out, '204') if c[2] == '01'])

    def test_show_on_the_hud_off_with_the_guidance_on_the_cluster(self):
        out = self.run_w('onhud 0\ncheck\nman', files=['hud_side_off'])
        self.assertTrue(self.calls(out, '21d'))

    def test_show_on_the_hud_off_and_the_hud_switched_on_on_the_road(self):
        out = self.run_w('onhud 0\ncheck\nman\nonhud 1\nadds 4\ncheck\nman', files=['hud_side_off'])
        before, after = out.split('the guidance goes to the HUD', 1)
        self.assertTrue(self.calls(before, '21d'))  # drawn while the guidance was on the cluster
        self.assertEqual(self.calls(after, '204', 0x13)[-1][2], '00')  # cleared as it left
        self.assertFalse(self.calls(after, '21d'))  # and nothing drawn on the HUD

    def test_the_menus_choice(self):
        out = self.run_w('touch hud_6wa_arrows\ncheck\nman')
        self.assertIn('WA 0', out)
        self.assertFalse(self.pics(out))
        out = self.run_w('check\nbgroute\ntouch hud_6wa_arrows\ncheck\nman\nrmf hud_6wa_arrows\ncheck\nbgroute')
        self.assertIn('the original arrows chosen', out)
        self.assertTrue(self.calls(out, '21d'))
        self.assertEqual(len(self.pics(out)), 2)

    def test_the_6wb_choices_do_not_matter(self):
        for f in ('hud_polygon', 'hud_bitmap_basic'):
            self.assertIn('WA 1', self.run_w('touch %s\ncheck' % f))

    def test_camera_warning(self):
        out = self.run_w('check\nbgroute\nhold 1\ncheck\nheld 1\nheld 1')
        self.assertIn('WAIT 1', out)
        self.assertEqual(self.calls(out, '204', 0x13)[-1][2], '01')  # v3.0: no visibility call in a warning, the cell emptied
        self.assertEqual(self.calls(out, '204', 0x10)[-1][2], '01')
        self.assertEqual(self.calls(out, '204', 0x16)[-1][2], '01')              # the bar is the warning's
        out = self.run_w('check\nbgroute\nhold 1\ncheck\nheld 1\nhold 0\ncheck\nbgroute')
        self.assertEqual(len(self.pics(out)), 2)
        self.assertEqual(self.calls(out, '204', 0x10)[-1][2], '01')
        self.assertEqual(self.calls(out, '204', 0x16)[-1][2], '00')

    def last_vis(self, out):
        return {c: self.calls(out, '204', c)[-1][2] for c in (5, 6, 0x10, 0x13, 0x16)}

    def test_the_bmw_navigations_cells_given_back(self):
        out = self.run_w('check\nbgroute\nman\nnav\ncheck')                      # its guidance starts
        self.assertEqual(self.last_vis(out), {5: '00', 6: '01', 0x10: '00', 0x13: '00', 0x16: '01'})
        out = self.run_w('check\nbgroute\nman\nnavpic 5 6\nnav')                   # it swapped its picture into 5 meanwhile
        self.assertEqual((self.last_vis(out)[5], self.last_vis(out)[6]), ('01', '00'))
        out = self.run_w('check\nbgroute\nman\nclear')                            # a route's end
        self.assertEqual((self.last_vis(out)[5], self.last_vis(out)[6], self.last_vis(out)[0x10]), ('00', '01', '00'))

    def test_clear_after_a_finished_session(self):
        out = self.run_w('left')                                                   # another process, which knows nothing of the picture
        self.assertEqual(self.last_vis(out), {5: '00', 6: '01', 0x10: '00', 0x13: '00', 0x16: '01'})
        self.assertFalse(self.calls(self.run_w('left', car='6wb_hud', reg='101 101', model=9), '204', 0x13))

    def test_without_a_route(self):
        im = self.shot('gps 1c2 4\nodo 2af8\nbgoff 1 1')
        self.assertGreater(self.count(im, (126, 0, 248, 46), WHITE), 300)        # the drive's time and distance
        self.assertGreater(self.count(im, (30, 0, 100, 52), WHITE), 300)         # the heading arrow
        self.assertGreater(self.count(im, (20, 52, 226, 77), (255, 25, 25)), 20)  # N
        for box in ((0, 53, 25, 77), (222, 53, 248, 77)):                        # beside the cluster's own "km/h"
            self.assertEqual(self.count(im, box, (0, 0, 0), 0), (box[2] - box[0]) * 24)

    def test_position_screen_has_no_polygons(self):
        out = self.run_w('gps 1c2 4\ncheck\nbgoff 1 1\naddrstep')
        self.assertFalse(self.calls(out, '21d'))
        self.assertTrue(self.calls(self.run_w('onhud 0\ngps 1c2 4\ncheck\naddrstep'), '21d'))   # the original compass without a HUD

    def test_arrival(self):
        out = self.run_w('check\nbgroute\nodo 2af8\nadds 600\nbgarrive\nbgoff 0 0\nadds 31\nbgoff 0 0')
        self.assertEqual(len(self.pics(out)), 2)
        im = self.pics(out)[-1][3]
        self.assertGreater(self.count(im, (84, 0, 248, 77), WHITE), 400)         # the trip's time and distance
        self.assertEqual(self.calls(out, '204', 0x10)[-1][2], '00')              # over after its time

    def test_every_picture_stays_inside(self):
        """any maneuver with any lanes, near and far: the right column clear of the divider, nothing in the first rows (the street line)"""
        for t in list(range(0, 28)) + [28, 33, 46] + list(range(47, 54)):
            for lanes, ms, dist in (('', 2, 480), (EIGHT, 3, 90), ('1/1000/0', 0, 25400)):
                im = self.shot('bgroute', dict(type=t, lanes=lanes, ms=ms, dist=dist))
                self.assertEqual(im.size, (248, 77))
                self.assertEqual(self.count(im, (178, 0, 181, 48), (0, 0, 0), 8), 3 * 48, (t, lanes, dist))
                self.assertEqual(self.count(im, (0, 0, 180, 2), (0, 0, 0), 0), 360, (t, lanes, dist))

    def test_not_on_other_cars(self):
        for car, reg, model in (('6wb_hud', '101 101', 9), ('6wb', '101 0', 9), ('mini', '101 0', 1), ('auto', '101 0', 8)):
            out = self.run_w('check\nbgroute', car=car, reg=reg, model=model)
            self.assertIn('WA 0', out, car)
            self.assertNotIn('v2.6 6WA bitmap', out)


if __name__ == '__main__':
    unittest.main()
