"""v2.1 (CPA_own, the owner 2026-12-18): the USB rows' progress on the street line of the cluster and the HUD (usb.sh writes
/dev/shmem/carplaymenu-usb.show, hud.h usbStep shows it with the seconds), and the heading arrow in place of the compass card."""
import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tests' / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


p6 = load('p6', 'test_hud_6wb_path.py')
v1801 = load('v1801', 'test_hud_v1801.py')
v1802 = load('v1802', 'test_hud_v1802.py')
tusb = load('tusb', 'test_usb.py')
STREET = 0x1A

EXTRA = r"""
    else if (!strcmp(cmd, "usb")) { usbStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "usbw")) { FILE *f = fopen(HUD_USB_SHOW, "w"); if (f) { fputs(line + 5, f); fputc('\n', f); fclose(f); } }
    else if (!strcmp(cmd, "usbx")) unlink(HUD_USB_SHOW);
"""


class UsbShow(unittest.TestCase):
    """usb.sh's progress lines"""

    def show(self, r):
        p = Path(r, 'dev/shmem/carplaymenu-usb.show')
        return p.read_text().split('\n')[0] if p.exists() else None  # the second line: the run's number

    def test_copy_count_and_done(self):
        u = tusb.Usb('run_usb')
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as b:
            r = Path(d)
            u.tree(r)
            (r / 'dev/shmem/carplaymenu.log').write_text('y')
            # a cp that records the progress line at every copy
            rec = Path(b, 'seen')
            Path(b, 'cp').write_text('#!/bin/sh\nhead -1 %s/dev/shmem/carplaymenu-usb.show >> %s\nexec /bin/cp "$@"\n' % (r, rec))
            os.chmod(Path(b, 'cp'), 0o755)
            res = u.run_usb(r, 'copy', path='%s:/usr/bin:/bin' % b)
            self.assertTrue(res.startswith('ok '), res)
            seen = rec.read_text().splitlines()
            self.assertTrue(seen and all(l.startswith('R COPY ') for l in seen), seen)
            total = seen[0].split('/')[1]
            # a cp at each new copy (a log already on the stick is counted but not copied)
            self.assertEqual([l.split()[2] for l in seen], ['%d/%s' % (i + 1, total) for i in range(len(seen))])
            self.assertEqual(self.show(r), 'D COPY OK')  # v2.2: done without a number
            # copied again (only the usb.sh log grew): OK
            self.assertTrue(u.run_usb(r, 'copy').startswith('ok '))
            self.assertEqual(self.show(r), 'D COPY OK')
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            u.tree(r)
            shutil.rmtree(r / 'mnt/umassT')
            self.assertTrue(u.run_usb(r, 'copy').startswith('fail no USB stick'))
            self.assertEqual(self.show(r), 'D COPY FAIL NO USB')

    def test_install(self):
        u = tusb.Usb('run_usb')
        steps = ('Backups first', 'Backups written and compared.', 'Plugin files staged and compared',
                 'Route-guidance wrapper (mm-ipod + librghook) staged', 'Links for the switched-on options made',
                 'SUCCESS: install completed')
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            u.tree(r)
            (r / 'var/opt/hmi/data/rw/Plugins/CarPlayMenu/hud_only').write_text('1')
            u.run_usb(r, 'update')
            self.assertEqual(self.show(r), 'D INSTALL NO FILES')

            def folder(v, script):
                f = r / 'mnt/umassT' / ('CPA_own_v' + v)
                (f / 'plugin').mkdir(parents=True, exist_ok=True)
                (f / 'VERSION.txt').write_text('x')
                (f / 'carplay-advanced.sh').write_text(script)
                return f
            # the installer's steps: the progress line after each (usb.sh looks every second)
            rec = r / 'seen'
            show = r / 'dev/shmem/carplaymenu-usb.show'
            script = ''.join('echo "%s"; sleep 1.3; head -1 %s >> %s\n' % (m, show, rec) for m in steps)
            f1 = folder('2.1', script)
            self.assertEqual(u.run_usb(r, 'update'), 'ok CPA_own_v2.1 installed: restarting the head unit')
            self.assertEqual(self.show(r), 'D INSTALL OK')
            seen = [l.strip() for l in rec.read_text().splitlines()]
            self.assertEqual(seen[:5], ['R INSTALL %d/6' % k for k in range(1, 6)], seen)
            # the same version again: nothing installed, no restart
            self.assertEqual(u.run_usb(r, 'update'), 'ok CPA_own_v2.1 is installed already: nothing installed')
            self.assertEqual(self.show(r), 'D SAME VERSION')
            # a lower one alone on the stick: installed
            shutil.rmtree(f1)
            f0 = folder('2.0', 'echo SUCCESS: install completed\n')
            self.assertEqual(u.run_usb(r, 'update'), 'ok CPA_own_v2.0 installed: restarting the head unit')
            # a higher one that fails
            folder('2.1.01', 'exit 3\n')
            u.run_usb(r, 'update')
            self.assertEqual(self.show(r), 'D INSTALL FAIL')
            # the version installed is still the lower one
            self.assertEqual(u.run_usb(r, 'update').split(':')[0], 'fail CPA_own_v2.1.01 not installed (exit 3)')
            shutil.rmtree(r / 'mnt/umassT/CPA_own_v2.1.01')
            self.assertEqual(u.run_usb(r, 'update'), 'ok CPA_own_v2.0 is installed already: nothing installed')

    def test_texts_fit_the_cluster(self):
        """every fixed text within the cluster's safe width (findings/hud-texts.md: capitals 0.65, digits 0.6, space 0.4, other
        1; 10 or less shows whole), with the seconds and a 2-digit count where it has them"""
        s = (ROOT / 'plugin' / 'usb.sh').read_text()
        import re
        texts = {(k, t) for k, t in re.findall(r'show(?:_fail)? "([RD]) ([A-Z ${}:/()+a-z_-]+?)"', s)} | {('R', 'INSTALL OK'), ('R', 'REBOOTING')}

        def width(t):
            return sum(0.65 if c.isupper() else 0.6 if c.isdigit() else 0.4 if c == ' ' else 0.55 if c.islower() else 1 for c in t)
        self.assertIn(('R', 'COPY $k/$all'), texts)
        for k, t in texts:
            t = t.replace('$((n + same))', '14').replace('$same', '14').replace('$k/$all', '14/14').replace('${REBOOT_TXT:-REBOOTING}', 'REBOOTING')
            self.assertLessEqual(width(t + (' 99s' if k == 'R' else '')), 10.0, (k, t))


