"""Pictures of the Colette dress study: the pattern pieces as measured from the maker's videos, a map of the dress,
and one square picture for each step in dress_text.py. Every size is in cm."""
import math,re as _re
import boards as EB
from boards import *
from pics import D as PD_
NI,NI2,WR,WR2,EDGE='#8a67a6','#6c4a8a','#dccdea','#c9b4dc','#3a2550'      # nice side, godets, wrong side, outline
PAL,PALE='#f1eaf5','#b7a6c6'                                               # pieces that are not part of this step
FOAM,FOAME,COT,PAP,VL='#f3e3b5','#a98a43','#f6f1e7','#fffaf0','#f4f0e6'
f_=lambda v:f'{v:.0f}' if abs(v)>=100 else f'{v:.1f}'.rstrip('0').rstrip('.')
def tl(t): q=t.split('~'); return q[min(LN,len(q)-1)]
def nm(t): return t if LN==0 else t.replace('.',',')
# ---- drawing in cm: y counts up, 10 units to a cm
def V(cx,cy,w): return Pan((cx-w/2)*10,(-cy-w/2)*10,w*10)
def D(pts,close=False): return 'M'+'L'.join(f'{f_(x*10)} {f_(-y*10)}' for x,y in pts)+('Z' if close else '')
def rot(pts,a,at=(0,0)): c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); return [(at[0]+x*c-y*s_,at[1]+x*s_+y*c) for x,y in pts]
def mv(pts,dx,dy): return [(x+dx,y+dy) for x,y in pts]
def sc_(pts,k,at=(0,0)): return [(at[0]+(x-at[0])*k,at[1]+(y-at[1])*k) for x,y in pts]
def mir(pts,x0=0): return [(2*x0-x,y) for x,y in pts]
def shp(p,pts,c=NI,sw=.5,st=EDGE,x=''): return p(pa(D(pts,True),c,f'stroke="{st}" stroke-width="{f_(sw*p.u)}" stroke-linejoin="round" {x}'))
def ln(p,pts,c=EDGE,w=.45,x=''): return p(li(D(pts),c,w*p.u,x))
def sew(p,pts,c=RED,w=1.15,dash=(3,1.5)): d=D(pts); return p(li(d,'#fff',w*1.9*p.u)+li(d,c,w*p.u,f'stroke-dasharray="{f_(dash[0]*p.u)} {f_(dash[1]*p.u+w*p.u*.6)}"'))
def zigz(p,pts,a=.32,step=.55,c=RED,w=.7):
    L=0; o=[]; i=0
    for u,v in zip(pts,pts[1:]):
        d=math.dist(u,v); n=(-(v[1]-u[1])/d,(v[0]-u[0])/d) if d else (0,0)
        while L<=d and d: t=L/d; o.append((u[0]+(v[0]-u[0])*t+n[0]*(a if i%2 else -a),u[1]+(v[1]-u[1])*t+n[1]*(a if i%2 else -a))); i+=1; L+=step
        L-=d
    d=D(o); return p(li(d,'#fff',w*2*p.u)+li(d,c,w*p.u))
def pin(p,x,y,a=0,k=1):
    L=6*p.u*k/10; c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); q=[(x-L*c,y-L*s_),(x+L*c,y+L*s_)]
    return p(li(D(q),'#fff',p.u*1.1*k)+li(D(q),'#5c6166',p.u*.6*k)+ci(q[1][0]*10,-q[1][1]*10,p.u*1.25*k,'#f0c437',f'stroke="#7a5b00" stroke-width="{f_(p.u*.3)}"'))
def dot(p,x,y,c=INK,k=1): return p(ci(x*10,-y*10,p.u*1.35*k,c,f'stroke="#fff" stroke-width="{f_(p.u*.5)}"'))
def ar(p,*q):
    if len(q)==2: return p.arr(D(q))
    a,b,c=q; return p.arr(f'M{f_(a[0]*10)} {f_(-a[1]*10)}Q{f_(b[0]*10)} {f_(-b[1]*10)} {f_(c[0]*10)} {f_(-c[1]*10)}')
def lb(p,x,y,t,tx=None,ty=None):
    "a label; on a step picture it moves aside when it would touch the step number in the corner"
    T_=((tx*10,-ty*10) if tx is not None else ())
    if not isinstance(p,Pan): return p.lab(x*10,-y*10,tl(t),*T_)
    q=t.split('~'); L=q[min(LN,len(q)-1)].split('|'); u=p.u; w=max(sum(.33 if c in "iljtf.,'|I 1" else .82 if c in 'mwMW' else .58 for c in l) for l in L)*4.2*u+3*u; h=(len(L)*4.9+1.7)*u; X,Y=x*10,-y*10; X=min(max(X,p.x+w/2+1.4*u),p.x+p.w-w/2-1.4*u)
    if X-w/2<p.x+13.8*u and Y-h/2<p.y+13.8*u:
        if 14.4*u+w<60.6*u: X=p.x+14.4*u+w/2
        else: Y=p.y+14.6*u+h/2
    return p.lab(X,Y,t,*T_)
def ok(p,x,y,yes=True): return p.ok(x*10,-y*10,5.2*p.u,yes)
def sc(p,x,y,a=0,k=1): return p(scis(x*10,-y*10,a,k*p.w/250))
def big(p,x,y,t,fs=8,c=INK,an='middle'): return p(f'<text x="{f_(x*10)}" y="{f_(-y*10)}" text-anchor="{an}" font-size="{f_(fs*p.u)}" class="l" fill="{c}">{t}</text>')
def iron(p,x,y,a=0,k=1):
    "an iron from above; its tip is at x, y and points up"
    return p(f'<g transform="translate({f_(x*10)} {f_(-y*10)}) rotate({a}) scale({p.w/250*k:.2f})">'+pa('M0 0Q32 34 34 92Q34 104 22 104H-22Q-34 104-34 92Q-32 34 0 0Z','url(#gs)','stroke="#4c5156" stroke-width="2"')+pa('M0 16Q22 42 24 86Q24 94 16 94H-16Q-24 94-24 86Q-22 42 0 16Z','#c4161f','stroke="#7c1220" stroke-width="1.5"')+re(-7,40,14,46,'#2b2d30',7)+'</g>')
def pen(p,x,y,a=30,k=1):
    "an erasable pen; its tip is at x, y"
    return p(f'<g transform="translate({f_(x*10)} {f_(-y*10)}) rotate({a}) scale({p.w/250*k:.2f})">'+pa('M0 0L-5-14H5Z','#2b2d30')+re(-6,-74,12,60,'#3a7bd5',3,'stroke="#1f4f8f" stroke-width="1.5"')+re(-6,-84,12,12,'#1f4f8f',2)+'</g>')
def clock(p,x,y,r=2.2): return p(ci(x*10,-y*10,r*10,'#fffdfb',f'stroke="{INK}" stroke-width="{f_(p.u*.7)}"')+li(f'M{f_(x*10)} {f_(-y*10)}v{f_(-r*7)}M{f_(x*10)} {f_(-y*10)}h{f_(r*5)}',INK,p.u*.8))
def ruler(p,x,y,L,step=1,nums=5):
    w=1.6; shp(p,[(x,y),(x+w,y),(x+w,y-L),(x,y-L)],'#f0c437',.35,'#7a5b00'); i=0
    while i*step<=L+.01: t=(w*.55 if i%nums==0 else w*.3); ln(p,[(x,y-i*step),(x+t,y-i*step)],INK,.3); i+=1
    return p
def snips(p,pts,d=.7,every=2):
    "small cuts into a seam edge"
    L=0
    for u,v in zip(pts,pts[1:]):
        s_=math.dist(u,v)
        if not s_: continue
        n=(-(v[1]-u[1])/s_,(v[0]-u[0])/s_); t=(every-L)
        while t<s_: m=(u[0]+(v[0]-u[0])*t/s_,u[1]+(v[1]-u[1])*t/s_); ln(p,[m,(m[0]+n[0]*d,m[1]+n[1]*d)],INK,.4); t+=every
        L=(L+s_)%every
    return p
# ---- the pieces, as measured (dress_text.py says how sure each number is)
def parse(d,n=12):
    T=_re.findall(r'[MLQHVZ]|-?\d*\.?\d+',d); o=[]; i=0; cur=(0,0)
    while i<len(T):
        c=T[i]
        if c in 'ML': cur=(float(T[i+1]),float(T[i+2])); o.append(cur); i+=3
        elif c=='H': cur=(float(T[i+1]),cur[1]); o.append(cur); i+=2
        elif c=='V': cur=(cur[0],float(T[i+1])); o.append(cur); i+=2
        elif c=='Q':
            a,b,x,y=map(float,T[i+1:i+5])
            for k in range(1,n+1): t=k/n; o.append(((1-t)**2*cur[0]+2*(1-t)*t*a+t*t*x,(1-t)**2*cur[1]+2*(1-t)*t*b+t*t*y))
            cur=(x,y); i+=5
        else: i+=1
    if math.dist(o[0],o[-1])<1e-6: o.pop()
    return o
def sk(w0,w1,w2):
    "a skirt panel: waist, width at the godet dots, hem. 50 long, the dots 13.5 below the top"
    c=w2/2; a,b,e,f=c-w0/2,c+w0/2,c-w1/2,c+w1/2
    return dict(d=f'M{a} 50 L{e} 36.5 L0 1 Q{c} -1 {w2} 1 L{f} 36.5 L{b} 50 Z',dots=[(e,36.5),(f,36.5)],m=[(c,50,f'{w0:g}',0,1.6),(c,0,f'{w2:g}',0,-2.6)])
