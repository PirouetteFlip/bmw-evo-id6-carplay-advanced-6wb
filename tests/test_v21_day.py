"""v2.1: the day screen without the bitmap (hud.h dayStep, src/hudday.h): on the day, the day's picture in place of the no-route
arrow on both terminals, colours 6 and 11 only, for calOn()'s time; the street line from calText() meanwhile; then the arrow again.
Another day: the arrow at once."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hud_v20 as V  # noqa: E402


class V21Day(V.HudV20):
    def test_day_without_the_bitmap(self):
        t = V.utc_of(2026, 12, 25)
        out = self.run_k('tz 21c\nutc %x\ngps 0 4\ncmpopt\ncaltext\nclock 105000\ncmpopt\nclock 121000\ncmpopt\ncmpopt' % t, bitmap=False)
        cm = [l for l in out.splitlines() if l.startswith('CMPOPT')]
        self.assertEqual(cm[:2], ['CMPOPT day 1 dir -1', 'CMPOPT day 1 dir -1'])
        self.assertIn('v2.1 day screen: ', out)
        self.assertIn('v2.1 day screen over', out)
        self.assertEqual(cm[3], 'CMPOPT day 0 dir 0')  # the arrow again (north)
        lines = [l[8:] for l in out.splitlines() if l.startswith('CALTEXT ')]
        self.assertEqual(lines, [V.cal_line('kKo', 6, 0, 2026)])
        n = int(out.split('v2.1 day screen: ')[1].split()[0])
        self.assertEqual(n, 28 + 27)  # hudday.h: the cluster's and the HUD's pieces

    def test_another_day(self):
        out = self.run_k('tz 21c\nutc %x\ngps 0 4\ncmpopt\ncaltext' % V.utc_of(2026, 12, 24), bitmap=False)
        self.assertIn('CMPOPT day 0 dir 0', out)
        self.assertNotIn('day screen', out)
        self.assertIn('CALTEXT -', out)


if __name__ == '__main__':
    unittest.main()


def load_tests(loader, tests, pattern):  # only this file's tests (the harness's own run in their files)
    return unittest.TestSuite(V21Day(n) for n in ('test_day_without_the_bitmap', 'test_another_day'))
