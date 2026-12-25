// What the machine does, and what the page says about it.
import { T, num } from './text.js';
const $ = i => document.getElementById(i), { PI, sin, cos, abs, min, max, floor, round } = Math, rad = d => d * PI / 180, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const calm = matchMedia('(prefers-reduced-motion:reduce)'), keep = { get: k => { try { return localStorage.getItem('elna3d-' + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem('elna3d-' + k, v); } catch { } } };
const LEN = [4, 3.75, 3.5, 3.25, 3, 2.75, 2.5, 2.25, 2, 1.75, 1.5, 1.25, 1, .75, .5, .25, 0, -.25, -.5, -.75, -1, -1.25, -1.5, -1.75, -2, -2.25, -2.5, -2.75, -3, -3.25, -3.5, -3.75, -4, 'A'], DISCS = ['01', '02', '03', '05', '06', '10', '101', '107', '108', '109'], IDS = ['len', 'wid', 'pos', 'disc', 'tens', 'press', 'foot', 'cloth', 'wheel', 'knob', 'wind', 'cover', 'thread', 'knee', 'light', 'plug'];
const GUIDE = { len: 'set1', wid: 'set1', pos: 'set1', disc: 'disc', tens: 'tens', press: 'set2', foot: 'thr0', cloth: 'test0', wheel: 'run', knob: 'knob', wind: 'wind2', cover: 'open', thread: 'thr1', knee: 'run', light: 'cable', plug: 'cable' };
const FRESH = { plug: 1, light: 1, foot: 1, len: 2, wid: 0, pos: 'M', disc: '', lid: 0, tens: 5, press: 0, knob: 0, wind: 0, fill: 0, cover: 0, cloth: 'cotton', speed: 0 };
// on the website each language has its own address; data-base says where the English one is
const HTML = document.documentElement, BASE = HTML.dataset.base && new URL(HTML.dataset.base, location.href).pathname, ADDR = { en: '', it: 'it/', de: 'de/' };
let S = { ...FRESH }, L = 'en', t, sel = '', did = '', names = false, aloud = false, job = null, m = null, gl = null;
const run = { on: false, v: 0, th: 0, goal: null, n: 0, hand: 0, fed: 0, i: 0, x: 0, x1: 0, dz: 0, pts: [], wrong: 0 }; // the moving shaft and the seam it has made

/* ---------- how each disc moves the needle: side (-1..1), and for double discs also how far along */
const DOUBLE = { 101: [[-1, 0], [1, 1], [1, 0]], 107: [[0, 0], [-1, .5], [0, 0], [0, 1], [1, .5], [0, 1]], 108: [[1, 0], [-1, .68], [.86, .77], [1, .09]], 109: [[1, 0], [0, .29], [-1, .17], [0, .29], [0, .71], [-1, .83], [0, .71]] }, LONG = { 101: .11, 107: .15, 108: .2, 109: .22 }, REP = { 107: 2 };
const side = (d, i) => ({ '01': () => [1, 0, -1, 0][i % 4], '02': () => sin(i * PI / 6), '03': () => i % 2 ? 1 : -1, '05': () => i % 2 ? 1 : 1 - 1.86 * abs(sin(i * 2.5 * PI / 46)), '06': () => (6 - abs((i * 2.5) % 46 - 23) / 23 * 11 + (i % 2 ? 4 : -4)) / 9, '10': () => i % 6 === 4 ? -1 : i % 2 ? .57 : 1 })[d]?.() ?? 0;
const along = (d, i) => { const c = DOUBLE[d]; return (c[i % c.length][1] + floor(i / c.length) * (REP[d] || 1)) * LONG[d]; };
const shift = () => ({ L: -.1, M: 0, R: .1 })[S.pos], UNIT = .045;
const needleX = i => shift() + (S.disc ? (DOUBLE[S.disc] ? DOUBLE[S.disc][i % DOUBLE[S.disc].length][0] : side(S.disc, i)) * S.wid / 4 * .1 : 0);
const step = i => S.len === 'A' ? (DOUBLE[S.disc] ? along(S.disc, i + 1) - along(S.disc, i) : 0) : S.len * UNIT;

/* ---------- telling */
const facts = () => ({ ...S, discName: S.disc, discInfo: S.disc ? t.d[S.disc] : '', disc: +S.disc || 0, up: cos(run.th) > .8 });
let said = null, talkT = 0;
function say(id, force) { // after a change: what you did, what changes, what to watch
  const f = facts(), msg = force || t.m[id === 'lid' ? 'lid' : id](f); said = { id: id === 'lid' ? 'disc' : id === 'kneeOff' ? 'knee' : id, msg }; drawCard(); talk([msg[0], msg[1], msg[2]].filter(Boolean).join(' '));
}
function drawCard() {
  const c = $('card'); if (!said) { const h = t.hello; c.innerHTML = `<p class="big">${esc(h[0])}</p><p>${esc(h[1])}</p>`; return; }
  const { id, msg, what } = said, go = `https://laura-guerinoni.github.io/Sewing/elna/${L === 'en' ? '' : L + '/'}#${id === 'len' && S.len < 0 ? 'rev' : id === 'press' && S.cloth === 'leather' ? 'lpress' : id === 'cloth' && S.cloth === 'leather' ? 'lset' : GUIDE[id]}`;
  c.innerHTML = `<h2>${esc(t.p[id])}</h2>` + (what ? `<div><p class="lab">${esc(t.what)}</p><p class="big">${esc(what)}</p></div>` : `<div><p class="lab">${esc(t.doing)}</p><p class="big">${esc(msg[0])}</p></div><div><p class="lab">${esc(t.change)}</p><p>${esc(msg[1])}</p></div>` + (msg[2] ? `<div class="warn"><p><b>${esc(t.care)}:</b> ${esc(msg[2])}</p>${msg.fix ? `<div><button id="fix">${esc(t.fixLev)}</button></div>` : ''}</div>` : '')) + `<p><a href="${go}" target="_blank" rel="noopener">${esc(t.guide)}</a></p>`;
  if ($('fix')) $('fix').onclick = () => { S.wid = 0; S.len = 0; say('wid', [t.m.wid(facts())[0] + ' ' + t.m.len(facts())[0], t.m.len(facts())[1], '']); after(); };
}
/* reading aloud, with a woman's voice */
const synth = window.speechSynthesis, HER = { en: 'Ava Zoe Allison Susan Samantha Serena Kate Stephanie Martha Karen Matilda Moira Fiona Tessa Nicky Joelle Noelle Sonia Libby Maisie Aria Jenny Michelle Emma Ana Natasha Hazel Zira Catherine Female', it: 'Emma Federica Alice Elsa Isabella Paola Fabiola Fiamma Imelda Irma Palmira Pierina', de: 'Petra Anna Helena Katja Amala Seraphina Louisa Klarissa Elke Gisela Majda Tanja Hedda Ingrid Leni Jana Vicki Marlene' };
const NOT = /\b(Male|Daniel|Alex|Fred|Tom|Aaron|Arthur|Oliver|Gordon|Rishi|Ralph|Junior|Jamie|Evan|Nathan|Lee|David|Mark|George|Guy|Ryan|Thomas|Brian|Luca|Paolo|Cosimo|Diego|Giuseppe|Markus|Yannick|Viktor|Martin|Hans|Stefan|Conrad|Killian|Eddy|Flo|Grandma|Grandpa|Reed|Rocko|Sandy|Shelley|Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Kathy)\b/i;
function voice() { const list = (synth?.getVoices() || []).filter(v => v.lang.toLowerCase().startsWith(L)), rank = v => { const k = HER[L].split(' ').findIndex(n => new RegExp('\\b' + n, 'i').test(v.name)); return (k >= 0 ? 100 - k : 0) + (/premium/i.test(v.name + v.voiceURI) ? 80 : /natural|neural/i.test(v.name) ? 75 : /enhanced/i.test(v.name + v.voiceURI) ? 60 : /google/i.test(v.name) ? 90 : 0) - (NOT.test(v.name) && k < 0 ? 300 : 0); }; return list.sort((a, b) => rank(b) - rank(a))[0]; }
function talk(s) { if (!aloud || !synth) return; clearTimeout(talkT); talkT = setTimeout(() => { synth.cancel(); const u = new SpeechSynthesisUtterance(s.replace(/½/g, L === 'en' ? ' and a half' : L === 'it' ? ' e mezzo' : ' einhalb').replace(/¼|¾/g, '')), v = voice(); u.lang = { en: 'en-GB', it: 'it-IT', de: 'de-DE' }[L]; if (v) u.voice = v; u.rate = .95; synth.speak(u); }, 450); }

/* ---------- changing a setting */
function set(id, v, quiet) {
  if (id === 'disc') {
    if (v === S.disc) return; if (S.wid !== 0 || S.len !== 0) { said = { id: 'disc', msg: Object.assign([t.m.discDo(v), t.m.discWhy, t.m.discNo], { fix: 1 }) }; drawCard(); talk(t.m.discNo); return; }
    S.disc = v; S.lid = 1; run.i = 0;
  } else { if (S[id] === v) return; S[id] = v; }
  if (id === 'cloth') { run.pts = []; run.n = 0; if (v !== 'none') S.cover = 0; }
  let extra = ''; if (id === 'cover' && v && S.cloth !== 'none') { S.cloth = 'none'; run.pts = []; extra = ' ' + t.coverCloth; }
  if (id === 'wind' && v && S.fill >= 1) S.fill = 0;
  if (id === 'plug' && !v) stop(true);
  if (!quiet) { const r = t.m[id](facts()); r[1] += extra; say(id, r); }
  if (id === 'pos' || id === 'wid' || id === 'disc') { run.x1 = needleX(run.i); if (cos(run.th) > 0) run.x = run.x1; }
  after();
}
const toggle = id => set(id, S[id] ? 0 : 1);
function after() { drawTool(); drawSeam(); drawParts(); check(); wake(); }
function pickPart(id, fly = true) { const same = sel === id; sel = id; if (!same || !said || said.id !== id) { said = id === 'thread' ? { id, msg: t.m.thread(facts()) } : { id, what: t.w[id] }; drawCard(); talk(said.what || said.msg.join(' ')); } drawTool(); drawParts(); if (fly) look(id); marks(); wake(); }

/* ---------- running */
function go() { if (run.on) return; run.on = true; run.goal = null; $('knee').setAttribute('aria-pressed', true); $('knee').textContent = t.kneeOn; say('knee'); sel = 'knee'; drawTool(); drawParts(); marks(); wake(); }
function stop(quiet) { if (!run.on) return; run.on = false; $('knee').setAttribute('aria-pressed', false); $('knee').textContent = t.knee; if (!quiet) say('kneeOff'); check(); wake(); }
function byHand(half = 1) { stop(true); run.goal = (run.goal ?? floor(run.th / PI + .02) * PI) + half * PI; if (!S.knob) sel = 'wheel'; run.byHand = 1; wake(); if (calm.matches || !m) { turn(run.goal - run.th, 1); run.goal = null; handDone(); } }
function handDone() { run.byHand = 0; sel = 'wheel'; say('wheel'); after(); marks(); }
function turn(d, hand) { // the shaft moves on by d; once per round the needle makes a hole
  if (S.wind) { const was = S.fill; S.fill = min(1, S.fill + d / (2 * PI) * .06); if (was < 1 && S.fill === 1) { say('knee'); } run.spin = (run.spin || 0) + d * 3.8; }
  run.wheel = (run.wheel || 0) + d; if (S.knob) return;
  let left = d; while (left > 1e-6) { const q = min(left, .35), a = run.th, b = a + q; run.th = b; left -= q; const k = floor((b - PI) / (2 * PI)); if (k !== floor((a - PI) / (2 * PI))) hole(hand); feed(); }
}
function hole(hand) { run.fed += run.dz; run.x = run.x1; if (S.cloth !== 'none') { run.pts.push([run.x, run.fed]); if (run.pts.length > 600) run.pts.shift(); run.n++; if (hand) run.hand++; } run.dz = S.cloth !== 'none' && S.foot ? step(run.i) : 0; run.i++; run.x1 = needleX(run.i); $('count') && ($('count').textContent = t.stitches(run.n)); check(); }
function feed() { const f = ((run.th - PI) % (2 * PI) + 2 * PI) % (2 * PI) / PI * 180; run.p = f < 105 ? 0 : f > 255 ? 1 : (1 - cos((f - 105) / 150 * PI)) / 2; }

/* ---------- jobs, one step at a time */
const down = () => cos(run.th) < -.55 && run.goal === null, upp = () => cos(run.th) > .8 && run.goal === null, still = () => !run.on, since = k => run[k] - (job?.at?.[k] ?? 0);
const JOBS = {
  seam: { from: { plug: 0, light: 0, wid: 3, len: 0, pos: 'L', tens: 3, cloth: 'none', foot: 1 }, s: [['plug', () => S.plug], ['wid', () => S.wid === 0], ['pos', () => S.pos === 'M'], ['len', () => S.len === 2], ['tens', () => S.tens === 5], ['foot', () => !S.foot], ['cloth', () => S.cloth === 'cotton'], ['wheel', down], ['foot', () => S.foot], ['knee', () => since('n') >= 10], ['knee', still], ['wheel', upp], ['foot', () => !S.foot]] },
  lock: { from: {}, s: [['knee', () => since('n') >= 4], ['wheel', () => still() && down()], ['len', () => S.len === -2], ['knee', () => since('n') >= 4], ['knee', still], ['len', () => S.len === 2], ['knee', () => since('n') >= 6]] },
  zig: { from: { wid: 2, len: 2, foot: 0 }, s: [['wid', () => S.wid === 0], ['len', () => S.len === 0], ['lid', () => S.lid], ['disc', () => S.disc === '03'], ['lid', () => !S.lid], ['wid', () => S.wid === 3], ['len', () => S.len === 1], ['foot', () => S.foot], ['knee', () => since('n') >= 10], ['knee', still]] },
  bob: { from: { plug: 0, foot: 1, cloth: 'none', fill: 0 }, s: [['plug', () => S.plug], ['foot', () => !S.foot], ['knob', () => S.knob], ['wind', () => S.wind], ['knee', () => S.fill >= 1], ['knee', still], ['wind', () => !S.wind], ['knob', () => !S.knob]] },
  leather: { from: { disc: '03', len: 0, wid: 0, tens: 4, foot: 1, cloth: 'none' }, s: [['disc', () => !S.disc], ['lid', () => !S.lid], ['len', () => S.len === 3.5], ['tens', () => S.tens === 5], ['press', () => S.press > 0], ['foot', () => !S.foot], ['cloth', () => S.cloth === 'leather'], ['foot', () => S.foot], ['wheel', () => since('hand') >= 3], ['knee', () => since('n') >= 10], ['knee', still]] }
};
function startJob(k) { stop(true); S = { ...FRESH, ...JOBS[k].from }; Object.assign(run, { th: 0, goal: null, n: 0, hand: 0, fed: 0, i: 0, dz: 0, p: 0, pts: [] }); run.x = run.x1 = needleX(0); job = { k, i: 0 }; begin(); drawJobs(); $('panel').scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); }
function begin() { job.at = { n: run.n, hand: run.hand }; drawJob(); const id = JOBS[job.k].s[job.i]?.[0]; if (id) { const p = id === 'lid' ? 'disc' : id; sel = p; said = said?.msg ? said : { id: p, what: t.w[p] }; drawCard(); look(p === 'knee' && ['seam', 'lock', 'zig', 'leather'].includes(job.k) ? 'needle' : p === 'knee' ? 'wind' : p); } after(); marks(); }
function check() { if (!job || job.busy) return; const s = JOBS[job.k].s; if (job.i >= s.length || !s[job.i][1]()) return; job.busy = 1; job.i++; setTimeout(() => { if (!job) return; job.busy = 0; talk(job.i < s.length ? t.t[job.k][1][job.i] : t.done); begin(); check(); }, calm.matches ? 0 : 500); drawJob(); }
function drawJob() {
  const b = $('job'), open = b.querySelector('details')?.open && job?.i, c = $('card'), tool = $('tool'); b.hidden = !job; if (job ? tool.nextElementSibling !== c : c.nextElementSibling !== tool) job ? c.before(tool) : c.after(tool); if (!job) return; const [name, st] = t.t[job.k], n = st.length, i = job.i, end = i >= n;
  b.innerHTML = `<div class="row"><h2>${esc(name)}</h2><span>${esc(end ? '' : t.step(i + 1, n))}</span></div><div class="bar"><i style="width:${i / n * 100}%"></i></div><p class="big">${esc(end ? t.done : st[i])}</p><div class="seg">${end ? `<button id="again">${esc(t.again)}</button>` : `<button id="where">${esc(t.show)}</button>`}<button class="ghost" id="leave">${esc(t.stop)}</button></div><details ${end || open ? "open" : ""}><summary>${esc(t.steps)}</summary><ol>${st.map((x, k) => `<li class="${k < i ? 'ok' : k === i ? 'now' : ''}">${esc(x)}</li>`).join('')}</ol></details>`;
  if ($('again')) $('again').onclick = () => startJob(job.k); if ($('where')) $('where').onclick = () => { const p = JOBS[job.k].s[job.i][0]; pickPart(p === 'lid' ? 'disc' : p); $('tool').scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); }; $('leave').onclick = () => { job = null; drawJob(); drawJobs(); };
}

