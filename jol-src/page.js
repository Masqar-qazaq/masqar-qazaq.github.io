/* ---------- пешком и верхом (просьба Арсена 02.01.2027) ---------- */
// fly.way: 0 — летим, 1 — идём, 2 — едем. Мерка — по месту, как у людей аула (ell): у ствола юрты большие и метр большой, к краю всё мельче, и гость вместе с ними
// gst — где гость сейчас для людей и зверей: x, z, h — глаза, s — единиц в метре, a — куда идёт, v — метров в секунду
// atym — конь гостя: x, z, a — куда смотрит, v — метров в секунду, w — поворот рад/с; стоит там, где с него сошли
const EYE=1.62,STEP=1.9;let gst=null,atym=null;
const pressing=(...k)=>k.some(c=>pressed.has(c))?1:0,curve=x=>Math.sign(x)*Math.pow(Math.abs(x),1.5),far2=(x,z,X,Z)=>Math.hypot(x-X,z-Z);
// глаза гостя → камера страницы
function look_(q,p){const f=basis(q.a,q.e)[2],D=3,dc=Math.hypot(p[0],p[1]-11.5,p[2]);q.far=Math.max(4,dc-5);q.land=true;Object.assign(cam,{a:q.a,e:q.e,d:D,x:p[0]+f[0]*D,y:p[1]+f[1]*D,z:p[2]+f[2]*D});Object.assign(aim,cam)}
// что рядом мешает пройти: расстояние до ближайшей стены, костра, ствола или шеста в метрах места
function room_(x,z,s,L){let c=(Math.hypot(x,z)-1.75)/s;for(const o of L)c=Math.min(c,(far2(x,z,o[0],o[1])-o[2])/s);return c}
const posts_=(x,z,R)=>{const f=aul.f,L=[];for(let j=0;j<f.length;j+=7){const r=f[j+2]*1.05;if(Math.abs(f[j]-x)<R+r&&Math.abs(f[j+1]-z)<R+r)L.push([f[j],f[j+1],r])}for(const[X,Z]of FIRES)L.push([X,Z,HEARTH]);if(!T?.own)for(const[X,Z]of MASTS)L.push([X,Z,.1]);return L};
// свой конь, что стоит без седока: на него не приземляемся
const beast_=()=>atym&&!atym.on&&atym.of===aul?[[atym.x,atym.z,1.5*atym.s]]:[];
// где встать: просторно, поближе к точке (x, z); need — сколько метров свободно вокруг. Возвращает [x, z]
function footing(x,z,need,R){const L=posts_(x,z,R+1).concat(beast_());let b=null,v=-1e9;for(let k=0;k<220;k++){const t=k/220,a=k*2.39996,d=R*Math.sqrt(t),X=x+Math.sin(a)*d,Z=z+Math.cos(a)*d,l=Math.hypot(X,Z);if(l>43)continue;const s=ell(X,Z),c=room_(X,Z,s,L);if(c<.45)continue;const w=Math.min(c,need)*2-d/s*.35;if(w>v){v=w;b=[X,Z]}}return b||[x,z]}
// где гость окажется, когда нажал кнопку на главном экране: у юрты открытого человека, а если никто не открыт — в ауле, лицом к дереву и ближнему костру
function arrival(k){const need=k>1?4:2;
  if(sel>=0&&aul.of?.[sel]>=0){// перед его дверью, там, откуда она видна: соседние юрты могут стоять на самом пути
    const o=aul.of[sel]*7,f=aul.f,r=f[o+2],s=ell(f[o],f[o+1]),X=f[o]+Math.sin(f[o+3])*r,Z=f[o+1]+Math.cos(f[o+3])*r,L=posts_(X,Z,9*s).filter(q=>q[0]!==f[o]||q[1]!==f[o+1]).concat(beast_());let b=null,v=-1e9;
    for(let i=-6;i<7;i++)for(let j=0;j<12;j++){const a=f[o+3]+i*.16,d=(1.9+j*.4)*s,x=X+Math.sin(a)*d,z=Z+Math.cos(a)*d;if(Math.hypot(x-f[o],z-f[o+1])<r*1.05+.5*s)continue;const c=room_(x,z,s,L);if(c<.4||T&&turf(x,z)>.05)continue;const hid=L.some(q=>{const u=X-x,w=Z-z,m=u*u+w*w,n=Math.max(0,Math.min(1,((q[0]-x)*u+(q[1]-z)*w)/m));return far2(x+u*n,z+w*n,q[0],q[1])<q[2]+.15*s}),w=Math.min(c,need)*1.1-Math.abs(d/s-4.6)*.7-Math.abs(i)*.16-(hid?9:0);if(w>v){v=w;b={x,z,a:Math.atan2(x-X,z-Z)}}}
    if(b)return b}
  const az=Math.atan2(eye[0],eye[2])+.22,L=posts_(0,0,17).concat(k>1?roots_():[],beast_());let b=null,v=-1e9;
  for(let i=0;i<26;i++)for(let j=0;j<11;j++){const a=az+(i-12.5)*.075,l=4.9+j*.55,x=Math.sin(a)*l,z=Math.cos(a)*l,s=ell(x,z),c=room_(x,z,s,L);if(c<1.1)continue;
    // видно ли отсюда костёр: не стоит ли на пути юрта
    let w=Math.min(c,need+1)*.9-Math.abs(a-az)*1.6-Math.abs(l-6.6)*.35;for(const[X,Z]of FIRES){const D=far2(x,z,X,Z)/s;if(D>24)continue;const t=Math.abs(veer(Math.atan2(x-X,z-Z)-a));if(t<.75&&!L.some(o=>{const u=X-x,q=Z-z,m=u*u+q*q,n=Math.max(0,Math.min(1,((o[0]-x)*u+(o[1]-z)*q)/m));return o[2]!==HEARTH&&far2(x+u*n,z+q*n,o[0],o[1])<o[2]}))w+=1.5-t-Math.abs(D-13)*.05}
    if(w>v){v=w;b={x,z,a}}}
  if(b)return b;const l=7,[x,z]=footing(Math.sin(az)*l,Math.cos(az)*l,need,4);return{x,z,a:Math.atan2(x,z)}}
