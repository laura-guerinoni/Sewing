"""How to cut the Colette dress in my size, written for a beginner: the fabric to buy, the size of every paper piece,
how to fold the fabric, and for each of the three PDFs of my pattern (the whole dress, the top alone, the skirt alone) a
layout with a table saying exactly where each piece goes. The sewing steps are in the Colette study (site.py).
Builds dress/cut/ in one language: GUIDE_LANG=en|it|de python3 cutting.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the piece sizes and the tables of where each piece
goes come from guidekit.py, which every pattern guide uses. Other guides import the helpers below (slide, table, fill,
svg, txt, line, poly, arrow, fold_svg, ds, fmt, CSS, UI...): keep them as they are.

The layouts are in dress/cut_layouts.json: the cut pieces of my Colette pattern laid on fabric folded in two, the shortest
layout a program found. It holds the shapes only. The pattern and my measurements stay private, next to that program.
The Colette dress is a design by Dressmaking Amóre, sold only inside her course; my pattern is my own, in my size."""
import os, sys, re, html, json, math
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = os.environ.get('GUIDE_LANG', 'en')
rd = lambda f: open(os.path.join(H, f), encoding='utf-8').read()
esc = lambda t: html.escape(t, quote=True)
P = {'en': '', 'it': 'it/', 'de': 'de/'}; N = {'en': 'English', 'it': 'Italiano', 'de': 'Deutsch'}; up = '' if L == 'en' else '../'
URL = 'https://laura-guerinoni.github.io/Sewing/dress/cut/'
LT = json.load(open(os.path.join(H, 'dress', 'cut_layouts.json')))
NI, NI2, WR, EDGE, INK, PAP, FOAM, FOAME, RED = '#ddd4ee', '#8b7aa8', '#ece7f4', '#4b4b4b', '#333333', '#fffdf8', '#f7efd6', '#b59a5c', '#7c1220'   # the light style: see guidekit.py
GREY, FOLD_D = '#8d8d8d', '2.4 1.4'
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
        if l == 'f': o.append(line(e, RED, .45, FOLD_D))
    if grain: o.append(arrow(T(pc['grain'][0]), T(pc['grain'][1]), .22, 1.2, GREY))
    if num: o.append(numb(T(pc['c']), pc['k']))
    return ''.join(o)

def numb(c, k):
    "the piece number in a thin red ring"
    z = 7 if k >= 7 else 5.5; k = str(k)
    return (f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{z * .66:.2f}" fill="#fff" fill-opacity=".72" stroke="{RED}" stroke-width="{z * .05:.2f}"/>'
            + txt(c[0], c[1] + .1, k, z * (.72 if len(k) > 1 else .86), RED))
def fabric(x0, y0, w, h, sel=None):
    "folded fabric: the wrong side shows, the selvedges above, the fold below"
    o = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{WR}" stroke="{GREY}" stroke-width=".25"/>', line([(x0, y0 + h), (x0 + w, y0 + h)], RED, .5, FOLD_D),
         txt(x0 + 1, y0 - 3.2, sel or W['sel'], 3.8, GREY, 400, 'start'), txt(x0 + 1, y0 + h + 3.4, W['fold'], 3.8, RED, 600, 'start')]
    return ''.join(o)
def svg(vb, body, label, cls='pic'): return f'<svg class="{cls}" viewBox="{vb}" role="img" aria-label="{esc(label)}" font-family="Figtree,Arial,sans-serif">{body}</svg>'

def layout_svg(key, label, card=False, nums=False):
    "a layout; card: small, in two rows (nums: with the piece numbers, for the cover)"
    lt = LT[key]; Fw = lt['folded']; Ln = lt['length']; T0 = turn(Fw)
    if card:                                                      # small: the fabric cut in two rows, one under the other
        half = math.ceil(Ln / 2 / 10) * 10; rows = []
        for r in range(2):
            dy = r * (Fw + 8); x_from = r * half
            T = lambda q, dy=dy, x_from=x_from: (T0(q)[0] - x_from, T0(q)[1] + dy)
            body = f'<rect x="0" y="{dy}" width="{half}" height="{Fw}" fill="{WR}"/>' + ''.join(piece(pc, T, num=nums, grain=False) for pc in lt['pieces'])
            rows.append(f'<clipPath id="r{key}{r}"><rect x="0" y="{dy}" width="{half}" height="{Fw}"/></clipPath><g clip-path="url(#r{key}{r})">{body}</g>' + line([(0, dy + Fw), (half, dy + Fw)], RED, .6, FOLD_D))
        return svg(f'-2 -2 {half + 4} {2 * Fw + 12}', ''.join(rows), label, 'cardpic')
    m = 4; y0 = 10; T = lambda q: (T0(q)[0] + m, T0(q)[1] + y0)
    body = fabric(m, y0, Ln, Fw, sel=W['sel2']) + ''.join(piece(pc, T) for pc in lt['pieces'])
    body += ''.join(poly([T(q) for q in s_['pts']], NI, NI2, .3) for s_ in lt.get('strips', []))
    # the length, along the fold: what you buy
    yb = y0 + Fw + 9; body += arrow((m, yb), (m + Ln, yb), .25, 1.6, GREY)
    for x in (m, m + Ln): body += line([(x, yb - 2.2), (x, yb + 2.2)], GREY, .25)
    body += txt(m + Ln / 2, yb + 5, f'{fmt(Ln / 100, 2)} {W["m"]} {W["long"]}', 4.4, INK, 600) + txt(m + Ln / 2, yb + 10, W['buy'].format(x=mm(metres(Ln))), 3.8, GREY, 400)
    # the width, from the fold to the selvedges: the fabric folded in half
    xr = m + Ln + 5; body += arrow((xr, y0), (xr, y0 + Fw), .25, 1.6, GREY)
    for y in (y0, y0 + Fw): body += line([(xr - 2.2, y), (xr + 2.2, y)], GREY, .25)
    a, b = W['half']; a = a.format(w=fmt(lt['width'], 0))
    body += txt(xr + 3, y0 + Fw / 2 - 5, f'{fmt(Fw, 0)} cm', 4.4, INK, 600, 'start') + txt(xr + 3, y0 + Fw / 2 + .5, a, 3.6, GREY, 400, 'start') + txt(xr + 3, y0 + Fw / 2 + 5, b, 3.6, GREY, 400, 'start')
    wr = 3 + max(len(f'{fmt(Fw, 0)} cm') * 5, len(a) * 3.8, len(b) * 3.8) * .56          # as before the light style, so the picture keeps its size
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
    o += poly([a, b, c], '#fff', GREY, .25) + poly([a, c, f], NI, EDGE, .35)      # under the corner, and the corner turned back
    o += txt(6 + w - 12, 21, W['right'], 3.8, INK, 600) + txt(6 + 34, 10 + h / 2, W['wrong'], 4.4, INK, 600)
    return svg(f'0 0 {w + 12} {h + 20}', o, f'{W["wrong"]}, {W["right"]}, {W["fold"]}, {W["sel"]}')

def grain_svg():
    "a long piece, and the selvedge measured to both ends of its arrow"
    pc = find(10); T, pw, ph = norm(pc); fw, fh = pw + 16, ph + 26; A = moved(T, 14, 10 + fh - ph - 5)
    o = fabric(6, 10, fw, fh) + piece(pc, A)
    a, b = A(pc['grain'][0]), A(pc['grain'][1])
    for p_ in (a, b): o += arrow((p_[0], 10.3), (p_[0], p_[1] - .5), .25, 1.3, RED)
    o += txt((a[0] + b[0]) / 2, 10 + (a[1] - 10) * .4, W['same'], 4, RED, 600)
    return svg(f'0 0 {fw + 12} {fh + 20}', o, W['same'])

def onfold_svg():
    "piece 3 with its fold edge on the fold, and the whole piece it gives"
    pc = find(3); T, pw, ph = norm(pc); fw, fh = pw + 12, ph + 12; A = moved(T, 12, 10 + fh - ph)
    o = fabric(6, 10, fw, fh) + piece(pc, A)
    x0 = fw + 22; mid = 10 + ph                                          # opened: the piece and its mirror across the fold
    B = moved(T, x0, 10); C = lambda q: (B(q)[0], 2 * mid - B(q)[1])
    for F in (B, C): o += poly(flat([[F(q) for q in e] for e in pc['cut']]), WR, EDGE, .35)
    o += numb(B(pc['c']), 3)
    o += line([(x0 - 2, mid), (x0 + pw + 2, mid)], RED, .45, FOLD_D) + txt(x0 + pw / 2, mid + ph + 5, W['open'], 4, INK, 600)
    o += arrow((fw + 9, 10 + fh / 2), (fw + 17, 10 + fh / 2), .25, 1.3, GREY)
    return svg(f'0 0 {x0 + pw + 6} {max(fh, 2 * ph) + 22}', o, W['open'])

def two_svg():
    "piece 4 on the folded fabric, and the pair one cut gives"
    pc = find(4); T, pw, ph = norm(pc); fw, fh = pw + 12, ph + 14; A = moved(T, 12, 10 + (fh - ph) / 2)
    o = fabric(6, 10, fw, fh) + piece(pc, A)
    x0 = fw + 22; B = moved(T, x0, 10 + (fh - ph) / 2); C = lambda q: (2 * x0 + 2 * pw + 6 - B(q)[0], B(q)[1])
    for F in (B, C): o += poly(flat([[F(q) for q in e] for e in pc['cut']]), WR, EDGE, .35) + numb(F(pc['c']), 4)
    o += arrow((fw + 9, 10 + fh / 2), (fw + 17, 10 + fh / 2), .25, 1.3, GREY) + txt(x0 + pw + 3, 10 + fh + 5, W['cut2'], 4, INK, 600)
    return svg(f'0 0 {x0 + 2 * pw + 12} {fh + 20}', o, W['cut2'])

def god_svg():
    "the first three godets of the whole-dress layout, as they lie there"
    lt = LT['dress140']; Fw = lt['folded']; T0 = turn(Fw); gs = [pc for pc in lt['pieces'] if pc['k'] == 13]
    gs = sorted(gs, key=lambda pc: min(q[1] for q in flat(pc['cut'])))[:3]; x1 = max(q[1] for pc in gs for q in flat(pc['cut'])) + 4
    T = moved(T0, 6, 10); o = fabric(6, 10, x1, Fw)
    for pc in gs:
        o += piece(pc, T); Q = [T(q) for q in flat(pc['cut'])]
        o += txt((min(q[0] for q in Q) + max(q[0] for q in Q)) / 2, T(pc['c'])[1] - 7.6, W['x2'], 5, RED, 600)
    return svg(f'0 0 {x1 + 12} {Fw + 20}', o, W['x2'])

def bias_svg():
    "strips at 45 degrees: the straps 4 cm wide, the top edge 3 cm, named at their top ends"
    fw, fh = 84, 46; o = fabric(6, 10, fw, fh); c = math.sqrt(.5)
    def band(x, w, l, col):
        p0 = (x, 10 + fh - 3); p1 = (p0[0] + l * c, p0[1] - l * c); n = (w * c, w * c)
        return poly([(p0[0] - n[0], p0[1] - n[1]), (p1[0] - n[0], p1[1] - n[1]), p1, p0], col, EDGE, .3), p1
    a, e1 = band(18, 4, 50, PAP); b, _ = band(30, 3, 28, NI); d, e2 = band(36, 3, 28, NI)
    o += a + b + d + txt(e1[0] + 2.5, e1[1], W['straps'], 4, INK, 600, 'start') + txt(e2[0] + 2.5, e2[1], W['edge'], 4, INK, 600, 'start')
    return svg(f'0 0 {fw + 12} {fh + 20}', o, W['bias'])

