"""The bow vest in my size: the PDF of my pattern, the fabric, where each piece goes, and every sewing step, written for
someone who has never sewn a vest. Builds bow-vest/ in one language: GUIDE_LANG=en|it|de python3 vest.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the fabric page, the piece sizes and the tables of
where each piece goes come from guidekit.py, which every pattern guide uses.

The vest is the Robin vest by Dressmaking Amóre, shown in her YouTube video Q69-tv0U59M; she sells the pattern in every
size. Mine was drafted in my size from what the video shows, on my own bodice block. bow-vest/vest_site.json holds what the
pictures need: the vest, the pieces of the PDF's sheets with their sewing lines, the fabric layouts a program found and the
garment numbers the text quotes. It holds no measurements. The pattern scripts and my measurements stay private: when the
pattern changes, the PDF in bow-vest/ and that file are copied in again."""
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'bow-vest', 'vest_site.json'))); NUM = D['nums']; B = NUM['buy']; PC = D['pieces']
URL = 'https://laura-guerinoni.github.io/Sewing/bow-vest/'
PDF = 'bow-vest-my-size.pdf'                                           # in bow-vest/, made by the private pattern script
YT = 'Q69-tv0U59M'; VID = f'https://www.youtube.com/watch?v={YT}'      # her video, played on the cover by YouTube
SHOP = 'https://dressmakingamore.com/products/robinpattern'           # where she sells the pattern
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE = G.INK, G.PAP, G.ROSE, G.ROSE2, G.FAB, G.RED, G.CREAM, G.MUTE, G.FACE
VLI, BODY, BOW = G.VLINE, '#f1e6e7', '#c9a3a9'                         # the light style (guidekit.py): pale fills, the bows a soft rose
EDGE, GREY = G.EDGE, G.GREY
mm = G.mm; cm = G.cm
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
TW, TL = NUM['tie']; BW, BL = NUM['bias']
TOP = 2.0                                                              # the hem is topstitched this far above its fold
W = {'en': dict(front='Front', back='Back', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half'),
                b1='cut on the bias: {bw}', b2='folded in two: {bh}', b3='sewn on the armhole, {sa} in', b4='turned inside, topstitched', out='outside', ins='inside',
                t1='{tw}', t2='edges to the middle', t3='in two again: {tq}', t4='sew the open edge', tend='one end folded in 1 cm', lie='45 degrees: its little arrows parallel to the fold'),
     'it': dict(front='Davanti', back='Dietro', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà'),
                b1='tagliata in sbieco: {bw}', b2='piegata in due: {bh}', b3='cucita sul giromanica, a {sa}', b4='girata dentro e impunturata', out='fuori', ins='dentro',
                t1='{tw}', t2='bordi al centro', t3='ancora in due: {tq}', t4='cuci il bordo aperto', tend='un capo ripiegato di 1 cm', lie='a 45 gradi: le frecce piccole parallele alla piega'),
     'de': dict(front='Vorn', back='Hinten', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'),
                b1='schräg zugeschnitten: {bw}', b2='längs gefaltet: {bh}', b3='ans Armloch genäht, {sa} breit', b4='nach innen gewendet, abgesteppt', out='außen', ins='innen',
                t1='{tw}', t2='Kanten zur Mitte', t3='nochmal halb: {tq}', t4='offene Kante nähen', tend='ein Ende 1 cm eingeschlagen', lie='schräg, 45 Grad: die kleinen Pfeile parallel zum Bruch')}[L]
W = {k: (v.format(bw=cm(BW), bh=cm(BW / 2), sa=cm(NUM['sa_arm']), tw=cm(TW), tq=cm(TW / 4)) if isinstance(v, str) and k != 'buy' else v) for k, v in W.items()}
badge = G.badge                                                        # a piece number: the number in a thin ring

# ---------- pictures, in cm
def unit(w, h):
    "how thick lines are in a picture w by h: 1 when it shows at 3.6 px a unit, as the kit's lines are made for (at most 561 by 418 px at 1280 by 800)"
    return 3.6 / min(561 / w, 418 / h)

def sew(Q, u=1, dots=True):
    "a sewing line (guidekit.py), its width and dashes times u"
    return G.sew(Q, dots, G.SEW_W * u).replace(f'"{G.SEW_D}"', f'"{1.2 * u:.2f} {.8 * u:.2f}"')

def fold(Q, u=1):
    "a fold (guidekit.py), its width and dashes times u"
    return line(Q, RED, G.FOLD_W * u, f'{2.4 * u:.2f} {1.4 * u:.2f}')

def seams(segs, u=1):
    "sewing lines: the ones that meet end to end joined into one, with a dot only at its two ends"
    segs = [list(map(tuple, q)) for q in segs]; o = []
    near = lambda a, b: math.dist(a, b) < .3
    while segs:
        c = segs.pop(0); grow = True
        while grow:
            grow = False
            for i, q in enumerate(segs):
                if near(c[-1], q[0]): c = c + q[1:]
                elif near(c[-1], q[-1]): c = c + q[::-1][1:]
                elif near(c[0], q[-1]): c = q[:-1] + c
                elif near(c[0], q[0]): c = q[::-1][:-1] + c
                else: continue
                segs.pop(i); grow = True; break
        o.append(sew(c, u))
    return ''.join(o)

def vest_svg(label, cls='pic', nums=True, only=None):
    "the vest, front and back, as page 2 of the PDF draws it, each piece that shows with its number (only='f': the front alone)"
    V = D['views']; o = []
    xs = [q[0] for l in V['lines'] for q in l['p']]; mid = (min(xs) + max(xs)) / 2          # the front view is left of mid, the back right of it
    keep = lambda P: only is None or (only == 'f') == (max(q[0] for q in P) < mid)
    for l in V['lines']:
        if not keep(l['p']): continue
        w, f = l['w'], l['fill']
        if f and abs(w - .69) < 1e-6: o.append(poly(l['p'], FACE, EDGE, .3))        # the inside of the back, through the neck
        elif f and w >= .6: o.append(poly(l['p'], BODY, EDGE, .35))                  # the vest
        elif f: o.append(poly(l['p'], BOW, EDGE, .2))                                # the bows
        elif w >= .6: o.append(line(l['p'], EDGE, .35))                             # the front edges, where they meet
        else: o.append(line(l['p'], GREY, .25))                                     # seams and darts
    for t in V['texts']:
        if only and (only == 'f') != (t['x'] < mid): continue
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + .4, W['front' if t['t'] == 'Front' else 'back'], 4.6, INK, 600))
        elif nums: o.append(badge(t['x'], t['y'] - .3, t['t'], 2.6))
    Q = [q for l in V['lines'] if keep(l['p']) for q in l['p']]
    x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 6
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def pieces_svg(label):
    "the PDF's two sheets side by side, as it lays them"
    o = []; ox = 0; hmax = 0
    for n in ('A', 'B'):
        sh = D['sheets'][n]
        for g in sh:
            T = lambda q: (q[0] + ox, q[1]); o.append(poly([T(q) for q in g['cut']], VLI if g['k'] in '45' else PAP, EDGE, .4))
            for e in g['fold']: o.append(G.fold([T(q) for q in e], .35))
            if g['dart']: o.append(line([T(q) for q in g['dart'] + g['dart'][:1]], GREY, .25))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.6 if g['k'] in '123' else 2.6))
            hmax = max(hmax, max(q[1] for q in g['cut']))
        ox += max(q[0] for g in sh for q in g['cut']) + 5
    return svg(f'-1 -1 {ox - 3:.1f} {hmax + 2:.1f}', ''.join(o), label)

def step_svg(rows, label):
    """the pieces a sewing step names, each with its number, and the edges it sews as sewing lines.
    rows: lists of (piece, how, edges): how has m (mirrored), o (opened out on its fold), i (interfacing on it),
    d (the dart as a sewing line, with its dots), n (the notches in red), t (the ties sewn on at the tie notches)"""
    _, w, h = step_body(rows, 1); body, w, h = step_body(rows, unit(w + 4, h + 4))
    return svg(f'-2 -2 {w + 4:.1f} {h + 4:.1f}', body, label)

def step_body(rows, u):
    "step_svg's drawing, its lines u thick: (body, w, h)"
    o = []; y = 0; wmax = 0
    for row in rows:
        items = []
        for k, how, hl in row:
            pc = PC[k]; ring = pc['cut']; x0 = min(q[0] for q in ring)
            if 'o' in how: fs = [lambda q: (q[0], q[1]), lambda q, x0=x0: (2 * x0 - q[0], q[1])]
            elif 'm' in how: fs = [lambda q: (-q[0], q[1])]
            else: fs = [lambda q: (q[0], q[1])]
            Q = [f(q) for f in fs for q in ring]
            items.append((k, how, hl, pc, ring, fs, x0, min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)))
        hrow = max(it[10] - it[9] for it in items); x = 0
        for k, how, hl, pc, ring, fs, x0, a0, a1, b0, b1 in items:
            dx, dy = x - a0, y - b0; T = lambda q, f: (f(q)[0] + dx, f(q)[1] + dy)
            fill = VLI if 'i' in how else FAB
            for f in fs: o.append(poly([T(q, f) for q in ring], fill, EDGE, G.CUT_W * u))
            if 'o' in how:
                fx = x0 + dx; ys = [q[1] + dy for q in ring if abs(q[0] - x0) < .05]; w_ = G.CUT_W * u
                if ys: o.append(line([(fx, min(ys) + 1.5 * w_), (fx, max(ys) - 1.5 * w_)], fill, 2 * w_))      # no cut edge on the fold: it is folded
                o.append(fold([(fx, min(q[1] for q in ring) + dy - .5), (fx, max(q[1] for q in ring) + dy + .5)], u))
            if pc['dart']:
                for f in fs:
                    dp = [T(q, f) for q in pc['dart']]
                    if 'd' in how: o.append(sew(dp + dp[:1], u, False) + ''.join(f'<circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r="{.55 * u:.2f}" fill="{G.SEW}"/>' for q in dp))
                    else: o.append(line(dp + dp[:1], GREY, .25 * u))
            o.append(seams([[T(q, f) for q in e['p']] for e in pc['edges'] if e['l'] in hl for f in fs], u))
            if 'n' in how:
                for f in fs: o += [f'<circle cx="{T(q, f)[0]:.2f}" cy="{T(q, f)[1]:.2f}" r="{.7 * u:.2f}" fill="{RED}"/>' for q in pc['notches']]
            if 't' in how:
                cfx = next(e['p'][0][0] for e in pc['edges'] if e['l'] == 'cf')
                for f in fs:
                    for j, q in enumerate(n for n in pc['notches'] if abs(n[0] - cfx) < .05):
                        a, b = T((cfx, q[1] - TW / 8), f), T((cfx - 8, q[1] + TW / 8), f)
                        o.append(f'<rect x="{min(a[0], b[0]):.2f}" y="{a[1]:.2f}" width="{abs(b[0] - a[0]):.2f}" height="{b[1] - a[1]:.2f}" fill="{BOW}" stroke="{EDGE}" stroke-width="{.2 * u:.2f}"/>')
                        if j == 0: c = T((cfx - 4.5, q[1] - 3.4), f); o.append(badge(c[0], c[1], '6', 2.4))
            lx, ly = pc['label']; y0r, y1r = min(q[1] for q in ring), max(q[1] for q in ring)
            cy = (y0r + y1r) / 2 if y1r - y0r < 14 else min(max(ly + 6, y0r + 4), y1r - 4)
            if k == '4': cy = y1r - 12
            if 't' in how:                                             # below the ties
                cfx = next(e['p'][0][0] for e in pc['edges'] if e['l'] == 'cf'); cy = max(n[1] for n in pc['notches'] if abs(n[0] - cfx) < .05) + 7
            c = (x0 + dx, cy + dy) if 'o' in how else T((lx, cy), fs[0])
            o.append(badge(c[0], c[1], k, 3.4))
            x += a1 - a0 + 6
        wmax = max(wmax, x - 6); y += hrow + 6
    return ''.join(o), wmax, y - 6

