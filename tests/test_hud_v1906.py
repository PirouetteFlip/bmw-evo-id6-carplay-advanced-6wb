"""v1.9.06 (CPA_own): the street line no longer scrolls (v1.9.05's scroll out: the cells cut a long line again, a song 5 s), the
worker still wakes within 0.1 s for a new maneuver (napFor; the switch file hud_fast_off only, Setup's two v1.9.05 rows out), the
minutes left never go up by one (minutesShown), the departure line in two screens in turn (departText), the menu's "Other
(automatic)" on a 6WB as the menu's 6WB (g_auto6wb), Test: separators (septest), a handler for every option row, and "Install
update from USB" / "Copy logs to USB" keeping their tick; on test_hud_6wb_path.py's fake cluster."""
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
    else if (!strcmp(cmd, "napchg")) { snprintf(g_chgFrom, sizeof g_chgFrom, "%s", line + 7); g_chgAt = 2; }  // the file replaced after 2 sleeps
    else if (!strcmp(cmd, "enabled")) g_enabled = a != 0;
    else if (!strcmp(cmd, "nap")) { unsigned w0 = g_fastWakes; napFor(500000, false); printf("NAP %u\n", g_fastWakes - w0); }
    else if (!strcmp(cmd, "mins")) {  // mins <seconds to the arrival> <route load ms>
      Guide g; memset(&g, 0, sizeof g); unsigned s = 0, l = 0; sscanf(line + 5, "%u %u", &s, &l);
      g.eta = g_fakeUtc + s; g.loadMs = l; printf("MINS %u\n", minutesShown(g));
    }
    else if (!strcmp(cmd, "dep")) {  // dep <ms since the departure> <seconds to the arrival> <remaining> <destination>
      Guide g; memset(&g, 0, sizeof g); unsigned in = 0, s = 0; char rem[16] = "", dest[96] = ""; sscanf(line + 4, "%u %u %15s %95s", &in, &s, rem, dest);
      g.eta = g_fakeUtc + s; g.loadMs = 7; if (strcmp(rem, "-")) strcpy(g.remS, rem); if (strcmp(dest, "-")) strcpy(g.dest, dest);
      g_departAt = nowMs() - in; if (!g_departAt) g_departAt = 1;
      printf("DEP [%s]\n", g.dest);  // v1.9.18: the departure line is the destination (departText out)
    }
    else if (!strcmp(cmd, "autolearn")) g_autoLearn = a != 0;
    else if (!strcmp(cmd, "readcar")) readCar();
    else if (!strcmp(cmd, "use6wb")) use6wb("test");
    else if (!strcmp(cmd, "use6wa")) use6wa("test", 0, 0);
    else if (!strcmp(cmd, "fh")) printf("FH %d %d %d\n", fixedHandles(), addrOn(), laneCellMode());
    else if (!strcmp(cmd, "septest")) { g_scKind = 6; g_scStep = 0; g_scAt = 1; scriptStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "scstep")) { u32 s0 = g_scStep, a0 = g_scAt; bool r = scriptStep(); if (g_scStep != s0 || (a0 && !g_scAt)) printf("SCENE\n"); printf("RUN %d\n", r); }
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
STREET, DIST = 0x1A, 0x1B
DOT = ' · '
NOW = 1765000000


