"""v2.7: the polygons on a 6WA's HUD (Setup > 6WA cluster + HUD > Original arrows): the turn at the HUD's own pixels in the 126 x 77 buffer,
the lanes in the lane cells 9 / 10 under it, also while a speed-camera warning holds the rest; the original drawing without a HUD, with it
switched off, or without the lane cells. A MINI's distance bar hidden after another client wrote over our texts."""
import unittest

import test_hud_v1910_mini as M
import test_v26_6wa as T

ARROWS = 'touch hud_6wa_arrows\n'


class V27Wa(T.V26Wa):
    def polys(self, out, cells):
        got = []
        for l in out.splitlines():
            p = l.split()
            if l[:1].isdigit() and p[3] == '21d' and int(p[4] + p[5], 16) in cells:
                got.append([int(v, 16) for v in p[10:]])
        return got

    def points(self, out, cells):
        return [(q[i] << 8 | q[i + 1], q[i + 2] << 8 | q[i + 3]) for q in self.polys(out, cells) for i in range(0, len(q) - 3, 4)]

    def after(self, out, mark):
        return out[out.rindex(mark):]

    def test_on_the_hud(self):
        out = self.run_w(ARROWS + 'check\nman')
        self.assertIn('v2.7 6WA HUD: the guidance goes to the HUD', out)
        self.assertIn('WA 0', out)
        self.assertFalse(self.pics(out))
        turn, lanes = self.points(out, (5, 6)), self.points(out, (9, 10))
        self.assertTrue(turn and lanes)
        self.assertTrue(all(27 <= x < 99 and 0 <= y < 72 for x, y in turn), turn)
        self.assertGreater(max(y for x, y in turn) - min(y for x, y in turn), 50)
        self.assertTrue(all(0 <= x < 184 and 73 <= y <= 89 for x, y in lanes), lanes)
        self.assertEqual(len(self.polys(out, (9, 10))), 3)
        self.assertTrue([t for t in self.calls(out, '210', 3) if len(t) > 5])     # the distance stays the cluster's own text
        self.assertFalse([c for c in self.calls(out, '204', 0x16) if c[2] == '01'])  # the cluster's bar is never switched on

    def original(self, out):
        self.assertTrue(self.polys(out, (5, 6)))
        self.assertFalse(self.polys(out, (9, 10)))

    def test_without_a_hud(self):
        out = self.run_w('onhud 0\n' + ARROWS + 'check\nman')
        self.original(out)
        self.assertNotIn('v2.7 6WA HUD', out)

    def test_without_the_lane_cells(self):
        self.original(self.run_w('nolanes\n' + ARROWS + 'check\nman'))

    def test_hud_switched_off_on_the_road(self):
        out = self.run_w(ARROWS + 'check\nman\nonhud 0\nadds 4\ncheck\nman')
        self.assertIn('the guidance is not on the HUD: the original drawing', out)
        self.assertIn('WA 0 ON 0 SHOWN 0', out)                                   # drawn again whole
        self.original(self.after(out, 'the guidance is not on the HUD'))
        out = self.run_w(ARROWS + 'check\nman\nmute 1' + '\nadds 4\ncheck' * 6 + '\nman')
        self.original(self.after(out, 'the guidance is not on the HUD'))

    def test_bitmap_chosen_and_back(self):
        out = self.run_w(ARROWS + 'check\nman\nrmf hud_6wa_arrows\ncheck\nbgroute')
        self.assertEqual(len(self.pics(out)), 1)
        self.assertEqual([self.calls(out, '204', c)[-1][2] for c in (9, 10)], ['01', '00'])  # one empty, one hidden
        self.assertTrue(self.calls(out, '220', 9) and self.calls(out, '220', 10))
        out = self.run_w('check\nbgroute\nman\n' + ARROWS + 'check\nman')
        self.assertEqual(len(self.polys(self.after(out, 'the original arrows chosen'), (9, 10))), 3)

    def test_lanes_during_a_camera_warning(self):
        out = self.run_w(ARROWS + 'check\nman\nhold 1\nheldlanes\nheldlanes')
        self.assertFalse(self.polys(self.after(out, 'HELD 1'), (5, 6, 9, 10)))     # nothing changed, nothing sent
        out = self.after(self.run_w(ARROWS + 'check\nman\nhold 1\nnewlanes 1/1000/0;0/1000/90\nheldlanes\nheldlanes'), 'HELD 1')
        self.assertEqual(len(self.polys(out, (9, 10))), 2)
        self.assertFalse(self.polys(out, (5, 6)))
        self.assertFalse(self.calls(out, '204') + self.calls(out, '20e'))         # in place: the warning stays as it is
        out = self.after(self.run_w(ARROWS + 'check\nman\nhold 1\nnewlanes\nheldlanes'), 'HELD 1')
        self.assertEqual(len(self.calls(out, '220')), 1)                          # no lanes any more: emptied
        out = self.run_w('check\nbgroute\nhold 1\nnewlanes 1/1000/0\nheldlanes')  # not with the bitmap
        self.assertFalse(self.polys(out, (9, 10)))

    def test_route_end(self):
        out = self.run_w(ARROWS + 'check\nman\nclear')
        self.assertEqual([self.calls(out, '204', c)[-1][2] for c in (9, 10)], ['01', '00'])
        out = self.run_w('left')                                                   # after a finished session
        self.assertTrue(self.calls(out, '220', 9) and self.calls(out, '220', 10))
        self.assertFalse(self.calls(self.run_w('onhud 0\nleft'), '220', 9))

    def test_bytes_in_the_6was_order(self):
        """the runs as a MINI reads them, each 32-bit word after the first turned round"""
        out = self.run_w('check\nbgroute')
        b = b''.join(bytes.fromhex(l[5:])[10:] for l in out.splitlines() if l.startswith('C05F '))
        self.assertEqual(b[:4], bytes([0, 248, 0, 77]))
        self.assertEqual((b[7] & 0x80, b[6], b[5]), (0x80, 0x80, 0))               # the first run: a black pixel many times


class V27MiniBar(M.HudV1910Mini):
    def test_bar_hidden_after_texts_written_over(self):
        self.car('mini')
        out = self.run_h('switches', 'registry 0101 0', 'fit 78 48', 'lanes', 'othertext', 'clear')
        c = self.calls(out, out.index('COVER 1'))
        self.assertIn((0x204, bytes([0, 0x16, 0])), c)


def load_tests(loader, tests, pattern):  # this file's own tests
    return unittest.TestSuite([V27Wa(n) for n in sorted(V27Wa.__dict__) if n.startswith('test_')] +
                              [V27MiniBar('test_bar_hidden_after_texts_written_over')])


if __name__ == '__main__':
    unittest.main()