class UsbStep(unittest.TestCase):
    """hud.h usbStep on test_hud_6wb_path.py's fake cluster"""

    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v2102-')
        d = Path(cls.tmp.name)
        cls.show = d / 'show'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        h = h.replace(anchor, v1802.EXTRA + EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]')
        (d / 'h.cpp').write_text(h)
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s/rg"' % d,
                        '-DHUD_POS="%s/pos"' % d, '-DHUD_USB_SHOW="%s"' % cls.show, '-I', str(ROOT), '-I', str(ROOT / 'src'),
                        '-o', str(cls.exe), str(d / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def scenes(self, *cmds):
        if self.show.exists():
            self.show.unlink()
        r = subprocess.run([str(self.exe)], input='\n'.join(('clock 20000', 'car6', 'mark') + cmds) + '\n', capture_output=True,
                           text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout.splitlines()
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append([(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(cur)])
                cur = []
            else:
                cur.append(l)
        return parts, out

    @staticmethod
    def street(calls, inst):
        return [v1801.text_of(d) for i, f, d in calls if f == 0x210 and i == inst and d[1] == STREET]

    def test_progress_then_back(self):
        pos = 'pos ' + v1801.pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, out = self.scenes(pos, v1802.c17(0, 30), 'addr', 'usb', 'usbw R COPY 3/14', 'clock 21000', 'usb', 'clock 26000', 'usb',
                              'usbw D COPY OK 14', 'clock 26500', 'usb', 'clock 30000', 'usb', 'clock 37000', 'usb', 'clock 40000', 'usb')
        first = self.street(sc[0], 0)
        self.assertTrue(first and first[-1])  # the address
        self.assertEqual(sc[1], [])  # nothing yet: no progress line
        self.assertEqual(self.street(sc[2], 0), ['COPY 3/14 0s'])
        self.assertEqual(self.street(sc[2], 2), ['COPY 3/14 0s'])  # the HUD too
        self.assertEqual(self.street(sc[3], 0), ['COPY 3/14 5s'])
        self.assertEqual(self.street(sc[4], 0), ['COPY OK 14'])
        self.assertEqual(sc[5], [])  # still the done line, nothing again
        self.assertEqual(self.street(sc[6], 0), [first[-1]])  # 10 s later: the address back
        self.assertEqual(sc[7], [])

    def test_writes_meanwhile_kept(self):
        """what hud.h writes on the street line during the progress goes there afterwards, not over the progress"""
        pos = 'pos ' + v1801.pos_bytes('가나', '가나구', '가나다동', '가나로')
        sc, out = self.scenes('usbw R INSTALL', 'usb', pos, v1802.c17(0, 30), 'addr', 'usbw D INSTALL OK', 'usb',
                              'clock 31000', 'usb')
        self.assertEqual(self.street(sc[0], 0), ['INSTALL 0s'])
        self.assertTrue(all(t == 'INSTALL 0s' for t in self.street(sc[1], 0)), self.street(sc[1], 0))  # the address held back
        self.assertEqual(self.street(sc[2], 0), ['INSTALL OK'])
        back = self.street(sc[3], 0)
        self.assertEqual(len(back), 1)
        self.assertNotIn('INSTALL', back[0])
        self.assertTrue(back[0])

    def test_old_done_line_not_shown(self):
        sc, _ = self.scenes('usbw D COPY OK 14', 'usb', 'clock 21000', 'usb')
        self.assertEqual(sc, [[], []])

    def test_empty_panel_shown_and_hidden(self):
        sc, _ = self.scenes('usbw R REBOOTING', 'usb', 'usbx', 'clock 21000', 'usb')
        vis = [(d[1], d[2]) for i, f, d in sc[0] if i == 0 and f == 0x204]
        self.assertIn((0x17, 1), vis)
        self.assertEqual(self.street(sc[0], 0), ['REBOOTING 0s'])
        vis = [(d[1], d[2]) for i, f, d in sc[1] if i == 0 and f == 0x204]
        self.assertIn((0x17, 0), vis)
        self.assertEqual(self.street(sc[1], 0), [''])


class Arrow(unittest.TestCase):
    def test_generator(self):
        s = (ROOT / 'tools' / 'art' / 'compass_px.py').read_text()
        self.assertIn("('cluster arrow', 158, 158, lambda h: heading_arrow(158, h, 112))", s)
        self.assertIn("('HUD arrow', 72, 72, lambda h: heading_arrow(72, h, 46))", s)


if __name__ == '__main__':
    unittest.main()
