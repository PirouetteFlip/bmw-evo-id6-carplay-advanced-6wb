"""v2.9: Setup > Touchpad (iniwide.h patchPad, cpm.cpp pad::, hudpad.h, boot.sh, the installer), Setup > Song title, one row for a 6WB, the rows
a car cannot use hidden (cpm.cpp showRows), hud_terminals (hud.h termsKeep)."""
import re, shutil, subprocess, sys, tempfile, unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import test_carplay_bootguard as bg  # noqa: E402

CPM = (ROOT / 'src/cpm.cpp').read_text()
HUD = (ROOT / 'src/hud.h').read_text()
INI = """[General]
Model=X
[Screen]
Width=1280
VideoURL=x?dstw=1280&dsth=480
[TouchScreen]
Name=TouchScreen
PrimaryInput=YES
[KnobInput]
Name=KnobInput
NudgeSupport=YES
[ButtonInput]
Name=ButtonInput"""
STUB = r"""
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
"""


def part(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i) + len(b)]


def build(src, name):
    d = Path(tempfile.mkdtemp(prefix='t29-'))
    (d / 'm.cpp').write_text(src)
    subprocess.run(['clang++', '-std=c++17', '-w', '-I', str(ROOT), str(d / 'm.cpp'), '-o', str(d / name)], check=True, cwd=ROOT)
    return d / name


