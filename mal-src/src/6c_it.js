/* иттер мен мысықтар (просьба Арсена 30.12.2026): төбет лежит у юрты, на чужого встаёт и лает, другой ходит при косяке;
   тазы парами носятся по аулу, не отходят от хозяина и лежат у костра; кошек немного — у порогов и у очага */
const BREED={ // окрас: [шерсть, второй цвет, 0 — светлые лапы, грудь и морда, 1 — пятна, сила маски]
  tobet:{pet:.55,size:1,walk:1.05,trot:2.3,run:6.2,g:[1.75,3.6],coats:[[[196,186,168],[34,30,27],1,0],[[190,180,162],[36,31,28],1,0],[[194,182,160],[112,76,48],1,0],[[34,30,28],[190,180,162],0,0],[[150,114,74],[198,172,134],0,.85],[[108,100,90],[178,168,152],0,.55],[[190,176,150],[196,184,162],0,.12]]},
  tazy:{pet:.47,size:1,walk:1.05,trot:2.6,run:8.0,g:[1.7,3.9],coats:[[[170,124,78],[208,176,134],0,.35],[[30,27,26],[158,102,54],0,0],[[180,160,128],[198,184,158],0,.25],[[112,101,86],[168,152,126],0,.5],[[132,78,46],[178,132,92],0,.45]]},
  mysyq:{pet:.19,size:1,walk:.55,trot:1.3,run:3.8,g:[.85,1.9],coats:[[[118,106,90],[200,190,174],0,.95],[[172,112,60],[204,188,164],0,.62],[[28,26,26],[198,190,178],0,0],[[196,186,170],[118,102,86],1,0]]}};
const IT=[],SIT=.42;let IW=null,HOMES=[],itClock=0;
const yurt=(j,q,side)=>{const f=IW.f,o=j*7,r=f[o+2],S=Math.sin(f[o+3]),C=Math.cos(f[o+3]);return[f[o]+r*(S*q+C*side),f[o+1]+r*(C*q-S*side)]};
const beside=(x,z,m)=>{const f=IW.f,L=[];for(let j=0;j<f.length;j+=7){const X=x-f[j],Z=z-f[j+1],q=f[j+2]+m;if(X*X+Z*Z<q*q)L.push(j)}return L};
// свободно ли место: m — запас в единицах сайта; own — юрта, у стены которой можно
const vacant=(x,z,m,own=-1)=>{const f=IW.f;if(IW.turf&&IW.turf(x,z)>.03)return false;for(let j=0;j<f.length;j+=7){const X=x-f[j],Z=z-f[j+1],q=f[j+2]*1.05+(j===own*7?.12*m:m);if(X*X+Z*Z<q*q)return false}
  return!IW.blocks.some(([X,Z,r])=>Math.hypot(x-X,z-Z)<r+m)&&!IW.H.some(h=>Math.hypot(x-h.x,z-h.z)<h.R*h.s+m)};
function kennel(W,H){IT.length=0;HOMES=[];itClock=0;IW={...W,H,f:W.f.subarray?W.f.subarray(0,W.n*7):W.f};if(!KIND.tobet)return;const r=rnd_(W.n*13+5),few=W.n<60,held=W.held||new Set;
  for(let j=0;j<W.n;j++){const q=r(),seed=r(),k=held.has(j)&&q<.62||q<(few?.24:.14)?'tobet':q>1-(few?.16:.075)?'mysyq':0;if(k)HOMES.push({j,k,seed,x:W.f[j*7],z:W.f[j*7+1],s:W.ell(W.f[j*7],W.f[j*7+1]),S:null})}
  // у костров: тазы лежит за сәкі, кошка греется с внутренней стороны
  if(W.seat)for(const{k,X,Z,kind,face}of W.hearths||[]){const[x,z]=W.seat(k,X,Z),[u,v]=W.seat(k,...face);HOMES.push({j:-1,k:kind,seed:r(),x,z,s:W.ell(x,z),hearth:1,S:[[x,z,Math.atan2(u-x,v-z)]]})}}
