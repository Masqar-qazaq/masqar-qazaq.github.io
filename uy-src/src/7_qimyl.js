/* ---------- движения: кости, руки тянутся к вещам ---------- */
const v3=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],m3=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],k3=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],d3=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],x3=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len3=a=>Math.hypot(...a),n3=a=>k3(a,1/(len3(a)||1)),mix3=(a,b,k)=>a.map((x,i)=>x+(b[i]-x)*k);
// матрицы 3×4 строками: [поворот | сдвиг]
const ID=[1,0,0,0,0,1,0,0,0,0,1,0],RX=a=>{const s=Math.sin(a),c=Math.cos(a);return[1,0,0,0,0,c,-s,0,0,s,c,0]},RY=a=>{const s=Math.sin(a),c=Math.cos(a);return[c,0,s,0,0,1,0,0,-s,0,c,0]},RZ=a=>{const s=Math.sin(a),c=Math.cos(a);return[c,-s,0,0,s,c,0,0,0,0,1,0]};
const T34=(a,b)=>{const o=[];for(let r=0;r<3;r++)for(let c=0;c<4;c++)o.push(a[r*4]*b[c]+a[r*4+1]*b[4+c]+a[r*4+2]*b[8+c]+(c===3?a[r*4+3]:0));return o},P34=(m,p)=>[m[0]*p[0]+m[1]*p[1]+m[2]*p[2]+m[3],m[4]*p[0]+m[5]*p[1]+m[6]*p[2]+m[7],m[8]*p[0]+m[9]*p[1]+m[10]*p[2]+m[11]],D34=(m,p)=>[m[0]*p[0]+m[1]*p[1]+m[2]*p[2],m[4]*p[0]+m[5]*p[1]+m[6]*p[2],m[8]*p[0]+m[9]*p[1]+m[10]*p[2]];
const about=(R,p,to=p)=>{const o=R.slice(),q=D34(R,p);o[3]=to[0]-q[0];o[7]=to[1]-q[1];o[11]=to[2]-q[2];return o}; // поворот вокруг точки p, которая переходит в to
const align=(a,b)=>{a=n3(a);b=n3(b);const v=x3(a,b),c=d3(a,b),k=1/(1+c+1e-6);return[c+v[0]*v[0]*k,v[0]*v[1]*k-v[2],v[0]*v[2]*k+v[1],0,v[0]*v[1]*k+v[2],c+v[1]*v[1]*k,v[1]*v[2]*k-v[0],0,v[0]*v[2]*k-v[1],v[1]*v[2]*k+v[0],c+v[2]*v[2]*k,0]};
const M44=m=>[m[0],m[4],m[8],0,m[1],m[5],m[9],0,m[2],m[6],m[10],0,m[3],m[7],m[11],1]; // в матрицу 4×4 столбцами
function arm(m,Ch,s,to,hint,wr){ // плечо–локоть–кисть: s=1 левая
  const S0=s>0?m.sl:m.sr,E0=s>0?m.el:m.er,H0=s>0?m.hl:m.hr,S=P34(Ch,S0),ua=D34(Ch,m3(E0,S0)),fa=D34(Ch,m3(H0,E0)),A=len3(ua),B=len3(fa);let E,H;
  if(!to){E=v3(S,ua);H=v3(E,fa)}else{let d=m3(to,S),L=len3(d);const mx=(A+B)*.992,mn=Math.abs(A-B)*1.05+.02;if(L>mx){d=k3(d,mx/L);L=mx}else if(L<mn){d=k3(d,mn/L);L=mn}H=v3(S,d);const u=k3(d,1/L),x=(A*A-B*B+L*L)/(2*L),h=Math.sqrt(Math.max(0,A*A-x*x)),k=hint||[s*.75,-.62,-.22];let p=m3(k,k3(u,d3(k,u)));p=n3(p);E=v3(S,v3(k3(u,x),k3(p,h)))}
  const C0=Ch.slice();C0[3]=C0[7]=C0[11]=0;const U=T34(align(ua,m3(E,S)),C0),F=T34(align(fa,m3(H,E)),C0);let W=F;if(wr)W=T34(wr,F);return{U:about(U,S0,S),F:about(F,E0,E),W:about(W,H0,H),H,E,S,d:n3(m3(H,E))}}
