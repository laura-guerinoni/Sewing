// The shape of the machine, as maths: every casting is a rounded box, and boxes melt into each other.
// Drawing units (from the guide): X to the right, Y down. World units: 1 = 100 drawing units, y up, z towards you.
export const wx = X => (X - 560) / 100, wy = Y => (887 - Y) / 100;
const { min, max, abs, sqrt, pow, sin, cos, PI } = Math;
export const cl = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, v) => { const t = cl((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const smin = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; };
const rbox = (x, y, z, hx, hy, hz, r) => {
  const a = abs(x) - hx + r, b = abs(y) - hy + r, c = abs(z) - hz + r, A = max(a, 0), B = max(b, 0), C = max(c, 0);
  return sqrt(A * A + B * B + C * C) + min(max(a, b, c), 0) - r;
};
const span = (x, y, z, x0, x1, y0, y1, hz, r) => rbox(x - (x0 + x1) / 2, y - (y0 + y1) / 2, z, (x1 - x0) / 2, (y1 - y0) / 2, hz, min(r, hz - .02));

export const BED = 2.83, WHEEL = { x: wx(1003), y: 6.15 }, WELL = { x: wx(214), z: -.62 };
// the cream casting without any openings
export function body(x, y, z) {
  const arm = span(x, y, z, wx(112), wx(1085), 5.24, 7.45, 1.04 + .2 * ss(.4, 3.4, x), mix(.42, .95, ss(5.8, 6.8, y)));
  let t = cl((5.95 - y) / 1.95, 0, 1);
  const head = span(x, y, z, wx(76) + .24 * t * t, wx(344) - .5 * t, 4, 7.36, 1.01 - .46 * pow(t, 1.15), mix(.42, .9, ss(4.6, 6, y)));
  t = cl((7.4 - y) / 5.3, 0, 1);
  const col = span(x, y, z, wx(668) - .18 * t, wx(1030) - .1 * t - .27 * ss(4.55, 5, y), .9, 7.36, 1.19 + .2 * t * t, .42);
  const block = span(x, y, z, wx(655), wx(1019), .7, 2.02, 1.62, .32);
  const bed = span(x, y, z, wx(62), wx(780), 1.3, BED, 1.12 - .12 * cl((2.4 - y) / 1.1, 0, 1), .27);
  const up = smin(smin(arm, head, .28), col, .42);
  return smin(up, smin(bed, block, .5), .38);
}
const wheelPocket = (x, y) => max(4.7 - y, wx(1038) - x);        // hidden inside the handwheel
const discCave = (x, y, z) => rbox(x - wx(703), y - 7.6, z - 1.2, .88, 1.38, 1.72, .06);
const well = (x, y, z) => max(sqrt((x - WELL.x) ** 2 + (z - WELL.z) ** 2) - .42, 2.38 - y, y - 3.1);
export const openings = (x, y, z) => min(wheelPocket(x, y, z), discCave(x, y, z), well(x, y, z));
export const castParts = [body, (x, y, z) => -wheelPocket(x, y, z), (x, y, z) => -discCave(x, y, z), (x, y, z) => -well(x, y, z)];
export const cast = (x, y, z) => max(body(x, y, z), -openings(x, y, z));
// the disc cover: a thin skin of the same casting
export const lidParts = [(x, y, z) => body(x, y, z) - .03, (x, y, z) => -body(x, y, z) - .06, (x, y, z) => rbox(x - wx(703), y - 7.45, z - 1.2, .955, 1.42, 1.83, .03)];
export const lid = (x, y, z) => { const b = body(x, y, z); return max(b - .03, -b - .06, lidParts[2](x, y, z)); };
// the pink base plate
export function base(x, y, z) {
  const t = cl(y / .87, 0, 1), hx = 5.03 - .3 * t, hz = 2.14 - .3 * t, r = .6, a = abs(x + .13) - hx + r, b = abs(z) - hz + r;
  const d = sqrt(max(a, 0) ** 2 + max(b, 0) ** 2) + min(max(a, b), 0) - r, e = .2, p = d + e, q = abs(y - .44) - .43 + e;
  return min(max(p, q), 0) + sqrt(max(p, 0) ** 2 + max(q, 0) ** 2) - e;
}
export function grad(f, x, y, z, h = .004) {
  return [f(x + h, y, z) - f(x - h, y, z), f(x, y + h, z) - f(x, y - h, z), f(x, y, z + h) - f(x, y, z - h)].map(v => v / (2 * h));
}
const unit = g => { const l = Math.hypot(...g) || 1; return g.map(v => v / l); };
export const normal = (x, y, z, f = body) => unit(grad(f, x, y, z));

// turn a shape into triangles (surface nets), then pull every corner exactly onto the surface
// 'parts' are the surfaces whose overlap makes f; where two of them meet the corner is pulled onto both, which keeps edges sharp
export function skin(f, lo, hi, step, parts) {
  const n = lo.map((a, i) => Math.ceil((hi[i] - a) / step) + 1), [nx, ny, nz] = n, V = new Float32Array(nx * ny * nz), id = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) V[id(i, j, k)] = f(lo[0] + i * step, lo[1] + j * step, lo[2] + k * step);
  const C = new Int32Array(nx * ny * nz).fill(-1), pos = [], nor = [], idx = [];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let sx = 0, sy = 0, sz = 0, c = 0; const cut = [];
    const v = [0, 1, 2, 3, 4, 5, 6, 7].map(q => 0); let neg = 0;
    for (let q = 0; q < 8; q++) { v[q] = V[id(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; if (v[q] < 0) neg++; }
    if (!neg || neg === 8) continue;
    for (let q = 0; q < 8; q++) for (const b of [1, 2, 4]) if (!(q & b)) {
      const a = v[q], d = v[q | b]; if (a < 0 === d < 0) continue; const t = a / (a - d);
      sx += (q & 1) + (b === 1 ? t : 0); sy += (q >> 1 & 1) + (b === 2 ? t : 0); sz += (q >> 2) + (b === 4 ? t : 0); c++;
      if (parts) cut.push([(q & 1) + (b === 1 ? t : 0), (q >> 1 & 1) + (b === 2 ? t : 0), (q >> 2) + (b === 4 ? t : 0)]);
    }
    let p = [lo[0] + (i + sx / c) * step, lo[1] + (j + sy / c) * step, lo[2] + (k + sz / c) * step], g;
    const near = parts ? parts.filter(q => abs(q(...p)) < step * 1.2) : [];
    if (near.length > 1) {
      const on = new Set(); for (const e of cut) { const w = [lo[0] + (i + e[0]) * step, lo[1] + (j + e[1]) * step, lo[2] + (k + e[2]) * step]; let best = 0, bv = -9; near.forEach((q, n) => { const v = q(...w); if (v > bv) { bv = v; best = n; } }); on.add(near[best]); }
      if (on.size > 1) for (let s = 0; s < 14; s++) for (const q of on) { g = grad(q, ...p); const l = g[0] ** 2 + g[1] ** 2 + g[2] ** 2 || 1, d = cl(q(...p), -step, step) / l; p = p.map((w, a) => w - g[a] * d); }
    } else for (let s = 0; s < 3; s++) { g = grad(f, ...p); const l = g[0] ** 2 + g[1] ** 2 + g[2] ** 2 || 1, d = cl(f(...p), -step, step) / l; p = p.map((w, a) => w - g[a] * d); }
    C[id(i, j, k)] = pos.length / 3; pos.push(...p); nor.push(...unit(grad(f, ...p, .012)));
  }
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; flip ? idx.push(a, c, b, a, d, c) : idx.push(a, b, c, a, c, d); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = V[id(i, j, k)] < 0;
    if (s !== V[id(i + 1, j, k)] < 0) quad(C[id(i, j - 1, k - 1)], C[id(i, j, k - 1)], C[id(i, j, k)], C[id(i, j - 1, k)], !s);
    if (s !== V[id(i, j + 1, k)] < 0) quad(C[id(i - 1, j, k - 1)], C[id(i - 1, j, k)], C[id(i, j, k)], C[id(i, j, k - 1)], !s);
    if (s !== V[id(i, j, k + 1)] < 0) quad(C[id(i - 1, j - 1, k)], C[id(i, j - 1, k)], C[id(i, j, k)], C[id(i - 1, j, k)], !s);
  }
  if (!parts) return { pos, nor, idx, part: null };
  const P = [], N = [], I = [], part = [], seen = new Map();
  for (let t = 0; t < idx.length; t += 3) {
    const tri = [idx[t], idx[t + 1], idx[t + 2]], c = [0, 1, 2].map(a => (pos[tri[0] * 3 + a] + pos[tri[1] * 3 + a] + pos[tri[2] * 3 + a]) / 3); let w = 0, bv = -9;
    parts.forEach((q, n) => { const v = q(...c); if (v > bv) { bv = v; w = n; } });
    for (const v of tri) { const key = v * 8 + w; if (!seen.has(key)) { seen.set(key, P.length / 3); const p = pos.slice(v * 3, v * 3 + 3); P.push(...p); N.push(...unit(grad(parts[w], ...p, .012))); part.push(w); } I.push(seen.get(key)); }
  }
  return { pos: P, nor: N, idx: I, part };
}
// walk along a line from outside until it meets the casting
function meet(at, from, to, f = body) {
  let a = from; const n = 90, d = (to - from) / n;
  for (let i = 1; i <= n; i++) { const b = from + d * i; if (f(...at(b)) < 0) { let lo = a, hi = b; for (let q = 0; q < 22; q++) { const m = (lo + hi) / 2; f(...at(m)) < 0 ? hi = m : lo = m; } const p = at((lo + hi) / 2); return { p, n: normal(...p, f) }; } a = b; }
  return null;
}
export const front = (x, y) => meet(z => [x, y, z], 2.6, -.5), back = (x, y) => meet(z => [x, y, z], -2.6, .5);
export const top = (x, z) => meet(y => [x, y, z], 8.4, 0), right = (y, z) => meet(x => [x, y, z], 6, 0);
// around the arm: angle 0 = towards you, 90 degrees = up
export const around = (x, a, cy = WHEEL.y) => meet(r => [x, cy + r * sin(a), r * cos(a)], 2.6, 0);
// does the casting hide point b from point a?
export function hidden(a, b) {
  const d = b.map((v, i) => v - a[i]), L = Math.hypot(...d); let t = .3;
  while (t < L - .16) { const v = body(a[0] + d[0] * t / L, a[1] + d[1] * t / L, a[2] + d[2] * t / L); if (v < .004) return true; t += max(v * .8, .03); }
  return false;
}
