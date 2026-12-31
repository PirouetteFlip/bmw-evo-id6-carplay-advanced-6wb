#!/usr/bin/env python3
"""Makes a CPA_own release in one go: version, build, tests, the CPA_own_vX.Y zip, the release notes, and (with --publish) the commit,
tag, push and GitHub release.

    python3 tools/release.py 1.5                      # build, test, out/release/CPA_own_v1.5.zip + v1.5-notes.md; nothing committed
    python3 tools/release.py 1.5 --upstream ~/up/nbtevo-carplay-advanced   # + plugin_original/ and the per-file diffs against upstream
    python3 tools/release.py 1.5 --publish            # then commit "CPA_own v1.5", tag v1.5, push, gh release create (asks first)

Before running it, write the version's section in CHANGELOG.md and CHANGELOG.en.md ("## v1.5 (YYYY-MM-DD)", the format of the
earlier ones): the release notes and VERSION.txt are taken from them, and the run stops if either is missing.

What it changes in the tree: VERSION (this build's version), the "personal build vX" log line in src/hud.h, README's "이 수정판 최신:
vX" / "this build vX" mentions, and plugin/ (rebuilt). The zip has the layout usb.sh ("Install update from USB") and INSTALL.md
expect: CPA_own_vX.Y/{plugin/, carplay-advanced.sh, VERSION.txt, INSTALL.md, LICENSE, NOTICE, 변경내용_*.diff[, plugin_original/]}.
"""
import argparse
import datetime
import os
import re
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / 'release'
TEXT_EXT = {'.h', '.c', '.cpp', '.py', '.sh', '.xml', '.manifest', '.json', '.md'}


def run(cmd, check=True, capture=False, **kw):
    print('  $ ' + (cmd if isinstance(cmd, str) else ' '.join(str(c) for c in cmd)), flush=True)
    r = subprocess.run(cmd, cwd=kw.pop('cwd', ROOT), shell=isinstance(cmd, str), text=True,
                       capture_output=capture, **kw)
    if check and r.returncode:
        if capture:
            sys.stdout.write((r.stdout or '')[-4000:] + (r.stderr or '')[-4000:])
        sys.exit('failed (exit %d): %s' % (r.returncode, cmd))
    return r


def step(title):
    print('\n== ' + title, flush=True)


def vkey(v):
    return tuple(int(x) for x in re.findall(r'\d+', v)[:3]) + (0,) * (3 - len(re.findall(r'\d+', v)[:3]))


def section(path, ver):
    """the '## vX ...' section of a changelog, without its heading; None if there is none"""
    text = path.read_text(encoding='utf-8')
    m = re.search(r'^## v%s\b[^\n]*\n(.*?)(?=^## |\Z)' % re.escape(ver), text, re.M | re.S)
    return m.group(1).strip() + '\n' if m else None


def previous_tag(ver):
    tags = run(['git', 'tag', '--list', 'v*'], capture=True).stdout.split()
    older = [t for t in tags if re.fullmatch(r'v\d+(\.\d+){1,2}', t) and vkey(t) < vkey(ver)]
    return max(older, key=vkey) if older else None


def set_version(ver, prev):
    (ROOT / 'VERSION').write_text(ver + '\n')
    hud = ROOT / 'src' / 'hud.h'
    t = hud.read_text(encoding='utf-8')
    t2, n = re.subn(r'"CarPlayMenu: HUD: personal build v\d+(\.\d+)*', '"CarPlayMenu: HUD: personal build v' + ver, t)
    if n != 1:
        sys.exit('src/hud.h: expected one "personal build vX" log line, found %d' % n)
    if t2 != t:
        hud.write_text(t2, encoding='utf-8')
    readme = ROOT / 'README.md'
    r = readme.read_text(encoding='utf-8')
    if prev:
        p = prev[1:]
        r2 = r.replace('이 수정판 최신: v%s**' % p, '이 수정판 최신: v%s**' % ver).replace('this build v%s against' % p, 'this build v%s against' % ver)
        if r2 != r:
            readme.write_text(r2, encoding='utf-8')
            print('  README: the latest version mentions now say v' + ver)
    print('  VERSION and src/hud.h now say v' + ver)


def build():
    sh = shutil.which('zsh') or shutil.which('bash')
    run([sh, 'build.sh'])
    od = shutil.which('llvm-objdump') or shutil.which('objdump')
    if od:
        libs = [str(ROOT / 'plugin' / n) for n in ('libCarPlayMenu.so', 'libcppinch.so')]
        r = run([od, '-T'] + libs, check=False, capture=True)
        bad = [l for l in r.stdout.splitlines() if 'UND' in l and 'aeabi' in l]
        if bad:
            sys.exit('imports of __aeabi helpers the car\'s libc lacks (AGENTS.md "Build and verify"):\n' + '\n'.join(bad))
        print('  no __aeabi imports')