def foam_svg():
    "the foam drawn half at a time: round the paper, then the paper flipped at its fold"
    o = ''; y = 6; wmax = 0
    for k in ('a', 'b'):
        E = LT['foam'][k]['cut']; Q = flat(E); x0, y0 = min(q[0] for q in Q), min(q[1] for q in Q); h = max(q[1] for q in Q) - y0
        fx = next(e for e, l in zip(E, LT['foam'][k]['lab']) if l == 'f')[0][0]
        A = lambda q: (q[0] - x0 + 8, q[1] - y0 + y); f = A((fx, 0))[0]; B = lambda q: (2 * f - A(q)[0], A(q)[1])
        o += poly([A(q) for q in Q], PAP) + f'<path d="{pth([B(q) for q in Q])}" fill="none" stroke="{GREY}" stroke-width=".3" stroke-dasharray="1.6 1"/>'
        o += txt((min(A(q)[0] for q in Q) + f) / 2, y + h / 2, k, 6, FOAME, 600) + line([(f, y - 2), (f, y + h + 2)], RED, .45, FOLD_D)
        wmax = max(wmax, 2 * f - 8); y += h + 6
    return svg(f'0 0 {wmax + 12} {y + 2}', f'<rect x="2" y="2" width="{wmax + 8}" height="{y - 2}" rx="2" fill="{FOAM}" stroke="{FOAME}" stroke-width=".25"/>' + o, 'a, b')

def dress_svg(nums=False, cls='cov'):
    "the finished dress from the front, in lilac (the map of the dress study); nums: the piece numbers on it"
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
    parts = [(SK7, NI), (SK8, NI), (mi(SK8), NI), (SK9, NI), (mi(SK9), NI)] + [(g, WR) for g in GO] + [(mi(g), WR) for g in GO] + \
            [(P4, NI), (mi(P4), NI), (q('M180 152Q210 138 240 152L232 196L188 196Z'), NI), (q('M150 112Q180 98 210 112Q240 98 270 112Q268 146 240 152Q210 138 180 152Q152 146 150 112Z'), NI),
             (q('M158 78Q210 96 262 78L270 112Q240 98 210 112Q180 98 150 112Z'), NI)]
    o = ''.join(poly([(x / 10, y / 10) for x, y in Q], c, NI2, .12) for Q, c in parts)
    for x in (158, 262): o += line([(x / 10, 7.8), ((x + (6 if x < 210 else -6)) / 10, 1.2)], EDGE, .2)
    if nums:                                                      # where each piece shows, both sides of the dress
        at = [('1', 210, 99), ('2', 210, 128), ('3', 210, 172), ('4', 257, 165), ('7', 210, 330), ('8', 275, 330), ('9', 323, 330),
              ('13', 260, 430), ('13', 329, 418), ('13', 376, 393)]
        o += ''.join(numb2(x / 10, y / 10, k) + (numb2((420 - x) / 10, y / 10, k) if x != 210 else '') for k, x, y in at)
    return svg('1 0 40 47.5', o, 'Colette', cls)
def numb2(x, y, k, r=1.1):
    "a small piece number in a thin red ring"
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r * .92:.2f}" fill="#fff" fill-opacity=".72" stroke="{RED}" stroke-width="{r * .075:.2f}"/>'
            + txt(x, y + .05, k, r * (1.05 if len(k) > 1 else 1.2), RED))

# ---------- the words
LEVEL = 4                                                                   # of 5: the foam cup, the thin bias straps, 10 godets
YT_ID = 'Y-NrHB1gTYY'; YT = f'https://www.youtube.com/shorts/{YT_ID}'       # the maker's short, credited as the Colette study does
COURSE = 'https://dressmakingwithtiana.vipmembervault.com/products/courses/view/1187033'   # the only place her pattern is sold
STUDY = {'en': '../', 'it': '../../it/', 'de': '../../de/'}[L]              # the Colette study, with the sewing steps
IDS = ['start', 'fabric', 'credit', 'which', 'later', 'look', 'pieces', 'pieces2', 'words', 'tools', 'print', 'test', 'prep', 'fold', 'grain',
       'onfold', 'two', 'god', 'lay140', 'lay150', 'laytop', 'top150', 'skirt140', 'skirt150', 'cut', 'mark', 'bias', 'foam', 'inter', 'sew']
