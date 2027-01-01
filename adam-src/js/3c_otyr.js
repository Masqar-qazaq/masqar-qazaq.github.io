// ---------- сидящие: позу складывает дело, которое дала юрта или очаг (uy.js): наклон, взгляд, куда кисти и что в них ----------
// матрицы 3×3 строками
const mm3=(A,B)=>{const o=[];for(let r=0;r<9;r+=3)for(let c=0;c<3;c++)o.push(A[r]*B[c]+A[r+1]*B[3+c]+A[r+2]*B[6+c]);return o},tt3=A=>[A[0],A[3],A[6],A[1],A[4],A[7],A[2],A[5],A[8]],mv3=(A,v)=>[A[0]*v[0]+A[1]*v[1]+A[2]*v[2],A[3]*v[0]+A[4]*v[1]+A[5]*v[2],A[6]*v[0]+A[7]*v[1]+A[8]*v[2]];
const va=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],vs=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],vk=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],vd=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],vx=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],vl=a=>Math.hypot(a[0],a[1],a[2]),vn_=a=>vk(a,1/(vl(a)||1));
const rt3=(u,a)=>{const[x,y,z]=u,s=Math.sin(a),c=Math.cos(a),C=1-c;return[c+x*x*C,x*y*C-z*s,x*z*C+y*s,y*x*C+z*s,c+y*y*C,y*z*C-x*s,z*x*C-y*s,z*y*C+x*s,c+z*z*C]};
const al3=(a,b)=>{a=vn_(a);b=vn_(b);const v=vx(a,b),c=vd(a,b);if(c<-.9999)return rt3(vn_(vx(a,Math.abs(a[0])<.7?[1,0,0]:[0,1,0])),Math.PI);const k=1/(1+c);return[c+v[0]*v[0]*k,v[0]*v[1]*k-v[2],v[0]*v[2]*k+v[1],v[0]*v[1]*k+v[2],c+v[1]*v[1]*k,v[1]*v[2]*k-v[0],v[0]*v[2]*k-v[1],v[1]*v[2]*k+v[0],c+v[2]*v[2]*k]};
const qu3=m=>{const t=m[0]+m[4]+m[8];let x,y,z,w,s;if(t>0){s=Math.sqrt(t+1)*2;w=s/4;x=(m[7]-m[5])/s;y=(m[2]-m[6])/s;z=(m[3]-m[1])/s}else if(m[0]>m[4]&&m[0]>m[8]){s=Math.sqrt(1+m[0]-m[4]-m[8])*2;w=(m[7]-m[5])/s;x=s/4;y=(m[1]+m[3])/s;z=(m[2]+m[6])/s}else if(m[4]>m[8]){s=Math.sqrt(1+m[4]-m[0]-m[8])*2;w=(m[2]-m[6])/s;x=(m[1]+m[3])/s;y=s/4;z=(m[5]+m[7])/s}else{s=Math.sqrt(1+m[8]-m[0]-m[4])*2;w=(m[3]-m[1])/s;x=(m[2]+m[6])/s;y=(m[5]+m[7])/s;z=s/4}return[x,y,z,w]};
const setq=(P,i,q)=>{for(let k=0;k<4;k++)P.q[i*4+k]=q[k]};
// хват: сгиб пальцев у ладони, дальше, большой палец к ладони, он же вдоль; где у кисти середина хвата (доли пясти вдоль пальцев и от ладони)
const GRIP={none:[.30,.42,.16,.05,.86,.16],soft:[.42,.55,.24,.10,.86,.20],rest:[.16,.30,.06,.02,.86,.14],flat:[.02,.06,-.05,.0,.95,.13],fist:[1.28,1.42,.62,.42,.82,.27],kulak:[1.40,1.62,.70,.47,.78,.26],rod:[1.12,1.30,.55,.34,.84,.27],bowl:[.50,.62,.34,-.22,1.02,.27],pinch:[.72,.72,.58,.22,1.34,.46],cup:[.34,.44,.10,.0,.92,.24],hold:[.78,.88,.46,.18,.92,.30]};
// доли наклона: таз, поясница, грудь; куда ложатся руки без дела (на колени), ладонью вниз
const SIT_={malda:{d:[.30,.38,.32],rest:s=>[s*.232,.205,.205]},tize:{d:[.42,.32,.26],rest:s=>[s*.120,.285,.205]},tik:{d:[.34,.36,.30],rest:s=>[s*.155,.440,.120]}};
const DOWN=[0,-1,0];
// что делает рука: sg=1 левая; нет цели — ложится туда, куда скажет rest
function side_(sg,g,HB,kk,rest){const L=sg>0,o=L?g.oL:g.oR,gr=L?g.gL:g.gR,p=L?g.L:g.R,G_=GRIP[typeof gr==='string'?gr:gr?'rod':p?'none':'rest'],Lf=HB.l,c=va(vk(HB.f,Lf*G_[4]),vk(HB.n,Lf*G_[5])),m=a=>[a[0]*sg,a[1],a[2]];return{sg,G_,o:o||(p?null:{n:DOWN}),f0:m(HB.f),t0:m(HB.t),n0:m(HB.n),c:m(c),at:!p||!!p.at||!!o,p:p||vk(rest(sg),kk),e:(L?g.eL:g.eR)||[sg*.75,-.62,-.22],i:L?5:12}}
const bv_=(v,i)=>[v[i*3],v[i*3+1],v[i*3+2]],gm_=(P,i)=>{const o=i*9;return[P.G[o],P.G[o+1],P.G[o+2],P.G[o+3],P.G[o+4],P.G[o+5],P.G[o+6],P.G[o+7],P.G[o+8]]},om_=(P,i)=>[P.O[i*3],P.O[i*3+1],P.O[i*3+2]];
// плечо поднимается и идёт вперёд вслед за рукой
function sho_(P,v,a,kk){const i=a.i,G2=gm_(P,2),O2=om_(P,2),V=i=>bv_(v,i),S0=va(O2,mv3(G2,vs(V(i+1),V(2)))),q=mv3(tt3(G2),vs(a.p,S0)),up=Math.max(-.04,Math.min(.38,(q[1]+.10*kk)*.95/kk)),fw=Math.max(0,Math.min(.26,(q[2]-.24*kk)*.9/kk)),Rc=mm3(rt3([0,0,1],a.sg*up),rt3([0,1,0],-a.sg*fw)),Gc=mm3(G2,Rc),S=va(va(O2,mv3(G2,vs(V(i),V(2)))),mv3(Gc,vs(V(i+1),V(i))));return{Rc,Gc,S}}
// рука от плеча до кончиков пальцев дотягивается до цели; грудь уже стоит (bones_ сделан)
function reach_(s,P,v,a,kk,dt){const V=i=>bv_(v,i),A=vl(vs(V(7),V(6))),B=vl(vs(V(8),V(7))),{Rc,Gc,S}=sho_(P,v,a,kk),i=a.i,sg=a.sg,ua=mv3(Gc,vs(V(i+2),V(i+1))),la0=vs(V(i+3),V(i+2));let E,H,W=null,d=vn_(vs(a.p,S));
    const ik=h=>{let q=vs(h,S),L=vl(q);const mx=(A+B)*.995,mn=Math.abs(A-B)*1.05+.03*kk;if(L>mx){q=vk(q,mx/L);L=mx}else if(L<mn){q=vk(q,mn/L);L=mn}H=va(S,q);const u=vk(q,1/L),x=(A*A-B*B+L*L)/(2*L),y=Math.sqrt(Math.max(0,A*A-x*x)),w=vn_(vs(a.e,vk(u,vd(a.e,u))));E=va(S,va(vk(u,x),vk(w,y)));d=vn_(vs(H,E))};
    // оси кисти: n — куда ладонь, f — вдоль пальцев, t — сторона большого пальца
    const basis=()=>{const o=a.o;let n,f,t;if(o.t){t=vn_(o.t);if(o.n)n=vn_(vs(o.n,vk(t,vd(o.n,t)))),f=sg>0?vx(t,n):vx(n,t);else{const w=o.f||d;f=vn_(vs(w,vk(t,vd(w,t))));n=sg>0?vx(f,t):vx(t,f)}}else{n=vn_(o.n);const w=o.f||d;f=vn_(vs(w,vk(n,vd(w,n))));t=sg>0?vx(n,f):vx(f,n)}
      const X=[n,f,t],Y=[a.n0,a.f0,a.t0],M=[0,0,0,0,0,0,0,0,0];for(let r=0;r<3;r++)for(let c=0;c<3;c++)for(let j=0;j<3;j++)M[r*3+c]+=X[j][r]*Y[j][c];return M};
    if(a.o){for(let k=0;k<4;k++){W=basis();ik(vs(a.p,mv3(W,a.c)))}}else{ik(a.at?vs(a.p,vk(d,.085*kk)):a.p);if(a.at)for(let k=0;k<2;k++)ik(vs(a.p,vk(d,.085*kk)))}
    let U,F;const lay_=()=>{U=mm3(al3(ua,vs(E,S)),Gc);F=mm3(al3(mv3(U,la0),vs(H,E)),U)};lay_();
    if(!W)W=mm3(rt3(vn_(mv3(F,vx(a.f0,a.n0))),-.10),F);
    // поворот кисти вокруг предплечья делят предплечье и запястье, сгиб запястья — не больше, чем у человека; если запястье упёрлось, рука ещё раз подводит ладонь к цели
    const wrist=last=>{const q=qu3(mm3(W,tt3(F)));let tu=2*Math.atan2(q[0]*d[0]+q[1]*d[1]+q[2]*d[2],q[3]);tu=Math.atan2(Math.sin(tu),Math.cos(tu));F=mm3(rt3(d,tu*.56),F);const T=mm3(rt3(d,tu*.44),F),r=qu3(mm3(W,tt3(T))),w=2*Math.acos(Math.max(-1,Math.min(1,Math.abs(r[3])))),mx=last?1.30:1.15;if(w<=mx)return false;const u=vn_([r[0],r[1],r[2]]),sgn=r[3]<0?-1:1;W=mm3(rt3(u,sgn*mx),T);return true};
    if(wrist(0)&&a.o){ik(vs(a.p,mv3(W,a.c)));lay_();if(wrist(0)){ik(vs(a.p,mv3(W,a.c)));lay_();wrist(1)}}
    setq(P,i,qu3(Rc));setq(P,i+1,qu3(mm3(tt3(Gc),U)));setq(P,i+2,qu3(mm3(tt3(U),F)));setq(P,i+3,qu3(mm3(tt3(F),W)));
    const cu=vn_(vx(a.f0,a.n0)),G_=a.G_,l=L_(s,i,G_,dt);setq(P,i+4,qu3(rt3(cu,l[0])));setq(P,i+5,qu3(rt3(cu,l[1])));setq(P,i+6,qu3(mm3(rt3(vn_(vx(a.t0,a.n0)),l[2]),rt3(cu,l[3]))));
    return{H,E,S,d,W,c0:va(V(i+3),a.c),C:va(H,mv3(W,a.c)),n:mv3(W,a.n0),f:mv3(W,a.f0),t:mv3(W,a.t0)}}
