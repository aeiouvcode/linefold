import sys, math

# viewports to check
VPS = [(320, 640), (360, 800), (412, 915), (1440, 900)]
LEVELS = [
    ("Old Town", (.50, .04, 0), [(.17,.29,0),(.52,.27,1),(.83,.35,2),(.20,.70,1),(.50,.66,2),(.82,.74,0)], 3),
    ("The Docks", (.58, .05, .6), [(.14,.26,0),(.44,.31,2),(.76,.24,1),(.30,.43,2),(.18,.72,1),(.52,.69,0),(.84,.76,2)], 3),
    ("Low Quarter", (.44, .03, .2), [(.16,.27,0),(.50,.25,1),(.84,.30,2),(.34,.34,3),(.22,.62,3),(.50,.58,0),(.78,.64,1),(.50,.80,2)], 4),
    ("Union", (.50, .055, .4), [(.30,.28,1),(.55,.26,0),(.80,.30,2),(.24,.38,3),(.34,.66,2),(.58,.64,1),(.80,.72,0),(.24,.74,3)], 4),
    ("The Heights", (.50, .07, .8), [(.18,.28,2),(.50,.26,0),(.82,.32,1),(.22,.36,3),(.20,.70,0),(.48,.66,2),(.78,.76,1),(.34,.80,3)], 4),
    ("The Loop", (.50, .045, .3), [(.32,.28,0),(.52,.26,1),(.70,.31,2),(.24,.37,3),(.28,.66,1),(.50,.63,2),(.72,.68,3),(.48,.80,0)], 4),
]

def rivery(px, W, H, c, a, ph):
    return H * (c + a * math.sin(px / W * math.pi * 2 + ph))

bad = 0
for name, (c, a, ph), st, nsh in LEVELS:
    print(f"\n== {name}  shapes={nsh}  river c={c} a={a}")
    for (W, H) in VPS:
        R = max(10, min(15, min(W, H) * .03))
        RW = max(30, min(46, W * .085))
        BW = min(W, H * 1.3)
        BX = (W - BW) / 2
        clear = RW / 2 + R * 1.9
        pts = [(BX + BW * x, H * y, sh) for (x, y, sh) in st]
        # shape coverage per bank
        top = {sh for (x, y, sh) in pts if y < H * .5}
        bot = {sh for (x, y, sh) in pts if y >= H * .5}
        need = set(range(nsh))
        msgs = []
        if top != need: msgs.append(f"top shapes {sorted(top)}")
        if bot != need: msgs.append(f"bottom shapes {sorted(bot)}")
        for i, (x, y, sh) in enumerate(pts):
            if y < 140 + R: msgs.append(f"s{i} too high y={y:.0f}")
            if y > H - 118 - R: msgs.append(f"s{i} too low y={y:.0f}")
            if x < 14 + R or x > W - 14 - R: msgs.append(f"s{i} off edge x={x:.0f}")
            gap = abs(y - rivery(x, W, H, c, a, ph))
            if gap < clear: msgs.append(f"s{i} in river gap={gap:.0f}<{clear:.0f}")
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                if d < R * 3.4: msgs.append(f"s{i}-s{j} close {d:.0f}")
        print(f"  {W}x{H}: " + ("OK" if not msgs else "; ".join(msgs)))
        if msgs: bad += 1
print("\nissues:", bad)
