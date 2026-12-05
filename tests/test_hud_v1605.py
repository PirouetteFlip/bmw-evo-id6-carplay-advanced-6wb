"""v1.6.05 (CPA_own) on test_hud_6wb_path.py's fake cluster: CarPlay's distance to the next maneuver on the distance bar (cell 0x35)
from 500 m, ending byte 02; our own bar answers never start the speed camera hold, the navigation's (ending 00) and its panel switch
c07 do; during the hold only the cluster gets the bar. (The repeated pixel slots left out: test_hud_v16_px compares the pixels.)"""
import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p6', ROOT / 'tests' / 'test_hud_6wb_path.py')
p6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p6)
EXTRA = r"""
    else if (!strcmp(cmd, "car6")) { g_car = kCar6wbHud; g_hostOf[1] = 0x0102; g_mirror = 1; use6wb("test"); }
    else if (!strcmp(cmd, "rbar")) { static Guide g; memset(&g, 0, sizeof g); g.active = true; g.dist = (u32)strtoul(line + 5, 0, 10); routeBar(g); printf("END SHOWN %d\n", g_rbShown); }
    else if (!strcmp(cmd, "nav227")) { unsigned v = 0, e = 0; sscanf(line + 7, "%u %u", &v, &e);
      unsigned char d[7] = {0,0x35,0,0,(unsigned char)(v>>8),(unsigned char)v,(unsigned char)e}; inject(0x82, 2, 0x0101, 0x2001, 0x227, 0xD, d, 7); printf("HELD %d\n", held()); }
    else if (!strcmp(cmd, "navc07")) { unsigned char d[5] = {0,0x26,0,0x17,2}; inject(0x82, 2, 0x0101, 0x2001, 0xC07, 0xD, d, 5); printf("HELD %d\n", held()); }
    else if (!strcmp(cmd, "redraw")) redrawSoon();
    else if (!strcmp(cmd, "rg")) { unsigned inst = 0, op = 0; sscanf(line + 3, "%u %x", &inst, &op);
      unsigned char d[4] = {0,0x35,0x06,0x02}; inject(0x82, inst, inst ? 0x0102 : 0x0101, g_self, 0x229, op, d, op == 9 ? 4 : 2);
      printf("RG %u %u\n", g_rgVar, g_rgOk); }
    else if (!strcmp(cmd, "rtask")) { g_rtStep = 0; g_rtAt = 1; barRangeStep(); }
    else if (!strcmp(cmd, "rtstep")) barRangeStep();
    else if (!strcmp(cmd, "mark")) printf("MARK\n");
"""


