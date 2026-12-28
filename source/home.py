"""Builds the homepage in one language, and the page for old links: GUIDE_LANG=en|it|de python3 home.py <output folder>"""
import os,sys,html,json
import content as C, model as m, pics
from model import LANG
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(sys.argv[1]); URL='https://laura-guerinoni.github.io/Sewing/'
P={'en':'','it':'it/','de':'de/'}; N={'en':'English','it':'Italiano','de':'Deutsch'}; up='' if LANG=='en' else '../'
esc=lambda t:html.escape(t,quote=True)
n=len(C.S)
T={'en':dict(t='Sewing',lead='Guides and patterns to keep beside your sewing machine.',lang='Language',open='Open the slides',pdf='Print (PDF)',alt='The cream and pink Elna Supermatic',d='Free sewing guides and patterns with numbered pictures, in English, Italian and German.',
     h='Elna Supermatic guide',p=f'How to set up, thread, use and look after this machine from the 1950s, and how to sew leather with it. {n} pages with a numbered picture for each step. The page can read itself aloud.'),
   'it':dict(t='Cucito',lead='Guide e cartamodelli da tenere accanto alla macchina da cucire.',lang='Lingua',open='Apri le pagine',pdf='Stampa (PDF)',alt='La Elna Supermatic color crema e rosa',d='Guide di cucito e cartamodelli gratuiti con immagini numerate, in italiano, inglese e tedesco.',
     h='Guida alla Elna Supermatic',p=f'Come preparare, infilare, usare e curare questa macchina degli anni ’50, e come cucire la pelle. {n} pagine con un’immagine numerata per ogni passo. La pagina può leggere ad alta voce.'),
   'de':dict(t='Nähen',lead='Anleitungen und Schnitte für den Platz neben der Nähmaschine.',lang='Sprache',open='Seiten öffnen',pdf='Drucken (PDF)',alt='Die Elna Supermatic in Creme und Rosa',d='Kostenlose Nähanleitungen und Schnitte mit nummerierten Bildern, auf Deutsch, Englisch und Italienisch.',
     h='Anleitung Elna Supermatic',p=f'So richtest du diese Maschine aus den 1950ern ein, fädelst sie ein, nähst mit ihr, auch Leder, und pflegst sie. {n} Seiten mit einem nummerierten Bild für jeden Schritt. Die Seite kann sich selbst vorlesen.')}[LANG]
PDF={'en':'elna-supermatic-guide-en.pdf','it':'elna-supermatic-guida-it.pdf','de':'elna-supermatic-anleitung-de.pdf'}
mach=f'<svg viewBox="-20 -30 1130 880" role="img" aria-label="{T["alt"]}"><ellipse cx="505" cy="792" rx="470" ry="26" fill="#d9b9b0"/><use href="#F"/><use href="#Fs"/><use href="#Fn"/></svg>'
F={'en':('Search guides and patterns','Search','Nothing found. Try another word, such as skirt, threading or leather.','Clear'),
   'it':('Cerca guide e cartamodelli','Cerca','Niente trovato. Prova un’altra parola, come gonna, infilare o pelle.','Cancella'),
   'de':('Anleitungen und Schnitte suchen','Suchen','Nichts gefunden. Versuch ein anderes Wort, etwa Rock, Einfädeln oder Leder.','Löschen')}[LANG]
K={'en':('Guide · {n} pages · reads aloud','Elna guide','Colette study','Resources','Jump straight in','Threading, leather, oiling, the pieces of the dress: open the page you need.'),
   'it':('Guida · {n} pagine · si legge ad alta voce','Guida Elna','Studio Colette','Risorse','Vai subito a','Infilatura, pelle, olio, i pezzi del vestito: apri la pagina che ti serve.'),
   'de':('Anleitung · {n} Seiten · liest sich vor','Anleitung Elna','Studie Colette','Inhalte','Direkt zu','Einfädeln, Leder, Ölen, die Teile des Kleids: Öffne die Seite, die du brauchst.')}[LANG]