// выбрать, как двигаться: 0 — лететь, 1 — пешком, 2 — верхом
function roam(k){if(k>1&&!many)k=1;if(fly)fly.ask=0;if(!fly){takeoff();if(!fly)return;if(k){fly.to=k;fly.drop=null}}
  else if(fly.leap||nest?.go){fly.nxt=k;return ways()}
  else if(nest?.on||k===(fly.to||fly.way))return;
  else if(!k){halfway_();fly.way=0;fly.to=0;fly.drop=null;fly.v=[0,1.1+11*ell(fly.p[0],fly.p[2]),0];gst=null;unsit_();rider(.016)}
  else if(fly.way===2&&k===1)return getOff();
  else if(fly.way===1&&k===2){const s=fly.s,d=atym?far2(atym.x,atym.z,fly.p[0],fly.p[2])/s:99;if(d<3.2)return getOn();
    // конь ещё едет по сети: ждём его на своих ногах, подадут, как только придёт
    if(!kitted()){fly.ask=.001;const t=$('flyHelp');t.textContent=L.saddle;t.classList.remove('gone');flown=0;fly.t=0;return}
    return blink(()=>{if(fly.way!==1||fly.leap||fly.to)return;const p=fly.p,[x,z]=footing(p[0]-Math.sin(fly.a)*2*s,p[2]-Math.cos(fly.a)*2*s,2.6,4.5*s);bring(x,z,fly.a+Math.PI);fly.way=2;fly.to=0;settle2(fly,1)})}
  else{halfway_();fly.to=k;fly.drop=null;unsit_()}
  ways();tip()}
// передумали посреди посадки издалека: пока только подлетали — летим дальше тем же путём, а если уже снижались — с этого места сами
function halfway_(){const D=fly.drop;fly.mid=!!D?.far&&D.t>1.3;if(fly.mid)fly.u=1}
// нажали на другой способ, пока садимся в седло, слезаем или проходим в дверь: сначала доделаем, потом пересядем
function later_(){const q=fly,k=q.nxt;if(k==null||q.leap||nest?.go)return;q.nxt=null;if(nest?.on||k===(q.to||q.way))ways();else roam(k)}
// короткое затемнение: конь подаётся, пока темно
function blink(f){const c=$('dark'),g=()=>{if(fly){f();ways();latch();tip()}};if(calm)return g();c.classList.add('on');setTimeout(()=>{g();setTimeout(()=>c.classList.remove('on'),90)},230)}
const tip=()=>{const k=fly.to||fly.way,keys=matchMedia('(hover:hover) and (pointer:fine)').matches,s=$('flyHelp');s.textContent=k?L[(k>1?'ride':'walk')+(keys?'Keys':'Help')]:keys?L.flyKeys:L.flyHelp;s.classList.remove('gone');flown=0;if(fly)fly.t=0};
// какой способ выбран — видно на кнопках сверху. Сменился способ — всё, что относилось к прежнему, убираем: «Спешиться», «Сесть верхом», слово с аллюром
function ways(){const k=fly?fly.to||fly.way||0:0;if(fly&&k!==fly.wk){fly.wk=k;fly.deed=null;gaitName({v:0});latch()}B.classList.toggle('walks',k===1);B.classList.toggle('rides',k===2);const m=fly?fly.nxt??(fly.leap?fly.leap.to:k):k;for(const b of $('ways').children){const on=+b.dataset.k===m;b.classList.toggle('main',on);b.setAttribute('aria-pressed',on)}}
// посадка: сначала как взлёт — угол раскрывается и дерево приближается, а по дороге опускаемся туда, где встанем
function alight(dt){const q=fly,d=q.drop??={t:0,far:q.u<1,u0:q.u,A:[...q.p],a:q.a,e:q.e,S:null};if(!d.S){let S;if(d.far||q.mid||sel>=0&&camped||Math.hypot(q.p[0],q.p[2])>42)S=arrival(q.to);else{const y=q.p[1],s=ell(q.p[0],q.p[2]),l=Math.min(9,y*.9+2*s);const[x,z]=footing(q.p[0]-Math.sin(q.a)*l,q.p[2]-Math.cos(q.a)*l,q.to>1?3:1.6,l*.6+4*s);S={x,z,a:q.a}}
    if(q.to>1&&atym&&!atym.on&&atym.of===aul&&far2(S.x,S.z,atym.x,atym.z)<16*ell(S.x,S.z))S={x:atym.x,z:atym.z,a:atym.a+Math.PI}; // свой конь рядом: садимся на него там, где оставили
    S.s=ell(S.x,S.z);S.y=(T?turf(S.x,S.z):0)+EYE*S.s;S.a=near2(S.a,q.a);d.S=S;S.e=-.03;if(q.to>1){bring(S.x,S.z,S.a+Math.PI);const P=behind(atym,S.a,REIN,spare(atym,S.a,BACK()));S.x=P[0];S.y=P[1];S.z=P[2];S.e=REIN}d.T=d.far?4.4:Math.max(1.3,1.1+.55*Math.abs(S.a-q.a),Math.min(3.6,1.1+.20*q.p[1]+.10*far2(q.p[0],q.p[2],S.x,S.z)))}
  const S=d.S,busy=thumbs.size||pressed.size;d.t+=dt*(busy&&d.t>.4?1.9:1);let p=d.A,a=d.a,e=d.e,b,c;
  if(d.far){const u=q.u=Math.min(1,d.u0+d.t/3.1),k=soft01(u);wide=u;const lx=LENS0(),m=Math.pow(LENS()/lx,soft01(u)),[r0,y0,z0,a0,e0]=q.A,[r1,y1]=q.Z,rE=r0*lx/LENS(),r=r0/m*(1+(r1/rE-1)*k),z_=z0+.22*k;p=[Math.sin(z_)*r,y0+(y1-y0)*k,Math.cos(z_)*r];a=a0+(z_-z0);e=e0+(-Math.atan2(7.4-y1,r1)-e0)*k;cam.ox=q.o[0]*(1-k);cam.oy=q.o[1]*(1-k);b=soft01((d.t-1.3)/(d.T-1.3));c=soft01((d.t-1.9)/(d.T-1.9))}
  else{q.u=1;wide=Math.min(1,wide+dt/1.3);cam.ox*=Math.exp(-dt*3);cam.oy*=Math.exp(-dt*3);const u=Math.min(1,d.t/d.T);b=soft01(u*1.15);c=soft01(u)}
  const x=p[0]+(S.x-p[0])*b,z=p[2]+(S.z-p[2])*b;let y=p[1]+(S.y-p[1])*c;
  if(c<1){const f=aul.f;let top=0;for(let j=0;j<f.length;j+=7){const r=f[j+2],X=x-f[j],Z=z-f[j+1],o=1.3*r;if(X>o||X<-o||Z>o||Z<-o)continue;const l=Math.hypot(X,Z)/r;if(l<1.3)top=Math.max(top,(l<1.05?roofY(l):.5*(1.3-l)/.25)*r+.10*r)}y=Math.max(y,top*(1-c*c*c))}
  q.a=q.ta=a+(near2(S.a,a)-a)*b;q.e=q.te=e+(S.e-e)*soft01((d.t/d.T-.25)/.75);rider(dt);q.v=[0,0,0];q.roll*=Math.exp(-dt*4);q.p=[x,y,z];q.s=ell(x,z);look_(q,q.p);
  if(d.t>=d.T){if(q.to>1&&!kitted()){d.t=d.T;d.n=(d.n||0)+dt;if(d.n>.5){const s=$('flyHelp');s.textContent=L.saddle;s.classList.remove('gone')}if(d.n<25)return;q.to=1}if(d.n>.5)tip();q.drop=null;q.way=q.to;if(q.way>1)settle2(q);q.to=0;q.g=[0,0];q.ph=q.am=0;q.gy=T?turf(x,z):0;q.t=0;gst=null;ways()}}
