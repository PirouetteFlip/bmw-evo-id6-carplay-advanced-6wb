"""v2.0 (the owner, 2026-12-15): the HUD bitmap's day screen (hudbg.h calStep / calText, hudcal.h) and our words in the street
names' language (hud.h langSeen / langArrived), on the v1.9.16 bitmap harness:
- a day of hudcal.h's table (by the car's time; the lunar ones from its table) on the day's first connection: its pictures in turn
  in the HUD's cell, byte for byte hudcal.h's, for 20 s whatever the speed, its two lines in the street line every 2.5 s; hud_day
  kept once it was shown to its end; a later connection that day: 10 s; then the usual picture again;
- another day: nothing; the car's time zone not seen yet: Korean time after 5 s;
- the days for Korean alone not where the street names were in another language;
- the lines' numbers and the year's sexagenary name, as hudcal.h's lines;
- Hangul -> Korean, Han characters -> Chinese, Latin letters -> English for "목적지 도착", kept in hud_lang; digits alone change nothing."""
import calendar
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hud_v1916_bitmap as B  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def utc_of(y, m, d, hh=9, tz=540):  # the car's local time -> UTC seconds
    return calendar.timegm((y, m, d, hh, 0, 0)) - tz * 60


def cal_line(tab, day, which, y):  # hudcal.h's line as calText makes it
    s = (ROOT / 'src' / 'hudcal.h').read_text()
    cps = [int(v) for v in re.search(r'%s%d%d\[\] = \{([^}]*)\}' % (tab, day, which), s).group(1).split(',')][:-1]
    stem = [int(v) for v in re.search(r'kStem\[10\] = \{([^}]*)\}', s).group(1).split(',')]
    branch = [int(v) for v in re.search(r'kBranch\[12\] = \{([^}]*)\}', s).group(1).split(',')]
    o = ''
    for c in cps:
        o += (str(y) if c == 1 else str(y - 1916) if c == 2 else str(y - 1945) if c == 3 else str(y - 1446) if c == 4
              else chr(stem[(y + 6) % 10]) + chr(branch[(y + 8) % 12]) if c == 5 else chr(c))
    return o


def cal_pics():
    s = (ROOT / 'src' / 'hudcal.h').read_text()
    blob = bytes(int(v) for v in re.search(r'kPic\[\d+\] = \{(.*?)\};', s, re.S).group(1).replace('\n', '').split(',') if v.strip())
    at = [[tuple(map(int, p)) for p in re.findall(r'\{(\d+), (\d+)\}', row)]
          for row in re.findall(r'\{(\{\d+, \d+\}(?:, \{\d+, \d+\})*)\}', s[s.index('kAt[7]'):s.index('kN[7]')])]
    return [[blob[o:o + n] for o, n in row if n] for row in at]