PG = {i: n + 1 for n, i in enumerate(IDS)}
mm = lambda v: f'{fmt(v)} {W["m"]}'
lk = lambda i, t: f'<a href="#{i}">{t}</a>'
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Colette: cutting the fabric', desc='Which fabric and how much, how to fold it, and exactly where each piece of my Colette pattern goes, for the whole dress, the top or the skirt. Written for a beginner. It reads itself aloud.',
  cover=dict(h='Cutting the Colette dress', lead='My Colette pattern in my size: which fabric and how much, how to fold it, and exactly where each piece goes. For the whole dress, the top or the skirt.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='New: a foam cup, thin straps cut on the bias, and 10 godets. Slowly, it works.', who='the maker’s video on YouTube'),
  fabric=dict(h='The fabric', lead='One woven fabric for the whole dress, the bias strips too. No lining. Foam goes inside the cup.',
              rows=[('Good', 'A woven fabric that doesn’t stretch and that you can’t see through: linen, cotton, poplin, lawn, silk, faux silk, peach skin or georgette. The maker’s dress is linen.'),
                    ('Weight', 'Light to medium, like a shirt or a summer dress: about 60 to 200 g per square metre. A firm, plain fabric is easiest: the godets are partly on the bias, and they stretch.'),
                    ('Avoid', 'Stretchy fabric like jersey, pile like velvet, shiny fabric, and prints with a top and a bottom. The layouts here turn some pieces upside down.'),
                    ('Test it', 'Hold one layer up to the light, your hand behind it: you shouldn’t see your hand. Pull it gently: it shouldn’t stretch.')],
              buy=('Whole dress', 'Top only', 'Skirt only'),
              extra=[('Foam', '3 mm thick, a piece of 50 × 30 cm for a and b. Only for the top or the whole dress.'), ('Interfacing', 'Iron-on, 3 cm wide: 2 strips of 40 cm for the whole dress, of 22 cm for the top only, of 18 cm for the skirt only.'),
                     ('Zip', 'One invisible zip, 50 cm.'), ('Thread', 'One spool of polyester thread, the colour of the fabric.'), ('Test top', 'Cheap cotton, {t}, for a test top first: see page {p}.')],
              tip='Each amount is the shortest layout on fabric folded in two, plus 10% for washing and for straightening the ends. The whole dress takes only a little more than the skirt: the top fits in the gaps between the godets.'),
  credit=dict(h='Where it comes from', lines=['The Colette dress is a design by Dressmaking Amóre. Her pattern is sold only inside {course}.',
              'The video on the cover is hers, {yt}. It shows the cutting and the finished dress.',
              'This guide and my three PDFs are my own: my pattern in my size, not hers. The drawings and the words are my own too.',
              'The sewing steps are in {study}.'],
              tip='Want the real pattern, in any size from US 2 to US 20? Buy it in her course.', course='her online course', yt='a short on YouTube', study='my study of the Colette dress'),
  which=dict(h='Which PDF are you using?', lead='My pattern comes as three PDFs: the whole dress, the top only or the skirt only. They are full size, with the 1.5 cm seam allowance and the 4 cm hem included. Tap a name to download it.',
             cols=['PDF', 'Pieces', 'Fabric, 140 / 150 cm wide', 'Also cut', 'Where each piece goes'],
             names=('Whole dress', 'Top only', 'Skirt only'), pieces=('1 to 13, foam a and b', '1 to 6, foam a and b', '7 to 13'),
             also=('foam, bias strips, interfacing on 6 and 12', 'foam, bias strips, interfacing on 6', 'interfacing on 12'), pages='pages {a} and {b}',
             tip='Whole dress or top: sew the test top first (page {p}).'),
  later=dict(h='The top now, the skirt later', lines=['Want to sew the top first? Buy all the fabric now: {d140} if it is 140 cm wide, {d150} if it is 150 cm. Another roll can be a slightly different colour.',
             'Print the skirt too. Lay out all the paper pieces as in the {lk}, and cut only the top pieces.', 'Fold the rest of the fabric and keep it. Later, put the skirt pieces back in their places and cut them.',
             'Or cut the top from one end of the fabric. Then you need more: {a140} if it is 140 cm wide, {a150} if it is 150 cm.'], lk='whole-dress layout'),
  look=dict(h='What you are cutting', lines=['A dress with a cup top and thin straps, and a skirt with 10 godets.', 'The cup is pieces 1 and 2, with foam inside. Pieces 3 and 4 make the front of the top.',
            'The front of the skirt is pieces 7, 8 and 9. A godet, piece 13, is set into every skirt seam except the centre back.',
            'The straps are bias strips of the same fabric. The back is not drawn: the next two pages show every piece.']),
  pieces=dict(h='The top: 6 pieces and the foam', names=['Cup top', 'Cup bottom', 'Centre front', 'Side front', 'Side back', 'Centre back', 'Foam top', 'Foam bottom'],
              cut=['1 on the fold', '1 on the fold', '1 on the fold', '2: one cut through both layers', '2: one cut through both layers', '2: one cut through both layers', '1 whole, from foam', '1 whole, from foam'],
              tip='The red dashes mark the edge that goes on the fold: that paper is half the piece. Measure each paper piece once it is taped, across at its widest and along its grain arrow. More than 3 mm off the table? The pages were not printed at 100%.'),
  pieces2=dict(h='The skirt: 7 pieces', names=['Skirt centre front', 'Skirt front panel', 'Skirt side front', 'Skirt side back', 'Skirt back panel', 'Skirt centre back', 'Godet'],
               cut=['1 on the fold', '2: one cut through both layers', '2: one cut through both layers', '2: one cut through both layers', '2: one cut through both layers', '2: one cut through both layers', '10: 5 cuts through both layers'],
               tip='Check these paper pieces too. More than 3 mm off the table? Print them again at 100%.'),
  words=dict(h='Words you will meet', own=[('Cut end', 'The two short edges of the fabric, where it was cut from the roll. The layouts measure from one of them.'),
             ('Dot', 'A small circle on the pattern. Mark it on the fabric: a godet starts there.'), ('Mirror pair', 'Two pieces from one cut through both layers. One is for the right side of the body, one for the left.'),
             ('Bias', 'At 45° to the selvedge. Fabric cut on the bias stretches a little and bends round curves.'), ('Bias strip', 'A long strip cut on the bias. Here it makes the straps and finishes the top edge.'),
             ('Godet', 'A long triangle of fabric set into a skirt seam, so the skirt opens out at the hem.'), ('Panel', 'One of the long pieces that make the skirt, 7 to 12.'),
             ('Foam', 'A thin, soft sheet of foam, 3 mm thick. It gives the cup its shape.')]),
  tools=dict(h='Tools', lines=['A big table or a clean floor, so the whole fabric lies flat.', 'Fabric scissors, paper scissors, and small sharp scissors for the notches.',
             'Pins or weights (tins work), a tape measure and a long ruler. A ruler with a 45° line helps with the bias strips.', 'Tailor’s chalk or an erasable pen, for the dots.',
             'An iron and an ironing board. A printer and tape for the PDF.']),
  print=dict(h='Print and tape the PDF', lines=['Print at 100% or “Actual size”. Switch off “Fit to page”.', 'Find the test square and measure it: it must be exactly 5 cm. If it isn’t, check the settings and print again.',
             'Lay the pages out in order and tape them edge to edge, so every line runs on from one page to the next.', 'Cut the paper pieces out on the solid line. The 1.5 cm seam allowance and the 4 cm hem are already in them.']),
  test=dict(h='Make a test top first', lines=['Whole dress or top: first cut pieces 1 to 6 from cheap cotton, with the top layout on page {p}. No bias strips.', 'Sew it without foam, straps or zip, as the study page {study} explains.',
            'Try it on and pin the back closed. Mark where it is tight or loose.', 'Change the paper pieces there. Only then cut the good fabric.'], link='“Make a test top first”'),
  prep=dict(h='Before you cut', lines=['Wash and dry the fabric the way you will wash the dress. Linen shrinks the first time.', 'Iron it flat, with no creases.',
            'Straighten both cut ends: snip into the selvedge, pull one thread out across the whole width, and cut along the line it leaves.', 'Cut the paper pieces out on the solid line, if you haven’t yet.'],
            tip='The cut ends are the two short edges of the fabric. The layouts measure from one of them.'),
  fold=dict(h='Fold the fabric in two', lines=['Lay the fabric on the table. Fold it in two lengthways: bring one selvedge onto the other.', 'The right side goes inside. You now see the wrong side.',
            'Check that the two selvedges lie exactly on top of each other, all the way along. The fold is on the other side.', 'Smooth the fabric flat with your hands. Don’t pull it.'],
            tip='The selvedge is the finished edge of the fabric, the one that doesn’t fray.'),
  grain=dict(h='The grain arrow', lines=['Every paper piece has a long arrow: the grain arrow.', 'Lay each piece with its arrow parallel to the selvedge.',
             'Measure from the selvedge to one end of the arrow, then to the other end. The two numbers must be the same. Then pin.', 'A piece may lie upside down: the arrow is still parallel. Never lay it at a slant.'],
             tip='Upside down is only fine on a fabric that looks the same both ways. That is why a print with a top and a bottom doesn’t work here.'),
  onfold=dict(h='The pieces on the fold: 1, 2, 3 and 7', lines=['These four pieces have one edge marked FOLD.', 'Lay that edge exactly on the fold of the fabric, all along. Pin.',
              'Cut round the other edges. Never cut along the fold.', 'Open it out: one whole piece, twice the paper.']),
  two=dict(h='The pieces cut in pairs: 4, 5, 6 and 8 to 12', lines=['Lay the paper where the layout shows it, the arrow parallel to the selvedge.', 'Cut once, through both layers. You get two pieces at once.',
           'The two are mirror images: one for the right side of the body, one for the left.', 'Keep the two together until you sew them.']),
  god=dict(h='The godets: 10 of piece 13', lines=['The godet is a long triangle. You need 10.', 'One cut through both layers gives 2 godets: cut 5 times.',
           'Lay them in a row along the fabric, one close to the fold, the next close to the selvedges.', 'All point the same way. The arrow runs down the middle of each godet, parallel to the selvedge.']),
  lay140=dict(h='Whole dress, 140 cm fabric: where each piece goes', lines=['Folded, the fabric is 70 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold straight across. Put the nearest edge of the piece there.',
              '“Top” is the edge that is higher on the body: the waist on 7 to 12, the point on 13, the upper edge on 1 to 6.',
              'Lay the skirt pieces and the godets first, then the top pieces in the gaps. S and E are the bias strips: cut them last.'],
              tip='Only 1, 2, 3 and 7 lie with an edge on the fold. A piece that touches the fold with one corner is cut round as usual.'),
  lay150=dict(h='Whole dress, 150 cm fabric: where each piece goes', lines=['Folded, the fabric is 75 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold straight across. Put the nearest edge of the piece there.',
              '“Top” is the edge that is higher on the body: the waist on 7 to 12, the point on 13, the upper edge on 1 to 6.', 'S and E are the bias strips: cut them last.'],
              tip='Only 1, 2, 3 and 7 lie with an edge on the fold. A piece that touches the fold with one corner is cut round as usual.'),
  laytop=dict(h='Top only, 140 cm fabric: where each piece goes', lines=['For the top PDF: pieces 1 to 6, and the bias strips S and E.', 'Folded, the fabric is 70 cm wide. The pieces take {L} of its length: buy {B}.',
              'Table: measure from the cut end along the selvedge, and from the fold straight across. “Top” is the upper edge of each piece, furthest from the waist.',
              'The same layout works for the test top in cheap cotton, without the strips.']),
  top150=dict(h='Top only, 150 cm fabric: where each piece goes', lines=['Folded, the fabric is 75 cm wide. The pieces lie exactly as on 140 cm fabric and take the same {L}: buy {B}.',
              'Table: measure from the cut end along the selvedge, and from the fold straight across. “Top” is the upper edge of each piece, furthest from the waist.',
              'The extra 5 cm stay free along the selvedges.']),
  skirt140=dict(h='Skirt only, 140 cm fabric: where each piece goes', lines=['For the skirt PDF: pieces 7 to 13. Folded, the fabric is 70 cm wide. The pieces take {L} of its length: buy {B}.',
                'Table: measure from the cut end along the selvedge, and from the fold straight across. Put the nearest edge of the piece there.',
                '“Top” is the waist on 7 to 12, and the point on the godets, 13.', 'No bias strips here: they are in the top layout.'],
                tip='Only 7 lies with an edge on the fold. A piece that touches the fold with one corner is cut round as usual.'),
  skirt150=dict(h='Skirt only, 150 cm fabric: where each piece goes', lines=['For the skirt PDF: pieces 7 to 13. Folded, the fabric is 75 cm wide. The pieces take {L} of its length: buy {B}.',
                'Table: measure from the cut end along the selvedge, and from the fold straight across. Put the nearest edge of the piece there.',
                '“Top” is the waist on 7 to 12, and the point on the godets, 13.', 'No bias strips here: they are in the top layout.'],
                tip='Only 7 lies with an edge on the fold. A piece that touches the fold with one corner is cut round as usual.'),
  cut=dict(h='Pin and cut', lines=['First lay all the paper pieces of your layout. Check each one against the table and its grain arrow.',
           'Pin each paper through both layers, just inside the line. Or hold it down with weights. Don’t lift the fabric.',
           'Cut on the solid line, through both layers, with long strokes of the scissors.', 'Snip every notch 3 mm into the edge. Not deeper.']),
  mark=dict(h='Mark the dots, keep the paper', lines=['Skirt pieces 7 to 12 have dots: the godets start there.', 'Before you take the paper off, push a pin straight down through each dot and both layers.',
            'On the wrong side of each layer, mark where the pin goes through, with chalk or an erasable pen.', 'Leave each paper pinned to its piece until you sew it, so you know which is which.']),
  bias=dict(h='The bias strips (top)', lines=['Bias means at 45° to the selvedge. Cut that way, a strip stretches a little and bends round curves.', 'Cut them after the pieces, where the layout shows S and E.',
            'Straps, S: 4 cm wide and 50 cm long. One cut through both layers gives the 2 straps.', 'Top edge, E: 3 cm wide, 110 cm in all. The two E cuts give 4 strips of 28 cm.'],
            tip='The straps are not a pattern piece: check their length on you, with the test top on.'),
  foam=dict(h='The foam: pieces a and b (top)', lines=['Lay the foam flat on the table. Don’t fold it.', 'Lay paper piece a on it. Draw round it with an erasable pen.',
            'Flip the paper over at its fold line and draw the other half.', 'Do the same with b. Cut on the lines: one whole a, one whole b.'],
            tip='Where a and b meet there is no seam allowance: the edges touch, they don’t overlap.'),
  inter=dict(h='The interfacing strips', lines=['Cut iron-on interfacing into strips 3 cm wide.', 'Whole dress: 2 strips of 40 cm, one for each zip edge. Each one covers 22 cm of piece 6, then 18 cm of piece 12.',
             'Top only: 2 strips of 22 cm, for the two pieces 6. Skirt only: 2 strips of 18 cm, for the two pieces 12.', 'Keep them flat with pieces 6 and 12 until you sew.'],
             tip='The study page {link} shows where they go and how to iron them on.', link='“Iron on the interfacing”'),
  sew=dict(h='Now sew it', lines=['This guide ends here, with every piece cut.', 'The sewing steps are in {study}. It uses the same piece numbers as this guide.',
           'Start with the test top. The study page {mach} helps you get the machine ready.', 'Each step there gives two seam allowances: 1.2 cm for the maker’s pattern, 1.5 cm for mine. Use 1.5 cm.'],
           study='my study of the Colette dress', mach='“Set up the machine”'),
  strip=dict(straps=('S', 'bias, at 45°: straps'), edge=('E', 'bias, at 45°: top edge'))),
 'it': dict(title='Colette: tagliare la stoffa', desc='Quale stoffa e quanta, come piegarla, e dove va esattamente ogni pezzo del mio cartamodello Colette, per il vestito intero, il top o la gonna. Scritta per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Tagliare il vestito Colette', lead='Il mio cartamodello Colette nella mia taglia: quale stoffa e quanta, come piegarla, e dove va esattamente ogni pezzo. Per il vestito intero, il top o la gonna.',
             how='Usa Avanti e Indietro, oppure le frecce della tastiera. Ascolta legge la pagina ad alta voce.', level='Nuovo: una coppa in gommapiuma, spalline sottili tagliate di sbieco e 10 gheroni. Con calma si fa.', who='il video della modellista su YouTube'),
  fabric=dict(h='La stoffa', lead='Una sola stoffa tessuta per tutto il vestito, anche per le strisce di sbieco. Niente fodera. Nella coppa va la gommapiuma.',
              rows=[('Va bene', 'Una stoffa tessuta che non si allunga e non è trasparente: lino, cotone, popeline, batista, seta, finta seta, pesca o georgette. Il vestito della modellista è in lino.'),
                    ('Peso', 'Da leggero a medio, come una camicia o un vestito estivo: da circa 60 a 200 g al metro quadro. Una stoffa compatta e liscia è la più facile: i gheroni sono in parte di sbieco e si allungano.'),
                    ('Evita', 'Le stoffe elastiche come il jersey, quelle con il pelo come il velluto, quelle lucide e le stampe con un sopra e un sotto. Gli schemi qui girano alcuni pezzi sottosopra.'),
                    ('Prova', 'Tieni uno strato contro la luce, con la mano dietro: non devi vedere la mano. Tiralo piano: non deve allungarsi.')],
              buy=('Vestito intero', 'Solo il top', 'Solo la gonna'),
              extra=[('Gommapiuma', 'Spessa 3 mm, un pezzo di 50 × 30 cm per a e b. Solo per il top o il vestito intero.'), ('Teletta', 'Adesiva, larga 3 cm: 2 strisce da 40 cm per il vestito intero, da 22 cm per il solo top, da 18 cm per la sola gonna.'),
                     ('Cerniera', 'Una cerniera invisibile da 50 cm.'), ('Filo', 'Un rocchetto di filo di poliestere del colore della stoffa.'), ('Top di prova', 'Cotone economico, {t}, per fare prima un top di prova: vedi pagina {p}.')],
              tip='Ogni quantità è la disposizione più corta sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi. Il vestito intero vuole poco più della gonna: il top entra negli spazi tra i gheroni.'),
  credit=dict(h='Da dove viene', lines=['Il vestito Colette è un modello di Dressmaking Amóre. Il suo cartamodello si vende solo dentro il {course}.',
              'Il video in copertina è suo, {yt}. Mostra il taglio e il vestito finito.',
              'Questa guida e i miei tre PDF sono miei: il mio cartamodello nella mia taglia, non il suo. Anche i disegni e le parole sono miei.',
              'I passi di cucito sono nel {study}.'],
              tip='Vuoi il cartamodello vero, in una taglia dalla US 2 alla US 20? Compralo nel suo corso.', course='suo corso online', yt='uno short su YouTube', study='mio studio del vestito Colette'),
  which=dict(h='Quale PDF usi?', lead='Il mio cartamodello c’è in tre PDF: il vestito intero, solo il top o solo la gonna. Sono in grandezza reale, con il margine di cucitura di 1,5 cm e l’orlo di 4 cm già compresi. Tocca un nome per scaricarlo.',
             cols=['PDF', 'Pezzi', 'Stoffa, alta 140 / 150 cm', 'Taglia anche', 'Dove va ogni pezzo'],
             names=('Vestito intero', 'Solo il top', 'Solo la gonna'), pieces=('da 1 a 13, gommapiuma a e b', 'da 1 a 6, gommapiuma a e b', 'da 7 a 13'),
             also=('gommapiuma, sbieco, teletta sul 6 e sul 12', 'gommapiuma, sbieco, teletta sul 6', 'teletta sul 12'), pages='pagine {a} e {b}',
             tip='Vestito intero o top: cuci prima il top di prova (pagina {p}).'),
  later=dict(h='Prima il top, la gonna dopo', lines=['Vuoi cucire prima il top? Compra subito tutta la stoffa: {d140} se è alta 140 cm, {d150} se è alta 150. Un altro rotolo può avere un colore un po’ diverso.',
             'Stampa anche la gonna. Stendi tutti i pezzi di carta come nello {lk} e taglia solo quelli del top.', 'Piega il resto della stoffa e mettilo da parte. Più tardi rimetti i pezzi della gonna al loro posto e tagliali.',
             'Oppure taglia il top da un capo della stoffa. Allora te ne serve di più: {a140} se è alta 140 cm, {a150} se è alta 150.'], lk='schema del vestito intero'),
  look=dict(h='Che cosa stai tagliando', lines=['Un vestito con un corpetto a coppa e spalline sottili, e una gonna con 10 gheroni.', 'La coppa sono i pezzi 1 e 2, con la gommapiuma dentro. I pezzi 3 e 4 fanno il davanti del top.',
            'Il davanti della gonna sono i pezzi 7, 8 e 9. Un gherone, il pezzo 13, va in ogni cucitura della gonna, tranne al centro dietro.',
            'Le spalline sono strisce di sbieco della stessa stoffa. Il dietro non è disegnato: le prossime due pagine mostrano ogni pezzo.']),
  pieces=dict(h='Il top: 6 pezzi e la gommapiuma', names=['Coppa sopra', 'Coppa sotto', 'Davanti centro', 'Davanti fianco', 'Dietro fianco', 'Dietro centro', 'Gommapiuma sopra', 'Gommapiuma sotto'],
              cut=['1 sulla piega', '1 sulla piega', '1 sulla piega', '2: un taglio sui due strati', '2: un taglio sui due strati', '2: un taglio sui due strati', '1 intero, in gommapiuma', '1 intero, in gommapiuma'],
              tip='I trattini rossi segnano il bordo che va sulla piega: quella carta è metà del pezzo. Misura ogni pezzo di carta quando è incollato, in larghezza nel punto più largo e lungo la freccia del drittofilo. Più di 3 mm di differenza dalla tabella? Le pagine non sono state stampate al 100%.'),
  pieces2=dict(h='La gonna: 7 pezzi', names=['Gonna, davanti centro', 'Gonna, telo davanti', 'Gonna, fianco davanti', 'Gonna, fianco dietro', 'Gonna, telo dietro', 'Gonna, dietro centro', 'Gherone'],
               cut=['1 sulla piega', '2: un taglio sui due strati', '2: un taglio sui due strati', '2: un taglio sui due strati', '2: un taglio sui due strati', '2: un taglio sui due strati', '10: 5 tagli sui due strati'],
               tip='Controlla anche questi pezzi di carta. Più di 3 mm di differenza dalla tabella? Ristampali al 100%.'),
  words=dict(h='Parole che incontrerai', own=[('Bordo tagliato', 'I due bordi corti della stoffa, dove è stata tagliata dal rotolo. Gli schemi misurano da uno di questi.'),
             ('Pallino', 'Un piccolo cerchio sul cartamodello. Segnalo sulla stoffa: lì comincia un gherone.'), ('Coppia a specchio', 'Due pezzi da un solo taglio sui due strati. Uno va sul lato destro del corpo, l’altro sul sinistro.'),
             ('Sbieco', 'A 45° dalla cimosa. La stoffa tagliata di sbieco si allunga un po’ e segue le curve.'), ('Striscia di sbieco', 'Una striscia lunga tagliata di sbieco. Qui fa le spalline e rifinisce il bordo in alto.'),
             ('Gherone', 'Un triangolo lungo di stoffa inserito in una cucitura della gonna, perché la gonna si apra all’orlo.'), ('Telo', 'Uno dei pezzi lunghi che formano la gonna, da 7 a 12.'),
             ('Gommapiuma', 'Un foglio di spugna sottile e morbida, spesso 3 mm. Dà la forma alla coppa.')]),
  tools=dict(h='Attrezzi', lines=['Un tavolo grande o un pavimento pulito, così tutta la stoffa sta piatta.', 'Forbici da stoffa, forbici da carta, e forbicine appuntite per le tacche.',
             'Spilli o pesi (vanno bene delle scatolette), un metro da sarta e un righello lungo. Un righello con la linea a 45° aiuta per lo sbieco.', 'Gesso da sarta o una penna cancellabile, per i pallini.',
             'Un ferro da stiro e l’asse. Una stampante e del nastro adesivo per il PDF.']),
  print=dict(h='Stampa e incolla il PDF', lines=['Stampa al 100% o “Dimensioni effettive”. Spegni “Adatta alla pagina”.', 'Trova il quadrato di prova e misuralo: deve essere esattamente 5 cm. Se non lo è, controlla le impostazioni e ristampa.',
             'Metti le pagine in ordine e uniscile bordo contro bordo con il nastro, in modo che ogni linea continui da una pagina all’altra.', 'Ritaglia i pezzi di carta sulla linea continua. Il margine di cucitura di 1,5 cm e l’orlo di 4 cm sono già compresi.']),
  test=dict(h='Prima un top di prova', lines=['Vestito intero o top: prima taglia i pezzi da 1 a 6 in cotone economico, con lo schema del top a pagina {p}. Senza strisce di sbieco.', 'Cucilo senza gommapiuma, spalline né cerniera, come spiega la pagina {study} dello studio.',
            'Provalo e chiudi il dietro con gli spilli. Segna dove stringe o è largo.', 'Correggi lì i pezzi di carta. Solo dopo taglia la stoffa buona.'], link='“Prima un corpetto di prova”'),
  prep=dict(h='Prima di tagliare', lines=['Lava e asciuga la stoffa come laverai il vestito. Il lino si restringe la prima volta.', 'Stirala bene, senza pieghe.',
            'Raddrizza i due bordi tagliati: fai un taglietto nella cimosa, sfila un filo per tutta la larghezza e taglia lungo la riga che lascia.', 'Ritaglia i pezzi di carta sulla linea continua, se non l’hai ancora fatto.'],
            tip='I bordi tagliati sono i due bordi corti della stoffa. Gli schemi misurano da uno di questi.'),
  fold=dict(h='Piega la stoffa a metà', lines=['Stendi la stoffa sul tavolo. Piegala a metà per il lungo: porta una cimosa sull’altra.', 'Il dritto va all’interno. Ora vedi il rovescio.',
            'Controlla che le due cimose stiano esattamente una sull’altra, per tutta la lunghezza. La piega è dall’altra parte.', 'Liscia la stoffa con le mani. Non tirarla.'],
            tip='La cimosa è il bordo finito della stoffa, quello che non si sfilaccia.'),
  grain=dict(h='La freccia del drittofilo', lines=['Ogni pezzo di carta ha una freccia lunga: la freccia del drittofilo.', 'Metti ogni pezzo con la freccia parallela alla cimosa.',
             'Misura dalla cimosa a un capo della freccia, poi all’altro capo. Le due misure devono essere uguali. Poi appunta.', 'Un pezzo può stare sottosopra: la freccia resta parallela. Non metterlo mai di sbieco.'],
             tip='Sottosopra va bene solo su una stoffa uguale nei due versi. Per questo qui non va una stampa con un sopra e un sotto.'),
  onfold=dict(h='I pezzi sulla piega: 1, 2, 3 e 7', lines=['Questi quattro pezzi hanno un bordo segnato FOLD.', 'Metti quel bordo esattamente sulla piega della stoffa, per tutta la lunghezza. Appunta.',
              'Taglia lungo gli altri bordi. Non tagliare mai lungo la piega.', 'Quando lo apri hai un pezzo intero, il doppio della carta.']),
  two=dict(h='I pezzi in coppia: 4, 5, 6 e da 8 a 12', lines=['Metti la carta dove la mostra lo schema, con la freccia parallela alla cimosa.', 'Taglia una volta sola, sui due strati. Ottieni due pezzi insieme.',
           'I due pezzi sono uno a specchio dell’altro: uno per il lato destro del corpo, uno per il sinistro.', 'Tienili insieme finché non li cuci.']),
  god=dict(h='I gheroni: 10 del pezzo 13', lines=['Il gherone è un triangolo lungo. Te ne servono 10.', 'Un taglio sui due strati dà 2 gheroni: taglia 5 volte.',
           'Mettili in fila lungo la stoffa, uno vicino alla piega, il successivo vicino alle cimose.', 'Tutti con la punta dalla stessa parte. La freccia corre nel mezzo di ogni gherone, parallela alla cimosa.']),
  lay140=dict(h='Vestito intero, stoffa alta 140 cm: dove va ogni pezzo', lines=['Piegata, la stoffa è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega dritto di traverso. Metti lì il bordo più vicino del pezzo.',
              '“Sopra” è il bordo più in alto sul corpo: la vita sui pezzi da 7 a 12, la punta sul 13, il bordo alto sui pezzi da 1 a 6.',
              'Metti prima i pezzi della gonna e i gheroni, poi i pezzi del top negli spazi. S e B sono le strisce di sbieco: tagliale per ultime.'],
              tip='Solo 1, 2, 3 e 7 hanno un bordo sulla piega. Un pezzo che tocca la piega con un angolo si taglia tutto intorno, come sempre.'),
  lay150=dict(h='Vestito intero, stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata, la stoffa è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega dritto di traverso. Metti lì il bordo più vicino del pezzo.',
              '“Sopra” è il bordo più in alto sul corpo: la vita sui pezzi da 7 a 12, la punta sul 13, il bordo alto sui pezzi da 1 a 6.', 'S e B sono le strisce di sbieco: tagliale per ultime.'],
              tip='Solo 1, 2, 3 e 7 hanno un bordo sulla piega. Un pezzo che tocca la piega con un angolo si taglia tutto intorno, come sempre.'),
  laytop=dict(h='Solo il top, stoffa alta 140 cm: dove va ogni pezzo', lines=['Per il PDF del top: pezzi da 1 a 6, e le strisce di sbieco S e B.', 'Piegata, la stoffa è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega dritto di traverso. “Sopra” è il bordo alto di ogni pezzo, il più lontano dalla vita.',
              'Lo stesso schema va bene per il top di prova in cotone economico, senza le strisce.']),
  top150=dict(h='Solo il top, stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata, la stoffa è larga 75 cm. I pezzi stanno esattamente come sulla stoffa alta 140 cm e occupano gli stessi {L}: compra {B}.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega dritto di traverso. “Sopra” è il bordo alto di ogni pezzo, il più lontano dalla vita.',
              'I 5 cm in più restano liberi lungo le cimose.']),
  skirt140=dict(h='Solo la gonna, stoffa alta 140 cm: dove va ogni pezzo', lines=['Per il PDF della gonna: pezzi da 7 a 13. Piegata, la stoffa è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}.',
                'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega dritto di traverso. Metti lì il bordo più vicino del pezzo.',
                '“Sopra” è la vita sui pezzi da 7 a 12, e la punta sui gheroni, 13.', 'Qui non c’è lo sbieco: è nello schema del top.'],
                tip='Solo il 7 ha un bordo sulla piega. Un pezzo che tocca la piega con un angolo si taglia tutto intorno, come sempre.'),
  skirt150=dict(h='Solo la gonna, stoffa alta 150 cm: dove va ogni pezzo', lines=['Per il PDF della gonna: pezzi da 7 a 13. Piegata, la stoffa è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}.',
                'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega dritto di traverso. Metti lì il bordo più vicino del pezzo.',
                '“Sopra” è la vita sui pezzi da 7 a 12, e la punta sui gheroni, 13.', 'Qui non c’è lo sbieco: è nello schema del top.'],
                tip='Solo il 7 ha un bordo sulla piega. Un pezzo che tocca la piega con un angolo si taglia tutto intorno, come sempre.'),
  cut=dict(h='Appunta e taglia', lines=['Prima stendi tutti i pezzi di carta del tuo schema. Controlla ognuno con la tabella e con la sua freccia del drittofilo.',
           'Appunta ogni carta sui due strati, appena dentro la linea. Oppure tienila giù con dei pesi. Non sollevare la stoffa.',
           'Taglia sulla linea continua, sui due strati, con colpi lunghi delle forbici.', 'Fai un taglietto di 3 mm in ogni tacca. Non più profondo.']),
  mark=dict(h='Segna i pallini, tieni la carta', lines=['I pezzi della gonna da 7 a 12 hanno dei pallini: lì cominciano i gheroni.', 'Prima di togliere la carta, infila uno spillo dritto in ogni pallino, attraverso i due strati.',
            'Sul rovescio di ogni strato segna dove passa lo spillo, con il gesso o una penna cancellabile.', 'Lascia ogni carta appuntata al suo pezzo finché non lo cuci, così sai quale è quale.']),
  bias=dict(h='Le strisce di sbieco (top)', lines=['Sbieco vuol dire a 45° dalla cimosa. Tagliata così, una striscia si allunga un po’ e segue le curve.', 'Tagliale dopo i pezzi, dove lo schema mostra S e B.',
            'Spalline, S: larghe 4 cm e lunghe 50 cm. Un taglio sui due strati dà le 2 spalline.', 'Bordo in alto, B: larghe 3 cm, 110 cm in tutto. I due tagli B danno 4 strisce da 28 cm.'],
            tip='Le spalline non sono un pezzo del cartamodello: controlla la lunghezza su di te, con il top di prova addosso.'),
  foam=dict(h='La gommapiuma: pezzi a e b (top)', lines=['Stendi la gommapiuma piatta sul tavolo. Non piegarla.', 'Appoggia sopra il pezzo di carta a. Disegna il contorno con una penna cancellabile.',
            'Gira la carta sulla sua linea di piega e disegna l’altra metà.', 'Fai lo stesso con b. Taglia sulle linee: una a intera e una b intera.'],
            tip='Dove a e b si toccano non c’è margine di cucitura: i bordi si accostano, non si sovrappongono.'),
  inter=dict(h='Le strisce di teletta', lines=['Taglia la teletta adesiva in strisce larghe 3 cm.', 'Vestito intero: 2 strisce da 40 cm, una per ogni lato della cerniera. Ognuna copre 22 cm del pezzo 6, poi 18 cm del pezzo 12.',
             'Solo il top: 2 strisce da 22 cm, per i due pezzi 6. Solo la gonna: 2 strisce da 18 cm, per i due pezzi 12.', 'Tienile piatte con i pezzi 6 e 12 finché non cuci.'],
             tip='La pagina {link} dello studio mostra dove vanno e come stirarle.', link='“Stira la teletta”'),
  sew=dict(h='Adesso cucilo', lines=['Questa guida finisce qui, con tutti i pezzi tagliati.', 'I passi di cucito sono nel {study}. Usa gli stessi numeri dei pezzi di questa guida.',
           'Comincia dal top di prova. La pagina {mach} dello studio ti aiuta a preparare la macchina.', 'Lì ogni passo dà due margini: 1,2 cm per il cartamodello della modellista, 1,5 cm per il mio. Usa 1,5 cm.'],
           study='mio studio del vestito Colette', mach='“Prepara la macchina”'),
  strip=dict(straps=('S', 'di sbieco, a 45°: spalline'), edge=('B', 'di sbieco, a 45°: bordo in alto'))),
 'de': dict(title='Colette: den Stoff zuschneiden', desc='Welcher Stoff und wie viel, wie du ihn faltest und wohin jedes Teil meines Colette-Schnitts genau kommt, für das ganze Kleid, das Oberteil oder den Rock. Für Anfänger geschrieben. Die Seite liest sich vor.',
  cover=dict(h='Das Kleid Colette zuschneiden', lead='Mein Colette-Schnitt in meiner Größe: welcher Stoff und wie viel, wie du ihn faltest und wohin jedes Teil genau kommt. Für das ganze Kleid, das Oberteil oder den Rock.',
             how='Nimm Weiter und Zurück oder die Pfeiltasten. Anhören liest die Seite vor.', level='Neu: ein Schaumkörbchen, dünne Träger aus Schrägstreifen und 10 Keile. Langsam klappt es.', who='das Video der Designerin auf YouTube'),
  fabric=dict(h='Der Stoff', lead='Ein Webstoff für das ganze Kleid, auch für die Schrägstreifen. Kein Futter. Ins Körbchen kommt Schaumstoff.',
              rows=[('Gut', 'Ein Webstoff, der sich nicht dehnt und nicht durchscheint: Leinen, Baumwolle, Popeline, Batist, Seide, Kunstseide, Pfirsichhaut oder Georgette. Das Kleid der Designerin ist aus Leinen.'),
                    ('Gewicht', 'Leicht bis mittel, wie für eine Bluse oder ein Sommerkleid: etwa 60 bis 200 g pro Quadratmeter. Ein fester, glatter Stoff ist am leichtesten: Die Keile liegen zum Teil schräg und dehnen sich.'),
                    ('Lieber nicht', 'Dehnbare Stoffe wie Jersey, Stoffe mit Flor wie Samt, glänzende Stoffe und Drucke mit oben und unten. Die Zuschnitte hier drehen manche Teile auf den Kopf.'),
                    ('Test', 'Halt eine Lage gegen das Licht, die Hand dahinter: Du sollst die Hand nicht sehen. Zieh sanft daran: Er soll sich nicht dehnen.')],
              buy=('Ganzes Kleid', 'Nur das Oberteil', 'Nur der Rock'),
              extra=[('Schaumstoff', '3 mm dick, ein Stück von 50 × 30 cm für a und b. Nur für das Oberteil oder das ganze Kleid.'), ('Einlage', 'Bügeleinlage, 3 cm breit: 2 Streifen zu 40 cm für das ganze Kleid, zu 22 cm nur für das Oberteil, zu 18 cm nur für den Rock.'),
                     ('Reißverschluss', 'Ein nahtverdeckter Reißverschluss, 50 cm.'), ('Garn', 'Eine Rolle Polyestergarn in der Farbe des Stoffs.'), ('Probeoberteil', 'Billige Baumwolle, {t}, um zuerst ein Probeoberteil zu nähen: siehe Seite {p}.')],
              tip='Jede Menge ist die kürzeste Anordnung auf dem doppelt gelegten Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Das ganze Kleid braucht kaum mehr als der Rock: Das Oberteil passt in die Lücken zwischen den Keilen.'),
  credit=dict(h='Woher es kommt', lines=['Das Kleid Colette ist ein Entwurf von Dressmaking Amóre. Ihr Schnitt ist nur in {course} erhältlich.',
              'Das Video auf dem Titelblatt ist von ihr, {yt}. Es zeigt den Zuschnitt und das fertige Kleid.',
              'Diese Anleitung und meine drei PDFs sind meine eigenen: mein Schnitt in meiner Größe, nicht ihrer. Auch die Zeichnungen und die Worte sind meine.',
              'Die Nähschritte stehen in {study}.'],
              tip='Du willst den echten Schnitt, in einer Größe von US 2 bis US 20? Kauf ihn in ihrem Kurs.', course='ihrem Onlinekurs', yt='ein Short auf YouTube', study='meiner Studie des Kleids Colette'),
  which=dict(h='Welches PDF nimmst du?', lead='Meinen Schnitt gibt es als drei PDFs: das ganze Kleid, nur das Oberteil oder nur den Rock. Sie sind in Originalgröße, mit 1,5 cm Nahtzugabe und 4 cm Saum. Tipp auf einen Namen, um es zu laden.',
             cols=['PDF', 'Teile', 'Stoff, 140 / 150 cm breit', 'Außerdem', 'Wo jedes Teil liegt'],
             names=('Ganzes Kleid', 'Nur das Oberteil', 'Nur der Rock'), pieces=('1 bis 13, Schaum a und b', '1 bis 6, Schaum a und b', '7 bis 13'),
             also=('Schaum, Schrägstreifen, Einlage auf 6 und 12', 'Schaum, Schrägstreifen, Einlage auf 6', 'Einlage auf 12'), pages='Seiten {a} und {b}',
             tip='Ganzes Kleid oder Oberteil: Näh zuerst das Probeoberteil (Seite {p}).'),
  later=dict(h='Erst das Oberteil, der Rock später', lines=['Du willst zuerst das Oberteil nähen? Kauf den ganzen Stoff jetzt: {d140} bei 140 cm Breite, {d150} bei 150 cm. Ein anderer Ballen kann eine etwas andere Farbe haben.',
             'Druck auch den Rock aus. Leg alle Papierteile wie im {lk} und schneide nur die Teile des Oberteils.', 'Falte den Rest des Stoffs und heb ihn auf. Später legst du die Rockteile wieder an ihren Platz und schneidest sie.',
             'Oder schneide das Oberteil an einem Ende des Stoffs. Dann brauchst du mehr: {a140} bei 140 cm Breite, {a150} bei 150 cm.'], lk='Zuschnitt für das ganze Kleid'),
  look=dict(h='Was du zuschneidest', lines=['Ein Kleid mit Körbchen-Oberteil und dünnen Trägern, und ein Rock mit 10 Keilen.', 'Das Körbchen sind die Teile 1 und 2, mit Schaumstoff innen. Die Teile 3 und 4 sind das Vorderteil des Oberteils.',
            'Vorn besteht der Rock aus den Teilen 7, 8 und 9. Ein Keil, Teil 13, sitzt in jeder Rocknaht außer der hinteren Mitte.',
            'Die Träger sind Schrägstreifen aus demselben Stoff. Der Rücken ist nicht gezeichnet: Die nächsten zwei Seiten zeigen jedes Teil.']),
  pieces=dict(h='Das Oberteil: 6 Teile und der Schaum', names=['Körbchen oben', 'Körbchen unten', 'Vordere Mitte', 'Vorderteil Seite', 'Rücken Seite', 'Hintere Mitte', 'Schaum oben', 'Schaum unten'],
              cut=['1 im Bruch', '1 im Bruch', '1 im Bruch', '2: ein Schnitt durch beide Lagen', '2: ein Schnitt durch beide Lagen', '2: ein Schnitt durch beide Lagen', '1 ganz, aus Schaumstoff', '1 ganz, aus Schaumstoff'],
              tip='Die roten Striche zeigen die Kante, die in den Bruch kommt: Dieses Papier ist ein halbes Teil. Miss jedes Papierteil, wenn es geklebt ist, quer an der breitesten Stelle und entlang des Fadenlaufpfeils. Mehr als 3 mm Unterschied zur Tabelle? Dann wurden die Seiten nicht in 100 % gedruckt.'),
  pieces2=dict(h='Der Rock: 7 Teile', names=['Rock, vordere Mitte', 'Rock, Vorderbahn', 'Rock, Seitenbahn vorn', 'Rock, Seitenbahn hinten', 'Rock, Rückenbahn', 'Rock, hintere Mitte', 'Keil'],
               cut=['1 im Bruch', '2: ein Schnitt durch beide Lagen', '2: ein Schnitt durch beide Lagen', '2: ein Schnitt durch beide Lagen', '2: ein Schnitt durch beide Lagen', '2: ein Schnitt durch beide Lagen', '10: 5 Schnitte durch beide Lagen'],
               tip='Prüf auch diese Papierteile. Mehr als 3 mm Unterschied zur Tabelle? Druck sie nochmal in 100 %.'),
  words=dict(h='Wörter, die vorkommen', own=[('Schnittkante', 'Die zwei kurzen Kanten des Stoffs, wo er vom Ballen geschnitten wurde. Die Zuschnitte messen von einer davon.'),
             ('Punkt', 'Ein kleiner Kreis auf dem Schnitt. Übertrag ihn auf den Stoff: Dort beginnt ein Keil.'), ('Spiegelpaar', 'Zwei Teile aus einem Schnitt durch beide Lagen. Eins ist für die rechte Körperseite, eins für die linke.'),
             ('Schräg', 'Im 45°-Winkel zur Webkante. Schräg geschnittener Stoff dehnt sich etwas und legt sich um Rundungen.'), ('Schrägstreifen', 'Ein langer, schräg geschnittener Streifen. Hier wird er zu den Trägern und fasst die obere Kante ein.'),
             ('Keil', 'Ein langes Stoffdreieck in einer Rocknaht, damit der Rock unten weit wird.'), ('Bahn', 'Eins der langen Teile, aus denen der Rock besteht, 7 bis 12.'),
             ('Schaumstoff', 'Eine dünne, weiche Schaumplatte, 3 mm dick. Sie gibt dem Körbchen die Form.')]),
  tools=dict(h='Werkzeug', lines=['Ein großer Tisch oder ein sauberer Boden, damit der ganze Stoff flach liegt.', 'Stoffschere, Papierschere und eine kleine spitze Schere für die Knipser.',
             'Stecknadeln oder Gewichte (Dosen gehen), ein Maßband und ein langes Lineal. Ein Lineal mit 45°-Linie hilft bei den Schrägstreifen.', 'Schneiderkreide oder ein löschbarer Stift, für die Punkte.',
             'Ein Bügeleisen und ein Bügelbrett. Ein Drucker und Klebeband für das PDF.']),
  print=dict(h='PDF drucken und kleben', lines=['Druck in 100 % oder „Tatsächliche Größe“. Schalte „An Seite anpassen“ aus.', 'Such das Testquadrat und miss es: Es muss genau 5 cm groß sein. Wenn nicht, prüf die Einstellungen und druck nochmal.',
             'Leg die Seiten der Reihe nach aus und kleb sie Kante an Kante, so dass jede Linie von einer Seite zur nächsten weiterläuft.', 'Schneide die Papierteile an der durchgezogenen Linie aus. Die 1,5 cm Nahtzugabe und die 4 cm Saum sind schon drin.']),
  test=dict(h='Erst ein Probeoberteil', lines=['Ganzes Kleid oder Oberteil: Schneide zuerst die Teile 1 bis 6 aus billiger Baumwolle, mit dem Zuschnitt für das Oberteil auf Seite {p}. Ohne Schrägstreifen.', 'Näh es ohne Schaum, Träger und Reißverschluss, wie die Seite {study} der Studie erklärt.',
            'Probier es an und steck den Rücken zu. Markier, wo es eng oder weit ist.', 'Änder dort die Papierteile. Erst dann schneidest du den guten Stoff.'], link='„Erst ein Probeoberteil“'),
  prep=dict(h='Bevor du schneidest', lines=['Wasch und trockne den Stoff so, wie du das Kleid waschen wirst. Leinen läuft beim ersten Mal ein.', 'Bügle ihn glatt, ohne Falten.',
            'Schneide beide Enden gerade: Knips in die Webkante, zieh einen Faden über die ganze Breite heraus und schneide an der Linie entlang, die er hinterlässt.', 'Schneide die Papierteile an der durchgezogenen Linie aus, wenn du es noch nicht getan hast.'],
            tip='Die Schnittkanten sind die zwei kurzen Kanten des Stoffs. Die Zuschnitte messen von einer davon.'),
  fold=dict(h='Falte den Stoff zur Hälfte', lines=['Leg den Stoff auf den Tisch. Falte ihn längs zur Hälfte: Leg eine Webkante auf die andere.', 'Die rechte Seite kommt nach innen. Jetzt siehst du die linke Seite.',
            'Prüf, dass die beiden Webkanten auf der ganzen Länge genau aufeinanderliegen. Der Bruch ist auf der anderen Seite.', 'Streich den Stoff mit den Händen glatt. Zieh nicht daran.'],
            tip='Die Webkante ist der feste Rand des Stoffs, der nicht ausfranst.'),
  grain=dict(h='Der Fadenlaufpfeil', lines=['Jedes Papierteil hat einen langen Pfeil: den Fadenlaufpfeil.', 'Leg jedes Teil mit dem Pfeil parallel zur Webkante.',
             'Miss von der Webkante zu einem Ende des Pfeils, dann zum anderen. Beide Zahlen müssen gleich sein. Dann feststecken.', 'Ein Teil darf auf dem Kopf liegen: Der Pfeil bleibt parallel. Leg es nie schräg.'],
             tip='Auf dem Kopf geht nur bei Stoff, der in beide Richtungen gleich aussieht. Darum passt hier kein Druck mit oben und unten.'),
  onfold=dict(h='Die Teile im Bruch: 1, 2, 3 und 7', lines=['Diese vier Teile haben eine Kante mit FOLD.', 'Leg diese Kante genau an den Bruch des Stoffs, auf der ganzen Länge. Feststecken.',
              'Schneide an den anderen Kanten. Schneide nie am Bruch entlang.', 'Klapp es auf: ein ganzes Teil, doppelt so groß wie das Papier.']),
  two=dict(h='Die Teile im Paar: 4, 5, 6 und 8 bis 12', lines=['Leg das Papier dorthin, wo der Zuschnitt es zeigt, den Pfeil parallel zur Webkante.', 'Schneide einmal durch beide Lagen. Du bekommst zwei Teile auf einmal.',
           'Die zwei sind Spiegelbilder: eins für die rechte Körperseite, eins für die linke.', 'Lass die zwei zusammen, bis du sie nähst.']),
  god=dict(h='Die Keile: 10 von Teil 13', lines=['Der Keil ist ein langes Dreieck. Du brauchst 10.', 'Ein Schnitt durch beide Lagen gibt 2 Keile: Schneide 5-mal.',
           'Leg sie in einer Reihe entlang des Stoffs, einen nah am Bruch, den nächsten nah an den Webkanten.', 'Alle zeigen in dieselbe Richtung. Der Pfeil läuft durch die Mitte jedes Keils, parallel zur Webkante.']),
  lay140=dict(h='Ganzes Kleid, 140 cm breiter Stoff: wo jedes Teil liegt', lines=['Doppelt gelegt ist der Stoff 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch gerade quer. Leg die nächste Kante des Teils dorthin.',
              '„Oben“ ist die Kante, die am Körper höher liegt: die Taille bei 7 bis 12, die Spitze bei 13, die obere Kante bei 1 bis 6.',
              'Leg zuerst die Rockteile und die Keile, dann die Teile des Oberteils in die Lücken. T und K sind die Schrägstreifen: Schneide sie zuletzt.'],
              tip='Nur 1, 2, 3 und 7 liegen mit einer Kante im Bruch. Ein Teil, das den Bruch nur mit einer Ecke berührt, schneidest du wie immer rundherum aus.'),
  lay150=dict(h='Ganzes Kleid, 150 cm breiter Stoff: wo jedes Teil liegt', lines=['Doppelt gelegt ist der Stoff 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch gerade quer. Leg die nächste Kante des Teils dorthin.',
              '„Oben“ ist die Kante, die am Körper höher liegt: die Taille bei 7 bis 12, die Spitze bei 13, die obere Kante bei 1 bis 6.', 'T und K sind die Schrägstreifen: Schneide sie zuletzt.'],
              tip='Nur 1, 2, 3 und 7 liegen mit einer Kante im Bruch. Ein Teil, das den Bruch nur mit einer Ecke berührt, schneidest du wie immer rundherum aus.'),
  laytop=dict(h='Nur das Oberteil, 140 cm breiter Stoff: wo jedes Teil liegt', lines=['Für das PDF des Oberteils: Teile 1 bis 6, und die Schrägstreifen T und K.', 'Doppelt gelegt ist der Stoff 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch gerade quer. „Oben“ ist die obere Kante jedes Teils, am weitesten von der Taille.',
              'Derselbe Zuschnitt passt für das Probeoberteil aus billiger Baumwolle, ohne die Streifen.']),
  top150=dict(h='Nur das Oberteil, 150 cm breiter Stoff: wo jedes Teil liegt', lines=['Doppelt gelegt ist der Stoff 75 cm breit. Die Teile liegen genau wie bei 140 cm Breite und brauchen dieselben {L}: kauf {B}.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch gerade quer. „Oben“ ist die obere Kante jedes Teils, am weitesten von der Taille.',
              'Die 5 cm mehr bleiben an den Webkanten frei.']),
  skirt140=dict(h='Nur der Rock, 140 cm breiter Stoff: wo jedes Teil liegt', lines=['Für das PDF des Rocks: Teile 7 bis 13. Doppelt gelegt ist der Stoff 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.',
                'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch gerade quer. Leg die nächste Kante des Teils dorthin.',
                '„Oben“ ist die Taille bei 7 bis 12, und die Spitze bei den Keilen, 13.', 'Hier gibt es keine Schrägstreifen: Sie sind im Zuschnitt des Oberteils.'],
                tip='Nur 7 liegt mit einer Kante im Bruch. Ein Teil, das den Bruch nur mit einer Ecke berührt, schneidest du wie immer rundherum aus.'),
  skirt150=dict(h='Nur der Rock, 150 cm breiter Stoff: wo jedes Teil liegt', lines=['Für das PDF des Rocks: Teile 7 bis 13. Doppelt gelegt ist der Stoff 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.',
                'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch gerade quer. Leg die nächste Kante des Teils dorthin.',
                '„Oben“ ist die Taille bei 7 bis 12, und die Spitze bei den Keilen, 13.', 'Hier gibt es keine Schrägstreifen: Sie sind im Zuschnitt des Oberteils.'],
                tip='Nur 7 liegt mit einer Kante im Bruch. Ein Teil, das den Bruch nur mit einer Ecke berührt, schneidest du wie immer rundherum aus.'),
  cut=dict(h='Feststecken und schneiden', lines=['Leg zuerst alle Papierteile deines Zuschnitts aus. Prüf jedes mit der Tabelle und seinem Fadenlaufpfeil.',
           'Steck jedes Papier durch beide Lagen fest, knapp innerhalb der Linie. Oder beschwer es mit Gewichten. Heb den Stoff nicht an.',
           'Schneide auf der durchgezogenen Linie durch beide Lagen, mit langen Scherenschnitten.', 'Schneide jeden Knipser 3 mm ein. Nicht tiefer.']),
  mark=dict(h='Punkte markieren, Papier dranlassen', lines=['Die Rockteile 7 bis 12 haben Punkte: Dort beginnen die Keile.', 'Bevor du das Papier abnimmst, stich eine Nadel gerade durch jeden Punkt und beide Lagen.',
            'Markier auf der linken Seite jeder Lage, wo die Nadel durchgeht, mit Kreide oder einem löschbaren Stift.', 'Lass jedes Papier an seinem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist.']),
  bias=dict(h='Die Schrägstreifen (Oberteil)', lines=['Schräg heißt im 45°-Winkel zur Webkante. So geschnitten dehnt sich ein Streifen etwas und legt sich um Rundungen.', 'Schneide sie nach den Teilen, dort, wo der Zuschnitt T und K zeigt.',
            'Träger, T: 4 cm breit und 50 cm lang. Ein Schnitt durch beide Lagen gibt die 2 Träger.', 'Obere Kante, K: 3 cm breit, insgesamt 110 cm. Die zwei K-Schnitte geben 4 Streifen zu 28 cm.'],
            tip='Die Träger sind kein Schnittteil: Prüf ihre Länge an dir, mit dem Probeoberteil an.'),
  foam=dict(h='Der Schaumstoff: Teile a und b (Oberteil)', lines=['Leg den Schaumstoff flach auf den Tisch. Falte ihn nicht.', 'Leg das Papierteil a darauf. Zeichne mit einem löschbaren Stift drumherum.',
            'Dreh das Papier an seiner Bruchlinie um und zeichne die andere Hälfte.', 'Genauso mit b. Schneide auf den Linien: ein ganzes a, ein ganzes b.'],
            tip='Wo a und b sich treffen, gibt es keine Nahtzugabe: Die Kanten stoßen aneinander, ohne Überlappung.'),
  inter=dict(h='Die Einlagestreifen', lines=['Schneide Bügeleinlage in Streifen von 3 cm Breite.', 'Ganzes Kleid: 2 Streifen zu 40 cm, je einer für jede Reißverschlusskante. Jeder deckt 22 cm von Teil 6 und dann 18 cm von Teil 12.',
             'Nur das Oberteil: 2 Streifen zu 22 cm, für die zwei Teile 6. Nur der Rock: 2 Streifen zu 18 cm, für die zwei Teile 12.', 'Leg sie flach zu den Teilen 6 und 12, bis du nähst.'],
             tip='Die Seite {link} der Studie zeigt, wohin sie kommen und wie du sie aufbügelst.', link='„Bügle das Vlies auf“'),
  sew=dict(h='Jetzt nähen', lines=['Diese Anleitung endet hier, mit allen Teilen zugeschnitten.', 'Die Nähschritte stehen in {study}. Sie hat dieselben Teilenummern wie diese Anleitung.',
           'Fang mit dem Probeoberteil an. Die Seite {mach} der Studie hilft dir, die Maschine vorzubereiten.', 'Jeder Schritt dort nennt zwei Nahtzugaben: 1,2 cm für den Schnitt der Designerin, 1,5 cm für meinen. Nimm 1,5 cm.'],
           study='meiner Studie des Kleids Colette', mach='„Stell die Maschine ein“'),
  strip=dict(straps=('T', 'schräg, 45°: Träger'), edge=('K', 'schräg, 45°: obere Kante')))}[L]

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
def fl(t, **k):
    "the slide's words with the numbers and links put in, its tip too"
    return dict(fill(t, **k), **({'tip': t['tip'].format(**k)} if t.get('tip') else {}))

