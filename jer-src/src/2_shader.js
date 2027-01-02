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
