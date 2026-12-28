"""The Chantelle dress in my size: the PDF of my pattern, the fabric, where each piece goes, and every sewing step,
written for a first dress. Builds chantelle/ in one language: GUIDE_LANG=en|it|de python3 chantelle.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the fabric page, the piece sizes and the tables of
where each piece goes come from guidekit.py, which every pattern guide uses.

The Chantelle dress is a design by Dressmaking Amóre, who sells the pattern. Mine was drafted in my size from her two videos
and her shop page. chantelle/chantelle_site.json holds what the pictures need: the dress, the pieces of the PDF's sheets,
the fabric layouts a program found, and the garment numbers the text quotes. It holds no measurements. The pattern scripts
and my measurements stay private: when the pattern changes, the PDF in chantelle/ and that file are copied in again."""
import os, sys, re, html, json, math
from collections import Counter
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'chantelle', 'chantelle_site.json'))); NUM = D['nums']; B = NUM['buy']
URL = 'https://laura-guerinoni.github.io/Sewing/chantelle/'
PDF = 'chantelle-dress-my-size.pdf'                                   # in chantelle/, made by the private pattern script
V1_ID = 'I2J_P8_sbYI'
SHOP, V1, V2 = 'https://dressmakingamore.com/products/chantellepattern', f'https://www.youtube.com/watch?v={V1_ID}', 'https://www.youtube.com/watch?v=_SFhPVmcvLQ'
INK, PAP, ROSE, ROSE2, FAB, RED, FACE = G.INK, G.PAP, G.ROSE, '#a8a2a0', G.FAB, G.RED, G.FACE   # the light style (guidekit.py)
EDGE, VLINE, fold = G.EDGE, G.VLINE, G.fold                          # pale fills, thin lines
LEVEL = 3
LAY = ('fabric140', 'fabric150')     # the one-way layouts are longer (180.5 and 165 cm against 179 and 141), so the normal ones are drawn
W = {'en': dict(front='Front', back='Back', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half')),
     'it': dict(front='Davanti', back='Dietro', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà')),
     'de': dict(front='Vorn', back='Hinten', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'))}[L]
mm = G.mm; cm = G.cm
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
badge = G.badge
SH = {g['k']: g for g in D['A'] + D['B']}                              # every paper piece as it lies on its PDF sheet
SHAPES = {k: g['cut'] for k, g in SH.items()}

# ---------- which way up each piece lies, and the layouts made ready for the tables
def _flip(placed, k):
    """is the piece upside down in the layout? Turned each of the four ways, count how many of its corners land on the corners
    of the PDF sheet's outline or of its red dotted lining lines. Exact for the lining pieces too, which are cut shorter
    (guidekit's orient() can't tell which way up lining 4 lies, and reads the sleeve in fabric150 the wrong way up)."""
    g = SH[k]; S = [tuple(q) for q in g['cut']] + [tuple(q) for l in g['lines'] for q in l]; A = [tuple(q) for q in placed]
    def best(T):
        v = Counter((round((s[0] - T(a)[0]) / .25), round((s[1] - T(a)[1]) / .25)) for a in A for s in S)
        return max(sum(v[(i + di, j + dj)] for di in (-1, 0, 1) for dj in (-1, 0, 1)) for i, j in v)
    up_ = max(best(lambda q: q), best(lambda q: (-q[0], q[1]))); down = max(best(lambda q: (-q[0], -q[1])), best(lambda q: (q[0], -q[1])))
    return None if up_ == down else down > up_

def ready(key):
    lt = D['layouts'][key]; ps = []
    for p_ in lt['pieces']:
        q = dict(p_); f = _flip(p_['cut'], p_['k']) if p_['k'] in SH else None
        if f is not None: q['flip'] = f
        ps.append(q)
    return G.prepare(dict(lt, pieces=ps), SHAPES, ('1', '6'))
LT = {k: ready(k) for k in LAY + ('lining140', 'lining150', 'interfacing90')}

# ---------- pictures, in cm
def dress_svg(label, cls='pic', nums=True):
    "the dress, front and back, as page 2 of the PDF draws it; with nums, every panel and sleeve shows its number"
    V = D['views']; o = []; sleeves = []
    for l in V['lines']:
        w = l['w']
        if l['fill']:
            o.append(poly(l['p'], ROSE, EDGE, .35))                            # the dress and its sleeves
            ys = [q[1] for q in l['p']]
            if max(ys) - min(ys) < 30: sleeves.append(G.centroid([tuple(q) for q in l['p']]))
        elif w >= 1.2: o.append(line(l['p'], EDGE, .5))                        # the zip
        elif w >= .6: o.append(line(l['p'], EDGE, .3))                         # the sleeve bands
        else: o.append(line(l['p'], ROSE2, .3 if w > .4 else .22))            # seams and gathers
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.6, INK, 600))
        elif nums: o.append(G.badge(t['x'], t['y'] - 1.1, t['t'], 2.7))
    if nums: o += [G.badge(x, y + .4, '5', 2.7) for x, y in sleeves]
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def pieces_svg(label):
    "sheet A (pieces 1, 2, 3, 4, 6 and 7) and sheet B (the sleeve) beside it, as the PDF lays them"
    o = []; dx = max(q[0] for g in D['A'] for q in g['cut']) + 5; hmax = 0
    for sheet, ox in ((D['A'], 0), (D['B'], dx)):
        for g in sheet:
            T = lambda q: (q[0] + ox, q[1]); Q = [T(q) for q in g['cut']]; F = [[T(q) for q in e] for e in g['fold']]
            o.append(poly(Q, FACE if g['k'] in ('6', '7') else PAP, 'none', 0) + cut_edge(Q, F) + ''.join(fold(e) for e in F))
            for c in g['lines']: o.append(line([T(q) for q in c], RED, .3, '1.2 .9'))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.6))
            hmax = max(hmax, max(q[1] for q in g['cut']))
    wmax = dx + max(q[0] for g in D['B'] for q in g['cut'])
    return svg(f'-1 -1 {wmax + 2:.1f} {hmax + 2:.1f}', ''.join(o), label)

def cut_edge(Q, folds, sw=G.CUT_W):
    """a piece's cut edge, left open where it lies on its fold (one straight edge in every piece here), so the fold
    shows alone as a thin red dashed line"""
    Q = [tuple(q) for q in Q]; n = len(Q)
    on = lambda a, b: any(min(math.dist(a, F[0]) + math.dist(b, F[-1]), math.dist(a, F[-1]) + math.dist(b, F[0])) < .05 for F in folds)
    k = next((i for i in range(n) if on(Q[i], Q[(i + 1) % n])), None)
    return poly(Q, 'none', EDGE, sw) if k is None else line(Q[k + 1:] + Q[:k + 1], EDGE, sw)

def below(Q, yc):
    "the part of an outline below the line y = yc"
    out = []
    for a, b in zip(Q, Q[1:] + Q[:1]):
        if a[1] >= yc: out.append(a)
        if (a[1] >= yc) != (b[1] >= yc): t = (yc - a[1]) / (b[1] - a[1]); out.append((a[0] + t * (b[0] - a[0]), yc))
    return out

def fuse_svg(label):
    "facings 6 and 7 tinted with their interfacing, and sleeve 5 with the interfacing strip s along its bottom edge"
    o = []; ox = 0; hmax = 0
    for k in ('6', '7', '5'):
        g = SH[k]; Q = [tuple(q) for q in g['cut']]; x0, y0, x1, y1 = G.bbox(Q); T = lambda q, ox=ox, x0=x0, y0=y0: (q[0] - x0 + ox, q[1] - y0)
        P = [T(q) for q in Q]; F = [[T(q) for q in e] for e in g['fold']]
        o.append(poly(P, VLINE if k in ('6', '7') else PAP, 'none', 0) + cut_edge(P, F) + ''.join(fold(e) for e in F))   # 6 and 7: interfacing on them
        if k == '5':
            S = below(Q, y1 - NUM['strip'][0]); o.append(poly([T(q) for q in S], VLINE, EDGE, .3))
            cx, cy = T(G.centroid(S)); o.append(badge(cx, cy, 's', 1.8))
        x, y = T(g['label']); o.append(badge(x, y, k, 3.2))
        hmax = max(hmax, y1 - y0); ox += x1 - x0 + 6
    return svg(f'-1 -1 {ox - 6 + 2:.1f} {hmax + 2:.1f}', ''.join(o), label)

# ---------- the words
IDS = ['start', 'fabric', 'credit', 'pdf', 'look', 'pieces', 'words', 'tools', 'print', 'fit', 'fold', 'cut140', 'cut150', 'lin140', 'lin150', 'inter', 'mark',
       'sew1', 'sew2', 'sew3', 'sew4', 'sew5', 'sew6', 'sew7', 'sew8', 'sew9', 'sew10', 'sew11', 'sew12', 'sew13', 'sew14', 'sew15', 'sew16', 'sew17', 'sew18', 'sew19']
