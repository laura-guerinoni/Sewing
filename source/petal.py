"""The Petal top and the Bloom skirt in my size: the two PDFs of my pattern, the fabrics, where each piece goes, and every
sewing step, written for a beginner. Builds petal/ in one language: GUIDE_LANG=en|it|de python3 petal.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the piece sizes and the tables of where each piece goes
come from guidekit.py, which every pattern guide uses.

Both are designs by Dressmaking Amóre, who sells the patterns. Mine was drafted in my size from her video and her shop page.
petal/petal_site.json holds what the pictures need: the outfit, the pieces of the PDFs' sheets, the fabric layouts a program
found, and the garment numbers the text quotes. It holds no measurements. The pattern scripts and my measurements stay private:
when the pattern changes, the two PDFs in petal/ and that file are copied in again.

Unlike the other guides, these layouts are on fabric opened out in one layer (no 'folded' width): the two sides of the top
are not the same, and the skirt's first way has no fold either. So the layout pictures and their tables are made here
(open_svg, open_rows): they measure across from one selvedge, called A, and say which pieces lie printed side down."""
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, pth, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'petal', 'petal_site.json'))); NUM = D['nums']; B = NUM['buy']
URL = 'https://laura-guerinoni.github.io/Sewing/petal/'
PDF = ('petal-top-my-size.pdf', 'bloom-skirt-my-size.pdf')          # in petal/, made by the private pattern script
SHOP, VIDEO, SHORT = 'https://dressmakingamore.com/products/petalbloombundle', 'https://www.youtube.com/watch?v=4TicZxhzn0s', 'https://www.youtube.com/shorts/Xvr3BsD1Q-w'
VIDEO_ID = '4TicZxhzn0s'
LEVEL = 4                     # the top: strapless, close-fitting, seven curved panels, a lining, facings and an invisible zip
ELASTIC = 0.8                 # m of 2.5 cm elastic for the skirt, as the skirt's PDF says
INK, PAP, PAPD, ROSE, ROSE2, SKW, FAB, RED = G.INK, G.PAP, '#f7ebc4', '#f5e4e5', '#a8a2a0', G.WRONG, G.FAB, G.RED   # the light style (guidekit.py); PAPD: printed side down
LIN, WRONG = G.LINING, G.VLINE                                       # the lining; the wrong side, with its interfacing on it
EDGE, GREY, LAV, sew, fold, badge = G.EDGE, G.GREY, G.LAV, G.sew, G.fold, G.badge   # pale fills, thin lines, numbers in a thin ring
W = {'en': dict(front='Front', back='Back', panel='skirt: 8 panels', sel='selvedge', down='printed side down', fold='fold', len='from the waist', m='m', foldcut='fold: don’t cut', meet='the selvedges meet here',
                cap=('1. No fold: {L}', '2. On the fold: {F}'), selA='selvedge A', selB='selvedge B', long='long', buy='buy {x}', one='one layer', right='right side up', wrong=('wrong side', 'interfacing on it'),
                cut_end='cut end', flat='opened out, not folded', sheetC='sheet C', turned='turned over', waist='waist', hem='hem', FOLD='FOLD', lining='lining', paper='paper of {k}'),
     'it': dict(front='Davanti', back='Dietro', panel='gonna: 8 teli', sel='cimosa', down='stampa in giù', fold='piega', len='dalla vita', m='m', foldcut='piega: non tagliare', meet='qui si incontrano le cimose',
                cap=('1. Senza piega: {L}', '2. In piega: {F}'), selA='cimosa A', selB='cimosa B', long='di lunghezza', buy='compra {x}', one='uno strato', right='dritto in su', wrong=('rovescio', 'con la teletta'),
                cut_end='bordo tagliato', flat='aperta, non piegata', sheetC='foglio C', turned='girato', waist='vita', hem='orlo', FOLD='FOLD', lining='fodera', paper='carta del {k}'),
     'de': dict(front='Vorn', back='Hinten', panel='Rock: 8 Bahnen', sel='Webkante', down='Druck nach unten', fold='Bruch', len='ab der Taille', m='m', foldcut='Bruch: nicht schneiden', meet='hier treffen sich die Webkanten',
                cap=('1. Ohne Bruch: {L}', '2. Im Bruch: {F}'), selA='Webkante A', selB='Webkante B', long='lang', buy='kauf {x}', one='einlagig', right='rechte Seite oben', wrong=('linke Seite', 'mit Einlage'),
                cut_end='Schnittkante', flat='ausgebreitet, nicht gefaltet', sheetC='Bogen C', turned='umgedreht', waist='Taille', hem='Saum', FOLD='FOLD', lining='Futter', paper='Papier von {k}')}[L]
# the tables under the layouts on one layer: how each piece lies, measured from the cut end and from selvedge A
O = {'en': dict(cols=['Piece', 'How it lies', 'From the cut end', 'From selvedge A', 'Its size, across × along'], touch='at selvedge A', up='printed side up', down='printed side down', both='either side up',
                to='top towards the cut end', away='top away from the cut end', any='either way up', wto='waist towards the cut end', waway='waist away from the cut end', tilt='tilted'),
     'it': dict(cols=['Pezzo', 'Come sta', 'Dal bordo tagliato', 'Dalla cimosa A', 'Misura, largo × lungo'], touch='sulla cimosa A', up='stampa in su', down='stampa in giù', both='da un lato o dall’altro',
                to='sopra verso il bordo tagliato', away='sopra lontano dal bordo tagliato', any='in un verso o nell’altro', wto='vita verso il bordo tagliato', waway='vita lontano dal bordo tagliato', tilt='inclinato'),
     'de': dict(cols=['Teil', 'Wie es liegt', 'Von der Schnittkante', 'Von Webkante A', 'Größe, quer × längs'], touch='an Webkante A', up='Druck nach oben', down='Druck nach unten', both='beliebige Seite oben',
                to='oben zur Schnittkante', away='oben weg von der Schnittkante', any='beliebig herum', wto='Taille zur Schnittkante', waway='Taille weg von der Schnittkante', tilt='schräg')}[L]
mm = G.mm; cm = G.cm
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'

# ---------- the shapes, in cm
def centroid(Q):
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]): c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    return (cx / (3 * a), cy / (3 * a)) if abs(a) > 1e-9 else Q[0]

def _hit(a, b, c, d):
    "where segment ab crosses segment cd: (t along ab, the point) or None"
    r = (b[0] - a[0], b[1] - a[1]); s = (d[0] - c[0], d[1] - c[1]); den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-12: return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den; u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
    return (t, (a[0] + t * r[0], a[1] + t * r[1])) if 0 <= t <= 1 and 0 <= u <= 1 else None

def cut_by(Q, ln, keep_below):
    "the part of outline Q below (or above) the line ln, a polyline drawn across it"
    ln = [tuple(p) for i, p in enumerate(ln) if i == 0 or math.dist(p, ln[i - 1]) > 1e-6]
    ext = lambda p, q: (p[0] + (p[0] - q[0]) * 3 / math.dist(p, q), p[1] + (p[1] - q[1]) * 3 / math.dist(p, q))
    ln = [ext(ln[0], ln[1])] + ln[1:-1] + [ext(ln[-1], ln[-2])]               # 3 cm longer at both ends, so it surely crosses
    n = len(Q); hits = []
    for i in range(n):
        for j in range(len(ln) - 1):
            h = _hit(Q[i], Q[(i + 1) % n], ln[j], ln[j + 1])
            if h: hits.append((i, h[0], h[1], j))
    assert len(hits) == 2, hits
    (i1, _, p1, j1), (i2, _, p2, j2) = sorted(hits)
    s1 = [p1] + [Q[k] for k in range(i1 + 1, i2 + 1)] + [p2]; s2 = [p2] + [Q[k % n] for k in range(i2 + 1, i1 + n + 1)] + [p1]
    mid = lambda S: sum(p[1] for p in S) / len(S)
    S = s1 if (mid(s1) > mid(s2)) == keep_below else s2
    ja, jb = (j1, j2) if S[0] == p1 else (j2, j1); lo, hi = sorted((ja, jb)); inner = ln[lo + 1:hi + 1]
    return S + (inner[::-1] if jb > ja else inner)

def lining_shape(g):
    "a lining piece: its outside piece between the two dotted red lines, where the facings take over"
    top, bot = sorted(g['lines'], key=lambda l: sum(p[1] for p in l) / len(l))
    return cut_by(cut_by([tuple(p) for p in g['cut']], top, True), bot, False)

HALF = [tuple(q) for e in D['skirt']['cut'][1:] for q in e]                         # half a skirt panel, its FOLD edge at x = 0
WHOLE = HALF + [(-x, y) for x, y in HALF[::-1]]                                      # the whole panel, traced twice
SHAPES = {str(g['k']): [tuple(q) for q in g['cut']] for g in D['A'] + D['B']} | {str(g['k'] + 12): lining_shape(g) for g in D['A']}

def ring(Q, n):
    "n points evenly round the outline"
    E = list(zip(Q, Q[1:] + Q[:1])); Ls = [math.dist(a, b) for a, b in E]; tot = sum(Ls); out = []; i = acc = 0
    for j in range(n):
        d = tot * j / n
        while i < len(E) - 1 and acc + Ls[i] < d: acc += Ls[i]; i += 1
        (a, b), l = E[i], Ls[i] or 1; t = (d - acc) / l; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out

def lie(placed, shape, mirror):
    """which way up a piece lies on the fabric, compared with its paper piece: (flip, tilted). flip is True when the top of the
    paper points away from the cut end, None when the piece looks the same both ways. Any turn counts: the facings lie a little
    tilted, their grain along the selvedge (guidekit's orient() only tries the four square turns, so here it can't tell)."""
    def centred(Q, n): R = ring(Q, n); cx, cy = sum(p[0] for p in R) / n, sum(p[1] for p in R) / n; return [(x - cx, y - cy) for x, y in R]
    A = centred(placed, 40); Bs = centred(shape, 120); sg = -1 if mirror else 1
    def score(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); T = [(sg * x * c - y * s, sg * x * s + y * c) for x, y in Bs]
        return sum(min((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for b in T) ** .5 for a in A) / len(A)
    size = max(max(p[0] for p in A) - min(p[0] for p in A), max(p[1] for p in A) - min(p[1] for p in A))
    sc = {0: score(0), 180: score(180)}
    if min(sc.values()) > .02 * size:                                                  # not square: try turning it
        for d in list(range(-40, 41, 4)) + list(range(140, 221, 4)): sc.setdefault(d, score(d))
        d0 = min(sc, key=sc.get)
        for d in range(d0 - 3, d0 + 4): sc.setdefault(d, score(d))
    upw = min(v for d, v in sc.items() if math.cos(math.radians(d)) > 0); dn = min(v for d, v in sc.items() if math.cos(math.radians(d)) < 0)
    best = min(sc, key=sc.get)
    return (None if abs(upw - dn) < .01 * size else dn < upw), abs(math.sin(math.radians(best))) > .05

def ready(key):
    """a layout of the JSON made ready for the pictures and the tables: numbers, which way up, boxes, grain arrows.
    guidekit's prepare() says which way up each piece lies. Where it can't tell (None) and the piece has a clear top, as the
    facings that lie tilted do, lie() says it; lie() also says which pieces lie tilted, for the table."""
    lt = D['layouts'][key]; sk = key.startswith('skirt'); shapes = {'1': WHOLE} if sk else SHAPES
    out = G.prepare(dict(lt, pieces=[dict(p_, k='1' if p_['k'] == 'S' else p_['k']) for p_ in lt['pieces']]), shapes, ())
    for p_ in out['pieces']:
        flip, p_['tilt'] = lie([tuple(q) for q in p_['cut']], shapes[p_['k']], p_['mirror'])
        if p_['flip'] is None: p_['flip'] = flip
    return dict(out, both=('1', '9') if sk else ('9',))

def fold_layout():
    "the skirt's second way: the FOLD edge of sheet C on one of the two folds, four panels one after the other"
    py0 = min(q[1] for q in HALF); PL = max(q[1] for q in HALF) - py0
    pcs = [dict(k='1', cut=[(q[0], i * PL + q[1] - py0) for q in HALF]) for i in range(NUM['n'] // 2)]           # as on the sheet: waist towards the cut end
    return G.prepare(dict(width=140, folded=35, length=NUM['foldlen'], pieces=pcs), {'1': HALF}, ('1',))

# ---------- pictures, in cm
def outfit_svg(label, cls='pic'):
    "the top over the skirt, front and back, with the numbers of the top's panels"
    V = D['views']; o = []
    for l in V['lines']:
        top = l['part'] == 'top'
        if l['close']: o.append(poly(l['p'], ROSE if top else SKW, EDGE, .35))
        elif top: o.append(line(l['p'], EDGE if len(l['p']) == 2 else ROSE2, .4 if len(l['p']) == 2 else .25))   # two points: the zip
        else: o.append(line(l['p'], '#cfcac7', .2))
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.2, INK, 600))
        elif t['t'].isdigit(): o.append(badge(t['x'], t['y'] - .9, t['t'], 2.1))
        else: o.append(txt(t['x'], t['y'], W['panel'], 2.6, GREY, 400))
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 6.5
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def pieces_svg(label):
    "sheet A (the top, 1 to 7) above sheet B (the facings, 8 to 12), as the PDFs lay them"
    o = []; dy = max(q[1] for g in D['A'] for q in g['cut']) + 7; wmax = 0
    for sheet, oy, fill in ((D['A'], 0, PAP), (D['B'], dy, G.FACE)):
        for g in sheet:
            T = lambda q: (q[0], q[1] + oy); o.append(poly([T(q) for q in g['cut']], fill, EDGE, G.CUT_W))
            for c in g['lines']: o.append(line([T(q) for q in c], RED, .3, '1.2 .9'))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.4))
            wmax = max(wmax, max(q[0] for q in g['cut']))
    h = dy + max(q[1] for g in D['B'] for q in g['cut'])
    return svg(f'-1 -1 {wmax + 2:.1f} {h + 2:.1f}', ''.join(o), label)

def lining_svg(label):
    "sheet A again: each paper piece faint, and the part between its dotted lines that is the lining, 13 to 19"
    o = []
    for g in D['A']:
        o.append(poly([tuple(q) for q in g['cut']], PAP, G.LEAD, .25))
        Ql = SHAPES[str(g['k'] + 12)]; o.append(poly(Ql, LIN, EDGE, G.CUT_W))
        for c in g['lines']: o.append(line(c, RED, .3, '1.2 .9'))
        cx = (min(q[0] for q in Ql) + max(q[0] for q in Ql)) / 2; cy = (min(q[1] for q in Ql) + max(q[1] for q in Ql)) / 2
        o.append(badge(cx, cy, g['k'] + 12, 3.4)); o.append(txt(cx, min(q[1] for q in g['cut']) - 2.2, W['paper'].format(k=g['k']), 2.4, GREY, 400))
    w = max(q[0] for g in D['A'] for q in g['cut']); h = max(q[1] for g in D['A'] for q in g['cut'])
    return svg(f'-1 -6 {w + 2:.1f} {h + 7:.1f}', ''.join(o), label)

def half_svg(label):
    "the half panel as sheet C prints it: its FOLD edge, the grain, the waist at the top"
    S = D['skirt']; m, t = 8, 9; T = lambda q: (q[0] + m, q[1] + t)
    o = [poly([T(q) for q in HALF], PAP, 'none', 0), line([T(q) for q in HALF], EDGE, G.CUT_W)]   # the cut edge, but not along the FOLD edge
    for e in S['fin'][1:]: o.append(sew([T(q) for q in e]))
    f0, f1 = T(S['cut'][0][0]), T(S['cut'][0][-1]); o.append(fold([f0, f1]))
    wy, hy = min(q[1] for q in HALF), max(q[1] for q in HALF); hx = max(q[0] for q in HALF)
    o.append(txt(m - 2.6, t + (wy + hy) / 2, W['FOLD'], 3.6, RED, 600, 'middle', -90))
    o.append(C.arrow((m + hx * .45, t + wy + 18), (m + hx * .45, t + hy - 18), .25, 1.4, GREY))
    o.append(txt(m + 6, t + wy - 3, W['waist'], 3.6, INK, 600, 'start') + txt(m + hx / 2, t + hy + 4.2, W['hem'], 3.6, INK, 600))
    o.append(badge(m + hx * .24, t + (wy + hy) * .45, '1', 4))                 # between the FOLD and the grain arrow, clear of the edge
    return svg(f'0 0 {hx + m + 4:.1f} {t + hy + 8:.1f}', ''.join(o), label)

