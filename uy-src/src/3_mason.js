/* ---------- мастер: собирает вещи из простых поверхностей. Всё в метрах, пол y=0, дверь на +z, төр на -z ---------- */
const I4=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],mul=(a,b)=>{const o=new Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
const turnY=a=>{const s=Math.sin(a),c=Math.cos(a);return[c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]},turnX=a=>{const s=Math.sin(a),c=Math.cos(a);return[1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]},turnZ=a=>{const s=Math.sin(a),c=Math.cos(a);return[c,s,0,0,-s,c,0,0,0,0,1,0,0,0,0,1]},shift=(x,y,z)=>[1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1],swell=(x,y=x,z=x)=>[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1];
const pose=(x,y,z,ry=0,rx=0,rz=0,s=1)=>{let m=mul(shift(x,y,z),turnY(ry));if(rx)m=mul(m,turnX(rx));if(rz)m=mul(m,turnZ(rz));return s===1?m:mul(m,swell(s))},apply=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]];
const FELT=0,WOVEN=1,SILK=2,WOOD=3,TIN=4,IRON=5,COPPER=6,HIDE=7,FUR=8,COAL=9,REED=10,CLAY=11,MILK=12,NAMES=13,GLOW=14,EARTH=15; // вещества шейдера THING
const rng=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const S01=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},MIX=(a,b,k)=>a+(b-a)*k;
class Mason{
  constructor(){this.cap=1<<14;this.f=new Float32Array(this.cap*10);this.b=new Uint8Array(this.f.buffer);this.n=0;this.g=new Map;this.M=I4;this.part='';this.k={};this.ink({})}
  ink(o){this.k={mat:FELT,gl:0,z:0,tile:'',a:[200,196,186],b:[150,30,34],d:[206,160,60],ao:1,al:255,...o};if(this.k.tile&&!o.z)this.k.z=1;return this} // чем красим дальше
  dye(o){Object.assign(this.k,o);if('tile'in o)this.k.z=o.tile?1:0;return this}
  at(m,fn){const w=this.M;this.M=mul(w,m);fn(this);this.M=w;return this}
  in(part,fn){const w=this.part,M=this.M;this.part=part;this.M=I4;fn(this);this.part=w;this.M=M;return this} // подвижная часть: свои координаты, матрицу даёт сценка
  list(){const k=this.part+'|'+this.k.tile;let g=this.g.get(k);if(!g)this.g.set(k,g=[]);return g}
  v(p,n,u,v,ao=1){if(this.n>=this.cap){this.cap*=2;const f=new Float32Array(this.cap*10);f.set(this.f);this.f=f;this.b=new Uint8Array(f.buffer)}const m=this.M,o=this.n*10,q=o*4,k=this.k,f=this.f,b=this.b;
    let x=m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],y=m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],z=m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14];if(k.clip){const r=Math.hypot(x,z);if(r>k.clip){x*=k.clip/r;z*=k.clip/r}}
    let X=m[0]*n[0]+m[4]*n[1]+m[8]*n[2],Y=m[1]*n[0]+m[5]*n[1]+m[9]*n[2],Z=m[2]*n[0]+m[6]*n[1]+m[10]*n[2];const l=Math.hypot(X,Y,Z)||1;
    f[o]=x;f[o+1]=y;f[o+2]=z;b[q+12]=(X/l+1)*127.5;b[q+13]=(Y/l+1)*127.5;b[q+14]=(Z/l+1)*127.5;b[q+15]=Math.max(0,Math.min(1,ao*k.ao))*255;f[o+4]=u;f[o+5]=v;b[q+24]=k.mat;b[q+25]=k.gl*255;b[q+26]=k.z*255;b[q+27]=0;
    for(let c=0;c<3;c++){b[q+28+c]=k.a[c];b[q+32+c]=k.b[c];b[q+36+c]=k.d[c]}b[q+31]=k.al;b[q+35]=b[q+39]=255;return this.n++}
  // поверхность fn(u,v)→точка; uv(u,v)→место на узоре; нормали — по соседям
  net(nu,nv,fn,uv,o={}){const P=[],W=nu+1;for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++)P.push(fn(i/nu,j/nv));const g=this.list(),base=this.n,at=(i,j)=>P[Math.max(0,Math.min(nv,j))*W+(o.round?((i%nu)+nu)%nu:Math.max(0,Math.min(nu,i)))],s=o.flip?-1:1;
    for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const a=at(i-1,j),b=at(i+1,j);let c=at(i,j-1),d=at(i,j+1);let x=(b[1]-a[1])*(d[2]-c[2])-(b[2]-a[2])*(d[1]-c[1]),y=(b[2]-a[2])*(d[0]-c[0])-(b[0]-a[0])*(d[2]-c[2]),z=(b[0]-a[0])*(d[1]-c[1])-(b[1]-a[1])*(d[0]-c[0]);
        if(Math.hypot(x,y,z)<1e-9&&o.pole)[x,y,z]=o.pole(j/nv).map(q=>q*s);const t=uv?uv(i/nu,j/nv):[i/nu,j/nv];this.v(P[j*W+i],[x*s,y*s,z*s],t[0],t[1],o.ao?o.ao(i/nu,j/nv):1)}
    for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=base+j*W+i,b=a+1,c=a+W,d=c+1;if(s>0)g.push(a,b,d,a,d,c);else g.push(a,d,b,a,c,d)}return this}
  quad(a,b,c,d,ta,tb,tc,td,ao=1){const u=b.map((x,i)=>x-a[i]),w=d.map((x,i)=>x-a[i]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],g=this.list(),o=this.n,A=Array.isArray(ao)?ao:[ao,ao,ao,ao];[[a,ta],[b,tb],[c,tc],[d,td]].forEach(([p,t],i)=>this.v(p,n,t[0],t[1],A[i]));g.push(o,o+1,o+2,o,o+2,o+3);return this}
  // тело вращения: prof=[[r,y],…] снизу вверх
  lathe(prof,n=20,o={}){let L=[0];for(let i=1;i<prof.length;i++)L.push(L[i-1]+Math.hypot(prof[i][0]-prof[i-1][0],prof[i][1]-prof[i-1][1]));const R=Math.max(...prof.map(p=>p[0])),m=prof.length-1,e=o.ell||1;return this.net(n,m,(u,v)=>{const p=prof[Math.round(v*m)],a=u*TAU;return[Math.sin(a)*p[0],p[1],Math.cos(a)*p[0]*e]},(u,v)=>[u*TAU*R*(o.su||1),L[Math.round(v*m)]*(o.sv||1)],{round:1,flip:o.inner,pole:v=>[0,v<.5?-1:1,0],ao:o.ao&&((u,v)=>o.ao[Math.round(v*m)])})}
  // труба по точкам
  tube(path,r,n=7,o={}){const m=path.length-1,R=typeof r==='function'?r:()=>r,F=[];let up=[0,1,0];for(let i=0;i<=m;i++){const a=path[Math.max(0,i-1)],b=path[Math.min(m,i+1)];let d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],l=Math.hypot(...d)||1;d=d.map(x=>x/l);if(i===0&&Math.abs(d[1])>.9)up=[0,0,1];let x=[up[1]*d[2]-up[2]*d[1],up[2]*d[0]-up[0]*d[2],up[0]*d[1]-up[1]*d[0]];l=Math.hypot(...x)||1;x=x.map(q=>q/l);up=[d[1]*x[2]-d[2]*x[1],d[2]*x[0]-d[0]*x[2],d[0]*x[1]-d[1]*x[0]];F.push([x,up])}
    let L=[0];for(let i=1;i<=m;i++)L.push(L[i-1]+Math.hypot(...path[i].map((q,k)=>q-path[i-1][k])));const fl=o.flat||1;this.net(n,m,(u,v)=>{const i=Math.round(v*m),a=u*TAU,q=R(v),c=Math.cos(a)*q,s=Math.sin(a)*q*fl,[x,y]=F[i],p=path[i];return[p[0]+x[0]*c+y[0]*s,p[1]+x[1]*c+y[1]*s,p[2]+x[2]*c+y[2]*s]},(u,v)=>[u*(o.su||.3),L[Math.round(v*m)]*(o.sv||1)],{round:1,ao:o.ao});
    if(!o.open)for(const e of[0,m]){const q=R(e/m);if(q<.002)continue;const g=this.list(),b=this.n,[x,y]=F[e],p=path[e],d=[y[1]*x[2]-y[2]*x[1],y[2]*x[0]-y[0]*x[2],y[0]*x[1]-y[1]*x[0]].map(z=>z*(e?-1:1));this.v(p,d,0,0);for(let i=0;i<=n;i++){const a=i/n*TAU,c=Math.cos(a)*q,s=Math.sin(a)*q*fl;this.v([p[0]+x[0]*c+y[0]*s,p[1]+x[1]*c+y[1]*s,p[2]+x[2]*c+y[2]*s],d,c*3,s*3)}for(let i=0;i<n;i++)e?g.push(b,b+1+i,b+2+i):g.push(b,b+2+i,b+1+i)}return this}
  // ящик со снятой фаской; стоит на полу. o.on: какие грани с узором
  box(w,h,d,o={}){const e=o.bev??Math.min(w,h,d)*.09,X=w/2,Z=d/2,k=o.uv||1,x=X-e,z=Z-e,y0=e,y1=h-e,t=(a,b)=>[a*k,b*k],lo=o.low??.72;const q=(a,b,c,d_,ta,tb,tc,td,A)=>this.quad(a,b,c,d_,ta,tb,tc,td,A);
    q([-x,y0,Z],[x,y0,Z],[x,y1,Z],[-x,y1,Z],t(-x,y0),t(x,y0),t(x,y1),t(-x,y1),[lo,lo,1,1]);q([x,y0,-Z],[-x,y0,-Z],[-x,y1,-Z],[x,y1,-Z],t(-x,y0),t(x,y0),t(x,y1),t(-x,y1),[lo,lo,1,1]);
    q([X,y0,z],[X,y0,-z],[X,y1,-z],[X,y1,z],t(-z,y0),t(z,y0),t(z,y1),t(-z,y1),[lo,lo,1,1]);q([-X,y0,-z],[-X,y0,z],[-X,y1,z],[-X,y1,-z],t(-z,y0),t(z,y0),t(z,y1),t(-z,y1),[lo,lo,1,1]);
    q([-x,h,z],[x,h,z],[x,h,-z],[-x,h,-z],t(-x,-z),t(x,-z),t(x,z),t(-x,z));if(!o.nobottom)q([-x,0,-z],[x,0,-z],[x,0,z],[-x,0,z],t(-x,-z),t(x,-z),t(x,z),t(-x,z),.5);
    const s=(a,b,c,d_)=>q(a,b,c,d_,[0,0],[.1,0],[.1,.01],[0,.01],1);s([-x,y1,Z],[x,y1,Z],[x,h,z],[-x,h,z]);s([x,y1,-Z],[-x,y1,-Z],[-x,h,-z],[x,h,-z]);s([X,y1,z],[X,y1,-z],[x,h,-z],[x,h,z]);s([-X,y1,-z],[-X,y1,z],[-x,h,z],[-x,h,-z]);s([x,y0,Z],[X,y0,z],[X,y1,z],[x,y1,Z]);s([-X,y0,z],[-x,y0,Z],[-x,y1,Z],[-X,y1,z]);s([X,y0,-z],[x,y0,-Z],[x,y1,-Z],[X,y1,-z]);s([-x,y0,-Z],[-X,y0,-z],[-X,y1,-z],[-x,y1,-Z]);return this}
  // мягкий ком: эллипсоид с неровностями
  lump(rx,ry,rz,o={}){const n=o.n||14,m=o.m||9,s=o.seed||1,w=o.wob??.06,p=o.pow||1,P=(c,q)=>Math.sign(c)*Math.pow(Math.abs(c),q);return this.net(n,m,(u,v)=>{const a=u*TAU,b=(v-.5)*Math.PI,q=1+w*(Math.sin(a*2+s+b*3)+Math.sin(a*3+s*2.7-b*2)*.7+Math.sin(b*5+s*4)*.5);return[P(Math.sin(a),p)*P(Math.cos(b),p)*rx*q,P(Math.sin(b),p)*ry*q,P(Math.cos(a),p)*P(Math.cos(b),p)*rz*q]},(u,v)=>[u*rx*4*(o.su||1),v*ry*3*(o.sv||1)],{round:1,pole:v=>[0,v<.5?-1:1,0]})}
}
