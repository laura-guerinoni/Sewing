"""Pictures of the dress guide, drawn from the real pattern pieces: one square picture for each step in dress_text.py."""
import math
import draft
from draft import GOD,SIDE,SA
import boards as EB
from boards import *
NI,NI2,WR,WR2,EDGE='#40708f','#335c78','#bcd4e3','#a4c2d4','#1f3b4d'     # nice side, wrong side, outline
PAP,TAPE,VL='#fffaf0','#f0c437','#f4f0e6'
Q=draft.draft(38); cf,sf,sb,cb=(Q[k] for k in('cf','sf','sb','cb')); cR,sL,sR,bL,bR,kR=cf['R'],sf['L'],sf['R'],sb['L'],sb['R'],cb['R']
TOPF=cf['top'][0][1]; TOPB=cb['top'][0][1]; ZB=cb['zip']; HY=GOD-SIDE+.15
f=lambda v:f'{v:.0f}' if abs(v)>=100 else f'{v:.1f}'.rstrip('0').rstrip('.')
def V(cx,cy,w): return Pan((cx-w/2)*10,(-cy-w/2)*10,w*10)          # cm; y counts up from the waist
def thin(pts,d=.35):
    o=[pts[0]]
    for a in pts[1:-1]:
        if math.dist(a,o[-1])>=d: o.append(a)
    return o+[pts[-1]]
def D(pts,close=False): return 'M'+'L'.join(f'{f(x*10)} {f(-y*10)}' for x,y in pts)+('Z' if close else '')
def ef(E,y): return E.f(y) if y>=E.g else E.f(E.g)+(E.g-y)*E.fl/SIDE   # an edge, straight below the dot
def poly(k,t=0,r=0,h=0,l=0): e=Q[k]['edges']; return thin(draft.cutline([(e[0][0],t),(e[1][0],r),(e[2][0],h),(e[3][0],l)]))
def rot(pts,a,at=(0,0)): c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); return [(at[0]+x*c-y*s_,at[1]+x*s_+y*c) for x,y in pts]
def mv(pts,dx,dy): return [(x+dx,y+dy) for x,y in pts]
def mir(pts): return [(-x,y) for x,y in pts]
def shp(p,pts,c=NI,sw=.5,st=EDGE,x=''): return p(pa(D(pts,True),c,f'stroke="{st}" stroke-width="{f(sw*p.u)}" stroke-linejoin="round" {x}'))
def ln(p,pts,c=EDGE,w=.45,x=''): return p(li(D(pts),c,w*p.u,x))
def sew(p,pts,c=RED,w=1.15,dash=(3,1.5)): d=D(pts); return p(li(d,'#fff',w*1.9*p.u)+li(d,c,w*p.u,f'stroke-dasharray="{f(dash[0]*p.u)} {f(dash[1]*p.u+w*p.u*.6)}"'))
def zigz(p,pts,a=.32,step=.55,c=RED,w=.7):
    L=0; o=[]; i=0
    for u,v in zip(pts,pts[1:]):
        d=math.dist(u,v); n=(-(v[1]-u[1])/d,(v[0]-u[0])/d) if d else (0,0)
        while L<=d and d: t=L/d; o.append((u[0]+(v[0]-u[0])*t+n[0]*(a if i%2 else -a),u[1]+(v[1]-u[1])*t+n[1]*(a if i%2 else -a))); i+=1; L+=step
        L-=d
    d=D(o); return p(li(d,'#fff',w*2*p.u)+li(d,c,w*p.u))
def pin(p,x,y,a=0,k=1):
    L=6*p.u*k/10; c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); q=[(x-L*c,y-L*s_),(x+L*c,y+L*s_)]
    return p(li(D(q),'#fff',p.u*1.1*k)+li(D(q),'#5c6166',p.u*.6*k)+ci(q[1][0]*10,-q[1][1]*10,p.u*1.25*k,TAPE,f'stroke="#7a5b00" stroke-width="{f(p.u*.3)}"'))
def dot(p,x,y,c=RED,k=1): return p(ci(x*10,-y*10,p.u*1.35*k,c,f'stroke="#fff" stroke-width="{f(p.u*.5)}"'))
def tag(p,x,y,n,a=-6): w=(6.2 if len(str(n))<2 else 8)*p.u; h=6.2*p.u; return p(f'<g transform="translate({f(x*10)} {f(-y*10)}) rotate({a})">{re(-w/2,-h/2,w,h,"#fff6d8",.6*p.u,"stroke=%s#8a6d1f%s stroke-width=%s%s%s"%(chr(34),chr(34),chr(34),f(p.u*.35),chr(34)))}<text y="{f(2*p.u)}" text-anchor="middle" font-size="{f(5.4*p.u)}" class="l" fill="{INK}">{n}</text></g>')
def ar(p,*q):
    if len(q)==2: return p.arr(D(q))
    a,b,c=q; return p.arr(f'M{f(a[0]*10)} {f(-a[1]*10)}Q{f(b[0]*10)} {f(-b[1]*10)} {f(c[0]*10)} {f(-c[1]*10)}')
def lb(p,x,y,t,tx=None,ty=None):
    "a label; it moves aside when it would touch the step number in the corner"
    q=t.split('~'); L=q[min(LN,len(q)-1)].split('|'); u=p.u; w=max(sum(.33 if c in "iljtf.,'|I 1" else .82 if c in 'mwMW' else .58 for c in l) for l in L)*4.2*u+3*u; h=(len(L)*4.9+1.7)*u; X,Y=x*10,-y*10; X=min(max(X,p.x+w/2+1.4*u),p.x+p.w-w/2-1.4*u)
    if hasattr(p,'badge') and X-w/2<p.x+13.8*u and Y-h/2<p.y+13.8*u:
        if 14.4*u+w<60.6*u: X=p.x+14.4*u+w/2
        else: Y=p.y+14.6*u+h/2
    return p.lab(X if hasattr(p,'badge') else x*10,Y,t if hasattr(p,'badge') else q[min(LN,len(q)-1)],*((tx*10,-ty*10) if tx is not None else ()))
def rg(p,x,y,r): return p.ring(x*10,-y*10,r*10)
def ok(p,x,y,yes=True): return p.ok(x*10,-y*10,5.2*p.u,yes)
def sc(p,x,y,a=0,k=1): return p(scis(x*10,-y*10,a,k*p.w/250))
def fg(p,x,y,a=0,k=1): return p.fing(x*10,-y*10,a,k*p.w/240)
def tri(at,a,t=0,s_=0,h=0): c=thin(draft.cutline([(Q['go']['edges'][0][0],s_),(Q['go']['edges'][1][0],h),(Q['go']['edges'][2][0],s_)])); return rot(c,a,at)
def iron(p,x,y,a=0,k=1):
    "an iron from above; its tip is at x, y and points up"
    return p(f'<g transform="translate({f(x*10)} {f(-y*10)}) rotate({a}) scale({p.w/250*k:.2f})">'+pa('M0 0Q32 34 34 92Q34 104 22 104H-22Q-34 104-34 92Q-32 34 0 0Z','url(#gs)','stroke="#4c5156" stroke-width="2"')+pa('M0 16Q22 42 24 86Q24 94 16 94H-16Q-24 94-24 86Q-22 42 0 16Z','#c4161f','stroke="#7c1220" stroke-width="1.5"')+re(-7,40,14,46,'#2b2d30',7)+'</g>')
def side_iron(p,x,y,k=1):
    "an iron from the side, standing on its sole; the sole's middle is at x, y"
    return p(f'<g transform="translate({f(x*10)} {f(-y*10)}) scale({p.w/200*k:.2f})">'+pa('M-52 0Q-44-26-8-28H40Q50-28 50-18V0Z','#c4161f','stroke="#7c1220" stroke-width="1.5"')+re(-54,-3,106,7,'url(#gs)',2,'stroke="#4c5156" stroke-width="1.2"')+pa('M-14-28Q-14-52 14-52H38Q48-52 48-42V-28H38V-42H12Q-2-42-2-28Z','#2b2d30')+'</g>')
def steam(p,x,y,k=1): g=''.join(li(f'M{i*14} 0Q{i*14-7}-9 {i*14}-18T{i*14}-36','#8d9298',3) for i in(-1,0,1)); return p(f'<g transform="translate({f(x*10)} {f(-y*10)}) scale({p.w/250*k:.2f})">{g}</g>')
def curve(E,y0,y1,n=40): return [(ef(E,y0+(y1-y0)*i/n),y0+(y1-y0)*i/n) for i in range(n+1)]
# ---- pieces sewn together, seen flat. q: how far the gap below the red dots opens
class Asm:
    def __init__(s,q=.25): s.q=q
    def g(s,y): return s.q*max(0,GOD-y)
    def f1(s,y): return ef(cR,y)
    def f2(s,y): return s.f1(y)+s.g(y)
    def f3(s,y): return s.f2(y)+ef(sR,y)-ef(sL,y)
    def f4(s,y): return s.f3(y)+s.g(y)/2
    def b1(s,y): return ef(kR,y)
    def b2(s,y): return s.b1(y)+s.g(y)
    def b3(s,y): return s.b2(y)+ef(bR,y)-ef(bL,y)
    def b4(s,y): return s.b3(y)+s.g(y)/2
    def m(s,k,pts):
        if k in('cf','cb','fcf','fcb'): return pts
        if k in('sf','fsf'): return [(s.f2(y)+x-ef(sL,y),y) for x,y in pts]
        return [(s.b2(y)+x-ef(bL,y),y) for x,y in pts]
def ys(a,b,n=40): return [a+(b-a)*i/n for i in range(n+1)]
def full(half): return half+mir(half)[::-1]
def fullpoly(k,t=0,r=0,h=0): q=[a for a in poly(k,t,r,h,0) if a[0]>.02]; b=Q[k]['stitch']; return full(q)
def gore(A,a,b,n=6):
    "the triangle between two edges a(y) and b(y)"
    y1=HY; w=b(y1)-a(y1); arc=[(a(y1)+w*i/n,y1-(1-(2*i/n-1)**2)*w*.09) for i in range(n+1)]; return [(a(GOD),GOD)]+arc
