"""v1.4: "Copy logs to USB" and "Install update from USB". rghook.c's rg_usb_due (the menu's request "USB1 <ms> copy|update", taken
under 10 s old), the request and result files the same on both sides, both rows in both menus, and plugin/usb.sh run under sh in a
fake tree (USB_TEST_ROOT): the logs copied to the stick's top, the newest CPA_own_v folder (nested too) installed, a full install
refused."""
import datetime, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = r'''
#define read rg_read_hook
#define write rg_write_hook
#include "rghook.c"
#undef read
#undef write
extern int printf(const char *, ...);
int main(void) {
  struct { const char *c; u32 now; } t[] = {
    {"USB1 5000 copy\n", 5200}, {"USB1 5000 update\n", 5200}, {"USB1 5000 copy\n", 16000}, {"USB1 5000 copy\n", 4000},
    {"USB1 5000 rm\n", 5200}, {"CPR1 5000\n", 5200}, {"USB1 copy\n", 5200}, {"USB1 4294967000 update", 200},
  };
  char a[8];
  for (unsigned i = 0; i < sizeof t / sizeof t[0]; i++) { int d = rg_usb_due(t[i].c, t[i].now, a, sizeof a); printf("%d%s,", d, d ? a : ""); }
  printf("\n");
  return 0;
}
'''


