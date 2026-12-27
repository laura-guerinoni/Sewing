"""The Chantelle dress in my size: the PDF of my pattern, the fabric to buy, how to fold and cut, and how to sew.
Builds chantelle/ in one language: GUIDE_LANG=en|it|de python3 chantelle.py <site folder>
The homepage card comes from card(), called by home.py.

The Chantelle dress is a design by Dressmaking Amóre, who sells the pattern. Mine was drafted in my size from her two videos
and her shop page. chantelle/chantelle_site.json holds what the pictures need: the dress, the pieces of the PDF's sheets,
the fabric layouts a program found, and the garment numbers the text quotes. It holds no measurements. The pattern scripts
and my measurements stay private: when the pattern changes, the PDF in chantelle/ and that file are copied in again."""
import os, sys, re, html, json, math
import cutting as C
from cutting import esc, fmt, pth, poly, line, txt, svg, ds, slide, table, FONT, ICON, arrow_btn, UI, P, N, rd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); L = C.L; up = C.up
D = json.load(open(os.path.join(H, 'chantelle', 'chantelle_site.json'))); NUM = D['nums']; B = NUM['buy']
URL = 'https://laura-guerinoni.github.io/Sewing/chantelle/'
PDF = 'chantelle-dress-my-size.pdf'                                   # in chantelle/, made by the private pattern script
SHOP, V1, V2 = 'https://dressmakingamore.com/products/chantellepattern', 'https://www.youtube.com/watch?v=I2J_P8_sbYI', 'https://www.youtube.com/watch?v=_SFhPVmcvLQ'
INK, PAP, ROSE, ROSE2, FAB, RED, CREAM, MUTE, FACE = '#2a1518', '#fffaf0', '#e9c6cc', '#a5545d', '#ead2d4', '#7c1220', '#fff4ea', '#8a5a60', '#f3e3cf'
W = {'en': dict(front='Front', back='Back', sel='selvedges, one on top of the other', fold='fold', long='long', buy='buy {x}', half=('{w} cm', 'folded in half')),
     'it': dict(front='Davanti', back='Dietro', sel='cimose, una sull’altra', fold='piega', long='di lunghezza', buy='compra {x}', half=('{w} cm', 'piegata a metà')),
     'de': dict(front='Vorn', back='Hinten', sel='Webkanten, aufeinander', fold='Bruch', long='lang', buy='kauf {x}', half=('{w} cm,', 'zur Hälfte gefaltet'))}[L]
mm = lambda v: f'{fmt(v, 1)} m'
cm = lambda v: f'{fmt(v, 0 if abs(v - round(v)) < .05 else 1)} cm'
LEN_ = lambda k: f'{fmt(NUM["length"][k] / 100, 2)} m'

# ---------- pictures, in cm
def centroid(Q):
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]): c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    return (cx / (3 * a), cy / (3 * a)) if abs(a) > 1e-9 else Q[0]
def badge(x, y, k, r=3.2):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{RED}"/>' + txt(x, y + .1, str(k), r * 1.3, CREAM)

def dress_svg(label, cls='pic', nums=True):
    "the dress, front and back, as page 2 of the PDF draws it"
    V = D['views']; o = []
    for l in V['lines']:
        w = l['w']
        if l['fill']: o.append(poly(l['p'], ROSE, INK, .45))                   # the dress and its sleeves
        elif w >= 1.2: o.append(line(l['p'], INK, 1.0))                        # the zip
        elif w >= .6: o.append(line(l['p'], INK, .45))                         # the sleeve bands
        else: o.append(line(l['p'], ROSE2, .4 if w > .4 else .3))             # seams and gathers
    for t in V['texts']:
        if t['t'] in ('Front', 'Back'): o.append(txt(t['x'], t['y'] + 3.2, W['front' if t['t'] == 'Front' else 'back'], 4.6, RED))
        elif nums: o.append(txt(t['x'], t['y'], t['t'], 3.4, INK))
    Q = [q for l in V['lines'] for q in l['p']]; x0, x1 = min(q[0] for q in Q) - 1, max(q[0] for q in Q) + 1; y0, y1 = min(q[1] for q in Q) - 1, max(q[1] for q in Q) + 7
    return svg(f'{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}', ''.join(o), label, cls)

def pieces_svg(label):
    "sheet A (pieces 1, 2, 3, 4, 6 and 7) and sheet B (the sleeve) beside it, as the PDF lays them"
    o = []; dx = max(q[0] for g in D['A'] for q in g['cut']) + 5; hmax = 0
    for sheet, ox in ((D['A'], 0), (D['B'], dx)):
        for g in sheet:
            T = lambda q: (q[0] + ox, q[1]); o.append(poly([T(q) for q in g['cut']], FACE if g['k'] in ('6', '7') else PAP, INK, .3))
            for e in g['fold']: o.append(line([T(q) for q in e], RED, .7, '2.4 1.2'))
            for c in g['lines']: o.append(line([T(q) for q in c], RED, .5, '1.2 .9'))
            x, y = T(g['label']); o.append(badge(x, y, g['k'], 3.6))
            hmax = max(hmax, max(q[1] for q in g['cut']))
    wmax = dx + max(q[0] for g in D['B'] for q in g['cut'])
    return svg(f'-1 -1 {wmax + 2:.1f} {hmax + 2:.1f}', ''.join(o), label)

