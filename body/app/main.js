// The page: a list of measurements beside the body. Change one and the body follows.
import { TOP, MORE, KEYS, RANGE, fill, load, save, clean, fmt, give, tongue } from './measure.js'; import { W, U, speak } from './words.js'; import { body } from './shape.js';
const $ = i => document.getElementById(i), H = document.documentElement, BASE = H.dataset.base && new URL(H.dataset.base, location.href).pathname, ADDR = { en: '', it: 'it/', de: 'de/' }, PAT = H.dataset.pattern;
const mine = window.MINE && clean(window.MINE); let own = { ...mine, ...load() }, L = (!BASE && tongue.get()) || H.lang, sel = 'bust', v3 = null, b, m, t, sure = false, aloud = false;
const same = () => fmt(m[sel], L);
function calc() { m = fill(own); b = body(m, own); if (own.shBust === undefined) m.shBust = Math.round(b.got.shBust * 2) / 2; }
function draw(first) { calc(); v3?.show(b, own, own.hip !== undefined || own.waistHip !== undefined); if (!first) save(own, mine); list(); card(); }
function set(k, x) { const [a, c] = RANGE[k]; if (x === undefined) delete own[k]; else own[k] = Math.round(Math.min(c, Math.max(a, x)) * 10) / 10; draw(); }
const el = (tag, o = {}, ...kids) => { const e = Object.assign(document.createElement(tag), o); e.append(...kids); return e; };
function pick(k, look) { sel = k; v3?.select(k); if (look) v3?.look({ back: 'back', napeWaist: 'back', napeBust: 'back', armscye: 'back', waistHip: 'side', shoulder: 'turn', neck: 'turn' }[k] || 'turn'); list(); card(true); }
// a number is plain text. It only changes through Change, then Save, so nobody alters it by accident
let editing = false; const button = (text, onclick, o = {}) => el('button', { type: 'button', textContent: text, onclick, ...o });
function card(fresh, focus) {
  if (!fresh && editing) return; if (fresh) editing = fresh === 'edit'; if (aloud) { aloud = false; speak('', L); }
  const [name, how] = W[L][sel], yours = own[sel] !== undefined, built = mine?.[sel], moved = built !== undefined && own[sel] !== built, bad = yours && Math.abs(b.got[sel] - m[sel]) > .8, [lo, hi] = RANGE[sel], done = x => { editing = false; set(sel, x); card(true, true); };
  const num = editing && el('input', { id: 'num', type: 'text', inputMode: 'decimal', autocomplete: 'off', value: yours ? same() : '' }), keep = () => { const x = parseFloat(num.value.replace(',', '.')); if (x >= lo && x <= hi) done(x); else { $('say').textContent = t.range(lo, hi); num.focus(); } };
  if (num) { num.setAttribute('aria-label', `${name}, ${t.cm}`); num.setAttribute('aria-describedby', 'say'); num.onkeydown = e => { if (e.key === 'Enter') keep(); if (e.key === 'Escape') card(true, true); }; }
  $('card').replaceChildren(el('div', { className: 'row' }, el('h2', { textContent: name }), el('span', { id: 'tag', className: yours ? 'yes' : 'no', textContent: yours ? t.mine : t.guess })),
    ...(num ? [el('div', { className: 'num' }, num, el('span', { textContent: t.cm })), el('p', { id: 'say', role: 'status' }), el('div', { className: 'seg' }, button(t.keep, keep, { className: 'main' }), button(t.cancel, () => card(true, true)), ...(yours && built === undefined ? [button(t.again, () => done())] : []))]
      : [el('div', { className: 'row' }, el('p', { className: 'val' }, el('b', { textContent: same() }), ' ' + t.cm), button(yours ? t.change : t.add, () => card('edit'), { id: 'change', className: yours ? 'quiet' : 'main' })), ...(moved ? [el('div', { className: 'warn row' }, el('p', { textContent: t.was(fmt(built, L)) }), button(t.undo(fmt(built, L)), () => done(built)))] : [])]),
    ...(bad ? [el('p', { className: 'warn', textContent: t.off(fmt(m[sel], L), fmt(b.got[sel], L)) })] : []), el('h3', { textContent: t.how }), el('p', { className: 'big', textContent: how }), el('div', { className: 'seg' }, button('', () => { aloud = !aloud; const u = speak(aloud ? `${name}. ${how}` : '', L); if (u) u.onend = () => { aloud = false; lab(); }; else aloud = false; lab(); }, { id: 'read' })));
  lab(); if (num) { num.focus(); num.select(); } else if (focus) $('change').focus();
}
const lab = () => { $('read').textContent = aloud ? t.readOn : t.read; $('read').hidden = !window.speechSynthesis; };
function list() {
  const btn = k => { const e = el('button', { type: 'button', onclick: () => pick(k, true) }, el('span', { textContent: W[L][k][0] }), el('b', { textContent: fmt(m[k], L) })); e.className = own[k] === undefined ? 'no' : 'yes'; e.setAttribute('aria-pressed', k === sel); e.title = own[k] === undefined ? t.guess : t.mine; return e; }, f = document.activeElement?.dataset?.k;
  const n = KEYS.filter(k => own[k] !== undefined).length, put = (id, ks) => { const f = [...$(id).children].indexOf(document.activeElement); $(id).replaceChildren(...ks.map(btn)); if (f >= 0) $(id).children[f].focus(); }; put('tops', TOP); put('nexts', MORE); $('count').textContent = n ? t.count(n, KEYS.length) : t.start; if (mine) $('clear').hidden = KEYS.every(k => own[k] === mine[k]);
}
function words() {
  t = { ...U[L], ...(mine && U[L].own) }; H.lang = L; document.title = t.title; for (const [i, k] of Object.entries({ title: 'title', lead: 'lead', 'h-top': 'top', 'h-next': 'next', 'p-next': 'nextP', 'h-file': 'file', save: 'save', open: 'open', clear: 'clear', pat: 'pat', 'p-pat': 'patP', note: 'note', tape: 'tape' })) if ($(i)) $(i).textContent = t[k];
  $('priv').textContent = mine ? t.privMine : t.priv; $('home')?.setAttribute('aria-label', t.home); $('langs').setAttribute('aria-label', t.lang);
  $('views').replaceChildren(...Object.entries(t.views).map(([k, s]) => el('button', { type: 'button', textContent: s, onclick: () => v3?.look(k) }))); for (const x of $('langs').children) x.setAttribute('aria-pressed', x.dataset.l === L); if (PAT && $('pat')) $('pat').href = PAT + (BASE ? ADDR[L] : ''); list(); card(true); label();
}
function label() { const e = $('label'); if (!v3 || !e) return; const p = v3.label(); e.hidden = !p; if (!p) return; e.textContent = `${W[L][sel][0]} ${same()}`; const w = e.offsetWidth / 2 + 6, W0 = $('stage').clientWidth; e.style.transform = `translate(${Math.min(W0 - w, Math.max(w, p[0]))}px,${p[1]}px) translate(-50%,calc(-100% - 12px))`; }
for (const x of $('langs').children) x.onclick = () => { if (BASE) { if (x.dataset.l !== L) location.href = BASE + ADDR[x.dataset.l]; } else { L = x.dataset.l; tongue.set(L); words(); } };
$('save').onclick = async () => { try { await give('measurements.json', new Blob([JSON.stringify(own, null, 1)], { type: 'application/json' })); $('msg').textContent = ''; } catch (e) { if (e?.code !== 'declined') $('msg').textContent = t.fail; } };
$('open').onclick = () => $('file').click(); $('file').onchange = async e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; let v = {}; try { v = clean(JSON.parse(await f.text())); } catch { } if (!Object.keys(v).length) { $('msg').textContent = t.bad; return; } $('msg').textContent = ''; own = v; draw(); card(true); };
$('clear').onclick = () => { if (!sure) { sure = true; $('clear').textContent = t.sure; setTimeout(() => { sure = false; $('clear').textContent = t.clear; }, 4000); return; } sure = false; own = { ...mine }; $('clear').textContent = t.clear; draw(); card(true); };
addEventListener('storage', e => { if (e.key === 'sewing-language' && !BASE && e.newValue) { L = e.newValue; words(); } if (e.key === 'sewing-measurements') { own = { ...mine, ...load() }; draw(true); } });
t = U[L]; calc(); words();
try { const { view } = await import('./view.js'); v3 = view($('view'), { calm: matchMedia('(prefers-reduced-motion:reduce)').matches, onpick: k => pick(k) }); v3.select(sel); v3.show(b, own, own.hip !== undefined || own.waistHip !== undefined); v3.tick.push(label); window.V3 = v3; $('wait')?.remove(); } catch (e) { console.warn(e); document.body.classList.add('no3d'); $('lead').textContent = t.no3d; $('wait')?.remove(); }