// кора: как далеко она от середины ствола в каждую из 96 сторон, через каждые 10 сантиметров высоты. Снимаем с самой модели: у корней ствол вдвое шире, чем между ними.
// Строка 0 — для пешего и конного: самое широкое место от полуметра до двух с половиной метров
function girth(){if(T.girth)return T.girth;const v=T.bark||bole(T)[0],n=96,L=22,G=new Float32Array((L+1)*n);T.bark=null;
  for(let k=0;k<v.length;k+=10){const y=Math.round(v[k+1]*10);if(v[k+9]<-.5||y<1||y>L)continue;const i=Math.floor((Math.atan2(v[k],v[k+2])/6.2831853+1)%1*n)%n,r=Math.hypot(v[k],v[k+2]);if(r>G[y*n+i])G[y*n+i]=r}
  for(let y=1;y<=L;y++)for(let i=0;i<n;i++){const k=y*n+i;if(!G[k])G[k]=Math.max(G[y*n+(i+1)%n],G[y*n+(i+n-1)%n],y>1?G[k-n]:0)}
  for(let i=0;i<n;i++)for(let y=1;y<7;y++)G[i]=Math.max(G[i],G[y*n+i]);return T.girth=G}
// вытолкнуть точку из ствола прямо от коры, чтобы вдоль неё можно было скользить; y — строка высоты, g — запас
function offBark(x,z,y,g){const d0=x*x+z*z,o=y*96;if(d0>(2.3+g)**2)return[x,z];const G=girth();for(let q=0;q<4;q++){const d=Math.hypot(x,z)||.001,a=(Math.atan2(x,z)/6.2831853+1)%1*96+95.5,i=Math.floor(a),u=a-i,h0=G[o+i%96],h1=G[o+(i+1)%96],k=(h1-h0)*15.2789/d,c=Math.sqrt(1+k*k),e=(h0+(h1-h0)*u-d)/c+g;if(e<=1e-5)break;const X=x/d,Z=z/d;x+=(X-k*Z)/c*e;z+=(Z+k*X)/c*e;if(q===3){const d=Math.hypot(x,z)||.001,r=Math.max(h0,h1)+g;if(d<r&&d<h0+(h1-h0)*u){x*=r/d;z*=r/d}}}return[x,z]}
// вытолкнуть точку из всего, сквозь что не проходят; m — запас в метрах. Возвращает [x, z]
function nudge(x,z,m,s,o={}){const g=m*s,f=aul.f;
  if(T)[x,z]=offBark(x,z,0,o.horse?g:g+.2*s);
  for(let j=0;j<f.length;j+=7){const r=f[j+2]*1.05+g,X=x-f[j],Z=z-f[j+1];if(X>r||X<-r||Z>r||Z<-r)continue;const d=Math.hypot(X,Z)||.001;if(d<r){x=f[j]+X/d*r;z=f[j+1]+Z/d*r}}
  // у костра: казан и скамьи вокруг него; проход открыт
  for(let k=0;k<FIRES.length;k++){const[cx,cz]=FIRES[k],s_=ell(cx,cz);if(far2(x,z,cx,cz)>HEARTH+.6*s_+g)continue;if(o.ring){const d=far2(x,z,cx,cz)||.001,r=HEARTH+g;if(d<r){x=cx+(x-cx)/d*r;z=cz+(z-cz)/d*r}continue}
    const c=Math.cos(OTA[k]),n=Math.sin(OTA[k]),w=g/s_;let X=(c*(x-cx)-n*(z-cz))/s_,Z=(n*(x-cx)+c*(z-cz))/s_;const out=(u,v,r)=>{const a=X-u,b=Z-v,d=Math.hypot(a,b)||.001;if(d<r+w){X=u+a/d*(r+w);Z=v+b/d*(r+w)}};
    for(let i=-2;i<3;i++){const t=i*1.0472,S=Math.sin(t),C=Math.cos(t),u=X-S*2.45,v=Z+C*2.45,l=Math.max(-.74,Math.min(.74,u*C+v*S));out(S*2.45+C*l,-C*2.45+S*l,.50)}out(0,0,.62);out(.65,1.03,.30);if(OT[k].drink==='saba')out(-2.14,1.34,.30);x=cx+s_*(c*X+n*Z);z=cz+s_*(c*Z-n*X)}
  if(!T?.own)for(const[X,Z]of MASTS){const r=.06+g,d=far2(x,z,X,Z)||.001;if(d<r){x=X+(x-X)/d*r;z=Z+(z-Z)/d*r}}
  if(crew?.of===aul)for(const p of crew.all){if(p.inn!==-1||p.pit>=0)continue;const r=(p.post?.26+m*.9:o.men??.33)*p.s,X=x-p.x,Z=z-p.z;if(X>r||X<-r||Z>r||Z<-r)continue;const d=Math.hypot(X,Z)||.001;if(d<r){x=p.x+X/d*r;z=p.z+Z/d*r}}
  if(malKit&&flock===aul&&!o.horse){const q=malKit.bump(x,.5*s,z,g)||oiynKit&&played===plays&&oiynKit.bump(x,.5*s,z,g);if(q)[x,z]=q;for(const b of malKit.pets){if(b.v>.15||b.mode==='eskort')continue;const r=(b.pet>.3?.42:.24)*b.s0+g*.6,d=far2(x,z,b.wx,b.wz)||.001;if(d<r){x=b.wx+(x-b.wx)/d*r;z=b.wz+(z-b.wz)/d*r}}}
  // конь, который стоит без всадника
  if(atym&&!atym.on&&!o.horse){const H=atym,S=Math.sin(H.a),C=Math.cos(H.a),u=x-H.x,v=z-H.z,t=Math.max(-.95*s,Math.min(1.2*s,u*S+v*C)),a=u-S*t,b=v-C*t,d=Math.hypot(a,b)||.001,r=.40*s+g;if(d<r){x+=a/d*(r-d);z+=b/d*(r-d)}}
  if(T)[x,z]=offBark(x,z,0,o.horse?g:g+.2*s);const R=Math.hypot(x,z);if(R>44){x*=44/R;z*=44/R}return[x,z]}
