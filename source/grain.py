"""Finding the grain of the fabric, with the selvedge and without it, for a beginner: what the grain, the cross grain and the
bias are, how to tell the selvedge, three tests for a remnant with no selvedge (pull, pull out a thread, tear), other clues
(woven checks, prints, knits), and how to lay a pattern piece on the grain. Asked for on 31 December 2026.
Builds grain/ in one language: GUIDE_LANG=en|it|de python3 grain.py <site folder>
The homepage card comes from card(), called by home.py, in the techniques category. Every picture is drawn here, in the
light style of guidekit.py; the videos are links to their makers' own pages."""
from flags import FLAG,ORDER
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, slide, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
URL = 'https://laura-guerinoni.github.io/Sewing/grain/'
INK, RED, EDGE, GREY = G.INK, G.RED, G.EDGE, G.GREY
FAB, THR, SELV, HOLE = '#f6efe6', '#ddd0be', '#e4d3bd', '#ffffff'          # the fabric, its threads, the selvedge and its holes
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'

W = {'en': dict(sel='Selvedge', sel2='the finished edge', grain='Grain', grain2='hardly gives', cross='Cross grain', cross2='gives a little',
                bias='Bias, at 45°', bias2='gives a lot', cut='Cut end', cut2='it frays', holes='Little holes', holes2='often there', par='parallel to the selvedge',
                with_=('With a selvedge', 'follow it'), without=('Without one', 'do the three tests'), before='before', pulling='while you pull',
                rows=[('Pull along the grain', 'it hardly gives'), ('Pull across', 'it gives a little'), ('Pull on the diagonal', 'it gives a lot: the bias')],
                steps=[('1  Snip', '1 cm into the edge'), ('2  Pull one thread', 'the fabric gathers'), ('3  Pull it all out', 'an empty line is left'), ('4  Cut', 'along the empty line')],
                tear=('The tear', 'follows one thread'), firm=('Pull firmly', 'one side up, one down'),
                clues=[('Woven checks', 'follow the threads'), ('Print', 'may be crooked'), ('Knit', 'columns of little Vs')],
                line=('Selvedge or found line', 'the grain'), arrow=('The piece’s arrow', 'parallel to that line'), same=('Same distance', 'at the top and the bottom'), eq='same'),
     'it': dict(sel='Cimosa', sel2='il bordo finito', grain='Drittofilo', grain2='quasi non cede', cross='Trama', cross2='cede un poco',
                bias='Sbieco, a 45°', bias2='cede molto', cut='Bordo tagliato', cut2='si sfilaccia', holes='Buchini', holes2='spesso ci sono', par='parallelo alla cimosa',
                with_=('Con la cimosa', 'segui la cimosa'), without=('Senza cimosa', 'fai le tre prove'), before='prima', pulling='mentre tiri',
                rows=[('Tiri lungo il drittofilo', 'quasi non cede'), ('Tiri lungo la trama', 'cede un poco'), ('Tiri in diagonale', 'cede molto: è lo sbieco')],
                steps=[('1  Taglietto', 'di 1 cm nel bordo'), ('2  Tira un filo', 'la stoffa si arriccia'), ('3  Sfilalo tutto', 'resta una riga vuota'), ('4  Taglia', 'lungo la riga vuota')],
                tear=('Lo strappo', 'segue un solo filo'), firm=('Tira con decisione', 'un lato su, l’altro giù'),
                clues=[('Quadri tessuti', 'seguono i fili'), ('Stampa', 'può essere storta'), ('Maglina', 'colonnine di V')],
                line=('Cimosa o linea trovata', 'il drittofilo'), arrow=('Freccia del pezzo', 'parallela a quella linea'), same=('Stessa misura', 'in alto e in basso'), eq='uguale'),
     'de': dict(sel='Webkante', sel2='die feste Kante', grain='Fadenlauf', grain2='gibt kaum nach', cross='Querfaden', cross2='gibt etwas nach',
                bias='Schräg, 45°', bias2='gibt stark nach', cut='Schnittkante', cut2='sie franst', holes='Kleine Löcher', holes2='oft vorhanden', par='parallel zur Webkante',
                with_=('Mit Webkante', 'ihr folgen'), without=('Ohne Webkante', 'die drei Proben machen'), before='vorher', pulling='beim Ziehen',
                rows=[('Zug im Fadenlauf', 'gibt kaum nach'), ('Zug quer', 'gibt etwas nach'), ('Zug schräg', 'gibt stark nach')],
                steps=[('1  Einschneiden', '1 cm in die Kante'), ('2  Einen Faden ziehen', 'der Stoff kräuselt sich'), ('3  Ganz herausziehen', 'eine leere Linie bleibt'), ('4  Schneiden', 'entlang der Linie')],
                tear=('Der Riss', 'folgt einem Faden'), firm=('Kräftig ziehen', 'eine Seite hoch, eine runter'),
                clues=[('Gewebte Karos', 'folgen den Fäden'), ('Druck', 'kann schief sein'), ('Jersey', 'Säulen aus kleinen V')],
                line=('Webkante oder Linie', 'der Fadenlauf'), arrow=('Pfeil des Teils', 'parallel zu dieser Linie'), same=('Gleicher Abstand', 'oben und unten'), eq='gleich')}[L]