PC={1:dict(d='M0 7 L3 17 L8 16 Q11 7 20 6 L20 0 Q9 2 0 7 Z',fold=20,m=[(1.5,12,'10.5',-2.4,0),(5.5,16.5,'5',0,1.6),(14,8,'17',.6,1.8),(9,2,'21.5',-1,-3),(20,3,'6',2,0)]),
 2:dict(d='M0 4 Q4 10.5 10 10.5 Q15 10.5 19.5 9 L19.5 2 Q14 0 8 0 Q2 0 0 4 Z',fold=19.5,m=[(10,10.5,'21.5',0,1.6),(9,0,'21',0,-2.6),(19.5,5.5,'7',2,0)]),
 'a':dict(d='M0 6.5 L3 16 L8 15 Q11 6.5 20 5.5 L20 0 Q9 1.8 0 6.5 Z',fold=20,m=[]),
 'b':dict(d='M0 4 Q4 9.3 10 9.3 Q15 9.3 19.5 7.8 L19.5 2 Q14 0 8 0 Q2 0 0 4 Z',fold=19.5,m=[]),
 3:dict(d='M3.8 0 L0 12.2 Q5 11.6 11.5 14.5 L11.5 0 Z',fold=11.5,m=[(7.6,0,'7.5',0,-2.6),(1.9,6,'13',-2.4,0),(5,13,'12',-.6,1.8),(11.5,7,'14.5?',3,0)]),
 4:dict(d='M3.1 0 L0 23 L4.7 24.8 L7.3 28.4 Q8.5 15.5 16.4 12.5 L18.2 0 Z',m=[(10.6,0,'15',0,-2.6),(1.5,12,'23',-2.4,0),(2.6,25,'9',-1.6,1.4),(10.6,18,'19.5',2.4,0),(17.3,6,'13',2.2,0)]),
 5:dict(d='M2 0 L0 20.6 L11.6 22.7 Q10 10 9.5 0 Z',m=[(5.7,0,'7.5',0,-2.6),(1,10.5,'20.5',-2.6,0),(5.6,21.8,'12',0,1.6),(10.2,10.5,'22.5',2.8,0)]),
 6:dict(d='M1.3 0 L0 21 L13.7 20.6 L12.6 0 Z',m=[(7,0,'11.5',0,-2.6),(.6,10.5,'21',-2.4,0),(6.8,21,'13.5',0,1.6),(13.2,10.5,'20.5',2.8,0)]),
 7:dict(d='M2.7 50 L2.1 36.5 L0 .6 Q5 0 10.5 0 L10.5 50 Z',fold=10.5,dots=[(2.1,36.5)],m=[(6.6,50,'7.5',0,1.6),(5.5,0,'10.5',0,-2.6),(10.5,24,'50',3.7,0)]),
 8:sk(9,12,19),9:sk(8.5,11.5,18),10:sk(8.5,12.5,17),11:sk(9,10.5,21),12:sk(5.5,7.3,11),
 13:dict(d='M19 37 L0 5.3 Q19 -5.3 38 5.3 Z',m=[(8,21,'37',-2.4,0),(30,21,'37',2.4,0),(19,0,'≈ 40',0,-2.6)])}
for k,v in PC.items():
    v['pts']=parse(v['d']); xs=[x for x,_ in v['pts']]; ys_=[y for _,y in v['pts']]; v['w'],v['h']=max(xs),max(ys_)
PC[9]['m'][1]=(9,0,'18?',0,-2.6); PC[11]['m'][1]=(10.5,0,'≈ 21?',0,-2.6)
def full(k):
    "the whole piece, opened out at the fold"
    v=PC[k]; q=v['pts']
    if 'fold' not in v: return q
    F=v['fold']; i=next(i for i in range(len(q)) if abs(q[i][0]-F)<1e-6 and abs(q[(i+1)%len(q)][0]-F)<1e-6)
    o=q[i+1:]+q[:i+1]; return o+mir(o,F)[::-1]
def align(pts,a0,a1,b0,b1,flip=False):
    "moves pts so that the segment a0-a1 lies on b0-b1; flip turns the piece over first"
    if flip: pts=mir(pts); a0,a1=(-a0[0],a0[1]),(-a1[0],a1[1])
    A=math.atan2(a1[1]-a0[1],a1[0]-a0[0]); B=math.atan2(b1[1]-b0[1],b1[0]-b0[0]); k=math.dist(b0,b1)/math.dist(a0,a1)
    q=rot(mv(pts,-a0[0],-a0[1]),math.degrees(B-A)); return mv(sc_(q,k),b0[0],b0[1])
def piece(p,k,dx=0,dy=0,c=NI,k_=1,whole=False,fold=True,dots=True,lab=True,sw=.45,label=None):
    "a pattern piece with its lower left corner at dx, dy, with its fold line and dots"
    v=PC[k]; q=full(k) if whole else v['pts']; T=lambda z:mv(sc_(z,k_),dx,dy); shp(p,T(q),c,sw)
    if fold and not whole and 'fold' in v:
        F=v['fold']; ys_=[y for x,y in v['pts'] if abs(x-F)<1e-6]; ln(p,T([(F,min(ys_)),(F,max(ys_))]),'#fff',.9); ln(p,T([(F,min(ys_)),(F,max(ys_))]),EDGE,.6,f'stroke-dasharray="{f_(p.u*1.6)} {f_(p.u*1.1)}"')
    if dots:
        for x,y in v.get('dots',[]): dot(p,*T([(x,y)])[0],k=.8)
    if lab:
        cx,cy=T([(v['w']/2,v['h']/2)])[0]; big(p,cx,cy-1.4*k_**.5,label or str(k),7*k_**.4,'#fff' if c in(NI,NI2) else '#7c1220')
    return p
def grain(p,x,y,L,a=90,k=1):
    "a grain arrow, pointing both ways"
    q=mv(rot([(-L/2,0),(L/2,0)],a),x,y); ln(p,q,INK,.5*k); h=1.2*k
    for e,o in((q[0],q[1]),(q[1],q[0])):
        d=math.atan2(o[1]-e[1],o[0]-e[0]); ln(p,[(e[0]+h*math.cos(d+.5),e[1]+h*math.sin(d+.5)),e,(e[0]+h*math.cos(d-.5),e[1]+h*math.sin(d-.5))],INK,.5*k)
    return p
# ---- a map of the dress, front and back. Its units are tenths of a cm with y down, M turns them into cm
M=lambda pts:[(x/10,-y/10) for x,y in pts]
MI=lambda pts:[(420-x,y) for x,y in pts]
def mp(x,y): return (x/10,-y/10)
SK8=[[232,196],[254,196],[290,266],[318,446],[268,456],[240,262]]; SK9=[[254,196],[272,196],[312,268],[374,424],[344,436],[290,266]]
SK7=[[188,196],[232,196],[240,262],[246,458],[174,458],[180,262]]; SK12=[[210,196],[232,196],[240,262],[246,458],[210,458]]
GO=[[[240,262],[246,458],[282,462]],[[290,266],[318,446],[352,442]],[[312,268],[374,424],[398,408]]]
GOD={f'g{i}{s}':(g if s=='R' else MI(g)) for i,g in enumerate(GO) for s in 'RL'}
FRONT={'7':SK7,'8R':SK8,'8L':MI(SK8),'9R':SK9,'9L':MI(SK9),**GOD,
 '4R':[[262,78],[284,104],[272,196],[232,196],[240,152],[270,122]],'3':parse('M180 152Q210 138 240 152L232 196H188Z'),
 '2':parse('M150 112Q180 98 210 112Q240 98 270 112Q268 146 240 152Q210 138 180 152Q152 146 150 112Z'),'1':parse('M158 78Q210 96 262 78L270 112Q240 98 210 112Q180 98 150 112Z')}
FRONT['4L']=MI(FRONT['4R'])
BACK={'12R':SK12,'12L':MI(SK12),'11R':SK8,'11L':MI(SK8),'10R':SK9,'10L':MI(SK9),**GOD,
 '6R':[[210,92],[256,90],[254,196],[210,196]],'5R':[[256,90],[284,104],[272,196],[254,196]]}
BACK['6L']=MI(BACK['6R']); BACK['5L']=MI(BACK['5R'])
TOPK={'1','2','3','4','5','6'}
NUMS={'f':[('7',210,340),('8',276,340),('8',144,340),('9',350,402),('9',70,402),('1',210,95),('2',180,134),('2',240,134),('3',210,182),('4',260,178),('4',160,178),('13',259,425),('13',161,425)],
      'b':[('12',229,400),('12',191,400),('11',274,350),('11',146,350),('10',350,402),('10',70,402),('6',234,150),('6',186,150),('5',266.5,150),('5',153.5,150),('13',259,425),('13',161,425)]}
def key(k): return '13' if k.startswith('g') else k.rstrip('LR')
def straps(p,view,c=NI,hang=False,T=lambda q:q):
    y=78 if view=='f' else 92
    for x in(158,262):
        e=(x,y+44) if hang else (x+(6 if x<210 else -6),12)
        d=D(T(M([(x,y),e]))); p(li(d,EDGE,p.u*1.25)+li(d,c,p.u*.7))
    return p
PALN='#8b77a0'
def ncol(c): return '#fff' if c in(NI,NI2) else PALN if c in(PAL,'#ece3f1') else '#7c1220'
def nfs(p,t,view):
    z=min(1.35,max(1,(8.4/p.u)**.5)); return (4.2 if t in TOPK else 3.3 if t=='12' and view=='b' else 5.2)*(.82 if len(t)>1 else 1)*z
def nlab(p,view,keys,col=NI,T=lambda q:q,dy=0):
    "the numbers of these pieces, moved up by dy cm"
    for t,x,y in NUMS[view]:
        if t in keys: X,Y=T(M([(x,y)]))[0]; fs=nfs(p,t,view); big(p,X,Y+dy-.6*fs/5,t,fs,ncol(col))
    return p
