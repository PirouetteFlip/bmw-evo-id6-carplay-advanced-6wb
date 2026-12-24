#!/usr/bin/env python3
"""Checks that the menu's three halves agree: plugin/CarPlayMenu.xml (RHMI description), src/texts.py (text ids) and src/cpm.cpp
(handlers and models). Prints the menu tree and every problem; exit status 1 if there is one.

    python3 .claude/skills/hmi-menu/check_menu.py           # the full menu, plugin/CarPlayMenu.xml
    python3 .claude/skills/hmi-menu/check_menu.py --hud     # the HUD-only menu, plugin/CarPlayMenu-hud.xml (made by build.sh)

Checks: ids unique across actions, models, states and components; every component's action / model / textModel exists and has the
right kind (checkbox and radiobutton: raAction + raBoolModel; button: hmiAction to an existing hmiState, or raAction); every
textIdModel's textId is in texts.py; every raAction has a handler in cpm.cpp (g_options, kSens, kColours, kCars, kActRestart,
kActRestartCarPlay, kActCopy / kActUpdate / kActReboot, or the entry button's combined action) and every raBoolModel is set by cpm.cpp; every hmiState is reachable from the entry button."""
import ast
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main():
    problems = []
    hud = '--hud' in sys.argv[1:]
    apps = ET.parse(ROOT / 'plugin' / ('CarPlayMenu-hud.xml' if hud else 'CarPlayMenu.xml')).getroot().findall('pluginApp')
    actions, models, states, ids = {}, {}, {}, {}

    def note(kind, el):
        i = int(el.get('id'))
        if i in ids:
            problems.append('id %d used twice (%s and %s)' % (i, ids[i], kind))
        ids[i] = kind
        return i

    for app in apps:  # CPA_own v2.4: a second one, CarPlay Home, in the same number space
        for el in app.find('actions').iter():
            if el.tag in ('raAction', 'hmiAction', 'combinedAction'):
                actions[note(el.tag, el)] = el
        for el in app.find('models'):
            models[note(el.tag, el)] = el
        for st in app.find('hmiStates'):
            states[note('hmiState', st)] = st
            for c in st.find('components'):
                note('%s in state %s' % (c.tag, st.get('id')), c)
        note('entryButton', app.find('entryButton'))
    entries = [app.find('entryButton') for app in apps]

    src = (ROOT / 'src' / 'texts.py').read_text()
    texts = ast.literal_eval(re.search(r'TEXTS = (\{.*?\n\})', src, re.S).group(1))
    cpp = (ROOT / 'src' / 'cpm.cpp').read_text()
    opt = [(int(a), int(m), f) for f, a, m in re.findall(r'\{ "(\w+)", (\d+), (\d+), "[^"]*", (?:false|true)(?:, (?:false|true))? \}', cpp)]
    sens = [(int(a), int(m)) for a, m in re.findall(r'\{ (\d+), (\d+), \d+, "\w+"(?:, 0)? \}', cpp)]  # kSens, kColours
    cars = [(int(a), int(m)) for a, m in re.findall(r'\{ (\d+), (\d+), "\w+", "[^"]*" \}', cpp)]  # kCars (Car and HUD type)
    cars += [(int(a), int(m)) for a, m in re.findall(r'\{ (\d+), (\d+), "[^"]*" \}', cpp)]  # v1.9.16 kNightCols
    commands = {int(a) for a in re.findall(r'kActRestart(?:CarPlay)? = (\d+)', cpp)}  # v1.6: Restart to apply gone
    usb = re.search(r'kActCopy = (\d+), kModelCopy = (\d+), kActUpdate = (\d+), kModelUpdate = (\d+)', cpp)  # CPA_own v1.4
    if usb:
        commands |= {int(usb.group(1)), int(usb.group(3))}
    handled = {a for a, _, _ in opt} | {a for a, _ in sens} | {a for a, _ in cars} | commands
    set_models = {m for _, m, _ in opt} | {m for _, m in sens} | {m for _, m in cars}
    if usb:
        set_models |= {int(usb.group(2)), int(usb.group(4))}
    set_models |= {int(m) for m in re.findall(r'kModelRestartCarPlay = (\d+)', cpp)}  # CPA_own v1.5
    reboot = re.search(r'kActReboot = (\d+), kModelReboot = (\d+)', cpp)  # CPA_own v1.5.02: Restart head unit (usb.sh reboot)
    if reboot:
        handled.add(int(reboot.group(1)))
        set_models.add(int(reboot.group(2)))
    ver = re.search(r'kActVersion = (\d+), kModelVersion = (\d+)', cpp)  # CPA_own v1.6: Setup's version row
    if ver:
        handled.add(int(ver.group(1)))
        set_models.add(int(ver.group(2)))
    for a, m in re.findall(r'kActTest\d? = (\d+), kModelTest\d? = (\d+)', cpp):  # CPA_own v1.7.01: the owner's Tests rows
        handled.add(int(a))
        set_models.add(int(m))
    tst = re.search(r'kTestAct\[3\] = \{([\d, ]+)\}, kTestModel\[3\] = \{([\d, ]+)\}', cpp)  # CPA_own v1.5.01 test builds
    if tst:
        handled |= {int(x) for x in tst.group(1).split(',')}
        set_models |= {int(x) for x in tst.group(2).split(',')}

    def text_of(model_id):
        m = models.get(model_id)
        if m is None or m.tag != 'textIdModel':
            return None
        return texts.get(int(m.get('textId')))

    for mid, m in models.items():
        if m.tag == 'textIdModel' and int(m.get('textId')) not in texts:
            problems.append('textIdModel %d: textId %s not in texts.py' % (mid, m.get('textId')))
        if m.tag == 'raBoolModel' and mid not in set_models:
            problems.append('raBoolModel %d is never set by cpm.cpp (g_options / kSens / kColours / kCars)' % mid)

    combined = set()
    for aid, a in actions.items():
        if a.tag == 'combinedAction':
            combined |= {int(x.get('id')) for x in a.iter() if x is not a and x.get('id')}
    for aid, a in actions.items():
        if a.tag == 'raAction' and aid not in handled and aid not in combined:
            problems.append('raAction %d has no handler in cpm.cpp' % aid)
    for a, m, f in opt:
        if hud and a not in actions and m not in models:
            continue  # an option the HUD-only menu does not show
        if a not in actions or actions[a].tag != 'raAction':
            problems.append('cpm.cpp option %s: action %d is not an raAction in the XML' % (f, a))
        if m not in models or models[m].tag != 'raBoolModel':
            problems.append('cpm.cpp option %s: model %d is not an raBoolModel in the XML' % (f, m))

    reach, todo = set(), []
    for entry in entries:
        if int(entry.get('model')) not in models:
            problems.append('entryButton model %s missing' % entry.get('model'))
        ea = actions.get(int(entry.get('action')))
        if ea is not None:
            todo += [int(x.get('target')) for x in ea.iter() if x.tag == 'hmiAction']
    home = re.search(r'kActCpHome = (\d+), kModelCpHome = (\d+)', cpp)  # CPA_own v2.4: the CarPlay Home row's callback
    if home and (int(home.group(1)) not in actions or int(home.group(2)) not in models):
        problems.append('cpm.cpp kActCpHome / kModelCpHome not in the XML')

    tree = []
    previews = set()

    def walk(sid, depth):
        if sid in reach:
            return
        reach.add(sid)
        st = states.get(sid)
        if st is None:
            problems.append('hmiAction target %d is not an hmiState' % sid)
            return
        tree.append('%s[%d] %s' % ('  ' * depth, sid, text_of(int(st.get('textModel', -1))) or st.get('text')))
        for c in st.find('components'):
            # v1.9.09: separators, header labels (a textIdModel, no action) and each row's description (previewModel: an
            # raPreviewModel whose previewState is a page that only the HMI shows, on the right of the focused row)
            if c.tag == 'separator':
                tree.append('%s----' % ('  ' * (depth + 1)))
                continue
            if c.tag == 'label':
                if text_of(int(c.get('model', -1))) is None:
                    problems.append('state %d: label %s: model %s is not a textIdModel with a text' % (sid, c.get('id'), c.get('model')))
                tree.append('%s# %s' % ('  ' * (depth + 1), text_of(int(c.get('model', -1)))))
                continue
            pv = c.get('previewModel')
            if pv is not None:
                pm = models.get(int(pv))
                if pm is None or pm.tag != 'raPreviewModel' or int(pm.get('previewState', -1)) not in states:
                    problems.append('state %d: %s %s: previewModel %s is not an raPreviewModel of a page' % (sid, c.tag, c.get('id'), pv))
                else:
                    previews.add(int(pm.get('previewState')))
                    pst = states[int(pm.get('previewState'))]
                    for pc in pst.find('components'):
                        if pc.tag != 'label' or text_of(int(pc.get('model', -1))) is None:
                            problems.append('preview page %s: %s %s needs a label with a text' % (pst.get('id'), pc.tag, pc.get('id')))
            a, m, tm = actions.get(int(c.get('action', -1))), int(c.get('model', -1)), c.get('textModel')
            if a is None:
                problems.append('state %d: %s %s: action %s missing' % (sid, c.tag, c.get('id'), c.get('action')))
                continue
            if m not in models:
                problems.append('state %d: %s %s: model %d missing' % (sid, c.tag, c.get('id'), m))
            if c.tag in ('checkbox', 'radiobutton'):
                if a.tag != 'raAction' or models.get(m) is None or models[m].tag != 'raBoolModel':
                    problems.append('state %d: %s %s needs an raAction and an raBoolModel' % (sid, c.tag, c.get('id')))
                if tm is None or models.get(int(tm)) is None or models[int(tm)].tag != 'textIdModel':
                    problems.append('state %d: %s %s: textModel %s is not a textIdModel' % (sid, c.tag, c.get('id'), tm))
                label = text_of(int(tm)) if tm else None
                tree.append('%s%s %s  (action %d, model %d)' % ('  ' * (depth + 1), '[x]' if c.tag == 'checkbox' else '(o)', label,
                                                                int(c.get('action')), m))
            elif c.tag == 'button':
                label = text_of(m)
                if a.tag == 'hmiAction':
                    tree.append('%s> %s  (action %d -> state %s)' % ('  ' * (depth + 1), label, int(c.get('action')), a.get('target')))
                    walk(int(a.get('target')), depth + 2)
                else:
                    tree.append('%s* %s  (action %d)' % ('  ' * (depth + 1), label, int(c.get('action'))))
            else:
                problems.append('state %d: unknown component %s' % (sid, c.tag))

    for t in todo:
        walk(t, 0)
    for sid in states:
        if sid not in reach and sid not in previews:
            problems.append('hmiState %d is not reachable from the entry button' % sid)

    print('\n'.join(tree))
    used = sorted(ids)
    print('\nids in use: %s' % ', '.join(map(str, used)))
    print('free from %d up' % (used[-1] + 1))
    if problems:
        print('\nPROBLEMS:\n  ' + '\n  '.join(problems))
        sys.exit(1)
    print('\nOK: XML, texts.py and cpm.cpp agree')


if __name__ == '__main__':
    main()
