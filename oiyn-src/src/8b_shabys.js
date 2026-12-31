/* верхом: детвора гоняется по аулу, табунщики при табунах, осенью — көкпар в степи за крайними юртами */
const FWD=a=>[Math.sin(a),Math.cos(a)],LFT=a=>[Math.cos(a),-Math.sin(a)],cl=(x,a,b)=>Math.max(a,Math.min(b,x));
// поставить лошадь: x, z — единицы сайта, s — единиц в метре
const stand_=(q,x,z,s,a)=>{q.h.x=x;q.h.z=z;q.h.s=s;q.b.a=a};
function kids(mal,T,r){const n=T.len>230?5:4,L=[];let u=r()*T.len;for(let i=0;i<n;i++){const q=horseman(mal,'bala',r,{D:[[60,50,44],[44,40,52],[78,58,40]][r()*3|0]});q.u=u-i*4.5;q.q=(i&1?.9:-.9);q.lane=q.q;q.k=.93+r()*.12;q.seed=r()*9;q.v=3;L.push(q)}return{T,L,it:n-1,t:0,mode:'chase',tags:0,max:4+(r()*3|0),r}}
const slot=(T,u)=>{u=((u%T.len)+T.len)%T.len;let a=0,b=T.n;while(b-a>1){const m=a+b>>1;if(T.L[m]<=u)a=m;else b=m}const j=(a+1)%T.n,t=(u-T.L[a])/Math.max(1e-4,T.L[a+1]-T.L[a]);return{i:a,x:T.P[a][0]+(T.P[j][0]-T.P[a][0])*t,z:T.P[a][1]+(T.P[j][1]-T.P[a][1])*t,s:T.s[a]+(T.s[j]-T.s[a])*t,w:Math.min(T.w[a],T.w[j]),a:T.a[a]+veer(T.a[j]-T.a[a])*t,v:T.v[a]+(T.v[j]-T.v[a])*t,c:veer(T.a[(a+4)%T.n]-T.a[(a+T.n-4)%T.n])/12}};
function kidsStep(g,dt,e,mal){const{T,L,r}=g,n=L.length;g.t+=dt;const it=L[g.it];
  // отдохнули — снова в догонялки
  if(g.mode==='rest'&&g.t>g.T){g.mode='chase';g.t=0;g.tags=0;g.max=4+(r()*4|0)}
  // кого догонять: ближайший впереди
  let mark=null,gap=1e9;for(const q of L)if(q!==it){const d=(((q.u-it.u)%T.len)+T.len)%T.len;if(d<gap){gap=d;mark=q}}
  if(g.mode==='chase'&&g.t>g.hold&&g.touch===undefined&&mark&&gap<2.0&&Math.abs(mark.q-it.q)<2.1){g.touch=0;g.whom=mark}
  if(g.touch>=0){g.touch+=dt;if(g.touch>.55){const w=L.indexOf(g.whom);it.free=3;it.joy=1.6;g.it=w;g.touch=undefined;g.hold=g.t+2.6;if(++g.tags>=g.max){g.mode='rest';g.t=0;g.T=12+r()*12;g.hold=0}}}
  for(let i=0;i<n;i++){const q=L[i],b=q.b,P=slot(T,q.u),A=slot(T,q.u+3+q.v*1.1),me=q===L[g.it];q.free=Math.max(0,(q.free||0)-dt);q.joy=Math.max(0,(q.joy||0)-dt);
    const top=Math.min(P.v,A.v),behind=(((q.u-L[g.it].u)%T.len)+T.len)%T.len;let v=g.mode==='rest'?1.5+.25*Math.sin(g.t*.3+q.seed):me?(g.t<(g.hold||0)?2.2:top*1.0):behind<16||q.free>0?top*(.90+.05*Math.sin(g.t*.7+q.seed)):top*(.66+.08*Math.sin(g.t*.4+q.seed));if(g.mode==='rest'&&behind>9&&!me)v=behind>T.len*.5?3.2:1.0;
    // дорожка: своя сторона, обойти того, кто рядом, и прохожих
    const room=Math.max(0,P.w-1.25);let to=cl(q.lane+.35*Math.sin(g.t*.5+q.seed),-room,room);if(g.touch>=0&&(me||q===g.whom)){const o=me?g.whom:L[g.it],m=(q.q+o.q)/2;to=m+(q.q>=o.q?.62:-.62);v=o.v+cl((((o.u-q.u+T.len*1.5)%T.len)-T.len*.5)*1.2,-1.5,2)}
    for(const o of L){if(o===q)continue;const d=(((o.u-q.u+T.len*1.5)%T.len)-T.len*.5),w=o.q-q.q;if(Math.abs(d)<3.1&&Math.abs(w)<1.25&&!(g.touch>=0&&(o===g.whom||o===L[g.it])&&(me||q===g.whom))){const side=w>0||w===0&&i&1?-1:1;to=cl(o.q+side*1.35,-room,room);if(d>0&&Math.abs(to-o.q)<1.1)v=Math.min(v,o.v-.6)}}
    const f=FWD(b.a),l=LFT(b.a);for(const m of e.all||e.men||[]){if(m.inn!==-1)continue;const X=(m.x-b.x)/P.s,Z=(m.z-b.z)/P.s,al=X*f[0]+Z*f[1];if(al<-1||al>5+q.v*1.25)continue;const sd=X*l[0]+Z*l[1];if(Math.abs(sd)<1.5){const k=sd>0?-1:1,w=q.q+k*(1.7-Math.abs(sd));if(Math.abs(w)<=room)to=w;else if(Math.abs(q.q-k*(1.7+Math.abs(sd)))<=room)to=q.q-k*(1.7+Math.abs(sd));else v=Math.min(v,Math.max(.6,(al-2.2)*.9))}}
    q.v+=cl(v-q.v,-5.5*dt,3.2*dt);q.v=Math.max(0,q.v);const dq=cl((to-q.q)*1.5,-1,1)*Math.min(1.7,.25+q.v*.30);q.dq=(q.dq||0)+(dq-(q.dq||0))*ease(dt,5);q.q+=q.dq*dt;q.u+=q.v*dt;
    const N=slot(T,q.u),nl=LFT(N.a),a=N.a+Math.atan2(q.dq,Math.max(1.4,q.v));b.v=q.v;b.a+=veer(a-b.a)*ease(dt,7);b.roll=cl(-N.c*q.v*q.v*.055,-.20,.20);b.bend=cl(N.c*5+(q.dq||0)*.15,-.45,.45);stand_(q,N.x+nl[0]*q.q*N.s,N.z+nl[1]*q.q*N.s,N.s,b.a);
    const w={};if(g.touch>=0&&me&&g.whom.D){const o=g.whom,p=fromw(q,[o.b.x,o.b.s*1.95,o.b.z]),k=sm(g.touch/.3),lft=p[0]>0;w[lft?'hl':'hr']=lerp3([lft?.2:-.2,.35,.3],[cl(p[0],-.75,.75),.52,cl(p[2],-.2,.7)],k);w[lft?'gl':'gr']=-.8;w.twist=(lft?.35:-.35)*k;w.side=(lft?-.30:.30)*k;w.hk=16}
    else if(q.joy>.1){w.hr=[-.28,.95+.06*Math.sin(g.t*11),.05];w.gr=.9}
    else if(!me&&behind<14&&g.mode==='chase'){w.twist=-.55*(Math.sin(g.t*.9+q.seed)>.1);w.hy=-.65*(Math.sin(g.t*.9+q.seed)>.1);if(behind<7){const c=(g.t*1.7+q.seed)%1;w.hr=[-.30,.42+.35*Math.sin(c*6.28),-.12];w.gr=.9;q.whip=1}}else q.whip=0;
    ride(q,dt,w)}}
