"""How to cut the Colette dress in my size: how to fold the fabric, where each piece goes, and how much to buy,
for each of the three PDFs of my pattern (the whole dress, the top alone, the skirt alone).
Builds dress/cut/ in one language: GUIDE_LANG=en|it|de python3 cutting.py <site folder>
The homepage card comes from card(), called by home.py.

The layouts are in dress/cut_layouts.json: the cut pieces of my Colette pattern laid on fabric folded in two, the shortest
layout a program found. It holds the shapes only. The pattern and my measurements stay private, next to that program."""
import os, sys, re, html, json, math
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = os.environ.get('GUIDE_LANG', 'en')
rd = lambda f: open(os.path.join(H, f), encoding='utf-8').read()
esc = lambda t: html.escape(t, quote=True)
P = {'en': '', 'it': 'it/', 'de': 'de/'}; N = {'en': 'English', 'it': 'Italiano', 'de': 'Deutsch'}; up = '' if L == 'en' else '../'
URL = 'https://laura-guerinoni.github.io/Sewing/dress/cut/'
LT = json.load(open(os.path.join(H, 'dress', 'cut_layouts.json')))
NI, NI2, WR, EDGE, INK, PAP, FOAM, FOAME, RED = '#8a67a6', '#6c4a8a', '#dccdea', '#3a2550', '#2a1518', '#fffaf0', '#f3e3b5', '#a98a43', '#7c1220'
def fmt(v, d=1, lang=None): t = f'{v:.{d}f}'; return t if (lang or L) == 'en' else t.replace('.', ',')
def metres(cm): return math.ceil(cm * 1.1 / 10 - 1e-9) / 10     # the layout and 10% for washing and straightening the ends, up to the next 10 cm
LEN = {k: LT[k]['length'] for k in LT if 'length' in LT[k]}
BUY = {w: {p: metres(LEN[f'{p}{w}']) for p in ('top', 'skirt', 'dress')} for w in (140, 150)}
PDF = ('colette-dress-my-size.pdf', 'colette-top-my-size.pdf', 'colette-skirt-my-size.pdf')   # whole dress, top, skirt: in dress/cut/, made by the private pattern script
APART = {w: metres(LEN[f'top{w}'] + LEN[f'skirt{w}']) for w in (140, 150)}   # the top cut from one end, the skirt from the rest

UI = {'en': dict(back='Back', next='Next', listen='Listen', pause='Pause', opt='Voice', voice='Voice', auto='Turn the page by itself', go='Go to page', std='Standard voice', lang='Language', home='All sewing resources',
                 none='This device has no English voice. You can add one in its settings, under text to speech.', fail='This browser can’t read the page aloud. Try Chrome, Safari or Edge.'),
      'it': dict(back='Indietro', next='Avanti', listen='Ascolta', pause='Pausa', opt='Voce', voice='Voce', auto='Cambia pagina da sola', go='Vai alla pagina', std='Voce standard', lang='Lingua', home='Tutte le risorse di cucito',
                 none='Questo dispositivo non ha una voce italiana. Puoi aggiungerla nelle impostazioni, nella sezione sulla sintesi vocale.', fail='Questo browser non può leggere la pagina ad alta voce. Prova Chrome, Safari o Edge.'),
      'de': dict(back='Zurück', next='Weiter', listen='Anhören', pause='Pause', opt='Stimme', voice='Stimme', auto='Seiten von selbst umblättern', go='Zur Seite', std='Standardstimme', lang='Sprache', home='Alle Näh-Seiten',
                 none='Dieses Gerät hat keine deutsche Stimme. Du kannst in den Einstellungen unter Sprachausgabe eine hinzufügen.', fail='Dieser Browser kann die Seite nicht vorlesen. Versuch es mit Chrome, Safari oder Edge.')}[L]