def panel_svg(label, traced=False):
    "one whole skirt panel: the half of sheet C and its mirror, with its widths and length; traced: the mirror still to draw"
    S = D['skirt']; ring_ = [q for e in S['cut'] for q in e[:-1]]; mir = lambda q: (-q[0], q[1]); m, t = 33, 9
    T = lambda q: (q[0] + m, q[1] + t); Tm = lambda q: T(mir(q))
    o = [poly([T(q) for q in ring_], PAP, 'none', 0), poly([Tm(q) for q in ring_], G.WRONG if traced else PAP, 'none', 0), line([T(q) for q in HALF], EDGE, G.CUT_W)]
    o.append(line([Tm(q) for q in HALF], EDGE, .35, '1.6 1.1') if traced else line([Tm(q) for q in HALF], EDGE, G.CUT_W))   # traced: the half still to draw
    for e in S['fin'][1:]: o += [sew([T(q) for q in e]), sew([Tm(q) for q in e])]
    f0, f1 = T(S['cut'][0][0]), T(S['cut'][0][-1]); o.append(fold([f0, f1]))
    wy, hy = min(q[1] for q in ring_), max(q[1] for q in ring_)
    o.append(txt(m, t + wy - 3, cm(NUM['sk_top']), 4.2, RED, 600))
    o.append(txt(m, t + hy + 4.5, cm(NUM['sk_hem']), 4.2, RED, 600))
    yw, yh = S['fin'][3][0][1], S['fin'][1][0][1]; x = m + 6
    o.append(C.arrow((x, t + yw + .3), (x, t + yh - .3), .25, 1.4, RED)); o.append(txt(x + 2.2, t + (yw + yh) / 2, f'{cm(NUM["sk_len"])} {W["len"]}', 4.2, RED, 600, 'middle', -90))
    o.append(txt(m - 2, t + (yw + yh) * .72, W['fold'], 3.6, RED, 600, 'middle', -90))
    if traced: o.append(txt(m + 18, t + hy * .86, W['sheetC'], 3.4, INK, 600) + txt(m - 17, t + hy * .86, W['turned'], 3.4, GREY, 400))
    o.append(badge(m + 15.5, t + (wy + hy) * .62, '1', 4))                     # lower, where the panel is wider: clear of the length
    return svg(f'0 0 {2 * m:.1f} {t + hy + 9:.1f}', ''.join(o), label)

def layout_svg(key, label, by_side=True):
    """fabric opened out in one layer, its length along the picture: the pieces as the program laid them.
    Drawn small (two_ways), so its thin lines are a little wider than the big layouts' to look the same"""
    lt = D['layouts'][key]; Fw, Ln = lt['width'], lt['length']; m, top = 4, 10; T = lambda q: (q[1] + m, q[0] + top)
    o = [f'<rect x="{m}" y="{top}" width="{Ln:.1f}" height="{Fw}" fill="{LAV}" stroke="{GREY}" stroke-width=".6"/>',
         txt(m + 1, top - 3.4, W['sel'], 4.2, GREY, 600, 'start'), txt(m + 1, top + Fw + 3.6, W['sel'], 4.2, GREY, 600, 'start')]
    for k in range(1, int(Ln // 50) + 1):
        x = m + k * 50; o.append(line([(x, top + Fw), (x, top + Fw + 1.4)], GREY, .5)); o.append(txt(x, top + Fw + 3.6, f'{fmt(k / 2, 1 if k % 2 else 0)} {W["m"]}', 4.2, GREY, 600))
    downs = False
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; d = by_side and p_['mirror']; downs |= d
        o.append(poly(Q, PAPD if d else PAP, EDGE, .7))
        c = centroid(Q); o.append(badge(c[0], c[1], '1' if p_['k'] == 'S' else p_['k'], 6))
    o.append(line([(m + Ln, top - 4), (m + Ln, top + Fw + 4)], GREY, .6, '1.5 1') + txt(m + Ln + 1.5, top + Fw / 2, f'{fmt(Ln / 100, 2)} {W["m"]}', 5, INK, 600, 'start'))
    h = top + Fw + 8
    if downs: o.append(f'<rect x="{m + Ln - 52}" y="{h - 2.6}" width="5" height="3.6" fill="{PAPD}" stroke="{EDGE}" stroke-width=".5"/>' + txt(m + Ln - 45.5, h - .8, W['down'], 4.2, INK, 600, 'start')); h += 4
    return svg(f'0 0 {Ln + m + 24:.1f} {h:.1f}', ''.join(o), label, 'lay')

def fold_svg(label):
    "the skirt cut on the fold: the fabric folded so the selvedges meet in the middle, half panels along both folds"
    ring_ = HALF; py0 = min(q[1] for q in ring_); PL = max(q[1] for q in ring_) - py0
    Hh, Ln, m, top = 70, NUM['foldlen'], 4, 10; c0 = centroid(ring_)
    o = [f'<rect x="{m}" y="{top}" width="{Ln:.1f}" height="{Hh}" fill="{LAV}" stroke="{GREY}" stroke-width=".3"/>', line([(m, top + Hh / 2), (m + Ln, top + Hh / 2)], GREY, .3)]
    for row in (0, 1):
        for i in range(NUM['n'] // 2):
            T = lambda q, i=i, row=row: (m + i * PL + q[1] - py0, top + (q[0] if row == 0 else Hh - q[0]))
            o.append(poly([T(q) for q in ring_], PAP, EDGE, .35)); c = T(c0); o.append(badge(c[0], c[1], '1', 5))
    for yy in (top, top + Hh): o.append(line([(m, yy), (m + Ln, yy)], RED, .5, G.FOLD_D))
    o += [txt(m + 1, top - 3.4, W['foldcut'], 4.2, RED, 600, 'start'), txt(m + 1, top + Hh + 3.6, W['foldcut'], 4.2, RED, 600, 'start'),
          txt(m + Ln - 2, top + Hh / 2 - 2.2, W['meet'], 3.6, GREY, 400, 'end'),
          line([(m + Ln, top - 4), (m + Ln, top + Hh + 4)], GREY, .3, '1.5 1'), txt(m + Ln + 1.5, top + Hh / 2, f'{fmt(Ln / 100, 2)} {W["m"]}', 5, INK, 600, 'start')]
    return svg(f'0 0 {Ln + m + 24:.1f} {top + Hh + 8:.1f}', ''.join(o), label, 'lay')

def two_ways(label, l, f):
    "the skirt laid out without a fold and on the fold, one above the other"
    c1, c2 = (c.format(L=l, F=f) for c in W['cap'])
    return f'<figure class="way"><figcaption>{c1}</figcaption>{layout_svg("skirt140", f"{label}: {c1}", False)}</figure><figure class="way"><figcaption>{c2}</figcaption>{fold_svg(f"{label}: {c2}")}</figure>'

def flat_svg(label):
    "the fabric opened out in one layer, right side up, a corner turned back to show the wrong side with its interfacing"
    w, h, x0, y0 = 110, 62, 12, 10; X, Y = x0 + w, y0 + h; k = 36
    o = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{FAB}"/>', line([(x0, y0), (X, y0)], GREY, .3), line([(x0, Y), (X - k, Y)], GREY, .3), line([(x0, y0), (x0, Y)], EDGE, G.CUT_W),
         poly([(X - k, Y), (X, Y), (X, Y - k)], '#fffdf9', '#fffdf9', .1), poly([(X - k, Y), (X, Y - k), (X - k, Y - k)], WRONG, EDGE, .3),
         txt(x0 + 1, y0 - 3.4, W['sel'], 4, GREY, 600, 'start'), txt(x0 + 1, Y + 3.8, W['sel'], 4, GREY, 600, 'start'),
         txt(x0 - 3.4, y0 + h / 2, W['cut_end'], 4, GREY, 600, 'middle', -90), txt(x0 + (w - k) / 2, y0 + h / 2 - 3, W['right'], 5.2, INK, 600),
         txt(x0 + (w - k) / 2, y0 + h / 2 + 3.6, W['flat'], 3.8, GREY, 400), txt(X - k + 1.6, Y - k + 3.4, W['wrong'][0], 3.2, INK, 600, 'start'), txt(X - k + 1.6, Y - k + 7.2, W['wrong'][1], 2.8, GREY, 400, 'start')]   # near the flap's top, where it is widest
    return svg(f'0 0 {w + x0 + 6} {h + y0 + 9}', ''.join(o), label)

def open_svg(lt, label, words, down=True):
    """fabric opened out in one layer, seen from above, right side up, every piece numbered and the printed-side-down ones
    yellow. down: the cut end at the top, selvedge A left (for short layouts); else the cut end left, selvedge A at the bottom.
    A ruler in cm from the cut end runs along selvedge A, as the tables measure along it and across from it."""
    Fw, Ln = lt['width'], lt['length']; s = 1.3 if down else 2.3; r = 3.4 * s; o = []; step = 10 if Ln <= 120 else 50
    if down: m, y0 = 17 * s, 14 * s; T = lambda q: (q[0] + m, q[1] + y0); A0, A1, B0, B1 = (m, y0), (m, y0 + Ln), (m + Fw, y0), (m + Fw, y0 + Ln)
    else: m, y0 = 9 * s, 9 * s; T = lambda q: (q[1] + m, Fw - q[0] + y0); A0, A1, B0, B1 = (m, y0 + Fw), (m + Ln, y0 + Fw), (m, y0), (m + Ln, y0)
    X0, Y0 = T((Fw, 0)); X1, Y1 = T((0, Ln)); lw = .19 * s                     # lw: the thin grey lines, as guidekit's lay_svg draws them
    o.append(f'<rect x="{min(X0, X1):.2f}" y="{min(Y0, Y1):.2f}" width="{abs(X1 - X0):.2f}" height="{abs(Y1 - Y0):.2f}" fill="{LAV}" stroke="{GREY}" stroke-width="{lw:.2f}"/>')
    o.append(line([A0, A1], RED, .25 * s) + line([T((0, 0)), T((Fw, 0))], EDGE, .38 * s))
    for c in range(0, int(Ln) + 1, 10):
        big = c % step == 0; a = T((0, c))
        if down:
            o.append(line([a, (a[0] - (2.4 if big else 1.4) * s, a[1])], GREY, lw))
            if big: o.append(txt(a[0] - 3 * s, a[1], str(c), 2.9 * s, GREY, 600, 'end'))
        else:
            o.append(line([a, (a[0], a[1] + (2.4 if big else 1.4) * s)], GREY, lw))
            if big: o.append(txt(a[0], a[1] + 4.4 * s, str(c), 2.9 * s, GREY, 600))
    ends = lambda P, d: ''.join(line([(x - d[0], y - d[1]), (x + d[0], y + d[1])], GREY, lw) for x, y in P)   # the short ends of a measurement
    if down:
        o.append(txt(m - 13.5 * s, y0 + Ln / 2, W['selA'], 3.4 * s, RED, 600, 'middle', -90) + txt(m + Fw + 3.4 * s, y0 + Ln / 2, W['selB'], 3.2 * s, GREY, 600, 'middle', 90))
        o.append(txt(m + Fw / 2, y0 - 3.4 * s, W['cut_end'], 3.4 * s, GREY, 600) + txt(1, y0 - 8.6 * s, G.K['ruler'], 2.4 * s, GREY, 400, 'start'))
        yb = y0 + Ln + 4 * s; o.append(C.arrow((m, yb), (m + Fw, yb), lw, 1.25 * s, GREY) + ends([(m, yb), (m + Fw, yb)], (0, 1.7 * s)))
        o.append(txt(m + Fw / 2, yb + 4 * s, f'{fmt(Fw, 0)} cm, {W["one"]}', 3.6 * s, INK, 600) + txt(m + Fw / 2, yb + 8.4 * s, f'{fmt(Ln / 100, 2)} m {W["long"]}: {words["buy"]}', 3.2 * s, GREY, 400))
        yl = yb + 12.6 * s; vb = (m + Fw + 7 * s, yl + 4 * s)
    else:
        o.append(txt(m, y0 - 3.4 * s, W['selB'], 3.2 * s, GREY, 600, 'start') + txt(m - 3 * s, y0 + Fw / 2, W['cut_end'], 3.2 * s, GREY, 600, 'middle', -90))
        yA = y0 + Fw + 9.4 * s; o.append(txt(m, yA, W['selA'], 3.4 * s, RED, 600, 'start') + txt(m + Ln, yA, G.K['ruler'], 2.6 * s, GREY, 400, 'end'))
        yb = yA + 5 * s; o.append(C.arrow((m, yb), (m + Ln, yb), lw, 1.25 * s, GREY) + ends([(m, yb), (m + Ln, yb)], (0, 1.7 * s)))
        o.append(txt(m + Ln / 2, yb + 4 * s, f'{fmt(Ln / 100, 2)} m {W["long"]}: {words["buy"]}', 3.6 * s, INK, 600))
        xr = m + Ln + 4 * s; o.append(C.arrow((xr, y0), (xr, y0 + Fw), lw, 1.25 * s, GREY) + ends([(xr, y0), (xr, y0 + Fw)], (1.7 * s, 0)))
        o.append(txt(xr + 2.4 * s, y0 + Fw / 2 - 2.6 * s, f'{fmt(Fw, 0)} cm', 3.6 * s, INK, 600, 'start') + txt(xr + 2.4 * s, y0 + Fw / 2 + 2 * s, W['one'], 3 * s, GREY, 400, 'start'))
        yl = yb + 8.4 * s; vb = (xr + 2.4 * s + max(len(f'{fmt(Fw, 0)} cm') * 3.6, len(W['one']) * 3) * s * .58 + 2, yl + 4 * s)
    downs = False
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; d = p_['mirror'] and p_['k'] not in lt.get('both', ()); downs |= bool(d)
        o.append(poly(Q, PAPD if d else PAP, EDGE, .23 * s))
        o.append(C.arrow(T(p_['grain'][0]), T(p_['grain'][1]), .17 * s, .92 * s, GREY))
        c = T(p_['c']); o.append(badge(c[0], c[1], p_['k'], r))
    if downs: o.append(f'<rect x="{m:.2f}" y="{yl - 1.6 * s:.2f}" width="{4 * s:.2f}" height="{3 * s:.2f}" fill="{PAPD}" stroke="{EDGE}" stroke-width="{.23 * s:.2f}"/>' + txt(m + 5.4 * s, yl, W['down'], 3 * s, INK, 600, 'start'))
    return svg(f'0 0 {vb[0]:.1f} {vb[1]:.1f}', ''.join(o), label, 'lay')

# ---------- where each piece goes: the tables
def open_rows(lt, top=True):
    "each piece on one layer: how it lies, how far its nearest edges are from the cut end and from selvedge A, its size"
    rows = []
    for p_ in sorted(lt['pieces'], key=lambda q: (q['box'][1], q['box'][0])):
        x0, y0, w, h = p_['box']; k = p_['k']; fl = p_['flip']
        side = O['both'] if k in lt['both'] else O['down'] if p_['mirror'] else O['up']
        way = O['any'] if fl is None else (O['away'] if top else O['waway']) if fl else (O['to'] if top else O['wto'])
        rows.append((k, f'{side}, {way}' + (f', {O["tilt"]}' if p_.get('tilt') else ''), cm(y0), O['touch'] if x0 < .3 else cm(x0), f'{fmt(w, 1)} × {cm(h)}'))
    return rows

def where_html(sid, t, pic, rows, cols, full=False):
    "a layout, its words, and under them where each piece goes; full: the picture across the whole page, for long layouts"
    tb = ('<table class="where"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr></thead><tbody>' +
          ''.join(f'<tr{ds(f"{r[0]}: {r[1]}. {cols[2]}: {r[2]}. {cols[3]}: {r[3]}. {r[4]}.")}><td><span class="pn">{r[0]}</span></td>' +
                  ''.join(f'<td data-l="{cols[i]}">{v}</td>' for i, v in enumerate(r[1:], 1)) + '</tr>' for r in rows) + '</tbody></table>')
    ul = '<ul>' + ''.join(f'<li{ds(x)}>{x}</li>' for x in t['lines']) + '</ul>'
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    if full: return (f'<section id="{sid}" class="wide lays where full"><h2{ds(t["h"])}>{t["h"]}</h2><div class="lay-wrap">{pic}</div>'
                     f'<div class="txt">{ul}{tip}</div><div class="tab small many">{tb}</div></section>\n')
    return (f'<section id="{sid}" class="wide lays where"><h2{ds(t["h"])}>{t["h"]}</h2>'
            f'<div class="wtop"><div class="lay-wrap">{pic}</div><div class="txt">{ul}{tip}</div></div><div class="tab small many">{tb}</div></section>\n')

def where(sid, key, t, buy, down=True, **k):
    lt = ready(key); pic = open_svg(lt, t['h'], dict(buy=W['buy'].format(x=mm(buy))), down)
    return where_html(sid, fill(t, **k), pic, open_rows(lt, not key.startswith('skirt')), O['cols'], not down)

def fabric_slide(sid, t, rows, amounts, extra):
    "guidekit's fabric page, with a line in the table for each fabric: the top's, its lining, the skirt's both ways"
    dl = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in rows)
    c = G.K['fab_cols']; tb = '<table class="amt"><thead><tr>' + ''.join(f'<th>{x}</th>' for x in c) + '</tr></thead><tbody>'
    tb += ''.join(f'<tr{ds(f"{n}: {mm(a)}, {mm(b)}.")}><td>{n}</td><td data-l="{c[1]}">{mm(a)}</td><td data-l="{c[2]}">{mm(b)}</td></tr>' for n, a, b in amounts) + '</tbody></table>'
    also = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in extra)
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return (f'<section id="{sid}" class="wide fab"><h2{ds(t["h"])}>{t["h"]}</h2><p class="lead2"{ds(t["lead"])}>{t["lead"]}</p>'
            f'<div class="kvs">{dl}</div><div class="tab">{tb}</div><div class="kvs">{also}</div>{tip}</section>\n')

