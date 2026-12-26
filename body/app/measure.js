// The measurements both pages share. Everything is in centimetres.
// What someone types stays in their own browser: nothing is sent anywhere.
export const TOP = ['bust', 'waist', 'neck', 'shoulder', 'back', 'napeWaist', 'napeBust', 'armscye', 'shBust', 'points'], MORE = ['under', 'high', 'front', 'hip', 'waistHip'], KEYS = [...TOP, ...MORE];
export const RANGE = { bust: [70, 150], waist: [50, 140], neck: [28, 50], shoulder: [9, 17], back: [26, 48], napeWaist: [34, 50], napeBust: [18, 36], armscye: [15, 28], shBust: [20, 42], points: [13, 28], under: [58, 135], high: [68, 140], front: [25, 46], hip: [75, 160], waistHip: [14, 28] };
export const STEP = .5;

// A standard EU 38 until someone types their own. A missing number is estimated from the ones that are there.
export function fill(v) {
  const m = {}, has = k => Number.isFinite(v[k]), put = (k, e) => m[k] = has(k) ? v[k] : Math.round(e * 2) / 2;
  put('bust', has('high') ? v.high + 4 : has('under') ? v.under + 14 : 88); const d = m.bust - 88;
  put('waist', 72 + d * .95); put('neck', 35 + d * .15); put('shoulder', 12.5 + d * .03); put('back', 34 + d * .2);
  put('napeWaist', 41 + d * .04); put('armscye', 20 + d * .1); put('napeBust', Math.max(m.armscye + 5, m.napeWaist * .64 + d * .05)); put('shBust', 29 + d * .15); put('points', 18.5 + d * .1);
  put('under', m.bust - 14); put('high', m.bust - 4); put('front', m.back - 1.5); put('hip', m.waist * .5 + m.bust * .5 + 16.5); put('waistHip', 20);
  return m;
}
const KEY = 'sewing-measurements';
export const load = () => { try { return clean(JSON.parse(localStorage.getItem(KEY)) || {}); } catch { return {}; } };
// keeps only what differs from the numbers built into the page, if it has any
export const save = (all, base) => { const v = Object.fromEntries(Object.entries(all).filter(([k, x]) => base?.[k] !== x)); try { Object.keys(v).length ? localStorage.setItem(KEY, JSON.stringify(v)) : localStorage.removeItem(KEY); } catch { } };
export function clean(o) { const v = {}; for (const k of KEYS) { const x = typeof o[k] === 'number' ? o[k] : parseFloat(String(o[k] ?? '').replace(',', '.')), [a, b] = RANGE[k]; if (x >= a && x <= b) v[k] = Math.round(x * 10) / 10; } return v; }
// hands a file to the person. A page inside Claude sets window.SAVE, because it can't start a download itself
export async function give(name, blob) { if (window.SAVE) return window.SAVE(name, blob); const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 3e4); }
export const tongue = { get: () => { try { return localStorage.getItem('sewing-language'); } catch { return null; } }, set: L => { try { localStorage.setItem('sewing-language', L); } catch { } } };
export const fmt = (x, L) => (Math.round(x * 10) / 10).toLocaleString(L, { maximumFractionDigits: 1 });
