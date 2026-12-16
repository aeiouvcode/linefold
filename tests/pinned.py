#!/usr/bin/env python3
"""Capture a frozen frame and refuse to report on an empty board.

The freeze runs the real loop for 60 frames (t = 1.000 s, every station past its
birth pop) and then holds the timestamp constant, so dt is 0 and draw keeps
painting one state. Before that, a preload that stubs rAF before the first frame
leaves the canvas blank for the whole capture, and a pixel diff of two blank
canvases reads 0 even when the build is broken. So this tool counts ink first and
exits non-zero if the board is not there.

  python3 tests/pinned.py --w 412 --h 915 --out /tmp/f.png [--ref /tmp/g.png]

Prints the ink census and, with --ref, the diff split into header and board.
"""
import argparse, json, os, re, subprocess, sys
from PIL import Image
import numpy as np

LINE = np.array([225, 91, 73]); INK = np.array([44, 51, 49])

# The station floor is the one that discriminates, and the reason is not obvious.
# A capture whose timestamp never advances still draws the LINE at full size - 17,005
# line pixels at 412x915, more than a real board's 13,951 - while every station is
# still inside its birth pop at ten per cent scale, 371 station pixels against 7,385.
# A guard that counted only the line would wave that through: it is a picture of a
# board that is not the board. Across 320, 360, 412, 1024 and 1440 a real board never
# drops below 4,928 station pixels, and both broken captures sit at 371, so 1,500 is
# a floor with a three-fold margin that still catches the subtle case.
MIN_LINE_PX, MIN_STATION_PX = 3000, 1500

def capture(w, h, out, preload):
    r = subprocess.run(['node', 'tests/frames.mjs', '--w', str(w), '--h', str(h),
                        '--out', out, '--wait', '1600', '--preload', preload],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('capture failed: ' + (r.stdout + r.stderr)[-400:])
    return out

def census(path):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    board = a[200:]
    line = int((np.abs(board - LINE).sum(axis=2) < 40).sum())
    stations = int((np.abs(board - INK).sum(axis=2) < 90).sum())
    return a, line, stations

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--w', type=int, default=412); p.add_argument('--h', type=int, default=915)
    p.add_argument('--out', required=True); p.add_argument('--ref')
    p.add_argument('--preload', default='tests/frozen.js')
    a = p.parse_args()
    capture(a.w, a.h, a.out, a.preload)
    img, line, stations = census(a.out)
    print(f'ink census: {line} line-coloured px, {stations} station px  (floor {MIN_LINE_PX}/{MIN_STATION_PX})')
    if line < MIN_LINE_PX or stations < MIN_STATION_PX:
        sys.exit('REFUSED: the board is empty or nearly empty, so any diff of this frame '
                 'would be a claim about nothing. Check the preload froze the loop after it '
                 'had drawn, and that t was past the stations birth pop.')
    if a.ref:
        b = np.array(Image.open(a.ref).convert('RGB')).astype(int)
        m = np.abs(img - b).sum(axis=2) > 8
        rows = np.where(m.any(axis=1))[0]
        print(f'diff vs {os.path.basename(a.ref)}: total {int(m.sum())}, header {int(m[:200].sum())}, '
              f'board {int(m[200:].sum())}, rows {rows.min() if len(rows) else "-"}-{rows.max() if len(rows) else "-"}')

if __name__ == '__main__':
    main()