# ---------- drawing helpers, in the light style (guidekit.py)
def head(a, b, col, hd=2.0):
    "an arrowhead at b, pointing away from a"
    d = math.atan2(b[1] - a[1], b[0] - a[0]); bx, by = b[0] - hd * math.cos(d), b[1] - hd * math.sin(d); nx, ny = hd * .45 * math.sin(d), -hd * .45 * math.cos(d)
    return f'<path d="M{bx + nx:.2f} {by + ny:.2f}L{b[0]:.2f} {b[1]:.2f}L{bx - nx:.2f} {by - ny:.2f}Z" fill="{col}"/>'

def pull(a, b, col=GREY, sw=.4, hd=1.8):
    "a pull: a line with one head"
    return line([a, b], col, sw) + head(a, b, col, hd)

def dbl(a, b, col, sw=.5, dash=None, hd=2.2):
    "a direction: a line with a head at both ends"
    return line([a, b], col, sw, dash) + head(b, a, col, hd) + head(a, b, col, hd)

def weave(box, step=3.2, M=None, c=None, clip=None, col=THR, sw=.16):
    """the threads of a woven fabric in the box (x0, y0, x1, y1): lengthwise and crosswise. M bends them (a 2 by 2 matrix
    about the point c), clip=(id, outline) keeps them inside an outline"""
    x0, y0, x1, y1 = box
    def T(p):
        if not M: return p
        dx, dy = p[0] - c[0], p[1] - c[1]; return (c[0] + M[0][0] * dx + M[0][1] * dy, c[1] + M[1][0] * dx + M[1][1] * dy)
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); o = []
    for i in range(nx): x = x0 + (i + .5) * (x1 - x0) / nx; o.append(line([T((x, y0)), T((x, y1))], col, sw))
    for j in range(ny): y = y0 + (j + .5) * (y1 - y0) / ny; o.append(line([T((x0, y)), T((x1, y))], col, sw))
    g = ''.join(o)
    if clip: cid, Q = clip; return f'<defs><clipPath id="{cid}"><path d="{C.pth(Q)}"/></clipPath></defs><g clip-path="url(#{cid})">{g}</g>'
    return g

def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def cloth(x0, y0, x1, y1, step=3.2):
    "a piece of woven fabric: pale, with its threads, and its cut edge"
    return poly(rect(x0, y0, x1, y1), FAB, 'none', 0) + weave((x0, y0, x1, y1), step) + poly(rect(x0, y0, x1, y1), 'none', EDGE, .35)

def selvedge(x0, y0, x1, y1, hole_x, gap=4):
    "the selvedge: a denser band with a row of little holes"
    return (poly(rect(x0, y0, x1, y1), SELV, 'none', 0) + line([(x0, y0), (x0, y1)], GREY, .15) +
            ''.join(f'<circle cx="{hole_x:.2f}" cy="{y:.2f}" r=".5" fill="{HOLE}" stroke="{GREY}" stroke-width=".14"/>' for y in [y0 + gap * (i + .5) for i in range(int((y1 - y0) / gap))]))

lab = lambda x, y, ab, to=None, col=INK, fs=4.8, an='start': G.label(x, y, ab[0], ab[1], fs, an, to, col)


# ---------- the pictures
def both_svg(label, cls='pic', words=True):
    "the cover: fabric with a selvedge (follow it) beside a remnant with none (do the three tests); the card has no words"
    S = [(92, 12), (148, 8), (154, 50), (150, 96), (98, 100), (90, 58)]
    o = [cloth(8, 10, 66, 98), selvedge(62, 10, 66, 98, 64), poly(rect(8, 10, 66, 98), 'none', EDGE, .35),
         dbl((40, 22), (40, 86), RED, .7), lab(37, 108, W['with_'], an='middle') if words else '',
         poly(S, FAB, 'none', 0), weave((88, 6, 156, 102), clip=(f'scrap-{cls}', S)), poly(S, 'none', EDGE, .35),
         dbl((122, 24), (122, 84), RED, .7, '1.8 1.2'), lab(122, 108, W['without'], an='middle') if words else '']
    return svg('0 0 160 120' if words else '0 0 160 106', ''.join(o), label, cls)

