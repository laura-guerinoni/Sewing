// Builds the Millepunti 254 out of parts that can move. No words and no rules here: see main.js and text.js.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as G from './shape.js';
const { PI, sin, cos } = Math, V = (x, y, z) => new THREE.Vector3(x, y, z), rad = d => d * PI / 180;
const { BED, D, TOP, NEEDLE, WHEEL, HEAD, PAT, LENS, STEP } = G;
export const PLATE = BED + .03, DIAL_Y = 5.68, TENS = { x: -3.2, y: 6.2, z: D - .4, r: .44 };

export function build(scene) {
  const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: .4, clearcoat: .35, clearcoatRoughness: .3, ...o });
  const M = {
    white: phys('#f3f0ea', { vertexColors: true }), shell: phys('#f3f0ea'), grey: phys('#d7d3cb'), black: new THREE.MeshStandardMaterial({ color: '#1d1e21', roughness: .45 }),
    rubber: new THREE.MeshStandardMaterial({ color: '#2a2a2c', roughness: .85 }), chrome: new THREE.MeshStandardMaterial({ color: '#d6dade', metalness: 1, roughness: .2 }),
    steel: new THREE.MeshStandardMaterial({ color: '#b3b8bd', metalness: .9, roughness: .36 }), tan: phys('#dcb98a'), red: new THREE.MeshStandardMaterial({ color: '#c4212c', roughness: .55 }),
    clear: new THREE.MeshPhysicalMaterial({ color: '#e8f1f6', roughness: .15, transmission: .6, transparent: true, opacity: .75 }),
    wood: new THREE.MeshStandardMaterial({ roughness: .62 }), dgrey: new THREE.MeshStandardMaterial({ color: '#4a4c50', roughness: .6 })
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
  const canvas = (w, h, draw, mat = {}) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.MeshPhysicalMaterial({ map: t, roughness: .4, ...mat }); m.userData.canvas = c; return m; };
  const from = s => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(s.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(s.nor, 3)); g.setIndex(s.idx); return g; };
  const text = (c, t, x, y, s, f = '#1d1f21', w = 700, align = 'center') => { c.fillStyle = f; c.font = `${w} ${s}px Figtree, Arial, sans-serif`; c.textAlign = align; c.textBaseline = 'middle'; c.fillText(t, x, y); };
  // a flat sticker on a flat face: front (z), right side (x) or top (y)
  const decal = (mat, w, h, x, y, z, face = 'front', parent = root) => { const g = new THREE.PlaneGeometry(w, h); if (face === 'right') g.rotateY(PI / 2); if (face === 'top') g.rotateX(-PI / 2); const m = add(g, mat, x, y, z, parent); m.castShadow = false; return m; };
  const RED = '#c4212c', BLU = '#2a63b8', INK = '#1d1f21';

  // ---- the white body and the extension table
  const skin = G.skin(G.cast, [-5.1, -.1, -2], [5.2, 7.75, 2], .07, G.castParts), bodyGeo = from(skin), col = [], tint = [[1, 1, 1], [.8, .78, .74], [.3, .3, .31], [.5, .5, .5]];
  for (const w of skin.part) col.push(...tint[w]);
  bodyGeo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); add(bodyGeo, M.white);
  const ext = grp(); add(from(G.skin(G.table, [-4.95, -.1, -2], [-.6, BED + .1, 2], .06, G.tableParts)), M.shell, 0, 0, 0, ext, 'table');
  add(box(.04, BED - .2, .02, .01), M.grey, G.SPLIT + .01, BED / 2, D + .002, ext); touch(.5, -3.5, 1.3, D, ext, 'table');
  for (const [x, z] of [[-3.9, 1.4], [-3.9, -.05], [4.4, 1.4], [4.4, -1.4]]) add(cyl(.2, .06, 'y', 20), M.rubber, x, -.02, z, x < 0 ? ext : undefined).castShadow = false; // the left pair sits under the extension table and leaves with it
  add(new THREE.PlaneGeometry(3.6, .66).rotateY(PI), new THREE.MeshStandardMaterial({ color: '#4a4846', roughness: 1 }), -2.75, .36, -.33, ext).castShadow = false; // the dark space under the back of the table
  add(new THREE.PlaneGeometry(1.6, .34).rotateY(PI), canvas(400, 85, (c, w, h) => { c.fillStyle = '#d9dade'; c.beginPath(); c.roundRect(0, 0, w, h, 10); c.fill(); c.fillStyle = '#6d7076'; c.fillRect(70, 14, w - 84, h - 28); text(c, 'No', 36, h / 2, 34, '#3b3c40', 700); }, { transparent: true }), 3.2, .78, -D - .004).castShadow = false; // the serial number plate, low on the back
  // the wooden table it stands on
  M.wood.map = canvas(1024, 512, (c, w, h) => { c.fillStyle = '#a9744a'; c.fillRect(0, 0, w, h); let s = 7; const R = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 420; i++) { const y = R() * h; c.strokeStyle = `rgba(${R() < .5 ? '86,48,24' : '214,160,112'},${.05 + R() * .13})`; c.lineWidth = .6 + R() * 2.4; c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(w * .3, y + R() * 18 - 9, w * .7, y + R() * 18 - 9, w, y + R() * 10 - 5); c.stroke(); } }).map;
  const wood = add(box(19, .36, 12.4, .1), M.wood, 0, -.2, .6);

  // ---- the stitch chart along the top of the front, drawn from the same stitches the machine sews
  const CH = [-1.95, 2.65, 6.43, 7.0], pw = 2300, ph = Math.round(pw * (CH[3] - CH[2]) / (CH[1] - CH[0]));
  decal(canvas(pw, ph, (c, w, h) => {
    const step = (w - 330) / 16, x0 = 330 + step / 2, T0 = h * .42, B0 = h * .95;
    const sym = (x, p, blue) => {
      c.strokeStyle = blue ? BLU : INK; c.lineWidth = blue ? 8 : 5; c.lineJoin = c.lineCap = 'round'; c.beginPath(); let z = 0; const pts = [];
      for (let i = 0; i < 14; i++) { const [a, s] = G.hole(p, blue, i); pts.push([x + a * 22, z]); z += s; }
      const zs = pts.map(q => q[1]), lo = Math.min(...zs), hi = Math.max(...zs) || 1; pts.forEach(([a, q], i) => { const y = B0 - (q - lo) / (hi - lo) * (B0 - T0); i ? c.lineTo(a, y) : c.moveTo(a, y); }); c.stroke();
    };
    for (let i = 0; i < 3; i++) { const x = 70 + i * 95; c.strokeStyle = RED; c.lineWidth = 6; c.strokeRect(x - 28, T0, 56, B0 - T0); text(c, ['3', '2 4', '1'][i], x, (T0 + B0) / 2, 30, RED, 800); }
    'ABCDEFGHABCDEFGH'.split('').forEach((L, i) => { const x = x0 + i * step, b = i > 7; text(c, L, x, h * .2, h * .24, b ? BLU : INK, b ? 800 : 600); sym(x, L, b); });
  }, { transparent: true }), CH[1] - CH[0], CH[3] - CH[2], (CH[0] + CH[1]) / 2, (CH[2] + CH[3]) / 2, D + .004);
  // the carrying handle, folded flat into its place on top (it lifts up, as in a photo of the 252 from behind)
  decal(canvas(1024, 400, (c, w, h) => { c.strokeStyle = '#c9c4ba'; c.lineWidth = 6; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 40); c.stroke(); c.beginPath(); c.arc(w * .86, h * .72, 22, 0, 7); c.stroke(); }, { transparent: true }), 4.1, 1.6, .2, TOP + .003, .35, 'top');

  // ---- two dials: pattern on the left, stitch length on the right
  const knurl = canvas(1024, 64, (c, w, h) => { c.fillStyle = '#ece8e0'; c.fillRect(0, 0, w, h); c.fillStyle = '#bdb8ae'; for (let i = 0; i < 40; i++) c.fillRect(i * w / 40, 0, 9, h); });
  const dial = (x, labels, id) => {
    const g = grp(x, DIAL_Y, D); add(cyl(.66, .32, 'z', 96), [knurl, M.shell, M.shell], 0, 0, .16, g, id); add(cyl(.55, .05, 'z', 64), M.shell, 0, 0, .34, g, id);
    decal(canvas(512, 512, (c, w) => { labels.forEach(([t, col, s], i) => { const a = i * STEP; text(c, t, w / 2 + 180 * sin(a), w / 2 - 180 * cos(a), s || 62, col || INK, 700); }); }, { transparent: true }), 1.14, 1.14, 0, 0, .37, 'front', g);
    add(cyl(.035, .02, 'z', 16), M.black, x, DIAL_Y + .75, D + .01).castShadow = false; touch(.66, 0, 0, .4, g, id); return g;
  };
  const patD = dial(-.9, PAT.map(p => p[0] === 'B' && p.length > 1 ? [p === 'B2' ? '2·4' : p[1], RED, p === 'B2' ? 50 : 62] : [p, INK]), 'pat');
  const lenD = dial(1.3, LENS.map(v => v === 'S' ? ['S', RED, 70] : v % 1 ? ['·', INK, 80] : [String(v), INK]), 'len');

  // ---- the right column: reverse button, the orange squares, the name
  const rev = grp(3.0, 2.7, D); add(box(.84, .46, .24, .09), M.shell, 0, 0, .06, rev, 'rev'); add(box(.62, .06, .02, .01), M.grey, 0, -.06, .19, rev); touch(.42, 0, 0, .2, rev, 'rev');
  add(box(.98, .6, .1, .12), M.grey, 3.0, 2.7, D - .03);
  decal(canvas(840, 880, (c) => { // seven twisted ribbons, each shaped like a 2: an orange curl on top, a yellow twist, an orange end below (as on the machine)
    const OR = '#e96c14', YE = '#efac18', band = (pts, w, col, cap) => { for (const [lw, st] of [[w + 9, '#fff3e6'], [w, col]]) { c.beginPath(); c.moveTo(...pts[0]); if (pts.length === 2) c.lineTo(...pts[1]); else for (let i = 1; i < pts.length - 1; i++) { const m = i < pts.length - 2 ? [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2] : pts[i + 1]; c.quadraticCurveTo(...pts[i], ...m); } c.lineWidth = lw; c.lineCap = 'butt'; c.strokeStyle = st; c.stroke(); if (cap) { c.beginPath(); c.arc(...cap, lw / 2, 0, 7); c.fillStyle = st; c.fill(); } } };
    for (const [x, y] of [[482, 177], [456, 372], [625, 426], [251, 506], [429, 577], [598, 630], [215, 702]]) {
      c.save(); c.translate(x, y); c.scale(.76, .76);
      band([[-35, -128], [36, -104], [52, -44], [14, 20], [-22, 84]], 70, YE);   // the yellow back of the ribbon, looping to the right
      band([[-104, -33], [-36, -118]], 58, OR, [-36, -118]);                     // orange top, rounded where it folds
      band([[-44, 106], [98, 42]], 68, OR);                                      // orange end below, cut square
      c.restore(); }
  }, { transparent: true }), 2.0, 2.1, 3.3, 4.5, D + .004);
  decal(canvas(900, 260, (c) => { text(c, 'MILLEPUNTI', 450, 82, 120, '#3a3b3f', 800); c.fillStyle = '#3a3b3f'; c.fillRect(70, 150, 520, 8); text(c, '254', 760, 190, 120, '#3a3b3f', 500); }, { transparent: true }), 1.75, .5, 3.0, .9, D + .004);

  // ---- the head: tension wheel and take-up lever in the slot, guides on top, light
  const wheelNum = canvas(1024, 128, (c, w, h) => { c.fillStyle = '#26272a'; c.fillRect(0, 0, w, h); c.fillStyle = '#45464b'; for (let i = 0; i < 60; i++) c.fillRect(i * w / 60, 0, 6, 24); for (let i = 0; i < 60; i++) c.fillRect(i * w / 60, h - 24, 6, 24); for (let n = 0; n < 10; n++) { c.save(); c.translate((n + .5) / 10 * w, h / 2); c.rotate(PI / 2); text(c, String(n), 0, 0, 46, n === 4 ? '#ffd2c8' : '#e8e6e0', 800); c.restore(); } }); // black and ribbed, as in the video
  const fz = (x, y) => D - G.taper(x, y) + .02; // the front of the head, where it narrows
  // the joint where the end cover of the head meets the body: over the top and down the back
  const seam = new THREE.MeshStandardMaterial({ color: '#cdc7bd', roughness: .6 });
  add(box(.018, .006, 2.9, .002), seam, G.SLOT[0] - .04, TOP + .002, -.1).castShadow = false; add(box(.018, 1.75, .006, .002), seam, G.SLOT[0] - .04, 6.35, -D - .002).castShadow = false;
  // a round cap in the middle of the left end, as in a photo of the 252
  add(cyl(.27, .05, 'x', 40), M.shell, -4.95 - .02, 6.05, -.12, root, 'head'); add(new THREE.TorusGeometry(.27, .012, 6, 40).rotateY(PI / 2), M.grey, -4.95 - .045, 6.05, -.12).castShadow = false;
  const tens = grp(TENS.x, TENS.y, TENS.z); add(cyl(TENS.r, .2, 'x', 96), [wheelNum, M.black, M.black], 0, 0, 0, tens, 'tens'); touch(.3, 0, 0, TENS.r, tens, 'tens');
  add(tube([[G.SLOT[0] - .03, TOP - .02, D - .5], [G.SLOT[0] - .03, TOP + .02, D - .2], [G.SLOT[0] - .03, TOP - .15, D + .02], [G.SLOT[0] - .03, 6.4, D + .02], [G.SLOT[0] - .03, G.TAPER.top + .05, D + .02], [G.SLOT[0] - .03, G.BEND + .1, fz(G.SLOT[0], G.BEND + .1)], [G.SLOT[0] + .02, G.BEND - .12, fz(G.SLOT[0], G.BEND - .12)], [G.FOOT.x - .3, G.FOOT.y + .12, fz(G.FOOT.x - .3, G.FOOT.y + .12)]], .045, 60), M.tan); // the tan edge of the slot
  const take = grp(-3.38, 6.9, D - .1); add(box(.14, .7, .16, .04), M.tan, 0, -.35, 0, take, 'thread'); add(box(.18, .14, .3, .04), M.tan, 0, 0, .08, take, 'thread'); add(new THREE.TorusGeometry(.05, .018, 8, 20), M.chrome, 0, 0, .25, take, 'thread'); touch(.25, 0, 0, .25, take, 'thread');
  add(tube([[-2.95, TOP, .15], [-2.95, TOP + .3, .15], [-2.62, TOP + .3, .15], [-2.62, TOP + .14, .15]], .03, 20), M.chrome, 0, 0, 0, root, 'thread');
  add(cyl(.15, .12, 'y', 28), M.black, -2.0, TOP + .06, .4, root, 'wind'); add(cyl(.17, .03, 'y', 28), M.chrome, -2.0, TOP + .135, .4, root, 'wind'); add(cyl(.05, .1, 'y', 12), M.black, -2.0, TOP + .2, .4);
  const lamp = add(box(.7, .04, .5, .02), new THREE.MeshStandardMaterial({ color: '#f5ead2', emissive: '#ffe2a6', emissiveIntensity: 0, roughness: .3 }), -3.3, HEAD - .02, .7), glow = new THREE.PointLight('#ffe2b0', 0, 5, 2); glow.position.set(-3.0, HEAD - .3, .8); root.add(glow);
  // presser foot lifter at the back of the head
  const lever = grp(-2.6, HEAD + .2, -D + .05); add(box(.16, .1, .7, .04), M.black, 0, 0, -.33, lever, 'foot'); add(box(.3, .08, .22, .04), M.black, 0, .01, -.7, lever, 'foot'); touch(.35, 0, 0, -.6, lever, 'foot');

  // ---- needle, foot, plate, feed teeth
  const nd = grp(NEEDLE.x, BED + .44, NEEDLE.z); add(cyl(.018, .42, 'y', 12), M.steel, 0, .25, 0, nd); add(cyl(.004, .08, 'y', 12, .018), M.steel, 0, .04, 0, nd); add(box(.2, .16, .2, .03), M.chrome, 0, .52, 0, nd); add(cyl(.05, .1, 'x', 16), M.black, .16, .53, 0, nd); add(cyl(.05, 2.3), M.chrome, 0, 1.7, 0, nd); add(box(.12, .06, .08, .02), M.chrome, -.02, .68, .08, nd);
  const ft = grp(NEEDLE.x, PLATE, NEEDLE.z), sole = new THREE.Shape(); sole.moveTo(-.5, 0); sole.lineTo(.36, 0); sole.quadraticCurveTo(.52, .02, .6, .16); sole.lineTo(.54, .2); sole.quadraticCurveTo(.44, .07, .3, .07); sole.lineTo(-.5, .07); sole.closePath();
  const toe = new THREE.ExtrudeGeometry(sole, { depth: .5, bevelEnabled: true, bevelSize: .01, bevelThickness: .01, bevelSegments: 2 }); toe.rotateY(-PI / 2); toe.translate(-.25, 0, 0);
  add(toe, M.chrome, 0, 0, 0, ft, 'foot'); add(box(.12, .07, .2, .02), M.steel, 0, .04, .12, ft); add(box(.2, .22, .2, .03), M.black, -.08, .2, -.18, ft, 'foot'); add(cyl(.045, 1.6), M.chrome, -.1, 1.1, -.2, ft); add(cyl(.03, .14, 'x', 12), M.chrome, -.24, .22, -.18, ft);
  const plate = canvas(800, 640, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#eef0f2'); g.addColorStop(1, '#c3c8cd'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    const X = x => (x + .8) / 1.6 * w, Z = z => (z + .62) / 1.25 * h, nx = X(0), nz = Z(.05); c.fillStyle = '#2f3236'; for (const d of [-.26, 0, .26]) c.fillRect(nx + d * w / 1.6 - 9, nz - 140, 18, 230); c.fillStyle = '#c7ccd0'; c.fillRect(nx - 70, nz - 22, 140, 44); c.fillStyle = '#15161a'; c.beginPath(); c.roundRect(nx - 52, nz - 10, 104, 20, 6); c.fill();
    c.fillStyle = '#5b6167'; for (let i = 0; i < 5; i++) { const x = X(.2 + i * .12); c.fillRect(x, Z(-.55), 3, Z(.55) - Z(-.55)); text(c, String(10 + i * 5), x, Z(.58), 26, '#5b6167', 600); } }, { metalness: .4, roughness: .38 });
  add(box(1.6, .03, 1.25, .02), M.steel, NEEDLE.x, BED + .012, NEEDLE.z - .05, root, 'cloth'); decal(plate, 1.58, 1.23, NEEDLE.x, BED + .029, NEEDLE.z - .05, 'top');
  const saw = new THREE.Shape(); saw.moveTo(-.34, -.1); for (let i = 0; i < 12; i++) { saw.lineTo(-.34 + i * .055, 0); saw.lineTo(-.34 + i * .055 + .05, .026); } saw.lineTo(.36, -.1); const sg = new THREE.ExtrudeGeometry(saw, { depth: .04, bevelEnabled: false }); sg.rotateY(-PI / 2);
  const feed = grp(0, BED, 0); for (const d of [-.26, 0, .26]) add(sg, M.steel, NEEDLE.x + d + .02, 0, NEEDLE.z - .1, feed);

  // ---- the bobbin: in a case, behind a cover on the front of the free arm
  const cover = grp(NEEDLE.x, BED - 1.28, .95); add(box(1.4, 1.14, .06, .04), M.shell, 0, .57, .02, cover, 'cover'); add(box(.34, .06, .07, .02), M.grey, 0, 1.06, .06, cover, 'cover'); touch(.45, 0, .57, .12, cover, 'cover');
  const bobbin = (parent, r = .22, h = .2) => { const g = grp(0, 0, 0, parent), fl = cyl(r, .02, 'z', 40); add(fl, M.clear, 0, 0, -h / 2, g); add(fl, M.clear, 0, 0, h / 2, g); add(cyl(.06, h, 'z', 20), M.clear, 0, 0, 0, g); const y = add(cyl(1, h - .03, 'z', 32), M.red, 0, 0, 0, g); y.scale.set(.18, .18, 1); return { g, yarn: y }; };
  const bcase = grp(NEEDLE.x, BED - .68, .62); add(cyl(.28, .3, 'z', 40), M.steel, 0, 0, 0, bcase, 'bobbin'); add(box(.12, .34, .08, .02), M.chrome, 0, .12, .17, bcase, 'bobbin'); const b1 = bobbin(bcase, .21, .18); b1.g.position.z = .06; b1.yarn.scale.set(.2, .2, 1); touch(.38, 0, 0, .25, bcase, 'bobbin');

  // ---- top: spool pin, bobbin winder and its stopper
  const spool = grp(2.75, TOP, -1.0); add(cyl(.035, 1.5, 'y', 14), M.chrome, 0, .75, 0, spool); add(cyl(.24, .07, 'y', 28), M.red, 0, .05, 0, spool); add(cyl(.2, .06, 'y', 28), M.red, 0, 1.24, 0, spool);
  const yarn = add(lathe([[.16, .08], [.2, .12], [.2, 1.18], [.16, 1.22]]), M.red, 0, 0, 0, spool, 'thread'); touch(.35, 0, .65, 0, spool, 'thread');
  add(box(.6, .05, .22, .04), M.black, 3.85, TOP + .02, -.35); add(cyl(.03, .45, 'y', 10), M.chrome, 4.1, TOP + .22, -1.15);
  const wind = grp(3.62, TOP, -.35), b2 = bobbin(wind, .2, .2); b2.g.rotation.x = PI / 2; b2.g.position.y = .22; add(cyl(.035, .5, 'y', 12), M.chrome, 0, .22, 0, wind, 'wind'); b2.g.children.forEach(m => { m.userData.id = 'wind'; pick.push(m); }); b2.yarn.scale.set(.07, .07, 1); touch(.35, 0, .25, 0, wind, 'wind');
  add(lathe([[0, 0], [.2, 0], [.22, .1], [.18, .22], [0, .24]], 40), M.shell, 4.4, TOP, -.35);

  // ---- right side: handwheel, panel, switch, socket, vents
  const wheel = grp(WHEEL.x - .26, WHEEL.y, WHEEL.z), disk = lathe([[0, .0], [.98, .0], [1.0, .06], [1.0, .38], [.9, .42], [.46, .42], [.42, .46], [0, .46]], 96); disk.rotateZ(-PI / 2); add(disk, M.shell, 0, 0, 0, wheel, 'wheel');
  add(new THREE.TorusGeometry(.44, .012, 6, 64).rotateY(PI / 2), M.grey, .43, 0, 0, wheel); add(cyl(.06, .02, 'x', 16), M.grey, .47, .62, 0, wheel); touch(.5, .4, .55, .5, wheel, 'wheel');
  add(cyl(.16, .05, 'x', 28), M.shell, 4.97, 3.68, -.14).castShadow = false;
  decal(canvas(800, 800, (c, w, h) => { const Y = y => (3.45 - y) / 3.4 * h, Z = z => (1.5 - z) / 3.3 * w; c.strokeStyle = '#d2cdc4'; c.lineWidth = 6; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 70); c.stroke();
    c.fillStyle = '#e6e2da'; c.beginPath(); c.roundRect(Z(-.5), Y(1.95), Z(-1.7) - Z(-.5), Y(.85) - Y(1.95), 18); c.fill();
    c.fillStyle = '#f4f3f0'; c.fillRect(Z(-.45), Y(2.75), Z(-1.72) - Z(-.45), Y(2.02) - Y(2.75)); c.strokeStyle = '#a9adb2'; c.lineWidth = 3; c.strokeRect(Z(-.45), Y(2.75), Z(-1.72) - Z(-.45), Y(2.02) - Y(2.75));
    const lx = (Z(-.45) + Z(-1.72)) / 2; text(c, 'MILLEPUNTI', lx, Y(2.62), 40, INK, 800); text(c, '254', lx, Y(2.42), 50, INK, 800); text(c, '230 V ~ 50 Hz   CE', lx, Y(2.22), 22, INK, 500); text(c, 'NECCHI  Pavia  Italy', lx, Y(2.1), 20, INK, 500);
    c.fillStyle = '#3b3c40'; for (let i = 0; i < 8; i++) c.fillRect(Z(1.0), Y(1.45 - i * .12), Z(.05) - Z(1.0), 11); }, { transparent: true }), 3.3, 3.4, 4.954, 1.75, -.15, 'right');
  const sw = grp(4.97, 1.42, -.8); add(box(.06, .42, .32, .04), M.black, 0, 0, 0, sw); const swr = grp(.03, 0, 0, sw); add(box(.06, .34, .24, .05), M.black, .02, 0, 0, swr, 'power'); add(box(.012, .08, .03, .004), new THREE.MeshBasicMaterial({ color: '#fff' }), .055, .09, 0, swr); touch(.3, .1, 0, 0, sw, 'power');
  add(box(.05, .32, .34, .03), M.rubber, 4.96, 1.42, -1.42);
  const plug = grp(0, 0, 0); { const x = 5.0, y = 1.42, z = -1.42; add(box(.42, .28, .3, .08), M.black, x + .2, y, z, plug, 'plug'); add(tube([[x + .4, y, z], [x + .9, y - .2, z - .1], [x + 1.3, .3, z - .3], [x + 1.5, .06, z - 1.2], [x + 1.6, .06, z - 3.4], [x + 1.6, -.3, z - 4.6]], .06, 60), M.black, 0, 0, 0, plug, 'plug'); touch(.35, x + .25, y, z, plug, 'plug'); }

  // ---- the foot control on the table, with its cable to the machine
  const pedal = grp(7.1, 0, 3.0); add(box(1.7, .36, 2.3, .2), M.dgrey, 0, .18, 0, pedal); const pt = grp(0, .5, -.95, pedal); add(box(1.5, .14, 2.0, .12), M.black, 0, .05, .95, pt, 'pedal'); for (let i = 0; i < 6; i++) add(box(1.2, .02, .06, .01), M.rubber, 0, .13, .35 + i * .26, pt); touch(.8, 0, .2, .9, pt, 'pedal');
  const cord = add(tube([[7.1, .2, 1.8], [7.0, .15, .4], [6.4, .1, -.6], [5.6, .5, -1.1], [5.1, 1.3, -1.25]], .045, 50), M.black);

  // ---- the cloth: it lies on the bed and hangs over the front and the back
  const CW = 3.3, CL = 5.6, path = a => { const s = Math.sign(a), b = Math.abs(a), e = D - .05, r = .28; if (b < e) return [a, 0, 0, 1]; const t = (b - e) / r; if (t < 1.5) return [s * (e + r * sin(t)), -r * (1 - cos(t)), s * sin(t), cos(t)]; const d = b - e - 1.5 * r; return [s * (e + r * sin(1.5) + d * cos(1.5)), -r * (1 - cos(1.5)) - d * sin(1.5), s * sin(1.5), cos(1.5)]; };
  const clothMat = canvas(528, 896, () => { }, { roughness: .92, side: THREE.DoubleSide }), layers = [];
  const wrap = (at, nu, nv, mat, parent) => { const pos = [], nor = [], uv = [], idx = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const s = at(i / nu, j / nv); pos.push(...s.p); nor.push(...s.n); uv.push(i / nu, 1 - j / nv); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; idx.push(a, c, b, b, c, d); } const g = from({ pos, nor, idx }); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); return add(g, mat, 0, 0, 0, parent); };
  const cloth = grp(NEEDLE.x + .45, PLATE + .02, 0); for (const k of [0, 1]) layers.push(wrap((u, v) => { const [z, y, nz, ny] = path(CL * (v - .5)); return { p: [CW * (u - .5), y, z], n: [0, ny, nz] }; }, 1, 70, clothMat, cloth)); layers.forEach(m => { m.userData.id = 'cloth'; pick.push(m); });

  // ---- thread: short straight pieces between points
  const string = mat => { const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 6), mat, 48); m.castShadow = false; m.frustumCulled = false; root.add(m); const q = new THREE.Quaternion(), up = V(0, 1, 0), mx = new THREE.Matrix4(); return { m, set(pts, r = .013) { m.count = Math.max(0, Math.min(48, pts.length - 1)); for (let i = 0; i < m.count; i++) { const d = pts[i + 1].clone().sub(pts[i]), l = d.length() || 1e-4; q.setFromUnitVectors(up, d.divideScalar(l)); m.setMatrixAt(i, mx.compose(pts[i].clone().lerp(pts[i + 1], .5), q, V(r, l, r))); } m.instanceMatrix.needsUpdate = true; } }; };
  const redT = string(M.red), sp = V(2.75, TOP + 1.27, -1.0), zs = D - .12, L = -3.38, R = -3.02, Zs = (x, y) => D - .12 - G.taper(x, y);
  // the way the top thread goes, guide by guide: how far it has got is 'done' (0 to 5)
  const topPath = (done, ny, nx, ty) => {
    if (done < 1) return [];
    const p = [sp, V(2.6, TOP + 1.33, -.88)]; if (done < 2) { p.push(V(2.95, TOP + .9, -.7), V(3.0, TOP + .5, -.6)); return p; }
    p.push(V(-2.62, TOP + .2, .15), V(-2.95, TOP + .26, .15), V(-2.98, TOP + .1, .5), V(R, TOP - .05, zs)); if (done < 3) { p.push(V(R + .1, TOP - .4, D + .25), V(R + .2, TOP - .8, D + .4)); return p; }
    p.push(V(R, 6.3, zs), V(R, G.BEND + .2, Zs(R, G.BEND + .2)), V((L + R) / 2, G.BEND + .02, Zs(L, G.BEND)), V(L, G.BEND + .2, Zs(L, G.BEND + .2)), V(L, 5.5, Zs(L, 5.5))); if (done < 4) { p.push(V(L - .05, 5.9, D + .2), V(L - .1, 6.2, D + .35)); return p; }
    p.push(V(L, ty - .2, zs), V(L + .04, ty, D + .15), V(L - .02, ty - .05, D + .3)); if (done < 5) { p.push(V(L - .1, ty - .4, D + .45), V(L - .15, ty - .8, D + .5)); return p; }
    p.push(V(L, ty - .3, zs), V(L + .03, G.BEND + .05, Zs(L, G.BEND + .05)), V(G.FOOT.x - .05, G.FOOT.y + .15, Zs(G.FOOT.x, G.FOOT.y + .15)), V(G.FOOT.x + .05, HEAD - .05, D - G.TAPER.cut - .12), V(nx - .03, ny + .8, NEEDLE.z + .12), V(nx, ny + .45, NEEDLE.z + .05), V(nx, ny + .1, NEEDLE.z + .02)); return p;
  };
  const windPath = x => [sp, V(2.55, TOP + 1.25, -.85), V(-1.85, TOP + .14, .3), V(-2.12, TOP + .12, .45), V(-1.9, TOP + .12, .58), V(x - .2, TOP + .3, -.25)];

  // ---- an arrow that shows "towards you" on the handwheel
  const arrow = grp(WHEEL.x + .4, WHEEL.y, WHEEL.z), AR = new THREE.MeshBasicMaterial({ color: '#c4161f' }), arc = []; for (let a = 100; a >= 14; a -= 4) arc.push(V(0, 1.42 * sin(rad(a)), 1.42 * cos(rad(a)))); const am = add(tube(arc, .05, 50), AR, 0, 0, 0, arrow); const tip = add(new THREE.ConeGeometry(.14, .34, 20), AR, 0, 1.42 * sin(rad(8)), 1.42 * cos(rad(8)), arrow); tip.rotation.x = PI - rad(8);[am, tip].forEach(m => { m.castShadow = m.receiveShadow = false; });

  return { root, pick, M, G, wood, cord, patD, lenD, rev, take, tens, lamp, glow, lever, nd, ft, feed, cover, bcase, b1, spool, yarn, wind, b2, wheel, sw, swr, plug, pedal, pt, ext, cloth, layers, clothMat, CW, CL, redT, topPath, windPath, arrow };
}
