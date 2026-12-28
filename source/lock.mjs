// Locks the private part of the site with a password: my 3D body, its four presentations and the files they are built from.
// The pages are encrypted (AES-GCM, with a key made from the password by PBKDF2) and open in the browser only with the password.
// The password is never saved. This computer keeps the key made from it in ~/.config/sewing/lock.key, so the site can be built again.
//
// Run from the source folder:
//   node lock.mjs password   choose or change the password (asked twice, never shown)
//   node lock.mjs key        on another computer: type the password once, so this computer can build the private pages
//   node lock.mjs open       unlock the private files into source/.private/ to edit them
//   node lock.mjs seal       lock source/.private/ again into source/private.lock (do this after every change)
//   node lock.mjs check      make sure nothing private is left open in the site
// The builders call these two themselves:
//   node lock.mjs pages FILE...   replace built pages with locked ones
//   node lock.mjs data IN OUT     lock one file of data (my measurements for the bodice pattern)
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, statSync, chmodSync } from 'node:fs';
import { join, dirname, resolve, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { homedir } from 'node:os';
import readline from 'node:readline';

const S = globalThis.crypto.subtle, rnd = n => globalThis.crypto.getRandomValues(new Uint8Array(n));
const SRC = dirname(fileURLToPath(import.meta.url)), SITE = resolve(SRC, '..');
const KEYDIR = process.env.SEWING_LOCK_HOME || join(homedir(), '.config', 'sewing'), KEYFILE = join(KEYDIR, 'lock.key');
const LOCK = join(SRC, 'lock.json'), BUNDLE = join(SRC, 'private.lock'), PRIV = join(SRC, '.private');
const ITER = 600000, CHECK = 'sewing-lock-ok';
// pages that must never be served open, and private files that must never sit in the site unlocked
export const PAGES = ['body', ...['look', 'books', 'fit', 'sew'].map(d => `body/${d}`)].flatMap(p => [p, `${p}/it`, `${p}/de`]).map(p => `${p}/index.html`);
const OPEN_FILES = ['mine.js', 'source/talks_text.py'];

const b64 = u => Buffer.from(u).toString('base64'), unb64 = s => new Uint8Array(Buffer.from(s.trim(), 'base64'));
const say = m => console.log(m), die = m => { console.error(m); process.exit(1); };
const text = s => new TextEncoder().encode(s);

async function derive(pw, salt, iter) {
  const base = await S.importKey('raw', text(pw.normalize('NFC')), 'PBKDF2', false, ['deriveBits']);
  return new Uint8Array(await S.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: iter }, base, 256));
}
// The same text always gets the same lock, so building again changes no file that didn't change.
// The nonce comes from an HMAC of the text, so two different texts never share one.
async function seal(raw, plain) {
  const data = typeof plain === 'string' ? text(plain) : plain;
  const mac = await S.importKey('raw', raw, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const ivKey = new Uint8Array(await S.sign('HMAC', mac, text('sewing-lock-nonce')));
  const iv = new Uint8Array(await S.sign('HMAC', await S.importKey('raw', ivKey, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), data)).slice(0, 12);
  const key = await S.importKey('raw', raw, 'AES-GCM', false, ['encrypt']);
  const ct = new Uint8Array(await S.encrypt({ name: 'AES-GCM', iv }, key, data));
  const out = new Uint8Array(12 + ct.length); out.set(iv); out.set(ct, 12); return b64(out);
}
async function unseal(raw, sealed) {
  const b = unb64(sealed), key = await S.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
  return new TextDecoder().decode(await S.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12) }, key, b.slice(12)));
}

const settings = () => existsSync(LOCK) ? JSON.parse(readFileSync(LOCK, 'utf8')) : null;
function storedKey() {
  if (!existsSync(KEYFILE)) die('This computer can’t build the private pages yet. Run: node lock.mjs key');
  return unb64(readFileSync(KEYFILE, 'utf8'));
}
async function keyChecks(raw, s) { try { return await unseal(raw, s.check) === CHECK; } catch { return false; } }
function saveKey(raw) { mkdirSync(KEYDIR, { recursive: true, mode: 0o700 }); writeFileSync(KEYFILE, b64(raw) + '\n', { mode: 0o600 }); chmodSync(KEYFILE, 0o600); }

