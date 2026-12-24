"""The bootloop guard in the CarPlayMenu plugin's boot.sh: failed boots in a row (boot_pending left over) -> safe mode at 3, the plugin
disabled at 3 more while in safe mode; a good boot (the plugin deleted boot_pending) resets the count. Runs the real boot.sh with ksh
on folders in a temp dir (CPM_DIR / CPM_PLUGIN_DIR / CPM_LOG); no switch files, so it makes no links."""
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

BOOT = Path(__file__).resolve().parents[1] / 'plugin/boot.sh'
KSH = shutil.which('ksh')


@unittest.skipUnless(KSH, 'no ksh')
class BootGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.d = self.tmp / 'carplaymenu'
        self.pl = self.tmp / 'Plugins/CarPlayMenu'
        self.d.mkdir()
        self.pl.mkdir(parents=True)
        (self.pl / 'CarPlayMenu.manifest').write_text('m')
        self.log = self.tmp / 'log'

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def boot(self, good=False, hmi_running=False):
        """One boot: boot.sh, then (good) the plugin deleting boot_pending after its minute. hmi_running: a fake pidin that lists
        HmiMain3D (boot.sh run by the installer on a running unit)."""
        env = dict(os.environ, CPM_DIR=str(self.d), CPM_PLUGIN_DIR=str(self.pl), CPM_LOG=str(self.log))
        if hmi_running:
            bin_ = self.tmp / 'bin'
            bin_.mkdir(exist_ok=True)
            (bin_ / 'pidin').write_text('#!/bin/sh\necho "  12345   1 /opt/hmi/bin/HmiMain3D  10r RUNNING"\n')
            (bin_ / 'pidin').chmod(0o755)
            env['PATH'] = f'{bin_}:{env["PATH"]}'
        subprocess.run([KSH, str(BOOT)], env=env, check=True)
        if good:
            (self.d / 'boot_pending').unlink(missing_ok=True)

    def strikes(self):
        return int((self.d / 'boot_strikes').read_text())

    def safe(self):
        return (self.d / 'safe_mode').exists()

    def enabled(self):
        return (self.pl / 'CarPlayMenu.manifest').exists()

    def test_good_boots_never_trip(self):
        for _ in range(5):
            self.boot(good=True)
        self.assertEqual(self.strikes(), 0)
        self.assertFalse(self.safe())
        self.assertTrue(self.enabled())

    def test_one_failed_boot_changes_nothing(self):
        self.boot()                 # failed (boot_pending left)
        self.boot(good=True)
        self.assertEqual(self.strikes(), 1)
        self.boot(good=True)
        self.assertEqual(self.strikes(), 0)
        self.assertFalse(self.safe())
        self.assertTrue(self.enabled())

    def test_three_failed_boots_safe_mode(self):
        for _ in range(3):
            self.boot()
        self.assertFalse(self.safe())
        self.boot(good=True)        # sees the 3rd failure
        self.assertTrue(self.safe())
        self.assertTrue(self.enabled())
        self.assertIn('SAFE MODE', self.log.read_text())
        self.boot(good=True)        # safe mode is sticky across good boots
        self.assertTrue(self.safe())

    def test_failing_in_safe_mode_disables_plugin(self):
        (self.d / 'safe_mode').write_text('1')
        for _ in range(3):
            self.boot()
        self.assertTrue(self.enabled())
        self.boot()
        self.assertFalse(self.enabled())
        self.assertTrue((self.pl / 'CarPlayMenu.manifest.disabled').exists())
        self.assertFalse((self.d / 'boot_pending').exists())   # disabled plugin: nobody would delete it

    def test_restart_to_apply_is_not_a_failure(self):
        # the plugin's onRestart deletes boot_pending and safe_mode before rebooting
        (self.d / 'safe_mode').write_text('1')
        self.boot()
        (self.d / 'boot_pending').unlink()
        (self.d / 'safe_mode').unlink()
        self.boot(good=True)
        self.assertEqual(self.strikes(), 0)
        self.assertFalse(self.safe())

    def test_run_while_hmi_is_up_is_not_a_boot(self):
        self.boot(good=True)        # a good boot: count 0, boot_pending gone after the plugin's minute
        self.boot(hmi_running=True)  # the installer's relink
        self.assertFalse((self.d / 'boot_pending').exists())
        self.assertEqual(self.strikes(), 0)
        self.assertIn('not a boot', self.log.read_text())
        self.boot(good=True)
        self.assertEqual(self.strikes(), 0)

    def hud_boot(self, pids=(), wait=1.6, **t):
        """A boot of the turn-by-turn-only install: pidin lists nothing at boot.sh's start, then the HMI with each process id of pids in
        turn (the last one from then on; None: not listed). A step of 10 s lasts 0.05 s here."""
        (self.pl / 'hud_only').write_text('1')
        bin_ = self.tmp / 'bin'
        bin_.mkdir(exist_ok=True)
        (self.tmp / 'n').write_text('0')
        (self.tmp / 'pids').write_text('\n'.join(['-'] + ['-' if p is None else str(p) for p in pids]) + '\n')
        (bin_ / 'pidin').write_text(f"""#!/bin/sh
n=$(($(cat {self.tmp}/n) + 1)); echo $n > {self.tmp}/n
p=$(sed -n ${{n}}p {self.tmp}/pids); [ -n "$p" ] || p=$(tail -n 1 {self.tmp}/pids)
echo "     pid tid name               prio STATE       Blocked"
[ "$p" = - ] || echo "  $p   1 /opt/hmi/bin/HmiMain3D  10r RUNNING"
""")
        (bin_ / 'pidin').chmod(0o755)
        env = dict(os.environ, CPM_DIR=str(self.d), CPM_PLUGIN_DIR=str(self.pl), CPM_LOG=str(self.log), PATH=f'{bin_}:/usr/bin:/bin')
        env.update({'CPM_GOOD_S': '40', 'CPM_STEP_S': '10', 'CPM_NOHMI_S': '80', 'CPM_GIVEUP_S': '150', 'CPM_SLEEP': '0.05'}, **t)
        t0 = time.time()
        subprocess.run([KSH, str(BOOT)], env=env, check=True)
        self.assertLess(time.time() - t0, 1)     # boot.sh itself does not wait
        while (self.d / 'boot_pending').exists() and time.time() - t0 < wait:
            time.sleep(0.02)
        time.sleep(0.1)
        return not (self.d / 'boot_pending').exists()

    def test_v25_hud_only_good_boot_without_the_menu(self):
        for _ in range(5):
            self.assertTrue(self.hud_boot([None, 77]))
        self.assertEqual(self.strikes(), 0)
        self.assertFalse(self.safe())
        self.assertIn('counts as good', self.log.read_text())

    def test_v25_hud_only_hmi_not_listed_is_no_failure(self):
        # pidin lists no HMI at all (another name, or pidin silent): the head unit's running time decides, never safe mode
        for _ in range(5):
            self.assertTrue(self.hud_boot([None]))
        self.assertFalse(self.safe())

    def test_v25_hud_only_hmi_starting_again_and_again(self):
        for k in range(3):
            self.assertFalse(self.hud_boot([i // 2 + 100 for i in range(60)], wait=3.0))
        self.assertIn('stays marked', self.log.read_text())
        (self.d / 'hud_guidance').write_text('1')
        (self.d / 'bin').mkdir()
        (self.d / 'bin/mm-ipod').write_text('x')
        (self.d / 'mm-ipod').write_text('x')
        self.assertTrue(self.hud_boot([7]))
        self.assertTrue(self.safe())
        self.assertIn('safe mode: no links', self.log.read_text())
        self.assertNotIn('linked /opt/conn/bin/carplay/mm-ipod', self.log.read_text())
        self.assertTrue(self.enabled())

    def test_v25_hud_only_resets_soon_after_the_start(self):
        # the head unit resets before the good boot: the watcher goes with it
        (self.pl / 'hud_only').write_text('1')
        for _ in range(4):
            (self.d / 'boot_pending').write_text('1')
            self.assertTrue(self.hud_boot([7]))
            (self.d / 'boot_pending').write_text('1')
        self.assertTrue(self.safe())

    def test_v1502_kept_logs_turn_at_boot(self):
        # v1.5.02: the logs kept on the disk ($D/logs): at a boot x.log -> x.log.1 -> ... -> x.log.4 (four kept), boot.sh's lines also
        # go to the new carplaymenu.log; a run while the HMI is up turns nothing
        k = self.d / 'logs'
        self.boot(good=True)
        self.assertIn('boot.sh: start', (k / 'carplaymenu.log').read_text())
        (k / 'carplaymenu-update.log').write_text('update 1\n')
        for i in range(1, 7):
            (k / 'carplaymenu-usb.log').write_text('usb %d\n' % i)
            self.boot(good=True)
            self.assertEqual((k / 'carplaymenu-usb.log.1').read_text(), 'usb %d\n' % i)
            self.assertFalse((k / 'carplaymenu-usb.log').exists())
        self.assertEqual([(k / ('carplaymenu-usb.log.%d' % n)).read_text() for n in (1, 2, 3, 4)],
                         ['usb 6\n', 'usb 5\n', 'usb 4\n', 'usb 3\n'])                 # usb 1, 2 gone: four kept
        self.assertEqual((k / 'carplaymenu-update.log.4').read_text(), 'update 1\n')
        self.assertEqual(sorted(p.name for p in k.iterdir() if p.name.startswith('carplaymenu.log')),
                         ['carplaymenu.log', 'carplaymenu.log.1', 'carplaymenu.log.2', 'carplaymenu.log.3', 'carplaymenu.log.4'])
        (k / 'carplaymenu-usb.log').write_text('usb 4\n')
        self.boot(hmi_running=True)  # the installer's relink: nothing turned
        self.assertEqual((k / 'carplaymenu-usb.log').read_text(), 'usb 4\n')
        self.assertEqual((k / 'carplaymenu-usb.log.1').read_text(), 'usb 6\n')
        self.assertIn('not a boot', (k / 'carplaymenu.log').read_text())

    def test_garbage_count(self):
        (self.d / 'boot_strikes').write_text('x\n')
        self.boot()
        self.boot(good=True)
        self.assertEqual(self.strikes(), 1)


if __name__ == '__main__':
    unittest.main()