def two_lines(x, y, t, fs, col=INK, w=700, anchor='middle'):
    "a caption on two lines, split at its colon or nearest its middle"
    if len(t) <= 14: a, b = t, ''
    elif ': ' in t: a, b = t.split(': ', 1); a += ':'
    else:
        ws = t.split(' '); n = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(t) / 2)) if len(ws) > 1 else 1; a, b = ' '.join(ws[:n]), ' '.join(ws[n:])
    return txt(x, y, a, fs, col, w, anchor) + (txt(x, y + fs * 1.15, b, fs, col, w, anchor) if b else '')

def bias_svg(label):
    "the armhole strip, seen from its end: cut, folded in two, sewn on, turned inside and topstitched"
    o = []; k = 5; th = .9; u = .6                                       # 1 cm = 5 units; a layer of fabric is drawn this thick; it shows at about 6 px a unit
    def strip(x, y, wid, fold_left=True):
        "a strip folded in two, its fold on the left, its cut edges on the right"
        return (f'<path d="M{x + wid:.2f} {y:.2f}L{x + th:.2f} {y:.2f}Q{x - th:.2f} {y + th:.2f} {x + th:.2f} {y + 2 * th:.2f}L{x + wid:.2f} {y + 2 * th:.2f}" '
                f'fill="none" stroke="{BOW}" stroke-width="{th * .9:.2f}" stroke-linecap="butt"/>')
    # 1: flat, cut on the bias
    o.append(f'<rect x="8" y="9" width="{BW * k:.1f}" height="{th:.1f}" fill="{BOW}" stroke="{EDGE}" stroke-width=".12"/>' + badge(8 + BW * k / 2, 4.5, '7', 2.6) + two_lines(8 + BW * k / 2, 15, W['b1'], 3.0, INK, 600))
    # 2: folded in two
    x2 = 52; o.append(strip(x2, 8.6, BW / 2 * k) + badge(x2 + BW * k / 4, 4.5, '7', 2.6) + two_lines(x2 + BW * k / 4, 15, W['b2'], 3.0, INK, 600))
    # 3: sewn on the armhole, raw edges together
    x3, e3, y3 = 2, 40, 34; o.append(f'<rect x="{x3}" y="{y3 + 2.2}" width="{e3 - x3}" height="{th}" fill="{BODY}" stroke="{EDGE}" stroke-width=".15"/>')
    o.append(strip(e3 - BW / 2 * k, y3, BW / 2 * k)); sx = e3 - NUM['sa_arm'] * k
    o.append(sew([(sx, y3 - 2.5), (sx, y3 + 5.5)], u) + txt(sx, y3 - 4.2, cm(NUM['sa_arm']), 2.8, RED, 600))
    o.append(badge(e3 - BW / 2 * k - 3.5, y3 + .9, '7', 2.4) + ''.join(badge(8 + i * 6, y3 + 7.5, n, 2.2) for i, n in enumerate('123')))
    o.append(two_lines((x3 + e3) / 2, y3 + 13.5, W['b3'], 3.0, INK, 600))
    # 4: turned inside, topstitched 8 mm from the edge
    x4, e4, y4 = 52, 92, 34; o.append(f'<rect x="{x4}" y="{y4}" width="{e4 - x4}" height="{th}" fill="{BODY}" stroke="{EDGE}" stroke-width=".15"/>')
    o.append(strip(e4 - BW / 2 * k + 1.2, y4 + th + .3, BW / 2 * k - 1.2).replace(f'M{e4 - BW / 2 * k + 1.2 + BW / 2 * k - 1.2:.2f}', f'M{e4:.2f}'))
    tx = e4 - .8 * k; o.append(sew([(tx, y4 - 2.5), (tx, y4 + 5.5)], u) + txt(tx, y4 - 4.2, '8 mm', 2.8, RED, 600))
    o.append(txt(x4 + 1, y4 - 2.2, W['out'], 2.8, GREY, 400, 'start') + txt(x4 + 1, y4 + 4.6, W['ins'], 2.8, GREY, 400, 'start'))
    o.append(badge(e4 - 14, y4 + 7.8, '7', 2.4) + two_lines((x4 + e4) / 2, y4 + 13.5, W['b4'], 3.0, INK, 600))
    return svg('0 0 96 54', ''.join(o), label)

def tie_svg(label):
    "a tie strip folded in four, seen from its end, then the finished tie"
    o = []; k = 3; y = 8; u = .6                                         # it shows at about 6 px a unit
    def sec(x, kind):
        if kind == 0: return line([(x, y), (x + 4 * k, y)], EDGE, .4)
        if kind == 1: return line([(x + 1 * k, y - .9), (x + .15 * k, y - .9), (x, y - .45), (x + .15 * k, y), (x + 1.85 * k, y), (x + 2 * k, y - .45), (x + 1.85 * k, y - .9), (x + 1 * k, y - .9)], EDGE, .4)
        s_ = line([(x + 1 * k, y), (x + .15 * k, y), (x, y - 1.2), (x + .15 * k, y - 2.4), (x + 1 * k, y - 2.4)], EDGE, .4) + line([(x + 1 * k, y - .8), (x + .3 * k, y - .8)], EDGE, .3) + line([(x + 1 * k, y - 1.6), (x + .3 * k, y - 1.6)], EDGE, .3)
        if kind == 3: s_ += sew([(x + .85 * k, y - 3.4), (x + .85 * k, y + 1)], u)
        return s_
    caps = (W['t1'], W['t2'], W['t3'], W['t4']); xs = (2, 32, 60, 84); wd = (12, 6, 3, 3)
    for i, (x, c) in enumerate(zip(xs, caps)): o.append(sec(x, i) + two_lines(x + wd[i] / 2, y + 5, c, 2.9, INK, 600))
    for i in range(3): o.append(line([(xs[i] + wd[i] + 3, y - 1), (xs[i + 1] - 3, y - 1)], G.LEAD, .25, '1 .8'))
    sy = y + 17; s_ = 2.0; Ln = 40 * s_ / 2                             # the finished tie, drawn shorter than it is
    o.append(f'<rect x="4" y="{sy}" width="{Ln:.1f}" height="{1.2 * s_:.1f}" fill="{BOW}" stroke="{EDGE}" stroke-width=".25"/>')
    o.append(sew([(4 + Ln - 2.2, sy), (4 + Ln - 2.2, sy + 1.2 * s_)], .5, False) + sew([(4, sy + .45), (4 + Ln - 2.2, sy + .45)], .5, False))
    o.append(badge(4 + Ln / 2, sy - 3.2, '6', 2.4) + txt(4 + Ln + 3, sy + 1.2, W['tend'], 3.0, INK, 600, 'start'))
    return svg(f'0 0 98 {sy + 8:.1f}', ''.join(o), label)

# ---------- the slides
SEW = [f'sew{i}' for i in range(1, 25)]
LAYS = [('cut140', 'oneway140'), ('cut150', 'fabric150'), ('cut150o', 'oneway150'), ('inter', 'interfacing90')]
IDS = ['start', 'fabric', 'credit', 'pdf', 'look', 'pieces', 'words', 'words2', 'tools', 'print', 'fit', 'fold'] + [s for s, _ in LAYS] + ['mark'] + SEW
FRONTS = [('1', 'm', []), ('3', 'm', []), ('3', '', []), ('1', '', [])]
FACE3 = [('4', 'mi', []), ('5', 'oi', []), ('4', 'i', [])]
ED = lambda rows, *e: [[(k, h, list(e)) for k, h, _ in r] for r in rows]
STEPS = {   # the picture of each sewing step: rows of (piece, how, edges sewn); a name: one of the drawings above
 'sew1': [FACE3], 'sew2': [[('3', '', ['cb', 'shoulder', 'side', 'hem']), ('2', '', ['princess', 'side', 'hem']), ('1', '', ['princess', 'shoulder', 'hem'])]],
 'sew3': [[('3', 'md', []), ('3', 'd', [])]], 'sew4': [[('3', 'md', []), ('3', 'd', [])]], 'sew5': [[('3', 'm', ['cb']), ('3', '', ['cb'])]],
 'sew6': [[('2', '', ['princess']), ('1', '', ['princess'])]], 'sew7': [[('2', '', ['princess']), ('1', '', ['princess'])]],
 'sew8': [[('3', '', ['shoulder']), ('1', '', ['shoulder'])]], 'sew9': 'vest', 'sew10': 'bias',
 'sew11': [[('3', '', ['armhole']), ('2', '', ['armhole']), ('1', '', ['armhole'])]], 'sew12': 'bias',
 'sew13': [[('3', '', ['side']), ('2', '', ['side'])]], 'sew14': 'tie', 'sew15': [[('1', 't', []), ('1', 'mt', [])]],
 'sew16': [[('4', 'mi', ['shoulder', 'in']), ('5', 'oi', ['shoulder', 'in']), ('4', 'i', ['shoulder', 'in'])]],
 'sew17': [[('1', 'mt', ['neck', 'neckv', 'cf']), ('3', 'm', ['neck']), ('3', '', ['neck']), ('1', 't', ['neck', 'neckv', 'cf'])], ED([FACE3], 'neck', 'neckv', 'cf')[0]],
 'sew18': [[('1', 'mt', ['neck', 'neckv', 'cf']), ('3', 'm', ['neck']), ('3', '', ['neck']), ('1', 't', ['neck', 'neckv', 'cf'])], ED([FACE3], 'neck', 'neckv', 'cf', 'hem')[0]],
 'sew19': [[('4', 'i', ['neck', 'neckv', 'cf', 'hem']), ('1', '', ['neck', 'neckv', 'cf'])]], 'sew20': [ED([FACE3], 'neck', 'neckv', 'cf')[0]],
 'sew21': 'front', 'sew22': [[('4', 'mi', ['shoulder']), ('5', 'oi', ['shoulder']), ('4', 'i', ['shoulder'])]],
 'sew23': [[('3', 'm', ['hem']), ('3', '', ['hem']), ('2', '', ['hem']), ('1', '', ['hem'])]], 'sew24': 'vest'}