def lay_svg(key, label, cls='lay'):
    "the fabric folded in two, its length along the picture: the selvedges above, the fold below, the length and the width measured"
    lt = D['layouts'][key]; Fw, Ln = lt['folded'], lt['length']; m, y0 = 4, 10; T = lambda q: (q[1] + m, Fw - q[0] + y0)
    o = [f'<rect x="{m}" y="{y0}" width="{Ln:.1f}" height="{Fw}" fill="{FAB}"/>', line([(m, y0), (m + Ln, y0)], MUTE, .6), line([(m, y0 + Fw), (m + Ln, y0 + Fw)], RED, .9, '2.4 1.2'),
         txt(m + 1, y0 - 3.2, W['sel'], 4.2, MUTE, 600, 'start'), txt(m + 1, y0 + Fw + 3.4, W['fold'], 4.2, RED, 700, 'start')]
    for p_ in lt['pieces']:
        Q = [T(q) for q in p_['cut']]; o.append(poly(Q, FACE if p_['k'] in ('6', '7') and key.startswith(('fabric', 'oneway')) else PAP, INK, .3))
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

# ---------- the words
IDS = ['start', 'credit', 'pdf', 'look', 'pieces', 'fit', 'buy', 'fold', 'cut140', 'cut150', 'lining', 'inter', 'sew1', 'sew2', 'sew3', 'sew4', 'sew5', 'sew6']
a_ = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
X = {
 'en': dict(title='Chantelle dress in my size', desc='My own pattern for an A-line dress with a square neck, princess seams and puff sleeves, drafted from Dressmaking Amóre’s videos: the PDF, the fabric to buy, how to fold and cut, and how to sew. It reads itself aloud.',
  cover=dict(h='Chantelle dress', lead='An A-line dress with a square neck, princess seams and short puff sleeves, fully lined. My own pattern in my size, drafted from Dressmaking Amóre’s videos: the PDF, how to fold and cut the fabric, and how to sew.', how='Use Next and Back, or the arrow keys. Listen reads the page aloud.'),
  credit=dict(h='Where it comes from', lines=['The Chantelle dress is a design by Dressmaking Amóre. She sells the pattern in every size, with her own instructions, in {shop}.',
              'Her two videos show the pieces and how she sews the dress: {v1} and {v2}.',
              'This guide and my PDF are not her pattern. I drafted the shapes in my size from what the videos and her shop page show: the pieces, the ease and the fabric. The drawings and the words are my own.'],
              tip='For another size, or her full booklet, buy her pattern.', links=('her shop', 'part 1 on YouTube', 'part 2 on YouTube')),
  pdf=dict(h='The PDF', lead='Full size on A4 paper, black only, with the 1.5 cm seam allowance and the hems included. Print page 1 first and check its 5 cm square. Tap the name to download it.',
           cols=['PDF', 'Pages', 'Pieces', 'Fabric, 140 / 150 cm wide'], name='Chantelle dress', pieces='1 to 7, and the lining from 1 to 5', lining='and {l} of lining',
           tip='Sheet A has pieces 1, 2, 3, 4, 6 and 7, sheet B the sleeve. Page 3 of the PDF shows where its pages go, page 4 how to fold the fabric.'),
  look=dict(h='The dress', lines=['Seven panels go round the body: a centre front, two side fronts, two side backs and two centre backs. There is no waist seam: the princess seams shape the bust and the waist.',
            'The neck is square, {nw} wide at the bottom. At the front the princess seams start at its corners; at the back they start in the middle of the shoulder.',
            'Short puff sleeves, gathered at the cap. Below the hips the skirt flares out to {hem} round the hem.',
            'An invisible zip closes the centre back. Inside: neck facings and a full lining, with sleeves too.']),
  pieces=dict(h='The 7 pieces', lines=['1 to 4 make the body: 1 is cut on the fold, 2, 3 and 4 in pairs.', '5 is the sleeve. 6 and 7 are the neck facings: 6 on the fold, 7 in a pair.',
              'The lining is pieces 1 to 5 cut short on the dotted red lines: under the facings at the top, and a little shorter at the hem.']),
  fit=dict(h='How it fits', lines=['Bust: 6 cm more than mine, like the maker’s.', 'Waist: 4 cm more than mine, like the maker’s.', 'Hips: 6 cm more than mine. Below them the skirt flares.',
           'Upper arm: 3 cm more than mine, like the maker’s. The cap is {cap} longer than the armhole: that is the puff.',
           'Length: {skirt} from the waist to the hem, above the knee. To change it, change the hem.'],
           tip='Sew a test dress in cheap fabric first, without lining or sleeves, and pin the zip. Check the bust, the square neck and the length, and take in or let out at the princess seams.'),
  buy=dict(h='What to buy', lines=['Fabric: a medium woven, such as cotton, linen or crepe. {f140} if it is 140 cm wide, {f150} if it is 150 cm.',
           'A print that goes one way, or a fabric with a pile like velvet: {o140} or {o150}, because no piece may lie upside down.',
           'Lining, in viscose or cotton voile: {l140} or {l150}. Woven fusible interfacing 90 cm wide: {i}.',
           'Fusible stay tape 1.3 cm wide, {tape}, for the neck and the zip. An invisible zip of 56 to 60 cm, and an invisible zip foot.'],
           tip='Each amount is the shortest layout found on fabric folded in two, and 10% more for washing and for straightening the ends.'),
  fold=dict(h='Fold the fabric', lines=['Fold it in two lengthways, selvedge on selvedge, right side inside.', 'Pieces 1 and 6 go on the fold: lay their FOLD edge exactly on it and don’t cut along it. Open them out: each is one whole piece.',
            'Every other piece is cut once through both layers. That gives its pair, a left and a right.', 'Keep every grain arrow parallel to the fold: measure from both ends of the arrow to the fold, the two must be the same.']),
  cut140=dict(h='Fabric 140 cm wide', lines=['Folded, it is 70 cm wide. The pieces take {L} of its length: buy {B}.', 'Pieces 1 and 6 lie on the fold. The sleeves and the facings fill the gaps. The small arrows are the grain.']),
  cut150=dict(h='Fabric 150 cm wide', lines=['Folded, it is 75 cm wide. The pieces take {L} of its length: buy {B}.', 'For a print that goes one way, every piece must point the same way: buy {O}.']),
  lining=dict(h='The lining', lines=['Fold the paper of pieces 1 to 5 back on their dotted line, or trace them down to it. The facings 6 and 7 are not cut in lining.',
              'Fold the lining like the fabric: 1 on the fold, 2 to 5 through both layers.', 'Here, lining 140 cm wide. On 150 cm the pieces take {L2}: buy {B2}.']),
  inter=dict(h='The interfacing', lines=['Fold it in two as well. 6 on the fold, 7 through both layers.', 'And a strip of {s} through both layers: one for each sleeve hem.', 'Fuse each piece to the wrong side of the same piece of fabric, under a pressing cloth.']),
  sew1=dict(h='Before you sew', lines=['Fuse the interfacing to facings 6 and 7, and the strips to the hem allowance of both sleeves.',
            'Press stay tape along the neck of 1, 2 and 4, and along the centre back of the 4s, over the sewing line. It keeps them from stretching.', 'Snip every notch 3 mm into the allowance.']),
  sew2=dict(h='The back and the zip', lines=['Sew each 4 to a 3, matching the notches. Press the seams open over a tailor’s ham.',
            'Sew the invisible zip to the centre back of the two 4s, 2 cm from the edge: from just below the sewing line of the neck to the zip notch.', 'Close the zip and sew the centre back below it.']),
  sew3=dict(h='The front, shoulders and sides', lines=['Sew a 2 to each side of 1, from the corner of the neck down, matching the bust notch.', 'Press open. Clip the allowance at the bust, so the seam lies flat.',
            'Sew the shoulders and the side seams. Press them open.']),
  sew4=dict(h='The sleeves', lines=['Sew two rows of long stitches on the cap, between the notches. Sew the sleeve seam.', 'Pin the sleeve into the armhole: the notch at the top on the shoulder seam, the other notches on theirs.',
            'Pull the threads until the cap fits, spread the gathers evenly, and sew.']),
  sew5=dict(h='The lining and the neck', lines=['Sew the lining like the dress, sleeves too. Sew its centre back only below the zip notch.',
            'Sew the 7s to 6 at the shoulders, then the facing to the top edge of the lining. Press towards the lining.',
            'Lay the lining on the dress, right sides together. Sew its centre back to the zip tape, then all round the neck. Clip into the square corners, trim, turn and understitch the facing.']),
  sew6=dict(h='The hems', lines=['Dress: turn up 4 cm and sew it by hand.', 'Lining: turn its edge under 1 cm twice and sew it. It hangs free, 2.5 cm above the dress.',
            'Sleeves: turn up 3 cm. Turn the lining’s edge under 1 cm and sew it by hand over the hem allowance.'])),
 'it': dict(title='Vestito Chantelle nella mia taglia', desc='Il mio cartamodello per un vestito svasato con scollo quadrato, tagli princesse e maniche a sbuffo, ricavato dai video di Dressmaking Amóre: il PDF, la stoffa da comprare, come piegare e tagliare, e come cucire. Si legge ad alta voce.',
  cover=dict(h='Vestito Chantelle', lead='Un vestito svasato con scollo quadrato, tagli princesse e maniche corte a sbuffo, tutto foderato. Il mio cartamodello nella mia taglia, ricavato dai video di Dressmaking Amóre: il PDF, come piegare e tagliare la stoffa, e come cucire.', how='Usa Avanti e Indietro, oppure le frecce della tastiera. Ascolta legge la pagina ad alta voce.'),
  credit=dict(h='Da dove viene', lines=['Il vestito Chantelle è un modello di Dressmaking Amóre. Lei vende il cartamodello in tutte le taglie, con le sue istruzioni, nel {shop}.',
              'I suoi due video mostrano i pezzi e come cuce il vestito: {v1} e {v2}.',
              'Questa guida e il mio PDF non sono il suo cartamodello. Ho disegnato le forme nella mia taglia da quello che mostrano i video e la pagina del negozio: i pezzi, l’agio e la stoffa. I disegni e le parole sono miei.'],
              tip='Per un’altra taglia, o per il suo libretto completo, compra il suo cartamodello.', links=('suo negozio', 'parte 1 su YouTube', 'parte 2 su YouTube')),
  pdf=dict(h='Il PDF', lead='A grandezza naturale su fogli A4, solo nero, con il margine di cucitura di 1,5 cm e gli orli già compresi. Stampa prima la pagina 1 e controlla il suo quadrato di 5 cm. Tocca il nome per scaricarlo.',
           cols=['PDF', 'Pagine', 'Pezzi', 'Stoffa, alta 140 / 150 cm'], name='Vestito Chantelle', pieces='da 1 a 7, e la fodera da 1 a 5', lining='e {l} di fodera',
           tip='Il foglio A ha i pezzi 1, 2, 3, 4, 6 e 7, il foglio B la manica. La pagina 3 del PDF mostra dove vanno le sue pagine, la pagina 4 come piegare la stoffa.'),
  look=dict(h='Il vestito', lines=['Sette pezzi girano intorno al corpo: un centro davanti, due fianchi davanti, due fianchi dietro e due centri dietro. Non c’è cucitura in vita: i tagli princesse modellano il seno e la vita.',
            'Lo scollo è quadrato, largo {nw} in basso. Davanti i tagli princesse partono dai suoi angoli; dietro partono a metà spalla.',
            'Maniche corte a sbuffo, arricciate in cima. Sotto i fianchi la gonna si allarga fino a {hem} di giro all’orlo.',
            'Una zip invisibile chiude il centro dietro. Dentro: le paramonture dello scollo e una fodera completa, anche nelle maniche.']),
  pieces=dict(h='I 7 pezzi', lines=['Da 1 a 4 fanno il corpo: l’1 si taglia in piega, il 2, il 3 e il 4 in coppia.', 'Il 5 è la manica. Il 6 e il 7 sono le paramonture dello scollo: il 6 in piega, il 7 in coppia.',
              'La fodera è fatta dai pezzi da 1 a 5 accorciati sulle linee rosse a puntini: sotto le paramonture in alto, e un po’ più corta all’orlo.']),
  fit=dict(h='Come veste', lines=['Seno: 6 cm più della mia misura, come nel modello originale.', 'Vita: 4 cm più della mia, come nel modello originale.', 'Fianchi: 6 cm più dei miei. Sotto si apre la gonna.',
           'Braccio: 3 cm più del mio, come nel modello originale. La testa della manica è più lunga del giro manica di {cap}: è lo sbuffo.',
           'Lunghezza: {skirt} dalla vita all’orlo, sopra il ginocchio. Per cambiarla, cambia l’orlo.'],
           tip='Cuci prima un vestito di prova in una stoffa economica, senza fodera né maniche, e chiudi la zip con gli spilli. Controlla il seno, lo scollo quadrato e la lunghezza, e stringi o allarga sui tagli princesse.'),
  buy=dict(h='Cosa comprare', lines=['Stoffa: un tessuto di peso medio, come cotone, lino o crêpe. {f140} se è alta 140 cm, {f150} se è alta 150 cm.',
           'Una stampa con un verso, o una stoffa col pelo come il velluto: {o140} o {o150}, perché nessun pezzo può stare a testa in giù.',
           'Fodera, in viscosa o voile di cotone: {l140} o {l150}. Teletta adesiva tessuta alta 90 cm: {i}.',
           'Nastro termoadesivo largo 1,3 cm, {tape}, per lo scollo e la zip. Una zip invisibile da 56 a 60 cm e il piedino per zip invisibili.'],
           tip='Ogni quantità è il piazzamento più corto trovato sulla stoffa piegata a metà, più il 10% per il lavaggio e per pareggiare i bordi.'),
  fold=dict(h='Piega la stoffa', lines=['Piegala a metà per il lungo, cimosa su cimosa, dritto all’interno.', 'I pezzi 1 e 6 vanno in piega: metti il loro bordo FOLD esattamente sulla piega e non tagliarlo. Quando li apri, ognuno è un pezzo intero.',
            'Ogni altro pezzo si taglia una volta attraverso i due strati. Così hai la sua coppia, un destro e un sinistro.', 'Tieni ogni freccia del drittofilo parallela alla piega: misura dai due capi della freccia alla piega, le due misure devono essere uguali.']),
  cut140=dict(h='Stoffa alta 140 cm', lines=['Piegata, è larga 70 cm. I pezzi occupano {L} di lunghezza: compra {B}.', 'I pezzi 1 e 6 stanno sulla piega. Le maniche e le paramonture riempiono gli spazi. Le frecce piccole sono il drittofilo.']),
  cut150=dict(h='Stoffa alta 150 cm', lines=['Piegata, è larga 75 cm. I pezzi occupano {L} di lunghezza: compra {B}.', 'Per una stampa con un verso, tutti i pezzi devono puntare nello stesso verso: compra {O}.']),
  lining=dict(h='La fodera', lines=['Piega indietro la carta dei pezzi da 1 a 5 sulla loro linea a puntini, o ricalcali fino a lì. Le paramonture 6 e 7 non si tagliano in fodera.',
              'Piega la fodera come la stoffa: l’1 in piega, dal 2 al 5 attraverso i due strati.', 'Qui, fodera alta 140 cm. Con 150 cm i pezzi occupano {L2}: compra {B2}.']),
  inter=dict(h='La teletta', lines=['Piega a metà anche questa. Il 6 in piega, il 7 attraverso i due strati.', 'E una striscia di {s} attraverso i due strati: una per l’orlo di ogni manica.', 'Stira ogni pezzo sul rovescio dello stesso pezzo di stoffa, sotto un panno.']),
  sew1=dict(h='Prima di cucire', lines=['Stira la teletta sulle paramonture 6 e 7, e le strisce sul margine dell’orlo delle due maniche.',
            'Stira il nastro termoadesivo lungo lo scollo di 1, 2 e 4, e lungo il centro dietro dei 4, sopra la linea di cucitura. Così non si allargano.', 'Incidi ogni tacca per 3 mm nel margine.']),
  sew2=dict(h='Il dietro e la zip', lines=['Cuci ogni 4 a un 3, facendo combaciare le tacche. Stira le cuciture aperte sul cuscino da sarto.',
            'Cuci la zip invisibile al centro dietro dei due 4, a 2 cm dal bordo: da appena sotto la linea di cucitura dello scollo fino alla tacca della zip.', 'Chiudi la zip e cuci il centro dietro sotto di essa.']),
  sew3=dict(h='Il davanti, le spalle e i fianchi', lines=['Cuci un 2 su ogni lato dell’1, dall’angolo dello scollo in giù, facendo combaciare la tacca del seno.', 'Stira aperto. Incidi il margine sul seno, così la cucitura resta piatta.',
            'Cuci le spalle e i fianchi. Stira le cuciture aperte.']),
  sew4=dict(h='Le maniche', lines=['Cuci due file di punti lunghi sulla testa della manica, tra le tacche. Cuci la cucitura della manica.', 'Appunta la manica nel giro manica: la tacca in cima sulla cucitura della spalla, le altre tacche sulle loro.',
            'Tira i fili finché la testa si adatta, distribuisci le arricciature in modo uniforme e cuci.']),
  sew5=dict(h='La fodera e lo scollo', lines=['Cuci la fodera come il vestito, maniche comprese. Cuci il suo centro dietro solo sotto la tacca della zip.',
            'Cuci i 7 al 6 sulle spalle, poi la paramontura al bordo in alto della fodera. Stira verso la fodera.',
            'Metti la fodera sul vestito, dritto contro dritto. Cuci il suo centro dietro al nastro della zip, poi tutto intorno allo scollo. Incidi negli angoli dello scollo, rifila, rivolta e fai la sottoimpuntura sulla paramontura.']),
  sew6=dict(h='Gli orli', lines=['Vestito: gira 4 cm e cucilo a mano.', 'Fodera: gira il bordo due volte di 1 cm e cucilo. Resta libera, 2,5 cm sopra il vestito.',
            'Maniche: gira 3 cm. Gira il bordo della fodera di 1 cm e cucilo a mano sopra il margine dell’orlo.'])),
 'de': dict(title='Chantelle-Kleid in meiner Größe', desc='Mein eigener Schnitt für ein ausgestelltes Kleid mit eckigem Ausschnitt, Prinzessnähten und Puffärmeln, nach den Videos von Dressmaking Amóre: das PDF, der Stoff, Falten und Zuschnitt, Nähen. Die Seite liest sich vor.',
  cover=dict(h='Chantelle-Kleid', lead='Ein ausgestelltes Kleid mit eckigem Ausschnitt, Prinzessnähten und kurzen Puffärmeln, ganz gefüttert. Mein eigener Schnitt in meiner Größe, nach den Videos von Dressmaking Amóre: das PDF, wie du den Stoff faltest und zuschneidest, und wie du nähst.', how='Nimm Weiter und Zurück oder die Pfeiltasten. Anhören liest die Seite vor.'),
  credit=dict(h='Woher es kommt', lines=['Das Chantelle-Kleid ist ein Entwurf von Dressmaking Amóre. Sie verkauft den Schnitt in allen Größen, mit ihrer eigenen Anleitung, in {shop}.',
              'Ihre zwei Videos zeigen die Teile und wie sie das Kleid näht: {v1} und {v2}.',
              'Diese Anleitung und mein PDF sind nicht ihr Schnitt. Ich habe die Formen in meiner Größe nach dem gezeichnet, was die Videos und ihre Shopseite zeigen: die Teile, die Zugaben und den Stoff. Die Zeichnungen und die Worte sind meine eigenen.'],
              tip='Für eine andere Größe oder ihr ganzes Heft kauf ihren Schnitt.', links=('ihrem Shop', 'Teil 1 auf YouTube', 'Teil 2 auf YouTube')),
  pdf=dict(h='Das PDF', lead='In Originalgröße auf A4, nur schwarz, mit 1,5 cm Nahtzugabe und den Säumen. Druck zuerst Seite 1 und miss ihr 5-cm-Quadrat nach. Tipp auf den Namen, um es herunterzuladen.',
           cols=['PDF', 'Seiten', 'Teile', 'Stoff, 140 / 150 cm breit'], name='Chantelle-Kleid', pieces='1 bis 7, und das Futter aus 1 bis 5', lining='und {l} Futter',
           tip='Bogen A hat die Teile 1, 2, 3, 4, 6 und 7, Bogen B den Ärmel. Seite 3 des PDFs zeigt, wohin seine Seiten gehören, Seite 4, wie du den Stoff faltest.'),
  look=dict(h='Das Kleid', lines=['Sieben Teile gehen um den Körper: eine vordere Mitte, zwei vordere Seitenteile, zwei hintere Seitenteile und zwei hintere Mitten. Es gibt keine Taillennaht: die Prinzessnähte formen Brust und Taille.',
            'Der Ausschnitt ist eckig, unten {nw} breit. Vorn beginnen die Prinzessnähte an seinen Ecken, hinten in der Mitte der Schulter.',
            'Kurze Puffärmel, oben gekräuselt. Unter den Hüften stellt der Rock bis auf {hem} Saumweite aus.',
            'Ein nahtverdeckter Reißverschluss schließt die hintere Mitte. Innen: Besätze am Ausschnitt und ein ganzes Futter, auch in den Ärmeln.']),
  pieces=dict(h='Die 7 Teile', lines=['1 bis 4 bilden den Körper: 1 wird im Bruch zugeschnitten, 2, 3 und 4 paarweise.', '5 ist der Ärmel. 6 und 7 sind die Besätze am Ausschnitt: 6 im Bruch, 7 paarweise.',
              'Das Futter sind die Teile 1 bis 5, an den roten gepunkteten Linien gekürzt: oben unter den Besätzen, und am Saum etwas kürzer.']),
  fit=dict(h='Wie es sitzt', lines=['Brust: 6 cm mehr als mein Maß, wie im Original.', 'Taille: 4 cm mehr als meine, wie im Original.', 'Hüften: 6 cm mehr als meine. Darunter stellt der Rock aus.',
           'Oberarm: 3 cm mehr als meiner, wie im Original. Die Ärmelkugel ist {cap} länger als das Armloch: das ist der Puff.',
           'Länge: {skirt} von der Taille bis zum Saum, über dem Knie. Um sie zu ändern, ändere den Saum.'],
           tip='Näh zuerst ein Probekleid aus billigem Stoff, ohne Futter und Ärmel, und steck den Reißverschluss. Prüf Brust, Ausschnitt und Länge, und nimm an den Prinzessnähten ein oder gib zu.'),
  buy=dict(h='Was du kaufst', lines=['Stoff: ein mittelschwerer Webstoff, etwa Baumwolle, Leinen oder Crêpe. {f140} bei 140 cm Breite, {f150} bei 150 cm.',
           'Ein Druck mit Richtung oder ein Stoff mit Flor wie Samt: {o140} oder {o150}, weil kein Teil auf dem Kopf liegen darf.',
           'Futter aus Viskose oder Baumwollvoile: {l140} oder {l150}. Gewebte Bügeleinlage, 90 cm breit: {i}.',
           'Formband 1,3 cm breit, {tape}, für Ausschnitt und Reißverschluss. Ein nahtverdeckter Reißverschluss von 56 bis 60 cm und das passende Füßchen.'],
           tip='Jede Menge ist das kürzeste gefundene Schnittbild auf doppelt gelegtem Stoff, plus 10 % fürs Waschen und zum Geradeschneiden der Enden.'),
  fold=dict(h='Falte den Stoff', lines=['Falte ihn längs zur Hälfte, Webkante auf Webkante, rechte Seite innen.', 'Die Teile 1 und 6 kommen in den Bruch: leg ihre Kante FOLD genau an den Bruch und schneide dort nicht. Aufgeklappt ist jedes ein ganzes Teil.',
            'Jedes andere Teil schneidest du einmal durch beide Lagen. Das gibt sein Paar, ein linkes und ein rechtes.', 'Jeder Fadenlaufpfeil liegt parallel zum Bruch: miss von beiden Enden des Pfeils zum Bruch, beide Maße müssen gleich sein.']),
  cut140=dict(h='Stoff, 140 cm breit', lines=['Gefaltet ist er 70 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.', 'Die Teile 1 und 6 liegen im Bruch. Ärmel und Besätze füllen die Lücken. Die kleinen Pfeile zeigen den Fadenlauf.']),
  cut150=dict(h='Stoff, 150 cm breit', lines=['Gefaltet ist er 75 cm breit. Die Teile brauchen {L} der Länge: kauf {B}.', 'Bei einem Druck mit Richtung müssen alle Teile in dieselbe Richtung zeigen: kauf {O}.']),
  lining=dict(h='Das Futter', lines=['Falte das Papier der Teile 1 bis 5 an ihrer gepunkteten Linie um, oder zeichne sie bis dahin ab. Die Besätze 6 und 7 werden nicht aus Futter geschnitten.',
              'Falte das Futter wie den Stoff: 1 im Bruch, 2 bis 5 durch beide Lagen.', 'Hier: Futter, 140 cm breit. Bei 150 cm brauchen die Teile {L2}: kauf {B2}.']),
  inter=dict(h='Die Einlage', lines=['Falte auch sie zur Hälfte. 6 im Bruch, 7 durch beide Lagen.', 'Und ein Streifen von {s} durch beide Lagen: einer für jeden Ärmelsaum.', 'Bügle jedes Teil unter einem Tuch auf die linke Seite des gleichen Stoffteils.']),
  sew1=dict(h='Bevor du nähst', lines=['Bügle die Einlage auf die Besätze 6 und 7, und die Streifen auf die Saumzugabe beider Ärmel.',
            'Bügle Formband an den Ausschnitt von 1, 2 und 4 und an die hintere Mitte der 4er, über die Nahtlinie. So dehnen sie sich nicht.', 'Knips jeden Knips 3 mm in die Zugabe.']),
  sew2=dict(h='Rücken und Reißverschluss', lines=['Näh jede 4 an eine 3, Knips auf Knips. Bügle die Nähte über einem Bügelkissen auseinander.',
            'Näh den nahtverdeckten Reißverschluss an die hintere Mitte der zwei 4er, 2 cm vom Rand: von knapp unter der Nahtlinie des Ausschnitts bis zum Reißverschluss-Knips.', 'Schließ den Reißverschluss und näh die hintere Mitte darunter.']),
  sew3=dict(h='Vorderteil, Schultern und Seiten', lines=['Näh eine 2 an jede Seite der 1, von der Ecke des Ausschnitts nach unten, Brustknips auf Brustknips.', 'Bügle sie auseinander. Knips die Zugabe an der Brust ein, damit die Naht flach liegt.',
            'Näh die Schultern und die Seitennähte. Bügle sie auseinander.']),
  sew4=dict(h='Die Ärmel', lines=['Näh zwei Reihen lange Stiche über die Ärmelkugel, zwischen den Knipsen. Näh die Ärmelnaht.', 'Steck den Ärmel ins Armloch: der obere Knips auf die Schulternaht, die anderen Knipse auf ihre.',
            'Zieh die Fäden, bis die Kugel passt, verteil die Kräuselung gleichmäßig und näh.']),
  sew5=dict(h='Futter und Ausschnitt', lines=['Näh das Futter wie das Kleid, mit Ärmeln. Näh seine hintere Mitte nur unter dem Reißverschluss-Knips.',
            'Näh die 7er an den Schultern an die 6, dann den Besatz an die Oberkante des Futters. Bügle zum Futter.',
            'Leg das Futter rechts auf rechts auf das Kleid. Näh seine hintere Mitte an das Reißverschlussband, dann rund um den Ausschnitt. Knips in die Ecken, schneide zurück, wende und steppe den Besatz unter.']),
  sew6=dict(h='Die Säume', lines=['Kleid: schlag 4 cm um und näh ihn von Hand.', 'Futter: schlag die Kante zweimal 1 cm um und näh sie. Es hängt frei, 2,5 cm über dem Kleid.',
            'Ärmel: schlag 3 cm um. Schlag die Kante des Futters 1 cm um und näh sie von Hand auf die Saumzugabe.']))}[L]

