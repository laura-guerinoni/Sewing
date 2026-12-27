"""The Gabbie jacket and the Jennie skirt in my size: the two PDFs of my pattern, the fabric to buy, how to fold and cut, and how to sew.
Builds gabbie/ in one language: GUIDE_LANG=en|it|de python3 gabbie.py <site folder>
The homepage card comes from card(), called by home.py.

Both are designs by Dressmaking Amóre, who sells the patterns. Mine were drafted in my size from her two videos.
gabbie/gabbie_site.json holds what the pictures need: the two garments, the pieces with their named edges, the pieces of
the PDFs' sheets, the fabric layouts a program found, and the garment numbers the text quotes. It holds no measurements.
The pattern scripts and my measurements stay private: when the pattern changes, the two PDFs in gabbie/ and that file are
copied in again. The pieces are numbered across both garments: jacket 1 to 5, skirt 6 to 11."""
import os, sys, re, html, json, math
import cutting as C
from cutting import esc, fmt, pth, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'gabbie', 'gabbie_site.json'))); NUM = D['nums']; B = NUM['buy']; PC = D['pieces']
URL = 'https://laura-guerinoni.github.io/Sewing/gabbie/'
PDF = ('gabbie-jacket-my-size.pdf', 'jennie-skirt-my-size.pdf')          # in gabbie/, made by the private pattern script
SHOP, ETSY = 'https://dressmakingamore.com/products/gabbiepattern', 'https://www.etsy.com/listing/1875561674'
V1, V2 = 'https://www.youtube.com/watch?v=_cR_8Yp6JNU', 'https://www.youtube.com/watch?v=qPYRFKWhl5o'
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE, LIN, VLI = '#2a1518', '#fffaf0', '#e9c6cc', '#a5545d', '#ead2d4', '#7c1220', '#fff4ea', '#8a5a60', '#f3e3cf', '#fffdf9', '#efe3b8'
W = {'en': dict(front='Front', back='Back', sel='selvedges, one on top of the other', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half'), zip='zip ends', lin='lining'),
     'it': dict(front='Davanti', back='Dietro', sel='cimose, una sull’altra', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà'), zip='fine zip', lin='fodera'),
     'de': dict(front='Vorn', back='Hinten', sel='Webkanten, aufeinander', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'), zip='Ende RV', lin='Futter')}[L]
mm = lambda v: f'{fmt(v, 1)} m'
cm = lambda v: f'{fmt(v, 0 if abs(v - round(v)) < .05 else 1)} cm'
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
TOP = 3.0                                                                # the skirt hem is topstitched this far above the fold

# ---------- pictures, in cm
def badge(x, y, k, r=3.2):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{RED}"/>' + txt(x, y + .1, str(k), r * (1.3 if len(str(k)) == 1 else 1.0), CREAM)

def split_views(V, cut_x):
    "the front view's lines and texts, then the back's"
    f = [l for l in V['lines'] if max(q[0] for q in l['p']) < cut_x]; b = [l for l in V['lines'] if l not in f]
    return (f, [t for t in V['texts'] if t['x'] < cut_x]), (b, [t for t in V['texts'] if t['x'] >= cut_x])

def view_body(lines, texts, dx=0, dy=0, nums=True, fill=ROSE):
    o = []; T = lambda P: [(q[0] + dx, q[1] + dy) for q in P]
    for l in lines:
        w = l['w']
        if l['fill']: o.append(poly(T(l['p']), fill, INK, .45))
        elif w >= 1.2: o.append(line(T(l['p']), INK, 1.0))                   # the zip
        elif l.get('dash'): o.append(line(T(l['p']), ROSE2, .35, '1.2 .9'))  # the hem, topstitched
        elif w >= .6: o.append(line(T(l['p']), ROSE2, .45))                  # the front edges
        else: o.append(line(T(l['p']), ROSE2, .4 if w > .4 else .3))        # seams
    for t in texts:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'] + dx, t['y'] + dy + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.6, RED))
        elif nums: o.append(txt(t['x'] + dx, t['y'] + dy, t['t'], 3.4, INK))
    return ''.join(o)

def views_svg(which, label, cls='pic'):
    "the jacket or the skirt, front and back, as page 2 of its PDF draws it"
    V = D[which]; body = view_body(V['lines'], V['texts'])
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', body, label, cls)

def outfit_svg(label, cls='pic'):
    "the jacket over the skirt, from the front"
    (jl, _), _ = split_views(D['jacket'], 78); (sl, _), _ = split_views(D['skirt'], 68)
    hy = max(q[1] for q in jl[0]['p']); jc = (min(q[0] for q in jl[0]['p']) + max(q[0] for q in jl[0]['p'])) / 2
    sc = (min(q[0] for q in sl[0]['p']) + max(q[0] for q in sl[0]['p'])) / 2
    o = view_body(sl, [], jc - sc, hy - 1.0, False, FACE) + view_body(jl, [], 0, 0, False)
    x0, x1 = min(q[0] for l in jl for q in l['p']) - 1, max(q[0] for l in jl for q in l['p']) + 1
    y1 = max(q[1] for l in sl for q in l['p']) + hy
    return svg(f'{x0:.1f} -2 {x1 - x0:.1f} {y1 + 3:.1f}', o, label, cls)

def pieces_svg(names, label):
    "the PDF's sheets side by side, as it lays them"
    o = []; ox = 0; hmax = 0
    for n in names:
        sh = D['sheets'][n]
        for g in sh:
            T = lambda q: (q[0] + ox, q[1]); o.append(poly([T(q) for q in g['cut']], VLI if g['k'] in ('10', '11') else PAP, INK, .3))
            for e in g['fold']: o.append(line([T(q) for q in e], RED, .7, '2.4 1.2'))
            for c in g['lines']: o.append(line([T(q) for q in c], RED, .5, '1.2 .9'))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.6))
            hmax = max(hmax, max(q[1] for q in g['cut']))
        ox += max(q[0] for g in sh for q in g['cut']) + 5
    return svg(f'-1 -1 {ox - 3:.1f} {hmax + 2:.1f}', ''.join(o), label)

def lay_svg(key, label, cls='lay'):
    "the fabric folded in two, its length along the picture: the selvedges above, the fold below, the length and the width measured"
    lt = D['layouts'][key]; Fw, Ln = lt['folded'], lt['length']; m, y0 = 4, 10; T = lambda q: (q[1] + m, Fw - q[0] + y0)
    o = [f'<rect x="{m}" y="{y0}" width="{Ln:.1f}" height="{Fw}" fill="{FAB}"/>', line([(m, y0), (m + Ln, y0)], MUTE, .6), line([(m, y0 + Fw), (m + Ln, y0 + Fw)], RED, .9, '2.4 1.2'),
         txt(m + 1, y0 - 3.2, W['sel'], 4.2, MUTE, 600, 'start'), txt(m + 1, y0 + Fw + 3.4, W['fold'], 4.2, RED, 700, 'start')]
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; o.append(poly(Q, FACE if key.startswith('suit') and p_['k'] in ('6', '7', '8', '9') else PAP, INK, .3))
        a, b = T(p_['grain'][0]), T(p_['grain'][1]); o.append(C.arrow(a, b, .3, 1.4, MUTE))
        if p_['k'] != 's': c = T(p_['c']); o.append(badge(c[0], c[1], p_['k'], 3.6 if Fw > 50 else 3.0))
    yb = y0 + Fw + 9; o.append(C.arrow((m, yb), (m + Ln, yb), .5, 2.2, RED))
    for x in (m, m + Ln): o.append(line([(x, yb - 3), (x, yb + 3)], RED, .4))
    o.append(txt(m + Ln / 2, yb + 5, f'{fmt(Ln / 100, 2)} m {W["long"]}', 5, RED) + txt(m + Ln / 2, yb + 10.5, W['buy'].format(x=mm(B[key])), 4.2, RED, 600))
    xr = m + Ln + 5; o.append(C.arrow((xr, y0), (xr, y0 + Fw), .5, 2.2, RED))
    for y in (y0, y0 + Fw): o.append(line([(xr - 3, y), (xr + 3, y)], RED, .4))
    a_, b_ = W['half']; a_ = a_.format(w=fmt(lt['width'], 0))
    o.append(txt(xr + 3, y0 + Fw / 2 - 5, f'{fmt(Fw, 0)} cm', 5, RED, 700, 'start') + txt(xr + 3, y0 + Fw / 2 + .5, a_, 3.8, RED, 600, 'start') + txt(xr + 3, y0 + Fw / 2 + 5, b_, 3.8, RED, 600, 'start'))
    wr = 3 + max(len(f'{fmt(Fw, 0)} cm') * 5, len(a_) * 3.8, len(b_) * 3.8) * .56
    return svg(f'0 0 {math.ceil(xr + wr + 2)} {Fw + y0 + 27}', ''.join(o), label, cls)

def step_svg(rows, label):
    """the pieces a sewing step names, each with its number, and the seams it sews in red.
    rows: lists of (piece, how, edges): how has m (mirrored), o (opened out on its fold), l (lining), i (interfacing), z (the zip)"""
    o = []; y = 0; wmax = 0
    for row in rows:
        items = []
        for k, how, hl in row:
            pc = PC[k]; ring = pc['lining'] if 'l' in how and pc['lining'] else pc['cut']
            x0 = min(q[0] for q in ring)
            if 'o' in how: fs = [lambda q: (q[0], q[1]), lambda q, x0=x0: (2 * x0 - q[0], q[1])]
            elif 'm' in how: fs = [lambda q: (-q[0], q[1])]
            else: fs = [lambda q: (q[0], q[1])]
            Q = [f(q) for f in fs for q in ring]; items.append((k, how, hl, pc, ring, fs, min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)))
        hrow = max(it[9] - it[8] for it in items); x = 0
        for k, how, hl, pc, ring, fs, a0, a1, b0, b1 in items:
            dx, dy = x - a0, y - b0; T = lambda q, f: (f(q)[0] + dx, f(q)[1] + dy)
            fill = LIN if 'l' in how else VLI if 'i' in how or k in ('10', '11') else FAB
            for f in fs: o.append(poly([T(q, f) for q in ring], fill, INK if 'l' not in how else MUTE, .35))
            if 'l' in how: o[-len(fs):] = [s.replace('stroke-width="0.35"', 'stroke-width="0.35" stroke-dasharray="1.6 1"') for s in o[-len(fs):]]
            if 'o' in how:
                fx = x0 + dx; o.append(line([(fx, min(q[1] for q in ring) + dy - .5), (fx, max(q[1] for q in ring) + dy + .5)], MUTE, .4, '1.6 1'))
            ylo = max(q[1] for q in ring) + .01                         # a lining is shorter: its seams stop at its hem
            for e in pc['edges']:
                if e['l'] in hl:
                    for f in fs: o.append(line([T(q, f) for q in e['p'] if q[1] <= ylo], RED, 1.1))
            if 'z' in how:                                             # the zip, from the waist down to its notch
                cbe = next(e['p'] for e in pc['edges'] if e['l'] == 'cb'); zn = min(pc['notches'], key=lambda q: q[0])
                zp = [q for q in cbe if q[1] <= zn[1] + .01]
                for f in fs:
                    Z = [T(q, f) for q in zp] + [T(zn, f)]; o.append(line(sorted(Z, key=lambda q: q[1]), INK, 1.6))
                    q = T(zn, f); o.append(line([(q[0] - 2, q[1]), (q[0] + 2, q[1])], INK, .6))
            lx, ly = pc['label']
            if 'o' in how: c = (x0 + dx, ly + dy + 4)
            else: c = T((lx, ly + 3), fs[0])
            o.append(badge(c[0], c[1], k, 3.4))
            x += a1 - a0 + 6
        wmax = max(wmax, x - 6); y += hrow + 6
    return svg(f'-2 -2 {wmax + 4:.1f} {y - 6 + 4:.1f}', ''.join(o), label)

# ---------- the words
IDS = ['start', 'credit', 'pdf', 'look', 'skirt', 'pieces', 'spieces', 'fit', 'buy', 'fold', 'cutj', 'linj', 'cuts', 'lins', 'inter', 'both'] + [f'j{i}' for i in range(1, 11)] + [f's{i}' for i in range(1, 7)]
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Gabbie jacket and Jennie skirt in my size', desc='My own patterns for a short lined jacket with a round neck and a short A-line skirt, drafted from Dressmaking Amóre’s videos: the PDFs, the fabric to buy, how to fold and cut, and how to sew. It reads itself aloud.',
  cover=dict(h='Gabbie jacket and Jennie skirt', lead='A short lined jacket and a short A-line skirt. My own patterns in my size, drafted from Dressmaking Amóre’s videos.', how='Use Next and Back, or the arrow keys. Listen reads the page aloud.'),
  credit=dict(h='Where they come from', lines=['The Gabbie jacket and the Jennie skirt are designs by Dressmaking Amóre. She sells the patterns in every size, with her own instructions: the jacket in {shop}, the skirt in {etsy}.',
              'Her videos show the pieces and how she sews them: {v1} and {v2}.',
              'This guide and my PDFs are not her patterns. I drafted the shapes in my size from what the videos show: the pieces, the seams, the lining and how it is sewn. The drawings and the words are my own.'],
              tip='For another size, or her full instructions, buy her patterns.', links=('her shop', 'her Etsy shop', 'the jacket on YouTube', 'the skirt on YouTube')),
  pdf=dict(h='The PDFs', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance and the hems included. Print page 1 first and check its 5 cm square. Tap a name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], names=('Gabbie jacket', 'Jennie skirt'), pieces=('1 to 5, and the lining from the same pieces', '6 to 11, and the lining from 6 and 7'), lining='and {l} of lining',
           tip='The pieces are numbered across both PDFs: 1 to 5 for the jacket, 6 to 11 for the skirt. So a number always means one piece, even when you cut both from one fabric. Page 3 of each PDF shows where its pages go, page 4 how to fold the fabric.'),
  look=dict(h='The jacket', lines=['A short, straight jacket that ends {aw} above the waist. The fronts meet edge to edge, with no buttons.',
            'At the front a princess seam runs from the armhole over the bust: 1 is the front, 2 the side front. The back, 3, is in two halves with a seam down the middle.',
            'The sleeve is in two pieces, 4 on top and 5 underneath, so it bends at the elbow like an arm. Thin shoulder pads hold the shoulder.',
            'Inside, a lining made of the same pieces. It is sewn to the jacket all round, so no edge shows.']),
  skirt=dict(h='The skirt', lines=['A short A-line skirt, {len} long from the waist. It has no darts: the shape is in the curve of the waist and the side seams.',
             '6 is the front, cut on the fold. 7 is the back, in two halves with an invisible zip in the middle.',
             'The waist is finished with facings, 8 and 9. The lining hangs from them.',
             'The hem is turned up {hem} and stitched from the outside, {tp} above the edge.']),
  pieces=dict(h='The jacket pieces', lines=['Sheet A: 1 front, 2 side front, 3 back. Sheet B: 4 upper sleeve, 5 under sleeve.',
              'Each one is cut twice, a left and a right: none goes on the fold of the fabric.',
              'The lining is the same five pieces, cut short at the hem on the dotted red line. The back lining is cut on the fold.']),
  spieces=dict(h='The skirt pieces', lines=['Sheet C: 6 front, on the fold, and 7 back, cut twice.',
               'Sheet D: the facings, 8 on the fold and 9 cut twice. 10 and 11 are bands for the hem, cut in interfacing only.',
               'The lining is the part of 6 and 7 between the two dotted red lines: under the facing at the top, and shorter at the hem.']),
  fit=dict(h='How they fit', lines=['Jacket: {eb} more than my bust, room for a top underneath. It hangs straight from the bust, with no waist.',
           'Sleeve: {se} more than my upper arm. The cap is {ce} longer than the armhole: it is eased in smooth, not gathered.',
           'Shoulders: raised {pad} for thin pads. The back shoulder is {be} longer than the front: ease it in, it gives room over the shoulder blade.',
           'Skirt: {we} more than my waist, so it sits on the waist, and {he} more than my hips: it skims them. It ends at mid-thigh.'],
           tip='Sew a test of each in cheap fabric first, without lining. Pin the shoulder pads into the jacket and the zip into the skirt. Check the bust, the shoulders, the sleeve length with the arm bent, the waist and the lengths.'),
  buy=dict(h='What to buy', lines=['Jacket: {j} of fabric, 140 or 150 cm wide, and {jl} of lining. A tweed, a bouclé or a medium wool; lining in viscose, cupro or acetate.',
           'Skirt: {s} of fabric and {sl} of lining, in cotton voile or viscose. Woven fusible interfacing 90 cm wide: {si}.',
           'Both from one fabric: {b} of fabric 140 cm wide, instead of {js}.',
           'Jacket: thin shoulder pads for set-in sleeves, about 1 cm thick, and 2 strips of 3 × {strip} of soft interfacing or thin wadding for the sleeve heads. Skirt: an invisible zip of {zl} and an invisible zip foot. Fusible stay tape 1 to 1.5 cm wide: {tj} for the jacket, {tk} for the skirt.'],
           tip='Each amount is the shortest layout found on fabric folded in two, and 10% more for washing and for straightening the ends.'),
  fold=dict(h='Fold the fabric', lines=['Fold it in two lengthways, selvedge on selvedge, right side inside. Fold the lining and the interfacing the same way.',
            'Skirt pieces 6 and 8 go on the fold, and 10 in the interfacing: lay their FOLD edge exactly on it and don’t cut along it. Open them out: each is one whole piece.',
            'Every other piece is cut once through both layers. That gives its pair, a left and a right.',
            'Keep every grain arrow parallel to the fold: measure from both ends of the arrow to the fold, the two must be the same.']),
  cutj=dict(h='Jacket: the fabric', lines=['Folded, fabric 140 cm wide is 70 cm wide. The five jacket pieces take {L} of its length: buy {B}. On 150 cm it is the same.',
            'No piece lies on the fold: each is cut through both layers. The small arrows are the grain.']),
  linj=dict(h='Jacket: the lining', lines=['Fold the paper of each piece back on its dotted line, or trace it down to the line: the lining is a little shorter.',
            'Lining piece 3 goes on the fold, with its centre back edge, the cut line, on the fold. The back lining is then one piece with 3 cm extra in the middle: a pleat that gives room to move.',
            'The pieces take {L}: buy {B}.']),
  cuts=dict(h='Skirt: the fabric', lines=['Pieces 6 and 8 lie on the fold, 7 and 9 go through both layers.', 'They take {L} of fabric 140 cm wide: buy {B}. On 150 cm it is the same.']),
  lins=dict(h='Skirt: the lining', lines=['The lining is the part of 6 and 7 between the two dotted lines. Fold the paper back on them, or trace it.', '6 on the fold, 7 through both layers. It takes {L}: buy {B}.']),
  inter=dict(h='Skirt: the interfacing', lines=['8 and 10 on the fold, 9 and 11 through both layers.', 'And two strips of {zs}, one for each side of the zip.', 'Fuse each piece to the wrong side of the fabric, under a pressing cloth.']),
  both=dict(h='Both from one fabric', lines=['Jacket and skirt together take {L} of fabric 140 cm wide: buy {B}.', 'The fold is the same: 6 and 8 on it, every other piece through both layers.', 'The skirt pieces are the darker ones.']),
  j1=dict(h='Jacket: before you sew', lines=['Serge or zigzag every edge of the fabric pieces: tweed frays a lot.', 'Press stay tape along the neck of 1 and 3, and down the front edge of 1, over the sewing line. It keeps them from stretching.', 'Snip every notch 3 mm into the allowance.']),
  j2=dict(h='The fronts', lines=['Sew 2 to 1 along the princess seam, matching the bust notch.', 'Clip the allowance on the curve and press the seam open over a tailor’s ham.']),
  j3=dict(h='The back', lines=['Sew the two 3s together along the centre back.', 'Press the seam open.']),
  j4=dict(h='Shoulders and sides', lines=['Sew the shoulders, 3 to 1. The back is {be} longer: ease it onto the front without tucks.', 'Sew the side seams, 3 to 2.', 'Press them open.']),
  j5=dict(h='The sleeves', lines=['Sew 4 to 5 along the front seam and along the back seam, matching the elbow notches.', 'The back seam of 4 is a little longer: ease it in around the elbow. That lets the sleeve bend.', 'Press the seams open.']),
  j6=dict(h='Set the sleeves in', lines=['Sew two rows of long stitches on the cap of 4, between the notches.', 'Pin the sleeve into the armhole: the top notch on the shoulder seam, the single notch on the front, the double notch on the back of 3, and the notch under 5 on the side seam.', 'Pull the threads until the cap fits, smooth and without tucks, and sew.']),
  j7=dict(h='Sleeve heads and shoulder pads', lines=['Fold each strip in two lengthways. Sew it into the top of the cap, on the sleeve side, along the seam. It fills out the cap.', 'Pin each shoulder pad inside: its middle on the shoulder seam of 1 and 3, its edge 1 cm past the armhole seam.', 'Sew it to the seam allowances by hand, loosely.']),
  j8=dict(h='The lining', lines=['Sew the lining pieces like the jacket.', 'Lining 3 is one piece: fold the extra width in the middle into a pleat and tack it at the neck.', 'Leave 15 cm open in the back seam of one lining sleeve, 4 to 5: you turn the jacket through it at the end.']),
  j9=dict(h='Front edges and neck', lines=['Lay the lining on the jacket, right sides together.', 'Sew up one front edge of 1, round the neck of 1 and 3, and down the other front edge.', 'Trim, clip the curve and turn. Press so the lining doesn’t show from the outside.']),
  j10=dict(h='Jacket: the hems', lines=['Sleeves, 4 and 5: turn up {hj} and press. Reach in between the jacket and the lining, pull each lining sleeve down to its sleeve’s hem edge, right sides together and without twisting it, and sew round.',
           'Body, 1, 2 and 3: turn up {hj} and press. Sew the lining’s lower edge to the hem’s edge, from one front edge to the other.',
           'Turn the jacket out through the gap and sew the gap closed. Sew the hems to the jacket loosely by hand, and press. The lining is a little longer: it makes a soft fold above each hem.']),
  s1=dict(h='Skirt: before you sew', lines=['Fuse interfacing to the whole of 8 and 9.', 'Fuse the bands 10 and 11 to the wrong side of 6 and 7, along the hem edge, and a strip down the centre back of each 7, where the zip goes.',
          'Press stay tape along the waist of 6 and 7, over the sewing line. Serge or zigzag the edges of every fabric piece.']),
  s2=dict(h='The zip', lines=['Sew the invisible zip to the centre back of the two 7s, {cb} from the edge: from just below the waist sewing line down to the zip notch.', 'Close the zip and sew the centre back below it. Press it open.']),
  s3=dict(h='The side seams', lines=['Sew 6 to the two 7s at the sides, matching the hip notches.', 'Press the seams open.']),
  s4=dict(h='Facings and lining', lines=['Sew 8 to the two 9s at the sides. Press open.', 'Sew the lining’s side seams, and its centre back only below the zip notch.', 'Sew the top edge of the lining to the lower edge of the facings, right sides together. Press the seam towards the lining.']),
  s5=dict(h='The waist', lines=['Lay the facing, with the lining, on the skirt, right sides together, side seams on side seams.', 'At each end, sew the centre back of 9 and of the lining to the zip tape, {cb} from the edge, down to the zip notch. Then sew all round the waist.',
          'Trim, clip the curve, turn the facing in and understitch it. From the outside, stitch in the ditch of the side seams to hold it.']),
  s6=dict(h='Skirt: the hems', lines=['Turn up {hs} on 6 and 7 and press. Topstitch from the outside, {tp} above the folded edge.', 'Lining: turn its edge under 1 cm twice and sew it. It ends 2.5 cm above the skirt.', 'Join the lining to the side seams near the hem with thread chains 2 cm long.'])),
 'it': dict(title='Giacca Gabbie e gonna Jennie nella mia taglia', desc='I miei cartamodelli per una giacca corta foderata con lo scollo rotondo e una gonna corta svasata, ricavati dai video di Dressmaking Amóre: i PDF, la stoffa da comprare, come piegare e tagliare, e come cucire. Si legge ad alta voce.',
  cover=dict(h='Giacca Gabbie e gonna Jennie', lead='Una giacca corta foderata e una gonna corta svasata. I miei cartamodelli nella mia taglia, ricavati dai video di Dressmaking Amóre.', how='Usa Avanti e Indietro, oppure le frecce della tastiera. Ascolta legge la pagina ad alta voce.'),
  credit=dict(h='Da dove vengono', lines=['La giacca Gabbie e la gonna Jennie sono modelli di Dressmaking Amóre. Lei vende i cartamodelli in tutte le taglie, con le sue istruzioni: la giacca nel {shop}, la gonna nel {etsy}.',
              'I suoi video mostrano i pezzi e come li cuce: {v1} e {v2}.',
              'Questa guida e i miei PDF non sono i suoi cartamodelli. Ho disegnato le forme nella mia taglia da quello che mostrano i video: i pezzi, le cuciture, la fodera e come si cuce. I disegni e le parole sono miei.'],
              tip='Per un’altra taglia, o per le sue istruzioni complete, compra i suoi cartamodelli.', links=('suo negozio', 'suo negozio Etsy', 'la giacca su YouTube', 'la gonna su YouTube')),
  pdf=dict(h='I PDF', lead='A grandezza naturale su fogli A4, solo nero, con il margine di cucitura di 1,5 cm e gli orli già compresi. Stampa prima la pagina 1 e controlla il suo quadrato di 5 cm. Tocca un nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], names=('Giacca Gabbie', 'Gonna Jennie'), pieces=('da 1 a 5, e la fodera dagli stessi pezzi', 'da 6 a 11, e la fodera da 6 e 7'), lining='e {l} di fodera',
           tip='I pezzi sono numerati di seguito nei due PDF: da 1 a 5 la giacca, da 6 a 11 la gonna. Così un numero indica sempre un solo pezzo, anche se tagli tutte e due dalla stessa stoffa. La pagina 3 di ogni PDF mostra dove vanno le sue pagine, la pagina 4 come piegare la stoffa.'),
  look=dict(h='La giacca', lines=['Una giacca corta e dritta che finisce {aw} sopra la vita. I davanti si incontrano bordo a bordo, senza bottoni.',
            'Davanti un taglio princesse va dal giro manica sopra il seno: 1 è il davanti, 2 il fianco davanti. Il dietro, 3, è in due metà con una cucitura al centro.',
            'La manica è in due pezzi, 4 sopra e 5 sotto, così si piega al gomito come il braccio. Spalline sottili sostengono la spalla.',
            'Dentro, una fodera fatta degli stessi pezzi. È cucita alla giacca tutto intorno, così nessun bordo si vede.']),
  skirt=dict(h='La gonna', lines=['Una gonna corta svasata, lunga {len} dalla vita. Non ha pinces: la forma è nella curva della vita e delle cuciture dei fianchi.',
             '6 è il davanti, tagliato in piega. 7 è il dietro, in due metà con una zip invisibile al centro.',
             'La vita è rifinita con le paramonture, 8 e 9. La fodera è attaccata a loro.',
             'L’orlo è risvoltato di {hem} e impunturato dal dritto, {tp} sopra il bordo.']),
  pieces=dict(h='I pezzi della giacca', lines=['Foglio A: 1 davanti, 2 fianco davanti, 3 dietro. Foglio B: 4 sopramanica, 5 sottomanica.',
              'Ognuno si taglia due volte, un sinistro e un destro: nessuno va sulla piega della stoffa.',
              'La fodera è fatta degli stessi cinque pezzi, più corti all’orlo sulla linea rossa tratteggiata. La fodera del dietro si taglia in piega.']),
  spieces=dict(h='I pezzi della gonna', lines=['Foglio C: 6 davanti, in piega, e 7 dietro, tagliato due volte.',
               'Foglio D: le paramonture, 8 in piega e 9 tagliata due volte. 10 e 11 sono strisce per l’orlo, tagliate solo in teletta.',
               'La fodera è la parte di 6 e 7 tra le due linee rosse tratteggiate: sotto la paramontura in alto, e più corta all’orlo.']),
  fit=dict(h='Come vestono', lines=['Giacca: {eb} più del mio seno, c’è posto per una maglia sotto. Scende dritta dal seno, senza segnare la vita.',
           'Manica: {se} più del mio braccio. La testa della manica è {ce} più lunga del giro manica: si ripartisce liscia, senza arricciare.',
           'Spalle: alzate di {pad} per spalline sottili. La spalla dietro è {be} più lunga di quella davanti: ripartiscila, dà spazio sopra la scapola.',
           'Gonna: {we} più della mia vita, così sta in vita, e {he} più dei miei fianchi: li sfiora. Arriva a metà coscia.'],
           tip='Cuci prima una prova di ognuna in stoffa economica, senza fodera. Appunta le spalline nella giacca e la zip nella gonna. Controlla il seno, le spalle, la lunghezza della manica col braccio piegato, la vita e le lunghezze.'),
  buy=dict(h='Cosa comprare', lines=['Giacca: {j} di stoffa, alta 140 o 150 cm, e {jl} di fodera. Un tweed, un bouclé o una lana media; fodera in viscosa, cupro o acetato.',
           'Gonna: {s} di stoffa e {sl} di fodera, in voile di cotone o viscosa. Teletta termoadesiva tessuta alta 90 cm: {si}.',
           'Tutte e due dalla stessa stoffa: {b} di stoffa alta 140 cm, invece di {js}.',
           'Giacca: spalline sottili per maniche a giro, spesse circa 1 cm, e 2 strisce di 3 × {strip} di teletta morbida o ovatta sottile per le teste delle maniche. Gonna: una zip invisibile da {zl} e il piedino per zip invisibili. Nastro termoadesivo largo da 1 a 1,5 cm: {tj} per la giacca, {tk} per la gonna.'],
           tip='Ogni quantità è il piazzamento più corto trovato sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi.'),
  fold=dict(h='Piega la stoffa', lines=['Piegala in due per il lungo, cimosa su cimosa, il dritto dentro. Piega allo stesso modo la fodera e la teletta.',
            'I pezzi della gonna 6 e 8 vanno sulla piega, e 10 nella teletta: appoggia il loro bordo PIEGA esattamente sulla piega e non tagliarlo. Aprili: ognuno è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta attraverso i due strati. Così hai la coppia, un sinistro e un destro.',
            'Tieni ogni freccia del drittofilo parallela alla piega: misura dalle due punte della freccia alla piega, le due misure devono essere uguali.']),
  cutj=dict(h='Giacca: la stoffa', lines=['Piegata, la stoffa alta 140 cm è larga 70 cm. I cinque pezzi della giacca prendono {L} della sua lunghezza: compra {B}. Su 150 cm è uguale.',
            'Nessun pezzo va sulla piega: ognuno si taglia attraverso i due strati. Le frecce piccole sono il drittofilo.']),
  linj=dict(h='Giacca: la fodera', lines=['Piega indietro la carta di ogni pezzo sulla sua linea tratteggiata, o ricalcalo fino alla linea: la fodera è un po’ più corta.',
            'Il pezzo 3 della fodera va sulla piega, con il bordo del centro dietro, la linea di taglio, sulla piega. Così la fodera del dietro è un pezzo solo con 3 cm in più al centro: una piega che lascia muovere.',
            'I pezzi prendono {L}: compra {B}.']),
  cuts=dict(h='Gonna: la stoffa', lines=['I pezzi 6 e 8 stanno sulla piega, 7 e 9 si tagliano attraverso i due strati.', 'Prendono {L} di stoffa alta 140 cm: compra {B}. Su 150 cm è uguale.']),
  lins=dict(h='Gonna: la fodera', lines=['La fodera è la parte di 6 e 7 tra le due linee tratteggiate. Piega indietro la carta su di esse, o ricalcala.', '6 in piega, 7 attraverso i due strati. Prende {L}: compra {B}.']),
  inter=dict(h='Gonna: la teletta', lines=['8 e 10 in piega, 9 e 11 attraverso i due strati.', 'E due strisce di {zs}, una per ogni lato della zip.', 'Stira ogni pezzo sul rovescio della stoffa, sotto un telo da stiro.']),
  both=dict(h='Tutte e due da una stoffa', lines=['Giacca e gonna insieme prendono {L} di stoffa alta 140 cm: compra {B}.', 'La piega è la stessa: 6 e 8 sulla piega, ogni altro pezzo attraverso i due strati.', 'I pezzi della gonna sono quelli più scuri.']),
  j1=dict(h='Giacca: prima di cucire', lines=['Sorfila o fai lo zigzag su ogni bordo dei pezzi di stoffa: il tweed si sfilaccia molto.', 'Stira il nastro termoadesivo lungo lo scollo di 1 e 3, e lungo il bordo davanti di 1, sopra la linea di cucitura. Così non si allargano.', 'Taglia ogni tacca per 3 mm nel margine.']),
  j2=dict(h='I davanti', lines=['Cuci 2 a 1 lungo il taglio princesse, facendo combaciare la tacca del seno.', 'Incidi il margine sulla curva e stira la cucitura aperta sul cuscino da sarto.']),
  j3=dict(h='Il dietro', lines=['Cuci i due 3 lungo il centro dietro.', 'Stira la cucitura aperta.']),
  j4=dict(h='Spalle e fianchi', lines=['Cuci le spalle, 3 a 1. Il dietro è {be} più lungo: ripartiscilo sul davanti senza pieghe.', 'Cuci i fianchi, 3 a 2.', 'Stirali aperti.']),
  j5=dict(h='Le maniche', lines=['Cuci 4 a 5 lungo la cucitura davanti e lungo quella dietro, facendo combaciare le tacche del gomito.', 'La cucitura dietro di 4 è un po’ più lunga: ripartiscila intorno al gomito. Così la manica si piega.', 'Stira le cuciture aperte.']),
  j6=dict(h='Monta le maniche', lines=['Fai due file di punti lunghi sulla testa di 4, tra le tacche.', 'Appunta la manica nel giro manica: la tacca in cima sulla cucitura della spalla, la tacca singola sul davanti, la tacca doppia sul dietro di 3, e la tacca sotto 5 sulla cucitura del fianco.', 'Tira i fili finché la testa entra, liscia e senza pieghe, e cuci.']),
  j7=dict(h='Teste delle maniche e spalline', lines=['Piega ogni striscia in due per il lungo. Cucila dentro la testa della manica, dal lato della manica, lungo la cucitura. Riempie la testa.', 'Appunta ogni spallina dentro: il centro sulla cucitura della spalla di 1 e 3, il bordo 1 cm oltre la cucitura del giro manica.', 'Cucila a mano ai margini, senza tirare.']),
  j8=dict(h='La fodera', lines=['Cuci i pezzi della fodera come la giacca.', 'La fodera 3 è un pezzo solo: piega la larghezza in più al centro in una piega e fissala allo scollo.', 'Lascia 15 cm aperti nella cucitura dietro di una manica della fodera, 4 a 5: alla fine rivolti la giacca da lì.']),
  j9=dict(h='Bordi davanti e scollo', lines=['Appoggia la fodera sulla giacca, dritto contro dritto.', 'Cuci su per un bordo davanti di 1, intorno allo scollo di 1 e 3, e giù per l’altro bordo davanti.', 'Rifila, incidi la curva e rivolta. Stira in modo che la fodera non si veda da fuori.']),
  j10=dict(h='Giacca: gli orli', lines=['Maniche, 4 e 5: risvolta {hj} e stira. Infila la mano tra giacca e fodera, tira giù ogni manica della fodera fino al bordo dell’orlo della sua manica, dritto contro dritto e senza attorcigliarla, e cuci intorno.',
           'Corpo, 1, 2 e 3: risvolta {hj} e stira. Cuci il bordo basso della fodera al bordo dell’orlo, da un bordo davanti all’altro.',
           'Rivolta la giacca dall’apertura e chiudila. Fissa gli orli alla giacca a mano, senza tirare, e stira. La fodera è un po’ più lunga: fa una piega morbida sopra ogni orlo.']),
  s1=dict(h='Gonna: prima di cucire', lines=['Stira la teletta su tutto 8 e 9.', 'Stira le strisce 10 e 11 sul rovescio di 6 e 7, lungo il bordo dell’orlo, e una striscia lungo il centro dietro di ogni 7, dove va la zip.',
          'Stira il nastro termoadesivo lungo la vita di 6 e 7, sopra la linea di cucitura. Sorfila o fai lo zigzag sui bordi di ogni pezzo di stoffa.']),
  s2=dict(h='La zip', lines=['Cuci la zip invisibile al centro dietro dei due 7, a {cb} dal bordo: da appena sotto la linea di cucitura della vita fino alla tacca della zip.', 'Chiudi la zip e cuci il centro dietro sotto di lei. Stiralo aperto.']),
  s3=dict(h='I fianchi', lines=['Cuci 6 ai due 7 sui fianchi, facendo combaciare le tacche dei fianchi.', 'Stira le cuciture aperte.']),
  s4=dict(h='Paramonture e fodera', lines=['Cuci 8 ai due 9 sui fianchi. Stira aperto.', 'Cuci i fianchi della fodera, e il suo centro dietro solo sotto la tacca della zip.', 'Cuci il bordo alto della fodera al bordo basso delle paramonture, dritto contro dritto. Stira la cucitura verso la fodera.']),
  s5=dict(h='La vita', lines=['Appoggia la paramontura, con la fodera, sulla gonna, dritto contro dritto, fianchi su fianchi.', 'A ogni estremità cuci il centro dietro di 9 e della fodera al nastro della zip, a {cb} dal bordo, fino alla tacca della zip. Poi cuci tutta la vita.',
          'Rifila, incidi la curva, gira la paramontura dentro e ribattila. Da fuori, cuci nel solco delle cuciture dei fianchi per tenerla ferma.']),
  s6=dict(h='Gonna: gli orli', lines=['Risvolta {hs} su 6 e 7 e stira. Impuntura dal dritto, {tp} sopra il bordo piegato.', 'Fodera: piega il bordo in dentro 1 cm due volte e cucilo. Finisce 2,5 cm sopra la gonna.', 'Unisci la fodera alle cuciture dei fianchi vicino all’orlo con catenelle di filo lunghe 2 cm.'])),
 'de': dict(title='Gabbie-Jacke und Jennie-Rock in meiner Größe', desc='Meine eigenen Schnitte für eine kurze gefütterte Jacke mit rundem Ausschnitt und einen kurzen ausgestellten Rock, nach den Videos von Dressmaking Amóre: die PDFs, der Stoff, Falten und Zuschnitt, Nähen. Die Seite liest sich vor.',
  cover=dict(h='Gabbie-Jacke und Jennie-Rock', lead='Eine kurze gefütterte Jacke und ein kurzer ausgestellter Rock. Meine eigenen Schnitte in meiner Größe, nach den Videos von Dressmaking Amóre.', how='Nimm Weiter und Zurück oder die Pfeiltasten. Anhören liest die Seite vor.'),
  credit=dict(h='Woher sie kommen', lines=['Die Gabbie-Jacke und der Jennie-Rock sind Entwürfe von Dressmaking Amóre. Sie verkauft die Schnitte in allen Größen, mit ihrer eigenen Anleitung: die Jacke in {shop}, den Rock in {etsy}.',
              'Ihre Videos zeigen die Teile und wie sie sie näht: {v1} und {v2}.',
              'Diese Anleitung und meine PDFs sind nicht ihre Schnitte. Ich habe die Formen in meiner Größe nach dem gezeichnet, was die Videos zeigen: die Teile, die Nähte, das Futter und wie es genäht wird. Die Zeichnungen und die Worte sind meine eigenen.'],
              tip='Für eine andere Größe oder ihre ganze Anleitung kauf ihre Schnitte.', links=('ihrem Shop', 'ihrem Etsy-Shop', 'die Jacke auf YouTube', 'der Rock auf YouTube')),
  pdf=dict(h='Die PDFs', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe und den Säumen. Druck zuerst Seite 1 und miss ihr 5-cm-Quadrat nach. Tipp auf einen Namen, um es herunterzuladen.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], names=('Gabbie-Jacke', 'Jennie-Rock'), pieces=('1 bis 5, und das Futter aus denselben Teilen', '6 bis 11, und das Futter aus 6 und 7'), lining='und {l} Futter',
           tip='Die Teile sind über beide PDFs durchnummeriert: 1 bis 5 für die Jacke, 6 bis 11 für den Rock. So meint eine Nummer immer nur ein Teil, auch wenn du beide aus einem Stoff schneidest. Seite 3 jedes PDFs zeigt, wohin seine Seiten gehören, Seite 4, wie du den Stoff faltest.'),
  look=dict(h='Die Jacke', lines=['Eine kurze, gerade Jacke, die {aw} über der Taille endet. Die Vorderteile treffen sich Kante an Kante, ohne Knöpfe.',
            'Vorn läuft eine Prinzessnaht vom Armloch über die Brust: 1 ist das Vorderteil, 2 das Seitenvorderteil. Der Rücken, 3, ist in zwei Hälften mit einer Naht in der Mitte.',
            'Der Ärmel ist zweiteilig, 4 oben und 5 unten, so beugt er sich am Ellbogen wie ein Arm. Dünne Schulterpolster halten die Schulter.',
            'Innen ein Futter aus denselben Teilen. Es ist rundherum an die Jacke genäht, so sieht man keine Kante.']),
  skirt=dict(h='Der Rock', lines=['Ein kurzer ausgestellter Rock, {len} lang ab der Taille. Er hat keine Abnäher: die Form steckt in der Rundung der Taille und der Seitennähte.',
             '6 ist das Vorderteil, im Bruch geschnitten. 7 ist das Rückenteil, in zwei Hälften mit einem nahtverdeckten Reißverschluss in der Mitte.',
             'Die Taille ist mit Belegen versäubert, 8 und 9. Das Futter hängt an ihnen.',
             'Der Saum ist {hem} umgeschlagen und von außen abgesteppt, {tp} über der Kante.']),
  pieces=dict(h='Die Teile der Jacke', lines=['Bogen A: 1 Vorderteil, 2 Seitenvorderteil, 3 Rücken. Bogen B: 4 Oberärmel, 5 Unterärmel.',
              'Jedes wird zweimal geschnitten, links und rechts: keins liegt im Stoffbruch.',
              'Das Futter sind dieselben fünf Teile, am Saum kürzer an der rot gestrichelten Linie. Das Rückenfutter wird im Bruch geschnitten.']),
  spieces=dict(h='Die Teile des Rocks', lines=['Bogen C: 6 Vorderteil, im Bruch, und 7 Rückenteil, zweimal geschnitten.',
               'Bogen D: die Belege, 8 im Bruch und 9 zweimal geschnitten. 10 und 11 sind Streifen für den Saum, nur aus Vlies geschnitten.',
               'Das Futter ist der Teil von 6 und 7 zwischen den beiden rot gestrichelten Linien: oben unter dem Beleg und am Saum kürzer.']),
  fit=dict(h='Wie sie sitzen', lines=['Jacke: {eb} mehr als meine Brust, Platz für ein Oberteil darunter. Sie fällt gerade ab der Brust, ohne Taille.',
           'Ärmel: {se} mehr als mein Oberarm. Die Ärmelkugel ist {ce} länger als das Armloch: sie wird glatt eingehalten, nicht gekräuselt.',
           'Schultern: {pad} höher für dünne Polster. Die hintere Schulter ist {be} länger als die vordere: halte sie ein, das gibt Platz über dem Schulterblatt.',
           'Rock: {we} mehr als meine Taille, so sitzt er in der Taille, und {he} mehr als meine Hüfte: er umspielt sie. Er endet mitten auf dem Oberschenkel.'],
           tip='Näh zuerst von beiden ein Probestück aus billigem Stoff, ohne Futter. Steck die Schulterpolster in die Jacke und den Reißverschluss in den Rock. Prüf die Brust, die Schultern, die Ärmellänge mit gebeugtem Arm, die Taille und die Längen.'),
  buy=dict(h='Was du kaufst', lines=['Jacke: {j} Stoff, 140 oder 150 cm breit, und {jl} Futter. Ein Tweed, ein Bouclé oder mittelschwere Wolle; Futter aus Viskose, Cupro oder Acetat.',
           'Rock: {s} Stoff und {sl} Futter, aus Baumwollvoile oder Viskose. Gewebtes Bügelvlies, 90 cm breit: {si}.',
           'Beide aus einem Stoff: {b} Stoff von 140 cm statt {js}.',
           'Jacke: dünne Schulterpolster für eingesetzte Ärmel, etwa 1 cm dick, und 2 Streifen 3 × {strip} aus weichem Vlies oder dünnem Volumenvlies für die Ärmelfische. Rock: ein nahtverdeckter Reißverschluss von {zl} und ein Fuß dafür. Formband zum Aufbügeln, 1 bis 1,5 cm breit: {tj} für die Jacke, {tk} für den Rock.'],
           tip='Jede Menge ist das kürzeste Schnittbild, das auf dem doppelt gelegten Stoff gefunden wurde, und 10 % mehr fürs Waschen und Geradeschneiden.'),
  fold=dict(h='Falte den Stoff', lines=['Falte ihn der Länge nach doppelt, Webkante auf Webkante, rechte Seite innen. Futter und Vlies faltest du genauso.',
            'Die Rockteile 6 und 8 kommen in den Bruch, und 10 im Vlies: leg ihre BRUCH-Kante genau darauf und schneide dort nicht. Klapp sie auf: jedes ist ein ganzes Teil.',
            'Jedes andere Teil schneidest du einmal durch beide Lagen. Das gibt sein Paar, links und rechts.',
            'Halte jeden Fadenlauf-Pfeil parallel zum Bruch: miss von beiden Enden des Pfeils zum Bruch, beide Maße müssen gleich sein.']),
  cutj=dict(h='Jacke: der Stoff', lines=['Gefaltet ist Stoff von 140 cm 70 cm breit. Die fünf Jackenteile brauchen {L} seiner Länge: kauf {B}. Bei 150 cm ist es gleich.',
            'Kein Teil liegt im Bruch: jedes wird durch beide Lagen geschnitten. Die kleinen Pfeile sind der Fadenlauf.']),
  linj=dict(h='Jacke: das Futter', lines=['Falte das Papier jedes Teils an seiner gestrichelten Linie zurück, oder pause es bis dahin ab: das Futter ist etwas kürzer.',
            'Futterteil 3 kommt in den Bruch, mit seiner hinteren Mitte, der Schnittlinie, auf dem Bruch. So ist das Rückenfutter ein Teil mit 3 cm mehr in der Mitte: eine Falte, die Bewegung lässt.',
            'Die Teile brauchen {L}: kauf {B}.']),
  cuts=dict(h='Rock: der Stoff', lines=['Die Teile 6 und 8 liegen im Bruch, 7 und 9 gehen durch beide Lagen.', 'Sie brauchen {L} Stoff von 140 cm: kauf {B}. Bei 150 cm ist es gleich.']),
  lins=dict(h='Rock: das Futter', lines=['Das Futter ist der Teil von 6 und 7 zwischen den beiden gestrichelten Linien. Falte das Papier daran zurück, oder pause ihn ab.', '6 im Bruch, 7 durch beide Lagen. Es braucht {L}: kauf {B}.']),
  inter=dict(h='Rock: das Vlies', lines=['8 und 10 im Bruch, 9 und 11 durch beide Lagen.', 'Und zwei Streifen {zs}, einer für jede Seite des Reißverschlusses.', 'Bügle jedes Teil auf die linke Seite des Stoffs, unter einem Bügeltuch.']),
  both=dict(h='Beide aus einem Stoff', lines=['Jacke und Rock zusammen brauchen {L} Stoff von 140 cm: kauf {B}.', 'Der Bruch ist derselbe: 6 und 8 darauf, jedes andere Teil durch beide Lagen.', 'Die Rockteile sind die dunkleren.']),
  j1=dict(h='Jacke: bevor du nähst', lines=['Versäubere jede Kante der Stoffteile mit der Overlock oder im Zickzack: Tweed franst stark.', 'Bügle Formband auf den Ausschnitt von 1 und 3 und auf die Vorderkante von 1, über die Nahtlinie. So dehnen sie sich nicht.', 'Schneide jede Knipsmarke 3 mm in die Zugabe.']),
  j2=dict(h='Die Vorderteile', lines=['Näh 2 an 1 entlang der Prinzessnaht, die Brust-Knipsmarken aufeinander.', 'Schneide die Zugabe in der Rundung ein und bügle die Naht über einem Schneiderkissen auseinander.']),
  j3=dict(h='Der Rücken', lines=['Näh die beiden 3 an der hinteren Mitte zusammen.', 'Bügle die Naht auseinander.']),
  j4=dict(h='Schultern und Seiten', lines=['Näh die Schultern, 3 an 1. Der Rücken ist {be} länger: halte ihn auf das Vorderteil ein, ohne Falten.', 'Näh die Seitennähte, 3 an 2.', 'Bügle sie auseinander.']),
  j5=dict(h='Die Ärmel', lines=['Näh 4 an 5 entlang der vorderen und der hinteren Naht, die Ellbogen-Knipsmarken aufeinander.', 'Die hintere Naht von 4 ist etwas länger: halte sie am Ellbogen ein. So beugt sich der Ärmel.', 'Bügle die Nähte auseinander.']),
  j6=dict(h='Die Ärmel einsetzen', lines=['Näh zwei Reihen lange Stiche auf die Kugel von 4, zwischen den Knipsmarken.', 'Steck den Ärmel ins Armloch: die obere Marke auf die Schulternaht, die einfache Marke vorn, die doppelte Marke hinten auf 3, und die Marke unter 5 auf die Seitennaht.', 'Zieh die Fäden, bis die Kugel passt, glatt und ohne Falten, und näh.']),
  j7=dict(h='Ärmelfische und Schulterpolster', lines=['Falte jeden Streifen der Länge nach. Näh ihn oben in die Kugel, auf der Ärmelseite, entlang der Naht. Er füllt die Kugel.', 'Steck jedes Schulterpolster innen fest: seine Mitte auf der Schulternaht von 1 und 3, seine Kante 1 cm über die Armlochnaht hinaus.', 'Näh es locker von Hand an die Nahtzugaben.']),
  j8=dict(h='Das Futter', lines=['Näh die Futterteile wie die Jacke.', 'Futter 3 ist ein Teil: leg die Mehrweite in der Mitte zu einer Falte und hefte sie am Ausschnitt fest.', 'Lass 15 cm in der hinteren Naht eines Futterärmels offen, 4 an 5: dort wendest du die Jacke am Schluss.']),
  j9=dict(h='Vorderkanten und Ausschnitt', lines=['Leg das Futter auf die Jacke, rechts auf rechts.', 'Näh eine Vorderkante von 1 hinauf, um den Ausschnitt von 1 und 3 und die andere Vorderkante hinunter.', 'Zugabe zurückschneiden, die Rundung einschneiden und wenden. Bügle so, dass das Futter von außen nicht zu sehen ist.']),
  j10=dict(h='Jacke: die Säume', lines=['Ärmel, 4 und 5: {hj} umbügeln. Greif zwischen Jacke und Futter, zieh jeden Futterärmel bis zur Saumkante seines Ärmels, rechts auf rechts und ohne ihn zu verdrehen, und näh rundherum.',
           'Körper, 1, 2 und 3: {hj} umbügeln. Näh die untere Futterkante an die Saumkante, von einer Vorderkante zur anderen.',
           'Wende die Jacke durch die Öffnung und schließ sie. Näh die Säume locker von Hand an die Jacke und bügle. Das Futter ist etwas länger: es legt sich über jedem Saum zu einer weichen Falte.']),
  s1=dict(h='Rock: bevor du nähst', lines=['Bügle Vlies auf 8 und 9, ganz.', 'Bügle die Streifen 10 und 11 auf die linke Seite von 6 und 7, an der Saumkante, und einen Streifen auf die hintere Mitte jedes 7, wo der Reißverschluss hinkommt.',
          'Bügle Formband auf die Taille von 6 und 7, über die Nahtlinie. Versäubere die Kanten jedes Stoffteils mit der Overlock oder im Zickzack.']),
  s2=dict(h='Der Reißverschluss', lines=['Näh den nahtverdeckten Reißverschluss an die hintere Mitte der beiden 7, {cb} von der Kante: von knapp unter der Nahtlinie der Taille bis zur Reißverschluss-Marke.', 'Schließ ihn und näh die hintere Mitte darunter. Bügle sie auseinander.']),
  s3=dict(h='Die Seitennähte', lines=['Näh 6 an die beiden 7, die Hüft-Knipsmarken aufeinander.', 'Bügle die Nähte auseinander.']),
  s4=dict(h='Belege und Futter', lines=['Näh 8 an den Seiten an die beiden 9. Bügle auseinander.', 'Näh die Seitennähte des Futters, und seine hintere Mitte nur unter der Reißverschluss-Marke.', 'Näh die Oberkante des Futters an die Unterkante der Belege, rechts auf rechts. Bügle die Naht zum Futter.']),
  s5=dict(h='Die Taille', lines=['Leg den Beleg mit dem Futter auf den Rock, rechts auf rechts, Seitennaht auf Seitennaht.', 'An jedem Ende näh die hintere Mitte von 9 und vom Futter an das Reißverschlussband, {cb} von der Kante, bis zur Reißverschluss-Marke. Dann näh die Taille rundherum.',
          'Zugabe zurückschneiden, die Rundung einschneiden, Beleg und Zugaben knappkantig absteppen und den Beleg nach innen wenden. Näh von außen im Nahtschatten der Seitennähte, damit er innen bleibt.']),
  s6=dict(h='Rock: die Säume', lines=['{hs} an 6 und 7 umbügeln. Steppe von außen ab, {tp} über der Bruchkante.', 'Futter: die Kante zweimal 1 cm einschlagen und annähen. Es endet 2,5 cm über dem Rock.', 'Verbinde das Futter nahe dem Saum mit 2 cm langen Fadenketten mit den Seitennähten.']))}[L]

