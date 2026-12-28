"""The adjustable wrap midi skirt in my size: the PDF of my pattern, the fabric, where each piece goes, and every sewing step,
written for a first skirt. Builds wrap-skirt/ in one language: GUIDE_LANG=en|it|de python3 wrap.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the fabric page, the piece sizes and the interfacing
table come from guidekit.py, which every pattern guide uses.

The skirt is the Vienna wrap skirt by Dressmaking Amóre, from her YouTube video "DIY adjustable wrap midi skirt + sewing
pattern". She sells the pattern; mine was drafted in my size from what the video shows. wrap-skirt/wrap_site.json holds what
the pictures need: the skirt, the pieces of the PDF's sheets, the fabric layouts a program found and the garment numbers
the text quotes. It holds no measurements. The pattern scripts and my measurements stay private: when the pattern changes,
the PDF in wrap-skirt/ and that file are copied in again.

This skirt is a half circle in one piece, too wide for fabric folded lengthways: the fabric is folded ACROSS, cut end on cut
end. So its two layouts have their own picture and table here (cm from the fold, and from the near selvedge); only the
interfacing, folded lengthways, uses guidekit's."""
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'wrap-skirt', 'wrap_site.json'))); NUM = D['nums']; B = NUM['buy']
URL = 'https://laura-guerinoni.github.io/Sewing/wrap-skirt/'
PDF = 'wrap-skirt-my-size.pdf'                                          # in wrap-skirt/, made by the private pattern script
YT = '52fHCJp-WOQ'; VIDEO = f'https://www.youtube.com/watch?v={YT}'     # her video, played on the cover by YouTube
SHOP = 'https://dressmakingamore.com/products/viennapattern'            # where she sells the pattern
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE = G.INK, G.PAP, G.ROSE, G.ROSE2, G.FAB, G.RED, G.CREAM, G.MUTE, G.FACE
SKIRT, UNDER, RS, WS, INTER = G.FAB, '#e8dfd3', G.FAB, G.WRONG, G.VLINE   # the light style (guidekit.py): the drawn skirt, its under half, right side, wrong side, interfacing
TIE = '#ddcdb9'                                                          # a tie and the bow: a pale strip with a thin outline, a little darker than the skirt
EDGE, SEW, GREY, LEAD, sew, fold = G.EDGE, G.SEW, G.GREY, G.LEAD, G.sew, G.fold
mm = G.mm; cm = G.cm; badge = G.badge
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'

W = {'en': dict(front='Front', back='Back', fold='FOLD', long='long', buy='buy {x}', half=('{w} cm', 'folded in half'), near='near selvedge', far='far selvedge',
                ends='both cut ends', ruler='cm from the fold', open_='Opened out', bring='bring this cut end onto the other', folded='Folded across', rside='right side',
                wside='wrong side', inside='right sides inside', cb='centre back', stay='stay-stitch 1.2 cm in', top='top half', under='under half', hole='buttonhole',
                bow='bow', pf='pleat fold line', meet='its line', side='towards the side', before='Before', after='After', across='sew 1 cm from the top',
                sec='Seen from the top edge', e1='fold 1 cm', e2='fold 1 cm again', e3='sew close to the inner fold', fe='front edges', band_on='right sides together',
                pin='pins every 5 cm', ext='1.5 cm past the edge', sew='sew 1.5 cm', up_='press up', end1='fold right sides together, sew', end2='turn out',
                ts='topstitch 2 mm above the seam', inside_v='inside: the edge covers the seam', i1='interfacing', i2='press 1.5 cm under', fl='fold line',
                t1='4 cm', t2='edges to the middle', t3='in half: 1 cm', t4='sew both edges', turn='turn 1 cm in', strip='one strip, opened out: one tie',
                tail='{x} past the band', tack='tack', hole2='1.5 cm, in the middle', h1='sew 1 cm from the edge', h2='fold on it, sew 2 mm in', h3='trim close',
                h4='fold again, sew', trim='trim to the paper', body='you', wrap='wraps across'),
     'it': dict(front='Davanti', back='Dietro', fold='PIEGA', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà'), near='cimosa vicina', far='cimosa lontana',
                ends='i due bordi tagliati', ruler='cm dalla piega', open_='Aperta', bring='porta questo bordo tagliato sull’altro', folded='Piegata di traverso', rside='dritto',
                wside='rovescio', inside='dritto dentro', cb='centro dietro', stay='punto di sostegno a 1,2 cm', top='metà sopra', under='metà sotto', hole='asola',
                bow='fiocco', pf='linea di piega', meet='la sua linea', side='verso il fianco', before='Prima', after='Dopo', across='cuci a 1 cm dal bordo',
                sec='Visto dal bordo in alto', e1='piega 1 cm', e2='piega ancora 1 cm', e3='cuci vicino alla piega interna', fe='bordi davanti', band_on='dritto contro dritto',
                pin='spilli ogni 5 cm', ext='1,5 cm oltre il bordo', sew='cuci a 1,5 cm', up_='stira in su', end1='piega dritto contro dritto, cuci', end2='rigira',
                ts='impuntura 2 mm sopra la cucitura', inside_v='dentro: il bordo copre la cucitura', i1='teletta', i2='stira 1,5 cm in dentro', fl='linea di piega',
                t1='4 cm', t2='bordi al centro', t3='a metà: 1 cm', t4='cuci i due bordi', turn='ripiega 1 cm', strip='una striscia aperta: un laccio',
                tail='{x} oltre il cinturino', tack='fermatura', hole2='1,5 cm, al centro', h1='cuci a 1 cm dal bordo', h2='piega lì, cuci a 2 mm', h3='rifila vicino',
                h4='piega ancora, cuci', trim='rifila come la carta', body='tu', wrap='si avvolge davanti'),
     'de': dict(front='Vorn', back='Hinten', fold='BRUCH', long='lang', buy='kauf {x}', half=('{w} cm,', 'doppelt gelegt'), near='nahe Webkante', far='ferne Webkante',
                ends='beide Schnittkanten', ruler='cm vom Bruch', open_='Offen', bring='diese Schnittkante auf die andere legen', folded='Quer gefaltet', rside='rechte Seite',
                wside='linke Seite', inside='rechte Seite innen', cb='hintere Mitte', stay='Stütznaht 1,2 cm innen', top='obere Hälfte', under='untere Hälfte', hole='Knopfloch',
                bow='Schleife', pf='Faltlinie', meet='ihre Linie', side='zur Seite hin', before='Vorher', after='Nachher', across='1 cm von oben nähen',
                sec='Von der oberen Kante gesehen', e1='1 cm umlegen', e2='nochmal 1 cm', e3='nah am inneren Bruch nähen', fe='vordere Kanten', band_on='rechts auf rechts',
                pin='alle 5 cm Nadeln', ext='1,5 cm über die Kante', sew='1,5 cm nähen', up_='nach oben bügeln', end1='rechts auf rechts falten, nähen', end2='wenden',
                ts='2 mm über der Naht steppen', inside_v='innen: die Kante deckt die Naht', i1='Einlage', i2='1,5 cm umbügeln', fl='Faltlinie',
                t1='4 cm', t2='Kanten zur Mitte', t3='halb falten: 1 cm', t4='beide Kanten nähen', turn='1 cm einschlagen', strip='ein Streifen, offen: ein Band',
                tail='{x} über den Bund', tack='Riegel', hole2='1,5 cm, in der Mitte', h1='1 cm von der Kante nähen', h2='dort falten, 2 mm innen nähen', h3='knapp abschneiden',
                h4='nochmal falten, nähen', trim='wie das Papier schneiden', body='du', wrap='legt sich vorn darüber')}[L]

def two_lines(x, y, t, fs, col=INK, w=700, anchor='middle', n=14, col2=None):
    """a caption on two lines, split at its colon or nearest its middle; one line when it has n letters or fewer.
    col2: the second line in that colour, not bold, as guidekit's label()"""
    if len(t) <= n: a, b = t, ''
    elif ': ' in t: a, b = t.split(': ', 1); a += ':'
    else:
        ws = t.split(' '); n = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(t) / 2)) if len(ws) > 1 else 1; a, b = ' '.join(ws[:n]), ' '.join(ws[n:])
    return txt(x, y, a, fs, col, w, anchor) + (txt(x, y + fs * 1.15, b, fs, col2 or col, 400 if col2 else w, anchor) if b else '')

def lead(a, b, fs):
    "a thin grey dashed leader from a label at a to the drawing at b, with a small dot at b, as guidekit's label()"
    return line([a, b], LEAD, max(.15, fs * .055), G.LEAD_D) + f'<circle cx="{b[0]:.2f}" cy="{b[1]:.2f}" r="{fs * .12:.2f}" fill="{GREY}"/>'

def strip(Q, w, fill=TIE, sw=.25, col=EDGE):
    "a narrow strip of fabric along Q, w wide (a tie, a half of the skirt seen from above): a pale fill with a thin outline"
    return line(Q, col, w) + line(Q, fill, w - 2 * sw)

def pin(p0, p1, r=1):
    "a pin from its head p0 to its point p1: a thin grey line, the head a small ring"
    return line([p0, p1], GREY, .35) + f'<circle cx="{p0[0]:.2f}" cy="{p0[1]:.2f}" r="{r}" fill="#fff" stroke="{GREY}" stroke-width=".3"/>'

# ---------- the skirt as worn, from the PDF's page 2
def skirt_svg(label, cls='pic', nums=True):
    "the skirt, front and back: the band, the tie along it, the bow at the side, the soft folds"
    V = D['views']; o = []
    for l in V['lines']:
        w, f = l['w'], l['fill']
        if f and w == .65: o.append(poly(l['p'], UNDER, EDGE, .3))            # the back, seen below the front
        elif f and w == .7: o.append(poly(l['p'], SKIRT, EDGE, .35))          # the skirt
        elif f and w == .6: o.append(poly(l['p'], SKIRT, EDGE, .3))           # the band
        elif f and w == .8: o.append(poly(l['p'], TIE, EDGE, .25))            # the bow
        elif w >= 1: o.append(strip(l['p'], .9, TIE, .2))                     # the tie
        elif w == .5: o.append(line(l['p'], EDGE, .3))                        # the front edge of the top half
        else: o.append(line(l['p'], GREY, .2 if w < .4 else .3))              # folds and pleats
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.6, INK, 600))
        elif nums: o.append(badge(t['x'], t['y'] - .3, t['t'], 2.1 if t['t'] in '23' else 2.8))
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

# ---------- piece 1 opened out: the centre back down the middle, the waist a U, the front edges at the top
SKP = D['sheets']['A'][0]; BDP, TSP = D['sheets']['B']
FX = min(q[0] for q in SKP['cut']); FY = SKP['fold'][0][0][1]; CX, CY = FX + NUM['sa_front'], FY
RC = min(math.dist(q, (CX, CY)) for q in SKP['cut'])                    # the cut edge of the waist
RW = RC + NUM['sa']                                                      # the waist seam
BW = NUM['band_w']

def TO(q, m=1): return (m * (q[1] - CY), q[0] - CX)

def _outline():
    "piece 1's outline without its fold edge, from one end of the fold round to the other"
    R_ = SKP['cut']; n = len(R_); on = [abs(q[1] - FY) < .06 for q in R_]
    i = next(j for j in range(n) if on[j] and on[(j + 1) % n]); return R_[i + 1:] + R_[:i + 1]
OL = _outline()
SKIRT_OUT = [TO(q, 1) for q in OL] + [TO(q, -1) for q in OL][::-1]
RMAX = max(math.hypot(*q) for q in SKIRT_OUT)

def ang(q, m=1):
    "a point of the sheet as an angle in the opened skirt: 0 at the right front edge, pi/2 at the centre back"
    X, Y = TO(q, m); return math.atan2(Y, X)