// шаг за шагом: обычная ходьба, глаза на высоте человека
function tread(dt){const q=fly,p=q.p,s=q.s=ell(p[0],p[2]);q.t+=dt;if(q.ask&&(q.ask+=dt)){if(kitted()){q.ask=0;roam(2)}else if(q.ask>40){q.ask=0;tip()}}if(!q.g)q.g=[0,0];wide=Math.min(1,wide+dt/1.3);cam.ox*=Math.exp(-dt*3);cam.oy*=Math.exp(-dt*3);q.roll*=Math.exp(-dt*4);q.room=(q.room||0)+(.55-(q.room||0))*(1-Math.exp(-dt*1.5));
  let X=curve(stick.l[0])+pressing('KeyD')-pressing('KeyA'),Z=curve(-stick.l[1])+pressing('KeyW','ArrowUp')-pressing('KeyS','ArrowDown');const l=Math.hypot(X,Z);if(l>1){X/=l;Z/=l}const turn=curve(stick.r[0])+pressing('ArrowRight','KeyE')-pressing('ArrowLeft','KeyQ'),up=curve(-stick.r[1])+pressing('PageUp','KeyR')-pressing('PageDown','KeyF'),busy=X||Z||turn||up;
  if(busy&&(flown+=dt)>1.6||q.t>14)$('flyHelp').classList.add('gone');
  q.w+=(-turn*1.45-q.w)*(1-Math.exp(-dt*6));q.ta+=q.w*dt;q.te=Math.max(-1.35,Math.min(1.2,q.te-up*.85*dt));const f=1-Math.exp(-dt*16);q.a+=(q.ta-q.a)*f;q.e+=(q.te-q.e)*f;
  const S=Math.sin(q.a),C=Math.cos(q.a),k=1-Math.exp(-dt*(busy?6.5:8)),v=STEP*(Z<0?.72:1),G=q.g,gx=(C*X*.85-S*Z)*v,gz=(-S*X*.85-C*Z)*v;G[0]+=(gx-G[0])*k;G[1]+=(gz-G[1])*k;if(!X&&!Z&&Math.hypot(...G)<.02)G[0]=G[1]=0;
  let x=p[0]+G[0]*s*dt,z=p[2]+G[1]*s*dt;if(Z>.3&&nest&&nest.of===aul&&nest.d.open>.3){const H=nest.q,E=into(H,p);if(E[2]>3&&E[2]<6.5&&Math.abs(E[0])<1.7&&Math.cos(q.a-H.a)>.75){const k=Math.max(-.9,Math.min(.9,-E[0]*1.6))*Z*H.s*dt;x+=Math.cos(H.a)*k;z-=Math.sin(H.a)*k}}const by_=X||Z||Math.hypot(...G)>.1?undefined:{men:0};[x,z]=nudge(x,z,.30,s,by_);[x,z]=nudge(x,z,.30,s,by_);
  // упёрлись — шаг гаснет, а вдоль стены идём дальше
  if(dt>0){const a=(x-p[0])/s/dt,b=(z-p[2])/s/dt,h=Math.hypot(a,b),m=Math.hypot(...G);if(m>.05&&h<m*.96){const t=1-Math.exp(-dt*10);G[0]+=(a-G[0])*t;G[1]+=(b-G[1])*t}}
  const go=Math.min(STEP,Math.hypot(...G)),gy=T?turf(x,z):0;q.gy+=(gy-q.gy)*(1-Math.exp(-dt*9));
  // шаг чувствуется чуть-чуть: вверх-вниз на каждый шаг, вбок через шаг
  q.am+=((calm?0:Math.min(1,go/1.4))-q.am)*(1-Math.exp(-dt*6));if(go>.05)q.ph+=dt*(.55+.72*go);const y=q.gy+(EYE+.018*q.am*Math.cos(q.ph*6.28318)+(calm||go>.05?0:.004*Math.sin(q.t*1.5)))*s,side=.011*q.am*Math.sin(q.ph*3.14159)*s;
  q.p=[x,y,z];q.v=[0,0,0];const a=go>.15?Math.atan2(G[0],G[1]):q.a+Math.PI;const will=Math.min(1,Math.hypot(X,Z))*STEP;gst=Object.assign(gst||{},{x,z,h:EYE*s,s,v:go,will,a:go>.15||will<.2?a:Math.atan2(C*X-S*Z,-S*X-C*Z),fx:-S,fz:-C,ride:0});look_(q,[x+C*side,y,z-S*side]);
  if(atym){if(atym.of!==aul)atym=null;else rider(dt)}deeds(q,dt);
  // шагнул к открытой двери — входим
  if(nest&&nest.of===aul&&nest.d.open>.3&&Z>.15){const E=into(nest.q,q.p);if(E[2]>2.5&&E[2]<4.0&&Math.abs(E[0])<.80&&Math.cos(q.a-nest.q.a)>.45)stepIn(nest)}}
