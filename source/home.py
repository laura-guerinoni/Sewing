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
R=[f'<li class="elna"><a class="pic" href="{up}elna/{P[LANG]}" tabindex="-1" aria-hidden="true">{mach}</a><div><h2><a href="{up}elna/{P[LANG]}">{T["h"]}</a></h2><p>{T["p"]}</p><p class="go"><a class="btn" href="{up}elna/{P[LANG]}">{T["open"]}</a><a href="{up}elna/{PDF[LANG]}">{T["pdf"]}</a></p></div></li>']
SYM=pics.HID
import threed; R.append(threed.card(LANG,up,P))
if os.path.exists(f'{H}/dress_card.py'):
    import dress_card; R.append(dress_card.card(LANG,up,P))
import measured; R+=measured.cards(LANG,up,P)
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
<header><h1>{T["t"]}</h1><p>{T["lead"]}</p><nav aria-label="{T["lang"]}">{langs}</nav></header>
<main><ul class="n{len(R)}">{"".join(R)}</ul></main>
</body>
</html>
'''
threed.page(LANG,OUT,URL,P,ICON)
measured.body_page(LANG,OUT,URL,P,ICON); measured.bodice_page(LANG,OUT,URL,P,ICON)
os.makedirs(f'{OUT}/{P[LANG]}',exist_ok=True); open(f'{OUT}/{P[LANG]}index.html','w',encoding='utf-8').write(page); print('home',LANG,len(page)//1024,'KB')
if LANG=='en':
    mv=json.dumps({v:'elna/'+v for v in PDF.values()})
    open(f'{OUT}/404.html','w',encoding='utf-8').write(f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title>
<script>const m={mv}[location.pathname.split("/").pop()];if(m)location.replace("/Sewing/"+m)</script>
<style>body{{margin:0;min-height:100vh;display:grid;place-content:center;gap:12px;padding:24px;background:#7c1220;color:#fff4ea;font:18px/1.5 Figtree,Arial,sans-serif}}a{{color:inherit;font-weight:600}}h1{{margin:0;font-size:36px;line-height:1.1}}p{{margin:0}}</style>
<h1>This page has moved or never existed</h1><p><a href="/Sewing/">Go to the sewing homepage</a></p></html>''')
