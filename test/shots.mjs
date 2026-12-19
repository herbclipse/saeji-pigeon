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
await send('Page.navigate', { url: process.env.RIG_URL || (`file://${root}/live.html?obs=1&bg=chroma` + (process.argv[2] || '')) }); await sleep(1500);
console.log('READY', await ev('window.READY===true'));
if ((process.argv[2] || '').includes('mic=1')) { let mx = 0, mo = 0; for (let i = 0; i < 30; i++) { await sleep(100); mx = Math.max(mx, await ev('state.level')); mo = Math.max(mo, await ev('state.mouthOpen')); } console.log('MIC on', await ev('state.micActive'), 'max level', mx, 'max mouth', mo); }
const RESET = `state.pin=true;state.tYaw=state.tPitch=state.tRoll=0;state.pinMouth=0;state.pinBlink=0;state.pinHop=null;state.wave=0;state.nextBlinkAt=1e12;state.mouthWide=0;
  for (const k of ['winkL','winkR','happy','angry','cry','heart','shock','sleep']) state[k]=false;
  state.accessories.clear();state.deskMode=false;state.outfit=false;state.featherColor='original';state.eyeColor='original';setBgMode('chroma');`;
const P = { rest: '', yawL: 'state.tYaw=-1', yawR: 'state.tYaw=1', combo: 'state.tYaw=0.8;state.tPitch=1;state.tRoll=6', downTalk: 'state.tPitch=1;state.pinMouth=1;state.tYaw=-1', up: 'state.tPitch=-1;state.tRoll=-6;state.tYaw=-0.6',
  half: 'state.pinMouth=0.35', open: 'state.pinMouth=1', openWide: 'state.pinMouth=1;state.mouthWide=1', blink: 'state.pinBlink=1', winkL: 'state.winkL=true', winkR: 'state.winkR=true;state.tYaw=0.6',
  happy: 'state.happy=true', angry: 'state.angry=true', cry: 'state.cry=true', shock: 'state.shock=true', heart: 'state.heart=true', sleep: 'state.sleep=true',
  angryL: 'state.angry=true;state.tYaw=-1', cryR: 'state.cry=true;state.tYaw=1', hop: 'state.pinHop=-60', wave: 'WAVE',
  spring: 'state.outfit=true;setSeason("spring");setBgMode("season")', summer: 'state.outfit=true;setSeason("summer");setBgMode("season");state.tYaw=-0.8', autumn: 'state.outfit=true;setSeason("autumn");setBgMode("season");state.tYaw=0.8', winter: 'state.outfit=true;setSeason("winter");setBgMode("season")',
  white: 'setStyle("white")', sparrow: 'setStyle("sparrow");state.tYaw=-0.7', crow: 'setStyle("crow");state.tYaw=0.7',
  props: 'for (const a of ["cat","glasses","ribbon","mic"]) state.accessories.add(a);state.deskMode=true', propsL: 'for (const a of ["cat","glasses","ribbon"]) state.accessories.add(a);state.tYaw=-1', propsR: 'for (const a of ["cat","glasses","ribbon"]) state.accessories.add(a);state.tYaw=1;state.tPitch=0.6',
  tint: 'setStyle("white");state.featherColor="#bce3ff";state.eyeColor="#e04f6d";', transparent: 'setBgMode("transparent")' };
for (const [n, code] of Object.entries(P)) {
  await ev(RESET + 'setStyle("base").then(()=>refreshTints());'); await sleep(150);
  if (code === 'WAVE') { await ev('state.wave=5'); await sleep(700); } else { await ev(code + ';refreshTints();'); await sleep(250); await ev('refreshTints()'); await sleep(900); }
  const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(r.result.data, 'base64'));
}
await ev(RESET + 'setStyle("base")');
console.log('ERRORS', JSON.stringify(errors)); ws.close(); chrome.kill(); await sleep(800); fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 });