// где лежать у своей юрты: по сторонам двери и сбоку, лицом от стены
function lairs(h){if(h.S)return h.S;const L=[],s=h.s,a=IW.f[h.j*7+3],cat=h.k==='mysyq',held=IW.held?.has(h.j);for(const[q,sd,da]of cat?[[1.10,.36,.2],[1.10,-.36,-.2],[.86,.76,.7],[.86,-.76,-.7]]:held?[[1.12,.92,.35],[1.12,-.92,-.35],[.55,1.22,1.1],[.55,-1.22,-1.1]]:[[1.30,.62,.25],[1.30,-.62,-.25],[1.02,.98,.6],[1.02,-.98,-.6],[.40,1.30,1.2],[.40,-1.30,-1.2]]){const[x,z]=yurt(h.j,q,sd);if(vacant(x,z,(cat?.16:.42)*s,h.j)&&(cat||vacant(x,z,.30*s)))L.push([x,z,a+da+(h.seed-.5)*.8])}return h.S=L}
function pup(kind,x,z,a,seed,o={}){const B=BREED[kind],r=rnd_((seed*1e9)|0),c=B.coats[r()*B.coats.length|0],j=()=>.93+r()*.14;return{kind,type:kind,pet:B.pet,x:x,z:z,wx:x,wz:z,a,s0:IW.ell(x,z),size:kind==='tobet'?.94+r()*.12:.94+r()*.10,v:0,v1:0,w:[0,0],m:0,ph:r(),ig:r(),d:0,d1:0,yaw:0,nod:0,see:0,g:0,chin:0,chin1:0,tl:.4,wg:0,wg1:0,jaw:0,pant:0,bw:-1,bk:0,mode:'rest',wait:0,cool:0,up:0,seed:r(),r,P:null,i:0,nb:[],nt:0,M:new Float32Array(COLS*4),due:0,F:{S:null,lift:1,L:1},shut:0,coat:{tobet:0,tazy:1,mysyq:2}[kind],tint:c[0].map(v=>Math.min(255,v*j())),hair:c[1].map(v=>Math.min(255,v*j())),mask:c[2]*128+Math.round(c[3]*127),t:r()*50,...o}}
// лечь, сесть, встать; половина спит, положив голову на лапы
const settle_=(b,sit,T)=>{b.mode='rest';b.P=null;b.d1=sit?SIT:1;b.wait=T;if(b.kind!=='mysyq')b.pose=!sit&&b.r()<(IW.cold?.55:.14)?'curl':'';b.chin1=!sit&&b.r()<.45?1:0};
const walkTo=(b,x,z,v,then)=>{const s=b.s0,d=Math.hypot(x-b.wx,z-b.wz)/s;b.P=d<2.2||!IW.path?[b.wx,b.wz,x,z]:IW.path([b.wx,b.wz],[x,z],s);if(!b.P)return false;b.i=1;b.v1=v;b.then=then;b.d1=0;b.chin1=0;b.mode='go';b.stuck=0;return true};
// кто сейчас на виду: ближние к взгляду дома, у каждого свой зверь; новые появляются там, где их ещё не видно
function roster(e){IW.cold=e.cold;const L=e.look,first=!IT.length,cap={tobet:14,mysyq:e.cold?3:5,tazy:3},N={tobet:0,mysyq:0,tazy:0},want=new Set;if(!L)return;
  const C=[];for(const h of HOMES){const d=Math.hypot(h.x-L.x,h.z-L.z);if(d<L.r*1.2+9*L.s)C.push([d-(h.hearth?3:0),h])}C.sort((a,b)=>a[0]-b[0]);
  for(const[,h]of C){if(N[h.k]>=cap[h.k])continue;if(!lairs(h).length)continue;N[h.k]++;want.add(h);if(IT.some(b=>b.home===h))continue;const p=h.S[h.S.length>1?(h.seed*h.S.length)|0:0],px=e.sees(p[0],p[1],h.s);if(!first&&px*h.s*BREED[h.k].pet>9)continue;const b=pup(h.k,p[0],p[1],p[2],h.seed,{home:h,up:first?1:0}),q=b.r();if(q<.62||h.hearth){settle_(b,q>.42&&!h.hearth,4+b.r()*40);b.d=b.d1}else{b.mode='stand';b.wait=2+b.r()*6}IT.push(b)}
  // при табунах — по одному-два төбета
  for(const H of IW.H)if(H.seen&&H.px>2.2&&!H.it){H.it=[];const n=H.near&&H.R>13?2:1;for(let i=0;i<n;i++){const phi=H.r()*6.28,b=pup('tobet',H.x+Math.sin(phi)*(H.R+1.6)*H.s,H.z+Math.cos(phi)*(H.R+1.6)*H.s,phi+3.14,H.r(),{herd:H,phi,up:first?1:0,s0:H.s});if(b.r()<.6){settle_(b,b.r()<.4,5+b.r()*30);b.d=b.d1}H.it.push(b);IT.push(b)}}
  // тазы: спутники хозяев и пара, что гоняет по аулу
  const K=IW.kinds||[],men=(e.folk||[]).filter(p=>p.inn===-1&&K.includes(p.k)&&!p.post&&!p.band&&!p.lead&&!p.game&&Math.hypot(p.x-L.x,p.z-L.z)<L.r+6*L.s),pals=IT.filter(b=>b.own!==undefined),runs=IT.filter(b=>b.pack);
  if(pals.length<Math.min(3,1+men.length/4|0)){const p=men.find(p=>!pals.some(b=>b.own===p)&&(first||e.sees(p.x,p.z,p.s)*p.s*.47<9));if(p){const c=p.a+2.2,b=pup('tazy',p.x+Math.sin(c)*.95*p.s,p.z+Math.cos(c)*.95*p.s,p.a,(p.q||.5)*.99,{own:p,side:c>0?1:-1,up:first?1:0,mode:'heel'});IT.push(b)}}
  if(!runs.length){for(let k=0;k<24;k++){const a=IW.rnd()*6.28,d=(.2+.8*IW.rnd())*L.r,x=L.x+Math.sin(a)*d,z=L.z+Math.cos(a)*d,s=IW.ell(x,z);if(!vacant(x,z,1.5*s)||!first&&e.sees(x,z,s)*s*.47>7)continue;const p=[],n=IW.rnd()<.3?3:2;for(let i=0;i<n;i++){const b=pup('tazy',x+Math.sin(i*2.1)*.8*s,z+Math.cos(i*2.1)*.8*s,IW.rnd()*6.28,IW.rnd(),{pack:p,mode:'pant',wait:.5+IW.rnd()*2,up:first?1:0});p.push(b);IT.push(b)}p.T=[];break}}
  // ушли из виду — отпускаем
  for(let i=IT.length-1;i>=0;i--){const b=IT[i],d=Math.hypot(b.wx-L.x,b.wz-L.z),gone=b.home?!want.has(b.home):b.herd?!b.herd.seen&&b.herd.far>2:b.own!==undefined?(!b.own||d>L.r*1.5+10*L.s):d>L.r*1.7+12*L.s;if(!gone)continue;const px=e.sees(b.wx,b.wz,b.s0)*b.s0*b.pet;if(px<5||b.herd)b.bye=1}
  for(let i=IT.length-1;i>=0;i--){const b=IT[i];if(b.bye&&(!b.pack||b.pack.every(q=>q.bye))){if(b.herd)b.herd.it=null;IT.splice(i,1)}else if(b.bye&&!b.pack)b.bye=0}
  for(const b of IT)if(b.pack)b.bye=0}