def what_svg(label):
    "the three directions on a piece of fabric with its selvedge"
    o = [cloth(6, 8, 74, 112), selvedge(69, 8, 74, 112, 71.5), poly(rect(6, 8, 74, 112), 'none', EDGE, .35),
         dbl((12, 18), (62, 18), GREY, .55), dbl((20, 30), (20, 104), RED, .75), dbl((32, 106), (60, 78), GREY, .55, '1.6 1.1'),
         lab(84, 16, (W['cross'], W['cross2']), (62.5, 18)), lab(84, 40, (W['sel'], W['sel2']), (71.5, 42)),
         lab(84, 62, (W['grain'], W['grain2']), (20.5, 62), RED), lab(84, 86, (W['bias'], W['bias2']), (60.5, 77.5))]
    return svg('0 0 160 120', ''.join(o), label)

def selv_svg(label):
    "the selvedge close up: denser, with little holes; the cut end frays"
    o = [cloth(8, 16, 74, 112, 3), selvedge(64, 16, 74, 112, 70, 5), poly(rect(8, 16, 74, 112), 'none', EDGE, .35)]
    o += [line([(x, 16), (x + .3, 12.4)], GREY, .2) for x in [9 + 1.6 * i for i in range(35)]]       # the frayed cut end
    o += [dbl((40, 26), (40, 104), RED, .75),
          lab(84, 12, (W['cut'], W['cut2']), (60, 13.5)), lab(84, 36, (W['sel'], W['sel2']), (67, 36)),
          lab(84, 60, (W['holes'], W['holes2']), (70.4, 62.5)), lab(84, 86, (W['grain'], W['par']), (40.5, 86), RED)]
    return svg('0 0 160 120', ''.join(o), label)

def pull_svg(label):
    "three squares before and while you pull: along the grain, across, on the bias; the dashed square is the one before"
    o = [txt(23, 6, W['before'], 4, GREY, 600), txt(66, 6, W['pulling'], 4, GREY, 600)]
    a, b = 1.35, .72; bias = [[.5 * (a + b), .5 * (b - a)], [.5 * (b - a), .5 * (a + b)]]
    for i, (cy, M) in enumerate(((32, [[1, 0], [0, 1.05]]), (74, [[1.16, 0], [0, 1]]), (116, bias))):
        o.append(cloth(12, cy - 11, 34, cy + 11, 2.75))
        col = RED if i == 0 else GREY
        if i == 0: o += [pull((23, cy - 12), (23, cy - 18.5), col, .6, 2.2), pull((23, cy + 12), (23, cy + 18.5), col, .6, 2.2)]
        if i == 1: o += [pull((11, cy), (4.5, cy), col, .6, 2.2), pull((35, cy), (41.5, cy), col, .6, 2.2)]
        if i == 2: o += [pull((35, cy - 12), (39.5, cy - 16.5), col, .6, 2.2), pull((11, cy + 12), (6.5, cy + 16.5), col, .6, 2.2)]
        o.append(pull((44, cy), (51, cy), GREY, .35, 1.6))
        c = (66, cy); T = lambda p: (c[0] + M[0][0] * (p[0] - c[0]) + M[0][1] * (p[1] - c[1]), c[1] + M[1][0] * (p[0] - c[0]) + M[1][1] * (p[1] - c[1]))
        Q = [T(q) for q in rect(55, cy - 11, 77, cy + 11)]
        o += [poly(Q, FAB, 'none', 0), weave((55, cy - 11, 77, cy + 11), 2.75, M, c), poly(Q, 'none', EDGE, .4),
              line(rect(55, cy - 11, 77, cy + 11) + [(55, cy - 11)], GREY, .25, '1 .8')]                                 # the square before
        o.append(lab(90, cy - 2.6, W['rows'][i], None, RED if i == 0 else INK))
    return svg('0 0 160 136', ''.join(o), label)

