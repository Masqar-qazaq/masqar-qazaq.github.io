/* верхом: камера за спиной, левый круг — шаг, рысь, галоп, правый — поворот */
const REIN=.17,BACK=()=>(w<h?4.7:5.3),kitted=()=>!!(malKit&&flock===aul&&oiynKit?.guest&&played===plays);
const bring=(x,z,a)=>{const s=ell(x,z);atym={of:aul,x,z,a,s,v:0,w:0,on:true,hide:false,still:0,whip:0,hi:0,near:around(x,z,s),nt:0,g:0}};
// корни, через которые конь не перешагнёт: выше четверти метра. Считаем один раз на дерево
function roots_(){if(!T?.roots)return[];if(T.roots.O)return T.roots.O;const L=[];for(const{P}of T.roots){let u=99,v=99;for(const[X,Y,Z,r]of P){const top=Y+r*1.15;if(top<.065||Math.hypot(X,Z)<1.2||Math.hypot(X-u,Z-v)<.16)continue;u=X;v=Z;L.push([X,Z,Math.min(.45,r*1.1+.03),1])}}return T.roots.O=L}
const around=(x,z,s)=>[...posts_(x,z,26*s),[0,0,1.55],...(Math.hypot(x,z)<6+12*s?roots_():[])];
// сколько места за спиной: камера не заходит в юрту и в ствол
function spare(H,a,D){const s=H.s,S=Math.sin(a),C=Math.cos(a);for(const[cx,cz,r,root]of H.near){if(root||r===HEARTH||r<.2)continue;const X=(cx-H.x)/s,Z=(cz-H.z)/s,R=r/s+.28,d=X*S+Z*C,b=X*C-Z*S;if(d<0||Math.abs(b)>=R)continue;D=Math.min(D,Math.max(1.5,d-Math.sqrt(R*R-b*b)))}return D}
// место камеры за спиной: смотрит на плечи всадника
function behind(H,a,e,D){const s=ell(H.x,H.z),k=Math.cos(e)*D*s,y=(T?turf(H.x,H.z):0)+1.78*s;const X=H.x+Math.sin(a)*k,Z=H.z+Math.cos(a)*k;return[X,Math.max(.62*s,(T?turf(X,Z):0)+.55*s,y+Math.sin(e)*D*s),Z]}
function settle2(q){q.ca=atym.a+Math.PI;q.ca=near2(q.ca,q.a);q.off=0;q.D=spare(atym,q.ca,BACK());q.a=q.ta=q.last=q.ca;q.e=q.te=REIN;atym.on=true;q.t=0;q.w=0;q.deed=null}
// фигура всадника и коня — в oiyn.js
function rider(dt){if(atym&&atym.of!==aul){atym=null;oiynKit?.guest?.(0,null)}if(atym&&kitted())oiynKit.guest(calm&&!atym.v?.016:dt,{x:atym.x,z:atym.z,s:atym.s=ell(atym.x,atym.z),a:atym.a,v:atym.v,w:atym.w,on:atym.on,hide:atym.hide,whip:atym.whip>0,whipT:atym.whip*1.8,hi:atym.hi,look:atym.look||0})}
// что впереди: расстояние до ближайшей преграды по лучу под углом t, метры от груди коня
function clear_(H,O,t){const S=Math.sin(H.a+t),C=Math.cos(H.a+t);let f=40;for(let[x,z,r]of O){const a=x*S+z*C,b=x*C-z*S,l=Math.hypot(x,z);if(l<r)r=Math.max(.1,l-.03);if(a<=0||Math.abs(b)>=r)continue;const d=a-Math.sqrt(r*r-b*b);if(d<f)f=Math.max(0,d)}return f}
const TURN=[0,.18,-.18,.38,-.38,.62,-.62,.9,-.9,1.2,-1.2,1.6,-1.6,2.1,-2.1];
function gallop(dt){const q=fly,H=atym;if(!H||H.of!==aul){atym=null;q.way=1;q.g=[0,0];q.gy=0;ways();return tread(dt)}const s=H.s=q.s=ell(H.x,H.z);q.t+=dt;wide=Math.min(1,wide+dt/1.3);cam.ox*=Math.exp(-dt*3);cam.oy*=Math.exp(-dt*3);
  const kx=pressing('KeyD','ArrowRight','KeyE')-pressing('KeyA','ArrowLeft','KeyQ'),kw=pressing('KeyW','ArrowUp'),ks=pressing('KeyS','ArrowDown'),turn=Math.max(-1,Math.min(1,curve(stick.r[0])+kx)),push=-stick.l[1];
  H.hold=kw?(H.hold||0)+dt:0;let g=Math.max(push,kw?(pressing('ShiftLeft','ShiftRight')||H.hold>2.3?1:H.hold>.9?.66:.32):0);const busy=g>.12||turn||ks||push<-.3;if(busy&&(flown+=dt)>2.2||q.t>16)$('flyHelp').classList.add('gone');
  // шаг, рысь, галоп: три ступени круга, между ними есть запас, чтобы аллюр не дёргался
  const was=H.g;H.g=g<.12?0:g<(was>1?.40:.46)?1:g<(was>2?.76:.84)?2:3;const u=[0,(g-.12)/.34,(g-.46)/.38,(g-.84)/.16][H.g],e=Math.max(0,Math.min(1,u));let want=[0,.95+.45*e,2.35+.85*e,5.4+3.0*e][H.g];if(H.g===3&&was<3)H.whip=.55;H.whip=Math.max(0,H.whip-dt);
  // куда можно: юрты, костры, ствол, шесты, чужие кони, люди на самом пути
  if((H.nt-=dt)<0){H.nt=.25;H.near=around(H.x,H.z,s)}
  const O=H.near.map(o=>[(o[0]-H.x)/s,(o[1]-H.z)/s,o[2]/s+.78]),F_=[Math.sin(H.a),Math.cos(H.a)];for(const b of malKit?.list||[]){if(b.pet||b===H.b)continue;const X=(b.x-H.x)/s,Z=(b.z-H.z)/s;if(X*X+Z*Z<200)O.push([X,Z,1.25*b.size])}{const R=Math.hypot(H.x,H.z);if(R>38)O.push([H.x/R*(46-R)/s+H.x/R*30,H.z/R*(46-R)/s+H.z/R*30,30])}
  let men=40;if(crew?.of===aul)for(const p of crew.all){if(p.inn!==-1||p.pit>=0)continue;const X=(p.x-H.x)/s,Z=(p.z-H.z)/s,al=X*F_[0]+Z*F_[1],sd=Math.abs(X*F_[1]-Z*F_[0]);if(al<-.5||al>14)continue;if(p.post)O.push([X,Z,1.1]);else{if(al<1.6+H.v*.8&&al>.6)O.push([X,Z,.88]);if(sd<.70&&al>1.05)men=Math.min(men,al-1.45)}}
  const reach=2.4+H.v*1.25,f0=clear_(H,O,0);let th=0,best=f0,turnTo=0;if(f0<reach){let v=-1e9;for(const t of TURN){const f=t?clear_(H,O,t):f0,m=Math.min(f,reach*1.15)/reach-.20*Math.abs(t)+(turn&&Math.sign(t)===-Math.sign(turn)?.22:0)+(t&&H.sd&&Math.sign(t)===H.sd?.10:0);if(m>v){v=m;th=t;best=f}}H.sd=Math.sign(th);turnTo=Math.max(-1.7,Math.min(1.7,th*2.3))*Math.min(1,.45+1.3*(1-f0/reach))}else H.sd=0;
  const top=H.v<.3?1.10:1.42/(1+.135*H.v),ease_=f0<reach?Math.min(1,1.6*(1-f0/reach)+.35):0;let w=-turn*top;w=w*(1-.65*ease_)+turnTo*ease_*(H.v>.25||want?1:0);H.w+=(w-H.w)*(1-Math.exp(-dt*(H.v>4?3.2:4.2)));H.a+=H.w*dt;
  // не влетать: скорость — сколько успеет погасить до преграды
  const room=Math.min(Math.max(f0,Math.min(best,f0+2.5)),men+.45),cap=Math.sqrt(2*4.2*Math.max(0,room-.35));want=Math.min(want,cap+(room>1.2?.5:0));if(push<-.35||ks)want=0;
  const a=want>H.v?(H.v<1.6?1.9:H.v<3.4?2.3:3.1):-(push<-.35||ks||cap<H.v?6.5:3.1);H.v=a>0?Math.min(want,H.v+a*dt):Math.max(want,H.v+a*dt);if(H.v<.03&&!want)H.v=0;
  const x0=H.x,z0=H.z;let x=x0+Math.sin(H.a)*H.v*s*dt,z=z0+Math.cos(H.a)*H.v*s*dt;
  // грудь и круп — два круга: ни тем ни другим сквозь стену
  {const o={ring:1,trunk:1.5,horse:1,men:.72},S=Math.sin(H.a),C=Math.cos(H.a),A=[x+S*.85*s,z+C*.85*s],B=[x-S*.80*s,z-C*.80*s],a=nudge(...A,.46,s,o),b=nudge(...B,.46,s,o);const ax=a[0]-A[0],az=a[1]-A[1],bx=b[0]-B[0],bz=b[1]-B[1];for(const c of malKit?.list||[]){if(c.pet||c===H.b)continue;for(const[P,k]of[[a,0],[b,1]])for(const t of[.5,-.5]){const X=P[0]-c.x-Math.sin(c.a)*t*c.s*c.size,Z=P[1]-c.z-Math.cos(c.a)*t*c.s*c.size,r=.95*s,d=Math.hypot(X,Z)||.001;if(d<r){P[0]+=X/d*(r-d);P[1]+=Z/d*(r-d)}}}
    if(T&&Math.hypot(x,z)<6)for(const[cx,cz,r]of roots_())for(const P of[a,b]){const R=r+.40*s,X=P[0]-cx,Z=P[1]-cz,d=Math.hypot(X,Z)||.001;if(d<R){P[0]+=X/d*(R-d);P[1]+=Z/d*(R-d)}}
    const AX=a[0]-A[0],AZ=a[1]-A[1],BX=b[0]-B[0],BZ=b[1]-B[1],m=Math.hypot(AX,AZ)+Math.hypot(BX,BZ);if(m>1e-7){x+=(AX+BX)/2;z+=(AZ+BZ)/2;const da=((AX-BX)*C-(AZ-BZ)*S)/(1.65*s);H.a+=Math.max(-1.5*dt,Math.min(1.5*dt,da))}}
  H.x=x;H.z=z;if(dt>0&&H.v>.3){const m=((x-x0)*Math.sin(H.a)+(z-z0)*Math.cos(H.a))/s/dt;if(m<H.v*.8)H.v+=(Math.max(0,m)-H.v)*(1-Math.exp(-dt*6))}
  const o=crew?.of===aul&&crew.all.some(p=>p.sl&&p.sal>.3)&&H.v<2.2&&!H.whip?1:0;H.hi+=(o-H.hi)*(1-Math.exp(-dt*3.5));rider(dt);H.b=oiynKit?.me?.b;
  // камера: идёт за конём с мягким отставанием; повернул взгляд пальцем — держится, пока смотришь, потом возвращается за спину
  q.off+=q.ta-q.last;const looking=[...thumbs.values()].some(t=>t.k==='look');q.idle=looking?0:(q.idle||0)+dt;if(q.idle>.9&&H.v>.5){q.off*=Math.exp(-dt*1.3);q.te+=(REIN-q.te)*(1-Math.exp(-dt*.9))}q.off=veer(q.off);
  q.ca+=veer(H.a+Math.PI-q.ca)*(1-Math.exp(-dt*(3.0+.12*H.v)))+H.w*dt*.55*(Math.abs(H.w)>.02?1:0);q.ta=q.last=q.ca+q.off;q.a+=(q.ta-q.a)*(1-Math.exp(-dt*18));q.te=Math.max(-.35,Math.min(1.15,q.te));q.e+=(q.te-q.e)*(1-Math.exp(-dt*16));q.roll+=((calm?0:Math.max(-.045,Math.min(.045,-H.w*H.v*.006)))-q.roll)*(1-Math.exp(-dt*3));q.room=(q.room||0)+(.55+.55*soft01((H.v-3)/5)-(q.room||0))*(1-Math.exp(-dt*1.4));
  const D=spare(H,q.a,BACK()+1.1*soft01((H.v-3)/5));q.D+=(D-q.D)*(1-Math.exp(-dt*(D<q.D?14:2.2)));
  const p=q.p=behind(H,q.a,q.e,q.D);atym.hide=q.D<1.15;q.v=[Math.sin(H.a)*H.v*s,0,Math.cos(H.a)*H.v*s];gst=Object.assign(gst||{},{x:H.x,z:H.z,h:2.35*s,s,v:H.v,a:H.a,fx:F_[0],fz:F_[1],ride:1});look_(q,p);deeds(q,dt);gaitName(H)}
