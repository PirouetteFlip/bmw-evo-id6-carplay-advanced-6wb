"""v1.2 (personal build) on test_hud_6wb_path.py's fake cluster: the lanes in the picture under the arrow on the cluster and the HUD
(hud_lane_row 0, the default), the arrow's fixed place (hud_art_big), the cluster's lane row with hud_lane_row 1 (the HUD's lanes
then in its picture only), and the test channel's "clear"."""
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
    else if (!strcmp(cmd, "art")) { g_box1 = {37, 0, 195, 158}; g_box2 = {24, 0, 96, 72}; g_box2Mode = 1; g_hostOf[1] = 0x0102; g_mirror = 1; }
    else if (!strcmp(cmd, "knobs")) { unsigned a = 0, b = 0; sscanf(line + 6, "%u %u", &a, &b); g_laneRow = a; g_artBig = b; }
    else if (!strcmp(cmd, "drawl")) { int t = 0, an = 0, off = 0; sscanf(line + 6, "%d %d %n", &t, &an, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an;
      char *q = line + 6 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawPicture(0x1f, g, 0, false); drawLaneRow(g); printf("END\n"); }
    else if (!strcmp(cmd, "cmd")) { FILE *f = fopen("/dev/shmem/carplaymenu-hudcmd", "w"); if (!f) { printf("NOSHMEM\n"); continue; }
      for (char *q = line + 4; *q; q++) fputc(*q == '|' ? '\n' : *q, f); fclose(f); runCmds(); }
"""
R = '2/90/0,90'
LANES = {1: [R], 3: ['0/1000/0', '0/1000/0', R], 5: ['0/1000/-180,-90', '0/1000/0', '0/1000/0', '0/1000/0', R],
         8: ['0/1000/-180,-90', '0/1000/-90', '0/1000/0', '0/1000/0', '0/1000/0', '0/1000/0', '2/90/90', '2/90/90']}


class HudV12(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v12-')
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

    def polys(self, knobs, n, t=2):
        out = self.run_h('layout6wb', 'art', 'size 23 283 40 0', 'knobs ' + knobs, 'drawl %d 0 %s' % (t, ';'.join(LANES.get(n, []))))
        res = []
        for _, i, f, d in p6.Hud6wbPath.calls(out):
            if f != 0x21D:
                continue
            k = d[5]
            xs = [d[6 + 4 * j] << 8 | d[7 + 4 * j] for j in range(k)]
            ys = [d[8 + 4 * j] << 8 | d[9 + 4 * j] for j in range(k)]
            res.append((i, d[:2], d[2] << 8 | d[3], xs, ys))
        return res

    def test_lanes_in_the_picture_on_both_terminals(self):
        for n in (1, 3, 5, 8):
            ps = self.polys('0 0', n)
            self.assertFalse([p for p in ps if p[1] == b'\x00\x23'], n)                       # nothing in the lane row
            for inst, W, H, arrowH in ((0, 221, 158, 106), (2, 120, 72, 48)):
                mine = [p for p in ps if p[0] == inst and p[1] == b'\x00\x1f']
                self.assertTrue(mine, (n, inst))
                for _, _, item, xs, ys in mine:
                    self.assertLess(item, 128)                                               # the marker bits never reach a terminal
                    self.assertTrue(0 <= min(xs) and max(xs) <= W and max(ys) <= H, (n, inst, xs, ys))
                arrow = [p for p in mine if p[2] == 0][0]
                self.assertLessEqual(max(arrow[4]), arrowH, (n, inst))                       # the arrow at the top
                lanes = [p for p in mine if p[2] > 0]
                self.assertTrue(lanes, (n, inst))
                self.assertGreater(min(min(p[4]) for p in lanes), arrowH - 8, (n, inst))     # the lanes under it

    def test_arrow_keeps_its_place_without_lanes(self):
        a = [p for p in self.polys('0 0', 0) if p[0] == 0 and p[2] == 0][0]
        b = [p for p in self.polys('0 0', 3) if p[0] == 0 and p[2] == 0][0]
        self.assertEqual((a[3], a[4]), (b[3], b[4]))
        big = [p for p in self.polys('0 1', 0) if p[0] == 0 and p[2] == 0][0]                # hud_art_big: the whole box
        self.assertGreater(max(big[4]), 120)

    def test_lane_row_switch(self):
        ps = self.polys('1 0', 3)
        self.assertTrue([p for p in ps if p[0] == 0 and p[1] == b'\x00\x23'])                # the cluster's lanes in its row
        self.assertFalse([p for p in ps if p[0] == 2 and p[1] == b'\x00\x23'])               # not copied to the HUD's row
        self.assertEqual([p[2] for p in ps if p[0] == 0 and p[1] == b'\x00\x1f'], [0])       # the cluster's picture: the arrow
        self.assertGreater(len([p for p in ps if p[0] == 2 and p[1] == b'\x00\x1f']), 1)     # the HUD's: arrow and lanes

    def test_clear(self):
        out = self.run_h('layout6wb', 'cmd clear 35 36')
        if 'NOSHMEM' in out:
            self.skipTest('/dev/shmem not writable')
        rm = [d[:2] for _, i, f, d in p6.Hud6wbPath.calls(out) if f == 0x220]
        self.assertEqual(rm, [b'\x00\x23', b'\x00\x24'])
        out = self.run_h('layout6wb', 'art', 'cmd @2|clear')
        rm = [(i, d[:2]) for _, i, f, d in p6.Hud6wbPath.calls(out) if f == 0x220]
        self.assertEqual(len(rm), 2)                       # v1.5: the picture buffers only (no map2 cells known), never 1..63
        self.assertTrue(all(i == 2 for i, _ in rm))

    def test_v1502_lanebandcolors_and_lanes678(self):
        # v1.5.02 test builds (menu Tests > HUD lane band colours / Show 6-8 lanes)
        out = self.run_h('layout6wb', 'art', 'cmd lanebandcolors')
        if 'NOSHMEM' in out:
            self.skipTest('/dev/shmem not writable')
        cs = [(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(out)]
        for h in (b'\x00\x23', b'\x00\x24'):
            self.assertTrue([c for c in cs if c[0] == 2 and c[1] == 0xc04 and c[2][:2] == h])                 # size asked
            self.assertTrue([c for c in cs if c[0] == 2 and c[1] == 0x220 and c[2][:2] == h])                 # emptied
            cols = [c[2][2] for c in cs if c[0] == 2 and c[1] == 0x21b and c[2][:2] == h]
            self.assertEqual(cols, list(range(32)))                                                            # colours 0..31
            rects = [c[2] for c in cs if c[0] == 2 and c[1] == 0x21d and c[2][:2] == h]
            self.assertEqual(len(rects), 32)                                                                   # one each
            xs = [int.from_bytes(r[6:8], 'big') for r in rects]
            self.assertEqual(xs, sorted(xs))                                                                   # side by side
            self.assertTrue([c for c in cs if c[0] == 2 and c[1] == 0x204 and c[2] == h + b'\x01'])           # shown
        self.assertFalse([c for c in cs if c[0] == 0 and c[1] in (0x21d, 0x220)])                              # not the cluster
        out = self.run_h('layout6wb', 'cmd lanes678')
        self.assertTrue(any('test lanes678: 6, 7 and 8 made-up lanes' in l for l in out), out)
        out = self.run_h('layout6wb', 'cmd arrows')                                                            # v1.5.01's: gone
        self.assertFalse(any('test arrows' in l for l in out), out)


if __name__ == '__main__':
    unittest.main()
