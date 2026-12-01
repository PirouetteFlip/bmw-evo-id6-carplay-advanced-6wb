"""v1.4 (personal build) on test_hud_6wb_path.py's fake cluster: the lanes in boxes coloured by the iPhone's state (5 recommended,
4 goes, 3 does not), the HUD's boxes under the arrow, and a roundabout the iPhone sends as a straight maneuver (Naver) drawn as one from
its description. v1.5: the lanes only in the picture (the cluster's lane row, its separators, dots and hud_lane_h are gone), up to 8."""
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
    else if (!strcmp(cmd, "v14")) {
      g_box1Set = {0, 0, 0, 0}; g_box1 = {0, 0, 0, 0}; g_box1Auto = false;
      g_box2 = {0, 0, 120, 72}; g_box2Mode = 1; g_hostOf[1] = 0x0102; g_mirror = 1; g_mw = 120; }
    else if (!strcmp(cmd, "drawls")) { int t = 0, an = 0, sd = 0, off = 0; sscanf(line + 7, "%d %d %d %n", &t, &an, &sd, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.side = sd;
      char *q = line + 7 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawPicture(0x1f, g, 0, false); printf("END\n"); }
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

    def draw(self, lanes, t=3):
        return self.run_h('layout6wb', 'v14', 'drawls %d 0 0 %s' % (t, lanes))

    @staticmethod
    def dots(ps, inst):
        return [(c, xs, ys) for i, c, xs, ys in ps if i == inst and len(xs) == 4 and max(xs) - min(xs) <= 4 and max(ys) - min(ys) <= 4]

    LANES3 = '0/1000/-90;2/0/0,90;1/0/0'

    def test_colours_by_state(self):
        ps = self.polys(self.draw(self.LANES3), (0x1f, 0x20))
        lanes = [c for i, c, xs, ys in ps if i == 0 and min(ys) >= 158 - 44]
        self.assertEqual(set(lanes), {3, 4, 5})                                     # not / way not taken, goes, recommended
        self.assertFalse([p for p in ps if p[1] == 2])                              # no separators anywhere

    def test_v15_no_lane_row(self):
        # the cluster's lane row (0x23 / 0x24) is never drawn or touched, whatever the old switches say
        Path(self.tmp.name, 'hud_lane_row').write_text('1\n')
        Path(self.tmp.name, 'hud_lane_h').write_text('20\n')
        try:
            out = self.run_h('layout6wb', 'v14', 'drawls 3 0 0 ' + self.LANES3)
        finally:
            Path(self.tmp.name, 'hud_lane_row').unlink()
            Path(self.tmp.name, 'hud_lane_h').unlink()
        self.assertFalse([d for _, i, f, d in p6.Hud6wbPath.calls(out) if (d[0] << 8 | d[1]) in (0x23, 0x24)])
        own = [ys for i, c, xs, ys in self.polys(out, (0x1f, 0x20)) if i == 0 and min(ys) >= 158 - 44]
        self.assertTrue(own)                                                         # the lanes in the cluster's picture
        hud = (ROOT / 'src' / 'hud.h').read_text()
        code = '\n'.join(l.split('//')[0] for l in hud.splitlines())               # comments left out
        self.assertNotIn('hud_lane_row', code)
        self.assertNotIn('hud_lane_h', code)

    def test_eight_lanes_all_drawn(self):
        ps = self.polys(self.draw('0/1000/-90;1/0/0;1/0/0;1/0/0;1/0/0;1/0/0;1/0/0;0/1000/90'), (0x1f, 0x20))
        self.assertFalse(self.dots(ps, 0))                                           # no "..." any more
        lanes = [xs for i, c, xs, ys in ps if i == 0 and min(ys) >= 158 - 44]
        cell = 27                                                                    # 8 lanes: 221 / 8
        self.assertEqual(len({(min(xs) - (221 - 8 * cell) // 2) // cell for xs in lanes}), 8)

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

    def test_cluster_boxes_in_the_picture(self):
        ps = self.polys(self.draw(self.LANES3), (0x1f, 0x20))
        self.assertFalse([p for i, *p in ps if i == 0 and p[0] == 2])                # v1.5: no separators in the picture
        # v1.5 car test: v1.3's picture again: the arrow 2/3 of 158 (105), three lanes in cells of min(53 * 11/12, 221 / 5) = 44
        lanes = [(xs, ys) for i, c, xs, ys in ps if i == 0 and c in (3, 4, 5) and min(ys) >= 158 - 44]
        self.assertTrue(lanes)                                                       # the lanes at the box's foot
        lx = sorted({(min(xs) - 44) // 44 for xs, _ in lanes})                       # centred: (221 - 3 * 44) / 2 = 44
        self.assertEqual(lx, [0, 1, 2])
        arrow = [ys for i, c, xs, ys in ps if i == 0 and min(ys) < 158 - 44]
        self.assertTrue(arrow)
        self.assertLessEqual(max(y for ys in arrow for y in ys), 106)                # the arrow in the top 2/3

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
