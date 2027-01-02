// стадо: поляна в ауле или степь за крайними юртами. Место зверя — в метрах от середины стада, s — сколько единиц сайта в метре
const veer_=a=>a-Math.round(a/6.28318)*6.28318,so=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)},rnd_=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const FR={},frameOf=(k,t)=>FR[k+t]??=frame_(k,t);
// жеребёнок растёт с весны до зимы: доли тела посередине между құлын и тай
function grown(b,g){b.big=g;const A=frameOf(b.kind,b.kind==='camel'?'calf':'foal'),B=frameOf(b.kind,b.kind==='camel'?'calf':'tai');if(b.kind==='camel'){const S=new Float32Array(A.S.length),k=g*.45;for(let i=0;i<S.length;i++)S[i]=A.S[i]+(1-A.S[i])*k;b.F={S,lift:A.lift+(1-A.lift)*k,L:A.L+(1-A.L)*k};b.size=.60+.40*k;return}const S=new Float32Array(A.S.length);for(let i=0;i<S.length;i++)S[i]=A.S[i]+(B.S[i]-A.S[i])*g;b.F={S,lift:A.lift+(B.lift-A.lift)*g,L:A.L+(B.L-A.L)*g};b.size=.62+.2*g}
function beast(r,kind,type,o={}){const horse=kind==='horse',L=horse?COATS:WOOL,c=L[o.coat??(horse?[0,0,1,2,2,3,4,5,7,7,8,9,10,11,12,6][r()*16|0]:[0,0,1,2,1,3][r()*6|0])],j=()=>.92+r()*.16,b={kind,type,X:0,Z:0,a:r()*6.28,v:0,mode:'graze',wait:r()*5,g:1,gk:r()*3|0,ph:r(),ig:r(),w:[0,0],yaw:0,nod:0,see:0,ear:0,lie:0,pw:0,pu:0,seed:r(),gaze:0,alarm:0,M:new Float32Array(COLS*4),due:0,coat:c[0],tint:c[1].map(v=>Math.min(255,v*j())),hair:c[2].map(v=>Math.min(255,v*j())),side:r()<.5?-1:1,size:type==='stallion'||type==='bull'?1.05:.96+r()*.08,...o};if(o.coat!==undefined)b.coat=o.coat%8===7?c[0]:o.coat%8;if(type==='foal'||type==='calf')grown(b,o.big??0);else{const F=frameOf(kind,type);b.F=F}return b}
function herd(kind,x,z,R,s,n,seed,o={}){const r=rnd_(seed),H={kind,x,z,R,s,r,B:[],t:r()*50,seen:0,px:0,flee:0,wild:kind==='horse'&&n>4&&R>14?1:0,...o},spots=[],put=(b,near)=>{let X=0,Z=0;for(let k=0;k<60;k++){const a=r()*6.28,d=near?1.6+r()*1.2:Math.sqrt(r())*(RM(H)-1.5);X=(near?near.X:0)+Math.sin(a)*d;Z=(near?near.Z:0)+Math.cos(a)*d;if(X*X+Z*Z<(RM(H)-.8)*(RM(H)-.8)&&!spots.some(q=>Math.hypot(q[0]-X,q[1]-Z)<(near?1.5:3.0-k*.03)))break}spots.push([X,Z]);b.X=X;b.Z=Z;H.B.push(b);return b};
  if(kind==='horse'){put(beast(r,kind,'stallion',H.wild?{coat:[9,0,2,9][r()*4|0]}:{}));const m=[];for(let i=1;i<n;i++){const b=put(beast(r,kind,'mare'));m.push(b)}const k=Math.round(n*(o.foals??.45));for(let i=0;i<k&&i<m.length;i++)m[i].kid=put(beast(r,kind,'foal',{mom:m[i],big:o.big??0}),m[i]);
    // чужие айғыры держатся по краю
    if(H.wild)for(let i=0;i<(o.rivals??1);i++){const b=beast(r,kind,'stallion',{rival:1,coat:[[10,4],[7,11],[5,10]][r()*3|0][i&1]}),a=(o.ra??r()*6.28)+i*(.9+r()*.5);b.X=Math.sin(a)*R*.93;b.Z=Math.cos(a)*R*.93;H.B.push(b)}}
  else{put(beast(r,kind,'bull'));const m=[];for(let i=1;i<n;i++){const b=put(beast(r,kind,'cow'));m.push(b);if(r()<.4){b.mode='lie';b.lie=1;b.wait=10+r()*40;b.g=0}}for(let i=0;i<Math.round(n*.3)&&i<m.length;i++)m[i].kid=put(beast(r,kind,'calf',{mom:m[i],big:o.big??0}),m[i])}
  return H}
