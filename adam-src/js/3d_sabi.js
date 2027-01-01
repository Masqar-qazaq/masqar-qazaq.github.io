// ---------- малыш около года: ползает, сидит, стоит, делает первые шаги. Записей движений младенца нет — позы считаем от пола: колени, ладони и ступни стоят там, где стоят ----------
// g: h — где таз, p r w — наклон, крен, поворот таза; sp — спина [вперёд, вбок, вокруг]; look — куда смотрит (в осях малыша); L R oL oR gL gR eL eR — кисти, как у сидящих;
// l r_ — ноги: {k: колено на полу, d: куда голень, td, tu: носок и подъём} или {f: лодыжка, e: куда колено, td, tu}
const AT3=p=>{p.at=1;return p};
const basis3=(f,u)=>{f=vn_(f);u=vn_(vs(u,vk(f,vd(u,f))));const x=vx(u,f);return[x[0],u[0],f[0],x[1],u[1],f[1],x[2],u[2],f[2]]};
function nog_(P,v,i,o){const V=i=>bv_(v,i),G0=gm_(P,0),S=va(om_(P,0),mv3(G0,vs(V(i),V(0)))),d0=vs(V(i+1),V(i)),d1=vs(V(i+2),V(i+1)),A=vl(d0),B=vl(d1);let K,T;
  if(o.k){K=va(S,vk(vn_(vs(o.k,S)),A));T=va(K,vk(vn_(o.d||[0,-.03,-1]),B))}
  else{let q=vs(o.f,S),L=vl(q);const mx=(A+B)*.997;if(L>mx){q=vk(q,mx/L);L=mx}const mn=Math.abs(A-B)+.05;if(L<mn){q=vk(q,mn/L);L=mn}T=va(S,q);const u=vk(q,1/L),x=(A*A-B*B+L*L)/(2*L),y=Math.sqrt(Math.max(0,A*A-x*x)),w=vn_(vs(o.e||[0,0,1],vk(u,vd(o.e||[0,0,1],u))));K=va(S,va(vk(u,x),vk(w,y)))}
  const U=mm3(al3(mv3(G0,d0),vs(K,S)),G0),F=mm3(al3(mv3(U,d1),vs(T,K)),U),f0=vs(V(i+3),V(i+2));f0[1]=0;const W=mm3(basis3(o.td||[0,0,1],o.tu||[0,1,0]),tt3(basis3(f0,[0,1,0])));
  setq(P,i,qu3(mm3(tt3(G0),U)));setq(P,i+1,qu3(mm3(tt3(U),F)));setq(P,i+2,qu3(mm3(tt3(F),W)));if(o.toe)setq(P,i+3,qu3(rt3([1,0,0],o.toe)));return{K,T}}
const WEE={rest:s=>[s*.30,.55,.16]},PB=Pose();
function poza_(s,P,g,t,dt,M){const v=RIG[s.sk].v,kk=RIG[s.sk].k,HB=D.hb[s.sk],sp=g.sp||[0,0,0],V=i=>bv_(v,i);P.q.fill(0);for(let i=0;i<NB;i++)P.q[i*4+3]=1;for(let k=0;k<3;k++)P.r[k]=g.h[k];
  turn_(P,0,0,0,1,g.r||0);turn_(P,0,1,0,0,g.p||0);turn_(P,0,0,1,0,g.w||0);for(const i of[1,2]){turn_(P,i,0,0,1,sp[1]/2);turn_(P,i,1,0,0,sp[0]/2+.008*Math.sin(t*2.3));turn_(P,i,0,1,0,sp[2]/2)}bones_(v,P,M,0);
  // голова: смотрит, куда велено, темя кверху; шея малыша гнётся далеко, но не до предела; поворот делят шея и голова
  const G2=gm_(P,2),N=va(om_(P,2),mv3(G2,vs(V(4),V(2)))),hr=g.hr||0;let q=qu3(mm3(tt3(G2),basis3(g.look?vs(g.look,va(N,[0,.05,0])):g.face||[0,0,1],[hr,1,0])));if(q[3]<0)q=q.map(x=>-x);
  {const f=dt>0?1-Math.exp(-dt*5):1,h=s.hq||q,k=h[0]*q[0]+h[1]*q[1]+h[2]*q[2]+h[3]*q[3]<0?-f:f,m=h.map((x,n)=>x*(1-f)+q[n]*k),l=Math.hypot(...m)||1;q=m.map(x=>x/l);if(q[3]<0)q=q.map(x=>-x);s.hq=q}
  {const a=Math.min(1.38,2*Math.acos(Math.min(1,q[3]))),u=vn_([q[0]+1e-9,q[1],q[2]]),ax=w=>[u[0]*Math.sin(a*w/2),u[1]*Math.sin(a*w/2),u[2]*Math.sin(a*w/2),Math.cos(a*w/2)];setq(P,3,ax(.45));setq(P,4,ax(.55))}
  const a=side_(1,g,HB,kk,WEE.rest),b=side_(-1,g,HB,kk,WEE.rest);if(!g.L){a.p=va(om_(P,2),mv3(G2,[.11,-.02,.10]));a.o=null;a.at=0}if(!g.R){b.p=va(om_(P,2),mv3(G2,[-.11,-.02,.10]));b.o=null;b.at=0}reach_(s,P,v,a,kk,dt);reach_(s,P,v,b,kk,dt);nog_(P,v,19,g.l);nog_(P,v,23,g.r_)}
