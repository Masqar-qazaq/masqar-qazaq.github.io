const LIGHT=`vec3 film(vec3 c){return pow(1.-exp(-c*3.2),vec3(.4545));}const vec3 AMB=vec3(.040,.053,.082),DSK=vec3(.105,.056,.036),HOT=vec3(1.,.47,.15);`;
// кости и всё личное (цвета, моргание) лежат в картинке uPose: строка — человек
const VS=face=>`precision highp float;precision highp sampler2D;attribute vec3 aP;attribute vec2 aU;attribute vec4 aN,aB,aW,aE,aI;attribute float aR;${face?'attribute vec3 aM1,aM2,aM3;':''}uniform mat4 uM;uniform sampler2D uPose;uniform vec2 uPs;uniform float uT,uUk;varying vec4 vP,vN,vO,vU;
vec4 tx(float c){return texture2D(uPose,vec2((c+.5)*uPs.x,(aR+.5)*uPs.y));}
void main(){vec4 b=floor(aB*255.+.5)*3.;vec4 A=tx(b.x)*aW.x+tx(b.y)*aW.y,B=tx(b.x+1.)*aW.x+tx(b.y+1.)*aW.y,C=tx(b.x+2.)*aW.x+tx(b.y+2.)*aW.y;if(aW.z>0.){A+=tx(b.z)*aW.z+tx(b.w)*aW.w;B+=tx(b.z+1.)*aW.z+tx(b.w+1.)*aW.w;C+=tx(b.z+2.)*aW.z+tx(b.w+2.)*aW.w;}
vec3 o=aP;${face?'vec4 f=tx(154.);o+=(aM1*f.x+aM2*f.y+aM3*f.z)*.012;':''}vec4 q=vec4(o,1.);vec3 p=vec3(dot(A,q),dot(B,q),dot(C,q)),n=aN.xyz*2.-1.;n=vec3(dot(A.xyz,n),dot(B.xyz,n),dot(C.xyz,n));p.y=max(p.y,tx(157.).y);float fl=aE.y;if(fl>0.&&aE.z<.067){float w=fl*fl;p+=vec3(sin(uT*1.6+aR*4.+aP.y*9.),0.,sin(uT*2.1+aR*7.+aP.x*11.))*.006*w;}
float c=cos(aI.w),s=sin(aI.w);vec3 W=vec3(aI.x,0.,aI.y)+aI.z*vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);gl_Position=uM*vec4(W,1.);vP=vec4(W,aI.z);vN=vec4(normalize(vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s)),aE.x);vO=vec4(aP,(aR+.5)*uPs.y);vU=vec4(aU*uUk,floor(aE.z*255.+.5),fl);}`;
// огонь очага с тенями от людей и қазана; uOut — как в uy.js: x под открытым небом, zw где закат
const UYL=`vec3 film(vec3 c){return pow(1.-exp(-c*3.2),vec3(.4545));}uniform vec3 uL,uL2;uniform vec4 uS[14],uOut;uniform float uF,uLamp,uDay;vec3 AMB,DSK,gB,gC;float gO;const vec3 HOT=vec3(1.,.47,.15);
vec4 prm(float k);
vec3 lit(vec3 P,vec3 N){float me=prm(13.).x;vec3 a=uL-P,b=uL2-P;float la=length(a),lb=length(b),s=1.,o=1.,z=1.;a/=la;b/=lb;
for(int i=0;i<14;i++){vec4 c=uS[i];if(c.w<.001||abs(float(i)-me)<1.1)continue;vec3 q=c.xyz-P;float d=dot(q,q),t=dot(q,a);if(t>0.&&t<la)s*=smoothstep(c.w*.45,c.w*1.10+.13*t,sqrt(max(0.,d-t*t)));t=dot(q,b);if(t>0.&&t<lb)z*=smoothstep(c.w*.45,c.w*1.10+.13*t,sqrt(max(0.,d-t*t)));o*=1.-.62*clamp(dot(N,q)/sqrt(d)+.25,0.,1.)*c.w*c.w/max(d,c.w*c.w);}
gO=o;gB=b;gC=vec3(1.,.64,.33)*uLamp*.30/(.10+lb*lb*.95)*z*.56;DSK=vec3(1.,.50,.19)*uF*(uOut.x>.5?.78/(1.+la*la*.10):.42/(.52+la*la*.66))*s*.50;AMB=uOut.x>.5?vec3(.040,.053,.082):vec3(.013,.010,.0085)*(uF+.4)+vec3(.42,.45,.55)*uDay*.05;return a;}`;
const HEAD=(y=>`#extension GL_OES_standard_derivatives : enable
precision highp float;precision highp sampler2D;varying vec4 vP,vN,vO,vU;uniform vec3 uE;uniform vec2 uSun,uPs;uniform float uFire,uDim,uSnow;uniform sampler2D uA,uPose,uH,uRug,uOy;${y?UYL:LIGHT}
vec4 prm(float k){return texture2D(uPose,vec2((144.+k+.5)*uPs.x,vO.w));}
float nz(vec2 p){return texture2D(uRug,p).r-.5;}
${y?`vec3 fires(vec3 N,float w){return gC*max(0.,dot(N,gB)+w);}
`:`vec3 fires(vec3 N,float w){vec3 f1=vec3(1.45,.25,3.55)-vP.xyz,f2=vec3(-3.2,.25,-2.45)-vP.xyz,f3=vec3(3.0,.25,-2.55)-vP.xyz;return HOT*uFire*(max(0.,dot(N,f1)/length(f1)+w)/(1.+1.3*dot(f1,f1))+max(0.,dot(N,f2)/length(f2)+w)/(1.+1.3*dot(f2,f2))+max(0.,dot(N,f3)/length(f3)+w)/(1.+1.3*dot(f3,f3)));}
`}vec3 heaven(vec3 r,vec3 S){float u=clamp(r.y,-.3,1.);vec3 c=mix(AMB*2.6+DSK*.55,AMB*1.5,smoothstep(0.,.55,u));c+=DSK*2.4*pow(max(0.,dot(r,S)*.5+.5),5.)*(1.-smoothstep(.25,.8,u));return mix(vec3(.030,.034,.018),c,smoothstep(-.06,.06,r.y));}
${y?`vec3 sky(vec3 N,vec3 S,float ao){vec3 P=vP.xyz,V=normalize(uE-P);float o=ao*gO;if(uOut.x>.5)return(vec3(.040,.053,.082)*(.66+.34*N.y)*1.25+vec3(.105,.056,.036)*max(0.,dot(N,normalize(vec3(uOut.z,.16,uOut.w)))*.9+.16)*1.45+vec3(.95,.84,.68)*.016+vec3(.030,.015,.006)*uF*max(0.,.4-N.y))*mix(.35,1.,gO)*ao;
vec3 u=vec3(0.,3.35,0.)-P;float l=length(u);return((vec3(.0140,.0074,.0038)*uF+vec3(.0085,.0058,.0036)*uLamp+vec3(.0020,.0024,.0038))*(.72+.28*N.y+.22*max(0.,dot(N,-normalize(P*vec3(1.,.0,1.)+1e-4))))*1.15+vec3(.42,.45,.55)*uDay*.46*max(0.,dot(N,u/l)*.9+.1)*1.9/(1.+l*l*.18))*o+vec3(.030,.0195,.0125)*(.25+.75*max(0.,dot(N,V)))*ao*min(1.,uF+uLamp);}
`:`// небо сверху, заря сбоку, отсвет травы снизу
vec3 sky(vec3 N,vec3 S,float ao){float up=N.y*.5+.5;return AMB*1.10*mix(.22,1.,up)*ao+DSK*1.10*pow(max(0.,dot(N,normalize(S+vec3(0.,.35,0.)))*.5+.5),2.4)*ao+vec3(.030,.032,.016)*(1.-up)*.75*ao+vec3(.95,.84,.68)*.014*ao;}
`}`);
// одежда: складки, кромка и тени — из картинки, цвета — из строки человека
const FC=y=>HEAD(y)+`
void main(){float m=vU.z,D=length(uE-vP.xyz)/vP.w,nr=1.-smoothstep(3.,12.,D);vec3 V=normalize(uE-vP.xyz),N=normalize(vN.xyz),S=${y?'lit(vP.xyz,N)':'normalize(vec3(uSun.x,.16,uSun.y))'},r=vO.xyz,c=vec3(.3),sc=vec3(1.);float ao=vN.w,sh=.03,pw=20.,al=1.,fz=.35,h=0.,met=0.,back=0.;vec2 uv=vU.xy;
vec3 q1=dFdx(vP.xyz),q2=dFdy(vP.xyz);vec2 s1=dFdx(uv),s2=dFdy(uv);if(m<11.5&&m>9.5||m>15.5&&m<16.5){}else if(dot(N,V)<-.02){N=-N;back=1.;}
vec3 a_=cross(q2,N),b_=cross(N,q1),T=a_*s1.x+b_*s2.x,B=a_*s1.y+b_*s2.y;float g=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));T*=g;B*=g;
if(m<7.5){vec4 t=texture2D(uA,uv);vec2 e=t.xy*2.007874-1.003937;if(back>.5)e=-e*.6;N=normalize(T*e.x+B*e.y+N*sqrt(max(.05,1.-dot(e,e))));ao*=t.z;float z=nz(r.xy*vec2(9.,7.)+r.z*5.)*.6+nz(r.zy*23.+r.x*11.)*.4,w=nz(vec2(r.x+r.z,r.y)*61.)*nr;
 if(m<.5){vec4 k0=prm(0.),k1=prm(1.),k2=prm(2.);float tr=smoothstep(.16,.34,t.w),go=smoothstep(.62,.84,t.w);c=k0.rgb*(1.+z*.38+w*.5);c=mix(c,k1.rgb*(1.+z*.3+w*.35),tr);c=mix(c,k2.rgb*(1.+w*.6),go);sh=mix(k0.a,.16,go);pw=mix(14.,30.,go);fz=mix(.75,.3,go);met=go*.6;if(back>.5){c=mix(k0.rgb*.62,k1.rgb*.5,.3)*(1.+z*.3);sh=.02;ao*=.60;met=0.;}}
 else if(m<1.5){vec3 g2=prm(2.).rgb;float tr=smoothstep(.16,.34,t.w),go=smoothstep(.62,.84,t.w);c=prm(7.).rgb*(1.+z*.45+w*.4);c=mix(c,prm(1.).rgb*(1.+z*.3+w*.35),tr);c=mix(c,g2*(1.+w*.6),go);sh=mix(.045,.18,go);pw=mix(9.,30.,go);fz=mix(1.15,.3,go);met=go*.6;if(back>.5){c=prm(7.).rgb*.4;sh=.02;ao*=.6;met=0.;}}
 else if(m<2.5){float go=smoothstep(.30,.75,t.w);c=prm(3.).rgb*(1.+z*.18+w*.25);c=mix(c,prm(1.).rgb*(1.05+w*.4),go);sh=.03;fz=.4;if(back>.5){c*=.75;ao*=.6;}}
 else if(m<3.5){c=prm(4.).rgb*(1.+z*.8+w*.35);c=mix(c,c*vec3(1.5,1.32,1.1)+.012,smoothstep(.12,.0,r.y)*.65*smoothstep(-.1,.3,z+.1));sh=.10;pw=26.;fz=.15;}
 else if(m<4.5){float k=smoothstep(.35,.65,t.w);c=mix(vec3(.050,.026,.013)*(1.+z*.7+w*.4),vec3(.50,.47,.42)*(1.+z*.4),k);sh=mix(.10,1.,k);pw=mix(24.,42.,k);met=k;fz=.12;}
 else{c=prm(5.).rgb*(1.+z*.35+w*.45);sh=.02;fz=.5;}
}else if(m<8.5){float z=nz(r.xz*13.+r.y*7.),u=fract(uv.x*4.+.5)-.5,sm=exp(-pow(u*.55/.010,2.))*step(.08,uv.y)*(1.-smoothstep(.90,1.,uv.y));c=prm(7.).rgb*(1.+z*.4);h=-sm;float o=texture2D(uOy,vec2(uv.x*7.,.97-uv.y*3.4)).r*step(uv.y,.285)*step(.0,uv.y);c=mix(c,prm(2.).rgb,o*.85*nr);c*=1.-.35*sm;sh=.05;fz=.7;if(back>.5){c=prm(6.).rgb*.7;ao*=.5;}}
else if(m<9.5){float z=nz(vec2(uv.x*3.,uv.y*.7+uv.x*.4)),y=nz(vec2(uv.x*11.,uv.y*1.7));c=prm(6.).rgb*(.42+.9*z+.9*y+.18);ao*=.62;sh=.02;fz=.5;N=normalize(N+T*(z*1.2+y));}
else if(m<11.5){vec4 t=texture2D(uH,uv);float mp=log2(max(max(length(s1),length(s2))*512.,1.));al=t.a*(1.+mp*.25);if(al<.36)discard;if(dot(N,V)<0.)N=reflect(N,V);float br=step(10.5,m);vec3 k=br>.5?prm(8.).rgb:prm(6.).rgb;float l=t.r,tip=fract(uv.y*2.);c=k*(.40+1.20*l)*(br>.5?1.:mix(.62,1.30,smoothstep(.05,.8,tip)));if(br>.5)c=mix(c,vec3(.40,.385,.355)*(.5+l),prm(8.).a*step(.5,fract(sin(floor(uv.x*31.)*12.9)*43758.5)));N=normalize(N+T*(l-.5)*.9);vec3 F=normalize(B);float a1=dot(F,normalize(V+S));sh=.05*(.3+1.6*l*l);sc=vec3(1.);h=0.;fz=.55;pw=0.;met=-1.;ao*=.9;
 vec3 H1=normalize(V+S),H2=normalize(V+vec3(.18,1.,.12));float x1=dot(F,H1),x2=dot(F,H2),g1=sqrt(max(0.,1.-x1*x1)),g2=sqrt(max(0.,1.-x2*x2));sc=(DSK*5.*pow(g1,40.)*max(0.,dot(N,S)*.7+.3)+AMB*3.*pow(g2,26.)*max(0.,N.y*.6+.4))*mix(vec3(1.),c*3.+.15,.5);}
else if(m>17.5&&m<18.5){vec2 p=vec2(uv.x*2.6,uv.y*.62);float hh=vU.w,cl=texture2D(uRug,p*.55+.3).r,n=texture2D(uRug,p*vec2(6.1,5.3)+vec2(0.,hh*.030)).r,n2=texture2D(uRug,p*vec2(13.3,9.7)+vec2(.37,hh*.05)).r,k=n*.55+n2*.45+(cl-.5)*.35;al=(k-.27-hh*.42)*9.+.5;if(al<.30)discard;c=prm(6.).rgb*(.34+1.25*hh)*(.62+.9*n2)*(.75+.6*cl);ao*=mix(.42,1.,hh);sh=.02+.04*hh;fz=.75;N=normalize(N+T*(n-.5)*1.1+B*(n2-.5)*.9);}
else if(m>18.5){float x=fract(uv.x*2.)-.5,v=uv.y*2.+abs(x)*1.15,q=fract(v)-.5,b=1.-4.*q*q,z=nz(vec2(uv.x*9.+v*.7,v*.9))+.6*nz(vec2(uv.x*27.,v*2.1));c=prm(8.).rgb*(.30+1.15*b)*(.95+1.3*z);ao*=mix(.40,1.,b);N=normalize(N+(B*q*1.5+T*sign(x)*q*.9)*(.35+.65*nr)+T*z*.35);sh=.055;pw=18.;fz=.5;}
else if(m<12.5){float z=nz(r.xz*17.+r.y*9.),br=step(uv.y,1.02);c=vec3(.56,.54,.49)*(1.+z*.22);float o=texture2D(uOy,vec2(uv.x*8.,1.-(uv.y-.30)*1.9)).r*step(.32,uv.y)*step(uv.y,.80);c=mix(c,vec3(.035,.026,.024),max(o*nr*br,br*smoothstep(.86,.90,uv.y)));float u=fract(uv.x*4.)-.5,sm=exp(-pow(u*.6/.012,2.))*(1.-br);c=mix(c,vec3(.05,.035,.032),sm*.8);h=-sm*.6;sh=.02;fz=.55;if(back>.5)ao*=.6;}
else if(m<13.5){float z=nz(r.xz*23.+r.y*11.),ml=step(1.02,uv.y),rg=abs(fract(uv.y*7.+.5*floor(uv.x*26.))-.5)*2.*abs(fract(uv.x*26.)-.5)*2.;c=vec3(.36,.37,.40)*(1.+z*.22)*mix(1.,.45+.9*smoothstep(.05,.45,rg),ml);sh=mix(1.,.55,ml);pw=mix(38.,22.,ml);met=1.;fz=.12;}
else if(m<15.5){float z=nz(r.xz*9.+r.y*60.);c=vec3(.150,.092,.052)*(1.+z*.45);sh=.06;pw=16.;fz=.4;}
else if(m<16.5){vec4 t=texture2D(uH,uv);al=t.a;if(al<.36)discard;if(dot(N,V)<0.)N=reflect(N,V);c=mix(vec3(.42,.38,.32),vec3(.10,.07,.05),step(.55,fract(uv.y*9.+nz(uv*3.)*.4)))*(.6+.8*t.r);sh=.03;fz=.7;}
else if(m<17.5){float z=nz(r.xz*19.+r.y*9.),o=texture2D(uOy,vec2(uv.x*8.,1.-(uv.y-.06)*3.6)).r*step(.07,uv.y)*step(uv.y,.335),o2=texture2D(uOy,vec2(uv.x*4.,1.-(uv.y-.42)*2.3)).r*step(.43,uv.y)*step(uv.y,.84);c=prm(7.).rgb*(1.+z*.35);c=mix(c,prm(1.).rgb,step(uv.y,.36)*.85);c=mix(c,prm(2.).rgb,max(o,o2)*mix(.5,1.,nr));h=max(o,o2)*.4;sh=.06;fz=.6;}
if(h!=0.)N=normalize(N-T*dFdx(h)*0.-B*0.);
ao=clamp(ao,0.,1.);if(m<7.5)ao=.26+.74*ao;float w=uSnow*smoothstep(.45,.95,N.y+.5*nz(r.xz*3.))*smoothstep(.55,1.,ao)*.55*(1.-back);c=mix(c,vec3(.50,.55,.66),w);sh*=1.-w;met=max(met,0.)*(1.-w);
float sd=dot(N,S),nv=max(0.,dot(N,V)),up=N.y*.5+.5,sa=mix(.25,1.,ao);vec3 fi=fires(N,.22),l=sky(N,S,ao)+DSK*2.2*max(0.,sd*.88+.12)*sa+fi*1.7*sa;vec3 o=c*(1.-met*.75)*l*2.3;
if(pw>0.){vec3 H1=normalize(V+S),H2=normalize(V+vec3(.15,1.,.1)),sp=mix(vec3(1.),c*2.4,max(met,.25));o+=sh*sp*(DSK*4.2*pow(max(0.,dot(N,H1)),pw)+AMB*2.6*pow(max(0.,dot(N,H2)),pw*.7)+fi*.8*pow(nv,8.))*sa*2.2;if(met>0.)o+=met*c*heaven(reflect(-V,N),S)*1.9*sa;}else o+=sh*sc*20.*.12*sa;
o+=(AMB*.75*up+DSK*.85*max(0.,sd*.5+.5))*pow(1.-nv,3.)*fz*ao*(.10+c*2.2);
if(m<11.5&&m>9.5)o+=c*DSK*3.2*pow(max(0.,-dot(V,S)),4.)*ao;
gl_FragColor=vec4(film(o*uDim),m<11.5&&m>9.5||m>15.5&&m<16.5?clamp((al-.36)*2.6+.25,0.,1.):m>17.5?clamp(al,0.,1.):1.);}`;
// кожа, глаза, ресницы
const FS=y=>HEAD(y)+`uniform float uTex;
void main(){float m=vU.z;vec3 V=normalize(uE-vP.xyz),N=normalize(vN.xyz),S=${y?'lit(vP.xyz,N)':'normalize(vec3(uSun.x,.16,uSun.y))'},r=vO.xyz,o;vec4 k9=prm(9.),k10=prm(10.),k11=prm(11.);float ao=1.,D=length(uE-vP.xyz)/vP.w;vec2 uv=vU.xy;
// тень от шапки на лбу, от ворота на шее
float brim=(1.-smoothstep(k9.a-.034,k9.a+.004,r.y)*.72);
if(m>1.5&&m<2.5){float x=uv.x*38.,a=uv.y,w=abs(fract(x+a*(uv.x-.5)*2.)-.5)*2.,al=smoothstep(.30+a*.55,.12+a*.35,w)*(1.-a*.55)+(1.-smoothstep(.0,.25,a))*.9;al=mix(al,.62*(1.-a),smoothstep(2.5,6.,D));al*=.8;if(al<.25)discard;gl_FragColor=vec4(vec3(.028,.020,.017)*uDim,clamp(al,0.,1.));return;}
if(m>.5&&m<1.5){ // глаз: белок, радужка под роговицей, веко бросает тень
 float side=step(.5,uv.x);vec2 p=(vec2(fract(uv.x*2.),uv.y)*2.-1.)*vec2(1.02,.78);p.x*=side>.5?-1.:1.;vec2 g=vec2(k11.x*(side>.5?-1.:1.)*(side>.5?1.:1.),k11.y);g.x=k11.x;p.x=(fract(uv.x*2.)*2.-1.)*1.02;vec3 E=normalize(vec3(p,max(.32,1.30-.60*length(p))));
 vec2 c=E.xy-g*.62;float q=length(c),ir=.385;vec3 cc=vec3(.40,.365,.335)*(1.+.10*nz(p*.8));cc=mix(cc,vec3(.42,.20,.16),smoothstep(.45,1.05,abs(p.x))*.55+.10*smoothstep(.1,.35,nz(p*2.7)));float an=atan(c.y,c.x),fb=nz(vec2(an*1.9,q*.6))*.9+nz(vec2(an*5.1,q*1.7))*.7;vec3 ic=mix(vec3(.085,.038,.014),vec3(.030,.013,.006),smoothstep(.16,.36,q))*(1.+fb*1.5);ic=mix(ic,vec3(.010,.006,.005),smoothstep(.315,.375,q));ic=mix(ic,vec3(.0022,.0022,.0028),smoothstep(.165,.140,q));cc=mix(cc,ic,smoothstep(ir+.018,ir-.018,q));
 float lid=.30-k10.x*.5;ao=mix(.30,1.,smoothstep(.42,.05,p.y))*mix(.55,1.,smoothstep(1.05,.45,abs(p.x)))*brim;vec3 fi=fires(N,.4),l=sky(N,S,ao)*1.05+DSK*1.7*max(0.,dot(N,S)*.8+.2)*ao+fi*1.5*ao;l=mix(l,vec3(dot(l,vec3(.3,.5,.2))),.62);o=cc*l*2.3;vec3 Nc=normalize(N+vec3(0.,.03,0.)),R=reflect(-V,Nc);float f0=.030+.30*pow(1.-max(0.,dot(Nc,V)),5.);o+=(heaven(R,S)*f0*.22+DSK*10.*pow(max(0.,dot(R,normalize(S+vec3(0.,.22,0.)))),190.)+AMB*7.*pow(max(0.,dot(R,normalize(V*.45+vec3(.25,.75,.2)))),130.)+${y?'gC*7.*pow(max(0.,dot(R,gB)),170.)':'fi*5.*pow(max(0.,dot(R,N)),14.)*.4'})*2.*smoothstep(.50,.10,p.y);gl_FragColor=vec4(film(o*uDim),1.);return;}
vec3 t=texture2D(uA,uv).rgb,al=pow(t,vec3(2.2));vec3 q1=dFdx(vP.xyz),q2=dFdy(vP.xyz);vec2 s1=dFdx(uv),s2=dFdy(uv);
// поры и морщинки: свет снимка чуть приподнимает кожу
{float e=1./uTex,L0=dot(t,vec3(.4,.5,.1)),Lx=dot(texture2D(uA,uv+vec2(e,0.)).rgb,vec3(.4,.5,.1)),Ly=dot(texture2D(uA,uv+vec2(0.,e)).rgb,vec3(.4,.5,.1));vec3 a_=cross(q2,N),b_=cross(N,q1),T=a_*s1.x+b_*s2.x,B=a_*s1.y+b_*s2.y;float g=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));float k=1.7*(1.-smoothstep(1.2,5.,D));N=normalize(N-(T*(Lx-L0)+B*(Ly-L0))*g*k);}
al*=m<2.5?k9.rgb:prm(12.).rgb;${y?'if(m<2.5)al*=mix(.42,1.,smoothstep(.16,.40,dot(t,vec3(.4,.5,.1))));DSK=mix(DSK,vec3(dot(DSK,vec3(.34,.5,.16))),.34)*.80;gC=mix(gC,vec3(dot(gC,vec3(.34,.5,.16))),.25);':''}ao=vN.w;if(m<2.5){ao*=brim;ao*=mix(.45,1.,smoothstep(k11.w-.030,k11.w+.045,r.y));}
float sd=dot(N,S),nv=max(0.,dot(N,V)),sa=mix(.3,1.,ao);
// свет входит в кожу: край тени тёплый
vec3 wr=max(vec3(0.),(sd+${y?'vec3(.34,.20,.15))/vec3(1.34,1.20,1.15)':'vec3(.46,.24,.17))/vec3(1.46,1.24,1.17)'});wr*=wr*.35+.65;vec3 fi=fires(N,.32),l=sky(N,S,ao)*vec3(1.06,.99,.97)+DSK*2.25*wr*sa+fi*1.7*sa;o=al*l*2.3;o+=al*vec3(1.6,.32,.16)*DSK*.9*pow(max(0.,-dot(V,S)*.6+.4),2.)*pow(1.-nv,2.)*ao;
vec3 H1=normalize(V+S),H2=normalize(V+vec3(.12,1.,.10));float oil=.55+.45*smoothstep(.35,.6,dot(t,vec3(.4,.5,.1)));float fr=.028+.40*pow(1.-nv,5.);o+=oil*fr*2.2*(DSK*7.*(pow(max(0.,dot(N,H1)),14.)*.55+pow(max(0.,dot(N,H1)),44.)*.8)+AMB*4.2*pow(max(0.,dot(N,H2)),13.)+fi*1.2*pow(nv,6.))*sa;o+=(AMB*.7*(N.y*.5+.5)+DSK*.8*max(0.,sd*.5+.5))*pow(1.-nv,3.2)*ao*(.05+al*.9);
gl_FragColor=vec4(film(o*uDim),1.);}`;