def dress(p,A=None,view='f',c=NI,t=0,h=0,only=None,T=lambda q:q,tri=True,seams=True,hl=None):
    "front or back of the dress. t, h: what still sticks out at the top and at the hem. hl: colour of the triangles"
    A=A or Asm(); c2={NI:NI2,WR:WR2}.get(c,c); c3=hl or c2; F=view=='f'; e=(A.f1,A.f2,A.f3,A.f4) if F else (A.b1,A.b2,A.b3,A.b4); m,s_=('cf','sf') if F else ('cb','sb')
    for sg in((1,-1) if only is None else (only,)):
        G=lambda q:T([(sg*x,y) for x,y in q])
        if tri: shp(p,G(gore(A,e[0],e[1])),c3); half=gore(A,e[2],lambda y:e[2](y)+A.g(y)); lim=half; lim=[(min(x,e[3](HY)+.0*y) if y<GOD else x,y) for x,y in half]; shp(p,G(lim),c3)
        shp(p,G(A.m(s_,poly(s_,t,0,h,0))),c)
    if only is None: shp(p,T(fullpoly(m,t,0,h)),c)
    else: shp(p,T([(only*x,y) for x,y in poly(m,t,0,h,0)]),c)
    if not F and only is None: ln(p,T([(0,TOPB),(0,HY-.4)]))
    return p
def straps(p,view='f',T=lambda q:q,A=None,up=13,c=NI,hook=False):
    A=A or Asm(); e,y=(A.f1,cR.top) if view=='f' else (A.b1,kR.top)
    for sg in(1,-1):
        q=[(sg*(e(y)-.5),y-.6),(sg*(e(y)+.5),y-.6),(sg*(e(y)-.6),y+up),(sg*(e(y)-1.6),y+up)]; shp(p,T(q),c)
    return p
def strips(p,A,view='f',only=(1,-1),tr=False,T=lambda q:q,y1=None):
    "the pressed-open seam edges on the wrong side"
    e=[(A.f1,A.f2,cR.top),(A.f3,A.f4,sR.top)] if view=='f' else [(A.b1,A.b2,kR.top),(A.b3,A.b4,bR.top)]
    for sg in only:
        for i,(a,b,top) in enumerate(e):
            Y=ys(top+(1.2 if i==0 else 1.5),GOD if y1 is None else y1); G=lambda q:T([(sg*x,y) for x,y in q])
            for d in(-1.5,1.5): shp(p,G([(a(y),y) for y in Y]+[(a(y)+d,y) for y in Y[::-1]]),'#d9e8f1',.35)
            ln(p,G([(a(y),y) for y in Y]),RED,.6)
    return p
# overlays: a piece lying face down on its neighbour, edges together
def on_front(pts,A,sg=1): return [(sg*(A.f1(y)-(x-ef(sL,y))),y) for x,y in pts]       # side front on centre front
def on_back(pts,A): return [(A.b1(y)-(x-ef(bL,y)),y) for x,y in pts]                    # side back on centre back
def zipper(p,x,y0,y1,face=False,slider=None,tape=True,k=1):
    if tape: shp(p,[(x-1.5*k,y0+1.5),(x+1.5*k,y0+1.5),(x+1.5*k,y1-1),(x-1.5*k,y1-1)],'#efe6da',.35,'#8a7a66')
    ln(p,[(x,y0),(x,y1)],'#5c6166',2.6*k); ln(p,[(x,y0),(x,y1)],'#d9dcdf',1.1*k,f'stroke-dasharray="{f(p.u*.8)} {f(p.u*1.1)}"')
    ys_=y0 if slider is None else slider; r=p.u/10
    return p(re((x-1.6*r)*10,-(ys_+1.4*r)*10,3.2*r*10,3.4*r*10,'url(#gs)',.7*p.u,f'stroke="#4c5156" stroke-width="{f(p.u*.35)}"')+re((x-.7*r)*10,-(ys_-1.6*r)*10,1.4*r*10,4.4*r*10,'url(#gs)',.6*p.u,f'stroke="#4c5156" stroke-width="{f(p.u*.35)}"'))
def ruler(p,x,y,L,vert=True,step=1,nums=5):
    w=3*p.u/10*2; pts=[(x,y),(x+w,y),(x+w,y-L),(x,y-L)] if vert else [(x,y),(x+L,y),(x+L,y-w),(x,y-w)]; shp(p,pts,TAPE,.35,'#7a5b00'); i=0
    while i*step<=L: 
        t=(w*.55 if i%nums==0 else w*.3); ln(p,[(x,y-i*step),(x+t,y-i*step)] if vert else [(x+i*step,y),(x+i*step,y-t)],INK,.35); i+=1
    return p
def notch(p,x,y,d): return ln(p,[(x,y),(x+d,y)],INK,.8)
# ---- a dress form
def body(p,T=lambda q:q,back=False):
    R=[(0,45),(4.2,45),(4.4,41),(6,38.6),(11,37),(16.5,35.2),(18,32.5),(17,29),(15.6,25),(15.8,18),(14.6,11),(12.6,4),(12.3,0),(13.6,-5),(16.2,-11),(17.4,-17),(17.4,-24),(0,-24)]
    q=[R[0]]
    for i in range(1,len(R)-2):
        a,b,c,d=R[i-1],R[i],R[i+1],R[min(i+2,len(R)-1)]
        q+=[tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in(0,1)) for t in(0,.2,.4,.6,.8)]
    q+=[R[-2],R[-1]]; shp(p,T(full(q)),'#efdcc6',.5,'#8a6d4f'); s_=T([(0,41),(0,-24)]); ln(p,s_,'#b99b7c',.3)
    a,b=T([(-1.2,-24)])[0],T([(1.2,-40)])[0]; p(re(a[0]*10,-a[1]*10,(b[0]-a[0])*10,(a[1]-b[1])*10,'#94643b')); return p
def tape_round(p,y,w,sag=1.6):
    d=lambda o:f'M{f(-w*10)} {f(-y*10+o)}Q0 {f(-(y-2*sag)*10+o)} {f(w*10)} {f(-y*10+o)}'
    z=lambda c,w,e='':pa(d(0),'none',f'stroke="{c}" stroke-width="{f(w)}" {e}'); p(z('#7a5b00',p.u*3.9)+z(TAPE,p.u*3.3)+z(INK,p.u*1.8,f'stroke-dasharray="{f(p.u*.3)} {f(p.u*1.7)}"'))
    return p
WX=lambda q:[(x*(.68 if y>GOD else .68+.0*(GOD-y)),y) for x,y in q]     # the dress as it looks when worn, seen from the front
def worn(p,view='f',t=0,h=0,tr=True,straps_=True,c=NI):
    A=Asm(.18); body(p); 
    e,y=(A.f1,cR.top) if view=='f' else (A.b1,kR.top)
    if straps_:
        for sg in(1,-1): ln(p,[(sg*e(y)*.68,y-1),(sg*(e(y)*.68+.6),37.4 if view=='f' else 37.6)],EDGE,2.3); ln(p,[(sg*e(y)*.68,y-1),(sg*(e(y)*.68+.6),37.4 if view=='f' else 37.6)],c,1.6)
    return dress(p,A,view,c,t,h,T=WX,tri=tr)
B={}
def sheet(p,x,y,w,h,c=PAP): return shp(p,[(x,y),(x+w,y),(x+w,y-h),(x,y-h)],c,.4,'#8a8178')
def big(p,x,y,t,fs=8,c=INK,an='middle'): return p(f'<text x="{f(x*10)}" y="{f(-y*10)}" text-anchor="{an}" font-size="{f(fs*p.u)}" class="l" fill="{c}">{t}</text>')
# ---- measuring
def ms(y,w,t,cy=8,ww=50): p=body(V(0,cy,ww)); tape_round(p,y,w); return lb(p,0,y-9 if y>-10 else y+11,t)
B['meas']=[ms(18,16.1,'bust~petto~Brust',14),ms(1.6,12.6,'waist~vita~Taille',4),ms(-17,17.7,'hip~fianchi~Hüfte',-4)]
# ---- printing
p=V(0,0,20); sheet(p,-5,8,10,14.1); shp(p,[(-5,8),(-1.2,8),(-1.2,5.6),(-5,5.6)],RED,.3); big(p,-3.1,6.3,'PDF',4.4,'#fff'); big(p,0,-.8,'38',13,'#7c1220'); lb(p,0,-8.2,'your size~la tua taglia~deine Größe',0,-1.4)
q=V(0,0,20); shp(q,[(-8,7),(8,7),(8,-7.5),(-8,-7.5)],'#fffdfb',.4,'#8a8178')
for i,(a,b) in enumerate((('A4',1),('100 %',1),(('fit to page~adatta alla pagina~an Seite anpassen').split('~')[LN],0))): big(q,-6.6,3.6-i*4.4,a,5.4 if len(a)<7 else (4.3 if len(a)<13 else 3.7),INK,'start'); ok(q,5.9,4.2-i*4.4,b)
r=V(2.5,-2.5,9.5); sheet(r,-1.6,1.6,11,12); shp(r,[(0,0),(5,0),(5,-5),(0,-5)],'none',.7); big(r,2.5,-2.9,'5 × 5 cm',5.4); ruler(r,0,-5.05,5.6,False,.5,2); lb(r,2.8,-6.9,'0 – 5 cm',5,-5.2)
t=V(0,0,24); shp(t,[(-9,3),(9,3),(9,-5),(-9,-5)],'#4c5156',.4); shp(t,[(-6,9),(6,9),(6,3),(-6,3)],PAP,.4,'#8a8178'); shp(t,[(-7,-1),(7,-1),(8.4,-9),(-8.4,-9)],PAP,.4,'#8a8178'); ln(t,[(-3,-9),(-1,-3)],INK,.5); ln(t,[(3,-9),(3.6,-1.5)],INK,.5,'stroke-dasharray="14 8"'); ar(t,(9.8,-3),(9.8,-10)); B['print']=[p,q,r,t]
# ---- joining the sheets
def cell(p,c,r,x,y,w=18.6,h=27.3): sheet(p,x,y,w,h); big(p,x+w/2,y-h/2-.035*7*p.u,'ABC'[r]+str(c+1),7,'#b01722')
p=V(48,-42,104)
for r_ in range(3):
    for c in range(5): cell(p,c,r_,c*19.6-1,-r_*28.6)
q=V(10,-14,40); sheet(q,-1.2,1.2,21,29.7); shp(q,[(0,0),(18.6,0),(18.6,-27.3),(0,-27.3)],'none',.35,'#666'); big(q,1.6,-5,'A1',7.5,'#b01722','start'); shp(q,[(18.6,1.2),(19.8,1.2),(19.8,-28.5),(-1.2,-28.5),(-1.2,-27.3),(18.6,-27.3)],'#eaa9a0',.2,'none'); sc(q,18.6,-13,-90,1); ar(q,(16,-29.6),(6,-29.6))
def rb(p,x,y): return shp(p,[(x-.5,y),(x,y+.5),(x+.5,y),(x,y-.5)],RED,.2,'none')
r=V(18.6,-14,30); sheet(r,17.4,1.2,21,30); shp(r,[(18.6,0),(37.2,0),(37.2,-27.3),(18.6,-27.3)],'none',.35,'#666'); sheet(r,-1.2,1.2,19.8,30); big(r,14.4,-3.6,'A1',7,'#b01722','start'); big(r,20,-3.6,'A2',7,'#b01722','start'); W_=[(4+i*1.5,-22+i*.9+math.sin(i/3)*1.5) for i in range(20)]; ln(r,W_,INK,.9); rb(r,18.6,-13.65); rg(r,18.6,-13.65,2.4); ar(r,(9,-10),(15,-10)); 
t=V(18.6,-28,60)
for r_ in(0,1):
    for c in range(3): cell(t,c,r_,-9+c*18.6,-r_*27.3-1)
