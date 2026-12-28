"""Builds the online slides and the print pages for one language: GUIDE_LANG=en|it|de python3 site.py <output folder>"""
import os,re,json,sys,html
import model as m, pics
C=m.C
if m.GUIDE=='dress': import dress_pics as boards
else: import boards
from model import U,PARTS,PN,PD,PG,LANG,URL
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(sys.argv[1]); rd=lambda f:open(f'{H}/{f}',encoding='utf-8').read()
ID={s['id']:i for i,s in enumerate(C.S)}
def link(t): return re.sub(r'\{p:(\w+)\}',lambda k:f'<a href="#{k[1]}">{PG[k[1]]}</a>',t)
m.fill=link; S=m.slides(); esc=lambda t:html.escape(t,quote=True)
TITLE={'en':'Elna Supermatic guide','it':'Guida alla Elna Supermatic','de':'Anleitung Elna Supermatic'}
DESC={'en':'An illustrated guide to the vintage Elna Supermatic sewing machine that reads itself aloud: set-up, threading, leather, care and the rubber pulley.',
 'it':'Guida illustrata, con lettura ad alta voce, alla macchina da cucire Elna Supermatic: preparazione, infilatura, pelle, cura e puleggia in gomma.',
 'de':'Bebilderte Anleitung mit Vorlesefunktion für die alte Nähmaschine Elna Supermatic: Einrichten, Einfädeln, Leder, Pflege und Reibrad.'}[LANG]
if m.GUIDE=='dress': TITLE,DESC=C.TITLE,C.DESC[LANG]
UI={'en':dict(back='Back',next='Next',listen='Listen',pause='Pause',opt='Voice',voice='Voice',auto='Turn the page by itself',pdf='Print <span class="l">(PDF)</span>',go='Go to page',std='Standard voice',lang='Language',
  none='This device has no English voice. You can add one in its settings, under text to speech.',fail='This browser can’t read the page aloud. Try Chrome, Safari or Edge.'),
 'it':dict(back='Indietro',next='Avanti',listen='Ascolta',pause='Pausa',opt='Voce',voice='Voce',auto='Cambia pagina da sola',pdf='Stampa <span class="l">(PDF)</span>',go='Vai alla pagina',std='Voce standard',lang='Lingua',
  none='Questo dispositivo non ha una voce italiana. Puoi aggiungerla nelle impostazioni, nella sezione sulla sintesi vocale.',fail='Questo browser non può leggere la pagina ad alta voce. Prova Chrome, Safari o Edge.'),
 'de':dict(back='Zurück',next='Weiter',listen='Anhören',pause='Pause',opt='Stimme',voice='Stimme',auto='Seiten von selbst umblättern',pdf='Drucken <span class="l">(PDF)</span>',go='Zur Seite',std='Standardstimme',lang='Sprache',
  none='Dieses Gerät hat keine deutsche Stimme. Du kannst in den Einstellungen unter Sprachausgabe eine hinzufügen.',fail='Dieser Browser kann die Seite nicht vorlesen. Versuch es mit Chrome, Safari oder Edge.')}[LANG]
PDF=lambda l:{'en':'elna-supermatic-guide-en.pdf','it':'elna-supermatic-guida-it.pdf','de':'elna-supermatic-anleitung-de.pdf'}[l]
if m.GUIDE=='dress': PDF=lambda l:C.PDF[l]
up='' if LANG=='en' else '../'
def ds(s,t): return '' if 'voice' in s else f' data-s="{esc(m.say(t))}"'
def row(s,k,t,n=None): return f'<div class="row"{ds(s,f"{U["step" if s["id"] in C.STEP_WORD else "num"]} {k}. {t}")}><p class="k"><span>{k}</span></p><p class="t">{t}</p></div>'
def body(s):
    L=s['lines']
    if any(isinstance(l,tuple) for l in L): return ''.join(row(s,*l) if isinstance(l,tuple) else f'<p{ds(s,l)}>{l}</p>' for l in L)
    g='ul' if s.get('ul') else 'ol'; return f'<{g}>'+''.join(f'<li{ds(s,l)}>{l}</li>' for l in L)+f'</{g}>'
def svg(s,cls,fit='meet'): return pics.D[s['pic']].out().replace('<svg ',f'<svg class="{cls}" preserveAspectRatio="xMidYMid {fit}" ',1)
def rng(p): n=[s for s in S if s['part']==p]; return n[0],n[-1]
def cover_pic(s):
    "the cover picture; the dress study shows its drawing next to a photo of the real dress, embedded from where it was published"
    p=svg(s,"cov","meet" if m.GUIDE=="dress" else "slice")
    if 'covr' not in U: return p
    p=re.sub(r'viewBox="[^"]*"',f'viewBox="{C.COVCROP}"',p,count=1).replace('xMidYMid meet','xMidYMin meet',1)
    e=C.EMB[C.COVEMB][0]; cap=lambda t:f'<figcaption{ds(s,t+".")}>{t}</figcaption>'
    return f'<div class="pair"><figure>{p}{cap(U["covd"])}</figure><figure class="vid"><div class="emb"><iframe src="{e}" title="{esc(re.sub("<[^>]+>","",U["covr"]))}" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin"></iframe></div>{cap(U["covr"])}</figure></div>'