PICS = {'sew2': 'fuse', 'sew4': 'dress', 'sew8': 'dress', 'sew9': 'dress', 'sew11': 'dress'}   # the sewing steps that have a picture
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Chantelle dress in my size', desc='My own pattern for an A-line dress with a square neck, princess seams, puff sleeves and a full lining, drafted from Dressmaking Amóre’s videos: the PDF, the fabric, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Chantelle dress', lead='An A-line dress with a square neck, princess seams, short puff sleeves and an invisible zip, fully lined. My pattern in my size, every step explained for a first dress.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='New: princess seams, a full lining, an invisible zip and gathered puff sleeves. Slowly, one step at a time, it works.', who='Dressmaking Amóre on YouTube'),
  fabric=dict(h='The fabric', lead='Two fabrics: one for the dress and the neck facings, and a thinner one for the lining inside.',
              rows=[('Good', 'A medium-weight woven fabric that doesn’t stretch: cotton, linen or crepe. It must hold the princess seams and the square neck, and still gather softly at the top of the sleeves.'),
                    ('Weight', 'Medium: about 130 to 220 g per square metre. Thicker than a shirt, thinner than jeans.'),
                    ('Avoid', 'Stretchy knits like jersey, very stiff fabric like denim or canvas (the sleeves won’t gather), and thin slippery fabric like satin or chiffon: hard to cut and sew for a first dress.'),
                    ('Test it', 'Pull it gently across and along: it should hardly give. Then bunch 20 cm of the edge in your hand: it should fall into soft little folds, like the sleeve gathers.'),
                    ('For the lining', 'Thin, smooth and light: viscose lining or cotton voile, in a colour that doesn’t show through the fabric.')],
              extra=[('Lining', '{l140} if it is 140 cm wide, {l150} if it is 150 cm.'), ('Interfacing', 'Woven fusible interfacing, 90 cm wide: {i}. For the neck facings and the sleeve hems.'),
                     ('Stay tape', 'Fusible stay tape, 1.3 cm wide: {tape}. For the neck and the zip.'), ('Zip', 'One invisible zip, 56 to 60 cm long, the colour of the fabric, and an invisible zip foot for your machine.'),
                     ('Thread', 'Polyester thread the colour of the fabric.')],
              tip='Each amount is the shortest layout on fabric folded in two, and 10% more for washing and for straightening the ends. “One way” means a print with a top and a bottom, or a fabric with a pile like velvet: no piece may lie upside down, so it takes more.'),
  credit=dict(h='Where it comes from', lines=['The Chantelle dress is a design by Dressmaking Amóre. She sells the pattern in every size, with her own instructions, in {shop}.',
              'Her two videos show the pieces and how she sews the dress: {v1} and {v2}. The video on the cover is part 1.',
              'This guide and my PDF are not her pattern. I drafted the shapes in my size from what her videos and her shop page show: the pieces, the ease and the fabric. The drawings and the words are my own.'],
              tip='For another size, or her full booklet, buy her pattern.', links=('her shop', 'part 1 on YouTube', 'part 2 on YouTube')),
  pdf=dict(h='The PDF', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance (2 cm at the centre back, for the zip) and the hems included. Pages 1 to 5 are the instructions, the rest the pattern. Tap the name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], name='Chantelle dress', pieces='1 to 7, and the lining from 1 to 5', lining='and {l} of lining',
           tip='Sheet A has pieces 1, 2, 3, 4, 6 and 7, sheet B the sleeve. Page 3 of the PDF shows how its pages go together.'),
  look=dict(h='What you are making', lines=['A dress with no waist seam. Seven panels go round the body: centre front 1, two side fronts 2, two side backs 3 and two centre backs 4.',
            'The seams between them are princess seams. They shape the bust and the waist instead of darts.',
            'The neck is square, {nw} wide at the bottom. At the front the princess seams start at its corners; at the back, in the middle of the shoulder.',
            'Short puff sleeves 5, gathered at the top. Below the hips the skirt flares out to {hem} round the hem.',
            'An invisible zip closes the centre back. Inside: the neck facings 6 and 7, and a full lining with sleeves.']),
  pieces=dict(h='The 7 pieces', names=['Centre front', 'Side front', 'Side back', 'Centre back', 'Sleeve', 'Front neck facing', 'Back neck facing'],
              cut=['1 on the fold. Lining: 1 on the fold, short', '2. Lining: 2, short', '2. Lining: 2, short', '2. Lining: 2, short', '2. Lining: 2, short', '1 on the fold. Interfacing: 1 on the fold', '2. Interfacing: 2'],
              tip='Measure each paper piece once it is taped: across at its widest and along its grain arrow. If it is more than 3 mm off the table, the pages were not printed at 100%. “Short” means cut on the red dotted line: the lining is shorter than the dress.'),
  words=dict(h='Words you will meet', words=[('Right side', 'The nice side of the fabric, the one that shows outside.'), ('Wrong side', 'The other side, the inside.'),
             ('Right sides together', 'The two nice sides face each other while you sew. The seam ends up hidden inside.'), ('Selvedge', 'The two long finished edges of the fabric. They don’t fray.'),
             ('Fold', 'Where the fabric is folded in two. A piece marked FOLD goes exactly on it and is never cut there.'), ('Grain arrow', 'The arrow on each piece. Lay it parallel to the selvedge, or the dress will twist.'),
             ('Seam allowance', 'The 1.5 cm between the edge and the sewing line, 2 cm at the centre back. It is already in the pattern.'), ('Notch', 'A little mark on the edge. Snip 3 mm into it, and match it with the same notch on the next piece.'),
             ('Princess seam', 'A long curved seam from the shoulder or the neck down to the hem. It shapes the dress to the body, without darts.'),
             ('Lining', 'A second, thinner dress sewn inside the first. It hides all the seams.'), ('Facing', 'A shaped band sewn round the neck on the inside, for a clean edge.'),
             ('Interfacing', 'A thin fabric with glue on one side. Ironed on, it makes the facings and the sleeve hems firm.'), ('Stay tape', 'A narrow tape with glue on one side. Ironed along an edge, it stops it from stretching.'),
             ('Invisible zip', 'A zip with its teeth turned inwards. Sewn in, only the little pull shows.'), ('Gathers', 'Many small soft folds. You sew long stitches and pull the thread, so a long edge fits a shorter one.'),
             ('Sleeve cap', 'The rounded top of the sleeve. It is sewn into the armhole, the round opening of the dress.'), ('Clip', 'Small cuts into the seam allowance, almost up to the stitches, so a curve or a corner lies flat.'),
             ('Trim', 'Cut the seam allowance narrower, so it is less bulky.'), ('Press', 'Put the iron down, lift it, move it. Don’t slide it.'),
             ('Understitch', 'Sew the seam allowance to the facing, close to the seam, so the facing doesn’t roll out.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot, a zipper foot and an invisible zip foot.', 'Fabric scissors, paper scissors, and small sharp scissors for the notches and the corners.',
             'Pins, a tape measure, a long ruler, and tailor’s chalk or a washable marker.', 'An iron, an ironing board and a pressing cloth: a cotton tea towel works.',
             'A tailor’s ham: a firm round cushion for pressing curved seams. A tightly rolled towel works too.', 'A hand sewing needle, a seam ripper, and a printer and tape for the PDF.']),
  print=dict(h='Print and tape the PDF', lines=['Print page 1 at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print pages 2 to 27 the same way. Pages 6 to 25 are sheet A (pieces 1, 2, 3, 4, 6 and 7), pages 26 and 27 sheet B (the sleeve).',
             'Tape each sheet on its own. Lay its pages out like the map on page 3. A dash on the map is an empty page that isn’t printed.',
             'Cut off the margins marked “cut here”, exactly on the thin frame line. Lay that edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape.',
             'Then cut the pieces out on the solid outer line.']),
  fit=dict(h='Check the fit first', lines=['Bust: 6 cm more than mine, and waist: 4 cm more, as the maker adds. Hips: 6 cm more than mine. Below them the skirt flares.',
           'Upper arm: 3 cm more than mine, as the maker adds. The sleeve cap is {cap} longer than the armhole: that makes the puff.',
           'Length: {skirt} from the waist to the hem, above the knee. To change it, change the hem.',
           'For a first dress, sew a test dress in cheap fabric: no lining, no sleeves, the zip pinned. Try it on.'],
           tip='Check the bust, the square neck and the length. Take in or let out at the princess seams.'),
  fold=dict(h='Fold the fabric', lines=['Wash, dry and iron the fabric and the lining first: they shrink the first time.',
            'Fold the fabric in two lengthways, selvedge on selvedge, right side inside. The fold is now along one side, the two selvedges along the other.',
            'Pieces 1 and 6 go with their FOLD edge exactly on the fold. Don’t cut along it: opened out, each is one whole piece.',
            'Every other piece is cut once through both layers. That gives its pair, a left and a right.', 'Fold the lining and the interfacing the same way.']),
  cut140=dict(h='Fabric 140 cm wide: where each piece goes', lines=['Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
              '“Top” is the end with the neck and the shoulder, and the rounded cap on sleeve 5. Some pieces lie upside down: the table says which.',
              'The facings 6 and 7 are shaded. Pin everything, check the grain arrows, then cut.'],
              tip='Grain arrow: measure from both of its ends to the fold. The two must be the same.'),
  cut150=dict(h='Fabric 150 cm wide: where each piece goes', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
              '“Top” is the end with the neck and the shoulder, the cap on the sleeve. Here too some pieces lie upside down.',
              'A print that goes one way needs every piece the same way up: then buy {O}.']),
  lin140=dict(h='Lining 140 cm wide: where each piece goes', lines=['Fold the paper of pieces 1 to 5 back on their red dotted lines, or trace them up to the lines. The lining is shorter: at the top under the facings, and at the hem.',
              'Fold the lining like the fabric. 1 on the fold, 2 to 5 through both layers. The facings 6 and 7 are not cut in lining.',
              'Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}. Measure as on the fabric.',
              'Sleeve 5 only touches the fold at one corner. It is not cut on the fold: cut all round it.']),
  lin150=dict(h='Lining 150 cm wide: where each piece goes', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}.',
              'Fold the paper back on the red dotted lines, as for 140 cm. 1 on the fold, 2 to 5 through both layers.',
              '“Top” is the end with the neck and the shoulder, the cap on the sleeve. Some pieces lie upside down: the table says which.',
              'Sleeve 5 only touches the fold at one corner: cut all round it.']),
  inter=dict(h='The interfacing: where each piece goes', lines=['Fold it in two like the fabric, glue side inside: the glue side feels rough or shiny.',
             'Piece 6 on the fold, 7 through both layers. Strip s, {s}, through both layers: one for each sleeve hem.', 'They take {L} of its length: buy {B}.',
             '“Top” on 6 and 7 is the end with the neck and the shoulder. The strip can lie either way.']),
  mark=dict(h='Cut out and mark', lines=['Cut on the solid line, through both layers, with long smooth cuts.', 'Snip every notch 3 mm into the edge. Not deeper. Two notches side by side mark the back of the armhole.',
            'Cut the lining the same way, on the red dotted lines.', 'Leave the paper pinned to each piece until you sew it, so you know which is which. Keep the lining in its own pile.']),
  sew1=dict(h='Before you sew', lines=['Set a straight stitch, length 2.5. Sew 1.5 cm from the edge, 2 cm at the centre back: follow the lines on the needle plate.',
            'At the start and the end of every seam, sew 3 stitches back and forward again, so it doesn’t open.',
            'Pin across the sewing line every 10 cm. Take each pin out just before the needle reaches it.',
            'You sew the dress first, then the lining the same way, then you join them at the neck.'],
            tip='Press every seam after you sew it, before the next step. It makes the biggest difference.'),
  sew2=dict(h='The interfacing', lines=['Lay facing 6 wrong side up. Put interfacing 6 on it, glue side down, the edges level.',
            'Cover with the pressing cloth. Press 10 seconds in each place, without sliding the iron.', 'Do the same with the two 7s.',
            'Lay each sleeve 5 wrong side up. Fuse a strip s along its bottom edge, over the hem allowance. Trim the ends level with the sides of the sleeve.',
            'Let everything cool flat before you move it.']),
  sew3=dict(h='The stay tape', lines=['Stay tape stops an edge from stretching while you sew. It goes on the wrong side, glue side down.',
            'Neck: press it along the neck edge of 1, both 2s and both 4s, over the sewing line, 1.5 cm in from the edge.',
            'At each corner of the square neck, cut the tape and start a new piece, so it lies flat.',
            'Centre back: press it along the centre back edge of both 4s, over the sewing line, 2 cm in.']),
  sew4=dict(h='The back', lines=['Lay a side back 3 on a centre back 4, right sides together. The edges marked “joins 3” and “joins 4” go together.',
            'Pin at the notches first, then every 5 cm. The two edges curve differently: that is normal, pin them flat against each other.',
            'Sew from the top down to the hem, 1.5 cm from the edge.', 'Do the same with the other 3 and 4.',
            'Press both seams open over the tailor’s ham, so the curve keeps its shape.']),
  sew5=dict(h='The zip: first side', lines=['Open the zip. Iron its teeth flat from the back with a cool iron, so they uncurl.',
            'Lay one 4 right side up. Lay one side of the zip on it, face down, the teeth on the sewing line, 2 cm from the centre back edge.',
            'The teeth start just below the sewing line of the neck and end at the zip notch. Pin.',
            'With the invisible zip foot, sew in the groove right next to the teeth, from the top down to the zip notch.'],
            tip='Sew slowly. If the foot climbs onto the teeth, stop, lift it, and start again from there.'),
  sew6=dict(h='The zip: second side', lines=['Close the zip. On the free side of the tape, mark where the neck edge of the first 4 is.',
            'Open the zip. Lay it face down on the right side of the other 4, the mark level with its neck edge, the teeth 2 cm from the edge.',
            'Pin, and sew it the same way, from the top down to the zip notch.', 'Close the zip. The two neck edges must be level.']),
  sew7=dict(h='Close the centre back', lines=['Close the zip and pull its loose end away from the seam.', 'Change to the zipper foot. Pin the two 4s right sides together below the zip, the edges level.',
            'Sew from just above the end of the zip stitching, a little to the outside of it, down to the hem, 2 cm from the edge.',
            'Press the seam open. From the outside you should see no zip, only its pull.']),
  sew8=dict(h='The front', lines=['Lay a side front 2 on the centre front 1, right sides together. The edges marked “joins 1” and “joins 2” go together.',
            'Start at the corner of the square neck. Pin the bust notches together, then every 5 cm.',
            'Sew from the corner of the neck down to the hem, 1.5 cm from the edge. Do the same with the other 2 on the other side of 1.',
            'Press the seams open over the tailor’s ham.', 'Clip the allowance at the bust: small cuts, almost up to the stitches, so the seam lies flat. Press again.']),
  sew9=dict(h='Shoulders and side seams', lines=['Lay the front on the back, right sides together.', 'Pin each shoulder of 2 on the shoulder of 3 and 4, the neck edges level. Sew.',
            'Pin the side seams, 2 on 3, from the armhole down to the hem. Sew.', 'Press all four seams open. The dress is one piece now, open at the armholes.']),
  sew10=dict(h='Gather the sleeves', lines=['Set the longest straight stitch. Don’t sew back and forth here, and leave 10 cm of thread at each end.',
             'On the right side of sleeve 5, sew a row across the cap between the notches, 1 cm from the edge. Sew a second row beside it, 1.3 cm from the edge.',
             'Don’t pull the threads yet.', 'Fold the sleeve in two, right sides together, the underarm edges level. Sew the sleeve seam, 1.5 cm from the edge, and press it open.',
             'Turn it right side out. Do the same with the other sleeve.']),
  sew11=dict(h='Set the sleeves in', lines=['Keep the dress inside out. Put a sleeve, right side out, into the armhole: now the right sides face each other.',
             'Pin the notch at the top of the cap on the shoulder seam, and the other notches on theirs. The double notch is at the back.',
             'Pull the two bobbin threads of the gathers gently until the cap fits the armhole. Spread the gathers evenly and pin every 2 cm.',
             'Sew all round, 1.5 cm from the edge, sleeve side up, slowly over the gathers. Then the other sleeve.', 'Take out any gathering stitches that show on the outside.']),
  sew12=dict(h='The lining', lines=['Sew the lining like the dress: 4 to 3, 2 to 1, the shoulders and the side seams. Sew 1.5 cm from the edge, and press each seam open.',
             'No zip in the lining. Sew its centre back only below the zip notch, 2 cm from the edge. Above it, leave it open.',
             'Make its sleeves like the dress sleeves: gather the caps, sew the sleeve seams, set them in.', 'Leave the lining inside out.']),
  sew13=dict(h='The facings', lines=['Lay each 7 on 6 at the shoulders, right sides together. Sew 1.5 cm from the edge and press open. It is one facing round the neck now, open at the centre back.',
             'Lay it on the top edge of the lining, right sides together: the edge marked “to the lining” on the lining. Pin every 5 cm.',
             'Sew 1.5 cm from the edge.', 'Press the seam towards the lining.']),
  sew14=dict(h='Sew the neck', lines=['Turn the dress right side out. Pull the lining over it, right sides together: the facing lies on the neck of the dress.',
             'Pin the centre back edges of the facing and the lining onto the zip tape, over the zip stitching.',
             'With the zipper foot, sew them to the tape, from the neck down to the zip notch. Do both sides.',
             'Pin all round the neck, shoulder seam on shoulder seam. Sew all round, 1.5 cm from the edge. At each corner of the square: needle down, lift the foot, turn, go on.']),
  sew15=dict(h='Clip, trim and turn', lines=['Clip into each corner of the square neck, diagonally, almost up to the stitches. Don’t cut them.',
             'Trim the neck allowance to about 7 mm, and cut off the corners at the top of the zip.',
             'Turn the lining to the inside. Push the corners out gently with a blunt point.', 'Press the neck, the seam exactly on the edge.']),
  sew16=dict(h='Understitch the facing', lines=['Open the facing out again and press both seam allowances towards it.',
             'From the right side of the facing, sew through the facing and the allowances, 3 mm from the seam.',
             'Go as far round as you can. You can’t reach right into the corners: stop just before each one.', 'Fold the facing back inside and press. Now it doesn’t roll out.']),
  sew17=dict(h='The dress hem', lines=['Try the dress on with the zip closed, and check the length in a mirror.', 'Turn the hem up 4 cm to the wrong side and press. Pin.',
             'Sew it by hand with small stitches: catch only one or two threads of the dress, so nothing shows outside.', 'Keep the lining out of the way while you sew.']),
  sew18=dict(h='The lining hem', lines=['The lining hangs free: it is not sewn to the dress at the hem.', 'Turn its edge 1 cm to the wrong side and press. Turn it 1 cm again, press, and pin.',
             'Sew it close to the inner fold.', 'It ends 2.5 cm above the hem of the dress, so it never shows.']),
  sew19=dict(h='The sleeve hems', lines=['Turn the sleeve hem up 3 cm to the wrong side and press. The interfacing makes it crisp.', 'Turn the edge of the lining sleeve under 1 cm.',
             'Lay that fold over the hem allowance of the sleeve and pin it.', 'Sew it there by hand with small stitches. Then the other sleeve.', 'Press the whole dress. Done!'])),
 'it': dict(title='Vestito Chantelle nella mia taglia', desc='Il mio cartamodello per un vestito svasato con scollo quadrato, tagli princesse, maniche a sbuffo e fodera completa, ricavato dai video di Dressmaking Amóre: il PDF, la stoffa, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Vestito Chantelle', lead='Un vestito svasato con scollo quadrato, tagli princesse, maniche corte a sbuffo e zip invisibile, tutto foderato. Il mio cartamodello nella mia taglia, ogni passo spiegato per un primo vestito.',
             how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.', level='Nuovo: tagli princesse, fodera completa, zip invisibile e maniche a sbuffo arricciate. Con calma, un passo alla volta, si fa.', who='Dressmaking Amóre su YouTube'),
  fabric=dict(h='La stoffa', lead='Due stoffe: una per il vestito e le paramonture dello scollo, e una più sottile per la fodera dentro.',
              rows=[('Va bene', 'Un tessuto non elastico di peso medio: cotone, lino o crêpe. Deve tenere i tagli princesse e lo scollo quadrato, e arricciarsi morbido in cima alle maniche.'),
                    ('Peso', 'Medio: da circa 130 a 220 g al metro quadro. Più spesso di una camicia, più sottile dei jeans.'),
                    ('Evita', 'Le maglie elastiche come il jersey, le stoffe molto rigide come jeans o tela (le maniche non si arricciano), e quelle sottili e scivolose come raso o chiffon: difficili da tagliare e cucire per un primo vestito.'),
                    ('Prova', 'Tirala piano in larghezza e in lunghezza: non deve quasi cedere. Poi stringi 20 cm del bordo in mano: deve fare tante piccole pieghe morbide, come l’arricciatura delle maniche.'),
                    ('Per la fodera', 'Sottile, liscia e leggera: fodera di viscosa o voile di cotone, di un colore che non si veda attraverso la stoffa.')],
              extra=[('Fodera', '{l140} se è alta 140 cm, {l150} se è alta 150 cm.'), ('Teletta', 'Teletta adesiva tessuta, alta 90 cm: {i}. Per le paramonture e gli orli delle maniche.'),
                     ('Nastro', 'Nastro termoadesivo largo 1,3 cm: {tape}. Per lo scollo e la zip.'), ('Zip', 'Una zip invisibile lunga da 56 a 60 cm, del colore della stoffa, e il piedino per zip invisibile della tua macchina.'),
                     ('Filo', 'Filo di poliestere del colore della stoffa.')],
              tip='Ogni quantità è la disposizione più corta sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi. “Verso unico” vuol dire una stampa con un sopra e un sotto, o una stoffa col pelo come il velluto: nessun pezzo può stare a testa in giù, quindi ne serve di più.'),
  credit=dict(h='Da dove viene', lines=['Il vestito Chantelle è un modello di Dressmaking Amóre. Lei vende il cartamodello in tutte le taglie, con le sue istruzioni, nel {shop}.',
              'I suoi due video mostrano i pezzi e come cuce il vestito: {v1} e {v2}. Il video in copertina è la parte 1.',
              'Questa guida e il mio PDF non sono il suo cartamodello. Ho disegnato le forme nella mia taglia da quello che mostrano i suoi video e la pagina del negozio: i pezzi, l’agio e la stoffa. I disegni e le parole sono miei.'],
              tip='Per un’altra taglia, o per il suo libretto completo, compra il suo cartamodello.', links=('suo negozio', 'parte 1 su YouTube', 'parte 2 su YouTube')),
  pdf=dict(h='Il PDF', lead='In grandezza reale su fogli A4, solo nero, con 1,5 cm di margine di cucitura (2 cm al centro dietro, per la zip) e gli orli già compresi. Le pagine da 1 a 5 sono le istruzioni, le altre il cartamodello. Tocca il nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], name='Vestito Chantelle', pieces='da 1 a 7, e la fodera da 1 a 5', lining='e {l} di fodera',
           tip='Il foglio A ha i pezzi 1, 2, 3, 4, 6 e 7, il foglio B la manica. La pagina 3 del PDF mostra come si uniscono le sue pagine.'),
  look=dict(h='Cosa stai cucendo', lines=['Un vestito senza cucitura in vita. Sette pezzi girano intorno al corpo: il centro davanti 1, due fianchi davanti 2, due fianchi dietro 3 e due centri dietro 4.',
            'Le cuciture tra loro sono tagli princesse. Modellano il seno e la vita al posto delle pinces.',
            'Lo scollo è quadrato, largo {nw} in basso. Davanti i tagli princesse partono dai suoi angoli; dietro, a metà spalla.',
            'Maniche corte a sbuffo 5, arricciate in cima. Sotto i fianchi la gonna si allarga fino a {hem} di giro all’orlo.',
            'Una zip invisibile chiude il centro dietro. Dentro: le paramonture dello scollo 6 e 7, e una fodera completa, con le maniche.']),
  pieces=dict(h='I 7 pezzi', names=['Centro davanti', 'Fianco davanti', 'Fianco dietro', 'Centro dietro', 'Manica', 'Paramontura davanti', 'Paramontura dietro'],
              cut=['1 sulla piega. In fodera: 1 sulla piega, più corto', '2. In fodera: 2, più corti', '2. In fodera: 2, più corti', '2. In fodera: 2, più corti', '2. In fodera: 2, più corte',
                   '1 sulla piega. In teletta: 1 sulla piega', '2. In teletta: 2'],
              tip='Misura ogni pezzo di carta quando è incollato: in larghezza nel punto più largo e lungo la freccia del drittofilo. Se è più di 3 mm diverso dalla tabella, le pagine non sono state stampate al 100%. “Più corto” vuol dire tagliato sulla linea rossa a puntini: la fodera è più corta del vestito.'),
  words=dict(h='Parole che incontrerai', words=[('Dritto', 'Il lato bello della stoffa, quello che si vede fuori.'), ('Rovescio', 'L’altro lato, quello dentro.'),
             ('Dritto contro dritto', 'I due lati belli si guardano mentre cuci. La cucitura poi resta nascosta dentro.'), ('Cimosa', 'I due bordi lunghi finiti della stoffa. Non si sfilacciano.'),
             ('Piega', 'Dove la stoffa è piegata in due. Un pezzo con scritto FOLD va esattamente lì e lì non si taglia.'), ('Drittofilo', 'La freccia su ogni pezzo. Mettila parallela alla cimosa, o il vestito gira storto.'),
             ('Margine di cucitura', 'Gli 1,5 cm tra il bordo e la linea da cucire, 2 cm al centro dietro. È già nel cartamodello.'), ('Tacca', 'Un segnetto sul bordo. Fai un taglietto di 3 mm e fallo combaciare con la stessa tacca sul pezzo vicino.'),
             ('Taglio princesse', 'Una lunga cucitura curva dalla spalla o dallo scollo fino all’orlo. Modella il vestito sul corpo, senza pinces.'),
             ('Fodera', 'Un secondo vestito, più sottile, cucito dentro il primo. Nasconde tutte le cuciture.'), ('Paramontura', 'Una fascia sagomata cucita dentro, intorno allo scollo, per un bordo pulito.'),
             ('Teletta', 'Una stoffa sottile con la colla da un lato. Stirata sopra, rende più rigide le paramonture e gli orli delle maniche.'), ('Nastro termoadesivo', 'Un nastro stretto con la colla da un lato. Stirato lungo un bordo, non lo fa allargare.'),
             ('Zip invisibile', 'Una zip con i dentini girati verso l’interno. Una volta cucita, si vede solo il cursore.'), ('Arricciatura', 'Tante piccole pieghe morbide. Cuci punti lunghi e tiri il filo, così un bordo lungo si adatta a uno più corto.'),
             ('Testa della manica', 'La parte alta e tonda della manica. Si cuce nel giro manica, l’apertura tonda del vestito.'), ('Incidere', 'Fare piccoli tagli nel margine, quasi fino ai punti, perché una curva o un angolo stia piatto.'),
             ('Rifilare', 'Tagliare il margine più stretto, perché faccia meno spessore.'), ('Stirare', 'Appoggia il ferro, sollevalo, spostalo. Non farlo scivolare.'),
             ('Impuntura interna', 'Cuci il margine alla paramontura, vicino alla cucitura, così la paramontura non esce fuori.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il piedino normale, il piedino per zip e quello per zip invisibile.', 'Forbici da stoffa, forbici da carta, e forbicine appuntite per le tacche e gli angoli.',
             'Spilli, un metro da sarta, un righello lungo, e gesso da sarta o un pennarello lavabile.', 'Un ferro da stiro, l’asse e un panno da stiro: va bene uno strofinaccio di cotone.',
             'Un cuscino da sarto: un cuscino tondo e duro per stirare le cuciture curve. Va bene anche un asciugamano arrotolato stretto.', 'Un ago per cucire a mano, uno scucitore, e una stampante e del nastro adesivo per il PDF.']),
  print=dict(h='Stampa e incolla il PDF', lines=['Stampa la pagina 1 al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere esattamente 5 cm.',
             'Se lo è, stampa le pagine da 2 a 27 nello stesso modo. Le pagine da 6 a 25 sono il foglio A (pezzi 1, 2, 3, 4, 6 e 7), le pagine 26 e 27 il foglio B (la manica).',
             'Incolla ogni foglio per conto suo. Disponi le sue pagine come nella mappa a pagina 3. Un trattino nella mappa è una pagina vuota che non si stampa.',
             'Taglia i margini segnati “cut here” (taglia qui) esattamente sulla sottile linea della cornice. Metti quel bordo sulla linea della cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla.',
             'Poi ritaglia i pezzi sulla linea esterna continua.']),
  fit=dict(h='Prima controlla la vestibilità', lines=['Seno: 6 cm più del mio, e vita: 4 cm più della mia, come nel modello originale. Fianchi: 6 cm più dei miei. Sotto, la gonna si allarga.',
           'Braccio: 3 cm più del mio, come nel modello originale. La testa della manica è {cap} più lunga del giro manica: è questo lo sbuffo.',
           'Lunghezza: {skirt} dalla vita all’orlo, sopra il ginocchio. Per cambiarla, cambia l’orlo.',
           'Per un primo vestito, cuci un vestito di prova in una stoffa economica: senza fodera, senza maniche, la zip chiusa con gli spilli. Provalo.'],
           tip='Controlla il seno, lo scollo quadrato e la lunghezza. Stringi o allarga sui tagli princesse.'),
  fold=dict(h='Piega la stoffa', lines=['Prima lava, asciuga e stira la stoffa e la fodera: la prima volta si restringono.',
            'Piega la stoffa in due per il lungo, cimosa su cimosa, dritto dentro. Ora la piega è su un lato e le due cimose sull’altro.',
            'I pezzi 1 e 6 vanno con il bordo FOLD esattamente sulla piega. Non tagliare lì: aperto, ognuno è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta sui due strati. Così ottieni la sua coppia, un sinistro e un destro.', 'Piega nello stesso modo la fodera e la teletta.']),
  cut140=dict(h='Stoffa alta 140 cm: dove va ogni pezzo', lines=['Piegata, è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
              '“Sopra” è il lato dello scollo e della spalla, e la testa tonda sulla manica 5. Alcuni pezzi stanno a testa in giù: la tabella dice quali.',
              'Le paramonture 6 e 7 sono colorate. Appunta tutto, controlla le frecce del drittofilo, poi taglia.'],
              tip='Drittofilo: misura da tutte e due le punte della freccia fino alla piega. Le due misure devono essere uguali.'),
  cut150=dict(h='Stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata, è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
              '“Sopra” è il lato dello scollo e della spalla, la testa sulla manica. Anche qui alcuni pezzi stanno a testa in giù.',
              'Una stampa con un verso unico vuole tutti i pezzi nello stesso verso: allora compra {O}.']),
  lin140=dict(h='Fodera alta 140 cm: dove va ogni pezzo', lines=['Piega indietro la carta dei pezzi da 1 a 5 sulle linee rosse a puntini, o ricalcali fino a lì. La fodera è più corta: in alto sotto le paramonture, e all’orlo.',
              'Piega la fodera come la stoffa. L’1 sulla piega, dal 2 al 5 sui due strati. Le paramonture 6 e 7 non si tagliano in fodera.',
              'Piegata, è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}. Misura come sulla stoffa.',
              'La manica 5 tocca la piega solo con un angolo. Non va sulla piega: taglia tutto intorno.']),
  lin150=dict(h='Fodera alta 150 cm: dove va ogni pezzo', lines=['Piegata, è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}.',
              'Piega indietro la carta sulle linee rosse a puntini, come per 140 cm. L’1 sulla piega, dal 2 al 5 sui due strati.',
              '“Sopra” è il lato dello scollo e della spalla, la testa sulla manica. Alcuni pezzi stanno a testa in giù: la tabella dice quali.',
              'La manica 5 tocca la piega solo con un angolo: taglia tutto intorno.']),
  inter=dict(h='La teletta: dove va ogni pezzo', lines=['Piegala in due come la stoffa, lato colla dentro: il lato colla è ruvido o lucido.',
             'Il pezzo 6 sulla piega, il 7 sui due strati. La striscia s, {s}, sui due strati: una per l’orlo di ogni manica.', 'Occupano {L} della lunghezza: compra {B}.',
             '“Sopra” sul 6 e sul 7 è il lato dello scollo e della spalla. La striscia può stare in un verso o nell’altro.']),
  mark=dict(h='Taglia e segna', lines=['Taglia sulla linea continua, sui due strati, con tagli lunghi e regolari.', 'Fai un taglietto di 3 mm in ogni tacca. Non più profondo. Due tacche vicine segnano il dietro del giro manica.',
            'Taglia la fodera nello stesso modo, sulle linee rosse a puntini.', 'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai quale è quale. Tieni la fodera in una pila a parte.']),
  sew1=dict(h='Prima di cucire', lines=['Scegli il punto dritto, lunghezza 2,5. Cuci a 1,5 cm dal bordo, a 2 cm al centro dietro: segui le linee sulla placca dell’ago.',
            'All’inizio e alla fine di ogni cucitura, fai 3 punti indietro e poi di nuovo avanti, così non si apre.',
            'Metti gli spilli di traverso alla linea da cucire, ogni 10 cm. Togli ogni spillo appena prima che arrivi l’ago.',
            'Cuci prima il vestito, poi la fodera nello stesso modo, poi li unisci allo scollo.'],
            tip='Stira ogni cucitura appena cucita, prima del passo dopo. È quello che fa più differenza.'),
  sew2=dict(h='La teletta', lines=['Metti la paramontura 6 con il rovescio in su. Appoggiaci la teletta 6, colla in giù, i bordi pari.',
            'Copri con il panno da stiro. Premi 10 secondi in ogni punto, senza far scivolare il ferro.', 'Fai lo stesso con i due 7.',
            'Metti ogni manica 5 con il rovescio in su. Stira una striscia s lungo il bordo in basso, sul margine dell’orlo. Taglia le estremità pari ai lati della manica.',
            'Lascia raffreddare tutto in piano prima di spostarlo.']),
  sew3=dict(h='Il nastro termoadesivo', lines=['Il nastro impedisce a un bordo di allargarsi mentre cuci. Va sul rovescio, colla in giù.',
            'Scollo: stiralo lungo il bordo dello scollo dell’1, dei due 2 e dei due 4, sopra la linea di cucitura, a 1,5 cm dal bordo.',
            'A ogni angolo dello scollo quadrato, taglia il nastro e ricomincia con un pezzo nuovo, così sta piatto.',
            'Centro dietro: stiralo lungo il bordo del centro dietro dei due 4, sopra la linea di cucitura, a 2 cm dal bordo.']),
  sew4=dict(h='Il dietro', lines=['Metti un fianco dietro 3 su un centro dietro 4, dritto contro dritto. Vanno insieme i bordi con scritto “joins 3” e “joins 4” (si unisce al 3, al 4).',
            'Appunta prima le tacche, poi ogni 5 cm. I due bordi curvano in modo diverso: è normale, appuntali piatti uno sull’altro.',
            'Cuci dall’alto fino all’orlo, a 1,5 cm dal bordo.', 'Fai lo stesso con l’altro 3 e l’altro 4.',
            'Stira le due cuciture aperte sul cuscino da sarto, così la curva tiene la sua forma.']),
  sew5=dict(h='La zip: primo lato', lines=['Apri la zip. Stira i dentini piatti dal rovescio con il ferro tiepido, così si distendono.',
            'Metti un 4 con il dritto in su. Appoggiaci un lato della zip a faccia in giù, i dentini sulla linea di cucitura, a 2 cm dal bordo del centro dietro.',
            'I dentini cominciano appena sotto la linea di cucitura dello scollo e finiscono alla tacca della zip. Appunta.',
            'Con il piedino per zip invisibile, cuci nel solco proprio accanto ai dentini, dall’alto fino alla tacca della zip.'],
            tip='Cuci piano. Se il piedino sale sui dentini, fermati, sollevalo e riparti da lì.'),
  sew6=dict(h='La zip: secondo lato', lines=['Chiudi la zip. Sul lato libero del nastro, segna dove arriva il bordo dello scollo del primo 4.',
            'Apri la zip. Appoggiala a faccia in giù sul dritto dell’altro 4, il segno pari al suo bordo dello scollo, i dentini a 2 cm dal bordo.',
            'Appunta e cucila nello stesso modo, dall’alto fino alla tacca della zip.', 'Chiudi la zip. I due bordi dello scollo devono essere pari.']),
  sew7=dict(h='Chiudi il centro dietro', lines=['Chiudi la zip e tira la sua coda lontano dalla cucitura.', 'Metti il piedino per zip. Appunta i due 4 dritto contro dritto sotto la zip, i bordi pari.',
            'Cuci da appena sopra la fine della cucitura della zip, un poco all’esterno di essa, fino all’orlo, a 2 cm dal bordo.',
            'Stira la cucitura aperta. Da fuori la zip non si deve vedere, solo il cursore.']),
  sew8=dict(h='Il davanti', lines=['Metti un fianco davanti 2 sul centro davanti 1, dritto contro dritto. Vanno insieme i bordi con scritto “joins 1” e “joins 2”.',
            'Comincia dall’angolo dello scollo quadrato. Appunta insieme le tacche del seno, poi ogni 5 cm.',
            'Cuci dall’angolo dello scollo fino all’orlo, a 1,5 cm dal bordo. Fai lo stesso con l’altro 2 sull’altro lato dell’1.',
            'Stira le cuciture aperte sul cuscino da sarto.', 'Incidi il margine all’altezza del seno: piccoli tagli, quasi fino ai punti, così la cucitura sta piatta. Stira di nuovo.']),
  sew9=dict(h='Spalle e fianchi', lines=['Metti il davanti sul dietro, dritto contro dritto.', 'Appunta ogni spalla del 2 sulla spalla del 3 e del 4, i bordi dello scollo pari. Cuci.',
            'Appunta i fianchi, il 2 sul 3, dal giro manica fino all’orlo. Cuci.', 'Stira aperte tutte e quattro le cuciture. Ora il vestito è un pezzo unico, aperto ai giri manica.']),
  sew10=dict(h='Arriccia le maniche', lines=['Scegli il punto dritto più lungo. Qui niente punti indietro, e lascia 10 cm di filo a ogni capo.',
             'Sul dritto della manica 5, cuci una fila sulla testa tra le tacche, a 1 cm dal bordo. Cuci una seconda fila accanto, a 1,3 cm dal bordo.',
             'Non tirare ancora i fili.', 'Piega la manica in due, dritto contro dritto, i bordi sotto il braccio pari. Cuci la cucitura della manica a 1,5 cm dal bordo e stirala aperta.',
             'Rivoltala sul dritto. Fai lo stesso con l’altra manica.']),
  sew11=dict(h='Monta le maniche', lines=['Tieni il vestito al rovescio. Infila una manica, sul dritto, nel giro manica: ora i due dritti si guardano.',
             'Appunta la tacca in cima alla testa sulla cucitura della spalla, e le altre tacche sulle loro. La tacca doppia va dietro.',
             'Tira piano i due fili della spolina finché la testa si adatta al giro manica. Distribuisci l’arricciatura in modo uniforme e appunta ogni 2 cm.',
             'Cuci tutto il giro a 1,5 cm dal bordo, con la manica sopra, piano sopra l’arricciatura. Poi l’altra manica.', 'Togli i punti dell’arricciatura che si vedono da fuori.']),
  sew12=dict(h='La fodera', lines=['Cuci la fodera come il vestito: il 4 al 3, il 2 all’1, le spalle e i fianchi. Cuci a 1,5 cm dal bordo e stira ogni cucitura aperta.',
             'Nella fodera niente zip. Cuci il suo centro dietro solo sotto la tacca della zip, a 2 cm dal bordo. Sopra resta aperto.',
             'Fai le maniche della fodera come quelle del vestito: arriccia la testa, cuci la cucitura, montale.', 'Lascia la fodera al rovescio.']),
  sew13=dict(h='Le paramonture', lines=['Metti ogni 7 sul 6 alle spalle, dritto contro dritto. Cuci a 1,5 cm dal bordo e stira aperto. Ora è una paramontura unica intorno allo scollo, aperta al centro dietro.',
             'Appoggiala sul bordo alto della fodera, dritto contro dritto: il bordo con scritto “to the lining” (alla fodera) sulla fodera. Appunta ogni 5 cm.',
             'Cuci a 1,5 cm dal bordo.', 'Stira la cucitura verso la fodera.']),
  sew14=dict(h='Cuci lo scollo', lines=['Rivolta il vestito sul dritto. Infilaci sopra la fodera, dritto contro dritto: la paramontura sta sullo scollo del vestito.',
             'Appunta i bordi del centro dietro della paramontura e della fodera sul nastro della zip, sopra la cucitura della zip.',
             'Con il piedino per zip, cucili al nastro, dallo scollo fino alla tacca della zip. Da tutti e due i lati.',
             'Appunta tutto intorno allo scollo, cucitura della spalla su cucitura della spalla. Cuci tutto il giro a 1,5 cm dal bordo. A ogni angolo del quadrato: ago giù, alza il piedino, gira, riparti.']),
  sew15=dict(h='Incidi, rifila e rivolta', lines=['Incidi in diagonale ogni angolo dello scollo quadrato, quasi fino ai punti. Non tagliarli.',
             'Rifila il margine dello scollo a circa 7 mm, e taglia gli angoli in cima alla zip.',
             'Rivolta la fodera dentro. Spingi fuori gli angoli piano, con una punta non tagliente.', 'Stira lo scollo, con la cucitura esattamente sul bordo.']),
  sew16=dict(h='Impuntura interna', lines=['Riapri la paramontura e stira i due margini verso di lei.',
             'Dal dritto della paramontura, cuci attraverso la paramontura e i margini, a 3 mm dalla cucitura.',
             'Vai più in giro che puoi. Negli angoli non ci arrivi: fermati poco prima di ognuno.', 'Ripiega la paramontura dentro e stira. Ora non esce più fuori.']),
  sew17=dict(h='L’orlo del vestito', lines=['Prova il vestito con la zip chiusa e controlla la lunghezza allo specchio.', 'Ripiega l’orlo di 4 cm verso il rovescio e stira. Appunta.',
             'Cucilo a mano con punti piccoli: prendi solo uno o due fili del vestito, così fuori non si vede niente.', 'Tieni la fodera da parte mentre cuci.']),
  sew18=dict(h='L’orlo della fodera', lines=['La fodera resta libera: all’orlo non si cuce al vestito.', 'Ripiega il suo bordo di 1 cm verso il rovescio e stira. Ripiegalo ancora di 1 cm, stira e appunta.',
             'Cucilo vicino alla piega interna.', 'Finisce 2,5 cm sopra l’orlo del vestito, così non si vede mai.']),
  sew19=dict(h='Gli orli delle maniche', lines=['Ripiega l’orlo della manica di 3 cm verso il rovescio e stira. La teletta lo rende ben netto.', 'Ripiega verso l’interno di 1 cm il bordo della manica di fodera.',
             'Appoggia quella piega sul margine dell’orlo della manica e appuntala.', 'Cucila lì a mano con punti piccoli. Poi l’altra manica.', 'Stira tutto il vestito. Fatto!'])),
 'de': dict(title='Chantelle-Kleid in meiner Größe', desc='Mein eigener Schnitt für ein ausgestelltes Kleid mit eckigem Ausschnitt, Prinzessnähten, Puffärmeln und ganzem Futter, nach den Videos von Dressmaking Amóre: das PDF, der Stoff, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Chantelle-Kleid', lead='Ein ausgestelltes Kleid mit eckigem Ausschnitt, Prinzessnähten, kurzen Puffärmeln und nahtverdecktem Reißverschluss, ganz gefüttert. Mein Schnitt in meiner Größe, jeder Schritt erklärt für das erste Kleid.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.', level='Neu: Prinzessnähte, ein ganzes Futter, ein nahtverdeckter Reißverschluss und gekräuselte Puffärmel. Langsam, Schritt für Schritt, klappt es.', who='Dressmaking Amóre auf YouTube'),
  fabric=dict(h='Der Stoff', lead='Zwei Stoffe: einer für das Kleid und die Besätze am Ausschnitt, und ein dünnerer für das Futter innen.',
              rows=[('Gut', 'Ein mittelschwerer Webstoff, der sich nicht dehnt: Baumwolle, Leinen oder Crêpe. Er muss die Prinzessnähte und den eckigen Ausschnitt halten und sich oben am Ärmel trotzdem weich kräuseln.'),
                    ('Gewicht', 'Mittel: etwa 130 bis 220 g pro Quadratmeter. Dicker als ein Hemd, dünner als Jeans.'),
                    ('Lieber nicht', 'Dehnbare Strickstoffe wie Jersey, sehr steife Stoffe wie Jeans oder Canvas (die Ärmel kräuseln sich nicht), und dünne rutschige Stoffe wie Satin oder Chiffon: schwer zu schneiden und zu nähen fürs erste Kleid.'),
                    ('Test', 'Zieh ihn sanft quer und längs: Er soll kaum nachgeben. Dann raff 20 cm der Kante in der Hand: Sie soll in weiche kleine Falten fallen, wie die Kräuselung am Ärmel.'),
                    ('Fürs Futter', 'Dünn, glatt und leicht: Viskosefutter oder Baumwollvoile, in einer Farbe, die nicht durch den Stoff scheint.')],
              extra=[('Futter', '{l140} bei 140 cm Breite, {l150} bei 150 cm.'), ('Einlage', 'Gewebte Bügeleinlage, 90 cm breit: {i}. Für die Besätze und die Ärmelsäume.'),
                     ('Formband', 'Formband zum Aufbügeln, 1,3 cm breit: {tape}. Für Ausschnitt und Reißverschluss.'), ('Reißverschluss', 'Ein nahtverdeckter Reißverschluss, 56 bis 60 cm lang, in der Farbe des Stoffs, und ein Nahtverdeckt-Fuß für deine Maschine.'),
                     ('Garn', 'Polyestergarn in der Farbe des Stoffs.')],
              tip='Jede Menge ist die kürzeste Anordnung auf dem doppelt gelegten Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. „Eine Richtung“ heißt: ein Druck mit oben und unten, oder ein Stoff mit Flor wie Samt. Kein Teil darf dann auf dem Kopf liegen, darum braucht es mehr.'),
  credit=dict(h='Woher es kommt', lines=['Das Chantelle-Kleid ist ein Entwurf von Dressmaking Amóre. Sie verkauft den Schnitt in allen Größen, mit ihrer eigenen Anleitung, in {shop}.',
              'Ihre zwei Videos zeigen die Teile und wie sie das Kleid näht: {v1} und {v2}. Das Video auf dem Titelblatt ist Teil 1.',
              'Diese Anleitung und mein PDF sind nicht ihr Schnitt. Ich habe die Formen in meiner Größe nach dem gezeichnet, was ihre Videos und ihre Shopseite zeigen: die Teile, die Bewegungsweite und den Stoff. Die Zeichnungen und die Worte sind meine eigenen.'],
              tip='Für eine andere Größe oder ihr ganzes Heft kauf ihren Schnitt.', links=('ihrem Shop', 'Teil 1 auf YouTube', 'Teil 2 auf YouTube')),
  pdf=dict(h='Das PDF', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe (2 cm in der hinteren Mitte, für den Reißverschluss) und den Säumen. Die Seiten 1 bis 5 sind die Anleitung, der Rest der Schnitt. Tipp auf den Namen, um es zu laden.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], name='Chantelle-Kleid', pieces='1 bis 7, und das Futter aus 1 bis 5', lining='und {l} Futter',
           tip='Bogen A hat die Teile 1, 2, 3, 4, 6 und 7, Bogen B den Ärmel. Seite 3 des PDFs zeigt, wie seine Seiten zusammengehören.'),
  look=dict(h='Was du nähst', lines=['Ein Kleid ohne Taillennaht. Sieben Teile gehen um den Körper: die vordere Mitte 1, zwei vordere Seitenteile 2, zwei hintere Seitenteile 3 und zwei hintere Mitten 4.',
            'Die Nähte dazwischen sind Prinzessnähte. Sie formen Brust und Taille, statt Abnähern.',
            'Der Ausschnitt ist eckig, unten {nw} breit. Vorn beginnen die Prinzessnähte an seinen Ecken, hinten in der Mitte der Schulter.',
            'Kurze Puffärmel 5, oben gekräuselt. Unter den Hüften stellt der Rock bis auf {hem} Saumweite aus.',
            'Ein nahtverdeckter Reißverschluss schließt die hintere Mitte. Innen: die Besätze 6 und 7 am Ausschnitt und ein ganzes Futter, mit Ärmeln.']),
  pieces=dict(h='Die 7 Teile', names=['Vordere Mitte', 'Vorderes Seitenteil', 'Hinteres Seitenteil', 'Hintere Mitte', 'Ärmel', 'Besatz vorn', 'Besatz hinten'],
              cut=['1 im Bruch. Futter: 1 im Bruch, kürzer', '2. Futter: 2, kürzer', '2. Futter: 2, kürzer', '2. Futter: 2, kürzer', '2. Futter: 2, kürzer', '1 im Bruch. Einlage: 1 im Bruch', '2. Einlage: 2'],
              tip='Miss jedes Papierteil, wenn es geklebt ist: quer an der breitesten Stelle und entlang des Fadenlauf-Pfeils. Weicht es mehr als 3 mm von der Tabelle ab, wurden die Seiten nicht in 100 % gedruckt. „Kürzer“ heißt: an der roten gepunkteten Linie geschnitten, denn das Futter ist kürzer als das Kleid.'),
  words=dict(h='Wörter, die vorkommen', words=[('Rechte Seite', 'Die schöne Seite des Stoffs, die außen zu sehen ist.'), ('Linke Seite', 'Die andere Seite, innen.'),
             ('Rechts auf rechts', 'Die beiden schönen Seiten liegen beim Nähen aufeinander. Die Naht ist danach innen versteckt.'), ('Webkante', 'Die beiden langen festen Kanten des Stoffs. Sie fransen nicht.'),
             ('Bruch', 'Wo der Stoff doppelt gelegt ist. Ein Teil mit FOLD kommt genau darauf und wird dort nie geschnitten.'), ('Fadenlauf', 'Der Pfeil auf jedem Teil. Leg ihn parallel zur Webkante, sonst verdreht sich das Kleid.'),
             ('Nahtzugabe', 'Die 1,5 cm zwischen Kante und Nählinie, 2 cm in der hinteren Mitte. Sie ist im Schnitt schon drin.'), ('Knipser', 'Ein kleines Zeichen an der Kante. Schneide 3 mm ein und leg es auf denselben Knipser am nächsten Teil.'),
             ('Prinzessnaht', 'Eine lange, gebogene Naht von der Schulter oder vom Ausschnitt bis zum Saum. Sie formt das Kleid am Körper, ohne Abnäher.'),
             ('Futter', 'Ein zweites, dünneres Kleid, innen im ersten. Es versteckt alle Nähte.'), ('Besatz', 'Ein geformtes Stück, innen um den Ausschnitt genäht, für eine saubere Kante.'),
             ('Einlage', 'Ein dünner Stoff mit Kleber auf einer Seite. Aufgebügelt macht er die Besätze und die Ärmelsäume fest.'), ('Formband', 'Ein schmales Band mit Kleber auf einer Seite. An eine Kante gebügelt, dehnt sie sich nicht mehr.'),
             ('Nahtverdeckter Reißverschluss', 'Ein Reißverschluss mit nach innen gedrehten Zähnchen. Eingenäht sieht man nur den kleinen Schieber.'),
             ('Kräuseln', 'Viele kleine weiche Falten. Du nähst lange Stiche und ziehst am Faden, so passt eine lange Kante an eine kürzere.'),
             ('Ärmelkugel', 'Der runde obere Teil des Ärmels. Er wird ins Armloch genäht, die runde Öffnung des Kleids.'), ('Einknipsen', 'Kleine Schnitte in die Nahtzugabe, fast bis zur Naht, damit eine Rundung oder Ecke flach liegt.'),
             ('Zurückschneiden', 'Die Nahtzugabe schmaler schneiden, damit sie weniger aufträgt.'), ('Bügeln', 'Eisen aufsetzen, anheben, weitersetzen. Nicht schieben.'),
             ('Unterstoppen', 'Die Nahtzugabe nah an der Naht auf den Besatz nähen, damit er nicht nach außen rollt.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit Normalfuß, Reißverschlussfuß und Nahtverdeckt-Fuß.', 'Stoffschere, Papierschere, und eine kleine spitze Schere für die Knipser und die Ecken.',
             'Stecknadeln, ein Maßband, ein langes Lineal, und Schneiderkreide oder ein auswaschbarer Stift.', 'Ein Bügeleisen, ein Bügelbrett und ein Bügeltuch: Ein Baumwoll-Geschirrtuch geht.',
             'Ein Bügelkissen: ein festes rundes Kissen zum Bügeln gebogener Nähte. Ein fest gerolltes Handtuch geht auch.', 'Eine Handnähnadel, ein Nahttrenner, und ein Drucker und Klebeband für das PDF.']),
  print=dict(h='PDF drucken und kleben', lines=['Druck Seite 1 in 100 % oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: Es muss genau 5 cm groß sein.',
             'Wenn ja, druck die Seiten 2 bis 27 genauso. Die Seiten 6 bis 25 sind Bogen A (Teile 1, 2, 3, 4, 6 und 7), die Seiten 26 und 27 Bogen B (der Ärmel).',
             'Kleb jeden Bogen für sich. Leg seine Seiten wie in der Karte auf Seite 3. Ein Strich in der Karte ist eine leere Seite, die nicht gedruckt wird.',
             'Schneide die mit „cut here“ (hier schneiden) markierten Ränder genau an der dünnen Rahmenlinie ab. Leg diese Kante auf die Rahmenlinie der nächsten Seite, so dass die zwei Hälften jeder nummerierten Raute zusammenpassen, und kleb.',
             'Dann schneide die Teile an der durchgezogenen Außenlinie aus.']),
  fit=dict(h='Erst die Passform prüfen', lines=['Brust: 6 cm mehr als meine, und Taille: 4 cm mehr, wie im Original. Hüfte: 6 cm mehr als meine. Darunter stellt der Rock aus.',
           'Oberarm: 3 cm mehr als meiner, wie im Original. Die Ärmelkugel ist {cap} länger als das Armloch: Das ist der Puff.',
           'Länge: {skirt} von der Taille bis zum Saum, über dem Knie. Um sie zu ändern, ändere den Saum.',
           'Beim ersten Kleid: Näh ein Probekleid aus billigem Stoff, ohne Futter und Ärmel, den Reißverschluss nur gesteckt. Probier es an.'],
           tip='Prüf Brust, Ausschnitt und Länge. Nimm an den Prinzessnähten ein oder gib zu.'),
  fold=dict(h='Den Stoff falten', lines=['Wasch, trockne und bügle zuerst den Stoff und das Futter: Beim ersten Mal laufen sie ein.',
            'Leg den Stoff der Länge nach doppelt, Webkante auf Webkante, rechte Seite innen. Der Bruch ist jetzt auf der einen Seite, die zwei Webkanten auf der anderen.',
            'Die Teile 1 und 6 kommen mit ihrer FOLD-Kante genau an den Bruch. Dort nicht schneiden: Aufgeklappt ist jedes ein ganzes Teil.',
            'Jedes andere Teil wird einmal durch beide Lagen geschnitten. Das gibt sein Paar, ein linkes und ein rechtes.', 'Leg das Futter und die Einlage genauso.']),
  cut140=dict(h='Stoff 140 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
              '„Oben“ ist das Ende mit Ausschnitt und Schulter, beim Ärmel 5 die runde Kugel. Manche Teile liegen auf dem Kopf: Die Tabelle sagt, welche.',
              'Die Besätze 6 und 7 sind getönt. Alles feststecken, die Fadenlauf-Pfeile prüfen, dann schneiden.'],
              tip='Fadenlauf: Miss von beiden Enden des Pfeils bis zum Bruch. Beide Maße müssen gleich sein.'),
  cut150=dict(h='Stoff 150 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
              '„Oben“ ist das Ende mit Ausschnitt und Schulter, beim Ärmel die Kugel. Auch hier liegen manche Teile auf dem Kopf.',
              'Ein Druck mit Richtung braucht alle Teile gleich herum: Dann kauf {O}.']),
  lin140=dict(h='Futter 140 cm breit: wo jedes Teil liegt', lines=['Falte das Papier der Teile 1 bis 5 an den roten gepunkteten Linien um, oder zeichne sie bis dahin ab. Das Futter ist kürzer: oben unter den Besätzen, und am Saum.',
              'Leg das Futter doppelt wie den Stoff. 1 im Bruch, 2 bis 5 durch beide Lagen. Die Besätze 6 und 7 werden nicht aus Futter geschnitten.',
              'Doppelt gelegt ist es 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Miss wie beim Stoff.',
              'Ärmel 5 berührt den Bruch nur mit einer Ecke. Er liegt nicht im Bruch: Schneide rundherum.']),
  lin150=dict(h='Futter 150 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist es 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.',
              'Falte das Papier an den roten gepunkteten Linien um, wie bei 140 cm. 1 im Bruch, 2 bis 5 durch beide Lagen.',
              '„Oben“ ist das Ende mit Ausschnitt und Schulter, beim Ärmel die Kugel. Manche Teile liegen auf dem Kopf: Die Tabelle sagt, welche.',
              'Ärmel 5 berührt den Bruch nur mit einer Ecke: Schneide rundherum.']),
  inter=dict(h='Die Einlage: wo jedes Teil liegt', lines=['Leg sie doppelt wie den Stoff, Klebeseite innen: Die Klebeseite fühlt sich rau an oder glänzt.',
             'Teil 6 im Bruch, 7 durch beide Lagen. Der Streifen s, {s}, durch beide Lagen: einer für jeden Ärmelsaum.', 'Sie brauchen {L} der Länge: kauf {B}.',
             '„Oben“ ist bei 6 und 7 das Ende mit Ausschnitt und Schulter. Der Streifen kann beliebig herum liegen.']),
  mark=dict(h='Zuschneiden und markieren', lines=['Schneide an der durchgezogenen Linie durch beide Lagen, mit langen ruhigen Schnitten.', 'Schneide jeden Knipser 3 mm ein. Nicht tiefer. Zwei Knipser nebeneinander markieren die hintere Seite des Armlochs.',
            'Schneide das Futter genauso zu, an den roten gepunkteten Linien.', 'Lass das Papier an jedem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist. Leg das Futter auf einen eigenen Stapel.']),
  sew1=dict(h='Bevor du nähst', lines=['Stell einen Geradstich ein, Länge 2,5. Näh 1,5 cm von der Kante, in der hinteren Mitte 2 cm: Folg den Linien auf der Stichplatte.',
            'Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor, damit sie nicht aufgeht.',
            'Steck die Stecknadeln quer zur Nählinie, alle 10 cm. Zieh jede heraus, kurz bevor die Nadel der Maschine sie erreicht.',
            'Zuerst nähst du das Kleid, dann das Futter genauso, dann verbindest du beide am Ausschnitt.'],
            tip='Bügle jede Naht gleich nach dem Nähen, vor dem nächsten Schritt. Das macht den größten Unterschied.'),
  sew2=dict(h='Die Einlage', lines=['Leg den Besatz 6 mit der linken Seite nach oben. Leg Einlage 6 darauf, Kleber nach unten, die Kanten bündig.',
            'Bügeltuch drauf. An jeder Stelle 10 Sekunden drücken, nicht schieben.', 'Genauso mit den zwei 7.',
            'Leg jeden Ärmel 5 mit der linken Seite nach oben. Bügle einen Streifen s an die untere Kante, auf die Saumzugabe. Schneide die Enden bündig mit den Seiten des Ärmels ab.',
            'Lass alles flach abkühlen, bevor du es bewegst.']),
  sew3=dict(h='Das Formband', lines=['Formband verhindert, dass sich eine Kante beim Nähen dehnt. Es kommt auf die linke Seite, Kleber nach unten.',
            'Ausschnitt: Bügle es an die Ausschnittkante von 1, den zwei 2 und den zwei 4, über die Nählinie, 1,5 cm von der Kante.',
            'An jeder Ecke des eckigen Ausschnitts schneide das Band ab und fang ein neues Stück an, damit es flach liegt.',
            'Hintere Mitte: Bügle es an die Kante der hinteren Mitte beider 4, über die Nählinie, 2 cm von der Kante.']),
  sew4=dict(h='Der Rücken', lines=['Leg ein hinteres Seitenteil 3 auf eine hintere Mitte 4, rechts auf rechts. Die Kanten mit „joins 3“ und „joins 4“ (kommt an 3, an 4) gehören zusammen.',
            'Steck zuerst die Knipser, dann alle 5 cm. Die zwei Kanten sind verschieden gebogen: Das ist normal, steck sie flach aufeinander.',
            'Näh von oben bis zum Saum, 1,5 cm von der Kante.', 'Genauso mit der anderen 3 und 4.',
            'Bügle beide Nähte über dem Bügelkissen auseinander, damit die Rundung ihre Form behält.']),
  sew5=dict(h='Der Reißverschluss: erste Seite', lines=['Öffne den Reißverschluss. Bügle die Zähnchen von hinten mit lauwarmem Eisen flach, damit sie sich aufrollen.',
            'Leg eine 4 mit der rechten Seite nach oben. Leg eine Seite des Reißverschlusses mit der Vorderseite nach unten darauf, die Zähnchen auf der Nählinie, 2 cm von der Kante der hinteren Mitte.',
            'Die Zähnchen beginnen knapp unter der Nählinie des Ausschnitts und enden am Reißverschluss-Knipser. Feststecken.',
            'Mit dem Nahtverdeckt-Fuß direkt in der Rille neben den Zähnchen nähen, von oben bis zum Reißverschluss-Knipser.'],
            tip='Langsam nähen. Klettert der Fuß auf die Zähnchen, halt an, heb ihn an und fang dort neu an.'),
  sew6=dict(h='Der Reißverschluss: zweite Seite', lines=['Schließ den Reißverschluss. Markier auf dem freien Band, wo die Ausschnittkante der ersten 4 ist.',
            'Öffne ihn. Leg ihn mit der Vorderseite nach unten auf die rechte Seite der anderen 4, die Markierung bündig mit ihrer Ausschnittkante, die Zähnchen 2 cm von der Kante.',
            'Feststecken und genauso nähen, von oben bis zum Reißverschluss-Knipser.', 'Schließ den Reißverschluss. Die zwei Ausschnittkanten müssen bündig sein.']),
  sew7=dict(h='Die hintere Mitte schließen', lines=['Schließ den Reißverschluss und zieh sein loses Ende von der Naht weg.', 'Wechsel zum Reißverschlussfuß. Steck die zwei 4 unter dem Reißverschluss rechts auf rechts, die Kanten bündig.',
            'Näh von knapp über dem Ende der Reißverschlussnaht, ein wenig außen daneben, bis zum Saum, 2 cm von der Kante.',
            'Bügle die Naht auseinander. Von außen soll man keinen Reißverschluss sehen, nur den Schieber.']),
  sew8=dict(h='Das Vorderteil', lines=['Leg ein vorderes Seitenteil 2 auf die vordere Mitte 1, rechts auf rechts. Die Kanten mit „joins 1“ und „joins 2“ gehören zusammen.',
            'Fang an der Ecke des eckigen Ausschnitts an. Steck die Brust-Knipser aufeinander, dann alle 5 cm.',
            'Näh von der Ecke des Ausschnitts bis zum Saum, 1,5 cm von der Kante. Genauso mit der anderen 2 auf der anderen Seite der 1.',
            'Bügle die Nähte über dem Bügelkissen auseinander.', 'Knips die Zugabe an der Brust ein: kleine Schnitte, fast bis zur Naht, damit sie flach liegt. Nochmal bügeln.']),
  sew9=dict(h='Schultern und Seitennähte', lines=['Leg das Vorderteil rechts auf rechts auf den Rücken.', 'Steck jede Schulter von 2 auf die Schulter von 3 und 4, die Ausschnittkanten bündig. Nähen.',
            'Steck die Seitennähte, 2 auf 3, vom Armloch bis zum Saum. Nähen.', 'Bügle alle vier Nähte auseinander. Das Kleid ist jetzt ein Stück, an den Armlöchern offen.']),
  sew10=dict(h='Die Ärmel kräuseln', lines=['Stell den längsten Geradstich ein. Hier nicht vor und zurück nähen, und an jedem Ende 10 cm Faden lassen.',
             'Näh auf der rechten Seite von Ärmel 5 eine Reihe über die Kugel, zwischen den Knipsern, 1 cm von der Kante. Näh eine zweite Reihe daneben, 1,3 cm von der Kante.',
             'Noch nicht an den Fäden ziehen.', 'Falte den Ärmel rechts auf rechts, die Unterarmkanten bündig. Näh die Ärmelnaht 1,5 cm von der Kante und bügle sie auseinander.',
             'Wende ihn auf rechts. Genauso mit dem anderen Ärmel.']),
  sew11=dict(h='Die Ärmel einsetzen', lines=['Lass das Kleid links. Steck einen Ärmel, auf rechts gewendet, ins Armloch: Jetzt liegen die rechten Seiten aufeinander.',
             'Steck den Knipser oben an der Kugel auf die Schulternaht, die anderen Knipser auf ihre. Der Doppelknipser ist hinten.',
             'Zieh vorsichtig an den zwei Unterfäden der Kräuselreihen, bis die Kugel ins Armloch passt. Verteil die Kräuselung gleichmäßig und steck alle 2 cm.',
             'Näh rundherum, 1,5 cm von der Kante, mit dem Ärmel oben, langsam über die Kräuselung. Dann der andere Ärmel.', 'Zieh die Kräuselstiche heraus, die man von außen sieht.']),
  sew12=dict(h='Das Futter', lines=['Näh das Futter wie das Kleid: 4 an 3, 2 an 1, die Schultern und die Seitennähte. Näh 1,5 cm von der Kante und bügle jede Naht auseinander.',
             'Im Futter kein Reißverschluss. Näh seine hintere Mitte nur unter dem Reißverschluss-Knipser, 2 cm von der Kante. Darüber bleibt sie offen.',
             'Mach die Futterärmel wie die Ärmel des Kleids: Kugel kräuseln, Ärmelnaht nähen, einsetzen.', 'Lass das Futter links.']),
  sew13=dict(h='Die Besätze', lines=['Leg jede 7 an den Schultern rechts auf rechts auf die 6. Näh 1,5 cm von der Kante und bügle auseinander. Jetzt ist es ein Besatz rund um den Ausschnitt, in der hinteren Mitte offen.',
             'Leg ihn rechts auf rechts auf die Oberkante des Futters: die Kante mit „to the lining“ (ans Futter) auf das Futter. Alle 5 cm stecken.',
             'Näh 1,5 cm von der Kante.', 'Bügle die Naht zum Futter.']),
  sew14=dict(h='Den Ausschnitt nähen', lines=['Wende das Kleid auf rechts. Zieh das Futter darüber, rechts auf rechts: Der Besatz liegt auf dem Ausschnitt des Kleids.',
             'Steck die Kanten der hinteren Mitte von Besatz und Futter auf das Reißverschlussband, über die Reißverschlussnaht.',
             'Näh sie mit dem Reißverschlussfuß ans Band, vom Ausschnitt bis zum Reißverschluss-Knipser. Auf beiden Seiten.',
             'Steck rund um den Ausschnitt, Schulternaht auf Schulternaht. Näh rundherum, 1,5 cm von der Kante. An jeder Ecke des Quadrats: Nadel unten, Fuß heben, drehen, weiternähen.']),
  sew15=dict(h='Einknipsen, zurückschneiden, wenden', lines=['Knips jede Ecke des eckigen Ausschnitts schräg ein, fast bis zur Naht. Die Stiche nicht schneiden.',
             'Schneide die Zugabe am Ausschnitt auf etwa 7 mm zurück, und die Ecken oben am Reißverschluss ab.',
             'Wende das Futter nach innen. Drück die Ecken vorsichtig mit einer stumpfen Spitze heraus.', 'Bügle den Ausschnitt, die Naht genau an der Kante.']),
  sew16=dict(h='Den Besatz unterstoppen', lines=['Klapp den Besatz wieder auf und bügle beide Nahtzugaben zu ihm hin.',
             'Näh von der rechten Seite des Besatzes durch Besatz und Zugaben, 3 mm neben der Naht.',
             'Näh so weit rundherum wie möglich. In die Ecken kommst du nicht: Hör kurz davor auf.', 'Klapp den Besatz wieder nach innen und bügle. Jetzt rollt er nicht mehr heraus.']),
  sew17=dict(h='Der Saum des Kleids', lines=['Probier das Kleid mit geschlossenem Reißverschluss an und prüf die Länge im Spiegel.', 'Schlag den Saum 4 cm zur linken Seite um und bügle. Feststecken.',
             'Näh ihn von Hand mit kleinen Stichen: Fass nur ein, zwei Fäden des Kleids, damit außen nichts zu sehen ist.', 'Halt das Futter beim Nähen aus dem Weg.']),
  sew18=dict(h='Der Saum des Futters', lines=['Das Futter hängt frei: Am Saum wird es nicht ans Kleid genäht.', 'Schlag seine Kante 1 cm zur linken Seite um und bügle. Noch einmal 1 cm umschlagen, bügeln und stecken.',
             'Näh knapp an der inneren Bruchkante.', 'Es endet 2,5 cm über dem Saum des Kleids, so sieht man es nie.']),
  sew19=dict(h='Die Ärmelsäume', lines=['Schlag den Ärmelsaum 3 cm zur linken Seite um und bügle. Die Einlage macht ihn schön fest.', 'Schlag die Kante des Futterärmels 1 cm nach innen um.',
             'Leg diesen Bruch auf die Saumzugabe des Ärmels und steck ihn fest.', 'Näh ihn dort von Hand mit kleinen Stichen an. Dann der andere Ärmel.', 'Bügle das ganze Kleid. Fertig!']))}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t['lines']])

