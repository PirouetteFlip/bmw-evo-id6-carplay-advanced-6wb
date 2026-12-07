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
    else if (!strcmp(cmd, "lrtask")) { g_lrStep = 0; g_lrAt = 1; lanerowTestStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "lrstep")) { u32 s0 = g_lrStep; lanerowTestStep(); if (g_lrStep != s0 || !g_lrAt) printf("SCENE\n"); }
    else if (!strcmp(cmd, "pbtask")) { g_pbStep = 0; g_pbAt = 1; probeTestStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "pbstep")) { u32 s0 = g_pbStep; probeTestStep(); if (g_pbStep != s0 || !g_pbAt) printf("SCENE\n"); }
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
        for dur in [5000] * 3 + [1500] * 6:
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
        self.assertEqual(len(sc), 10, '\n'.join(out))
        text = '\n'.join(out)
        for n in range(9):
            for t in ('00', '02'):
                self.assertIn('v1.7.05 aligntest scene %d of 8 on 82/%s' % (n, t), text)
        self.assertIn('aligntest scene 9 of 8 on 82/02: over: emptied, hidden', text)
        for calls in sc:
            self.assertEqual({i for i, f, d in calls}, {0, 2})
        self.assertEqual(len(self.align(early=True)[0]), 10)  # the early steps drew nothing

    def test_align_rulers(self):
        sc, _ = self.align()
        for inst, w, h, cx, lw, ly0, ly1 in ((0, 221, 158, 110, 283, 0, 39), (2, 120, 72, 60, 184, 74, 89)):  # v1.7.08: 110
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
        for inst, cx, lc, ly0, ly1 in ((0, 110, 141.5, 0, 39), (2, 60, 92, 74, 89)):  # v1.7.08: both centred in their cells
            pic = self.polys(s, 31, inst)
            xs = [x for p in pic for x, _ in p]
            self.assertLessEqual(abs((min(xs) + max(xs)) / 2 - cx), 3, (min(xs), max(xs)))  # the arrow centred
            lanes = [p for p in self.polys(s, A, inst) if 40 <= min(x for x, _ in p) and max(x for x, _ in p) < 148 or inst == 0]
            xs = [x for p in lanes for x, _ in p]
            self.assertLessEqual(abs((min(xs) + max(xs)) / 2 - lc), 3, (min(xs), max(xs)))  # the lanes centred in the lane cell
            self.assertTrue(all(ly0 <= y <= ly1 for p in lanes for _, y in p))
        stairs = [p for p in self.polys(s, A, 2) if max(x for x, _ in p) < 40 or min(x for x, _ in p) >= 150]
        self.assertEqual(len(stairs), 16)
        self.assertEqual(sorted({p[0][1] for p in stairs[:8]}), list(range(70, 78)))
        self.assertEqual([p[2][1] for p in stairs[8:]], list(range(85, 93)))
        self.assertFalse([p for p in self.polys(s, A, 0) if max(y for _, y in p) > 39])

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
        for k in range(6):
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
        end = sc[9]
        for inst in (0, 2):
            self.assertEqual([d[1] for i, f, d in end if f == 0x220 and i == inst], [31, A, 0x20, B])
            self.assertEqual(self.vis(end, inst), [(31, 0), (0x20, 0), (A, 0), (B, 0), (F, 0)])

    def cluster(self, word, part1):
        """v1.7.03: Test: cluster layers (clustertest) / picture mask (masktest): the steps' calls, split at SCENE"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'mtask' if word == 'masktest' else 'ctask'], 20000
        durs = [3000] * part1 + [1500] * 36  # v1.7.08 (8 s / 3 s before)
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
        self.assertIn('v1.7.03 clustertest step 41 of 41 on 82/00 (1.5 s): cell 60 shown, frames 23 38 47 shown', '\n'.join(out))

    def test_picture_mask(self):
        sc, out = self.cluster('masktest', 3)
        self.check_part2(sc, 3, True)
        self.assertEqual(self.vis(sc[0])[-2:], [(31, 0), (32, 1)])
        self.assertEqual(self.vis(sc[2])[-2:], [(31, 1), (32, 1)])
        self.assertIn('v1.7.03 masktest step 38 of 38 on 82/00 (1.5 s): cell 60 shown, frames 23 38 47 shown, 31 white', '\n'.join(out))

    def lanerow(self):
        """v1.7.08: Test: lane row (lanerowtest): the steps' calls, split at SCENE"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'lrtask'], 20000
        for dur in [2000] * 8 + [10000, 2000] + [3000] * 5:
            cmds += ['clock %d' % (t + dur - 500), 'lrstep']  # too soon: nothing
            t += dur + 50
            cmds += ['clock %d' % t, 'lrstep']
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

    def test_lanerow_cover_part(self):
        sc, out = self.lanerow()
        self.assertEqual(len(sc), 16, '\n'.join(out))
        text = '\n'.join(out)
        self.assertIn('v1.7.08 lanerowtest step 8 of 14 (10000 ms) on 82/00: nothing for 10 s', text)
        self.assertIn('v1.7.08 lanerowtest: over', text)
        cell = lambda calls: [(f, d[1], d[2] if f == 0x204 else None) for i, f, d in calls if f in (0x204, 0x220) and d[1] != 31]
        for st in range(10):
            self.assertEqual({i for i, f, d in sc[st]}, {0}, st)  # the cluster only
            self.assertEqual(len([1 for i, f, d in sc[st] if f == 0x21D and d[1] == 31]), st + 1, st)  # the step's squares
        self.assertEqual(cell(sc[0]), [(0x204, F, 1), (0x220, 0x20, None), (0x204, 0x20, 0), (0x220, A, None), (0x204, A, 1)])
        self.assertEqual(cell(sc[1]), [(0x204, B, 0)])
        self.assertEqual(cell(sc[2]), [(0x204, F, 1)])
        self.assertEqual(cell(sc[3]), [(0x204, B, 0)])
        self.assertEqual(cell(sc[4]), [(0x220, A, None), (0x204, A, 1)])
        self.assertEqual(cell(sc[5]), [(0x220, B, None)])
        self.assertEqual(cell(sc[6]), [(0x204, B, 1)])
        self.assertEqual(cell(sc[7]), [(0x204, F, 1), (0x220, A, None), (0x204, A, 1)])
        self.assertEqual(cell(sc[8]), [])
        self.assertEqual(cell(sc[9]), [(0x204, B, 1)])
        self.assertEqual(self.polys(sc[9], B), [[(200, 2), (280, 2), (280, 37), (200, 37)]])
        self.assertEqual(len(self.polys(sc[0], A)), 4)  # the colour blocks over the 40 rows
        self.assertTrue(all(y in (0, 39) for p in self.polys(sc[0], A) for _, y in p))

    def test_lanerow_part_b(self):
        sc, out = self.lanerow()
        for st in range(10, 16):
            self.assertEqual({i for i, f, d in sc[st]}, {0, 2}, st)  # both terminals
        for inst, w, h, lw, ly0, ly1, tick in ((0, 221, 158, 283, 0, 39, (140, 143)), (2, 120, 72, 184, 73, 89, (90, 94))):
            pic, lane = self.polys(sc[10], 31, inst), self.polys(sc[10], A, inst)
            self.assertTrue(all(0 <= x <= w and 0 <= y <= h for p in pic for x, y in p), inst)
            self.assertTrue(all(0 <= x <= lw and ly0 <= y <= ly1 + 1 for p in lane for x, y in p), inst)
            self.assertEqual(sorted({p[0][1] for p in lane if p[0][0] < 50 and p[0][1] < ly0 + 6}), list(range(ly0, ly0 + 6)))
            self.assertEqual(sorted({p[2][1] for p in lane if p[0][0] > lw - 50}), list(range(ly1 - 4, ly1 + 2)))
            self.assertIn((tick[0], ly0), [p[0] for p in lane])  # the centre tick
            self.assertEqual(sorted({p[0][0] for p in pic if p[1][0] - p[0][0] == 12 and p[0][0] < 10}), list(range(6)))  # left
            fill = self.polys(sc[11], 31, inst)
            n = 10 if inst else 20
            self.assertEqual(len(fill), 1 + n, inst)  # a block, n / 2 columns, n / 2 rows
            for st, cx in ((12, w / 2), (13, w / 2), (14, w / 2)):
                xs = [x for p in self.polys(sc[st], 31, inst) for x, _ in p]
                self.assertLessEqual(abs((min(xs) + max(xs)) / 2 - cx), 4, (st, inst, min(xs), max(xs)))  # the arrow centred
        lanes = [[d for i, f, d in sc[st] if f == 0x21D and d[1] in (A, B)] for st in (12, 13, 14)]
        self.assertTrue(all(lanes))
        sw = [d for i, f, d in sc[13] + sc[14] if f == 0x20E and d[1] in (A, B)]
        self.assertTrue(sw)  # the drive's double buffer
        end = sc[15]
        for inst in (0, 2):
            v = self.vis(end, inst)
            for c in (A, B, 31, 0x20, F):
                self.assertIn((c, 0), v, (inst, c))

    PB_DURS = [6000, 6000, 5000, 5000, 5000] + [3000] * 8 + [10000] + [3000] * 4 + [2500] * 7 + [6000]

    def probe(self):
        """v1.7.09: Test: lane probe (probetest): the steps' calls, split at SCENE"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'pbtask'], 20000
        for dur in self.PB_DURS:
            cmds += ['clock %d' % (t + dur - 500), 'pbstep']  # too soon: nothing
            t += dur + 50
            cmds += ['clock %d' % t, 'pbstep']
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
    def spolys(calls, h, inst):
        """the points of every AddPolygon on cell h, signed"""
        out = []
        for i, f, d in calls:
            if f == 0x21D and d[1] == h and i == inst:
                k = d[5]
                s16 = lambda v: v - 65536 if v >= 32768 else v
                out.append([(s16(d[6 + 4 * j] << 8 | d[7 + 4 * j]), s16(d[8 + 4 * j] << 8 | d[9 + 4 * j])) for j in range(k)])
        return out

    @staticmethod
    def raster(polys, w=400, h=220, oy=40):
        """inclusive fill (the terminal's, v1.7.08 fill test): every pixel whose centre is inside or on the outline"""
        from PIL import Image, ImageDraw
        im = Image.new('L', (w, h), 0)
        d = ImageDraw.Draw(im)
        for p in polys:
            d.polygon([(x, y + oy) for x, y in p], fill=1, outline=1)
        import numpy as np
        return np.array(im) > 0

    def test_probe_steps(self):
        sc, out = self.probe()
        self.assertEqual(len(sc), 27, '\n'.join(out[-5:]))
        text = '\n'.join(out)
        for n in range(26):
            self.assertIn('v1.7.09 probetest step %d of 25' % n, text)
        self.assertIn('v1.7.09 probetest: over', text)
        for st in range(26):
            self.assertEqual({i for i, f, d in sc[st]}, set() if st == 13 else {0, 2}, st)  # both terminals (13: nothing for 10 s)
        neg = [st for st in range(27) for inst in (0, 2) for h in (31, A) for p in self.spolys(sc[st], h, inst)
               if any(x < 0 or y < 0 for x, y in p)]
        self.assertEqual(set(neg), {25})  # negative coordinates only in the last step
        self.assertTrue(all(len(p) <= 96 for st in range(27) for inst in (0, 2) for h in (31, A, B) for p in self.spolys(sc[st], h, inst)))

    def test_probe_36_hidden_after_35(self):
        sc, _ = self.probe()
        for st in list(range(0, 5)) + [25]:
            for inst in (0, 2):
                v = self.vis(sc[st], inst)
                if (A, 1) in v:
                    self.assertEqual(v[v.index((A, 1)) + 1], (B, 0), (st, inst))
        for inst in (0, 2):
            self.assertEqual(self.vis(sc[5], inst)[-2:], [(A, 1), (B, 1)])
            self.assertEqual(self.vis(sc[6], inst), [(B, 0)])
            self.assertEqual(self.vis(sc[7], inst), [(A, 1)])
            self.assertEqual([f for i, f, d in sc[9] if i == inst], [0x21B, 0x21D])  # a polygon added, nothing else
            self.assertEqual(self.vis(sc[11], inst), [])
            self.assertEqual([d[1] for i, f, d in sc[11] if i == inst and f == 0x220], [A])
            self.assertEqual(self.vis(sc[13], inst), [])
            self.assertEqual(self.vis(sc[14], inst), [(F, 0), (F, 1)])
            self.assertEqual([d for i, f, d in sc[15] if i == inst and f == 0x20E], [bytes([0, A, 0, B]), bytes([0, B, 0, A])])
            self.assertEqual(self.vis(sc[16], inst), [(A, 0), (B, 1)])
            for st in range(6, 18):
                self.assertNotIn((F, 1), [] if st == 14 else self.vis(sc[st], inst), st)  # frame 23 only in its own step

    def test_probe_drive_hides_the_other_cell(self):
        sc, _ = self.probe()
        for inst in (0, 2):
            v = [x for x in self.vis(sc[18], inst) if x[0] in (A, B)]
            self.assertEqual(v[-2:], [(A, 1), (B, 0)])  # the first drawing: 35 shown, 36 hidden
            v = [x for x in self.vis(sc[24], inst) if x[0] in (A, B)]
            self.assertEqual(v[-2:], [(A, 1), (B, 0)])  # after the lanes were hidden: the same
            self.assertTrue([d for i, f, d in sc[19] if i == inst and f == 0x20E])

    def test_probe_tip_staircases(self):
        # every staircase drawn in the tips scenes fills exactly the runs it was made from (probeart.h), level and upright edges only
        import re
        sc, _ = self.probe()
        src = (ROOT / 'src' / 'probeart.h').read_text()
        runs = {n: [tuple(map(int, m)) for m in re.findall(r'\{(-?\d+), (-?\d+), (-?\d+)\}', b)]
                for n, b in re.findall(r'const Run (\w+)\[\d+\] = \{(.*?)\};', src)}
        stairs = [p for st in (2, 3, 4) for inst in (0, 2) for h in (31, A) for p in self.spolys(sc[st], h, inst)
                  if all(a[0] == b[0] or a[1] == b[1] for a, b in zip(p, p[1:] + p[:1]))]
        self.assertTrue(len(stairs) > 20)
        lane = [p for p in self.spolys(sc[2], A, 0) if all(a[0] == b[0] or a[1] == b[1] for a, b in zip(p, p[1:] + p[:1]))]
        r = runs['kLaneS']
        # v1.7.10: the lane pictures carry staircases of their own (hud_art_px.py caps: the top 3 rows), so each overlay is looked for
        # among the level-and-upright polygons rather than by its place in the list
        for n, ox in ((2, 37), (3, 72), (4, 107), (6, 142), (len(r), 177)):
            want = self.raster([], oy=0)
            for y, lo, hi in r[:n]:
                want[y, lo + ox:hi + ox + 1] = True
            self.assertTrue(any((self.raster([p], oy=0) == want).all() for p in lane), (n, ox))

    def test_probe_ruler_reaches_past_the_cells(self):
        sc, _ = self.probe()
        for inst, w, lw, ly1 in ((0, 221, 283, 60), (2, 120, 184, 120)):
            pic, lane = self.polys(sc[0], 31, inst), self.polys(sc[0], A, inst)
            self.assertGreaterEqual(max(x for p in pic for x, _ in p), w + 30)
            self.assertGreaterEqual(max(x for p in lane for x, _ in p), lw + 30)
            self.assertEqual(max(y for p in lane for _, y in p), ly1)


if __name__ == '__main__':
    unittest.main()
