"""The two pages that work from measurements: the 3D body and the bodice pattern, with their homepage cards.
The programs themselves are in ../body/app and ../bodice/app.
The 3D body is private: it opens with my own numbers and is locked with a password (see private.py and lock.mjs).
The bodice pattern is open to everyone in a standard EU 38, and opens with my numbers on a device where the 3D body was unlocked."""
import os, re, json, private
HOME='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 11.5 12 4l8.5 7.5M6 10v9.5h4.2v-5.4h3.6v5.4H18V10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FONT='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Damion&family=Figtree:wght@400;500;700&display=swap">'
THREE='<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/"}}</script>'
B={'en':dict(t='My body in 3D',lead='Add your measurements and the body takes your shape.',wait='Building the body…',home='All sewing resources',lang='Language',go='Open the 3D body',alt='A cream dressmaker’s form with dark red tape lines',
     p='Type your measurements and watch a dressmaker’s form take your shape. Each one says how to measure it. Your numbers stay in your own browser.'),
   'it':dict(t='Il mio corpo in 3D',lead='Aggiungi le tue misure e il corpo prende la tua forma.',wait='Sto costruendo il corpo…',home='Tutte le risorse di cucito',lang='Lingua',go='Apri il corpo in 3D',alt='Un manichino da sarta color crema con linee rosso scuro',
     p='Scrivi le tue misure e guarda un manichino da sarta prendere la tua forma. Ogni misura spiega come si prende. I tuoi numeri restano nel tuo browser.'),
   'de':dict(t='Mein Körper in 3D',lead='Trag deine Maße ein, und der Körper nimmt deine Form an.',wait='Ich baue den Körper auf…',home='Alle Näh-Seiten',lang='Sprache',go='3D-Körper öffnen',alt='Eine cremefarbene Schneiderpuppe mit dunkelroten Linien',
     p='Tippe deine Maße ein und sieh zu, wie eine Schneiderpuppe deine Form annimmt. Bei jedem Maß steht, wie du es nimmst. Deine Zahlen bleiben in deinem Browser.')}
D={'en':dict(t='Bodice pattern',go='Open the pattern',p='A fitted top drafted from your own measurements. Download it full size on A4 paper, or draw it yourself with a numbered picture for each step.',alt='The front and back pieces of a bodice pattern'),
   'it':dict(t='Cartamodello del corpetto',go='Apri il cartamodello',p='Un corpetto aderente disegnato sulle tue misure. Scaricalo a grandezza naturale su fogli A4, oppure disegnalo da te con un’immagine numerata per ogni passo.',alt='I pezzi davanti e dietro del cartamodello di un corpetto'),
   'de':dict(t='Oberteil-Schnitt',go='Schnitt öffnen',p='Ein anliegendes Oberteil, gezeichnet nach deinen Maßen. Lade es in Originalgröße auf A4 herunter oder zeichne es selbst, mit einem nummerierten Bild für jeden Schritt.',alt='Vorder- und Rückenteil eines Oberteil-Schnitts')}
def cards(L,up,P):
    o=[]
    for k,t,img in (('body',B[L],'<img src="{up}body/form.webp" width="620" height="1165" alt="{alt}">'),('bodice',D[L],'<img src="{up}bodice/pieces.svg" width="565" height="505" alt="{alt}">')):
        kind={'body':{'en':'3D model · private, with a password','it':'Modello 3D · privato, con password','de':'3D-Modell · privat, mit Passwort'},'bodice':{'en':'Pattern · from your measurements','it':'Cartamodello · dalle tue misure','de':'Schnitt · aus deinen Maßen'}}[k][L]
        u=f'{up}{k}/{P[L]}'; o.append(f'<li class="card"><a class="pic {k}" href="{u}" tabindex="-1" aria-hidden="true">{img.format(up=up,alt=t["alt"])}</a><div><p class="kind">{kind}</p><h3><a href="{u}">{t["t"]}</a></h3><p>{t["p"]}</p><p class="go"><a class="btn" href="{u}">{t["go"]}</a></p></div></li>')
    return o
