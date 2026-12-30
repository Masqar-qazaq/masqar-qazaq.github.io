/* көш (просьба Арсена 30.12.2026: «бежали от одного конца карты до другого… уходили далеко в степь, потом опять возвращались»): ни один табун не привязан к месту.
   Попасся — поднялся и пошёл: на другой край, далеко за аул, обратно к юртам. Дорогу между юртами находим сами, бегут по ней потоком: впереди старая кобыла, позади айғыр */
const KC=.75,KH=66,KS=177,ZHUR={horse:{walk:1.4,trot:3.4,run:9.8},camel:{walk:1.15,trot:3.3,run:3.5}};let WAY=null;
// сколько метров до ближайшей юрты — по всей карте, и дальше неё, в открытой степи
function ways(W,D,C,edge,inner,H){const K=new Float32Array(KS*KS);for(let j=0;j<KS;j++)for(let i=0;i<KS;i++){const x=i*KC-KH,z=j*KC-KH,s=W.ell(x,z),a=(x+HALF)/CELL,b=(z+HALF)/CELL;let d=1e9;if(a>=0&&b>=0&&a<SIDE-1&&b<SIDE-1){const k=(b|0)*SIDE+(a|0);d=Math.min(D[k],D[k+1],D[k+SIDE],D[k+SIDE+1])}K[j*KS+i]=Math.min(40,d/s)}WAY={W,K,C,edge,inner,H,cool:1.5,r:rnd_(W.n*3+11)};for(const h of H){h.R0=h.R;h.home=h.near?[h.x,h.z,h.R+3]:null;h.stay=h.r()<.34?1+h.r()*9:26+h.r()*(h.kind==='camel'?200:140);h.T=null;h.da=h.r()*6.28}}
const wide=(x,z)=>{const a=Math.max(0,Math.min(KS-1.001,(x+KH)/KC)),b=Math.max(0,Math.min(KS-1.001,(z+KH)/KC)),i=a|0,j=b|0,u=a-i,v=b-j,K=WAY.K,k=j*KS+i;return(K[k]*(1-u)+K[k+1]*u)*(1-v)+(K[k+KS]*(1-u)+K[k+KS+1]*u)*v};
// кратчайшая дорога, где табун проходит: тесное и чужие пастбища обходим
const HK=[],HI=[];function push_h(k,i){let n=HK.length;HK.push(k);HI.push(i);while(n){const p=(n-1)>>1;if(HK[p]<=k)break;HK[n]=HK[p];HI[n]=HI[p];n=p}HK[n]=k;HI[n]=i}
function pop_h(){const o=HI[0],k=HK.pop(),i=HI.pop(),m=HK.length;if(m){let n=0;for(;;){let c=n*2+1;if(c>=m)break;if(c+1<m&&HK[c+1]<HK[c])c++;if(HK[c]>=k)break;HK[n]=HK[c];HI[n]=HI[c];n=c}HK[n]=k;HI[n]=i}return o}
// ищем частями, чтобы картинка не вздрагивала: каждые две тысячи клеток отдаём кадр
function*trail(H,ax,az,bx,bz){let step=0;const{K}=WAY,N=KS*KS,G=trail.G??=new Float32Array(N),F=trail.F??=new Int32Array(N),Q=trail.Q??=new Uint8Array(N),cl=v=>Math.max(1,Math.min(KS-2,Math.round((v+KH)/KC))),s=cl(az)*KS+cl(ax),t=cl(bz)*KS+cl(bx),ti=t%KS,tj=t/KS|0;G.fill(1e9);Q.fill(0);HK.length=HI.length=0;
  const P=WAY.H.filter(h=>h!==H).map(h=>h.T?[h.T.ex,h.T.ez,(h.R0+4)*h.T.es]:[h.x,h.z,(h.R+5)*h.s]).filter(([x,z,r])=>Math.hypot(x-ax,z-az)>r*.6&&Math.hypot(x-bx,z-bz)>r*.6);
  G[s]=0;F[s]=-1;push_h(0,s);let ok=false;while(HK.length){const k=pop_h();if(Q[k])continue;Q[k]=1;if(++step%2000===0)yield;if(k===t){ok=true;break}const i=k%KS,j=k/KS|0;if(i<1||j<1||i>KS-2||j>KS-2)continue;for(let dj=-1;dj<=1;dj++)for(let di=-1;di<=1;di++){if(!di&&!dj)continue;const q=k+dj*KS+di;if(Q[q])continue;const w=K[q];if(w<2&&q!==t&&G[k]>2)continue;let c=1+(w<8?(8-w)*(8-w)*.10:0);const x=(i+di)*KC-KH,z=(j+dj)*KC-KH;for(const[X,Z,r]of P){const u=x-X,v=z-Z;if(u*u+v*v<r*r){c+=5;break}}const g=G[k]+c*(di&&dj?1.4142:1);if(g<G[q]){G[q]=g;F[q]=k;const a=Math.abs(i+di-ti),b=Math.abs(j+dj-tj);push_h(g+Math.max(a,b)+.4142*Math.min(a,b),q)}}}
  if(!ok)return null;const L=[];for(let k=t;k>=0;k=F[k])L.push([(k%KS)*KC-KH,(k/KS|0)*KC-KH]);L.reverse();L[0]=[ax,az];L[L.length-1]=[bx,bz];return L}
