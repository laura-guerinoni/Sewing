"""The Odette dress in my size: the PDF of my pattern, the fabric, where each piece goes, and every sewing step,
written for someone who has never sewn a lined dress. Builds odette/ in one language: GUIDE_LANG=en|it|de python3 odette.py <site folder>
The homepage card comes from card(), called by home.py. The cover, the fabric page, the piece sizes and the tables of
where each piece goes come from guidekit.py, which every pattern guide uses.

The dress is the Odette dress by Dressmaking Amóre: her YouTube video shows how she sews it, and she sells the pattern in
every size with her own instructions. Mine is not hers: I drafted it in my size from what the video shows, on the bodice
already fitted for the Chantelle dress. odette/odette_site.json holds what the pictures need: the dress, the pieces with their
named seams, the pieces of the PDF's sheets, the fabric layouts a program found and the garment numbers the text quotes.
It holds no measurements. The pattern scripts and my measurements stay private: when the pattern changes, the PDF in
odette/ and that file are copied in again."""
import os, sys, re, html, json, math
import cutting as C
import guidekit as G
from cutting import esc, fmt, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'odette', 'odette_site.json'))); NUM = D['nums']; B = NUM['buy']; PC = D['pieces']
URL = 'https://laura-guerinoni.github.io/Sewing/odette/'
PDF = 'odette-dress-my-size.pdf'                                       # in odette/, made by the private pattern script
YT = 'NmyzhMTc-9w'                                                       # her video, played on the cover by YouTube
VID = f'https://www.youtube.com/watch?v={YT}'
SHOP = 'https://dressmakingamore.com/products/odettepattern'
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE = G.INK, G.PAP, G.ROSE, G.ROSE2, G.FAB, G.RED, G.CREAM, G.MUTE, G.FACE
LIN, VLI = G.LINING, G.VLINE                                            # lining and interfacing: the light style (guidekit.py)
BLUE, BLUE2, STRAP = '#dee7f1', '#9eaec2', '#b4c4d7'                     # the dress in the video is pale blue satin, drawn paler
EDGE, GREY = G.EDGE, G.GREY
LAY = ('oneway140', 'oneway150')                                         # every piece the same way up: satin changes colour upside down
CF = 45.5                                                                # the centre front, in the pieces' own frame (the centre back is 0)
W = {'en': dict(front='Front', back='Back', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half'), pf='pleat fold line', mid='middle line or seam',
                before='Before: snips on the right side', after='After: the folds meet', sec='Seen from the top edge', baste='baste 1 cm from the top',
                lin='Lining, right side up', dress='Dress, right side up', s1='Fold in half, right sides together', s2='Sew {sf} from the fold, trim to 3 mm', s3='Turn it right side out: 4 straps',
                snip='snip'),
     'it': dict(front='Davanti', back='Dietro', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà'), pf='linea di piega', mid='linea centrale o cucitura',
                before='Prima: i taglietti sul dritto', after='Dopo: le pieghe si toccano', sec='Visto dal bordo in alto', baste='imbastisci a 1 cm dall’alto',
                lin='Fodera, dritto in su', dress='Vestito, dritto in su', s1='Piega a metà, dritto contro dritto', s2='Cuci a {sf} dalla piega, rifila a 3 mm', s3='Rivolta sul dritto: 4 spalline',
                snip='taglietto'),
     'de': dict(front='Vorn', back='Hinten', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'), pf='Faltlinie', mid='Mittellinie oder Naht',
                before='Vorher: Knipser auf der rechten Seite', after='Nachher: Die Kanten treffen sich', sec='Von der oberen Kante gesehen', baste='1 cm von oben heften',
                lin='Futter, rechte Seite oben', dress='Kleid, rechte Seite oben', s1='Längs halb falten, rechts auf rechts', s2='{sf} vom Bruch nähen, auf 3 mm kürzen', s3='Auf rechts wenden: 4 Träger',
                snip='Knipser')}[L]
mm = G.mm; cm = G.cm
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'
badge = G.badge

# ---------- pictures, in cm
def unit(w, h):
    "how thick lines are in a picture w by h: 1 when it shows at 3.6 px a unit, as the kit's lines are made for (at most 561 by 418 px at 1280 by 800)"
    return 3.6 / min(561 / w, 418 / h)

def sew(Q, u=1, dots=True):
    "a sewing line (guidekit.py), its width and dashes times u"
    return G.sew(Q, dots, G.SEW_W * u).replace(f'"{G.SEW_D}"', f'"{1.2 * u:.2f} {.8 * u:.2f}"')

def fold(Q, u=1):
    "a fold (guidekit.py), its width and dashes times u"
    return line(Q, RED, G.FOLD_W * u, f'{2.4 * u:.2f} {1.4 * u:.2f}')

def seams(segs, u=1, under=None):
    "sewing lines: the ones that meet end to end joined into one, with a dot only at its two ends; under: a colour to hide the outline below"
    segs = [list(map(tuple, q)) for q in segs]; o = []
    near = lambda a, b: math.dist(a, b) < .3
    while segs:
        c = segs.pop(0); grow = True
        while grow:
            grow = False
            for i, q in enumerate(segs):
                if near(c[-1], q[0]): c = c + q[1:]
                elif near(c[-1], q[-1]): c = c + q[::-1][1:]
                elif near(c[0], q[-1]): c = q[:-1] + c
                elif near(c[0], q[0]): c = q[::-1][:-1] + c
                else: continue
                segs.pop(i); grow = True; break
        o.append((line(c, under, G.CUT_W * u * 1.8) if under else '') + sew(c, u))
    return ''.join(o)

def dress_svg(label, cls='pic', nums=True):
    "the dress, front and back, as page 2 of the PDF draws it, each piece with its number"
    V = D['views']; o = []
    for l in V['lines']:
        w = l['w']
        if l['fill']: o.append(poly(l['p'], BLUE, EDGE, .35))                  # the dress
        elif w == .9: o.append(line(l['p'], STRAP, .8))                         # the straps, drawn first: the dress covers their ends
        elif w >= 1.2: o.append(line(l['p'], EDGE, .5))                         # the zip
        else: o.append(line(l['p'], BLUE2, .3 if w >= .45 else .2))             # seams and pleats
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.6, INK, 600))
        elif nums: o.append(badge(t['x'], t['y'] - .3, t['t'], 3.4))
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def stack(blocks, label, gap=6):
    "blocks of (svg body, width, height, caption) one under the other, centred"
    wmax = max(b[1] for b in blocks); o = []; y = 0
    for body, w, h, cap in blocks:
        if cap: o.append(txt(wmax / 2, y + 1.6, cap, 3.4, INK, 600)); y += 5
        o.append(f'<g transform="translate({(wmax - w) / 2:.2f} {y:.2f})">{body}</g>'); y += h + gap
    return svg(f'-2 -2 {wmax + 4:.1f} {y - gap + 4:.1f}', ''.join(o), label)

def fold_x(pc): e = next(e['p'] for e in pc['edges'] if e['l'] == 'fold'); return sum(q[0] for q in e) / len(e)

def rows_block(rows, u=1):
    """the pieces a sewing step names, side by side, each with its number, and the seams it sews as sewing lines: (body, w, h).
    rows: lists of (piece, how, edges): how has m (mirrored), o (opened out on its fold), l (lining), i (interfacing),
    p (its pleat lines), z (the zip, down to its notch), B (the centre back marked only below the zip notch). u: how thick lines are"""
    o = []; y = 0; wmax = 0
    for row in rows:
        items = []
        for k, how, hl in row:
            pc = PC[k]; ring = pc['lining'] if 'l' in how and pc['lining'] else pc['cut']
            if 'o' in how: fx = fold_x(pc); fs = [lambda q: (q[0], q[1]), lambda q, fx=fx: (2 * fx - q[0], q[1])]
            elif 'm' in how: fs = [lambda q: (-q[0], q[1])]
            else: fs = [lambda q: (q[0], q[1])]
            Q = [f(q) for f in fs for q in ring]; items.append((k, how, hl, pc, ring, fs, min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)))
        hrow = max(it[9] - it[8] for it in items); x = 0
        for k, how, hl, pc, ring, fs, a0, a1, b0, b1 in items:
            dx, dy = x - a0, y - b0; T = lambda q, f: (f(q)[0] + dx, f(q)[1] + dy)
            fill = LIN if 'l' in how else VLI if 'i' in how or k == '9' else FAB
            for f in fs: o.append(poly([T(q, f) for q in ring], fill, EDGE, G.CUT_W * u))
            if 'o' in how:
                fx = fold_x(pc); ys = [q[1] for q in ring if abs(q[0] - fx) < .05] or [b0, b1]; fx += dx; w_ = G.CUT_W * u
                o.append(line([(fx, min(ys) + dy + 1.5 * w_), (fx, max(ys) + dy - 1.5 * w_)], fill, 2 * w_))     # no cut edge on the fold: it is folded
                o.append(fold([(fx, b0 + dy - .5), (fx, b1 + dy + .5)], u))
            if 'p' in how:
                for e in pc['pleat']:
                    for f in fs: o.append(line([T(q, f) for q in e], RED, .4 * u, f'{2.4 * u:.2f} {.8 * u:.2f} {.5 * u:.2f} {.8 * u:.2f}'))
                for e in pc['mid']:
                    for f in fs: o.append(line([T(q, f) for q in e], RED, .25 * u))
            ylo = max(q[1] for q in ring) + .01; yhi = min(q[1] for q in ring) - .01   # a lining is shorter: its seams stop at its own hem
            zn = min(pc['notches'], key=lambda q: q[0]) if k == '5' else None          # the zip notch, on the centre back
            segs = []; lh = ylo - 2 if 'l' in how and pc['lining'] else None     # a lining skirt's hem: turned up 1 cm twice, inside its own edge
            for e in pc['edges']:
                if e['l'] in hl:
                    lo, hi = (zn[1] - .01, ylo) if 'B' in how and e['l'] == 'cb' else (yhi, ylo)
                    pts = sorted([q for q in e['p'] if lo <= q[1] <= hi] + ([zn] if 'B' in how else []), key=lambda q: q[1]) if e['l'] == 'cb' else e['p']
                    if lh is not None: pts = [(q[0], lh if e['l'] == 'hem' else min(q[1], lh)) for q in pts]
                    segs += [[T(q, f) for q in pts] for f in fs]
            if 'z' in how:                                                  # the zip: a thin dark line in the allowance, beside its sewing line
                cbe = next(e['p'] for e in pc['edges'] if e['l'] == 'cb'); zp = sorted([q for q in cbe if q[1] <= zn[1] + .01] + [zn], key=lambda q: q[1])
                for f in fs:
                    o.append(line([T((q[0] - .7, q[1]), f) for q in zp], EDGE, .6 * u)); q = T((zn[0] - .7, zn[1]), f); o.append(line([(q[0] - 2, q[1]), (q[0] + 2, q[1])], EDGE, .4 * u))
            o.append(seams(segs, u))
            lx, ly = pc['label']; y0r, y1r = min(q[1] for q in ring), max(q[1] for q in ring)
            cy = (y0r + y1r) / 2 if y1r - y0r < 14 else min(max(ly + 3, y0r + 5), y1r - 5)
            c = (fold_x(pc) + dx, cy + dy) if 'o' in how else T((lx, cy), fs[0])
            o.append(badge(c[0], c[1], k, 3.2 if y1r - y0r > 14 else 2.6))
            x += a1 - a0 + 6
        wmax = max(wmax, x - 6); y += hrow + 6
    return ''.join(o), wmax, y - 6

def ring_of(k):
    "a bodice piece on its sewing lines: its named seams, one after the other"
    Q = []
    for e in PC[k]['edges']: Q += [tuple(q) for q in e['p']][(1 if Q else 0):]
    return Q[:-1] if Q[0] == Q[-1] else Q

def bodice_block(red=(), lining=False, straps=False, zipper=False, u=1):
    """the whole bodice laid flat, right side up, opened at the centre back: 5, 4, 3, 2, 1 and the other way back to 5,
    each piece on its sewing lines with its number. red: the seams the step sews, drawn as sewing lines. u: how thick lines are. (body, w, h)"""
    top = min(q[1] for k in '12345' for q in ring_of(k)); yt = top - (13 if straps else 0)
    halves = [lambda q: (q[0], q[1] - yt), lambda q: (2 * CF - q[0], q[1] - yt)]
    o = []; fill = LIN if lining else FAB
    for k in '54321':
        for f in halves: o.append(poly([f(q) for q in ring_of(k)], fill, EDGE, G.CUT_W * u))
    w_ = G.CUT_W * u; o.append(line([(CF, top - yt + 1.5 * w_), (CF, max(q[1] for q in ring_of('1')) - yt - 1.5 * w_)], fill, 2 * w_))   # piece 1 is one piece, cut on the fold
    o.append(seams([[f(q) for q in e['p']] for k in '54321' for e in PC[k]['edges'] if e['l'] in red for f in halves], u, fill))
    if zipper:
        zn = min(PC['5']['notches'], key=lambda q: q[0])
        for f in halves: o.append(line([f((0, top)), f((0, zn[1]))], EDGE, .6 * u))
    if straps:
        for k in '125':
            for sx, sy in PC[k]['straps']:
                for f in halves:
                    a = f((sx, sy)); o.append(f'<rect x="{a[0] - .45:.2f}" y="{a[1] - 12:.2f}" width=".9" height="12" fill="{STRAP}" stroke="{EDGE}" stroke-width="{.2 * u:.2f}"/>')
        for pair in ([PC['1']['straps'][0], PC['2']['straps'][0]], PC['5']['straps']):        # one number for each pair of straps
            mx, my = sum(q[0] for q in pair) / len(pair), min(q[1] for q in pair)
            for f in halves: a = f((mx, my)); o.append(badge(a[0], a[1] - 8, '6', 2.1))
    for k in '54321':
        Q = ring_of(k); c = G.centroid(Q)
        for i, f in enumerate(halves):
            if k == '1' and i: continue
            p_ = (CF, c[1] - yt) if k == '1' else f(c)
            o.append(badge(p_[0], p_[1] + (0 if k == '2' else 4), k, 2.2 if k == '2' else 2.8))
    h = max(q[1] for k in '12345' for q in ring_of(k)) - yt
    return ''.join(o), 2 * CF, h

