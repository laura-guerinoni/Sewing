// The measurements both pages share. Everything is in centimetres.
// What someone types stays in their own browser: nothing is sent anywhere.
export const TOP = ['bust', 'waist', 'neck', 'shoulder', 'back', 'napeWaist', 'napeBust', 'armscye', 'shBust', 'points'], MORE = ['under', 'high', 'front', 'hip', 'waistHip', 'across'];
export const LEGS = ['waistKnee', 'hipKnee', 'waistAnkle', 'hipAnkle', 'waistFloor', 'depth', 'inseam', 'frontRise', 'backRise', 'rise', 'thigh', 'knee', 'ankle'];
export const ARMS = ['armLength', 'shElbow', 'underarm', 'capHeight', 'bicep', 'elbow', 'forearm', 'wrist', 'hand', 'fist'];
export const KEYS = [...TOP, ...MORE, ...LEGS, ...ARMS];
export const RANGE = { bust: [70, 150], waist: [50, 140], neck: [28, 50], shoulder: [9, 17], back: [26, 48], napeWaist: [34, 50], napeBust: [18, 36], armscye: [15, 28], shBust: [20, 42], points: [13, 28], under: [58, 135], high: [68, 140], front: [25, 46], hip: [75, 160], waistHip: [14, 28],
  waistKnee: [40, 75], hipKnee: [22, 60], waistAnkle: [70, 125], waistFloor: [78, 135], hipAnkle: [50, 110], depth: [16, 42], inseam: [50, 100], frontRise: [20, 50], backRise: [25, 62], rise: [48, 110], thigh: [36, 90], knee: [26, 60], ankle: [22, 46],
  across: [28, 54], armLength: [44, 80], shElbow: [22, 46], underarm: [30, 62], capHeight: [8, 22], bicep: [18, 50], elbow: [18, 46], forearm: [16, 42], wrist: [12, 25], hand: [15, 28], fist: [16, 33] };

