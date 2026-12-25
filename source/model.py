import re,os,sys
GUIDE=os.environ.get('GUIDE','elna')      # which guide to build: elna or dress
if GUIDE=='dress':
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dress')); import dress_text as C; it,de=C.it,C.de
else: import content as C, it, de
LANG=os.environ.get('GUIDE_LANG','en'); M={'it':it,'de':de}.get(LANG)
URL=f'https://laura-guerinoni.github.io/Sewing/{GUIDE}/'
PG={s['id']:i+1 for i,s in enumerate(C.S)}
def fill(t): return re.sub(r'\{p:(\w+)\}',lambda m:str(PG[m[1]]),t)
PARTS=C.PARTS if GUIDE=='dress' else [C.A,C.B,C.X,C.C,C.M,C.R]
if GUIDE=='dress': PN,PD=C.PN[LANG],dict(zip(PARTS,C.PD[LANG]))
else:
 PN={'en':{p:p for p in PARTS},
  'it':dict(zip(PARTS,('Prima preparazione','Cucito di ogni giorno','Accessori','Cucire la pelle','Manutenzione','Puleggia in gomma'))),
  'de':dict(zip(PARTS,('Erstes Einrichten','Nähen im Alltag','Zubehör','Leder nähen','Pflege','Reibrad aus Gummi')))}[LANG]
 PD=dict(zip(PARTS,{'en':('From the plug to a first test seam.','Stitches, tension, and help when something goes wrong.','What the feet, discs and tools are for.','Needle, thread, foot and settings.','Oiling, brushing and yearly care.','Check it, protect it and replace it.'),
  'it':('Dalla spina alla prima cucitura di prova.','Punti, tensione e aiuto se qualcosa non va.','A che cosa servono piedini, dischi e attrezzi.','Ago, filo, piedino e impostazioni.','Olio, pennello e controllo annuale.','Come controllarla, proteggerla e cambiarla.'),
  'de':('Vom Stecker bis zur ersten Probenaht.','Stiche, Spannung und Hilfe, wenn etwas nicht klappt.','Wozu Füße, Scheiben und Werkzeug da sind.','Nadel, Garn, Fuß und Einstellungen.','Ölen, bürsten und jährliche Prüfung.','Prüfen, schonen und austauschen.')}[LANG]))
U={'en':dict(src='Source: ',pages='Pages {a} to {b}',red=('Red and blue','Red thread is the top thread. Blue is the bobbin thread. Red arrows show what moves.'),note=('The note at the bottom','It says where the advice comes from: Elna’s own book, a video, or general sewing practice.'),
  online=('With a voice, online','The same guide reads itself aloud, in English, Italian and German: <a href="{u}">laura-guerinoni.github.io/Sewing/elna</a>'),paper=('On paper','Every page prints on one A4 sheet, lying sideways.'),
  listen=('Listen','Press Listen. Your phone or computer reads the page aloud, and marks the line it is reading.'),move=('Move and print','Use the arrows or swipe. The list at the top opens any page. You can also <a href="{pdf}">print the guide as a PDF</a>.'),
  covp='An unofficial guide, not made by Elna.',covw='An unofficial guide, not made by Elna. Press Listen to hear each page.',num='Number',step='Step'),
 'it':dict(src='Fonte: ',pages='Pagine {a}–{b}',red=('Rosso e blu','Il filo rosso è quello sopra. Il blu è quello della spolina. Le frecce rosse mostrano che cosa si muove.'),note=('La nota in fondo','Dice da dove viene il consiglio: dal libretto Elna, da un video o dalla pratica del cucito.'),
  online=('Con la voce, online','La stessa guida si legge ad alta voce, in italiano, inglese e tedesco: <a href="{u}it/">laura-guerinoni.github.io/Sewing/elna/it</a>'),paper=('Su carta','Ogni pagina si stampa su un foglio A4 orizzontale.'),
  listen=('Ascolta','Premi Ascolta. Il telefono o il computer legge la pagina e segna la riga che sta leggendo.'),move=('Sfoglia e stampa','Usa le frecce o scorri con il dito. L’elenco in alto apre qualsiasi pagina. Puoi anche <a href="{pdf}">stampare la guida in PDF</a>.'),
  covp='Guida non ufficiale, non fatta da Elna.',covw='Guida non ufficiale, non fatta da Elna. Premi Ascolta per sentire ogni pagina.',num='Numero',step='Passo'),
 'de':dict(src='Quelle: ',pages='Seiten {a} bis {b}',red=('Rot und Blau','Der rote Faden ist der Oberfaden, der blaue der Unterfaden. Rote Pfeile zeigen, was sich bewegt.'),note=('Die Notiz unten','Sie sagt, woher der Rat kommt: aus der Anleitung von Elna, aus einem Video oder aus der Nähpraxis.'),
  online=('Mit Stimme, online','Dieselbe Anleitung liest sich selbst vor, auf Deutsch, Englisch und Italienisch: <a href="{u}de/">laura-guerinoni.github.io/Sewing/elna/de</a>'),paper=('Auf Papier','Jede Seite passt quer auf ein A4-Blatt.'),
  listen=('Anhören','Drück auf Anhören. Dein Handy oder Computer liest die Seite vor und markiert die Zeile, die er gerade liest.'),move=('Blättern und drucken','Nimm die Pfeile oder wische. Die Liste oben öffnet jede Seite. Du kannst die Anleitung auch <a href="{pdf}">als PDF drucken</a>.'),
  covp='Keine offizielle Anleitung, nicht von Elna.',covw='Keine offizielle Anleitung, nicht von Elna. Drück auf Anhören, um jede Seite zu hören.',num='Nummer',step='Schritt')}[LANG]
