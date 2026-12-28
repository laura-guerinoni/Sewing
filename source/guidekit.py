"""What every pattern guide has since 27 December 2026, as the user asked: on the cover a drawing and the real garment
(the maker's own video, played by YouTube or Pinterest, never a copy of her photos) and the level of difficulty; right after
the cover, the fabric to use; the size of every paper piece; and on each layout a ruler and a table saying exactly where
each piece goes, measured from the cut end and from the fold. Plus the words a beginner meets, explained once.
Used by the guide builders (yoke.py first); they keep their own words for everything else."""
import math, json
import cutting as C
from cutting import esc, fmt, txt, svg, ds, line, poly, L

# The light style, asked for on 28 December 2026 for every presentation ("more minimal and clear"): a white ground, pale fills,
# thin lines, few colours, plain text labels with no boxes, piece numbers as a number in a thin ring. In every picture:
#   the cut edge: EDGE, the thickest line;  the sewing line: SEW, thin and dashed (sew());  a fold: RED, thin and dashed (FOLD_D);
#   a measurement: a thin RED double arrow with plain text (dim());  a label: a dark first line and a grey second line,
#   joined to the drawing by a thin grey dashed leader (label());  the right side FAB, the wrong side WRONG, a layout's fabric LAV.
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE = '#333333', '#fffdf8', '#f2e9dd', '#6e6e6e', '#f2e9dd', '#7c1220', '#ffffff', '#8d8d8d', '#f6efdc'
EDGE, GREY, LEAD, SEW, WRONG, LAV, LINING, VLINE = '#4b4b4b', '#8d8d8d', '#bdbdbd', '#3c6db4', '#faf7f2', '#ece7f4', '#eef1f7', '#f6efcf'
CUT_W, SEW_W, FOLD_W, SEW_D, FOLD_D, LEAD_D = .5, .3, .4, '1.2 .8', '2.4 1.4', '.9 .7'

K = {'en': dict(level='Level', of='{n} of 5', names=['very easy', 'easy', 'medium', 'harder', 'hard'], draw='My drawing of the pattern', real='The real one: {who}',
                lies=dict(fold='on the fold, top towards the cut end', flip='top away from the cut end', up='top towards the cut end', foldflip='on the fold, top away from the cut end', strip='along the selvedge', foldany='on the fold', any='either way up'),
                cols=['Piece', 'How it lies', 'From the cut end', 'From the fold', 'Its size, across × along'], touch='on the fold',
                pcols=['Piece', 'Name', 'Cut', 'Paper piece, across × long'], ruler='cm from the cut end', cut_end='cut end',
                fab_cols=['', '140 cm wide', '150 cm wide'], fab_row='Fabric', one_row='Fabric, one way', play='Play the video'),
     'it': dict(level='Livello', of='{n} su 5', names=['facilissimo', 'facile', 'medio', 'più difficile', 'difficile'], draw='Il mio disegno del cartamodello', real='Quello vero: {who}',
                lies=dict(fold='sulla piega, sopra verso il bordo tagliato', flip='sopra lontano dal bordo tagliato', up='sopra verso il bordo tagliato', foldflip='sulla piega, sopra lontano dal bordo tagliato', strip='lungo la cimosa', foldany='sulla piega', any='in un verso o nell’altro'),
                cols=['Pezzo', 'Come sta', 'Dal bordo tagliato', 'Dalla piega', 'Misura, largo × lungo'], touch='sulla piega',
                pcols=['Pezzo', 'Nome', 'Taglio', 'Pezzo di carta, largo × lungo'], ruler='cm dal bordo tagliato', cut_end='bordo tagliato',
                fab_cols=['', 'alta 140 cm', 'alta 150 cm'], fab_row='Stoffa', one_row='Stoffa, verso unico', play='Guarda il video'),
     'de': dict(level='Stufe', of='{n} von 5', names=['sehr leicht', 'leicht', 'mittel', 'schwerer', 'schwer'], draw='Meine Zeichnung des Schnitts', real='Das echte Stück: {who}',
                lies=dict(fold='im Bruch, oben zur Schnittkante', flip='oben weg von der Schnittkante', up='oben zur Schnittkante', foldflip='im Bruch, oben weg von der Schnittkante', strip='entlang der Webkante', foldany='im Bruch', any='beliebig herum'),
                cols=['Teil', 'Wie es liegt', 'Von der Schnittkante', 'Vom Bruch', 'Größe, quer × längs'], touch='am Bruch',
                pcols=['Teil', 'Name', 'Zuschnitt', 'Papierteil, quer × lang'], ruler='cm von der Schnittkante', cut_end='Schnittkante',
                fab_cols=['', '140 cm breit', '150 cm breit'], fab_row='Stoff', one_row='Stoff, eine Richtung', play='Video abspielen')}[L]
