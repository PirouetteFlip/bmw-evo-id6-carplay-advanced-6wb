"""v1.6: libcpdiag.so (src/cpdiag.c), the owner check, built for this computer (CPREBOOT_HOST) against a fake HSFZ server: the VIN,
the owner key (key + VIN, key alone when the VIN cannot be read, a wrong key, a short secret, another car, no key), and that the one
question ever sent is ReadDataByIdentifier 0xF190 to the head unit."""
import hashlib, os, socket, struct, subprocess, tempfile, threading, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIN = 'WBATEST0000000001'
SECRET = 'ab' * 32


def frame(ctl, payload):
    return struct.pack('>IH', len(payload), ctl) + payload


class Fake(threading.Thread):
    """answer(target, uds) -> list of UDS answers from that target"""
    def __init__(self, answer):
        super().__init__(daemon=True)
        self.answer, self.requests = answer, []
        self.srv = socket.socket()
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(('127.0.0.1', 0))
        self.srv.listen(4)
        self.port = self.srv.getsockname()[1]
        self.start()

    def run(self):
        self.srv.settimeout(20)
        try:
            while True:
                c, _ = self.srv.accept()
                c.settimeout(20)
                try:
                    while True:
                        h = self.recvn(c, 6)
                        if not h:
                            break
                        n, ctl = struct.unpack('>IH', h)
                        p = self.recvn(c, n)
                        tgt, uds = p[1], p[2:]
                        self.requests.append((tgt, uds))
                        c.sendall(frame(2, p[:2] + uds[:4]))
                        for a in self.answer(tgt, uds):
                            c.sendall(frame(1, bytes([tgt, 0xF4]) + a))
                except OSError:
                    pass
                c.close()
        except OSError:
            pass

    @staticmethod
    def recvn(c, n):
        b = b''
        while len(b) < n:
            x = c.recv(n - len(b))
            if not x:
                return b''
            b += x
        return b


def vin_answer(vin=VIN):
    def ans(tgt, u):
        if u == b'\x22\xf1\x90':
            return [b'\x62\xf1\x90' + vin.encode()] if vin else [b'\x7f\x22\x31']
        return [b'\x7f' + u[:1] + b'\x31']
    return ans


class CpDiag(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = Path(cls.tmp.name)
        h = hashlib.sha256(SECRET.encode()).digest()
        (t / 'hash.inc').write_text(','.join(f'0x{b:02x}' for b in h) + ',\n')
        (t / 'main.c').write_text('int main(void) { return 0; }\n')
        cls.exe = t / 'cpdiag'
        subprocess.run(['cc', '-DCPREBOOT_HOST', f'-DCPDIAG_HASH_FILE="{t / "hash.inc"}"', '-o', str(cls.exe),
                        str(ROOT / 'src' / 'cpdiag.c'), str(t / 'main.c'), '-ldl'], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_diag(self, act, port, **env):
        e = dict(os.environ, CPDIAG_ACT=act, CPREBOOT_HSFZ_PORT=str(port), **env)
        r = subprocess.run([str(self.exe)], env=e, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stderr

    def key(self, secret=SECRET, vin=VIN, name='k'):
        p = Path(self.tmp.name, name)
        p.write_text(f'CPA_OWNER 1\nsecret {secret}\nvin {vin}\n')
        return str(p)

    def test_vin(self):
        s = Fake(vin_answer())
        st, err = self.run_diag('vin', s.port)
        self.assertEqual(st, 0)
        self.assertIn('vin ' + VIN, err)
        self.assertEqual(set(s.requests), {(0x63, b'\x22\xf1\x90')})              # only the VIN question, only to the head unit

    def test_owner_key_and_vin(self):
        s = Fake(vin_answer())
        st, err = self.run_diag('owner', s.port, CPDIAG_KEY=self.key())
        self.assertEqual(st, 0, err)
        self.assertIn("the owner's key, and this car's VIN", err)
        self.assertEqual(set(s.requests), {(0x63, b'\x22\xf1\x90')})

    def test_owner_other_car(self):
        s = Fake(vin_answer('WBATEST0000000002'))
        st, err = self.run_diag('owner', s.port, CPDIAG_KEY=self.key())
        self.assertEqual(st, 1)
        self.assertIn('another car', err)

    def test_owner_vin_unreadable(self):
        s = Fake(vin_answer(None))
        st, err = self.run_diag('owner', s.port, CPDIAG_KEY=self.key())
        self.assertEqual(st, 2)
        self.assertIn('allowed on the key alone', err)

    def test_wrong_keys(self):
        s = Fake(vin_answer())
        for k, why in ((self.key(secret='cd' * 32, name='k1'), 'not the owner'), ('/nonexistent', 'no owner key'),
                       (self.key(secret='ab' * 31, name='k2'), 'no owner key')):
            st, err = self.run_diag('owner', s.port, CPDIAG_KEY=k)
            self.assertEqual(st, 1)
            self.assertIn(why, err)


if __name__ == '__main__':
    unittest.main()