TABLES = part(CPM, 'struct CarType {', 'int hudPicLevel() {')[:-len('int hudPicLevel() {')]
LEVELS = part(CPM, 'int hudPicLevel() {', '\n}\n') + part(CPM, 'const int kCarAuto = 0', '\n  return 0;\n}\n')


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Menu(unittest.TestCase):
    """cpm.cpp's own code (pad::, rows::, setCar, setHudPic, setWaPic, setSong) on a folder here"""
    @classmethod
    def setUpClass(cls):
        src = STUB + r"""
#include "src/iniwide.h"
namespace bmw { struct Parcel {}; struct PluginApp { void updateModel(unsigned m, bool v) { printf("model %u %d\n", m, v); } }; }
#ifdef FULL
const bool kHudOnly = false;
#else
const bool kHudOnly = true;
#endif
bool g_safe; void *g_build;
const char *const kCfgDir = "d", *const kConn = "conn.ini", *const kPadMm = "d/touchpad_mm";
struct Option { const char *f; unsigned action, model; bool on; }; enum { OPT_PAD, OPT_TAP, OPT_HUD };
Option g_options[3] = {{"", 7, 18, 0}, {"", 46, 47, 0}, {"", 5, 12, 1}};
struct Level { unsigned action, model; u32 mm; const char *l; };
const Level kSens[3] = {{52, 55, 100, ""}, {53, 56, 175, ""}, {54, 57, 250, ""}};
void logLine(const char *s) { printf("%s\n", s); }
bool flagGet(const char *p) { return access(p, 0) == 0; }
void flagSet(const char *p, bool on) { if (on) { FILE *f = fopen(p, "w"); fputc('1', f); fclose(f); } else unlink(p); }
u32 padMm() { FILE *f = fopen(kPadMm, "r"); u32 v = 100; if (f) { fscanf(f, "%u", &v); fclose(f); } return v; }
int sensLevel(u32 mm) { return mm < 138 ? 0 : mm < 213 ? 1 : 2; }
int g_linked;
int pathmgr_unlink(const char *) { g_linked = 0; return 0; }
int pathmgr_symlink(const char *a, const char *) { g_linked = access(a, 0) == 0; return 0; }
bool g_none; bool g_val; int g_live;
void setProp(void *, unsigned c, unsigned p, const void *v) { printf("prop %u %u %d\n", c, p, (int)*(const char *)v); }
void *mkParcel(void *p, bool v) { g_live++; *(char *)p = v; return p; }
void *rmParcel(void *p) { g_live--; return p; }
void *dlopen(const char *, int) { return (void *)1; }
void *dlsym(void *, const char *n) { if (g_none) return 0; return strstr(n, "setProperty") ? (void *)setProp : strstr(n, "C1Eb") ? (void *)mkParcel : (void *)rmParcel; }
""" + TABLES.replace('/var/opt/hmi/data/rw/carplaymenu/', 'd/') + LEVELS + '\nbmw::PluginApp app;\n' + \
            part(CPM, 'bmw::PluginApp *g_app;\nnamespace pad {', '}  // namespace pad\n').replace('/var/opt/hmi/data/rw/carplaymenu/', 'd/') + \
            part(CPM, 'namespace rows {', '}  // namespace rows\n') + part(CPM, 'void showRows() {', '\n}\n') + \
            part(CPM, 'bool setCar(int k) {', '\n}\n') + part(CPM, 'bool setHudPic(int k) {', '\n}\n') + part(CPM, 'bool setWaPic(int k) {', '\n}\n') + \
            part(CPM, 'bool setSong(int k) {', '\n}\n') + part(CPM, 'bool setCmp(int k) {', '\n}\n') + r"""
int main(int n, char **v) {
  bmw::Parcel p;
  g_app = &app;
  for (int i = 1; i < n; i++) switch (v[i][0]) {
    case 'a': pad::apply(); break;
    case 'u': pad::onUse(0, p); break;
    case 't': pad::onTap(0, p); break;
    case 's': pad::size(v[i][1] - '0'); break;
    case 'x': g_safe = true; break;
    case '5': g_build = (void *)1; break;
    case 'n': g_none = true; break;
    case 'r': rows::look(); rows::g_ready = true; showRows(); break;
    case 'c': setCar(v[i][1] - '0'); break;
    case 'h': setHudPic(v[i][1] - '0'); break;
    case 'w': setWaPic(v[i][1] - '0'); break;
    case 'm': setSong(v[i][1] - '0'); break;
    case 'o': setCmp(v[i][1] - '0'); break;
    case 'q': printf("car %d song %d compass %d\n", carLevel(), songLevel(), cmpLevel()); break;
  }
  printf("linked %d live %d\n", g_linked, g_live);
}
"""
        cls.exe = build(src, 'menu')
        cls.full = build('#define FULL\n' + src, 'full')

    def setUp(self):
        self.w = Path(tempfile.mkdtemp(prefix='t29w-'))
        (self.w / 'conn.ini').write_text(INI)
        (self.w / 'd').mkdir()

    def go(self, *a, exe=None):
        out = subprocess.run([str(exe or self.exe), *a], cwd=self.w, check=True, capture_output=True, text=True).stdout
        self.assertIn(' live 0\n', out)
        return out

    def shown(self, *a, **k):
        """the rows after it all: component -> shown"""
        got = {}
        for c, p, v in re.findall(r'^prop (\d+) (\d+) (\d)$', self.go(*a, **k), re.M):
            self.assertEqual(p, '3')
            got[int(c)] = v == '1'
        return got

    def put(self, name, text='1'):
        (self.w / 'd' / name).write_text(text)

    def copy(self):
        f = self.w / 'd/carplay-pad.ini'
        return f.read_text() if f.exists() else None

    # ---- Touchpad
    def test_never_used_touches_nothing(self):
        self.assertIn('linked 0', self.go('a'))
        self.assertEqual(list((self.w / 'd').iterdir()), [])

    def test_the_only_primary_input(self):
        out = self.go('u')
        t = self.copy()
        self.assertEqual(t, INI.replace('PrimaryInput=YES\n', '') +
                         '\n[TouchPadInput]\nName=TouchPadInput\nPrimaryInput=YES\nWidth=511\nHeight=511\nWidthMM=100\nHeightMM=100\n')
        self.assertIn('linked 1', out)
        for l in ('model 18 1\n', 'model 47 1\n', 'model 55 1\n', 'model 57 0\n'):
            self.assertIn(l, out)
        self.assertEqual((self.w / 'conn.ini').read_text(), INI)  # Connectivity's own file as it was

    def test_size_next_start_and_off(self):
        self.go('u', 's2')
        self.assertEqual(self.copy().count('[TouchPadInput]'), 1)
        self.assertIn('WidthMM=250\nHeightMM=250\n', self.copy())
        self.assertIn('linked 1', self.go('a'))
        self.assertIn('linked 0', self.go('u'))
        self.assertIsNone(self.copy())
        self.assertFalse((self.w / 'd/pad_try').exists())
        self.assertIn('linked 0', self.go('s0'))  # the sensitivity alone makes no copy
        self.assertIsNone(self.copy())

    def test_an_old_section_is_replaced(self):
        (self.w / 'conn.ini').write_text(INI.replace('[KnobInput]', '[TouchPadInput]\nName=Old\nPrimaryInput=NO\n[KnobInput]'))
        self.go('u')
        self.assertEqual(self.copy().count('[TouchPadInput]'), 1)
        self.assertNotIn('Old', self.copy())
        self.assertIn('NudgeSupport=YES', self.copy())

    def test_strange_or_missing_file_is_left(self):
        for ini in ('', 'hello\n', '[Screen]\nWidth=1\n', None):
            (self.w / 'conn.ini').unlink(missing_ok=True)
            if ini is not None:
                (self.w / 'conn.ini').write_text(ini)
            (self.w / 'd/pad_try').unlink(missing_ok=True)
            self.assertIn('linked 0', self.go('u'))
            self.assertIsNone(self.copy(), ini)

    def test_safe_mode_only_saves(self):
        self.go('x', 'u')
        self.assertIsNone(self.copy())
        self.assertTrue((self.w / 'd/pad_try').exists())

    def test_tap(self):
        self.assertIn('model 47 0\n', self.go('t'))
        self.assertTrue((self.w / 'd/pad_tap_off').exists())
        self.assertIn('model 47 1\n', self.go('t'))
        self.assertFalse((self.w / 'd/pad_tap_off').exists())

    # ---- Song title
    def test_song(self):
        self.assertIn('song 2', self.go('q'))
        for k, files in ((0, ['hud_song_off']), (1, ['hud_song_title']), (2, [])):
            out = self.go('m%d' % k, 'q')
            self.assertIn('song %d' % k, out)
            self.assertEqual([f.name for f in (self.w / 'd').iterdir()], files)
            self.assertEqual(re.findall(r'model (907|911|915) 1', out), [str(907 + 4 * k)])
        self.put('hud_song_off')  # switched off with an earlier version
        self.assertIn('song 0', self.go('q'))

    def test_compass(self):
        self.assertIn('compass 1', self.go('q'))
        for k, files in ((0, ['hud_compass_off']), (2, ['hud_compass_heading']), (1, [])):
            out = self.go('o%d' % k, 'q')
            self.assertIn('compass %d' % k, out)
            self.assertEqual([f.name for f in (self.w / 'd').iterdir()], files)
            self.assertEqual(re.findall(r'model (957|961|965) 1', out), [str(957 + 4 * k)])
        self.put('hud_compass_off')  # switched off with an earlier version
        self.assertIn('compass 0', self.go('q'))

    # ---- one row for a 6WB
    def test_6wb(self):
        for w in ('6wb', '6wb_hud', '6WB', '6wb\n'):
            self.put('hud_car', w)
            self.assertIn('car 2', self.go('q'), w)
        for w, k in (('6wa', 1), ('mini', 3), ('mini_hud', 4), ('g_series', 5), ('auto', 0), ('what', 0)):
            self.put('hud_car', w)
            self.assertIn('car %d' % k, self.go('q'), w)
        self.go('c2')
        self.assertEqual((self.w / 'd/hud_car').read_text(), '6wb_hud')
        self.assertFalse((self.w / 'd/kombi_g').exists())
        self.go('c5')
        self.assertTrue((self.w / 'd/kombi_g').exists())

    # ---- the rows by car
    def test_rows(self):
        disp, off, comp, song, sep, wb, wa, pad, tap = 303, 237, 952, 902, 783, 732, 760, 71, 73
        for car, word, hidden in ((0, 'auto', []), (1, '6wa', [wb]), (2, '6wb_hud', [wa]), (3, 'mini', [wb, wa]),
                                  (4, 'mini_hud', [off, comp, wb, wa]), (5, 'g_series', [sep, disp, off, comp, song, wb, wa, tap])):
            want = {i: i not in hidden for i in (disp, off, comp, song, sep, wb, wa, pad, tap)}
            for a in (('r', 'c%d' % car), ('r',)):  # at once, and at the next start
                got = self.shown(*a)
                self.assertEqual({i: got[i] for i in want}, want, (word, a))

    def test_rows_of_a_6wb_without_a_hud(self):
        self.put('hud_car', '6wb')  # chosen until v2.7
        self.assertFalse(self.shown('r')[732])
        self.assertTrue(self.shown('r', 'c2')[732])
        self.put('hud_terminals', '0')
        self.assertFalse(self.shown('r')[732])
        self.put('hud_terminals', '1')
        self.assertTrue(self.shown('r')[732])
        self.put('hud_terminals', '0')
        self.put('hud_car', 'auto')
        self.assertTrue(self.shown('r')[732])

    def test_the_touchpads_rows(self):
        self.assertFalse(self.shown('5', 'r')[71])  # a known iDrive 5 build
        self.assertNotIn(71, self.shown('r', exe=self.full))  # iDrive control's own row in the full menu
        self.assertNotIn(73, self.shown('r', exe=self.full))

    def test_no_separator_first_last_or_doubled(self):
        for f, exe in (('CarPlayMenu-hud.xml', self.exe), ('CarPlayMenu.xml', self.full)):
            t = (ROOT / 'plugin' / f).read_text()
            comps = ET.fromstring(t[t.index('<pluginApps'):]).find('pluginApp').find("hmiStates/hmiState[@id='159']/components")
            for car in range(6):
                for five in ((), ('5',)):
                    got = self.shown(*five, 'r', 'c%d' % car, exe=exe)
                    kinds = [c.tag for c in comps if got.get(int(c.get('id')), True)]
                    self.assertNotIn('separator', (kinds[0], kinds[-1]))
                    self.assertFalse([1 for a, b in zip(kinds, kinds[1:]) if a == b == 'separator' or (a, b) == ('label', 'separator')], (f, car, kinds))

    def test_arrival_time_with_a_bitmap_only(self):
        # v3.0: arrival time and gear need a bitmap on the car's HUD, the night colour a 6WA; 'c1' = 6WA, 'c2' = 6WB
        for acts, shown in ((('c2', 'h0'), (1, 1, 0)), (('c2', 'h1'), (1, 1, 0)), (('c2', 'h2'), (0, 0, 0)),
                            (('c1', 'w0'), (1, 1, 1)), (('c1', 'w1'), (0, 0, 0))):
            got = self.shown('r', *acts)
            self.assertEqual(tuple(got[i] for i in (933, 983, 1028)), tuple(map(bool, shown)), acts)

    def test_guidance_row_of_a_6wb_without_a_hud(self):
        # v3.0: the row goes only where the car's page, with "Show on the HUD / cluster", takes its place
        self.assertFalse(self.shown('r', 'c2')[24])
        self.put('hud_terminals', '0')
        self.assertTrue(self.shown('r', 'c2')[24])

    def test_an_hmi_that_cannot_hide(self):
        out = self.go('n', 'r', 'c5', 'h2')
        self.assertNotIn('prop', out)
        self.assertIn('cannot hide rows', out)

    def test_not_before_the_menu_is_there(self):
        self.assertNotIn('prop', self.go('c5'))

    def test_components_are_rows(self):
        ids = {int(x) for x in re.findall(r'= (\d+)', part(CPM, 'const unsigned kDisplay', 'const unsigned kPadTap = 73;'))}
        self.assertEqual(len(ids), 13)  # v3.0
        for f, gone in (('CarPlayMenu-hud.xml', set()), ('CarPlayMenu.xml', set()), ('CarPlayMenu-hud-tests.xml', set())):
            t = (ROOT / 'plugin' / f).read_text()
            app = ET.fromstring(t[t.index('<pluginApps'):]).find('pluginApp')
            have = {int(c.get('id')) for s in app.find('hmiStates') for c in s.find('components')}
            self.assertEqual(ids - have, gone, f)
        self.assertNotIn('_ZN3bmw9PluginApp11setProperty', part(CPM, 'class PluginApp {', '};'))  # looked up, never linked