def thread_svg(label):
    "pull out one thread, in four small pictures"
    o = []
    for n, (ox, oy) in enumerate(((8, 6), (90, 6), (8, 62), (90, 62))):
        y = oy + 19; x1 = ox + 62
        if n < 3: o.append(cloth(ox, oy + 4, x1, oy + 34))
        if n == 0: o += [line([(ox, y), (ox + 6, y)], RED, .8)]
        if n == 1:
            o += [line([(ox + 6, y), (x1, y)], RED, .45),
                  f'<path d="M{ox + 6} {y} C{ox + 2} {y}, {ox} {y - 4}, {ox - 2} {y - 9}" fill="none" stroke="{RED}" stroke-width=".45"/>',
                  line([(ox - 4.5, y - 14), (ox - 1, y - 8.5)], GREY, .35), f'<circle cx="{ox - 4.5}" cy="{y - 14}" r="1" fill="#fff" stroke="{GREY}" stroke-width=".35"/>']
            for i in range(8):                                     # the fabric gathers along the thread
                x = ox + 10 + i * 3.6
                o.append(f'<path d="M{x:.1f} {y - 4.5}Q{x + 1.6:.1f} {y} {x:.1f} {y + 4.5}" fill="none" stroke="{EDGE}" stroke-width=".3"/>')
        if n == 2: o += [line([(ox + .3, y), (x1 - .3, y)], '#ffffff', 1.6), line([(ox, y), (x1, y)], RED, .3, '1 .8')]
        if n == 3:
            o += [cloth(ox, oy + 4, x1, y - 1.2), cloth(ox, y + 1.8, x1, oy + 34), line([(ox, y - 1.2), (x1, y - 1.2)], RED, .55), line([(ox, y + 1.8), (x1, y + 1.8)], RED, .55)]
        o.append(lab(ox, oy + 42, W['steps'][n], fs=4.6))
    return svg('0 0 160 114', ''.join(o), label)

def tear_svg(label):
    "the tear opening from the snip, along one thread"
    Q = [(10, 12), (74, 12), (74, 108), (10, 108), (10, 62), (50, 60.2), (10, 58)]
    o = [poly(Q, FAB, 'none', 0), weave((10, 12, 74, 108), 3.2, clip=('tearclip', Q)), poly(Q, 'none', EDGE, .35)]
    for x in [12 + 2 * i for i in range(19)]:                      # the torn edges: little loose ends
        yt = 58 + (x - 10) / 40 * 2.2; yb = 62 - (x - 10) / 40 * 1.8
        o += [line([(x, yt), (x + .2, yt + .9)], GREY, .2), line([(x, yb), (x + .2, yb - .9)], GREY, .2)]
    o += [pull((22, 48), (22, 32), RED, .7, 2.4), pull((22, 72), (22, 88), RED, .7, 2.4),
          lab(84, 38, W['firm'], (22.5, 40), RED), lab(84, 64, W['tear'], (40, 59.6))]
    return svg('0 0 160 120', ''.join(o), label)

def clues_svg(label):
    "woven checks follow the threads; a print may be crooked; a knit's grain follows its columns of Vs"
    o = [cloth(6, 6, 48, 48, 2.6)]
    for a_x in (14, 33): o.append(f'<rect x="{a_x}" y="6" width="5" height="42" fill="#bcd0ea" fill-opacity=".55"/>')
    for a_y in (14, 33): o.append(f'<rect x="6" y="{a_y}" width="42" height="5" fill="#ebc0b8" fill-opacity=".5"/>')
    o.append(poly(rect(6, 6, 48, 48), 'none', EDGE, .35))
    o.append(cloth(59, 6, 101, 48, 2.6)); r = math.radians(9); dots = []
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = 80 + i * 6.5 * math.cos(r) - j * 6.5 * math.sin(r), 27 + i * 6.5 * math.sin(r) + j * 6.5 * math.cos(r)
            dots.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1" fill="#d39a95"/>')
    o.append(f'<defs><clipPath id="printclip"><path d="{C.pth(rect(59, 6, 101, 48))}"/></clipPath></defs><g clip-path="url(#printclip)">{"".join(dots)}</g>')
    o += [line([(80, 8), (80, 46)], GREY, .35, '1 .8'), line([(80 + 19 * math.tan(r), 8), (80 - 19 * math.tan(r), 46)], RED, .45, '1 .8'), poly(rect(59, 6, 101, 48), 'none', EDGE, .35)]
    o.append(poly(rect(112, 6, 154, 48), FAB, 'none', 0))
    for x in [115.5 + 3.5 * i for i in range(11)]:
        for y in [8.5 + 3.2 * j for j in range(12)]: o.append(f'<path d="M{x - 1.3:.2f} {y:.2f}L{x:.2f} {y + 1.9:.2f}L{x + 1.3:.2f} {y:.2f}" fill="none" stroke="#c8b8a2" stroke-width=".28"/>')
    o += [poly(rect(112, 6, 154, 48), 'none', EDGE, .35), dbl((133, 10), (133, 44), RED, .65)]
    for cx, ab in zip((27, 80, 133), W['clues']): o.append(lab(cx, 57, ab, an='middle', fs=4.4))
    return svg('0 0 160 68', ''.join(o), label)

