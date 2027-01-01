// полы халата и подол — десять цепочек по два звена: висят от пояса, отстают на ходу, ложатся на бёдра и голени
function Etek(b){const k=b.etek,n=NC,T=new Float32Array(n*3),M=new Float32Array(n*3),H=new Float32Array(n*3);for(let i=0;i<n;i++){const a=i/n*6.283185,s=Math.sin(a),c=Math.cos(a);for(const[A,j]of[[T,0],[M,1],[H,2]]){A[i*3]=s*k.r[j*n+i];A[i*3+1]=k.y[j];A[i*3+2]=k.cz+c*k.r[j*n+i]}}return{T,M,H,l1:Float32Array.from({length:n},(_,i)=>Math.hypot(M[i*3]-T[i*3],M[i*3+1]-T[i*3+1],M[i*3+2]-T[i*3+2])),l2:Float32Array.from({length:n},(_,i)=>Math.hypot(H[i*3]-M[i*3],H[i*3+1]-M[i*3+1],H[i*3+2]-M[i*3+2]))}}
const V3=[0,0,0],W3=[0,0,0],X3=[0,0,0],Y3=[0,0,0];
// выталкиваем точку из ноги-капсулы
function push_(A,o,p,q,r0,r1){const dx=q[0]-p[0],dy=q[1]-p[1],dz=q[2]-p[2],L=dx*dx+dy*dy+dz*dz,x=A[o]-p[0],y=A[o+1]-p[1],z=A[o+2]-p[2],t=Math.max(0,Math.min(1,(x*dx+y*dy+z*dz)/L)),r=r0+(r1-r0)*t,X=x-dx*t,Y=y-dy*t,Z=z-dz*t,d=X*X+Y*Y+Z*Z;if(d<r*r){const k=r/(Math.sqrt(d)||1e-4);A[o]=p[0]+dx*t+X*k;A[o+1]=p[1]+dy*t+Y*k;A[o+2]=p[2]+dz*t+Z*k}}
// полотно натянуто поверх обеих ног: на высоте точки берём отрезок между ногами и держим её снаружи
const A_1=[0,0,0,0],A_2=[0,0,0,0];
// где нога на высоте y и какой она толщины
function leg_(hp,kn,an,s,y,r0,r1,O){let p=hp[s],q=kn[s],k=0;if(y<kn[s][1]){p=kn[s];q=an[s];k=1}const t=Math.max(0,Math.min(1,(p[1]-y)/Math.max(.05,p[1]-q[1])));O[0]=p[0]+(q[0]-p[0])*t;O[2]=p[2]+(q[2]-p[2])*t;O[3]=r0+(r1-r0)*(k?.5+t*.5:t*.5)}
// каждый столбец держим снаружи обеих ног, считая вдоль его собственного направления
function web_(A,o,ux,uz,hp,kn,an,r0,r1,cx,cz){const cu=cx*ux+cz*uz;const y=A[o+1];leg_(hp,kn,an,0,y,r0,r1,A_1);leg_(hp,kn,an,1,y,r0,r1,A_2);const h=cu+Math.max((A_1[0]*ux+A_1[2]*uz-cu)*1.12+A_1[3],(A_2[0]*ux+A_2[2]*uz-cu)*1.12+A_2[3]),d=h-(A[o]*ux+A[o+2]*uz);if(d>0){A[o]+=ux*d;A[o+2]+=uz*d}}
// колено выпирает между звеньями: в этом месте полотно тоже держим снаружи
function knee_(st,o,ux,uz,kn,r,cx,cz){const cu=cx*ux+cz*uz,T=st.T,M=st.M,H=st.H;for(let s=0;s<2;s++){const k=kn[s],y=k[1],h=cu+(k[0]*ux+k[2]*uz-cu)*1.12+r;if(y<M[o+1]){const t=Math.min(1,(M[o+1]-y)/Math.max(.05,M[o+1]-H[o+1])),a=1-t,d=h-((M[o]*a+H[o]*t)*ux+(M[o+2]*a+H[o+2]*t)*uz);if(d>0){const q=d/(a*a+t*t);M[o]+=ux*q*a;M[o+2]+=uz*q*a;H[o]+=ux*q*t;H[o+2]+=uz*q*t}}
    else{const t=Math.max(.25,Math.min(1,(T[o+1]-y)/Math.max(.05,T[o+1]-M[o+1]))),d=h-((T[o]*(1-t)+M[o]*t)*ux+(T[o+2]*(1-t)+M[o+2]*t)*uz);if(d>0){M[o]+=ux*d/t;M[o+2]+=uz*d/t}}}}
