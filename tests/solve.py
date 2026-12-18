"""Solve every district with a bot that plays the real game, and fail if one stops being winnable.

This is a regression test on the LEVELS, not on the solver. The baseline in
solver-baseline.json records, per district, the strategy that won it, the time it took and
how many attempts it needed. A district that no longer wins inside its attempt budget, or
that wins but much slower than the baseline, is a level defect rather than a solver
defect - nothing else in this repo can detect an unwinnable district.

Usage: python3 tests/solve.py [--report]

The bot drives the page's own pointer handlers to lay lines, clicks the upgrade strip and
steps the engine's own simulation, so a result is the game's verdict rather than a model's.
"""
import json
import os
import sys
import threading
import functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solver-baseline.json")
PORT = 8977


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=ROOT)
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", PORT), handler).serve_forever, daemon=True).start()


# Three strategies, in the order they were found. Each is a way of choosing which stations a
# line joins; the engine decides everything else.
#
#   chain      - same-shape stations joined in pairs. Won nothing: a pair of stations carries
#                demand between them and nowhere else.
#   through    - one line run through EVERY station of a shape. Won five of six.
#   transfer   - two long lines crossing the shape groups, plus one per shape, so a passenger
#                can change lines at a shared stop. Won the sixth.
STRATEGIES = {
    "chain": """const pairs=[];
      for(const k in byShape){const g=byShape[k];for(let i=0;i+1<g.length;i+=2)pairs.push([g[i],g[i+1]])}
      return pairs.slice(0,3);""",
    "through": """const out=[];
      for(const k of Object.keys(byShape)){const g=byShape[k];if(g.length>=2)out.push(g)}
      return out.slice(0,4);""",
    "transfer": """const sorted=[...st].sort((a,b)=>a.x-b.x);
      const out=[sorted.slice(0,Math.ceil(sorted.length/2)),sorted.slice(Math.floor(sorted.length/2)-1)];
      for(const k of Object.keys(byShape)){const g=byShape[k];if(g.length>=2)out.push(g)}
      return out.slice(0,4);""",
}

SOLVER = """(lv, strategy, tries)=>{
  const STRAT=(st,byShape)=>{__STRAT__};
  const C=document.getElementById('c');
  const sw=()=>[...document.querySelectorAll('#tray button')];
  const mk=(t,x,y)=>new PointerEvent(t,{clientX:x,clientY:y,pointerId:1,bubbles:true,isPrimary:true,pointerType:'touch',buttons:t==='pointerup'?0:1});
  const lay=(a,b)=>{C.dispatchEvent(mk('pointerdown',a.x,a.y));
    for(let i=1;i<=4;i++){const f=i/4;C.dispatchEvent(mk('pointermove',a.x+(b.x-a.x)*f,a.y+(b.y-a.y)*f))}
    C.dispatchEvent(mk('pointerup',b.x,b.y))};
  const results=[];
  for(let t=0;t<tries;t++){
    __lf.start(lv);
    const st=__lf.stations.map(s=>({x:s.x,y:s.y,k:s.kind}));
    const byShape={};st.forEach(s=>{(byShape[s.k]=byShape[s.k]||[]).push(s)});
    const plans=(STRAT)(st,byShape);
    plans.forEach((g,li)=>{if(g.length<2)return;const b=sw()[li%4];if(b)b.click();
      for(let i=0;i+1<g.length;i++)lay(g[i],g[i+1])});
    let steps=0;
    for(let i=0;i<14400;i++){
      if(__lf.state.ended)break;
      if(document.getElementById('upgrade').classList.contains('show')){
        const order=['car','car','engine','hub','tunnel'];
        const b=document.querySelector('#upgrade button[data-up="'+order[Math.floor(i/600)%order.length]+'"]')
             || document.querySelector('#upgrade button[data-up]');
        if(b)b.click();}
      __lf.step(1/60);steps++;
    }
    results.push({won:__lf.state.won,moved:__lf.state.moved,secs:Math.round(steps/60*10)/10});
    if(__lf.state.won)break;
  }
  return results}"""


def main():
    report_only = "--report" in sys.argv
    base = json.load(open(BASELINE))
    serve()
    c = cdp.Chrome(width=390, height=844, dpr=2, mobile=True, port=PORT + 1, webgl=True)
    failures = []
    out = {}
    try:
        c.goto("http://127.0.0.1:%d/index.html" % PORT, wait=2.6)
        for d in base["districts"]:
            src = SOLVER.replace("__STRAT__", STRATEGIES[d["strategy"]])
            res = c.eval("(" + src + ")(" + str(d["level"]) + ",'" + d["strategy"] + "'," + str(d["max_attempts"]) + ")")
            wins = [r for r in res if r["won"]]
            best = min([r["secs"] for r in wins]) if wins else None
            out[d["name"]] = {"won": bool(wins), "attempts": len(res), "best": best,
                              "best_moved": max(r["moved"] for r in res), "target": d["target"]}
            if not wins:
                failures.append("%s: not won in %d attempts, best %d of %d"
                                % (d["name"], len(res), out[d["name"]]["best_moved"], d["target"]))
            elif best > d["baseline_secs"] * 1.25:
                failures.append("%s: won but at %.1f s against a baseline of %.1f s"
                                % (d["name"], best, d["baseline_secs"]))
            print(json.dumps({d["name"]: out[d["name"]]}))
    finally:
        c.close()
    print(json.dumps({"results": out, "failures": failures}, indent=1))
    if failures and not report_only:
        print("LEVEL DEFECT: " + "; ".join(failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
