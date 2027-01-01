// поза человека: таз и грудь ставим сами, руки и ноги тянутся к своим целям (кисть, стопа). Всё в метрах, z — вперёд
const [PEL,CHE,HEA,UAL,LAL,UAR,LAR,THL,CAL,FOL,THR,CAR,FOR_,FIL,FIR]=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14],NB=15;
const v3=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add3=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],dot3=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],len3=a=>Math.sqrt(dot3(a,a)),nor3=a=>{const l=len3(a)||1;return[a[0]/l,a[1]/l,a[2]/l]},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],lerp=(a,b,t)=>a+(b-a)*t,lerp3=(a,b,t)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t),lerp(a[2],b[2],t)],sm=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
// матрицы 3×3 по строкам
const mul3=(a,b)=>{const o=new Array(9);for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[i*3+j]=a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j];return o},app=(m,p)=>[m[0]*p[0]+m[1]*p[1]+m[2]*p[2],m[3]*p[0]+m[4]*p[1]+m[5]*p[2],m[6]*p[0]+m[7]*p[1]+m[8]*p[2]],
  RX=a=>{const c=Math.cos(a),s=Math.sin(a);return[1,0,0,0,c,-s,0,s,c]},RY=a=>{const c=Math.cos(a),s=Math.sin(a);return[c,0,s,0,1,0,-s,0,c]},RZ=a=>{const c=Math.cos(a),s=Math.sin(a);return[c,-s,0,s,c,0,0,0,1]},EYE=[1,0,0,0,1,0,0,0,1],tr3=m=>[m[0],m[3],m[6],m[1],m[4],m[7],m[2],m[5],m[8]],
  euler=(yaw,pitch,roll)=>mul3(RY(yaw),mul3(RX(pitch),RZ(roll))); // наклон вперёд — плюс pitch
// между двумя поворотами: по кратчайшей дуге
function slerp3(A,B,t){const R=mul3(tr3(A),B),c=Math.max(-1,Math.min(1,(R[0]+R[4]+R[8]-1)/2)),a=Math.acos(c);if(a<1e-3)return B;let ax=[R[7]-R[5],R[2]-R[6],R[3]-R[1]],l=len3(ax);if(l<1e-4){const k=R[0]>R[4]?(R[0]>R[8]?0:2):(R[4]>R[8]?1:2);ax=[0,0,0];ax[k]=1;l=1}ax=[ax[0]/l,ax[1]/l,ax[2]/l];const q=a*t,C=1-Math.cos(q),s=Math.sin(q),k=Math.cos(q),[x,y,z]=ax;return mul3(A,[k+x*x*C,x*y*C-z*s,x*z*C+y*s,y*x*C+z*s,k+y*y*C,y*z*C-x*s,z*x*C-y*s,z*y*C+x*s,k+z*z*C])}
const spin=([x,y,z],a)=>{const c=Math.cos(a),s=Math.sin(a),C=1-c;return[c+x*x*C,x*y*C-z*s,x*z*C+y*s,y*x*C+z*s,c+y*y*C,y*z*C-x*s,z*x*C-y*s,z*y*C+x*s,c+z*z*C]}; // поворот вокруг оси
const MAN={};
function setup(D){for(const k in D){const d=D[k],piv=Array.from({length:NB},(_,i)=>d.piv.slice(i*3,i*3+3)),r={...d,name:k,piv,lod:d.lod.map(mesh_)};r.limb={};for(const[n,u,l,e,pole]of[['al',UAL,LAL,d.ha[0],[0,0,-1]],['ar',UAR,LAR,d.ha[1],[0,0,-1]],['ll',THL,CAL,piv[FOL],[0,0,1]],['lr',THR,CAR,piv[FOR_],[0,0,1]]]){const a=v3(piv[l],piv[u]),b=v3(e,piv[l]);r.limb[n]={u,l,L1:len3(a),L2:len3(b),B1:basis_(nor3(a),pole),B2:basis_(nor3(b),pole)}}r.fs=[0,1].map(i=>-Math.sign(dot3(crs(d.fx[i],d.fy[i]),d.fz[i]))||1);r.leg=piv[THL][1]-0;r.ank=piv[FOL][1];r.half=piv[THL][0];MAN[k]=r}}
function basis_(u,pole){const n=nor3(crs(u,pole)),m=crs(n,u);return[u[0],m[0],n[0],u[1],m[1],n[1],u[2],m[2],n[2]]} // столбцы: вдоль, к локтю, поперёк
const Body=k=>({k,man:MAN[k],G:new Array(NB),O:new Array(NB),M:new Float32Array(NB*12)});
// конечность до цели: два звена, локоть или колено смотрит на pole
function reach(b,n,from,T,pole){const q=b.man.limb[n],d=v3(T,from);let D=len3(d);const mx=(q.L1+q.L2)*.999,mn=Math.abs(q.L1-q.L2)*1.02+.01,u=nor3(d);D=Math.max(mn,Math.min(mx,D));const ca=(q.L1*q.L1+D*D-q.L2*q.L2)/(2*q.L1*D),c=Math.max(-1,Math.min(1,ca)),s=Math.sqrt(1-c*c),k=nor3(v3(pole,[u[0]*dot3(pole,u),u[1]*dot3(pole,u),u[2]*dot3(pole,u)])),E=add3(add3(from,u,q.L1*c),k,q.L1*s),W=add3(from,u,D),d1=nor3(v3(E,from)),d2=nor3(v3(W,E));
  b.G[q.u]=mul3(basis_(d1,k),tr3(q.B1));b.O[q.u]=from;b.G[q.l]=mul3(basis_(d2,k),tr3(q.B2));b.O[q.l]=E;return W}
