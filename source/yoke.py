"""The pleated yoke skirt in my size: the PDF of my pattern, the fabric, where each piece goes, and every sewing step,
written for a first skirt. Builds yoke-skirt/ in one language: GUIDE_LANG=en|it|de python3 yoke.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the fabric page, the piece sizes and the tables of
where each piece goes come from guidekit.py, which every pattern guide uses.

The skirt is the first one in the Pinterest video "Simple fashion design tutorial" by PapaHany. Mine was drafted in my size
from what the video shows. yoke-skirt/yoke_site.json holds what the pictures need: the skirt, the pieces of the PDF's
sheets, the fabric layouts a program found and the garment numbers the text quotes. It holds no measurements. The pattern
scripts and my measurements stay private: when the pattern changes, the PDF in yoke-skirt/ and that file are copied in again."""
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'yoke-skirt', 'yoke_site.json'))); NUM = D['nums']; B = NUM['buy']
URL = 'https://laura-guerinoni.github.io/Sewing/yoke-skirt/'
PDF = 'yoke-skirt-my-size.pdf'                                         # in yoke-skirt/, made by the private pattern script
PIN_ID = '794955771765521660'; PIN = f'https://www.pinterest.com/pin/{PIN_ID}/'
PIN_IMG = 'https://i.pinimg.com/736x/22/cc/7d/22cc7db2cab820046f09487bc3c97be8.jpg'   # the pin's own image (its og:image), shown on the homepage card
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE = G.INK, G.PAP, G.ROSE, G.ROSE2, G.FAB, G.RED, G.CREAM, G.MUTE, G.FACE
GREY, GREY2, BELT = '#ebe8e6', '#9a9390', '#b9b1ac'                     # the light style (guidekit.py): pale fills, thin lines
EDGE, SEW, sew, fold = G.EDGE, G.SEW, G.sew, G.fold
LAY = ('oneway140', 'oneway150')                                       # every piece the same way up: right for any fabric, and no longer
W = {'en': dict(front='Front', back='Back', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half'), pf='pleat fold line', mid='middle line',
                before='Before: the lines on the right side', after='After: the two folds meet', sec='Seen from the top edge', snip='snip', a='4 cm', b='edges to the middle',
                c='in half again: 1 cm', d='sew both edges', cut3='cut into 3 loops of {x}', top='top', stitch='sew 1 cm from the top'),
     'it': dict(front='Davanti', back='Dietro', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà'), pf='linea di piega', mid='linea centrale',
                before='Prima: le linee sul dritto', after='Dopo: le due pieghe si toccano', sec='Visto dal bordo in alto', snip='taglietto', a='4 cm', b='bordi al centro',
                c='ancora a metà: 1 cm', d='cuci i due bordi', cut3='taglia 3 passanti da {x}', top='sopra', stitch='cuci a 1 cm dal bordo'),
     'de': dict(front='Vorn', back='Hinten', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'), pf='Faltlinie', mid='Mittellinie',
                before='Vorher: die Linien auf der rechten Seite', after='Nachher: die zwei Kanten treffen sich', sec='Von der oberen Kante gesehen', snip='Knipser', a='4 cm', b='Kanten zur Mitte',
                c='nochmal halb: 1 cm', d='beide Kanten nähen', cut3='in 3 Schlaufen zu {x} schneiden', top='oben', stitch='1 cm von oben nähen')}[L]
mm = G.mm; cm = G.cm
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
badge = G.badge

# ---------- pictures, in cm
def skirt_svg(label, cls='pic', nums=True):
    "the skirt, front and back, as page 2 of the PDF draws it"
    V = D['views']; o = []
    for l in V['lines']:
        w, f = l['w'], l['fill']
        if f and w == .7: o.append(poly(l['p'], GREY, EDGE, .35))              # the skirt
        elif f and w == .6: o.append(poly(l['p'], BELT, EDGE, .25))            # the belt
        elif f: o.append(poly(l['p'], 'none', '#c9a24a', .45))                 # its buckle
        elif w >= 1.2: o.append(line(l['p'], EDGE, .5))                        # the zip
        else: o.append(line(l['p'], GREY2, .3 if w >= .45 else .2))            # seams, pleats and loops
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4, INK, 600))
        elif nums: o.append(badge(t['x'], t['y'] - .3, t['t'], 2.5 if t['t'] in '12' else 3.0))
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def sheet_pieces(only=None, snips=False):
    "the pieces of sheets A, B and C side by side, as the PDF lays them: (svg body, width, height)"
    o = []; ox = 0; hmax = 0
    for name in 'ABC':
        gs = [g for g in D['sheets'][name] if not only or g['k'] in only]
        if not gs: continue
        x0 = min(q[0] for g in gs for q in g['cut']); y0 = min(q[1] for g in gs for q in g['cut'])
        T = lambda q, ox=ox, x0=x0, y0=y0: (q[0] - x0 + ox, q[1] - y0)
        for g in gs:
            o.append(poly([T(q) for q in g['cut']], PAP, EDGE, .5))
            for e in g['fold']: o.append(fold([T(q) for q in e]))
            for e in g['pleat']: o.append(line([T(q) for q in e], RED, .35, '2.6 .9 .5 .9'))
            for e in g['mid']: o.append(line([T(q) for q in e], RED, .22))
            if snips: o += [f'<circle cx="{T(q)[0]:.2f}" cy="{T(q)[1]:.2f}" r=".7" fill="{RED}"/>' for e in g['pleat'] + g['mid'] for q in (e[0], e[-1])]
            x, y = T(g['label']); o.append(badge(x, y - .5, g['k'], 3.6))
            hmax = max(hmax, max(T(q)[1] for q in g['cut']))
        ox = max(T(q)[0] for g in gs for q in g['cut']) + 5
    return ''.join(o), ox - 5, hmax

def pieces_svg(label):
    o, w, h = sheet_pieces(); return svg(f'-1 -1 {w + 2:.1f} {h + 2:.1f}', o, label)

def mark_svg(label):
    "pieces 3 and 4 with their pleat lines, a snip at both ends of each"
    o, w, h = sheet_pieces('34', snips=True); o = [o]; y = h + 5
    o.append(line([(1, y), (9, y)], RED, .35, '2.6 .9 .5 .9') + txt(10.5, y, W['pf'], 3.4, INK, 600, 'start'))
    o.append(line([(46, y), (54, y)], RED, .22) + txt(55.5, y, W['mid'], 3.4, INK, 600, 'start'))
    return svg(f'-1 -1 {w + 2:.1f} {h + 9:.1f}', ''.join(o), label)

def two_lines(x, y, t, fs, col=INK, w=700, anchor='middle'):
    "a caption on two lines, split at its colon or nearest its middle"
    if len(t) <= 12: a, b = t, ''
    elif ': ' in t: a, b = t.split(': ', 1); a += ':'
    else:
        ws = t.split(' '); n = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(t) / 2)) if len(ws) > 1 else 1; a, b = ' '.join(ws[:n]), ' '.join(ws[n:])
    return txt(x, y, a, fs, col, w, anchor) + (txt(x, y + fs * 1.15, b, fs, col, w, anchor) if b else '')