def tests(which):
    if which == 'skip':
        print('  skipped (--tests skip)')
        return True
    cmd = [sys.executable, '-m', 'unittest']
    cmd += ['discover', '-s', 'tests'] if which == 'full' else which.split(',')
    r = run(cmd, check=False, capture=True)
    tail = r.stderr.strip().splitlines()[-3:]
    print('  ' + '\n  '.join(tail))
    if r.returncode:
        names = sorted(set(re.findall(r'^(?:FAIL|ERROR): (\S+ \([^)]*\))', r.stderr, re.M)))
        print('  failing:\n    ' + '\n    '.join(names[:40]))
        (OUT / 'tests.log').write_text(r.stderr)
        print('  full output: out/release/tests.log')
    return r.returncode == 0


def diff(a, b, label_a, label_b):
    r = subprocess.run(['diff', '-u', '--label', label_a, '--label', label_b, str(a), str(b)], capture_output=True, text=True)
    return r.stdout


def cksum(data):  # POSIX cksum's CRC
    c = 0
    n = len(data)
    tail = bytearray()
    while n:
        tail.append(n & 255)
        n >>= 8
    for b in data + bytes(tail):
        c = (c << 8) & 0xffffffff ^ CRC[c >> 24 ^ b]
    return c ^ 0xffffffff


def crc_table():
    t = []
    for i in range(256):
        c = i << 24
        for _ in range(8):
            c = (c << 1) & 0xffffffff ^ (0x04c11db7 if c & 0x80000000 else 0)
        t.append(c)
    return t


CRC = crc_table()