def cover(t):
    real = G.embed('youtube', V1_ID, t['h'])
    return G.cover(t, dress_svg(t['h'], 'cov', True), real, a_(V1, t['who']), LEVEL, t['level'])

def where(sid, key, t, faced=(), **k):
    lt = LT[key]
    w = dict(W, buy=W['buy'].format(x=mm(B[key])), half=(W['half'][0].format(w=fmt(lt['width'], 0)), W['half'][1]))
    return G.where_slide(sid, dict(fill(t, **k), _lt=lt), G.lay_svg(lt, t['h'], w, faced))

def slides():
    t = X; p = t['pdf']; f = t['fabric']; ps = t['pieces']; lk = t['credit']['links']; st = NUM['strip']
    buy = {'fabric': (B['fabric140'], B['fabric150']), 'oneway': (B['oneway140'], B['oneway150'])}
    extra = [(a, b.format(l140=mm(B['lining140']), l150=mm(B['lining150']), i=mm(B['interfacing90']), tape=mm(NUM['tape']))) for a, b in f['extra']]
    pdf = table('pdf', p, p['cols'], [[f'<a href="{up}{PDF}" download>{p["name"]}</a>', str(NUM['pages']), p['pieces'], f'{mm(B["fabric140"])} / {mm(B["fabric150"])}, ' + p['lining'].format(l=mm(B['lining140']))]])
    prow = [(str(i + 1), n, c, G.size(SHAPES[str(i + 1)])) for i, (n, c) in enumerate(zip(ps['names'], ps['cut']))]
    pic = lambda sid: {'fuse': fuse_svg, 'dress': dress_svg}[PICS[sid]](t[sid]['h']) if sid in PICS else None
    sew = [slide(s_, t[s_], pic(s_)) for s_ in IDS if s_.startswith('sew')]
    return [cover(t['cover']), G.fabric_slide('fabric', f, f['rows'], buy, extra),
            slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), v1=a_(V1, lk[1]), v2=a_(V2, lk[2]))), pdf,
            slide('look', fill(t['look'], nw=cm(NUM['neck_w']), hem=cm(NUM['hem'])), dress_svg(t['look']['h'])),
            G.pieces_slide('pieces', ps, prow, pieces_svg(ps['h'])),
            G.words_slide('words', t['words']), slide('tools', t['tools']), slide('print', t['print']),
            slide('fit', fill(t['fit'], cap=cm(NUM['cap_extra']), skirt=cm(NUM['skirt']))),
            slide('fold', t['fold'], C.fold_svg()),
            where('cut140', LAY[0], t['cut140'], ('6', '7'), L=LEN_(LAY[0]), B=mm(B[LAY[0]])),
            where('cut150', LAY[1], t['cut150'], ('6', '7'), L=LEN_(LAY[1]), B=mm(B[LAY[1]]), O=mm(B['oneway150'])),
            where('lin140', 'lining140', t['lin140'], L=LEN_('lining140'), B=mm(B['lining140'])),
            where('lin150', 'lining150', t['lin150'], L=LEN_('lining150'), B=mm(B['lining150'])),
            where('inter', 'interfacing90', t['inter'], s=f'{fmt(st[0], 0)} × {fmt(st[1], 0)} cm', L=LEN_('interfacing90'), B=mm(B['interfacing90'])),
            slide('mark', t['mark'])] + sew

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.lays svg.lay{max-height:calc(100dvh - 470px)}
@media(max-width:820px){#inter svg.lay{min-width:0;max-width:360px}}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': (f'Pattern and guide · level {LEVEL} of 5 · reads aloud', 'Chantelle dress', 'My pattern in my size for an A-line dress with a square neck, princess seams, puff sleeves and a full lining, drafted from Dressmaking Amóre’s videos. The fabric, where each piece goes, and every step for a beginner.', 'Open the guide', 'Dress (PDF)'),
         'it': (f'Cartamodello e guida · livello {LEVEL} su 5 · si legge ad alta voce', 'Vestito Chantelle', 'Il mio cartamodello nella mia taglia per un vestito svasato con scollo quadrato, tagli princesse, maniche a sbuffo e fodera completa, ricavato dai video di Dressmaking Amóre. La stoffa, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', 'Vestito (PDF)'),
         'de': (f'Schnitt und Anleitung · Stufe {LEVEL} von 5 · liest sich vor', 'Chantelle-Kleid', 'Mein Schnitt in meiner Größe für ein ausgestelltes Kleid mit eckigem Ausschnitt, Prinzessnähten, Puffärmeln und ganzem Futter, nach den Videos von Dressmaking Amóre. Der Stoff, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', 'Kleid (PDF)')}[lang]
    u = f'{up_}chantelle/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo chantelle" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("youtube", V1_ID, "Dressmaking Amóre", lang, "50% 50%")}{dress_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a><a href="{up_}chantelle/{PDF}" download>{T[4]}</a></p></div></li>')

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
    d = os.path.join(OUT, 'chantelle', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('chantelle', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
