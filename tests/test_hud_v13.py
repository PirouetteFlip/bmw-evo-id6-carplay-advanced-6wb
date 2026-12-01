"""v1.3 (personal build) on test_hud_6wb_path.py's fake cluster: the new pictures on every 6WB by default. The cluster's box without
hud_box_1 (the plane's largest square, centred) or kept inside the plane, hud_box_2 "full", left-hand traffic (mirrored), the removed
switches ignored, hud_art 0, the cluster refusing the new pictures (the old ones then), and rghook.c's log kept to half the free
space."""
import importlib.util
import os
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
    else if (!strcmp(cmd, "v13")) { int a = 0, b = 0, c = 0, d = 0, m = 1; sscanf(line + 4, "%d %d %d %d %d", &a, &b, &c, &d, &m);
      g_box1Set = {a, b, c, d}; g_box1 = {0, 0, 0, 0}; g_box1Auto = false;
      g_box2 = {24, 0, 96, 72}; g_box2Mode = m; g_hostOf[1] = 0x0102; g_mirror = 1; }
    else if (!strcmp(cmd, "drawls")) { int t = 0, an = 0, sd = 0, off = 0; sscanf(line + 7, "%d %d %d %n", &t, &an, &sd, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.side = sd;
      char *q = line + 7 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawPicture(0x1f, g, 0, false); printf("END\n"); }
    else if (!strcmp(cmd, "bar")) { unsigned v = (unsigned)strtoul(line + 4, 0, 10); unsigned char d[6] = {0,0x2b,0,0,(unsigned char)(v>>8),(unsigned char)v};
      inject(0x82, 0, 0x0101, 0x2001, 0x227, 0xD, d, 6); printf("WAITALL %d\n", waitAll(held())); }
    else if (!strcmp(cmd, "mirror")) { g_hostOf[1] = 0x0102; g_mirror = 1; }
    else if (!strcmp(cmd, "refusepoly")) { const unsigned char a[4] = {0, 0x1f, 0, 0}; for (int i = 0; i < 4; i++)
      inject(0x82, 0, g_host, g_self, 0x21D, 0xF, a, 4); }
    else if (!strcmp(cmd, "takepoly")) { const unsigned char a[4] = {0, 0x1f, 0, 0}; for (int i = 0; i < 40; i++)
      inject(0x82, 0, g_host, g_self, 0x21D, 0xD, a, 4); }
"""


class HudV13(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v13-')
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
    def polys(out):
        res = []
        for _, i, f, d in p6.Hud6wbPath.calls(out):
            if f != 0x21D:
                continue
            k = d[5]
            xs = [d[6 + 4 * j] << 8 | d[7 + 4 * j] for j in range(k)]
            ys = [d[8 + 4 * j] << 8 | d[9 + 4 * j] for j in range(k)]
            res.append((i, d[2] << 8 | d[3], xs, ys))
        return res

    def draw(self, box='0 0 0 0 1', t=2, angle=0, side=0, lanes='', pre=()):
        return self.run_h('layout6wb', 'v13 ' + box, *pre, 'drawls %d %d %d %s' % (t, angle, side, lanes))

    @staticmethod
    def extent(ps, inst):
        xs = [x for i, _, a, _ in ps if i == inst for x in a]
        ys = [y for i, _, _, b in ps if i == inst for y in b]
        return min(xs), min(ys), max(xs), max(ys)

    def new_pictures(self, out):
        return [l for l in out if 'v1.3: new pictures' in l and 'old' not in l]

    def test_no_box_1_the_largest_square_centred(self):
        out = self.draw()
        self.assertTrue([l for l in out if 'new pictures in (31,0)-(189,158) of the 221 x 158 plane (automatic: no hud_box_1)' in l], out)
        self.assertTrue(self.new_pictures(out))
        x0, y0, x1, y1 = self.extent(self.polys(out), 0)
        self.assertTrue(31 <= x0 and 0 <= y0 and x1 <= 189 and y1 <= 158, (x0, y0, x1, y1))
        self.assertGreater(x1 - x0, 40)                                                      # the new arrow, at the cluster's size

    def test_the_cluster_s_own_size_decides_the_square(self):
        out = self.run_h('layout6wb', 'v13 0 0 0 0 1', 'refuse 0', 'drawls 2 0 0 ')
        self.assertTrue([l for l in out if 'of the 221 x 158 plane' in l])
        out = self.run_h('layout6wb', 'v13 0 0 0 0 1', 'detect', 'drawls 2 0 0 ')           # the fake answers 0x1F's size
        self.assertTrue([l for l in out if 'v1.3: new pictures in' in l], out)

    def test_box_1_kept_inside_the_plane(self):
        out = self.draw('20 -0 400 300 1')
        self.assertTrue([l for l in out if 'new pictures in (20,0)-(221,158)' in l and 'kept inside the plane' in l], out)
        x0, y0, x1, y1 = self.extent(self.polys(out), 0)
        self.assertTrue(20 <= x0 and x1 <= 221 and y1 <= 158, (x0, y0, x1, y1))
        out = self.draw('37 0 195 158 1')                                                    # the owner's box: as it is
        self.assertTrue([l for l in out if 'new pictures in (37,0)-(195,158)' in l and '(switch hud_box_1)' in l], out)
        out = self.draw('300 200 400 300 1')                                                 # nothing of it inside: automatic
        self.assertTrue([l for l in out if 'too little inside the plane' in l], out)

    def test_box_2_full_draws_the_new_pictures_on_both(self):
        out = self.draw('37 0 195 158 2')
        self.assertTrue(self.new_pictures(out))
        ps = self.polys(out)
        own = [(a, b) for i, _, a, b in ps if i == 0]
        copies = [(a, b) for i, _, a, b in ps if i == 2]
        self.assertTrue(own and own == copies)                                                # the copies as the cluster's own

    def test_left_hand_traffic_mirrors_the_u_turn(self):
        rh = self.extent(self.polys(self.draw('37 0 195 158 1', t=4)), 0)
        lh = self.extent(self.polys(self.draw('37 0 195 158 1', t=4, side=1)), 0)
        mid2 = 37 + 195
        self.assertLessEqual(abs((rh[0] + lh[2]) - mid2), 2, (rh, lh))                       # mirrored about the box's middle
        self.assertLessEqual(abs((rh[2] + lh[0]) - mid2), 2, (rh, lh))
        rp = self.polys(self.draw('37 0 195 158 1', t=4))
        lp = self.polys(self.draw('37 0 195 158 1', t=4, side=1))
        self.assertEqual(len(rp), len(lp))
        for (i, _, rx, ry), (j, _, lx, ly) in zip(rp, lp):                                   # each polygon point for point
            if i == 0:
                # v1.5.02: the fitted U-turn's head is 1.3x; its clean-up rounds one corner on each side apart (<= 3 px)
                self.assertTrue(all(abs(a + b - mid2) <= 3 for a, b in zip(rx, lx)), (rx, lx))
                self.assertTrue(all(abs(a - b) <= 3 for a, b in zip(ry, ly)), (ry, ly))
        self.assertNotEqual(rp, lp)
        out = self.draw('37 0 195 158 1', t=1, side=1)                                       # a left turn stays a left turn
        self.assertEqual(self.polys(out), self.polys(self.draw('37 0 195 158 1', t=1)))
        self.assertFalse([l for l in out if 'old pictures' in l])

    def test_left_hand_roundabout_number_not_mirrored(self):
        rh = self.polys(self.draw('37 0 195 158 1', t=33, angle=90))
        lh = self.polys(self.draw('37 0 195 158 1', t=33, angle=-90, side=1))
        self.assertEqual(len(rh), len(lh))
        self.assertNotEqual(rh, lh)

    def test_left_hand_lanes_keep_their_order(self):
        lanes = '0/1000/-180;0/1000/0;2/90/90'
        lh = self.polys(self.draw('37 0 195 158 1', t=2, side=1, lanes=lanes))
        rh = self.polys(self.draw('37 0 195 158 1', t=2, side=0, lanes=lanes))
        self.assertEqual(len([p for p in lh if p[0] == 0]), len([p for p in rh if p[0] == 0]))
        # the U-turn lane is the leftmost on both, its drawing mirrored in its cell
        self.assertNotEqual(lh, rh)

    def test_removed_switches_are_ignored(self):
        d = Path(self.tmp.name)
        for name in ('hud_fill', 'hud_blink', 'hud_convex'):
            (d / name).write_text('1\n')
        try:
            out = self.run_h('switches', 'layout6wb', 'v13 0 0 0 0 1', 'drawls 2 0 0 ')
        finally:
            for name in ('hud_fill', 'hud_blink', 'hud_convex'):
                (d / name).unlink()
        for name in ('hud_fill', 'hud_blink', 'hud_convex'):
            self.assertTrue([l for l in out if 'switch %s ignored' % name in l], name)
        self.assertTrue(self.new_pictures(out))

    def test_hud_art_0_gives_the_old_pictures_and_says_why(self):
        d = Path(self.tmp.name)
        (d / 'hud_art').write_text('0\n')
        try:
            out = self.run_h('switches', 'layout6wb', 'v13 0 0 0 0 1', 'drawls 2 0 0 ')
        finally:
            (d / 'hud_art').unlink()
        self.assertTrue([l for l in out if 'v1.3: old pictures: switch hud_art 0' in l], out)
        self.assertFalse([p for p in self.polys(out) if p[0] == 0 and p[1] & 0x4000])

    def test_not_6wb_says_why(self):
        out = self.run_h('v13 0 0 0 0 1', 'drawls 2 0 0 ')
        self.assertTrue([l for l in out if 'v1.3: old pictures: not the 6WB layout' in l], out)

    def test_refused_new_pictures_fall_back_to_the_old(self):
        out = self.run_h('layout6wb', 'v13 37 0 195 158 1', 'drawls 2 0 0 ', 'refusepoly', 'drawls 1 0 0 ')
        self.assertTrue([l for l in out if 'new picture calls refused' in l and 'old pictures from now on' in l], out)
        self.assertTrue([l for l in out if 'v1.3: old pictures: the cluster or the HUD refused' in l], out)
        out = self.run_h('layout6wb', 'v13 37 0 195 158 1', 'drawls 2 0 0 ', 'takepoly', 'refusepoly', 'drawls 1 0 0 ')
        self.assertFalse([l for l in out if 'old pictures from now on' in l])                # mostly taken: kept

    def test_one_terminal_waits_whole_for_the_camera(self):
        out = self.run_h('model 2', 'detect', 'clock 1000', 'bar 400', 'clock 1500', 'bar 300')     # no copies: a 6WA, MINI
        self.assertEqual([l for l in out if l.startswith('WAITALL')], ['WAITALL 1', 'WAITALL 1'])
        self.assertEqual(len([l for l in out if 'the whole CarPlay drawing waits' in l]), 1)     # said once a warning
        out = self.run_h('model 2', 'detect', 'mirror', 'clock 1000', 'bar 400')                  # 6WB + HUD: the cluster goes on
        self.assertIn('WAITALL 0', out)
        out = self.run_h('model 2', 'detect', 'clock 1000', 'bar 0')                              # no warning
        self.assertIn('WAITALL 0', out)


class RghookLogRoom(unittest.TestCase):
    """rghook.c: the log keeps to half the free space (RGHOOK_FREE_KB stands in for statvfs)."""

    def test_limit(self):
        if not shutil.which('clang'):
            raise unittest.SkipTest('clang not found')
        with tempfile.TemporaryDirectory(prefix='rg-room-') as t:
            src = Path(t, 'm.c')
            src.write_text(r'''#include "rghook.c"
extern int open(const char *, int, ...); extern int close(int); extern long write(int, const void *, unsigned long);
extern long read(int, void *, unsigned long); extern int unlink(const char *);
static int h_open(const char *p, int f, ...) { return f ? open(p, 01 | 0100 | 01000, 0644) : open(p, 0); }
static long h_write(int fd, const void *b, size_t n) {   /* libc's own: rghook.c's write() is the hook */
  static long (*w)(int, const void *, size_t); if (!w) w = (long (*)(int, const void *, size_t))dlsym((void *)-1l, "write");
  return w(fd, b, n); }
static long h_read(int fd, void *b, size_t n) { return 0; }
int main(void) {
  r_open = h_open; r_write = (long (*)(int, const void *, size_t))h_write; r_read = (long (*)(int, void *, size_t))h_read;
  r_close = close; r_unlink = unlink; inited = 1; logfd = -2;
  for (int i = 0; i < 2000; i++) log_text("0123456789012345678901234567890123456789\n");
  return 0;
}
''')
            exe = Path(t, 'm')
            r = subprocess.run(['clang', '-w', '-I', str(ROOT / 'src'), '-o', str(exe), str(src), '-ldl'], capture_output=True, text=True)
            if r.returncode:
                self.skipTest('rghook.c does not build here: ' + r.stderr[-300:])
            log = Path(t, 'rg.log')
            env = dict(os.environ, RGHOOK_LOG=str(log), RGHOOK_CFG=t, RGHOOK_FREE_KB='40')
            subprocess.run([str(exe)], env=env, timeout=30)
            text = log.read_text()
            self.assertIn('rghook: v1.3: log limited to 20 KB this session (half the 40 KB free)', text)
            self.assertLessEqual(len(text), 20 * 1024 + 200)
            env['RGHOOK_FREE_KB'] = '1000000'                                                # plenty of room: as before
            log.unlink()
            subprocess.run([str(exe)], env=env, timeout=30)
            self.assertNotIn('limited', log.read_text())


if __name__ == '__main__':
    unittest.main()