LV={'en':('Level','{n} of 5',['very easy','easy','medium','harder','hard']),'it':('Livello','{n} su 5',['facilissimo','facile','medio','più difficile','difficile']),'de':('Stufe','{n} von 5',['sehr leicht','leicht','mittel','schwerer','schwer'])}[LANG]
def cover_more(s):
    "the dress study's cover also shows the level of difficulty, the best fabric and one tip"
    if not s.get('level'): return ''
    n=s['level']; t=f'{LV[0]} {LV[1].format(n=n)}: {LV[2][n-1]}.'
    dots=''.join(f'<i class="{"on" if i<n else ""}"></i>' for i in range(5))
    return f'<p class="level"{ds(s,t)}><span class="dots" aria-hidden="true">{dots}</span><b>{t}</b></p>'+''.join(f'<p class="covx"{ds(s,x)}>{link(x)}</p>' for x in s['lines'][1:])
def slide(s):
    k=s['kind']; h=f'<h2{ds(s,s["title"]+".")}>{s["title"]}</h2>'; tip=f'<p class="tip"{ds(s,s["tip"])}>{s["tip"]}</p>' if s['tip'] else ''
    foot=f'<p class="foot">{"<b>"+s["partn"]+"</b>" if s["partn"] else ""}{(U["src"]+s["src"]) if s["src"] else ""}</p>' if s['partn'] or s['src'] else ''
    v=f" data-v='{esc(json.dumps(m.sents(m.say(s['voice'])),ensure_ascii=False))}'" if 'voice' in s else ''; c=''
    if k=='cover':
        c='cover'; b=f'<div class="side"><div><h1{ds(s,s["title"]+".")}>{s["title"]}</h1><p class="lead"{ds(s,s["lines"][0])}>{s["lines"][0]}</p>{cover_more(s)}</div><p class="how">{U["covw"]}</p></div>{cover_pic(s)}'
    elif k=='contents':
        c='wide'; P=''.join(f'<div><h3>{PN[p]}</h3><p>{PD[p]} <a href="#{rng(p)[0]["id"]}">{U["pages"].format(a=rng(p)[0]["n"],b=rng(p)[1]["n"])}</a></p></div>' for p in PARTS)
        Q=''.join(f'<div><h3>{a}</h3><p>{link(t).format(pdf=up+PDF(LANG))}</p></div>' for a,t in (U['listen'],U['move'],U['red'],U['note'])); b=f'{h}<div class="con"><div class="col parts">{P}</div><div class="col">{Q}</div></div>'
    elif k=='table':
        c='wide'; many=' many' if len(s['cols'])>4 else ''
        t='<table><thead><tr>'+''.join(f'<th style="width:{x}%">{a}</th>' for a,x in zip(s['cols'],s['w']))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td data-l="{esc(s["cols"][j])}">{"<b>"+a+"</b>" if j==0 else a}</td>' for j,a in enumerate(r))+'</tr>' for r in s['rows'])+'</tbody></table>'
        b=f'{h}<div class="tab{" small" if s.get("small") else ""}{many}">{t}</div>{tip}{foot}'
    elif k=='board':
        c='board'; L=s['lines']; B=boards.B[s['id']]; assert len(B)==len(L),s['id']; n0=s['start']
        b=f'{h}<ol class="steps n{len(L)}" start="{n0}">'+''.join(f'<li{ds(s,f"{U["step"]} {n0+i}. {t}")}>{p.svg(n0+i)}<p>{t}</p></li>' for i,(p,t) in enumerate(zip(B,L)))+f'</ol>{tip}{foot}'
    elif k=='photos':
        c='photos'; F=lambda e,l:f'<figure><div class="emb"><iframe src="{e}" title="{esc(re.sub("<[^>]+>","",l))}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin"></iframe></div><figcaption{ds(s,l)}>{l}</figcaption></figure>'
        b=f'{h}<div class="real n{len(s["items"])}">'+''.join(F(e,l) for (_,e,u),l in zip(s['items'],s['lines']))+f'</div>{tip}{foot}'
    elif k=='parts':
        c='two' if len(s['lines'])>8 else ''; b=f'{h}<div class="step">{svg(s,"pic")}<div class="names">'+''.join(row(s,a,t) for a,t in s['lines'])+f'</div></div>{foot}'
    else: b=f'{h}<div class="step">{svg(s,"pic")}<div class="txt">{body(s)}</div></div>{tip}{foot}'
    return f'<section id="{s["id"]}"{f" class={chr(34)}{c}{chr(34)}" if c else ""}{v}>{b}</section>\n'
