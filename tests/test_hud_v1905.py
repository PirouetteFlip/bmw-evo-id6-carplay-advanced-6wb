"""v1.9.05 (CPA_own): a street line wider than the 6WB cluster's street cell scrolls (hud.h setText, scrollStep: 2 s still, one
character every 0.5 s, 1.5 s at the end, then from the start; a short head "0:14 · " stays), a long song stays until it has shown
whole (20 s at most), the worker wakes within 0.1 s for a new maneuver (napFor), Setup's two new rows (hud_fast_off, hud_scroll_off)
and "Install update from USB" keeping its tick; on test_hud_6wb_path.py's fake cluster."""
import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tests' / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


v1803 = _load('v1803', 'test_hud_v1803.py')
v1802, p6, text_of = v1803.v1802, v1803.p6, v1803.text_of

EXTRA = r"""
    else if (!strcmp(cmd, "onscreen")) g_onScreen = a != 0;
    else if (!strcmp(cmd, "scr")) { scrollStep(); printf("SCR %d %u\n", g_scr.on, g_scrSteps); }
    else if (!strcmp(cmd, "scrshow")) printf("SHOWMS %u\n", scrShowMs(line + 8));
    else if (!strcmp(cmd, "napchg")) { snprintf(g_chgFrom, sizeof g_chgFrom, "%s", line + 7); g_chgAt = 2; }  // the file replaced after 2 sleeps
    else if (!strcmp(cmd, "enabled")) g_enabled = a != 0;
    else if (!strcmp(cmd, "nap")) { unsigned w0 = g_fastWakes; napFor(500000, false); printf("NAP %u\n", g_fastWakes - w0); }
"""
# the fake sleep: after g_chgAt sleeps the guidance file is replaced (a new maneuver or distance comes while napFor sleeps)
SLEEP = r"""char g_chgFrom[512]; int g_chgAt;
int usleep(unsigned) {
  if (g_chgAt && !--g_chgAt) {
    FILE *i = fopen(g_chgFrom, "rb"), *o = fopen("%s", "wb"); char b[4096]; size_t n = i ? fread(b, 1, sizeof b, i) : 0;
    if (o) { fwrite(b, 1, n, o); fclose(o); } if (i) fclose(i);
  }
  return 0;
}"""
STREET = 0x1A
DOT = ' · '