class Usb(unittest.TestCase):
    def test_due(self):
        if not shutil.which('clang'):
            self.skipTest('clang not found')
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'm.c').write_text(MAIN)
            subprocess.run(['clang', '-w', '-I', str(ROOT / 'src'), '-o', str(Path(d, 'm')), str(Path(d, 'm.c'))], check=True)
            out = subprocess.run([str(Path(d, 'm'))], capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(out, '1copy,1update,0,0,0,0,0,1update,')  # fresh, 11 s old, in the future, unknown, a restart, no time; across the wrap

    def test_both_sides_and_menus(self):
        s = (ROOT / 'src' / 'rghook.c').read_text()
        c = (ROOT / 'src' / 'cpm.cpp').read_text()
        u = (ROOT / 'plugin' / 'usb.sh').read_text()
        self.assertIn('#define RG_USB_REQ "/dev/shmem/carplaymenu-usbreq"', s)
        self.assertIn('kReq = "/dev/shmem/carplaymenu-usbreq"', c)
        self.assertIn('RES=/dev/shmem/carplaymenu-usb.result', u)
        self.assertIn('kRes = "/dev/shmem/carplaymenu-usb.result"', c)
        w = s[s.index('static void *restart_watch(void *a) {'):]
        self.assertIn('usb_watch_step();', w[:w.index('\n}\n')])
        for xml in ('CarPlayMenu.xml', 'CarPlayMenu-hud.xml'):
            x = (ROOT / 'plugin' / xml).read_text()
            self.assertIn('action="151"', x)
            self.assertIn('action="155"', x)
            self.assertLess(x.index('action="144"'), x.index('action="151"'))   # under Restart CarPlay
        i = (ROOT / 'carplay-advanced.sh').read_text()
        for line in i.splitlines():
            if line.startswith('FILES_FULL=') or line.startswith('FILES_HUD='):
                self.assertIn('usb.sh', line)

    def run_usb(self, root, act, path='/usr/bin:/bin', **env):
        u = (ROOT / 'plugin' / 'usb.sh').read_text()
        for p in ('/dev/shmem', '/mnt/umass', '/var/iap', '/fs/sda1', '/var/opt/hmi', '/var/opt/carplay-advanced.lock'):
            u = u.replace(p, str(root) + p)
        u = u.replace('PATH=/bin:/usr/bin:/sbin:/usr/sbin:/proc/boot:$PATH', 'PATH=$PATH')  # the test's PATH only
        sh = Path(root, 'usb.sh')
        sh.write_text(u)
        e = dict(os.environ, PATH=path)
        e.pop('TZ', None)
        e.update(env)
        subprocess.run(['/bin/sh', str(sh), act, 'test'], timeout=60, env=e)
        return Path(root, 'dev/shmem/carplaymenu-usb.result').read_text().strip()

    def tree(self, r):
        for p in ('dev/shmem', 'mnt/umassT', 'var/iap', 'var/opt/hmi/data/rw/Plugins/CarPlayMenu'):
            (r / p).mkdir(parents=True)
        (r / 'var/iap/rghook.log').write_text('x')

    def test_v15_lock_touch_preload_time(self):
        # v1.5, found in the car 2026-11-30: no folders in /dev/shmem (the lock is a file), no touch on hu-omap, mm-ipod's
        # LD_PRELOAD inherited, the file names in UTC
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as b:
            r = Path(d)
            self.tree(r)
            for c in ('cat', 'cp', 'rm', 'mkdir', 'date', 'grep', 'sh'):   # a PATH without touch
                os.symlink(shutil.which(c, path='/usr/bin:/bin'), Path(b, c))
            dead = subprocess.Popen(['true'])
            dead.wait()
            (r / 'dev/shmem/carplaymenu-usb.lock').mkdir()                 # v1.4's lock folder, its run gone
            (r / 'dev/shmem/carplaymenu-usb.lock/pid').write_text('%d\n' % dead.pid)
            (r / 'dev/shmem/carplaymenu-tz').write_text('CAR-9')  # as v1.5's first hud.h wrote it: no newline
            now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)
            res = self.run_usb(r, 'copy', path=b, LD_PRELOAD='')
            self.assertTrue(res.startswith('ok 2 files'), res)
            self.assertFalse((r / 'dev/shmem/carplaymenu-usb.lock').exists())  # released, the old folder gone
            names = [f for f in os.listdir(r / 'mnt/umassT') if f.startswith('cpa_')]
            stamp = names[0][4:13]
            ok = (now.strftime('%m%d_%H%M'), (now + datetime.timedelta(minutes=1)).strftime('%m%d_%H%M'))
            self.assertIn(stamp, ok)                                       # the car's time (UTC+9), not UTC
            # a live run's lock (this process) is left alone
            (r / 'dev/shmem/carplaymenu-usb.lock').write_text('%d\n' % os.getpid())
            (r / 'dev/shmem/carplaymenu-usb.result').write_text('before')
            self.assertEqual(self.run_usb(r, 'copy', path=b), 'before')
            self.assertIn('another run (%d) is going on' % os.getpid(), (r / 'dev/shmem/carplaymenu-usb.log').read_text())
            (r / 'dev/shmem/carplaymenu-usb.lock').unlink()
            # the update: no LD_PRELOAD for the installer; the installer's stale lock removed, a live one respected
            f = r / 'mnt/umassT/CPA_own_v1.5'
            (f / 'plugin').mkdir(parents=True)
            (f / 'VERSION.txt').write_text('x')
            (f / 'carplay-advanced.sh').write_text('echo "preload [$LD_PRELOAD]"; echo SUCCESS: install completed\n')
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/hud_only').write_text('1')
            il = r / 'var/opt/carplay-advanced.lock'
            il.mkdir(parents=True)
            (il / 'pid').write_text('%d\n' % os.getpid())
            self.assertEqual(self.run_usb(r, 'update', path=b), 'fail another install (%d) is going on' % os.getpid())
            (il / 'pid').write_text('%d\n' % dead.pid)
            self.assertEqual(self.run_usb(r, 'update', path=b, LD_PRELOAD='/nowhere/librghook.so'),
                             'ok CPA_own_v1.5 installed: restart the head unit')
            self.assertFalse(il.exists())
            self.assertIn('preload []', (r / 'dev/shmem/carplaymenu-update.log').read_text())
            self.assertIn("the installer's stale lock removed", (r / 'dev/shmem/carplaymenu-usb.log').read_text())
            code = '\n'.join(l for l in (ROOT / 'plugin' / 'usb.sh').read_text().splitlines() if not l.lstrip().startswith('#'))
            self.assertNotIn('touch "', code)

    def test_script(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for p in ('dev/shmem', 'mnt/umassT', 'var/iap', 'var/opt/hmi/data/rw/Plugins/CarPlayMenu'):
                (r / p).mkdir(parents=True)
            self.assertTrue(self.run_usb(r, 'copy').startswith('ok 1 files'))           # usb.sh's own log only
            (r / 'var/iap/rghook.log').write_text('x')
            res = self.run_usb(r, 'copy')
            self.assertTrue(res.startswith('ok 2 files'), res)                          # rghook.log and usb.sh's own log
            self.assertTrue([f for f in os.listdir(r / 'mnt/umassT') if f.startswith('cpa_') and f.endswith('_rghook.log')])
            for v in ('CPA_own_v1.3', 'CPA_own_v1.4', 'CPA_own_v1.10/CPA_own_v1.10', 'CPA_own_v1.9', 'CPA_own_v2.0'):
                f = r / 'mnt/umassT' / v
                (f / 'plugin').mkdir(parents=True)
                (f / 'VERSION.txt').write_text('x')
                if v != 'CPA_own_v2.0':                                                   # incomplete: not taken
                    (f / 'carplay-advanced.sh').write_text('echo "args $*"; echo SUCCESS: install completed\n')
            self.assertTrue(self.run_usb(r, 'update').startswith('fail not a HUD-only'))
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/hud_only').write_text('1')
            self.assertEqual(self.run_usb(r, 'update'), 'ok CPA_own_v1.10 installed: restart the head unit')
            log = (r / 'dev/shmem/carplaymenu-update.log').read_text()
            self.assertIn('--payload %s/fs/sda1/opt/cpa-own/CPA_own_v1.10/plugin --kind id6 --mode hud --yes' % r, log)
            self.assertTrue([f for f in os.listdir(r / 'mnt/umassT') if f.endswith('_update.log')])
            # v1.5.01: the test builds' numbers (08 / 09 were bad octal for ksh)
            for v in ('CPA_own_v1.10.07', 'CPA_own_v1.10.08', 'CPA_own_v1.10.09'):
                f = r / 'mnt/umassT' / v
                (f / 'plugin').mkdir(parents=True)
                (f / 'VERSION.txt').write_text('x')
                (f / 'carplay-advanced.sh').write_text('echo "args $*"; echo SUCCESS: install completed\n')
            self.assertEqual(self.run_usb(r, 'update'), 'ok CPA_own_v1.10.09 installed: restart the head unit')


if __name__ == '__main__':
    unittest.main()
