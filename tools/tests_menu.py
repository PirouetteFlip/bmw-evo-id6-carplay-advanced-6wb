#!/usr/bin/env python3
"""v1.6: the owner's menu: plugin/CarPlayMenu.xml (or the HUD-only one) with the Tests folder added -> CarPlayMenu-tests.xml.

    python3 tools/tests_menu.py plugin/CarPlayMenu.xml plugin/CarPlayMenu-tests.xml

The installer puts it in place of CarPlayMenu.xml only where the owner's key matched (carplay-advanced.sh); every other car gets
the menu without it. Added: on the main page (state 20), before the version row, "> Tests" (hmiAction 211 -> state 212); state 212
"Tests" with its rows: v1.7.02 "Test: cluster lane row" (v1.7.03: "Test: cluster layers", v1.7.08: "Test: lane row")
(raAction 221, model 222, text model 223, component 224; v1.7.09: "Test: lane probe", the only row), v1.7.03 "Test: picture mask" (raAction 226, model 227, text model 228,
component 229; v1.6.06-v1.6.08: the bar tests), v1.7.04 "Test: lane alignment" (v1.7.05: "Test: lane cell") (raAction 216, model 217, text model 218,
component 219; v1.7.01-v1.7.03: "Test: HUD lane cell", the first row; 216 and 226 out in v1.7.09, their tests done). v1.7.10: three
rows again: 216 "Test: quick" (text 56), 221 "Test: HUD texts" (57, in place of Test: lane probe), 226 "Test: cluster lanes" (58).
v1.7.12: the one row 221 "Test: HUD text shift" (57); 216 and 226 out again. v1.7.13: 221 "Test: camera warning". v1.8.01: 221 "Test: street texts". v1.8.02: 221 "Test: v1.8.02". v1.9.06: 221 "Test: separators". v1.9.12: 440 "Test: bitmap" (model 441, text model 442 / text 69, component 443,
description 444-447 / text 102). v1.9.13: that row the HUD alone, 450 "Test: bitmap cluster" (451, 452 / 103, 453,
454-457 / 104). Texts 54, 55, 57
(src/texts.py). (The ids
180-195 / 201 of v1.5's test builds are not used again.)"""
import re
import sys


def main(src, dst):
    s = open(src).read()

    def put(before, new):
        nonlocal s
        i = re.search(before, s).start()
        ls = s.rfind('\n', 0, i) + 1
        ind = s[ls:i]
        assert not ind.strip(), before
        s = s[:ls] + ''.join(ind + l + '\n' for l in new) + s[ls:]

    assert not re.search(r'id="21[1-9]"|id="22[1-9]"|id="4[2-5]\d"', s)
    put(r'<raAction id="207" ?/>', ['<hmiAction id="211" target="212"/>', '<raAction id="221"/>', '<raAction id="226"/>',
                                    '<raAction id="216"/>', '<raAction id="440"/>', '<raAction id="450"/>'])
    # v1.9.09: each row's description (raPreviewModel -> a page with one label, as the main menu's rows), ids 420-431
    desc = [(224, 420, 98), (229, 424, 99), (219, 428, 100), (214, 432, 101), (443, 444, 102), (453, 454, 104)]  # component, first id, text id
    pv = []
    for comp, i, tid in desc:
        pv += ['<textIdModel id="%d" textId="%d"><synonyms/></textIdModel>' % (i + 2, tid),
               '<raPreviewModel id="%d" modelType="StatePreview" previewState="%d"/>' % (i + 3, i)]
    put(r'<raBoolModel id="209" ?/>', ['<textIdModel id="213" textId="55"><synonyms/></textIdModel>',
                                       '<textIdModel id="215" textId="54"><synonyms/></textIdModel>',
                                       '<raBoolModel id="222"/>', '<textIdModel id="223" textId="57"><synonyms/></textIdModel>',
                                       '<raBoolModel id="227"/>', '<textIdModel id="228" textId="67"><synonyms/></textIdModel>',
                                       '<raBoolModel id="217"/>', '<textIdModel id="218" textId="68"><synonyms/></textIdModel>',
                                       '<raBoolModel id="441"/>', '<textIdModel id="442" textId="69"><synonyms/></textIdModel>',
                                       '<raBoolModel id="451"/>', '<textIdModel id="452" textId="103"><synonyms/></textIdModel>'] + pv)
    put(r'<checkbox action="207"', ['<button action="211" id="214" model="215" previewModel="435" text=""/>'])
    i = s.index('<hmiState id="20"')
    e = s.index('</hmiState>', i) + len('</hmiState>')
    ls = s.rfind('\n', 0, i) + 1
    ind = s[ls:i]
    step = '  '
    st = ['<hmiState id="212" text="Tests" textModel="213">', step + '<components>',
          step * 2 + '<checkbox action="221" id="224" model="222" previewModel="423" text="" textModel="223"/>',
          step * 2 + '<checkbox action="226" id="229" model="227" previewModel="427" text="" textModel="228"/>',
          step * 2 + '<checkbox action="216" id="219" model="217" previewModel="431" text="" textModel="218"/>',
          step * 2 + '<checkbox action="440" id="443" model="441" previewModel="447" text="" textModel="442"/>',
          step * 2 + '<checkbox action="450" id="453" model="451" previewModel="457" text="" textModel="452"/>',
          step + '</components>', '</hmiState>']
    for comp, i, tid in desc:
        st += ['<hmiState id="%d" text="" textModel="%d">' % (i, i + 2), step + '<components>',
               step * 2 + '<label id="%d" model="%d" text=""><properties><property id="2" value="false"/><property id="9" value="560"/>'
               '<property id="10" value="620"/><property id="20" value="0"/><property id="21" value="0"/></properties></label>'
               % (i + 1, i + 2), step + '</components>', '</hmiState>']
    s = s[:e] + '\n' + '\n'.join(ind + l for l in st) + s[e:]
    s = s.replace(' -->', '\n      212   Tests (the owner\'s menu only, tools/tests_menu.py): Test: separators (v1.9.06), Test: type 0 vs 4, Force transmission type 4 (v1.9.09), Test: bitmap HUD (v1.9.12), Test: bitmap cluster (v1.9.13) -->', 1)
    open(dst, 'w').write(s)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
