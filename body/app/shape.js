// From measurements to a body: horizontal slices, each solved until the tape measure round it reads the right number.
// x = to the side, y = up (waist = 0), z = to the front. Centimetres.
const { PI, sin, cos, abs, min, max, hypot, sign, sqrt, exp } = Math, TAU = PI * 2;
export const step = (a, b, x) => { const t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// smooth curve through points without overshooting (monotone cubic)
export function curve(P) {
  const n = P.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d[i] = (P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]);
  m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]);
  return x => { if (x <= P[0][0]) return P[0][1]; if (x >= P[n - 1][0]) return P[n - 1][1]; let i = 0; while (x > P[i + 1][0]) i++;
    const h = P[i + 1][0] - P[i][0], t = (x - P[i][0]) / h, a = t * t * t, b = t * t; return P[i][1] * (2 * a - 3 * b + 1) + h * m[i] * (a - 2 * b + t) + P[i + 1][1] * (3 * b - 2 * a) + h * m[i + 1] * (a - b); };
}
// a tape measure pulled tight does not follow hollows
export function hull(p) {
  p = [...p].sort((a, b) => a[0] - b[0] || a[1] - b[1]); const turn = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const half = q => { const h = []; for (const x of q) { while (h.length > 1 && turn(h[h.length - 2], h[h.length - 1], x) <= 0) h.pop(); h.push(x); } h.pop(); return h; };
  return [...half(p), ...half(p.reverse())];
}
const around = p => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + hypot(a[0] - b[0], a[1] - b[1]); }, 0);
export const along = p => { let s = 0; for (let i = 1; i < p.length; i++) s += hypot(...p[i].map((c, j) => c - p[i - 1][j])); return s; };
const solve = (f, goal, a, b, n = 34) => { for (let i = 0; i < n; i++) { const c = (a + b) / 2; f(c) < goal ? a = c : b = c; } return (a + b) / 2; };

