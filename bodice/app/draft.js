// Draws the bodice block from the measurements. x = across from the centre back, y = down from the top line, in centimetres.
// The method follows the In the Folds tutorial "How to draft a bodice block"; the words, pictures and program are our own.
const { hypot, min, max, abs, round, sqrt } = Math;
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], unit = a => { const l = hypot(...a) || 1; return [a[0] / l, a[1] / l]; }, dot = (a, b) => a[0] * b[0] + a[1] * b[1], cross = (a, b) => a[0] * b[1] - a[1] * b[0];
export const dist = (a, b) => hypot(a[0] - b[0], a[1] - b[1]), length = p => p.reduce((s, q, i) => i ? s + dist(q, p[i - 1]) : 0, 0);
const bez = (a, b, c, d, n = 28) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, u = 1 - t; return [0, 1].map(k => u * u * u * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t * t * t * d[k]); });
const meet = (p, d, q, e) => { const k = cross(d, e); return abs(k) < 1e-9 ? p : add(p, d, cross(sub(q, p), e) / k); }, reach = (len, drop) => sqrt(max(.01, len * len - drop * drop));
const Q = .5523;
// the peak a dart needs, so its folded end lies level with the seam. a = leg on the side it is pressed to, b = other leg, tip = point, from = seam before a
function peak(a, b, tip, from) { const u = unit(sub(a, tip)), v = sub(from, a), r = sub([2 * dot(v, u) * u[0], 2 * dot(v, u) * u[1]], v), m = unit(add(unit(sub(a, tip)), unit(sub(b, tip)))); return meet(a, r, tip, m); }
// move a seam line outwards for the seam allowance
function offset(p, d) { const n = p.slice(1).map((q, i) => { const u = unit(sub(q, p[i])); return [u[1] * d, -u[0] * d]; }); return p.map((q, i) => i === 0 ? add(q, n[0]) : i === p.length - 1 ? add(q, n[i - 1]) : meet(add(p[i - 1], n[i - 1]), sub(q, p[i - 1]), add(q, n[i]), sub(p[i + 1], q))); }