const GAIT={horse:{walk:1.0,trot:2.7,run:5.4},camel:{walk:1.0,trot:3.2,run:3.4}};
const go=(b,X,Z,v,mode='walk')=>{b.to=[X,Z];b.v1=v;b.mode=mode;b.stuck=0};
const ahead=(b,d,turn)=>{const a=b.a+turn;return[b.X+Math.sin(a)*d,b.Z+Math.cos(a)*d]};
// что делать дальше
function decide(H,b,e){const r=H.r,G=GAIT[b.kind],young=b.type==='foal'||b.type==='calf',R=RM(H)-1.2;b.to=null;b.fast=0;
  if(b.rival){const q=r(),a=Math.atan2(b.X,b.Z)+(r()-.5)*.9,d=H.R*(.88+r()*.08);b.lr=0;b.see1=0;if(q<.42)return go(b,Math.sin(a)*d,Math.cos(a)*d,G.walk*(.9+r()*.3));if(q<.62){b.mode='look';b.wait=2.5+r()*4;b.gaze=(r()-.5);return}b.mode='graze';b.wait=4+r()*8;b.gk=r()*3|0;return}
  if(young){const m=b.mom,d=Math.hypot(m.X-b.X,m.Z-b.Z);if(d>7||m.v>1.6&&d>3){const a=m.a+b.side*1.57;return go(b,m.X+Math.sin(a)*1.7,m.Z+Math.cos(a)*1.7,d>9?G.run*.8:d>5?G.trot*.9:G.walk*1.15)}
    const q=r();if(b.big<.7&&q<.24&&!m.to&&m.mode!=='lie'&&!m.held){b.mode='suck';m.held=b;b.wait=9+r()*9;b.near=0;return}
    if(q<.44&&b.kind==='horse'&&!e.calm){b.mode='play';b.laps=4+(r()*5|0);const a=r()*6.28;b.pa=a;b.pw_=r()<.5?-1:1;const pr_=8+r()*7,x=m.X+Math.sin(a)*pr_,z=m.Z+Math.cos(a)*pr_;go(b,x,z,G.run*(.72+r()*.25),'play');for(const o of H.B)if(o!==b&&o.type==='foal'&&o.mode!=='play'&&o.mode!=='suck'&&r()<.45){o.laps=b.laps;o.pa=a+.4;o.pw_=b.pw_;go(o,x+1.4,z+1.1,G.run*(.72+r()*.2),'play')}return}
    if(q<.72){b.mode='look';b.wait=3+r()*6;return}if(q<.86){const[x,z]=ahead(b,1.2+r()*2.5,(r()-.5)*1.6);return go(b,x,z,G.walk*.9)}b.mode='graze';b.wait=3+r()*6;b.gk=r()*3|0;return}
  if(b.held)return void(b.mode='graze',b.wait=2+r()*3);
  if(b.type==='stallion'&&H.wild&&H.wars&&!H.war&&!e.calm&&r()<.13&&herdIn(H,b,1+(r()*2|0)))return;
  if(b.type==='stallion'&&r()<.16&&!e.calm){b.mode='guard';b.laps=5+(r()*3|0);b.pa=Math.atan2(b.X,b.Z);b.pw_=r()<.5?-1:1;return go(b,Math.sin(b.pa)*R*.92,Math.cos(b.pa)*R*.92,G.trot,'guard')}
  const q=r();if(b.kind==='camel'&&(b.mode==='graze'||b.mode==='look')&&q<(e.cold?.12:.08)){b.mode='lie';b.wait=35+r()*70;return}
  if(e.cold&&b.kind==='horse'&&b.mode!=='paw'&&q<.42){b.mode='paw';b.wait=2.6+r()*3.2;b.pu=0;return}
  if(q<.50){const[x,z]=ahead(b,.5+r()*1.1,(r()-.5)*.9);if(x*x+z*z<R*R){b.mode='step';b.to=[x,z];b.v1=.42+r()*.15;b.stuck=0;return}}
  if(q<.66){b.mode='look';b.wait=2+r()*4.5;b.gaze=(r()-.5)*1.7;return}
  if(q<.80||Math.hypot(b.X,b.Z)>R){const a=r()*6.28,d=Math.sqrt(r())*R*.9;const x=Math.sin(a)*d,z=Math.cos(a)*d,D=Math.hypot(x-b.X,z-b.Z),k=Math.min(1,(8+r()*16)/D);return go(b,b.X+(x-b.X)*k,b.Z+(z-b.Z)*k,G.walk*(.85+r()*.3))}
  b.mode='graze';b.wait=4+r()*9;b.gk=r()*3|0}