for x in(9.6,28.2): 
    for y in(-9,-20,-36,-47): shp(t,[(x-3,y),(x+3,y),(x+3,y-1.8),(x-3,y-1.8)],'#f3e3a6',.25,'#b79f4a','opacity=".9"')
for x in(1,19,37): shp(t,[(x-1,-25.3),(x+1,-25.3),(x+1,-31.3),(x-1,-31.3)],'#f3e3a6',.25,'#b79f4a','opacity=".9"')
B['glue']=[p,q,r,t]
# ---- paper pieces
def paper(p,k,pts=None,T=lambda q:q,net=True,c=PAP,w=.8):
    shp(p,T(thin(Q[k]['cut'])),c,w,INK)
    if net and Q[k]['stitch']:
        for q,a in Q[k]['edges']:
            if a: ln(p,T(thin(q)),INK,.35,f'stroke-dasharray="{f(p.u*1.6)} {f(p.u*1.6)}"')
    return p
p=V(-4,9,38); sheet(p,-30,40,60,70,'#fffdfb'); paper(p,'sf'); 
i=min(range(len(sf['cut'])),key=lambda i:math.dist(sf['cut'][i],(-13.9,-4))); sc(p,-14.3,-3,-96,.9); ar(p,(-20,20),(-19.6,8)); lb(p,-3,1,'cut here~taglia qui~hier schneiden',-14.4,2); 
q=V(0,0,112)
for k,x,y,a in(('cf',-52,16,0),('sf',-19,16,0),('sb',4,16,0),('cb',9,16,0),('go',38,38,0),('st',46,3,0),('fcf',-49,-64,0),('fsf',-17,-64,0),('fsb',7,-60,0),('fcb',17,-60,0)):
    paper(q,k,T=lambda z,x=x,y=y,a=a:mv(rot(z,a),x,y),net=False,w=.5); X=thin(Q[k]['cut']); cx=(min(a_ for a_,_ in X)+max(a_ for a_,_ in X))/2; cy=(min(b for _,b in X)+max(b for _,b in X))/2; z=6 if k!='st' else 4.6; big(q,cx+x,cy+y-.035*z*q.u-(4 if k=='go' else 0),Q[k]['no'],z)
r=V(cR.f(GOD),GOD,14); paper(r,'cf'); dot(r,cR.f(GOD),GOD); r(ci(cR.f(GOD)*10,-GOD*10,3.2,'#2a1518')); ln(r,[(cR.f(GOD),GOD),(cR.f(GOD)-3.6,GOD+4.6)],'#5c6166',1.1); r(ci((cR.f(GOD)-3.6)*10,-(GOD+4.6)*10,r.u*2,TAPE,f'stroke="#7a5b00" stroke-width="{f(r.u*.3)}"')); lb(r,cR.f(GOD)-2.2,GOD-4.6,'hole in the dot~foro nel punto~Loch im Punkt',cR.f(GOD),GOD); B['paper']=[p,q,r]
def longer(gap,cutit=False):
    p=V(3,-4,56); T0=lambda z:z; X=thin(Q['cf']['cut'],.2); a=[q for q in X if q[1]>=-9]; b=[q for q in X if q[1]<-9]
    x1=[q[0] for q in X if abs(q[1]+9)<.6 and q[0]>1][0]
    top=[q for q in X if q[1]>=-9 and q[0]>.02]; up_=[(0,TOPF+1.5)]+top+[(x1,-9),(0,-9)]; lo=[(0,-9),(x1,-9)]+[q for q in X if q[1]<-9]
    if gap>0: shp(p,[(-2,-6),(x1+2,-6),(x1+2,-12-gap),(-2,-12-gap)],'#f6dcd5',.4,'#a5685d')
    if gap<0: shp(p,up_,PAP,.7,INK); shp(p,mv(lo,0,-gap),PAP,.7,INK,'fill-opacity=".9"'); ln(p,[(0,-9),(x1,-9)],INK,.5,'stroke-dasharray="14 10"')
    else: shp(p,up_,PAP,.7,INK); shp(p,mv(lo,0,-gap),PAP,.7,INK)
    big(p,3.6,6,'1',8); return p,x1
p,x1=longer(0); ln(p,[(0,-8.6),(x1,-8.6)],INK,.5); sc(p,x1-2,-9,180,1); q,_=longer(5); ar(q,(x1+7,-12),(x1+7,-20)); lb(q,x1+9,-4,'same gap on|1, 2, 3 and 4~stessa misura|su 1, 2, 3 e 4~gleich viel bei|1, 2, 3 und 4',x1+1,-11); r,_=longer(-4); ar(r,(x1+7,-22),(x1+7,-13)); B['long']=[p,q,r]
# ---- fabric
p=Pan(0,0,200)(re(44,24,112,150,'#fffdfb',10,'stroke="#5c6166" stroke-width="2.5"'),re(44,24,112,26,'#d9dcdf',10),ci(100,112,44,'#8d9298','stroke="#4c5156" stroke-width="3"'),ci(100,112,35,'#e6f1f7'),pa('M67 118Q84 104 100 116T133 114Q134 146 100 147Q70 146 67 118Z',NI),ci(62,37,5,'#c4161f'),re(120,32,26,9,'#4c5156',3)); p.turn(100,112,24,200,-20)
q=V(0,0,40); shp(q,[(-22,12),(14,12),(14,-14),(-22,-14)],NI,.4); ln(q,[(-18,6),(-12,3),(-15,-2)],NI2,1); iron(q,4,2,90,1.1); steam(q,-10,6); ar(q,(-6,-9),(8,-9))
r=V(0,0,44); shp(r,[(-19,0),(15,0),(15,-15),(-19,-15)],NI,.4); shp(r,[(-19,0),(15,0),(17,14),(-17,14)],WR,.4); ln(r,[(-19,0),(15,0)],RED,1.4); ar(r,(16,10),(24,-1),(16.4,-11)); lb(r,-1,8,'wrong side~rovescio~linke Seite'); lb(r,-2,-8,'nice side~dritto~schöne Seite'); lb(r,-2,-18.6,'fold in half~piega a metà~zur Hälfte falten')
t=V(0,0,44); shp(t,[(-19,9),(17,9),(17,-10),(-19,-10)],NI,.4); shp(t,[(-19,10),(17,10),(17,-9),(-19,-9)],WR,.4); ln(t,[(-19,-9.6),(17,-9.6)],'#fff',1.2,'stroke-dasharray="9 9"'); ln(t,[(-19,10),(17,10)],RED,1.4); lb(t,-1,15.5,'fold~piega~Stoffbruch',2,10); lb(t,-1,-16.4,'woven edges~cimose~Webkanten',2,-9.4); B['fold']=[p,q,r,t]
# ---- the cutting plan
import pack
PL,FL=pack.fabric(Q)
def lay(p,x0=0,names=True,op=1):
    "the plan on its side: the fold at the bottom. cm, y up"
    G=lambda a:(a[1],a[0]); shp(p,[(0,0),(FL+1,0),(FL+1,70),(0,70)],WR,.3); ln(p,[(0,0),(FL+1,0)],RED,1.5); ln(p,[(0,69.4),(FL+1,69.4)],'#fff',.9,'stroke-dasharray="16 16"')
    for k,rt,T,*_ in PL:
        b=k.rstrip('0123456789'); shp(p,[G(T(a)) for a in thin(Q[b]['cut'],.8)],PAP,.4,INK)
    for k,rt,T,*_ in PL:
        b=k.rstrip('0123456789'); X=[G(T(a)) for a in Q[b]['cut']]; xs=[a for a,_ in X]; yy=[c for _,c in X]; cx,cy=(min(xs)+max(xs))/2,(min(yy)+max(yy))/2-(1.6 if b=='cf' else 0)
        if b[0]!='f': L=min(9,(max(xs)-min(xs))*.3); d=D([(cx+3-0,cy),(cx+3+L,cy)]); p(li(d,INK,p.u*.4)); 
        if b[0]!='f': 
            for e,s_ in((cx+3+L,-1),(cx+3,1)): ln(p,[(e+s_*1.2,cy+.9),(e,cy),(e+s_*1.2,cy-.9)],INK,.4)
        if names: big(p,cx-(4 if b[0]!='f' else 0),cy-1.7,Q[b]['no'],(5 if b!='st' else 4)*(1 if p.w<1000 else .85))
    return p
class PicF(Pic): pass
D_=D
PN_=lambda x,y,w,label,h=None:Pic(x*10,-y*10,w*10,label,h and h*10)
pl=PN_(-6,91,FL+13,'The cutting plan with all pieces on the folded fabric'); lay(pl); lb(pl,FL/2,-7,'fold~piega~Stoffbruch',FL/2,0); lb(pl,FL/2,77,'the two woven edges~le due cimose~die zwei Webkanten',FL/2,69.6)
# ---- cutting
def onfab(p,k='sf',pins=True):
    c=Q[k]['cut']; shp(p,[(-60,60),(60,60),(60,-60),(-60,-60)],WR,.2); paper(p,k); 
    return p
