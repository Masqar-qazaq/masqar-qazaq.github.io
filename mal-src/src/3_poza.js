// поза зверя: движения смешиваются по весам, потом повороты костей складываются от корня к копытам
function Pose(g){const N=g.N;return{q:new Float32Array(N*4),r:new Float32Array(3),G:new Float32Array(N*9),O:new Float32Array(N*3)}}
// добавить кадр движения c в момент u (доля круга) с весом w; mask — свой вес у каждой кости
function mix_(P,c,u,w,mask){if(w<=0)return;const n=c.n,x=(u-Math.floor(u))*n,a=Math.floor(x)%n,b=(a+1)%n,t=x-Math.floor(x),Q=c.Q,q=P.q,L=q.length,A=a*L,B=b*L;
  for(let i=0,k=0;i<L;i+=4,k++){const W=mask?w*mask[k]:w;if(W<=0)continue;const s=Q[A+i]*Q[B+i]+Q[A+i+1]*Q[B+i+1]+Q[A+i+2]*Q[B+i+2]+Q[A+i+3]*Q[B+i+3]<0?-t:t,x0=Q[A+i]*(1-t)+Q[B+i]*s,x1=Q[A+i+1]*(1-t)+Q[B+i+1]*s,x2=Q[A+i+2]*(1-t)+Q[B+i+2]*s,x3=Q[A+i+3]*(1-t)+Q[B+i+3]*s,d=x0*q[i]+x1*q[i+1]+x2*q[i+2]+x3*q[i+3]<0?-W:W;q[i]+=x0*d;q[i+1]+=x1*d;q[i+2]+=x2*d;q[i+3]+=x3*d}
  const W=mask?w*mask[0]:w;for(let k=0;k<3;k++)P.r[k]+=W*(c.R[a*3+k]*(1-t)+c.R[b*3+k]*t)}
const clear_=P=>{P.q.fill(0);P.r.fill(0)};
// докрутить кость вокруг её оси: 0 — вбок (наклон), 1 — вверх (поворот), 2 — вперёд (крен)
function bend(P,i,ax,a){const s=Math.sin(a/2),c=Math.cos(a/2),q=P.q,o=i*4,x=q[o],y=q[o+1],z=q[o+2],w=q[o+3];if(ax===0){q[o]=x*c+w*s;q[o+1]=y*c+z*s;q[o+2]=z*c-y*s;q[o+3]=w*c-x*s}else if(ax===1){q[o]=x*c-z*s;q[o+1]=y*c+w*s;q[o+2]=z*c+x*s;q[o+3]=w*c-y*s}else{q[o]=x*c+y*s;q[o+1]=y*c-x*s;q[o+2]=z*c+w*s;q[o+3]=w*c-z*s}}
const unit_=P=>{const q=P.q;for(let i=0;i<q.length;i+=4){const l=1/(Math.sqrt(q[i]*q[i]+q[i+1]*q[i+1]+q[i+2]*q[i+2]+q[i+3]*q[i+3])||1);q[i]*=l;q[i+1]*=l;q[i+2]*=l;q[i+3]*=l}};
// матрицы костей в строку картинки; S — на сколько вытянута каждая кость (жеребёнок — та же лошадь с другими долями)
function bones(g,P,S,lift,out,at){const{N,parent,pivot:v}=g,{q,r,G,O}=P;for(let i=0;i<N;i++){const o=i*4,x=q[o],y=q[o+1],z=q[o+2],w=q[o+3],k=i*9,p=parent[i],a=1-2*(y*y+z*z),b=2*(x*y-z*w),c=2*(x*z+y*w),d=2*(x*y+z*w),e=1-2*(x*x+z*z),f=2*(y*z-x*w),h=2*(x*z-y*w),l=2*(y*z+x*w),m=1-2*(x*x+y*y),i3=i*3;
    if(p<0){G[k]=a;G[k+1]=b;G[k+2]=c;G[k+3]=d;G[k+4]=e;G[k+5]=f;G[k+6]=h;G[k+7]=l;G[k+8]=m;O[i3]=v[i3]+r[0]*lift;O[i3+1]=v[i3+1]*lift+r[1]*lift;O[i3+2]=v[i3+2]+r[2]*lift}
    else{const j=p*9,p3=p*3,s0=S?S[p3]:1,s1=S?S[p3+1]:1,s2=S?S[p3+2]:1,X=(v[i3]-v[p3])*s0,Y=(v[i3+1]-v[p3+1])*s1,Z=(v[i3+2]-v[p3+2])*s2;for(let t=0;t<3;t++){const A=G[j+t*3],B=G[j+t*3+1],C=G[j+t*3+2];G[k+t*3]=A*a+B*d+C*h;G[k+t*3+1]=A*b+B*e+C*l;G[k+t*3+2]=A*c+B*f+C*m;O[i3+t]=O[p3+t]+A*X+B*Y+C*Z}}}
  for(let i=0;i<N;i++){const k=i*9,i3=i*3,s0=S?S[i3]:1,s1=S?S[i3+1]:1,s2=S?S[i3+2]:1;for(let t=0;t<3;t++){const A=G[k+t*3]*s0,B=G[k+t*3+1]*s1,C=G[k+t*3+2]*s2,o=at+(i*3+t)*4;out[o]=A;out[o+1]=B;out[o+2]=C;out[o+3]=O[i3+t]-A*v[i3]-B*v[i3+1]-C*v[i3+2]}}}
// где точка p (в метрах покоя) кости i после позы
const joint=(g,P,S,i,p)=>{const k=i*9,i3=i*3,v=g.pivot,d=[0,1,2].map(t=>(p[t]-v[i3+t])*(S?S[i3+t]:1)),G=P.G;return[0,1,2].map(t=>P.O[i3+t]+G[k+t*3]*d[0]+G[k+t*3+1]*d[1]+G[k+t*3+2]*d[2])};
