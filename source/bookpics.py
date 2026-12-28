"""Drawings for the books presentation (body/books/): the shapes each book names and the clothes it shows, drawn new for this site.
They copy no picture from any book: the books' own photos and drawings are listed by page on each slide.
Style: white background, pale flat fills, thin dark outlines, plain text labels, few colours. talks.py calls draw(name, lang)."""
import html, math

INK, TXT, SUB, LEAD = '#3a3a42', '#26262b', '#77777f', '#a4a4ab'      # outline, label, second line, leader line
FORM, CLOTH, CLOTH2 = '#f2ece4', '#e8e2f3', '#d8cfeb'                 # body, garment, garment detail
RED, BLUE, GREEN, BAND = '#9b2335', '#2f5c9e', '#2f6b3c', '#f6dfe0'
esc = lambda t: html.escape(t, quote=True)
DRAW = {}


def drawing(f):
    DRAW[f.__name__] = f
    return f


def draw(name, lang):
    return DRAW[name](lang)


def pick(L, *w):
    "w are (en, it, de) triples; returns the words in language L"
    i = {'en': 0, 'it': 1, 'de': 2}[L]
    return [x[i] for x in w]


def svg(w, h, body, title):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Figtree, system-ui, sans-serif"><title>{esc(title)}</title>{body}</svg>')


def f1(v): return f'{v:.1f}'.rstrip('0').rstrip('.')


def smooth(pts, closed=True):
    "a smooth path through the points; a point with a third item 'c' is a sharp corner"
    n = len(pts); P = [(p[0], p[1]) for p in pts]; C = [len(p) > 2 for p in pts]
    d = f'M{f1(P[0][0])},{f1(P[0][1])}'
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]
        p0 = P[i - 1] if (closed or i > 0) else a
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else b
        c1 = a if C[i] else (a[0] + (b[0] - p0[0]) / 6, a[1] + (b[1] - p0[1]) / 6)
        c2 = b if C[(i + 1) % n] else (b[0] - (p3[0] - a[0]) / 6, b[1] - (p3[1] - a[1]) / 6)
        d += f' C{f1(c1[0])},{f1(c1[1])} {f1(c2[0])},{f1(c2[1])} {f1(b[0])},{f1(b[1])}'
    return d + (' Z' if closed else '')


def mirror(half):
    "a symmetric outline from its right half, listed from the top of the centre line round to the bottom of it"
    return half + [(-p[0], p[1], *p[2:]) for p in reversed(half[1:-1])]


def shape(pts, fill=CLOTH, w=1.6, stroke=INK, closed=True):
    return f'<path d="{smooth(pts, closed)}" fill="{fill if closed else "none"}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def line(d, c=INK, w=1.2, dash=None, extra=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{da}{extra}/>'


def label(x, y, name, sub=None, anchor='middle', c=TXT, size=16):
    "a plain label: a dark first line, a grey second line"
    names = name.split('|') if name else []
    t = ''.join(f'<text x="{f1(x)}" y="{f1(y + i * (size + 3))}" font-size="{size}" font-weight="600" fill="{c}" text-anchor="{anchor}">{esc(n)}</text>' for i, n in enumerate(names))
    y += max(len(names) - 1, 0) * (size + 3)
    if sub:
        for i, s in enumerate(sub.split('|')):
            t += f'<text x="{f1(x)}" y="{f1(y + 19 + 17 * i)}" font-size="14" fill="{SUB}" text-anchor="{anchor}">{esc(s)}</text>'
    return t


def lead(x1, y1, x2, y2):
    return line(f'M{f1(x1)},{f1(y1)} L{f1(x2)},{f1(y2)}', LEAD, 1, '3 3')


def darrow(x1, y1, x2, y2, c=RED, w=1.4, both=True):
    "a thin arrow, with a head at both ends unless both is False"
    a = math.atan2(y2 - y1, x2 - x1); s = 7

    def head(x, y, a):
        return f'M{f1(x - s * math.cos(a - .5))},{f1(y - s * math.sin(a - .5))} L{f1(x)},{f1(y)} L{f1(x - s * math.cos(a + .5))},{f1(y - s * math.sin(a + .5))}'
    d = f'M{f1(x1)},{f1(y1)} L{f1(x2)},{f1(y2)} ' + head(x2, y2, a) + (' ' + head(x1, y1, a + math.pi) if both else '')
    return line(d, c, w)


def ok(x, y, yes=True, k=1):
    "a thin check or cross"
    if yes:
        return line(f'M{f1(x - 7 * k)},{f1(y)} L{f1(x - 2 * k)},{f1(y + 6 * k)} L{f1(x + 8 * k)},{f1(y - 7 * k)}', GREEN, 2.4)
    return line(f'M{f1(x - 6 * k)},{f1(y - 6 * k)} L{f1(x + 6 * k)},{f1(y + 6 * k)} M{f1(x + 6 * k)},{f1(y - 6 * k)} L{f1(x - 6 * k)},{f1(y + 6 * k)}', RED, 2.4)


def g(body, x, y, k=1.0):
    return f'<g transform="translate({f1(x)} {f1(y)}) scale({k})">{body}</g>'


# ---------- dress forms: a body from the neck to the top of the thighs, seen from the front
SHAPES = {
    # half widths: shoulder, bust, waist, hips, thigh; waist height; square or round shoulders
    'hourglass': dict(sh=40, bu=41, wa=26, hi=43, th=37, wy=100, sq=True),
    'eight':     dict(sh=39, bu=42, wa=26, hi=43, th=37, wy=100, sq=False),
    'vase':      dict(sh=38, bu=39, wa=29, hi=40, th=31, wy=110, sq=True),
    'triangle':  dict(sh=33, bu=35, wa=28, hi=45, th=39, wy=100, sq=True),
    'inverted':  dict(sh=47, bu=43, wa=32, hi=36, th=30, wy=100, sq=True),
    'rectangle': dict(sh=39, bu=38, wa=34, hi=39, th=33, wy=100, sq=True),
    'straight':  dict(sh=39, bu=37, wa=32, hi=38, th=32, wy=100, sq=True, hard=True),
    'softcurve': dict(sh=39, bu=39, wa=29, hi=41, th=35, wy=100, sq=False),
    'curvy':     dict(sh=40, bu=42, wa=27, hi=43, th=37, wy=100, sq=False),
    'bottom':    dict(sh=36, bu=37, wa=28, hi=45, th=40, wy=100, sq=False),
}