p=onfab(V(-7,-6,44)); 
for x,y,a in((-11,12,30),(-3,15,-20),(-11,0,20),(-3,-3,-30),(-13,-20,20),(-1,-20,-20)): pin(p,x,y,a)
big(p,-7,2,'2',9)
q=onfab(V(-7,-10,40)); sc(q,2.6,-9,90,1.05); ar(q,(8,-22),(8,-11)); big(q,-8,-4,'2',9); pin(q,-4,-20,-20)
yb=draft.reach(cR.f,0,cR.bust,True); xb=cR.f(yb)
r=V(xb+.6,yb,8.4); shp(r,[(-60,60),(60,60),(60,-60),(-60,-60)],'#e6d2c6',0); shp(r,Q['cf']['cut'],WR,.5); paper(r,'cf',c='none',w=.5); a=cR.pt(yb); tx,ty=cR.tan(yb); n=(ty,-tx); pt=lambda u,v:(a[0]+n[0]*u+tx*v,a[1]+n[1]*u+ty*v); shp(r,[pt(1.5,-.35),pt(.75,0),pt(1.5,.35)],INK,.2); ln(r,[pt(1.6,0),pt(1,0)],RED,1.1); sc(r,pt(1.1,0)[0],pt(1.1,0)[1],180+math.degrees(math.atan2(n[1],n[0]))*-1,.75); lb(r,xb-1.8,yb-2.6,'5 mm',*pt(1.25,0))
t=V(0,-8,84); shp(t,mv(fullpoly('cf',1.5,1.5,2),13,0),WR,.5); ln(t,[(13,TOPF+1.5),(13,-46)],EDGE,.5,'stroke-dasharray="20 16"'); shp(t,mv(Q['cf']['cut'],-26,0),PAP,.6,INK); ln(t,[(-26,TOPF+1.5),(-26,-47)],RED,1.6); sc(t,-26,-4,-90,.7); ok(t,-34,-14,False); ar(t,(-10,6),(-1,6)); big(t,-20.8,6,'1',7); B['cut']=[p,q,r,t]
gx,gy=cR.pt(GOD)
p=V(gx-3,GOD+3,22); shp(p,mv(Q['cf']['cut'],.7,-.7),WR2,.4); shp(p,Q['cf']['cut'],WR,.4); paper(p,'cf'); dot(p,gx,gy); ln(p,[(gx,gy),(gx-4,gy+5.6)],'#5c6166',1); p(ci((gx-4)*10,-(gy+5.6)*10,p.u*1.9,TAPE,f'stroke="#7a5b00" stroke-width="{f(p.u*.3)}"')); fg(p,gx-4.6,gy+6.4,-40,.7)
q=V(gx-1,GOD+2,24); shp(q,mv(Q['cf']['cut'],-1,1.2),WR2,.4); shp(q,Q['cf']['cut'],WR,.4); dot(q,gx,gy); 
q(f'<g transform="translate({f(gx*10+3)} {f(-gy*10-3)}) rotate(38) scale({q.w/240:.2f})">'+pa('M0 0L-7-14H7Z','#fff','stroke="#8d9298"')+re(-7,-60,14,46,'#fff',2,'stroke="#8d9298"')+'</g>'); lb(q,gx-6,gy-5,'chalk dot~punto col gesso~Kreidepunkt',gx,gy)
r=V(0,-8,84)
for k,x,y in(('cf',-34,2),('sf',-2,2),('sb',22,2),('go',36,-10)): 
    if k=='cf': shp(r,mv(fullpoly('cf',1.5,1.5,2),-24,2),WR,.4)
    else: shp(r,mv(thin(Q[k]['cut']),x,y),WR,.4)
for n_,x,y in((1,-24,-4),(2,-9,-4),(3,15,-4),(5,36,-28)): tag(r,x,y,n_)
B['mark']=[p,q,r]
# ---- interfacing
VD=lambda p,pts:shp(p,pts,VL,.4,'#8a8178')(pa(D(pts,True),'url(#vd)'))
B0='<defs><pattern id="vd" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="1.3" fill="#b9ae97"/><circle cx="7" cy="7" r="1.3" fill="#b9ae97"/></pattern></defs>'
def fpts(k,dx=0,dy=0): return mv(fullpoly(k,1.5,1.5,0) if k=='fcf' else thin(Q[k]['cut']),dx,dy)
p=V(0,-1,44)(B0)
for k,x,y in(('fcf',-8,-14),('fsf',17,-11),('fsb',-4,-27),('fcb',5,-27)): VD(p,fpts(k,x,y))
for n_,x,y in((7,-8,6.6),(8,10.2,9),(9,-11,-13.4),(10,10,-12.6)): tag(p,x,y,n_)
q=V(0,20,26)(B0); shp(q,fpts('fcf',0,-3),WR,.5); VD(q,fpts('fcf',1.6,7)); ar(q,(-12,25),(-12,17)); lb(q,.5,28.4,'rough side down~lato ruvido sotto~raue Seite unten',4,26.6); lb(q,0,10,'wrong side~rovescio~linke Seite',0,16)
r=V(0,20,26)(B0); VD(r,fpts('fcf',0,-1)); iron(r,-2,23,0,1.05); r(ci(90,-282,r.u*8,'#fffdfb',f'stroke="{INK}" stroke-width="{f(r.u*.7)}"')+li('M90-282V-312M90-282H108',INK,r.u*.8)); lb(r,9,23.6,'10 s')
t=V(0,20,30)(B0); VD(t,fpts('fcf',0,2)); VD(t,fpts('fsf',3,-9)); ok(t,10,29); lb(t,0,9.6,'let them cool~lascia raffreddare~abkühlen lassen'); B['iface']=[p,q,r,t]
# ---- the machine
def dial2(L=2.5,W=0,tens=True):
    a=inset(8,8,112,84,268,42,140,controls(L,0,0)) if False else ''
    t=lambda s_:s_.split('~')[LN]; g=controls(L,W,0); y=ly(L)
    p=Pan(0,0,200)(inset(84,8,108,80,lx(y)+0,y-44,118,g),inset(8,102,118 if tens else 184,86,14,234,150 if tens else 200,g)); num=lambda v:(('%g'%v).replace('.5','½'))
    s_=108/118; p.ring(84+62*s_,8+44*s_,13); k2=(118/150) if tens else 184/200; p.ring(8+(60+28*W-14)*k2,102+(256-234)*k2,9.5)
    p.lab(42,64,f'length {num(L)}~lunghezza {num(L)}~Länge {num(L)}'); p.lab(66 if tens else 100,184,f'width {W}~larghezza {W}~Breite {W}')
    if tens: p(inset(136,102,58,86,96,370,100,'<use href="#F"/>')); p.lab(166,184,'5')
    return p
def plate_top(nl=True):
    p=V(0,0,9)(re(-60,-60,120,120,'url(#gc)'),re(-22,-45,44,90,'url(#gt)',3,'stroke="#6b7076" stroke-width=".7"')); 
    p(pa('M-7-26H-2.4V9H-7ZM2.4-26H7V9H2.4ZM-7-26H7V-20H-7Z','url(#gv)','stroke="#5c6166" stroke-width=".6"'),ci(0,0,1.5,INK,'stroke="#fff" stroke-width=".5"')); return p
tpe=plate_top(); tpe(re(15,-45,6,90,'#c4161f',.5),li('M0 22H15',INK,.7)+li('M0 20V24M15 20V24',INK,.7)); tpe.lab(-4,32,'1.5 cm~1,5 cm~1,5 cm',7.5,22); tpe.lab(17,-34,'tape~nastro~Klebeband',18,-14)
B['mach']=[EB.B['needle'][2],dial2(),tpe,EB.SEAMBOTH]
# ---- edges
A0=Asm(0); A2=Asm(.25)
q=V(-3,-8,64); shp(q,Q['sf']['cut'],WR,.4)
for pts in(sf['right'],sf['left'][::-1]):
    e=-1.1 if pts is not sf['right'] else 1.1; zigz(q,[(x+e,y) for x,y in thin(pts,.3)],.45,.8,w=.6)
big(q,-7,-2,'2',9); ar(q,(8.6,12),(8.2,-4)); lb(q,-6,-37,'both long sides~i due lati lunghi~beide langen Seiten',2.6,-20)
r=V(0,-15,40); shp(r,tri((0,0),0,0,1.5,2),WR,.4); an=Q['go']['edges'][0][0]
for sg in(1,-1): zigz(r,[(sg*(.9+x),y-.2) for x,y in((0,0),an[1])],.35,.7,w=.6)
big(r,0,-17,'5',9); lb(r,0,2.8,'6 ×')
B['edge']=[dial2(2,3,False),q,r,dial2(2.5,0,False)]
# ---- front
FR=lambda p,sides=(1,-1),A=A0,c=NI,t=1.5,h=2:([shp(p,[(s_*x,y) for x,y in A.m('sf',poly('sf',t,1.5,h,0))],c) for s_ in sides],shp(p,fullpoly('cf',t,1.5,h),c))[1]
ovf=lambda p,s_=1,A=A0,c=WR,**k:shp(p,on_front(thin(Q['sf']['cut']),A,s_),c,**k)
seamf=lambda y0,y1,s_=1,A=A0:[(s_*A.f1(y),y) for y in ys(y0,y1)]
yb2=draft.reach(cR.f,0,cR.bust,True)
def nt(p,s_=1): 
    for y in(yb2,0): notch(p,s_*(A0.f1(y)+1.5),y,-s_*.6*1.3)
p=V(0,-8,80); shp(p,fullpoly('cf',1.5,1.5,2),NI); shp(p,mv(on_front(thin(Q['sf']['cut']),A0),17,0),WR); tag(p,-4,8,1); tag(p,15,8,2); ar(p,(33,-20),(25,-20)); 
for y in(yb2,0): rg(p,A0.f1(y)+1.4,y,2.3); rg(p,A0.f1(y)+18.4,y,2.3)
q=V(1,5,60); shp(q,fullpoly('cf',1.5,1.5,2),NI); ovf(q); nt(q)
for y in(23,yb2,11,4,-3,-10): pin(q,A0.f1(y)-.4,y,180)
dot(q,gx,GOD); lb(q,-14,-19,'red dot~punto rosso~roter Punkt',gx,GOD); ar(q,(15,20),(15,-10))
r=V(3,-4,46); shp(r,fullpoly('cf',1.5,1.5,2),NI); ovf(r); sew(r,seamf(cR.top+1.3,GOD)); dot(r,gx,GOD); lb(r,-6,-22.5,'stop here~fermati qui~hier anhalten',gx,GOD); lb(r,17,8,'1.5 cm~1,5 cm~1,5 cm',A0.f1(4)+.8,4)
t=V(0,-8,80); FR(t,(1,)); ovf(t,-1); sew(t,seamf(cR.top+1.3,GOD,-1)); ln(t,seamf(cR.top,GOD),RED,.8); dot(t,-gx,GOD); dot(t,gx,GOD); tag(t,14,4,2); tag(t,-4,-30,2); tag(t,1.6,24-6,1); B['front']=[p,q,r,t]
# ---- back
kx=kR.f(GOD); ovb=lambda p,dx=0:shp(p,mv(on_back(thin(Q['sb']['cut']),A0),dx,0),WR); BK=lambda p:shp(p,poly('cb',1.5,1.5,2,1.5),NI)
sm=lambda y0,y1:[(A0.b1(y),y) for y in ys(y0,y1)]; dn=[draft.reach(kR.f,0,v,True) for v in(9.5,10.5)]
p=V(6,-12,72); BK(p); ovb(p,18); tag(p,3,-26,4); tag(p,15,-26,3); ar(p,(28,4),(19,4))
for y in dn: notch(p,A0.b1(y)+1.5,y,-1); notch(p,A0.b1(y)+19.5,y,-1)
rg(p,A0.b1(10)+1.2,10,2.6); rg(p,A0.b1(10)+19.2,10,2.6)
q=V(3,-2,50); BK(q); ovb(q); sew(q,sm(kR.top+1.3,GOD)); dot(q,kx,GOD); pin(q,A0.b1(12)-.4,12,180); pin(q,A0.b1(2)-.4,2,180); pin(q,A0.b1(-8)-.4,-8,180); ar(q,(15.5,12),(15.5,-10))
r=V(0,-12,80)
for s_ in(1,-1):
    G=lambda z:[(s_*(x+5),y) for x,y in z]; shp(r,G(A0.m('sb',poly('sb',1.5,1.5,2,0))),NI); shp(r,G(poly('cb',1.5,0,2,1.5)),NI); ln(r,G(sm(kR.top,GOD)),RED,.8); dot(r,s_*(kx+5),GOD); tag(r,s_*9,-28,4); tag(r,s_*22,-28,3)
