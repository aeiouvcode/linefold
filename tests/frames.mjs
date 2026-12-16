// Frame + metric harness: serves the repo, drives headless Chrome over CDP,
// emulates a phone viewport exactly (no 500px minimum window), measures paint
// timings and control geometry, and writes a screenshot.
//
//   node tests/frames.mjs --w 412 --h 915 --out /tmp/frames/a.png [--script play.js] [--wait 1200]
//
// --script runs a JS file inside the page after load (may return a promise).

import { createServer } from 'node:http';
import { readFile, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { extname, join, resolve } from 'node:path';

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, v, i, arr) => {
    if (v.startsWith('--')) acc.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
    return acc;
  }, [])
);

const W = +(args.w || 412), H = +(args.h || 915), DPR = +(args.dpr || 2);
const ROOT = resolve(args.root || new URL('..', import.meta.url).pathname);
const PORT = 8000 + Math.floor(Math.random() * 900);
const OUT = args.out || '/tmp/frames/frame.png';
const WAIT = +(args.wait || 1500);   // the tray's rise animation ends at ~1.26 s; measure at rest, not mid-animation
const PRELOAD = args.preload ? await readFile(args.preload, 'utf8') : null;
const MEDIA = args.media ? args.media.split(',') : null;   // e.g. prefers-reduced-motion:reduce

const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.png': 'image/png' };
const server = createServer(async (req, res) => {
  try {
    const p = join(ROOT, decodeURIComponent(req.url.split('?')[0]) === '/' ? 'index.html' : req.url.split('?')[0]);
    const body = await readFile(p);
    res.writeHead(200, { 'content-type': types[extname(p)] || 'application/octet-stream', 'cache-control': 'no-store' });
    res.end(body);
  } catch { res.writeHead(404); res.end('nope'); }
});
await new Promise((r) => server.listen(PORT, r));

const chrome = spawn('google-chrome', [
  '--headless=new', '--remote-debugging-port=0', '--no-sandbox', '--disable-gpu',
  '--hide-scrollbars', '--force-device-scale-factor=1', '--no-first-run',
  '--user-data-dir=/tmp/chrome-profile-' + PORT, '--disable-extensions',
  '--autoplay-policy=no-user-gesture-required', 'about:blank'
], { stdio: ['ignore', 'ignore', 'pipe'] });

const wsUrl = await new Promise((res, rej) => {
  let buf = '';
  const t = setTimeout(() => rej(new Error('chrome did not start: ' + buf)), 20000);
  chrome.stderr.on('data', (d) => {
    buf += d;
    const m = buf.match(/DevTools listening on (ws:\/\/\S+)/);
    if (m) { clearTimeout(t); res(m[1]); }
  });
});

const ws = new WebSocket(wsUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const pending = new Map();
const logs = [];
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result); }
  if (msg.method === 'Runtime.consoleAPICalled') logs.push(msg.params.type + ': ' + msg.params.args.map((a) => a.value ?? a.description).join(' '));
  if (msg.method === 'Runtime.exceptionThrown') logs.push('EXCEPTION: ' + (msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text));
};
const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
  const mid = ++id;
  pending.set(mid, { res, rej });
  ws.send(JSON.stringify({ id: mid, method, params, sessionId }));
});

const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
const s = (m, p) => send(m, p, sessionId);

await s('Page.enable');
await s('Runtime.enable');
await s('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: DPR, mobile: true, screenWidth: W, screenHeight: H });
await s('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
if (PRELOAD) await s('Page.addScriptToEvaluateOnNewDocument', { source: PRELOAD });
if (MEDIA) await s('Emulation.setEmulatedMedia', { features: MEDIA.map(f => ({ name: f.split(':')[0], value: f.split(':')[1] })) });

const t0 = Date.now();
await s('Page.navigate', { url: `http://127.0.0.1:${PORT}/index.html` });
await new Promise((r) => setTimeout(r, WAIT));

const script = args.script ? await readFile(args.script, 'utf8') : null;
if (script) {
  const out = await s('Runtime.evaluate', { expression: script, awaitPromise: true, returnByValue: true });
  if (out.exceptionDetails) console.log('SCRIPT ERROR:', JSON.stringify(out.exceptionDetails.exception?.description || out.exceptionDetails.text));
  if (out.result?.value !== undefined) console.log('SCRIPT RESULT:', JSON.stringify(out.result.value, null, 1));
}

const metrics = await s('Runtime.evaluate', {
  returnByValue: true,
  expression: `(() => {
    const nav = performance.getEntriesByType('navigation')[0] || {};
    const paint = performance.getEntriesByType('paint');
    const fcp = paint.find(p => p.name === 'first-contentful-paint');
    const ctl = [...document.querySelectorAll('button,[role=button],a,input,select')].map(el => {
      const r = el.getBoundingClientRect();
      return { tag: el.tagName.toLowerCase(), label: (el.getAttribute('aria-label') || el.textContent || '').trim().slice(0, 24),
               w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y) };
    }).filter(c => c.w > 0 && c.h > 0);
    return {
      bytes: nav.transferSize || 0,
      domBytes: new Blob([document.documentElement.outerHTML]).size,
      loadMs: Math.round(nav.loadEventEnd || 0),
      fcpMs: fcp ? Math.round(fcp.startTime) : null,
      overflowX: document.documentElement.scrollWidth > window.innerWidth,
      scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
      controls: ctl,
      controlsUnder44: ctl.filter(c => c.w < 44 || c.h < 44).length,
      smallest: ctl.length ? Math.min(...ctl.map(c => Math.min(c.w, c.h))) : null,
      text: document.body.innerText.replace(/\\s+/g, ' ').slice(0, 300)
    };
  })()`
});
console.log('METRICS:', JSON.stringify(metrics.result.value, null, 1));

const shot = await s('Page.captureScreenshot', { format: 'png' });
await writeFile(OUT, Buffer.from(shot.data, 'base64'));
console.log('FRAME:', OUT);
if (logs.length) console.log('LOGS:', logs.slice(0, 20).join('\n'));

chrome.kill('SIGKILL');
server.close();
process.exit(0);
