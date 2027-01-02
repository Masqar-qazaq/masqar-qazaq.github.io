/* Жер: трава, земля и тени аула. Всё растёт и рисуется на самом телефоне, готовых картинок здесь нет. */
globalThis.JER=(()=>{'use strict';
// мелочи: сглаживание, случай, шум. Шум тот же, что у страницы (rug), только считает его процессор: по нему трава и земля знают одно и то же
const sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)},mix=(a,b,t)=>a+(b-a)*t,cl=x=>x<0?0:x>1?1:x;
const rnd_=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const h2=(x,y,k)=>{let h=Math.imul(x|0,374761393)^Math.imul(y|0,668265263)^Math.imul(k|0,1440662683);h=Math.imul(h^h>>>13,1274126177);h=Math.imul(h^h>>>15,0x2c1b3c6d);return((h^h>>>16)>>>0)/4294967296};
const LAT=(()=>{const r=rnd_(5);return Float32Array.from({length:1024},r)})();
const ns=(x,y)=>{x-=.0625;y-=.0625;const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*u*(u*(u*6-15)+10),b=v*v*v*(v*(v*6-15)+10),i0=i&31,i1=i+1&31,j0=(j&31)*32,j1=(j+1&31)*32;return(LAT[j0+i0]*(1-a)+LAT[j0+i1]*a)*(1-b)+(LAT[j1+i0]*(1-a)+LAT[j1+i1]*a)*b};
// что растёт на этом месте: влага, порода, мелкие пятна. Эта же функция есть в шейдере земли (SOIL_)
const jer_=(x,z,o)=>{o[0]=sm(.34,.66,ns(x*.42+3,z*.42+3)*.5+ns(x*1.7+9,z*1.7+9)*.3+ns(x*.11+5,z*.11+5)*.2);o[1]=ns(x*.85+17,z*.85+17)*.6+ns(x*3.3+2,z*3.3+2)*.4;o[2]=ns(x*6.1+4,z*6.1+4);return o};
// тот же шум, но сложенный по краям: n клеток на кусок
const LATN=(x,y,n)=>{const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*(3-2*u),b=v*v*(3-2*v),w=q=>(q%n+n)%n,g=(p,q)=>h2(w(p),w(q),n);return(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b};
// свет тот же, что у всей сцены: сумерки через час после заката
const FILM=`vec3 film(vec3 c){return pow(1.-exp(-c*3.2),vec3(.4545));}`;
const NIGHT=`const vec3 AMB=vec3(.040,.053,.082),DSK=vec3(.105,.056,.036),HOT=vec3(1.,.47,.15);`;
const FIRE=`float spotf(vec2 q){float r=dot(q,q);return .95/(1.+r*1.15)*exp(-r*.045);}`;
// дымка у земли — та же, что в шейдере неба, иначе даль травы отделится от дали земли
const FOG=`uniform vec4 uFog;uniform vec3 uFogC;vec3 fog(vec3 c,float d){return mix(uFogC,c,exp(-d*uFog.x));}`;
// тень от людей и тахты вокруг костра: для каждого направления — с какого расстояния, до какого и насколько темно
const POLAR=`uniform sampler2D uKol;float kol(vec2 q,float k){float r=length(q);vec4 a=texture2D(uKol,vec2(atan(q.x,q.y)*.15915494+.5,(k+.5)*.25));float n=a.r*8.,f=a.g*8.;return 1.-a.b*smoothstep(n,n+.05,r)*(1.-smoothstep(f*.7,f,r)*step(a.g,.99));}`;
// пучок: aB — место в кустике, высота, край; aC — куда клонится, рост, рисунок (целая часть) и какой он (дробная)
// aI — место, мера (единиц в метре), рост; aJ — поворот, очередь, сухость, тень; aK — свет от юрт, ячейка
const BVS=`precision highp float;
#ifndef SGN
#define SGN 1.
#endif
attribute vec4 aB,aC,aI,aJ,aK;uniform mat4 uM;uniform vec3 uE;uniform vec4 uZ,uW,uSea;uniform vec2 uSun;uniform vec4 uTn;uniform float uLit,uFire,uDim,uFar;uniform sampler2D uRug;varying vec3 vA,vB,vF;varying vec4 vU;
#ifdef NEAR
uniform vec4 uP[10];
#endif
#ifdef PLANT
uniform vec4 uS1[8];uniform vec3 uS2[8];varying vec3 vT;
#endif
#ifdef GUL
varying vec3 vN,vV;
#endif
${NIGHT}${FIRE}uniform vec4 uFog;${POLAR}float ns(vec2 p){return texture2D(uRug,p*.03125).r;}
void main(){
#ifdef PLANT
float vv=floor(aK.a*255.+.5),kk=floor(vv/16.),sp=vv-kk*16.,c=.0094*exp2(kk);vec4 S1=uS1[int(sp+.5)];
#else
float c=.0094*exp2(floor(aK.a*15.+.5));
#endif
float e=aI.z,d=length(vec3(aI.x,0.,aI.y)-uE),need=max(uZ.x*e,uZ.y*d),u=log2(need/c),w=smoothstep(-.75,-.25,u)*(1.-smoothstep(.25,.75,u));
if(uSea.x>.01)w*=1.-uSea.x*mix(.95,.42,smoothstep(.36,.74,ns(aI.xy*1.3+2.)*.6+ns(aI.xy*.37+8.)*.4));w*=(1.-smoothstep(uFar*.55,uFar,d/e))*(1.-smoothstep(uTn.z,uTn.w,uE.y/d));float g=smoothstep(aJ.y*.86,aJ.y*.86+.14,w);if(g<=0.||aI.w<=0.){gl_Position=vec4(2.,2.,2.,1.);return;}
float a=aJ.x*6.2831853,co=cos(a),si=sin(a);mat2 T=mat2(co,-si,si,co);
#ifdef GUL
float t=aB.y,H=aI.w*g*S1.z,kf=floor(aC.w),fw=floor(kf*.25),sd=fract(fw*.37+aJ.x*3.7),pic=S1.x,tl=1.;if(S1.z<.03||fw>floor(fract(aJ.y*7.3)*3.)+.5){gl_Position=vec4(2.,2.,2.,1.);return;}vec2 q=aI.xy+T*aB.xz*H,L=vec2(0.);
#else
#ifdef PLANT
float t=aB.z,H=aI.w*aC.z*g*S1.z,sd=fract(aC.w+aJ.x*3.7),pic=S1.x;float tl=step(4.5,sp)*step(sp,6.5);if(S1.z<.03||tl*aC.w>.55){gl_Position=vec4(2.,2.,2.,1.);return;}vec2 q=aI.xy+T*aB.xy*H;
#else
float t=aB.z,H=aI.w*aC.z*g*uZ.w,sd=fract(aC.w+aJ.x*3.7),pic=floor(aC.w);vec2 q=aI.xy+T*aB.xy*c;
#endif
vec2 L=T*aC.xy;
#endif
float G=ns(q*.9-uW.xy*uW.w*.55)*.62+ns(q*2.7-uW.xy*uW.w*1.25)*.38,fl=sin(uW.w*(5.+4.*sd)+sd*40.)*.05;G=smoothstep(.25,.75,G);vec2 wl=uW.xy*uW.z*(.08+.55*G)*(.75+.5*sd)+vec2(-uW.y,uW.x)*fl*uW.z*(.3+G);
#ifdef PLANT
wl*=S1.w;
#endif
L+=wl;
#ifdef NEAR
for(int i=0;i<10;i++){vec4 k=uP[i];vec2 v=q-k.xy;float r=length(v)/k.z;if(r<1.){float z=1.-r*r;L+=v/(k.z*max(r,.15))*z*1.1;H*=1.-k.w*z;}}
#endif
float l=length(L);L*=min(l,1.15)/max(l,1e-3);l=min(l,1.15);vec2 o=L*H*(.30*t+.70*t*t);vec3 P=vec3(q.x+o.x,H*t*(1.-.40*l*l*t)-.004*e,q.y+o.y);vec3 V=uE-P;float D=length(V);V/=D;
vec2 f=normalize(vec2(V.z,-V.x)+1e-4),n=vec2(sin(sd*6.2831853),cos(sd*6.2831853));n*=sign(dot(n,f)+1e-4);n=normalize(mix(n,f,uFog.y
#ifdef PLANT
+tl*.6
#endif
));
#ifdef PLANT
float tz=1.;
#ifndef GUL
P.xz+=n*aB.w*H*S1.y*.5;
#endif
vT=uS2[int(sp+.5)];if(sp>3.5&&sp<4.5){float z=fract(aJ.y*17.+ns(aI.xy*.6)*2.);vT=z<.36?vec3(.86,.85,.80):z<.72?vec3(.92,.66,.06):vec3(.42,.20,.62);}if(sp>4.5&&sp<6.5){float z=fract(aJ.y*23.);vT=z<.12?vec3(.90,.86,.74):mix(vT,sp<5.5?vec3(.78,.20,.03):vec3(.95,.45,.03),z*z*.8);}
#else
float tz=mix(mix(.60,1.,t),1.,step(1.5,pic));P.xz+=n*aB.w*tz*mix(uZ.z*e*(.8+.4*sd),c*.72,step(1.5,pic))*(.5+.5*g);
#endif
gl_Position=uM*vec4(P,1.);
vU=vec4((mod(pic,4.)+.5+.494*aB.w*tz*sign(fract(sd*9.1)-.5)*SGN)*.25,(floor(pic*.25)+(1.-t)*.985+.008)*.25,clamp(mix(1.04,.24,uSea.y)+(aJ.z-.5)*mix(.5,.95,uSea.y),.02,1.1),t);
// A — что приходит на зелёное и сухое, B — только на верх былинки: закат сквозь неё и огонь
float sh=1.-aJ.w;vec3 S=normalize(vec3(uSun.x,.16,uSun.y));float bk=max(0.,-dot(V,S)),top=smoothstep(.10,.95,t);vec3 li=aK.rgb*aK.rgb;
vA=(AMB*vec3(1.20,1.05,.74)*(.62+.50*t)*(.55+.45*sh)*mix(1.,1.5,uSea.x)+li*uLit*(.55+.75*t))*mix(uTn.x,1.,smoothstep(0.,uTn.y,t))*3.5*uDim;
vec2 f1=P.xz-vec2(1.45,3.55),f2=P.xz-vec2(-3.2,-2.45),f3=P.xz-vec2(3.,-2.55);float s1=spotf(f1),s2=spotf(f2),s3=spotf(f3),s=0.;if(s1>.012)s+=s1*kol(f1,0.);if(s2>.012)s+=s2*kol(f2,1.);if(s3>.012)s+=s3*kol(f3,2.);
vB=(DSK*sh*top*(.55+3.0*bk*bk*bk+.40*max(0.,dot(V,S)))+HOT*uFire*s*(.45+.85*t))*mix(uTn.x,1.,t)*3.5*uDim;vF=vec3(exp(-D*uFog.x),uSea.x*smoothstep(.5,1.,t),0.);
#ifdef GUL
vN=vec3(T*aC.xz,aC.y).xzy;vV=V;vF.z=dot(vN,S);vU=vec4(kf-fw*4.,fract(aC.w)/.45*2.-1.,aB.w,t);
#endif
}`;
// тюльпан вблизи: стебель, листья и шесть лепестков в объёме. vU — что это (0 стебель, 1 лист, 2 лепесток), поперёк −1…1, вдоль 0…1
const GFS=`precision mediump float;varying vec3 vA,vB,vF,vT,vN,vV;varying vec4 vU;uniform vec3 uFogC;${FILM}
void main(){vec3 N=normalize(vN);float s=dot(N,vV)<0.?-1.:1.,ins=.5-.5*s,nl=vF.z*s,tr=0.,u=vU.y,v=vU.z;N*=s;vec3 al;
if(vU.x>1.5){al=vT*(.46+.62*smoothstep(.05,.75,v))*(.94+.06*sin(u*17.+v*4.))+vT*.20*smoothstep(.65,1.,abs(u))*smoothstep(.2,.6,v);al=mix(vec3(.30,.27,.05),al,smoothstep(.03,.22,v));al*=1.-.45*ins;al=mix(al,vec3(.022,.018,.012),ins*(1.-smoothstep(.08,.30,v))*.8);tr=.55;}
else if(vU.x>.5){al=mix(vec3(.160,.205,.080),vec3(.225,.285,.120),abs(u))*(.70+.50*v);al=mix(al,vec3(.27,.34,.16),(1.-smoothstep(0.,.14,abs(u)))*.45);tr=.45;}
else al=mix(vec3(.12,.19,.06),vec3(.25,.21,.10),v);
gl_FragColor=vec4(film(mix(uFogC,al*(vA*(.80+.26*N.y)+vB*(.42+.90*max(0.,nl)+tr*max(0.,-nl))),vF.x)),1.);}`;
const BFS=`precision mediump float;
#ifdef PLANT
varying vec3 vT;
#endif
varying vec3 vA,vB,vF;varying vec4 vU;uniform sampler2D uAt;uniform vec3 uFogC;uniform float uCut;${FILM}
void main(){vec4 k=texture2D(uAt,vU.xy);if(k.a<uCut)discard;float t=vU.w,st=smoothstep(k.g-.12,k.g+.12,vU.z),hu=fract(k.g*5.3);
vec3 gr=mix(mix(vec3(.135,.180,.045),vec3(.185,.200,.065),hu),mix(vec3(.215,.285,.080),vec3(.310,.345,.120),hu),t),sw=mix(mix(vec3(.230,.165,.085),vec3(.290,.225,.125),hu),mix(vec3(.470,.370,.200),vec3(.640,.540,.320),hu),t);
vec3 al=mix(gr,sw,st)*(k.r*k.r*1.55+.12);
#ifdef PLANT
al=mix(al,vT*(k.r*k.r*1.15+.06),k.b);
#endif
al=mix(al,vec3(.60,.66,.76),vF.y*.40*step(.5,fract(k.g*13.7)));gl_FragColor=vec4(film(mix(uFogC,al*(vA+vB),vF.x)),min(1.,k.a*1.3));}`;
const ZHER=`/*жер*/float L2=length(d.xz),t=uE.y/max(-d.y,1e-4);vec2 p=uE.xz+d.xz*t;float R2=dot(p,p),R1=sqrt(R2),G=uSea.y+.28*max(0.,uAir.w);
// мера места: к краю аула юрты, люди и трава мельче
float e=R1<10.?mix(uEl.x,uEl.y,clamp((R1-4.)/6.,0.,1.)):R1<18.?mix(uEl.y,uEl.z,(R1-10.)/8.):mix(uEl.z,uEl.w,clamp((R1-18.)/10.,0.,1.)),tm=t/e;
vec2 f=p*.0144927+.5;float inn=step(max(abs(f.x-.5),abs(f.y-.5)),.498);vec3 L=texture2D(uField,f).rgb*inn;float o=mix(1.,texture2D(uFoot,f).r,inn*uFt),tr=1.-o;L*=L;
float n1=ns(p*.42+3.),n2=ns(p*1.7+9.),n3=ns(p*.11+5.),m=smoothstep(.34,.66,n1*.5+n2*.3+n3*.2),v=ns(p*6.1+4.),far=smoothstep(10.,45.,t),fm=smoothstep(12.,70.,tm);
// кусок степи 3×3 метра, снятый сверху, в двух мерах, и он же покрупнее для дали
float lv=clamp(log2(.25/e),0.,2.),la=2.*floor(lv*.5+.5),lb=2.*floor(lv*.5)+1.,wa=1.-min(1.,abs(lv-la));vec2 s=p*1.3333;
vec4 K=mix(texture2D(uJer,s*exp2(lb)+.37),texture2D(uJer,s*exp2(la)),smoothstep(.40,.60,wa)),C=texture2D(uJer,vec2(s.x*.8-s.y*.6,s.x*.6+s.y*.8)*.21+.61);
K.rb=mix(K.rb,C.rb,.20+.35*fm);vec2 pe=p/e;float rv=ns(pe*.42+1.)*.50+ns(pe*1.25+4.)*.32+K.a*.18,pw=smoothstep(.22,.96,tr+(rv-.5)*1.15*smoothstep(0.,.25,tr)*(1.-.55*smoothstep(.55,1.,tr)));
float z=.5+(.5-m)*.62+(v-.5)*.25+tr*.25,dr=clamp(mix(1.04,.24,G)+(z-.5)*mix(.5,.95,G),.02,1.1),st=smoothstep(K.g-.12-.25*fm,K.g+.12+.25*fm,dr),hu=fract(K.g*5.3);
vec3 gr=mix(mix(vec3(.135,.180,.045),vec3(.185,.200,.065),hu),mix(vec3(.215,.285,.080),vec3(.310,.345,.120),hu),K.b*1.6),sw=mix(mix(vec3(.230,.165,.085),vec3(.290,.225,.125),hu),mix(vec3(.470,.370,.200),vec3(.640,.540,.320),hu),K.b*1.6);
vec3 a=mix(gr,sw,st)*(K.r*K.r*1.75+.10),so=mix(vec3(.190,.142,.095),vec3(.310,.250,.175),clamp(n2*.6+v*.4+pw*.25,0.,1.))*(.45+K.a*.95);float gp=mix(.030,.95,pw);a=mix(so,a,smoothstep(gp-.03-.25*fm,gp+.05+.1*fm,K.b+.06*(1.-pw)*m));
// между былинок темно: сверху трава уже стоит настоящая
a*=1.-.34*(1.-pw)*(1.-smoothstep(40.,75.,tm))*smoothstep(.95,.25,-d.y)*uHas*(1.-uSea.x);
if(uAir.w>.01){float tp=smoothstep(.50,.64,ns(p*.23+7.)*.62+ns(p*.9+2.)*.38)*smoothstep(7.,16.,R1)*uAir.w,dt=mix(smoothstep(.54,.68,ns(p*19.)*.6+ns(p*41.+3.)*.4),.46,smoothstep(14.,60.,t));a=mix(a,mix(vec3(1.95,.10,.055),vec3(1.25,.80,.09),smoothstep(.60,.66,ns(p*.13+4.)))*.30,tp*dt*(1.-.45*far)*(1.-.8*tr)*smoothstep(34.,80.,tm)*.8);}
if(uAir.w<-.01){float fe=-uAir.w*smoothstep(.40,.68,ns(p*.19+11.)*.6+ns(p*.7+3.)*.4)*smoothstep(4.,11.,R1)*(1.-tr);a=mix(a,vec3(.40,.41,.34)*(.55+.9*K.b),fe*.55*(.4+.6*fm));}a*=1.-.32*uSea.w;
// опавший лист под деревом: вблизи каждый лист отдельно, издали — рыжий налёт
if(uSea.z>.01){float li=uSea.z*smoothstep(13.,4.5,R1)*smoothstep(.30,.70,n2*.45+v*.55+.20*(1.-R1*.08));vec3 lc=mix(vec3(.50,.30,.03),vec3(.42,.14,.025),ns(p*21.+7.));float lf=0.;for(int i=0;i<2;i++){vec2 q=pe*(i==0?8.5:11.)+float(i)*7.3,c=floor(q),j=vec2(h1(c+1.7),h1(c+5.3)),w=fract(q)-.5-(j-.5)*.34;float an=h1(c+9.1)*6.283,cs=cos(an),sn2=sin(an);w=vec2(w.x*cs-w.y*sn2,w.x*sn2+w.y*cs)*vec2(1.,1.75+.5*j.x);float r=length(w*vec2(1.-.55*w.x,1.)),k=step(h1(c+3.9),li*.95)*(1.-smoothstep(.25,.30,r));if(k>lf){lf=k;lc=mix(mix(vec3(.66,.43,.05),vec3(.52,.20,.035),j.y),vec3(.30,.17,.075),step(.72,j.x))*(.72+.5*smoothstep(.0,.05,abs(w.y))*(.6+.4*j.y));}}a=mix(a,lc,mix(lf,li*.55,smoothstep(9.,24.,tm)));}
// снег: заметён ветром, сквозь него торчит сухая трава, у огня и на тропах стаял
vec2 P1=p-vec2(1.45,3.55),P2=p-vec2(-3.2,-2.45),P3=p-vec2(3.,-2.55);float s1=spot(P1),s2=spot(P2),s3=spot(P3),cv=uSea.x*1.45;
float sn=smoothstep(1.-cv,1.20-cv,n1*.40+n2*.35+v*.22+.24-.30*tr-1.1*max(0.,s1+s2+s3-.30))*smoothstep(0.,.10,uSea.x),hs=0.,ds=0.;
if(sn>.01){vec2 w=vec2(p.x*.8776-p.y*.4794,p.x*.4794+p.y*.8776);hs=ns(w*vec2(1.1,3.6)+2.)*.60+ns(w*vec2(3.1,8.5)+6.)*.28+ns(p*.7)*.5+K.a*(.05+.22*tr)*(1.-fm);ds=smoothstep(.34,.62,K.b+.14*(m-.5)-.10*n2)*(1.-.5*fm)*(1.-.6*tr)+.10*fm*m;
a=mix(a,mix(vec3(.43,.465,.515)*(.90+.20*K.a),vec3(.30,.235,.15)*(.35+K.r*1.1),clamp(ds,0.,.85)),sn*(1.-.18*pw));}
// неровности: куда падает закат, светлее. Наклон берём по соседним точкам экрана
float h=mix(mix(K.b*.085,K.a*.016,pw),hs*.34,sn)*e;vec2 px=dFdx(p),py=dFdy(p);float hx=dFdx(h),hy=dFdy(h),de=px.x*py.y-px.y*py.x;vec2 gd=abs(de)>1e-12?vec2(hx*py.y-hy*px.y,hy*px.x-hx*py.x)/de:vec2(0.);// у самых ног соседние точки экрана дают лесенку: там наклон берём прямо по картинке земли
float ne=(1.-smoothstep(4.,9.,tm))*(1.-sn);if(ne>.004){float k_=exp2(wa>.5?la:lb),du=max(1./512.,max(length(px),length(py))*1.3333*k_*.6);vec2 q_=s*k_+(wa>.5?0.:.37);vec4 k0=texture2D(uJer,q_),k1=texture2D(uJer,q_+vec2(du,0.)),k2=texture2D(uJer,q_+vec2(0.,du));vec2 hc=vec2(.085*(1.-pw),.016*pw);vec4 k4=texture2D(uJer,vec2(s.x*.6-s.y*.8,s.x*.8+s.y*.6)*k_*2.9+.43);a*=1.+ne*(.95*(k4.r-.42)+.30*(k4.a-.5));gd=mix(gd,vec2(dot(k1.ba-k0.ba,hc),dot(k2.ba-k0.ba,hc))*e*.95*k_/du,ne);}
gd*=min(1.,.9/max(length(gd),1e-4))*(1.-smoothstep(mix(7.,24.,sn),mix(34.,90.,sn),tm));
float su=max(0.,.30-dot(gd,uSun)*.85),u=-dot(p,uSun);if(u>0.)su*=1.-.62*smoothstep(1.35+.12*u,.55,abs(p.x*uSun.y-p.y*uSun.x))*(1.-smoothstep(3.,11.,u));
vec3 l=AMB*mix(vec3(1.20,1.05,.74),vec3(1.75,1.62,1.42),sn)*(.95-.22*pw)*(1.-.30*sn*clamp(length(gd),0.,1.))+DSK*(.30*g3(g0)+su*mix(1.,1.25,sn))+L*uLit*1.05+vec3(.95,.86,.70)*.030*uG*exp(-R2*.014);
if(s1+s2+s3>.01){float b=0.;if(s1>.008)b+=s1*kol(P1,0.)*(1.-.7*dot(gd,-P1/max(length(P1),.05)));if(s2>.008)b+=s2*kol(P2,1.)*(1.-.7*dot(gd,-P2/max(length(P2),.05)));if(s3>.008)b+=s3*kol(P3,2.)*(1.-.7*dot(gd,-P3/max(length(P3),.05)));l+=HOT*uFire*max(b,0.)*mix(1.,.62,sn);}l*=1.-.55*exp(-R2*.32)*min(1.,uG*3.);
l*=1.-.25*far*(1.-.6*sn);l+=vec3(.55,.66,1.)*uAir.y*.55;vec3 hb=mix(haze*.62,vec3(.018,.021,.032)+vec3(.060,.025,.010)*g3(g0),.80);
col=mix(mix(mix(mix(vec3(.0122,.0116,.0132),vec3(.0105,.0165,.0098),G),vec3(.070,.075,.090),uSea.x*.95),hb*(1.+.75*uSea.x),exp(d.y*20.)),a*l*3.5,exp(-t*mix(.0110,.0072,uSea.x)));
// после дождя на вытоптанном стоят лужи, в них небо
if(uSea.w>.04&&pw>.12){float pd=smoothstep(.50,.57,ns(pe*.55+9.)*.62+ns(pe*1.9+3.)*.38)*smoothstep(.12,.55,pw)*smoothstep(.04,.5,uSea.w)*(1.-sn);vec3 w=dusk(atan(-d.y/max(L2,1e-3)),g0)*1.15+HOT*uFire*(s1+s2+s3)*.10+L*uLit*.16;col=mix(col,w,pd*(.45+.55*pow(1.+d.y,3.)));}
if(sn>.4&&t<16.){float sk=h1(floor(p*mix(170.,60.,smoothstep(2.,14.,t))));col+=vec3(.75,.85,1.)*smoothstep(.9965,1.,sk)*(.10+1.2*dot(L,vec3(.33))+.6*(s1+s2+s3)*uFire)*(1.-t/16.)*sn*(1.-ds);}/*жер!*/`;
// трава — узкие карточки, на каждой нарисован пучок былинок (4_atlas.js). aB — место в кустике, высота 0..1, край; aC — куда клонится, рост, какая
// n карточек, k коленцев, R — насколько кустик шире своей ячейки, c0..c1 — какие рисунки брать
function sward(n,k,R,sd,c0,c1){const r=rnd_(sd),V=[],I=[];for(let b=0;b<n;b++){const q=Math.sqrt((b+.5)/n)*R,a=b*2.39996+r()*.9,x=Math.sin(a)*q,z=Math.cos(a)*q,la=a+(r()-.5)*2.8,ln=.06+.40*r()*r()+.16*q/R,h=(.62+.38*r())*(1.06-.22*q/R),s=(c0+(r()*(c1-c0+1)|0)+.02+.96*r()),o=V.length/8;
    for(let j=0;j<=k;j++)for(const e of[-1,1])V.push(x,z,j/k,e,Math.sin(la)*ln,Math.cos(la)*ln,h,s);
    for(let j=0;j<k;j++){const p=o+j*2;I.push(p,p+1,p+2,p+1,p+3,p+2)}}
  return{V:new Float32Array(V),I:new Uint16Array(I)}}
// куст: n карточек веером из одного корня; размеры — в долях роста
function star(n,k,ln,sd){const r=rnd_(sd),V=[],I=[];for(let b=0;b<n;b++){const a=b*6.2831853/n+r()*.6,L=ln*(.6+.8*r()),h=.82+.18*r(),o=V.length/8;for(let j=0;j<=k;j++)for(const e of[-1,1])V.push(Math.sin(a)*.10,Math.cos(a)*.10,j/k,e,Math.sin(a)*L,Math.cos(a)*L,h,(b+.5)/n);for(let j=0;j<k;j++){const p=o+j*2;I.push(p,p+1,p+2,p+1,p+3,p+2)}}return{V:new Float32Array(V),I:new Uint16Array(I)}}
// тюльпан в объёме, размеры в долях роста: куст из трёх цветков. aB — место и сколько вдоль, aC — нормаль и что это: цветок·4 + (0 стебель, 1 лист, 2 лепесток) + поперёк
function gul3(U,VV,S,Q){const V=[],I=[],put=(x,y,z,v,n,k)=>V.push(x,y,z,v,...n,k),nz=a=>{const l=Math.hypot(...a)||1;return a.map(q=>q/l)},net=(o,w,h)=>{for(let j=0;j<h;j++)for(let i=0;i<w;i++){const a=o+j*(w+1)+i;I.push(a,a+1,a+w+1,a+1,a+w+2,a+w+1)}},id=()=>V.length/8;
  const at=(L,t)=>{const x=t*(L.length-1),i=Math.min(L.length-2,x|0);return L[i]+(L[i+1]-L[i])*(x-i)},R=[.011,.062,.086,.094,.090,.080,.074],A=[.55,.80,.92,.95,.88,.64,.05],LV_=VV>3?[0,.14,.32,.52,.72,.89,1]:VV>2?[0,.36,.82,1]:[0,.66,1];
  [[0,0,1,.03,.05,.05],[.20,.05,.82,.13,.02,.30],[-.11,.17,.68,-.08,.11,.0]].forEach(([rx,rz,h,lx,lz,op],f)=>{const ys=h-.212,r=.0125;
    {const o=id();for(let j=0;j<=S;j++)for(let i=0;i<=3;i++){const s=j/S,a=i*2.0944;put(rx+lx*s*s+Math.sin(a)*r*(1-.2*s),ys*s,rz+lz*s*s+Math.cos(a)*r*(1-.2*s),s,[Math.sin(a),0,Math.cos(a)],f*4+.22)}net(o,3,S)}
    for(let q=0;q<(f?2:3);q++){const a=f*1.9+q*2.25+.5,ln=(.84-.15*q)*h,w=.070-.008*q,sx=Math.sin(a),sz=Math.cos(a),o=id(),C=s=>[ln*(.16*s+.46*s*s),ln*(1.08*s-.62*s*s*s)];for(let j=0;j<=Q;j++){const s=j/Q,c=C(s),d=C(Math.min(1,s+.02)),e=C(Math.max(0,s-.02)),td=d[0]-e[0],ty=d[1]-e[1],tl=Math.hypot(td,ty)||1,hw=w*Math.pow(Math.sin(3.1416*Math.min(.985,.13+.87*Math.pow(s,.8))),.85);for(let i=-1;i<=1;i++){const y=c[1]+Math.abs(i)*hw*.42+i*.011*Math.sin(s*8+q*2),x=c[0]-Math.abs(i)*hw*.10,n=nz([-ty/tl*sx-sz*i*.45,td/tl,-ty/tl*sz+sx*i*.45]);put(rx+sx*x+sz*i*hw,y,rz+sz*x-sx*i*hw,s,n,f*4+1+(i*.5+.5)*.44)}}net(o,2,Q)}
    for(let k=0;k<6;k++){const out=k&1,a0=k/6*6.28318+f,o=id(),H=out?.206:.216;for(let j=0;j<=VV;j++)for(let i=0;i<=U;i++){const u=i/U*2-1,v=LV_[j],b=at(A,v),a=a0+u*b,rr=at(R,v)*(out?1:.90)*(1-.10*u*u)*(1+op*v*v*.55)+(out&&v>.8?(v-.8)*.07:0),y=ys+H*v-.014*u*u*v-op*.03*v*v;put(rx+lx+Math.sin(a)*rr,y,rz+lz+Math.cos(a)*rr,v,nz([Math.sin(a0+u*b*1.15),.25-v*.35-op*v*.5,Math.cos(a0+u*b*1.15)]),f*4+2+(u*.5+.5)*.44)}net(o,U,VV)}});
  return{V:new Float32Array(V),I:new Uint16Array(I)}}
// рисунки былинок: клетки 4×4 по 256. R — светлота, G — какая былинка (по ней решается, зелёная она или сухая), B — насколько это колос, пух или лист, A — сама форма.
// 0, 1 — узкий пучок; 2, 3 — широкий куст; 4 — ковыль с пухом; 5 — жусан; 6 — колосья; 7 — мелкие цветы; 8 — тюльпаны; 9 — тюльпаны пошире раскрыты; 10 — сухой құрай; 11 — редкие стебли из-под снега; 12 — қаңбақ
const AW=1024,AH=1024;
function atlas(){const mk=()=>Object.assign(document.createElement('canvas'),{width:AW,height:AH}).getContext('2d',{willReadFrequently:true}),A=mk(),K=mk(),r=rnd_(91);K.fillStyle='rgb(150,128,0)';K.fillRect(0,0,AW,AH);
  const S=256,cell=(i,f)=>{const X=(i%4)*S,Y=(i>>2)*S;for(const c of[A,K]){c.save();c.beginPath();c.rect(X+1,Y+1,S-2,S-2);c.clip();c.translate(X,Y+S)}f();A.restore();K.restore()};
  // былинка: от (x,0) вверх до (x1,y1), сгиб b; w — ширина у корня; l — светлота, g — какая, m — метка
  const blade=(x,x1,y1,b,w,l,g,m=0)=>{const n=12,P=[],Q=[];for(let i=0;i<=n;i++){const t=i/n,px=x+(x1-x)*(t*.35+t*t*.65)+b*t*(1-t),py=-y1*(t*(1.12-.12*t)),u=Math.min(1,t+.06),qx=x+(x1-x)*(u*.35+u*u*.65)+b*u*(1-u)-px,qy=-y1*(u*(1.12-.12*u))-py,d=Math.hypot(qx,qy)||1,h=w*.5*Math.pow(1-t,.62)+.25;P.push([px-qy/d*h,py+qx/d*h]);Q.unshift([px+qy/d*h,py-qx/d*h])}
    for(const[c,f]of[[A,'#fff'],[K,null]]){c.beginPath();P.concat(Q).forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath();if(f)c.fillStyle=f;else{const G=c.createLinearGradient(0,0,0,-y1);G.addColorStop(0,`rgb(${l*.82|0},${g|0},${m|0})`);G.addColorStop(.5,`rgb(${l*.95|0},${g|0},${m|0})`);G.addColorStop(1,`rgb(${l|0},${g|0},${m|0})`);c.fillStyle=G;c.strokeStyle=G;c.lineWidth=2;c.stroke()}c.fill()}
    K.beginPath();P.forEach((p,i)=>i?K.lineTo(...p):K.moveTo(...p));K.strokeStyle=`rgb(${Math.min(255,l*1.12)|0},${g|0},${m|0})`;K.lineWidth=Math.max(.6,w*.16);K.stroke()};
  const any=(a,b)=>a+(b-a)*r();
  const bunch=(n,w,sp,lo)=>()=>{const L=[];for(let i=0;i<n;i++){const u=(i+.5)/n-.5;L.push([S/2+u*sp+any(-6,6),any(lo,1)])}L.sort((a,b)=>b[1]-a[1]);for(const[x,h]of L){const le=(x-S/2)/S;blade(x,Math.max(8,Math.min(S-8,S/2+(x-S/2)*any(1.1,2.7)+any(-26,26))),S*.95*h,any(-16,16),any(w*.7,w*1.15),any(150,235),any(0,255))}};
  cell(0,bunch(17,8.0,S*.40,.40));cell(1,bunch(15,9.0,S*.34,.36));cell(2,bunch(52,4.4,S*.72,.30));cell(3,bunch(46,5.0,S*.78,.28));
  // ковыль: тонкие ости с пухом, все в одну сторону
  cell(4,()=>{for(let i=0;i<22;i++)blade(any(.20,.44)*S,any(.06,.62)*S,any(.24,.50)*S,any(-12,12),3,any(140,220),any(60,255));for(let i=0;i<15;i++){const x=any(.22,.42)*S,x1=(.10+.46*(i+.5)/15)*S+any(-8,8),y=any(.46,.80)*S,ln=any(74,128),up=any(14,44),X2=Math.min(S-8,x1+ln),Y2=y-any(-6,34),cx=x1+ln*.42,cy=y+up*1.5;blade(x,x1,y,any(-8,8),2.2,200,230,60);
      const at=t=>[(1-t)*(1-t)*x1+2*t*(1-t)*cx+t*t*X2,-((1-t)*(1-t)*y+2*t*(1-t)*cy+t*t*Y2)];for(const[c,f,w]of[[A,'rgba(255,255,255,.80)',1.3],[K,'rgb(225,240,255)',4]]){c.strokeStyle=f;c.lineWidth=w;c.beginPath();c.moveTo(x1,-y);c.quadraticCurveTo(cx,-cy,X2,-Y2);c.stroke()}
      for(let q=0;q<150;q++){const t=q/150,[px,py]=at(t),[qx,qy]=at(Math.min(1,t+.02)),d=Math.atan2(qy-py,qx-px),l=(1-.66*t)*any(9,17),an=d+(q%2?.50:-.50)+any(-.2,.2);for(const[c,f,w]of[[A,'rgba(255,255,255,.34)',1],[K,`rgb(${215+40*t|0},240,255)`,3]]){c.strokeStyle=f;c.lineWidth=w;c.beginPath();c.moveTo(px,py);c.lineTo(px+Math.cos(an)*l,py+Math.sin(an)*l);c.stroke()}}}});
  // жусан: серые веточки с мелкими листьями
  cell(5,()=>{for(let i=0;i<15;i++){const x=S*.5+any(-16,16),x1=Math.max(16,Math.min(S-16,S*.5+(i/14-.5)*S*.86+any(-12,12))),y=S*any(.55,.94)*(1-.55*Math.abs(x1/S-.5)),b=any(-20,20);blade(x,x1,y,b,4.2,any(110,160),any(30,90),30);
      for(let q=4;q<34;q++){const t=q/34,px=x+(x1-x)*(t*.35+t*t*.65)+b*t*(1-t),py=-y*(t*(1.12-.12*t)),an=any(-2.9,-.25),ln=any(7,15)*(1.15-.5*t);for(const[c,f]of[[A,'#fff'],[K,`rgb(${any(165,245)|0},${any(30,120)|0},150)`]]){c.save();c.translate(px+Math.cos(an)*ln*.5,py+Math.sin(an)*ln*.5);c.rotate(an);c.beginPath();c.ellipse(0,0,ln*.55+(c===K?1:0),any(1.5,2.5)+(c===K?1:0),0,0,7);c.fillStyle=f;c.fill();c.restore()}}}});
  // колосья на тонких стеблях
  cell(6,()=>{for(let i=0;i<18;i++)blade(any(.34,.66)*S,any(.12,.88)*S,any(.22,.50)*S,any(-14,14),4,any(140,215),any(0,255));for(let i=0;i<8;i++){const x=any(.40,.60)*S,x1=(.14+.72*(i+.5)/8)*S+any(-8,8),y=any(.66,.86)*S,b=any(-10,10);blade(x,x1,y,b,2.8,205,any(120,255),40);const dx=(x1-x)*.55+b*-.5,dl=Math.hypot(dx,y*.9),ux=dx/dl,uy=-y*.9/dl;
      for(let q=0;q<9;q++)for(const s of[-1,1]){const px=x1+ux*q*3.6,py=-y*.995+uy*q*3.6;for(const[c,f]of[[A,'#fff'],[K,`rgb(${any(190,255)|0},${any(170,255)|0},110)`]]){c.save();c.translate(px-uy*s*2.2,py+ux*s*2.2);c.rotate(Math.atan2(uy,ux)+s*.38);c.beginPath();c.ellipse(3,0,4.6+(c===K?1:0),1.3+(c===K?1:0),0,0,7);c.fillStyle=f;c.fill();c.restore()}}}});
  // мелкие степные цветы: цвет даёт место, где растёт
  cell(7,()=>{for(let i=0;i<16;i++)blade(any(.34,.66)*S,any(.12,.88)*S,any(.20,.46)*S,any(-14,14),5,any(130,210),any(140,255));for(let i=0;i<9;i++){const x=any(.42,.58)*S,x1=(.12+.76*(i+.5)/9)*S+any(-8,8),y=any(.44,.88)*S;blade(x,x1,y,any(-10,10),2.8,160,230,0);for(let q=0;q<13;q++){const a=any(0,6.28),d=any(0,11),px=x1+Math.cos(a)*d,py=-y+Math.sin(a)*d*.55;for(const[c,f]of[[A,'#fff'],[K,`rgb(${any(190,255)|0},200,255)`]]){c.beginPath();c.arc(px,py,any(2,3.4)+(c===K?1:0),0,7);c.fillStyle=f;c.fill()}}}});
  // тюльпан Шренка: чашечка из лепестков, низкие волнистые листья. open — насколько раскрыт
  const petal=(x,y,w,h,ro,l0,l1)=>{for(const c of[A,K]){c.save();c.translate(x,y);c.rotate(ro);c.beginPath();c.moveTo(-w*.16,0);c.bezierCurveTo(-w*.62,-h*.18,-w*.66,-h*.72,-w*.04,-h);c.bezierCurveTo(w*.66,-h*.72,w*.62,-h*.18,w*.16,0);c.closePath();if(c===A)c.fillStyle='#fff';else{const G=c.createLinearGradient(-w*.5,0,w*.5,-h*.2);G.addColorStop(0,`rgb(${l0|0},200,255)`);G.addColorStop(.55,`rgb(${l1|0},200,255)`);G.addColorStop(1,`rgb(${l0*.9|0},200,255)`);c.fillStyle=G;c.strokeStyle=G;c.lineWidth=2;c.stroke()}c.fill();
        if(c===K){for(let q=-3;q<4;q++){c.strokeStyle=`rgba(${l1*.72|0},200,255,.35)`;c.lineWidth=1;c.beginPath();c.moveTo(q*w*.045,-h*.06);c.quadraticCurveTo(q*w*.16,-h*.5,q*w*.05,-h*.93);c.stroke()}const G=c.createLinearGradient(0,0,0,-h*.34);G.addColorStop(0,'rgba(96,255,90,.9)');G.addColorStop(1,'rgba(96,255,200,0)');c.fillStyle=G;c.fill()}c.restore()}};
  for(const op of[0,1])cell(8+op,()=>{for(let i=0;i<4;i++){const a=(i-1.5)/1.5,x=S/2+a*9;blade(x,S/2+a*any(66,100)+any(-10,10),any(.30,.56)*S,any(-34,34),any(17,25),any(150,215),235)}
    for(const[u,h,z]of op?[[-.07,.78,1],[.24,.58,.72]]:[[.02,.77,1]]){const x=S/2+u*20,x1=S/2+u*S*.80,y=h*S,b=any(-12,12);blade(x,x1,y,b,7,190,228,0);blade(x,x1,y,b,5.6,210,228,0);const H=(op?56:60)*z,w=(op&&z===1?56:46)*z,t=(x1-x)/S*.5,sp=op&&z===1?.44:.24;petal(x1,-y+2,w*.9,H*.96,t-sp,150,185);petal(x1,-y+2,w*.9,H*.96,t+sp,145,180);petal(x1,-y+2,w*.98,H,t,185,250)}});
  // құрай: ветвистый сухой стебель с семенными головками; стоит с лета до весны
  cell(10,()=>{for(let i=0;i<4;i++){const x=S*.5+any(-8,8),x1=S*(.5+(i-1.5)*.15)+any(-10,10),y=S*any(.62,.93),b=any(-16,16);blade(x,x1,y,b,4.6,150,0,0);for(let q=0;q<9;q++){const t=.34+.66*q/9,px=x+(x1-x)*(t*.35+t*t*.65)+b*t*(1-t),py=y*(t*(1.12-.12*t)),sd=q%2?1:-1,ln=(1.25-t)*any(44,70),X=px+sd*ln*.72,Y=Math.min(S*.97,py+ln*.62);for(const c of[A,K]){c.strokeStyle=c===A?'#fff':'rgb(165,10,0)';c.lineWidth=c===A?1.9:3.6;c.beginPath();c.moveTo(px,-py);c.quadraticCurveTo((px+X)/2+sd*3,-(py+ln*.14),X,-Y);c.stroke()}
        for(let z=0;z<8;z++){const a=any(0,6.28),d=any(0,8);for(const c of[A,K]){c.fillStyle=c===A?'#fff':`rgb(${any(140,235)|0},10,70)`;c.beginPath();c.arc(X+Math.cos(a)*d,-Y+Math.sin(a)*d*.6,any(1.4,2.8)+(c===K?1:0),0,7);c.fill()}}}}});
  cell(11,()=>{for(let i=0;i<19;i++){const u=(i+.5)/19-.5;blade(S/2+u*S*.62+any(-6,6),Math.max(10,Math.min(S-10,S/2+u*S*.86+any(-34,34))),S*any(.34,.96),any(-22,22),any(3,4.8),any(160,235),any(0,160))}});
  cell(12,()=>{const X=S/2,Y=-S/2,R=S*.40;for(let i=0;i<300;i++){const a=any(0,6.28),b=a+any(.7,2.6),q=any(.25,1),p=any(.35,1.06),m=any(-.5,.5),l=any(105,235)*(.55+.45*q);for(const c of[A,K]){c.strokeStyle=c===A?'#fff':`rgb(${l|0},${any(0,40)|0},0)`;c.lineWidth=(c===A?1.5:3)*(1.3-.5*q);c.beginPath();c.moveTo(X+Math.cos(a)*R*q,Y+Math.sin(a)*R*q);c.quadraticCurveTo(X+Math.cos((a+b)/2)*R*m,Y+Math.sin((a+b)/2)*R*m,X+Math.cos(b)*R*p,Y+Math.sin(b)*R*p);c.stroke()}}});
  const a=A.getImageData(0,0,AW,AH).data,k=K.getImageData(0,0,AW,AH).data,o=new Uint8Array(AW*AH*4);for(let i=0;i<o.length;i+=4){o[i]=k[i];o[i+1]=k[i+1];o[i+2]=k[i+2];o[i+3]=a[i+3]}return o}
// земля, увиденная сверху: телефон сам рисует один раз кусок 3×3 метра из тех же былинок и сухой почвы, и этим куском устлана степь.
// R — светлота, G — какая былинка (зелёная или сухая), B — высота, A — почва
const PN=1024,PM=3;
function stems(n,k,sd){const r=rnd_(sd),V=[],I=[];for(let b=0;b<n;b++){const a=b*2.39996+r()*.9,q=Math.sqrt((b+.5)/n),la=a+(r()-.5)*3.4,ln=.35+.75*r(),o=V.length/8;for(let j=0;j<=k;j++){const t=j/k;for(const e of j<k?[-1,1]:[0])V.push(Math.sin(a)*q,Math.cos(a)*q,t,e,Math.sin(la)*ln,Math.cos(la)*ln,.45+.55*r()*0+.55*((b*.618)%1),r()*0+(b*.377+sd*.13)%1)}
    for(let j=0;j<k-1;j++){const p=o+j*2;I.push(p,p+1,p+2,p+1,p+3,p+2)}I.push(o+(k-1)*2,o+(k-1)*2+1,o+k*2)}return{V:new Float32Array(V),I:new Uint16Array(I)}}
const PVS=`precision highp float;attribute vec4 aB,aC,aI,aJ;varying vec3 vC;void main(){float a=aJ.x*6.2831853,co=cos(a),si=sin(a);mat2 T=mat2(co,-si,si,co);float t=aB.z,H=aI.w*aC.z;vec2 L=T*aC.xy,q=aI.xy+T*aB.xy*aI.z,o=L*H*(.25*t+.75*t*t);float l=length(L),y=H*t*(1.-.38*l*l*t);if(aJ.z>.5){o=L*.085*aC.z*t+vec2(-L.y,L.x)*.02*sin(t*2.6+aC.w*6.);y=.002+.005*fract(aC.w*7.7+aJ.y)+.004*t;}vec2 n=vec2(-L.y,L.x)/max(l,.01);q+=o+n*aB.w*.0021*(1.-.6*t*t)*(1.+aJ.w);gl_Position=vec4(q/${PM}.*2.-1.,1.-y/.24,1.);float s=fract(aC.w+aJ.y);vC=vec3((.52+.48*t)*(.66+.34*smoothstep(.0,.11,y))*(.72+.28*fract(s*17.3))*(.88+.12*aB.w),s,y/.24);if(aJ.z>.5)vC=vec3((.42+.40*fract(s*17.3))*(.84+.16*aB.w),s*.10,.040+.02*fract(s*3.1));}`;
const PFS=`precision mediump float;varying vec3 vC;void main(){gl_FragColor=vec4(vC,1.);}`;
// почва: пыль, комочки, мелкие камешки и сухие стебельки. Всё складывается в бесшовный кусок
const SVS=`attribute vec2 aQ;varying vec2 vQ;void main(){vQ=aQ*.5+.5;gl_Position=vec4(aQ,1.,1.);}`;
const SFS=`precision highp float;varying vec2 vQ;uniform sampler2D uRug;float n(float k){return texture2D(uRug,vQ*k).r;}float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float cell(float k,out float id){vec2 p=vQ*k,i=floor(p),f=fract(p);float m=9.;id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 o=vec2(float(x),float(y)),c=mod(i+o,k),r=o+.2+.6*vec2(h1(c+.7),h1(c+9.1))-f;float d=length(r*vec2(1.,.7+.6*h1(c+3.)))/(.16+.62*pow(h1(c+5.),5.));if(d<m){m=d;id=h1(c+2.2);}}return m;}
void main(){float a=n(2.)*.34+n(5.)*.26+n(11.)*.20+n(23.)*.20,id,id2,c=cell(150.,id),c2=cell(310.,id2),g=.34+.50*a+(n(47.)-.5)*.14+(n(97.)-.5)*.10;g*=mix(.72,1.,smoothstep(.36,.50,n(9.)*.5+n(29.)*.5));
g=mix(g,.50+.40*fract(id*9.),smoothstep(1.,.70,c)*step(.86,id)*.85);g*=1.-.35*smoothstep(1.5,1.,c)*smoothstep(.8,1.,c)*step(.86,id);g=mix(g,.40+.34*fract(id2*7.),smoothstep(1.,.6,c2)*step(.5,id2)*.5);gl_FragColor=vec4(g*.7,.5,0.,g);}`;
// земля поделена на клетки: чем дальше от глаз, тем клетка крупнее, а кустиков на экране столько же.
// Уровень k — ячейка .0094·2^k единиц; плитка — 16×16 ячеек. Что где растёт, считаем один раз на плитку
const C0=.0094,CN=16,LV=9,TS=256;
function Tiles(W,plant=null){const all=new Map,tmp=[0,0,0];let age=0;
  // W: ell(x,z) — единиц в метре; foot(x,z) — вытоптано ли (1 — целая трава), lit(x,z,o) — свет юрт, dark(x,z,e) — в тени ли юрты от заката
  function build(k,i,j){if(plant)return plant(k,i,j,age);const c=C0*2**k;let F=new Float32Array(TS*6);const B=new Uint8Array(F.buffer);let n=0;const o=[0,0,0],at=new Int16Array(TS).fill(-1);
    for(let b=0;b<CN;b++)for(let a=0;a<CN;a++){const X=i*CN+a,Z=j*CN+b,x=(X+.12+.76*h2(X,Z,k*7+1))*c,z=(Z+.12+.76*h2(X,Z,k*7+2))*c,e=W.ell(x,z),ft=W.foot(x,z,.35*c);if(ft<.40)continue;jer_(x,z,tmp);
      const m=tmp[0],u=tmp[1],v=tmp[2],ta=sm(.58,.72,ns(x/e*.9+31,z/e*.9+7)); // ta — кочка повыше среди низкой травы
      if(h2(X,Z,k*7+3)>=sm(.30,.95,ft)*(.80+.20*sm(.05,.5,m)))continue;at[b*CN+a]=n;const f=n++*6,y=f*4;F[f]=x;F[f+1]=z;F[f+2]=e;F[f+3]=(.060+.060*m+.055*ta*(.4+m)+.030*v)*e*(.25+.75*sm(.45,1,ft));
      B[y+16]=h2(X,Z,k*7+4)*255;B[y+17]=h2(X,Z,k*7+5)*255;B[y+18]=cl(.5+(.5-m)*.62+(v-.5)*.25+(1-ft)*.25)*255;B[y+19]=W.dark(x,z,e)*255;W.lit(x,z,o);B[y+20]=o[0];B[y+21]=o[1];B[y+22]=o[2];B[y+23]=k*17}
    F=F.slice(0,n*6);return{k,i,j,F,at,n,x:(i+.5)*CN*c,z:(j+.5)*CN*c,R:CN*c*.76,c,e:W.ell((i+.5)*CN*c,(j+.5)*CN*c),age}}
  // какие плитки видны сейчас: v — взгляд, budget — сколько новых можно посчитать за кадр
  function pick(v,budget){age++;const L=[],E=v.eye,Y=E[1],want=[],side=[];
    for(let k=0;k<LV;k++){const c=C0*2**k,sz=CN*c,far=Math.min(v.far*.26,c*1.69/v.kap);if(c*1.69<v.s0*.060)continue;const r=Math.sqrt(Math.max(0,far*far-Y*Y));if(far<=Y)continue;
      for(let i=Math.floor((E[0]-r)/sz);i<=Math.floor((E[0]+r)/sz);i++)for(let j=Math.floor((E[2]-r)/sz);j<=Math.floor((E[2]+r)/sz);j++){const x=(i+.5)*sz,z=(j+.5)*sz,R=sz*.76,H=Math.hypot(x-E[0],z-E[2]),d0=Math.hypot(Math.max(0,H-R),Y),d1=Math.hypot(H+R,Y),key=(k*16384+i+8192)*16384+j+8192;let t=all.get(key);
          const e=t?t.e:W.ell(x,z),n0=Math.max(v.s0*e*.86,v.kap*d0),n1=Math.max(v.s0*e*1.16,v.kap*d1);if(n1<c*.594||n0>c*1.682||d0>v.far*e)continue;
          const X=x-E[0],Z=z-E[2],D=X*v.F[0]-Y*v.F[1]+Z*v.F[2],rr=R+.25*e;const q1=Math.abs(X*v.R[0]-Y*v.R[1]+Z*v.R[2]),q2=Math.abs(X*v.U[0]-Y*v.U[1]+Z*v.U[2]);if(D<-rr||q1>D*v.lx+rr*v.qx||q2>D*v.ly+rr*v.qy){if(t)t.age=Math.max(t.age,age-60);else if(D>-rr*2&&q1<D*v.lx*1.9+rr*3)side.push([d0,k,i,j,key]);continue}
          if(!t){want.push([d0,k,i,j,key]);continue}t.age=age;t.d=d0;if(t.n)L.push(t)}}
    want.sort((a,b)=>a[0]-b[0]);const t0=v.clock();for(let q=0;q<want.length;q++){if(q>=budget||q>2&&v.clock()-t0>v.ms)break;const[d,k,i,j,key]=want[q],t=build(k,i,j);t.d=d;t.age=age;all.set(key,t);if(t.n)L.push(t)}
    // что вот-вот войдёт в кадр, сеем заранее, если осталось время
    if(want.length<budget&&side.length&&v.clock()-t0<v.ms*.5){side.sort((a,b)=>a[0]-b[0]);for(let q=0;q<side.length&&q<6&&v.clock()-t0<v.ms*.8;q++){const[d,k,i,j,key]=side[q],t=build(k,i,j);t.d=d;t.age=age;all.set(key,t)}}
    if(all.size>900){const O=[...all].sort((a,b)=>a[1].age-b[1].age);for(let q=0;q<O.length-600;q++)all.delete(O[q][0])}
    L.sort((a,b)=>a.d-b.d);L.wait=want.length;return L}
  return{pick,clear(){all.clear()},get size(){return all.size},all}}
// отдельные растения: 0 — высокий куст травы, 1 — ковыль, 2 — жусан, 3 — колосья, 4 — цветы, 5 — тюльпаны красные, 6 — жёлтые
function Planter(W){const tmp=[0,0,0],o=[0,0,0];return(k,i,j,age)=>{const c=C0*2**k,at=new Int16Array(TS).fill(-1);let F=new Float32Array(TS*6);const B=new Uint8Array(F.buffer);let n=0;
  for(let b=0;b<CN;b++)for(let a=0;a<CN;a++){const X=i*CN+a,Z=j*CN+b,r=h2(X,Z,k*7+103),x=(X+.1+.8*h2(X,Z,k*7+101))*c,z=(Z+.1+.8*h2(X,Z,k*7+102))*c,e=W.ell(x,z),ft=W.foot(x,z,.5*c);if(ft<.80||r>.94)continue;jer_(x,z,tmp);const m=tmp[0],u=tmp[1],R=Math.hypot(x,z),q=h2(X,Z,k*7+104),w=h2(X,Z,k*7+105);
    const kv=sm(.40,.66,ns(x*.19+11,z*.19+11)*.6+ns(x*.7+3,z*.7+3)*.4)*sm(3,8,R),tu=sm(.46,.62,ns(x*.23+7,z*.23+7)*.62+ns(x*.9+2,z*.9+2)*.38)*sm(5,12,R),gu=sm(.52,.64,ns(x*.8+40,z*.8+40)*.6+ns(x*2.9+8,z*2.9+8)*.4),ju=sm(.50,.60,u)*(1.1-m);
    let s=-1;if(q<kv*.62)s=1;else if(w<tu*.93)s=ns(x*.13+4,z*.13+4)+(w*7%1-.5)*.12>.56?6:5;else if(q<.62&&r<ju*.55)s=2;else if(q>.62&&q<.78&&w<gu*.8)s=4;else if(q>.78&&q<.86&&m>.3)s=3;else if(r<.15+.16*m)s=0;if(s<0)continue;
    at[b*CN+a]=n;const f=n++*6,y=f*4,H=[.24,.50,.27,.46,.24,.27,.26][s]*(.72+.56*h2(X,Z,k*7+106))*(.55+.45*sm(.8,1,ft));F[f]=x;F[f+1]=z;F[f+2]=e;F[f+3]=H*e;B[y+16]=h2(X,Z,k*7+107)*255;B[y+17]=h2(X,Z,k*7+108)*255;B[y+18]=cl(.5+(.5-m)*.62+(tmp[2]-.5)*.25)*255;B[y+19]=W.dark(x,z,e)*255;W.lit(x,z,o);B[y+20]=o[0];B[y+21]=o[1];B[y+22]=o[2];B[y+23]=k*16+s}
  F=F.slice(0,n*6);return{k,i,j,F,at,n,x:(i+.5)*CN*c,z:(j+.5)*CN*c,R:CN*c*.76,c,e:W.ell((i+.5)*CN*c,(j+.5)*CN*c),age}}}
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
// рисование: одна программа на траву, вблизи она ещё и расступается под ногами
function Paint(C){let cnt_=[],gl=null,P={},buf={},tx={},ok=false,M_=[];const CAP=[3200,4200,6000,900,1400,1800,60,220,420],ST=CAP.map(n=>{const F=new Float32Array(n*6);return{F,I:new Uint32Array(F.buffer),B:new Uint8Array(F.buffer)}}),PU=new Float32Array(40),QN=new Float32Array(3200),QT=[],QI=new Uint8Array(3200),QO=new Uint16Array(3200);
  const prog=(vs,fs,def='')=>{const s=(t,x)=>{const q=gl.createShader(t);gl.shaderSource(q,x.startsWith('#ext')?x.replace('\n','\n'+def):def+x);gl.compileShader(q);if(!gl.getShaderParameter(q,gl.COMPILE_STATUS)&&!gl.isContextLost())console.log('жер шейдер',gl.getShaderInfoLog(q));return q},r={p:gl.createProgram(),a:{},u:{}};gl.attachShader(r.p,s(gl.VERTEX_SHADER,vs));gl.attachShader(r.p,s(gl.FRAGMENT_SHADER,fs));gl.linkProgram(r.p);if(!gl.getProgramParameter(r.p,gl.LINK_STATUS)){if(!gl.isContextLost())console.log('жер',gl.getProgramInfoLog(r.p));return null}
    for(let i=0;i<gl.getProgramParameter(r.p,gl.ACTIVE_ATTRIBUTES);i++){const n=gl.getActiveAttrib(r.p,i).name;r.a[n]=gl.getAttribLocation(r.p,n)}for(let i=0;i<gl.getProgramParameter(r.p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(r.p,i).name.replace('[0]','');r.u[n]=gl.getUniformLocation(r.p,n)}return r};
  const load=(k,d,el,dy)=>{const t=el?gl.ELEMENT_ARRAY_BUFFER:gl.ARRAY_BUFFER;buf[k]??=gl.createBuffer();gl.bindBuffer(t,buf[k]);gl.bufferData(t,d,dy?gl.DYNAMIC_DRAW:gl.STATIC_DRAW)};
  // сетки одни на все: травинки ближние, средние, дальние
  const SW=[sward(12,2,.80,3,0,1),sward(10,1,.74,4,0,2),sward(5,1,.60,5,2,3)],ER=[star(5,3,.30,8),star(3,2,.28,9),star(2,1,.24,10)],GU=[gul3(4,6,5,6),gul3(2,3,2,3),gul3(1,2,1,2)];
  // готовимся по кусочку за кадр, чтобы телефон не запнулся: рисунки, программы, сетки, земля сверху
  let st=0,at_=null;const wrap=(l)=>{for(const[p,v]of l)gl.texParameteri(gl.TEXTURE_2D,p,v)},image=(n,d)=>{gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tx[n]=gl.createTexture());gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,...d,0,gl.RGBA,gl.UNSIGNED_BYTE,d.px)};
  const STEP=[()=>{at_??=atlas();cut=gl.getParameter(gl.SAMPLES)>1?.09:.36},()=>P.near=prog(BVS,BFS,'#define NEAR\n'),()=>P.far=prog(BVS,BFS),()=>P.erN=prog(BVS,BFS,'#define NEAR\n#define PLANT\n'),()=>P.erF=prog(BVS,BFS,'#define PLANT\n'),()=>{P.gu=prog(BVS,GFS,'#define NEAR\n#define PLANT\n#define GUL\n');return true},()=>{P.kol=prog(KVS,KFS);P.yu=prog(YVS,YFS);return P.kol&&P.yu},()=>{P.iz=prog(IVS,IFS);P.qa=prog(QVS,BFS);return P.iz&&P.qa},
    ()=>{SW.forEach((m,i)=>{load('sw'+i,m.V);load('sw'+i+'I',m.I,1)});ER.forEach((m,i)=>{load('er'+i,m.V);load('er'+i+'I',m.I,1)});GU.forEach((m,i)=>{load('gu'+(i+3),m.V);load('gu'+(i+3)+'I',m.I,1)});load('quad',new Float32Array([-1,-1,1,-1,-1,1,1,1]));image('kol',Object.assign([KA,4],{px:new Uint8Array(KA*16)}));wrap([[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])},
    ()=>{image('at',Object.assign([AW,AH],{px:at_}));gl.generateMipmap(gl.TEXTURE_2D);wrap([[gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])},()=>{ok=true;return bake()},()=>skyReady()];
  let src_=null,cut=.09;const skyReady=()=>!src_||!!sky(src_);
  let last=0;const ready=()=>!!gl&&gl===C.gl&&st===STEP.length;
  function prep(src){if(!C.gl||!C.many)return false;if(src)src_=src;if(gl!==C.gl){gl=C.gl;P={};buf={};tx={};ok=false;st=0;skyOf=skyP=null;yuOf=null}if(st<0||!C.rug||performance.now()-last<9)return false;if(st<STEP.length){const r=STEP[st]();last=performance.now();if(r===null||r===false){if(!gl.isContextLost()){st=-1;console.log('жер: не вышло')}return false}st++;if(st===STEP.length)at_=null}return st===STEP.length}
  // кусок земли сверху: один раз, по готовности шума страницы
  function bake(){if(tx.top||!C.rug)return tx.top;const a=prog(SVS,SFS),b=prog(PVS,PFS);if(!a||!b)return null;const t=gl.createTexture(),fb=gl.createFramebuffer(),rb=gl.createRenderbuffer();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,PN,PN,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.bindRenderbuffer(gl.RENDERBUFFER,rb);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,PN,PN);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,rb);
    gl.viewport(0,0,PN,PN);gl.disable(gl.BLEND);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(a.p);C.feed(a,buf.quad,8,[['aQ',2,0]]);tex(0,C.rug,a.u.uRug);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    const m=stems(14,4,7),G=62,r=rnd_(12),D=[],N=(x,z)=>ns(x*8/PM,z*8/PM)*0+LATN(x/PM*6,z/PM*6,6)*.55+LATN(x/PM*17+3,z/PM*17+5,17)*.45;const put_=(x,z,...o)=>{for(const X of x<.3?[0,PM]:x>PM-.3?[0,-PM]:[0])for(const Z of z<.3?[0,PM]:z>PM-.3?[0,-PM]:[0])D.push(x+X,z+Z,...o)};for(let j=0;j<G;j++)for(let i=0;i<G;i++){const x=(i+r())/G*PM,z=(j+r())/G*PM,q=N(x,z),k=sm(.30,.66,q),H=.045+.15*k*(.6+.4*r()),y=r(),s=r();if(r()<.62)put_(x,z,.05,.05,r(),r(),1,0);if(r()>.34+.70*k)continue;put_(x,z,.050,H,y,s,0,r()*.5)}
    load('pV',m.V);load('pI',m.I,1);load('pD',new Float32Array(D));gl.colorMask(true,true,true,false);gl.useProgram(b.p);C.feed(b,buf.pV,32,[['aB',4,0],['aC',4,16]]);gl.bindBuffer(gl.ARRAY_BUFFER,buf.pD);for(const[h,o]of[['aI',0],['aJ',16]]){const l=b.a[h];gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,32,o);C.many.vertexAttribDivisorANGLE(l,1)}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buf.pI);C.many.drawElementsInstancedANGLE(gl.TRIANGLES,m.I.length,gl.UNSIGNED_SHORT,0,D.length/8);for(const h of['aI','aJ']){C.many.vertexAttribDivisorANGLE(b.a[h],0);gl.disableVertexAttribArray(b.a[h])}gl.colorMask(true,true,true,true);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(fb);gl.deleteRenderbuffer(rb);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);const an=gl.getExtension('EXT_texture_filter_anisotropic')||gl.getExtension('WEBKIT_EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(6,gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    for(const k of['pV','pI','pD']){gl.deleteBuffer(buf[k]);delete buf[k]}gl.deleteProgram(a.p);gl.deleteProgram(b.p);gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);return tx.top=t}
  let skyOf=null,skyP=null;
  function sky(src){if(!ok||!tx.top)return null;if(skyOf===gl)return skyP;skyOf=gl;skyP=null;const[v,f]=src,a=f.indexOf('else{float t=uE.y/max(-d.y,1e-4),R2='),b=f.indexOf('\nif(uBurst>.004&&d.y<0.)');if(a<0||b<a){console.log('жер: земля страницы другая');return null}
    return skyP=prog(v,'#extension GL_OES_standard_derivatives : enable\n'+f.slice(0,a).replace('void main(){','uniform sampler2D uJer;uniform vec4 uEl;uniform float uHas;'+POLAR+'void main(){')+'else{'+ZHER+'}'+f.slice(b))}
  function skyBind(p,el,has,lit,fire){gl.uniform1f(p.u.uLit,lit);gl.uniform1f(p.u.uFire,fire);tex(6,tx.top,p.u.uJer);tex(7,tx.kol,p.u.uKol);gl.activeTexture(gl.TEXTURE0);gl.uniform4f(p.u.uEl,...el);gl.uniform1f(p.u.uHas,has)}
  function polar(px){gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tx.kol);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,KA,4,gl.RGBA,gl.UNSIGNED_BYTE,px)}
  const tex=(n,t,u)=>{gl.activeTexture(gl.TEXTURE0+n);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(u,n)};
  const SWA=[['aB',4,0],['aC',4,16]],INS=[['aI',4,0],['aJ',4,16,1],['aK',4,20,1]];
  // L — плитки по удалению; v — взгляд; e — время года и свет; men — от кого трава расступается и на кого ложится тень
  function grass(L,v,e,men,plant=0){if(!ready()||!L.length)return 0;const z0=plant?3:0,N=[0,0,0,0,0,0,0,0,0],E=v.eye,Y=E[1]*E[1],at=[],K=v.s0;
    // каждый кустик проверяем отдельно: в кадре ли он и его ли это очередь при таком удалении
    for(const t of L){const F=t.F,I=new Uint32Array(F.buffer),B=new Uint8Array(F.buffer),c=t.c,near=t.d/t.e<20;let mp=null;if(near){mp=t.mp??=new Int32Array(TS);mp.fill(-1);at.push(t)}
      for(let q=0;q<t.n;q++){const f=q*6,x=F[f]-E[0],z=F[f+1]-E[2],en=F[f+2],D=x*v.F[0]-E[1]*v.F[1]+z*v.F[2],rr=c+.2*en;if(D<-rr)continue;const X=x*v.R[0]+z*v.R[2];if(X>D*v.lx+rr*v.qx||-X>D*v.lx+rr*v.qx)continue;const d=Math.sqrt(x*x+z*z+Y),m=d/en;if(m>v.far||E[1]>d*(plant?.97:m<v.n0?.95:m<v.n1?.50:.22))continue;
        const u=Math.log2(Math.max(K*en,v.kap*d)/c),w=sm(-.75,-.25,u)*(1-sm(.25,.75,u));if(w<=B[f*4+17]/255*.86)continue;let l=z0+(m<v.n0?0:m<v.n1?1:2);if(plant&&m<14&&P.gu){const s=B[f*4+23]&15;if((s===5||s===6)&&plant.s1[s*4+2]>.03)l=m<2.4&&N[6]<CAP[6]?6:m<6&&N[7]<CAP[7]?7:N[8]<CAP[8]?8:l}const S=ST[l];if(N[l]>=CAP[l])continue;if(l===z0){QN[N[l]]=m;QT[N[l]]=t;QI[N[l]++]=q;continue}const o=N[l]++*6,J=S.I;S.F[o]=F[f];S.F[o+1]=F[f+1];S.F[o+2]=en;S.F[o+3]=F[f+3];J[o+4]=I[f+4];J[o+5]=I[f+5];if(mp)mp[q]=l<<24|o}}
    // ближние кладём от глаз вдаль: что закрыто, того телефон не красит
    if(N[z0]){const n=N[z0],S=ST[z0];for(let i=0;i<n;i++)QO[i]=i;QO.subarray(0,n).sort((a,b)=>QN[a]-QN[b]);for(let i=0;i<n;i++){const j=QO[i],t=QT[j],f=QI[j]*6,o=i*6,F=t.F,I=t.I??=new Uint32Array(F.buffer);S.F[o]=F[f];S.F[o+1]=F[f+1];S.F[o+2]=F[f+2];S.F[o+3]=F[f+3];S.I[o+4]=I[f+4];S.I[o+5]=I[f+5];if(t.mp)t.mp[QI[j]]=z0<<24|o}}
    if(!N.some(n=>n))return 0;
    // под людьми и зверями в траве темно
    for(const t of at)for(const p of men){if(!(p.q>0))continue;const r=p.r*p.s*1.5+.10*p.s,X=p.x-t.x,Z=p.z-t.z;if(Math.abs(X)>t.R+r||Math.abs(Z)>t.R+r)continue;const c=t.c,i0=Math.max(0,Math.floor((p.x-r)/c)-t.i*CN),i1=Math.min(CN-1,Math.floor((p.x+r)/c)-t.i*CN),j0=Math.max(0,Math.floor((p.z-r)/c)-t.j*CN),j1=Math.min(CN-1,Math.floor((p.z+r)/c)-t.j*CN);
        for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const a=t.at[j*CN+i],g=a<0?-1:t.mp[a];if(g<0)continue;const S=ST[g>>24],o=g&0xffffff,x=S.F[o]-p.x,z=S.F[o+1]-p.z,d=Math.sqrt(x*x+z*z)/r;if(d<1){const y=o*4+19;S.B[y]=Math.min(255,S.B[y]+(255-S.B[y])*(1-d*d)*.75*p.q)}}}
    for(let l=0;l<9;l++)if(N[l])load('ins'+l,ST[l].F.subarray(0,N[l]*6),0,1);PU.fill(0);for(let i=0;i<40;i+=4){PU[i]=1e4;PU[i+2]=1}men.filter(p=>p.d<16*p.s).sort((a,b)=>a.d-b.d).slice(0,10).forEach((p,i)=>{PU[i*4]=p.x;PU[i*4+1]=p.z;PU[i*4+2]=p.r*p.s*1.15;PU[i*4+3]=p.f??.35});
    gl.disable(gl.BLEND);gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);let d=0;for(const near of plant&&(N[6]||N[7]||N[8])?[1,0,2]:[1,0]){const p=near>1?P.gu:plant?near?P.erN:P.erF:near?P.near:P.far;gl.useProgram(p.p);const u=p.u;if(plant){gl.uniform4fv(u.uS1,plant.s1);gl.uniform3fv(u.uS2,plant.s2)}gl.uniformMatrix4fv(u.uM,false,C.M);gl.uniform3fv(u.uE,v.eye);gl.uniform4f(u.uZ,v.s0,v.kap,v.w0,v.tall||1);gl.uniform4f(u.uW,e.wind[0],e.wind[1],e.wind[2],e.t);gl.uniform4f(u.uSea,e.snow,e.green+.28*(e.tulip||0),e.kovyl,e.wet);gl.uniform2fv(u.uSun,e.sun);gl.uniform4f(u.uTn,plant?.35:.55,.80,plant?.62:near?.45:.10,plant?.97:near?.95:.34);gl.uniform1f(u.uLit,e.lit);gl.uniform1f(u.uFire,e.fire);gl.uniform1f(u.uDim,e.dim);gl.uniform1f(u.uFar,v.far);gl.uniform4f(u.uFog,e.fog[3],near?.35:.6,0,0);gl.uniform3f(u.uFogC,e.fog[0],e.fog[1],e.fog[2]);if(near)gl.uniform4fv(u.uP,PU);tex(0,C.rug,u.uRug);tex(1,tx.kol,u.uKol);tex(2,tx.at,u.uAt);gl.uniform1f(u.uCut,pa_.cut??cut);
      for(const i_ of near>1?[3,4,5]:near?[0]:[1,2]){const i=i_+z0,k=N[i],ms=near>1?'gu':plant?'er':'sw',me=near>1?GU[i_-3]:(plant?ER:SW)[i_];if(!k)continue;if(!plant&&i_)gl.uniform4f(u.uTn,.55,.80,i_===1?.20:.07,i_===1?.50:.22);C.feed(p,buf[ms+i_],32,SWA);gl.bindBuffer(gl.ARRAY_BUFFER,buf['ins'+i]);for(const[h,s,o,b]of INS){const l=p.a[h];if(l===undefined)continue;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,b?gl.UNSIGNED_BYTE:gl.FLOAT,!!b,24,o);C.many.vertexAttribDivisorANGLE(l,1)}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buf[ms+i_+'I']);C.many.drawElementsInstancedANGLE(gl.TRIANGLES,me.I.length,gl.UNSIGNED_SHORT,0,k);d+=k*me.V.length/8;
        for(const[h]of INS){const l=p.a[h];if(l===undefined)continue;C.many.vertexAttribDivisorANGLE(l,0);gl.disableVertexAttribArray(l)}}}
    gl.activeTexture(gl.TEXTURE0);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.enable(gl.BLEND);if(plant)cnt_=cnt_.slice(0,3).concat(N.slice(3));else cnt_=N.slice(0,3);return d}
  // юрты: f — все юрты аула (x, z, радиус …)
  let yuOf=null,yuN=0;
  function huts(f,v,e){if(!ready()||!f)return;if(yuOf!==f||!buf.yu){yuOf=f;yuN=f.length/7;const a=new Float32Array(yuN*4);for(let i=0;i<yuN;i++){a[i*4]=f[i*7];a[i*4+1]=f[i*7+1];a[i*4+2]=f[i*7+2]}load('yu',a)}const p=P.yu;gl.useProgram(p.p);gl.uniformMatrix4fv(p.u.uM,false,C.M);gl.uniform3fv(p.u.uE,v.eye);gl.uniform2fv(p.u.uSun,e.sun);gl.uniform1f(p.u.uPx,v.PX);gl.uniform1f(p.u.uK,e.k);C.feed(p,buf.quad,8,[['aQ',2,0]]);gl.bindBuffer(gl.ARRAY_BUFFER,buf.yu);const l=p.a.aI;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,16,0);C.many.vertexAttribDivisorANGLE(l,1);C.many.drawArraysInstancedANGLE(gl.TRIANGLE_STRIP,0,4,yuN);C.many.vertexAttribDivisorANGLE(l,0);gl.disableVertexAttribArray(l)}
  const QA=new Float32Array(12*6);
  function rolls(L,e,ell){const n=Math.min(12,L.length);if(!n||!ready()||!P.qa)return;for(let i=0;i<n;i++){const q=L[i],s=ell(q.x,q.z),o=i*6;QA[o]=q.x;QA[o+1]=(q.r*.94+q.h)*s;QA[o+2]=q.z;QA[o+3]=q.r*s*q.up;QA[o+4]=-q.rot*(Math.sign(C.R[0]*e.wind[0]+C.R[2]*e.wind[1])||1);QA[o+5]=1}load('qa',QA.subarray(0,n*6),0,1);const p=P.qa;gl.useProgram(p.p);gl.disable(gl.BLEND);gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.uniformMatrix4fv(p.u.uM,false,C.M);gl.uniform3fv(p.u.uE,e.eye);gl.uniform3fv(p.u.uR,C.R);gl.uniform3fv(p.u.uU,C.U);gl.uniform2fv(p.u.uSun,e.sun);gl.uniform4f(p.u.uFog,e.fog[3],0,0,0);gl.uniform3f(p.u.uFogC,e.fog[0],e.fog[1],e.fog[2]);tex(0,tx.at,p.u.uAt);gl.uniform1f(p.u.uCut,cut);
    C.feed(p,buf.quad,8,[['aQ',2,0]]);gl.bindBuffer(gl.ARRAY_BUFFER,buf.qa);for(const[h,k,o]of[['aI',4,0],['aJ',2,16]]){const l=p.a[h];gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,k,gl.FLOAT,false,24,o);C.many.vertexAttribDivisorANGLE(l,1)}C.many.drawArraysInstancedANGLE(gl.TRIANGLE_STRIP,0,4,n);for(const h of['aI','aJ']){C.many.vertexAttribDivisorANGLE(p.a[h],0);gl.disableVertexAttribArray(p.a[h])}gl.activeTexture(gl.TEXTURE0);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.enable(gl.BLEND)}
  function prints(iz,e){const n=iz.fade(e.k);if(!n||!ready())return;load('iz',iz.D.subarray(0,n*8),0,1);const p=P.iz;gl.useProgram(p.p);gl.uniformMatrix4fv(p.u.uM,false,C.M);gl.uniform2fv(p.u.uSun,e.sun);C.feed(p,buf.quad,8,[['aQ',2,0]]);gl.bindBuffer(gl.ARRAY_BUFFER,buf.iz);for(const[h,o]of[['aI',0],['aJ',16]]){const l=p.a[h];gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,32,o);C.many.vertexAttribDivisorANGLE(l,1)}C.many.drawArraysInstancedANGLE(gl.TRIANGLE_STRIP,0,4,n);for(const h of['aI','aJ']){C.many.vertexAttribDivisorANGLE(p.a[h],0);gl.disableVertexAttribArray(p.a[h])}}
  const KI=new Float32Array(600*7);
  function streaks(list,e){if(!ready()||!list.length)return;let n=0;for(const q of list){if(n>=600)break;KI.set(q,n++*7)}load('kol',KI.subarray(0,n*7),0,1);const p=P.kol;gl.useProgram(p.p);gl.uniformMatrix4fv(p.u.uM,false,C.M);gl.uniform2fv(p.u.uSun,e.sun);C.feed(p,buf.quad,8,[['aQ',2,0]]);gl.bindBuffer(gl.ARRAY_BUFFER,buf.kol);for(const[h,s,o]of[['aI',4,0],['aJ',3,16]]){const l=p.a[h];gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,gl.FLOAT,false,28,o);C.many.vertexAttribDivisorANGLE(l,1)}C.many.drawArraysInstancedANGLE(gl.TRIANGLE_STRIP,0,4,n);for(const h of['aI','aJ']){C.many.vertexAttribDivisorANGLE(p.a[h],0);gl.disableVertexAttribArray(p.a[h])}}
  const pa_={prep,get cnt(){return cnt_},huts,prints,rolls,sky,skyBind,ready,grass,polar,streaks,get P(){return P},SW,src:{BVS,BFS,KVS,KFS},bake,get top(){return tx.top},get kol(){return tx.kol},prog,load,get buf(){return buf},tex,reset(){gl=null}};return pa_}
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
// қаңбақ — перекати-поле: осенью ветер гонит его по степи мимо юрт
const QVS=`precision highp float;attribute vec2 aQ;attribute vec4 aI;attribute vec2 aJ;uniform mat4 uM;uniform vec3 uE,uR,uU;uniform vec2 uSun;uniform vec4 uFog;uniform float uLit;varying vec3 vA,vB,vF;varying vec4 vU;${NIGHT}void main(){float c=cos(aJ.x),s=sin(aJ.x);vec3 P=vec3(aI.x,aI.y,aI.z)+(uR*aQ.x+uU*aQ.y)*aI.w,V=normalize(uE-P);gl_Position=uM*vec4(P,1.);vec2 q=vec2(aQ.x*c-aQ.y*s,aQ.x*s+aQ.y*c);vU=vec4((.5+.49*q.x)*.25,.75+(.5-.49*q.y)*.25,1.1,.55+.35*aQ.y);
vec3 S=normalize(vec3(uSun.x,.16,uSun.y));float bk=max(0.,-dot(V,S));vA=AMB*vec3(1.20,1.05,.74)*(.52+.30*aQ.y)*3.5*aJ.y;vB=DSK*(.30+1.3*bk*bk+.4*max(0.,dot(V,S)))*3.5*aJ.y;vF=vec3(exp(-length(uE-P)*uFog.x),0.,0.);}`;
function Roll(){const L=[],r=rnd_(33);let T=0;
  // wd — куда дует, k — сила, near — юрты рядом (x, z, радиус)
  function step(dt,e,near,ell){T+=dt;const on=e.amt>.05?Math.round(6*e.amt):0,E=e.eye,s0=ell(E[0],E[2]),[wx,wz]=e.wind;while(L.length<on){const a=(r()-.5)*70*s0,b=-(14+30*r())*s0;L.push({x:E[0]+wx*b-wz*a,z:E[2]+wz*b+wx*a,r:.16+.17*r(),ph:r()*6,rot:r()*6,v:0,q:r(),up:0,dir:(r()-.5)*.35})}
    for(let i=L.length-1;i>=0;i--){const q=L[i],s=ell(q.x,q.z),g=.5+.5*Math.sin(T*.37+q.q*9)*Math.sin(T*.83+q.q*23),v=Math.max(0,(1.2+4.6*g)*e.wind[2]-1.1);q.v+=(v-q.v)*Math.min(1,dt*1.3);const a=q.dir+Math.sin(T*.21+q.q*7)*.25,c=Math.cos(a),n=Math.sin(a);let X=(wx*c-wz*n)*q.v*s*dt,Z=(wz*c+wx*n)*q.v*s*dt;q.x+=X;q.z+=Z;
      near(q.x,q.z,(x,z,R)=>{const dx=q.x-x,dz=q.z-z,d=Math.hypot(dx,dz),m=R*1.04+q.r*s;if(d<m&&d>1e-6){const k=m/d;q.x=x+dx*k;q.z=z+dz*k;const t=Math.sign(dx*wz-dz*wx)||1;q.x+=-dz/d*t*-q.v*s*dt;q.z+=dx/d*t*-q.v*s*dt}});
      const go=q.v*dt/q.r;q.ph+=go*.55;q.rot+=go;q.h=Math.abs(Math.sin(q.ph))*.32*Math.min(1,q.v/3.5)*(.4+.6*q.q);q.up=Math.min(1,q.up+dt*.7);const far=Math.hypot(q.x-E[0],q.z-E[2])/s,b=((q.x-E[0])*wx+(q.z-E[2])*wz)/s;if(far>62||b>40||on<1&&far>24||L.length>on&&far>30)L.splice(i,1)}}
  return{L,step,clear(){L.length=0}}}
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
return api})();
