"""v2.3 (issue #13): the HUD bitmap guidance on by default (hud_polygon turns it off) and fitted to cells 44 / 45 of another size.
The HUD is asked the size of 44 / 45 when the bitmap turns on: 184 x 89 as before; 286 x 115 (an F10 LCI's): the picture drawn in
the large cells' layout (the distance under the arrow), scaled to 238 x 115 and put at (24, 0) by the C05 head, the HUD's own
distance and unit emptied while it shows; a large picture refused: 184 x 89 again; a cell under 184 x 89: the polygons."""
import unittest

import test_hud_v1916_bitmap as B


class V23BigCells(B.HudV1916Guide):
    def c05(self, out):
        return [l.split() for l in self.sent(out) if l.split()[1:4] == ['82', '02', 'c05']]

    def test_on_by_default_and_off_by_the_switch(self):
        self.assertIn('BGON 1', self.run_g('bgon', route={}))
        self.assertIn('BGON 0', self.run_g('bgon', bitmap=False, route={}))

    def test_184_as_before(self):
        out = self.run_g('bgon\nbgroute\ndtext', route={})
        self.assertIn('cells 44/45 184 x 89 / 184 x 89 (as drawn): the picture 184 x 89', out)
        p = self.pics(out)
        self.assertEqual(self.image(p[0]).size, (184, 89))
        self.assertEqual(self.c05(out)[0][6:10], ['00', '00', '00', '00'])
        # the HUD's own unit still written (its distance is empty without a route on screen, as before)
        self.assertIn('00 1c 01 6d 00', ' '.join(' '.join(l.split()[4:]) for l in self.sent(out) if l.split()[1:4] == ['82', '02', '210']))

    def test_286_scaled_with_the_distance(self):
        out = self.run_g('bigcells 1\nbgon\nbgroute\ndtext', route={})
        self.assertIn('BGON 1', out)
        self.assertIn('cells 44/45 are 286 x 115 / 286 x 115: the picture 238 x 115 at (24,0)', out)
        p = self.pics(out)
        im = self.image(p[0])
        self.assertEqual(im.size, (238, 115))
        self.assertEqual(self.c05(out)[0][6:10], ['00', '18', '00', '00'])  # x 24, y 0
        # the distance under the arrow (rows 38..60 of 89, scaled), above the lanes (from row 63)
        self.assertGreater(self.count(im, (0, 50, 117, 79), (250, 250, 250), 60), 30)
        # the HUD's own distance and unit empty: no "300" to the HUD after the picture
        texts = ' '.join(' '.join(l.split()[4:]) for l in self.sent(out) if l.split()[1:4] == ['82', '02', '210'])
        self.assertNotIn('33 30 30', texts)
        self.assertNotIn('00 1c 01 6d', texts)
        self.assertIn('00 1c 01 00', texts)

    def test_large_refused_back_to_184(self):
        out = self.run_g('bigcells 1\nrefusebig\nbgon\nbgroute\nbgroute', route={})
        self.assertIn('the large picture was refused: the picture 184 x 89 from now on', out)
        shown = [p for p in self.pics(out) if p[1] != '0']
        self.assertEqual(self.image(shown[-1]).size, (184, 89))

    def test_small_cell_polygons(self):
        out = self.run_g('bigcells 2\nbgon', route={})
        self.assertIn('a cell under 184 x 89: no bitmap', out)
        self.assertIn('BGON 0', out)


if __name__ == '__main__':
    unittest.main()