a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Bow vest in my size', desc='My own pattern for a fitted vest with princess seams, a square neckline and three bows, drafted from a video by Dressmaking Amóre: the PDF, the fabric, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Bow vest', lead='A fitted vest with princess seams, a square neckline and three bows to close it. My own pattern in my size, every step explained.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='New: curved princess seams, bias strips round the armholes and a facing with sharp corners.', who='Dressmaking Amóre on YouTube'),
  fabric=dict(h='The fabric', lead='One woven fabric for the whole vest, the facings too. No lining: a facing finishes the neck and the fronts, a bias strip the armholes.',
              rows=[('Good', 'A woven fabric that holds its shape and takes a sharp press: cotton poplin or shirting, linen, cotton twill, light denim, wool crepe.'),
                    ('Weight', 'Light to medium: about 120 to 250 g per square metre. The ties are four layers thick, so thinner is easier.'),
                    ('Avoid', 'Stretchy knits like jersey, slippery fabric like satin or chiffon, and thick fabric like heavy denim or corduroy: the corners of the neck won’t turn out sharp.'),
                    ('Test it', 'Fold a corner in four and press it. If it lies flat and stays folded, the ties and the corners will be neat.')],
              extra=[('Interfacing', 'Light fusible interfacing, 90 cm wide: {i}. Only for the facings 4 and 5.'), ('Thread', 'One spool of polyester thread, the colour of the fabric.'),
                     ('Closing', 'Nothing to buy: the vest closes with its own ties. No zip, no buttons.')],
              tip='Each amount is the shortest layout found on fabric folded in two, and 10% more for washing and for straightening the ends. “One way”: a print with a top and a bottom, or velvet. Then every piece must point the same way.'),
  credit=dict(h='Where it comes from', lines=['The bow vest is the Robin vest, a design by Dressmaking Amóre. She sells the pattern in every size, with her own instructions, in {shop}.',
              'Her video shows the pieces and how she sews them: {yt}. It plays on the cover.',
              'This guide and my PDF are not her pattern. I drafted the shapes in my size from what the video shows. The drawings and the words are my own.'],
              tip='For another size, or her full instructions, buy her pattern.', links=('her shop', 'the video on YouTube')),
  pdf=dict(h='The PDF', lead='Full size on A4 paper, black only. The seam allowances are in: 1.5 cm, 1 cm at the armholes, 2.5 cm at the hem. Pages 1 to 6 are the instructions, the rest the pattern. Tap the name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], name='Bow vest', pieces='1 to 7'),
  look=dict(h='What you are making', lines=['A fitted vest without lining, {lcb} long at the centre back. It flares a little at the hem.',
            'At the front, a princess seam runs from the armhole over the bust to the hem: 1 is the centre front, 2 the side front. The back, 3, has a seam in the middle and two long darts.',
            'The neckline is square, with straps {strap} wide, and sweeps down to a V. The two fronts meet edge to edge and close with three bows, from the ties 6.',
            'Inside, a facing (4 and 5) finishes the neck and the front edges, and a bias strip (7) the armholes.']),
  pieces=dict(h='The 7 pieces', names=['Centre front', 'Side front', 'Back', 'Front facing', 'Back facing', 'Tie', 'Armhole strip'],
              cut=['2: a pair', '2: a pair', '2: a pair', '2: a pair. Interfacing: 2', '1 on the fold. Interfacing: 1 on the fold', '6: 3 times through both layers', '2 on the bias: once through both layers'],
              tip='Measure each paper piece once it is taped: across at its widest and along its grain arrow. If it is more than 3 mm off the table, the pages were not printed at 100%.'),
  words=dict(h='Words you will meet'),
  words2=dict(h='More words for this vest', words=[('Princess seam', 'A long curved seam from the armhole over the bust to the hem. It shapes the front without darts.'),
              ('Dart', 'A fold of fabric sewn to a thin point, to shape the fabric. The back has two long ones, pointed at both ends.'),
              ('Facing', 'A second layer cut in the shape of an edge, sewn on and turned inside. It finishes the edge neatly.'),
              ('Bias', 'The diagonal of the fabric, at 45 degrees to the selvedge. A strip cut on the bias bends round curves.'),
              ('Ease in', 'Sew a slightly longer edge to a shorter one: pin the ends first, then spread the extra evenly, without tucks.'),
              ('Pivot', 'At a corner, stop with the needle down in the fabric, lift the foot, turn the fabric, lower the foot and go on.'),
              ('Trim', 'Cut the seam allowance narrower after sewing, so it lies flat inside.'),
              ('Snip', 'A small cut into the seam allowance, up to the stitches but not through them. It lets curves and corners turn.'),
              ('Topstitch', 'A line of stitches on the outside, parallel to the edge.'),
              ('Edgestitch', 'Topstitch very close to the edge, about 2 mm.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot.', 'Fabric scissors, paper scissors, and small sharp scissors for the notches and the corners.',
             'Pins, a tape measure, a ruler, and tailor’s chalk or a washable marker.', 'An iron, an ironing board, a cotton cloth for pressing, and a towel to roll up for the curved seams.',
             'A hand sewing needle, a seam ripper, and a chopstick to push out the corners.', 'A printer and tape for the PDF.']),
  print=dict(h='Print and tape the PDF', lines=['Print page 1 at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print the rest the same way. From page 7 on are the pattern sheets: A has the body pieces 1, 2 and 3, B the facings 4 and 5 and the strips 6 and 7.',
             'For each sheet, lay its pages out like the map on page 4. Cut off the right and the bottom margin of each page on the thin frame line.',
             'Lay that cut edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape. Then cut the pieces out on the solid outer line.']),
  fit=dict(h='Check the fit first', lines=['Bust: {eb} more than me, so a thin blouse fits underneath. Waist: {ew} more than me.',
           'Hem: {eh} more than my hips, so the vest flares a little over them.',
           'Pin paper pieces 1, 2 and 3 together on their sewing lines and hold them against you. Check the length, the neckline and the armholes.',
           'For a first vest, sew a test one in an old cotton sheet: pieces 1, 2 and 3 only. Try it on over a blouse.'],
           tip='Too tight or too loose? Let out or take in the side seams, the same on both sides. Longer or shorter: cut 1, 2, 3 and 4 across at the waist notches and add or take away the same on all four.'),
  fold=dict(h='Fold the fabric', lines=['Wash, dry and iron the fabric first: it shrinks the first time.',
            'Fold it in two lengthways, selvedge on selvedge, right side inside. The fold is now along one side, the two selvedges along the other.',
            'Only one edge goes on the fold: the centre back of the back facing 5, marked FOLD. Don’t cut along it: opened out, it is one whole piece.',
            'Every other piece is cut once through both layers, even where it lies right next to the fold. That gives two pieces, a left and a right.']),
  cut140=dict(h='Fabric 140 cm wide: where each piece goes', lines=['Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there. “Top” is the shoulder end of 1 to 4 and the neck of 5.',
              'No piece lies upside down: this works for any fabric, prints that go one way too.'],
              tip='Strip 7 lies across at 45 degrees, its little arrows parallel to the fold. Strip 6 is cut 3 times.'),
  cut150=dict(h='Fabric 150 cm wide: where each piece goes', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
              'Some pieces lie upside down here. That is fine for a plain fabric, not for a print that goes one way: see the next page.']),
  cut150o=dict(h='Fabric 150 cm wide, one way: where each piece goes', lines=['The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
               'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
               'No piece lies upside down: for a print with a top and a bottom, or velvet.']),
  inter=dict(h='The interfacing', lines=['Fold the interfacing in two like the fabric, glue side inside: the glue side feels rough or shiny.',
             'Piece 4 once through both layers, piece 5 once on the fold. They take {L}: buy {B}.', 'Only the facings get interfacing. It keeps the neck and the front edges from stretching.']),
  mark=dict(h='Cut out and mark', lines=['Cut on the solid line, through both layers, with long smooth cuts.',
            'Snip every notch 3 mm into the edge. Not deeper. On 1 and 4, the three notches on the front edge show where the ties go.',
            'Back 3: push a pin through each of the four dart dots, through both layers. Mark each pin with chalk on the wrong side of both pieces, then join the dots with a ruler.',
            'Leave the paper pinned to each piece until you sew it, so you know which is which.']),
  sew1=dict(h='Before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge unless a step says otherwise: follow the 1.5 line on the needle plate.',
            'At the start and the end of every seam, sew 3 stitches back and forward again, so it doesn’t open.',
            'Interfacing: lay it glue side down on the wrong side of the two 4s and of 5. Cover it with a cotton cloth and press 10 seconds in each place, without sliding. Let it cool.'],
            tip='Press every seam after you sew it, before the next step. It makes the biggest difference.'),
  sew2=dict(h='Zigzag the edges', lines=['Zigzag the edges that will show inside: the princess seams of 1 and 2, the side seams of 2 and 3, the shoulders of 1 and 3, the centre back of 3.',
            'Zigzag the hem of 1, 2 and 3 too.', 'Not the armholes, the neck or the front edges: the strips and the facing will cover them.',
            'Sew the zigzag right on the edge: the needle goes just off the fabric on the right.']),
  sew3=dict(h='The back darts', lines=['Take one 3. Fold it right sides together through the middle of the dart: the top and bottom dots lie on the fold, the two waist dots on top of each other. Pin.',
            'Sew from the top dot along the chalk line to the waist dot, and on to the bottom dot. Start and end right at the fold, in a thin point.',
            'At the points, don’t sew back and forward: leave 10 cm of thread and tie the two ends in a knot.', 'Sew the dart on the other 3 the same way.']),
  sew4=dict(h='Press the darts', lines=['Press each dart flat as it was sewn, to set the stitches.', 'Open the piece and press the dart towards the centre back, from the wrong side.',
            'At the waist the dart pulls: snip into its fold there, 5 mm, not up to the stitches. Then it lies flat.', 'From the right side, press again over a rolled towel, so the points stay soft.']),
  sew5=dict(h='The centre back', lines=['Lay the two 3s right sides together, the centre back edges level, the waist notches matching. Pin every 10 cm.',
            'Sew from the neck down to the hem.', 'Press the seam open: one allowance to each side.', 'The back is now one piece.']),
  sew6=dict(h='The princess seams', lines=['Lay 2 on 1, right sides together, along the princess seam. The two edges curve opposite ways: that is right.',
            'Pin at the bust notches first, then at the waist notches, the top and the hem. Pin every 3 cm in between, easing the edges together.',
            'Sew with 1 on top, slowly, keeping the edges level under the foot and the fabric flat, without tucks.', 'Sew the other 1 and 2 the same way: you now have a left and a right front.']),
  sew7=dict(h='Press the princess seams', lines=['On 1, snip into the allowance round the bust every 1.5 cm, up to 3 mm from the stitches. It lets the curve open.',
            'Lay the seam over a rolled towel, curved like the bust. Press it open: one allowance to each side.', 'From the right side, press once more over the towel, with the cotton cloth on top.',
            'The front now curves gently, with no puckers along the seam.']),
  sew8=dict(h='The shoulders', lines=['Lay each front on the back, right sides together, the shoulders level. The back strap is {be} longer: that is right.',
            'Pin both ends, then ease the back in between: spread the extra evenly, without tucks.', 'Sew with the back underneath: the machine helps to ease it in.', 'Press the seams open.']),
  sew9=dict(h='Try it on', lines=['Pin the side seams wrong sides together, the pins on the outside. Put the vest on over a blouse.',
            'Check: the armholes don’t cut in, the neck corners lie flat, the two fronts meet in the middle.',
            'Too tight or too loose? Move the pins at the sides in or out, the same on both sides, and mark the new line with chalk.', 'Take the vest off and take out the pins.']),
  sew10=dict(h='Prepare the armhole strips', lines=['Fold each strip 7 in two lengthways, wrong sides together: it is {bh} wide. Press.',
             'Press it into a curve: hold one end, and as you press, pull the folded edge a little longer than the cut edges.',
             'Bias stretches: handle it gently and don’t pull it straight.']),
  sew11=dict(h='Sew the strips on', lines=['Lay the vest out flat, right side up. The side seams are still open.',
             'Lay a strip on one armhole, its cut edges level with the armhole edge, from the side edge of the back round to the side edge of the front. Let 2 cm hang over at each end.',
             'Pin every 3 cm. Don’t stretch the armhole: let the strip follow the curve.', 'Sew {sa} from the edge. Sew the other armhole the same way.']),
  sew12=dict(h='Turn the strips inside', lines=['Trim the armhole seam to 5 mm. Snip into it every 1.5 cm round the curve, not through the stitches.',
             'Press the strip and the allowance away from the vest.',
             'Now fold the strip all the way to the inside, so the seam sits right on the edge or 1 mm inside. Press.',
             'From the right side, topstitch 8 mm from the edge: the stitches catch the strip underneath.']),
  sew13=dict(h='The side seams', lines=['At each side edge, unfold the ends of the strips so they lie flat.',
             'Lay 2 on 3, right sides together, the side edges level and the waist notches matching. Pin from the armhole to the hem, through the strip ends.',
             'Sew from the armhole down to the hem. Press open.', 'Fold the strip ends back inside, trim them to 1 cm and sew them down by hand.']),
  sew14=dict(h='Make the ties', lines=['Fold a strip 6 in two lengthways, wrong sides together, and press. Open it again.', 'Fold one short end in 1 cm and press.',
             'Fold both long edges in to the middle crease and press. Fold in two again: the tie is {tq} wide, with no cut edges outside.',
             'Edgestitch along the open long edge and across the folded end. Make all six.']),
  sew15=dict(h='Sew the ties on', lines=['Lay the fronts right side up. On each 1, find the three tie notches on the front edge.',
             'Lay a tie at each notch, its cut end level with the front edge, the tie lying across the front towards the side.',
             'Sew it on 1 cm from the edge, back and forward twice.', 'Fold the long ends into the middle of the front and pin them there, so no seam catches them later.']),
  sew16=dict(h='Join the facings', lines=['Lay a 4 on 5, right sides together, at the shoulder. Sew and press open. Do the same with the other 4.',
             'The facing is now one long band: down one front, round the back neck, down the other front.', 'Zigzag its free edge, the inner one, all along.']),
  sew17=dict(h='Pin the facing on', lines=['Lay the vest right side up. Lay the facing on it right side down: shoulder seam on shoulder seam, its centre back on the centre back seam, the tie notches on the tie notches.',
             'The edges are level all along the neck and both front edges. The ties are in between.', 'At the bottom, the facing reaches the bottom edge of the vest.', 'Pin every 3 cm, and at every corner.']),
  sew18=dict(h='Sew the facing on', lines=['Start at the bottom of one front. Sew across the facing {hem} up from the bottom edge, to the front edge. Leave the needle down, lift the foot, turn.',
             'Sew up the front edge to the V. At the V and at each square corner, stop with the needle down, lift the foot and turn the fabric.',
             'Go on round the neck and down the other front. At its bottom, turn and sew across the facing again, {hem} up.',
             'Sew slowly at the corners. Short stitches, length 1.5, for 2 cm on each side of a corner make it stronger.']),
  sew19=dict(h='Trim and snip', lines=['Trim the seam allowance to 7 mm all along, except where the ties are.', 'Snip into the V and into each square corner, right up to the stitches, not through them.',
             'At the bottom corners, cut the allowance off diagonally, 2 mm from the stitches.', 'Snip into the curves every 2 cm: then they turn out smooth.']),
  sew20=dict(h='Understitch', lines=['Press the allowances towards the facing.', 'From the facing side, sew through the facing and the allowances, 3 mm from the seam.',
             'Start and stop 3 cm before each corner: the machine can’t reach into them.', 'This keeps the facing from rolling out.']),
  sew21=dict(h='Turn and press', lines=['Turn the facing to the inside. The ties now come out of the front edges.',
             'Push out each corner from the inside with a chopstick, gently. At the bottom, the hem allowance folds up behind the facing.',
             'Press all the edges, the seam exactly on the edge or 1 mm inside.', 'Look at the V and the corners from the right side: they should be sharp and flat.']),
  sew22=dict(h='Hold the facing down', lines=['Pin the facing flat at each shoulder seam and at the centre back.',
             'By hand, sew the facing to the seam allowances there with a few small stitches. They must not show outside.',
             'Or, from the outside, sew right in the shoulder seam for 2 cm: the stitches hide in the seam.']),
  sew23=dict(h='The hem', lines=['Try the vest on and check the length in a mirror.', 'Turn the hem up {hem} to the wrong side between the facings and press. At the fronts it meets the bottom of the facing.',
             'Pin, and sew {top} from the fold, from the right side, from one facing round to the other.', 'Press the hem.']),
  sew24=dict(h='Finished', lines=['Press the whole vest, with the cotton cloth on top.', 'Tie the three bows. To take it off, untie them: no buttons, no zip.', 'Done!'])),
 'it': dict(title='Gilet con fiocchi nella mia taglia', desc='Il mio cartamodello per un gilet aderente con cuciture princesse, scollo quadrato e tre fiocchi, ricavato da un video di Dressmaking Amóre: il PDF, la stoffa, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Gilet con fiocchi', lead='Un gilet aderente con cuciture princesse, scollo quadrato e tre fiocchi per chiuderlo. Il mio cartamodello nella mia taglia, ogni passo spiegato.',
             how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.', level='Nuovo: cuciture princesse curve, sbieco sui giromanica e una paramontura con angoli vivi.', who='Dressmaking Amóre su YouTube'),
  fabric=dict(h='La stoffa', lead='Una sola stoffa tessuta per tutto il gilet, anche per le paramonture. Niente fodera: la paramontura rifinisce lo scollo e i davanti, lo sbieco i giromanica.',
              rows=[('Va bene', 'Una stoffa tessuta che tiene la forma e prende bene la stiratura: popeline o cotone da camicia, lino, twill di cotone, denim leggero, crêpe di lana.'),
                    ('Peso', 'Da leggero a medio: circa 120-250 g al metro quadro. I lacci hanno quattro strati, quindi più è sottile, più è facile.'),
                    ('Evita', 'Le maglie elastiche come il jersey, le stoffe scivolose come raso o chiffon, e quelle spesse come denim pesante o velluto a coste: gli angoli dello scollo non vengono netti.'),
                    ('Prova', 'Piega un angolo in quattro e stiralo. Se resta piatto e piegato, i lacci e gli angoli verranno ordinati.')],
              extra=[('Teletta', 'Teletta adesiva leggera, alta 90 cm: {i}. Solo per le paramonture 4 e 5.'), ('Filo', 'Un rocchetto di filo di poliestere, del colore della stoffa.'),
                     ('Chiusura', 'Niente da comprare: il gilet si chiude con i suoi lacci. Niente zip, niente bottoni.')],
              tip='Ogni misura è il piazzamento più corto trovato sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi. “Verso unico”: una stampa con un sopra e un sotto, o il velluto. Allora tutti i pezzi vanno nello stesso verso.'),
  credit=dict(h='Da dove viene', lines=['Il gilet con fiocchi è il gilet Robin, un modello di Dressmaking Amóre. Lei vende il cartamodello in tutte le taglie, con le sue istruzioni, nel {shop}.',
              'Il suo video mostra i pezzi e come li cuce: {yt}. È quello in copertina.',
              'Questa guida e il mio PDF non sono il suo cartamodello. Ho disegnato le forme nella mia taglia da quello che si vede nel video. Disegni e parole sono miei.'],
              tip='Per un’altra taglia, o per le sue istruzioni complete, compra il suo cartamodello.', links=('suo negozio', 'video su YouTube')),
  pdf=dict(h='Il PDF', lead='In grandezza reale su fogli A4, solo in nero. I margini di cucitura sono già compresi: 1,5 cm, 1 cm ai giromanica, 2,5 cm all’orlo. Le pagine da 1 a 6 sono le istruzioni, il resto il cartamodello. Tocca il nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], name='Gilet con fiocchi', pieces='da 1 a 7'),
  look=dict(h='Cosa stai cucendo', lines=['Un gilet aderente senza fodera, lungo {lcb} al centro dietro. In fondo si allarga un poco.',
            'Davanti, una cucitura princesse va dal giromanica sopra il seno fino all’orlo: 1 è il centro davanti, 2 il fianco davanti. Il dietro, 3, ha una cucitura al centro e due pince lunghe.',
            'Lo scollo è quadrato, con spalline larghe {strap}, e scende fino a una V. I due davanti si toccano bordo a bordo e si chiudono con tre fiocchi, fatti con i lacci 6.',
            'Dentro, una paramontura (4 e 5) rifinisce lo scollo e i bordi davanti, e una striscia di sbieco (7) i giromanica.']),
  pieces=dict(h='I 7 pezzi', names=['Centro davanti', 'Fianco davanti', 'Dietro', 'Paramontura davanti', 'Paramontura dietro', 'Laccio', 'Striscia giromanica'],
              cut=['2: una coppia', '2: una coppia', '2: una coppia', '2: una coppia. Teletta: 2', '1 sulla piega. Teletta: 1 sulla piega', '6: 3 volte nei due strati', '2 in sbieco: una volta nei due strati'],
              tip='Misura ogni pezzo di carta dopo averlo incollato: in largo nel punto più largo e lungo la freccia del drittofilo. Se sbaglia di più di 3 mm rispetto alla tabella, le pagine non sono state stampate al 100%.'),
  words=dict(h='Parole che incontrerai'),
  words2=dict(h='Altre parole per questo gilet', words=[('Cucitura princesse', 'Una lunga cucitura curva dal giromanica sopra il seno fino all’orlo. Dà forma al davanti senza pince.'),
              ('Pince', 'Una piega di stoffa cucita fino a una punta sottile, per dare forma. Il dietro ne ha due lunghe, a punta da tutte e due le parti.'),
              ('Paramontura', 'Un secondo strato tagliato con la forma di un bordo, cucito e girato dentro. Rifinisce il bordo in modo pulito.'),
              ('Sbieco', 'La diagonale della stoffa, a 45 gradi dalla cimosa. Una striscia tagliata in sbieco segue le curve.'),
              ('Ripartire l’agio', 'Cucire un bordo un po’ più lungo su uno più corto: prima fissa le estremità, poi distribuisci la stoffa in più, senza pieghine.'),
              ('Girare sull’ago', 'In un angolo, fermati con l’ago dentro la stoffa, alza il piedino, gira la stoffa, abbassa il piedino e riparti.'),
              ('Rifilare', 'Tagliare il margine più stretto dopo aver cucito, perché stia piatto dentro.'),
              ('Taglietto', 'Un piccolo taglio nel margine, fino alla cucitura ma senza tagliarla. Fa girare curve e angoli.'),
              ('Impuntura', 'Una riga di punti sul dritto, parallela al bordo.'),
              ('Impuntura a filo', 'Un’impuntura vicinissima al bordo, circa 2 mm.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il suo piedino normale.', 'Forbici da stoffa, forbici da carta e forbicine appuntite per le tacche e gli angoli.',
             'Spilli, un metro da sarta, un righello e gesso da sarta o un pennarello lavabile.', 'Un ferro da stiro, l’asse, un panno di cotone per stirare e un asciugamano da arrotolare per le cuciture curve.',
             'Un ago da cucito a mano, uno scucitore e una bacchetta per far uscire gli angoli.', 'Una stampante e lo scotch per il PDF.']),
  print=dict(h='Stampa e incolla il PDF', lines=['Stampa la pagina 1 al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere di 5 cm esatti.',
             'Se lo è, stampa il resto allo stesso modo. Dalla pagina 7 ci sono i fogli del cartamodello: A ha i pezzi 1, 2 e 3, B le paramonture 4 e 5 e le strisce 6 e 7.',
             'Per ogni foglio, disponi le pagine come nella mappa a pagina 4. Taglia il margine destro e quello in basso di ogni pagina sulla sottile linea della cornice.',
             'Appoggia quel bordo tagliato sulla linea della cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla. Poi ritaglia i pezzi sulla linea continua esterna.']),
  fit=dict(h='Prima controlla la vestibilità', lines=['Seno: {eb} più di me, così sotto ci sta una camicetta sottile. Vita: {ew} più di me.',
           'Orlo: {eh} più dei miei fianchi, così il gilet si allarga un poco sopra di loro.',
           'Unisci con gli spilli i pezzi di carta 1, 2 e 3 sulle linee di cucitura e appoggiali addosso. Controlla la lunghezza, lo scollo e i giromanica.',
           'Per il primo gilet, cucine uno di prova con un vecchio lenzuolo di cotone: solo i pezzi 1, 2 e 3. Provalo sopra una camicetta.'],
           tip='Troppo stretto o troppo largo? Allarga o stringi le cuciture laterali, uguale dalle due parti. Più lungo o più corto: taglia 1, 2, 3 e 4 in largo alle tacche della vita e aggiungi o togli la stessa misura su tutti e quattro.'),
  fold=dict(h='Piega la stoffa', lines=['Prima lava, asciuga e stira la stoffa: la prima volta si restringe.',
            'Piegala in due per il lungo, cimosa su cimosa, dritto dentro. Ora la piega è da un lato, le due cimose dall’altro.',
            'Solo un bordo va sulla piega: il centro dietro della paramontura dietro 5, con scritto FOLD. Non tagliare lì: aperto, è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta nei due strati, anche se sta proprio vicino alla piega. Così ottieni due pezzi, uno sinistro e uno destro.']),
  cut140=dict(h='Stoffa alta 140 cm: dove va ogni pezzo', lines=['Piegata è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega in largo. Lì va il bordo più vicino del pezzo. “Sopra” è la spalla di 1-4 e lo scollo di 5.',
              'Nessun pezzo sta capovolto: va bene per ogni stoffa, anche per le stampe a verso unico.'],
              tip='La striscia 7 sta in diagonale a 45 gradi, con le frecce piccole parallele alla piega. La striscia 6 si taglia 3 volte.'),
  cut150=dict(h='Stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega in largo. Lì va il bordo più vicino del pezzo.',
              'Qui alcuni pezzi stanno capovolti. Va bene per una stoffa in tinta unita, non per una stampa a verso unico: guarda la pagina dopo.']),
  cut150o=dict(h='Stoffa alta 150 cm, verso unico: dove va ogni pezzo', lines=['I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
               'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega in largo. Lì va il bordo più vicino del pezzo.',
               'Nessun pezzo sta capovolto: per una stampa con un sopra e un sotto, o per il velluto.']),
  inter=dict(h='La teletta', lines=['Piega la teletta in due come la stoffa, con il lato della colla dentro: è il lato ruvido o lucido.',
             'Il pezzo 4 una volta nei due strati, il pezzo 5 una volta sulla piega. Occupano {L}: compra {B}.', 'Solo le paramonture hanno la teletta. Così lo scollo e i bordi davanti non si sformano.']),
  mark=dict(h='Taglia e segna', lines=['Taglia sulla linea continua, nei due strati, con tagli lunghi e regolari.',
            'Fai un taglietto di 3 mm in ogni tacca. Non di più. Su 1 e 4 le tre tacche sul bordo davanti mostrano dove vanno i lacci.',
            'Dietro 3: infila uno spillo in ognuno dei quattro punti della pince, nei due strati. Segna ogni spillo col gesso sul rovescio dei due pezzi, poi unisci i punti col righello.',
            'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai qual è.']),
  sew1=dict(h='Prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo, se il passo non dice altro: segui la linea 1,5 sulla placca dell’ago.',
            'All’inizio e alla fine di ogni cucitura fai 3 punti indietro e di nuovo avanti, così non si apre.',
            'Teletta: appoggiala con la colla in giù sul rovescio delle due 4 e della 5. Coprila con un panno di cotone e stira 10 secondi per punto, senza far scivolare il ferro. Lascia raffreddare.'],
            tip='Stira ogni cucitura appena cucita, prima del passo dopo. È la cosa che cambia di più.'),
  sew2=dict(h='Zigzag sui bordi', lines=['Fai lo zigzag sui bordi che si vedranno dentro: le cuciture princesse di 1 e 2, i fianchi di 2 e 3, le spalle di 1 e 3, il centro dietro di 3.',
            'Fai lo zigzag anche sull’orlo di 1, 2 e 3.', 'Non sui giromanica, sullo scollo o sui bordi davanti: lì vanno lo sbieco e la paramontura.',
            'Cuci lo zigzag proprio sul bordo: a destra l’ago scende appena fuori dalla stoffa.']),
  sew3=dict(h='Le pince dietro', lines=['Prendi un 3. Piegalo dritto contro dritto a metà della pince: il punto in alto e quello in basso stanno sulla piega, i due punti della vita uno sull’altro. Appunta.',
            'Cuci dal punto in alto lungo la riga di gesso fino al punto della vita, e avanti fino al punto in basso. Comincia e finisci proprio sulla piega, a punta sottile.',
            'Sulle punte non fare punti indietro: lascia 10 cm di filo e annoda i due capi.', 'Cuci allo stesso modo la pince sull’altro 3.']),
  sew4=dict(h='Stira le pince', lines=['Stira ogni pince piatta, così com’è cucita, per fissare i punti.', 'Apri il pezzo e stira la pince verso il centro dietro, dal rovescio.',
            'In vita la pince tira: fai un taglietto di 5 mm nella sua piega, senza arrivare alla cucitura. Così sta piatta.', 'Dal dritto stira di nuovo sopra un asciugamano arrotolato, così le punte restano morbide.']),
  sew5=dict(h='Il centro dietro', lines=['Metti i due 3 dritto contro dritto, i bordi del centro dietro pari, le tacche della vita una sull’altra. Appunta ogni 10 cm.',
            'Cuci dallo scollo fino all’orlo.', 'Stira la cucitura aperta: un margine per parte.', 'Ora il dietro è un pezzo solo.']),
  sew6=dict(h='Le cuciture princesse', lines=['Metti 2 su 1, dritto contro dritto, lungo la cucitura princesse. I due bordi curvano in versi opposti: è giusto così.',
            'Appunta prima alle tacche del seno, poi a quelle della vita, in alto e all’orlo. In mezzo appunta ogni 3 cm, accostando i bordi.',
            'Cuci con 1 sopra, piano, tenendo i bordi pari sotto il piedino e la stoffa piatta, senza pieghine.', 'Cuci allo stesso modo l’altro 1 con l’altro 2: ora hai un davanti sinistro e uno destro.']),
  sew7=dict(h='Stira le cuciture princesse', lines=['Su 1, fai dei taglietti nel margine intorno al seno ogni 1,5 cm, fino a 3 mm dalla cucitura. Così la curva si apre.',
            'Appoggia la cucitura su un asciugamano arrotolato, curvo come il seno. Stirala aperta: un margine per parte.', 'Dal dritto stira ancora sopra l’asciugamano, con il panno di cotone sopra.',
            'Ora il davanti è curvo dolcemente, senza grinze lungo la cucitura.']),
  sew8=dict(h='Le spalle', lines=['Metti ogni davanti sul dietro, dritto contro dritto, le spalle pari. La spallina dietro è {be} più lunga: è giusto così.',
            'Appunta le due estremità, poi ripartisci l’agio del dietro in mezzo: distribuisci la stoffa in più senza pieghine.', 'Cuci con il dietro sotto: la macchina aiuta a ripartire l’agio.', 'Stira le cuciture aperte.']),
  sew9=dict(h='Provalo', lines=['Appunta i fianchi rovescio contro rovescio, gli spilli fuori. Indossa il gilet sopra una camicetta.',
            'Controlla: i giromanica non tagliano, gli angoli dello scollo stanno piatti, i due davanti si toccano al centro.',
            'Troppo stretto o troppo largo? Sposta gli spilli ai fianchi in dentro o in fuori, uguale dalle due parti, e segna la nuova linea col gesso.', 'Togli il gilet e togli gli spilli.']),
  sew10=dict(h='Prepara le strisce per i giromanica', lines=['Piega ogni striscia 7 in due per il lungo, rovescio contro rovescio: è larga {bh}. Stira.',
             'Stirala a forma di curva: tieni un capo e, mentre stiri, tira il bordo piegato un po’ più lungo dei bordi tagliati.',
             'Lo sbieco si allunga: maneggialo con delicatezza e non tirarlo dritto.']),
  sew11=dict(h='Cuci le strisce', lines=['Stendi il gilet piatto, dritto in su. I fianchi sono ancora aperti.',
             'Appoggia una striscia su un giromanica, i bordi tagliati pari al bordo del giromanica, dal fianco del dietro fino al fianco del davanti. Lascia sporgere 2 cm a ogni capo.',
             'Appunta ogni 3 cm. Non tirare il giromanica: lascia che la striscia segua la curva.', 'Cuci a {sa} dal bordo. Cuci allo stesso modo l’altro giromanica.']),
  sew12=dict(h='Gira le strisce dentro', lines=['Rifila la cucitura del giromanica a 5 mm. Fai un taglietto ogni 1,5 cm lungo la curva, senza tagliare i punti.',
             'Stira la striscia e il margine lontano dal gilet.',
             'Ora piega la striscia tutta verso l’interno, così la cucitura sta proprio sul bordo o 1 mm dentro. Stira.',
             'Dal dritto, fai un’impuntura a 8 mm dal bordo: i punti prendono la striscia sotto.']),
  sew13=dict(h='Le cuciture laterali', lines=['Su ogni fianco, apri i capi delle strisce, che stiano piatti.',
             'Metti 2 su 3, dritto contro dritto, i bordi dei fianchi pari e le tacche della vita una sull’altra. Appunta dal giromanica all’orlo, anche sui capi delle strisce.',
             'Cuci dal giromanica fino all’orlo. Stira aperto.', 'Ripiega dentro i capi delle strisce, rifilali a 1 cm e fissali a mano.']),
  sew14=dict(h='Fai i lacci', lines=['Piega una striscia 6 in due per il lungo, rovescio contro rovescio, e stira. Riaprila.', 'Ripiega un capo corto di 1 cm e stira.',
             'Porta i due bordi lunghi alla piega centrale e stira. Piega ancora in due: il laccio è largo {tq}, senza bordi tagliati fuori.',
             'Fai un’impuntura a filo lungo il bordo lungo aperto e sul capo ripiegato. Fanne sei.']),
  sew15=dict(h='Cuci i lacci', lines=['Stendi i davanti con il dritto in su. Su ogni 1 trova le tre tacche dei lacci sul bordo davanti.',
             'Appoggia un laccio su ogni tacca, il capo tagliato pari al bordo davanti, il laccio steso di traverso verso il fianco.',
             'Cucilo a 1 cm dal bordo, avanti e indietro due volte.', 'Raccogli i capi lunghi al centro del davanti e fissali con uno spillo, così dopo nessuna cucitura li prende.']),
  sew16=dict(h='Unisci le paramonture', lines=['Metti una 4 sulla 5, dritto contro dritto, alla spalla. Cuci e stira aperto. Fai lo stesso con l’altra 4.',
             'Ora la paramontura è una lunga striscia: giù per un davanti, intorno allo scollo dietro, giù per l’altro davanti.', 'Fai lo zigzag sul suo bordo libero, quello interno, per tutta la lunghezza.']),
  sew17=dict(h='Appunta la paramontura', lines=['Stendi il gilet dritto in su. Appoggiaci la paramontura dritto in giù: cucitura della spalla su cucitura della spalla, il suo centro dietro sulla cucitura del centro dietro, le tacche dei lacci sulle tacche dei lacci.',
             'I bordi sono pari lungo tutto lo scollo e i due bordi davanti. I lacci stanno in mezzo.', 'In fondo la paramontura arriva al bordo in basso del gilet.', 'Appunta ogni 3 cm e in ogni angolo.']),
  sew18=dict(h='Cuci la paramontura', lines=['Comincia in fondo a un davanti. Cuci di traverso sulla paramontura a {hem} dal bordo in basso, fino al bordo davanti. Lascia l’ago giù, alza il piedino, gira.',
             'Cuci su lungo il bordo davanti fino alla V. Sulla V e su ogni angolo dello scollo fermati con l’ago giù, alza il piedino e gira la stoffa.',
             'Continua intorno allo scollo e giù per l’altro davanti. In fondo gira e cuci di nuovo di traverso sulla paramontura, a {hem}.',
             'Negli angoli cuci piano. Punti corti, lunghezza 1,5, per 2 cm da ogni lato dell’angolo lo rendono più forte.']),
  sew19=dict(h='Rifila e fai i taglietti', lines=['Rifila il margine a 7 mm su tutta la lunghezza, tranne dove ci sono i lacci.', 'Fai un taglietto nella V e in ogni angolo dello scollo, fino alla cucitura, senza tagliarla.',
             'Agli angoli in basso taglia via il margine in diagonale, a 2 mm dai punti.', 'Fai dei taglietti nelle curve ogni 2 cm: così girano lisce.']),
  sew20=dict(h='Impuntura interna', lines=['Stira i margini verso la paramontura.', 'Dal lato della paramontura cuci attraverso la paramontura e i margini, a 3 mm dalla cucitura.',
             'Comincia e finisci 3 cm prima di ogni angolo: lì la macchina non arriva.', 'Così la paramontura non esce fuori.']),
  sew21=dict(h='Gira e stira', lines=['Gira la paramontura verso l’interno. Ora i lacci escono dai bordi davanti.',
             'Fai uscire ogni angolo da dentro con la bacchetta, con delicatezza. In fondo il margine dell’orlo si ripiega dietro la paramontura.',
             'Stira tutti i bordi, la cucitura proprio sul bordo o 1 mm dentro.', 'Guarda la V e gli angoli dal dritto: devono essere netti e piatti.']),
  sew22=dict(h='Fissa la paramontura', lines=['Appunta la paramontura piatta a ogni cucitura delle spalle e al centro dietro.',
             'A mano, fissa la paramontura ai margini con qualche punto piccolo. Fuori non devono vedersi.',
             'Oppure, dal dritto, cuci proprio nella cucitura della spalla per 2 cm: i punti si nascondono nella cucitura.']),
  sew23=dict(h='L’orlo', lines=['Prova il gilet e controlla la lunghezza allo specchio.', 'Ripiega l’orlo di {hem} sul rovescio, tra le due paramonture, e stira. Ai davanti arriva al fondo della paramontura.',
             'Appunta e cuci a {top} dalla piega, dal dritto, da una paramontura all’altra.', 'Stira l’orlo.']),
  sew24=dict(h='Finito', lines=['Stira tutto il gilet, con il panno di cotone sopra.', 'Annoda i tre fiocchi. Per toglierlo, sciogli i fiocchi: niente bottoni, niente zip.', 'Fatto!'])),
 'de': dict(title='Weste mit Schleifen in meiner Größe', desc='Mein eigener Schnitt für eine taillierte Weste mit Prinzessnähten, eckigem Ausschnitt und drei Schleifen, nach einem Video von Dressmaking Amóre: das PDF, der Stoff, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Weste mit Schleifen', lead='Eine taillierte Weste mit Prinzessnähten, eckigem Ausschnitt und drei Schleifen zum Schließen. Mein Schnitt in meiner Größe, jeder Schritt erklärt.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Vorlesen liest die Seite vor.', level='Neu: runde Prinzessnähte, Schrägstreifen an den Armlöchern und ein Beleg mit spitzen Ecken.', who='Dressmaking Amóre auf YouTube'),
  fabric=dict(h='Der Stoff', lead='Ein Webstoff für die ganze Weste, auch für die Belege. Kein Futter: ein Beleg versäubert Ausschnitt und Vorderkanten, ein Schrägstreifen die Armlöcher.',
              rows=[('Gut', 'Ein Webstoff, der seine Form hält und sich scharf bügeln lässt: Baumwollpopeline oder Hemdenstoff, Leinen, Baumwollköper, leichter Denim, Wollkrepp.'),
                    ('Gewicht', 'Leicht bis mittel: etwa 120 bis 250 g pro Quadratmeter. Die Bänder sind vier Lagen dick, dünner ist also leichter.'),
                    ('Lieber nicht', 'Dehnbare Strickstoffe wie Jersey, rutschige Stoffe wie Satin oder Chiffon, und dicke Stoffe wie schwerer Denim oder Cord: die Ecken am Ausschnitt werden nicht spitz.'),
                    ('Test', 'Falte eine Ecke viermal und bügle sie. Bleibt sie flach und gefaltet, werden die Bänder und die Ecken sauber.')],
              extra=[('Einlage', 'Leichte Bügeleinlage, 90 cm breit: {i}. Nur für die Belege 4 und 5.'), ('Garn', 'Eine Rolle Polyestergarn in der Farbe des Stoffs.'),
                     ('Verschluss', 'Nichts zu kaufen: die Weste schließt mit ihren eigenen Bändern. Kein Reißverschluss, keine Knöpfe.')],
              tip='Jede Menge ist das kürzeste Schnittbild, das auf doppelt gelegtem Stoff gefunden wurde, plus 10% fürs Waschen und zum Geradeschneiden der Enden. „Eine Richtung“: ein Druck mit oben und unten, oder Samt. Dann zeigen alle Teile in dieselbe Richtung.'),
  credit=dict(h='Woher sie kommt', lines=['Die Weste mit Schleifen ist die Robin-Weste, ein Entwurf von Dressmaking Amóre. Sie verkauft den Schnitt in allen Größen, mit ihrer eigenen Anleitung, in {shop}.',
              'Ihr Video zeigt die Teile und wie sie sie näht: {yt}. Es läuft auf dem Titelblatt.',
              'Diese Anleitung und mein PDF sind nicht ihr Schnitt. Ich habe die Formen in meiner Größe nach dem gezeichnet, was das Video zeigt. Zeichnungen und Texte sind von mir.'],
              tip='Für eine andere Größe oder ihre ganze Anleitung kauf ihren Schnitt.', links=('ihrem Shop', 'das Video auf YouTube')),
  pdf=dict(h='Das PDF', lead='In Originalgröße auf A4, nur schwarz. Die Nahtzugaben sind schon drin: 1,5 cm, 1 cm an den Armlöchern, 2,5 cm am Saum. Seiten 1 bis 6 sind die Anleitung, der Rest der Schnitt. Tippe auf den Namen zum Herunterladen.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], name='Weste mit Schleifen', pieces='1 bis 7'),
  look=dict(h='Was du nähst', lines=['Eine taillierte Weste ohne Futter, in der hinteren Mitte {lcb} lang. Unten wird sie etwas weiter.',
            'Vorn läuft eine Prinzessnaht vom Armloch über die Brust bis zum Saum: 1 ist das Vorderteil, 2 das Seitenvorderteil. Das Rückenteil 3 hat eine Naht in der Mitte und zwei lange Abnäher.',
            'Der Ausschnitt ist eckig, mit {strap} breiten Trägern, und läuft unten in ein V. Die Vorderteile treffen Kante an Kante und schließen mit drei Schleifen aus den Bändern 6.',
            'Innen versäubert ein Beleg (4 und 5) Ausschnitt und Vorderkanten, ein Schrägstreifen (7) die Armlöcher.']),
  pieces=dict(h='Die 7 Teile', names=['Vorderteil', 'Seitenvorderteil', 'Rückenteil', 'Vorderer Beleg', 'Hinterer Beleg', 'Band', 'Armlochstreifen'],
              cut=['2: ein Paar', '2: ein Paar', '2: ein Paar', '2: ein Paar. Einlage: 2', '1 im Bruch. Einlage: 1 im Bruch', '6: 3-mal durch beide Lagen', '2 schräg: einmal durch beide Lagen'],
              tip='Miss jedes Papierteil, wenn es geklebt ist: quer an der breitesten Stelle und entlang des Fadenlaufpfeils. Weicht es mehr als 3 mm von der Tabelle ab, wurden die Seiten nicht in 100% gedruckt.'),
  words=dict(h='Wörter, die dir begegnen'),
  words2=dict(h='Noch mehr Wörter für diese Weste', words=[('Prinzessnaht', 'Eine lange runde Naht vom Armloch über die Brust bis zum Saum. Sie formt das Vorderteil ohne Abnäher.'),
              ('Abnäher', 'Eine Stofffalte, die spitz zuläuft, damit der Stoff Form bekommt. Hinten sind zwei lange, an beiden Enden spitz.'),
              ('Beleg', 'Eine zweite Lage in der Form einer Kante, angenäht und nach innen gewendet. Sie versäubert die Kante sauber.'),
              ('Schräg', 'Die Diagonale des Stoffs, 45 Grad zur Webkante. Ein schräg geschnittener Streifen legt sich um Rundungen.'),
              ('Einhalten', 'Eine etwas längere Kante an eine kürzere nähen: erst die Enden feststecken, dann die Mehrweite gleichmäßig verteilen, ohne Fältchen.'),
              ('Auf der Nadel drehen', 'An einer Ecke mit der Nadel im Stoff anhalten, Fuß heben, Stoff drehen, Fuß senken, weiternähen.'),
              ('Zurückschneiden', 'Die Nahtzugabe nach dem Nähen schmaler schneiden, damit sie innen flach liegt.'),
              ('Einknipsen', 'Ein kleiner Schnitt in die Nahtzugabe, bis an die Naht, aber nicht hinein. So lassen sich Rundungen und Ecken wenden.'),
              ('Absteppen', 'Eine Stichreihe außen, parallel zur Kante.'),
              ('Knappkantig absteppen', 'Ganz nah an der Kante absteppen, etwa 2 mm.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit ihrem normalen Fuß.', 'Stoffschere, Papierschere und eine kleine spitze Schere für die Knipser und die Ecken.',
             'Stecknadeln, ein Maßband, ein Lineal und Schneiderkreide oder ein auswaschbarer Stift.', 'Ein Bügeleisen, ein Bügelbrett, ein Baumwolltuch zum Bügeln und ein Handtuch zum Aufrollen für die runden Nähte.',
             'Eine Handnähnadel, ein Nahttrenner und ein Essstäbchen, um die Ecken auszuformen.', 'Einen Drucker und Klebeband für das PDF.']),
  print=dict(h='PDF drucken und kleben', lines=['Druck Seite 1 in 100% oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: es muss genau 5 cm sein.',
             'Wenn ja, druck den Rest genauso. Ab Seite 7 kommen die Schnittbögen: A hat die Teile 1, 2 und 3, B die Belege 4 und 5 und die Streifen 6 und 7.',
             'Leg die Seiten jedes Bogens wie in der Karte auf Seite 4. Schneide bei jeder Seite den rechten und den unteren Rand an der dünnen Rahmenlinie ab.',
             'Leg diese Schnittkante auf die Rahmenlinie der nächsten Seite, sodass sich die zwei Hälften jeder nummerierten Raute treffen, und klebe. Dann schneide die Teile an der durchgehenden Außenlinie aus.']),
  fit=dict(h='Erst die Passform prüfen', lines=['Brust: {eb} mehr als ich, so passt eine dünne Bluse darunter. Taille: {ew} mehr als ich.',
           'Saum: {eh} mehr als meine Hüfte, so wird die Weste darüber etwas weiter.',
           'Steck die Papierteile 1, 2 und 3 an den Nählinien zusammen und halte sie an dich. Prüfe Länge, Ausschnitt und Armlöcher.',
           'Für die erste Weste näh eine Probe aus einem alten Baumwolllaken: nur die Teile 1, 2 und 3. Probier sie über einer Bluse an.'],
           tip='Zu eng oder zu weit? Die Seitennähte auslassen oder enger nähen, auf beiden Seiten gleich. Länger oder kürzer: 1, 2, 3 und 4 an den Taillenknipsern quer durchschneiden und bei allen vier gleich viel zugeben oder wegnehmen.'),
  fold=dict(h='Den Stoff falten', lines=['Stoff erst waschen, trocknen und bügeln: beim ersten Mal läuft er ein.',
            'Leg ihn der Länge nach doppelt, Webkante auf Webkante, rechte Seite innen. Jetzt ist auf einer Seite der Bruch, auf der anderen die zwei Webkanten.',
            'Nur eine Kante kommt in den Bruch: die hintere Mitte des hinteren Belegs 5, mit FOLD markiert. Dort nicht schneiden: aufgeklappt ist es ein ganzes Teil.',
            'Jedes andere Teil wird einmal durch beide Lagen geschnitten, auch wenn es direkt am Bruch liegt. So bekommst du zwei Teile, ein linkes und ein rechtes.']),
  cut140=dict(h='Stoff 140 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: miss von der Schnittkante entlang der Webkante und vom Bruch quer. Dort liegt die nächste Kante des Teils. „Oben“ ist das Schulterende von 1 bis 4 und der Ausschnitt von 5.',
              'Kein Teil liegt kopfüber: das geht für jeden Stoff, auch für Drucke mit einer Richtung.'],
              tip='Streifen 7 liegt schräg, 45 Grad, die kleinen Pfeile parallel zum Bruch. Streifen 6 wird 3-mal geschnitten.'),
  cut150=dict(h='Stoff 150 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: miss von der Schnittkante entlang der Webkante und vom Bruch quer. Dort liegt die nächste Kante des Teils.',
              'Hier liegen einige Teile kopfüber. Das geht bei einfarbigem Stoff, nicht bei einem Druck mit einer Richtung: siehe nächste Seite.']),
  cut150o=dict(h='Stoff 150 cm breit, eine Richtung: wo jedes Teil liegt', lines=['Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
               'Tabelle: miss von der Schnittkante entlang der Webkante und vom Bruch quer. Dort liegt die nächste Kante des Teils.',
               'Kein Teil liegt kopfüber: für einen Druck mit oben und unten, oder für Samt.']),
  inter=dict(h='Die Einlage', lines=['Leg die Einlage doppelt wie den Stoff, Klebeseite innen: die Klebeseite fühlt sich rau an oder glänzt.',
             'Teil 4 einmal durch beide Lagen, Teil 5 einmal im Bruch. Sie brauchen {L}: kauf {B}.', 'Nur die Belege bekommen Einlage. So dehnen sich Ausschnitt und Vorderkanten nicht.']),
  mark=dict(h='Zuschneiden und markieren', lines=['Schneide an der durchgehenden Linie, durch beide Lagen, mit langen ruhigen Schnitten.',
            'Schneide jeden Knipser 3 mm in die Kante. Nicht tiefer. Auf 1 und 4 zeigen die drei Knipser an der Vorderkante, wo die Bänder hinkommen.',
            'Rückenteil 3: steck durch jeden der vier Abnäherpunkte eine Nadel, durch beide Lagen. Markiere jede Nadel mit Kreide auf der linken Seite beider Teile und verbinde die Punkte mit dem Lineal.',
            'Lass das Papier an jedem Teil, bis du es nähst. So weißt du, welches welches ist.']),
  sew1=dict(h='Bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, wenn der Schritt nichts anderes sagt: folge der Linie 1,5 auf der Stichplatte.',
            'Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor nähen, damit sie nicht aufgeht.',
            'Einlage: leg sie mit der Klebeseite nach unten auf die linke Seite der beiden 4 und der 5. Ein Baumwolltuch darüber und an jeder Stelle 10 Sekunden bügeln, ohne zu schieben. Abkühlen lassen.'],
            tip='Bügle jede Naht gleich nach dem Nähen, vor dem nächsten Schritt. Das macht den größten Unterschied.'),
  sew2=dict(h='Kanten versäubern', lines=['Versäubere mit Zickzack die Kanten, die man innen sieht: die Prinzessnähte von 1 und 2, die Seitennähte von 2 und 3, die Schultern von 1 und 3, die hintere Mitte von 3.',
            'Auch den Saum von 1, 2 und 3.', 'Nicht die Armlöcher, den Ausschnitt oder die Vorderkanten: dort kommen Schrägstreifen und Beleg drauf.',
            'Näh das Zickzack genau an der Kante: rechts sticht die Nadel knapp neben dem Stoff ein.']),
  sew3=dict(h='Die Abnäher hinten', lines=['Nimm eine 3. Falte sie rechts auf rechts durch die Mitte des Abnähers: der obere und der untere Punkt liegen auf dem Bruch, die zwei Taillenpunkte aufeinander. Feststecken.',
            'Näh vom oberen Punkt an der Kreidelinie entlang bis zum Taillenpunkt und weiter bis zum unteren Punkt. Fang direkt am Bruch an und hör dort auf, ganz spitz.',
            'An den Spitzen nicht zurücknähen: 10 cm Faden lassen und die beiden Enden verknoten.', 'Näh den Abnäher an der anderen 3 genauso.']),
  sew4=dict(h='Die Abnäher bügeln', lines=['Bügle jeden Abnäher erst flach, so wie er genäht ist, damit sich die Stiche setzen.', 'Klapp das Teil auf und bügle den Abnäher von links zur hinteren Mitte.',
            'In der Taille zieht der Abnäher: knips dort 5 mm in seinen Bruch, nicht bis an die Naht. Dann liegt er flach.', 'Von rechts noch einmal über einem aufgerollten Handtuch bügeln, damit die Spitzen weich bleiben.']),
  sew5=dict(h='Die hintere Mitte', lines=['Leg die beiden 3 rechts auf rechts, die Kanten der hinteren Mitte bündig, die Taillenknipser aufeinander. Alle 10 cm feststecken.',
            'Näh vom Ausschnitt bis zum Saum.', 'Bügle die Naht auseinander: eine Zugabe zu jeder Seite.', 'Das Rückenteil ist jetzt ein Stück.']),
  sew6=dict(h='Die Prinzessnähte', lines=['Leg 2 auf 1, rechts auf rechts, an der Prinzessnaht. Die zwei Kanten sind gegenläufig rund: das ist richtig.',
            'Steck zuerst an den Brustknipsern fest, dann an den Taillenknipsern, oben und am Saum. Dazwischen alle 3 cm stecken und die Kanten aneinander anpassen.',
            'Näh mit 1 oben, langsam, die Kanten bündig unter dem Fuß und den Stoff flach, ohne Fältchen.', 'Näh die anderen 1 und 2 genauso: jetzt hast du ein linkes und ein rechtes Vorderteil.']),
  sew7=dict(h='Die Prinzessnähte bügeln', lines=['Knips bei 1 die Zugabe rund um die Brust alle 1,5 cm ein, bis 3 mm vor die Naht. So öffnet sich die Rundung.',
            'Leg die Naht über ein aufgerolltes Handtuch, rund wie die Brust. Bügle sie auseinander: eine Zugabe zu jeder Seite.', 'Von rechts noch einmal über dem Handtuch bügeln, mit dem Baumwolltuch darüber.',
            'Das Vorderteil ist jetzt sanft gerundet, ohne Falten an der Naht.']),
  sew8=dict(h='Die Schultern', lines=['Leg jedes Vorderteil auf das Rückenteil, rechts auf rechts, die Schultern bündig. Der hintere Träger ist {be} länger: das ist richtig.',
            'Steck beide Enden fest und halte dazwischen das Rückenteil ein: die Mehrweite gleichmäßig verteilen, ohne Fältchen.', 'Näh mit dem Rückenteil unten: die Maschine hilft beim Einhalten.', 'Bügle die Nähte auseinander.']),
  sew9=dict(h='Anprobieren', lines=['Steck die Seitennähte links auf links fest, die Nadeln außen. Zieh die Weste über einer Bluse an.',
            'Prüfe: die Armlöcher schneiden nicht ein, die Ecken am Ausschnitt liegen flach, die Vorderteile treffen sich in der Mitte.',
            'Zu eng oder zu weit? Steck an den Seiten weiter innen oder außen, auf beiden Seiten gleich, und markiere die neue Linie mit Kreide.', 'Zieh die Weste aus und nimm die Nadeln heraus.']),
  sew10=dict(h='Die Armlochstreifen vorbereiten', lines=['Falte jeden Streifen 7 der Länge nach, links auf links: er ist {bh} breit. Bügeln.',
             'Bügle ihn rund: halte ein Ende fest und zieh beim Bügeln die gefaltete Kante etwas länger als die offenen Kanten.',
             'Schrägstreifen dehnen sich: fass sie sanft an und zieh sie nicht gerade.']),
  sew11=dict(h='Die Streifen annähen', lines=['Leg die Weste flach hin, rechte Seite oben. Die Seitennähte sind noch offen.',
             'Leg einen Streifen an ein Armloch, die offenen Kanten bündig mit der Armlochkante, von der Seitenkante hinten bis zur Seitenkante vorn. An jedem Ende 2 cm überstehen lassen.',
             'Alle 3 cm feststecken. Das Armloch nicht dehnen: der Streifen folgt der Rundung.', 'Näh {sa} von der Kante. Das andere Armloch genauso.']),
  sew12=dict(h='Die Streifen nach innen wenden', lines=['Schneide die Armlochnaht auf 5 mm zurück. Knips sie in der Rundung alle 1,5 cm ein, nicht in die Stiche.',
             'Bügle Streifen und Zugabe von der Weste weg.',
             'Jetzt den Streifen ganz nach innen klappen, sodass die Naht genau an der Kante liegt oder 1 mm innen. Bügeln.',
             'Von rechts 8 mm von der Kante absteppen: die Stiche fassen den Streifen darunter.']),
  sew13=dict(h='Die Seitennähte', lines=['Klapp an jeder Seitenkante die Enden der Streifen auf, damit sie flach liegen.',
             'Leg 2 auf 3, rechts auf rechts, die Seitenkanten bündig, die Taillenknipser aufeinander. Vom Armloch bis zum Saum feststecken, durch die Streifenenden.',
             'Vom Armloch bis zum Saum nähen. Auseinanderbügeln.', 'Die Streifenenden wieder nach innen klappen, auf 1 cm zurückschneiden und von Hand annähen.']),
  sew14=dict(h='Die Bänder machen', lines=['Falte einen Streifen 6 der Länge nach, links auf links, und bügle. Wieder aufklappen.', 'Ein kurzes Ende 1 cm einschlagen und bügeln.',
             'Beide langen Kanten zur Mittelfalte legen und bügeln. Noch einmal falten: das Band ist {tq} breit, ohne offene Kanten außen.',
             'Knappkantig an der offenen langen Kante und über das eingeschlagene Ende absteppen. Mach alle sechs.']),
  sew15=dict(h='Die Bänder annähen', lines=['Leg die Vorderteile mit der rechten Seite nach oben. Such an jeder 1 die drei Bandknipser an der Vorderkante.',
             'Leg an jeden Knipser ein Band, sein offenes Ende bündig mit der Vorderkante, das Band quer über das Vorderteil zur Seite.',
             'Näh es 1 cm von der Kante an, zweimal vor und zurück.', 'Leg die langen Enden in die Mitte des Vorderteils und steck sie dort fest, damit später keine Naht sie erwischt.']),
  sew16=dict(h='Die Belege verbinden', lines=['Leg eine 4 rechts auf rechts an der Schulter auf die 5. Nähen und auseinanderbügeln. Mit der anderen 4 genauso.',
             'Der Beleg ist jetzt ein langes Band: an einem Vorderteil hinunter, um den hinteren Ausschnitt, am anderen Vorderteil hinunter.', 'Versäubere seine freie, innere Kante ganz mit Zickzack.']),
  sew17=dict(h='Den Beleg feststecken', lines=['Leg die Weste mit der rechten Seite nach oben. Leg den Beleg mit der rechten Seite nach unten darauf: Schulternaht auf Schulternaht, seine hintere Mitte auf die Naht der hinteren Mitte, Bandknipser auf Bandknipser.',
             'Die Kanten liegen am ganzen Ausschnitt und an beiden Vorderkanten bündig. Die Bänder liegen dazwischen.', 'Unten reicht der Beleg bis an die untere Kante der Weste.', 'Alle 3 cm und an jeder Ecke feststecken.']),
  sew18=dict(h='Den Beleg annähen', lines=['Fang unten an einem Vorderteil an. Näh quer über den Beleg, {hem} über der unteren Kante, bis zur Vorderkante. Nadel unten lassen, Fuß heben, drehen.',
             'Näh die Vorderkante hinauf bis zum V. Am V und an jeder Ecke des Ausschnitts mit der Nadel unten anhalten, Fuß heben und den Stoff drehen.',
             'Weiter um den Ausschnitt und am anderen Vorderteil hinunter. Unten drehen und wieder quer über den Beleg nähen, {hem} hoch.',
             'An den Ecken langsam nähen. Kurze Stiche, Länge 1,5, auf 2 cm zu jeder Seite einer Ecke machen sie fester.']),
  sew19=dict(h='Zurückschneiden und einknipsen', lines=['Schneide die Nahtzugabe überall auf 7 mm zurück, außer an den Bändern.', 'Knips ins V und in jede Ecke des Ausschnitts, bis an die Naht, nicht hinein.',
             'An den unteren Ecken die Zugabe schräg abschneiden, 2 mm vor der Naht.', 'Knips die Rundungen alle 2 cm ein: dann wenden sie sich glatt.']),
  sew20=dict(h='Unterstoppen', lines=['Bügle die Zugaben zum Beleg.', 'Näh von der Belegseite durch Beleg und Zugaben, 3 mm neben der Naht.',
             'Fang 3 cm vor jeder Ecke an und hör 3 cm davor auf: dort kommt die Maschine nicht hin.', 'So rollt der Beleg nicht nach außen.']),
  sew21=dict(h='Wenden und bügeln', lines=['Wende den Beleg nach innen. Jetzt kommen die Bänder aus den Vorderkanten.',
             'Form jede Ecke von innen mit dem Essstäbchen aus, vorsichtig. Unten klappt die Saumzugabe hinter den Beleg.',
             'Bügle alle Kanten, die Naht genau an der Kante oder 1 mm innen.', 'Schau das V und die Ecken von rechts an: sie sollen spitz und flach sein.']),
  sew22=dict(h='Den Beleg festhalten', lines=['Steck den Beleg an jeder Schulternaht und an der hinteren Mitte flach fest.',
             'Näh ihn dort von Hand mit ein paar kleinen Stichen an die Nahtzugaben. Außen dürfen sie nicht zu sehen sein.',
             'Oder näh von außen 2 cm genau in der Schulternaht: die Stiche verstecken sich in der Naht.']),
  sew23=dict(h='Der Saum', lines=['Probier die Weste an und prüfe die Länge im Spiegel.', 'Schlag den Saum zwischen den Belegen {hem} nach links um und bügle. Vorn trifft er auf das untere Ende des Belegs.',
             'Feststecken und von rechts {top} über dem Bruch absteppen, von einem Beleg rundherum bis zum anderen.', 'Den Saum bügeln.']),
  sew24=dict(h='Fertig', lines=['Bügle die ganze Weste, mit dem Baumwolltuch darüber.', 'Binde die drei Schleifen. Zum Ausziehen einfach aufmachen: keine Knöpfe, kein Reißverschluss.', 'Fertig!']))}[L]


