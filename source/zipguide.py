"""Sewing in a zip the easy way: a regular zip centred on a seam, as Fiona Kristin shows it in her YouTube Short 38Ewv1dwIp0.
Close the seam first, press it open, lay the zip face down on it, sew round the zip with the zipper foot, then unpick the
seam over the zip. Asked for on 31 December 2026: "make a resource for the website out of this with screenshots and link and graphics".
Builds zip/ in one language: GUIDE_LANG=en|it|de python3 zipguide.py <site folder>
The homepage card comes from card(), called by home.py, in the techniques category. Every drawing is mine, in the light style of
guidekit.py, with the two pieces numbered 1 and 2. The screenshots are the frames YouTube itself publishes for the Short
(i.ytimg.com), loaded from there and never copied into the repo; every step links to its second in the video."""
from flags import FLAG,ORDER
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
URL = 'https://laura-guerinoni.github.io/Sewing/zip/'
YT, WHO = '38Ewv1dwIp0', 'Fiona Kristin'
VIDEO = f'https://www.youtube.com/shorts/{YT}'
at = lambda s: f'https://www.youtube.com/watch?v={YT}&t={s}s'                 # the video at that second
SHOT = lambda n: f'https://i.ytimg.com/vi/{YT}/{n}.jpg'                       # a frame YouTube publishes for the Short
mmss = lambda s: f'{s // 60}:{s % 60:02d}'
INK, RED, EDGE, GREY = G.INK, G.RED, G.EDGE, G.GREY
FAB, WRONGF, ALLOW = '#f2e9dd', '#fbf8f3', '#f3ece2'                         # right side, wrong side, the seam allowances
TAPE, TAPE_E, TEETH, METAL, PINH, RIP = '#dcefe9', '#9cc5b8', '#6fa697', '#d6d6d6', '#e8a7a7', '#d9cdea'
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'

# the panel every drawing is built on: the two pieces side by side, 68 by 102, 4 units to a centimetre
XS, PW, PH = 34, 68, 102                                                       # the seam, the width, the height
ZT, ZS, ZA, ZE = 4, 74, 77, 80                                                 # zip begins 1 cm down, its stop, the stitches across, the tape's end
D, A, TH = 3.2, 6, 4.6                                                         # stitches from the middle, the 1.5 cm allowance, half the tape

W = {'en': dict(rst=('Right sides together', '1 below, 2 on top'), pins=('Pins', 'or clips'), line15=('Sew at 1.5 cm', 'the whole edge'), mark=('A mark', 'where the zip will end'),
                wrong=('Wrong side', 'the inside'), open_=('Allowances open', '1.5 cm each side'), seam=('The seam', 'straight in the middle'), side=('Seen from the side', 'pressed open and flat'),
                cm1=('1 cm', 'from the top edge to the zip'), face=('Zip face down', 'its teeth on the seam'), pinx=('Pins across', 'on both sides'),
                back=('Then go back up', 'on the other side'), along=('Down along the tape', 'next to the teeth'), corner=('At each corner', 'needle down, foot up, turn'), across=('Slowly across the zip', 'below the stop'),
                rip=('Unpick the middle', 'down to the stitches across'), opened=('Open the zip', 'done'), good=('Right', 'the same on both sides'), bad=('Crooked', 'one line closer, tape shows'),
                steps=[('1  Close', 'the seam'), ('2  Press', 'it open'), ('3  Sew the zip', 'on the wrong side'), ('4  Unpick', 'over the zip')],
                zipc=('Centred zip', 'teeth in the middle'), stit=('Stitched round', 'you see it outside'), shut=('Still closed', 'below the zip'),
                items=[('Regular zip', 'plastic coil'), ('Zipper foot', 'narrow'), ('Seam ripper', 'or small scissors'), ('Pins', 'or clips'), ('Iron', ''), ('Two pieces', '1 and 2')]),
     'it': dict(rst=('Dritto contro dritto', '1 sotto, 2 sopra'), pins=('Spilli', 'o mollette'), line15=('Cuci a 1,5 cm', 'tutto il bordo'), mark=('Un segno', 'dove finirà la zip'),
                wrong=('Rovescio', 'il lato dentro'), open_=('Margini aperti', '1,5 cm per lato'), seam=('La cucitura', 'dritta nel mezzo'), side=('Visto di lato', 'aperti e stirati piatti'),
                cm1=('1 cm', 'dal bordo alto alla zip'), face=('Zip a faccia in giù', 'i dentini sulla cucitura'), pinx=('Spilli di traverso', 'su tutti e due i lati'),
                back=('Poi risali', 'dall’altra parte'), along=('Giù lungo il nastro', 'accanto ai dentini'), corner=('In ogni angolo', 'ago giù, piedino su, gira'), across=('Piano sopra la zip', 'sotto il fermo'),
                rip=('Scuci in mezzo', 'fino ai punti in basso'), opened=('Apri la zip', 'fatto'), good=('Giusto', 'uguale dai due lati'), bad=('Storto', 'una riga più vicina, si vede il nastro'),
                steps=[('1  Chiudi', 'la cucitura'), ('2  Stira', 'aperta'), ('3  Cuci la zip', 'sul rovescio'), ('4  Scuci', 'sopra la zip')],
                zipc=('Zip centrata', 'dentini nel mezzo'), stit=('Cucita intorno', 'si vede sul dritto'), shut=('Resta chiusa', 'sotto la zip'),
                items=[('Zip normale', 'a spirale di plastica'), ('Piedino per cerniere', 'stretto'), ('Scucitore', 'o forbicine'), ('Spilli', 'o mollette'), ('Ferro da stiro', ''), ('Due pezzi', '1 e 2')]),
     'de': dict(rst=('Rechts auf rechts', '1 unten, 2 oben'), pins=('Stecknadeln', 'oder Klammern'), line15=('Nähen bei 1,5 cm', 'die ganze Kante'), mark=('Ein Zeichen', 'wo der Reißverschluss endet'),
                wrong=('Linke Seite', 'die Innenseite'), open_=('Zugaben offen', '1,5 cm je Seite'), seam=('Die Naht', 'gerade in der Mitte'), side=('Von der Seite', 'offen und flach gebügelt'),
                cm1=('1 cm', 'von der Oberkante zum Reißverschluss'), face=('Reißverschluss nach unten', 'die Zähnchen auf der Naht'), pinx=('Nadeln quer', 'auf beiden Seiten'),
                back=('Dann wieder hoch', 'auf der anderen Seite'), along=('Am Band entlang', 'neben den Zähnchen'), corner=('An jeder Ecke', 'Nadel unten, Fuß hoch, drehen'), across=('Langsam quer darüber', 'unter dem Endstopp'),
                rip=('Mitte auftrennen', 'bis zur Quernaht'), opened=('Öffnen', 'fertig'), good=('Richtig', 'beide Seiten gleich'), bad=('Schief', 'eine Linie näher, Band sichtbar'),
                steps=[('1  Schließen', 'die Naht'), ('2  Bügeln', 'auseinander'), ('3  Annähen', 'auf der linken Seite'), ('4  Auftrennen', 'über dem Reißverschluss')],
                zipc=('Mittig eingesetzt', 'Zähnchen in der Mitte'), stit=('Rundherum genäht', 'außen sichtbar'), shut=('Bleibt zu', 'unter dem Reißverschluss'),
                items=[('Normaler Reißverschluss', 'Kunststoffspirale'), ('Reißverschlussfuß', 'schmal'), ('Nahttrenner', 'oder kleine Schere'), ('Stecknadeln', 'oder Klammern'), ('Bügeleisen', ''), ('Zwei Teile', '1 und 2')])}[L]


