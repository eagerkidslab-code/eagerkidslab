const $=id=>document.getElementById(id);
const COL=['#bf4632','#3d7c52','#edbb4b','#3255b4'], TINT=['#f8e2de','#d5e2d8','#fcf4e2','#d0d9f0'], SHADE=['#993625','#2f6241','#cb9834','#26428f'];
const CN=['Red','Green','Yellow','Blue'], LET=['L','U','O','D'], BOT=['Pip','Bo','Dot','Max'];
const PATH='1,6 2,6 3,6 4,6 5,6 6,5 6,4 6,3 6,2 6,1 6,0 7,0 8,0 8,1 8,2 8,3 8,4 8,5 9,6 10,6 11,6 12,6 13,6 14,6 14,7 14,8 13,8 12,8 11,8 10,8 9,8 8,9 8,10 8,11 8,12 8,13 8,14 7,14 6,14 6,13 6,12 6,11 6,10 6,9 5,8 4,8 3,8 2,8 1,8 0,8 0,7 0,6'.split(' ').map(s=>s.split(',').map(Number));
const HOME=[i=>[1+i,7],i=>[7,1+i],i=>[13-i,7],i=>[7,13-i]], YARD=[[0,0],[9,0],[9,9],[0,9]], END=[[6.5,7.5],[7.5,6.5],[8.5,7.5],[7.5,8.5]];
const SAFE=[0,8,13,21,26,34,39,47];
const get=(k,d)=>{try{return JSON.parse(localStorage[k])||d}catch(e){return d}};
const put=(k,v)=>{try{localStorage[k]=JSON.stringify(v)}catch(e){$('msg').textContent='This browser is blocking saves.'}};
let DB=get('ludoProfiles',{}), saved=get('ludoGame',null), seats=['guest',null,'cpu',null], pieces=4, G=null;
const stats=()=>({games:0,wins:0,caps:0,score:0});
const make=(tag,props,...kids)=>{const e=Object.assign(document.createElement(tag),props);e.append(...kids);return e};

const LOGO='<svg width="44" height="44" viewBox="0 0 2 2"><path fill="#bf4632" d="M0 0h1v1H0z"/><path fill="#3d7c52" d="M1 0h1v1H1z"/><path fill="#3255b4" d="M0 1h1v1H0z"/><path fill="#edbb4b" d="M1 1h1v1H1z"/><circle cx="1" cy="1" r=".42" fill="#fff"/></svg>';
function face(c,cpu){return `<svg width="46" height="46" viewBox="0 0 46 46"><rect width="46" height="46" rx="12" fill="${TINT[c]}"/>${cpu?'<path d="M19 18 15 8M27 18l4-10" stroke="#1d1b2c" stroke-width="2"/><circle cx="15" cy="8" r="3" fill="none" stroke="#1d1b2c" stroke-width="2"/><circle cx="31" cy="8" r="3" fill="none" stroke="#1d1b2c" stroke-width="2"/>':''}<circle cx="23" cy="29" r="14" fill="${COL[c]}"/><path d="${cpu?'M15 26q3 3 6 0M25 26q3 3 6 0M19 35h8':'M18 25v2M28 25v2M17 32q6 6 12 0'}" fill="none" stroke="${cpu?'#1d1b2c':'#fff'}" stroke-width="2.5" stroke-linecap="round"/></svg>`}
const nameOf=(v,c)=>v=='cpu'?BOT[c]:v=='guest'?CN[c]:DB[v].name;