# ---------- the new format (guidekit): which way up, the layouts with their tables, the piece sizes
G = None                                   # guidekit: build() imports it, because guidekit imports this file too

def edges_y(pc, keys):
    "how far along the fabric the edges with these labels lie, on average"
    P = [q for e, l in zip(pc['cut'], pc['lab']) if l in keys for q in e]; return sum(q[1] for q in P) / len(P)

def away(pc):
    """does the piece's top point away from the cut end? The top is the edge that is higher on the body: the waist ('w') on the
    skirt panels 7 to 12, the point of the godet 13 (its hem, 'h', is the bottom), and on the top pieces the upper edge: their
    waist ('w') is their bottom, and the cup seam ('j') is the bottom of piece 1 and the top of piece 2"""
    k = pc['k']; Q = flat(pc['cut']); mid = (min(q[1] for q in Q) + max(q[1] for q in Q)) / 2
    if 7 <= k <= 12: return edges_y(pc, 'w') > mid
    if k == 2: return edges_y(pc, 'j') > mid
    return edges_y(pc, 'h' if k == 13 else 'j' if k == 1 else 'w') < mid

def prep(key):
    "a layout made ready for guidekit: each piece as one outline, whether it lies on the fold, which way up"
    lt = LT[key]; pcs = []
    for pc in lt['pieces']:
        Q = flat(pc['cut']); pcs.append(dict(k=pc['k'], cut=Q, c=pc['c'], grain=pc['grain'], fold='f' in pc['lab'] and min(q[0] for q in Q) < .3, flip=away(pc)))
    return G.prepare(dict(lt, pieces=pcs))