cm = lambda v: f'{fmt(v, 0 if abs(v - round(v)) < .05 else 1)} cm'
mm = lambda v: f'{fmt(v, 1)} m'


def level_html(n, note=''):
    "the level of difficulty: five dots, n of them full, and its name"
    dots = ''.join(f'<i class="{"on" if i < n else ""}"></i>' for i in range(5))
    t = f'{K["level"]} {K["of"].format(n=n)}: {K["names"][n - 1]}' + (f'. {note}' if note else '')
    return f'<p class="level"{ds(t)}><span class="dots" aria-hidden="true">{dots}</span><span><b>{K["level"]} {K["of"].format(n=n)}: {K["names"][n - 1]}.</b> {note}</span></p>'


def embed(kind, ref, title):
    "the maker's own video, played by its own site: youtube, short (a tall YouTube short) or pinterest"
    if kind == 'short':
        src = f'https://www.youtube-nocookie.com/embed/{ref}?rel=0'
        return (f'<div class="real pin short"><iframe src="{src}" title="{esc(title)}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
                f'allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')
    if kind == 'youtube':
        src = f'https://www.youtube-nocookie.com/embed/{ref}?rel=0'
        return (f'<div class="real yt"><iframe src="{src}" title="{esc(title)}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
                f'allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')
    return f'<div class="real pin"><iframe src="https://assets.pinterest.com/ext/embed.html?id={ref}" title="{esc(title)}" loading="lazy" scrolling="no"></iframe></div>'


def cover(t, drawing, real, who, level, note=''):
    "the cover: the title, what it is, the level; my drawing beside the real garment"
    return (f'<section id="start" class="cover cover2"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p>{level_html(level, note)}</div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart two-up"><figure class="draw">{drawing}<figcaption>{K["draw"]}</figcaption></figure>'
            f'<figure>{real}<figcaption>{K["real"].format(who=who)}</figcaption></figure></div></section>\n')


def photo(kind, ref, maker, lang, pos='50% 50%'):
    """the maker's own picture of the garment, for a homepage card: her video's thumbnail (youtube, short) or her pin's image
    (pin: ref is its i.pinimg.com address), loaded from that site, never copied into the repo. pos: the part to show"""
    url = {'short': f'https://i.ytimg.com/vi/{ref}/oardefault.jpg', 'youtube': f'https://i.ytimg.com/vi/{ref}/maxresdefault.jpg'}.get(kind, ref)
    by = ('Photo' if lang == 'en' else 'Foto') + ': ' + maker
    return f'<img class="real" src="{url}" alt="" loading="lazy" referrerpolicy="no-referrer" style="object-position:{pos}"><span class="by">{esc(by)}</span>'