STEPS = {   # the pieces each sewing step names, and the seams it sews
 'j1': [[('3', '', ['neck']), ('1', '', ['neck', 'cf'])]],
 'j2': [[('2', '', ['princess']), ('1', '', ['princess'])]],
 'j3': [[('3', 'm', ['cb']), ('3', '', ['cb'])]],
 'j4': [[('3', '', ['shoulder', 'side']), ('2', '', ['side']), ('1', '', ['shoulder'])]],
 'j5': [[('4', '', ['front seam', 'back seam']), ('5', '', ['front seam', 'back seam'])]],
 'j6': [[('3', '', ['armhole']), ('2', '', ['armhole']), ('1', '', ['armhole'])], [('4', '', ['cap']), ('5', '', ['under cap'])]],
 'j7': [[('3', '', ['shoulder']), ('1', '', ['shoulder']), ('4', '', ['cap'])]],
 'j8': [[('3', 'lo', []), ('4', 'l', ['back seam']), ('5', 'l', ['back seam'])]],
 'j9': [[('3', '', ['neck']), ('1', '', ['neck', 'cf'])]],
 'j10': [[('3', '', ['hem']), ('2', '', ['hem']), ('1', '', ['hem'])], [('4', '', ['hem']), ('5', '', ['hem'])]],
 's1': [[('6', 'o', ['waist']), ('7', '', ['waist', 'cb'])], [('8', 'oi', []), ('9', 'i', []), ('10', 'o', []), ('11', '', [])]],
 's2': [[('7', 'mz', ['cb']), ('7', 'z', ['cb'])]],
 's3': [[('7', '', ['side']), ('6', 'o', ['side']), ('7', 'm', ['side'])]],
 's4': [[('9', '', ['side', 'in']), ('8', 'o', ['side', 'in']), ('9', 'm', ['side', 'in'])]],
 's5': [[('7', '', ['waist']), ('6', 'o', ['waist']), ('7', 'm', ['waist'])], [('9', '', ['waist', 'cb']), ('8', 'o', ['waist']), ('9', 'm', ['waist', 'cb'])]],
 's6': [[('7', '', ['hem']), ('6', 'o', ['hem']), ('7', 'm', ['hem'])]]}

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t['lines']])
def cover(t):
    return (f'<section id="start" class="cover"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p></div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart">{outfit_svg(t["h"], "cov")}</div></section>\n')