// спрямляем, даём дороге петлять, как петляет тропа, и кладём точки через каждые четыре метра
function road(H,L){const{W}=WAY,r=H.r,free=(p,q)=>{const n=Math.ceil(Math.hypot(q[0]-p[0],q[1]-p[1])/.35);for(let i=1;i<n;i++)if(wide(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n)<3.4)return false;return true},A=[L[0]];let i=0;while(i<L.length-1){let j=Math.min(L.length-1,i+46);while(j>i+1&&!free(L[i],L[j]))j--;A.push(L[j]);i=j}
  let x=[],z=[];for(let k=0;k<A.length-1;k++){const[p,q]=[A[k],A[k+1]],d=Math.hypot(q[0]-p[0],q[1]-p[1]),n=Math.max(1,Math.round(d/(4*W.ell(p[0],p[1]))));for(let m=0;m<n;m++){x.push(p[0]+(q[0]-p[0])*m/n);z.push(p[1]+(q[1]-p[1])*m/n)}}x.push(A.at(-1)[0]);z.push(A.at(-1)[1]);const n=x.length;if(n<4)return null;
  const soft=q=>{for(let k=0;k<q;k++){const X=x.slice(),Z=z.slice();for(let i=1;i<n-1;i++){x[i]=(X[i-1]+2*X[i]+X[i+1])/4;z[i]=(Z[i-1]+2*Z[i]+Z[i+1])/4}}};soft(14);
  const w1=9+r()*9,w2=21+r()*20,f1=r()*6.28,f2=r()*6.28,X=x.slice(),Z=z.slice();for(let i=2;i<n-2;i++){const s=W.ell(X[i],Z[i]),dx=X[i+2]-X[i-2],dz=Z[i+2]-Z[i-2],l=Math.hypot(dx,dz)||1,m=Math.max(0,Math.min(11,(wide(X[i],Z[i])-5)*.42))*Math.min(1,i/9,(n-1-i)/9),o=m*(.42*Math.sin(i/w1*3+f1)+.75*Math.sin(i/w2*3+f2))*s;x[i]=X[i]-dz/l*o;z[i]=Z[i]+dx/l*o}soft(6);
  const T={x,z,n,L:[0],s:[],w:[]};for(let i=0;i<n;i++){T.s.push(W.ell(x[i],z[i]));T.w.push(wide(x[i],z[i]));if(i)T.L.push(T.L[i-1]+Math.hypot(x[i]-x[i-1],z[i]-z[i-1])/((T.s[i]+T.s[i-1])/2))}T.len=T.L[n-1];T.ex=x[n-1];T.ez=z[n-1];T.es=T.s[n-1];return T}
