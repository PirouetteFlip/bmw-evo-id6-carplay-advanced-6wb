"""v1.8.03 (CPA_own): the departure screen (hud.h routeScreen, departText: only for a route loaded in this session), the time left
rounded down, Setup's four options (optRead: hud_time_off, hud_offnavi_off, hud_compass_off, hud_song_off), the song's title
(songStep, songPanelStep; rghook.c on_np / rg_song), the ignition only logged, the driving time from the head unit's start (ignSeen), the compass's new
cluster card and tape (src/hudcompass.h), and the worker's rules (a stopped route cleared after 1 s, the route's end no longer ending
a speed camera warning, one redraw without a route after a warning); on test_hud_6wb_path.py's fake cluster."""
import importlib.util
import os
import re
import shutil
import struct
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


v1802 = _load('v1802', 'test_hud_v1802.py')
p6, c17, polys, fills, pos_bytes, text_of = v1802.p6, v1802.c17, v1802.polys, v1802.fills, v1802.pos_bytes, v1802.text_of
lanes = _load('rglanes', 'test_rghook_lanes.py')

EXTRA = r"""
    else if (!strcmp(cmd, "noscroll")) {}  // v1.9.05 (no scroll since v1.9.06: nothing to do)
    else if (!strcmp(cmd, "car6wa")) g_car = kCar6wa;  // v1.9.04: the menu's 6WA (the 6WA layout, no use6wb)
    else if (!strcmp(cmd, "carauto")) g_car = kCarAuto;
    else if (!strcmp(cmd, "addron")) printf("ADDRON %d\n", addrOn());
    else if (!strcmp(cmd, "song")) {  // song <title>|<artist>: what rghook would hand over (the first is the session's)
      const char *t = line + 5, *bar = strchr(t, '|');
      size_t n = bar ? (size_t)(bar - t) : strlen(t);
      memcpy(g_fsTitle, t, n); g_fsTitle[n] = 0;
      strcpy(g_fsArtist, bar ? bar + 1 : "");
      if (g_fsKnown) g_fsSeq++;
      g_fsKnown = 1;
    }
    else if (!strcmp(cmd, "songstep")) { const char *s = songStep(); printf("SONG [%s]\n", s ? s : "-"); }
    else if (!strcmp(cmd, "panel")) { songPanelStep(songStep()); printf("SCENE\n"); }
    else if (!strcmp(cmd, "addrs")) { addrStep(songStep()); printf("SCENE\n"); }
    else if (!strcmp(cmd, "optread")) optRead();
    else if (!strcmp(cmd, "opts")) printf("OPTS %d %d %d %d\n", g_optEta, g_optAddr, g_optCompass, g_optSong);
    else if (!strcmp(cmd, "ign")) { unsigned char d[10] = {3, (unsigned char)a, 0, 0, 0, 6, 6, 0xb4, 0, 0}; inject(0xe0, 0, 0x0101, 0x2022, 0x543, 0xC, d, 10); }
    else if (!strcmp(cmd, "drive")) { char o[16]; driveText(o, sizeof o); printf("DRIVE [%s]\n", o); }
    else if (!strcmp(cmd, "tidy")) { char o[96]; songTidy(line + 5, o, sizeof o); printf("TIDY [%s]\n", o); }
"""
FAKE = r"""
char g_fsTitle[128], g_fsArtist[128];
unsigned g_fsSeq; int g_fsKnown;
int fakeSong(char *t, char *a, unsigned cap, unsigned *seq) {
  snprintf(t, cap, "%s", g_fsTitle); snprintf(a, cap, "%s", g_fsArtist); *seq = g_fsSeq; return g_fsKnown;
}
"""
F, STREET, DIST, UNIT, BUFA, BUFB, LA, LB = 0x17, 0x1A, 0x1B, 0x1C, 0x1F, 0x20, 0x23, 0x24
DOT = ' · '
NOTE = '» '  # v2.4: until a text with Hangul was taken (then '♬ ': test_song_mark_by_the_font)
NOW = 1000000000