ET={s['id']:(s['title'] if LANG=='en' else m.M.X[s['id']][0]) for s in C.S}
R=[('mac',f'<li class="card" data-k="{esc(" ".join(ET.values()))}"><a class="pic elna" href="{up}elna/{P[LANG]}" tabindex="-1" aria-hidden="true">{mach}</a><div><p class="kind">{K[0].format(n=n)}</p><h3><a href="{up}elna/{P[LANG]}">{T["h"]}</a></h3><p>{T["p"]}</p><p class="go"><a class="btn" href="{up}elna/{P[LANG]}">{T["open"]}</a><a href="{up}elna/{PDF[LANG]}">{T["pdf"]}</a></p></div></li>')]
SYM=pics.HID
import threed; R.append(('mac',threed.card(LANG,up,P)))
import millepunti3d; R.append(('mac',millepunti3d.card(LANG,up,P)))
if os.path.exists(f'{H}/dress_card.py'):
    import dress_card; DT=dress_card.info(LANG)['t']
    R.append(('pat',dress_card.card(LANG,up,P).replace('<li class="card"',f'<li class="card" data-k="{esc(" ".join(DT.values()))}"',1)))
import cutting; R.append(('pat',cutting.card(LANG,up,P)))
import petal; R.append(('pat',petal.card(LANG,up,P)))
import chantelle; R.append(('pat',chantelle.card(LANG,up,P)))
import gabbie; R.append(('pat',gabbie.card(LANG,up,P)))
import yoke; R.append(('pat',yoke.card(LANG,up,P)))
import wrap; R.append(('pat',wrap.card(LANG,up,P)))
import odette; R.append(('pat',odette.card(LANG,up,P)))
import vest; R.append(('pat',vest.card(LANG,up,P)))
import measured; _b,_d=measured.cards(LANG,up,P); R+=[('pat',_d),('body',_b)]
# the categories: chips under the search, and one group of cards for each
CAT={'en':(('','All'),('mac','Sewing machines'),('pat','Patterns'),('body','My body'),'Categories'),
     'it':(('','Tutto'),('mac','Macchine da cucire'),('pat','Cartamodelli'),('body','Il mio corpo'),'Categorie'),
     'de':(('','Alle'),('mac','Nähmaschinen'),('pat','Schnitte'),('body','Mein Körper'),'Kategorien')}[LANG]
