"""v2.5: the HUD's distance bar shown for a camera warning when it was hidden before, hidden again after it; a "name" that is only a
distance is no street; the yd of the distance's number whole in cell 39."""
import unittest

import test_hud_v1916_bitmap as B
import test_v24 as V

A = '    else if (!strcmp(cmd, "dtext"))'
HARNESS = V.HARNESS.replace(A, r'''
    else if (!strcmp(cmd, "warn")) { g_barMs = a ? g_fakeMs : 0; g_tailFrom = 0; }
    else if (!strcmp(cmd, "barstep")) hudBarStep();
    else if (!strcmp(cmd, "distonly")) printf("DISTONLY %d\n", distOnly(line + 9) ? 1 : 0);
    else if (!strcmp(cmd, "distance")) { g_xs25 = 1; snprintf(g_xd25, sizeof g_xd25, "%s", line + 9); }
''' + A, 1)
D = '        if (g_distNow >= 0)'
assert D in HARNESS
HARNESS = HARNESS.replace(D, '        if (g_xs25) snprintf(g.distS, sizeof g.distS, "%s", g_xd25);\n' + D, 1)
S = 'static int g_distNow = -1;'
assert S in HARNESS
HARNESS = HARNESS.replace(S, S + '\nstatic int g_xs25; static char g_xd25[24];', 1)


class V25(V.V24Ext):
    @classmethod
    def setUpClass(cls):
        keep = V.HARNESS
        V.HARNESS = HARNESS
        try:
            super().setUpClass()
        finally:
            V.HARNESS = keep

    def bars(self, out):
        return [int(l.split()[6]) for l in self.to_hud(out, '204', '35')]

    def test_bar_for_the_warning(self):
        self.assertEqual(self.bars(self.run_x('bgon\nbgroute\nbarstep')), [0])               # the extended picture: hidden
        on = 'bgon\nbgroute\nbarstep\nwarn 1\nbgon\nbarstep\nbarstep\nbgroute\n'
        self.assertEqual(self.bars(self.run_x(on)), [0, 1])                                   # once for the warning
        self.assertEqual(self.bars(self.run_x(on + 'warn 0\nbarstep\nbgon\nbarstep')), [0, 1, 0])
        self.assertEqual(self.bars(self.run_x(on + 'warn 0\nbarstep\nwarn 1\nbarstep')), [0, 1, 0, 1])

    def test_bar_in_the_standard_bitmap(self):
        far = 'bgon\nonscreen 1\nbar 300\nbar 900\n'                                          # ours shown, then hidden (over 500 m)
        run = lambda c: self.bars(self.run_g(c, route=dict(ms=2, dist=300)))
        self.assertEqual(run(far + 'warn 1\nbarstep'), [1, 0, 1])
        self.assertEqual(run(far + 'warn 1\nbarstep\nwarn 0\nbarstep\nbar 300'), [1, 0, 1, 0, 1])
        self.assertEqual(run('bgon\nonscreen 1\nbar 300\nwarn 1\nbarstep\nwarn 0\nbarstep'), [1])   # it showed already: left alone

    def test_a_distance_is_no_street(self):
        for s, v in (('325m', 1), ('1.5km', 1), ('1,5 km', 1), (' 800 ft ', 1), ('0.3 mi', 1), ('900 yd', 1), ('300\uBBF8\uD130', 1), ('300\u7C73', 1),
                     ('12', 0), ('101 Highway', 0), ('5 Main St', 0), ('30m\uB300\uB85C', 0), ('M25', 0), ('\uD55C\uBC2D\uB300\uB85C', 0), ('3rd Ave', 0), ('', 0)):
            self.assertIn('DISTONLY %d' % v, self.run_g('distonly ' + s, route={}), s)

    def test_yd_whole(self):
        def low(d):  # the lowest row of the unit's pixels under the digits' baseline
            im = self.shot('distance %s\nbgroute' % d, dict(ms=2, dist=480, lanes=''))
            c = im.crop((74, 40, 182, 62)).getchannel('A')
            return c.getbbox()[3] + 40
        self.assertEqual(low('900 ft'), low('300 m'))
        self.assertGreaterEqual(low('900 yd') - low('300 m'), 3)
        im = self.shot('distance 900 yd\nbgroute', dict(ms=2, dist=480))                     # with lanes: clear of the bar
        self.assertIsNone(im.crop((74, 46, 182, 49)).getchannel('A').getbbox())
        # from yd to m and back: nothing of the one before is left
        a = self.shot('distance 900 yd\nbgroute\nclock 101000\ndistance 300 m\nbgroute', dict(ms=2, dist=480))
        self.same(a, self.shot('distance 300 m\nbgroute', dict(ms=2, dist=480)))


for n in [n for n in dir(V.V24Ext) if n.startswith('test_')]:
    if n not in V25.__dict__:
        setattr(V25, n, None)   # the inherited ones run in their own files


if __name__ == '__main__':
    unittest.main()
