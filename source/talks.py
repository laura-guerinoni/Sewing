"""The presentations linked from the 3D body: what suits an hourglass figure, what nine style and fitting books say about mine,
how to fit patterns to my body, and garments to sew next.
Builds body/look/, body/books/, body/fit/ and body/sew/ in one language: GUIDE_LANG=en|it|de python3 talks.py <site folder>
The words are in talks_text.py, which is private: it is kept locked in private.lock and the pages are locked with a password (see private.py).
The photos are in body/look/img/, each with its author and licence in talks_photos.json."""
import os,sys,re,html,json,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import private
sys.path.insert(0,os.path.dirname(private.path('talks_text.py')))
import talks_text as X
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(sys.argv[1]); L=os.environ.get('GUIDE_LANG','en')
rd=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
esc=lambda t:html.escape(t,quote=True)
P={'en':'','it':'it/','de':'de/'}; N={'en':'English','it':'Italiano','de':'Deutsch'}; up='' if L=='en' else '../'
URL='https://laura-guerinoni.github.io/Sewing/body/'
UI={'en':dict(lvl='Level',of='of',go_to='Pattern and size chart',vid='Video',back='Back',next='Next',listen='Listen',pause='Pause',opt='Voice',voice='Voice',auto='Turn the page by itself',go='Go to page',std='Standard voice',lang='Language',home='My body in 3D',photo='Photo',pin='Search Pinterest',more='Also',
  none='This device has no English voice. You can add one in its settings, under text to speech.',fail='This browser can’t read the page aloud. Try Chrome, Safari or Edge.'),
 'it':dict(lvl='Livello',of='su',go_to='Cartamodello e tabella taglie',vid='Video',back='Indietro',next='Avanti',listen='Ascolta',pause='Pausa',opt='Voce',voice='Voce',auto='Cambia pagina da sola',go='Vai alla pagina',std='Voce standard',lang='Lingua',home='Il mio corpo in 3D',photo='Foto',pin='Cerca su Pinterest',more='Anche',
  none='Questo dispositivo non ha una voce italiana. Puoi aggiungerla nelle impostazioni, nella sezione sulla sintesi vocale.',fail='Questo browser non può leggere la pagina ad alta voce. Prova Chrome, Safari o Edge.'),
 'de':dict(lvl='Stufe',of='von',go_to='Schnitt und Größentabelle',vid='Video',back='Zurück',next='Weiter',listen='Anhören',pause='Pause',opt='Stimme',voice='Stimme',auto='Seiten von selbst umblättern',go='Zur Seite',std='Standardstimme',lang='Sprache',home='Mein Körper in 3D',photo='Foto',pin='Auf Pinterest suchen',more='Auch',
  none='Dieses Gerät hat keine deutsche Stimme. Du kannst in den Einstellungen unter Sprachausgabe eine hinzufügen.',fail='Dieser Browser kann die Seite nicht vorlesen. Versuch es mit Chrome, Safari oder Edge.')}[L]
HOME=('../' if L=='en' else f'../../{P[L]}',UI['home'])
SAY={'en':[(r' cm\b',' centimetres'),(r'\bp\. (?=\d)','page ')],'it':[(r' cm\b',' centimetri'),(r'\bp\. (?=\d)','pagina ')],'de':[(r' cm\b',' Zentimeter'),(r'\bS\. (?=\d)','Seite ')]}[L]
def say(t):
    t=re.sub(r'<br>',' ',t); t=re.sub(r'<[^>]+>','',t); t=html.unescape(t)
    for a,b in SAY: t=re.sub(a,b,t)
    return re.sub(r'\s+',' ',t.replace('’',"'")).strip()
ds=lambda t:f' data-s="{esc(say(t))}"'
def tr(x): return x[L] if isinstance(x,dict) else x
DECK=''
def key(sid):
    "a slide's key in X.PIN: the books deck's slides go by their id, the others by deck:id"
    return sid if DECK=='books' else f'{DECK}:{sid}'
