import math,os,re as _re
from labels import TR
LANG=os.environ.get('GUIDE_LANG','en')
MISS=set()
def T(t):
    if LANG=='en' or t in ('12–13 cm','2 mm','3 mm','130/705 H'): return t
    if t not in TR[LANG]: MISS.add(t)
    return TR[LANG].get(t,t)
INK='#2a1518';RED='#c4161f';BLUE='#1f5fa8';SEAM='#8f7247';DK='#1f2124'
# ---- the light, flat look: white ground, pale flat fills, one thin dark-grey outline, thin dark-red arrows, plain grey labels
OUTC='#4b4b53'; ARC='#a3262a'; TXC='#2b2b31'; GRY='#76767e'; LEAD='#a2a2aa'; NUMR='#9b2c2c'
OL=f'stroke="{OUTC}" stroke-width="1.1" vector-effect="non-scaling-stroke"'
G={'gc':'#f6efe2','gd':'#efe6d6','gf':'#f2eadb','gk':'#f4ede0','gs':'#eef0f2','gv':'#e5e8eb','gt':'#dadee2','gp':'#f0d8d2','gq':'#ebcfc9','gb':'#a1a6ac','gw':'#efe6da'}
FILL={**{f'url(#{k})':v for k,v in G.items()},
 '#fbf0d8':'#f6efe2','#fffaf4':'#fff','#f3e1be':'#f6ecda','#cfb07c':'#ebdec6','#c9a872':'#ebdec6','#b8965f':'#e7d8be','#e9d9b8':'#f3e9d6','#efe3d6':'#f6f0ea',
 '#8d544d':'#e5c5be','#5b302b':'#dcb6ae','#c98f86':'#eed3cd','#a56a62':'#e5c5be','#e4c9c0':'#f8f0ed',
 '#f4f6f7':'#f6f7f8','#f3f5f6':'#f6f7f8','#fbfcfc':'#f9fafa','#eef0f1':'#f2f3f5','#e3e6e8':'#edeff1','#d9dcdf':'#e8eaed','#dfe2e5':'#e8eaed','#cfd3d6':'#e3e6e9','#c9cdd1':'#e0e3e6','#c3c7cb':'#dde0e4',
 '#b9bec3':'#d8dbdf','#a9aeb3':'#d2d6da','#8d9298':'#c8ccd1','#8b9096':'#c8ccd1','#7d8288':'#bfc3c8','#777c82':'#bfc3c8','#6b7076':'#b6bac0','#5c6166':'#adb2b8','#55595e':'#adb2b8','#4c5156':'#a7acb2',
 '#4a4d51':'#a3a8ae','#3f4246':'#a3a8ae','#3a3d41':'#a3a8ae','#33363a':'#a3a8ae','#2b2d30':'#90959c','#26282b':'#90959c','#1d1f21':'#878c93','#1f2124':'#878c93','#141517':'#878c93','#0d0e0f':'#878c93',
 '#c4212c':'#e58186','#8f1620':'#e58186','#5b2b22':'#cfb6a5','#5a4a30':'#b5ab9b','#3a2d1b':'#b5ab9b','#3a2d24':'#e0d5c8','#2e241d':'#e0d5c8','#6d4a30':'#cfb29c','#8d4f2a':'#dbb898','#94643b':'#dfcdb3','#b98657':'#efe6da',
 '#3a2621':'#a3a8ae','#1d1310':'#878c93','#123f73':BLUE}
LINE={DK:'#9ea3a9',SEAM:OUTC,'#a56a62':OUTC,'#8d544d':OUTC,'#cfb07c':'#cdb995','#1d1f21':OUTC,'#2b2d30':OUTC,'#33363a':OUTC,'#4c5156':OUTC,'#55595e':OUTC,'#5c6166':OUTC,'#6b7076':OUTC,
 '#777c82':'#8f949a','#7d8288':'#8f949a','#8d9298':'#a9aeb4','#a9aeb3':'#c3c7cb','#c3c7cb':'#dde0e4','#cfd3d6':'#e3e6e9','#d9dcdf':'#eceef0','#e3e6e8':'#f0f1f3','#f4f6f7':'#f6f7f8',
 '#8f1620':'#e58186','#123f73':BLUE,'#5b2b22':'#cfb6a5','#3a2d1b':'#8c7b69','#4a3524':'#a58a72','#6d4f33':OUTC,'#94643b':OUTC,'#b9b2ad':'#cfc9c4','#cfc8c2':'#dcd7d2'}
THIN={SEAM,'#a56a62','#8d544d'}
OUTS={'#6b7076','#5c6166','#4c5156','#8f7247','#8d544d','#0d0e0f','#1d1f21','#2b2d30','#1d1310','#c9a872','#b79a3a','#9c6516','#5b1a20','#5b4a3a','#3c4d5c','#6d4f33','#b98a70','#8f5f45','#4d6b80','#8b847f','#a56a62','#9c7a45','#2a1518','#7c1220','#1f4f8f','#7a5b00','#5c6166','#b9b2ad','#8d544d'}
_SW=_re.compile(r'stroke="(#[0-9a-fA-F]{3,6})"(\s+stroke-width="[^"]*")?')
def _sh(fill,e):
    "the flat colour for a filled shape, and its outline: old shaded colours become pale, their outlines one thin grey line"
    old=fill; fill=FILL.get(fill,fill)
    if fill=='none': return fill,_SW.sub(lambda m:f'stroke="{LINE.get(m[1],m[1])}"'+(m[2] or ''),e)
    if 'stroke=' in e: e=_SW.sub(lambda m:OL if m[1] in OUTS else m[0],e)
    elif old in FILL: e=OL+' '+e
    return fill,e
