"""v1.4 (personal build) on test_hud_6wb_path.py's fake cluster: the lanes in boxes (at most 6, the inside of a long run of like lanes
as dots), coloured by the iPhone's state (5 recommended, 4 goes, 3 does not; separators 2), the cluster's lane row with boxes 40 wide
and arrows hud_lane_h high on their floor, the HUD's boxes a sixth of its width under an arrow of the rest, and a roundabout the iPhone
sends as a straight maneuver (Naver) drawn as one from its description."""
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
    else if (!strcmp(cmd, "v14")) { unsigned lr = 0, lh = 26; sscanf(line + 4, "%u %u", &lr, &lh);
      g_box1Set = {0, 0, 0, 0}; g_box1 = {0, 0, 0, 0}; g_box1Auto = false; g_laneRow = lr; g_laneH = lh;
      g_box2 = {0, 0, 120, 72}; g_box2Mode = 1; g_hostOf[1] = 0x0102; g_mirror = 1; g_mw = 120;
      const unsigned char a[7] = {0, 0x23, 1, 0, 0x1b /* 283 */ + 0, 0, 40}; unsigned char b[7]; memcpy(b, a, 7); b[3] = 1; b[4] = 0x1b;
      inject(0x82, 0, g_host, g_self, 0xC04, 0xD, b, 7); }
    else if (!strcmp(cmd, "drawls")) { int t = 0, an = 0, sd = 0, off = 0; sscanf(line + 7, "%d %d %d %n", &t, &an, &sd, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.side = sd;
      char *q = line + 7 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawPicture(0x1f, g, 0, false); drawLaneRow(g); printf("END\n"); }
    else if (!strcmp(cmd, "guidet")) { Guide g; bool ok = readGuide(g); printf("GT %d %u %d\n", ok, g.type, g.angle); }
"""


class HudV14(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v14-')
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
    def polys(out, handles):
        """(terminal, fill colour, xs, ys) of every polygon into these handles"""
        res, fill = [], {}
        for _, i, f, d in p6.Hud6wbPath.calls(out):
            h = d[0] << 8 | d[1]
            if h not in handles:
                continue
            if f == 0x21B:
                fill[(i, h)] = d[2]
            if f == 0x21D:
                k = d[5]
                res.append((i, fill.get((i, h)), [d[6 + 4 * j] << 8 | d[7 + 4 * j] for j in range(k)],
                            [d[8 + 4 * j] << 8 | d[9 + 4 * j] for j in range(k)]))
        return res

    def draw(self, lanes, row=1, lh=26, t=3):
        return self.run_h('layout6wb', 'v14 %d %d' % (row, lh), 'drawls %d 0 0 %s' % (t, lanes))

    @staticmethod
    def seps(ps, inst):
        return sorted(min(xs) for i, c, xs, ys in ps if i == inst and c == 2)

    @staticmethod
    def dots(ps, inst):
        return [(c, xs, ys) for i, c, xs, ys in ps if i == inst and c != 2 and len(xs) == 4 and max(xs) - min(xs) <= 4 and max(ys) - min(ys) <= 4]

    LANES3 = '0/1000/-90;2/0/0,90;1/0/0'

    def test_colours_by_state(self):
        ps = self.polys(self.draw(self.LANES3), (0x23,))
        cols = {c for _, c, _, _ in ps}
        self.assertEqual(cols, {2, 3, 4, 5})                                       # separators, not / way not taken, goes, recommended
        self.assertEqual(len(self.seps(ps, 0)), 4)                                  # 3 boxes: 4 edges

    def test_lane_row_boxes_and_arrow_height(self):
        for lh in (16, 26, 32):
            ps = self.polys(self.draw('1/0/0', lh=lh), (0x23,))
            ys = [y for _, c, _, y in ps if c != 2 for y in y]
            self.assertAlmostEqual(max(ys) - min(ys), lh, delta=2)                  # the arrow hud_lane_h high
            self.assertGreaterEqual(max(ys), 37)                                      # on the floor
            sy = [y for _, c, _, y in ps if c == 2 for y in y]
            self.assertEqual((min(sy), max(sy)), (12, 39))                            # the box: y 12..39 of the 40
            sx = self.seps(ps, 0)
            self.assertEqual(sx[1] - sx[0], 40)

    def test_seven_lanes_collapse_the_run(self):
        ps = self.polys(self.draw('0/1000/-90;1/0/0;1/0/0;1/0/0;1/0/0;1/0/0;0/1000/90'), (0x23,))
        self.assertEqual(len(self.seps(ps, 0)), 6)                                  # L S ... S R: 5 boxes
        d = self.dots(ps, 0)
        self.assertEqual(len(d), 3)
        self.assertEqual({c for c, _, _ in d}, {4})                                 # in the left-out lanes' colour

    def test_many_unlike_lanes_still_six(self):
        ps = self.polys(self.draw('0/1000/-90;0/1000/-90;2/0/0;1/0/0;2/0/0;1/0/0;2/0/0,90;0/1000/90'), (0x23,))
        self.assertEqual(len(self.seps(ps, 0)), 7)
        self.assertEqual({c for c, _, _ in self.dots(ps, 0)}, {5})                 # a recommended lane among those left out

    def test_hud_boxes_under_the_arrow(self):
        ps = self.polys(self.draw(self.LANES3), (0x1f, 0x20))
        hud = [(c, xs, ys) for i, c, xs, ys in ps if i == 2]
        arrow = [p for p in hud if p[0] == 4 and min(p[2]) < 40]
        self.assertTrue(arrow)
        self.assertLessEqual(max(y for _, _, ys in arrow for y in ys), 51)        # the arrow: 72 - 20 - 1
        self.assertFalse([p for p in hud if p[0] == 2])                              # v1.5: no separators on the HUD
        lanes = [p for p in hud if p[0] in (3, 4, 5) and min(p[2]) >= 51]
        self.assertTrue(lanes)                                                       # the lanes under the arrow
        lx = sorted({min(xs) // 20 for _, xs, _ in lanes})
        self.assertEqual(len(lx), 3)                                                 # three lanes, a sixth of 120 each
        own = [p for i, *p in ps if i == 0]
        self.assertTrue(own)
        self.assertFalse([p for p in own if p[0] == 2])                              # lane row on: no lanes in the cluster's picture
        ys = [y for _, _, ys in own for y in ys]
        self.assertGreater(max(ys) - min(ys), 120)                                   # its arrow fills the box

    def test_lane_row_off_cluster_boxes_in_the_picture(self):
        ps = self.polys(self.draw(self.LANES3, row=0), (0x1f, 0x20))
        self.assertFalse([p for i, *p in ps if i == 0 and p[0] == 2])                # v1.5: no separators in the picture
        # v1.5 car test: v1.3's picture again: the arrow 2/3 of 158 (105), three lanes in cells of min(53 * 11/12, 221 / 5) = 44
        lanes = [(xs, ys) for i, c, xs, ys in ps if i == 0 and c in (3, 4, 5) and min(ys) >= 158 - 44]
        self.assertTrue(lanes)                                                       # the lanes at the box's foot
        lx = sorted({(min(xs) - 44) // 44 for xs, _ in lanes})                       # centred: (221 - 3 * 44) / 2 = 44
        self.assertEqual(lx, [0, 1, 2])
        arrow = [ys for i, c, xs, ys in ps if i == 0 and min(ys) < 158 - 44]
        self.assertTrue(arrow)
        self.assertLessEqual(max(y for ys in arrow for y in ys), 106)                # the arrow in the top 2/3

    def test_v15_lane_row_switch(self):
        hud = (ROOT / 'src' / 'hud.h').read_text()
        self.assertIn('g_laneRow = readSwitch("hud_lane_row", &lr, 0) && lr ? 1 : 0;', hud)  # no file: the picture's lanes
        self.assertIn('volatile u32 g_laneH = 24;', hud)
        d = hud[hud.index('void drawBoxes('):]
        self.assertIn('if (pic)\n          continue;', d[:2000])                       # separators only in the lane row

    def guide(self, desc, t=3, idx=7):
        text = ('@routeguidance\nroute_state:n:1\nmaneuver_index:n:%d\nmaneuver_type:n:%d\nmaneuver_description::%s\n' % (idx, t, desc))
        Path(self.tmp.name, 'routeguidance').write_bytes(text.encode())
        try:
            out = self.run_h('guidet')
        finally:
            Path(self.tmp.name, 'routeguidance').unlink()
        g = [l.split() for l in out if l.startswith('GT ')][0]
        return int(g[2]), int(g[3])

    def test_roundabout_from_the_description(self):
        self.assertEqual(self.guide('회전교차로에서 직진'), (6, 0))
        self.assertEqual(self.guide('회전교차로에서 우회전'), (6, 90))
        self.assertEqual(self.guide('회전교차로에서 좌회전'), (6, -90))
        self.assertEqual(self.guide('회전교차로에서 유턴'), (19, 0))
        self.assertEqual(self.guide('회전교차로에서 2시 방향'), (6, 60))
        self.assertEqual(self.guide('회전교차로에서 10시방향'), (6, -60))
        self.assertEqual(self.guide('직진'), (3, 0))                                 # no roundabout: as sent
        self.assertEqual(self.guide('회전교차로에서 우회전', t=2), (2, 0))           # a turn the iPhone typed: as sent


if __name__ == '__main__':
    unittest.main()
