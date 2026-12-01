"""v1.1 (personal build) on test_hud_6wb_path.py's fake cluster: during the speed camera warning only the HUD copies (82/02) wait,
the cluster (82/00) gets the texts; the new pictures (hudart.h) mapped from 1/16 units into hud_box_1 / hud_box_2 and the lane row."""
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
    else if (!strcmp(cmd, "drawt")) { int t=0,an=0,nl=0; sscanf(line+6, "%d %d %d", &t, &an, &nl);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.nl = nl;
      for (int i = 0; i < nl; i++) { g.lanes[i].status = i == 1 ? 2 : 0; g.lanes[i].hl = i == 1 ? -90 : 1000; g.lanes[i].na = 2; g.lanes[i].ang[0] = -90; g.lanes[i].ang[1] = 0; }
      g_box1.x1 = 195; drawPicture(0x1f, g, 0, false); drawLaneRow(g); printf("END\n"); }
    else if (!strcmp(cmd, "lanes")) { static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = 3;
      char *q = line + 6; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawLaneRow(g); printf("END\n"); }
    else if (!strcmp(cmd, "mirror")) { g_hostOf[1] = 0x0102; g_mirror = 1; }
    else if (!strcmp(cmd, "bar")) { unsigned v = (unsigned)strtoul(line + 4, 0, 10); unsigned char d[6] = {0,0x2b,0,0,(unsigned char)(v>>8),(unsigned char)v}; inject(0x82, 0, 0x0101, 0x2001, 0x227, 0xD, d, 6); printf("HELD %d MH %04x\n", held(), mirrorHost()); }
    else if (!strcmp(cmd, "text")) { setText(hDist, line + 5); }
    else if (!strcmp(cmd, "size")) { unsigned hh=0,w=0,ht=0,ins=0; sscanf(line+5, "%x %u %u %u", &hh,&w,&ht,&ins); const unsigned char a[7]={0,(unsigned char)hh,1,(unsigned char)(w>>8),(unsigned char)w,(unsigned char)(ht>>8),(unsigned char)ht}; inject(0x82,(unsigned char)ins,g_host,g_self,0xC04,0xD,a,7); }
"""


class HudV11(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v11-')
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

    def test_warning_holds_the_hud_copies_only(self):
        out = self.run_h('model 2', 'detect', 'mirror', 'clock 1000', 'text 300', 'bar 400', 'clock 1500', 'text 200', 'bar 0',
                         'clock 1600', 'text 100', 'clock 9000', 'text 50')
        texts = [i for _, i, f, d in p6.Hud6wbPath.calls(out) if f == 0x210]
        self.assertEqual(texts, [0, 2, 0, 0, 0, 2])          # 300 both; 200 and 100 the cluster only; 50 both again
        self.assertIn('HELD 1 MH 0000', out)

    def test_new_pictures_mapped_into_both_boxes(self):
        Path(self.tmp.name, 'hud_lane_row').write_text('1\n')                # v1.2: the v1.1 way (lanes in the cluster's lane row)
        Path(self.tmp.name, 'hud_box_1').write_text('37 0 195 158\n')       # v1.5.02: the car's box (the fitted arrows fill it)
        try:
            out = self.run_h('switches', 'layout6wb', 'art', 'size 23 283 40 0', 'drawt 2 0 3')
        finally:
            Path(self.tmp.name, 'hud_lane_row').unlink()
            Path(self.tmp.name, 'hud_box_1').unlink()
        polys = [(i, d) for _, i, f, d in p6.Hud6wbPath.calls(out) if f == 0x21D]
        self.assertTrue([1 for i, d in polys if d[:2] == b'\x00\x1f'] and [1 for i, d in polys if d[:2] == b'\x00\x23'])
        for i, d in polys:
            self.assertFalse(d[2] & 0x40)                    # the marker bit never reaches a terminal
            k = d[5]
            xs = [d[6 + 4 * j] << 8 | d[7 + 4 * j] for j in range(k)]
            ys = [d[8 + 4 * j] << 8 | d[9 + 4 * j] for j in range(k)]
            if d[:2] == b'\x00\x23':
                if i == 0:
                    self.assertTrue(4 <= min(xs) and max(xs) <= 280 and 1 <= min(ys) and max(ys) <= 39, (xs, ys))
            elif i == 0:
                self.assertTrue(37 <= min(xs) and max(xs) <= 195 and max(ys) <= 158, (xs, ys))   # hud_box_1 "37 0 195 158"
            elif d[3] == 0:                                                     # v1.2: the arrow; the HUD's lanes span its plane
                self.assertTrue(24 <= min(xs) and max(xs) <= 96 and max(ys) <= 72, (xs, ys))     # hud_box_2 "24 0 96 72"


if __name__ == '__main__':
    unittest.main()
