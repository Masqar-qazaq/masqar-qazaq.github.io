// тени. Вокруг костра — по кругу: для каждого из 256 направлений первый, кто загородил огонь
const KA=256;
function Kol(){const px=new Uint8Array(KA*4*4),near=new Float32Array(KA),end=new Float32Array(KA),dark=new Float32Array(KA);
  // fires: [x,z]; men: {x,z,s,r,h} — место, единиц в метре, полуширина и рост в метрах; t — время, огонь качается и тени с ним
  function polar(fires,men,t,ell){let any=false;px.fill(0);fires.forEach(([fx,fz],k)=>{if(k>2)return;near.fill(99);end.fill(0);dark.fill(0);const s=ell(fx,fz),jx=(Math.sin(t*3.1+k)*.05+Math.sin(t*7.7+k*2)*.03)*s,jz=(Math.cos(t*2.7+k*3)*.05+Math.sin(t*8.9)*.03)*s,hf=.62+.07*Math.sin(t*5.3+k);
      const put=(x,z,r,h,y0)=>{const X=x-fx-jx,Z=z-fz-jz,d=Math.hypot(X,Z);if(d<.3*s||d>8)return;const m=d/s;if(m>11)return;const w=Math.asin(Math.min(.95,r*s/d)),pe=.10+.12/m,c=(Math.atan2(X,Z)/6.2831853+.5)*KA,n=Math.ceil((w+pe)/6.2831853*KA)+1,e=h>hf+.05?99:d*hf/Math.max(.02,hf-h),q=(y0||1)*sm(11,7,m);
          for(let i=-n;i<=n;i++){const g=((Math.round(c)+i)%KA+KA)%KA,o=Math.abs(Math.round(c)+i-c)/KA*6.2831853,v=sm(w+pe*.5,w-pe*.5,o)*q;if(v<=.01)continue;if(v>dark[g]*.6)near[g]=Math.min(near[g],d+.15*r*s);end[g]=Math.max(end[g],e);dark[g]=1-(1-dark[g])*(1-v);any=true}};
      for(const p of men)put(p.x,p.z,p.r,p.h,p.q);
      // где тени нет, расстояние берём у соседа: иначе край тени загнётся
      for(let pass=0;pass<2;pass++)for(let i=0;i<KA;i++){const a=(i+KA-1)%KA,b=(i+1)%KA;if(near[i]>90&&(near[a]<90||near[b]<90)){near[i]=Math.min(near[a],near[b]);end[i]=Math.max(end[a],end[b])}}
      for(let i=0;i<KA;i++){const o=(k*KA+i)*4;px[o]=Math.min(255,near[i]/8*255);px[o+1]=Math.min(255,end[i]/8*255);px[o+2]=Math.min(1,dark[i])*225;px[o+3]=255}});return any}
  return{px,polar}}
// пятна на земле: юрты, люди и звери загораживают закат. aI — место, полуширина, длина; aJ — высота над землёй, насколько темно, близко ли к телу
const KVS=`attribute vec2 aQ;attribute vec4 aI;attribute vec3 aJ;uniform mat4 uM;uniform vec2 uSun;varying vec4 vQ;void main(){float u=aQ.y*.5+.5,w=aI.z*(1.15+.9*u*aI.w/max(aI.z*6.,1e-4)*aJ.z);vec2 p=aI.xy-uSun*(u*aI.w-aI.z*.25)+vec2(uSun.y,-uSun.x)*aQ.x*w*1.5;vQ=vec4(aQ.x*1.5,u,aJ.y,1.);gl_Position=uM*vec4(p.x,aJ.x,p.y,1.);}`;
const KFS=`precision mediump float;varying vec4 vQ;void main(){float a=vQ.z*smoothstep(1.5,.35+.35*(1.-vQ.y),abs(vQ.x))*smoothstep(0.,.10,vQ.y)*(1.-smoothstep(.15,1.,vQ.y));gl_FragColor=vec4(vec3(.05,.07,.13)*a*.18,a);}`;
// тень юрты: у стены темно кругом, а прочь от заката тянется и расплывается. Та же мера, что в dark() у травы
const YVS=`attribute vec2 aQ;attribute vec4 aI;uniform mat4 uM;uniform vec3 uE;uniform vec2 uSun;uniform float uPx;varying vec3 vQ;void main(){float r=aI.z,d=length(vec3(aI.x,0.,aI.y)-uE),u=aQ.y>0.?5.:-1.9,s=aQ.x*2.2;vec2 p=aI.xy-uSun*u*r+vec2(uSun.y,-uSun.x)*s*r;vQ=vec3(s,u,smoothstep(3.,9.,r/d*uPx)*mix(.50,1.,smoothstep(.15,.55,r)));gl_Position=vQ.z<=0.?vec4(2.,2.,2.,1.):uM*vec4(p.x,.0015+.0006*d,p.y,1.);}`;
const YFS=`precision mediump float;varying vec3 vQ;uniform float uK;void main(){float d=length(vQ.xy),a=.50*exp(-max(0.,d-1.)*5.)*(1.-smoothstep(1.5,1.9,d)),u=vQ.y,s=abs(vQ.x);if(u>0.)a=1.-(1.-a)*(1.-.46*smoothstep(1.05+.22*u,.62-.06*u,s)*(1.-smoothstep(1.2,4.9,u)));a*=vQ.z*uK;gl_FragColor=vec4(vec3(.05,.07,.14)*a*.15,a);}`;