def form_half(s):
    sh, bu, wa, hi, th, wy = s['sh'], s['bu'], s['wa'], s['hi'], s['th'], s['wy']
    c = ('c',) if s.get('hard') else ()
    shoulder = (sh, 26, 'c') if s['sq'] else (sh - 2, 25)
    mid = [(sh * .62, 17, 'c')] if s['sq'] else [(sh * .5, 14), (sh * .8, 18.5)]
    return [(0, -12, 'c'), (8, -12, 'c'), (8, 6), *mid, shoulder, (sh - 3, 40), (bu, 62), (bu - 5, 80, *c), (wa, wy, *c),
            (wa + (hi - wa) * .65, wy + 22), (hi, wy + 46, *c), (th, 200, 'c'), (0, 200, 'c')]


def form(kind, fill=FORM):
    return shape(mirror(form_half(SHAPES[kind])), fill, 1.6)


def width_at(kind, y):
    "the half width of a form at height y, for drawing clothes on it"
    p = [q for q in form_half(SHAPES[kind])[2:-1]]
    for a, b in zip(p, p[1:]):
        if a[1] <= y <= b[1]:
            t = (y - a[1]) / (b[1] - a[1]); return a[0] + (b[0] - a[0]) * t
    return p[-1][0]


def stand():
    return line('M0,200 L0,236 M-26,240 L26,240', '#b9b2a8', 2)


# ---------- clothes, flat, seen from the front; the centre is x=0, the top y=0
def sleeve_long(sx, sy, ax, ay, k=1):
    return shape(mirror_pair([(sx, sy, 'c'), (sx + 16 * k, sy + 44), (sx + 20 * k, sy + 88, 'c'), (sx + 10 * k, sy + 90, 'c'), (sx + 4 * k, sy + 48), (ax, ay, 'c')]))


def mirror_pair(pts):
    "the same shape on both sides; returns the right one, the caller draws both with both()"
    return pts


def both(pts, fill=CLOTH, w=1.6):
    return shape(pts, fill, w) + shape([(-p[0], p[1], *p[2:]) for p in pts], fill, w)


def wrapdress():
    b = both([(27, 4, 'c'), (44, 20, 'c'), (36, 30, 'c'), (29, 22, 'c')])
    b += shape(mirror([(0, 46, 'c'), (13, 0, 'c'), (27, 4, 'c'), (29, 22, 'c'), (31, 36), (23, 56, 'c'), (31, 80), (50, 148, 'c'), (0, 151, 'c')]))
    b += line('M-13,0 C-6,22 6,40 22,56') + line('M-23,56 L23,56', INK, 1)
    b += shape([(22, 56), (30, 50), (32, 60)], CLOTH2, 1.2) + line('M23,58 C28,70 30,80 27,92 M23,58 C25,70 22,82 18,90', INK, 1.2)
    return b


def sheath():
    b = shape(mirror([(0, 12), (12, 0, 'c'), (24, 3, 'c'), (26, 22, 'c'), (29, 36), (22, 56), (29, 84), (27, 140, 'c'), (0, 141, 'c')]))
    return b + line('M-12,44 L-11,70 M12,44 L11,70 M-11,74 L-12,100 M11,74 L12,100', INK, 1)


def pencil(length=110):
    b = shape(mirror([(0, 8, 'c'), (26, 8, 'c'), (32, 40), (29, length, 'c'), (0, length, 'c')]))
    b += shape(mirror([(0, 0, 'c'), (26, 0, 'c'), (26, 8, 'c'), (0, 8, 'c')]), CLOTH2)
    return b + line(f'M-13,8 L-13,30 M13,8 L13,30 M0,{length - 22} L0,{length}', INK, 1)


def cardigan():
    b = both([(28, 5, 'c'), (44, 48), (48, 92, 'c'), (38, 94, 'c'), (33, 52), (29, 26, 'c')])
    b += shape(mirror([(0, 62, 'c'), (12, 0, 'c'), (28, 5, 'c'), (29, 26, 'c'), (31, 50), (29, 95, 'c'), (0, 95, 'c')]))
    b += line('M-29,86 L29,86', INK, 1) + ''.join(f'<circle cx="0" cy="{y}" r="2" fill="{INK}"/>' for y in (68, 77))
    return b


def jacket():
    b = both([(27, 4, 'c'), (43, 46), (46, 88, 'c'), (36, 90, 'c'), (32, 50), (29, 24, 'c')])
    b += shape(mirror([(0, 48, 'c'), (11, 0, 'c'), (27, 4, 'c'), (29, 24, 'c'), (31, 38), (24, 58), (31, 80), (30, 92, 'c'), (0, 96, 'c')]))
    b += line('M-11,0 L-18,22 L-12,26 L0,48 L12,26 L18,22 L11,0', INK, 1.2) + line('M-17,46 C-15,60 -16,72 -19,86 M17,46 C15,60 16,72 19,86', INK, 1)
    return b + ''.join(f'<circle cx="2" cy="{y}" r="2.2" fill="{INK}"/>' for y in (58, 72))


