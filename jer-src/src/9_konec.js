// api: страница даёт холст, взгляд, карты земли и всех, кто ходит по аулу
const api=C=>{const pa=Paint(C),ko=Kol(),iz=Iz(),qa=Roll();let pathOf=null,pathI=0,TP=null,foot=null,lit=null,FN=0,LN=0,Y=null,grid=new Map,W=null,T=null,drawn=0,men=[],any=false,L=[];
  const SX=()=>C.sun[0],SZ=()=>C.sun[1];
  // карты страницы: 69×69 единиц вокруг ствола
  const samp=(m,ch,x,z)=>{const u=(x+34.5)/69*FN-.5,v=(z+34.5)/69*FN-.5;if(u<0||v<0||u>=FN-1||v>=FN-1)return-1;const i=u|0,j=v|0,a=u-i,b=v-j,o=(j*FN+i)*ch;return(m[o]*(1-a)+m[o+ch]*a)*(1-b)+(m[o+FN*ch]*(1-a)+m[o+FN*ch+ch]*a)*b};
  const near=(x,z,f,n=2)=>{const i=Math.floor(x/2),j=Math.floor(z/2);for(let a=-n;a<=n;a++)for(let b=-n;b<=n;b++){const l=grid.get((i+a)*4096+j+b);if(l)for(const o of l)f(Y[o],Y[o+1],Y[o+2])}};
  // тень юрты: от заката тянется прочь и расплывается; у самой стены темно со всех сторон
  function dark(x,z){let k=0;near(x,z,(a,b,r)=>{const X=a-x,Z=b-z,d=Math.hypot(X,Z),m=mix(.5,1,sm(.15,.55,r));if(d<r*2)k=1-(1-k)*(1-.50*m*Math.exp(-Math.max(0,d-r)/(.20*r)));const u=X*SX()+Z*SZ();if(u>0&&u<r*5){const s=Math.abs(X*SZ()-Z*SX());k=1-(1-k)*(1-.54*m*sm(r*(1.05+.22*u/r),r*(.62-.06*u/r),s)*(1-sm(r*1.2,r*5,u)))}});
    const d=Math.hypot(x,z),u=-(x*SX()+z*SZ());if(u>0&&u<11){const s=Math.abs(x*SZ()-z*SX());k=1-(1-k)*(1-.60*sm(1.35+.12*u,.55,s)*(1-sm(3,11,u)))}return k}
  const A={v:1,pa,ko,hurry:false,
    ready:src=>pa.ready()||pa.prep(src),reset(){pa.reset()},
    // карты вытоптанного и света: холсты страницы
    ground(f,l){const grab=(s,N,ch)=>{const c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(s,0,0,N,N);const d=x.getImageData(0,0,N,N).data,o=new Uint8Array(N*N*ch);for(let i=0,j=0;i<N*N;i++)for(let q=0;q<ch;q++)o[j++]=d[i*4+q];return o};FN=Math.min(1400,f.width);foot=grab(f,FN,1);if(l){LN=Math.min(700,l.width);lit=grab(l,LN,3)}T?.clear();TP?.clear()},
    // тропинки: от двери к соседним дверям и к очагам. c — холст вытоптанного, он же потом идёт в видеокарту
    // возвращает true, когда дошла до последней юрты
    paths(c,ms=5){if(!W)return true;if(pathOf!==c){pathOf=c;pathI=0}if(pathI>=W.n)return true;const t0=performance.now(),x=c.getContext('2d'),k=c.width/69,f=Y,N=W.n,P=[],door=i=>{const o=i*7,r=f[o+2]*1.34;return[f[o]+Math.sin(f[o+3])*r,f[o+1]+Math.cos(f[o+3])*r]},free=(a,b,i,j)=>{const m=[(a[0]+b[0])/2,(a[1]+b[1])/2],L=Math.hypot(a[0]-b[0],a[1]-b[1]);let ok=true;near(m[0],m[1],(X,Z,r)=>{const u=Math.max(0,Math.min(1,((X-a[0])*(b[0]-a[0])+(Z-a[1])*(b[1]-a[1]))/(L*L||1)));if(Math.hypot(a[0]+(b[0]-a[0])*u-X,a[1]+(b[1]-a[1])*u-Z)<r*1.12)ok=false},L>2.4?2:1);return ok};
      const line=(a,b,s,o)=>{const L=Math.hypot(a[0]-b[0],a[1]-b[1]),n=h2(a[0]*99,b[1]*99,3)-.5,mx=(a[0]+b[0])/2+(b[1]-a[1])*n*.28,mz=(a[1]+b[1])/2-(b[0]-a[0])*n*.28;x.strokeStyle=`rgba(0,0,0,${o})`;x.lineCap='round';for(const w of[1.5,.8]){x.lineWidth=w*.82*s*k;x.beginPath();x.moveTo((a[0]+34.5)*k,(a[1]+34.5)*k);x.quadraticCurveTo((mx+34.5)*k,(mz+34.5)*k,(b[0]+34.5)*k,(b[1]+34.5)*k);x.stroke()}};
      for(;pathI<N;pathI++){if(!(pathI&15)&&performance.now()-t0>ms)return false;const i=pathI,a=door(i),s=W.ell(a[0],a[1]),l=[];const gi=Math.floor(f[i*7]/2),gj=Math.floor(f[i*7+1]/2);const gn=s>.11?2:1;for(let u=-gn;u<=gn;u++)for(let v=-gn;v<=gn;v++){const q=grid.get((gi+u)*4096+gj+v);if(q)for(const o of q){const j=o/7;if(j<=i)continue;const b=door(j),d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(d<17*s)l.push([d,j,b])}}l.sort((p,q)=>p[0]-q[0]);let n=0;for(const[d,j,b]of l){if(n>1)break;if(h2(i,j,5)<.25||!free(a,b,i,j))continue;line(a,b,s,.15);n++}
        for(const[X,Z]of W.fires||[]){const d=Math.hypot(X-a[0],Z-a[1]);if(d<26*s&&d>4*s){const q=1-3.3*s/d,b=[a[0]+(X-a[0])*q,a[1]+(Z-a[1])*q];if(free(a,b,i,-1))line(a,b,s,.18)}}}return true},
    world(o){iz.clear();pathOf=null;W=o;Y=o.f;grid=new Map;for(let i=0;i<o.n*7;i+=7){const k=Math.floor(Y[i]/2)*4096+Math.floor(Y[i+1]/2);let l=grid.get(k);if(!l)grid.set(k,l=[]);l.push(i)}
      const q={ell:o.ell,foot:(x,z)=>{const v=foot?samp(foot,1,x,z):-1;return v<0?1:v/255},lit:(x,z,q)=>{for(let c=0;c<3;c++)q[c]=lit?Math.max(0,samp2(x,z,c)):0},dark};T=Tiles(q);TP=Tiles(q,Planter(q))},
    get men(){return men},get drawn(){return drawn},get cnt(){return pa.cnt},get tiles(){return T},dark,
    // e: eye,F,R,U,lx,ly,qx,qy (раствор взгляда), px — точек в единице на расстоянии 1, lush, men, fires, t, wind, sun, snow, green, kovyl, wet, lit, fire, dim, fog
    frame(e){if(!T||!pa.ready())return 0;men=e.men;any=ko.polar(e.fires,men.filter(p=>p.near),e.t*1.3,W.ell);pa.polar(ko.px);const q=e.lush>=1?1:e.lush>0?1.45:2.1,v={eye:e.eye,F:e.F,R:e.R,U:e.U,lx:e.lx,ly:e.ly,qx:Math.hypot(1,e.lx),qy:Math.hypot(1,e.ly),s0:.16*q,kap:.16*q/4.2,far:e.lush>=1?75:e.lush>0?50:32,w0:.092*Math.sqrt(q),tall:(1-.42*e.tulip)*(1-.18*e.snow),px:1.15/e.px,n0:6,n1:15,ms:A.hurry?1e9:3.5,clock:()=>performance.now()};
      L=T.pick(v,A.hurry?1e9:24);drawn=pa.grass(L,v,e,men);
      // отдельные растения: что из них стоит в это время года. Клетка рисунка, ширина к росту, рост, гибкость
      const s=e.snow,G=e.green,D=e.day,w=1-.45*s,ear=D>150?sm(150,172,D):1-sm(75,112,D),S1=[[3,1.15,w,.9],[4,1.15,e.kovyl,1.5],[5,1.05,(D>110?.45+.55*sm(112,160,D):1-.5*sm(80,112,D))*(1-.3*s),.35],[6,.95,ear*w,.95],[7,1,sm(128,142,D)*(1-sm(205,232,D)),.8],[8,1,e.tulip,.5],[9,1,e.tulip,.5],[10,.95,(D>200?sm(205,250,D):1-sm(70,112,D))*w,.5]],S2=[[.5,.4,.2],[.62,.59,.50],[.36,.40,.33],[mix(.50,.38,G),mix(.40,.42,G),mix(.21,.19,G)],[.9,.8,.1],[.62,.016,.014],[.90,.60,.05],[.34,.24,.15]];
      for(const k of[2,7]){const t=s*.5;S2[k]=S2[k].map((c,i)=>c*(1-t)+[.55,.58,.66][i]*t)}
      const vp={...v,s0:.62*q,kap:.62*q/20,n0:7,n1:18,far:Math.min(60,v.far),ms:2.5},LP=TP.pick(vp,A.hurry?1e9:12);drawn+=pa.grass(LP,vp,e,men,{s1:S1.flat(),s2:S2.flat()});if(qa.L.length)pa.rolls(qa.L,e,W.ell);return drawn},
    // земля: своя программа вместо той, что в небе страницы
    sky(src){return W&&pa.ready()?pa.sky(src):null},bind(p,lit,fire){const e=W.ell;pa.skyBind(p,[e(4,0),e(10,0),e(18,0),e(28,0)],drawn?1:0,lit,fire)},
    // тени на земле: юрты все, люди и звери — кто рядом. Рисуются после земли, поверх травы не ложатся
    shade(e){if(!W||!pa.ready())return;pa.huts(Y,{eye:e.eye,PX:e.px},{sun:e.sun,k:e.k*(1-.25*e.snow)});const S=[];for(const p of men){if(!(p.q>0)||p.bench||p.d>26*p.s)continue;S.push([p.x,p.z,p.r*p.s,Math.min(3.2,p.h*1.5)*p.s,.004*p.s,.50*p.q*e.k*sm(26,16,p.d/p.s)*(1-.3*e.snow),1])}for(const q of qa.L){const s=W.ell(q.x,q.z);S.push([q.x,q.z,q.r*s*.8,q.r*3*s,.004*s,.5*e.k*q.up*(1-q.h),1])}pa.streaks(S,{sun:e.sun});if(e.snow>.3)pa.prints(iz,{sun:e.sun,k:sm(.3,.7,e.snow)*e.k});else iz.clear()},
    // шаг: кто оставил след. e: dt, snow, eye, men — люди страницы, beasts — звери
    step(e){if(e.snow>.3&&e.dt>0)iz.step(e.dt,e.men,e.beasts,e.eye,(x,z,m)=>{let in_=false;if(W)near(x,z,(X,Z,r)=>{const u=x-X,v=z-Z;if(u*u+v*v<(r+m)*(r+m))in_=true},1);return in_});if(W&&e.dt>0)qa.step(Math.min(.1,e.dt),{eye:e.eye,wind:e.wind,amt:sm(246,262,e.day)*(1-sm(318,332,e.day))*(1-sm(.1,.4,e.snow))},near,W.ell)},get qa(){return qa},get iz(){return iz},
    get L(){return L}};
  const samp2=(x,z,c)=>{const u=(x+34.5)/69*LN-.5,v=(z+34.5)/69*LN-.5;if(u<0||v<0||u>=LN-1||v>=LN-1)return 0;const i=u|0,j=v|0,a=u-i,b=v-j,o=(j*LN+i)*3+c;return(lit[o]*(1-a)+lit[o+3]*a)*(1-b)+(lit[o+LN*3]*(1-a)+lit[o+LN*3+3]*a)*b};
  return A};
api.v=1;api.dev={atlas,ns,sm};
