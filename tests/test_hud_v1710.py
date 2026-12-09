"""v1.7.10 (CPA_own): the owner's three tests (hud.h scriptStep: Test: quick, Test: HUD texts, Test: cluster lanes) on
test_hud_6wb_path.py's fake cluster, and the cluster's new lane pictures (23 px heads, the curves by pixel centres, the top rows drawn
again as staircases: tools/hud_art_px.py caps)."""
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p6', ROOT / 'tests' / 'test_hud_6wb_path.py')
p6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p6)
EXTRA = r"""
    else if (!strcmp(cmd, "car6")) { g_car = kCar6wbHud; g_hostOf[1] = 0x0102; g_mirror = 1; use6wb("test"); }
    else if (!strcmp(cmd, "sctask")) { g_scKind = a; g_scStep = 0; g_scAt = 1; scriptStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "scstep")) { u32 s0 = g_scStep, a0 = g_scAt; bool r = scriptStep(); if (g_scStep != s0 || (a0 && !g_scAt)) printf("SCENE\n"); printf("RUN %d\n", r); }
    else if (!strcmp(cmd, "mark")) printf("MARK\n");
    else if (!strcmp(cmd, "cdraw")) { Guide g = a == 9 ? scGuide(1, true) : camGuide(a); drawManeuver(g, "650", "m", 0); printf("SCENE\n"); }
    else if (!strcmp(cmd, "cclr")) { drawClear(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "chold")) { g_barMs = nowMs() ? nowMs() : 1; }
    else if (!strcmp(cmd, "cunhold")) { g_barMs = 0; g_tailFrom = 0; }
"""
A, B, F = 0x23, 0x24, 0x17


def table(name):
    """a step table of hud.h: [(label, action name, ms)] (SC_REMAKE expanded)"""
    src = (ROOT / 'src' / 'hud.h').read_text()
    body = re.search(r'const ScStep %s\[\] = \{(.*?)\};' % name, src, re.S).group(1)
    body = re.sub(r'CW\((\d+)\)', lambda m: '{%s, kCwText, 500}, {%s, kCwBar, 500}, {%s, kCwC07, 400}, {%s, kCwText, 2000}' % ((m.group(1),) * 4), body)
    body = re.sub(r'CASE\((\d+), (\w+), (\w+)\)', lambda m: '{%s, %s, 1200}, CW(%s), {%s, %s, 2500}' % (m.group(1), m.group(2), m.group(1), m.group(1), m.group(3)), body)
    body = re.sub(r'CW\((\d+)\)', lambda m: '{%s, kCwText, 500}, {%s, kCwBar, 500}, {%s, kCwC07, 400}, {%s, kCwText, 2000}' % ((m.group(1),) * 4), body)
    remake = lambda n: '{%s, kScResidue, 1000}, {%s, kScEmpty, 500}, {%s, kScStart, 1000}, {%s, kScKm, 1000}, {%s, kScM, 1500}' % ((n,) * 5)
    body = re.sub(r'SC_REMAKE\((\d+)\)', lambda m: remake(m.group(1)), body)
    return [(int(l), a, int(ms)) for l, a, ms in re.findall(r'\{(\d+), (\w+), (\d+)\}', body)]