/* ---------- the panel */
const seg = (id, list, now) => `<div class="seg" data-set="${id}">${list.map(([v, n]) => `<button data-v="${esc(v)}" aria-pressed="${String(v) === String(now)}">${esc(n)}</button>`).join('')}</div>`;
const two = id => seg(id, [[0, t.o[id][0]], [1, t.o[id][1]]], S[id]);
const lenName = () => S.len === 'A' ? 'A' : S.len === 0 ? '0' : `${S.len > 0 ? t.forw : t.back} ${num(S.len)}`;
function drawTool() {
  const e = $('tool'), f = document.activeElement?.closest?.('#tool [data-v]'), was = f && [f.parentNode.dataset.set, f.dataset.v], id = sel; let h = '';
  if (id === 'len') h = `<div class="row"><b>${esc(lenName())}</b></div>${document.activeElement?.id === 'lenr' ? '' : ''}<input type="range" id="lenr" min="0" max="33" step="1" value="${LEN.indexOf(S.len)}" aria-label="${esc(t.p.len)}" aria-valuetext="${esc(lenName())}"><p class="lab">${esc(t.forw)}</p>${seg('len', [[1, '1'], [2, '2'], [3, '3'], [3.5, '3½'], [4, '4'], [0, '0']], S.len)}<p class="lab">${esc(t.back)}</p>${seg('len', [[-1, '1'], [-2, '2'], [-3, '3'], [-4, '4'], ['A', 'A']], S.len)}`;
  else if (id === 'wid') h = seg('wid', [0, 1, 2, 3, 4].map(v => [v, v]), S.wid);
  else if (id === 'pos') h = seg('pos', Object.entries(t.o.pos), S.pos);
  else if (id === 'disc') h = `<p class="lab">${esc(t.lidName)}</p>${seg('lid', [[0, t.o.lid[0]], [1, t.o.lid[1]]], S.lid)}<p class="lab">${esc(t.p.disc)}</p>${seg('disc', [['', t.o.none], ...DISCS.map(d => [d, d])], S.disc)}`;
  else if (id === 'tens') h = seg('tens', [3, 4, 5, 6, 7].map(v => [v, v]), S.tens);
  else if (id === 'press') h = seg('press', [2, 1, 0, -1, -2].map(v => [v, t.o.press[v + 2]]), S.press);
  else if (id === 'cloth') h = seg('cloth', Object.entries(t.o.cloth), S.cloth);
  else if (id === 'wheel') h = `<div class="seg"><button data-hand="1">${esc(t.half)}</button><button data-hand="2">${esc(t.full)}</button></div>`;
  else if (id === 'knee') h = `<p>${esc(t.kneeHint)}</p><p class="lab">${esc(t.speed)}</p>${seg('speed', t.speeds.map((n, i) => [i, n]), S.speed)}`;
  else if (t.o[id]) h = two(id);
  if (id === 'len' && document.activeElement?.id === 'lenr') { const r = $('lenr'); e.querySelector('b').textContent = lenName(); r.value = LEN.indexOf(S.len); r.setAttribute('aria-valuetext', lenName()); e.querySelectorAll('[data-v]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === String(S.len))); return; }
  e.innerHTML = h; if (was) e.querySelector(`[data-set="${was[0]}"] [data-v="${was[1]}"]`)?.focus({ preventScroll: true });
}
const cast = (id, v) => v === 'A' || id === 'disc' || id === 'pos' || id === 'cloth' ? v : +v;
document.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (b) { const id = b.parentNode.dataset.set, v = cast(id, b.dataset.v); if (id === 'speed') { S.speed = v; drawTool(); drawSpeed(); wake(); } else set(id, v); return; } const h = e.target.closest('[data-hand]'); if (h) byHand(+h.dataset.hand); const p = e.target.closest('[data-part]'); if (p) pickPart(p.dataset.part); });
$('tool').addEventListener('input', e => { if (e.target.id === 'lenr') set('len', LEN[+e.target.value]); });
const word = id => ({ len: lenName(), wid: S.wid, pos: t.o.pos[S.pos], disc: S.disc || t.o.none, tens: S.tens, press: t.o.press[S.press + 2], cloth: t.o.cloth[S.cloth] })[id] ?? t.o[id]?.[S[id]];
function drawParts() { const b = $('parts'), f = document.activeElement?.dataset?.part; b.innerHTML = `<h2>${esc(t.parts)}</h2><div class="seg">${IDS.map(id => `<button data-part="${id}" aria-current="${id === sel}">${esc(t.p[id])}${word(id) === undefined ? '' : `: <b>${esc(word(id))}</b>`}</button>`).join('')}</div>`; if (f) b.querySelector(`[data-part="${f}"]`)?.focus({ preventScroll: true }); }
function drawJobs() { $('jobs').innerHTML = `<h2>${esc(t.tasks)}</h2><p>${esc(t.tasksLead)}</p><div class="seg">${Object.keys(JOBS).map(k => `<button data-job="${k}" aria-pressed="${job?.k === k}">${esc(t.t[k][0])}</button>`).join('')}</div>`; $('jobs').querySelectorAll('[data-job]').forEach(b => b.onclick = () => startJob(b.dataset.job)); }
function drawSpeed() { $('speed').setAttribute('aria-label', t.speed); $('speed').dataset.set = 'speed'; $('speed').innerHTML = t.speeds.map((n, i) => `<button data-v="${i}" aria-pressed="${S.speed === i}">${esc(n)}</button>`).join(''); }
function drawFoot() { $('foot').innerHTML = `<label class="tick"><input type="checkbox" id="names" ${names ? 'checked' : ''}>${esc(t.names)}</label>${synth ? `<label class="tick"><input type="checkbox" id="aloud" ${aloud ? 'checked' : ''}>${esc(t.read)}</label>` : ''}<div><button id="reset">${esc(t.reset)}</button></div><small>${esc(t.note)}</small>`; $('names').onchange = e => { names = e.target.checked; $('spots').classList.toggle('names', names); keep.set('names', names ? 1 : ''); }; if ($('aloud')) $('aloud').onchange = e => { aloud = e.target.checked; keep.set('aloud', aloud ? 1 : ''); if (aloud) talk(said ? said.what || said.msg.join(' ') : t.hello.join(' ')); else synth.cancel(); }; $('reset').onclick = () => { stop(true); S = { ...FRESH }; job = null; said = null; sel = ''; Object.assign(run, { th: 0, goal: null, n: 0, hand: 0, fed: 0, i: 0, x: 0, x1: 0, dz: 0, p: 0, pts: [] }); all(); look('all'); wake(); }; }