class HudV1905(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1905-')
        d = Path(cls.tmp.name)
        cls.dir = d
        cls.rg = d / 'routeguidance'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        h = h.replace(anchor, v1802.EXTRA + v1803.EXTRA + EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]')
        main = 'int main() {\n  g_log = logLine;'
        assert main in h
        h = h.replace(main, v1803.FAKE + main + '\n  g_song = fakeSong;', 1)
        stub = 'int usleep(unsigned) { return 0; }'
        assert stub in h
        h = h.replace(stub, SLEEP % str(cls.rg), 1)
        (d / 'h.cpp').write_text(h)
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s"' % cls.rg,
                        '-DHUD_POS="%s"' % (d / 'pos'), '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe),
                        str(d / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for n in ('hud_fast_off', 'hud_scroll_off', 'routeguidance', 'next'):
            if (self.dir / n).exists():
                (self.dir / n).unlink()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def streets(self, *cmds, car='car6'):
        """the street cell's texts sent to the cluster (82/00), in order (a 6WA's street is cell 2)"""
        out = self.run_h('clock 20000', car, 'onscreen 1', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        h = 2 if car == 'car6wa' else STREET
        return [text_of(d) for _, i, f, d in p6.Hud6wbPath.calls(out) if f == 0x210 and d[1] == h and i == 0], out

    @staticmethod
    def width(t):
        w = 0
        for c in t:
            o = ord(c)
            w += (100 if 0xAC00 <= o <= 0xD7A3 or 0x1100 <= o <= 0x115F or 0x2190 <= o <= 0x21FF or 0x2E80 <= o <= 0xA4CF
                  else 60 if c.isdigit() else 40 if c in ' ·' else 65 if 'A' <= c <= 'Z' else 55 if 'a' <= c <= 'z' else 100)
        return w

    # ---- the scroll ----
    def test_a_line_that_fits_goes_whole_and_does_not_scroll(self):
        st, out = self.streets('street 탄방동' + DOT + '계룡로', 'clock 30000', 'scr', 'clock 40000', 'scr')
        self.assertEqual(st, ['탄방동' + DOT + '계룡로'])
        self.assertIn('SCR 0 0', out)

    def test_a_long_line_scrolls_one_character_at_a_time_and_starts_over(self):
        full = '올림픽대로 잠실 방향 강변북로 진입'
        cmds = ['street ' + full]
        t = 20000
        for dt in [1000, 1000] + [500] * 20 + [1500, 500, 1500]:  # still 2 s, the steps, 1.5 s at the end, the start again
            t += dt
            cmds += ['clock %d' % t, 'scr']
        st, out = self.streets(*cmds)
        self.assertTrue(all(self.width(s) <= 1000 for s in st), st)
        self.assertEqual(st[0], full[:len(st[0])])
        self.assertLess(len(st[0]), len(full))
        self.assertEqual(st[1], full[len(full) - len(full.lstrip()):][1:1 + len(st[1])])  # one character on (2 s after the first)
        ends = [s for s in st if full.endswith(s)]
        self.assertTrue(ends, st)  # its end shows
        i = st.index(ends[0])
        self.assertEqual(st[i + 1], st[0])  # 1.5 s later the start again
        self.assertFalse([s for s in st if s.startswith(' ')])  # no space first

    def test_the_first_step_waits_two_seconds(self):
        st, _ = self.streets('street 올림픽대로 잠실 방향 강변북로 진입', 'clock 21500', 'scr', 'clock 21999', 'scr', 'clock 22000', 'scr')
        self.assertEqual(len(st), 2)

    def test_the_time_in_front_stays(self):
        full = '0:14' + DOT + '올림픽대로 잠실 방향 강변북로'
        cmds = ['street ' + full]
        t = 20000
        for dt in [2000] + [500] * 12:
            t += dt
            cmds += ['clock %d' % t, 'scr']
        st, _ = self.streets(*cmds)
        self.assertGreater(len(st), 3)
        self.assertTrue(all(s.startswith('0:14' + DOT) for s in st), st)
        self.assertTrue(all(self.width(s) <= 1000 for s in st), st)

    def test_the_same_line_again_keeps_its_place_a_new_one_starts_over(self):
        full = '올림픽대로 잠실 방향 강변북로 진입'
        st, _ = self.streets('street ' + full, 'clock 22000', 'scr', 'clock 22500', 'scr', 'street ' + full,
                             'street 강변북로 일산 방향 자유로 진입로')
        self.assertEqual(st[3], st[2])  # the redraw: where it was
        self.assertTrue('강변북로 일산 방향 자유로 진입로'.startswith(st[4]))

    def test_off_in_setup_or_on_a_6wa_the_line_as_before(self):
        full = '올림픽대로 잠실 방향 강변북로 진입'
        (self.dir / 'hud_scroll_off').write_text('1')
        st, _ = self.streets('optread', 'street ' + full, 'clock 23000', 'scr')
        self.assertEqual(st, [full])
        (self.dir / 'hud_scroll_off').unlink()
        st, _ = self.streets('street ' + full, 'clock 23000', 'scr', car='car6wa')
        self.assertEqual([s for s in st if s], [full])

    def test_it_stops_once_nothing_of_ours_shows(self):
        st, out = self.streets('street 올림픽대로 잠실 방향 강변북로 진입', 'onscreen 0', 'clock 23000', 'scr')
        self.assertEqual(len(st), 1)
        self.assertIn('SCR 0 1', out)

    def test_a_long_song_stays_until_it_has_shown_whole_20_s_at_most(self):
        out = self.run_h('clock 20000', 'car6', 'scrshow ♬ 짧은 곡', 'scrshow ♬ 아주 긴 노래 제목이 여기 있어요 - 가수 이름',
                         'scrshow ♬ ' + '가' * 60)
        ms = [int(l.split()[1]) for l in out if l.startswith('SHOWMS')]
        self.assertEqual(ms[0], 0)
        self.assertGreater(ms[1], 5000)
        self.assertGreater(ms[2], 20000)  # the song's own cap (kSongMaxMs) takes it to 20 s
        src = (ROOT / 'src' / 'hud.h').read_text()
        self.assertIn('show = show < kSongMs ? kSongMs : show > kSongMaxMs ? kSongMaxMs : show;', src)
        self.assertIn('kSongMaxMs = 20000', src)

    # ---- the quick look for a new maneuver, distance or street ----
    def route(self, idx, dist=450, road='가나로', path=None):
        t = ('@routeguidance\nroute_state:n:1\nmaneuver_state:n:0\ndist_to_maneuver:n:%u\ndist_to_maneuver_units:n:2\n'
             'dist_to_maneuver_string::%u\nmaneuver_index:n:%u\nmaneuver_type:n:2\nmaneuver_exit_angle:n:90\n'
             'maneuver_driving_side:n:0\nmaneuver_road::%s\nmaneuver_description::\nmaneuver_step_length:n:500\n') % (dist, dist, idx, road)
        (path or self.rg).write_text(t)

    def naps(self, nxt, *pre):
        self.route(3)
        alt = self.dir / 'next'
        if nxt:
            self.route(**nxt, path=alt)
        cmds = ['clock 20000', 'car6', *pre, 'enabled 1']
        if nxt:
            cmds.append('napchg %s' % alt)
        out = self.run_h(*cmds, 'nap', 'nap')
        return [l for l in out if l.startswith('NAP')]

    def test_nothing_new_sleeps_the_whole_half_second(self):
        self.assertEqual(self.naps(None, 'shown 1'), ['NAP 0', 'NAP 0'])

    def test_a_new_maneuver_distance_or_street_wakes_it_once(self):
        for nxt in ({'idx': 4}, {'idx': 3, 'dist': 400}, {'idx': 3, 'road': '다라로'}):
            self.assertEqual(self.naps(nxt, 'shown 1'), ['NAP 1', 'NAP 0'], nxt)  # the next nap: that is the base now

    def test_off_or_nothing_of_ours_on_show_as_before(self):
        (self.dir / 'hud_fast_off').write_text('1')
        self.assertEqual(self.naps({'idx': 4}, 'optread', 'shown 1'), ['NAP 0', 'NAP 0'])
        (self.dir / 'hud_fast_off').unlink()
        self.assertEqual(self.naps({'idx': 4}, 'shown 0'), ['NAP 0', 'NAP 0'])

    def test_the_worker_sleeps_through_napfor(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        self.assertIn('napFor(g_noFile && !g_shown && !g_scr.on ? 1000000', src)
        self.assertNotIn('    usleep(g_noFile && !g_shown ? 1000000', src)
        self.assertIn('    scrollStep();  // v1.9.05', src)

    # ---- Setup's two rows, the install's tick ----
    def test_setup_rows(self):
        x = (ROOT / 'plugin' / 'CarPlayMenu.xml').read_text()
        app = ET.fromstring(x[x.index('<pluginApps'):]).find('pluginApp')
        setup = app.find("hmiStates/hmiState[@id='159']/components")
        rows = [(int(c.get('action')), int(c.get('model')), int(c.get('textModel'))) for c in setup if c.tag == 'checkbox']
        self.assertEqual(rows[-2:], [(250, 251, 252), (254, 255, 256)])
        texts = (ROOT / 'src' / 'texts.py').read_text()
        self.assertIn("64: 'Quick redraw on a new turn'", texts)
        self.assertIn("65: 'Scroll long street names'", texts)
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        self.assertIn('{ "hud_fast_off", 250, 251, "Quick redraw on a new turn", true, true }', cpm)
        self.assertIn('{ "hud_scroll_off", 254, 255, "Scroll long street names", true, true }', cpm)
        out = self.run_h('clock 20000', 'optread')
        self.assertTrue([l for l in out if 'quick redraw on a new turn on, long street names scroll on' in l])

    def test_install_and_copy_keep_their_tick(self):
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        i = cpm.index('  if (st == 2 && g_app) {')
        tail = cpm[i:i + 900]
        self.assertRegex(tail, r'if \(kind == 0\)\s+usleep\(1000000\);\s+if \(g_runs != run\)[^\n]*\n\s+return 0;\s+'
                               r'g_app->updateModel\(model, true\);\s+if \(kind != 2\)\s+return 0;\s+usleep\(5000000\);')
        usb = (ROOT / 'plugin' / 'usb.sh').read_text()
        self.assertNotIn('sync 2>/dev/null  # v1.9.05', usb)  # hu-omap has no sync command

if __name__ == '__main__':
    unittest.main()