def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t.get('lines', [])], **({'tip': t['tip'].format(**k)} if t.get('tip') else {}))

def cover(t):
    real = G.embed('youtube', YT, t['h'])
    return G.cover(t, vest_svg(t['h'], 'cov', True), real, a_(VID, t['who']), NUM['level'], t['level'])

def where(sid, key, t, **k):
    "a layout as a picture with a ruler, and the table of where each piece goes"
    lt = D['layouts'][key]
    w = dict(W, buy=W['buy'].format(x=mm(B[key])), half=(W['half'][0].format(w=fmt(lt['width'], 0)), W['half'][1]))
    pic = G.lay_svg(lt, t['h'], w, ('4', '5') if key.startswith('inter') else (), 'lay')
    s_ = G.where_slide(sid, dict(fill(t, **k), _lt=lt), pic)
    any_ = G.K['lies']['any']                                          # strip 7 lies at 45 degrees: say so in its row
    return s_.replace(f'7: {any_}.', f'7: {W["lie"]}.').replace(f'<span class="pn">7</span></td><td data-l="{G.K["cols"][1]}">{any_}</td>', f'<span class="pn">7</span></td><td data-l="{G.K["cols"][1]}">{W["lie"]}</td>')

def pic(i, h):
    s = STEPS[i]
    if s == 'vest': return vest_svg(h)
    if s == 'front': return vest_svg(h, only='f')
    if s == 'bias': return bias_svg(h)
    if s == 'tie': return tie_svg(h)
    return step_svg(s, h)

