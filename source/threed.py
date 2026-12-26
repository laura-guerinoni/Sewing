"""The 3D machine: its page in one language, and its card on the homepage. The program itself is in ../3d/app."""
import os
T={'en':dict(t='My Elna in 3D',lead='Drag to look around. Tap a part to use it.',load='Building the machine…',lang='Language',home='All sewing resources',go='Open the 3D machine',alt='The Elna Supermatic in 3D, with a red dot on each part you can touch',
     p='Turn the machine round, tap its levers and dials, and read what you are doing and what changes. Then sew a seam, wind a bobbin or try leather, step by step.'),
   'it':dict(t='La mia Elna in 3D',lead='Trascina per girarle intorno. Tocca una parte per usarla.',load='Sto costruendo la macchina…',lang='Lingua',home='Tutte le risorse di cucito',go='Apri la macchina in 3D',alt='La Elna Supermatic in 3D, con un punto rosso su ogni parte che puoi toccare',
     p='Gira intorno alla macchina, tocca leve e rotelle e leggi che cosa stai facendo e che cosa cambia. Poi fai una cucitura, avvolgi una spolina o prova la pelle, passo per passo.'),
   'de':dict(t='Meine Elna in 3D',lead='Zieh, um sie zu drehen. Tippe auf ein Teil, um es zu benutzen.',load='Ich baue die Maschine auf…',lang='Sprache',home='Alle Näh-Seiten',go='3D-Maschine öffnen',alt='Die Elna Supermatic in 3D, mit einem roten Punkt auf jedem Teil, das du berühren kannst',
     p='Dreh die Maschine, tippe auf Hebel und Räder und lies, was du gerade machst und was sich ändert. Dann näh eine Naht, wickle eine Spule auf oder probier Leder, Schritt für Schritt.')}
def card(L,up,P):
    t=T[L]; u=f'{up}3d/{P[L]}'
    k={'en':'3D model · 5 jobs, step by step','it':'Modello 3D · 5 lavori passo per passo','de':'3D-Modell · 5 Aufgaben Schritt für Schritt'}[L]
    return f'<li class="card"><a class="pic tri" href="{u}" tabindex="-1" aria-hidden="true"><img src="{up}3d/machine.webp" width="860" height="820" alt="{t["alt"]}"></a><div><p class="kind">{k}</p><h3><a href="{u}">{t["t"]}</a></h3><p>{t["p"]}</p><p class="go"><a class="btn" href="{u}">{t["go"]}</a></p></div></li>'
def page(L,OUT,URL,P,ICON):
    t=T[L]; base='./' if L=='en' else '../'; here=f'{URL}3d/'
    langs=''.join(f'<button data-l="{l}">{l.upper()}</button>' for l in P)
    h=f'''<!DOCTYPE html>
<html lang="{L}" data-base="{base}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t["t"]}</title>
<meta name="description" content="{t["p"]}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{t["t"]}"><meta property="og:description" content="{t["p"]}"><meta property="og:image" content="{here}preview.png"><meta property="og:url" content="{here}{P[L]}"><meta property="og:type" content="website">
{"".join(f'<link rel="alternate" hreflang="{l}" href="{here}{P[l]}">' for l in P)}
<link rel="icon" href="{ICON}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Damion&family=Figtree:wght@400;500;700&display=swap">
<link rel="stylesheet" href="{base}app/style.css">
</head>
<body>
<header><a id="home" href="{base}../{P[L]}" aria-label="{t["home"]}" title="{t["home"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 11.5 12 4l8.5 7.5M6 10v9.5h4.2v-5.4h3.6v5.4H18V10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></a><h1 id="title">{t["t"]}</h1><p id="lead">{t["lead"]}</p></header>
<div id="langs" role="group" aria-label="{t["lang"]}">{langs}</div>
<section id="stage"><canvas id="view" tabindex="-1"></canvas><div id="spots"></div><p id="wait">{t["load"]}</p><nav id="views"></nav></section>
<div id="sew"><button id="turn"></button><button id="knee" aria-pressed="false"></button><div id="speed" role="group"></div></div>
<aside id="panel">
  <section id="job" hidden></section>
  <section id="card" aria-live="polite"></section>
  <section id="tool"></section>
  <section id="seam"></section>
  <section id="jobs"></section>
  <section id="parts"></section>
  <footer id="foot"></footer>
</aside>
<script type="importmap">{{"imports":{{"three":"https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/"}}}}</script>
<script type="module" src="{base}app/main.js"></script>
</body>
</html>
'''
    os.makedirs(f'{OUT}/3d/{P[L]}',exist_ok=True); open(f'{OUT}/3d/{P[L]}index.html','w',encoding='utf-8').write(h); print('3d',L,len(h)//1024,'KB')