# ---------- drawing helpers, in the light style (guidekit.py)
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def g(ox, oy, s, body): return f'<g transform="translate({ox} {oy}) scale({s})">{body}</g>'
def fab(x0, y0, x1, y1, fill): return poly(rect(x0, y0, x1, y1), fill, EDGE, .35)
def head(a, b, col, hd=1.8):
    "an arrowhead at b, pointing away from a"
    d = math.atan2(b[1] - a[1], b[0] - a[0]); bx, by = b[0] - hd * math.cos(d), b[1] - hd * math.sin(d); nx, ny = hd * .45 * math.sin(d), -hd * .45 * math.cos(d)
    return f'<path d="M{bx + nx:.2f} {by + ny:.2f}L{b[0]:.2f} {b[1]:.2f}L{bx - nx:.2f} {by - ny:.2f}Z" fill="{col}"/>'

def coil(x, y0, y1, w=1.4, st=1.1):
    "the zip's teeth: a plastic coil, drawn as a zigzag"
    n = max(2, int((y1 - y0) / st)); return line([(x - w / 2 if i % 2 else x + w / 2, y0 + i * (y1 - y0) / n) for i in range(n + 1)], TEETH, .3)

def tape(x, y0, y1): return poly(rect(x - TH, y0, x + TH, y1), TAPE, TAPE_E, .25)
def stop(x, y): return poly(rect(x - 1.4, y - .7, x + 1.4, y + .7), METAL, GREY, .2)
def slider(x, y):
    "the slider and its pull, hanging down"
    return (poly([(x - 2, y - 1.6), (x + 2, y - 1.6), (x + 1.5, y + 2.2), (x - 1.5, y + 2.2)], METAL, GREY, .25) + poly(rect(x - .9, y + 2.2, x + .9, y + 7.6), METAL, GREY, .25)
            + f'<circle cx="{x}" cy="{y + 6.2:.2f}" r=".4" fill="#fff" stroke="{GREY}" stroke-width=".15"/>')

def pin(x, y, l=13):
    "a pin lying across, its head on the left"
    return line([(x - l / 2, y), (x + l / 2, y)], GREY, .3) + f'<circle cx="{x - l / 2:.2f}" cy="{y}" r="1.05" fill="{PINH}" stroke="{GREY}" stroke-width=".18"/>'

def U(xs=XS, d=D, y0=0, ya=ZA): return [(xs - d, y0), (xs - d, ya), (xs + d, ya), (xs + d, y0)]
def badges(right, br=3.6):
    "the piece numbers: 1 on the left seen from the right side; turned over, 2 is on the left"
    a, b = ('1', '2') if right else ('2', '1')
    return G.badge(17, 48, a, br) + G.badge(51, 48, b, br)


# ---------- the panels, 68 by 102
def stack_view(br=3.6):
    "piece 1 right side up, piece 2 on it wrong side up, a little to the right; the seam edge on the right, sewn at 1.5 cm, pinned"
    o = [fab(-6, 0, XS - 6, PH, FAB), fab(0, 0, XS, PH, WRONGF), G.sew([(XS - A, 0), (XS - A, PH)])]
    o += [pin(XS - A, y) for y in (12, 34, 56, 92)]
    o += [line([(XS - A - 3, ZA), (XS + .8, ZA)], RED, .55), G.badge(-3, 66, '1', min(br, 2.6)), G.badge(14, 48, '2', br)]
    return ''.join(o)

def wrong_view(state, br=3.6):
    "the wrong side, the seam pressed open: press, pinned (the zip face down on it), sewn (stitched round the zip)"
    o = [fab(0, 0, XS, PH, WRONGF), fab(XS, 0, PW, PH, WRONGF), poly(rect(XS - A, 0, XS, PH), ALLOW, EDGE, .3), poly(rect(XS, 0, XS + A, PH), ALLOW, EDGE, .3),
         G.sew([(XS, 0), (XS, PH)], False)]
    if state != 'press': o += [tape(XS, ZT, ZE), coil(XS, ZT + .6, ZS - .8), stop(XS, ZS)]
    if state == 'pinned': o += [pin(XS + 1.5, y) for y in (16, 34, 52, 68)]
    if state == 'sewn': o.append(G.sew(U()))
    o.append(badges(False, br))
    return ''.join(o)

