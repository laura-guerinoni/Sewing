"""Writes the 1:1 paper pattern as an A4 page file, ready to save as PDF:
GUIDE_LANG=en|it|de python3 pattern.py <size 34-46> <output.html>
Your own measurements: python3 pattern.py 90,74,99 <output.html>   (bust, waist, hip in cm)"""
import os,sys,math
from draft import *
import pack
LANG=os.environ.get('GUIDE_LANG','en'); LN={'en':0,'it':1,'de':2}[LANG]
def t(s): return s.split('~')[LN]
NAME={'cf':'Centre front~Davanti, centro~Vorderteil, Mitte','sf':'Side front~Davanti, fianco~Vorderteil, Seite','sb':'Side back~Dietro, fianco~Rückenteil, Seite','cb':'Centre back~Dietro, centro~Rückenteil, Mitte','go':'Triangle~Triangolo~Dreieck','st':'Strap~Spallina~Träger',
 'fcf':'Facing, centre front~Paramontura, davanti centro~Beleg, Vorderteil Mitte','fsf':'Facing, side front~Paramontura, davanti fianco~Beleg, Vorderteil Seite','fsb':'Facing, side back~Paramontura, dietro fianco~Beleg, Rückenteil Seite','fcb':'Facing, centre back~Paramontura, dietro centro~Beleg, Rückenteil Mitte'}
CUT={'cf':'Cut 1 on the fold~Taglia 1 sulla piega~1-mal im Bruch','sf':'Cut 2~Taglia 2~2-mal','sb':'Cut 2~Taglia 2~2-mal','cb':'Cut 2~Taglia 2~2-mal','go':'Cut 6~Taglia 6~6-mal','st':'Cut 2~Taglia 2~2-mal',
 'fcf':'1 on the fold|+ 1 interfacing~1 sulla piega|+ 1 di teletta~1-mal im Bruch|+ 1-mal Vlies','fsf':'Cut 2|+ 2 interfacing~Taglia 2|+ 2 di teletta~2-mal|+ 2-mal Vlies'}
CUT['fsb']=CUT['fcb']=CUT['fsf']
W,Hh=18.6,27.3; MG=1.2  # one sheet shows 18.6 x 27.3 cm inside a 1.2 cm margin
INK='#111'; RED='#b01722'
def D(p,close=False): return 'M'+'L'.join(f'{a*10:.2f} {b*10:.2f}' for a,b in p)+('Z' if close else '')
def thin(p,k=1,d=2):
    "a closed line for the small maps, without points that fall on each other"
    o=[]
    for a in p:
        if not o or math.dist(a,o[-1])>=d: o.append(a)
    return 'M'+'L'.join(f'{a*k:.2f} {b*k:.2f}' for a,b in o)+'Z'
def esc(s): return s.replace('&','&amp;')
def text(x,y,s,size,w=400,an='middle',fill=INK,rot=None): return f'<text x="{x*10:.2f}" y="{y*10:.2f}" font-size="{size}" font-weight="{w}" text-anchor="{an}" fill="{fill}"'+(f' transform="rotate({rot} {x*10:.2f} {y*10:.2f})"' if rot is not None else '')+f'>{esc(s)}</text>'
def label(P,k):
    "middle of the piece, where the name goes"
    p=P[k]
    if k in('cf','sf','sb','cb'): y=-25; a=p['L'].hem()[0]*.27+p['L'].f(GOD)*.73 if p['L'] else 0; b=p['R'].hem()[0]*.27+p['R'].f(GOD)*.73; return ((a+b)/2,y)
    if k=='go': return (0,-20)
    if k=='st': return (2,-26)
    x0,y0,x1,y1=pack.bbox(p['stitch']); return ((x0+x1)/2,(y0+y1)/2)