def strips(key):
    "the bias strips of a layout: (letter, what, outline, across from the fold, along from the cut end, width, length)"
    out = []
    for s_ in LT[key].get('strips', []):
        P = s_['pts']; let, what = X['strip'][s_['kind']]
        out.append((let, what, P, min(q[0] for q in P), min(q[1] for q in P), round(math.dist(P[1], P[2])), round(math.dist(P[0], P[1]))))
    return sorted(out, key=lambda s_: (s_[4], s_[3]))

def lay_pic(key, label):
    "the layout as guidekit draws it, with the bias strips added in lilac, each with its letter"
    lt = prep(key); Fw = lt['folded']
    words = dict(fold=W['fold'], long=W['long'], buy=W['buy'].format(x=mm(metres(lt['length']))), half=(W['half'][0].format(w=fmt(lt['width'], 0)), W['half'][1]))
    T = lambda q: (q[1] + 6, Fw - q[0] + 20)                                     # the layout to the picture, as in guidekit's lay_svg
    taken = [(T(p_['c']), 3.6 if Fw > 50 else 3.0) for p_ in lt['pieces']]; o = ''; r = 2.6
    for let, _, P, *_ in strips(key):
        a, b = T(((P[0][0] + P[3][0]) / 2, (P[0][1] + P[3][1]) / 2)), T(((P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2))   # the two ends of the strip
        at = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in (.5, .3, .7, .18, .82)]
        c = max(at, key=lambda q: min([math.dist(q, c_) - r_ - r for c_, r_ in taken] + [99]))
        taken.append((c, r)); o += poly([T(q) for q in P], NI, EDGE, .3) + G.badge(c[0], c[1], let, r)
    return lt, G.lay_svg(lt, label, words).replace('</svg>', o + '</svg>')

