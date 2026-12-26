// What each step adds to the drawing: l = line, g = light guide line, c = curve, p = points to mark, n = number beside a line
export function drawing(d) {
  const { P, v, w } = d, x = d.arm || d.neck, S = [];
  const s = (id, o) => S.push({ id, ...o });
  s('cb', { l: [['A', 'B']], p: ['A', 'B'], n: [['A', 'B', P.B[1] - 1.5]] });
  s('top', { l: [['A', 'C']], p: ['C'], n: [['A', 'C', 1.5]] });
  s('bust', { l: [['D', 'E']], p: ['D', 'E'], n: [['A', 'D', P.D[1] - 1.5], ['D', 'E', w]] });
  s('waist', { l: [['B', 'F']], p: ['F'], n: [['B', 'F', w]] });
  s('cf', { l: [['F', 'G'], ['G', 'C']], p: ['G'] });
  s('arm', { l: [['H', 'I']], p: ['H', 'I'], n: [['A', 'H', P.H[1] - 1.5]] });
  s('neckb', { c: [d.neckB], p: ['J'], n: [['C', 'J', P.J[0], -1]] });
  s('neckf', { c: [d.plain.neckF], p: ['K', 'L'], n: [['K', 'G', w - P.K[0]], ['G', 'L', P.L[1]]] });
  s('guideb', { g: [[P.N, [P.O[0] + 2.5, P.N[1]]]], p: ['N'], n: [['A', 'N', P.N[1] - 1.5]] });
  s('shb', { l: [['J', 'O']], p: ['O'], n: [['J', 'O', v.sh + 1.5]] });
  s('dartb', { g: [[[0, 16.5], [P.P[0] + 1.5, 16.5]]], l: [['P', 'Q'], ['Q', 'R']], p: ['P', 'Q', 'R'], n: [['A', [0, 16.5], 15], ['Q', [P.P[0], 16.5], 3], ['P', 'R', 1.5, -1]] });
  s('bp', { g: [['M', 'S']], p: ['BP', 'S'], n: [['BP', 'E', v.bp]] });
  s('dartf', { l: [['K', 'U'], ['U', 'T']], p: ['T', 'U'], n: [['T', 'K', v.dart], ['U', 'BP', 1]] });
  s('shf', { g: [[P.L1, [P.V[0] - 2, P.V[1]]]], l: [['T', 'V']], p: ['V'], n: [['V', 'T', v.sh], ['L', P.L1, .5]] });
  s('backw', { g: [['W', 'X']], p: ['W', 'X', 'Z'], n: [['H', 'W', P.W[0]]] });
  s('frontw', { g: [['A1', 'A2'], ['A1', [v.leg, P.H[1]]]], p: ['A1', 'A2'], n: [['A1', [v.leg, P.H[1]], v.bp + .5], ['A1', 'A2', P.A1[1] - P.A2[1]]] });
  s('side', { g: [['A3', 'A4']], p: ['A3', 'A4'] });
  s('help', { g: [['W', 'B1'], ['A1', 'B2']], p: ['B1', 'B2'], n: [['W', 'B1', 2.5, -1], ['A1', 'B2', 1.5, 1]] });
  s('armb', { c: [d.plain.armB] }); s('armf', { c: [d.plain.armF] });
  s('low', { l: [['B', 'F2']], p: ['F2'], n: [['F', 'F2', v.low, -1]] });
  if (d.has) { s('take', { mark: [P.C2, P.A4, [P.S[0], P.S[1]]] }); s('wdb', { l: [['d1', 'C1'], ['C1', 'd2']], p: ['C1', 'C2'], n: [['d1', 'C2', v.take / 2, 'l'], ['C2', 'd2', v.take / 2, 'r']] }); s('sides', { l: [['A3', 'sb'], ['A3', 'sf']], p: [], n: [['sb', P.ax, v.take / 3, 'l'], [P.ax, 'sf', v.take * 2 / 3, 'r']] }); s('wdf', { l: [['e1', 'fd'], ['fd', 'e2']], p: ['fd'], n: [['e1', P.sx, v.take / 2, 'l'], [P.sx, 'e2', v.take / 2, 'r']] }); }
  else s('sides0', { l: [['A3', 'A4']] });
  if (x) s('mine', { c: [...(d.arm ? [d.armB, d.armF] : []), ...(d.neck ? [d.neckF] : [])], p: [] });
  s('trace', { piece: ['all'] }); s('allow', { piece: ['cut'] });
  return S;
}
export const SEW = [['paper', ['cut']], ['fold', ['fold', 'grain']], ['cutout', ['cut']], ['mark', ['b0', 'b1', 'f0', 'f1']], ['s1', ['b0']], ['s2', ['b1']], ['s3', ['f0']], ['s4', ['f1']], ['press', ['b0', 'b1', 'f0', 'f1']], ['trim', ['f0']], ['shoulder', ['shoulder']], ['sideseam', ['sideseam']], ['press2', ['shoulder', 'sideseam']], ['try', ['cb']], ['look', []]];

