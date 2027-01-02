// следы на снегу: сапоги, копыта и лапы. Кто прошёл рядом, за тем остаётся дорожка и за минуту её заметает
const IZN=1500,IZT=70;
const IVS=`attribute vec2 aQ;attribute vec4 aI;attribute vec4 aJ;uniform mat4 uM;uniform vec2 uSun;varying vec2 vQ,vS;varying vec3 vK;void main(){float c=cos(aI.z),s=sin(aI.z);vec2 q=aQ*vec2(aJ.x,aI.w)*1.35;gl_Position=uM*vec4(aI.x+q.x*c+q.y*s,.0012,aI.y+q.y*c-q.x*s,1.);vQ=aQ*1.35;vS=vec2(uSun.x*c-uSun.y*s,uSun.x*s+uSun.y*c);vK=vec3(aJ.y,aJ.z,0.);}`;
// вид: 0 — сапог (подошва и каблук), 1 — копыто, 2 — лапа
const IFS=`precision mediump float;varying vec2 vQ,vS;varying vec3 vK;void main(){vec2 q=vQ;float d;if(vK.y<.5){float w=mix(.62,.98,smoothstep(-.9,.45,q.y))*(1.-.28*smoothstep(.45,1.,q.y));d=max(length(vec2(q.x/w,max(abs(q.y)-.42,0.)/.58))-1.,-.5);d=max(d,.16-abs(q.y+.36)*1.9);}else if(vK.y<1.5){d=length(q*vec2(1.,.94))-1.;d=max(d,.34-length((q+vec2(0.,.52))*vec2(1.5,1.)));}else{d=length((q+vec2(0.,.34))*vec2(1.35,1.7))-.72;for(int i=0;i<4;i++){float x=(float(i)-1.5)*.46;d=min(d,(length((q-vec2(x,.52-.30*x*x))*vec2(1.,.72))-.21)*1.6);}}
float in_=smoothstep(.10,-.14,d),rim=smoothstep(.42,.10,d)*(1.-in_),s=dot(normalize(q+1e-3),vS);float k=(.40+.20*s)*in_-rim*(.10-.22*max(0.,-s));float a=abs(k)*vK.x;gl_FragColor=k>0.?vec4(vec3(.16,.22,.36)*a*.55,a):vec4(vec3(1.,.95,.92)*a,a);}`;
function Iz(){const D=new Float32Array(IZN*8);let n=0,at=0,T=0;const was=new WeakMap;
  const put=(x,z,a,l,w,k)=>{
    // тропой уже прошли: нога попадает в прежний след, а не рядом с ним, иначе у двери получается сплошная лента
    if(!k)for(let i=0;i<n;i++){const o=i*8;if(D[o+6]||T-D[o+7]>IZT*.8)continue;const X=x-D[o],Z=z-D[o+1];if(X>3*l||X<-3*l||Z>3*l||Z<-3*l)continue;const S=Math.sin(D[o+2]),C=Math.cos(D[o+2]);if(Math.abs(X*C-Z*S)<1.3*w&&Math.abs(X*S+Z*C)<1.8*l&&Math.abs(Math.sin(a-D[o+2]))<.55){D[o+7]=Math.max(D[o+7],T-.3);return}}
    const o=at*8;D[o]=x;D[o+1]=z;D[o+2]=a;D[o+3]=l;D[o+4]=w;D[o+5]=0;D[o+6]=k;D[o+7]=T;at=(at+1)%IZN;n=Math.min(IZN,n+1)};
  return{D,get n(){return n},clear(){n=at=0},
    // люди шагают по фазе p.ph, звери — по копытам b.feet; under(x, z) — под крышей ли это место: там снега нет
    step(dt,men,beasts,eye,under){T+=dt;for(const p of men){if(!(p.am>.12)||Math.hypot(p.x-eye[0],p.z-eye[2])>15*p.s)continue;const k=Math.floor(p.ph/3.14159+.5);if(was.get(p)===k)continue;const first=!was.has(p);was.set(p,k);if(first)continue;const S=Math.sin(p.a),C=Math.cos(p.a),e=(k&1?1:-1)*.085*p.s,f=.16*p.s*Math.min(1.4,p.am);const x=p.x+S*f+C*e,z=p.z+C*f-S*e;if(!under(x,z,.13*p.s))put(x,z,p.a+(k&1?.14:-.14),.135*p.s,.052*p.s,0)}
      for(const b of beasts){if(!b.feet||b.rides||b.lie>.3)continue;let w=was.get(b);if(!w)was.set(b,w=[0,0,0,0]);const C=Math.cos(b.a),S=Math.sin(b.a),k=b.s*b.size,pet=!!b.pet;b.feet.forEach((f,i)=>{const up=f[1]>(pet?.022:.045);if(up)w[i]=1;else if(w[i]){w[i]=0;const r=b.kind==='camel'?.125:pet?.045*Math.max(.5,b.pet*1.4):.075;const x=b.x+(f[0]*C+f[2]*S)*b.s,z=b.z+(f[2]*C-f[0]*S)*b.s;if(!under(x,z,r*k))put(x,z,b.a,r*(pet?1.15:1)*k,r*k,pet?2:b.kind==='camel'?2:1)}})}},
    // насколько виден каждый след
    fade(k){for(let i=0;i<n;i++){const o=i*8,a=T-D[o+7];D[o+5]=a>IZT?0:k*sm(0,.25,a)*(1-sm(IZT*.45,IZT,a))}return n}}}