def coat():
    b = both([(28, 4, 'c'), (44, 48), (47, 92, 'c'), (37, 94, 'c'), (33, 52), (30, 24, 'c')])
    b += shape(mirror([(0, 40, 'c'), (12, 0, 'c'), (28, 4, 'c'), (30, 24, 'c'), (31, 38), (24, 56, 'c'), (34, 90), (42, 150, 'c'), (0, 150, 'c')]))
    b += shape(mirror([(0, 52, 'c'), (25, 52, 'c'), (25, 60, 'c'), (0, 60, 'c')]), CLOTH2, 1.2)
    return b + line('M-12,0 L-16,20 L0,40 L16,20 L12,0', INK, 1.2) + ''.join(f'<circle cx="{x}" cy="{y}" r="2" fill="{INK}"/>' for x in (-8, 8) for y in (74, 96))


def fitflare():
    b = line('M-14,24 L-12,0 M14,24 L12,0', INK, 1.4)
    b += shape(mirror([(0, 32, 'c'), (8, 22), (18, 22), (24, 26, 'c'), (25, 54, 'c'), (52, 146, 'c'), (0, 150, 'c')]))
    return b + line('M-25,54 L25,54', INK, 1) + line('M-10,54 L-16,149 M10,54 L16,149 M-19,54 L-35,148 M19,54 L35,148', INK, 1)


def curvejacket():
    b = both([(27, 4, 'c'), (43, 46), (46, 88, 'c'), (36, 90, 'c'), (32, 50), (29, 24, 'c')])
    b += shape(mirror([(0, 34, 'c'), (10, 0, 'c'), (27, 4, 'c'), (29, 24, 'c'), (31, 38), (25, 56), (32, 78), (22, 92), (0, 84, 'c')]))
    return b + line('M-10,0 C-12,14 -10,26 0,34 C10,26 12,14 10,0', INK, 1.2) + line('M-15,8 C-17,30 -12,52 -16,86 M15,8 C17,30 12,52 16,86', INK, 1)


def flareskirt():
    b = shape(mirror([(0, 8, 'c'), (25, 8, 'c'), (31, 34), (48, 104, 'c'), (0, 106, 'c')]))
    b += shape(mirror([(0, 0, 'c'), (25, 0, 'c'), (25, 8, 'c'), (0, 8, 'c')]), CLOTH2)
    return b + line('M-9,8 L-16,105 M9,8 L16,105', INK, 1)


def puffblouse():
    b = both([(24, 4, 'c'), (30, -2), (41, 8), (42, 22, 'c'), (32, 27, 'c'), (27, 22, 'c')])
    b += shape(mirror([(0, 10), (11, 0, 'c'), (24, 4, 'c'), (27, 22, 'c'), (29, 38), (25, 60), (28, 74, 'c'), (0, 74, 'c')]))
    return b + line('M28,1 L29,5 M33,0 L33,4 M38,4 L37,8 M-28,1 L-29,5 M-33,0 L-33,4 M-38,4 L-37,8', INK, 1)


def crisppuff():
    b = both([(24, 4, 'c'), (24, -14, 'c'), (40, -14, 'c'), (47, 4, 'c'), (44, 22, 'c'), (32, 26, 'c'), (27, 22, 'c')])
    return b + shape(mirror([(0, 10), (11, 0, 'c'), (24, 4, 'c'), (27, 22, 'c'), (29, 38), (25, 60), (28, 74, 'c'), (0, 74, 'c')]))


def neckline(round_=True):
    corner = [(6, 22), (11, 19), (12, 14)] if round_ else [(12, 22, 'c')]
    sq = [(0, 22, 'c'), *corner, (12, 0, 'c'), (24, 2, 'c'), (27, 22, 'c'), (28, 50, 'c'), (0, 50, 'c')]
    return shape(mirror(sq))


def drapedress():
    b = both([(26, 4, 'c'), (40, 30), (44, 60, 'c'), (36, 62, 'c'), (32, 32), (28, 22, 'c')])
    b += shape(mirror([(0, 40, 'c'), (12, 0, 'c'), (26, 4, 'c'), (28, 22, 'c'), (31, 36), (23, 56, 'c'), (30, 80), (38, 130, 'c'), (0, 132, 'c')]))
    return b + line('M-12,0 C-6,20 6,36 23,56', INK, 1.2) + line('M-20,26 C-10,38 4,46 16,56 M-24,40 C-14,48 -2,54 8,57 M-23,56 L23,56', INK, .9)


def glamdress():
    b = shape(mirror([(0, 30, 'c'), (8, 22), (16, 22, 'c'), (14, 2, 'c'), (24, 4), (28, 18, 'c'), (28, 40), (21, 58), (28, 82), (24, 118), (36, 138, 'c'), (0, 140, 'c')]))
    b += line('M-24,118 L24,118', INK, .9)
    return b + ''.join(line(f'M{x},{139 - abs(x) * .05} q4,5 8,0', INK, .9) for x in range(-34, 34, 8))


def boxytop():
    return shape(mirror([(0, 10), (12, 0, 'c'), (32, 4, 'c'), (48, 26, 'c'), (38, 32, 'c'), (37, 82, 'c'), (0, 82, 'c')]))


def pleatskirt():
    b = shape(mirror([(0, 8, 'c'), (26, 8, 'c'), (33, 40), (47, 110, 'c'), (0, 112, 'c')]))
    b += shape(mirror([(0, 0, 'c'), (26, 0, 'c'), (26, 8, 'c'), (0, 8, 'c')]), CLOTH2)
    for x in (-18, -6, 6, 18):
        b += line(f'M{x},8 L{x * 1.05},40', BLUE, 1.2, '3 2') + line(f'M{x * 1.05},40 L{x * 1.6},110', INK, 1)
    return b


