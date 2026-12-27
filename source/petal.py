"""The Petal top and the Bloom skirt in my size: the two PDFs of my pattern, the fabric to buy, how to cut and how to sew.
Builds petal/ in one language: GUIDE_LANG=en|it|de python3 petal.py <site folder>
The homepage card comes from card(), called by home.py.

Both are designs by Dressmaking Amóre, who sells the patterns. Mine was drafted in my size from her video and her shop page.
petal/petal_site.json holds what the pictures need: the outfit, the pieces of the PDFs' sheets, the fabric layouts a program
found, and the garment numbers the text quotes. It holds no measurements. The pattern scripts and my measurements stay private:
when the pattern changes, the two PDFs in petal/ and that file are copied in again."""
import os, sys, re, html, json, math
import cutting as C
from cutting import esc, fmt, pth, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'petal', 'petal_site.json'))); NUM = D['nums']
URL = 'https://laura-guerinoni.github.io/Sewing/petal/'
PDF = ('petal-top-my-size.pdf', 'bloom-skirt-my-size.pdf')          # in petal/, made by the private pattern script
SHOP, VIDEO, SHORT = 'https://dressmakingamore.com/products/petalbloombundle', 'https://www.youtube.com/watch?v=4TicZxhzn0s', 'https://www.youtube.com/shorts/Xvr3BsD1Q-w'
INK, PAP, PAPD, ROSE, ROSE2, SKW, FAB, RED, CREAM, MUTE = '#2a1518', '#fffaf0', '#f4e2a6', '#e7bfc3', '#a5545d', '#fffdf9', '#ead2d4', '#7c1220', '#fff4ea', '#8a5a60'
W = {'en': dict(front='Front', back='Back', panel='skirt: 8 panels', sel='selvedge', down='printed side down', fold='fold', len='from the waist', m='m', foldcut='fold: don’t cut', meet='the selvedges meet here', cap=('1. No fold: {L}', '2. On the fold: {F}')),
     'it': dict(front='Davanti', back='Dietro', panel='gonna: 8 teli', sel='cimosa', down='stampa in giù', fold='piega', len='dalla vita', m='m', foldcut='piega: non tagliare', meet='qui si incontrano le cimose', cap=('1. Senza piega: {L}', '2. In piega: {F}')),
     'de': dict(front='Vorn', back='Hinten', panel='Rock: 8 Bahnen', sel='Webkante', down='Druck nach unten', fold='Bruch', len='ab der Taille', m='m', foldcut='Bruch: nicht schneiden', meet='hier treffen sich die Webkanten', cap=('1. Ohne Bruch: {L}', '2. Im Bruch: {F}'))}[L]
mm = lambda v, lang=None: f'{fmt(v, 1, lang)} m'
cm = lambda v, lang=None: f'{fmt(v, 0 if abs(v - round(v)) < .05 else 1, lang)} cm'
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'

# ---------- pictures, in cm
def centroid(Q):
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]): c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    return (cx / (3 * a), cy / (3 * a)) if abs(a) > 1e-9 else Q[0]
def badge(x, y, k, r=3.2):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{RED}"/>' + txt(x, y + .1, str(k), r * (1.05 if len(str(k)) > 1 else 1.3), CREAM)

def outfit_svg(label, cls='pic'):
    "the top over the skirt, front and back, with the numbers of the top's panels"
    V = D['views']; o = []
    for l in V['lines']:
        top = l['part'] == 'top'
        if l['close']: o.append(poly(l['p'], ROSE if top else SKW, INK, .35))
        elif top: o.append(line(l['p'], INK if len(l['p']) == 2 else ROSE2, .45 if len(l['p']) == 2 else .3))   # two points: the zip
        else: o.append(line(l['p'], '#c4b2aa', .22))
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.2, RED))
        elif t['t'].isdigit(): o.append(txt(t['x'], t['y'], t['t'], 2.6, INK))
        else: o.append(txt(t['x'], t['y'], W['panel'], 2.6, MUTE, 600))
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 6.5
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def pieces_svg(label):
    "sheet A (the top, 1 to 7) above sheet B (the facings, 8 to 12), as the PDFs lay them"
    o = []; dy = max(q[1] for g in D['A'] for q in g['cut']) + 7; wmax = 0
    for sheet, oy, fill in ((D['A'], 0, PAP), (D['B'], dy, '#f3e3cf')):
        for g in sheet:
            T = lambda q: (q[0], q[1] + oy); o.append(poly([T(q) for q in g['cut']], fill, INK, .3))
            for c in g['lines']: o.append(line([T(q) for q in c], RED, .45, '1.2 .9'))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.4))
            wmax = max(wmax, max(q[0] for q in g['cut']))
    h = dy + max(q[1] for g in D['B'] for q in g['cut'])
    return svg(f'-1 -1 {wmax + 2:.1f} {h + 2:.1f}', ''.join(o), label)