export function body(m, known = m) {
  // how steeply the shoulder falls from the neck: 20 degrees unless a front or back view gave it
  const SLOPE = (known.shape?.slope ?? 20) * PI / 180;
  const S = { p: 4, x0: m.points / 2, k: 1, yA: 0, b: 1, a: 1, h: 1, d: m.thigh / PI, q: .36, drop: 0 }, H = {}; let K, fn, zb0 = 0;
  // a side view (a video or a photo) can give the outline of the back, above and below the waist: how far it stands out behind the waist
  const B0 = known.shape?.back && [...known.shape.back].sort((a, b) => a[0] - b[0]), back = B0 && curve(B0), bTop = B0 ? max(0, B0[B0.length - 1][0]) : 0;
  // above the highest point given, the back goes back to its own shape over a few centimetres
  const seat = y => { if (!back) return 0; const q = max(H.end, min(bTop, y)), d = max(-.6 * fn.b(q), back(q) - (zb0 - fn.c(q) + fn.b(q))); return bTop > 0 && y > bTop - 4 ? d * (1 - step(bTop - 4, bTop + 2, y)) : d; };
  // where the legs meet: from the seated crotch depth if there is one, otherwise from the ankle up by the inside leg
  const crotch = () => min(H.hip - 1.5, max(H.hip - 16, known.depth !== undefined ? H.hip - (m.depth - m.waistHip) : H.hip - (m.waistAnkle - m.waistHip - 1.011 * m.inseam)));
  const heights = () => {
    H.nape = m.napeWaist * S.k; H.bust = H.nape * (1 - m.napeBust * S.b / m.napeWaist); H.arm = H.nape * (1 - m.armscye * S.a / m.napeWaist);
    H.neck = H.nape + 1.6; H.tip = H.neck - m.shoulder * sin(SLOPE); H.under = max(3.5, H.bust - 7); H.mid = H.arm + (H.tip - H.arm) * .42; H.hip = -m.waistHip * S.h; H.high = H.hip * .45; H.end = crotch(); H.top = H.neck + 5.5;
  };
  heights(); S.yA = H.bust;
  // [half width, depth to the front, depth to the back, how square the slice is, where its side sits]
  const deep = k => known.shape?.[k] ?? .74, oval = (g, ratio, share, n, c) => { const r = g / TAU, w = r * 1.16; return { w, wf: w, f: w * ratio * 2 * share, b: w * ratio * 2 * (1 - share), n, c }; };
  const nk = m.neck / TAU, tipX = nk * 1.1 + m.shoulder * cos(SLOPE);
  K = {
    end: oval(m.hip * .97, deep('hip'), .47, 2.8, -.8), hip: oval(m.hip, deep('hip'), .46, 2.25, -.8), high: oval(m.waist + (m.hip - m.waist) * .54, deep('high'), .5, 2.2, -.3), waist: oval(m.waist, deep('waist'), .52, 2.1, .2), under: oval(m.under, .74, .5, 2.2, 0),
    bust: oval((m.under + m.high) / 2, .74, .48, 2.25, -.2), arm: oval(m.high, .7, .46, 2.5, -.6), mid: { w: m.back / 2, wf: m.front / 2, f: 8.6, b: 9.4, n: 2.9, c: -1 },
    tip: { w: tipX, wf: tipX, f: 6.4, b: 7, n: 2.1, c: -1.6 }, neck: { w: nk * 1.1, wf: nk * 1.1, f: nk * 1.12, b: nk * 1.05, n: 2, c: -1 }, col: { w: nk, wf: nk, f: nk, b: nk, n: 2, c: .1 }, top: { w: nk * .97, wf: nk * .97, f: nk * .97, b: nk * .97, n: 2, c: .9 }
  };
  const ys = () => ({ end: H.end, hip: H.hip, high: H.high, waist: 0, under: H.under, bust: H.bust, arm: H.arm, mid: H.mid, tip: H.tip, neck: H.neck, col: H.neck + 2.2, top: H.top });
  const build = () => {
    const y = ys(), o = Object.keys(K).sort((a, b) => y[a] - y[b]), mk = q => curve(o.map(k => [y[k], K[k][q]])); fn = { w: mk('w'), wf: mk('wf'), f: mk('f'), b: mk('b'), n: mk('n'), c: mk('c') };
    // the shoulder itself is a straight line from the neck to the shoulder point
    const w = fn.w, wf = fn.wf, line = q => q <= H.tip || q >= H.neck ? null : K.tip.w + (K.neck.w - K.tip.w) * (q - H.tip) / (H.neck - H.tip); fn.w = q => line(q) ?? w(q); fn.wf = q => line(q) ?? wf(q); zb0 = fn.c(0) - fn.b(0);
  };
  const at = (t, y) => {
    const c = cos(t), s = sin(t), e = 2 / fn.n(y), front = step(-.35, .35, s), W = fn.w(y) + (fn.wf(y) - fn.w(y)) * front; let x = W * sign(c) * abs(c) ** e, z = fn.c(y) + (s > 0 ? fn.f(y) : fn.b(y) + seat(y)) * sign(s) * abs(s) ** e;
    if (s > 0) { // the bust
      const dy = y - S.yA, sy = dy > 0 ? max(6, (H.tip - S.yA) * .5) : max(4.6, (S.yA - H.under) * .82), ax = abs(x), v = (dy / sy) ** 2, out = ax > S.x0 ? ((ax - S.x0) / 6.6) ** 2 : 0, full = exp(-1.2 * (out + v) ** 1.2) * step(0, .55, s); let g = S.p * full;
      // between the two points the front stays full and only dips to a soft line, a little deeper lower down
      if (ax < S.x0) { const n = fn.n(y), q = min(1, S.x0 / fn.wf(y)), rib = fn.c(y) + fn.f(y) * (1 - q ** n) ** (1 / n), t = min(1, sqrt(ax * ax + 1.2) / S.x0); g -= (z - rib) * step(0, .7, full) * (1 - t * t) + g * (.3 + .2 * step(0, 1.2, -dy / sy)) * (1 - t) ** 1.6; }
      z += g; x += .16 * g * sign(x) * step(0, S.x0, ax);
    }
    return [x, y, z];
  };
  // a ring, level or tilted from yb at the back to yf in front
  const ring = (yb, yf = yb, n = 180) => { const zb = at(-PI / 2, yb)[2], zf = at(PI / 2, yf)[2]; return Array.from({ length: n }, (_, i) => { const t = i / n * TAU; let p = at(t, yb); if (yb !== yf) for (let j = 0; j < 4; j++) p = at(t, yb + (yf - yb) * (p[2] - zb) / (zf - zb)); return p; }); };
  const flat = r => { let a = r[0], b = r[0]; for (const p of r) { if (p[2] < a[2]) a = p; if (p[2] > b[2]) b = p; } const s = hypot(1, (b[1] - a[1]) / (b[2] - a[2])); return r.map(p => [p[0], p[2] * s]); };
  const girth = (yb, yf) => around(hull(flat(ring(yb, yf))));
  // where the armhole plate starts, front and back
  const PLATE = 4.6, arc = (y, dir) => { const pts = []; for (let i = 0; i <= 120; i++) { const p = at(dir * i / 120 * PI, y); if ((p[2] - fn.c(y)) * dir >= PLATE) pts.push(p); } return pts; };
  // front surface at a given x and y
  const frontAt = (x, y) => at(solve(t => -at(t, y)[0], -x, .02, PI - .02, 26), y);
  const chest = () => { const n = 40, a = [(K.neck.w + K.tip.w) / 2, (H.neck + H.tip) / 2], b = [m.points / 2, S.yA], P = []; for (let i = 0; i <= n; i++) { const q = i / n; P.push(i ? frontAt(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q) : [a[0], a[1], fn.c(a[1])]); }
    const L = hypot(b[0] - a[0], b[1] - a[1]), u = P.map((p, i) => [i / n * L, p[2], p]), up = []; for (const q of u) { while (up.length > 1 && (up[up.length - 1][0] - up[up.length - 2][0]) * (q[1] - up[up.length - 2][1]) - (up[up.length - 1][1] - up[up.length - 2][1]) * (q[0] - up[up.length - 2][0]) >= 0) up.pop(); up.push(q); } return up.map(q => q[2]); };
  const spine = (a, b) => Array.from({ length: 41 }, (_, i) => at(-PI / 2, a + (b - a) * i / 40));
  const apex = () => { let b = [0, 0, -99]; let k = 0; for (let i = 0; i <= 90; i++) { const p = at(i / 90 * PI / 2, S.yA); if (p[2] > b[2]) { b = p; k = i; } } for (let i = k - 1; i <= k + 1; i += .05) { const p = at(i / 90 * PI / 2, S.yA); if (p[2] > b[2]) b = p; } return b; };
  const scale = (k, q) => { for (const j of ['w', 'wf', 'f', 'b']) K[k][j] *= q; };
  // the crotch: down the middle of the front, under to the point between the legs, and up the middle of the back
  const centre = d => Array.from({ length: 41 }, (_, i) => at(d * PI / 2, H.end * (1 - i / 40))), rise = () => {
    const f = centre(1).reverse(), b = centre(-1).reverse(), zf = f[f.length - 1][2], zb = b[b.length - 1][2], X = [0, H.end - 1 - S.drop, zf - S.q * (zf - zb)], fp = along(f), bp = along(b);
    return { f: [...f, X], b: [X, ...[...b].reverse()], X, zf, zb, fp, bp, all: along([...f, X]) + along([X, ...b.reverse()]) };
  };
  // shoulder to shoulder across the top of the back, from one shoulder point up near the neck and down to the other
  const across = () => Array.from({ length: 61 }, (_, i) => { const u = i / 30 - 1; return at(-PI + PI * i / 60, H.tip + (H.nape - .6 - H.tip) * (1 - u * u)); });

  for (let r = 0; r < 12; r++) {
    build();
    for (const [k, y, g] of [['hip', H.hip, m.hip], ['waist', 0, m.waist], ['under', H.under, m.under]]) scale(k, g / girth(y));
    K.high = { ...oval(m.waist + (m.hip - m.waist) * .54, deep('high'), .5, 2.2, -.3) }; { const h = K.hip; K.end = { w: h.w * .985, wf: h.wf * .985, f: S.d / 2, b: S.d / 2, n: 2.6, c: h.c + (h.f - h.b) / 2 }; }
    { const g = girth(H.arm); K.arm.f *= 1 + (m.high / g - 1) * 1.3; K.arm.b *= 1 + (m.high / g - 1) * 1.3; K.arm.w = K.arm.wf *= 1 + (m.high / g - 1) * .7; }
    { const q = (m.under + m.high) / TAU / 2, u = K.under.w, a = K.arm.w; K.bust.w = K.bust.wf = min((u + a) / 2 * 1.01, q * 1.2); K.bust.f = (K.under.f + K.arm.f) / 2; K.bust.b = (K.under.b + K.arm.b) / 2 + .3; }
    K.mid.w *= m.back / along(arc(H.mid, -1)); K.mid.wf *= m.front / along(arc(H.mid, 1)); { const q = m.neck / around(ring(H.neck + 2.2).map(p => [p[0], p[2]])); scale('col', q); scale('top', q); scale('neck', q); K.tip.w = K.tip.wf = K.neck.w + m.shoulder * cos(SLOPE); }
    build(); S.p = solve(p => { S.p = p; return girth(H.bust, S.yA); }, m.bust, 0, 16, 26); S.x0 += (m.points / 2 - apex()[0]) * .7;
    if (known.shBust === undefined) S.yA = H.bust; else { const goal = m.shBust, y0 = S.yA, f = y => { S.yA = y; return -along(chest()); }; const a = H.bust - 3.5, b = min(H.bust + 3.5, H.arm - 1); S.yA = y0 + (solve(f, -goal, a, b, 18) - y0) * .6; }
    build(); { const r = rise(), both = known.frontRise !== undefined && known.backRise !== undefined, goal = both ? m.frontRise + m.backRise : known.rise !== undefined ? m.rise : 0, D = S.d;
      if (goal) S.d = min(m.thigh / PI * 1.6, max(m.thigh / PI * .5, D + (goal - r.all) * .9));
      // a video can say how deep the body is at the crotch. Then the tape goes a little further up between the legs to keep its length
      const seat = known.shape?.seat; if (seat) { S.d = min(S.d, seat + 1.5); if (goal) S.drop = solve(d => { S.drop = d; return rise().all; }, goal, 0, 2.5, 20); }
      S.q = both ? min(.7, max(.12, (sqrt(max(1, (m.frontRise - r.fp) ** 2) - 1)) / D)) : .36; }
    if (known.shoulder === undefined && known.across !== undefined) m.shoulder = min(17, max(9, m.shoulder + (m.across - along(across())) / 2.1));
    S.k *= m.napeWaist / along(spine(H.nape, 0)); S.b *= m.napeBust / along(spine(H.nape, H.bust)); S.a *= m.armscye / along(spine(H.nape, H.arm)); S.h *= m.waistHip / along(Array.from({ length: 25 }, (_, i) => at(0, H.hip * i / 24))); heights();
  }
  build();
  const mirror = p => p.map(([x, y, z]) => [-x, y, z]), loop = (yb, yf) => { const r = ring(yb, yf), h = hull(flat(r)), s = flat(r), keep = h.map(q => s.findIndex(o => o[0] === q[0] && o[1] === q[1])).sort((a, b) => a - b); return [...keep.map(i => r[i]), r[keep[0]]]; };
  const A = apex(), sh = [[K.neck.w, H.neck, K.neck.c], [K.tip.w, H.tip, K.tip.c]], base = Array.from({ length: 73 }, (_, i) => at(i / 72 * TAU, H.neck + 2.2));
  const paths = { bust: [loop(H.bust, S.yA)], waist: [loop(0)], neck: [base], shoulder: [Array.from({ length: 13 }, (_, i) => at(0, H.neck + (H.tip - H.neck) * i / 12))], back: [arc(H.mid, -1)], front: [arc(H.mid, 1)], napeWaist: [spine(H.nape, 0)], napeBust: [spine(H.nape, H.bust)], armscye: [spine(H.nape, H.arm)], shBust: [chest()], points: [[A, [0, A[1], A[2]], mirror([A])[0]]], under: [loop(H.under)], high: [loop(H.arm)], hip: [loop(H.hip)], waistHip: [Array.from({ length: 25 }, (_, i) => at(0, H.hip * i / 24))], across: [across()] };
  const R = rise(); paths.frontRise = [R.f]; paths.backRise = [R.b]; paths.rise = [[...R.f, ...R.b.slice(1)]];
  const got = Object.fromEntries(Object.entries(paths).map(([k, p]) => [k, along(p[0])]));
  // the lines a dressmaker's form is sewn from
  const run = (a, b, f, n = 60) => Array.from({ length: n + 1 }, (_, i) => f(a + (b - a) * i / n)), wx = K.waist.w * .5, side = x => curve([[H.end, wx * 1.35], [0, wx], [S.yA, A[0]], [(H.neck + H.tip) / 2, (K.neck.w + K.tip.w) / 2]])(x), backAt = (x, y) => at(-solve(t => -at(-t, y)[0], -x, .02, PI - .02, 26), y), pf = run(H.end, (H.neck + H.tip) / 2, y => frontAt(side(y), y)), pb = run(H.end, (H.neck + H.tip) / 2, y => backAt(side(y) * (y > 0 ? 1 - .12 * step(0, H.bust, y) * (1 - step(H.arm, H.tip, y)) : 1), y));
  const seams = [run(H.end, H.neck + 2.2, y => at(PI / 2, y)), run(H.end, H.neck + 2.2, y => at(-PI / 2, y)), run(H.end, H.arm, y => at(0, y)), run(H.end, H.arm, y => at(PI, y)), run(H.tip, H.neck, y => at(0, y), 12), run(H.tip, H.neck, y => at(PI, y), 12), pf, mirror(pf), pb, mirror(pb)];
  return { at, H, K, S, paths, got, seams, crotch: { y: H.end, z: R.X[2], zf: R.zf, zb: R.zb }, plate: { top: [K.tip.w, H.tip, K.tip.c], low: [at(0, H.arm)[0], H.arm, K.arm.c], half: PLATE + .9 } };
}