def pleat_svg(label):
    "one inverted pleat: the lines before, the folds meeting after, and the fold seen from the top edge"
    o = []; y0, hh = 11, 30
    # before
    o.append(f'<rect x="0" y="{y0}" width="48" height="{hh}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
    for x in (12, 36): o.append(line([(x, y0), (x, y0 + hh)], RED, .4, '2.6 .9 .5 .9'))
    o.append(line([(24, y0), (24, y0 + hh)], RED, .25))
    for a, b in ((12.6, 23.4), (35.4, 24.6)):
        o.append(line([(a, y0 + 9), (b, y0 + 9)], RED, .25)); d = 1 if b > a else -1
        o.append(f'<path d="M{b:.2f} {y0 + 9:.2f}L{b - d * 1.4:.2f} {y0 + 8.4:.2f}L{b - d * 1.4:.2f} {y0 + 9.6:.2f}Z" fill="{RED}"/>')
        o.append(txt((a + b) / 2, y0 + 6.4, '6 cm', 3.2, RED, 600))
    o.append(two_lines(24, 2.4, W['before'], 3.2, INK, 600))
    o.append(two_lines(12, y0 + hh + 3.4, W['pf'], 2.8, G.GREY, 400) + two_lines(36, y0 + hh + 3.4, W['pf'], 2.8, G.GREY, 400) + two_lines(24, y0 + hh + 10.4, W['mid'], 2.8, G.GREY, 400))
    o.append(badge(5, y0 + hh - 4.5, '3', 2.8) + badge(43, y0 + hh - 4.5, '4', 2.8))
    # after: 12 cm narrower
    x0 = 60; c = x0 + 18; o.append(f'<rect x="{x0}" y="{y0}" width="36" height="{hh}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(line([(c - .4, y0), (c - .4, y0 + hh)], EDGE, .25) + line([(c + .4, y0), (c + .4, y0 + hh)], EDGE, .25))
    o.append(sew([(x0 + 1, y0 + 1), (x0 + 35, y0 + 1)], sw=.25))
    o.append(two_lines(c, 2.4, W['after'], 3.2, INK, 600))
    yl = y0 + hh + 3.4; o.append(sew([(x0, yl), (x0 + 6, yl)], sw=.25) + txt(x0 + 7.5, yl, W['stitch'], 2.8, G.GREY, 400, 'start'))
    # the fold, from the top edge
    ys = yl + 6; g = 1.6
    path = (f'M{x0} {ys}L{c - .6} {ys}Q{c + .5} {ys + g / 2} {c - .6} {ys + g}L{c - 5.4} {ys + g}Q{c - 6.5} {ys + 1.5 * g} {c - 5.4} {ys + 2 * g}'
            f'L{c + 5.4} {ys + 2 * g}Q{c + 6.5} {ys + 1.5 * g} {c + 5.4} {ys + g}L{c + .6} {ys + g}Q{c - .5} {ys + g / 2} {c + .6} {ys}L{x0 + 36} {ys}')
    o.append(f'<path d="{path}" fill="none" stroke="{EDGE}" stroke-width=".35" stroke-linejoin="round"/>')
    o.append(txt(c, ys + 2 * g + 4, W['sec'], 2.8, G.GREY, 400))
    return svg(f'-1 -1 99 {ys + 2 * g + 7:.1f}', ''.join(o), label)

def loop_svg(label):
    "the loop strip folded, seen from its end, and cut into three"
    o = []; k = 3; y = 8
    def sec(x, kind):
        if kind == 0: return line([(x, y), (x + 4 * k, y)], EDGE, .4)
        if kind == 1: return line([(x + 1 * k, y - .9), (x + .15 * k, y - .9), (x, y - .45), (x + .15 * k, y), (x + 1.85 * k, y), (x + 2 * k, y - .45), (x + 1.85 * k, y - .9), (x + 1 * k, y - .9)], EDGE, .4)
        s_ = line([(x + 1 * k, y), (x + .15 * k, y), (x, y - 1.2), (x + .15 * k, y - 2.4), (x + 1 * k, y - 2.4)], EDGE, .4) + line([(x + 1 * k, y - .8), (x + .3 * k, y - .8)], EDGE, .3) + line([(x + 1 * k, y - 1.6), (x + .3 * k, y - 1.6)], EDGE, .3)
        if kind == 3: s_ += ''.join(sew([(x + xx * k, y - 3.4), (x + xx * k, y + 1)], sw=.25) for xx in (.2, .85))
        return s_
    caps = (W['a'], W['b'], W['c'], W['d']); xs = (2, 32, 60, 84); wd = (12, 6, 3, 3)
    for i, (x, c) in enumerate(zip(xs, caps)): o.append(sec(x, i) + two_lines(x + wd[i] / 2, y + 5, c, 2.8, INK, 600))
    for i in range(3): o.append(line([(xs[i] + wd[i] + 3, y - 1), (xs[i + 1] - 3, y - 1)], G.LEAD, .25, '1 .8'))
    # the strip, 27 cm, cut in three
    sy = y + 17; s_ = 3.3
    o.append(f'<rect x="2" y="{sy}" width="{27 * s_:.1f}" height="{1 * s_:.1f}" fill="{FAB}" stroke="{EDGE}" stroke-width=".4"/>')
    for j in (1, 2): xx = 2 + 9 * j * s_; o.append(line([(xx, sy - 2), (xx, sy + s_ + 2)], RED, .3, '1 .7'))
    o.append(badge(2 + 4.5 * s_, sy + s_ / 2, '5', 2.4))
    o.append(txt(2 + 13.5 * s_, sy + s_ + 5, W['cut3'].format(x=cm(NUM['loop'][1])), 3, INK, 600))
    return svg(f'0 0 {27 * s_ + 6:.1f} {sy + s_ + 8:.1f}', ''.join(o), label)

# ---------- the words
IDS = ['start', 'fabric', 'credit', 'pdf', 'look', 'pieces', 'words', 'tools', 'print', 'fit', 'fold', 'cut140', 'cut150', 'inter', 'mark',
       'sew1', 'sew2', 'sew3', 'sew4', 'sew5', 'sew6', 'sew7', 'sew8', 'sew9', 'sew10']
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Pleated yoke skirt in my size', desc='My own pattern for a long A-line skirt with a curved yoke, inverted pleats and belt loops, drafted from a Pinterest video by PapaHany: the PDF, the fabric, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Pleated yoke skirt', lead='A long A-line skirt with a curved yoke, inverted pleats, an invisible zip and belt loops. My pattern in my size, every step explained for a first skirt.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='New: pleats and an invisible zip. Slowly, it works.', who='PapaHany on Pinterest'),
  fabric=dict(h='The fabric', lead='One fabric for the whole skirt, the yokes inside too. No lining.',
              rows=[('Good', 'A medium-weight woven fabric that keeps a crease when you press it: wool or wool-blend suiting, gabardine, cotton twill, linen or linen-viscose. The skirt in the video is grey suiting.'),
                    ('Weight', 'Medium: about 180 to 280 g per square metre. Hold it up: it should hang straight, not stand out stiffly.'),
                    ('Avoid', 'Stretchy knits like jersey, thin slippery fabric like satin or chiffon, and very stiff fabric like denim or canvas: the pleats won’t lie flat.'),
                    ('Test it', 'Fold a corner and press it with the iron. If the crease is still sharp after a minute, the pleats will be too.')],
              extra=[('Interfacing', 'Light woven fusible interfacing, 90 cm wide: {i}. Only for the outside yokes.'), ('Zip', 'One invisible zip, 25 cm or longer, the colour of the fabric, and an invisible zip foot for your machine.'),
                     ('Thread', 'One spool of polyester thread, the colour of the fabric.'), ('Belt', 'A belt up to 4 cm wide, if you want one.')],
              tip='Each amount is the shortest layout on fabric folded in two, and 10% more for washing and for straightening the ends. Every piece points the same way in it, so it also works for a print with a top and a bottom.'),
  credit=dict(h='Where it comes from', lines=['The skirt is the first one in the Pinterest video “Simple fashion design tutorial” by PapaHany: {pin}.',
              'The video shows how to draw it: a skirt block, the darts moved into a curved yoke, and the skirt below cut open for two pleats of 6 + 6 cm.',
              'This guide and my PDF are my own. I drafted the pattern in my size from what the video shows. The drawings and the words are my own too.'],
              tip='Nobody has sewn this pattern yet. Sew the yokes in cheap cotton first and try them on (page 10).', link='the pin on Pinterest'),
  pdf=dict(h='The PDF', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance and the 3 cm hem included (2 cm at the centre back, for the zip). Pages 1 to 6 are the instructions, the rest the pattern. Tap the name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], name='Pleated yoke skirt', pieces='1 to 5'),
  look=dict(h='What you are making', lines=['A long skirt that sits at the waist and falls to the lower calf: {skirt} from the waist to the hem.',
            'At the top, a curved yoke, pieces 1 and 2, fits the waist and the hips. It does the work of darts.',
            'Below it the skirt, pieces 3 and 4, has a flat panel in the middle and an inverted pleat on each side of it, at the front and at the back. The pleats open as you walk: the hem is {hem} round.',
            'An invisible zip closes the centre back. Six loops, made from piece 5, hold a belt.']),
  pieces=dict(h='The 5 pieces', names=['Front yoke', 'Back yoke', 'Front skirt', 'Back skirt', 'Belt loops'],
              cut=['2 on the fold: outside and inside', '4: 2 outside, 2 inside', '1 on the fold', '2', '1 through both layers: 2 strips'],
              tip='Measure each paper piece once it is taped: across at its widest and along its grain arrow. If it is more than 3 mm off the table, the pages were not printed at 100%.'),
  words=dict(h='Words you will meet', words=[('Right side', 'The nice side of the fabric, the one that shows outside.'), ('Wrong side', 'The other side, inside the skirt.'),
             ('Right sides together', 'The two nice sides face each other while you sew. The seam ends up hidden inside.'), ('Selvedge', 'The two long finished edges of the fabric. They don’t fray.'),
             ('Fold', 'Where the fabric is folded in two. A piece marked FOLD goes exactly on it and is never cut there.'), ('Grain arrow', 'The arrow on each piece. Lay it parallel to the selvedge, or the skirt will twist.'),
             ('Seam allowance', 'The 1.5 cm between the edge and the sewing line. It is already in the pattern.'), ('Notch', 'A little mark on the edge. Snip 3 mm into it, and match it with the same notch on the next piece.'),
             ('Yoke', 'The shaped band at the top of the skirt, under the belt.'), ('Inverted pleat', 'Two folds that meet in the middle on the outside. The extra fabric is folded away behind them.'),
             ('Interfacing', 'A thin fabric with glue on one side. Ironed on, it makes the yoke firm.'), ('Zigzag', 'A zigzag stitch over a cut edge, so it doesn’t fray.'),
             ('Press', 'Put the iron down, lift it, move it. Don’t slide it.'), ('Understitch', 'Sew the seam allowance to the inside yoke, close to the seam, so the inside doesn’t roll out.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot, a zipper foot and an invisible zip foot.', 'Fabric scissors, paper scissors, and small sharp scissors for the notches.',
             'Pins, a tape measure, a long ruler, and tailor’s chalk or a washable marker.', 'An iron, an ironing board and a pressing cloth: a cotton tea towel works. Wool needs it, or it gets shiny.',
             'A hand sewing needle and a seam ripper.', 'A printer and tape for the PDF.']),
  print=dict(h='Print and tape the PDF', lines=['Print page 1 at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print the rest the same way. From page 7 on are the pattern sheets: A has the yokes and the loop strip, B the front skirt, C the back skirt.',
             'For each sheet, lay its pages out like the map on page 4. Cut off the right and the bottom margin of each page on the thin frame line.',
             'Lay that cut edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape. Then cut the pieces out on the solid outer line.']),
  fit=dict(h='Check the fit first', lines=['Pin paper yoke 1 onto paper skirt 3, on their sewing lines, and hold it against you: the top is your waist. Check the length.',
           'Waist: {we} more than yours, so a belt sits comfortably. Hips: {he} more than yours, with the pleats closed.',
           'For a first skirt, cut yokes 1 and 2 in cheap cotton, sew their side seams, pin the centre back closed and try them on. They must sit at the waist without pulling.',
           'Longer or shorter: cut paper pieces 3 and 4 across, halfway down, and add or take away the same amount on both.'],
           tip='Too tight or too loose? Let out or take in the side seams of the yokes and the skirt by the same amount.'),
  fold=dict(h='Fold the fabric', lines=['Wash, dry and iron the fabric first: it shrinks the first time. Wool: steam it with the iron instead.',
            'Fold it in two lengthways, selvedge on selvedge, right side inside. The fold is now along one side, the two selvedges along the other.',
            'Pieces 1 and 3 go with their FOLD edge exactly on the fold. Don’t cut along it: opened out, each is one whole piece.',
            'Every other piece is cut once through both layers. That gives two pieces, a left and a right.']),
  cut140=dict(h='Fabric 140 cm wide: where each piece goes', lines=['Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there. “Top” is the edge marked waist on the yokes, and the top edge on the skirts.',
              'Piece 1 is cut twice and piece 2 twice: each place is drawn. Pin everything, check the grain arrows, then cut.'],
              tip='Grain arrow: measure from both of its ends to the fold. The two must be the same.'),
  cut150=dict(h='Fabric 150 cm wide: where each piece goes', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
              'Every piece points the same way, so this works for any fabric, prints with a top and a bottom too.']),
  inter=dict(h='The interfacing', lines=['Fold the interfacing in two like the fabric, glue side inside: the glue side feels rough or shiny.',
             'Piece 1 once on the fold, piece 2 once through both layers. They take {L}: buy {B}.', 'Only the outside yokes get interfacing: one 1 and two 2s.']),
  mark=dict(h='Cut out and mark', lines=['Cut on the solid line, through both layers, with long smooth cuts.', 'Snip every notch 3 mm into the edge. Not deeper.',
            'Pieces 3 and 4 have three lines for each pleat: a pleat fold line, the middle line, and another pleat fold line. Snip each one at the top and at the hem.',
            'Lay the piece right side up and join each pair of snips with chalk and a long ruler.', 'Leave the paper pinned to each piece until you sew it, so you know which is which.']),
  sew1=dict(h='Before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge unless a step says otherwise: follow the 1.5 line on the needle plate.',
            'At the start and the end of every seam, sew 3 stitches back and forward again, so it doesn’t open.',
            'Interfacing: lay it glue side down on the wrong side of one 1 and two 2s, the outside yokes. Cover with the pressing cloth and press 10 seconds in each place, without sliding.',
            'Zigzag the side seams, the centre back and the hem of 3 and the two 4s. The yokes don’t need it: their edges end up inside.'],
            tip='Press every seam after you sew it, before the next step. It makes the biggest difference.'),
  sew2=dict(h='Fold the pleats', lines=['Work on the right side of 3. Fold the fabric on the first pleat fold line, and bring that fold over to the middle line next to it. Pin at the top.',
            'Do the same with the other pleat fold line, from the other side: the two folds meet on the middle line. The extra fabric is folded behind.',
            'Pin the pleat 20 cm down. Sew across the top, 1 cm from the edge, to hold it. Do the other pleat, then the two on each 4.',
            'Press the pleats 20 cm down from the top, under the pressing cloth. Below that they open by themselves.']),
  sew3=dict(h='The side seams', lines=['Lay 3 on a 4, right sides together, the side edges level and the hip notches matching. Pin every 10 cm.',
            'Sew from the top down to the hem. Do the same on the other side with the other 4.', 'Press the seams open: one allowance to each side.', 'The centre back, between the two 4s, stays open for now.']),
  sew4=dict(h='The yoke', lines=['Sew the outside 1 to the two outside 2s at the side seams, right sides together. Press open. It is now one curved band, open at the centre back.',
            'Pin it to the skirt, right sides together, the bottom edge of the yoke on the top edge of the skirt: side seams on side seams, each pleat middle on its notch on the yoke.',
            'Both edges are curved: pin every 5 cm and ease the skirt in. Sew.', 'Press the seam up, towards the yoke.']),
  sew5=dict(h='The invisible zip', lines=['Open the zip. Iron its teeth flat from the back with a cool iron, so they uncurl.',
            'Lay one side of the zip face down on the right side of one 4, the teeth 2 cm from the edge, the top stop 1.5 cm below the waist. Pin down to the zip notch.',
            'With the invisible zip foot, sew in the groove right next to the teeth, from the top down to the notch.',
            'Close the zip, mark where the yoke seam meets the other side, open it, and sew the other side the same way. Closed, the yoke seams must meet.'],
            tip='Sew slowly. If the foot climbs onto the teeth, stop, lift it, and start again from there.'),
  sew6=dict(h='Close the centre back', lines=['Close the zip and pull its loose end away from the seam.', 'Change to the zipper foot. Pin the two 4s right sides together below the zip.',
            'Sew from 1 cm above the end of the zip stitching, just to the outside of it, down to the hem, 2 cm from the edge.', 'Press the seam open. From the outside you should see no zip.']),
  sew7=dict(h='The belt loops', lines=['Fold each strip 5 in half lengthways, wrong sides together, and press. Open it.',
            'Fold both long edges in to the middle line and press. Fold in half again: it is 1 cm wide now, with no cut edges outside.',
            'Sew close to both long edges. Cut each strip into 3 loops of {loop}: 6 loops.',
            'Pin a loop at each loop notch on the waist and at each side seam, nice side up, hanging down over the yoke, its end level with the top edge. Sew it on, 1 cm from the edge.']),
  sew8=dict(h='The inside yoke', lines=['Sew the inside 1 to the two inside 2s at the side seams, like the outside yoke. Press open.', 'Press 1.5 cm to the wrong side along its bottom edge.',
            'Lay it on the skirt, right sides together, its top edge on the waist, its ends on the zip. The loops are in between. Sew round the waist and down each end, next to the zip.',
            'Trim the waist seam to 7 mm and cut off the corners. Snip into the curve every 2 cm, without cutting the stitches.']),
  sew9=dict(h='Finish the waist', lines=['Turn the inside yoke in and push out the corners at the zip. Press the waist with the seam exactly on the edge.',
            'Understitch: open the inside yoke out again and sew the seam allowance to it, 3 mm from the seam, as far round as you can. Fold it back in and press.',
            'Pin the folded bottom edge of the inside yoke just over the yoke seam. Sew it by hand with small stitches that don’t show outside.',
            'Each loop now hangs down from the waist. Turn its free end under 1 cm and sew it 6 cm below the top, with a short line of stitches back and forth.']),
  sew10=dict(h='The hem', lines=['Try the skirt on with the shoes you will wear, and check the length in a mirror.',
             'Turn the hem up 3 cm to the wrong side and press. If it ripples, sew a row of long stitches 1 cm from the edge and pull the thread a little.',
             'Pin and sew the hem by hand with small stitches, or by machine 2.5 cm from the fold.', 'Press the whole skirt under the pressing cloth, the pleats again all the way down. Done!'],
             tip='Wool: let the skirt hang for a day before you sew the hem.')),
 'it': dict(title='Gonna lunga a pieghe con carré nella mia taglia', desc='Il mio cartamodello per una gonna lunga svasata con carré curvo, pieghe piatte rovesciate e passanti per la cintura, ricavato da un video Pinterest di PapaHany: il PDF, la stoffa, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Gonna a pieghe con carré', lead='Una gonna lunga svasata con carré curvo, pieghe rovesciate, zip invisibile e passanti. Il mio cartamodello nella mia taglia, ogni passo spiegato per una prima gonna.',
             how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.', level='Nuovo: pieghe e zip invisibile. Con calma si fa.', who='PapaHany su Pinterest'),
  fabric=dict(h='La stoffa', lead='Una stoffa sola per tutta la gonna, anche per i carré interni. Niente fodera.',
              rows=[('Va bene', 'Un tessuto non elastico di peso medio, che tiene la piega quando lo stiri: lana o misto lana da abiti, gabardine, twill di cotone, lino o lino e viscosa. La gonna del video è in lana grigia da abiti.'),
                    ('Peso', 'Medio: da circa 180 a 280 g al metro quadro. Tienilo sollevato: deve cadere dritto, non stare rigido.'),
                    ('Evita', 'Le maglie elastiche come il jersey, le stoffe sottili e scivolose come raso o chiffon, e quelle molto rigide come jeans o tela: le pieghe non stanno piatte.'),
                    ('Prova', 'Piega un angolo e stiralo. Se dopo un minuto la piega è ancora netta, lo saranno anche le pieghe della gonna.')],
              extra=[('Teletta', 'Teletta adesiva tessuta leggera, alta 90 cm: {i}. Solo per i carré esterni.'), ('Zip', 'Una zip invisibile da 25 cm o più, del colore della stoffa, e il piedino per zip invisibile della tua macchina.'),
                     ('Filo', 'Un rocchetto di filo di poliestere del colore della stoffa.'), ('Cintura', 'Una cintura alta fino a 4 cm, se la vuoi.')],
              tip='Ogni quantità è la disposizione più corta sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi. Tutti i pezzi vanno nello stesso verso, quindi va bene anche per una stampa con un sopra e un sotto.'),
  credit=dict(h='Da dove viene', lines=['La gonna è la prima del video Pinterest “Simple fashion design tutorial” di PapaHany: {pin}.',
              'Il video mostra come disegnarla: la base gonna, le pinces spostate in un carré curvo, e la gonna sotto aperta per due pieghe da 6 + 6 cm.',
              'Questa guida e il mio PDF sono miei. Ho disegnato il cartamodello nella mia taglia da quello che si vede nel video. Anche i disegni e le parole sono miei.'],
              tip='Nessuno ha ancora cucito questo cartamodello. Cuci prima i carré in cotone economico e provali (pagina 10).', link='il pin su Pinterest'),
  pdf=dict(h='Il PDF', lead='In grandezza reale su fogli A4, solo nero, con 1,5 cm di margine di cucitura e 3 cm di orlo già compresi (2 cm al centro dietro, per la zip). Le pagine da 1 a 6 sono le istruzioni, le altre il cartamodello. Tocca il nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], name='Gonna a pieghe con carré', pieces='da 1 a 5'),
  look=dict(h='Cosa stai cucendo', lines=['Una gonna lunga che sta in vita e scende fino a metà polpaccio o più giù: {skirt} dalla vita all’orlo.',
            'In alto, un carré curvo, i pezzi 1 e 2, segue la vita e i fianchi. Fa il lavoro delle pinces.',
            'Sotto, la gonna, i pezzi 3 e 4, ha un pannello piatto al centro e una piega rovesciata per lato, davanti e dietro. Le pieghe si aprono quando cammini: l’orlo misura {hem} di giro.',
            'Una zip invisibile chiude il centro dietro. Sei passanti, fatti con il pezzo 5, tengono la cintura.']),
  pieces=dict(h='I 5 pezzi', names=['Carré davanti', 'Carré dietro', 'Gonna davanti', 'Gonna dietro', 'Passanti'],
              cut=['2 sulla piega: esterno e interno', '4: 2 esterni, 2 interni', '1 sulla piega', '2', '1 sui due strati: 2 strisce'],
              tip='Misura ogni pezzo di carta quando è incollato: in larghezza nel punto più largo e lungo la freccia del drittofilo. Se è più di 3 mm diverso dalla tabella, le pagine non sono state stampate al 100%.'),
  words=dict(h='Parole che incontrerai', words=[('Dritto', 'Il lato bello della stoffa, quello che si vede fuori.'), ('Rovescio', 'L’altro lato, dentro la gonna.'),
             ('Dritto contro dritto', 'I due lati belli si guardano mentre cuci. La cucitura poi resta nascosta dentro.'), ('Cimosa', 'I due bordi lunghi finiti della stoffa. Non si sfilacciano.'),
             ('Piega', 'Dove la stoffa è piegata in due. Un pezzo con scritto FOLD va esattamente lì e lì non si taglia.'), ('Drittofilo', 'La freccia su ogni pezzo. Mettila parallela alla cimosa, o la gonna gira storta.'),
             ('Margine di cucitura', 'Gli 1,5 cm tra il bordo e la linea da cucire. È già nel cartamodello.'), ('Tacca', 'Un segnetto sul bordo. Fai un taglietto di 3 mm e fallo combaciare con la stessa tacca sul pezzo vicino.'),
             ('Carré', 'La fascia sagomata in alto sulla gonna, sotto la cintura.'), ('Piega rovesciata', 'Due pieghe che si toccano al centro, fuori. La stoffa in più è piegata dietro.'),
             ('Teletta', 'Una stoffa sottile con la colla da un lato. Stirata sopra, rende il carré più rigido.'), ('Zigzag', 'Un punto a zigzag sopra un bordo tagliato, perché non si sfilacci.'),
             ('Stirare', 'Appoggia il ferro, sollevalo, spostalo. Non farlo scivolare.'), ('Impuntura interna', 'Cuci il margine al carré interno, vicino alla cucitura, così l’interno non esce fuori.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il piedino normale, il piedino per zip e quello per zip invisibile.', 'Forbici da stoffa, forbici da carta, e forbicine appuntite per le tacche.',
             'Spilli, un metro da sarta, un righello lungo, e gesso da sarta o un pennarello lavabile.', 'Un ferro da stiro, l’asse e un panno da stiro: va bene uno strofinaccio di cotone. La lana ne ha bisogno, se no diventa lucida.',
             'Un ago da cucito a mano e uno scucitore.', 'Una stampante e del nastro adesivo per il PDF.']),
  print=dict(h='Stampa e incolla il PDF', lines=['Stampa la pagina 1 al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere esattamente 5 cm.',
             'Se lo è, stampa il resto nello stesso modo. Dalla pagina 7 ci sono i fogli del cartamodello: A ha i carré e la striscia dei passanti, B la gonna davanti, C la gonna dietro.',
             'Per ogni foglio, disponi le pagine come nella mappa a pagina 4. Taglia il margine destro e quello in basso di ogni pagina sulla sottile linea della cornice.',
             'Metti quel bordo tagliato sulla linea della cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla. Poi ritaglia i pezzi sulla linea esterna continua.']),
  fit=dict(h='Prima controlla la vestibilità', lines=['Appunta il carré di carta 1 sulla gonna di carta 3, sulle linee di cucitura, e tienilo contro di te: il bordo in alto è la tua vita. Controlla la lunghezza.',
           'Vita: {we} più della tua, così una cintura sta comoda. Fianchi: {he} più dei tuoi, con le pieghe chiuse.',
           'Per una prima gonna, taglia i carré 1 e 2 in cotone economico, cuci i fianchi, chiudi il centro dietro con gli spilli e provali. Devono stare in vita senza tirare.',
           'Più lunga o più corta: taglia i pezzi di carta 3 e 4 di traverso, a metà altezza, e aggiungi o togli la stessa misura su tutti e due.'],
           tip='Troppo stretta o troppo larga? Allarga o stringi i fianchi dei carré e della gonna della stessa misura.'),
  fold=dict(h='Piega la stoffa', lines=['Prima lava, asciuga e stira la stoffa: la prima volta si restringe. La lana invece la vaporizzi con il ferro.',
            'Piegala in due per il lungo, cimosa su cimosa, dritto dentro. Ora la piega è su un lato e le due cimose sull’altro.',
            'I pezzi 1 e 3 vanno con il bordo FOLD esattamente sulla piega. Non tagliare lì: aperto, ognuno è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta sui due strati. Così ottieni due pezzi, un sinistro e un destro.']),
  cut140=dict(h='Stoffa alta 140 cm: dove va ogni pezzo', lines=['Piegata, è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo. “Sopra” è il bordo con scritto waist (vita) sui carré, e il bordo in alto sulle gonne.',
              'Il pezzo 1 si taglia due volte e il pezzo 2 due volte: ogni posto è disegnato. Appunta tutto, controlla le frecce del drittofilo, poi taglia.'],
              tip='Drittofilo: misura da tutte e due le punte della freccia fino alla piega. Le due misure devono essere uguali.'),
  cut150=dict(h='Stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata, è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
              'Tutti i pezzi vanno nello stesso verso, quindi va bene per ogni stoffa, anche per le stampe con un sopra e un sotto.']),
  inter=dict(h='La teletta', lines=['Piega la teletta in due come la stoffa, lato colla dentro: il lato colla è ruvido o lucido.',
             'Il pezzo 1 una volta sulla piega, il pezzo 2 una volta sui due strati. Occupano {L}: compra {B}.', 'Solo i carré esterni hanno la teletta: un 1 e due 2.']),
  mark=dict(h='Taglia e segna', lines=['Taglia sulla linea continua, sui due strati, con tagli lunghi e regolari.', 'Fai un taglietto di 3 mm in ogni tacca. Non più profondo.',
            'I pezzi 3 e 4 hanno tre linee per ogni piega: una linea di piega, la linea centrale, e un’altra linea di piega. Fai un taglietto su ognuna in alto e all’orlo.',
            'Metti il pezzo con il dritto in su e unisci ogni coppia di taglietti con il gesso e un righello lungo.', 'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai quale è quale.']),
  sew1=dict(h='Prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo se il passo non dice altro: segui la linea 1,5 sulla placca dell’ago.',
            'All’inizio e alla fine di ogni cucitura, fai 3 punti indietro e poi di nuovo avanti, così non si apre.',
            'Teletta: appoggiala con la colla in giù sul rovescio di un 1 e di due 2, i carré esterni. Copri con il panno da stiro e premi 10 secondi in ogni punto, senza far scivolare il ferro.',
            'Fai lo zigzag sui fianchi, sul centro dietro e sull’orlo del 3 e dei due 4. I carré non ne hanno bisogno: i loro bordi finiscono dentro.'],
            tip='Stira ogni cucitura appena cucita, prima del passo dopo. È quello che fa più differenza.'),
  sew2=dict(h='Fai le pieghe', lines=['Lavora sul dritto del 3. Piega la stoffa sulla prima linea di piega e porta la piega sopra la linea centrale vicina. Appunta in alto.',
            'Fai lo stesso con l’altra linea di piega, dall’altro lato: le due pieghe si toccano sulla linea centrale. La stoffa in più resta piegata dietro.',
            'Appunta la piega per 20 cm in giù. Cuci di traverso in alto, a 1 cm dal bordo, per tenerla. Fai l’altra piega, poi le due su ogni 4.',
            'Stira le pieghe per 20 cm dall’alto, sotto il panno da stiro. Più giù si aprono da sole.']),
  sew3=dict(h='I fianchi', lines=['Metti il 3 su un 4, dritto contro dritto, i bordi dei fianchi pari e le tacche dei fianchi una sull’altra. Appunta ogni 10 cm.',
            'Cuci dall’alto fino all’orlo. Fai lo stesso dall’altro lato con l’altro 4.', 'Stira le cuciture aperte: un margine per parte.', 'Il centro dietro, tra i due 4, per ora resta aperto.']),
  sew4=dict(h='Il carré', lines=['Cuci l’1 esterno ai due 2 esterni ai fianchi, dritto contro dritto. Stira aperto. Ora è una fascia curva unica, aperta al centro dietro.',
            'Appuntala sulla gonna, dritto contro dritto, il bordo basso del carré sul bordo alto della gonna: fianchi sui fianchi, il centro di ogni piega sulla sua tacca del carré.',
            'Tutti e due i bordi sono curvi: appunta ogni 5 cm e accompagna la gonna. Cuci.', 'Stira la cucitura verso l’alto, verso il carré.']),
  sew5=dict(h='La zip invisibile', lines=['Apri la zip. Stira i dentini piatti dal rovescio con il ferro tiepido, così si distendono.',
            'Appoggia un lato della zip a faccia in giù sul dritto di un 4, i dentini a 2 cm dal bordo, il fermo in alto 1,5 cm sotto la vita. Appunta fino alla tacca della zip.',
            'Con il piedino per zip invisibile, cuci nel solco proprio accanto ai dentini, dall’alto fino alla tacca.',
            'Chiudi la zip, segna dove arriva la cucitura del carré sull’altro lato, riaprila e cuci l’altro lato nello stesso modo. Chiusa, le cuciture del carré devono combaciare.'],
            tip='Cuci piano. Se il piedino sale sui dentini, fermati, sollevalo e riparti da lì.'),
  sew6=dict(h='Chiudi il centro dietro', lines=['Chiudi la zip e tira la sua coda lontano dalla cucitura.', 'Metti il piedino per zip. Appunta i due 4 dritto contro dritto sotto la zip.',
            'Cuci da 1 cm sopra la fine della cucitura della zip, appena all’esterno di essa, fino all’orlo, a 2 cm dal bordo.', 'Stira la cucitura aperta. Da fuori la zip non si deve vedere.']),
  sew7=dict(h='I passanti', lines=['Piega ogni striscia 5 a metà per il lungo, rovescio contro rovescio, e stira. Riaprila.',
            'Piega i due bordi lunghi fino alla linea centrale e stira. Piega di nuovo a metà: ora è larga 1 cm, senza bordi tagliati fuori.',
            'Cuci vicino ai due bordi lunghi. Taglia ogni striscia in 3 passanti da {loop}: 6 passanti.',
            'Appunta un passante su ogni tacca dei passanti in vita e su ogni fianco, con il lato bello in su, appeso in giù sopra il carré, la sua estremità pari al bordo alto. Cucilo a 1 cm dal bordo.']),
  sew8=dict(h='Il carré interno', lines=['Cuci l’1 interno ai due 2 interni ai fianchi, come il carré esterno. Stira aperto.', 'Stira 1,5 cm verso il rovescio lungo il suo bordo basso.',
            'Appoggialo sulla gonna, dritto contro dritto, il bordo alto sulla vita, le estremità sulla zip. I passanti restano in mezzo. Cuci tutto il giro della vita e giù per ogni estremità, accanto alla zip.',
            'Rifila la cucitura della vita a 7 mm e taglia gli angoli. Fai dei taglietti nella curva ogni 2 cm, senza tagliare i punti.']),
  sew9=dict(h='Finisci la vita', lines=['Gira il carré interno dentro e spingi fuori gli angoli alla zip. Stira la vita con la cucitura esattamente sul bordo.',
            'Impuntura interna: riapri il carré interno e cuci il margine su di esso, a 3 mm dalla cucitura, più in giro che puoi. Ripiegalo dentro e stira.',
            'Appunta il bordo basso piegato del carré interno appena sopra la cucitura del carré. Cucilo a mano con punti piccoli che fuori non si vedono.',
            'Ogni passante ora pende in giù dalla vita. Ripiega la sua estremità libera di 1 cm e cucila 6 cm sotto il bordo alto, con una breve fila di punti avanti e indietro.']),
  sew10=dict(h='L’orlo', lines=['Prova la gonna con le scarpe che porterai e controlla la lunghezza allo specchio.',
             'Ripiega l’orlo di 3 cm verso il rovescio e stira. Se fa le onde, cuci una fila di punti lunghi a 1 cm dal bordo e tira un po’ il filo.',
             'Appunta e cuci l’orlo a mano con punti piccoli, o a macchina a 2,5 cm dalla piega.', 'Stira tutta la gonna sotto il panno da stiro, e ancora le pieghe fino in fondo. Fatto!'],
             tip='Lana: lascia la gonna appesa un giorno prima di cucire l’orlo.')),
 'de': dict(title='Langer Faltenrock mit Passe in meiner Größe', desc='Mein eigener Schnitt für einen langen ausgestellten Rock mit runder Passe, Kellerfalten und Gürtelschlaufen, nach einem Pinterest-Video von PapaHany: das PDF, der Stoff, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Faltenrock mit Passe', lead='Ein langer ausgestellter Rock mit runder Passe, Kellerfalten, nahtverdecktem Reißverschluss und Gürtelschlaufen. Mein Schnitt in meiner Größe, jeder Schritt erklärt für den ersten Rock.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.', level='Neu: Falten und ein nahtverdeckter Reißverschluss. Langsam klappt es.', who='PapaHany auf Pinterest'),
  fabric=dict(h='Der Stoff', lead='Ein Stoff für den ganzen Rock, auch für die inneren Passen. Kein Futter.',
              rows=[('Gut', 'Ein mittelschwerer, nicht dehnbarer Webstoff, der eine Bügelfalte hält: Wolle oder Wollmischung für Anzüge, Gabardine, Baumwolltwill, Leinen oder Leinen mit Viskose. Der Rock im Video ist aus grauem Anzugstoff.'),
                    ('Gewicht', 'Mittel: etwa 180 bis 280 g pro Quadratmeter. Halt ihn hoch: Er soll gerade fallen, nicht steif abstehen.'),
                    ('Lieber nicht', 'Dehnbare Strickstoffe wie Jersey, dünne rutschige Stoffe wie Satin oder Chiffon, und sehr steife wie Jeans oder Canvas: Dann liegen die Falten nicht flach.'),
                    ('Test', 'Falte eine Ecke und bügle sie. Ist die Kante nach einer Minute noch scharf, werden es die Falten auch.')],
              extra=[('Einlage', 'Leichte gewebte Bügeleinlage, 90 cm breit: {i}. Nur für die äußeren Passen.'), ('Reißverschluss', 'Ein nahtverdeckter Reißverschluss, 25 cm oder länger, in der Farbe des Stoffs, und ein Nahtverdeckt-Fuß für deine Maschine.'),
                     ('Garn', 'Eine Rolle Polyestergarn in der Farbe des Stoffs.'), ('Gürtel', 'Ein Gürtel bis 4 cm breit, wenn du einen willst.')],
              tip='Jede Menge ist die kürzeste Anordnung auf dem doppelt gelegten Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Alle Teile zeigen darin in dieselbe Richtung, also passt sie auch für Drucke mit oben und unten.'),
  credit=dict(h='Woher er kommt', lines=['Der Rock ist der erste im Pinterest-Video „Simple fashion design tutorial“ von PapaHany: {pin}.',
              'Das Video zeigt, wie man ihn zeichnet: ein Rock-Grundschnitt, die Abnäher in eine runde Passe verlegt, und der Rock darunter für zwei Falten von 6 + 6 cm aufgeschnitten.',
              'Diese Anleitung und mein PDF sind meine eigenen. Ich habe den Schnitt in meiner Größe nach dem gezeichnet, was das Video zeigt. Auch die Zeichnungen und die Worte sind meine.'],
              tip='Noch niemand hat diesen Schnitt genäht. Näh zuerst die Passen aus billiger Baumwolle und probier sie an (Seite 10).', link='der Pin auf Pinterest'),
  pdf=dict(h='Das PDF', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe und 3 cm Saum (2 cm in der hinteren Mitte, für den Reißverschluss). Die Seiten 1 bis 6 sind die Anleitung, der Rest der Schnitt. Tipp auf den Namen, um es zu laden.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], name='Faltenrock mit Passe', pieces='1 bis 5'),
  look=dict(h='Was du nähst', lines=['Ein langer Rock, der in der Taille sitzt und bis unter die Wade fällt: {skirt} von der Taille bis zum Saum.',
            'Oben passt sich eine runde Passe, die Teile 1 und 2, an Taille und Hüfte an. Sie ersetzt die Abnäher.',
            'Darunter hat der Rock, die Teile 3 und 4, eine glatte Bahn in der Mitte und daneben je eine Kellerfalte, vorn und hinten. Beim Gehen öffnen sich die Falten: Der Saum ist {hem} weit.',
            'Ein nahtverdeckter Reißverschluss schließt die hintere Mitte. Sechs Schlaufen aus Teil 5 halten einen Gürtel.']),
  pieces=dict(h='Die 5 Teile', names=['Passe vorn', 'Passe hinten', 'Rock vorn', 'Rock hinten', 'Gürtelschlaufen'],
              cut=['2 im Bruch: außen und innen', '4: 2 außen, 2 innen', '1 im Bruch', '2', '1 durch beide Lagen: 2 Streifen'],
              tip='Miss jedes Papierteil, wenn es geklebt ist: quer an der breitesten Stelle und entlang des Fadenlauf-Pfeils. Weicht es mehr als 3 mm von der Tabelle ab, wurden die Seiten nicht in 100 % gedruckt.'),
  words=dict(h='Wörter, die vorkommen', words=[('Rechte Seite', 'Die schöne Seite des Stoffs, die außen zu sehen ist.'), ('Linke Seite', 'Die andere Seite, innen im Rock.'),
             ('Rechts auf rechts', 'Die beiden schönen Seiten liegen beim Nähen aufeinander. Die Naht ist danach innen versteckt.'), ('Webkante', 'Die beiden langen festen Kanten des Stoffs. Sie fransen nicht.'),
             ('Bruch', 'Wo der Stoff doppelt gelegt ist. Ein Teil mit FOLD kommt genau darauf und wird dort nie geschnitten.'), ('Fadenlauf', 'Der Pfeil auf jedem Teil. Leg ihn parallel zur Webkante, sonst verdreht sich der Rock.'),
             ('Nahtzugabe', 'Die 1,5 cm zwischen Kante und Nählinie. Sie ist im Schnitt schon drin.'), ('Knipser', 'Ein kleines Zeichen an der Kante. Schneide 3 mm ein und leg es auf denselben Knipser am nächsten Teil.'),
             ('Passe', 'Das geformte Band oben am Rock, unter dem Gürtel.'), ('Kellerfalte', 'Zwei Falten, die sich außen in der Mitte treffen. Der zusätzliche Stoff liegt dahinter.'),
             ('Einlage', 'Ein dünner Stoff mit Kleber auf einer Seite. Aufgebügelt macht er die Passe fest.'), ('Zickzack', 'Ein Zickzackstich über eine Schnittkante, damit sie nicht franst.'),
             ('Bügeln', 'Eisen aufsetzen, anheben, weitersetzen. Nicht schieben.'), ('Unterstoppen', 'Die Nahtzugabe nah an der Naht auf die innere Passe nähen, damit das Innere nicht nach außen rollt.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit Normalfuß, Reißverschlussfuß und Nahtverdeckt-Fuß.', 'Stoffschere, Papierschere, und eine kleine spitze Schere für die Knipser.',
             'Stecknadeln, ein Maßband, ein langes Lineal, und Schneiderkreide oder ein auswaschbarer Stift.', 'Ein Bügeleisen, ein Bügelbrett und ein Bügeltuch: Ein Baumwoll-Geschirrtuch geht. Wolle braucht es, sonst glänzt sie.',
             'Eine Handnähnadel und ein Nahttrenner.', 'Ein Drucker und Klebeband für das PDF.']),
  print=dict(h='PDF drucken und kleben', lines=['Druck Seite 1 in 100 % oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: Es muss genau 5 cm groß sein.',
             'Wenn ja, druck den Rest genauso. Ab Seite 7 kommen die Schnittbögen: A hat die Passen und den Schlaufenstreifen, B den Rock vorn, C den Rock hinten.',
             'Leg für jeden Bogen die Seiten wie in der Karte auf Seite 4. Schneide bei jeder Seite den rechten und den unteren Rand an der dünnen Rahmenlinie ab.',
             'Leg diese Kante auf die Rahmenlinie der nächsten Seite, so dass die zwei Hälften jeder nummerierten Raute zusammenpassen, und kleb. Dann schneide die Teile an der durchgezogenen Außenlinie aus.']),
  fit=dict(h='Erst die Passform prüfen', lines=['Steck Papier-Passe 1 auf Papier-Rock 3, auf den Nählinien, und halt sie an dich: Oben ist deine Taille. Prüf die Länge.',
           'Taille: {we} mehr als deine, damit ein Gürtel bequem sitzt. Hüfte: {he} mehr als deine, mit geschlossenen Falten.',
           'Beim ersten Rock: Schneide die Passen 1 und 2 aus billiger Baumwolle zu, näh die Seitennähte, steck die hintere Mitte zu und probier sie an. Sie müssen in der Taille sitzen, ohne zu ziehen.',
           'Länger oder kürzer: Schneide die Papierteile 3 und 4 auf halber Höhe quer durch und gib bei beiden gleich viel dazu oder nimm weg.'],
           tip='Zu eng oder zu weit? Gib an den Seitennähten von Passe und Rock gleich viel zu oder nimm gleich viel weg.'),
  fold=dict(h='Den Stoff falten', lines=['Stoff zuerst waschen, trocknen und bügeln: Beim ersten Mal läuft er ein. Wolle stattdessen mit dem Bügeleisen dämpfen.',
            'Leg ihn der Länge nach doppelt, Webkante auf Webkante, rechte Seite innen. Der Bruch ist jetzt auf der einen Seite, die zwei Webkanten auf der anderen.',
            'Die Teile 1 und 3 kommen mit ihrer FOLD-Kante genau an den Bruch. Dort nicht schneiden: Aufgeklappt ist jedes ein ganzes Teil.',
            'Jedes andere Teil wird einmal durch beide Lagen geschnitten. So bekommst du zwei Teile, ein linkes und ein rechtes.']),
  cut140=dict(h='Stoff 140 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin. „Oben“ ist bei den Passen die Kante mit waist (Taille), beim Rock die obere Kante.',
              'Teil 1 wird zweimal und Teil 2 zweimal geschnitten: Jeder Platz ist gezeichnet. Alles feststecken, die Fadenlauf-Pfeile prüfen, dann schneiden.'],
              tip='Fadenlauf: Miss von beiden Enden des Pfeils bis zum Bruch. Beide Maße müssen gleich sein.'),
  cut150=dict(h='Stoff 150 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
              'Alle Teile zeigen in dieselbe Richtung, also passt es für jeden Stoff, auch für Drucke mit oben und unten.']),
  inter=dict(h='Die Einlage', lines=['Leg die Einlage doppelt wie den Stoff, Klebeseite innen: Die Klebeseite fühlt sich rau an oder glänzt.',
             'Teil 1 einmal im Bruch, Teil 2 einmal durch beide Lagen. Sie brauchen {L}: kauf {B}.', 'Nur die äußeren Passen bekommen Einlage: eine 1 und zwei 2.']),
  mark=dict(h='Zuschneiden und markieren', lines=['Schneide an der durchgezogenen Linie durch beide Lagen, mit langen ruhigen Schnitten.', 'Schneide jeden Knipser 3 mm ein. Nicht tiefer.',
            'Die Teile 3 und 4 haben für jede Falte drei Linien: eine Faltlinie, die Mittellinie und noch eine Faltlinie. Knips jede oben und am Saum ein.',
            'Leg das Teil mit der rechten Seite nach oben und verbinde jedes Knipser-Paar mit Kreide und einem langen Lineal.', 'Lass das Papier an jedem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist.']),
  sew1=dict(h='Bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, wenn der Schritt nichts anderes sagt: Folg der Linie 1,5 auf der Stichplatte.',
            'Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor, damit sie nicht aufgeht.',
            'Einlage: Leg sie mit dem Kleber nach unten auf die linke Seite einer 1 und zweier 2, der äußeren Passen. Bügeltuch drauf und an jeder Stelle 10 Sekunden drücken, nicht schieben.',
            'Versäubere die Seitennähte, die hintere Mitte und den Saum von 3 und den zwei 4 mit Zickzack. Die Passen brauchen es nicht: Ihre Kanten liegen am Ende innen.'],
            tip='Bügle jede Naht gleich nach dem Nähen, vor dem nächsten Schritt. Das macht den größten Unterschied.'),
  sew2=dict(h='Die Falten legen', lines=['Arbeite auf der rechten Seite von 3. Falte den Stoff an der ersten Faltlinie und leg diese Kante auf die Mittellinie daneben. Oben feststecken.',
            'Dasselbe mit der anderen Faltlinie, von der anderen Seite: Die zwei Kanten treffen sich auf der Mittellinie. Der zusätzliche Stoff liegt dahinter.',
            'Steck die Falte 20 cm nach unten fest. Näh sie oben quer, 1 cm von der Kante, fest. Dann die andere Falte, dann die zwei auf jeder 4.',
            'Bügle die Falten 20 cm von oben unter dem Bügeltuch. Darunter öffnen sie sich von selbst.']),
  sew3=dict(h='Die Seitennähte', lines=['Leg die 3 auf eine 4, rechts auf rechts, die Seitenkanten bündig und die Hüft-Knipser aufeinander. Alle 10 cm stecken.',
            'Näh von oben bis zum Saum. Auf der anderen Seite genauso mit der anderen 4.', 'Bügle die Nähte auseinander: eine Zugabe zu jeder Seite.', 'Die hintere Mitte zwischen den zwei 4 bleibt vorerst offen.']),
  sew4=dict(h='Die Passe', lines=['Näh die äußere 1 an den Seiten an die zwei äußeren 2, rechts auf rechts. Auseinanderbügeln. Jetzt ist es ein rundes Band, hinten in der Mitte offen.',
            'Steck es an den Rock, rechts auf rechts, die untere Kante der Passe auf die obere Kante des Rocks: Seitennaht auf Seitennaht, jede Faltenmitte auf ihren Knipser an der Passe.',
            'Beide Kanten sind rund: Alle 5 cm stecken und den Rock einhalten. Nähen.', 'Bügle die Naht nach oben, zur Passe.']),
  sew5=dict(h='Der nahtverdeckte Reißverschluss', lines=['Öffne den Reißverschluss. Bügle die Zähnchen von hinten mit lauwarmem Eisen flach, damit sie sich aufrollen.',
            'Leg eine Seite mit der Vorderseite nach unten auf die rechte Seite einer 4, die Zähnchen 2 cm von der Kante, den oberen Stopper 1,5 cm unter der Taille. Bis zum Reißverschluss-Knipser stecken.',
            'Mit dem Nahtverdeckt-Fuß direkt in der Rille neben den Zähnchen nähen, von oben bis zum Knipser.',
            'Schließ ihn, markier, wo die Passennaht auf der anderen Seite ankommt, öffne ihn und näh die andere Seite genauso. Geschlossen müssen sich die Passennähte treffen.'],
            tip='Langsam nähen. Klettert der Fuß auf die Zähnchen, halt an, heb ihn an und fang dort neu an.'),
  sew6=dict(h='Die hintere Mitte schließen', lines=['Schließ den Reißverschluss und zieh sein loses Ende von der Naht weg.', 'Wechsel zum Reißverschlussfuß. Steck die zwei 4 unter dem Reißverschluss rechts auf rechts.',
            'Näh von 1 cm über dem Ende der Reißverschlussnaht, knapp außen daneben, bis zum Saum, 2 cm von der Kante.', 'Bügle die Naht auseinander. Von außen soll man keinen Reißverschluss sehen.']),
  sew7=dict(h='Die Gürtelschlaufen', lines=['Falte jeden Streifen 5 der Länge nach halb, links auf links, und bügle. Wieder öffnen.',
            'Falte beide langen Kanten zur Mittellinie und bügle. Nochmal halb falten: Jetzt ist er 1 cm breit, ohne offene Kanten außen.',
            'Näh knapp an beiden langen Kanten. Schneide jeden Streifen in 3 Schlaufen zu {loop}: 6 Schlaufen.',
            'Steck eine Schlaufe an jeden Schlaufen-Knipser an der Taille und an jede Seitennaht, schöne Seite oben, nach unten über die Passe hängend, ihr Ende bündig mit der oberen Kante. 1 cm von der Kante annähen.']),
  sew8=dict(h='Die innere Passe', lines=['Näh die innere 1 an den Seiten an die zwei inneren 2, wie die äußere Passe. Auseinanderbügeln.', 'Bügle an ihrer unteren Kante 1,5 cm zur linken Seite um.',
            'Leg sie auf den Rock, rechts auf rechts, die obere Kante auf die Taille, die Enden auf den Reißverschluss. Die Schlaufen liegen dazwischen. Näh rund um die Taille und an jedem Ende neben dem Reißverschluss hinunter.',
            'Schneide die Taillennaht auf 7 mm zurück und die Ecken ab. Knips alle 2 cm in die Rundung, ohne die Stiche zu schneiden.']),
  sew9=dict(h='Die Taille fertig machen', lines=['Wende die innere Passe nach innen und drück die Ecken am Reißverschluss heraus. Bügle die Taille, die Naht genau an der Kante.',
            'Unterstoppen: Klapp die innere Passe wieder auf und näh die Nahtzugabe 3 mm neben der Naht darauf fest, so weit rundherum wie möglich. Zurückklappen und bügeln.',
            'Steck die umgebügelte untere Kante der inneren Passe knapp über die Passennaht. Mit kleinen Stichen von Hand annähen, die außen nicht zu sehen sind.',
            'Jede Schlaufe hängt jetzt von der Taille nach unten. Schlag ihr freies Ende 1 cm um und näh es 6 cm unter der oberen Kante fest, mit einer kurzen Stichreihe vor und zurück.']),
  sew10=dict(h='Der Saum', lines=['Probier den Rock mit den Schuhen an, die du tragen wirst, und prüf die Länge im Spiegel.',
             'Schlag den Saum 3 cm zur linken Seite um und bügle. Wellt er sich, näh 1 cm von der Kante eine Reihe langer Stiche und zieh den Faden etwas an.',
             'Steck den Saum und näh ihn von Hand mit kleinen Stichen, oder mit der Maschine 2,5 cm vom Bruch.', 'Bügle den ganzen Rock unter dem Bügeltuch, die Falten nochmal bis ganz unten. Fertig!'],
             tip='Wolle: Lass den Rock einen Tag hängen, bevor du den Saum nähst.'))}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t['lines']])