def fabric_slide(sid, t, rows, buy, extra=None):
    """the fabric, right after the cover: what kind (rows of label and words), how much for each width, and what else to buy.
    buy: {'fabric': (m140, m150), 'oneway': (m140, m150)}"""
    dl = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in rows)
    tb = '<table class="amt"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in K['fab_cols']) + '</tr></thead><tbody>'
    for key, name in (('fabric', K['fab_row']), ('oneway', K['one_row'])):
        if key in buy:
            a, b = buy[key]; tb += f'<tr{ds(f"{name}: {mm(a)}, {mm(b)}.")}><td>{name}</td><td data-l="{K["fab_cols"][1]}">{mm(a)}</td><td data-l="{K["fab_cols"][2]}">{mm(b)}</td></tr>'
    tb += '</tbody></table>'
    also = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in (extra or []))
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return (f'<section id="{sid}" class="wide fab"><h2{ds(t["h"])}>{t["h"]}</h2><p class="lead2"{ds(t["lead"])}>{t["lead"]}</p>'
            f'<div class="kvs">{dl}</div><div class="tab">{tb}</div><div class="kvs">{also}</div>{tip}</section>\n')


def pieces_slide(sid, t, rows, pic):
    "every piece: its number, name, how to cut it and how big the paper piece is (rows: k, name, cut, (w, h))"
    tb = ('<table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in K['pcols']) + '</tr></thead><tbody>' +
          ''.join(f'<tr{ds(f"{k}: {n}. {c}. {cm(w)} × {cm(h)}.")}><td><span class="pn">{k}</span></td><td data-l="{K["pcols"][1]}">{n}</td><td data-l="{K["pcols"][2]}">{c}</td>'
                  f'<td data-l="{K["pcols"][3]}">{cm(w)} × {cm(h)}</td></tr>' for k, n, c, (w, h) in rows) + '</tbody></table>')
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return f'<section id="{sid}" class="two pcs"><h2{ds(t["h"])}>{t["h"]}</h2><div class="step"><div class="art">{pic}</div><div class="txt small">{tb}</div></div>{tip}</section>\n'


def badge(x, y, k, r=3.2):
    "a piece number: the number in a thin ring, no filled circle"
    k = str(k)
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r * .92:.2f}" fill="#fff" fill-opacity=".72" stroke="{RED}" stroke-width="{max(.14, r * .075):.2f}"/>'
            + txt(x, y + .08 * r, k, r * (1.05 if len(k) > 1 else 1.2), RED, 700))
num = badge