def pins(k,i=None,name=None):
    "words to search on Pinterest for this garment, book or row, each opening the search in a new tab (books and look decks)"
    p=getattr(X,'PIN',{}).get(k) if DECK in('books','look') else None
    if isinstance(p,tuple): p=p[1]
    if p is not None and i is not None: p=p[i] if i<len(p) else None
    if not p: return ''
    a=''.join(f'<a href="https://www.pinterest.com/search/pins/?q={urllib.parse.quote_plus(w)}" rel="noopener noreferrer" target="_blank" title="{UI['pin']}: {esc(w)}">{esc(w)}</a>' for w in tr(p))
    lab='' if name=='' else f'<span>{name or UI["pin"]}</span>'
    return f'<p class="pin">{lab}{a}</p>'
def pinlist(ks,more=None):
    "the search words for every photo on a slide, in one block beside the photos, then the clothes the text names but no photo shows"
    rows=''.join(pins(k,name=tr(X.PH[k]['what'])) for k in ks)+(pins(more,name=UI['more']) if more else '')
    return f'<div class="pins"><p>{UI["pin"]}</p>{rows}</div>' if rows else ''
def fig(k,img):
    "one photo with what it shows and who took it"
    p=X.PH[k]; w,h=p['size']
    pos=f' style="object-position:{p["pos"]}"' if p.get('pos') else ''
    return (f'<figure><img src="{img}{p["file"]}" width="{w}" height="{h}" alt="{esc(tr(p["alt"]))}" loading="lazy"{pos}>'
            f'<figcaption><b>{tr(p["what"])}</b><span>{UI["photo"]} <a href="{p["src"]}">{esc(p["by"])}</a>, <a href="{p["lic_url"]}">{p["lic"]}</a></span></figcaption></figure>')
