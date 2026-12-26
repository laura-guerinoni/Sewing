// The page: a list of measurements beside the body. Change one and the body follows.
import { TOP, MORE, LEGS, ARMS, KEYS, RANGE, fill, load, save, clean, fmt, give, tongue } from './measure.js'; import { W, U, speak } from './words.js'; import { body } from './shape.js'; import { limbs } from './limbs.js';
const $ = i => document.getElementById(i), H = document.documentElement, BASE = H.dataset.base && new URL(H.dataset.base, location.href).pathname, ADDR = { en: '', it: 'it/', de: 'de/' }, PAT = H.dataset.pattern;
const mine = window.MINE && clean(window.MINE); let own = { ...mine, ...load(), ...(mine?.types && { types: mine.types }), ...(mine?.talks && { talks: mine.talks }) } /* the notes built into the page are always the newest */, L = (!BASE && tongue.get()) || H.lang, sel = 'bust', picked = false /* no line is chosen until someone taps one */, v3 = null, b, m, t, sure = false, aloud = false;
const same = () => fmt(m[sel], L);
function calc() {
  m = fill(own); b = body(m, own); const l = limbs(m, own, b); b.limbs = l; b.norms = l.norms; Object.assign(b.paths, l.paths); Object.assign(b.got, l.got);
  // a number nobody typed shows what the model reads
  for (const k of ['shBust', 'across', ...LEGS, ...ARMS]) if (own[k] === undefined) m[k] = Math.round(b.got[k] * 2) / 2;
}
// legs and arms: hidden, see-through or solid
const any = ks => ks.some(k => own[k] !== undefined), part = k => LEGS.includes(k) ? 'legs' : ARMS.includes(k) ? 'arms' : 'torso';
const flags = () => ({ hips: any(['hip', 'waistHip', 'depth', 'frontRise', 'backRise', 'rise']), legs: any(LEGS) ? 2 : part(sel) === 'legs' ? 1 : 0, arms: any(ARMS) ? 2 : part(sel) === 'arms' ? 1 : 0, region: any(LEGS) || any(ARMS) ? 'all' : 'torso' });
function draw(first) { calc(); v3?.show(b, own, flags()); if (!first) save(own, mine); list(); card(); }
function set(k, x) { const [a, c] = RANGE[k]; if (x === undefined) delete own[k]; else own[k] = Math.round(Math.min(c, Math.max(a, x)) * 10) / 10; draw(); }
const el = (tag, o = {}, ...kids) => { const e = Object.assign(document.createElement(tag), o); e.append(...kids); return e; };
const SEE = { back: 'back', napeWaist: 'back', napeBust: 'back', armscye: 'back', across: 'back', waistHip: 'side', shoulder: 'turn', neck: 'turn', waistKnee: 'side', hipKnee: 'side', waistAnkle: 'side', hipAnkle: 'side', waistFloor: 'side', depth: 'side', frontRise: 'side', backRise: 'side', rise: 'side', inseam: 'inside', armLength: 'side', shElbow: 'side', capHeight: 'side', underarm: 'front' };
function pick(k, look) { const was = JSON.stringify(flags()); sel = k; picked = true; if (v3 && JSON.stringify(flags()) !== was) v3.show(b, own, flags()); v3?.select(k); if (look) v3?.look(SEE[k] || 'turn', false, part(k)); list(); card(true); }
// a number is plain text. It only changes through Change, then Save, so nobody alters it by accident
let editing = false; const button = (text, onclick, o = {}) => el('button', { type: 'button', textContent: text, onclick, ...o });
function card(fresh, focus) {
  if (!fresh && editing) return; if (fresh) editing = fresh === 'edit'; if (aloud) { aloud = false; speak('', L); }
  $('card').hidden = !picked; // the details of a measurement show once one is tapped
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
// FFIT (Female Figure Identification Technique): compares bust, waist and hips, in inches
const shapeOf = (b, w, h) => { const I = 2.54, bh = (b - h) / I, hb = (h - b) / I, bw = (b - w) / I, hw = (h - w) / I;
  return bh <= 1 && hb < 3.6 && (bw >= 9 || hw >= 10) ? 'hour' : hb >= 3.6 && hb < 10 && hw >= 9 ? 'bottom' : bh > 1 && bh < 10 && bw >= 9 ? 'top' : hb >= 3.6 && hw < 9 ? 'tri' : bh >= 3.6 && bw < 9 ? 'inv' : hb < 3.6 && bh < 3.6 && bw < 9 && hw < 10 ? 'rect' : 'mid'; };
function figure() {
  const miss = ['bust', 'waist', 'hip'].filter(k => own[k] === undefined), kids = [];
  if (miss.length) kids.push(el('p', { textContent: `${t.figNeed} ${miss.map(k => W[L][k][0]).join(', ')}` }));
  else { const [name, what, tip] = t.figs[shapeOf(own.bust, own.waist, own.hip)], d = [own.hip - own.bust, own.bust - own.waist, own.hip - own.waist];
    kids.push(el('p', { className: 'big' }, el('b', { textContent: name })), el('p', { textContent: what }), ...(tip ? [el('p', { textContent: tip })] : []), el('p', { className: 'soft', textContent: t.figGap.map((s, i) => `${s} ${fmt(d[i], L)} ${t.cm}`).join(' · ') })); }
  if (own.shape) kids.push(el('p', { className: 'soft', textContent: t.figVideo }));
  const T = own.types, notes = T && (['en', 'it', 'de'].some(k => T[k] && typeof T[k] === 'object') ? T[L] ?? T.en ?? Object.values(T)[0] : T);
  if (notes) kids.push(el('h3', { textContent: t.figMore }), ...Object.entries(notes).map(([k, s]) => el('p', {}, el('b', { textContent: k + ': ' }), s)));
  const home = H.dataset.base && new URL(H.dataset.base, location.href);
  if (own.talks && home) kids.push(el('h3', { textContent: t.figTalks }), ...own.talks.map(x => el('p', {}, el('a', { href: new URL(x.path + ADDR[L], home).href, textContent: x[L] ?? x.en ?? Object.values(x)[1] }))));
  $('fig').replaceChildren(...kids);
}
function list() {
  const btn = k => { const e = el('button', { type: 'button', onclick: () => pick(k, true) }, el('span', { textContent: W[L][k][0] }), el('b', { textContent: fmt(m[k], L) })); e.className = own[k] === undefined ? 'no' : 'yes'; e.setAttribute('aria-pressed', picked && k === sel); e.title = own[k] === undefined ? t.guess : t.mine; return e; }, f = document.activeElement?.dataset?.k;
  const n = KEYS.filter(k => own[k] !== undefined).length, put = (id, ks) => { const f = [...$(id).children].indexOf(document.activeElement); $(id).replaceChildren(...ks.map(btn)); if (f >= 0) $(id).children[f].focus(); }; put('tops', TOP); put('nexts', MORE); $('p-next').hidden = MORE.some(k => own[k] !== undefined) /* "estimated for now" only while none of them is measured */; put('legs', LEGS); put('arms', ARMS); figure(); $('count').textContent = n ? t.count(n, KEYS.length) : t.start; if (mine) $('clear').hidden = KEYS.every(k => own[k] === mine[k]);
}
function words() {
  t = { ...U[L], ...(mine && U[L].own) }; H.lang = L; document.title = t.title; for (const [i, k] of Object.entries({ title: 'title', lead: 'lead', 'h-top': 'top', 'h-next': 'next', 'p-next': 'nextP', 'h-file': 'file', 'h-legs': 'legs', 'p-legs': 'legsP', 'h-arms': 'arms', 'p-arms': 'armsP', 'h-fig': 'fig', 'p-fig': 'figP', save: 'save', open: 'open', clear: 'clear', pat: 'pat', 'p-pat': 'patP', note: 'note', tape: 'tape' })) if ($(i)) $(i).textContent = t[k];
  $('priv').textContent = mine ? t.privMine : t.priv; $('home')?.setAttribute('aria-label', t.home); $('langs').setAttribute('aria-label', t.lang);
  $('views').replaceChildren(...Object.entries(t.views).map(([k, s]) => el('button', { type: 'button', textContent: s, onclick: () => v3?.look(k) }))); for (const x of $('langs').children) x.setAttribute('aria-pressed', x.dataset.l === L); if (PAT && $('pat')) $('pat').href = PAT + (BASE ? ADDR[L] : ''); list(); card(true); label();
}
function label() { const e = $('label'); if (!v3 || !e) return; const p = picked && v3.label(); e.hidden = !p; if (!p) return; e.textContent = `${W[L][sel][0]} ${same()}`; const w = e.offsetWidth / 2 + 6, W0 = $('stage').clientWidth; e.style.transform = `translate(${Math.min(W0 - w, Math.max(w, p[0]))}px,${p[1]}px) translate(-50%,calc(-100% - 12px))`; }
for (const x of $('langs').children) x.onclick = () => { if (BASE) { if (x.dataset.l !== L) location.href = BASE + ADDR[x.dataset.l]; } else { L = x.dataset.l; tongue.set(L); words(); } };
$('save').onclick = async () => { try { await give('measurements.json', new Blob([JSON.stringify(own, null, 1)], { type: 'application/json' })); $('msg').textContent = ''; } catch (e) { if (e?.code !== 'declined') $('msg').textContent = t.fail; } };
$('open').onclick = () => $('file').click(); $('file').onchange = async e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; let v = {}; try { v = clean(JSON.parse(await f.text())); } catch { } if (!Object.keys(v).length) { $('msg').textContent = t.bad; return; } $('msg').textContent = ''; own = { ...own, ...v }; draw(); card(true); };
$('clear').onclick = () => { if (!sure) { sure = true; $('clear').textContent = t.sure; setTimeout(() => { sure = false; $('clear').textContent = t.clear; }, 4000); return; } sure = false; own = { ...mine }; $('clear').textContent = t.clear; draw(); card(true); };
addEventListener('storage', e => { if (e.key === 'sewing-language' && !BASE && e.newValue) { L = e.newValue; words(); } if (e.key === 'sewing-measurements') { own = { ...mine, ...load() }; draw(true); } });
t = U[L]; calc(); words();
try { const { view } = await import('./view.js'); v3 = view($('view'), { calm: matchMedia('(prefers-reduced-motion:reduce)').matches, onpick: k => pick(k) }); v3.select(picked ? sel : ''); v3.show(b, own, flags()); v3.tick.push(label); window.V3 = v3; $('wait')?.remove(); } catch (e) { console.warn(e); document.body.classList.add('no3d'); $('lead').textContent = t.no3d; $('wait')?.remove(); }