function ask(title,choices){$('dt').textContent=title;$('opts').replaceChildren(...choices.map(([t,f])=>make('button',{textContent:t,onclick:()=>{$('dlg').close();f()}})),make('button',{textContent:'Close',onclick:()=>$('dlg').close()}));$('dlg').showModal()}
const PALS=['Fox','Owl','Panda','Otter','Tiger','Koala','Penguin','Bunny'];
function newProfile(done){
  const free=PALS.filter(n=>!Object.values(DB).some(a=>a.name==n));
  ask(free.length?'Pick a player name':'All names are taken',free.map(n=>[n,()=>{const id='p'+Date.now();DB[id]={id,name:n,s:stats()};put('ludoProfiles',DB);done(id)}]));
}
function pick(c){ask(`Who plays ${CN[c]}?`,[['Guest','guest'],['Computer','cpu'],...Object.values(DB).filter(a=>!seats.includes(a.id)).map(a=>[a.name,a.id]),['Leave empty',null]].map(([t,v])=>[t,()=>{seats[c]=v;render()}]))}
function render(){
  $('seats').replaceChildren(...[0,1,3,2].map(c=>{
    const v=seats[c],b=make('button',{className:'seat',onclick:()=>pick(c)});b.style.background=COL[c];
    b.innerHTML=`<b>${LET[c]}</b><span class="who">${v?face(c,v=='cpu')+'<span><big></big><small></small></span>':'+ Add a player'}</span>`;
    b.firstChild.style.color=v?SHADE[c]:'#fff';
    b.lastChild.style.background=v?'':COL[c];
    if(c==2)b.lastChild.style.color='#1d1b2c';
    if(v){b.querySelector('big').textContent=nameOf(v,c);b.querySelector('small').textContent=v=='cpu'?'Computer':v=='guest'?'Guest':'Profile'}
    return b}));
  $('full').className=pieces==4?'on':'';$('quick').className=pieces==2?'on':'';
  $('start').disabled=seats.filter(Boolean).length<2;$('resume').hidden=!saved;
  $('plist').replaceChildren(...Object.values(DB).map(a=>{const d=make('button',{textContent:'Delete',onclick:()=>ask(`Delete ${a.name}?`,[['Delete profile',()=>{delete DB[a.id];seats=seats.map(v=>v==a.id?null:v);if(saved&&saved.pl.some(P=>P.id==a.id)){saved=null;put('ludoGame',null)}put('ludoProfiles',DB);render()}]])});
    return make('div',{className:'row'},make('div',{},make('strong',{textContent:a.name}),make('p',{textContent:`Level ${1+Math.floor(a.s.score/500)}, ${a.s.score} points. ${a.s.wins} wins in ${a.s.games} games, ${a.s.caps} captures.`})),d)}));
}
function view(v){
  $('home').hidden=v=='game';$('game').hidden=v!='game';
  if(v!='game'){G=null;$('vSeats').hidden=v!='seats';$('vProfiles').hidden=v!='profiles';render()}
  document.querySelectorAll('header').forEach(h=>{
    const nav=(t,f,on)=>make('button',{textContent:t,onclick:f,className:on?'on':''});
    h.innerHTML=`<span class="logo">${LOGO}Ludo</span>`;h.append(nav('Seats',()=>view('seats'),v=='seats'),nav('Profiles',()=>view('profiles'),v=='profiles'),nav('Rules',rules),make('a',{href:'/games',textContent:'All games'}))});
}
function rules(){ask('How to play',[]);$('opts').prepend(make('p',{textContent:'Roll a 6 to bring a piece out. A 6, a capture or reaching home earns another roll, but three sixes in a row lose the turn. Land on a rival to send it back, except on starred and starting squares. You need the exact number to get home. A capture scores 10, a piece home 25 and a win 100.'}))}