def fill(t, **k): return dict(t, lines=[x.format(**k) for x in t['lines']])
def cover(t):
    return (f'<section id="start" class="cover"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p></div>'
            f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="covart">{dress_svg(t["h"], "cov", False)}</div></section>\n')

def slides():
    t = X; p = t['pdf']; lk = t['credit']['links']; st = NUM['strip']
    pdf = table('pdf', p, p['cols'], [[f'<a href="{up}{PDF}" download>{p["name"]}</a>', str(NUM['pages']), p['pieces'], f'{mm(B["fabric140"])} / {mm(B["fabric150"])}, ' + p['lining'].format(l=mm(B['lining140']))]])
    return [cover(t['cover']), slide('credit', fill(t['credit'], shop=a_(SHOP, lk[0]), v1=a_(V1, lk[1]), v2=a_(V2, lk[2]))), pdf,
            slide('look', fill(t['look'], nw=cm(NUM['neck_w']), hem=cm(NUM['hem'])), dress_svg(t['look']['h'])),
            slide('pieces', t['pieces'], pieces_svg(t['pieces']['h'])),
            slide('fit', fill(t['fit'], cap=cm(NUM['cap_extra']), skirt=cm(NUM['skirt']))),
            slide('buy', fill(t['buy'], f140=mm(B['fabric140']), f150=mm(B['fabric150']), o140=mm(B['oneway140']), o150=mm(B['oneway150']), l140=mm(B['lining140']), l150=mm(B['lining150']),
                              i=mm(B['interfacing90']), tape=mm(NUM['tape']))),
            slide('fold', t['fold'], C.fold_svg()),
            slide('cut140', fill(t['cut140'], L=LEN_('fabric140'), B=mm(B['fabric140'])), lay_svg('fabric140', t['cut140']['h']), 'wide'),
            slide('cut150', fill(t['cut150'], L=LEN_('fabric150'), B=mm(B['fabric150']), O=mm(B['oneway150'])), lay_svg('fabric150', t['cut150']['h']), 'wide'),
            slide('lining', fill(t['lining'], L2=LEN_('lining150'), B2=mm(B['lining150'])), lay_svg('lining140', t['lining']['h']), 'wide'),
            slide('inter', fill(t['inter'], s=f'{fmt(st[0], 0)} × {fmt(st[1], 0)} cm'), lay_svg('interfacing90', t['inter']['h'], 'pic')),
            slide('sew1', t['sew1']), slide('sew2', t['sew2']), slide('sew3', t['sew3']), slide('sew4', t['sew4']), slide('sew5', t['sew5']), slide('sew6', t['sew6'])]

CSS = C.CSS + '''
.covart{grid-template-columns:minmax(0,1fr)}
.txt a{color:var(--red);font-weight:600}
.lays svg.lay{max-height:calc(100dvh - 440px)}'''

def card(lang, up_, P_):
    "the homepage card, in the homepage's language"
    T = {'en': ('Pattern and guide · reads aloud', 'Chantelle dress', 'My pattern in my size for an A-line dress with a square neck, princess seams and puff sleeves, drafted from Dressmaking Amóre’s videos. The PDF, the fabric to buy, folding, cutting and sewing.', 'Open the guide', 'Dress (PDF)'),
         'it': ('Cartamodello e guida · si legge ad alta voce', 'Vestito Chantelle', 'Il mio cartamodello nella mia taglia per un vestito svasato con scollo quadrato, tagli princesse e maniche a sbuffo, ricavato dai video di Dressmaking Amóre. Il PDF, la stoffa da comprare, come piegare, tagliare e cucire.', 'Apri la guida', 'Vestito (PDF)'),
         'de': ('Schnitt und Anleitung · liest sich vor', 'Chantelle-Kleid', 'Mein Schnitt in meiner Größe für ein ausgestelltes Kleid mit eckigem Ausschnitt, Prinzessnähten und Puffärmeln, nach den Videos von Dressmaking Amóre. Das PDF, der Stoff, Falten, Zuschnitt und Nähen.', 'Anleitung öffnen', 'Kleid (PDF)')}[lang]
    u = f'{up_}chantelle/{P_[lang]}'
    return (f'<li class="card"><a class="pic chantelle" href="{u}" tabindex="-1" aria-hidden="true">{dress_svg(T[1], "cardpic", False)}</a><div><p class="kind">{T[0]}</p><h3><a href="{u}">{T[1]}</a></h3>'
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