// место на дороге, u — метров от начала: [x, z, куда dx, dz, просвет, единиц в метре]
function along(T,u,o){const{L,x,z,n}=T;let i=Math.min(n-2,o.wi||0);while(i>0&&L[i]>u)i--;while(i<n-2&&L[i+1]<u)i++;o.wi=i;const t=(u-L[i])/(L[i+1]-L[i]||1),k=Math.max(-40,Math.min(3,t)),dx=x[i+1]-x[i],dz=z[i+1]-z[i],l=Math.hypot(dx,dz)||1,c=Math.max(0,Math.min(1,t));return[x[i]+dx*k,z[i]+dz*k,dx/l,dz/l,T.w[i]+(T.w[i+1]-T.w[i])*c,T.s[i]+(T.s[i+1]-T.s[i])*c]}
// перенести начало отсчёта стада, никого не сдвинув с места
function shift(H,x,z,s){const k=H.s/s,dx=(H.x-x)/s,dz=(H.z-z)/s,go_=p=>[p[0]*k+dx,p[1]*k+dz];for(const b of H.B){b.X=b.X*k+dx;b.Z=b.Z*k+dz;if(b.to)b.to=go_(b.to)}const W=H.war;if(W){if(W.M)W.M=go_(W.M);if(W.P)W.P=go_(W.P)}H.x=x;H.z=z;H.s=s}
// куда теперь: на другой край, далеко в степь, к аулу или на соседнюю траву; away — прочь от того, кто спугнул
function whither(H,away){const{C,W,edge,inner}=WAY,r=H.r,cam=H.kind==='camel',need=H.wild?14.5:cam?9:10,l0=Math.hypot(H.x,H.z),a0=Math.atan2(H.x,H.z),
    taken=(x,z,s)=>WAY.H.some(h=>{if(h===H)return false;const p=h.T?[h.T.ex,h.T.ez]:[h.x,h.z];return Math.hypot(p[0]-x,p[1]-z)<(h.R0*.75+H.R0*.75+5)*s});
  if(!away&&H.home&&l0>inner&&r()<.5&&!taken(H.home[0],H.home[1],W.ell(H.home[0],H.home[1])))return[H.home[0],H.home[1],H.home[2]];
  const q=r(),want=away?3:q<.34?0:q<.56?1:q<.74?2:4;let b=null,v=-1e9;for(let k=0;k<46;k++){let x,z,m;if(want===1||r()<.18){const a=want===0?a0+Math.PI+(r()-.5)*1.8:r()*6.28,l=41+r()*(cam?9:19);x=Math.sin(a)*l;z=Math.cos(a)*l;m=40}else{const c=C[r()*C.length|0];if(!c)continue;[x,z,m]=c}if(m<need)continue;const s=W.ell(x,z),d=Math.hypot(x-H.x,z-H.z),l=Math.hypot(x,z);if(d<(away?5:7)||taken(x,z,s))continue;
    const t=Math.abs(veer_(Math.atan2(x,z)-a0)),w=want===0?d*.05+t:want===1?l*.02+r():want===2?-Math.abs(l-edge-5)*.12+r():want===3?(((x-H.x)*away[0]+(z-H.z)*away[1])/d)*2.4-Math.abs(d-15)*.05:-Math.abs(d-13)*.1+r();if(w>v){v=w;b=[x,z,m]}}return b}
// сняться с места. run — чем скачут, now — сорвались сразу
const whole=g=>{let q;do q=g.next();while(!q.done);return q.value};
function trek(H,to,o={}){const cam=H.kind==='camel',Z=ZHUR[H.kind],r=H.r,L=o.L||whole(trail(H,H.x,H.z,to[0],to[1])),T=L&&road(H,L);if(!T)return false;if(H.war)peace(H);
  T.run=o.now?Z.run*(cam?1:1.12):cam?(r()<.72?Z.walk:Z.trot):T.len<120?Z.trot:r()<.80?Z.run*(.86+r()*.2):Z.trot*(r()<.5?1:.45);T.now=o.now?1:0;T.t=0;T.u=0;T.v=0;T.t1=o.now?0:2.5+r()*2.5;T.m=to[2];const file=T.run<2;
  const M=H.B.filter(b=>(b.type==='mare'||b.type==='cow')),S=H.B.filter(b=>b.type==='stallion'&&!b.rival||b.type==='bull');for(let i=M.length-1;i>0;i--){const j=r()*(i+1)|0;[M[i],M[j]]=[M[j],M[i]]}let u=0;const pace=file?(cam?3.5:2.7):cam?2.9:1.45;
  M.forEach((b,i)=>{b.lag=u;b.lat=(i?(r()-.5)*2:0)*(file?.16:1);u+=pace*(.7+r()*.6)});for(const b of S){b.lag=cam&&r()<.5?-1.5:u+1.5;b.lat=(r()-.5)*.8;b.rear=!cam;u+=1.5}for(const b of H.B)if(b.rival){b.lag=u+4+r()*6;b.lat=(r()<.5?-1:1)*(1.1+r()*.4)}for(const b of H.B)if(b.mom){b.lag=b.mom.lag+.8;b.lat=b.mom.lat;b.lad=b.side*1.5}
  T.back=u;T.mid=u*.5;for(const b of H.B){b.pin=0;b.act=null;b.drv=0;b.ward=null;b.snk1=b.mad1=b.proud1=0;b.held=null;b.laps=0;b.to=null;b.wi=0;b.out=0;b.lr=0;b.mode='trek';b.wait=T.now?r()*.35:.2+Math.min(3.2,Math.max(0,b.lag)*.10)+r()*.9;if(b.kind==='camel'&&b.lie>0)b.wait+=2.8}
  H.T=T;H.R=Math.max(24,u*.5+14);H.near=0;H.tail_={wi:0};return true}