// asks without showing what is typed
function ask(q) {
  if (process.env.SEWING_LOCK_PASSWORD !== undefined) return Promise.resolve(process.env.SEWING_LOCK_PASSWORD);
  return new Promise(done => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    let asked = false; rl._writeToOutput = s => { if (!asked) { process.stdout.write(s); asked = true; } };
    rl.question(q, a => { rl.close(); process.stdout.write('\n'); done(a); });
  });
}

function readPrivate() {
  if (!existsSync(PRIV)) return null;
  const files = {}; for (const f of readdirSync(PRIV).sort()) { const p = join(PRIV, f); if (statSync(p).isFile()) files[f] = readFileSync(p, 'utf8'); }
  return files;
}
const bundleOf = files => JSON.stringify(Object.fromEntries(Object.keys(files).sort().map(k => [k, files[k]])), null, 1);
async function openBundle(raw) { return JSON.parse(await unseal(raw, readFileSync(BUNDLE, 'utf8'))); }

// ---- the locked page: a password box in the page's own language; the page opens in place
const UI = {
  en: { p: 'This page is private. Type the password to open it.', pw: 'Password', keep: 'Remember on this device', go: 'Open', bad: 'That password doesn’t open this page. Try again.', wait: 'Opening…', home: 'All sewing resources', old: 'This browser can’t open locked pages. Try a recent Chrome, Safari, Firefox or Edge.' },
  it: { p: 'Questa pagina è privata. Scrivi la password per aprirla.', pw: 'Password', keep: 'Ricorda su questo dispositivo', go: 'Apri', bad: 'Questa password non apre la pagina. Riprova.', wait: 'Sto aprendo…', home: 'Tutte le risorse di cucito', old: 'Questo browser non può aprire le pagine protette. Prova una versione recente di Chrome, Safari, Firefox o Edge.' },
  de: { p: 'Diese Seite ist privat. Gib das Passwort ein, um sie zu öffnen.', pw: 'Passwort', keep: 'Auf diesem Gerät merken', go: 'Öffnen', bad: 'Mit diesem Passwort öffnet sich die Seite nicht. Versuch es noch einmal.', wait: 'Wird geöffnet…', home: 'Alle Näh-Seiten', old: 'Dieser Browser kann geschützte Seiten nicht öffnen. Versuch es mit einem aktuellen Chrome, Safari, Firefox oder Edge.' },
};
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
// runs in the browser: try the key this device kept, else ask for the password
// the swap waits for the load event: written during DOMContentLoaded, the page's module scripts never start
// (the 3D body stayed on 'Building the body…' whenever the remembered key opened it at once)
const OPENER = `(()=>{const K='sewing-lock-key',$=i=>document.getElementById(i),M=JSON.parse($('lock-meta').textContent),D=$('lock-data').textContent,
u=s=>Uint8Array.from(atob(s.trim()),c=>c.charCodeAt(0)),e=a=>btoa(String.fromCharCode(...a)),C=self.crypto&&crypto.subtle;
const get=()=>{try{return localStorage.getItem(K)||sessionStorage.getItem(K)}catch{return null}},drop=()=>{try{localStorage.removeItem(K);sessionStorage.removeItem(K)}catch{}};
async function dec(raw){const b=u(D),k=await C.importKey('raw',raw,'AES-GCM',false,['decrypt']);return new TextDecoder().decode(await C.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12)))}
const show=h=>{const w=()=>{document.open();document.write(h);document.close()};document.readyState==='complete'?setTimeout(w):addEventListener('load',()=>setTimeout(w),{once:true})},ask=()=>{$('wait').hidden=true;$('f').hidden=false;$('pw').focus()};
if(!C){$('wait').textContent=M.old;return}
const k=get();if(k)dec(u(k)).then(show,()=>{drop();ask()});else ask();
$('f').onsubmit=async ev=>{ev.preventDefault();const pw=$('pw').value;if(!pw)return;$('go').disabled=true;$('bad').hidden=true;
 try{const b=await C.importKey('raw',new TextEncoder().encode(pw.normalize('NFC')),'PBKDF2',false,['deriveBits']),
 raw=new Uint8Array(await C.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:u(M.salt),iterations:M.iter},b,256)),h=await dec(raw);
 try{($('keep').checked?localStorage:sessionStorage).setItem(K,e(raw))}catch{}show(h)}
 catch{$('bad').hidden=false;$('go').disabled=false;$('pw').select()}}})()`;

