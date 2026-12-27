// What the machine does, and what the page says about it.
import { T, num } from './text.js';
import { PAT, LENS, STEP, hole, BED, D, NEEDLE, WHEEL, HEAD } from './shape.js';
const $ = i => document.getElementById(i), { PI, sin, cos, abs, min, max, floor, round, atan2 } = Math, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const calm = matchMedia('(prefers-reduced-motion:reduce)'), keep = { get: k => { try { return localStorage.getItem('mille3d-' + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem('mille3d-' + k, v); } catch { } } };
const IDS = ['pat', 'len', 'rev', 'tens', 'foot', 'cloth', 'wheel', 'thread', 'wind', 'table', 'cover', 'bobbin', 'pedal', 'power', 'plug'];
const FRESH = { plug: 1, power: 1, foot: 1, pat: 'A', len: 2.5, rev: 0, tens: 4, wind: 0, fill: 0, cover: 0, bob: 1, table: 1, cloth: 'cotton', speed: 0, thr: 5 };
// on the website each language has its own address; data-base says where the English one is
const HTML = document.documentElement, BASE = HTML.dataset.base && new URL(HTML.dataset.base, location.href).pathname, ADDR = { en: '', it: 'it/', de: 'de/' };
let S = { ...FRESH }, L = 'en', t, sel = '', names = false, aloud = false, job = null, m = null, gl = null;
const run = { on: false, v: 0, th: 0, goal: null, n: 0, fwd: 0, back: 0, k: 0, hand: 0, fed: 0, i: 0, x: 0, x1: 0, dz: 0, pts: [], wrong: 0 }; // the moving shaft and the seam it has made

/* ---------- how the needle and the cloth move */
const W = .075, UNIT = .04, stretch = () => S.len === 'S';
const needleX = i => hole(S.pat, stretch(), i)[0] * W;
const step = i => { const s = hole(S.pat, stretch(), i)[1], l = stretch() ? 2.5 : S.len; return s * l * UNIT * (S.rev ? -1 : 1); };
const ready = () => S.plug && S.power, sews = () => S.thr >= 5 && S.bob && !S.wind && S.cloth !== 'none' && S.foot;

/* ---------- telling */
const facts = () => ({ ...S, up: cos(run.th) > .8, down: cos(run.th) < -.55, ready: ready(), stretch: stretch(), st: t.st[S.pat]?.[stretch() && t.st[S.pat][1] ? 1 : 0] ?? '' });
let said = null, talkT = 0;
function say(id, force) { const msg = force || t.m[id](facts()); said = { id: id === 'pedalOff' ? 'pedal' : id, msg }; drawCard(); talk(msg.filter(Boolean).join(' ')); }
function drawCard() {
  const c = $('card'); if (!said) { const h = t.hello; c.innerHTML = `<p class="big">${esc(h[0])}</p><p>${esc(h[1])}</p>`; return; }
  const { id, msg, what } = said;
  c.innerHTML = `<h2>${esc(t.p[id])}</h2>` + (what ? `<div><p class="lab">${esc(t.what)}</p><p class="big">${esc(what)}</p></div>` + (t.guess[id] ? `<p class="soft">${esc(t.guess[id])}</p>` : '') : `<div><p class="lab">${esc(t.doing)}</p><p class="big">${esc(msg[0])}</p></div><div><p class="lab">${esc(t.change)}</p><p>${esc(msg[1])}</p></div>` + (msg[2] ? `<div class="warn"><p><b>${esc(t.care)}:</b> ${esc(msg[2])}</p></div>` : ''));
}
/* reading aloud, with a woman's voice */
const synth = window.speechSynthesis, HER = { en: 'Ava Zoe Allison Susan Samantha Serena Kate Stephanie Martha Karen Matilda Moira Fiona Tessa Nicky Joelle Noelle Sonia Libby Maisie Aria Jenny Michelle Emma Ana Natasha Hazel Zira Catherine Female', it: 'Emma Federica Alice Elsa Isabella Paola Fabiola Fiamma Imelda Irma Palmira Pierina', de: 'Petra Anna Helena Katja Amala Seraphina Louisa Klarissa Elke Gisela Majda Tanja Hedda Ingrid Leni Jana Vicki Marlene' };
const NOT = /\b(Male|Daniel|Alex|Fred|Tom|Aaron|Arthur|Oliver|Gordon|Rishi|Ralph|Junior|Jamie|Evan|Nathan|Lee|David|Mark|George|Guy|Ryan|Thomas|Brian|Luca|Paolo|Cosimo|Diego|Giuseppe|Markus|Yannick|Viktor|Martin|Hans|Stefan|Conrad|Killian|Eddy|Flo|Grandma|Grandpa|Reed|Rocko|Sandy|Shelley|Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Kathy)\b/i;
function voice() { const list = (synth?.getVoices() || []).filter(v => v.lang.toLowerCase().startsWith(L)), rank = v => { const k = HER[L].split(' ').findIndex(n => new RegExp('\\b' + n, 'i').test(v.name)); return (k >= 0 ? 100 - k : 0) + (/premium/i.test(v.name + v.voiceURI) ? 80 : /natural|neural/i.test(v.name) ? 75 : /enhanced/i.test(v.name + v.voiceURI) ? 60 : /google/i.test(v.name) ? 90 : 0) - (NOT.test(v.name) && k < 0 ? 300 : 0); }; return list.sort((a, b) => rank(b) - rank(a))[0]; }
function talk(s) { if (!aloud || !synth) return; clearTimeout(talkT); talkT = setTimeout(() => { synth.cancel(); const u = new SpeechSynthesisUtterance(s.replace(/½/g, L === 'en' ? ' and a half' : L === 'it' ? ' e mezzo' : ' einhalb')), v = voice(); u.lang = { en: 'en-GB', it: 'it-IT', de: 'de-DE' }[L]; if (v) u.voice = v; u.rate = .95; synth.speak(u); }, 450); }

/* ---------- changing a setting */
function set(id, v, quiet) {
  const key = { bobbin: 'bob', thread: 'thr' }[id] || id; if (S[key] === v) return;
  if (id === 'bobbin' && !S.cover) { say('bobbin', [t.m.bobNo, t.m.nothing, t.m.bobCover]); return; }
  S[key] = v;
  let extra = '';
  if (id === 'cloth') { run.pts = []; run.n = 0; }
  if ((id === 'table' && !v || id === 'cover' && v) && S.cloth !== 'none') { S.cloth = 'none'; run.pts = []; extra = ' ' + t.clothAway; }
  if (id === 'cover' && v && S.table) { S.table = 0; extra += ' ' + t.tableAway; }
  if (id === 'table' && v && S.cover) { S.cover = 0; extra += ' ' + t.coverShut; }
  if (id === 'wind' && v && S.fill >= 1) S.fill = 0;
  if ((id === 'plug' || id === 'power') && !v) stop(true);
  if (!quiet) { const r = t.m[id](facts()); r[1] += extra; say(id, r); }
  if (id === 'pat' || id === 'len' || id === 'rev') { run.x1 = needleX(run.i); if (cos(run.th) > 0) run.x = run.x1; }
  after();
}
const toggle = id => set(id, id === 'bobbin' ? (S.bob ? 0 : 1) : S[id] ? 0 : 1);
function after() { drawTool(); drawSeam(); drawParts(); drawSew(); check(); wake(); }
function pickPart(id, fly = true) { const same = sel === id; sel = id; if (!same || !said || said.id !== id) { said = { id, what: t.w[id] }; drawCard(); talk(said.what); } drawTool(); drawParts(); if (fly) look(id); marks(); wake(); }

/* ---------- running */
function go() { if (run.on) return; run.on = true; run.goal = null; drawSew(); say('pedal'); sel = 'pedal'; drawTool(); drawParts(); marks(); wake(); }
function stop(quiet) { if (!run.on) return; run.on = false; drawSew(); if (!quiet) say('pedalOff'); check(); wake(); }
function byHand(half = 1) { stop(true); if (S.wind) { run.wheel = (run.wheel || 0) + half * PI; sel = 'wheel'; say('wheel'); wake(); return; } run.goal = (run.goal ?? floor(run.th / PI + .02) * PI) + half * PI; sel = 'wheel'; run.byHand = 1; wake(); if (calm.matches || !m) { turn(run.goal - run.th, 1); run.goal = null; handDone(); } }
function handDone() { run.byHand = 0; sel = 'wheel'; say('wheel'); after(); marks(); }
function turn(d, hand) { // the shaft moves on by d; once per round the needle makes a hole
  run.wheel = (run.wheel || 0) + d;
  if (S.wind) { if (!hand) { const was = S.fill; S.fill = min(1, S.fill + d / (2 * PI) * .05); if (was < 1 && S.fill === 1) say('pedal'); run.spin = (run.spin || 0) + d * 3.8; } return; }
  let left = d; while (left > 1e-6) { const q = min(left, .35), a = run.th, b = a + q; run.th = b; left -= q; if (floor((b - PI) / (2 * PI)) !== floor((a - PI) / (2 * PI))) down(hand); feed(); }
}
function down(hand) { // the needle goes into the cloth once
  run.k++; run.fed += run.dz; run.x = run.x1;
  if (sews()) { run.pts.push([run.x, run.fed]); if (run.pts.length > 600) run.pts.shift(); run.n++; if (run.dz < 0) run.back++; else run.fwd++; if (hand) run.hand++; }
  run.dz = S.cloth !== 'none' && S.foot ? step(run.i) : 0; run.i++; run.x1 = needleX(run.i); $('count') && ($('count').textContent = t.stitches(run.n)); check();
}
function feed() { const f = ((run.th - PI) % (2 * PI) + 2 * PI) % (2 * PI) / PI * 180; run.p = f < 105 ? 0 : f > 255 ? 1 : (1 - cos((f - 105) / 150 * PI)) / 2; }

/* ---------- jobs, one step at a time */
const upp = () => cos(run.th) > .8 && run.goal === null, dwn = () => cos(run.th) < -.55 && run.goal === null, still = () => !run.on, since = k => run[k] - (job?.at?.[k] ?? 0);
const JOBS = {
  thread: { from: { power: 1, thr: 0, foot: 1, cloth: 'none' }, s: [['power', () => !S.power], ['wheel', upp], ['foot', () => !S.foot], ['thread', () => S.thr >= 1], ['thread', () => S.thr >= 2], ['thread', () => S.thr >= 3], ['thread', () => S.thr >= 4], ['thread', () => S.thr >= 5], ['foot', () => S.foot]] },
  wind: { from: { power: 0, fill: 0, wind: 0, cloth: 'none' }, s: [['power', () => S.power], ['wind', () => S.wind], ['pedal', () => S.fill >= 1], ['pedal', still], ['wind', () => !S.wind]] },
  bobbin: { from: { bob: 0, cover: 0, table: 1, power: 1, cloth: 'none', foot: 1 }, down: 1, s: [['power', () => !S.power], ['wheel', upp], ['foot', () => !S.foot], ['table', () => !S.table], ['cover', () => S.cover], ['bobbin', () => S.bob], ['cover', () => !S.cover], ['table', () => S.table], ['wheel', () => since('k') >= 1 && upp()]] },
  seam: { from: { power: 0, pat: 'C', len: 1, cloth: 'none', foot: 1 }, s: [['power', () => S.power], ['pat', () => S.pat === 'A'], ['len', () => S.len === 2.5], ['foot', () => !S.foot], ['cloth', () => S.cloth === 'cotton'], ['wheel', dwn], ['foot', () => S.foot], ['pedal', () => since('fwd') >= 3], ['rev', () => S.rev], ['pedal', () => since('back') >= 3], ['rev', () => !S.rev], ['pedal', () => since('fwd') >= 10], ['rev', () => S.rev], ['pedal', () => since('back') >= 3], ['rev', () => !S.rev], ['pedal', still], ['wheel', upp], ['foot', () => !S.foot]] },
  zig: { from: { pat: 'A', len: 2.5, cloth: 'cotton', foot: 1 }, down: 1, s: [['wheel', upp], ['pat', () => S.pat === 'C'], ['len', () => S.len === 1], ['pedal', () => since('n') >= 12], ['pedal', still]] },
  stretch: { from: { pat: 'C', len: 1, cloth: 'none', foot: 1 }, s: [['pat', () => S.pat === 'A'], ['len', () => S.len === 'S'], ['foot', () => !S.foot], ['cloth', () => S.cloth === 'jersey'], ['foot', () => S.foot], ['pedal', () => since('n') >= 12], ['pedal', still]] }
};
function startJob(k) { stop(true); S = { ...FRESH, ...JOBS[k].from }; Object.assign(run, { th: JOBS[k].down ? PI : 0, goal: null, n: 0, fwd: 0, back: 0, k: 0, hand: 0, fed: 0, i: 0, dz: 0, p: 0, pts: [] }); run.x = run.x1 = needleX(0); job = { k, i: 0 }; begin(); drawJobs(); $('panel').scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); }
function begin() { job.at = { n: run.n, fwd: run.fwd, back: run.back, k: run.k, hand: run.hand }; drawJob(); const id = JOBS[job.k].s[job.i]?.[0]; if (id) { sel = id; said = said?.msg ? said : { id, what: t.w[id] }; drawCard(); look(id === 'pedal' ? (job.k === 'wind' ? 'wind' : 'needle') : id === 'rev' && run.on ? 'needle' : id); } after(); marks(); }
function check() { if (!job || job.busy) return; const s = JOBS[job.k].s; if (job.i >= s.length || !s[job.i][1]()) return; job.busy = 1; job.i++; setTimeout(() => { if (!job) return; job.busy = 0; talk(job.i < s.length ? t.t[job.k][1][job.i] : t.done); begin(); check(); }, calm.matches ? 0 : 500); drawJob(); }
function drawJob() {
  const b = $('job'), open = b.querySelector('details')?.open && job?.i, c = $('card'), tool = $('tool'); b.hidden = !job; if (job ? tool.nextElementSibling !== c : c.nextElementSibling !== tool) job ? c.before(tool) : c.after(tool); if (!job) return; const [name, st] = t.t[job.k], n = st.length, i = job.i, end = i >= n;
  b.innerHTML = `<div class="row"><h2>${esc(name)}</h2><span>${esc(end ? '' : t.step(i + 1, n))}</span></div><div class="bar"><i style="width:${i / n * 100}%"></i></div><p class="big">${esc(end ? t.done : st[i])}</p><div class="seg">${end ? `<button id="again">${esc(t.again)}</button>` : `<button id="where">${esc(t.show)}</button>`}<button class="ghost" id="leave">${esc(t.stop)}</button></div><details ${end || open ? "open" : ""}><summary>${esc(t.steps)}</summary><ol>${st.map((x, k) => `<li class="${k < i ? 'ok' : k === i ? 'now' : ''}">${esc(x)}</li>`).join('')}</ol></details>`;
  if ($('again')) $('again').onclick = () => startJob(job.k); if ($('where')) $('where').onclick = () => { pickPart(JOBS[job.k].s[job.i][0]); $('tool').scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); }; $('leave').onclick = () => { job = null; drawJob(); drawJobs(); };
}