class HudV1803(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1803-')
        d = Path(cls.tmp.name)
        cls.dir = d
        cls.posfile = d / 'pos'
        cls.rg = d / 'routeguidance'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        h = h.replace(anchor, v1802.EXTRA + EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]')
        main = 'int main() {\n  g_log = logLine;'
        assert main in h
        h = h.replace(main, FAKE + main + '\n  g_song = fakeSong;', 1)
        (d / 'h.cpp').write_text(h)
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s"' % cls.rg,
                        '-DHUD_POS="%s"' % cls.posfile, '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.cpp')],
                       check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for f in (self.posfile, self.rg, *(self.dir / n for n in ('hud_time_off', 'hud_offnavi_off', 'hud_compass_off', 'hud_song_off'))):
            if f.exists():
                f.unlink()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def scenes(self, *cmds):
        out = self.run_h('clock 20000', 'car6', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append([(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(cur)])
                cur = []
            elif not l.startswith('RUN'):
                cur.append(l)
        return parts, out

    @staticmethod
    def texts(calls, inst, h):
        return [text_of(d) for i, f, d in calls if f == 0x210 and i == inst and d[1] == h]

    def route(self, state=1, man=None, eta=0, dest='가나다수영장', rem='3.2', units=0, road='가나로', load=0):
        t = ('@routeguidance\nroute_state:n:%u\nmaneuver_state:n:0\ndist_to_maneuver:n:450\ndist_to_maneuver_units:n:2\n'
             'dist_to_maneuver_string::450\ndistance_remaining:n:3200\ndistance_remaining_string::%s\ncurrent_road::\n'
             'destination::%s\nsource::\neta:n:%u\ndistance_remaining_units:n:%u\nroute_load_ms:n:%u\n') % (state, rem, dest, eta, units, load)
        if man is not None:
            t += ('maneuver_index:n:%u\nmaneuver_type:n:2\nmaneuver_exit_angle:n:90\nmaneuver_driving_side:n:0\nmaneuver_road::%s\n'
                  'maneuver_description::\nmaneuver_step_length:n:500\n') % (man, road)
        self.rg.write_text(t)

    @staticmethod
    def rs(out):
        return [l for l in out if l.startswith('RS')]

    # ---- v1.9.04: the route's texts with the menu's 6WA ----
    def test_departure_and_time_on_the_menu_6wa(self):
        """the menu's 6WA (6WA layout): the departure line, then the time left in front of the road; Automatic: neither"""
        self.route(man=3, eta=NOW + 13 * 60 + 59, load=777)
        out = self.run_h('clock 20000', 'car6wa', 'utc %d' % NOW, 'rs', 'clock 30100', 'rs')
        rs = self.rs(out)
        self.assertIn('road [가나다수영장]', rs[0])  # v1.9.18: the departure: the destination (the time left is the HUD bitmap's)
        self.assertIn('road [가나로]', rs[1])
        self.route(eta=NOW + 75 * 60, load=778)
        rs = self.rs(self.run_h('clock 20000', 'car6wa', 'utc %d' % NOW, 'rs'))
        self.assertIn('have 1 type 11', rs[0])
        self.route(man=3, eta=NOW + 13 * 60 + 59, load=779)
        rs = self.rs(self.run_h('clock 20000', 'carauto', 'utc %d' % NOW, 'rs'))
        self.assertIn('road [가나로]', rs[0])

    def run6wa(self, *cmds):
        out = self.run_h('clock 20000', 'car6wa', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        return [(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(out)], out

    @staticmethod
    def corners(calls):
        pts = []
        for i, f, d in calls:
            if f == 0x21D:
                pts += [(int.from_bytes(d[6 + 4 * j:8 + 4 * j], 'big'), int.from_bytes(d[8 + 4 * j:10 + 4 * j], 'big')) for j in range(d[5])]
        return pts

    def test_position_and_compass_on_the_menu_6wa(self):
        """the menu's 6WA without a route: "dong · road" in street cell 2, the driving time in 3, the unit 4 empty, the panel 1
        shown, the compass (cell 4) in the 6WA box (70,20)-(170,120) of picture 5/6, no c07 (the 6WB HUD's fix); lost: grey, no pointer"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        calls, out = self.run6wa(pos, c17(900, 30), 'addr')
        texts = {d[1]: text_of(d) for i, f, d in calls if f == 0x210}
        self.assertEqual(texts.get(2), '가나다동%s가나로' % DOT)
        self.assertEqual(texts.get(3), '0:00')
        self.assertEqual(texts.get(4), '')
        self.assertIn((0x204, 1), [(f, d[1]) for i, f, d in calls if f == 0x204 and d[2] == 1])
        self.assertFalse([1 for i, f, d in calls if f == 0xC07])
        pts = self.corners(calls)
        self.assertGreater(len(pts), 50)
        self.assertTrue(all(70 <= x <= 170 and 20 <= y <= 120 for x, y in pts), (min(pts), max(pts)))
        self.assertTrue({d[1] for i, f, d in calls if f == 0x21D} <= {5, 6})
        self.assertEqual({d[2] for i, f, d in calls if f == 0x21B}, {2, 3, 4, 8})
        self.assertIn('v1.8.02 compass: heading 90.0', '\n'.join(out))
        lost, _ = self.run6wa(pos, c17(900, 30, fix=2), 'addr')
        self.assertEqual({d[2] for i, f, d in lost if f == 0x21B}, {3})
        self.assertLess(len(self.corners(lost)), len(pts))  # the pointer left out

    def test_position_screen_gate(self):
        """the worker's gate (addrOn): the menu's 6WB and 6WA; Automatic (even if it turns out a 6WA): no, as before"""
        self.assertIn('ADDRON 1', self.run_h('clock 20000', 'car6wa', 'addron'))
        self.assertIn('ADDRON 1', self.run_h('clock 20000', 'car6', 'addron'))
        self.assertIn('ADDRON 0', self.run_h('clock 20000', 'carauto', 'addron'))

    def test_compass_cell_6wa(self):
        """hudcompass.h's cell 4: 100 x 100, every heading, the first four cells as before (v1.8.03's 782 pieces)"""
        h = (ROOT / 'src' / 'hudcompass.h').read_text()
        self.assertIn('const int kCells = 5, kDirs = 16;', h)
        rows = re.findall(r'^  \{(\{.*)\},$', h.split('kDir[kCells][kDirs]')[1], re.M)
        self.assertEqual(len(rows), 5)
        # v2.1: cells 0 and 2 are the heading arrow now; cell 4 (the card) follows the first four cells' pieces
        firsts = [[tuple(int(v) for v in d) for d in re.findall(r'\{(\d+), (\d+)\}', r)] for r in rows]
        self.assertEqual(firsts[4][0][0], firsts[3][15][0] + firsts[3][15][1])

    def test_source_6wa(self):
        s = (ROOT / 'src' / 'hud.h').read_text(encoding='utf-8')
        self.assertIn('return (fixedHandles() && g_6wb) || (g_car == kCar6wa && !g_6wb);', s)
        self.assertIn('if (!rOn || !routeTextOn())', s)
        self.assertIn('return cmp6wa(dir, lost);  // v1.9.04', s)

    # ---- the departure screen ----
    def test_departure_with_a_turn(self):
        """a route loaded here with a turn already there (GPS fix): the turn's picture and distance at once, the street line the
        destination for 10 s (v1.9.18; v1.9.06-v1.9.17: "0:13 · 3.2km 남음" and the destination in turn), then the road alone"""
        self.route(man=3, eta=NOW + 13 * 60 + 59, load=777)
        sc, out = self.scenes('utc %d' % NOW, 'rs', 'clock 29900', 'rs', 'clock 30100', 'rs')
        rs = self.rs(out)
        self.assertIn('have 1 type 2 index 3 road [가나다수영장] dist [450] unit [m]', rs[0])
        self.assertIn('road [가나다수영장]', rs[1])  # 9.9 s
        self.assertIn('type 2 index 3 road [가나로]', rs[2])
        self.assertIn('v1.9.18 departure screen (a turn already there', '\n'.join(out))
        self.assertIn('450', self.texts(sc[0], 2, DIST))

    def test_departure_before_a_turn(self):
        """no turn yet (no GPS): the start marker's picture, the distance and unit cells empty, as long as no turn comes; past
        10 s the destination stays (v1.9.18; "1:15 · 3.2km 남음" before)"""
        self.route(eta=NOW + 75 * 60, load=777)
        sc, out = self.scenes('utc %d' % NOW, 'rs', 'clock 60000', 'rs')
        rs = self.rs(out)
        for r in rs:
            self.assertIn('have 1 type 11 index 65533 road [가나다수영장]', r)
            self.assertRegex(r, r'dist \[ ?\] unit \[ ?\]')
        for inst in (0, 2):
            self.assertIn('가나다수영장', self.texts(sc[0], inst, STREET))
            self.assertFalse([t for t in self.texts(sc[0], inst, DIST) if '3.2' in t])

    def test_destination_alone(self):
        """v1.9.18: the departure's street line is the destination whatever the time and distance left"""
        for eta, rem in ((NOW, '3.2'), (NOW + 59, '3.2'), (NOW + 600, ''), (0, '3.2')):
            self.route(eta=eta, rem=rem, load=5)
            out = self.run_h('clock 20000', 'car6', 'utc %d' % NOW, 'rs')
            self.assertIn('road [가나다수영장]', self.rs(out)[0], (eta, rem))
        self.route(eta=NOW + 600, rem='800 m', units=2, load=5)
        out = self.run_h('clock 20000', 'car6', 'utc %d' % NOW, 'rs')
        self.assertIn('road [가나다수영장]', self.rs(out)[0])

    def test_no_departure_without_a_load(self):
        """a route running when CarPlay connects again (no state 3 seen this session): no departure screen; the same load again
        neither; a new load: again"""
        self.route(man=3, eta=NOW + 14 * 60)
        out = self.run_h('clock 20000', 'car6', 'utc %d' % NOW, 'rs')
        self.assertIn('road [가나로]', self.rs(out)[0])
        self.route(eta=NOW + 14 * 60)
        out = self.run_h('clock 20000', 'car6', 'utc %d' % NOW, 'rs')
        self.assertIn('RS have 0', self.rs(out)[0])
        r1 = '\n'.join(['clock 20000', 'car6', 'utc %d' % NOW])
        self.route(man=3, eta=NOW + 14 * 60, load=9)
        out = self.run_h(*r1.split('\n'), 'rs', 'clock 40000', 'rs')
        rs = self.rs(out)
        self.assertIn('road [가나다수영장]', rs[0])
        self.assertIn('road [가나로]', rs[1])

    def test_route_end_and_a_new_load(self):
        """the departure ends with the route (any state but 1, 5, 6); only another load mark starts the next one"""
        src = (ROOT / 'src' / 'hud.h').read_text()
        r = src[src.index('bool routeScreen(Guide &g, bool got, bool have) {'):][:1500]
        self.assertIn('if (got && !rOn)\n    g_departAt = 0;', r)
        self.assertIn('if (rOn && g.loadMs && g.loadMs != loadSeen) {', r)

    def test_no_time_on_the_street_line(self):
        """v1.9.18 (the owner, 2026-12-14 22:25): no time left before the street (v1.8.02-v1.9.17: "0:14 · street", hud_time_off)"""
        for off in (False, True):
            if off:
                (self.dir / 'hud_time_off').write_text('1')
            self.route(man=3, eta=NOW + 59)
            out = self.run_h('clock 20000', 'car6', 'optread', 'utc %d' % NOW, 'rs')
            self.assertIn('road [가나로]', self.rs(out)[0])

    # ---- the options ----
    def test_options_off_files(self):
        """all on without files; each file switches its option off; a change is logged once"""
        out = self.run_h('optread', 'opts')
        self.assertIn('OPTS 0 1 1 1', out)  # v1.9.18: the first is hud_eta (present = the arrival time), off by default
        for n, want in (('hud_eta', 'OPTS 1 1 1 1'), ('hud_offnavi_off', 'OPTS 1 0 1 1'), ('hud_compass_off', 'OPTS 1 0 0 1'),
                        ('hud_song_off', 'OPTS 1 0 0 0')):
            (self.dir / n).write_text('1')
            out = self.run_h('optread', 'optread', 'opts')
            self.assertIn(want, out)
            self.assertEqual(len([l for l in out if 'v1.8.03 options:' in l]), 1)

    def test_compass_option(self):
        """hud_compass_off: the position screen without the compass and tape; on again: drawn"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        (self.dir / 'hud_compass_off').write_text('1')
        sc, out = self.scenes('optread', pos, c17(0, 30), 'addr')
        self.assertFalse(polys(sc[0], 0, BUFA) + polys(sc[0], 0, BUFB) + polys(sc[0], 0, LA) + polys(sc[0], 0, LB))
        self.assertIn('가나다동%s가나로' % DOT, self.texts(sc[0], 0, STREET))
        sc, out = self.scenes(pos, c17(0, 30), 'addr', 'clock 21000', 'addr')
        self.assertTrue(polys(sc[0], 0, BUFA) + polys(sc[0], 0, BUFB))

    # ---- the song ----
    def test_song_rules(self):
        """the session's first song is not shown; a change: "♬ title - artist" for 5 s (brackets out); the same count again: not"""
        out = self.run_h('clock 20000', 'car6', 'song 노래하나|가나', 'songstep', 'song 다라 (Feat. 마바)|사아 (자차)', 'songstep',
                         'clock 24900', 'songstep', 'clock 25100', 'songstep')
        s = [l for l in out if l.startswith('SONG')]
        self.assertEqual(s, ['SONG [-]', 'SONG [%s다라 - 사아]' % NOTE, 'SONG [%s다라 - 사아]' % NOTE, 'SONG [-]'])
        self.assertIn('v1.8.03 song title for 5 s', '\n'.join(out))

    def test_song_mark_by_the_font(self):
        """v2.4: "♬ " once a text with Hangul was sent and not refused for 3 s, "» " before"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, _ = self.scenes(pos, c17(0, 30), 'addr', 'song A|B', 'songstep', 'song C|D', 'clock 24000', 'addrs')
        self.assertIn('♬ C - D', self.texts(sc[1], 2, STREET))

    def test_song_tidy(self):
        out = self.run_h('tidy 가나다라, 마바사 (Prod. 가나)', 'tidy (Live)', 'tidy A  (x)  B ', 'tidy 아자차카')
        self.assertEqual([l for l in out if l.startswith('TIDY')],
                         ['TIDY [가나다라, 마바사]', 'TIDY [(Live)]', 'TIDY [A B]', 'TIDY [아자차카]'])

    def test_song_no_artist_and_option_off(self):
        out = self.run_h('clock 20000', 'car6', 'song A|B', 'songstep', 'song Song Two|', 'songstep')
        self.assertIn('SONG [%sSong Two]' % NOTE, out)
        (self.dir / 'hud_song_off').write_text('1')
        out = self.run_h('clock 20000', 'car6', 'optread', 'song A|B', 'songstep', 'song C|D', 'songstep')
        self.assertEqual([l for l in out if l.startswith('SONG')], ['SONG [-]', 'SONG [-]'])

    def test_song_waits_for_the_departure(self):
        """a song during the departure screen's 10 s: after it, 5 s"""
        self.route(man=3, eta=NOW + 14 * 60, load=4)
        out = self.run_h('clock 20000', 'car6', 'utc %d' % NOW, 'song A|B', 'songstep', 'rs', 'clock 21000', 'song C|D', 'songstep',
                         'clock 29000', 'songstep', 'clock 30100', 'songstep', 'clock 35200', 'songstep')
        self.assertEqual([l for l in out if l.startswith('SONG')], ['SONG [-]', 'SONG [-]', 'SONG [-]', 'SONG [%sC - D]' % NOTE, 'SONG [-]'])

    def test_song_during_a_warning(self):
        """started during a speed camera warning: the cluster only; the warning over: dropped, not late on the HUD"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, out = self.scenes(pos, c17(0, 30), 'addr', 'song A|B', 'songstep', 'hold', 'song C|D', 'clock 21000', 'addrs', 'unhold',
                              'clock 22000', 'addrs')
        self.assertIn('%sC - D' % NOTE, self.texts(sc[1], 0, STREET))
        self.assertFalse([t for t in self.texts(sc[1], 2, STREET)])
        self.assertFalse([t for t in self.texts(sc[2], 2, STREET) if NOTE in t])
        self.assertIn('(camera warning: the cluster only)', '\n'.join(out))

    def test_song_on_the_position_screen_and_alone(self):
        """the song's line in place of "dong · road" (the compass stays); without the position screen: the panel with the line
        alone, hidden again after 5 s"""
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, _ = self.scenes(pos, c17(0, 30), 'addr', 'song A|B', 'songstep', 'song C|D', 'clock 21000', 'addrs', 'clock 26100', 'addrs')
        self.assertIn('%sC - D' % NOTE, self.texts(sc[1], 2, STREET))
        self.assertFalse(polys(sc[1], 0, BUFA) + polys(sc[1], 0, BUFB))  # the compass not drawn again
        self.assertIn('가나다동%s가나로' % DOT, self.texts(sc[2], 2, STREET))
        sc, _ = self.scenes('song A|B', 'songstep', 'song C|D', 'panel', 'clock 26100', 'panel')
        self.assertIn('%sC - D' % NOTE, self.texts(sc[0], 2, STREET))
        self.assertIn((0, 0x204, bytes([0, F, 1])), [(i, f, d[:3]) for i, f, d in sc[0]])
        self.assertIn((0, 0x204, bytes([0, F, 0])), [(i, f, d[:3]) for i, f, d in sc[1]])

    # ---- the ignition ----
    def test_ignition_does_not_restart_the_driving_time(self):
        """v2.2: the idle stop switches the ignition off and on at a red light; the driving time counts from the head unit's start"""
        out = self.run_h('clock 200000', 'drive', 'ign 1', 'drive', 'ign 0', 'clock 260000', 'ign 1', 'clock 330000', 'drive',
                         'ign 1', 'clock 400000', 'drive')
        d = [l for l in out if l.startswith('DRIVE')]
        self.assertEqual(d, ['DRIVE [0:03]', 'DRIVE [0:03]', 'DRIVE [0:05]', 'DRIVE [0:06]'])  # h:mm, never restarted (v2.1: 0:03 0:03 0:01 0:02)
        self.assertEqual(len([l for l in out if 'v2.2 ignition on again' in l]), 1)
        self.assertEqual(len([l for l in out if 'v1.8.03 ignition off' in l]), 1)

    # ---- the texts once more after a warning ----
    def test_texts_again_without_redraw(self):
        pos = 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로')
        out = self.run_h('clock 20000', 'car6', pos, c17(0, 30), 'addr', 'mark', 'clock 21000', 'addr')
        self.assertNotIn('texts written again', '\n'.join(out))
        src = (ROOT / 'src' / 'hud.h').read_text()
        a = src[src.index('void addrStep(const char *song = 0) {'):][:3500]
        self.assertIn('if (g_addrTexts && !held()) {', a)

    # ---- the compass's cluster cells ----
    def test_cluster_card_fills_its_box(self):
        src = (ROOT / 'src' / 'hudcompass.h').read_text()
        pts = [int(x) for x in re.search(r'const short kPts\[\] = \{(.*?)\};', src, re.S).group(1).replace(',', ' ').split()]
        pcs = [tuple(int(v) for v in m) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+)\}', re.search(r'const Piece kPiece\[\] = \{(.*?)\n\};', src, re.S).group(1))]
        dirs = [tuple(int(v) for v in m) for m in re.findall(r'\{(\d+), (\d+)\}', re.search(r'const Dir kDir\[kCells\]\[kDirs\] = \{(.*?)\n\};', src, re.S).group(1))]
        ys = []
        at, n = dirs[0]
        for col, flag, cn, cat in pcs[at:at + n]:
            ys += [pts[2 * (cat + j) + 1] for j in range(cn)]
        # v2.1 (the owner, 2026-12-18): the heading arrow, north up, about 95 px long as seen, centred in the box (was the card, rows 0..157)
        xs = []
        for col, flag, cn, cat in pcs[at:at + n]:
            xs += [pts[2 * (cat + j)] for j in range(cn)]
        self.assertTrue(93 <= max(ys) - min(ys) + 1 <= 97, (min(ys), max(ys)))
        self.assertTrue(abs((min(xs) + max(xs)) / 2 - 79) <= 2, (min(xs), max(xs)))
        at4, n4 = dirs[4]  # heading 90: pointing right
        xs4 = [pts[2 * (cat + j)] for col, flag, cn, cat in pcs[at4:at4 + n4] for j in range(cn)]
        ys4 = [pts[2 * (cat + j) + 1] for col, flag, cn, cat in pcs[at4:at4 + n4] for j in range(cn)]
        self.assertGreater(max(xs4) - min(xs4), max(ys4) - min(ys4))
        at, n = dirs[0]
        for k in range(16):  # the tape: no pointer, colours 2 / 3 / 4 / 8 only
            at, n = dirs[16 + k]
            self.assertFalse([1 for col, flag, cn, cat in pcs[at:at + n] if flag == 1])
        self.assertIn('v1.8.03', src.splitlines()[0])


class WorkerV1803(unittest.TestCase):
    """the worker's own rules, by its source (the harness does not run the worker)"""
    src = (ROOT / 'src' / 'hud.h').read_text()
    w = src[src.index('void *worker(void *) {'):]

    def test_route_end_keeps_the_warning(self):
        self.assertIn('} else if (!gps && gotH && !hg.active && (hg.arrived || (!hg.hold && nowMs() - lastLive >= kGuideGapMs))) {', self.w)

    def test_stopped_route_cleared_after_one_second(self):
        self.assertIn('const u32 kCancelMs = 1000;', self.w)
        self.assertIn('if (g.rs == 0 && wasRoute && g_onScreen && !zeroAt) {', self.w)
        self.assertIn('flagAt ? t - flagAt < kArriveFlagMs : zeroAt ? t - zeroAt < kCancelMs : t - lastLive < kGuideGapMs', self.w)
        near = self.w.index('bool near = (got && g.arrived) || lastRem <= kArriveNearM;')
        self.assertLess(near, self.w.index('zeroAt ? t - zeroAt < kCancelMs'))  # the destination flag first

    def test_one_redraw_without_a_route(self):
        self.assertIn('if ((quiet || late) && !g_onScreen) {', self.w)
        self.assertIn('if (ag && !heldNow && nowMs() - ag >= g_againMs && !g_onScreen) {', self.w)
        self.assertIn('if (g_onScreen)\n          panelFix();', self.w)

    def test_song_and_options_wired(self):
        self.assertIn('optRead();  // v1.8.03', self.w)
        self.assertIn('const char *song = songStep();', self.w)
        self.assertIn('addrOn() && (g_optAddr || g_optCompass)', self.w)  # v1.8.04: either option
        self.assertIn('songPanelStep(song);', self.w)
        self.assertIn('hud::g_song = rg_song;', (ROOT / 'src' / 'rghud.cpp').read_text())

    def test_menu(self):
        cpm = (ROOT / 'src' / 'cpm.cpp').read_text()
        self.assertIn('{ "hud_eta", 230, 231, "HUD: arrival time instead of time left", false },', cpm)  # v1.9.18
        for f, a, m, label in (('hud_offnavi_off', 234, 235, 'Street name and drive time (off navi)'),
                               ('hud_compass_off', 238, 239, 'Compass (off navi)'), ('hud_song_off', 242, 243, 'Song title on change')):
            self.assertIn('{ "%s", %d, %d, "%s", true, true },' % (f, a, m, label), cpm)
        self.assertIn('g_options[i].on = g_options[i].inv ? !flagGet(p) : flagGet(p);', cpm)
        self.assertIn('flagSet(p, o.inv ? !on : on);', cpm)
        for x in ('CarPlayMenu.xml', 'CarPlayMenu-hud.xml'):
            t = (ROOT / 'plugin' / x).read_text()
            app = ET.fromstring(t[t.index('<pluginApps'):]).find('pluginApp')
            rows = [c.get('action') for c in app.find("hmiStates/hmiState[@id='159']/components")]
            self.assertEqual(rows, ['120', None, '230', '234', '238', '242', None, '730', '758', None, '147'], x)  # v2.6: 730, 758 the picture by car; v1.9.06; v1.9.09: header, Debug log; v1.9.16: bitmap; v1.9.18: no night colours


NP_HARNESS = lanes.HARNESS.replace('    on_rg((u32)strtol(argv[i], 0, 16), b, n);', '''    u32 mid = (u32)strtol(argv[i], 0, 16);
    if (mid == 0x5001) on_np(b, n); else on_rg(mid, b, n);
    char t[128], a[128]; unsigned seq; int k = rg_song(t, a, sizeof t, &seq);
    printf("SONG %d %u [%s] [%s]\\n", k, seq, t, a);''')


def np_msg(**f):
    ids = {'title': 1, 'album': 6, 'artist': 12}
    inner = b''.join(lanes.tlv(ids[k], v.encode() + b'\0') for k, v in f.items())
    return lanes.tlv(0, lanes.tlv(0, b'\0' * 8) + inner) + lanes.tlv(1, lanes.tlv(0, b'\x01'))


class RghookV1803(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang'):
            raise unittest.SkipTest('clang not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='rghook-v1803-')
        d = Path(cls.tmp.name)
        (d / 'h.c').write_text(NP_HARNESS)
        cls.exe = d / 'h'
        subprocess.run(['clang', '-w', '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.c')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_msgs(self, *msgs):
        pps = Path(self.tmp.name) / 'routeguidance'
        if pps.exists():
            pps.unlink()
        args = [str(self.exe)]
        for mid, payload in msgs:
            args += ['%x' % mid, payload.hex()]
        r = subprocess.run(args, check=True, capture_output=True, text=True,
                           env=dict(os.environ, RGHOOK_PPS=str(pps), RGHOOK_CFG=str(Path(self.tmp.name))))
        return [l for l in r.stdout.splitlines() if l.startswith('SONG')], pps.read_text() if pps.exists() else ''

    def test_songs(self):
        s, _ = self.run_msgs((0x5001, np_msg(title='Song One', artist='Artist A', album='X')),
                             (0x5001, np_msg(title='Song Two', album='Her')),   # the artist left out: the same
                             (0x5001, np_msg(title='Song Two')),                # the same song again
                             (0x5001, np_msg(title='')),                       # stopped
                             (0x5001, np_msg(title='Song Two')),                # played again
                             (0x5001, np_msg(album='Y')),                      # no title or artist
                             (0x5001, np_msg(title='노래셋', artist='가수나')))
        self.assertEqual(s, ['SONG 1 0 [Song One] [Artist A]', 'SONG 1 1 [Song Two] [Artist A]', 'SONG 1 1 [Song Two] [Artist A]',
                             'SONG 1 1 [Song Two] [Artist A]', 'SONG 1 1 [Song Two] [Artist A]', 'SONG 1 1 [Song Two] [Artist A]',
                             'SONG 1 2 [노래셋] [가수나]'])
        s, _ = self.run_msgs((0x5001, np_msg(title='')), (0x5001, np_msg(album='Y')))
        self.assertEqual(s, ['SONG 0 0 [] []', 'SONG 0 0 [] []'])

    def test_route_load_mark(self):
        st = lambda v: lanes.tlv(0, struct.pack('>H', 0x0F0E)) + lanes.tlv(1, bytes([v]))
        _, f = self.run_msgs((0x5201, st(1)))
        self.assertIn('route_load_ms:n:0\n', f)
        _, f = self.run_msgs((0x5201, st(3)), (0x5201, st(0)), (0x5201, st(3)), (0x5201, st(1)))
        m = re.search(r'route_load_ms:n:(\d+)', f)
        self.assertTrue(m and int(m.group(1)) % 2 == 1 and int(m.group(1)) > 1, f)  # two loads: another mark each, never 0


if __name__ == '__main__':
    unittest.main()
