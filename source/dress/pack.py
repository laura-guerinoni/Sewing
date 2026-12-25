"""Places the pieces: on A4 sheets for the paper pattern, and on folded fabric for the cutting plan."""
import math
from draft import *
R=.5  # raster in cm
def bbox(p): xs=[a for a,_ in p]; ys=[b for _,b in p]; return min(xs),min(ys),max(xs),max(ys)
def place(p,rot):
    "piece with y down, moved to 0,0; rot turns it upside down. Returns (points, transform)"
    q=[(-a,b) if rot else (a,-b) for a,b in p]; x0,y0,x1,y1=bbox(q); return x0,y0,x1-x0,y1-y0
def tf(rot,x0,y0,X,Y): return (lambda p:((-p[0] if rot else p[0])-x0+X,(p[1] if rot else -p[1])-y0+Y))
def mask(p,rot,gap):
    "rows of bits covered by the piece, a little fatter by the gap"
    x0,y0,w,h=place(p,rot); q=[tf(rot,x0,y0,0,0)(a) for a in p]; n=len(q); H=int(h/R)+2; M=[]
    for j in range(H):
        lo,hi=1e9,-1e9
        for yy in (j*R,(j+.5)*R,(j+1)*R):
            for i in range(n):
                a,b=q[i-1],q[i]
                if min(a[1],b[1])<=yy<=max(a[1],b[1]):
                    x=a[0] if a[1]==b[1] else a[0]+(yy-a[1])*(b[0]-a[0])/(b[1]-a[1]); lo,hi=min(lo,x),max(hi,x)
                    if a[1]==b[1]: lo,hi=min(lo,b[0]),max(hi,b[0])
        M.append((lo,hi))
    g=int(math.ceil(gap/R)); rows=[]
    for j in range(H):
        s=[m for m in M[max(0,j-g):j+g+1] if m[0]<1e8]
        if not s: rows.append(0); continue
        a=max(0,int(min(m[0] for m in s)/R)); b=int(max(m[1] for m in s)/R)+1+g; rows.append(((1<<(b-a))-1)<<a)
    return rows,w,h
def pack(items,limit,along,gap,fold=()):
    """items: (key, cut points). limit: size across. along 'x' fills a strip of height limit to the right (paper),
    'y' fills a strip of width limit downwards (fabric)."""
    G={}; out=[]; far=0
    for k,p in items:
        best=None
        for rot in ((False,) if k.rstrip('0123456789') in fold else (False,True)):
            m,w,h=mask(p,rot,gap); A=(limit-(h if along=='x' else w)); 
            if A<0: continue
            steps=[0] if (along=='y' and k.rstrip('0123456789') in fold) else [i for i in range(int(A/R)+1)]
            if along=='x' :
                for y in steps[::2]:
                    x=0
                    while any(G.get(y+j,0)&(r<<x) for j,r in enumerate(m) if r): x+=1
                    s=(x*R+w,x,y)
                    if best is None or s<best[0]: best=(s,rot,x,y,w,h,m)
            else:
                for x in steps[::2] if len(steps)>1 else steps:
                    y=0
                    while any(G.get(y+j,0)&(r<<x) for j,r in enumerate(m) if r): y+=1
                    s=(y*R+h,y,x)
                    if best is None or s<best[0]: best=(s,rot,x,y,w,h,m)
        s,rot,x,y,w,h,m=best
        for j,r in enumerate(m): G[y+j]=G.get(y+j,0)|(r<<x)
        x0,y0,_,_=place(p,rot); out.append((k,rot,tf(rot,x0,y0,x*R,y*R),x*R,y*R,w,h)); far=max(far,s[0])
    return out,far
FOLD=('cf','fcf')
def paper(P,rows=3,tw=18.6,th=27.3):
    best=None
    for order in ('cf sf sb cb go fsf fsb fcf fcb st','cf cb sf sb go fsf fsb fcf fcb st','sf sb cf cb go fsf fsb fcf fcb st','cf sf cb sb st go fsf fsb fcf fcb','sf cf sb cb st go fsb fsf fcb fcf'):
        o,L=pack([(k,P[k]['cut']) for k in order.split()],rows*th-.8,'x',.5); o=[(k,r,(lambda T:lambda p:(T(p)[0]+.4,T(p)[1]+.4))(T),x+.4,y+.4,w,h) for k,r,T,x,y,w,h in o]; used=set()
        for k,rot,T,*_ in o:
            q=[T(a) for a in P[k]['cut']]
            for a,b in zip(q,q[1:]+q[:1]):
                for t in range(11): used.add((int((a[0]+(b[0]-a[0])*t/10)/tw),int((a[1]+(b[1]-a[1])*t/10)/th)))
            x0,y0,x1,y1=bbox(q); c=((x0+x1)/2,(y0+y1)/2); used.add((int(c[0]/tw),int(c[1]/th)))
        if best is None or (len(used),L)<best[0]: best=((len(used),L),o,sorted(used,key=lambda u:(u[1],u[0])))
    return best[1],best[2],best[0][1]
def fabric(P,width=140):
    "cutting plan on fabric folded once along its length; every piece lies on both layers"
    best=None; W=width/2-1
    for order in ('cf sf sb cb go1 go2 go3 fcf fsf fsb fcb st','cf sf sb go1 cb go2 go3 fcf fsf fsb fcb st','cf sb sf cb st go1 go2 go3 fsf fsb fcf fcb','cf sf cb sb go1 go2 go3 st fcf fsf fsb fcb','cf cb sf st sb go1 go2 go3 fcf fsf fsb fcb','cf sf sb st cb go1 go2 go3 fsf fcf fsb fcb','cf sf sb cb st go1 go2 go3 fsf fcf fsb fcb'):
        o,L=pack([(k,P[k.rstrip('0123456789')]['cut']) for k in order.split()],W,'y',.5,FOLD)
        if best is None or L<best[1]: best=(o,L)
    return best
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    def go(s): P=draft(s); o,u,L=paper(P); f,FL=fabric(P); return s,len(u),max(a for a,_ in u)+1,L,FL
    import sys
    for s in SIZES: print(*go(s))