// g: lean — наклон вперёд, side — вбок, twist — поворот туловища, hy hp hr — голова, L R — куда кисти (в осях фигуры, метры)
function bones(m,g,t){const pv=[0,m.hip[1]+.03,m.hip[2]-.01],br=Math.sin(t*1.55+(g.ph||0))*.5+.5,Ch=about(T34(T34(RY(g.twist||0),RX((g.lean||0)+.006*br)),RZ(g.side||0)),pv);Ch[7]+=.0035*br*m.h/1.7;const Hd=T34(Ch,about(T34(T34(RY(g.hy||0),RX(g.hp||0)),RZ(g.hr||0)),v3(m.neck,[0,.012,-.004])));
  const l=arm(m,Ch,1,g.L,g.eL,g.wL),r=arm(m,Ch,-1,g.R,g.eR,g.wR);return{J:new Float32Array([...Ch,...Hd,...l.U,...l.F,...l.W,...r.U,...r.F,...r.W]),Ch,Hd,l,r}}
// куда лечь ладони: точка хвата; поворот кисти — в долях «внутрь, вверх, вперёд», одинаково для обеих рук
const AT=(x,y,z)=>{const p=Array.isArray(x)?x:[x,y,z];p.at=1;return p},mixA=(a,b,k)=>AT(mix3(a,b,k)),OL=(n,f,t)=>({n:n&&[-n[0],n[1],n[2]],f:f&&[-f[0],f[1],f[2]],t:t&&[-t[0],t[1],t[2]]}),OR=(n,f,t)=>({n,f,t}),fist_=g=>typeof g==='string'?/^(none|rest|flat|soft)$/.test(g)?0:1:g?1:0;
const rx_=(a,v)=>{const c=Math.cos(a),s=Math.sin(a);return[v[0],v[1]*c-v[2]*s,v[1]*s+v[2]*c]},mixO=(a,b,k)=>({n:mix3(a.n,b.n,k),f:mix3(a.f,b.f,k)});
// живой человек в юрте
class Kisi{
  constructor(d,k,x,z,ry,o={}){Object.assign(this,{d,k,m:C.tiri?.seats?.()&&C.tiri.meas(k)||KISI[k],x,z,y:0,ry,o,s:1,ph:d.r()*9,look:[0,0],eye:0,lid:0,blink:1+d.r()*4,hide:[],gaze:null,shy:.5+d.r()*.5},o);this.C=o.C||{};this.seed=this.ph;this.cold=d.o?.season===0}
  get M(){return pose(this.x,this.y,this.z,this.ry,0,0,this.s)}
  // малыш: место и позу ведёт дело, здесь — взгляд и моргание; телефон не тянет новые тела — малыша просто нет
  wee(t,dt){const T=C.tiri,g=this.act(t,this);let to=g.to||null;const e=this.d.guest;if(e&&!g.busy){const w=t-this.d.came-1.1;if(w>0&&w<3||Math.sin(t*.31+this.ph*3)>.80&&Math.hypot(e[0]-this.x,e[2]-this.z)<3.4)to=e}g.look=to?this.into(to):null;this.blink-=dt;if(this.blink<-.16)this.blink=1.8+((t*7.3+this.ph*13)%1)*4;this.lid=Math.max(g.lid||0,this.blink<0?1-Math.abs(this.blink+.08)/.08:0);const K=dt>0?1-Math.exp(-dt*9):1,L=x=>Math.max(-1,Math.min(1,x));this.eye+=(L(.5*Math.sin(t*.83+this.ph)*(Math.sin(t*.37+this.ph)>.3))-this.eye)*K;this.eyeV=0;this.say=g.say||0;this.smile=g.smile??.45;this.g=g;if(T)this.B=T.sit(this,g,t,dt)}
  out(p){return apply(this.M,p)} // из осей фигуры в оси юрты
  into(p){const c=Math.cos(this.ry),s=Math.sin(this.ry),x=(p[0]-this.x)/this.s,z=(p[2]-this.z)/this.s;return[c*x-s*z,(p[1]-this.y)/this.s,s*x+c*z]}
  hand(w,off=.075){const a=this.B?.[w==='L'?'l':'r'];if(!a)return[0,0,0];return this.out(a.C&&off<.12?a.C:v3(a.H,k3(a.d,off)))} // у новых людей — середина хвата
  // куда в осях фигуры смотрит ось v подвижной вещи; up — развернуть к себе большим пальцем
  way(M,v,up=0){const a=this.into(apply(M,[0,0,0])),b=this.into(apply(M,v));let d=n3(m3(b,a));if(up&&d[0]<0)d=k3(d,-1);return d}
  grab(w,p,off=.085){const q=this.into(p),a=this.B?.[w==='L'?'l':'r'];if(this.m.tiri){q.at=1;return q}return a?m3(q,k3(a.d,off)):q} // где быть запястью, чтобы ладонь легла в точку юрты
  step(t,dt){const m=this.m;if(m.baby)return this.wee(t,dt);const g=this.act?this.act(t,this)||{}:{};
    // взгляд: туда, куда велит занятие, а на гостя поднимают глаза, здороваются кивком и возвращаются к делу
    const d=this.d;let to=g.to||this.gaze,q=.0;if(d.guest&&!g.busy&&!g.sleep){const e=d.guest,far=Math.hypot(e[0]-this.x,e[2]-this.z);const T=t-d.came-this.shy*1.6,w=T>0&&T<3.4?1:Math.sin(t*.23+this.ph*3)>.88-.25*(far<1.6)?1:0;if(w&&far<4.6){to=e;q=1;if(T>.7&&T<1.9&&!g.nohail)g.hp=(g.hp||0)+.26*Math.sin((T-.7)/1.2*Math.PI)}}
    let hy=g.hy||0,hp=g.hp||0,ex=0,ey=0;if(to){const p=this.into(to),n=v3(m.neck,[0,.13,0]);const a=Math.atan2(p[0]-n[0],p[2]-n[2])-(g.twist||0)*.9,b=-Math.atan2(p[1]-n[1],Math.hypot(p[0]-n[0],p[2]-n[2]));const A=Math.atan2(Math.sin(a),Math.cos(a));if(Math.abs(A)<2.0){hy=Math.max(-1.05,Math.min(1.05,A))*(q?1:.92);hp=Math.max(-.55,Math.min(.44,b-(g.lean||0)*.8))+(g.hp||0)*(q?1:.35);ex=A;ey=b-(g.lean||0)*.8;if(!q&&b>.45)g.lid=Math.max(g.lid||0,.45*S01(.45,.8,b))}}
    if(this.still>0){hy*=1-this.still;ex*=1-this.still}
    const f=dt>0?1-Math.exp(-dt*(q||this.still>0?5.5:2.6)):1;this.look[0]+=(hy-this.look[0])*f;this.look[1]+=(hp-this.look[1])*f;if(to&&(ex||ey)){ex=(ex-this.look[0])*2.2;ey=-(ey-this.look[1])*2.4}const K=dt>0?1-Math.exp(-dt*14):1,L=x=>Math.max(-1,Math.min(1,x));this.eye+=(L(ex+.22*Math.sin(t*.7+this.ph)*(Math.sin(t*.31+this.ph)>.5&&!q))-this.eye)*K;this.eyeV=(this.eyeV||0)+(L(ey)-(this.eyeV||0))*K; // глаза приходят раньше головы
    this.blink-=dt;if(this.blink<-.16)this.blink=1.6+((t*7.3+this.ph*13)%1)*4;const lid=g.sleep?1:Math.max(g.lid||0,this.blink<0?1-Math.abs(this.blink+.08)/.08:0);this.lid=g.sleep?1:this.lid+(lid-this.lid)*Math.min(1,dt*40+(dt?0:1));
    g.hy=this.look[0];g.hp=this.look[1];g.ph=this.ph;this.say=g.say||0;this.g=g;const T=m.tiri&&!this.only?C.tiri:null;if(T){this.B=T.sit(this,g,t,dt);return}if(m.nov)return;const m_=m.tiri?KISI[this.k]:m; // телефон не тянет новые тела — те же дела прежними фигурами
    for(const w of['L','R'])if(g[w]?.at){const a=this.B?.[w==='L'?'l':'r'];if(a)g[w]=m3(g[w],k3(a.d,.085))}this.B=bones(m_,g,t);this.grip=[fist_(g.gL),fist_(g.gR)]}
}
const talk=(t,ph,k=1)=>{const a=Math.sin(t*.9+ph)>-.2?1:0;return a*k*Math.max(0,.45*Math.sin(t*9.3+ph)+.35*Math.sin(t*14.7+ph*2)+.25*Math.sin(t*5.1))}; // говорит с паузами