def sew(Q, dots=True, sw=SEW_W):
    "a sewing line: thin, blue and dashed, with a small dot at each end"
    o = line(Q, SEW, sw, SEW_D)
    if dots: o += ''.join(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{sw * 1.5:.2f}" fill="{SEW}"/>' for p in (Q[0], Q[-1]))
    return o


def fold(Q, sw=FOLD_W):
    "a fold: thin, red and dashed"
    return line(Q, RED, sw, FOLD_D)


def label(x, y, a, b='', fs=3.4, anchor='start', to=None, col=INK):
    """a plain label: a dark first line, a grey second line under it, no box; to=(x, y): a thin grey dashed leader from the
    label's side to that point of the drawing"""
    o = txt(x, y, a, fs, col, 600, anchor) + (txt(x, y + fs * 1.2, b, fs * .86, GREY, 400, anchor) if b else '')
    if to:
        gx = x - fs * .6 if anchor == 'start' else x + fs * .6 if anchor == 'end' else x
        gy = y if anchor != 'middle' else (y - fs * .9 if to[1] < y else y + fs * (2.2 if b else 1))
        o = line([(gx, gy), to], LEAD, max(.15, fs * .055), LEAD_D) + f'<circle cx="{to[0]:.2f}" cy="{to[1]:.2f}" r="{fs * .12:.2f}" fill="{GREY}"/>' + o
    return o


def dim(a, b, t, sub='', fs=3.4, side=1, col=RED):
    """a measurement: a thin double arrow from a to b, its text written plainly beside the middle (side 1: below or right,
    -1: above or left), a grey second line under it"""
    o = C.arrow(a, b, max(.16, fs * .07), fs * .42, col)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
    if horiz:
        y = my + side * fs * 1.05; return o + txt(mx, y, t, fs, col, 600) + (txt(mx, y + side * fs * 1.05 if side > 0 else y - fs * 1.05, sub, fs * .86, GREY, 400) if sub else '')
    x = mx + side * fs * .55; an = 'start' if side > 0 else 'end'
    return o + txt(x, my - (fs * .55 if sub else 0), t, fs, col, 600, an) + (txt(x, my + fs * .6, sub, fs * .86, GREY, 400, an) if sub else '')


def lay_svg(lt, label, words, faced=(), cls='lay'):
    """the fabric folded in two, its length along the picture: the selvedges above with a ruler in cm from the cut end,
    the fold below, every piece with its number, and the length and the width measured"""
    Fw, Ln = lt['folded'], lt['length']; m, y0 = 6, 20; T = lambda q: (q[1] + m, Fw - q[0] + y0)
    o = [f'<rect x="{m}" y="{y0}" width="{Ln:.1f}" height="{Fw}" fill="{LAV}" stroke="{GREY}" stroke-width=".25"/>',
         line([(m, y0 + Fw), (m + Ln, y0 + Fw)], RED, .5, FOLD_D),
         line([(m, y0), (m, y0 + Fw)], EDGE, .5), txt(m - 2.2, y0 + Fw / 2, K['cut_end'], 3.2, GREY, 600, 'middle', -90),
         txt(m + Ln / 2, y0 + Fw + 3.6, words['fold'], 3.8, RED, 600)]
    for c in range(0, int(Ln) + 1, 10):
        big = c % 50 == 0; o.append(line([(m + c, y0), (m + c, y0 - (2.6 if big else 1.4))], GREY, .25))
        if big: o.append(txt(m + c, y0 - 5, str(c), 3.3, GREY, 600))
    o.append(txt(m, y0 - 11, K['ruler'], 3.1, GREY, 400, 'start'))
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; o.append(poly(Q, FACE if p_['k'] in faced else PAP, EDGE, .3))
        a, b = T(p_['grain'][0]), T(p_['grain'][1]); o.append(C.arrow(a, b, .22, 1.2, GREY))
        c = T(p_['c']); o.append(badge(c[0], c[1], p_['k'], 3.6 if Fw > 50 else 3.0))
    yb = y0 + Fw + 10; o.append(C.arrow((m, yb), (m + Ln, yb), .25, 1.6, GREY))
    for x in (m, m + Ln): o.append(line([(x, yb - 2.2), (x, yb + 2.2)], GREY, .25))
    o.append(txt(m + Ln / 2, yb + 5, f'{fmt(Ln / 100, 2)} m {words["long"]}', 4.4, INK, 600) + txt(m + Ln / 2, yb + 10, words['buy'], 3.8, GREY, 400))
    xr = m + Ln + 5; o.append(C.arrow((xr, y0), (xr, y0 + Fw), .25, 1.6, GREY))
    for y in (y0, y0 + Fw): o.append(line([(xr - 2.2, y), (xr + 2.2, y)], GREY, .25))
    a_, b_ = words['half']
    o.append(txt(xr + 3, y0 + Fw / 2 - 5, f'{fmt(Fw, 0)} cm', 4.4, INK, 600, 'start') + txt(xr + 3, y0 + Fw / 2 + .5, a_, 3.6, GREY, 400, 'start') + txt(xr + 3, y0 + Fw / 2 + 5, b_, 3.6, GREY, 400, 'start'))
    wr = 3 + max(len(f'{fmt(Fw, 0)} cm') * 5, len(a_) * 3.8, len(b_) * 3.8) * .56          # as before the light style, so the picture keeps its size
    return svg(f'0 0 {math.ceil(xr + wr + 2)} {Fw + y0 + 27}', ''.join(o), label, cls)


def bbox(Q): xs = [q[0] for q in Q]; ys = [q[1] for q in Q]; return min(xs), min(ys), max(xs), max(ys)


def centroid(Q):
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]): c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    return [round(cx / (3 * a), 2), round(cy / (3 * a), 2)] if abs(a) > 1e-9 else list(Q[0])