/* ---------- the panel */
const seg = (id, list, now) => `<div class="seg" data-set="${id}">${list.map(([v, n]) => `<button data-v="${esc(v)}" aria-pressed="${String(v) === String(now)}">${esc(n)}</button>`).join('')}</div>`;
const two = (id, now = S[id]) => seg(id, [[0, t.o[id][0]], [1, t.o[id][1]]], now);
const patName = p => p[0] === 'B' && p.length > 1 ? t.bh(p[1]) : p, lenName = () => S.len === 'S' ? 'S' : num(S.len);
function drawTool() {
  const e = $('tool'), f = document.activeElement?.closest?.('#tool [data-v]'), was = f && [f.parentNode.dataset.set, f.dataset.v], id = sel; let h = '';
  if (id === 'pat') h = `${seg('pat', PAT.slice(3).map(p => [p, p]), S.pat)}<p class="lab">${esc(t.bhName)}</p>${seg('pat', PAT.slice(0, 3).map(p => [p, t.bh(p[1])]), S.pat)}<p>${esc(facts().st)}</p>`;
  else if (id === 'len') h = seg('len', LENS.map(v => [v, v === 'S' ? 'S' : num(v)]), S.len) + `<p>${esc(t.lenHint)}</p>`;
  else if (id === 'tens') h = seg('tens', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(v => [v, v]), S.tens);
  else if (id === 'cloth') h = seg('cloth', Object.entries(t.o.cloth), S.cloth);
  else if (id === 'wheel') h = `<div class="seg"><button data-hand="1">${esc(t.half)}</button><button data-hand="2">${esc(t.full)}</button></div>`;
  else if (id === 'pedal') h = `<p>${esc(t.runHint)}</p><p class="lab">${esc(t.speed)}</p>${seg('speed', t.speeds.map((n, i) => [i, n]), S.speed)}`;
  else if (id === 'thread') h = `<ol class="guides">${t.guides.map((g, k) => `<li class="${k < S.thr ? 'ok' : k === S.thr ? 'now' : ''}">${esc(g)}</li>`).join('')}</ol><div class="seg">${S.thr < 5 ? `<button id="next">${esc(t.nextGuide)}</button>` : ''}${S.thr ? `<button class="ghost" id="unthread">${esc(t.unthread)}</button>` : ''}</div>`;
  else if (id === 'bobbin') h = two('bobbin', S.bob);
  else if (t.o[id]) h = two(id);
  e.innerHTML = h; if (was) e.querySelector(`[data-set="${was[0]}"] [data-v="${was[1]}"]`)?.focus({ preventScroll: true });
  if ($('next')) $('next').onclick = () => set('thread', S.thr + 1); if ($('unthread')) $('unthread').onclick = () => set('thread', 0);
}
const cast = (id, v) => v === 'S' || id === 'pat' || id === 'cloth' ? v : +v;
document.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (b) { const id = b.parentNode.dataset.set, v = cast(id, b.dataset.v); if (id === 'speed') { S.speed = v; drawTool(); drawSpeed(); wake(); } else set(id, v); return; } const h = e.target.closest('[data-hand]'); if (h) byHand(+h.dataset.hand); const p = e.target.closest('[data-part]'); if (p) pickPart(p.dataset.part); });
const word = id => ({ pat: patName(S.pat), len: lenName(), tens: S.tens, cloth: t.o.cloth[S.cloth], thread: S.thr >= 5 ? t.o.thread[1] : t.o.thread[0], bobbin: t.o.bobbin[S.bob] })[id] ?? t.o[id]?.[S[id]];
function drawParts() { const b = $('parts'), f = document.activeElement?.dataset?.part; b.innerHTML = `<h2>${esc(t.parts)}</h2><div class="seg">${IDS.map(id => `<button data-part="${id}" aria-current="${id === sel}">${esc(t.p[id])}${word(id) === undefined ? '' : `: <b>${esc(word(id))}</b>`}</button>`).join('')}</div>`; if (f) b.querySelector(`[data-part="${f}"]`)?.focus({ preventScroll: true }); }
function drawJobs() { $('jobs').innerHTML = `<h2>${esc(t.tasks)}</h2><p>${esc(t.tasksLead)}</p><div class="seg">${Object.keys(JOBS).map(k => `<button data-job="${k}" aria-pressed="${job?.k === k}">${esc(t.t[k][0])}</button>`).join('')}</div>`; $('jobs').querySelectorAll('[data-job]').forEach(b => b.onclick = () => startJob(b.dataset.job)); }
function drawSpeed() { $('speed').setAttribute('aria-label', t.speed); $('speed').dataset.set = 'speed'; $('speed').innerHTML = t.speeds.map((n, i) => `<button data-v="${i}" aria-pressed="${S.speed === i}">${esc(n)}</button>`).join(''); }
function drawSew() { $('run').setAttribute('aria-pressed', run.on); $('run').textContent = run.on ? t.runOn : t.run; $('back').setAttribute('aria-pressed', !!S.rev); $('back').textContent = S.rev ? t.backOn : t.backHold; }
function drawFoot() { $('foot').innerHTML = `<label class="tick"><input type="checkbox" id="names" ${names ? 'checked' : ''}>${esc(t.names)}</label>${synth ? `<label class="tick"><input type="checkbox" id="aloud" ${aloud ? 'checked' : ''}>${esc(t.read)}</label>` : ''}<div><button id="reset">${esc(t.reset)}</button></div><small>${esc(t.note)}</small>`; $('names').onchange = e => { names = e.target.checked; $('spots').classList.toggle('names', names); keep.set('names', names ? 1 : ''); }; if ($('aloud')) $('aloud').onchange = e => { aloud = e.target.checked; keep.set('aloud', aloud ? 1 : ''); if (aloud) talk(said ? said.what || said.msg.join(' ') : t.hello.join(' ')); else synth.cancel(); }; $('reset').onclick = () => { stop(true); S = { ...FRESH }; job = null; said = null; sel = ''; Object.assign(run, { th: 0, goal: null, n: 0, fwd: 0, back: 0, k: 0, hand: 0, fed: 0, i: 0, x: 0, x1: 0, dz: 0, p: 0, pts: [] }); all(); look('all'); wake(); }; }