B['back']=[p,q,r]
# ---- sides
def halfback(p,s_=1,c=WR,dx=0,A=A0):
    e=lambda y:A.f3(y); w3=lambda y:ef(bR,y)-ef(bL,y); G=lambda z:[(s_*x+dx,y) for x,y in z]
    shp(p,G([(e(y)-w3(y)-(ef(kR,y)-x),y) for x,y in poly('cb',1.5,0,2,1.5)]),c); shp(p,G([(e(y)-(ef(bR,y)-x),y) for x,y in poly('sb',1.5,1.5,2,0)]),c); return ln(p,G([(e(y)-w3(y),y) for y in ys(kR.top,GOD)]),EDGE,.5)
sd=lambda y0,y1,s_=1:[(s_*A0.f3(y),y) for y in ys(y0,y1)]; sx=A0.f3(GOD)
p=V(4,-9,86); FR(p); halfback(p,1,dx=12); halfback(p,-1); ar(p,(44,6),(35,6)); tag(p,0,4,1); tag(p,20,-28,4); tag(p,30,-28,3)
q=V(sx-9,1,46); FR(q); halfback(q)
for y in(18,10,2,-6,-13): pin(q,A0.f3(y)-.4,y,180)
dot(q,sx,GOD); ar(q,(sx+7,14),(sx+7,-8))
r=V(0,-9,86); FR(r); halfback(r); halfback(r,-1)
for s_ in(1,-1): sew(r,sd(21,GOD,s_)); dot(r,s_*sx,GOD)
B['side']=[p,q,r]
# ---- pressing
def inside(p,A=A2,view='f',t=1.5,h=2,tri=False,st=True): dress(p,A,view,WR,t,h,tri=tri); return strips(p,A,view) if st else p
p=V(cR.f(APEX:=17.8)+.5,16,19); dress(p,A0,'f',WR,1.5,2,tri=False)
Y=ys(25.6,-10,80)
for s2 in(-1,1): 
    shp(p,[(A0.f1(y),y) for y in Y]+[(A0.f1(y)+s2*1.5,y) for y in Y[::-1]],'#d9e8f1',.4)
    for y in(22,20,18,16,14,12): ln(p,[(A0.f1(y)+s2*1.55,y),(A0.f1(y)+s2*.55,y)],INK,.9)
ln(p,[(A0.f1(y),y) for y in Y],RED,.9); sc(p,A0.f1(14)+.7,14,180,.85); lb(p,cR.f(17)-4.6,10.4,'snip~taglietta~einschneiden',A0.f1(16)-1,16)
q=V(0,-2,58); inside(q); iron(q,A2.f1(2),4,0,.9); steam(q,A2.f1(2)+6,6); 
r=Pan(0,0,200)(re(-10,150,220,60,'#efe2cf'),re(-10,150,220,4,'#b99b7c'),ci(100,116,36,'#f3efe4','stroke="#8a8178" stroke-width="2"'),pa('M100 116m-24 0a24 24 0 1 1 24 24a16 16 0 1 1 16-16','none','stroke="#8a8178" stroke-width="2"')); r(li('M-10 146H50Q58 144 60 116A40 40 0 0 1 140 116Q142 144 150 146H210',EDGE,8)+li('M-10 146H50Q58 144 60 116A40 40 0 0 1 140 116Q142 144 150 146H210',WR,5.5)); r(f'<g transform="translate(104 72) rotate(4) scale(.95)">'+pa('M-52 0Q-44-26-8-28H40Q50-28 50-18V0Z','#c4161f','stroke="#7c1220" stroke-width="1.5"')+re(-54,-3,106,7,'url(#gs)',2,'stroke="#4c5156" stroke-width="1.2"')+pa('M-14-28Q-14-52 14-52H38Q48-52 48-42V-28H38V-42H12Q-2-42-2-28Z','#2b2d30')+'</g>'); r.lab(100,178,'rolled towel~asciugamano arrotolato~gerolltes Handtuch',100,128); B['press']=[p,q,r]
# ---- triangles
def panels(p,A,c=NI,fade=None):
    for k,o in(('sf',fade=='sf'),('cf',fade=='cf')):
        pts=A.m('sf',poly('sf',1.5,1.5,2,0)) if k=='sf' else fullpoly('cf',1.5,0,2); shp(p,pts,c,x='opacity=".45"' if o else '')
        lo=[(A.f1(y),y) if k=='cf' else (A.f2(y),y) for y in ys(GOD,HY,8)]; d=1.5 if k=='cf' else -1.5; shp(p,lo+[(x+d*min(1,(GOD-y)/2),y) for x,y in lo[::-1]],c,.4,x='opacity=".45"' if o else '')
    ln(p,[(A.f1(y),y) for y in ys(26,GOD)],EDGE,.5); return p
adeg=math.degrees(math.asin(draft.GW/2/SIDE)); aL=math.degrees(math.atan2(3,SIDE)); A4=Asm(.42); A7=Asm(.72)
edgeL=lambda A:[(A.f1(y),y) for y in ys(GOD,HY,8)]; edgeR=lambda A:[(A.f2(y),y) for y in ys(GOD,HY,8)]
aR=lambda A:math.degrees(math.atan2(A.f2(HY)-A.f2(GOD),GOD-HY))
p=V(gx,-33,60); panels(p,A4); dot(p,gx,GOD); shp(p,tri((gx+4,GOD-14),0,0,1.5,2),NI2); ar(p,(gx+5,-52),(gx+3.2,-36)); lb(p,gx-14,-11,'seam ends here~fine cucitura~Naht endet hier',gx,GOD); big(p,gx+4.4,-47+-10,'',5)
TL=lambda p,A,**k:shp(p,tri((gx,GOD),aL-adeg,0,1.5,2),WR,**k)
q=V(gx-4,-30,42); panels(q,A4,fade='sf'); TL(q,A4); dot(q,gx,GOD)
for y in(-22,-28,-34,-40): pin(q,A4.f1(y)-.3,y,175)
lb(q,gx+10,-13,'dot on dot~punto su punto~Punkt auf Punkt',gx,GOD)
FB=fab(222,WR2,NI,7)
r=ns(-14,20,cloth=FB,behind=True); r(ci(214,222,6,RED,'stroke="#fff" stroke-width="2"')); r.arr('M288 126V186'); r.lab(196,262,'needle in the dot~ago nel punto~Nadel im Punkt',214,222)
t=V(gx-4,-30,42); panels(t,A4,fade='sf'); TL(t,A4); sew(t,edgeL(A4)); dot(t,gx,GOD); ar(t,(gx+8,-24),(gx+9.5,-40)); B['tri1']=[p,q,r,t]
p=V(gx+8,-32,46); panels(p,A7); shp(p,tri((gx,GOD),aL+adeg-5,0,0,2),NI2); ln(p,edgeL(A7),RED,.9); dot(p,gx,GOD); ar(p,(gx+10,-36),(gx+17,-32),(gx+22,-36))
TR=lambda p,A:shp(p,tri((gx,GOD),aR(A)+adeg,0,1.5,2),WR)
q=V(gx+13,-30,44); panels(q,A4,fade='cf'); TR(q,A4); dot(q,gx,GOD)
for y in(-22,-28,-34,-40): pin(q,A4.f2(y)+.3,y,5)
r=V(gx+13,-30,44); panels(r,A4,fade='cf'); TR(r,A4); sew(r,edgeR(A4)); dot(r,gx,GOD); ar(r,(gx-1,-24),(gx+3,-40)); lb(r,gx+3,-11,'start in the dot~parti dal punto~im Punkt beginnen',gx,GOD)
def nice(p,A=A7): panels(p,A); shp(p,gore(A,A.f1,A.f2),NI2); ln(p,edgeL(A),EDGE,.6); ln(p,edgeR(A),EDGE,.6); return p
t=nice(V(gx+5,-25,34)); rg(t,gx,GOD,3); ok(t,gx+11,-13); lb(t,gx+3,-39,'flat, no fold~piatto, senza pieghe~flach, ohne Falte',gx+.6,-19); B['tri2']=[p,q,r,t]
p=V(gx+5,-29,40); dress(p,A7,'f',WR,1.5,2)
strips(p,A7,only=(1,))
for a,s2 in((A7.f1,-1),(A7.f2,1)): shp(p,[(a(y),y) for y in ys(GOD,HY,8)]+[(a(y)+s2*1.5,y) for y in ys(HY,GOD,8)],'#d9e8f1',.35)
ar(p,(gx+3,-30),(gx-4,-30)); ar(p,(gx+9.8,-30),(gx+17,-30)); iron(p,gx+6,-35,0,.7)
q=dress(V(0,-10,92),A2,'f',NI,1.5,2,hl='#7fa9c2')
r=V(0,-10,112); K=lambda dx:(lambda z:[(x*.55+dx,y*.92) for x,y in z]); dress(r,A2,'f',NI,T=K(-27),hl='#7fa9c2'); dress(r,A2,'b',NI,T=K(27),hl='#7fa9c2')
for n_,(x,y) in enumerate(((-27-8.4,-37),(-27+8.4,-37),(-4.6,-37),(-48,-37),(27-8.4,-37),(27+8.4,-37))): r.num(x*10,-y*10,n_+1)
lb(r,-27,-53,'front~davanti~vorn'); lb(r,27,-53,'back~dietro~hinten'); B['tri3']=[p,q,r]
# ---- centre back
def halfB(p,c,dx=0,dy=0,l=1.5,c2=None,s_=1): G=lambda z:[(s_*x+dx,y+dy) for x,y in z]; [shp(p,G(gore(A2,a,b)),{NI:NI2,WR:WR2}[c]) for a,b in((A2.b1,A2.b2),)]; shp(p,G(A2.m('sb',poly('sb',1.5,0,2,0))),c); return shp(p,G(poly('cb',1.5,0,2,l)),c)
def twoB(w=72,cx=8,cy=-13): p=V(cx,cy,w); halfB(p,NI,-1,1); return halfB(p,WR)
p=twoB(); 
for y in(14,6,-2,-10,-20,-30,-40): pin(p,.4,y,0)
q=twoB(46,3,-28); dot(q,0,ZB,INK); sew(q,[(0,ZB),(0,-47)]); ar(q,(-6,-22),(-6,-40)); lb(q,8,-9.4,'black dot~punto nero~schwarzer Punkt',0,ZB)
r=twoB(48,3,-1); sew(r,[(0,ZB),(0,19.4)],w=1,dash=(5.4,3.6)); dot(r,0,ZB,INK); ar(r,(-6,-10),(-6,10)); lb(r,8.6,10,'long stitches~punti lunghi~lange Stiche',0,6)
def openB(p,sew_=True):
    for s_ in(1,-1): halfB(p,WR,l=0,s_=s_)
    for s_ in(1,-1): shp(p,[(0,19.6),(s_*1.5,19.6),(s_*1.5,-47),(0,-47)],'#d9e8f1',.35)
    if sew_: sew(p,[(0,ZB),(0,19.4)],w=.8,dash=(5,3.4)); ln(p,[(0,ZB),(0,-47)],RED,.7)
    return p