// лай: по два-пять раз подряд, потом слушает
function woof(b,dt){b.bt=(b.bt??0)-dt;if(b.bt<=0){if(b.bn>0){b.bn--;b.bk=1e-3;b.bt=.36+b.r()*.12}else{b.bn=2+(b.r()*4|0);b.bt=.45+b.r()*1.3}}}
function itLife(b,dt,e){const r=b.r,s=b.s0,B=BREED[b.kind];b.t+=dt;if(b.cool>0)b.cool-=dt;const ex=(e.eye[0]-b.wx)/s,ez=(e.eye[2]-b.wz)/s,ey=e.eye[1]/s,D=Math.hypot(ex,ez),near=e.flies&&ey<8;b.D=D;b.to_=null;b.wg1=0;let done=true;
  if((b.nt-=dt)<0){b.nt=.5;b.nb=beside(b.wx,b.wz,3*s)}
  if(b.P)done=trot_(b,dt,e);else{b.v*=Math.exp(-dt*6);if(b.v<.02)b.v=0;b.wx+=Math.sin(b.a)*b.v*s*dt;b.wz+=Math.cos(b.a)*b.v*s*dt}
  // подлетели вплотную — отскакивает
  if(near&&D<(e.guest?.62:1.25)&&ey<1.7&&b.mode!=='dodge'&&b.mode!=='eskort'&&!b.dg){b.dg=2;const a=Math.atan2(-ex,-ez)+(r()-.5)*1.2;for(const t of[0,.8,-.8,1.6,-1.6]){const x=b.wx+Math.sin(a+t)*2.6*s,z=b.wz+Math.cos(a+t)*2.6*s;if(vacant(x,z,.35*s)){b.P=[b.wx,b.wz,x,z];b.i=1;b.v1=B.run*.6;b.d1=0;b.chin1=0;b.mode='go';b.stuck=0;b.then=b.own?'heel':b.pack?'pant':b.kind==='tobet'?'alert':'stand';b.wait=2;b.al=0;break}}}
  if(b.dg>0)b.dg=Math.max(0,b.dg-dt);
  if(b.own!==undefined)return heel(b,dt,e);if(b.pack)return pack_(b,dt,e,done);
  if(b.mode==='eskort')return eskort(b,dt,e);
  // төбет: чужой рядом
  if(b.kind==='tobet'&&!b.home?.hearth&&b.mode!=='alert'&&b.cool<=0&&!e.calm&&(near&&D<13&&ey<7.5&&IT.filter(q=>q.mode==='alert').length<3||b.herd&&b.herd.flee>4.5&&near&&D<26)){b.mode='alert';b.al=0;b.T=6+r()*6;b.pose='';b.d1=0;b.chin1=0;b.P=null;b.bt=.7+r()*.5;b.bn=0;if(e.guest?.v>3.5)b.al=.9}
  // гость идёт или скачет мимо: налаялся — и бежит рядом
  if(b.mode==='alert'&&e.guest&&b.al>1.5&&b.d<.05&&b.cool<=0&&e.guest.v>.5&&D<16&&!b.nes&&!b.herd&&IT.filter(q=>q.mode==='eskort').length<(e.guest.ride?3:2)){if(r()<.8){b.mode='eskort';b.es=(e.guest.ride?8:10)+r()*8;b.P=null;b.q0=[b.wx,b.wz];b.bn=3;b.bt=.1}else b.nes=1}
  if(b.mode==='alert'){b.al+=dt;b.to_=[ex,ez,ey];b.tl1=1;if(b.d<.03){const t=veer_(Math.atan2(ex,ez)-b.a);if(!b.P&&Math.abs(t)>.12)b.a+=Math.max(-3*dt,Math.min(3*dt,t*(1-Math.exp(-dt*6))*1.5));if(Math.abs(t)<.9)woof(b,dt);
      // наступает, но от своего места далеко не уходит
      if(!b.P&&b.al>1.2&&(b.lk=(b.lk||0)-dt)<0){b.lk=1.4+r()*2;const hx=b.herd?b.wx:b.home.S[0][0],hz=b.herd?b.wz:b.home.S[0][1],k=D>3.4?1:-1,x=b.wx+Math.sin(b.a)*k*(.8+r())*s,z=b.wz+Math.cos(b.a)*k*(.8+r())*s;if(D>2.2&&Math.hypot(x-hx,z-hz)<4.5*s&&vacant(x,z,.35*s)&&k>0){b.P=[b.wx,b.wz,x,z];b.i=1;b.v1=B.trot*.8;b.then='alert';b.stuck=0}}}
    if(b.al>b.T||D>19||ey>9){b.nes=0;b.cool=22+r()*26;b.bn=0;b.tl1=.5;b.P=null;home_(b)}return}
  b.tl1=b.mode==='rest'?.1:.55;
  if(b.herd)return shep(b,dt,e,done);
  if(b.kind==='mysyq')return mysyq_(b,dt,e,done,near,D,ey,ex,ez);
  if(b.mode==='go'){if(done){b.mode=b.then||'rest';b.wait=b.mode==='sniff'?2.5+r()*3:2+r()*5;if(b.mode==='rest')settle_(b,r()<.35,14+r()*50);else if(b.mode==='turn')b.wait=.9}return}
  if(b.mode==='turn'){const p=b.lair;if(p)b.a+=veer_(p[2]-b.a)*(1-Math.exp(-dt*3));if((b.wait-=dt)<0)settle_(b,r()<.35,14+r()*50);return}
  if((b.wait-=dt)>0)return;
  if(b.mode==='rest'){if(b.home.hearth){if(r()<.4)b.chin1=1-b.chin1;b.wait=8+r()*20;return}const q=r();if(b.d1===1&&q<.30){if(b.pose==='curl')b.pose='';else b.chin1=1-b.chin1;b.wait=6+r()*20;return}if(b.d1===SIT&&q<.45){b.d1=1;b.wait=12+r()*40;return}b.d1=0;b.chin1=0;b.pose='';b.mode='rise';b.wait=.2;return}
  if(b.mode==='rise'){if(b.d>.02){b.wait=.1;return}if(r()<.45){b.bw=0;b.mode='stretch';b.wait=4.2;return}b.mode='stand';b.wait=1+r()*4;return}
  const q=r();if(q<.30){b.mode='stand';b.wait=2+r()*5;b.gaze=(r()-.5)*2;return}if(q<.52&&b.mode!=='sniff'){b.mode='sniff';b.wait=2.5+r()*3;return}
  // пройтись вокруг своей юрты и лечь на другом месте
  const S=b.home.S;if(q<.74){const a=r()*6.28,d=(1.5+r()*3)*s,x=S[0][0]+Math.sin(a)*d,z=S[0][1]+Math.cos(a)*d;if(vacant(x,z,.45*s)&&walkTo(b,x,z,B.walk*(.85+r()*.3),r()<.6?'sniff':'stand'))return;b.wait=.6+r();return}home_(b)}
function home_(b){if(b.herd){settle_(b,b.r()<.4,10+b.r()*30);b.mode='stand';b.wait=1+b.r()*3;return}const S=lairs(b.home),p=S[b.r()*S.length|0];b.lair=p;if(!walkTo(b,p[0],p[1],BREED[b.kind].walk,'turn')){b.mode='stand';b.wait=3}}
// идёт по дорожке; людей, собак и стены обходит
function trot_(b,dt,e){const P=b.P,s=b.s0,n=P.length/2;let i=b.i,x=P[i*2]-b.wx,z=P[i*2+1]-b.wz,d=Math.hypot(x,z)/s;const fast=b.v1>3;while(i<n-1&&d<(fast?1.3:.55)){i++;x=P[i*2]-b.wx;z=P[i*2+1]-b.wz;d=Math.hypot(x,z)/s}b.i=i;b.stuck+=dt;const last=i===n-1;
  if(last&&d<(fast?.8:b.kind==='mysyq'?.10:.22)||b.stuck>40){b.P=null;return true}
  if(b.d>.04){b.v*=Math.exp(-dt*8);return false} // сначала встанет
  let ax=x/s/(d||1),az=z/s/(d||1);const m=fast?1.5:.95;for(const p of e.folk||[]){if(p.inn!==-1)continue;const X=(b.wx-p.x)/s,Z=(b.wz-p.z)/s,q=X*X+Z*Z;if(q<m*m&&q>1e-5){const l=Math.sqrt(q),k=(m-l)/m/l*1.7;ax+=X*k;az+=Z*k}}for(const o of IT){if(o===b||b.pack&&o.pack===b.pack)continue;const X=(b.wx-o.wx)/s,Z=(b.wz-o.wz)/s,q=X*X+Z*Z,w=m*.8;if(q<w*w&&q>1e-5){const l=Math.sqrt(q),k=(w-l)/w/l*1.4;ax+=X*k;az+=Z*k}}
  const t=veer_(Math.atan2(ax,az)-b.a),rate=fast?4.6:3.2;b.a+=Math.max(-rate*dt,Math.min(rate*dt,t*(1-Math.exp(-dt*7))*1.5));const v=b.v1*Math.max(.18,Math.cos(t))*(last?Math.min(1,.20+d/(fast?3.2:.8)):1);b.v+=(v-b.v)*(1-Math.exp(-dt*(fast?2.6:4)));b.wx+=Math.sin(b.a)*b.v*s*dt;b.wz+=Math.cos(b.a)*b.v*s*dt;walls(b);return false}