/* the seam in the panel: from above, and cut open */
function drawSeam() {
  const b = $('seam'), Wd = 370, k = 9; let h = `<div class="row"><h2>${esc(t.seam)}</h2></div>`;
  if (S.cloth === 'none') { b.innerHTML = h + `<p>${esc(t.nothing)}</p>`; return; }
  const col = { cotton: 'light-dark(#d9e6f2,#4b5d70)', thin: 'light-dark(#f3ece6,#6a5f5b)', jersey: 'light-dark(#e3ddf0,#57506a)', denim: 'light-dark(#9fb3cf,#34445e)' }[S.cloth], P = [], l = stretch() ? 2.5 : S.len; let z = 0;
  for (let i = 0; i < 160; i++) { P.push([z, hole(S.pat, stretch(), i)[0]]); z += hole(S.pat, stretch(), i)[1] * l * k * (S.rev ? -1 : 1); if (abs(z) > Wd - 70) break; }
  const flip = S.rev ? -1 : 1, X = p => (flip > 0 ? 30 : Wd - 30) + p[0], Y = p => 58 - p[1] * 24, ink = 'var(--ink)', red = 'var(--thread)';
  let a = `<svg viewBox="0 0 ${Wd} 122" role="img" aria-label="${esc(t.above)}"><rect width="${Wd}" height="122" fill="${col}"/><text x="14" y="116" style="fill:${ink}">${esc(t.above)}</text>`;
  if (!l || P.length < 2 || S.pat === 'B2') { a += `<path d="M${X(P[0]) - 1} ${Y([0, -1])}V${Y([0, 1])}M${X(P[0]) + 3} ${Y([0, -1])}V${Y([0, 1])}" stroke="${red}" stroke-width="4"/>`; }
  else { for (let q = 0; q < P.length - 1; q++) { const [x1, y1, x2, y2] = [X(P[q]), Y(P[q]), X(P[q + 1]), Y(P[q + 1])], o = hole(S.pat, stretch(), q)[1] < 0 ? 2.2 : 0; a += `<path d="M${x1.toFixed(1)} ${(y1 + o).toFixed(1)}L${x2.toFixed(1)} ${(y2 + o).toFixed(1)}" stroke="${red}" stroke-width="3.6" stroke-linecap="round" opacity=".9"/>`; } a += P.map(p => `<circle cx="${X(p).toFixed(1)}" cy="${Y(p).toFixed(1)}" r="${S.tens > 6 ? 2.6 : 1.6}" fill="${S.tens > 6 ? 'var(--blue)' : ink}"/>`).join(''); }
  a += `<path d="${S.rev ? `M${Wd - 14} 18H${Wd - 64}M${Wd - 54} 10l-10 8l10 8` : `M${Wd - 64} 18H${Wd - 14}M${Wd - 24} 10l10 8l-10 8`}" stroke="${ink}" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/><text x="${Wd - 72}" y="23" text-anchor="end" style="fill:${ink}">${esc(S.rev ? t.back : t.forw)}</text></svg>`;
  const lock = 62 + (4 - S.tens) * 5, top = 40, bot = 84, d = max(16, min(52, l * 11)), H = []; for (let x = 40; x <= Wd - 16; x += d) H.push(x); if (!l) H.length = 1;
  let r = `M14 ${top}`, u = `M14 ${bot}`; for (const x of H) { r += `H${x - 3}Q${x - 1} ${lock - 1} ${x} ${lock}Q${x + 1} ${lock - 1} ${x + 3} ${top}`; u += `H${x - 3}Q${x - 1} ${lock + 1} ${x} ${lock}Q${x + 1} ${lock + 1} ${x + 3} ${bot}`; } if (l) { r += `H${Wd - 14}`; u += `H${Wd - 14}`; }
  const c = `<svg viewBox="0 0 ${Wd} 124" role="img" aria-label="${esc(t.cut)}"><rect y="42" width="${Wd}" height="19" fill="${col}"/><rect y="63" width="${Wd}" height="19" fill="${col}"/><path d="${r}" stroke="var(--thread)" stroke-width="3" fill="none"/><path d="${u}" stroke="var(--blue)" stroke-width="3" fill="none"/>${abs(S.tens - 4) > 1 ? H.map(x => `<circle cx="${x}" cy="${lock}" r="3.4" fill="${S.tens > 4 ? 'var(--blue)' : 'var(--thread)'}"/>`).join('') : ''}<text x="14" y="${S.tens > 7 ? 16 : 24}" style="fill:var(--thread)">${esc(t.topT)}</text><text x="14" y="${S.tens < 1 ? 118 : 112}" style="fill:var(--blue)">${esc(t.botT)}</text><text x="${Wd - 14}" y="24" text-anchor="end">${esc(t.cut)}</text></svg>`;
  const why = S.thr < 5 ? t.noThread : !S.bob ? t.noBob : S.wind ? t.winding : '';
  b.innerHTML = `${h}<div id="pics">${a}${c}</div>${why ? `<p class="warn">${esc(why)}</p>` : ''}<div class="row"><span id="count">${esc(t.stitches(run.n))}</span>${run.n ? `<button id="fresh">${esc(t.newCloth)}</button>` : ''}</div>`; if ($('fresh')) $('fresh').onclick = () => { run.pts = []; run.n = 0; if (job) job.at = { ...job.at, n: 0 }; drawSeam(); wake(); };
}
function words() { t = T[L]; HTML.lang = L; if (BASE) { document.title = t.title; $('home').href = BASE.replace(/millepunti\/$/, '') + ADDR[L]; $('home').title = t.home; $('home').setAttribute('aria-label', t.home); } $('title').textContent = t.title; $('lead').textContent = t.lead; $('wait').textContent = t.load; $('langs').setAttribute('aria-label', t.lang); $('langs').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === L)); drawSew(); $('run').title = t.runHint; $('turn').textContent = t.turn; $('views').innerHTML = Object.entries(t.views).map(([k, n]) => `<button data-view="${k}">${esc(n)}</button>`).join(''); $('views').querySelectorAll('button').forEach(b => b.onclick = () => look(b.dataset.view)); }
function all() { words(); if (said) said = said.what || !t.m[said.id] ? { id: said.id, what: t.w[said.id] } : { id: said.id, msg: t.m[said.id](facts()) }; drawCard(); drawTool(); drawSeam(); drawParts(); drawJob(); drawJobs(); drawSpeed(); drawFoot(); if (gl) { gl.spots(); marks(); } }
$('langs').querySelectorAll('button').forEach(b => b.onclick = () => { L = b.dataset.l; keep.set('lang', L); if (BASE) history.replaceState(null, '', BASE + ADDR[L]); synth?.cancel(); all(); wake(); });