const f1 = q => q.toFixed(2), path = (p, z) => 'M' + p.map(q => f1(q[0]) + ' ' + f1(q[1])).join('L') + (z ? 'Z' : '');
const NAME = { L2: 'L', F2: 'F₂', fd: '' };
export function stepSVG(d, S, i, fmt, alt) {
  const { P, w } = d, at = q => typeof q === 'string' ? P[q] : q, H = P.F2[1], out = [], cur = S[i];
  if (cur.piece) return pieceSVG(d, cur.piece[0] === 'cut' ? ['cut'] : ['trace'], alt, cur.piece[0] !== 'cut');
  // zoom in on what this step draws, keeping some of the drawing around it
  const act = [...(cur.p || []).map(at), ...[...(cur.l || []), ...(cur.g || [])].flat().map(at), ...(cur.c || []).flat(), ...(cur.n || []).flatMap(n => [at(n[0]), at(n[1])]), ...(cur.mark || [])], FW = w + 9, FH = H + 9, lo = k => Math.min(...act.map(q => q[k])), hi = k => Math.max(...act.map(q => q[k]));
  let k = Math.min(1, Math.max(.36, (hi(0) - lo(0)) * 1.45 / FW, (hi(1) - lo(1)) * 1.45 / FH)); if (k > .8) k = 1; const vw = FW * k, vh = FH * k, cl = (a, b, c) => Math.max(b, Math.min(c, a)), vx = cl((lo(0) + hi(0)) / 2 - vw / 2, -4.5, w + 4.5 - vw), vy = cl((lo(1) + hi(1)) / 2 - vh / 2, -4.5, H + 4.5 - vh);
  const seg = (a, b, c) => out.push(`<path class="${c}" d="${path([at(a), at(b)])}"/>`);
  const show = (s, on) => { const z = on ? ' on' : ''; for (const [a, b] of s.g || []) seg(a, b, 'g' + z); for (const [a, b] of s.l || []) seg(a, b, 'l' + z); for (const c of s.c || []) out.push(`<path class="l${z}" d="${path(c)}"/>`); if (on) for (const m of s.mark || []) out.push(`<circle class="ring" cx="${f1(m[0])}" cy="${f1(m[1])}" r="2.6"/>`); };
  S.slice(0, i).forEach(s => show(s, false)); show(cur, true);
  const names = {}; S.slice(0, i + 1).forEach((s, j) => (s.p || []).forEach(q => names[q] = j === i)); const LEFT = ['K', 'T', 'V', 'A1', 'A2', 'B2', 'P'], used = [], free = (x, y, r) => used.every(u => Math.hypot(u[0] - x, u[1] - y) > (u[2] + r) * k);
  for (const [a, b, n, side] of cur.n || []) { const A = at(a), B = at(b), c = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], vert = Math.abs(A[0] - B[0]) < Math.abs(A[1] - B[1]), s = fmt(n), wd = (s.length * 1.15 + 1.4) * k, h = 2.9 * k, right = side ? side > 0 : c[0] < w / 2 || c[0] > w - 1 || LEFT.includes(a), edge = side === 'l' || side === 'r', x = edge ? (side === 'l' ? A[0] - wd / 2 - .3 : B[0] + wd / 2 + .3) : vert ? c[0] + (right ? 1 : -1) * (wd / 2 + k) : c[0], y = vert && !edge ? c[1] : c[1] + (edge ? 1 : side || 1) * (c[1] < 4 ? 2.6 : 2.4) * k; used.push([x, y, 1.3]); out.push(`<rect class="tag" x="${f1(x - wd / 2)}" y="${f1(y - h / 2)}" width="${f1(wd)}" height="${f1(h)}" rx="${f1(h / 2)}"/><text class="num" x="${f1(x)}" y="${f1(y + .75 * k)}" text-anchor="middle">${s}</text>`); }
  for (const q of Object.keys(names).sort((a, b) => names[b] - names[a])) { const [px, py] = P[q], on = names[q]; if (px < vx || px > vx + vw || py < vy || py > vy + vh) continue; out.push(`<circle class="dot${on ? ' on' : ''}" cx="${f1(px)}" cy="${f1(py)}" r="${f1((on ? .55 : .3) * k)}"/>`); const t = NAME[q] ?? q; if (!t) continue; const left = px < 1 || LEFT.includes(q) ? -1 : 1, up = py < 1 ? -1.1 : ['S', 'A4', 'C2', 'B', 'F', 'W', 'C1'].includes(q) ? -.8 : q === 'F2' ? 2 : q === 'B1' || q === 'B2' ? -.6 : .7, x = px + left * .9 * k, y = py + up * k, mx = x + left * t.length * .7 * k; if (!on && !free(mx, y - .5 * k, .75)) continue; used.push([mx, y - .5 * k, on ? 1.2 : .75]); out.push(`<text class="nm${on ? ' on' : ''}" x="${f1(x)}" y="${f1(y)}" text-anchor="${left < 0 ? 'end' : 'start'}">${t}</text>`); }
  return `<svg viewBox="${f1(vx)} ${f1(vy)} ${f1(vw)} ${f1(vh)}" style="--k:${k.toFixed(3)}" role="img" aria-label="${alt}">${out.join('')}</svg>`;
}
export const gap = d => { const x = p => p.map(q => q[0]); return Math.max(...x(d.back.cut)) + 2.5 - Math.min(...x(d.front.cut)); };
export function pieceSVG(d, on = [], alt = '', bare = false, names = {}, id = '') {
  const g = gap(d), mv = p => p.map(([x, y]) => [x + g, y]), out = [], is = k => on.includes(k) ? ' on' : '', fr = d.front, bk = d.back, W = d.w + g;
  let more = 0; if (id === 'fold' || id === 'cutout') out.push(`<path class="cloth" d="${path([[-2.8, -2.6], [W, -2.6], [W, d.P.F2[1] + 3], [-2.8, d.P.F2[1] + 3]], 1)}"/><path class="edge" d="${path([[W, -2.6], [W, d.P.F2[1] + 3]])}"/>`);
  if (bare) { const b = [d.P.A, ...d.neckB, d.P.P, d.P.Q, d.P.R, ...d.armB, d.P.sb, ...(d.has ? [d.P.d2, d.P.C1, d.P.d1] : []), d.P.B], f = [...d.neckF.slice().reverse(), d.P.U, d.P.T, ...d.armF, d.P.sf, ...(d.has ? [d.P.e1, d.P.fd, d.P.e2] : []), d.P.F2]; out.push(`<path class="pc on" d="${path(b, 1)}"/><path class="pc on" d="${path(mv(f), 1)}"/>`); }
  else {
    out.push(`<path class="pc${is('cut')}" d="${path(bk.cut, 1)}"/><path class="pc${is('cut')}" d="${path(mv(fr.cut), 1)}"/>`);
    const sew = (p, k) => out.push(`<path class="sw${is(k)}" d="${path(p)}"/>`); sew(bk.sew[0], 'cb'); sew(bk.sew[1], 'shoulder'); sew(bk.sew[2], 'sideseam'); sew(mv(fr.sew[0]), 'shoulder'); sew(mv(fr.sew[1]), 'sideseam'); out.push(`<path class="fo${is('fold')}" d="${path(mv(fr.fold))}"/>`);
    bk.darts.forEach((q, i) => out.push(`<path class="da${is('b' + i)}" d="${path(q)}"/>`)); fr.darts.forEach((q, i) => out.push(`<path class="da${is('f' + i)}" d="${path(mv(q))}"/>`));
    const [a, b] = bk.grain; out.push(`<path class="gr${is('grain')}" d="${path([a, b])}M${f1(a[0] - .7)} ${f1(a[1] + 1.4)}L${f1(a[0])} ${f1(a[1])}L${f1(a[0] + .7)} ${f1(a[1] + 1.4)}M${f1(b[0] - .7)} ${f1(b[1] - 1.4)}L${f1(b[0])} ${f1(b[1])}L${f1(b[0] + .7)} ${f1(b[1] - 1.4)}"/>`);
  }
  const arrow = (x, y, s) => out.push(`<path class="go" d="M${f1(x)} ${f1(y)}h${3.4 * s}m${-1.2 * s} -1.2l${1.2 * s} 1.2l${-1.2 * s} 1.2"/>`);
  if (id === 'press') { arrow(d.P.P[0] - .6, 8, -1); arrow(d.P.K[0] + g + .4, 12, 1); if (d.has) { arrow(d.P.d1[0] - .4, d.P.B[1] - 5, -1); arrow(d.P.e2[0] + g + .6, d.P.B[1] - 5, 1); } }
  if (id === 'trim') out.push(`<circle class="ring" cx="${f1((d.P.K[0] + d.P.T[0]) / 2 + g)}" cy="1.2" r="3.9"/>`);
  if (id === 'shoulder' || id === 'sideseam' || id === 'press2') { const no = (q, n) => out.push(`<circle class="no" cx="${f1(q[0])}" cy="${f1(q[1])}" r="1.9"/><text class="non" x="${f1(q[0])}" y="${f1(q[1] + .85)}" text-anchor="middle">${n}</text>`), P = d.P, sh = id !== 'sideseam', si = id !== 'shoulder'; if (sh) { no([(P.R[0] + P.O[0]) / 2, P.O[1] + 1.6], 1); no([(P.V[0] + P.T[0]) / 2 + g + .6, P.V[1] / 2 + 2.4], 1); } if (si) { const n = sh ? 2 : 1; no([P.A3[0] - 3.4, P.D[1] + 12], n); no([P.A3[0] + g + 4.2, P.D[1] + 12], n); } }
  // close-up of a folded dart: 1 the fold, 2 where to start sewing, 3 the knot at the tip
  if (/^s[1-4]$/.test(id)) { more = 23; const X = W + 3, up = id === 's1' || id === 's3', Y = y => up ? y : 34 - y, p = a => path(a.map(([x, y]) => [X + x, Y(y)])), no = (x, y, n) => out.push(`<circle class="no" cx="${f1(X + x)}" cy="${f1(Y(y))}" r="1.9"/><text class="non" x="${f1(X + x)}" y="${f1(Y(y) + .85)}" text-anchor="middle">${n}</text>`); out.push(`<path class="pc" d="${p([[1, 5], [15, 5], [15, 31], [1, 31]])}Z"/><path class="tuck" d="${p([[9, 5], [15, 5], [15, 24]])}Z"/><path class="edge" d="${p([[15, 5], [15, 31]])}"/><path class="stitch" d="${p([[9, 5], [15, 24]])}"/><path class="thread" d="${p([[15, 24], [16.6, 25.4], [16, 27], [18, 28.4]])}"/><path class="thread" d="${p([[15, 24], [17.2, 24.6], [18.6, 26.2]])}"/>`); no(17.6, 11, 1); no(7.4, 2.6, 2); no(17.8, 21.6, 3); }
  const y = d.P.D[1] + 4; if (names.back) out.push(`<text class="pn" x="${f1((d.P.d2[0] + d.P.sb[0]) / 2)}" y="${f1(y)}" text-anchor="middle">${names.back}</text><text class="ps" x="${f1((d.P.d2[0] + d.P.sb[0]) / 2)}" y="${f1(y + 2.4)}" text-anchor="middle">${names.back2}</text><text class="pn" x="${f1((d.P.sf[0] + d.P.e1[0]) / 2 + g)}" y="${f1(y)}" text-anchor="middle">${names.front}</text><text class="ps" x="${f1((d.P.sf[0] + d.P.e1[0]) / 2 + g)}" y="${f1(y + 2.4)}" text-anchor="middle">${names.front2}</text>`);
  return `<svg viewBox="-3 -3 ${f1(W + 4.5 + more)} ${f1(d.P.F2[1] + 7)}" role="img" aria-label="${alt}">${out.join('')}</svg>`;
}
