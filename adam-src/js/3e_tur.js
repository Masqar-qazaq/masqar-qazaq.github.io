// ---------- стоящий человек в юрте и у обряда: шагает записанным шагом, а руки заняты делом — ведёт малыша, бросает шашу, хлопает ----------
const pol_=(P,rig)=>{const f=(i,y,z)=>{spot_(P,i,rig.v,rig.v[i*3],y,rig.v[B_.fL*3+2]+z,V3);return V3[1]},k=rig.k;return Math.min(f(B_.fL,0,-.055*k),f(B_.oL,0,.20*k),f(B_.fL,0,.12*k),f(B_.fR,0,-.055*k),f(B_.oR,0,.20*k),f(B_.fR,0,.12*k))};
const Q0_=new Float32Array(NB*4);
function hold_(P,s){const g=s.gg,rig=RIG[s.sk],v=rig.v,kk=rig.k,HB=D.hb[s.sk],dt=s.dt,M=s.M,A=vl(vs(bv_(v,7),bv_(v,6))),B=vl(vs(bv_(v,8),bv_(v,7)));Q0_.set(P.q);const r1=P.r[1];
  const arms=[];for(const sg of[1,-1]){const L=sg>0;if(L?g.L:g.R)arms.push([side_(sg,g,HB,kk,WEE.rest),(L?g.wL:g.wR)??1])}
  const tor=(ex,es)=>{P.q.set(Q0_);P.r[1]=r1;const l=(g.lean||0)+ex,S=(g.side||0)+es,T=g.twist||0;turn_(P,1,0,0,1,S*.5);turn_(P,1,1,0,0,l*.50);turn_(P,1,0,1,0,T*.5);turn_(P,2,0,0,1,S*.5);turn_(P,2,1,0,0,l*.50);turn_(P,2,0,1,0,T*.5);turn_(P,3,1,0,0,-l*.30);turn_(P,3,0,0,1,-S*.5);bones_(v,P,M,0);const up=pol_(P,rig);P.r[1]-=up;for(let i=0;i<NB;i++){P.O[i*3+1]-=up;M[i*12+7]-=up}};
  // не дотянуться — наклоняется вперёд и к той руке
  let ex=0,es=0;tor(0,0);for(let k=0;k<5;k++){let n=0,y=0;for(const[a,w]of arms){const{S}=sho_(P,v,a,kk),L=(vl(vs(a.p,S))-(A+B+(a.at?HB.l*.7:0))*.97)*w;if(L>0){n=Math.max(n,L);y-=a.sg*L}}if(n<.004)break;ex=Math.min(.95,ex+n*1.25/kk);es=Math.max(-.28,Math.min(.28,es+y*.55/kk));tor(ex,es)}
  const f=dt>0?1-Math.exp(-dt*6):1;s.ex=(s.ex??ex)+(ex-(s.ex??ex))*f;s.et=(s.et??es)+(es-(s.et??es))*f;tor(s.ex,s.et);
  for(const[a,w]of arms){const i=a.i,o=P.q.slice(i*4,(i+7)*4);reach_(s,P,v,a,kk,dt);if(w<1)for(let j=0;j<7;j++){const Q=[P.q[(i+j)*4],P.q[(i+j)*4+1],P.q[(i+j)*4+2],P.q[(i+j)*4+3]];for(let k=0;k<4;k++)P.q[(i+j)*4+k]=o[j*4+k];lerpq(P,i+j,Q,w)}}}
// где кисти после позы — одинаково для малыша и стоящих
const kist_=(P,HB,l=.92,h=.27)=>{const R={};for(const[n,i,sg]of[['l',8,1],['r',15,-1]]){const W=gm_(P,i),H=om_(P,i),E=om_(P,i-1),m=a=>[a[0]*sg,a[1],a[2]],c=m(va(vk(HB.f,HB.l*l),vk(HB.n,HB.l*h)));R[n]={H,E,W,d:vn_(vs(H,E)),C:va(H,mv3(W,c)),n:mv3(W,m(HB.n)),f:mv3(W,m(HB.f)),t:mv3(W,m(HB.t))}}R.f=[om_(P,21),om_(P,25)];return R}; // f — лодыжки
function tur_(q,s,g,t,dt){const k=q.s||1;s.gg=g;s.dt=dt;s.look.hold=hold_;const dx=(q.x-(s.ox??q.x))/k,dz=(q.z-(s.oz??q.z))/k,da=q.ry-(s.oa??q.ry),far=Math.hypot(dx,dz)>.05+2.5*dt||Math.abs(Math.atan2(Math.sin(da),Math.cos(da)))>.15+5*dt;if(far||dt<=0){s.mv[0]=s.mv[1]=s.mv[2]=0;if(s.c&&far)s.c.on=0}else{const c=Math.cos(s.oa??0),n=Math.sin(s.oa??0);s.mv[0]=dx*c-dz*n;s.mv[1]=dx*n+dz*c;s.mv[2]=Math.atan2(Math.sin(da),Math.cos(da))}s.ox=q.x;s.oz=q.z;s.oa=q.ry;
  s.nod=(g.hp||0)*.8;s.a=q.ry;pose_(s,{v:q.v||0,yaw:g.hy||0,bow:0,says:0},{t,sun:[0,1]},Math.min(.1,dt));return kist_(s.P,D.hb[s.sk])}
