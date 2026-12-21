"""v1.8.04 (CPA_own): the BMW navigation's start-up after the head unit's boot (onData, bootFixStep: everything of ours drawn again
1.5 s after its last call, in the first 2 min, not during a warning), the cluster's N white at night too (card and tape), and
Setup's street / compass options apart (the compass alone: the compass and tape, empty texts); on test_hud_6wb_path.py's fake
cluster, as test_hud_v1803.py."""
import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tests' / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


v1803 = _load('v1803', 'test_hud_v1803.py')
v1802, p6 = v1803.v1802, v1803.p6
c17, polys, fills, pos_bytes, text_of = v1802.c17, v1802.polys, v1802.fills, v1802.pos_bytes, v1802.text_of

EXTRA = r"""
    else if (!strcmp(cmd, "bootans")) {  // bootans <inst> <fkt>: the cluster's answer to the BMW navigation (not to us)
      unsigned i = 0, f = 0;
      sscanf(line + 8, "%x %x", &i, &f);
      unsigned char d[3] = { 0, 0x1a, 0 };
      inject(0x82, (unsigned char)i, g_host, 0x200d, (unsigned short)f, 0xD, d, 3);
      printf("BOOTAT %u\n", (unsigned)g_bootFixAt);
    }
    else if (!strcmp(cmd, "nightmsg")) {  // nightmsg <0|1>: the HMI's CarPlaySetNightMode as it passes
      unsigned v = 0;
      sscanf(line + 9, "%u", &v);
      unsigned char d[1] = { (unsigned char)v };
      inject(0x24, 0x70, 0x2022, 0x200b, 0xCD7, 0, d, 1);
      printf("NIGHT %d OWN %d\n", g_night, (int)g_nightOwn);
    }
    else if (!strcmp(cmd, "nightr")) { printf("NIGHTFILE %d\n", nightRead()); }
    else if (!strcmp(cmd, "bootstep")) { g_addrRedo = false; bootFixStep(); printf("BOOTFIX %d AT %u\n", (int)g_addrRedo, (unsigned)g_bootFixAt); }
"""
F, STREET, DIST, UNIT, BUFA, BUFB, LA, LB = 0x17, 0x1A, 0x1B, 0x1C, 0x1F, 0x20, 0x23, 0x24
DOT = ' · '