def dmap(p,view='f',hl=None,top=False,c=NI,cold=PAL,nums=True,skip=(),strap=True,zip_=None,gap=0,T=lambda q:q,lines=.45):
    "the dress seen from the front (f) or the back (b). hl: the pieces of this step, the others are pale. nums: the piece numbers, except skip"
    fill={}
    for k,q in (FRONT if view=='f' else BACK).items():
        kk=key(k)
        if top and kk not in TOPK: continue
        on=hl is None or kk in hl
        col=(NI2 if c==NI else WR2 if c==WR else c) if kk=='13' and on else c if on else cold
        g=gap if (view=='b' and k[-1] in 'LR' and not k.startswith('g') and kk in('5','6','12','11','10')) else 0
        g=-g if k.endswith('L') else g
        shp(p,T(M([(x+g,y) for x,y in q])),col,lines,EDGE if on else PALE); fill[kk]=col
    if strap: straps(p,view,c if (hl is None or 'straps' in hl) else cold,T=T)
    if zip_: Z=T(M([(210,92),(210,zip_)])); ln(p,Z,'#33424d',1.3); ln(p,Z,'#d9dcdf',.5,f'stroke-dasharray="{f_(p.u*.6)} {f_(p.u*.9)}"')
    if nums:
        for t,x,y in NUMS[view]:
            if (top and t not in TOPK) or t in skip: continue
            X,Y=T(M([(x,y)]))[0]; fs=nfs(p,t,view); big(p,X,Y-.6*fs/5,t,fs,ncol(fill.get(t,c)))
    return p
def MV(w=52,cx=21,cy=-24): return V(cx,cy,w)
def TV(): return V(21,-12.4,23)
def foot(p,t,tx=None,ty=None): h=(tl(t).count('|')*4.9+6.6)*p.u; return p.lab(p.x+p.w/2,p.y+p.w-1.6*p.u-h/2,t,*((tx*10,-ty*10) if tx is not None else ()))
def hanger(p,top=4,T=lambda q:q):
    a,b=T(M([(210,top),(210,top-22)])); c='#5c6166'
    p(li(D([a,b]),c,p.u*.8)+li(f'M{f_(b[0]*10)} {f_(-b[1]*10)}q0-16 16-16q15 0 15 15',c,p.u*.8)); ln(p,T(M([(136,top+16),(210,top),(284,top+16)])),'#94643b',1.4); return p
# ======== larger pictures
def pal(k,x,y,w,h,label): PD_[k]=Pic(x*10,-y*10,w*10,label,h*10); return PD_[k]
LIN='<defs><pattern id="lin" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M0 3.5H14M0 10.5H14" stroke="#fff" stroke-opacity=".12" stroke-width="2"/><path d="M3.5 0V14M10.5 0V14" stroke="#2a1040" stroke-opacity=".08" stroke-width="2"/></pattern></defs>'
def pretty(p,T=lambda q:q,view='f'):
    "the finished dress in lilac linen"
    p(LIN); dmap(p,view,T=T,lines=.3,nums=False)
    for k,q in (FRONT if view=='f' else BACK).items(): p(pa(D(T(M(q)),True),'url(#lin)'))
    if view=='b': ln(p,T(M([(210,92),(210,262)])),EDGE,.35)
    return p
p=pal('cover',-2,6.5,46,53.6,'A lilac linen dress with thin straps, a cup top and a flared skirt with godets'); hanger(p,4); pretty(p)
p=pal('fabdress',-16.5,6.5,75,53.6,'A lilac linen dress with thin straps, a cup top and a flared skirt with godets'); hanger(p,4); pretty(p)
p=pal('mini',-1,4,86,53,'The Colette dress from the front and from the back'); pretty(p); pretty(p,lambda q:mv(q,42,0),'b')
p=pal('pieces',0,6,84,63,'Front and back of the dress with the numbers of the pieces')
for dx,v in((0,'f'),(42,'b')): dmap(p,v,T=lambda q,dx=dx:mv(q,dx,0),nums=True,zip_=264 if v=='b' else None)
lb(p,21,-50,'front~davanti~vorn'); lb(p,63,-50,'back~dietro~hinten'); lb(p,71,-3,'zip~cerniera~Reißverschluss',63,-12); lb(p,8,1.5,'strap~spallina~Träger',15.9,-3)
def mlab(p,k,dx,dy,k_=1,fs=3.4):
    for x,y,t,ox,oy in PC[k]['m']: big(p,dx+x*k_+ox,dy+y*k_+oy-.9,nm(t),fs,INK)
FO='<defs><pattern id="fo" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.1" fill="#a98a43" opacity=".35"/><circle cx="8" cy="8" r="1.1" fill="#a98a43" opacity=".35"/></pattern></defs>'
def foam(p,pts,sw=.4): shp(p,pts,FOAM,sw,FOAME); return p(pa(D(pts,True),'url(#fo)'))
p=pal('pcup',-7,25,60,45,'Pattern pieces 1, 2, a and b with their sizes in cm')(FO)
for k,x,y in((1,0,4),(2,0,-15)): piece(p,k,x,y); mlab(p,k,x,y)
for k,x,y in(('a',30,4),('b',30,-15)): foam(p,mv(PC[k]['pts'],x,y)); piece(p,k,x,y,'none',lab=False); big(p,x+10,y+PC[k]['h']/2-1.4,k,7,'#7a5b00')
lb(p,40,-18.5,'foam~gommapiuma~Schaumstoff'); lb(p,25.5,-1,'fold~piega~Stoffbruch',19.5,-10)
p=pal('pbod',-8,33,88,66,'Pattern pieces 3, 4, 5 and 6 with their sizes in cm')
for k,x,y in((3,-5,7),(4,15,-4),(5,39,-1),(6,58,0)): piece(p,k,x,y); mlab(p,k,x,y)
lb(p,3,-12,'fold~piega~Stoffbruch',6.5,6); lb(p,61,-12,'zip edge~lato cerniera~Reißverschlusskante',58.6,8)
p=pal('pski',-6,58,144,108,'Skirt pieces 7 to 12 with their sizes in cm')
x0=0
for k in(7,8,9,10,11,12): piece(p,k,x0,0); mlab(p,k,x0,0,1,3.4); x0+=PC[k]['w']+(8 if k==7 else 5.5)
lb(p,66,-14,'● = the godet starts here,|13.5 cm below the top~● = qui comincia il gherone,|13,5 cm sotto il bordo~● = hier beginnt der Keil,|13,5 cm unter der Kante')
def order(p,x0,y0,k_=.5,fs=3.2,c7=NI2):
    "the 11 panels side by side, as they go round the body"
    x=x0
    for i,k in enumerate((12,11,10,9,8,7,8,9,10,11,12)):
        q_=full(7) if k==7 else PC[k]['pts']; w=21 if k==7 else PC[k]['w']; shp(p,mv(sc_(q_,k_),x,y0),c7 if k==7 else NI,.3); big(p,x+w*k_/2,y0+50*k_+1.2+(2.6 if i%2 else 0)*fs/3.2,str(k),fs,INK); x+=(w-1.6)*k_
    return x

# ---- a close-up of one skirt seam: the panels are sewn down to the dot, the godet fills the opening below it
GTIP,GL,GR=(0,36.5),(-18.5,4.46),(18.5,4.46)
def LP(W=40): return [(-W,50),(0,50),GTIP,GL,(-W-W/8,.5)]
GOD=parse('M0 36.5 L-18.5 4.46 Q0 -5.46 18.5 4.46 Z')
def refl(pts,a,b):
    "the points mirrored across the line a-b"
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; o=[]
    for x,y in pts: t=((x-a[0])*dx+(y-a[1])*dy)/L; fx,fy=a[0]+t*dx,a[1]+t*dy; o.append((2*fx-x,2*fy-y))
    return o
GF=refl(GOD,GTIP,GL)
def along(a,b,d):
    "the line a-b moved d cm to its left"
    L=math.dist(a,b); n=(-(b[1]-a[1])/L,(b[0]-a[0])/L); return [(a[0]+n[0]*d,a[1]+n[1]*d),(b[0]+n[0]*d,b[1]+n[1]*d)]
def closeup(p,T=lambda q:q,W=40,c=NI,god=None,gc=NI2,seam=True,right=True):
    L=LP(W); shp(p,T(L),c,.45)
    if right: shp(p,T(mir(L)),c,.45)
    if seam: ln(p,T([(0,50),GTIP]),EDGE,.5)
    if god: shp(p,T(god),gc,.45)
    dot(p,*T([GTIP])[0]); return p
def pn(p,x,y,g=None,gc=NI2,fs=6):
    "panel 8 left of the seam, 9 right of it, and the godet 13 at g"
    big(p,x,y,'8',fs,'#fff'); big(p,-x,y,'9',fs,'#fff')
    if g: big(p,*g,'13',fs*.85,ncol(gc))
    return p
