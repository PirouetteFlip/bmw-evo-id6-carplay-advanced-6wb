#!/usr/bin/env python3
"""Writes CarPlayMenu_ALL_Texts.zip (the plugin's text database, TextDBFile in CarPlayMenu.manifest): one <language>.txt per HMI
language, lines "id=text"; 100000 is the language name. The ids are the textId of the textIdModels in CarPlayMenu.xml. English in
every language. Run by build.sh."""
import sys, zipfile

from pathlib import Path as _P
_VER = (_P(globals().get('__file__', 'src/texts.py')).resolve().parent.parent / 'VERSION').read_text().strip()

TEXTS = {
    1: 'CarPlay Advanced Settings',
    # rows, in menu order (submenus indented)
    2: 'Full-screen CarPlay',
    5: 'CarPlay directions in HUD',
    46: '> Setup',  # v1.5.02: the folder buttons' own texts with a leading "> " (the pages' titles keep the plain ones)
    36: 'Setup',  # v1.5
    34: 'Copy logs to USB',  # v1.4
    35: 'Install update from USB',  # v1.4
    # 32: 'Restart CarPlay (Setup)': taken out in v1.5.03 (car 2026-12-01: no new CarPlay session after it; id kept unused)
    45: 'Restart head unit',  # v1.5.02 (usb.sh reboot, through mm-ipod)
    # 41-44, 47: the v1.5 test builds' Tests folder (left out of the release; ids kept unused)
    52: '> Debug logs',
    18: 'Debug logs',  # v1.3: was 'HUD effects' (only the two debug logs left since v1.1)
    19: 'Fill toward the turn',
    20: 'Blink near the turn',
    21: 'Effect colour',
    22: 'Orange',
    23: 'Grey',
    24: 'White',
    25: 'HUD debug log',
    33: 'CarPlay debug log',
    51: '> Car and HUD type',
    26: 'Car and HUD type',
    27: 'Automatic',
    28: 'BMW 6WA cluster',
    29: 'BMW 6WB cluster',
    30: 'BMW 6WB cluster + HUD',
    31: 'MINI',
    37: 'MINI + HUD',  # v1.5 (ghackt 1.5.3)
    63: 'BMW G series (Ethernet cluster)',  # v1.9.01 (switch kombi_g)
    # 38 'Show the next turn' (v1.5, ghackt 1.5.4) and 39 'Shorten long street names' (v1.5): out in v1.8.03 (ids kept unused)
    59: 'Time left before street name',  # v1.8.03, Setup
    60: 'Street name and drive time (off navi)',
    61: 'Compass (off navi)',
    62: 'Song title on change',
    64: 'Quick redraw on a new turn',  # v1.9.05, Setup
    65: 'Scroll long street names',  # v1.9.05, Setup
    # 40: 'Lanes in cluster lane row': v1.5 test builds only (the lane row taken out; id kept unused)
    48: '> iDrive control',
    9: 'iDrive control',
    3: 'Enable knob tilts',
    49: '> Touchpad',
    10: 'Touchpad',
    4: 'Enable touchpad',
    11: 'Tap touchpad as click',
    50: '> Touchpad sensitivity',
    12: 'Touchpad sensitivity',
    13: 'Low',
    14: 'Medium',
    15: 'High',
    7: 'Two fingers tap to back',
    16: 'Enable rotation as zoom',
    # 54-57: the Tests folder (v1.6-v1.6.04: '> Tests', 'Tests', the pixel pattern, the distance bar; out in v1.6.05; v1.6.06-v1.6.08:
    # '> Tests', 'Tests', the bar scale / bar range test; out in v1.6.09; v1.7.01: the HUD lane cell test; v1.7.04: lane alignment; v1.7.05: lane cell)
    54: '> Tests',  # v1.7.01: the owner's Tests folder again (tools/tests_menu.py)
    55: 'Tests',
    # 56 (Test: lane cell, v1.7.01-v1.7.08) and 58 (Test: picture mask, v1.7.03-v1.7.08): out in v1.7.09, their tests done; back in
    # v1.7.10 for the new tests
    # 56 (Test: quick) and 58 (Test: cluster lanes): v1.7.10-v1.7.11, out in v1.7.12, their tests done
    57: 'Test: v1.8.02 (3 min)',  # v1.8.02 (v1.8.01: Test: street texts) (v1.7.13: Test: camera warning; v1.7.12: Test: HUD text shift; v1.7.10-11: Test: HUD texts; v1.7.09: Test: lane probe)
    53: 'Version: CPA_own',  # v1.6: the main page's last row (action 207, model 209 / 210); the version is added from VERSION below
}
TEXTS[53] += ' v' + _VER
LANGS = ['de', 'en-UK', 'en-US', 'es-ES', 'es-US', 'fr-CA', 'fr-FR', 'it', 'nl-NL', 'pt', 'ru']


def main(out):
    body = '100000=English\n' + ''.join('%d=%s\n' % (k, TEXTS[k]) for k in sorted(TEXTS))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for lang in LANGS:
            z.writestr(zipfile.ZipInfo('%s.txt' % lang, (2026, 11, 11, 0, 0, 0)), body.encode('utf-8'), zipfile.ZIP_DEFLATED)


if __name__ == '__main__':
    main(sys.argv[1])