// какой сейчас аллюр — словом над левым кругом
function gaitName(H){const k=H.v<.3?-1:H.v<1.85?0:H.v<4.2?1:2;if(k===H.nm&&H.ln===lang)return;H.nm=k;H.ln=lang;const b=$('gait');b.textContent=k<0?'':L.gait[k];b.classList.toggle('on',k>=0)}
// что можно сделать прямо сейчас: сойти с коня или сесть на него
function deeds(q,dt){if((q.dq=(q.dq||0)-dt)>0)return;q.dq=.15;let d=null;if(q.way===2){atym.still=atym.v<1.1?atym.still+.15:0;if(atym.v<1.8&&(atym.still>.6||portal()))d='getOff'}else if(q.way===1&&atym&&kitted()){const X=atym.x-q.p[0],Z=atym.z-q.p[2],l=Math.hypot(X,Z)/q.s;if(l<2.9&&-(X*Math.sin(q.a)+Z*Math.cos(q.a))/(l*q.s||1)>.45&&!(hutAt>=0&&l>1.9))d='getOn'}if(d!==q.deed){q.deed=d;latch()}}
// есть ли рядом дверь, у которой стоит сойти
const portal=()=>{const f=aul.f,s=atym.s;for(let o=0;o<f.length;o+=7){const r=f[o+2],X=atym.x-f[o]-Math.sin(f[o+3])*r,Z=atym.z-f[o+1]-Math.cos(f[o+3])*r;if(X*X+Z*Z<81*s*s)return true}return false};
const doDeed=()=>{const d=fly?.deed;if(!d||nest?.on||nest?.go)return false;d==='getOff'?getOff():getOn();return true};
// сойти: взгляд подходит к седлу, всадника больше не видно, и мы уже на земле слева от коня; сесть — то же обратно
function getOff(){const q=fly,H=atym;if(!H||q.leap||q.way!==2)return;const s=H.s;let b=null,v=-1e9;const O=posts_(H.x,H.z,4*s),D_=door_(H.x,H.z,s),sd=D_?Math.sign((D_[0]-H.x)*Math.cos(H.a)-(D_[1]-H.z)*Math.sin(H.a)):1;for(const[l,f]of[[1.25,.1],[1.25,-.7],[1.3,.9],[-1.25,.1],[-1.25,-.7],[-1.3,.9],[0,-2.2],[0,2.3]]){const x=H.x+(Math.cos(H.a)*l+Math.sin(H.a)*f)*s,z=H.z+(-Math.sin(H.a)*l+Math.cos(H.a)*f)*s,c=Math.min(.9,room_(x,z,s,O))-(l*sd>0?0:.45)-Math.abs(f)*.06;if(c>v){v=c;b=[x,z]}}q.leap={t:0,T:1.5,to:1,A:[...q.p],a:q.a,e:q.e,Z:b,face:facing(b[0],b[1],H,D_)};q.deed=null;latch()}
// ближняя дверь, перед которой стоим: [x, z] порога или null
function door_(x,z,s){const f=aul.f;let b=null,v=81*s*s;for(let o=0;o<f.length;o+=7){const r=f[o+2],X=f[o]+Math.sin(f[o+3])*r,Z=f[o+1]+Math.cos(f[o+3])*r,d=(x-X)**2+(z-Z)**2;if(d<v&&(x-X)*Math.sin(f[o+3])+(z-Z)*Math.cos(f[o+3])>0){v=d;b=[X,Z]}}return b}
// куда повернуться, сойдя: к этой двери, а если её заслоняет конь или двери рядом нет — вдоль коня и чуть от него
function facing(x,z,H,D){if(D){const a=Math.atan2(x-D[0],z-D[1]),b=Math.atan2(x-H.x,z-H.z);if(Math.abs(veer(a-b))>.95)return a}const l=(x-H.x)*Math.cos(H.a)-(z-H.z)*Math.sin(H.a);return H.a+Math.PI+(l>0?.45:-.45)}
function getOn(){const q=fly;if(!atym||q.leap||q.way!==1)return;q.leap={t:0,T:1.5,to:2,A:[...q.p],a:q.a,e:q.e};q.deed=null;q.g=[0,0];latch()}
function leapOn(dt){const q=fly,H=atym,j=q.leap,s=H.s=q.s=ell(H.x,H.z),gy=T?turf(H.x,H.z):0,top=[H.x-Math.sin(H.a)*.05*s,gy+2.42*s,H.z-Math.cos(H.a)*.05*s];H.v*=Math.exp(-dt*6);H.w*=Math.exp(-dt*6);if(calm)j.t=j.T;j.t+=dt;const u=Math.min(1,j.t/j.T),off=j.to===1,m=.46,end=off?[j.Z[0],(T?turf(...j.Z):0)+EYE*s,j.Z[1]]:null;let p,a,e;
  const A0=H.a+Math.PI;if(off){const aZ=j.face??A0;if(u<m){const k=soft01(u/m);p=j.A.map((v,c)=>v+(top[c]-v)*k);a=j.a+veer(A0-j.a)*k*.6;e=j.e+(.05-j.e)*k;j.b=a}else{const k=soft01((u-m)/(1-m)),up=.18*s*Math.sin(k*3.14159);p=top.map((v,c)=>v+(end[c]-v)*k);p[1]+=up;a=j.b+veer(aZ-j.b)*k;e=.05-.03*k}H.hide=u>.20;if(u>=m)H.on=false}
  else{const P=behind(H,A0,REIN,spare(H,A0,BACK()));if(u<m){const k=soft01(u/m);p=j.A.map((v,c)=>v+(top[c]-v)*k);p[1]+=.25*s*Math.sin(k*3.14159);a=j.a+veer(A0-j.a)*k;e=j.e+(.10-j.e)*k;j.b=a}else{const k=soft01((u-m)/(1-m));p=top.map((v,c)=>v+(P[c]-v)*k);a=j.b+veer(A0-j.b)*k;e=.10+(REIN-.10)*k}H.on=u>=m;H.hide=u<.74}
  q.a=q.ta=a;q.e=q.te=e;q.roll*=Math.exp(-dt*5);q.p=p;q.v=[0,0,0];gst=null;rider(dt);look_(q,p);if(u>=1){q.leap=null;H.hide=false;if(off){H.on=false;H.v=0;H.w=0;q.way=1;q.g=[0,0];q.ph=q.am=0;q.gy=T?turf(p[0],p[2]):0;gaitName({v:0})}else{q.way=2;settle2(q)}ways();tip();latch()}}