def place_svg(label):
    "the pattern piece laid with its arrow parallel to the grain line, the same distance at both ends"
    Q = [(32, 20), (62, 20), (72, 104), (22, 104)]
    o = [cloth(6, 8, 82, 112), line([(10, 8), (10, 112)], RED, .6, '1.8 1.2'), poly(Q, G.PAP, EDGE, .45), dbl((47, 46), (47, 96), INK, .55, None, 2), G.badge(47, 34, 1, 3.6)]
    for y in (50, 92): o += [C.arrow((10.4, y), (46.6, y), .35, 1.8, RED), txt(26, y - 3, W['eq'], 3.6, RED, 600)]
    o += [lab(90, 12, W['line'], (10.5, 13), RED), lab(90, 66, W['arrow'], (47.5, 68)), lab(90, 92, W['same'], (36, 92))]
    return svg('0 0 160 120', ''.join(o), label)


# ---------- the words
VIDS = [('pMA9EI1fN4c', 'eliCrea: trucchetto per riconoscere il drittofilo senza le cimose', 'it', 12),
        ('W4yANXUF7Bc', 'Un punto alla volta: drittofilo della stoffa e come posizionare i cartamodelli', 'it', 4),
        ('EC6Dl_8n_Mc', 'Un punto alla volta: come trovare il drittofilo senza cimose', 'it', 5),
        ('ZEAFEDrmmkc', 'Evelyn Wood: how to find the grainline with no selvage', 'en', 8),
        ('xmkkfsYfYko', 'Evelyn Wood: what is the grain of fabric?', 'en', 8)]
VL = {'en': ({'it': 'Italian', 'en': 'English'}, '{n} minutes'), 'it': ({'it': 'italiano', 'en': 'inglese'}, '{n} minuti'), 'de': ({'it': 'Italienisch', 'en': 'Englisch'}, '{n} Minuten')}[L]
VLINES = [f'{a_("https://www.youtube.com/watch?v=" + v, t)} ({VL[0][lg]}, {VL[1].format(n=n)})' for v, t, lg, n in VIDS]

