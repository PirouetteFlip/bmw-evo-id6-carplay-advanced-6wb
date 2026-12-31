"""CarPlay Home (src/cphome.h) in made-up time: the wait for CarPlay's screen, BACK, the tilt to the left, pressed again while it runs."""
import shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = r"""
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
u32 T = 1000; u32 nowMs() { return T; }
u16 g_self = 0x205d, g_host = 0x101; bool g_registered = true; u32 g_tx = 2;
void logT(const char *s) { printf("LOG %s\n", s); }
void nap(u32 us);
bool g_none; void *(*g_thread)(void *);
int pthread_create(int *, const void *, void *(*f)(void *), void *) { if (g_none) return 1; g_thread = f; return 0; }
bool send(u16 dst, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n, u32);
#define usleep nap
#define HUD_CPHOME "ask"
#include "src/cphome.h"
#undef usleep
bool send(u16 dst, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n, u32) {
  printf("%u %04x %02x/%02x %03x %x", T, dst, fb, inst, fkt, op); for (u32 i = 0; i < n; i++) printf(" %02x", d[i]); puts("");
  if (fkt == 0xCD3) cpHomeSeen(g_self, fkt, d, n);  // our own come by too
  return true;
}
struct Ev { u32 at; char what; } ev[40]; int evn, evi;
void nap(u32 us) {  // on: CarPlay's screen, off: it is gone, k: the controller used, p: pressed
  T += us / 1000;
  for (; evi < evn && ev[evi].at <= T; evi++) {
    static const u8 on[4] = {1, 0xe0, 3, 0x20}, off[4] = {0}, k[8] = {0x80};
    char w = ev[evi].what;
    if (w == 'o') cpHomeSeen(g_cpDev, 0xC1D, on, 4);
    else if (w == 'x') cpHomeSeen(g_cpDev, 0xC1D, off, 4);
    else if (w == 'k') cpHomeSeen(0x2022, 0xCD3, k, 8);
    else if (w == 'p') cpHomeStart();
  }
}
int main(int n, char **v) {  // dev, the screen before (-1, 0, 1), events "<ms><what>"
  g_cpDev = strtoul(v[1], 0, 16); g_cpOn = atoi(v[2]);
  for (int i = 3; i < n; i++) { char *e; ev[evn].at = 1000 + strtoul(v[i], &e, 10); ev[evn++].what = *e; }
  cpHomeStart();
  while (g_thread) { void *(*f)(void *) = g_thread; g_thread = 0; f(0); }
  printf("END %u %u %u\n", T, g_cpBusy, g_cpWant);
}
"""
MAPS, BACK, LEFT, UP = 'ccf 0 01 6d 61 70 73 3a 00', 'cd3 0 00 00 01 00 00 00 00 00', 'cd3 0 00 00 00 00 00 01 00 00', 'cd3 0 00 00 00 00 00 00 00 00'
ALL = [MAPS, BACK, UP, LEFT, UP]


@unittest.skipUnless(shutil.which('clang++'), 'clang++ not found')
class CarPlayHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = Path(tempfile.mkdtemp(prefix='cph-'))
        (cls.d / 'm.cpp').write_text(SRC)
        subprocess.run(['clang++', '-std=c++17', '-w', '-I', str(ROOT), str(cls.d / 'm.cpp'), '-o', str(cls.d / 'm')], check=True)

    def go(self, *ev, on=0, dev='202c'):
        r = subprocess.run([str(self.d / 'm'), dev, str(on), *ev], capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.log = [l for l in r.stdout.splitlines() if l.startswith('LOG')]
        self.assertEqual(r.stdout.splitlines()[-1].split()[2:], ['0', '0'])  # over: free for the next press
        self.end = int(r.stdout.splitlines()[-1].split()[1]) - 1000
        out = [l.split(' ', 3) for l in r.stdout.splitlines() if l[0].isdigit()]
        self.assertTrue(all(l[1:3] == [dev, '24/70'] for l in out))
        return [int(l[0]) - 1000 for l in out], [l[3] for l in out]

    def test_as_usual(self):
        t, m = self.go('150o')
        self.assertEqual(m, ALL)
        self.assertEqual(t, [0, 200, 1200, 1900, 2050])  # BACK after 0.05 s, held 1.0 s, left 0.7 s after
        self.assertLess(self.end, 2100)
        self.assertIn('BACK and left', self.log[0])

    def test_a_slow_map_is_waited_for(self):  # as right after the iPhone connected
        for on in (0, -1):
            t, m = self.go('2170o', on=on)
            self.assertEqual(m, ALL)
            self.assertEqual(t[1], 2220)

    def test_no_screen_seen(self):
        t, m = self.go(on=-1)
        self.assertEqual((m, t[1]), (ALL, 4050))
        t, m = self.go(on=1)                # there already
        self.assertEqual((m, t[1]), (ALL, 750))
        t, m = self.go('6x', '120o', on=1)  # the row's page takes the screen first
        self.assertEqual((m, t[1]), (ALL, 170))
        self.assertEqual(self.go(on=0)[1], [MAPS, BACK, UP])  # it never came: no tilt

    def test_no_tilt(self):
        for e in ('500k', '500x'):
            self.assertEqual(self.go('150o', e)[1], [MAPS, BACK, UP], e)

    def test_pressed_again(self):
        t, m = self.go('150o', '1400x', '1410p', '1550o')   # after BACK
        self.assertEqual(m, [MAPS, BACK, UP] + ALL)
        self.assertEqual(t[4], 1600)
        t, m = self.go('50p', '150o')                       # while it waits
        self.assertEqual(m, [MAPS] + ALL)
        t, m = self.go('150o', '900x', '910p', '1020o')     # with BACK down: let go first
        self.assertEqual(m, [MAPS, BACK, UP] + ALL)
        self.assertLess(t[2], 950)                           # not held to the end
        t, m = self.go('50p', '60p', '70p', '150o')
        self.assertEqual(m[-5:], ALL)

    def test_not_there(self):
        self.assertEqual(self.go('150o', dev='0')[1], [])
        self.assertIn('nothing done', self.log[0])

    def test_wired(self):
        h = (ROOT / 'src/hud.h').read_text() + (ROOT / 'src/hudgear.h').read_text() if (ROOT / 'src/hudgear.h').exists() else (ROOT / 'src/hud.h').read_text()
        self.assertIn('#include "cphome.h"', h)
        self.assertRegex(h, r'cpHomeSeen\(src, fkt, ')


if __name__ == '__main__':
    unittest.main()
