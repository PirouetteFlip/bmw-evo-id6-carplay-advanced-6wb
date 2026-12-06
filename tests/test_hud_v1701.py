"""v1.7.01 (CPA_own): the owner's Test: HUD lane cell (hud.h laneTestStep) on test_hud_6wb_path.py's fake cluster: every scene on
the HUD (82/02) only, in order and at its time; the cells 35 / 36 shown, swapped and hidden as described; the polygons inside what
the scene says (y 74..89, y 0..16, the rulers); at the end emptied and hidden, the panel too when no picture of ours is shown.
v1.7.03: Test: cluster layers / picture mask: the cluster (82/00) only, each step at its time, cells shown with their frames and\nhidden again, a square moving 6 px a step in the lane row, all hidden at the end."""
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
    else if (!strcmp(cmd, "ltask")) { g_ltStep = 0; g_ltAt = 1; laneTestStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "ltstep")) { u32 s0 = g_ltStep; laneTestStep(); if (g_ltStep != s0 || !g_ltAt) printf("SCENE\n"); }
    else if (!strcmp(cmd, "ctask") || !strcmp(cmd, "mtask")) { g_ctMode = cmd[0] == 'm'; g_ctStep = 0; g_ctAt = 1; clusterTestStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "ctstep")) { u32 s0 = g_ctStep; clusterTestStep(); if (g_ctStep != s0 || !g_ctAt) printf("SCENE\n"); }
    else if (!strcmp(cmd, "mark")) printf("MARK\n");