class HudV20(B.HudV1916Guide):
    def run_k(self, cmds, keep=None, route=None, bitmap=True):
        for f in self.dir.glob('hud_*'):
            f.unlink()
        (self.dir / 'hud_car').write_text('6wb_hud')
        if not bitmap:
            (self.dir / 'hud_polygon').write_text('1')  # v2.3: on unless hud_polygon
        else:
            (self.dir / 'hud_bitmap_basic').write_text('1')  # v2.4: the standard picture
        for k, v in (keep or {}).items():
            (self.dir / k).write_text(v)
        rg = self.dir / 'routeguidance'
        if route is not None:
            d = dict(ms=0, dist=900, type=2, lanes='0/1000/-90;1/1000/0;2/90/0,90')
            d.update(route)
            rg.write_text(B.ROUTE % d)
        elif rg.exists():
            rg.unlink()
        return B.subprocess.run([str(self.exe)], input='model 9\nswitches\nregistry 101 101\ndetect\nclock 100000\n%s\n' % cmds,
                                capture_output=True, text=True, timeout=300).stdout

    def pics20(self, out):
        return [bytes.fromhex(p[3]) for p in B.HudV1916Guide.pics(out) if p[1] != '0']

    def test_first_and_later(self):
        P = cal_pics()
        t = utc_of(2026, 12, 25)
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\ncaltext\nclock 101500\nbgoff 1 1\nclock 102700\nbgoff 1 1\n'
                         'clock 103900\nbgoff 1 1\nclock 104000\ncaltext\nclock 121000\nbgoff 1 1' % t)
        self.assertIn('v2.0 day screen 20 s', out)
        pics = self.pics20(out)
        self.assertEqual(pics[:4], [P[6][0], P[6][1], P[6][2], P[6][0]])  # in turn, a second each
        self.assertEqual(len(pics), 5)
        self.assertNotIn(pics[4], P[6])  # after 20 s: the no-route picture again
        lines = [l[8:] for l in out.splitlines() if l.startswith('CALTEXT ')]
        self.assertEqual(lines, [cal_line('kKo', 6, 0, 2026), cal_line('kKo', 6, 1, 2026)])
        self.assertEqual((self.dir / 'hud_day').read_text(), '20266')
        # a later connection that day: 10 s, whatever the speed (spd in cm/s, hex)
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nspd 1000\nbgoff 1 1\nclock 109000\nbgoff 1 1\nclock 111100\nbgoff 1 1\ncaltext' % t,
                         keep={'hud_day': '20266'})
        self.assertIn('day screen 10 s', out)
        pics = self.pics20(out)
        self.assertEqual(pics[:2], [P[6][0], P[6][1]])
        self.assertNotIn(pics[2], P[6])
        self.assertIn('CALTEXT -', out)
        # the first connection: whatever the speed
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nspd 1000\nbgoff 1 1\nclock 101500\nbgoff 1 1' % t)
        self.assertEqual(self.pics20(out), [P[6][0], P[6][1]])
        self.assertFalse((self.dir / 'hud_day').exists())  # the connection ended before its 20 s: the next one shows it whole again

    def test_another_day_and_the_zone(self):
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1' % utc_of(2026, 12, 26))
        self.assertNotIn('day screen', out)
        self.assertFalse((self.dir / 'hud_day').exists())
        # 12-25 00:30 in Korea is 12-24 in UTC: the zone not seen yet, Korean time after 5 s
        P = cal_pics()
        out = self.run_k('utc %x\nbgon\ngps 0 4\nbgoff 1 1\nclock 106000\nbgoff 1 1' % utc_of(2026, 12, 25, 0))
        pics = self.pics20(out)
        self.assertNotIn(pics[0], P[6])
        self.assertEqual(pics[1], P[6][0])
        # Los Angeles (-480): 12-25 00:30 in Korea is still 12-24 there
        out = self.run_k('tz %x\nutc %x\nbgon\ngps 0 4\nbgoff 1 1' % ((1 << 32) - 480, utc_of(2026, 12, 25, 0)))
        self.assertNotIn('day screen', out)

    def test_lunar_days_and_numbers(self):
        P = cal_pics()
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\ncaltext\nclock 103000\ncaltext' % utc_of(2027, 2, 7))
        self.assertEqual(self.pics20(out)[0], P[1][0])
        self.assertEqual([l[8:] for l in out.splitlines() if l.startswith('CALTEXT ')], [cal_line('kKo', 1, 0, 2027), cal_line('kKo', 1, 1, 2027)])
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\ncaltext' % utc_of(2027, 9, 15))
        self.assertEqual(self.pics20(out)[0], P[4][0])
        for (y, m, d), want in (((2027, 3, 7), cal_line('kKo', 2, 0, 2027)), ((2027, 8, 15), cal_line('kKo', 3, 0, 2027)),
                                ((2027, 10, 9), cal_line('kKo', 5, 0, 2027)), ((2028, 1, 1), cal_line('kKo', 0, 0, 2028))):
            out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\ncaltext' % utc_of(y, m, d))
            self.assertIn('CALTEXT ' + want, out)
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\nclock 103000\ncaltext' % utc_of(2036, 1, 28))
        self.assertIn('CALTEXT ' + cal_line('kKo', 1, 1, 2036), out)
        self.assertIn('2036 \ubcd1\uc9c4', cal_line('kKo', 1, 1, 2036))  # the sexagenary name of 2036
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\nclock 103000\ncaltext' % utc_of(2027, 8, 15))
        self.assertIn('CALTEXT ' + cal_line('kKo', 3, 1, 2027), out)
        self.assertIn('82', cal_line('kKo', 3, 1, 2027))
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\nclock 103000\ncaltext' % utc_of(2027, 10, 9))
        self.assertIn('CALTEXT ' + cal_line('kKo', 5, 1, 2027), out)
        self.assertIn('581', cal_line('kKo', 5, 1, 2027))
        # not past the table
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1' % utc_of(2037, 2, 15))
        self.assertNotIn('day screen', out)

    def test_language(self):
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\ncaltext' % utc_of(2027, 9, 15), keep={'hud_lang': 'zh\n'})
        self.assertNotIn('day screen', out)  # a day for Korean alone
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgoff 1 1\ncaltext\nclock 103000\ncaltext' % utc_of(2027, 3, 7),
                         keep={'hud_lang': 'en\n'})
        self.assertEqual([l[8:] for l in out.splitlines() if l.startswith('CALTEXT ')], [cal_line('kEn', 2, 0, 2027), cal_line('kEn', 2, 1, 2027)])
        out = self.run_k('lang 123\nlang Main St\nlang 강남대로 1길\nlang 中山路\nlang 42')
        self.assertEqual([l for l in out.splitlines() if l.startswith('LANG ')],
                         ['LANG -1 목적지 도착', 'LANG 0 Arrived', 'LANG 1 목적지 도착', 'LANG 2 到达目的地', 'LANG 2 到达目的地'])
        self.assertEqual((self.dir / 'hud_lang').read_text(), 'zh\n')
        out = self.run_k('lang 42', keep={'hud_lang': 'en\n'})
        self.assertIn('LANG 0 Arrived', out)

    def test_a_route_on_the_day(self):  # the day's picture first, then the route's
        P = cal_pics()
        out = self.run_k('tz 21c\nutc %x\nbgon\ngps 0 4\nbgroute\nclock 121000\nbgroute' % utc_of(2026, 12, 25), route={})
        pics = self.pics20(out)
        self.assertEqual(pics[0], P[6][0])
        self.assertNotIn(pics[-1], P[6])


