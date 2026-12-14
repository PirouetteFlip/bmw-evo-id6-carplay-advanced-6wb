"""v1.6 (personal build): the pictures drawn at each terminal's own pixels (src/hudartpx.h, tools/hud_art_px.py) on
test_hud_6wb_path.py's fake cluster. v1.7.06 (the menu's car type 6WB, "lc"): the arrow the whole box, 158 px (the cluster) or 72 px
(the HUD), exactly the bitmap tools/art/turn_px.py drew; the lanes in the lane cells (0x23 / 0x24): the cluster's exactly
tools/art/lanes_px.py's cells (40 rows), the HUD's one way a lane (lanes_px 'h17') by the owner's rules; every other size and the
switch hud_px 0 keep the scaled drawing; another car type keeps the lanes in the picture."""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools' / 'art'))
sys.path.insert(0, str(ROOT / 'tools'))
import lanes_px  # noqa: E402
import turn_px  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tests' / (name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


p6 = load('test_hud_6wb_path')
v14 = load('test_hud_v14')
EXTRA = v14.EXTRA + r"""
    else if (!strcmp(cmd, "pxask")) { pixelTest(); runCmds(); pxTestStep(); printf("END\n"); }
    else if (!strcmp(cmd, "pxstep")) { pxTestStep(); printf("END\n"); }
    else if (!strcmp(cmd, "barask")) { barTest(); runCmds(); barTestStep(); printf("END\n"); }
    else if (!strcmp(cmd, "barstep")) { barTestStep(); printf("END\n"); }
    else if (!strcmp(cmd, "lc")) { g_car = kCar6wbHud; }
    else if (!strcmp(cmd, "drawlc")) { int t = 0, an = 0, sd = 0, off = 0; sscanf(line + 7, "%d %d %d %n", &t, &an, &sd, &off);
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = t; g.angle = an; g.side = sd;
      char *q = line + 7 + off; int i = 0;
      while (*q && i < 8) { Lane &L = g.lanes[i]; L.status = (unsigned)strtol(q, &q, 10); q++; L.hl = (int)strtol(q, &q, 10); q++;
        L.na = 0; while (*q && *q != ';') { L.ang[L.na++] = (int)strtol(q, &q, 10); if (*q == ',') q++; } if (*q == ';') q++; i++; }
      g.nl = i; drawPicture(0x1f, g, 0, false); laneCellDraw(g); printf("END\n"); }
    else if (!strcmp(cmd, "box2")) { int a, b, c, d; sscanf(line + 5, "%d %d %d %d", &a, &b, &c, &d); g_box2 = {a, b, c, d}; }
    else if (!strcmp(cmd, "hsize")) { unsigned w, h; sscanf(line + 6, "%u %u", &w, &h); g_mw = (u16)w; g_mh = (u16)h; }
"""
WHITE, GREY = 4, 3
LANES3 = '0/1000/-90;2/0/0,90;1/0/0'      # left (does not go), straight + right (recommended: straight), straight (goes)
CELLS3 = [('l', '', 0), ('ls~', 's', 2), ('s', 's', 1)]


def crop(im):
    return im.crop(im.getbbox()) if im.getbbox() else im


def same(a, b):
    a, b = crop(a), crop(b)
    return a.size == b.size and a.tobytes() == b.tobytes()