p=pal('pgod',-4,42,90,67.5,'Piece 13, the godet, and where it goes in a skirt seam')
piece(p,13,-2,-2,lab=False); mlab(p,13,-2,-2); grain(p,17,7,12); big(p,17,20,'13',7,'#fff')
TG=lambda q:mv(sc_(q,.75),62,-20); closeup(p,TG,24,god=GOD)
lb(p,62,32,'tip on the dot~punta sul pallino~Spitze auf den Punkt',*TG([GTIP])[0]); big(p,*TG([(-12,22)])[0],'8',6,'#fff'); big(p,*TG([(12,22)])[0],'9',6,'#fff'); big(p,*TG([(0,8)])[0],'13',5,'#fff'); lb(p,17,-13,'10 ×')
# ======== the steps: one square picture for each line
B={}
def cotton(p,x0,y0,x1,y1,c=COT): return shp(p,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,.3,'#b9ae97')
def sheet(p,c,st='#b9ae97'): return shp(p,[(p.x/10,-p.y/10),(p.x/10+p.w/10,-p.y/10),(p.x/10+p.w/10,-p.y/10-p.w/10),(p.x/10,-p.y/10-p.w/10)],c,.3,st)
# ---- the test bodice
p=V(0,2,64); cotton(p,-32,-30,32,34)
for k,x,y in((4,-30,-22),(1,-6,14),(2,-6,-2),(3,17,17),(5,-6,-26),(6,14,-22)): piece(p,k,x,y,PAP,sw=.4)
foot(p,'cheap cotton~cotone economico~billige Baumwolle')
q=TV(); dmap(q,'f',top=True,c=COT,strap=False); foot(q,'no foam, straps or zip~niente gommapiuma,|spalline, cerniera~ohne Schaum,|Träger, Reißverschluss')
r=TV(); dmap(r,'b',top=True,c=COT,strap=False)
for y in(10.6,12.6,14.6,16.6,18.6): pin(r,21,-y,0,.9)
r(li(D(M([(272,108),(284,120)])),RED,r.u*.9)+li(D(M([(284,108),(272,120)])),RED,r.u*.9)); foot(r,'pin it closed, mark it~chiudi con spilli, segna~zustecken, markieren',27.8,-11.4)
B['test']=[p,q,r]
# ---- cutting
p=V(0,0,64); shp(p,[(-30,-24),(26,-24),(26,26),(-30,26)],NI,.4); shp(p,[(-30,-24),(14,-24),(14,26),(-30,26)],WR,.4)
ar(p,(24,14),(19,23),(10,15)); lb(p,-14,0,'fold~piega~Stoffbruch',-30,0); foot(p,'nice side inside~dritto all’interno~schöne Seite innen')
def onfold(p,k,x0,y0=-36,c=PAP):
    "a piece lying with its fold edge on the fold along the bottom, its left end at x0; returns its right end"
    v=PC[k]; F=v['fold']; lo=min(y for _,y in v['pts'])
    pts=[(x0+(y-lo),y0+(F-x)) for x,y in v['pts']]; shp(p,pts,c,.4)
    xs=[a for a,_ in pts]; ys2=[b for _,b in pts]; big(p,(min(xs)+max(xs))/2,(y0+max(ys2))/2-1.6,str(k),6,'#7c1220'); return max(xs)
q=V(0,0,104); shp(q,[(-52,-36),(52,-36),(52,52),(-52,52)],WR,.4); ln(q,[(-52,-36),(52,-36)],EDGE,1.6)
x=-49
for k in(7,3,2,1): x=onfold(q,k,x)+1.5
for k,x in((8,-26),(12,-5),(9,8),(10,28)): shp(q,mv(PC[k]['pts'],x,-18),'#fffdf6',.3,PALE); big(q,x+PC[k]['w']/2,4,str(k),6,PALE)
foot(q,'1, 2, 3 and 7 on the fold~1, 2, 3 e 7 sulla piega~1, 2, 3 und 7 am Bruch',30,-36)
r=V(0,0,64); sheet(r,WR); ln(r,[(-32,-32),(-32,32)],EDGE,1.6)
piece(r,8,-9.5,-24,PAP,lab=False); big(r,-3.6,-14,'8',7,'#7c1220'); grain(r,1,6,22); [pin(r,x,y,a) for x,y,a in((-5,20,10),(6,-13,-10),(-6,-15,20),(5,19,-20))]
ar(r,(-27,-10),(-27,10)); foot(r,'arrow parallel to the fold~freccia parallela|alla piega~Pfeil parallel zum Bruch',-.6,12)
t=V(9,12,32); sheet(t,WR); piece(t,4,0,0,PAP)
sc(t,17.4,11.4,-34,1.05); dot(t,9.6,20,k=1); lb(t,2,24,'dot~pallino~Punkt',9.2,20.4); foot(t,'cut on the paper edge~taglia sul bordo|della carta~an der Papierkante|schneiden')
B['cut']=[p,q,r,t]
# ---- foam
p=V(10,0,50)(FO); sheet(p,FOAM,FOAME); p(re(p.x,p.y,p.w,p.w,'url(#fo)')); piece(p,'a',0,4,PAP,lab=False); piece(p,'b',0,-16,PAP,lab=False)
big(p,10,9,'a',7,'#7a5b00'); big(p,10,-12,'b',7,'#7a5b00'); foot(p,'foam, 3 mm~gommapiuma, 3 mm~Schaumstoff, 3 mm')
q=V(20,6,46)(FO); sheet(q,FOAM,FOAME); q(re(q.x,q.y,q.w,q.w,'url(#fo)')); ln(q,mv(full('a'),0,0),INK,.5); shp(q,mv(mir(PC['a']['pts'],20),0,0),PAP,.4); ln(q,[(20,0),(20,5.5)],EDGE,.6,'stroke-dasharray="6 4"')
big(q,30,6,'a',7,'#7a5b00'); pen(q,1.5,6.4,25,1.1); ar(q,(12,22),(20,27),(28,21)); foot(q,'draw, flip at the fold, draw~disegna,|gira sulla piega, disegna~zeichnen, am Bruch|umdrehen, zeichnen',20,2)
r=V(20,2,46)(FO); foam(r,mv(full('a'),0,6)); foam(r,mv(full('b'),0,-12)); sc(r,29,-9,200,.8); big(r,20,11,'a',7,'#7a5b00'); big(r,20,-8,'b',7,'#7a5b00'); foot(r,'cut on the line~taglia sulla linea~auf der Linie schneiden')
B['foam']=[p,q,r]
# ---- interfacing
VD=lambda p,pts:shp(p,pts,VL,.4,'#8a8178')(pa(D(pts,True),'url(#vd)'))
B0='<defs><pattern id="vd" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="1.3" fill="#b9ae97"/><circle cx="7" cy="7" r="1.3" fill="#b9ae97"/></pattern></defs>'
p=V(0,0,50)(B0); VD(p,[(-6,-20),(-3,-20),(-3,20),(-6,20)]); VD(p,[(3,-20),(6,-20),(6,20),(3,20)]); lb(p,-14,0,'40 cm',-6,0); lb(p,15,20,'3 cm',4.5,19); foot(p,'2 strips~2 strisce~2 Streifen')
q=V(6,8,52)(B0); piece(q,6,-12,6,WR,lab=False); VD(q,[(-12,27),(-10.7,6),(-7.7,6),(-9,27)])
piece(q,12,8,-17,WR,lab=False,dots=False); VD(q,mv([(2.75,50),(1.85,36.5),(1.56,31),(4.56,31),(4.85,36.5),(5.75,50)],8,-17))
big(q,-3,14,'6',8,'#7c1220'); big(q,14,4,'12',8,'#7c1220'); foot(q,'on the two zip edges~sui due lati della cerniera~an beiden|Reißverschlusskanten',-10,16)
r=V(0,0,30)(B0); sheet(r,WR); VD(r,[(-4,-15),(2,-15),(2,15),(-4,15)]); iron(r,-1,5,0,1); clock(r,9,10,2.2); lb(r,9,5.4,'10 s')
foot(r,'press, lift, move on~premi, alza, sposta~drücken, heben, weiter')
B['iface']=[p,q,r]
# ---- the machine
def dial2(L=2.5,W=0,tens=True):
    g=controls(L,W,0); y=ly(L)
    p=Pan(0,0,200)(inset(84,8,108,80,lx(y)+0,y-44,118,g),inset(8,102,118 if tens else 184,86,14,234,150 if tens else 200,g)); n_=lambda v:(('%g'%v).replace('.5','½'))
    s_=108/118; p.ring(84+62*s_,8+44*s_,13); k2=(118/150) if tens else 184/200; p.ring(8+(60+28*W-14)*k2,102+(256-234)*k2,9.5)
    p.lab(42,64,f'length {n_(L)}~lunghezza {n_(L)}~Länge {n_(L)}'); p.lab(66 if tens else 100,184,f'width {W}~larghezza {W}~Breite {W}')
    if tens: p(inset(136,102,58,86,96,370,100,'<use href="#F"/>')); p.lab(166,184,'5')
    return p
def plate_top():
    p=V(0,0,9)(re(-60,-60,120,120,'url(#gc)'),re(-22,-45,44,90,'url(#gt)',3,'stroke="#6b7076" stroke-width=".7"'))
    p(pa('M-7-26H-2.4V9H-7ZM2.4-26H7V9H2.4ZM-7-26H7V-20H-7Z','url(#gv)','stroke="#5c6166" stroke-width=".6"'),ci(0,0,1.5,INK,'stroke="#fff" stroke-width=".5"')); return p
tpe=plate_top(); tpe(re(12,-45,6,90,'#c4161f',.5),li('M0 22H12',INK,.7)+li('M0 20V24M12 20V24',INK,.7)); tpe.lab(-4,30,'1.2 cm|my pattern: 1.5~1,2 cm|mio modello: 1,5~1,2 cm|mein Schnitt: 1,5',6,22); tpe.lab(17,-34,'tape~nastro~Klebeband',15,-14)
B['mach']=[EB.B['needle'][2],dial2(),tpe,EB.SEAMBOTH]
# ---- neaten the top pieces first
def shift(pts,d):
    "a line moved d cm to the right of its direction"
    o=[]
    for i,q in enumerate(pts):
        a=pts[max(i-1,0)]; b=pts[min(i+1,len(pts)-1)]; L=math.dist(a,b) or 1; o.append((q[0]+(b[1]-a[1])/L*d,q[1]-(b[0]-a[0])/L*d))
    return o
