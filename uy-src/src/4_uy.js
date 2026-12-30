/* ---------- сама юрта изнутри ---------- */
const RAD=2.90,KER=1.36; // радиус по решётке, высота решётки
const ROOF=[[2.93,1.36],[2.95,1.44],[2.93,1.56],[2.85,1.72],[2.68,1.92],[2.40,2.17],[2.04,2.42],[1.66,2.64],[1.28,2.84],[1.02,2.965],[.90,3.02]]; // уық: гнётся у стены и прямо идёт к шаңырақу
const roofAt=y=>{for(let i=1;i<ROOF.length;i++)if(y<=ROOF[i][1]){const[a,b]=ROOF[i-1],[c,d]=ROOF[i];return a+(c-a)*(y-b)/(d-b)}return .9},ceil=r=>{for(let i=1;i<ROOF.length;i++)if(r>=ROOF[i][0]){const[a,b]=ROOF[i-1],[c,d]=ROOF[i];return b+(d-b)*(r-a)/(c-a||1e-6)}return 3.02};
let RIM=2.80; // дальше этого ковры упираются в стену; у очага на улице стен нет
const DOOR={w:.47,h:1.38}; // половина ширины проёма, высота
const polar=(t,r)=>[Math.sin(t)*r,-Math.cos(t)*r]; // t от төра, вправо (женская сторона) — плюс
const facing=(t,r,y=0,ry=0)=>{const[x,z]=polar(t,r);return pose(x,y,z,-t+ry)}; // лицом к очагу
const RED=[150,30,34],DRED=[104,20,28],ORA=[190,98,38],YEL=[206,160,60],GRN=[44,96,66],TEA=[30,96,100],BLU=[38,62,122],NAV=[26,36,74],BRO=[92,56,34],BLK=[36,30,28],CRE=[222,206,172],WHI=[232,226,212],PIN=[186,70,92],VIO=[92,46,96],GRY=[150,142,130],JOSA=[132,44,30];
function shell(m,q){ // q: палитра и мелочи этой юрты
  const r=q.r;
  // пол: у очага и у порога земля, дальше серый войлок
  m.ink({mat:EARTH,a:[104,84,62],b:BRO});m.net(48,7,(u,v)=>{const a=-u*TAU,R=v*2.95;return[Math.sin(a)*R,-.010+.004*Math.sin(R*9+a*3)*(v>.05&&v<.95?1:0),Math.cos(a)*R]},(u,v)=>[Math.sin(u*TAU)*v*2.2,Math.cos(u*TAU)*v*2.2],{round:1,pole:()=>[0,1,0]});
  {const g=.40,t0=Math.PI-g,ro=t=>.70+.035*Math.sin(t*3+1)+.02*Math.sin(t*7),F=q.floor||[150,136,112];m.ink({mat:FELT,a:F,b:BRO});m.net(64,9,(u,v)=>{const t=MIX(-t0,t0,u),R=MIX(ro(t),2.93,v),e=Math.min(1,v*30,Math.min(u,1-u)*90);return[Math.sin(t)*R,-.004+.0055*e+.0007*Math.sin(R*8+t*5),-Math.cos(t)*R]},(u,v)=>{const t=MIX(-t0,t0,u),R=MIX(.7,2.93,v);return[Math.sin(t)*R*1.1,Math.cos(t)*R*1.1]},{flip:1,ao:(u,v)=>.80+.20*S01(0,.05,v)-.35*S01(.90,1,v)})}
  // войлок стен за решёткой и ши: низ темнее
  const gap=Math.asin((DOOR.w+.07)/RAD);
  m.ink(q.wall===2?{mat:FELT,a:q.felt.map(v=>v*.86),b:WHI}:{mat:REED,tile:q.wall===1?'shi':'',a:q.wall===1?[196,172,124]:[176,150,104],b:q.c[0],d:q.c[1]});m.net(72,3,(u,v)=>{const a=MIX(gap,TAU-gap,1-u);return[Math.sin(a)*(RAD+.055),v*KER,Math.cos(a)*(RAD+.055)]},(u,v)=>[u*21,v*1.75],{ao:(u,v)=>.55+.30*v});
  m.ink({mat:FELT,a:q.felt,b:WHI});m.net(72,10,(u,v)=>{const a=u*TAU,p=ROOF[Math.round((1-v)*10)];return[Math.sin(a)*(p[0]+.05),p[1]+.035,Math.cos(a)*(p[0]+.05)]},(u,v)=>[u*18,v*3.4],{round:1,ao:(u,v)=>.62+.38*v});
  // кереге: два слоя планок крест-накрест
  const N=58,H=KER,bow=.62; // на сколько метров уходит вбок планка на своей высоте
  for(const s of[-1,1])for(let i=0;i<N;i++){const a0=gap+(TAU-2*gap)*(i+.5)/N;m.ink({mat:WOOD,a:JOSA,b:[78,26,18],gl:.18});const R=RAD+(s>0?.0:.014),w=.0155;const pt=(t,k)=>{const a=a0+s*(t-.5)*bow/RAD*1.35;return a};
    m.net(1,7,(u,v)=>{let a=pt(v)+(u-.5)*2*w/RAD*1.0;a=Math.max(gap-.01,Math.min(TAU-gap+.01,a));return[Math.sin(a)*(R-.012),v*H+(u-.5)*0,Math.cos(a)*(R-.012)]},(u,v)=>[a0*3+u*.05,v*1.4],{flip:1,ao:(u,v)=>.62+.38*v});
    for(const e of[0,1])m.net(1,7,(u,v)=>{let a=pt(v)+(e-.5)*2*w/RAD;a=Math.max(gap-.01,Math.min(TAU-gap+.01,a));const q_=R-.012+(e?1-u:u)*.016;return[Math.sin(a)*q_,v*H,Math.cos(a)*q_]},(u,v)=>[a0*3+u*.02,v*1.4],{ao:(u,v)=>.45+.3*v})}
  // уықтар и басқұр
  const U=64;for(let i=0;i<U;i++){const a=(i+.5)/U*TAU;m.ink({mat:WOOD,a:q.uyq,b:[74,24,18],gl:.22});m.tube(ROOF.map(([R,y],k)=>[Math.sin(a)*(R-.012),y,Math.cos(a)*(R-.012)]),t=>.0165-.004*t,5,{open:1,su:.1})}
  for(const[y0,y1,t,c,su]of[[1.20,1.47,'basqur',q.band,26],[1.55,1.62,'irek',q.band2,60]]){m.ink({mat:WOVEN,tile:t,a:c[0],b:c[1],d:c[2]});m.net(72,3,(u,v)=>{const a=MIX(gap*(y0<1.4?1:0),TAU-gap*(y0<1.4?1:0),1-u),y=MIX(y0,y1,v),R=(y<1.36?RAD:roofAt(y))-.034;return[Math.sin(a)*R,y,Math.cos(a)*R]},(u,v)=>[u*su,1-v],{ao:()=>.92})}
  // желбау: цветные ленты с кистями от шаңырақа по куполу
  for(let k=0;k<6;k++){const a0=(k+.5)/6*TAU,c=k&1?q.c[0]:q.c[1];m.ink({mat:WOVEN,tile:'irek',a:c,b:q.c[2],d:WHI});m.net(1,8,(u,v)=>{const p=ROOF[10-Math.round(v*8)],a=a0+(u-.5)*.075/Math.max(.6,p[0])*1.0,R=p[0]-.05,sag=.035*Math.sin(v*Math.PI);return[Math.sin(a)*R,p[1]-.03-sag,Math.cos(a)*R]},(u,v)=>[v*16,u]);const p=ROOF[2];m.ink({mat:FUR,a:c,b:c});m.at(pose(Math.sin(a0)*(p[0]-.06),p[1]-.17,Math.cos(a0)*(p[0]-.06)),m=>m.lathe([[.004,.0],[.022,.02],[.017,.09],[.011,.13],[.004,.15]],8))}
  // шаңырақ: обод и перекладины дугой
  m.ink({mat:WOOD,a:q.uyq,b:[74,24,18],gl:.25});m.tube(Array.from({length:33},(_,i)=>{const a=i/32*TAU;return[Math.sin(a)*.90,3.03,Math.cos(a)*.90]}),.045,8,{open:1,flat:1.5});
  for(const s of[0,1])for(const k of[-1,0,1]){const P=[];for(let i=0;i<=10;i++){const t=i/10*2-1,w=Math.sqrt(1-(k*.24)**2)*.90,x=t*w,z=k*.24*.90*(1);P.push(s?[x,3.05+.26*(1-t*t)-.0,z]:[z,3.05+.26*(1-t*t)+.02,x])}m.tube(P,.021,6)}
  // түндік прикрывает половину отверстия
  m.ink({mat:FELT,a:q.felt,b:WHI});m.net(10,6,(u,v)=>{const x=(u-.5)*2.1,z=-1.02+v*(.30+.6*q.tund),R=Math.hypot(x,z);return[x,3.11+.27*Math.max(0,1-R*R/.9)+.02*Math.sin(u*9),z]},(u,v)=>[u*2,v],{ao:()=>.8});
  // дверь: косяки, порог, притолока и две створки, распахнутые наружу
  m.ink({mat:WOOD,tile:'oyma',a:[122,64,34],b:[84,40,22],d:[62,30,18],gl:.2});const zd=Math.sqrt(RAD*RAD-DOOR.w*DOOR.w)+.03;
  for(const s of[-1,1])m.at(pose(s*(DOOR.w+.055),0,zd-.02),m=>m.box(.11,DOOR.h+.07,.34,{uv:3.4,bev:.012}));m.at(pose(0,DOOR.h+.02,zd-.02),m=>m.box(DOOR.w*2+.24,.12,.36,{uv:3.4,bev:.012}));m.at(pose(0,0,zd-.02),m=>m.box(DOOR.w*2+.05,.075,.30,{uv:3.4,bev:.012}));
  for(const s of[-1,1])m.in('esik'+s,m=>{m.at(shift(-s*DOOR.w/2,0,0),m=>{m.ink({mat:WOOD,tile:'oyma',a:[128,52,34],b:[196,150,70],d:[62,30,18],gl:.2});m.box(DOOR.w-.01,DOOR.h-.05,.035,{uv:2.13,bev:.006})})});
}
// ковры и подстилки
function rug(m,w,l,o){ // лежит от середины: w по x, l по z
  const b=o.bw??.17,h=o.h??.014,c=o.c,f=o.f||{},X=w/2,Z=l/2,s=o.s||.62,W=o.mat??FELT;const nx=Math.max(2,Math.round(w/.22)),nz=Math.max(2,Math.round(l/.22)),wav=(x,z)=>h+.0024*Math.sin(x*7+z*3+(o.q||0))+.0018*Math.sin(z*9-x*4);
  const flat=(x0,x1,z0,z1,uv,ny=nz,n_=nx)=>m.net(n_,ny,(u,v)=>{const x=MIX(x0,x1,u),z=MIX(z1,z0,v);return[x,wav(x,z),z]},(u,v)=>uv(MIX(x0,x1,u),MIX(z1,z0,v)));
  m.ink({mat:W,tile:o.t||'syrmaq',a:c[0],b:c[1],d:c[2],clip:RIM,...f});flat(-X+b,X-b,-Z+b,Z-b,(x,z)=>[x/s+(o.q||0)*.37,z/s]);
  if(b>.01){const e=o.e||c;m.ink({mat:W,tile:o.bt||'zhiek',a:e[0],b:e[1],d:e[2],clip:RIM});flat(-X,X,Z-b,Z,(x,z)=>[x/(b*1.15),(Z-z)/b],1);flat(-X,X,-Z,-Z+b,(x,z)=>[x/(b*1.15),(z+Z)/b],1);flat(-X,-X+b,-Z+b,Z-b,(x,z)=>[z/(b*1.15),(x+X)/b],nz,1);flat(X-b,X,-Z+b,Z-b,(x,z)=>[z/(b*1.15),(X-x)/b],nz,1)}
  const e=(x0,z0,x1,z1)=>{const n=Math.max(nx,nz);m.net(n,1,(u,v)=>{const x=MIX(x0,x1,u),z=MIX(z0,z1,u);return[x,v*wav(x,z),z]},(u,v)=>[u*4,v*.05],{ao:(u,v)=>.45+.5*v})};m.ink({mat:FELT,a:(o.e||c)[0].map(v=>v*.7),b:BLK,clip:RIM});e(-X,Z,X,Z);e(X,Z,X,-Z);e(X,-Z,-X,-Z);e(-X,-Z,-X,Z)}
