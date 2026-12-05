"""v1.6 (personal build): the pictures drawn at each terminal's own pixels (src/hudartpx.h, tools/hud_art_px.py) on
test_hud_6wb_path.py's fake cluster. A terminal whose arrow square is 105 px (the cluster's 158 px box) or 48 px (the HUD's 72 px
box) gets exactly the bitmap tools/art/turn_px.py drew, lanes of up to 5 exactly tools/art/lanes_px.py's cells; every other size
(another box, 6 lanes) and the switch hud_px 0 keep the scaled drawing."""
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
    else if (!strcmp(cmd, "box2")) { int a, b, c, d; sscanf(line + 5, "%d %d %d %d", &a, &b, &c, &d); g_box2 = {a, b, c, d}; }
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
            out = self.run_h('layout6wb', 'switches', 'v14', *pre, 'drawls %d %d %d %s' % (t, angle, side, lanes))
        finally:
            if off:
                Path(self.tmp.name, 'hud_px').write_text('1\n')
        return v14.HudV14.polys(out, (0x1f, 0x20)), out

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
        ps, _ = self.draw(2)
        x0, y0, x1, y1 = self.raster(ps, 0).getbbox()
        self.assertEqual((y0, y1 <= 105), (1, True))                     # the cluster: from row 1, in the top 2/3 of 158
        self.assertLessEqual(self.raster(ps, 2).getbbox()[3], 48)        # the HUD: in the top 2/3 of 72

    def lane_row(self, size, pitch):
        P = lanes_px.SIZES[size]
        im = Image.new('L', (260, 170), 0)
        for i, (k, g, st) in enumerate(CELLS3):
            c = lanes_px.cell(size, k, g)
            col = {0: 3, 1: 4, 2: 5}[st]
            c = c.point(lambda v: 0 if not v else GREY if not st or (g and v == 120) else col)
            im.paste(c, (i * pitch + (pitch - P['W']) // 2, 0))
        return im

    def test_lanes_are_the_drawn_cells(self):
        ps, _ = self.draw(3, lanes=LANES3)
        self.assertTrue(same(self.raster(ps, 0, top=158 - 44), self.lane_row('cluster', 44)))
        self.assertTrue(same(self.raster(ps, 2, top=72 - 22), self.lane_row('hud', 22)))
        self.assertEqual(self.raster(ps, 0, top=158 - 44).getbbox()[3], 158)   # on the box's last row
        self.assertEqual(self.raster(ps, 2, top=72 - 22).getbbox()[3], 72)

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
        # the HUD's box 60 high (arrow 40): not a drawn size -> as with the switch off; the cluster still its pixels
        ps, out = self.draw(2, lanes=LANES3, pre=('box2 0 0 120 60',))
        ps0, out0 = self.draw(2, lanes=LANES3, pre=('box2 0 0 120 60',), off=True)
        self.assertIn('every picture scaled as before', '\n'.join(out0))
        self.assertNotIn("own pixels", '\n'.join(out0))
        hud = lambda q: [(c, xs, ys) for i, c, xs, ys in q if i == 2]
        own = lambda q: [(c, xs, ys) for i, c, xs, ys in q if i == 0]
        self.assertEqual(len(ps), len(ps0))
        # the same drawing: the slots only repeat a polygon where the pixel sets have more
        self.assertTrue(same(self.raster(ps, 2), self.raster(ps0, 2)))
        self.assertFalse(same(self.raster(ps0, 0, bottom=106), self.want(turn_px.pic('cluster', 'right'))))   # off: scaled
        self.assertTrue(same(self.raster(ps, 0, bottom=106), self.want(turn_px.pic('cluster', 'right'))))

    def test_six_lanes_scaled_arrow_still_pixels(self):
        six = ';'.join(['1/0/0'] * 6)
        ps, _ = self.draw(3, lanes=six)
        ps0, _ = self.draw(3, lanes=six, off=True)
        self.assertTrue(same(self.raster(ps, 0, top=110), self.raster(ps0, 0, top=110)))
        self.assertTrue(same(self.raster(ps, 0, bottom=106), self.want(turn_px.pic('cluster', 'straight'))))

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