function walls(b){const f=IW.f,g=(b.kind==='mysyq'?.10:.26)*b.s0;for(const j of b.nb){const X=b.wx-f[j],Z=b.wz-f[j+1],r=f[j+2]*1.03+g,q=X*X+Z*Z;if(q<r*r&&q>0){const k=r/Math.sqrt(q);b.wx=f[j]+X*k;b.wz=f[j+1]+Z*k}}}
// при косяке: лежит на краю, время от времени обходит табун
function shep(b,dt,e,done){const H=b.herd,r=b.r,R=H.R+1.6,s=H.s;b.s0=s;if(H.T||b.mode==='kosh')return along_(b,dt,H);const put=()=>{b.wx=H.x+Math.sin(b.phi)*R*s;b.wz=H.z+Math.cos(b.phi)*R*s};if(b.mode==='go'){if(done){b.mode='stand';b.wait=1;b.phi=Math.atan2(b.wx-H.x,b.wz-H.z)}return}
  if(b.mode==='ring'){if(b.d>.04)return;const dr=b.pw,t=veer_(b.phi+dr*1.5708-b.a);b.a+=t*(1-Math.exp(-dt*3.2));b.v+=(b.v1*Math.max(.2,Math.cos(t))-b.v)*(1-Math.exp(-dt*3));const x=H.x+Math.sin(b.phi)*R*s,z=H.z+Math.cos(b.phi)*R*s;b.phi+=dr*b.v*dt/R;b.arc-=b.v*dt/R;const k=Math.exp(-dt*1.2);b.wx=H.x+Math.sin(b.phi)*R*s+(b.wx-x)*k;b.wz=H.z+Math.cos(b.phi)*R*s+(b.wz-z)*k;if(b.arc<0){b.mode='stand';b.wait=1.5+r()*4;b.gaze=0}return}
  if(H.war&&(H.war.st==='rout'||H.war.st==='hit')&&b.mode==='rest'&&!b.chin&&r()<dt*.25){b.d1=0;b.pose='';b.mode='rise';b.wait=.2}
  if((b.wait-=dt)>0){if(b.mode==='stand')b.a+=veer_(b.phi+3.1416+(b.seed-.5)*1.4-b.a)*(1-Math.exp(-dt*1.2));return}
  if(b.mode==='rest'){if(b.d1===1&&r()<.35){if(b.pose==='curl')b.pose='';else b.chin1=1-b.chin1;b.wait=5+r()*15;return}b.d1=0;b.chin1=0;b.pose='';b.mode='rise';b.wait=.2;return}if(b.mode==='rise'&&b.d>.02){b.wait=.1;return}
  if(r()<.55){b.mode='ring';b.pw=r()<.5?-1:1;b.arc=.4+r()*1.5;b.v1=BREED.tobet[r()<.3?'trot':'walk'];return}settle_(b,r()<.4,12+r()*35)}
// табун снялся — төбет бежит позади сбоку
function along_(b,dt,H){const T=H.T,s=H.s,B=BREED.tobet;if(!T){b.mode='stand';b.P=null;b.wait=1+b.r()*2;b.phi=Math.atan2(b.wx-H.x,b.wz-H.z);return}if(b.mode!=='kosh'){b.mode='kosh';b.P=null;b.d1=0;b.chin1=0;b.pose='';b.wi=0;b.tw=.4+b.r()*1.5}b.tl1=.6;if(b.d>.04||(b.tw-=dt)>0){b.v*=Math.exp(-dt*6);return}const g=H.it?.indexOf(b)||0,p=along(T,T.u-T.back*(g?.55:1)-3+b.v*.7,b),o=(b.seed<.5?-1:1)*(g?-1:1)*Math.min(5.5,Math.max(1.2,p[4]-1.6))*p[5],x=p[0]-p[3]*o-b.wx,z=p[1]+p[2]*o-b.wz,d=Math.hypot(x,z)/s,t=veer_(Math.atan2(x,z)-b.a);if(d>60){b.wx+=x;b.wz+=z}b.a+=Math.max(-4*dt,Math.min(4*dt,t*(1-Math.exp(-dt*6))*1.4));const v=d<.7&&T.v<.6?0:Math.min(10.5,T.v*.92+Math.max(0,d-1)*.5)*Math.max(.2,Math.cos(t));b.v+=(v-b.v)*(1-Math.exp(-dt*3));b.wx+=Math.sin(b.a)*b.v*s*dt;b.wz+=Math.cos(b.a)*b.v*s*dt;walls(b)}
// тазы у хозяина: идёт рядом, стоит — садится, ушёл в юрту — ждёт у двери
function heel(b,dt,e){const p=b.own,r=b.r,B=BREED.tazy;b.tl1=.5;if(b.mode==='go'){if(!b.P){b.mode=b.then||'heel'}else return}
  if(!p||p.inn<-1||p.inn===-1&&Math.hypot(p.x-b.wx,p.z-b.wz)>45*b.s0){b.own=null;b.v*=Math.exp(-dt*4);if(b.d1<SIT)b.d1=SIT;return}
  if(p.inn>=0){if(b.gate!==p.inn){b.gate=p.inn;const[x,z]=yurt(p.inn,1.36,b.side*.52);if(vacant(x,z,.25*b.s0)&&walkTo(b,x,z,B.trot*.7,'gate')){b.wait=2;return}b.mode='gate';b.wait=2}if(b.mode!=='gate')b.mode='gate';if((b.wait-=dt)<0){b.d1=b.d1===0?SIT:b.d1===SIT&&r()<.5?1:b.d1;b.wait=5+r()*8}const f=IW.f,o=p.inn*7;b.to_=[(f[o]-b.wx)/b.s0,(f[o+1]-b.wz)/b.s0,.7];b.dor=1;if(b.v<.1&&b.d1===0){const t=veer_(Math.atan2(b.to_[0],b.to_[1])-b.a);b.a+=t*(1-Math.exp(-dt*2))}return}
  b.gate=undefined;const s=b.s0,c=Math.cos(p.a),n=Math.sin(p.a),X=p.x+(c*.82*b.side-n*.25)*p.s,Z=p.z+(-n*.82*b.side-c*.25)*p.s,dx=(X-b.wx)/s,dz=(Z-b.wz)/s,d=Math.hypot(dx,dz),px=(p.x-b.wx)/s,pz=(p.z-b.wz)/s;b.mode='heel';b.to_=[px,pz,1.5];
  if(p.v>.25||d>1.5){b.d1=0;b.still=0;if(b.d>.05){b.v*=Math.exp(-dt*6);return}const w=d>.25?Math.atan2(dx+n*Math.max(0,p.v)*.8,dz+c*Math.max(0,p.v)*.8):p.a,t=veer_(w-b.a);b.a+=Math.max(-4*dt,Math.min(4*dt,t*(1-Math.exp(-dt*6))*1.4));const v=Math.min(d>5?B.run*.7:B.trot*1.2,p.v*Math.max(0,Math.cos(p.a-b.a))+d*1.1)*Math.max(.15,Math.cos(t));b.v+=(v-b.v)*(1-Math.exp(-dt*4));if(d>4)b.to_=null}
  else{b.v*=Math.exp(-dt*5);b.still=(b.still||0)+dt;const t=veer_(Math.atan2(px,pz)-b.a);if(b.d<.05&&b.still<3)b.a+=t*(1-Math.exp(-dt*1.6));if(b.still>2.2&&b.d1===0)b.d1=SIT;if(b.still>14&&b.d1===SIT)b.d1=1;b.wg1=b.still<7?1:.35}
  b.wx+=Math.sin(b.a)*b.v*s*dt;b.wz+=Math.cos(b.a)*b.v*s*dt;{const q=Math.hypot(b.wx-p.x,b.wz-p.z),m=.50*p.s;if(q<m&&q>1e-5){b.wx=p.x+(b.wx-p.x)*m/q;b.wz=p.z+(b.wz-p.z)*m/q}}walls(b)}