NX=((3,0,2),(4,13.5,0),(5,35,0),(6,50,0))                      # piece, left, bottom
def tops(p,sw=.4):
    for k,x,y in NX: piece(p,k,x,y,WR,lab=False,sw=sw); big(p,x+PC[k]['w']/2,y+PC[k]['h']/2-2.4,str(k),7,'#7c1220')
    return p
P5=PC[5]['pts']; C5=P5[P5.index((11.6,22.7)):]+[P5[0]]
ZE={3:[[(3.8,0),(0,12.2)]],4:[[(3.1,0),(0,23)],[(16.4,12.5),(18.2,0)]],5:[[(2,0),(0,20.6)],C5[:-1]],6:[[(1.3,0),(0,21)],[(13.7,20.6),(12.6,0)]]}
q=V(31.5,9,66); tops(q)
for k,x,y in NX:
    for e in ZE[k]: zigz(q,mv([(a+(.6 if a<PC[k]['w']/2 else -.6),b) for a,b in e],x,y),.4,.8,w=.5)
foot(q,'where two pieces meet~dove due pezzi si uniscono~wo zwei Teile sich treffen')
r=V(31.5,9,66); tops(r)
for k,e in ((4,[(0,23),(4.7,24.8),(7.3,28.4)]),(5,[(0,20.6),(11.6,22.7)]),(6,[(0,21),(13.7,20.6)])):
    x,y=next((x,y) for kk,x,y in NX if kk==k); sew(r,mv(shift(e,.9),x,y),w=.7)
foot(r,'straight line, 8 mm|my pattern: 1 cm~linea dritta, 8 mm|mio modello: 1 cm~gerade Linie, 8 mm|mein Schnitt: 1 cm',52,20)
B['neat']=[dial2(2,3,False),q,r]
# ---- joining the foam
JL=[(x,1.6*math.sin(x/9)) for x in range(-16,17,2)]
def ab(p): big(p,-8,5.4,'a',6,'#7a5b00'); return big(p,-8,-7.4,'b',6,'#7a5b00')
p=V(20,4,48)(FO); foam(p,mv(full('a'),0,7)); foam(p,mv(full('b'),0,-9)); ar(p,(31,17),(31,10)); ar(p,(31,-5),(31,2)); big(p,20,15,'a',7,'#7a5b00'); big(p,20,-4,'b',7,'#7a5b00')
foot(p,'edge to edge, no overlap~bordo contro bordo,|senza sovrapporre~Kante an Kante,|ohne Überlappung')
q=V(0,0,30)(FO); foam(q,[(-16,0)]+JL+[(16,15),(-16,15)]); foam(q,JL+[(16,-15),(-16,-15)]); zigz(q,JL,1.1,.8,w=.55); ab(q); foot(q,'widest zigzag~zigzag più largo~breitester Zickzack')
r=V(0,0,30)(FO); foam(r,[(-16,0)]+JL+[(16,15),(-16,15)]); foam(r,JL+[(16,-15),(-16,-15)])
shp(r,[(x,y+1.2) for x,y in JL]+[(x,y-1.2) for x,y in JL[::-1]],'#fffdf6',.3,'#8a8178'); sew(r,[(x,y+.8) for x,y in JL],w=.55); sew(r,[(x,y-.8) for x,y in JL],w=.55); ab(r); foot(r,'tape on top,|sewn on both sides~nastro sopra,|cucito ai due lati~Band drauf,|an beiden Seiten genäht')
B['fjoin']=[p,q,r]
# ---- the fabric cup
C1,C2=full(1),full(2); EG=sorted((x,y) for x,y in C2 if y>8.9)
def cup(p,dx=0,dy=0,top=WR,bot=NI): shp(p,mv(C2,dx,dy),bot,.45); shp(p,mv(C1,dx,dy+8.6),top,.45); return p
p=V(20,9,46); cup(p); [pin(p,x,10+.8*math.sin(x/6.4),90,.9) for x in(5,12,20,28,35)]; foot(p,'nice sides together~dritto contro dritto~schöne Seiten aufeinander'); big(p,20,3,'2',7,'#fff'); big(p,6.5,16,'1',7,'#7c1220')
q=V(20,9,46); cup(q); sew(q,[(x,y-1.1) for x,y in EG][1:-1],w=.8); snips(q,EG,.8,2.4); big(q,20,3,'2',7,'#fff'); big(q,6.5,16,'1',7,'#7c1220'); foot(q,'1.2 cm, then small snips|my pattern: 1.5 cm~1,2 cm, poi taglietti|mio modello: 1,5~1,2 cm, dann kleine Knipse|mein Schnitt: 1,5 cm')
r=V(0,2,40); r(el(0,40,150,95,'#e9d9b8','stroke="#9c7a45" stroke-width="3"')); shp(r,[(-13,3),(-9,9),(0,11.6),(9,9),(13,3),(7,0),(0,-1),(-7,0)],NI,.45); ln(r,[(-12.6,3.6),(-6,3.2),(0,2.6),(6,3.2),(12.6,3.6)],EDGE,.5); big(r,-3,5.2,'1',4.6,'#fff'); big(r,-5,-.1,'2',3.6,'#fff')
iron(r,5,1,-30,.9); foot(r,'over something round~sopra una forma tonda~über etwas Rundem')
B['fcup']=[p,q,r]
# ---- fabric on foam
def cupfoam(p,up=0,pins=False,st=False):
    foam(p,mv(full('b'),.2,0)); foam(p,mv(full('a'),0,8.2)); shp(p,mv(C2,0,up),NI,.45); shp(p,mv(C1,0,8.6+up),NI,.45)
    if pins: [pin(p,x,y,a,.8) for x,y,a in((1.4,5,0),(38,5,0),(4,20,60),(36,20,-60),(20,.8,90),(12,22,30))]
    if st: sew(p,sc_(mv(C1,0,8.6),.965,(20,15)),w=.6); sew(p,sc_(C2,.95,(20,5.5)),w=.6)
    big(p,27,3+up,'2',6,'#fff'); big(p,7,13.5+up,'1',6,'#fff')
    if up: big(p,20,.6,'b',4.4,'#7a5b00')
    return p
p=V(20,9,46)(FO); cupfoam(p,4.6); ar(p,(20,30),(20,26)); foot(p,'fabric cup on the foam cup~coppa di stoffa|sulla gommapiuma~Stoffkörbchen auf|das Schaumkörbchen')
q=V(20,9,46)(FO); cupfoam(q,pins=True); foot(q,'pin all round~appunta tutto intorno~rundherum feststecken')
r=V(20,9,46)(FO); cupfoam(r,st=True); foot(r,'8 mm from the edge~a 8 mm dal bordo~8 mm vom Rand')
B['layer']=[p,q,r]
# ---- front bodice
F3=full(3); F4=align(PC[4]['pts'],(18.2,0),(16.4,12.5),(19.2,0),(23,12.2),flip=True)
p=V(19,9,46); shp(p,F3,NI,.45); shp(p,F4,WR,.45); [pin(p,x,y,-72,.9) for x,y in((20.2,3),(21.4,7),(22.4,10.5))]; big(p,11.5,4,'3',8,'#fff'); big(p,32,11,'4',8,'#7c1220'); foot(p,'the 13 cm edges|my pattern: 8.9 cm~i lati di 13 cm|mio modello: 8,9~die 13-cm-Kanten|mein Schnitt: 8,9 cm',21.4,7)
def hole(p): [shp(p,M(FRONT[k]),'var(--pic)',.3,PALE,'stroke-dasharray="6 6"') for k in('1','2')]; return p
q=TV(); dmap(q,'f',hl={'3','4'},top=True,strap=False); hole(q); sew(q,M([(232,194),(240,154)]),w=.8); sew(q,M([(188,194),(180,154)]),w=.8); foot(q,'4 + 3 + 4')
r=TV(); dmap(r,'f',hl={'3','4'},top=True,strap=False,c=WR); hole(r); iron(r,24.6,-17.6,-20,.5); lb(r,21,-3.6,'the hole is for the cup~il buco è per la coppa~das Loch ist für|das Körbchen',21,-11.6); foot(r,'press open~apri col ferro~auseinanderbügeln')
B['front']=[p,q,r]
# ---- setting the cup in
CUPLINE=M(parse('M150 112Q152 146 180 152Q210 138 240 152Q268 146 270 112'))
def cupin(p,up=0,c=NI,cups=WR):
    dmap(p,'f',hl={'3','4'},top=True,strap=False,c=c,skip={'1','2'})
    for k in('2','1'): shp(p,mv(M(FRONT[k]),0,up),cups,.45)
    return nlab(p,'f',{'1','2'},cups,dy=up)
p=TV(); cupin(p,3.6); ar(p,(29.6,-3),(29.6,-7)); dot(p,21,-10.2,RED); dot(p,21,-14,RED); foot(p,'middle on middle~centro su centro~Mitte auf Mitte')
q=TV(); cupin(q)
for t_ in(.08,.22,.36,.5,.64,.78,.92): x,y=CUPLINE[int(t_*(len(CUPLINE)-1))]; pin(q,x,y-.2,90,.7)
foot(q,'pin every 2 cm~uno spillo ogni 2 cm~alle 2 cm eine Nadel')
r=TV(); cupin(r); sew(r,mv(CUPLINE,0,.35),w=.8); foot(r,'slowly, bodice on top~piano, corpetto sopra~langsam, Oberteil oben')
t=TV(); cupin(t,0,NI,NI); iron(t,25,-18,0,.5); ar(t,(30,-14.6),(30,-18.6)); foot(t,'press down~stira verso il basso~nach unten bügeln')
B['setcup']=[p,q,r,t]
# ---- the back
p=V(21,-15.4,32); dmap(p,'b',hl={'5'},top=True,strap=False)
for b0,b1,fl in(((27.2,-19.6),(28.4,-10.4),False),((14.8,-19.6),(13.6,-10.4),True)):
    q4=align(PC[4]['pts'],(3.1,0),(0,23),b0,b1,fl); shp(p,q4,NI,.45); xs=[a for a,_ in q4]; ys2=[b for _,b in q4]; fs=nfs(p,'4','b'); big(p,(min(xs)+max(xs))/2+(-.6 if fl else .6),(min(ys2)+max(ys2))/2-1-.6*fs/5,'4',fs,'#fff')