X = {'en': dict(title='Finding the grain, with or without a selvedge', desc='How to find the grain of your fabric: along the selvedge, or on a remnant with no selvedge, with three simple tests. Step-by-step drawings.',
                start=dict(h='Finding the grain', lead='With a selvedge, just follow it. Without one, three simple tests tell you which way the threads run.', level='Five minutes to learn.',
                           how='Use Next and Back, or the arrow keys. Listen reads the page aloud.'),
                what=dict(h='Grain, cross grain and bias', lines=['Woven fabric is made of threads that cross.', 'The grain runs along the selvedge. That way the fabric hardly gives, and the garment hangs straight.',
                          'The cross grain goes from one selvedge to the other and gives a little. The bias is the 45° diagonal and gives a lot.', 'Almost always you cut on the grain: the arrow on every piece goes parallel to it.'],
                          tip='Cut off the grain and the garment twists: the side seams swing to the front and the hem hangs crooked.'),
                selv=dict(h='With a selvedge', lines=['The selvedge is the finished edge along both long sides of the fabric. It doesn’t fray.', 'You can tell it by this: it is denser, often has little holes, sometimes writing or a different colour.',
                          'The grain is parallel to the selvedge. Measure from the selvedge to lay the pieces straight.', 'The ends cut in the shop do fray, and they are often crooked.'],
                          tip='Keep the selvedge out of the garment: it pulls and puckers. Keep the pieces at least 1 or 2 cm away from it.'),
                pull=dict(h='Without one, test 1: pull', lines=['Hold the fabric with both hands, about 10 cm apart.', 'Pull gently. Then turn your hands by 90° and pull again.',
                          'Where it hardly gives is the grain. Where it gives a little is the cross grain.', 'If it gives a lot, you are on the diagonal, the bias: turn your hands a little.'],
                          tip='It works on any woven fabric and tells you the direction. Tests 2 and 3 give you an exactly straight line.'),
                thread=dict(h='Test 2: pull out a thread', lines=['Snip 1 cm into the edge.', 'With a pin, lift one single thread near the snip and pull it gently. The fabric gathers along that thread.',
                            'Pull it all out and smooth the fabric: an empty line is left, perfectly straight.', 'Cut along the line. Test 1 tells you if it is the grain or the cross grain.'],
                            tip='Good for linen, cotton, flannel and woven checks. If the thread breaks, pick it up again where it stopped.'),
                tear=dict(h='Test 3: tear', lines=['Snip 1 cm into the edge.', 'Take the two sides of the snip and tear firmly: one side up, the other down.',
                          'A tear always follows one thread, so the edge comes out straight.', 'Press the torn edge: sometimes it ripples a little.'],
                          tip='Only light cotton and linen: poplin, lawn, shirting. Don’t tear wool, silk, viscose or knits: they go out of shape.'),
                clues=dict(h='Other clues', lines=['Woven checks and stripes follow the threads: let them guide you. A woven check looks the same on the wrong side.',
                           'Prints are often crooked to the threads: don’t trust the pattern.', 'In a knit the grain follows the columns of little Vs on the right side. Across, it stretches much more.']),
                lay=dict(h='Then lay the pattern', lines=['Now you know where the grain runs: along the selvedge, or along the line you found.', 'Lay the arrow of the piece parallel to that line.',
                         'Measure from the line to the tip of the arrow, then to its tail: the two must be the same.', 'If they aren’t, turn the piece a little and measure again. Then pin.']),
                videos=dict(h='Videos to watch it done', lines=VLINES, tip='In the videos you see real hands doing the same tests.')),
     'it': dict(title='Trovare il drittofilo, con e senza cimosa', desc='Come trovare il drittofilo della stoffa: lungo la cimosa, oppure in uno scampolo senza cimosa con tre prove semplici. Disegni passo per passo.',
                start=dict(h='Trovare il drittofilo', lead='Con la cimosa basta seguirla. Senza cimosa, tre prove semplici ti dicono come corrono i fili.', level='Si impara in cinque minuti.',
                           how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.'),
                what=dict(h='Drittofilo, trama e sbieco', lines=['La stoffa tessuta è fatta di fili incrociati.', 'Il drittofilo corre lungo la cimosa. In questo verso la stoffa quasi non cede, e il capo cade dritto.',
                          'La trama va da una cimosa all’altra e cede un poco. Lo sbieco è la diagonale a 45° e cede molto.', 'Quasi sempre si taglia in drittofilo: la freccia di ogni pezzo va parallela al drittofilo.'],
                          tip='Se tagli storto rispetto ai fili, il capo gira: le cuciture dei fianchi scivolano in avanti e l’orlo pende.'),
                selv=dict(h='Con la cimosa', lines=['La cimosa è il bordo finito sui due lati lunghi della stoffa. Non si sfilaccia.', 'La riconosci così: è più fitta, spesso ha dei buchini, a volte una scritta o un colore diverso.',
                          'Il drittofilo è parallelo alla cimosa. Misura dalla cimosa per mettere dritti i pezzi.', 'I bordi tagliati in negozio invece si sfilacciano, e spesso sono storti.'],
                          tip='Non mettere la cimosa dentro il capo: tira e fa arricciare. Tieni i pezzi ad almeno 1 o 2 cm dalla cimosa.'),
                pull=dict(h='Senza cimosa, prova 1: tira', lines=['Prendi la stoffa con le due mani, a circa 10 cm l’una dall’altra.', 'Tira piano. Poi gira le mani di 90° e tira di nuovo.',
                          'Dove quasi non cede è il drittofilo. Dove cede un poco è la trama.', 'Se cede molto sei in diagonale, sullo sbieco: gira un po’ le mani.'],
                          tip='Va bene per ogni stoffa tessuta e ti dice il verso. Le prove 2 e 3 ti danno una linea esattamente dritta.'),
                thread=dict(h='Prova 2: sfila un filo', lines=['Fai un taglietto di 1 cm nel bordo.', 'Con uno spillo prendi un solo filo vicino al taglietto e tiralo piano. La stoffa si arriccia lungo quel filo.',
                            'Sfilalo tutto e distendi la stoffa: resta una riga vuota, perfettamente dritta.', 'Taglia lungo la riga. Con la prova 1 scopri se è drittofilo o trama.'],
                            tip='Va bene su lino, cotone, flanella e quadri tessuti. Se il filo si rompe, riprendilo dove si è fermato.'),
                tear=dict(h='Prova 3: strappa', lines=['Fai un taglietto di 1 cm nel bordo.', 'Prendi i due lati del taglietto e strappa con decisione: un lato su, l’altro giù.',
                          'Lo strappo segue sempre un solo filo, quindi il bordo viene dritto.', 'Stira il bordo strappato: a volte si increspa un poco.'],
                          tip='Solo cotone e lino leggeri: popeline, batista, cotone da camicia. Non strappare lana, seta, viscosa o maglina: si deformano.'),
                clues=dict(h='Altri indizi', lines=['Quadri e righe tessuti seguono i fili: sono loro la guida. Un quadro tessuto si vede uguale anche sul rovescio.',
                           'Le stampe sono spesso storte rispetto ai fili: non fidarti del disegno.', 'Nella maglina il drittofilo segue le colonnine di piccole V sul dritto. In larghezza cede molto di più.']),
                lay=dict(h='Poi appoggia il cartamodello', lines=['Ora sai dove corre il drittofilo: lungo la cimosa, o lungo la linea che hai trovato.', 'Metti la freccia del pezzo parallela a quella linea.',
                         'Misura dalla linea alla punta della freccia, poi alla coda: le due misure devono essere uguali.', 'Se non lo sono, gira un po’ il pezzo e misura di nuovo. Poi metti gli spilli.']),
                videos=dict(h='Video per vederlo fare', lines=VLINES, tip='Nei video vedi mani vere fare le stesse prove.')),
     'de': dict(title='Den Fadenlauf finden, mit und ohne Webkante', desc='So findest du den Fadenlauf: entlang der Webkante, oder bei einem Rest ohne Webkante mit drei einfachen Proben. Zeichnungen Schritt für Schritt.',
                start=dict(h='Den Fadenlauf finden', lead='Mit Webkante folgst du ihr einfach. Ohne Webkante sagen dir drei einfache Proben, wie die Fäden laufen.', level='In fünf Minuten gelernt.',
                           how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.'),
                what=dict(h='Fadenlauf, Querfaden, schräg', lines=['Gewebter Stoff besteht aus Fäden, die sich kreuzen.', 'Der Fadenlauf geht entlang der Webkante. In dieser Richtung gibt der Stoff kaum nach, und das Stück fällt gerade.',
                          'Der Querfaden geht von einer Webkante zur anderen und gibt etwas nach. Schräg, im Winkel von 45°, gibt der Stoff stark nach.', 'Fast immer schneidest du im Fadenlauf zu: der Pfeil auf jedem Teil liegt parallel dazu.'],
                          tip='Schneidest du schief zu den Fäden zu, verdreht sich das Stück: die Seitennähte wandern nach vorn und der Saum hängt schief.'),
                selv=dict(h='Mit Webkante', lines=['Die Webkante ist die feste Kante an den beiden Längsseiten des Stoffs. Sie franst nicht.', 'Du erkennst sie so: sie ist dichter, hat oft kleine Löcher, manchmal eine Schrift oder eine andere Farbe.',
                          'Der Fadenlauf ist parallel zur Webkante. Miss von der Webkante aus, um die Teile gerade zu legen.', 'Die im Laden geschnittenen Enden fransen dagegen, und oft sind sie schief.'],
                          tip='Die Webkante gehört nicht ins Kleidungsstück: sie zieht und kräuselt. Leg die Teile mindestens 1 oder 2 cm davon weg.'),
                pull=dict(h='Ohne Webkante, Probe 1: ziehen', lines=['Nimm den Stoff mit beiden Händen, etwa 10 cm auseinander.', 'Zieh sanft. Dann dreh die Hände um 90° und zieh noch einmal.',
                          'Wo er kaum nachgibt, ist der Fadenlauf. Wo er etwas nachgibt, ist der Querfaden.', 'Gibt er stark nach, bist du schräg: dreh die Hände ein wenig.'],
                          tip='Das geht bei jedem gewebten Stoff und zeigt dir die Richtung. Die Proben 2 und 3 geben dir eine genau gerade Linie.'),
                thread=dict(h='Probe 2: einen Faden ziehen', lines=['Schneide 1 cm in die Kante ein.', 'Heb mit einer Stecknadel einen einzigen Faden neben dem Einschnitt an und zieh ihn sanft. Der Stoff kräuselt sich entlang dieses Fadens.',
                            'Zieh ihn ganz heraus und streich den Stoff glatt: eine leere Linie bleibt, ganz gerade.', 'Schneide entlang der Linie. Probe 1 sagt dir, ob es der Fadenlauf oder der Querfaden ist.'],
                            tip='Gut bei Leinen, Baumwolle, Flanell und gewebten Karos. Reißt der Faden, nimm ihn dort wieder auf, wo er aufgehört hat.'),
                tear=dict(h='Probe 3: reißen', lines=['Schneide 1 cm in die Kante ein.', 'Nimm die beiden Seiten des Einschnitts und reiß kräftig: eine Seite hoch, die andere runter.',
                          'Ein Riss folgt immer einem einzigen Faden, deshalb wird die Kante gerade.', 'Bügle die gerissene Kante: manchmal wellt sie sich ein wenig.'],
                          tip='Nur leichte Baumwolle und Leinen: Popeline, Batist, Hemdenstoff. Wolle, Seide, Viskose und Jersey nicht reißen: sie verziehen sich.'),
                clues=dict(h='Weitere Hinweise', lines=['Gewebte Karos und Streifen folgen den Fäden: sie zeigen dir den Weg. Ein gewebtes Karo sieht auf der linken Seite gleich aus.',
                           'Drucke sind oft schief zu den Fäden: trau dem Muster nicht.', 'Bei Jersey folgt der Fadenlauf den Säulen aus kleinen V auf der rechten Seite. In der Breite dehnt er sich viel mehr.']),
                lay=dict(h='Dann den Schnitt auflegen', lines=['Jetzt weißt du, wo der Fadenlauf ist: entlang der Webkante oder entlang der Linie, die du gefunden hast.', 'Leg den Pfeil des Teils parallel zu dieser Linie.',
                         'Miss von der Linie zur Spitze des Pfeils, dann zu seinem Ende: beide Maße müssen gleich sein.', 'Sind sie es nicht, dreh das Teil ein wenig und miss noch einmal. Dann feststecken.']),
                videos=dict(h='Videos zum Zusehen', lines=VLINES, tip='In den Videos siehst du echte Hände bei denselben Proben.'))}[L]

IDS = ['start', 'what', 'selv', 'pull', 'thread', 'tear', 'clues', 'lay', 'videos']

def cover(t):
    "the cover: the title, what it is, the level; the drawing of both cases"
    return (f'<section id="start" class="cover cover2"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p>{G.level_html(1, t["level"])}</div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart">{both_svg(t["h"], "cov")}</div></section>\n')

def slides():
    t = X
    return [cover(t['start']), slide('what', t['what'], what_svg(t['what']['h'])), slide('selv', t['selv'], selv_svg(t['selv']['h'])),
            slide('pull', t['pull'], pull_svg(t['pull']['h'])), slide('thread', t['thread'], thread_svg(t['thread']['h'])),
            slide('tear', t['tear'], tear_svg(t['tear']['h'])), slide('clues', t['clues'], clues_svg(t['clues']['h'])),
            slide('lay', t['lay'], place_svg(t['lay']['h'])), slide('videos', t['videos'])]

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Guide · {n} pages · reads aloud', 'Finding the grain', 'How to find the grain of the fabric: along the selvedge, or on a remnant without one, with three simple tests.', 'Open the guide'),
         'it': ('Guida · {n} pagine · si legge ad alta voce', 'Trovare il drittofilo', 'Come trovare il drittofilo della stoffa: lungo la cimosa, oppure in uno scampolo senza cimosa, con tre prove semplici.', 'Apri la guida'),
         'de': ('Anleitung · {n} Seiten · liest sich vor', 'Den Fadenlauf finden', 'So findest du den Fadenlauf: entlang der Webkante, oder bei einem Rest ohne Webkante mit drei einfachen Proben.', 'Anleitung öffnen')}[lang]
    u = f'{up_}grain/{P_[lang]}'
    return (f'<li class="card" data-k="drittofilo cimosa sbieco trama grain selvedge bias Fadenlauf Webkante"><a class="pic grain" href="{u}" tabindex="-1" aria-hidden="true">{both_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0].format(n=len(IDS))}</p>'
            f'<h3><a href="{u}">{T[1]}</a></h3><p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a></p></div></li>')

def build():
    t = X; S = slides()
    assert [re.search(r'id="([^"]+)"', s_).group(1) for s_ in S] == IDS
    heads = [re.search(r'<h[12][^>]*>(.*?)</h[12]>', s_).group(1) for s_ in S]
    opts = ''.join(f'<option value="{i}">{n + 1}. {esc(html.unescape(h))}</option>' for n, (i, h) in enumerate(zip(IDS, heads)))
    langs = ''.join(f'<a href="{(up + P[l]) or "./"}" data-h="{(up + P[l]) or "./"}" hreflang="{l}" lang="{l}" aria-label="{N[l]}" title="{N[l]}"{" aria-current=true" if l == L else ""}>{FLAG[l]}</a>' for l in ORDER)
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
    d = os.path.join(OUT, 'grain', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('grain', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