t=openB(V(0,-8,62)); iron(t,0,-2,0,.8); steam(t,8,-4); B['cb']=[p,q,r,t]
# ---- zip
p=openB(V(0,2,46)); zipper(p,0,17.6,ZB-.5); dot(p,3.2,ZB,INK); lb(p,11,10,'face down~a faccia in giù~Vorderseite unten',.6,8)
q=openB(V(0,14.4,14)); zipper(q,0,17.6,-20); ln(q,[(3.6,19.6),(3.6,17.6)],INK,.7); ln(q,[(3,19.6),(4.2,19.6)],INK,.7); ln(q,[(3,17.6),(4.2,17.6)],INK,.7); shp(q,[(-.5,17.9),(.5,17.9),(.5,17.5),(-.5,17.5)],'#4c5156',.2); lb(q,4.6,16.2,'2 cm',3.6,18.4)
r=openB(V(0,8,26),False); zipper(r,0,17.6,-20)
for s_ in(1,-1): sew(r,[(s_*1.1,18.6),(s_*1.1,-3 if s_>0 else -20)],TAPE,1,(4,3))
r(li(D([(1.1,-3),(3.6,-1),(5.6,1.8)]),TAPE,r.u*.7)+li(D([(1.1,-3),(5.2,-.4)]),'#5c6166',r.u*.9)); fg(r,6,0,50,.8)
t=V(0,0,9); shp(t,[(-9,9),(9,9),(9,-9),(-9,-9)],WR,.1); shp(t,[(-1.5,9),(1.5,9),(1.5,-9),(-1.5,-9)],'#efe6da',.35,'#8a7a66'); ln(t,[(0,6),(0,-6)],'#5c6166',4); ln(t,[(0,6),(0,-6)],'#d9dcdf',2,'stroke-dasharray="1.6 1.8"'); t(pa('M9-30H20V14Q14 18 9 14Z','url(#gv)','stroke="#5c6166" stroke-width=".7"')+re(12,-46,6,20,'url(#gs)',1),ci(6.8,2,1.6,INK,'stroke="#fff" stroke-width=".5"')); lb(t,-2.4,2.4,'needle~ago~Nadel',.68,-.2); lb(t,-2.2,-2.6,'teeth~denti~Zähnchen',0,-1.6); B['zip1']=[p,q,r,t]
def zb(p,l=False,r_=False,bot=False,done=False):
    shp(p,[(-30,19.6),(30,19.6),(30,-60),(-30,-60)],NI,.4); 
    if done: zipper(p,0,17.6,ZB,tape=False)
    else: ln(p,[(0,19.6),(0,ZB)],'#dfe9ef',.8,f'stroke-dasharray="{f(p.u*4)} {f(p.u*3)}"')
    ln(p,[(0,ZB),(0,-60)],EDGE,.6)
    if l: sew(p,[(-.7,19.4),(-.7,ZB)],w=.9)
    if bot: sew(p,[(-.7,ZB),(.7,ZB)],w=.9)
    if r_: sew(p,[(.7,ZB),(.7,19.4)],w=.9)
    return p
p=zb(V(0,12,18),l=True); ln(p,[(-60,30),(-60,30)],INK); ar(p,(-3.4,14),(-3.4,6)); lb(p,3.6,9,'7 mm',-.35,9); 
q=zb(V(0,ZB+1.4,8.4),l=True); q(ci(-7,-ZB*10,q.u*1.7,INK,f'stroke="#fff" stroke-width="{f(q.u*.5)}"')); q.turn(-7,-ZB*10,22,-150,-30); lb(q,1.4,ZB+3.6,'needle down~ago giù~Nadel unten',-.7,ZB); ln(q,[(-.7,ZB),(.7,ZB)],RED,.9,'stroke-dasharray="3 4"')
r=zb(V(0,2,42),l=True,r_=True,bot=True); ar(r,(5,-10),(5,12))
t=zb(V(0,10,24),l=True,r_=True,bot=True,done=True); 
t(li(D([(0,4),(5,1.4)]),'#5c6166',t.u*1.2)+f'<g transform="translate(50 -14) rotate(27)">{re(0,-6,60,12,RED,5)}</g>'); lb(t,5,14,'seam ripper~scucitore~Nahttrenner',7.6,.1); B['zip2']=[p,q,r,t]
# ---- straps
def band(p,x0,x1,y0,y1,c): return shp(p,[(x0,y1),(x1,y1),(x1,y0),(x0,y0)],c,.45)
def sect(p,d,cx=0,cy=-5.2,a=2.6,b=1.5): return p(ci(cx*10,-cy*10,p.u*11,'#fffdfb',f'stroke="{INK}" stroke-width="{f(p.u*.6)}"')+f'<g transform="translate({f(cx*10)} {f(-cy*10)}) scale({p.u:.2f})">{li(d,EDGE,a)}{li(d,NI,b)}</g>')
p=V(0,0,15); band(p,-9,9,-1,1,NI); band(p,-9,9,1,1.2,NI2); ln(p,[(-9,1),(9,1)],EDGE,.6); ar(p,(5.6,-3.2),(5.6,-.2)); lb(p,-1,3.6,'fold~piega~Falte',-1,1.1); sect(p,'M-7-1.5H6Q8.5 0 6 1.5H-7',0,-4.8)
q=V(0,0,15); band(q,-9,9,-1,1,WR); band(q,-9,9,0,1,NI); band(q,-9,9,-1,0,NI); ln(q,[(-9,0),(9,0)],'#fff',.8); ar(q,(5,3.6),(5,.9)); ar(q,(5,-3.6),(5,-.9)); lb(q,-2.6,3.6,'both edges to the middle~bordi verso il centro~Kanten zur Mitte',-2.6,.2); sect(q,'M-1-2H-6Q-8 0-6 1H6Q8 0 6-2H1',-2.4,-4.8)
r=V(0,0,15); band(r,-9,9,-.5,.5,NI); ln(r,[(-9,.42),(9,.42)],EDGE,.4); lb(r,0,3.2,'1 cm',0,0); sect(r,'M-3.6-1.3H4.6Q6.6-2.4 4.6-3.5H-4Q-8.4 0-4 3.5H4.6Q6.6 2.4 4.6 1.3H-3.6',0,-4.8,1.3,.6)
t=V(0,0,15); band(t,-9,5,-.5,.5,NI); sew(t,[(-9,-.3),(3.4,-.3)],w=.9); t(ci(34,3,t.u*1.6,INK,f'stroke="#fff" stroke-width="{f(t.u*.5)}"')); lb(t,-1,-3.4,'2 mm, open edge~2 mm, bordo aperto~2 mm, offene Kante',-1,-.4); ar(t,(0,2.6),(4.6,2.6)); B['strap1']=[p,q,r,t]
def topf(p,A=A0): return FR(p,(1,-1),A)
st=lambda p,x,y,L,s_=1,c=NI2:shp(p,[(x-.5,y),(x+.5,y),(x+.5+s_*L*.02,y-L),(x-.5+s_*L*.02,y-L)],c,.5)
xt=cR.f(cR.top); yt=cR.top
p=topf(V(3,17,34)); rg(p,xt,yt+.6,2.4); tag(p,2,14,1); tag(p,15,12,2); lb(p,1,30.6,'seam between 1 and 2~cucitura tra 1 e 2~Naht zwischen 1 und 2',xt,yt+.6)
q=topf(V(3,16,34)); st(q,xt,yt+1.3,26); ar(q,(xt+4,24),(xt+4,14)); lb(q,-3,30,'end at the edge~fine sul bordo~Ende am Rand',xt,yt+1.2)
r=topf(V(xt-.5,yt-2,14)); st(r,xt,yt+1.3,26); sew(r,[(xt-1,yt+.45),(xt+1,yt+.45)],w=1.1); lb(r,xt-3.4,yt-4.6,'1 cm from the edge~1 cm dal bordo~1 cm vom Rand',xt-.8,yt+.45); B['strap2']=[p,q,r]
# ---- trying on
def zipon(p,y1=ZB,sl=None): ln(p,[(0,TOPB),(0,y1)],'#33424d',1.5); return ln(p,[(0,TOPB),(0,y1)],'#d9dcdf',.6,f'stroke-dasharray="{f(p.u*.6)} {f(p.u*.9)}"')
p=worn(V(0,8,72),'b',1.5); zipon(p); ar(p,(4.5,-8),(4.5,10)); lb(p,0,-22,'close the zip~chiudi la cerniera~Reißverschluss schließen',0,-10)
q=worn(V(0,20,42),'b',1.5); zipon(q)
for s_ in(1,-1): pin(q,s_*A2.b1(16)*.68,16.6,0,.8); rg(q,s_*A2.b1(16)*.68,16.6,2.6)
lb(q,0,6.4,'seam between 3 and 4~cucitura tra 3 e 4~Naht zwischen 3 und 4',A2.b1(12)*.68,11.6)
r=V(0,-2,96); shp(r,[(-32,46),(32,46),(32,-48),(-32,-48)],'#94643b',.6); shp(r,[(-29,43),(29,43),(29,-45),(-29,-45)],'#e6f1f7',.4); worn(r,'f',1.5); B['fit']=[p,q,r]
bx=A0.b1(kR.top); by=kR.top
def topb(p): 
    for s_ in(1,-1): shp(p,[(s_*x,y) for x,y in A0.m('sb',poly('sb',1.5,1.5,2,0))],NI)
    shp(p,fullpoly('cb',1.5,0,2),NI); return zipon(p)