// к какой двери гость идёт: ближе семи метров, он стоит с её стороны и смотрит на неё. [юрта, сколько до двери]
// юрту обставляем, только когда он правда к ней идёт: сборка занимает пару кадров, и мимо чужих дверей шаг не должен спотыкаться
function doorway(){const f=aul.f,p=fly.p,s=fly.s;let b=null,v=1e9;for(let o=0,j=0;j<aul.n;j++,o+=7){const r=f[o+2],X=p[0]-f[o],Z=p[2]-f[o+1],m=r+7.5*s;if(X>m||X<-m||Z>m||Z<-m)continue;const S=Math.sin(f[o+3]),C=Math.cos(f[o+3]),a=X-S*r,c=Z-C*r,d=Math.hypot(a,c)/s;if(d>7||a*S+c*C<.12*d*s)continue;const w=-(a*F[0]+c*F[2])/(d*s||1);if(d>1.4&&w<.40)continue;const u=d*(1.6-w);if(u<v){v=u;b=[j,d,w]}}if(!b)return null;const D=fly.dw;if(D?.j===b[0]&&b[2]>.72&&b[1]<4.8)D.t++;else if(D?.j!==b[0])fly.dw={j:b[0],t:0};if(fly.dw.t<2)b[1]=Math.max(b[1],17);return b}
// в юрту — своими ногами: к двери, пригнуться под косяком и выпрямиться внутри
function stepIn(n){const q=fly;q.g=[0,0];gst=null;$('flyHelp').classList.add('gone');const A=into(n.q,q.p),P=[A];if(A[2]>4.1||Math.abs(A[0])>.55)P.push([A[0]*.35,EYE,Math.max(3.9,Math.min(4.6,A[2]*.5+2))]);P.push([0,1.50,3.55],[0,1.20,3.0],[0,1.40,2.4],[0,1.55,1.84]);let S=0;P.slice(1).forEach((p,i)=>S+=Math.hypot(...p.map((v,c)=>v-P[i][c])));n.go={P,t:0,T:calm?.01:Math.max(1.5,Math.min(7,.45+S/1.45)),a:q.a,e:q.e,in:1,foot:1,tilt:.19};latch()}
// пока гость в дверях, люди отходят, и никто другой в эту дверь не идёт
function passing(q,n,g,E){const H=n.q;q.s=H.s;if(!(g&&E[2]>2.9)){gst=null;return}const p=outof(H,E),a=H.a+(g.in?Math.PI:0);gst=Object.assign(gst||{},{x:p[0],z:p[2],h:EYE*H.s,s:H.s,v:1.3,will:0,a,fx:Math.sin(a),fz:Math.cos(a),ride:0});q.gy=T?turf(p[0],p[2]):0;q.g=[0,0];q.am=0;if(crew?.of===aul)crew.door.set(n.k,crew.t)}
/* люди обходят гостя и его коня сами (просьба Арсена 02.01.2027: «люди коня не могут обойти… упираются и стоят как дураки… чтобы под ноги не кидались») */
// bars_ — кого обходить прямо сейчас: конь, с всадником или без, и гость на своих ногах. Вокруг каждого прямоугольник с запасом на плечи; у того, кто едет, он вытянут вперёд, и дорогу ему не перебегают.
// F, B, W — метров впереди, сзади, сбоку; c — углы, e — те же углы на шаг дальше: встречные обходят по разным дорожкам и не упираются друг в друга; o и q — не стоит ли там юрта или костёр
let bars_=[];
function barriers(){bars_=[];if(!crew||crew.of!==aul||cave||calm)return;const H=atym,g=gst,add=(h,x,z,a,s,F,B,W,go)=>{const b={h,x,z,S:Math.sin(a),C:Math.cos(a),s,F,B,W,go},f=aul.f,free=([l,d])=>{const[X,Z]=glob_(b,l,d);if(T&&(turf(X,Z)>.05||Math.hypot(X,Z)<1.6))return false;for(const[u,v]of FIRES)if(far2(X,Z,u,v)<HEARTH+.2*s)return false;for(const j of crew.near){const r=f[j*7+2]*1.05+.30*s,u=X-f[j*7],v=Z-f[j*7+1];if(u*u+v*v<r*r)return false}return true};
    b.c=[[F,W],[F,-W],[-B,-W],[-B,W]].map(([l,d])=>[l+Math.sign(l)*.2,d+Math.sign(d)*.2]);b.e=b.c.map(([l,d])=>[l+Math.sign(l)*.6,d+Math.sign(d)*.6]);b.o=b.c.map(free);b.q=b.e.map(free);bars_.push(b)};
  if(H&&H.of===aul){const v=H.on?Math.max(H.v,Math.min(2.4,H.will||0)):0;add(1,H.x,H.z,H.a,H.s,1.95+Math.min(9,v*1.3),1.75,.95,v>.3)}
  if(g&&!g.ride&&!nest?.go){const v=Math.max(g.v,g.will||0);add(0,g.x,g.z,g.a,g.s,.72+v*.9,.68,.70,v>.3)}}