// кто-то подлетел слишком близко — всё стадо отбегает и оборачивается
function scare(H,X,Z){H.flee=6;const r=H.r,G=GAIT[H.kind];if(H.war)peace(H);if(H.T){H.T.run=Math.max(H.T.run,ZHUR[H.kind].run*(H.kind==='camel'?1:1.15));H.T.t=Math.max(H.T.t,H.T.t1+3);for(const b of H.B)b.wait=Math.min(b.wait,.2);return}if(WAY&&H.R0){const l=Math.hypot(X,Z)||1,to=whither(H,[-X/l,-Z/l]);if(to&&trek(H,to,{now:1}))return}for(const b of H.B){b.pin=0;b.act=null;b.drv=0;b.ward=null;b.snk1=b.mad1=b.proud1=0;const x=b.X-X,z=b.Z-Z,d=Math.hypot(x,z)||1;if(d>13&&b.type!=='foal')continue;const a=Math.atan2(x,z)+(r()-.5)*.7,q=7+r()*5;let nx=b.X+Math.sin(a)*q,nz=b.Z+Math.cos(a)*q;const l=Math.hypot(nx,nz),R=H.R-1;if(l>R){const s=Math.sign(x*nz-z*nx)||1,w=Math.atan2(nx,nz)+s*(l-R)/R;nx=Math.sin(w)*R*.95;nz=Math.cos(w)*R*.95}if(b.mom?.held===b)b.mom.held=null;if(b.held)b.held=null;b.lie1=0;go(b,nx,nz,G.run*(.7+.35*r())*(H.kind==='camel'?.7:1),'flee');b.wait=r()*.35}}
function live(H,dt,e){const r=H.r;H.t+=dt;H.flee=Math.max(0,H.flee-dt);const ex=(e.eye[0]-H.x)/H.s,ez=(e.eye[2]-H.z)/H.s,ey=e.eye[1]/H.s; // где квадрокоптер, в метрах стада
  if(e.flies&&H.flee<=0&&ey<4.2&&e.fast){let m=9;for(const b of H.B)m=Math.min(m,Math.hypot(b.X-ex,b.Z-ez)/(b.kind==='camel'?.6:1));if(m<4.2)scare(H,ex,ez)}
  kosh(H,dt,e,1);if(H.wild&&!H.T)aigyr(H,dt,e);let men=null;if(H.T&&e.folk){const q=(H.R+4)*H.s;men=e.folk.filter(p=>p.inn===-1&&Math.abs(p.x-H.x)<q&&Math.abs(p.z-H.z)<q);let s=0,n=0;for(const b of H.B)if(!b.rival&&!b.mom){s+=Math.max(0,b.er||0);n++}H.T.le=s/Math.max(1,n)}
  for(const b of H.B){const G=GAIT[b.kind];if(b.mode==='trek'){stream(H,b,dt,e,men);if(b.v>.05)for(const o of H.B){if(o===b)continue;const X=b.X-o.X,Z=b.Z-o.Z,d=X*X+Z*Z,m=1.02*(b.size+o.size)*.5;if(d<m*m&&d>1e-6){const n=Math.sqrt(d),k=(m-n)/n*.5*Math.min(1,dt*7);b.X+=X*k;b.Z+=Z*k}}motion(H,b,dt,e,(e.eye[0]-H.x)/H.s,ey,(e.eye[2]-H.z)/H.s);continue}if(b.pin){b.v=b.pv||0;motion(H,b,dt,e,ex,ey,ez);continue}
    if(b.mode==='flee'&&b.wait>0){b.wait-=dt;b.v*=Math.exp(-dt*5)}
    else if(b.mode==='suck'){const m=b.mom,s=b.side;if(m.held!==b||m.v>.2){b.mode='look';b.wait=1}else{const w=m.a+Math.PI+s*.42,S_=Math.sin(m.a),C=Math.cos(m.a),k=b.size,X=m.X+S_*.10+C*s*(.52+.12*k),Z=m.Z+C*.10-S_*s*(.52+.12*k),dx=X-b.X,dz=Z-b.Z,d=Math.hypot(dx,dz);if(!b.near){if(d<.16){b.near=1;b.v=0}else{const t=veer_(Math.atan2(dx,dz)-b.a);b.a+=t*(1-Math.exp(-dt*3.5));const v=Math.min(1.1,.25+d*.8)*Math.max(.1,Math.cos(t));b.v+=(v-b.v)*(1-Math.exp(-dt*4));b.X+=Math.sin(b.a)*b.v*dt;b.Z+=Math.cos(b.a)*b.v*dt;if((b.wait-=dt*.4)<0){m.held=null;b.mode='look';b.wait=1}}}
        else{b.v*=Math.exp(-dt*6);const t=veer_(w-b.a);b.a+=t*(1-Math.exp(-dt*2.2));b.X+=dx*(1-Math.exp(-dt*2));b.Z+=dz*(1-Math.exp(-dt*2));if((b.wait-=dt)<0){m.held=null;b.mode='look';b.wait=2+r()*3}}}}
    else if(b.to){const dx=b.to[0]-b.X,dz=b.to[1]-b.Z,d=Math.hypot(dx,dz),far=b.v1>2;let w=Math.atan2(dx,dz),px=0,pz=0;
      for(const o of H.B){if(o===b||o===b.mom&&d<2.5)continue;const X=b.X-o.X,Z=b.Z-o.Z,q=X*X+Z*Z,m=far?3.0:2.2;if(q<m*m&&q>1e-4){const l=Math.sqrt(q),k=(m-l)/m/l;px+=X*k;pz+=Z*k}}
      const sx=Math.sin(w)+px*1.5,sz=Math.cos(w)+pz*1.5;w=Math.atan2(sx,sz);const t=veer_(w-b.a),rate=b.mode==='step'?.9:far?2.4:1.5;b.a+=Math.max(-rate*dt,Math.min(rate*dt,t*(1-Math.exp(-dt*4))*1.6));
      const last=b.laps>0?1:Math.min(1,.22+d/(far?3.4:.9)),v=b.v1*Math.max(b.mode==='step'?.3:.16,Math.cos(t))*last;b.v+=(v-b.v)*(1-Math.exp(-dt*(far?2.2:2.8)));b.X+=Math.sin(b.a)*b.v*dt;b.Z+=Math.cos(b.a)*b.v*dt;b.stuck+=dt;
      if(d<(far?1.3:.28)||b.stuck>(far?6:14)){if(b.laps>0){b.laps--;b.stuck=0;const c=b.mode==='play'?b.mom:{X:0,Z:0},R=b.mode==='play'?8+r()*10:b.lr||(H.wild?H.R*.70:(H.R-1.2)*.92);b.pa+=b.pw_*(b.mode==='play'?.45+r()*.45:b.lr?.42:.75);if(!b.lr&&r()<.12)b.pw_*=-1;let x=c.X+Math.sin(b.pa)*R,z=c.Z+Math.cos(b.pa)*R;const l=Math.hypot(x,z),m=H.R-.8;if(l>m){x*=m/l;z*=m/l}b.to=[x,z]}
        else{b.to=null;const was=b.mode;b.mode=was==='step'?'graze':was==='dare'||was==='snake'?was:was==='flee'||was==='guard'||was==='play'||was==='run'||was==='chase'||was==='sneak'?'look':r()<.75?'graze':'look';b.wait=was==='flee'?3+r()*4:was==='step'?2.5+r()*6:2+r()*6;b.gaze=(r()-.5);if(was!=='step')b.gk=r()*3|0;else b.gk=b.gk===1?2:1}}}
    else{b.v*=Math.exp(-dt*5);if(b.v<.02)b.v=0;if((b.wait-=dt)<0&&!(b.mode==='lie'&&b.lie<1))decide(H,b,e)}
    // тело не проходит сквозь тело: у каждого два круга, грудь и круп
    if(b.v>.05||b.mode==='flee')for(const o of H.B){if(o===b||b.mode==='suck'&&o===b.mom)continue;const X=b.X-o.X,Z=b.Z-o.Z;if(X*X+Z*Z>7)continue;const p=.52*b.size,q=(o.lie>.5?.8:.52)*o.size,m=.42*(b.size+o.size);for(const i of[1,-1])for(const j of[1,-1]){const x=X+Math.sin(b.a)*p*i-Math.sin(o.a)*q*j,z=Z+Math.cos(b.a)*p*i-Math.cos(o.a)*q*j,d=Math.hypot(x,z);if(d<m&&d>1e-3){const k=(m-d)/d*.5*Math.min(1,dt*(b.v>2?26:9));b.X+=x*k;b.Z+=z*k}}}
    const l=Math.hypot(b.X,b.Z);if(b.out){if(l<H.R-1)b.out=0}else if(l>H.R){b.X*=H.R/l;b.Z*=H.R/l}
    motion(H,b,dt,e,ex,ey,ez)}}