/* the seam in the panel: from above, and cut open */
function drawSeam() {
  const b = $('seam'), W = 370, k = 300; let h = `<div class="row"><h2>${esc(t.seam)}</h2></div>`;
  if (S.cloth === 'none') { b.innerHTML = h + `<p>${esc(t.nothing)}</p>`; return; }
  const col = { cotton: 'light-dark(#d9e6f2,#4b5d70)', thin: 'light-dark(#f3ece6,#6a5f5b)', leather: 'light-dark(#a8683f,#6e4024)' }[S.cloth], P = []; let z = 0, i = 0;
  for (; i < 90 && z < W - 60; i++) { P.push([z, needleX(i)]); const d = step(i); z += DOUBLE[S.disc] && S.len === 'A' ? d * k : max(abs(d) * k, 0); if (!d && i > 5) break; }
  const X = p => 26 + p[0], Y = p => 52 + p[1] * k * (.9), leather = S.cloth === 'leather', red = leather ? '#ffb0a8' : 'var(--thread)', ink = leather ? '#fff' : 'var(--ink)', blue = leather ? '#bfe0ff' : 'var(--blue)';
  let a = `<svg viewBox="0 0 ${W} 122" role="img" aria-label="${esc(t.above)}"><rect y="0" width="${W}" height="122" fill="${col}"/><text x="14" y="116" style="fill:${ink}">${esc(t.above)}</text>`;
  if (!step(0) && S.len !== 'A') a += `<circle cx="60" cy="${Y([0, needleX(0)])}" r="4" fill="${ink}"/>` + (S.wid && S.disc ? `<path d="M60 ${Y([0, needleX(0)])}L62 ${Y([0, needleX(1)])}" stroke="${red}" stroke-width="5"/>` : `<circle cx="60" cy="${Y([0, needleX(0)])}" r="6" fill="none" stroke="${red}" stroke-width="4"/>`);
  else { for (let q = 0; q < P.length - 1; q++) { const [x1, y1, x2, y2] = [X(P[q]), Y(P[q]), X(P[q + 1]), Y(P[q + 1])], l = Math.hypot(x2 - x1, y2 - y1) || 1, g = min(3.4, l * .2), ux = (x2 - x1) / l * g, uy = (y2 - y1) / l * g; a += `<path d="M${(x1 + ux).toFixed(1)} ${(y1 + uy).toFixed(1)}L${(x2 - ux).toFixed(1)} ${(y2 - uy).toFixed(1)}" stroke="${red}" stroke-width="4.5" stroke-linecap="round"/>`; } a += P.map(p => `<circle cx="${X(p).toFixed(1)}" cy="${Y(p).toFixed(1)}" r="${S.tens > 5 ? 1.6 + (S.tens - 5) : 1.4}" fill="${S.tens > 5 ? blue : ink}"/>`).join(''); }
  const back = S.len < 0; a += `<path d="${back ? `M${W - 14} 18H${W - 64}M${W - 54} 10l-10 8l10 8` : `M${W - 64} 18H${W - 14}M${W - 24} 10l10 8l-10 8`}" stroke="${ink}" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/><text x="${W - 72}" y="23" text-anchor="end" style="fill:${ink}">${esc(back ? t.back : S.len ? t.forw : '')}</text></svg>`;
  const lock = 62 + (5 - S.tens) * 14, top = 40, bot = 84, d = max(16, min(52, abs(S.len === 'A' ? 2.4 : S.len) * 13)), H = []; for (let x = 40; x <= W - 16; x += d) H.push(x); if (!S.len) H.length = 1;
  let r = `M14 ${top}`, u = `M14 ${bot}`; for (const x of H) { r += `H${x - 3}Q${x - 1} ${lock - 1} ${x} ${lock}Q${x + 1} ${lock - 1} ${x + 3} ${top}`; u += `H${x - 3}Q${x - 1} ${lock + 1} ${x} ${lock}Q${x + 1} ${lock + 1} ${x + 3} ${bot}`; } if (S.len) { r += `H${W - 14}`; u += `H${W - 14}`; }
  const c = `<svg viewBox="0 0 ${W} 124" role="img" aria-label="${esc(t.cut)}"><rect x="0" y="42" width="${W}" height="19" fill="${col}"/><rect x="0" y="63" width="${W}" height="19" fill="${col}"/><path d="${r}" stroke="var(--thread)" stroke-width="3" fill="none"/><path d="${u}" stroke="var(--blue)" stroke-width="3" fill="none"/>${S.tens !== 5 ? H.map(x => `<circle cx="${x}" cy="${lock}" r="3.4" fill="${S.tens > 5 ? 'var(--blue)' : 'var(--thread)'}"/>`).join('') : ''}<text x="14" y="${S.tens > 6 ? 16 : 24}" style="fill:var(--thread)">${esc(t.topT)}</text><text x="14" y="${S.tens < 4 ? 117 : 112}" style="fill:var(--blue)">${esc(t.botT)}</text><text x="${W - 14}" y="24" text-anchor="end">${esc(t.cut)}</text></svg>`;
  b.innerHTML = `${h}<div id="pics">${a}${c}</div><div class="row"><span id="count">${esc(t.stitches(run.n))}</span>${run.n ? `<button id="fresh">${esc(t.newCloth)}</button>` : ''}</div>`; if ($('fresh')) $('fresh').onclick = () => { run.pts = []; run.n = 0; if (job) job.at = { n: 0, hand: run.hand }; drawSeam(); wake(); };
}
function words() { t = T[L]; HTML.lang = L; if (BASE) { document.title = t.title; $('home').href = BASE.replace(/3d\/$/, '') + ADDR[L]; $('home').title = t.home; $('home').setAttribute('aria-label', t.home); } $('title').textContent = t.title; $('lead').textContent = t.lead; $('wait').textContent = t.load; $('langs').setAttribute('aria-label', t.lang); $('langs').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === L)); $('knee').textContent = run.on ? t.kneeOn : t.knee; $('knee').title = t.kneeHint; $('turn').textContent = t.turn; $('views').innerHTML = Object.entries(t.views).map(([k, n]) => `<button data-view="${k}">${esc(n)}</button>`).join(''); $('views').querySelectorAll('button').forEach(b => b.onclick = () => look(b.dataset.view)); }
function all() { words(); if (said) said = said.what || !t.m[said.id] ? { id: said.id, what: t.w[said.id], msg: said.id === 'thread' ? t.m.thread(facts()) : undefined } : { id: said.id, msg: t.m[said.id](facts()) }; drawCard(); drawTool(); drawSeam(); drawParts(); drawJob(); drawJobs(); drawSpeed(); drawFoot(); if (gl) { gl.spots(); marks(); } }
$('langs').querySelectorAll('button').forEach(b => b.onclick = () => { L = b.dataset.l; keep.set('lang', L); if (BASE) history.replaceState(null, '', BASE + ADDR[L]); synth?.cancel(); all(); wake(); });