function sit_(s,g,t,dt){const P=s.P,rig=RIG[s.sk],v=rig.v,b=D.body[s.look.body],fl=b.floor,K=SIT_[b.kind],HB=D.hb[s.sk],V=i=>[v[i*3],v[i*3+1],v[i*3+2]],kk=rig.k;
  const br=Math.sin(t*1.55+s.ph0)*.5+.5,lean=g.lean||0,tw=g.twist||0,sd=g.side||0;
  const tor=(ex,et)=>{const L=lean+ex+.008*br,T=tw+et;P.q.fill(0);for(let i=0;i<NB;i++)P.q[i*4+3]=1;P.r[0]=0;P.r[1]=v[1]-fl;P.r[2]=v[2];turn_(P,0,0,0,1,sd*.30);turn_(P,0,1,0,0,L*K.d[0]);turn_(P,0,0,1,0,T*.12);turn_(P,1,0,0,1,sd*.35);turn_(P,1,1,0,0,L*K.d[1]);turn_(P,1,0,1,0,T*.44);turn_(P,2,0,0,1,sd*.35);turn_(P,2,1,0,0,L*K.d[2]-.006*br);turn_(P,2,0,1,0,T*.44);
    const hy=(g.hy||0)-et*.7,hp=(g.hp||0)-ex*.6,hr=g.hr||0;turn_(P,3,0,0,1,hr*.4);turn_(P,3,1,0,0,hp*.38);turn_(P,3,0,1,0,hy*.40);turn_(P,4,0,0,1,hr*.6);turn_(P,4,1,0,0,hp*.62);turn_(P,4,0,1,0,hy*.60);bones_(v,P,s.M,0)};
  const A_=[side_(1,g,HB,kk,K.rest),side_(-1,g,HB,kk,K.rest)],A=vl(vs(V(7),V(6))),B=vl(vs(V(8),V(7))),sho=a=>sho_(P,v,a,kk);
  // не дотянуться — наклоняемся и доворачиваем плечо
  let ex=0,et=0;tor(0,0);for(let k=0;k<4;k++){let n=0,y=0;for(const a of A_){const{S}=sho(a),L=vl(vs(a.p,S))-(A+B+(a.at?HB.l*.7:0))*.965;if(L>0){n=Math.max(n,L);y-=a.sg*L}}if(n<.003)break;ex=Math.min(.62,ex+n*1.35/kk);et=Math.max(-.5,Math.min(.5,et+y*1.1/kk));tor(ex,et)}
  const f=dt>0?1-Math.exp(-dt*7):1;s.ex=(s.ex??ex)+(ex-(s.ex??ex))*f;s.et=(s.et??et)+(et-(s.et??et))*f;tor(s.ex,s.et);
  const R_={l:reach_(s,P,v,A_[0],kk,dt),r:reach_(s,P,v,A_[1],kk,dt)};
  bones_(v,P,s.M,0);return R_}