def slide(s,img):
    t=tr(s['t']); k=s.get('kind','pics'); sid=s['id']
    lines=t.get('lines',[]); ul='<ul>'+''.join(f'<li{ds(x)}>{x}</li>' for x in lines)+'</ul>' if lines else ''
    tip=f'<div class="tip"{ds(t["tip"])}><p>{t["tip"]}</p></div>' if t.get('tip') else ''
    foot=f'<p class="foot"><b>{t["src"][0]}</b>{t["src"][1]}</p>' if t.get('src') else ''
    h=f'<h2{ds(t["h"])}>{t["h"]}</h2>'
    if k=='cover':
        # the cover shows three photos, or the names each book gives
        pics=''.join(fig(p,img) for p in s['pics']) if s.get('pics') else ''.join(f'<div class="nm"{ds(f"{tr(b)}: {tr(n)}.")}><span>{tr(b)}</span><b>{tr(n)}</b></div>' for b,n in s['names'])
        many=' many' if len(s.get('names',[]))>6 else ''
        return (f'<section id="{sid}" class="cover"><div class="side"><div><h1{ds(t["h"])}>{t["h"]}</h1><p class="lead"{ds(t["lead"])}>{t["lead"]}</p></div>'
                f'<p class="how"{ds(t["how"])}>{t["how"]}</p></div><div class="{"covpics" if s.get("pics") else "covnames"+many}">{pics}</div></section>\n')
    if k=='pics':
        pics=''.join(fig(p,img) for p in s['pics'])
        return f'<section id="{sid}">{h}<div class="step"><div class="ph n{len(s["pics"])}">{pics}</div><div class="txt">{ul}{pinlist(s["pics"],key(sid))}</div></div>{tip}{foot}</section>\n'
    if k=='table':
        cols,rows=t['cols'],t['rows']
        pc=getattr(X,'PIN',{}).get(key(sid)); pc=pc[0] if isinstance(pc,tuple) else 0   # the column that takes the search words
        tb='<table><thead><tr>'+''.join(f'<th>{c}</th>' for c in cols)+'</tr></thead><tbody>'+''.join('<tr'+ds(' '.join(f'{cols[i]}: {c}.' if i else f'{c}.' for i,c in enumerate(r)))+'>'+''.join(f'<td data-l="{esc(cols[i])}">{c}{pins(key(sid),j,None if j==0 else "") if i==pc else ""}</td>' for i,c in enumerate(r))+'</tr>' for j,r in enumerate(rows))+'</tbody></table>'
        lead=f'<p class="lead2"{ds(t["lead"])}>{t["lead"]}</p>' if t.get('lead') else ''
        return f'<section id="{sid}" class="wide">{h}{lead}<div class="tab">{tb}</div>{tip}{foot}</section>\n'
    if k=='bars':
        # the three girths as bars, to see the shape at a glance
        B=s['bars']; mx=max(v for _,v in B)
        bars=''.join(f'<div class="bar"{ds(f"{tr(n)}: {fmt(v)} cm")}><span class="n">{tr(n)}</span><span class="b" style="--w:{v/mx*100:.1f}%"><span>{fmt(v)} cm</span></span></div>' for n,v in B)
        return f'<section id="{sid}" class="wide">{h}<div class="step bars"><div class="sil">{bars}</div><div class="txt">{ul}</div></div>{tip}{foot}</section>\n'
    if k=='video':
        # a garment: the maker's own video, played by its own site, beside why it suits and what to know
        facts=''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in t.get('facts',[]))
        n=s.get('level',0); lv=(f'<p class="level"{ds(f"{UI['lvl']} {n} {UI['of']} 5")}><span class="dots" aria-hidden="true">'+''.join(f'<i class="{"on" if i<n else ""}"></i>' for i in range(5))+f'</span><b>{UI["lvl"]} {n} {UI["of"]} 5</b></p>') if n else ''
        go=''.join(f'<a class="btn" href="{u}" rel="noopener" target="_blank">{tr(lab) if lab else UI["go_to"]}</a>' for u,lab in s.get('links',[]))
        sub=f'<p class="who"{ds(t["who"])}>{t["who"]}</p>' if t.get('who') else ''
        return (f'<section id="{sid}" class="vid">{h}{sub}<div class="step"><div class="media">{embed(s["video"],t["h"])}</div><div class="txt">{lv}{ul}'
                f'<dl class="facts">{facts}</dl><p class="go">{go}</p></div></div>{tip}{foot}</section>\n')
    if k=='fig':
        # a fitting change: my drawing of the paper piece beside the steps
        import fitpics, bookpics
        svg=(bookpics if s['fig'] in bookpics.DRAW else fitpics).draw(s['fig'],L)
        lead=f'<p class="lead2"{ds(t["lead"])}>{t["lead"]}</p>' if t.get('lead') else ''
        ol='<ol>'+''.join(f'<li{ds(x)}>{x}</li>' for x in t.get('steps',[]))+'</ol>' if t.get('steps') else ''
        return f'<section id="{sid}" class="figs">{h}<div class="step"><div class="fig">{svg}{pins(key(sid))}</div><div class="txt">{lead}{ul}{ol}</div></div>{tip}{foot}</section>\n'
    if k=='credits':
        rows=''.join(f'<li>{tr(X.PH[p]["what"])}: <a href="{X.PH[p]["src"]}">{esc(X.PH[p]["title"])}</a>, {esc(X.PH[p]["by"])}, <a href="{X.PH[p]["lic_url"]}">{X.PH[p]["lic"]}</a>{tr(X.CHANGED)}</li>' for p in s['pics'])
        return f'<section id="{sid}" class="wide">{h}<div class="txt">{ul}<ul class="cred">{rows}</ul></div>{tip}{foot}</section>\n'
    return f'<section id="{sid}" class="wide">{h}<div class="txt">{ul}{pins(key(sid))}</div>{tip}{foot}</section>\n'
def embed(v,title):
    "the maker's own video, played by its own site: a YouTube video or Short, or a Pinterest pin"
    k,ref=v
    if k in('yt','short'):
        return (f'<div class="real {k}"><iframe src="https://www.youtube-nocookie.com/embed/{ref}?rel=0" title="{esc(title)}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
                f'allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')
    return f'<div class="real pin"><iframe src="https://assets.pinterest.com/ext/embed.html?id={ref}" title="{esc(title)}" loading="lazy" scrolling="no"></iframe></div>'
