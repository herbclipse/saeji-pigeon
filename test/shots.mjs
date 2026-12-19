// Pose sweep in the Playwright headless shell (no Chrome app). Usage: node test/shots.mjs
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = process.env.RIG_OUT || path.join(root, 'test/shots'); fs.mkdirSync(out, { recursive: true });
const dir = fs.readdirSync(os.homedir() + '/Library/Caches/ms-playwright').filter(d => d.startsWith('chromium_headless_shell-')).sort().pop();
const bin = `${os.homedir()}/Library/Caches/ms-playwright/${dir}/chrome-headless-shell-mac-arm64/chrome-headless-shell`;
const prof = fs.mkdtempSync(path.join(os.homedir(), '.hermes/cache/scratch/pigeon-prof-'));
const chrome = spawn(bin, ['--remote-debugging-port=9347', `--user-data-dir=${prof}`, '--use-mock-keychain', '--password-store=basic', '--window-size=1024,1024',
  '--allow-file-access-from-files', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets; for (let i = 0; i < 50; i++) { try { targets = await (await fetch('http://127.0.0.1:9347/json')).json(); if (targets.find(t => t.type === 'page')) break; } catch {} await sleep(200); }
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
await send('Page.navigate', { url: process.env.RIG_URL || (`file://${root}/index.html?obs=1&bg=chroma` + (process.argv[2] || '')) }); await sleep(1500);
console.log('READY', await ev('window.READY===true'));
if ((process.argv[2] || '').includes('mic=1')) { let mx = 0, mo = 0; for (let i = 0; i < 30; i++) { await sleep(100); mx = Math.max(mx, await ev('S.level')); mo = Math.max(mo, await ev('S.mouth')); } console.log('MIC on', await ev('S.micOn'), 'max level', mx, 'max mouth', mo); }
const P = { rest: '', yawL: 'S.tYaw=-1', yawR: 'S.tYaw=1', combo: 'S.tYaw=0.8;S.tPitch=1;S.tRoll=1', downTalk: 'S.tPitch=1;S.pinMouth=1;S.tYaw=-1', up: 'S.tPitch=-1;S.tRoll=-1;S.tYaw=-0.6', down: 'S.tPitch=1', halfL: 'S.tYaw=-0.5', halfR: 'S.tYaw=0.5', half: 'S.pinMouth=0.35', open: 'S.pinMouth=1',
  blinkMid: 'S.pinBlink=0.5', blink: 'S.pinBlink=1', happy: 'S.happy=true', happyTalk: 'S.happy=true;S.pinMouth=1;S.tYaw=0.7', hop: 'S.pinHop=-60', wave: 'WAVE' };
for (const [n, code] of Object.entries(P)) {
  await ev('S.pin=true;S.tYaw=S.tPitch=S.tRoll=0;S.pinMouth=0;S.pinBlink=0;S.pinHop=null;S.happy=false;S.wave=0;S.nextBlink=1e9;');
  if (code === 'WAVE') { await ev('S.wave=5'); await sleep(700); } else { await ev(code); await sleep(1100); }
  const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(r.result.data, 'base64'));
}
console.log('ERRORS', JSON.stringify(errors)); ws.close(); chrome.kill(); await sleep(800); fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 });