/* foot control button: hold it, or tap to start and tap to stop */
{ const k = $('run'); let at = 0, was = false; k.addEventListener('pointerdown', e => { if (e.button) return; at = performance.now(); was = run.on; k.setPointerCapture?.(e.pointerId); if (!was) go(); }); k.addEventListener('pointerup', () => { if (was || performance.now() - at > 320) stop(); }); k.addEventListener('pointercancel', () => stop()); k.addEventListener('click', e => { if (e.detail === 0) run.on ? stop() : go(); }); k.addEventListener('contextmenu', e => e.preventDefault()); }
$('turn').onclick = () => byHand(1);
$('back').onclick = () => { if (sel !== 'rev') pickPart('rev', !run.on); toggle('rev'); };
document.addEventListener('visibilitychange', () => document.hidden && stop(true));

/* ---------- 3D */
let wake = () => { if (!m && (run.on || run.goal !== null)) soon(); }, look = () => { }, marks = () => { }, shot = () => '';
let slow = 0; const soon = () => { if (slow) return; slow = setInterval(() => { if (m || !run.on) { clearInterval(slow); slow = 0; return; } if (ready()) turn([.6, 1, 1.6][S.speed]); check(); }, 60); }; // without 3D the machine still counts its stitches
async function three() {
  const THREE = await import('three'), { OrbitControls } = await import('three/addons/controls/OrbitControls.js'), { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'), { build, PLATE, DIAL_Y, TENS } = await import('./machine.js');
  await Promise.race([document.fonts.load('700 40px Figtree'), new Promise(r => setTimeout(r, 3000))]).catch(() => { });
  const cv = $('view'), R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: /[?&]shot/.test(location.search) }); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NeutralToneMapping;
  const sc = new THREE.Scene(), pm = new THREE.PMREMGenerator(R); sc.environment = pm.fromScene(new RoomEnvironment(), .04).texture; sc.environmentIntensity = .55;
  const sun = new THREE.DirectionalLight('#fff3e2', 2); sun.position.set(-6, 11, 9); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 34 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .03; sc.add(sun, new THREE.HemisphereLight('#fff', '#c9a08c', .55)); const fill = new THREE.DirectionalLight('#fff', .7); sc.add(fill);
  const cam = new THREE.PerspectiveCamera(28, 1.5, .3, 90), V = (x, y, z) => new THREE.Vector3(x, y, z); m = build(sc); const G = m.G;
  const oc = new OrbitControls(cam, cv); Object.assign(oc, { enableDamping: !calm.matches, dampingFactor: .12, minDistance: 3, maxDistance: 45, maxPolarAngle: 1.62, zoomSpeed: .8 }); oc.addEventListener('start', () => { fly = null; }); oc.addEventListener('change', () => wake());

  // cloth pictures
  const tile = (w, draw) => { const c = document.createElement('canvas'); c.width = c.height = w; draw(c.getContext('2d'), w); return c; };
  const tiles = { cotton: tile(48, (c, w) => { c.fillStyle = '#eef3f8'; c.fillRect(0, 0, w, w); c.fillStyle = '#a9c4dd88'; c.fillRect(0, 0, w / 2, w); c.fillRect(0, 0, w, w / 2); }), thin: tile(64, (c, w) => { c.fillStyle = '#fbf6f1'; c.fillRect(0, 0, w, w); c.fillStyle = '#e3bfc6'; for (const [x, y] of [[16, 16], [48, 48]]) { c.beginPath(); c.arc(x, y, 4, 0, 7); c.fill(); } }), jersey: tile(32, (c, w) => { c.fillStyle = '#ece6f6'; c.fillRect(0, 0, w, w); c.strokeStyle = '#c9bde0'; c.lineWidth = 2; for (let x = 0; x <= w; x += 8) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 4, w / 2); c.lineTo(x, w); c.stroke(); } }), denim: tile(32, (c, w) => { c.fillStyle = '#5d7aa6'; c.fillRect(0, 0, w, w); c.strokeStyle = '#8aa3c8'; c.lineWidth = 2; for (let i = -w; i < w * 2; i += 6) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + w, w); c.stroke(); } }) };
  const cc = m.clothMat.userData.canvas, cx = cc.getContext('2d'), U = 160, fed = () => run.fed + run.dz * (run.p || 0), CX = m.cloth.position.x, NX = NEEDLE.x; let drawn = '';
  function paint() { const f = fed(), key = S.cloth + f.toFixed(4) + run.pts.length + S.tens; if (key === drawn || S.cloth === 'none') return; drawn = key; const T0 = tiles[S.cloth], off = ((-f * U) % T0.width + T0.width) % T0.width; cx.setTransform(1, 0, 0, 1, 0, off - T0.width); cx.fillStyle = cx.createPattern(T0, 'repeat'); cx.fillRect(0, 0, cc.width, cc.height + T0.width * 2); cx.setTransform(1, 0, 0, 1, 0, 0);
    const X = p => (NX - CX + p[0] + m.CW / 2) * U, Y = p => (NEEDLE.z + m.CL / 2 + p[1] - f) * U, dark = S.cloth === 'denim'; cx.lineCap = 'round'; for (let i = 0; i < run.pts.length; i++) { const p = run.pts[i], q = run.pts[i + 1], y = Y(p); if (y < -40 || y > cc.height + 40) continue; if (q) { cx.strokeStyle = dark ? '#ff6a63' : '#c4161f'; cx.lineWidth = 4.2; cx.beginPath(); cx.moveTo(X(p), y); cx.lineTo(X(q), Y(q)); cx.stroke(); } }
    for (const p of run.pts) { const y = Y(p); if (y < -9 || y > cc.height + 9) continue; cx.fillStyle = S.tens > 6 ? '#1f5fa8' : '#3a1013'; cx.beginPath(); cx.arc(X(p), y, S.tens > 6 ? 2.6 : 1.6, 0, 7); cx.fill(); } m.clothMat.map.needsUpdate = true; }

  // where every moving part wants to be, and where it is now
  const idx = (list, v) => max(0, list.indexOf(v));
  const goal = () => ({ pat: idx(PAT, S.pat), len: idx(LENS, S.len), rev: S.rev, tens: S.tens, foot: S.foot ? 0 : 1, wind: S.wind, cover: S.cover, bob: S.bob, table: S.table, plug: S.plug ? 0 : 1, power: S.power, pedal: run.on ? [.4, .7, 1][S.speed] : 0, light: S.power && S.plug ? 1 : 0, thick: { none: 0, cotton: .02, thin: .008, jersey: .025, denim: .04 }[S.cloth] }), now = goal();
  function pose() {
    m.patD.rotation.z = now.pat * STEP; m.lenD.rotation.z = now.len * STEP; m.rev.position.z = D - .07 * now.rev; m.tens.rotation.x = -(now.tens + .5) / 10 * 2 * PI;
    m.lever.rotation.x = .5 * now.foot; m.ft.position.y = PLATE + .005 + now.thick * 2 + .42 * now.foot; m.wind.position.x = 3.62 + .36 * now.wind; m.b2.g.rotation.z = run.spin || 0; const w = .07 + .13 * S.fill; m.b2.yarn.scale.set(w, w, 1);
    m.cover.rotation.x = now.cover * 1.25; m.bcase.position.z = .62 + .95 * (1 - now.bob); m.bcase.visible = now.bob > .02 || S.cover; m.ext.position.x = -6.5 * (1 - now.table); m.ext.visible = now.table > .01; G.tableOn(S.table);
    m.wheel.rotation.x = run.wheel || 0; m.plug.position.x = now.plug * 1.05; m.swr.rotation.y = now.power ? -.22 : .22; m.pt.rotation.x = .1 * now.pedal; m.lamp.material.emissiveIntensity = now.light * 1.6; m.glow.intensity = now.light * 3;
    const th = run.th, nx = NX + run.x + (run.x1 - run.x) * (run.p || 0), ny = BED + .44 - .42 * (1 - cos(th)), ty = 6.85 + .5 * cos(th - .7); m.nd.position.set(nx, ny, NEEDLE.z); m.take.position.y = ty; const lift = max(0, cos(th)); m.feed.position.y = BED + .012 + .03 * lift - .05 * (1 - lift); m.feed.position.z = -(run.dz || 0) * 2 * sin(th);
    const cl = S.cloth !== 'none'; m.cloth.visible = cl; if (cl) { m.cloth.position.y = PLATE + .02 + now.thick; m.layers[1].position.y = now.thick + .012; paint(); }
    let red; if (S.wind) red = [...m.windPath(m.wind.position.x), V(m.wind.position.x - w * .2, G.TOP + .3, -.35)]; else { red = m.topPath(S.thr, ny, nx, ty); if (S.thr >= 5) { red.push(V(nx, ny + .05, NEEDLE.z + .03), V(nx, ny + .05, NEEDLE.z - .03)); const last = run.pts.at(-1), y = cl ? m.cloth.position.y + now.thick + .02 : BED + .05; if (cl && last) red.push(V(NX + last[0], y, max(NEEDLE.z + last[1] - fed(), -1.4))); else red.push(V(nx - .02, y, NEEDLE.z - .25), V(nx - .05, y, -1)); } }
    m.redT.set(red); m.arrow.visible = sel === 'wheel' || !!run.byHand;
  }
  // camera
  const VIEW = { card: [11.9, 8.65, 19.35, .35, 3.75, 0], share: [-.9, 8.2, 24.5, -4.6, 3.7, 0], /* these two only for the pictures on the homepage and in shared links */ all: [4.5, 7.6, 19.5, .3, 3.8, 0], needle: [-5.8, 6.6, 6.8, -2.6, 3.3, .3], left: [-15, 6.5, 6, -2.4, 4, 0], back: [-5, 8.4, -17.5, -.2, 3.8, 0], right: [15, 6.4, 6, 3.5, 3.6, 0], top: [.4, 19.5, 5.5, .2, 4, 0],
    pat: [-.9, 6.4, 7.6, -.3, 5.6, .8], len: [1.4, 6.4, 7.6, .9, 5.6, .8], rev: [5.6, 3.8, 8.6, 2.9, 2.8, 1], tens: [-5.4, 7.4, 6.6, -3.2, 6.0, 1.2], foot: [-6.6, 6.8, -6.6, -2.6, 4.1, -1], cloth: [-5.8, 6.6, 6.8, -2.6, 3.3, .3], wheel: [14, 7.2, 7.5, 4, 5, 0], thread: [-8.5, 10.5, 12.5, -1.0, 6, 0], wind: [6.5, 11.5, 7.5, 3.4, 7.4, -.3], table: [-9, 5.5, 10, -2.6, 1.6, .6], cover: [-6.4, 3.4, 8.2, -2.6, 1.8, .8], bobbin: [-6.4, 3.4, 8.2, -2.6, 1.8, .8], pedal: [12.5, 6.4, 14, 6.2, .6, 2.4], power: [13, 4.2, 2.6, 4.9, 1.4, -.9], plug: [13, 4.2, -1.8, 4.9, 1.4, -1.3] };
  let fly = null, Wv = 1, Hv = 1; const wide = () => max(1, 1.36 / (Wv / Hv));
  look = id => { const v = VIEW[id]; if (!v) return; const to = V(v[3], v[4], v[5]), at = V(v[0], v[1], v[2]).sub(to).multiplyScalar(wide()).add(to); if (calm.matches) { cam.position.copy(at); oc.target.copy(to); oc.update(); wake(); return; } const s0 = new THREE.Spherical().setFromVector3(cam.position.clone().sub(oc.target)), s1 = new THREE.Spherical().setFromVector3(at.clone().sub(to)); while (s1.theta - s0.theta > PI) s1.theta -= 2 * PI; while (s1.theta - s0.theta < -PI) s1.theta += 2 * PI; fly = { t: 0, s0, s1, a: oc.target.clone(), b: to }; wake(); };
  // finger targets
  const spot = {}, at = { pat: () => V(-.9, DIAL_Y, D + .42), len: () => V(1.3, DIAL_Y, D + .42), rev: () => V(3.0, 2.7, D + .25), tens: () => V(TENS.x, TENS.y, D + .08), foot: () => m.lever.localToWorld(V(0, .1, -.7)), cloth: () => S.cloth === 'none' ? V(-1.9, BED + .06, .9) : V(-1.5, BED + .14, .6), wheel: () => V(WHEEL.x + .25, WHEEL.y + .55, .6), thread: () => m.take.localToWorld(V(0, 0, .3)), wind: () => m.wind.localToWorld(V(0, .45, 0)), table: () => V(-3.5, 1.4, D + .02), cover: () => V(NEEDLE.x, BED - .7, 1.0), bobbin: () => m.bcase.localToWorld(V(0, 0, .2)), pedal: () => m.pt.localToWorld(V(0, .15, 1.1)), power: () => V(5.02, 1.42, -.8), plug: () => V(5.3 + now.plug * 1.05, 1.42, -1.42) };
  function spots() { const box = $('spots'); box.innerHTML = ''; for (const id of IDS) { const b = document.createElement('button'); b.className = 'spot'; b.innerHTML = '<span></span>'; b.firstChild.textContent = t.p[id]; b.setAttribute('aria-label', t.p[id]); b.onclick = () => tap(id); box.append(b); spot[id] = b; } box.classList.toggle('names', names); }
  const p2 = v => { const q = v.clone().project(cam); return [(q.x + 1) / 2 * Wv, (1 - q.y) / 2 * Hv, q.z]; }, eye = () => cam.position.toArray();
  function place() { for (const id of IDS) { const w = at[id](), [x, y, z] = p2(w), b = spot[id]; const off = z > 1 || x < 8 || x > Wv - 8 || y < 8 || y > Hv - 50 || (id === 'cover' && S.table) || (id === 'bobbin' && !S.cover) || (id !== 'table' && id !== 'bobbin' && id !== 'cover' && G.hidden(eye(), w.toArray())); b.hidden = off; if (!off) b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; } }
  marks = () => { for (const id of IDS) spot[id]?.setAttribute('aria-current', id === sel); };
  gl = { spots, look };
  // a still picture for the homepage card and for shared links: ?shot in the address keeps the pixels readable
  shot = ({ view = 'card', w = 860, h = 820, wood = false, bg = '', title = '' } = {}) => {
    const keepW = Wv, keepH = Hv, was = [m.wood.visible, m.pedal.visible, m.cord.visible, m.plug.children[1].visible]; m.wood.visible = m.pedal.visible = m.cord.visible = wood; m.plug.children[1].visible = wood;
    Wv = w; Hv = h; R.setPixelRatio(1); R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); const v = Array.isArray(view) ? view : VIEW[view]; oc.target.set(v[3], v[4], v[5]); cam.position.set(v[0], v[1], v[2]); cam.lookAt(oc.target); pose(); R.render(sc, cam);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); if (bg) { x.fillStyle = bg; x.fillRect(0, 0, w, h); } x.drawImage(cv, 0, 0, w, h);
    if (title) { x.fillStyle = '#7c1220'; x.font = '400 92px Damion'; x.textBaseline = 'alphabetic'; title.split('\n').forEach((l, i) => x.fillText(l, 56, 190 + i * 104)); }
    for (const id of IDS) { const p = at[id](), [px, py, pz] = p2(p); if (pz > 1 || (id === 'cover' && S.table) || (id === 'bobbin' && !S.cover) || (id === 'pedal' && !wood) || (id !== 'table' && G.hidden(eye(), p.toArray()))) continue; x.beginPath(); x.arc(px, py, 6.5, 0, 7); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 4; x.strokeStyle = '#c4161f'; x.stroke(); }
    [m.wood.visible, m.pedal.visible, m.cord.visible, m.plug.children[1].visible] = was; Wv = keepW; Hv = keepH; size(); wake(); return c.toDataURL('image/png');
  };

  // touching the machine itself
  const FLIP = { foot: 1, rev: 1, wind: 1, table: 1, cover: 1, bobbin: 1, power: 1, plug: 1 }; const ray = new THREE.Raycaster(), hit = (x, y) => { ray.setFromCamera(new THREE.Vector2(x / Wv * 2 - 1, 1 - y / Hv * 2), cam); for (const h of ray.intersectObjects(m.pick, false)) { if (!h.object.visible && h.object.geometry.type !== 'SphereGeometry') continue; if (h.object.userData.id === 'cloth' && S.cloth === 'none' && m.layers.includes(h.object)) continue; if (!G.hidden(eye(), h.point.toArray())) return { id: h.object.userData.id, p: h.point }; } return null; };
  const next = (list, v, d = 1) => list[(list.indexOf(v) + d + list.length) % list.length];
  function tap(id) {
    const first = sel !== id; pickPart(id);
    if (FLIP[id]) toggle(id); else if (!first && id === 'pat') set('pat', next(PAT, S.pat)); else if (!first && id === 'len') set('len', next(LENS, S.len)); else if (!first && id === 'tens') set('tens', (S.tens + 1) % 10); else if (id === 'thread' && S.thr < 5) set('thread', S.thr + 1);
  }
  let grab = null; const xy = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', e => { if (!e.isPrimary || e.button) return; const [x, y] = xy(e), h = hit(x, y); grab = { x, y, lx: x, ly: y, id: h?.id, p: h?.p, moved: false, v: S[h?.id], th: run.th }; if (h && ['pat', 'len', 'tens', 'wheel', 'pedal'].includes(h.id)) { oc.enabled = false; grab.drag = 1; cv.setPointerCapture(e.pointerId); if (h.id === 'wheel') { stop(true); run.goal = null; } if (h.id === 'pedal') { grab.moved = true; pickPart('pedal', false); go(); } } }, true);
  cv.addEventListener('pointermove', e => { const [x, y] = xy(e); if (!grab) { if (e.pointerType === 'mouse') cv.style.cursor = hit(x, y) ? 'pointer' : 'grab'; return; } if (!grab.moved && Math.hypot(x - grab.x, y - grab.y) < 6) return; if (!grab.moved) { grab.moved = true; if (grab.drag && grab.id !== sel) pickPart(grab.id, false); } if (!grab.drag) return; const g = grab;
    if (g.id === 'pat' || g.id === 'len') { const c = p2(V(g.id === 'pat' ? -.9 : 1.3, DIAL_Y, D + .3)), a = atan2(x - c[0], c[1] - y), a0 = g.a0 ?? (g.a0 = atan2(g.x - c[0], c[1] - g.y)), list = g.id === 'pat' ? PAT : LENS, i0 = list.indexOf(g.v), i = round(i0 - (((a - a0 + 3 * PI) % (2 * PI)) - PI) / STEP); set(g.id, list[max(0, min(list.length - 1, i))]); }
    else if (g.id === 'tens') set('tens', max(0, min(9, g.v + round((g.y - y) / 22))));
    else if (g.id === 'wheel') { const r = g.p.clone().sub(V(g.p.x, WHEEL.y, WHEEL.z)), tan = V(0, -r.z, r.y).normalize(), a = p2(g.p), b = p2(g.p.clone().addScaledVector(tan, .2)), dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, along = ((x - g.lx) * dx + (y - g.ly) * dy) / l / (l / .2) / r.length(); g.lx = x; g.ly = y; if (along > 0) { g.sum = (g.sum || 0) + along; turn(along, 1); run.byHand = 1; const u = cos(run.th) > .8, dn = cos(run.th) < -.55; if ((u || dn) && (g.said ?? (cos(g.th) > .8)) !== u) { g.said = u; say('wheel'); drawSeam(); } check(); } else if (along < -.004) { run.wrong += -along; if (run.wrong > .5) { run.wrong = -3; say('wheel', [t.m.wrongDo, t.m.nothing, t.m.wrong]); } } wake(); }
  });
  const drop = () => { if (!grab) return; const g = grab; grab = null; oc.enabled = true; run.byHand = 0; run.wrong = 0; if (g.id === 'pedal') stop(); else if (!g.moved && g.id) tap(g.id); else if (g.id === 'wheel' && g.sum > .15) { say('wheel'); after(); } wake(); }; cv.addEventListener('pointerup', drop); cv.addEventListener('pointercancel', () => { if (grab) { grab.moved = true; drop(); } });

  // one picture
  const size = () => { const r = $('stage').getBoundingClientRect(), o = Wv / Hv; Wv = max(1, r.width); Hv = max(1, r.height); R.setPixelRatio(min(devicePixelRatio || 1, Wv * Hv > 9e5 ? 1.5 : 2)); R.setSize(Wv, Hv, false); cam.aspect = Wv / Hv; cam.updateProjectionMatrix(); return o; };
  let raf = 0, last = 0, idle = 0;
  function frame(ts) {
    raf = 0; const dt = min(.05, (ts - last) / 1000 || .016); last = ts; let act = false; const g = goal();
    for (const k in g) { const d = g[k] - now[k]; if (abs(d) > .0015) { now[k] += calm.matches ? d : d * (1 - Math.exp(-dt * (k === 'pedal' ? 14 : 9))); act = true; } else now[k] = g[k]; }
    const want = run.on && ready() ? [.9, 2, 3.4][S.speed] : 0; run.v += (want - run.v) * (1 - Math.exp(-dt * (want ? 6 : 16))); if (!want && run.v < .05) run.v = 0; if (run.v) { turn(run.v * 2 * PI * dt * (S.wind ? 1.6 : 1)); act = true; if (run.on) check(); }
    if (run.goal !== null) { act = true; const d = run.goal - run.th, q = min(d, dt * 5.2); turn(max(q, 0), 1); if (d <= q + 1e-6) { run.th = run.goal; run.goal = null; handDone(); } }
    if (fly) { fly.t = min(1, fly.t + dt / .9); const e = fly.t < .5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2, s = new THREE.Spherical(fly.s0.radius + (fly.s1.radius - fly.s0.radius) * e, fly.s0.phi + (fly.s1.phi - fly.s0.phi) * e, fly.s0.theta + (fly.s1.theta - fly.s0.theta) * e); oc.target.lerpVectors(fly.a, fly.b, e); cam.position.setFromSpherical(s).add(oc.target); cam.lookAt(oc.target); if (fly.t === 1) fly = null; act = true; } else if (oc.update()) act = true;
    pose(); fill.position.copy(cam.position); R.render(sc, cam); place(); idle = act || grab?.moved ? 0 : idle + 1; if (idle < 3) wake();
  }
  wake = () => { if (!raf) raf = requestAnimationFrame(frame); };
  size(); { const q = new URLSearchParams(location.search).get('view'), v = VIEW[q] || VIEW.all, to = V(v[3], v[4], v[5]); oc.target.copy(to); cam.position.set(v[0], v[1], v[2]).sub(to).multiplyScalar(VIEW[q] ? 1 : wide()).add(to); oc.update(); } spots(); marks(); const ro = new ResizeObserver(() => { const o = size(); if (abs(o / (Wv / Hv) - 1) > .15 && !fly) cam.position.sub(oc.target).multiplyScalar(wide() / max(1, 1.36 / o)).add(oc.target); idle = 0; wake(); }); ro.observe($('stage')); $('wait').hidden = true; if (job) begin(); wake();
}
function start(d) {
  const nav = (navigator.language || 'en').slice(0, 2), saved = keep.get('lang'); L = BASE ? HTML.lang : T[saved] ? saved : T[nav] ? nav : 'en'; names = !!keep.get('names'); aloud = !!keep.get('aloud');
  if (d?.S) { S = { ...FRESH, ...d.S }; if (T[d.L]) L = d.L; job = d.job && JOBS[d.job.k] ? d.job : null; Object.assign(run, d.run || {}); }
  run.x = run.x1 = needleX(0); all(); three().catch(e => { console.error(e); m = null; document.body.classList.add('no3d'); $('wait').textContent = t.no3d; });
}
const hot = window.claude?.hot; hot?.snapshot?.(() => ({ S, L, job: job && { k: job.k, i: job.i, at: job.at }, run: { th: run.th, n: run.n, fed: run.fed, pts: run.pts, i: run.i } }));
window.mille = { S: () => S, run, set, look: id => look(id), job: () => job, machine: () => m, name: id => t.p[id], startJob, go, stop, byHand, pickPart, ok: () => !!m, shot: o => shot(o) };
hot?.ready ? hot.ready(start) : start(hot?.data ?? {});