/* knee lever button: hold it, or tap to start and tap to stop */
{ const k = $('knee'); let at = 0, was = false; k.addEventListener('pointerdown', e => { if (e.button) return; at = performance.now(); was = run.on; k.setPointerCapture?.(e.pointerId); if (!was) go(); }); k.addEventListener('pointerup', () => { if (was || performance.now() - at > 320) stop(); }); k.addEventListener('pointercancel', () => stop()); k.addEventListener('click', e => { if (e.detail === 0) run.on ? stop() : go(); }); k.addEventListener('contextmenu', e => e.preventDefault()); }
$('turn').onclick = () => byHand(1);
document.addEventListener('visibilitychange', () => document.hidden && stop(true));

/* ---------- 3D */
let wake = () => { if (!m && (run.on || run.goal !== null)) soon(); }, look = () => { }, marks = () => { };
let slow = 0; const soon = () => { if (slow) return; slow = setInterval(() => { if (m || !run.on) { clearInterval(slow); slow = 0; return; } turn([.6, 1, 1.6][S.speed]); check(); }, 60); }; // without 3D the machine still counts its stitches
async function three() {
  const THREE = await import('three'), { OrbitControls } = await import('three/addons/controls/OrbitControls.js'), { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'), { build } = await import('./machine.js');
  await Promise.race([Promise.all([document.fonts.load('40px Damion'), document.fonts.load('700 40px Figtree')]), new Promise(r => setTimeout(r, 3000))]).catch(() => { });
  const cv = $('view'), R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, powerPreference: 'high-performance' }); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NeutralToneMapping;
  const sc = new THREE.Scene(), pm = new THREE.PMREMGenerator(R); sc.environment = pm.fromScene(new RoomEnvironment(), .04).texture; sc.environmentIntensity = .55;
  const sun = new THREE.DirectionalLight('#fff3e2', 2); sun.position.set(-6, 11, 9); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 32 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .03; sc.add(sun, new THREE.HemisphereLight('#fff', '#c9a08c', .55)); const fill = new THREE.DirectionalLight('#fff', .7); sc.add(fill);
  const cam = new THREE.PerspectiveCamera(28, 1.5, .3, 90), V = (x, y, z) => new THREE.Vector3(x, y, z); m = build(sc); const G = m.G, wx = G.wx;
  const oc = new OrbitControls(cam, cv); Object.assign(oc, { enableDamping: !calm.matches, dampingFactor: .12, minDistance: 3, maxDistance: 45, maxPolarAngle: 1.62, zoomSpeed: .8 }); oc.addEventListener('start', () => { fly = null; }); oc.addEventListener('change', () => wake());

  // cloth pictures
  const tile = (w, draw) => { const c = document.createElement('canvas'); c.width = c.height = w; draw(c.getContext('2d'), w); return c; }; let seed = 5; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const tiles = { cotton: tile(48, (c, w) => { c.fillStyle = '#eef3f8'; c.fillRect(0, 0, w, w); c.fillStyle = '#a9c4dd88'; c.fillRect(0, 0, w / 2, w); c.fillRect(0, 0, w, w / 2); }), thin: tile(64, (c, w) => { c.fillStyle = '#fbf6f1'; c.fillRect(0, 0, w, w); c.fillStyle = '#e3bfc6'; for (const [x, y] of [[16, 16], [48, 48]]) { c.beginPath(); c.arc(x, y, 4, 0, 7); c.fill(); } }), leather: tile(256, (c, w) => { c.fillStyle = '#8f5630'; c.fillRect(0, 0, w, w); for (let i = 0; i < 1500; i++) { c.fillStyle = rnd() < .5 ? '#6f3f2230' : '#b5764938'; const r = 1 + rnd() * 5, x = rnd() * w, y = rnd() * w; for (const a of [0, w, -w]) for (const b of [0, w, -w]) { c.beginPath(); c.ellipse(x + a, y + b, r, r * .7, rnd() * 3, 0, 7); c.fill(); } } }) };
  const cc = m.clothMat.userData.canvas, cx = cc.getContext('2d'), U = 160, fed = () => run.fed + run.dz * (run.p || 0), CX = wx(250), NX = m.nd.position.x; let drawn = '';
  function paint() { const f = fed(), key = S.cloth + f.toFixed(4) + run.pts.length + S.tens; if (key === drawn || S.cloth === 'none') return; drawn = key; const T0 = tiles[S.cloth], off = ((-f * U) % T0.width + T0.width) % T0.width; cx.setTransform(1, 0, 0, 1, 0, off - T0.width); cx.fillStyle = cx.createPattern(T0, 'repeat'); cx.fillRect(0, 0, cc.width, cc.height + T0.width * 2); cx.setTransform(1, 0, 0, 1, 0, 0);
    const X = p => (NX - CX + p[0] + m.CW / 2) * U, Y = p => (.26 + m.CL / 2 + p[1] - f) * U; cx.lineCap = 'round'; for (let i = 0; i < run.pts.length; i++) { const p = run.pts[i], q = run.pts[i + 1], y = Y(p); if (y < -40 || y > cc.height + 40) continue; if (q) { cx.strokeStyle = S.cloth === 'leather' ? '#ff5a55' : '#c4161f'; cx.lineWidth = 4.2; cx.beginPath(); cx.moveTo(X(p), y); cx.lineTo(X(q), Y(q)); cx.stroke(); } }
    for (const p of run.pts) { const y = Y(p); if (y < -9 || y > cc.height + 9) continue; cx.fillStyle = S.tens > 5 ? '#1f5fa8' : '#3a1013'; cx.beginPath(); cx.arc(X(p), y, S.tens > 5 ? 1.8 + (S.tens - 5) * .8 : 1.6, 0, 7); cx.fill(); } m.clothMat.map.needsUpdate = true; }

  // where every moving part wants to be, and where it is now
  const goal = () => ({ len: S.len === 'A' ? -6.16 : S.len, wid: S.wid, pos: { L: -1, M: 0, R: 1 }[S.pos], lid: S.lid ? -1.95 : 0, disc: S.disc ? .3 : .95, tens: S.tens, press: S.press, foot: S.foot ? 0 : 1, wind: S.wind, cover: S.cover ? -1.05 : 0, knob: S.knob, plug: S.plug ? 0 : 1, knee: run.on ? [.4, .7, 1][S.speed] : 0, light: S.light && S.plug ? 1 : 0, thick: { none: 0, cotton: .02, thin: .008, leather: .05 }[S.cloth], tl: S.light }), now = goal(); let shown = '';
  function pose() {
    const L1 = G.around(wx(853), rad(49 + now.len * 8.6)); m.len.position.set(...L1.p); m.len.rotation.x = -Math.atan2(L1.n[1], L1.n[2]); m.wid.position.x = wx(650 + 15 * now.wid); m.pos.rotation.y = now.pos * .55; m.lidG.rotation.x = now.lid; m.disc.position.y = now.disc; m.disc.visible = !!S.disc || now.disc < .9; if (S.disc && S.disc !== shown) { shown = S.disc; m.setDisc(S.disc); }
    m.tens.rotation.x = -rad((now.tens - 5) * 17); m.press.rotation.z = now.press * .6; m.lift.rotation.x = -.55 * now.foot; m.ft.position.y = G.BED + .035 + now.thick * 2 + .44 * now.foot; m.wind.position.x = wx(905) + (wx(973.5) - wx(905)) * now.wind; m.spin.rotation.y = run.spin || 0; const w = .1 + .19 * S.fill; m.wound.scale.set(w, 1, w); m.cover.rotation.x = now.cover; m.knob.rotation.x = now.knob * 1.1; m.knob.position.x = .62 + now.knob * .07; m.wheel.rotation.x = run.wheel || 0; m.plug.position.x = now.plug * 1.05; m.knee.rotation.z = .3 * now.knee; m.swl.rotation.y = now.tl ? -.4 : .4; m.lamp.material.emissiveIntensity = now.light * 1.6; m.glow.intensity = now.light * 3;
    const th = run.th, nx = NX + run.x + (run.x1 - run.x) * (run.p || 0), ny = 3.27 - .42 * (1 - cos(th)), ty = 6.26 + .6 * cos(th - .7); m.nd.position.set(nx, ny, .26); m.take.position.y = ty; const lift = max(0, cos(th)); m.feed.position.y = G.BED + .012 + .03 * lift - .05 * (1 - lift); m.feed.position.z = -(S.len === 'A' ? 0 : S.len) * .012 * sin(th);
    const cl = S.cloth !== 'none'; m.cloth.visible = cl; if (cl) { m.cloth.position.y = G.BED + .045 + now.thick; m.layers[1].position.y = now.thick + .012; paint(); }
    const red = S.wind ? null : m.topPath(ny, nx, ty - .03); if (red) { red.push(V(nx, ny + .05, .29), V(nx, ny + .05, .23)); const last = run.pts.at(-1), y = cl ? m.cloth.position.y + now.thick + .02 : G.BED + .05; if (cl && last) red.push(V(NX + last[0], y, max(.26 + last[1] - fed(), -1.1))); else red.push(V(nx - .02, y, -.05), S.cover ? V(nx - .9, y, .25) : V(nx - .05, y, -1)); } m.redT.set(red || []); m.blueT.set(S.wind ? [...m.windPath(m.wind.position.x), V(m.wind.position.x - w, m.wy0 + .3, 0)] : []); m.yarn.material = S.wind ? m.M.blue : m.M.red; m.arrow.visible = sel === 'wheel' || !!run.byHand;
  }
  // camera
  const VIEW = { card: [11.5, 7.6, 16.5, .1, 3.75, 0], share: [3.2, 7.6, 21.5, -2.1, 3.75, 0], /* these two only for the pictures on the homepage and in shared links */ all: [5.4, 7.4, 19.6, .15, 3.75, 0], needle: [-7.4, 7.2, 4.2, -3.3, 3.15, -.1], left: [-15.5, 6.6, 6.5, -2.4, 4, 0], back: [-6.5, 8.4, -17.5, -.2, 3.8, 0], wheel: [14.5, 7.4, 7.6, 3, 5, 0], top: [.6, 20.5, 5, .2, 4, 0], len: [3, 9.4, 7.6, 2.5, 6.5, .3], wid: [1.7, 7, 6.6, 1.6, 5.9, .6], pos: [1.7, 7, 6.6, 1.6, 5.9, .6], disc: [1.7, 12.6, 7.2, 1.6, 6.8, .1], tens: [-7.6, 5.4, 6, -3.9, 4.8, .3], press: [-4.8, 11, 6.2, -3.4, 7, 0], foot: [-8, 6.6, -5.8, -3.3, 4.4, -.5], cloth: [-7.4, 7.2, 4.2, -3.3, 3.15, -.1], knob: [12.6, 7.4, 4.4, 4.9, 6.1, 0], wind: [6.4, 10.6, 7.6, 3.9, 7.1, 0], cover: [-8.4, 7.9, .9, -3.45, 2.7, -.4], thread: [-10.5, 9.4, 12.5, -2.3, 5.4, 0], knee: [11, 5.5, 18, 2.4, 1.7, 2], light: [12, 3.8, 6.6, 4.5, 1.7, 0], plug: [13, 3.8, 3.4, 4.9, 1.5, -.3] };
  let fly = null, W = 1, H = 1, busy = 0; const wide = () => max(1, 1.36 / (W / H));
  look = id => { const v = VIEW[id]; if (!v) return; const to = V(v[3], v[4], v[5]), at = V(v[0], v[1], v[2]).sub(to).multiplyScalar(wide()).add(to); if (calm.matches) { cam.position.copy(at); oc.target.copy(to); oc.update(); wake(); return; } const s0 = new THREE.Spherical().setFromVector3(cam.position.clone().sub(oc.target)), s1 = new THREE.Spherical().setFromVector3(at.clone().sub(to)); while (s1.theta - s0.theta > PI) s1.theta -= 2 * PI; while (s1.theta - s0.theta < -PI) s1.theta += 2 * PI; fly = { t: 0, s0, s1, a: oc.target.clone(), b: to }; wake(); };
  // finger targets
  const spot = {}, at = { len: () => m.len.localToWorld(V(.02, 0, .46)), wid: () => m.wid.localToWorld(V(0, -.2, .22)), pos: () => V(wx(765), 5.69, m.pz + .16), disc: () => S.lid ? V(wx(703), 6.75, .3) : V(wx(703), 7.45, .15), tens: () => V(wx(140), 4.42, .86), press: () => V(wx(203), 7.62, .12), foot: () => m.lift.localToWorld(V(0, .12, -.68)), cloth: () => S.cloth === 'none' ? V(wx(285), G.BED + .06, .75) : V(wx(345), G.BED + .14, .3), wheel: () => V(5.18, 7.2, .72), knob: () => V(5.32, 6.15, .25), wind: () => m.wind.localToWorld(V(0, .72, 0)), cover: () => V(wx(180), G.BED + .08, -.95), thread: () => m.take.localToWorld(V(0, 0, .5)), knee: () => m.knee.localToWorld(V(0, .08, 2.6)), light: () => V(m.px + .2, 1.29, .6), plug: () => V(m.px + .42 + now.plug * 1.05, 1.54, -.6) };
  function spots() { const box = $('spots'); box.innerHTML = ''; for (const id of IDS) { const b = document.createElement('button'); b.className = 'spot'; b.innerHTML = '<span></span>'; b.firstChild.textContent = t.p[id]; b.setAttribute('aria-label', t.p[id]); b.onclick = () => tap(id); box.append(b); spot[id] = b; } box.classList.toggle('names', names); }
  const p2 = v => { const q = v.clone().project(cam); return [(q.x + 1) / 2 * W, (1 - q.y) / 2 * H, q.z]; }, eye = () => cam.position.toArray();
  function place() { for (const id of IDS) { const w = at[id](), [x, y, z] = p2(w), b = spot[id]; const off = z > 1 || x < 8 || x > W - 8 || y < 8 || y > H - 50 || (id === 'cover' && S.cloth !== 'none') || G.hidden(eye(), w.toArray()); b.hidden = off; if (!off) b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; } }
  marks = () => { for (const id of IDS) spot[id]?.setAttribute('aria-current', id === sel); };
  gl = { spots, look };

  // touching the machine itself
  const FLIP = { foot: 1, knob: 1, wind: 1, cover: 1, light: 1, plug: 1 }; const ray = new THREE.Raycaster(), hit = (x, y) => { ray.setFromCamera(new THREE.Vector2(x / W * 2 - 1, 1 - y / H * 2), cam); for (const h of ray.intersectObjects(m.pick, false)) { if (h.object.userData.id === 'cloth' && S.cloth === 'none' && m.layers.includes(h.object)) continue; if (!G.hidden(eye(), h.point.toArray())) return { id: h.object.userData.id, p: h.point }; } return null; };
  function tap(id) { if (id === 'thread' || !FLIP[id] && id !== 'disc') return pickPart(id); const first = sel !== id; pickPart(id); if (id === 'disc') { if (!S.lid || !first) set('lid', S.lid ? 0 : 1); } else toggle(id); }
  let grab = null; const xy = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', e => { if (!e.isPrimary || e.button) return; const [x, y] = xy(e), h = hit(x, y); grab = { x, y, lx: x, ly: y, id: h?.id, p: h?.p, moved: false, v: S[h?.id], th: run.th }; if (h && ['len', 'wid', 'pos', 'tens', 'press', 'wheel', 'knee'].includes(h.id)) { oc.enabled = false; grab.drag = 1; cv.setPointerCapture(e.pointerId); if (h.id === 'wheel') { stop(true); run.goal = null; } } }, true);
  cv.addEventListener('pointermove', e => { const [x, y] = xy(e); if (!grab) { if (e.pointerType === 'mouse') cv.style.cursor = hit(x, y) ? 'pointer' : 'grab'; return; } if (!grab.moved && Math.hypot(x - grab.x, y - grab.y) < 6) return; if (!grab.moved) { grab.moved = true; if (grab.drag && grab.id !== sel) pickPart(grab.id, false); } if (!grab.drag) return; const g = grab, near = (list, f) => list.reduce((b, v) => { const [a, c] = p2(f(v)), d = Math.hypot(a - x, c - y); return d < b[0] ? [d, v] : b; }, [1e9])[1];
    if (g.id === 'len') set('len', near(LEN, v => { const s = G.around(wx(853), rad(v === 'A' ? -4 : 49 + v * 8.6)); return V(...s.p.map((q, i) => q + s.n[i] * .4)); }));
    else if (g.id === 'wid') set('wid', near([0, 1, 2, 3, 4], v => V(wx(650 + 15 * v), 5.5, m.pz + .25)));
    else if (g.id === 'pos') { const d = (x - g.x) * (cam.position.z > 0 ? 1 : -1), a = { L: -1, M: 0, R: 1 }[g.v]; set('pos', 'LMR'[max(-1, min(1, a + round(d / 34))) + 1]); }
    else if (g.id === 'tens') set('tens', max(3, min(7, g.v + round((g.y - y) / 26))));
    else if (g.id === 'press') set('press', max(-2, min(2, g.v + round((g.x - x) * (cam.position.z > 0 ? 1 : -1) / 30))));
    else if (g.id === 'knee') { if (x - g.x > 14 && !run.on) go(); if (x - g.x > 14) { const v = min(2, floor((x - g.x) / 60)); if (v !== S.speed) { S.speed = v; drawSpeed(); drawTool(); } } else if (run.on) stop(); }
    else if (g.id === 'wheel') { const r = g.p.clone().sub(V(g.p.x, 6.15, 0)), tan = V(0, -r.z, r.y).normalize(), a = p2(g.p), b = p2(g.p.clone().addScaledVector(tan, .2)), dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, along = ((x - g.lx) * dx + (y - g.ly) * dy) / l / (l / .2) / r.length(); g.lx = x; g.ly = y; if (along > 0) { g.sum = (g.sum || 0) + along; turn(along, 1); run.byHand = 1; const u = cos(run.th) > .8, dn = cos(run.th) < -.55; if ((u || dn) && (g.said ?? (cos(g.th) > .8)) !== u) { g.said = u; say('wheel'); drawSeam(); } check(); } else if (along < -.004) { run.wrong += -along; if (run.wrong > .5) { run.wrong = -3; say('wheel', [t.m.wrongDo, t.m.wrongWhy, t.m.wrong]); } } wake(); }
  });
  const drop = () => { if (!grab) return; const g = grab; grab = null; oc.enabled = true; run.byHand = 0; run.wrong = 0; if (g.id === 'knee' && g.moved) stop(); if (!g.moved && g.id) tap(g.id); else if (g.id === 'wheel' && g.sum > .15) { if (cos(run.th) > .8 || cos(run.th) < -.55 || S.knob) say('wheel'); else say('wheel', [t.m.wheel(facts())[0], t.w.wheel]); after(); } wake(); }; cv.addEventListener('pointerup', drop); cv.addEventListener('pointercancel', () => { if (grab) { grab.moved = true; drop(); } });

  // one picture
  const size = () => { const r = $('stage').getBoundingClientRect(), o = W / H; W = max(1, r.width); H = max(1, r.height); R.setPixelRatio(min(devicePixelRatio || 1, W * H > 9e5 ? 1.5 : 2)); R.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); return o; };
  let raf = 0, last = 0, idle = 0;
  function frame(ts) {
    raf = 0; const dt = min(.05, (ts - last) / 1000 || .016); last = ts; let act = false; const g = goal();
    for (const k in g) { const d = g[k] - now[k]; if (abs(d) > .0015) { now[k] += calm.matches ? d : d * (1 - Math.exp(-dt * (k === 'knee' ? 14 : 9))); act = true; } else now[k] = g[k]; }
    const want = run.on && S.plug ? [.9, 2, 3.4][S.speed] : 0; run.v += (want - run.v) * (1 - Math.exp(-dt * (want ? 6 : 16))); if (!want && run.v < .05) run.v = 0; if (run.v) { turn(run.v * 2 * PI * dt * (S.knob ? 1.6 : 1)); act = true; if (run.on) check(); }
    if (run.goal !== null) { act = true; const d = run.goal - (S.knob ? run.kg ?? (run.kg = run.th) : run.th), q = min(d, dt * 5.2); if (S.knob) run.kg += q; turn(max(q, 0), 1); if (d <= q + 1e-6) { if (!S.knob) run.th = run.goal; run.goal = null; run.kg = undefined; handDone(); } }
    if (fly) { fly.t = min(1, fly.t + dt / .9); const e = fly.t < .5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2, s = new THREE.Spherical(fly.s0.radius + (fly.s1.radius - fly.s0.radius) * e, fly.s0.phi + (fly.s1.phi - fly.s0.phi) * e, fly.s0.theta + (fly.s1.theta - fly.s0.theta) * e); oc.target.lerpVectors(fly.a, fly.b, e); cam.position.setFromSpherical(s).add(oc.target); cam.lookAt(oc.target); if (fly.t === 1) fly = null; act = true; } else if (oc.update()) act = true;
    pose(); fill.position.copy(cam.position); R.render(sc, cam); place(); idle = act || grab?.moved ? 0 : idle + 1; if (idle < 3) wake();
  }
  wake = () => { if (!raf) raf = requestAnimationFrame(frame); };
  size(); { const v = VIEW.all, to = V(v[3], v[4], v[5]); oc.target.copy(to); cam.position.set(v[0], v[1], v[2]).sub(to).multiplyScalar(wide()).add(to); oc.update(); } spots(); marks(); const ro = new ResizeObserver(() => { const o = size(); if (abs(o / (W / H) - 1) > .15 && !fly) cam.position.sub(oc.target).multiplyScalar(wide() / max(1, 1.36 / o)).add(oc.target); idle = 0; wake(); }); ro.observe($('stage')); $('wait').hidden = true; if (job) begin(); wake();
}
function start(d) {
  const nav = (navigator.language || 'en').slice(0, 2), saved = keep.get('lang'); L = BASE ? HTML.lang : T[saved] ? saved : T[nav] ? nav : 'en'; names = !!keep.get('names'); aloud = !!keep.get('aloud');
  if (d?.S) { S = { ...FRESH, ...d.S }; if (T[d.L]) L = d.L; job = d.job && JOBS[d.job.k] ? d.job : null; Object.assign(run, d.run || {}); }
  run.x = run.x1 = needleX(0); all(); three().catch(e => { console.error(e); m = null; document.body.classList.add('no3d'); $('wait').textContent = t.no3d; });
}
const hot = window.claude?.hot; hot?.snapshot?.(() => ({ S, L, job: job && { k: job.k, i: job.i, at: job.at }, run: { th: run.th, n: run.n, hand: run.hand, fed: run.fed, pts: run.pts, i: run.i } }));
window.elna = { S: () => S, run, set, look: id => look(id), job: () => job, machine: () => m, name: id => t.p[id], startJob, go, stop, byHand, pickPart, ok: () => !!m };
hot?.ready ? hot.ready(start) : start(hot?.data ?? {});