// плавные величины, из которых складывается поза
function motion(H,b,dt,e,ex,ey,ez){const k=b.size,v=b.v/Math.sqrt(k),K=x=>1-Math.exp(-dt*x),camel=b.kind==='camel',C=KIND[b.kind].rig,sp=C.speed,young=b.type==='foal'||b.type==='calf';
  const trot=so((v-1.45)/.55)*(camel?1:1-so((v-3.3)/.7)),run=camel?0:so((v-3.3)/.7);b.w[0]+=(trot-b.w[0])*K(6);b.w[1]+=(run-b.w[1])*K(6);b.m=so(v/(b.mode==='step'?.30:.42));
  const cyc=(1-b.w[0]-b.w[1])*sp.walk*C.clips.walk.T+b.w[0]*sp.trot*C.clips.trot.T+b.w[1]*(sp.gallop||1)*(1.28+.34*so((v-5)/5))*(C.clips.gallop?.T||1);b.ph=(b.ph+b.v*dt/(cyc*b.F.lift))%1;b.ig=(b.ig+dt/(camel?3.4:3.6)/(1+.3*b.seed))%1;
  for(const[q,w,k_]of[['mad','mad1',5],['snk','snk1',4],['prd','proud1',4]])b[q]=(b[q]||0)+((b[w]||0)-(b[q]||0))*K(k_);
  if(b.act){b.au+=dt/b.aT;const u=b.au;b.aw=u<=0?0:Math.min(1,u*b.aT/.16)*Math.min(1,Math.max(0,1-u)*b.aT/.18);if(H.px>12){const land=b.act==='rear'?.80:b.act==='box'?.74:b.act==='dash'?.70:.28;if(!b.hit&&u>land){b.hit=1;const S_=Math.sin(b.a),c=Math.cos(b.a),f=b.act==='kick'?-.9:.62;shang(H.x+(b.X+S_*f)*H.s,H.z+(b.Z+c*f)*H.s,H.s,S_*.5,c*.5,b.act==='kick'?4:8,e);if(e.puff)e.puff(H.x+(b.X+S_*f)*H.s,.05*H.s,H.z+(b.Z+c*f)*H.s,H.s,S_*.6*H.s,c*.6*H.s,b.act==='kick'?6:10)}}if(u>=1){b.act=null;b.aw=0}}else b.aw=0;
  if(b.stamp>0)b.stamp-=dt;
  // вскачь — пыль
  if(b.v>3.6&&!camel&&H.px>9){b.du=(b.du||0)+dt*b.v*(e.cold?.9:.8)*k;while(b.du>1){b.du-=1;const S_=Math.sin(b.a),c=Math.cos(b.a),f=-.75*k;shang(H.x+(b.X+S_*f)*H.s,H.z+(b.Z+c*f)*H.s,H.s,-S_*b.v*.1,-c*b.v*.1,1,e,k)}}
  const calmly=b.mode==='graze'||b.mode==='step',g=calmly?1:b.mode==='suck'&&b.near?.46:b.mode==='walk'?.30:b.mode==='paw'?0:0;b.g+=((young&&calmly&&b.big<.5?.0:g)-b.g)*K(b.mode==='flee'?5:calmly?1.5:2.2);
  b.pw+=((b.mode==='paw'||b.stamp>.2?1:0)-b.pw)*K(b.stamp>0?5:3);if(b.mode==='paw'||b.pw>.05){const was=b.pu;b.pu=(b.pu+dt/.95*(b.mode==='paw'?1:.5))%1;if((e.puff||b.stamp>0)&&(b.mode==='paw'||b.stamp>0)&&b.pw>.7&&was<.64&&b.pu>=.64&&H.px>20){const S_=Math.sin(b.a),c=Math.cos(b.a),X=b.X+S_*.66*k+c*.13,Z=b.Z+c*.66*k-S_*.13;if(!e.puff||b.stamp>0)shang(H.x+X*H.s,H.z+Z*H.s,H.s,-S_*1.2,-c*1.2,3,e,.7);if(e.puff)e.puff(H.x+X*H.s,.05*H.s,H.z+Z*H.s,H.s,-S_*1.5*H.s,-c*1.5*H.s,7)}}
  if(camel){const down=b.mode==='lie';b.lie=Math.max(0,Math.min(1,b.lie+(down?dt/3:-dt/2.7)))}
  // смотрят на того, кто пролетает рядом; уши — вперёд
  const dx=ex-b.X,dz=ez-b.Z,D=Math.hypot(dx,dz);let yaw=0,nod=0,see=0;if(D<(b.mode==='graze'&&b.g>.6?7.5:15)&&ey<9&&b.mode!=='suck'&&b.mode!=='play'&&!b.pin&&!b.snk1&&b.mode!=='dare'&&b.mode!=='chase'&&b.mode!=='run'&&(b.mode!=='trek'||b.v<2)){const t=veer_(Math.atan2(dx,dz)-b.a);if(Math.abs(t)<2.1){yaw=Math.max(-1.25,Math.min(1.25,t));nod=Math.max(-.3,Math.min(.35,(ey-1.6*k)/Math.max(2,D)));see=1;if(b.mode==='graze'&&D<7.5&&b.wait>.1&&H.r()<dt*.9){b.mode='look';b.wait=2.5+H.r()*3}}}else if(b.mode==='look')yaw=(b.gaze||0)*Math.sin(H.t*.4+b.seed*9);else if(b.mode==='ride'){yaw=b.bend||0;nod=b.nod1||0;see=.5}if(b.mode==='suck'&&b.near)yaw=-b.side*.75;if(b.snk1)yaw=.42*Math.sin(H.t*5.2);
  // на драку оборачивается весь косяк
  const W=H.war;if(W&&!b.pin&&!b.to&&W.M&&W.st!=='rout'&&b.g<.5&&!b.kid_){const t=veer_(Math.atan2(W.M[0]-b.X,W.M[1]-b.Z)-b.a);if(Math.abs(t)<2.0&&Math.hypot(W.M[0]-b.X,W.M[1]-b.Z)<18){yaw=Math.max(-1.2,Math.min(1.2,t));see=.8}}
  b.yaw+=(yaw-b.yaw)*K(2.4);b.nod+=(nod-b.nod)*K(2.4);b.see+=(see-b.see)*K(2)}
