"""CPA_own v1.5: the car's clock (hud.h carClock). The head unit's clock runs in UTC; the cluster sends the time it shows (e0/xx fkt 515,
"00 00 05 hh mm ss ..."), and its difference to UTC goes to /dev/shmem/carplaymenu-tz as a POSIX TZ for usb.sh's file names."""
import datetime, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HARNESS = r'''
#include <cstdio>
#include <cstdlib>
#include <cstring>
extern "C" {
int open(const char *, int, ...);
long read(int, void *, unsigned long);
long write(int, const void *, unsigned long);
int close(int);
int unlink(const char *);
int usleep(unsigned) { return 0; }
}
#include "src/hud.h"
using namespace hud;
static void logLine(const char *m) { printf("# %s\n", m); }
int main(int argc, char **argv) {
  g_log = logLine;
  for (int i = 1; i + 2 < argc; i += 3) {
    unsigned char a[11] = {0, 0, 5, (unsigned char)atoi(argv[i]), (unsigned char)atoi(argv[i + 1]), (unsigned char)atoi(argv[i + 2]),
                           30, 15, 11, 7, 0xea};
    carClock(a, sizeof a);
  }
  return 0;
}
'''


class CarClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='carclock-')
        d = Path(cls.tmp.name)
        (d / 'h.cpp').write_text(HARNESS)
        cls.tz = d / 'tz'
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_CAR_TZ="%s"' % cls.tz, '-I', str(ROOT),
                        '-o', str(cls.exe), str(d / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def tz_for(self, minutes, *more):
        self.tz.write_text('')  # hud.h opens it with QNX's O_CREAT (0x301): on the computer it must be there
        args = []
        for m in (minutes,) + more:
            t = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=m, seconds=20)  # a few seconds late
            args += [str(t.hour), str(t.minute), str(t.second)]
        out = subprocess.run([str(self.exe)] + args, capture_output=True, text=True, timeout=30).stdout
        t = self.tz.read_text()
        self.assertTrue(not t or t.endswith('\n'), repr(t))  # ksh's read needs the newline (car test 2026-12-01)
        return t.strip() or None, out

    def test_offsets(self):
        self.assertEqual(self.tz_for(9 * 60)[0], 'CAR-9')       # Korea
        self.assertEqual(self.tz_for(0)[0], 'CAR+0')
        self.assertEqual(self.tz_for(-5 * 60)[0], 'CAR+5')      # New York in winter
        self.assertEqual(self.tz_for(5 * 60 + 30)[0], 'CAR-5:30')  # India
        tz, out = self.tz_for(9 * 60)
        self.assertTrue(any('is UTC+9:00 (TZ CAR-9' in l for l in out.splitlines()), out)

    def test_written_once_per_change(self):
        tz, out = self.tz_for(9 * 60, 9 * 60, 9 * 60)
        self.assertEqual(tz, 'CAR-9')
        self.assertEqual(sum('the car\'s clock' in l for l in out.splitlines()), 1)

    def test_bad_payload_ignored(self):
        src = (ROOT / 'src' / 'hud.h').read_text()
        c = src[src.index('void carClock(const u8 *a, u32 n) {'):]
        self.assertIn('if (n < 9 || a[2] != 5)', c[:200])
        self.assertIn('if (hh > 23 || mm > 59 || ss > 59)', c[:400])
        d = src[src.index('if (fb == 0xe0 && fkt == 0x515'):][:120]
        self.assertIn('carClock(p + 32, an);', d)

    def test_usb_sh_takes_it(self):
        u = (ROOT / 'plugin' / 'usb.sh').read_text()
        self.assertIn('TZF=/dev/shmem/carplaymenu-tz', u)
        self.assertIn('#define HUD_CAR_TZ "/dev/shmem/carplaymenu-tz"', (ROOT / 'src' / 'hud.h').read_text())


if __name__ == '__main__':
    unittest.main()