class HudV1906(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1906-')
        d = Path(cls.tmp.name)
        cls.dir = d
        cls.rg = d / 'routeguidance'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        extra = v1802.EXTRA.replace('    else if (!strcmp(cmd, "scstep"))', '    else if (!strcmp(cmd, "scstep_v1802"))')
        h = h.replace(anchor, extra + v1803.EXTRA + EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]')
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
        for n in ('hud_fast_off', 'routeguidance', 'next'):
            if (self.dir / n).exists():
                (self.dir / n).unlink()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def streets(self, *cmds, car='car6'):
        """the street cell's texts sent to the cluster (82/00), in order"""
        out = self.run_h('clock 20000', car, 'onscreen 1', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        return [text_of(d) for _, i, f, d in p6.Hud6wbPath.calls(out) if f == 0x210 and d[1] == STREET and i == 0], out

    # ---- no scroll ----
    def test_a_long_line_goes_whole_the_cell_cuts_it(self):
        full = '올림픽대로 잠실 방향 강변북로 진입'
        st, _ = self.streets('street ' + full, 'clock 23000', 'clock 30000')
        self.assertEqual(st, [full])

    def test_the_scroll_is_gone_and_a_song_shows_5_s(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        for gone in ('scrollStep', 'scrShowMs', 'g_scr', 'setText0', 'g_optScroll', 'hud_scroll_off', 'kSongMaxMs'):
            self.assertNotIn(gone, src)
        self.assertIn('const u32 kSongMs = 5000, kSongWaitMs = 15000;', src)
        self.assertIn('g_songUntil = now + kSongMs;', src)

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

    def test_the_switch_file_or_nothing_of_ours_on_show_as_before(self):
        (self.dir / 'hud_fast_off').write_text('1')
        self.assertEqual(self.naps({'idx': 4}, 'optread', 'shown 1'), ['NAP 0', 'NAP 0'])
        (self.dir / 'hud_fast_off').unlink()
        self.assertEqual(self.naps({'idx': 4}, 'shown 0'), ['NAP 0', 'NAP 0'])

    def test_the_worker_sleeps_through_napfor(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        self.assertIn('napFor(g_noFile && !g_shown ? 1000000', src)
        self.assertNotIn('    usleep(g_noFile && !g_shown ? 1000000', src)

    # ---- the minutes left near the arrival ----
    def test_minutes_never_go_up_by_one(self):
        out = self.run_h('clock 20000', 'utc %d' % NOW, 'mins 130 5', 'mins 70 5', 'mins 50 5', 'mins 65 5', 'mins 50 5',
                         'mins 70 5', 'mins 59 5', 'mins 0 5')
        self.assertEqual([l for l in out if l.startswith('MINS')], ['MINS 2', 'MINS 1', 'MINS 0', 'MINS 0', 'MINS 0', 'MINS 0',
                                                                     'MINS 0', 'MINS 0'])

    def test_minutes_go_up_by_more_than_one_and_start_over_for_a_new_route(self):
        out = self.run_h('clock 20000', 'utc %d' % NOW, 'mins 70 5', 'mins 130 5', 'mins 200 5', 'mins 50 5', 'mins 70 9')
        self.assertEqual([l for l in out if l.startswith('MINS')], ['MINS 1', 'MINS 1', 'MINS 3', 'MINS 0', 'MINS 1'])

    # ---- the departure line ----
    def deps(self, *cases):
        cmds = ['clock 60000', 'utc %d' % NOW]
        for c in cases:
            cmds.append('dep ' + c)
        return [l[5:-1] for l in self.run_h(*cmds) if l.startswith('DEP [')]

    def test_the_departure_code(self):
        """v1.9.18 (the owner, 2026-12-14 22:25): the departure line in two screens (v1.9.06-v1.9.17) is out: the street line
        shows the destination, the HUD's bitmap the time and distance left"""
        src = (ROOT / 'src' / 'hud.h').read_text()
        self.assertNotIn('kDepartSwapMs', src)
        self.assertNotIn('departText', src)
        self.assertIn('const u32 kDepartMs = 10000;', src)
        self.assertIn('copyS(g.road, sizeof g.road, g.dest);', src)
        self.assertIn('u32 m = minutesShown(g);', (ROOT / 'src' / 'hudbg.h').read_text())

    # ---- Other (automatic) on a 6WB ----
    def test_other_found_a_6wb_is_the_menus_6wb(self):
        out = self.run_h('clock 20000', 'carauto', 'autolearn 0', 'fh', 'use6wb', 'fh', 'use6wa', 'fh')
        self.assertEqual([l for l in out if l.startswith('FH')], ['FH 0 0 0', 'FH 1 1 1', 'FH 0 0 0'])
        self.assertTrue([l for l in out if 'v1.9.06 car type Other (automatic) on a 6WB' in l])
        self.assertTrue([l for l in out if 'fixed handles (v1.6.03): panel 23 street 26' in l])

    def test_the_switch_file_keeps_other_learning(self):
        out = self.run_h('clock 20000', 'carauto', 'autolearn 1', 'use6wb', 'fh')
        self.assertEqual([l for l in out if l.startswith('FH')], ['FH 0 0 0'])
        (self.dir / 'hud_auto_learn').write_text('1')
        try:
            out = self.run_h('clock 20000', 'autolearn 0', 'readcar', 'carauto', 'use6wb', 'fh')
            self.assertEqual([l for l in out if l.startswith('FH')], ['FH 0 0 0'])
        finally:
            (self.dir / 'hud_auto_learn').unlink()

    def test_the_menus_6wa_found_a_6wb_stays_as_it_was(self):
        out = self.run_h('clock 20000', 'car6wa', 'use6wb', 'fh')
        self.assertEqual([l for l in out if l.startswith('FH')], ['FH 0 0 0'])

    def test_the_menu_other_last_and_still_the_default(self):
        x = (ROOT / 'plugin' / 'CarPlayMenu.xml').read_text()
        app = ET.fromstring(x[x.index('<pluginApps'):]).find('pluginApp')
        rb = [c.get('action') for c in app.find("hmiStates/hmiState[@id='121']/components") if c.tag == 'radiobutton']
        self.assertEqual(rb, ['125', '127', '128', '163', '246', '124'])
        texts = (ROOT / 'src' / 'texts.py').read_text()
        self.assertIn("27: 'Other (automatic)'", texts)
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        self.assertIn('{ 124, 129, "auto", "Other (automatic)" }', cpm)  # the word as before: no file is still this row

    # ---- Test: separators ----
    def test_separators_test(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        body = re.search(r'const StScene kSt\[\] = \{(.*?)\n\};', src, re.S).group(1)
        labels = [int(x) for x in re.findall(r'^\s*\{(\d+), \d', body, re.M)]
        self.assertEqual(labels, [1, 2, 3, 4, 5] * 2)
        cmds, t = ['septest'], 20000
        for _ in labels:
            t += 3000
            cmds += ['clock %d' % t, 'scstep']
        out = self.run_h('clock 20000', 'car6', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        calls = p6.Hud6wbPath.calls(out)
        st = [text_of(d) for _, i, f, d in calls if f == 0x210 and d[1] == STREET and i == 0]
        di = [text_of(d) for _, i, f, d in calls if f == 0x210 and d[1] == DIST and i == 0]
        name = '가나다라마바사아'
        seps = [' · ', '·', ' ', ' | ', '|']
        self.assertEqual([s for s in st if s], ['0:10' + p + name for p in seps] * 2)
        self.assertEqual([s for s in di if s], ['1', '2', '3', '4', '5'] * 2)
        self.assertIn('v1.9.06 test (separators): over', '\n'.join(out))
        # v1.9.14: the Tests row is out (the owner: done, kept as it is); the word stays on the test channel
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        self.assertNotIn('"septest\\n"', cpm)
        # v2.0: the Tests folder again, without the separators (Test: picture swap, Test: sample screens)
        t = (ROOT / 'plugin' / 'CarPlayMenu-tests.xml').read_text()
        self.assertIn('action="440"', t)
        self.assertIn('action="450"', t)
        self.assertNotIn('action="221"', t)

    # ---- Setup, the handlers, the install's tick ----
    def test_setup_back_to_its_four_rows_and_a_handler_for_every_row(self):
        x = (ROOT / 'plugin' / 'CarPlayMenu.xml').read_text()
        app = ET.fromstring(x[x.index('<pluginApps'):]).find('pluginApp')
        setup = app.find("hmiStates/hmiState[@id='159']/components")
        rows = [int(c.get('action')) for c in setup if c.tag == 'checkbox']
        self.assertEqual(rows, [234, 230, 147])  # v2.9: the arrival time in the bitmap pages, the song title a page  # v2.4: the bitmap's row is a button (730);  # v1.9.09: the one Debug log row last; v1.9.16: HUD bitmap guidance
        self.assertFalse(re.search(r'id="25[0-7]"', x))
        texts = (ROOT / 'src' / 'texts.py').read_text()
        self.assertNotIn("64: '", texts)
        self.assertNotIn("65: '", texts)
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        self.assertNotIn('OPT_FAST', cpm)
        self.assertNotIn('OPT_SCROLL', cpm)
        self.assertIn('static_assert(sizeof stubs / sizeof stubs[0] == OPT_N', cpm)
        enum = re.search(r'enum \{\n  OPT_FS,(.*?)OPT_N\n\};', cpm, re.S).group(1)
        n_opts = 1 + len(re.findall(r'^\s+OPT_\w+,', enum, re.M))
        stubs = re.search(r'static const Stub stubs\[\] = \{(.*?)\};', cpm, re.S).group(1)
        self.assertEqual(len([s for s in stubs.split(',') if s.strip()]), n_opts)
        out = self.run_h('clock 20000', 'optread')
        self.assertTrue([l for l in out if 'quick redraw on a new turn on' in l])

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