// g.b и g.bw — вторая поза и её доля: так малыш садится, встаёт, опускается на четвереньки
function sabi_(s,g,t,dt){const v=RIG[s.sk].v,P=s.P,M=s.M,HB=D.hb[s.sk];poza_(s,P,g,t,dt,M);
  if(g.b&&g.bw>0){poza_(s,PB,g.b,t,0,M);const w=g.bw;for(let i=0;i<NB;i++){const o=i*4,Q=[PB.q[o],PB.q[o+1],PB.q[o+2],PB.q[o+3]];lerpq(P,i,Q,w)}for(let k=0;k<3;k++)P.r[k]+=(PB.r[k]-P.r[k])*w}
  bones_(v,P,M,0);return kist_(P,HB)}
// готовые позы в осях малыша (вперёд z, влево x, метры): ползёт, сидит, стоит, шагает. u — шаги, a — размах 0…1
const wee_=(()=>{const fr=x=>{x%=1;return x<0?x+1:x},hm=x=>x*x*(3-2*x),step=(x,be,A)=>{x=fr(x);if(x<be)return[A*(.5-x/be),0];const q=(x-be)/(1-be);return[A*(hm(q)-.5),Math.sin(Math.PI*q)]};
  const mir=o=>{const f=a=>a&&[-a[0],a[1],a[2]];return{k:f(o.k),f:f(o.f),e:f(o.e),d:f(o.d),td:f(o.td),tu:f(o.tu),toe:o.toe}};
  return{STEP:.21,PACE:.20,
  // на четвереньках: левая ладонь идёт с правым коленом; колено чуть отстаёт
  crawl(u,a=1,o={}){const be=.60,A=be*.21*a,s=Math.sin(u*6.2832),c=Math.cos(u*6.2832),rk=o.rock||0,H=(ph,sg)=>{const[z,y]=step(u+ph,be,A);return{p:AT3([sg*(.088+.006*y),.010+.040*y*a,.135+z]),o:{n:[0,-1+.3*y*a,-.25*y*a],f:[-sg*.16,-.25*y*a,1]}}},K=(ph,sg)=>{const[z,y]=step(u+ph,be,A);return{k:[sg*.060,.037+.020*y*a,-.108+z],d:[-sg*.05,-.035+.10*y*a,-1],td:[-sg*.04,-.16,-1],tu:[0,-1,.1]}},l=H(0,1),r=H(.5,-1);
    return{h:[-.009*s*a,.206+.004*Math.abs(c)*a-.006*Math.abs(rk),-.100+.022*rk],p:1.40,r:.045*s*a,w:.07*c*a,sp:[-.10,-.05*s*a,-.09*c*a],L:l.p,R:r.p,oL:l.o,oR:r.o,gL:'flat',gR:'flat',eL:[.55,.15,-.8],eR:[-.55,.15,-.8],l:K(.44,1),r_:K(.94,-1),face:[0,-.12,1]}},
  // сидит, ножки вперёд; руки — как скажут
  sit(o={}){const l={f:[.112,.040,.165],e:[.95,.45,.1],td:[.42,.78,.45],tu:[.1,.45,-.9]},b=o.bounce||0;return{h:[0,.080+b,-.060],p:.06+(o.lean||0)*.5,r:0,w:0,sp:[.10+(o.lean||0),o.side||0,o.twist||0],l,r_:mir(l),face:[0,-.1,1],...o.arms}},
  // стоит, ножки широко; near — ножки вместе (стреножен), st — левая на столько впереди правой: нитку между ними видно и сбоку; lf — переступает, 0…1
  stand(o={}){const n=o.near||0,st=o.st||0,lf=o.lf||0,up=x=>x>0&&x<1?.020*Math.sin(Math.PI*x):0,l={f:[.074-.034*n,.034+up(lf*2),st],e:[.30-.2*n,0,1],td:[.28-.22*n,0,1],tu:[0,1,0]},r_=mir(l),b=o.bend||0;r_.f=[r_.f[0],.034+up(lf*2-1),-st];return{h:[o.x||0,.332-.07*b,-.012*b],p:.05+.16*b,r:-(o.x||0)*1.6,w:0,sp:[-.06+.10*b,(o.x||0)*1.5,0],l,r_,face:[0,-.15,1],...o.arms}},
  // первые шаги: носки врозь, ступня шлёпает целиком, тело качается к опорной ноге
  walk(u,a=1,o={}){const be=.66,A=be*.17*a,s=Math.sin((u-.08)*6.2832),F=(ph,sg)=>{const[z,y]=step(u+ph,be,A);return{f:[sg*(.070+.012*y),.034+.038*y*a,z],e:[sg*.35,.1,1],td:[sg*.30,.10*y-.18*y*(1-y)*0,1],tu:[0,1,-.10*y]}};return{h:[.017*s*a,.328+.005*Math.cos(u*12.566)*a,0],p:.09,r:-.085*s*a,w:.10*Math.cos(u*6.2832)*a,sp:[-.05,.075*s*a,-.07*Math.cos(u*6.2832)*a],l:F(0,1),r_:F(.5,-1),face:[0,-.25,1],...o.arms}}}})();