def right_view(state, br=3.6, rip=False):
    "the right side: u (stitched round, the seam still closed), done (unpicked), open (the zip half open), shift (sewn off the middle)"
    o = [fab(0, 0, XS, PH, FAB), fab(XS, 0, PW, PH, FAB)]
    if state == 'u':
        o += [line(rect(XS - TH, ZT, XS + TH, ZE) + [(XS - TH, ZT)], GREY, .2, '1 .8'), line([(XS, 0), (XS, PH)], EDGE, .3)]
    else:
        o.append(line([(XS, ZA), (XS, PH)], EDGE, .3))
        if state == 'done': o += [poly(rect(XS - .9, ZT, XS + .9, ZS), TAPE, 'none', 0), coil(XS, ZT + .6, ZS - .8), slider(XS, ZT + 1.6)]
        if state == 'shift': o += [poly(rect(XS - .9, ZT, XS + .9, ZS), TAPE, 'none', 0), line([(XS + .9, ZT), (XS + .9, ZS)], TAPE_E, .25)]
        if state == 'open':
            yv = ZS * .6
            o += [poly([(XS - .9, yv), (XS + .9, yv), (XS + .9, ZS), (XS - .9, ZS)], TAPE, 'none', 0), coil(XS, yv, ZS - .8),
                  poly([(XS - 3.6, 0), (XS - .4, yv), (XS + .4, yv), (XS + 3.6, 0)], '#ffffff', EDGE, .3), coil(XS - 2.6, 1.5, yv - 3, 1), coil(XS + 2.6, 1.5, yv - 3, 1), slider(XS, yv)]
    o.append(G.sew(U(XS + 1.6 if state == 'shift' else XS)))
    if rip: o.append(line([(XS, .6), (XS, ZA - 1)], RED, .55, '1.6 1'))
    o.append(badges(True, br))
    return ''.join(o)

def ripper(x, y):
    "a seam ripper, its point at (x, y), the handle up and to the right"
    return (line([(x + 15, y - 13), (x + 7.5, y - 6.5)], RIP, 3.4) + line([(x + 7.5, y - 6.5), (x + .8, y - .6)], GREY, .5) +
            line([(x + .8, y - .6), (x, y)], GREY, .4) + line([(x + .8, y - .6), (x + 1.9, y + .6)], GREY, .4) + f'<circle cx="{x + 1.9:.2f}" cy="{y + .6:.2f}" r=".7" fill="{RED}"/>')

lab = lambda x, y, ab, to=None, col=INK, fs=4.6, an='start': G.label(x, y, ab[0], ab[1], fs, an, to, col)


# ---------- the pictures
def cover_svg(label, cls='pic', words=True):
    "the finished zip, from the right side; the card has no words"
    if not words: return svg('-5 -3 78 108', right_view('done', 4.4), label, cls)
    o = [g(4, 8, 1, right_view('done')), lab(84, 30, W['zipc'], (4 + XS + .9, 38)), lab(84, 62, W['stit'], (4 + XS + D, 62)), lab(84, 94, W['shut'], (4 + XS, 8 + 92))]
    return svg('0 0 146 118', ''.join(o), label, cls)

def need_svg(label):
    "what you need, in six small drawings"
    o = [tape(26, 8, 44), coil(26, 8.6, 41), slider(26, 9.8), stop(26, 41.8)]
    o += [poly(rect(77, 6, 83, 16), METAL, GREY, .25), poly([(76, 16), (84, 16), (84, 30), (82.6, 31.5), (84, 33), (84, 40), (80, 44), (76, 40), (76, 33), (77.4, 31.5), (76, 30)], '#ececec', GREY, .3),
          line([(80, 22), (80, 38)], GREY, .2, '1 .8')]
    o.append(g(118, 46, 1.7, ripper(0, -6)))
    o += [pin(26, 76 + 7 * i, 22) for i in range(3)] + [f'<path d="M44 96 H33 a3 3 0 0 0 0 6 H44 M44 99 H35" fill="none" stroke="#8fb0d4" stroke-width="1.1" stroke-linecap="round"/>']
    o += [poly([(66, 96), (95, 96), (93, 89), (84, 85), (72, 86), (67, 90)], '#ececec', GREY, .3), f'<path d="M74 86 C74 77 88 76 90 87" fill="none" stroke="{GREY}" stroke-width=".9"/>']
    o += [fab(118, 72, 132, 102, FAB), fab(136, 72, 150, 102, FAB), G.badge(125, 87, '1', 3.2), G.badge(143, 87, '2', 3.2)]
    for (cx, y), ab in zip(((26, 52), (80, 52), (134, 52), (26, 110), (80, 110), (134, 110)), W['items']): o.append(lab(cx, y, ab, an='middle', fs=4.2))
    return svg('0 0 160 120', ''.join(o), label)

def idea_svg(label):
    "the whole idea in four small pictures"
    s = .5; o = []
    for i, (ox, body) in enumerate(((9, stack_view(5)), (46, wrong_view('press', 5)), (86, wrong_view('sewn', 5)), (126, right_view('done', 5)))):
        o.append(g(ox, 4, s, body)); o.append(lab(ox + 17, 63, W['steps'][i], an='middle', fs=4.2))
    return svg('0 0 160 76', ''.join(o), label)