// бежит рядом с гостем, пешим или конным: держится сбоку, лает на ходу, виляет хвостом; отстал от своего места — постоит, полает вслед и домой (просьба Арсена 02.01.2027)
function eskort(b,dt,e){const g=e.guest,s=b.s0,B=BREED[b.kind],r=b.r;b.es-=dt;b.tl1=.9;b.d1=0;b.chin1=0;b.pose='';const far=Math.hypot(b.wx-b.q0[0],b.wz-b.q0[1])/s;
  if(!g||b.es<0||far>(g.ride?75:45)||b.D>30){b.mode='alert';b.al=0;b.T=2.2+r()*1.5;b.cool=1;b.nes=1;b.bn=2;b.bt=.2;return}
  if(b.d>.05){b.v*=Math.exp(-dt*6);return}
  if((b.nq=(b.nq||0)-dt)<0){b.nq=.12;b.nb=beside(b.wx,b.wz,3*s)}
  const c=Math.cos(g.a),n=Math.sin(g.a),px=(b.wx-g.x)/s,pz=(b.wz-g.z)/s;if(!b.eb||(b.ebt-=dt)<0){b.eb=px*c-pz*n>0?1:-1;b.ebt=3+r()*4} // с какой стороны уже бежит, с той и останется
  const go=g.v>.35,off=(g.ride?1.85:1.20)+.30*Math.sin(b.t*.6+b.seed*9),al=go?(g.ride?.5:.7)+.9*Math.sin(b.t*.41+b.seed*20):.9,X=g.x+(c*b.eb*off+n*al)*s,Z=g.z+(c*al-n*b.eb*off)*s,dx=(X-b.wx)/s,dz=(Z-b.wz)/s,d=Math.hypot(dx,dz);b.to_=[-px,-pz,g.ride?2.3:1.6];b.wg1=1;
  if(!go&&d<.9){b.v*=Math.exp(-dt*5);const t=veer_(Math.atan2(-px,-pz)-b.a);b.a+=t*(1-Math.exp(-dt*2.4))}
  else{const k=g.v*.7,w=d>.3?Math.atan2(dx+n*k,dz+c*k):g.a,t=veer_(w-b.a);b.a+=Math.max(-5*dt,Math.min(5*dt,t*(1-Math.exp(-dt*7))*1.5));const v=Math.min(B.run*1.5,g.v*Math.max(0,Math.cos(g.a-b.a))+d*1.25)*Math.max(.15,Math.cos(t));b.v+=(v-b.v)*(1-Math.exp(-dt*(v>b.v?2.6:4.5)))}
  b.wx+=Math.sin(b.a)*b.v*s*dt;b.wz+=Math.cos(b.a)*b.v*s*dt;
  {const x=b.wx-g.x,z=b.wz-g.z,q=Math.hypot(x,z),m=(g.ride?1.05:.62)*s;if(q<m&&q>1e-5){b.wx=g.x+x*m/q;b.wz=g.z+z*m/q}}
  for(const p of e.folk||[]){if(p.inn!==-1)continue;const x=b.wx-p.x,z=b.wz-p.z,q=x*x+z*z,m=.45*s;if(q<m*m&&q>1e-9){const l=Math.sqrt(q);b.wx=p.x+x*m/l;b.wz=p.z+z*m/l}}walls(b);
  // лает сериями: за конным почти всё время, за пешим — сначала, потом изредка
  if(b.bn>0||g.ride||(b.lb=(b.lb??2)-dt)<0){if(b.lb<0)b.lb=3+r()*5;woof(b,dt)}}