def swatch(drape):
    if drape:
        return shape([(0, 0, 'c'), (70, 0, 'c'), (78, 40), (70, 80), (82, 120, 'c'), (4, 124, 'c'), (-6, 84), (4, 44)], CLOTH) + line('M20,4 C14,50 26,80 18,122 M44,2 C52,44 38,86 48,122', INK, .9)
    return shape([(0, 0, 'c'), (78, 0, 'c'), (78, 70, 'c'), (90, 122, 'c'), (-10, 122, 'c'), (0, 70, 'c')], CLOTH) + line('M0,70 L78,70', INK, .9)


# ---------- the slides
@drawing
def bk_ffit(L):
    bust, waist, hips, gap1, gap2, you, num = pick(L, ('Bust', 'Seno', 'Brust'), ('Waist', 'Vita', 'Taille'), ('Hips', 'Fianchi', 'Hüfte'),
        ('hips − bust: 6 cm', 'fianchi − seno: 6 cm', 'Hüfte − Brust: 6 cm'), ('hips − waist: 26 cm', 'fianchi − vita: 26 cm', 'Hüfte − Taille: 26 cm'),
        ('You: hourglass', 'Tu: clessidra', 'Du: Sanduhr'), ('limit 9|minimum 25', 'limite 9|minimo 25', 'Grenze 9|Minimum 25'))
    k = 1.55; X, Y = 190, 40
    b = g(form('hourglass') + stand(), X, Y, k)
    for y, w, n in ((62, 41, bust), (100, 26, waist), (146, 43, hips)):
        yy = Y + y * k
        b += line(f'M{f1(X - w * k)},{f1(yy)} C{f1(X - w * k * .4)},{f1(yy + 9)} {f1(X + w * k * .4)},{f1(yy + 9)} {f1(X + w * k)},{f1(yy)}', BLUE, 1.8, '6 4')
        b += lead(X + w * k + 4, yy, 330, yy) + label(338, yy + 5, n, anchor='start')
    lim = num.split('|')
    b += label(338, 330, gap1, lim[0], 'start', RED, 15) + label(338, 384, gap2, lim[1], 'start', RED, 15)
    b += label(X, 440, you)
    return svg(600, 456, b, {'en': 'FFIT: three girths', 'it': 'FFIT: tre circonferenze', 'de': 'FFIT: drei Umfänge'}[L])


@drawing
def bk_trinny(L):
    hg, va, you, sub_hg, sub_va, card, dress, skirt, jack, coat_ = pick(L, ('Hourglass', 'Hourglass', 'Hourglass'), ('Vase', 'Vase', 'Vase'), ('you', 'tu', 'du'),
        ('short waist,|full hips and thighs', 'vita corta,|fianchi e cosce pieni', 'kurze Taille,|volle Hüfte und Schenkel'),
        ('longer waist,|slim thighs', 'vita più lunga,|cosce sottili', 'längere Taille,|schlanke Schenkel'),
        ('Deep V|cardigan', 'Cardigan|a V', 'Cardigan,|tiefer V'), ('Fitted|dress', 'Abito|aderente', 'Figurnahes|Kleid'),
        ('Pencil|skirt', 'Gonna|a tubino', 'Bleistift-|rock'), ('Two-button|jacket', 'Giacca|a 2 bottoni', 'Blazer,|2 Knöpfe'),
        ('Coat, nipped|waist', 'Cappotto|sciancrato', 'Taillierter|Mantel'))
    b = g(form('hourglass'), 90, 24, .82) + label(90, 216, f'{hg} ({you})', sub_hg)
    b += g(form('vase'), 250, 24, .82) + label(250, 216, va, sub_va)
    items = [(cardigan(), card, 1.0), (sheath(), dress, .82), (pencil(), skirt, .95), (jacket(), jack, 1.0), (coat(), coat_, .78)]
    for i, (body, name, k) in enumerate(items):
        x = 64 + i * 128
        b += g(body, x, 270, k) + label(x, 428, name, size=14)
    b += line('M380,30 L380,200', '#e4e0e8', 1) + label(500, 60, {'en': 'Key pieces', 'it': 'Capi chiave', 'de': 'Schlüsselteile'}[L], anchor='middle', c=SUB, size=15)
    b += label(500, 84, '', {'en': 'shown in the book|p. 61–73', 'it': 'nel libro|p. 61–73', 'de': 'im Buch|S. 61–73'}[L])
    return svg(640, 460, b, {'en': 'Hourglass, Vase and key pieces', 'it': 'Clessidra, Vaso e capi chiave', 'de': 'Sanduhr, Vase und Schlüsselteile'}[L])


@drawing
def bk_pooser(L):
    st, sc, cu, you, jk, sk, s1, s2 = pick(L, ('Straight', 'Dritta', 'Gerade'), ('Soft-curved', 'Curva morbida', 'Weich rund'), ('Curved', 'Curva', 'Rund'), ('you', 'tu', 'du'),
        ('Rounded lapels', 'Revers rotondi', 'Runde Revers'), ('Soft flare', 'Svasata morbida', 'Weich ausgestellt'),
        ('curved seams', 'cuciture curve', 'runde Nähte'), ('no stiff pleats', 'niente pieghe rigide', 'keine steifen Falten'))
    a1, a2 = {'en': ('straighter', 'rounder'), 'it': ('più dritta', 'più rotonda'), 'de': ('gerader', 'runder')}[L]
    b = ''
    for i, (k, n) in enumerate((('straight', st), ('softcurve', sc), ('curvy', cu))):
        x = 100 + i * 180
        b += g(form(k), x, 20, .8) + label(x, 210, n + (f' ({you})' if k == 'curvy' else ''), c=RED if k == 'curvy' else TXT)
    b += darrow(60, 236, 500, 236, SUB, 1.2) + label(60, 258, a1, anchor='start', c=SUB, size=14) + label(500, 258, a2, anchor='end', c=SUB, size=14)
    b += g(curvejacket(), 170, 290, 1.2) + label(170, 420, jk, s1)
    b += g(flareskirt(), 420, 296, 1.05) + label(420, 420, sk, s2)
    return svg(580, 470, b, {'en': 'From straight to curved', 'it': 'Da dritta a curva', 'de': 'Von gerade bis rund'}[L])