# ---------- the words
IDS = ['start', 'fabric', 'credit', 'pdfs', 'look', 'pieces', 'lpieces', 'words', 'words2', 'tools', 'print', 'fit', 'inter', 'open', 'cut140', 'cut150', 'lining', 'mark',
       'sew1', 'sew2', 'sew3', 'sew4', 'sew5', 'sew6', 'sew7', 'sew8', 'sew9', 'sew10', 'sew11', 'sew12', 'sew13', 'sew14', 'sew15', 'sew16', 'sew17',
       'skirt', 'skpieces', 'cutskirt', 'sktrace', 'sk140', 'sk150', 'skfold', 'skcut', 'sk1', 'sk2', 'sk3', 'sk4', 'sk5', 'sk6']
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Petal top and Bloom skirt in my size', desc='My own pattern for a strapless top with a slanted, flared hem and a long skirt of eight panels, drafted from Dressmaking Amóre’s video: the two PDFs, the fabrics, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Petal top and Bloom skirt', lead='A strapless top that flares over the hips, its hem slanting from right to left, over a long, soft skirt of eight panels. My pattern in my size, every step explained.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='A close fit with no straps, curved seams, a lining and an invisible zip. The skirt alone is level 2 of 5, easy: straight seams and elastic.', who='Dressmaking Amóre on YouTube'),
  fabric=dict(h='The fabrics', lead='Three fabrics: a firm one for the outside of the top, a thin lining inside it, and a light one for the skirt.',
              rows=[('Top', 'A firm woven fabric that doesn’t stretch: cotton sateen, brocade or linen. It has to hold the shape of the top.'),
                    ('Weight', 'Medium: about 150 to 250 g per square metre. The interfacing ironed onto its back makes it firmer.'),
                    ('Avoid', 'Stretchy knits like jersey: a strapless top would slide down. Thin, slippery fabric like chiffon or satin, and thick fabric like coating: seven seams and the facings get bulky.'),
                    ('Test it', 'Pull it across and along: it should not stretch. Squeeze a corner and let go: it should spring back with few creases.'),
                    ('Lining', 'A thin, smooth woven fabric that doesn’t stretch: cotton batiste or voile, or viscose lining.'),
                    ('Skirt', 'A light woven fabric that drapes: cotton voile or batiste, viscose or silk. It has no lining: hold it over your hand, you should not see your hand clearly.')],
              amounts=['Top: fabric', 'Top: lining', 'Skirt', 'Skirt, cut on the fold'],
              extra=[('Interfacing', 'Woven fusible interfacing, as much as the top’s fabric: {f140} or {f150}. You iron it onto the whole fabric before you cut.'),
                     ('Stay tape', 'Fusible bias stay tape, 1.3 cm wide: {tape}. And two strips of interfacing, 3 × 40 cm, for the zip.'),
                     ('Zip', 'One invisible zip, 40 cm, the colour of the fabric, and an invisible zip foot for your machine.'),
                     ('Silicone', 'Silicone gripper elastic, 1.5 to 2.5 cm wide: {sil}. It holds the top on the skin.'),
                     ('Skirt elastic', 'Elastic 2.5 cm wide: {el}.'), ('Small things', 'A hook and eye, and thread the colour of each fabric.')],
              tip='Each amount is the shortest layout found on fabric opened out in one layer, and 10% more for washing and for straightening the ends. Some pieces lie upside down in it: right for plain fabric and all-over prints, not for a print with a top and a bottom.'),
  credit=dict(h='Where it comes from', lines=['The Petal top and the Bloom skirt are designs by Dressmaking Amóre. She sells both patterns in every size, with her own instructions, in {shop}.',
              'Her video shows the pieces of the top and how she sews it: {video}. A short shows the skirt: {short}.',
              'This guide and my two PDFs are not her pattern. I drafted the shapes in my size from what the video and her shop page show. The drawings and the words are my own.'],
              tip='For another size, or her full booklet, buy her pattern.', links=('her shop', 'Petal top on YouTube', 'Bloom skirt on YouTube')),
  pdfs=dict(h='The two PDFs', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance included (2 cm at the centre back of the top, for the zip). Tap a name to download it.',
            cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], names=('Petal top', 'Bloom skirt'), pieces=('1 to 12, and the lining 13 to 19', 'one panel, cut 8 times'), lining='and {l} of lining',
            tip='The top has two sheets: A with pieces 1 to 7 and B with the facings 8 to 12. The skirt has one: C, half a panel.'),
  look=dict(h='What you are making: the top', lines=['A strapless, close-fitting top: it holds itself up.',
            'Seven panels go round the body, 1 to 7, with princess seams over the bust. Below the waist they flare, so the hem stands out like a petal.',
            'The hem slants: it is {drop} shorter on the right side than on the left. The centre back is {cb} long.',
            'An invisible zip closes the back. Inside: a lining, facings along the top edge and the hem, and a silicone tape that grips the skin.']),
  pieces=dict(h='The top: 12 pieces of fabric', names=['Centre back, right', 'Side back, right', 'Side front, right', 'Centre front', 'Side front, left', 'Side back, left', 'Centre back, left',
              'Back neck facing', 'Front neck facing', 'Back hem facing, right', 'Front hem facing', 'Back hem facing, left'],
              cut=['1, printed side up'] * 7 + ['2: 1 printed side up, 1 printed side down', '1, either side up', '1, printed side down', '1, printed side down', '1, printed side down'],
              tip='Measure each paper piece once it is taped: across at its widest and from top to bottom. If it is more than 3 mm off the table, the pages were not printed at 100%.'),
  lpieces=dict(h='The lining: 7 pieces', cut='1, printed side down',
               tip='Pieces 13 to 19 are pieces 1 to 7 without their top and their bottom: fold the paper back on the two dotted red lines, or trace the part between them. The rest is the facings.'),
  words=dict(h='Words you will meet', words=G.WORDS),
  words2=dict(h='Words for this top and skirt', words=[('Lining', 'A second, thin layer inside the top. It hides the seams and feels soft on the skin.'),
              ('Facing', 'A strip of the outside fabric sewn inside along an edge, here the top edge and the hem. It finishes the edge: inside you see the fabric, not the lining.'),
              ('Princess seam', 'A long, curved seam over the bust, from the top edge to the hem. It shapes the top round the body.'),
              ('Invisible zip', 'A zip whose teeth hide in the seam. From outside you see only a seam.'),
              ('Stay tape', 'A narrow tape with glue on one side. Ironed along an edge, it stops the edge from stretching.'),
              ('Clip', 'Small cuts into the seam allowance, almost to the stitches but never through them, so a curved seam lies flat.'),
              ('Printed side up', 'The paper piece lies with its printing on top. Printed side down: turn the paper over first, so you cut the mirror image.'),
              ('Casing', 'A tunnel of fabric at the top of the skirt. The elastic runs through it.'),
              ('French seam', 'A seam sewn twice, first wrong sides together, then right sides together. The cut edges end up closed inside it.'),
              ('On the slant', 'Not along the grain: a slanted edge stretches, and drops a little when it hangs.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot, an invisible zip foot and a zipper foot.', 'Fabric scissors, paper scissors, and small sharp scissors for notches and clips.',
             'Pins, a tape measure, a long ruler, and tailor’s chalk or a washable marker.',
             'An iron, an ironing board and a pressing cloth: a cotton tea towel works. A tailor’s ham: a firm, round cushion for pressing curved seams.',
             'Baking paper for the silicone tape, a safety pin for the skirt’s elastic, a hand sewing needle and a seam ripper.',
             'A printer and tape for the PDFs, and a big sheet of paper to trace the skirt panel.']),
  print=dict(h='Print and tape the PDFs', lines=['Print page 1 at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print the rest the same way. Top: pages 6 to 26 are sheet A, pieces 1 to 7, and pages 27 to 34 sheet B, the facings. Skirt: pages 6 to 12 are sheet C.',
             'Page 3 of each PDF has a map of its sheets. Lay the pages out like it. A dash on the map is an empty page that isn’t printed.',
             'Cut off the margins marked “cut here”, exactly on the thin frame line. Lay each cut edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape.',
             'Then cut the paper pieces out on the solid outer line.']),
  fit=dict(h='How it fits', lines=['Bust: 0.5 cm more than mine, like the maker’s. No ease: a strapless top must hold itself up.', 'Under the bust: snug, like a bra band.',
           'Waist: 3 cm more than mine. The maker adds 2: 1 more leaves room to sit and eat.', 'Hips: 13 cm more than mine. The maker adds 12: that is what makes the petal.',
           'Top edge: {front} above the bust line at the front, {side} at the sides, level with it at the centre back.'],
           tip='Sew a test top in cheap fabric first, without the lining, and pin the zip closed. It only stays up if it fits closely: take in or let out at the princess seams.'),
  inter=dict(h='Iron the interfacing on', lines=['Wash, dry and iron the fabric and the lining first: they shrink the first time.',
             'Only the top’s fabric gets interfacing, all of it, before you cut. Not the lining, not the skirt.',
             'Lay the fabric right side down on the ironing board. Lay the interfacing on it, glue side down: the glue side feels rough or shiny.',
             'Cover with the pressing cloth. Press each place for about 10 seconds, then lift the iron and move it on. Don’t slide it.', 'Let it cool flat before you move it.'],
             tip='Try it first on a corner: the fabric must not shrink or bubble. Follow the heat and the time on the interfacing’s label.'),
  open=dict(h='Lay it out in one layer', lines=['Don’t fold the fabric. The two sides of the top are not the same, so every piece is cut on its own, from one layer.',
            'Lay it on a big table or a clean floor, right side up, the interfacing underneath.',
            'The selvedges run along both long sides. Call one A and the other B: the tables measure across from A.',
            'The cut end is where the shop cut it. Cut it straight first, at a right angle to the selvedges: the tables measure from it.']),
  cut140=dict(h='Top, fabric 140 cm wide: where each piece goes', lines=['One layer, right side up. The pieces take {L} of its length: buy {B}.',
              'Lay it like the picture: the cut end away from you, selvedge A on your left. The numbers along A are cm from the cut end.',
              'Table: measure from the cut end along selvedge A, and across from A. Put the nearest edge of the piece there.',
              'Yellow: printed side down, so turn the paper over. “Top” is the edge marked top edge, and on the hem facings 10, 11 and 12 the edge marked to the lining.'],
              tip='Facings 8 to 12 lie a little tilted, their grain arrow along the selvedge, so their size in the table is bigger than the paper. Piece 8 is cut twice.'),
  cut150=dict(h='Top, fabric 150 cm wide: where each piece goes', lines=['One layer, right side up. The pieces take {L} of its length: buy {B}.',
              'Lay it like the picture: the cut end away from you, selvedge A on your left.',
              'Table: measure from the cut end along A, and across from A. Some pieces lie in other places than on 140 cm: follow this table.',
              'Yellow: printed side down. “Top” is the same as on the page before.'],
              tip='Check every grain arrow: measure from both of its ends to selvedge A. The two must be the same.'),
  lining=dict(h='The lining: where each piece goes', lines=['Lining 140 or 150 cm wide, one layer, right side up. No interfacing. The pieces take {L}: buy {B}.',
              'Every piece lies printed side down: turn the paper over. Then the lining is the mirror of the outside, as it must be.',
              'Lay it like the picture: the cut end away from you, selvedge A on your left. Table: from the cut end along A, and across from A.',
              'On 150 cm the places are the same: 10 cm more is left at selvedge B.'],
              tip='First fold the paper of pieces 1 to 7 back on both dotted lines, or trace the part between them.'),
  mark=dict(h='Cut out and mark', lines=['Pin the paper, then cut on the solid line with long, smooth cuts. The lining: cut along the folded edge of the paper.',
            'Snip every notch 3 mm into the edge, not deeper. Two notches side by side mark the bust.',
            'With chalk, on the wrong side, mark the dots, where a seam meets a facing, and the zip ends notch on 1 and 7.',
            'Cut two strips of interfacing, 3 × 40 cm, for the zip.', 'Leave the paper pinned on each piece until you sew it, so you know which is which.']),
  sew1=dict(h='Before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge, 2 cm at the centre back: follow the lines on the needle plate.',
            'At the start and the end of every seam, sew 3 stitches back and forward again, so it doesn’t open.',
            'Pin across the seam line every 5 cm, and pull each pin out just before the needle reaches it.', 'Press every seam after you sew it, before the next step.'],
            tip='Right sides together: the two nice sides face each other. Almost every seam here starts like that.'),
  sew2=dict(h='Stay tape on the top edge and the hem', lines=['Cut the stay tape as long as the top edge of each piece 1 to 7, and as long as its hem.',
            'Lay it on the wrong side, glue side down, along the top edge, so that it covers the sewing line, 1.5 cm in.',
            'Press it on with the iron. It is cut on the slant, so it follows the curves.', 'Do the same along the hem of each piece.',
            'Then press a 3 × 40 cm strip of interfacing onto the wrong side of 1 and of 7, along the centre back edge, from the top edge down.'],
            tip='The tape stops the top edge and the hem from stretching, while you sew and while you wear the top.'),
  sew3=dict(h='The first seam: 1 and 2', lines=['Lay piece 2 on piece 1, right sides together. The edges that join lie level: on the paper, 1 says joins 2.',
            'Pin the top edges together first, then each notch on its notch, then every 5 cm between.',
            'Sew from the top edge down to the hem, 1.5 cm from the edge. The seam curves: sew slowly and keep the two edges together.',
            'Open them out: 1 and 2 are now one wider piece with a seam down it.']),
  sew4=dict(h='All seven panels', lines=['Sew 3 to 2 the same way, then 4 to 3, 5 to 4, 6 to 5 and 7 to 6. Always right sides together, notch on notch.',
            'Two notches side by side mark the bust: match them carefully.',
            'Now the outside is one long piece, 1 at one end and 7 at the other. The centre back, between 7 and 1, stays open for the zip.'],
            tip='1, 2, 6 and 7 are the back, 3, 4 and 5 the front, as in the picture.'),
  sew5=dict(h='Press and clip the outside', lines=['Lay each seam over the tailor’s ham, wrong side up, and press it open: one allowance to each side. Shape the curve as you go.',
            'Just above and just below the bust notches, clip the allowance: small cuts, almost to the stitches, never through them.',
            'The clips let the curve open out, so the cups lie round.', 'Turn it over. From the right side the seams should look smooth, with no little pleats.']),
  sew6=dict(h='The lining', lines=['Sew the lining the same way: 14 to 13, 15 to 14, and so on to 19. Right sides together, notch on notch.',
            'Press the seams open and clip at the bust, like the outside.', 'The centre back, between 19 and 13, stays open.',
            'The lining is the mirror of the outside: inside the top, its seams will sit on the seams of the outside.'],
            tip='Save time: in the side seam between 17 and 18, leave 15 cm open in the middle. You will need that gap later, to turn the top right side out.'),
  sew7=dict(h='The zip: first side', lines=['Mark the zip line on the right side of 1 and of 7, 2 cm in from the centre back edge.',
            'Open the zip. Iron its teeth flat from the back with a cool iron, so they uncurl.',
            'Lay one side of the zip face down on the right side of 1, the teeth on the line. The teeth start just below the sewing line of the top edge, 1.5 cm down.',
            'Pin down to the zip ends notch. With the invisible zip foot, sew in the groove right next to the teeth, from the top down to the notch.'],
            tip='Sew slowly. If the foot climbs onto the teeth, stop, lift it, and start again from there.'),
  sew8=dict(h='The zip: second side', lines=['Close the zip. Lay 7 next to 1, top edges level, and mark on the free zip tape where the top edge of 7 comes.',
            'Open the zip. Lay the free side face down on the right side of 7, the teeth on its line, the mark on the top edge.',
            'Pin and sew it the same way, from the top down to the zip ends notch.',
            'Close it: the top edges of 1 and 7 must be level. If the zip is longer than the top, leave it: you shorten it once the top edge is sewn.']),
  sew9=dict(h='Close the centre back', lines=['Change to the zipper foot. Pull the bottom end of the zip out of the way.',
            'Pin 1 and 7 right sides together below the zip, from the zip ends notch down to the hem.',
            'Sew from just above the end of the zip stitching, a little outside it, down to the hem, 2 cm from the edge.',
            'Press the seam open. From the outside, the zip should hide in the seam. The outside is now a ring.']),
  sew10=dict(h='Join the facings', lines=['Neck facing: sew an 8 to each end of 9, right sides together, 1.5 cm. To see which 8 goes on which end, lay them on the top edge of the lining.',
             'Hem facing: sew 10 to one end of 11 and 12 to the other, the same way. Lay them on the bottom edge of the lining to see which end each one meets.',
             'Press the seams open. Each facing is now one long, curved strip.'],
             tip='These are the side seams: they will sit on the side seams of the lining.'),
  sew11=dict(h='The facings on the lining', lines=['Neck facing: lay it on the top edge of the lining, right sides together, its side seams on the side seams of the lining and the dots on the seams.',
             'Pin all along and sew, 1.5 cm.', 'Hem facing: sew it to the bottom edge of the lining the same way.',
             'Press both seams towards the lining. Now the lining and the facings are the inside of the top, as tall as the outside.']),
  sew12=dict(h='The top edge', lines=['Lay the inside on the outside, right sides together, the neck facing on the top edge of the outside.',
             'Match the side seams and the princess seams, and the two ends at the zip. Pin all along.',
             'Sew the top edge from the facing side, 1.5 cm, from one end at the zip to the other.',
             'Check that the two ends at the zip are level. If the zip is too long, shorten it at the top now.']),
  sew13=dict(h='The silicone tape', lines=['Press the seam allowance of the top edge towards the facing.',
             'Lay the silicone tape on the right side of the facing, 2 mm from the seam, all along it.',
             'Cover it with baking paper, so the foot doesn’t stick. Sew along both edges of the tape, through the paper, without stretching the tape.', 'Tear the paper away.'],
             tip='When you wear the top, the tape lies on the skin: it grips and holds the top up.'),
  sew14=dict(h='The lining at the zip', lines=['At the centre back, pin the edge of the lining to the zip tape, on each side, from the top edge down to the zip ends notch.',
             'Sew it on with the zipper foot, close to the zip stitching.',
             'Sew a hook and eye by hand at the top of the zip, on the inside: the hook on one side, the eye on the other.',
             'Close the zip and check that the lining doesn’t catch in it.']),
  sew15=dict(h='Close the lining', lines=['Below the zip, pin the centre back of the lining, right sides together.',
             'Sew it closed, 2 cm from the edge, but leave 5 cm free next to the end of the zip.',
             'In one side seam of the lining, between 17 and 18, open 15 cm in the middle: unpick it, or leave it as it is if you left it open before.',
             'At the end you turn the top right side out through this gap.']),
  sew16=dict(h='The hem', lines=['Lay the hem facing on the hem of the outside, right sides together, side seams on side seams.',
             'The edge of the facing sits 2 mm above the edge of the outside. Pin all round.',
             'Sew all round from the facing side, through the middle of the stay tape.',
             'Clip the allowance across the corners, close to the stitches, without cutting them.']),
  sew17=dict(h='Turn it and finish', lines=['Turn the top right side out through the 15 cm gap in the lining.',
             'Understitch the facings: open each one out and sew the seam allowance to it, 3 mm from the seam, as far round as you can.',
             'Press the top edge and the hem from both sides, with the seam exactly on the edge.',
             'Close the gap in the lining by hand with small stitches, or by machine 2 mm from the edge. Done!']),
  skirt=dict(h='The Bloom skirt', lines=['Eight panels, all the same, flare from the waist to the hem. Elastic in a casing, a tunnel at the top, gathers the waist.',
             'Each panel is {top} across at the top and {hem} at the hem, seam allowances included. It is {len} long from the waist, like the maker’s 100 cm maxi.',
             'Before the elastic, the waist is much wider than mine, like the maker’s. The hem is {round} round.',
             'No lining and no zip: level 2 of 5, easy. A good first garment.']),
  skpieces=dict(h='The skirt: 1 piece', names=['Skirt panel, half: sheet C', 'Skirt panel, whole'], cut=['Trace it twice, or lay it on a fold', '8'],
                tip='It is piece 1 of the skirt’s own PDF: don’t mix it up with piece 1 of the top. The FOLD line on sheet C is the middle of the panel: never cut along it.'),
  cutskirt=dict(h='The skirt: two ways to cut', lines=['Sheet C is half a panel. There are two ways to get the 8 whole panels.',
                '1. No fold, {L}: first trace a whole paper panel. Then lay the fabric out in one layer and cut 8, every other one upside down: three fit across.',
                '2. On the fold, {F}, no tracing: fold the fabric so both selvedges meet in the middle, and cut 4 panels along each fold.',
                'Way 1 takes less fabric, way 2 less paper. The next pages show each one.']),
  sktrace=dict(h='Way 1: a whole paper panel', lines=['Lay sheet C on a big sheet of paper and draw round it.',
               'Turn sheet C over on its FOLD line, like turning a page, and draw round the other half. The FOLD line stays exactly in the same place.',
               'Cut the whole panel out: {top} across at the top, {hem} at the hem.', 'Draw the grain arrow on it, along the FOLD line, and write 1 and waist on it.']),
  sk140=dict(h='Skirt, way 1, fabric 140 cm wide: where each panel goes', lines=['One layer, right side up. The 8 panels take {L} of its length: buy {B}.',
             'Lay it like the picture: the cut end on your left, selvedge A nearest you. The numbers along A are cm from the cut end.',
             'Table: measure from the cut end along selvedge A, and across from A. Put the nearest edge of the panel there.',
             'Across the fabric, every other panel is upside down, its waist away from the cut end: that is how they fit into each other.'],
             tip='A whole panel is the same on both sides, so it doesn’t matter which side of the paper is up.'),
  sk150=dict(h='Skirt, way 1, fabric 150 cm wide: where each panel goes', lines=['One layer, right side up. The 8 panels take {L} of its length: buy {B}, the same as on 140 cm.',
             'Lay it like the picture: the cut end on your left, selvedge A nearest you.',
             'Table: from the cut end along A, and across from A. One panel lies in another place than on 140 cm: follow this table.',
             'Check every grain arrow: measure from both of its ends to selvedge A. The two must be the same.']),
  skfold=dict(h='Skirt, way 2: on the fold', lines=['Fold the fabric so that both selvedges meet in the middle, right side inside. Now it has two folds, one on each side.',
              'Lay the FOLD line of sheet C exactly on one fold. Don’t cut along it. Cut 4 panels along that fold, one after the other, then 4 along the other fold.',
              'They take {F} of its length, on 140 or 150 cm: buy {B}. Table: from the cut end along the fold. “Top” is the waist.',
              'Open each panel out: it is a whole panel.']),
  skcut=dict(h='Cut the skirt', lines=['Pin the paper every 15 cm, then cut on the solid line, with long, smooth cuts.',
             'Keep the grain arrow parallel to the selvedge, or to the fold: measure from both of its ends, the two must be the same.',
             'Mark the waist of each panel with chalk, on the wrong side: it is the narrow end.', 'Stack the 8 panels, waist on waist.']),
  sk1=dict(h='Before you sew the skirt', lines=['The same straight stitch, length 2.5, 1.5 cm from the edge.',
           'The long sides of the panels are on the slant: they stretch easily. Hold them gently and don’t pull them.',
           'Finish both long sides of each panel with a zigzag now, before you join them, so they don’t fray.',
           'If the fabric frays a lot, sew French seams instead: they close the cut edges inside the seam.']),
  sk2=dict(h='Join the panels', lines=['Lay two panels right sides together, waist on waist, the long sides level. Pin every 10 cm.', 'Sew from the waist down to the hem.',
           'Add the next panel the same way, and so on, until all 8 are in a row.', 'Sew the last panel to the first: the skirt is a ring.', 'Press the seams to one side.']),
  sk3=dict(h='The casing', lines=['Turn the skirt wrong side out. At the waist, fold 1 cm to the wrong side and press.', 'Fold down 3 cm more and press again. Pin all round.',
           'Sew close to the lower fold, all round, but leave 4 cm open, for the elastic.', 'From the outside you see one line of stitches, about 3 cm below the top edge.']),
  sk4=dict(h='The elastic', lines=['Cut the 2.5 cm elastic: my waist less 3 cm, and 2 cm more to overlap.',
           'Pin a safety pin to one end and push it through the casing, all the way round. Pin the other end to the skirt so it doesn’t slip in.',
           'Overlap the two ends by 2 cm, pin them, and try the skirt on. Then sew the ends together with a square of stitches.',
           'Sew the 4 cm gap closed, close to the fold, holding the waist flat as you sew.']),
  sk5=dict(h='Level the hem', lines=['Hang the skirt on a hanger for a day: the sides of the panels are on the slant and drop a little.',
           'Put it on, with the shoes you will wear. Ask someone to put a pin every 10 cm along the bottom, all at the same height from the floor: that is where the finished hem goes.',
           'Take it off and lay it flat. Trim the edge 1.5 cm below the pins, all round: that is for the turn-up.']),
  sk6=dict(h='The hem', lines=['Turn the edge up 0.5 cm to the wrong side and press. Turn it up 1 cm more and press again.',
           'Pin every 10 cm. The hem is wide and curved: ease it in gently, without little pleats.', 'Sew close to the upper fold, all round, from the wrong side.', 'Press the whole skirt. Done!'])),
 'it': dict(title='Top Petal e gonna Bloom nella mia taglia', desc='Il mio cartamodello per un top senza spalline con l’orlo obliquo e svasato e una gonna lunga di otto teli, ricavato dal video di Dressmaking Amóre: i due PDF, le stoffe, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Top Petal e gonna Bloom', lead='Un top senza spalline che si allarga sui fianchi, con l’orlo che scende da destra a sinistra, su una gonna lunga e morbida di otto teli. Il mio cartamodello nella mia taglia, ogni passo spiegato.',
             how='Usa Avanti e Indietro, oppure le frecce della tastiera. Ascolta legge la pagina ad alta voce.', level='Aderente e senza spalline, con cuciture curve, la fodera e la zip invisibile. La gonna da sola è livello 2 su 5, facile: cuciture dritte ed elastico.', who='Dressmaking Amóre su YouTube'),
  fabric=dict(h='Le stoffe', lead='Tre stoffe: una compatta per il fuori del top, una fodera sottile dentro, e una leggera per la gonna.',
              rows=[('Top', 'Un tessuto compatto e non elastico: raso di cotone, broccato o lino. Deve tenere la forma del top.'),
                    ('Peso', 'Medio: da circa 150 a 250 g al metro quadro. La teletta stirata sul rovescio lo rende più rigido.'),
                    ('Evita', 'Le maglie elastiche come il jersey: un top senza spalline scivolerebbe giù. Le stoffe sottili e scivolose come chiffon o raso, e quelle spesse come il panno da cappotto: sette cuciture e le paramonture diventano troppo spesse.'),
                    ('Prova', 'Tirala per largo e per lungo: non deve cedere. Stringi un angolo nella mano e lascialo: deve tornare liscio, con poche pieghe.'),
                    ('Fodera', 'Un tessuto sottile, liscio e non elastico: batista o voile di cotone, o fodera di viscosa.'),
                    ('Gonna', 'Un tessuto leggero che cade morbido: voile o batista di cotone, viscosa o seta. Non ha fodera: tienilo sopra la mano, non devi vedere bene la mano.')],
              amounts=['Top: stoffa', 'Top: fodera', 'Gonna', 'Gonna, tagliata in piega'],
              extra=[('Teletta', 'Teletta adesiva tessuta, quanta la stoffa del top: {f140} o {f150}. La stiri su tutta la stoffa prima di tagliare.'),
                     ('Nastro', 'Nastro adesivo in sbieco, largo 1,3 cm: {tape}. E due strisce di teletta da 3 × 40 cm, per la zip.'),
                     ('Zip', 'Una zip invisibile da 40 cm, del colore della stoffa, e il piedino per zip invisibile della tua macchina.'),
                     ('Silicone', 'Elastico in silicone antiscivolo, largo da 1,5 a 2,5 cm: {sil}. Fa presa sulla pelle e tiene su il top.'),
                     ('Elastico', 'Per la gonna: elastico alto 2,5 cm, {el}.'), ('Piccole cose', 'Un gancetto con asola, e filo del colore di ogni stoffa.')],
              tip='Ogni quantità è il piazzamento più corto trovato sulla stoffa aperta in un solo strato, più il 10% per il lavaggio e per pareggiare i bordi. Qualche pezzo ci sta a testa in giù: va bene per le stoffe in tinta unita e le stampe uniformi, non per una stampa con un sopra e un sotto.'),
  credit=dict(h='Da dove viene', lines=['Il top Petal e la gonna Bloom sono modelli di Dressmaking Amóre. Lei vende entrambi i cartamodelli in tutte le taglie, con le sue istruzioni, nel {shop}.',
              'Il suo video mostra i pezzi del top e come lo cuce: {video}. Uno short mostra la gonna: {short}.',
              'Questa guida e i miei due PDF non sono il suo cartamodello. Ho disegnato le forme nella mia taglia da quello che mostrano il video e la pagina del negozio. I disegni e le parole sono miei.'],
              tip='Per un’altra taglia, o per il suo libretto completo, compra il suo cartamodello.', links=('suo negozio', 'Top Petal su YouTube', 'Gonna Bloom su YouTube')),
  pdfs=dict(h='I due PDF', lead='A grandezza naturale su fogli A4, solo nero, con il margine di cucitura di 1,5 cm già compreso (2 cm al centro dietro del top, per la zip). Tocca un nome per scaricarlo.',
            cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], names=('Top Petal', 'Gonna Bloom'), pieces=('da 1 a 12, e la fodera da 13 a 19', 'un telo, da tagliare 8 volte'), lining='e {l} di fodera',
            tip='Il top ha due fogli: A con i pezzi da 1 a 7 e B con le paramonture da 8 a 12. La gonna ne ha uno: C, mezzo telo.'),
  look=dict(h='Cosa stai cucendo: il top', lines=['Un top senza spalline e aderente: sta su da solo.',
            'Sette pezzi girano intorno al corpo, da 1 a 7, con tagli princesse sul seno. Sotto la vita si allargano, così l’orlo si apre come un petalo.',
            'L’orlo è obliquo: a destra è più corto di {drop} che a sinistra. Il centro dietro è lungo {cb}.',
            'Una zip invisibile chiude il dietro. Dentro ci sono la fodera, le paramonture lungo il bordo in alto e l’orlo, e un nastro in silicone che fa presa sulla pelle.']),
  pieces=dict(h='Il top: 12 pezzi di stoffa', names=['Centro dietro, destro', 'Fianco dietro, destro', 'Fianco davanti, destro', 'Centro davanti', 'Fianco davanti, sinistro', 'Fianco dietro, sinistro', 'Centro dietro, sinistro',
              'Paramontura in alto, dietro', 'Paramontura in alto, davanti', 'Paramontura dell’orlo, dietro destro', 'Paramontura dell’orlo, davanti', 'Paramontura dell’orlo, dietro sinistro'],
              cut=['1, stampa in su'] * 7 + ['2: 1 con la stampa in su, 1 con la stampa in giù', '1, da un lato o dall’altro', '1, stampa in giù', '1, stampa in giù', '1, stampa in giù'],
              tip='Misura ogni pezzo di carta quando è incollato: in larghezza nel punto più largo e dall’alto in basso. Se è più di 3 mm diverso dalla tabella, le pagine non sono state stampate al 100%.'),
  lpieces=dict(h='La fodera: 7 pezzi', cut='1, stampa in giù',
               tip='I pezzi da 13 a 19 sono i pezzi da 1 a 7 senza la parte in alto e quella in basso: piega indietro la carta sulle due linee rosse a puntini, o ricalca la parte in mezzo. Il resto sono le paramonture.'),
  words=dict(h='Parole che incontrerai', words=G.WORDS),
  words2=dict(h='Parole per questo top e questa gonna', words=[('Fodera', 'Un secondo strato sottile dentro il top. Nasconde le cuciture ed è morbido sulla pelle.'),
              ('Paramontura', 'Una striscia della stoffa di fuori cucita dentro lungo un bordo, qui il bordo in alto e l’orlo. Rifinisce il bordo: da dentro vedi la stoffa, non la fodera.'),
              ('Taglio princesse', 'Una lunga cucitura curva sul seno, dal bordo in alto all’orlo. Dà al top la forma del corpo.'),
              ('Zip invisibile', 'Una zip con i dentini nascosti nella cucitura. Da fuori vedi solo una cucitura.'),
              ('Nastro adesivo', 'Un nastro stretto con la colla da un lato. Stirato lungo un bordo, non lo lascia allargare.'),
              ('Incidere', 'Fare piccoli tagli nel margine, quasi fino ai punti ma mai attraverso, così una cucitura curva sta piatta.'),
              ('Stampa in su', 'Il pezzo di carta sta con la stampa sopra. Stampa in giù: prima gira la carta, così tagli l’immagine allo specchio.'),
              ('Tunnel', 'Un passaggio di stoffa in cima alla gonna. Dentro scorre l’elastico.'),
              ('Cucitura all’inglese', 'Una cucitura fatta due volte, prima rovescio contro rovescio, poi dritto contro dritto. I bordi tagliati restano chiusi dentro.'),
              ('In sbieco', 'Non lungo il drittofilo: un bordo in sbieco si allunga, e quando pende cede un po’.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il piedino normale, il piedino per zip invisibile e quello per zip.', 'Forbici da stoffa, forbici da carta, e forbicine appuntite per tacche e incisioni.',
             'Spilli, un metro da sarta, un righello lungo, e gesso da sarta o un pennarello lavabile.',
             'Un ferro da stiro, l’asse e un panno da stiro: va bene uno strofinaccio di cotone. Un cuscino da sarto: un cuscino sodo e tondo per stirare le cuciture curve.',
             'Carta da forno per il nastro in silicone, una spilla da balia per l’elastico della gonna, un ago da cucito a mano e uno scucitore.',
             'Una stampante e del nastro adesivo per i PDF, e un grande foglio di carta per ricalcare il telo della gonna.']),
  print=dict(h='Stampa e incolla i PDF', lines=['Stampa la pagina 1 al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere esattamente 5 cm.',
             'Se lo è, stampa il resto nello stesso modo. Top: le pagine da 6 a 26 sono il foglio A, pezzi da 1 a 7, e le pagine da 27 a 34 il foglio B, le paramonture. Gonna: le pagine da 6 a 12 sono il foglio C.',
             'La pagina 3 di ogni PDF ha una mappa dei suoi fogli. Disponi le pagine così. Un trattino sulla mappa è una pagina vuota che non si stampa.',
             'Taglia i margini con scritto “cut here” (taglia qui) esattamente sulla sottile linea della cornice. Metti ogni bordo tagliato sulla linea della cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla.',
             'Poi ritaglia i pezzi di carta sulla linea esterna continua.']),
  fit=dict(h='Come veste', lines=['Seno: 0,5 cm più della mia misura, come nel modello originale. Senza agio: un top senza spalline deve stare su da solo.', 'Sotto il seno: aderente, come la fascia del reggiseno.',
           'Vita: 3 cm più della mia. La modellista ne aggiunge 2: 1 in più lascia spazio per sedersi e mangiare.', 'Fianchi: 13 cm più dei miei. La modellista ne aggiunge 12: è questo che fa il petalo.',
           'Bordo in alto: {front} sopra la linea del seno davanti, {side} ai lati, alla stessa altezza al centro dietro.'],
           tip='Cuci prima un top di prova in una stoffa economica, senza fodera, e chiudi la zip con gli spilli. Sta su solo se è aderente: stringi o allarga sui tagli princesse.'),
  inter=dict(h='Stira la teletta', lines=['Prima lava, asciuga e stira la stoffa e la fodera: la prima volta si restringono.',
             'Solo la stoffa del top ha la teletta, tutta, prima di tagliare. Non la fodera, non la gonna.',
             'Metti la stoffa sull’asse con il dritto in giù. Appoggiaci la teletta con la colla in giù: il lato della colla è ruvido o lucido.',
             'Copri con il panno da stiro. Premi ogni punto per circa 10 secondi, poi solleva il ferro e spostalo. Non farlo scivolare.', 'Lasciala raffreddare piatta prima di spostarla.'],
             tip='Prova prima su un angolo: la stoffa non deve restringersi né fare bolle. Segui il calore e il tempo scritti sull’etichetta della teletta.'),
  open=dict(h='Stendila in un solo strato', lines=['Non piegare la stoffa. I due lati del top non sono uguali, quindi ogni pezzo si taglia da solo, da un solo strato.',
            'Stendila su un tavolo grande o su un pavimento pulito, con il dritto in su e la teletta sotto.',
            'Le cimose corrono lungo i due lati lunghi. Chiamane una A e l’altra B: le tabelle misurano di traverso dalla A.',
            'Il bordo tagliato è dove l’ha tagliata il negozio. Prima taglialo dritto, ad angolo retto con le cimose: le tabelle misurano da lì.']),
  cut140=dict(h='Top, stoffa alta 140 cm: dove va ogni pezzo', lines=['Un solo strato, dritto in su. I pezzi occupano {L} della lunghezza: compra {B}.',
              'Stendila come nel disegno: il bordo tagliato lontano da te, la cimosa A a sinistra. I numeri lungo la A sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa A, e di traverso dalla A. Metti lì il bordo più vicino del pezzo.',
              'In giallo: stampa in giù, quindi gira la carta. “Sopra” è il bordo con scritto top edge (bordo in alto), e sulle paramonture dell’orlo 10, 11 e 12 quello con scritto to the lining (alla fodera).'],
              tip='Le paramonture da 8 a 12 stanno un po’ inclinate, con la freccia del drittofilo lungo la cimosa: per questo la loro misura nella tabella è più grande della carta. Il pezzo 8 si taglia due volte.'),
  cut150=dict(h='Top, stoffa alta 150 cm: dove va ogni pezzo', lines=['Un solo strato, dritto in su. I pezzi occupano {L} della lunghezza: compra {B}.',
              'Stendila come nel disegno: il bordo tagliato lontano da te, la cimosa A a sinistra.',
              'Tabella: misura dal bordo tagliato lungo la A, e di traverso dalla A. Alcuni pezzi stanno in posti diversi che sui 140 cm: segui questa tabella.',
              'In giallo: stampa in giù. “Sopra” è come nella pagina prima.'],
              tip='Controlla ogni freccia del drittofilo: misura da tutte e due le punte fino alla cimosa A. Le due misure devono essere uguali.'),
  lining=dict(h='La fodera: dove va ogni pezzo', lines=['Fodera alta 140 o 150 cm, un solo strato, dritto in su. Niente teletta. I pezzi occupano {L}: compra {B}.',
              'Tutti i pezzi stanno con la stampa in giù: gira la carta. Così la fodera è lo specchio del fuori, come deve essere.',
              'Stendila come nel disegno: il bordo tagliato lontano da te, la cimosa A a sinistra. Tabella: dal bordo tagliato lungo la A, e di traverso dalla A.',
              'Sui 150 cm i posti sono gli stessi: restano 10 cm in più dalla parte della cimosa B.'],
              tip='Prima piega indietro la carta dei pezzi da 1 a 7 sulle due linee a puntini, o ricalca la parte in mezzo.'),
  mark=dict(h='Taglia e segna', lines=['Appunta la carta, poi taglia sulla linea continua con tagli lunghi e regolari. La fodera: taglia lungo il bordo piegato della carta.',
            'Fai un taglietto di 3 mm in ogni tacca, non più profondo. Due tacche vicine segnano il seno.',
            'Con il gesso, sul rovescio, segna i puntini, dove una cucitura incontra una paramontura, e la tacca zip ends (fine della zip) su 1 e 7.',
            'Taglia due strisce di teletta da 3 × 40 cm, per la zip.', 'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai quale è quale.']),
  sew1=dict(h='Prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo, a 2 cm al centro dietro: segui le linee sulla placca dell’ago.',
            'All’inizio e alla fine di ogni cucitura, fai 3 punti indietro e poi di nuovo avanti, così non si apre.',
            'Appunta di traverso alla linea di cucitura ogni 5 cm, e togli ogni spillo appena prima che arrivi l’ago.', 'Stira ogni cucitura appena cucita, prima del passo dopo.'],
            tip='Dritto contro dritto: i due lati belli si guardano. Quasi ogni cucitura qui comincia così.'),
  sew2=dict(h='Il nastro sul bordo in alto e sull’orlo', lines=['Taglia il nastro adesivo lungo quanto il bordo in alto di ogni pezzo da 1 a 7, e lungo quanto il suo orlo.',
            'Appoggialo sul rovescio, con la colla in giù, lungo il bordo in alto, in modo che copra la linea di cucitura, a 1,5 cm dal bordo.',
            'Stiralo. È tagliato in sbieco, quindi segue le curve.', 'Fai lo stesso lungo l’orlo di ogni pezzo.',
            'Poi stira una striscia di teletta da 3 × 40 cm sul rovescio dell’1 e del 7, lungo il bordo del centro dietro, dal bordo in alto in giù.'],
            tip='Il nastro non lascia allargare il bordo in alto e l’orlo, mentre cuci e mentre porti il top.'),
  sew3=dict(h='La prima cucitura: 1 e 2', lines=['Metti il pezzo 2 sul pezzo 1, dritto contro dritto. I bordi da unire sono pari: sulla carta, l’1 dice joins 2 (si unisce al 2).',
            'Appunta prima i bordi in alto, poi ogni tacca sulla sua tacca, poi ogni 5 cm in mezzo.',
            'Cuci dal bordo in alto fino all’orlo, a 1,5 cm dal bordo. La cucitura è curva: cuci piano e tieni insieme i due bordi.',
            'Aprili: ora 1 e 2 sono un pezzo più largo con una cucitura nel mezzo.']),
  sew4=dict(h='Tutti e sette i pezzi', lines=['Cuci il 3 al 2 nello stesso modo, poi il 4 al 3, il 5 al 4, il 6 al 5 e il 7 al 6. Sempre dritto contro dritto, tacca su tacca.',
            'Due tacche vicine segnano il seno: falle combaciare con cura.',
            'Ora il fuori è un unico pezzo lungo, con l’1 a un capo e il 7 all’altro. Il centro dietro, tra il 7 e l’1, resta aperto per la zip.'],
            tip='1, 2, 6 e 7 sono il dietro, 3, 4 e 5 il davanti, come nel disegno.'),
  sew5=dict(h='Stira e incidi il fuori', lines=['Metti ogni cucitura sul cuscino da sarto, rovescio in su, e stirala aperta: un margine per parte. Segui la curva mentre stiri.',
            'Appena sopra e appena sotto le tacche del seno, incidi il margine: piccoli tagli, quasi fino ai punti, mai attraverso.',
            'Le incisioni lasciano aprire la curva, così le coppe restano tonde.', 'Giralo. Dal dritto le cuciture devono essere lisce, senza piccole pieghe.']),
  sew6=dict(h='La fodera', lines=['Cuci la fodera nello stesso modo: il 14 al 13, il 15 al 14, e così via fino al 19. Dritto contro dritto, tacca su tacca.',
            'Stira le cuciture aperte e incidi al seno, come il fuori.', 'Il centro dietro, tra il 19 e il 13, resta aperto.',
            'La fodera è lo specchio del fuori: dentro il top, le sue cuciture staranno sopra quelle del fuori.'],
            tip='Per risparmiare tempo: nella cucitura del fianco tra il 17 e il 18, lascia aperti 15 cm nel mezzo. Quell’apertura ti servirà più avanti, per rivoltare il top.'),
  sew7=dict(h='La zip: il primo lato', lines=['Segna la linea della zip sul dritto dell’1 e del 7, a 2 cm dal bordo del centro dietro.',
            'Apri la zip. Stira i dentini piatti dal rovescio con il ferro tiepido, così si distendono.',
            'Appoggia un lato della zip a faccia in giù sul dritto dell’1, i dentini sulla linea. I dentini cominciano appena sotto la linea di cucitura del bordo in alto, 1,5 cm più giù.',
            'Appuntala fino alla tacca zip ends. Con il piedino per zip invisibile, cuci nel solco proprio accanto ai dentini, dall’alto fino alla tacca.'],
            tip='Cuci piano. Se il piedino sale sui dentini, fermati, sollevalo e riparti da lì.'),
  sew8=dict(h='La zip: il secondo lato', lines=['Chiudi la zip. Metti il 7 accanto all’1, bordi in alto pari, e segna sul nastro libero della zip dove arriva il bordo in alto del 7.',
            'Apri la zip. Appoggia il lato libero a faccia in giù sul dritto del 7, i dentini sulla sua linea, il segno sul bordo in alto.',
            'Appuntalo e cucilo nello stesso modo, dall’alto fino alla tacca zip ends.',
            'Chiudila: i bordi in alto dell’1 e del 7 devono essere pari. Se la zip è più lunga del top, lasciala così: la accorci quando il bordo in alto è cucito.']),
  sew9=dict(h='Chiudi il centro dietro', lines=['Metti il piedino per zip. Sposta da parte la coda della zip.',
            'Appunta l’1 e il 7 dritto contro dritto sotto la zip, dalla tacca zip ends fino all’orlo.',
            'Cuci da appena sopra la fine della cucitura della zip, un po’ all’esterno di essa, fino all’orlo, a 2 cm dal bordo.',
            'Stira la cucitura aperta. Da fuori la zip deve sparire nella cucitura. Ora il fuori è un anello.']),
  sew10=dict(h='Unisci le paramonture', lines=['Paramontura in alto: cuci un 8 a ogni capo del 9, dritto contro dritto, a 1,5 cm. Per vedere quale 8 va su quale capo, appoggiali sul bordo in alto della fodera.',
             'Paramontura dell’orlo: cuci il 10 a un capo dell’11 e il 12 all’altro, nello stesso modo. Appoggiali sul bordo in basso della fodera per vedere quale capo incontra ognuno.',
             'Stira le cuciture aperte. Ogni paramontura ora è una striscia lunga e curva.'],
             tip='Queste sono le cuciture dei fianchi: staranno sulle cuciture dei fianchi della fodera.'),
  sew11=dict(h='Le paramonture sulla fodera', lines=['Paramontura in alto: appoggiala sul bordo in alto della fodera, dritto contro dritto, le sue cuciture sui fianchi della fodera e i puntini sulle cuciture.',
             'Appunta tutto lungo il bordo e cuci a 1,5 cm.', 'Paramontura dell’orlo: cucila al bordo in basso della fodera nello stesso modo.',
             'Stira le due cuciture verso la fodera. Ora fodera e paramonture sono il dentro del top, alto quanto il fuori.']),
  sew12=dict(h='Il bordo in alto', lines=['Appoggia il dentro sul fuori, dritto contro dritto, la paramontura in alto sul bordo in alto del fuori.',
             'Fai combaciare le cuciture dei fianchi e i tagli princesse, e i due capi alla zip. Appunta tutto lungo il bordo.',
             'Cuci il bordo in alto dal lato della paramontura, a 1,5 cm, da un capo alla zip all’altro.',
             'Controlla che i due capi alla zip siano pari. Se la zip è troppo lunga, accorciala in alto adesso.']),
  sew13=dict(h='Il nastro in silicone', lines=['Stira il margine del bordo in alto verso la paramontura.',
             'Appoggia il nastro in silicone sul dritto della paramontura, a 2 mm dalla cucitura, per tutta la lunghezza.',
             'Coprilo con carta da forno, perché il piedino non si attacchi. Cuci lungo i due bordi del nastro, attraverso la carta, senza tirarlo.', 'Strappa via la carta.'],
             tip='Quando porti il top il nastro tocca la pelle: fa presa e tiene su il top.'),
  sew14=dict(h='La fodera alla zip', lines=['Al centro dietro, appunta il bordo della fodera al nastro della zip, da ogni lato, dal bordo in alto fino alla tacca zip ends.',
             'Cucilo con il piedino per zip, vicino alla cucitura della zip.',
             'Cuci a mano un gancetto con asola in cima alla zip, dentro: il gancetto da un lato, l’asola dall’altro.',
             'Chiudi la zip e controlla che la fodera non ci resti presa.']),
  sew15=dict(h='Chiudi la fodera', lines=['Sotto la zip, appunta il centro dietro della fodera, dritto contro dritto.',
             'Cucilo chiuso a 2 cm dal bordo, ma lascia liberi 5 cm accanto alla fine della zip.',
             'In una cucitura del fianco della fodera, tra il 17 e il 18, apri 15 cm nel mezzo: scucili, o lasciali così se li hai già lasciati aperti prima.',
             'Alla fine rivolti il top attraverso questa apertura.']),
  sew16=dict(h='L’orlo', lines=['Appoggia la paramontura dell’orlo sull’orlo del fuori, dritto contro dritto, fianchi sui fianchi.',
             'Il bordo della paramontura sta 2 mm sopra il bordo del fuori. Appunta tutto intorno.',
             'Cuci tutto intorno dal lato della paramontura, nel mezzo del nastro adesivo.',
             'Taglia il margine di traverso sugli angoli, vicino ai punti, senza tagliarli.']),
  sew17=dict(h='Rivolta e rifinisci', lines=['Rivolta il top sul dritto attraverso l’apertura di 15 cm nella fodera.',
             'Impuntura interna sulle paramonture: aprile verso l’esterno e cuci il margine su di esse, a 3 mm dalla cucitura, più in giro che puoi.',
             'Stira il bordo in alto e l’orlo dai due lati, con la cucitura esattamente sul bordo.',
             'Chiudi l’apertura della fodera a mano con punti piccoli, o a macchina a 2 mm dal bordo. Fatto!']),
  skirt=dict(h='La gonna Bloom', lines=['Otto teli, tutti uguali, si allargano dalla vita all’orlo. Un elastico in un tunnel, in cima, arriccia la vita.',
             'Ogni telo è largo {top} in alto e {hem} all’orlo, margini compresi. È lungo {len} dalla vita, come la versione lunga da 100 cm della modellista.',
             'Prima dell’elastico la vita è molto più larga della mia, come nel modello originale. L’orlo gira per {round}.',
             'Niente fodera e niente zip: livello 2 su 5, facile. Un buon primo capo.']),
  skpieces=dict(h='La gonna: 1 pezzo', names=['Telo, metà: foglio C', 'Telo intero'], cut=['Ricalcalo due volte, o mettilo su una piega', '8'],
                tip='È il pezzo 1 del PDF della gonna: non confonderlo con il pezzo 1 del top. La linea FOLD del foglio C è il centro del telo: non tagliarla mai.'),
  cutskirt=dict(h='La gonna: due modi di tagliare', lines=['Il foglio C è mezzo telo. Ci sono due modi per avere gli 8 teli interi.',
                '1. Senza piega, {L}: prima ricalca un telo intero di carta. Poi stendi la stoffa in un solo strato e tagliane 8, uno sì e uno no a testa in giù: ce ne stanno tre in larghezza.',
                '2. In piega, {F}, senza ricalcare: piega la stoffa in modo che le due cimose si incontrino al centro, e taglia 4 teli lungo ogni piega.',
                'Il modo 1 usa meno stoffa, il modo 2 meno carta. Le pagine dopo li mostrano tutti e due.']),
  sktrace=dict(h='Modo 1: un telo intero di carta', lines=['Appoggia il foglio C su un grande foglio di carta e disegnaci intorno.',
               'Gira il foglio C sulla sua linea FOLD, come si gira una pagina, e disegna intorno all’altra metà. La linea FOLD resta esattamente nello stesso posto.',
               'Ritaglia il telo intero: largo {top} in alto e {hem} all’orlo.', 'Disegnaci la freccia del drittofilo, lungo la linea FOLD, e scrivici 1 e vita.']),
  sk140=dict(h='Gonna, modo 1, stoffa alta 140 cm: dove va ogni telo', lines=['Un solo strato, dritto in su. Gli 8 teli occupano {L} della lunghezza: compra {B}.',
             'Stendila come nel disegno: il bordo tagliato a sinistra, la cimosa A vicino a te. I numeri lungo la A sono i cm dal bordo tagliato.',
             'Tabella: misura dal bordo tagliato lungo la cimosa A, e di traverso dalla A. Metti lì il bordo più vicino del telo.',
             'Di traverso, un telo sì e uno no sta a testa in giù, con la vita lontano dal bordo tagliato: così si incastrano.'],
             tip='Un telo intero è uguale dai due lati, quindi non importa quale lato della carta sta sopra.'),
  sk150=dict(h='Gonna, modo 1, stoffa alta 150 cm: dove va ogni telo', lines=['Un solo strato, dritto in su. Gli 8 teli occupano {L} della lunghezza: compra {B}, come sui 140 cm.',
             'Stendila come nel disegno: il bordo tagliato a sinistra, la cimosa A vicino a te.',
             'Tabella: dal bordo tagliato lungo la A, e di traverso dalla A. Un telo sta in un posto diverso che sui 140 cm: segui questa tabella.',
             'Controlla ogni freccia del drittofilo: misura da tutte e due le punte fino alla cimosa A. Le due misure devono essere uguali.']),
  skfold=dict(h='Gonna, modo 2: in piega', lines=['Piega la stoffa in modo che le due cimose si incontrino al centro, dritto dentro. Ora ha due pieghe, una per lato.',
              'Metti la linea FOLD del foglio C esattamente su una piega. Non tagliarla. Taglia 4 teli lungo quella piega, uno dopo l’altro, poi 4 lungo l’altra.',
              'Occupano {F} della lunghezza, su 140 o 150 cm: compra {B}. Tabella: dal bordo tagliato lungo la piega. “Sopra” è la vita.',
              'Apri ogni telo: è un telo intero.']),
  skcut=dict(h='Taglia la gonna', lines=['Appunta la carta ogni 15 cm, poi taglia sulla linea continua con tagli lunghi e regolari.',
             'Tieni la freccia del drittofilo parallela alla cimosa, o alla piega: misura da tutte e due le punte, le due misure devono essere uguali.',
             'Segna la vita di ogni telo con il gesso, sul rovescio: è il lato stretto.', 'Impila gli 8 teli, vita su vita.']),
  sk1=dict(h='Prima di cucire la gonna', lines=['Lo stesso punto dritto, lunghezza 2,5, a 1,5 cm dal bordo.',
           'I lati lunghi dei teli sono in sbieco: si allungano facilmente. Tienili con delicatezza e non tirarli.',
           'Rifinisci a zigzag i due lati lunghi di ogni telo adesso, prima di unirli, così non si sfilacciano.',
           'Se la stoffa si sfilaccia molto, fai invece cuciture all’inglese: chiudono i bordi tagliati dentro la cucitura.']),
  sk2=dict(h='Unisci i teli', lines=['Metti due teli dritto contro dritto, vita su vita, i lati lunghi pari. Appunta ogni 10 cm.', 'Cuci dalla vita fino all’orlo.',
           'Aggiungi il telo dopo nello stesso modo, e così via, finché tutti gli 8 sono in fila.', 'Cuci l’ultimo telo al primo: la gonna è un anello.', 'Stira le cuciture da un lato.']),
  sk3=dict(h='Il tunnel', lines=['Gira la gonna sul rovescio. In vita, piega 1 cm verso il rovescio e stira.', 'Piega giù altri 3 cm e stira di nuovo. Appunta tutto intorno.',
           'Cuci vicino alla piega in basso, tutto intorno, ma lascia aperti 4 cm per l’elastico.', 'Da fuori vedi una sola fila di punti, circa 3 cm sotto il bordo in alto.']),
  sk4=dict(h='L’elastico', lines=['Taglia l’elastico da 2,5 cm: la mia vita meno 3 cm, più 2 cm da sovrapporre.',
           'Attacca una spilla da balia a un capo e spingila nel tunnel, per tutto il giro. Appunta l’altro capo alla gonna, così non scivola dentro.',
           'Sovrapponi i due capi di 2 cm, appuntali e prova la gonna. Poi cuci insieme i capi con un quadrato di punti.',
           'Chiudi l’apertura di 4 cm, vicino alla piega, tenendo la vita piatta mentre cuci.']),
  sk5=dict(h='Pareggia l’orlo', lines=['Appendi la gonna a una gruccia per un giorno: i lati dei teli sono in sbieco e cedono un po’.',
           'Indossala, con le scarpe che porterai. Chiedi a qualcuno di mettere uno spillo ogni 10 cm lungo il fondo, tutti alla stessa altezza da terra: lì va l’orlo finito.',
           'Toglila e stendila. Taglia il bordo 1,5 cm sotto gli spilli, tutto intorno: è per il risvolto.']),
  sk6=dict(h='L’orlo', lines=['Gira il bordo di 0,5 cm verso il rovescio e stira. Giralo di altri 1 cm e stira di nuovo.',
           'Appunta ogni 10 cm. L’orlo è largo e curvo: accompagnalo con delicatezza, senza piccole pieghe.', 'Cuci vicino alla piega in alto, tutto intorno, dal rovescio.', 'Stira tutta la gonna. Fatto!'])),
 'de': dict(title='Petal-Top und Bloom-Rock in meiner Größe', desc='Mein eigener Schnitt für ein trägerloses Top mit schrägem, ausgestelltem Saum und einen langen Rock aus acht Bahnen, nach dem Video von Dressmaking Amóre: die zwei PDFs, die Stoffe, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Petal-Top und Bloom-Rock', lead='Ein trägerloses Top, das über den Hüften ausstellt, mit einem Saum, der von rechts nach links abfällt, über einem langen, weichen Rock aus acht Bahnen. Mein Schnitt in meiner Größe, jeder Schritt erklärt.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.', level='Eng und ohne Träger, mit runden Nähten, Futter und nahtverdecktem Reißverschluss. Der Rock allein ist Stufe 2 von 5, leicht: gerade Nähte und Gummiband.', who='Dressmaking Amóre auf YouTube'),
  fabric=dict(h='Die Stoffe', lead='Drei Stoffe: ein fester für das Top außen, ein dünnes Futter innen und ein leichter für den Rock.',
              rows=[('Top', 'Ein fester Webstoff, der sich nicht dehnt: Baumwollsatin, Brokat oder Leinen. Er muss die Form des Tops halten.'),
                    ('Gewicht', 'Mittel: etwa 150 bis 250 g pro Quadratmeter. Die Einlage auf der linken Seite macht ihn fester.'),
                    ('Lieber nicht', 'Dehnbare Strickstoffe wie Jersey: Ein trägerloses Top würde rutschen. Dünne, rutschige Stoffe wie Chiffon oder Satin, und dicke wie Mantelstoff: Sieben Nähte und die Besätze werden zu dick.'),
                    ('Test', 'Zieh ihn quer und längs: Er soll nicht nachgeben. Drück eine Ecke in der Hand zusammen und lass los: Sie soll mit wenig Falten zurückspringen.'),
                    ('Futter', 'Ein dünner, glatter Webstoff, der sich nicht dehnt: Baumwollbatist oder Baumwollvoile, oder Viskosefutter.'),
                    ('Rock', 'Ein leichter, fließender Webstoff: Baumwollvoile oder Batist, Viskose oder Seide. Er hat kein Futter: Halt ihn über deine Hand, du sollst sie nicht klar sehen.')],
              amounts=['Top: Stoff', 'Top: Futter', 'Rock', 'Rock, im Bruch geschnitten'],
              extra=[('Einlage', 'Gewebte Bügeleinlage, so viel wie Stoff für das Top: {f140} oder {f150}. Du bügelst sie vor dem Zuschneiden auf den ganzen Stoff.'),
                     ('Formband', 'Schräg geschnittenes Formband zum Aufbügeln, 1,3 cm breit: {tape}. Dazu zwei Streifen Einlage, 3 × 40 cm, für den Reißverschluss.'),
                     ('Reißverschluss', 'Ein nahtverdeckter Reißverschluss, 40 cm, in der Farbe des Stoffs, und ein Nahtverdeckt-Fuß für deine Maschine.'),
                     ('Silikon', 'Silikon-Gummiband, 1,5 bis 2,5 cm breit: {sil}. Es hält das Top auf der Haut.'),
                     ('Gummiband', 'Für den Rock: Gummiband, 2,5 cm breit, {el}.'), ('Kleinkram', 'Ein Haken mit Öse, und Garn in der Farbe jedes Stoffs.')],
              tip='Jede Menge ist das kürzeste gefundene Schnittbild auf einlagig ausgebreitetem Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Manche Teile liegen darin auf dem Kopf: Das passt für einfarbige Stoffe und Streumuster, nicht für Drucke mit oben und unten.'),
  credit=dict(h='Woher es kommt', lines=['Das Petal-Top und der Bloom-Rock sind Entwürfe von Dressmaking Amóre. Sie verkauft beide Schnitte in allen Größen, mit ihrer eigenen Anleitung, in {shop}.',
              'Ihr Video zeigt die Teile des Tops und wie sie es näht: {video}. Ein Short zeigt den Rock: {short}.',
              'Diese Anleitung und meine zwei PDFs sind nicht ihr Schnitt. Ich habe die Formen in meiner Größe nach dem gezeichnet, was das Video und ihre Shopseite zeigen. Die Zeichnungen und die Worte sind meine eigenen.'],
              tip='Für eine andere Größe oder ihr ganzes Heft kauf ihren Schnitt.', links=('ihrem Shop', 'Petal-Top auf YouTube', 'Bloom-Rock auf YouTube')),
  pdfs=dict(h='Die zwei PDFs', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe (2 cm in der hinteren Mitte des Tops, für den Reißverschluss). Tipp auf einen Namen, um es zu laden.',
            cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], names=('Petal-Top', 'Bloom-Rock'), pieces=('1 bis 12, und das Futter 13 bis 19', 'eine Bahn, 8-mal zugeschnitten'), lining='und {l} Futter',
            tip='Das Top hat zwei Bögen: A mit den Teilen 1 bis 7 und B mit den Besätzen 8 bis 12. Der Rock hat einen: C, eine halbe Bahn.'),
  look=dict(h='Was du nähst: das Top', lines=['Ein trägerloses, enges Top: Es hält von selbst.',
            'Sieben Teile gehen um den Körper, 1 bis 7, mit Prinzessnähten über der Brust. Unter der Taille stellen sie aus, sodass der Saum absteht wie ein Blütenblatt.',
            'Der Saum ist schräg: rechts {drop} kürzer als links. Die hintere Mitte ist {cb} lang.',
            'Ein nahtverdeckter Reißverschluss schließt den Rücken. Innen: ein Futter, Besätze an der Oberkante und am Saum, und ein Silikonband, das auf der Haut hält.']),
  pieces=dict(h='Das Top: 12 Teile aus Stoff', names=['Hintere Mitte, rechts', 'Seitenteil hinten, rechts', 'Seitenteil vorn, rechts', 'Vordere Mitte', 'Seitenteil vorn, links', 'Seitenteil hinten, links', 'Hintere Mitte, links',
              'Oberer Besatz hinten', 'Oberer Besatz vorn', 'Saumbesatz hinten, rechts', 'Saumbesatz vorn', 'Saumbesatz hinten, links'],
              cut=['1, Druck nach oben'] * 7 + ['2: 1 mit Druck nach oben, 1 mit Druck nach unten', '1, beliebige Seite oben', '1, Druck nach unten', '1, Druck nach unten', '1, Druck nach unten'],
              tip='Miss jedes Papierteil, wenn es geklebt ist: quer an der breitesten Stelle und von oben nach unten. Weicht es mehr als 3 mm von der Tabelle ab, wurden die Seiten nicht in 100 % gedruckt.'),
  lpieces=dict(h='Das Futter: 7 Teile', cut='1, Druck nach unten',
               tip='Die Teile 13 bis 19 sind die Teile 1 bis 7 ohne ihr oberes und ihr unteres Stück: Falte das Papier an den zwei roten gepunkteten Linien um, oder zeichne das Stück dazwischen ab. Der Rest sind die Besätze.'),
  words=dict(h='Wörter, die vorkommen', words=G.WORDS),
  words2=dict(h='Wörter für dieses Top und diesen Rock', words=[('Futter', 'Eine zweite, dünne Lage innen im Top. Es verdeckt die Nähte und ist weich auf der Haut.'),
              ('Besatz', 'Ein Streifen aus dem Außenstoff, innen an einer Kante angenäht, hier an der Oberkante und am Saum. Er macht die Kante sauber: Innen siehst du den Stoff, nicht das Futter.'),
              ('Prinzessnaht', 'Eine lange, runde Naht über der Brust, von der Oberkante bis zum Saum. Sie formt das Top um den Körper.'),
              ('Nahtverdeckter Reißverschluss', 'Ein Reißverschluss, dessen Zähnchen in der Naht verschwinden. Außen siehst du nur eine Naht.'),
              ('Formband', 'Ein schmales Band mit Kleber auf einer Seite. Aufgebügelt verhindert es, dass eine Kante sich dehnt.'),
              ('Einknipsen', 'Kleine Schnitte in die Nahtzugabe, fast bis zu den Stichen, nie hindurch, damit eine runde Naht flach liegt.'),
              ('Druck nach oben', 'Das Papierteil liegt mit dem Druck oben. Druck nach unten: Dreh das Papier erst um, dann schneidest du das Spiegelbild.'),
              ('Tunnel', 'Ein Stoffkanal oben am Rock. Darin läuft das Gummiband.'),
              ('Französische Naht', 'Eine Naht, zweimal genäht: erst links auf links, dann rechts auf rechts. Die Schnittkanten sind danach in der Naht eingeschlossen.'),
              ('Schräg', 'Nicht im Fadenlauf: Eine schräge Kante dehnt sich und gibt beim Hängen etwas nach.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit Normalfuß, Nahtverdeckt-Fuß und Reißverschlussfuß.', 'Stoffschere, Papierschere, und eine kleine spitze Schere für Knipser und zum Einknipsen.',
             'Stecknadeln, ein Maßband, ein langes Lineal, und Schneiderkreide oder ein auswaschbarer Stift.',
             'Ein Bügeleisen, ein Bügelbrett und ein Bügeltuch: Ein Baumwoll-Geschirrtuch geht. Ein Bügelkissen: ein festes, rundes Kissen zum Bügeln runder Nähte.',
             'Backpapier für das Silikonband, eine Sicherheitsnadel für das Gummiband des Rocks, eine Handnähnadel und ein Nahttrenner.',
             'Ein Drucker und Klebeband für die PDFs, und ein großer Bogen Papier, um die Rockbahn abzuzeichnen.']),
  print=dict(h='PDFs drucken und kleben', lines=['Druck Seite 1 in 100 % oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: Es muss genau 5 cm groß sein.',
             'Wenn ja, druck den Rest genauso. Top: Die Seiten 6 bis 26 sind Bogen A, die Teile 1 bis 7, und die Seiten 27 bis 34 Bogen B, die Besätze. Rock: Die Seiten 6 bis 12 sind Bogen C.',
             'Seite 3 jedes PDFs hat eine Karte seiner Bögen. Leg die Seiten so aus. Ein Strich auf der Karte ist eine leere Seite, die nicht gedruckt wird.',
             'Schneide die Ränder mit „cut here“ (hier schneiden) genau an der dünnen Rahmenlinie ab. Leg jede Schnittkante auf die Rahmenlinie der nächsten Seite, so dass die zwei Hälften jeder nummerierten Raute zusammenpassen, und kleb.',
             'Dann schneide die Papierteile an der durchgezogenen Außenlinie aus.']),
  fit=dict(h='Wie es sitzt', lines=['Brust: 0,5 cm mehr als mein Maß, wie im Original. Ohne Zugabe: Ein trägerloses Top muss von selbst halten.', 'Unter der Brust: eng, wie ein BH-Band.',
           'Taille: 3 cm mehr als meine. Die Designerin gibt 2 zu: 1 mehr lässt Platz zum Sitzen und Essen.', 'Hüften: 13 cm mehr als meine. Die Designerin gibt 12 zu: Das macht das Blütenblatt.',
           'Oberkante: vorn {front} über der Brustlinie, an den Seiten {side}, in der hinteren Mitte auf ihrer Höhe.'],
           tip='Näh zuerst ein Probetop aus billigem Stoff, ohne Futter, und steck den Reißverschluss zu. Es hält nur, wenn es eng sitzt: Nimm an den Prinzessnähten ein oder gib zu.'),
  inter=dict(h='Die Einlage aufbügeln', lines=['Wasch, trockne und bügle zuerst den Stoff und das Futter: Beim ersten Mal laufen sie ein.',
             'Nur der Stoff für das Top bekommt Einlage, der ganze, vor dem Zuschneiden. Nicht das Futter, nicht der Rock.',
             'Leg den Stoff mit der rechten Seite nach unten aufs Bügelbrett. Leg die Einlage darauf, Klebeseite nach unten: Die Klebeseite fühlt sich rau an oder glänzt.',
             'Bügeltuch drauf. Drück jede Stelle etwa 10 Sekunden, dann heb das Eisen an und setz es weiter. Nicht schieben.', 'Lass ihn flach liegend abkühlen, bevor du ihn bewegst.'],
             tip='Probier es zuerst an einer Ecke: Der Stoff darf nicht einlaufen und keine Blasen werfen. Halte dich an Hitze und Zeit auf dem Etikett der Einlage.'),
  open=dict(h='Einlagig ausbreiten', lines=['Falte den Stoff nicht. Die zwei Seiten des Tops sind nicht gleich, also wird jedes Teil einzeln aus einer Lage geschnitten.',
            'Leg ihn auf einen großen Tisch oder einen sauberen Boden, rechte Seite oben, die Einlage unten.',
            'Die Webkanten laufen an beiden langen Seiten. Nenn eine A und die andere B: Die Tabellen messen quer von A.',
            'Die Schnittkante ist da, wo der Laden geschnitten hat. Schneide sie zuerst gerade, im rechten Winkel zu den Webkanten: Die Tabellen messen von dort.']),
  cut140=dict(h='Top, Stoff 140 cm breit: wo jedes Teil liegt', lines=['Einlagig, rechte Seite oben. Die Teile brauchen {L} der Länge: kauf {B}.',
              'Leg ihn wie im Bild: die Schnittkante von dir weg, Webkante A links. Die Zahlen an A sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang Webkante A, und quer von A. Leg die nächste Kante des Teils dorthin.',
              'Gelb: Druck nach unten, also dreh das Papier um. „Oben“ ist die Kante mit top edge (Oberkante), bei den Saumbesätzen 10, 11 und 12 die mit to the lining (zum Futter).'],
              tip='Die Besätze 8 bis 12 liegen leicht schräg, ihr Fadenlaufpfeil entlang der Webkante: Deshalb ist ihre Größe in der Tabelle größer als das Papier. Teil 8 wird zweimal geschnitten.'),
  cut150=dict(h='Top, Stoff 150 cm breit: wo jedes Teil liegt', lines=['Einlagig, rechte Seite oben. Die Teile brauchen {L} der Länge: kauf {B}.',
              'Leg ihn wie im Bild: die Schnittkante von dir weg, Webkante A links.',
              'Tabelle: Miss von der Schnittkante entlang A, und quer von A. Manche Teile liegen anders als bei 140 cm: Folg dieser Tabelle.',
              'Gelb: Druck nach unten. „Oben“ wie auf der Seite davor.'],
              tip='Prüf jeden Fadenlaufpfeil: Miss von beiden Enden bis zu Webkante A. Beide Maße müssen gleich sein.'),
  lining=dict(h='Das Futter: wo jedes Teil liegt', lines=['Futter 140 oder 150 cm breit, einlagig, rechte Seite oben. Keine Einlage. Die Teile brauchen {L}: kauf {B}.',
              'Jedes Teil liegt mit dem Druck nach unten: Dreh das Papier um. Dann ist das Futter das Spiegelbild des Außenteils, wie es sein muss.',
              'Leg es wie im Bild: die Schnittkante von dir weg, Webkante A links. Tabelle: von der Schnittkante entlang A, und quer von A.',
              'Bei 150 cm sind die Plätze dieselben: An Webkante B bleiben 10 cm mehr übrig.'],
              tip='Falte zuerst das Papier der Teile 1 bis 7 an beiden gepunkteten Linien um, oder zeichne das Stück dazwischen ab.'),
  mark=dict(h='Zuschneiden und markieren', lines=['Steck das Papier fest und schneide an der durchgezogenen Linie, mit langen ruhigen Schnitten. Das Futter: entlang der umgefalteten Papierkante.',
            'Schneide jeden Knipser 3 mm ein, nicht tiefer. Zwei Knipser nebeneinander markieren die Brust.',
            'Mit Kreide auf der linken Seite: Markier die Punkte, wo eine Naht auf einen Besatz trifft, und den Knipser zip ends (Ende des Reißverschlusses) an 1 und 7.',
            'Schneide zwei Streifen Einlage zu, 3 × 40 cm, für den Reißverschluss.', 'Lass das Papier an jedem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist.']),
  sew1=dict(h='Bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, in der hinteren Mitte 2 cm: Folg den Linien auf der Stichplatte.',
            'Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor, damit sie nicht aufgeht.',
            'Steck alle 5 cm quer zur Nahtlinie, und zieh jede Nadel heraus, kurz bevor die Nähnadel sie erreicht.', 'Bügle jede Naht gleich nach dem Nähen, vor dem nächsten Schritt.'],
            tip='Rechts auf rechts: Die zwei schönen Seiten liegen aufeinander. Fast jede Naht hier fängt so an.'),
  sew2=dict(h='Formband an Oberkante und Saum', lines=['Schneide das Formband so lang wie die Oberkante jedes Teils 1 bis 7, und so lang wie sein Saum.',
            'Leg es auf die linke Seite, Klebeseite nach unten, entlang der Oberkante, so dass es die Nählinie 1,5 cm von der Kante bedeckt.',
            'Bügle es auf. Es ist schräg geschnitten und folgt deshalb den Rundungen.', 'Genauso am Saum jedes Teils.',
            'Dann bügle einen Streifen Einlage, 3 × 40 cm, auf die linke Seite von 1 und von 7, entlang der hinteren Mitte, von der Oberkante nach unten.'],
            tip='Das Band verhindert, dass Oberkante und Saum sich dehnen, beim Nähen und beim Tragen.'),
  sew3=dict(h='Die erste Naht: 1 und 2', lines=['Leg Teil 2 auf Teil 1, rechts auf rechts. Die Kanten, die zusammengehören, liegen bündig: Auf dem Papier steht bei 1 joins 2 (an 2).',
            'Steck zuerst die Oberkanten, dann Knipser auf Knipser, dann alle 5 cm dazwischen.',
            'Näh von der Oberkante bis zum Saum, 1,5 cm von der Kante. Die Naht ist rund: Näh langsam und halt die zwei Kanten zusammen.',
            'Klapp sie auf: 1 und 2 sind jetzt ein breiteres Teil mit einer Naht darin.']),
  sew4=dict(h='Alle sieben Teile', lines=['Näh 3 genauso an 2, dann 4 an 3, 5 an 4, 6 an 5 und 7 an 6. Immer rechts auf rechts, Knipser auf Knipser.',
            'Zwei Knipser nebeneinander markieren die Brust: Leg sie genau aufeinander.',
            'Jetzt ist das Außenteil ein langes Stück, 1 an einem Ende und 7 am anderen. Die hintere Mitte, zwischen 7 und 1, bleibt für den Reißverschluss offen.'],
            tip='1, 2, 6 und 7 sind der Rücken, 3, 4 und 5 das Vorderteil, wie im Bild.'),
  sew5=dict(h='Außenteil bügeln und einknipsen', lines=['Leg jede Naht über das Bügelkissen, linke Seite oben, und bügle sie auseinander: eine Zugabe zu jeder Seite. Form dabei die Rundung.',
            'Knapp über und knapp unter den Brustknipsern die Zugabe einknipsen: kleine Schnitte, fast bis zu den Stichen, nie hindurch.',
            'So kann sich die Rundung öffnen, und die Cups liegen rund.', 'Dreh es um. Von rechts sollen die Nähte glatt aussehen, ohne kleine Falten.']),
  sew6=dict(h='Das Futter', lines=['Näh das Futter genauso: 14 an 13, 15 an 14, und so weiter bis 19. Rechts auf rechts, Knipser auf Knipser.',
            'Bügle die Nähte auseinander und knips an der Brust ein, wie außen.', 'Die hintere Mitte, zwischen 19 und 13, bleibt offen.',
            'Das Futter ist das Spiegelbild des Außenteils: Im Top liegen seine Nähte auf den Nähten außen.'],
            tip='Spar dir Zeit: In der Seitennaht zwischen 17 und 18 lass in der Mitte 15 cm offen. Diese Öffnung brauchst du später, um das Top zu wenden.'),
  sew7=dict(h='Der Reißverschluss: erste Seite', lines=['Zeichne die Reißverschlusslinie auf die rechte Seite von 1 und von 7, 2 cm von der hinteren Mitte.',
            'Öffne den Reißverschluss. Bügle die Zähnchen von hinten mit lauwarmem Eisen flach, damit sie sich aufrollen.',
            'Leg eine Seite mit der Vorderseite nach unten auf die rechte Seite von 1, die Zähnchen auf der Linie. Die Zähnchen beginnen knapp unter der Nählinie der Oberkante, 1,5 cm tiefer.',
            'Steck bis zum Knipser zip ends. Mit dem Nahtverdeckt-Fuß direkt in der Rille neben den Zähnchen nähen, von oben bis zum Knipser.'],
            tip='Langsam nähen. Klettert der Fuß auf die Zähnchen, halt an, heb ihn an und fang dort neu an.'),
  sew8=dict(h='Der Reißverschluss: zweite Seite', lines=['Schließ den Reißverschluss. Leg 7 neben 1, Oberkanten gleich hoch, und markier auf dem freien Band, wo die Oberkante von 7 ankommt.',
            'Öffne ihn. Leg die freie Seite mit der Vorderseite nach unten auf die rechte Seite von 7, die Zähnchen auf ihrer Linie, die Markierung an der Oberkante.',
            'Steck und näh sie genauso, von oben bis zum Knipser zip ends.',
            'Schließ ihn: Die Oberkanten von 1 und 7 müssen gleich hoch sein. Ist der Reißverschluss länger als das Top, lass ihn so: Du kürzt ihn, wenn die Oberkante genäht ist.']),
  sew9=dict(h='Die hintere Mitte schließen', lines=['Wechsel zum Reißverschlussfuß. Zieh das untere Ende des Reißverschlusses zur Seite.',
            'Steck 1 und 7 unter dem Reißverschluss rechts auf rechts, vom Knipser zip ends bis zum Saum.',
            'Näh von knapp über dem Ende der Reißverschlussnaht, knapp außen daneben, bis zum Saum, 2 cm von der Kante.',
            'Bügle die Naht auseinander. Von außen soll der Reißverschluss in der Naht verschwinden. Das Außenteil ist jetzt ein Ring.']),
  sew10=dict(h='Die Besätze zusammennähen', lines=['Oberer Besatz: Näh an jedes Ende von 9 eine 8, rechts auf rechts, 1,5 cm. Welche 8 an welches Ende kommt, siehst du, wenn du sie an die Oberkante des Futters legst.',
             'Saumbesatz: Näh 10 an ein Ende von 11 und 12 an das andere, genauso. Leg sie an die Unterkante des Futters, um zu sehen, welches Ende wohin passt.',
             'Bügle die Nähte auseinander. Jeder Besatz ist jetzt ein langer, gebogener Streifen.'],
             tip='Das sind die Seitennähte: Sie kommen auf die Seitennähte des Futters.'),
  sew11=dict(h='Die Besätze ans Futter', lines=['Oberer Besatz: Leg ihn an die Oberkante des Futters, rechts auf rechts, seine Seitennähte auf die Seitennähte des Futters und die Punkte auf die Nähte.',
             'Steck die ganze Kante und näh 1,5 cm.', 'Saumbesatz: Näh ihn genauso an die Unterkante des Futters.',
             'Bügle beide Nähte zum Futter. Jetzt sind Futter und Besätze das Innenteil des Tops, so hoch wie das Außenteil.']),
  sew12=dict(h='Die Oberkante', lines=['Leg das Innenteil rechts auf rechts auf das Außenteil, den oberen Besatz auf die Oberkante außen.',
             'Leg die Seitennähte und die Prinzessnähte aufeinander, und die zwei Enden am Reißverschluss. Steck die ganze Kante.',
             'Näh die Oberkante von der Besatzseite, 1,5 cm, von einem Ende am Reißverschluss bis zum anderen.',
             'Prüf, dass die zwei Enden am Reißverschluss gleich hoch sind. Ist der Reißverschluss zu lang, kürz ihn jetzt oben.']),
  sew13=dict(h='Das Silikonband', lines=['Bügle die Nahtzugabe der Oberkante zum Besatz.',
             'Leg das Silikonband auf die rechte Seite des Besatzes, 2 mm von der Naht, die ganze Länge entlang.',
             'Deck es mit Backpapier ab, damit der Fuß nicht klebt. Näh an beiden Kanten des Bandes, durch das Papier, ohne das Band zu dehnen.', 'Reiß das Papier ab.'],
             tip='Beim Tragen liegt das Band auf der Haut: Es haftet und hält das Top oben.'),
  sew14=dict(h='Das Futter am Reißverschluss', lines=['Steck in der hinteren Mitte die Kante des Futters an das Reißverschlussband, auf jeder Seite, von der Oberkante bis zum Knipser zip ends.',
             'Näh sie mit dem Reißverschlussfuß fest, nah an der Reißverschlussnaht.',
             'Näh oben am Reißverschluss innen einen Haken mit Öse von Hand an: den Haken auf eine Seite, die Öse auf die andere.',
             'Schließ den Reißverschluss und prüf, dass das Futter nicht hineingerät.']),
  sew15=dict(h='Das Futter schließen', lines=['Steck unter dem Reißverschluss die hintere Mitte des Futters rechts auf rechts.',
             'Näh sie 2 cm von der Kante zu, aber lass neben dem Ende des Reißverschlusses 5 cm frei.',
             'In einer Seitennaht des Futters, zwischen 17 und 18, öffne 15 cm in der Mitte: Trenn sie auf, oder lass sie so, wenn du sie schon vorher offen gelassen hast.',
             'Durch diese Öffnung wendest du das Top am Ende.']),
  sew16=dict(h='Der Saum', lines=['Leg den Saumbesatz rechts auf rechts auf den Saum des Außenteils, Seitennaht auf Seitennaht.',
             'Die Kante des Besatzes liegt 2 mm über der Kante außen. Steck rundherum.',
             'Näh rundherum von der Besatzseite, mitten durch das Formband.',
             'Schneide die Zugabe an den Ecken schräg ab, nah an den Stichen, ohne sie zu schneiden.']),
  sew17=dict(h='Wenden und fertig machen', lines=['Wende das Top durch die 15 cm lange Öffnung im Futter auf rechts.',
             'Unterstopp die Besätze: Klapp jeden auf und näh die Nahtzugabe 3 mm neben der Naht darauf fest, so weit rundherum wie möglich.',
             'Bügle Oberkante und Saum von beiden Seiten, die Naht genau an der Kante.',
             'Schließ die Öffnung im Futter von Hand mit kleinen Stichen, oder mit der Maschine 2 mm von der Kante. Fertig!']),
  skirt=dict(h='Der Bloom-Rock', lines=['Acht gleiche Bahnen werden von der Taille zum Saum weiter. Ein Gummiband in einem Tunnel oben rafft die Taille.',
             'Jede Bahn ist oben {top} und am Saum {hem} breit, mit Nahtzugaben. Sie ist {len} lang ab der Taille, wie die lange Version der Designerin mit 100 cm.',
             'Vor dem Gummiband ist die Taille viel weiter als meine, wie im Original. Der Saum misst {round} rundherum.',
             'Kein Futter und kein Reißverschluss: Stufe 2 von 5, leicht. Ein gutes erstes Kleidungsstück.']),
  skpieces=dict(h='Der Rock: 1 Teil', names=['Rockbahn, halb: Bogen C', 'Rockbahn, ganz'], cut=['Zweimal abzeichnen, oder an einen Bruch legen', '8'],
                tip='Es ist Teil 1 im PDF des Rocks: nicht mit Teil 1 des Tops verwechseln. Die Linie FOLD auf Bogen C ist die Mitte der Bahn: Schneide nie an ihr entlang.'),
  cutskirt=dict(h='Der Rock: zwei Wege zum Zuschneiden', lines=['Bogen C ist eine halbe Bahn. Es gibt zwei Wege zu den 8 ganzen Bahnen.',
                '1. Ohne Bruch, {L}: Zeichne zuerst eine ganze Bahn auf Papier ab. Dann leg den Stoff einlagig aus und schneide 8 zu, jede zweite auf dem Kopf: Drei passen nebeneinander.',
                '2. Im Bruch, {F}, ohne Abzeichnen: Falte den Stoff so, dass sich beide Webkanten in der Mitte treffen, und schneide 4 Bahnen an jedem Bruch.',
                'Weg 1 braucht weniger Stoff, Weg 2 weniger Papier. Die nächsten Seiten zeigen beide.']),
  sktrace=dict(h='Weg 1: eine ganze Bahn aus Papier', lines=['Leg Bogen C auf einen großen Bogen Papier und zeichne rundherum.',
               'Dreh Bogen C an seiner Linie FOLD um, wie eine Buchseite, und zeichne um die andere Hälfte. Die Linie FOLD bleibt genau an derselben Stelle.',
               'Schneide die ganze Bahn aus: oben {top}, am Saum {hem} breit.', 'Zeichne den Fadenlaufpfeil entlang der Linie FOLD ein, und schreib 1 und Taille darauf.']),
  sk140=dict(h='Rock, Weg 1, Stoff 140 cm breit: wo jede Bahn liegt', lines=['Einlagig, rechte Seite oben. Die 8 Bahnen brauchen {L} der Länge: kauf {B}.',
             'Leg ihn wie im Bild: die Schnittkante links, Webkante A vor dir. Die Zahlen an A sind cm von der Schnittkante.',
             'Tabelle: Miss von der Schnittkante entlang Webkante A, und quer von A. Leg die nächste Kante der Bahn dorthin.',
             'Quer über den Stoff liegt jede zweite Bahn auf dem Kopf, die Taille weg von der Schnittkante: So greifen sie ineinander.'],
             tip='Eine ganze Bahn ist auf beiden Seiten gleich, also ist es egal, welche Seite des Papiers oben liegt.'),
  sk150=dict(h='Rock, Weg 1, Stoff 150 cm breit: wo jede Bahn liegt', lines=['Einlagig, rechte Seite oben. Die 8 Bahnen brauchen {L} der Länge: kauf {B}, wie bei 140 cm.',
             'Leg ihn wie im Bild: die Schnittkante links, Webkante A vor dir.',
             'Tabelle: von der Schnittkante entlang A, und quer von A. Eine Bahn liegt anders als bei 140 cm: Folg dieser Tabelle.',
             'Prüf jeden Fadenlaufpfeil: Miss von beiden Enden bis zu Webkante A. Beide Maße müssen gleich sein.']),
  skfold=dict(h='Rock, Weg 2: im Bruch', lines=['Falte den Stoff so, dass sich beide Webkanten in der Mitte treffen, rechte Seite innen. Jetzt hat er zwei Brüche, einen auf jeder Seite.',
              'Leg die Linie FOLD von Bogen C genau an einen Bruch. Dort nicht schneiden. Schneide 4 Bahnen an diesem Bruch zu, eine nach der anderen, dann 4 am anderen.',
              'Sie brauchen {F} der Länge, bei 140 oder 150 cm: kauf {B}. Tabelle: von der Schnittkante entlang des Bruchs. „Oben“ ist die Taille.',
              'Klapp jede Bahn auf: Sie ist eine ganze Bahn.']),
  skcut=dict(h='Den Rock zuschneiden', lines=['Steck das Papier alle 15 cm fest und schneide an der durchgezogenen Linie, mit langen ruhigen Schnitten.',
             'Halte den Fadenlaufpfeil parallel zur Webkante oder zum Bruch: Miss von beiden Enden, beide Maße müssen gleich sein.',
             'Markier mit Kreide auf der linken Seite die Taille jeder Bahn: Es ist das schmale Ende.', 'Leg die 8 Bahnen aufeinander, Taille auf Taille.']),
  sk1=dict(h='Bevor du den Rock nähst', lines=['Derselbe Geradstich, Länge 2,5, 1,5 cm von der Kante.',
           'Die langen Seiten der Bahnen sind schräg: Sie dehnen sich leicht. Fass sie sanft an und zieh nicht daran.',
           'Versäubere jetzt beide langen Seiten jeder Bahn mit Zickzack, bevor du sie zusammennähst, damit sie nicht fransen.',
           'Franst der Stoff stark, näh stattdessen französische Nähte: Sie schließen die Schnittkanten in der Naht ein.']),
  sk2=dict(h='Die Bahnen zusammennähen', lines=['Leg zwei Bahnen rechts auf rechts, Taille auf Taille, die langen Seiten bündig. Alle 10 cm stecken.', 'Näh von der Taille bis zum Saum.',
           'Näh die nächste Bahn genauso an, und so weiter, bis alle 8 in einer Reihe sind.', 'Näh die letzte Bahn an die erste: Der Rock ist ein Ring.', 'Bügle die Nähte zu einer Seite.']),
  sk3=dict(h='Der Tunnel', lines=['Wende den Rock auf links. An der Taille 1 cm zur linken Seite umbügeln.', 'Noch 3 cm nach unten umschlagen und wieder bügeln. Rundherum stecken.',
           'Knapp an der unteren Bruchkante rundherum nähen, aber 4 cm offen lassen, für das Gummiband.', 'Von außen siehst du eine Stichreihe, etwa 3 cm unter der Oberkante.']),
  sk4=dict(h='Das Gummiband', lines=['Schneide das 2,5 cm breite Gummiband zu: meine Taille minus 3 cm, plus 2 cm zum Überlappen.',
           'Steck eine Sicherheitsnadel an ein Ende und schieb sie durch den Tunnel, einmal rundherum. Steck das andere Ende am Rock fest, damit es nicht hineinrutscht.',
           'Leg die zwei Enden 2 cm übereinander, steck sie und probier den Rock an. Dann näh die Enden mit einem Viereck aus Stichen zusammen.',
           'Näh die 4 cm lange Öffnung zu, knapp an der Bruchkante, und halt dabei die Taille flach.']),
  sk5=dict(h='Den Saum ausgleichen', lines=['Häng den Rock einen Tag auf einen Bügel: Die Seiten der Bahnen sind schräg und geben etwas nach.',
           'Zieh ihn an, mit den Schuhen, die du tragen wirst. Bitte jemanden, alle 10 cm eine Nadel unten einzustecken, alle gleich hoch vom Boden: Dort kommt der fertige Saum hin.',
           'Zieh ihn aus und leg ihn flach. Schneide die Kante rundherum 1,5 cm unter den Nadeln ab: Das ist für den Umschlag.']),
  sk6=dict(h='Der Saum', lines=['Schlag die Kante 0,5 cm zur linken Seite um und bügle. Schlag sie noch 1 cm um und bügle wieder.',
           'Alle 10 cm stecken. Der Saum ist weit und rund: Leg ihn sanft ein, ohne kleine Falten.', 'Näh knapp an der oberen Bruchkante rundherum, von der linken Seite.', 'Bügle den ganzen Rock. Fertig!']))
}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t['lines']])