def spot(P,k,T):
    "a place for the name that no sheet border cuts through"
    cx,cy=label(P,k)
    if k[0]=='f' or k=='st': return cx,cy
    best=None
    for j in range(-9,20):
        for i in range(-5,6):
            x,y=cx+i*.5,cy+j*.5; X,Y=T((x,y)); p=P[k]; hw=2.9
            if k=='go' and not -24<=y<=-17 or k!='go' and not -33<=y<=-19: continue
            if k!='go' and (x+hw>p['R'].f(max(y,GOD)) or (x-hw<p['L'].f(max(y,GOD)) if p['L'] else x-hw<1)): continue
            c=abs(i)*.3+abs(j)*.1+(5 if int((Y-2.6)/Hh)!=int((Y+2.6)/Hh) else 0)+(4 if int((X-hw)/W)!=int((X+hw)/W) else 0)
            if best is None or c<best[0]: best=(c,x,y)
    return best[1:] if best else (cx,cy)
def marks(P,k,T,big=1,words=True):
    p=P[k]; o=''; s=big
    def notch(E,y,sg):
        a=E.pt(y); tx,ty=E.tan(y); n=(sg*ty,-sg*tx); q=lambda u,v:T((a[0]+n[0]*u+tx*v,a[1]+n[1]*u+ty*v)); return f'<path d="{D([q(SA,-.35),q(SA-.75,0),q(SA,.35)],True)}" fill="{INK}"/>'
    if k in('cf','sf','sb','cb'):
        for E,sg in((p['L'],-1),(p['R'],1)):
            if not E: continue
            o+=notch(E,0,sg)
            pr=(k in('cf',) and sg>0) or (k=='sf' and sg<0); bk=(k=='sb' and sg<0) or (k=='cb')
            if pr: o+=notch(E,reach(E.f,0,E.bust,True),sg)
            if bk: o+=notch(E,reach(E.f,0,9.5,True),sg)+notch(E,reach(E.f,0,10.5,True),sg)
            x,y=T(E.pt(E.g)); o+=f'<circle cx="{x*10:.2f}" cy="{y*10:.2f}" r="{2.2*s}" fill="{RED}"/>'
        if k=='cb': x,y=T((0,p['zip'])); o+=f'<circle cx="{x*10:.2f}" cy="{y*10:.2f}" r="{2.2*s}" fill="{INK}"/>'
    if k=='go': x,y=T((0,0)); o+=f'<circle cx="{x*10:.2f}" cy="{y*10:.2f}" r="{2.2*s}" fill="{RED}"/>'
    return o
def piece(P,k,T,size):
    p=P[k]; rot=T((1,0))[0]<T((0,0))[0]; o=f'<path d="{D([T(a) for a in p["cut"]],True)}" fill="none" stroke="{INK}" stroke-width=".55" stroke-linejoin="round"/>'
    if p['stitch']: 
        for pts,w in p['edges']:
            if w: o+=f'<path d="{D([T(a) for a in pts])}" fill="none" stroke="{INK}" stroke-width=".3" stroke-dasharray="3 1.8"/>'
    o+=marks(P,k,T); cx,cy=spot(P,k,T); X,Y=T((cx,cy)); sg=-1 if rot else 1
    def at(dx,dy): return (X+dx,Y+dy)     # upright on the sheet, whichever way the piece lies
    if k=='st':
        o+=text(X,Y,f'{p["no"]}  {t(NAME[k])}   {t(CUT[k])}',5,700,rot=-90,fill=INK)
        a,b=T((.7,-6)),T((.7,-46)); return o+arrow(a,b)
    small=k[0]=='f'; f1,f2=(4.6,4) if small else (6.4,5)
    y=Y-(1.1 if small else 1.3); w=(p['R'].f(cy)-(p['L'].f(cy) if p['L'] else 0)) if k in('cf','sf','sb','cb') else 9; nm=t(NAME[k])
    lines=[(str(p['no']),f1*1.9,700)]+[(x,f1,700) for x in split(nm,24 if small else (15 if w<13 else 22))]+[(x,f2,400) for x in t(CUT[k]).split('|')]+([(size,f2,400)] if not small else [])
    for s_,fs,wt in lines: o+=text(X,y,s_,fs,wt); y+=fs*.13
    if not small:   # the arrow that runs along the edge of the fabric
        if k=='go': a,b=T((-3.2 if not rot else 3.2,-13)),T((-3.2 if not rot else 3.2,-25)); a,b=T((0,-4.5)),T((0,-15.5))
        else: a,b=T((cx if k!='cb' else cx,10)),T((cx,-15.5)); a,b=T((p['R'].f(0)*.5+(p['L'].f(0) if p['L'] else 0)*.5,8)),T((p['R'].f(0)*.5+(p['L'].f(0) if p['L'] else 0)*.5,-15.5))
        o+=arrow(a,b)
        if k!='go':
            x0=(p['L'].f(-9) if p['L'] else 0)-(SA if not p['fold'] else 0); x1=p['R'].f(-9)+SA
            for d in(-.15,.15): o+=f'<path d="{D([T((x0,-9+d)),T((x1,-9+d))])}" stroke="{INK}" stroke-width=".25"/>'
            u,v=T((x0+(x1-x0)*.5,-9)); o+=text(u,v-.45,t('longer or shorter: cut here~allunga o accorcia: taglia qui~länger oder kürzer: hier schneiden'),3.4)
            e=p['R']; u,v=T((e.f(0)-.4,0)); o+=text(u,v+.1,t('waist~vita~Taille'),4.2,400,'end' if not rot else 'start')
            u,v=T((e.f(e.g)-.5,e.g)); o+=text(u,v+.1,t('triangle starts~inizio triangolo~Dreieck beginnt'),3.6,400,'end' if not rot else 'start')
        if k=='cb': u,v=T((.5,p['zip'])); o+=text(u,v-.35,t('zip ends~fine cerniera~Ende Reißverschluss'),3.6,400,'start' if not rot else 'end')
    if p['fold']:
        l=[T(a) for a in p['left']]; o+=f'<path d="{D([l[0],l[-1]])}" stroke="{INK}" stroke-width="1.6"/>'
        a=p['left'][0][1]; b=p['left'][-1][1]
        for yy in ([(a+b)/2] if small else [12,-28]): u,v=T((.55,yy)); o+=text(u+(.12 if not rot else -.12),v,t('on the fold~sulla piega~im Bruch'),3.4,700,rot=-90 if not rot else 90)
    return o
