"""Build 08b_Card_Architecture-simplified_still_v6.html from v5 (client notes, Nov 30).

- Every line into / out of the classical processor ends on one of its pins ("feet").
- The detectors -> processor readout lane is dashed: solid lines are reserved for photonic
  waveguides (and component outlines); dashed lines are classical signals.
- The processor box itself doesn't move, so the 3D chip in SH_18 stays aligned.

usage: python card_08b_make_v6.py   (run from 04_assets/props)
Then screenshot at 2x (see 05_shots/SH_18/AGENTS.md, "Floor sketch texture").
"""
import json
import re

BS = chr(92)  # backslash; avoids shell/literal escaping surprises
SRC = '08b_Card_Architecture-simplified_still_v5.html'
DST = '08b_Card_Architecture-simplified_still_v6.html'

s = open(SRC, encoding='utf-8').read()
m = re.search(r'(<script type="__bundler/template"[^>]*>)(.*?)(</script>)', s, re.S)
raw = m.group(2)
lead = raw[:len(raw) - len(raw.lstrip())]
trail = raw[len(raw.rstrip()):]


def enc(t):
    return lead + json.dumps(t, ensure_ascii=False).replace('</', '<' + BS + 'u002F') + trail


t = json.loads(raw)
assert enc(t) == raw, "re-encoding v5 must reproduce it exactly"

REP = [
    ("    const CPU = { x: 1400, y: 330, w: 240, h: 240 };\n",
     "    const CPU = { x: 1400, y: 330, w: 240, h: 240 };\n"
     "    // v6: every line into / out of the processor lands on a pin (\"foot\"). Pins sit at 38 + i*27.3 px\n"
     "    // along each side, 2 px wide, 12 px long, 4 px off the box.\n"
     "    const PIN_O = (i) => 38 + i * 27.3 + 1;               // pin centre offset along a side\n"
     "    const LANE_Y = CPU.y + PIN_O(3);                     // readout lane -> left pin 3 (y 450.9)\n"
     "    const BUS_X = CPU.x + PIN_O(0);                      // control bus -> top / bottom pin 0 (x 1439)\n"
     "    const PIN_TOP = CPU.y - 16, PIN_BOT = CPU.y + CPU.h + 16, PIN_LEFT = CPU.x - 16;\n"),
    ("    // digital readout lane into the processor\n    seg(SP.x + SP.w, 462, CPU.x, 462, Math.min(aSP, aCPU));\n",
     "    // digital readout lane into the processor: dashed (solid = photonic waveguides), ends on a pin\n"
     "    seg(SP.x + SP.w, LANE_Y, PIN_LEFT, LANE_Y, Math.min(aSP, aCPU), true);\n"),
    ("    poly([[1412, CPU.y], [1412, BUS_Y], [132, BUS_Y], [132, G.y]], aBus, true);\n",
     "    poly([[BUS_X, PIN_TOP], [BUS_X, BUS_Y], [132, BUS_Y], [132, G.y]], aBus, true);\n"),
    ("    poly([[1412, CPU.y + CPU.h], [1412, RY], [R.x + R.w, RY]], aBus, true);\n",
     "    poly([[BUS_X, PIN_BOT], [BUS_X, RY], [R.x + R.w, RY]], aBus, true);\n"),
    ("    sig([[1412, CPU.y], [1412, BUS_Y], [132, BUS_Y], [132, G.y]], COUT0, COUT1);\n"
     "    sig([[1412, CPU.y], [1412, BUS_Y], [572, BUS_Y], [572, B.y]], COUT0, COUT1 - 0.15);\n"
     "    sig([[1412, CPU.y], [1412, BUS_Y], [912, BUS_Y], [912, SP.y]], COUT0, COUT1 - 0.3);\n"
     "    sig([[1412, CPU.y + CPU.h], [1412, RY], [R.x + R.w, RY]], COUT0, COUT1 - 0.3);\n",
     "    sig([[BUS_X, PIN_TOP], [BUS_X, BUS_Y], [132, BUS_Y], [132, G.y]], COUT0, COUT1);\n"
     "    sig([[BUS_X, PIN_TOP], [BUS_X, BUS_Y], [552, BUS_Y], [552, B.y]], COUT0, COUT1 - 0.15);\n"
     "    sig([[BUS_X, PIN_TOP], [BUS_X, BUS_Y], [912, BUS_Y], [912, SP.y]], COUT0, COUT1 - 0.3);\n"
     "    sig([[BUS_X, PIN_BOT], [BUS_X, RY], [R.x + R.w, RY]], COUT0, COUT1 - 0.3);\n"),
    # the bits and the READOUT label follow the lane up 11 px; the bits stop short of the pin
    ('left: 1206px; top: 428px; width: 182px;', 'left: 1206px; top: 417px; width: 170px;'),
    ("{ n: '', t: 'READOUT', css: 'left:1210px;top:478px;", "{ n: '', t: 'READOUT', css: 'left:1210px;top:467px;"),
    ("(still v5)", "(still v6)"),
    # the control bus now rises from pin 0 (x 1439), through the old label spot: move "05 CLASSICAL
    # PROCESSOR" so it sits 18 px right of its line, like 01/02/04 (lines 132/552/912 -> labels 150/570/930)
    ("css: 'left:1430px;top:' + hy", "css: 'left:1457px;top:' + hy"),
]
for a, b in REP:
    assert t.count(a) == 1, (t.count(a), a[:70])
    t = t.replace(a, b)

open(DST, 'w', encoding='utf-8', newline='').write(s[:m.start(2)] + enc(t) + s[m.end(2):])
print("wrote", DST)