const mat_=(m,w,l,c,t='korpe',h=.05,o={})=>{m.ink({mat:o.mat??SILK,tile:t,a:c[0],b:c[1],d:c[2]||c[1],gl:.12,clip:RIM+.02});m.net(12,16,(u,v)=>{const x=(u-.5)*w,z=(.5-v)*l,e=Math.min(1,Math.min(u,1-u)*w/.05,Math.min(v,1-v)*l/.05);return[x,h*Math.sqrt(Math.max(0,1-(1-e)*(1-e)))+.006*Math.sin(x*11)*Math.sin(z*9)*e,z]},(u,v)=>[(u-.5)*w/(o.s||.5),(.5-v)*l/(o.s||.5)],{ao:(u,v)=>.55+.45*S01(0,.08,Math.min(u,1-u,v,1-v))})}; // көрпеше: узкая стёганая подстилка
// тело под одеялом: высота покрывала над местом (x поперёк, z вдоль от головы к ногам)
const lying=(o={})=>{const s=o.s||1,sd=o.side??1,k=o.bend??.5;const B=[[0,.10,.20,.11,.19],[sd*.02,.36,.17,.12,.15],[sd*.04,.60,.19,.14,.17],[-sd*.10*k,.86,.15,.17,.13],[-sd*.20*k,1.05,.13,.12,.125],[-sd*.05*k,1.26,.10,.20,.10],[sd*.05*k,1.48,.10,.10,.115]];return(x,z)=>{let h=0;x/=s;z/=s;for(const[X,Z,rx,rz,H]of B){const q=((x-X)/rx)**2+((z-Z)/rz)**2;h=Math.max(h,H*1.45*Math.exp(-q*.62))}return h*s}};
function cover(m,w,l,body,c,t,o={}){ // көрпе поверх спящих; z от 0 (плечи) до l
  m.ink({mat:o.mat??SILK,tile:t,a:c[0],b:c[1],d:c[2]||c[1],gl:.10});const h0=o.h??.03,fold=(x,z)=>.010*Math.sin(x*17+z*5)*Math.sin(z*11-x*3)+.007*Math.sin(x*31-z*13);
  m.net(30,34,(u,v)=>{const x=(u-.5)*w,z=(1-v)*l,b=body(x,z),e=Math.min(1,Math.min(u,1-u)*w/.05,v*l/.06),n=S01(0,.10,z);return[x*(1-.02*b),(h0+b+(b>.03?fold(x,z)*(.5+n):fold(x,z)*.4))*(e<1?Math.sqrt(Math.max(0,1-(1-e)*(1-e))):1),z]},(u,v)=>[(u-.5)*w/(o.s||.55),(1-v)*l/(o.s||.55)],{ao:(u,v)=>.80+.20*S01(.02,.16,body((u-.5)*w,(1-v)*l))});
  m.ink({mat:WOVEN,tile:'',a:c[0].map(q=>q*.8+30),b:c[1]});m.net(30,2,(u,v)=>{const x=(u-.5)*w,b=body(x,.0);return[x,h0*.2+b*.96+(1-v)*.0+.028*Math.sin(v*Math.PI),.0-.03*Math.sin(v*Math.PI)+(1-v)*.02]},(u,v)=>[u*4,v],{ao:()=>.8})}
const pillow=(m,w,l,c,h=.13,t='korpe')=>{m.ink({mat:SILK,tile:t,a:c[0],b:c[1],d:c[2]||c[1],gl:.12});m.net(16,10,(u,v)=>{const a=(u-.5)*2,b=(v-.5)*2,e=(1-a**6)*(1-b**6);return[a*w/2*(1-.05*b*b),h*(.10+.90*Math.pow(Math.max(0,e),.42))*(1-.18*Math.exp(-(a*a+b*b)*5)*0),-b*l/2*(1-.05*a*a)]},(u,v)=>[u*w/.4,v*l/.4],{ao:(u,v)=>.6+.4*S01(0,.15,Math.min(u,1-u,v,1-v))})};