class HudV1605(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1605-')
        d = Path(cls.tmp.name)
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        (d / 'h.cpp').write_text(h.replace(anchor, EXTRA + anchor, 1))
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s/routeguidance"' % d,
                        '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    @staticmethod
    def bar(out):
        return [(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(out)
                if (f in (0x227, 0x229) or (f == 0x204 and d[:2] in (b'\x00\x35', b'\x00\x17')))]

    @staticmethod
    def rng(form, mx):
        return (0x229, bytes([0, 0x35, 1 if form == 1 else 0, 0, 0, 0, 0, 0, mx >> 24 & 255, mx >> 16 & 255, mx >> 8 & 255, mx & 255,
                              0, 0, 0, 0, 0 if form == 2 else 1, 0]))

    @staticmethod
    def val(v):
        return (0x227, bytes([0, 0x35, 0, 0, v >> 8, v & 255, 2]))

    def test_bar_from_500_m_smooth_hidden_at_0(self):
        # v1.6.07: shown, then before every value the range (229, form 0, 0..500); until a 229 is answered the value scaled to 0..255
        H0, H1 = (0x204, bytes([0, 0x35, 0])), (0x204, bytes([0, 0x35, 1]))
        R = self.rng(0, 500)
        out = self.run_h('clock 1000', 'car6', 'rbar 600', 'rbar 500', 'rbar 497', 'rbar 490', 'rbar 3', 'rbar 0', 'rbar 450')
        b = self.bar(out)
        for inst in (0, 2):
            got = [(f, d) for i, f, d in b if i == inst]
            self.assertEqual(got, [H1, R, self.val(255),          # 600: none; 500: shown, the range once
                                   self.val(250),                 # 497: < 5 m; 490
                                   self.val(2),                   # 3
                                   H0,                            # 0: hidden
                                   H1, R, self.val(230)], inst)   # shown again: the range again

    def test_range_answered_metres_refused_next_form(self):
        out = self.run_h('clock 1000', 'car6', 'rbar 400', 'rg 2 d', 'rg 0 d', 'rbar 300', 'rg 2 9', 'rg 0 9', 'rbar 200',
                         'rg 2 9', 'rbar 150', 'rg 2 9', 'rbar 100')
        self.assertEqual([l for l in out if l.startswith('RG')], ['RG 0 1', 'RG 0 1', 'RG 1 0', 'RG 1 0', 'RG 2 0', 'RG 3 0'])
        b = [(f, d) for i, f, d in self.bar(out) if i == 2]
        self.assertEqual(b, [(0x204, bytes([0, 0x35, 1])), self.rng(0, 500), self.val(204),   # 400 scaled: no answer yet
                             self.val(300),                                                    # form 0 answered: metres, no 229
                             self.rng(1, 500), self.val(102),                                  # form 0 refused (once): form 1
                             self.rng(2, 500), self.val(77),                                   # form 1 refused: form 2
                             self.val(51)])                                                    # all refused: no 229
        self.assertIn('bar range (229) form 2 refused by 82/02: code 06, info 02 (no more forms', '\n'.join(out))

    def test_not_without_the_6wb_car_type(self):
        out = self.run_h('clock 1000', 'layout6wb', 'rbar 300')
        self.assertEqual(self.bar(out), [])

    def test_our_answers_are_not_a_camera(self):
        out = self.run_h('clock 1000', 'car6', 'rbar 400', 'nav227 400 2', 'clock 2000', 'nav227 395 2')
        self.assertEqual([l for l in out if l.startswith('HELD')], ['HELD 0', 'HELD 0'])

    def test_the_navigations_bar_and_c07_hold_the_hud(self):
        out = self.run_h('clock 1000', 'car6', 'nav227 450 0')
        self.assertIn('HELD 1', out)
        out = self.run_h('clock 1000', 'car6', 'navc07')
        self.assertIn('HELD 1', out)

    def test_during_the_warning_only_the_cluster_gets_ours_then_both(self):
        out = self.run_h('clock 1000', 'car6', 'rbar 400', 'nav227 450 0', 'rbar 300', 'nav227 0 0', 'clock 400000', 'redraw', 'rbar 200')
        b = self.bar(out)
        vals = [i for i, f, d in b if f == 0x227 and d[6] == 2]
        self.assertEqual(vals, [0, 2, 0, 0, 2], b)
        self.assertEqual([i for i, f, d in b if f == 0x229], [0, 2, 0, 2])  # on showing, and again after the warning (both)

    def test_bar_range_test(self):
        cmds = ['clock 20000', 'car6', 'mark', 'rtask']
        for t in range(1, 8):
            cmds += ['clock %d' % (20000 + 4100 * t), 'rtstep']
        out = self.run_h(*cmds)
        if 'NOSHMEM' in out:
            self.skipTest('/dev/shmem not writable')
        for inst in (0, 2):
            got = [(f, d) for i, f, d in self.bar(out[out.index('MARK'):]) if i == inst]
            self.assertEqual(got, [(0x204, bytes([0, 0x17, 1])), (0x204, bytes([0, 0x35, 1])), self.val(255),
                                   self.rng(0, 500), self.val(250), self.rng(1, 200), self.val(100), self.rng(2, 400), self.val(100),
                                   self.val(100), self.rng(0, 255), self.val(255),
                                   (0x204, bytes([0, 0x35, 0])), (0x204, bytes([0, 0x17, 0]))], inst)
        self.assertIn('barrange step 6 of 6: bar hidden, over', '\n'.join(out))
        self.assertNotIn('RG', out)


if __name__ == '__main__':
    unittest.main()