const loc_=(b,x,z)=>{const u=(x-b.x)/b.s,v=(z-b.z)/b.s;return[u*b.S+v*b.C,u*b.C-v*b.S]},glob_=(b,l,d)=>[b.x+(b.S*l+b.C*d)*b.s,b.z+(b.C*l-b.S*d)*b.s],within_=(b,p,e)=>p[0]<b.F-e&&p[0]>e-b.B&&Math.abs(p[1])<b.W-e;
// пересекает ли отрезок прямоугольник, ужатый на e
function cross_(b,p,q,e){let t0=0,t1=1;const x=q[0]-p[0],y=q[1]-p[1];for(const[P,Q]of[[-x,p[0]+b.B-e],[x,b.F-e-p[0]],[-y,p[1]+b.W-e],[y,b.W-e-p[1]]]){if(Math.abs(P)<1e-9){if(Q<0)return false;continue}const r=Q/P;if(P<0){if(r>t1)return false;if(r>t0)t0=r}else{if(r<t0)return false;if(r<t1)t1=r}}return t1>t0}
// в обход через углы, самым коротким путём из A в Q: в одну сторону обходят вплотную, в другую — на шаг дальше. Выбранный угол (p.gt) держим, пока не дошёл, сторону (p.gk) — до конца обхода. Возвращает угол или null, когда пройти негде
function corner_(b,A,Q,p){const at=(i,D)=>D>1&&b.q[i]?b.e[i]:b.o[i]?b.c[i]:null,h=p.gt;if(h&&h.h===b.h&&h.n++<300){const c=at(h.i,h.D);if(c&&far2(...A,...c)>.25&&!cross_(b,A,c,.05))return c}
  let m=1e8,w=null,I=0,K=-1;for(const D of[1,3]){for(let i=0;i<4;i++){const c=at(i,D);if(!c||cross_(b,A,c,.05))continue;const a=far2(...A,...c);if(a<.22)continue;let t=1e9;
      if(!cross_(b,c,Q,.05)){const k=(c[0]-A[0])*(Q[1]-c[1])-(c[1]-A[1])*(Q[0]-c[0]);if(k*(D-2)>(D===p.gk?-.6:0))t=far2(...c,...Q)}else{const e=at(i+D&3,D);if(e&&!cross_(b,c,e,.05)&&!cross_(b,e,Q,.05))t=far2(...c,...e)+far2(...e,...Q)}
      const v=a+t-(p.gk===D?2.5:0);if(v<m){m=v;w=c;I=i;K=D}}}p.gt=w?{h:b.h,i:I,D:K,n:0}:null;if(w)p.gk=K;return w}
// стоит вплотную: куда шагнуть вбок, чтобы выйти из тесноты
function aside_(b,A,p){const f=aul.f;let m=1e9,w=null;for(const[l,d]of[[A[0],b.W+.1],[A[0],-b.W-.1],[-b.B-.1,A[1]],[b.F+.1,A[1]]]){const q=far2(...A,l,d)+(b.go&&l>b.F?9:0)-(p.sw&&Math.abs(d)>b.W&&d*p.sw>0?1.5:0);if(q>=m)continue;const[x,z]=glob_(b,l,d);if(crew.near.some(j=>far2(x,z,f[j*7],f[j*7+1])<f[j*7+2]*1.05+.2*b.s))continue;m=q;w=[x,z]}return w}
// идёт по дороге P, сейчас к точке i. null — путь свободен, 0 — обойти негде, [x, z] — куда свернуть; обошёл — дорога продолжается с той точки, что уже за конём
function wayround(p,P,i,n){for(const b of bars_){const m=(b.F+7)*b.s;if(Math.abs(p.x-b.x)>m||Math.abs(p.z-b.z)>m)continue;const A=loc_(b,p.x,p.z),in_=within_(b,A,.05);let q=A,Q=null,hit=false,L=0,e=in_?.5:.05,K=i;
    // Q — первая точка дороги за конём; если дальше дорога возвращается к нему, то за последним разом, иначе у самого угла цель прыгала бы
    for(let k=i;k<n;k++){const c=loc_(b,P[k*2],P[k*2+1]);L+=far2(...q,...c);if(cross_(b,q,c,e)){hit=true;Q=null}if(hit&&!Q&&!within_(b,c,.05)){Q=c;K=k}if(L>6.5&&(!hit||Q))break;q=c;e=.05}
    if(!hit)continue;p.gd=1.2;p.gb=b;if(in_)return aside_(b,A,p)||0;if(!Q)return 0;if(!cross_(b,A,Q,.05)){p.i=K;p.gt=null;return glob_(b,...Q)}const c=corner_(b,A,Q,p);return c?glob_(b,...c):0}return null}
