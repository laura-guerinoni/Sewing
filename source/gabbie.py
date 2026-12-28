"""The Gabbie jacket and the Jennie skirt in my size: the two PDFs of my pattern, the fabric, where each piece goes, and every
sewing step, written for someone who has never sewn a garment. Builds gabbie/ in one language: GUIDE_LANG=en|it|de python3 gabbie.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the fabric pages, the piece sizes and the tables of where each
piece goes come from guidekit.py, which every pattern guide uses.

Both are designs by Dressmaking Amóre, who sells the patterns. Mine were drafted in my size from her two videos.
gabbie/gabbie_site.json holds what the pictures need: the two garments, the pieces with their named edges, the pieces of
the PDFs' sheets, the fabric layouts a program found, and the garment numbers the text quotes. It holds no measurements.
The pattern scripts and my measurements stay private: when the pattern changes, the two PDFs in gabbie/ and that file are
copied in again. The pieces are numbered across both garments: jacket 1 to 5, skirt 6 to 11."""
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, pth, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'gabbie', 'gabbie_site.json'))); NUM = D['nums']; B = NUM['buy']; PC = D['pieces']
URL = 'https://laura-guerinoni.github.io/Sewing/gabbie/'
PDF = ('gabbie-jacket-my-size.pdf', 'jennie-skirt-my-size.pdf')          # in gabbie/, made by the private pattern script
SHOP, ETSY = 'https://dressmakingamore.com/products/gabbiepattern', 'https://www.etsy.com/listing/1875561674'
YT = '_cR_8Yp6JNU'                                                       # her jacket video, played on the cover by YouTube
V1, V2 = f'https://www.youtube.com/watch?v={YT}', 'https://www.youtube.com/watch?v=qPYRFKWhl5o'
LEVEL = 4                                                                # the jacket; the skirt alone is 2 (the cover note says so)
INK, PAP, ROSE, ROSE2, FAB, RED, FACE, LIN, VLI = G.INK, G.PAP, G.ROSE, '#a8a2a0', G.FAB, G.RED, G.FACE, G.LINING, G.VLINE   # the light style (guidekit.py)
EDGE, sew, fold, badge = G.EDGE, G.sew, G.fold, G.badge                 # pale fills, thin lines, numbers in a thin ring
W = {'en': dict(front='Front', back='Back', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half')),
     'it': dict(front='Davanti', back='Dietro', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà')),
     'de': dict(front='Vorn', back='Hinten', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'))}[L]
mm = G.mm; cm = G.cm
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
TOP = 3.0                                                                # the skirt hem is topstitched this far above the fold
SKIRT = ('6', '7', '8', '9')                                             # drawn darker where jacket and skirt share one length
SHEET = {g['k']: g['cut'] for n in D['sheets'] for g in D['sheets'][n]}  # each paper piece as its sheet lays it
LINING = {k: p['lining'] for k, p in PC.items() if p['lining']}          # the lining part of a piece, between its dotted lines

# ---------- pictures, in cm
def far(p, R):
    "how far the point p is from the cut edge R"
    out = []
    for a, b in zip(R, R[1:] + R[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1e-12)))
        out.append(math.dist(p, (a[0] + t * dx, a[1] + t * dy)))
    return min(out)

def shift(Q, R, d):
    "the sewing line Q of the piece R, moved d cm further into the piece (d < 0: towards its cut edge)"
    N = []
    for i in range(len(Q)):
        a, b = Q[max(i - 1, 0)], Q[min(i + 1, len(Q) - 1)]; tx, ty = b[0] - a[0], b[1] - a[1]; n = math.hypot(tx, ty) or 1
        N.append((-ty / n, tx / n))
    j = (len(Q) - 1) // 2; a, b = Q[j], Q[j + 1]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = N[j]    # into the piece: away from the cut edge
    sg = 1 if far((m[0] + u[0] * .3, m[1] + u[1] * .3), R) >= far((m[0] - u[0] * .3, m[1] - u[1] * .3), R) else -1
    return [(q[0] + sg * d * u[0], q[1] + sg * d * u[1]) for q, u in zip(Q, N)]

def cut_edge(Q, folds, sw=G.CUT_W):
    """a piece's cut edge, left open where it lies on its fold (one straight edge in every piece here), so the fold
    shows alone as a thin red dashed line"""
    Q = [tuple(q) for q in Q]; n = len(Q)
    on = lambda a, b: any(min(math.dist(a, F[0]) + math.dist(b, F[-1]), math.dist(a, F[-1]) + math.dist(b, F[0])) < .05 for F in folds)
    k = next((i for i in range(n) if on(Q[i], Q[(i + 1) % n])), None)
    return poly(Q, 'none', EDGE, sw) if k is None else line(Q[k + 1:] + Q[:k + 1], EDGE, sw)

def split_views(V, cut_x):
    "the front view's lines and texts, then the back's"
    f = [l for l in V['lines'] if max(q[0] for q in l['p']) < cut_x]; b = [l for l in V['lines'] if l not in f]
    return (f, [t for t in V['texts'] if t['x'] < cut_x]), (b, [t for t in V['texts'] if t['x'] >= cut_x])

def view_body(lines, texts, dx=0, dy=0, nums=True, fill=ROSE):
    o = []; T = lambda P: [(q[0] + dx, q[1] + dy) for q in P]
    for l in lines:
        w = l['w']
        if l['fill']: o.append(poly(T(l['p']), fill, EDGE, .35))
        elif w >= 1.2: o.append(line(T(l['p']), EDGE, .5))                   # the zip
        elif l.get('dash'): o.append(sew(T(l['p']), False, .25))              # the hem, topstitched
        elif w >= .6: o.append(line(T(l['p']), EDGE, .3))                    # the front edges
        else: o.append(line(T(l['p']), ROSE2, .3 if w > .4 else .22))        # seams
    for t in texts:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'] + dx, t['y'] + dy + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.6, INK, 600))
        elif nums: o.append(badge(t['x'] + dx, t['y'] + dy, t['t'], 2.6))
    return ''.join(o)

def views_svg(which, label, cls='pic'):
    "the jacket or the skirt, front and back, as page 2 of its PDF draws it, each piece with its number"
    V = D[which]; body = view_body(V['lines'], V['texts'])
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', body, label, cls)

def outfit_svg(label, cls='pic'):
    "the jacket over the skirt, from the front, each piece that shows with its number"
    (jl, jt), _ = split_views(D['jacket'], 78); (sl, st), _ = split_views(D['skirt'], 68)
    nums = lambda T: [t for t in T if t['t'] not in ('Front', 'Back')]
    hy = max(q[1] for q in jl[0]['p']); jc = (min(q[0] for q in jl[0]['p']) + max(q[0] for q in jl[0]['p'])) / 2
    sc = (min(q[0] for q in sl[0]['p']) + max(q[0] for q in sl[0]['p'])) / 2
    o = (view_body(sl, [], jc - sc, hy - 1.0, False, FACE) + view_body(jl, nums(jt), 0, 0, True)
         + view_body([], [dict(t, y=max(t['y'], hy + 8 - (hy - 1.0))) for t in nums(st)], jc - sc, hy - 1.0, True))
    x0, x1 = min(q[0] for l in jl for q in l['p']) - 1, max(q[0] for l in jl for q in l['p']) + 1
    y1 = max(q[1] for l in sl for q in l['p']) + hy
    return svg(f'{x0:.1f} -2 {x1 - x0:.1f} {y1 + 3:.1f}', o, label, cls)

def pieces_svg(names, label):
    "the PDF's sheets side by side, as it lays them"
    o = []; ox = 0; hmax = 0
    for n in names:
        sh = D['sheets'][n]
        for g in sh:
            T = lambda q: (q[0] + ox, q[1]); Q = [T(q) for q in g['cut']]; F = [[T(q) for q in e] for e in g['fold']]
            o.append(poly(Q, VLI if g['k'] in ('10', '11') else PAP, 'none', 0) + cut_edge(Q, F) + ''.join(fold(e) for e in F))
            for c in g['lines']: o.append(line([T(q) for q in c], RED, .3, '1.2 .9'))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.6))
            hmax = max(hmax, max(q[1] for q in g['cut']))
        ox += max(q[0] for g in sh for q in g['cut']) + 5
    return svg(f'-1 -1 {ox - 3:.1f} {hmax + 2:.1f}', ''.join(o), label)

def step_svg(rows, label, band=None):
    """the pieces a sewing step names, each with its number, and the seams it sews as blue dashed sewing lines (the named
    edges are the sewing lines, inside the cut edge). rows: lists of (piece, how, edges): how has m (mirrored), o (opened
    out on its fold), l (lining), i (interfacing), z (the zip), Z (its centre back marked only down to the zip notch, where
    the zip strip goes). band: half its width in cm, for a step that lays tape or a strip along those lines, not a seam"""
    o = []; y = 0; wmax = 0
    for row in rows:
        items = []
        for k, how, hl in row:
            pc = PC[k]; ring = pc['lining'] if 'l' in how and pc['lining'] else pc['cut']
            x0 = min(q[0] for q in ring)
            if 'o' in how: fs = [lambda q: (q[0], q[1]), lambda q, x0=x0: (2 * x0 - q[0], q[1])]
            elif 'm' in how: fs = [lambda q: (-q[0], q[1])]
            else: fs = [lambda q: (q[0], q[1])]
            Q = [f(q) for f in fs for q in ring]; items.append((k, how, hl, pc, ring, fs, x0, min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)))
        hrow = max(it[10] - it[9] for it in items); x = 0
        for k, how, hl, pc, ring, fs, x0, a0, a1, b0, b1 in items:   # x0: this piece's own fold line
            dx, dy = x - a0, y - b0; T = lambda q, f: (f(q)[0] + dx, f(q)[1] + dy)
            fill = LIN if 'l' in how else VLI if 'i' in how or k in ('10', '11') else FAB
            for f in fs: o.append(poly([T(q, f) for q in ring], fill, EDGE, .4))
            if 'o' in how:
                fx = x0 + dx; o.append(fold([(fx, min(q[1] for q in ring) + dy - .5), (fx, max(q[1] for q in ring) + dy + .5)]))
            ylo = max(q[1] for q in ring) + .01; yhi = min(q[1] for q in ring) - .01   # a lining is shorter: its seams stop at its own top and hem
            zy = min(pc['notches'], key=lambda q: q[0])[1] + .01 if 'Z' in how else ylo   # the zip notch: the one on the centre back
            for e in pc['edges']:
                if e['l'] in hl:
                    for f in fs:
                        Q = [T(q, f) for q in e['p'] if yhi <= q[1] <= (zy if e['l'] == 'cb' else ylo)]; R = [T(q, f) for q in ring]
                        if len(Q) < 2: continue
                        if band: A, B = shift(Q, R, -band), shift(Q, R, band); o.append(poly(A + B[::-1], VLI, '#c9b98c', .2))
                        else: o.append(sew(Q))
            if 'z' in how:                                             # the zip, from the waist down to its notch, beside its sewing line
                cbe = next(e['p'] for e in pc['edges'] if e['l'] == 'cb'); zn = min(pc['notches'], key=lambda q: q[0])
                zp = [q for q in cbe if q[1] <= zn[1] + .01]
                for f in fs:
                    R = [T(q, f) for q in ring]; Z = shift(sorted([T(q, f) for q in zp] + [T(zn, f)], key=lambda q: q[1]), R, -.55)
                    o.append(line(Z, EDGE, .5)); q = Z[-1]; o.append(line([(q[0] - 1.6, q[1]), (q[0] + 1.6, q[1])], EDGE, .35))
            lx, ly = pc['label']; y0r, y1r = min(q[1] for q in ring), max(q[1] for q in ring)
            cy = ly + (4 if 'o' in how else 3)                          # the number stays inside its piece, in the middle of a narrow one
            cy = (y0r + y1r) / 2 if y1r - y0r < 9 else min(max(cy, y0r + 4), y1r - 4)
            c = (x0 + dx, cy + dy) if 'o' in how else T((lx, cy), fs[0])
            o.append(badge(c[0], c[1], k, 3.4))
            x += a1 - a0 + 6
        wmax = max(wmax, x - 6); y += hrow + 6
    return svg(f'-2 -2 {wmax + 4:.1f} {y - 6 + 4:.1f}', ''.join(o), label)

def prepared(key):
    """a layout made ready for its picture and its table: which way up each piece lies is worked out against the lining outline
    for the lining layouts, against the sheet for the rest (checked against the drawn layouts: every flip is right)"""
    return G.prepare(D['layouts'][key], LINING if 'lining' in key else SHEET)

# ---------- the slides
JS = [f'j{i}' for i in range(1, 23)]; SS = [f's{i}' for i in range(1, 15)]
LAYS = [('cutj140', 'jacket140', 'cutj'), ('cutj150', 'jacket150', 'cutj2'), ('linj140', 'jlining140', 'linj'), ('linj150', 'jlining150', 'linj2'),
        ('cuts140', 'skirt140', 'cuts'), ('cuts150', 'skirt150', 'cuts2'), ('lins140', 'slining140', 'lins'), ('lins150', 'slining150', 'lins2'),
        ('inter', 'sinter90', 'inter'), ('both140', 'suit140', 'both'), ('both150', 'suit150', 'both2')]
IDS = ['start', 'fabric', 'sfabric', 'credit', 'pdf', 'look', 'skirt', 'pieces', 'spieces', 'words', 'words2', 'tools', 'print', 'fit', 'fold'] + [s for s, _, _ in LAYS] + ['mark'] + JS + SS
PG = {i: n + 1 for n, i in enumerate(IDS)}
STEPS = {   # the picture of each sewing step: the pieces it names, and the seams it sews (None: no picture)
 'j1': None,
 'j2': [[('3', '', ['neck']), ('1', '', ['neck', 'cf'])]],
 'j3': [[('2', '', ['princess']), ('1', '', ['princess'])]],
 'j4': [[('2', '', ['princess']), ('1', '', ['princess'])]],
 'j5': [[('3', 'm', ['cb']), ('3', '', ['cb'])]],
 'j6': [[('3', '', ['shoulder']), ('1', '', ['shoulder'])]],
 'j7': [[('3', '', ['side']), ('2', '', ['side'])]],
 'j8': [[('4', '', ['front seam']), ('5', '', ['front seam'])]],
 'j9': [[('4', '', ['back seam']), ('5', '', ['back seam'])]],
 'j10': [[('4', '', ['cap'])]],
 'j11': [[('3', '', ['armhole']), ('2', '', ['armhole']), ('1', '', ['armhole'])], [('4', '', ['cap']), ('5', '', ['under cap'])]],
 'j12': [[('3', '', ['armhole']), ('2', '', ['armhole']), ('1', '', ['armhole'])], [('4', '', ['cap']), ('5', '', ['under cap'])]],
 'j13': [[('3', '', ['shoulder']), ('1', '', ['shoulder']), ('4', '', ['cap'])]],
 'j14': [[('3', '', ['shoulder']), ('1', '', ['shoulder']), ('4', '', ['cap'])]],
 'j15': [[('3', 'lo', ['shoulder', 'side']), ('2', 'l', ['princess', 'side']), ('1', 'l', ['princess', 'shoulder'])]],
 'j16': [[('3', 'lo', []), ('4', 'l', ['back seam']), ('5', 'l', ['back seam'])]],
 'j17': [[('3', '', ['neck']), ('1', '', ['neck', 'cf'])]],
 'j18': [[('3', '', ['neck']), ('1', '', ['neck', 'cf'])]],
 'j19': [[('4', '', ['hem']), ('5', '', ['hem'])], [('4', 'l', []), ('5', 'l', [])]],
 'j20': [[('3', '', ['hem']), ('2', '', ['hem']), ('1', '', ['hem'])], [('3', 'lo', []), ('2', 'l', []), ('1', 'l', [])]],
 'j21': [[('4', 'l', ['back seam']), ('5', 'l', ['back seam'])]],
 'j22': [[('3', '', ['hem']), ('2', '', ['hem']), ('1', '', ['hem'])], [('4', '', ['hem']), ('5', '', ['hem'])]],
 's1': [[('8', 'oi', []), ('9', 'i', [])]],
 's2': [[('6', 'o', ['hem']), ('7', 'Z', ['hem', 'cb'])], [('10', 'o', []), ('11', '', [])]],
 's3': [[('6', 'o', ['waist']), ('7', '', ['waist', 'cb'])], [('8', 'oi', []), ('9', 'i', []), ('10', 'o', []), ('11', '', [])]],
 's4': [[('7', 'mz', ['cb']), ('7', 'z', ['cb'])]],
 's5': [[('7', 'mz', ['cb']), ('7', 'z', ['cb'])]],
 's6': [[('7', '', ['side']), ('6', 'o', ['side']), ('7', 'm', ['side'])]],
 's7': [[('9', '', ['side']), ('8', 'o', ['side']), ('9', 'm', ['side'])]],
 's8': [[('7', 'l', ['side']), ('6', 'lo', ['side']), ('7', 'ml', ['side'])]],
 's9': [[('9', '', ['side', 'in']), ('8', 'o', ['side', 'in']), ('9', 'm', ['side', 'in'])], [('7', 'l', []), ('6', 'lo', []), ('7', 'ml', [])]],
 's10': [[('7', '', ['waist']), ('6', 'o', ['waist']), ('7', 'm', ['waist'])], [('9', '', ['waist', 'cb']), ('8', 'o', ['waist']), ('9', 'm', ['waist', 'cb'])], [('7', 'l', []), ('6', 'lo', []), ('7', 'ml', [])]],
 's11': [[('7', '', ['waist']), ('6', 'o', ['waist']), ('7', 'm', ['waist'])], [('9', '', ['waist', 'cb']), ('8', 'o', ['waist']), ('9', 'm', ['waist', 'cb'])]],
 's12': [[('7', '', ['side']), ('6', 'o', ['side']), ('7', 'm', ['side'])], [('9', '', ['waist']), ('8', 'o', ['waist']), ('9', 'm', ['waist'])]],
 's13': [[('7', '', ['hem']), ('6', 'o', ['hem']), ('7', 'm', ['hem'])]],
 's14': [[('7', '', ['side']), ('6', 'o', ['side']), ('7', 'm', ['side'])], [('7', 'l', ['side']), ('6', 'lo', ['side']), ('7', 'ml', ['side'])]]}