function gate(file, html, sealed, s) {
  const L = (html.match(/<html[^>]*\blang="(\w+)"/) || [])[1] || 'en', t = UI[L] || UI.en;
  const title = (html.match(/<title>([^<]*)<\/title>/) || [])[1] || 'Sewing';
  const depth = relative(dirname(file), SITE).replace(/\\/g, '/') || '.', home = `${depth}/${L === 'en' ? '' : L + '/'}`;
  return `<!DOCTYPE html>
<html lang="${L}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title}</title>
<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#7c1220">
<link rel="icon" href="data:,">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;700&display=swap">
<style>
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px 16px;background:#fff4ea;color:#2a1518;font:17px/1.5 Figtree,Arial,sans-serif}
main{width:min(100%,420px);background:#fff;border:1px solid #ead6ce;border-radius:20px;padding:28px 24px}
a.home{display:inline-block;margin-bottom:18px;color:#7c1220;font-weight:700;font-size:15px}
svg{display:block;width:44px;height:44px;margin-bottom:12px}
h1{margin:0 0 6px;font-size:30px;line-height:1.1;color:#7c1220}
p{margin:0 0 18px}label{display:block;font-weight:700;margin-bottom:6px}
input[type=password]{width:100%;font:17px Figtree,Arial,sans-serif;min-height:48px;padding:0 14px;border:1px solid #c9a9a2;border-radius:12px;background:#fff;color:#2a1518}
input:focus-visible,button:focus-visible{outline:3px solid #7c1220;outline-offset:2px}
.keep{display:flex;align-items:center;gap:10px;font-weight:400;margin:14px 0 18px;min-height:44px}.keep input{width:20px;height:20px;accent-color:#7c1220}
button{font:700 17px Figtree,Arial,sans-serif;min-height:48px;padding:0 26px;border:0;border-radius:24px;background:#7c1220;color:#fff;cursor:pointer}button:disabled{opacity:.6}
#bad{color:#a3122a;font-weight:700;margin:14px 0 0}[hidden]{display:none!important}
</style>
</head>
<body>
<main>
<a class="home" href="${esc(home)}">${t.home}</a>
<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="#7c1220"/><path d="M8.5 10.5V7.8a3.5 3.5 0 0 1 7 0v2.7" fill="none" stroke="#7c1220" stroke-width="2.2"/></svg>
<h1>${title}</h1>
<p id="wait" role="status">${t.wait}</p>
<form id="f" hidden><p>${t.p}</p>
<label for="pw">${t.pw}</label><input id="pw" type="password" autocomplete="current-password" required>
<label class="keep"><input id="keep" type="checkbox" checked>${t.keep}</label>
<button id="go">${t.go}</button><p id="bad" role="alert" hidden>${t.bad}</p></form>
<noscript><p>${t.old}</p></noscript>
</main>
<script id="lock-meta" type="application/json">${JSON.stringify({ salt: s.salt, iter: s.iter, old: t.old })}</script>
<script id="lock-data" type="text/plain">${sealed}</script>
<script>${OPENER}</script>
</body>
</html>
`;
}
export const isLocked = html => html.includes('id="lock-data"');