// видно ли отсюда точку дороги: не стоит ли между ними юрта. unwall_ — вытолкнуть человека из стены
const sight_=(p,X,Z)=>{const f=aul.f,x=X-p.x,z=Z-p.z,q=x*x+z*z||1e-9;return!crew.near.some(j=>{const u=f[j*7]-p.x,v=f[j*7+1]-p.z,t=Math.max(0,Math.min(1,(u*x+v*z)/q)),r=f[j*7+2]*1.02;return(j!==p.A||p.i>2)&&(u-x*t)**2+(v-z*t)**2<r*r})};
function unwall_(p){const f=aul.f;for(const j of crew.near){const u=p.x-f[j*7],v=p.z-f[j*7+1],r=f[j*7+2]*1.05+.10*p.s,q=u*u+v*v;if(q<r*r&&q>0){const k=r/Math.sqrt(q);p.x=f[j*7]+u*k;p.z=f[j*7+1]+v*k}}}
// ребёнок бежит по следу старшего, и след упёрся в коня: обегает и снова догоняет. x, z — место на следу, X0, Z0 — где он был
function behind_(p,x,z,X0,Z0,dt){for(const b of bars_){const m=(b.F+6)*b.s;if(Math.abs(X0-b.x)>m||Math.abs(Z0-b.z)>m)continue;const A=loc_(b,X0,Z0),G=loc_(b,x,z),in_=within_(b,A,.05);if(!within_(b,G,.05)&&!cross_(b,A,G,in_?.5:.05))continue;
    let Q=within_(b,G,.05)?null:G,l=p.len;if(!Q)for(const h of p.lead.H)if(h[2]>p.len){const c=loc_(b,h[0],h[1]);if(!within_(b,c,.05)){Q=c;l=h[2];break}}
    p.gd=1.2;let t=null;if(in_)t=aside_(b,A,p);else if(Q){if(!cross_(b,A,Q,.05))t=glob_(b,...Q);else{const c=corner_(b,A,Q,p);if(c)t=glob_(b,...c)}}
    p.len-=p.v*dt;if(!t){p.v*=Math.exp(-dt*10);p.x=X0;p.z=Z0;p.ox_=X0-x;p.oz_=Z0-z;return true}
    p.v+=(2.5-p.v)*(1-Math.exp(-dt*6));const u=t[0]-X0,v=t[1]-Z0,d=Math.hypot(u,v)||1e-4,k=Math.min(1,p.v*p.s*dt/d);p.x=X0+u*k;p.z=Z0+v*k;p.a+=veer(Math.atan2(u,v)-p.a)*(1-Math.exp(-dt*9));p.off=Math.max(p.off||0,.8);
    if(Q&&far2(...loc_(b,p.x,p.z),...Q)<.5){p.len=l;const q=glob_(b,...Q);x=q[0];z=q[1]}p.ox_=p.x-x;p.oz_=p.z-z;return true}return false}