p=topb(V(bx-1,by+1,16)); shp(p,[(bx-.5,by+12),(bx+.5,by+12),(bx+.5,by-5),(bx-.5,by-5)],NI2,.5); ln(p,[(bx-.9,by),(bx+.9,by)],'#fff',1.6); pin(p,bx,by-1.4,0,.8); ln(p,[(bx+2,by+1.5),(bx+2,by)],INK,.7); ln(p,[(bx+1.6,by+1.5),(bx+2.4,by+1.5)],INK,.7); ln(p,[(bx+1.6,by),(bx+2.4,by)],INK,.7); lb(p,bx+4.4,by-2.4,'1.5 cm~1,5 cm~1,5 cm',bx+2,by+.7)
q=V(0,0,15); band(q,-9,4.6,-.5,.5,NI); band(q,4.9,9,-.5,.5,NI2); ln(q,[(3.2,-.9),(3.2,.9)],'#fff',1.6); sc(q,4.75,.3,90,.95); ln(q,[(3.2,1.9),(4.75,1.9)],INK,.7); ln(q,[(3.2,1.5),(3.2,2.3)],INK,.7); ln(q,[(4.75,1.5),(4.75,2.3)],INK,.7); lb(q,-.6,4.6,'1.5 cm~1,5 cm~1,5 cm',4,1.9); lb(q,-2.4,-3.6,'mark~segno~Markierung',3.2,-.6)
r=topb(V(bx-1,by-4,26)); st(r,bx,by+1.5,30); ar(r,(bx+4,by),(bx+4,by-9)); lb(r,bx-4,by+6,'end at the edge~fine sul bordo~Ende am Rand',bx,by+1.3)
t=topb(V(bx-.5,by-1.6,14)); st(t,bx,by+1.5,30); sew(t,[(bx-1,by+.5),(bx+1,by+.5)],w=1.1); lb(t,bx-3,by-4.4,'1 cm from the edge~1 cm dal bordo~1 cm vom Rand',bx-.8,by+.5); B['fit2']=[p,q,r,t]
# ---- facing
def frow(k,pts,s_=1,A=A0):
    w3=lambda y:ef(bR,y)-ef(bL,y)
    if k=='fcf': return [(s_*x,y) for x,y in pts]
    if k=='fsf': return [(s_*(A.f1(y)+x-ef(sL,y)),y) for x,y in pts]
    if k=='fsb': return [(s_*(A.f3(y)+ef(bR,y)-x),y) for x,y in pts]
    return [(s_*(A.f3(y)+w3(y)+ef(kR,y)-x),y) for x,y in pts]
def facing(p,c=NI,t=1.5,T=lambda q:q,seams=True,strip=False):
    for s_ in(1,-1):
        for k,a in(('fcb',(t,0,0,1.5)),('fsb',(t,0,0,0)),('fsf',(t,0,0,0))): shp(p,T(frow(k,poly(k,*a),s_)),c)
    shp(p,T(fullpoly('fcf',t,0,0)),c); return p
fsp=lambda s_,dx=0:mv([(s_*(A0.f1(y)-(x-ef(sL,y))),y) for x,y in thin(Q['fsf']['cut'])],dx,0)
p=V(-7,20,46); shp(p,fpts('fcf'),NI); shp(p,fsp(1,0),WR); shp(p,fsp(-1,-15.5),WR); sew(p,[(A0.f1(y),y) for y in ys(26.6,19.4)]); ar(p,(-22,9.6),(-13,9.6)); tag(p,-6.4,19.4,7); tag(p,3,19,8); tag(p,-18,18,8)
q=facing(V(0,17,98)); 
for n_,x,y in((7,0,18),(8,15,17),(8,-15,17),(9,29.5,13),(9,-29.5,13),(10,42,13),(10,-42,13)): tag(q,x,y+(12 if n_%2==0 and n_!=10 else (11 if n_==10 else -11)),n_,0); ln(q,[(x,y+(9 if n_%2==0 else -8)),(x,y+(3 if n_%2==0 else -1.5))],INK,.5)
r=facing(V(18,18,40),WR)
for e,y0,y1 in((lambda y:A0.f1(y),27,19.2),(lambda y:A0.f3(y),21.4,13.2),(lambda y:A0.f3(y)+ef(bR,y)-ef(bL,y),19.4,10.8)):
    for d in(-1.5,1.5): shp(r,[(e(y),y) for y in ys(y0,y1,8)]+[(e(y)+d,y) for y in ys(y1,y0,8)],'#d9e8f1',.35)
    ln(r,[(e(y),y) for y in ys(y0,y1,8)],RED,.7)
iron(r,A0.f3(16),15,0,.9)
lowf=[(x*s_,y) for s_ in(1,) for k in('fcf','fsf','fsb','fcb') for x,y in (frow(k,Q[k]['hem'][::-1]) if k in('fcf','fsf') else frow(k,Q[k]['hem']))]
t=facing(V(18,18,40),WR); zigz(t,mv(lowf,0,.7),.45,.8,w=.6); lb(t,18,4.6,'lower edge~bordo in basso~untere Kante',18,13.6); B['fac1']=[p,q,r,t]
def dtop(p,c=NI): return FR(p,(1,-1),A0,c)
hang=lambda p:[st(p,s_*xt,yt+1.3,20,s_) for s_ in(1,-1)]
def fon(p,c=WR):
    for s_ in(1,-1): shp(p,frow('fsf',poly('fsf',1.5,0,0,0),s_),c)
    return shp(p,fullpoly('fcf',1.5,0,0),c)
p=dtop(V(0,16,52)); hang(p); fon(p); 
for s_ in(1,-1): ln(p,[(s_*xt,yt+1.3),(s_*xt,yt-5.4)],'#5c6166',.5,'stroke-dasharray="12 9"')
ar(p,(22,35),(15,30)); lb(p,0,34,'facing~paramontura~Beleg',2,22); lb(p,-13,1.6,'strap in between~spallina in mezzo~Träger dazwischen',-xt-.2,11)
q=V(2.6,14,16); shp(q,[(0,19.6),(20,19.6),(20,-10),(0,-10)],NI,.4); shp(q,[(-20,19.6),(-1.2,19.6),(-1.2,-10),(-20,-10)],NI,.4); 
for x in(-.3,-.95): ln(q,[(x,17.6),(x,-10)],'#5c6166',2.2); ln(q,[(x,17.6),(x,-10)],'#d9dcdf',1,'stroke-dasharray="2 3"')
shp(q,[(.5,19.6),(20,19.6),(20,11.5),(.5,11.5)],WR,.45); shp(q,[(.5,19.6),(2.5,19.6),(2.5,11.5),(.5,11.5)],NI2,.45); pin(q,7.4,15,-90,.9); ar(q,(-2.8,13.4),(.6,16.6),(4.6,14.6)); lb(q,5.4,8.8,'folded back~ripiegata~umgeklappt',1.6,13); lb(q,-2.4,14,'zip~cerniera~Reißverschluss',-.5,15) if False else None
topl=[(A0.f1(y),y) for y in()]; 
def topline(p,d=0,**k):
    e=[(x,y+d) for x,y in thin(cf['top'],.3)]; g_=[(x,y+d) for x,y in A0.m('sf',thin(sf['top'],.3))]; h=e+g_[1:]; return sew(p,mir(h)[::-1]+h,**k)
r=dtop(V(0,17,48)); hang(r); fon(r); topline(r); lb(r,0,33.4,'1.5 cm~1,5 cm~1,5 cm',3,TOPF+.8); 
t=V(3,20,24); shp(t,A0.m('sf',poly('sf',.7,0,0,0)),NI); shp(t,fullpoly('cf',.7,0,0),NI); 
for s_ in(1,-1): shp(t,frow('fsf',poly('fsf',.7,0,0,0),s_),WR)
shp(t,fullpoly('fcf',.7,0,0),WR); topline(t)
E_=[(x,y) for x,y in cf['top']]+A0.m('sf',sf['top'])[1:]
for i in(6,16,26,34,48,56,64,72):
    if i<len(E_): x,y=E_[i]; ln(t,[(x,y+.75),(x,y+.18)],INK,.9)
e_=min(E_,key=lambda a:abs(a[0]-11)); sc(t,e_[0],e_[1]+.5,-110,.8)
lb(t,0,30,'7 mm',1.4,TOPF+.5); B['fac2']=[p,q,r,t]
def close(p,up=True,flip=False):
    "near the top seam: dress below, facing folded up above it"
    shp(p,[(-20,0),(20,0),(20,-20),(-20,-20)],NI,.4); shp(p,[(-20,0),(20,0),(20,7),(-20,7)],NI2,.4); return p