def cover(t):
    return G.cover(t, outfit_svg(t['h'], 'cov'), G.embed('youtube', VIDEO_ID, t['h']), a_(VIDEO, t['who']), LEVEL, t['level'])

def slides():
    t = X; p = t['pdfs']; f = t['fabric']; lk = t['credit']['links']; ps = t['pieces']; lp = t['lpieces']; sp = t['skpieces']
    amounts = list(zip(f['amounts'], (B['top140'], B['lining140'], B['skirt140'], NUM['fold']), (B['top150'], B['lining150'], B['skirt150'], NUM['fold'])))
    extra = [(a, b.format(f140=mm(B['top140']), f150=mm(B['top150']), tape=mm(NUM['tape']), sil=mm(NUM['sil']), el=mm(ELASTIC))) for a, b in f['extra']]
    pdfs = table('pdfs', p, p['cols'], [[f'<a href="{up}{PDF[0]}" download>{p["names"][0]}</a>', str(NUM['pages_top']), p['pieces'][0], f'{mm(B["top140"])} / {mm(B["top150"])}, ' + p['lining'].format(l=mm(B['lining140']))],
                                       [f'<a href="{up}{PDF[1]}" download>{p["names"][1]}</a>', str(NUM['pages_skirt']), p['pieces'][1], f'{mm(B["skirt140"])} / {mm(B["skirt150"])}']])
    prow = [(str(i + 1), n, c, G.size(SHAPES[str(i + 1)])) for i, (n, c) in enumerate(zip(ps['names'], ps['cut']))]
    lrow = [(str(i + 13), f'{ps["names"][i]} ({W["paper"].format(k=i + 1)})', lp['cut'], G.size(SHAPES[str(i + 13)])) for i in range(7)]
    srow = [('1', sp['names'][0], sp['cut'][0], G.size(HALF)), ('1', sp['names'][1], sp['cut'][1], G.size(WHOLE))]
    sk = dict(top=cm(NUM['sk_top']), hem=cm(NUM['sk_hem']))
    fl = fold_layout(); F = f'{fmt(NUM["foldlen"] / 100, 2)} m'
    return [cover(t['cover']), fabric_slide('fabric', f, f['rows'], amounts, extra),
            slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), video=a_(VIDEO, lk[1]), short=a_(SHORT, lk[2]))), pdfs,
            slide('look', fill(t['look'], drop=cm(NUM['drop']), cb=cm(NUM['cb'])), outfit_svg(t['look']['h'])),
            G.pieces_slide('pieces', ps, prow, pieces_svg(ps['h'])), G.pieces_slide('lpieces', lp, lrow, lining_svg(lp['h'])),
            G.words_slide('words', t['words']), G.words_slide('words2', t['words2']), slide('tools', t['tools']), slide('print', t['print']),
            slide('fit', fill(t['fit'], front=cm(NUM['front_above']), side=cm(NUM['side_above']))),
            slide('inter', t['inter']), slide('open', t['open'], flat_svg(t['open']['h'])),
            where('cut140', 'top140', t['cut140'], B['top140'], L=LEN_('top140'), B=mm(B['top140'])),
            where('cut150', 'top150', t['cut150'], B['top150'], L=LEN_('top150'), B=mm(B['top150'])),
            where('lining', 'lining140', t['lining'], B['lining140'], L=LEN_('lining140'), B=mm(B['lining140'])),
            slide('mark', t['mark'])] + [
            slide(f'sew{i}', t[f'sew{i}'], outfit_svg(t[f'sew{i}']['h']) if i == 4 else None) for i in range(1, 18)] + [
            slide('skirt', fill(t['skirt'], len=cm(NUM['sk_len']), round=mm(NUM['sk_hemround'] / 100), **sk), panel_svg(t['skirt']['h'])),
            G.pieces_slide('skpieces', sp, srow, half_svg(sp['h'])),
            slide('cutskirt', fill(t['cutskirt'], L=mm(B['skirt140']), F=mm(NUM['fold'])), two_ways(t['cutskirt']['h'], mm(B['skirt140']), mm(NUM['fold'])), 'wide'),
            slide('sktrace', fill(t['sktrace'], **sk), panel_svg(t['sktrace']['h'], True)),
            where('sk140', 'skirt140', t['sk140'], B['skirt140'], False, L=LEN_('skirt140'), B=mm(B['skirt140'])),
            where('sk150', 'skirt150', t['sk150'], B['skirt150'], False, L=LEN_('skirt150'), B=mm(B['skirt150'])),
            where_html('skfold', fill(t['skfold'], F=F, B=mm(NUM['fold'])), fold_svg(t['skfold']['h']), G.where_rows(fl), G.K['cols'], True),
            slide('skcut', t['skcut'])] + [slide(f'sk{i}', t[f'sk{i}']) for i in range(1, 7)]

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.way{margin:0}.way+.way{margin-top:.5em}.way figcaption{font-weight:600;color:#333}
.lays .way svg.lay{max-height:calc((100dvh - 480px) / 2);min-width:0}
.where.full .lay-wrap{margin-top:.4em}.where.full .txt{margin-top:.6em}
@media(min-width:821px){.lays.where.full svg.lay{max-height:calc(100dvh - 330px)}}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · level 4 of 5, the skirt 2 · reads aloud', 'Petal top and Bloom skirt', 'My pattern in my size for a strapless top with a slanted petal hem and a long skirt of eight panels, drafted from Dressmaking Amóre’s video. The fabrics, where each piece goes, and every step for a beginner.', 'Open the guide', ('Top (PDF)', 'Skirt (PDF)')),
         'it': ('Cartamodello e guida · livello 4 su 5, la gonna 2 · si legge ad alta voce', 'Top Petal e gonna Bloom', 'Il mio cartamodello nella mia taglia per un top senza spalline con l’orlo a petalo obliquo e una gonna lunga di otto teli, ricavato dal video di Dressmaking Amóre. Le stoffe, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', ('Top (PDF)', 'Gonna (PDF)')),
         'de': ('Schnitt und Anleitung · Stufe 4 von 5, der Rock 2 · liest sich vor', 'Petal-Top und Bloom-Rock', 'Mein Schnitt in meiner Größe für ein trägerloses Top mit schrägem Blütenblatt-Saum und einen langen Rock aus acht Bahnen, nach dem Video von Dressmaking Amóre. Die Stoffe, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', ('Oberteil (PDF)', 'Rock (PDF)'))}[lang]
    u = f'{up_}petal/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo petal" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("youtube", VIDEO_ID, "Dressmaking Amóre", lang, "50% 50%")}{outfit_svg(T[1], "cardpic")}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a>' + ''.join(f'<a href="{up_}petal/{f}" download>{t}</a>' for f, t in zip(PDF, T[4])) + '</p></div></li>')