def _ring(Q, n=120):
    "n points evenly round the outline"
    E = list(zip(Q, Q[1:] + Q[:1])); L = [math.dist(a, b) for a, b in E]; tot = sum(L) or 1; out = []
    for i in range(n):
        d = tot * i / n
        for j, ((a, b), l) in enumerate(zip(E, L)):
            if d <= l or j == len(E) - 1:
                t = min(d / l, 1) if l else 0; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); break
            d -= l
    return out


def orient(placed, shape):
    """is the piece in the layout upside down compared with the pattern sheet? True, False, or None when the piece looks the same
    either way up. placed: (across, along from the cut end); shape: (across, down from the top) as on the PDF sheet"""
    def unit(Q):
        "the outline stretched into a 1 by 1 box, so a lining piece cut shorter still matches its sheet"
        x0, y0, x1, y1 = bbox(Q); return [((x - x0) / ((x1 - x0) or 1), (y - y0) / ((y1 - y0) or 1)) for x, y in Q]
    A = unit(_ring(placed)); B = unit(_ring(shape))
    def score(T): return sum(min(math.dist(a, T(b)) for b in B) for a in A) / len(A)
    up = min(score(lambda q: q), score(lambda q: (1 - q[0], q[1])))
    down = min(score(lambda q: (1 - q[0], 1 - q[1])), score(lambda q: (q[0], 1 - q[1])))
    if abs(up - down) < .01: return None
    return down < up


def prepare(lt, shapes=None, fold_keys=()):
    """an older layout made ready for lay_svg and where_slide: every piece gets its number as text, its box (across from the fold,
    along from the cut end, width, length), whether it lies on the fold, which way up (from the pattern sheet's shape, by number),
    its middle and a grain arrow. shapes: {number: outline on the PDF sheet}. fold_keys: the pieces cut on the fold."""
    out = dict(lt, pieces=[])
    for p_ in lt['pieces']:
        q = dict(p_); k = q['k'] = str(p_['k']); Q = [tuple(v) for v in p_['cut']]; x0, y0, x1, y1 = bbox(Q)
        q.setdefault('box', [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)])
        if 'fold' not in q: q['fold'] = k in fold_keys and x0 < .3
        if 'flip' not in q: q['flip'] = orient(Q, [tuple(v) for v in shapes[k]]) if shapes and k in shapes else None
        if 'c' not in q: q['c'] = centroid(Q)
        if 'grain' not in q: c = q['c']; q['grain'] = [[c[0], y0 + .2 * (y1 - y0)], [c[0], y1 - .2 * (y1 - y0)]]
        out['pieces'].append(q)
    return out


def size(Q):
    "a paper piece as it lies on its sheet: (across, long)"
    x0, y0, x1, y1 = bbox(Q); return (round(x1 - x0, 1), round(y1 - y0, 1))