def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def pol(cx,cy,r,a,ry=None):
    ry=r if ry is None else ry; a=math.radians(a); return cx+r*math.cos(a),cy-ry*math.sin(a)
def ps(p): return f'{f(p[0])} {f(p[1])}'
def el(cx,cy,rx,ry,fill,x=''): fill,x=_sh(fill,x); return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" {x}/>'
def ci(cx,cy,r,fill,x=''): fill,x=_sh(fill,x); return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" {x}/>'
def re(x,y,w,h,fill,rx=0,e=''): fill,e=_sh(fill,e); return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" {e}/>'
def pa(d,fill='none',e=''): fill,e=_sh(fill,e); return f'<path d="{d}" fill="{fill}" {e}/>'
def li(d,c,w,e=''):
    if c in THIN: return f'<path d="{d}" fill="none" stroke="{OUTC}" stroke-width="1.1" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round" {e}/>'
    c=LINE.get(c,c); return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round" {e}/>'
def bar(d,c,w):
    "a rod or lever: a pale stroke with a thin dark edge"
    return f'<path d="{d}" fill="none" stroke="{OUTC}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"/>'+f'<path d="{d}" fill="none" stroke="{FILL.get(c,c)}" stroke-width="{f(max(w-2.4,w*.55))}" stroke-linecap="round" stroke-linejoin="round"/>'
def tr(g,dx=0,dy=0,rot='',op=1): return f'<g transform="translate({f(dx)} {f(dy)}){rot}"'+(f' opacity="{op}"' if op!=1 else '')+f'>{g}</g>'
def screw(x,y,r,a=30,fill='url(#gs)'):
    c=pol(x,y,r*.8,a); d=pol(x,y,r*.8,a+180); return ci(x,y,r,fill,f'stroke="#4c5156" stroke-width="{f(r*.12)}"')+li(f'M{ps(c)}L{ps(d)}','#2b2d30',r*.16)
def twidth(L,fs,pad): return max(sum(.33 if q in "iljtf.,'|I 1" else .82 if q in 'mwMW' else .58 for q in l) for l in L)*fs+pad
NOTE=('my pattern','mio modello','mein Schnitt')
def textblock(u,x,y,L,tx=None,ty=None,fs=3.8,step=4.6,grey=False,pad=3):
    "plain text: dark lines (a note such as 'my pattern: 1.5' in grey), a thin white edge so it stays readable on a drawing, and a thin grey dashed leader line"
    F=fs*u; w=twidth(L,F,pad*u); h=(len(L)*step+1.6)*u; o=''
    if tx is not None:
        dx,dy=tx-x,ty-y; t=min(w/2/abs(dx) if dx else 9,(h/2+.2*u)/abs(dy) if dy else 9)
        if t<1: o+=f'<path d="M{f(x+dx*t)} {f(y+dy*t)}L{f(tx)} {f(ty)}" fill="none" stroke="{LEAD}" stroke-width="{f(u*.32)}" stroke-dasharray="{f(u*1.3)} {f(u*.9)}" stroke-linecap="round"/>'
    for i,l in enumerate(L):
        c=GRY if grey or l.startswith(NOTE) else TXC
        o+=f'<text x="{f(x)}" y="{f(y-h/2+(i*step+step*.94)*u)}" text-anchor="middle" font-size="{f(F)}" class="t" fill="{c}" stroke="#fff" stroke-width="{f(u*.85)}" stroke-linejoin="round" paint-order="stroke">{l}</text>'
    return o,w,h

class Pic:
    def __init__(s,x,y,w,label,h=None): s.x,s.y,s.w,s.u,s.o,s.label,s.h=x,y,w,w/100,[],T(label),h
    def __call__(s,*g): s.o+=g; return s
    def use(s,i): return s(f'<use href="#{i}"/>')
    def th(s,d,new=True,c='#d6202c'): return s(li(d,c,s.u*(.8 if new else .62)))
    def bt(s,d): return s.th(d,True,BLUE)
    def arr(s,d): return s(li(d,ARC,s.u*.62,'marker-end="url(#ar)"'))
    def drop(s,x,y,k=1):
        k*=s.u; return s(f'<path transform="translate({f(x)} {f(y)}) scale({k*10:.3f})" d="M0-.38Q.3 0 .2.2 0 .42-.2.2-.3 0 0-.38Z" fill="#e0474f" stroke="{OUTC}" stroke-width="1" vector-effect="non-scaling-stroke"/>')
    def ring(s,x,y,r): return s(ci(x,y,r,'none',f'stroke="{ARC}" stroke-width="{f(s.u*.42)}"'))
    def lab(s,x,y,t,tx=None,ty=None,c=None):
        t=T(t); L=t.split('|'); w=twidth(L,3.9*s.u,3*s.u); m=1.6*s.u; x=min(max(x,s.x+w/2+m),s.x+s.w-w/2-m) if LANG!='en' else x
        return s(textblock(s.u,x,y,L,tx,ty,3.9,4.7)[0])
    def num(s,x,y,t,tx=None,ty=None):
        r=3.5*s.u;o=''
        if tx is not None:
            dx,dy=tx-x,ty-y; d=math.hypot(dx,dy) or 1
            if d>r: o+=f'<path d="M{f(x+dx/d*r)} {f(y+dy/d*r)}L{f(tx)} {f(ty)}" fill="none" stroke="{LEAD}" stroke-width="{f(s.u*.32)}" stroke-dasharray="{f(s.u*1.3)} {f(s.u*.9)}" stroke-linecap="round"/>'
        return s(o+ci(x,y,r,'#fff',f'stroke="{OUTC}" stroke-width="{f(s.u*.3)}"')+f'<text x="{f(x)}" y="{f(y+1.6*s.u)}" text-anchor="middle" font-size="{f(4.5*s.u)}" class="l" fill="{TXC}">{t}</text>')
    def out(s):
        h=s.h or s.w*.75; return f'<svg viewBox="{f(s.x)} {f(s.y)} {f(s.w)} {f(h)}" role="img" aria-label="{s.label}">{re(s.x,s.y,s.w,h,"var(--pic)")}{"".join(s.o)}</svg>'