def head(L,t,d,here,P,ICON,css,img='preview.png'):
    return f'''<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="{here}{img}"><meta property="og:url" content="{here}{P[L]}"><meta property="og:type" content="website">
{"".join(f'<link rel="alternate" hreflang="{l}" href="{here}{P[l]}">' for l in P)}
<link rel="icon" href="{ICON}">
{FONT}
<link rel="stylesheet" href="{css}">'''
def top(L,base,P,b,t,lead,extra=''):
    langs=''.join(f'<button type="button" data-l="{l}">{l.upper()}</button>' for l in P)
    return f'''<header><a id="home" href="{base}../{P[L]}" aria-label="{b["home"]}" title="{b["home"]}">{HOME}</a><h1 id="title">{t}</h1><p id="lead">{lead}</p></header>
<div id="langs" role="group" aria-label="{b["lang"]}">{langs}</div>'''
BODY='''<section id="stage"><canvas id="view" tabindex="-1"></canvas><p id="label" aria-hidden="true" hidden></p><p id="wait">{wait}</p><nav id="views"></nav></section>
<main id="panel">
  <section id="card"></section>
  <section class="set"><p id="count"></p><p id="tape" class="soft"></p><h3 id="h-top"></h3><div class="list" id="tops"></div></section>
  <section class="set"><h3 id="h-next"></h3><p id="p-next" class="soft"></p><div class="list" id="nexts"></div></section>
  <section class="set"><h3 id="h-legs"></h3><p id="p-legs" class="soft"></p><div class="list" id="legs"></div></section>
  <section class="set"><h3 id="h-arms"></h3><p id="p-arms" class="soft"></p><div class="list" id="arms"></div></section>
  <section class="set"><h3 id="h-fig"></h3><p id="p-fig" class="soft"></p><div id="fig"></div></section>
  {pat}<section class="set"><h3 id="h-file"></h3><p id="priv" class="soft"></p><div class="seg"><button id="save" type="button"></button><button id="open" type="button"></button><button id="clear" type="button"></button></div><input id="file" type="file" accept=".json,application/json" hidden><p id="msg" role="status"></p></section>
  <p id="note" class="soft"></p>
</main>'''
PAT='<section class="set"><p id="p-pat"></p><a id="pat" class="btn" href="{u}"></a></section>\n  '
# my own numbers, kept locked: the 3D body carries them inside its locked page, the bodice pattern reads ../body/mine.lock
def mine_js():
    t=open(private.path('mine.js'),encoding='utf-8').read()
    json.loads(re.search(r'window\.MINE\s*=\s*(\{.*\})\s*;?\s*$',t,re.S).group(1))  # must stay plain data
    return t
def mine_lock(OUT):
    "my numbers as data, locked, for the bodice pattern"
    t=mine_js(); j=re.search(r'window\.MINE\s*=\s*(\{.*\})\s*;?\s*$',t,re.S).group(1)
    tmp=os.path.join(private.PRIV,'mine.json'); open(tmp,'w',encoding='utf-8').write(json.dumps(json.loads(j),ensure_ascii=False,separators=(',',':')))
    try: private.lock_data(tmp,os.path.join(OUT,'body','mine.lock'))
    finally: os.remove(tmp)