@drawing
def bk_pooser85(L):
    book, you_, wide, same, sqn, rnd, crisp, soft = pick(L, ('The book’s ideal', 'L’ideale del libro', 'Ideal im Buch'), ('You', 'Tu', 'Du'),
        ('shoulders 4–5 cm wider', 'spalle 4–5 cm più larghe', 'Schultern 4–5 cm breiter'), ('shoulders ≈ hips:|a soft pad', 'spalle ≈ fianchi:|spallina morbida', 'Schultern ≈ Hüfte:|weiches Polster'),
        ('square neck', 'scollo quadrato', 'eckiger|Ausschnitt'), ('corners rounded', 'angoli|arrotondati', 'Ecken|abgerundet'),
        ('crisp puff', 'sbuffo rigido', 'steife|Puffärmel'), ('soft gathers', 'arricciatura|morbida', 'weich|gekräuselt'))
    b = ''
    for x, kind, n, s in ((150, 'inverted', book, wide), (410, 'curvy', you_, same)):
        b += g(form(kind), x, 24, .8)
        sh = SHAPES[kind]['sh'] * .8; hi = SHAPES[kind]['hi'] * .8; ys = 24 + 26 * .8; yh = 24 + 146 * .8
        b += darrow(x - sh, ys - 12, x + sh, ys - 12, BLUE, 1.2) + darrow(x - hi, yh + 14, x + hi, yh + 14, BLUE, 1.2)
        b += label(x, 228, n, s)
    b += line('M20,276 L540,276', '#e4e0e8', 1)
    for x, body, good, n in ((75, neckline(False), False, sqn), (205, neckline(True), True, rnd), (345, crisppuff(), False, crisp), (475, puffblouse(), True, soft)):
        b += g(body, x, 310 if 'neck' in n or x < 300 else 312, 1.0 if x < 300 else .85) + ok(x, 388, good) + label(x, 418, n, size=14)
    return svg(560, 470, b, {'en': 'Shoulders, necks and sleeves', 'it': 'Spalle, scolli e maniche', 'de': 'Schultern, Ausschnitte und Ärmel'}[L])


@drawing
def bk_mathis(L):
    fe, hg, you, r1, r2, ang, dr, ds = pick(L, ('Figure-eight', 'A otto', 'Acht'), ('Hourglass', 'Clessidra', 'Sanduhr'), ('you', 'tu', 'du'),
        ('rounded shoulders', 'spalle arrotondate', 'runde Schultern'), ('square shoulders', 'spalle squadrate', 'eckige Schultern'),
        ('about 24°', 'circa 24°', 'etwa 24°'), ('Moulded: fabric that drapes', 'Modellata: stoffa che cade morbida', 'Modelliert: fließender Stoff'),
        ('soft folds, a marked waist', 'pieghe morbide, vita segnata', 'weiche Falten, betonte Taille'))
    b = g(form('eight'), 100, 40, 1.0) + label(100, 280, f'{fe} ({you})', r1, c=RED)
    b += g(form('hourglass'), 260, 40, 1.0) + label(260, 280, hg, r2)
    # the slope of the shoulder, on yours
    x0, y0 = 108, 46; a = math.radians(24)
    b += line(f'M{x0},{y0} L{x0 + 62},{y0}', RED, 1, '3 3')
    b += line(f'M{x0 + 40},{y0} A40,40 0 0 1 {f1(x0 + 40 * math.cos(a))},{f1(y0 + 40 * math.sin(a))}', RED, 1.2) + label(x0 + 66, y0 + 2, ang, anchor='start', c=RED, size=14)
    b += line('M350,24 L350,316', '#e4e0e8', 1) + g(drapedress(), 450, 40, 1.4) + label(450, 262, dr, ds, size=15)
    return svg(580, 330, b, {'en': 'Figure-eight or hourglass', 'it': 'A otto o clessidra', 'de': 'Acht oder Sanduhr'}[L])


@drawing
def bk_kibbe(L):
    sc, tr, s1, s2, n2, n3, n4 = pick(L, ('Soft Classic', 'Soft Classic', 'Soft Classic'), ('Theatrical Romantic', 'Theatrical Romantic', 'Theatrical Romantic'),
        ('soft lines, light drape,|a marked waist', 'linee morbide, drappeggio|leggero, vita segnata', 'weiche Linien, leichter|Fall, betonte Taille'),
        ('a true hourglass:|lace, a fitted line', 'clessidra vera:|pizzo, linea aderente', 'echte Sanduhr:|Spitze, figurnah'),
        ('rounded|shoulder', 'spalla|arrotondata', 'runde|Schulter'), ('sweetheart|neck', 'scollo|a cuore', 'Herz-|ausschnitt'), ('lace hem', 'orlo in pizzo', 'Spitzensaum'))
    k = 1.75
    b = g(drapedress(), 120, 24, k) + label(120, 284, sc, s1)
    b += g(glamdress(), 340, 24, k) + label(340, 284, tr, s2)
    b += lead(340 + 26 * k, 24 + 6 * k, 440, 40) + label(446, 44, n2, anchor='start', size=14)
    b += lead(340 + 4 * k, 24 + 26 * k, 440, 116) + label(446, 120, n3, anchor='start', size=14)
    b += lead(340 + 36 * k, 24 + 134 * k, 440, 250) + label(446, 254, n4, anchor='start', size=14)
    return svg(560, 340, b, {'en': 'Soft Classic and Theatrical Romantic', 'it': 'Soft Classic e Theatrical Romantic', 'de': 'Soft Classic und Theatrical Romantic'}[L])