def step_pic(spec, label):
    "a sewing step's picture: a list of ('rows', rows, caption) and ('bodice', options, caption) blocks"
    if spec == 'dress': return dress_svg(label)
    def blocks(u): return [(*(rows_block(a, u) if kind == 'rows' else bodice_block(u=u, **a)), cap) for kind, a, cap in spec]
    bl = blocks(1); w = max(b[1] for b in bl) + 4; h = sum(b[2] + 6 + (5 if b[3] else 0) for b in bl) - 6 + 4
    return stack(blocks(unit(w, h)), label)

def sheet_pieces(snips=False, only=None):
    "the pieces of sheets A and B side by side, as the PDF lays them, and the two strips: (svg body, width, height)"
    o = []; ox = 0; hmax = 0
    for name in 'AB':
        gs = [g for g in D['sheets'][name] if not only or g['k'] in only]
        if not gs: continue
        x0 = min(q[0] for g in gs for q in g['cut']); y0 = min(q[1] for g in gs for q in g['cut'])
        T = lambda q, ox=ox, x0=x0, y0=y0: (q[0] - x0 + ox, q[1] - y0)
        for g in gs:
            o.append(poly([T(q) for q in g['cut']], PAP, EDGE, .45))
            for e in g['fold']: o.append(G.fold([T(q) for q in e]))
            for e in g['pleat']: o.append(line([T(q) for q in e], RED, .35, '2.6 .9 .5 .9'))
            for e in g['mid']: o.append(line([T(q) for q in e], RED, .22))
            if g['lining']: o.append(line([T(q) for q in g['lining']], RED, .25, '.8 .8'))
            if snips: o += [f'<circle cx="{T(q)[0]:.2f}" cy="{T(q)[1]:.2f}" r=".7" fill="{RED}"/>' for e in g['pleat'] + g['mid'] for q in (min(e, key=lambda v: v[1]),)]
            x, y = T(g['label']); o.append(badge(x, y - .5, g['k'], 3.6))
            hmax = max(hmax, max(T(q)[1] for q in g['cut']))
        ox = max(T(q)[0] for g in gs for q in g['cut']) + 5
    return ''.join(o), ox - 5, hmax

def pieces_svg(label):
    o, w, h = sheet_pieces(); x = w + 5
    for k in '69':                                                          # the two strips: no paper, drawn with a ruler
        Q = PC[k]['cut']; x0, y0 = min(q[0] for q in Q), min(q[1] for q in Q)
        o += poly([(q[0] - x0 + x, q[1] - y0) for q in Q], VLI if k == '9' else PAP, EDGE, .45)
        hh = max(q[1] for q in Q) - y0; o += badge(x + 1.5, hh / 2, k, 2.6); x += 3 + 5
    return svg(f'-1 -1 {x - 3:.1f} {h + 2:.1f}', o, label)

def mark_svg(label):
    "the two skirts with their pleat lines, a snip at the top of each"
    o, w, h = sheet_pieces(True, '78'); o = [o]; y = h + 5
    o.append(line([(1, y), (9, y)], RED, .35, '2.6 .9 .5 .9') + txt(10.5, y, W['pf'], 3.6, INK, 600, 'start'))
    o.append(line([(1, y + 6), (9, y + 6)], RED, .22) + txt(10.5, y + 6, W['mid'], 3.6, INK, 600, 'start'))
    o.append(f'<circle cx="5" cy="{y + 12:.2f}" r=".7" fill="{RED}"/>' + txt(10.5, y + 12, W['snip'], 3.6, INK, 600, 'start'))
    return svg(f'-1 -1 {w + 2:.1f} {h + 21:.1f}', ''.join(o), label)

def two_lines(x, y, t, fs, col=INK, w=700, anchor='middle', maxw=None):
    "a caption on two lines, split at its colon or nearest its middle; smaller if a line is wider than maxw"
    if len(t) <= 14: a, b = t, ''
    elif ': ' in t: a, b = t.split(': ', 1); a += ':'
    else:
        ws = t.split(' '); n = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(t) / 2)) if len(ws) > 1 else 1; a, b = ' '.join(ws[:n]), ' '.join(ws[n:])
    if maxw: fs = min(fs, maxw / (.56 * max(len(a), len(b))))
    return txt(x, y, a, fs, col, w, anchor) + (txt(x, y + fs * 1.15, b, fs, col, w, anchor) if b else '')

