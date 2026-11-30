"""v1.4: "Copy logs to USB" and "Install update from USB". rghook.c's rg_usb_due (the menu's request "USB1 <ms> copy|update", taken
under 10 s old), the request and result files the same on both sides, both rows in both menus, and plugin/usb.sh run under sh in a
fake tree (USB_TEST_ROOT): the logs copied to the stick's top, the newest CPA_own_v folder (nested too) installed, a full install
refused."""
import os, shutil, subprocess, tempfile, unittest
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

    def run_usb(self, root, act):
        u = (ROOT / 'plugin' / 'usb.sh').read_text()
        for p in ('/dev/shmem', '/mnt/umass', '/var/iap', '/fs/sda1', '/var/opt/hmi'):
            u = u.replace(p, str(root) + p)
        sh = Path(root, 'usb.sh')
        sh.write_text(u)
        subprocess.run(['sh', str(sh), act, 'test'], timeout=60, env=dict(os.environ, PATH='/usr/bin:/bin'))
        return Path(root, 'dev/shmem/carplaymenu-usb.result').read_text().strip()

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


if __name__ == '__main__':
    unittest.main()