// пришли: растеклись по траве
function arrive(H){const T=H.T,r=H.r;shift(H,T.ex,T.ez,T.es);H.T=null;H.R=Math.max(7,Math.min(H.R0,T.m-3));const l=Math.hypot(H.x,H.z);H.near=l<WAY.inner?1:0;H.stay=(H.kind==='camel'?95:62)+r()*(H.kind==='camel'?150:120);H.da=r()*6.28;H.next=9+r()*16;
  for(const b of H.B){const a=r()*6.28,d=b.rival?H.R*.9:Math.sqrt(r())*(RM(H)-1.6),m=b.mom;b.out=1;if(m){b.mode='look';b.wait=.1;continue}const X=Math.sin(a)*d,Z=Math.cos(a)*d;go(b,X,Z,Math.max(GAIT[b.kind].walk*(.9+r()*.3),b.v*.62),'walk')}}
// один шаг кочевья; seen — видно ли стадо: невидимое идёт так же, только без ног
function kosh(H,dt,e,seen){if(!WAY||!H.R0)return;const Z=ZHUR[H.kind],r=H.r;
  if(H.T){const T=H.T;T.t+=dt;const p=along(T,T.u,T),rem=T.len-T.u,inAul=Math.hypot(p[0],p[1])<WAY.edge+1.5;let v=T.t<T.t1?Z.walk:T.t<T.t1+2.6?Math.min(T.run,Z.trot):T.run*(1+.09*Math.sin(T.t*.23+H.t*.01));if(!T.now||T.t>16)if(inAul)v=Math.min(v,p[4]<4?2.8:4.4);v=Math.min(v,rem<9?1.5:rem<26?3.0:rem<60?5.6:99);if(seen&&T.le>5)v*=Math.max(.35,1-(T.le-5)/16);T.v+=(v-T.v)*(1-Math.exp(-dt*(T.now?1.6:.9)));T.u=Math.min(T.len,T.u+T.v*dt);
    const c=along(T,T.u-T.mid,H.tail_);if(seen)shift(H,c[0],c[1],c[5]);else{H.x=c[0];H.z=c[1];H.s=c[5]}if(T.len-T.u<.6&&(!seen||T.t>4))arrive(H);return}
  // пасутся — и понемногу сдвигаются вместе с травой
  if(H.war||e.calm)return;H.da+=(r()-.5)*dt*.5;const k=dt*.16*H.s,x=H.x+Math.sin(H.da)*k,z=H.z+Math.cos(H.da)*k;if(wide(x,z)>H.R*.55+2.5&&(!H.near||!H.home||Math.hypot(x-H.home[0],z-H.home[1])<3.5*H.s)){if(seen)shift(H,x,z,WAY.W.ell(x,z));else{H.x=x;H.z=z}}else H.da+=1.9;
  if((H.stay-=dt)>0||WAY.cool>0||H.flee>0)return;if(WAY.job)return;WAY.cool=.9;const to=whither(H);if(to){H.stay=9;WAY.job={H,to,x:H.x,z:H.z,g:trail(H,H.x,H.z,to[0],to[1])}}else H.stay=2+r()*5}
