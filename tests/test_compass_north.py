"""Without a route the arrow points to the north as seen from the car (no file), or with hud_compass_heading to where the car goes with north
up; the tape shows the car's heading either way: the cluster's and the HUD's polygons (hud.h cmpArrow), the HUD's pictures (hudbg.h bgCmpNeedle)."""
import shutil, unittest
from pathlib import Path

import test_hud_v1803 as V
import test_v24 as T
import test_v26_6wa as W
from test_hud_v1802 import BUFA, BUFB, LA, LB, c17, polys

ROOT = Path(__file__).resolve().parents[1]


def pic(s, inst):
    return sorted(polys(s, inst, BUFA) + polys(s, inst, BUFB))


def tape(s, inst):
    return sorted(polys(s, inst, LA) + polys(s, inst, LB))


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Polygons(V.HudV1803):
    def one(self, hdg, heading, *more):
        f = self.dir / 'hud_compass_heading'
        f.unlink(missing_ok=True)
        if heading:
            f.write_text('1')
        try:
            return self.scenes(*more, 'optread', c17(hdg, 30), 'addr')[0][-1]
        finally:
            f.unlink(missing_ok=True)

    def test_arrow(self):
        for inst in (0, 2):
            for h in (0, 450, 900, 1575, 2250, 3375):
                n, c = self.one(h, False), self.one(h, True)
                self.assertTrue(pic(n, inst))
                self.assertEqual(pic(n, inst), pic(self.one((3600 - h) % 3600, True), inst), (inst, h))
                self.assertEqual(tape(n, inst), tape(c, inst), (inst, h))
                (self.assertEqual if h == 0 else self.assertNotEqual)(pic(n, inst), pic(c, inst))

    def tip(self, s, inst):
        """-1 the arrow's point is on the left, 1 on the right: the outline is narrow there"""
        pts = [p for q in pic(s, inst) for p in q]
        lo, hi = min(p[0] for p in pts), max(p[0] for p in pts)
        spread = lambda t: max(t) - min(t)
        return -1 if spread([y for x, y in pts if x <= lo + 3]) < spread([y for x, y in pts if x >= hi - 3]) else 1

    def test_going_east(self):
        for inst in (0, 2):
            self.assertEqual(self.tip(self.one(900, False), inst), -1)  # the north is on the left
            self.assertEqual(self.tip(self.one(900, True), inst), 1)

    def test_changed_in_the_menu(self):
        """drawn once more within the next look at the options, and not again after it"""
        (self.dir / 'hud_compass_heading').write_text('1')
        try:
            sc, out = self.scenes(c17(900, 30), 'addr', 'optread', 'addr', 'addr')
        finally:
            (self.dir / 'hud_compass_heading').unlink()
        self.assertTrue(pic(sc[0], 0) and pic(sc[1], 0))
        self.assertNotEqual(pic(sc[0], 0), pic(sc[1], 0))
        self.assertFalse(pic(sc[2], 0))
        self.assertIn("the compass's arrow: the car's heading", '\n'.join(out))


class Pictures:
    """shot(heading in degrees, the car's heading chosen) -> the HUD's picture; box: the arrow's place; one class a layout"""
    def test_arrow(self):
        for h in (0, 45, 90, 225):
            n, c, m = self.shot_at(h, False), self.shot_at(h, True), self.shot_at((360 - h) % 360, True)
            self.assertEqual(n.crop(self.box).tobytes(), m.crop(self.box).tobytes(), h)
            a, b = n.copy(), c.copy()
            if h:
                self.assertNotEqual(a.crop(self.box).tobytes(), b.crop(self.box).tobytes(), h)
            for x in (a, b):
                x.paste(0 if x.mode != 'RGB' else (0, 0, 0), self.box)
            self.assertEqual(a.tobytes(), b.tobytes(), h)  # the tape and all the rest: the same

    def test_changed_in_the_menu(self):
        self.assertEqual(self.changes(), 2)


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Standard(Pictures, T.V24Ext):
    box = (14, 0, 78, 57)

    def cmds(self, h, heading):
        return ('touch hud_compass_heading\n' if heading else '') + 'bgon\ngps %x 4\nbgoff 1 1' % (h * 10)

    def shot_at(self, h, heading):
        return self.image(self.pics(self.run_g(self.cmds(h, heading)))[-1])

    MENU = 'bgon\ngps 384 4\nbgoff 1 1\nclock 102000\ngps 384 4\nbgoff 1 1\ntouch hud_compass_heading\nbgon\nclock 104000\ngps 384 4\nbgoff 1 1\nclock 106000\ngps 384 4\nbgoff 1 1'

    def changes(self):
        return len([p for p in self.pics(self.run_g(self.MENU)) if p[1] == '1'])


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Extended(Standard):
    big = False
    box = (30, 0, 100, 60)

    def shot_at(self, h, heading):
        return self.shot(self.cmds(h, heading), big=self.big)

    def changes(self):
        a = self.run_x(self.MENU, big=self.big)
        got = [self.shot(self.MENU[:self.MENU.index(e) + len(e)], big=self.big).tobytes() for e in ['%d000\ngps 384 4\nbgoff 1 1' % k for k in (102, 104, 106)]]
        self.assertEqual(got[1], got[2])
        return 1 + (got[0] != got[1])


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class ExtendedLarge(Extended):
    big = True
    box = (30, 0, 112, 78)


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Colour6wa(Pictures, W.V26Wa):
    box = (30, 0, 96, 51)

    def cmds(self, h, heading):
        return ('touch hud_compass_heading\n' if heading else '') + 'gps %x 4\ncheck\nbgoff 1 1' % (h * 10)

    def shot_at(self, h, heading):
        return self.pics(self.run_w(self.cmds(h, heading)))[-1][3]

    def changes(self):
        out = self.run_w('gps 384 4\ncheck\nbgoff 1 1\nadds 2\ngps 384 4\nbgoff 1 1\ntouch hud_compass_heading\ncheck\nadds 2\ngps 384 4\nbgoff 1 1\nadds 2\ngps 384 4\nbgoff 1 1')
        return len(self.pics(out))


LAYOUTS = [Standard, Extended, ExtendedLarge, Colour6wa]

# the base classes' own tests run in their files
for _c in [Polygons] + LAYOUTS:
    for _n in dir(_c):
        if _n.startswith('test_') and not any(_n in k.__dict__ for k in (_c, Pictures)):
            setattr(_c, _n, None)
del _c, T, V, W


if __name__ == '__main__':
    unittest.main()