W = {'en': dict(fold='fold', sel='selvedges', right='right side', wrong='wrong side', open='opened out', bias='bias strips', straps='straps', edge='top edge', same='the same', m='m', cut2='one cut, two pieces', x2='×2', sel2='selvedges, one on top of the other', long='long', buy='buy {x}', half=('{w} cm', 'folded in half')),
     'it': dict(fold='piega', sel='cimose', right='dritto', wrong='rovescio', open='aperto', bias='strisce di sbieco', straps='spalline', edge='bordo', same='uguali', m='m', cut2='un taglio, due pezzi', x2='×2', sel2='cimose, una sull’altra', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà')),
     'de': dict(fold='Bruch', sel='Webkanten', right='rechte Seite', wrong='linke Seite', open='aufgeklappt', bias='Schrägstreifen', straps='Träger', edge='Kante', same='gleich', m='m', cut2='ein Schnitt, zwei Teile', x2='×2', sel2='Webkanten, aufeinander', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'))}[L]

# ---------- drawing, in cm: the fabric lies along x, the selvedges at the top, the fold at the bottom
def pth(Q, close=True): return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in Q) + ('Z' if close else '')
def poly(Q, fill, stroke=EDGE, sw=.35): return f'<path d="{pth(Q)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
def line(Q, stroke=EDGE, sw=.35, dash=None): return f'<path d="{pth(Q, False)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>'
def txt(x, y, t, fs=4, fill=INK, w=700, anchor='middle', rot=0):
    r = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ''
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{fs}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" dominant-baseline="central"{r}>{esc(t)}</text>'
def arrow(a, b, sw=.5, hd=2.2, col=INK):
    "a line with a head at both ends"
    d = math.atan2(b[1] - a[1], b[0] - a[0]); o = [line([a, b], col, sw)]
    for p_, s in ((a, 1), (b, -1)):
        bx, by = p_[0] + s * hd * math.cos(d), p_[1] + s * hd * math.sin(d); nx, ny = hd * .45 * math.sin(d), -hd * .45 * math.cos(d)
        o.append(f'<path d="{pth([(bx + nx, by + ny), p_, (bx - nx, by - ny)])}" fill="{col}"/>')
    return ''.join(o)
def flat(e): return [q for k in e for q in k[:-1]]
def turn(Fw): return lambda q: (q[1], Fw - q[0])          # the layout (x across from the fold, y along) to the picture
def piece(pc, T, num=True, grain=True):
    E = [[T(q) for q in e] for e in pc['cut']]; o = [poly(flat(E), PAP)]
    for e, l in zip(E, pc['lab']):
        if l == 'f': o.append(line(e, NI2, .9, '2.4 1.2'))
    if grain: o.append(arrow(T(pc['grain'][0]), T(pc['grain'][1]), .35, 1.6, '#8a5a60'))
    if num: o.append(numb(T(pc['c']), pc['k']))
    return ''.join(o)

def numb(c, k):
    "the piece number in a red circle"
    z = 7 if k >= 7 else 5.5; k = str(k)
    return f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{z * .72:.2f}" fill="{RED}"/>' + txt(c[0], c[1] + .1, k, z * (.82 if len(k) > 1 else 1), '#fff4ea')
def fabric(x0, y0, w, h, sel=None):
    "folded fabric: the wrong side shows, the selvedges above, the fold below"
    o = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{WR}"/>', line([(x0, y0), (x0 + w, y0)], NI2, .6), line([(x0, y0 + h), (x0 + w, y0 + h)], NI2, .9, '2.4 1.2'),
         txt(x0 + 1, y0 - 3.2, sel or W['sel'], 4.2, NI2, 600, 'start'), txt(x0 + 1, y0 + h + 3.4, W['fold'], 4.2, NI2, 600, 'start')]
    return ''.join(o)
def svg(vb, body, label, cls='pic'): return f'<svg class="{cls}" viewBox="{vb}" role="img" aria-label="{esc(label)}" font-family="Figtree,Arial,sans-serif">{body}</svg>'

def layout_svg(key, label, card=False):
    lt = LT[key]; Fw = lt['folded']; Ln = lt['length']; T0 = turn(Fw)
    if card:                                                      # small: the fabric cut in two rows, one under the other
        half = math.ceil(Ln / 2 / 10) * 10; rows = []
        for r in range(2):
            dy = r * (Fw + 8); x_from = r * half
            T = lambda q, dy=dy, x_from=x_from: (T0(q)[0] - x_from, T0(q)[1] + dy)
            body = f'<rect x="0" y="{dy}" width="{half}" height="{Fw}" fill="{WR}"/>' + ''.join(piece(pc, T, num=False, grain=False) for pc in lt['pieces'])
            rows.append(f'<clipPath id="r{key}{r}"><rect x="0" y="{dy}" width="{half}" height="{Fw}"/></clipPath><g clip-path="url(#r{key}{r})">{body}</g>' + line([(0, dy + Fw), (half, dy + Fw)], NI2, .9, '2.4 1.2'))
        return svg(f'-2 -2 {half + 4} {2 * Fw + 12}', ''.join(rows), label, 'cardpic')
    m = 4; y0 = 10; T = lambda q: (T0(q)[0] + m, T0(q)[1] + y0)
    body = fabric(m, y0, Ln, Fw, sel=W['sel2']) + ''.join(piece(pc, T) for pc in lt['pieces'])
    body += ''.join(poly([T(q) for q in s_['pts']], NI, NI2, .3) for s_ in lt.get('strips', []))
    # the length, along the fold: what you buy
    yb = y0 + Fw + 9; body += arrow((m, yb), (m + Ln, yb), .5, 2.2, RED)
    for x in (m, m + Ln): body += line([(x, yb - 3), (x, yb + 3)], RED, .4)
    body += txt(m + Ln / 2, yb + 5, f'{fmt(Ln / 100, 2)} {W["m"]} {W["long"]}', 5, RED) + txt(m + Ln / 2, yb + 10.5, W['buy'].format(x=mm(metres(Ln))), 4.2, RED, 600)
    # the width, from the fold to the selvedges: the fabric folded in half
    xr = m + Ln + 5; body += arrow((xr, y0), (xr, y0 + Fw), .5, 2.2, RED)
    for y in (y0, y0 + Fw): body += line([(xr - 3, y), (xr + 3, y)], RED, .4)
    a, b = W['half']; a = a.format(w=fmt(lt['width'], 0))
    body += txt(xr + 3, y0 + Fw / 2 - 5, f'{fmt(Fw, 0)} cm', 5, RED, 700, 'start') + txt(xr + 3, y0 + Fw / 2 + .5, a, 3.8, RED, 600, 'start') + txt(xr + 3, y0 + Fw / 2 + 5, b, 3.8, RED, 600, 'start')
    wr = 3 + max(len(f'{fmt(Fw, 0)} cm') * 5, len(a) * 3.8, len(b) * 3.8) * .56
    return svg(f'0 0 {math.ceil(xr + wr + 2)} {Fw + y0 + 27}', body, label, 'lay')

def find(k, key='dress140'): return next(pc for pc in LT[key]['pieces'] if pc['k'] == k)
def norm(pc, Fw=70):
    "a piece as the pictures show it, its corner at 0,0, and its size"
    T0 = turn(Fw); Q = [T0(q) for q in flat(pc['cut'])]; x0, y0 = min(q[0] for q in Q), min(q[1] for q in Q)
    return (lambda q: (T0(q)[0] - x0, T0(q)[1] - y0)), max(q[0] for q in Q) - x0, max(q[1] for q in Q) - y0
def moved(T, dx, dy): return lambda q: (T(q)[0] + dx, T(q)[1] + dy)

def fold_svg():
    "folded fabric, one corner turned back to show the right side inside"
    w, h = 100, 64; o = fabric(6, 10, w, h)
    a, b, c, f = (6 + w - 30, 10), (6 + w, 10), (6 + w, 40), (6 + w - 30, 40)
    o += poly([a, b, c], NI, NI2, .3) + poly([a, c, f], NI2, NI2, .3)          # under the corner, and the corner turned back
    o += txt(6 + w - 12, 21, W['right'], 4.2, '#fff4ea') + txt(6 + 34, 10 + h / 2, W['wrong'], 5.5, NI2)
    return svg(f'0 0 {w + 12} {h + 20}', o, f'{W["wrong"]}, {W["right"]}, {W["fold"]}, {W["sel"]}')

def grain_svg():
    "a long piece, and the selvedge measured to both ends of its arrow"
    pc = find(10); T, pw, ph = norm(pc); fw, fh = pw + 16, ph + 26; A = moved(T, 14, 10 + fh - ph - 5)
    o = fabric(6, 10, fw, fh) + piece(pc, A, num=False)
    a, b = A(pc['grain'][0]), A(pc['grain'][1])
    for p_ in (a, b): o += arrow((p_[0], 10.3), (p_[0], p_[1] - .5), .4, 1.6, RED)
    o += txt((a[0] + b[0]) / 2, 10 + (a[1] - 10) * .4, W['same'], 4.6, RED)
    return svg(f'0 0 {fw + 12} {fh + 20}', o, W['same'])

def onfold_svg():
    "piece 3 with its fold edge on the fold, and the whole piece it gives"
    pc = find(3); T, pw, ph = norm(pc); fw, fh = pw + 12, ph + 12; A = moved(T, 12, 10 + fh - ph)
    o = fabric(6, 10, fw, fh) + piece(pc, A)
    x0 = fw + 22; mid = 10 + ph                                          # opened: the piece and its mirror across the fold
    B = moved(T, x0, 10); C = lambda q: (B(q)[0], 2 * mid - B(q)[1])
    for F in (B, C): o += poly(flat([[F(q) for q in e] for e in pc['cut']]), WR, NI2, .35)
    o += numb(B(pc['c']), 3)
    o += line([(x0 - 2, mid), (x0 + pw + 2, mid)], NI2, .6, '2.4 1.2') + txt(x0 + pw / 2, mid + ph + 5, W['open'], 4.5, NI2)
    o += arrow((fw + 9, 10 + fh / 2), (fw + 17, 10 + fh / 2), .5, 1.8, RED)
    return svg(f'0 0 {x0 + pw + 6} {max(fh, 2 * ph) + 22}', o, W['open'])

def two_svg():
    "piece 4 on the folded fabric, and the pair one cut gives"
    pc = find(4); T, pw, ph = norm(pc); fw, fh = pw + 12, ph + 14; A = moved(T, 12, 10 + (fh - ph) / 2)
    o = fabric(6, 10, fw, fh) + piece(pc, A)
    x0 = fw + 22; B = moved(T, x0, 10 + (fh - ph) / 2); C = lambda q: (2 * x0 + 2 * pw + 6 - B(q)[0], B(q)[1])
    for F in (B, C): o += poly(flat([[F(q) for q in e] for e in pc['cut']]), WR, NI2, .35) + numb(F(pc['c']), 4)
    o += arrow((fw + 9, 10 + fh / 2), (fw + 17, 10 + fh / 2), .5, 1.8, RED) + txt(x0 + pw + 3, 10 + fh + 5, W['cut2'], 4.5, NI2)
    return svg(f'0 0 {x0 + 2 * pw + 12} {fh + 20}', o, W['cut2'])

def god_svg():
    "the first three godets of the whole-dress layout, as they lie there"
    lt = LT['dress140']; Fw = lt['folded']; T0 = turn(Fw); gs = [pc for pc in lt['pieces'] if pc['k'] == 13]
    gs = sorted(gs, key=lambda pc: min(q[1] for q in flat(pc['cut'])))[:3]; x1 = max(q[1] for pc in gs for q in flat(pc['cut'])) + 4
    T = moved(T0, 6, 10); o = fabric(6, 10, x1, Fw)
    for pc in gs:
        o += piece(pc, T); Q = [T(q) for q in flat(pc['cut'])]
        o += txt((min(q[0] for q in Q) + max(q[0] for q in Q)) / 2, T(pc['c'])[1] - 7.6, W['x2'], 6, RED)
    return svg(f'0 0 {x1 + 12} {Fw + 20}', o, W['x2'])

def bias_svg():
    "strips at 45 degrees: the straps 4 cm wide, the top edge 3 cm, named at their top ends"
    fw, fh = 84, 46; o = fabric(6, 10, fw, fh); c = math.sqrt(.5)
    def band(x, w, l, col):
        p0 = (x, 10 + fh - 3); p1 = (p0[0] + l * c, p0[1] - l * c); n = (w * c, w * c)
        return poly([(p0[0] - n[0], p0[1] - n[1]), (p1[0] - n[0], p1[1] - n[1]), p1, p0], col, NI2, .3), p1
    a, e1 = band(18, 4, 50, NI); b, _ = band(30, 3, 28, NI2); d, e2 = band(36, 3, 28, NI2)
    o += a + b + d + txt(e1[0] + 2.5, e1[1], W['straps'], 4.4, INK, 700, 'start') + txt(e2[0] + 2.5, e2[1], W['edge'], 4.4, INK, 700, 'start')
    return svg(f'0 0 {fw + 12} {fh + 20}', o, W['bias'])

def foam_svg():
    "the foam drawn half at a time: round the paper, then the paper flipped at its fold"
    o = ''; y = 6; wmax = 0
    for k in ('a', 'b'):
        E = LT['foam'][k]['cut']; Q = flat(E); x0, y0 = min(q[0] for q in Q), min(q[1] for q in Q); h = max(q[1] for q in Q) - y0
        fx = next(e for e, l in zip(E, LT['foam'][k]['lab']) if l == 'f')[0][0]
        A = lambda q: (q[0] - x0 + 8, q[1] - y0 + y); f = A((fx, 0))[0]; B = lambda q: (2 * f - A(q)[0], A(q)[1])
        o += poly([A(q) for q in Q], PAP) + f'<path d="{pth([B(q) for q in Q])}" fill="none" stroke="{NI2}" stroke-width=".45" stroke-dasharray="1.6 1"/>'
        o += txt((min(A(q)[0] for q in Q) + f) / 2, y + h / 2, k, 7, FOAME) + line([(f, y - 2), (f, y + h + 2)], NI2, .7, '2.4 1.2')
        wmax = max(wmax, 2 * f - 8); y += h + 6
    return svg(f'0 0 {wmax + 12} {y + 2}', f'<rect x="2" y="2" width="{wmax + 8}" height="{y - 2}" rx="2" fill="{FOAM}" stroke="{FOAME}" stroke-width=".4"/>' + o, 'a, b')

def dress_svg():
    "the finished dress from the front, in lilac (the map of the dress study)"
    mi = lambda Q: [(420 - x, y) for x, y in Q]
    SK7 = [(188, 196), (232, 196), (240, 262), (246, 458), (174, 458), (180, 262)]; SK8 = [(232, 196), (254, 196), (290, 266), (318, 446), (268, 456), (240, 262)]
    SK9 = [(254, 196), (272, 196), (312, 268), (374, 424), (344, 436), (290, 266)]; GO = [[(240, 262), (246, 458), (282, 462)], [(290, 266), (318, 446), (352, 442)], [(312, 268), (374, 424), (398, 408)]]
    P4 = [(262, 78), (284, 104), (272, 196), (232, 196), (240, 152), (270, 122)]
    def q(path):
        o = []; t = re.findall(r'[MLQZ]|-?\d+\.?\d*', path); i = 0; cur = None
        while i < len(t):
            if t[i] in 'ML': cur = (float(t[i + 1]), float(t[i + 2])); o.append(cur); i += 3
            elif t[i] == 'Q':
                a, b, x, y = map(float, t[i + 1:i + 5]); o += [((1 - u) ** 2 * cur[0] + 2 * (1 - u) * u * a + u * u * x, (1 - u) ** 2 * cur[1] + 2 * (1 - u) * u * b + u * u * y) for u in (k / 12 for k in range(1, 13))]; cur = (x, y); i += 5
            else: i += 1
        return o
    parts = [(SK7, NI), (SK8, NI), (mi(SK8), NI), (SK9, NI), (mi(SK9), NI)] + [(g, NI2) for g in GO] + [(mi(g), NI2) for g in GO] + \
            [(P4, NI), (mi(P4), NI), (q('M180 152Q210 138 240 152L232 196L188 196Z'), NI), (q('M150 112Q180 98 210 112Q240 98 270 112Q268 146 240 152Q210 138 180 152Q152 146 150 112Z'), NI),
             (q('M158 78Q210 96 262 78L270 112Q240 98 210 112Q180 98 150 112Z'), NI)]
    o = ''.join(poly([(x / 10, y / 10) for x, y in Q], c, '#fff', .3) for Q, c in parts)
    for x in (158, 262): o += line([(x / 10, 7.8), ((x + (6 if x < 210 else -6)) / 10, 1.2)], EDGE, .45)
    return svg('1 0 40 47.5', o, 'Colette', 'cov')

# ---------- the words
IDS = ['start', 'need', 'which', 'later', 'more', 'prep', 'fold', 'grain', 'onfold', 'two', 'god', 'lay140', 'lay150', 'laytop', 'skirt140', 'skirt150', 'cut', 'bias', 'foam']
PG = {i: n + 1 for n, i in enumerate(IDS)}
mm = lambda v: f'{fmt(v)} {W["m"]}'
lk = lambda i, t: f'<a href="#{i}">{t}</a>'
X = {
 'en': dict(title='Colette: cutting the fabric', desc='How to fold the fabric, where each piece of my Colette pattern goes and how much fabric to buy, for the whole dress, the top or the skirt. It reads itself aloud.',
  cover=dict(h='Cutting the Colette dress', lead='How to fold the fabric, where each piece goes and how much to buy, for my Colette pattern in my size: the whole dress, the top or the skirt.', how='Use Next and Back, or the arrow keys. Listen reads the page aloud.'),
  need=dict(h='How much fabric to buy', lead='For my pattern, with 1.5 cm seam allowance and a 4 cm hem, and 10% more for washing and for straightening the ends. Use the column of the PDF you print.',
            cols=['Fabric width', 'Top only', 'Skirt only', 'Whole dress'],
            tip='The whole dress costs only a little more than the skirt: the top fits in the gaps between the godets. A fabric with a direction (a print that has a top, velvet) needs more.'),
  which=dict(h='Which PDF are you using?', lead='The pattern comes as one PDF for the whole dress, or as two: the top and the skirt. Each has its own layout and its own extras. Tap a name to download its PDF.',
             cols=['PDF', 'Pieces', 'Fabric, 140 / 150 cm wide', 'Also cut', 'Layout'],
             names=('Whole dress', 'Top only', 'Skirt only'), pieces=('1 to 13, foam a and b', '1 to 6, foam a and b', '7 to 13'),
             also=('foam, bias strips, interfacing on 6 and 12', 'foam, bias strips, interfacing on 6', 'interfacing on 12'), pages=('pages {a} and {b}', 'page {a}', 'pages {a} and {b}'),
             tip='Whole dress or top: make the test top first, from pieces 1 to 6 in cheap cotton.'),
  later=dict(h='The top now, the skirt later', lines=['Buy all the fabric now, {d140} if it is 140 cm wide, {d150} if it is 150 cm: another roll can have a slightly different colour.',
             'Print the skirt too. Lay out all the paper pieces as in the {lk}, and cut only the top pieces.', 'Fold the rest of the fabric and keep it. Later, put the skirt pieces back in their places and cut them.',
             'If you cut the top from one end of the fabric instead, you need {a140} if it is 140 cm wide, {a150} if it is 150 cm.'], lk='whole-dress layout'),
  more=dict(h='What else to cut', lines=['Foam, 3 mm thick, only for the top: a piece of 50 × 30 cm for pieces a and b.', 'Iron-on interfacing, in strips 3 cm wide: one along the zip edge of each piece 6 (top) and of each piece 12 (skirt).',
            'Cheap cotton for the test top: 0.5 m.'], tip='Cut and sew the test top first, with the foam in. Fix the paper before you cut the good fabric.'),
  prep=dict(h='Before you cut', lines=['Wash and dry the fabric as you will wash the dress: linen shrinks the first time. Then iron it.', 'Straighten both cut ends: pull a thread from selvedge to selvedge and cut along the line it leaves.',
            'Print the pattern at 100%, check the 5 cm square and tape the pages together.', 'Cut the paper pieces on the solid line: the 1.5 cm allowance is already in it.']),
  fold=dict(h='Fold the fabric in two', lines=['Fold it lengthways, selvedge on selvedge.', 'The right side goes inside: you see the wrong side.', 'Both selvedges must meet along the whole length. Smooth the fabric flat on the table, without pulling it.'],
            tip='The selvedge is the finished edge of the fabric, the one that doesn’t fray.'),
  grain=dict(h='The grain arrow', lines=['Every piece has an arrow. It runs parallel to the selvedge and to the fold.', 'Measure from the selvedge to both ends of the arrow: the two numbers must be the same.', 'You can turn a piece upside down: the arrow stays parallel. Never lay it at a slant.'],
             tip='If the fabric has a direction, don’t turn pieces upside down: lay them all with the waist the same way.'),
  onfold=dict(h='The pieces on the fold: 1, 2, 3 and 7', lines=['Lay the edge marked FOLD exactly on the fold of the fabric.', 'Don’t cut that edge.', 'Open it out: you have one whole piece, twice the paper.']),
  two=dict(h='The pieces cut twice: 4, 5, 6 and 8 to 12', lines=['Lay them anywhere on the folded fabric, the arrow parallel to the selvedge.', 'One cut goes through both layers: you get a pair, one the mirror of the other, for the right and the left side.']),
  god=dict(h='The godets: 10 of piece 13', lines=['On the folded fabric each cut gives 2 godets: you need 5 cuts.', 'Lay them one after the other, one near the fold and the next near the selvedges, all pointing the same way.', 'The arrow runs down the middle of the godet, parallel to the selvedge.']),
  lay140=dict(h='Whole dress, 140 cm fabric', lines=['Folded, the fabric is 70 cm wide. The pieces take {L}.', 'Lay the long skirt pieces and the godets first, then the top pieces in the gaps.', 'The lilac strips are the bias strips for the straps and the top edge.']),
  lay150=dict(h='Whole dress, 150 cm fabric', lines=['Folded, the fabric is 75 cm wide. The pieces take {L}.', 'The numbers are the pattern pieces. The small arrows are the grain.']),
  laytop=dict(h='Top only', lines=['For the top PDF: pieces 1 to 6 and the bias strips.', 'Fold the fabric in two lengthways, selvedge on selvedge: 140 cm wide becomes 70 cm.', 'The pieces take {L} of its length. Buy {B}.', 'Fabric 150 cm wide takes the same length. Folded, it is 75 cm wide.', 'The same layout works for the test top in cheap cotton, without the strips.']),
  skirt140=dict(h='Skirt only, 140 cm fabric', lines=['For the skirt PDF: pieces 7 to 13. Folded, the fabric is 70 cm wide, and the pieces take {L}.', 'No bias strips here: they are in the layout of the top.']),
  skirt150=dict(h='Skirt only, 150 cm fabric', lines=['For the skirt PDF: pieces 7 to 13. Folded, the fabric is 75 cm wide, and the pieces take {L}.', 'No bias strips here: they are in the layout of the top.']),
  cut=dict(h='Pin, cut, mark', lines=['Pin the paper or hold it down with weights, without lifting the fabric.', 'Cut on the solid line with long strokes of the scissors.', 'Before you take the paper off, mark the godet dots on pieces 7 to 12, on the wrong side, with chalk or an erasable pen.', 'Keep each piece with its paper until you sew it.']),
  bias=dict(h='The bias strips (top)', lines=['Cut them at 45° to the selvedge, where the layout shows them.', 'Straps: 2 strips 4 cm wide and 50 cm long.', 'Top edge: strips 3 cm wide, 110 cm in all.'],
            tip='On the folded fabric each cut gives two strips. The straps are not a pattern piece: check their length on you, with the test top on.'),
  foam=dict(h='The foam: pieces a and b (top)', lines=['Don’t fold the foam. Draw round half the paper piece, flip the paper at the fold line and draw the other half.', 'Cut on the line: you get one whole a and one whole b.', 'Where a and b meet there is no allowance: the edges touch, they don’t overlap.'])),
 'it': dict(title='Colette: tagliare la stoffa', desc='Come piegare la stoffa, dove mettere ogni pezzo del mio cartamodello Colette e quanta stoffa comprare, per il vestito intero, il top o la gonna. Si legge ad alta voce.',
  cover=dict(h='Tagliare il vestito Colette', lead='Come piegare la stoffa, dove mettere ogni pezzo e quanta stoffa comprare, per il mio cartamodello Colette nella mia taglia: vestito intero, top o gonna.', how='Usa Avanti e Indietro, oppure le frecce della tastiera. Ascolta legge la pagina ad alta voce.'),
  need=dict(h='Quanta stoffa comprare', lead='Per il mio cartamodello, con margini di cucitura di 1,5 cm e orlo di 4 cm, più il 10% per il lavaggio e per pareggiare i bordi. Guarda la colonna del PDF che stampi.',
            cols=['Stoffa alta', 'Solo il top', 'Solo la gonna', 'Vestito intero'],
            tip='Il vestito intero costa poco più della gonna: il top entra negli spazi tra i gheroni. Una stoffa con un verso (una stampa con un sopra e un sotto, il velluto) ne vuole di più.'),
  which=dict(h='Quale PDF usi?', lead='Il cartamodello c’è in un PDF per il vestito intero, oppure in due: il top e la gonna. Ognuno ha il suo schema e le sue cose in più. Tocca un nome per scaricare il suo PDF.',
             cols=['PDF', 'Pezzi', 'Stoffa, alta 140 / 150 cm', 'Taglia anche', 'Schema'],
             names=('Vestito intero', 'Solo il top', 'Solo la gonna'), pieces=('da 1 a 13, gommapiuma a e b', 'da 1 a 6, gommapiuma a e b', 'da 7 a 13'),
             also=('gommapiuma, sbieco, teletta sul 6 e sul 12', 'gommapiuma, sbieco, teletta sul 6', 'teletta sul 12'), pages=('pagine {a} e {b}', 'pagina {a}', 'pagine {a} e {b}'),
             tip='Vestito intero o top: fai prima il top di prova, con i pezzi da 1 a 6 in cotone economico.'),
  later=dict(h='Prima il top, la gonna dopo', lines=['Compra subito tutta la stoffa, {d140} se è alta 140 cm, {d150} se è alta 150: un altro rotolo può avere un colore un po’ diverso.',
             'Stampa anche la gonna. Stendi tutti i pezzi di carta come nello {lk} e taglia solo quelli del top.', 'Piega il resto della stoffa e mettilo da parte. Più tardi rimetti i pezzi della gonna al loro posto e tagliali.',
             'Se invece tagli il top da un capo della stoffa, ti servono {a140} se è alta 140 cm, {a150} se è alta 150.'], lk='schema del vestito intero'),
  more=dict(h='Che cos’altro tagliare', lines=['Gommapiuma spessa 3 mm, solo per il top: un pezzo di 50 × 30 cm per i pezzi a e b.', 'Teletta adesiva, a strisce larghe 3 cm: una lungo il lato della cerniera di ogni pezzo 6 (top) e di ogni pezzo 12 (gonna).',
            'Cotone economico per il top di prova: 0,5 m.'], tip='Taglia e cuci prima il top di prova, con la gommapiuma dentro. Correggi la carta prima di tagliare la stoffa buona.'),
  prep=dict(h='Prima di tagliare', lines=['Lava e asciuga la stoffa come laverai il vestito: il lino si restringe la prima volta. Poi stirala.', 'Raddrizza i due bordi tagliati: tira un filo da cimosa a cimosa e taglia lungo la riga che lascia.',
            'Stampa il cartamodello al 100%, controlla il quadrato di 5 cm e unisci i fogli con lo scotch.', 'Ritaglia i pezzi di carta sulla linea continua: il margine di 1,5 cm è già compreso.']),
  fold=dict(h='Piega la stoffa a metà', lines=['Piegala per il lungo, cimosa su cimosa.', 'Il dritto va all’interno: vedi il rovescio.', 'Le due cimose devono combaciare per tutta la lunghezza. Liscia la stoffa sul tavolo, senza tirarla.'],
            tip='La cimosa è il bordo finito della stoffa, quello che non si sfilaccia.'),
  grain=dict(h='La freccia del drittofilo', lines=['Ogni pezzo ha una freccia. Va parallela alla cimosa e alla piega.', 'Misura dalla cimosa ai due capi della freccia: le due misure devono essere uguali.', 'Puoi girare un pezzo sottosopra: la freccia resta parallela. Non metterlo mai di sbieco.'],
             tip='Se la stoffa ha un verso, non girare i pezzi sottosopra: mettili tutti con la vita dalla stessa parte.'),
  onfold=dict(h='I pezzi sulla piega: 1, 2, 3 e 7', lines=['Metti il bordo segnato FOLD esattamente sulla piega della stoffa.', 'Non tagliare quel bordo.', 'Quando apri, hai un pezzo intero, il doppio della carta.']),
  two=dict(h='I pezzi da tagliare 2 volte: 4, 5, 6 e da 8 a 12', lines=['Mettili dove vuoi sulla stoffa piegata, con la freccia parallela alla cimosa.', 'Un taglio passa i due strati: ottieni una coppia, uno a specchio dell’altro, per il lato destro e il sinistro.']),
  god=dict(h='I gheroni: 10 del pezzo 13', lines=['Sulla stoffa piegata ogni taglio dà 2 gheroni: ti servono 5 tagli.', 'Mettili uno dopo l’altro, uno vicino alla piega e il successivo vicino alle cimose, tutti con la punta dalla stessa parte.', 'La freccia corre nel mezzo del gherone, parallela alla cimosa.']),
  lay140=dict(h='Vestito intero, stoffa alta 140 cm', lines=['Piegata, la stoffa è larga 70 cm. I pezzi occupano {L}.', 'Stendi prima i pezzi lunghi della gonna e i gheroni, poi i pezzi del top negli spazi.', 'Le strisce lilla sono lo sbieco per le spalline e il bordo in alto.']),
  lay150=dict(h='Vestito intero, stoffa alta 150 cm', lines=['Piegata, la stoffa è larga 75 cm. I pezzi occupano {L}.', 'I numeri sono i pezzi del cartamodello. Le frecce piccole sono il drittofilo.']),
  laytop=dict(h='Solo il top', lines=['Per il PDF del top: pezzi da 1 a 6 e le strisce di sbieco.', 'Piega la stoffa a metà per il lungo, cimosa su cimosa: alta 140 cm, piegata diventa 70.', 'I pezzi occupano {L} di lunghezza. Compra {B}.', 'Con stoffa alta 150 cm serve la stessa lunghezza. Piegata, è larga 75 cm.', 'Lo stesso schema va bene per il top di prova in cotone economico, senza le strisce.']),
  skirt140=dict(h='Solo la gonna, stoffa alta 140 cm', lines=['Per il PDF della gonna: pezzi da 7 a 13. Piegata, la stoffa è larga 70 cm, e i pezzi occupano {L}.', 'Qui non c’è lo sbieco: è nello schema del top.']),
  skirt150=dict(h='Solo la gonna, stoffa alta 150 cm', lines=['Per il PDF della gonna: pezzi da 7 a 13. Piegata, la stoffa è larga 75 cm, e i pezzi occupano {L}.', 'Qui non c’è lo sbieco: è nello schema del top.']),
  cut=dict(h='Fissa, taglia, segna', lines=['Fissa la carta con gli spilli o tienila giù con dei pesi, senza sollevare la stoffa.', 'Taglia sulla linea continua, con colpi lunghi delle forbici.', 'Prima di togliere la carta, segna i pallini dei gheroni sui pezzi da 7 a 12, sul rovescio, con il gesso o una penna cancellabile.', 'Tieni ogni pezzo con la sua carta finché non lo cuci.']),
  bias=dict(h='Le strisce di sbieco (top)', lines=['Tagliale a 45° dalla cimosa, dove le mostra lo schema.', 'Spalline: 2 strisce larghe 4 cm e lunghe 50 cm.', 'Bordo in alto: strisce larghe 3 cm, 110 cm in tutto.'],
            tip='Sulla stoffa piegata ogni taglio dà due strisce. Le spalline non sono un pezzo del cartamodello: controlla la lunghezza su di te, con il top di prova addosso.'),
  foam=dict(h='La gommapiuma: pezzi a e b (top)', lines=['Non piegare la gommapiuma. Disegna il contorno di metà pezzo di carta, gira la carta sulla linea della piega e disegna l’altra metà.', 'Taglia sulla linea: ottieni una a intera e una b intera.', 'Dove a e b si toccano non c’è margine: i bordi si accostano, non si sovrappongono.'])),
 'de': dict(title='Colette: den Stoff zuschneiden', desc='Wie du den Stoff faltest, wohin jedes Teil meines Colette-Schnitts kommt und wie viel Stoff du kaufst, für das ganze Kleid, das Oberteil oder den Rock. Die Seite liest sich vor.',
  cover=dict(h='Das Kleid Colette zuschneiden', lead='Wie du den Stoff faltest, wohin jedes Teil kommt und wie viel du kaufst, für meinen Colette-Schnitt in meiner Größe: ganzes Kleid, Oberteil oder Rock.', how='Nimm Weiter und Zurück oder die Pfeiltasten. Anhören liest die Seite vor.'),
  need=dict(h='Wie viel Stoff du kaufst', lead='Für meinen Schnitt, mit 1,5 cm Nahtzugabe und 4 cm Saum, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Nimm die Spalte des PDFs, das du druckst.',
            cols=['Stoffbreite', 'Nur das Oberteil', 'Nur der Rock', 'Ganzes Kleid'],
            tip='Das ganze Kleid braucht kaum mehr als der Rock: Das Oberteil passt in die Lücken zwischen den Keilen. Stoff mit Richtung (ein Druck mit oben und unten, Samt) braucht mehr.'),
  which=dict(h='Welches PDF nimmst du?', lead='Den Schnitt gibt es als ein PDF für das ganze Kleid oder als zwei: Oberteil und Rock. Jedes hat seinen eigenen Zuschnitt und eigene Extras. Tipp auf einen Namen, um sein PDF zu laden.',
             cols=['PDF', 'Teile', 'Stoff, 140 / 150 cm breit', 'Außerdem', 'Zuschnitt'],
             names=('Ganzes Kleid', 'Nur das Oberteil', 'Nur der Rock'), pieces=('1 bis 13, Schaum a und b', '1 bis 6, Schaum a und b', '7 bis 13'),
             also=('Schaum, Schrägstreifen, Vlies auf 6 und 12', 'Schaum, Schrägstreifen, Vlies auf 6', 'Vlies auf 12'), pages=('Seiten {a} und {b}', 'Seite {a}', 'Seiten {a} und {b}'),
             tip='Ganzes Kleid oder Oberteil: Näh zuerst das Probeoberteil, aus den Teilen 1 bis 6 in billiger Baumwolle.'),
  later=dict(h='Erst das Oberteil, der Rock später', lines=['Kauf den ganzen Stoff jetzt, {d140} bei 140 cm Breite, {d150} bei 150 cm: Ein anderer Ballen kann eine etwas andere Farbe haben.',
             'Druck auch den Rock aus. Leg alle Papierteile wie im {lk} und schneide nur die Teile des Oberteils.', 'Falte den Rest des Stoffs und heb ihn auf. Später legst du die Rockteile wieder an ihren Platz und schneidest sie.',
             'Schneidest du das Oberteil stattdessen an einem Ende des Stoffs, brauchst du {a140} bei 140 cm Breite, {a150} bei 150 cm.'], lk='Zuschnitt für das ganze Kleid'),
  more=dict(h='Was du sonst zuschneidest', lines=['Schaumstoff, 3 mm dick, nur für das Oberteil: ein Stück von 50 × 30 cm für die Teile a und b.', 'Bügelvlies, in Streifen von 3 cm Breite: einer an der Reißverschlusskante jedes Teils 6 (Oberteil) und jedes Teils 12 (Rock).',
            'Billige Baumwolle für das Probeoberteil: 0,5 m.'], tip='Schneide und näh zuerst das Probeoberteil, mit dem Schaum. Änder das Papier, bevor du den guten Stoff schneidest.'),
  prep=dict(h='Bevor du schneidest', lines=['Wasch und trockne den Stoff so, wie du das Kleid waschen wirst: Leinen läuft beim ersten Mal ein. Dann bügle ihn.', 'Schneide beide Enden gerade: Zieh einen Faden von Webkante zu Webkante und schneide an der Linie entlang, die er hinterlässt.',
            'Druck den Schnitt mit 100 %, prüf das 5-cm-Quadrat und kleb die Seiten zusammen.', 'Schneide die Papierteile auf der durchgezogenen Linie aus: Die 1,5 cm Zugabe sind schon dabei.']),
  fold=dict(h='Falte den Stoff zur Hälfte', lines=['Falte ihn längs, Webkante auf Webkante.', 'Die rechte Seite kommt nach innen: Du siehst die linke Seite.', 'Beide Webkanten müssen auf der ganzen Länge aufeinanderliegen. Streich den Stoff auf dem Tisch glatt, ohne zu ziehen.'],
            tip='Die Webkante ist der feste Rand des Stoffs, der nicht ausfranst.'),
  grain=dict(h='Der Fadenlaufpfeil', lines=['Jedes Teil hat einen Pfeil. Er liegt parallel zur Webkante und zum Bruch.', 'Miss von der Webkante zu beiden Enden des Pfeils: Beide Zahlen müssen gleich sein.', 'Du kannst ein Teil auf den Kopf drehen: Der Pfeil bleibt parallel. Leg es nie schräg.'],
             tip='Hat der Stoff eine Richtung, dreh die Teile nicht auf den Kopf: Leg alle mit der Taille in dieselbe Richtung.'),
  onfold=dict(h='Die Teile im Bruch: 1, 2, 3 und 7', lines=['Leg die Kante mit FOLD genau an den Bruch des Stoffs.', 'Schneide diese Kante nicht.', 'Klapp es auf: Du hast ein ganzes Teil, doppelt so groß wie das Papier.']),
  two=dict(h='Die Teile, die du zweimal schneidest: 4, 5, 6 und 8 bis 12', lines=['Leg sie irgendwo auf den gefalteten Stoff, den Pfeil parallel zur Webkante.', 'Ein Schnitt geht durch beide Lagen: Du bekommst ein Paar, eins das Spiegelbild des anderen, für die rechte und die linke Seite.']),
  god=dict(h='Die Keile: 10 von Teil 13', lines=['Auf dem gefalteten Stoff gibt jeder Schnitt 2 Keile: Du brauchst 5 Schnitte.', 'Leg sie hintereinander, einen am Bruch und den nächsten an den Webkanten, alle mit der Spitze in dieselbe Richtung.', 'Der Pfeil läuft durch die Mitte des Keils, parallel zur Webkante.']),
  lay140=dict(h='Ganzes Kleid, 140 cm breiter Stoff', lines=['Gefaltet ist der Stoff 70 cm breit. Die Teile brauchen {L}.', 'Leg zuerst die langen Rockteile und die Keile, dann die Teile des Oberteils in die Lücken.', 'Die lila Streifen sind die Schrägstreifen für die Träger und die obere Kante.']),
  lay150=dict(h='Ganzes Kleid, 150 cm breiter Stoff', lines=['Gefaltet ist der Stoff 75 cm breit. Die Teile brauchen {L}.', 'Die Zahlen sind die Schnittteile. Die kleinen Pfeile zeigen den Fadenlauf.']),
  laytop=dict(h='Nur das Oberteil', lines=['Für das PDF des Oberteils: Teile 1 bis 6 und die Schrägstreifen.', 'Falte den Stoff längs zur Hälfte, Webkante auf Webkante: 140 cm breit wird 70 cm.', 'Die Teile brauchen {L} der Länge. Kauf {B}.', 'Bei 150 cm breitem Stoff brauchst du dieselbe Länge. Gefaltet ist er 75 cm breit.', 'Derselbe Zuschnitt passt für das Probeoberteil aus billiger Baumwolle, ohne die Streifen.']),
  skirt140=dict(h='Nur der Rock, 140 cm breiter Stoff', lines=['Für das PDF des Rocks: Teile 7 bis 13. Gefaltet ist der Stoff 70 cm breit, und die Teile brauchen {L}.', 'Hier gibt es keine Schrägstreifen: Sie sind im Zuschnitt des Oberteils.']),
  skirt150=dict(h='Nur der Rock, 150 cm breiter Stoff', lines=['Für das PDF des Rocks: Teile 7 bis 13. Gefaltet ist der Stoff 75 cm breit, und die Teile brauchen {L}.', 'Hier gibt es keine Schrägstreifen: Sie sind im Zuschnitt des Oberteils.']),
  cut=dict(h='Feststecken, schneiden, markieren', lines=['Steck das Papier fest oder beschwer es mit Gewichten, ohne den Stoff anzuheben.', 'Schneide auf der durchgezogenen Linie, mit langen Scherenschnitten.', 'Bevor du das Papier abnimmst, markier die Keilpunkte auf den Teilen 7 bis 12, auf der linken Seite, mit Kreide oder einem löschbaren Stift.', 'Lass jedes Teil bei seinem Papier, bis du es nähst.']),
  bias=dict(h='Die Schrägstreifen (Oberteil)', lines=['Schneide sie im 45°-Winkel zur Webkante, da, wo der Zuschnitt sie zeigt.', 'Träger: 2 Streifen, 4 cm breit und 50 cm lang.', 'Obere Kante: Streifen, 3 cm breit, insgesamt 110 cm.'],
            tip='Auf dem gefalteten Stoff gibt jeder Schnitt zwei Streifen. Die Träger sind kein Schnittteil: Prüf ihre Länge an dir, mit dem Probeoberteil an.'),
  foam=dict(h='Der Schaumstoff: Teile a und b (Oberteil)', lines=['Falte den Schaumstoff nicht. Zeichne um das halbe Papierteil, dreh das Papier an der Bruchlinie um und zeichne die andere Hälfte.', 'Schneide auf der Linie: Du bekommst ein ganzes a und ein ganzes b.', 'Wo a und b sich treffen, gibt es keine Zugabe: Die Kanten stoßen aneinander, ohne Überlappung.']))}[L]

SAY = {'en': [(' cm', ' centimetres'), (' m.', ' metres.'), (' m,', ' metres,'), ('×', 'by'), ('°', ' degrees'), (' / ', ' or ')],
       'it': [(' cm', ' centimetri'), (' m.', ' metri.'), (' m,', ' metri,'), ('×', 'per'), ('°', ' gradi'), ('10%', '10 per cento'), (' / ', ' o ')],
       'de': [(' cm', ' Zentimeter'), (' m.', ' Meter.'), (' m,', ' Meter,'), ('×', 'mal'), ('°', ' Grad'), ('10 %', '10 Prozent'), (' / ', ' oder ')]}[L]
def say(t):
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    for a, b in SAY: t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t.replace('’', "'")).strip()
ds = lambda t: f' data-s="{esc(say(t))}"'
LEN_ = lambda k: f'{fmt(LEN[k] / 100, 2)} {W["m"]}'

