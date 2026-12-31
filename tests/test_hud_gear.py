"""v3.0: the gear and the driving mode on the HUD (src/hudgear.h; Setup > Gear on the HUD): v3.0: beside the speed in the extended
picture; cell 40 only with the standard bitmap. The fake car sends 05/00 228 and C73; S / M is set as the thread would."""
import pathlib
import re
import unittest

import test_hud_v1916_bitmap as B
import test_v24 as V
from hud_screen import Screen

A = '    else if (!strcmp(cmd, "dtext"))'
HARNESS = V.HARNESS.replace(A, r'''
    else if (!strcmp(cmd, "car")) {  // a status of 05/00: the function and its first byte
      const unsigned char d[2] = { (unsigned char)b, 0 };
      inject(0, 0x05, 0, 0x0105, g_self, (unsigned short)a, 0xC, d, 1);
    }
    else if (!strcmp(cmd, "sm")) { g_gearSm = a; g_gearSmMs = g_fakeMs ? g_fakeMs : 1; }
    else if (!strcmp(cmd, "gear")) { optRead(); gearCellStep(); printf("GEAR %d %u\n", g_gearShown ? 1 : 0, gearKey()); }
''' + A, 1)

ON = 'clock 1000\ncar 228 7\ngear\ngear\n'  # forward, gear 3; the first step asks cell 40's size


class Gear(B.HudV1916Guide):
    run_x = V.V24Ext.run_x

    @classmethod
    def setUpClass(cls):
        keep = B.HARNESS
        B.HARNESS = HARNESS
        try:
            super().setUpClass()
        finally:
            B.HARNESS = keep

    def run_gear(self, cmds, opt='hud_gear', big=False, basic=False):
        pre = ('touch %s\n' % opt if opt else '') + ('touch hud_bitmap_basic\n' if basic else '')
        return self.run_x(pre + 'bgon\n' + cmds, big=big)

    def wide(self, out):
        return Screen(-224, -27, 408, 116).feed(out).picture()

    def test_off_by_default(self):
        out = self.run_gear(ON + 'bgroute', opt=None)
        self.assertIn('GEAR 0 0', out)
        self.assertFalse(Screen().feed(out).sizes == [])
        self.assertNotIn(0x28, [z[0] for z in Screen().feed(out).sizes])
        self.assertFalse([l for l in self.sent(out) if l.split()[1:4] == ['82', '02', 'c04'] and l.split()[4:6] == ['00', '28']])

    def test_the_gear_in_cell_40(self):
        for basic in (True,):
            out = self.run_gear(ON + 'bgroute', basic=basic)
            s = Screen().feed(out)
            cell = [z for z in s.sizes if z[0] == 0x28]
            self.assertEqual([z[:5] for z in cell], [(0x28, -158, 0, 96, 31)])
            self.assertTrue(s.on[0x28])
            box = self.wide(out).crop((0, 0, 110, 31)).getbbox()
            self.assertIsNotNone(box)

    def test_the_same_gear_is_not_sent_again_and_a_new_one_is(self):
        out = self.run_gear(ON + 'gear\ngear\ncar 228 8\ngear\n', basic=True)
        self.assertEqual(len([z for z in Screen().feed(out).sizes if z[0] == 0x28]), 2)

    def test_it_goes_without_228_and_with_the_bmw_navigation(self):
        out = self.run_gear(ON + 'clock 5000\ngear\n')
        self.assertFalse(Screen().feed(out).on[0x28])
        out = self.run_gear(ON + 'navdrew\ngear\n')
        self.assertFalse(Screen().feed(out).on[0x28])

    def test_the_option_switched_off(self):
        out = self.run_gear(ON + 'rmf hud_gear\ngear\n')
        self.assertFalse(Screen().feed(out).on[0x28])

    def test_modes_and_letters(self):
        seen = {}
        for name, cmds in (('p', 'car 228 3\ngear\n'), ('r', 'car 228 2\ngear\n'), ('d', ''), ('m', 'sm 2\ngear\n'),
                           ('spt', 'car c73 3\ncar c73 4\ngear\n'), ('plus', 'car c73 3\ncar c73 5\ngear\n')):
            out = self.run_gear(ON + cmds, opt='hud_gear_sm', basic=True)
            seen[name] = self.wide(out).crop((0, 0, 110, 31)).tobytes()
        self.assertEqual(len(set(seen.values())), len(seen))
        # the mode for 5 s, then the gear again
        out = self.run_gear(ON + 'car c73 3\ncar c73 4\ngear\nclock 7000\ncar 228 7\ngear\n', basic=True)
        self.assertEqual(self.wide(out).crop((0, 0, 110, 31)).tobytes(), seen['d'])

    def test_the_gear_is_in_the_extended_picture(self):
        for big, size in ((False, (-66, 0, 250, 89)), (True, (0, 0, 286, 115))):
            a = self.run_gear(ON + 'bgroute', big=big)
            b = self.run_gear(ON + 'bgroute', big=big, opt=None)
            self.assertNotIn(0x28, [z[0] for z in Screen().feed(a).sizes], big)
            pa, pb = (Screen(*size).feed(o).picture() for o in (a, b))
            self.assertNotEqual(pa.tobytes(), pb.tobytes(), big)


class GearMenu(unittest.TestCase):
    def test_every_menu_has_the_page_each_button_opens(self):
        # v3.0: the HUD-only menu (build.sh keep_states) lost state 985, so "Gear on the HUD" had no choices
        for xml in sorted((pathlib.Path(__file__).resolve().parents[1] / 'plugin').glob('CarPlayMenu*.xml')):
            text = xml.read_text()
            states = set(re.findall(r'<hmiState id="(\d+)"', text))
            opens = dict(re.findall(r'<hmiAction id="(\d+)" target="(\d+)"', text))  # (92 -> 93 is listed, but has no button)
            buttons = [a for a in re.findall(r'<button action="(\d+)"', text) if a in opens]
            self.assertTrue(buttons, xml.name)
            self.assertFalse([a for a in buttons if opens[a] not in states], xml.name)


def load_tests(loader, tests, pattern):
    names = [n for n in vars(Gear) if n.startswith('test_')]
    return unittest.TestSuite([Gear(n) for n in names] + [loader.loadTestsFromTestCase(GearMenu)])