@drawing
def bk_kelly(L):
    cu, bb, you, wd, tie, sk, knee, s3 = pick(L, ('Curvy', 'Curvy', 'Curvy'), ('Bigger on|the Bottom', 'Bigger on|the Bottom', 'Bigger on|the Bottom'), ('you', 'tu', 'du'),
        ('Wrap dress in jersey', 'Abito a portafoglio|in jersey', 'Wickelkleid|aus Jersey'), ('tied between the ribs|and the waist', 'legato tra costole|e vita', 'gebunden zwischen|Rippen und Taille'),
        ('Straight skirt', 'Gonna dritta', 'Gerader Rock'), ('to the middle|of the knee', 'fino a metà|ginocchio', 'bis zur Mitte|des Knies'), ('second guess', 'seconda ipotesi', 'zweite Wahl'))
    b = g(form('curvy'), 70, 24, .62) + label(70, 166, cu, you, c=RED, size=15)
    b += g(form('bottom'), 70, 236, .62) + label(70, 378, bb, s3, size=15)
    b += line('M150,20 L150,440', '#e4e0e8', 1)
    b += g(wrapdress(), 270, 30, 1.55) + label(270, 290, wd, tie)
    b += g(pencil(118), 470, 40, 1.45)
    yk = 40 + 100 * 1.45
    b += line(f'M418,{f1(yk)} L522,{f1(yk)}', BLUE, 1.4, '5 4') + label(470, 290, sk, knee)
    return svg(560, 460, b, {'en': 'Curvy: the wrap dress and the straight skirt', 'it': 'Curvy: abito a portafoglio e gonna dritta', 'de': 'Curvy: Wickelkleid und gerader Rock'}[L])


@drawing
def bk_palmer(L):
    names = pick(L, ('Hourglass', 'Clessidra', 'Sanduhr'), ('Triangle', 'Triangolo', 'Dreieck'), ('Inverted triangle', 'Triangolo rovesciato', 'Umgekehrtes Dreieck'), ('Rectangle', 'Rettangolo', 'Rechteck'))
    you, maybe, s1 = pick(L, ('you', 'tu', 'du'), ('perhaps, slightly', 'forse, un po’', 'vielleicht, leicht'), ('shoulders = hips,|waist 25 cm smaller', 'spalle = fianchi,|vita 25 cm più stretta', 'Schultern = Hüfte,|Taille 25 cm schmaler'))
    b = ''
    for i, (k, n) in enumerate(zip(('hourglass', 'triangle', 'inverted', 'rectangle'), names)):
        x = 80 + i * 150; sh = SHAPES[k]['sh'] * .9; hi = SHAPES[k]['hi'] * .9
        b += g(form(k), x, 34, .9)
        b += line(f'M{f1(x - sh)},{34 + 26 * .9 - 10} L{f1(x - sh)},{34 + 146 * .9 + 10} M{f1(x + sh)},{34 + 26 * .9 - 10} L{f1(x + sh)},{34 + 146 * .9 + 10}', BLUE, 1, '4 4')
        sub = s1 if i == 0 else (maybe if i == 1 else None)
        b += label(x, 252, n + (f' ({you})' if i == 0 else ''), sub, c=RED if i == 0 else TXT, size=15)
    return svg(600, 300, b, {'en': 'Four shapes', 'it': 'Quattro forme', 'de': 'Vier Formen'}[L])


@drawing
def bk_gunn(L):
    yes, no, band, s1, s2 = pick(L, ('Ends above the hips', 'Finisce sopra i fianchi', 'Endet über der Hüfte'), ('Ends at the widest part', 'Finisce nel punto più largo', 'Endet an der breitesten Stelle'),
        ('15–21 cm below the waist', '15–21 cm sotto la vita', '15–21 cm unter der Taille'), ('smooth over the seat', 'liscio sul sedere', 'glatt über dem Po'), ('the eye stops here', 'l’occhio si ferma qui', 'der Blick bleibt hier hängen'))
    b = ''
    for x, end, good in ((120, 112, True), (340, 140, False)):
        k = 1.25; top = 30
        hw = lambda y: width_at('hourglass', y) + 2
        band_ = f'<rect x="{-hw(128)}" y="128" width="{2 * hw(128)}" height="24" fill="{BAND}" opacity=".9"/>'
        pts = [(0, 20), (11, 9, 'c'), (34, 22, 'c'), (46, 38, 'c'), (39, 46, 'c'), (hw(54), 54), (hw(80), 80), (hw(100), 100)] + [(hw(y), y) for y in range(110, end, 10)] + [(hw(end), end, 'c'), (0, end, 'c')]
        b += g(form('hourglass') + band_ + shape(mirror(pts), CLOTH, 1.6), x, top, k)
        b += ok(x + 70, top + end * k, good, 1.2) + label(x, 330, yes if good else no, s1 if good else s2, c=GREEN if good else RED, size=15)
    b += lead(340 + 56 * 1.25, 30 + 140 * 1.25, 470, 205) + label(474, 209, '', band.replace(' below', '|below').replace(' sotto', '|sotto').replace(' unter', '|unter'), 'start')
    return svg(640, 380, b, {'en': 'Where a top ends', 'it': 'Dove finisce un capo sopra', 'de': 'Wo ein Oberteil endet'}[L])