def slides():
    t = X; p = t['pdf']; lk = t['credit']['links']; n = NUM
    row = lambda i, pdf, pages, f, l: [f'<a href="{up}{pdf}" download>{p["names"][i]}</a>', str(pages), p['pieces'][i], f'{mm(B[f + "140"])} / {mm(B[f + "150"])}, ' + p['lining'].format(l=mm(B[l]))]
    pdf = table('pdf', p, p['cols'], [row(0, PDF[0], n['pages_j'], 'jacket', 'jlining140'), row(1, PDF[1], n['pages_s'], 'skirt', 'slining140')])
    S = [cover(t['cover']), slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), etsy=a_(ETSY, lk[1]), v1=a_(V1, lk[2]), v2=a_(V2, lk[3]))), pdf,
         slide('look', fill(t['look'], aw=cm(n['above_waist'])), views_svg('jacket', t['look']['h'])),
         slide('skirt', fill(t['skirt'], len=cm(n['skirt_len']), hem=cm(n['hem_s']), tp=cm(TOP)), views_svg('skirt', t['skirt']['h'])),
         slide('pieces', t['pieces'], pieces_svg(('A', 'B'), t['pieces']['h'])),
         slide('spieces', t['spieces'], pieces_svg(('C', 'D'), t['spieces']['h'])),
         slide('fit', fill(t['fit'], eb=cm(n['ease_bust']), se=cm(n['sleeve_ease']), ce=cm(n['cap_ease']), pad=cm(n['pad']), be=cm(n['back_ease']), we=cm(n['waist_ease']), he=cm(n['hip_ease']))),
         slide('buy', fill(t['buy'], j=mm(B['jacket140']), jl=mm(B['jlining140']), s=mm(B['skirt140']), sl=mm(B['slining140']), si=mm(B['sinter90']), b=mm(B['suit140']),
                           js=mm(B['jacket140'] + B['skirt140']), strip=cm(n['strip']), zl=cm(n['zip'] + 3), tj=mm(n['tape_j']), tk=mm(n['tape_s']))),
         slide('fold', t['fold'], C.fold_svg()),
         slide('cutj', fill(t['cutj'], L=LEN_('jacket140'), B=mm(B['jacket140'])), lay_svg('jacket140', t['cutj']['h']), 'wide'),
         slide('linj', fill(t['linj'], L=LEN_('jlining140'), B=mm(B['jlining140'])), lay_svg('jlining140', t['linj']['h']), 'wide'),
         slide('cuts', fill(t['cuts'], L=LEN_('skirt140'), B=mm(B['skirt140'])), lay_svg('skirt140', t['cuts']['h']), 'wide'),
         slide('lins', fill(t['lins'], L=LEN_('slining140'), B=mm(B['slining140'])), lay_svg('slining140', t['lins']['h']), 'wide'),
         slide('inter', fill(t['inter'], zs=f'{fmt(n["zip_strip"][0], 0)} × {fmt(n["zip_strip"][1], 0)} cm'), lay_svg('sinter90', t['inter']['h'], 'pic')),
         slide('both', fill(t['both'], L=LEN_('suit140'), B=mm(B['suit140'])), lay_svg('suit140', t['both']['h']), 'wide')]
    k = dict(be=cm(n['back_ease']), hj=cm(n['hem_j']), hs=cm(n['hem_s']), tp=cm(TOP), cb=cm(n['sa_cb']))
    for i in [f'j{i}' for i in range(1, 11)] + [f's{i}' for i in range(1, 7)]: S.append(slide(i, fill(t[i], **k), step_svg(STEPS[i], t[i]['h'])))
    return S