class HudV1804(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1804-')
        d = Path(cls.tmp.name)
        cls.dir = d
        cls.posfile = d / 'pos'
        cls.rg = d / 'routeguidance'
        cls.nightfile = d / 'night'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        h = h.replace(anchor, v1802.EXTRA + v1803.EXTRA + EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]')
        main = 'int main() {\n  g_log = logLine;'
        assert main in h
        h = h.replace(main, v1803.FAKE + main + '\n  g_song = fakeSong;', 1)
        (d / 'h.cpp').write_text(h)
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s"' % cls.rg,
                        '-DHUD_POS="%s"' % cls.posfile, '-DHUD_NIGHT="%s"' % cls.nightfile, '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.cpp')],
                       check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for f in (self.posfile, self.rg, self.nightfile, *(self.dir / n for n in ('hud_time_off', 'hud_offnavi_off', 'hud_compass_off', 'hud_song_off'))):
            if f.exists():
                f.unlink()

    run_h = v1803.HudV1803.run_h
    scenes = v1803.HudV1803.scenes
    texts = staticmethod(v1803.HudV1803.texts)

    @staticmethod
    def vals(out, key):
        return [l for l in out if l.startswith(key)]

    # ---- the BMW navigation's start-up ----
    def test_boot_texts_set_a_redraw(self):
        """its texts on 82/02 (no text of ours for 2 s): everything of ours 1.5 s after the last; not before"""
        out = self.run_h('clock 39000', 'car6', 'bootans 2 210', 'clock 39400', 'bootans 2 210', 'clock 40800', 'bootstep',
                         'clock 40900', 'bootstep')
        self.assertEqual(self.vals(out, 'BOOTAT'), ['BOOTAT 40500', 'BOOTAT 40900'])
        self.assertEqual(self.vals(out, 'BOOTFIX'), ['BOOTFIX 0 AT 40900', 'BOOTFIX 1 AT 0'])
        self.assertIn('v1.8.04 the BMW navigation\'s start-up wrote on the terminals: everything of ours drawn again (1)', '\n'.join(out))

    def test_boot_setup_answers(self):
        """the set-up on 82/00 (0x200, 0x22B, 0x226) too; another function (a picture call's answer) not"""
        for f in ('200', '22b', '226'):
            out = self.run_h('clock 30000', 'car6', 'bootans 0 %s' % f)
            self.assertEqual(self.vals(out, 'BOOTAT'), ['BOOTAT 31500'], f)
        out = self.run_h('clock 30000', 'car6', 'bootans 0 21b', 'bootans 2 204')
        self.assertEqual(self.vals(out, 'BOOTAT'), ['BOOTAT 0', 'BOOTAT 0'])

    def test_boot_not_after_two_minutes(self):
        out = self.run_h('clock 120000', 'car6', 'bootans 2 210', 'clock 125000', 'bootstep')
        self.assertEqual(self.vals(out, 'BOOTAT'), ['BOOTAT 0'])
        self.assertEqual(self.vals(out, 'BOOTFIX'), ['BOOTFIX 0 AT 0'])

    def test_boot_not_during_a_warning(self):
        """a speed camera warning: its texts are the warning's, not a start-up; a fix due when a warning starts is dropped"""
        out = self.run_h('clock 40000', 'car6', 'hold', 'bootans 2 210', 'unhold', 'bootans 2 210', 'hold', 'clock 42000',
                         'bootstep')
        self.assertEqual(self.vals(out, 'BOOTAT'), ['BOOTAT 0', 'BOOTAT 41500'])
        self.assertEqual(self.vals(out, 'BOOTFIX'), ['BOOTFIX 0 AT 0'])

    def test_boot_our_own_text_answers_not_counted(self):
        """an answer within 2 s of a text of ours may be ours (seen going to the BMW navigation too): not counted"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        out = self.run_h('clock 40000', 'car6', pos, c17(0, 30), 'addr', 'clock 41000', 'bootans 2 210', 'clock 42100',
                         'bootans 2 210')
        self.assertEqual(self.vals(out, 'BOOTAT'), ['BOOTAT 0', 'BOOTAT 43600'])

    def test_boot_at_most_five(self):
        cmds = ['clock 30000', 'car6']
        for k in range(7):
            t = 30000 + k * 5000
            cmds += ['clock %d' % t, 'bootans 2 210', 'clock %d' % (t + 1600), 'bootstep']
        out = self.run_h(*cmds)
        self.assertEqual([l.split()[1] for l in self.vals(out, 'BOOTFIX')], ['1', '1', '1', '1', '1', '0', '0'])

    def test_boot_redraw_draws_the_position_again(self):
        """the position screen drawn before the start-up: after the fix, the panel, the texts and the compass again"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, out = self.scenes(pos, c17(0, 30), 'addr', 'clock 40000', 'bootans 2 210', 'clock 41600', 'bootstep', c17(0, 30), 'addr')
        self.assertIn('BOOTFIX 1 AT 0', out)
        self.assertIn('가나다동%s가나로' % DOT, self.texts(sc[1], 2, STREET))
        self.assertTrue(polys(sc[1], 2, BUFA) + polys(sc[1], 2, BUFB))
        self.assertIn((2, 0xc07), [(i, f) for i, f, d in sc[1]])

    def test_boot_wired(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        w = src[src.index('void *worker(void *) {'):]
        self.assertIn('posAskStep();  // v1.8.02\n    bootFixStep();  // v1.8.04', w)
        self.assertIn('const u32 kBootFixMs = 120000, kBootFixWaitMs = 1500;', src)

    # ---- the cluster's N at night ----
    def test_night_n_white_on_both(self):
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, _ = self.scenes('night 1', pos, c17(0, 30), 'addr')
        for inst in (0, 2):
            f = fills(sc[0], inst, BUFA) + fills(sc[0], inst, BUFB) + fills(sc[0], inst, LA) + fills(sc[0], inst, LB)
            self.assertIn(6, f, inst)
            self.assertNotIn(8, f, inst)
        self.assertIn(', N white (night)', (ROOT / 'src' / 'hud.h').read_text())

    # ---- v1.9: day / night from the menu's listener ----
    def test_night_file_from_the_listener(self):
        """the menu's listener (from the boot) writes the HMI's night mode; the drawing process (mm-ipod) does not write it"""
        out = self.run_h('nightr', 'nightmsg 1', 'nightr')
        self.assertEqual(self.vals(out, 'NIGHTFILE'), ['NIGHTFILE -1', 'NIGHTFILE -1'])
        self.assertIn('NIGHT 1 OWN 1', out)
        out = self.run_h('listen 1', 'nightmsg 1', 'nightr', 'nightmsg 0', 'nightr')
        self.assertEqual(self.vals(out, 'NIGHTFILE'), ['NIGHTFILE 1', 'NIGHTFILE 0'])

    def test_night_file_not_whole(self):
        for bad in ('', 'night', 'night2\n', 'nite1\n', 'night1'):
            self.nightfile.write_text(bad)
            self.assertEqual(self.vals(self.run_h('nightr'), 'NIGHTFILE'), ['NIGHTFILE -1'], bad)

    def test_night_worker_takes_the_file(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        w = src[src.index('void *worker(void *) {'):]
        self.assertIn('if (!g_nightOwn && !g_listenOnly && ++nightTick % 4 == 1) {', w)
        i = w.index('++nightTick % 4 == 1')
        self.assertLess(i, w.index('if (g_night != lastNight)'))
        self.assertIn('int fn = nightRead();\n      if (fn >= 0 && fn != g_night && !g_nightOwn) {\n        g_night = fn;', w)

    # ---- v1.9: the engine off: nothing of ours drawn (the v1.8.05/v1.8.06 try out: the cluster answered, never showed it) ----
    def test_engine_off_draws_nothing(self):
        """the ignition's "off" only logged; the driving time goes on counting (v2.2: it does not start again at the next 'on')"""
        out = self.run_h('clock 20000', 'clock 1520000', 'ign 0', 'clock 1525000', 'drive', 'ign 1', 'drive')
        self.assertIn('v1.8.03 ignition off (e0/00 543)', '\n'.join(out))
        self.assertEqual([l for l in out if l.startswith('DRIVE')], ['DRIVE [0:25]', 'DRIVE [0:25]'])
        src = (ROOT / 'src' / 'hud.h').read_text()
        for gone in ('parkStep', 'parkText', 'g_parkMs', 'v1.9 engine off'):
            self.assertNotIn(gone, src)
        self.assertIn('if (!init || !g_optSong) {', src)

    # ---- the options apart ----
    def test_compass_alone(self):
        """the street and drive time off, the compass on: the compass and tape, the texts empty"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        (self.dir / 'hud_offnavi_off').write_text('1')
        sc, out = self.scenes('optread', pos, c17(0, 30), 'addr')
        self.assertTrue(polys(sc[0], 2, BUFA) + polys(sc[0], 2, BUFB))
        self.assertFalse([t for t in self.texts(sc[0], 2, STREET) + self.texts(sc[0], 0, STREET) if t.strip()])
        self.assertFalse([t for t in self.texts(sc[0], 2, DIST) + self.texts(sc[0], 2, UNIT) if t.strip()])

    def test_street_alone(self):
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        (self.dir / 'hud_compass_off').write_text('1')
        sc, out = self.scenes('optread', pos, c17(0, 30), 'addr')
        self.assertFalse(polys(sc[0], 2, BUFA) + polys(sc[0], 2, BUFB))
        self.assertIn('가나다동%s가나로' % DOT, self.texts(sc[0], 2, STREET))

    def test_worker_either_option(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        self.assertIn('addrOn() && (g_optAddr || g_optCompass)', src)
        self.assertIn('if (!g_optAddr)  // v1.8.04: the compass alone (Street name and drive time off, Compass on): the texts empty\n    txt[0] = drv[0] = 0;', src)


if __name__ == '__main__':
    unittest.main()