[sew(p,M(s_),w=.8) for s_ in([(284,104),(272,196)],[(136,104),(148,196)])]; foot(p,'5 to 4 at the sides~5 al 4 sui fianchi~5 an 4 an den Seiten',27.35,-18.5)
q=TV(); dmap(q,'b',hl={'5','6'},top=True,strap=False); [sew(q,M(s_),w=.8) for s_ in([(256,90),(254,196)],[(164,90),(166,196)])]; foot(q,'6 to 5~6 al 5~6 an 5',25.43,-18)
r=TV(); dmap(r,'b',hl={'5','6'},top=True,strap=False,gap=3); foot(r,'open for the zip~aperto per la cerniera~offen für den|Reißverschluss',21,-14)
B['sewback']=[p,q,r]
# ---- skirt edges
L8,R8=PC[8]['pts'][0:3],PC[8]['pts'][::-1][0:3]
q=V(9.5,22,62); piece(q,8,0,0,WR,lab=False); zigz(q,[(x+.6,y) for x,y in L8],.4,.8,w=.55); zigz(q,[(x-.6,y) for x,y in R8],.4,.8,w=.55); big(q,9.5,22,'8',9,'#7c1220'); foot(q,'all 11 panels~tutti gli 11 teli~alle 11 Bahnen')
r=V(19,16,46); piece(r,13,0,0,WR,lab=False); zigz(r,[(18.4,36),(.6,5.4)],.4,.8,w=.55); zigz(r,[(19.6,36),(37.4,5.4)],.4,.8,w=.55); big(r,19,13,'13',9,'#7c1220'); foot(r,'all 10 godets~tutti i 10 gheroni~alle 10 Keile')
B['skedge']=[dial2(2,3,False),q,r]
# ---- skirt panels
p=V(53,22,110); x1=order(p,0,0,.55,4.2); foot(p,'12 = back, 7 = front~12 = dietro, 7 = davanti~12 = hinten, 7 = vorn')
q=V(-6,32,36); closeup(q,seam=False,right=False); L=LP(); shp(q,mv(L,.5,-.5),WR,.45); sew(q,[(-1.2,50),(-1.2,36.5)],w=.8); dot(q,-1.2,36.5,RED); big(q,-12,40,'8 + 9',5.6,'#7c1220')
foot(q,'stop with the needle|in the dot~fermati con l’ago|nel pallino~mit der Nadel|im Punkt stoppen',-1.2,36.5)
k=V(-1.2,37.8,15); closeup(k,seam=False,right=False); shp(k,mv(LP(),.5,-.5),WR,.45); sew(k,[(-1.2,50),(-1.2,36.5)],w=.8)
ln(k,[(-.55,36.5),(-.55,39.4)],RED,.55); [ln(k,[(-.85,y),(-.25,y)],RED,.35) for y in(37.45,38.4,39.35)]; dot(k,-1.2,36.5,RED)
ar(k,(1.1,36.6),(1.1,40)); lb(k,4.2,42.6,'3 stitches back~3 punti indietro~3 Stiche zurück',-.5,39)
ln(k,[(-2,33.4),(-.4,35)],RED,.6); ln(k,[(-2,35),(-.4,33.4)],RED,.6); lb(k,-6,33.6,'never below~mai sotto~nie darunter',-1.6,34.2)
big(k,-5.6,41.2,'8 + 9',5,'#7c1220'); foot(k,'lock the seam~ferma la cucitura~Naht sichern')
r=V(0,28,40); closeup(r); pn(r,-9,40); foot(r,'open below the dot~aperto sotto il pallino~unter dem Punkt offen',0,30)
B['skjoin']=[p,q,k,r]
# ---- godets
GV=lambda:V(0,25,54)
p=GV(); closeup(p,god=GOD,gc='none'); shp(p,GOD,'none',.4,EDGE,'stroke-dasharray="8 6"'); G2=mv(sc_(GOD,.55,GTIP),17,-2); shp(p,G2,NI2,.4); ar(p,(17,10),(6,14)); pn(p,-12,42,(17,19.4),fs=5.6)
foot(p,'a godet goes in each gap~in ogni apertura|va un gherone~in jede Lücke|kommt ein Keil')
q=GV(); closeup(q,god=GF,gc=WR2); pn(q,-9,40.5,(-16,24),WR2,5.6); [pin(q,GL[0]*t+1.4,GTIP[1]+(GL[1]-GTIP[1])*t,60,.8) for t in(.3,.6,.9)]
foot(q,'tip on the dot, face down~punta sul pallino,|a faccia in giù~Spitze auf den Punkt,|Vorderseite unten',*GTIP)
r=GV(); closeup(r,god=GF,gc=WR2); sew(r,along(GTIP,GL,-.8),w=.8); dot(r,*GTIP,RED); pn(r,-9,40.5,(-16,24),WR2,5.6)
foot(r,'needle in the dot~ago nel pallino~Nadel in den Punkt',*GTIP)
GS=along(GTIP,GL,-.8); u=((GS[1][0]-GS[0][0])/37,(GS[1][1]-GS[0][1])/37); at=lambda d,o=0:(GS[0][0]+u[0]*d-u[1]*o,GS[0][1]+u[1]*d+u[0]*o)
t=V(-2.6,30,20); closeup(t,god=GF,gc=WR2); sew(t,[at(4.2),at(30)],w=.7); ln(t,[at(.2),at(3.4)],RED,.6); dot(t,*GTIP,RED)
ar(t,at(.6,1.3),at(3.6,1.3)); ar(t,at(3.6,-1.3),at(.6,-1.3)); lb(t,-6,31.4,'3 forwards, 3 back~3 avanti, 3 indietro~3 vor, 3 zurück',*at(2,-1.6))
lb(t,3.4,38.8,'never above~mai sopra~nie darüber',.2,37.6); big(t,-4.2,38.4,'8',5,'#fff'); big(t,4.6,32.6,'9',5,'#fff'); big(t,-9,26.6,'13',4.6,'#7c1220'); foot(t,'then down to the hem~poi giù fino all’orlo~dann bis zum Saum')
B['god1']=[p,q,r,t]
p=GV(); closeup(p,god=GOD); sew(p,along(GTIP,GR,.8),w=.8); pn(p,-12,42,(0,18),fs=5.6); foot(p,'other side, dot to hem~altro lato,|dal pallino all’orlo~andere Seite,|Punkt bis Saum')
q=V(0,32,24); closeup(q,god=GOD); ok(q,7,41); pn(q,-7.4,27.6,fs=5.6); big(q,2.8,26.6,'13',4,'#fff'); foot(q,'tip lies flat~punta piatta~Spitze liegt flach',0,35.7)
r=MV(52,21,-24); dmap(r,'f',hl={'13'},cold='#ece3f1',strap=False); foot(r,'10 godets in all~10 gheroni in tutto~10 Keile insgesamt')
B['god2']=[p,q,r]
# ---- waist
p=MV(52,21,-24); dmap(p,'f',hl={'7','8','9','13'},c=WR,strap=False,cold=NI,skip=TOPK)
for k in('3','4R','4L','2','1'): shp(p,mv(M(FRONT[k]),0,4),NI,.45)
nlab(p,'f',TOPK,NI,dy=4)
ar(p,(36,-4),(36,-11)); foot(p,'top into the skirt~corpetto nella gonna~Oberteil in den Rock')
q=MV(52,21,-24); dmap(q,'f',strap=False)
for x in(232,188,272,148): dot(q,*mp(x,196),RED)
lb(q,33,-12,'3/4 = 7/8',*mp(232,196)); lb(q,35,-29,'side = 9/10~fianco = 9/10~Seite = 9/10',*mp(272,196)); foot(q,'back: 5/6 = 10/11~dietro: 5/6 = 10/11~hinten: 5/6 = 10/11')
r=MV(52,21,-24); dmap(r,'f',strap=False); sew(r,M([(148,194),(272,194)]),w=.9); ar(r,(36,-23),(36,-19)); foot(r,'sew, then press up~cuci, poi stira in su~nähen,|dann nach oben bügeln')
B['waist']=[p,q,r]
# ---- hem
p=MV(54,21,-21); hanger(p,6); dmap(p,'f'); clock(p,36,-12,2.6); lb(p,36,-17.6,'1 day~1 giorno~1 Tag')
q=MV(52,21,-24); dmap(q,'f'); ln(q,[(-4,-49.4),(46,-49.4)],INK,.8); ruler(q,41.5,-38.6,10.8)
for x,y in((178,452),(214,452),(250,452),(300,444),(340,432),(120,444),(80,432)): pin(q,*mp(x,y),0,.8)
lb(q,21,-30,'same height all round~stessa altezza intorno~rundherum gleich hoch')
HEMPQ=[p,q]

# ---- zip
def zipper(p,x,y0,y1,k=1):
    for s_ in(-1,1):
        X=x+s_*2.4*k; shp(p,[(X-1.2*k,y0),(X+1.2*k,y0),(X+1.2*k,y1),(X-1.2*k,y1)],'#cbb8dc',.3,'#6c4a8a')
        ln(p,[(X-s_*.9*k,y0),(X-s_*.9*k,y1)],'#6c4a8a',1.1*k,f'stroke-dasharray="{f_(p.u*.5)} {f_(p.u*.5)}"')
    return p
