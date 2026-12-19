// Webcam tracking check in real headless Chrome with a face clip as the fake camera. Usage: [CLIP=face.mjpeg] node test/cam.mjs
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = process.env.RIG_OUT || path.join(root, 'test/shots'); fs.mkdirSync(out, { recursive: true });
const bin = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const prof = fs.mkdtempSync(path.join(os.homedir(), '.hermes/cache/scratch/pigeon-prof-'));
const clip = process.env.CLIP || os.homedir() + '/.hermes/cache/scratch/camtest/hs.mjpeg';
const chrome = spawn(bin, ['--headless=new', '--remote-debugging-port=9348', `--user-data-dir=${prof}`, '--no-first-run', '--window-size=1024,1024', '--allow-file-access-from-files',
  '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', `--use-file-for-fake-video-capture=${clip}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets; for (let i = 0; i < 50; i++) { try { targets = await (await fetch('http://127.0.0.1:9348/json')).json(); if (targets.find(t => t.type === 'page')) break; } catch {} await sleep(200); }
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map(), errors = [];
ws.onmessage = m => { const d = JSON.parse(m.data);
  if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); }
  if (d.method === 'Runtime.exceptionThrown') errors.push('EXC ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text));
  if (d.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(d.params.type)) errors.push(d.params.type + ' ' + d.params.args.map(a => a.value ?? a.description).join(' '));
  if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errors.push('LOG ' + d.params.entry.text); };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async e => (await send('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result?.result?.value;
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');


await send('Emulation.setDeviceMetricsOverride', { width: 1024, height: 1024, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `file://${root}/live.html?obs=1&bg=chroma&outfit=0` }); await sleep(2500);
await ev('document.getElementById("btnCam").click()');
for (let i = 0; i < 60; i++) { await sleep(500); if (await ev('state.camActive')) break; }
console.log('camActive', await ev('state.camActive'), 'toast', await ev('document.querySelector(".toast.err")?.textContent||null'));
await sleep(1500);
const rows = []; let lo = null, hi = null;
for (let i = 0; i < 90; i++) {
  await sleep(100);
  const r = JSON.parse(await ev('JSON.stringify([state.tYaw, state.tPitch, state.tRoll, camDebug.yaw, state.blinkL, state.mouthOpen, camDebug.frames, state.gazeX])')); rows.push(r);
  if (!lo || r[0] < lo[0]) { lo = r; const s = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(`${out}/cam_lo.png`, Buffer.from(s.result.data, 'base64')); }
  if (!hi || r[0] > hi[0]) { hi = r; const s = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(`${out}/cam_hi.png`, Buffer.from(s.result.data, 'base64')); }
}
const col = (k) => rows.map(r => r[k]), mm = (a) => [Math.min(...a).toFixed(2), Math.max(...a).toFixed(2)];
console.log('frames', rows.at(-1)[6], 'tYaw', mm(col(0)), 'tPitch', mm(col(1)), 'tRoll', mm(col(2)), 'rawYaw(rad)', mm(col(3)), 'blink', mm(col(4)), 'mouth', mm(col(5)), 'gazeX', mm(col(7)), 'err', await ev('camDebug.lastError||null'));
console.log('ERRORS', errors.filter(e => !/gl_context|xnnpack|W\d{4}|I\d{4}/.test(e)).map(e => e.slice(0, 160))); ws.close(); chrome.kill(); await sleep(800); fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 });