@drawing
def bk_rees(L):
    top, sk, det, main, acc, neu, f1_ = pick(L, ('Fitted top', 'Top aderente', 'Figurnahes Oberteil'), ('Skirt that moves', 'Gonna che si muove', 'Rock, der schwingt'),
        ('One romantic detail', 'Un dettaglio romantico', 'Ein romantisches Detail'), ('3 main', '3 principali', '3 Haupt'), ('4 accents', '4 accenti', '4 Akzente'), ('2 neutrals', '2 neutri', '2 neutrale'),
        ('An outfit formula', 'Una formula', 'Eine Formel'))
    b = g(shape(mirror([(0, 10), (12, 0, 'c'), (24, 3, 'c'), (26, 22, 'c'), (29, 36), (22, 56), (25, 66, 'c'), (0, 66, 'c')])), 90, 50, 1.3) + label(90, 190, top, size=15)
    b += label(170, 110, '+', size=26, c=SUB) + g(flareskirt(), 260, 46, 1.05) + label(260, 190, sk, size=15)
    b += label(350, 110, '+', size=26, c=SUB) + g(puffblouse(), 440, 50, 1.2) + label(440, 190, det, size=15)
    b += label(260, 24, f1_, c=SUB, size=14)
    x = 60
    for n, lab in ((3, main), (4, acc), (2, neu)):
        x0 = x
        for i in range(n):
            b += f'<circle cx="{x + 14}" cy="232" r="14" fill="none" stroke="{INK}" stroke-width="1.4"/>'; x += 36
        b += label((x0 + x - 8) / 2, 272, lab, size=14); x += 30
    return svg(540, 290, b, {'en': 'A formula and nine colours', 'it': 'Una formula e nove colori', 'de': 'Eine Formel und neun Farben'}[L])


@drawing
def bk_aldrich(L):
    back, front, nape, fsw, bust, waist, cf, cb = pick(L, ('Back', 'Dietro', 'Rücken'), ('Front', 'Davanti', 'Vorne'),
        ('Nape to waist', 'Nuca–vita', 'Nacken–Taille'), ('Front shoulder to waist', 'Spalla davanti–vita', 'Schulter vorne–Taille'),
        ('Bust line: bust + 10 cm', 'Linea del seno: seno + 10 cm', 'Brustlinie: Brust + 10 cm'), ('Waist: tie a string first', 'Vita: prima lega un filo', 'Taille: erst eine Schnur binden'),
        ('centre back', 'centro dietro', 'hintere Mitte'), ('centre front', 'centro davanti', 'vordere Mitte'))
    P = '#f7f3ec'
    # the close-fitting bodice block: back on the left (centre back at its left edge), front on the right (centre front at its right edge)
    bk = [(60, 52, 'c'), (64, 40), (88, 34, 'c'), (170, 50, 'c'), (168, 92), (174, 126), (190, 140, 'c'), (186, 250, 'c'), (60, 250, 'c')]
    fr = [(420, 62, 'c'), (412, 44), (392, 34, 'c'), (316, 50, 'c'), (314, 96), (306, 126), (290, 142, 'c'), (294, 262, 'c'), (420, 262, 'c')]
    b = shape(bk, P, 1.8) + shape(fr, P, 1.8)
    b += line('M110,250 L118,190 L126,250 M368,262 L360,180 L352,262 M290,150 L356,170 L292,182', INK, 1.1)
    b += line('M60,150 L190,150 M290,170 L420,170', BLUE, 1.6, '6 4') + line('M60,250 L186,250 M294,262 L420,262', INK, 3)
    b += darrow(44, 52, 44, 250, RED) + darrow(356, 44, 362, 262, RED)
    b += label(125, 290, back, cb) + label(355, 290, front, cf)
    # the key, under the drawing
    for i, (c, w, txt) in enumerate(((RED, 1.6, nape + ' · ' + fsw), (BLUE, 1.6, bust), (INK, 3, waist))):
        y = 352 + i * 30
        b += line(f'M40,{y - 5} L76,{y - 5}', c, w, '6 4' if c == BLUE else None) + label(88, y, txt, anchor='start', size=15)
    return svg(470, 440, b, {'en': 'The bodice block and its measurements', 'it': 'Il corpetto base e le sue misure', 'de': 'Der Grundschnitt und seine Maße'}[L])


@drawing
def bk_agree(L):
    a, bq, c, d, s1, s2, s3, s4 = pick(L, ('Wrap dress', 'Abito a|portafoglio', 'Wickelkleid'), ('Short shaped|jacket', 'Giacca corta|sciancrata', 'Kurze taillierte|Jacke'),
        ('Fitted top,|full skirt', 'Corpetto aderente,|gonna ampia', 'Figurnahes Oberteil,|weiter Rock'), ('Loose and boxy', 'Largo e|squadrato', 'Weit und kastig'),
        ('shows the waist', 'mostra la vita', 'zeigt die Taille'), ('ends at the waist|or top of the hip', 'finisce in vita|o sopra il fianco', 'endet an der Taille|oder Hüftoberkante'),
        ('follows the curves', 'segue le curve', 'folgt den Kurven'), ('hides the waist', 'nasconde la vita', 'versteckt die Taille'))
    b = ''
    items = [(wrapdress(), a, s1, True, 1.15), (jacket().replace('96', '76').replace('92', '72'), bq, s2, True, 1.2), (fitflare(), c, s3, True, 1.15), (boxytop(), d, s4, False, 1.3)]
    for i, (body, n, s, good, k) in enumerate(items):
        x = 90 + i * 170
        b += g(body, x, 40, k) + ok(x, 228, good) + label(x, 262, n, s, size=15)
    return svg(680, 320, b, {'en': 'Where the books agree', 'it': 'Dove i libri sono d’accordo', 'de': 'Wo die Bücher übereinstimmen'}[L])


def boxyjacket():
    b = both([(30, 4, 'c'), (44, 44), (46, 80, 'c'), (37, 82, 'c'), (35, 40), (33, 22, 'c')])
    b += shape(mirror([(0, 44, 'c'), (12, 0, 'c'), (30, 4, 'c'), (33, 22, 'c'), (34, 72, 'c'), (0, 72, 'c')]))
    b += shape(mirror([(0, 50, 'c'), (34, 50, 'c'), (34, 57, 'c'), (0, 57, 'c')]), CLOTH2, 1.2)
    return b + line('M-12,0 L-15,18 L0,44 L15,18 L12,0', INK, 1.2) + ''.join(f'<circle cx="2" cy="{y}" r="2" fill="{INK}"/>' for y in (26, 38, 64))


