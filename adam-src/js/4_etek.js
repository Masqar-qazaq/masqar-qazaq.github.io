// полы халата и подол — десять цепочек по два звена: висят от пояса, отстают на ходу, ложатся на бёдра и голени
function Etek(b){const k=b.etek,n=NC,T=new Float32Array(n*3),M=new Float32Array(n*3),H=new Float32Array(n*3);for(let i=0;i<n;i++){const a=i/n*6.283185,s=Math.sin(a),c=Math.cos(a);for(const[A,j]of[[T,0],[M,1],[H,2]]){A[i*3]=s*k.r[j*n+i];A[i*3+1]=k.y[j];A[i*3+2]=k.cz+c*k.r[j*n+i]}}return{T,M,H,l1:Float32Array.from({length:n},(_,i)=>Math.hypot(M[i*3]-T[i*3],M[i*3+1]-T[i*3+1],M[i*3+2]-T[i*3+2])),l2:Float32Array.from({length:n},(_,i)=>Math.hypot(H[i*3]-M[i*3],H[i*3+1]-M[i*3+1],H[i*3+2]-M[i*3+2]))}}
const L_1=new Float32Array(NC),L_2=new Float32Array(NC),L_3=new Float32Array(NC),KF=new Float32Array(NC),KR=new Float32Array(NC),KY=new Float32Array(NC),V3=[0,0,0],W3=[0,0,0],X3=[0,0,0],Y3=[0,0,0];
// выталкиваем точку из ноги-капсулы
function push_(A,o,p,q,r0,r1){const dx=q[0]-p[0],dy=q[1]-p[1],dz=q[2]-p[2],L=dx*dx+dy*dy+dz*dz,x=A[o]-p[0],y=A[o+1]-p[1],z=A[o+2]-p[2],t=Math.max(0,Math.min(1,(x*dx+y*dy+z*dz)/L)),r=r0+(r1-r0)*t,X=x-dx*t,Y=y-dy*t,Z=z-dz*t,d=X*X+Y*Y+Z*Z;if(d<r*r){const k=r/(Math.sqrt(d)||1e-4);A[o]=p[0]+dx*t+X*k;A[o+1]=p[1]+dy*t+Y*k;A[o+2]=p[2]+dz*t+Z*k}}
// полотно натянуто поверх обеих ног: на высоте точки берём отрезок между ногами и держим её снаружи
const A_1=[0,0,0,0],A_2=[0,0,0,0];
// где нога на высоте y и какой она толщины
function leg_(hp,kn,an,s,y,r0,r1,O,mx){let p=hp[s],q=kn[s],k=0;if(y<kn[s][1]){p=kn[s];q=an[s];k=1}const t=Math.max(0,Math.min(k?mx:1,(p[1]-y)/Math.max(.05,p[1]-q[1])));O[0]=p[0]+(q[0]-p[0])*t;O[2]=p[2]+(q[2]-p[2])*t;O[3]=r0+(r1-r0)*(k?.5+t*.5:t*.5)}
// каждый столбец держим снаружи обеих ног, считая вдоль его собственного направления
function web_(A,o,ux,uz,hp,kn,an,r0,r1,cx,cz,mx){const cu=cx*ux+cz*uz;const y=A[o+1];leg_(hp,kn,an,0,y,r0,r1,A_1,mx);leg_(hp,kn,an,1,y,r0,r1,A_2,mx);const h=cu+Math.max((A_1[0]*ux+A_1[2]*uz-cu)*1.12+A_1[3],(A_2[0]*ux+A_2[2]*uz-cu)*1.12+A_2[3]),d=h-(A[o]*ux+A[o+2]*uz);if(d>0){A[o]+=ux*d;A[o+2]+=uz*d}}
// колено выпирает между звеньями: в этом месте полотно тоже держим снаружи
function knee_(st,o,ux,uz,kn,r,cx,cz){const cu=cx*ux+cz*uz,T=st.T,M=st.M,H=st.H;for(let s=0;s<2;s++){const k=kn[s],y=k[1],h=cu+(k[0]*ux+k[2]*uz-cu)*1.12+r;if(y<M[o+1]){const t=Math.min(1,(M[o+1]-y)/Math.max(.05,M[o+1]-H[o+1])),a=1-t,d=h-((M[o]*a+H[o]*t)*ux+(M[o+2]*a+H[o+2]*t)*uz);if(d>0){const q=d/(a*a+t*t);M[o]+=ux*q*a;M[o+2]+=uz*q*a;H[o]+=ux*q*t;H[o+2]+=uz*q*t}}
    else{const t=Math.max(.5,Math.min(1,(T[o+1]-y)/Math.max(.05,T[o+1]-M[o+1]))),d=h-((T[o]*(1-t)+M[o]*t)*ux+(T[o+2]*(1-t)+M[o+2]*t)*uz);if(d>0){M[o]+=ux*d/t;M[o+2]+=uz*d/t}}}}
