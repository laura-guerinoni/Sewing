// The shape of the Millepunti 254, as maths: rounded boxes that melt into each other.
// World units: 1 is about 3.8 cm. x to the right, y up, z towards you. The table top is y = 0.
const { min, max, abs, sqrt, PI } = Math;
export const cl = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, v) => { const t = cl((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const smin = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; };
const rbox = (x, y, z, hx, hy, hz, r) => {
  const a = abs(x) - hx + r, b = abs(y) - hy + r, c = abs(z) - hz + r, A = max(a, 0), B = max(b, 0), C = max(c, 0);
  return sqrt(A * A + B * B + C * C) + min(max(a, b, c), 0) - r;
};
// a rounded box given by its two corners
const span = (x, y, z, x0, x1, y0, y1, z0, z1, r) => rbox(x - (x0 + x1) / 2, y - (y0 + y1) / 2, z - (z0 + z1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2, min(r, (x1 - x0) / 2.05, (y1 - y0) / 2.05, (z1 - z0) / 2.05));

export const BED = 2.65, D = 1.85, TOP = 7.55, SPLIT = -.8;             // bed height, half the depth, top, where the extension table ends
export const NEEDLE = { x: -2.55, z: .2 }, WHEEL = { x: 4.95, y: 5.1, z: -.07, r: 1.02 }, HEAD = 4.15, ARM = 5.0, GAP = [-2.2, 1.85], SLOT = [-3.52, -2.88];
// the white body, without the extension table: one outline seen from the front, pushed back to its depth
const rect = (x, y, x0, x1, y0, y1, r) => { const a = abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, b = abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r; return sqrt(max(a, 0) ** 2 + max(b, 0) ** 2) + min(max(a, b), 0) - r; };
export function outline(x, y) {
  const outer = rect(x, y, -4.95, 4.95, 0, TOP, .6);
  const throat = rect(x, y, GAP[0], GAP[1], BED, ARM, .45);                       // the opening under the arm
  const low = smin(rect(x, y, -6, SPLIT, -1, BED, .3), rect(x, y, -6, GAP[0], -1, HEAD, .3), .5); // under the head and left of the base: the table goes here
  return max(outer, -smin(throat, low, .5));
}
// the lower part of the head narrows towards the needle, front and back, like a shield (seen in photos of the Millepunti 252, the same body)
export const TAPER = { top: 5.35, cut: .55 };
export const taper = (x, y) => TAPER.cut * cl((TAPER.top - y) / (TAPER.top - HEAD), 0, 1) * ss(-1.6, -2.6, x);
export function body(x, y, z) {
  const re = .32, d2 = outline(x, y) + re, dz = abs(z) - D + re + taper(x, y);
  const shell = sqrt(max(d2, 0) ** 2 + max(dz, 0) ** 2) + min(max(d2, dz), 0) - re;
  return min(shell, span(x, y, z, -4.55, 0, BED - 1.35, BED, -.95, .95, .3));
}
// the slot down the front of the head: straight down past the tension wheel, then slanting right to the needle (as in the video)
export const BEND = 4.95, FOOT = { x: -2.78, y: HEAD + .04 };
const slant = (x, y, z) => { const cx = (SLOT[0] + SLOT[1]) / 2, dx = FOOT.x - cx, dy = FOOT.y - BEND, l = Math.hypot(dx, dy), ux = dx / l, uy = dy / l, mx = (cx + FOOT.x) / 2, my = (BEND + FOOT.y) / 2, a = (x - mx) * ux + (y - my) * uy, b = -(x - mx) * uy + (y - my) * ux;
  return rbox(b, a, z - (D + .05), .24, l / 2 + .12, .35, .08); };
const groove = (x, y, z) => { const zz = z + taper(x, y); return min(span(x, y, zz, SLOT[0], SLOT[1], BEND - .1, TOP + .4, D - .3, D + .4, .1), slant(x, y, zz)); };
const pocket = (x, y, z) => max(sqrt((y - WHEEL.y) ** 2 + (z - WHEEL.z) ** 2) - WHEEL.r - .07, 4.7 - x); // the handwheel sits in it
const hook = (x, y, z) => span(x, y, z, NEEDLE.x - .62, NEEDLE.x + .62, BED - 1.2, BED - .16, .45, 1.2, .08); // behind the bobbin cover
export const openings = (x, y, z) => min(groove(x, y, z), pocket(x, y, z), hook(x, y, z));
export const castParts = [body, (x, y, z) => -groove(x, y, z), (x, y, z) => -pocket(x, y, z), (x, y, z) => -hook(x, y, z)];
export const cast = (x, y, z) => max(body(x, y, z), -openings(x, y, z));
// the extension table: a box round the free arm, open on top
const slot = (x, y, z) => span(x, y, z, -4.6, .6, BED - 1.38, BED + .6, -.99, .99, .1); // closed at the left end, round the end of the free arm
const under = (x, y, z) => span(x, y, z, -5.2, SPLIT + .5, -1, .8, -D - 1, -.3, .12); // open underneath at the back, as in a photo of the 252 from behind
export const tableParts = [(x, y, z) => span(x, y, z, -4.76, SPLIT, 0, BED, -D, D, .45), (x, y, z) => -slot(x, y, z), (x, y, z) => -under(x, y, z)];
export const table = (x, y, z) => max(tableParts[0](x, y, z), tableParts[1](x, y, z), tableParts[2](x, y, z));

// the two dials: what is printed round them, clockwise from the top
export const PAT = ['B1', 'B2', 'B3', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'], LENS = [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 'S'], STEP = PI / 6;
// every stitch: where the needle goes across for each hole (-1 left, 1 right), and for the blue row how the cloth moves (1 forwards, -1 back)
export const ROW = { B1: { x: [-1, -.35] }, B2: { x: [-1, 1], still: 1 }, B3: { x: [.35, 1], back: 1 }, A: { x: [0] }, B: { x: [-1] }, C: { x: [-1, 1] }, D: { x: [-1, -1 / 3, 1 / 3, 1, 1 / 3, -1 / 3] }, E: { x: [1, 1, 1, 1, 1, -1] }, F: { x: [1, 1, 1, -.4] }, G: { x: [1, 1, -1, 1, 1, -1, -1, 1] }, H: { x: [1, .5, 0, -.3, -.4, -.3, 0, .5] } };
export const BLUE = { A: { x: [0], s: [1, -1, 1] }, B: { x: [-1], s: [1, -1, 1] }, C: { x: [-1, 1], s: [1, -1, 1] }, D: { x: [-1, -1, 1, 1], s: [1, -1, 1, 1] }, E: { x: [1, 1, 1, -1], s: [1, -1, 1, 0] }, F: { x: [1, -1, 1, 1], s: [1, -1, 1, 1] }, G: { x: [-1, 1, 1, -1], s: [1, 0, -1, 1] }, H: { x: [-1, 1, -1, 1], s: [1, 1, -1, 1] } };
// hole i of a stitch: [across, how far the cloth moves after it, in stitch lengths]
export function hole(p, stretch, i) {
  const r = stretch && BLUE[p] ? BLUE[p] : ROW[p] || ROW.A, n = r.x.length, m = r.s ? r.s.length : 1;
  return [r.x[i % n], r.s ? r.s[i % m] : r.still ? 0 : r.back ? -1 : 1];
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
function meet(at, from, to, f = cast) {
  let a = from; const n = 90, d = (to - from) / n;
  for (let i = 1; i <= n; i++) { const b = from + d * i; if (f(...at(b)) < 0) { let lo = a, hi = b; for (let q = 0; q < 22; q++) { const m = (lo + hi) / 2; f(...at(m)) < 0 ? hi = m : lo = m; } const p = at((lo + hi) / 2); return { p, n: normal(...p, f) }; } a = b; }
  return null;
}
export const front = (x, y) => meet(z => [x, y, z], 3, -.5), back = (x, y) => meet(z => [x, y, z], -3, .5);
export const top = (x, z) => meet(y => [x, y, z], 8.6, 0), right = (y, z) => meet(x => [x, y, z], 6.5, 0);
// does the casting (and the table, when it is on) hide point b from point a?
let withTable = true; export const tableOn = v => { withTable = v; };
const solid = (x, y, z) => withTable ? min(cast(x, y, z), table(x, y, z)) : cast(x, y, z);
export function hidden(a, b) {
  const d = b.map((v, i) => v - a[i]), L = Math.hypot(...d); let t = .3;
  while (t < L - .16) { const v = solid(a[0] + d[0] * t / L, a[1] + d[1] * t / L, a[2] + d[2] * t / L); if (v < .004) return true; t += max(v * .8, .03); }
  return false;
}