p=V(0,0,30); sheet(p,'#fffdf6'); zipper(p,0,13,-13,1.6); iron(p,-3.8,-3,25,.8); foot(p,'cool iron, from the back~ferro tiepido, dal retro~lauwarm bügeln,|von hinten')
def zedge(p): shp(p,[(-15,-15),(1,-15),(1,15),(-15,15)],NI,.4); ln(p,[(-15,0),(1,0)],EDGE,.5); big(p,-9,3.6,'6',6,'#fff'); big(p,-8,-5.6,'12',5.2,'#fff'); shp(p,[(1,-15),(-2,-15),(-2,13),(1,13)],'#cbb8dc',.3,'#6c4a8a'); ln(p,[(-.4,13),(-.4,-15)],'#6c4a8a',1.2,'stroke-dasharray="1 1"'); return p
q=V(0,0,30); zedge(q); [pin(q,-1,y,0,.9) for y in(8,0,-8)]; ln(q,[(-15,13.6),(1,13.6)],RED,.5,'stroke-dasharray="3 2"'); lb(q,-2.4,10.4,'2 mm under|the top line~2 mm sotto|la linea in alto~2 mm unter|der oberen Linie',-.4,13.2); lb(q,8,-3,'1.2 cm|my pattern: 1.5~1,2 cm|mio modello: 1,5~1,2 cm|mein Schnitt: 1,5',-.4,-3); foot(q,'face down,|teeth on the line~a faccia in giù,|denti sulla linea~Vorderseite unten,|Zähne auf der Linie')
r=V(0,0,30); zedge(r); sew(r,[(-.9,13),(-.9,-15)],w=.6); ar(r,(5,8),(5,-6)); foot(r,'zipper foot,|close to the teeth~piedino cerniere,|vicino ai denti~Reißverschlussfuß,|nah an den Zähnen')
t=MV(52,21,-24); dmap(t,'b',zip_=262,strap=False); sew(t,M([(210,268),(210,456)]),w=.8); ok(t,35,-6); foot(t,'close the seam below~chiudi la cucitura sotto~Naht darunter schließen')
B['zip']=[p,q,r,t]
# ---- straps: one 4 cm bias strip folded in four
def lay(p,pts,c=NI,w=.9): d=D(pts); return p(li(d,EDGE,w*1.7*p.u,'stroke-linejoin="round" stroke-linecap="round"')+li(d,c,w*p.u,'stroke-linejoin="round" stroke-linecap="round"'))
def band(p,y0,y1,c=NI,x0=-15,x1=15): return shp(p,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,.35)
p=V(0,0,30); band(p,3,9,WR); ln(p,[(-15,6),(15,6)],EDGE,.45,'stroke-dasharray="3 2"'); lb(p,9,11.3,'4 cm',9,9); lb(p,-8,11.3,'crease~piega~Bruch',-4,6)
lay(p,[(-12,-6),(-.9,-6),(0,-4.8),(.9,-6),(12,-6)],WR); lb(p,0,-9.2,'end view~visto di lato~von der Seite'); foot(p,'press, then open~stira, poi riapri~bügeln, wieder öffnen')
q=V(0,0,30); band(q,4.5,6,NI); band(q,6,7.5,NI); ln(q,[(-15,6),(15,6)],EDGE,.6); ar(q,(12,11),(12,7.8)); ar(q,(12,1),(12,4.2))
lay(q,[(-.6,-4.2),(-6,-4.2),(-6,-6),(6,-6),(6,-4.2),(.6,-4.2)],NI); lb(q,0,-9.2,'end view~visto di lato~von der Seite'); foot(q,'edges to the crease~bordi fino alla piega~Kanten bis zum Bruch')
r=V(0,0,30); band(r,5.2,6.8,NI); lb(r,9,10,'1 cm',9,6.8); X=lambda x,y:(x*9-4.5,y*3.2-5.2)
lay(r,[X(.1,.4),X(1,.4),X(1,.66),X(0,.66),X(0,0),X(1,0),X(1,.26),X(.1,.26)],NI,.75); lb(r,0,-8.4,'end view~visto di lato~von der Seite'); foot(r,'4 layers, 1 cm wide~4 strati, larga 1 cm~4 Lagen, 1 cm breit')
t=V(0,0,30); band(t,4,7,NI); sew(t,[(-15,6.5),(15,6.5)],w=.55); lb(t,-7,10.4,'1 to 2 mm~1 o 2 mm~1 bis 2 mm',-7,6.5)
band(t,-5,-2,NI); sew(t,[(-15,-2.5),(15,-2.5)],w=.55); big(t,0,-9.6,'× 2',6); foot(t,'sew the open side~cuci il lato aperto~offene Seite nähen')
B['straps']=[p,q,r,t]
# ---- the straps go on pointing down
def strap(p,a,b,c=NI2): d=D([a,b]); return p(li(d,EDGE,p.u*1.6)+li(d,c,p.u*.95))
p=TV(); dmap(p,'f',top=True,strap=False)
for x in(158,262): strap(p,*M([(x,68),(x+(3 if x<210 else -3),150)])); pin(p,*mp(x,84),0,.6)
foot(p,'pointing down,|1 cm past the edge~in giù,|1 cm oltre il bordo~nach unten,|1 cm über die Kante',*mp(262,74))
q=V(0,3,30); band(q,-12,8,NI); shp(q,[(-6.6,9),(-4.8,9),(-4.8,-12),(-6.6,-12)],NI2,.35); sew(q,[(-8,7.2),(-3.4,7.2)],w=.6); sew(q,[(-8,6.8),(-3.4,6.8)],w=.4)
lb(q,6,3.6,'8 mm|my pattern: 1 cm~8 mm|mio modello: 1 cm~8 mm|mein Schnitt: 1 cm',-3.6,7); lb(q,4,12.6,'1 cm past the edge~1 cm oltre il bordo~1 cm über die Kante',-4.8,8.6); lb(q,-10,-4,'strap~spallina~Träger',-5.7,-4)
foot(q,'across,|forwards and back~di traverso,|avanti e indietro~quer,|vor und zurück')
r=MV(52,21,-24); dmap(r,'b',zip_=262)
for x in(158,262): pin(r,*mp(x,98),90,.8)
foot(r,'pin at the back~appunta dietro~hinten feststecken')
t=TV(); dmap(t,'b',top=True,strap=False)
for x in(158,262): strap(t,*M([(x,82),(x+(3 if x<210 else -3),150)])); pin(t,*mp(x,98),0,.6)
foot(t,'pointing down,|the rest cut off~in giù,|il resto tagliato~nach unten,|Rest abgeschnitten',*mp(158,86))
B['strapon']=[p,q,r,t]
# ---- the top edge: a 3 cm bias strip, sewn on and turned all the way inside
p=V(0,0,22); band(p,3,6,NI,-11,3); band(p,3.5,6.5,WR,-11,3); sew(p,[(2.5,2.4),(2.5,7.2)],w=.6); lb(p,7,9,'5 mm',2.5,6.5); lb(p,-4,9,'nice sides together~dritto contro dritto~schöne Seiten aufeinander')
band(p,-5,-2,WR,-11,11); shp(p,[(-.5,-5),(0,-5),(0,-2),(-.5,-2)],WR2,.3); shp(p,[(0,-5),(.5,-5),(.5,-2),(0,-2)],WR2,.3); ln(p,[(0,-5),(0,-2)],RED,.5); iron(p,7.6,-3.5,-90,.45)
foot(p,'5 mm, then|press open~5 mm, poi|apri col ferro~5 mm, dann|auseinanderbügeln')
q=V(0,0,22); band(q,2.6,5,WR,-11,11); band(q,2,2.6,NI,-11,11); iron(q,6.4,2.2,0,.45); lb(q,-6,8,'6 mm',-6,2.3)
lay(q,[(4.2,-3.6),(7,-3.6),(7,-4.6),(-7,-4.6)],WR); lb(q,0,-7,'end view~visto di lato~von der Seite'); foot(q,'one edge to the wrong side~un bordo sul rovescio~eine Kante nach links')
def edge(p,y0=8,strip=True,pins=False):
    band(p,-12,y0,NI); shp(p,[(-6.6,y0+1),(-5,y0+1),(-5,-12),(-6.6,-12)],NI2,.35)
    if strip: band(p,y0-2.4,y0,WR); band(p,y0-3,y0-2.4,NI)
    if pins: [pin(p,x,y0-1.2,90,.75) for x in(-11,-2,3,8,13)]
    return p
r=V(0,3,30); edge(r,pins=True); lb(r,7,13,'raw edges level~bordi pari~Kanten bündig',10,8); lb(r,-10.6,-1.4,'strap~spallina~Träger',-5.8,-1.4)
foot(r,'nice sides together,|over the strap~dritto contro dritto,|sopra la spallina~schöne Seiten aufeinander,|über dem Träger')
def zend(p,folded=True):
    band(p,-12,8,NI,-15,1); shp(p,[(-2.2,-12),(1,-12),(1,6.6),(-2.2,6.6)],'#cbb8dc',.3,'#6c4a8a'); ln(p,[(-.5,6.3),(-.5,-12)],'#6c4a8a',1.2,'stroke-dasharray="1 1"')
    band(p,5.6,8,WR,-15,-1.6 if folded else .5); band(p,5,5.6,NI,-15,-1.6 if folded else .5)
    if folded: shp(p,[(-1.6,5.6),(-.5,5.6),(-.5,8),(-1.6,8)],NI,.4); ln(p,[(-.5,5.6),(-.5,8)],EDGE,.8)
    big(p,-6.2,2.4,'6',7,'#fff'); return p
