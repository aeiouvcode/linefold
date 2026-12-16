#!/usr/bin/env python3
"""Run the whole linefold gate in one command and print one line per check.

Every check here is one that has caught a real fault at least once: the suite
including the tap and undo cases, the three widths nobody had looked at, the
equivalence between drag and the tap and keyboard routes, the undo gate, and the
byte count. A check that has never failed is not in this file.

  python3 tests/gate.py
"""
import json, os, subprocess, sys
from PIL import Image
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR = '/tmp/gate-frames'
os.makedirs(FR, exist_ok=True)
results = []
SKIP = set((sys.argv[sys.argv.index('--skip') + 1] if '--skip' in sys.argv else '').split(','))

def run(script, w, h, name, preload=None):
    out = f'{FR}/{name}.out'
    cmd = ['node', 'tests/frames.mjs', '--w', str(w), '--h', str(h), '--out', f'{FR}/{name}.png', '--wait', '1500']
    if preload: cmd += ['--preload', preload]
    if script: cmd += ['--script', script]
    with open(out, 'w') as f:
        subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    t = open(out).read(); i = t.find('SCRIPT RESULT:'); j = t.find('METRICS:')
    if i < 0 or j < i:
        return None, t
    return json.loads(t[i + 14:j].strip()), t

def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))

# 1. the suite
r = subprocess.run(['node', 'tests/smoke.cjs'], cwd=ROOT, capture_output=True, text=True)
check('suite', r.returncode == 0 and 'PASS' in r.stdout, (r.stdout or r.stderr).strip().splitlines()[-1][:90])

# 2. widths: sheet complete, nothing hidden, no overflow, 44 px floor
for w, h in [(844, 390), (320, 568), (390, 844), (412, 915), (1440, 900)]:
    d, raw = run('/tmp/gate2.js', w, h, f'sheet{w}x{h}')
    if d is None: check(f'{w}x{h} sheet', False, 'capture failed'); continue
    ok = d['rows'] == 7 and d['hiddenBehindBack'] == 0 and d['offscreen'] == 0 and d['backVisible'] and d['lastRowReachable']
    check(f'{w}x{h} sheet', ok, f"rows={d['rows']} hidden={d['hiddenBehindBack']} off={d['offscreen']}")

# 3. undo (only on branches that have it)
if 'undo' in SKIP:
    pass
elif True:
  d, raw = run('/tmp/undo.js', 412, 915, 'undo')
  if d is None: check('undo', False, 'capture failed')
  else:
    check('undo restores', d['editThenUndo']['restored'] and d['editThenUndo']['hiddenAfterUndo'], json.dumps(d['editThenUndo'])[:70])
    check('undo refunds a tunnel', d['tunnelRefund']['refunded'] and d['tunnelRefund']['linesRestored'], json.dumps(d['tunnelRefund'])[:70])
    check('undo reopens a stop', d['stopUndo']['reopened'] and d['stopUndo']['queueRestored'], d['stopUndo'].get('label', ''))
    check('undo gone when the run ends', not d['afterEnding']['controlShown'], 'won' if d['afterEnding']['won'] else 'lost')
    check('undo does not shift the counter', d['counterShift']['same'], f"x={d['counterShift']['present']}")
    check('undo is a 44 px button', d['reachable']['h'] >= 44 and d['reachable']['insideViewport'], f"{d['reachable']['w']}x{d['reachable']['h']}")

# 4. equivalence: tap and keyboard against drag, and the deliberate no-op
d, raw = run('/tmp/equiv7.js', 412, 915, 'equiv', preload='/tmp/det.js')
if d is None: check('equivalence', False, 'capture failed')
else:
    check('tap creates like a drag', d['createTapEqualsDrag'])
    check('tap extends like a drag', d['extendTapEqualsDrag'])
    check('keyboard extends like a drag', d['extendKeyboardEqualsDrag'])
    check('tap pair on joined stops is a no-op', d['tapOnJoinedPair']['unchanged'])

# 4b. the train must not be painted in its line's own colour. The critic found it
#     "invisible against its own line, which no gate in that repo tests" - so this
#     renders a line with a train on it and requires the train's box to contain
#     cream body pixels and dark outline pixels, not mostly line colour.
d, raw = run('/tmp/trainprobe.js', 412, 915, 'train', preload='/tmp/det.js')
if d is None or not d.get('trains'):
    check('train is visible on its line', False, 'no train to measure')
else:
    im = np.array(Image.open(f'{FR}/train.png').convert('RGB')).astype(int)
    h, w = im.shape[:2]
    k = w / 412.0                                  # the capture is at device pixel ratio, the probe reports CSS px
    cx, cy = int(d['x'] * k), int(d['y'] * k)
    r = int(12 * k)
    box = im[max(0, cy - r):min(h, cy + r), max(0, cx - int(20 * k)):min(w, cx + int(20 * k))].reshape(-1, 3)
    line = np.array([0xd6, 0x51, 0x3f])          # line 1's colour
    cream = np.array([0xfb, 0xf9, 0xf2])
    dark = np.array([0x2c, 0x33, 0x31])
    near = lambda ref: (np.abs(box - ref).max(axis=1) < 26)
    f_line, f_cream, f_dark = near(line).mean(), near(cream).mean(), near(dark).mean()
    ok = f_cream >= 0.10 and f_dark >= 0.05 and f_line <= 0.60
    check('train is visible on its line', ok, f'cream {f_cream:.2f} dark {f_dark:.2f} line {f_line:.2f} in a 40x24 box')

# 5. the opening frame has stations on it, and the bytes
d, raw = run('/tmp/state.js', 412, 915, 'opening', preload='/tmp/t0.js')
a = np.array(Image.open(f'{FR}/opening.png').convert('RGB')).astype(int)[200:]
ink = int((np.abs(a - np.array([44, 51, 49])).sum(axis=2) < 90).sum())
check('opening frame has stations', ink > 1500, f'{ink} station px at t=0')

raw_b = os.path.getsize(os.path.join(ROOT, 'index.html'))
gz_b = len(subprocess.run(['gzip', '-c', 'index.html'], cwd=ROOT, capture_output=True).stdout)
print(f'bytes: {raw_b} raw / {gz_b} gzipped\n')
for name, ok, detail in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {name:34s} {detail}")
bad = [n for n, ok, _ in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} checks pass")
sys.exit(1 if bad else 0)