def easyskirt(length=110):
    b = shape(mirror([(0, 8, 'c'), (28, 8, 'c'), (35, 40), (35, length, 'c'), (0, length, 'c')]))
    b += shape(mirror([(0, 0, 'c'), (28, 0, 'c'), (28, 8, 'c'), (0, 8, 'c')]), CLOTH2)
    return b + line(f'M-14,8 L-14,26 M14,8 L14,26', INK, 1)


@drawing
def bk_differ(L):
    dr, ho, s1, s2, bj, s3, pf, s4 = pick(L, ('Drapes', 'Cade morbida', 'Fließt'), ('Holds its shape', 'Tiene la forma', 'Hält die Form'),
        ('Pooser, Mathis & Connor,|Kibbe', 'Pooser, Mathis & Connor,|Kibbe', 'Pooser, Mathis & Connor,|Kibbe'), ('Trinny & Susannah,|Kelly & London', 'Trinny & Susannah,|Kelly & London', 'Trinny & Susannah,|Kelly & London'),
        ('Short boxy jacket,|belted', 'Giacca corta squadrata,|con cintura', 'Kurze kastige Jacke,|mit Gürtel'), ('only Kelly & London', 'solo Kelly & London', 'nur Kelly & London'),
        ('Small soft puffs', 'Piccoli sbuffi|morbidi', 'Kleine weiche|Puffärmel'), ('our reading', 'nostra lettura', 'unsere Lesart'))
    b = g(swatch(True), 90, 20, 1.0) + label(130, 172, dr, s1)
    b += g(swatch(False), 330, 20, 1.0) + label(370, 172, ho, s2)
    b += line('M20,232 L500,232', '#e4e0e8', 1)
    b += g(boxyjacket(), 130, 260, 1.3) + label(130, 396, bj, s3)
    b += g(puffblouse(), 370, 272, 1.3) + label(370, 396, pf, s4)
    return svg(520, 460, b, {'en': 'Fabrics and shapes', 'it': 'Tessuti e forme', 'de': 'Stoffe und Formen'}[L])

@drawing
def bk_differ2(L):
    pk, s3, pc, s4, ez, s5 = pick(L, ('Pleats that open|below the seat', 'Pieghe che si aprono|sotto il sedere', 'Falten, die unter|dem Po aufgehen'), ('sewn down over the seat (blue)', 'cucite sul sedere (in blu)', 'über dem Po abgesteppt (blau)'),
        ('Pencil skirt', 'Gonna a tubino', 'Bleistiftrock'), ('fitted, to the middle|of the knee', 'aderente, fino a metà|ginocchio', 'figurnah, bis zur|Mitte des Knies'),
        ('Light, not tight', 'Leggera, non stretta', 'Leicht, nicht eng'), ('Kibbe, Soft Classic;|Pooser: elegantly loose', 'Kibbe, Soft Classic;|Pooser: morbida ed elegante', 'Kibbe, Soft Classic;|Pooser: elegant locker'))
    b = g(pleatskirt(), 110, 30, 1.4) + label(110, 214, pk, s3, size=15)
    b += line('M230,24 L230,270', '#e4e0e8', 1)
    b += g(pencil(118), 330, 30, 1.35) + label(330, 214, pc, s4, size=15)
    b += g(easyskirt(118), 500, 30, 1.35) + label(500, 214, ez, s5, size=15)
    return svg(600, 280, b, {'en': 'Pleats, ease, skirts', 'it': 'Pieghe, agio, gonne', 'de': 'Falten, Weite, Röcke'}[L])


@drawing
def bk_open(L):
    hb, nw, ht, s1, s2, s3, fr, bk = pick(L, ('1 High bust', '1 Sopra il seno', '1 Oberbrust'), ('2 Nape to waist', '2 Nuca–vita', '2 Nacken–Taille'), ('3 Height', '3 Altezza', '3 Größe'),
        ('under the arms, above the bust', 'sotto le ascelle, sopra il seno', 'unter den Armen, über der Brust'), ('neck bone to a string at the waist', 'dall’osso del collo al filo in vita', 'vom Nackenwirbel bis zur Schnur'),
        ('barefoot, against a wall', 'scalza, contro il muro', 'barfuß, an der Wand'), ('Front', 'Davanti', 'Vorne'), ('Back', 'Dietro', 'Rücken'))
    k = 1.2
    b = g(form('hourglass'), 140, 30, k) + g(form('hourglass'), 380, 30, k)
    y1 = 30 + 40 * k
    b += line(f'M{f1(140 - 37 * k)},{f1(y1)} C{f1(140 - 14 * k)},{f1(y1 + 8)} {f1(140 + 14 * k)},{f1(y1 + 8)} {f1(140 + 37 * k)},{f1(y1)}', BLUE, 2)
    b += darrow(380, 30 - 6, 380, 30 + 100 * k, RED) + line(f'M{f1(380 - 27 * k)},{f1(30 + 100 * k)} L{f1(380 + 27 * k)},{f1(30 + 100 * k)}', INK, 2)
    b += label(140, 290, fr, c=SUB, size=14) + label(380, 290, bk, c=SUB, size=14)
    b += label(40, 336, hb, s1, 'start', BLUE) + label(40, 390, nw, s2, 'start', RED)
    b += label(300, 336, ht, s3, 'start', TXT)
    return svg(520, 440, b, {'en': 'Still to measure', 'it': 'Da misurare', 'de': 'Noch zu messen'}[L])