def where(sid, key, t, **k):
    "a layout and the table of where each piece goes, with the bias strips last"
    lt, pic = lay_pic(key, t['h']); s_ = G.where_slide(sid, dict(fl(t, **k), _lt=lt), pic); cols = G.K['cols']; rows = ''
    for let, what, P, x0, y0, w, l in strips(key):
        r = (let, what, G.cm(y0), G.K['touch'] if x0 < .3 else G.cm(x0), f'{fmt(w, 1)} × {G.cm(l)}')
        rows += (f'<tr{ds(f"{r[0]}: {r[1]}. {cols[2]}: {r[2]}. {cols[3]}: {r[3]}. {r[4]}.")}><td><span class="pn">{r[0]}</span></td>' +
                 ''.join(f'<td data-l="{cols[i]}">{v}</td>' for i, v in enumerate(r[1:], 1)) + '</tr>')
    assert s_.count('</tbody></table>') == 1
    return s_.replace('</tbody></table>', rows + '</tbody></table>')

def paper(k):
    "a paper piece standing up, its top up and its fold edge on the left: (edges, labels, grain arrow), in cm from its corner"
    if k in ('a', 'b'):                                                           # the foam: its fold on the right in the layouts file
        F = LT['foam'][k]; fx = max(q[0] for e in F['cut'] for q in e); T = lambda q: (fx - q[0], q[1]); E, lab, gr = F['cut'], F['lab'], None
    else:
        pc = find(int(k)); turned = away(pc); T = lambda q: (q[0], -q[1] if turned else q[1]); E, lab, gr = pc['cut'], pc['lab'], pc['grain']
    E = [[T(q) for q in e] for e in E]; Q = flat(E); x0, y0 = min(q[0] for q in Q), min(q[1] for q in Q); S = lambda q: (q[0] - x0, q[1] - y0)
    return [[S(q) for q in e] for e in E], lab, [S(T(q)) for q in gr] if gr else None

