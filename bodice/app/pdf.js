// Writes the full-size pattern as an A4 PDF, right in the browser. 1 cm in the drawing is 1 cm on paper.
import { gap } from './steps.js';
const CM = 72 / 2.54, PW = 21, PH = 29.7, MX = 1, MY = 1, FW = PW - 2 * MX, FH = PH - 2 * MY;
const WIN = { '’': 146, '‘': 145, '“': 147, '”': 148, '„': 132, '–': 150, '…': 133, '•': 149 }, enc = s => [...s].map(c => { const k = WIN[c] ?? c.charCodeAt(0); return '()\\'.includes(c) ? '\\' + c : k < 127 && k > 31 ? c : k < 256 ? '\\' + k.toString(8).padStart(3, '0') : '?'; }).join('');
const f = x => (Math.round(x * 1000) / 1000).toString();
const AV = { i: .22, l: .22, j: .22, t: .28, f: .28, r: .33, ' ': .28, '.': .28, ',': .28, m: .83, w: .72, M: .83, W: .94, I: .28 }, wide = (s, z, b) => [...s].reduce((a, c) => a + (AV[c] ?? (c >= 'A' && c <= 'Z' ? .69 : .545)), 0) * z * (b ? 1.06 : 1);
class Page {
  constructor() { this.o = []; } raw(s) { this.o.push(s); return this; }
  pt(x, y) { return f(x * CM) + ' ' + f((PH - y) * CM); }
  line(p, { w = .8, dash = '', close, fill, grey = 0 } = {}) { this.raw(`${f(w)} w [${dash}] 0 d ${grey} G ${fill !== undefined ? fill + ' g ' : ''}${p.map((q, i) => this.pt(...q) + (i ? ' l' : ' m')).join(' ')} ${close ? 'h ' : ''}${fill !== undefined ? 'B' : 'S'} 0 g`); return this; }
  text(x, y, s, z = 10, { bold, rot = 0, mid, grey = 0 } = {}) { const c = Math.cos(rot), n = Math.sin(rot), a = mid ? wide(s, z, bold) / 2 / CM : 0; this.raw(`BT ${grey} g /${bold ? 'B' : 'R'} ${z} Tf ${f(c)} ${f(n)} ${f(-n)} ${f(c)} ${this.pt(x - a * c, y + a * n)} Tm (${enc(s)}) Tj ET 0 g`); return this; }
  para(x, y, s, w, z = 10.5, lead = 1.38, o = {}) { let l = ''; for (const k of s.split(' ')) { if (wide(l + ' ' + k, z, o.bold) / CM > w && l) { this.text(x, y, l, z, o); y += z * lead / CM; l = k; } else l = l ? l + ' ' + k : k; } this.text(x, y, l, z, o); return y + z * lead / CM; }
}
export function pattern(d, T, facts) {
  const g = gap(d), mv = p => p.map(([x, y]) => [x + g, y]), all = [...d.back.cut, ...mv(d.front.cut)], x0 = Math.min(...all.map(q => q[0])) - .6, x1 = Math.max(...all.map(q => q[0])) + .6, y0 = Math.min(...all.map(q => q[1])) - .6, y1 = Math.max(...all.map(q => q[1])) + .6;
  const cols = Math.ceil((x1 - x0) / FW - 1e-6), rows = Math.ceil((y1 - y0) / FH - 1e-6), ox = x0 - (cols * FW - (x1 - x0)) / 2, oy = y0 - Math.min(1, (rows * FH - (y1 - y0)) / 2), N = cols * rows, pages = [];
  const { P } = d;
  function piece(p, X, Y, k = 1, small) {
    const t = q => [X + (q[0] - ox) * k, Y + (q[1] - oy) * k], L = (a, o) => p.line(a.map(t), o), s = small ? .4 : 1;
    L(d.back.cut, { w: 1.3 * s, close: true }); L(mv(d.front.cut), { w: 1.3 * s, close: true }); if (!small) { for (const a of d.back.sew) L(a, { w: .6, dash: '4 3' }); for (const a of d.front.sew) L(mv(a), { w: .6, dash: '4 3' }); }
    for (const a of d.back.darts) L(a, { w: .8 * s }); for (const a of d.front.darts) L(mv(a), { w: .8 * s }); if (small) return;
    L([[0, P.D[1]], [P.A3[0] - .6, P.D[1]]], { w: .4, dash: '1 3' }); L(mv([[P.A3[0] + .9, P.D[1]], [d.w, P.D[1]]]), { w: .4, dash: '1 3' });
    const tx = (q, m, z, o) => p.text(...t(q), m, z, o), arrow = (a, b) => { L([a, b], { w: 1 }); for (const [q, e] of [[a, 1], [b, -1]]) L([[q[0] - .25, q[1] + .6 * e], q, [q[0] + .25, q[1] + .6 * e]], { w: 1, close: true, fill: 0 }); };
    arrow(...d.back.grain); tx([d.back.grain[0][0] - .25, (d.back.grain[0][1] + d.back.grain[1][1]) / 2 + 4], T.grain, 10, { rot: Math.PI / 2 }); tx([-.35, P.D[1] - 2], T.cb, 10, { rot: Math.PI / 2 });
    const fx = d.w + g; L([[fx - .1, 14], [fx - 1.6, 14], [fx - 1.6, P.F2[1] - 6], [fx - .1, P.F2[1] - 6]], { w: 1 }); for (const y of [14, P.F2[1] - 6]) L([[fx - .6, y - .25], [fx, y], [fx - .6, y + .25]], { w: 1, close: true, fill: 0 }); tx([fx - 1.9, P.D[1] + 5], T.onfold, 10, { rot: Math.PI / 2 });
    const nx = (P.d2[0] + P.sb[0]) / 2; tx([nx, P.D[1] + 4], T.back, 20, { bold: 1, mid: 1 }); tx([nx, P.D[1] + 5], T.back2, 11, { mid: 1 }); const ux = (P.sf[0] + P.e1[0]) / 2 + g; tx([ux, P.D[1] + 4], T.front, 20, { bold: 1, mid: 1 }); tx([ux, P.D[1] + 5], T.front2, 11, { mid: 1 });
    for (const [q, m] of [['Q', 'Q'], ['C1', 'C1']]) if (q !== 'C1' || d.has) tx([P[q][0] + .3, P[q][1] + (q === 'Q' ? .5 : -.2)], m, 9); tx([P.BP[0] + g + .3, P.BP[1] + .1], 'BP', 9); { const b = [P.BP[0] + g, P.BP[1]]; L([[b[0] - .3, b[1]], [b[0] + .3, b[1]]], { w: .8 }); L([[b[0], b[1] - .3], [b[0], b[1] + .3]], { w: .8 }); }
    // notches: two at the back armhole, one at the front
    for (const y of [-.25, .25]) L([[P.Z[0], P.Z[1] + y], [P.Z[0] - .6, P.Z[1] + y]], { w: 1.2 }); L(mv([[P.A2[0], P.A2[1]], [P.A2[0] + .6, P.A2[1]]]), { w: 1.2 });
    const so = (a, b, m) => { const c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], r = -Math.atan2(b[1] - a[1], b[0] - a[0]); tx([c[0] - Math.sin(-r) * -0, c[1] + .45], m, 8, { rot: r }); }; so(P.J, P.P, T.sa); so([P.V[0] + g, P.V[1]], [P.T[0] + g, P.T[1]], T.sa);
  }
  const p1 = new Page(); let y = 2.2; p1.text(1.6, y, T.title, 22, { bold: 1 }); y = p1.para(1.6, y + .9, T.sub, 17.8, 10.5); y += .35; p1.text(1.6, y, T.nums, 13, { bold: 1 }); y += .6;
  facts.forEach(([a, b], i) => { const c = i % 3; p1.text(1.6 + c * 6, y, a, 9.5); p1.text(1.6 + c * 6 + 4.6, y, b, 9.5, { bold: 1 }); if (c === 2 || i === facts.length - 1) y += .52; }); y += .4;
  const sq = y; p1.text(1.6, y, T.printT, 13, { bold: 1 }); y += .62; for (const s of T.print(N)) y = p1.para(1.6, y, s, 11.2, 10.5) + .12; p1.line([[14.2, sq], [19.2, sq], [19.2, sq + 5], [14.2, sq + 5]], { w: .8, close: true }); p1.text(16.7, sq + 2.4, '5 × 5 cm', 12, { bold: 1, mid: 1 }); p1.text(16.7, sq + 3, T.square, 9.5, { mid: 1 });
  y = Math.max(y, sq + 5.6) + .3; p1.text(1.6, y, T.tapeT, 13, { bold: 1 }); y += .62; for (const s of T.tape) y = p1.para(1.6, y, s, 17.8, 10.5) + .12; y += .3;
  const k = Math.min(17.8 / (cols * FW), (27.4 - y) / (rows * FH), .25), mw = cols * FW * k, mx = (PW - mw) / 2; piece(p1, mx, y, k, true); for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { p1.line([[mx + c * FW * k, y + r * FH * k], [mx + (c + 1) * FW * k, y + r * FH * k], [mx + (c + 1) * FW * k, y + (r + 1) * FH * k], [mx + c * FW * k, y + (r + 1) * FH * k]], { w: .5, close: true, grey: .45 }); p1.text(mx + c * FW * k + .2, y + r * FH * k + .5, String(r * cols + c + 2), 10, { bold: 1 }); } pages.push(p1);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const p = new Page(); p.raw(`q ${f(MX * CM)} ${f(MY * CM)} ${f(FW * CM)} ${f(FH * CM)} re W n`); piece(p, MX - c * FW, MY - r * FH);
    const join = (x, y, n) => { p.line([[x - .8, y], [x, y - .8], [x + .8, y], [x, y + .8]], { w: .8, close: true }); return n; }, put = (x, y, n, dx, dy) => { join(x, y, n); p.text(x + dx, y + dy, String(n), 10, { bold: 1, mid: 1 }); };
    if (c < cols - 1) put(MX + FW, MY + FH / 2, r * (cols - 1) + c + 1, -.35, .13); if (c) put(MX, MY + FH / 2, r * (cols - 1) + c, .35, .13); const b = rows * (cols - 1); if (r < rows - 1) put(MX + FW / 2, MY + FH, b + r * cols + c + 1, 0, -.2); if (r) put(MX + FW / 2, MY, b + (r - 1) * cols + c + 1, 0, .45);
    p.raw('Q'); p.line([[MX, MY], [MX + FW, MY], [MX + FW, MY + FH], [MX, MY + FH]], { w: .5, close: true }); p.text(MX, MY - .25, `${T.page} ${r * cols + c + 2}. ${T.title}`, 8.5); p.text(MX + FW - 6.2, MY - .25, T.actual, 8.5); if (c < cols - 1) p.text(MX + FW + .45, MY + 9, T.trim, 8, { rot: Math.PI / 2 }); if (r < rows - 1) p.text(MX + 1, MY + FH + .45, T.trim, 8); pages.push(p);
  }
  const obj = ['<</Type/Catalog/Pages 2 0 R/ViewerPreferences<</PrintScaling/None>>>>', `<</Type/Pages/Count ${pages.length}/Kids[${pages.map((_, i) => 5 + i * 2 + ' 0 R').join(' ')}]>>`, '<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>', '<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold/Encoding/WinAnsiEncoding>>'];
  pages.forEach((p, i) => { const s = p.o.join('\n'); obj.push(`<</Type/Page/Parent 2 0 R/MediaBox[0 0 ${f(PW * CM)} ${f(PH * CM)}]/Resources<</Font<</R 3 0 R/B 4 0 R>>>>/Contents ${6 + i * 2} 0 R>>`, `<</Length ${s.length}>>\nstream\n${s}\nendstream`); });
  let out = '%PDF-1.4\n'; const at = []; obj.forEach((s, i) => { at.push(out.length); out += `${i + 1} 0 obj\n${s}\nendobj\n`; }); const xr = out.length; out += `xref\n0 ${obj.length + 1}\n0000000000 65535 f \n${at.map(a => String(a).padStart(10, '0') + ' 00000 n \n').join('')}trailer\n<</Size ${obj.length + 1}/Root 1 0 R>>\nstartxref\n${xr}\n%%EOF`;
  return { bytes: Uint8Array.from(out, c => c.charCodeAt(0)), pages: pages.length, cols, rows };
}
