{
/* the buttons and menus are outside the pages: a page with the same id (a page called "back") must not take their place */
const L=document.documentElement.lang,T=window.TXT,$=s=>[...document.querySelectorAll(s)].find(e=>!e.closest('section')),S=[...document.querySelectorAll('section')];
const sel=$('#go'),play=$('#play'),cap=$('#cap'),voice=$('#voice'),auto=$('#auto'),main=$('main');
let at=0,line=0,on=false,run=0,cur=null,keep=null;
const store={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
/* pages */
function show(i,focus){
  i=Math.max(0,Math.min(S.length-1,i));at=i;line=0;mark(null);
  S.forEach((s,n)=>s.classList.toggle('on',n===i));
  const id=S[i].id;sel.value=id;main.scrollTop=0;$('#num').textContent=(i+1)+' / '+S.length;
  $('#back').disabled=i===0;$('#next').disabled=i===S.length-1;
  if(location.hash.slice(1)!==id)history.replaceState(null,'',i||location.hash?'#'+id:location.pathname);
  document.querySelectorAll('.lang a').forEach(a=>a.href=a.dataset.h+(i?'#'+id:''));
  const h=S[i].querySelector('h1,h2');document.title=(i?h.textContent+' – ':'')+T.title;
  if(focus){h.tabIndex=-1;h.focus({preventScroll:true})}
  fit();if(on)speak();
}
/* on a computer the whole page should fit: make the text a little smaller if it doesn't */
function fit(){const s=S[at];s.style.fontSize='';if(innerWidth<=820||!at)return;
  let f=parseFloat(getComputedStyle(s).fontSize);while(f>14.6&&s.offsetHeight>main.clientHeight){f-=.5;s.style.fontSize=f+'px'}
  if(s.offsetHeight>main.clientHeight)s.style.fontSize=''}
addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);
const go=(d,f)=>{const n=at+d;if(n>=0&&n<S.length)show(n,f)};
const fromHash=()=>{const n=S.findIndex(s=>s.id===location.hash.slice(1));return n<0?0:n};
/* voice */
const synth=window.speechSynthesis;
const HER={en:'Ava Zoe Allison Susan Samantha Serena Kate Stephanie Martha Karen Matilda Moira Fiona Tessa Nicky Joelle Noelle Sonia Libby Maisie Aria Jenny Michelle Emma Ana Natasha Hazel Zira Catherine Female',it:'Emma Federica Alice Elsa Isabella Paola Fabiola Fiamma Imelda Irma Palmira Pierina',de:'Petra Anna Helena Katja Amala Seraphina Louisa Klarissa Elke Gisela Majda Tanja Hedda Ingrid Leni Jana Vicki Marlene'}[L].split(' ');
const HIM=/\b(Male|Daniel|Alex|Fred|Tom|Aaron|Arthur|Oliver|Gordon|Rishi|Ralph|Junior|Jamie|Evan|Nathan|Lee|David|Mark|George|Guy|Ryan|Thomas|Brian|Andrew|Christopher|Eric|Roger|Steffan|William|James|Luca|Paolo|Cosimo|Diego|Giuseppe|Benigno|Calimero|Cataldo|Gianni|Lisandro|Rinaldo|Markus|Yannick|Viktor|Martin|Hans|Stefan|Conrad|Killian|Florian|Bernd|Christoph|Kasper|Klaus|Ralf)\b/i;
const ODD=/\b(Eddy|Flo|Grandma|Grandpa|Reed|Rocko|Sandy|Shelley|Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Kathy|Princess|Hysterical|Deranged|Pipe)\b/i;
function score(v){const n=v.name;let s=0;
  const k=HER.findIndex(x=>new RegExp('\\b'+x,'i').test(n));if(k>=0)s+=100-k;if(HIM.test(n)&&k<0)s-=200;if(ODD.test(n))s-=400;
  if(/premium/i.test(n+v.voiceURI))s+=80;else if(/natural|neural/i.test(n))s+=75;else if(/enhanced|erweitert|ottimizzat/i.test(n+v.voiceURI))s+=60;else if(/google/i.test(n)&&!HIM.test(n))s+=125;
  if(/compact|espeak/i.test(n+v.voiceURI))s-=30;return s}
function voices(){return synth?synth.getVoices().filter(v=>v.lang.toLowerCase().replace('_','-').split('-')[0]===L).sort((a,b)=>score(b)-score(a)):[]}
function fill(){const vs=voices().filter(v=>!ODD.test(v.name)),was=store.get('voice-'+L);
  voice.innerHTML='';const seen={};for(const v of vs){if(seen[v.voiceURI])continue;seen[v.voiceURI]=1;const o=document.createElement('option');o.value=v.voiceURI;o.textContent=v.name;voice.append(o)}
  if(was&&vs.some(v=>v.voiceURI===was))voice.value=was;voice.disabled=!vs.length;if(!vs.length){const o=document.createElement('option');o.textContent=T.std;voice.append(o)}}
if(synth){fill();if(synth.addEventListener)synth.addEventListener('voiceschanged',fill);else synth.onvoiceschanged=fill}
const lines=()=>{const s=S[at];return s.dataset.v?JSON.parse(s.dataset.v).map(t=>({t,cap:1})):[...s.querySelectorAll('[data-s]')].map(e=>({t:e.dataset.s,e}))};
function mark(e){if(cur)cur.classList.remove('say');cur=e;if(e){e.classList.add('say');const r=e.getBoundingClientRect(),m=main.getBoundingClientRect();if(r.bottom>m.bottom||r.top<m.top)e.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}}
function button(){play.setAttribute('aria-pressed',on);play.querySelector('span').textContent=on?T.pause:T.listen;play.querySelector('path').setAttribute('d',on?'M3 2h5v16H3zM12 2h5v16h-5z':'M4 1.5v17L18 10z')}
function stop(msg){on=false;run++;if(synth)synth.cancel();mark(null);cap.textContent=msg||'';button()}
function speak(){
  const me=++run,ls=lines();let quick=0;synth.cancel();cap.textContent='';
  const next=()=>{
    if(me!==run)return;
    if(line>=ls.length){line=0;mark(null);cap.textContent='';if(auto.checked&&at<S.length-1){setTimeout(()=>{if(me===run)show(at+1)},700)}else stop();return}
    const x=ls[line],u=new SpeechSynthesisUtterance(x.t),v=voices().find(v=>v.voiceURI===voice.value);
    if(v)u.voice=v;u.lang=v?v.lang.replace('_','-'):{en:'en-GB',it:'it-IT',de:'de-DE'}[L];u.rate=.92;
    mark(x.e||null);if(x.cap)cap.textContent=x.t;
    const t0=performance.now();
    /* some built-in browsers drop the sentence without a sound: say so instead of racing through the page */
    u.onend=()=>{if(me!==run)return;quick=performance.now()-t0<120?quick+1:0;if(quick>1){stop(T.fail);return}line++;setTimeout(next,380)};
    u.onerror=e=>{if(me===run&&e.error!=='canceled'&&e.error!=='interrupted')stop(/language|voice/.test(e.error)?T.none:T.fail)};
    keep=u;synth.speak(u)};
  setTimeout(next,60)}
play.onclick=()=>{
  if(on){stop();return}
  if(!synth){stop(T.fail);return}
  if(synth.getVoices().length&&!voices().length){stop(T.none);return}
  on=true;button();speak()};
voice.onchange=()=>{store.set('voice-'+L,voice.value);if(on)speak()};
auto.checked=store.get('auto')==='1';auto.onchange=()=>store.set('auto',auto.checked?'1':'0');
/* moving */
$('#back').onclick=()=>go(-1);$('#next').onclick=()=>go(1);
sel.onchange=()=>show(S.findIndex(s=>s.id===sel.value),1);
addEventListener('hashchange',()=>show(fromHash(),1));
addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey||/SELECT|INPUT/.test(e.target.tagName))return;
  const k=e.key;if(k==='ArrowRight'||k==='PageDown'){go(1,1);e.preventDefault()}else if(k==='ArrowLeft'||k==='PageUp'){go(-1,1);e.preventDefault()}
  else if(k==='Home')show(0,1);else if(k==='End')show(S.length-1,1);
  else if(k==='Escape')$('.opt').open=false;
  else if(k===' '&&!/BUTTON|A|SUMMARY/.test(e.target.tagName)){play.click();e.preventDefault()}});
document.addEventListener('click',e=>{const o=$('.opt');if(o.open&&!o.contains(e.target))o.open=false});
let tx=0,ty=0;main.addEventListener('touchstart',e=>{tx=e.touches.length>1?1e9:e.touches[0].clientX;ty=e.touches[0].clientY},{passive:true});
main.addEventListener('touchend',e=>{const x=e.changedTouches[0].clientX-tx,y=e.changedTouches[0].clientY-ty;if(Math.abs(x)>60&&Math.abs(x)<2000&&Math.abs(x)>2*Math.abs(y))go(x<0?1:-1)},{passive:true});
addEventListener('pagehide',()=>{if(synth)synth.cancel()});
button();show(fromHash());
}
