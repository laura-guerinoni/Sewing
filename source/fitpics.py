"""Drawings for the fitting presentation (body/fit/): where to measure, and each change on the paper piece.
They show the method only, with no one's measurements. talks.py calls draw(name, lang).
Light and flat: pale paper with a thin dark outline; what changes is dark red; a dashed line is where to cut or fold; a number in a thin circle is the step with that number."""
import html

INK, RED, SOFT, PAPER, ROSE = '#3a3a42', '#9b2335', '#77777f', '#f7f3ec', '#f6dfe0'
esc = lambda t: html.escape(t, quote=True)


def T(en, it, de): return {'en': en, 'it': it, 'de': de}


def svg(w, h, body, title):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Figtree, system-ui, sans-serif"><title>{esc(title)}</title>{body}</svg>')


def path(d, stroke=INK, width=2.6, fill='none', dash=None, extra=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    width = round(width * .7, 2)       # thin lines everywhere
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{da}{extra}/>'


def label(x, y, text, size=17, color=INK, anchor='start', weight=600):
    "a label with a white halo, so it reads over lines"
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" '
            f'stroke="#fff" stroke-width="3" paint-order="stroke" stroke-linejoin="round">{esc(text)}</text>')


def badge(x, y, n):
    "the number of the step this part of the drawing belongs to"
    return (f'<circle cx="{x}" cy="{y}" r="12" fill="#fff" stroke="{RED}" stroke-width="1.5"/>'
            f'<text x="{x}" y="{y + 5.5}" font-size="15" font-weight="700" fill="{RED}" text-anchor="middle">{n}</text>')