WORDS = {'en': [('Right side', 'The nice side of the fabric, the one that shows outside.'), ('Wrong side', 'The other side, the inside.'),
                ('Right sides together', 'The two nice sides face each other while you sew. The seam ends up hidden inside.'), ('Selvedge', 'The two long finished edges of the fabric. They don’t fray.'),
                ('Fold', 'Where the fabric is folded in two. A piece marked FOLD goes exactly on it and is never cut there.'), ('Grain arrow', 'The arrow on each piece. Lay it parallel to the selvedge, or the garment will twist.'),
                ('Seam allowance', 'The 1.5 cm between the edge and the sewing line. It is already in the pattern.'), ('Notch', 'A little mark on the edge. Snip 3 mm into it, and match it with the same notch on the next piece.'),
                ('Interfacing', 'A thin fabric with glue on one side. Ironed on, it makes a piece firm.'), ('Zigzag', 'A zigzag stitch over a cut edge, so it doesn’t fray.'),
                ('Press', 'Put the iron down, lift it, move it. Don’t slide it.'), ('Understitch', 'Sew the seam allowance to the facing or lining, close to the seam, so it doesn’t roll out.')],
         'it': [('Dritto', 'Il lato bello della stoffa, quello che si vede fuori.'), ('Rovescio', 'L’altro lato, quello dentro.'),
                ('Dritto contro dritto', 'I due lati belli si guardano mentre cuci. La cucitura poi resta nascosta dentro.'), ('Cimosa', 'I due bordi lunghi finiti della stoffa. Non si sfilacciano.'),
                ('Piega', 'Dove la stoffa è piegata in due. Un pezzo con scritto FOLD va esattamente lì e lì non si taglia.'), ('Drittofilo', 'La freccia su ogni pezzo. Mettila parallela alla cimosa, o il capo gira storto.'),
                ('Margine di cucitura', 'Gli 1,5 cm tra il bordo e la linea da cucire. È già nel cartamodello.'), ('Tacca', 'Un segnetto sul bordo. Fai un taglietto di 3 mm e fallo combaciare con la stessa tacca sul pezzo vicino.'),
                ('Teletta', 'Una stoffa sottile con la colla da un lato. Stirata sopra, rende un pezzo più rigido.'), ('Zigzag', 'Un punto a zigzag sopra un bordo tagliato, perché non si sfilacci.'),
                ('Stirare', 'Appoggia il ferro, sollevalo, spostalo. Non farlo scivolare.'), ('Impuntura interna', 'Cuci il margine alla paramontura o alla fodera, vicino alla cucitura, così non esce fuori.')],
         'de': [('Rechte Seite', 'Die schöne Seite des Stoffs, die außen zu sehen ist.'), ('Linke Seite', 'Die andere Seite, innen.'),
                ('Rechts auf rechts', 'Die beiden schönen Seiten liegen beim Nähen aufeinander. Die Naht ist danach innen versteckt.'), ('Webkante', 'Die beiden langen festen Kanten des Stoffs. Sie fransen nicht.'),
                ('Bruch', 'Wo der Stoff doppelt gelegt ist. Ein Teil mit FOLD kommt genau darauf und wird dort nie geschnitten.'), ('Fadenlauf', 'Der Pfeil auf jedem Teil. Leg ihn parallel zur Webkante, sonst verdreht sich das Stück.'),
                ('Nahtzugabe', 'Die 1,5 cm zwischen Kante und Nählinie. Sie ist im Schnitt schon drin.'), ('Knipser', 'Ein kleines Zeichen an der Kante. Schneide 3 mm ein und leg es auf denselben Knipser am nächsten Teil.'),
                ('Einlage', 'Ein dünner Stoff mit Kleber auf einer Seite. Aufgebügelt macht er ein Teil fest.'), ('Zickzack', 'Ein Zickzackstich über eine Schnittkante, damit sie nicht franst.'),
                ('Bügeln', 'Eisen aufsetzen, anheben, weitersetzen. Nicht schieben.'), ('Unterstoppen', 'Die Nahtzugabe nah an der Naht auf Beleg oder Futter nähen, damit nichts nach außen rollt.')]}[L]


def where_rows(lt, strips=()):
    "the table under a layout: each piece, how it lies, how far its nearest edges are from the cut end and the fold, its size"
    rows = []
    for p_ in sorted(lt['pieces'], key=lambda q: (q['box'][1], q['box'][0])):
        x0, y0, w, h = p_['box']
        f, fl = p_.get('fold'), p_.get('flip')
        lie = K['lies']['strip' if p_['k'] in strips else ('foldany' if f else 'any') if fl is None else 'foldflip' if f and fl else 'fold' if f else 'flip' if fl else 'up']
        rows.append((p_['k'], lie, cm(y0), (K['touch'] if f else cm(0)) if x0 < .3 else cm(x0), f'{fmt(w, 1)} × {cm(h)}'))
    return rows