t=V(-2.5,5.4,13); zend(t); lb(t,-5,10.6,'fold on the teeth~piega sui denti~Bruch auf den Zähnen',-.5,7.2); lb(t,1.6,2.6,'zip~cerniera~Reißverschluss',-.5,3.6)
foot(t,'1 cm folded back~1 cm piegato indietro~1 cm zurückgefaltet')
B['edge1']=[p,q,r,t]
p=V(0,3,30); edge(p); sew(p,[(-15,6.6),(15,6.6)],w=.7); lb(p,7,13,'1.2 cm|my pattern: 1.5~1,2 cm|mio modello: 1,5~1,2 cm|mein Schnitt: 1,5',10,6.6)
foot(p,'all along, slowly~tutto il bordo, piano~die ganze Kante, langsam')
SC=[(x,1+.022*x*x) for x in range(-15,16)]
q=V(0,0,30); shp(q,[(-15,-15)]+[(x,y+.6) for x,y in SC]+[(15,-15)],NI,.35); shp(q,[(x,y+.6) for x,y in SC]+[(x,y-2.2) for x,y in SC[::-1]],WR,.35)
sew(q,SC,w=.6); snips(q,[(x,y+.6) for x,y in SC[::-1]],.45,2); sc(q,10,8.8,-150,.8); lb(q,-6,11,'6 mm',-4,1.9); lb(q,-2,-4,'foam: next to|the stitches~gommapiuma:|vicino ai punti~Schaum: direkt|an den Stichen',0,.4)
foot(q,'trim, then|snip the curve~rifila, poi|taglia la curva~zurückschneiden,|Kurve einknipsen')
r=V(0,0,30); band(r,-15,0,NI); shp(r,[(-15,0),(15,0),(15,5),(-15,5)],NI,.35); ln(r,[(-15,0),(15,0)],EDGE,.7); shp(r,[(-15,0),(15,0),(15,3),(-15,3)],'none',.3,EDGE,'stroke-dasharray="2 1.5"')
sew(r,[(-15,.9),(9,.9)],w=.55); ar(r,(-11,-4),(-11,3.6)); lb(r,-2,10,'2 mm from the seam~2 mm dalla cucitura~2 mm neben der Naht',2,.9); lb(r,8,-7,'stop 3 cm before the end~fermati 3 cm prima~3 cm vorher aufhören',9,.9)
foot(r,'allowance under the strip~margine sotto la striscia~Zugabe unter dem Streifen')
B['edge2']=[p,q,r]
p=V(1.6,-.4,15.5); S0=(1.1,3.6)
lay(p,[(0,-9),(0,2.9),(.2,3.7),(.75,3.95),S0],NI,1.05)
lay(p,[S0,(.75,2.8),(.75,1)],NI,.5); lay(p,[S0,(1.35,2.8),(1.35,1)],NI2,.5)
lay(p,[S0,(2.3,3.3),(2.6,2.6),(2.6,-.5),(1.95,-.5),(1.95,2.1)],NI2,.8); sew(p,[(-.9,.2),(3.5,.2)],w=.5)
lb(p,-3.6,6.2,'outside~fuori~außen'); lb(p,6.4,6.2,'inside~dentro~innen'); lb(p,-3.8,-3,'top~corpetto~Oberteil',0,-3); lb(p,6.4,-3,'strip~striscia~Streifen',2.6,-1)
lb(p,6.4,2.6,'seam~cucitura~Naht',S0[0]+.1,S0[1]); foot(p,'cut open: the strip is|all inside~in sezione: la striscia|è tutta dentro~aufgeschnitten: der Streifen|ist ganz innen')
q=V(0,3,30); band(q,-12,8,WR); band(q,6.2,8,NI); ln(q,[(-15,6.2),(15,6.2)],EDGE,.6); shp(q,[(-6.6,8),(-5,8),(-5,18),(-6.6,18)],NI2,.35); sew(q,[(-15,6.55),(15,6.55)],w=.55)
[pin(q,x,5,90,.75) for x in(-11,-1,5,12)]; lb(q,6,-4,'inside~dentro~innen'); foot(q,'from the inside,|near the fold~dal rovescio,|vicino alla piega~von innen,|nah am Bruch')
r=V(-2.2,4.6,11.5); band(r,-12,8,WR,-15,-2.2); shp(r,[(-2.2,-12),(1,-12),(1,8),(-2.2,8)],'#cbb8dc',.3,'#6c4a8a'); ln(r,[(.4,8),(.4,-12)],'#6c4a8a',1.2,'stroke-dasharray="1 1"')
band(r,6.2,8,NI,-15,-1.2); ln(r,[(-1.2,6.2),(-1.2,8)],EDGE,.8)
for y in(6.5,7.1,7.7): ln(r,[(-1.7,y),(-.5,y+.35)],RED,.55)
lb(r,-5.4,3.2,'inside~dentro~innen'); lb(r,1.2,9.5,'zip tape~nastro cerniera~Reißverschlussband',.5,4.6); foot(r,'by hand, small stitches~a mano, punti piccoli~von Hand, kleine Stiche',-1.1,7.1)
B['edge3']=[p,q,r]
# ---- the hem, step by step
r=V(0,0,30); sheet(r,WR); [pin(r,x,7,90,.8) for x in(-11,-3,5,13)]; lb(r,-4,12,'pins~spilli~Nadeln',-3,7.6)
shp(r,[(-15,-5),(15,-5),(15,-15),(-15,-15)],'#fff',0,'none','fill-opacity=".45"'); ln(r,[(-15,-5),(15,-5)],'#fff',.9,'stroke-dasharray="4 2"')
ar(r,(-11,1),(-11,6.4)); ar(r,(-11,1),(-11,-4.4)); lb(r,-5.6,1,'4 cm',-11,1); sc(r,10,-5,-90,.85); lb(r,4,-1.4,'chalk line~linea di gesso~Kreidelinie',4,-5)
foot(r,'cut on the line~taglia sulla linea~auf der Linie schneiden')
B['hem']=HEMPQ+[r]
a=V(0,0,30); shp(a,[(-15,15),(15,15),(15,-3),(-15,-3)],WR,.4); zigz(a,[(-15,-2.4),(15,-2.4)],.4,.8,w=.55); lb(a,-5,6,'inside of the dress~rovescio del vestito~Innenseite des Kleids'); lb(a,5,-6.4,'cut edge~bordo tagliato~Schnittkante',5,-3)
foot(a,'zigzag, one layer~zigzag, uno strato~Zickzack, eine Lage')
b=V(1.6,1,22); lay(b,[(-2,14),(-2,-3.6),(-1.6,-4.6),(-.6,-5),(.4,-4.6),(.8,-3.6),(.8,4)],WR,1.05); zigz(b,[(.8,4.6),(.8,3.4)],.25,.4,w=.4)
ar(b,(3.6,-.5),(3.6,3.9)); ar(b,(3.6,-.5),(3.6,-4.7)); lb(b,7,-.5,'4 cm',3.8,-.5)
lb(b,-6.4,10.4,'outside~fuori~außen'); lb(b,8,10.4,'inside~dentro~innen'); lb(b,8,6.4,'zigzag',.9,4.2)
lb(b,-5.8,2.2,'fold = bottom|of the dress~piega = fondo|del vestito~Bruch = unterer|Rand des Kleids',-.6,-5)
foot(b,'seen from the side, cut~visto di lato, in sezione~von der Seite, im Schnitt')
def hemband(p):
    shp(p,[(-15,15),(15,15),(15,-7.5),(-15,-7.5)],WR,.4); shp(p,[(-15,4.5),(15,4.5),(15,-7.5),(-15,-7.5)],WR2,.4); ln(p,[(-15,-7.5),(15,-7.5)],EDGE,.9)
    zigz(p,[(-15,3.9),(15,3.9)],.4,.8,w=.55); return p
c=V(0,0,30); hemband(c); ruler(c,-12,4.5,12,1.2,5); lb(c,-5.6,9.6,'4 cm',-10.6,4.2); [pin(c,x,-1.6,90,.9) for x in(-1,7)]; iron(c,11.6,8.6,0,.42)
lb(c,1.6,-4.6,'fold~piega~Bruch',3.4,-7.5); lb(c,3,11.6,'pins across~spilli di traverso~Nadeln quer',7,1.2)
foot(c,'check, pin, press~controlla, appunta, stira~prüfen, stecken, bügeln')
d=V(0,0,30); hemband(d); sew(d,[(-15,2.6),(15,2.6)],w=.6); lb(d,4,9.6,'5 mm below the zigzag~5 mm sotto lo zigzag~5 mm unter dem Zickzack',6,2.6)
ar(d,(-11,-2.4),(-11,2.1)); ar(d,(-11,-2.4),(-11,-7.1)); lb(d,-5,-2.4,'3.5 cm~3,5 cm~3,5 cm',-10.8,-2.4)
foot(d,'from the inside, all round~dal rovescio, tutto intorno~von innen, rundherum')
B['hem2']=[a,b,c,d]
def card_svg():
    "the small picture on the homepage card"
    p=Pic(0,-40,840,'',520); pretty(p); pretty(p,lambda q:mv(q,42,0),'b'); return p.out().replace('var(--pic)','none',1)
if __name__=='__main__':
    import dress_text as C
    for s in C.S:
        if s['kind']=='board': assert len(B[s['id']])==len(s['lines']),(s['id'],len(B[s['id']]),len(s['lines']))
        elif s['kind'] in('step','parts','cover'): assert s['pic'] in PD_,s['pic']
    print(sum(len(v) for v in B.values()),'pictures')