BAND = {'j2': .65, 's3': .65, 's2': 1.4}   # steps that lay stay tape over the sewing line, or strips along the edges: a pale band there, not a seam
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Gabbie jacket and Jennie skirt in my size', desc='My own patterns for a short lined jacket with a two-piece sleeve and a short A-line skirt, drafted from Dressmaking Amóre’s videos: the PDFs, the fabric, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Gabbie jacket and Jennie skirt', lead='A short lined jacket and a short A-line skirt. My own patterns in my size, drafted from Dressmaking Amóre’s videos, every step explained.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.',
             level='New in the jacket: a two-piece sleeve, shoulder pads and a full lining. The Jennie skirt alone is 2 of 5: a good first piece.', who='Dressmaking Amóre on YouTube'),
  fabric=dict(h='The fabric for the jacket', lead='The jacket has two fabrics: a fabric outside and a lining inside. Both are cut from the same five pieces.',
              rows=[('Fabric', 'A woven tweed, bouclé or medium wool, not stretchy. It must ease round the sleeve cap without tucks, and wool does that well.'),
                    ('Weight', 'Medium: about 250 to 400 g per square metre. Soft in the hand, but it keeps its shape when you hang it up.'),
                    ('Lining', 'Viscose, cupro or acetate lining: smooth and slippery, so the jacket slides on over a top.'),
                    ('Avoid', 'Stretchy fabric like jersey, and stiff fabric like denim or canvas: the cap won’t ease in. For the lining, a cheap polyester that doesn’t breathe.'),
                    ('Test it', 'Squeeze a corner in your hand for a few seconds. Good tweed or wool springs back with almost no creases.')],
              extra=[('Lining', '{jl}, 140 or 150 cm wide.'), ('Stay tape', 'Fusible stay tape 1 to 1.5 cm wide, {tj}, for the neck and the front edges.'),
                     ('Shoulder pads', 'One pair of thin shoulder pads for set-in sleeves, about 1 cm thick.'), ('Sleeve heads', 'Soft interfacing or thin wadding for 2 strips of 3 × {strip}.'),
                     ('Thread', 'Polyester thread in the colour of the fabric.')],
              tip='Each amount is the shortest layout found on fabric folded in two, and 10% more for washing and for straightening the ends. Piece 1 lies the other way up in it: fine for tweed, bouclé and wool, not for a print with a top and a bottom.'),
  sfabric=dict(h='The fabric for the skirt', lead='The skirt has a fabric outside, a lining inside, and interfacing for the facings and the hem. In the same fabric as the jacket, the two make a suit.',
               rows=[('Fabric', 'A woven medium tweed, bouclé or wool, not stretchy. The same as the jacket, or another one.'),
                     ('Weight', 'Medium, like the jacket: about 250 to 400 g per square metre.'),
                     ('Lining', 'Cotton voile or viscose: thin, smooth and cool.'),
                     ('Avoid', 'Stretchy fabric: the invisible zip gets wavy. And very thick fabric: at the waist, with the facing and the zip, it gets bulky.'),
                     ('Test it', 'Pull it gently across and along. It should not stretch.')],
               extra=[('Lining', '{sl}, 140 or 150 cm wide.'), ('Interfacing', 'Woven fusible interfacing, 90 cm wide: {si}. For the facings, the hem bands and two zip strips.'),
                      ('Zip', 'One invisible zip of {zl}, and an invisible zip foot for your machine.'), ('Stay tape', 'Fusible stay tape 1 to 1.5 cm wide, {tk}, for the waist.'),
                      ('Thread', 'Polyester thread in the colour of the fabric.')],
               tip='Jacket and skirt from one fabric: {b}, 140 or 150 cm wide, instead of {js} bought apart. Pages {a} and {b2} show where each piece goes.'),
  credit=dict(h='Where they come from', lines=['The Gabbie jacket and the Jennie skirt are designs by Dressmaking Amóre. She sells the patterns in every size, with her own instructions: the jacket in {shop}, the skirt in {etsy}.',
              'Her videos show the pieces and how she sews them: {v1} and {v2}. The video on the cover is her jacket.',
              'This guide and my PDFs are not her patterns. I drafted the shapes in my size from what the videos show. The drawings and the words are my own.'],
              tip='For another size, or her full instructions, buy her patterns.', links=('her shop', 'her Etsy shop', 'the jacket on YouTube', 'the skirt on YouTube')),
  pdf=dict(h='The PDFs', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance and the hems already in. Tap a name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], names=('Gabbie jacket', 'Jennie skirt'), pieces=('1 to 5, and the lining from the same pieces', '6 to 11, and the lining from 6 and 7'), lining='and {l} of lining',
           tip='The pieces are numbered across both PDFs: 1 to 5 for the jacket, 6 to 11 for the skirt. So a number always means one piece, even when you cut both from one fabric.'),
  look=dict(h='The jacket', lines=['A short, straight jacket that ends above the waist. The two fronts meet edge to edge, with no buttons.',
            'At the front, a princess seam runs from the armhole over the bust: 1 is the front, 2 the side front.',
            'The back, 3, is in two halves with a seam down the middle.',
            'The sleeve is in two pieces, 4 on top and 5 underneath, so it bends at the elbow like an arm. Thin shoulder pads hold the shoulder.',
            'Inside is a lining made from the same pieces. It is sewn to the jacket all round, so no edge shows.']),
  skirt=dict(h='The skirt', lines=['A short A-line skirt, {len} long from the waist. It has no darts: the shape is in the curve of the waist and the side seams.',
             '6 is the front, cut on the fold. 7 is the back, in two halves with an invisible zip in the middle.',
             'Inside, the waist is finished with facings, 8 and 9. The lining hangs from them.',
             'The hem is turned up {hem} and stitched from the outside, {tp} above the edge.']),
  pieces=dict(h='The jacket pieces', names=['Front', 'Side front', 'Back', 'Upper sleeve', 'Under sleeve'],
              cut=['2. Lining: 2, short', '2. Lining: 2, short', '2. Lining: 1 on the fold, short', '2. Lining: 2, short', '2. Lining: 2, short'],
              tip='Sheet A has 1, 2 and 3, sheet B the sleeve, 4 and 5. Measure each paper piece once it is taped: across at its widest and from top to bottom. If it is more than 3 mm off the table, the pages were not printed at 100%.'),
  spieces=dict(h='The skirt pieces', names=['Front', 'Back', 'Front facing', 'Back facing', 'Front hem band', 'Back hem band'],
               cut=['1 on the fold. Lining: 1 on the fold, between the dotted lines', '2. Lining: 2, between the dotted lines', '1 on the fold, and 1 in interfacing', '2, and 2 in interfacing', 'Interfacing only: 1 on the fold', 'Interfacing only: 2'],
               tip='Sheet C has 6 and 7, sheet D 8 to 11. A piece cut on the fold is half its width here: opened out, it is twice as wide. The two interfacing strips for the zip, {zs}, have no paper piece: measure them and cut.'),
  words=dict(h='Words you will meet', words=G.WORDS),
  words2=dict(h='Words for this jacket and skirt', words=[('Lining', 'A thin, smooth fabric sewn inside. It hides the seams and lets the jacket slide on.'),
              ('Facing', 'A band of fabric that finishes the waist of the skirt on the inside: here 8 and 9.'),
              ('Princess seam', 'A long curved seam from the armhole over the bust, between 1 and 2. It shapes the jacket without darts.'),
              ('Ease', 'Sewing a slightly longer edge to a shorter one, spreading the extra out so no tucks form.'),
              ('Ease stitches', 'The machine’s longest stitch, with no stitches back. Pulling its thread makes the fabric ease in.'),
              ('Sleeve cap', 'The round top of the sleeve, which goes into the armhole.'), ('Sleeve head', 'A soft strip sewn inside the top of the cap, so it stays round.'),
              ('Shoulder pad', 'A thin pad sewn inside the shoulder. It holds the shoulder line.'), ('Stay tape', 'A narrow tape you iron on. It stops an edge from stretching.'),
              ('Clip', 'Small snips into the seam allowance of a curve, up to 2 mm from the stitches, so it lies flat.'),
              ('Stitch in the ditch', 'Sewing from the outside exactly in a seam, so the stitches hide in it.'), ('Topstitch', 'A line of stitches on the outside, along an edge. It shows.'),
              ('Tailor’s ham', 'A firm, round cushion for pressing curved seams. A rolled towel works too.'),
              ('Thread chain', 'A short chain of thread loops that joins the lining to the skirt but lets it move.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot and an invisible zip foot. A serger (overlocker) helps, but zigzag works too.',
             'Fabric scissors, paper scissors, and small sharp scissors for the notches and for clipping.', 'Pins, a tape measure, a long ruler, and tailor’s chalk or a washable marker.',
             'An iron, an ironing board, a pressing cloth (a cotton tea towel works) and a tailor’s ham or a rolled towel. Wool and tweed need the cloth, or they get shiny.',
             'A hand sewing needle, thread to match, and a seam ripper.', 'A printer and tape for the PDFs.']),
  print=dict(h='Print and tape the PDFs', lines=['Print page 1 of each PDF at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print the rest the same way: the jacket has {pj} pages, the skirt {ps}.',
             'Jacket: pages 6 to 13 are sheet A (1, 2, 3), pages 14 to 22 sheet B (4, 5). Skirt: pages 6 to 13 are sheet C (6, 7), pages 14 to 17 sheet D (8 to 11).',
             'Tape each sheet on its own. Lay its pages out like the map on page 3 of its PDF. A dash in the map is an empty page that isn’t printed.',
             'Cut off the margins marked “cut here”, exactly on the thin frame line. Lay each cut edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape. Then cut the pieces out on the solid outer line.']),
  fit=dict(h='How they fit', lines=['Jacket: {eb} more than my bust, so there is room for a top underneath. It hangs straight from the bust, with no waist.',
           'Sleeve: {se} more than my upper arm. The cap is {ce} longer than the armhole: you ease it in smooth, not gathered.',
           'Shoulders: raised {pad} for thin pads. The back shoulder is {be} longer than the front: you ease it in too. It gives room over the shoulder blade.',
           'Skirt: {we} more than my waist, so it sits on the waist, and {he} more than my hips, so it skims them.'],
           tip='Sew a test of each in cheap fabric first, without lining. Pin the shoulder pads into the jacket and the zip into the skirt. Check the bust, the shoulders, the sleeve length with the arm bent, the waist and the lengths. Skirt too tight or too loose: take it in or let it out at the side seams.'),
  fold=dict(h='Fold the fabric', lines=['Wash and dry the lining first, and steam the wool or tweed all over with the iron: they shrink the first time.',
            'Fold the fabric in two lengthways, selvedge on selvedge, right side inside. Fold the lining and the interfacing the same way.',
            'Some pieces go on the fold, one edge exactly on it: 6 and 8 in the fabric, 6 in the skirt lining, 3 in the jacket lining, 8 and 10 in the interfacing. Don’t cut along the fold there: opened out, each is one whole piece.',
            'Every other piece is cut once through both layers. That gives its pair, a left and a right.',
            'Keep every grain arrow parallel to the fold: measure from both ends of the arrow to the fold. The two must be the same.']),
  cutj=dict(h='Jacket, fabric 140 cm wide', lines=['Folded, it is {fw} cm wide. The five jacket pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
            'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
            '“Top” is the shoulder and neck end of 1, 2 and 3, and the round cap of the sleeve pieces 4 and 5.',
            'No piece goes on the fold: each is cut once through both layers. 4 touches the fold with one edge: cut along the fold there too, so the two sleeve pieces come apart.'],
            tip='Grain arrow: measure from both of its ends to the fold. The two must be the same.'),
  cutj2=dict(h='Jacket, fabric 150 cm wide', lines=['Folded, it is {fw} cm wide. The pieces lie as on 140 cm and take the same {L}: buy {B}. The extra width stays free by the selvedges.',
             'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
             '“Top” is the shoulder end of 1, 2 and 3, and the cap of 4 and 5. Cut along the fold where 4 touches it.']),
  linj=dict(h='Jacket, lining 140 cm wide', lines=['The lining pieces are 1 to 5 again, a little shorter: fold the paper back on the dotted red line near the hem, or trace each piece down to it.',
            'Folded, the lining is {fw} cm wide. The pieces take {L}: buy {B}.',
            'Lining 3 goes on the fold, with its centre back edge, the cut line, exactly on it. Opened out, the back lining is one piece, 3 cm wider in the middle: a pleat that gives room to move.',
            'Every other piece is cut through both layers. 1 touches the fold at one point: cut it free there.'],
            tip='“Top” is the same as on the fabric: the shoulder end of 1, 2 and 3, the cap of 4 and 5.'),
  linj2=dict(h='Jacket, lining 150 cm wide', lines=['Folded, it is {fw} cm wide. The pieces lie as on 140 cm and take the same {L}: buy {B}.',
             'Fold the paper back on the dotted line, or trace it: the lining is a little shorter. Lining 3 goes on the fold with its centre back edge.',
             '“Top” is the shoulder end of 1, 2 and 3, the cap of 4 and 5.']),
  cuts=dict(h='Skirt, fabric 140 cm wide', lines=['Folded, it is {fw} cm wide. The four skirt pieces take {L} of its length: buy {B}.',
            '6 and 8 go on the fold, their FOLD edge exactly on it. 7 and 9 are cut once through both layers: a left and a right.',
            'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
            '“Top” is the waist edge of every skirt piece. 7 lies with its waist away from the cut end.']),
  cuts2=dict(h='Skirt, fabric 150 cm wide', lines=['Folded, it is {fw} cm wide. The pieces lie as on 140 cm and take the same {L}: buy {B}.',
             '6 and 8 on the fold, 7 and 9 through both layers. “Top” is the waist edge.']),
  lins=dict(h='Skirt, lining 140 cm wide', lines=['The skirt lining is the part of 6 and 7 between the two dotted red lines: under the facing at the top, shorter at the hem. Fold the paper back on both lines, or trace it.',
            'Folded, the lining is {fw} cm wide. The pieces take {L}: buy {B}.', '6 goes on the fold, 7 through both layers. “Top” is the waist end of each piece.']),
  lins2=dict(h='Skirt, lining 150 cm wide', lines=['Folded, it is {fw} cm wide. The pieces lie as on 140 cm and take the same {L}: buy {B}.', '6 on the fold, 7 through both layers. “Top” is the waist end.']),
  inter=dict(h='Skirt, interfacing 90 cm wide', lines=['Fold the interfacing in two like the fabric, glue side inside: the glue side feels rough or shiny. Folded, it is {fw} cm wide. The pieces take {L}: buy {B}.',
             '8 and 10 go on the fold, 9 and 11 through both layers. 11 has one edge on the fold: cut along the fold there, so you get two.',
             's: two strips of {zs}, one for each side of the zip, cut once through both layers.',
             '“Top” is the waist edge of 8 and 9, and on 10 and 11 the long edge that is not the hem.']),
  both=dict(h='Jacket and skirt, fabric 140 cm wide', lines=['Both from one length: folded, it is {fw} cm wide, and the nine pieces take {L}: buy {B}, instead of {js} for the two apart.',
            'The skirt pieces are the darker ones. 6 and 8 go on the fold, every other piece through both layers. Cut along the fold where 4 touches it.',
            'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
            '“Top” is the shoulder end of 1, 2 and 3, the cap of 4 and 5, and the waist of 6 to 9.'],
            tip='The lining and the interfacing don’t change: cut them as on the pages before.'),
  both2=dict(h='Jacket and skirt, fabric 150 cm wide', lines=['Folded, it is {fw} cm wide. The pieces lie almost as on 140 cm and take the same {L}: buy {B}. Only 3 and 7 move a little: follow the table.',
             'The skirt pieces are the darker ones. 6 and 8 on the fold, every other piece through both layers. Cut along the fold where 4 touches it.',
             '“Top” is the shoulder end of 1, 2 and 3, the cap of 4 and 5, and the waist of 6 to 9.']),
  mark=dict(h='Cut out and mark', lines=['Pin the paper pieces where the table says, check the grain arrows, then cut on the solid line through both layers, with long smooth cuts.',
            'Snip every notch 3 mm into the edge. Not deeper. Two notches side by side mark the back of the armhole.',
            'On the back skirt 7, the notch on the centre back marks where the zip ends.',
            'Tweed often looks the same on both sides. Mark the wrong side of each piece with a chalk cross.',
            'Leave the paper pinned to each piece until you sew it, so you know which is which.']),
  j1=dict(h='Jacket: before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge, unless a step says otherwise: follow the 1.5 line on the needle plate.',
          'At the start and the end of every seam, sew 3 stitches back and then forward again, so it doesn’t open.',
          'Zigzag or serge every edge of the fabric pieces 1 to 5, one piece at a time. Tweed frays a lot. The lining doesn’t need it.',
          'Right sides together means the two nice sides face each other. You sew on the wrong side.'],
          tip='Press every seam right after you sew it, before the next step: put the iron down, lift it, move it. Use the pressing cloth on wool and tweed.'),
  j2=dict(h='Stay tape on the neck and the front edges', lines=['Lay both 1s and both 3s wrong side up.',
          'Cut stay tape for the neck of each 1 and 3, and for the front edge of each 1: the long straight edge at the centre front.',
          'Lay it glue side down, so it covers the sewing line, 1.5 cm in from the edge. On the curved neck, ease it round in small steps.',
          'Press it a few seconds in each place, without sliding the iron. Now the neck and the front edges can’t stretch.']),
  j3=dict(h='The fronts: the princess seam', lines=['Lay 2 on 1, right sides together, along the princess seam: the long curved edges. Match the bust notches.',
          'Pin at the notch and at both ends, then every 5 cm. The two edges curve opposite ways: keep the edges level, not the pieces flat.',
          'Sew 1.5 cm from the edge, slowly round the curve, keeping the edges level.',
          'Do the same with the other 1 and 2. Lay the two fronts side by side: one must be a left, one a right.']),
  j4=dict(h='Press the princess seams', lines=['Clip the allowance where it curves most: small snips every 1.5 cm, up to 2 mm from the stitches. Never cut the stitches.',
          'Lay the seam over a tailor’s ham, or a rolled towel, wrong side up.', 'Press the seam open, one allowance to each side, under the pressing cloth.',
          'Turn it over: from the right side the seam should be smooth, with no tucks, and the front should curve over the bust.']),
  j5=dict(h='The back', lines=['Lay the two 3s right sides together, the centre back edges level: the long straight edges.', 'Pin at the neck, at the hem and every 10 cm between.',
          'Sew from the neck down to the hem, 1.5 cm from the edge.', 'Press the seam open. The back is now one piece.']),
  j6=dict(h='The shoulders', lines=['Lay the back on the fronts, right sides together, shoulder edge on shoulder edge: 3 on 1.',
          'The back shoulder is {be} longer. Pin the two ends first, then the middle, and spread the extra length evenly between the pins.',
          'Sew with the back underneath, against the machine: its teeth help ease it in. Watch for tucks.', 'Sew the other shoulder. Press both seams open.']),
  j7=dict(h='The side seams', lines=['Lay 3 on 2, right sides together, side edge on side edge, the hems level.', 'Pin and sew from the armhole down to the hem.',
          'Sew the other side. Press both seams open.', 'Now the body is one piece with two armholes, open at the front.']),
  j8=dict(h='The sleeves: the front seam', lines=['Each sleeve has two pieces: 4, the upper sleeve, and 5, the under sleeve. Each has a front seam, the shorter long edge, and a back seam, the longer one.',
          'Lay 5 on 4, right sides together, front seam on front seam. Match the elbow notches.', 'Pin and sew from the top down to the hem. Press the seam open.',
          'Make the second sleeve the same way, with the other 4 and 5.']),
  j9=dict(h='The sleeves: the back seam', lines=['Fold the sleeve so the back seams of 4 and 5 meet, right sides together. Match the elbow notches.',
          'The back seam of 4 is a little longer. Pin the ends and the notch, and spread the extra round the elbow, with no tucks.',
          'Sew from the top down to the hem, with 4 underneath. Press the seam open.',
          'Turn the sleeve right side out: it bends at the elbow, like an arm. Make the second one: you need a left and a right.']),
  j10=dict(h='Ease stitches on the cap', lines=['The cap is the round top of 4. It is {ce} longer than the armhole, so you ease it in.',
           'Set the longest stitch. Sew two rows on the cap of 4, between the notches, inside the allowance: one 1 cm from the edge, one 1.3 cm.',
           'Don’t sew back and forth at the ends. Leave 10 cm of thread hanging at each end.', 'Do the same on the other sleeve. Don’t pull the threads yet.']),
  j11=dict(h='Pin the sleeve into the armhole', lines=['Turn the jacket wrong side out. Keep the sleeve right side out and slide it into the armhole, so the right sides face each other.',
           'Check it is the right sleeve: its front seam towards the single notch on the front armhole, on 2, its back seam towards the double notch on the back, on 3.',
           'Pin the top notch of the cap on the shoulder seam, and the notch under 5 on the side seam.',
           'Pull the two threads on the wrong side of the cap gently, until it fits the armhole. Spread the fullness evenly and pin every 2 cm: smooth, no tucks.']),
  j12=dict(h='Sew the sleeve in', lines=['Sew 1.5 cm from the edge, all round the armhole, with the sleeve on top so you can see the cap. Start at the side seam.',
           'Go slowly over the cap. If a tuck forms, stop with the needle down, lift the foot, smooth the fabric and go on.',
           'Turn the jacket right side out and look: the cap should be round and smooth. If there is a tuck, unpick a few cm and sew it again.',
           'Pull out the ease threads if they show. Set the other sleeve in the same way.']),
  j13=dict(h='Sleeve heads', lines=['Fold each 3 × {strip} strip in two lengthways.',
           'Turn the jacket wrong side out. Lay a strip along the top of the cap, on the sleeve side of the seam, its middle at the shoulder seam.',
           'Sew it along the armhole seam, through the seam allowance only.', 'It fills out the cap, so it stays round. Do the other sleeve.']),
  j14=dict(h='Shoulder pads', lines=['Keep the jacket wrong side out. Hold a shoulder pad inside the shoulder, its thick straight edge towards the armhole.',
           'Put its middle on the shoulder seam of 1 and 3, and its edge 1 cm past the armhole seam, into the sleeve.',
           'Pin it from the outside. Try the jacket on and check that the shoulder looks smooth.',
           'Sew the pad to the seam allowances of the shoulder and the armhole by hand, with loose stitches that don’t pull. Then the other one.']),
  j15=dict(h='The lining: the body', lines=['Sew the lining like the jacket, but with no stay tape, zigzag, pads or sleeve heads.',
           'Princess seams: lining 2 on lining 1, right sides together, bust notch on bust notch. Sew and press open.',
           'Lining 3 is one piece, 3 cm wider in the middle. Fold that extra into a pleat at the centre back, so the lining is as wide as the jacket back. Tack it at the neck with a few hand stitches in the allowance.',
           'Sew the shoulders and the side seams, 3 to 1 and 3 to 2. Press them open.']),
  j16=dict(h='The lining sleeves', lines=['Sew the lining sleeves like the jacket sleeves: 4 to 5, the front seam first, then the back seam.',
           'On one lining sleeve, leave 15 cm open in the back seam. Sew 3 stitches back and forth at both ends of the gap. You turn the jacket through it at the end.',
           'Set the lining sleeves into the lining armholes like the jacket sleeves: ease stitches, notches, pins.', 'Press the seams. The lining is now a second jacket, without pads.']),
  j17=dict(h='Front edges and neck', lines=['Turn the jacket right side out and the lining wrong side out.',
           'Pull the lining over the jacket, right sides together: shoulder seam on shoulder seam, neck on neck, front edge on front edge.',
           'Pin up one front edge, round the neck and down the other front edge, every 5 cm.',
           'Sew 1.5 cm from the edge: up the front edge of 1, round the neck of 1 and 3, and down the other front edge. Leave the hems open.']),
  j18=dict(h='Turn and press the edges', lines=['Trim the allowance to 7 mm. Cut the corners off where the front edges meet the neck.',
           'Clip the neck curve: snips every 1.5 cm, up to 2 mm from the stitches.', 'Turn the lining to the inside. Push the corners out gently with a blunt pencil.',
           'Press the front edges and the neck under the pressing cloth, the seam exactly on the edge: the lining must not show from the outside.']),
  j19=dict(h='The sleeve hems', lines=['Turn up {hj} at the hem of each sleeve, 4 and 5, to the wrong side. Press a sharp crease.',
           'Reach in between the jacket and the lining, through the open hem. Find a sleeve and its lining sleeve.',
           'Pull the lining sleeve down to the edge of the sleeve’s hem, right sides together. Its seams must meet the sleeve’s seams: then it isn’t twisted.',
           'Pin and sew all round, 1.5 cm from the edge. Then the other sleeve.']),
  j20=dict(h='The body hem', lines=['Turn up {hj} along the hem of 1, 2 and 3, to the wrong side, and press.',
           'Lay the lower edge of the lining on the edge of the hem, right sides together, seam on seam. Pin.',
           'Sew from one front edge, all along the hem, to the other front edge, 1.5 cm from the edge.',
           'Now the jacket and the lining are joined all round. Only the gap in the lining sleeve is still open.']),
  j21=dict(h='Turn the jacket out', lines=['Reach into the gap in the lining sleeve and pull the whole jacket out through it, slowly.', 'Push out the sleeves and the corners of the front edges.',
           'Close the gap: fold its edges in 1.5 cm, lay the folds together and sew close to them, by machine or by hand.', 'Push the lining back inside the jacket.']),
  j22=dict(h='Jacket: finish the hems', lines=['Fold the hems of the body and the sleeves up again on their creases.',
           'Sew each hem to the jacket loosely by hand, catching only a thread of the fabric, so the stitches don’t show outside.',
           'The lining is a little longer than the jacket: it makes a soft fold above each hem. Leave that fold soft, don’t press it flat.',
           'Press the whole jacket under the pressing cloth. Done!']),
  s1=dict(h='Skirt: before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge, but {cb} at the centre back of 7, where the zip goes.',
          'Lay 8 and the two 9s wrong side up. Lay their interfacing on them, glue side down.', 'Cover with the pressing cloth and press 10 seconds in each place, without sliding the iron.',
          'Let them cool flat before you move them. Now the facings are firm.']),
  s2=dict(h='Hem bands and zip strips', lines=['Lay 6 and the two 7s wrong side up.',
          'Lay band 10 along the hem of 6, and a band 11 along the hem of each 7, glue side down, their lower edges on the cut edge.',
          'Lay a zip strip along the centre back of each 7, from the waist down: that is where the zip goes.', 'Press them on like the facings, under the pressing cloth.']),
  s3=dict(h='Stay tape and edges', lines=['Press stay tape along the waist of 6 and of both 7s, on the wrong side, over the sewing line. Now the curved waist can’t stretch.',
          'Zigzag or serge the edges of every fabric piece: 6, the two 7s, 8 and the two 9s.', 'Find the notch on the centre back of each 7: the zip ends there.']),
  s4=dict(h='The invisible zip', lines=['Open the zip. Press its teeth flat from the back with a cool iron, so they uncurl.',
          'Lay one side of the zip face down on the right side of one 7, the teeth {cb} from the centre back edge, the top just below the waist sewing line. Pin down to the zip notch.',
          'With the invisible zip foot, sew right next to the teeth, from the top down to the zip notch.',
          'Close the zip to see where it meets the other 7, open it, and sew the other side the same way. Closed, the two waist edges must be level.'],
          tip='Sew slowly. If the foot climbs onto the teeth, stop, lift it, and start again from there.'),
  s5=dict(h='Close the centre back', lines=['Close the zip and pull its loose end away from the seam.', 'Pin the two 7s right sides together below the zip, from the zip notch down to the hem.',
          'Sew from the end of the zip stitching down to the hem, {cb} from the edge, as close to the zip stitching as you can.',
          'Press the seam open. From the outside you should see no zip, only a seam and the pull.']),
  s6=dict(h='The side seams', lines=['Lay 6 on a 7, right sides together, side edge on side edge, the hip notches together.', 'Pin at the waist, the notch, the hem and every 10 cm.',
          'Sew from the waist down to the hem. Sew the other side with the other 7.', 'Press the seams open. The skirt is now a tube, closed by the zip.']),
  s7=dict(h='The facing', lines=['Lay 8 on a 9, right sides together, side edge on side edge. Sew.', 'Do the same with the other 9.',
          'Press the seams open. The facing is now one curved band, open at the centre back.']),
  s8=dict(h='The lining', lines=['Lay lining 6 on the two lining 7s, right sides together, side edge on side edge. Sew the side seams.',
          'Pin the centre back of the two lining 7s. Sew it only below the zip notch, {cb} from the edge, down to the hem. Above, it stays open for the zip.', 'Press the seams open.']),
  s9=dict(h='The lining on the facing', lines=['Lay the top edge of the lining on the lower edge of the facing, right sides together, side seam on side seam.',
          'Pin and sew all along, from one centre back end to the other.', 'Press the seam towards the lining.',
          'Now the facing and the lining are one piece, open at the centre back above the zip notch.']),
  s10=dict(h='The waist: the zip ends', lines=['Lay the facing, with the lining hanging from it, on the skirt, right sides together: its top edge on the waist, side seams on side seams.',
           'At each centre back end, lay the edge of 9 and of the lining on the zip tape. Pin.',
           'Sew them to the zip tape, {cb} from the edge, from the waist down to the zip notch. Follow the zip stitching.']),
  s11=dict(h='The waist: sew round', lines=['Pin the waist all round every 5 cm, the facing on the skirt.', 'Sew all round the waist, 1.5 cm from the edge, from one zip end to the other.',
           'Trim the allowance to 7 mm and cut the corners off at the zip.', 'Clip the curve every 1.5 cm, up to 2 mm from the stitches.']),
  s12=dict(h='Turn and understitch', lines=['Turn the facing to the inside and push out the corners at the zip.',
           'Understitch: open the facing out again, push both allowances towards it, and sew them to the facing, 3 mm from the seam, as far round as you can.',
           'Fold the facing back in and press the waist, the seam exactly on the edge.',
           'Stitch in the ditch: from the outside, sew exactly in each side seam, as far down as the facing goes. It holds the facing inside.']),
  s13=dict(h='Skirt: the hem', lines=['Turn up {hs} at the hem of 6 and 7, to the wrong side, and press.', 'Pin every 10 cm, the pins across the hem.',
           'From the outside, topstitch {tp} above the folded edge, all round. Go slowly and keep the line straight: it shows.', 'Press under the pressing cloth.']),
  s14=dict(h='The lining hem', lines=['Turn the lower edge of the lining under 1 cm, then 1 cm again, and press. Sew close to the inner fold.',
           'Hanging inside, the lining ends 2.5 cm above the hem of the skirt.',
           'Join the lining to the skirt at each side seam, near the hem, with a thread chain 2 cm long. It keeps the lining in place but lets it move.',
           'Press the whole skirt under the pressing cloth. Done!'])),
 'it': dict(title='Giacca Gabbie e gonna Jennie nella mia taglia', desc='I miei cartamodelli per una giacca corta foderata con la manica in due pezzi e una gonna corta svasata, ricavati dai video di Dressmaking Amóre: i PDF, la stoffa, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Giacca Gabbie e gonna Jennie', lead='Una giacca corta foderata e una gonna corta svasata. I miei cartamodelli nella mia taglia, dai video di Dressmaking Amóre, con ogni passo spiegato.',
             how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.',
             level='Nuovo nella giacca: la manica in due pezzi, le spalline e la fodera completa. La gonna Jennie da sola è 2 su 5: un buon primo capo.', who='Dressmaking Amóre su YouTube'),
  fabric=dict(h='La stoffa della giacca', lead='La giacca ha due stoffe: una fuori e la fodera dentro. Si tagliano tutte e due dagli stessi cinque pezzi.',
              rows=[('Stoffa', 'Un tweed, un bouclé o una lana media, tessuti e non elastici. Deve lasciarsi ripartire intorno alla testa della manica senza pieghe, e la lana lo fa bene.'),
                    ('Peso', 'Medio: da circa 250 a 400 g al metro quadro. Morbida in mano, ma tiene la forma quando la appendi.'),
                    ('Fodera', 'Fodera di viscosa, cupro o acetato: liscia e scivolosa, così la giacca scivola sopra una maglia.'),
                    ('Evita', 'Le stoffe elastiche come il jersey e quelle rigide come jeans o tela: la testa della manica non si ripartisce. Per la fodera, il poliestere economico che non traspira.'),
                    ('Prova', 'Stringi un angolo in mano per qualche secondo. Un buon tweed o una buona lana tornano a posto quasi senza grinze.')],
              extra=[('Fodera', '{jl}, alta 140 o 150 cm.'), ('Nastro', 'Nastro termoadesivo largo da 1 a 1,5 cm, {tj}, per lo scollo e i bordi davanti.'),
                     ('Spalline', 'Un paio di spalline sottili per maniche a giro, spesse circa 1 cm.'), ('Rollini', 'Teletta morbida o ovatta sottile per 2 strisce di 3 × {strip}.'),
                     ('Filo', 'Filo di poliestere del colore della stoffa.')],
              tip='Ogni quantità è il piazzamento più corto trovato sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi. Il pezzo 1 ci sta capovolto: va bene per tweed, bouclé e lana, non per una stampa con un sopra e un sotto.'),
  sfabric=dict(h='La stoffa della gonna', lead='La gonna ha una stoffa fuori, la fodera dentro e la teletta per le paramonture e l’orlo. Nella stessa stoffa della giacca, le due fanno un tailleur.',
               rows=[('Stoffa', 'Un tweed, un bouclé o una lana di peso medio, tessuti e non elastici. La stessa della giacca, o un’altra.'),
                     ('Peso', 'Medio, come la giacca: da circa 250 a 400 g al metro quadro.'),
                     ('Fodera', 'Voile di cotone o viscosa: sottile, liscia e fresca.'),
                     ('Evita', 'Le stoffe elastiche: la zip invisibile fa le onde. E quelle molto spesse: in vita, con la paramontura e la zip, diventano troppo gonfie.'),
                     ('Prova', 'Tira piano la stoffa in largo e in lungo. Non deve allungarsi.')],
               extra=[('Fodera', '{sl}, alta 140 o 150 cm.'), ('Teletta', 'Teletta termoadesiva tessuta, alta 90 cm: {si}. Per le paramonture, le strisce dell’orlo e due strisce per la zip.'),
                      ('Zip', 'Una zip invisibile da {zl} e il piedino per zip invisibili della tua macchina.'), ('Nastro', 'Nastro termoadesivo largo da 1 a 1,5 cm, {tk}, per la vita.'),
                      ('Filo', 'Filo di poliestere del colore della stoffa.')],
               tip='Giacca e gonna dalla stessa stoffa: {b}, alta 140 o 150 cm, invece di {js} comprate a parte. Le pagine {a} e {b2} mostrano dove va ogni pezzo.'),
  credit=dict(h='Da dove vengono', lines=['La giacca Gabbie e la gonna Jennie sono modelli di Dressmaking Amóre. Lei vende i cartamodelli in tutte le taglie, con le sue istruzioni: la giacca nel {shop}, la gonna nel {etsy}.',
              'I suoi video mostrano i pezzi e come li cuce: {v1} e {v2}. Il video in copertina è la sua giacca.',
              'Questa guida e i miei PDF non sono i suoi cartamodelli. Ho disegnato le forme nella mia taglia da quello che mostrano i video. I disegni e le parole sono miei.'],
              tip='Per un’altra taglia, o per le sue istruzioni complete, compra i suoi cartamodelli.', links=('suo negozio', 'suo negozio Etsy', 'la giacca su YouTube', 'la gonna su YouTube')),
  pdf=dict(h='I PDF', lead='A grandezza naturale su fogli A4, solo nero, con il margine di cucitura di 1,5 cm e gli orli già compresi. Tocca un nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], names=('Giacca Gabbie', 'Gonna Jennie'), pieces=('da 1 a 5, e la fodera dagli stessi pezzi', 'da 6 a 11, e la fodera da 6 e 7'), lining='e {l} di fodera',
           tip='I pezzi sono numerati di seguito nei due PDF: da 1 a 5 la giacca, da 6 a 11 la gonna. Così un numero indica sempre un solo pezzo, anche se tagli tutte e due dalla stessa stoffa.'),
  look=dict(h='La giacca', lines=['Una giacca corta e dritta che finisce sopra la vita. I due davanti si incontrano bordo a bordo, senza bottoni.',
            'Davanti, un taglio princesse va dal giro manica sopra il seno: 1 è il davanti, 2 il fianco davanti.',
            'Il dietro, 3, è in due metà con una cucitura al centro.',
            'La manica è in due pezzi, 4 sopra e 5 sotto, così si piega al gomito come il braccio. Spalline sottili sostengono la spalla.',
            'Dentro c’è una fodera fatta degli stessi pezzi. È cucita alla giacca tutto intorno, così nessun bordo si vede.']),
  skirt=dict(h='La gonna', lines=['Una gonna corta svasata, lunga {len} dalla vita. Non ha pinces: la forma è nella curva della vita e dei fianchi.',
             '6 è il davanti, tagliato in piega. 7 è il dietro, in due metà con una zip invisibile al centro.',
             'Dentro, la vita è rifinita con le paramonture, 8 e 9. La fodera è attaccata a loro.',
             'L’orlo è risvoltato di {hem} e impunturato dal dritto, {tp} sopra il bordo.']),
  pieces=dict(h='I pezzi della giacca', names=['Davanti', 'Fianco davanti', 'Dietro', 'Sopramanica', 'Sottomanica'],
              cut=['2. Fodera: 2, corta', '2. Fodera: 2, corta', '2. Fodera: 1 in piega, corta', '2. Fodera: 2, corta', '2. Fodera: 2, corta'],
              tip='Il foglio A ha 1, 2 e 3, il foglio B la manica, 4 e 5. Misura ogni pezzo di carta quando è incollato: in larghezza nel punto più largo e dall’alto in basso. Se è più di 3 mm diverso dalla tabella, le pagine non sono state stampate al 100%.'),
  spieces=dict(h='I pezzi della gonna', names=['Davanti', 'Dietro', 'Paramontura davanti', 'Paramontura dietro', 'Striscia orlo davanti', 'Striscia orlo dietro'],
               cut=['1 in piega. Fodera: 1 in piega, tra le linee tratteggiate', '2. Fodera: 2, tra le linee tratteggiate', '1 in piega, e 1 in teletta', '2, e 2 in teletta', 'Solo teletta: 1 in piega', 'Solo teletta: 2'],
               tip='Il foglio C ha 6 e 7, il foglio D da 8 a 11. Un pezzo in piega qui è largo la metà: aperto, è largo il doppio. Le due strisce di teletta per la zip, {zs}, non hanno un pezzo di carta: misurale e tagliale.'),
  words=dict(h='Parole che incontrerai', words=G.WORDS),
  words2=dict(h='Parole di questa giacca e gonna', words=[('Fodera', 'Una stoffa sottile e liscia cucita dentro. Nasconde le cuciture e fa scivolare la giacca.'),
              ('Paramontura', 'Una fascia di stoffa che rifinisce la vita della gonna all’interno: qui 8 e 9.'),
              ('Taglio princesse', 'Una lunga cucitura curva dal giro manica sopra il seno, tra 1 e 2. Dà forma alla giacca senza pinces.'),
              ('Ripartire', 'Cucire un bordo un po’ più lungo su uno più corto, distribuendo la stoffa in più, senza pieghe.'),
              ('Punti lunghi', 'Il punto più lungo della macchina, senza punti indietro. Tirando il filo, la stoffa si ripartisce.'),
              ('Testa della manica', 'La parte alta e tonda della manica, che entra nel giro manica.'), ('Rollino', 'Una striscia morbida cucita dentro la testa della manica, perché resti tonda.'),
              ('Spallina', 'Un cuscinetto sottile cucito dentro la spalla. Tiene la linea della spalla.'), ('Nastro termoadesivo', 'Un nastro stretto da stirare. Impedisce a un bordo di allargarsi.'),
              ('Incidere', 'Fare piccoli tagli nel margine di una curva, fino a 2 mm dai punti, perché stia piatta.'),
              ('Cucire nel solco', 'Cucire dal dritto esattamente dentro una cucitura, così i punti si nascondono.'), ('Impuntura', 'Una fila di punti sul dritto, lungo un bordo. Si vede.'),
              ('Cuscino da sarto', 'Un cuscino rigido e tondo per stirare le cuciture curve. Va bene anche un asciugamano arrotolato.'),
              ('Catenella di filo', 'Una corta catenella di anelli di filo che unisce la fodera alla gonna ma la lascia muovere.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il piedino normale e il piedino per zip invisibili. Una taglia e cuci aiuta, ma va bene anche lo zigzag.',
             'Forbici da stoffa, forbici da carta, e forbicine appuntite per le tacche e le incisioni.', 'Spilli, un metro da sarta, un righello lungo, e gesso da sarta o un pennarello lavabile.',
             'Un ferro da stiro, l’asse, un panno da stiro (va bene uno strofinaccio di cotone) e un cuscino da sarto o un asciugamano arrotolato. Lana e tweed vogliono il panno, se no diventano lucidi.',
             'Un ago per cucire a mano, filo del colore della stoffa e uno scucitore.', 'Una stampante e del nastro adesivo per i PDF.']),
  print=dict(h='Stampa e incolla i PDF', lines=['Stampa la pagina 1 di ogni PDF al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere esattamente 5 cm.',
             'Se lo è, stampa il resto nello stesso modo: la giacca ha {pj} pagine, la gonna {ps}.',
             'Giacca: le pagine da 6 a 13 sono il foglio A (1, 2, 3), da 14 a 22 il foglio B (4, 5). Gonna: da 6 a 13 il foglio C (6, 7), da 14 a 17 il foglio D (da 8 a 11).',
             'Incolla ogni foglio da solo. Disponi le sue pagine come nella mappa a pagina 3 del suo PDF. Un trattino nella mappa è una pagina vuota che non si stampa.',
             'Taglia i margini segnati “cut here” esattamente sulla sottile linea della cornice. Metti ogni bordo tagliato sulla cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla. Poi ritaglia i pezzi sulla linea esterna continua.']),
  fit=dict(h='Come vestono', lines=['Giacca: {eb} più del mio seno, così c’è posto per una maglia sotto. Scende dritta dal seno, senza segnare la vita.',
           'Manica: {se} più del mio braccio. La testa della manica è {ce} più lunga del giro manica: la ripartisci liscia, senza arricciare.',
           'Spalle: alzate di {pad} per spalline sottili. La spalla dietro è {be} più lunga di quella davanti: ripartisci anche quella. Dà spazio sopra la scapola.',
           'Gonna: {we} più della mia vita, così sta in vita, e {he} più dei miei fianchi, così li sfiora.'],
           tip='Cuci prima una prova di ognuna in stoffa economica, senza fodera. Appunta le spalline nella giacca e la zip nella gonna. Controlla il seno, le spalle, la lunghezza della manica col braccio piegato, la vita e le lunghezze. Gonna troppo stretta o troppo larga: stringi o allarga sui fianchi.'),
  fold=dict(h='Piega la stoffa', lines=['Prima lava e asciuga la fodera, e vaporizza la lana o il tweed con il ferro: la prima volta si restringono.',
            'Piega la stoffa in due per il lungo, cimosa su cimosa, il dritto dentro. Piega allo stesso modo la fodera e la teletta.',
            'Alcuni pezzi vanno sulla piega, con un bordo esattamente lì: 6 e 8 nella stoffa, 6 nella fodera della gonna, 3 nella fodera della giacca, 8 e 10 nella teletta. Lì non tagliare lungo la piega: aperto, ognuno è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta sui due strati. Così hai la coppia, un sinistro e un destro.',
            'Tieni ogni freccia del drittofilo parallela alla piega: misura dalle due punte della freccia alla piega. Le due misure devono essere uguali.']),
  cutj=dict(h='Giacca, stoffa alta 140 cm', lines=['Piegata, è larga {fw} cm. I cinque pezzi della giacca occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
            'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
            '“Sopra” è il lato della spalla e dello scollo di 1, 2 e 3, e la testa tonda delle maniche 4 e 5.',
            'Nessun pezzo va sulla piega: ognuno si taglia una volta sui due strati. Il 4 tocca la piega con un bordo: lì taglia anche lungo la piega, così i due pezzi si separano.'],
            tip='Drittofilo: misura da tutte e due le punte della freccia fino alla piega. Le due misure devono essere uguali.'),
  cutj2=dict(h='Giacca, stoffa alta 150 cm', lines=['Piegata, è larga {fw} cm. I pezzi stanno come su 140 cm e occupano gli stessi {L}: compra {B}. La larghezza in più resta libera vicino alle cimose.',
             'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
             '“Sopra” è il lato della spalla di 1, 2 e 3, e la testa di 4 e 5. Taglia lungo la piega dove la tocca il 4.']),
  linj=dict(h='Giacca, fodera alta 140 cm', lines=['I pezzi della fodera sono di nuovo da 1 a 5, un po’ più corti: piega indietro la carta sulla linea rossa tratteggiata vicino all’orlo, o ricalca ogni pezzo fino a lì.',
            'Piegata, la fodera è larga {fw} cm. I pezzi occupano {L}: compra {B}.',
            'La fodera 3 va sulla piega, con il bordo del centro dietro, la linea di taglio, esattamente lì. Aperta, la fodera del dietro è un pezzo solo, 3 cm più largo al centro: una piega che lascia muovere.',
            'Ogni altro pezzo si taglia sui due strati. L’1 tocca la piega in un punto: lì taglialo libero.'],
            tip='“Sopra” è come sulla stoffa: il lato della spalla di 1, 2 e 3, la testa di 4 e 5.'),
  linj2=dict(h='Giacca, fodera alta 150 cm', lines=['Piegata, è larga {fw} cm. I pezzi stanno come su 140 cm e occupano gli stessi {L}: compra {B}.',
             'Piega indietro la carta sulla linea tratteggiata, o ricalcala: la fodera è un po’ più corta. La fodera 3 va sulla piega con il bordo del centro dietro.',
             '“Sopra” è il lato della spalla di 1, 2 e 3, la testa di 4 e 5.']),
  cuts=dict(h='Gonna, stoffa alta 140 cm', lines=['Piegata, è larga {fw} cm. I quattro pezzi della gonna occupano {L} della lunghezza: compra {B}.',
            '6 e 8 vanno sulla piega, con il bordo FOLD esattamente lì. 7 e 9 si tagliano una volta sui due strati: un sinistro e un destro.',
            'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
            '“Sopra” è il bordo della vita di ogni pezzo della gonna. Il 7 sta con la vita lontano dal bordo tagliato.']),
  cuts2=dict(h='Gonna, stoffa alta 150 cm', lines=['Piegata, è larga {fw} cm. I pezzi stanno come su 140 cm e occupano gli stessi {L}: compra {B}.',
             '6 e 8 sulla piega, 7 e 9 sui due strati. “Sopra” è il bordo della vita.']),
  lins=dict(h='Gonna, fodera alta 140 cm', lines=['La fodera della gonna è la parte di 6 e 7 tra le due linee rosse tratteggiate: sotto la paramontura in alto, più corta all’orlo. Piega indietro la carta sulle due linee, o ricalcala.',
            'Piegata, la fodera è larga {fw} cm. I pezzi occupano {L}: compra {B}.', 'Il 6 va sulla piega, il 7 sui due strati. “Sopra” è il lato della vita di ogni pezzo.']),
  lins2=dict(h='Gonna, fodera alta 150 cm', lines=['Piegata, è larga {fw} cm. I pezzi stanno come su 140 cm e occupano gli stessi {L}: compra {B}.', 'Il 6 sulla piega, il 7 sui due strati. “Sopra” è il lato della vita.']),
  inter=dict(h='Gonna, teletta alta 90 cm', lines=['Piega la teletta in due come la stoffa, il lato colla dentro: il lato colla è ruvido o lucido. Piegata, è larga {fw} cm. I pezzi occupano {L}: compra {B}.',
             '8 e 10 vanno sulla piega, 9 e 11 sui due strati. L’11 ha un bordo sulla piega: lì taglia lungo la piega, così ne hai due.',
             's: due strisce di {zs}, una per ogni lato della zip, tagliate una volta sui due strati.',
             '“Sopra” è il bordo della vita di 8 e 9, e su 10 e 11 il bordo lungo che non è l’orlo.']),
  both=dict(h='Giacca e gonna, stoffa alta 140 cm', lines=['Tutte e due da un solo pezzo: piegata, è larga {fw} cm, e i nove pezzi occupano {L}: compra {B}, invece di {js} per le due a parte.',
            'I pezzi della gonna sono quelli più scuri. 6 e 8 vanno sulla piega, ogni altro pezzo sui due strati. Taglia lungo la piega dove la tocca il 4.',
            'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
            '“Sopra” è il lato della spalla di 1, 2 e 3, la testa di 4 e 5, e la vita da 6 a 9.'],
            tip='Fodera e teletta non cambiano: tagliale come nelle pagine prima.'),
  both2=dict(h='Giacca e gonna, stoffa alta 150 cm', lines=['Piegata, è larga {fw} cm. I pezzi stanno quasi come su 140 cm e occupano gli stessi {L}: compra {B}. Solo il 3 e il 7 si spostano un po’: segui la tabella.',
             'I pezzi della gonna sono quelli più scuri. 6 e 8 sulla piega, ogni altro pezzo sui due strati. Taglia lungo la piega dove la tocca il 4.',
             '“Sopra” è il lato della spalla di 1, 2 e 3, la testa di 4 e 5, e la vita da 6 a 9.']),
  mark=dict(h='Taglia e segna', lines=['Appunta i pezzi di carta dove dice la tabella, controlla le frecce del drittofilo, poi taglia sulla linea continua sui due strati, con tagli lunghi e regolari.',
            'Fai un taglietto di 3 mm in ogni tacca. Non più profondo. Due tacche vicine segnano il dietro del giro manica.',
            'Sul dietro della gonna, il 7, la tacca sul centro dietro segna dove finisce la zip.',
            'Il tweed spesso è uguale dai due lati. Segna il rovescio di ogni pezzo con una crocetta di gesso.',
            'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai quale è quale.']),
  j1=dict(h='Giacca: prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo se il passo non dice altro: segui la linea 1,5 sulla placca dell’ago.',
          'All’inizio e alla fine di ogni cucitura, fai 3 punti indietro e poi di nuovo avanti, così non si apre.',
          'Fai lo zigzag o sorfila ogni bordo dei pezzi di stoffa da 1 a 5, un pezzo alla volta. Il tweed si sfilaccia molto. La fodera non ne ha bisogno.',
          'Dritto contro dritto vuol dire che i due lati belli si guardano. Cuci sul rovescio.'],
          tip='Stira ogni cucitura appena cucita, prima del passo dopo: appoggia il ferro, sollevalo, spostalo. Su lana e tweed usa il panno da stiro.'),
  j2=dict(h='Nastro su scollo e bordi davanti', lines=['Metti i due 1 e i due 3 con il rovescio in su.',
          'Taglia il nastro termoadesivo per lo scollo di ogni 1 e 3, e per il bordo davanti di ogni 1: il bordo lungo e dritto al centro davanti.',
          'Appoggialo con la colla in giù, in modo che copra la linea di cucitura, a 1,5 cm dal bordo. Sullo scollo curvo, giralo un po’ alla volta.',
          'Stiralo qualche secondo in ogni punto, senza far scivolare il ferro. Ora lo scollo e i bordi davanti non si allargano più.']),
  j3=dict(h='I davanti: il taglio princesse', lines=['Metti il 2 sull’1, dritto contro dritto, lungo il taglio princesse: i lunghi bordi curvi. Fai combaciare le tacche del seno.',
          'Appunta alla tacca e alle due estremità, poi ogni 5 cm. I due bordi curvano in versi opposti: tieni pari i bordi, non i pezzi piatti.',
          'Cuci a 1,5 cm dal bordo, piano nella curva, tenendo i bordi pari.',
          'Fai lo stesso con l’altro 1 e l’altro 2. Metti i due davanti uno accanto all’altro: uno deve essere sinistro, l’altro destro.']),
  j4=dict(h='Stira i tagli princesse', lines=['Incidi il margine dove curva di più: piccoli tagli ogni 1,5 cm, fino a 2 mm dai punti. Non tagliare mai i punti.',
          'Metti la cucitura sul cuscino da sarto, o su un asciugamano arrotolato, con il rovescio in su.', 'Stira la cucitura aperta, un margine per parte, sotto il panno da stiro.',
          'Gira il pezzo: dal dritto la cucitura deve essere liscia, senza pieghe, e il davanti deve curvare sopra il seno.']),
  j5=dict(h='Il dietro', lines=['Metti i due 3 dritto contro dritto, i bordi del centro dietro pari: i lunghi bordi dritti.', 'Appunta allo scollo, all’orlo e ogni 10 cm in mezzo.',
          'Cuci dallo scollo fino all’orlo, a 1,5 cm dal bordo.', 'Stira la cucitura aperta. Ora il dietro è un pezzo solo.']),
  j6=dict(h='Le spalle', lines=['Metti il dietro sui davanti, dritto contro dritto, spalla su spalla: il 3 sull’1.',
          'La spalla dietro è {be} più lunga. Appunta prima le due estremità, poi il centro, e distribuisci la lunghezza in più tra gli spilli.',
          'Cuci con il dietro sotto, verso la macchina: i suoi dentini aiutano a ripartirlo. Controlla che non si formino pieghe.', 'Cuci l’altra spalla. Stira tutte e due le cuciture aperte.']),
  j7=dict(h='I fianchi', lines=['Metti il 3 sul 2, dritto contro dritto, fianco su fianco, gli orli pari.', 'Appunta e cuci dal giro manica fino all’orlo.',
          'Cuci l’altro fianco. Stira tutte e due le cuciture aperte.', 'Ora il corpo è un pezzo solo con due giri manica, aperto davanti.']),
  j8=dict(h='Le maniche: la cucitura davanti', lines=['Ogni manica ha due pezzi: 4, la sopramanica, e 5, la sottomanica. Ognuno ha una cucitura davanti, il bordo lungo più corto, e una dietro, quello più lungo.',
          'Metti il 5 sul 4, dritto contro dritto, cucitura davanti su cucitura davanti. Fai combaciare le tacche del gomito.', 'Appunta e cuci dall’alto fino all’orlo. Stira la cucitura aperta.',
          'Fai la seconda manica nello stesso modo, con l’altro 4 e l’altro 5.']),
  j9=dict(h='Le maniche: la cucitura dietro', lines=['Piega la manica in modo che le cuciture dietro di 4 e 5 si incontrino, dritto contro dritto. Fai combaciare le tacche del gomito.',
          'La cucitura dietro del 4 è un po’ più lunga. Appunta le estremità e la tacca, e distribuisci la lunghezza in più intorno al gomito, senza pieghe.',
          'Cuci dall’alto fino all’orlo, con il 4 sotto. Stira la cucitura aperta.',
          'Rivolta la manica sul dritto: si piega al gomito, come un braccio. Fai la seconda: ti servono una sinistra e una destra.']),
  j10=dict(h='Punti lunghi sulla testa della manica', lines=['La testa è la parte alta e tonda del 4. È {ce} più lunga del giro manica, quindi va ripartita.',
           'Scegli il punto più lungo. Cuci due file sulla testa del 4, tra le tacche, dentro il margine: una a 1 cm dal bordo, una a 1,3 cm.',
           'Non fare punti indietro alle estremità. Lascia 10 cm di filo a ogni estremità.', 'Fai lo stesso sull’altra manica. Non tirare ancora i fili.']),
  j11=dict(h='Appunta la manica nel giro manica', lines=['Rivolta la giacca sul rovescio. Tieni la manica sul dritto e infilala nel giro manica, così i due dritti si guardano.',
           'Controlla che sia la manica giusta: la cucitura davanti verso la tacca singola del giro manica davanti, sul 2, quella dietro verso la tacca doppia del dietro, sul 3.',
           'Appunta la tacca in cima alla testa sulla cucitura della spalla, e la tacca sotto il 5 sulla cucitura del fianco.',
           'Tira piano i due fili sul rovescio della testa finché entra nel giro manica. Distribuisci la stoffa in più e appunta ogni 2 cm: liscia, senza pieghe.']),
  j12=dict(h='Cuci la manica', lines=['Cuci a 1,5 cm dal bordo tutto il giro manica, con la manica sopra, così vedi la testa. Comincia dalla cucitura del fianco.',
           'Vai piano sulla testa. Se si forma una piega, fermati con l’ago giù, alza il piedino, liscia la stoffa e riparti.',
           'Rivolta la giacca sul dritto e guarda: la testa deve essere tonda e liscia. Se c’è una piega, scuci qualche cm e ricuci.',
           'Togli i fili dei punti lunghi se si vedono. Monta l’altra manica nello stesso modo.']),
  j13=dict(h='I rollini', lines=['Piega ogni striscia di 3 × {strip} in due per il lungo.',
           'Rivolta la giacca sul rovescio. Appoggia una striscia lungo la parte alta della testa, dal lato della manica, il centro sulla cucitura della spalla.',
           'Cucila lungo la cucitura del giro manica, solo sul margine.', 'Riempie la testa, così resta tonda. Fai l’altra manica.']),
  j14=dict(h='Le spalline', lines=['Tieni la giacca sul rovescio. Metti una spallina dentro la spalla, con il bordo dritto e spesso verso il giro manica.',
           'Il suo centro va sulla cucitura della spalla di 1 e 3, il bordo 1 cm oltre la cucitura del giro manica, verso la manica.',
           'Appuntala da fuori. Prova la giacca e controlla che la spalla sia liscia.',
           'Cucila a mano ai margini della spalla e del giro manica, con punti morbidi che non tirano. Poi l’altra.']),
  j15=dict(h='La fodera: il corpo', lines=['Cuci la fodera come la giacca, ma senza nastro, zigzag, spalline e rollini.',
           'Tagli princesse: la fodera 2 sulla fodera 1, dritto contro dritto, tacca del seno su tacca. Cuci e stira aperto.',
           'La fodera 3 è un pezzo solo, 3 cm più largo al centro. Piega quella stoffa in più in una piega al centro dietro, così la fodera è larga come il dietro della giacca. Fissala allo scollo con qualche punto a mano nel margine.',
           'Cuci le spalle e i fianchi, il 3 con l’1 e il 3 con il 2. Stirali aperti.']),
  j16=dict(h='Le maniche della fodera', lines=['Cuci le maniche della fodera come quelle della giacca: 4 con 5, prima la cucitura davanti, poi quella dietro.',
           'Su una manica della fodera, lascia 15 cm aperti nella cucitura dietro. Fai 3 punti avanti e indietro alle due estremità dell’apertura. Alla fine rivolti la giacca da lì.',
           'Monta le maniche della fodera nei giri manica della fodera, come quelle della giacca: punti lunghi, tacche, spilli.', 'Stira le cuciture. Ora la fodera è una seconda giacca, senza spalline.']),
  j17=dict(h='Bordi davanti e scollo', lines=['Rivolta la giacca sul dritto e la fodera sul rovescio.',
           'Infila la fodera sopra la giacca, dritto contro dritto: spalla su spalla, scollo su scollo, bordo davanti su bordo davanti.',
           'Appunta su per un bordo davanti, intorno allo scollo e giù per l’altro bordo davanti, ogni 5 cm.',
           'Cuci a 1,5 cm dal bordo: su per il bordo davanti dell’1, intorno allo scollo di 1 e 3, e giù per l’altro bordo davanti. Lascia aperti gli orli.']),
  j18=dict(h='Rivolta e stira i bordi', lines=['Rifila il margine a 7 mm. Taglia gli angoli dove i bordi davanti incontrano lo scollo.',
           'Incidi la curva dello scollo: taglietti ogni 1,5 cm, fino a 2 mm dai punti.', 'Gira la fodera dentro. Spingi fuori gli angoli con delicatezza, con una matita senza punta.',
           'Stira i bordi davanti e lo scollo sotto il panno, con la cucitura esattamente sul bordo: la fodera non deve vedersi da fuori.']),
  j19=dict(h='Gli orli delle maniche', lines=['Risvolta {hj} all’orlo di ogni manica, 4 e 5, verso il rovescio. Stira una piega netta.',
           'Infila la mano tra la giacca e la fodera, dall’orlo aperto. Trova una manica e la sua manica della fodera.',
           'Tira giù la manica della fodera fino al bordo dell’orlo della manica, dritto contro dritto. Le sue cuciture devono incontrare quelle della manica: così non è attorcigliata.',
           'Appunta e cuci tutto intorno, a 1,5 cm dal bordo. Poi l’altra manica.']),
  j20=dict(h='L’orlo del corpo', lines=['Risvolta {hj} lungo l’orlo di 1, 2 e 3, verso il rovescio, e stira.',
           'Appoggia il bordo basso della fodera sul bordo dell’orlo, dritto contro dritto, cucitura su cucitura. Appunta.',
           'Cuci da un bordo davanti, lungo tutto l’orlo, fino all’altro bordo davanti, a 1,5 cm dal bordo.',
           'Ora giacca e fodera sono unite tutto intorno. Resta aperta solo l’apertura nella manica della fodera.']),
  j21=dict(h='Rivolta la giacca', lines=['Infila la mano nell’apertura della manica della fodera e tira fuori da lì tutta la giacca, piano.', 'Spingi fuori le maniche e gli angoli dei bordi davanti.',
           'Chiudi l’apertura: ripiega i bordi di 1,5 cm, metti le pieghe una contro l’altra e cuci vicino a loro, a macchina o a mano.', 'Rimetti la fodera dentro la giacca.']),
  j22=dict(h='Giacca: finisci gli orli', lines=['Ripiega di nuovo gli orli del corpo e delle maniche sulle loro pieghe.',
           'Cuci ogni orlo alla giacca a mano, senza tirare, prendendo solo un filo della stoffa, così fuori i punti non si vedono.',
           'La fodera è un po’ più lunga della giacca: fa una piega morbida sopra ogni orlo. Lasciala morbida, non stirarla piatta.',
           'Stira tutta la giacca sotto il panno da stiro. Fatto!']),
  s1=dict(h='Gonna: prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo, ma a {cb} al centro dietro del 7, dove va la zip.',
          'Metti l’8 e i due 9 con il rovescio in su. Appoggia sopra la loro teletta, con la colla in giù.', 'Copri con il panno da stiro e premi 10 secondi in ogni punto, senza far scivolare il ferro.',
          'Lasciali raffreddare piatti prima di muoverli. Ora le paramonture sono rigide.']),
  s2=dict(h='Strisce dell’orlo e della zip', lines=['Metti il 6 e i due 7 con il rovescio in su.',
          'Appoggia la striscia 10 lungo l’orlo del 6, e una striscia 11 lungo l’orlo di ogni 7, con la colla in giù, il bordo basso sul bordo tagliato.',
          'Appoggia una striscia per la zip lungo il centro dietro di ogni 7, dalla vita in giù: lì va la zip.', 'Stirale come le paramonture, sotto il panno da stiro.']),
  s3=dict(h='Nastro e bordi', lines=['Stira il nastro termoadesivo lungo la vita del 6 e dei due 7, sul rovescio, sopra la linea di cucitura. Ora la vita curva non si allarga.',
          'Fai lo zigzag o sorfila i bordi di ogni pezzo di stoffa: il 6, i due 7, l’8 e i due 9.', 'Trova la tacca sul centro dietro di ogni 7: lì finisce la zip.']),
  s4=dict(h='La zip invisibile', lines=['Apri la zip. Stira i dentini piatti dal rovescio con il ferro tiepido, così si distendono.',
          'Appoggia un lato della zip a faccia in giù sul dritto di un 7, i dentini a {cb} dal bordo del centro dietro, la cima appena sotto la linea di cucitura della vita. Appunta fino alla tacca della zip.',
          'Con il piedino per zip invisibili, cuci proprio accanto ai dentini, dall’alto fino alla tacca della zip.',
          'Chiudi la zip per vedere dove arriva sull’altro 7, riaprila e cuci l’altro lato nello stesso modo. Chiusa, i due bordi della vita devono essere pari.'],
          tip='Cuci piano. Se il piedino sale sui dentini, fermati, sollevalo e riparti da lì.'),
  s5=dict(h='Chiudi il centro dietro', lines=['Chiudi la zip e tira la sua coda lontano dalla cucitura.', 'Appunta i due 7 dritto contro dritto sotto la zip, dalla tacca della zip fino all’orlo.',
          'Cuci dalla fine della cucitura della zip fino all’orlo, a {cb} dal bordo, più vicino che puoi alla cucitura della zip.',
          'Stira la cucitura aperta. Da fuori la zip non si deve vedere: solo una cucitura e il cursore.']),
  s6=dict(h='I fianchi', lines=['Metti il 6 su un 7, dritto contro dritto, fianco su fianco, le tacche dei fianchi insieme.', 'Appunta alla vita, alla tacca, all’orlo e ogni 10 cm.',
          'Cuci dalla vita fino all’orlo. Cuci l’altro fianco con l’altro 7.', 'Stira le cuciture aperte. Ora la gonna è un tubo, chiuso dalla zip.']),
  s7=dict(h='La paramontura', lines=['Metti l’8 su un 9, dritto contro dritto, fianco su fianco. Cuci.', 'Fai lo stesso con l’altro 9.',
          'Stira le cuciture aperte. Ora la paramontura è una fascia curva unica, aperta al centro dietro.']),
  s8=dict(h='La fodera', lines=['Metti la fodera 6 sulle due fodere 7, dritto contro dritto, fianco su fianco. Cuci i fianchi.',
          'Appunta il centro dietro delle due fodere 7. Cucilo solo sotto la tacca della zip, a {cb} dal bordo, fino all’orlo. Sopra resta aperto per la zip.', 'Stira le cuciture aperte.']),
  s9=dict(h='La fodera sulla paramontura', lines=['Appoggia il bordo alto della fodera sul bordo basso della paramontura, dritto contro dritto, fianco su fianco.',
          'Appunta e cuci per tutta la lunghezza, da un’estremità del centro dietro all’altra.', 'Stira la cucitura verso la fodera.',
          'Ora paramontura e fodera sono un pezzo solo, aperto al centro dietro sopra la tacca della zip.']),
  s10=dict(h='La vita: le estremità della zip', lines=['Appoggia la paramontura, con la fodera appesa sotto, sulla gonna, dritto contro dritto: il suo bordo alto sulla vita, fianchi su fianchi.',
           'A ogni estremità del centro dietro, appoggia il bordo del 9 e della fodera sul nastro della zip. Appunta.',
           'Cucili al nastro della zip, a {cb} dal bordo, dalla vita fino alla tacca della zip. Segui la cucitura della zip.']),
  s11=dict(h='La vita: cuci tutto il giro', lines=['Appunta tutta la vita ogni 5 cm, la paramontura sulla gonna.', 'Cuci tutto il giro della vita, a 1,5 cm dal bordo, da un’estremità della zip all’altra.',
           'Rifila il margine a 7 mm e taglia gli angoli alla zip.', 'Incidi la curva ogni 1,5 cm, fino a 2 mm dai punti.']),
  s12=dict(h='Rivolta e fai l’impuntura interna', lines=['Gira la paramontura dentro e spingi fuori gli angoli alla zip.',
           'Impuntura interna: riapri la paramontura, spingi i due margini verso di lei e cucili sulla paramontura, a 3 mm dalla cucitura, più in giro che puoi.',
           'Ripiega la paramontura dentro e stira la vita, con la cucitura esattamente sul bordo.',
           'Cuci nel solco: da fuori, cuci esattamente dentro ogni cucitura dei fianchi, fin dove arriva la paramontura. La tiene dentro.']),
  s13=dict(h='Gonna: l’orlo', lines=['Risvolta {hs} all’orlo del 6 e dei 7, verso il rovescio, e stira.', 'Appunta ogni 10 cm, gli spilli di traverso all’orlo.',
           'Da fuori, impuntura a {tp} sopra il bordo piegato, tutto intorno. Vai piano e tieni la linea dritta: si vede.', 'Stira sotto il panno da stiro.']),
  s14=dict(h='L’orlo della fodera', lines=['Ripiega il bordo basso della fodera di 1 cm, poi di nuovo di 1 cm, e stira. Cuci vicino alla piega interna.',
           'Appesa dentro, la fodera finisce 2,5 cm sopra l’orlo della gonna.',
           'Unisci la fodera alla gonna a ogni cucitura dei fianchi, vicino all’orlo, con una catenella di filo lunga 2 cm. Tiene la fodera a posto ma la lascia muovere.',
           'Stira tutta la gonna sotto il panno da stiro. Fatto!'])),
 'de': dict(title='Gabbie-Jacke und Jennie-Rock in meiner Größe', desc='Meine eigenen Schnitte für eine kurze gefütterte Jacke mit zweiteiligem Ärmel und einen kurzen ausgestellten Rock, nach den Videos von Dressmaking Amóre: die PDFs, der Stoff, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Gabbie-Jacke und Jennie-Rock', lead='Eine kurze gefütterte Jacke und ein kurzer ausgestellter Rock. Meine Schnitte in meiner Größe, nach Dressmaking Amóres Videos, jeder Schritt erklärt.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.',
             level='Neu bei der Jacke: zweiteiliger Ärmel, Schulterpolster, ganzes Futter. Der Rock allein ist 2 von 5: ein gutes erstes Stück.', who='Dressmaking Amóre auf YouTube'),
  fabric=dict(h='Der Stoff für die Jacke', lead='Die Jacke hat zwei Stoffe: einen außen und das Futter innen. Beide werden aus denselben fünf Teilen zugeschnitten.',
              rows=[('Stoff', 'Ein gewebter Tweed, Bouclé oder mittelschwerer Wollstoff, nicht dehnbar. Er muss sich an der Ärmelkugel ohne Falten einhalten lassen, und Wolle kann das gut.'),
                    ('Gewicht', 'Mittel: etwa 250 bis 400 g pro Quadratmeter. Weich in der Hand, aber er hält seine Form, wenn du ihn aufhängst.'),
                    ('Futter', 'Futterstoff aus Viskose, Cupro oder Acetat: glatt und rutschig, damit die Jacke über ein Oberteil gleitet.'),
                    ('Lieber nicht', 'Dehnbare Stoffe wie Jersey und steife wie Jeans oder Canvas: Die Ärmelkugel lässt sich nicht einhalten. Beim Futter kein billiges Polyester, das nicht atmet.'),
                    ('Test', 'Drück eine Ecke ein paar Sekunden in der Hand zusammen. Guter Tweed oder gute Wolle springt fast ohne Knitter zurück.')],
              extra=[('Futter', '{jl}, 140 oder 150 cm breit.'), ('Formband', 'Formband zum Aufbügeln, 1 bis 1,5 cm breit, {tj}, für den Ausschnitt und die Vorderkanten.'),
                     ('Polster', 'Ein Paar dünne Schulterpolster für eingesetzte Ärmel, etwa 1 cm dick.'), ('Ärmelfische', 'Weiche Einlage oder dünnes Volumenvlies für 2 Streifen 3 × {strip}.'),
                     ('Garn', 'Polyestergarn in der Farbe des Stoffs.')],
              tip='Jede Menge ist das kürzeste Schnittbild auf dem doppelt gelegten Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Teil 1 liegt darin andersherum: gut für Tweed, Bouclé und Wolle, aber nicht für einen Druck mit oben und unten.'),
  sfabric=dict(h='Der Stoff für den Rock', lead='Der Rock hat einen Stoff außen, Futter innen und Einlage für die Belege und den Saum. Im selben Stoff wie die Jacke werden beide ein Kostüm.',
               rows=[('Stoff', 'Ein gewebter mittelschwerer Tweed, Bouclé oder Wollstoff, nicht dehnbar. Derselbe wie für die Jacke, oder ein anderer.'),
                     ('Gewicht', 'Mittel, wie bei der Jacke: etwa 250 bis 400 g pro Quadratmeter.'),
                     ('Futter', 'Baumwollvoile oder Viskose: dünn, glatt und kühl.'),
                     ('Lieber nicht', 'Dehnbare Stoffe: Der nahtverdeckte Reißverschluss wellt sich. Und sehr dicke: An der Taille, mit Beleg und Reißverschluss, wird es zu dick.'),
                     ('Test', 'Zieh den Stoff sanft quer und längs. Er soll nicht nachgeben.')],
               extra=[('Futter', '{sl}, 140 oder 150 cm breit.'), ('Einlage', 'Gewebte Bügeleinlage, 90 cm breit: {si}. Für die Belege, die Saumstreifen und zwei Streifen für den Reißverschluss.'),
                      ('Reißverschluss', 'Ein nahtverdeckter Reißverschluss von {zl} und ein Nahtverdeckt-Fuß für deine Maschine.'), ('Formband', 'Formband zum Aufbügeln, 1 bis 1,5 cm breit, {tk}, für die Taille.'),
                      ('Garn', 'Polyestergarn in der Farbe des Stoffs.')],
               tip='Jacke und Rock aus einem Stoff: {b}, 140 oder 150 cm breit, statt {js} einzeln gekauft. Die Seiten {a} und {b2} zeigen, wo jedes Teil liegt.'),
  credit=dict(h='Woher sie kommen', lines=['Die Gabbie-Jacke und der Jennie-Rock sind Entwürfe von Dressmaking Amóre. Sie verkauft die Schnitte in allen Größen, mit ihrer eigenen Anleitung: die Jacke in {shop}, den Rock in {etsy}.',
              'Ihre Videos zeigen die Teile und wie sie sie näht: {v1} und {v2}. Das Video auf der ersten Seite ist ihre Jacke.',
              'Diese Anleitung und meine PDFs sind nicht ihre Schnitte. Ich habe die Formen in meiner Größe nach dem gezeichnet, was die Videos zeigen. Die Zeichnungen und die Worte sind meine eigenen.'],
              tip='Für eine andere Größe oder ihre ganze Anleitung kauf ihre Schnitte.', links=('ihrem Shop', 'ihrem Etsy-Shop', 'die Jacke auf YouTube', 'der Rock auf YouTube')),
  pdf=dict(h='Die PDFs', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe und den Säumen schon drin. Tipp auf einen Namen, um es herunterzuladen.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], names=('Gabbie-Jacke', 'Jennie-Rock'), pieces=('1 bis 5, und das Futter aus denselben Teilen', '6 bis 11, und das Futter aus 6 und 7'), lining='und {l} Futter',
           tip='Die Teile sind über beide PDFs durchnummeriert: 1 bis 5 für die Jacke, 6 bis 11 für den Rock. So meint eine Nummer immer nur ein Teil, auch wenn du beide aus einem Stoff schneidest.'),
  look=dict(h='Die Jacke', lines=['Eine kurze, gerade Jacke, die über der Taille endet. Die zwei Vorderteile treffen sich Kante an Kante, ohne Knöpfe.',
            'Vorn läuft eine Prinzessnaht vom Armloch über die Brust: 1 ist das Vorderteil, 2 das Seitenvorderteil.',
            'Der Rücken, 3, besteht aus zwei Hälften mit einer Naht in der Mitte.',
            'Der Ärmel ist zweiteilig, 4 oben und 5 unten, so beugt er sich am Ellbogen wie ein Arm. Dünne Schulterpolster halten die Schulter.',
            'Innen ist ein Futter aus denselben Teilen. Es ist rundherum an die Jacke genäht, so sieht man keine Kante.']),
  skirt=dict(h='Der Rock', lines=['Ein kurzer ausgestellter Rock, {len} lang ab der Taille. Er hat keine Abnäher: Die Form steckt in der Rundung der Taille und der Seitennähte.',
             '6 ist das Vorderteil, im Bruch geschnitten. 7 ist das Rückenteil, in zwei Hälften mit einem nahtverdeckten Reißverschluss in der Mitte.',
             'Innen ist die Taille mit Belegen versäubert, 8 und 9. Das Futter hängt an ihnen.',
             'Der Saum ist {hem} umgeschlagen und von außen abgesteppt, {tp} über der Kante.']),
  pieces=dict(h='Die Teile der Jacke', names=['Vorderteil', 'Seitenvorderteil', 'Rücken', 'Oberärmel', 'Unterärmel'],
              cut=['2. Futter: 2, kürzer', '2. Futter: 2, kürzer', '2. Futter: 1 im Bruch, kürzer', '2. Futter: 2, kürzer', '2. Futter: 2, kürzer'],
              tip='Bogen A hat 1, 2 und 3, Bogen B den Ärmel, 4 und 5. Miss jedes Papierteil, wenn es geklebt ist: quer an der breitesten Stelle und von oben nach unten. Weicht es mehr als 3 mm von der Tabelle ab, wurden die Seiten nicht in 100 % gedruckt.'),
  spieces=dict(h='Die Teile des Rocks', names=['Vorderteil', 'Rückenteil', 'Beleg vorn', 'Beleg hinten', 'Saumstreifen vorn', 'Saumstreifen hinten'],
               cut=['1 im Bruch. Futter: 1 im Bruch, zwischen den gestrichelten Linien', '2. Futter: 2, zwischen den gestrichelten Linien', '1 im Bruch, und 1 aus Einlage', '2, und 2 aus Einlage', 'Nur Einlage: 1 im Bruch', 'Nur Einlage: 2'],
               tip='Bogen C hat 6 und 7, Bogen D 8 bis 11. Ein Teil im Bruch ist hier halb so breit: Aufgeklappt ist es doppelt so breit. Die zwei Einlagestreifen für den Reißverschluss, {zs}, haben kein Papierteil: Miss sie ab und schneide sie zu.'),
  words=dict(h='Wörter, die vorkommen', words=G.WORDS),
  words2=dict(h='Wörter für Jacke und Rock', words=[('Futter', 'Ein dünner, glatter Stoff innen. Er verdeckt die Nähte und lässt die Jacke gleiten.'),
              ('Beleg', 'Ein Stoffstreifen, der die Taille des Rocks innen versäubert: hier 8 und 9.'),
              ('Prinzessnaht', 'Eine lange, runde Naht vom Armloch über die Brust, zwischen 1 und 2. Sie formt die Jacke ohne Abnäher.'),
              ('Einhalten', 'Eine etwas längere Kante an eine kürzere nähen und die Mehrweite verteilen, ohne Falten.'),
              ('Reihstiche', 'Der längste Stich der Maschine, ohne Rückstiche. Zieht man am Faden, lässt sich der Stoff einhalten.'),
              ('Ärmelkugel', 'Der runde obere Teil des Ärmels, der ins Armloch kommt.'), ('Ärmelfisch', 'Ein weicher Streifen innen oben in der Kugel, damit sie rund bleibt.'),
              ('Schulterpolster', 'Ein dünnes Polster innen in der Schulter. Es hält die Schulterlinie.'), ('Formband', 'Ein schmales Band zum Aufbügeln. Es hält eine Kante, damit sie sich nicht dehnt.'),
              ('Einschneiden', 'Kleine Schnitte in die Nahtzugabe einer Rundung, bis 2 mm vor die Stiche, damit sie flach liegt.'),
              ('Im Nahtschatten steppen', 'Von außen genau in einer Naht nähen, so verschwinden die Stiche darin.'), ('Absteppen', 'Eine Stichreihe außen, entlang einer Kante. Man sieht sie.'),
              ('Bügelkissen', 'Ein festes, rundes Kissen zum Bügeln runder Nähte. Ein gerolltes Handtuch geht auch.'),
              ('Fadenkette', 'Eine kurze Kette aus Fadenschlingen. Sie verbindet das Futter mit dem Rock, lässt es aber beweglich.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit Normalfuß und Nahtverdeckt-Fuß. Eine Overlock hilft, aber Zickzack geht auch.',
             'Stoffschere, Papierschere, und eine kleine spitze Schere für die Knipser und zum Einschneiden.', 'Stecknadeln, ein Maßband, ein langes Lineal, und Schneiderkreide oder ein auswaschbarer Stift.',
             'Ein Bügeleisen, ein Bügelbrett, ein Bügeltuch (ein Baumwoll-Geschirrtuch geht) und ein Bügelkissen oder ein gerolltes Handtuch. Wolle und Tweed brauchen das Tuch, sonst glänzen sie.',
             'Eine Handnähnadel, Garn in der Farbe des Stoffs und ein Nahttrenner.', 'Ein Drucker und Klebeband für die PDFs.']),
  print=dict(h='Die PDFs drucken und kleben', lines=['Druck Seite 1 jedes PDFs in 100 % oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: Es muss genau 5 cm groß sein.',
             'Wenn ja, druck den Rest genauso: Die Jacke hat {pj} Seiten, der Rock {ps}.',
             'Jacke: Die Seiten 6 bis 13 sind Bogen A (1, 2, 3), 14 bis 22 Bogen B (4, 5). Rock: 6 bis 13 sind Bogen C (6, 7), 14 bis 17 Bogen D (8 bis 11).',
             'Kleb jeden Bogen für sich. Leg seine Seiten wie in der Karte auf Seite 3 seines PDFs. Ein Strich in der Karte ist eine leere Seite, die nicht gedruckt wird.',
             'Schneide die Ränder mit „cut here“ (hier schneiden) genau an der dünnen Rahmenlinie ab. Leg jede Schnittkante auf die Rahmenlinie der nächsten Seite, so dass die zwei Hälften jeder nummerierten Raute zusammenpassen, und kleb. Dann schneide die Teile an der durchgezogenen Außenlinie aus.']),
  fit=dict(h='Wie sie sitzen', lines=['Jacke: {eb} mehr als meine Brust, so ist Platz für ein Oberteil darunter. Sie fällt gerade ab der Brust, ohne Taille.',
           'Ärmel: {se} mehr als mein Oberarm. Die Kugel ist {ce} länger als das Armloch: Du hältst sie glatt ein, nicht gekräuselt.',
           'Schultern: {pad} höher für dünne Polster. Die hintere Schulter ist {be} länger als die vordere: Auch sie wird eingehalten. Das gibt Platz über dem Schulterblatt.',
           'Rock: {we} mehr als meine Taille, so sitzt er in der Taille, und {he} mehr als meine Hüfte, so umspielt er sie.'],
           tip='Näh zuerst von beiden ein Probestück aus billigem Stoff, ohne Futter. Steck die Schulterpolster in die Jacke und den Reißverschluss in den Rock. Prüf die Brust, die Schultern, die Ärmellänge mit gebeugtem Arm, die Taille und die Längen. Rock zu eng oder zu weit: an den Seitennähten enger oder weiter nähen.'),
  fold=dict(h='Den Stoff falten', lines=['Wasch und trockne zuerst das Futter, und dämpf die Wolle oder den Tweed mit dem Bügeleisen: Beim ersten Mal laufen sie ein.',
            'Leg den Stoff der Länge nach doppelt, Webkante auf Webkante, rechte Seite innen. Futter und Einlage legst du genauso.',
            'Manche Teile kommen in den Bruch, eine Kante genau darauf: 6 und 8 im Stoff, 6 im Rockfutter, 3 im Jackenfutter, 8 und 10 in der Einlage. Dort nicht am Bruch schneiden: Aufgeklappt ist jedes ein ganzes Teil.',
            'Jedes andere Teil wird einmal durch beide Lagen geschnitten. Das gibt sein Paar, ein linkes und ein rechtes.',
            'Halte jeden Fadenlauf-Pfeil parallel zum Bruch: Miss von beiden Enden des Pfeils bis zum Bruch. Beide Maße müssen gleich sein.']),
  cutj=dict(h='Jacke, Stoff 140 cm breit', lines=['Doppelt gelegt ist er {fw} cm breit. Die fünf Jackenteile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
            'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
            '„Oben“ ist bei 1, 2 und 3 das Ende mit Schulter und Ausschnitt, bei den Ärmelteilen 4 und 5 die runde Kugel.',
            'Kein Teil liegt im Bruch: Jedes wird einmal durch beide Lagen geschnitten. 4 berührt den Bruch mit einer Kante: Schneide dort auch am Bruch entlang, damit die zwei Ärmelteile auseinandergehen.'],
            tip='Fadenlauf: Miss von beiden Enden des Pfeils bis zum Bruch. Beide Maße müssen gleich sein.'),
  cutj2=dict(h='Jacke, Stoff 150 cm breit', lines=['Doppelt gelegt ist er {fw} cm breit. Die Teile liegen wie bei 140 cm und brauchen dieselben {L}: kauf {B}. Die Mehrbreite bleibt an den Webkanten frei.',
             'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
             '„Oben“ ist das Schulterende von 1, 2 und 3, und die Kugel von 4 und 5. Schneide am Bruch entlang, wo 4 ihn berührt.']),
  linj=dict(h='Jacke, Futter 140 cm breit', lines=['Die Futterteile sind wieder 1 bis 5, nur etwas kürzer: Falte das Papier an der rot gestrichelten Linie am Saum zurück, oder pause jedes Teil bis dorthin ab.',
            'Doppelt gelegt ist das Futter {fw} cm breit. Die Teile brauchen {L}: kauf {B}.',
            'Futterteil 3 kommt in den Bruch, mit seiner hinteren Mitte, der Schnittlinie, genau darauf. Aufgeklappt ist das Rückenfutter ein Teil, in der Mitte 3 cm breiter: eine Falte, die Bewegung lässt.',
            'Jedes andere Teil wird durch beide Lagen geschnitten. 1 berührt den Bruch an einem Punkt: Schneide es dort frei.'],
            tip='„Oben“ ist wie beim Stoff: das Schulterende von 1, 2 und 3, die Kugel von 4 und 5.'),
  linj2=dict(h='Jacke, Futter 150 cm breit', lines=['Doppelt gelegt ist es {fw} cm breit. Die Teile liegen wie bei 140 cm und brauchen dieselben {L}: kauf {B}.',
             'Falte das Papier an der gestrichelten Linie zurück, oder pause es ab: Das Futter ist etwas kürzer. Futterteil 3 kommt mit seiner hinteren Mitte in den Bruch.',
             '„Oben“ ist das Schulterende von 1, 2 und 3, die Kugel von 4 und 5.']),
  cuts=dict(h='Rock, Stoff 140 cm breit', lines=['Doppelt gelegt ist er {fw} cm breit. Die vier Rockteile brauchen {L} der Länge: kauf {B}.',
            '6 und 8 kommen in den Bruch, ihre FOLD-Kante genau darauf. 7 und 9 werden einmal durch beide Lagen geschnitten: ein linkes und ein rechtes.',
            'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
            '„Oben“ ist bei jedem Rockteil die Taillenkante. 7 liegt mit der Taille weg von der Schnittkante.']),
  cuts2=dict(h='Rock, Stoff 150 cm breit', lines=['Doppelt gelegt ist er {fw} cm breit. Die Teile liegen wie bei 140 cm und brauchen dieselben {L}: kauf {B}.',
             '6 und 8 im Bruch, 7 und 9 durch beide Lagen. „Oben“ ist die Taillenkante.']),
  lins=dict(h='Rock, Futter 140 cm breit', lines=['Das Rockfutter ist der Teil von 6 und 7 zwischen den zwei rot gestrichelten Linien: oben unter dem Beleg, am Saum kürzer. Falte das Papier an beiden Linien zurück, oder pause ihn ab.',
            'Doppelt gelegt ist das Futter {fw} cm breit. Die Teile brauchen {L}: kauf {B}.', '6 kommt in den Bruch, 7 durch beide Lagen. „Oben“ ist das Taillenende jedes Teils.']),
  lins2=dict(h='Rock, Futter 150 cm breit', lines=['Doppelt gelegt ist es {fw} cm breit. Die Teile liegen wie bei 140 cm und brauchen dieselben {L}: kauf {B}.', '6 im Bruch, 7 durch beide Lagen. „Oben“ ist das Taillenende.']),
  inter=dict(h='Rock, Einlage 90 cm breit', lines=['Leg die Einlage doppelt wie den Stoff, Klebeseite innen: Die Klebeseite fühlt sich rau an oder glänzt. Doppelt gelegt ist sie {fw} cm breit. Die Teile brauchen {L}: kauf {B}.',
             '8 und 10 kommen in den Bruch, 9 und 11 durch beide Lagen. 11 liegt mit einer Kante am Bruch: Schneide dort am Bruch entlang, dann hast du zwei.',
             's: zwei Streifen {zs}, einer für jede Seite des Reißverschlusses, einmal durch beide Lagen geschnitten.',
             '„Oben“ ist bei 8 und 9 die Taillenkante, bei 10 und 11 die lange Kante, die nicht der Saum ist.']),
  both=dict(h='Jacke und Rock, Stoff 140 cm breit', lines=['Beide aus einem Stück: Doppelt gelegt ist er {fw} cm breit, und die neun Teile brauchen {L}: kauf {B}, statt {js} für beide einzeln.',
            'Die Rockteile sind die dunkleren. 6 und 8 kommen in den Bruch, jedes andere Teil durch beide Lagen. Schneide am Bruch entlang, wo 4 ihn berührt.',
            'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
            '„Oben“ ist das Schulterende von 1, 2 und 3, die Kugel von 4 und 5, und die Taille von 6 bis 9.'],
            tip='Futter und Einlage bleiben gleich: Schneide sie wie auf den Seiten davor.'),
  both2=dict(h='Jacke und Rock, Stoff 150 cm breit', lines=['Doppelt gelegt ist er {fw} cm breit. Die Teile liegen fast wie bei 140 cm und brauchen dieselben {L}: kauf {B}. Nur 3 und 7 rücken etwas: Folg der Tabelle.',
             'Die Rockteile sind die dunkleren. 6 und 8 im Bruch, jedes andere Teil durch beide Lagen. Schneide am Bruch entlang, wo 4 ihn berührt.',
             '„Oben“ ist das Schulterende von 1, 2 und 3, die Kugel von 4 und 5, und die Taille von 6 bis 9.']),
  mark=dict(h='Zuschneiden und markieren', lines=['Steck die Papierteile dorthin, wo die Tabelle sagt, prüf die Fadenlauf-Pfeile, dann schneide an der durchgezogenen Linie durch beide Lagen, mit langen ruhigen Schnitten.',
            'Schneide jeden Knipser 3 mm ein. Nicht tiefer. Zwei Knipser nebeneinander zeigen die Rückseite des Armlochs.',
            'Am Rückenteil des Rocks, 7, zeigt der Knipser an der hinteren Mitte, wo der Reißverschluss endet.',
            'Tweed sieht oft auf beiden Seiten gleich aus. Markier die linke Seite jedes Teils mit einem Kreidekreuz.',
            'Lass das Papier an jedem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist.']),
  j1=dict(h='Jacke: bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, wenn der Schritt nichts anderes sagt: Folg der Linie 1,5 auf der Stichplatte.',
          'Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor, damit sie nicht aufgeht.',
          'Versäubere jede Kante der Stoffteile 1 bis 5 mit Zickzack oder der Overlock, ein Teil nach dem anderen. Tweed franst stark. Das Futter braucht das nicht.',
          'Rechts auf rechts heißt: Die zwei schönen Seiten liegen aufeinander. Du nähst auf der linken Seite.'],
          tip='Bügle jede Naht gleich nach dem Nähen, vor dem nächsten Schritt: Eisen aufsetzen, anheben, weitersetzen. Bei Wolle und Tweed mit dem Bügeltuch.'),
  j2=dict(h='Formband an Ausschnitt und Vorderkanten', lines=['Leg beide 1 und beide 3 mit der linken Seite nach oben.',
          'Schneide Formband für den Ausschnitt jeder 1 und 3 zu, und für die Vorderkante jeder 1: die lange gerade Kante in der vorderen Mitte.',
          'Leg es mit dem Kleber nach unten so auf, dass es die Nählinie 1,5 cm von der Kante bedeckt. Am runden Ausschnitt führst du es in kleinen Schritten herum.',
          'Bügle es an jeder Stelle ein paar Sekunden fest, ohne zu schieben. Jetzt können sich Ausschnitt und Vorderkanten nicht mehr dehnen.']),
  j3=dict(h='Die Vorderteile: die Prinzessnaht', lines=['Leg 2 auf 1, rechts auf rechts, entlang der Prinzessnaht: der langen runden Kanten. Die Brust-Knipser aufeinander.',
          'Steck am Knipser und an beiden Enden, dann alle 5 cm. Die zwei Kanten sind gegenläufig rund: Halt die Kanten bündig, nicht die Teile flach.',
          'Näh 1,5 cm von der Kante, langsam durch die Rundung, die Kanten immer bündig.',
          'Genauso mit der anderen 1 und 2. Leg die zwei Vorderteile nebeneinander: Eins muss links, eins rechts sein.']),
  j4=dict(h='Die Prinzessnähte bügeln', lines=['Schneide die Zugabe ein, wo sie am stärksten rund ist: kleine Schnitte alle 1,5 cm, bis 2 mm vor die Stiche. Nie die Stiche schneiden.',
          'Leg die Naht mit der linken Seite nach oben über ein Bügelkissen oder ein gerolltes Handtuch.', 'Bügle die Naht auseinander, eine Zugabe zu jeder Seite, unter dem Bügeltuch.',
          'Dreh das Teil um: Von rechts soll die Naht glatt sein, ohne Falten, und das Vorderteil sich über die Brust wölben.']),
  j5=dict(h='Der Rücken', lines=['Leg die zwei 3 rechts auf rechts, die Kanten der hinteren Mitte bündig: die langen geraden Kanten.', 'Steck am Ausschnitt, am Saum und dazwischen alle 10 cm.',
          'Näh vom Ausschnitt bis zum Saum, 1,5 cm von der Kante.', 'Bügle die Naht auseinander. Der Rücken ist jetzt ein Teil.']),
  j6=dict(h='Die Schultern', lines=['Leg den Rücken auf die Vorderteile, rechts auf rechts, Schulterkante auf Schulterkante: 3 auf 1.',
          'Die hintere Schulter ist {be} länger. Steck zuerst beide Enden, dann die Mitte, und verteil die Mehrlänge gleichmäßig zwischen den Nadeln.',
          'Näh mit dem Rücken unten, an der Maschine: Ihr Transporteur hilft beim Einhalten. Achte auf Fältchen.', 'Näh die andere Schulter. Bügle beide Nähte auseinander.']),
  j7=dict(h='Die Seitennähte', lines=['Leg 3 auf 2, rechts auf rechts, Seitenkante auf Seitenkante, die Säume bündig.', 'Steck und näh vom Armloch bis zum Saum.',
          'Näh die andere Seite. Bügle beide Nähte auseinander.', 'Jetzt ist der Körper ein Teil mit zwei Armlöchern, vorn offen.']),
  j8=dict(h='Die Ärmel: die vordere Naht', lines=['Jeder Ärmel hat zwei Teile: 4, den Oberärmel, und 5, den Unterärmel. Jedes hat eine vordere Naht, die kürzere lange Kante, und eine hintere, die längere.',
          'Leg 5 auf 4, rechts auf rechts, vordere Naht auf vordere Naht. Die Ellbogen-Knipser aufeinander.', 'Steck und näh von oben bis zum Saum. Bügle die Naht auseinander.',
          'Mach den zweiten Ärmel genauso, mit der anderen 4 und 5.']),
  j9=dict(h='Die Ärmel: die hintere Naht', lines=['Falte den Ärmel so, dass die hinteren Nähte von 4 und 5 aufeinanderliegen, rechts auf rechts. Die Ellbogen-Knipser aufeinander.',
          'Die hintere Naht von 4 ist etwas länger. Steck die Enden und den Knipser, und verteil die Mehrlänge um den Ellbogen, ohne Falten.',
          'Näh von oben bis zum Saum, mit 4 unten. Bügle die Naht auseinander.',
          'Wende den Ärmel auf rechts: Er beugt sich am Ellbogen wie ein Arm. Mach den zweiten: Du brauchst einen linken und einen rechten.']),
  j10=dict(h='Reihstiche an der Kugel', lines=['Die Kugel ist der runde obere Teil von 4. Sie ist {ce} länger als das Armloch, darum wird sie eingehalten.',
           'Stell den längsten Stich ein. Näh zwei Reihen auf die Kugel von 4, zwischen den Knipsern, in der Zugabe: eine 1 cm von der Kante, eine 1,3 cm.',
           'Keine Rückstiche an den Enden. Lass an jedem Ende 10 cm Faden hängen.', 'Genauso am anderen Ärmel. Zieh die Fäden noch nicht an.']),
  j11=dict(h='Den Ärmel ins Armloch stecken', lines=['Wende die Jacke auf links. Lass den Ärmel rechts herum und schieb ihn ins Armloch, so dass die rechten Seiten aufeinanderliegen.',
           'Prüf, ob es der richtige Ärmel ist: seine vordere Naht zum einfachen Knipser vorn am Armloch, auf 2, seine hintere Naht zum doppelten Knipser hinten, auf 3.',
           'Steck den oberen Knipser der Kugel auf die Schulternaht, und den Knipser unter 5 auf die Seitennaht.',
           'Zieh die zwei Fäden auf der linken Seite der Kugel sanft an, bis sie ins Armloch passt. Verteil die Mehrweite gleichmäßig und steck alle 2 cm: glatt, ohne Falten.']),
  j12=dict(h='Den Ärmel einnähen', lines=['Näh 1,5 cm von der Kante rund um das Armloch, mit dem Ärmel oben, so siehst du die Kugel. Fang an der Seitennaht an.',
           'Näh langsam über die Kugel. Bildet sich ein Fältchen: Nadel unten lassen, Fuß heben, glatt streichen, weiter.',
           'Wende die Jacke auf rechts und schau: Die Kugel soll rund und glatt sein. Ist ein Fältchen drin, trenn ein paar cm auf und näh sie neu.',
           'Zieh die Reihfäden heraus, wenn man sie sieht. Setz den anderen Ärmel genauso ein.']),
  j13=dict(h='Die Ärmelfische', lines=['Falte jeden Streifen 3 × {strip} der Länge nach doppelt.',
           'Wende die Jacke auf links. Leg einen Streifen oben an die Kugel, auf der Ärmelseite der Naht, seine Mitte an der Schulternaht.',
           'Näh ihn entlang der Armlochnaht fest, nur in der Nahtzugabe.', 'Er füllt die Kugel, damit sie rund bleibt. Genauso am anderen Ärmel.']),
  j14=dict(h='Die Schulterpolster', lines=['Lass die Jacke auf links. Halt ein Schulterpolster innen an die Schulter, die dicke gerade Kante zum Armloch.',
           'Seine Mitte kommt auf die Schulternaht von 1 und 3, seine Kante 1 cm über die Armlochnaht hinaus, in den Ärmel.',
           'Steck es von außen fest. Probier die Jacke an und schau, ob die Schulter glatt aussieht.',
           'Näh das Polster von Hand an die Nahtzugaben von Schulter und Armloch, mit lockeren Stichen, die nicht ziehen. Dann das andere.']),
  j15=dict(h='Das Futter: der Körper', lines=['Näh das Futter wie die Jacke, aber ohne Formband, Zickzack, Polster und Ärmelfische.',
           'Prinzessnähte: Futter 2 auf Futter 1, rechts auf rechts, Brust-Knipser auf Knipser. Nähen und auseinanderbügeln.',
           'Futter 3 ist ein Teil, in der Mitte 3 cm breiter. Leg diese Mehrweite in der hinteren Mitte zu einer Falte, so dass das Futter so breit ist wie der Jackenrücken. Hefte sie am Ausschnitt mit ein paar Handstichen in der Zugabe fest.',
           'Näh die Schultern und die Seiten, 3 an 1 und 3 an 2. Bügle sie auseinander.']),
  j16=dict(h='Die Futterärmel', lines=['Näh die Futterärmel wie die Jackenärmel: 4 an 5, erst die vordere Naht, dann die hintere.',
           'Lass bei einem Futterärmel 15 cm in der hinteren Naht offen. An beiden Enden der Öffnung 3 Stiche vor und zurück. Durch sie wendest du am Schluss die Jacke.',
           'Setz die Futterärmel wie die Jackenärmel in die Futter-Armlöcher ein: Reihstiche, Knipser, Nadeln.', 'Bügle die Nähte. Das Futter ist jetzt eine zweite Jacke, ohne Polster.']),
  j17=dict(h='Vorderkanten und Ausschnitt', lines=['Wende die Jacke auf rechts und das Futter auf links.',
           'Zieh das Futter über die Jacke, rechts auf rechts: Schulter auf Schulter, Ausschnitt auf Ausschnitt, Vorderkante auf Vorderkante.',
           'Steck eine Vorderkante hinauf, um den Ausschnitt und die andere Vorderkante hinunter, alle 5 cm.',
           'Näh 1,5 cm von der Kante: die Vorderkante von 1 hinauf, um den Ausschnitt von 1 und 3 und die andere Vorderkante hinunter. Die Säume bleiben offen.']),
  j18=dict(h='Wenden und Kanten bügeln', lines=['Schneide die Zugabe auf 7 mm zurück. Schneide die Ecken ab, wo die Vorderkanten auf den Ausschnitt treffen.',
           'Schneide die Rundung am Ausschnitt ein: alle 1,5 cm, bis 2 mm vor die Stiche.', 'Wende das Futter nach innen. Drück die Ecken vorsichtig mit einem stumpfen Bleistift heraus.',
           'Bügle Vorderkanten und Ausschnitt unter dem Bügeltuch, die Naht genau an der Kante: Von außen darf man das Futter nicht sehen.']),
  j19=dict(h='Die Ärmelsäume', lines=['Bügle am Saum jedes Ärmels, 4 und 5, {hj} zur linken Seite um, mit einer scharfen Kante.',
           'Greif zwischen Jacke und Futter, durch den offenen Saum. Such einen Ärmel und seinen Futterärmel.',
           'Zieh den Futterärmel bis zur Saumkante des Ärmels, rechts auf rechts. Seine Nähte müssen auf die Nähte des Ärmels treffen: Dann ist er nicht verdreht.',
           'Steck und näh rundherum, 1,5 cm von der Kante. Dann der andere Ärmel.']),
  j20=dict(h='Der Saum am Körper', lines=['Bügle am Saum von 1, 2 und 3 {hj} zur linken Seite um.',
           'Leg die untere Kante des Futters auf die Saumkante, rechts auf rechts, Naht auf Naht. Stecken.',
           'Näh von einer Vorderkante den ganzen Saum entlang bis zur anderen Vorderkante, 1,5 cm von der Kante.',
           'Jetzt sind Jacke und Futter rundherum verbunden. Nur die Öffnung im Futterärmel ist noch offen.']),
  j21=dict(h='Die Jacke wenden', lines=['Greif in die Öffnung im Futterärmel und zieh die ganze Jacke langsam hindurch.', 'Drück die Ärmel und die Ecken der Vorderkanten heraus.',
           'Schließ die Öffnung: Schlag die Kanten 1,5 cm ein, leg die Bruchkanten aufeinander und näh knapp daran entlang, mit der Maschine oder von Hand.', 'Schieb das Futter zurück in die Jacke.']),
  j22=dict(h='Jacke: die Säume fertig machen', lines=['Schlag die Säume von Körper und Ärmeln wieder an ihren Bügelkanten hoch.',
           'Näh jeden Saum locker von Hand an die Jacke und fass dabei nur einen Faden des Stoffs, damit man außen keine Stiche sieht.',
           'Das Futter ist etwas länger als die Jacke: Es legt sich über jedem Saum zu einer weichen Falte. Lass sie weich, bügle sie nicht flach.',
           'Bügle die ganze Jacke unter dem Bügeltuch. Fertig!']),
  s1=dict(h='Rock: bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, aber {cb} an der hinteren Mitte von 7, wo der Reißverschluss hinkommt.',
          'Leg 8 und die zwei 9 mit der linken Seite nach oben. Leg ihre Einlage darauf, Kleber nach unten.', 'Bügeltuch darauf und an jeder Stelle 10 Sekunden drücken, nicht schieben.',
          'Lass sie flach abkühlen, bevor du sie bewegst. Jetzt sind die Belege fest.']),
  s2=dict(h='Saumstreifen und Reißverschluss-Streifen', lines=['Leg 6 und die zwei 7 mit der linken Seite nach oben.',
          'Leg Streifen 10 an den Saum von 6 und je einen Streifen 11 an den Saum jeder 7, Kleber nach unten, die untere Kante auf der Schnittkante.',
          'Leg einen Reißverschluss-Streifen an die hintere Mitte jeder 7, von der Taille abwärts: Dort kommt der Reißverschluss hin.', 'Bügle sie wie die Belege auf, unter dem Bügeltuch.']),
  s3=dict(h='Formband und Kanten', lines=['Bügle Formband auf die Taille von 6 und beiden 7, auf der linken Seite, über die Nählinie. Jetzt dehnt sich die runde Taille nicht.',
          'Versäubere die Kanten jedes Stoffteils mit Zickzack oder der Overlock: 6, die zwei 7, 8 und die zwei 9.', 'Such den Knipser an der hinteren Mitte jeder 7: Dort endet der Reißverschluss.']),
  s4=dict(h='Der nahtverdeckte Reißverschluss', lines=['Öffne den Reißverschluss. Bügle die Zähnchen von hinten mit lauwarmem Eisen flach, damit sie sich aufrollen.',
          'Leg eine Seite mit der Vorderseite nach unten auf die rechte Seite einer 7, die Zähnchen {cb} von der Kante der hinteren Mitte, das obere Ende knapp unter der Nählinie der Taille. Bis zum Reißverschluss-Knipser stecken.',
          'Mit dem Nahtverdeckt-Fuß direkt neben den Zähnchen nähen, von oben bis zum Knipser.',
          'Schließ ihn, um zu sehen, wo er an der anderen 7 ankommt, öffne ihn und näh die andere Seite genauso. Geschlossen müssen die beiden Taillenkanten bündig sein.'],
          tip='Langsam nähen. Klettert der Fuß auf die Zähnchen, halt an, heb ihn an und fang dort neu an.'),
  s5=dict(h='Die hintere Mitte schließen', lines=['Schließ den Reißverschluss und zieh sein loses Ende von der Naht weg.', 'Steck die zwei 7 unter dem Reißverschluss rechts auf rechts, vom Knipser bis zum Saum.',
          'Näh vom Ende der Reißverschlussnaht bis zum Saum, {cb} von der Kante, so nah an der Reißverschlussnaht wie möglich.',
          'Bügle die Naht auseinander. Von außen soll man keinen Reißverschluss sehen, nur eine Naht und den Schieber.']),
  s6=dict(h='Die Seitennähte', lines=['Leg 6 auf eine 7, rechts auf rechts, Seitenkante auf Seitenkante, die Hüft-Knipser aufeinander.', 'Steck an der Taille, am Knipser, am Saum und alle 10 cm.',
          'Näh von der Taille bis zum Saum. Näh die andere Seite mit der anderen 7.', 'Bügle die Nähte auseinander. Der Rock ist jetzt ein Schlauch, mit dem Reißverschluss geschlossen.']),
  s7=dict(h='Der Beleg', lines=['Leg 8 auf eine 9, rechts auf rechts, Seitenkante auf Seitenkante. Nähen.', 'Genauso mit der anderen 9.',
          'Bügle die Nähte auseinander. Der Beleg ist jetzt ein rundes Band, hinten in der Mitte offen.']),
  s8=dict(h='Das Futter', lines=['Leg Futter 6 auf die zwei Futter 7, rechts auf rechts, Seitenkante auf Seitenkante. Näh die Seitennähte.',
          'Steck die hintere Mitte der zwei Futter 7. Näh sie nur unter dem Reißverschluss-Knipser, {cb} von der Kante, bis zum Saum. Darüber bleibt sie für den Reißverschluss offen.', 'Bügle die Nähte auseinander.']),
  s9=dict(h='Das Futter an den Beleg', lines=['Leg die obere Kante des Futters auf die untere Kante des Belegs, rechts auf rechts, Seitennaht auf Seitennaht.',
          'Steck und näh ganz entlang, von einem Ende der hinteren Mitte zum anderen.', 'Bügle die Naht zum Futter.',
          'Jetzt sind Beleg und Futter ein Teil, hinten über dem Reißverschluss-Knipser offen.']),
  s10=dict(h='Die Taille: die Enden am Reißverschluss', lines=['Leg den Beleg, mit dem Futter daran, auf den Rock, rechts auf rechts: seine obere Kante auf die Taille, Seitennaht auf Seitennaht.',
           'An jedem Ende der hinteren Mitte leg die Kante von 9 und vom Futter auf das Reißverschlussband. Stecken.',
           'Näh sie an das Band, {cb} von der Kante, von der Taille bis zum Reißverschluss-Knipser. Folg der Reißverschlussnaht.']),
  s11=dict(h='Die Taille: rundherum nähen', lines=['Steck die Taille rundherum alle 5 cm, den Beleg auf dem Rock.', 'Näh rund um die Taille, 1,5 cm von der Kante, von einem Reißverschluss-Ende zum anderen.',
           'Schneide die Zugabe auf 7 mm zurück und die Ecken am Reißverschluss ab.', 'Schneide die Rundung alle 1,5 cm ein, bis 2 mm vor die Stiche.']),
  s12=dict(h='Wenden und unterstoppen', lines=['Wende den Beleg nach innen und drück die Ecken am Reißverschluss heraus.',
           'Unterstoppen: Klapp den Beleg wieder auf, leg beide Zugaben zu ihm und näh sie 3 mm neben der Naht auf den Beleg, so weit rundherum wie möglich.',
           'Klapp den Beleg zurück nach innen und bügle die Taille, die Naht genau an der Kante.',
           'Im Nahtschatten steppen: Näh von außen genau in jeder Seitennaht, so tief wie der Beleg reicht. Das hält ihn innen.']),
  s13=dict(h='Rock: der Saum', lines=['Bügle am Saum von 6 und 7 {hs} zur linken Seite um.', 'Steck alle 10 cm, die Nadeln quer zum Saum.',
           'Steppe von außen {tp} über der Bruchkante ab, rundherum. Langsam und gerade: Man sieht es.', 'Bügle unter dem Bügeltuch.']),
  s14=dict(h='Der Futtersaum', lines=['Schlag die untere Kante des Futters 1 cm ein, dann noch einmal 1 cm, und bügle. Näh knapp an der inneren Kante.',
           'Innen hängend endet das Futter 2,5 cm über dem Saum des Rocks.',
           'Verbinde das Futter an jeder Seitennaht nahe dem Saum mit einer 2 cm langen Fadenkette mit dem Rock. Sie hält das Futter, lässt es aber beweglich.',
           'Bügle den ganzen Rock unter dem Bügeltuch. Fertig!']))}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t.get('lines', [])], **({'tip': t['tip'].format(**k)} if t.get('tip') else {}))

