"""Drafts the summer dress for one set of body measurements (all lengths in cm, y counts up from the waist).

Four panels run from the top edge to the hem. Matching seams get the same length by construction.
python3 draft.py            checks every size
"""
import math
SIZES={n:(80+4*i,64+4*i,88+4*i) for i,n in enumerate((34,36,38,40,42,44,46))}   # bust, waist, hip
SA=1.5; HEM=2.0; APEX=17.8; UB=10.8; GOD=-17.0; SIDE=29.0; FACE=7.0; ZIP=35.0; STRAP=(4.0,52.0); GW=22.0

def spline(P,m0=None,m1=None):
    "smooth x(y) through points sorted by y (monotone cubic), straight beyond the ends"
    P=sorted(P); n=len(P); h=[P[i+1][0]-P[i][0] for i in range(n-1)]; d=[(P[i+1][1]-P[i][1])/h[i] for i in range(n-1)]
    m=[0]*n
    for i in range(1,n-1): m[i]=0 if d[i-1]*d[i]<=0 else 3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    m[0]=d[0] if m0 is None else m0; m[-1]=d[-1] if m1 is None else m1
    def f(y):
        if y<=P[0][0]: return P[0][1]+m[0]*(y-P[0][0])
        if y>=P[-1][0]: return P[-1][1]+m[-1]*(y-P[-1][0])
        i=max(k for k in range(n-1) if P[k][0]<=y); t=(y-P[i][0])/h[i]
        return (2*t**3-3*t*t+1)*P[i][1]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*P[i+1][1]+(t**3-t*t)*h[i]*m[i+1]
    return f
def smooth(g):
    "rounds off the bends: a weighted mean over 3 cm up and down"
    K=[(k*.5,7-abs(k)) for k in range(-6,7)]; memo={}
    def f(y):
        y=round(y,4)
        if y not in memo: memo[y]=sum(w*g(y+d) for d,w in K)/49
        return memo[y]
    return f
def walk(f,y0,y1,s=.02):
    n=max(1,round(abs(y1-y0)/s)); L=0; a=(f(y0),y0)
    for k in range(1,n+1): y=y0+(y1-y0)*k/n; b=(f(y),y); L+=math.dist(a,b); a=b
    return L
def reach(f,y0,L,up):
    "the height where the seam has length L, measured along the curve from y0"
    s=.01 if up else -.01; a=(f(y0),y0); t=0; y=y0
    while True:
        y2=y+s; b=(f(y2),y2); d=math.dist(a,b)
        if t+d>=L: return y+s*(L-t)/d
        t+=d; a=b; y=y2
def bez(a,b,c,d,n=40): return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1)) for t in (k/n for k in range(n+1))]
def length(p): return sum(math.dist(a,b) for a,b in zip(p,p[1:]))
def unit(a,b): d=math.dist(a,b); return ((b[0]-a[0])/d,(b[1]-a[1])/d)

class Edge:
    "one long side of a panel: a curve down to the triangle point, then straight to the hem"
    def __init__(s,pts,flare): s.sg=1 if flare>=0 else -1; s.f=smooth(spline(pts,m0=-flare/SIDE)); s.fl=flare; s.g=GOD
    def master(s,top): s.top=top; s.up=walk(s.f,0,top); s.dn=walk(s.f,0,s.g); s.bust=walk(s.f,0,APEX) if top>APEX else None; return s
    def follow(s,o): s.top=reach(s.f,0,o.up,True); s.g=reach(s.f,0,o.dn,False); s.up,s.dn,s.bust=o.up,o.dn,o.bust; return s
    def pt(s,y): return (s.f(y),y)
    def hem(s): x,y=s.pt(s.g); c=math.hypot(1,s.fl/SIDE); return (x+s.fl/c,y-SIDE/c)
    def curve(s,lo=None,n=120): lo=s.g if lo is None else lo; return [s.pt(s.top+(lo-s.top)*k/n) for k in range(n+1)]
    def line(s): return s.curve()+[s.hem()]       # top to hem
    def at(s,L): return s.pt(reach(s.f,0,L,True)) # L cm above the waist, along the seam
    def tan(s,y): d=(s.f(y+.05)-s.f(y-.05))/.1; n=math.hypot(d,1); return (d/n,1/n)

def offset(pt,qt,d): u=unit(pt,qt); return (pt[0]-u[1]*d,pt[1]+u[0]*d),(qt[0]-u[1]*d,qt[1]+u[0]*d)
def cross(a,b,c,d):
    r=(b[0]-a[0],b[1]-a[1]); s=(d[0]-c[0],d[1]-c[1]); k=r[0]*s[1]-r[1]*s[0]
    if abs(k)<1e-9: return b
    t=((c[0]-a[0])*s[1]-(c[1]-a[1])*s[0])/k; return (a[0]+t*r[0],a[1]+t*r[1])
