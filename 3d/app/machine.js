// Builds the machine out of parts that can move. No texts and no rules here: see app.js.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as G from './shape.js';
const { wx, wy } = G, { PI, sin, cos } = Math, V = (x, y, z) => new THREE.Vector3(x, y, z), rad = d => d * PI / 180;
export const LEN = [4, 3.75, 3.5, 3.25, 3, 2.75, 2.5, 2.25, 2, 1.75, 1.5, 1.25, 1, .75, .5, .25, 0, -.25, -.5, -.75, -1, -1.25, -1.5, -1.75, -2, -2.25, -2.5, -2.75, -3, -3.25, -3.5, -3.75, -4, 'A'];
const lenAngle = v => rad(v === 'A' ? -4 : 49 + v * 8.6);           // where the lever stands on the curved scale
export const NEEDLE = V(wx(214), 0, .26), PLATE = G.BED + .025, UNIT = .045; // UNIT: how wide "1" of stitch width looks

export function build(scene) {
  const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: .34, clearcoat: .7, clearcoatRoughness: .2, ...o });
  const M = {
    cream: phys('#ecd0ac', { vertexColors: true }), lid: phys('#ecd0ac'), pink: phys('#a06c70'), black: new THREE.MeshStandardMaterial({ color: '#1b1c1f', roughness: .38 }),
    rubber: new THREE.MeshStandardMaterial({ color: '#2a2a2c', roughness: .85 }), chrome: new THREE.MeshStandardMaterial({ color: '#d6dade', metalness: 1, roughness: .2 }),
    steel: new THREE.MeshStandardMaterial({ color: '#b3b8bd', metalness: .9, roughness: .38 }), dark: new THREE.MeshStandardMaterial({ color: '#241c18', roughness: .8 }),
    red: new THREE.MeshStandardMaterial({ color: '#c4212c', roughness: .6 }), blue: new THREE.MeshStandardMaterial({ color: '#1f5fa8', roughness: .6 }), wood: new THREE.MeshStandardMaterial({ roughness: .62 }),
    brown: new THREE.MeshStandardMaterial({ color: '#5b302b', roughness: .7 }), white: new THREE.MeshStandardMaterial({ color: '#fff' })
  };
  const root = new THREE.Group(); scene.add(root);
  const pick = [];                                                   // what a finger can touch
  const add = (geo, mat, x = 0, y = 0, z = 0, parent = root, id) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); if (id) { m.userData.id = id; pick.push(m); } return m; };
  const grp = (x = 0, y = 0, z = 0, parent = root) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };
  const box = (w, h, d, r = .03) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.1, h / 2.1, d / 2.1));
  const cyl = (r, h, axis = 'y', seg = 36, r2 = r) => { const g = new THREE.CylinderGeometry(r2, r, h, seg); if (axis === 'x') g.rotateZ(PI / 2); if (axis === 'z') g.rotateX(PI / 2); return g; };
  const tube = (pts, r, seg = 40) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => p.isVector3 ? p : V(...p)), false, 'catmullrom', .4), seg, r, 10);
  const lathe = (pts, seg = 72) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), seg);
  const touch = (r, x, y, z, parent, id) => { const m = add(new THREE.SphereGeometry(r, 10, 8), M.black, x, y, z, parent, id); m.visible = m.castShadow = false; return m; }; // a bigger, invisible finger target
  const canvas = (w, h, draw, mat = {}) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.MeshPhysicalMaterial({ map: t, roughness: .36, ...mat }); m.userData.canvas = c; return m; };
  const from = s => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(s.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(s.nor, 3)); g.setIndex(s.idx); return g; };
  // a sticker that follows the casting
  const wrap = (at, nu, nv, off, mat, parent = root, o = [0, 0, 0]) => {
    const pos = [], nor = [], uv = [], idx = [];
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const s = at(i / nu, j / nv); pos.push(...s.p.map((v, a) => v + s.n[a] * off - o[a])); nor.push(...s.n); uv.push(i / nu, 1 - j / nv); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
    const g = from({ pos, nor, idx }); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); const m = add(g, mat, 0, 0, 0, parent); m.castShadow = false; return m;
  };
  const onFront = (X0, X1, Y0, Y1) => (u, v) => G.front(wx(X0 + (X1 - X0) * u), wy(Y0 + (Y1 - Y0) * v));
  const onArm = (X0, X1, a0, a1) => (u, v) => G.around(wx(X0 + (X1 - X0) * u), rad(a0 + (a1 - a0) * v));

  // ---- castings
  const skin = G.skin(G.cast, [-5.2, .55, -1.8], [4.8, 7.7, 1.8], .075, G.castParts), bodyGeo = from(skin), col = [];
  for (const w of skin.part) col.push(...(w ? [.2, .16, .13] : [1, 1, 1]));
  bodyGeo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); add(bodyGeo, M.cream);
  add(from(G.skin(G.base, [-5.4, -.1, -2.3], [5.1, 1, 2.3], .1)), M.pink);
  const line = (pts, r = .012, mat = M.brown) => add(tube(pts, r, pts.length * 3), mat).castShadow = false;
  const loop = (X, a0, a1, cy) => { const r = []; for (let a = a0; a <= a1; a += 4) { const s = G.around(wx(X), rad(a), cy); if (s) r.push(s.p); } return r; };
  line(loop(168, -58, 236, 5.6)); line(loop(590, -28, 208)); line(loop(894, -30, 210));
  const seam = X => X < 560 ? 644 : X < 720 ? 644 + 38 * G.ss(560, 720, X) : 682;
  for (const f of [G.front, G.back]) { const r = []; for (let X = 76; X <= 1008; X += 14) { const s = f(wx(X), wy(seam(X))); if (s) r.push(s.p); } line(r); }
  // table, with the edge where the book wants it: about 12.5 cm in front of the base
  M.wood.map = canvas(1024, 512, (c, w, h) => { c.fillStyle = '#a9744a'; c.fillRect(0, 0, w, h); let s = 7; const R = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 420; i++) { const y = R() * h; c.strokeStyle = `rgba(${R() < .5 ? '86,48,24' : '214,160,112'},${.05 + R() * .13})`; c.lineWidth = .6 + R() * 2.4; c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(w * .3, y + R() * 18 - 9, w * .7, y + R() * 18 - 9, w, y + R() * 10 - 5); c.stroke(); } }).map;
  add(box(15.4, .36, 10.8, .1), M.wood, -.35, -.18, .1);

  // ---- lettering
  const R0 = '#b3202a', INK = '#1d1f21';
  wrap(onFront(236, 551, 250, 312), 40, 10, .006, canvas(1260, 248, c => {
    c.scale(4, 4); c.translate(-236, -250); c.fillStyle = c.strokeStyle = R0; const F = d => c.fill(new Path2D(d)); F('M240 254H547L541 263H246Z');
    for (let i = 0; i < 3; i++) { F(`M${246 + 9 * i} ${268 + 13 * i}H336V${277 + 13 * i}H${252 + 9 * i}Z`); F(`M${541 - 9 * i} ${268 + 13 * i}H453V${277 + 13 * i}H${535 - 9 * i}Z`); }
    c.lineWidth = 7.5; c.stroke(new Path2D('M365 272H350V299H365M350 285H362M376 268V299H391M401 303V272L419 299V268M429 303V272H446V303M429 288H446'));
  }, { transparent: true }));
  const digit = (c, t, x, y, s, f = INK, rot = 0) => { c.save(); c.translate(x, y); c.rotate(rot); c.fillStyle = f; c.font = `700 ${s}px Figtree, Arial, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, 0, 0); c.restore(); };
  const metal = (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#f1f3f4'); g.addColorStop(.5, '#cfd4d8'); g.addColorStop(1, '#b4babf'); c.fillStyle = g; c.fillRect(0, 0, w, h); };

  // ---- stitch length: curved scale, slot, lever
  const A0 = 92, A1 = -13, aY = (a, h) => (A0 - a) / (A0 - A1) * h;
  wrap(onArm(801, 839, A0, A1), 4, 40, .012, canvas(200, 1000, (c, w, h) => {
    metal(c, w, h); for (let v = 4; v >= -4; v -= .5) { const y = aY(49 + v * 8.6, h); c.fillStyle = INK; c.fillRect(v % 1 ? 150 : 128, y - 2.5, v % 1 ? 50 : 72, 5); if (v % 1 === 0) digit(c, Math.abs(v), 74, y, 62); }
    digit(c, 'A', 74, aY(-4, h), 66, R0); c.fillStyle = R0; c.fillRect(128, aY(-4, h) - 3, 72, 6);
  }, { metalness: .35, roughness: .4 }));
  wrap(onArm(839, 867, A0, A1), 4, 40, .01, M.black); wrap(onArm(867, 889, A0, A1), 3, 40, .012, M.steel);
  const lenAt = {}; for (const v of LEN) lenAt[v] = G.around(wx(853), lenAngle(v));
  const len = grp(); add(box(.2, .16, .16, .04), M.chrome, 0, 0, .07, len); add(cyl(.075, .3, 'z', 24), M.black, .02, 0, .27, len, 'len'); add(cyl(.082, .05, 'z', 24), M.chrome, .02, 0, .43, len, 'len'); add(box(.26, .035, .03, .01), M.red, -.16, 0, .03, len); touch(.24, .02, 0, .3, len, 'len');

  // ---- stitch width and needle position: the chrome bar
  const pz = G.front(wx(700), wy(308)).p[2] + .05, bar = grp(wx(698), wy(308), pz - .12);
  add(box(2.04, .56, .3, .05), M.steel, 0, 0, 0, bar);
  const face = canvas(792, 200, (c, w, h) => { metal(c, w, h); c.fillStyle = INK; c.beginPath(); c.roundRect(164, 112, 336, 64, 14); c.fill(); for (let i = 0; i < 5; i++) { digit(c, i, 204 + i * 60, 52, 58); c.fillStyle = INK; c.fillRect(202 + i * 60, 86, 4, 18); } c.beginPath(); c.roundRect(540, 102, 244, 80, 20); c.fill(); c.fillStyle = R0; c.beginPath(); c.moveTo(648, 62); c.lineTo(684, 62); c.lineTo(666, 94); c.fill(); }, { metalness: .35, roughness: .4 });
  const fm = add(new THREE.PlaneGeometry(1.98, .5), face, 0, 0, .152, bar); fm.castShadow = false;
  const wid = grp(0, wy(318), pz + .03); add(box(.09, .15, .12, .02), M.chrome, 0, .02, .03, wid); add(cyl(.085, .34, 'y', 20, .06), M.black, 0, -.14, .15, wid, 'wid').rotation.x = -.35; touch(.22, 0, -.1, .15, wid, 'wid');
  const pos = grp(wx(765.5), wy(318.5), pz - .17), rim = canvas(1024, 64, (c, w, h) => { c.fillStyle = '#1b1c1f'; c.fillRect(0, 0, w, h); c.fillStyle = '#54585d'; for (let i = 0; i < 64; i++) c.fillRect(i * 16, 6, 5, h - 12); c.fillStyle = '#fff'; c.fillRect(-6, 0, 12, h); c.fillRect(w - 6, 0, 12, h); });
  add(cyl(.3, .16, 'y', 64), [rim, M.black, M.black], 0, 0, 0, pos, 'pos'); touch(.3, 0, 0, .25, pos, 'pos');

  // ---- disc cover and stitch disc
  const hz = -.63, hy = G.top(wx(703), hz).p[1], lidG = grp(0, hy, hz), lg = from(G.skin(G.lid, [.4, 5.9, -.75], [2.5, 7.65, 1.5], .035, G.lidParts)); lg.translate(0, -hy, -hz);
  add(lg, M.lid, 0, 0, 0, lidG, 'disc');
  wrap((u, v) => { const s = onFront(618, 792, 158, 240)(u, v); return s; }, 24, 12, .04, canvas(1044, 492, c => { c.translate(522, 262); c.rotate(-.06); c.fillStyle = R0; c.font = '262px Damion, cursive'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('Supermatic', 0, 0, 960); }, { transparent: true }), lidG, [0, hy, hz]);
  const axle = grp(wx(703), 6.24, .3); add(cyl(.72, .06), M.steel, 0, .02, 0, axle); add(cyl(.09, .62), M.chrome, 0, .33, 0, axle); add(cyl(.055, .07), M.red, 0, .67, 0, axle);
  const discFace = canvas(256, 256, () => {}, {}), disc = grp(0, .3, 0, axle), wavy = []; for (let i = 0; i <= 160; i++) { const a = i / 160 * 2 * PI, r = .6 + .045 * sin(a * 9); wavy.push(new THREE.Vector2(r * cos(a), r * sin(a))); }
  const cam = new THREE.ExtrudeGeometry(new THREE.Shape(wavy), { depth: .1, bevelEnabled: true, bevelSize: .015, bevelThickness: .015, bevelSegments: 2, curveSegments: 1 }); cam.rotateX(-PI / 2); add(cam, M.black, 0, 0, 0, disc, 'disc'); const df = add(new THREE.CircleGeometry(.52, 48).rotateX(-PI / 2), discFace, 0, .118, 0, disc); df.castShadow = false;
  const setDisc = n => { const c = discFace.userData.canvas.getContext('2d'); c.fillStyle = '#26282b'; c.fillRect(0, 0, 256, 256); c.strokeStyle = n > 100 ? '#fff' : '#555b61'; c.lineWidth = 5; c.beginPath(); c.arc(128, 128, 100, 0, 7); c.stroke(); digit(c, n || '', 128, 186, 62, '#fff'); c.fillStyle = '#0c0c0d'; c.beginPath(); c.arc(128, 128, 24, 0, 7); c.fill(); discFace.map.needsUpdate = true; };

  // ---- head: tension wheel, take-up lever, hook, pressure dial, foot lifter
  const marks = canvas(2048, 128, (c, w, h) => { c.fillStyle = '#1b1c1f'; c.fillRect(0, 0, w, h); c.fillStyle = '#6b7076'; for (let i = 0; i < 128; i++) c.fillRect(i * 16, 6, 5, 34); for (let n = 1; n <= 9; n++) { const a = -19 + (5 - n) * 17, x = ((a / 360) % 1 + 1) % 1 * w; digit(c, n, x, 84, 74, '#fff', PI / 2); } });
  const tens = grp(wx(144), 4.72, 0); add(cyl(.86, .35, 'x', 96), [marks, M.black, M.black], 0, 0, 0, tens, 'tens');
  const tick = G.front(wx(168), 4.72 + .84 * sin(rad(-19))); add(box(.1, .035, .03, .01), M.red, wx(171), tick.p[1], tick.p[2] + .01);
  wrap(onFront(150, 166, 188, 330), 2, 16, .008, M.dark);
  const strip = []; for (let Y = 206; Y <= 398; Y += 12) { const s = G.front(wx(139), wy(Y)); strip.push([s.p[0], s.p[1], s.p[2] + .05]); } add(tube(strip, .055, 40), M.chrome);
  const take = grp(wx(158), 6.3, .92); add(tube([[0, .02, -.1], [0, .05, .2], [0, .0, .42]], .035, 20), M.chrome, 0, 0, 0, take, 'thread'); add(new THREE.TorusGeometry(.055, .022, 10, 24).rotateY(PI / 2), M.chrome, 0, -.03, .47, take, 'thread'); touch(.2, 0, 0, .4, take, 'thread');
  const hk = G.top(wx(178), -.42).p; add(tube([[hk[0], hk[1] - .05, hk[2]], [hk[0], hk[1] + .2, hk[2]], [hk[0] + .07, hk[1] + .26, hk[2]], [hk[0] + .12, hk[1] + .16, hk[2]]], .024, 24), M.chrome, 0, 0, 0, root, 'thread');
  const press = grp(wx(203), 7.17, .12), pr = canvas(1024, 64, (c, w, h) => { c.fillStyle = '#1b1c1f'; c.fillRect(0, 0, w, h); c.fillStyle = '#5a5f65'; for (let i = 0; i < 64; i++) c.fillRect(i * 16, 6, 5, h - 12); });
  add(cyl(.42, .52, 'z', 64), [pr, M.black, M.black], 0, 0, 0, press, 'press'); touch(.33, 0, .32, 0, press, 'press');
  const lift = grp(wx(214), 5.8, -.82); add(tube([[0, 0, 0], [0, .02, -.3], [0, .08, -.62]], .045, 16), M.chrome, 0, 0, 0, lift, 'foot'); add(box(.26, .07, .2, .03), M.chrome, 0, .09, -.68, lift, 'foot'); touch(.28, 0, .07, -.55, lift, 'foot');
  const lamp = add(new THREE.SphereGeometry(.12, 20, 14), new THREE.MeshStandardMaterial({ color: '#f5ead2', emissive: '#ffd98a', emissiveIntensity: 0, roughness: .3 }), wx(268), 4.0, .06), glow = new THREE.PointLight('#ffdca0', 0, 5, 2); glow.position.set(wx(264), 3.84, .3); root.add(glow);

  // ---- needle, foot, plate, feed teeth, bobbin
  const nd = grp(NEEDLE.x, 3.1, NEEDLE.z); add(cyl(.02, .46, 'y', 12), M.steel, 0, .4, 0, nd); add(cyl(.004, .18, 'y', 12, .02), M.steel, 0, .09, 0, nd); add(box(.3, .24, .26, .04), M.chrome, 0, .72, 0, nd); add(cyl(.05, .16, 'x', 20), M.black, .24, .74, 0, nd); add(cyl(.05, 1.7), M.chrome, 0, 1.6, 0, nd); add(tube([[-.05, .84, .1], [-.05, .95, .14], [.02, .97, .15], [.04, .9, .14]], .014, 16), M.chrome, 0, 0, 0, nd);
  const ft = grp(NEEDLE.x, 3, 0), sole = new THREE.Shape(); sole.moveTo(-.46, 0); sole.lineTo(.34, 0); sole.quadraticCurveTo(.52, .02, .62, .17); sole.lineTo(.56, .22); sole.quadraticCurveTo(.46, .08, .3, .075); sole.lineTo(-.46, .075); sole.closePath();
  const toe = new THREE.ExtrudeGeometry(sole, { depth: .13, bevelEnabled: true, bevelSize: .008, bevelThickness: .008, bevelSegments: 2 }); toe.rotateY(-PI / 2);
  add(toe, M.chrome, -.065, 0, 0, ft, 'foot'); add(toe, M.chrome, .195, 0, 0, ft, 'foot'); add(box(.4, .09, .34, .03), M.chrome, 0, .11, -.28, ft); add(box(.19, .56, .28, .04), M.chrome, -.06, .4, -.15, ft, 'foot'); add(cyl(.05, 1.5), M.chrome, -.09, 1.3, -.15, ft); add(cyl(.032, .2, 'x', 16), M.chrome, -.22, .46, -.15, ft); add(cyl(.1, .12, 'x', 28), M.black, -.34, .46, -.15, ft);
  const plate = canvas(748, 480, (c, w, h) => { metal(c, w, h); const X = x => (x - 125) / 187 * w, Z = z => (z + .2) / 1.2 * h; c.fillStyle = '#33363a'; for (const x of [195, 207, 219, 231]) c.fillRect(X(x) - 9, Z(-.12), 18, Z(.66) - Z(-.12)); c.fillStyle = '#c7ccd0'; c.fillRect(X(201), Z(.2), X(227) - X(201), Z(.34) - Z(.2)); c.fillStyle = '#15161a'; c.beginPath(); c.roundRect(X(204), Z(.24), X(224) - X(204), Z(.29) - Z(.24), 6); c.fill(); c.fillStyle = '#6e757b'; for (let i = 0; i < 6; i++) c.fillRect(X(248 + i * 10), Z(-.1), 3, h * .8); }, { metalness: .4, roughness: .38 });
  add(box(1.87, .06, 1.2, .02), M.steel, wx(218.5), G.BED + .002, .4, root, 'cloth'); const pf = add(new THREE.PlaneGeometry(1.85, 1.18).rotateX(-PI / 2), plate, wx(218.5), G.BED + .034, .4); pf.castShadow = false;
  const saw = new THREE.Shape(); saw.moveTo(-.32, -.1); for (let i = 0; i < 16; i++) { saw.lineTo(-.32 + i * .055, 0); saw.lineTo(-.32 + i * .055 + .05, .028); } saw.lineTo(.56, -.1); const sg = new THREE.ExtrudeGeometry(saw, { depth: .045, bevelEnabled: false }); sg.rotateY(-PI / 2);
  const feed = grp(0, G.BED, 0); for (const X of [195, 207, 219, 231]) add(sg, M.steel, wx(X) + .022, 0, 0, feed);
  const cover = grp(G.WELL.x, G.BED + .02, -.9); add(box(1.12, .045, .82, .02), M.chrome, 0, 0, .27, cover, 'cover');
  const bob = grp(G.WELL.x, 2.44, G.WELL.z), holes = canvas(256, 256, c => { c.fillStyle = '#e6e9eb'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#4c5156'; for (let i = 0; i < 7; i++) { c.beginPath(); c.arc(128 + 78 * cos(i * .8976), 128 + 78 * sin(i * .8976), 17, 0, 7); c.fill(); } c.beginPath(); c.arc(128, 128, 28, 0, 7); c.fill(); }, { metalness: .5, roughness: .35 });
  const bobbin = (parent, r = .3, h = .3) => { const g = grp(0, 0, 0, parent), flange = cyl(r, .03, 'y', 48); add(flange, M.chrome, 0, .015, 0, g); add(flange, M.chrome, 0, h, 0, g); add(cyl(.09, h), M.steel, 0, h / 2, 0, g); const top = add(new THREE.CircleGeometry(r, 48).rotateX(-PI / 2), holes, 0, h + .017, 0, g); top.castShadow = false; const y = add(cyl(1, h - .06), M.blue, 0, h / 2 + .005, 0, g); y.scale.set(.2, 1, .2); return { g, yarn: y }; };
  const b1 = bobbin(bob); b1.yarn.scale.set(.27, 1, .27); touch(.35, 0, .2, 0, bob, 'cover');
  for (const [X, z] of [[88, .82], [88, -.82], [352, .82], [352, -.82]]) add(cyl(.05, .02, 'y', 20), M.steel, wx(X), G.BED + .006, z).castShadow = false;
  add(cyl(.055, .016, 'y', 24), M.red, wx(585), G.BED + .008, .1).castShadow = false;
  for (const [X, Y, r] of [[342, 352, .045], [850, 385, .08]]) { const s = G.front(wx(X), wy(Y)); add(cyl(r, .02, 'z', 24), M.dark, ...s.p).castShadow = false; }

  // ---- spool shelf at the back
  add(box(1.35, .16, .95, .06), M.lid, wx(708), 6.42, -1.5); add(cyl(.03, 1.45, 'y', 14), M.chrome, wx(735), 7.2, -1.72);
  const spool = grp(wx(689), 6.5, -1.55); add(cyl(.03, 1.6, 'y', 14), M.chrome, 0, .8, 0, spool); add(cyl(.27, .08), M.brown, 0, .06, 0, spool); add(cyl(.27, .08), M.brown, 0, 1.0, 0, spool); const yarn = add(lathe([[.2, .1], [.24, .16], [.235, .5], [.24, .9], [.2, .96]]), M.red, 0, 0, 0, spool, 'thread'); touch(.4, 0, .55, 0, spool, 'thread');

  // ---- handwheel, its knob, the bobbin winder
  const wheel = grp(WHEELX(), G.WHEEL.y, 0), disk = lathe([[.0, .03], [1.2, .03], [1.35, .07], [1.39, .2], [1.385, .42], [1.3, .62], [1.12, .74], [.98, .76], [.86, .74], [.81, .66], [.8, .5]], 96); disk.rotateZ(-PI / 2); add(disk, M.pink, 0, 0, 0, wheel, 'wheel');
  const dish = lathe([[.52, .46], [.8, .5]], 72); dish.rotateZ(-PI / 2); add(dish, Object.assign(M.brown.clone(), { side: THREE.DoubleSide }), 0, 0, 0, wheel, 'wheel');
  const spokes = add(new THREE.TorusGeometry(1.24, .014, 6, 96).rotateY(PI / 2), M.white, .69, 0, 0, wheel); spokes.material = new THREE.MeshStandardMaterial({ color: '#e6beb6' });
  const knob = grp(.62, 0, 0, wheel), kg = lathe([[.53, -.2], [.53, .08], [.48, .17], [.3, .2], [0, .2]], 64); kg.rotateZ(-PI / 2); add(kg, M.lid, 0, 0, 0, knob, 'knob'); add(cyl(.09, .03, 'x', 24), M.steel, .205, 0, 0, knob, 'knob'); add(box(.02, .5, .06, .008), M.brown, .2, .0, 0, knob, 'knob');
  const wy0 = G.top(wx(915), 0).p[1], slot = (x, y) => { }; wrap((u, v) => G.top(wx(884 + 94 * u), .09 - .18 * v), 8, 2, .01, M.dark);
  const wind = grp(wx(905), wy0, 0), spin = grp(0, 0, 0, wind); add(cyl(.36, .08, 'y', 48), M.rubber, 0, .02, 0, spin, 'wind'); add(cyl(.05, .62, 'y', 16), M.chrome, 0, .35, 0, spin, 'wind'); const b2 = bobbin(spin, .3, .34); b2.g.position.y = .1; b2.g.children.forEach(m => { m.userData.id = 'wind'; pick.push(m); }); touch(.4, 0, .3, 0, wind, 'wind');
  const sy = G.top(wx(958), -.5).p[1]; add(cyl(.05, .2), M.black, wx(958), sy + .06, -.5); add(cyl(.18, .1, 'y', 32), M.black, wx(958), sy + .18, -.5);

  // ---- knee lever, cable, plate with switch and socket
  const kp = G.front(wx(917), wy(768)).p, knee = grp(...kp); add(cyl(.15, .3, 'z', 32), M.chrome, ...[kp[0], kp[1], kp[2] + .03]); add(tube([[0, 0, -.1], [0, 0, 1.4], [0, 0, 3.6], [0, 0, 4.05], [0, -.14, 4.3], [0, -.45, 4.36], [0, -1.7, 4.36], [0, -3.1, 4.36]], .07, 90), M.chrome, 0, 0, 0, knee, 'knee'); add(new THREE.CapsuleGeometry(.2, .9, 8, 20), M.black, 0, -3.3, 4.36, knee, 'knee'); touch(.4, 0, -.2, 4.3, knee, 'knee'); touch(.5, 0, -3.3, 4.36, knee, 'knee'); touch(.28, 0, 0, 2.4, knee, 'knee');
  const px = G.right(1.44, 0).p[0], pan = grp(px - .03, 1.45, 0); add(box(.12, .94, 1.9, .04), M.black, 0, 0, 0, pan);
  const lab = canvas(380, 190, (c, w, h) => { metal(c, w, h); digit(c, 'ELNA', 190, 52, 58); digit(c, '220 V', 190, 132, 54); }, { metalness: .3 }), lp = add(new THREE.PlaneGeometry(.62, .31).rotateY(PI / 2), lab, .064, .22, 0, pan); lp.castShadow = false;
  const sw = grp(.06, -.16, .6, pan); add(cyl(.13, .05, 'x', 28), M.steel, 0, 0, 0, sw, 'light'); const swl = grp(.03, 0, 0, sw); add(cyl(.035, .24, 'x', 14, .05), M.chrome, .1, 0, 0, swl, 'light'); touch(.24, .1, 0, 0, sw, 'light');
  add(box(.05, .5, .52, .03), M.rubber, .06, -.14, -.6, pan, 'plug'); for (const z of [-.12, .12]) add(cyl(.045, .02, 'x', 16), M.chrome, .09, -.14, -.6 + z, pan);
  const plug = grp(0, 0, 0); { const x = px + .05, y = 1.31, z = -.6; for (const d of [-.12, .12]) add(cyl(.035, .34, 'x', 12), M.chrome, x + .06, y, z + d, plug); add(box(.5, .42, .46, .1), M.black, x + .36, y, z, plug, 'plug'); add(tube([[x + .55, y, z], [x + 1.1, y - .05, z - .05], [x + 1.75, .55, z - .35], [x + 2.1, .1, z - .9], [x + 2.2, .08, z - 2.2], [x + 1.9, .08, z - 3.8], [x + 1.9, .02, z - 4.75], [x + 1.9, -1.2, z - 5.0]], .075, 80), M.black, 0, 0, 0, plug, 'plug'); touch(.42, x + .4, y, z, plug, 'plug'); }

  // ---- cloth: a strip that hangs over the free arm, with a picture that scrolls under the needle
  const CW = 3.3, CL = 5.2, path = a => { const s = Math.sign(a), b = Math.abs(a), e = 1.2, r = .3; if (b < e) return [a, 0, 0, 1]; const t = (b - e) / r; if (t < 1.35) return [s * (e + r * sin(t)), -r * (1 - cos(t)), s * sin(t), cos(t)]; const d = b - e - 1.35 * r; return [s * (e + r * sin(1.35) + d * cos(1.35)), -r * (1 - cos(1.35)) - d * sin(1.35), s * sin(1.35), cos(1.35)]; };
  const clothMat = canvas(528, 832, () => {}, { roughness: .92, side: THREE.DoubleSide }), layers = [];
  const cloth = grp(wx(250), PLATE + .03, 0); for (const k of [0, 1]) layers.push(wrap((u, v) => { const [z, y, nz, ny] = path(CL * (v - .5)); return { p: [CW * (u - .5), y, z], n: [0, ny, nz] }; }, 1, 70, 0, clothMat, cloth)); layers.forEach(m => { m.userData.id = 'cloth'; m.castShadow = true; pick.push(m); });

  // ---- threads: short straight pieces between points
  const string = mat => { const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 6), mat, 40); m.castShadow = false; m.frustumCulled = false; root.add(m); const q = new THREE.Quaternion(), up = V(0, 1, 0), mx = new THREE.Matrix4(); return { m, set(pts, r = .012) { m.count = Math.max(0, pts.length - 1); for (let i = 0; i < m.count; i++) { const d = pts[i + 1].clone().sub(pts[i]), l = d.length() || 1e-4; q.setFromUnitVectors(up, d.divideScalar(l)); m.setMatrixAt(i, mx.compose(pts[i].clone().lerp(pts[i + 1], .5), q, V(r, l, r))); } m.instanceMatrix.needsUpdate = true; } }; };
  const redT = string(M.red), blueT = string(M.blue), tw = a => V(wx(136), 4.72 + .885 * sin(rad(a)), .885 * cos(rad(a))), headBack = [7.1, 6.8, 6.5, 6.2, 5.9, 5.6, 5.3].map(y => { const p = G.back(wx(150), y).p; return V(p[0], p[1], p[2] - .025); });
  const topPath = (needleY, nx, takeY) => [V(wx(689), 7.1, -1.32), V(hk[0] + .09, hk[1] + .19, hk[2]), ...headBack, tw(200), tw(230), tw(260), tw(290), tw(320), tw(345), V(wx(140), 5.0, G.front(wx(140), 5).p[2] + .03), V(wx(158), takeY - .03, 1.39), V(wx(186), 4.3, .72), V(nx, needleY + .9, NEEDLE.z + .15), V(nx, needleY + .55, NEEDLE.z + .06), V(nx, needleY + .12, NEEDLE.z + .02)];
  const windPath = x => [V(wx(689), 7.1, -1.32), V(hk[0] + .09, hk[1] + .19, hk[2]), V(x - .2, wy0 + .3, .12)];

  // ---- an arrow that shows "towards you" on the handwheel
  const arrow = grp(WHEELX() + .4, G.WHEEL.y, 0), AR = new THREE.MeshBasicMaterial({ color: '#c4161f' }), arc = []; for (let a = 100; a >= 12; a -= 4) arc.push(V(0, 1.62 * sin(rad(a)), 1.62 * cos(rad(a)))); const am = add(tube(arc, .05, 50), AR, 0, 0, 0, arrow); const tip = add(new THREE.ConeGeometry(.14, .34, 20), AR, 0, 1.62 * sin(rad(6)), 1.62 * cos(rad(6)), arrow); tip.rotation.x = PI - rad(8) ; [am, tip].forEach(m => { m.castShadow = m.receiveShadow = false; });

  function WHEELX() { return wx(1007); }
  return { root, pick, M, G, len, lenAt, wid, pos, lidG, disc, setDisc, tens, take, press, lift, lamp, glow, nd, ft, feed, cover, bob, wheel, knob, wind, spin, wound: b2.yarn, knee, swl, plug, cloth, layers, clothMat, CW, CL, yarn, redT, blueT, topPath, windPath, arrow, pz, wy0, px, hk, kp };
}