if GUIDE=='dress': U.update(C.U[LANG])
if LANG=='it' and GUIDE=='elna': SRCT=[(s.replace('Elna’s 1957 book',{'it':'libretto Elna del 1957'}['it']),d) if s.startswith('Elna’s') else (s,d) for s,d in it.SRC]
def srct(t):
    if LANG=='en' or not t: return t
    for a,b in M.SRC: t=t.replace(a,b)
    return t
def tab(s):
    if LANG=='en': return s['cols'],s['rows']
    T=M.TAB[s['id']]; i=s['id']; R=s['rows']
    if i in('sources','sources2'):
        nm=T[2] if isinstance(T[2],dict) else {R[0][0]:T[2]}
        return T[0],[(nm.get(r[0],r[0]),u,r[2]) for r,u in zip(R,T[1])]
    if i=='pbuy':
        n=T[1]; return T[0],[(n[k],)+tuple(T[2][k])+(R[k][3],) for k in(0,1)]+[n[2]]
    return T
def slides():
    o=[]
    for s in C.S:
        d=dict(s); d['n']=PG[s['id']]; d['partn']=PN.get(s['part'],''); d['src']=srct(s['src'])
        if M:
            x=M.X[s['id']]; d['title']=x[0]; d['tip']=x[2]; d['lines']=[(l[0],t) if isinstance(l,tuple) else t for l,t in zip(s['lines'],x[1])]
            if len(x)>3: d['voice']=x[3]
        if s['kind']=='table': d['cols'],d['rows']=tab(s)
        if LANG=='it' and s['id']=='aextra': d['w']=[43,57]
        for k in('title','tip','src','voice'):
            if k in d: d[k]=fill(d[k])
        d['lines']=[(l[0],fill(l[1])) if isinstance(l,tuple) else fill(l) for l in d['lines']]
        if 'rows' in d: d['rows']=[tuple(fill(c) for c in r) for r in d['rows']]
        o.append(d)
    return o
RP={'en':[('130/705 H LL','one thirty, seven oh five, H, L L'),('130/705 H','one thirty, seven oh five, H'),('3½','three and a half'),('2½','two and a half'),('flat 2 mm punch','flat two millimetre punch'),('12 to 13 cm','twelve to thirteen centimetres'),(' cm',' centimetres'),(' mm',' millimetres'),('towards +','towards plus'),('towards −','towards minus'),('1957','nineteen fifty-seven'),('1956','nineteen fifty-six'),('722077','seven two two, zero seven seven'),('722010','seven two two, zero one zero'),('SZ','zero')],
 'it':[('130/705 H LL','centotrenta, settecentocinque, acca, elle elle'),('130/705 H','centotrenta, settecentocinque, acca'),('3½','tre e mezzo'),('2½','due e mezzo'),('12–13 cm','dodici o tredici centimetri'),('220–230','duecentoventi o duecentotrenta'),(' cm',' centimetri'),(' mm',' millimetri'),('verso +','verso più'),('verso −','verso meno'),('722077','sette due due, zero sette sette'),('722010','sette due due, zero uno zero'),('SZ','zero')],
 'de':[('130/705 H LL','hundertdreißig, siebenhundertfünf, H, L L'),('130/705 H','hundertdreißig, siebenhundertfünf, H'),('3½','dreieinhalb'),('2½','zweieinhalb'),('2-mm-Durchschlag','Zwei-Millimeter-Durchschlag'),(' cm',' Zentimeter'),(' mm',' Millimeter'),('Richtung +','Richtung plus'),('Richtung −','Richtung minus'),('722077','sieben zwei zwei, null sieben sieben'),('722010','sieben zwei zwei, null eins null'),('SZ','null')]}[LANG]
if GUIDE=='dress': RP=C.RP[LANG]+RP
def say(t):
    t=re.sub(r'<br>',' ',t); t=re.sub(r'<i>.*?</i>','',t); t=re.sub(r'<[^>]+>','',t); t=re.sub(r'\b0([1-9])\b',r'SZ \1',t); t=re.sub(r'\bSZ (\d)',r'SZ \1',t)
    for a,b in RP: t=t.replace(a,b)
    return re.sub(r'\s+',' ',re.sub(r'[“”„«»]','',t).replace('’',"'")).strip()
def sents(t): return [x for x in re.split(r'(?<=[.!?:])\s+(?=[A-ZÄÖÜÈ])',t) if x]
def spoken_lines(s):
    "the lines of a page as they are read aloud"
    w=U['step'] if s['id'] in C.STEP_WORD else U['num']; o=[]; n=s.get('start',1)
    for l in s['lines']:
        if s['kind']=='board': o.append(f'{w} {n}. {l}'); n+=1
        elif isinstance(l,tuple): o.append(f'{w} {l[0]}. {l[1]}')
        else: o.append(l)
    return o
def spoken(s):
    if 'voice' in s: return say(s['voice'])
    L=[s['title']+'.']+spoken_lines(s)+([s['tip']] if s['tip'] else [])
    return ' '.join(say(x) for x in L)
if __name__=='__main__':
    for s in slides(): print(s['n'],s['id'],'|',s['src'],'|',spoken(s)[:5000])