NOTCH = [ang(q) for q, u in SKP['notches']]                              # bp fold, bp line, side, fp line, fp fold, centre front, centre back
PF = [ang(l[0]) for l in SKP['pleat']]                                   # the pleat fold lines: back, front
PT = lambda r, a: (r * math.cos(a), r * math.sin(a))
def arc(r, a0, a1, n=48): return [PT(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
def mirror(a): return math.pi - a
def end_ang(r, y=-NUM['sa_front']): return math.asin(max(-1, min(1, y / r)))   # where a circle of radius r meets the line of the front edges

def open_skirt(o, fill=RS, pleats=False, notches=False, num=True, stay=False, edges=None, gap=None):
    "gap: (y0, y1), where the centre back line stops for words"
    o.append(poly(SKIRT_OUT, fill, EDGE, .45))
    for a, b in (((RC + .5, gap[0]), (gap[1], RMAX - .5)) if gap else ((RC + .5, RMAX - .5),)): o.append(line([(0, a), (0, b)], GREY, .25, '1.6 1.2'))
    if pleats:
        for m in (1, -1):
            for l in SKP['pleat']: o.append(line([TO(q, m) for q in l], RED, .35, '2.6 .9 .5 .9'))
            for l in SKP['meet']: o.append(line([TO(q, m) for q in l], RED, .22))
    if notches:
        for m in (1, -1):
            for q, u in SKP['notches']: a, b = TO(q, m), TO((q[0] + u[0] * 2.2, q[1] + u[1] * 2.2), m); o.append(line([a, b], EDGE, .35))
    if stay:
        o.append(sew(arc(RC + 1.2, end_ang(RC + 1.2), mirror(end_ang(RC + 1.2)), 80), sw=.5))
    # the edges a step sews, for the small skirt: blue and dashed like every sewing line once it is scaled down
    if edges == 'front':
        for m in (1, -1): o.append(line([(m * RC, -NUM['sa_front']), (m * (RMAX - 5.2), -NUM['sa_front'])], SEW, 2.4, '5 3.4'))
    if edges == 'hem':
        o.append(line([q for q in SKIRT_OUT if math.hypot(*q) > RC + 40], SEW, 2.4, '5 3.4'))
    if num: o.append(badge(0, (RC + RMAX) / 2 + 8, '1', 6))

def band_finished(o, ties=False, tacks=False, pins=False, hole=True, num=True, fs=5.2):
    "the band sewn on and folded up: it stands above the waist seam, flush with the front edges; the ties along its middle"
    r0, r1 = RW - BW, RW
    o.append(poly(arc(r1, end_ang(r1), mirror(end_ang(r1)), 90) + arc(r0, mirror(end_ang(r0)), end_ang(r0), 90), SKIRT, EDGE, .4))
    rm = RW - BW / 2; ha = NOTCH[2]                                         # the buttonhole: on the top half, at its side notch
    if hole: o.append(strip(arc(rm, ha - 1.6 / rm, ha + 1.6 / rm, 6), 1.3, '#fff', .3))
    if ties:
        for m in (1, -1):
            a0 = end_ang(rm) if m == 1 else mirror(end_ang(rm)); a1 = math.pi / 2 + (.04 if m == 1 else -.04)
            o.append(strip(arc(rm, a0, a1, 50), 1.3))
            x, y = PT(rm, a0); sx = 1 if m == 1 else -1
            tail = [(x, y), (x + sx * 2.5, y - 8), (x + sx * 1, y - 16), (x + sx * 3.5, y - 24), (x + sx * 3, y - 29)]
            o.append(strip(tail, 1.3)); o.append(line([(x + sx * 1.4, y - 32), (x + sx * 4.6, y - 32)], GREY, .35, '.9 .9'))
        x, y = PT(rm, end_ang(rm)); o.append(two_lines(x + 9, y - 26, W['tail'].format(x=cm(NUM['tail'])), fs, INK, 600, 'start'))
        o.append(badge(x + 13, y - 12, '3', 4))
    if tacks or pins:
        for m in (1, -1):
            for a in (end_ang(rm) + 2.4 / rm, PF[1], PF[0], math.pi / 2):
                a = a if m == 1 else mirror(a)
                if tacks:                                                    # a tack: a few short stitches, so blue
                    zz = [PT(rm + d, a + (.6 / rm if i % 2 else -.6 / rm)) for i, d in enumerate((-2.6, -1.3, 0, 1.3, 2.6))]
                    o.append(line(zz, SEW, .5))
                else: o.append(pin(PT(rm - 4.2, a), PT(rm + 3, a)))
    if hole:
        hx, hy = PT(rm, ha); o.append(lead((hx + 15, hy + 13), (hx + 1.5, hy + 1), fs) + txt(hx + 16, hy + 15, W['hole'], fs, INK, 600, 'start'))
        tx, ty = PT(RW + 30, .3); o.append(txt(tx, ty, W['top'], fs + .6, INK, 600))
        ux, uy = PT(RW + 30, mirror(.3)); o.append(txt(ux, uy, W['under'], fs + .6, GREY, 600))
    if num: x, y = PT(RW - BW / 2, math.pi / 2 - .3); o.append(badge(x, y, '2', 3.6))

def open_svg(label, body, zoom=False, extra_top=0):
    if zoom: x, y, w, h = -RW - 52, -44 - extra_top, 2 * RW + 104, RW + 84 + extra_top
    else: x, y, w, h = -RMAX - 3, -14 - extra_top, 2 * RMAX + 6, RMAX + 20 + extra_top
    return svg(f'{x:.1f} {y:.1f} {w:.1f} {h:.1f}', body, label)

def stay_svg(label):
    o = []; open_skirt(o, stay=True, num=False); o.append(badge(0, RW + 26, '1', 5))
    x, y = PT(RC + 1.2, math.pi / 2 + .55); o.append(lead((x - 14, y + 16), (x - 1, y + 1), 6) + two_lines(x - 15, y + 20, W['stay'], 6, INK, 600, 'end', col2=GREY))
    o.append(txt(RW + 30, RW * .55, W['rside'], 6, GREY, 600))
    return open_svg(label, ''.join(o), zoom=True)

def band_on_svg(label):
    "the band, opened out and face down, pinned along the waist: it lies over the skirt, its ends 1.5 cm past the front edges"
    o = []; open_skirt(o, notches=True, num=False, gap=(RC + 21.5, RC + 36.5))
    r0, r1 = RC, RC + 9.5; e = -NUM['sa_front'] - NUM['sa']
    o.append(poly(arc(r1, end_ang(r1, e), mirror(end_ang(r1, e)), 90) + arc(r0, mirror(end_ang(r0, e)), end_ang(r0, e), 90), WS, EDGE, .4))
    o.append(fold(arc(RC + 5.5, end_ang(RC + 5.5, e), mirror(end_ang(RC + 5.5, e)), 90), .4))
    for i in range(1, 24):
        a = end_ang(RC + 1) + (math.pi - 2 * end_ang(RC + 1)) * i / 24; o.append(pin(PT(RC + 7.5, a), PT(RC + 1.2, a)))
    x, y = PT(r1, end_ang(r1, e)); o.append(lead((x + 7, y - 12), (x + .5, y - .5), 5.2) + two_lines(x + 8, y - 22, W['ext'], 5.2, INK, 600, 'start'))
    o.append(txt(0, RC + 26, W['band_on'], 5.8, INK, 600) + txt(0, RC + 33, W['pin'], 5.2, GREY, 400))
    x, y = PT(RC + 4.8, math.pi / 2 - .3); o.append(badge(x, y, '2', 3.6)); o.append(badge(RC + 36, RC * .55, '1', 5))
    return open_svg(label, ''.join(o), zoom=True)

def ties_svg(label, tacks=False):
    o = []; open_skirt(o, fill=RS, num=False); band_finished(o, ties=True, tacks=tacks, pins=not tacks)
    o.append(badge(0, RW + 22, '1', 5))
    if tacks:
        a = PF[0]; x, y = PT(RW - BW / 2, a); o.append(lead((x + 11, y + 15), (x + 1.5, y + 2), 5.2) + txt(x + 12, y + 18, W['tack'], 5.2, INK, 600, 'start'))
    return open_svg(label, ''.join(o), zoom=True)

def hem_level_svg(label):
    "the skirt folded at the centre back, paper piece 1 on it, the hem trimmed to the paper"
    o = []; R_ = [TO(q, 1) for q in SKP['cut']]
    o.append(poly([(x + 2.5, y + 2.5) for x, y in R_], RS, EDGE, .35))
    o.append(poly(R_, PAP, EDGE, .3) + line([q for q in R_ if math.hypot(*q) > RC + 30], EDGE, .8))   # the thick line: you cut here
    o.append(badge(RMAX * .42, RMAX * .42, '1', 6))
    x, y = PT(RMAX - 4, math.pi / 4); o.append(lead((x + 10, y + 10), (x + 2, y + 2), 6) + two_lines(x + 11, y + 14, W['trim'], 6, INK, 600, 'start'))
    o.append(txt(-4.5, RMAX * .55, W['cb'], 5.4, GREY, 600, 'middle', -90))
    return svg(f'-12 -6 {RMAX + 70:.1f} {RMAX + 14:.1f}', ''.join(o), label)

# ---------- the pieces as on the PDF's sheets
def sheet_pieces(only=None, snips=False):
    o = []; ox = 0; hmax = 0
    for name in 'AB':
        gs = [g for g in D['sheets'][name] if not only or g['k'] in only]
        if not gs: continue
        x0 = min(q[0] for g in gs for q in g['cut']); y0 = min(q[1] for g in gs for q in g['cut'])
        T = lambda q, ox=ox, x0=x0, y0=y0: (q[0] - x0 + ox, q[1] - y0)
        for g in gs:
            o.append(poly([T(q) for q in g['cut']], PAP, EDGE, .45))
            for e in g['fold']: o.append(fold([T(q) for q in e], .45))
            for e in g['pleat']: o.append(line([T(q) for q in e], RED, .35, '2.6 .9 .5 .9'))
            for e in g['meet']: o.append(line([T(q) for q in e], RED, .22))
            for e in g['bandfold']: o.append(fold([T(q) for q in e], .3))
            if snips:
                for q, u in g['notches']: a = T(q); o.append(f'<circle cx="{a[0]:.2f}" cy="{a[1]:.2f}" r=".7" fill="{RED}"/>')
            Q = [T(q) for q in g['cut']]; bx0, by0, bx1, by1 = G.bbox(Q)
            if g['k'] == '1': x, y = T(g['label']); o.append(badge(x, y - 2, '1', 5))
            else: o.append(badge((bx0 + bx1) / 2, by0 + (by1 - by0) * (.7 if g['k'] == '2' else .55), g['k'], 3))
            hmax = max(hmax, by1)
        ox = max(T(q)[0] for g in gs for q in g['cut']) + 6
    return ''.join(o), ox - 6, hmax

def pieces_svg(label, snips=False):
    o, w, h = sheet_pieces(snips=snips); return svg(f'-2 -2 {w + 4:.1f} {h + 4:.1f}', o, label)

# ---------- the fabric folded across, and the layouts
def fold_svg(label):
    "the fabric opened out, one cut end brought onto the other; then folded across, the fold at the top as in the layouts"
    o = []; w, h = 44, 64; x0, y0 = 8, 14
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{RS}"/>')
    for x in (x0, x0 + w): o.append(line([(x, y0), (x, y0 + h)], GREY, .45))                           # the selvedges
    o.append(line([(x0, y0), (x0 + w, y0)], EDGE, .55) + line([(x0, y0 + h), (x0 + w, y0 + h)], EDGE, .55))   # the cut ends
    o.append(txt(x0 + w / 2, y0 - 8.5, W['open_'], 4.4, INK, 600) + txt(x0 + w / 2, y0 + h / 2, W['rside'], 3.8, GREY, 600))
    o.append(txt(x0 - 3, y0 + h / 2, W['near'], 3.4, GREY, 600, 'middle', -90))
    o.append(f'<path d="M{x0 + w + 3} {y0 + 2}C{x0 + w + 15} {y0 + 18} {x0 + w + 15} {y0 + h - 18} {x0 + w + 3} {y0 + h - 2}" fill="none" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(f'<path d="M{x0 + w + 3} {y0 + h - 2}l2.1 -.1l-.9 -1.8z" fill="{EDGE}"/>')
    o.append(txt(x0 + w / 2, y0 - 3, W['bring'], 3.3, GREY, 400))
    x1, h2 = 84, 32; yf = y0 + 6
    o.append(f'<rect x="{x1}" y="{yf}" width="{w}" height="{h2}" fill="{WS}"/>' + line([(x1, yf + h2), (x1 + w, yf + h2)], EDGE, .55))
    o.append(poly([(x1 + w - 16, yf + h2), (x1 + w, yf + h2), (x1 + w, yf + h2 - 13)], RS, EDGE, .3))     # a corner turned back: right sides inside
    o.append(fold([(x1, yf), (x1 + w, yf)], .5) + txt(x1 + w / 2, yf - 3, W['fold'], 4.4, RED, 600))
    for x in (x1, x1 + w): o.append(line([(x, yf), (x, yf + h2)], GREY, .45))
    o.append(txt(x1 - 3, yf + h2 / 2, W['near'], 3.2, GREY, 600, 'middle', -90) + txt(x1 + w + 3, yf + h2 / 2, W['far'], 3.2, GREY, 600, 'middle', 90))
    o.append(txt(x1 + w / 2, yf + h2 + 4.5, W['ends'], 3.6, GREY, 600) + txt(x1 + w / 2, yf + h2 / 2 - 2, W['inside'], 3.6, INK, 600))
    o.append(txt(x1 + w / 2, y0 - 8.5, W['folded'], 4.4, INK, 600))
    return svg(f'0 0 {x1 + w + 8} {y0 + h + 4}', ''.join(o), label)

def lay_x_svg(lt, label):
    """the fabric folded across, as page 5 of the PDF draws it: the fold at the top, the near selvedge on the left with a ruler in
    cm from the fold, the cut ends at the bottom; every piece with its number, the length and the width measured"""
    Wd, Ln = lt['width'], lt['used']; m, y0 = 17, 13; T = lambda q: (m + q[0], y0 + q[1])
    # the light style of guidekit's lay_svg: pale lavender fabric, a thin red dashed fold, thin grey dimension lines
    o = [f'<rect x="{m}" y="{y0}" width="{Wd}" height="{Ln:.1f}" fill="{G.LAV}" stroke="{GREY}" stroke-width=".25"/>', fold([(m, y0), (m + Wd, y0)], .5),
         line([(m, y0 + Ln), (m + Wd, y0 + Ln)], EDGE, .5),
         txt(m + Wd / 2, y0 - 4.5, W['fold'], 5.2, RED, 600), txt(m + Wd / 2, y0 + Ln + 4.6, W['ends'], 4.4, GREY, 600),
         txt(m + Wd + 4, y0 + Ln / 2, W['far'], 4.2, GREY, 600, 'middle', 90)]
    for c in range(0, int(Ln) + 1, 10):
        big = c % 50 == 0; o.append(line([(m, y0 + c), (m - (3.2 if big else 1.8), y0 + c)], GREY, .25))
        if big: o.append(txt(m - 4.4, y0 + c, str(c), 4.6, GREY, 600, 'end'))
    o.append(txt(m - 12, y0 + Ln * .55, W['near'] + ': ' + W['ruler'], 4.2, GREY, 400, 'middle', -90))
    for i, p_ in enumerate(sorted(lt['pieces'], key=lambda q: q['box'][0])):
        Q = [T(q) for q in p_['cut']]; o.append(poly(Q, PAP, EDGE, .3))
        a, b = T(p_['grain'][0]), T(p_['grain'][1]); o.append(C.arrow(a, b, .22, 1.2, GREY))
        c = T(p_['c'])
        if p_['k'] == '1': o.append(badge(c[0], c[1], '1', 5.5))
        else: x0_, y0_, w_, h_ = p_['box']; o.append(badge(m + x0_ + w_ / 2, y0 + h_ * (.3 + .22 * (i % 2)), p_['k'], 2.6))
    xr = m + Wd + 10; o.append(C.arrow((xr, y0), (xr, y0 + Ln), .25, 1.6, GREY))
    for y in (y0, y0 + Ln): o.append(line([(xr - 2.2, y), (xr + 2.2, y)], GREY, .25))
    o.append(txt(xr + 3, y0 + Ln / 2 - 12, cm(Ln), 5.4, INK, 600, 'start') + txt(xr + 3, y0 + Ln / 2 - 5.5, W['long'], 4.4, GREY, 400, 'start'))
    o.append(txt(xr + 3, y0 + Ln / 2 + 2, f'× 2 = {fmt(lt["length"] / 100, 2)} m', 4.4, INK, 600, 'start') + txt(xr + 3, y0 + Ln / 2 + 9, W['buy'].format(x=mm(B[KEY_OF[id(lt)]])), 4.4, GREY, 400, 'start'))
    yb = y0 + Ln + 11; o.append(C.arrow((m, yb), (m + Wd, yb), .25, 1.6, GREY) + txt(m + Wd / 2, yb + 5.5, f'{Wd} cm', 5.2, INK, 600))
    for x in (m, m + Wd): o.append(line([(x, yb - 2.2), (x, yb + 2.2)], GREY, .25))
    return svg(f'0 0 {xr + 34:.0f} {yb + 10:.0f}', ''.join(o), label, 'lay')
KEY_OF = {}

XCOLS = {'en': ['Piece', 'How it lies', 'From the fold', 'From the near selvedge', 'Its size, across × along'],
         'it': ['Pezzo', 'Come sta', 'Dalla piega', 'Dalla cimosa vicina', 'Misura, largo × lungo'],
         'de': ['Teil', 'Wie es liegt', 'Vom Bruch', 'Von der nahen Webkante', 'Größe, quer × längs']}[L]
XLIES = {'en': {'1': 'centre back on the fold, waist towards the fold, front edge along the near selvedge', '2': 'centre back end on the fold', '3': 'one end on the fold'},
         'it': {'1': 'centro dietro sulla piega, vita verso la piega, bordo davanti lungo la cimosa vicina', '2': 'estremità del centro dietro sulla piega', '3': 'un’estremità sulla piega'},
         'de': {'1': 'hintere Mitte am Bruch, Taille zum Bruch, vordere Kante an der nahen Webkante', '2': 'Ende der hinteren Mitte am Bruch', '3': 'ein Ende am Bruch'}}[L]

def where_x(sid, key, t):
    "a layout on fabric folded across, and under it where each piece goes: the same parts as guidekit's where_slide"
    lt = D['layouts'][key]; KEY_OF[id(lt)] = key; pic = lay_x_svg(lt, t['h']); cols = XCOLS
    rows = []
    for p_ in sorted(lt['pieces'], key=lambda q: q['box'][0]):
        x0, y0, w, h = p_['box']
        rows.append((p_['k'], XLIES[p_['k']], G.K['touch'] if y0 < .3 else cm(y0), cm(x0), f'{fmt(w, 1)} × {cm(h)}'))
    tb = ('<table class="where"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr></thead><tbody>' +
          ''.join(f'<tr{ds(f"{r[0]}: {r[1]}. {cols[2]}: {r[2]}. {cols[3]}: {r[3]}. {r[4]}.")}><td><span class="pn">{r[0]}</span></td>' +
                  ''.join(f'<td data-l="{cols[i]}">{v}</td>' for i, v in enumerate(r[1:], 1)) + '</tr>' for r in rows) + '</tbody></table>')
    ul = '<ul>' + ''.join(f'<li{ds(x)}>{x}</li>' for x in t['lines']) + '</ul>'
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return (f'<section id="{sid}" class="wide lays where xlay"><h2{ds(t["h"])}>{t["h"]}</h2>'
            f'<div class="wtop"><div class="lay-wrap">{pic}</div><div class="txt">{ul}{tip}</div></div><div class="tab small many">{tb}</div></section>\n')

# ---------- close-ups
def panels(items, w, h, fs=3.6):
    "a row of small drawings, each with its caption under it: items are (body made at 0,0, caption); returns (svg body, width)"
    o = []; gap = 6
    for i, (body, cap) in enumerate(items):
        x = i * (w + gap); o.append(f'<g transform="translate({x:.1f} 0)">{body}</g>' + two_lines(x + w / 2, h + 3, cap, fs, INK, 600))
    return ''.join(o), len(items) * (w + gap) - gap

def path(d, col=EDGE, w=.6): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def stitch(x, y0, y1): return sew([(x, y0), (x, y1)], False, .4)          # a seam seen from the end: blue, dashed

def thumb(o, x, y, k, edges):
    "the opened skirt, small, with the edges a step sews in blue"
    b = []; open_skirt(b, edges=edges, num=False); b.append(badge(0, RW + 30, '1', 12))
    o.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({k})">{"".join(b)}</g>')

def pleat_svg(label):
    "one pleat: its two lines before, the fold on its line after, and the fold seen from the top edge"
    o = []; y0, hh = 11, 30
    o.append(f'<rect x="0" y="{y0}" width="46" height="{hh}" fill="{RS}" stroke="{EDGE}" stroke-width=".25"/>' + line([(0, y0), (46, y0)], EDGE, .5))
    o.append(line([(14, y0), (14, y0 + hh)], RED, .4, '2.6 .9 .5 .9') + line([(26, y0), (26, y0 + hh)], RED, .25))
    o.append(line([(14.6, y0 + 9), (25.4, y0 + 9)], RED, .25) + f'<path d="M25.4 {y0 + 9}l-1.4 -.6v1.2z" fill="{RED}"/>' + txt(20, y0 + 6, '6 cm', 3.4, RED, 600))
    o.append(two_lines(36, y0 + 7.5, W['side'], 3, GREY, 400))
    o.append(txt(23, 4.5, W['before'], 3.8, INK, 600))
    o.append(two_lines(12, y0 + hh + 3.4, W['pf'], 3, GREY, 400, n=8) + two_lines(30, y0 + hh + 3.4, W['meet'], 3, GREY, 400, n=8))
    o.append(badge(6, y0 + hh - 5, '1', 2.8))
    x0 = 58; f = x0 + 26
    o.append(f'<rect x="{x0}" y="{y0}" width="34" height="{hh}" fill="{RS}" stroke="{EDGE}" stroke-width=".25"/>' + line([(x0, y0), (x0 + 34, y0)], EDGE, .5))
    o.append(line([(f, y0), (f, y0 + hh)], EDGE, .35) + sew([(x0 + 1, y0 + 2), (x0 + 33, y0 + 2)], sw=.3))
    o.append(txt(x0 + 17, 4.5, W['after'], 3.8, INK, 600) + badge(x0 + 6, y0 + hh - 5, '1', 2.8))
    yl = y0 + hh + 3.4; o.append(sew([(x0, yl), (x0 + 5, yl)], sw=.3) + txt(x0 + 6.5, yl, W['across'], 3, GREY, 400, 'start'))
    ys = yl + 7; g = 1.8; xa = f
    d = f'M{x0} {ys}L{xa} {ys}Q{xa + 1.2} {ys} {xa + 1.2} {ys + g / 2}Q{xa + 1.2} {ys + g} {xa} {ys + g}L{xa - 6} {ys + g}Q{xa - 7.2} {ys + g} {xa - 7.2} {ys + 1.5 * g}Q{xa - 7.2} {ys + 2 * g} {xa - 6} {ys + 2 * g}L{xa} {ys + 2 * g}Q{xa + 2.4} {ys + 2 * g} {xa + 2.4} {ys + g}Q{xa + 2.4} {ys} {xa + 4} {ys}L{x0 + 34} {ys}'
    o.append(path(d, EDGE, .4) + txt(x0 + 17, ys + 2 * g + 4.5, W['sec'], 3, GREY, 400))
    return svg(f'-1 -1 104 {ys + 2 * g + 8:.1f}', ''.join(o), label)

def edge_svg(label):
    "the front edge, folded 1 cm and 1 cm again, seen from its end, and sewn; above, where the front edges are"
    u = 8; g = 2.6; y = 13; L0 = 44
    a = path(f'M{L0} {y}L2 {y}') + line([(2, y - 4), (2, y + 3)], RED, .25) + line([(2 + u, y - 4), (2 + u, y + 3)], RED, .3, '1 .7') + txt(2 + u / 2, y - 6.5, '1 cm', 3.6, RED, 600)
    b = path(f'M{L0} {y}L{2 + u} {y}Q{u - .4} {y} {u - .4} {y - g / 2}Q{u - .4} {y - g} {2 + u} {y - g}L{2 + 2 * u} {y - g}') + line([(2 + 2 * u, y - 6), (2 + 2 * u, y + 3)], RED, .3, '1 .7')
    c = path(f'M{L0} {y}L{2 + 2 * u} {y}Q{2 * u - .4} {y} {2 * u - .4} {y - g}Q{2 * u - .4} {y - 2 * g} {2 + 2 * u} {y - 2 * g}L{2 + 3 * u} {y - 2 * g}'
             f'Q{4.4 + 3 * u} {y - 2 * g} {4.4 + 3 * u} {y - 1.5 * g}Q{4.4 + 3 * u} {y - g} {2 + 3 * u} {y - g}L{2.6 + 2 * u} {y - g}') + stitch(1 + 3 * u, y - 2 * g - 3, y + 3)
    body, wd = panels([(a, W['e1']), (b, W['e2']), (c, W['e3'])], L0 + 2, y + 4, 4.2)
    o = [f'<g transform="translate(0 56)">{body}</g>']; thumb(o, wd / 2, 6, .24, 'front')
    o.append(txt(wd / 2 + RMAX * .24 + 4, 5, W['fe'], 4.6, INK, 600, 'start'))
    return svg(f'-2 -2 {wd + 4:.1f} {56 + y + 20:.1f}', ''.join(o), label)

def narrow_svg(label):
    "the narrow hem, seen from its end, in four moves; above, the hem of the opened skirt"
    u = 8; g = 2.6; y = 13; L0 = 40; s = 1.6                              # 1 cm, the gap between layers, 2 mm
    a = path(f'M{L0} {y}L2 {y}') + stitch(2 + u, y - 4, y + 3)
    b = path(f'M{L0} {y}L{2 + u} {y}Q{u - .4} {y} {u - .4} {y - g / 2}Q{u - .4} {y - g} {2 + u} {y - g}L{2 + 2 * u} {y - g}') + stitch(2 + u + s, y - g - 3, y + 3)
    c = (path(f'M{L0} {y}L{2 + u} {y}Q{u - .4} {y} {u - .4} {y - g / 2}Q{u - .4} {y - g} {2 + u} {y - g}L{2 + u + 2 * s} {y - g}')
         + line([(2 + u + 2 * s + .6, y - g), (2 + 2 * u, y - g)], GREY, .35, '.8 .8') + line([(2 + u + 2 * s + .3, y - g - 3), (2 + u + 2 * s + .3, y - g + 1.2)], EDGE, .45))
    d = (path(f'M{L0} {y}L{2 + u + 2 * s} {y}Q{u - .4 + 2 * s} {y} {u - .4 + 2 * s} {y - g}Q{u - .4 + 2 * s} {y - 2 * g} {2 + u + 2 * s} {y - 2 * g}L{2 + u + 4 * s} {y - 2 * g}'
              f'Q{4 + u + 4 * s} {y - 2 * g} {4 + u + 4 * s} {y - 1.5 * g}Q{4 + u + 4 * s} {y - g} {2 + u + 4 * s} {y - g}L{2.4 + u + 2 * s} {y - g}') + stitch(1.4 + u + 4 * s, y - 2 * g - 3, y + 3))
    body, wd = panels([(a, W['h1']), (b, W['h2']), (c, W['h3']), (d, W['h4'])], L0 + 2, y + 4, 4.2)
    o = [f'<g transform="translate(0 66)">{body}</g>']; thumb(o, wd / 2, 6, .32, 'hem')
    return svg(f'-2 -2 {wd + 4:.1f} {66 + y + 20:.1f}', ''.join(o), label)

def band_prep_svg(label):
    "band 2 opened out, wrong side up: the two halves of interfacing meeting at the centre back, the fold line, the inside edge to press under; and seen from its end"
    Lb = 2 * NUM['size']['2'][1]; hb = NUM['size']['2'][0]; s = .9; o = []; bx, by = 2, 10; bw, bh = Lb * s, hb * s
    o.append(f'<rect x="{bx}" y="{by}" width="{bw:.1f}" height="{bh:.1f}" fill="{WS}" stroke="{EDGE}" stroke-width=".45"/>')
    for x in (bx, bx + bw / 2): o.append(f'<rect x="{x + .4:.1f}" y="{by + .4}" width="{bw / 2 - .8:.1f}" height="{bh - .8:.1f}" fill="{INTER}" stroke="{LEAD}" stroke-width=".2"/>')
    o.append(line([(bx + bw / 2, by - 3), (bx + bw / 2, by + bh + 1)], GREY, .25, '1.2 .8') + txt(bx + bw / 2, by - 5.5, W['cb'], 3.8, GREY, 600))
    o.append(fold([(bx, by + bh / 2), (bx + bw, by + bh / 2)], .4) + two_lines(bx + bw + 2, by + bh / 2 - 2.2, W['fl'], 3.6, INK, 600, 'start', n=10))
    o.append(line([(bx, by + bh - 1.35), (bx + bw, by + bh - 1.35)], RED, .3, '1 .7') + two_lines(bx + bw + 2, by + bh + 2.6, W['i2'], 3.4, INK, 600, 'start', n=10))
    o.append(txt(bx + bw * .3, by + bh / 4 + .2, W['i1'], 3.4, INK, 600) + txt(bx + bw * .8, by + bh / 4 + .2, W['i1'], 3.4, INK, 600))
    o.append(badge(bx + bw * .08, by + bh * .72, '2', 3))
    u = 3; y = 12; L0 = 11 * u + 2; th = 1.1                                # the band seen from its end, 1 cm = 3
    a = path(f'M2 {y}L{L0} {y}') + strip([(2, y - 1.3), (L0, y - 1.3)], 1.3, INTER, .2, GREY) + line([(2 + 5.5 * u, y - 4), (2 + 5.5 * u, y + 2.5)], RED, .3, '1 .7')
    b = path(f'M2 {y}L{2 + 5.5 * u} {y}Q{4.6 + 5.5 * u} {y} {4.6 + 5.5 * u} {y - 2}Q{4.6 + 5.5 * u} {y - 4} {2 + 5.5 * u} {y - 4}L2 {y - 4}')
    c = path(f'M{L0} {y}L{2 + 1.5 * u} {y}Q{.4 + 1.5 * u} {y} {.4 + 1.5 * u} {y - 1}Q{.4 + 1.5 * u} {y - 2} {2 + 1.5 * u} {y - 2}L{2 + 3 * u} {y - 2}') + line([(2 + 5.5 * u, y - 2.5), (2 + 5.5 * u, y + 1.5)], GREY, .3)
    body, wd = panels([(a, W['i1']), (b, W['fl']), (c, W['i2'])], L0 + 2, y + 4, 3.4)
    o.append(f'<g transform="translate({(bw + 30 - wd) / 2:.1f} {by + bh + 10:.1f})">{body}</g>')
    return svg(f'-1 0 {bw + 36:.1f} {by + bh + 10 + y + 14:.1f}', ''.join(o), label)

def band_face(o, x0, y0, w, h, fill, num=None, fe=True):
    "a short length of skirt seen from the front: the front edge on the left, its double fold stitched"
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{fill}" stroke="{EDGE}" stroke-width=".3"/>')
    if fe: o.append(sew([(x0 + 1.6, y0), (x0 + 1.6, y0 + h)], False, .25))
    if num: o.append(badge(x0 + w * .55, y0 + h * .62, num, 2.6))

def band_sew_svg(label):
    "the band end pinned face down on the skirt and sewn; then folded up"
    o = []; sk = 18
    band_face(o, 2, 14, 40, sk, RS, '1')
    o.append(f'<rect x="0.5" y="14" width="41.5" height="9" fill="{WS}" stroke="{EDGE}" stroke-width=".3"/>' + fold([(.5, 18.7), (42, 18.7)], .3))
    o.append(sew([(.5, 15.5), (42, 15.5)], False, .35) + badge(30, 20.6, '2', 2.2))
    o.append(line([(.5, 12.4), (.5, 10.6)], RED, .25) + line([(2, 12.4), (2, 10.6)], RED, .25) + txt(3.5, 10.6, W['ext'], 2.8, RED, 600, 'start'))
    o.append(txt(22, 4.6, W['band_on'], 3.2, INK, 600) + txt(22, 37, W['sew'], 3.2, INK, 600))
    x0 = 52
    band_face(o, x0 + 2, 14, 40, sk, RS, '1')
    o.append(f'<rect x="{x0 + .5}" y="3" width="41.5" height="11" fill="{RS}" stroke="{EDGE}" stroke-width=".3"/>' + fold([(x0 + .5, 8.5), (x0 + 42, 8.5)], .3))
    o.append(sew([(x0 + .5, 14), (x0 + 42, 14)], False, .35) + badge(x0 + 30, 10.5, '2', 2.2))
    o.append(f'<path d="M{x0 + 46} 22L{x0 + 46} 9.4" stroke="{EDGE}" stroke-width=".3" fill="none"/><path d="M{x0 + 46} 8l-.8 1.7h1.6z" fill="{EDGE}"/>' + txt(x0 + 22, 37, W['up_'], 3.2, INK, 600))
    return svg('-1 0 101 40', ''.join(o), label)

def band_end_svg(label):
    "the end of the band folded right sides together and sewn across in line with the front edge; then turned out"
    o = []; sk = 16
    band_face(o, 3, 16, 36, sk, RS, '1')
    o.append(f'<rect x="1.5" y="10.5" width="37.5" height="5.5" fill="{RS}" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(f'<rect x="1.5" y="10.5" width="37.5" height="5" fill="{WS}" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(sew([(3, 9.5), (3, 16.5)], sw=.4) + badge(25, 13, '2', 2.2) + two_lines(20, 3, W['end1'], 3.2, INK, 600, n=12))
    x0 = 50
    band_face(o, x0 + 3, 16, 36, sk, RS, '1')
    o.append(f'<rect x="{x0 + 3}" y="11" width="36" height="5" fill="{RS}" stroke="{EDGE}" stroke-width=".3"/>' + badge(x0 + 25, 13.5, '2', 2.2) + txt(x0 + 20, 5.5, W['end2'], 3.2, INK, 600))
    o.append(line([(x0 + 3, 11), (x0 + 3, 32)], EDGE, .45))
    return svg('-1 -1 92 37', ''.join(o), label)

def band_finish_svg(label):
    "the band from the outside, topstitched just above the seam; and a cut through it: the pressed edge covers the seam inside"
    o = []; band_face(o, 3, 14, 44, 18, RS, '1')
    o.append(f'<rect x="3" y="8" width="44" height="6" fill="{RS}" stroke="{EDGE}" stroke-width=".3"/>' + sew([(3, 13.3), (47, 13.3)], False, .35))
    o.append(badge(36, 10.8, '2', 2.2) + txt(25, 4.2, W['ts'], 3.2, INK, 600))
    x0 = 68; th = .55                                                     # the cut: band folded over the seam allowances
    o.append(path(f'M{x0} 36L{x0} 8Q{x0} 4.5 {x0 + 3} 4.5Q{x0 + 6} 4.5 {x0 + 6} 8L{x0 + 6} 15.6Q{x0 + 6} 16.6 {x0 + 5} 16.6L{x0 + 4} 16.6', EDGE, th))
    o.append(line([(x0 + 1, 14.2), (x0 + 1, 18.4)], GREY, th) + sew([(x0 - 1.6, 15.3), (x0 + 8, 15.3)], False, .3))
    o.append(two_lines(x0 + 3, 40, W['inside_v'], 3.1, INK, 600, col2=GREY) + badge(x0 + 11, 9, '2', 2.2) + badge(x0 + 6, 28, '1', 2.2))
    return svg('-1 0 101 48', ''.join(o), label)

def ties_make_svg(label):
    "the tie strip folded edges to the middle and in half, seen from its end; and the whole strip opened out"
    o = []; k = 5; y = 10
    def sec(x, kind):
        if kind == 0: return path(f'M{x} {y}L{x + 4 * k} {y}', EDGE, .55)
        if kind == 1: return path(f'M{x + k} {y - 1.4}L{x + .25 * k} {y - 1.4}Q{x - .4} {y - 1.4} {x - .4} {y - .7}Q{x - .4} {y} {x + .25 * k} {y}L{x + 1.75 * k} {y}Q{x + 2 * k + .4} {y} {x + 2 * k + .4} {y - .7}Q{x + 2 * k + .4} {y - 1.4} {x + 1.75 * k} {y - 1.4}L{x + k} {y - 1.4}', EDGE, .55)
        s_ = path(f'M{x + k} {y}L{x + .2 * k} {y}Q{x - .6} {y} {x - .6} {y - 1.5}Q{x - .6} {y - 3} {x + .2 * k} {y - 3}L{x + k} {y - 3}', EDGE, .55) + line([(x + k, y - 1), (x + .35 * k, y - 1)], EDGE, .45) + line([(x + k, y - 2), (x + .35 * k, y - 2)], EDGE, .45)
        if kind == 3: s_ += stitch(x + .15 * k, y - 4.5, y + 1.5) + stitch(x + .85 * k, y - 4.5, y + 1.5)
        return s_
    caps = (W['t1'], W['t2'], W['t3'], W['t4']); xs = (2, 34, 59, 82); wd = (20, 10, 5, 5)
    for i, (x, c) in enumerate(zip(xs, caps)): o.append(sec(x, i) + two_lines(x + wd[i] / 2, y + 5, c, 3.4, INK, 600))
    for i in range(3): o.append(line([(xs[i] + wd[i] + 3, y - 1.5), (xs[i + 1] - 4, y - 1.5)], LEAD, .3, '1 .8'))
    sy = y + 21; Ls = NUM['tie']; s_ = 96 / Ls; th = 7
    o.append(f'<rect x="2" y="{sy}" width="{Ls * s_:.1f}" height="{th}" fill="{RS}" stroke="{EDGE}" stroke-width=".4"/>')
    o.append(line([(2 + Ls * s_ / 2, sy - 1.5), (2 + Ls * s_ / 2, sy + th + 1.5)], GREY, .3, '1 .8') + badge(2 + Ls * s_ * .3, sy + th / 2, '3', 2.8))
    o.append(line([(2 + 1 * s_ * 3, sy), (2 + 1 * s_ * 3, sy + th)], RED, .3, '1 .6') + txt(2, sy + th + 4.5, W['turn'], 3.4, INK, 600, 'start'))
    o.append(txt(2 + Ls * s_, sy + th + 4.5, W['strip'] + f', {cm(Ls)}', 3.4, GREY, 400, 'end'))
    return svg(f'-2 0 {Ls * s_ + 8:.1f} {sy + th + 8:.1f}', ''.join(o), label)

def hole_svg(label):
    "the top half's band at its side notch: the buttonhole along the middle, a pin across each end"
    o = []; band_face(o, 0, 18, 70, 14, RS, '1', fe=False)
    o.append(f'<rect x="0" y="6" width="70" height="12" fill="{RS}" stroke="{EDGE}" stroke-width=".3"/>' + sew([(0, 17.4), (70, 17.4)], False, .25))
    o.append(line([(35, 16), (35, 20.5)], EDGE, .35))
    o.append(f'<rect x="31" y="11.2" width="8" height="1.6" rx=".8" fill="#fff" stroke="{SEW}" stroke-width=".35"/>' + line([(32, 12), (38, 12)], EDGE, .2))   # the buttonhole: its stitches round the slit
    for x in (30.4, 39.6): o.append(pin((x, 8.4), (x, 15.6), .9))
    o.append(txt(35, 3, W['hole'] + ': ' + W['hole2'], 3.4, INK, 600) + txt(67.5, 12, W['top'], 3.4, INK, 600, 'end') + badge(10, 12, '2', 2.4))
    return svg('-1 0 72 34', ''.join(o), label)

def wear_svg(label):
    "seen from above: the waist, the under half wrapping across first, the top half over it, the ties going round to a bow"
    o = []; rb, ru, rt = 19, 22.5, 26.5
    P_ = lambda r, d: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)))
    A = lambda r, a0, a1, n=60: [P_(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    o.append(f'<circle cx="0" cy="0" r="{rb}" fill="{PAP}" stroke="{LEAD}" stroke-width=".35"/>' + txt(0, 0, W['body'], 4.4, GREY, 600))
    o.append(strip(A(ru, -90, -345), 2.6, UNDER, .25, GREY))                          # under half: centre back, one side, the front, to near the other side
    o.append(strip(A(rt, -90, 165), 2.6, SKIRT, .3))                                   # top half: centre back, the other side, the front, to near the first side
    hx, hy = P_(rt, 0); o.append(f'<circle cx="{hx:.2f}" cy="{hy:.2f}" r="1.5" fill="#fff" stroke="{EDGE}" stroke-width=".35"/>')
    t_ = A(rt + 4.5, 0, -178)                                                           # the under half's tie: out of the buttonhole, round the back
    o.append(line([P_(ru, 15), (hx + 1.5, hy)] + t_, EDGE, .35, '2 1.2') + f'<path d="M{t_[-1][0]:.2f} {t_[-1][1]:.2f}l1.1 2.5l-2.2 0z" fill="{EDGE}"/>')
    bx, by = P_(rt + 4.5, 170); o.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="2.4" fill="{TIE}" stroke="{EDGE}" stroke-width=".3"/>' + txt(bx - 4, by + 1, W['bow'], 4.2, INK, 600, 'end'))
    o.append(txt(hx + 5.5, hy + 3.6, W['hole'], 4, INK, 600, 'start'))          # under the tie, not on it
    x, y = P_(rt + 8, 112); o.append(txt(x - 4, y + 3, W['top'], 4.2, INK, 600, 'end'))
    x, y = P_(ru, 215); o.append(lead((x - 9, y - 8), (x, y), 4.2) + txt(x - 10, y - 10, W['under'], 4.2, GREY, 600, 'end'))
    o.append(txt(0, -rt - 10, W['back'], 4.4, INK, 600) + txt(0, rt + 9, W['front'], 4.4, INK, 600))
    o.append(badge(*P_(rt, 135), '1', 2.6) + badge(*P_(rt + 4.5, -125), '3', 2.6))
    return svg('-58 -42 116 82', ''.join(o), label)

# ---------- the words
IDS = ['start', 'fabric', 'credit', 'pdf', 'look', 'pieces', 'words', 'words2', 'tools', 'print', 'fit', 'fold', 'cut140', 'cut150', 'inter', 'mark',
       'sew1', 'sew2', 'sew3', 'sew4', 'sew5', 'sew6', 'sew7', 'sew8', 'sew9', 'sew10', 'sew11', 'sew12', 'sew13', 'sew14', 'wear']
X = {
 'en': dict(title='Adjustable wrap midi skirt in my size', desc='My own pattern for a midi half-circle wrap skirt with pleats, a folded band and long ties, drafted from a YouTube video by Dressmaking Amóre: the PDF, the fabric, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Adjustable wrap skirt', lead='A midi half-circle skirt that wraps round you and ties at the waist. My pattern in my size, every step explained for a first skirt.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='New: pleats, a folded band, long ties and a narrow hem on a curve. No zip, nothing to fit.', who='Dressmaking Amóre on YouTube'),
  fabric=dict(h='The fabric', lead='One fabric for the whole skirt, the band and the ties. No lining.',
              rows=[('Good', 'A light, soft woven fabric that falls in folds: viscose (rayon) challis, cotton lawn or voile, linen or linen and viscose, cotton gauze. The skirt in the video is cream satin: lovely, but slippery for a first skirt.'),
                    ('Weight', 'Light to medium: about 100 to 180 g per square metre.'),
                    ('Avoid', 'Stiff fabric like denim or canvas: it stands out. Stretchy knits like jersey. Prints with a top and a bottom, and velvet: in a circle skirt the fabric turns round you, so they end up sideways.'),
                    ('Test it', 'Hold a metre of it up by one corner. It should fall in soft folds, not stand out in a cone.')],
              extra=[('Interfacing', 'Light woven fusible interfacing, 90 cm wide: {i}. Only for the band.'), ('Thread', 'One spool of polyester thread, the colour of the fabric.'),
                     ('Machine', 'A sewing machine that sews a buttonhole. Most do. Without one, step 10 says what to do.')],
              tip='Each amount is the shortest layout on fabric folded across, and 10% more for washing and for straightening the ends. The skirt is too wide for the usual lengthways fold.'),
  credit=dict(h='Where it comes from', lines=['The skirt is the Vienna wrap skirt by Dressmaking Amóre. She sells the pattern in every size, with her own instructions, in {shop}.',
              'Her video shows how she draws it and sews it: {video}. It plays on the cover.',
              'This guide and my PDF are not her pattern. I drafted my own in my size from what the video shows. The drawings and the words are my own too.',
              'Some things the video doesn’t show exactly, so I chose them: the size of the pleats, the width of the band, the length of the ties.'],
              tip='For another size, or her full instructions, buy her pattern.', links=('her shop', 'the video on YouTube')),
  pdf=dict(h='The PDF', lead='Full size on A4 paper, black only. The 1.5 cm seam allowance, the 2 cm front edges and the 1.5 cm hem are included. Pages 1 to 6 are the instructions, the rest the pattern. Tap the name to download it.',
           cols=['PDF', 'Pieces', 'Fabric, 140 / 150 cm wide'], name='Adjustable wrap skirt', pieces='1 to 3'),
  look=dict(h='What you are making', lines=['A midi skirt cut as one half circle: it flares softly from the waist. Piece 1 is the whole skirt.',
            'It is open at the front. One half wraps across you first, the other half goes over it.',
            'Two pleats at the back and one on each front take in the waist. They open lower down.',
            'A folded band, piece 2, finishes the waist. A long tie, piece 3, runs along each half of the band and hangs from its end.',
            'Wrap both ties round you and tie a bow. No zip, and it adjusts. The front is {fs} shorter than the back, on purpose.']),
  pieces=dict(h='The 3 pieces', names=['Skirt', 'Band', 'Tie strip'], cut=['1 on the fold: the whole skirt', '1 on the fold. Interfacing: 2 halves', '2 on the fold: each one a tie of {tie}'],
              tip='Measure each paper piece once it is taped: across at its widest and along its grain arrow. If it is more than 3 mm off the table, the pages were not printed at 100%.'),
  words=dict(h='Words you will meet', words=[w for w in G.WORDS if w[0] != 'Understitch']),
  words2=dict(h='More words for this skirt', words=[('Wrap skirt', 'A skirt open at the front. Its two halves cross over and are tied.'), ('Half circle', 'Opened out, the skirt is half a ring. That makes it flare without gathers.'),
              ('Pleat', 'A fold of fabric sewn down at the top. It takes in the waist and opens lower down.'), ('Band', 'The folded strip at the waist. It holds the skirt and the ties.'),
              ('Stay-stitch', 'A line of stitches just inside a curved edge, sewn first so the edge doesn’t stretch.'), ('Topstitch', 'Sewing on the outside, close to an edge or a seam. It shows, so sew it neatly.'),
              ('Tack', 'A few short stitches in one spot that hold one layer to another.'), ('Buttonhole', 'A short slit with tight stitches all round it. Here one tie goes through it.'),
              ('Narrow hem', 'A very small hem, folded twice. It follows a curved edge without ripples.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot and its buttonhole foot.', 'Fabric scissors, paper scissors, and small sharp scissors for the notches.',
             'Pins, a tape measure, a long ruler, and tailor’s chalk or a washable marker.', 'An iron and an ironing board.',
             'A big table or a clean floor: piece 1 is more than a metre wide.', 'A printer and tape for the PDF.']),
  print=dict(h='Print and tape the PDF', lines=['Print page 1 at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print the rest the same way. From page 7 on are the pattern sheets: A is the skirt 1, B the band 2 and the tie strip 3.',
             'For each sheet, lay its pages out like the map on page 4. Cut off the right and the bottom margin of each page on the thin frame line.',
             'Lay that cut edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape. Then cut the pieces out on the solid outer line.']),
  fit=dict(h='Check the length', lines=['There is nothing to fit at the waist: the ties close it. The band is {we} longer than my waist, plus the part that wraps across.',
           'It closes on a waist from {a} smaller to {b} bigger than mine.',
           'Hold paper piece 1 against you, its waist edge at your waist, and look at the length at the centre back and at the front edge.',
           'Longer or shorter: add paper along the hem, or cut some off, by the same amount all along the curve.'],
           tip='The front is {fs} shorter than the back on purpose. Keep that if you change the length.'),
  fold=dict(h='Fold the fabric across', lines=['Wash, dry and iron the fabric first: it shrinks the first time. Then cut both ends straight, at a right angle to the selvedge.',
            'Fold it ACROSS, not lengthways: bring one cut end onto the other, right sides together. The fold now runs straight across, from selvedge to selvedge.',
            'The two selvedges lie one on top of the other, on each side. The cut ends lie together at the other end.',
            'Every piece goes with its FOLD edge on this fold: piece 1 its centre back, piece 2 its centre back end, piece 3 one end. Never cut along the fold.'],
            tip='Why across? Piece 1 is more than a metre wide: it doesn’t fit on fabric folded lengthways.'),
  cut140=dict(h='Fabric 140 cm wide: where each piece goes', lines=['Folded across, the pieces take {u} from the fold. Two layers: {L} of fabric. Buy {B}.',
              'The numbers down the left are cm from the fold, along the near selvedge.',
              'Table: measure from the fold along the selvedge, and from the near selvedge across. Put the nearest edge of the piece there.',
              'Pin everything, check the grain arrows, then cut through both layers.'],
              tip='Grain arrow: measure from both of its ends to the selvedge. The two must be the same.'),
  cut150=dict(h='Fabric 150 cm wide: where each piece goes', lines=['Folded across, the pieces take {u} from the fold. Two layers: {L} of fabric. Buy {B}.',
              'The numbers down the left are cm from the fold, along the near selvedge.',
              'Table: measure from the fold along the selvedge, and from the near selvedge across. Put the nearest edge of the piece there.',
              'The same places as on 140 cm wide fabric: the last 10 cm stay free.']),
  inter=dict(h='The interfacing', lines=['Fold the interfacing in two lengthways, glue side inside: the glue side feels rough or shiny.',
             'Cut piece 2 once through both layers, half a centimetre from the fold, not on it. That gives the two halves of the band. They take {L}: buy {B}.',
             'The whole band gets interfacing: the two halves meet at its centre back.']),
  mark=dict(h='Cut out and mark', lines=['Cut on the solid line, through both layers, with long smooth cuts.', 'Snip every notch 3 mm into the edge. Not deeper.',
            'Piece 1 has two lines for each pleat, 8 cm long, each starting at a notch. Open the skirt out, right side up.',
            'Draw each line with chalk and a ruler: 2 pleats at the back, 1 on each front. Band 2 has its notches on both long edges.',
            'Leave the paper pinned to each piece until you sew it, so you know which is which.']),
  sew1=dict(h='Before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge unless a step says otherwise: follow the 1.5 line on the needle plate.',
            'At the start and the end of every seam, sew 3 stitches back and forward again, so it doesn’t open.',
            'Stay-stitch the waist of 1: one line of stitches 1.2 cm from the edge, all along the curve, from one front edge to the other. Don’t pull the fabric.',
            'Keep the skirt flat on the table while you work: a curved edge stretches easily.'],
            tip='Press every seam after you sew it, before the next step. It makes the biggest difference.'),
  sew2=dict(h='Get the band ready', lines=['Lay band 2 opened out, wrong side up. Lay the two halves of interfacing on it, glue side down, meeting at the centre back.',
            'Press each spot for 10 seconds with a hot iron. Lift the iron to move it, don’t slide it.',
            'Fold the band in half lengthways on its fold line, wrong sides together, and press. This fold is the top edge of the band.',
            'Open it out. Along one long edge, press 1.5 cm to the wrong side: this is the inside edge.']),
  sew3=dict(h='The pleats', lines=['There are 4 pleats: one on each side of the centre back, and one on each front.',
            'On the right side, fold the fabric on the pleat fold line.',
            'Bring that fold onto the other line, towards the side. Pin it at the waist and 8 cm down.',
            'Sew across the top of each pleat, 1 cm from the edge, to hold it. Press the pleats 8 cm down, no further.']),
  sew4=dict(h='The front edges', lines=['Fold 1 cm of a front edge to the wrong side and press.', 'Fold another 1 cm and press again: the cut edge is now hidden inside.',
            'Pin, and sew close to the inner fold, from the waist to the hem.', 'Do the same on the other front edge.']),
  sew5=dict(h='Pin the band on', lines=['Lay the skirt right side up. Lay the band on it face down: right sides together.',
            'Put the long edge without the pressed fold on the waist edge of the skirt. Match the centre backs first, then each notch.',
            'The band sticks out 1.5 cm past each front edge.',
            'The waist is curved and the band is straight: pin every 5 cm, keeping the skirt flat under the band.']),
  sew6=dict(h='Sew the band on', lines=['Sew with the band on top, 1.5 cm from the edge, from one end to the other.', 'Trim the seam to 7 mm.',
            'Fold the band up, away from the skirt. Press the seam up, into the band.']),
  sew7=dict(h='Close the band ends', lines=['Fold one end of the band on its fold line, right sides together. The pressed edge lies just over the seam.',
            'Sew straight across the end, in line with the front edge of the skirt.', 'Cut off the corner, close to the stitches. Turn the end right side out and push the corner out gently.',
            'Do the same at the other end.']),
  sew8=dict(h='Finish the band', lines=['Fold the band to the inside on its fold line. The pressed edge lies just over the seam and covers it.',
            'Pin it from the outside every 5 cm, catching the edge underneath.', 'From the outside, sew on the band 2 mm above the seam, from one end to the other. Check the inside: the stitches must catch the edge everywhere.',
            'Press the band.']),
  sew9=dict(h='Make the ties', lines=['Press strip 3 in half lengthways, then open it. At one end, turn 1 cm in and press: this end will hang.',
            'Fold both long edges to the middle line and press. Fold in half again: the tie is 1 cm wide, with no cut edges outside.',
            'Sew close to both long edges, all the way.', 'Make the second tie the same way.']),
  sew10=dict(h='The buttonhole', lines=['Choose one half of the skirt: it will be the top half. Put a pin in its band.',
             'On that half, at the side notch, draw a line 1.5 cm long along the middle of the band.', 'Sew a buttonhole on the line with the buttonhole foot.',
             'Put a pin across each end of it, and cut it open between the pins with small sharp scissors.'],
             tip='No buttonhole stitch? Sew a narrow, close zigzag on both sides of the line and a few stitches across each end. Then cut it open.'),
  sew11=dict(h='Pin the ties on', lines=['Lay the skirt right side up, the band flat. Take one tie.',
             'Let its turned end hang {tail} past the end of the band. Lay the rest along the middle of the band to the centre back, and pin it there and at each pleat.',
             'Do the same on the other half. At the centre back the two ties overlap: turn the second end under and lay it over the first.',
             'On the top half the tie passes over the buttonhole and hides it. That’s right.']),
  sew12=dict(h='Tack the ties', lines=['Set a narrow zigzag with very short stitches.', 'Sew a few stitches across each tie at the end of the band, at the front pleat, at the back pleat and at the centre back.',
             'Don’t sew over the buttonhole: the other tie comes out there.', 'Between these tacks the tie stays loose.']),
  sew13=dict(h='Let it hang, then even the hem', lines=['A half circle drops where the fabric runs on the slant. Hang the skirt by its band for a day.',
             'Fold it in two at the centre back, the front edges together, and lay it flat.', 'Lay paper piece 1 on it, the waist on the waist.',
             'Where the fabric hangs past the paper’s hem, trim it level with the paper.']),
  sew14=dict(h='The hem', lines=['Sew all along the hem, 1 cm from the edge, from one front edge to the other.', 'Fold the hem up on this line to the wrong side and press. Sew 2 mm from the fold.',
             'Trim the fabric close to these stitches, without cutting them.', 'Fold up once more, press, and sew on the last stitching. Press the whole skirt. Done!']),
  wear=dict(h='How to wear it', lines=['Hold the skirt behind you, the band at your waist.', 'Wrap the under half across your front first. Its end reaches your other side.',
            'Push its tie out through the buttonhole and take it round your back.', 'Wrap the top half over it. Tie the two ties in a bow where the top half ends.'],
            tip='Pull the ties tighter or looser: the skirt closes on a waist from {a} smaller to {b} bigger than mine.')),
 'it': dict(title='Gonna midi a portafoglio regolabile nella mia taglia', desc='Il mio cartamodello per una gonna midi a portafoglio a mezza ruota con pieghe, cinturino piegato e lacci lunghi, ricavato da un video YouTube di Dressmaking Amóre: il PDF, la stoffa, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Gonna a portafoglio regolabile', lead='Una gonna midi a mezza ruota che si avvolge e si lega in vita. Il mio cartamodello nella mia taglia, ogni passo spiegato per una prima gonna.',
             how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.', level='Nuovo: pieghe, un cinturino piegato, lacci lunghi e un orlo sottile in curva. Niente zip, niente da adattare.', who='Dressmaking Amóre su YouTube'),
  fabric=dict(h='La stoffa', lead='Una stoffa sola per tutta la gonna, il cinturino e i lacci. Niente fodera.',
              rows=[('Va bene', 'Un tessuto leggero e morbido, non elastico, che cade in pieghe: challis di viscosa, batista o voile di cotone, lino o lino e viscosa, garza di cotone. La gonna del video è in raso color crema: bellissimo, ma scivoloso per una prima gonna.'),
                    ('Peso', 'Da leggero a medio: da circa 100 a 180 g al metro quadro.'),
                    ('Evita', 'Le stoffe rigide come jeans o tela: stanno larghe e dritte. Le maglie elastiche come il jersey. Le stampe con un sopra e un sotto, e il velluto: in una gonna a ruota la stoffa gira intorno a te, quindi finiscono di lato.'),
                    ('Prova', 'Tieni un metro di stoffa sollevato da un angolo. Deve cadere in pieghe morbide, non allargarsi a cono.')],
              extra=[('Teletta', 'Teletta adesiva tessuta leggera, alta 90 cm: {i}. Solo per il cinturino.'), ('Filo', 'Un rocchetto di filo di poliestere del colore della stoffa.'),
                     ('Macchina', 'Una macchina da cucire che fa le asole. Quasi tutte le fanno. Se la tua no, il passo 10 dice cosa fare.')],
              tip='Ogni quantità è la disposizione più corta sulla stoffa piegata di traverso, più il 10% per il lavaggio e per raddrizzare i bordi. La gonna è troppo larga per la solita piega per il lungo.'),
  credit=dict(h='Da dove viene', lines=['La gonna è la gonna a portafoglio Vienna di Dressmaking Amóre. Lei vende il cartamodello in tutte le taglie, con le sue istruzioni, nel {shop}.',
              'Il suo video mostra come la disegna e come la cuce: {video}. È quello in copertina.',
              'Questa guida e il mio PDF non sono il suo cartamodello. Ho disegnato il mio nella mia taglia da quello che mostra il video. Anche i disegni e le parole sono miei.',
              'Alcune cose il video non le mostra con precisione, quindi le ho scelte io: la misura delle pieghe, l’altezza del cinturino, la lunghezza dei lacci.'],
              tip='Per un’altra taglia, o per le sue istruzioni complete, compra il suo cartamodello.', links=('suo negozio', 'il video su YouTube')),
  pdf=dict(h='Il PDF', lead='In grandezza reale su fogli A4, solo nero. Il margine di cucitura di 1,5 cm, i bordi davanti di 2 cm e l’orlo di 1,5 cm sono già compresi. Le pagine da 1 a 6 sono le istruzioni, le altre il cartamodello. Tocca il nome per scaricarlo.',
           cols=['PDF', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], name='Gonna a portafoglio regolabile', pieces='da 1 a 3'),
  look=dict(h='Cosa stai cucendo', lines=['Una gonna midi tagliata come una mezza ruota: si allarga morbida dalla vita. Il pezzo 1 è tutta la gonna.',
            'È aperta davanti. Una metà si avvolge prima davanti a te, l’altra metà va sopra.',
            'Due pieghe dietro e una su ogni davanti stringono la vita. Più giù si aprono.',
            'Un cinturino piegato, il pezzo 2, finisce la vita. Un laccio lungo, il pezzo 3, corre lungo ogni metà del cinturino e pende dalla sua estremità.',
            'Avvolgi i due lacci intorno a te e fai un fiocco. Niente zip, e si regola. Il davanti è {fs} più corto del dietro, apposta.']),
  pieces=dict(h='I 3 pezzi', names=['Gonna', 'Cinturino', 'Striscia del laccio'], cut=['1 sulla piega: tutta la gonna', '1 sulla piega. Teletta: 2 metà', '2 sulla piega: ognuna un laccio di {tie}'],
              tip='Misura ogni pezzo di carta quando è incollato: in larghezza nel punto più largo e lungo la freccia del drittofilo. Se è più di 3 mm diverso dalla tabella, le pagine non sono state stampate al 100%.'),
  words=dict(h='Parole che incontrerai', words=[w for w in G.WORDS if w[0] != 'Impuntura interna']),
  words2=dict(h='Altre parole per questa gonna', words=[('Gonna a portafoglio', 'Una gonna aperta davanti. Le due metà si incrociano e si legano.'), ('Mezza ruota', 'Aperta, la gonna è mezzo anello. Così si allarga senza arricciature.'),
              ('Piega', 'Una piega di stoffa cucita in alto. Stringe la vita e più giù si apre.'), ('Cinturino', 'La striscia piegata in vita. Tiene la gonna e i lacci.'),
              ('Punto di sostegno', 'Una fila di punti appena dentro un bordo curvo, cucita per prima perché il bordo non si allarghi.'), ('Impuntura', 'Una cucitura sul dritto, vicino a un bordo o a una cucitura. Si vede, quindi cucila con cura.'),
              ('Fermatura', 'Pochi punti corti in un punto solo, che tengono uno strato sull’altro.'), ('Asola', 'Un taglietto con punti fitti tutto intorno. Qui ci passa un laccio.'),
              ('Orlo sottile', 'Un orlo piccolissimo, piegato due volte. Segue un bordo curvo senza fare onde.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il piedino normale e il piedino per asole.', 'Forbici da stoffa, forbici da carta, e forbicine appuntite per le tacche.',
             'Spilli, un metro da sarta, un righello lungo, e gesso da sarta o un pennarello lavabile.', 'Un ferro da stiro e l’asse.',
             'Un tavolo grande o un pavimento pulito: il pezzo 1 è largo più di un metro.', 'Una stampante e del nastro adesivo per il PDF.']),
  print=dict(h='Stampa e incolla il PDF', lines=['Stampa la pagina 1 al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere esattamente 5 cm.',
             'Se lo è, stampa il resto nello stesso modo. Dalla pagina 7 ci sono i fogli del cartamodello: A è la gonna 1, B il cinturino 2 e la striscia del laccio 3.',
             'Per ogni foglio, disponi le pagine come nella mappa a pagina 4. Taglia il margine destro e quello in basso di ogni pagina sulla sottile linea della cornice.',
             'Metti quel bordo tagliato sulla linea della cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla. Poi ritaglia i pezzi sulla linea esterna continua.']),
  fit=dict(h='Controlla la lunghezza', lines=['In vita non c’è niente da adattare: la chiudono i lacci. Il cinturino è {we} più lungo della mia vita, più la parte che si avvolge davanti.',
           'Si chiude su una vita da {a} più stretta a {b} più larga della mia.',
           'Tieni il pezzo di carta 1 contro di te, il bordo della vita alla tua vita, e guarda la lunghezza al centro dietro e al bordo davanti.',
           'Più lunga o più corta: aggiungi carta lungo l’orlo, o tagliane via, della stessa misura lungo tutta la curva.'],
           tip='Il davanti è {fs} più corto del dietro apposta. Tienilo così se cambi la lunghezza.'),
  fold=dict(h='Piega la stoffa di traverso', lines=['Prima lava, asciuga e stira la stoffa: la prima volta si restringe. Poi taglia dritte le due estremità, ad angolo retto con la cimosa.',
            'Piegala DI TRAVERSO, non per il lungo: porta un bordo tagliato sull’altro, dritto contro dritto. Ora la piega va dritta da una cimosa all’altra.',
            'Le due cimose stanno una sopra l’altra, su ogni lato. I bordi tagliati stanno insieme all’altra estremità.',
            'Ogni pezzo va con il bordo FOLD su questa piega: il pezzo 1 con il centro dietro, il pezzo 2 con l’estremità del centro dietro, il pezzo 3 con un’estremità. Non tagliare mai lungo la piega.'],
            tip='Perché di traverso? Il pezzo 1 è largo più di un metro: sulla stoffa piegata per il lungo non ci sta.'),
  cut140=dict(h='Stoffa alta 140 cm: dove va ogni pezzo', lines=['Piegata di traverso, i pezzi occupano {u} dalla piega. Due strati: {L} di stoffa. Compra {B}.',
              'I numeri a sinistra sono i cm dalla piega, lungo la cimosa vicina.',
              'Tabella: misura dalla piega lungo la cimosa, e dalla cimosa vicina di traverso. Metti lì il bordo più vicino del pezzo.',
              'Appunta tutto, controlla le frecce del drittofilo, poi taglia sui due strati.'],
              tip='Drittofilo: misura da tutte e due le punte della freccia fino alla cimosa. Le due misure devono essere uguali.'),
  cut150=dict(h='Stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata di traverso, i pezzi occupano {u} dalla piega. Due strati: {L} di stoffa. Compra {B}.',
              'I numeri a sinistra sono i cm dalla piega, lungo la cimosa vicina.',
              'Tabella: misura dalla piega lungo la cimosa, e dalla cimosa vicina di traverso. Metti lì il bordo più vicino del pezzo.',
              'Gli stessi posti della stoffa alta 140 cm: gli ultimi 10 cm restano liberi.']),
  inter=dict(h='La teletta', lines=['Piega la teletta in due per il lungo, lato colla dentro: il lato colla è ruvido o lucido.',
             'Taglia il pezzo 2 una volta sui due strati, a mezzo centimetro dalla piega, non sulla piega. Così ottieni le due metà del cinturino. Occupano {L}: compra {B}.',
             'Tutto il cinturino ha la teletta: le due metà si toccano al suo centro dietro.']),
  mark=dict(h='Taglia e segna', lines=['Taglia sulla linea continua, sui due strati, con tagli lunghi e regolari.', 'Fai un taglietto di 3 mm in ogni tacca. Non più profondo.',
            'Il pezzo 1 ha due linee per ogni piega, lunghe 8 cm, che partono ognuna da una tacca. Apri la gonna, con il dritto in su.',
            'Disegna ogni linea con il gesso e un righello: 2 pieghe dietro, 1 su ogni davanti. Il cinturino 2 ha le tacche su tutti e due i bordi lunghi.',
            'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai quale è quale.']),
  sew1=dict(h='Prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo se il passo non dice altro: segui la linea 1,5 sulla placca dell’ago.',
            'All’inizio e alla fine di ogni cucitura, fai 3 punti indietro e poi di nuovo avanti, così non si apre.',
            'Punto di sostegno sulla vita dell’1: una fila di punti a 1,2 cm dal bordo, lungo tutta la curva, da un bordo davanti all’altro. Non tirare la stoffa.',
            'Mentre lavori tieni la gonna piatta sul tavolo: un bordo curvo si allarga facilmente.'],
            tip='Stira ogni cucitura appena cucita, prima del passo dopo. È quello che fa più differenza.'),
  sew2=dict(h='Prepara il cinturino', lines=['Stendi il cinturino 2 aperto, con il rovescio in su. Appoggia sopra le due metà di teletta, colla in giù, che si toccano al centro dietro.',
            'Premi ogni punto per 10 secondi con il ferro caldo. Sollevalo per spostarlo, non farlo scivolare.',
            'Piega il cinturino a metà per il lungo sulla linea di piega, rovescio contro rovescio, e stira. Questa piega è il bordo in alto del cinturino.',
            'Riaprilo. Lungo un bordo lungo, stira 1,5 cm verso il rovescio: questo è il bordo interno.']),
  sew3=dict(h='Le pieghe', lines=['Ci sono 4 pieghe: una per lato del centro dietro, e una su ogni davanti.',
            'Sul dritto, piega la stoffa sulla linea di piega.',
            'Porta quella piega sull’altra linea, verso il fianco. Appuntala in vita e 8 cm più giù.',
            'Cuci di traverso in cima a ogni piega, a 1 cm dal bordo, per tenerla. Stira le pieghe per 8 cm, non di più.']),
  sew4=dict(h='I bordi davanti', lines=['Ripiega 1 cm di un bordo davanti verso il rovescio e stira.', 'Ripiega ancora 1 cm e stira di nuovo: ora il bordo tagliato è nascosto dentro.',
            'Appunta e cuci vicino alla piega interna, dalla vita all’orlo.', 'Fai lo stesso sull’altro bordo davanti.']),
  sew5=dict(h='Appunta il cinturino', lines=['Stendi la gonna con il dritto in su. Appoggia sopra il cinturino a faccia in giù: dritto contro dritto.',
            'Metti il bordo lungo senza la piega stirata sul bordo della vita. Fai combaciare prima i centri dietro, poi ogni tacca.',
            'Il cinturino sporge 1,5 cm oltre ogni bordo davanti.',
            'La vita è curva e il cinturino è dritto: appunta ogni 5 cm, tenendo la gonna piatta sotto il cinturino.']),
  sew6=dict(h='Cuci il cinturino', lines=['Cuci con il cinturino sopra, a 1,5 cm dal bordo, da un’estremità all’altra.', 'Rifila la cucitura a 7 mm.',
            'Ribalta il cinturino in su, lontano dalla gonna. Stira la cucitura in su, dentro il cinturino.']),
  sew7=dict(h='Chiudi le estremità', lines=['Piega un’estremità del cinturino sulla linea di piega, dritto contro dritto. Il bordo stirato sta appena sopra la cucitura.',
            'Cuci dritto di traverso, in linea con il bordo davanti della gonna.', 'Taglia via l’angolo, vicino ai punti. Rigira l’estremità sul dritto e spingi fuori l’angolo con delicatezza.',
            'Fai lo stesso all’altra estremità.']),
  sew8=dict(h='Finisci il cinturino', lines=['Piega il cinturino verso l’interno sulla linea di piega. Il bordo stirato sta appena sopra la cucitura e la copre.',
            'Appuntalo dal dritto ogni 5 cm, prendendo il bordo sotto.', 'Dal dritto, cuci sul cinturino a 2 mm sopra la cucitura, da un’estremità all’altra. Controlla dentro: i punti devono prendere il bordo dappertutto.',
            'Stira il cinturino.']),
  sew9=dict(h='Fai i lacci', lines=['Stira la striscia 3 a metà per il lungo, poi riaprila. A un’estremità, ripiega dentro 1 cm e stira: questa estremità pende.',
            'Porta i due bordi lunghi alla linea centrale e stira. Piega ancora a metà: il laccio è largo 1 cm, senza bordi tagliati fuori.',
            'Cuci vicino ai due bordi lunghi, per tutta la lunghezza.', 'Fai il secondo laccio nello stesso modo.']),
  sew10=dict(h='L’asola', lines=['Scegli una metà della gonna: sarà la metà sopra. Metti uno spillo nel suo cinturino.',
             'Su quella metà, alla tacca del fianco, disegna una linea lunga 1,5 cm lungo il centro del cinturino.', 'Cuci un’asola sulla linea con il piedino per asole.',
             'Metti uno spillo di traverso a ogni estremità e aprila tra gli spilli con le forbicine appuntite.'],
             tip='La macchina non fa le asole? Cuci uno zigzag stretto e fitto ai due lati della linea e qualche punto di traverso a ogni estremità. Poi aprila.'),
  sew11=dict(h='Appunta i lacci', lines=['Stendi la gonna con il dritto in su, il cinturino piatto. Prendi un laccio.',
             'Lascia pendere la sua estremità ripiegata {tail} oltre la fine del cinturino. Stendi il resto lungo il centro del cinturino fino al centro dietro, e appuntalo lì e su ogni piega.',
             'Fai lo stesso sull’altra metà. Al centro dietro i due lacci si sovrappongono: ripiega sotto la seconda estremità e mettila sopra la prima.',
             'Sulla metà sopra il laccio passa sopra l’asola e la nasconde. Va bene così.']),
  sew12=dict(h='Ferma i lacci', lines=['Scegli uno zigzag stretto con punti molto corti.', 'Cuci qualche punto di traverso su ogni laccio alla fine del cinturino, sulla piega davanti, sulla piega dietro e al centro dietro.',
             'Non cucire sopra l’asola: da lì esce l’altro laccio.', 'Tra queste fermature il laccio resta libero.']),
  sew13=dict(h='Lasciala appesa, poi pareggia l’orlo', lines=['Una mezza ruota si allunga dove la stoffa va in sbieco. Appendi la gonna per il cinturino per un giorno.',
             'Piegala in due al centro dietro, i bordi davanti insieme, e stendila piatta.', 'Appoggia sopra il pezzo di carta 1, vita sulla vita.',
             'Dove la stoffa va oltre l’orlo della carta, tagliala pari alla carta.']),
  sew14=dict(h='L’orlo', lines=['Cuci lungo tutto l’orlo, a 1 cm dal bordo, da un bordo davanti all’altro.', 'Ripiega l’orlo su questa linea verso il rovescio e stira. Cuci a 2 mm dalla piega.',
             'Rifila la stoffa vicino a questi punti, senza tagliarli.', 'Ripiega ancora una volta, stira, e cuci sull’ultima cucitura. Stira tutta la gonna. Fatto!']),
  wear=dict(h='Come si indossa', lines=['Tieni la gonna dietro di te, il cinturino in vita.', 'Avvolgi prima la metà sotto davanti a te. La sua estremità arriva all’altro fianco.',
            'Fai uscire il suo laccio dall’asola e portalo dietro la schiena.', 'Avvolgi sopra la metà sopra. Lega i due lacci con un fiocco dove finisce la metà sopra.'],
            tip='Tira i lacci di più o di meno: la gonna si chiude su una vita da {a} più stretta a {b} più larga della mia.')),
 'de': dict(title='Verstellbarer Midi-Wickelrock in meiner Größe', desc='Mein eigener Schnitt für einen wadenlangen Wickelrock als Halbteller, mit Falten, doppeltem Bund und langen Bändern, nach einem YouTube-Video von Dressmaking Amóre: das PDF, der Stoff, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Verstellbarer Wickelrock', lead='Ein wadenlanger Halbtellerrock zum Wickeln, in der Taille gebunden. Mein Schnitt in meiner Größe, jeder Schritt erklärt für den ersten Rock.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.', level='Neu: Falten, ein doppelter Bund, lange Bänder und ein schmaler Saum an einer Rundung. Kein Reißverschluss.', who='Dressmaking Amóre auf YouTube'),
  fabric=dict(h='Der Stoff', lead='Ein Stoff für den ganzen Rock, den Bund und die Bänder. Kein Futter.',
              rows=[('Gut', 'Ein leichter, weicher, nicht dehnbarer Webstoff, der in Falten fällt: Viskose-Challis, Baumwoll-Batist oder Voile, Leinen oder Leinen mit Viskose, Baumwoll-Musselin. Der Rock im Video ist aus cremefarbenem Satin: schön, aber rutschig für den ersten Rock.'),
                    ('Gewicht', 'Leicht bis mittel: etwa 100 bis 180 g pro Quadratmeter.'),
                    ('Lieber nicht', 'Steife Stoffe wie Jeans oder Canvas: Sie stehen ab. Dehnbare Strickstoffe wie Jersey. Drucke mit oben und unten, und Samt: Beim Tellerrock dreht sich der Stoff um dich herum, sie liegen dann seitlich.'),
                    ('Test', 'Halt einen Meter Stoff an einer Ecke hoch. Er soll in weichen Falten fallen, nicht wie ein Kegel abstehen.')],
              extra=[('Einlage', 'Leichte gewebte Bügeleinlage, 90 cm breit: {i}. Nur für den Bund.'), ('Garn', 'Eine Rolle Polyestergarn in der Farbe des Stoffs.'),
                     ('Maschine', 'Eine Nähmaschine, die Knopflöcher näht. Die meisten können das. Wenn nicht, sagt Schritt 10, was zu tun ist.')],
              tip='Jede Menge ist die kürzeste Anordnung auf dem quer gefalteten Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Für die übliche Faltung der Länge nach ist der Rock zu breit.'),
  credit=dict(h='Woher er kommt', lines=['Der Rock ist der Wickelrock Vienna von Dressmaking Amóre. Sie verkauft den Schnitt in allen Größen, mit ihrer eigenen Anleitung, in {shop}.',
              'Ihr Video zeigt, wie sie ihn zeichnet und näht: {video}. Es läuft auf der ersten Seite.',
              'Diese Anleitung und mein PDF sind nicht ihr Schnitt. Ich habe meinen eigenen in meiner Größe nach dem gezeichnet, was das Video zeigt. Auch die Zeichnungen und die Worte sind meine.',
              'Manches zeigt das Video nicht genau, also habe ich es gewählt: die Größe der Falten, die Breite des Bunds, die Länge der Bänder.'],
              tip='Für eine andere Größe oder ihre ganze Anleitung kauf ihren Schnitt.', links=('ihrem Shop', 'das Video auf YouTube')),
  pdf=dict(h='Das PDF', lead='In Originalgröße auf A4, nur schwarz. 1,5 cm Nahtzugabe, 2 cm an den vorderen Kanten und 1,5 cm Saum sind schon drin. Die Seiten 1 bis 6 sind die Anleitung, der Rest der Schnitt. Tipp auf den Namen, um es zu laden.',
           cols=['PDF', 'Teile', 'Stoff, 140 / 150 cm breit'], name='Verstellbarer Wickelrock', pieces='1 bis 3'),
  look=dict(h='Was du nähst', lines=['Ein wadenlanger Rock aus einem halben Kreis: Er schwingt weich von der Taille aus. Teil 1 ist der ganze Rock.',
            'Er ist vorn offen. Eine Hälfte legst du zuerst vorn um dich, die andere kommt darüber.',
            'Zwei Falten hinten und je eine vorn nehmen die Weite an der Taille ein. Weiter unten öffnen sie sich.',
            'Ein doppelter Bund, Teil 2, schließt die Taille ab. Ein langes Band, Teil 3, läuft an jeder Hälfte des Bunds entlang und hängt an seinem Ende heraus.',
            'Wickel beide Bänder um dich und binde eine Schleife. Kein Reißverschluss, und er ist verstellbar. Vorn ist er absichtlich {fs} kürzer als hinten.']),
  pieces=dict(h='Die 3 Teile', names=['Rock', 'Bund', 'Bandstreifen'], cut=['1 im Bruch: der ganze Rock', '1 im Bruch. Einlage: 2 Hälften', '2 im Bruch: jedes ein Band von {tie}'],
              tip='Miss jedes Papierteil, wenn es geklebt ist: quer an der breitesten Stelle und entlang des Fadenlauf-Pfeils. Weicht es mehr als 3 mm von der Tabelle ab, wurden die Seiten nicht in 100 % gedruckt.'),
  words=dict(h='Wörter, die vorkommen', words=[w for w in G.WORDS if w[0] != 'Unterstoppen']),
  words2=dict(h='Noch mehr Wörter für diesen Rock', words=[('Wickelrock', 'Ein Rock, der vorn offen ist. Seine zwei Hälften überkreuzen sich und werden gebunden.'), ('Halbteller', 'Offen ist der Rock ein halber Ring. So schwingt er ohne Kräuseln.'),
              ('Falte', 'Ein Stück Stoff, gefaltet und oben festgenäht. Sie nimmt an der Taille Weite ein und öffnet sich weiter unten.'), ('Bund', 'Der gefaltete Streifen an der Taille. Er hält den Rock und die Bänder.'),
              ('Stütznaht', 'Eine Stichreihe knapp innerhalb einer runden Kante, zuerst genäht, damit sich die Kante nicht dehnt.'), ('Absteppen', 'Auf der rechten Seite nähen, nah an einer Kante oder Naht. Man sieht es, also schön gerade nähen.'),
              ('Riegel', 'Ein paar kurze Stiche an einer Stelle, die eine Lage an der anderen festhalten.'), ('Knopfloch', 'Ein kurzer Schlitz mit dichten Stichen rundherum. Hier geht ein Band hindurch.'),
              ('Rollsaum', 'Ein sehr schmaler, doppelt gelegter Saum. Er folgt einer runden Kante, ohne Wellen.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit Normalfuß und Knopflochfuß.', 'Stoffschere, Papierschere, und eine kleine spitze Schere für die Knipser.',
             'Stecknadeln, ein Maßband, ein langes Lineal, und Schneiderkreide oder ein auswaschbarer Stift.', 'Ein Bügeleisen und ein Bügelbrett.',
             'Ein großer Tisch oder ein sauberer Boden: Teil 1 ist über einen Meter breit.', 'Ein Drucker und Klebeband für das PDF.']),
  print=dict(h='PDF drucken und kleben', lines=['Druck Seite 1 in 100 % oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: Es muss genau 5 cm groß sein.',
             'Wenn ja, druck den Rest genauso. Ab Seite 7 kommen die Schnittbögen: A ist der Rock 1, B der Bund 2 und der Bandstreifen 3.',
             'Leg für jeden Bogen die Seiten wie in der Karte auf Seite 4. Schneide bei jeder Seite den rechten und den unteren Rand an der dünnen Rahmenlinie ab.',
             'Leg diese Kante auf die Rahmenlinie der nächsten Seite, so dass die zwei Hälften jeder nummerierten Raute zusammenpassen, und kleb. Dann schneide die Teile an der durchgezogenen Außenlinie aus.']),
  fit=dict(h='Die Länge prüfen', lines=['An der Taille gibt es nichts anzupassen: Die Bänder schließen den Rock. Der Bund ist {we} länger als meine Taille, plus dem Teil, der sich vorn überlappt.',
           'Er schließt an einer Taille von {a} enger bis {b} weiter als meine.',
           'Halt Papierteil 1 an dich, die Taillenkante an deiner Taille, und schau dir die Länge in der hinteren Mitte und an der vorderen Kante an.',
           'Länger oder kürzer: Kleb am Saum Papier an oder schneide etwas ab, überall gleich viel, der Rundung entlang.'],
           tip='Vorn ist der Rock absichtlich {fs} kürzer als hinten. Lass es so, wenn du die Länge änderst.'),
  fold=dict(h='Den Stoff quer falten', lines=['Stoff zuerst waschen, trocknen und bügeln: Beim ersten Mal läuft er ein. Dann beide Enden gerade abschneiden, im rechten Winkel zur Webkante.',
            'Falte ihn QUER, nicht der Länge nach: Leg eine Schnittkante auf die andere, rechts auf rechts. Der Bruch läuft jetzt gerade von Webkante zu Webkante.',
            'Die zwei Webkanten liegen auf jeder Seite aufeinander. Die Schnittkanten liegen am anderen Ende zusammen.',
            'Jedes Teil kommt mit seiner FOLD-Kante an diesen Bruch: Teil 1 mit der hinteren Mitte, Teil 2 mit dem Ende der hinteren Mitte, Teil 3 mit einem Ende. Nie am Bruch schneiden.'],
            tip='Warum quer? Teil 1 ist über einen Meter breit: Auf der Länge nach gefaltetem Stoff hat es keinen Platz.'),
  cut140=dict(h='Stoff 140 cm breit: wo jedes Teil liegt', lines=['Quer gefaltet brauchen die Teile {u} ab dem Bruch. Zwei Lagen: {L} Stoff. Kauf {B}.',
              'Die Zahlen links sind cm vom Bruch, entlang der nahen Webkante.',
              'Tabelle: Miss vom Bruch entlang der Webkante, und von der nahen Webkante quer. Leg die nächste Kante des Teils dorthin.',
              'Alles feststecken, die Fadenlauf-Pfeile prüfen, dann durch beide Lagen schneiden.'],
              tip='Fadenlauf: Miss von beiden Enden des Pfeils bis zur Webkante. Beide Maße müssen gleich sein.'),
  cut150=dict(h='Stoff 150 cm breit: wo jedes Teil liegt', lines=['Quer gefaltet brauchen die Teile {u} ab dem Bruch. Zwei Lagen: {L} Stoff. Kauf {B}.',
              'Die Zahlen links sind cm vom Bruch, entlang der nahen Webkante.',
              'Tabelle: Miss vom Bruch entlang der Webkante, und von der nahen Webkante quer. Leg die nächste Kante des Teils dorthin.',
              'Dieselben Plätze wie bei 140 cm breitem Stoff: Die letzten 10 cm bleiben frei.']),
  inter=dict(h='Die Einlage', lines=['Leg die Einlage der Länge nach doppelt, Klebeseite innen: Die Klebeseite fühlt sich rau an oder glänzt.',
             'Schneide Teil 2 einmal durch beide Lagen, einen halben Zentimeter neben dem Bruch, nicht im Bruch. Das gibt die zwei Hälften des Bunds. Sie brauchen {L}: kauf {B}.',
             'Der ganze Bund bekommt Einlage: Die zwei Hälften treffen sich in seiner hinteren Mitte.']),
  mark=dict(h='Zuschneiden und markieren', lines=['Schneide an der durchgezogenen Linie durch beide Lagen, mit langen ruhigen Schnitten.', 'Schneide jeden Knipser 3 mm ein. Nicht tiefer.',
            'Teil 1 hat für jede Falte zwei Linien, 8 cm lang, jede beginnt an einem Knipser. Klapp den Rock auf, rechte Seite oben.',
            'Zeichne jede Linie mit Kreide und Lineal: 2 Falten hinten, je 1 vorn. Der Bund 2 hat seine Knipser an beiden langen Kanten.',
            'Lass das Papier an jedem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist.']),
  sew1=dict(h='Bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, wenn der Schritt nichts anderes sagt: Folg der Linie 1,5 auf der Stichplatte.',
            'Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor, damit sie nicht aufgeht.',
            'Stütznaht an der Taille von 1: eine Stichreihe 1,2 cm von der Kante, die ganze Rundung entlang, von einer vorderen Kante zur anderen. Zieh nicht am Stoff.',
            'Lass den Rock beim Arbeiten flach auf dem Tisch liegen: Eine runde Kante dehnt sich leicht.'],
            tip='Bügle jede Naht gleich nach dem Nähen, vor dem nächsten Schritt. Das macht den größten Unterschied.'),
  sew2=dict(h='Den Bund vorbereiten', lines=['Leg den Bund 2 offen hin, linke Seite oben. Leg die zwei Einlage-Hälften darauf, Kleber nach unten, in der hinteren Mitte aneinander.',
            'Drück jede Stelle 10 Sekunden mit dem heißen Bügeleisen. Heb es zum Weitersetzen an, nicht schieben.',
            'Falte den Bund an seiner Faltlinie der Länge nach halb, links auf links, und bügle. Dieser Bruch ist die obere Kante des Bunds.',
            'Klapp ihn wieder auf. An einer langen Kante 1,5 cm zur linken Seite umbügeln: Das ist die innere Kante.']),
  sew3=dict(h='Die Falten', lines=['Es gibt 4 Falten: je eine neben der hinteren Mitte, und je eine vorn.',
            'Falte den Stoff auf der rechten Seite an der Faltlinie.',
            'Leg diesen Bruch auf die andere Linie, zur Seite hin. Steck ihn an der Taille und 8 cm tiefer fest.',
            'Näh oben quer über jede Falte, 1 cm von der Kante, damit sie hält. Bügle die Falten 8 cm weit, nicht weiter.']),
  sew4=dict(h='Die vorderen Kanten', lines=['Leg 1 cm einer vorderen Kante zur linken Seite um und bügle.', 'Leg nochmal 1 cm um und bügle wieder: Die Schnittkante ist jetzt innen versteckt.',
            'Steck fest und näh nah am inneren Bruch, von der Taille bis zum Saum.', 'Die andere vordere Kante genauso.']),
  sew5=dict(h='Den Bund feststecken', lines=['Leg den Rock mit der rechten Seite nach oben. Leg den Bund mit der rechten Seite nach unten darauf: rechts auf rechts.',
            'Leg die lange Kante ohne den umgebügelten Rand an die Taillenkante des Rocks. Zuerst die hinteren Mitten aufeinander, dann jeden Knipser.',
            'Der Bund steht an jeder vorderen Kante 1,5 cm über.',
            'Die Taille ist rund und der Bund gerade: Steck alle 5 cm und halt den Rock unter dem Bund flach.']),
  sew6=dict(h='Den Bund annähen', lines=['Näh mit dem Bund oben, 1,5 cm von der Kante, von einem Ende zum anderen.', 'Schneide die Nahtzugabe auf 7 mm zurück.',
            'Klapp den Bund nach oben, weg vom Rock. Bügle die Naht nach oben, in den Bund.']),
  sew7=dict(h='Die Enden schließen', lines=['Falte ein Ende des Bunds an seiner Faltlinie, rechts auf rechts. Die umgebügelte Kante liegt knapp über der Naht.',
            'Näh gerade quer über das Ende, in einer Linie mit der vorderen Kante des Rocks.', 'Schneide die Ecke knapp neben den Stichen ab. Wende das Ende und drück die Ecke vorsichtig heraus.',
            'Das andere Ende genauso.']),
  sew8=dict(h='Den Bund fertig machen', lines=['Falte den Bund an seiner Faltlinie nach innen. Die umgebügelte Kante liegt knapp über der Naht und deckt sie.',
            'Steck sie von außen alle 5 cm fest und fass dabei die Kante darunter.', 'Näh von außen auf dem Bund 2 mm über der Naht, von einem Ende zum anderen. Schau innen nach: Die Stiche müssen die Kante überall fassen.',
            'Bügle den Bund.']),
  sew9=dict(h='Die Bänder nähen', lines=['Bügle Streifen 3 der Länge nach halb und klapp ihn wieder auf. Schlag an einem Ende 1 cm ein und bügle: Dieses Ende hängt später.',
            'Falte beide langen Kanten zur Mittellinie und bügle. Nochmal halb falten: Das Band ist 1 cm breit, ohne offene Kanten außen.',
            'Näh nah an beiden langen Kanten, die ganze Länge.', 'Das zweite Band genauso.']),
  sew10=dict(h='Das Knopfloch', lines=['Such dir eine Hälfte des Rocks aus: Sie wird die obere Hälfte. Steck eine Nadel in ihren Bund.',
             'Zeichne auf dieser Hälfte, am Seiten-Knipser, eine Linie von 1,5 cm entlang der Mitte des Bunds.', 'Näh mit dem Knopflochfuß ein Knopfloch auf die Linie.',
             'Steck quer an jedes Ende eine Nadel und schneide es zwischen den Nadeln mit der kleinen spitzen Schere auf.'],
             tip='Kein Knopflochstich? Näh auf beiden Seiten der Linie einen schmalen, dichten Zickzack und ein paar Stiche quer über jedes Ende. Dann aufschneiden.'),
  sew11=dict(h='Die Bänder feststecken', lines=['Leg den Rock mit der rechten Seite nach oben, den Bund flach. Nimm ein Band.',
             'Lass sein eingeschlagenes Ende {tail} über das Ende des Bunds hängen. Leg den Rest entlang der Mitte des Bunds bis zur hinteren Mitte und steck es dort und an jeder Falte fest.',
             'Auf der anderen Hälfte genauso. In der hinteren Mitte überlappen sich die zwei Bänder: Schlag das zweite Ende ein und leg es über das erste.',
             'Auf der oberen Hälfte läuft das Band über das Knopfloch und versteckt es. Das ist richtig so.']),
  sew12=dict(h='Die Bänder annähen', lines=['Stell einen schmalen Zickzack mit sehr kurzen Stichen ein.', 'Näh ein paar Stiche quer über jedes Band: am Ende des Bunds, an der vorderen Falte, an der hinteren Falte und in der hinteren Mitte.',
             'Näh nicht über das Knopfloch: Dort kommt das andere Band heraus.', 'Zwischen diesen Riegeln bleibt das Band lose.']),
  sew13=dict(h='Hängen lassen, dann den Saum begradigen', lines=['Ein Halbteller zieht sich dort in die Länge, wo der Stoff schräg läuft. Häng den Rock einen Tag am Bund auf.',
             'Falte ihn in der hinteren Mitte, die vorderen Kanten aufeinander, und leg ihn flach hin.', 'Leg Papierteil 1 darauf, Taille auf Taille.',
             'Wo der Stoff über den Saum des Papiers hinausgeht, schneide ihn bündig mit dem Papier ab.']),
  sew14=dict(h='Der Saum', lines=['Näh den ganzen Saum entlang, 1 cm von der Kante, von einer vorderen Kante zur anderen.', 'Schlag den Saum an dieser Linie zur linken Seite um und bügle. Näh 2 mm vom Bruch.',
             'Schneide den Stoff knapp neben diesen Stichen ab, ohne sie zu treffen.', 'Noch einmal umschlagen, bügeln und auf der letzten Naht nähen. Bügle den ganzen Rock. Fertig!']),
  wear=dict(h='So trägst du ihn', lines=['Halt den Rock hinter dich, den Bund an der Taille.', 'Leg zuerst die untere Hälfte vorn um dich. Ihr Ende reicht bis zu deiner anderen Seite.',
            'Zieh ihr Band durch das Knopfloch nach außen und führ es um den Rücken.', 'Leg die obere Hälfte darüber. Bind die zwei Bänder zu einer Schleife, wo die obere Hälfte endet.'],
            tip='Zieh die Bänder fester oder lockerer: Der Rock schließt an einer Taille von {a} enger bis {b} weiter als meine.'))}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t.get('lines', [])], **({'tip': t['tip'].format(**k)} if t.get('tip') else {}))