P = lambda x, y, s: '01 %02x %02x %02x %02x 32 %02x' % (x >> 8, x & 255, y >> 8, y & 255, s)
NONE = 65535


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Pad(unittest.TestCase):
    """hudpad.h in made-up time"""
    @classmethod
    def setUpClass(cls):
        cls.exe = build(STUB + r"""
u32 T = 1000; u32 nowMs() { return T; }
bool g_listenOnly; u16 g_self = 0x205e;
void logT(const char *s) { fprintf(stderr, "%u %s\n", T, s); }
void echo(u16 fkt, const u8 *d, u32 n);
bool cpHomeSend(u16 fkt, const u8 *d, u32 n) { printf("%u %03x", T, fkt); for (u32 i = 0; i < n; i++) printf(" %02x", d[i]); puts(""); echo(fkt, d, n); T++; return true; }
bool ON, TAPOFF;
bool optOff(const char *n) { return !strcmp(n, "pad_try") ? ON : !strcmp(n, "pad_tap_off") ? TAPOFF : false; }
int pthread_create(int *, const void *, void *(*)(void *), void *) { return 0; }
void nap(u32 us);
#define usleep nap
#include "src/hudpad.h"
#undef usleep
void echo(u16 fkt, const u8 *d, u32 n) { padMsg(g_self, fkt, 0, d, n); }  // our own messages come by too
u32 at, g_stop; unsigned fkt; char hx[80]; bool have;
void next() { have = scanf("%u %x %79[^\n]", &at, &fkt, hx) == 3; }
void nap(u32 us) {  // each message at its own time
  u32 to = T + us / 1000;
  while (have && at <= to) {
    if (at > T) T = at;
    u8 d[16]; u32 n = 0; for (char *t = strtok(hx, " "); t; t = strtok(0, " ")) d[n++] = strtol(t, 0, 16);
    padMsg(0x2022, fkt, 0, d, n); next();
  }
  T = to;
  if (!have && !g_stop) g_stop = T + 1000;
  if (g_stop && T > g_stop) { fflush(stdout); _exit(0); }
}
int main(int, char **v) { ON = v[1][0] == '1'; TAPOFF = v[1][1] == '1'; padStep(); next(); padThread(0); }
""", 'pad')

    def go(self, l, opt='10'):
        lines = [x if isinstance(x, str) else '%d cd4 %s' % (x[0], P(*x[1:])) for x in l]
        r = subprocess.run([str(self.exe), opt], input='\n'.join(lines) + '\n', capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.err = r.stderr
        return [(int(x.split()[0]), x.split(' ', 1)[1]) for x in r.stdout.splitlines()]

    TAP = [(2000, 200, 289, 0), (2080, 204, 289, 1), (2170, 204, 289, 2), (2250, 204, 289, 2)]
    PRESS = ['cd3 00 01 00 00 00 00 00 00', 'cd3 00 00 00 00 00 00 00 00']

    def test_a_tap_is_one_press(self):
        out = self.go(self.TAP)
        self.assertEqual([b for _, b in out], self.PRESS)
        self.assertTrue(2170 + 150 <= out[0][0] <= 2170 + 190, out)
        self.assertEqual(self.go(self.TAP, '11'), [])   # a tap does not select
        self.assertEqual(self.go(self.TAP, '00'), [])   # the touchpad off
        self.assertEqual(self.go(self.TAP, '01'), [])
        self.assertEqual(self.err, '')

    def test_two_taps(self):
        self.assertEqual(len(self.go(self.TAP + [(t + 380, x, y, s) for t, x, y, s in self.TAP])), 4)

    def test_no_press(self):
        k, up = 'cd3 00 01 00 00 00 00 00 00', 'cd3 00 00 00 00 00 00 00 00'
        T = self.TAP
        for name, l in {
            'a slide': [(2000, 200, 289, 0), (2080, 132, 298, 1), (2160, 60, 289, 2)],
            'a rest': [(2000, 200, 289, 0), (2080, 200, 289, 1), (2600, 200, 289, 2)],
            "a slide's piece without its 00": [(2000, 200, 289, 1), (2090, 200, 289, 2)],
            'a second finger': [(2000, 230, 84, 0), (2080, NONE, NONE, 1), (2160, 230, 84, 2)],
            'no place at all': [(2000, NONE, NONE, 0), (2080, NONE, NONE, 1), (2160, NONE, NONE, 2)],
            'the knob before': ['1800 ' + k, '1850 ' + up] + T,
            'the knob in it': T[:1] + ['2050 ' + k, '2100 ' + up] + T[2:],
            'the knob after': T[:3] + ['2250 ' + k, '2300 ' + up],
        }.items():
            self.assertEqual(self.go(l), [], name)

    def test_a_lost_piece_comes_again(self):
        l = [(2000, 146, 311, 0), (2085, 451, 313, 2), (2162, 500, 316, 1), (2253, 500, 316, 2)]
        out = self.go(l)
        self.assertEqual([b for _, b in out], ['cd4 ' + P(*x) for x in ((146, 311, 0), (298, 312, 1), (451, 313, 1), (451, 313, 2))])
        self.assertLess(out[-1][0], 2085 + 60)
        self.assertEqual(self.go(l, '00'), [])

    def test_no_piece_again(self):
        for name, l in {
            'the next touch, its down not told': [(2000, 212, 179, 0), (2082, 418, 174, 1), (2109, 50, 207, 2)],
            'the end of a long slide': [(2000, 200, 169, 0), (2080, 418, 169, 1), (2160, 483, 170, 2)],
            'a second finger': [(2000, 71, 143, 0), (2080, NONE, NONE, 1), (2156, 230, 84, 2)],
        }.items():
            self.assertEqual(self.go(l), [], name)
        self.assertEqual(len(self.go([(2000, 400, 190, 0), (2080, 360, 190, 1), (2160, 138, 206, 2), (2240, 17, 216, 2)])), 4)  # once

    def test_the_next_message_stops_it(self):
        out = self.go([(2000, 146, 311, 0), (2085, 451, 313, 2), (2105, 100, 316, 0), (2185, 100, 390, 2)])
        self.assertLess(len(out), 4)
        self.assertTrue(all(t <= 2106 for t, _ in out), out)

    def test_the_log_ends(self):
        l = []
        for i in range(900):
            l += [(2000 + 600 * i + a, 200, 289, s) for a, s in ((0, 0), (80, 1), (160, 2))]
        self.assertEqual(len(self.go(l)), 1800)
        self.assertEqual(self.err.count('touchpad'), 400)


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class Terminals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe = build(STUB + r"""
#define HUD_SWITCHES "./"
u32 T = 5; u32 nowMs() { return T; }
bool g_listenOnly; u16 g_host = 1; volatile u16 g_hostOf[2] = {1, 0};
void logT(const char *s) { printf("%s\n", s); }
int optNum(const char *n, int def) { FILE *f = fopen(n, "r"); if (!f) return def; int c = fgetc(f); fclose(f); return c - '0'; }
#define open(a, b, c) open(a, O_WRONLY | O_CREAT | O_TRUNC, c)
""" + part(HUD, 'void termsKeep() {', '\n}\n') + r"""
#undef open
int main(int n, char **v) {
  for (int i = 1; i < n; i++) { if (v[i][0] == 'h') g_hostOf[1] = 1; else if (v[i][0] == '-') g_hostOf[1] = 0; else T = atoi(v[i]); termsKeep(); }
}
""", 'terms')

    def test_it(self):
        for args, before, want, lines in ((['5000', '59000'], None, None, 0), (['5000', '70000'], None, '0', 1), (['5000', 'h'], None, '1', 1),
                                          (['5000', '70000', 'h', '80000'], None, '1', 2), (['5000', 'h', '-', '99000'], None, '1', 1),
                                          (['5000', '70000', '80000'], '0', '0', 0), (['h', '80000'], '1', '1', 0), (['h'], '0', '1', 1),
                                          (['5000', '59000'], '1', '1', 0)):
            d = Path(tempfile.mkdtemp())
            if before:
                (d / 'hud_terminals').write_text(before)
            out = subprocess.run([str(self.exe), *args], cwd=d, check=True, capture_output=True, text=True).stdout
            f = d / 'hud_terminals'
            self.assertEqual((f.read_text() if f.exists() else None, len(out.splitlines())), (want, lines), args)


@unittest.skipUnless(bg.KSH, 'no ksh')
class Boot(bg.BootGuard):
    def links(self, hud_only=True, **files):
        for n, v in files.items():
            (self.d / n.replace('__', '-').replace('_ini', '.ini')).write_text(v)
        if hud_only:
            (self.pl / 'hud_only').write_text('1')
        b = self.tmp / 'boot.sh'  # its links only written down (no path manager here)
        b.write_text(bg.BOOT.read_text().replace('ln -sP "$D/$1" "$2"', 'echo "LINK $1 $2" >> $LOG'))
        old, bg.BOOT = bg.BOOT, b
        try:
            self.hud_boot([7])
        finally:
            bg.BOOT = old
        return [l for l in self.log.read_text().splitlines() if l.startswith('LINK')]

    def test_link_only_with_the_copy(self):
        self.assertEqual(self.links(), [])
        self.assertEqual(self.links(carplay__pad_ini='x'), ['LINK carplay-pad.ini /var/opt/conn/carplay/carplay.ini'])

    def test_safe_mode_makes_no_link(self):
        (self.d / 'safe_mode').write_text('1')
        self.assertEqual(self.links(carplay__pad_ini='x'), [])


class Pages(unittest.TestCase):
    def app(self, f):
        t = (ROOT / 'plugin' / f).read_text()
        return ET.fromstring(t[t.index('<pluginApps'):]).find('pluginApp')

    def rows(self, f, st):
        return [(c.tag, c.get('action')) for c in self.app(f).find("hmiStates/hmiState[@id='%s']/components" % st)]

    def test_pages(self):
        for f in ('CarPlayMenu.xml', 'CarPlayMenu-hud.xml'):
            self.assertEqual(self.rows(f, 901), [('radiobutton', a) for a in ('906', '910', '914')], f)
            self.assertEqual(self.rows(f, 951), [('radiobutton', a) for a in ('956', '960', '964')], f)
            for page in (731, 759):  # v3.0
                self.assertEqual(self.rows(f, page)[-3:], [('separator', None), ('checkbox', '1015'), ('checkbox', '1021')], f)
            ids = [e.get('id') for e in self.app(f).iter() if e.get('id') and e.tag != 'property']
            self.assertEqual(len(ids), len(set(ids)), f)
        self.assertEqual(self.rows('CarPlayMenu-hud.xml', 44), [('checkbox', '7'), ('checkbox', '46'), ('separator', None), ('label', None),
                                                                ('radiobutton', '52'), ('radiobutton', '53'), ('radiobutton', '54')])
        self.assertIn(('button', '43'), self.rows('CarPlayMenu-hud.xml', 159))
        self.assertNotIn(('button', '43'), self.rows('CarPlayMenu.xml', 159))
        self.assertIn(('button', '49'), self.rows('CarPlayMenu.xml', 44))


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class DayText(unittest.TestCase):
    def test_over_with_its_time(self):
        """the day's text ends by itself, also with a route on the terminals (nothing asks calOn() there)"""
        import test_hud_v20 as V
        V.HudV20.setUpClass()
        try:
            t = V.HudV20('run_k')
            out = t.run_k('tz 21c\nutc %x\ngps 0 4\ncmpopt\ncaltext\nclock 121000\ncaltext\ncmpopt' % V.utc_of(2026, 12, 25), bitmap=False)
        finally:
            V.HudV20.tearDownClass()
        lines = [l[8:] for l in out.splitlines() if l.startswith('CALTEXT ')]
        self.assertEqual(lines, [V.cal_line('kKo', 6, 0, 2026), '-'])
        self.assertIn('v2.1 day screen over', out)


class Carried(unittest.TestCase):
    def test_the_installer_carries_the_touchpad(self):
        s = (ROOT / 'carplay-advanced.sh').read_text()
        i = s.index("the touchpad's (pad_*")
        for n in ('"$SETTINGS"/pad_*', '"$SETTINGS"/touchpad_mm', '"$SETTINGS"/carplay-pad.ini'):
            self.assertIn(n, s[i:i + 500])


def load_tests(loader, tests, pattern):  # this file's own tests (Boot's base has its own file)
    s = unittest.TestSuite()
    for c in (Menu, Pad, Terminals, Boot, Pages, DayText, Carried):
        s.addTests(c(n) for n in sorted(c.__dict__) if n.startswith('test_'))
    return s


if __name__ == '__main__':
    unittest.main()