class HudV16Px(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v16-')
        d = Path(cls.tmp.name)
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        (d / 'h.cpp').write_text(h.replace(anchor, EXTRA + anchor, 1))
        cls.exe = d / 'h'
        (d / 'hud_px').write_text('1\n')   # v1.6.02: the pixel pictures are off unless switched on
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s/routeguidance"' % d, '-DHUD_CMD="%s/hudcmd"' % d,
                        '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def draw(self, t, angle=0, side=0, lanes='', pre=(), off=False):
        if off:   # the switch hud_px 0, read as the worker does at its start
            Path(self.tmp.name, 'hud_px').write_text('0\n')
        try:
            out = self.run_h('layout6wb', 'switches', 'v14', 'lc', *pre, 'drawlc %d %d %d %s' % (t, angle, side, lanes))
        finally:
            if off:
                Path(self.tmp.name, 'hud_px').write_text('1\n')
        return v14.HudV14.polys(out, (0x1f, 0x20)), out

    def lanes(self, lanes, t=3, angle=0, side=0, pre=()):
        """v1.7.06: the lane cells' polygons (inst, colour, xs, ys) and the calls"""
        out = self.run_h('layout6wb', 'switches', 'v14', 'lc', *pre, 'drawlc %d %d %d %s' % (t, angle, side, lanes))
        return v14.HudV14.polys(out, (0x23, 0x24)), out

    @staticmethod
    def raster(ps, inst, top=None, bottom=None):
        """the polygons of one terminal as the pixel pictures mean them: corners on pixels, the outline's pixels included"""
        im = Image.new('L', (260, 170), 0)
        d = ImageDraw.Draw(im)
        for i, c, xs, ys in ps:
            if i != inst or (top is not None and min(ys) < top) or (bottom is not None and max(ys) >= bottom):
                continue
            d.polygon(list(zip(xs, ys)), fill=c, outline=c)
        return im

    @staticmethod
    def want(im):
        return im.point(lambda v: WHITE if v == 255 else GREY if v else 0)

    def test_arrows_are_the_drawn_bitmaps(self):
        for t, (kind, mir) in ((3, ('straight', 0)), (2, ('right', 0)), (1, ('right', 1)), (4, ('uturn', 0)), (48, ('sharp', 0)),
                               (14, ('keep', 0)), (8, ('exit', 0)), (9, ('onramp', 0)), (10, ('dest', 0)), (15, ('ferry', 0))):
            ps, _ = self.draw(t)
            for inst, size in ((0, 'cluster'), (2, 'hud')):
                self.assertTrue(same(self.raster(ps, inst), self.want(turn_px.pic(size, kind, bool(mir)))), (t, kind, size))

    def test_v1605_no_polygon_sent_twice(self):
        # v1.6.05: a slot repeated only to keep the counts equal is not sent to that terminal again (the pixels are the same: above)
        for t, lanes in ((2, LANES3), (29, ''), (4, ''), (3, ';'.join(['1/0/0'] * 5))):
            ps, _ = self.draw(t, angle=90 if t == 29 else 0, lanes=lanes)
            for inst in (0, 2):
                mine = [(c, tuple(xs), tuple(ys)) for i, c, xs, ys in ps if i == inst]
                self.assertTrue(mine, (t, inst))
                self.assertFalse([1 for a, b in zip(mine, mine[1:]) if a == b], (t, inst))

    def test_straight_head_is_its_own_mirror_image(self):
        ps, _ = self.draw(3)
        for inst in (0, 2):
            im = crop(self.raster(ps, inst))
            self.assertEqual(im.tobytes(), im.transpose(Image.FLIP_LEFT_RIGHT).tobytes())

    def test_arrow_place(self):
        # v1.7.06: the arrow takes the whole box: the cluster's 158 (auto box 31..189 of 221), the HUD's 72 (24..96 of 120)
        ps, _ = self.draw(2)
        x0, y0, x1, y1 = self.raster(ps, 0).getbbox()
        self.assertLessEqual(y1, 158)
        self.assertGreater(y1 - y0, 105)
        x0, y0, x1, y1 = self.raster(ps, 2).getbbox()
        self.assertLessEqual(y1, 72)
        self.assertGreater(y1 - y0, 48)
        self.assertTrue(24 <= x0 and x1 <= 96, (x0, x1))

    def lane_row(self, size, pitch, rec=False, cells=CELLS3):
        # v1.7.07: with a recommended lane its way alone bright (4), every other way dark (3); without one the ways to take bright.
        # v1.9.16 (the owner, 2026-12-14 17:08): the ways to take of the lanes that can be taken bright too, recommended or not
        P = lanes_px.SIZES[size]
        im = Image.new('L', (300, 170), 0)
        for i, (k, g, st) in enumerate(cells):
            c = lanes_px.cell(size, k, g)
            col = 4 if st else 3
            c = c.point(lambda v: 0 if not v else GREY if not st or (g and v == 120) else col)
            im.paste(c, (i * pitch + (pitch - P['W']) // 2, 0))
        return im

    def simple_row(self, ways, pitch=22):
        """the HUD's lane cell: one way a lane (lanes_px 'h17', cropped), (way, colour) per lane, a lane every pitch px"""
        im = Image.new('L', (300, 170), 0)
        for i, (w, col) in enumerate(ways):
            c = lanes_px.cell('h17', 'l' if w == 'r' else w, 'l' if w == 'r' else w)
            if w == 'r':
                c = c.transpose(Image.FLIP_LEFT_RIGHT)
            c = crop(c)
            im.paste(c.point(lambda v: col if v else 0), (i * pitch + (pitch - c.width) // 2, 0))
        return im

    @staticmethod
    def rast(ps, inst):
        im = Image.new('L', (300, 170), 0)
        d = ImageDraw.Draw(im)
        for i, c, xs, ys in ps:
            if i == inst:
                d.polygon(list(zip(xs, ys)), fill=c, outline=c)
        return im

    def test_lanes_in_the_lane_cells(self):
        # v1.7.06: nothing of the lanes in the picture; the cluster's lane row the lane cells as before (40 rows, a lane every 40 px),
        # the HUD's lane cell one way a lane at y 73..89, a lane every 22 px
        ps, out = self.draw(3, lanes=LANES3)
        self.assertFalse([1 for i, c, xs, ys in ps if min(ys) > 120])           # no lanes under the arrow
        lc, _ = self.lanes(LANES3)
        self.assertTrue(same(self.rast(lc, 0), self.lane_row('cluster', 40, rec=True)))
        lc1, _ = self.lanes(LANES3.replace('2/0/', '1/0/'))                     # no recommended lane: the ways to take bright
        self.assertTrue(same(self.rast(lc1, 0), self.lane_row('cluster', 40, rec=False, cells=[(k, g, min(st, 1)) for k, g, st in CELLS3])))
        self.assertEqual({c for i, c, xs, ys in lc + lc1 if i == 0}, {3, 4})   # v1.7.07: no colour 5
        bb = self.rast(lc, 0).getbbox()
        self.assertEqual((bb[1] >= 0, bb[3]), (True, 40))                       # rows 0..39 of the row
        self.assertLessEqual(abs((bb[0] + bb[2]) / 2 - 141.5), 4, bb)           # v1.7.08: centred in the lane cell (the slots exactly; a turn's
        # drawing is not symmetric in its slot)
        # HUD: left (does not go: its turn, dark), straight (recommended: bright), straight (goes: v1.9.16 bright too)
        self.assertTrue(same(self.rast(lc, 2), self.simple_row([('l', 3), ('s', 4), ('s', 4)])))
        bb = self.rast(lc, 2).getbbox()
        self.assertEqual((bb[1], bb[3]), (73, 90))
        self.assertLessEqual(abs((bb[0] + bb[2]) / 2 - 92), 2, bb)              # v1.7.08: centred in the HUD's lane cell
        self.assertEqual({c for i, c, xs, ys in lc if i == 2}, {3, 4})

    def test_hud_lane_rules(self):
        # no recommended lane: a lane that goes with that way alone bright, one with more ways its way dark; not-for-you lanes their
        # telling way (U-turn, else the turn, both turns: its side of the row); slight turns as turns
        L = '0/1000/180,-90;0/1000/-90,0;0/1000/0;1/1000/0,90;1/90/90;0/1000/-90,90'
        lc, _ = self.lanes(L, t=2, angle=90)
        self.assertTrue(same(self.rast(lc, 2), self.simple_row([('u', 3), ('l', 3), ('s', 3), ('r', 3), ('r', 4), ('r', 3)])))
        # every lane that goes has more ways: they are bright after all
        lc, _ = self.lanes('0/1000/-90;1/1000/0,90;1/1000/-90,0', t=3)
        self.assertTrue(same(self.rast(lc, 2), self.simple_row([('l', 3), ('s', 4), ('s', 4)])))
        # a slight right alone: drawn as right
        lc, _ = self.lanes('0/1000/0;1/45/45', t=50, angle=45)
        self.assertTrue(same(self.rast(lc, 2), self.simple_row([('s', 3), ('r', 4)])))

    def test_eight_lanes_fit(self):
        eight = ';'.join(['0/1000/180,-90', '0/1000/-90,0', '1/0/0', '1/0/0', '1/0/0', '1/0/0', '0/1000/0,90', '0/1000/90'])
        lc, _ = self.lanes(eight)
        bb = self.rast(lc, 0).getbbox()
        self.assertTrue(bb[0] >= 0 and bb[2] <= 283, bb)
        bb = self.rast(lc, 2).getbbox()
        self.assertTrue(bb[0] >= 0 and bb[2] <= 184, bb)
        self.assertEqual(len([1 for i, c, xs, ys in lc if i == 2]), 8)

    def test_lane_cells_swap_and_hide(self):
        out = self.run_h('layout6wb', 'switches', 'v14', 'lc', 'drawlc 3 0 0 ' + LANES3, 'drawlc 3 0 0 1/0/0;1/0/0', 'drawlc 3 0 0 ')
        calls = [(i, f, d) for _, i, f, d in v14.p6.Hud6wbPath.calls(out)]
        for inst in (0, 2):
            sw = [d for i, f, d in calls if i == inst and f == 0x20E and d[1] in (0x23, 0x24)]
            self.assertEqual(sw, [bytes([0, 0x23, 0, 0x24])], inst)            # the second set in 0x24, swapped in
            vis = [(d[1], d[2]) for i, f, d in calls if i == inst and f == 0x204 and d[1] in (0x23, 0x24)]
            # v1.7.09: the other cell hidden on the first drawing too (36 shown dims 35); then swapped, then all hidden
            self.assertEqual(vis, [(0x23, 1), (0x24, 0), (0x24, 1), (0x23, 0), (0x23, 0), (0x24, 0)], inst)

    def test_old_mode_keeps_the_lanes_in_the_picture(self):
        # another car type than 6WB: as before v1.7.06 (the lanes under the arrow, no lane cell)
        out = self.run_h('layout6wb', 'switches', 'v14', 'drawlc 3 0 0 ' + LANES3)
        self.assertFalse([1 for _, i, f, d in v14.p6.Hud6wbPath.calls(out) if (d[0] << 8 | d[1]) in (0x23, 0x24)])
        self.assertTrue([1 for i, c, xs, ys in v14.HudV14.polys(out, (0x1f, 0x20)) if i == 0 and min(ys) >= 158 - 44])

    def ring(self, size, angle, n, mirrored):
        import hud_art_px
        im, (cx, cy, cxm) = turn_px.pic(size, 'rbn', arg=angle, centre=True)
        if mirrored:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        d = ImageDraw.Draw(im)
        for p in hud_art_px.number_px(size, n):
            d.polygon([(x + (cxm if mirrored else cx), y + cy) for x, y in p], fill=255, outline=255)
        return im

    def test_roundabout_and_its_number(self):
        ps, _ = self.draw(30, angle=90)                                    # the third exit, to the right
        for inst, size in ((0, 'cluster'), (2, 'hud')):
            self.assertTrue(same(self.raster(ps, inst), self.want(self.ring(size, 90, 3, False))), size)
            self.assertTrue(same(self.raster(ps, inst), self.want(turn_px.pic(size, 'rbn', arg=90, number=3))), size)

    def test_left_hand_traffic_ring_mirrored_number_not(self):
        ps, _ = self.draw(29, angle=-90, side=1)                           # the mirror image of the right-hand ring to +90
        for inst, size in ((0, 'cluster'), (2, 'hud')):
            self.assertTrue(same(self.raster(ps, inst), self.want(self.ring(size, 90, 2, True))), size)

    def test_other_sizes_keep_the_scaled_drawing(self):
        # a HUD buffer of 120 x 60 (its square 60, v1.7.08: hud_box_2 not read in the lane cell mode): not a drawn size -> as with
        # the switch off; the cluster still its pixels
        ps, out = self.draw(2, lanes=LANES3, pre=('hsize 120 60',))
        ps0, out0 = self.draw(2, lanes=LANES3, pre=('hsize 120 60',), off=True)
        self.assertIn('every picture scaled as before', '\n'.join(out0))
        self.assertNotIn("own pixels", '\n'.join(out0))
        hud = lambda q: [(c, xs, ys) for i, c, xs, ys in q if i == 2]
        own = lambda q: [(c, xs, ys) for i, c, xs, ys in q if i == 0]
        # the same drawing: the slots only repeat a polygon where the pixel sets have more
        self.assertTrue(same(self.raster(ps, 2), self.raster(ps0, 2)))
        self.assertFalse(same(self.raster(ps0, 0), self.want(turn_px.pic('cluster', 'right'))))   # off: scaled
        self.assertTrue(same(self.raster(ps, 0), self.want(turn_px.pic('cluster', 'right'))))

    def test_pixel_test_scenes(self):
        # v1.6.02: the owner's "Test: pixel pattern" through the test channel (the HUD-only menu does not draw: mm-ipod does):
        # 9 scenes, 5 s each, on both terminals, then cleared
        cmds = ['layout6wb', 'v14', 'pxask']
        for t in range(1, 13):
            cmds += ['clock %d' % (20000 + 5100 * t), 'pxstep']
        out = '\n'.join(self.run_h(*cmds))
        for sc in range(1, 12):
            self.assertIn('pxtest: scene %d drawn on the cluster' % sc, out)
            self.assertIn('pxtest: scene %d drawn on the copies' % sc, out)
        self.assertIn('pxtest: over, cleared (11 scenes)', out)

    def test_v1603_bar_test(self):
        # v1.6.03: the owner's "Test: distance bar": cell 0x35 shown, 500 -> 0 m twice (ending 00, then 02), hidden, both terminals
        cmds = ['layout6wb', 'v14', 'barask']
        for t in range(1, 24):
            cmds += ['clock %d' % (20000 + 1100 * t), 'barstep']
        out = self.run_h(*cmds)
        bars = [(i, d) for _, i, f, d in v14.p6.Hud6wbPath.calls(out) if f == 0x227]
        for inst in (0, 2):
            got = [d for i, d in bars if i == inst]
            self.assertEqual(len(got), 22, inst)
            self.assertEqual(got[0], bytes([0, 0x35, 0, 0, 0x01, 0xf4, 0]))           # 500 m, ending 00
            self.assertEqual(got[10], bytes([0, 0x35, 0, 0, 0, 0, 0]))
            self.assertEqual(got[11], bytes([0, 0x35, 0, 0, 0x01, 0xf4, 2]))          # again, ending 02
            vis = [d for _, i, f, d in v14.p6.Hud6wbPath.calls(out) if f == 0x204 and i == inst and d[:2] == bytes([0, 0x35])]
            self.assertEqual(vis, [bytes([0, 0x35, 1]), bytes([0, 0x35, 0])])
        self.assertIn('bartest: over, cell 0x35 hidden again', '\n'.join(out))

    def test_circles_have_their_corners(self):
        cmds = ['layout6wb', 'v14', 'pxask']
        for t in range(1, 12):
            cmds += ['clock %d' % (20000 + 5100 * t), 'pxstep']
        ps = v14.HudV14.polys(self.run_h(*cmds), (0x1f, 0x20))
        counts = sorted({len(xs) for i, c, xs, ys in ps})
        for n in (20, 30, 40, 60, 80, 120, 240):   # v1.6.04: 120 and 240 (scenes 10, 11), whole in one message
            self.assertIn(n, counts)

    def test_header_is_the_generators(self):
        import hud_art_px
        with tempfile.TemporaryDirectory() as d:
            hud_art_px.main(str(Path(d) / 'h'))
            self.assertEqual((Path(d) / 'h').read_text(), (ROOT / 'src' / 'hudartpx.h').read_text())


if __name__ == '__main__':
    unittest.main()