def cover(t):
    real = G.embed('youtube', YT, t['h'])
    return G.cover(t, skirt_svg(t['h'], 'cov', True), real, a_(VIDEO, t['who']), NUM['level'], t['level'])

def where_lt(sid, key, t):
    "the interfacing: folded lengthways like every other guide's fabric, so guidekit draws it"
    lt = D['layouts'][key]
    w = dict(fold=W['fold'].lower() if L != 'de' else 'Bruch', long=W['long'], buy=W['buy'].format(x=mm(B[key])), half=(W['half'][0].format(w=fmt(lt['width'], 0)), W['half'][1]))
    return G.where_slide(sid, dict(fill(t, L=LEN_(key), B=mm(B[key])), _lt=lt), G.lay_svg(lt, t['h'], w, cls='lay sq'))

def slides():
    t = X; p = t['pdf']; f = t['fabric']; ps = t['pieces']; sz = NUM['size']; lk = t['credit']['links']
    adj = dict(a=cm(-NUM['adjust'][0]), b=cm(NUM['adjust'][1]), we=cm(NUM['waist_ease']), fs=cm(NUM['front_shorter']), tail=cm(NUM['tail']))
    fab = G.fabric_slide('fabric', f, f['rows'], {'fabric': (B['fabric140'], B['fabric150'])}, [(a, b.format(i=mm(B['interfacing90']))) for a, b in f['extra']])
    pdf = table('pdf', p, p['cols'], [[f'<a href="{up}{PDF}" download>{p["name"]}</a>', p['pieces'], f'{mm(B["fabric140"])} / {mm(B["fabric150"])}']])
    cuts = [c.format(tie=cm(NUM['tie'])) for c in ps['cut']]
    prow = [(str(i + 1), n, c, sz[str(i + 1)]) for i, (n, c) in enumerate(zip(ps['names'], cuts))]
    xl = lambda k: dict(u=cm(D['layouts'][k]['used']), L=LEN_(k), B=mm(B[k]))
    s = lambda i, pic=None: slide(i, fill(t[i], **adj), pic(t[i]['h']) if pic else None)
    return [cover(t['cover']), fab, slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), video=a_(VIDEO, lk[1]))), pdf,
            slide('look', fill(t['look'], **adj), skirt_svg(t['look']['h'])),
            G.pieces_slide('pieces', ps, prow, pieces_svg(ps['h'])),
            G.words_slide('words', t['words']), G.words_slide('words2', t['words2']), slide('tools', t['tools']), slide('print', t['print']),
            slide('fit', fill(t['fit'], **adj)), slide('fold', t['fold'], fold_svg(t['fold']['h'])),
            where_x('cut140', 'fabric140', fill(t['cut140'], **xl('fabric140'))), where_x('cut150', 'fabric150', fill(t['cut150'], **xl('fabric150'))),
            where_lt('inter', 'interfacing90', t['inter']),
            slide('mark', t['mark'], pieces_svg(t['mark']['h'], True)),
            s('sew1', stay_svg), s('sew2', band_prep_svg), s('sew3', pleat_svg), s('sew4', edge_svg), s('sew5', band_on_svg), s('sew6', band_sew_svg),
            s('sew7', band_end_svg), s('sew8', band_finish_svg), s('sew9', ties_make_svg), s('sew10', hole_svg), s('sew11', ties_svg),
            s('sew12', lambda h: ties_svg(h, True)), s('sew13', hem_level_svg), s('sew14', narrow_svg), s('wear', wear_svg)]

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a,.tip a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.lays svg.lay{max-height:calc(100dvh - 470px)}
.lays svg.lay.sq{min-width:0;max-width:440px;margin-inline:auto}
.xlay .wtop{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
@media(min-width:821px){.xlay svg.lay{min-width:0;max-height:max(calc(100dvh - 380px),300px)}}
@media(max-width:820px){.xlay .wtop{grid-template-columns:minmax(0,1fr)}.xlay svg.lay{min-width:0}}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · level 2 of 5 · reads aloud', 'Adjustable wrap skirt', 'My pattern in my size for a midi half-circle wrap skirt with pleats, a folded band and long ties, from a YouTube video by Dressmaking Amóre. The fabric, where each piece goes, and every step for a beginner.', 'Open the guide', 'Skirt (PDF)'),
         'it': ('Cartamodello e guida · livello 2 su 5 · si legge ad alta voce', 'Gonna a portafoglio regolabile', 'Il mio cartamodello nella mia taglia per una gonna midi a portafoglio a mezza ruota, con pieghe, cinturino piegato e lacci lunghi, da un video YouTube di Dressmaking Amóre. La stoffa, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', 'Gonna (PDF)'),
         'de': ('Schnitt und Anleitung · Stufe 2 von 5 · liest sich vor', 'Verstellbarer Wickelrock', 'Mein Schnitt in meiner Größe für einen wadenlangen Wickelrock als Halbteller, mit Falten, doppeltem Bund und langen Bändern, nach einem YouTube-Video von Dressmaking Amóre. Der Stoff, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', 'Rock (PDF)')}[lang]
    u = f'{up_}wrap-skirt/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo wrap" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("youtube", YT, "Dressmaking Amóre", lang, "50% 50%")}{skirt_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a><a href="{up_}wrap-skirt/{PDF}" download>{T[4]}</a></p></div></li>')

def build():
    t = X; S = slides()
    assert [re.search(r'id="([^"]+)"', s_).group(1) for s_ in S] == IDS
    for s_ in S: assert '\u2013' not in s_ and '\u2014' not in s_, 'no en or em dashes'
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
    d = os.path.join(OUT, 'wrap-skirt', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('wrap-skirt', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