// пальцы смыкаются не рывком
function L_(s,i,G_,dt){const k='g'+i,a=s[k]??=G_.slice(0,4),f=dt>0?1-Math.exp(-dt*9):1;for(let j=0;j<4;j++)a[j]+=(G_[j]-a[j])*f;return a}
// кто есть кто в юрте: тело, лица, уборы. Цвета даёт юрта
const OTYR={er:{as:0,body:'er_s',heads:['er','jigit','keng','uzyn','myqty','jas'],head0:'er',hand:'m'},qart:{as:2,body:'qart_s',heads:['ata','ata2'],head0:'ata',hand:'o'},kelin:{as:1,body:'ayel_s',heads:['ana','kelin','zha','kelin'],head0:'kelin',hand:'f'},kelin2:{as:1,body:'ayel_t',heads:['kelin','zha','ana'],head0:'kelin',hand:'f'},aje:{as:1,body:'ayel_s',heads:['aje'],head0:'aje',hand:'o'},qyz:{as:4,body:'qyz_s',heads:['qyz'],head0:'qyz',hand:'f'},bala:{as:3,body:'bala_s',heads:['ul'],head0:'ul',hand:'f'},er_t:{stand:1,as:0,body:'er',heads:['er','jigit','keng','uzyn','myqty','jas'],head0:'er',hand:'m'},ana_t:{stand:1,as:1,body:'ayel',heads:['zha','ana','kelin'],head0:'kelin',hand:'f'},aje_t:{stand:1,as:1,body:'ayel',heads:['aje'],head0:'aje',hand:'o'},qart_t:{stand:1,as:2,body:'qart',heads:['ata','ata2'],head0:'ata',hand:'o'},bala_t:{stand:1,as:3,body:'bala',heads:['ul'],head0:'ul',hand:'f'},qyz_t:{stand:1,as:4,body:'qyzbala',heads:['qyz'],head0:'qyz',hand:'f'},
sabi:{baby:1,as:3,body:'sabi',heads:['sabi'],head0:'sabi',hand:'f'}};