def split(s,n):
    o=['']
    for w in s.split(): 
        if o[-1] and len(o[-1])+len(w)+1>n: o.append(w)
        else: o[-1]=(o[-1]+' '+w).strip()
    return o
def arrow(a,b):
    if a[1]>b[1]: a,b=b,a
    x,y0,y1=a[0]*10,a[1]*10,b[1]*10; return f'<path d="M{x:.2f} {y0:.2f}V{y1:.2f}M{x-2:.2f} {y0+4:.2f}L{x:.2f} {y0:.2f}L{x+2:.2f} {y0+4:.2f}M{x-2:.2f} {y1-4:.2f}L{x:.2f} {y1:.2f}L{x+2:.2f} {y1-4:.2f}" fill="none" stroke="{INK}" stroke-width=".45"/>'
def sheet(c,r): return 'ABC'[r]+str(c+1)
def cutting(P,plan,L,width=140):
    "the cutting plan as a small drawing in cm, y down"
    o=f'<rect x="0" y="0" width="{width/2}" height="{L:.1f}" fill="#f1ece8" stroke="{INK}" stroke-width=".4"/><path d="M0 0V{L:.1f}" stroke="{RED}" stroke-width="1.6"/>'
    for k,rot,T,x,y,w,h in plan:
        b=k.rstrip('0123456789'); c=[T(a) for a in P[b]['cut']]; o+=f'<path d="{thin(c,1,.8)}" fill="#fff" stroke="{INK}" stroke-width=".35"/>'
        X,Y=T(label(P,b)); o+=f'<text x="{X:.1f}" y="{Y+1.6:.1f}" font-size="{4.6 if b!="st" else 3.6}" font-weight="700" text-anchor="middle">{P[b]["no"]}</text>'
    return o