def grad(i,stops,h=0): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{h}" y2="{1-h}">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)+'</linearGradient>'
DEFS=(''.join(grad(k,[(0,v)]) for k,v in G.items())
 +f'<marker id="ar" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.6" markerHeight="5.6" orient="auto-start-reverse"><path d="M0 1.2L10 5L0 8.8Z" fill="{ARC}"/></marker>')

# ---------- FRONT VIEW, traced to the proportions of the photo (1100 wide)
def front():
    g=pa('M70 738H1012Q1030 772 1043 826Q1052 887 1006 887H88Q42 887 50 830Q56 780 70 738Z','url(#gp)')+li('M52 842Q300 862 1042 842','#a56a62',3)
    g+=pa('M690 330H1036V400L1020 674L720 680Q684 676 664 664Q648 640 640 572C662 520 670 440 666 392Z','url(#gk)')
    g+=pa('M62 650Q64 600 90 583Q98 577 120 577L640 571L668 666C634 648 604 645 540 646Z','#fbf0d8')
    g+=pa('M62 648L540 645C622 644 640 668 720 680L1019 674L1011 780Q1009 803 984 804L772 809C690 806 660 786 610 764C590 755 570 752 540 752L100 758Q78 758 74 738Q64 690 62 648Z','url(#gf)')+li('M62 648L540 645C622 644 640 668 720 680L1019 674',SEAM,2.2)
    g+=pa('M146 589L311 587L312 645L125 647Z','url(#gt)','stroke="#6b7076" stroke-width="1.5"')+li('M125 650L312 648','#5c6166',4)
    g+=''.join(li(f'M{x} 596L{x+4} 638','#7d8288',1) for x in range(244,304,10))+pa('M181 606H233L236 640H176Z','#33363a')+''.join(li(f'M{x} 608L{x-1} 638','#cfd3d6',4,'stroke-dasharray="1.5 2.5"') for x in(186,200,214,228))
    g+=''.join(ci(x,y,4,'#5a4a30') for x,y in((354,637),(90,587),(88,640)))
    g+=pa('M167 142L600 139L1000 134Q1042 180 1041 270Q1039 360 1035 398L700 394Q668 362 636 363H376Q350 363 340 384L312 456Q300 487 268 487H167Z','url(#gc)')
    g+=pa('M167 142Q110 140 90 192Q66 262 73 330L91 440Q97 487 136 487H167Z','url(#gc)')+li('M167 142V487',SEAM,2.6)
    g+=pa('M148 186H167V328H152Z',DK)+pa('M133 410V226L150 192L156 198L147 228V410Z','url(#gs)','stroke="#6b7076"')
    g+=pa('M127 402H161V486H138Q128 450 127 402Z',DK)+''.join(li(f'M{130+(i>9)*1.5} {408+i*6}H141','#777c82',1.6) for i in range(13))
    g+=''.join(f'<text x="152" y="{y}" text-anchor="middle" font-size="15" class="l" fill="#fff">{t}</text>' for t,y in((4,424),(5,449),(6,474)))+li('M161 444H168','#d6202c',3)
    g+=li('M174 141V126Q174 119 180 122','#8d9298',4)+pa('M168 153L176 142Q202 127 238 142L230 153Z',DK)+''.join(li(f'M{180+i*6} {140-abs(4.5-i)*-.9-4.5}v4','#8d9298',1.4) for i in range(9))
    R='#b3202a'; g+=pa('M240 254H547L541 263H246Z',R)+''.join(pa(f'M{246+9*i} {268+13*i}H336V{277+13*i}H{252+9*i}ZM{541-9*i} {268+13*i}H453V{277+13*i}H{535-9*i}Z',R) for i in range(3))
    g+=f'<g fill="none" stroke="{R}" stroke-width="7.5"><path d="M365 272H350V299H365M350 285H362M376 268V299H391M401 303V272L419 299V268M429 303V272H446V303M429 288H446"/></g>'
    g+=li('M585 141Q606 172 601 282',SEAM,2.6)+f'<text x="636" y="212" font-size="45" style="font-family:Damion,cursive" fill="{R}" transform="rotate(-3 716 200)" textLength="166" lengthAdjust="spacingAndGlyphs">Supermatic</text>'
    g+=pa('M601 281H834V290L889 308V336H601Z','url(#gv)','stroke="#6b7076" stroke-width="1.5"')+li('M602 309H888','#5c6166',2)+re(640,311,86,20,'#2b2d30',3)
    g+=''.join(f'<text x="{650+i*15}" y="304" text-anchor="middle" font-size="14" class="l" fill="#1d1f21">{i}</text>' for i in range(5))+re(645,308,10,10,'url(#gs)')+pa('M641 316H659L656 336Q650 346 644 336Z','url(#gb)')
    g+=el(774,319,31,10,'#1d1f21')+''.join(li(f'M{x} 314v10','#6b7076',1.4) for x in range(750,800,6))+li('M770 319h9M774.5 314.5v9','#fff',1.8)
    g+=pa('M800 137H828Q864 190 860 292V313H833V290Q839 190 800 137Z','url(#gt)','stroke="#6b7076"')+pa('M828 137H864Q892 190 890 285V312H860V292Q864 190 828 137Z',DK)
    for t,y in zip('432101234A',(149,156,165,175,187,201,217,234,251,274)):
        x=804+34*(1-((292-y)/155)**2); g+=f'<text x="{f(x+4)}" y="{y+4}" font-size="12" class="l" fill="#1d1f21">{t}</text>'+li(f'M{f(x+14)} {y}h7','#1d1f21',1.4)
    g+=re(836,112,30,24,'url(#gs)',3)+re(842,100,18,14,'#1d1f21',4)+re(848,152,46,22,'url(#gb)',5)+re(860,150,28,26,'url(#gv)',7)+ci(875,296,14,'url(#gv)','stroke="#6b7076"')
    g+=pa('M1000 134Q1044 128 1063 185Q1081 240 1077 318Q1069 400 1036 412Q1051 330 1045 250Q1035 168 1000 134Z','url(#gq)')+li('M1000 134Q1035 168 1045 250Q1051 330 1036 412','#8d544d',2.5)
    g+=re(907,108,9,30,'url(#gs)',3)+pa('M938 119H978V130H967V137H949V130H938Z','url(#gb)')
    g+=ci(342,361,4.5,'#5a4a30')+ci(850,385,8,'#3a2d1b')+el(585,607,6.5,3.6,'#d6202c')+el(585,607,3,1.7,'#5a1015')
    g+=pa('M899 756Q901 744 914 745L934 770L918 792Z','url(#gs)')+el(925,781,12,10,'#7d8288','stroke="#4c5156"')+el(925,781,5,4,'#2b2d30')
    return g
