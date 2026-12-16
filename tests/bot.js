// The balance instrument: a deliberately plain two-line player.
//
// It draws one extra line across the half of the map the seeded line does not
// cover, then follows growth by appending each new station to the nearest line
// tail (trying another line when a river crossing is refused). It takes the
// locomotive upgrade each week. It is a floor, not a ceiling: a person draws
// four lines and covers shapes, and beats it comfortably.
//
// Run through tests/frames.mjs --script tests/bot.js
// Optional global __targets: [n,n,n,n,n,n] to sweep a target set without
// touching index.html. Returns one row per trial.
(async () => {
  const lf = window.__lf, cv = document.getElementById('c');
  const sw = [...document.querySelectorAll('.swatch')];
  const ev = (t, p) => cv.dispatchEvent(new PointerEvent(t, { clientX: p.x, clientY: p.y, bubbles: true, pointerId: 1, isPrimary: true }));
  const drag = (a, b) => { ev('pointerdown', a); ev('pointermove', { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }); ev('pointermove', b); ev('pointerup', b); };
  const has = s => lf.lines.some(l => l.includes(s));

  const follow = () => {
    for (const s of lf.stations) {
      if (has(s)) continue;
      let bl = -1, bd = 1e9;
      lf.lines.forEach((l, i) => { if (l.length < 2) return; const e = l[l.length - 1], d = Math.hypot(s.x - e.x, s.y - e.y); if (d < bd) { bd = d; bl = i; } });
      if (bl < 0) {
        let nb = null, nd = 1e9;
        for (const q of lf.stations) { if (q === s) continue; const d = Math.hypot(s.x - q.x, s.y - q.y); if (d < nd) { nd = d; nb = q; } }
        const li = lf.lines.findIndex(l => l.length < 2);
        if (nb && li >= 0) { sw[li].click(); drag(s, nb); }
        continue;
      }
      sw[bl].click();
      const before = lf.lines[bl].length;
      drag(lf.lines[bl][lf.lines[bl].length - 1], s);
      if (lf.lines[bl].length === before) lf.lines.forEach((l, i) => { if (i === bl || l.length < 2) return; sw[i].click(); drag(l[l.length - 1], s); });
    }
    sw[0].click();
  };

  const openLine = () => {
    const free = lf.stations.filter(s => !has(s));
    if (free.length < 2) return;
    const li = lf.lines.findIndex(l => l.length < 2);
    if (li < 0) return;
    const chain = [free[0]], left = free.slice(1);
    while (left.length && chain.length < 4) {
      const last = chain[chain.length - 1];
      let nb = 0, nd = 1e9;
      left.forEach((s, k) => { const d = Math.hypot(s.x - last.x, s.y - last.y); if (d < nd) { nd = d; nb = k; } });
      chain.push(left.splice(nb, 1)[0]);
    }
    sw[li].click();
    for (let k = 1; k < chain.length; k++) drag(chain[k - 1], chain[k]);
    sw[0].click();
  };

  const targets = window.__targets || null;
  const TRIALS = window.__trials || 5;
  const CAP = window.__cap || 220;
  const out = [];
  for (let i = 0; i < 6; i++) {
    for (let trial = 0; trial < TRIALS; trial++) {
      if (targets) lf.levels[i].t = targets[i];
      lf.start(i);
      openLine();
      follow();
      let t = 0, seen = lf.stations.length;
      while (t < CAP) {
        if (lf.state.paused) document.querySelectorAll('[data-up]')[1].click();
        lf.step(0.04); t += 0.04;
        if (lf.stations.length !== seen) { seen = lf.stations.length; follow(); }
        if (lf.state.won || lf.state.ended) break;
      }
      out.push({ lvl: i, name: lf.state.name, goal: lf.state.goal, won: lf.state.won, t: +t.toFixed(1), moved: lf.state.moved });
    }
  }
  return out;
})()