// подол до земли обходит носок и пятку
function toe_(A,o,ux,uz,an,to,sc,cx,cz){if(A[o+1]>.20*sc)return;const cu=cx*ux+cz*uz;let h=-9;for(let s=0;s<2;s++)h=Math.max(h,to[s][0]*ux+to[s][2]*uz+.112*sc,(an[s][0]*1.3-to[s][0]*.3)*ux+(an[s][2]*1.3-to[s][2]*.3)*uz+.045*sc);const d=h-(A[o]*ux+A[o+2]*uz);if(d>0){A[o]+=ux*d;A[o+2]+=uz*d}}
const HP_={O:null,G:null};
function hang_(P,k){const g=P.G,u=[g[1],g[4],g[7]],c=Math.max(-1,Math.min(1,u[1])),a=Math.acos(c)*k,l=Math.hypot(u[0],u[2])||1,x=-u[2]/l,z=u[0]/l,C=Math.cos(a),s=Math.sin(a),t=1-C,Q=[C+x*x*t,-z*s,x*z*t,z*s,C,-x*s,x*z*t,x*s,C+z*z*t],O=HP_.O??=new Float32Array(P.O.length),G=HP_.G??=new Float32Array(P.G.length),o=[P.O[0],P.O[1],P.O[2]];for(let i=0;i<O.length;i+=3){const X=P.O[i]-o[0],Y=P.O[i+1]-o[1],Z=P.O[i+2]-o[2];for(let r=0;r<3;r++)O[i+r]=o[r]+Q[r*3]*X+Q[r*3+1]*Y+Q[r*3+2]*Z}for(let r=0;r<3;r++)for(let c=0;c<3;c++)G[r*3+c]=Q[r*3]*g[c]+Q[r*3+1]*g[3+c]+Q[r*3+2]*g[6+c];return{Q,o}}
// в седле: передние полы лежат по бёдрам и свисают за колено, боковые закрывают ногу до голени, сзади полотно переброшено через луку на круп.
// Куда ляжет каждый столбец, считаем от седла, таза и колен — наизнанку полы вывернуться не могут; сверху пружина, отставание и ветер
const SD_M=[,,,[.28,-.08,-.14],[.20,.04,-.32],[0,.11,-.40]],SD_H=[,,,[.40,-.34,-.18],[.315,-.115,-.38],[0,.075,-.56]];
function astride_(st,S,E,P,n,sc,dt,mv,hp,kn,an){const A=S.sad,k_=A.k,O=[P.O[0],P.O[1],P.O[2]],{S:Q,l,u,f}=A,d3=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],ax=(o,x,y,z,k)=>[o[0]+(l[0]*x+u[0]*y+f[0]*z)*k,o[1]+(l[1]*x+u[1]*y+f[1]*z)*k,o[2]+(l[2]*x+u[2]*y+f[2]*z)*k];
  const g=so(((S.spd||0)-2.6)/4.6),t=S.ft=(S.ft||0)+dt,lift=Math.max(0,d3([O[0]-Q[0],O[1]-Q[1],O[2]-Q[2]],u)-.11*k_),L=S.tg??={M:new Float32Array(n*3),H:new Float32Array(n*3)};
  for(let i=0;i<n;i++){const j=Math.min(i,n-i),sg=i<=n/2?1:-1,o=i*3,T=[st.T[o],st.T[o+1],st.T[o+2]],s=sg>0?0:1,h=hp[s],k=kn[s];let m,e;
    if(j===0){m=ax(O,0,-.05,.14,sc);e=ax(O,0,-.07,.18,sc)}
    else if(j<3){const d=[k[0]-h[0],k[1]-h[1],k[2]-h[2]],q=1/Math.hypot(...d),D=d.map(v=>v*q),w=j===1?ax([0,0,0],.12*sg,.5,1,1):ax([0,0,0],sg,0,.35,1),c=d3(w,D),N=w.map((v,r)=>v-D[r]*c),z=.112*sc/Math.hypot(...N),a=j===1?.75:.80;m=h.map((v,r)=>v+d[r]*a+N[r]*z);e=j===1?ax(k,.04*sg,-.20,.12,sc):ax(k,.128*sg,-.21,-.01,sc)}
    else{const a=SD_M[j],b=SD_H[j];m=ax(Q,a[0]*sg,a[1]+lift*.45/k_,a[2],k_);e=ax(Q,b[0]*sg,b[1]+lift*.15/k_,b[2],k_)}
    // сколько полотна есть на самом деле: короткая куртка до колена не достаёт, длинное платье свисает ниже
    const a=m.map((v,r)=>v-T[r]),la=Math.hypot(...a),b=e.map((v,r)=>v-m[r]),lb=Math.hypot(...b),l1=Math.min(la,E.l1[i]*1.08),rest=E.l1[i]*1.08+E.l2[i]-la;let M,H;
    if(l1<la-.01){M=T.map((v,r)=>v+a[r]*l1/la);const q=l1+E.l2[i]*(j===0?.3:1);H=q<la?T.map((v,r)=>v+a[r]*q/la):m.map((v,r)=>v+b[r]*Math.min(1,(q-la)/lb))}
    else{M=m;const q=j===0?lb:Math.min(Math.max(.10,rest),lb*(j===5?1.12:j===4?1.3:1.5));H=m.map((v,r)=>v+b[r]*q/lb)}
    // ветер на скаку: задние полы приподнимает и треплет, передние прижаты к ногам
    if(g>0&&j){const p=t*13+i*1.7,w=j>2?1:.35,y=g*w*((j>3?.095:.06)+.045*Math.sin(p)),z=-g*w*(.05+.03*Math.sin(p*.77+1));H=ax(H,0,y,z,sc);if(j>3)M=ax(M,0,g*(.045+.02*Math.sin(p+.9)),0,sc)}
    for(let r=0;r<3;r++){L.M[o+r]=M[r];L.H[o+r]=H[r]}}
  if(!st.on||dt<=0||dt>.2||S.sw!==1){const k=!st.on||dt<=0||dt>.2;st.on=1;S.sw=1;if(k)for(const[A,B,C]of[[L.M,st.M,st.m],[L.H,st.H,st.h]])for(let i=0;i<n*3;i++)A[i]===A[i]&&(B[i]=C[i]=A[i])}
  const ca=Math.cos(mv[2]*.5),sa=Math.sin(mv[2]*.5),steps=Math.max(1,Math.min(3,Math.round(dt/.016))),h=dt/steps;
  if(dt>0)for(const A of[st.M,st.m,st.H,st.h])for(let i=0;i<n*3;i+=3){const x=A[i],z=A[i+2];A[i]=x*ca-z*sa;A[i+2]=x*sa+z*ca}
  for(let q=0;q<steps;q++)for(const[A,B,R,kk,dp,mx]of[[st.M,st.m,L.M,190,.86,.055],[st.H,st.h,L.H,95,.90,.13]])for(let i=0;i<n;i++){const o=i*3;for(let r=0;r<3;r++){const x=A[o+r],v=(x-B[o+r])*Math.pow(dp,h/.016);B[o+r]=x;A[o+r]=x+v+(R[o+r]-x)*kk*h*h}
    const X=A[o]-R[o],Y=A[o+1]-R[o+1],Z=A[o+2]-R[o+2],d=Math.hypot(X,Y,Z),m=mx*sc;if(d>m){const k=m/d;A[o]=R[o]+X*k;A[o+1]=R[o+1]+Y*k;A[o+2]=R[o+2]+Z*k}
    const j=Math.min(i,n-i),s=i<=n/2?0:1;if(j&&j<4){push_(A,o,hp[s],kn[s],.108*sc,.092*sc);push_(A,o,kn[s],an[s],.092*sc,.080*sc)}
    if(j>2){const W=[A[o]-Q[0],A[o+1]-Q[1],A[o+2]-Q[2]],x=d3(W,l),y=d3(W,u)+.34*k_,d=Math.hypot(x,y)||1e-3,r=.362*k_;if(d<r){const k=(r-d)/d;for(let c=0;c<3;c++)A[o+c]+=(l[c]*x+u[c]*y)*k}}}
  for(let i=0;i<n;i++){L_1[i]=E.l1[i];L_2[i]=E.l2[i]}}