def frontneedle(dy=0,foot=True,nd=0):
    g=re(200,486,10,60+dy,'url(#gs)')+re(209,486,10,14,'url(#gs)')+re(186,499,50,16,'url(#gv)',3,'stroke="#6b7076"')+re(234,503,8,8,'#8d9298')+ci(246,507,9,'url(#gb)')+re(213,515+nd,3.6,80,'#5c6166',1)
    if foot: g+=tr(re(192,541,8,10,'#8d9298')+re(182,534,11,25,'url(#gb)',3)+re(198,530,18,52,'url(#gv)',2,'stroke="#6b7076"')+pa('M188 582H224L227 604Q225 612 216 611L213 600H204L201 612Q190 613 187 604Z','url(#gv)','stroke="#5c6166"'),0,dy)
    return g
FSPOOL=re(686,66,6,80,'url(#gs)',2)+re(727,84,6,60,'url(#gs)',2)+re(668,76,42,66,'#c4212c',3)+re(662,70,54,8,'#5b2b22',3)+re(662,136,54,8,'#5b2b22',3)

# ---------- HANDWHEEL END (front of the machine is on the left)
def hand():
    g=re(-25,887,1300,40,'url(#gw)')+pa('M286 776Q288 742 312 740H688Q712 742 714 776L720 846Q720 887 684 887H316Q280 887 280 846Z','url(#gp)')+li('M284 846H716','#a56a62',3)
    g+=pa('M366 300Q362 134 500 134Q638 134 634 300L640 640Q646 668 662 690L664 790Q664 806 646 806H354Q336 806 336 790L338 690Q354 668 360 640Z','url(#gk)')+li('M340 684Q500 676 660 684',SEAM,2.4)
    g+=re(414,694,196,98,'#1d1f21',10)+re(434,702,130,22,'url(#gt)',2)+re(478,728,46,54,'url(#gt)',2)+''.join(li(f'M484 {y}h34','#6b7076',2) for y in(738,746,770,777))+'<text x="501" y="763" text-anchor="middle" font-size="15" class="l" fill="#1d1f21">220 V</text><text x="499" y="718" text-anchor="middle" font-size="14" class="l" fill="#1d1f21">ELNA</text>'
    g+=ci(446,756,12,'url(#gv)')+pa('M441 756L436 738L444 734L452 752Z','url(#gs)')+re(546,732,46,44,'#3a3d41',5)+ci(559,754,4,'#d9dcdf')+ci(580,754,4,'#d9dcdf')
    return g+wheel()
def wheel():
    g=ci(500,272,138,'url(#gp)','stroke="#8d544d" stroke-width="3"')+ci(500,272,82,'#8d544d')+ci(500,272,76,'#5b302b')
    g+=ci(500,272,54,'url(#gc)','stroke="#8f7247" stroke-width="2"')+ci(500,272,43,'none','stroke="#cfb07c" stroke-width="2"')+screw(472,252,9,40)+ci(500,272,6,'#5c6166')
    return g
PLUGM=bar('M628 754Q700 756 720 810Q736 860 830 868','#8d9298',13)+re(566,734,62,40,'#2b2d30',6)
def knee(dx=0): return tr(bar('M352 772H-55Q-80 772 -80 796V1010','#d9dcdf',19)+re(330,756,34,32,'url(#gv)',5,'stroke="#5c6166" stroke-width="2"')+re(-99,960,38,140,'url(#gb)',16),dx)
KNEE=knee()