// пара тазы: бросок через аул, возня на просторном месте, передышка
function pack_(b,dt,e,done){const G=b.pack,r=b.r,B=BREED.tazy,s=b.s0,A=G[0];b.tl1=.6;
  if(b===A){ // первый ведёт, след остаётся остальным
    if(b.v>.3){const T=G.T,l=T.at(-1);if(!l||Math.hypot(b.wx-l[0],b.wz-l[1])>.25*s){T.push([b.wx,b.wz]);if(T.length>70)T.shift()}}
    if(b.mode==='go'){if(done){b.mode='play';b.T=5+r()*5;G.c=[b.wx,b.wz];G.pw=r()<.5?-1:1;b.lp=Math.atan2(b.wx-G.c[0],b.wz-G.c[1]);b.P=null}return}
    if(b.mode==='play'){if((b.T-=dt)<0||e.calm){b.mode='pant';b.P=null;b.wait=6+r()*12;b.pant=1;b.q_=r();for(const o of G)if(o!==b){o.mode='pant';o.P=null;o.pant=1;o.q_=r()}return}
      if(done||!b.P){b.lp+=G.pw*(.9+r()*.9);if(r()<.22)G.pw*=-1;const R=(1.6+r()*1.5)*s,x=G.c[0]+Math.sin(b.lp)*R,z=G.c[1]+Math.cos(b.lp)*R;if(vacant(x,z,.4*s)){b.P=[b.wx,b.wz,x,z];b.i=1;b.v1=B.run*(.5+r()*.2);b.stuck=0}}return}
    rest_(b,dt);if((b.wait-=dt)<0&&!e.calm){ // новый бросок
      for(let k=0;k<6;k++){const L=e.look||{x:b.wx,z:b.wz,r:20*s,s},a=r()*6.28,d=(9+r()*24)*s;let x=b.wx+Math.sin(a)*d,z=b.wz+Math.cos(a)*d;if(Math.hypot(x-L.x,z-L.z)>L.r*.95){x=L.x+(x-L.x)*.4;z=L.z+(z-L.z)*.4}if(Math.hypot(x-b.wx,z-b.wz)<6*s||!vacant(x,z,1.9*IW.ell(x,z)))continue;if(walkTo(b,x,z,B.run*(.8+r()*.25),'play')){b.pant=0;G.T.length=0;for(const o of G)if(o!==b){o.mode='after';o.d1=0;o.chin1=0;o.lag=1.3+r()*1.1+(G.indexOf(o)-1)*1.4;o.off=(r()-.5)*1.3;o.v2=.97+r()*.09}return}}b.wait=1+r()*2}return}
  if(b.mode==='pant'){rest_(b,dt);return}if(b.mode==='go'){if(done)b.mode='after';return}
  // догоняет по следу первого
  if(b.d>.05){b.d1=0;b.v=0;return}const T=G.T;let X,Z;if(A.mode==='play'){X=A.wx-Math.sin(A.a)*1.15*s+Math.cos(A.a)*(b.off||0)*.6*s;Z=A.wz-Math.cos(A.a)*1.15*s-Math.sin(A.a)*(b.off||0)*.6*s}else{let l=0,k=T.length-1,px=A.wx,pz=A.wz;while(k>0&&l<b.lag){l+=Math.hypot(T[k][0]-px,T[k][1]-pz)/s;px=T[k][0];pz=T[k][1];k--}X=px+Math.cos(A.a)*b.off*s;Z=pz-Math.sin(A.a)*b.off*s}
  const dx=(X-b.wx)/s,dz=(Z-b.wz)/s,d=Math.hypot(dx,dz),t=veer_(Math.atan2(dx,dz)-b.a);b.a+=Math.max(-5.2*dt,Math.min(5.2*dt,t*(1-Math.exp(-dt*8))*1.5));const v=Math.min(B.run*1.12*(b.v2||1),A.v*.9+d*1.3)*Math.max(.2,Math.cos(t));b.v+=(v-b.v)*(1-Math.exp(-dt*3.4));b.wx+=Math.sin(b.a)*b.v*s*dt;b.wz+=Math.cos(b.a)*b.v*s*dt;for(const o of G)if(o!==b){const x=b.wx-o.wx,z=b.wz-o.wz,q=Math.hypot(x,z),m=.62*s;if(q<m&&q>1e-6){b.wx+=x/q*(m-q)*.5;b.wz+=z/q*(m-q)*.5}}walls(b)}
function rest_(b,dt){b.v*=Math.exp(-dt*5);if(b.v<.03)b.v=0;b.wx+=Math.sin(b.a)*b.v*b.s0*dt;b.wz+=Math.cos(b.a)*b.v*b.s0*dt;b.rt=(b.rt||0)+dt;if(b.mode!=='pant')return;if(b.v>.1)b.rt=0;if(b.rt>2.5&&b.d1===0&&b.q_>.35)b.d1=b.q_>.72?1:SIT}
// кошка: сидит у порога, умывается, дремлет клубком, переходит вдоль стены; подлетели — уходит за юрту
function mysyq_(b,dt,e,done,near,D,ey,ex,ez){const r=b.r,s=b.s0;b.tl1=b.mode==='go'?1:0;if(b.mode==='go'){if(done){b.mode='sat';b.pose=b.home.hearth||r()<.4?'sit':r()<.5?'loaf':'groom';b.wait=6+r()*16}return}
  if(near&&D<2.6&&ey<2.4&&!b.home.hearth&&b.cool<=0){b.cool=8;const j=b.home.j,f=IW.f,o=j*7,R=f[o+2]*1.17,a0=Math.atan2(b.wx-f[o],b.wz-f[o+1]),w=veer_(a0-Math.atan2(e.eye[0]-f[o],e.eye[2]-f[o+1]))>0?1:-1,P=[b.wx,b.wz];for(let k=1;k<9;k++){const a=a0+w*k*.24,x=f[o]+Math.sin(a)*R,z=f[o+1]+Math.cos(a)*R;if(!vacant(x,z,.12*s,j))break;P.push(x,z)}if(P.length>5){b.P=P;b.i=1;b.v1=BREED.mysyq.run;b.d1=0;b.pose='';b.mode='go';b.stuck=0;return}}
  b.mode='sat';b.pose??=['sit','loaf','curl','groom'][r()*4|0];b.d1=b.pose==='sit'||b.pose==='groom'?SIT:1;if((b.wait-=dt)>0)return;
  const q=r();if(q<.62||b.home.hearth||e.cold){b.pose=b.pose==='curl'?'loaf':b.pose==='loaf'?(q<.3?'curl':'sit'):b.pose==='groom'?'sit':q<.35?'groom':'loaf';b.wait=8+r()*22;return}
  // перейти на другое место вдоль стены
  const S=b.home.S,p=S[r()*S.length|0],f=IW.f,o=b.home.j*7,R=f[o+2]*1.17,a0=Math.atan2(b.wx-f[o],b.wz-f[o+1]),a1=Math.atan2(p[0]-f[o],p[1]-f[o+1]),da=veer_(a1-a0),P=[b.wx,b.wz],n=Math.max(1,Math.abs(da)/.25|0);for(let k=1;k<n;k++){const a=a0+da*k/n;P.push(f[o]+Math.sin(a)*R,f[o+1]+Math.cos(a)*R)}P.push(p[0],p[1]);if(Math.abs(da)<.1){b.wait=5;return}b.P=P;b.i=1;b.v1=BREED.mysyq.walk*(.9+r()*.3);b.d1=0;b.pose='';b.mode='go';b.stuck=0}