// A standard EU 38 until someone types their own. A missing number is estimated from the ones that are there.
const TAU = Math.PI * 2;
export function fill(v) {
  const m = {}, has = k => Number.isFinite(v[k]), put = (k, e) => m[k] = has(k) ? v[k] : Math.round(e * 2) / 2;
  put('bust', has('high') ? v.high + 4 : has('under') ? v.under + 14 : 88); const d = m.bust - 88;
  put('waist', 72 + d * .95); put('neck', 35 + d * .15); put('shoulder', has('across') ? Math.min(17, Math.max(9, ((v.across - 3.2) / 2 - m.neck / TAU * 1.1) / .94)) : 12.5 + d * .03); put('back', 34 + d * .2);
  put('napeWaist', 41 + d * .04); put('armscye', 20 + d * .1); put('napeBust', Math.max(m.armscye + 5, m.napeWaist * .64 + d * .05)); put('shBust', 29 + d * .15); put('points', 18.5 + d * .1);
  put('under', m.bust - 14); put('high', m.bust - 4); put('front', m.back - 1.5); put('hip', m.waist * .5 + m.bust * .5 + 16.5); put('waistHip', 20);
  // the legs, from the floor up. A standard EU 38 is about 168 cm tall
  put('waistFloor', has('waistAnkle') ? v.waistAnkle + 7 : has('hipAnkle') ? v.hipAnkle + m.waistHip + 7 : has('inseam') ? v.inseam + m.waistHip + 12.5 : 105);
  put('waistAnkle', has('hipAnkle') ? v.hipAnkle + m.waistHip : m.waistFloor - 7); put('hipAnkle', m.waistAnkle - m.waistHip);
  put('inseam', has('depth') ? m.waistAnkle - v.depth : m.waistAnkle - m.waistHip - 6.5); put('depth', m.waistAnkle - m.inseam);
  put('waistKnee', has('hipKnee') ? v.hipKnee + m.waistHip : m.waistAnkle * .57); put('hipKnee', m.waistKnee - m.waistHip);
  if (has('rise') && !has('frontRise') && !has('backRise')) put('frontRise', v.rise * .45); else put('frontRise', has('backRise') ? v.backRise * .81 : m.depth * 1.26);
  put('backRise', has('rise') ? v.rise - m.frontRise : m.frontRise * 1.24); put('rise', m.frontRise + m.backRise);
  put('thigh', m.hip * .58); put('knee', m.thigh * .68); put('ankle', m.knee * .85);
  // the arms
  put('bicep', 27 + d * .3); put('forearm', m.bicep * .92); put('elbow', m.bicep * 1.16); put('wrist', 15.5 + d * .05); put('hand', m.wrist * 1.2); put('fist', m.hand + 1.5);
  put('armLength', m.waistFloor * .57); put('shElbow', m.armLength * .53); put('capHeight', 14 + d * .05); put('underarm', m.armLength - m.capHeight - 3.5);
  put('across', 2 * (m.neck / TAU * 1.1 + m.shoulder * .94) + 3.2);
  return m;
}
const KEY = 'sewing-measurements';
export const load = () => { try { return clean(JSON.parse(localStorage.getItem(KEY)) || {}); } catch { return {}; } };
// keeps only what differs from the numbers built into the page, if it has any
export const save = (all, base) => { const v = Object.fromEntries(Object.entries(all).filter(([k, x]) => base?.[k] !== x)); try { Object.keys(v).length ? localStorage.setItem(KEY, JSON.stringify(v)) : localStorage.removeItem(KEY); } catch { } };
export function clean(o) { const v = {}; for (const k of KEYS) { const x = typeof o[k] === 'number' ? o[k] : parseFloat(String(o[k] ?? '').replace(',', '.')), [a, b] = RANGE[k]; if (x >= a && x <= b) v[k] = Math.round(x * 10) / 10; }
  // how deep the body is compared with how wide at waist, high hip and hips, and in cm the depth at the crotch and the length and widths of the foot (from a video, for example)
  const s = o.shape, q = {}; if (s && typeof s === 'object') for (const [k, [a, b]] of Object.entries(SHAPE)) { const x = +s[k]; if (x >= a && x <= b) q[k] = Math.round(x * 1000) / 1000; } 
  // the outline of the back seen from the side: pairs of [cm from the waist (up is positive, down negative), cm it stands out behind the waist]
  const bk = Array.isArray(s?.back) ? s.back.filter(x => Array.isArray(x) && x.length === 2 && x.every(Number.isFinite) && x[0] <= 45 && x[0] >= -60 && Math.abs(x[1]) <= 20).slice(0, 40).map(([y, g]) => [Math.round(y * 10) / 10, Math.round(g * 100) / 100]) : [];
  if (bk.length >= 3) q.back = bk;
  if (Object.keys(q).length) v.shape = q;
  // other analyses someone keeps with their numbers, as plain text
  // either one set of notes, or one for each language: { en: {...}, it: {...}, de: {...} }
  const pick = n => { const r = {}; if (n && typeof n === 'object') for (const [k, x] of Object.entries(n).slice(0, 12)) if (typeof x === 'string' && x.trim()) r[String(k).slice(0, 60)] = x.trim().slice(0, 200); return Object.keys(r).length ? r : null; };
  const n = o.types; if (n && typeof n === 'object') { const byL = Object.keys(n).length && Object.keys(n).every(k => LANGS.includes(k)), r = byL ? Object.fromEntries(Object.entries(n).map(([k, x]) => [k, pick(x)]).filter(([, x]) => x)) : pick(n); if (r && Object.keys(r).length) v.types = r; }
  // pages of the site that go with the notes, such as a presentation: a folder next to this one, with its title in each language
  const g = Array.isArray(o.talks) ? o.talks.filter(x => x && /^[a-z0-9-]+\/$/.test(x.path) && LANGS.some(l => typeof x[l] === 'string')).slice(0, 4).map(x => Object.fromEntries([['path', x.path], ...LANGS.filter(l => typeof x[l] === 'string').map(l => [l, x[l].slice(0, 80)])])) : []; if (g.length) v.talks = g;
  return v; }
const LANGS = ['en', 'it', 'de'];
export const SHAPE = { waist: [.5, 1], high: [.5, 1], hip: [.5, 1], seat: [14, 40], foot: [18, 32], footW: [6, 13], heelW: [4.5, 10], slope: [10, 35] }; // slope: how steeply the shoulder falls from the neck, in degrees
// hands a file to the person. A page inside Claude sets window.SAVE, because it can't start a download itself
export async function give(name, blob) { if (window.SAVE) return window.SAVE(name, blob); const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 3e4); }
export const tongue = { get: () => { try { return localStorage.getItem('sewing-language'); } catch { return null; } }, set: L => { try { localStorage.setItem('sewing-language', L); } catch { } } };
export const fmt = (x, L) => (Math.round(x * 10) / 10).toLocaleString(L, { maximumFractionDigits: 1 });