# ---------- NEEDLE END (back of the machine is on the left)
EGG='M500 141C566 141 606 176 606 238C606 300 582 350 568 410C558 456 542 487 500 487C460 487 444 452 434 408C420 344 394 300 394 238C394 176 434 141 500 141Z'
def endbody():
    g=pa('M322 742H678Q704 800 706 846Q706 887 676 887H324Q294 887 294 846Q296 800 322 742Z','url(#gp)')+li('M296 846H704','#a56a62',3)
    g+=pa('M378 270Q374 122 500 122Q628 122 624 270L634 640V745H366V640Z','url(#gd)')
    g+=pa('M298 234H384V250H308Q298 250 298 234Z','url(#gc)')+re(333,96,6,138,'url(#gs)',2)+re(312,120,5,114,'url(#gs)',2)
    g+=pa('M424 606L434 580H566L576 606Z','url(#gt)','stroke="#6b7076"')+li('M492 580L490 606','#5c6166',1.6)+pa('M388 642Q392 606 420 604H580Q608 606 612 642Z','#fbf0d8')+pa('M388 640L398 724Q402 758 434 758H566Q598 758 602 724L612 640Z','url(#gf)')+li('M388 640H612',SEAM,2)+screw(414,624,6)+screw(586,624,6)
    return g