function sway_(b,S,rig,P,dt,mv,out,at){if(S.hang>.01){const{Q,o}=hang_(P,S.hang);sway0_(b,S,rig,HP_,dt,mv,out,at);for(let i=0;i<NC*2;i++){const k=at+(NB+i)*12,m=Array.from(out.subarray(k,k+12));m[3]-=o[0];m[7]-=o[1];m[11]-=o[2];for(let r=0;r<3;r++)for(let c=0;c<4;c++)out[k+r*4+c]=Q[r]*m[c]+Q[3+r]*m[4+c]+Q[6+r]*m[8+c]+(c===3?o[r]:0)}}else sway0_(b,S,rig,P,dt,mv,out,at)}
function sway0_(b,S,rig,P,dt,mv,out,at){const n=NC,E=b.E,k=b.etek,st=S.c??={M:new Float32Array(n*3),H:new Float32Array(n*3),m:new Float32Array(n*3),h:new Float32Array(n*3),T:new Float32Array(n*3),on:0},v=rig.v,sc=rig.k;
  // верх цепочек сидит на тазу, а поворачивает за ним лишь наполовину по наклону
  for(let i=0;i<n;i++){spot_(P,0,v,E.T[i*3],E.T[i*3+1],E.T[i*3+2],V3);st.T[i*3]=V3[0];st.T[i*3+1]=V3[1];st.T[i*3+2]=V3[2]}
  const G=P.G,yaw=Math.atan2(G[2],G[8]),cy=Math.cos(yaw),sy=Math.sin(yaw),ox=P.O[0],oz=P.O[2],rest=(A,i,o)=>{const x=A[i*3],y=A[i*3+1],z=A[i*3+2]-v[2];o[0]=ox+x*cy+z*sy;o[1]=y+(P.O[1]-v[1]);o[2]=oz-x*sy+z*cy;return o};
  const sed_=S.sed=!!(S.ride&&S.sad&&!(S.hang>.01));if(!sed_&&(!st.on||dt<=0||dt>.2)){st.on=1;for(let i=0;i<n;i++)for(const[A,B,C]of[[E.M,st.M,st.m],[E.H,st.H,st.h]]){rest(A,i,V3);for(let t=0;t<3;t++)B[i*3+t]=C[i*3+t]=V3[t]}}
  // тянет назад не сама ходьба, а рывок и поворот; встречный воздух — чуть-чуть
  const pv=S.pv??=[0,0,0];if(dt>0&&!sed_){const k=Math.min(1,dt*60),lm=x=>Math.max(-2.2,Math.min(2.2,x)),jx=lm(mv[0]/dt-pv[0])*dt*.7+lm(mv[0]/dt)*dt*.055*k,jz=lm(mv[1]/dt-pv[1])*dt*.7+lm(mv[1]/dt)*dt*.055*k,ca=Math.cos(mv[2]*.6),sa=Math.sin(mv[2]*.6);for(const[A,B]of[[st.M,st.m],[st.H,st.h]])for(let i=0;i<n*3;i+=3){let x=A[i],z=A[i+2];A[i]=x*ca-z*sa-jx;A[i+2]=x*sa+z*ca-jz;x=B[i];z=B[i+2];B[i]=x*ca-z*sa;B[i+2]=x*sa+z*ca}pv[0]=mv[0]/dt;pv[1]=mv[1]/dt}
  const hp=[[0,0,0],[0,0,0]],kn=[[0,0,0],[0,0,0]],an=[[0,0,0],[0,0,0]],to=[[0,0,0],[0,0,0]],he=[[0,0,0],[0,0,0]];for(let s=0;s<2;s++)for(let t=0;t<3;t++){to[s][t]=P.O[(s?B_.oR:B_.oL)*3+t];hp[s][t]=P.O[(s?B_.tR:B_.tL)*3+t];kn[s][t]=P.O[(s?B_.cR:B_.cL)*3+t];an[s][t]=P.O[(s?B_.fR:B_.fL)*3+t];he[s][t]=an[s][t]*1.38-to[s][t]*.38}
  if(sed_)astride_(st,S,E,P,n,sc,dt,mv,hp,kn,an);else{S.sw=0;
  // присел — колено дальше, чем кончается первое звено: сгиб полотна ложится на колено, остаток свисает с него вниз
  const l1=L_1,l2=L_2,up_=S.ride&&k.y[2]<.30*sc?.66:1;for(let i=0;i<n;i++){const o=i*3,a=i/n*6.283185+yaw,ux=Math.sin(a),uz=Math.cos(a);let F=0,R=0,Y=0;for(let s=0;s<2;s++){const kx=kn[s][0]-ox,kz=kn[s][2]-oz,ku=kx*ux+kz*uz,kd=Math.hypot(kx,kz)||1e-4,up=Math.min(1,Math.max(0,(kn[s][1]-hp[s][1]+.24*sc)/(.20*sc))),c=Math.min(1,Math.max(0,(ku/kd-.45)/.4)),f=up*c;if(f>0){R=Math.max(R,ku*1.04+.098*sc);Y=Math.max(Y,kn[s][1]+.045*sc);F=Math.max(F,f)}}
    KF[i]=F;KR[i]=R;KY[i]=Y;let L=E.l1[i];if(F>0){const x=ox+ux*R-st.T[o],y=Y-st.T[o+1],z=oz+uz*R-st.T[o+2];L+=(Math.min(Math.hypot(x,y,z),(E.l1[i]+E.l2[i])*.92)-L)*F}l1[i]=L;l2[i]=Math.max(E.l2[i]*.30,Math.min(E.l2[i],E.l1[i]+E.l2[i]-L))*up_}
  const mx=k.y[2]>.20*sc?.20:.85,steps=dt>0?Math.max(1,Math.min(3,Math.round(dt/.016))):1,h=dt/steps;for(let q=0;q<steps;q++){for(const[A,B,Rk,kk,dp]of[[st.M,st.m,E.M,46,.90],[st.H,st.h,E.H,20,.94]])for(let i=0;i<n;i++){rest(Rk,i,V3);const o=i*3;for(let t=0;t<3;t++){const x=A[o+t],vx=(x-B[o+t])*Math.pow(dp,h/.016);B[o+t]=x;A[o+t]=x+vx+((V3[t]-x)*kk+(t===1?-5.5:0))*h*h}}
    for(let it=0;it<3;it++){for(let i=0;i<n;i++){const o=i*3;L_3[i]=Math.min(l2[i],Math.max(.07*sc,st.M[o+1]-.02+.075*sc));for(const[A,Q,L]of[[st.M,st.T,l1],[st.H,st.M,L_3]]){let x=A[o]-Q[o],y=A[o+1]-Q[o+1],z=A[o+2]-Q[o+2],d=L[i]/(Math.hypot(x,y,z)||1e-4);if(Q===st.T||it<1){A[o]=Q[o]+x*d;A[o+1]=Q[o+1]+y*d;A[o+2]=Q[o+2]+z*d}else{const e=(d-1)*.5;x*=e;y*=e;z*=e;A[o]+=x;A[o+1]+=y;A[o+2]+=z;Q[o]-=x;Q[o+1]-=y;Q[o+2]-=z}}
        if(st.H[o+1]<.02)st.H[o+1]=.02}
      // соседние столбцы — одно полотно; спереди разрез, там они расходятся свободнее
      for(const[A,R0]of[[st.M,E.M],[st.H,E.H]])for(let i=0;i<n;i++){const j=(i+1)%n,o=i*3,e=j*3,x=A[e]-A[o],y=A[e+1]-A[o+1],z=A[e+2]-A[o+2],d=Math.hypot(x,y,z)||1e-4,L=Math.hypot(R0[e]-R0[o],R0[e+1]-R0[o+1],R0[e+2]-R0[o+2]),f=d>L?(k.slit&&(i===0||i===n-1)?.10:.42):.16,w=(1-L/d)*.5*f;A[o]+=x*w;A[o+1]+=y*w;A[o+2]+=z*w;A[e]-=x*w;A[e+1]-=y*w;A[e+2]-=z*w}
      for(let i=0;i<n;i++){const o=i*3,a=i/n*6.283185+yaw,ux=Math.sin(a),uz=Math.cos(a);web_(st.M,o,ux,uz,hp,kn,an,.120*sc,.092*sc,ox,oz,mx);web_(st.H,o,ux,uz,hp,kn,an,.110*sc,.090*sc,ox,oz,mx);if(KF[i]<.5)knee_(st,o,ux,uz,kn,.106*sc,ox,oz);if(S.ride&&!(S.hang>.01)){const b_=-Math.cos(i/n*6.283185);if(b_>.3){const g=(b_>.75?1:(b_-.3)/.45);for(const[A,R]of[[st.M,.245],[st.H,.285]]){const d=(ox*ux+oz*uz+R*sc*(.72+.28*g))-(A[o]*ux+A[o+2]*uz);if(d>0){A[o]+=ux*d*g;A[o+2]+=uz*d*g}}}}if(k.y[2]<.20*sc){knee_(st,o,ux,uz,he,.055*sc,ox,oz);knee_(st,o,ux,uz,to,.080*sc,ox,oz);toe_(st.H,o,ux,uz,an,to,sc,ox,oz)}
        // за коленом остаток полотна висит отвесно, а не торчит вперёд
const f=KF[i];if(f>0){const q=.85*f,g=.75*f,z=L_3[i];st.M[o]+=(ox+ux*KR[i]-st.M[o])*q;st.M[o+1]+=(KY[i]-st.M[o+1])*q;st.M[o+2]+=(oz+uz*KR[i]-st.M[o+2])*q;st.H[o]+=(st.M[o]+ux*z*.14-st.H[o])*g;st.H[o+1]+=(Math.max(.02,st.M[o+1]-z*.98)-st.H[o+1])*g;st.H[o+2]+=(st.M[o+2]+uz*z*.14-st.H[o+2])*g}}}}
  for(let i=0;i<n;i++){const o=i*3;rest(E.M,i,X3);rest(E.H,i,Y3);let ax=Y3[0]-X3[0],ay=Y3[1]-X3[1],az=Y3[2]-X3[2],bx=st.H[o]-st.M[o],by=st.H[o+1]-st.M[o+1],bz=st.H[o+2]-st.M[o+2];const l=Math.hypot(ax,ay,az)||1,m=Math.hypot(bx,by,bz)||1,d=(ax*bx+ay*by+az*bz)/(l*m);if(d<-.05){const k=Math.min(l2[i],L_3[i]||l2[i])/l;st.H[o]=st.h[o]=st.M[o]+ax*k;st.H[o+1]=st.h[o+1]=Math.max(.02,st.M[o+1]+ay*k);st.H[o+2]=st.h[o+2]=st.M[o+2]+az*k}}}
  // звено -> матрица: поворот таза вокруг оси и доворот от покоя к тому, как висит
  const put=(i,j,A0,A1,p,q)=>{rest(A0,i,X3);rest(A1,i,Y3);let ax=Y3[0]-X3[0],ay=Y3[1]-X3[1],az=Y3[2]-X3[2],bx=q[i*3]-p[i*3],by=q[i*3+1]-p[i*3+1],bz=q[i*3+2]-p[i*3+2],l=1/(Math.hypot(ax,ay,az)||1),m=1/(Math.hypot(bx,by,bz)||1);ax*=l;ay*=l;az*=l;bx*=m;by*=m;bz*=m;const cx=ay*bz-az*by,cy_=az*bx-ax*bz,cz=ax*by-ay*bx,d=ax*bx+ay*by+az*bz,f=1/(1+Math.max(-.95,d)),R=[d+cx*cx*f,cx*cy_*f-cz,cx*cz*f+cy_,cy_*cx*f+cz,d+cy_*cy_*f,cy_*cz*f-cx,cz*cx*f-cy_,cz*cy_*f+cx,d+cz*cz*f];
    // звено короче или длиннее покоя — полотно сжимается и тянется вдоль него
    {const z=Math.max(.16,Math.min(1.8,l/m))-1;if(Math.abs(z)>.03){const B=[bx,by,bz],A_=[ax,ay,az];for(let t=0;t<3;t++)for(let c=0;c<3;c++)R[t*3+c]+=z*B[t]*A_[c]}}
    const o=at+((NB+i*2+j)*3)*4,X=A0[i*3],Y=A0[i*3+1],Z=A0[i*3+2];for(let t=0;t<3;t++){const a=R[t*3],b=R[t*3+1],c=R[t*3+2],A=a*cy-c*sy,C=a*sy+c*cy;out[o+t*4]=A;out[o+t*4+1]=b;out[o+t*4+2]=C;out[o+t*4+3]=p[i*3+t]-A*X-b*Y-C*Z}};
  for(let i=0;i<n;i++){put(i,0,E.T,E.M,st.T,st.M);put(i,1,E.M,E.H,st.M,st.H)}}