def where_slide(sid, t, pic):
    "a layout and, under it, where each piece goes"
    lt = t['_lt']; cols = K['cols']
    tb = ('<table class="where"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr></thead><tbody>' +
          ''.join(f'<tr{ds(f"{r[0]}: {r[1]}. {cols[2]}: {r[2]}. {cols[3]}: {r[3]}. {r[4]}.")}><td><span class="pn">{r[0]}</span></td>' +
                  ''.join(f'<td data-l="{cols[i]}">{v}</td>' for i, v in enumerate(r[1:], 1)) + '</tr>' for r in where_rows(lt, t.get('_strip', ()))) + '</tbody></table>')
    ul = '<ul>' + ''.join(f'<li{ds(x)}>{x}</li>' for x in t['lines']) + '</ul>'
    tip = f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    return (f'<section id="{sid}" class="wide lays where"><h2{ds(t["h"])}>{t["h"]}</h2>'
            f'<div class="wtop"><div class="lay-wrap">{pic}</div><div class="txt">{ul}{tip}</div></div><div class="tab small many">{tb}</div></section>\n')


def words_slide(sid, t):
    "the words a beginner meets, each explained in one line"
    dl = ''.join(f'<div class="kv"{ds(a + ": " + b)}><b>{a}</b><span>{b}</span></div>' for a, b in t['words'])
    return f'<section id="{sid}" class="wide"><h2{ds(t["h"])}>{t["h"]}</h2><div class="kvs words">{dl}</div></section>\n'


CSS = '''
.cover2 .side{padding:clamp(24px,3.6vw,56px);gap:1em}.cover2 h1{font-size:clamp(30px,2.1em,58px);overflow-wrap:anywhere;hyphens:auto}.cover2 .lead{font-size:1.06em}.cover2 .level{font-size:.94em;margin-top:.8em}.cover2 .how{font-size:.86em}
section.cover2{background:var(--page)}.cover2 .covart.two-up{grid-template-columns:minmax(0,1fr) minmax(0,.82fr);align-items:stretch}
.cover2 figure{display:flex;flex-direction:column;gap:10px;min-height:0;justify-content:center}
.cover2 figure svg.cov{max-height:calc(100dvh - 230px)}
.cover2 figcaption{font-weight:600;color:var(--red);text-align:center;font-size:.8em}
.real{width:100%;border-radius:14px;overflow:hidden;background:#2a1518;box-shadow:0 4px 18px #2a151833}
.real iframe{display:block;width:100%;height:100%;border:0}
.real.yt{aspect-ratio:16/9}
.real.short{aspect-ratio:9/16}
.real.pin{aspect-ratio:345/620;max-height:calc(100dvh - 230px);margin-inline:auto;max-width:345px;background:#fff}
.level{margin-top:1.1em;display:flex;gap:.7em;align-items:center;flex-wrap:wrap;font-size:1.02em}
.level .dots{display:inline-flex;gap:6px}.level i{width:16px;height:16px;border-radius:50%;border:1.5px solid var(--red);display:block}.level i.on{background:var(--red)}
.kvs{display:grid;gap:.45em;margin-top:.8em}
.kv{display:grid;grid-template-columns:8.2em minmax(0,1fr);gap:.9em;align-items:baseline}.kv b{color:var(--red)}
.fab .tab{margin-top:.8em}.amt td:not(:first-child),.amt th:not(:first-child){text-align:right}
.pn{display:inline-grid;place-items:center;min-width:1.65em;height:1.65em;border-radius:50%;border:1.5px solid var(--red);color:var(--red);font-weight:700}
.pcs .txt.small table{font-size:.86em}
.where .wtop{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:1.4em;align-items:center;margin-top:.4em}.where .wtop .txt{margin-top:0}.where .tab{margin-top:.6em}.where table{font-size:.82em}.where td{white-space:nowrap}.where td,.where th{padding:.2em .6em}.where .pn{min-width:1.4em;height:1.4em;font-size:.9em}.where .txt li{font-size:.92em}
@media(min-width:821px){.lays.where svg.lay{min-width:0;max-height:max(calc(100dvh - 400px),330px)}}
.words .kv{grid-template-columns:11em minmax(0,1fr)}
@media(max-width:820px){.where .wtop{grid-template-columns:minmax(0,1fr)}.where td{white-space:normal}.cover2 .covart.two-up{grid-template-columns:minmax(0,1fr)}.real.pin{max-height:none;width:100%}.kv,.words .kv{grid-template-columns:minmax(0,1fr);gap:.1em}}'''