def layout_svg(key, label, by_side=True):
    "fabric opened out in one layer, its length along the picture: the pieces as the program laid them"
    lt = D['layouts'][key]; Fw, Ln = lt['width'], lt['length']; m, top = 4, 10; T = lambda q: (q[1] + m, q[0] + top)
    o = [f'<rect x="{m}" y="{top}" width="{Ln:.1f}" height="{Fw}" fill="{FAB}"/>', line([(m, top), (m + Ln, top)], MUTE, .6), line([(m, top + Fw), (m + Ln, top + Fw)], MUTE, .6),
         txt(m + 1, top - 3.4, W['sel'], 4.2, MUTE, 600, 'start'), txt(m + 1, top + Fw + 3.6, W['sel'], 4.2, MUTE, 600, 'start')]
    for k in range(1, int(Ln // 50) + 1):
        x = m + k * 50; o.append(line([(x, top + Fw), (x, top + Fw + 1.4)], MUTE, .5)); o.append(txt(x, top + Fw + 3.6, f'{fmt(k / 2, 1 if k % 2 else 0)} {W["m"]}', 4.2, MUTE, 600))
    downs = False
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; d = by_side and p_['mirror']; downs |= d
        o.append(poly(Q, PAPD if d else PAP, INK, .3))
        if p_['k'] != 'S': c = centroid(Q); o.append(badge(c[0], c[1], p_['k'], 4.2))
    o.append(line([(m + Ln, top - 4), (m + Ln, top + Fw + 4)], RED, .6, '1.5 1') + txt(m + Ln + 1.5, top + Fw / 2, f'{fmt(Ln / 100, 2)} {W["m"]}', 5, RED, 700, 'start'))
    h = top + Fw + 8
    if downs: o.append(f'<rect x="{m + Ln - 52}" y="{h - 2.6}" width="5" height="3.6" fill="{PAPD}" stroke="{INK}" stroke-width=".3"/>' + txt(m + Ln - 45.5, h - .8, W['down'], 4.2, INK, 600, 'start')); h += 4
    return svg(f'0 0 {Ln + m + 24:.1f} {h:.1f}', ''.join(o), label, 'lay')

def across_svg(key, label):
    "fabric opened out in one layer, its width across the picture: the selvedges left and right, the length going down"
    lt = D['layouts'][key]; Fw, Ln = lt['width'], lt['length']; m, top = 7, 4; T = lambda q: (q[0] + m, q[1] + top)
    o = [f'<rect x="{m}" y="{top}" width="{Fw}" height="{Ln:.1f}" fill="{FAB}"/>', line([(m, top), (m, top + Ln)], MUTE, .6), line([(m + Fw, top), (m + Fw, top + Ln)], MUTE, .6),
         txt(m - 3, top + Ln / 2, W['sel'], 4.2, MUTE, 600, 'middle', -90), txt(m + Fw + 3, top + Ln / 2, W['sel'], 4.2, MUTE, 600, 'middle', 90)]
    downs = False
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; d = p_['mirror']; downs |= d
        o.append(poly(Q, PAPD if d else PAP, INK, .3)); c = centroid(Q); o.append(badge(c[0], c[1], p_['k'], 4.2))
    o.append(line([(m - 4, top + Ln), (m + Fw + 4, top + Ln)], RED, .6, '1.5 1') + txt(m + Fw / 2, top + Ln + 4.5, f'{fmt(Ln / 100, 2)} {W["m"]}', 5, RED))
    h = top + Ln + 8
    if downs: o.append(f'<rect x="{m}" y="{h - .4}" width="5" height="3.6" fill="{PAPD}" stroke="{INK}" stroke-width=".3"/>' + txt(m + 6.5, h + 1.4, W['down'], 4.2, INK, 600, 'start')); h += 5
    return svg(f'0 0 {Fw + 2 * m:.1f} {h:.1f}', ''.join(o), label)

def fold_svg(label):
    "the skirt cut on the fold: the fabric folded so the selvedges meet in the middle, half panels along both folds"
    half = D['skirt']['cut']; ring = [q for e in half[1:] for q in e]; py0 = min(q[1] for q in ring); PL = max(q[1] for q in ring) - py0
    Hh, Ln, m, top = 70, NUM['foldlen'], 4, 10
    o = [f'<rect x="{m}" y="{top}" width="{Ln:.1f}" height="{Hh}" fill="{FAB}"/>', line([(m, top + Hh / 2), (m + Ln, top + Hh / 2)], MUTE, .5)]
    for row in (0, 1):
        for i in range(NUM['n'] // 2):
            T = lambda q, i=i, row=row: (m + i * PL + q[1] - py0, top + (q[0] if row == 0 else Hh - q[0]))
            o.append(poly([T(q) for q in ring], PAP, INK, .3))
    for yy in (top, top + Hh): o.append(line([(m, yy), (m + Ln, yy)], RED, .9, '2.4 1.2'))
    o += [txt(m + 1, top - 3.4, W['foldcut'], 4.2, RED, 700, 'start'), txt(m + 1, top + Hh + 3.6, W['foldcut'], 4.2, RED, 700, 'start'),
          txt(m + Ln - 2, top + Hh / 2 - 2.2, W['meet'], 3.6, MUTE, 600, 'end'),
          line([(m + Ln, top - 4), (m + Ln, top + Hh + 4)], RED, .6, '1.5 1'), txt(m + Ln + 1.5, top + Hh / 2, f'{fmt(Ln / 100, 2)} {W["m"]}', 5, RED, 700, 'start')]
    return svg(f'0 0 {Ln + m + 24:.1f} {top + Hh + 8:.1f}', ''.join(o), label, 'lay')

def two_ways(label, l, f):
    "the skirt laid out without a fold and on the fold, one above the other"
    c1, c2 = (c.format(L=l, F=f) for c in W['cap'])
    return f'<figure class="way"><figcaption>{c1}</figcaption>{layout_svg("skirt140", f"{label}: {c1}", False)}</figure><figure class="way"><figcaption>{c2}</figcaption>{fold_svg(f"{label}: {c2}")}</figure>'

def panel_svg(label):
    "one whole skirt panel: the half of sheet C and its mirror, with its widths and length"
    S = D['skirt']; ring = [q for e in S['cut'] for q in e[:-1]]; mir = lambda q: (-q[0], q[1]); m, t = 33, 9
    T = lambda q: (q[0] + m, q[1] + t); Tm = lambda q: T(mir(q))
    o = [poly([T(q) for q in ring], PAP, INK, .35), poly([Tm(q) for q in ring], PAP, INK, .35)]
    for e in S['fin'][1:]: o += [line([T(q) for q in e], INK, .25, '1.4 1'), line([Tm(q) for q in e], INK, .25, '1.4 1')]
    f0, f1 = T(S['cut'][0][0]), T(S['cut'][0][-1]); o.append(line([f0, f1], RED, .5, '2.4 1.2'))
    wy, hy = min(q[1] for q in ring), max(q[1] for q in ring); wx = max(q[0] for q in S['cut'][3]); hx = max(q[0] for q in S['cut'][1])
    o.append(txt(m, t + wy - 3, cm(NUM['sk_top']), 4.2, RED))
    o.append(txt(m, t + hy + 4.5, cm(NUM['sk_hem']), 4.2, RED))
    yw, yh = S['fin'][3][0][1], S['fin'][1][0][1]; x = m + 6
    o.append(C.arrow((x, t + yw + .3), (x, t + yh - .3), .35, 1.6, RED)); o.append(txt(x + 2.2, t + (yw + yh) / 2, f'{cm(NUM["sk_len"])} {W["len"]}', 4.2, RED, 700, 'middle', -90))
    o.append(txt(m - 2, t + (yw + yh) * .72, W['fold'], 3.6, RED, 600, 'middle', -90))
    return svg(f'0 0 {2 * m:.1f} {t + hy + 9:.1f}', ''.join(o), label)

# ---------- the words
IDS = ['start', 'credit', 'pdfs', 'look', 'pieces', 'fit', 'buy', 'cuttop', 'lining', 'sew1', 'sew2', 'sew3', 'sew4', 'skirt', 'cutskirt', 'sewskirt']
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Petal top and Bloom skirt in my size', desc='My own pattern for a strapless top with a slanted, flared hem and a long skirt of eight panels, drafted from Dressmaking Amóre’s video: the two PDFs, the fabric to buy, how to cut and how to sew. It reads itself aloud.',
  cover=dict(h='Petal top and Bloom skirt', lead='A strapless top that flares over the hips, with a hem that slants from right to left, over a long, soft skirt of eight panels. My own pattern in my size, drafted from Dressmaking Amóre’s video: the PDFs, how to cut and how to sew.', how='Use Next and Back, or the arrow keys. Listen reads the page aloud.'),
  credit=dict(h='Where it comes from', lines=['The Petal top and the Bloom skirt are designs by Dressmaking Amóre. She sells both patterns in every size, with her own instructions, in {shop}.',
              'Her video shows the pieces of the top and how she sews it: {video}. A short shows the skirt: {short}.',
              'This guide and my two PDFs are not her pattern. I drafted the shapes in my size from what the video and her shop page show: the pieces, the ease and the lengths. The drawings and the words are my own.'],
              tip='For another size, or her full booklet, buy her pattern.', links=('her shop', 'Petal top on YouTube', 'Bloom skirt on YouTube')),
  pdfs=dict(h='The two PDFs', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance included. Print page 1 first and check its 5 cm square. Tap a name to download it.',
            cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], names=('Petal top', 'Bloom skirt'), pieces=('1 to 12, and the lining 13 to 19', 'one panel, cut 8 times'), lining='and {l} of lining',
            tip='The top has two sheets to tape together: A with pieces 1 to 7 and B with the facings. Page 3 of each PDF shows where its pages go, page 4 whether to fold the fabric.'),
  look=dict(h='The top', lines=['Strapless and close-fitting: it holds itself up.', 'Seven panels go round the body, with princess seams over the bust. Below the waist they flare, so the hem stands out like a petal.',
            'The hem slants: it is {drop} shorter on the right side than on the left. The centre back is {cb} long.',
            'An invisible zip closes the back. Inside: a lining, facings at the top edge and the hem, and a silicone tape that grips the skin.']),
  pieces=dict(h='The 19 pieces', lines=['1 to 7, the outside: from the right centre back, round the front, to the left centre back. Each is cut once, as the two sides are not the same.',
              '8 to 12, the facings: 8 and 9 along the top edge, 10, 11 and 12 along the hem.', '13 to 19, the lining: pieces 1 to 7 cut short on the dotted red lines, where the facings take over.']),
  fit=dict(h='How it fits', lines=['Bust: 0.5 cm more than mine, like the maker’s: no ease, or a strapless top slides down.', 'Under the bust: snug, like a bra band.',
           'Waist: 3 cm more than mine. The maker adds 2: 1 more leaves room to sit and eat.', 'Hips: 13 cm more than mine. The maker adds 12: that is what makes the petal.',
           'Top edge: {front} above the bust line at the front, {side} at the sides, level with it at the centre back.'],
           tip='Sew a test top in cheap fabric first, without the lining, and pin the zip. A strapless top only stays up if it fits closely: take in or let out at the princess seams.'),
  buy=dict(h='What to buy for the top', lines=['Fabric: a firm woven, such as cotton sateen, brocade or linen. {f140} if it is 140 cm wide, {f150} if it is 150 cm.',
           'Woven fusible interfacing, as much as the fabric: the whole outside is fused to it.', 'Lining: {l}, 140 or 150 cm wide.',
           'Fusible bias stay tape 1.3 cm wide: {tape}. Two strips of interfacing 3 × 40 cm, for the zip.',
           'An invisible zip of 40 cm and an invisible zip foot, silicone gripper elastic 1.5 to 2.5 cm wide ({sil}), and a hook and eye.'],
           tip='Each amount is the shortest layout found, and 10% more for washing and for straightening the ends.'),
  cuttop=dict(h='Cutting the top', lines=['Don’t fold the fabric: fuse the interfacing to it, then open it out in one layer, right side up. The two sides of the top are not the same, so no piece goes on a fold.',
              'Lay pieces 1 to 7 printed side up, the facings 10, 11 and 12 printed side down, one 8 each way and 9 as it comes. Yellow here: printed side down.',
              'Keep every grain arrow parallel to the selvedge. Here, {L} of fabric 140 cm wide; {L2} if it is 150 cm.']),
  lining=dict(h='Cutting the lining', lines=['Don’t fold the lining either. Fold the paper of pieces 1 to 7 back on their dotted line, or trace them down to it.',
              'Lay them printed side down on the lining, opened out in one layer, right side up: the lining is the mirror of the outside.', 'Here, {L} of lining 140 or 150 cm wide.']),
  sew1=dict(h='Sew the outside and the lining', lines=['Press fusible stay tape along the top edge and the hem of pieces 1 to 7, over the sewing line, and a strip of interfacing along the centre back of 1 and 7.',
            'Sew 1 to 2, 2 to 3, and so on to 7, matching the notches. Press the seams open over a tailor’s ham. Clip the allowance above and below the bust notches so the cups lie round.',
            'Sew the lining, 13 to 19, the same way.']),
  sew2=dict(h='The zip and the facings', lines=['Sew the invisible zip to the centre back of the outside, 2 cm from the edge, from just below the top sewing line to the notch marked “zip ends”. Sew the seam below it.',
            'Sew the two 8s to 9 at the side seams, and 10 and 12 to 11.',
            'Sew the neck facing to the top of the lining and the hem facing to its bottom, side seams matched. Press the allowances towards the lining.']),
  sew3=dict(h='The top edge', lines=['Lay the lining on the outside, right sides together, side seams and princess seams matched. Sew the top edge from the facing side, and check that the two ends at the zip are level.',
            'Silicone tape: lay it on the facing, 2 mm from the seam. Cover it with baking paper so the foot doesn’t stick, and sew both its edges without stretching it.',
            'Sew the lining to the zip tape, down to the “zip ends” notch. Then sew a hook and eye at the top of the zip.']),
  sew4=dict(h='The hem and the finish', lines=['Sew the lining’s centre back below the zip. Leave a 15 cm gap in one side seam of the lining.',
            'Hem: lining and outside right sides together, side seams matched, the lining edge 2 mm above the outside one. Sew all round from the facing side.',
            'Turn the top right side out through the gap. Understitch the facings, press the top edge and the hem, and close the gap by hand.']),
  skirt=dict(h='The Bloom skirt', lines=['Eight panels, all the same, flare from the waist to the hem. Elastic in a casing gathers the waist.',
             'Each panel is {top} across at the top and {hem} at the hem, seam allowances included. It is {len} long from the waist: the maker’s 100 cm maxi, in proportion to me.',
             'Before the elastic, the waist is 64 cm more than mine, like the maker’s. The hem is {round} round.', 'Unlined: choose a light fabric that drapes, such as cotton voile, viscose or silk.']),
  cutskirt=dict(h='Cutting the skirt', lines=['The FOLD line on sheet C is the middle of the panel: never cut along it. There are two ways to use it.',
                'No fold, {L}: trace sheet C twice, turning the paper over on the FOLD line, for a whole panel. Lay the fabric out in one layer and cut 8, every other one upside down: three fit across.',
                'On the fold, {F}, no tracing: fold the fabric so both selvedges meet in the middle. Lay the FOLD line on one of the two folds, don’t cut along it, and cut 4 panels along each fold.']),
  sewskirt=dict(h='Sewing the skirt', lines=['Sew the panels into a ring, 1.5 cm from the edge. Finish the edges, or sew French seams if the fabric frays.',
                'Casing: press 1 cm under along the waist, then fold down 3 cm more. Sew close to the lower fold, leaving 4 cm open.',
                'Thread 2.5 cm elastic through with a safety pin: my waist less 3 cm, and 2 cm to overlap. Try it on, sew the ends and close the gap.',
                'Hang the skirt for a day: the sides of the panels are on the slant and drop a little. Mark the hem level from the floor, turn up 0.5 cm, then 1 cm, and sew.'])),
 'it': dict(title='Top Petal e gonna Bloom nella mia taglia', desc='Il mio cartamodello per un top senza spalline con l’orlo obliquo e svasato e una gonna lunga di otto teli, ricavato dal video di Dressmaking Amóre: i due PDF, la stoffa da comprare, come tagliare e come cucire. Si legge ad alta voce.',
  cover=dict(h='Top Petal e gonna Bloom', lead='Un top senza spalline che si allarga sui fianchi, con l’orlo che scende da destra a sinistra, su una gonna lunga e morbida di otto teli. Il mio cartamodello nella mia taglia, ricavato dal video di Dressmaking Amóre: i PDF, come tagliare e come cucire.', how='Usa Avanti e Indietro, oppure le frecce della tastiera. Ascolta legge la pagina ad alta voce.'),
  credit=dict(h='Da dove viene', lines=['Il top Petal e la gonna Bloom sono modelli di Dressmaking Amóre. Lei vende entrambi i cartamodelli in tutte le taglie, con le sue istruzioni, nel {shop}.',
              'Il suo video mostra i pezzi del top e come lo cuce: {video}. Uno short mostra la gonna: {short}.',
              'Questa guida e i miei due PDF non sono il suo cartamodello. Ho disegnato le forme nella mia taglia da quello che mostrano il video e la pagina del negozio: i pezzi, l’agio e le lunghezze. I disegni e le parole sono miei.'],
              tip='Per un’altra taglia, o per il suo libretto completo, compra il suo cartamodello.', links=('suo negozio', 'Top Petal su YouTube', 'Gonna Bloom su YouTube')),
  pdfs=dict(h='I due PDF', lead='A grandezza naturale su fogli A4, solo nero, con il margine di cucitura di 1,5 cm già compreso. Stampa prima la pagina 1 e controlla il suo quadrato di 5 cm. Tocca un nome per scaricarlo.',
            cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], names=('Top Petal', 'Gonna Bloom'), pieces=('da 1 a 12, e la fodera da 13 a 19', 'un telo, da tagliare 8 volte'), lining='e {l} di fodera',
            tip='Il top ha due fogli da unire con lo scotch: A con i pezzi da 1 a 7 e B con le paramonture. La pagina 3 di ogni PDF mostra dove vanno le sue pagine, la pagina 4 se piegare la stoffa.'),
  look=dict(h='Il top', lines=['Senza spalline e aderente: sta su da solo.', 'Sette pezzi girano intorno al corpo, con tagli princesse sul seno. Sotto la vita si allargano, così l’orlo si apre come un petalo.',
            'L’orlo è obliquo: a destra è più corto di {drop} che a sinistra. Il centro dietro è lungo {cb}.',
            'Una zip invisibile chiude il dietro. Dentro ci sono la fodera, le paramonture sul bordo in alto e sull’orlo, e un nastro in silicone che fa presa sulla pelle.']),
  pieces=dict(h='I 19 pezzi', lines=['Da 1 a 7, il fuori: dal centro dietro destro, intorno al davanti, fino al centro dietro sinistro. Si taglia ognuno una volta, perché i due lati non sono uguali.',
              'Da 8 a 12, le paramonture: 8 e 9 lungo il bordo in alto, 10, 11 e 12 lungo l’orlo.', 'Da 13 a 19, la fodera: i pezzi da 1 a 7 accorciati sulle linee rosse a puntini, dove iniziano le paramonture.']),
  fit=dict(h='Come veste', lines=['Seno: 0,5 cm più della mia misura, come nel modello originale: senza agio, se no un top senza spalline scivola giù.', 'Sotto il seno: aderente, come la fascia del reggiseno.',
           'Vita: 3 cm più della mia. La modellista ne aggiunge 2: 1 in più lascia spazio per sedersi e mangiare.', 'Fianchi: 13 cm più dei miei. La modellista ne aggiunge 12: è questo che fa il petalo.',
           'Bordo in alto: {front} sopra la linea del seno davanti, {side} ai lati, alla stessa altezza al centro dietro.'],
           tip='Cuci prima un top di prova in una stoffa economica, senza fodera, e chiudi la zip con gli spilli. Un top senza spalline sta su solo se è aderente: stringi o allarga sui tagli princesse.'),
  buy=dict(h='Cosa comprare per il top', lines=['Stoffa: un tessuto compatto, come raso di cotone, broccato o lino. {f140} se è alta 140 cm, {f150} se è alta 150 cm.',
           'Teletta adesiva tessuta, quanta la stoffa: tutto il fuori va adesivato.', 'Fodera: {l}, alta 140 o 150 cm.',
           'Nastro adesivo in sbieco largo 1,3 cm: {tape}. Due strisce di teletta da 3 × 40 cm, per la zip.',
           'Una zip invisibile da 40 cm e il piedino per zip invisibili, un elastico in silicone antiscivolo largo da 1,5 a 2,5 cm ({sil}) e un gancetto con asola.'],
           tip='Ogni quantità è il piazzamento più corto trovato, più il 10% per il lavaggio e per pareggiare i bordi.'),
  cuttop=dict(h='Tagliare il top', lines=['Non piegare la stoffa: adesiva la teletta, poi aprila in un solo strato, dritto in su. I due lati del top non sono uguali, quindi nessun pezzo va in piega.',
              'Metti i pezzi da 1 a 7 con la stampa in su, le paramonture 10, 11 e 12 con la stampa in giù, un 8 per verso e il 9 come viene. In giallo qui: stampa in giù.',
              'Tieni ogni freccia del drittofilo parallela alla cimosa. Qui servono {L} di stoffa alta 140 cm; {L2} se è alta 150 cm.']),
  lining=dict(h='Tagliare la fodera', lines=['Non piegare nemmeno la fodera. Piega indietro la carta dei pezzi da 1 a 7 sulla loro linea a puntini, o ricalcali fino a lì.',
              'Mettili con la stampa in giù sulla fodera aperta in un solo strato, dritto in su: la fodera è lo specchio del fuori.', 'Qui servono {L} di fodera alta 140 o 150 cm.']),
  sew1=dict(h='Cucire il fuori e la fodera', lines=['Stira il nastro adesivo lungo il bordo in alto e l’orlo dei pezzi da 1 a 7, sopra la linea di cucitura, e una striscia di teletta lungo il centro dietro di 1 e 7.',
            'Cuci 1 a 2, 2 a 3 e così via fino a 7, facendo combaciare le tacche. Stira le cuciture aperte sul cuscino da sarto. Incidi il margine sopra e sotto le tacche del seno, così le coppe restano tonde.',
            'Cuci la fodera, da 13 a 19, allo stesso modo.']),
  sew2=dict(h='La zip e le paramonture', lines=['Cuci la zip invisibile al centro dietro del fuori, a 2 cm dal bordo, da appena sotto la cucitura in alto fino alla tacca segnata “zip ends” (fine della zip). Cuci la cucitura sotto.',
            'Cuci i due 8 al 9 sulle cuciture dei fianchi, e il 10 e il 12 all’11.',
            'Cuci la paramontura in alto al bordo della fodera e quella dell’orlo al suo fondo, con le cuciture dei fianchi una sull’altra. Stira i margini verso la fodera.']),
  sew3=dict(h='Il bordo in alto', lines=['Metti la fodera sul fuori, dritto contro dritto, con le cuciture dei fianchi e i tagli princesse uno sull’altro. Cuci il bordo in alto dal lato della paramontura e controlla che i due capi alla zip siano pari.',
            'Nastro in silicone: mettilo sulla paramontura, a 2 mm dalla cucitura. Coprilo con carta da forno perché il piedino non si attacchi, e cuci entrambi i suoi bordi senza tirarlo.',
            'Cuci la fodera al nastro della zip, fino alla tacca “zip ends”. Poi cuci un gancetto in cima alla zip.']),
  sew4=dict(h='L’orlo e la rifinitura', lines=['Cuci il centro dietro della fodera sotto la zip. Lascia un’apertura di 15 cm in una cucitura di fianco della fodera.',
            'Orlo: fodera e fuori dritto contro dritto, cuciture dei fianchi una sull’altra, il bordo della fodera 2 mm sopra quello del fuori. Cuci tutto intorno dal lato della paramontura.',
            'Rivolta il top attraverso l’apertura. Fai la sottoimpuntura sulle paramonture, stira il bordo in alto e l’orlo, e chiudi l’apertura a mano.']),
  skirt=dict(h='La gonna Bloom', lines=['Otto teli, tutti uguali, si allargano dalla vita all’orlo. Un elastico in un tunnel arriccia la vita.',
             'Ogni telo è largo {top} in alto e {hem} all’orlo, margini compresi. È lungo {len} dalla vita: la versione lunga da 100 cm della modellista, in proporzione a me.',
             'Prima dell’elastico la vita è 64 cm più della mia, come nel modello originale. L’orlo gira per {round}.', 'Senza fodera: scegli una stoffa leggera che cade bene, come voile di cotone, viscosa o seta.']),
  cutskirt=dict(h='Tagliare la gonna', lines=['La linea FOLD del foglio C è il centro del telo: non tagliarla mai. Ci sono due modi di usarla.',
                'Senza piega, {L}: ricalca il foglio C due volte, girando la carta sulla linea FOLD, per un telo intero. Apri la stoffa in un solo strato e tagliane 8, uno sì e uno no a testa in giù: ce ne stanno tre in larghezza.',
                'In piega, {F}, senza ricalcare: piega la stoffa in modo che le due cimose si incontrino al centro. Metti la linea FOLD su una delle due pieghe, non tagliarla, e taglia 4 teli lungo ogni piega.']),
  sewskirt=dict(h='Cucire la gonna', lines=['Cuci i teli ad anello, a 1,5 cm dal bordo. Rifinisci i margini, o fai cuciture all’inglese se la stoffa si sfilaccia.',
                'Tunnel: stira 1 cm verso l’interno lungo la vita, poi piega giù altri 3 cm. Cuci vicino alla piega in basso, lasciando 4 cm aperti.',
                'Infila l’elastico da 2,5 cm con una spilla da balia: la mia vita meno 3 cm, più 2 cm da sovrapporre. Provala, cuci i capi e chiudi l’apertura.',
                'Appendi la gonna per un giorno: i lati dei teli sono in sbieco e cedono un po’. Segna l’orlo pari da terra, gira 0,5 cm, poi 1 cm, e cuci.'])),
 'de': dict(title='Petal-Top und Bloom-Rock in meiner Größe', desc='Mein eigener Schnitt für ein trägerloses Top mit schrägem, ausgestelltem Saum und einen langen Rock aus acht Bahnen, nach dem Video von Dressmaking Amóre: die zwei PDFs, der Stoff, Zuschnitt und Nähen. Die Seite liest sich vor.',
  cover=dict(h='Petal-Top und Bloom-Rock', lead='Ein trägerloses Top, das über den Hüften ausstellt, mit einem Saum, der von rechts nach links abfällt, über einem langen, weichen Rock aus acht Bahnen. Mein eigener Schnitt in meiner Größe, nach dem Video von Dressmaking Amóre: die PDFs, Zuschnitt und Nähen.', how='Nimm Weiter und Zurück oder die Pfeiltasten. Anhören liest die Seite vor.'),
  credit=dict(h='Woher es kommt', lines=['Das Petal-Top und der Bloom-Rock sind Entwürfe von Dressmaking Amóre. Sie verkauft beide Schnitte in allen Größen, mit ihrer eigenen Anleitung, in {shop}.',
              'Ihr Video zeigt die Teile des Tops und wie sie es näht: {video}. Ein Short zeigt den Rock: {short}.',
              'Diese Anleitung und meine zwei PDFs sind nicht ihr Schnitt. Ich habe die Formen in meiner Größe nach dem gezeichnet, was das Video und ihre Shopseite zeigen: die Teile, die Zugaben und die Längen. Die Zeichnungen und die Worte sind meine eigenen.'],
              tip='Für eine andere Größe oder ihr ganzes Heft kauf ihren Schnitt.', links=('ihrem Shop', 'Petal-Top auf YouTube', 'Bloom-Rock auf YouTube')),
  pdfs=dict(h='Die zwei PDFs', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe. Druck zuerst Seite 1 und miss ihr 5-cm-Quadrat nach. Tipp auf einen Namen, um ihn herunterzuladen.',
            cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], names=('Petal-Top', 'Bloom-Rock'), pieces=('1 bis 12, und das Futter 13 bis 19', 'eine Bahn, 8-mal zugeschnitten'), lining='und {l} Futter',
            tip='Das Top hat zwei Bögen zum Zusammenkleben: A mit den Teilen 1 bis 7 und B mit den Besätzen. Seite 3 jedes PDFs zeigt, wohin seine Seiten gehören, Seite 4, ob du den Stoff faltest.'),
  look=dict(h='Das Top', lines=['Trägerlos und eng: es hält von selbst.', 'Sieben Teile gehen um den Körper, mit Prinzessnähten über der Brust. Unter der Taille stellen sie aus, sodass der Saum absteht wie ein Blütenblatt.',
            'Der Saum ist schräg: rechts {drop} kürzer als links. Die hintere Mitte ist {cb} lang.',
            'Ein nahtverdeckter Reißverschluss schließt den Rücken. Innen: ein Futter, Besätze an der Oberkante und am Saum und ein Silikonband, das auf der Haut hält.']),
  pieces=dict(h='Die 19 Teile', lines=['1 bis 7, außen: von der rechten hinteren Mitte um das Vorderteil bis zur linken hinteren Mitte. Jedes wird einmal zugeschnitten, weil die zwei Seiten nicht gleich sind.',
              '8 bis 12, die Besätze: 8 und 9 an der Oberkante, 10, 11 und 12 am Saum.', '13 bis 19, das Futter: die Teile 1 bis 7, an den roten gepunkteten Linien gekürzt, wo die Besätze beginnen.']),
  fit=dict(h='Wie es sitzt', lines=['Brust: 0,5 cm mehr als mein Maß, wie im Original: ohne Zugabe, sonst rutscht ein trägerloses Top.', 'Unter der Brust: eng, wie ein BH-Band.',
           'Taille: 3 cm mehr als meine. Die Designerin gibt 2 zu: 1 mehr lässt Platz zum Sitzen und Essen.', 'Hüften: 13 cm mehr als meine. Die Designerin gibt 12 zu: das macht das Blütenblatt.',
           'Oberkante: vorn {front} über der Brustlinie, an den Seiten {side}, in der hinteren Mitte auf ihrer Höhe.'],
           tip='Näh zuerst ein Probetop aus billigem Stoff, ohne Futter, und steck den Reißverschluss. Ein trägerloses Top hält nur, wenn es eng sitzt: nimm an den Prinzessnähten ein oder gib zu.'),
  buy=dict(h='Was du für das Top kaufst', lines=['Stoff: ein fester Webstoff, etwa Baumwollsatin, Brokat oder Leinen. {f140} bei 140 cm Breite, {f150} bei 150 cm.',
           'Gewebte Bügeleinlage, so viel wie Stoff: das ganze Außenteil wird damit verstärkt.', 'Futter: {l}, 140 oder 150 cm breit.',
           'Formband, schräg geschnitten, 1,3 cm breit: {tape}. Zwei Streifen Einlage, 3 × 40 cm, für den Reißverschluss.',
           'Ein nahtverdeckter Reißverschluss, 40 cm, mit dem passenden Füßchen, Silikon-Gummiband 1,5 bis 2,5 cm breit ({sil}) und ein Haken mit Öse.'],
           tip='Jede Menge ist das kürzeste gefundene Schnittbild, plus 10 % fürs Waschen und zum Geradeschneiden der Enden.'),
  cuttop=dict(h='Das Top zuschneiden', lines=['Falte den Stoff nicht: bügle die Einlage auf und leg ihn einlagig aus, rechte Seite oben. Die zwei Seiten des Tops sind nicht gleich, also kommt kein Teil in den Bruch.',
              'Leg die Teile 1 bis 7 mit dem Druck nach oben, die Besätze 10, 11 und 12 mit dem Druck nach unten, eine 8 in jede Richtung und die 9, wie sie kommt. Gelb hier: Druck nach unten.',
              'Jeder Fadenlaufpfeil liegt parallel zur Webkante. Hier: {L} Stoff, 140 cm breit; {L2} bei 150 cm.']),
  lining=dict(h='Das Futter zuschneiden', lines=['Auch das Futter nicht falten. Falte das Papier der Teile 1 bis 7 an ihrer gepunkteten Linie um, oder zeichne sie bis dahin ab.',
              'Leg sie mit dem Druck nach unten auf das einlagige Futter, rechte Seite oben: das Futter ist das Spiegelbild des Außenteils.', 'Hier: {L} Futter, 140 oder 150 cm breit.']),
  sew1=dict(h='Außen und Futter nähen', lines=['Bügle Formband an der Oberkante und am Saum der Teile 1 bis 7 auf, über die Nahtlinie, und einen Streifen Einlage an der hinteren Mitte von 1 und 7.',
            'Näh 1 an 2, 2 an 3 und so weiter bis 7, Knipse auf Knipse. Bügle die Nähte über einem Bügelkissen auseinander. Knips die Zugabe über und unter den Brustknipsen ein, damit die Cups rund liegen.',
            'Näh das Futter, 13 bis 19, genauso.']),
  sew2=dict(h='Reißverschluss und Besätze', lines=['Näh den nahtverdeckten Reißverschluss an die hintere Mitte des Außenteils, 2 cm vom Rand, von knapp unter der oberen Nahtlinie bis zum Knips „zip ends“ (Ende des Reißverschlusses). Näh die Naht darunter.',
            'Näh die zwei 8 an den Seitennähten an die 9, und 10 und 12 an die 11.',
            'Näh den oberen Besatz an die Oberkante des Futters und den Saumbesatz an seine Unterkante, Seitennaht auf Seitennaht. Bügle die Zugaben zum Futter.']),
  sew3=dict(h='Die Oberkante', lines=['Leg das Futter rechts auf rechts auf das Außenteil, Seitennähte und Prinzessnähte aufeinander. Näh die Oberkante von der Besatzseite und prüf, dass die zwei Enden am Reißverschluss gleich hoch sind.',
            'Silikonband: leg es auf den Besatz, 2 mm von der Naht. Deck es mit Backpapier ab, damit das Füßchen nicht klebt, und näh beide Kanten, ohne es zu dehnen.',
            'Näh das Futter an das Reißverschlussband, bis zum Knips „zip ends“. Dann näh einen Haken mit Öse oben an den Reißverschluss.']),
  sew4=dict(h='Saum und Abschluss', lines=['Näh die hintere Mitte des Futters unter dem Reißverschluss. Lass in einer Seitennaht des Futters 15 cm offen.',
            'Saum: Futter und Außenteil rechts auf rechts, Seitennaht auf Seitennaht, die Futterkante 2 mm über der äußeren. Näh rundherum von der Besatzseite.',
            'Wende das Top durch die Öffnung. Steppe die Besätze unter, bügle Oberkante und Saum und schließ die Öffnung von Hand.']),
  skirt=dict(h='Der Bloom-Rock', lines=['Acht gleiche Bahnen werden von der Taille zum Saum weiter. Ein Gummiband in einem Tunnel rafft die Taille.',
             'Jede Bahn ist oben {top} und am Saum {hem} breit, mit Nahtzugaben. Sie ist {len} lang ab der Taille: die lange Version der Designerin mit 100 cm, auf mich umgerechnet.',
             'Vor dem Gummiband ist die Taille 64 cm weiter als meine, wie im Original. Der Saum misst {round} rundherum.', 'Ohne Futter: nimm einen leichten, fließenden Stoff wie Baumwollvoile, Viskose oder Seide.']),
  cutskirt=dict(h='Den Rock zuschneiden', lines=['Die Linie FOLD auf Bogen C ist die Mitte der Bahn: schneide nie an ihr entlang. Es gibt zwei Wege.',
                'Ohne Bruch, {L}: zeichne Bogen C zweimal ab und wende das Papier an der Linie FOLD, für eine ganze Bahn. Leg den Stoff einlagig aus und schneide 8 zu, jede zweite umgedreht: drei passen nebeneinander.',
                'Im Bruch, {F}, ohne Abzeichnen: falte den Stoff so, dass sich beide Webkanten in der Mitte treffen. Leg die Linie FOLD an einen der zwei Brüche, schneide dort nicht, und schneide 4 Bahnen an jedem Bruch zu.']),
  sewskirt=dict(h='Den Rock nähen', lines=['Näh die Bahnen zu einem Ring, 1,5 cm vom Rand. Versäubere die Kanten, oder näh französische Nähte, wenn der Stoff ausfranst.',
                'Tunnel: bügle an der Taille 1 cm nach innen, dann noch 3 cm. Steppe knapp an der unteren Bruchkante und lass 4 cm offen.',
                'Zieh das 2,5 cm breite Gummiband mit einer Sicherheitsnadel ein: meine Taille minus 3 cm, plus 2 cm zum Überlappen. Probier an, näh die Enden zusammen und schließ die Öffnung.',
                'Häng den Rock einen Tag auf: die Seiten der Bahnen liegen schräg und geben etwas nach. Markier den Saum vom Boden aus gerade, schlag 0,5 cm und dann 1 cm um und näh.']))}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t['lines']])