def cutline(edges):
    "edges go clockwise (y up) as (points, allowance); returns the cutting line around them"
    O=[]
    for p,w in edges:
        q=[p[0]]+[b for a,b in zip(p,p[1:]) if math.dist(a,b)>1e-6]; seg=[offset(a,b,w) for a,b in zip(q,q[1:])]
        o=[seg[0][0]]+[cross(*seg[i],*seg[i+1]) if math.dist(seg[i][1],seg[i+1][0])<w else seg[i][1] for i in range(len(seg)-1)]+[seg[-1][1]]; O.append(o)
    def ext(p,q,d=3): u=unit(p,q); return (q[0]+u[0]*d,q[1]+u[1]*d)
    O=[[ext(o[1],o[0])]+o+[ext(o[-2],o[-1])] for o in O]   # run on past the corners, so that neighbours always cross
    n=len(O); cor=[]
    for i in range(n):            # where the end of one side meets the start of the next
        a,o=O[i-1],O[i]; hit=None
        for u in range(len(a)-2,max(-1,len(a)-60),-1):
            for v in range(0,min(len(o)-1,60)):
                p,q,r_,s=a[u],a[u+1],o[v],o[v+1]; d=(q[0]-p[0])*(s[1]-r_[1])-(q[1]-p[1])*(s[0]-r_[0])
                if abs(d)<1e-12: continue
                t=((r_[0]-p[0])*(s[1]-r_[1])-(r_[1]-p[1])*(s[0]-r_[0]))/d; w=((r_[0]-p[0])*(q[1]-p[1])-(r_[1]-p[1])*(q[0]-p[0]))/d
                if -1e-9<=t<=1+1e-9 and -1e-9<=w<=1+1e-9: hit=(cross(p,q,r_,s),u,v); break
            if hit: break
        cor.append(hit or (cross(a[-2],a[-1],o[0],o[1]),len(a)-2,0))
    R=[]
    for i,o in enumerate(O): R.append(cor[i][0]); R+=o[cor[i][2]+1:cor[(i+1)%n][1]+1]
    return R