const el=(tag,a,parent=$('board'))=>{const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const k in a)e.setAttribute(k,a[k]);parent.append(e);return e};
const rect=(x,y,w,h,fill)=>el('rect',{x,y,width:w,height:h,fill,stroke:'#8b8d98','stroke-width':.03});
const label=(x,y,t,size,fill,parent)=>{el('text',{x,y,'text-anchor':'middle','font-size':size,'font-family':"'Bagel Fat One',system-ui",fill},parent).textContent=t};
function draw(){
  $('board').textContent='';rect(0,0,15,15,'#fff');
  YARD.forEach(([x,y],c)=>{const P=G.pl.find(p=>p.c==c);rect(x,y,6,6,P?COL[c]:TINT[c]);if(!P)return;
    label(x+3,y+1.1,P.name,.65,c==2?'#1d1b2c':'#fff');
    for(let i=0;i<pieces;i++)el('circle',{cx:x+1.7+(i%2)*2.6,cy:y+2.2+(i>>1)*2.4,r:.85,fill:'#fff'})});
  PATH.forEach(([x,y],i)=>{rect(x,y,1,1,i%13==0?COL[i/13]:'#fff');if(SAFE.includes(i)&&i%13)label(x+.5,y+.8,'★',.8,'#b9b9bf')});
  HOME.forEach((f,c)=>{for(let i=0;i<5;i++)rect(...f(i),1,1,COL[c])});
  ['.25,7.25 .8,7.5 .25,7.75','7.25,.25 7.75,.25 7.5,.8','14.75,7.25 14.2,7.5 14.75,7.75','7.25,14.75 7.75,14.75 7.5,14.2'].forEach((points,c)=>el('polygon',{points,fill:COL[c]}));
  ['6,6 6,9','6,6 9,6','9,6 9,9','6,9 9,9'].forEach((s,c)=>el('polygon',{points:s+' 7.5,7.5',fill:COL[c],stroke:'#fff','stroke-width':.07}));
}
function xy(c,p,i){
  if(p<0)return[YARD[c][0]+1.7+(i%2)*2.6,YARD[c][1]+2.2+(i>>1)*2.4];
  if(p==56)return[END[c][0]+(i%2-.5)*.4,END[c][1]+((i>>1)-.5)*.4];
  const [x,y]=p<51?PATH[(c*13+p)%52]:HOME[c](p-51);return[x+.5,y+.5];
}
function place(){
  const all=G.pl.flatMap(P=>P.t.map((p,i)=>({P,i,at:xy(P.c,p,i)})));
  all.forEach(o=>{const g=all.filter(q=>q.at+''==o.at+''),off=(g.indexOf(o)-(g.length-1)/2)*Math.min(.3,.7/g.length);
    o.P.el[o.i].style.transform=`translate(${o.at[0]+off}px,${o.at[1]}px)`});
}
function start(){
  const pl=seats.map((v,c)=>v&&{c,v,id:v!='cpu'&&v!='guest'?v:null,cpu:v=='cpu',name:nameOf(v,c),t:Array(pieces).fill(-1),s:stats()}).filter(Boolean);
  run({turn:0,six:0,pending:0,pieces,pl});
}
function run(s){
  pieces=s.pieces;view('game');
  G={turn:s.turn,six:s.six,pending:s.pending,busy:false,over:false,pl:s.pl.map(P=>({...P,t:[...P.t],el:[]}))};
  draw();
  G.pl.forEach(P=>P.t.forEach((_,i)=>{
    const g=el('g',{class:'tk','aria-label':`${P.name} piece ${i+1}`});
    el('circle',{cy:.08,r:.38,fill:'#1d1b2c'},g);el('circle',{r:.32,fill:COL[P.c],stroke:'#fff','stroke-width':.04},g);label(0,.15,LET[P.c],.42,P.c==2?'#1d1b2c':'#fff',g);
    g.onclick=()=>{if(g.classList.contains('can'))move(P,i)};
    g.onkeydown=e=>{if(e.key=='Enter'){g.onclick()}};P.el[i]=g;
  }));
  $('die').className='';dice(1);place();begin(true);
}
function snapshot(){saved={turn:G.turn,six:G.six,pending:G.pending,pieces,pl:G.pl.map(({el,...P})=>({...P,t:[...P.t]}))};if(G.pl.some(P=>P.id))put('ludoGame',saved)}
let spins=0;
const cube=make('span',{className:'cube'});
[1,6,3,4,5,2].forEach((n,k)=>{
  const on={1:[4],2:[2,6],3:[2,4,6],4:[0,2,6,8],5:[0,2,4,6,8],6:[0,2,3,5,6,8]}[n],f=make('span',{});
  f.innerHTML=[...Array(9)].map((_,i)=>`<i class="${on.includes(i)?'on':''}"></i>`).join('');
  f.style.transform=['','rotateY(180deg)','rotateY(90deg)','rotateY(-90deg)','rotateX(90deg)','rotateX(-90deg)'][k]+' translateZ(60px)';
  cube.append(f);
});
$('die').append(cube);
function dice(v){
  const [x,y]={1:[0,0],2:[90,0],3:[0,-90],4:[0,90],5:[-90,0],6:[0,180]}[v];
  cube.style.transform=`translateZ(-60px) rotateX(${x+spins*360}deg) rotateY(${y+spins*360}deg)`;
}
function panel(){
  $('list').replaceChildren(...G.pl.map((P,k)=>{const h=P.t.filter(p=>p==56).length,r=make('div',{className:'row'+(k==G.turn?' on':'')});
    r.innerHTML=face(P.c,P.cpu)+`<div><strong></strong><span>${h} of ${pieces} home</span><progress max="${pieces}" value="${h}"></progress></div>`;r.querySelector('strong').textContent=P.name;r.style.setProperty('--c',COL[P.c]);return r}));
  $('keep').hidden=!G.pl.some(P=>P.v=='guest');
}
const later=(f,ms)=>{const g=G;setTimeout(()=>{if(g&&G===g)f()},ms)};
function begin(keep){
  if(!keep)G.pending=0;snapshot();
  const P=G.pl[G.turn];G.busy=false;
  $('game').style.setProperty('--c',COL[P.c]);$('game').style.color=P.c==2?'#1d1b2c':'#fff';
  $('turn').textContent=P.name;$('hint').textContent=P.cpu?'Thinking…':'Your turn. Tap the die.';
  $('die').disabled=$('roll').disabled=P.cpu;panel();if(P.cpu)later(roll,800);
}
function next(){G.six=0;G.turn=(G.turn+1)%G.pl.length;begin()}
function roll(){
  if(!G||G.busy||G.over)return;G.busy=true;$('die').disabled=$('roll').disabled=true;
  const v=G.pending||1+Math.floor(Math.random()*6),P=G.pl[G.turn];G.pending=v;snapshot();tumble(v,()=>settle(P,v));
}
function tumble(v,done){
  const d=$('die');d.className='';
  if(matchMedia('(prefers-reduced-motion:reduce)').matches){dice(v);return done()}
  void d.offsetWidth;d.className='toss';spins+=2;dice(v);$('hint').textContent='Rolling…';
  later(()=>{d.className=v==6?'six':'';$('hint').textContent=`Rolled ${v}.`;done()},900);
}
function settle(P,v){
  G.six=v==6?G.six+1:0;
  if(G.six==3){$('hint').textContent='Three sixes in a row. Turn lost.';return later(next,1200)}
  const can=P.t.map((p,i)=>i).filter(i=>P.t[i]<0?v==6:P.t[i]+v<=56);
  if(!can.length){$('hint').textContent=`Rolled ${v}. No move.`;return later(v==6?begin:next,1100)}
  if(P.cpu)return later(()=>move(P,can.reduce((a,b)=>score(P,b)>score(P,a)?b:a)),500);
  if(can.every(i=>P.t[i]==P.t[can[0]]))return later(()=>move(P,can[0]),400);
  $('hint').textContent=`Rolled ${v}. Pick a piece.`;
  can.forEach(i=>{P.el[i].classList.add('can');P.el[i].setAttribute('tabindex',0);$('board').append(P.el[i])});
}
function victims(P,p){
  if(p<0||p>50)return[];const s=(P.c*13+p)%52;if(SAFE.includes(s))return[];
  return G.pl.filter(Q=>Q!=P).flatMap(Q=>Q.t.map((q,i)=>({Q,i,q})).filter(o=>o.q>=0&&o.q<51&&(o.Q.c*13+o.q)%52==s));
}
function score(P,i){
  const p=P.t[i],n=p<0?0:p+G.pending,s=(P.c*13+n)%52;
  const risk=n<51&&!SAFE.includes(s)&&G.pl.some(Q=>Q!=P&&Q.t.some(q=>{const d=(s-(Q.c*13+q)%52+52)%52;return q>=0&&q<51&&d>0&&d<=6}));
  return n+(n==56?100:0)+(victims(P,n).length?80:0)+(p<0?50:0)+(n>50&&p<=50?30:0)-(risk?40:0);
}
function award(P,key,points){
  for(const s of[P.s,DB[P.id]&&DB[P.id].s])if(s){if(key)s[key]++;s.score+=points}
  if(P.id)put('ludoProfiles',DB);
}
function move(P,i){
  G.pl.forEach(Q=>Q.el.forEach(e=>{e.classList.remove('can');e.removeAttribute('tabindex')}));
  const v=G.pending,to=P.t[i]<0?0:P.t[i]+v;$('board').append(P.el[i]);
  (function step(){
    if(P.t[i]<to){P.t[i]=P.t[i]<0?0:P.t[i]+1;place();return later(step,130)}
    const hit=victims(P,to);hit.forEach(o=>{o.Q.t[o.i]=-1;award(P,'caps',10)});place();
    if(to==56)award(P,null,25);
    if(P.t.every(p=>p==56))return win(P);
    if(v==6||hit.length||to==56){if(v!=6)G.six=0;later(begin,350)}else later(next,350);
  })();
}
function win(W){
  G.over=true;G.pl.forEach(P=>award(P,'games',0));award(W,'wins',100);panel();
  saved=null;put('ludoGame',null);$('turn').textContent=`${W.name} wins!`;$('hint').textContent='Tap Seats to play again.';
}
$('die').onclick=$('roll').onclick=roll;
$('full').onclick=()=>{pieces=4;render()};$('quick').onclick=()=>{pieces=2;render()};
$('start').onclick=start;$('resume').onclick=()=>run(saved);$('how').onclick=rules;
$('new').onclick=()=>newProfile(()=>render());
$('keep').onclick=()=>{const g=G;ask('Save which guest?',g.pl.filter(P=>P.v=='guest').map(P=>[P.name,()=>newProfile(id=>{
  DB[id].s={...P.s};P.id=P.v=id;P.name=DB[id].name;seats[P.c]=id;put('ludoProfiles',DB);
  if(G===g){if(!g.over)snapshot();draw();g.pl.forEach(Q=>Q.el.forEach(e=>$('board').append(e)));panel()}})]))};
view('seats');