def cover(t):
    return (f'<section id="start" class="cover"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p></div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart">{outfit_svg(t["h"], "cov")}</div></section>\n')

def slides():
    t = X; B = NUM['buy']; p = t['pdfs']; lk = t['credit']['links']
    pdfs = table('pdfs', p, p['cols'], [[f'<a href="{up}{PDF[0]}" download>{p["names"][0]}</a>', str(NUM['pages_top']), p['pieces'][0], f'{mm(B["top140"])} / {mm(B["top150"])}, ' + p['lining'].format(l=mm(B['lining140']))],
                                       [f'<a href="{up}{PDF[1]}" download>{p["names"][1]}</a>', str(NUM['pages_skirt']), p['pieces'][1], f'{mm(B["skirt140"])} / {mm(B["skirt150"])}']])
    return [cover(t['cover']), slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), video=a_(VIDEO, lk[1]), short=a_(SHORT, lk[2]))), pdfs,
            slide('look', fill(t['look'], drop=cm(NUM['drop']), cb=cm(NUM['cb'])), outfit_svg(t['look']['h'])),
            slide('pieces', t['pieces'], pieces_svg(t['pieces']['h'])),
            slide('fit', fill(t['fit'], front=cm(NUM['front_above']), side=cm(NUM['side_above']))),
            slide('buy', fill(t['buy'], f140=mm(B['top140']), f150=mm(B['top150']), l=mm(B['lining140']), tape=mm(NUM['tape']), sil=mm(NUM['sil']))),
            slide('cuttop', fill(t['cuttop'], L=LEN_('top140'), L2=LEN_('top150')), across_svg('top140', t['cuttop']['h'])),
            slide('lining', fill(t['lining'], L=LEN_('lining140')), across_svg('lining140', t['lining']['h'])),
            slide('sew1', t['sew1']), slide('sew2', t['sew2']), slide('sew3', t['sew3']), slide('sew4', t['sew4']),
            slide('skirt', fill(t['skirt'], top=cm(NUM['sk_top']), hem=cm(NUM['sk_hem']), len=cm(NUM['sk_len']), round=mm(NUM['sk_hemround'] / 100)), panel_svg(t['skirt']['h'])),
            slide('cutskirt', fill(t['cutskirt'], L=mm(B['skirt140']), F=mm(NUM['fold'])), two_ways(t['cutskirt']['h'], mm(B['skirt140']), mm(NUM['fold'])), 'wide'),
            slide('sewskirt', t['sewskirt'])]