p=close(V(0,1,17)); ln(p,[(-20,.7),(20,.7)],'#dfe9ef',.6,'stroke-dasharray="9 8"'); shp(p,[(2,0),(3,0),(3.3,-20),(2.3,-20)],NI2,.5); ar(p,(-4,1.6),(-4,5.6)); lb(p,2.8,4.6,'facing~paramontura~Beleg',4.6,2.4); lb(p,-3.4,-3.8,'dress~vestito~Kleid')
q=close(V(0,.6,10)); ln(q,[(-20,.7),(20,.7)],'#dfe9ef',.7,'stroke-dasharray="6 5"'); sew(q,[(-20,.22),(1.4,.22)],w=1); q(ci(14,-2.2,q.u*1.6,INK,f'stroke="#fff" stroke-width="{f(q.u*.5)}"')); lb(q,-1.6,3.2,'2 mm above the seam~2 mm sopra la cucitura~2 mm über der Naht',-1.6,.22); lb(q,0,-3,'seam edges underneath~margini sotto~Nahtränder darunter',2.8,.6)
r=V(0,17,48); 
for s_ in(1,-1): shp(r,[(s_*xt-.5,yt-.4),(s_*xt+.5,yt-.4),(s_*(xt-1)+.5,yt+20),(s_*(xt-1)-.5,yt+20)],NI,.5)
for s_ in(1,-1): shp(r,[(s_*x,y) for x,y in A0.m('sf',poly('sf',0,0,2,0))],NI)
shp(r,fullpoly('cf',0,0,2),NI); ar(r,(-14,31),(-9,33),(-7.4,20)); ar(r,(xt+5,25),(xt+5,34)); lb(r,0,7,'facing is inside now~paramontura all’interno~Beleg ist jetzt innen')
t=V(0,18,40); 
for s_ in(1,-1): shp(t,[(s_*xt-.5,yt-.4),(s_*xt+.5,yt-.4),(s_*(xt-1)+.5,yt+20),(s_*(xt-1)-.5,yt+20)],NI,.5); shp(t,[(s_*x,y) for x,y in A0.m('sf',poly('sf',0,0,2,0))],NI)
shp(t,fullpoly('cf',0,0,2),NI); iron(t,-3,24,20,.9); steam(t,5,24); B['fac3']=[p,q,r,t]
p=V(3,13,17)(B0); shp(p,[(-20,18.1),(20,18.1),(20,-10),(-20,-10)],WR,.4); shp(p,[(-1.5,17.8),(1.5,17.8),(1.5,-10),(-1.5,-10)],'#efe6da',.35,'#8a7a66'); zipper(p,0,16.6,-10,tape=False)
for s_ in(1,-1): shp(p,[(s_*.8,18.1),(s_*20,18.1),(s_*20,11),(s_*.8,11)],NI,.45)
for i in range(7): ln(p,[(.45,17-i*.9),(1.2,16.7-i*.9)],RED,1)
ln(p,[(1.2,11.3),(4.6,8.6)],'#5c6166',1); lb(p,6,14.6,'facing~paramontura~Beleg'); lb(p,5.6,7.2,'zip tape~nastro~Zipperband' if LN!=2 else '~~Reißverschlussband',1.1,9.6)
q=V(0,2,15); shp(q,[(-20,8),(20,8),(20,-10),(-20,-10)],WR,.3); 
for d in(-1.5,1.5): shp(q,[(0,8),(d,8),(d,-10),(0,-10)],'#d9e8f1',.35)
ln(q,[(0,8),(0,-10)],RED,.6); shp(q,[(-20,8),(20,8),(20,0),(-20,0)],NI,.45); ln(q,[(0,8),(0,0)],EDGE,.5)
for i in(-1,0,1): ln(q,[(i*.8,.5),(i*.8+.25,-.5)],RED,1.2)
lb(q,0,-4.4,'3 small stitches~3 piccoli punti~3 kleine Stiche',.1,-.2)
r=V(0,15.6,11); shp(r,[(-20,18.1),(-.35,18.1),(-.35,-10),(-20,-10)],NI,.4); shp(r,[(.35,18.1),(20,18.1),(20,-10),(.35,-10)],NI,.4); zipper(r,0,16.4,-10,tape=False)
r(li('M-20-176H-6Q4-176 4-171T-6-166H-12','#5c6166',2.4)+li('M22-176H8Q3-171 8-166H22','#5c6166',2.4)); lb(r,-2.4,13.2,'hook~gancio~Haken',-1.2,17.2) ; lb(r,2.8,12,'eye~asola~Öse',1.6,17.4); B['fac4']=[p,q,r]
# ---- hem
p=V(0,-2,96); dress(p,A2,'f',NI,0,2); 
for s_ in(1,-1): ln(p,[(s_*xt,yt),(s_*3,yt+13),(0,yt+14.4)],EDGE,2); ln(p,[(s_*xt,yt),(s_*3,yt+13),(0,yt+14.4)],NI,1.4)
p(li('M0-396V-420Q0-436 14-436','#5c6166',6)); p(pa('M330-380A70 70 0 1 0 400-300A56 56 0 0 1 330-380Z',TAPE,'stroke="#7a5b00" stroke-width="4"')); lb(p,31,18,'one night~una notte~eine Nacht'); ar(p,(41,-20),(41,-36))
q=V(4,-18,84); worn(q,'f',0,2); shp(q,[(-60,-56),(60,-56),(60,-70),(-60,-70)],'#b98657',.3); ruler(q,24,-40,16,True,1,5)
for x in(-26,-18,-9,0,9,18,26): pin(q,x*.93,-43.4+abs(x)*.03,0,.7)
ln(q,[(-26,-43.4),(30,-43.4)],RED,.6,'stroke-dasharray="16 12"'); lb(q,26,-22,'same height~stessa altezza~gleiche Höhe',26,-42)
r=V(0,-44,26); shp(r,[(-30,-20),(30,-20),(30,-51),(-30,-51)],NI,.4); [pin(r,x,-43,90,.9) for x in(-9,-2,4.4,12)]; ln(r,[(-30,-43),(30,-43)],'#fff',.6,'stroke-dasharray="10 9"'); ln(r,[(-30,-45),(-1,-45)],RED,1); sc(r,-.6,-45,0,1); 
for y in(-43,-45): ln(r,[(7.4,y),(8.8,y)],INK,.7)
ln(r,[(8.1,-43),(8.1,-45)],INK,.7); lb(r,8,-49,'2 cm',8.1,-44.4); ar(r,(-1,-47.8),(3.6,-47.8)); B['hem1']=[p,q,r]
def hm(n,w=14):
    p=V(0,3,w); shp(p,[(-20,20),(20,20),(20,0),(-20,0)],WR,.3)
    if n==1: shp(p,[(-20,1),(20,1),(20,0),(-20,0)],NI,.45)
    if n==2: shp(p,[(-20,1),(20,1),(20,0),(-20,0)],NI,.45); ln(p,[(-20,.93),(20,.93)],EDGE,.7)
    return p
p=hm(1); ar(p,(3.6,-2.2),(6,-.2),(3.6,2.4)); ln(p,[(-3,0),(-3,1)],INK,.7); lb(p,-3,4,'1 cm',-3,.6); 
q=hm(2); ar(q,(3.6,-2.2),(6,-.2),(3.6,2.4)); [pin(q,x,.8,90,.8) for x in(-5,-1)]; lb(q,-2,5,'again 1 cm~ancora 1 cm~noch einmal 1 cm',-3,.5)
r=hm(2); sew(r,[(-20,.8),(2,.8)],w=1.1); r(ci(20,-8,r.u*1.6,INK,f'stroke="#fff" stroke-width="{f(r.u*.5)}"')); lb(r,0,4.6,'close to the inner fold~vicino alla piega interna~dicht an der Faltkante',-1.6,.9); ar(r,(-3,-2),(2.4,-2))
t=hm(2); sew(t,[(-20,.8),(20,.8)],w=1); iron(t,-3.4,3.6,-8,.8); t(li('M36-8Q46-30 40-52',RED,t.u*.6)+li('M36-8Q56-22 60-44',RED,t.u*.6)); sc(t,3.9,1.8,180,.62) if False else sc(t,4.2,2.2,190,.6); B['hem2']=[p,q,r,t]
# ---- larger pictures
from pics import D as PD_
def pal(k,x,y,w,h,label): PD_[k]=PN_(x,y,w,label,h); return PD_[k]
DOTS='<defs><pattern id="fl" width="46" height="46" patternUnits="userSpaceOnUse"><g fill="#fff4ea"><circle cx="11" cy="11" r="4.2"/><circle cx="34" cy="34" r="4.2"/></g></pattern></defs>'
def pretty(p,view='f',T=lambda q:q,c='#a81f2c',c2='#8a1522',hanger=True,A=None):
    "the finished dress on a hanger, in a dotted fabric"
    A=A or Asm(.27); e,y=(A.f1,cR.top); G=lambda q:T(q); s=lambda pts,cc:p(pa(D(G(pts),True),cc,f'stroke="#5e0d17" stroke-width="{f(p.u*.32)}" stroke-linejoin="round"')+pa(D(G(pts),True),'url(#fl)'))
    if hanger: a,b=G([(0,yt+15.4),(0,yt+23)]); p(li(f'{D([a,(a[0],a[1]+4)])}q0-26 26-26q24 0 24 24','#5c6166',p.u*.9)+li(D(G([(-15,yt+9),(0,yt+15.4),(15,yt+9)])),'#94643b',p.u*2.2))
    for sg in(1,-1): 
        q=[(sg*x,z) for x,z in((xt-.2,yt-.3),(8.6,yt+6),(8.9,yt+11.9),(9.6,yt+12),(9.6,yt+6),(xt+.8,yt-.3))]; s(q,c)
    back=[(sg_*x,z) for sg_,x,z in((1,A.f3(20),19.8),(1,9,17.4),(1,0,17.6),(-1,9,17.4),(-1,A.f3(20),19.8))]; 
    s(back+[(-14,14),(14,14)],c2)
    for sg in(1,-1):
        M=lambda q:[(sg*x,z) for x,z in q]
        s(M(gore(A,A.f1,A.f2)),c2); z=gore(A,A.f3,lambda y:A.f3(y)+A.g(y)); s(M([(min(x,A.f4(HY)),y_) for x,y_ in z]),c2); s(M(A.m('sf',poly('sf'))),c)
    s(fullpoly('cf'),c); return p
p=pal('cover',-51,53,102,118.8,'A red dotted summer dress with thin straps on a hanger')(DOTS); pretty(p)
p=pal('mini',-62,44,124,93,'The summer dress')(DOTS); pretty(p)
p=pal('pieces',-66,42,132,99,'Front and back of the dress with the numbers of the pieces'); KK=lambda dx:(lambda z:[(x*.66+dx,y*.92) for x,y in z])
for dx,v in((-32,'f'),(32,'b')):
    straps(p,v,KK(dx),up=9); dress(p,A2,v,NI,T=KK(dx),hl='#7fa9c2')
    if v=='b': ln(p,KK(dx)([(0,TOPB),(0,ZB)]),'#33424d',2); ln(p,KK(dx)([(0,TOPB),(0,ZB)]),'#d9dcdf',.8,'stroke-dasharray="8 11"')
for t_,x,y in((1,-32,4),(2,-20.5,4),(5,-22,-34),(5,-42.2,-34),(3,43,2),(4,36.6,-22),(5,41.8,-34),(5,22,-34)): p.num(x*10,-y*10,t_)
p.num(-14,-330,6,-26.6*10,-31.2*10); lb(p,-32,-50,'front~davanti~vorn'); lb(p,32,-50,'back~dietro~hinten')
PD_['plan']=pl
p=pal('about',-41,34,98,73.5,'Pattern piece 2 drawn in all seven sizes, one inside the other')
for i,s_ in enumerate(sorted(draft.SIZES,reverse=True)):
    c=thin(draft.draft(s_)['sf']['cut'],.5); shp(p,mv(rot(c,90),-8,14),'#fffaf0',.45,['#7c1220','#9b2f38','#b3202a','#40708f','#5b87a3','#7fa9c2','#335c78'][i])
B={k:v for k,v in B.items()}
# ---- the same pictures are used on the web pages and on paper
if __name__=='__main__':
    import dress_text as C
    for s in C.S:
        if s['kind']=='board': assert len(B[s['id']])==len(s['lines']),(s['id'],len(B[s['id']]),len(s['lines']))
        elif s['kind']=='step': assert s['pic'] in PD_
    print(sum(len(v) for v in B.values()),'pictures')