def draft(size=None,body=None):
    B,W,H=body or SIZES[size]; b,w,h=B-88,W-72,H-96; t=.05*b
    # widths of the four panels at bust, under the bust, waist and hip; the shares add up to half the body plus ease
    cfR=Edge([(GOD,9.6+.1*h),(0,7.0+.1*w),(UB,7.6+.1*b),(APEX,9.6+.1*b),(25.8+t,8.7+.08*b)],3).master(25.8+t)
    sfS=[(GOD,1.3),(0,-.6),(UB,-.3),(20,0)]; sbS=[(GOD,1.3),(0,-1.5),(UB,-.9),(20,0)]
    sfL=Edge([(GOD,-14.3-.15*h),(0,-12.9-.15*w),(UB,-12.9-.15*b),(APEX,-14.95-.15*b),(25.8+t,-12.45-.13*b)],-3).follow(cfR)
    sfR=Edge(sfS,3).master(20)
    sbR=Edge(sbS,3).follow(sfR)                                                    # the side seam
    sbL=Edge([(GOD,-14.3-.15*h),(0,-12.7-.15*w),(UB,-12.3-.15*b),(17.8,-12.95-.15*b)],-3).master(17.8)
    cbR=Edge([(GOD,9.8+.1*h),(0,6.8+.1*w),(UB,7.4+.1*b),(17.8,8.6+.1*b)],3).follow(sbL)
    cf0=23.4+t; cb0=18.1; P={}
    def hemc(a,A,bb,Bq):  # right hem point to left hem point, square to both sides
        d=math.dist(a,bb)/3; ta=(-A.fl/SIDE,0) if A else (0,0); u=lambda e:(1/math.hypot(1,e/SIDE),(e/SIDE)/math.hypot(1,e/SIDE))
        r=u(A.fl) ; l=u(-Bq.fl) if Bq else (1,0); return bez(a,(a[0]-r[0]*d,a[1]-r[1]*d),(bb[0]+l[0]*d,bb[1]-l[1]*d),bb)
    def square(E,y,sgn,d): tx,ty=E.tan(y); return (E.f(y)+sgn*ty*d,y-sgn*tx*d)
    def panel(k,no,L,R,topc,fold=False,**kw):
        "L: left edge or None for a straight centre line at x=0"
        r=R.line(); hR=R.hem(); hL=L.hem() if L else (0,hR[1]-R.fl/SIDE*hR[0]/2)
        hm=hemc(hR,R,hL,L); l=(L.line() if L else [topc[0],hL])[::-1]
        P[k]=dict(no=no,L=L,R=R,top=topc,right=r,hem=hm,left=l,fold=fold,edges=[(topc,SA),(r,SA),(hm,HEM),(l,0 if fold else SA)],**kw)
        P[k]['cut']=cutline(P[k]['edges']); P[k]['stitch']=topc+r[1:]+hm[1:]+l[1:]
    a,z=(0,cf0),cfR.pt(cfR.top); cft=bez(a,(4.4,cf0),(z[0]-3,z[1]-1.5),z)
    a,z=sfL.pt(sfL.top),sfR.pt(sfR.top); q=square(sfR,sfR.top,-1,5.2); sft=bez(a,(a[0]+3.2,a[1]-2.3),q,z)
    a,z=sbL.pt(sbL.top),sbR.pt(sbR.top); p,q=square(sbL,sbL.top,1,4),square(sbR,sbR.top,-1,4); sbt=bez(a,p,q,z)
    z=cbR.pt(cbR.top); cbt=bez((0,cb0),(3,cb0),square(cbR,cbR.top,-1,3),z)
    panel('cf',1,None,cfR,cft,True); panel('sf',2,sfL,sfR,sft); panel('sb',3,sbL,sbR,sbt); panel('cb',4,None,cbR,cbt,zip=cb0-ZIP)
    # facings: the top 7 cm of each panel
    def facing(k,no,src):
        s=P[src]; L,R=s['L'],s['R']; yR=reach(lambda y:R.f(-y),-R.top,FACE,True); yR=-yR
        if L: yL=-reach(lambda y:L.f(-y),-L.top,FACE,True); pL=L.pt(yL); l=L.curve(yL)
        else: pL=(0,s['top'][0][1]-FACE); l=[s['top'][0],pL]
        pR=R.pt(yR); T=s['top']; n=len(T)-1
        low=[(T[i][0]+(pL[0]-T[0][0])*(1-i/n)+(pR[0]-T[-1][0])*i/n,T[i][1]+(pL[1]-T[0][1])*(1-i/n)+(pR[1]-T[-1][1])*i/n) for i in range(n+1)][::-1]
        r=R.curve(yR); E=[(T,SA),(r,SA),(low,0),(l[::-1],0 if s['fold'] else SA)]
        P[k]=dict(no=no,src=src,L=L,R=R,top=T,right=r,hem=low,left=l[::-1],fold=s['fold'],edges=E,cut=cutline(E),stitch=T+r[1:]+low[1:]+l[::-1][1:])
    # the triangle: straight sides as long as the open part of the seams, round hem
    an=math.asin(GW/2/SIDE); arc=[(SIDE*math.sin(an-2*an*k/30),-SIDE*math.cos(an-2*an*k/30)) for k in range(31)]
    E=[([(0,0),arc[0]],SA),(arc,HEM),([arc[-1],(0,0)],SA)]; c=cutline(E); i=max(range(len(c)),key=lambda k:c[k][1]); tp=c[i]; y=SA
    sl=lambda q:(tp[0]+(q[0]-tp[0])*(tp[1]-y)/(tp[1]-q[1]),y); c=c[:i]+[sl(c[i-1]),sl(c[(i+1)%len(c)])]+c[i+1:]
    P['go']=dict(no=5,edges=E,cut=c,stitch=[(0,0),*arc,(0,0)],fold=False,right=E[0][0],left=E[2][0],hem=arc)
    sw,sl_=STRAP; P['st']=dict(no=6,cut=[(0,0),(sw,0),(sw,-sl_),(0,-sl_)],stitch=[],fold=False)
    facing('fcf',7,'cf'); facing('fsf',8,'sf'); facing('fsb',9,'sb'); facing('fcb',10,'cb')
    return P

def check(size=None,body=None):
    P=draft(size,body); r=[]
    for a,A,b,Bq in(('cf','right','sf','left'),('sf','right','sb','right'),('sb','left','cb','right')):
        for x,y in((a,b),('f'+a,'f'+b)):
            la,lb=length(P[x][A]),length(P[y][Bq]); r.append(abs(la-lb))
    for k in('cf','sf','sb','cb'):
        for E in(P[k]['L'],P[k]['R']):
            if E: r.append(abs(math.dist(E.pt(E.g),E.hem())-SIDE))
    B,W,H=body or SIZES[size]; wd=lambda y:2*sum((P[k]['R'].f(y)-(P[k]['L'].f(y) if P[k]['L'] else 0)) for k in('cf','sf','sb','cb'))
    hem=2*sum(length(P[k]['hem']) for k in('cf','sf','sb','cb'))+6*length(P['go']['hem'])
    return max(r),wd(APEX)-B,wd(0)-W,wd(GOD)-H,hem,P
if __name__=='__main__':
    for s in SIZES:
        e,b,w,h,hem,P=check(s); print(s,f'largest seam difference {e*10:.2f} mm, room at bust {b:.1f}, waist {w:.1f}, hip {h:.1f}, hem {hem:.0f} cm, front length {P["cf"]["R"].up+17+29:.1f}')
