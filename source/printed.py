"""Builds the A4 print page for one language: GUIDE_LANG=en|it|de python3 printed.py <output.html>"""
import os,sys
import model as m, pics
C=m.C
if m.GUIDE=='dress': import dress_pics as boards
else: import boards
from model import U,PARTS,PN,PD,LANG,URL
H=os.path.dirname(os.path.abspath(__file__)); rd=lambda f:open(f'{H}/{f}',encoding='utf-8').read()
S=m.slides()
def row(k,t): return f'<div class="row"><p class="k">{k}</p><p class="t">{t}</p></div>'
def body(s):
    L=s['lines']
    if any(isinstance(l,tuple) for l in L): return ''.join(row(*l) if isinstance(l,tuple) else f'<p>{l}</p>' for l in L)
    g='ul' if s.get('ul') else 'ol'; return f'<{g}>'+''.join(f'<li>{l}</li>' for l in L)+f'</{g}>'
def svg(s,cls): return pics.D[s['pic']].out().replace('<svg ',f'<svg class="{cls}" preserveAspectRatio="xMidYMid slice" ',1)
def foot(s): return f'<div class="foot"><p class="part">{s["partn"] or (C.FOOT[LANG] if m.GUIDE=="dress" else "Elna Supermatic")}</p><p>{(U["src"]+s["src"]) if s["src"] else ""}</p><p class="pg">{s["n"]}</p></div>'
def tip(s): return f'<div class="tip"><p>{s["tip"]}</p></div>' if s['tip'] else ''
def rng(p): n=[s for s in S if s['part']==p]; return n[0],n[-1]
def slide(s):
    k=s['kind']; h=f'<h2>{s["title"]}</h2>'
    if k=='cover': b=f'<div class="side"><div><h1>{s["title"]}</h1><p class="lead">{s["lines"][0]}</p></div><p class="how">{U["covp"]}</p></div>{svg(s,"cov")}'
    elif k=='contents':
        P=''.join(f'<div><h3>{PN[p]}</h3><p>{PD[p]} <a href="#{rng(p)[0]["id"]}">{U["pages"].format(a=rng(p)[0]["n"],b=rng(p)[1]["n"])}</a></p></div>' for p in PARTS)
        Q=''.join(f'<div><h3>{a}</h3><p>{t.format(u=URL)}</p></div>' for a,t in (U['online'],U['paper'],U['red'],U['note']))
        b=f'{h}{svg(s,"mini")}<div class="con"><div class="col parts">{P}</div><div class="col">{Q}</div></div>{foot(s)}'
    elif k=='table':
        t='<table><tr>'+''.join(f'<th style="width:{x}%">{c}</th>' for c,x in zip(s['cols'],s['w']))+'</tr>'+''.join('<tr>'+''.join(f'<td>{"<b>"+c+"</b>" if j==0 else c}</td>' for j,c in enumerate(r))+'</tr>' for r in s['rows'])+'</table>'
        b=f'{h}{svg(s,"mini")}<div class="tab{" small" if s.get("small") else ""}">{t}</div>{tip(s)}{foot(s)}'
    elif k=='board':
        L=s['lines']; n0=s['start']; b=f'{h}<div class="steps n{len(L)}">'+''.join(f'<div>{p.svg(n0+i)}<p>{t}</p></div>' for i,(p,t) in enumerate(zip(boards.B[s['id']],L)))+f'</div>{tip(s)}{foot(s)}'
    elif k=='photos': b=f'{h}<div class="realp">'+''.join(f'<div><p>{l}</p><p class="u">{u.split("//")[1]}</p></div>' for (_,e,u),l in zip(s['items'],s['lines']))+f'</div>{tip(s)}{foot(s)}'
    elif k=='parts': b=f'{h}<div class="step">{svg(s,"pic")}<div class="names">{"".join(row(a,t.replace(" <i>","<br><i>")) for a,t in s["lines"])}</div></div>{foot(s)}'
    else: b=f'{h}<div class="step">{svg(s,"pic")}<div class="txt">{body(s)}</div></div>{tip(s)}{foot(s)}'
    return f'<section id="{s["id"]}"{" class=cover" if k=="cover" else ""}>{b}</section>\n'
FONT='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400;0,600;0,700;1,400&family=Damion&display=swap">'
T={'en':'Elna Supermatic guide','it':'Guida alla Elna Supermatic','de':'Anleitung Elna Supermatic'}[LANG]
if m.GUIDE=='dress': T=C.TITLE[LANG]
open(sys.argv[1],'w',encoding='utf-8').write(f'<!DOCTYPE html><html lang="{LANG}"><meta charset="utf-8"><title>{T}</title>{FONT}<style>{rd("page.css")}{rd("slide.css")}{pics.CSS}{getattr(C,"CSS","")} .cover svg.cov{{position:absolute;left:600px;top:0;width:927px;height:1080px}}svg.pic,svg.mini{{overflow:hidden}}{'.tip a,.foot a,td a{color:#7c1220}.cover h1{font-size:72px}' if m.GUIDE=='dress' else ''}</style><body>{pics.HID}{"".join(map(slide,S))}')