def slides():
    t = X; p = t['pdf']; n = NUM
    f = t['fabric']
    fab = G.fabric_slide('fabric', f, f['rows'], {'fabric': (B['oneway140'], B['fabric150']), 'oneway': (B['oneway140'], B['oneway150'])},
                         [(a, b.format(i=mm(B['interfacing90']))) for a, b in f['extra']])
    pdf = table('pdf', p, p['cols'], [[f'<a href="{up}{PDF}" download>{p["name"]}</a>', str(n['pages']), p['pieces'], f'{mm(B["oneway140"])} / {mm(B["fabric150"])}']])
    ps = t['pieces']; prow = [(str(i + 1), nm, c, n['size'][str(i + 1)]) for i, (nm, c) in enumerate(zip(ps['names'], ps['cut']))]
    lk = t['credit']['links']
    S = [cover(t['cover']), fab, slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), yt=a_(VID, lk[1]))), pdf,
         slide('look', fill(t['look'], lcb=cm(n['length_cb']), strap=cm(n['strap'])), vest_svg(t['look']['h'])),
         G.pieces_slide('pieces', ps, prow, pieces_svg(ps['h'])),
         G.words_slide('words', dict(t['words'], words=G.WORDS)), G.words_slide('words2', t['words2']), slide('tools', t['tools']), slide('print', t['print']),
         slide('fit', fill(t['fit'], eb=cm(n['ease_bust']), ew=cm(n['ease_waist']), eh=cm(n['ease_hem']))),
         slide('fold', t['fold'], C.fold_svg())]
    S += [where(sid, key, t[sid], L=LEN_(key), B=mm(B[key])) for sid, key in LAYS]
    S.append(slide('mark', t['mark'], step_svg([[('3', 'd', []), ('1', 'n', []), ('4', 'ni', [])]], t['mark']['h'])))
    k = dict(be=f'{fmt(n["back_ease"] * 10, 0)} mm', bh=cm(BW / 2), sa=cm(n['sa_arm']), tq=cm(TW / 4), hem=cm(n['hem']), top=cm(TOP))
    for i in SEW: S.append(slide(i, fill(t[i], **k), pic(i, t[i]['h'])))
    return S

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.lays svg.lay{max-height:calc(100dvh - 470px)}
@media(min-width:821px){section.lays.where svg.lay{max-height:max(calc(100dvh - 520px),260px)}}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · level 3 of 5 · reads aloud', 'Bow vest', 'My pattern in my size for a fitted vest with princess seams, a square neckline and three bows, drafted from Dressmaking Amóre’s video. The fabric, where each piece goes, and every step for a beginner.', 'Open the guide', 'Vest (PDF)'),
         'it': ('Cartamodello e guida · livello 3 su 5 · si legge ad alta voce', 'Gilet con fiocchi', 'Il mio cartamodello nella mia taglia per un gilet aderente con cuciture princesse, scollo quadrato e tre fiocchi, ricavato dal video di Dressmaking Amóre. La stoffa, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', 'Gilet (PDF)'),
         'de': ('Schnitt und Anleitung · Stufe 3 von 5 · liest sich vor', 'Weste mit Schleifen', 'Mein Schnitt in meiner Größe für eine taillierte Weste mit Prinzessnähten, eckigem Ausschnitt und drei Schleifen, nach dem Video von Dressmaking Amóre. Der Stoff, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', 'Weste (PDF)')}[lang]
    u = f'{up_}bow-vest/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo vest" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("youtube", YT, "Dressmaking Amóre", lang, "50% 50%")}{vest_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a><a href="{up_}bow-vest/{PDF}" download>{T[4]}</a></p></div></li>')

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
    d = os.path.join(OUT, 'bow-vest', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('bow-vest', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