def arrow(x1, y1, x2, y2, color=RED, width=3):
    "a straight arrow from (x1,y1) to (x2,y2)"
    import math
    a = math.atan2(y2 - y1, x2 - x1); s = 11
    p1 = (x2 - s * math.cos(a - .45), y2 - s * math.sin(a - .45)); p2 = (x2 - s * math.cos(a + .45), y2 - s * math.sin(a + .45))
    return (path(f'M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}', color, width) +
            f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{x2:.1f},{y2:.1f} L{p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke="{color}" stroke-width="{round(width * .7, 2)}" stroke-linejoin="round" stroke-linecap="round"/>')


def grain(x, y1, y2):
    "the grain line: a long arrow at both ends"
    return arrow(x, (y1 + y2) / 2, x, y1, INK, 2) + arrow(x, (y1 + y2) / 2, x, y2, INK, 2)


DRAW = {}


def drawing(f):
    DRAW[f.__name__] = f
    return f


def draw(name, lang):
    return DRAW[name](lang)


# a dress form, seen from the front (dx=0) or from the back (dx moves it right)
def form(dx=0):
    d = ('M150,34 C151,52 141,60 122,66 L96,77 C86,81 83,93 86,111 L91,140 C87,160 88,182 98,201 C105,216 112,234 112,250 '
         'C110,270 97,300 89,330 C85,350 87,370 93,388 L247,388 C253,370 255,350 251,330 C243,300 230,270 228,250 '
         'C228,234 235,216 242,201 C252,182 253,160 249,140 L254,111 C257,93 254,81 244,77 L218,66 C199,60 189,52 190,34 Z')
    return f'<g transform="translate({dx},0)">' + path(d, INK, 2.4, '#f2ece4') + '</g>'


@drawing
def measure(L):
    lab = {'en': ('Front', 'Back'), 'it': ('Davanti', 'Dietro'), 'de': ('Vorne', 'Hinten')}[L]
    b = form(0) + form(300)
    # the bust, lightly
    b += path('M104,192 C118,206 146,206 160,194 M180,194 C194,206 222,206 236,192', SOFT, 1.6)
    # the shoulder blades and the spine, lightly
    b += path('M412,120 C420,140 440,150 455,146 M528,120 C520,140 500,150 485,146 M470,46 L470,250', SOFT, 1.4, dash='3 5')
    # tapes at the front: 1 high bust, 2 bust, 3 under the bust, 4 waist, 5 hips
    for n, y, x1, x2 in [(1, 132, 89, 251), (2, 172, 88, 252), (3, 210, 101, 239), (4, 250, 112, 228), (5, 330, 89, 251)]:
        b += path(f'M{x1},{y} C{x1 + 40},{y + 9} {x2 - 40},{y + 9} {x2},{y}', RED, 3.4) + badge(x2 + 26, y, n)
    # at the back: 6 nape to waist, 7 shoulder to shoulder, 8 back width
    b += arrow(470, 40, 470, 247) + arrow(470, 247, 470, 40) + badge(493, 175, 6)
    b += path('M396,77 C440,70 500,70 544,77', RED, 3.4) + badge(575, 76, 7)
    b += path('M391,118 C440,124 500,124 549,118', RED, 3.4, dash='9 6') + badge(578, 118, 8)
    b += label(170, 414, lab[0], 18, INK, 'middle', 700) + label(470, 414, lab[1], 18, INK, 'middle', 700)
    return svg(600, 424, b, {'en': 'Where to put the tape', 'it': 'Dove mettere il metro', 'de': 'Wo das Maßband liegt'}[L])


@drawing
def grade(L):
    "blend from one size at the waist to another at the hips, on a skirt front"
    w = {'en': ('Waist', 'Hips', 'smaller size', 'larger size', 'Centre front: on the fold'), 'it': ('Vita', 'Fianchi', 'taglia più piccola', 'taglia più grande', 'Centro davanti: sulla piega'),
         'de': ('Taille', 'Hüfte', 'kleinere Größe', 'größere Größe', 'Vordere Mitte: im Stoffbruch')}[L]
    small = 'M300,60 C312,120 338,170 346,230 L372,420'
    large = 'M324,60 C336,120 362,170 370,230 L396,420'
    b = path('M90,56 L324,56 C336,120 362,170 370,230 L396,420 L90,420 Z', INK, 2.6, PAPER)
    b += path(small, SOFT, 1.8, dash='6 5') + path(large, SOFT, 1.8, dash='6 5')
    b += label(300, 50, 'A', 15, SOFT, 'middle', 700) + label(324, 50, 'B', 15, SOFT, 'middle', 700)
    b += path('M90,56 L90,420', INK, 4.5) + label(76, 240, w[4], 15, SOFT, 'middle').replace('<text ', '<text transform="rotate(-90 76 240)" ')
    b += path('M190,58 L200,150 L210,58', INK, 2)
    # the red line: size A at the waist, size B from the hips down, a smooth curve between
    b += path('M300,60 C314,118 352,168 370,230 L396,420', RED, 4.2)
    b += badge(300, 96, 1) + label(250, 26, w[0] + ': A, ' + w[2], 16, RED)
    b += badge(394, 236, 2) + label(410, 242, w[1] + ':', 16, RED) + label(410, 262, 'B, ' + w[3], 16, RED)
    b += badge(356, 160, 3)
    b += grain(140, 190, 380)
    return svg(640, 440, b, {'en': 'Blending two sizes', 'it': 'Passare da una taglia all’altra', 'de': 'Zwischen zwei Größen wechseln'}[L])


@drawing
def swayback(L):
    "a hollow back above a round seat: fold out a wedge at the centre back of the back bodice and back skirt"
    w = {'en': ('Back bodice', 'Back skirt', 'Centre back', 'fold out', 'nothing at the side'), 'it': ('Corpetto dietro', 'Gonna dietro', 'Centro dietro', 'piega via', 'zero al fianco'),
         'de': ('Rückenteil', 'Rockrückenteil', 'Hintere Mitte', 'abnähen', 'null an der Seite')}[L]
    b = ''
    # back bodice, centre back on the left
    b += path('M110,40 L150,34 L250,52 C246,80 252,104 268,120 L262,200 L110,206 Z', INK, 2.6, PAPER)
    b += path('M170,206 L178,128 L186,206', INK, 2)
    # back skirt below it
    b += path('M110,232 L262,226 C282,270 292,300 296,330 L306,420 L110,420 Z', INK, 2.6, PAPER)
    b += path('M170,232 L178,310 L186,232', INK, 2)
    # the wedge: 1.5 cm at the centre back, nothing at the side, across the waist
    b += path('M110,190 L262,200 L110,206 Z', RED, 2, '#f6d9d0') + path('M110,240 L262,226 L110,250 Z', RED, 2, '#f6d9d0')
    b += path('M110,190 L262,200 M110,250 L262,226', RED, 2.6, dash='8 6')
    b += badge(86, 198, 1) + badge(86, 246, 2) + badge(285, 202, 3)
    b += label(300, 206, w[4], 15, RED) + label(190, 24, w[0], 16, INK, 'middle', 700) + label(205, 440, w[1], 16, INK, 'middle', 700)
    b += label(96, 320, w[2], 15, SOFT, 'middle').replace('<text ', '<text transform="rotate(-90 96 320)" ')
    # the new centre back: straight again
    b += path('M110,40 L110,190 M110,250 L110,420', RED, 4)
    return svg(460, 452, b, {'en': 'Sway back', 'it': 'Schiena incavata', 'de': 'Hohlkreuz'}[L])


def _poly(pts):
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z'


def _move(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def _turn(pts, cx, cy, a):
    import math
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


@drawing
def fba(L):
    "full bust change on a front with a side dart: cut three lines, spread, the dart grows, drop the centre to level the hem"
    import math
    w = {'en': ('1. Cut', '2. Spread', 'bust point', 'spread', 'the dart grows', 'drop to level', 'Centre front'),
         'it': ('1. Taglia', '2. Apri', 'punta del seno', 'apri', 'la pince cresce', 'abbassa', 'Centro davanti'),
         'de': ('1. Schneiden', '2. Spreizen', 'Brustpunkt', 'spreizen', 'der Abnäher wächst', 'absenken', 'Vordere Mitte')}[L]
    BP, H, s = (90, 165), (160, 104), 26
    # the pieces of a half front (centre front on the left), cut along line 1 (armhole to bust point to hem), line 2 (through the side dart) and line 3 (across the centre)
    a = [(0, 60), (14, 58), (40, 46), (60, 22), (70, 0), (160, 22), (160, 104), (90, 165), (90, 250), (0, 250)]
    b = [(0, 250), (90, 250), (90, 320), (0, 320)]
    d = [(160, 104), (163, 122), (172, 134), (182, 140), (180, 178), (118, 174), (90, 165)]
    c = [(90, 165), (118, 174), (178, 212), (172, 320), (90, 320)]
    dart = [(180, 178), (118, 174), (178, 212)]
    # before
    ox, oy = 40, 70
    b1 = ''
    for p in (a, b, d, c):
        b1 += path(_poly(_move(p, ox, oy)), INK, 2.4, PAPER)
    b1 += path(_poly(_move(dart, ox, oy)).replace(' Z', ''), INK, 2)
    l1 = _move([(160, 104), (90, 165), (90, 320)], ox, oy); l2 = _move([(179, 195), (90, 165)], ox, oy); l3 = _move([(0, 250), (90, 250)], ox, oy)
    for ln in (l1, l2, l3):
        b1 += path('M' + ' L'.join(f'{x},{y}' for x, y in ln), RED, 3, dash='9 6')
    b1 += f'<circle cx="{BP[0] + ox}" cy="{BP[1] + oy}" r="5" fill="{RED}"/>' + label(ox + 52, oy + 140, w[2], 14, RED, 'middle')
    b1 += badge(ox + 128, oy + 128, 1) + badge(ox + 150, oy + 200, 2) + badge(ox + 45, oy + 250, 3)
    b1 += label(ox + 90, 36, w[0], 20, INK, 'middle', 800)
    # after: the armhole piece turns on its hinge so the bust point moves out by s; the side piece follows; the centre piece drops
    rel = (BP[0] - H[0], BP[1] - H[1])
    phi = 0.0
    for _ in range(60):
        nx = H[0] + rel[0] * math.cos(phi) - rel[1] * math.sin(phi)
        phi -= (s - (nx - BP[0])) / 400
    d2 = _turn(d, H[0], H[1], phi)
    bp2 = d2[-1]; mv = (bp2[0] - BP[0], bp2[1] - BP[1])
    c2 = _move(c, *mv); drop = mv[1]
    b2 = _move(b, 0, drop)
    qx, qy = 360, 70
    gap1 = [(90, 165), (bp2[0], bp2[1]), (c2[4][0], c2[4][1]), (90, 320 + drop)]
    gap3 = [(0, 250), (90, 250), (90, 250 + drop), (0, 250 + drop)]
    gap0 = [H, BP, bp2]
    g = ''.join(path(_poly(_move(q, qx, qy)), RED, 2, ROSE) for q in (gap0, gap1, gap3))
    for p in (a, b2, d2, c2):
        g += path(_poly(_move(p, qx, qy)), INK, 2.4, PAPER)
    # the new, deeper dart from the two side points to the old tip
    nd = [d2[4], (118 + mv[0] * .5, 174 + mv[1] * .5), c2[2]]
    g += path('M' + ' L'.join(f'{x + qx:.1f},{y + qy:.1f}' for x, y in nd), RED, 3)
    g += f'<circle cx="{bp2[0] + qx:.1f}" cy="{bp2[1] + qy:.1f}" r="5" fill="{RED}"/>'
    g += arrow(qx + 92, qy + 290, qx + 90 + s - 2, qy + 290) + badge(qx + 104, qy + 318, 4) + label(qx + 140, qy + 296, w[3], 15, RED)
    g += label(qx + 300, qy + 200, w[4], 15, RED, 'end') + badge(qx + 222, qy + 168, 5)
    g += arrow(qx + 45, qy + 226, qx + 45, qy + 250 + drop - 4) + badge(qx + 20, qy + 226, 6) + label(qx - 6, qy + 286, w[5], 15, RED, 'end').replace('<text ', f'<text ')
    g += label(qx + 90, 36, w[1], 20, INK, 'middle', 800)
    cf = label(24, 230, w[6], 14, SOFT, 'middle').replace('<text ', '<text transform="rotate(-90 24 230)" ')
    return svg(700, 420, b1 + g + cf, {'en': 'Full bust change', 'it': 'Modifica per seno pieno', 'de': 'Anpassung für volle Brust'}[L])


@drawing
def seat(L):
    "a full round seat over a hollow back, on a back skirt: add at the back side seam, a deeper or second curved dart, the waist higher over the seat and lower at the centre back"
    w = {'en': ('Back skirt', 'Centre back', 'add here', 'higher over the seat', ('lower at', 'the centre back')),
         'it': ('Gonna dietro', 'Centro dietro', 'aggiungi qui', 'più alta sul sedere', ('più bassa al', 'centro dietro')),
         'de': ('Rockrückenteil', 'Hintere Mitte', 'hier zugeben', 'höher über dem Po', ('tiefer in der', 'hinteren Mitte'))}[L]
    b = path('M120,70 C190,66 260,62 330,56 C350,120 366,170 372,230 L392,410 L120,410 Z', INK, 2.6, PAPER)
    b += path('M205,67 L215,170 L225,65', INK, 2)
    # 1: the new side seam, out over the seat
    b += path('M332,50 C356,118 378,170 386,230 L404,410', RED, 4) + badge(412, 190, 1) + label(432, 196, w[2], 15, RED)
    # 2: a second curved dart
    b += path('M262,58 C266,100 270,128 274,150 C278,128 282,100 286,56', RED, 3) + badge(274, 180, 2)
    # 3: the new waist: up over the seat, down at the centre back
    b += path('M120,82 C170,76 220,60 262,53 C290,49 314,48 332,50', RED, 4)
    b += badge(120, 82, 3) + label(100, 118, w[4][0], 14, RED, 'end') + label(100, 136, w[4][1], 14, RED, 'end')
    b += label(282, 34, w[3], 14, RED, 'middle')
    b += label(106, 280, w[1], 14, SOFT, 'middle').replace('<text ', '<text transform="rotate(-90 106 280)" ')
    b += label(256, 440, w[0], 16, INK, 'middle', 700) + grain(170, 220, 380)
    return svg(560, 456, b, {'en': 'Full seat and hollow back', 'it': 'Sedere pieno e schiena incavata', 'de': 'Voller Po und Hohlkreuz'}[L]).replace('viewBox="0 0 560 456"', 'viewBox="-10 0 570 456"')


@drawing
def shoulder(L):
    "sloping shoulders: lower the shoulder at the armhole end, and the underarm by the same amount"
    w = {'en': ('Front', 'lower the shoulder end', 'lower the underarm the same', 'or a thicker pad'),
         'it': ('Davanti', 'abbassa la punta della spalla', 'abbassa il sottomanica uguale', 'oppure una spallina più spessa'),
         'de': ('Vorderteil', 'Schulterende absenken', 'Achsel gleich viel absenken', 'oder ein dickeres Polster')}[L]
    o = 'M100,110 C140,108 170,90 180,50 L300,80 C290,130 292,170 328,200 L316,410 L100,410 Z'
    b = path(o, INK, 2.6, PAPER)
    # the red: the shoulder end drops, the armhole moves down the same, the underarm drops the same
    dy = 18
    b += path(f'M180,50 L300,{80 + dy} C290,{130 + dy} 292,{170 + dy} 328,{200 + dy}', RED, 4)
    b += path(f'M300,80 L300,{80 + dy}', RED, 2, dash='4 4') + path(f'M328,200 L328,{200 + dy}', RED, 2, dash='4 4')
    b += badge(326, 74, 1) + label(346, 80, w[1], 15, RED)
    b += badge(354, 222, 2) + label(374, 228, w[2], 15, RED)
    b += label(374, 252, w[3], 14, SOFT)
    b += label(208, 440, w[0], 16, INK, 'middle', 700) + grain(170, 230, 380)
    return svg(620, 456, b, {'en': 'Sloping shoulders', 'it': 'Spalle spioventi', 'de': 'Abfallende Schultern'}[L])