def cover(t):
    real = G.embed('youtube', YT, t['h'])
    return G.cover(t, outfit_svg(t['h'], 'cov'), real, a_(V1, t['who']), LEVEL, t['level'])

def where(sid, key, t, **k):
    "a layout as a picture with a ruler, and the table of where each piece goes"
    lt = prepared(key)
    w = dict(W, buy=W['buy'].format(x=mm(B[key])), half=(W['half'][0].format(w=fmt(lt['width'], 0)), W['half'][1]))
    pic = G.lay_svg(lt, t['h'], w, SKIRT if key.startswith('suit') else (), 'lay sq' if lt['folded'] < 60 and lt['length'] < 60 else 'lay')
    return G.where_slide(sid, dict(fill(t, fw=fmt(lt['folded'], 0), L=LEN_(key), B=mm(B[key]), **k), _lt=lt, _strip=('s',)), pic)

def slides():
    t = X; p = t['pdf']; lk = t['credit']['links']; n = NUM
    buys = dict(jl=mm(B['jlining140']), tj=mm(n['tape_j']), strip=cm(n['strip']), sl=mm(B['slining140']), si=mm(B['sinter90']), zl=cm(n['zip'] + 3), tk=mm(n['tape_s']))
    f, sf = t['fabric'], t['sfabric']
    fab = G.fabric_slide('fabric', f, f['rows'], {'fabric': (B['jacket140'], B['jacket150'])}, [(a, b.format(**buys)) for a, b in f['extra']])
    sfab = G.fabric_slide('sfabric', dict(sf, tip=sf['tip'].format(b=mm(B['suit140']), js=mm(B['jacket140'] + B['skirt140']), a=PG['both140'], b2=PG['both150'])),
                          sf['rows'], {'fabric': (B['skirt140'], B['skirt150'])}, [(a, b.format(**buys)) for a, b in sf['extra']])
    row = lambda i, pdf, pages, f, l: [f'<a href="{up}{pdf}" download>{p["names"][i]}</a>', str(pages), p['pieces'][i], f'{mm(B[f + "140"])} / {mm(B[f + "150"])}, ' + p['lining'].format(l=mm(B[l]))]
    pdf = table('pdf', p, p['cols'], [row(0, PDF[0], n['pages_j'], 'jacket', 'jlining140'), row(1, PDF[1], n['pages_s'], 'skirt', 'slining140')])
    zs = f'{fmt(n["zip_strip"][0], 0)} × {cm(n["zip_strip"][1])}'
    ps, sps = t['pieces'], t['spieces']
    prow = [(k, nm, c, G.size(SHEET[k])) for k, nm, c in zip('12345', ps['names'], ps['cut'])]
    sprow = [(k, nm, c, G.size(SHEET[k])) for k, nm, c in zip(('6', '7', '8', '9', '10', '11'), sps['names'], sps['cut'])]
    S = [cover(t['cover']), fab, sfab, slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), etsy=a_(ETSY, lk[1]), v1=a_(V1, lk[2]), v2=a_(V2, lk[3]))), pdf,
         slide('look', t['look'], views_svg('jacket', t['look']['h'])),
         slide('skirt', fill(t['skirt'], len=cm(n['skirt_len']), hem=cm(n['hem_s']), tp=cm(TOP)), views_svg('skirt', t['skirt']['h'])),
         G.pieces_slide('pieces', ps, prow, pieces_svg(('A', 'B'), ps['h'])),
         G.pieces_slide('spieces', fill(sps, zs=zs), sprow, pieces_svg(('C', 'D'), sps['h'])),
         G.words_slide('words', t['words']), G.words_slide('words2', t['words2']), slide('tools', t['tools']),
         slide('print', fill(t['print'], pj=n['pages_j'], ps=n['pages_s'])),
         slide('fit', fill(t['fit'], eb=cm(n['ease_bust']), se=cm(n['sleeve_ease']), ce=cm(n['cap_ease']), pad=cm(n['pad']), be=cm(n['back_ease']), we=cm(n['waist_ease']), he=cm(n['hip_ease']))),
         slide('fold', t['fold'], C.fold_svg())]
    S += [where(sid, key, t[tk], zs=zs, js=mm(B['jacket140'] + B['skirt140'])) for sid, key, tk in LAYS]
    S.append(slide('mark', t['mark']))
    k = dict(be=cm(n['back_ease']), ce=cm(n['cap_ease']), hj=cm(n['hem_j']), hs=cm(n['hem_s']), tp=cm(TOP), cb=cm(n['sa_cb']), strip=cm(n['strip']))
    for i in JS + SS: S.append(slide(i, fill(t[i], **k), step_svg(STEPS[i], t[i]['h'], BAND.get(i)) if STEPS[i] else None))
    return S

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.lays svg.lay{max-height:calc(100dvh - 470px)}
.lays svg.lay.sq{min-width:0;max-width:440px;margin-inline:auto}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · level 4 of 5, the skirt alone 2 · reads aloud', 'Gabbie jacket and Jennie skirt', 'My patterns in my size for a short lined jacket with a round neck and a two-piece sleeve, and a short A-line skirt, drafted from Dressmaking Amóre’s videos. The fabric, where each piece goes, and every step for a beginner.', 'Open the guide', ('Jacket (PDF)', 'Skirt (PDF)')),
         'it': ('Cartamodello e guida · livello 4 su 5, la gonna da sola 2 · si legge ad alta voce', 'Giacca Gabbie e gonna Jennie', 'I miei cartamodelli nella mia taglia per una giacca corta foderata con lo scollo rotondo e la manica in due pezzi, e una gonna corta svasata, ricavati dai video di Dressmaking Amóre. La stoffa, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', ('Giacca (PDF)', 'Gonna (PDF)')),
         'de': ('Schnitt und Anleitung · Stufe 4 von 5, der Rock allein 2 · liest sich vor', 'Gabbie-Jacke und Jennie-Rock', 'Meine Schnitte in meiner Größe für eine kurze gefütterte Jacke mit rundem Ausschnitt und zweiteiligem Ärmel, und einen kurzen ausgestellten Rock, nach den Videos von Dressmaking Amóre. Der Stoff, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', ('Jacke (PDF)', 'Rock (PDF)'))}[lang]
    u = f'{up_}gabbie/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo gabbie" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("youtube", YT, "Dressmaking Amóre", lang, "50% 50%")}{outfit_svg(T[1], "cardpic")}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a>' + ''.join(f'<a href="{up_}gabbie/{f}" download>{t}</a>' for f, t in zip(PDF, T[4])) + '</p></div></li>')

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
    d = os.path.join(OUT, 'gabbie', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('gabbie', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