fmt=lambda v:(f'{v:g}' if L=='en' else f'{v:g}'.replace('.',','))
FONT='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400;0,600;0,700;1,400&family=Damion&display=swap">'
ICON="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%237c1220'/%3E%3Cpath d='M11 6h10v3h-2v14h2v3H11v-3h2V9h-2z' fill='%23fff4ea'/%3E%3Cpath d='M13 12h6M13 16h6M13 20h6' stroke='%237c1220' stroke-width='1.4'/%3E%3C/svg%3E"
arrow=lambda d:f'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CSS='''.top .lang{margin-left:auto}
.ph{display:grid;grid-template-columns:repeat(var(--k,3),minmax(0,1fr));gap:.7em;align-items:start}.ph.n2{--k:2}.ph.n1{--k:1}.ph.n4{--k:4}
.ph img,.covpics img{display:block;width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;border-radius:12px;background:var(--rose)}
.ph.n2 img{aspect-ratio:3/4}.ph.n1 img{aspect-ratio:4/5;max-height:calc(100dvh - 260px - 6*var(--f));width:auto;margin-inline:auto}
figure{margin:0}figcaption{margin-top:.4em;font-size:max(13px,.62em);line-height:1.25;color:var(--soft)}figcaption b{display:block;color:var(--ink);font-size:max(15px,1.3em);line-height:1.2;margin-bottom:.15em}
figcaption span a{color:inherit}
.covpics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(10px,1.4vw,22px);padding:clamp(18px,3vw,52px);align-content:center}
.covpics figcaption b{font-size:max(14px,.95em)}
.lead2{margin-top:.5em}
section>.txt{margin-top:.7em}
.covnames{display:flex;flex-direction:column;justify-content:center;gap:clamp(10px,1.6vh,18px);padding:clamp(18px,4vw,64px)}
.nm{background:#fffdfb;border-radius:14px;padding:.55em .9em;display:flex;flex-direction:column;gap:.1em;box-shadow:0 2px 0 #0000000d}
.nm span{color:var(--soft);font-size:.8em;font-weight:600}.nm b{color:var(--red);font-size:1.45em;line-height:1.1}
.covnames.many{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-content:center;gap:clamp(8px,1.2vh,14px)}.covnames.many .nm b{font-size:1.15em}
.cred li{color:var(--soft)}.cred a{color:var(--soft)}
.sil{display:flex;flex-direction:column;gap:.9em;justify-content:center;padding:.6em 0}
.bar{display:grid;grid-template-columns:7.5em minmax(0,1fr);align-items:center;gap:.8em}.bar .n{font-weight:700;text-align:right}
.bar .b{display:flex;justify-content:center;width:var(--w);margin-inline:auto;background:var(--red);color:#fff4ea;border-radius:2em;padding:.45em 0;font-weight:700}
.bar:nth-child(2) .b{background:#b3202a}
.bars{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}
.pin{display:flex;flex-wrap:wrap;align-items:center;gap:.25em .3em;margin:.4em 0 0;font-size:max(12px,.72em);line-height:1.2}.pin span{color:var(--soft);margin-right:.15em}
.pin a{color:var(--red);text-decoration:none;border:1px solid #e6c3c6;background:#fffdfb;border-radius:2em;padding:.1em .6em}.pin a:hover{border-color:var(--red)}
.pins{margin-top:.7em;border-top:1px solid #ecd6d2;padding-top:.45em}.pins>p:first-child{margin:0;color:var(--soft);font-size:max(12px,.72em);font-weight:600}.pins .pin span{color:var(--ink);font-weight:600}
.fig .pin{justify-content:center}.fig:has(.pin) svg{max-height:calc(100dvh - 340px - 4em)}td .pin{font-size:max(12px,.8em);margin-top:.25em}
.cred{font-size:.78em;padding-left:1.1em}.cred li{margin-bottom:.3em}
.real{width:100%;border-radius:14px;overflow:hidden;background:#2a1518;box-shadow:0 4px 18px #2a151833}.real iframe{display:block;width:100%;height:100%;border:0}
.real.yt{aspect-ratio:16/9}.real.short{aspect-ratio:9/16;max-height:calc(100dvh - 230px);width:auto;margin-inline:auto}.real.pin{aspect-ratio:345/620;max-height:calc(100dvh - 230px);margin-inline:auto;max-width:345px;background:#fff}
.vid .step{grid-template-columns:minmax(0,1.15fr) minmax(0,1fr)}.who{color:var(--soft);margin-top:.1em}
.level{display:flex;align-items:center;gap:.6em}.level .dots{display:flex;gap:.25em}.level i{width:.8em;height:.8em;border-radius:50%;border:1.5px solid var(--red)}.level i.on{background:var(--red)}
.facts{display:grid;gap:.25em;margin:.2em 0 0;font-size:.86em}.facts div{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:.6em}.facts dt{font-weight:700;color:var(--red)}.facts dd{margin:0}
.go{display:flex;flex-wrap:wrap;gap:.5em}.btn{display:inline-block;border:1px solid var(--red);color:var(--red);border-radius:2em;padding:.35em .9em;font-weight:600;text-decoration:none;font-size:.9em}
.fig svg{display:block;width:100%;height:auto;max-height:calc(100dvh - 340px);background:#fffdfb;border-radius:14px}
.figs .txt ol{padding-left:1.35em}
#names th,#names td{padding:.3em .55em}
@media(min-width:821px){section.cover{grid-template-columns:minmax(18em,42%) minmax(0,1fr)}.cover .side{padding:clamp(24px,5vh,64px) clamp(28px,4vw,64px);gap:1.2em}.cover h1{font-size:clamp(34px,min(2.9em,6.8vh),80px)}.cover .lead{font-size:min(1.4em,3.4vh)}.cover .how{font-size:min(.9em,2.5vh)}}
@media(max-width:820px){.vid .step{grid-template-columns:minmax(0,1fr)}.real.short,.real.pin{max-height:none;width:100%}.facts div{grid-template-columns:minmax(0,1fr);gap:0}}
@media(max-width:820px){.covpics{padding:16px;gap:10px}.ph{gap:10px}.bars{grid-template-columns:minmax(0,1fr)}.bar{grid-template-columns:6.5em minmax(0,1fr)}}'''
def build(deck):
    global DECK; DECK=deck
    D=X.DECKS[deck]; S=D['slides']; img=('' if L=='en' else '../')+('img/' if deck=='look' else '../look/img/')
    # links between the presentations and back to the 3D body, from where this page sits
    up2='' if L=='en' else '../'; LINK={'{look}':f'{up2}../look/{P[L]}','{books}':f'{up2}../books/{P[L]}','{fit}':f'{up2}../fit/{P[L]}','{sew}':f'{up2}../sew/{P[L]}','{home}':f'{up2}../{P[L]}'}
    def links(h):
        for a,b in LINK.items(): h=h.replace(a,b)
        return h
    title=tr(D['title']); desc=tr(D['desc']); here=f'{URL}{deck}/'
    opts=''.join(f'<option value="{s["id"]}">{i+1}. {re.sub("<[^>]+>"," ",tr(s["t"])["h"])}</option>' for i,s in enumerate(S))
    langs=''.join(f'<a href="{(up+P[l]) or "./"}" data-h="{(up+P[l]) or "./"}" hreflang="{l}" lang="{l}" aria-label="{N[l]}"{" aria-current=true" if l==L else ""}><span class="l">{N[l]}</span><span class="s">{l.upper()}</span></a>' for l in P)
    TXT=json.dumps({k:UI[k] for k in('listen','pause','none','fail','std')}|{'title':title},ensure_ascii=False)
    first=X.PH[S[0]['pics'][0]]['file'] if S[0].get('pics') else None
    page=f'''<!DOCTYPE html>
<html lang="{L}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{esc(desc)}"><meta name="theme-color" content="#7c1220">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">{f'<meta property="og:image" content="{URL}look/img/{first}">' if first else ''}<meta property="og:url" content="{here}{P[L]}"><meta property="og:type" content="website">
{"".join(f'<link rel="alternate" hreflang="{l}" href="{here}{P[l]}">' for l in P)}
<link rel="icon" href="{ICON}">{FONT}
<script>document.documentElement.classList.add('js')</script>
<style>
{rd("web.css")}
{CSS}</style>
</head>
<body>
<div class="app">
<header class="top"><a class="home" href="{HOME[0]}" aria-label="{HOME[1]}" title="{HOME[1]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 11.5 12 4l8.5 7.5M6 10v9.5h4.2v-5.4h3.6v5.4H18V10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></a><select id="go" aria-label="{UI["go"]}">{opts}</select><nav class="lang" aria-label="{UI["lang"]}">{langs}</nav></header>
<main>
{links("".join(slide(s,img) for s in S))}</main>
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
    d=os.path.join(OUT,'body',deck,P[L]); os.makedirs(d,exist_ok=True); f=os.path.join(d,'index.html'); open(f,'w',encoding='utf-8').write(page); private.lock([f]); print(deck,L,len(page)//1024,'KB, locked')
for deck in X.DECKS: build(deck)
