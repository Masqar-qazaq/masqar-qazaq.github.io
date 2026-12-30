/* ---------- шейдеры: вещи и люди при свете очага ---------- */
const FILM_=`vec3 film(vec3 c){return pow(1.-exp(-c*3.2),vec3(.4545));}`;
// свет очага, светильника и неба через шаңырақ; тени от людей и қазана ложатся на пол и стены
// uOut: x — под открытым небом (круг у очага), y — во сколько раз больше қазан, zw — где закат; небо то же, что на странице
const LIGHT=`uniform vec3 uE,uL,uL2;uniform vec4 uS[NS],uOut;uniform float uF,uLamp,uDay,uMe,uNS;
vec2 veil(vec3 P,vec3 N){vec3 a=uL-P,b=uL2-P;float la=length(a),lb=length(b),s=1.,o=1.,z=1.;a/=la;b/=lb;for(int i=0;i<NS;i++){vec4 c=uS[i];if(c.w<.001||abs(float(i)-uMe)<1.1)continue;vec3 q=c.xyz-P;float d=dot(q,q),t=dot(q,a);if(t>0.&&t<la)s*=smoothstep(c.w*.45,c.w*1.10+.13*t,sqrt(max(0.,d-t*t)));t=dot(q,b);if(t>0.&&t<lb)z*=smoothstep(c.w*.45,c.w*1.10+.13*t,sqrt(max(0.,d-t*t)));o*=1.-.62*clamp(dot(N,q)/sqrt(d)+.25,0.,1.)*c.w*c.w/max(d,c.w*c.w);}return vec2(s+z*.001,floor(z*63.)+min(.99,o));}
const vec3 FIRE=vec3(1.,.50,.19),WARM=vec3(1.,.64,.33),NIGHT_=vec3(.42,.45,.55),AMB_=vec3(.040,.053,.082),DSK_=vec3(.105,.056,.036);
vec3 lum(vec3 P,vec3 N,vec3 V,float ao,float gl,out vec3 sp){vec2 v=veil(P,N);float s=min(1.,v.x),o=fract(v.y)*ao,z=floor(v.y)/63.;vec3 a=uL-P,b=uL2-P;float la=length(a),lb=length(b);a/=la;b/=lb;
float fa=uOut.x>.5?uF*.78/(1.+la*la*.10):uF*.42/(.52+la*la*.66),fb=uLamp*.30/(.10+lb*lb*.95);float na=max(0.,dot(N,a)*.86+.14),nb=max(0.,dot(N,b)*.86+.14);
vec3 l=FIRE*fa*na*s*mix(.55,1.,ao)*1.15+WARM*fb*nb*z*mix(.6,1.,ao);
if(uOut.x>.5)l+=(AMB_*(.66+.34*N.y)*1.25+DSK_*max(0.,dot(N,normalize(vec3(uOut.z,.16,uOut.w)))+.10)*1.35+vec3(.95,.84,.68)*.020+vec3(.030,.015,.006)*uF*max(0.,.4-N.y))*mix(.35,1.,o);else{
l+=(vec3(.0140,.0074,.0038)*uF+vec3(.0085,.0058,.0036)*uLamp+vec3(.0020,.0024,.0038))*mix(1.,.50,smoothstep(1.4,3.1,P.y))*(.62+.38*N.y*.6+.25*max(0.,dot(N,-normalize(P*vec3(1.,.0,1.)+1e-4))))*o; // отсвет от стен и пола
vec3 u=vec3(0.,3.35,0.)-P;float lu=length(u);l+=NIGHT_*uDay*(uMe>-5.?.40:1.)*max(0.,dot(N,u/lu))*max(0.,u.y/lu)*o*1.9/(1.+lu*lu*.18);}
sp=vec3(0.);if(gl>.001){float e=exp2(2.+gl*7.);vec3 h=normalize(a+V),g=normalize(b+V);sp=(FIRE*fa*s*pow(max(0.,dot(N,h)),e)+WARM*fb*z*pow(max(0.,dot(N,g)),e))*gl*(.25+e*.030);}
return l;}`;
// шум страницы ложится по клеткам, поэтому берём его дважды, повёрнутым по-разному: клеток не видно
const NOISE_=`float rz(vec2 p){return clamp((texture2D(uRug,mat2(.80,.60,-.60,.80)*p).r-.5)*.74+(texture2D(uRug,mat2(.309,-.951,.951,.309)*p*1.83+.37).r-.5)*.56+.5,0.,1.);}`;
const THING=[`attribute vec3 aP;attribute vec4 aN,aK,aA,aB,aD;attribute vec2 aT;uniform mat4 uM,uO,uW;uniform vec4 uCur;varying vec3 vP,vN,vR,vA,vB,vD;varying vec2 vT;varying vec4 vK;varying float vO;
void main(){vec3 p=aP;vec4 q=uO*vec4(p,1.);vP=q.xyz;vN=mat3(uO)*(aN.xyz*2.-1.);vR=aP;vA=aA.rgb;vB=aB.rgb;vD=aD.rgb;vT=aT;vK=vec4(floor(aK.xyz*255.+.5),aA.a);vO=aN.w;gl_Position=uM*uW*q;}`,
`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 vP,vN,vR,vA,vB,vD;varying vec2 vT;varying vec4 vK;varying float vO;uniform sampler2D uTile,uRug,uName;uniform float uT,uGone;${FILM_}${NOISE_}${LIGHT}
void main(){float m=vK.x,gl=vK.y/255.,z=vK.z;vec3 N=normalize(vN),V=normalize(uE-vP);if(!gl_FrontFacing)N=-N;vec2 t=vT;vec3 a=vA*vA,b=vB*vB,d=vD*vD,c=a,sp,em=vec3(0.);float ao=vO,D=length(uE-vP),near=1.-smoothstep(1.2,4.5,D);
vec3 w=vec3(0.);float n1=rz(t*1.3),n2=rz(t*6.7+.3),n3=rz(t*29.);
if(z>.5){w=texture2D(uTile,t).rgb;c=mix(mix(a,b,w.r),d,w.g);}
vec3 X=dFdx(vP),Y=dFdy(vP);float h=0.,k=0.;
if(m<.5){c*=.80+.30*n1+.16*n3;h=.0016*n3+.0012*n2;k=1.;if(z>.5)h+=.0030*(w.r+w.g)-.0040*w.b;c*=1.-.50*w.b;} // войлок
else if(m<1.5){float f=.90+.10*sin(t.x*900.)*sin(t.y*900.);c*=(.84+.24*n1)*mix(1.,f,near);h=.0010*n3+.0012*(w.r-w.g)-.0022*w.b;k=1.;c*=1.-.45*w.b;} // тканое
else if(m<2.5){c*=.80+.32*n1;c*=1.-.40*w.b;h=.0014*w.r+.0014*w.g-.0030*w.b+.0010*n2;k=1.;float f=pow(1.-max(0.,dot(N,V)),2.);c+=c*f*1.3;} // бархат, шёлк
else if(m<3.5){float g=rz(vec2(t.x*7.,t.y*.8))*.6+rz(vec2(t.x*29.,t.y*2.3))*.4;c=mix(a,b,smoothstep(.35,.75,g)*.75);if(z>.5){c=mix(c,d,w.r*.85);h=-.0036*w.r-.0030*w.b;c*=1.-.35*w.b;}h+=.0009*g;k=1.;} // дерево, резьба
else if(m<4.5){c*=.82+.28*n2;h=.0040*w.g-.0010*w.r-.0060*w.b;k=1.;gl*=.25+.75*w.g;c*=1.+.5*w.g;} // жесть на сундуке
else if(m<5.5){c*=.60+.60*n2;h=.0016*n2;k=1.;} // чугун
else if(m<6.5){c*=.86+.20*n1;} // медь, серебро
else if(m<7.5){c*=.72+.46*n1;if(z>.5){h=-.0036*w.r-.0030*w.b;c*=1.-.45*w.r-.3*w.b;}h+=.0010*n3;k=1.;} // кожа
else if(m<8.5){float f=rz(vec2(t.x*14.,t.y*3.))*.5+n3*.5;c*=.34+.86*f;h=.0060*f;k=1.;float r=pow(1.-max(0.,dot(N,V)),2.);c+=c*r*.6;} // мех
else if(m<9.5){float e=rz(vec2(vR.x*1.6+vR.y,vR.z*1.6-vR.y)*1.3+uT*.004),g=rz(vec2(vR.x*5.,vR.z*5.)+uT*.011);c=vec3(.020,.017,.016)*(.5+n2);float ck=smoothstep(.40,.62,e*.6+g*.5);em=vec3(1.,.13,.012)*ck*(.05+.60*g*g*g)*uF*z/255.;} // угли; z — насколько горят
else if(m<10.5){float r=abs(fract(t.x*46.)-.5)*2.;c*=.80+.30*rz(vec2(floor(t.x*46.)*.37,t.y*.7));c*=mix(1.,.50+.62*sqrt(max(0.,1.-r*r)),near*.9);} // камыш
else if(m<11.5){c*=.94+.10*n1;if(z<.5)c=mix(a,b,smoothstep(.40,.45,vT.y)*smoothstep(.62,.57,vT.y));} // посуда
else if(m<12.5){N=normalize(N+vec3(n2-.5,0.,rz(t*5.3+uT*.05)-.5)*.10);} // айран, шай
else if(m<13.5){vec4 q=texture2D(uName,vT);c=q.rgb*q.rgb;h=.0016*dot(q.rgb,vec3(.33));c*=.86+.20*rz(vT*vec2(6.,4.));k=1.;}
else if(m<14.5){em=a*(1.4+.3*sin(uT*9.+vR.x*40.)*sin(uT*13.));c=vec3(0.);}
else{c*=.66+.36*n1+.22*n2;h=.0020*n1;k=1.;} // земля, зола
if(k>.5&&near>.01){vec3 P=cross(Y,N),Q=cross(N,X);float e=dot(X,P);e=abs(e)<1e-12?1e-12:e;vec3 g=(P*dFdx(h)+Q*dFdy(h))/e;float l=length(g);g*=min(1.,.75/max(l,1e-5));N=normalize(N-g*near);}
vec3 l=lum(vP,N,V,ao,gl,sp);float B=uOut.x*4.+1.;if(length(vP.xz)<.345*uOut.y&&vP.y>.12*uOut.y){if(m>11.5&&m<12.5){l=vec3(.200,.130,.072)*uF*(.80+.35*n1)*(1.-.35*smoothstep(.12,.27,length(vP.xz)/uOut.y))*(1.+uOut.x*.35);sp*=.35;}else if(m>4.5&&m<5.5){l=l*(.22-.10*uOut.x)+vec3(.05,.03,.018)*uF;if(uOut.x>.5)l+=FIRE*uF*.55*smoothstep(.40,-.55,N.y)*smoothstep(.46,.20,vP.y/uOut.y);}else{l=l*.40+vec3(.05,.030,.017)*uF*B;sp*=.35;}}vec3 o=c*l*2.35;if(m>5.5&&m<6.5){vec3 r=reflect(-V,N);float e=.5+.5*r.y,f=pow(1.-max(0.,dot(N,V)),4.);o=c*(l*.55+uF*(vec3(.42,.21,.09)*(1.-e)+vec3(.10,.07,.05)*e)*(.4+.6*ao)*(1.+2.*f)*(1.+uOut.x*.8));o+=sp*(c*.6+.2)*2.6;}else o+=sp*mix(c,vec3(.35),.35)*1.6;
gl_FragColor=vec4(film((o+em)*uGone),1.);}`];
// люди: кости считает JS, здесь только поворот частей. aK: часть и вещество, доля предплечья или кисть, затенение
const KISI_=[`attribute vec3 aP;attribute vec4 aN,aK;uniform mat4 uM,uW,uO;uniform vec4 uJ[24];uniform vec4 uB,uAl,uAr,uWho;uniform vec3 uEye;uniform float uLid;varying vec3 vP,vN,vR;varying vec4 vK;
vec3 mv(int j,vec3 p){return vec3(dot(uJ[j].xyz,p)+uJ[j].w,dot(uJ[j+1].xyz,p)+uJ[j+1].w,dot(uJ[j+2].xyz,p)+uJ[j+2].w);}vec3 mr(int j,vec3 n){return vec3(dot(uJ[j].xyz,n),dot(uJ[j+1].xyz,n),dot(uJ[j+2].xyz,n));}
void main(){float b=floor(aK.x*255.+.5),pt=floor(b/32.),mt=b-pt*32.,w=aK.y*2.0079;vec3 p=aP,n=aN.xyz*2.-1.;if(mt>4.5&&mt<5.5)p.z+=uLid*.0030*uWho.w/.215;if(mt>6.5&&mt<7.5){float s=uWho.w/.215,x=(abs(p.x)-uEye.x)/(.0105*s);p.y-=uLid*.0072*s*max(0.,1.-x*x);p.z-=uLid*.0012*s;}vec3 q=p,r=n; // веко опускается вместе с ресницами

if(pt<.5){float k=smoothstep(uB.x,uB.y,p.y);q=mix(p,mv(0,p),k);r=mix(n,mr(0,n),k);}
else if(pt<1.5){float k=mt>8.5&&mt<9.5||mt>2.5&&mt<3.5?1.:smoothstep(uB.z,uB.w,p.y);q=mix(mv(0,p),mv(3,p),k);r=mix(mr(0,n),mr(3,n),k);}
else if(pt<2.5){if(w>1.5){q=mv(12,p);r=mr(12,n);}else{float k=smoothstep(0.,1.,w),e=smoothstep(0.,1.,dot(uAl.xyz,p)+uAl.w);q=mix(mv(0,p),mix(mv(6,p),mv(9,p),k),e);r=mix(mr(0,n),mix(mr(6,n),mr(9,n),k),e);}}
else if(pt<3.5){if(w>1.5){q=mv(21,p);r=mr(21,n);}else{float k=smoothstep(0.,1.,w),e=smoothstep(0.,1.,dot(uAr.xyz,p)+uAr.w);q=mix(mv(0,p),mix(mv(15,p),mv(18,p),k),e);r=mix(mr(0,n),mix(mr(15,n),mr(18,n),k),e);}} // плечо рукава держится за халат
vec4 o=uO*vec4(q,1.);vP=o.xyz;vN=mat3(uO)*r;vR=aP;vK=vec4(mt,pt,aK.z,w);gl_Position=uM*uW*o;}`,
`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 vP,vN,vR;varying vec4 vK;uniform sampler2D uTile,uRug;uniform vec3 uCa,uCb,uCc,uCd,uEye,uMo;uniform vec4 uFc,uWho;uniform float uT,uGone,uLid,uSay;uniform vec2 uLook;${FILM_}${NOISE_}${LIGHT}
float el(vec2 p,vec2 r,float a){float d=length(p/r);return 1.-smoothstep(1.-a/min(r.x,r.y),1.+a/min(r.x,r.y),d);}
// uFc: середина головы, подбородок, линия пояса, верх головы; uWho: возраст (0 ребёнок, 1 взрослый, 2 старый), женщина ли, усы, рост головы
void main(){float m=floor(vK.x+.5),pt=floor(vK.y+.5),ao=vK.z,gl=.0,sh=0.;vec3 N=normalize(vN),V=normalize(uE-vP),r=vR,sp;if(!gl_FrontFacing)N=-N;float D=length(uE-vP),near=1.-smoothstep(1.,4.,D),a=atan(r.x,r.z-.02),px=max(fwidth(r.y)+fwidth(r.x),.0004);
vec2 t=vec2(r.x*.95+r.z*.70,r.y*1.2);float z=rz(t*1.7)*.6+rz(vec2(r.x+r.z,r.y)*6.)*.4,h=0.,q=uWho.w;vec3 c=uCa,X=dFdx(vP),Y=dFdy(vP);
if(m<.5){ // халат, платье: пола с каймой, у женщин камзол поверх платья и оборки по подолу
float fold=sin(a*13.+r.y*7.+sin(r.y*19.)*.7)*.5+sin(a*7.-r.y*11.)*.5;h=.0035*fold*smoothstep(.0,.10,abs(r.y-uFc.z))+.0010*z;c*=.76+.42*z;
if(pt<.5){float up=step(uFc.z,r.y),ft=smoothstep(.0,.03,r.z);
if(uWho.y>.5){c=mix(c,uCd*(.70+.5*z),up);float e=max(smoothstep(.014,.010,abs(abs(r.x)-.028-.10*max(0.,r.y-uFc.z)))*ft*up,smoothstep(.012,.008,abs(r.y-uFc.z-.030))*up);c=mix(c,uCc,e*.9);
float y=length(vec2(r.x,r.z-.05)),f=fract((uFc.z-r.y+y*.35)*8.5);if(r.y<uFc.z-.03){h+=.0022*sin(a*46.+floor((uFc.z-r.y+y*.35)*8.5)*2.)*(1.-f);c*=1.-.42*smoothstep(.10,.0,f)-.10*f;}}
else{float x=r.x-.010-max(0.,r.y-uFc.z)*.22,e=smoothstep(.024,.020,abs(x))*ft*step(uFc.z-.16,r.y);vec3 u=texture2D(uTile,vec2(r.y*17.,(x+.024)/.048)).rgb;c=mix(c,mix(uCb,uCc,max(u.r,u.g)),e);c*=1.-.5*smoothstep(.004,.0,abs(x+.030))*ft*step(uFc.z-.16,r.y);}}}
else if(m<1.5){vec3 u=texture2D(uTile,vec2(a*1.9099,vK.y>1.5?r.x*9.+r.z*14.:r.y*20.)).rgb;c=mix(uCb,uCc,max(u.r,u.g)*.85)*(.8+.4*z);}
else if(m<2.5||m>4.5&&m<5.5||m>13.5&&m<15.5){float old=step(1.5,uWho.x),kid=step(uWho.x,.5);c=mix(vec3(.47,.285,.190),vec3(.42,.245,.160),old);c=mix(c,vec3(.55,.345,.245),max(kid,uWho.y*.75*(1.-.5*old)));c*=.93+.14*z;gl=.10;
if(m>4.5&&m<5.5){float s=q/.215;vec3 e=vec3(r.x-sign(r.x)*uEye.x,r.y-uEye.y,r.z-uEye.z)/s,n=normalize(e);float x=e.x/.0095,ya=uLook.x*.44,pi_=uLook.y*.34,ed=mix(.0040-.0016*x*x,-.0052+.0014*x*x,uLid),lid=smoothstep(-.0003,.0003,e.y-ed);vec3 g=normalize(vec3(sin(ya),sin(pi_),cos(ya)*cos(pi_)));float ir=acos(clamp(dot(n,g),-1.,1.)),R=mix(.285,.325,kid),pw=max(fwidth(ir),.004);
vec3 ey=mix(vec3(.50,.46,.43),vec3(.42,.27,.23),smoothstep(.62,1.05,abs(x))*.6),iris=mix(vec3(.095,.045,.022),vec3(.022,.011,.007),smoothstep(R*.62,R*.98,ir))*(.8+.5*rz(vec2(atan(n.y-g.y,n.x-g.x)*1.3,ir*2.)));ey=mix(ey,iris,smoothstep(R+pw,R-pw,ir));ey=mix(ey,vec3(.004),smoothstep(R*.42+pw,R*.42-pw,ir));ey*=mix(.38,1.,smoothstep(.0036,-.0004,e.y))*mix(.75,1.,smoothstep(1.15,.75,abs(x)));
sh=smoothstep(.060,.030,length(n.xy-g.xy-vec2(.085,.105)))*.55*(1.-lid)*(1.-uLid);c=mix(ey,c*mix(.92,.72,smoothstep(.0006,.0,abs(e.y-ed))*uLid),lid);gl=mix(.80,.08,lid);}
if(m<4.5&&pt>.5&&pt<1.5&&r.z>uFc.x){float y0=uEye.y,mo=uMo.y,s=q/.215,asp=abs(r.x);vec2 e=vec2(asp-uEye.x,r.y-y0);float k=smoothstep(uFc.x+.01,uFc.x+.05,r.z);
c=mix(c,c*vec3(1.10,.72,.62),(el(vec2(asp-uEye.x*1.30,r.y-y0+.036*s),vec2(.026,.022)*s,.018)*.55+el(vec2(r.x,r.y-(y0*.50+mo*.50)),vec2(.020,.014)*s,.016)*.30)*k);
if(old>.5){float l=.5+.5*sin((r.y-y0-.045*s)*560./s+asp*18.);c*=1.-.13*pow(l,3.)*smoothstep(.030*s,.042*s,r.y-y0)*k;c*=1.-(.13+.07*uWho.y)*exp(-pow((e.y+.0125*s-e.x*e.x*9./s)/(.0030*s),2.))*smoothstep(.0150*s,.0080*s,abs(e.x))*k; // мешочек под глазом
{float cx=e.x-.0125*s,fa=abs(fract((e.y+.001*s)/(.0042*s+.22*max(0.,cx))+.5)-.5);c*=1.-.15*smoothstep(.16,.02,fa)*smoothstep(.0,.004*s,cx)*smoothstep(.0150*s,.0060*s,cx)*smoothstep(.0090*s,.0060*s,abs(e.y+.001*s))*k;} // лучики у глаз
{vec2 A=vec2(.0170*s,mo+.026*s),B=vec2(.0300*s,mo-.006*s),D_=B-A;float tt=clamp(dot(vec2(asp,r.y)-A,D_)/dot(D_,D_),0.,1.),dd=length(vec2(asp,r.y)-A-D_*tt)/(.0050*s);c*=1.-(.15+.09*uWho.y)*exp(-dd*dd)*sin(3.14*clamp(tt*.9+.05,0.,1.))*k;}} // складка от носа к углу рта
float x=e.x/(.0100*s);c*=1.-.22*smoothstep(.0016*s+px,.0,abs(e.y-(.0066-.0022*x*x)*s))*smoothstep(1.15,.8,abs(x))*k*(1.-kid*.35);c*=1.-.12*smoothstep(.0020*s+px,.0,abs(e.y+(.0066-.0020*x*x)*s))*smoothstep(1.05,.6,abs(x))*k; // складка века, тень под глазом
vec3 br=old>.5?mix(vec3(.50,.48,.44),vec3(.20,.17,.15),uWho.y*.8):vec3(.030,.018,.013);float bw=.0190*s,bx=(asp-uEye.x-.0015*s)/bw,by=(e.y-(.0205-.0055*bx*bx+.0016*bx-.0016*old*(1.-uWho.y))*s)/(1.+.45*old*(1.-uWho.y));c=mix(c,br,smoothstep(.0036*s*(1.-.5*max(0.,bx))*(1.-.28*uWho.y)+px*.6,.0010*s,abs(by))*smoothstep(1.08,.80,abs(bx))*mix(.86,.55,max(kid,uWho.y*.4))*(.75+.5*rz(r.xy*vec2(90.,24.)))*k);
float lw=.0215*s*mix(1.,.92,uSay),lx=r.x/lw,ly=r.y-mo,cu=.0022*s*lx*lx,ou=.0060*s*uSay*(1.-lx*lx),tp=(.0092-.0022*exp(-lx*lx*30.))*s*(1.-lx*lx)+ou*.5,bt=.0094*s*(1.-lx*lx)+ou;float lip=smoothstep(-px,px*.5,min(tp-(ly-cu),ly-cu+bt))*step(abs(lx),1.);vec3 lc=mix(vec3(.40,.140,.095),vec3(.50,.140,.105),uWho.y*(1.-old));c=mix(c,lc*(.86+.26*smoothstep(-.004,.004,-ly)),lip*mix(mix(.70,.42,old),.55,kid)*k);
c=mix(c,mix(vec3(.100,.034,.026),vec3(.050,.014,.012),uSay),smoothstep(.0017*s+px*.7+ou*.55,.0005*s+ou*.40,abs(ly-cu+ou*.25))*smoothstep(1.02,.70,abs(lx))*k*mix(.80,.95,uSay));
if(uWho.z>.5)c=mix(c,vec3(.030,.020,.016),smoothstep(.0048*s,.0020*s,abs(ly-.0172*s+asp*.26))*smoothstep(.0270*s,.0200*s,asp)*mix(.55,1.,smoothstep(.0002,.0022*s,asp))*.88*(.7+.6*rz(r.xy*vec2(120.,30.)))*k);
if(uWho.z>1.5)c=mix(c,vec3(.034,.022,.018),el(vec2(r.x,r.y-mo+.0245*s),vec2(.0125,.0125)*s,.004)*.80*(.7+.6*rz(r.xy*vec2(90.,30.)))*k);}
else if(pt>.5&&pt<1.5&&uWho.y<.5&&r.y>uEye.y+.0){c=mix(c,vec3(.10,.070,.058),.55*smoothstep(.0,.02,r.y-uEye.y));}}
else if(m<3.5)c=vec3(.040,.027,.020)*(.35+1.7*rz(vec2(a*3.,r.y*9.)));
else if(m<4.5){c=vec3(.54,.51,.46)*(.80+.34*z);if(pt>.5&&r.y>uEye.y+.02){float l=sin(r.y*150.+a*3.+sin(a*2.)*1.5);h=.0030*l;c*=.90+.10*l;}else h=.0030*sin(a*9.+r.y*13.)*.6+.0010*z;
if(uWho.y>.5&&r.z>uFc.x-.02){float s=q/.215;vec2 p=vec2(r.x,r.y-uFc.y-.055*s);float d=(length(p)-.128*s)/(.030*s),ed=smoothstep(-.02,.03,d)*smoothstep(1.02,.97,d)*step(p.y,.0);vec3 u=texture2D(uTile,vec2(atan(p.x,-p.y)*2.9,d)).rgb;float th=max(max(u.r,u.g),smoothstep(.10,.05,min(d,1.-d)));c=mix(c,mix(uCa,vec3(.40,.03,.04),.55)*(.7+.4*z),ed*th*.92);h-=.0014*ed*th;} // кесте на кимешеке
}
else if(m>6.5&&m<7.5)c=vec3(.020,.012,.010); // ресницы
else if(m<6.5){c=vec3(.070,.036,.022)*(.7+.6*z);gl=.25;}
else if(m<8.5){c=vec3(.46,.44,.40);gl=.8;sh=0.;}
else if(m<9.5){float s=rz(vec2(a*2.2+r.x*9.,r.y*1.1)),b_=smoothstep(.18,.74,vK.w+(rz(vec2(a*9.+r.x*30.,r.y*7.))-.5)*.85);c=mix(vec3(.42,.245,.160),vec3(.54,.53,.50)*(.50+.80*s),b_);h=.0030*rz(vec2(r.x*34.+a*3.,r.y*3.))*b_;}
else if(m<16.5){vec3 u=texture2D(uTile,vec2(a*1.2732,(r.y-uFc.w+.05)*12.)).rgb;c=mix(uCb,uCc,max(u.r,u.g)*step(r.y,uFc.w-.012))*(.75+.45*z);h=.0016*u.r;}
else if(m<17.5){float f=rz(vec2(a*5.,r.y*16.));c=vec3(.085,.050,.030)*(.30+1.8*f);h=.0060*f;}
else if(m<18.5){c=uCb*(.7+.5*z);float l=abs(fract(a*.6366)-.5);c*=1.-.4*smoothstep(.02,.0,l);}
else if(m<19.5){c=vec3(.62,.60,.54)*(.80+.34*z);float l=abs(fract(a*.6366)-.5);c=mix(c,vec3(.05,.035,.03),smoothstep(.022,.012,l)*.8*step(uFc.w-.06,r.y));h=.0014*z;}
else if(m<20.5||m>22.5){c=vec3(.026,.017,.013)*(.5+1.2*rz(vec2(a*4.+r.x*20.,r.y*3.)));gl=.35;}
else if(m<21.5)c=mix(vec3(.60,.56,.48),vec3(.10,.07,.05),smoothstep(.45,.8,rz(vec2(r.x*20.,r.y*7.))));
else{float x=abs(fract(a*2.2282)-.5),y=abs(r.y-uFc.z);c=uWho.y>.5?vec3(.40,.38,.34):vec3(.060,.030,.018)*(.8+.4*z);float s=smoothstep(.30,.24,x)*smoothstep(.019,.015,y);c=mix(c,vec3(.48,.45,.40),s*(1.-uWho.y*.0));gl=mix(.15,.75,s);h=.002*s;}
if(near>.01&&h!=0.){vec3 P=cross(Y,N),Q=cross(N,X);float e=dot(X,P);e=abs(e)<1e-12?1e-12:e;vec3 g=(P*dFdx(h)+Q*dFdy(h))/e;float l=length(g);g*=min(1.,.6/max(l,1e-5));N=normalize(N-g*near);}
vec3 l=lum(vP,N,V,ao,gl,sp)+vec3(.030,.0195,.0125)*(.25+.75*max(0.,dot(N,V)))*ao*min(1.,uF+uLamp),o=c*l*2.35;float f=pow(1.-max(0.,dot(N,V)),3.);o+=c*f*l*.8;if(m>1.5&&m<2.5||m>13.5&&m<15.5)o+=c*vec3(1.,.35,.18)*uF*.018;o+=sp*mix(vec3(.30),c,.4)*1.2+vec3(1.,.72,.42)*sh*uF*.5;gl_FragColor=vec4(film(o*uGone),1.);}`];
// пламя, пар, дым: полупрозрачные полотна лицом к глазу
const FLAME_=[`attribute vec2 aP;uniform mat4 uM,uW;uniform vec3 uE,uC;uniform vec2 uZ;varying vec2 vQ;void main(){vec3 v=normalize(vec3(uE.x-uC.x,0.,uE.z-uC.z)),x=vec3(v.z,0.,-v.x);gl_Position=uM*uW*vec4(uC+x*aP.x*uZ.x+vec3(0.,(aP.y*.5+.5)*uZ.y,0.),1.);vQ=vec2(aP.x,aP.y*.5+.5);}`,`precision highp float;varying vec2 vQ;uniform float uT,uK,uA;uniform sampler2D uRug;
float ns(vec2 p){return texture2D(uRug,p*.03125).r;}
void main(){vec2 q=vQ;if(uK<.5){float y=q.y,n=ns(vec2(q.x*2.0,y*2.1-uT*1.7))*.6+ns(vec2(q.x*4.6+7.,y*4.6-uT*3.1))*.4,x=q.x+(n-.5)*1.15*y+.10*sin(uT*2.3)*y*y,w=(.66-.56*y)*smoothstep(-.04,.10,y)*(1.-.30*y),d=abs(x)/max(w,.02)+(1.-n)*y*1.25+smoothstep(.55,1.,y)*.9,a=1.-smoothstep(.42,1.05,d),k=1.-smoothstep(.0,.60,d);
vec3 c=mix(vec3(.80,.13,.010),vec3(1.,.42,.07),a)*a*.72+vec3(1.,.78,.36)*k*.50;gl_FragColor=vec4(c*uA,a*.30*uA);}
else if(uK<1.5){float r=length(vec2(q.x,(q.y-.5)*2.));gl_FragColor=vec4(vec3(1.,.44,.14)*pow(max(0.,1.-r),2.4)*uA,0.);} // ореол
else if(uK>2.5){vec2 g=vec2(q.x*8.+.8*sin(q.y*6.+uT*1.3),q.y*11.-uT*1.25),i=floor(g),e=fract(g)-.5;float h=fract(sin(dot(i,vec2(12.9898,78.233)))*43758.5453),s=step(.86,h);e+=(vec2(fract(h*97.),fract(h*57.))-.5)*.6;s*=exp(-dot(e*vec2(1.,2.3),e*vec2(1.,2.3))*170.)*smoothstep(.02,.14,q.y)*(1.-smoothstep(.25+.7*fract(h*31.),.35+.7*fract(h*31.),q.y))*(1.-smoothstep(.45,.95,abs(q.x)));gl_FragColor=vec4(vec3(1.,.55,.18)*s*1.7*uA,0.);} // искры
else{float y=q.y,a0=ns(vec2(q.x*1.3+uC2(),y*2.2-uT*.35)),b0=ns(vec2(q.x*2.8+a0*1.5,y*4.6-uT*.55+3.)),n=a0*.55+b0*.45,x=q.x+(a0-.5)*1.0*(.3+y),e=exp(-x*x*5.)*(1.-smoothstep(.7,1.,abs(q.x))),a=smoothstep(.34,.82,n)*e*smoothstep(0.,.12,y)*pow(1.-y,1.2)*uA;gl_FragColor=vec4(vec3(.62,.50,.40)*a*.55,a*.55);}}`.replace('uC2()','0.')];