def endhead():
    g=pa('M438 420Q448 500 502 501Q556 500 576 408L566 396L440 404Z',DK)+''.join(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="11" class="l" fill="#fff" transform="rotate({r} {x} {y})">{t}</text>' for t,x,y,r in((4,470,494,12),(5,500,498,0),(6,530,493,-14)))
    g+=pa(EGG,'url(#gc)','stroke="#8f7247" stroke-width="2.2"')+pa('M598 192Q618 244 594 326L584 322Q604 244 590 188Z',DK)
    g+=bar('M408 198L394 184Q387 175 396 169','#e3e6e8',6)
    return g
def takeup(up=True):
    d,e=('M594 204Q622 178 642 198',(643,200)) if up else ('M588 306Q618 296 638 320',(639,322))
    return bar(d,'#e3e6e8',10)+ci(*e,6.5,'#c3c7cb','stroke="#5c6166" stroke-width="2"')+ci(*e,2.6,'#1d1f21')
def lifter(up=True): d='M404 306L360 284' if up else 'M404 306L364 332'; return bar(d,'#d9dcdf',12)
def endneedle(fy=-10,nd=0):
    g=re(480,484,10,60,'url(#gs)')+tr(re(473,530,28,46,'url(#gv)',2,'stroke="#6b7076"')+screw(486,548,11,35,'url(#gb)')+pa('M456 578H528Q544 578 554 564L560 569Q550 588 528 588H456Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"'),0,fy)
    return g+tr(re(521,480,10,20,'url(#gs)')+re(512,498,28,26,'url(#gv)',2,'stroke="#6b7076"')+screw(546,512,6)+re(509,523,34,4,'#8d9298')+pa('M523 526H528L527 584L525.5 592L524 584Z','#5c6166'),0,nd)
SPOOLE=re(314,136,44,88,'#c4212c',3)+re(308,128,56,10,'#5b2b22',3)+re(308,222,56,10,'#5b2b22',3)

# ---------- needle area close-up, FRONT view (400 wide)
def nf_plate(): return pa('M52 222H348L392 320H8Z','url(#gt)','stroke="#6b7076" stroke-width="1.5"')+''.join(li(f'M{262+i*14} 230L{276+i*21} 312','#7d8288',1.2) for i in range(5))+pa('M164 232H262L272 300H154Z','#33363a')+''.join(pa(f'M{a} 236H{a+w}L{b+w2} 296H{b}Z','#c3c7cb')+li(f'M{a+w/2} 238L{b+w2/2} 294','#a3a8ae',w*.6,'stroke-dasharray="1.6 3" stroke-linecap="butt"') for a,w,b,w2 in((169,12,161,15),(245,12,250,15),(190,18,186,22),(218,18,220,22)))
def nf_head(): return pa('M-10-10H410V6Q352 44 262 46H60Q26 40 14-10Z','url(#gc)')+li('M14-10Q26 40 60 46H262Q352 44 410 6',SEAM,2)+re(58,-10,20,54,DK)+''.join(li(f'M60 {y}h9','#8d9298',1.6) for y in range(-6,42,5))
def nf_bar(): return re(176,40,15,112,'url(#gs)')+re(172,40,23,16,'#33363a',3)
def nf_clamp(dy=0,ndl=True,a=30):
    g=re(206,34,14,34,'url(#gs)')+re(192,66,44,34,'url(#gv)',3,'stroke="#5c6166" stroke-width="1.5"')+li('M203 66V58Q203 53 209 55M213 66V60','#6b7076',3)+re(236,78,10,12,'#8d9298')+re(246,71,13,26,'url(#gb)',4)+''.join(li(f'M247 {y}h11','#6b7076',1.2) for y in range(75,96,4))+re(188,99,52,5,'#8d9298',1)
    return tr((needle(213.5,103) if ndl else '')+g,0,dy)
def needle(x,y,L=112): return pa(f'M{x-4} {y}H{x+4}V{y+26}L{x+2.6} {y+34}V{y+L-12}L{x} {y+L}L{x-2.6} {y+L-12}V{y+34}L{x-4} {y+26}Z','url(#gs)','stroke="#4c5156" stroke-width="1"')+el(x,y+L-19,1.3,4,'#1d1f21')
def nf_foot(dy=0,dx=0,scr=0):
    g=re(168,118,31,74,'url(#gv)',2,'stroke="#5c6166" stroke-width="1.5"')+re(168,140,8,12,'#33363a')
    g+=re(166,188,86,17,'url(#gv)',2,'stroke="#5c6166" stroke-width="1.5"')+''.join(pa(f'M{x} 204H{x+38}V232Q{x+38} 246 {x+26} 247H{x+12}Q{x} 246 {x} 232Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"')for x in(162,224))+re(198,206,28,7,'#b9bec3')
    s=re(150-scr,139,20+scr,14,'url(#gv)')+re(132-scr,128,19,36,'url(#gb)',5)+''.join(li(f'M{133-scr} {y}h17','#6b7076',1.3) for y in range(133,162,5))
    return tr(g,dx,dy)+tr(s,0,dy)
# ---------- needle area close-up, SIDE view from the needle end (back = left)
def ns_top(): return pa('M60-10H330Q316 40 246 44Q92 46 60-10Z','url(#gc)')+li('M60-10Q92 46 246 44Q316 40 330-10',SEAM,2)+pa('M70-10Q100 34 236 35Q300 33 316-10L330-10Q316 40 246 44Q92 46 60-10Z',DK)+''.join(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="11" class="l" fill="#fff">{t}</text>' for t,x,y in((3,110,27),(4,160,36),(5,215,40),(6,268,35)))
def ns_bar(): return re(136,40,16,116,'url(#gs)')+li('M136 70Q124 66 126 56','#6b7076',4)
def ns_foot(dy=0): return tr(re(130,122,46,68,'url(#gv)',2,'stroke="#5c6166" stroke-width="1.5"')+screw(148,150,18,35,'url(#gb)')+re(140,186,70,16,'url(#gv)',2,'stroke="#5c6166" stroke-width="1.5"')+pa('M106 202H226Q250 202 268 178L276 184Q256 214 226 214H106Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"'),0,dy)
def ns_clamp(dy=0,ndl=True): return tr((needle(214,104,116) if ndl else '')+re(207,34,14,32,'url(#gs)')+re(194,64,42,37,'url(#gv)',3,'stroke="#5c6166" stroke-width="1.5"')+li('M218 64V56Q218 50 225 52M229 64V58','#6b7076',3.4)+screw(246,86,9)+re(190,100,52,5,'#8d9298',1),0,dy)
def ns_plate(): return re(-10,236,420,12,'url(#gv)')+pa('M-10 248H410V320H-10Z','url(#gf)')+''.join(li(f'M{x} 236v-4l4 4','#4c5156',2) for x in range(150,262,8))

# ---------- free arm seen from the front and above
def ap(x,t): return (x+(200-x)*.16*t, 214-104*t)
def quad(a,b,t0,t1): return 'M'+'L'.join(ps(ap(x,t)) for x,t in((a,t0),(b,t0),(b,t1),(a,t1)))+'Z'
def arm(cover='shut',plate=True,bob=False):
    g=pa(f'M56 214Q30 196 52 150Q66 112 104 110H420V214Z','#fbf0d8')+pa('M44 206Q48 214 60 214H420V320H64Q48 300 44 206Z','url(#gf)')+li('M46 206Q50 214 62 214H420',SEAM,2)+screw(66,196,7)+screw(92,122,6)+screw(330,122,6)+screw(322,200,7)
    g+=pa(quad(96,300,0,1),'#26282b')
    if not plate or cover=='open': g+=hook3(bob,plate)
    if plate: g+=armplate()
    else: g+=''.join(re(ap(x,.06)[0]-2.5,ap(x,.06)[1]-14,5,15,'url(#gs)',1) for x in(106,290))
    if cover=='shut': g+=pa(quad(96,300,.57,1),'url(#gt)','stroke="#6b7076" stroke-width="1.5"')
    if cover=='open': g+=coverup()
    return g
def armplate():
    a=lambda x,t:ps(ap(x,t)); g=pa(quad(96,300,0,.55),'url(#gt)','stroke="#6b7076" stroke-width="1.5"')
    for x0,x1,t0,t1 in((172,180,.12,.47),(217,225,.12,.47),(186,211,.12,.25),(186,211,.34,.47)): g+=pa(quad(x0,x1,t0,t1),'#33363a')+li(f'M{a((x0+x1)/2,t0+.03)}L{a((x0+x1)/2,t1-.03)}','#c3c7cb',(x1-x0)*.6,'stroke-dasharray="1.5 2" stroke-linecap="butt"')
    return g+pa(quad(190,207,.28,.31),'#1d1f21')+ci(*ap(106,.06),3,'#5c6166')+ci(*ap(290,.06),3,'#5c6166')
def coverup(): return pa('M112 110H288L294 44H104Z','url(#gt)','stroke="#6b7076" stroke-width="1.5"')+pa('M124 104H276L280 54H116Z','#a9aeb3')
def hook3(bob,plate):
    cx,cy=198,150; g=el(cx,cy,66,34,'#6b7076')+el(cx,cy-3,64,32,'url(#gt)')+''.join(screw(*pol(cx,cy-3,56,a,28),4.5) for a in(150,200,335,20))
    g+=pa(f'M{cx-44} {cy-10}V{cy-2}A44 22 0 0 0 {cx+44} {cy-2}V{cy-10}Z','#8d9298')+el(cx,cy-10,44,22,'#d9dcdf','stroke="#5c6166" stroke-width="1.5"')
    if bob: g+=el(cx,cy-10,38,18.5,'#eef0f1','stroke="#5c6166"')+''.join(el(*pol(cx,cy-10,24,a,11.5),5,2.8,'#93b4da') for a in range(0,360,51)[:7])+el(cx,cy-10,9,4.5,'#33363a')
    else: g+=el(cx,cy-10,38,18.5,'#33363a')+el(cx,cy-8,8,4,'#c3c7cb')
    if not plate: g+=pa(quad(172,226,.12,.5),'#8d9298','stroke="#4c5156"')+''.join(pa(quad(a,b,.14,.48),'#d9dcdf') +li(f'M{ps(ap((a+b)/2,.16))}L{ps(ap((a+b)/2,.46))}','#4c5156',6,'stroke-dasharray="1.6 2" stroke-linecap="butt"') for a,b in((174,184),(214,224)))+''.join(screw(*ap(x,.05),4) for x in(186,212))
    return g

# ---------- bobbin from straight above (front edge at the bottom)
BC=(200,146)
def hooktop(bob=True,plate=True,red=True):
    x,y=BC; g=re(-10,-10,420,330,'#fbf0d8')+re(72,-10,256,330,'#26282b')+screw(40,52,9)+screw(360,52,9)
    g+=pa('M72 40H328L340-10H60Z','url(#gt)','stroke="#6b7076"')
    g+=ci(x,y,112,'#6b7076')+ci(x,y,109,'url(#gt)')+pa(f'M{ps(pol(x,y,109,150))}A109 109 0 0 1 {ps(pol(x,y,109,205))}L{ps(pol(x,y,84,205))}A84 84 0 0 0 {ps(pol(x,y,84,150))}Z','#8d9298')
    g+=''.join(screw(*pol(x,y,94,a),7.5,a*1.7) for a in(146,214,318,346,18))
    g+=ci(x,y,82,'#8d9298','stroke="#4c5156" stroke-width="2"')+ci(x,y,72,'#33363a')
    if bob: g+=bobtop(x,y,red)
    a0,a1=pol(x,y,70,100),pol(x,y,84,100); g+=li(f'M{ps(a0)}L{ps(a1)}','#1d1f21',7,'stroke-linecap="butt"')
    g+=bar(f'M{ps(pol(x,y,81,92))}A81 81 0 0 1 {ps(pol(x,y,81,44))}','#e3e6e8',9)
    c=pol(x,y,94,180); g+=ci(*c,14,'url(#gt)','stroke="#4c5156" stroke-width="1.5"')+li(f'M{f(c[0]-7)} {c[1]-3}L{f(c[0]+7)} {c[1]+3}','#2b2d30',2.6)
    if plate: g+=pa('M72 240H328V320H72Z','url(#gt)','stroke="#6b7076" stroke-width="2"')+''.join(re(a,b,w,h,'#33363a',1)+li(f'M{a+w/2} {b+2}V{b+h-2}','#c3c7cb',w*.6,'stroke-dasharray="2 2.6" stroke-linecap="butt"') for a,b,w,h in((156,252,11,70),(233,252,11,70),(176,252,48,22),(176,292,48,28)))+re(180,280,40,6,'#1d1f21',3)
    return g
def bobtop(x,y,red=True): return ci(x,y,66,'url(#gt)','stroke="#4c5156" stroke-width="2"')+''.join(ci(*pol(x,y,42,90+i*360/7),10,'#93b4da' if red else '#33363a','stroke="#5c6166" stroke-width="2"') for i in range(7))+ci(x,y,16,'#33363a','stroke="#5c6166" stroke-width="2"')

# ---------- bobbin winder close-up
def windbase(x=176): 
    g=pa('M-10 214Q180 196 344 206V320H-10Z','url(#gc)')+li('M-10 214Q180 196 344 206',SEAM,1.6)+re(104,206,150,11,'#33363a',5)
    g+=pa('M344 150Q400 156 420 180V320H344Q356 230 344 150Z','url(#gq)')+li('M344 150Q356 230 344 320','#8d544d',3)
    return g+re(x-16,200,32,14,'url(#gv)',3,'stroke="#5c6166"')+re(x-8,132,16,70,'url(#gs)',3,'stroke="#5c6166"')+li(f'M{x-8} 146h16','#4c5156',1.5)+stop()
def stop(): return re(292,184,16,22,'#33363a')+re(276,166,48,20,'url(#gb)',7)+el(300,167,20,5,'#55595e')
def bobside(x,y,fill=0,sc=1):
    g=el(0,0,46,11,'#8d9298')+el(0,-3,46,11,'url(#gt)','stroke="#5c6166"')+re(-13,-60,26,56,'url(#gs)')
    if fill: g+=pa(f'M{-13-fill} -58V-6Q0 {-2+fill*.12} {13+fill} -6V-58Z','#93b4da',OL)
    g+=el(0,-60,46,12,'#eef0f1','stroke="#5c6166" stroke-width="1.5"')+el(0,-60,10,3.4,'#33363a')+''.join(el(*pol(0,-60,29,a+12,7.4),6,2.6,'#4c5156') for a in range(0,360,51)[:7])
    return f'<g transform="translate({x} {y}) scale({sc})">{g}</g>'

# ---------- controls (stitch length, stitch width, needle position)
LY=dict(zip([4,3,2,1,0,-1,-2,-3,-4,'A'],[46,66,86,106,126,146,166,186,206,244]))
def lx(y): return 292+ (y-20)**2*.00022
def ly(v): return 126-20*v
def controls(length=2.5,width=0,pos=0,opened=False,A=False):
    g=re(-10,-10,420,330,'url(#gc)')
    if opened: g+=re(24,-10,250,244,'#26282b',6)+pa('M20-10H278V14Q150 26 20 14Z','url(#gv)','stroke="#6b7076"')+axle(150,150,.92)
    else: g+=li('M20-10V232H276',SEAM,2.5)+'<text x="66" y="126" font-size="42" style="font-family:Damion,cursive" fill="#b3202a" transform="rotate(-4 150 120)" textLength="170" lengthAdjust="spacingAndGlyphs">Supermatic</text>'
    c=lambda dx,y0=-10,y1=276:f'M{f(lx(y0)+dx)} {y0}Q{f(lx(130)+dx-3)} 130 {f(lx(y1)+dx)} {y1}'
    g+=pa(c(-8)+f'L{f(lx(276)+92)} 276Q{f(lx(130)+89)} 130 {f(lx(-10)+92)} -10Z','url(#gt)','stroke="#6b7076" stroke-width="1.5"')+li(c(62),DK,30,'stroke-linecap="butt"')
    for v,y in LY.items(): g+=f'<text x="{f(lx(y)+10)}" y="{y+5.5}" text-anchor="middle" font-size="16" class="l" fill="#1d1f21">{abs(v) if v!="A" else "A"}</text>'+li(f'M{f(lx(y)+22)} {y}h16','#1d1f21',2)
    g+=''.join(li(f'M{f(lx(y+10)+28)} {y+10}h10','#1d1f21',1.2) for y in range(46,206,20))
    g+=pa('M20 236H304L330 276V312H20Z','url(#gv)','stroke="#6b7076" stroke-width="1.5"')+li('M22 268H328','#6b7076',1.5)+re(46,272,142,22,'#2b2d30',5)
    g+=''.join(f'<text x="{60+i*28}" y="262" text-anchor="middle" font-size="17" class="l" fill="#1d1f21">{i}</text>' for i in range(5))
    g+=tr(re(-6,270,12,14,'url(#gs)')+pa('M-11 278H11L8 306Q0 322-8 306Z','url(#gb)')+li('M-4 284V304','#8d9298',2),60+28*width)
    g+=el(256,284,42,13,'#1d1f21')+''.join(li(f'M{x} 288v8','#8d9298',1.6) for x in range(222,292,6))+li(f'M{251+pos*16} 281h10M{256+pos*16} 276v10','#fff',2.6)+pa('M250 266H262L256 273Z','#1d1f21')
    knob=lambda y,big: tr((re(-26,-15,52,30,'#33363a',4) if big else re(-21,-9,42,18,'#33363a',3))+ci(0,0,15 if big else 11,'url(#gv)','stroke="#4c5156" stroke-width="1.5"')+(li('M8 0H-8M-8 0l5-4M-8 0l5 4','#33363a',2) if big else ''),lx(y)+62,y)
    yy=244 if A else ly(length); return g+knob(10,0)+knob(266,0)+knob(yy,1)
def axle(cx,cy,k=1,pin=True):
    g=el(0,44,96,30,'#5c6166')+el(0,40,94,29,'url(#gt)','stroke="#4c5156"')+(re(58,26,8,18,'#c4212c',2) if pin else '')
    return f'<g transform="translate({f(cx)} {f(cy)}) scale({k})">{g}{axletop()}</g>'
def axletop(): return pa('M-27-44V34Q0 44 27 34V-44Z','url(#gs)','stroke="#5c6166"')+el(0,-44,27,9,'#eef0f1','stroke="#5c6166" stroke-width="1.5"')+el(0,-44,12,4,'#a9aeb3','stroke="#5c6166"')
def disc(cx,cy,k=1,dbl=False,z='zig'):
    g=pa('M-88 0V13Q-60 46 0 46Q60 46 88 13V0Z','#141517')+''.join(pa(f'M{f(88*math.cos(math.radians(a))-7)} {f(13+30*math.sin(math.radians(a))-2)}q7 11 14 0z','var(--pic)','opacity=".85"') for a in range(18,170,19))
    g+=el(0,0,88,28,'url(#gb)')+el(0,-6,76,23,'#3f4246','stroke="#6b7076"')+el(0,-6,29,9.5,'#c3c7cb')+el(0,-4,27,8,'#26282b')
    g+=el(56,-6,6,3.4,'#fff' if dbl else '#dfe2e5','' )+(el(56,-6,3.4,1.8,'#3f4246') if dbl else '')+li('M-34 9l5-7l5 7l5-7l5 7l5-7l5 7l5-7l5 7l5-7l5 7','#fff',1.8)
    return f'<g transform="translate({f(cx)} {f(cy)}) scale({k})">{g}</g>'
def fabric(d,c='#d9a441'): return pa(d,c)
SYM={'F':front(),'Fn':frontneedle(-8),'Fs':FSPOOL,'H':hand(),'E':endbody(),'Eh':endhead(),'En':endneedle(),'Es':SPOOLE,'HT':hooktop(),'HE':hooktop(bob=False),'NP':nf_plate(),'NH':nf_head()}