function pose_(H,b,e){const K=KIND[b.kind],g=K.rig,c=g.clips,P=K.P,camel=b.kind==='camel',m=b.m||0,G=so(b.g)*(1-(b.w[0]+b.w[1])),pw=so(b.pw),lie=b.lie,w1=(1-b.w[0]-b.w[1])*m,w2=b.w[0]*m,w3=b.w[1]*m,t=H.t+b.seed*70,idle=b.seed<.5?c.idle:c.idle2,still=(1-m)*(1-pw);clear_(P);
  const gz=camel?(b.seed<.35?c.browse:c.graze):b.gk===1?c.grazeL:b.gk===2?c.grazeR:c.graze,L_=lie>0?so(lie*6):0;
  const bodyI=still*(1-G)*(1-L_),bodyG=still*G*(1-L_),headI=(1-G)*(1-pw)*(1-m)*(1-L_),headG=G*(1-pw)*(1-L_);
  mix_(P,idle,b.ig,bodyI,K.body);mix_(P,idle,b.ig,headI,K.neck);if(bodyG>0||headG>0){mix_(P,gz,0,bodyG,K.body);mix_(P,gz,0,headG,K.neck)}
  for(const[k,w]of[['walk',w1],['trot',w2],['gallop',w3]])if(w>.001&&c[k]){mix_(P,c[k],b.ph,w*(1-L_),K.body);mix_(P,c[k],b.ph,w*(1-G)*(1-L_),K.neck)}
  if(pw>0)mix_(P,c.paw,b.pu,pw*(1-m));if(L_>0)mix_(P,c.down,so(lie)*(c.down.n-1.001)/c.down.n,L_);
  const aw=b.aw||0,rr_=b.act==='rear'?aw*so((b.au-.10)/.2)*so((.82-b.au)/.2):0;if(aw>0&&c[b.act]){const q=P.q,w=1-aw,C_=c[b.act];for(let i=0;i<q.length;i++)q[i]*=w;for(let i=0;i<3;i++)P.r[i]*=w;mix_(P,C_,Math.min(.999,Math.max(0,b.au))*(C_.n-1.001)/C_.n,aw)}
  b.sz=aw>0&&b.act!=='kick'?Math.min(0,P.r[2]+.05)*.9:0;
  unit_(P);const ch=K.chain,n=ch.length,up=1-G;
  if(rr_>0){const j=Math.sin(b.au*30+b.seed*9);bend(P,ch[0],0,.20*rr_);bend(P,ch[1],0,.12*rr_);bend(P,ch[3],0,(.42+.10*j)*rr_);bend(P,ch[0],1,.16*rr_*b.side);const A=g.id.Arm_L,B=g.id.Arm_R;bend(P,A,0,-.45*rr_*Math.max(0,j));bend(P,B,0,-.45*rr_*Math.max(0,-j))} // на дыбах: голова к сопернику, передние бьют по очереди
  // степная лошадь держит шею ниже парадной; настороже — выше
  if(!camel){const low=(.24-.22*b.see-.30*w3-(b.mode==='guard'?.24:0)-(b.type==='stallion'?.08:0))*up*(1-pw)*(1-aw);bend(P,ch[0],0,low);bend(P,ch[1],0,low*.6);bend(P,ch[3],0,-low*.9);if(w3>.2)bend(P,ch[3],0,-.18*w3);
    // заворачивает — шея к земле и вытянута; перед дракой выгнута дугой; гонит — вперёд, уши прижаты
    const sn=(b.snk||0)*(1-aw),pr=(b.prd||0)*(1-aw)*(1-w3*.6),ch_=(b.mode==='chase'?1:0)*(b.mad||0)*(1-aw);if(sn>.01){bend(P,ch[0],0,.66*sn);bend(P,ch[1],0,.30*sn);bend(P,ch[2],0,.05*sn);bend(P,ch[3],0,-.62*sn)}if(pr>.01){bend(P,ch[0],0,-.30*pr);bend(P,ch[1],0,-.10*pr);bend(P,ch[2],0,.20*pr);bend(P,ch[3],0,.46*pr)}if(ch_>.01){bend(P,ch[0],0,.30*ch_);bend(P,ch[3],0,-.34*ch_)}}
  else if(lie>.5){const u=so(lie*2-1)*(1-.5*so(Math.sin(t*.05)*2-1));bend(P,ch[0],0,-.34*u);bend(P,ch[1],0,-.18*u);bend(P,ch[3],0,.34*u)}
  const y=b.yaw*(1-.75*G)*(1-pw),pt=-b.nod*b.see*up;const sh=[.24,.24,.20,.32];for(let i=0;i<n;i++){if(y)bend(P,ch[i],1,y*sh[i]);if(pt)bend(P,ch[i],0,pt*sh[i])}
  if(G>.3&&m<.6){const s=Math.sin(t*.55)*Math.sin(t*.23+2),q=Math.sin(t*7.3)*so(Math.sin(t*.9)*3);bend(P,ch[0],1,.13*s*G);bend(P,ch[2],1,.10*s*G);bend(P,ch[3],0,.035*q*G);bend(P,ch[1],0,.02*Math.sin(t*.8)*G)}
  if(b.mode==='suck'&&b.near){bend(P,ch[3],0,-.55);bend(P,ch[1],0,.05*Math.sin(t*6))}
  if(camel){const j=g.id.Bot_Jaw_1,cud=.5+.5*so(Math.sin(t*.21)*4);P.q[j*4]=P.q[j*4+1]=P.q[j*4+2]=0;P.q[j*4+3]=1;bend(P,j,0,.030*cud*(1+Math.sin(t*5.2)));bend(P,j,1,.040*cud*Math.sin(t*2.6))}
  else{const E=K.ears;for(let i=0;i<2;i++){const f=so(Math.sin(t*(.9+i*.37)+i*3)*6-5);bend(P,E[i],0,(.28*b.see-.75*w3-.10+.35*f*(1-b.see))*(1-Math.min(1,(b.mad||0)+(b.snk||0)))-1.05*Math.min(1,(b.mad||0)+(b.snk||0)));bend(P,E[i],1,(i?-1:1)*(.45*f+.15))}}
  // хвост: летом отмахивается от мошек, на скаку вытягивается ровнее
  const T=K.tail,fl=(e.cold?.35:1)*so(Math.sin(t*.7+b.seed*5)*3-1.6),sw=.10*Math.sin(t*1.3)+.42*fl*Math.sin(t*4.6);for(let i=0;i<T.length;i++)bend(P,T[i],2,sw*(i<1?.7:.55));if(w3>.01&&!camel){bend(P,T[0],0,-.55*w3);bend(P,T[1],0,-.20*w3)}
  if(b.roll){bend(P,0,2,b.roll);P.r[0]-=1.18*Math.sin(b.roll)}
  bones(g,P,b.F.S,b.F.lift,b.M,0);if(camel)face3_(b,e);else if(JUN.horse)face4_(b,e)}