CHIPS=f'<div class="cats" role="group" aria-label="{CAT[4]}">'+''.join(f'<button type="button" data-c="{c}" aria-pressed="{"true" if not c else "false"}">{t}</button>' for c,t in CAT[:4])+'</div>'
GRPS=''.join(f'<section class="grp" data-c="{c}" aria-labelledby="g-{c}"><h2 class="sec" id="g-{c}">{t}</h2><ul class="cards">{"".join(h for k,h in R if k==c)}</ul></section>' for c,t in CAT[1:4])
langs=''.join(f'<a href="{(up+P[l]) or "./"}" hreflang="{l}" lang="{l}"{" aria-current=true" if l==LANG else ""}><span class="l">{N[l]}</span><span class="s">{l.upper()}</span></a>' for l in P)
FONT='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400;0,600;0,700;0,800;1,400&family=Damion&display=swap">'
ICON="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%237c1220'/%3E%3Cpath d='M11 6h10v3h-2v14h2v3H11v-3h2V9h-2z' fill='%23fff4ea'/%3E%3Cpath d='M13 12h6M13 16h6M13 20h6' stroke='%237c1220' stroke-width='1.4'/%3E%3C/svg%3E"
CSS=open(f'{H}/home.css',encoding='utf-8').read()
page=f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{T["t"]}</title>
<script>/* the guide used to live here: send its old links to the new place */
{{const h=location.hash.slice(1);if({json.dumps([s["id"] for s in C.S],separators=(",",":"))}.includes(h))location.replace("{up}elna/{P[LANG]}#"+h)}}</script>
<meta name="description" content="{esc(T["d"])}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{T["t"]}"><meta property="og:description" content="{esc(T["d"])}"><meta property="og:image" content="{URL}preview.png"><meta property="og:url" content="{URL}{P[LANG]}"><meta property="og:type" content="website">
{"".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{P[l]}">' for l in P)}
<link rel="icon" href="{ICON}">{FONT}
<style>
{pics.CSS}
{CSS}</style>
</head>
<body>
{SYM}
<header><h1>{T["t"]}</h1><nav aria-label="{T["lang"]}">{langs}</nav></header>
<main><form class="find" role="search" onsubmit="return false"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m13 13 5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><input type="search" id="q" placeholder="{F[0]}" aria-label="{F[1]}" autocomplete="off" spellcheck="false"><button type="button" id="qx" aria-label="{F[3]}" hidden>×</button></form>
{CHIPS}<p class="none" id="none" hidden>{F[2]}</p>{GRPS}</main>
<script>/* search and categories: keep the cards in the chosen category whose words contain every word typed, accents ignored */
{{const q=document.getElementById('q'),x=document.getElementById('qx'),no=document.getElementById('none'),
cards=[...document.querySelectorAll('.card')],cats=[...document.querySelectorAll('.cats button')],grps=[...document.querySelectorAll('.grp')],
fold=t=>t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/’/g,"'"),
words=e=>fold(e.textContent+' '+(e.dataset.k||'')),W=new Map(cards.map(e=>[e,words(e)]));
let c='';
function run(){{const w=fold(q.value).split(/\\s+/).filter(Boolean);let nc=0;
 for(const e of cards){{const ok=(!c||e.closest('.grp').dataset.c===c)&&w.every(t=>W.get(e).includes(t));e.hidden=!ok;nc+=ok}}
 for(const g of grps)g.hidden=!g.querySelector('.card:not([hidden])');
 for(const b of cats)b.setAttribute('aria-pressed',b.dataset.c===c);
 x.hidden=!q.value;no.hidden=nc>0;
 const u=new URL(location);w.length?u.searchParams.set('q',q.value):u.searchParams.delete('q');c?u.searchParams.set('c',c):u.searchParams.delete('c');history.replaceState(null,'',u)}}
for(const b of cats)b.addEventListener('click',()=>{{c=b.dataset.c;run()}});
q.addEventListener('input',run);x.addEventListener('click',()=>{{q.value='';run();q.focus()}});
q.addEventListener('keydown',e=>{{if(e.key==='Escape'){{q.value='';run()}}}});
addEventListener('keydown',e=>{{if(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){{e.preventDefault();q.focus()}}}});
const s=new URLSearchParams(location.search),sc=s.get('c')||'';if(cats.some(b=>b.dataset.c===sc))c=sc;q.value=s.get('q')||'';if(q.value||c)run()}}</script>
</body>
</html>
'''
threed.page(LANG,OUT,URL,P,ICON); millepunti3d.page(LANG,OUT,URL,P,ICON)
measured.body_page(LANG,OUT,URL,P,ICON); measured.bodice_page(LANG,OUT,URL,P,ICON)
os.makedirs(f'{OUT}/{P[LANG]}',exist_ok=True); open(f'{OUT}/{P[LANG]}index.html','w',encoding='utf-8').write(page); print('home',LANG,len(page)//1024,'KB')
if LANG=='en':
    old={'summer-dress-steps-en.pdf':'dress/colette-dress-study-en.pdf','vestito-estivo-passi-it.pdf':'dress/vestito-colette-studio-it.pdf','sommerkleid-schritte-de.pdf':'dress/kleid-colette-studie-de.pdf'}
    old.update({f'summer-dress-eu{s}-{l}.pdf':'dress/'+('' if l=='en' else l+'/') for s in range(34,48,2) for l in('en','it','de')})  # the old paper pattern
    mv=json.dumps({**{v:'elna/'+v for v in PDF.values()},**old})
    open(f'{OUT}/404.html','w',encoding='utf-8').write(f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title>
<script>const m={mv}[location.pathname.split("/").pop()];if(m)location.replace("/Sewing/"+m)</script>
<style>body{{margin:0;min-height:100vh;display:grid;place-content:center;gap:12px;padding:24px;background:#7c1220;color:#fff4ea;font:18px/1.5 Figtree,Arial,sans-serif}}a{{color:inherit;font-weight:600}}h1{{margin:0;font-size:36px;line-height:1.1}}p{{margin:0}}</style>
<h1>This page has moved or never existed</h1><p><a href="/Sewing/">Go to the sewing homepage</a></p></html>''')