/* люди аула и гость: здороваются, останавливаются, отходят с дороги */
// слова: по-казахски, ниже — что это значит
const HAIL=[['Ассалаумағалейкүм!','Мир вам!','Peace be upon you!','Friede sei mit Ihnen!','Selamünaleyküm!','السلام عليكم!'],['Армысыз!','Здравствуйте!','Hello!','Guten Tag!','Merhaba!','مرحبًا!'],['Жол болсын!','Доброго пути!','Safe travels!','Gute Reise!','Yolunuz açık olsun!','رحلة موفقة!'],['Қош келдіңіз!','Добро пожаловать!','Welcome!','Willkommen!','Hoş geldiniz!','أهلًا وسهلًا!'],['Төрлетіңіз!','Проходите, гостем будете!','Come in, be our guest!','Seien Sie unser Gast!','Buyurun, misafirimiz olun!','تفضلوا، أنتم ضيوفنا!'],['Аман-есенсіз бе!','Живы-здоровы?','Are you well?','Geht es Ihnen gut?','İyi misiniz?','هل أنتم بخير؟']],TONGUE=['kk','ru','en','de','tr','ar'];
const wordOf_=(p,r)=>p.k===BATYR?3:KID(p)?(p.k===BOY?0:5):p.k===WOMAN?(r<.45?5:r<.75?3:4):p.k===ELDER?(r<.5?5:r<.8?2:4):r<.6?0:r<.8?2:1;
function greet(dt){const c=crew,g=gst;if(!c||c.of!==aul||!dt||calm)return;const seen=g&&!cave;
  for(const p of c.all){const h=p.sl;
    if(h){h.t+=dt;p.sal=soft01(h.t/.45)*(1-soft01((h.t-h.T+.55)/.55));if(h.t>h.T||p.inn!==-1||p.act){p.sl=null;p.sal=0;if(h.f!==null&&!p.P)p.face=h.f;p.till=c.t+.6}else if(seen&&!p.post&&!p.P)p.face=Math.atan2(g.x-p.x,g.z-p.z)}
    if(atym&&!atym.on&&p.inn===-1&&!p.post&&!(p.pit>=0)){const H=atym,u=(p.x-H.x)/p.s,v=(p.z-H.z)/p.s;if(u*u+v*v<4){const S=Math.sin(H.a),C=Math.cos(H.a),t=Math.max(-.95,Math.min(1.15,u*S+v*C)),a=u-S*t,b=v-C*t,l=Math.hypot(a,b);if(l<.66&&l>1e-4){const k=Math.min(.66-l,2.4*dt)/l*p.s;p.x+=a*k;p.z+=b*k;p.off=2.5}}}
    if(!seen||p.inn!==-1||p.pit>=0||p.up<1)continue;const X=(p.x-g.x)/p.s,Z=(p.z-g.z)/p.s,d=X*X+Z*Z;
    // поздороваться: гость близко, на виду, а этот человек с ним сегодня ещё не здоровался
    if(!h&&d<(g.ride?64:30)&&d>1.6&&g.v<4.2&&!p.act&&c.t>(c.hi||0)&&c.t-(p.hi??-999)>(p.post?70:110)&&(p.game?p.q<.3:1)){const b=Math.abs(veer(Math.atan2(-X,-Z)-p.a));if(b<1.9&&X*g.fx+Z*g.fz>.55*Math.sqrt(d)&&inFrame(p.x,p.z,p.s)){p.hi=c.t;c.hi=c.t+1.0+c.rnd()*1.3;const run=p.v>1.7,T=KID(p)?2.1:2.6+c.rnd()*.5;p.sl={t:0,T,w:p.post&&c.all.some(o=>o!==p&&o.post&&o.sl&&Math.hypot(o.x-p.x,o.z-p.z)<4*p.s)?-1:wordOf_(p,c.rnd()),run,f:p.post||p.P?null:p.face??p.a};p.salk=KID(p)&&(run||p.q<.6)?2:1;p.gaze=g;p.till=c.t+T+.7}}
    // отойти с дороги: гость идёт прямо на него
    if(p.post)continue;const al=X*Math.sin(g.a)+Z*Math.cos(g.a),sd=X*Math.cos(g.a)-Z*Math.sin(g.a),gv=Math.max(g.v,Math.min(g.ride?2.4:1.4,g.will||0)),R=g.ride?1.45:.86,len=(g.ride?2.4:1.15)+gv*(g.ride?1.1:.75),x0=p.x,z0=p.z;
    // сторона — куда ближе и где не стена; если стены с обеих сторон, идёт впереди, пока не станет просторно
    if(gv>.3&&al>-.35&&al<len&&Math.abs(sd)<R){if(!p.sw||sd*p.sw<-.45){const f=aul.f,w=sd?Math.sign(sd):p.q<.5?-1:1,free=k=>{const x=p.x+Math.cos(g.a)*k*1.25*p.s,z=p.z-Math.sin(g.a)*k*1.25*p.s;return!c.near.some(j=>far2(x,z,f[j*7],f[j*7+1])<f[j*7+2]*1.05+.25*p.s)&&!(T&&Math.hypot(x,z)<1.8)};p.sw=free(w)?w:free(-w)?-w:0}p.st=.22}
    if(p.st>0){p.st-=dt;const u=g.ride&&g.v>3?3.1:al<1?1.7:1.15,a=g.a+p.sw*1.5708;p.su=(p.su||0)+(u-(p.su||0))*(1-Math.exp(-dt*(g.ride?10:7)));p.x+=Math.sin(a)*p.su*p.s*dt;p.z+=Math.cos(a)*p.su*p.s*dt;if(!p.P&&!p.act){p.v=Math.max(p.v,p.su*.9);p.a+=veer(a-p.a)*(1-Math.exp(-dt*6))}}else if(p.sw!==undefined){p.sw=undefined;p.su=0}
    // совсем вплотную — отступает от гостя, куда бы тот ни шёл
    {const t=g.ride?Math.max(-1.05,Math.min(1.25,al)):0,u=X-Math.sin(g.a)*t,v=Z-Math.cos(g.a)*t,l=Math.hypot(u,v),m=g.ride?.78:.56;if(l<m&&l>1e-4){const k=Math.min(m-l,(g.ride?4.5:2.2)*dt)/l*p.s;p.x+=u*k;p.z+=v*k}}
    if(p.x!==x0||p.z!==z0){p.off=2.5;const f=aul.f;for(const j of c.near){const o=j*7,r=f[o+2]*1.05+.22*p.s,X=p.x-f[o],Z=p.z-f[o+1],q=X*X+Z*Z;if(q<r*r&&q>0){const k=r/Math.sqrt(q);p.x=f[o]+X*k;p.z=f[o+1]+Z*k}}if(p.lead){p.ox_=(p.ox_||0)+p.x-x0;p.oz_=(p.oz_||0)+p.z-z0}}}}
// слова над головой того, кто здоровается
function hail(){if(!gst||crew?.of!==aul||cave||nest?.go)return;const i=TONGUE.indexOf(lang),A=[],box=[];for(const p of crew.all){const q=p.sl;if(!q||q.w<0||p.inn!==-1)continue;const[x,y,c]=spot(p.x,p.s*(FOLK[p.k].h+.34),p.z);if(c>.2*p.s&&x>-40&&x<w+40&&y>40&&y<h)A.push([c/p.s,x,y,p,q])}
  A.sort((a,b)=>a[0]-b[0]);for(const[d,x,y,p,q]of A){const v=Math.min(1,p.sal*1.4);if(v<.02)continue;const f=Math.round(Math.max(15,Math.min(21,h/2/lens.y/d*.20))),a=lang==='ar'?HAIL[q.w][0]:N(HAIL[q.w][0]),b=i>0?HAIL[q.w][i]:'',g=Math.round(f*.8);pen.font=`700 ${f}px Arsenal`;let m=pen.measureText(a).width/2;if(b){pen.font=g+'px Arsenal';m=Math.max(m,pen.measureText(b).width/2)}const ar=lang==='ar',X=Math.max(m+10,Math.min(w-m-10,x)),H=f+(b?g+4:0);let Y=Math.max(104+H,y),n=0;
    const hit=()=>box.some(o=>X-m<o[2]&&X+m>o[0]&&Y-H<o[3]&&Y+5>o[1]);while(hit()&&n++<4)Y-=H*.6;if(hit()||Y-H<62)continue;box.push([X-m-8,Y-H-2,X+m+8,Y+6]);if(ar)pen.direction='ltr';say(a,X,b?Y-g-3:Y,'700 '+f,v,'center','#ffe2a0');if(ar)pen.direction='inherit';if(b)say(b,X,Y,''+g,v*.92,'center')}}
