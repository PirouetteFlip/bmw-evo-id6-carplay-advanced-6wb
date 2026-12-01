#!/usr/bin/env python3
"""Writes CarPlayMenu_ALL_Texts.zip (the plugin's text database, TextDBFile in CarPlayMenu.manifest): one <language>.txt per HMI
language, lines "id=text"; 100000 is the language name. The ids are the textId of the textIdModels in CarPlayMenu.xml. English in
every language. Run by build.sh."""
import sys, zipfile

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
    47: '> Tests',
    41: 'Tests',  # v1.5.01 test builds only (the release leaves the folder out)
    42: 'Show 6-8 lanes',  # v1.5.02 (v1.5.01: Arrow characters)
    43: 'Colors + clear',
    44: 'HUD lane band colours',  # v1.5.02 (v1.5.01: HUD lane band)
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
    38: 'Show the next turn',  # v1.5 (ghackt 1.5.4)
    39: 'Shorten long street names',  # v1.5
    40: 'Lanes in cluster lane row',  # v1.5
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
    6: 'Restart to apply',
}
LANGS = ['de', 'en-UK', 'en-US', 'es-ES', 'es-US', 'fr-CA', 'fr-FR', 'it', 'nl-NL', 'pt', 'ru']


def main(out):
    body = '100000=English\n' + ''.join('%d=%s\n' % (k, TEXTS[k]) for k in sorted(TEXTS))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for lang in LANGS:
            z.writestr(zipfile.ZipInfo('%s.txt' % lang, (2026, 11, 11, 0, 0, 0)), body.encode('utf-8'), zipfile.ZIP_DEFLATED)


if __name__ == '__main__':
    main(sys.argv[1])
