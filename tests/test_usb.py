"""v1.4: "Copy logs to USB" and "Install update from USB". rghook.c's rg_usb_due (the menu's request "USB1 <ms> copy|update", taken
under 10 s old), the request and result files the same on both sides, both rows in both menus, and plugin/usb.sh run under sh in a
fake tree (USB_TEST_ROOT): the logs copied to the stick's top, the newest CPA_own_v folder (nested too) installed, a full install
refused."""
import datetime, os, re, shutil, subprocess, tempfile, time, unittest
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
    {"USB1 5000 reboot\n", 5200}, {"USB1 5000 reboot\n", 15001}, {"USB1 5000 rebootx\n", 5200},
    {"USB1 5000 list\n", 5200}, {"USB1 5000 conn\n", 5200}, {"USB1 5000 connx\n", 5200},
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
        self.assertEqual(out, '1copy,1update,0,0,0,0,0,1update,1reboot,0,0,0,0,0,')  # fresh, 11 s old, in the future, unknown, a restart, no time; across the wrap; v1.5.02: reboot, 10 s old, another word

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
        # v1.6 (car log 2026-12-03): usb.sh is started without mm-ipod's LD_PRELOAD (spawnle with LD_PRELOAD left out), else ksh loads
        # librghook, whose init() removes the route guidance file and blanks the HUD
        st = s[s.index('static void usb_watch_step(void) {'):]
        st = st[:st.index('\n}\n')]
        self.assertIn('libc("spawnle")', st)
        self.assertIn('"LD_PRELOAD="', st)
        self.assertNotIn('libc("spawnl")', st)
        for xml in ('CarPlayMenu.xml', 'CarPlayMenu-hud.xml'):
            x = (ROOT / 'plugin' / xml).read_text()
            self.assertIn('action="151"', x)
            self.assertIn('action="155"', x)
            # v1.5.02 order: Copy logs, Install update, Restart head unit
            self.assertLess(x.index('action="151"'), x.index('action="155"'))
            self.assertLess(x.index('action="155"'), x.index('action="196"'))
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
        if act == 'update' and 'USB_NO_REBOOT' not in env and 'USB_ONOFF_BINS' not in env:
            e['USB_NO_REBOOT'] = '1'  # v1.9.09: a good install restarts the unit (test_v1909_reboot_after_install)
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
            self.assertTrue(res.startswith('ok 3 files'), res)  # v1.5.02: + the kept usb.sh log
            self.assertFalse((r / 'dev/shmem/carplaymenu-usb.lock').exists())  # released, the old folder gone
            names = [f for f in os.listdir(r / 'mnt/umassT') if f.startswith('cpa_')]
            stamp = names[0][4:13]
            ok = (now.strftime('%m%d_%H%M'), (now + datetime.timedelta(minutes=1)).strftime('%m%d_%H%M'))
            self.assertIn(stamp, ok)                                       # the car's time (UTC+9), not UTC
            # a live run's lock (this process) is left alone
            (r / 'dev/shmem/carplaymenu-usb.lock').write_text('%d\n' % os.getpid())
            # v1.6 (car, 2026-12-03: a stuck update held the lock and no log could be copied): a copy goes on beside it, and
            # leaves its lock alone; an update beside it is refused, and says so to the menu
            self.assertTrue(self.run_usb(r, 'copy', path=b).startswith('ok '))
            self.assertIn('copy: another run (%d) is going on: the logs are copied beside it' % os.getpid(),
                          (r / 'dev/shmem/carplaymenu-usb.log').read_text())
            self.assertEqual((r / 'dev/shmem/carplaymenu-usb.lock').read_text(), '%d\n' % os.getpid())
            self.assertEqual(self.run_usb(r, 'update', path=b), 'fail another run (%d) is going on' % os.getpid())
            self.assertEqual((r / 'dev/shmem/carplaymenu-usb.lock').read_text(), '%d\n' % os.getpid())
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
                             'ok CPA_own_v1.5 installed: restarting the head unit')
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
            # v1.8.04: usb.sh's own log only; its kept copy is the same (name by the file's time, same size: not again)
            res = self.run_usb(r, 'copy')
            self.assertTrue(res.startswith('ok 1 files') and res.endswith(', 1 already there'), res)
            (r / 'var/iap/rghook.log').write_text('x')
            res = self.run_usb(r, 'copy')
            self.assertTrue(res.startswith('ok 2 files'), res)                          # rghook.log and usb.sh's log (longer now)
            self.assertTrue([f for f in os.listdir(r / 'mnt/umassT') if re.fullmatch(r'cpa_\d{4}_\d{4}_rghook\.log', f)])
            for v in ('CPA_own_v1.3', 'CPA_own_v1.4', 'CPA_own_v1.10/CPA_own_v1.10', 'CPA_own_v1.9', 'CPA_own_v2.0'):
                f = r / 'mnt/umassT' / v
                (f / 'plugin').mkdir(parents=True)
                (f / 'VERSION.txt').write_text('x')
                if v != 'CPA_own_v2.0':                                                   # incomplete: not taken
                    (f / 'carplay-advanced.sh').write_text('echo "args $*"; echo SUCCESS: install completed\n')
            self.assertTrue(self.run_usb(r, 'update').startswith('fail not a HUD-only'))
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/hud_only').write_text('1')
            self.assertEqual(self.run_usb(r, 'update'), 'ok CPA_own_v1.10 installed: restarting the head unit')
            log = (r / 'dev/shmem/carplaymenu-update.log').read_text()
            self.assertIn('--payload %s/fs/sda1/opt/cpa-own/CPA_own_v1.10/plugin --kind id6 --mode hud --yes' % r, log)
            self.assertTrue([f for f in os.listdir(r / 'mnt/umassT') if f.endswith('_update.log')])
            # v1.5.01: the test builds' numbers (08 / 09 were bad octal for ksh)
            for v in ('CPA_own_v1.10.07', 'CPA_own_v1.10.08', 'CPA_own_v1.10.09'):
                f = r / 'mnt/umassT' / v
                (f / 'plugin').mkdir(parents=True)
                (f / 'VERSION.txt').write_text('x')
                (f / 'carplay-advanced.sh').write_text('echo "args $*"; echo SUCCESS: install completed\n')
            self.assertEqual(self.run_usb(r, 'update'), 'ok CPA_own_v1.10.09 installed: restarting the head unit')
            # v1.6.09: after a good install only its own copy stays; a failed one removes nothing
            dest = r / 'fs/sda1/opt/cpa-own'
            self.assertEqual(sorted(os.listdir(dest)), ['CPA_own_v1.10.09', 'installed'])
            (dest / 'keep.txt').write_text('x')                                          # not a CPA_own_v folder: left
            f = r / 'mnt/umassT' / 'CPA_own_v1.11'
            (f / 'plugin').mkdir(parents=True)
            (f / 'VERSION.txt').write_text('x')
            (f / 'carplay-advanced.sh').write_text('echo "args $*"; exit 1\n')
            self.assertTrue(self.run_usb(r, 'update').startswith('fail CPA_own_v1.11 not installed'))
            self.assertEqual(sorted(os.listdir(dest)), ['CPA_own_v1.10.09', 'CPA_own_v1.11', 'installed', 'keep.txt'])
            (f / 'carplay-advanced.sh').write_text('echo "args $*"; echo SUCCESS: install completed\n')
            self.assertEqual(self.run_usb(r, 'update'), 'ok CPA_own_v1.11 installed: restarting the head unit')
            self.assertEqual(sorted(os.listdir(dest)), ['CPA_own_v1.11', 'installed', 'keep.txt'])
            self.assertIn('update: 1 earlier copies removed', (r / 'dev/shmem/carplaymenu-usb.log').read_text())

    def test_v19_named_by_the_start(self):
        """v1.9 (the owner: a log still being written got a new name at each copy): named by its start ("the car's clock" line), the
        same log copied again keeps its name, the longer copy in place of the shorter; two logs started in the same minute: _2"""
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            self.tree(r)
            k = r / 'var/opt/hmi/data/rw/carplaymenu/logs'
            k.mkdir(parents=True)
            menu = "CarPlayMenu: boot.sh: start\nCarPlayMenu: HUD: v1.5: the car's clock 06:38:58 is UTC+9:00 (TZ CAR-9)\n13.9 x\n"
            (r / 'dev/shmem/carplaymenu.log').write_text(menu)
            (k / 'carplaymenu.log').write_text(menu)  # the same boot's, on the disk
            (r / 'var/iap/rghook.log').write_text("transport fd 6\n31.0 CarPlayMenu: HUD: v1.5: the car's clock 06:39:40 is UTC+9:00\n")
            (r / 'var/iap/rghook.log.1').write_text("transport fd 6\n27.5 CarPlayMenu: HUD: v1.5: the car's clock 06:39:10 is UTC+9:00\nx\n")
            res = self.run_usb(r, 'copy')
            names = sorted(f for f in os.listdir(r / 'mnt/umassT') if f.startswith('cpa_'))
            self.assertEqual(len([n for n in names if re.fullmatch(r'cpa_\d{4}_0638_menu\.log', n)]), 1, names)
            self.assertEqual(len([n for n in names if re.fullmatch(r'cpa_\d{4}_0639_rghook(_2)?\.log', n)]), 2, names)
            self.assertTrue(res.endswith(', 2 already there'), res)  # the disk's copy of the menu log, the kept usb.sh log
            # the menu log grew: copied again under the same name, in place of the shorter copy
            (r / 'dev/shmem/carplaymenu.log').write_text(menu + '500.0 more\n')
            with tempfile.TemporaryDirectory() as b:  # v1.9: as on hu-omap (2026-12-10: wc not seen working there): ls, no wc
                for c in ('cat', 'cp', 'rm', 'mkdir', 'date', 'grep', 'sh', 'ls', 'tr'):
                    os.symlink(shutil.which(c, path='/usr/bin:/bin'), Path(b, c))
                res = self.run_usb(r, 'copy', path=b)
            self.assertIn('(1 longer than the copy there, replaced)', res)
            names2 = sorted(f for f in os.listdir(r / 'mnt/umassT') if f.startswith('cpa_'))
            self.assertEqual([n for n in names2 if '_menu' in n], [n for n in names if '_menu' in n])
            m = [n for n in names2 if '_menu' in n][0]
            self.assertIn('500.0 more', (r / 'mnt/umassT' / m).read_text())

    def test_v1502_kept_logs_copied(self):
        # v1.5.02: the logs kept on the disk (and their .1 .. .4) go to the stick as cpa_<time>_kept_<name>; usb.sh's lines and the
        # installer's output are kept there too
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            self.tree(r)
            k = r / 'var/opt/hmi/data/rw/carplaymenu/logs'
            k.mkdir(parents=True)
            for i, n in enumerate(('carplaymenu.log', 'carplaymenu.log.1', 'carplaymenu.log.2', 'carplaymenu.log.4', 'carplaymenu-update.log.1')):
                (k / n).write_text(n + '\n' + 'x' * i)
            old = time.time() - 3 * 3600  # v1.8.04: a log kept from before is named by its own time
            os.utime(k / 'carplaymenu.log.4', (old, old))
            res = self.run_usb(r, 'copy')
            self.assertTrue(res.startswith('ok 7 files'), res)  # rghook.log, usb.sh's log, 5 kept (the kept usb.sh log the same)
            names = sorted(f.split('_', 3)[3] for f in os.listdir(r / 'mnt/umassT') if f.startswith('cpa_'))
            # v1.8.04: cpa_<MMDD>_<HHMM>_<kind>.log by the log's own time; the same name and another size: _2, _3, ...
            self.assertEqual(names, ['menu.log', 'menu.log', 'menu_2.log', 'menu_3.log', 'rghook.log', 'update.log', 'usb.log'])
            t4 = time.strftime('%m%d_%H%M', time.gmtime(old + 9 * 3600))  # v1.9.09: no carplaymenu-tz here: Korean time
            self.assertTrue(os.path.exists(r / 'mnt/umassT' / ('cpa_%s_menu.log' % t4)))
            # copied again: nothing new but usb.sh's own log (it grew)
            res = self.run_usb(r, 'copy')
            self.assertTrue(res.startswith('ok 1 files') and res.endswith('7 already there'), res)
            self.assertIn('usb.sh (test): run copy', (k / 'carplaymenu-usb.log').read_text())
            # the installer's output is added to the kept update log
            f = r / 'mnt/umassT/CPA_own_v1.5.02'
            (f / 'plugin').mkdir(parents=True)
            (f / 'VERSION.txt').write_text('x')
            (f / 'carplay-advanced.sh').write_text('echo installer-said-this; echo SUCCESS: install completed\n')
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/hud_only').write_text('1')
            self.assertTrue(self.run_usb(r, 'update').startswith('ok CPA_own_v1.5.02 installed'))
            self.assertIn('installer-said-this', (k / 'carplaymenu-update.log').read_text())

    def test_v1909_reboot_after_install(self):
        # v1.9.09: a good install restarts the head unit at once (appreset); a failed one does not
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            self.tree(r)
            calls = r / 'calls'
            onoff = r / 'OnOffDSICommander'
            onoff.write_text('#!/bin/sh\necho "onoff $*" >> %s\nexit 0\n' % calls)
            onoff.chmod(0o755)
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/hud_only').write_text('1')
            f = r / 'mnt/umassT/CPA_own_v1.9.09'
            (f / 'plugin').mkdir(parents=True)
            (f / 'VERSION.txt').write_text('x')
            (f / 'carplay-advanced.sh').write_text('echo FAILED; exit 3\n')
            res = self.run_usb(r, 'update', USB_ONOFF_BINS=str(onoff), USB_REBOOT_WAIT='0')
            self.assertTrue(res.startswith('fail CPA_own_v1.9.09 not installed'), res)
            self.assertFalse(calls.exists())
            (f / 'carplay-advanced.sh').write_text('echo SUCCESS: install completed\n')
            self.run_usb(r, 'update', USB_ONOFF_BINS=str(onoff), USB_REBOOT_WAIT='0')
            self.assertEqual(calls.read_text(), 'onoff appreset\n')
            self.assertIn('update: restarting the head unit now', (r / 'dev/shmem/carplaymenu-usb.log').read_text())

    def test_v1502_reboot(self):
        # v1.5.02: "Restart head unit": OnOffDSICommander appreset, then (still running) libcpreboot.so; waits for another run, and
        # gives up after the wait without a reboot
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            self.tree(r)
            calls = r / 'calls'
            onoff = r / 'OnOffDSICommander'
            onoff.write_text('#!/bin/sh\necho "onoff $*" >> %s\nexit 0\n' % calls)
            onoff.chmod(0o755)
            env = dict(USB_ONOFF_BINS=str(onoff), USB_REBOOT_WAIT='0')
            # neither: no reboot
            self.assertEqual(self.run_usb(r, 'reboot', USB_ONOFF_BINS=str(r / 'none')),
                             'fail neither OnOffDSICommander nor libcpreboot.so found: no reboot')
            # appreset only, the unit still running, no library
            self.assertEqual(self.run_usb(r, 'reboot', **env),
                             'fail %s appreset did not restart the head unit, no libcpreboot.so' % onoff)
            self.assertEqual(calls.read_text(), 'onoff appreset\n')
            # with the library: appreset, then libcpreboot.so (which returns here: a file that is no library)
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/libcpreboot.so').write_text('x')
            self.assertEqual(self.run_usb(r, 'reboot', **env), 'fail the reboot did not happen (libcpreboot.so returned)')
            log = (r / 'dev/shmem/carplaymenu-usb.log').read_text()
            self.assertIn('ok rebooting (%s)' % onoff, log)
            self.assertIn('reboot: still running: libcpreboot.so', log)
            kept = (r / 'fs/sda1/opt/hmi/data/ID5/carplaymenu/logs/carplaymenu-usb.log').read_text()
            self.assertIn('reboot: the logs are kept in', kept)
            # another live run that is still writing its log: waited for, then given up (USB_WAIT_S 4 for the test)
            (r / 'dev/shmem/carplaymenu-usb.lock').write_text('%d\n' % os.getpid())
            calls.unlink()
            ulog = r / 'dev/shmem/carplaymenu-update.log'
            w = subprocess.Popen(['sh', '-c', 'for i in 1 2 3 4 5 6 7 8; do echo line >> %s; sleep 1; done' % ulog])
            try:
                self.assertEqual(self.run_usb(r, 'reboot', USB_WAIT_S='4', **env),
                                 'fail another run (%d) still going on after 2 minutes: no reboot' % os.getpid())
            finally:
                w.wait()
            self.assertFalse(calls.exists())
            # v1.6 (car, 2026-12-03: an update stuck at "installing"): a live run that wrote nothing in that time is taken as
            # stuck: its unfinished update log is kept, its lock left, and the unit restarted
            kept_u = r / 'fs/sda1/opt/hmi/data/ID5/carplaymenu/logs/carplaymenu-update.log'
            self.assertFalse(kept_u.exists())
            res = self.run_usb(r, 'reboot', USB_WAIT_S='2', **env)
            self.assertEqual(res, 'fail the reboot did not happen (libcpreboot.so returned)')
            self.assertEqual(calls.read_text(), 'onoff appreset\n')
            self.assertIn('wrote nothing in that time: taken as stuck', (r / 'dev/shmem/carplaymenu-usb.log').read_text())
            self.assertIn('line\n', kept_u.read_text())
            self.assertIn('=== unfinished: kept at the restart', kept_u.read_text())
            self.assertEqual((r / 'dev/shmem/carplaymenu-usb.lock').read_text(), '%d\n' % os.getpid())
            before = kept_u.read_text()
            self.run_usb(r, 'reboot', USB_WAIT_S='2', **env)                 # kept once only
            self.assertEqual(kept_u.read_text(), before)
            calls.unlink()
            # ... a run that ends while it waits: the reboot goes on
            # (an orphan, so init reaps it: a zombie child of this process would still answer kill -0)
            pid = int(subprocess.run(['sh', '-c', 'sleep 1 >/dev/null 2>&1 & echo $!'], capture_output=True, text=True).stdout)
            (r / 'dev/shmem/carplaymenu-usb.lock').write_text('%d\n' % pid)
            res = self.run_usb(r, 'reboot', USB_WAIT_S='10', **env)
            self.assertEqual(res, 'fail the reboot did not happen (libcpreboot.so returned)')
            self.assertEqual(calls.read_text(), 'onoff appreset\n')


if __name__ == '__main__':
    unittest.main()