def build():
    t = X; S = slides()
    assert [re.search(r'id="([^"]+)"', s_).group(1) for s_ in S] == IDS
    heads = [re.search(r'<h[12][^>]*>(.*?)</h[12]>', s_).group(1) for s_ in S]
    opts = ''.join(f'<option value="{i}">{n + 1}. {esc(html.unescape(h))}</option>' for n, (i, h) in enumerate(zip(IDS, heads)))
    langs = ''.join(f'<a href="{(up + P[l]) or "./"}" data-h="{(up + P[l]) or "./"}" hreflang="{l}" lang="{l}" aria-label="{N[l]}"{" aria-current=true" if l == L else ""}><span class="l">{N[l]}</span><span class="s">{l.upper()}</span></a>' for l in P)
    TXT = json.dumps({k: UI[k] for k in ('listen', 'pause', 'none', 'fail', 'std')} | {'title': t['title']}, ensure_ascii=False)
    home = '../' if L == 'en' else f'../../{P[L]}'
    page = f'''<!DOCTYPE html>
<html lang="{L}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t["title"]}</title>
<meta name="description" content="{esc(t["desc"])}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{esc(t["title"])}"><meta property="og:description" content="{esc(t["desc"])}"><meta property="og:image" content="https://laura-guerinoni.github.io/Sewing/preview.png"><meta property="og:url" content="{URL}{P[L]}"><meta property="og:type" content="website">
{"".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{P[l]}">' for l in P)}
<link rel="icon" href="{ICON}">{FONT}
<script>document.documentElement.classList.add('js')</script>
<style>
{rd("web.css")}
{CSS}</style>
</head>
<body>
<div class="app">
<header class="top"><a class="home" href="{home}" aria-label="{UI["home"]}" title="{UI["home"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 11.5 12 4l8.5 7.5M6 10v9.5h4.2v-5.4h3.6v5.4H18V10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></a><select id="go" aria-label="{UI["go"]}">{opts}</select><nav class="lang" aria-label="{UI["lang"]}">{langs}</nav></header>
<main>
{"".join(S)}</main>
<p id="cap" role="status"></p>
<div class="ctl"><span id="num"></span><div class="mid"><button id="back" class="nav" aria-label="{UI["back"]}">{arrow_btn("M12.5 3.5 6 10l6.5 6.5")}<span class="bt">{UI["back"]}</span></button><button id="play"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 1.5v17L18 10z" fill="currentColor"/></svg><span>{UI["listen"]}</span></button><button id="next" class="nav" aria-label="{UI["next"]}"><span class="bt">{UI["next"]}</span>{arrow_btn("M7.5 3.5 14 10l-6.5 6.5")}</button></div>
<details class="opt"><summary>{UI["opt"]}</summary><div><label for="voice">{UI["voice"]}</label><select id="voice"></select><label class="chk"><input type="checkbox" id="auto">{UI["auto"]}</label></div></details></div>
</div>
<script>window.TXT={TXT}</script>
<script>
{rd("web.js")}</script>
</body>
</html>
'''
    d = os.path.join(OUT, 'petal', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('petal', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