// плавные величины позы
function itMove(b,dt,e){const K=x=>1-Math.exp(-dt*x),B=BREED[b.kind],C=KIND[b.kind].rig,v=b.v/b.size,run=so((v-B.g[1])/(B.g[1]*.22)),trot=so((v-B.g[0])/(B.g[0]*.28))*(1-run);b.w[0]+=(trot-b.w[0])*K(7);b.w[1]+=(run-b.w[1])*K(7);b.m+=(so(v/(B.walk*.45))-b.m)*K(10);
  const sp=C.speed,cyc=(1-b.w[0]-b.w[1])*sp.walk*(.82+.30*Math.min(1.6,v/B.walk))+b.w[0]*sp.trot*(.8+.35*v/B.trot)+b.w[1]*sp.run*(.7+.35*v/B.run);b.ph=(b.ph+b.v*dt/(cyc*b.size))%1;
  // ложится и встаёт
  if((b.v<.25||b.d1<b.d)&&!(b.d1<b.d&&((b.cu||0)>.10||(b.lf||0)>.3))){const q=b.d1-b.d,k=q>0?dt/3.4:-dt/(b.mode==='alert'?1.1:b.kind==='mysyq'?1.3:2.1);b.d=Math.abs(q)<=Math.abs(k)?b.d1:b.d+k}b.lie=b.d;
  b.shut=b.chin>.6||(b.cu||0)>.6||b.d>.9&&b.pose==='loaf'&&Math.sin(b.t*.21+b.seed*9)>.2||(b.t*.21+b.seed*7)%1<.028&&!b.bk;b.F.L=1-.55*(b.cu||0)-.25*so((b.d-.5)/.4)*(1-(b.cu||0));
  if(b.bw>=0){b.bw+=dt/4.15;if(b.bw>=1)b.bw=-1}b.sn=(b.sn||0)+((b.mode==='sniff'?1:0)-(b.sn||0))*K(2.6);b.chin+=((b.d>.97?b.chin1:0)-b.chin)*K(1.3);b.tl+=((b.tl1??.4)-b.tl)*K(3);b.wg+=(b.wg1-b.wg)*K(3);
  if(b.bk>0){b.bk+=dt/.30;if(b.bk>=1)b.bk=0}const fast=b.w[1]>.5;b.puffed=Math.max(0,Math.min(1,(b.puffed||0)+(fast?dt/3:-dt/16)));const hot=b.kind==='tobet'&&!e.cold&&b.mode==='rest'&&!b.shut&&b.chin<.3&&!((b.cu||0)>.1)&&Math.sin(b.t*.13+b.seed*40)>-.1;b.pant=b.kind!=='mysyq'&&b.puffed>.25?Math.min(1,b.puffed*2):hot?.9:0;b.tng=(b.tng||0)+((b.pant>.2&&!(b.bk>0)?1:0)-(b.tng||0))*K(2.5);b.jaw+=((b.bk>0?Math.sin(b.bk*3.1416)*.62:b.pant?.27+.04*Math.sin(b.t*17):fast?.14:0)-b.jaw)*K(b.bk>0?40:8);
  b.gr=(b.gr||0)+((b.pose==='groom'&&b.d>SIT-.02&&b.d<SIT+.02?1:0)-(b.gr||0))*K(2);b.cu=(b.cu||0)+((b.pose==='curl'&&b.d>.97?1:0)-(b.cu||0))*K(b.pose==='curl'?1.2:b.mode==='alert'?6:3);b.lf=(b.lf||0)+((b.pose==='loaf'&&b.d>.97?1:0)-(b.lf||0))*K(b.pose==='loaf'?1.5:4);
  // пыль и снег из-под лап
  if(b.v>4.5&&b.px>16){b.du=(b.du||0)+dt*b.v*.55;while(b.du>1){b.du-=1;const S_=Math.sin(b.a),c=Math.cos(b.a);shang(b.wx-S_*.35*b.s0,b.wz-c*.35*b.s0,b.s0,-S_*b.v*.1,-c*b.v*.1,1,e,.42)}}
  // куда смотрит: на того, за кем следит, на пролетающего, просто по сторонам
  let yaw=0,nod=0,see=0;const T=b.to_,look=(x,z,y,w)=>{const t=veer_(Math.atan2(x,z)-b.a),l=Math.max(.4,Math.hypot(x,z));if(Math.abs(t)<2.3){yaw=Math.max(-1.25,Math.min(1.25,t));nod=Math.max(-.45,Math.min(.75,Math.atan2(y-.75*(b.kind==='mysyq'?.4:1),l)));see=w}};
  if(T&&!fast)look(T[0],T[1],T[2],1);else if(e.eye&&b.D<(b.kind==='mysyq'?6:9)&&!fast&&b.chin<.5&&!b.cu&&b.sn<.3&&b.gr<.3)look((e.eye[0]-b.wx)/b.s0,(e.eye[2]-b.wz)/b.s0,e.eye[1]/b.s0,.9);else if(!fast&&b.v<.3)yaw=.75*Math.sin(b.t*.23+b.seed*40)*so(1.6*Math.sin(b.t*.31+b.seed*90)+.6);
  b.gz_=(yaw-b.yaw)*.35;b.yaw+=(yaw-b.yaw)*K(3);b.nod+=(nod-b.nod)*K(3);b.see+=(see-b.see)*K(2.5)}