def size(k):
    "a paper piece: (across, long)"
    return G.size(flat(LT['foam'][k]['cut'] if k in ('a', 'b') else find(int(k))['cut']))

def inside(Q, p):
    "is the point inside the outline?"
    n = False
    for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0): n = not n
    return n

def pieces_svg(rows, label, r=3):
    "the paper pieces in rows, each with its number, its grain arrow and its fold edge dashed in red"
    o = []; y = 2; wmax = 0; R = []
    for row in rows:
        ps = [(k,) + tuple(paper(k)) for k in row]; ws = [max(q[0] for e in E for q in e) for _, E, _, _ in ps]; h = max(q[1] for _, E, _, _ in ps for e in E for q in e)
        R.append((ps, ws, y)); wmax = max(wmax, sum(ws) + 5 * (len(ws) - 1)); y += h + 6
    for ps, ws, y0 in R:
        x = 2 + (wmax - sum(ws) - 5 * (len(ws) - 1)) / 2
        for (k, E, lab, gr), w in zip(ps, ws):
            M = lambda q, x=x: (q[0] + x, q[1] + y0); foam = k in ('a', 'b'); Q = [M(q) for q in flat(E)]
            o.append(poly(Q, FOAM if foam else G.PAP, FOAME if foam else G.EDGE, .35))
            o += [line([M(q) for q in e], G.RED, .45, FOLD_D) for e, l in zip(E, lab) if l == 'f']
            if gr: o.append(arrow(M(gr[0]), M(gr[1]), .22, 1.2, GREY))
            c = G.centroid(Q)
            if gr and math.dist(*gr) < 5 * r:                                     # a short arrow: the number beside it, inside the piece
                ax = M(gr[0])[0]
                for cx in (ax + r + .9, ax - r - .9):
                    if all(inside(Q, (cx + dx, c[1] + dy)) for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r))): c = (cx, c[1]); break
            o.append(G.badge(c[0], c[1], k, r))
            x += w + 5
    return svg(f'0 0 {wmax + 4:.1f} {y - 4:.1f}', ''.join(o), label)