def cover(t):
    real = G.embed('pinterest', PIN_ID, t['h'])
    return G.cover(t, skirt_svg(t['h'], 'cov', True), real, a_(PIN, t['who']), NUM['level'], t['level'])

def where(sid, key, t, **k):
    w = dict(W, buy=W['buy'].format(x=mm(B[key])), half=(W['half'][0].format(w=fmt(D['layouts'][key]['width'], 0)), W['half'][1]))
    pic = G.lay_svg(D['layouts'][key], t['h'], w)
    return G.where_slide(sid, dict(fill(t, **k), _lt=D['layouts'][key], _strip=('5',)), pic)

def slides():
    t = X; p = t['pdf']; f = t['fabric']; ps = t['pieces']; sz = NUM['size']
    buy = {'fabric': (B['oneway140'], B['oneway150'])}
    fab = G.fabric_slide('fabric', f, f['rows'], buy, [(a, b.format(i=mm(B['interfacing90']))) for a, b in f['extra']])
    pdf = table('pdf', p, p['cols'], [[f'<a href="{up}{PDF}" download>{p["name"]}</a>', str(NUM['pages']), p['pieces'], f'{mm(B["oneway140"])} / {mm(B["oneway150"])}']])
    prow = [(str(i + 1), n, c, sz[str(i + 1)]) for i, (n, c) in enumerate(zip(ps['names'], ps['cut']))]
    return [cover(t['cover']), fab, slide('credit', fill(t['credit'], pin=a_(PIN, t['credit']['link']))), pdf,
            slide('look', fill(t['look'], skirt=cm(NUM['skirt']), hem=cm(NUM['hem_open'])), skirt_svg(t['look']['h'])),
            G.pieces_slide('pieces', ps, prow, pieces_svg(ps['h'])),
            G.words_slide('words', t['words']), slide('tools', t['tools']), slide('print', t['print']),
            slide('fit', fill(t['fit'], we=cm(NUM['waist_ease']), he=cm(NUM['hip_ease']))),
            slide('fold', t['fold'], C.fold_svg()),
            where('cut140', LAY[0], t['cut140'], L=LEN_(LAY[0]), B=mm(B[LAY[0]])),
            where('cut150', LAY[1], t['cut150'], L=LEN_(LAY[1]), B=mm(B[LAY[1]])),
            where('inter', 'interfacing90', t['inter'], L=LEN_('interfacing90'), B=mm(B['interfacing90'])),
            slide('mark', t['mark'], mark_svg(t['mark']['h'])),
            slide('sew1', t['sew1']), slide('sew2', t['sew2'], pleat_svg(t['sew2']['h'])), slide('sew3', t['sew3']),
            slide('sew4', t['sew4'], skirt_svg(t['sew4']['h'])), slide('sew5', t['sew5']), slide('sew6', t['sew6']),
            slide('sew7', fill(t['sew7'], loop=cm(NUM['loop'][1])), loop_svg(t['sew7']['h'])), slide('sew8', t['sew8']), slide('sew9', t['sew9']), slide('sew10', t['sew10'])]

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.lays svg.lay{max-height:calc(100dvh - 470px)}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · level 2 of 5 · reads aloud', 'Pleated yoke skirt', 'My pattern in my size for a long A-line skirt with a curved yoke, inverted pleats and belt loops, from a Pinterest video by PapaHany. The fabric, where each piece goes, and every step for a beginner.', 'Open the guide', 'Skirt (PDF)'),
         'it': ('Cartamodello e guida · livello 2 su 5 · si legge ad alta voce', 'Gonna a pieghe con carré', 'Il mio cartamodello nella mia taglia per una gonna lunga svasata con carré curvo, pieghe rovesciate e passanti, da un video Pinterest di PapaHany. La stoffa, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', 'Gonna (PDF)'),
         'de': ('Schnitt und Anleitung · Stufe 2 von 5 · liest sich vor', 'Faltenrock mit Passe', 'Mein Schnitt in meiner Größe für einen langen ausgestellten Rock mit runder Passe, Kellerfalten und Gürtelschlaufen, nach einem Pinterest-Video von PapaHany. Der Stoff, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', 'Rock (PDF)')}[lang]
    u = f'{up_}yoke-skirt/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo yoke" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("pin", PIN_IMG, "PapaHany", lang, "50% 60%")}{skirt_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a><a href="{up_}yoke-skirt/{PDF}" download>{T[4]}</a></p></div></li>')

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
    d = os.path.join(OUT, 'yoke-skirt', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('yoke-skirt', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
