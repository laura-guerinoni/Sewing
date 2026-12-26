// Legs and arms: tubes made of rings along a line. Each ring with a tape round it is sized until the tape reads the right number.
// Same axes as shape.js: x = to the side, y = up (waist = 0), z = to the front. Centimetres. Built on the right side; the left is its mirror.
import { along, curve, step } from './shape.js';
const { PI, sin, cos, tan, abs, min, max, hypot, sign, sqrt } = Math, TAU = PI * 2, DEG = PI / 180;
export const LEG = 150, ARM = 120; // rings in each tube, minus one
const add = (p, q, k = 1) => [p[0] + q[0] * k, p[1] + q[1] * k, p[2] + q[2] * k], dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const unit = p => { const l = hypot(...p) || 1; return [p[0] / l, p[1] / l, p[2] / l]; }, cross = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
const lerp = (a, b, t) => a + (b - a) * t, X = [1, 0, 0], Z = [0, 0, 1], SQRT2 = Math.SQRT2;
const span = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);

// a ring: centre C, N points to the outside of the limb (θ = 0), B to its front (θ = π/2). a = half width, f and b = depth to the front and to the back
export function pt(r, th, d = 0) {
  const c = cos(th), s = sin(th), e = 2 / r.n, x = (r.a + d) * sign(c) * abs(c) ** e, z = ((s > 0 ? r.f : r.b) + d) * sign(s) * abs(s) ** e;
  return [r.C[0] + r.N[0] * x + r.B[0] * z, r.C[1] + r.N[1] * x + r.B[1] * z, r.C[2] + r.N[2] * x + r.B[2] * z];
}
const loop = (r, d = 0, n = 96) => Array.from({ length: n + 1 }, (_, i) => pt(r, i / n * TAU, d));
const girth = r => along(loop(r));
// a ring shape sized so the tape round it reads g
const fit = (a, f, b, n, g) => { const k = g / girth({ C: [0, 0, 0], N: X, B: Z, a, f, b, n }); return { a: a * k, f: f * k, b: b * k, n }; };
// smooth values between stations: P = [[where, {a, f, b, n, ...}], ...]
const track = (P, keys) => { P = [...P].sort((p, q) => p[0] - q[0]); return Object.fromEntries(keys.map(k => [k, curve(P.map(p => [p[0], p[1][k]]))])); };
// the surface around a ring, for the tape lines: which way is out
const normal = (r, th) => { const p = pt(r, th), q = pt(r, th + .01), t = [q[0] - p[0], q[1] - p[1], q[2] - p[2]]; return unit(cross(cross(r.N, r.B), t)); };
// a tape: points on the surface (what it reads), the same lifted a little (what is drawn), and which way each one faces
const LIFT = .12, tape = (S, P, NN) => ({ s: S, p: P, n: NN }), on = (r, th) => [pt(r, th), pt(r, th, LIFT), normal(r, th)];
const gather = list => tape(list.map(q => q[0]), list.map(q => q[1]), list.map(q => q[2])), join = (...T) => tape(T.flatMap(x => x.s), T.flatMap(x => x.p), T.flatMap(x => x.n));
const ringTape = r => gather(span(0, TAU, 140).map(th => on(r, th)));

// rings for the grid of the 3D view, as flat arrays. Columns go round the other way to the torso because rows run downwards
export function skin(rings, seg, bend = p => p) {
  const o = new Float32Array(rings.length * (seg + 1) * 3); let k = 0;
  for (const r of rings) for (let i = 0; i <= seg; i++) { const p = bend(pt(r, -PI / 2 - i / seg * TAU)); o[k++] = p[0]; o[k++] = p[1]; o[k++] = p[2]; }
  return o;
}

