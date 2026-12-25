"""The step-by-step pages: one square picture for each step, in the same order as the lines in content.py."""
from pics import *
from art import *
LN={'en':0,'it':1,'de':2}[LANG]
SK='#e3b08f';SKL='stroke="#8f5f45" stroke-width="1.6" stroke-linejoin="round"'
class Pan(Pic):
    def __init__(s,x,y,w): s.x,s.y,s.w,s.h,s.u,s.o,s.label=x,y,w,w,w/62,[],''
    def lab(s,x,y,t,tx=None,ty=None):
        t=t.split('~'); t=t[min(LN,len(t)-1)]; fs=4.2*s.u; L=t.split('|'); w=max(sum(.33 if q in "iljtf.,'|I 1" else .82 if q in 'mwMW' else .58 for q in l) for l in L)*fs+3*s.u; h=(len(L)*4.9+1.7)*s.u; m=1.4*s.u; x=min(max(x,s.x+w/2+m),s.x+s.w-w/2-m); o=''
        if tx is not None: o+=li(f'M{f(x)} {f(y)}L{f(tx)} {f(ty)}','#fff',s.u*1.3)+li(f'M{f(x)} {f(y)}L{f(tx)} {f(ty)}',INK,s.u*.55)+ci(tx,ty,s.u*1.2,RED,f'stroke="#fff" stroke-width="{f(s.u*.4)}"')
        o+=re(x-w/2,y-h/2,w,h,'#fffaf4',1.6*s.u)
        for i,l in enumerate(L): o+=f'<text x="{f(x)}" y="{f(y-h/2+(i*4.9+4.65)*s.u)}" text-anchor="middle" font-size="{f(fs)}" class="l" fill="{INK}">{l}</text>'
        return s(o)
    def turn(s,cx,cy,r,a0,a1,ry=None):
        ry=ry or r; return s.arr(f'M{ps(pol(cx,cy,r,a0,ry))}A{f(r)} {f(ry)} 0 {int(abs(a1-a0)>180)} {int(a1<a0)} {ps(pol(cx,cy,r,a1,ry))}')
    def badge(s,g,at='br'):
        r=8.6*s.u; x=s.x+(s.w-r-2*s.u); y=s.y+(s.w-r-2*s.u if at=='br' else r+2*s.u); return s(f'<g transform="translate({f(x)} {f(y)}) scale({r/30:.3f})">{ci(0,0,29,"#fffaf4",f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}2.5{chr(34)}")}{g}</g>')
    def ok(s,x,y,r,yes=True):
        g=li('M-9 1L-3 8L10-8','#fff',5) if yes else li('M-8-8L8 8M8-8L-8 8','#fff',5)
        return s(f'<g transform="translate({f(x)} {f(y)}) scale({r/20:.3f})">{ci(0,0,20,"#2f6b3c" if yes else RED,"stroke=%s#fff%s stroke-width=%s3%s"%((chr(34),)*4))}{g}</g>')
    def fing(s,x,y,rot=0,k=1): return s(fing(x,y,rot,k))
    def pinch(s,x,y,rot=0,k=1): return s(f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({k})">{fing(-5,2,38,1,False)}{fing(5,2,-38,1)}</g>')
    def svg(s,n,x='aria-hidden="true"'):
        r=5.4*s.u; cx,cy=s.x+r+2*s.u,s.y+r+2*s.u
        num=ci(cx,cy,r,INK,f'stroke="#fff" stroke-width="{f(s.u*.7)}"')+f'<text x="{f(cx)}" y="{f(cy+2.45*s.u)}" text-anchor="middle" font-size="{f((7 if n<10 else 6)*s.u)}" class="l" fill="#fff">{n}</text>'
        return f'<svg viewBox="{f(s.x)} {f(s.y)} {f(s.w)} {f(s.w)}" {x}>{re(s.x,s.y,s.w,s.w,"var(--pic)")}{"".join(s.o)}{num}</svg>'
def fing(x,y,rot=0,k=1,nail=True):
    "a fingertip; it points down, and its tip is at x, y"
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({k})">'+pa('M-11-92L-9.5-10Q-9 0 0 0Q9 0 9.5-10L11-92Z',SK,SKL)+(pa('M-5.5-17Q-6-4 0-3.5Q6-4 5.5-17Q0-20-5.5-17Z','#f8e2d5','stroke="#b98a70" stroke-width="1"') if nail else '')+'</g>'
def scis(x,y,rot=0,k=1):
    "scissors; the blades meet at x, y and point right"
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({k})">'+pa('M14-9L-34 6L-38 0Z','url(#gs)','stroke="#4c5156"')+pa('M14 9L-34-6L-38 0Z','url(#gs)','stroke="#4c5156"')+ci(-52,-13,11,'none','stroke="#c4161f" stroke-width="7"')+ci(-52,13,11,'none','stroke="#c4161f" stroke-width="7"')+ci(-32,0,3,INK)+'</g>'
PLUG=re(-26,-15,34,30,'#2b2d30',6)+re(8,-9,15,5,'url(#gs)',1)+re(8,4,15,5,'url(#gs)',1)+li('M-26 0Q-60 0-66 34','#2b2d30',9)
NOPLUG=f'<g transform="translate(8 -2) scale(.62)">{PLUG}</g>'+li('M-19 19L19-19',RED,5)
def wall(into):
    p=Pan(0,0,200)(re(118,34,66,96,'#fffaf4',9,'stroke="#c9a872" stroke-width="2"'),ci(151,82,23,'#efe3d6','stroke="#c9a872" stroke-width="2"'),ci(151,73,3.4,INK),ci(151,91,3.4,INK))
    p(f'<g transform="translate({96 if into else 66} 82) scale(1.15)">{PLUG}</g>'); return p.arr('M50 150H104') if into else p.arr('M104 150H50')
def H(x,y,w): return Pan(x,y,w).use('H')
def towards(t='towards you~verso di te~zu dir hin',full=False):
    p=H(300,72,400); p.turn(500,272,104,28,350 if full else 152); return p.lab(500,440,t)
def knob(ccw=True): p=H(392,164,216); return p.turn(500,272,70,-20,200) if ccw else p.turn(500,272,70,200,-20)
def E(x,y,w,up=True,lift=True): return Pan(x,y,w).use('E').use('Es').use('En').use('Eh')(takeup(up),lifter(lift))
def liftE(t='lever up~leva su~Hebel hoch'):
    p=E(250,192,400); p.arr('M312 384V312'); p.arr('M600 578V518'); return p.lab(440,224,t,366,288)
def lever(): 
    p=Pan(478,120,220).use('E').use('Es').use('En').use('Eh')(f'<g opacity=".35">{takeup(False)}</g>',takeup()); p.arr('M668 312V228'); return p.lab(600,146,'lever at the top~leva in alto~Hebel ganz oben',642,196)
def ns(foot=-14,cl=0,nd=True,cloth='',view=(88,44,240),behind=False):
    a=[ns_plate(),ns_bar()]+([ns_clamp(cl,nd)] if behind else [])+[cloth,ns_foot(foot)]+([] if behind else [ns_clamp(cl,nd)])+[ns_top()]; return Pan(*view)(*a)
def nf(view,foot=-14,cl=0): return Pan(*view).use('NP')(nf_bar(),nf_foot(foot),nf_clamp(cl)).use('NH')
def BOB(x,y,fill=0,k=1): return bobside(x,y,fill,k)
import content as _C
B={}; START=_C.START
def kneep(press=True,t=None):
    "a leg beside the knee lever: pressing it to the right, or letting go"
    d=0 if press else -34; p=Pan(690,640,520).use('F')(re(-200,887,1700,44,'url(#gw)'),re(912,770,28,24,'url(#gv)',5,ST),li(f'M926 786L{926+(46 if press else 0)} 1060','#5c6166',20)+li(f'M922 786L{922+(46 if press else 0)} 1060','#d9dcdf',6),f'<g transform="rotate({-10 if press else 0} 926 1000)">{re(906+(46 if press else 0),1000,40,120,"url(#gb)",16)}</g>')
    x=46 if press else -24; p(pa(f'M600 1000H{850+x}Q{906+x} 1006 {906+x} 1062Q{906+x} 1120 {850+x} 1126H600Z','#5b7186','stroke="#3c4d5c" stroke-width="3"'))
    p.arr('M1010 1064H1136') if press else p.arr('M868 1062H748'); return p.lab(1060,960,t) if press else p.lab(1060,990,t)
# ---- first set-up
def plate(t,yes):
    p=Pan(0,0,200)(re(22,58,156,84,'url(#gt)',8,'stroke="#5c6166" stroke-width="2.5"'),''.join(screw(x,y,5) for x in(34,166) for y in(70,130)),f'<text x="100" y="112" text-anchor="middle" font-size="{34 if len(t)<8 else 28}" class="l" fill="#1d1f21">{t}</text>'); return p.ok(160,164,20,yes)
p=H(140,132,720); p.ring(501,755,66); p.lab(500,560,'voltage plate~targhetta~Schild',501,692); B['volt']=[p,plate('220–230 V',True),plate('110–125 V',False)]
MT=re(58,70,112,58,'url(#gp)',14,'stroke="#8d544d" stroke-width="2"')+re(66,78,88,42,'url(#gc)',14,'stroke="#8f7247" stroke-width="1.5"')+re(66,92,56,26,'#fbf0d8',8,'stroke="#8f7247" stroke-width="1.2"')+re(154,84,9,30,'url(#gp)',3,'stroke="#8d544d"')
p=Pan(0,0,200)(re(-10,-10,192,160,'#b98657',3),re(-10,146,192,8,'#94643b'),re(178,-10,6,164,'#94643b'),MT); p.lab(100,178,'you sit here~tu siedi qui~hier sitzt du'); p.ring(178,146,15)
q=H(-120,560,500); q(li('M-25 820V880M280 820V880','#fff',9)+li('M-25 820V880M280 820V880',INK,4)+li('M-10 836H265',INK,5)+pa('M-25 836L2 824V848ZM280 836L253 824V848Z',INK)); q.lab(127,776,'12–13 cm')
r=H(-210,600,600)(KNEE); r.lab(110,1130,'your knee~il ginocchio~dein Knie',-60,1030); B['table']=[p,q,r]
TBL=re(-200,887,1700,44,'url(#gw)')
p=Pan(700,540,370)(TBL).use('F'); p.ring(925,772,46); p.lab(860,610,'slot~attacco~Öffnung',925,724)
q=H(-160,640,540)(knee(-46)); q.arr('M110 700H230'); 
r=kneep(True,'further = faster~di più = più veloce~weiter = schneller'); _=Pan(690,640,520).use('F')(TBL,re(912,770,28,24,'url(#gv)',5,ST),li('M926 786V1060','#5c6166',20)+li('M922 786V1060','#d9dcdf',6),re(906,1000,40,120,'url(#gb)',16)); B['knee']=[p,q,r]
p=H(410,640,330)(PLUGM); p.arr('M716 700H636'); B['cable']=[liftE(),p,wall(True)]
p=Pan(0,0,200)(re(-10,132,220,80,'url(#gc)'),li('M-10 132H210',SEAM,2),el(92,150,15,8,'#8d9298'),el(92,150,10,5,'#d6202c'),f'<g transform="translate(140 58) rotate(-128) scale(1.25)">{OIL}</g>'); p.drop(92,122,1.4)
q=ns(); q.arr('M284 120V178'); q.arr('M308 178V120'); q.lab(208,266,'no thread, no cloth~senza filo e stoffa~ohne Faden und Stoff'); OILP=p; B['run']=[wall(True),liftE(),kneep(True,'press: it runs~premi: parte~drücken: läuft'),kneep(False,'let go: it stops~lascia: si ferma~loslassen: stoppt')]
p=liftE().badge(NOPLUG,'tr')
q=Pan(68,48,180)(ns_bar(),ns_clamp(-2,False),ns_top(),screw(148,150,18,35,'url(#gb)')); q.turn(148,150,34,-60,150); q.lab(176,208,'loosen~allenta~lösen')
r=Pan(92,46,210)(ns_plate(),ns_bar(),ns_clamp(-2,False),ns_top(),screw(148,150,18,35,'url(#gb)'),foot2(48,-6)); r.arr('M288 118H222'); r.lab(200,242,'from the front~da davanti~von vorne')
t=ns(-14,-2,False,view=(68,48,200)); t.turn(148,136,34,150,-60); t(f'<g transform="translate(236 204) scale(.9)">{SCR}</g>'); t.lab(150,232,'tighten~stringi~festziehen'); B['foot']=[p,q,r,t]
p=nf((140,28,170)); p.lab(240,160,'loosen~allenta~lösen',252,96); 
q=Pan(98,40,220)(ns_plate(),ns_bar(),ns_foot(-14),tr(needle(214,104,116),0,28),ns_clamp(0,False),ns_top()); q.arr('M252 226V160'); q.lab(196,246,'flat side to the back~lato piatto dietro~flache Seite hinten',210,164)
r=nf((140,28,170)); r.lab(240,160,'tighten~stringi~festziehen',252,96); B['needle']=[towards().badge(NOPLUG,'tr'),p,q,r]
p=H(300,72,400); [p.fing(622,y,a,1.7) for y,a in((214,72),(262,86),(312,100))]; p.fing(388,300,-82,1.9)
q=Pan(30,-130,1080).use('F').use('Fs').use('Fn'); q.arr('M1042 180V350'); q.lab(420,720,'needle stays still~l’ago sta fermo~Nadel steht still',226,570); B['knob']=[p,knob(),q]
p=Pan(0,0,200)(BOB(100,172,0,1.55)); p.bt('M-6 160Q60 150 106 138Q131 130 131 100'); p.bt('M133 86L148 14'); p.arr('M176 84V30'); p.lab(140,186,'from the inside~da dentro~von innen',131,116)
q=Pan(76,42,200)(windbase(),BOB(176,160)); q.bt('M190 98L198 50'); q.arr('M250 112V172'); q.lab(150,226,'holes on top~fori in alto~Löcher oben',148,104)
r=Pan(84,22,298)(windbase(),BOB(176,200)); r.bt('M190 138L200 70'); r.fing(150,172,-90,1.1); r.arr('M222 104H318'); r.lab(290,276,'handwheel~volantino~Handrad',362,220)
t=Pan(66,30,210)(windbase()); t.bt('M60 176L166 170'); t(BOB(176,200,4)); t.bt('M190 138L204 78'); t.pinch(205,78,12,.8); t.turn(176,212,60,200,340,16); t.lab(126,120,'hold~tieni~halten',196,106); B['wind']=[p,q,r]
h=Pan(66,30,210)(windbase()); h.bt('M60 176L132 172'); h(BOB(176,200)); h.bt('M190 138L204 78'); h.pinch(205,78,12,.8); h.lab(118,120,'straight up~dritto in su~senkrecht',196,106)
w=Pan(84,22,298)(windbase()); w.bt('M80 178L160 172'); w(BOB(176,200,5)); w.bt('M190 138L196 60'); w.turn(176,214,66,200,340,18); w.arr('M352 100V190'); w.lab(286,52,'the wheel turns the bobbin~il volantino gira la spolina~das Rad dreht die Spule' if LN==9 else 'wheel turns~il volantino gira~Handrad dreht sich',352,128)
B['wind2']=[wall(True),h,kneep(True,'press: it starts~premi: parte~drücken: startet'),w]
p=Pan(66,40,210)(windbase()); p.bt('M60 176L160 170'); p(BOB(176,200,6)); p.bt('M190 138L200 92'); p(scis(196,118,8,1.05)); p.lab(176,232,'cut here~taglia qui~hier abschneiden')
q=Pan(60,40,220)(windbase()); q.bt('M50 172L130 166'); q(BOB(176,200,25))
r=Pan(50,20,230)(windbase(150),BOB(150,140,26)); r.arr('M226 130V70'); r.arr('M206 236H136'); 
sp=Pan(560,-70,260).use('F').use('Fs'); sp=Pan(560,-70,260).use('F')(FSPOOL.replace('#c4212c','#1f5fa8').replace('#8f1620','#123f73')); sp.bt('M668 92L540 100'); sp.fing(689,68,-14,1.15); sp.lab(690,166,'press lightly~premi piano~leicht drücken')
q.lab(200,76,'full: it stops~piena: si ferma~voll: sie stoppt',190,134)
B['full']=[p,kneep(True,'press again~premi ancora~wieder drücken'),sp,q]
u=Pan(66,20,220)(windbase(),BOB(176,150,26)); u.arr('M262 130V62'); u.bt('M60 176L104 172'); u(scis(116,172,180,.62))
v=Pan(50,30,230)(windbase(150)); v.arr('M262 150H188')
m=Pan(30,-130,1080).use('F').use('Fs').use('Fn'); m.arr('M1042 180V350'); m.arr('M170 700V600'); m.arr('M250 600V700'); m.lab(560,730,'needle moves~l’ago si muove~Nadel bewegt sich',236,560)
B['off']=[u,v,knob(False),m]
p=liftE('foot up~piedino su~Fuß oben')
q=Pan(58,56,262)(arm()); q.lab(200,274,'cover~coperchio~Deckel',200,134)
COV=pa('M108 116H292L304 126H96Z','url(#gt)','stroke="#6b7076" stroke-width="1.5"')+pa('M96 126H304V131H96Z','#8d9298')
r=Pan(58,30,280)(arm('half'),COV); r.fing(200,120,0,1); r.arr('M250 50V98'); r.arr('M80 178V136'); r.lab(200,272,'front edge up~davanti si alza~vorne geht hoch'); B['open']=[p,q,r]
p=Pan(0,0,200)(BOB(100,150,16,1.25)); p.fing(48,128,-68,1.25); p.fing(152,128,68,1.25); p.bt('M121 128Q150 190 210 186'); p.lab(120,30,'holes up~fori in su~Löcher oben',122,72)
q=Pan(62,24,280)(arm('open',True,False)); q(BOB(198,128,14,.86)); q.bt('M214 108Q300 120 350 176'); q.arr('M262 72V122'); q.lab(284,238,'15 cm',318,142)
r=Pan(74,16,252).use('HT'); a=pol(200,146,52,38); r.bt(f'M{ps(a)}L178 6'); r.turn(200,146,46,190,340); r.arr('M236 72L218 28'); r.lab(200,250,'it turns this way~gira così~sie dreht sich so'); B['drop']=[p,q,r]
def HT(v=(80,22,250)): return Pan(*v).use('HT')
def slot(p): x,y=BC; return p.bt(f'M{ps(pol(x,y,52,38))}L{ps(pol(x,y,77,100))}L{ps(pol(x,y,150,104))}')
p=HT(); p.bt(f'M{ps(pol(200,146,52,38))}L178 6'); p.fing(206,150,-38,1.5)
q=slot(HT()); q.lab(150,250,'slot~fessura~Schlitz',*pol(200,146,78,100)); q.arr('M262 52L222 40')
r=bobth(HT((96,22,250))); r.turn(200,146,54,104,50); r.lab(236,250,'spring~molla~Feder',*pol(200,146,81,52))
t=bobth(HT((116,22,260))); t.arr('M296 128L356 104'); t.fing(200,150,20,1.2); t.lab(260,258,'light drag~leggera resistenza~leichter Zug'); B['spring']=[p,q,r,t]
p=E(288,92,190); p.th('M344 160L392 178Q400 168 408 178Q402 206 400 300'); p.arr('M352 142L382 154'); p.lab(420,126,'from below~dal basso~von unten',400,172)
q=E(286,140,300); q.th('M344 160L392 178Q400 168 408 178Q400 206 400 250Q402 320 424 410Q428 426 434 438'); q.arr('M446 270Q446 320 460 366'); sq=Pan(560,-90,280).use('F').use('Fs'); sq.arr('M752-60V20'); sq.th('M668 92L540 100'); sq.lab(690,168,'towards the machine~verso la macchina~zur Maschine hin' if LN==9 else 'on a back pin~su un perno dietro~hinterer Stift',689,60)
B['thr0']=[liftE(),lever(),sq]
g=Pan(120,-110,640).use('F').use('Fs'); g.th('M668 92L182 116'); g.arr('M600 40H400'); g.lab(330,-50,'hook~gancio~Haken',182,112)
B['thr1']=[g,p,q]
def N4(v,d,bar=True):
    p=nf(v); p.th(d); return p(re(188,99,52,5,'#8d9298',1)) if bar else p
p=N4((150,-6,128),'M236-6L212 54Q207 62 214 72',False); p.lab(214,106,'upper guide~guida in alto~obere Führung',214,60)
q=N4((150,40,128),'M236-6L212 54Q207 62 214 72L214 97',True); q.th('M214 106L215 180'); q.lab(214,146,'behind the bar~dietro la barra~hinter dem Bügel',232,102)
r=N4((150,112,128),'M214 106L217 182L213.5 195'); r.th('M211 200Q196 214 160 220',False); r.lab(232,146,'front to back~da davanti a dietro~von vorne nach hinten' if LN<1 else '~da davanti~von vorne'); r.arr('M250 196H226')
t=N4((40,70,230),'M214 106L217 182L213.5 195'); t.th('M211 200Q170 220 84 214',False); t.pinch(80,214,-80,.8); t.arr('M160 186H100'); t.lab(140,262,'15 cm'); B['thr4']=[p,q,r,t]
def PU(v): p=nf(v,-20,-6); return p.th('M236-6L212 50Q207 58 214 66L213.5 190Q180 210 60 190')
p=PU((20,50,250)); p.pinch(66,191,-70,.9); p.lab(130,266,'hold loosely~tieni senza tirare~locker halten')
q=towards('one full turn~un giro intero~eine ganze Umdrehung',True)
r=PU((96,96,216)); r.bt('M208 262Q196 232 206 214Q216 198 222 216Q226 240 214 262'); r.arr('M252 262V214'); r.arr('M176 182L124 178'); r.lab(214,292,'blue loop~asola blu~blaue Schlaufe',212,250)
t=ns(-14,0,view=(12,54,240)); t.th('M210 200Q150 226 60 216L-8 210'); t.bt('M200 238Q130 226 50 224L-8 222'); t.arr('M96 184H40'); t.lab(110,272,'15 cm, to the back~15 cm, dietro~15 cm, nach hinten'); B['pull']=[p,q,r,t]
p=ns(8,0,cloth=fab()); p.arr('M288 132V188'); p.lab(208,262,'two layers~due strati~zwei Lagen',290,230)
q=towards('2 stitches~2 punti~2 Stiche')
r=ns(8,18,cloth=fab(),view=(128,44,240),behind=True); r.th('M210 218H100'); r.fing(312,222,28,1.1); r.arr('M250 262H184')
a0=ctl0=None
TESTP=(p,q,r)
def patch(p): return p(re(18,46,164,122,CLO,3),pa('M182 104V168H104Z',CLB),pa('M182 104L104 168L126 108Z','#93b0c2','stroke="#4d6b80" stroke-width="1.2"'))
t=patch(Pan(0,0,200)); t(li('M26 82H176','#fff',6)+li('M26 82H176',RED,3.4,'stroke-dasharray="13 6"')+li('M124 118L152 140',BLUE,0)+li('M126 122L150 128',BLUE,3.4,'stroke-dasharray="9 5"')); t.lab(110,60,'top~sopra~oben'); t.lab(130,184,'underneath~sotto~unten',140,126); SEAMBOTH=t
# ---- everyday sewing
def ctl(v,*a): return Pan(*v)(controls(*a))
W0=lambda: ctl((14,178,142),2.5,0,0)
def LEN(v,a=2.5,vw=(232,6,150)): y=ly(v); p=ctl(vw,v,0,0); p.ring(lx(y)+62,y,22); return p
p=Pan(0,0,200)(disc(104,96,.92)); p.ok(150,150,24,False)
q=W0(); q.arr('M144 292H86'); q.ring(60,257,13)
r=ctl((184,178,142),2.5,0,0); r.arr('M224 214Q256 200 290 214'); r.lab(256,240,'needle in the middle~ago al centro~Nadel in der Mitte',256,272)
t=LEN(2.5); t.lab(262,134,'2 – 3½'); B['set1']=[p,q,r,t]
s0=Pan(0,0,200)(inset(74,8,118,86,268,42,140,controls(2,0,0)),inset(8,106,184,86,14,234,186,controls(2,0,0))); s0.ring(153,50,14); s0.ring(54,130,12); s0.lab(40,72,'length 2~lunghezza 2~Länge 2'); s0.lab(134,180,'width 0~larghezza 0~Breite 0')
s1=ns(-14,0,cloth=fab(222)); s1.th('M210 200Q170 212 92 214',False); s1.arr('M176 262H110'); s1.lab(250,262,'two layers~due strati~zwei Lagen')
s2=ns(-14,20,cloth=fab(),behind=True); s2.arr('M288 120V190'); s2.lab(220,262,'needle down~ago giù~Nadel nach unten',214,228)
s3=ns(8,20,cloth=fab(),behind=True); s3.arr('M288 132V190'); s3.lab(208,262,'foot down~piedino giù~Fuß unten')
B['test0']=[s0,s1,s2,s3]
B['test']=[TESTP[1],kneep(True,'press: it sews~premi: cuce~drücken: näht'),TESTP[2],kneep(False,'let go: it stops~lascia: si ferma~loslassen: stoppt')]
def topseam(p,y0,y1,x=100,c=RED): return p(li(f'M{x} {y0}V{y1}','#fff',7)+li(f'M{x} {y0}V{y1}',c,4,'stroke-dasharray="13 6"'))
def topc(c=CLO,g=''): return Pan(0,0,200)(re(30,14,142,176,c,3),g)
p=topseam(topc(),24,96); p(ci(100,102,6,INK,'stroke="#fff" stroke-width="2"')); p.arr('M136 34V96'); p.lab(100,164,'needle down~ago giù~Nadel unten',100,104)
q=ctl((214,26,194),-2.5,0,0); q.arr(f'M{f(lx(76)+62)} 82V152'); q.lab(300,46,'backwards~indietro~rückwärts')
r=topseam(topc(),24,96); topseam(r,30,96,108); r.arr('M142 96V34'); r.lab(100,164,'same stitches~stessi punti~dieselben Stiche')
t=ctl((214,26,194),2.5,0,0); t.arr(f'M{f(lx(176)+62)} 176V106'); t.lab(300,206,'forwards~avanti~vorwärts'); B['rev']=[p,q,r,t]
dn=lambda f_: ns(f_,20,cloth=fab(),behind=True)
p=dn(8); p.lab(230,262,'needle in the cloth~ago nella stoffa~Nadel im Stoff',214,228)
q=dn(-14); q.arr('M288 190V132')
r=Pan(40,14,290)(cloth(),li('M180 40V170','#fff',6)+li('M180 40V170',RED,3.6,'stroke-dasharray="12 6"'),tr(foottop(),0,72),ci(180,172,7,INK,'stroke="#fff" stroke-width="2"')); r.turn(180,172,96,-10,-80)
t=dn(8); t.arr('M288 132V190'); B['corner']=[p,q,r,t]
q=ns(-14,0,cloth=fab(222,x1=196)); q.th('M210 200Q204 214 196 222',False); q.bt('M206 236Q200 232 196 230'); q.arr('M176 262H110'); q.arr('M288 190V132')
r=ns(-14,0,cloth=fab(222,x1=92),view=(44,34,190)); r.th('M212 200Q170 214 92 224',False); r.th('M92 224Q92 120 122 66'); r.bt('M92 230Q86 120 118 62'); r.lab(196,212,'cut here~taglia qui~hier schneiden',123,66)
t=ns(-14,0,view=(12,54,240)); t.th('M210 200Q150 222 60 212L30 208'); t.bt('M200 238Q130 226 50 222L30 220'); t.lab(100,176,'15 cm',90,214); B['finish']=[lever(),q,r,t]
p=Pan(0,0,200)(inset(66,8,126,86,266,82,140,controls(0,0,0)),inset(8,106,184,86,14,234,186,controls(0,0,0))); p.ring(149,48,14); p.ring(54,130,12)
q=Pan(0,0,200)(disc(100,114,.72)); q.fing(42,124,-66,1.2); q.fing(158,124,66,1.2); q.lab(118,34,'pattern up~motivo in su~Muster oben',84,112)
r=Pan(76,2,270)(axle(200,200),disc(200,74)); r(li('M254 70L262 220',RED,2.4,'stroke-dasharray="6 5"')); r.arr('M112 108V176'); r.lab(256,254,'pin~perno~Stift',262,222)
t=Pan(0,0,200)(f'<g transform="translate(100 140)">{el(0,44,96,30,"#5c6166")+el(0,40,94,29,"url(#gt)",ST)}</g>',disc(100,160,.98),f'<g transform="translate(100 140)">{axletop()}</g>'); t.fing(100,97,0,1); t.arr('M146 34V84'); c1=Pan(566,-10,350).use('F').use('Fs'); c1.arr('M790 210V110'); c1.lab(730,316,'disc cover~coperchio dischi~Scheibendeckel',676,240)
c2=Pan(0,0,200)(f'<g transform="translate(100 140)">{el(0,44,96,30,"#5c6166")+el(0,40,94,29,"url(#gt)",ST)}</g>',disc(100,160,.98),f'<g transform="translate(100 140)">{axletop()}</g>'); c2.fing(46,150,0,1); c2.fing(154,150,0,1); c2.arr('M22 60V112'); c2.arr('M178 60V112'); c2.lab(100,40,'click~clic~klick')
r.lab(262,20,'pattern up~motivo in su~Muster oben',196,66)
B['disc']=[p,c1,r,c2]
d1=ctl((14,178,142),2.5,3,0); d1.arr('M66 214H124'); d1.lab(60,302,'1 to 4~da 1 a 4~1 bis 4')
d2=LEN(1); d2.lab(262,134,'length~lunghezza~Länge')
B['disc2']=[d1,d2,p,t]
# ---- leather
PEN=lambda x,y,r=0,k=1: f'<g transform="translate({x} {y}) rotate({r}) scale({k})">'+pa('M0 0L-7-16H7Z','#f3e1be','stroke="#5b4a3a"')+pa('M0 0L-2.6-6H2.6Z',INK)+re(-7,-78,14,62,'#c4161f',0,'stroke="#5b1a20"')+re(-7,-86,14,9,'#e9b7a5',2,'stroke="#5b1a20"')+'</g>'
p=Pan(0,0,200)(re(-6,56,212,150,LEB),re(-6,56,212,6,'#a2602f')); p(li('M-6 112H112','#fff',6)+li('M-6 112H112',INK,3,'stroke-dasharray="12 7"')); p(PEN(116,112,28,1.05)); p.lab(100,178,'back of the leather~rovescio~Rückseite')
EDG=re(-6,72,212,140,LEB)+re(-6,64,212,140,LEA)+re(-6,64,212,6,'#c17a43')+li('M-6 106H206','#fff',5)+li('M-6 106H206',RED,3,'stroke-dasharray="12 7"')
cl=lambda x,y,k=.95: f'<g transform="translate({x} {y}) rotate(90) scale({k})">{CLP}</g>'
q=Pan(0,0,200)(EDG,cl(64,62),cl(136,62)); q.lab(100,176,'no pins~niente spilli~keine Nadeln')
r=Pan(0,0,200)(EDG,f'<g transform="translate(-70 116) rotate(-90 100 30) scale(.8)"></g>',f'<g transform="rotate(-90 44 106)">{tr(foottop(),-136,16)}</g>',cl(112,34),cl(174,62)); r.arr('M140 62V14'); r.lab(110,176,'off before the foot~via prima del piedino~ab vor dem Fuß'); B['lclip']=[p,q,r]
p=LEN(3.5); p.lab(262,134,'3 – 4')
q=ctl((16,18,302),3.5,0,0); q.ring(60,272,28); q.ring(256,282,34); q.lab(110,190,'width 0~larghezza 0~Breite 0',66,244); q.lab(230,140,'needle in the middle~ago al centro~Nadel in der Mitte',256,240)
r=Pan(52,336,190).use('F'); r.ring(146,446,40); r.lab(150,376,'start at 5~parti da 5~bei 5 beginnen')
LAY=lay(); t=ns(0,18,cloth=LAY,behind=True); t.lab(208,262,'scrap~ritaglio~Rest',290,226); B['lset']=[p,q,r,t]
p=ns(0,0,cloth=LAY,view=(20,46,240)); p.th('M210 196Q150 212 74 202'); p.bt('M190 236Q120 204 74 208'); p.pinch(74,205,-70,.9); p.arr('M238 132V188')
q=towards('3 stitches~3 punti~3 Stiche'); r=H(300,72,400); r.turn(500,272,104,28,150); r.ok(500,272,66,False); r.lab(500,440,'too hard: stop~duro: fermati~zu schwer: Stopp')
t=ns(0,18,cloth=LAY,behind=True); t.th('M210 212H60'); t.arr('M176 262H110'); t.lab(264,262,'slowly~piano~langsam'); B['lstart']=[p,q,r,t]
CLM=[pa('M-10 214H140Q190 212 206 190Q214 182 224 190Q244 212 300 214H410V236H300Q240 232 222 212Q214 206 206 212Q190 234 140 236H-10Z',LEA),li('M-10 230H140Q188 226 206 204Q214 198 222 204Q242 226 300 230H410',LEB,8)]
p=Pan(88,44,240)(ns_plate(),ns_bar(),*CLM,ns_foot(-26),ns_clamp(-20),ns_top()); p.arr('M284 190V136'); p.lab(208,266,'it climbs the needle~sale con l’ago~es klettert hoch',212,204)
def dial(plus): 
    p=Pan(120,56,170).use('F'); p.turn(204,130,46,30,150,26) if plus else p.turn(204,130,46,150,30,26); return p.lab(206,206,'towards +~verso +~Richtung +' if plus else 'a little back~un poco indietro~ein wenig zurück',204,142)
q=dial(True); r=Pan(0,0,200)(re(20,14,160,172,LEA,4)); topseam(r,20,180); r(re(76,60,10,70,'#7c4520',2),re(114,60,10,70,'#7c4520',2)); r.lab(110,162,'marks~segni~Spuren',120,122); B['lpress']=[p,q,dial(False)]
p=Pan(0,0,200)(re(20,14,160,172,LEA,4)); topseam(p,20,180,86); topseam(p,90,180,116); p.ok(116,64,22,False); p.lab(110,164,'second row~seconda fila~zweite Reihe',116,130)
BK2=pa('M0 60H400V290H0Z',LEB)+li('M0 176H250','#1f5fa8',4,'stroke-dasharray="16 7"')
q=Pan(150,44,230)(BK2,ci(250,176,5,INK)); q.th('M250 176Q300 130 356 118'); q.bt('M250 178Q300 220 356 226'); q.arr('M284 122L330 100'); q.lab(265,252,'long ends~capi lunghi~lange Enden',330,222)
r=Pan(150,44,230)(BK2); r.th('M250 176Q300 140 318 170Q330 200 292 196Q270 190 300 160L344 122'); r.bt('M250 178Q290 214 322 190Q340 170 306 160Q284 162 318 200L350 228'); r(scis(326,140,140,.62)); r.lab(250,252,'knot, then trim~annoda e taglia~knoten, kürzen',300,186)
q=ns(-14,0,cloth=lay(),view=(12,54,240)); q.th('M210 196Q150 214 60 202L26 200'); q.bt('M196 236Q130 222 60 212L26 212'); q.lab(110,262,'15 cm',60,206)
k=Pan(150,44,230)(BK2,ci(250,176,5,INK)); k.th('M250 176Q244 128 262 120Q282 122 254 176'); k.bt('M250 178Q300 196 352 186'); k.pinch(354,186,90,.8); k.lab(300,76,'red loop~asola rossa~rote Schlaufe',262,122); k.lab(255,254,'back of the leather~rovescio~Rückseite')
B['ltie']=[p,q,k,r]
# ---- maintenance
p=Pan(88,44,240)(ns_plate(),ns_bar(),ns_clamp(0,False),ns_top(),tr(needle(214,104,116),52,20),tr(ns_foot(0),-14,30)); p.arr('M300 90V150'); p.badge(NOPLUG)
q=Pan(66,28,270)(arm('open',False),tr(armplate(),0,-34)); q.arr('M308 182V112'); q.lab(200,262,'from the back~da dietro~zuerst hinten',206,96)
r=E(286,120,330,True,False); r.arr('M344 268V340'); r.arr('M548 214Q500 168 440 216'); r.lab(470,424,'lever down~leva giù~Hebel runter',372,336)
t=Pan(566,-10,350).use('F').use('Fs'); t.arr('M790 210V110'); t.lab(730,316,'disc cover~coperchio dischi~Scheibendeckel',676,240); B['mopen']=[p,q,r,t]
p=Pan(66,40,260)(arm('open',False),tr(armplate(),0,-30)); p.arr('M306 124V180'); p.lab(200,262,'two pins~due perni~zwei Stifte',108,196)
q=Pan(66,40,260)(arm('open',True)); q.fing(150,196,0,1.1); q.fing(246,196,0,1.1); q.lab(200,262,'click~clic~klick')
r=Pan(40,440,330).use('F').use('Fn'); r.lab(205,742,'foot, then needle~piedino, poi ago~Fuß, dann Nadel',206,592)
t=patch(Pan(0,0,200)); t(''.join(li(f'M26 {y}H{x}','#fff',6)+li(f'M26 {y}H{x}',RED,3.4,'stroke-dasharray="13 6"') for y,x in((66,176),(88,176),(110,120)))+el(74,140,17,9,'#5f7a4a','opacity=".55"')+el(50,98,9,5,'#5f7a4a','opacity=".55"')); t.lab(96,184,'extra oil~olio in più~zu viel Öl',74,140); B['mclose']=[p,q,r,t]
FL=lambda *P:''.join(pa(f'M{x} {y}q6-8 12-2t10 4q-6 8-12 4t-10-6Z','#b9b2ad','stroke="#8b847f" stroke-width=".8"') for x,y in P)
p=Pan(66,14,270)(arm('open',False,False),tr(armplate(),0,-40),BOB(200,72,14,.6)); p.arr('M308 170V90'); p.badge(NOPLUG)
BR=lambda x,y,r,k:f'<g transform="translate({x} {y}) rotate({r}) scale({k})">{re(-5,-60,10,60,"#8d4f2a",4)}{re(-7,-2,14,12,"url(#gs)",1)}'+''.join(li(f'M{q} 10L{q*1.4} 34','#3a2d1b',2.6) for q in(-6,-3,0,3,6))+'</g>'
q=Pan(76,60,230)(arm('open',False),FL((150,176),(236,170),(208,196),(262,150),(130,150)),BR(246,130,40,1.5))
TW=lambda x,y,r,k:f'<g transform="translate({x} {y}) rotate({r}) scale({k})">'+pa('M0 0Q-10-40-9-104H9Q10-40 0 0L5-6Q14-50 3-98H-3Q-14-50-5-6Z','url(#gs)','stroke="#4c5156" stroke-width="1.4"')+'</g>'
r=Pan(110,86,150)(arm('open',False),FL((150,176),(196,168)),TW(208,170,34,.95)); 
t=Pan(76,40,250)(arm('open',False),f'<g transform="translate(268 84) rotate(-128) scale(1.3)">{OIL}</g>'); t.drop(204,150,1.5); B['mbrush']=[p,q,r,t]
def HK(v): a,b=pol(200,146,100,212); return Pan(*v)(hooktop(False,False),f'<g transform="translate({a:.1f} {b:.1f}) rotate(-32)">{re(-13,-7,26,14,"#1d1f21",2)}</g>'),a,b
p,a,b=HK((64,22,260)); p.turn(200,146,96,-30,50); p.lab(210,258,'slot on the left~tacca a sinistra~Schlitz links',a,b)
q,a,b=HK((40,120,130)); q.drop(a+3,b-22,1.4); q.lab(110,238,'point 11~punto 11~Punkt 11',a,b); B['mhook']=[B['open'][2].__class__(58,30,280)(arm('half'),COV),p,q,towards()]; k=B['mhook'][0]; k.arr('M250 50V98'); k.arr('M80 178V136'); k.badge(NOPLUG)
q=Pan(88,60,220)(ns_plate(),ns_bar(),fab(212,h=12,x0=100,x1=290),ns_foot(-2),ns_clamp(0,False),ns_top()); q.lab(200,262,'folded cloth~panno piegato~gefaltetes Tuch',276,222)
CASE=re(18,66,164,112,'#b08a63',10,'stroke="#6d4f33" stroke-width="2.5"')+li('M18 112H182','#6d4f33',2.5)+li('M78 66V50Q78 44 84 44H116Q122 44 122 50V66','#4a3524',9)+''.join(re(x,104,16,18,'url(#gs)',2,ST) for x in(46,138))
B['oil1']=[wall(False),B['mopen'][2],OILP,B['mclose'][1]]
B['mstore']=[wall(False),q,knob(),Pan(0,0,200)(CASE)]
# ---- rubber pulley
def rim(cx): return ci(cx,112,92,'url(#gp)','stroke="#8d544d" stroke-width="2.5"')+ci(cx,112,66,'#8d544d')+ci(cx,112,62,'#c98f86')
KN=ci(98,112,43,'url(#gc)','stroke="#8f7247" stroke-width="2"')+ci(98,112,12,'#8d9298',ST)+ci(98,112,5,'#2b2d30')
SR=lambda x,y,k: f'<g transform="translate({x} {y}) scale({k}) translate(-98 -112)">{rim(98)}{KN}{screw(72,130,8.5,30)}</g>'
RG=lambda x,y,k: f'<g transform="translate({x} {y}) scale({k}) translate(-302 -112)">{rim(302)}{pa(star,"#3a2621",ST)}{ci(302,112,15,"#1d1310")}{ci(302,112,9,"url(#gv)",ST)}'+pa(f'M{ps(pol(302,112,13,50))}A13 13 0 1 1 {ps(pol(302,112,13,130))}','none','stroke="#f4f6f7" stroke-width="4.5" stroke-linecap="round"')+'</g>'
q=Pan(0,0,200)(SR(74,62,.62),RG(126,140,.62)); q.lab(158,40,'screw~vite~Schraube',58,73); q.lab(46,178,'ring~anello~Ring',126,148)
r=Pan(0,0,200)(f'<g transform="translate(104 74) scale(1.15) translate(-98 -112)">{KN}{screw(72,130,0)}</g>'); r.turn(104,74,62,-20,170)
for x,g in((46,ci(0,0,20,'url(#gv)','stroke="#4c5156" stroke-width="1.5"')+ci(0,0,10,'var(--pic)',ST)),(100,ci(0,0,16,'none','stroke="#6b7076" stroke-width="9"')+ci(0,0,16,'none','stroke="#d9dcdf" stroke-width="6"')),(154,''.join(li(f'M{ps(pol(0,0,14,a))}L{ps(pol(0,0,22,a))}','#6b7076',6) for a in range(0,360,45))+ci(0,0,15,'url(#gv)',ST)+ci(0,0,8,'var(--pic)',ST))): r(f'<g transform="translate({x} 166)">{g}</g>')
def cut(dx,kn=False,v=(136,-34,270)):
    p=Pan(*v)(pa('M0-40H262V300H0Z','url(#gc)')+pa('M96 26H262V300H96Q84 160 96 26Z','#3a2d24')+li('M262-40V22','#8f7247',2.5)+re(60,82,262,18,'url(#gs)',2,'stroke="#5c6166" stroke-width="1.2"')+re(132,66,30,50,'url(#gv)',3,ST),re(222,140,10,76,'url(#gs)')+motor(227,206)+pulley(227,180,1.1)+whl(253+dx,91,86)); return p(knobs(280+dx+22,91)) if kn else p
t=cut(66); t.arr('M316 208H374'); B['popen']=[wall(False),q,r,t]
OPENED=re(6,-20,232,330,'url(#gc)',30)+ci(122,132,108,'#2e241d','stroke="#8f7247" stroke-width="3"')+pa('M40 62A108 108 0 0 1 204 62L172 150H72Z','url(#gt)')+ci(122,96,30,'url(#gv)',ST)+ci(122,96,16,'url(#gs)',ST)+ci(122,96,6,'#2b2d30')+re(116,158,12,60,'url(#gs)')+pulley(122,206,1.05,True)+pa('M70 226H174V240H70Z','#4c5156')
p=Pan(8,20,228)(OPENED); p.ring(122,200,40); p.lab(122,40,'rubber pulley~puleggia~Reibrad',122,176)
q=Pan(42,112,160)(OPENED); q.fing(154,204,62,1); q.turn(122,204,40,200,340,14)
TOW=pa('M-34-20Q-20-38 0-28Q20-40 32-20Q46-4 32 14Q24 34 0 26Q-26 36-34 14Q-46-4-34-20Z','#fffdfb','stroke="#b9b2ad" stroke-width="2"')+li('M-18-14Q0-4 14-16M-20 8Q-2 0 18 10','#cfc8c2',2)
r=Pan(42,112,160)(OPENED,f'<g transform="translate(156 206) scale(.8)">{TOW}</g>'); r.fing(170,206,70,1); r.arr('M70 180V226')
t=Pan(0,0,200)(topv(56,104,True),topv(146,104,False)); t.ok(56,164,16,False); t.ok(146,164,16,True); t.arr('M84 54H116'); B['plook']=[p,q,r,t]
CLT=pa('M66 214Q130 200 190 212Q250 222 318 208L326 232Q250 248 190 238Q126 228 60 240Z',CLO)+pa('M66 214Q130 200 190 212Q250 222 318 208L319 214Q250 228 190 218Q126 206 65 220Z',CLB)
PV=lambda v,new=False,up=0:Pan(*v)(pinview(new,up))
PIN=lambda x,w=76: re(x,99,w,9,'url(#gs)',2,'stroke="#1d1f21" stroke-width="1.6"')
p=PV((60,64,260))(CLT,*[f'<g transform="translate(190 276) scale({s} 1) translate(-190 -276)">{re(258,262,18,28,"#a2602f",3)}{re(276,256,60,40,"url(#gb)",6)}</g>' for s in(1,-1)]); p.lab(282,150,'cloth~panno~Tuch',272,220); p.lab(190,308,'soft jaws~ganasce morbide~weiche Backen')
q=PV((106,12,200))(PIN(152),re(232,100,66,7,'url(#gs)',1,ST)+re(286,92,64,23,'#d6202c',6)); q.lab(170,190,'pin~spinotto~Stift',158,104); q.lab(250,48,'2 mm',256,102)
r=PV((66,-50,320))(PIN(84,102),re(213,100,78,7,'url(#gs)',1,ST)+re(286,92,64,23,'#d6202c',6)+pa('M352 70H378V138H352Z','url(#gb)')+re(359,-20,11,92,'#8d4f2a'),CLT); r.arr('M150 70H92'); r.lab(104,150,'out~fuori~raus',92,104)
t=PV((80,0,220),up=-44); t.arr('M256 150V70'); B['ppin']=[p,q,r,t]
p=PV((80,0,220),True,-44); p.arr('M256 70V150')
q=PV((70,-4,240),True)(re(152,99,76,9,'url(#gs)',2,'stroke="#1d1f21" stroke-width="1.6"'),JAW(-1),JAW(1)); q.arr('M96 160H142'); q.arr('M284 160H238'); q.lab(190,212,'keep it straight~dritto~gerade halten',160,104)
r=cut(18,True); r.arr('M392 206H340'); r(re(314,70,7,42,'url(#gs)',2,ST)); B['pnew']=[p,q,r,towards('no bumps~nessuno scatto~kein Ruckeln')]
if __name__=='__main__':
    import sys
    ids=sys.argv[2:] or list(B); g=''.join(f'<div class=r><b>{k}</b>'+''.join(p.svg(START.get(k,1)+i) for i,p in enumerate(B[k]))+'</div>' for k in ids)
    open(sys.argv[1],'w').write(f'<!DOCTYPE html><meta charset=utf-8>{FONT}<style>{CSS}body{{margin:8px;display:grid;grid-template-columns:1fr 1fr;gap:8px;font:14px sans-serif}}.r{{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;align-items:end}}b{{grid-column:1/-1}}svg{{width:100%;border-radius:8px}}</style>{HID}{g}')
    print(len(B),sum(map(len,B.values())))
