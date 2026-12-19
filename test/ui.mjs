// UI checks: panel, keys, i18n, autosave, OBS URL, mic, webcam start, landing page. Usage: [RIG_BASE=url-or-file-dir] node test/ui.mjs
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'), out = process.env.RIG_OUT || path.join(root, 'test/shots'); fs.mkdirSync(out, { recursive: true });
const dir = fs.readdirSync(os.homedir() + '/Library/Caches/ms-playwright').filter(d => d.startsWith('chromium_headless_shell-')).sort().pop();
const bin = `${os.homedir()}/Library/Caches/ms-playwright/${dir}/chrome-headless-shell-mac-arm64/chrome-headless-shell`;
const prof = fs.mkdtempSync(path.join(os.homedir(), '.hermes/cache/scratch/pigeon-prof-'));
const chrome = spawn(bin, ['--remote-debugging-port=9348', `--user-data-dir=${prof}`, '--use-mock-keychain', '--password-store=basic', '--window-size=1024,1024',
  '--allow-file-access-from-files', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', 'about:blank'], { stdio: 'ignore' });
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

const base = process.env.RIG_BASE || `file://${root}`, live = process.env.RIG_LIVE || 'live.html';
const shot = async (n) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(r.result.data, 'base64')); };
const key = async (k, code) => { for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code: code || ('Key' + k.toUpperCase()), text: type === 'keyDown' ? k : undefined }); await sleep(120); };
const res = {};
await send('Emulation.setDeviceMetricsOverride', { width: 1400, height: 900, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `${base}/${live}?lang=ko` }); await sleep(2000);
res.ready = await ev('window.READY===true');
res.dlBtn = await ev('!!document.getElementById("dlBtn")');
await ev('state.pin=true'); await shot('ui_ko');
// keys
await key('2', 'Digit2'); await key('7', 'Digit7'); await key('e'); await key('0', 'Digit0'); await sleep(500);
res.keys = await ev('JSON.stringify([state.season,state.style,state.angry,state.outfit])');
await key('e'); await key('i'); res.sleep = await ev('state.sleep'); await key('i');
await key('a'); res.wave = await ev('state.wave>0'); await key(' ', 'Space'); res.hop = await ev('state.hopT>=0');
await key('h'); res.obsMode = await ev('document.body.classList.contains("obs-mode")'); await key('h');
// buttons
await ev('document.querySelector(\'[data-acc="cat"]\').click();document.getElementById("btnDesk").click();document.querySelector(\'#featherSwatches [data-color="#bce3ff"]\').click();document.querySelector(\'[data-bg="chroma"]\').click();document.getElementById("btnFlip").click();');
await ev('document.getElementById("zoomSlider").value=120;document.getElementById("zoomSlider").oninput({target:document.getElementById("zoomSlider")});document.getElementById("windSlider").value=80;document.getElementById("windSlider").oninput({target:document.getElementById("windSlider")});');
await ev('document.querySelector(\'[data-lang="en"]\').click()'); await sleep(300); res.en = await ev('document.querySelector("h1").textContent+" | "+document.getElementById("btnHappy").textContent');
await shot('ui_en');
await ev('document.querySelector(\'[data-lang="ja"]\').click()'); await sleep(200); res.ja = await ev('document.querySelector("h1").textContent');
await ev('document.getElementById("btnCopyUrl").click()'); await sleep(500); res.obsUrl = await ev('window.lastObsUrl||"(none: file://)"'); res.toast = await ev('document.querySelector(".toast")?.textContent.slice(0,40)');
// autosave -> reload
await sleep(1200); await send('Page.navigate', { url: `${base}/${live}` }); await sleep(2000);
res.saved = await ev('JSON.stringify([state.season,state.style,state.outfit,state.bgMode,state.featherColor,[...state.accessories],state.deskMode,state.flip,state.zoom,state.windStrength,state.lang])');
// mic (fake device = beep tone) + test talk
await ev('document.getElementById("btnMic").click()'); let mx = 0, mo = 0; for (let i = 0; i < 25; i++) { await sleep(100); mx = Math.max(mx, await ev('state.level')); mo = Math.max(mo, await ev('state.mouthOpen')); }
res.mic = { on: await ev('state.micActive'), level: mx, mouth: mo, devices: await ev('document.getElementById("micDevice").options.length'), meter: await ev('document.getElementById("micMeter").style.width') };
await ev('document.getElementById("btnMic").click()');
// webcam: start only (fake camera has no face); needs network for the model
await ev('document.getElementById("btnCam").click()'); for (let i = 0; i < 40; i++) { await sleep(500); if (await ev('state.camActive')) break; }
await sleep(1500); res.cam = { on: await ev('state.camActive'), err: await ev('camDebug.lastError||null'), toast: await ev('document.querySelector(".toast.err")?.textContent||null') };
await ev('document.getElementById("btnCam").click()');
// reset
await ev('document.getElementById("btnReset").click()'); await sleep(2500); res.afterReset = await ev('JSON.stringify([state.season,state.style,state.bgMode,[...state.accessories]])');
// landing + obs.html
await send('Page.navigate', { url: `${base}/${process.env.RIG_LANDING || 'index.html'}` }); await sleep(2500); await shot('landing');
res.landing = await ev('document.title+" | iframe="+!!document.querySelector("iframe")');
await send('Page.navigate', { url: `${base}/obs.html` }); await sleep(2500);
res.obs = await ev('JSON.stringify([location.pathname.split("/").pop(),location.search,window.READY===true,document.body.classList.contains("obs-mode"),state.bgMode,state.micActive])');
console.log(JSON.stringify(res, null, 1));
console.log('ERRORS', JSON.stringify(errors)); ws.close(); chrome.kill(); await sleep(800); fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 });
