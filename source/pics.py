from art import *
D={}
def P(k,x,y,w,label,h=None): D[k]=Pic(x,y,w,label,h); return D[k]
LEA='#a2602f';LEB='#c99a6b';CLO='#7f9fb5';CLB='#a9c0cf'
def hbar(x,y): return re(x,y,1,1,'none')
def FF(p,foot=True): return p.use('F').use('Fs').use('Fn')
# ---- cover + parts
FF(P('cover',-60,-330,1210,'The cream and pink Elna Supermatic seen from the front',1410))
p=FF(P('parts1',-60,-60,1220,'Front of the machine with twelve numbered parts'))
for n,x,y,tx,ty in((1,60,60,178,122),(2,250,60,205,132),(3,560,60,662,92),(4,790,10,866,160),(5,960,0,911,108),(6,1098,120,1055,250),(7,560,410,650,335),(8,775,430,775,328),(9,430,60,650,160),(10,1090,700,930,780),(11,20,520,135,450),(12,-10,270,142,215)): p.num(x,y,n,tx,ty)
p=P('parts2',240,130,720,'Needle end of the machine with six numbered parts').use('E').use('Eh').use('En').use('Es')(takeup(),lifter())
for n,x,y,tx,ty in((1,770,190,650,200),(2,770,400,540,486),(3,770,500,548,512),(4,330,520,484,550),(5,330,400,366,290),(6,770,620,560,592)): p.num(x,y,n,tx,ty)
# ---- set-up
def item(x,y,g,t):
    t=T(t); return f'<g transform="translate({x} {y})">{g}</g><text x="{x}" y="{y+62}" text-anchor="middle" font-size="16.4" class="l" fill="{INK}">{t}</text>'