def pleat_svg(label):
    "one inverted pleat on a side seam: the snips before, the folds meeting after, and the fold seen from the top edge"
    o = []; y0, hh = 11, 30; d = NUM['pleat']; k = 2.0                        # 1 cm is 2 units here
    o.append(f'<rect x="0" y="{y0}" width="48" height="{hh}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
    for x in (24 - d * k, 24 + d * k): o.append(line([(x, y0), (x, y0 + hh)], RED, .4, '2.6 .9 .5 .9')); o.append(f'<circle cx="{x}" cy="{y0}" r=".7" fill="{RED}"/>')
    o.append(line([(24, y0), (24, y0 + hh)], EDGE, .3)); o.append(f'<circle cx="24" cy="{y0}" r=".7" fill="{RED}"/>')
    for a, b in ((24 - d * k + .6, 23.4), (24 + d * k - .6, 24.6)):
        o.append(line([(a, y0 + 9), (b, y0 + 9)], RED, .25)); s = 1 if b > a else -1
        o.append(f'<path d="M{b:.2f} {y0 + 9:.2f}L{b - s * 1.4:.2f} {y0 + 8.4:.2f}L{b - s * 1.4:.2f} {y0 + 9.6:.2f}Z" fill="{RED}"/>')
        o.append(txt((a + b) / 2, y0 + 6.4, cm(d), 3.4, RED, 600))
    o.append(two_lines(24, 2.4, W['before'], 3.4, INK, 600, maxw=50))
    o.append(two_lines(24 - d * k, y0 + hh + 3.4, W['pf'], 2.9, GREY, 400) + two_lines(24 + d * k, y0 + hh + 3.4, W['pf'], 2.9, GREY, 400) + two_lines(24, y0 + hh + 10.4, W['mid'], 2.9, GREY, 400))
    o.append(badge(5, y0 + hh - 4.5, '7', 2.8) + badge(43, y0 + hh - 4.5, '8', 2.8))
    x0 = 60; c = x0 + 18; o.append(f'<rect x="{x0}" y="{y0}" width="36" height="{hh}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(line([(c - .4, y0), (c - .4, y0 + hh)], EDGE, .25) + line([(c + .4, y0), (c + .4, y0 + hh)], EDGE, .25))
    o.append(sew([(x0 + 1, y0 + 2), (x0 + 35, y0 + 2)], .85))
    o.append(badge(x0 + 5, y0 + hh - 4.5, '7', 2.8) + badge(x0 + 31, y0 + hh - 4.5, '8', 2.8))
    o.append(two_lines(c, 2.4, W['after'], 3.4, INK, 600, maxw=42))
    yl = y0 + hh + 3.4; o.append(sew([(x0, yl), (x0 + 6, yl)], .85) + txt(x0 + 7.5, yl, W['baste'], min(2.9, 37 / (.52 * len(W['baste']))), GREY, 400, 'start'))
    ys = yl + 6; g = 1.6
    path = (f'M{x0} {ys}L{c - .6} {ys}Q{c + .5} {ys + g / 2} {c - .6} {ys + g}L{c - 5.4} {ys + g}Q{c - 6.5} {ys + 1.5 * g} {c - 5.4} {ys + 2 * g}'
            f'L{c + 5.4} {ys + 2 * g}Q{c + 6.5} {ys + 1.5 * g} {c + 5.4} {ys + g}L{c + .6} {ys + g}Q{c - .5} {ys + g / 2} {c + .6} {ys}L{x0 + 36} {ys}')
    o.append(f'<path d="{path}" fill="none" stroke="{EDGE}" stroke-width=".35" stroke-linejoin="round"/>')
    o.append(txt(c, ys + 2 * g + 4, W['sec'], 2.9, GREY, 400))
    return svg(f'-1 -1 106 {ys + 2 * g + 7:.1f}', ''.join(o), label)

def strap_svg(label):
    "a strap strip folded and sewn, then turned: three stages, its width drawn three times bigger"
    o = []; Lg = 70; k = 3; x = 4; sf = NUM['strap_fin']; y = 6; u = .6              # it shows at about 6 px a unit
    caps = (W['s1'], W['s2'].format(sf=cm(sf)), W['s3'])
    # 1: the strip folded in half, the fold at the bottom
    o.append(txt(x + Lg / 2, y, caps[0], 3.4, INK, 600)); y += 4
    o.append(f'<rect x="{x}" y="{y}" width="{Lg}" height="{1.5 * k}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(fold([(x, y + 1.5 * k), (x + Lg, y + 1.5 * k)], u)); o.append(badge(x + 6, y + .75 * k, '6', 2.1)); y += 1.5 * k + 9
    # 2: sewn
    o.append(txt(x + Lg / 2, y, caps[1], 3.4, INK, 600)); y += 4
    o.append(f'<rect x="{x}" y="{y}" width="{Lg}" height="{1.5 * k}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
    o.append(sew([(x, y + (1.5 - sf) * k), (x + Lg, y + (1.5 - sf) * k)], u)); o.append(badge(x + 6, y + .75 * k, '6', 2.1)); y += 1.5 * k + 9
    # 3: turned, four of them
    o.append(txt(x + Lg / 2, y, caps[2], 3.4, INK, 600)); y += 4
    for j in range(4):
        o.append(f'<rect x="{x}" y="{y}" width="{Lg}" height="{sf * k}" rx="{sf * k / 2}" fill="{FAB}" stroke="{EDGE}" stroke-width=".3"/>')
        o.append(badge(x + Lg + 4, y + sf * k / 2, '6', 1.9)); y += sf * k + 2.4
    return svg(f'0 0 {Lg + 10} {y + 2:.1f}', ''.join(o), label)

# ---------- the words
SEW = [f's{i}' for i in range(1, 26)]
IDS = ['start', 'fabric', 'credit', 'pdf', 'look', 'pieces', 'words', 'words2', 'tools', 'print', 'fit', 'fold', 'cut140', 'cut150', 'lin140', 'lin150', 'inter', 'mark'] + SEW
FRONT = [('3', '', []), ('2', '', []), ('1', 'o', []), ('2', 'm', []), ('3', 'm', [])]
BACK = [('4', 'm', []), ('5', 'm', []), ('5', '', []), ('4', '', [])]
def red(row, edges, how=''): return [(k, h + how, edges) for k, h, _ in row]
STEPS = {   # the picture of each sewing step (None: no picture)
 's1': None,
 's2': [('rows', [[('5', 'm', ['cb']), ('9', 'i', []), ('9', 'i', []), ('5', '', ['cb'])]], None)],
 's3': [('rows', [[('7', 'o', ['side', 'hem'])], [('8', 'o', ['side', 'hem'])]], None)],
 's4': [('rows', [[('2', '', ['bust']), ('3', '', ['bust'])]], None)],
 's5': [('rows', [red(FRONT, ['princess'])], None)],
 's6': [('rows', [red(BACK, ['princess'])], None)],
 's7': [('rows', [[('4', '', ['side']), ('3', '', ['side'])]], None)],
 's8': [('bodice', dict(red=('side', 'princess')), None)],
 's9': [('bodice', dict(red=('top',)), None)],
 's10': [('rows', [red(FRONT, ['princess', 'bust', 'side'], 'l'), [('4', 'ml', ['princess', 'side']), ('5', 'mlB', ['princess', 'cb']), ('5', 'lB', ['princess', 'cb']), ('4', 'l', ['princess', 'side'])]], None)],
 's11': 'strap',
 's12': [('rows', [[('5', 'mz', ['cb']), ('5', 'z', ['cb'])]], None)],
 's13': [('rows', [[('5', 'mzB', ['cb']), ('5', 'zB', ['cb'])]], None)],
 's14': [('bodice', dict(straps=True, zipper=True, red=('top',)), None)],
 's15': [('bodice', dict(straps=True, zipper=True, red=('top',)), None)],
 's16': [('bodice', dict(straps=True, zipper=True, red=('top',)), 'dress'), ('bodice', dict(lining=True, red=('top',)), 'lin')],
 's17': [('bodice', dict(lining=True, red=('top',)), 'lin')],
 's18': [('bodice', dict(lining=True, red=('cb',)), 'lin')],
 's19': [('rows', [[('7', 'o', ['side'])], [('8', 'o', ['side'])], [('7', 'ol', ['side'])], [('8', 'ol', ['side'])]], None)],
 's20': [('rows', [[('7', 'op', ['top'])], [('8', 'op', ['top'])], [('7', 'ol', ['top'])], [('8', 'ol', ['top'])]], None)],
 's21': 'pleat',
 's22': [('bodice', dict(straps=True, zipper=True, red=('bottom',)), None), ('rows', [[('7', 'op', ['top'])], [('8', 'op', ['top'])]], None)],
 's23': [('bodice', dict(lining=True, red=('bottom',)), 'lin')],
 's24': [('rows', [[('7', 'ol', ['hem'])], [('8', 'ol', ['hem'])]], None)],
 's25': 'dress'}

a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Odette dress in my size', desc='My own pattern for a short lined dress with a straight top edge, thin straps, princess seams and soft pleats, drafted from Dressmaking Amóre’s video: the PDF, the fabric, where each piece goes, and every sewing step for a beginner. It reads itself aloud.',
  cover=dict(h='Odette dress', lead='A short lined dress: a fitted bodice with a straight top edge, thin double straps, princess seams, a dropped seam and a skirt of soft pleats.',
             how='Use Next and Back, or the arrow keys. Listen reads the page aloud.', level='A close-fitting lined bodice, an eased bust seam, an invisible zip and twelve pleats. Try it on as you go.', who='Dressmaking Amóre on YouTube'),
  fabric=dict(h='The fabric', lead='A fabric outside and a lining inside. The dress in the video is pale blue satin.',
              rows=[('Good', 'A smooth woven fabric with some body that doesn’t stretch: satin (duchess or crepe-back), silk, crepe, cotton sateen, linen or a light denim.'),
                    ('Weight', 'Light to medium: about 120 to 250 g per square metre. The pleats should stand out a little, not hang flat.'),
                    ('Avoid', 'Stretchy knits like jersey, very thin floaty fabric like chiffon or georgette, and thick stiff fabric like canvas.'),
                    ('Test it', 'Pin a scrap and pull the pin out. Satin often keeps the hole: then pin only inside the seam allowance.')],
              extra=[('Lining', '{l} of lining, 140 or 150 cm wide: viscose (Bemberg), cupro or a polyester lining.'), ('Interfacing', 'Light woven fusible interfacing, 90 cm wide: {i}.'),
                     ('Zip', 'One invisible zip, {z} or longer, the colour of the fabric, and an invisible zip foot for your machine.'),
                     ('Top edge', '1 m of stay tape, or a strip of silk organza 2 cm wide. It keeps the top edge from stretching.'),
                     ('Also', 'A loop turner for the straps, a spool of polyester thread the colour of the fabric, and a new fine needle.')],
              tip='Each amount is the shortest layout on fabric folded in two, and 10% more for washing and for straightening the ends. In the fabric every piece points the same way: satin looks lighter or darker upside down.'),
  credit=dict(h='Where it comes from', lines=['The Odette dress is by Dressmaking Amóre. Her video shows how she sews it: {video}.',
              'She sells the pattern in every size, with her own instructions: {shop}.',
              'This is not her pattern. It is my own, drafted in my size from what her video shows, on the bodice I had already fitted for the Chantelle dress. The drawings and the words are my own too.'],
              tip='Nobody has sewn this pattern yet. Sew the bodice once in cheap cotton and try it on first.', links=['her video on YouTube', 'her shop']),
  pdf=dict(h='The PDF', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance and the {hem} hem included (2 cm at the centre back, for the zip). Pages 1 to 6 are the instructions, the rest the pattern. Tap the name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide', 'Lining'], name='Odette dress', pieces='1 to 9'),
  look=dict(h='What you are making', lines=['A short dress, fully lined, in two parts: a fitted bodice and a pleated skirt, joined by a seam {drop} below the waist.',
            'The bodice has a straight top edge and two thin straps on each shoulder, piece 6. Princess seams run down the front, pieces 1 and 3, and the back, pieces 4 and 5.',
            'A small curved piece, 2, sits above the bust on each side and shapes it.',
            'The skirt, pieces 7 and 8, is {skirt} long. Twelve inverted pleats of {pleat} + {pleat} sit on every seam of the bodice and between them. They are not pressed, so they stand out softly.',
            'An invisible zip closes the centre back. The lining is the same dress again, inside, without straps.']),
  pieces=dict(h='The 9 pieces', names=['Centre front', 'Bust piece', 'Side front', 'Side back', 'Centre back', 'Strap', 'Front skirt', 'Back skirt', 'Zip strip'],
              cut=['Fabric 1 on the fold, lining 1 on the fold', 'Fabric 2, lining 2', 'Fabric 2, lining 2', 'Fabric 2, lining 2', 'Fabric 2, lining 2', 'Fabric, a strip cut twice through both layers: 4',
                   'Fabric 1 on the fold, lining 1 on the fold, shorter', 'Fabric 1 on the fold, lining 1 on the fold, shorter', 'Interfacing, once through both layers: 2'],
              tip='6 and 9 are plain strips: no paper, draw them on the fabric with a ruler. Measure each paper piece once it is taped: across at its widest and along its grain arrow. More than 3 mm off? The pages were not printed at 100%.'),
  words2=dict(h='Words for this dress', words=[('Bodice', 'The top part of the dress, from the top edge down to the dropped seam.'), ('Princess seam', 'A long curved seam from the top edge down. It shapes the bodice to the body without darts.'),
              ('Bust piece', 'Piece 2: the small curved piece above the bust, on each side of the front.'), ('Ease in', 'Sew a slightly longer edge to a shorter one, spreading the extra evenly so no little pleats form.'),
              ('Lining', 'A second, thin dress inside. The inside is smooth and nothing scratches.'), ('Invisible zip', 'A zip that hides in the seam: from outside you see only its pull.'),
              ('Stay tape', 'A thin tape that doesn’t stretch, sewn into the top edge so it keeps its length.'), ('Staystitch', 'A line of stitches through one layer, just inside the seam line, so an edge doesn’t stretch.'),
              ('Baste', 'Sew with long stitches to hold layers together for now.'), ('Inverted pleat', 'Two folds that meet in the middle on the outside. The extra fabric is folded away behind them.'),
              ('Snip a curve', 'Make small cuts into the seam allowance of a curve, up to 3 mm from the stitches, so it lies flat.'), ('Loop turner', 'A long wire with a little hook at the end, to turn a narrow tube right side out.')]),
  tools=dict(h='Tools', lines=['A sewing machine with its normal foot, a zipper foot and an invisible zip foot.', 'A new fine needle, size 70 or 75: Microtex is best for satin. A loop turner for the straps.',
             'Fabric scissors, paper scissors, and small sharp scissors for the notches.', 'Fine pins, a tape measure, a long ruler, and chalk or a washable marker. Test it on a scrap first.',
             'An iron, an ironing board, a pressing cloth (a cotton tea towel works) and a rolled towel to press the curved seams on.', 'A hand sewing needle, a seam ripper, a printer and tape for the PDF.']),
  print=dict(h='Print and tape the PDF', lines=['Print page 1 at 100% or “Actual size”, with “Fit to page” switched off. Measure its square: it must be exactly 5 cm.',
             'If it is, print the rest the same way. From page 7 on are the pattern sheets: A has the bodice, pieces 1 to 5, and B the two skirts, 7 and 8.',
             'For each sheet, lay its pages out like the map on page 4. Cut off the right and the bottom margin of each page on the thin frame line.',
             'Lay that cut edge on the frame line of the next page, so the two halves of each numbered diamond meet, and tape. Then cut the pieces out on the solid outer line.']),
  fit=dict(h='Check the fit first', lines=['Bust: {be} more than mine. Her pattern has {hb}: satin doesn’t give, so I left a little more.',
           'Waist: {we} more than mine. The top edge lies close above the bust, so the dress stays up. The dropped seam is just loose enough to pull over the hips.',
           'This dress fits close. Sew the bodice once in cheap cotton, pieces 1 to 5, and try it on with the centre back pinned at 2 cm, as the step “Try it on” shows.',
           'Longer or shorter: cut paper pieces 7 and 8 across, halfway down, and add or take away the same amount on both.'],
           tip='Too tight or too loose? Let out or take in the side and princess seams, the same on both sides and on the lining too.'),
  fold=dict(h='Fold the fabric', lines=['Satin: read the label. Many satins should not be washed: just iron it on the wrong side, under the pressing cloth. Washable fabric and the lining: wash, dry and iron them first.',
            'Fold it in two lengthways, selvedge on selvedge, right side inside. The fold is now along one side, the two selvedges along the other.',
            'Pieces 1, 7 and 8 go with their FOLD edge exactly on the fold. Don’t cut along it: opened out, each is one whole piece.',
            'Every other piece is cut once through both layers. That gives a left and a right.'],
            tip='Satin slides. Pin the two layers together along the selvedges and across every 20 cm before you lay the pieces.'),
  cut140=dict(h='Fabric 140 cm wide: where each piece goes', lines=['Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there. “Top” is the top edge of each piece.',
              'Every piece lies with its top towards the cut end: satin looks lighter or darker the other way up.',
              'Strap 6 is a strip of {strap}: draw it with a ruler and cut it twice through both layers. That makes four straps.'],
              tip='Grain arrow: measure from both of its ends to the fold. The two must be the same.'),
  cut150=dict(h='Fabric 150 cm wide: where each piece goes', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}. The numbers along the top are cm from the cut end.',
              'Table: measure from the cut end along the selvedge, and from the fold across. Put the nearest edge of the piece there.',
              'Every piece points the same way, as on 140 cm fabric. Strap 6: {strap}, cut twice through both layers.']),
  lin140=dict(h='Lining 140 cm wide: where each piece goes', lines=['Fold the lining like the fabric. Pieces 1 to 5 are the same paper pieces. The skirts 7 and 8 are cut on their LINING line: fold the paper back there.',
              'Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}.',
              'The lining has no straps. Some pieces lie with their top away from the cut end: that is fine for lining.'],
              tip='Lining slides even more than satin: pin often, and cut with long smooth cuts.'),
  lin150=dict(h='Lining 150 cm wide: where each piece goes', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}.',
              'Pieces 1 to 5 as in the fabric, the skirts 7 and 8 on their LINING line. No straps.']),
  inter=dict(h='The interfacing', lines=['Fold the interfacing in two, glue side inside: the glue side feels rough or shiny.',
             'Draw strip 9, {strip}, with a ruler and cut it once through both layers: two strips.', 'They take {L}: buy {B}. They go on the centre back of the two fabric 5s, where the zip goes.']),
  mark=dict(h='Cut out and mark', lines=['Cut on the solid line, through both layers, with long smooth cuts. Satin frays: handle the pieces gently.', 'Snip every notch 3 mm into the edge. Not deeper.',
            'Pieces 7 and 8: snip each PLEAT FOLD line and each MIDDLE line at the top edge. That is all you need: the pleats are only folded at the top.',
            'Snip the strap marks at the top of 1, 2 and 5, and the zip notch on the centre back of each 5.', 'Leave the paper pinned to each piece until you sew it, so you know which is which.']),
  s1=dict(h='Before you sew', lines=['Put a new fine needle in the machine, size 70 or 75. Set a straight stitch, length 2.5.', 'Sew a test seam on two scraps of the fabric. If it puckers, make the stitch a little longer.',
          'Sew 1.5 cm from the edge, 2 cm at the centre back, unless a step says otherwise. At both ends of every seam, sew 3 stitches back and forward again.',
          'Pin only inside the seam allowance: pins can leave holes in satin.'],
          tip='Press every seam after you sew it, on the wrong side, under the pressing cloth. Test the iron on a scrap first.'),
  s2=dict(h='Interfacing on the zip edges', lines=['Take the two fabric 5s and the two interfacing strips 9.', 'Lay a strip glue side down on the wrong side of a 5, along the centre back edge, level with it.',
          'Cover it with the pressing cloth and press 10 seconds in each place, without sliding the iron.', 'Do the same on the other 5. The strips hold the zip firm.']),
  s3=dict(h='Zigzag the skirt edges', lines=['Zigzag the two side edges and the hem of the fabric skirts 7 and 8, one layer at a time.',
          'Sew close to the edge, so the zigzag just catches it.', 'Satin frays a lot: do it now, before you handle the skirts more.', 'The lining skirts come later, after their side seams.']),
  s4=dict(h='The bust seams', lines=['Lay a 2 on a 3, right sides together, along the curved bust edge. Match the middle notches.',
          'Pin the two ends and the notch. Edge 2 is {bs} longer: spread the extra evenly and pin every 2 cm.',
          'Sew with 2 underneath, against the machine: it eases the extra in. Go slowly and keep the edges level.',
          'Snip into the allowance every 1.5 cm, up to 3 mm from the stitches. Press it towards 2. Do the other side the same way.'],
          tip='Done right, the seam is smooth, with no little pleats. A pleat? Unpick 5 cm and sew it again.'),
  s5=dict(h='The front princess seams', lines=['Each 2 and 3 is now one piece with a long princess edge. Lay it on 1, right sides together, the princess edges level.',
          'Match the top, the notches and the bottom. Pin every 5 cm.', 'Sew from the top down to the bottom. Do the other side the same way.',
          'Where 1 curves in at the waist, snip its allowance every 2 cm. Press the seams open over a rolled towel.']),
  s6=dict(h='The back princess seams', lines=['Lay a 4 on a 5, right sides together, the princess edges level. Match the top, the notches and the bottom. Pin.',
          'Sew from the top down. Do the other 4 and 5 the same way.', 'Snip the curve at the waist and press the seams open over a rolled towel.', 'You now have one front and two backs.']),
  s7=dict(h='The side seams, for now', lines=['Set the longest stitch, 4 or 5: it is easy to unpick.', 'Lay the front on a back, right sides together, the side edges level and the notches matched. Pin.',
          'Sew from the top down. Do the other side the same way.', 'The centre back stays open.']),
  s8=dict(h='Try it on', lines=['Put the bodice on, right side out. Ask someone to pin the centre back closed on the sewing line, 2 cm from the edges.',
          'The top edge should lie close against you above the bust, without gaping. The waist sits close, but you can breathe and sit.',
          'Gaping or loose? Pin the side seams, or the princess seams, a little deeper, the same on both sides. Tight? Let them out.',
          'Mark the new lines with chalk, take it off and sew the side seams with the normal stitch. Press them open.'],
          tip='Write down what you changed: the lining gets the same changes.'),
  s9=dict(h='The top edge', lines=['Lay the bodice flat, right side up. The top edge should run in one smooth line across the seams.',
          'Where a seam sticks up or dips, trim it level with a long ruler. Take off only a few millimetres.',
          'Staystitch: sew all along the top edge, 1.2 cm from the edge. It stops the edge stretching while you work.']),
  s10=dict(h='The lining bodice', lines=['Sew the lining pieces 1 to 5 like the dress: the bust seams, the princess seams, then the side seams with the changes from the try-on.',
           'No interfacing and no staystitching.', 'Close the lining’s centre back from the bottom up to the zip notch, 2 cm from the edge. Above it, it stays open.', 'Press all the seams open.']),
  s11=dict(h='The straps', lines=['Fold a strip 6 in half lengthways, right sides together.', 'Sew {sf} from the fold, all along. Trim the allowance to 3 mm.',
           'Push the loop turner through the tube, hook the far end and pull it gently back: the strap turns right side out.', 'Roll the seam to one edge and press. Make four straps.']),
  s12=dict(h='The invisible zip', lines=['Open the zip. Iron its teeth flat from the back with a cool iron, so they uncurl.',
           'Lay one side face down on the right side of a fabric 5: the teeth on the sewing line, 2 cm from the edge, the top stop 2 cm below the top edge. Pin down to the zip notch.',
           'With the invisible zip foot, sew in the groove next to the teeth, from the top down to the notch.',
           'Close the zip and mark where the top edge and the seams meet the other side. Open it and sew the other side the same way.'],
           tip='Closed, the top edges must be level and the seams must meet.'),
  s13=dict(h='Below the zip', lines=['Close the zip and pull its loose end away from the seam.', 'Change to the zipper foot. Pin the two 5s right sides together below the zip.',
           'Sew from 1 cm above the end of the zip stitching, just outside it, down to the bottom, 2 cm from the edge. Press open.',
           'Shorten the zip: sew across its teeth by hand 2 cm below the notch, cut it 1 cm below that and wrap the end in a scrap of lining.']),
  s14=dict(h='The straps on', lines=['Pin a strap at each front strap mark, two on each side: on the right side, the raw end level with the top edge, the strap hanging down over the bodice.',
           'Baste them 1 cm from the edge.', 'Try the bodice on. Bring the straps over your shoulders and pin their ends at the back strap marks. Check in a mirror: the top edge must not pull up.',
           'Take it off. Cut each strap 2 cm past the edge, and baste the back ends the same way, hanging down.']),
  s15=dict(h='Stay tape on the top edge', lines=['Measure the top edge on its sewing line, from the zip on one side to the zip on the other. Cut the stay tape that long.',
           'Lay it on the wrong side of the bodice along the top edge, its middle on the sewing line, 1.5 cm from the edge.',
           'Pin it without stretching the bodice. Baste it 1 cm from the edge.']),
  s16=dict(h='The lining on the top edge', lines=['Turn the lining bodice wrong side out. Slip it over the dress bodice: right sides together, top edges level.',
           'Match the side seams and the princess seams. The straps are in between, hanging down. Pin.',
           'Sew the top edge 1.5 cm from the edge, from the zip on one side to the zip on the other: start and stop on the zip stitching, 2 cm from the centre back edges.']),
  s17=dict(h='Trim, understitch, turn', lines=['Trim the top seam allowance to 5 mm.', 'Fold the lining up, away from the dress, with both allowances under it. Sew them to the lining, 3 mm from the seam, as far as you can towards the zip.',
           'Turn the lining to the inside. Press the top edge with the seam rolled 2 mm inside, so the lining doesn’t show.', 'Pull the straps up: they now go up over the shoulders.']),
  s18=dict(h='The lining at the zip', lines=['At each centre back, fold the lining’s edge under, so the fold lies 3 mm from the zip teeth.',
           'Pin it on the zip tape, from the top down to the end of the lining opening.', 'Sew it to the tape by hand with small stitches. Keep the lining away from the teeth.',
           'Close the zip: it must run freely, with no lining caught.']),
  s19=dict(h='The skirt side seams', lines=['Lay the fabric 7 on 8, right sides together, the side edges level and the notches matched. Pin every 10 cm.',
           'Sew both side seams from the top down to the hem. Press them open.', 'Do the same with the lining 7 and 8. Zigzag its two allowances together and press them towards the back.',
           'You now have two round skirts: one of fabric, one of lining.']),
  s20=dict(h='The lining in the skirt', lines=['Keep the fabric skirt right side out. Put the lining skirt inside it, right side out too: the two wrong sides now face each other.',
           'Match the side seams and the top edges. The lining ends {lu} above the hem of the dress.', 'Pin, and baste the two top edges together, 1 cm from the edge.']),
  s21=dict(h='The pleats', lines=['Work on the right side, through both layers. Start at a side seam: it is the middle of a pleat.',
           'Fold the fabric on the PLEAT FOLD snip beside it and bring the fold over to the seam. Do the same from the other side: the two folds meet on the seam. Pin.',
           'Fold a pleat the same way at every MIDDLE snip: the centre front, the centre back, the princess lines and the ones between. Twelve in all.',
           'Baste across the top, 1 cm from the edge. Don’t press the pleats: they should fall softly.']),
  s22=dict(h='The skirt on the bodice', lines=['Turn the skirt wrong side out. Fold the bodice lining up, out of the way.',
           'Slip the bodice, right side out and upside down, into the skirt: its bottom edge on the top edge of the skirt, right sides together.',
           'Each pleat middle goes on its seam: side seams, princess seams, the centre front and the centre back. Pin all round.',
           'Sew 1.5 cm from the edge. Zigzag the allowances together and press them up, towards the bodice, with only the tip of the iron.']),
  s23=dict(h='The lining at the waist', lines=['Turn the dress right side out, the bodice lining down inside.', 'Fold the bottom edge of the bodice lining under 1.2 cm. Pin the fold just over the skirt seam, covering it.',
           'Sew it by hand with small stitches that catch only the seam allowance: nothing shows outside.']),
  s24=dict(h='The lining hem', lines=['Turn the lining hem up 1 cm to the wrong side and press. Turn it up 1 cm again and press.', 'Sew close to the inner fold, all round.',
           'The lining now ends {lu} above the hem of the dress.']),
  s25=dict(h='The hem', lines=['Try the dress on with the shoes you will wear, and check the length in a mirror.', 'Turn the hem up {hem} to the wrong side, over the zigzag. Press only the very edge, lightly.',
           'Pin and sew it 2 cm from the fold, by machine, or by hand with small stitches.', 'Don’t press the pleats flat. Hang the dress up. Done!'])),
 'it': dict(title='Vestito Odette nella mia taglia', desc='Il mio cartamodello per un vestito corto foderato con il bordo dritto, spalline sottili, cuciture princesse e pieghe morbide, ricavato dal video di Dressmaking Amóre: il PDF, la stoffa, dove va ogni pezzo e ogni passo di cucito per chi comincia. Si legge ad alta voce.',
  cover=dict(h='Vestito Odette', lead='Un vestito corto foderato: corpetto aderente con il bordo dritto, doppie spalline sottili, cuciture princesse, una cucitura sotto la vita e una gonna a pieghe morbide.',
             how='Usa Avanti e Indietro, o i tasti freccia. Ascolta legge la pagina ad alta voce.', level='Un corpetto aderente foderato, una cucitura del seno da accompagnare, una zip invisibile e dodici pieghe. Provalo mentre cuci.', who='Dressmaking Amóre su YouTube'),
  fabric=dict(h='La stoffa', lead='Una stoffa fuori e una fodera dentro. Il vestito del video è in raso azzurro chiaro.',
              rows=[('Va bene', 'Un tessuto liscio, non elastico, con un po’ di corpo: raso (duchesse o crêpe satin), seta, crêpe, raso di cotone, lino o un denim leggero.'),
                    ('Peso', 'Da leggero a medio: da circa 120 a 250 g al metro quadro. Le pieghe devono staccarsi un po’, non cadere piatte.'),
                    ('Evita', 'Le maglie elastiche come il jersey, le stoffe sottilissime e svolazzanti come chiffon o georgette, e quelle spesse e rigide come la tela.'),
                    ('Prova', 'Appunta uno scampolo e togli lo spillo. Il raso spesso tiene il buco: allora appunta solo dentro il margine di cucitura.')],
              extra=[('Fodera', '{l} di fodera, alta 140 o 150 cm: viscosa (Bemberg), cupro o una fodera di poliestere.'), ('Teletta', 'Teletta adesiva tessuta leggera, alta 90 cm: {i}.'),
                     ('Zip', 'Una zip invisibile da {z} o più, del colore della stoffa, e il piedino per zip invisibile della tua macchina.'),
                     ('Bordo in alto', '1 m di nastro di sostegno, o una striscia di organza di seta larga 2 cm. Non lascia allargare il bordo in alto.'),
                     ('Poi', 'Un girasbieco per le spalline, un rocchetto di filo di poliestere del colore della stoffa e un ago nuovo sottile.')],
              tip='Ogni quantità è la disposizione più corta sulla stoffa piegata in due, più il 10% per il lavaggio e per raddrizzare i bordi. Sulla stoffa tutti i pezzi vanno nello stesso verso: il raso capovolto sembra più chiaro o più scuro.'),
  credit=dict(h='Da dove viene', lines=['Il vestito Odette è di Dressmaking Amóre. Il suo video mostra come lo cuce: {video}.',
              'Vende il cartamodello in tutte le taglie, con le sue istruzioni: {shop}.',
              'Questo non è il suo cartamodello. È il mio, disegnato nella mia taglia da quello che si vede nel video, sul corpetto già adattato per il vestito Chantelle. Anche i disegni e le parole sono miei.'],
              tip='Nessuno ha ancora cucito questo cartamodello. Cuci prima il corpetto in cotone economico e provalo.', links=['il suo video su YouTube', 'il suo negozio']),
  pdf=dict(h='Il PDF', lead='In grandezza reale su fogli A4, solo nero, con 1,5 cm di margine di cucitura e {hem} di orlo già compresi (2 cm al centro dietro, per la zip). Le pagine da 1 a 6 sono le istruzioni, le altre il cartamodello. Tocca il nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm', 'Fodera'], name='Vestito Odette', pieces='da 1 a 9'),
  look=dict(h='Cosa stai cucendo', lines=['Un vestito corto, tutto foderato, in due parti: un corpetto aderente e una gonna a pieghe, unite da una cucitura {drop} sotto la vita.',
            'Il corpetto ha il bordo in alto dritto e due spalline sottili su ogni spalla, il pezzo 6. Le cuciture princesse scendono davanti, pezzi 1 e 3, e dietro, pezzi 4 e 5.',
            'Un piccolo pezzo curvo, il 2, sta sopra il seno da ogni lato e gli dà la forma.',
            'La gonna, pezzi 7 e 8, è lunga {skirt}. Dodici pieghe rovesciate da {pleat} + {pleat} cadono su ogni cucitura del corpetto e in mezzo. Non sono stirate, così si aprono morbide.',
            'Una zip invisibile chiude il centro dietro. La fodera è lo stesso vestito di nuovo, dentro, senza spalline.']),
  pieces=dict(h='I 9 pezzi', names=['Centro davanti', 'Pezzo del seno', 'Fianco davanti', 'Fianco dietro', 'Centro dietro', 'Spallina', 'Gonna davanti', 'Gonna dietro', 'Striscia per la zip'],
              cut=['Stoffa 1 sulla piega, fodera 1 sulla piega', 'Stoffa 2, fodera 2', 'Stoffa 2, fodera 2', 'Stoffa 2, fodera 2', 'Stoffa 2, fodera 2', 'Stoffa, una striscia tagliata due volte sui due strati: 4',
                   'Stoffa 1 sulla piega, fodera 1 sulla piega, più corta', 'Stoffa 1 sulla piega, fodera 1 sulla piega, più corta', 'Teletta, una volta sui due strati: 2'],
              tip='Il 6 e il 9 sono strisce semplici: niente carta, disegnale sulla stoffa con il righello. Misura ogni pezzo di carta quando è incollato: nel punto più largo e lungo la freccia del drittofilo. Più di 3 mm di differenza? Le pagine non sono state stampate al 100%.'),
  words2=dict(h='Parole di questo vestito', words=[('Corpetto', 'La parte alta del vestito, dal bordo in alto fino alla cucitura sotto la vita.'), ('Cucitura princesse', 'Una lunga cucitura curva che scende dal bordo in alto. Modella il corpetto sul corpo senza pinces.'),
              ('Pezzo del seno', 'Il pezzo 2: il piccolo pezzo curvo sopra il seno, da ogni lato del davanti.'), ('Accompagnare', 'Cucire un bordo un po’ più lungo su uno più corto, distribuendo la stoffa in più perché non si formino piegoline.'),
              ('Fodera', 'Un secondo vestito sottile dentro. L’interno è liscio e niente pizzica.'), ('Zip invisibile', 'Una zip che si nasconde nella cucitura: da fuori si vede solo il cursore.'),
              ('Nastro di sostegno', 'Un nastro sottile che non si allunga, cucito nel bordo in alto perché resti della sua misura.'), ('Cucitura di sostegno', 'Una fila di punti su un solo strato, appena dentro la linea di cucitura, perché il bordo non si allarghi.'),
              ('Imbastire', 'Cucire con punti lunghi per tenere insieme gli strati per ora.'), ('Piega rovesciata', 'Due pieghe che si toccano al centro, fuori. La stoffa in più è piegata dietro.'),
              ('Tagliare una curva', 'Fare piccoli tagli nel margine di una curva, fino a 3 mm dai punti, perché stia piatta.'), ('Girasbieco', 'Un lungo filo di metallo con un gancetto in fondo, per rivoltare un tubicino di stoffa.')]),
  tools=dict(h='Attrezzi', lines=['Una macchina da cucire con il piedino normale, il piedino per zip e quello per zip invisibile.', 'Un ago nuovo sottile, numero 70 o 75: per il raso il migliore è il Microtex. Un girasbieco per le spalline.',
             'Forbici da stoffa, forbici da carta, e forbicine appuntite per le tacche.', 'Spilli sottili, un metro da sarta, un righello lungo, e gesso o un pennarello lavabile. Provalo prima su uno scampolo.',
             'Un ferro da stiro, l’asse, un panno da stiro (va bene uno strofinaccio di cotone) e un asciugamano arrotolato per stirare le cuciture curve.', 'Un ago da cucito a mano, uno scucitore, una stampante e del nastro adesivo per il PDF.']),
  print=dict(h='Stampa e incolla il PDF', lines=['Stampa la pagina 1 al 100% o “Dimensioni effettive”, con “Adatta alla pagina” spento. Misura il quadrato: deve essere esattamente 5 cm.',
             'Se lo è, stampa il resto nello stesso modo. Dalla pagina 7 ci sono i fogli del cartamodello: A ha il corpetto, pezzi da 1 a 5, e B le due gonne, 7 e 8.',
             'Per ogni foglio, disponi le pagine come nella mappa a pagina 4. Taglia il margine destro e quello in basso di ogni pagina sulla sottile linea della cornice.',
             'Metti quel bordo tagliato sulla linea della cornice della pagina vicina, in modo che le due metà di ogni rombo numerato combacino, e incolla. Poi ritaglia i pezzi sulla linea esterna continua.']),
  fit=dict(h='Prima controlla la vestibilità', lines=['Seno: {be} più del mio. Il suo cartamodello ha {hb}: il raso non cede, così ho lasciato un po’ di più.',
           'Vita: {we} più della mia. Il bordo in alto sta aderente sopra il seno, così il vestito non scende. La cucitura sotto la vita è larga quanto basta per passare sui fianchi.',
           'Questo vestito è aderente. Cuci il corpetto una volta in cotone economico, pezzi da 1 a 5, e provalo con il centro dietro chiuso con gli spilli a 2 cm, come mostra il passo “Provalo”.',
           'Più lungo o più corto: taglia i pezzi di carta 7 e 8 di traverso, a metà altezza, e aggiungi o togli la stessa misura su tutti e due.'],
           tip='Troppo stretto o troppo largo? Allarga o stringi i fianchi e le cuciture princesse, uguale dai due lati e anche nella fodera.'),
  fold=dict(h='Piega la stoffa', lines=['Raso: leggi l’etichetta. Molti rasi non si lavano: stiralo solo sul rovescio, sotto il panno da stiro. Una stoffa lavabile e la fodera: prima lavale, asciugale e stirale.',
            'Piegala in due per il lungo, cimosa su cimosa, dritto dentro. Ora la piega è su un lato e le due cimose sull’altro.',
            'I pezzi 1, 7 e 8 vanno con il bordo FOLD esattamente sulla piega. Non tagliare lì: aperto, ognuno è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta sui due strati. Così ottieni un sinistro e un destro.'],
            tip='Il raso scivola. Appunta i due strati insieme lungo le cimose e di traverso ogni 20 cm, prima di appoggiare i pezzi.'),
  cut140=dict(h='Stoffa alta 140 cm: dove va ogni pezzo', lines=['Piegata, è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo. “Sopra” è il bordo in alto di ogni pezzo.',
              'Ogni pezzo sta con il sopra verso il bordo tagliato: il raso nell’altro verso sembra più chiaro o più scuro.',
              'La spallina 6 è una striscia di {strap}: disegnala con il righello e tagliala due volte sui due strati. Così hai quattro spalline.'],
              tip='Drittofilo: misura da tutte e due le punte della freccia fino alla piega. Le due misure devono essere uguali.'),
  cut150=dict(h='Stoffa alta 150 cm: dove va ogni pezzo', lines=['Piegata, è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}. I numeri in alto sono i cm dal bordo tagliato.',
              'Tabella: misura dal bordo tagliato lungo la cimosa, e dalla piega di traverso. Metti lì il bordo più vicino del pezzo.',
              'Tutti i pezzi vanno nello stesso verso, come sulla stoffa alta 140 cm. Spallina 6: {strap}, tagliata due volte sui due strati.']),
  lin140=dict(h='Fodera alta 140 cm: dove va ogni pezzo', lines=['Piega la fodera come la stoffa. I pezzi da 1 a 5 sono gli stessi pezzi di carta. Le gonne 7 e 8 si tagliano sulla loro linea LINING: piega indietro la carta lì.',
              'Piegata, è larga 70 cm. I pezzi occupano {L} della lunghezza: compra {B}.',
              'La fodera non ha spalline. Alcuni pezzi stanno con il sopra lontano dal bordo tagliato: per la fodera va bene.'],
              tip='La fodera scivola ancora più del raso: appunta spesso e taglia con tagli lunghi e regolari.'),
  lin150=dict(h='Fodera alta 150 cm: dove va ogni pezzo', lines=['Piegata, è larga 75 cm. I pezzi occupano {L} della lunghezza: compra {B}.',
              'I pezzi da 1 a 5 come nella stoffa, le gonne 7 e 8 sulla loro linea LINING. Niente spalline.']),
  inter=dict(h='La teletta', lines=['Piega la teletta in due, lato colla dentro: il lato colla è ruvido o lucido.',
             'Disegna la striscia 9, {strip}, con il righello e tagliala una volta sui due strati: due strisce.', 'Occupano {L}: compra {B}. Vanno sul centro dietro dei due 5 di stoffa, dove va la zip.']),
  mark=dict(h='Taglia e segna', lines=['Taglia sulla linea continua, sui due strati, con tagli lunghi e regolari. Il raso si sfilaccia: tocca i pezzi con delicatezza.', 'Fai un taglietto di 3 mm in ogni tacca. Non più profondo.',
            'Pezzi 7 e 8: fai un taglietto su ogni linea PLEAT FOLD e su ogni linea MIDDLE, sul bordo in alto. Basta così: le pieghe si piegano solo in alto.',
            'Fai un taglietto sui segni delle spalline in alto su 1, 2 e 5, e sulla tacca della zip al centro dietro di ogni 5.', 'Lascia la carta appuntata su ogni pezzo finché non lo cuci, così sai quale è quale.']),
  s1=dict(h='Prima di cucire', lines=['Metti un ago nuovo sottile nella macchina, numero 70 o 75. Scegli il punto dritto, lunghezza 2,5.', 'Fai una cucitura di prova su due scampoli della stoffa. Se arriccia, allunga un po’ il punto.',
          'Cuci a 1,5 cm dal bordo, a 2 cm al centro dietro, se il passo non dice altro. All’inizio e alla fine di ogni cucitura, fai 3 punti indietro e poi di nuovo avanti.',
          'Appunta solo dentro il margine di cucitura: gli spilli possono lasciare buchi nel raso.'],
          tip='Stira ogni cucitura appena cucita, sul rovescio, sotto il panno da stiro. Prova prima il ferro su uno scampolo.'),
  s2=dict(h='La teletta sui bordi della zip', lines=['Prendi i due 5 di stoffa e le due strisce di teletta 9.', 'Appoggia una striscia con la colla in giù sul rovescio di un 5, lungo il bordo del centro dietro, pari al bordo.',
          'Copri con il panno da stiro e premi 10 secondi in ogni punto, senza far scivolare il ferro.', 'Fai lo stesso sull’altro 5. Le strisce tengono ferma la zip.']),
  s3=dict(h='Lo zigzag sui bordi della gonna', lines=['Fai lo zigzag sui due fianchi e sull’orlo delle gonne di stoffa 7 e 8, uno strato alla volta.',
          'Cuci vicino al bordo, così lo zigzag lo prende appena.', 'Il raso si sfilaccia molto: fallo adesso, prima di maneggiare ancora le gonne.', 'Le gonne di fodera vengono dopo, dopo i loro fianchi.']),
  s4=dict(h='Le cuciture del seno', lines=['Metti un 2 su un 3, dritto contro dritto, lungo il bordo curvo del seno. Fai combaciare le tacche centrali.',
          'Appunta le due estremità e la tacca. Il bordo del 2 è più lungo di {bs}: distribuisci la stoffa in più e appunta ogni 2 cm.',
          'Cuci con il 2 sotto, verso la macchina: lei lo accompagna. Vai piano e tieni i bordi pari.',
          'Fai dei taglietti nel margine ogni 1,5 cm, fino a 3 mm dai punti. Stiralo verso il 2. Fai lo stesso dall’altro lato.'],
          tip='Se è fatta bene, la cucitura è liscia, senza piegoline. Una piegolina? Scuci 5 cm e ricuci.'),
  s5=dict(h='Le cuciture princesse davanti', lines=['Ogni 2 e 3 ora è un pezzo unico con un lungo bordo princesse. Appoggialo sull’1, dritto contro dritto, i bordi princesse pari.',
          'Fai combaciare il sopra, le tacche e il sotto. Appunta ogni 5 cm.', 'Cuci dall’alto fino in fondo. Fai lo stesso dall’altro lato.',
          'Dove l’1 rientra in vita, fai dei taglietti nel suo margine ogni 2 cm. Stira le cuciture aperte su un asciugamano arrotolato.']),
  s6=dict(h='Le cuciture princesse dietro', lines=['Metti un 4 su un 5, dritto contro dritto, i bordi princesse pari. Fai combaciare il sopra, le tacche e il sotto. Appunta.',
          'Cuci dall’alto in giù. Fai lo stesso con l’altro 4 e l’altro 5.', 'Fai dei taglietti nella curva in vita e stira le cuciture aperte su un asciugamano arrotolato.', 'Ora hai un davanti e due dietro.']),
  s7=dict(h='I fianchi, per ora', lines=['Scegli il punto più lungo, 4 o 5: si scuce facilmente.', 'Metti il davanti su un dietro, dritto contro dritto, i bordi dei fianchi pari e le tacche una sull’altra. Appunta.',
          'Cuci dall’alto in giù. Fai lo stesso dall’altro lato.', 'Il centro dietro resta aperto.']),
  s8=dict(h='Provalo', lines=['Indossa il corpetto con il dritto fuori. Chiedi a qualcuno di chiudere il centro dietro con gli spilli sulla linea di cucitura, a 2 cm dai bordi.',
          'Il bordo in alto deve stare aderente sopra il seno, senza aprirsi. La vita sta aderente, ma respiri e ti siedi bene.',
          'Si apre o è largo? Appunta i fianchi, o le cuciture princesse, un po’ più dentro, uguale dai due lati. Stretto? Allargali.',
          'Segna le linee nuove con il gesso, toglilo e cuci i fianchi con il punto normale. Stirali aperti.'],
          tip='Scrivi cosa hai cambiato: la fodera riceve gli stessi cambiamenti.'),
  s9=dict(h='Il bordo in alto', lines=['Stendi il corpetto con il dritto in su. Il bordo in alto deve fare una linea liscia sopra le cuciture.',
          'Dove una cucitura sporge o scende, pareggiala con un righello lungo. Togli solo pochi millimetri.',
          'Cucitura di sostegno: cuci tutto il bordo in alto a 1,2 cm dal bordo. Così non si allarga mentre lavori.']),
  s10=dict(h='Il corpetto di fodera', lines=['Cuci i pezzi di fodera da 1 a 5 come il vestito: le cuciture del seno, le princesse, poi i fianchi con i cambiamenti della prova.',
           'Niente teletta e niente cucitura di sostegno.', 'Chiudi il centro dietro della fodera dal fondo fino alla tacca della zip, a 2 cm dal bordo. Sopra resta aperto.', 'Stira tutte le cuciture aperte.']),
  s11=dict(h='Le spalline', lines=['Piega una striscia 6 a metà per il lungo, dritto contro dritto.', 'Cuci a {sf} dalla piega, per tutta la lunghezza. Rifila il margine a 3 mm.',
           'Infila il girasbieco nel tubicino, aggancia l’estremità in fondo e tira piano indietro: la spallina si rivolta sul dritto.', 'Porta la cucitura su un bordo e stira. Fai quattro spalline.']),
  s12=dict(h='La zip invisibile', lines=['Apri la zip. Stira i dentini piatti dal rovescio con il ferro tiepido, così si distendono.',
           'Appoggia un lato a faccia in giù sul dritto di un 5 di stoffa: i dentini sulla linea di cucitura, a 2 cm dal bordo, il fermo in alto 2 cm sotto il bordo. Appunta fino alla tacca della zip.',
           'Con il piedino per zip invisibile, cuci nel solco accanto ai dentini, dall’alto fino alla tacca.',
           'Chiudi la zip e segna dove arrivano il bordo in alto e le cuciture sull’altro lato. Riaprila e cuci l’altro lato nello stesso modo.'],
           tip='Chiusa, i bordi in alto devono essere pari e le cuciture devono combaciare.'),
  s13=dict(h='Sotto la zip', lines=['Chiudi la zip e tira la sua coda lontano dalla cucitura.', 'Metti il piedino per zip. Appunta i due 5 dritto contro dritto sotto la zip.',
           'Cuci da 1 cm sopra la fine della cucitura della zip, appena all’esterno, fino in fondo, a 2 cm dal bordo. Stira aperto.',
           'Accorcia la zip: cuci a mano sopra i dentini 2 cm sotto la tacca, tagliala 1 cm più in giù e avvolgi la fine in un ritaglio di fodera.']),
  s14=dict(h='Le spalline al loro posto', lines=['Appunta una spallina su ogni segno delle spalline davanti, due per lato: sul dritto, l’estremità pari al bordo in alto, la spallina appesa in giù sul corpetto.',
           'Imbastiscile a 1 cm dal bordo.', 'Prova il corpetto. Porta le spalline sopra le spalle e appunta le estremità sui segni dietro. Guarda allo specchio: il bordo in alto non deve tirare su.',
           'Toglilo. Taglia ogni spallina 2 cm oltre il bordo e imbastisci le estremità dietro nello stesso modo, appese in giù.']),
  s15=dict(h='Il nastro sul bordo in alto', lines=['Misura il bordo in alto sulla linea di cucitura, dalla zip da un lato alla zip dall’altro. Taglia il nastro di sostegno di quella lunghezza.',
           'Appoggialo sul rovescio del corpetto lungo il bordo in alto, con il suo centro sulla linea di cucitura, a 1,5 cm dal bordo.',
           'Appuntalo senza tirare il corpetto. Imbastiscilo a 1 cm dal bordo.']),
  s16=dict(h='La fodera sul bordo in alto', lines=['Rivolta il corpetto di fodera sul rovescio. Infilalo sopra il corpetto del vestito: dritto contro dritto, i bordi in alto pari.',
           'Fai combaciare i fianchi e le cuciture princesse. Le spalline stanno in mezzo, appese in giù. Appunta.',
           'Cuci il bordo in alto a 1,5 cm dal bordo, dalla zip da un lato alla zip dall’altro: comincia e finisci sulla cucitura della zip, a 2 cm dai bordi del centro dietro.']),
  s17=dict(h='Rifila, impuntura interna, rivolta', lines=['Rifila il margine della cucitura in alto a 5 mm.', 'Apri la fodera verso l’alto, lontano dal vestito, con i due margini sotto. Cucili alla fodera, a 3 mm dalla cucitura, più vicino che puoi alla zip.',
           'Porta la fodera dentro. Stira il bordo in alto con la cucitura girata 2 mm verso l’interno, così la fodera non si vede.', 'Tira su le spalline: ora salgono sopra le spalle.']),
  s18=dict(h='La fodera alla zip', lines=['A ogni centro dietro, ripiega sotto il bordo della fodera, in modo che la piega stia a 3 mm dai dentini della zip.',
           'Appuntala sul nastro della zip, dall’alto fino alla fine dell’apertura della fodera.', 'Cucila al nastro a mano con punti piccoli. Tieni la fodera lontana dai dentini.',
           'Chiudi la zip: deve scorrere bene, senza prendere la fodera.']),
  s19=dict(h='I fianchi della gonna', lines=['Metti il 7 di stoffa sull’8, dritto contro dritto, i bordi dei fianchi pari e le tacche una sull’altra. Appunta ogni 10 cm.',
           'Cuci i due fianchi dall’alto fino all’orlo. Stirali aperti.', 'Fai lo stesso con il 7 e l’8 di fodera. Fai lo zigzag sui due margini insieme e stirali verso il dietro.',
           'Ora hai due gonne chiuse in tondo: una di stoffa e una di fodera.']),
  s20=dict(h='La fodera nella gonna', lines=['Tieni la gonna di stoffa con il dritto fuori. Metti dentro la gonna di fodera, anche lei con il dritto fuori: i due rovesci ora si guardano.',
           'Fai combaciare i fianchi e i bordi in alto. La fodera finisce {lu} sopra l’orlo del vestito.', 'Appunta e imbastisci insieme i due bordi in alto, a 1 cm dal bordo.']),
  s21=dict(h='Le pieghe', lines=['Lavora sul dritto, sui due strati. Comincia da un fianco: è il centro di una piega.',
           'Piega la stoffa sul taglietto PLEAT FOLD accanto e porta la piega sopra la cucitura. Fai lo stesso dall’altro lato: le due pieghe si toccano sulla cucitura. Appunta.',
           'Fai una piega nello stesso modo su ogni taglietto MIDDLE: il centro davanti, il centro dietro, le linee princesse e quelle in mezzo. Dodici in tutto.',
           'Imbastisci di traverso in alto, a 1 cm dal bordo. Non stirare le pieghe: devono cadere morbide.']),
  s22=dict(h='La gonna sul corpetto', lines=['Rivolta la gonna sul rovescio. Piega la fodera del corpetto in su, che non dia fastidio.',
           'Infila il corpetto, con il dritto fuori e a testa in giù, dentro la gonna: il suo bordo in basso sul bordo in alto della gonna, dritto contro dritto.',
           'Il centro di ogni piega va sulla sua cucitura: i fianchi, le princesse, il centro davanti e il centro dietro. Appunta tutto il giro.',
           'Cuci a 1,5 cm dal bordo. Fai lo zigzag sui margini insieme e stirali in su, verso il corpetto, solo con la punta del ferro.']),
  s23=dict(h='La fodera in vita', lines=['Rivolta il vestito sul dritto, con la fodera del corpetto giù dentro.', 'Ripiega sotto il bordo in basso della fodera del corpetto di 1,2 cm. Appunta la piega appena sopra la cucitura della gonna, coprendola.',
           'Cucila a mano con punti piccoli che prendono solo il margine: fuori non si vede niente.']),
  s24=dict(h='L’orlo della fodera', lines=['Ripiega l’orlo della fodera di 1 cm verso il rovescio e stira. Ripiegalo ancora di 1 cm e stira.', 'Cuci vicino alla piega interna, tutto il giro.',
           'Ora la fodera finisce {lu} sopra l’orlo del vestito.']),
  s25=dict(h='L’orlo', lines=['Prova il vestito con le scarpe che porterai e controlla la lunghezza allo specchio.', 'Ripiega l’orlo di {hem} verso il rovescio, sopra lo zigzag. Stira solo il bordo, leggermente.',
           'Appunta e cucilo a 2 cm dalla piega, a macchina, o a mano con punti piccoli.', 'Non stirare le pieghe piatte. Appendi il vestito. Fatto!'])),
 'de': dict(title='Odette-Kleid in meiner Größe', desc='Mein eigener Schnitt für ein kurzes gefüttertes Kleid mit gerader Oberkante, dünnen Trägern, Teilungsnähten und weichen Falten, nach dem Video von Dressmaking Amóre: das PDF, der Stoff, wo jedes Teil liegt, und jeder Nähschritt für Anfänger. Die Seite liest sich vor.',
  cover=dict(h='Odette-Kleid', lead='Ein kurzes gefüttertes Kleid: ein enges Oberteil mit gerader Oberkante, doppelte dünne Träger, Teilungsnähte, eine tiefe Taillennaht und ein Rock mit weichen Falten.',
             how='Mit Weiter und Zurück blättern, oder mit den Pfeiltasten. Anhören liest die Seite vor.', level='Ein enges gefüttertes Oberteil, eine eingehaltene Brustnaht, ein nahtverdeckter Reißverschluss und zwölf Falten. Probier beim Nähen an.', who='Dressmaking Amóre auf YouTube'),
  fabric=dict(h='Der Stoff', lead='Ein Stoff außen und ein Futter innen. Das Kleid im Video ist aus hellblauem Satin.',
              rows=[('Gut', 'Ein glatter, nicht dehnbarer Webstoff mit etwas Stand: Satin (Duchesse oder Crêpe-Satin), Seide, Crêpe, Baumwollsatin, Leinen oder leichter Denim.'),
                    ('Gewicht', 'Leicht bis mittel: etwa 120 bis 250 g pro Quadratmeter. Die Falten sollen etwas abstehen, nicht flach hängen.'),
                    ('Lieber nicht', 'Dehnbare Strickstoffe wie Jersey, sehr dünne fließende Stoffe wie Chiffon oder Georgette, und dicke steife wie Canvas.'),
                    ('Test', 'Steck eine Nadel in ein Reststück und zieh sie heraus. Satin behält oft das Loch: dann nur in der Nahtzugabe stecken.')],
              extra=[('Futter', '{l} Futterstoff, 140 oder 150 cm breit: Viskose (Bemberg), Cupro oder ein Polyesterfutter.'), ('Einlage', 'Leichte gewebte Bügeleinlage, 90 cm breit: {i}.'),
                     ('Reißverschluss', 'Ein nahtverdeckter Reißverschluss, {z} oder länger, in der Farbe des Stoffs, und ein Nahtverdeckt-Fuß für deine Maschine.'),
                     ('Oberkante', '1 m Formband, oder ein 2 cm breiter Streifen Seidenorganza. Er hält die Oberkante in Form.'),
                     ('Dazu', 'Ein Schlaufenwender für die Träger, eine Rolle Polyestergarn in der Farbe des Stoffs und eine neue feine Nadel.')],
              tip='Jede Menge ist die kürzeste Anordnung auf dem doppelt gelegten Stoff, und 10 % mehr fürs Waschen und zum Geradeschneiden der Enden. Im Stoff zeigen alle Teile in dieselbe Richtung: Satin wirkt verkehrt herum heller oder dunkler.'),
  credit=dict(h='Woher es kommt', lines=['Das Odette-Kleid ist von Dressmaking Amóre. Ihr Video zeigt, wie sie es näht: {video}.',
              'Sie verkauft den Schnitt in allen Größen, mit ihrer eigenen Anleitung: {shop}.',
              'Das ist nicht ihr Schnitt. Es ist mein eigener, in meiner Größe nach dem gezeichnet, was ihr Video zeigt, auf dem Oberteil, das schon für das Chantelle-Kleid angepasst war. Auch die Zeichnungen und die Worte sind meine.'],
              tip='Noch niemand hat diesen Schnitt genäht. Näh das Oberteil zuerst einmal aus billiger Baumwolle und probier es an.', links=['ihr Video auf YouTube', 'ihr Shop']),
  pdf=dict(h='Das PDF', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe und {hem} Saum (2 cm in der hinteren Mitte, für den Reißverschluss). Die Seiten 1 bis 6 sind die Anleitung, der Rest der Schnitt. Tipp auf den Namen, um es zu laden.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit', 'Futter'], name='Odette-Kleid', pieces='1 bis 9'),
  look=dict(h='Was du nähst', lines=['Ein kurzes Kleid, ganz gefüttert, in zwei Teilen: ein enges Oberteil und ein Faltenrock, verbunden durch eine Naht {drop} unter der Taille.',
            'Das Oberteil hat eine gerade Oberkante und zwei dünne Träger auf jeder Schulter, Teil 6. Teilungsnähte laufen vorn hinunter, Teile 1 und 3, und hinten, Teile 4 und 5.',
            'Ein kleines rundes Teil, die 2, sitzt auf jeder Seite über der Brust und formt sie.',
            'Der Rock, Teile 7 und 8, ist {skirt} lang. Zwölf Kellerfalten von {pleat} + {pleat} sitzen auf jeder Naht des Oberteils und dazwischen. Sie werden nicht gebügelt, so stehen sie weich ab.',
            'Ein nahtverdeckter Reißverschluss schließt die hintere Mitte. Das Futter ist dasselbe Kleid noch einmal, innen, ohne Träger.']),
  pieces=dict(h='Die 9 Teile', names=['Vordere Mitte', 'Brustteil', 'Seitenteil vorn', 'Seitenteil hinten', 'Hintere Mitte', 'Träger', 'Rock vorn', 'Rock hinten', 'Reißverschlussstreifen'],
              cut=['Stoff 1 im Bruch, Futter 1 im Bruch', 'Stoff 2, Futter 2', 'Stoff 2, Futter 2', 'Stoff 2, Futter 2', 'Stoff 2, Futter 2', 'Stoff, ein Streifen, zweimal durch beide Lagen: 4',
                   'Stoff 1 im Bruch, Futter 1 im Bruch, kürzer', 'Stoff 1 im Bruch, Futter 1 im Bruch, kürzer', 'Einlage, einmal durch beide Lagen: 2'],
              tip='6 und 9 sind einfache Streifen: kein Papier, zeichne sie mit dem Lineal auf den Stoff. Miss jedes Papierteil, wenn es geklebt ist: an der breitesten Stelle und entlang des Fadenlauf-Pfeils. Mehr als 3 mm daneben? Dann wurden die Seiten nicht in 100 % gedruckt.'),
  words2=dict(h='Wörter für dieses Kleid', words=[('Oberteil', 'Der obere Teil des Kleids, von der Oberkante bis zur tiefen Taillennaht.'), ('Teilungsnaht', 'Eine lange runde Naht von der Oberkante nach unten. Sie formt das Oberteil ohne Abnäher.'),
              ('Brustteil', 'Teil 2: das kleine runde Teil über der Brust, auf jeder Seite vorn.'), ('Einhalten', 'Eine etwas längere Kante an eine kürzere nähen und das Mehr gleichmäßig verteilen, so dass keine Fältchen entstehen.'),
              ('Futter', 'Ein zweites, dünnes Kleid innen. Innen ist alles glatt und nichts kratzt.'), ('Nahtverdeckter Reißverschluss', 'Ein Reißverschluss, der sich in der Naht versteckt: Von außen sieht man nur den Schieber.'),
              ('Formband', 'Ein dünnes Band, das sich nicht dehnt. In die Oberkante genäht, behält sie ihre Länge.'), ('Stabilisierungsnaht', 'Eine Stichreihe durch eine Lage, knapp innerhalb der Nählinie, damit sich die Kante nicht dehnt.'),
              ('Heften', 'Mit langen Stichen nähen, um Lagen vorerst zusammenzuhalten.'), ('Kellerfalte', 'Zwei Falten, die sich außen in der Mitte treffen. Der zusätzliche Stoff liegt dahinter.'),
              ('Rundung einknipsen', 'Kleine Schnitte in die Nahtzugabe einer Rundung, bis 3 mm vor die Stiche, damit sie flach liegt.'), ('Schlaufenwender', 'Ein langer Draht mit einem kleinen Haken am Ende, um einen schmalen Schlauch auf rechts zu wenden.')]),
  tools=dict(h='Werkzeug', lines=['Eine Nähmaschine mit Normalfuß, Reißverschlussfuß und Nahtverdeckt-Fuß.', 'Eine neue feine Nadel, Stärke 70 oder 75: Microtex ist am besten für Satin. Ein Schlaufenwender für die Träger.',
             'Stoffschere, Papierschere, und eine kleine spitze Schere für die Knipser.', 'Feine Stecknadeln, ein Maßband, ein langes Lineal, und Kreide oder ein auswaschbarer Stift. Erst an einem Reststück testen.',
             'Ein Bügeleisen, ein Bügelbrett, ein Bügeltuch (ein Baumwoll-Geschirrtuch geht) und ein gerolltes Handtuch, um die runden Nähte darauf zu bügeln.', 'Eine Handnähnadel, ein Nahttrenner, ein Drucker und Klebeband für das PDF.']),
  print=dict(h='PDF drucken und kleben', lines=['Druck Seite 1 in 100 % oder „Tatsächliche Größe“, „An Seite anpassen“ aus. Miss das Quadrat: Es muss genau 5 cm groß sein.',
             'Wenn ja, druck den Rest genauso. Ab Seite 7 kommen die Schnittbögen: A hat das Oberteil, Teile 1 bis 5, und B die zwei Röcke, 7 und 8.',
             'Leg für jeden Bogen die Seiten wie in der Karte auf Seite 4. Schneide bei jeder Seite den rechten und den unteren Rand an der dünnen Rahmenlinie ab.',
             'Leg diese Kante auf die Rahmenlinie der nächsten Seite, so dass die zwei Hälften jeder nummerierten Raute zusammenpassen, und kleb. Dann schneide die Teile an der durchgezogenen Außenlinie aus.']),
  fit=dict(h='Erst die Passform prüfen', lines=['Brust: {be} mehr als meine. Ihr Schnitt hat {hb}: Satin gibt nicht nach, deshalb habe ich etwas mehr gelassen.',
           'Taille: {we} mehr als meine. Die Oberkante liegt über der Brust eng an, so hält das Kleid. Die tiefe Taillennaht ist gerade weit genug, um über die Hüften zu gehen.',
           'Dieses Kleid sitzt eng. Näh das Oberteil einmal aus billiger Baumwolle, Teile 1 bis 5, und probier es an, die hintere Mitte bei 2 cm zugesteckt, wie der Schritt „Anprobieren“ zeigt.',
           'Länger oder kürzer: Schneide die Papierteile 7 und 8 auf halber Höhe quer durch und gib bei beiden gleich viel dazu oder nimm weg.'],
           tip='Zu eng oder zu weit? Gib an den Seiten- und Teilungsnähten zu oder nimm weg, auf beiden Seiten gleich und auch im Futter.'),
  fold=dict(h='Den Stoff falten', lines=['Satin: Lies das Etikett. Viele Satins darf man nicht waschen: Bügle ihn nur von links, unter dem Bügeltuch. Waschbaren Stoff und das Futter zuerst waschen, trocknen und bügeln.',
            'Leg ihn der Länge nach doppelt, Webkante auf Webkante, rechte Seite innen. Der Bruch ist jetzt auf der einen Seite, die zwei Webkanten auf der anderen.',
            'Die Teile 1, 7 und 8 kommen mit ihrer FOLD-Kante genau an den Bruch. Dort nicht schneiden: Aufgeklappt ist jedes ein ganzes Teil.',
            'Jedes andere Teil wird einmal durch beide Lagen geschnitten. So bekommst du ein linkes und ein rechtes.'],
            tip='Satin rutscht. Steck die zwei Lagen an den Webkanten und alle 20 cm quer zusammen, bevor du die Teile auflegst.'),
  cut140=dict(h='Stoff 140 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin. „Oben“ ist die obere Kante jedes Teils.',
              'Jedes Teil liegt mit oben zur Schnittkante: Satin wirkt andersherum heller oder dunkler.',
              'Träger 6 ist ein Streifen von {strap}: Zeichne ihn mit dem Lineal und schneide ihn zweimal durch beide Lagen. Das gibt vier Träger.'],
              tip='Fadenlauf: Miss von beiden Enden des Pfeils bis zum Bruch. Beide Maße müssen gleich sein.'),
  cut150=dict(h='Stoff 150 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist er 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}. Die Zahlen oben sind cm von der Schnittkante.',
              'Tabelle: Miss von der Schnittkante entlang der Webkante, und vom Bruch quer. Leg die nächste Kante des Teils dorthin.',
              'Alle Teile zeigen in dieselbe Richtung, wie beim 140 cm breiten Stoff. Träger 6: {strap}, zweimal durch beide Lagen.']),
  lin140=dict(h='Futter 140 cm breit: wo jedes Teil liegt', lines=['Leg das Futter doppelt wie den Stoff. Die Teile 1 bis 5 sind dieselben Papierteile. Die Röcke 7 und 8 werden an ihrer LINING-Linie geschnitten: Falte das Papier dort um.',
              'Doppelt gelegt ist es 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.',
              'Das Futter hat keine Träger. Manche Teile liegen mit oben weg von der Schnittkante: Beim Futter ist das in Ordnung.'],
              tip='Futter rutscht noch mehr als Satin: oft stecken und mit langen ruhigen Schnitten schneiden.'),
  lin150=dict(h='Futter 150 cm breit: wo jedes Teil liegt', lines=['Doppelt gelegt ist es 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.',
              'Die Teile 1 bis 5 wie im Stoff, die Röcke 7 und 8 an ihrer LINING-Linie. Keine Träger.']),
  inter=dict(h='Die Einlage', lines=['Leg die Einlage doppelt, Klebeseite innen: Die Klebeseite fühlt sich rau an oder glänzt.',
             'Zeichne Streifen 9, {strip}, mit dem Lineal und schneide ihn einmal durch beide Lagen: zwei Streifen.', 'Sie brauchen {L}: kauf {B}. Sie kommen an die hintere Mitte der zwei 5 aus Stoff, wo der Reißverschluss sitzt.']),
  mark=dict(h='Zuschneiden und markieren', lines=['Schneide an der durchgezogenen Linie durch beide Lagen, mit langen ruhigen Schnitten. Satin franst: Fass die Teile sanft an.', 'Schneide jeden Knipser 3 mm ein. Nicht tiefer.',
            'Teile 7 und 8: Knips jede PLEAT-FOLD-Linie und jede MIDDLE-Linie an der oberen Kante ein. Mehr brauchst du nicht: Die Falten werden nur oben gelegt.',
            'Knips die Trägerzeichen oben an 1, 2 und 5 ein, und den Reißverschluss-Knipser an der hinteren Mitte jeder 5.', 'Lass das Papier an jedem Teil gesteckt, bis du es nähst, damit du weißt, welches welches ist.']),
  s1=dict(h='Bevor du nähst', lines=['Setz eine neue feine Nadel ein, Stärke 70 oder 75. Stell einen Geradstich ein, Länge 2,5.', 'Näh eine Probenaht an zwei Reststücken. Kräuselt es sich, mach den Stich etwas länger.',
          'Näh 1,5 cm von der Kante, 2 cm in der hinteren Mitte, wenn der Schritt nichts anderes sagt. Am Anfang und am Ende jeder Naht 3 Stiche zurück und wieder vor.',
          'Steck nur in der Nahtzugabe: Nadeln können in Satin Löcher lassen.'],
          tip='Bügle jede Naht gleich nach dem Nähen, von links, unter dem Bügeltuch. Prüf das Bügeleisen zuerst an einem Reststück.'),
  s2=dict(h='Einlage an den Reißverschlusskanten', lines=['Nimm die zwei 5 aus Stoff und die zwei Einlagestreifen 9.', 'Leg einen Streifen mit dem Kleber nach unten auf die linke Seite einer 5, an die Kante der hinteren Mitte, bündig.',
          'Bügeltuch drauf und an jeder Stelle 10 Sekunden drücken, nicht schieben.', 'Dasselbe an der anderen 5. Die Streifen halten den Reißverschluss fest.']),
  s3=dict(h='Die Rockkanten versäubern', lines=['Versäubere die zwei Seitenkanten und den Saum der Stoffröcke 7 und 8 mit Zickzack, jede Lage für sich.',
          'Näh nah an der Kante, so dass der Zickzack sie gerade erfasst.', 'Satin franst stark: Mach es jetzt, bevor du die Röcke weiter anfasst.', 'Die Futterröcke kommen später, nach ihren Seitennähten.']),
  s4=dict(h='Die Brustnähte', lines=['Leg eine 2 auf eine 3, rechts auf rechts, an der runden Brustkante. Leg die mittleren Knipser aufeinander.',
          'Steck die zwei Enden und den Knipser. Die Kante von 2 ist {bs} länger: Verteil das Mehr gleichmäßig und steck alle 2 cm.',
          'Näh mit der 2 unten, zur Maschine hin: Sie hält das Mehr ein. Langsam nähen und die Kanten bündig halten.',
          'Knips alle 1,5 cm in die Zugabe, bis 3 mm vor die Stiche. Bügle sie zur 2. Auf der anderen Seite genauso.'],
          tip='Gut gemacht ist die Naht glatt, ohne Fältchen. Ein Fältchen? 5 cm auftrennen und neu nähen.'),
  s5=dict(h='Die vorderen Teilungsnähte', lines=['Jede 2 mit ihrer 3 ist jetzt ein Teil mit einer langen Teilungskante. Leg es auf die 1, rechts auf rechts, die Kanten bündig.',
          'Leg oben, die Knipser und unten aufeinander. Alle 5 cm stecken.', 'Näh von oben bis unten. Auf der anderen Seite genauso.',
          'Wo die 1 an der Taille nach innen geht, knips ihre Zugabe alle 2 cm ein. Bügle die Nähte über einem gerollten Handtuch auseinander.']),
  s6=dict(h='Die hinteren Teilungsnähte', lines=['Leg eine 4 auf eine 5, rechts auf rechts, die Kanten bündig. Leg oben, die Knipser und unten aufeinander. Stecken.',
          'Näh von oben nach unten. Die andere 4 und 5 genauso.', 'Knips die Rundung an der Taille ein und bügle die Nähte über einem gerollten Handtuch auseinander.', 'Jetzt hast du ein Vorderteil und zwei Rückenteile.']),
  s7=dict(h='Die Seitennähte, vorerst', lines=['Stell den längsten Stich ein, 4 oder 5: Er lässt sich leicht auftrennen.', 'Leg das Vorderteil auf ein Rückenteil, rechts auf rechts, die Seitenkanten bündig, die Knipser aufeinander. Stecken.',
          'Näh von oben nach unten. Auf der anderen Seite genauso.', 'Die hintere Mitte bleibt offen.']),
  s8=dict(h='Anprobieren', lines=['Zieh das Oberteil mit der rechten Seite außen an. Lass jemanden die hintere Mitte auf der Nählinie zustecken, 2 cm von den Kanten.',
          'Die Oberkante soll über der Brust eng anliegen, ohne abzustehen. Die Taille sitzt eng, aber du kannst atmen und sitzen.',
          'Steht es ab oder ist es zu weit? Steck die Seitennähte, oder die Teilungsnähte, etwas tiefer, auf beiden Seiten gleich. Zu eng? Gib zu.',
          'Markier die neuen Linien mit Kreide, zieh es aus und näh die Seitennähte mit normalem Stich. Auseinanderbügeln.'],
          tip='Schreib auf, was du geändert hast: Das Futter bekommt dieselben Änderungen.'),
  s9=dict(h='Die Oberkante', lines=['Leg das Oberteil flach hin, rechte Seite oben. Die Oberkante soll in einer glatten Linie über die Nähte laufen.',
          'Wo eine Naht hochsteht oder absinkt, schneide mit einem langen Lineal gerade. Nur wenige Millimeter wegnehmen.',
          'Stabilisierungsnaht: Näh die ganze Oberkante 1,2 cm von der Kante ab. So dehnt sie sich beim Arbeiten nicht.']),
  s10=dict(h='Das Futter-Oberteil', lines=['Näh die Futterteile 1 bis 5 wie das Kleid: die Brustnähte, die Teilungsnähte, dann die Seitennähte mit den Änderungen von der Anprobe.',
           'Keine Einlage und keine Stabilisierungsnaht.', 'Schließ die hintere Mitte des Futters von unten bis zum Reißverschluss-Knipser, 2 cm von der Kante. Darüber bleibt sie offen.', 'Bügle alle Nähte auseinander.']),
  s11=dict(h='Die Träger', lines=['Falte einen Streifen 6 der Länge nach halb, rechts auf rechts.', 'Näh {sf} vom Bruch, die ganze Länge. Schneide die Zugabe auf 3 mm zurück.',
           'Schieb den Schlaufenwender durch den Schlauch, hak das andere Ende ein und zieh es langsam zurück: Der Träger wendet sich auf rechts.', 'Roll die Naht an eine Kante und bügle. Mach vier Träger.']),
  s12=dict(h='Der nahtverdeckte Reißverschluss', lines=['Öffne den Reißverschluss. Bügle die Zähnchen von hinten mit lauwarmem Eisen flach, damit sie sich aufrollen.',
           'Leg eine Seite mit der Vorderseite nach unten auf die rechte Seite einer 5 aus Stoff: die Zähnchen auf der Nählinie, 2 cm von der Kante, den oberen Stopper 2 cm unter der Oberkante. Bis zum Reißverschluss-Knipser stecken.',
           'Mit dem Nahtverdeckt-Fuß in der Rille neben den Zähnchen nähen, von oben bis zum Knipser.',
           'Schließ ihn und markier, wo die Oberkante und die Nähte auf der anderen Seite ankommen. Öffne ihn und näh die andere Seite genauso.'],
           tip='Geschlossen müssen die Oberkanten bündig sein und die Nähte sich treffen.'),
  s13=dict(h='Unter dem Reißverschluss', lines=['Schließ den Reißverschluss und zieh sein loses Ende von der Naht weg.', 'Wechsel zum Reißverschlussfuß. Steck die zwei 5 unter dem Reißverschluss rechts auf rechts.',
           'Näh von 1 cm über dem Ende der Reißverschlussnaht, knapp außen daneben, bis unten, 2 cm von der Kante. Auseinanderbügeln.',
           'Kürz den Reißverschluss: Näh 2 cm unter dem Knipser von Hand über die Zähnchen, schneide ihn 1 cm darunter ab und wickel das Ende in ein Stück Futter.']),
  s14=dict(h='Die Träger annähen', lines=['Steck an jedes vordere Trägerzeichen einen Träger, zwei auf jeder Seite: auf der rechten Seite, das offene Ende bündig mit der Oberkante, der Träger nach unten über das Oberteil hängend.',
           'Hefte sie 1 cm von der Kante fest.', 'Probier das Oberteil an. Leg die Träger über die Schultern und steck ihre Enden an die hinteren Trägerzeichen. Prüf im Spiegel: Die Oberkante darf nicht hochziehen.',
           'Zieh es aus. Schneide jeden Träger 2 cm hinter der Kante ab und hefte die hinteren Enden genauso, nach unten hängend.']),
  s15=dict(h='Formband an der Oberkante', lines=['Miss die Oberkante auf der Nählinie, vom Reißverschluss auf der einen Seite bis zu dem auf der anderen. Schneide das Formband so lang.',
           'Leg es auf die linke Seite des Oberteils an die Oberkante, seine Mitte auf der Nählinie, 1,5 cm von der Kante.',
           'Steck es, ohne das Oberteil zu dehnen. Hefte es 1 cm von der Kante.']),
  s16=dict(h='Das Futter an der Oberkante', lines=['Wende das Futter-Oberteil auf links. Zieh es über das Kleid-Oberteil: rechts auf rechts, die Oberkanten bündig.',
           'Leg die Seitennähte und die Teilungsnähte aufeinander. Die Träger liegen dazwischen, nach unten hängend. Stecken.',
           'Näh die Oberkante 1,5 cm von der Kante, vom Reißverschluss auf der einen Seite bis zu dem auf der anderen: Fang auf der Reißverschlussnaht an und hör dort auf, 2 cm von den Kanten der hinteren Mitte.']),
  s17=dict(h='Zurückschneiden, unterstoppen, wenden', lines=['Schneide die Zugabe der oberen Naht auf 5 mm zurück.', 'Klapp das Futter nach oben, weg vom Kleid, beide Zugaben darunter. Näh sie 3 mm neben der Naht auf das Futter, so nah zum Reißverschluss wie möglich.',
           'Wende das Futter nach innen. Bügle die Oberkante so, dass die Naht 2 mm nach innen rollt und das Futter nicht zu sehen ist.', 'Zieh die Träger hoch: Jetzt gehen sie über die Schultern.']),
  s18=dict(h='Das Futter am Reißverschluss', lines=['Schlag an jeder hinteren Mitte die Kante des Futters nach innen, so dass der Bruch 3 mm neben den Zähnchen liegt.',
           'Steck es auf das Reißverschlussband, von oben bis zum Ende der Futteröffnung.', 'Näh es mit kleinen Stichen von Hand an das Band. Halt das Futter von den Zähnchen fern.',
           'Schließ den Reißverschluss: Er muss leicht laufen, ohne Futter zu erwischen.']),
  s19=dict(h='Die Seitennähte des Rocks', lines=['Leg den Stoffrock 7 auf 8, rechts auf rechts, die Seitenkanten bündig, die Knipser aufeinander. Alle 10 cm stecken.',
           'Näh beide Seitennähte von oben bis zum Saum. Auseinanderbügeln.', 'Genauso mit dem Futter 7 und 8. Versäubere seine zwei Zugaben zusammen mit Zickzack und bügle sie nach hinten.',
           'Jetzt hast du zwei runde Röcke: einen aus Stoff, einen aus Futter.']),
  s20=dict(h='Das Futter in den Rock', lines=['Lass den Stoffrock rechts außen. Steck den Futterrock hinein, auch rechts außen: Die zwei linken Seiten liegen jetzt aufeinander.',
           'Leg die Seitennähte und die oberen Kanten aufeinander. Das Futter endet {lu} über dem Saum des Kleids.', 'Steck und hefte die zwei oberen Kanten zusammen, 1 cm von der Kante.']),
  s21=dict(h='Die Falten', lines=['Arbeite auf der rechten Seite, durch beide Lagen. Fang an einer Seitennaht an: Sie ist die Mitte einer Falte.',
           'Falte den Stoff am PLEAT-FOLD-Knipser daneben und leg den Bruch auf die Naht. Von der anderen Seite genauso: Die zwei Brüche treffen sich auf der Naht. Stecken.',
           'Leg an jedem MIDDLE-Knipser eine Falte genauso: vordere Mitte, hintere Mitte, die Teilungslinien und die dazwischen. Zwölf insgesamt.',
           'Hefte oben quer, 1 cm von der Kante. Bügle die Falten nicht: Sie sollen weich fallen.']),
  s22=dict(h='Der Rock an das Oberteil', lines=['Wende den Rock auf links. Klapp das Futter des Oberteils nach oben, aus dem Weg.',
           'Steck das Oberteil, rechts außen und kopfüber, in den Rock: seine untere Kante auf die obere Kante des Rocks, rechts auf rechts.',
           'Jede Faltenmitte kommt auf ihre Naht: Seitennähte, Teilungsnähte, vordere Mitte und hintere Mitte. Rundherum stecken.',
           'Näh 1,5 cm von der Kante. Versäubere die Zugaben zusammen mit Zickzack und bügle sie nach oben, zum Oberteil, nur mit der Spitze des Bügeleisens.']),
  s23=dict(h='Das Futter an der Taille', lines=['Wende das Kleid auf rechts, das Futter des Oberteils nach unten innen.', 'Schlag die untere Kante des Futter-Oberteils 1,2 cm nach innen. Steck den Bruch knapp über die Rocknaht, so dass er sie bedeckt.',
           'Näh ihn mit kleinen Stichen von Hand an, die nur die Nahtzugabe fassen: Außen sieht man nichts.']),
  s24=dict(h='Der Futtersaum', lines=['Schlag den Futtersaum 1 cm zur linken Seite um und bügle. Noch einmal 1 cm umschlagen und bügeln.', 'Näh knapp an der inneren Bruchkante, rundherum.',
           'Jetzt endet das Futter {lu} über dem Saum des Kleids.']),
  s25=dict(h='Der Saum', lines=['Probier das Kleid mit den Schuhen an, die du tragen wirst, und prüf die Länge im Spiegel.', 'Schlag den Saum {hem} zur linken Seite um, über den Zickzack. Bügle nur ganz unten, leicht.',
           'Steck ihn und näh ihn 2 cm vom Bruch, mit der Maschine, oder von Hand mit kleinen Stichen.', 'Bügle die Falten nicht flach. Häng das Kleid auf. Fertig!']))}[L]