"""
A, B, F, BAR = 0x23, 0x24, 0x17, 0x35
DUR = [6000] * 9 + [30000, 3000]


class HudV1701(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1701-')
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

    def scenes(self, early=False):
        """the calls of each scene (inst, fkt, data), split at the SCENE lines; early: every step 1 s too soon first"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'ltask'], 20000
        for dur in DUR:
            if early:
                cmds += ['clock %d' % (t + dur - 1000), 'ltstep']
            t += dur + 100
            cmds += ['clock %d' % t, 'ltstep']
        out = self.run_h(*cmds)
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append(p6.Hud6wbPath.calls(cur))
                cur = []
            else:
                cur.append(l)
        return [[(i, f, d) for _, i, f, d in p] for p in parts], out

    @staticmethod
    def vis(calls):
        return [(d[1], d[2]) for i, f, d in calls if f == 0x204]

    @staticmethod
    def polys(calls, h):
        """the points of every AddPolygon on cell h"""
        out = []
        for i, f, d in calls:
            if f == 0x21D and d[1] == h:
                k = d[5]
                out.append([(d[6 + 4 * j] << 8 | d[7 + 4 * j], d[8 + 4 * j] << 8 | d[9 + 4 * j]) for j in range(k)])
        return out

    def test_scenes_in_order_on_the_hud_only(self):
        sc, out = self.scenes()
        self.assertEqual(len(sc), 12, '\n'.join(out))
        for n, calls in enumerate(sc):
            self.assertTrue(calls, n)
            self.assertEqual({i for i, f, d in calls}, {2}, n)  # never the cluster
        text = '\n'.join(out)
        for n in range(11):
            self.assertIn('lanetest scene %d of 10 on 82/02' % n, text)
        self.assertIn('lanetest scene 11 of 10 on 82/02: over: emptied, hidden', text)

    def test_waits_for_each_scene(self):
        sc, out = self.scenes(early=True)
        self.assertEqual(len(sc), 12, '\n'.join(out))  # the early steps drew nothing

    def test_what_each_scene_shows(self):
        sc, _ = self.scenes()
        self.assertEqual(self.vis(sc[0]), [(A, 1), (B, 1), (F, 1), (BAR, 1)])
        self.assertTrue(all(74 <= y <= 89 for p in self.polys(sc[0], A) + self.polys(sc[0], B) for _, y in p))
        self.assertTrue(all(x <= 66 for p in self.polys(sc[0], A) for x, _ in p))
        self.assertTrue(all(x >= 115 for p in self.polys(sc[0], B) for x, _ in p))
        self.assertIn((2, 0x227, bytes([0, 0x35, 0, 0, 0, 250, 2])), sc[0])
        self.assertEqual(self.vis(sc[1]), [(A, 1), (B, 0), (F, 1)])
        self.assertEqual(len(self.polys(sc[1], A)), 8)
        self.assertEqual([(f, d) for i, f, d in sc[2] if f == 0x20E], [(0x20E, bytes([0, A, 0, B]))])
        self.assertEqual(len(self.polys(sc[2], B)), 8)
        self.assertFalse([1 for i, f, d in sc[2] if f == 0x220 and d[1] == A])  # 35 kept for the swap
        self.assertTrue(all(0 <= y <= 16 for p in self.polys(sc[3], A) for _, y in p))
        self.assertIn([(0, 0), (0, 127), (127, 127)], self.polys(sc[4], A))
        self.assertEqual(max(x for p in self.polys(sc[5], A) for x, _ in p), 252)
        cols = [d[2] for i, f, d in sc[6] if f == 0x21B and d[2] != 4]
        self.assertEqual(cols, [c for c in range(16) if c != 4])
        self.assertEqual(len(self.polys(sc[7], A)), 1 + 64)
        lanes = self.polys(sc[8], A)
        self.assertTrue(lanes)
        self.assertTrue(all(74 <= y <= 89 and 40 <= x <= 140 for p in lanes for x, y in p), lanes)
        self.assertEqual(self.vis(sc[9]), self.vis(sc[0]))
        self.assertEqual([(f, d[1]) for i, f, d in sc[10]], [(0x204, A), (0x204, B)])
        self.assertEqual(self.vis(sc[10]), [(A, 0), (B, 0)])
        end = sc[11]
        self.assertEqual([d[1] for i, f, d in end if f == 0x220], [A, B])
        self.assertEqual(self.vis(end), [(A, 0), (B, 0), (BAR, 0), (F, 0)])

    def cluster(self, word, part1):
        """v1.7.03: Test: cluster layers (clustertest) / picture mask (masktest): the steps' calls, split at SCENE"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'mtask' if word == 'masktest' else 'ctask'], 20000
        durs = [8000] * part1 + [3000] * 36
        for dur in durs:
            cmds += ['clock %d' % (t + dur - 500), 'ctstep']  # too soon: nothing
            t += dur + 50
            cmds += ['clock %d' % t, 'ctstep']
        out = self.run_h(*cmds)
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append([(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(cur)])
                cur = []
            else:
                cur.append(l)
        return parts, out

    def check_part2(self, sc, part1, mask):
        self.assertEqual(len(sc), part1 + 36 + 1)
        for st, calls in enumerate(sc):
            self.assertEqual({i for i, f, d in calls}, {0}, st)  # the cluster only
            if st < len(sc) - 1:
                marks = [p for p in self.polys(calls, A) if p[0][1] == 32]
                self.assertEqual(marks, [[(6 * st, 32), (6 * st + 4, 32), (6 * st + 4, 39), (6 * st, 39)]], st)
        s38 = sc[part1 + 14]  # frame 38 alone
        self.assertIn((38, 1), self.vis(s38))
        s39 = sc[part1 + 15]
        self.assertIn((39, 1), self.vis(s39))
        self.assertNotIn((38, 0), self.vis(s39))
        s47 = sc[part1 + 24]
        self.assertIn((38, 0), self.vis(s47))
        self.assertIn((47, 1), self.vis(s47))
        s56 = sc[part1 + 31]
        self.assertIn((38, 1), self.vis(s56))
        self.assertIn((56, 1), self.vis(s56))
        s57 = sc[part1 + 32]
        self.assertIn((56, 0), self.vis(s57))  # the step before's cell hidden again
        end = sc[-1]
        for c in (60, 38, 47, A, F):
            self.assertIn((c, 0), self.vis(end), c)
        self.assertEqual(any(f == 0x21D and d[1] == 31 for i, f, d in sc[part1]), mask)  # 31 filled white in part 2

    def test_cluster_layers(self):
        sc, out = self.cluster('clustertest', 6)
        self.check_part2(sc, 6, False)
        self.assertEqual(self.vis(sc[1])[-2:], [(31, 1), (32, 0)])
        self.assertIn([(0, 0), (220, 0), (220, 157), (0, 157)], self.polys(sc[3], 31))
        self.assertTrue(self.polys(sc[5], 31))
        self.assertIn('v1.7.03 clustertest step 41 of 41 on 82/00 (3 s): cell 60 shown, frames 23 38 47 shown', '\n'.join(out))

    def test_picture_mask(self):
        sc, out = self.cluster('masktest', 3)
        self.check_part2(sc, 3, True)
        self.assertEqual(self.vis(sc[0])[-2:], [(31, 0), (32, 1)])
        self.assertEqual(self.vis(sc[2])[-2:], [(31, 1), (32, 1)])
        self.assertIn('v1.7.03 masktest step 38 of 38 on 82/00 (3 s): cell 60 shown, frames 23 38 47 shown, 31 white', '\n'.join(out))


if __name__ == '__main__':
    unittest.main()