def seam_svg(label):
    "step 1: the two pieces right sides together, pinned, sewn along the whole edge at 1.5 cm, the zip's end marked"
    ox, oy = 26, 12
    o = [g(ox, oy, 1, stack_view()), G.dim((ox + XS - A, oy - 3.5), (ox + XS, oy - 3.5), '1,5 cm' if L != 'en' else '1.5 cm', fs=3.4, side=-1), lab(76, 16, W['rst'], (ox + 14, oy + 24)), lab(76, 40, W['pins'], (ox + XS - A + 6.5, oy + 34)),
         lab(76, 64, W['line15'], (ox + XS - A, oy + 70)), lab(76, 88, W['mark'], (ox + XS + .8, oy + ZA), RED)]
    return svg('0 0 160 120', ''.join(o), label)

def press_svg(label):
    "step 2: the seam pressed open, from the wrong side, and seen from the side"
    ox, oy = 8, 8
    o = [g(ox, oy, 1, wrong_view('press')), lab(86, 14, W['wrong'], (ox + 8, oy + 20)), lab(86, 38, W['open_'], (ox + XS + A - 1, oy + 38)), lab(86, 62, W['seam'], (ox + XS, oy + 66))]
    y = 110; m = 122
    o += [line([(90, y), (m - .3, y)], EDGE, .7), line([(m + .3, y), (154, y)], EDGE, .7),
          f'<path d="M{m - .3} {y} C{m - .3} {y - 3.2} {m - 2} {y - 3.6} {m - 4} {y - 3.6} L{m - 15} {y - 3.6}" fill="none" stroke="{EDGE}" stroke-width=".7"/>',
          f'<path d="M{m + .3} {y} C{m + .3} {y - 3.2} {m + 2} {y - 3.6} {m + 4} {y - 3.6} L{m + 15} {y - 3.6}" fill="none" stroke="{EDGE}" stroke-width=".7"/>',
          f'<circle cx="{m}" cy="{y}" r="1" fill="{G.SEW}"/>', G.badge(98, y + 5.5, '2', 2.6), G.badge(146, y + 5.5, '1', 2.6), lab(86, 86, W['side'])]
    return svg('0 0 160 120', ''.join(o), label)

def place_svg(label):
    "step 3: the zip face down on the pressed seam, 1 cm from the top edge, pinned"
    ox, oy = 8, 8
    o = [g(ox, oy, 1, wrong_view('pinned')), G.dim((ox + XS + 7.5, oy), (ox + XS + 7.5, oy + ZT), '', fs=3.2),
         lab(86, 10, W['cm1'], (ox + XS + 7.8, oy + 2), RED), lab(86, 36, W['pinx'], (ox + XS + 8, oy + 34)), lab(86, 62, W['face'], (ox + XS + .8, oy + 56)),
         lab(86, 88, W['wrong'], (ox + 60, oy + 86))]
    return svg('0 0 160 120', ''.join(o), label)