def metres(L): return math.ceil((L*1.06+4)/10)/10
def num(v): return f'{v:g}'.replace('.',',' if LANG!='en' else '.')
def build(size=None,body=None):
    P=draft(size,body); plan,used,_=pack.paper(P,3,W,Hh); fab,FL=pack.fabric(P); B=body or SIZES[size]
    nm=t(f'EU size {size}~Taglia EU {size}~EU-Größe {size}') if size else t('Your size~La tua taglia~Deine Größe'); tl=t('Summer dress~Vestito estivo~Sommerkleid')
    art=''.join(piece(P,k,T,nm) for k,rot,T,*_ in plan); cols=max(c for c,_ in used)+1; U=set(used); pg=[]
    # first page: test square, sheet map and cutting plan
    o=text(1.5,2.6,tl,11,700,'start',RED)+text(1.5,3.5,f'{nm}: '+t(f'bust {num(B[0])}, waist {num(B[1])}, hip {num(B[2])} cm~petto {num(B[0])}, vita {num(B[1])}, fianchi {num(B[2])} cm~Brust {num(B[0])}, Taille {num(B[1])}, Hüfte {num(B[2])} cm'),5,400,'start')
    o+=f'<rect x="15" y="48" width="50" height="50" fill="none" stroke="{INK}" stroke-width=".5"/>'+text(4,7.2,'5 × 5 cm',6,700)
    y=5.4
    for ln in t('Print this page first.|Choose 100% or “actual size”.|Measure the square: each side must|be exactly 5 cm. Then print the rest.~Stampa prima questa pagina.|Scegli 100% o «dimensioni effettive».|Misura il quadrato: ogni lato deve essere|di 5 cm esatti. Poi stampa il resto.~Druck zuerst diese Seite.|Wähl 100 % oder „Tatsächliche Größe“.|Miss das Quadrat: Jede Seite muss genau|5 cm lang sein. Dann druck den Rest.').split('|'): o+=text(7.3,y,ln,4.6,400,'start'); y+=.72
    o+=text(1.5,11.4,t(f'How the {len(used)} sheets fit together~Come unire i {len(used)} fogli~So passen die {len(used)} Blätter zusammen'),5.6,700,'start')
    k=.095; g=''
    for r in range(3):
        for c in range(cols): g+=f'<rect x="{c*W*10*k:.2f}" y="{r*Hh*10*k:.2f}" width="{W*10*k:.2f}" height="{Hh*10*k:.2f}" fill="{"#fff" if (c,r) in U else "#e3dcd7"}" stroke="#777" stroke-width=".25"/>'+(f'<text x="{(c*W*10+9)*k:.2f}" y="{(r*Hh*10+34)*k:.2f}" font-size="3.6" font-weight="700" fill="{RED}">{sheet(c,r)}</text>' if (c,r) in U else '')
    for kk,rot,T,*_ in plan: g+=f'<path d="{thin([T(q) for q in P[kk]["cut"]],10*k,.8)}" fill="none" stroke="{INK}" stroke-width=".35"/>'; X,Y=T(label(P,kk)); g+=f'<text x="{X*10*k:.2f}" y="{Y*10*k+1.5:.2f}" font-size="4" font-weight="700" text-anchor="middle">{P[kk]["no"]}</text>'
    o+=f'<g transform="translate(15 118)">{g}</g>'
    o+=text(1.5,20.2,t(f'Cutting plan: {num(metres(FL))} m of fabric, 140 cm wide~Piano di taglio: {num(metres(FL))} m di stoffa alta 140 cm~Zuschneideplan: {num(metres(FL))} m Stoff, 140 cm breit'),5.6,700,'start')
    # the plan lies on its side: the fold runs along the bottom
    fs=min(.98,112/FL); o+=f'<g transform="translate(15 {206+70*fs:.1f}) rotate(-90) scale({fs:.3f})">{cutting(P,fab,FL)}</g>'
    x=13.6
    for i,ln in enumerate(t('Fold the fabric in half lengthwise.|The red line is the fold.|Pieces 1 and 7 touch it.|Lay piece 5 down three times:|two layers make six triangles.~Piega la stoffa a metà per il lungo.|La linea rossa è la piega.|I pezzi 1 e 7 la toccano.|Usa il pezzo 5 tre volte:|due strati fanno sei triangoli.~Falte den Stoff längs zur Hälfte.|Die rote Linie ist der Stoffbruch.|Teil 1 und 7 liegen daran.|Leg Teil 5 dreimal auf:|Zwei Lagen ergeben sechs Dreiecke.').split('|')): o+=text(x,21.2+i*.62,ln,4,400,'start')
    leg=[(f'<path d="M0 0H12" stroke="{INK}" stroke-width=".7"/>','cut~taglia~schneiden'),(f'<path d="M0 0H12" stroke="{INK}" stroke-width=".4" stroke-dasharray="3 1.8"/>','sew~cuci~nähen'),(f'<path d="M4-3L7 2.4L10-3Z" fill="{INK}"/>','match these~fai combaciare~treffen sich'),(f'<circle cx="7" cy="0" r="2.2" fill="{RED}"/>','triangle starts~inizio triangolo~Dreieck beginnt'),(f'<path d="M0 0H12M3-1.8L0 0L3 1.8M9-1.8L12 0L9 1.8" fill="none" stroke="{INK}" stroke-width=".5"/>','along the fabric~lungo la stoffa~längs im Stoff')]
    for i,(g,w) in enumerate(leg): o+=f'<g transform="translate(136 {248+i*7})">{g}</g>'+text(15.2,24.95+i*.7,t(w),4,400,'start')
    pg.append(o)
    for c,r in used:
        o=f'<clipPath id="c{c}{r}"><rect x="{MG*10}" y="{MG*10}" width="{W*10}" height="{Hh*10}"/></clipPath><g clip-path="url(#c{c}{r})"><g transform="translate({(MG-c*W)*10:.2f} {(MG-r*Hh)*10:.2f})">{{ART}}</g>'
        for dc,dr,x,y,lb in((1,0,MG+W,MG+Hh/2,f'{sheet(c,r)}–{sheet(c+1,r)}'),(-1,0,MG,MG+Hh/2,f'{sheet(c-1,r)}–{sheet(c,r)}' if c else ''),(0,1,MG+W/2,MG+Hh,f'{sheet(c,r)}–{sheet(c,r+1)}' if r<2 else ''),(0,-1,MG+W/2,MG,f'{sheet(c,r-1)}–{sheet(c,r)}' if r else '')):
            if (c+dc,r+dr) in U: o+=f'<path d="M{x*10-4:.1f} {y*10:.1f}L{x*10:.1f} {y*10-4:.1f}L{x*10+4:.1f} {y*10:.1f}L{x*10:.1f} {y*10+4:.1f}Z" fill="{RED}"/>'
        o+=f'</g><rect x="{MG*10}" y="{MG*10}" width="{W*10}" height="{Hh*10}" fill="none" stroke="#666" stroke-width=".25"/>'
        o+=text(MG+.25,MG+1.05,sheet(c,r),9,700,'start',RED)+text(MG,28.98,f'{tl}, {nm}',3.4,400,'start','#444')
        cu=t('cut off this edge~taglia via questo bordo~diesen Rand abschneiden')
        if (c+1,r) in U: o+=text(MG+W+.35,MG+Hh*.3,cu,3.4,400,'middle','#444',90)
        if (c,r+1) in U: o+=text(MG+W*.75,MG+Hh+.5,cu,3.4,400,'middle','#444')
        pg.append(o)
    body_=''.join(f'<svg viewBox="0 0 210 297">{o.replace("{ART}","<use href=%s#art%s/>"%(chr(34),chr(34)))}</svg>' for o in pg)
    return f'''<!DOCTYPE html><html lang="{LANG}"><meta charset="utf-8"><title>{tl}, {nm}</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;700&display=swap"><style>@page{{size:210mm 297mm;margin:0}}*{{margin:0}}body{{font-family:Figtree,Arial,sans-serif}}svg{{display:block;width:210mm;height:297mm;break-after:page;font-family:Figtree,Arial,sans-serif}}svg:last-of-type{{break-after:auto}}path,rect{{stroke-linejoin:round}}.d{{position:absolute;width:0;height:0}}</style><svg class="d" style="width:0;height:0;position:absolute"><defs><g id="art">{art}</g></defs></svg>{body_}</html>''',len(used),FL
if __name__=='__main__':
    a=sys.argv[1]; h,n,FL=build(None,tuple(float(x) for x in a.split(','))) if ',' in a else build(int(a)); open(sys.argv[2],'w',encoding='utf-8').write(h); print(a,LANG,n,'sheets',f'{FL:.0f} cm of fabric')
