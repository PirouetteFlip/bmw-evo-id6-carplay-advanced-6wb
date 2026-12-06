"""v1.7.04, v1.7.05 (CPA_own): the owner's Test: lane alignment / lane cell (hud.h alignTestStep; v1.7.01-v1.7.03's Test: HUD lane cell gone) on
test_hud_6wb_path.py's fake cluster: both terminals, two scenes of 15 s: the rulers (bars, ticks, the centre, the lane cell's ends)
at each terminal's sizes, the arrow and five lanes centred on the picture's centre (the HUD's stairs), at the end emptied and hidden.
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
    else if (!strcmp(cmd, "altask")) { g_alStep = 0; g_alAt = 1; alignTestStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "alstep")) { u32 s0 = g_alStep; alignTestStep(); if (g_alStep != s0 || !g_alAt) printf("SCENE\n"); }
    else if (!strcmp(cmd, "ctask") || !strcmp(cmd, "mtask")) { g_ctMode = cmd[0] == 'm'; g_ctStep = 0; g_ctAt = 1; clusterTestStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "ctstep")) { u32 s0 = g_ctStep; clusterTestStep(); if (g_ctStep != s0 || !g_ctAt) printf("SCENE\n"); }
    else if (!strcmp(cmd, "mark")) printf("MARK\n");
"""
A, B, F = 0x23, 0x24, 0x17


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

    def align(self, early=False):
        """v1.7.04: Test: lane alignment: the calls of each scene (inst, fkt, data), split at the SCENE lines"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'altask'], 20000
        for dur in [15000] * 3 + [2000] * 8:
            if early:
                cmds += ['clock %d' % (t + dur - 1000), 'alstep']
            t += dur + 100
            cmds += ['clock %d' % t, 'alstep']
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

    @staticmethod
    def vis(calls, inst=None):
        return [(d[1], d[2]) for i, f, d in calls if f == 0x204 and (inst is None or i == inst)]

    @staticmethod
    def polys(calls, h, inst=None):
        """the points of every AddPolygon on cell h"""
        out = []
        for i, f, d in calls:
            if f == 0x21D and d[1] == h and (inst is None or i == inst):
                k = d[5]
                out.append([(d[6 + 4 * j] << 8 | d[7 + 4 * j], d[8 + 4 * j] << 8 | d[9 + 4 * j]) for j in range(k)])
        return out

    def test_align_both_terminals_in_order(self):
        sc, out = self.align()
        self.assertEqual(len(sc), 12, '\n'.join(out))
        text = '\n'.join(out)
        for n in range(11):
            for t in ('00', '02'):
                self.assertIn('v1.7.05 aligntest scene %d of 10 on 82/%s' % (n, t), text)
        self.assertIn('aligntest scene 11 of 10 on 82/02: over: emptied, hidden', text)
        for calls in sc:
            self.assertEqual({i for i, f, d in calls}, {0, 2})
        self.assertEqual(len(self.align(early=True)[0]), 12)  # the early steps drew nothing

    def test_align_rulers(self):
        sc, _ = self.align()
        for inst, w, h, cx, lw, ly0, ly1 in ((0, 221, 158, 116, 283, 0, 39), (2, 120, 72, 60, 184, 74, 89)):
            s = sc[0]
            self.assertEqual(self.vis(s, inst), [(F, 1), (0x20, 0), (B, 0), (31, 1), (A, 1)])
            pic = self.polys(s, 31, inst)
            self.assertIn([(0, h - 3), (w - 1, h - 3), (w - 1, h - 1), (0, h - 1)], pic)  # the bottom bar
            self.assertTrue(any(p[0][0] == cx - 1 and p[1][0] == cx + 1 for p in pic))  # the centre tick
            self.assertEqual(sorted(p[0][0] for p in pic if p[1][0] - p[0][0] == 2 and p[0][0] % 50 == 0 and p[0][0] != cx - 1),
                             [0, 50, 100, 150, 200])
            lane = self.polys(s, A, inst)
            self.assertIn([(0, ly0), (lw - 1, ly0), (lw - 1, ly0 + 2), (0, ly0 + 2)], lane)  # the top bar
            self.assertIn([(lw - 3, ly0), (lw - 1, ly0), (lw - 1, ly1), (lw - 3, ly1)], lane)  # the right end
            self.assertTrue(all(ly0 <= y <= ly1 for p in lane for _, y in p), lane)

    def test_align_arrow_and_lanes(self):
        sc, _ = self.align()
        s = sc[1]
        for inst, cx, ly0, ly1 in ((0, 116, 0, 39), (2, 60, 74, 89)):
            pic = self.polys(s, 31, inst)
            xs = [x for p in pic for x, _ in p]
            self.assertLessEqual(abs((min(xs) + max(xs)) / 2 - cx), 3, (min(xs), max(xs)))  # the arrow centred
            lanes = [p for p in self.polys(s, A, inst) if max(x for x, _ in p) < 110 or inst == 0]
            xs = [x for p in lanes for x, _ in p]
            self.assertLessEqual(abs((min(xs) + max(xs)) / 2 - cx), 3, (min(xs), max(xs)))  # the lanes centred on the same x
            self.assertTrue(all(ly0 <= y <= ly1 for p in lanes for _, y in p))
        stairs = [p for p in self.polys(s, A, 2) if min(x for x, _ in p) >= 112]
        self.assertEqual(len(stairs), 16)
        self.assertEqual(sorted({p[0][1] for p in stairs[:8]}), list(range(70, 78)))
        self.assertEqual([p[2][1] for p in stairs[8:]], list(range(85, 93)))
        self.assertFalse([p for p in self.polys(s, A, 0) if min(x for x, _ in p) >= 112 and max(y for _, y in p) > 39])

    def test_align_thickness(self):
        sc, _ = self.align()
        s = sc[2]
        for inst, py, ly in ((0, 40, 0), (2, 20, 74)):
            for h, y0 in ((31, py), (A, ly)):
                p = self.polys(s, h, inst)
                self.assertEqual(len(p), 16 + 1 + 16 + 4 + 4 + 4, (inst, h))
                self.assertEqual(p[0], [(0, y0), (15, y0), (15, y0), (0, y0)])  # no width
                self.assertEqual(p[16], [(18, y0), (33, y0), (33, y0 + 15), (18, y0 + 15)])
                self.assertEqual(p[17], [(36, y0), (36, y0), (36, y0 + 15), (36, y0 + 15)])
                self.assertEqual([q[1][0] - q[0][0] for q in p[33:37]], [0, 1, 2, 3])
                self.assertEqual([q[2][1] - q[0][1] for q in p[37:41]], [0, 1, 2, 3])
                self.assertTrue(all(x <= 118 and y0 <= y <= y0 + 15 for q in p for x, y in q))

    def test_align_swaps(self):
        sc, _ = self.align()
        for k in range(8):
            s = sc[3 + k]
            toB = k % 2 == 0
            for inst in (0, 2):
                sw = [d for i, f, d in s if f == 0x20E and i == inst]
                pic, lane = (0x20, B) if toB else (31, A)
                self.assertEqual(sw, [bytes([0, 0x20 if not toB else 31, 0, pic]), bytes([0, B if not toB else A, 0, lane])])
                self.assertEqual([d[1] for i, f, d in s if f == 0x220 and i == inst], [pic, lane])
                self.assertTrue(self.polys(s, pic, inst))
                n = len([q for q in self.polys(s, lane, inst)])
                self.assertTrue(n > 0)
                self.assertFalse(self.vis(s, inst))  # only swapped, nothing shown or hidden

    def test_align_end(self):
        sc, _ = self.align()
        end = sc[11]
        for inst in (0, 2):
            self.assertEqual([d[1] for i, f, d in end if f == 0x220 and i == inst], [31, A, 0x20, B])
            self.assertEqual(self.vis(end, inst), [(31, 0), (0x20, 0), (A, 0), (B, 0), (F, 0)])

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