def sew_svg(label):
    "step 4: sewn round the zip, from the wrong side: down one side, across below the stop, up the other side"
    ox, oy = 8, 8; Q = [(ox + x, oy + y) for x, y in U()]
    o = [g(ox, oy, 1, wrong_view('sewn')), head(Q[0], (Q[0][0], oy + 44), G.SEW, 2.2), head(Q[1], ((Q[1][0] + Q[2][0]) / 2 + 1, Q[1][1]), G.SEW, 1.6), head(Q[2], (Q[2][0], oy + 40), G.SEW, 2.2)]
    o += [f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="2.1" fill="none" stroke="{RED}" stroke-width=".35"/>' for p in (Q[1], Q[2])]
    o += [lab(86, 12, W['back'], (Q[3][0], oy + 20)), lab(86, 38, W['along'], (Q[0][0], oy + 32)), lab(86, 64, W['corner'], (Q[2][0] + 2.1, Q[2][1]), RED), lab(86, 92, W['across'], (ox + XS, Q[1][1] + .2))]
    return svg('0 0 160 120', ''.join(o), label)

def rip_svg(label):
    "step 5: from the right side, unpick the seam between the stitches; then open the zip"
    s = .74; o = []
    for ox, body, ab in ((14, right_view('u', 4.4, True) + ripper(XS, 12), W['rip']), (92, right_view('open', 4.4), W['opened'])):
        o += [g(ox, 4, s, body), lab(ox + PW * s / 2, 89, ab, an='middle', fs=4.4)]
    return svg('0 0 160 102', ''.join(o), label)

def check_svg(label):
    "check: the two stitched lines the same distance from the middle; a zip sewn off the middle shows its tape"
    s = .74; o = []
    for ox, body, ab, col in ((14, right_view('done', 4.4), W['good'], INK), (92, right_view('shift', 4.4), W['bad'], RED)):
        o += [g(ox, 4, s, body), lab(ox + PW * s / 2, 89, ab, an='middle', fs=4.4, col=col)]
    return svg('0 0 160 102', ''.join(o), label)


# ---------- the words
K = {'en': dict(draw='My drawing', real='The video: {who}', see='Watch this step in the video ({t})', shot='Photo: {who}, in the video at {t}', mins='English, 1 minute, auto subtitles'),
     'it': dict(draw='Il mio disegno', real='Il video: {who}', see='Guarda questo passaggio nel video ({t})', shot='Foto: {who}, nel video a {t}', mins='in inglese, 1 minuto, sottotitoli automatici'),
     'de': dict(draw='Meine Zeichnung', real='Das Video: {who}', see='Diesen Schritt im Video ansehen ({t})', shot='Foto: {who}, im Video bei {t}', mins='Englisch, 1 Minute, automatische Untertitel')}[L]
STEPS = [(5, 'seam'), (23, 'press'), (26, 'place'), (37, 'sew'), (57, 'rip')]
COLETTE = ('../' if L == 'en' else '../../') + f'dress/{P[L]}'                    # the Colette study, from zip/ or zip/<lang>/

X = {'en': dict(title='Sewing in a zip the easy way', desc='How to sew in a regular centred zip the easy way Fiona Kristin shows: close the seam, press it open, sew the zip on top, unpick. Drawings, photos from her video and a link to every step.',
                start=dict(h='Sewing in a zip, the easy way', lead='A regular zip, centred on a seam. The trick: close the seam first, sew the zip on top of it, then unpick the seam over the zip.', level='Good for beginners.',
                           how='Use Next and Back, or the arrow keys. Listen reads the page aloud.'),
                need=dict(h='What you need', lines=['Two pieces of fabric, 1 and 2, to sew together. To practise, two scraps of 20 × 25 cm are enough.', 'A regular zip with a plastic coil: you can sew over it.',
                          'The zipper foot: it is narrow, so you can sew close to the teeth.', 'A seam ripper or small scissors, pins or clips, an iron.'], tip='On the Millepunti: straight stitch A, length 2½, tension 4.'),
                idea=dict(h='The idea in four steps', lines=['Close the seam as if there were no zip.', 'Press the seam open.', 'Lay the zip face down on the seam and sew all round it.', 'Unpick the seam over the zip: the zip appears, straight and centred.'],
                          tip='It seems odd to close the seam right where the zip goes. But the closed seam keeps both sides straight and lined up while you sew.'),
                seam=dict(h='1. Close the seam', lines=['Put pieces 1 and 2 right sides together, edges level.', 'Hold them with pins or clips.', 'Sew the whole edge at 1.5 cm, where the zip will go too.', 'Mark where the zip will end at the bottom.'],
                          tip='My tip: along the zip, use length 4, the longest stitch: it unpicks in no time. Below the mark go back to 2½ and do a few stitches backwards on the mark.'),
                press=dict(h='2. Press the seam open', lines=['Open the pieces and turn them wrong side up.', 'Open the two allowances, one to each side, and press them flat.', 'The seam lies straight in the middle.'],
                           tip='Put the iron down and lift it, don’t slide it: the seam stays straight.'),
                place=dict(h='3. Lay the zip on the seam', lines=['Keep the wrong side up.', 'Lay the zip face down, its teeth exactly on the seam.', 'At the top, leave 1 cm from the edge to where the zip begins.', 'Pin across, on both sides.'],
                           tip='On a real garment with another seam at the top, the zip begins just below that seam: about 2 cm from the edge with my patterns. Then the top seam can’t catch the slider.'),
                sew=dict(h='4. Sew round the zip', lines=['Put on the zipper foot. Straight stitch.', 'Start at the top and sew down along the tape, next to the teeth, to just below the stop.',
                         'At the corner: needle down, lift the foot, turn the fabric, lower the foot.', 'Sew slowly across the zip, below the stop. Turn again at the other corner and sew back up.'],
                         tip='Is the slider in the way? Stop with the needle down, lift the foot and slide it behind the foot. To cross the zip you can turn the handwheel by hand.'),
                rip=dict(h='5. Unpick the seam over the zip', lines=['Turn it right side up.', 'With the seam ripper or small scissors, cut the stitches of the middle seam, from the top down to the stitches across.', 'Pull the threads out and open the zip. Done.'],
                         tip='Unpick only down to the stitches across: below them, the seam stays closed.'),
                check=dict(h='Check it, and tips', lines=['Both stitched lines should be the same distance from the middle.', 'If the tape shows on one side, the zip moved: unpick that side and sew it again.',
                           'A zip with metal teeth? Don’t sew over them: sew across below the metal stop, or the needle breaks.', f'It also works where a pattern asks for an invisible zip, for example the {a_(COLETTE, "Colette dress")}: you see the two lines of stitches, but it is easier.']),
                words=dict(h='The zip’s words', own=[('Regular zip', 'The zip you can see, with teeth of plastic coil or metal.'), ('Invisible zip', 'A zip hidden in the seam. It is sewn another way, with its own foot.'),
                           ('Teeth', 'The part that closes, in the middle of the zip.'), ('Tape', 'The strip of fabric either side of the teeth. You sew there.'), ('Slider', 'The piece you pull to open and close, with its tab.'),
                           ('Stop', 'The little piece at the bottom that stops the slider.'), ('Zipper foot', 'A narrow foot that lets you sew close to the teeth.'), ('Seam ripper', 'A tool with a forked point that cuts stitches.')]),
                video=dict(h='The video', tip='The photos are frames YouTube publishes for this video. Tap one to watch from that point.')),
     'it': dict(title='Cucire una zip, il modo facile', desc='Come cucire una zip normale centrata nel modo facile che mostra Fiona Kristin: chiudi la cucitura, stirala aperta, cuci la zip sopra, scuci. Disegni, foto dal video e il link a ogni passaggio.',
                start=dict(h='Cucire una zip, il modo facile', lead='Una zip normale, centrata su una cucitura. Il trucco: prima chiudi la cucitura, poi cuci la zip sopra e alla fine scuci la cucitura sopra la zip.', level='Adatto a chi comincia.',
                           how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.'),
                need=dict(h='Cosa serve', lines=['Due pezzi di stoffa, 1 e 2, da cucire insieme. Per provare bastano due ritagli di 20 × 25 cm.', 'Una zip normale, con i dentini a spirale di plastica: ci si cuce sopra senza problemi.',
                          'Il piedino per cerniere: è stretto, così cuci vicino ai dentini.', 'Uno scucitore o delle forbicine, spilli o mollette, il ferro da stiro.'], tip='Sulla Millepunti: punto dritto A, lunghezza 2½, tensione 4.'),
                idea=dict(h='L’idea in quattro passi', lines=['Chiudi la cucitura come se la zip non ci fosse.', 'Stira la cucitura aperta.', 'Appoggia la zip a faccia in giù sulla cucitura e cucila tutt’intorno.', 'Scuci la cucitura sopra la zip: la zip appare, dritta e centrata.'],
                          tip='Sembra strano chiudere proprio dove va la zip. Ma la cucitura chiusa tiene i due lati dritti e allineati mentre cuci.'),
                seam=dict(h='1. Chiudi la cucitura', lines=['Metti i pezzi 1 e 2 dritto contro dritto, bordi pari.', 'Fermali con spilli o mollette.', 'Cuci tutto il bordo a 1,5 cm, anche dove andrà la zip.', 'Fai un segno dove finirà la zip in basso.'],
                          tip='Consiglio mio: nel tratto della zip usa la lunghezza 4, il punto più lungo: si scuce in un attimo. Sotto il segno torna a 2½ e fai qualche punto indietro sul segno.'),
                press=dict(h='2. Stira la cucitura aperta', lines=['Apri i pezzi e girali sul rovescio.', 'Apri i due margini, uno per lato, e stirali piatti.', 'La cucitura sta dritta nel mezzo.'],
                           tip='Appoggia il ferro e sollevalo, non farlo scivolare: la cucitura resta dritta.'),
                place=dict(h='3. Appoggia la zip sulla cucitura', lines=['Tieni il rovescio verso di te.', 'Appoggia la zip a faccia in giù, con i dentini esattamente sulla cucitura.', 'In alto lascia 1 cm dal bordo all’inizio della zip.', 'Metti gli spilli di traverso, su tutti e due i lati.'],
                           tip='Su un capo vero, con un’altra cucitura in alto, la zip comincia appena sotto quella cucitura: circa 2 cm dal bordo con i miei cartamodelli. Così la cucitura in alto non prende il cursore.'),
                sew=dict(h='4. Cuci intorno alla zip', lines=['Monta il piedino per cerniere. Punto dritto.', 'Parti dall’alto e cuci giù lungo il nastro, accanto ai dentini, fino appena sotto il fermo.',
                         'Nell’angolo: ago giù, alza il piedino, gira la stoffa, abbassa il piedino.', 'Cuci piano sopra la zip, sotto il fermo. Gira di nuovo nell’altro angolo e risali.'],
                         tip='Il cursore ti dà fastidio? Fermati con l’ago giù, alza il piedino e spostalo dietro il piedino. Per passare sopra la zip puoi girare il volantino a mano.'),
                rip=dict(h='5. Scuci la cucitura sopra la zip', lines=['Gira sul dritto.', 'Con lo scucitore o le forbicine taglia i punti della cucitura in mezzo, dall’alto fino ai punti in basso.', 'Togli i fili e apri la zip. Fatto.'],
                         tip='Scuci solo fino ai punti in basso: sotto, la cucitura resta chiusa.'),
                check=dict(h='Controlla, e qualche consiglio', lines=['Le due righe di punti devono stare alla stessa distanza dal centro.', 'Se da un lato si vede il nastro, la zip si è spostata: scuci quel lato e ricucilo.',
                           'Zip con i dentini di metallo? Non cucirci sopra: cuci in basso sotto il fermo di metallo, o l’ago si rompe.', f'Va bene anche dove il cartamodello chiede una zip invisibile, per esempio nel {a_(COLETTE, "vestito Colette")}: si vedono le due righe di punti, ma è più facile.']),
                words=dict(h='Le parole della zip', own=[('Zip normale', 'La zip che si vede, con i dentini a spirale di plastica o di metallo.'), ('Zip invisibile', 'Una zip che si nasconde nella cucitura. Si cuce in un altro modo, con il suo piedino.'),
                           ('Dentini', 'La parte che si chiude, in mezzo alla zip.'), ('Nastro', 'La striscia di stoffa ai lati dei dentini. Si cuce lì.'), ('Cursore', 'Il pezzo che fai scorrere per aprire e chiudere, con la linguetta.'),
                           ('Fermo', 'Il pezzetto in fondo che ferma il cursore.'), ('Piedino per cerniere', 'Un piedino stretto, che lascia cucire vicino ai dentini.'), ('Scucitore', 'Un attrezzo con la punta a forchetta che taglia i punti.')]),
                video=dict(h='Il video', tip='Le foto sono fotogrammi che YouTube pubblica per questo video. Tocca una foto per guardare da quel punto.')),
     'de': dict(title='Einen Reißverschluss einnähen, ganz einfach', desc='So nähst du einen normalen Reißverschluss mittig ein, auf die einfache Art von Fiona Kristin: Naht schließen, auseinanderbügeln, Reißverschluss darauf nähen, auftrennen. Zeichnungen, Fotos aus ihrem Video und ein Link zu jedem Schritt.',
                start=dict(h='Reißverschluss einnähen, ganz einfach', lead='Ein normaler Reißverschluss, mittig auf einer Naht. Der Trick: erst die Naht schließen, den Reißverschluss darauf nähen und zum Schluss die Naht darüber auftrennen.', level='Gut für Anfänger.',
                           how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.'),
                need=dict(h='Was du brauchst', lines=['Zwei Stoffteile, 1 und 2, die zusammengenäht werden. Zum Üben reichen zwei Reste von 20 × 25 cm.', 'Ein normaler Reißverschluss mit Kunststoffspirale: darüber kannst du nähen.',
                          'Den Reißverschlussfuß: er ist schmal, so nähst du nah an den Zähnchen.', 'Einen Nahttrenner oder eine kleine Schere, Nadeln oder Klammern, ein Bügeleisen.'], tip='An der Millepunti: Geradstich A, Länge 2½, Spannung 4.'),
                idea=dict(h='Die Idee in vier Schritten', lines=['Schließ die Naht, als gäbe es keinen Reißverschluss.', 'Bügle die Naht auseinander.', 'Leg den Reißverschluss mit der Vorderseite nach unten auf die Naht und näh rundherum.', 'Trenn die Naht über dem Reißverschluss auf: er kommt gerade und mittig zum Vorschein.'],
                          tip='Es wirkt seltsam, die Naht genau dort zu schließen, wo der Reißverschluss hinkommt. Aber die geschlossene Naht hält beide Seiten beim Nähen gerade und genau aufeinander.'),
                seam=dict(h='1. Die Naht schließen', lines=['Leg die Teile 1 und 2 rechts auf rechts, Kanten bündig.', 'Steck sie mit Nadeln oder Klammern fest.', 'Näh die ganze Kante bei 1,5 cm, auch dort, wo der Reißverschluss hinkommt.', 'Markier, wo der Reißverschluss unten endet.'],
                          tip='Mein Tipp: entlang des Reißverschlusses Länge 4 nehmen, den längsten Stich: er ist im Nu aufgetrennt. Unter dem Zeichen zurück auf 2½ und am Zeichen ein paar Stiche rückwärts.'),
                press=dict(h='2. Die Naht auseinanderbügeln', lines=['Klapp die Teile auf und dreh sie auf die linke Seite.', 'Leg die beiden Zugaben nach je einer Seite und bügle sie flach.', 'Die Naht liegt gerade in der Mitte.'],
                           tip='Bügeleisen aufsetzen und anheben, nicht schieben: so bleibt die Naht gerade.'),
                place=dict(h='3. Den Reißverschluss auflegen', lines=['Die linke Seite liegt oben.', 'Leg den Reißverschluss mit der Vorderseite nach unten, die Zähnchen genau auf der Naht.', 'Oben 1 cm von der Kante bis zum Anfang des Reißverschlusses lassen.', 'Quer feststecken, auf beiden Seiten.'],
                           tip='Bei einem echten Kleidungsstück mit einer Naht oben beginnt der Reißverschluss knapp unter dieser Naht: mit meinen Schnitten etwa 2 cm von der Kante. Dann erwischt die obere Naht den Schieber nicht.'),
                sew=dict(h='4. Rund um den Reißverschluss nähen', lines=['Setz den Reißverschlussfuß ein. Geradstich.', 'Beginn oben und näh am Band entlang nach unten, neben den Zähnchen, bis knapp unter den Endstopp.',
                         'An der Ecke: Nadel unten, Fuß hoch, Stoff drehen, Fuß runter.', 'Näh langsam quer über den Reißverschluss, unter dem Endstopp. An der anderen Ecke wieder drehen und hochnähen.'],
                         tip='Stört der Schieber? Mit der Nadel unten anhalten, Fuß hoch und den Schieber hinter den Fuß schieben. Über den Reißverschluss kannst du das Handrad von Hand drehen.'),
                rip=dict(h='5. Die Naht darüber auftrennen', lines=['Dreh es auf die rechte Seite.', 'Schneide mit dem Nahttrenner oder der kleinen Schere die Stiche der mittleren Naht durch, von oben bis zur Quernaht.', 'Zieh die Fäden heraus und öffne den Reißverschluss. Fertig.'],
                         tip='Trenn nur bis zur Quernaht auf: darunter bleibt die Naht geschlossen.'),
                check=dict(h='Prüfen, und Tipps', lines=['Beide Stichlinien sollen gleich weit von der Mitte sein.', 'Siehst du auf einer Seite das Band, ist der Reißverschluss verrutscht: trenn diese Seite auf und näh sie neu.',
                           'Ein Reißverschluss mit Metallzähnchen? Nicht darüber nähen: unten unter dem Metallstopp quer nähen, sonst bricht die Nadel.', f'Das geht auch, wo der Schnitt einen nahtverdeckten Reißverschluss vorsieht, zum Beispiel beim {a_(COLETTE, "Kleid Colette")}: man sieht die zwei Stichlinien, aber es ist leichter.']),
                words=dict(h='Die Wörter am Reißverschluss', own=[('Normaler Reißverschluss', 'Der sichtbare Reißverschluss, mit Zähnchen aus Kunststoffspirale oder Metall.'), ('Nahtverdeckt', 'Ein Reißverschluss, der in der Naht verschwindet. Er wird anders eingenäht, mit eigenem Fuß.'),
                           ('Zähnchen', 'Der Teil, der schließt, in der Mitte.'), ('Band', 'Der Stoffstreifen neben den Zähnchen. Dort wird genäht.'), ('Schieber', 'Das Teil, das du zum Öffnen und Schließen ziehst, mit seiner Lasche.'),
                           ('Endstopp', 'Das kleine Teil unten, das den Schieber aufhält.'), ('Reißverschlussfuß', 'Ein schmaler Fuß, mit dem du nah an den Zähnchen nähst.'), ('Nahttrenner', 'Ein Werkzeug mit gegabelter Spitze, das Stiche durchschneidet.')]),
                video=dict(h='Das Video', tip='Die Fotos sind Standbilder, die YouTube für dieses Video veröffentlicht. Tipp auf ein Foto, um ab dieser Stelle zu schauen.'))}[L]

IDS = ['start', 'need', 'idea', 'seam', 'press', 'place', 'sew', 'rip', 'check', 'words', 'video']
SHOTS = {'sew': ('oar2', 45), 'rip': ('oar3', 67)}                               # the frames YouTube publishes, and about where they are
STRIP = [('oardefault', 1), ('oar2', 45), ('oar3', 67)]


def shot(name, s):
    "a frame YouTube publishes for the Short, loaded from YouTube, linked to that point of the video"
    cap = K['shot'].format(who=WHO, t=mmss(s))
    return (f'<figure class="shot"><a href="{at(s)}" target="_blank" rel="noopener"><img src="{SHOT(name)}" alt="{esc(cap)}" loading="lazy" referrerpolicy="no-referrer"></a>'
            f'<figcaption>{cap}</figcaption></figure>')

def step(sid, t, pic, s=None):
    "a step: the drawing (and a photo from the video), the words, a link to that step in the video, a tip"
    h = f'<h2{ds(t["h"])}>{t["h"]}</h2>'
    ul = '<ul>' + ''.join(f'<li{ds(x)}>{x}</li>' for x in t['lines']) + '</ul>'
    vid = f'<p class="vid">{a_(at(s), "▶ " + K["see"].format(t=mmss(s)))}</p>' if s is not None else ''
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    art = f'<div class="art duo2">{pic}{shot(*SHOTS[sid])}</div>' if sid in SHOTS else f'<div class="art">{pic}</div>'
    cls = ' class="ph"' if sid in SHOTS else ''
    return f'<section id="{sid}"{cls}>{h}<div class="step">{art}<div class="txt">{ul}{vid}</div></div>{tip}</section>\n'

def cover(t):
    "the cover: title, what it is, the level; my drawing beside her video"
    real = G.embed('short', YT, t['h'])
    return (f'<section id="start" class="cover cover2"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p>{G.level_html(2, t["level"])}</div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart two-up"><figure class="draw">{cover_svg(t["h"], "cov")}<figcaption>{K["draw"]}</figcaption></figure>'
            f'<figure>{real}<figcaption>{K["real"].format(who=a_(VIDEO, WHO))}</figcaption></figure></div></section>\n')

def video_slide(t):
    "the video: the link, the five steps with their seconds, and the frames YouTube publishes"
    title = 'How to sew in a zipper the easy way'
    steps = ' · '.join(a_(at(s), f'{mmss(s)} {X[k]["h"].split(". ", 1)[1].lower() if L != "de" else X[k]["h"].split(". ", 1)[1]}') for s, k in STEPS)
    lines = [f'{a_(VIDEO, f"{WHO}: {title}")} ({K["mins"]})', steps]
    ul = '<ul>' + ''.join(f'<li{ds(x)}>{x}</li>' for x in lines) + '</ul>'
    strip = '<div class="shots3">' + ''.join(shot(n, s) for n, s in STRIP) + '</div>'
    return (f'<section id="video" class="wide"><h2{ds(t["h"])}>{t["h"]}</h2>{strip}<div class="txt">{ul}</div>'
            f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div></section>\n')

def slides():
    t = X; Wd = G.WORDS
    words = G.words_slide('words', dict(h=t['words']['h'], words=t['words']['own'] + [Wd[2], Wd[6]]))
    return [cover(t['start']), step('need', t['need'], need_svg(t['need']['h'])), step('idea', t['idea'], idea_svg(t['idea']['h'])),
            step('seam', t['seam'], seam_svg(t['seam']['h']), 5), step('press', t['press'], press_svg(t['press']['h']), 23),
            step('place', t['place'], place_svg(t['place']['h']), 26), step('sew', t['sew'], sew_svg(t['sew']['h']), 37),
            step('rip', t['rip'], rip_svg(t['rip']['h']), 57), step('check', t['check'], check_svg(t['check']['h'])), words, video_slide(t['video'])]

CSS = C.CSS + G.CSS + '''
.txt a,.vid a{color:var(--red);font-weight:600}
.vid{margin-top:.2em;font-size:.92em}
section.ph{--pw:min(60vw,calc((100dvh - 194px - 8.4*var(--f))*1.9))}
.art.duo2{display:grid;grid-template-columns:minmax(0,1.333fr) minmax(0,.5625fr);gap:12px;align-items:center}
.shot{margin:0;display:flex;flex-direction:column;gap:6px;min-width:0}
.shot img{display:block;width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:12px;background:#eee}
.shot figcaption{font-size:.7em;color:#6e6e6e;line-height:1.3}
.shots3{display:flex;flex-wrap:wrap;gap:14px;margin-top:.7em}.shots3 .shot{width:auto}
.shots3 img{height:clamp(150px,calc(100dvh - 430px),380px);width:auto}.shots3 figcaption{max-width:calc(clamp(150px,calc(100dvh - 430px),380px) * .5625)}
#video .txt{margin-top:.8em}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language: her photo beside my drawing"
    T = {'en': ('Guide · {n} pages · reads aloud', 'Sewing in a zip, the easy way', 'A regular zip centred on a seam, the easy way Fiona Kristin shows on YouTube: close the seam, sew the zip on top, unpick.', 'Open the guide'),
         'it': ('Guida · {n} pagine · si legge ad alta voce', 'Cucire una zip, il modo facile', 'Una zip normale centrata su una cucitura, nel modo facile che mostra Fiona Kristin su YouTube: chiudi la cucitura, cuci la zip sopra, scuci.', 'Apri la guida'),
         'de': ('Anleitung · {n} Seiten · liest sich vor', 'Reißverschluss einnähen, ganz einfach', 'Ein normaler Reißverschluss mittig auf einer Naht, so einfach wie bei Fiona Kristin auf YouTube: Naht schließen, Reißverschluss darauf nähen, auftrennen.', 'Anleitung öffnen')}[lang]
    u = f'{up_}zip/{P_[lang]}'
    return (f'<li class="card" data-k="zip cerniera lampo zipper Reißverschluss piedino scucitore"><a class="pic duo zip" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("short", YT, WHO, lang, "50% 40%")}{cover_svg(T[1], "cardpic", False)}</a>'
            f'<div><p class="kind">{T[0].format(n=len(IDS))}</p><h3><a href="{u}">{T[1]}</a></h3><p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a></p></div></li>')

def build():
    t = X; S = slides()
    assert [re.search(r'id="([^"]+)"', s_).group(1) for s_ in S] == IDS
    heads = [re.search(r'<h[12][^>]*>(.*?)</h[12]>', s_).group(1) for s_ in S]
    opts = ''.join(f'<option value="{i}">{n + 1}. {esc(html.unescape(re.sub(r"^[0-9]+\. ", "", h)))}</option>' for n, (i, h) in enumerate(zip(IDS, heads)))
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
    d = os.path.join(OUT, 'zip', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('zip', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