def slide(sid, t, pic=None, kind='step'):
    h = f'<h2{ds(t["h"])}>{t["h"]}</h2>'
    ul = '<ul>' + ''.join(f'<li{ds(x)}>{x}</li>' for x in t.get('lines', [])) + '</ul>' if t.get('lines') else ''
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    if kind == 'wide': return f'<section id="{sid}" class="wide lays">{h}<div class="lay-wrap">{pic}</div><div class="txt">{ul}</div>{tip}</section>\n'
    if pic is None: return f'<section id="{sid}" class="wide">{h}<div class="txt">{ul}</div>{tip}</section>\n'
    return f'<section id="{sid}">{h}<div class="step"><div class="art">{pic}</div><div class="txt">{ul}</div></div>{tip}</section>\n'
def table(sid, t, cols, rows):
    tb = '<table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr></thead><tbody>' + ''.join(
        '<tr' + ds(' '.join(f'{cols[i]}: {c}.' if i else f'{c}.' for i, c in enumerate(r))) + '>' + ''.join(f'<td data-l="{esc(cols[i])}">{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table>'
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return f'<section id="{sid}" class="wide"><h2{ds(t["h"])}>{t["h"]}</h2><p class="lead2"{ds(t["lead"])}>{t["lead"]}</p><div class="tab">{tb}</div>{tip}</section>\n'
def fill(t, **k):
    "the slide's words with the numbers put in"
    return dict(t, lines=[x.format(**k) for x in t['lines']])
def cover(t):
    return (f'<section id="start" class="cover"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p></div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart">{dress_svg()}{layout_svg("dress140", t["h"], card=True)}</div></section>\n')

def slides():
    t = X; w = t['which']
    need = table('need', t['need'], t['need']['cols'], [[f'{c} cm'] + [mm(BUY[c][p]) for p in ('top', 'skirt', 'dress')] for c in (140, 150)])
    pg = [w['pages'][0].format(a=PG['lay140'], b=PG['lay150']), w['pages'][1].format(a=PG['laytop']), w['pages'][2].format(a=PG['skirt140'], b=PG['skirt150'])]
    first = ['lay140', 'laytop', 'skirt140']
    which = table('which', w, w['cols'], [[f'<a href="{up}{PDF[i]}" download>{w["names"][i]}</a>', w['pieces'][i], f'{mm(BUY[140][p])} / {mm(BUY[150][p])}', w['also'][i], lk(first[i], pg[i])] for i, p in enumerate(('dress', 'top', 'skirt'))])
    later = slide('later', fill(t['later'], d140=mm(BUY[140]['dress']), d150=mm(BUY[150]['dress']), a140=mm(APART[140]), a150=mm(APART[150]), lk=lk('lay140', t['later']['lk'])))
    tops = layout_svg('top140', t['laytop']['h'])
    return [cover(t['cover']), need, which, later, slide('more', t['more']), slide('prep', t['prep']), slide('fold', t['fold'], fold_svg()), slide('grain', t['grain'], grain_svg()),
            slide('onfold', t['onfold'], onfold_svg()), slide('two', t['two'], two_svg()), slide('god', t['god'], god_svg()),
            slide('lay140', fill(t['lay140'], L=LEN_('dress140')), layout_svg('dress140', t['lay140']['h']), 'wide'),
            slide('lay150', fill(t['lay150'], L=LEN_('dress150')), layout_svg('dress150', t['lay150']['h']), 'wide'),
            slide('laytop', fill(t['laytop'], L=LEN_('top140'), B=mm(BUY[140]['top'])), tops),
            slide('skirt140', fill(t['skirt140'], L=LEN_('skirt140')), layout_svg('skirt140', t['skirt140']['h']), 'wide'),
            slide('skirt150', fill(t['skirt150'], L=LEN_('skirt150')), layout_svg('skirt150', t['skirt150']['h']), 'wide'),
            slide('cut', t['cut']), slide('bias', t['bias'], bias_svg()), slide('foam', t['foam'], foam_svg())]

CSS = '''.top .lang{margin-left:auto}
.art svg{display:block;width:100%;height:auto;max-height:calc(100dvh - 250px - 6*var(--f))}
.lays .lay-wrap{margin-top:.6em;overflow-x:auto}.lays svg.lay{display:block;width:100%;min-width:640px;height:auto}
.lays .txt{margin-top:.6em}
.covart{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.4fr);gap:clamp(12px,2vw,32px);align-items:center;padding:clamp(18px,3.5vw,60px)}
.cover .covart svg{display:block;width:100%;height:auto;max-height:calc(100dvh - 180px);min-height:0}
.lead2{margin-top:.5em}
td a{color:var(--red);font-weight:600}
@media(max-width:820px){.covart{grid-template-columns:minmax(0,1fr);padding:16px}.cover .covart svg.cov{max-height:38vh}}'''
FONT = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400;0,600;0,700;1,400&family=Damion&display=swap">'
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%237c1220'/%3E%3Cpath d='M11 6h10v3h-2v14h2v3H11v-3h2V9h-2z' fill='%23fff4ea'/%3E%3Cpath d='M13 12h6M13 16h6M13 20h6' stroke='%237c1220' stroke-width='1.4'/%3E%3C/svg%3E"
arrow_btn = lambda d: f'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Cutting guide · reads aloud', 'Colette: cutting the fabric', 'How to fold the fabric, where every piece of my Colette pattern goes and how much to buy: for the whole dress, the top or the skirt. The whole dress takes {a} of fabric 140 cm wide.', 'Open the guide', ('Whole dress (PDF)', 'Top (PDF)', 'Skirt (PDF)')),
         'it': ('Guida al taglio · si legge ad alta voce', 'Colette: tagliare la stoffa', 'Come piegare la stoffa, dove mettere ogni pezzo del mio cartamodello Colette e quanta stoffa comprare: per il vestito intero, il top o la gonna. Il vestito intero vuole {a} di stoffa alta 140 cm.', 'Apri la guida', ('Vestito intero (PDF)', 'Top (PDF)', 'Gonna (PDF)')),
         'de': ('Zuschnitt-Anleitung · liest sich vor', 'Colette: den Stoff zuschneiden', 'Wie du den Stoff faltest, wohin jedes Teil meines Colette-Schnitts kommt und wie viel du kaufst: für das ganze Kleid, das Oberteil oder den Rock. Das ganze Kleid braucht {a} von 140 cm breitem Stoff.', 'Anleitung öffnen', ('Ganzes Kleid (PDF)', 'Oberteil (PDF)', 'Rock (PDF)'))}[lang]
    u = f'{up_}dress/cut/{P_[lang]}'
    return (f'<li class="card"><a class="pic dress" href="{u}" tabindex="-1" aria-hidden="true">{layout_svg("dress140", T[1], card=True)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2].format(a=fmt(BUY[140]["dress"], 1, lang) + " m")}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a>' + ''.join(f'<a href="{up_}dress/cut/{f}" download>{t}</a>' for f, t in zip(PDF, T[4])) + '</p></div></li>')