CSS = C.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
@media(min-width:821px){.cover .covart svg.cov{max-height:calc(100dvh - 250px)}.cover h1{font-size:clamp(36px,2.4em,64px)}}
.txt a{color:var(--red);font-weight:600}
.lays svg.lay{max-height:calc(100dvh - 440px)}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · reads aloud', 'Gabbie jacket and Jennie skirt', 'My patterns in my size for a short lined jacket with a round neck and a two-piece sleeve, and a short A-line skirt, drafted from Dressmaking Amóre’s videos. The PDFs, the fabric to buy, folding, cutting and sewing.', 'Open the guide', ('Jacket (PDF)', 'Skirt (PDF)')),
         'it': ('Cartamodello e guida · si legge ad alta voce', 'Giacca Gabbie e gonna Jennie', 'I miei cartamodelli nella mia taglia per una giacca corta foderata con lo scollo rotondo e la manica in due pezzi, e una gonna corta svasata, ricavati dai video di Dressmaking Amóre. I PDF, la stoffa da comprare, come piegare, tagliare e cucire.', 'Apri la guida', ('Giacca (PDF)', 'Gonna (PDF)')),
         'de': ('Schnitt und Anleitung · liest sich vor', 'Gabbie-Jacke und Jennie-Rock', 'Meine Schnitte in meiner Größe für eine kurze gefütterte Jacke mit rundem Ausschnitt und zweiteiligem Ärmel, und einen kurzen ausgestellten Rock, nach den Videos von Dressmaking Amóre. Die PDFs, der Stoff, Falten, Zuschnitt und Nähen.', 'Anleitung öffnen', ('Jacke (PDF)', 'Rock (PDF)'))}[lang]
    u = f'{up_}gabbie/{P_[lang]}'
    return (f'<li class="card"><a class="pic gabbie" href="{u}" tabindex="-1" aria-hidden="true">{outfit_svg(T[1], "cardpic")}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a>' + ''.join(f'<a href="{up_}gabbie/{f}" download>{t}</a>' for f, t in zip(PDF, T[4])) + '</p></div></li>')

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
    d = os.path.join(OUT, 'gabbie', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('gabbie', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