X['words'] = dict(h={'en': 'Words you will meet', 'it': 'Parole che incontrerai', 'de': 'Wörter, die vorkommen'}[L], words=G.WORDS)

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t.get('lines', [])], **({'tip': t['tip'].format(**k)} if t.get('tip') else {}))

def cover(t):
    return G.cover(t, dress_svg(t['h'], 'cov', True), G.embed('youtube', YT, t['h']), a_(VID, t['who']), NUM['level'], t['level'])

def where(sid, key, t, **k):
    lt = D['layouts'][key]
    w = dict(W, buy=W['buy'].format(x=mm(B[key])), half=(W['half'][0].format(w=fmt(lt['width'], 0)), W['half'][1]))
    return G.where_slide(sid, dict(fill(t, L=LEN_(key), B=mm(B[key]), **k), _lt=lt, _strip=('6', '9')), G.lay_svg(lt, t['h'], w))

def sew_pic(sid, label):
    s = STEPS[sid]
    if s is None: return None
    if s == 'strap': return strap_svg(label)
    if s == 'pleat': return pleat_svg(label)
    return step_pic([(kind, a, W[cap] if cap else None) for kind, a, cap in s] if s != 'dress' else 'dress', label)

def slides():
    t = X; p = t['pdf']; f = t['fabric']; ps = t['pieces']; sz = NUM['size']; n = NUM
    strap = f'{fmt(n["strap"][0], 0)} × {cm(n["strap"][1])}'; strip = f'{fmt(n["strip"][0], 0)} × {cm(n["strip"][1])}'
    fab = G.fabric_slide('fabric', f, f['rows'], {'fabric': (B[LAY[0]], B[LAY[1]])},
                         [(a, b.format(l=mm(B['lining140']), i=mm(B['interfacing90']), z=cm(n['zip']))) for a, b in f['extra']])
    pdf = table('pdf', dict(p, lead=p['lead'].format(hem=cm(n['hem']))), p['cols'],
                [[f'<a href="{up}{PDF}" download>{p["name"]}</a>', str(n['pages']), p['pieces'], f'{mm(B[LAY[0]])} / {mm(B[LAY[1]])}', mm(B['lining140'])]])
    prow = [(str(i + 1), nm, c, sz[str(i + 1)]) for i, (nm, c) in enumerate(zip(ps['names'], ps['cut']))]
    lk = t['credit']['links']
    S = [cover(t['cover']), fab, slide('credit', fill(t['credit'], video=a_(VID, lk[0]), shop=a_(SHOP, lk[1]))), pdf,
         slide('look', fill(t['look'], drop=cm(n['drop']), skirt=cm(n['skirt']), pleat=cm(n['pleat'])), dress_svg(t['look']['h'])),
         G.pieces_slide('pieces', ps, prow, pieces_svg(ps['h'])),
         G.words_slide('words', t['words']), G.words_slide('words2', t['words2']), slide('tools', t['tools']), slide('print', t['print']),
         slide('fit', fill(t['fit'], be=cm(n['bust_ease']), we=cm(n['waist_ease']), hb=cm(n['her_bust_ease']))),
         slide('fold', t['fold'], C.fold_svg()),
         where('cut140', LAY[0], t['cut140'], strap=strap), where('cut150', LAY[1], t['cut150'], strap=strap),
         where('lin140', 'lining140', t['lin140']), where('lin150', 'lining150', t['lin150']),
         where('inter', 'interfacing90', t['inter'], strip=strip),
         slide('mark', t['mark'], mark_svg(t['mark']['h']))]
    k = dict(bs=cm(n['bs_ease']), sf=cm(n['strap_fin']), lu=cm(n['lining_up']), hem=cm(n['hem']))
    for i in SEW: S.append(slide(i, fill(t[i], **k), sew_pic(i, t[i]['h'])))
    return S