def package(ver, prev, upstream, ko):
    name = 'CPA_own_v' + ver
    dst = OUT / name
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    shutil.copytree(ROOT / 'plugin', dst / 'plugin')
    for src, to in (('carplay-advanced.sh', 'carplay-advanced.sh'), ('LICENSE', 'LICENSE'), ('NOTICE', 'NOTICE'),
                    ('docs/install/INSTALL.md', 'INSTALL.md')):
        shutil.copy2(ROOT / src, dst / to)
    base = re.search(r'^VERSION=(\S+)', (ROOT / 'carplay-advanced.sh').read_text(), re.M).group(1)
    sha = run(['git', 'rev-parse', '--short', 'HEAD'], capture=True).stdout.strip()
    # v3.0: every file the install needs, "<CRC> <bytes> <file>" as cksum writes them (usb.sh check_files)
    lines = ['%d %d %s' % (cksum(f.read_bytes()), f.stat().st_size, f.relative_to(dst)) for f in sorted((dst / 'plugin').iterdir()) if f.is_file()]
    f = dst / 'carplay-advanced.sh'
    lines.append('%d %d %s' % (cksum(f.read_bytes()), f.stat().st_size, f.name))
    (dst / 'plugin' / 'files.sum').write_text('\n'.join(lines) + '\n')
    head = ('CarPlay Advanced 개인용 수정판 (CPA_own) v%s\n기준: ghackt nbtevo-carplay-advanced %s\n만든 날: %s, 커밋 %s (그 뒤 고친 것 포함)\n'
            '설치: INSTALL.md / USB만으로: 메뉴 "Install update from USB" (v1.5 이상 설치된 차; v1.9.09부터는 성공하면 스스로 다시 시작, 그 전 버전은 체크 뒤 "Restart head unit")\n파일 확인 목록: plugin/files.sum\n\n' % (ver, base, datetime.date.today(), sha))
    (dst / 'VERSION.txt').write_text(head + ko, encoding='utf-8')
    if prev:
        paths = ['src', 'plugin/CarPlayMenu.xml', 'plugin/CarPlayMenu-hud.xml', 'plugin/boot.sh', 'plugin/restart.sh', 'plugin/usb.sh',
                 'build.sh', 'carplay-advanced.sh']
        d = run(['git', 'diff', prev, '--'] + paths, capture=True).stdout
        if d:
            (dst / ('변경내용_%s에서_v%s.diff' % (prev, ver))).write_text(d, encoding='utf-8')
    if upstream:
        up = Path(upstream).expanduser()
        if not (up / 'plugin').is_dir() or not (up / 'src').is_dir():
            sys.exit('--upstream: %s has no plugin/ and src/ (give the unpacked nbtevo-carplay-advanced folder)' % up)
        shutil.copytree(up / 'plugin', dst / 'plugin_original')
        for f in sorted((ROOT / 'src').iterdir()):
            o = up / 'src' / f.name
            if f.suffix in TEXT_EXT and o.is_file():
                d = diff(o, f, 'upstream/src/' + f.name, 'CPA_own/src/' + f.name)
                if d:
                    (dst / ('변경내용_%s.diff' % f.name)).write_text(d, encoding='utf-8')
    z = OUT / (name + '.zip')
    if z.exists():
        z.unlink()
    def folder(arc):
        i = zipfile.ZipInfo(arc + '/')
        i.external_attr = ((stat.S_IFDIR | 0o755) << 16) | 0x10
        return i

    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(folder(name), '')
        for p in sorted(dst.rglob('*')):
            arc = name + '/' + str(p.relative_to(dst))
            if p.is_dir():
                zf.writestr(folder(arc), '')
                continue
            info = zipfile.ZipInfo.from_file(p, arc)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if p.suffix == '.sh' else (p.stat().st_mode & 0o777) | 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            zf.writestr(info, p.read_bytes())
    n = sum(1 for p in dst.rglob('*') if p.is_file())
    print('  %s (%d files, %d KB)' % (z.relative_to(ROOT), n, z.stat().st_size // 1024))
    for need in ('plugin/libCarPlayMenu.so', 'plugin/libCarPlayMenu-hud.so', 'plugin/usb.sh', 'carplay-advanced.sh', 'VERSION.txt'):
        if not (dst / need).is_file():
            sys.exit('the package lacks ' + need)
    return z


def notes(ver, ko, en):
    n = OUT / ('v%s-notes.md' % ver)
    n.write_text(ko.rstrip() + '\n\n---\n\n**English**\n\n' + en.rstrip() + '\n', encoding='utf-8')
    print('  ' + str(n.relative_to(ROOT)))
    return n


def publish(ver, z, n, yes):
    step('Publish')
    print(run(['git', 'status', '--short'], capture=True).stdout or '  (nothing to commit)')
    if not yes:
        if not sys.stdin.isatty():
            sys.exit('not publishing: no terminal to ask (use --yes)')
        if input('Commit everything above as "CPA_own v%s", tag v%s, push and create the GitHub release? [y/N] ' % (ver, ver)).strip().lower() != 'y':
            sys.exit('not published; the zip and notes are in out/release')
    run(['git', 'add', '-A'])
    if run(['git', 'diff', '--cached', '--quiet'], check=False).returncode:
        run(['git', 'commit', '-q', '-m', 'CPA_own v' + ver])
    run(['git', 'tag', '-a', 'v' + ver, '-m', 'CPA_own v' + ver])
    run(['git', 'push', 'origin', 'HEAD', 'v' + ver])
    gh = shutil.which('gh')
    if gh and run([gh, 'auth', 'status'], check=False, capture=True).returncode == 0:
        run([gh, 'release', 'create', 'v' + ver, str(z), '--title', 'CPA_own v' + ver, '--notes-file', str(n), '--latest'])
    else:
        print('  gh is missing or not signed in: create the release on GitHub by hand (Releases > Draft a new release, tag v%s),\n'
              '  title "CPA_own v%s", the text of %s, and attach %s' % (ver, ver, n.relative_to(ROOT), z.relative_to(ROOT)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('version', help='e.g. 1.5 or 1.5.1 (no "v")')
    ap.add_argument('--upstream', help='unpacked upstream nbtevo-carplay-advanced folder: adds plugin_original/ and per-file diffs')
    ap.add_argument('--tests', default='full', help='full (default), skip, or test modules, e.g. tests.test_hud_v14,tests.test_usb')
    ap.add_argument('--allow-failures', action='store_true', help='package even if tests fail (they are listed)')
    ap.add_argument('--no-build', action='store_true', help='use plugin/ as it is')
    ap.add_argument('--publish', action='store_true', help='then commit, tag, push and create the GitHub release')
    ap.add_argument('--yes', action='store_true', help='with --publish: do not ask')
    a = ap.parse_args()
    ver = a.version.lstrip('v')
    if not re.fullmatch(r'\d+\.\d+(\.\d+)?', ver):
        sys.exit('version: like 1.5 or 1.5.1')
    OUT.mkdir(parents=True, exist_ok=True)
    tags = run(['git', 'tag', '--list', 'v' + ver], capture=True).stdout.split()
    if a.publish and tags:
        sys.exit('tag v%s exists already' % ver)

    step('Changelogs')
    ko, en = section(ROOT / 'CHANGELOG.md', ver), section(ROOT / 'CHANGELOG.en.md', ver)
    if not ko or not en:
        sys.exit('write "## v%s (%s)" first in %s (same format as the earlier versions)'
                 % (ver, datetime.date.today(), ' and '.join(f for f, s in (('CHANGELOG.md', ko), ('CHANGELOG.en.md', en)) if not s)))
    print('  v%s in CHANGELOG.md and CHANGELOG.en.md' % ver)
    prev = previous_tag(ver)
    print('  previous release: %s' % (prev or 'none'))

    step('Version')
    set_version(ver, prev)

    step('Build')
    if a.no_build:
        print('  skipped (--no-build)')
    else:
        build()

    step('Tests')
    ok = tests(a.tests)
    if not ok and not a.allow_failures:
        sys.exit('tests failed: fix them, or rerun with --allow-failures if they fail here only for a missing tool (e.g. ksh)')

    step('Package')
    z = package(ver, prev, a.upstream, ko)
    n = notes(ver, ko, en)

    if a.publish:
        if not ok:
            sys.exit('not publishing with failing tests')
        publish(ver, z, n, a.yes)
    else:
        print('\nDone. Not published: check %s, then rerun with --publish (or attach it to a GitHub release by hand).'
              % z.relative_to(ROOT))


if __name__ == '__main__':
    main()