// дорогу ищем понемногу каждый кадр; нашли — в путь
function plough(){const J=WAY?.job;if(!J)return;const{H}=J;if(H.T||H.flee>0||H.war){WAY.job=null;return}const q=J.g.next();if(!q.done)return;WAY.job=null;if(q.value){q.value[0]=[H.x,H.z];if(trek(H,J.to,{L:q.value})){H.miss=0;return}}H.miss=(H.miss||0)+1;H.stay=H.miss>4?40+H.r()*40:2+H.r()*5}
// стадо вернулось в кадр: расставить всех, где им сейчас быть
function scatter(H){const T=H.T,r=H.r;if(T){for(const b of H.B){const q=spot_h(H,b,T,0);b.X=q[0]+(r()-.5)*.8;b.Z=q[1]+(r()-.5)*.8;b.a=Math.atan2(q[2],q[3]);b.v=T.v;b.wait=0;b.mode='trek';b.to=null;const k=so((T.v-3.3)/.7);b.w[1]=k;b.w[0]=so((T.v-1.45)/.55)*(1-k);b.g=0;b.lie=0;b.m=1}}else{const R=RM(H)-1;for(const b of H.B){const l=Math.hypot(b.X,b.Z),m=b.rival?H.R*.92:R;if(l>m){const a=r()*6.28,d=b.rival?m:Math.sqrt(r())*m;b.X=Math.sin(a)*d;b.Z=Math.cos(a)*d;b.to=null;b.mode='graze';b.wait=r()*6;b.v=0;b.out=0}else if(b.mode==='trek'){b.mode='graze';b.wait=r()*5;b.v=0;b.to=null}if(b.mom){const a=r()*6.28;b.X=b.mom.X+Math.sin(a)*1.9;b.Z=b.mom.Z+Math.cos(a)*1.9}}}}
// место зверя в потоке, в метрах стада; look — на сколько метров вперёд
function spot_h(H,b,T,look){const p=along(T,T.u-b.lag+look,b),w=Math.max(0,Math.min(T.run>5?6.5:3.6,p[4]-2)),o=(b.lat*(b.rear?Math.sin(T.t*.42+b.seed*9):1)*w+(b.lad||0))*p[5];return[(p[0]-p[3]*o-H.x)/H.s,(p[1]+p[2]*o-H.z)/H.s,p[2],p[3]]}
// идёт в потоке: держит своё место, не налетает на соседей, стены и людей
function stream(H,b,dt,e,men){const T=H.T;if(!T){b.mode='look';b.wait=.5+H.r()*2;return}if(b.wait>0){b.wait-=dt;b.v*=Math.exp(-dt*3);return}if(b.lie>0){b.v=0;return}
  const f=T.v>5,q=spot_h(H,b,T,2.6+b.v*.85),z=spot_h(H,b,T,0),er=(z[0]-b.X)*q[2]+(z[1]-b.Z)*q[3];b.er=er;let dx=q[0]-b.X,dz=q[1]-b.Z,l=Math.hypot(dx,dz)||1;dx/=l;dz/=l;let px=0,pz=0;const m=f?2.5:2.1;
  for(const o of H.B){if(o===b)continue;const X=b.X-o.X,Z=b.Z-o.Z,d=X*X+Z*Z;if(d<m*m&&d>1e-4){const n=Math.sqrt(d),k=(m-n)/m/n;px+=X*k;pz+=Z*k}}dx+=px*1.25;dz+=pz*1.25;
  if(men)for(const p of men){const X=b.X-(p.x-H.x)/H.s,Z=b.Z-(p.z-H.z)/H.s,d=X*X+Z*Z;if(d<16&&d>1e-4){const n=Math.sqrt(d),k=(4-n)/4/n*1.9;dx+=X*k;dz+=Z*k}}
  const wx=H.x+b.X*H.s,wz=H.z+b.Z*H.s,c=wide(wx,wz);if(c<3){const g=.55,u=wide(wx+g,wz)-wide(wx-g,wz),v=wide(wx,wz+g)-wide(wx,wz-g),n=Math.hypot(u,v)||1,k=(3-c)*.8;dx+=u/n*k;dz+=v/n*k}
  const t=veer_(Math.atan2(dx,dz)-b.a),rate=b.v>6?1.5:b.v>2.5?2.1:1.7;b.a+=Math.max(-rate*dt,Math.min(rate*dt,t*(1-Math.exp(-dt*4))*1.5));
  const goal=Math.max(.25,T.v+Math.max(-T.v*.4-.3,Math.min(2.2+T.v*.22,er*.42)))*Math.max(.2,Math.cos(t));b.v+=(goal-b.v)*(1-Math.exp(-dt*(goal>b.v?1.5:2.2)));b.X+=Math.sin(b.a)*b.v*dt;b.Z+=Math.cos(b.a)*b.v*dt;
  if(b.rear)b.snk1=Math.sin(T.t*.31+b.seed*7)>.55&&T.v>2?1:0}