function legs(m, known, B) {
  const { at, H, K, crotch: Q } = B, yJ = Q.y, wE = K.end.w, zm = (Q.zf + Q.zb) / 2;
  const side = Array.from({ length: 41 }, (_, i) => at(0, H.end * i / 40)), sideT = along(side), hipSide = Array.from({ length: 21 }, (_, i) => at(0, H.hip + (H.end - H.hip) * i / 20)), sideH = along(hipSide);
  const zJ = (zm + Q.z) / 2, J = { a: wE / 2, f: max(2, Q.zf - zJ) * .95, b: max(3, zJ - Q.zb) * .95, n: 1.9, x: wE / 2, z: zJ, k: (zm - Q.z) / wE }, T = fit(1.03, 1, 1.04, 2.1, m.thigh), Kn = fit(1, 1.02, .98, 2, m.knee);
  const Ca = fit(.95, .9, 1.15, 2.1, m.knee * .93), Lo = fit(1, 1, 1.05, 2, max(17, m.ankle * .62)), An = fit(1.1, 1, .95, 2.1, max(19, m.ankle * .68));
  const xT = max(T.a * .88, min(T.a + .25, wE + .8 - T.a)), xK = Kn.a + .45, xA = max(An.a + 1.1, xK - .9);
  // the seat rounds off like a quarter circle over a few centimetres below the crotch, down to where the thigh is measured
  const TH = 9; let yK = yJ - (m.waistKnee - sideT), yA = yJ - (m.waistAnkle - sideT), v, yI, yF, F, fan, foot, P0, hD, fl, fw, zP, zTip;
  const build = () => {
    yK = min(yJ - 12, yK); yA = min(yK - 16, yA); yI = yA + 1.2; yF = yA - min(14, max(4, m.waistFloor - m.waistAnkle)); const yT = yJ - TH, zT = lerp(zm, Q.z, .6) - .3, mid = (u, w) => ({ a: lerp(J.a, T.a, u), f: lerp(J.f, T.f, u), b: lerp(J.b, T.b, w), n: lerp(J.n, T.n, u), x: lerp(J.x, xT, u), z: lerp(J.z, zT, u * .8), k: J.k * (1 - u) * .7 });
    v = track([[yJ + 3, J], [yJ, J], [yJ - TH * .3, mid(.35, .05)], [yJ - TH * .6, mid(.7, .2)], [yJ - TH * .85, mid(.92, .47)], [yT, { ...T, x: xT, z: zT, k: 0 }], [yK, { ...Kn, x: xK, z: lerp(zm, Q.z, .3) + 1, k: 0 }], [yK - .3 * (yK - yI), { ...Ca, x: lerp(xK, xA, .3), z: zm + .3, k: 0 }], [yI + .25 * (yK - yI), { ...Lo, x: lerp(xK, xA, .85), z: zm - .3, k: 0 }], [yI, { ...An, x: xA, z: zm - .5, k: 0 }]], ['a', 'f', 'b', 'n', 'x', 'z', 'k']);
    // the heel turns forward into the foot: rings swing round the crease at the front of the ankle, the heel loop is the one at 45°
    P0 = [xA, yI, zm - .5 + An.f]; const h = yI - yF; hD = h * SQRT2 * .985; fl = known.shape?.foot ?? max(19, m.ankle * .73); fw = known.shape?.footW ?? fl * .37; const hw = (known.shape?.heelW ?? fw * .75) * .55;
    const fs = f => { const a = f * 1.15, r = { C: [0, 0, 0], N: X, B: Z, a, f, b: hD - f, n: 3 }; return girth(r); }; let lo = 2.2, hi = hD * .48; for (let i = 0; i < 30; i++) { const c = (lo + hi) / 2; fs(c) < m.ankle ? lo = c : hi = c; } const fH = (lo + hi) / 2;
    F = track([[0, { a: An.a, f: An.f, d: An.f + An.b, n: An.n }], [PI / 4, { a: fH * 1.15, f: fH, d: hD, n: 3 }], [PI / 2, { a: hw, f: h * .4, d: h, n: 3.2 }]], ['a', 'f', 'd', 'n']);
    fan = p => { const s = sin(p), Bv = [0, s, cos(p)], f = F.f(p), d = min(F.d(p), s > .01 ? h / s * .985 : 99); return { C: add(P0, Bv, -f), N: X, B: Bv, a: F.a(p), f, b: max(.5, d - f), n: F.n(p) }; };
    zP = P0[2]; zTip = zP - h * .98 + fl; const L = zTip - zP;
    // the heel is narrower than the ball of the foot, and the sole is flat
    const G = track([[0, { a: hw, h }], [.45, { a: fw / 2 * .97, h: h * .62 }], [.75, { a: fw / 2, h: h * .42 }], [1, { a: fw / 2 * .8, h: h * .32 }]], ['a', 'h']);
    foot = z => { const u = min(1, max(0, (z - zP) / L)), e = z > zTip - 3 ? sqrt(max(0, 1 - ((z - zTip + 3) / 3) ** 2)) : 1, hh = G.h(u), f = lerp(.4, .45, min(1, u / .3)) * hh, b = hh - f; return { C: [xA + 1.6 * u, yF + b * e, z], N: X, B: [0, 1, 0], a: G.a(u) * e, f: f * e, b: b * e, n: 3.2 }; };
  };
  const ring = y => ({ C: [v.x(y), y, v.z(y)], N: [1, 0, v.k(y)], B: Z, a: v.a(y), f: v.f(y), b: v.b(y), n: v.n(y) });
  // lines down the outside (θ = 0) or inside (θ = π) of the leg, to a height: down the straight part, then round the heel
  const line = (th, y0, y1) => {
    const a = max(y1, yI), q = span(y0, a, max(2, Math.ceil((y0 - a) / .5))).map(y => on(ring(y), th));
    if (y1 < yI) { let lo = 0, hi = PI / 2; for (let i = 0; i < 24; i++) { const c = (lo + hi) / 2; pt(fan(c), th)[1] > y1 ? lo = c : hi = c; } for (const p of span(0, lo, 24).slice(1)) q.push(on(fan(p), th)); }
    return gather(q);
  };
  const torso = pts => tape(pts, pts.map(([x, y, z]) => { const l = hypot(x, z) || 1; return [x + x / l * .1, y, z + z / l * .1]; }), pts.map(([x, , z]) => unit([x, 0, z])));
  for (let i = 0; i < 4; i++) { build(); yK += along(line(0, yJ, yK).s) + sideT - m.waistKnee; yA += along(line(0, yJ, yA).s) + sideT - m.waistAnkle; }
  build();
  const outKnee = line(0, yJ, yK), outAnkle = line(0, yJ, yA), inLeg = line(PI, yJ, yA), low = outAnkle.s[outAnkle.s.length - 1], floor = [low[0], yF, low[2]];
  const paths = {
    waistKnee: join(torso(side), outKnee), hipKnee: join(torso(hipSide), outKnee), waistAnkle: join(torso(side), outAnkle), hipAnkle: join(torso(hipSide), outAnkle),
    waistFloor: join(torso(side), outAnkle, tape([floor], [add(floor, X, LIFT)], [X])), depth: torso(side), inseam: inLeg,
    thigh: ringTape(ring(yJ - TH)), knee: ringTape(ring(yK)), ankle: ringTape(fan(PI / 4))
  };
  // the rows of the tube: down the leg, round the heel, along the foot to the toes
  const rings = [], nv = 96, nf = 20, nz = LEG + 1 - nv - nf, top = yJ + 3;
  for (let i = 0; i < nv; i++) rings.push(ring(top + (yI - top) * i / (nv - 1)));
  for (let i = 1; i <= nf; i++) rings.push(fan(PI / 2 * i / nf));
  for (let i = 1; i <= nz; i++) rings.push(foot(zP + (zTip - zP) * i / nz));
  const outer = y => y >= yJ ? at(0, y)[0] : y > yI ? v.x(y) + v.a(y) : xA + fw / 2 + 1.6;
  // the tops of the legs melt into the bottom of the torso over a few centimetres, so there is no edge where they meet.
  // Each point moves towards the torso's outline at the crotch, in its own direction from the middle of the body
  const section = y => Array.from({ length: 360 }, (_, i) => at(i / 360 * TAU, y)).map(([x, , z]) => [Math.atan2(z - zm, x), Math.hypot(x, z - zm)]).sort((p, q) => p[0] - q[0]);
  const radius = (s, phi) => { let lo = 0, hi = s.length; while (lo < hi) { const c = (lo + hi) >> 1; s[c][0] < phi ? lo = c + 1 : hi = c; } const a = s[(lo + s.length - 1) % s.length], b = s[lo % s.length]; let d = b[0] - a[0], u = phi - a[0]; if (d <= 0) d += TAU; if (u < 0) u += TAU; return a[1] + (b[1] - a[1]) * min(1, u / d); };
  // below the crotch the surface first carries on the way the torso was going, then turns into the leg: no crease
  const S0 = section(yJ), S1 = section(yJ + 1.5), S2 = section(yJ + 3), D = 6;
  // lower down, the top of each leg stays inside that outline carried on, so the seat is part of the hips' curve, not a cushion below them
  const smin = (r, E, k = 1) => r <= E - k ? r : E - k * Math.exp(-(r - E + k) / k);
  const bend = p => { const y = p[1], d = yJ - y, c = step(yJ - 13, yJ - 3, y); if (y < yJ - 13) return p; const w = step(yJ - D, yJ, y), dx = p[0], dz = p[2] - zm, r = hypot(dx, dz) || 1e-6, phi = Math.atan2(dz, dx), r0 = radius(S0, phi), r1 = radius(S1, phi);
    let R; if (d < 0) R = (-d < 1.5 ? lerp(r0, r1, -d / 1.5) : lerp(r1, radius(S2, phi), (-d - 1.5) / 1.5)) + .05 * d;
    else { const e = min(d, D), E = r0 + (r0 - r1) / 1.5 * e * (1 - e / (2 * D)); R = lerp(lerp(r, smin(r, E), c), E, w);
      // at the back the two cheeks touch, down to the fold under the seat
      if (dz < 0) { const k = step(yJ - 11, yJ - 5, y) * min(1, -dz / 3); R = lerp(R, E, k); return [dx / r * R * (1 - k * max(0, 1 - dx / 2.5)), y, zm + dz / r * R]; } }
    return [dx / r * R, y, zm + dz / r * R]; };
  // a side view of the back (known.shape.back) also shapes the tops of the legs, through the fold under the seat and down the back of the thigh
  const back = known.shape?.back && curve([...known.shape.back].sort((a, b) => a[0] - b[0]));
  let shaped = bend;
  if (back) {
    const zb0 = at(-PI / 2, 0)[2], low = yJ - 17, P = [];
    for (const r of rings) { if (r.C[1] > yJ + 1 || r.C[1] < low - 1) continue; let b = null; for (let i = 0; i < 72; i++) { const p = bend(pt(r, i / 72 * TAU)); if (!b || p[2] < b[2]) b = p; } P.push([b[1], b[2]]); }
    P.sort((p, q) => p[0] - q[0]); const zl = y => { let i = 0; while (i < P.length - 2 && P[i + 1][0] < y) i++; const [a, b] = [P[i], P[i + 1]]; return a[1] + (b[1] - a[1]) * min(1, max(0, (y - a[0]) / (b[0] - a[0]))); };
    shaped = p => { const q = bend(p), y = q[1]; if (y > yJ || y < yJ - 16 || q[2] >= zm || P.length < 2) return q; const z0 = zl(y), far = zm - z0; if (far <= 0) return q;
      // the back half of each leg is scaled from the middle, so the seat keeps its round section
      const k = 1 + ((zm - (zb0 - back(y))) / far - 1) * step(yJ - 16, yJ - 11, y) * (1 - step(yJ - 3, yJ, y)) /* none at the crotch, where the legs meet the body */; return [q[0], y, zm - (zm - q[2]) * k]; };
  }
  // the thigh tape is drawn on that surface too; what it reads does not change
  paths.thigh = tape(paths.thigh.s, paths.thigh.p.map(shaped), paths.thigh.n);
  return { rings, paths, floor: yF, outer, bend: shaped, box: { top: 10, low: yF - 2, w: 2 * (xT + T.a) + 16 } };
}
function arms(m, known, B, outer) {
  const { at, H, K } = B, tip = [K.tip.w, H.tip, K.tip.c], SLANT = tan(48 * DEG);
  const De = fit(1.08, 1, 1.02, 2, m.bicep * 1.12), Bi = fit(1, .98, 1.02, 2, m.bicep), Fo = fit(.85, 1.1, 1.05, 2.1, m.forearm), Wr = fit(.72, 1.2, 1.15, 2.3, m.wrist);
  const Pa = fit(.48, 1.25, 1, 2.4, m.fist), Kn = fit(.36, 1, 1, 2.6, m.hand), Fi = fit(.37, 1, 1, 2.4, m.hand * .86), Lh = m.hand * .94 + .2, top = [tip[0] - .3, tip[1] + .1, tip[2] + .3], sD = 4.5; // the top of the arm sits on the line of the shoulder, so the shoulder runs into it
  let El = fit(1.05, .9, 1.05, 2.1, (m.bicep + m.forearm) / 2), sB = m.capHeight * .95, sE = m.shElbow * .97, sW = m.armLength * .97, al = 6 * DEG, be = 2 * DEG, ga = 12 * DEG, sp, S, end;
  // widest point of the body at a height, so the arm hangs clear of it
  const body = y => { if (y > H.tip) return 0; if (y < B.crotch.y) return outer(y); let w = 0; for (let i = 0; i <= 12; i++) w = max(w, at(-PI / 2 + i / 12 * PI, y)[0]); return w; };
  const build = () => {
    sB = max(sD + 2.5, sB); sE = max(sB + 7, sE); sW = max(sE + 12, sW); end = sW + Lh;
    const dU = [sin(al), -cos(al), 0], dF = [sin(be) * cos(ga), -cos(be) * cos(ga), sin(ga)], ds = .25, n = Math.ceil(end / ds) + 1; sp = { C: [top], T: [], N: [] };
    for (let i = 0; i < n; i++) { const s = i * ds, t = unit(add(dU, add(dF, dU, -1), step(sE - 3.5, sE + 3.5, s))); sp.T.push(t); if (i) sp.C.push(add(sp.C[i - 1], sp.T[i - 1], ds)); const N0 = i ? sp.N[i - 1] : [cos(al), sin(al), 0]; sp.N.push(unit(add(N0, t, -dot(N0, t)))); }
    S = track([[sD, De], [sB, Bi], [sE, El], [min(sE + 5.5, sW - 3), Fo], [sW, Wr], [sW + 4.5, Pa], [sW + Lh * .6, Kn], [sW + Lh * .82, Fi], [end, { ...Fi, a: Fi.a * .9, f: Fi.f * .9, b: Fi.b * .9 }]], ['a', 'f', 'b', 'n']);
  };
  const ring = s => {
    s = min(end, max(0, s)); const i = min(sp.C.length - 2, Math.floor(s / .25)), t = s / .25 - i, C = add(sp.C[i], add(sp.C[i + 1], sp.C[i], -1), t), Tn = sp.T[i], N = sp.N[i], Bv = cross(Tn, N);
    const k = s < sD ? sqrt(max(0, 1 - (1 - s / sD) ** 2)) : s > end - 2.4 ? sqrt(max(0, 1 - ((s - end + 2.4) / 2.4) ** 2)) : 1, q = max(sD, s);
    return { C, N, B: Bv, T: Tn, a: S.a(q) * k, f: S.f(q) * k, b: S.b(q) * k, n: S.n(q) };
  };
  const line = (th, s0, s1) => gather(span(s0, s1, max(2, Math.ceil((s1 - s0) / .4))).map(s => on(ring(s), th)));
  // bent elbow: the tape goes over the point of the elbow and through the crease, so it lies on a slant
  const elbow = () => gather(span(0, TAU, 140).map(th => { let s = sE; for (let j = 0; j < 3; j++) { const r = ring(s), p = pt(r, th); s = sE - dot([p[0] - r.C[0], p[1] - r.C[1], p[2] - r.C[2]], r.B) * SLANT; } return on(ring(s), th); }));
  // how far the inside of the arm is from the body: below zero it goes through
  const gap = (a, b) => { let g = 99; for (let s = sD; s <= b; s += 1) { if (s < a) continue; const p = pt(ring(s), PI); g = min(g, p[0] - body(p[1]) - 0); } return g; };
  for (let i = 0; i < 5; i++) {
    build(); sB -= along(line(0, 0, sB).s) - m.capHeight; sE -= along(line(0, 0, sE).s) - m.shElbow; sW -= along(line(0, 0, sW).s) - m.armLength;
    { let lo = 2 * DEG, hi = 30 * DEG; for (let j = 0; j < 12; j++) { al = (lo + hi) / 2; build(); gap(sB, sE) < 0 ? lo = al : hi = al; } al = hi; }
    { let lo = -4 * DEG, hi = 28 * DEG; for (let j = 0; j < 12; j++) { be = (lo + hi) / 2; build(); gap(sE, end - 1) < 0 ? lo = be : hi = be; } be = hi; }
    build(); for (let j = 0; j < 3; j++) { const g = girth({ C: [0, 0, 0], N: X, B: Z, ...El }), want = min(m.bicep * 1.15, max(m.forearm * .9, g * m.elbow / along(elbow().s))); El = fit(1.05, .9, 1.05, 2.1, want); build(); }
  }
  build();
  const loopTape = s => ringTape(ring(s));
  const paths = { armLength: line(0, 0, sW), shElbow: line(0, 0, sE), capHeight: line(0, 0, sB), underarm: line(PI, sB, sW), bicep: loopTape(sB), elbow: elbow(), forearm: loopTape(min(sE + 5.5, sW - 3)), wrist: loopTape(sW), fist: loopTape(sW + 4.5), hand: loopTape(sW + Lh * .6) };
  const rings = Array.from({ length: ARM + 1 }, (_, i) => { const u = i / ARM; return ring(end * (u - .45 * sin(TAU * u) / TAU)); });
  let x = 0, y = 99; for (const r of rings) { x = max(x, r.C[0] + r.a + 1); y = min(y, r.C[1]); }
  return { rings, paths, box: { top: H.top + 2, low: y - 3, w: 2 * x + 8 } };
}

// both, with the tape lines and what each tape reads on the model
export function limbs(m, known, B) {
  const L = legs(m, known, B), A = arms(m, known, B, L.outer), paths = {}, norms = {}, got = {};
  // the tape lines come already lifted off the surface; each tape reads its length on the surface
  for (const [k, t] of Object.entries({ ...L.paths, ...A.paths })) { paths[k] = [t.p]; norms[k] = t.n; got[k] = along(t.s); }
  return { leg: L.rings, arm: A.rings, bend: L.bend, paths, norms, got, floor: L.floor, box: { legs: L.box, arms: A.box } };
}