class HudV1710(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1710-')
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

    def script(self, kind, name):
        """a test run to its end: the calls of each step (inst, fkt, data), split at SCENE"""
        cmds, t = ['clock 20000', 'car6', 'mark', 'sctask %d' % kind], 20000
        for _, _, ms in table(name):
            cmds += ['clock %d' % (t + ms - 100 if ms > 100 else t), 'scstep']  # too soon (or the end at once)
            t += ms + 20
            cmds += ['clock %d' % t, 'scstep']
        out = self.run_h(*cmds)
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
    def texts(calls, inst=0):
        return [(d[1], d[2], bytes(d[3:])) for i, f, d in calls if f == 0x210 and i == inst]

    def test_tables_end(self):
        for name in ('kScQuick', 'kScTexts', 'kScGallery'):
            t = table(name)
            self.assertEqual(t[-1][1], 'kScEnd', name)
            self.assertTrue(all(a != 'kScEnd' for _, a, _ in t[:-1]), name)
        self.assertEqual(sorted({l for l, a, _ in table('kScTexts') if a != 'kScEnd'}), list(range(1, 15)))
        self.assertLess(sum(ms for _, _, ms in table('kScTexts')), 110000)  # about 1.5 min

    def test_quick(self):
        sc, out = self.script(1, 'kScQuick')
        text = '\n'.join(out)
        self.assertIn('v1.7.10 test quick: over', text)
        first = sc[0]
        # drawn past the cells: the ruler beyond 221 / 120 in 31, negative bars
        self.assertTrue(any(f == 0x21D and d[1] == 0x1F and i == 0 and max(d[6 + 4 * j] << 8 | d[7 + 4 * j] for j in range(d[5])) >= 250
                            for i, f, d in first))
        self.assertTrue(any(f == 0x21D and i == 2 for i, f, d in first))
        empty = sc[1]
        for inst in (0, 2):
            vis = [(d[1], d[2]) for i, f, d in empty if f == 0x204 and i == inst]
            for h in (A, B, 0x1F, 0x20, F):
                self.assertIn((h, 0), vis)

    def test_texts_candidates(self):
        sc, out = self.script(2, 'kScTexts')
        text = '\n'.join(out)
        self.assertIn('v1.7.10 test HUD texts: over', text)
        tb = table('kScTexts')
        steps = {a: k for k, (_, a, _) in enumerate(tb)}
        # the BMW navigation's order: street, unit, distance
        so = self.texts(sc[steps['kScStockOrder']], 2)
        self.assertEqual([h for h, _, _ in so], [0x1A, 0x1C, 0x1B])
        # the distance in UTF-16 (coding 00), on both terminals
        for inst in (0, 2):
            w = self.texts(sc[steps['kScWide']], inst)
            self.assertEqual(w, [(0x1B, 0, b'\x006\x005\x000\x00\x00')])
        # c07 to the HUD only
        c = [(i, bytes(d)) for i, f, d in sc[[k for k, (_, a, _) in enumerate(tb) if a == 'kScC07'][0]] if f == 0xC07]
        self.assertEqual(c, [(2, b'\x00\x26\x00\x17\x02')])
        # the route's start: "0 m" then 1.1 km then 650 m (distance, then unit)
        k = [k for k, (l, a, _) in enumerate(tb) if l == 2 and a == 'kScStart'][0]
        self.assertIn((0x1B, 1, b'0\x00'), self.texts(sc[k], 0))
        self.assertIn((0x1B, 1, b'1.1\x00'), self.texts(sc[k + 1], 0))
        self.assertEqual(self.texts(sc[k + 2], 0), [(0x1B, 1, b'650\x00'), (0x1C, 1, b'm\x00')])
        # the step's number: squares in the visible picture, on both terminals (step 14: 14 squares)
        last = [k for k, (l, a, _) in enumerate(tb) if l == 13 and a == 'kScAgain'][0]
        for inst in (0, 2):
            sq = [d for i, f, d in sc[last] if f == 0x21D and i == inst and (d[2] << 8 | d[3]) >= 100]
            self.assertEqual(len(sq), 13)
        # the end: cleared on both
        endv = [(i, d[1], d[2]) for i, f, d in sc[-1] if f == 0x204]
        for inst in (0, 2):
            self.assertIn((inst, F, 0), endv)

    def test_shift(self):
        """v1.7.12 Test: HUD text shift: no clearing first; the HUD's lane cells alone hidden; c07 alone; the three texts UTF-16 in
        the BMW navigation's order; the panel; a route's start again; the number after every step"""
        tb = table('kScShift')
        self.assertEqual(tb[-1][1], 'kScEnd')
        self.assertEqual(sorted({l for l, a, _ in tb if a != 'kScEnd'}), list(range(1, 11)))
        self.assertEqual([a for l, a, _ in tb if 1 <= l <= 6], ['kScBase', 'kScLanesOff', 'kScBase', 'kScC07', 'kScWide3', 'kScPanel'])
        self.assertLess(sum(ms for _, _, ms in tb), 50000)  # about 45 s
        sc, out = self.script(4, 'kScShift')
        self.assertIn('v1.7.10 test HUD text shift: over', '\n'.join(out))
        # step 1: drawn over what is there, nothing removed or hidden first
        self.assertFalse([1 for i, f, d in sc[0] if f == 0x204 and d[1] == F and d[2] == 0])  # the panel never hidden
        self.assertIn((0x1A, 1, b'Test street\x00'), self.texts(sc[0], 0))

        def squares(calls, inst):
            return len([d for i, f, d in calls if f == 0x21D and i == inst and (d[2] << 8 | d[3]) >= 100])
        for k, (l, a, _) in enumerate(tb[:-1]):
            if a != 'kScClear':
                for inst in (0, 2):
                    self.assertEqual(squares(sc[k], inst), l, (k, a, inst))
        # step 2: 0x23 / 0x24 emptied and hidden on 82/02 only
        lo = sc[1]
        self.assertEqual(sorted((d[1], d[2]) for i, f, d in lo if f in (0x204, 0x220) and i == 2 and d[1] in (A, B)),
                         [(A, 0), (A, 0), (B, 0), (B, 0)])
        self.assertFalse([d for i, f, d in lo if f in (0x204, 0x220) and i == 0])
        self.assertFalse(self.texts(lo, 0) + self.texts(lo, 2))
        # steps 4 and 10: c07 to the HUD only, nothing else but the number
        for k in (3, len(tb) - 2):
            self.assertEqual([(i, bytes(d)) for i, f, d in sc[k] if f == 0xC07], [(2, b'\x00\x26\x00\x17\x02')])
            self.assertFalse([1 for i, f, d in sc[k] if f not in (0xC07, 0x21B, 0x21D)])
        # steps 5 and 9: street, unit, distance, coding 00, on both terminals
        for k in (4, len(tb) - 3):
            for inst in (0, 2):
                self.assertEqual(self.texts(sc[k], inst), [(0x1A, 0, 'Test street'.encode('utf-16-be') + b'\x00\x00'),
                                                           (0x1C, 0, b'\x00m\x00\x00'), (0x1B, 0, b'\x006\x005\x000\x00\x00')])
        # the coding as always afterwards: step 7's route start in ISO-8859-15
        k7 = [k for k, (l, a, _) in enumerate(tb) if l == 7 and a == 'kScStart'][0]
        self.assertIn((0x1B, 1, b'0\x00'), self.texts(sc[k7], 0))
        # step 6: the HUD's panel hidden and shown
        self.assertEqual([(i, d[1], d[2]) for i, f, d in sc[5] if f == 0x204 and d[1] == F], [(2, F, 0), (2, F, 1)])
        # the end: cleared on both
        endv = [(i, d[1], d[2]) for i, f, d in sc[-1] if f == 0x204]
        for inst in (0, 2):
            self.assertIn((inst, F, 0), endv)

    def test_camera(self):
        """v1.7.13 Test: camera warning: the warning as the BMW navigation makes it on the HUD alone; one thing of ours a case; the
        number once a case (tens bars, unit squares)"""
        tb = table('kScCam')
        self.assertEqual(tb[-1][1], 'kScEnd')
        self.assertEqual(sorted({l for l, a, _ in tb if a != 'kScEnd'}), list(range(1, 29)))
        self.assertLess(sum(ms for _, _, ms in tb), 200000)
        sc, out = self.script(5, 'kScCam')
        self.assertIn('v1.7.10 test camera warning: over', '\n'.join(out))
        steps = lambda lab: [k for k, (l, a, _) in enumerate(tb) if l == lab]

        def calls(lab, act=None):
            return [c for k in steps(lab) if act is None or tb[k][1] == act for c in sc[k]]

        def marks(lab, inst):
            return [d for i, f, d in calls(lab) if f == 0x21D and i == inst and (d[2] << 8 | d[3]) >= 100 and (d[2] << 8 | d[3]) < 120]
        for lab in (1, 5, 12, 23, 28):
            t, u = divmod(lab, 10)
            for inst in (0, 2):
                self.assertEqual(len(marks(lab, inst)), t + u, (lab, inst))
        # the warning: on the HUD alone, texts 1a 1c 1b, the bar 221 ending 00, c07 twice, the texts again
        w = [(i, f, bytes(d)) for i, f, d in calls(5) if f in (0x210, 0x227, 0xC07)]
        self.assertTrue(all(i == 2 for i, f, d in w[-9:]), w)
        self.assertEqual([f for i, f, d in w if i == 2][-9:], [0x210, 0x210, 0x210, 0x227, 0xC07, 0xC07, 0x210, 0x210, 0x210])
        self.assertIn((2, 0x227, b'\x00\x35\x00\x00\x00\xdd\x00'), w)
        # case 5: nothing after the warning; case 6: the shown cell emptied on the HUD only, nothing else
        self.assertFalse(sc[steps(5)[-1]])
        x6 = sc[steps(6)[-1]]
        self.assertEqual(len(x6), 1)
        self.assertEqual((x6[0][0], x6[0][1], x6[0][2][1]), (2, 0x220, x6[0][2][1]))
        self.assertIn(x6[0][2][1], (A, B))
        # 8, 9, 10: one visibility call / one 20e on the HUD, no drawing
        for lab, f in ((8, 0x204), (9, 0x204), (10, 0x20E)):
            x = sc[steps(lab)[-1]]
            self.assertEqual([(i, ff) for i, ff, d in x], [(2, f)], lab)
        # 19, 20: in place: emptied and drawn in the cell shown (35, then 36), no visibility call, no 20e
        for lab, h in ((19, A), (20, B)):
            x = sc[steps(lab)[-1]]
            self.assertTrue(x and all(i == 2 and f in (0x220, 0x21B, 0x21D) and d[1] == h for i, f, d in x), (lab, x))
            self.assertEqual(x[0][1], 0x220)
        # 22: drawn over, not emptied
        x = sc[steps(22)[-1]]
        self.assertTrue(x and all(f in (0x21B, 0x21D) for i, f, d in x))
        # 24: the bar counted down 200 .. 0, ending 00
        bars = [bytes(d)[4:] for i, f, d in calls(24) if f == 0x227]
        self.assertEqual(bars[-5:], [b'\x00\xc8\x00', b'\x00\x96\x00', b'\x00\x64\x00', b'\x00\x32\x00', b'\x00\x00\x00'])
        # 2: the three texts in UTF-16 on both; 4: as always (ISO) on both
        for inst in (0, 2):
            self.assertEqual([c for h, c, _ in self.texts(calls(2), inst)], [0, 0, 0])
            self.assertEqual([h for h, c, _ in self.texts(calls(4), inst)], [0x1A, 0x1C, 0x1B])
            self.assertEqual([c for h, c, _ in self.texts(calls(4), inst)], [1, 1, 1])
        # the end: cleared on both
        endv = [(i, d[1], d[2]) for i, f, d in sc[-1] if f == 0x204]
        for inst in (0, 2):
            self.assertIn((inst, F, 0), endv)

    def scenes(self, *cmds):
        out = self.run_h('clock 20000', 'car6', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append([(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(cur)])
                cur = []
            else:
                cur.append(l)
        return parts

    def test_v1714_route_start_text_fix(self):
        """v1.7.14: a route's first picture: c07 to the HUD alone, then the three texts again (street, unit, distance) on both;
        not on later pictures, again after a clear, not while the HUD yields to a warning"""
        sc = self.scenes('cdraw 0', 'clock 21000', 'cdraw 1', 'cclr', 'clock 22000', 'cdraw 0', 'cclr', 'chold', 'clock 23000', 'cdraw 0')
        first = sc[0]
        c07 = [k for k, (i, f, d) in enumerate(first) if f == 0xC07]
        # v1.8.02: the session's c07 before its first text comes first, then the route's own (v1.7.14)
        self.assertEqual([(first[k][0], bytes(first[k][2])) for k in c07], [(2, b'\x00\x26\x00\x17\x02')] * 2)
        after = [(i, d[1]) for i, f, d in first[c07[-1]:] if f == 0x210]
        self.assertEqual([h for i, h in after if i == 2], [0x1A, 0x1C, 0x1B])
        self.assertEqual([h for i, h in after if i == 0], [0x1A, 0x1C, 0x1B])
        self.assertFalse([1 for i, f, d in sc[1] if f == 0xC07])
        self.assertEqual(len([1 for i, f, d in sc[3] if f == 0xC07]), 1)
        self.assertFalse([1 for i, f, d in sc[5] if f == 0xC07])

    def test_v1714_lanes_in_place_during_warning(self):
        """v1.7.14: while the HUD yields, its lane cells get no 204 / 20e: drawn in place in the cell shown, none when none shown,
        emptied only when the lanes go; the cluster's as always; after the warning as always"""
        sc = self.scenes('cdraw 0', 'chold', 'clock 21000', 'cdraw 1', 'clock 21500', 'cdraw 9', 'clock 21800', 'cdraw 2',
                         'cunhold', 'clock 22000', 'cdraw 2')
        shown = [d[1] for i, f, d in sc[0] if i == 2 and f == 0x204 and d[1] in (A, B) and d[2] == 1][-1]
        lane2 = lambda k: [(f, d[1]) for i, f, d in sc[k] if i == 2 and d[1] in (A, B)]
        x = lane2(1)
        self.assertTrue(x and all(h == shown and f in (0x220, 0x21B, 0x21D) for f, h in x), x)
        self.assertEqual(x[0], (0x220, shown))
        self.assertTrue([1 for i, f, d in sc[1] if i == 0 and f == 0x204 and d[1] in (A, B)])  # the cluster's as always
        self.assertEqual(lane2(2), [(0x220, shown)])  # lanes gone: emptied, kept shown
        x = lane2(3)
        self.assertTrue(x and all(h == shown and f in (0x220, 0x21B, 0x21D) for f, h in x), x)
        self.assertTrue([1 for f, h in lane2(4) if f == 0x204])  # after the warning: as always
        # none shown before the warning: nothing on the HUD's cells until it is over
        sc = self.scenes('cdraw 9', 'chold', 'clock 21000', 'cdraw 1')
        self.assertFalse([(f, d[1]) for i, f, d in sc[1] if i == 2 and d[1] in (A, B)])

    def test_gallery(self):
        sc, out = self.script(3, 'kScGallery')
        self.assertIn('v1.7.10 test cluster lanes: over', '\n'.join(out))
        sys.path.insert(0, str(ROOT / 'tools'))
        n = 0
        for page in range(5):
            calls = sc[page]
            self.assertEqual({i for i, f, d in calls}, {0})  # the cluster only
            vis = [(d[1], d[2]) for i, f, d in calls if f == 0x204]
            self.assertLess(vis.index((A, 1)), vis.index((B, 0)))  # 36 hidden after 35 shown
            fills = [d[2] for i, f, d in calls if f == 0x21B and d[1] == A]
            self.assertEqual(fills, [3, 4])
            n += len([1 for i, f, d in calls if f == 0x21D and d[1] == A])
        self.assertGreater(n, 35)


class LaneArt(unittest.TestCase):
    def test_lane_pictures(self):
        sys.path.insert(0, str(ROOT / 'tools'))
        sys.path.insert(0, str(ROOT / 'tools' / 'art'))
        import numpy as np
        import lanes_px
        import hud_art_px
        src = (ROOT / 'src' / 'hudart.h').read_text()
        cells = [(k, g) for k, g, _, _ in re.findall(r'\{"([^"]*)", "([^"]*)", \{(\d+), (\d+)\}\}', src)]
        self.assertEqual(len(cells), 35)
        capped = 0
        for k, g in cells:
            a = np.array(lanes_px.cell('cluster', k, g))
            self.assertEqual(a.shape, (40, 38))
            for tone in (120, 255):
                caps = hud_art_px.caps(a == tone)
                for q in caps:  # level and upright edges only, the top 3 rows, exactly the picture's pixels there
                    self.assertTrue(all(p[0] == r[0] or p[1] == r[1] for p, r in zip(q, q[1:] + q[:1])))
                    self.assertEqual(min(y for _, y in q), 0)
                    m = hud_art_px.draw_back([q], a.shape)
                    self.assertTrue((a[m] == tone).all())
                    self.assertFalse(m[3:].any())
                capped += len(caps)
        self.assertGreaterEqual(capped, 25)
        # the U-turn's outer curve: its steps from the top never grow after a step of none (the area rule's 2 px step after none)
        a = np.array(lanes_px.cell('cluster', 'u', 'u')) > 0
        rows = [np.nonzero(r)[0] for r in a]
        top = [i for i, r in enumerate(rows) if len(r)][0]
        right = [int(rows[i].max()) for i in range(top, top + 8)]
        steps = [b - c for c, b in zip(right, right[1:])]
        self.assertTrue(all(not (steps[i] == 0 and steps[i + 1] > 1) and not (steps[i] > 1 and steps[i + 1] == 0)
                            for i in range(len(steps) - 1)), steps)


if __name__ == '__main__':
    unittest.main()