# on the bodice page: if this device kept the key, unlock my numbers, then start the program
OPEN_MINE='''<script type="module">
try{{const K='sewing-lock-key',k=localStorage.getItem(K)||sessionStorage.getItem(K),u=s=>Uint8Array.from(atob(s.trim()),c=>c.charCodeAt(0));
 if(k){{const r=await fetch('{base}../body/mine.lock');if(r.ok){{const b=u(await r.text()),key=await crypto.subtle.importKey('raw',u(k),'AES-GCM',false,['decrypt']);
 window.MINE=JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({{name:'AES-GCM',iv:b.slice(0,12)}},key,b.slice(12))))}}}}}}catch{{}}
await import('{base}app/main.js');
</script>'''
def body_page(L,OUT,URL,P,ICON):
    b=B[L]; base='./' if L=='en' else '../'
    h=f'''<!DOCTYPE html>
<html lang="{L}" data-base="{base}" data-pattern="{base}../bodice/">
<head>
{head(L,b["t"],b["p"],URL+"body/",P,ICON,base+"app/style.css")}
</head>
<body>
{top(L,base,P,b,b["t"],b["lead"])}
{BODY.format(wait=b["wait"],pat=PAT.format(u=f"{base}../bodice/{P[L]}"))}
{THREE}
<script>
{mine_js()}</script>
<script type="module" src="{base}app/main.js"></script>
</body>
</html>
'''
    f=f'{OUT}/body/{P[L]}index.html'; os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w',encoding='utf-8').write(h); private.lock([f]); print('body',L,'locked')
TUT='https://inthefolds.com/blog/2016/2/22/how-to-draft-a-bodice-block'
BODICE='''<section id="work"><div>
<div><h2 id="h-pieces"></h2><div id="pieces"></div></div>
<div id="side">
  <div class="set"><h3 id="h-nums"></h3><p id="p-nums" class="soft"></p><p id="state" class="soft"></p><div id="nums"></div><p id="err" role="status"></p><div class="seg" id="acts"></div><p><a class="tobody" data-k="how" href="{body}"></a></p></div>
  <div class="set"><h3 id="h-opt"></h3>
    <label class="opt"><span><span id="l-close"></span><small id="p-close"></small></span><input id="o-close" type="checkbox"></label>
    <label class="opt"><span id="l-arm"></span><select id="o-arm"></select></label>
    <label class="opt"><span id="l-neck"></span><select id="o-neck"></select></label></div>
  <p id="big" class="warn" hidden></p>
  <div class="set"><button id="dl" type="button"></button><p id="dlp" class="soft" role="status"></p></div>
</div></div></section>
<section><div id="made"><h2 id="h-got"></h2><table id="got"></table><p id="shnote" class="soft"></p><p><a class="tobody" data-k="see" href="{body}"></a></p></div></section>
<section id="do"><div class="head"><div id="tabs" role="group"></div><button id="all" type="button"></button></div><p id="tabp" class="soft"></p><ol id="steps"></ol>
<div id="ctl"><button id="prev" type="button"></button><button id="next" type="button"></button><button id="read" type="button"></button><span class="track"><span id="bar"></span></span></div></section>
<section id="end"><p id="untested"></p><p><span id="credit"></span> <a href="{tut}" target="_blank" rel="noopener">“How to draft a bodice block”</a> <span id="credit2"></span></p></section>'''
LEAD={'en':'A fitted top drafted from your own measurements.','it':'Un corpetto aderente disegnato sulle tue misure.','de':'Ein anliegendes Oberteil, gezeichnet nach deinen Maßen.'}
def bodice_page(L,OUT,URL,P,ICON):
    b=D[L]; base='./' if L=='en' else '../'
    h=f'''<!DOCTYPE html>
<html lang="{L}" data-base="{base}" data-body="{base}../body/">
<head>
{head(L,b["t"],b["p"],URL+"bodice/",P,ICON,base+"app/style.css")}
</head>
<body>
{top(L,base,P,B[L],b["t"],LEAD[L])}
<main>
{BODICE.format(body=f"{base}../body/{P[L]}",tut=TUT)}
</main>
{OPEN_MINE.format(base=base)}
</body>
</html>
'''
    if L=='en': mine_lock(OUT)
    os.makedirs(f'{OUT}/bodice/{P[L]}',exist_ok=True); open(f'{OUT}/bodice/{P[L]}index.html','w',encoding='utf-8').write(h); print('bodice',L)
if __name__=='__main__':
    P={'en':'','it':'it/','de':'de/'}; I="data:,"
    for l in P: body_page(l,'..','https://laura-guerinoni.github.io/Sewing/',P,I); bodice_page(l,'..','https://laura-guerinoni.github.io/Sewing/',P,I)