// подол до земли обходит носок и пятку
function toe_(A,o,ux,uz,an,to,sc,cx,cz){if(A[o+1]>.20*sc)return;const cu=cx*ux+cz*uz;let h=-9;for(let s=0;s<2;s++)h=Math.max(h,to[s][0]*ux+to[s][2]*uz+.112*sc,(an[s][0]*1.3-to[s][0]*.3)*ux+(an[s][2]*1.3-to[s][2]*.3)*uz+.045*sc);const d=h-(A[o]*ux+A[o+2]*uz);if(d>0){A[o]+=ux*d;A[o+2]+=uz*d}}
function sway_(b,S,rig,P,dt,mv,out,at){const n=NC,E=b.E,k=b.etek,st=S.c??={M:new Float32Array(n*3),H:new Float32Array(n*3),m:new Float32Array(n*3),h:new Float32Array(n*3),T:new Float32Array(n*3),on:0},v=rig.v,sc=rig.k;
  // верх цепочек сидит на тазу, а поворачивает за ним лишь наполовину по наклону
  for(let i=0;i<n;i++){spot_(P,0,v,E.T[i*3],E.T[i*3+1],E.T[i*3+2],V3);st.T[i*3]=V3[0];st.T[i*3+1]=V3[1];st.T[i*3+2]=V3[2]}
  const G=P.G,yaw=Math.atan2(G[2],G[8]),cy=Math.cos(yaw),sy=Math.sin(yaw),ox=P.O[0],oz=P.O[2],rest=(A,i,o)=>{const x=A[i*3],y=A[i*3+1],z=A[i*3+2]-v[2];o[0]=ox+x*cy+z*sy;o[1]=y+(P.O[1]-v[1]);o[2]=oz-x*sy+z*cy;return o};
  if(!st.on||dt<=0||dt>.2){st.on=1;for(let i=0;i<n;i++)for(const[A,B,C]of[[E.M,st.M,st.m],[E.H,st.H,st.h]]){rest(A,i,V3);for(let t=0;t<3;t++)B[i*3+t]=C[i*3+t]=V3[t]}}
  // тянет назад не сама ходьба, а рывок и поворот; встречный воздух — чуть-чуть
  const pv=S.pv??=[0,0,0];if(dt>0){const k=Math.min(1,dt*60),jx=(mv[0]-pv[0])*.7+mv[0]*.055*k,jz=(mv[1]-pv[1])*.7+mv[1]*.055*k,ca=Math.cos(mv[2]*.6),sa=Math.sin(mv[2]*.6);for(const[A,B]of[[st.M,st.m],[st.H,st.h]])for(let i=0;i<n*3;i+=3){let x=A[i],z=A[i+2];A[i]=x*ca-z*sa-jx;A[i+2]=x*sa+z*ca-jz;x=B[i];z=B[i+2];B[i]=x*ca-z*sa;B[i+2]=x*sa+z*ca}pv[0]=mv[0];pv[1]=mv[1]}
  const hp=[[0,0,0],[0,0,0]],kn=[[0,0,0],[0,0,0]],an=[[0,0,0],[0,0,0]],to=[[0,0,0],[0,0,0]],he=[[0,0,0],[0,0,0]];for(let s=0;s<2;s++)for(let t=0;t<3;t++){to[s][t]=P.O[(s?B_.oR:B_.oL)*3+t];hp[s][t]=P.O[(s?B_.tR:B_.tL)*3+t];kn[s][t]=P.O[(s?B_.cR:B_.cL)*3+t];an[s][t]=P.O[(s?B_.fR:B_.fL)*3+t];he[s][t]=an[s][t]*1.38-to[s][t]*.38}
  const steps=dt>0?Math.max(1,Math.min(3,Math.round(dt/.016))):1,h=dt/steps;for(let q=0;q<steps;q++){for(const[A,B,Rk,kk,dp]of[[st.M,st.m,E.M,46,.90],[st.H,st.h,E.H,20,.94]])for(let i=0;i<n;i++){rest(Rk,i,V3);const o=i*3;for(let t=0;t<3;t++){const x=A[o+t],vx=(x-B[o+t])*Math.pow(dp,h/.016);B[o+t]=x;A[o+t]=x+vx+((V3[t]-x)*kk+(t===1?-5.5:0))*h*h}}
    for(let it=0;it<3;it++){for(let i=0;i<n;i++){const o=i*3;for(const[A,Q,L]of[[st.M,st.T,E.l1],[st.H,st.M,E.l2]]){let x=A[o]-Q[o],y=A[o+1]-Q[o+1],z=A[o+2]-Q[o+2],d=L[i]/(Math.hypot(x,y,z)||1e-4);if(Q===st.T||it<1){A[o]=Q[o]+x*d;A[o+1]=Q[o+1]+y*d;A[o+2]=Q[o+2]+z*d}else{const e=(d-1)*.5;x*=e;y*=e;z*=e;A[o]+=x;A[o+1]+=y;A[o+2]+=z;Q[o]-=x;Q[o+1]-=y;Q[o+2]-=z}}
        if(st.H[o+1]<.02)st.H[o+1]=.02}
      // соседние столбцы — одно полотно; спереди разрез, там они расходятся свободнее
      for(const[A,R0]of[[st.M,E.M],[st.H,E.H]])for(let i=0;i<n;i++){const j=(i+1)%n,o=i*3,e=j*3,x=A[e]-A[o],y=A[e+1]-A[o+1],z=A[e+2]-A[o+2],d=Math.hypot(x,y,z)||1e-4,L=Math.hypot(R0[e]-R0[o],R0[e+1]-R0[o+1],R0[e+2]-R0[o+2]),f=d>L?(k.slit&&(i===0||i===n-1)?.10:.42):.16,w=(1-L/d)*.5*f;A[o]+=x*w;A[o+1]+=y*w;A[o+2]+=z*w;A[e]-=x*w;A[e+1]-=y*w;A[e+2]-=z*w}
      for(let i=0;i<n;i++){const o=i*3,a=i/n*6.283185+yaw,ux=Math.sin(a),uz=Math.cos(a);web_(st.M,o,ux,uz,hp,kn,an,.120*sc,.092*sc,ox,oz);web_(st.H,o,ux,uz,hp,kn,an,.110*sc,.090*sc,ox,oz);knee_(st,o,ux,uz,kn,.106*sc,ox,oz);if(k.y[2]<.20*sc){knee_(st,o,ux,uz,he,.055*sc,ox,oz);knee_(st,o,ux,uz,to,.080*sc,ox,oz);toe_(st.H,o,ux,uz,an,to,sc,ox,oz)}}}}
  // звено -> матрица: поворот таза вокруг оси и доворот от покоя к тому, как висит
  const put=(i,j,A0,A1,p,q)=>{rest(A0,i,X3);rest(A1,i,Y3);let ax=Y3[0]-X3[0],ay=Y3[1]-X3[1],az=Y3[2]-X3[2],bx=q[i*3]-p[i*3],by=q[i*3+1]-p[i*3+1],bz=q[i*3+2]-p[i*3+2],l=1/(Math.hypot(ax,ay,az)||1),m=1/(Math.hypot(bx,by,bz)||1);ax*=l;ay*=l;az*=l;bx*=m;by*=m;bz*=m;const cx=ay*bz-az*by,cy_=az*bx-ax*bz,cz=ax*by-ay*bx,d=ax*bx+ay*by+az*bz,f=1/(1+Math.max(-.95,d)),R=[d+cx*cx*f,cx*cy_*f-cz,cx*cz*f+cy_,cy_*cx*f+cz,d+cy_*cy_*f,cy_*cz*f-cx,cz*cx*f-cy_,cz*cy_*f+cx,d+cz*cz*f];
    const o=at+((NB+i*2+j)*3)*4,X=A0[i*3],Y=A0[i*3+1],Z=A0[i*3+2];for(let t=0;t<3;t++){const a=R[t*3],b=R[t*3+1],c=R[t*3+2],A=a*cy-c*sy,C=a*sy+c*cy;out[o+t*4]=A;out[o+t*4+1]=b;out[o+t*4+2]=C;out[o+t*4+3]=p[i*3+t]-A*X-b*Y-C*Z}};
  for(let i=0;i<n;i++){put(i,0,E.T,E.M,st.T,st.M);put(i,1,E.M,E.H,st.M,st.H)}}