export function draft(m, o = {}) {
  const drop = o.arm ?? 0, neckDrop = o.neck ?? 0, P = {}, w = m.bust / 2 + 2.5, n5 = m.neck / 5, v = { sh: m.shoulder };
  P.A = [0, 1.5]; P.C = [0, 0]; P.B = [0, 1.5 + m.napeWaist]; P.D = [0, 1.5 + m.napeBust]; P.E = [w, P.D[1]]; P.F = [w, P.B[1]]; P.G = [w, 0]; P.H = [0, 1.5 + m.armscye + .5]; P.I = [w, P.H[1]];
  P.J = [n5, 0]; P.K = [w - (n5 - .5), 0]; P.L = [w, n5]; P.L2 = [w, n5 + neckDrop];
  const ny = 1.5 + m.armscye / 5 - .5; P.N = [0, ny]; P.O = [n5 + reach(m.shoulder + 1.5, ny), ny]; P.P = mid(P.J, P.O); P.R = add(P.P, unit(sub(P.O, P.J)), 1.5); P.Q = [P.P[0] - 3, 16.5];
  v.bp = m.points / 2 + .5; P.BP = [w - v.bp, P.D[1]]; P.S = [P.BP[0], P.B[1]]; P.M = [P.BP[0], 0]; v.dart = round((7 + .6 * (m.bust - 88) / 4) * 2) / 2; P.T = [P.K[0] - v.dart, 0]; P.U = [P.BP[0], P.BP[1] - 1]; const fy = n5 - .5; P.L1 = [w, fy]; P.V = [P.T[0] - reach(m.shoulder, fy), fy];
  P.W = [m.back / 2 + .5, P.H[1]]; P.X = [P.W[0], ny]; P.Z = mid(P.X, P.W); const leg = P.T[0] + (P.U[0] - P.T[0]) * P.H[1] / P.U[1]; v.leg = leg; P.A1 = [leg - (v.bp + .5), P.H[1]]; P.A2 = [P.A1[0], P.H[1] - m.armscye / 5]; P.A3 = mid(P.W, P.A1); P.A4 = [P.A3[0], P.B[1]]; P.B1 = add(P.W, [.7071, -.7071], 2.5); P.B2 = add(P.A1, [-.7071, -.7071], 1.5);
  // the waist: how much to take in, shared between back dart, side and front dart
  v.take = max(0, o.close ? ((m.bust - m.waist) / 2 + 2) / 3 : (m.bust - (m.waist + 2)) / 6); v.low = m.bust < 84 ? .5 : m.bust <= 100 ? 1 : 1.5; P.F2 = [w, P.F[1] + v.low]; const wl = x => P.B[1] + v.low * x / w, at = x => [x, wl(x)];
  P.C1 = [P.W[0] / 2, P.H[1]]; P.C2 = at(P.C1[0]); const h = v.take / 2; P.d1 = at(P.C1[0] - h); P.d2 = at(P.C1[0] + h); P.sb = at(P.A4[0] - v.take / 3); P.sf = at(P.A4[0] + v.take * 2 / 3); P.e1 = at(P.S[0] - h); P.e2 = at(P.S[0] + h); P.fd = add(P.BP, [0, 1]);
  P.ax = at(P.A4[0]); P.sx = at(P.S[0]);
  // underarm, lowered along the side seams if you like
  const down = (s, k) => add(P.A3, sub(s, P.A3), k / (s[1] - P.A3[1])); P.ub = down(P.sb, drop); P.uf = down(P.sf, drop);
  const neckB = bez(P.A, [P.J[0] * Q, P.A[1]], [P.J[0], P.A[1] * (1 - Q)], P.J), neckF = d => bez([P.K[0], 0], [P.K[0], d * Q], [w - (w - P.K[0]) * Q, d], [w, d]);
  const low = (a, u, b) => { let best = [1e9]; for (let k = .4; k < .96; k += .01) { const c = bez(a, [a[0], a[1] + (P.A3[1] - a[1]) * k], [P.A3[0] + (a[0] - P.A3[0]) * k, P.A3[1]], P.A3, 40), d = min(...c.map(q => dist(q, b))); if (d < best[0]) best = [d, k]; } const k = best[1]; return bez(a, [a[0], a[1] + (u[1] - a[1]) * k], [u[0] + (a[0] - u[0]) * k, u[1]], u); };
  const upB = bez(P.O, add(P.O, [(P.Z[0] - P.O[0]) * .5, (P.Z[1] - P.O[1]) * .36]), [P.Z[0], P.Z[1] - (P.Z[1] - P.O[1]) * .42], P.Z), upF = bez(P.V, add(P.V, [(P.A2[0] - P.V[0]) * .42, (P.A2[1] - P.V[1]) * .3]), [P.A2[0], P.A2[1] - (P.A2[1] - P.V[1]) * .4], P.A2);
  const armB = [...upB, ...low(P.Z, P.ub, P.B1).slice(1)], armF = [...upF, ...low(P.A2, P.uf, P.B2).slice(1)], plain = { armB: [...upB, ...low(P.Z, P.A3, P.B1).slice(1)], armF: [...upF, ...low(P.A2, P.A3, P.B2).slice(1)], neckF: neckF(n5) }, nf = neckF(n5 + neckDrop);
  // the two pieces, with seam allowance: 1.5 at shoulder and side, 2 at the centre back, none elsewhere
  const has = v.take > .05, sp = peak(P.P, P.R, P.Q, P.J), bp = has && peak(P.d1, P.d2, P.C1, P.B), fp = has && peak(P.e2, P.e1, P.fd, P.F2);
  const shB = [P.J, P.P, sp, P.R, P.O], soB = offset(shB, 1.5), siB = offset([P.ub, P.sb], 1.5), shF = [P.V, P.T], soF = offset(shF, 1.5), siF = offset([P.sf, P.uf], 1.5), wB = has ? [P.sb, P.d2, bp, P.d1, P.B] : [P.sb, P.B], wF = has ? [P.sf, P.e1, fp, P.e2, P.F2] : [P.sf, P.F2];
  const back = { cut: [[-2, P.A[1]], ...neckB, ...soB, ...armB, ...siB, ...wB, [-2, P.B[1]]], sew: [[P.A, P.B], shB, [P.ub, P.sb]], darts: [[P.P, P.Q, P.R], ...(has ? [[P.d1, P.C1, P.d2]] : [])], grain: [[3.4, 9], [3.4, P.B[1] - 5]], pts: ['A', 'J', 'P', 'R', 'O', 'Q', 'Z', 'C1'] };
  const front = { cut: [...nf.slice().reverse(), P.T, ...soF.slice().reverse(), ...armF, ...siF.slice().reverse(), ...wF], sew: [shF, [P.uf, P.sf]], darts: [[P.K, P.U, P.T], ...(has ? [[P.e1, P.fd, P.e2]] : [])], fold: [P.L2, P.F2], pts: ['K', 'T', 'V', 'A2', 'BP'] };
  const line = p => length(p), half = { back: P.sb[0] - (has ? v.take : 0), front: w - P.sf[0] - (has ? v.take : 0) };
  const got = { bust: w * 2, waist: (half.back + half.front) * 2, neck: (line(neckB) + line(nf)) * 2, shoulder: dist(P.J, P.O) - 1.5, armB: line(armB), armF: line(armF), side: dist(P.ub, P.sb), sideF: dist(P.uf, P.sf), shBust: dist(mid(P.T, P.V), P.BP) };
  return { arm: drop, neck: neckDrop, P, v, w, back, front, armB, armF, neckB, neckF: nf, plain, got, leg, has };
}