/* табунщик объезжает табун, останавливается и смотрит; в руке құрық */
function herdsman(mal,H,r){const q=horseman(mal,'paluan',r,{hat:1,C:[[84,66,50],[62,70,84],[92,52,42]][r()*3|0]});q.H=H;q.f=r()*6.28;q.t=5+r()*8;q.mode='stand';q.d=r()<.5?-1:1;q.pole=1;return q}
function herdStep(q,dt,e,mal){const H=q.H,b=q.b,s=H.s,r=H.r_||(H.r_=rnd_((H.x*91|0)+(H.z*37|0)+5)),R=H.R+(H.near?1.5:4);q.t-=dt;let tx,tz,vm,face=null;
  if(q.wx===undefined){q.wx=H.x+Math.sin(q.f)*R*s;q.wz=H.z+Math.cos(q.f)*R*s}
  if(H.T&&mal.along){ // табун снялся — табунщик идёт следом, сбоку от хвоста
    const T=H.T,p=mal.along(T,T.u-T.back-4,q.al||(q.al={wi:0})),o=q.d*Math.min(4.5,Math.max(0,p[4]-2))*.7*p[5];tx=p[0]-p[3]*o;tz=p[1]+p[2]*o;vm=Math.min(11.5,T.v+2.5);q.mode='go';q.t=2;q.trek=1}
  else{if(q.trek){q.trek=0;q.al=null;q.f=Math.atan2(q.wx-H.x,q.wz-H.z);q.mode='stand';q.t=6+r()*8}
    if(q.mode==='stand'){if(q.t<0){q.mode='go';q.d=r()<.5?-1:1;q.t=(9+r()*14)/(q.fast=r()<.3?2.4:1)}}else if(q.t<0){q.mode='stand';q.t=9+r()*16}
    tx=H.x+Math.sin(q.f)*R*s;tz=H.z+Math.cos(q.f)*R*s;const d0=Math.hypot(tx-q.wx,tz-q.wz)/s;vm=q.mode==='go'?(q.fast>1?2.9:1.35)+Math.min(6,Math.max(0,d0-5)*.6):Math.min(7,d0*.7);if(q.mode==='go'&&d0<3.5)q.f+=q.d*(q.fast>1?2.9:1.35)*1.15*dt/R;face=q.f+3.14159+q.d*-.5}
  const X=(tx-q.wx)/s,Z=(tz-q.wz)/s,d=Math.hypot(X,Z);if(d>75){q.wx=tx;q.wz=tz;q.v=0}
  const still=d<.7&&!(H.T&&H.T.v>.5),a=still&&face!==null?face:Math.atan2(X,Z),t=veer(a-b.a),v=still?0:Math.min(vm,.7+d*.9)*Math.max(.25,Math.cos(cl(t,-1.5,1.5)));q.v+=cl(v-q.v,-3*dt,2.2*dt);q.v=Math.max(0,q.v);
  b.v=q.v<.2&&Math.abs(t)>.25&&still?.5:q.v;b.a+=cl(t*3,-2,2)*dt*(q.v>.2?1:.45);b.bend=cl(t,-.5,.5);q.wx+=Math.sin(b.a)*q.v*s*dt;q.wz+=Math.cos(b.a)*q.v*s*dt;stand_(q,q.wx,q.wz,s,b.a);
  const c=veer(Math.atan2(H.x-q.wx,H.z-q.wz)-b.a);ride(q,dt,{hy:cl(c,-1.1,1.1)*(q.v<.3?.9:.55),hr:[-.33,.12,.16],gr:.9})}
// құрық: шест с петлёй, нижний конец у стремени
function pole(q,L){const b=q.b,W=q.p.b.wr;if(!W||!q.D)return;const h=add3(W,nor3(v3(W,q.p.b.O[LAR])),.07),d=nor3([-.10+.03*Math.sin(q.p.t*1.1),1,.20+.10*Math.min(1,b.v/3)]),A=outw(b,add3(h,d,-.95)),B=outw(b,add3(h,d,3.5)),c=[122,92,58],m=outw(b,add3(h,d,2.2)),g=outw(b,add3(add3(h,d,2.75),[-.16,-.12,.12]));L.push({a:A,b:B,r:.020*b.s,r2:.011*b.s,c},{a:B,b:g,r:.007*b.s,c:[70,52,38]},{a:g,b:m,r:.007*b.s,c:[70,52,38]})}