CSS = C.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.way{margin:0}.way+.way{margin-top:.5em}.way figcaption{font-weight:700;color:var(--red)}
.lays .way svg.lay{max-height:calc((100dvh - 480px) / 2);min-width:0}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · reads aloud', 'Petal top and Bloom skirt', 'My pattern in my size for a strapless top with a slanted petal hem and a long skirt of eight panels, drafted from Dressmaking Amóre’s video. The PDFs, the fabric to buy, cutting and sewing.', 'Open the guide', ('Top (PDF)', 'Skirt (PDF)')),
         'it': ('Cartamodello e guida · si legge ad alta voce', 'Top Petal e gonna Bloom', 'Il mio cartamodello nella mia taglia per un top senza spalline con l’orlo a petalo obliquo e una gonna lunga di otto teli, ricavato dal video di Dressmaking Amóre. I PDF, la stoffa da comprare, il taglio e il cucito.', 'Apri la guida', ('Top (PDF)', 'Gonna (PDF)')),
         'de': ('Schnitt und Anleitung · liest sich vor', 'Petal-Top und Bloom-Rock', 'Mein Schnitt in meiner Größe für ein trägerloses Top mit schrägem Blütenblatt-Saum und einen langen Rock aus acht Bahnen, nach dem Video von Dressmaking Amóre. Die PDFs, der Stoff, Zuschnitt und Nähen.', 'Anleitung öffnen', ('Oberteil (PDF)', 'Rock (PDF)'))}[lang]
    u = f'{up_}petal/{P_[lang]}'
    return (f'<li class="card"><a class="pic petal" href="{u}" tabindex="-1" aria-hidden="true">{outfit_svg(T[1], "cardpic")}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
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