// ---- commands
const [cmd, ...args] = process.argv.slice(2);
if (cmd === 'password') {
  const s = settings();
  let files = readPrivate();
  if (s && existsSync(BUNDLE)) {
    const old = storedKey(); if (!await keyChecks(old, s)) die('The key on this computer doesn’t match. Run node lock.mjs key with the current password first.');
    const locked = await openBundle(old);
    if (files && bundleOf(files) !== bundleOf(locked)) die('source/.private has changes that aren’t locked yet. Run node lock.mjs seal first.');
    files = locked;
  }
  if (!files || !Object.keys(files).length) die('Nothing to lock: put the private files in source/.private/ first.');
  const pw = await ask('New password: ');
  if (pw.length < 10) die('Use at least 10 characters, for example three or four words you’ll remember.');
  if (await ask('Type it again: ') !== pw) die('The two passwords are not the same. Nothing changed.');
  const salt = rnd(16), raw = await derive(pw, salt, ITER);
  const next = { v: 1, kdf: 'PBKDF2-SHA256', iter: ITER, salt: b64(salt), check: await seal(raw, CHECK) };
  writeFileSync(BUNDLE, await seal(raw, bundleOf(files)) + '\n'); writeFileSync(LOCK, JSON.stringify(next, null, 1) + '\n'); saveKey(raw);
  say('Done. The password is set, and this computer keeps the key made from it.\nBuild the pages again so they use the new password.');
} else if (cmd === 'key') {
  const s = settings(); if (!s) die('No password is set for this site yet. Run: node lock.mjs password');
  const raw = await derive(await ask('Password: '), unb64(s.salt), s.iter);
  if (!await keyChecks(raw, s)) die('That isn’t the password of this site. Nothing changed.');
  saveKey(raw); say('Done. This computer can build the private pages now.');
} else if (cmd === 'open') {
  const files = await openBundle(storedKey()).catch(() => die('The key on this computer doesn’t open source/private.lock. Run: node lock.mjs key'));
  mkdirSync(PRIV, { recursive: true }); for (const [f, t] of Object.entries(files)) writeFileSync(join(PRIV, f), t);
  say(`Opened ${Object.keys(files).length} private files in source/.private/. Run node lock.mjs seal after you change them.`);
} else if (cmd === 'seal') {
  const s = settings(), raw = storedKey(); if (!s || !await keyChecks(raw, s)) die('Run node lock.mjs key first.');
  const files = readPrivate(); if (!files) die('There is no source/.private/ to lock.');
  writeFileSync(BUNDLE, await seal(raw, bundleOf(files)) + '\n'); say(`Locked ${Object.keys(files).length} files in source/private.lock.`);
} else if (cmd === 'pages') {
  const s = settings(), raw = storedKey(); if (!s || !await keyChecks(raw, s)) die('Run node lock.mjs key first.');
  for (const f of args) {
    const html = readFileSync(f, 'utf8'); if (isLocked(html)) continue;
    writeFileSync(f, gate(resolve(f), html, await seal(raw, html), s));
  }
} else if (cmd === 'data') {
  const s = settings(), raw = storedKey(); if (!s || !await keyChecks(raw, s)) die('Run node lock.mjs key first.');
  writeFileSync(args[1], await seal(raw, readFileSync(args[0], 'utf8')) + '\n');
} else if (cmd === 'check') {
  const bad = [];
  for (const p of PAGES) { const f = join(SITE, p); if (existsSync(f) && !isLocked(readFileSync(f, 'utf8'))) bad.push(`${p} is open`); }
  for (const p of OPEN_FILES) if (existsSync(join(SITE, p))) bad.push(`${p} is in the site, unlocked`);
  if (!existsSync(BUNDLE)) bad.push('source/private.lock is missing');
  const files = readPrivate();
  if (files && existsSync(KEYFILE) && existsSync(BUNDLE)) {
    const locked = await openBundle(storedKey()).catch(() => null);
    if (locked && bundleOf(files) !== bundleOf(locked)) bad.push('source/.private has changes that aren’t locked yet: run node lock.mjs seal');
  }
  if (bad.length) die('Not safe to publish:\n- ' + bad.join('\n- '));
  say('All private pages and files are locked.');
} else {
  say(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter(l => l.startsWith('//')).map(l => l.slice(3)).join('\n'));
}