OIL=pa('M-20-8Q-20-20-8-24V-30H8V-24Q20-20 20-8V38H-20Z','#e8a33a','stroke="#9c6516" stroke-width="1.5"')+pa('M-7-30L-2-52H2L7-30Z','#d6202c')+re(-15,0,30,24,'#fffaf4',2)+f'<text x="0" y="17" text-anchor="middle" font-size="13" class="l" fill="{INK}">'+T('OIL')+'</text>'
BRU=f'<g transform="rotate(38)">{re(-5,-46,10,56,"#8d4f2a",4)}{re(-7,8,14,12,"url(#gs)",1)}'+''.join(li(f'M{x} 20L{x*1.5} 42','#3a2d1b',2.6) for x in(-6,-3,0,3,6))+'</g>'
SCR=f'<g transform="rotate(38)">{re(-9,-46,18,42,"#d6202c",6)}{re(-3,-4,6,38,"url(#gs)")}{pa("M-6 34H6L5 46H-5Z","url(#gs)")}</g>'
def SPO(c='#c4212c',d='#8f1620'): return re(-18,-34,36,64,c,3)+''.join(li(f'M-17 {y}H17',d,1.2) for y in range(-28,30,6))+re(-23,-40,46,8,'#5b2b22',3)+re(-23,28,46,8,'#5b2b22',3)
NEE=re(-34,-42,68,80,'#fffaf4',5,'stroke="#c9a872"')+''.join(needle(x,-36,70) for x in(-20,-7,7,20))
SCA=pa('M-40-22L30-34L42 26L-34 36Z',CLO)+pa('M-32-12L34-24L46 32L-26 42Z',CLB)+li('M-24 14L38 4',RED,2,'stroke-dasharray="6 4"')
CLP=pa('M-30-14H10L34-20V-6L10 0H-30Z','#d6202c')+pa('M-30 16H10L34 22V8L10 2H-30Z','#e35a62')+ci(-24,1,7,'url(#gs)')
def LEAT(): return pa('M-42-16Q-20-34 6-26Q34-36 42-12Q34 10 44 30Q14 42-8 32Q-34 40-44 22Q-34 2-42-16Z',LEA)+pa('M-42-16Q-20-34 6-26L-2-12Q-24-18-34-6Z',LEB)
TEF=pa('M-26-34H-6V-6H26Q36-4 34 6L20 30H-32L-26-6Z','#f3f5f6','stroke="#8d9298" stroke-width="2"')+re(-22,-28,12,16,'#c9cdd1')
def items(k,label,L):
    p=P(k,0,0,400,label)
    for i,(g,t) in enumerate(L): p(item(70+130*(i%3),84+146*(i//3),g,t))
BOB=bobside(0,38,10,.8)
items('need','Oil, a soft brush, a screwdriver, needles, thread and scrap cloth',[(OIL,'machine oil'),(BRU,'soft brush'),(SCR,'screwdriver'),(NEE,'130/705 H'),(SPO(),'thread'),(SCA,'cotton scraps')])
p=P('volt',385,655,250,'The plate, switch and socket on the right-hand end of the machine').use('H').ring(501,755,37); p.lab(435,825,'voltage plate',485,775); p.lab(425,682,'light switch',446,742); p.lab(585,682,'cable socket',570,735)
p=P('table',-190,130,1080,'The machine on a table with twelve to thirteen centimetres of table in front of it').use('H')(KNEE); p(li('M-25 820V880M280 820V880','#fff',9)+li('M-25 820V880M280 820V880',INK,4)+li('M-10 836H265',INK,5)+pa('M-25 836L2 824V848ZM280 836L253 824V848Z',INK)); p.lab(120,680,'12–13 cm',120,836); p.lab(40,330,'you sit|this side'); p.arr('M-60 440H90'); p.lab(720,560,'back')
p=P('knee',-150,620,560,'The knee lever pushed into its slot at the front of the machine').use('H')(knee(-46)); p.arr('M130 720H230'); p.ring(347,772,38); p.lab(170,660,'push the pin all the way in',345,760); p.lab(110,960,'over the table edge,|then down',-118,860)
p=P('cable',395,610,470,'The cable plugged into the machine first').use('H')(PLUGM); p.arr('M740 700Q700 690 650 730'); p.lab(740,670,'1  machine first'); p.lab(735,930,'2  then the wall socket',826,868); p.ring(446,756,22); p.lab(490,645,'light switch',446,742)
p=P('run',0,0,400,'The presser foot raised clear of the feed teeth')(ns_plate(),ns_bar(),ns_foot(-14),ns_clamp(0,True),ns_top()); p.arr('M330 185V130'); p.lab(330,112,'foot up'); p.lab(330,275,'feed teeth',235,236); p.lab(75,215,'nothing|between',130,218)
def foot2(dx,dy=0): return tr(pa('M130 122H176V190H130Z M130 141H156A9 9 0 0 1 156 159H130Z','url(#gv)','fill-rule="evenodd" stroke="#5c6166" stroke-width="1.5"')+re(140,186,70,16,'url(#gv)',2,'stroke="#5c6166" stroke-width="1.5"')+pa('M106 202H226Q250 202 268 178L276 184Q256 214 226 214H106Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"'),dx,dy)
p=P('foot',0,0,400,'The foot sliding onto its bar from the front, with the screw loosened')(ns_plate(),ns_bar(),ns_clamp(-2,False),ns_top(),screw(148,150,18,35,'url(#gb)'),foot2(92,-6)); p.arr('M330 118H262'); p.lab(328,96,'from the front'); p.lab(66,205,'loosen|this screw',138,160); p.lab(300,262,'open slot',236,145)
p=P('needle',0,0,400,'The needle going up into the clamp with its flat side to the back')(ns_plate(),ns_bar(),ns_foot(-14),tr(needle(214,104,116),0,28),ns_clamp(0,False),ns_top()); p.arr('M288 236V182'); p.lab(326,128,'loosen, then|tighten',250,90); 
p(ci(70,150,52,'#fffaf4','stroke="#2a1518" stroke-width="2.5"')+pa('M52 105V195A52 52 0 0 0 88 195V105A52 52 0 0 0 52 105Z','url(#gs)')+li('M52 106V194',RED,5)+li('M208 150L122 150',INK,1.6)); p.lab(66,232,'flat side|to the back')
p=P('knob',300,72,400,'The knob in the middle of the handwheel turned anticlockwise').use('H'); p.arr('M572 236A80 80 0 0 0 440 218'); p.ring(500,272,57); p.lab(500,350,'loosen the centre knob',500,300)
p=P('path',60,-190,1060,'Thread going from the back spool to the hook on the head and back to the bobbin').use('F')(FSPOOL.replace('#c4212c','#1f5fa8').replace('#8f1620','#123f73'),bobside(911,118,10,.62)); p.bt('M668 92L182 116Q168 122 182 126L880 102'); p.lab(560,-110,'1  spool on a back pin',690,60); p.lab(290,10,'2  round this hook',180,114); p.lab(960,-40,'3  back to|the bobbin',911,70); p.arr('M420 90L330 95'); p.arr('M500 128L590 125')
p=P('wind',0,0,400,'The bobbin pressed down on the winder with the thread end held upwards')(windbase(),); p.th('M-10 128L166 158'); p(bobside(176,200,3)); p.th('M190 138L214 34'); p.arr('M246 172H270'); p.lab(110,40,'hold this end',210,46); p.lab(95,100,'holes on top',150,136); p.lab(150,262,'push the winder to the wheel',176,212)
p=P('full',0,0,400,'A full bobbin that has pushed itself away from the wheel')(windbase(150),bobside(150,200,26)); p.arr('M244 160H214'); p.lab(110,60,'full: it stops by itself',150,128); p.lab(330,110,'stop',300,164); p.lab(190,270,'push back, lift the bobbin off',150,212)
p=P('open',0,20,400,'A finger pressing the back edge of the bobbin cover')(arm()); p.arr('M215 70V104'); p.lab(215,52,'press the back edge down'); p.lab(110,275,'front edge tips up',150,154)
p=P('drop',0,20,400,'The bobbin going into the hook with its holes facing up')(arm('open',True,False),bobside(198,128,14,.86)); p.arr('M262 88V128'); p.lab(338,62,'holes up',222,76); p.lab(62,62,'cover open',122,76)
def bobth(p): 
    x,y=BC; a=[pol(x,y,52,38),pol(x,y,77,100),pol(x,y,81,88)]; return p.bt(f'M{ps(a[0])}L{ps(a[1])}A81 81 0 0 1 {ps(pol(x,y,81,44))}L{ps(pol(x,y,190,22))}')
p=P('spring',0,0,400,'Bobbin thread through the slot and round under the spring').use('HT'); bobth(p); p.arr('M160 176A50 50 0 0 0 240 178'); p.num(150,34,1,*pol(200,146,79,101)); p.num(285,40,2,*pol(200,146,82,62)); p.num(366,124,3,346,79); p.lab(200,216,'turns this way')
def endp(k,x,y,w,label): return P(k,x,y,w,label).use('E').use('Es').use('En').use('Eh')(lifter())
BARP=re(560,392,34,7,'url(#gs)',3,'stroke="#4c5156" stroke-width="1.2"')
p=endp('thr1',280,92,430,'The thread from the spool through the hook at the top of the head')(takeup()); p.th('M344 160L392 178Q400 168 408 178Q400 206 400 250Q402 320 424 410'); p.lab(330,112,'spool'); p.lab(480,130,'1  up through|the hook',402,176); p.lab(655,130,'lever at|the top',645,192); p.lab(330,360,'lifter up',368,292); p.arr('M440 250Q440 300 452 336')
p=endp('thr2',360,322,320,'The thread round the wheel under the head and up behind the small bar')(BARP); p.th('M392 322Q408 400 434 438Q452 482 500 488Q552 484 572 414L584 322'); p(re(560,392,34,7,'url(#gs)',3,'stroke="#4c5156" stroke-width="1.2"')); p.lab(436,537,'7  under the wheel,|in either groove',486,490); p.lab(622,440,'8  behind|this bar',584,396); p.arr('M400 420Q412 455 430 474')
def slot3():
    g=pa('M0 0H400V300H0Z','url(#gc)')+li('M150-5V305',SEAM,2.5)+pa('M158 20H206V250H166Z',DK)
    g+=li('M178 120Q210 118 246 150','#5c6166',30)+li('M178 118Q210 116 246 148','#d9dcdf',22)+ci(250,152,22,'url(#gv)','stroke="#5c6166" stroke-width="2.5"')+el(250,152,8,10,'#1d1f21')
    return g
p=P('thr3',0,0,400,'The thread going through the hole in the take-up lever from left to right')(slot3()); p.th('M178 300L176 200Q196 168 244 154'); p.th('M254 152Q292 162 286 210L272 300'); p.arr('M86 158H140'); p.lab(76,196,'from the left'); p.lab(300,104,'9  through the hole',254,142); p.lab(318,250,'10  then down')
p=P('thr4',0,0,400,'Thread behind two guides and through the needle from front to back').use('NP')(nf_bar(),nf_foot(-14),nf_clamp()).use('NH'); p.th('M236-6L212 54Q207 62 214 72L214 97'); p.th('M214 106L217 182L213.5 195'); p.th('M211 200Q196 222 150 232',False); p(re(188,99,52,5,'#8d9298',1)); p.lab(318,56,'5  upper guide',216,58); p.lab(318,140,'8  behind the bar',236,102); p.lab(318,194,'7  front to back',218,195)
p=P('pull',0,0,400,'The blue bobbin thread coming up as a loop beside the needle').use('NP')(nf_bar(),nf_foot(-20),nf_clamp(-6)).use('NH'); p.th('M236-6L212 50Q207 58 214 66L213.5 190Q180 210 60 190'); p.bt('M208 262Q196 232 206 214Q216 198 222 216Q226 240 214 262'); p.arr('M252 262V226'); p.lab(64,158,'hold this end|loosely',66,190); p.lab(318,196,'pull this|loop up',222,218); p.lab(318,56,'one full turn|towards you')
def fab(y=222,c=CLO,b=CLB,h=7,x0=-10,x1=410): return re(x0,y,x1-x0,h,c)+re(x0,y+h,x1-x0,h,b)
p=P('test',0,0,400,'Two layers of cloth under the lowered foot with both threads to the back')(ns_plate(),ns_bar(),fab(),ns_foot(8),ns_clamp(),ns_top()); p.th('M210 200Q150 222 60 212L-8 206'); p.bt('M200 234Q120 214 50 218L-8 216'); p.lab(70,175,'both threads|to the back',60,212); p.lab(330,130,'foot down',262,196); p.arr('M340 262H280'); p.lab(318,285,'cloth moves away')
# ---- everyday
p=P('set1',0,0,400,'Stitch length at two and a half, width at zero, needle in the middle')(controls(2.5,0,0)); y=ly(2.5); p.ring(lx(y)+62,y,24); p.lab(170,50,'length 2 to 3½',lx(y)-6,y); p.ring(60,271,26); p.lab(98,208,'width 0',77,251); p.lab(216,206,'needle in|the middle',256,266)
p=FF(P('set2',0,82,560,'The pressure dial on top of the head and the tension dial below it')); p.ring(204,136,40); p.ring(146,446,46); p.lab(420,126,'2  foot pressure:|middle',248,136); p.lab(400,446,'1  top tension:|start at 5',192,446)
p=P('rev',0,0,400,'The length lever moved into the lower half to sew backwards')(controls(-2.5,0,0)); y=ly(2.5); p.arr(f'M{f(lx(y)-14)} {y}V{ly(-2)}'); p.lab(166,60,'upper half: forwards'); p.lab(166,172,'lower half: backwards')
def cloth(c=CLO): return pa('M60 40H330V262H60Z',c)+pa('M60 40H330V262H60Z','none','stroke="#fff" stroke-width="2" stroke-dasharray="7 5" opacity=".6"')
def foottop(): return pa('M150 60H174V120H150ZM186 60H210V120H186ZM150 60H210V74H150Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"')
p=P('corner',0,0,400,'Cloth turned a quarter round the needle at a corner')(cloth()); p(li('M180 40V170','#fff',5)+li('M180 40V170',RED,3,'stroke-dasharray="11 6"')); p(tr(foottop(),0,72),ci(180,172,6,INK,'stroke="#fff" stroke-width="2"')); p.arr('M250 246A120 120 0 0 0 306 172'); p.lab(284,112,'needle stays down',188,170); p.lab(120,238,'turn the cloth'); p.lab(92,24,'finished stitches',178,60)
p=P('finish',0,0,400,'Cloth pulled to the back and the threads cut on the hook')(ns_plate(),ns_bar(),fab(222,x1=112),ns_foot(-14),ns_clamp(),ns_top()); p.th('M212 200Q170 214 112 224',False); p.th('M112 224Q96 120 122 66'); p.bt('M200 236Q150 226 112 228'); p.arr('M96 262H40'); p.lab(60,130,'cut here',122,64); p.lab(320,150,'needle at the top,|foot up'); p.lab(90,285,'pull to the back')
def seam(p,y,mode,t,s):
    t,s=T(t),T(s)
    p(re(20,y,220,24,CLO),re(20,y+25,220,24,CLB)); m={'ok':y+24.5,'tight':y+2,'loose':y+47}[mode]; a=f'M20 {y-3}';b=f'M20 {y+52}'
    for x in(50,90,130,170,210): a+=f'H{x-7}L{x} {m}L{x+7} {y-3}'; b+=f'H{x-7}L{x} {m}L{x+7} {y+52}'
    p.th(a+'H240',False); p.bt(b+'H240'); p(''.join(f'<text x="254" y="{y+yy}" font-size="{z}" class="l" fill="{c}">{q}</text>' for q,yy,z,c in((t,20,18.5,INK),(s,43,15.4,'#8d1822'))))
p=P('tens',0,0,400,'Three seams from the side: balanced, top too tight, top too loose'); seam(p,30,'ok','Good','leave it'); seam(p,124,'tight','Knots on top','to a lower number'); seam(p,218,'loose','Knots below','to a higher number')
p=P('disc',0,0,400,'A stitch disc going over the axle with its hole on the pin')(axle(200,206),disc(200,74)); p.arr('M66 60V140'); p.lab(330,150,'this hole goes|over the pin',262,226); p(li('M254 70L262 224',RED,2,'stroke-dasharray="6 5"')); p.lab(74,176,'press until|it clicks'); p.lab(322,36,'pattern side up',250,60)
# ---- leather
items('lneed','Soft leather, leather needles, polyester thread, clips, a non-stick foot and oil',[(LEAT(),'soft leather'),(NEE,'leather needles'),(SPO('#7a4a26','#4f2d14'),'polyester'),(CLP,'clips'),(TEF,'non-stick foot'),(OIL,'machine oil')])
p=P('thick',0,0,400,'Three stacks of leather: two, three and more than three millimetres in total')
for x,n,t,s,c in((76,2,'2 mm','start here','#2f6b3c'),(200,3,'3 mm','only if the|scrap sews well','#8a5a00'),(324,5,'over 3 mm','not on this|machine','#a3141d')):
    t,s=T(t),T(s)
    for i in range(n): p(re(x-46,196-22*(i+1),92,21,LEA if i%2 else '#b4703b',3),re(x-46,196-22*(i+1)+14,92,7,LEB,2))
    p(li(f'M{x-56} 196H{x+56}',INK,3),f'<text x="{x}" y="{70}" text-anchor="middle" font-size="24" class="l" fill="{INK}">{t}</text>',''.join(f'<text x="{x}" y="{226+i*20}" text-anchor="middle" font-size="16.4" class="l" fill="{c}">{q}</text>' for i,q in enumerate(s.split('|'))))
def bigneedle(x,lea):
    g=pa(f'M{x-15} -10H{x+15}V130L{x+(17 if lea else 5)} {150 if lea else 176}L{x} 200L{x-(17 if lea else 5)} {150 if lea else 176}L{x-15} 130Z','url(#gs)','stroke="#4c5156" stroke-width="2"')+el(x,104,5,16,'#1d1f21')
    return g+(li(f'M{x-13} 142L{x} 196L{x+13} 142','#fff',2.4) if lea else '')
p=P('lneedle',0,0,400,'A normal needle tip next to the blade-shaped tip of a leather needle')(bigneedle(104,False),bigneedle(292,True)); 
p(pa('M30 226H178V262H30Z',CLO)+''.join(li(f'M30 {y}H178','#a9c0cf',1.6) for y in(234,242,250,258))+el(104,244,8,6,INK),pa('M218 226H366V262H218Z',LEA)+pa('M276 240L308 248L276 256Z'.replace('M276 240L308 248L276 256Z','M280 236L304 244L280 252Z'),INK)); p.lab(104,280,'normal'); p.lab(292,280,'leather needle'); p.lab(196,60,'three-sided|cutting tip',284,170)
def under(x,c,extra=''): return f'<g transform="translate({x} 0)">'+pa('M-40 70H-12V210H-40ZM12 70H40V210H12ZM-40 70H40V104H-40Z',c,'stroke="#5c6166" stroke-width="2"')+extra+'</g>'
TAPE=pa('M-44 112H-10V206H-44ZM10 112H44V206H10Z','#f6e7a8','opacity=".85" stroke="#b79a3a" stroke-width="1.5"')
ROL=''.join(re(-40 if s<0 else 12,y,28,16,'url(#gs)',6,'stroke="#4c5156"') for s in(-1,1) for y in(116,148,180))
p=P('lfoot',0,0,400,'Undersides of three feet: non-stick, roller, and metal with tape')(under(72,'#fbfcfc'),under(200,'url(#gv)',ROL),under(328,'url(#gv)',TAPE)); p.lab(72,245,'non-stick'); p.lab(200,245,'roller'); p.lab(328,245,'metal foot|with tape'); p.lab(200,34,'seen from underneath')
def leather(d): return pa(d,LEA)
p=P('lclip',0,0,400,'Two pieces of leather held at the edge with clips instead of pins')(pa('M20 110H380V290H20Z',LEB),pa('M20 100H380V280H20Z',LEA),pa('M20 100H380V106H20Z','#c17a43')); p(li('M20 140H380','#fff',4)+li('M20 140H380',RED,2.6,'stroke-dasharray="12 7"')); p(*[f'<g transform="translate({x} 98) rotate(90) scale(1.05)">{CLP}</g>' for x in(80,200,320)]); p.lab(200,34,'clips on the edge',200,64); p.lab(120,196,'seam line',150,142); p.lab(280,240,'no pins: holes stay')
p=P('lset',0,0,400,'Stitch length between three and four, width at zero')(controls(3.5,0,0)); y=ly(3.5); p.ring(lx(y)+62,y,24); p.lab(180,46,'length 3 to 4',lx(y)-6,y); p.ring(60,271,26); p.lab(98,208,'width 0',77,251); p.lab(216,206,'needle in|the middle',256,266)
def lay(y=214,h=11,x0=-10,x1=410): return re(x0,y,x1-x0,h,LEA)+re(x0,y+h,x1-x0,h,LEB)
p=P('lstart',0,0,400,'Leather under the lowered foot, first stitches made with the handwheel')(ns_plate(),ns_bar(),lay(),ns_foot(0),ns_clamp(18),ns_top()); p.th('M210 196Q150 212 60 206L-8 200'); p.bt('M190 236Q120 204 50 211L-8 209'); p.arr('M300 120V180'); p.lab(322,102,'turn the wheel|by hand'); p.lab(70,172,'hold both ends',60,206)
def inset(x,y,w,h,vx,vy,vw,body): return f'<g>{re(x-3,y-3,w+6,h+6,"#fffaf4",8)}<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vx} {vy} {vw} {vw*h/w:.1f}">{re(vx,vy,vw,vw,"var(--pic)")}{body}</svg></g>'
p=P('lpress',0,0,400,'Leather climbing the needle, and the foot pressure dial that cures it')(ns_plate(),ns_bar(),pa('M-10 214H140Q190 212 206 190Q214 182 224 190Q244 212 300 214H410V236H300Q240 232 222 212Q214 206 206 212Q190 234 140 236H-10Z',LEA),li('M-10 230H140Q188 226 206 204Q214 198 222 204Q242 226 300 230H410',LEB,8),ns_foot(-26),ns_clamp(-20),ns_top()); p.lab(112,268,'leather climbs the needle',204,206)
p(inset(272,76,116,96,108,72,190,'<use href="#F"/>')); p.ring(330,109,22); p.lab(328,194,'turn towards +')
p=P('ltie',0,0,400,'Thread ends tied in a knot on the back of the leather')(pa('M0 60H400V290H0Z',LEB),li('M0 176H250','#1f5fa8',4,'stroke-dasharray="16 7"')); p.th('M250 176Q300 140 318 170Q330 200 292 196Q270 190 300 160L352 118'); p.bt('M250 178Q290 214 322 190Q340 170 306 160Q284 162 318 200L362 236'); p.lab(110,120,'back of the leather'); p.lab(300,92,'tie, then trim',310,166); p.lab(130,232,'no reverse stitching',200,180)
# ---- maintenance
def boxes(): return ''
def armx(cover='open',plate=False,bob=False):
    return pa('M408 110H500L530 214H408Z','#fbf0d8')+pa('M408 214H545V320H408Z','url(#gf)')+pa('M500 20H575V320H530V214L500 110Z','url(#gk)')+li('M408 214H530V320M530 214L500 110',SEAM,2)+arm(cover,plate,bob)+re(414,208,12,3,'none')
p=P('mopen',0,20,400,'The needle plate lifted off its two pins, from the back')(arm('open',False),tr(armplate(),0,-34)); p.arr('M318 176V112'); p.lab(330,60,'2  lift the plate|from the back'); p.lab(66,84,'1  cover up',118,70); p.lab(200,290,'two pins at the front',108,196)
p=P('mdisc',0,0,400,'Oil points on the lever and in the top of the axle under the disc cover')(controls(0,0,0,True)); p(li('M58 226Q52 160 92 108','#5c6166',27)+li('M58 226Q52 160 92 108','#d9dcdf',19)+ci(94,104,13,'url(#gv)','stroke="#5c6166"')+el(94,104,6.5,5,'#d6202c')); p.num(52,60,1,88,98); p.num(222,70,2,160,108); p.drop(94,82,1.1); p.drop(150,88,1.1); p.lab(200,200,'disc taken out')
def frontopen():
    g=pa('M4 40Q40 0 90 26Q118 60 112 140Q106 230 74 276Q44 286 26 250Q2 160 4 40Z','url(#gc)','stroke="#8f7247" stroke-width="2"')+pa('M18 52Q46 18 82 40Q102 70 98 140Q92 216 68 256Q48 264 38 240Q16 160 18 52Z','#3a2d24')+li('M112 90H150M108 190H150','#8d9298',7)
    g+=pa('M130 10H330V120Q326 220 300 282H170Q136 200 130 10Z','url(#gd)','stroke="#8f7247" stroke-width="2"')+pa('M146 14H314V120Q310 210 290 262H182Q152 190 146 14Z','#26282b')
    g+=pa('M160 26H232V74H268V100H232V206H270V234H256L250 276H190L184 236Q160 160 160 26Z','url(#gt)','stroke="#5c6166" stroke-width="1.5"')+re(184,112,34,82,'#26282b',3)+re(194,112,12,82,'url(#gs)')
    g+=pa('M262 28L300 40V66L268 62Z','#8d9298')+ci(280,50,9,'#c3c7cb','stroke="#4c5156"')+ci(280,50,4.5,'#d6202c')+pa('M264 128L304 116V152L270 160Z','#8d9298')+ci(286,138,9,'#c3c7cb','stroke="#4c5156"')+ci(286,138,4.5,'#d6202c')
    g+=re(243,14,13,280,'url(#gs)','' or 0,'stroke="#5c6166" stroke-width="1"')+pa('M228 76H272V100H228Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"')+pa('M228 208H272V232H228Z','url(#gv)','stroke="#5c6166" stroke-width="1.5"')
    g+=el(249.5,76,12,4.5,'#d6202c')+re(243,60,13,16,'url(#gs)')+el(249.5,208,12,4.5,'#d6202c')+re(243,192,13,16,'url(#gs)')
    return g
p=P('mfront',0,0,400,'Four oil points behind the front cover: two on the needle bar, two deeper inside')(frontopen()); p.num(362,36,3,286,50); p.num(362,88,4,262,76); p.num(362,140,5,292,138); p.num(362,206,6,262,208); p.lab(88,286,'cover swung back')
p=P('marm',20,20,540,'Four oil points on the arm and under the needle plate')(armx()); hx,hy=198,142
p(el(470,150,8,5,'#d6202c')+el(hx,hy,6,3.4,'#d6202c')+el(199,206,5,3,'#d6202c')+el(158,202,6,4,'#d6202c')); p.num(470,70,7,470,146); p.num(330,60,8,hx+4,hy); p.num(330,270,9,203,207); p.num(110,270,10,156,204); p.lab(236,372,'look for the red paint')
p=P('mclose',0,20,400,'The needle plate going back over its two pins')(arm('open',False),tr(armplate(),0,-30)); p.arr('M320 130V186'); p.lab(330,62,'press until|it snaps in'); p.lab(110,290,'holes over the pins',108,196)
p=P('mbrush',0,20,400,'A dry brush sweeping lint from the hook and the feed teeth')(arm('open',False)); p(*[pa(f'M{x} {y}q6-8 12-2t10 4q-6 8-12 4t-10-6Z','#b9b2ad') for x,y in((150,176),(236,170),(208,196),(262,150),(130,150))]); p(f'<g transform="translate(262 112) rotate(48) scale(1.7)">{re(-5,-60,10,60,"#8d4f2a",4)}{re(-7,-2,14,12,"url(#gs)",1)}'+''.join(li(f'M{x} 10L{x*1.4} 34','#3a2d1b',2.6) for x in(-6,-3,0,3,6))+'</g>'); p.lab(92,290,'fluff hides here',150,180); p.lab(322,290,'brush it out, dry')
p=P('mhook',0,0,400,'The slot in the hook turned to the left for one drop of oil')(hooktop(False,False)); a,b=pol(200,146,100,212); p(f'<g transform="translate({a:.1f} {b:.1f}) rotate(-32)">{re(-13,-7,26,14,"#1d1f21",2)}</g>'); p.drop(a-2,b-22,1.3); p.num(40,b+6,11,a-8,b+2); p.arr('M262 60A104 104 0 0 0 150 54'); p.lab(200,270,'turn the handwheel until|this slot is on the left',a+6,b+8)
p=P('myear',120,100,1060,'The end of the machine with the parts a technician should check').use('H')(PLUGM); p.lab(920,200,'rubber pulley|inside',590,300); p.lab(930,470,'motor and|capacitor inside',560,520); p.lab(940,690,'cable and plug',716,790)
p=P('mstore',0,0,400,'A folded cloth between the lowered foot and the feed teeth')(ns_plate(),ns_bar(),fab(212,h=12,x0=60,x1=300),ns_foot(-2),ns_clamp(0,False),ns_top()); p.lab(330,150,'foot down',262,190); p.lab(90,185,'folded cloth',110,214); p.lab(308,275,'feed teeth covered',235,236)
# ---- accessories
SHK=pa('M-12-46H12V-8H-12ZM-12-36H2A5.5 5.5 0 0 1 2-25H-12Z','url(#gv)','fill-rule="evenodd" stroke="#4c5156" stroke-width="1.5"')
ST='stroke="#4c5156" stroke-width="1.5"'
def nitem(p,i,n,g,t,k=1.15):
    x=70+130*(i%3); y=78+146*(i//3); p(item(x,y+6,f'<g transform="scale({k})">{g}</g>',t)); p(ci(x-50,y-48,12,INK),f'<text x="{x-50}" y="{y-42.5}" text-anchor="middle" font-size="15.5" class="l" fill="#fff">{n}</text>')
FT=[(SHK+pa('M-17-10H17V8L18 32Q13 38 6 33V6H-6V33Q-13 38-18 32L-17 8Z','url(#gv)',ST),'standard foot'),
 (SHK+re(-14,-12,28,9,'url(#gs)',2,ST)+pa('M-22-4H22V28Q19 38 11 32V8H-11V32Q-19 38-22 28Z','url(#gv)',ST)+li('M0-2V6','#1d1f21',4),'cording foot'),
 (SHK+re(-14,-12,28,9,'url(#gs)',2,ST)+pa('M-22-4H22V34Q18 40 12 34H-12Q-18 40-22 34ZM-4 2H4V26H-4Z','url(#gv)','fill-rule="evenodd" '+ST)+li('M-13 2V28M13 2V28','#6b7076',2.4,'stroke-dasharray="5 4"')+pa('M-5 34L0 40L5 34Z','#1d1f21'),'buttonhole foot'),
 (ci(0,18,20,'#7f9fb5','stroke="#4d6b80" stroke-width="2"')+ci(-6,18,3,INK)+ci(6,18,3,INK)+SHK+pa('M-17-10H17V14H9V2H-9V14H-17Z','url(#gv)',ST),'button foot'),
 (SHK+pa('M-18-10H18V32H4V10H-4V32H-18Z','url(#gv)',ST)+pa('M-6 14Q14 6 15 20Q15 32 2 31Q-6 30-4 22Q0 16 7 20','none','stroke="#1d1f21" stroke-width="3.2" stroke-linecap="round"'),'hemmer foot'),
 (SHK+li('M12-20L24-30L27-6L14 2','#8d9298',4)+li('M0-8V12','#8d9298',8)+ci(0,24,13,'none','stroke="#4c5156" stroke-width="8"')+ci(0,24,13,'none','stroke="#d9dcdf" stroke-width="5"'),'darning foot')]
p=P('afeet',0,0,400,'The six feet from the box: standard, cording, buttonhole, button, hemmer and darning')
for i,(g,t) in enumerate(FT): nitem(p,i,i+1,g,t)
CLIPS=''.join(re(x,16,7,12,'#8d9298',1,ST) for x in(-28,21))
BOBT=ci(0,0,26,'url(#gv)',ST)+''.join(ci(*pol(0,0,16,60*a),3.6,'#5a4a30') for a in range(6))+ci(0,0,6.5,'#5a4a30')
TL=[(CLIPS+pa('M-34-22H34V18H-34Z','url(#gt)',ST)+el(0,-3,17,11,'url(#gv)',ST)+ci(0,-3,3.6,'#1d1f21'),'darning plate'),
 (CLIPS+pa('M-34-22H34V18H-34Z','url(#gt)',ST)+re(-13,-6,26,7,'#1d1f21',3),'button plate'),
 (f'<g transform="rotate(38)">{re(-8,-46,16,44,"#8d4f2a",6)}{re(-3,-2,6,16,"url(#gs)")}{pa("M-3 14H3L9 26Q6 40-3 36Z","url(#gv)",ST)}</g>','buttonhole knife'),
 (re(-6,-48,12,26,'url(#gs)',2,ST)+re(-13,-24,26,9,'url(#gv)',2,ST)+pa('M-10-15H-5V24L-7.5 36L-10 24ZM5-15H10V24L7.5 36L5 24Z','url(#gs)','stroke="#4c5156"')+li('M-7.5 18V25M7.5 18V25','#1d1f21',2),'twin needle'),
 (tr(BOBT,-14,-10)+tr(BOBT,16,10),'bobbins'),(SCR,'screwdrivers')]
p=P('atools',0,0,400,'Darning plate, button plate, buttonhole knife, twin needle, bobbins and screwdriver')
for i,(g,t) in enumerate(TL): nitem(p,i,i+1,g,t)
p=P('adiscs',0,0,400,'The stitch of each of the ten discs that came with the machine')
p(re(82,10,304,280,'#fffaf4',6)); R0='#b3202a'
def rowd(i,n,g): y=26+i*27.6; p(f'<text x="72" y="{f(y+6)}" text-anchor="end" font-size="18.5" class="l" fill="{INK}">{n}</text>',f'<g transform="translate(96 {f(y)})">{g}</g>')
def poly(P,w=2.2,e=''): return li('M'+'L'.join(ps(q) for q in P),R0,w,e)
xs=lambda st,n: [st*i for i in range(n)]
rowd(0,'01',poly([(x,7*(1 if i%4==0 else -1 if i%4==2 else 0)) for i,x in enumerate(xs(5,56))])+''.join(ci(x,7*(1 if i%4==0 else -1 if i%4==2 else 0),1.9,INK) for i,x in enumerate(xs(5,56))))
rowd(1,'02',poly([(x*.5,7*math.sin(x/9)) for x in range(0,552,3)],2.4,'stroke-dasharray="6 4"'))
rowd(2,'03',poly([(x,7 if i%2 else -7) for i,x in enumerate(xs(5,56))]))
rowd(3,'05',poly([(x*2.5,(7 if i%2 else 7-13*abs(math.sin(x*2.5*math.pi/46)))) for i,x in enumerate(range(0,111))],1.7))
rowd(4,'06',poly([(x*2.5,(8-abs((x*2.5)%46-23)/23*11)+(4 if i%2 else -4)-2) for i,x in enumerate(range(0,111))],1.7))
rowd(5,'10',poly([(x,(-7 if i%6==4 else 4 if i%2 else 7)) for i,x in enumerate(xs(7.6,37))]))
rowd(6,'101',''.join(poly([(x,-7),(x+11,7)],1.8)+poly([(x+11,-7),(x,7)],1.8) for x in range(0,275,11))+poly([(0,-7),(275,-7)],2.4,'stroke-dasharray="6 5"')+poly([(0,7),(275,7)],2.4,'stroke-dasharray="6 5"'))
rowd(7,'107',poly([(0,0),(275,0)])+''.join(poly([(x,-8),(x+9,0)] if (x//17)%2 else [(x,8),(x+9,0)]) for x in range(0,262,17)))
rowd(8,'108',poly([q for x in range(0,264,22) for q in((x,7),(x+15,-7),(x+17,6),(x+2,7),(x+22,7))]))
rowd(9,'109',poly([q for x in range(0,264,24) for q in((x,7),(x+7,0),(x+4,-8),(x+7,0),(x+17,0),(x+20,-8),(x+17,0),(x+24,7))]))
# ---- the rubber pulley. Front of the machine: the motor stands upright, its pulley rubs on the inner face of the handwheel
RUB='#26282b'
PINH=ci(0,-33,4.2,'#d9dcdf','stroke="#1d1f21" stroke-width="1.5"')
def pulley(x,y,k=1,flat=False,pin=True,new=False):
    g=re(-12,-48,24,30,'#6d4a30' if not new else '#8d9298',3,'stroke="#2b2d30" stroke-width="1.5"')+pa('M-23-20H23V12H-23Z' if not flat else 'M-23-20H23Q17-4 23 12H-23Z',RUB,'stroke="#0d0e0f" stroke-width="1.5"')+''.join(li(f'M-22 {yy}H{21 if not flat else 17}','#55595e',1.2) for yy in(-13,-5,3))
    return f'<g transform="translate({x} {y}) scale({k})">{g}{PINH if pin else ""}</g>'
def motor(x,y): return re(x-52,y,104,84,'#4c5156',10,'stroke="#1d1f21" stroke-width="2"')+''.join(re(x-40+i*18,y+14,9,56,'#2b2d30',3) for i in range(5))+re(x-16,y-10,32,12,'url(#gs)',3)
def zig(x0,x1,y,n=7,a=7): return li('M'+'L'.join(f'{f(x0+(x1-x0)*i/n)} {f(y+(0 if i in(0,n) else a if i%2 else -a))}' for i in range(n+1)),'#5c6166',3)
def whl(x,y,r,w=26): return pa(f'M{x} {y-r}H{x+w-8}Q{x+w} {y-r} {x+w} {y-r+10}V{y+r-10}Q{x+w} {y+r} {x+w-8} {y+r}H{x}Z','url(#gp)','stroke="#8d544d" stroke-width="2"')+re(x,y-r+3,5,2*r-6,'#d9dcdf')
def knobs(x,y): return re(x,y-24,26,48,'url(#gc)',5,'stroke="#8f7247" stroke-width="1.8"')+''.join(li(f'M{x+3} {y-18+i*7.2}H{x+23}','#cfb07c',1.6) for i in range(6))
p=P('pwhat',0,0,400,'Cutaway of the handwheel end: the rubber pulley on the motor touches the inside of the handwheel')
p(pa('M0 0H262V300H0Z','url(#gc)')+pa('M96 26H262V300H96Q84 160 96 26Z','#3a2d24')+li('M262 0V22','#8f7247',2.5)+re(60,82,262,18,'url(#gs)',2,'stroke="#5c6166" stroke-width="1.2"')+re(132,66,30,50,'url(#gv)',3,ST))
p(re(222,140,10,76,'url(#gs)')+motor(227,206)+pulley(227,180,1.1)+whl(253,91,86)+knobs(280,91)); p(zig(279,322,246)+re(322,226,9,40,'url(#gb)',2)); p.ring(252,176,19)
p.lab(338,34,'handwheel',272,40); p.lab(346,150,'knob in|the middle',300,104); p.lab(70,176,'rubber|pulley',206,176); p.lab(74,250,'motor',182,250); p.lab(321,204,'they touch here',262,178); p.lab(296,284,'spring pulls the motor',300,250)
p=P('pcare',0,0,400,'With the knob tight the wheel presses on the rubber. With the knob loose the rubber can rest')
for dx,loose in((0,False),(204,True)):
    o=6 if loose else 0
    p(re(dx+4,8,188,284,'#e4c9c0',10)+re(dx+20,76,140,14,'url(#gs)',2)+re(dx+56,116,10,70,'url(#gs)')+motor(dx+60,196)+pulley(dx+60,168,1.12,not loose)+whl(dx+(86 if loose else 81),83,62 if False else 88,22)+knobs(dx+(120 if loose else 104),83))
p(li('M196 0V300','#fff',6)); p.arr('M352 58H380'); p.lab(98,28,'knob tight:|rubber is pressed'); p.lab(302,28,'knob loose:|rubber can rest'); p.ring(82,160,15); p.ring(288,160,15)
p=P('popen',0,0,400,'Two kinds of centre knob: an early one with a small screw, a later one with an open ring')
def rim(cx): return ci(cx,112,92,'url(#gp)','stroke="#8d544d" stroke-width="2.5"')+ci(cx,112,66,'#8d544d')+ci(cx,112,62,'#c98f86')
p(rim(98),''.join(li(f'M{ps(pol(98,112,42,a))}L{ps(pol(98,112,47,a))}','#8f7247',2) for a in range(0,360,9)),ci(98,112,43,'url(#gc)','stroke="#8f7247" stroke-width="2"'),ci(98,112,12,'#8d9298',ST),ci(98,112,5,'#2b2d30'),screw(72,130,8.5,30))
star='M'+'L'.join(ps(pol(302,112,44 if i%2 else 37,i*22.5)) for i in range(16))+'Z'
p(rim(302),pa(star,'#3a2621','stroke="#1d1310" stroke-width="2" stroke-linejoin="round"'),ci(302,112,15,'#1d1310'),ci(302,112,9,'url(#gv)',ST),pa(f'M{ps(pol(302,112,13,50))}A13 13 0 1 1 {ps(pol(302,112,13,130))}','none','stroke="#f4f6f7" stroke-width="4.5" stroke-linecap="round"'))
p.lab(98,20,'early machines'); p.lab(302,20,'later machines'); p.lab(74,196,'1  small screw',72,132); p.lab(312,196,'2  open ring',305,125); p.arr('M136 74A54 54 0 0 0 82 60')
for x,g in((36,ci(0,0,20,'url(#gv)','stroke="#4c5156" stroke-width="1.5"')+ci(0,0,10,'var(--pic)',ST)),(92,li('M'+'L'.join(ps(pol(0,0,15+ (2.5 if i%2 else -2.5)*0,i*12,15+(3 if (i//3)%2 else -1))) for i in range(31)),'#6b7076',8)+li('M'+'L'.join(ps(pol(0,0,15,i*12,15+(3 if (i//3)%2 else -1))) for i in range(31)),'#d9dcdf',5)),(148,''.join(li(f'M{ps(pol(0,0,14,a))}L{ps(pol(0,0,22,a))}','#6b7076',6) for a in range(0,360,45))+ci(0,0,15,'url(#gv)',ST)+ci(0,0,8,'var(--pic)',ST))): p(f'<g transform="translate({x} 254)">{g}</g>')
p.lab(292,254,'washers: take a|photo of the order',172,254)
p=P('plook',0,0,400,'The rubber pulley seen with the handwheel off, next to a round and a flat pulley from above')
p(re(6,6,232,288,'url(#gc)',30)+ci(122,132,108,'#2e241d','stroke="#8f7247" stroke-width="3"')+pa('M40 62A108 108 0 0 1 204 62L172 150H72Z','url(#gt)')+ci(122,96,30,'url(#gv)',ST)+ci(122,96,16,'url(#gs)',ST)+ci(122,96,6,'#2b2d30')+re(116,158,12,60,'url(#gs)')+pulley(122,206,1.05,True)+pa('M70 226H174V240H70Z','#4c5156')); p.num(200,196,1,148,196)
def topv(x,y,flat): return (ci(x,y,38,RUB,'stroke="#0d0e0f" stroke-width="2"') if not flat else pa(f'M{x-38} {y}A38 38 0 0 1 {x+24} {y-29.5}L{x+24} {y+29.5}A38 38 0 0 1 {x-38} {y}Z',RUB,'stroke="#0d0e0f" stroke-width="2"'))+ci(x,y,19,'#6d4a30')+ci(x,y,9,'url(#gv)',ST)
p(topv(318,72,False),topv(318,206,True),li('M350 170V242',RED,4)); p.lab(318,132,'good: round'); p.lab(318,268,'worn: flat side'); p.lab(122,276,'handwheel off')
def pinview(new=False,up=0):
    g=re(182,206,16,60,'url(#gs)',0,ST)+re(120,250,140,50,'#4c5156',8,'stroke="#1d1f21" stroke-width="2"')+re(182,40,16,170,'url(#gs)',2,ST)
    return g+tr(pulley(190,170,1.9,False,False,new),0,up)
p=P('ppin',0,0,400,'A flat punch pushing the hollow pin out of the pulley, with a cloth underneath')
p(pinview(),re(84,99,102,9,'url(#gs)',2,'stroke="#1d1f21" stroke-width="1.6"')+li('M88 103.5H160','#1d1f21',1.4),re(213,100,78,7,'url(#gs)',1,ST)+re(286,92,64,23,'#d6202c',6)+pa('M356 74H378V134H356Z','url(#gb)'),pa('M66 214Q130 200 190 212Q250 222 318 208L326 232Q250 248 190 238Q126 228 60 240Z',CLO)+pa('M66 214Q130 200 190 212Q250 222 318 208L319 214Q250 228 190 218Q126 206 65 220Z',CLB)); p.arr('M150 76H96'); p.num(56,104,1,86,104); p.num(286,64,2,280,100); p.arr('M190 38V14'); p.num(232,26,3); p.lab(330,262,'cloth to|catch the pin',290,224); p.lab(66,276,'motor',130,276)
p=P('pnew',0,0,400,'Pliers pressing the pin straight into the new pulley')
JAW=lambda s:pa(f'M{190+s*34} 78H{190+s*52}L{190+s*150} 10H{190+s*196}L{190+s*82} 128H{190+s*34}Z','url(#gb)','stroke="#0d0e0f" stroke-width="1.5"')
p(pinview(True),re(152,99,76,9,'url(#gs)',2,'stroke="#1d1f21" stroke-width="1.6"'),JAW(-1),JAW(1)); p.arr('M66 104H134'); p.arr('M314 104H246'); p.lab(190,24,'pin straight',190,96); p.lab(330,196,'new pulley',240,176); p.lab(76,216,'press slowly')
P('mini',-60,-60,1180,'The Elna Supermatic').use('F').use('Fs').use('Fn')
CSS=':root{--pic:#efdcd5}.l{font-family:Figtree,sans-serif;font-weight:700}svg{display:block}'
FONT='<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=Damion&display=swap">'
HID=f'<svg width=0 height=0 style="position:absolute"><defs>{DEFS}{"".join(f"""<g id="{k}">{v}</g>""" for k,v in SYM.items())}</defs></svg>'
if __name__=='__main__':
    import sys,os
    keys=list(D); n=int(sys.argv[2]); 
    for i in range(0,len(keys),n):
        g=''.join(f'<div><b>{k}</b>{D[k].out()}</div>' for k in keys[i:i+n])
        open(f'{sys.argv[1]}/s{i//n}.html','w').write(f'<!DOCTYPE html><meta charset=utf-8>{FONT}<style>{CSS}body{{margin:8px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px;font:12px sans-serif}}svg{{width:100%}}</style>{HID}{g}')
    print(len(keys),keys)