def onfold_all_svg():
    "pieces 3, 1, 2 and 7 with their fold edge on the fold, and below each one the whole piece it gives, opened out"
    P_ = [(k, find(k)) + norm(find(k)) for k in (3, 1, 2, 7)]; hm = max(p_[4] for p_ in P_)
    fw = sum(p_[3] for p_ in P_) + 4 * (len(P_) - 1) + 6; fh = hm + 5; y0 = 10; mid = y0 + fh + 15 + hm
    o = fabric(6, y0, fw, fh); x = 9
    for k, pc, T, pw, ph in P_:
        o += piece(pc, moved(T, x, y0 + fh - ph))
        B = moved(T, x, mid - ph); C = lambda q, B=B: (B(q)[0], 2 * mid - B(q)[1])
        for F in (B, C): o += poly(flat([[F(q) for q in e] for e in pc['cut']]), WR, EDGE, .35)
        o += line([(x - 1.5, mid), (x + pw + 1.5, mid)], RED, .45, FOLD_D) + numb(B(pc['c']), k); x += pw + 4
    o += arrow((6 + fw / 2, y0 + fh + 3), (6 + fw / 2, y0 + fh + 12), .25, 1.3, GREY) + txt(6 + fw / 2, mid + hm + 6, W['open'], 4, INK, 600)
    return svg(f'0 0 {fw + 12:.1f} {mid + hm + 10:.1f}', o, W['open'])

def pairs_svg():
    "every piece cut in pairs, standing up, with its mirror image beside it: what one cut through both layers gives"
    o = ''; y = 4; R = []; wmax = 0
    for row in (('4', '5', '6'), ('8', '9', '10', '11', '12')):
        ps = [(k,) + tuple(paper(k)) for k in row]; ws = [max(q[0] for e in E for q in e) for _, E, _, _ in ps]
        h = max(q[1] for _, E, _, _ in ps for e in E for q in e); rw = sum(2 * w + 2 for w in ws) + 7 * (len(ws) - 1)
        R.append((ps, ws, y, rw)); wmax = max(wmax, rw); y += h + 7
    for ps, ws, y0, rw in R:
        x = 4 + (wmax - rw) / 2
        for (k, E, lab, gr), w in zip(ps, ws):
            for F in (lambda q, x=x: (q[0] + x, q[1] + y0), lambda q, x=x, w=w: (x + 2 * w + 2 - q[0], q[1] + y0)):   # the piece, and its mirror image
                Q = [F(q) for q in flat(E)]; o += poly(Q, WR, EDGE, .35) + arrow(F(gr[0]), F(gr[1]), .22, 1.2, GREY) + numb(G.centroid(Q), int(k))
            x += 2 * w + 2 + 7
    o += txt(4 + wmax / 2, y + 1, W['cut2'], 4.5, INK, 600)
    return svg(f'0 0 {wmax + 8:.1f} {y + 5:.1f}', o, W['cut2'])

def fab_slide(sid, t, rows, buy, extra):
    "guidekit's fabric slide, with one row of amounts for each PDF: buy = [(name, m 140 cm, m 150 cm)]"
    K = G.K; c = K['fab_cols']
    dl = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in rows)
    tb = ('<table class="amt"><thead><tr>' + ''.join(f'<th>{x}</th>' for x in c) + '</tr></thead><tbody>' +
          ''.join(f'<tr{ds(f"{n}: {mm(a)}, {mm(b)}.")}><td>{n}</td><td data-l="{c[1]}">{mm(a)}</td><td data-l="{c[2]}">{mm(b)}</td></tr>' for n, a, b in buy) + '</tbody></table>')
    also = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in extra)
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return (f'<section id="{sid}" class="wide fab"><h2{ds(t["h"])}>{t["h"]}</h2><p class="lead2"{ds(t["lead"])}>{t["lead"]}</p>'
            f'<div class="kvs">{dl}</div><div class="tab">{tb}</div><div class="kvs">{also}</div>{tip}</section>\n')

def cover(t):
    "the cover: my drawing of the dress, every piece numbered, beside the maker's own short, and the level"
    drawing = dress_svg(True, 'cov')
    return G.cover(t, drawing, G.embed('short', YT_ID, t['h']), a_(YT, t['who']), LEVEL, t['level'])

def slides():
    t = X; w = t['which']; f = t['fabric']; cr = t['credit']; ps, ps2 = t['pieces'], t['pieces2']
    fab = fab_slide('fabric', f, f['rows'], [(n, BUY[140][p], BUY[150][p]) for n, p in zip(f['buy'], ('dress', 'top', 'skirt'))],
                    [(a, b.format(t=mm(BUY[140]['top']), p=PG['laytop'])) for a, b in f['extra']])
    credit = slide('credit', fl(cr, course=a_(COURSE, cr['course']), yt=a_(YT, cr['yt']), study=f'<a href="{STUDY}">{cr["study"]}</a>'))
    pg = [w['pages'].format(a=PG[a], b=PG[b]) for a, b in (('lay140', 'lay150'), ('laytop', 'top150'), ('skirt140', 'skirt150'))]
    first = ['lay140', 'laytop', 'skirt140']
    which = table('which', dict(w, tip=w['tip'].format(p=PG['test'])), w['cols'], [[f'<a href="{up}{PDF[i]}" download>{w["names"][i]}</a>', w['pieces'][i], f'{mm(BUY[140][p])} / {mm(BUY[150][p])}', w['also'][i], lk(first[i], pg[i])]
                                                                             for i, p in enumerate(('dress', 'top', 'skirt'))])
    later = slide('later', fill(t['later'], d140=mm(BUY[140]['dress']), d150=mm(BUY[150]['dress']), a140=mm(APART[140]), a150=mm(APART[150]), lk=lk('lay140', t['later']['lk'])))
    tops, skirts = ('1', '2', '3', '4', '5', '6', 'a', 'b'), ('7', '8', '9', '10', '11', '12', '13')
    prow = [(k, n, c, size(k)) for k, n, c in zip(tops, ps['names'], ps['cut'])]; prow2 = [(k, n, c, size(k)) for k, n, c in zip(skirts, ps2['names'], ps2['cut'])]
    Wd = G.WORDS; own = t['words']['own']
    words = [Wd[0], Wd[1], Wd[3], own[0], Wd[4], Wd[5], Wd[6], Wd[7]] + own[1:] + [Wd[8]]   # guidekit's words, without the sewing ones, and this dress's own
    st = lambda i, x: f'<a href="{STUDY}#{i}">{x}</a>'
    return [cover(t['cover']), fab, credit, which, later,
            slide('look', t['look'], dress_svg(True, 'pic')),
            G.pieces_slide('pieces', ps, prow, pieces_svg([['4', '5', '6', '3'], ['1', '2', 'a', 'b']], ps['h'], 2.4)),
            G.pieces_slide('pieces2', ps2, prow2, pieces_svg([['7', '8', '9', '10', '11', '12'], ['13']], ps2['h'], 3.2)),
            G.words_slide('words', dict(t['words'], words=words)), slide('tools', t['tools']), slide('print', t['print']),
            slide('test', fl(t['test'], p=PG['laytop'], study=st('test', t['test']['link']))),
            slide('prep', t['prep']), slide('fold', t['fold'], fold_svg()), slide('grain', t['grain'], grain_svg()),
            slide('onfold', t['onfold'], onfold_all_svg()), slide('two', t['two'], pairs_svg()), slide('god', t['god'], god_svg()),
            where('lay140', 'dress140', t['lay140'], L=LEN_('dress140'), B=mm(BUY[140]['dress'])),
            where('lay150', 'dress150', t['lay150'], L=LEN_('dress150'), B=mm(BUY[150]['dress'])),
            where('laytop', 'top140', t['laytop'], L=LEN_('top140'), B=mm(BUY[140]['top'])),
            where('top150', 'top150', t['top150'], L=LEN_('top150'), B=mm(BUY[150]['top'])),
            where('skirt140', 'skirt140', t['skirt140'], L=LEN_('skirt140'), B=mm(BUY[140]['skirt'])),
            where('skirt150', 'skirt150', t['skirt150'], L=LEN_('skirt150'), B=mm(BUY[150]['skirt'])),
            slide('cut', t['cut']), slide('mark', t['mark']), slide('bias', t['bias'], bias_svg()), slide('foam', t['foam'], foam_svg()),
            slide('inter', fl(t['inter'], link=st('iface', t['inter']['link']))),
            slide('sew', fl(t['sew'], study=f'<a href="{STUDY}">{t["sew"]["study"]}</a>', mach=st('mach', t['sew']['mach'])))]

CSS = '''.top .lang{margin-left:auto}
.art svg{display:block;width:100%;height:auto;max-height:calc(100dvh - 250px - 6*var(--f))}
.lays .lay-wrap{margin-top:.6em;overflow-x:auto}.lays svg.lay{display:block;width:100%;min-width:640px;height:auto}
.lays .txt{margin-top:.6em}
.covart{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.4fr);gap:clamp(12px,2vw,32px);align-items:center;padding:clamp(18px,3.5vw,60px)}
.cover .covart svg{display:block;width:100%;height:auto;max-height:calc(100dvh - 180px);min-height:0}
.lead2{margin-top:.5em}
td a{color:var(--red);font-weight:600}
@media(max-width:820px){.covart{grid-template-columns:minmax(0,1fr);padding:16px}.cover .covart svg.cov{max-height:38vh}}'''
CUT_CSS = '''
.txt a,.tip a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.cover2 .real.short{width:min(100%,calc((100dvh - 300px)*9/16));margin-inline:auto}
#lay140 .wtop,#lay150 .wtop,#skirt140 .wtop,#skirt150 .wtop{grid-template-columns:minmax(0,1fr)}'''   # this guide only: the others add CSS above
FONT = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400;0,600;0,700;1,400&family=Damion&display=swap">'
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%237c1220'/%3E%3Cpath d='M11 6h10v3h-2v14h2v3H11v-3h2V9h-2z' fill='%23fff4ea'/%3E%3Cpath d='M13 12h6M13 16h6M13 20h6' stroke='%237c1220' stroke-width='1.4'/%3E%3C/svg%3E"
arrow_btn = lambda d: f'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    import guidekit as G_                                         # the maker's photo; guidekit imports this file too
    T = {'en': ('Cutting guide · level 4 of 5 · reads aloud', 'Colette: cutting the fabric', 'Which fabric and how much, how to fold it and exactly where every piece of my Colette pattern goes: for the whole dress, the top or the skirt. The whole dress takes {a} of fabric 140 cm wide.', 'Open the guide', ('Whole dress (PDF)', 'Top (PDF)', 'Skirt (PDF)')),
         'it': ('Guida al taglio · livello 4 su 5 · si legge ad alta voce', 'Colette: tagliare la stoffa', 'Quale stoffa e quanta, come piegarla e dove va esattamente ogni pezzo del mio cartamodello Colette: per il vestito intero, il top o la gonna. Il vestito intero vuole {a} di stoffa alta 140 cm.', 'Apri la guida', ('Vestito intero (PDF)', 'Top (PDF)', 'Gonna (PDF)')),
         'de': ('Zuschnitt-Anleitung · Stufe 4 von 5 · liest sich vor', 'Colette: den Stoff zuschneiden', 'Welcher Stoff und wie viel, wie du ihn faltest und wohin jedes Teil meines Colette-Schnitts genau kommt: für das ganze Kleid, das Oberteil oder den Rock. Das ganze Kleid braucht {a} von 140 cm breitem Stoff.', 'Anleitung öffnen', ('Ganzes Kleid (PDF)', 'Oberteil (PDF)', 'Rock (PDF)'))}[lang]
    u = f'{up_}dress/cut/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo dress" href="{u}" tabindex="-1" aria-hidden="true">{G_.photo("short", YT_ID, "Dressmaking Amóre", lang, "50% 100%")}{layout_svg("dress140", T[1], card=True)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2].format(a=fmt(BUY[140]["dress"], 1, lang) + " m")}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a>' + ''.join(f'<a href="{up_}dress/cut/{f}" download>{t}</a>' for f, t in zip(PDF, T[4])) + '</p></div></li>')

def build():
    global G
    import guidekit as G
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
{CSS}
{G.CSS}{CUT_CSS}</style>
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