function itPose(b,e){const K=KIND[b.kind],g=K.rig,c=g.clips,P=K.P,I=g.id,m=b.m,t=b.t,L_=so(b.d*9),cat=b.kind==='mysyq',taz=b.kind==='tazy',w3=b.w[1]*m,w2=b.w[0]*m,w1=(1-b.w[0]-b.w[1])*m,bw=b.bw>=0?Math.min(1,b.bw*7)*Math.min(1,(1-b.bw)*6):0,st=(1-m)*(1-L_);clear_(P);
  mix_(P,c.stand,0,st*(1-bw));if(bw>0)mix_(P,c.bow,Math.min(.999,b.bw)*(c.bow.n-1.001)/c.bow.n,st*bw);for(const[k,w]of[['walk',w1],['trot',w2],['run',w3]])if(w>.001)mix_(P,c[k],b.ph,w*(1-L_));if(L_>0){const cu=b.cu||0,lf=(b.lf||0)*(1-cu),gr=b.gr||0,q=1-Math.min(1,cu+lf+gr);if(q>0)mix_(P,c.lie,b.d*(c.lie.n-1.001)/c.lie.n,L_*q);for(const[k,w]of[['curl',cu],['loaf',lf],['groom',gr]])if(w>.001&&c[k])mix_(P,c[k],0,L_*w)}unit_(P);
  const ch=K.chain,T=K.tail,E=K.ears,sit=so(1-Math.abs(b.d-SIT)/.22),dn=so((b.d-.62)/.3),up=1-b.sn,br=Math.sin(t*(b.pant?15:2.1)+b.seed*9)*(b.pant?.010:.012);bend(P,I.spine2,0,br);
  // голова: взгляд, лай, нюхает землю, спит на лапах
  if(b.sn>.01){const q=b.sn*(1-L_),j=.05*Math.sin(t*9)*so(Math.sin(t*1.3)*3),B=cat?[.62,.42,.16,-.30]:taz?[1.3,.6,.1,-1.3]:[1.3,.6,.3,-1.3];if(cat)bend(P,I.spine2,0,.10*q);else{const p=.24*q,f=.72*Math.sqrt(q);bend(P,I.wolfhound,0,p);for(const s of['_L','_R']){bend(P,I['BackLeg1'+s],0,-p);bend(P,I['FrontLeg1'+s],0,f-p);bend(P,I['FrontLeg2'+s],0,-2*f);bend(P,I['FrontLeg3'+s],0,f)}}for(let i=0;i<4;i++)bend(P,ch[i],0,(B[i]+(i===3?j:0))*q);bend(P,ch[0],1,.22*Math.sin(t*.9)*q)}
  if(b.chin>.01){const q=b.chin*(1-(b.cu||0));const B=cat?[.46,.40,.22,-.80]:taz?[.9,.8,.1,-1.5]:[.9,.6,.1,-1.5];for(let i=0;i<4;i++)bend(P,ch[i],0,B[i]*q)}if(!cat&&b.cu>.01){const q=b.cu,C=taz?[.12,.10,.25,.40,-.75]:[0,.10,.20,.40,-.5];P.r[1]+=(taz?.030:.015)*q;for(let i=0;i<3;i++){bend(P,ch[i],1,C[0]*q);bend(P,ch[i],0,C[1]*q)}bend(P,ch[3],1,C[2]*q);bend(P,ch[3],0,C[3]*q);bend(P,ch[3],2,C[4]*q);for(let i=1;i<5;i++)bend(P,T[i],2,(taz?.10:.16)*q)}
  const cz=1-(b.cu||0),y=b.yaw*(1-b.sn)*(1-.8*b.chin)*cz,pt=-b.nod*b.see*(1-b.sn)*(1-b.chin)*cz,sh=[.20,.22,.22,.36];for(let i=0;i<4;i++){if(y)bend(P,ch[i],1,y*sh[i]);if(pt)bend(P,ch[i],0,pt*sh[i])}
  if(!cat){const q=b.bk>0?Math.sin(b.bk*3.1416):0;if(q){bend(P,ch[0],0,-.16*q);bend(P,ch[3],0,-.10*q);bend(P,I.wolfhound,0,-.045*q)}}
  if(b.jaw>.005)bend(P,I.Jaw2,0,b.jaw);
  // хвост
  const wag=b.wg*.55*Math.sin(t*13),lz=Math.sin(t*.9+b.seed*20)*.10;
  const dw=Math.max(sit,so((b.d-SIT)/.12)),cz_=1-(b.cu||0);
  if(cat)itCat(b,P,I,ch,T,t,sit,dn,w3,dw*cz_);
  else{const q=1-dw,k=dw*cz_*b.sd;if(taz){const r=w3;bend(P,T[0],0,(.30-.42*r+.25*b.wg)*q);bend(P,T[1],0,(.10-.05*r)*q);bend(P,T[2],0,.48*(1-.5*r)*q);bend(P,T[3],0,.85*(1-.45*r)*q);bend(P,T[4],0,1.0*(1-.35*r)*q)}
    else{const u=b.tl,r=w3*.4;bend(P,T[0],0,(.30+1.05*u)*(1-r)*q);bend(P,T[1],0,(.10+.75*u*(1-r))*q);bend(P,T[2],0,(.12+.72*u*(1-r))*q);bend(P,T[3],0,(.18+.66*u*(1-r))*q);bend(P,T[4],0,(.22+.50*u)*q)}
    const side=taz?[.22,.30,.38,.42,.40]:[.18,.26,.32,.34,.25];for(let i=0;i<5;i++)bend(P,T[i],2,(wag*cz_+lz*q)*(i<1?.8:.4)+k*side[i])}
  // уши
  for(let i=0;i<2;i++){const f=so(Math.sin(t*(.8+i*.3)+i*3+b.seed*30)*6-5),s=i?-1:1;if(taz){const fl=w3*(.55+.45*Math.sin(b.ph*6.283+i*.5))+w2*.18*Math.sin(b.ph*12.57+i);bend(P,E[i],2,s*(.75*fl+.12*b.see));bend(P,E[i],0,.65*w3+.10*f)}else if(cat){bend(P,E[i],1,s*(.55*f-.15*b.see));if(w3>.1)bend(P,E[i],0,-.5*w3)}else{bend(P,E[i],0,-.35*w3+.25*f);bend(P,E[i],2,s*.2*f)}}
  if(!cat&&!taz&&(b.cr??=b.seed*17.3%1<.72)){b.ES??=(()=>{const S=new Float32Array(g.N*3).fill(1);for(const i of E){S[i*3]=.50;S[i*3+1]=.30;S[i*3+2]=.48}return S})();for(let i=0;i<2;i++)bend(P,E[i],2,(i?-1:1)*(1.55+.25*b.see))}
  if(b.feetFix)b.feetFix(P);bones(g,P,b.ES||null,1,b.M,0);
  // пока перекладывается с боку на бок, лапы не уходят в землю
  if(L_>0){const M=b.M,v=g.pivot;let lo=0;for(const n of['FrontToe_L','FrontToe_R','BackToe_L','BackToe_R','FrontLeg3_L','FrontLeg3_R','FrontLeg2_L','FrontLeg2_R']){const i=I[n],o=i*12+4,k=i*3,toe=n.includes('Toe'),y=toe?0:v[k+1]-(cat?.006:taz?.012:.024),z=v[k+2]+(toe?cat?.012:taz?.032:.050:0);lo=Math.min(lo,M[o]*v[k]+M[o+1]*y+M[o+2]*z+M[o+3])}const d=-lo-(cat?.004:.012);if(d>0)for(let i=0;i<g.N;i++)M[i*12+7]+=d}
  face2_(b,e||{})}
// кошачье: хвост трубой на ходу, обёрнут вокруг лап сидя; клубок, «буханка», умывание
function itCat(b,P,I,ch,T,t,sit,dn,w3,dw){const s=b.sd,q=1-Math.max(sit,so((b.d-SIT)/.12)),u=b.tl,wv=Math.sin(t*1.7+b.seed*20)*.12;
  if(q>.01){bend(P,T[0],0,(1.05+.80*u-.30*w3)*q);bend(P,T[1],0,(.25+.42*u-.2*w3)*q);bend(P,T[2],0,(.10+.24*u)*q);bend(P,T[3],0,(.04+.02*u)*q);bend(P,T[4],0,(-.05-.30*u)*q)}
  const S=[.95,.66,.66,.58,.48],L=[.95,.62,.42,.34,.40];for(let i=0;i<5;i++)bend(P,T[i],2,wv*q*.6+dw*s*(S[i]*(1-dn)+L[i]*dn)+.13*Math.sin(t*1.2+i*.6)*dw*(i>2?1:0));
  const gr=b.gr||0;if(gr>.01){const L_=Math.sin(t*8),k=gr*so(Math.sin(t*.55)*4+2.2);bend(P,I.FrontLeg2_L,0,.10*L_*k);bend(P,ch[3],0,.09*Math.sin(t*8+.8)*k);bend(P,I.Jaw2,0,.10*k*(1+L_))}}
function itStep(dt,e){if(!IW||!KIND.tobet||!HOMES.length&&!IW.H.length)return;IW.still=(IW.still||0)+1;if((itClock-=dt)<=0||!IT.length||!dt&&IW.still%40===0){itClock=.45;IW.rnd??=rnd_(77);roster(e)}
  for(const b of IT){b.sd??=b.seed<.5?-1:1;b.s0=b.herd?b.herd.s:IW.ell(b.wx,b.wz);if(b.up<1)b.up=dt?Math.min(1,b.up+dt*2.4):1;if(b.herd&&!b.herd.seen)continue;if(dt>0){itLife(b,dt,e);itMove(b,dt,e)}else if(!b.set){b.set=1;b.D=99;b.d=b.d1;itMove(b,.016,e)}}}