// кисть: довернуть ладонь к n, согнуть или раскрыть пальцы
function hand(b,i,u,l,f,W,n,g,q){const d=b.man,p=d.piv,G=b.G,O=b.O;if(n){const ax=nor3(v3(W,O[l])),z=app(G[l],d.fz[i]),A=nor3(v3(z,ax.map(v=>v*dot3(z,ax)))),B=nor3(v3(n,ax.map(v=>v*dot3(n,ax)))),a=Math.atan2(dot3(crs(A,B),ax),dot3(A,B))*q;if(isFinite(a)){G[l]=mul3(spin(ax,a),G[l]);G[u]=mul3(spin(nor3(v3(O[l],O[u])),a*.45),G[u])}}
  g??=-.35;O[f]=add3(O[l],app(G[l],v3(p[f],p[l])));G[f]=mul3(G[l],spin(d.fy[i],d.fs[i]*g*(g<0?.75:1.1)))}
/* st: at — где таз (метры от места человека), R — поворот таза; chest, head — [наклон, поворот, крен] к предыдущему;
   hl, hr — куда тянутся кисти; pl, pr — куда смотрят локти; tl, tr — куда смотрит ладонь; gl, gr — пальцы: −1 раскрыты, 0 как в покое, 1 кулак; fl, fr — где стопы (по щиколотке, от земли) с наклоном и разворотом; kl, kr — куда смотрят колени */
function posture(b,st){b.st=st;const p=b.man.piv,G=b.G,O=b.O;G[PEL]=st.R;O[PEL]=st.at;const on=(i,j)=>add3(O[j],app(G[j],v3(p[i],p[j])));
  O[CHE]=on(CHE,PEL);G[CHE]=mul3(st.R,mul3(RY(st.chest[1]),mul3(RX(st.chest[0]),RZ(st.chest[2]))));O[HEA]=on(HEA,CHE);G[HEA]=mul3(G[CHE],mul3(RY(st.head[1]),mul3(RX(st.head[0]),RZ(st.head[2]))));
  const sho=(i,T,q)=>{const o=on(i,CHE),m=b.man.h/1.7,e=Math.max(0,Math.min(1,(T[1]-o[1])/(.45*m)));return e?add3(o,app(G[CHE],[-.02*q*e*m,.05*e*m,0])):o}; // рука вверх — и плечо вверх
  b.wl=reach(b,'al',sho(UAL,st.hl,1),st.hl,st.pl||app(G[CHE],[.55,-.45,-.7]));b.wr=reach(b,'ar',sho(UAR,st.hr,-1),st.hr,st.pr||app(G[CHE],[-.55,-.45,-.7]));hand(b,0,UAL,LAL,FIL,b.wl,st.tl,st.gl,st.ql??1);hand(b,1,UAR,LAR,FIR,b.wr,st.tr,st.gr,st.qr??1);
  const fl=[st.fl[0],st.fl[1]+b.man.ank,st.fl[2]],fr=[st.fr[0],st.fr[1]+b.man.ank,st.fr[2]];O[FOL]=reach(b,'ll',on(THL,PEL),fl,st.kl||app(st.R,[.18,0,1]));O[FOR_]=reach(b,'lr',on(THR,PEL),fr,st.kr||app(st.R,[-.18,0,1]));
  G[FOL]=st.Rl||mul3(RY(st.fl[4]||0),RX(st.fl[3]||0));G[FOR_]=st.Rr||mul3(RY(st.fr[4]||0),RX(st.fr[3]||0));
  for(let i=0;i<NB;i++){const g=G[i],o=O[i],v=p[i];for(let r=0;r<3;r++){const q=i*12+r*4;b.M[q]=g[r*3];b.M[q+1]=g[r*3+1];b.M[q+2]=g[r*3+2];b.M[q+3]=o[r]-g[r*3]*v[0]-g[r*3+1]*v[1]-g[r*3+2]*v[2]}}}
// точка тела i (в метрах покоя) после позы, в метрах от места человека
const spotOf=(b,i,p)=>add3(b.O[i],app(b.G[i],v3(p,b.man.piv[i])));