def options():
    o='';p=None
    for s in S:
        if s['partn']!=p:
            if p: o+='</optgroup>'
            p=s['partn']; o+=f'<optgroup label="{esc(p)}">' if p else ''
        o+=f'<option value="{s["id"]}">{s["n"]}. {re.sub("<[^>]+>"," ",s["title"])}</option>'
    return o+('</optgroup>' if p else '')
P={'en':'','it':'it/','de':'de/'}; HOME={'en':('../','All sewing resources'),'it':('../../it/','Tutte le risorse di cucito'),'de':('../../de/','Alle Näh-Seiten')}[LANG]; N={'en':'English','it':'Italiano','de':'Deutsch'}
langs=''.join(f'<a href="{(up+P[l]) or "./"}" data-h="{(up+P[l]) or "./"}" hreflang="{l}" lang="{l}" aria-label="{N[l]}"{" aria-current=true" if l==LANG else ""}><span class="l">{N[l]}</span><span class="s">{l.upper()}</span></a>' for l in P)
FONT='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400;0,600;0,700;1,400&family=Damion&display=swap">'
ICON="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%237c1220'/%3E%3Cpath d='M11 6h10v3h-2v14h2v3H11v-3h2V9h-2z' fill='%23fff4ea'/%3E%3Cpath d='M13 12h6M13 16h6M13 20h6' stroke='%237c1220' stroke-width='1.4'/%3E%3C/svg%3E"
arrow=lambda d:f'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
TXT=json.dumps({k:UI[k] for k in('listen','pause','none','fail','std')}|{'title':TITLE[LANG]},ensure_ascii=False)
page=f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{TITLE[LANG]}</title>
<meta name="description" content="{esc(DESC)}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{TITLE[LANG]}"><meta property="og:description" content="{esc(DESC)}"><meta property="og:image" content="{URL}preview.png"><meta property="og:url" content="{URL}{P[LANG]}"><meta property="og:type" content="website">
{"".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{P[l]}">' for l in P)}
<link rel="icon" href="{ICON}">{FONT}
<script>document.documentElement.classList.add('js')</script>
<style>
{pics.CSS}{getattr(C,"CSS","")}
{rd("web.css")}{"section.cover h1{font-size:clamp(38px,4.1vw,72px)}" if m.GUIDE=="dress" and LANG=="de" else ""}{".cover .level{margin-top:.6em;display:flex;gap:.7em;align-items:center;flex-wrap:wrap;font-size:.92em}.cover .level .dots{display:inline-flex;gap:6px}.cover .level i{width:15px;height:15px;border-radius:50%;border:1.5px solid var(--red);display:block}.cover .level i.on{background:var(--red)}.cover .covx{margin-top:.4em;font-size:.84em;line-height:1.35}.cover .covx a{color:var(--red)}" if m.GUIDE=="dress" else ""}</style>
</head>
<body>
{pics.HID}
<div class="app">
<header class="top"><a class="home" href="{HOME[0]}" aria-label="{HOME[1]}" title="{HOME[1]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 11.5 12 4l8.5 7.5M6 10v9.5h4.2v-5.4h3.6v5.4H18V10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></a><select id="go" aria-label="{UI["go"]}">{options()}</select><a class="pdf" href="{up}{PDF(LANG)}">{UI["pdf"]}</a><nav class="lang" aria-label="{UI["lang"]}">{langs}</nav></header>
<main>
{"".join(slide(s) for s in S)}</main>
<p id="cap" role="status"></p>
<div class="ctl"><span id="num"></span><div class="mid"><button id="back" class="nav" aria-label="{UI["back"]}">{arrow("M12.5 3.5 6 10l6.5 6.5")}<span class="bt">{UI["back"]}</span></button><button id="play"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 1.5v17L18 10z" fill="currentColor"/></svg><span>{UI["listen"]}</span></button><button id="next" class="nav" aria-label="{UI["next"]}"><span class="bt">{UI["next"]}</span>{arrow("M7.5 3.5 14 10l-6.5 6.5")}</button></div>
<details class="opt"><summary>{UI["opt"]}</summary><div><label for="voice">{UI["voice"]}</label><select id="voice"></select><label class="chk"><input type="checkbox" id="auto">{UI["auto"]}</label></div></details></div>
</div>
<script>window.TXT={TXT}</script>
<script>
{rd("web.js")}</script>
</body>
</html>
'''
os.makedirs(f'{OUT}/{P[LANG]}',exist_ok=True); open(f'{OUT}/{P[LANG]}index.html','w',encoding='utf-8').write(page); print(LANG,len(page)//1024,'KB')