class HudV20Demo(HudV20):
    def test_sample_screens(self):  # Test: sample screens (demotest): the made-up route by scene, then the real file again
        cmd = 'utc 6950a000\nbgon\ngps 0 4\ndemo\n'
        for ms in (1000, 16000, 26000, 38000, 50000, 62000, 74000, 86000, 90000, 121000):
            cmd += 'clock %d\ndemoguide\n' % (100000 + ms)
        out = self.run_k(cmd)
        scenes = [l.split()[1:3] for l in out.splitlines() if l.startswith('DEMO ')]
        self.assertEqual(scenes, [['0', 'real'], ['1', 'real']] + [[str(i), 'made-up'] for i in range(2, 9)] + [['-1', 'real']])
        g = [l for l in out.splitlines() if l.startswith('DEMOG ')]
        self.assertEqual([l.split()[2:12:2] for l in g][:6], [['1', '2', '1200', '2', '4'], ['1', '2', '1100', '2', '4'],
                                                             ['1', '2', '400', '3', '4'], ['1', '2', '80', '4', '4'],
                                                             ['1', '30', '250', '3', '0'], ['1', '10', '40', '4', '0']])
        self.assertTrue(g[-1].startswith('DEMOG active 0'))
        self.assertIn('Test: sample screens: over', out)


def load_tests(loader, tests, pattern):  # this class's own tests (the bitmap harness's are run by their own module)
    return unittest.TestSuite([HudV20(n) for n in sorted(HudV20.__dict__) if n.startswith('test_')] +
                              [HudV20Demo('test_sample_screens')])


if __name__ == '__main__':
    unittest.main()