CSS = C.CSS + G.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.cover2 figcaption a{color:inherit}
.lays svg.lay{max-height:calc(100dvh - 470px)}
@media(min-width:821px){.lays.where svg.lay{max-height:max(calc(100dvh - 460px),300px)}}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · level 4 of 5 · reads aloud', 'Odette dress', 'My pattern in my size for a short lined dress with a straight top edge, thin straps, princess seams and soft pleats, drafted from Dressmaking Amóre’s video. The fabric, where each piece goes, and every step for a beginner.', 'Open the guide', 'Dress (PDF)'),
         'it': ('Cartamodello e guida · livello 4 su 5 · si legge ad alta voce', 'Vestito Odette', 'Il mio cartamodello nella mia taglia per un vestito corto foderato con il bordo dritto, spalline sottili, cuciture princesse e pieghe morbide, ricavato dal video di Dressmaking Amóre. La stoffa, dove va ogni pezzo e ogni passo per chi comincia.', 'Apri la guida', 'Vestito (PDF)'),
         'de': ('Schnitt und Anleitung · Stufe 4 von 5 · liest sich vor', 'Odette-Kleid', 'Mein Schnitt in meiner Größe für ein kurzes gefüttertes Kleid mit gerader Oberkante, dünnen Trägern, Teilungsnähten und weichen Falten, nach dem Video von Dressmaking Amóre. Der Stoff, wo jedes Teil liegt, und jeder Schritt für Anfänger.', 'Anleitung öffnen', 'Kleid (PDF)')}[lang]
    u = f'{up_}odette/{P_[lang]}'
    return (f'<li class="card"><a class="pic duo odette" href="{u}" tabindex="-1" aria-hidden="true">{G.photo("youtube", YT, "Dressmaking Amóre", lang, "50% 50%")}{dress_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
            f'<p>{T[2]}</p><p class="go"><a class="btn" href="{u}">{T[3]}</a><a href="{up_}odette/{PDF}" download>{T[4]}</a></p></div></li>')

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
    d = os.path.join(OUT, 'odette', P[L]); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); print('odette', L, len(page) // 1024, 'KB')

if __name__ == '__main__': build()