def build():
    t = X; S = slides()
    assert [re.search(r'id="([^"]+)"', s_).group(1) for s_ in S] == IDS
    heads = [re.search(r'<h[12][^>]*>(.*?)</h[12]>', s_).group(1) for s_ in S]
    opts = ''.join(f'<option value="{i}">{n + 1}. {esc(html.unescape(h))}</option>' for n, (i, h) in enumerate(zip(IDS, heads)))
    langs = ''.join(f'<a href="{(up + P[l]) or "./"}" data-h="{(up + P[l]) or "./"}" hreflang="{l}" lang="{l}" aria-label="{N[l]}"{" aria-current=true" if l == L else ""}><span class="l">{N[l]}</span><span class="s">{l.upper()}</span></a>' for l in P)
    TXT = json.dumps({k: UI[k] for k in ('listen', 'pause', 'none', 'fail', 'std')} | {'title': t['title']}, ensure_ascii=False)
    home = '../../' if L == 'en' else f'../../../{P[L]}'
    page = f'''<!DOCTYPE html>
<html lang="{L}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t["title"]}</title>
<meta name="description" content="{esc(t["desc"])}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{esc(t["title"])}"><meta property="og:description" content="{esc(t["desc"])}"><meta property="og:image" content="https://laura-guerinoni.github.io/Sewing/dress/preview.png"><meta property="og:url" content="{URL}{P[L]}"><meta property="og:type" content="website">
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
    d = os.path.join(OUT, 'dress', 'cut', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('cut', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
