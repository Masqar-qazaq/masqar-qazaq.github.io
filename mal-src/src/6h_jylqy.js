/* ---------- живая лошадь (Арсен 30.12.2026: прежние «были лучше» — поэтому тело, масти и густая грива прежние; новое — шерсть, глаза, морда, ноги, копыта) ----------
   тело прежней лошади сглажено и долеплено (jylqy/bas_jy.py), скелет, веса и движения прежние; грива, чёлка и хвост — прядями, висят по отвесу и треплются на скаку */
// средний цвет прежних шкур: бок и ноги; дальше — оттенок самой лошади
const TERI=[[[.1179,.0363,.0088],[.0135,.0085,.0050]],[[.0730,.0213,.0102],[.0095,.0066,.0046]],[[.2198,.0798,.0297],[.2350,.1150,.0560]],[[.3365,.2053,.0961],[.0230,.0150,.0095]],[[.0165,.0124,.0106],[.0150,.0110,.0092]],[[.2447,.2536,.2334],[.0320,.0310,.0285]],[[.0714,.0253,.0134],[.0560,.0200,.0110]]];
// көк ат: яблоки — светлые пятна в тёмной сетке
const ALMA=`float alma(vec3 r,float n1,float n2,float sd,float hd,float lg,float top){float x=abs(r.x);vec2 q=vec2(r.z,r.y+x*.9)*13.+vec2(n2,n1)*.55+sd*9.,i=floor(q);float f1=9.,f2=9.;for(int k=0;k<9;k++){vec2 g=i+vec2(mod(float(k),3.)-1.,floor(float(k)/3.)-1.),o=fract(sin(vec2(dot(g,vec2(127.1,311.7)),dot(g,vec2(269.5,183.3))))*43758.5453);o=g+.16+.68*o-q;float d=dot(o,o);if(d<f1){f2=f1;f1=d;}else f2=min(f2,d);}f1=sqrt(f1);f2=sqrt(f2);float ap=smoothstep(.02,.42,f2-f1)*smoothstep(.72,.25,f1),on=(1.-hd)*(1.-lg)*smoothstep(.95,.55,r.z)*(.45+1.1*max(0.,n1+.28));return mix(1.,mix(.76,1.22,ap),clamp(on,0.,1.))*(1.-.055*top);}
`;
const JAT=`float gls=1.,yS=.5;vec3 coat(vec3 r,float h,out float sk){vec3 H=r-uHd,A=vA.rgb,M=vB.rgb,P=vI.rgb,c;float sd=vI.w,x=abs(r.x),hs=(-.71325*H.y+.70091*H.z)*1.0152,hh=(.70091*H.y+.71325*H.z)*1.0152,hd=smoothstep(-.05,.05,hs+.35*hh+.035)*step(.9,r.z)*step(1.3,r.y),ty=floor(vA.a+.5),fr=step(0.,r.z);
float n1=nz(vec2(r.z*.42+sd*3.1,r.y*.40+r.x*.5+sd)),n2=nz(vec2(r.z*1.9+r.x*1.3+sd*5.,r.y*2.1)),
#ifdef VX
n3=0.,
#else
n3=nz(vec2(r.z*7.+r.x*4.,r.y*7.3+sd*2.)),
#endif
e=n2*.7+n3*.45,lg=(1.-hd)*mix(smoothstep(.98,.84,r.y)*step(r.z,-.24),smoothstep(.92,.78,r.y)*step(.38,r.z),fr);
// ход шерсти крупными прядками: по боку — назад, по шее — вниз и назад, по ногам — вниз

#ifdef VX
float st=0.;
#else
float a=texture2D(uRug,vec2(r.z*1.9+r.y*.8+r.x,r.y*17.-r.z*7.1+r.x*5.)).r,b=texture2D(uRug,vec2(r.y*2.3+r.z*1.4,r.z*17.-r.y*10.5+r.x*9.)).r,d=texture2D(uRug,vec2(r.y*2.6+.3,r.z*19.+r.x*21.)).r,nk=smoothstep(.46,.66,r.z)*(1.-hd)*(1.-lg),d2=texture2D(uRug,vec2(r.y*2.4,r.x*19.+r.z*3.)).r,st=mix(mix(mix(a,b,nk),d,max(lg,hd*.5)),d2,smoothstep(.55,.85,vG.w))-.5;
#endif
c=A*(1.+.34*n1+.26*n2);float top=smoothstep(.98,1.42,r.y+e*.1)*(1.-hd);c*=mix(1.12,.76,top);c=mix(c,c*1.16+A*.05,smoothstep(.96,.80,r.y+e*.05)*(1.-lg)*(1.-hd)*step(ty,2.5)*.7);
c=mix(c,c*vec3(1.25,1.18,1.10),(1.-smoothstep(.05,.13,length(vec3(x-.25,r.y-.98,r.z+.27)*vec3(.5,1.,1.))))*.5); // подпал в паху
if(ty>2.5&&ty<3.5&&VXN<.5)c*=alma(r,n1,n2,sd,hd,lg,top); // көк: яблоки
// тёмные ноги, храп, кончики ушей; у құлы — ремень по хребту
float wob=e*.07,dk=fr>.5?smoothstep(.66,.42,r.y+wob):smoothstep(.80,.50,r.y+wob);dk*=(1.-hd)*max(lg,step(r.y,.62));if(ty>.5&&ty<4.5){c=mix(c,P*(1.+.4*n2)*mix(1.,.62,smoothstep(.60,.18,r.y)),dk*.97);float mz=smoothstep(.34,.49,hs+e*.05)*hd;c=mix(c,ty>1.5&&ty<2.5?mix(P,c*.45,.15):vec3(.0060,.0048,.0044),mz*(ty>3.5?.6:ty>1.5&&ty<2.5?.88:.95));c=mix(c,P,hd*smoothstep(.02,.07,H.y-.03+e*.03)*step(.035,x)*.75);c=mix(c,c*.55,(1.-smoothstep(.022,.050,length(vec3(x-.1050,H.yz-vec2(-.1852,.1014)))))*.55);}
else{float mz=smoothstep(.42,.54,hs+e*.05)*hd;c=mix(c,c*vec3(.80,.74,.72),mz*.7);if(ty>4.5)c=mix(c,P,dk*.0);}
if(ty>1.5&&ty<2.5){float ln=smoothstep(.020,.010,x+e*.012)*(1.-hd)*smoothstep(1.28,1.33,r.y)*step(-.9,r.z);c=mix(c,P,ln*.85);}
// под гривой и на репице кожа тёмная от волоса
{float cy=mix(1.455,1.885,clamp((r.z-.46)/.62,0.,1.)),cr=smoothstep(.10,.02,cy-r.y+x*.35)*smoothstep(.36,.46,r.z)*smoothstep(1.13,1.06,r.z);c=mix(c,M*mix(.50,.86,smoothstep(.04,.20,M.r))*(1.+1.1*n3),cr*.95);gls=1.-cr;
#ifdef VX
if(uNear<.5){float dp=.27*smoothstep(.42,.74,r.z)*smoothstep(1.10,.92,r.z)+.01,cv=smoothstep(dp,dp*.55,cy-r.y+.22*n2)*smoothstep(.02,.07,cy-r.y)*smoothstep(.46,.60,r.z)*smoothstep(1.06,1.0,r.z)*uMn;c=mix(c,M*.80,cv*.9);}
#endif
c=mix(c,M*.6,smoothstep(.054,.042,x)*max(smoothstep(-.716,-.732,r.z),smoothstep(1.29,1.32,r.y)*smoothstep(-.615,-.655,r.z)));}
{float nr=1.-smoothstep(6.,22.,length(uE-vP)/vE.w);c*=1.+st*mix(.54,.30,smoothstep(.07,.26,c.r))*mix(.55,1.,h)*nr;
#ifndef VX
float w1=max(nk,lg);yS=mix(mix(texture2D(uRug,vec2(r.z*3.+r.y*4.,r.y*15.-r.z*3.+r.x*9.)).r,texture2D(uRug,vec2(r.y*3.+r.z*2.,r.z*15.-r.y*8.+r.x*9.)).r,w1),texture2D(uRug,vec2(hs*3.4,hh*13.+r.x*11.)).r,hd);yS=mix(.5,yS,1.-.75*smoothstep(1.885,1.92,r.y));c*=1.+(yS-.5)*mix(mix(.46,.30,smoothstep(.07,.26,c.r)),.22,hd)*nr;
#endif
float zS=nz(vec2(r.z*1.3+r.y*.5,r.y*2.2+r.x)*1.1);c*=mix(vec3(1.),vec3(1.+zS*.52,1.+zS*.40,1.+zS*.24),1.-hd*.5);}
// белое: звёздочка, проточина, лысина; носочки
float wm=vB.a,w=0.;if(wm>.01){float k=fract(sd*17.3),bl=abs(H.x+.006*sin(hs*24.+sd*9.))+e*.012;if(wm>.85)w=smoothstep(.036,.026,bl-.012*smoothstep(.30,.48,hs)-.010*smoothstep(.16,.10,hs))*smoothstep(.045,.085,hs+e*.02);else if(wm>.45)w=smoothstep(.016,.009,bl-.014*smoothstep(.15,.11,hs))*smoothstep(.07,.10,hs)*smoothstep(.50,.44,hs);else w=1.-smoothstep(.016,.024,length(vec2(bl,(hs-.155)*.72))+e*.006);w*=hd*step(-.075,hh);
float q=r.x>0.?.13:.57;q=fract(sd*7.7+q+fr*.31);float so=step(q,wm*.95),ht=.20+.20*fract(q*9.1)*step(.5,wm)+.14*step(.9,wm);w=max(w,so*smoothstep(ht+.02,ht-.02,r.y+e*.045));c=mix(c,vec3(.41,.365,.305)*(1.+.6*n2),w);}
// копыто: венчик, кольца роста; светлое под носочком
vec2 q0=fr>.5?vec2(.127,.594):vec2(.123,-.568);float hf=smoothstep(.0035,-.0015,r.y-(.1108+.553*(r.z-q0.y)-9.9*(x-q0.x)*(x-q0.x)))*step(r.y,.19);if(hf>0.){float rg=sin((r.y-.30*(r.z-q0.y))*330.+n2*9.)*.045+nz(vec2(r.x*9.+r.z*7.,r.y*.9))*.5;vec3 k=mix(vec3(.0125,.0102,.0088),vec3(.118,.082,.052),w*.9)*(1.+rg*.7)*mix(.75,1.15,smoothstep(.0,.09,r.y));c=mix(c,k,hf);}
// ноздри, губы, кожа у рта
float ms=smoothstep(.25,.65,vX.z)*hd,ed=-.1125-.10*(hs-.52)*(hs-.52)*10.,lp=smoothstep(.0034,.0008,abs(hh-ed))*smoothstep(.465,.53,hs)*hd,mu=smoothstep(.47,.56,hs+e*.02)*hd;c=mix(c,vec3(.0125,.0100,.0095)+w*vec3(.19,.095,.085),mu*.6);c=mix(c,vec3(.010,.007,.007),max(lp,ms*.92));
float in_=vX.y*step(1.7,r.y);c=mix(c,mix(c*.45,vec3(.16,.12,.095),.35),in_*.8);sk=max(max(hf*.42,ms*.6),mu*.22);return c;}
`;
// глаз: верхнее веко круче спереди, угол к носу опущен; радужка тёмная, зрачок большой и лежит по земле, как ни наклони голову; в выпуклом глазу — небо с чёткой кромкой
const HEYE=`if(m>.5){vec2 u=vec2(vU.x*2.,vU.y);float sd=step(1.,u.x);vec2 p=vec2(fract(u.x),u.y)*2.-1.;p.x*=sd>.5?-1.:1.;float bl=vG.z,x=p.x,top=.57*(1.-pow(abs(x+.10)*.98,2.3))-.05*x,bot=-.50*(1.-pow(abs(x-.02),2.1)*1.05)-.05*x-.08*smoothstep(-.55,-.95,x);
bot=mix(bot,bot*.35-.05,bl);top=mix(top,bot+.02,bl);float aa=fwidth(p.y)*1.2+.012,in_=smoothstep(top+aa,top-aa,p.y)*smoothstep(bot-aa,bot+aa,p.y)*step(abs(x),.985);vec2 g=p-vec2(vG.x*(sd>.5?-1.:1.)-.05,vG.y+.03);float r=length(g),an=atan(g.y,g.x),fb=nz(vec2(an*.55,r*.5))*1.1+nz(vec2(an*1.9,r*1.3))*.8,ph=.59+.85*asin(clamp(-T.y,-1.,1.)),cp=cos(ph),sp_=sin(ph);vec2 q=vec2(g.x*cp-g.y*sp_,g.x*sp_+g.y*cp);
vec3 c=mix(vec3(.0125,.0062,.0034),vec3(.021,.0108,.0054),fract(vI.w*5.3))*(1.+.9*fb)*mix(1.35,.38,smoothstep(.42,.84,r));c=mix(c,vec3(.0022,.0022,.0028),smoothstep(1.14,.90,length(q/vec2(.50,.36))));c=mix(c,vec3(.0085,.0060,.0052),smoothstep(.80,.92,r));
float sh=mix(.30,1.,smoothstep(top,top-.40,p.y)),fw=fires(N),fn=pow(1.-max(0.,dot(N,V)),3.);vec3 R=reflect(-V,N),l=(sky(N,1.)+DSK*1.2*max(0.,dot(N,S)*.7+.3)+HOT*uFire*fw*1.6)*sh,o=c*l*2.6;
o+=(DSK*9.*pow(max(0.,dot(R,S)),180.)+(AMB*(.05+.20*smoothstep(.1,.9,R.y)+.34*fn)+DSK*.06)*smoothstep(-.12,.42,R.y)+AMB*.30*smoothstep(.45,1.,R.y))*smoothstep(top+.04,top-.46,p.y)+(vec3(.30,.33,.40)*pow(max(0.,dot(R,normalize(vec3(.35,.85,.35)+V*.25))),420.)+HOT*uFire*fw*.25)*mix(.35,1.,sh);
float lu=p.y-top,ld=max(lu,bot-p.y),us=smoothstep(-.1,.1,p.y-(top+bot)*.5),q_,sb=1.-smoothstep(.55,.98,abs(x));vec3 fc=coat(vR+vec3(sign(vR.x)*.002,.0135,-.006),.6,q_);float hr=texture2D(uStr,p*vec2(.17,.34)+vI.w).g,cr=smoothstep(.060,.012,abs(lu-.235-.07*x*x))*us*sb,rd=smoothstep(.090,.020,abs(lu-.125))*us*sb;
vec3 lid=mix(vec3(.0100,.0080,.0075),fc*(.60+.60*hr+.35*nz(p*.23+vI.w))+.003,smoothstep(.07,.40,ld*(1.+1.2*bl)))*(1.-.60*cr)*(1.+.45*rd)*(sky(normalize(N+V*.5+vec3(0.,.35*rd,0.)),1.)+DSK*max(0.,dot(N,S)*.6+.38)*1.4+HOT*uFire*fw*1.5)*2.3+AMB*.012*rd+AMB*.045*smoothstep(.040,.0,abs(bot-p.y-.035))*(1.-bl);
gl_FragColor=vec4(film(mix(lid,o,in_)*uDim),1.);return;}`,
// полный проход (самая кожа вблизи)
JEYE=(()=>{const q=JMN(1,1),a=q.indexOf('if(m>.5){vec2 u='),z='gl_FragColor=vec4(film(mix(lid,o,in_)*uDim),1.);return;}',b=q.indexOf(z)+z.length;return q.slice(0,a)+HEYE+q.slice(b)})(),
// свет шерсти: один на оба прохода
JLT=`float nv=dot(N,V),dn=mix(max(h,hf_),1.,max(sk,smoothstep(.004,.001,vE.x))),ao=vE.y*mix(.38,1.,pow(dn,.75))*mix(.45,1.,smoothstep(-.02,.15,vP.y/vE.w+.10*N.y));c*=mix(mix(.80,.60,uSnow),1.12,dn)*(.89+.22*t.g);
float ws=uSnow*gls*smoothstep(.35,1.,N.y+.35*(z-.5)+.3*(t.g-.5))*.52*h*(1.-sk)*(1.-.55*smoothstep(.04,.12,vE.x));c=mix(c,vec3(.50,.55,.66),ws);
float nl=dot(N,S),tl=dot(T,S),df=clamp(nl*.72+.28,0.,1.)*mix(.72,1.,sqrt(max(0.,1.-tl*tl)));vec3 l=sky(normalize(N+T*.25),ao)+DSK*1.45*df*mix(.45,1.,ao)+HOT*uFire*fw*1.7*mix(.4,1.,ao),o=c*l*2.3;
vec3 H1=normalize(V+S),H2=normalize(V+vec3(.277,.924,.185));float th=dot(T,H1),t2=dot(T,H2),sp=pow(sqrt(max(0.,1.-th*th)),30.)*smoothstep(-.15,.35,nl)*(1.-sk*.5),s2=pow(sqrt(max(0.,1.-t2*t2)),22.)*smoothstep(-.1,.5,N.y),gs=mix(2.6,1.0,uSnow),yb=(.50+1.00*yS)*mix(.42,1.,smoothstep(.008,.070,c.r));o+=((DSK*sp*1.5+AMB*s2*.9)*(.022+c*1.25)*gs*yb+AMB*.022*gs*pow(max(0.,N.y),2.))*mix(.45,1.,h)*ao*(1.-sk)*gls;
o+=(DSK*2.9*pow(max(0.,dot(N,H1)),20.)+AMB*1.30*pow(max(0.,dot(N,H2)),12.))*(.150+c*.50)*(.45+1.1*t.g)*yb*mix(1.,.22,uSnow)*mix(.55,1.,h)*ao*(1.-sk)*gls;
if(sk>.4)o+=(DSK*.42*pow(max(0.,dot(N,H1)),14.)+AMB*.14*pow(max(0.,dot(N,H2)),10.))*vE.y*sk;
o+=c*(DSK*2.2*pow(max(0.,-dot(V,S)*.6+.4),2.)+AMB*1.5)*pow(1.-max(0.,nv),2.6)*(.35+.65*h)*ao*1.5;gl_FragColor=vec4(film(o*uDim),h>.001?clamp(al,0.,1.):1.);`,
JMH=JEYE.slice(0,JEYE.indexOf('vec4 t=texture2D(uStr,vU.xy*uSt);float al=1.;'))+`float hf_=0.;vec4 t=texture2D(uStr,vU.xy*uSt*2.7+.37);float al=1.,sk;vec3 c=coat(vR,h,sk);float z=texture2D(uRug,vec2(vR.z*1.3+vR.y*.5,vR.y*2.2+vR.x)*1.1).r,fw=fires(normalize(N+T*.2));`+JLT+'}',
// лёгкий проход: окрас посчитан по вершинам — так рисуем слои шерсти и всех, кто дальше
JFV=`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 vP,vN,vT,vU;varying vec4 vE,vC,vW,vA,vI,vF;varying vec3 vR;uniform sampler2D uStr,uRug;uniform float uNear;uniform vec3 uE;uniform vec2 uSun;uniform float uFire,uDim,uSnow,uSt;${LIGHT}
vec3 sky(vec3 N,float ao){return(AMB*(.66+.34*N.y)*1.25+vec3(.95,.84,.68)*.020)*ao;}
float rg(vec2 p){return texture2D(uRug,p).r;}
`+ALMA+`void main(){float m=vE.z,h=vU.z,al=1.;vec4 t=vec4(.5);float yS=.5;if(m<.5){t=texture2D(uStr,vU.xy*uSt*2.7+.37);if(vE.x>.013)t=mix(t,texture2D(uStr,vU.xy*uSt),smoothstep(.013,.020,vE.x));if(h>.001){if(vE.x<.0006)discard;float w=fwidth(vU.x*uSt)*256.;al=(t.r-h)*mix(7.,3.,clamp(w*.3,0.,1.))+.5;if(al<.35)discard;}}
vec3 V=normalize(uE-vP),N=normalize(vN),S=normalize(vec3(uSun.x,.16,uSun.y)),T=normalize(vT),c=vC.rgb*vC.rgb;float sk=vC.a,gls=vF.y,z=vF.z,fw=vF.x,hf_=vF.w;
// вблизи слои шерсти несут и ход прядок, и яблоки; прядку берём ту, что здесь главная
if(uNear>.5&&m<.5){vec3 r=vR;float a=.5;if(vW.y<.98&&vW.z<.98){if(vW.x<.98)a=rg(vec2(r.z*1.9+r.y*.8+r.x,r.y*17.-r.z*7.1+r.x*5.));if(vW.x>.02)a=mix(a,rg(vec2(r.y*2.3+r.z*1.4,r.z*17.-r.y*10.5+r.x*9.)),vW.x);}if(vW.y>.02&&vW.z<.98)a=mix(a,rg(vec2(r.y*2.6+.3,r.z*19.+r.x*21.)),vW.y);if(vW.z>.02)a=mix(a,rg(vec2(r.y*2.4,r.x*19.+r.z*3.)),vW.z);
{float nr=(1.-sk)*(1.-smoothstep(6.,22.,length(uE-vP)/vE.w));float w1=max(vW.x,vW.y*(1.-vW.w));if(vW.w<.98){if(w1<.98)yS=rg(vec2(r.z*3.+r.y*4.,r.y*15.-r.z*3.+r.x*9.));if(w1>.02)yS=mix(yS,rg(vec2(r.y*3.+r.z*2.,r.z*15.-r.y*8.+r.x*9.)),w1);}if(vW.w>.02){vec3 H=r-vec3(0.,1.888,1.098);yS=mix(yS,rg(vec2((-.7241*H.y+.7115*H.z)*3.4,(.7115*H.y+.7241*H.z)*13.+r.x*11.)),vW.w);yS=mix(.5,yS,1.-.75*smoothstep(1.885,1.92,r.y));}c*=(1.+(a-.5)*mix(.56,.31,smoothstep(.07,.26,c.r))*nr)*(1.+(yS-.5)*mix(mix(.46,.30,smoothstep(.07,.26,c.r)),.22,vW.w)*nr);}if(vA.a>2.5&&vA.a<3.5)c*=alma(r,rg(vec2(r.z*.42+vI.w*3.1,r.y*.40+r.x*.5+vI.w))-.5,rg(vec2(r.z*1.9+r.x*1.3+vI.w*5.,r.y*2.1))-.5,vI.w,vW.w,vW.y*(1.-vW.w),smoothstep(.98,1.42,r.y)*(1.-vW.w));}
if(m>.5){vec2 p=vec2(fract(vU.x*2.),vU.y)*2.-1.;float e=1.-smoothstep(.62,.74,length(p*vec2(.80,1.42)));c=mix(c,vec3(.006,.004,.004),e);vec3 R=reflect(-V,N),l=sky(N,1.)+DSK*1.3*clamp(dot(N,S)*.7+.3,0.,1.)+HOT*uFire*fw*1.6;gl_FragColor=vec4(film((c*l*2.3+e*(DSK*5.*pow(max(0.,dot(R,S)),60.)+AMB*.75*smoothstep(.55,.98,R.y)+vec3(.30,.33,.40)*pow(max(0.,dot(R,normalize(vec3(.35,.85,.35)+V*.25))),60.)))*uDim),1.);return;}
`+JLT+'}',
// под седлом шерсть прижата
JVH=JVS.replace('vU=vec3(aU,h);','vU=vec3(aU,h);vG.w=abs(n.z);').replace('L=m<.5?L*(f.w>0.?mix(f.w,f.x,smoothstep(.040,.090,L)):f.x):0.;','L=m<.5?L*mix(1.,mix(f.x,min(f.x,1.15),smoothstep(.018,.042,L)),smoothstep(.0015,.006,L))*(1.-f.z*aE.w)*(1.-.42*smoothstep(.22,.50,aJ.z)):0.;').replace('if(m>4.5&&m<5.5)q.xyz+=d*aE.x*uLm.x*f.z;','if(m<.5)q.xyz-=n*.011*f.z*aE.w;');
const JVX=JVH.replace('void main(){',`uniform lowp sampler2D uRug;uniform vec3 uE,uHd;uniform float uGg;varying vec4 vC,vW,vF;uniform float uNear;float uMn;
#define VX
#define VXN uNear
float nz(vec2 p){return texture2D(uRug,p).r-.5;}
`+JHD.slice(JHD.indexOf('float fires('))+ALMA+JAT+'void main(){').replace(/\}$/,'{float sk_=0.;{vec4 h5=tx(uCp+5.);uMn=smoothstep(.35,.6,h5.x)*(1.-smoothstep(.04,.30,h5.y));}vec3 c_=m<.5?coat(aP,h,sk_):m<1.5?coat(aP+vec3(sign(aP.x)*.004,0.,-.004),1.,sk_):vec3(.5);vC=vec4(sqrt(max(c_,0.)),m<.5?sk_:0.);{float hd=step(1.3,aP.y)*smoothstep(1.02,1.09,aP.z),lg=(1.-hd)*mix(smoothstep(.98,.84,aP.y)*step(aP.z,-.24),smoothstep(.92,.78,aP.y)*step(.38,aP.z),step(0.,aP.z));vW=vec4(smoothstep(.46,.66,aP.z)*(1.-hd)*(1.-lg),max(lg,hd*.5),smoothstep(.55,.85,abs(aN.z*2.-1.)),hd);}vF=vec4(fires(normalize(vN+vT*.2)),gls,texture2D(uRug,vec2(aP.z*1.3+aP.y*.5,aP.y*2.2+aP.x)*1.1).r,h>.001?0.:.66*smoothstep(.20,.50,aJ.z));}}');
// ---------- пряди ----------
const MVS=`precision highp float;precision highp sampler2D;attribute vec3 aP,aJ;attribute vec2 aU;attribute vec4 aN,aD,aE,aB,aW,aI;uniform mat4 uM;uniform sampler2D uPose;uniform vec2 uPs;uniform float uT,uCp,uHp;varying vec3 vP,vN,vT;varying vec4 vU,vB,vE;varying vec2 vL;
vec4 tx(float c){return texture2D(uPose,vec2((c+.5)*uPs.x,(aJ.x+.5)*uPs.y));}
vec3 P0,X_,U_,G_;float gu,ln,kd,sd,lay,lift;vec4 d_;
vec3 at(float t){float q=min(1.,t/(.30*ln)),up=lift*4.*q*(1.-q);if(kd<1.5){float x0=aP.x*sd,R=max(d_.x,.03),dr=.06*(1.-sqrt(max(0.,1.-x0*x0/(R*R)))),tt=x0<0.?t+x0:t+dr,hu=.003+lay*.005+lift*smoothstep(0.,.024,t)*(1.-smoothstep(.05,.05+.34*ln,t));vec3 B=P0+U_*(dr+hu)-X_*sd*x0;if(tt<0.)return B+X_*sd*tt-U_*.06*(1.-sqrt(max(0.,1.-tt*tt/(R*R))));float k_=1.-min(1.,tt/.06),w=R*sqrt(max(0.,1.-k_*k_))+(d_.y-R)*clamp((tt-.04)/.11,0.,1.)+(d_.z-d_.y)*clamp((tt-.15)/.20,0.,1.3);w+=(.010+.008*(d_.w-1.)+lay*.026*smoothstep(0.,.10,tt))*smoothstep(0.,.035,tt);vec3 g=G_-X_*dot(G_,X_);return B+X_*sd*w+g*tt;}
vec3 g=G_-min(0.,dot(G_,U_)+.04)*U_;g=normalize(g);float a=d_.x*2.-1.;return P0+U_*(d_.y*.06*smoothstep(0.,.05,t)+.004+lay*.018+up)+g*t+X_*(a*(.34*t-.25*t*t)+(fract(aE.z*17.3)-.5)*.50*t*smoothstep(0.,.16,t));}
void main(){vec4 b=floor(aB*255.+.5)*3.;vec4 A=tx(b.x)*aW.x+tx(b.y)*aW.y,B=tx(b.x+1.)*aW.x+tx(b.y+1.)*aW.y,C=tx(b.x+2.)*aW.x+tx(b.y+2.)*aW.y;if(aW.z>0.){A+=tx(b.z)*aW.z+tx(b.w)*aW.w;B+=tx(b.z+1.)*aW.z+tx(b.w+1.)*aW.w;C+=tx(b.z+2.)*aW.z+tx(b.w+2.)*aW.w;}
vB=tx(uCp+2.);vec4 h=tx(uCp+5.);float s=aU.y,r=aE.z,sdh=tx(uCp+3.).w;kd=floor(aN.w*255./64.);vec4 q0=vec4(aP,1.);P0=vec3(dot(A,q0),dot(B,q0),dot(C,q0));X_=normalize(vec3(A.x,B.x,C.x));vec3 n=aN.xyz*2.-1.;U_=normalize(vec3(dot(A.xyz,n),dot(B.xyz,n),dot(C.xyz,n)));
// ветер и скачка: пряди отстают и взлетают
float v=h.y,w=.5+.5*sin(uT*.9+aI.x*.7+aI.y*.4),fl=sin(uT*10.5+r*3.+aP.z*5.-s*2.2)*v,wd=aE.y*.12*(kd>2.5?mix(.80,1.,step(.9,h.w)):h.w*mix(.55,1.,smoothstep(.25,.7,h.x)));vec3 wi=vec3(.10+.10*sin(uT*1.7+r*6.+aP.z*4.),0.,.05*sin(uT*2.1+r*9.))*w+(kd>1.5&&kd<2.5?vec3(0.,.16*v+.10*fl,-.50*v):vec3(0.,.62*v+.38*fl,-1.25*v-.12*fl));G_=normalize(vec3(0.,-1.,0.)+wi*(.35+.65*s)+(kd<1.5?vec3(0.,0.,(fract(r*11.3)-.66)*.46-.55*smoothstep(.86,1.02,aP.z)):vec3(0.)));vec3 p,T,N;
if(kd<2.5){sd=kd<.5?1.:-1.;ln=aE.x*.8*h.x;lift=aE.w*.06*min(1.,h.x*1.4);d_=kd<1.5?vec4(aD.xyz*.34*h.z,tx(uCp+4.).x):aD;lay=aD.w;gu=max(.12,-dot(G_,U_));float t=s*(.25+.75*s)*ln;s=t/ln;p=at(t);T=normalize(at(t+.006)-at(max(0.,t-.006)));N=kd<1.5?normalize(X_*sd+U_*.35):U_;}
else{ln=aE.x*1.3;lay=aD.w;T=normalize(vec3(dot(A.xyz,aD.xyz*2.-1.),dot(B.xyz,aD.xyz*2.-1.),dot(C.xyz,aD.xyz*2.-1.)));N=U_;p=P0+vec3(.10*sin(uT*1.5+r*5.),0.,.07*sin(uT*1.9+r*8.))*(.4+.6*w)*s*s*.42+vec3(.04*fl+.10*v*sin(r*19.+uT*3.1+s*3.),.34*v+.10*fl+.13*v*sin(r*31.+uT*4.3-s*4.),-.74*v)*pow(s,1.4)*ln-vec3(0.,.16*v*s*s*s*ln,0.);}
vec3 W=normalize(cross(T,N));float tw=(fract(r*13.7)-.5)*(kd>2.5?1.5:1.1)+.5*s*(fract(r*7.1)-.5);W=normalize(W*cos(tw)+N*sin(tw));p+=(N*.35+W)*sin(s*ln*(13.+9.*fract(r*5.3))+r*40.)*.016*s*min(1.,ln*2.5);float tp=kd>2.5?mix(.55,1.,smoothstep(0.,.25,s))*mix(1.,.38,smoothstep(.55,1.,s)):mix(.50,1.,smoothstep(0.,.20,s))*mix(1.,.30,smoothstep(.40,1.,s));p+=W*aU.x*wd*.5*tp;p.y=max(p.y,.015);
float c=cos(aI.w),z=sin(aI.w);vec3 Q=vec3(aI.x,0.,aI.y)+aI.z*vec3(p.x*c+p.z*z,p.y,p.z*c-p.x*z);gl_Position=uM*vec4(Q,1.);vP=Q;vN=vec3(N.x*c+N.z*z,N.y,N.z*c-N.x*z);vT=vec3(T.x*c+T.z*z,T.y,T.z*c-T.x*z);vU=vec4(aU.x*.5+.5,s,r,aE.y*.12);vE=vec4(lay,kd,aI.z,ln);vec4 r4=uM*vec4(aI.x+aI.z*(P0.x*c+P0.z*z),aI.z*P0.y,aI.y+aI.z*(P0.z*c-P0.x*z),1.);float pm=.5*uHp*length(vec3(uM[0][1],uM[1][1],uM[2][1]))*aI.z/max(r4.w,.01),lv=max(0.,.5*log2(6144./max(pm,1.)/2.4));vL=vec2(floor(lv),smoothstep(.30,.70,fract(lv)));}`;
const MFH=`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 vP,vN,vT;varying vec4 vU,vB,vE;varying vec2 vL;uniform sampler2D uStr,uRug;uniform vec3 uE;uniform vec2 uSun;uniform float uT,uFire,uDim,uSnow;${LIGHT}
vec3 sky(vec3 N,float ao){return(AMB*(.66+.34*N.y)*1.25+vec3(.95,.84,.68)*.020)*ao;}
float fires(vec3 N){vec3 a=vec3(1.45,.25,3.55)-vP,b=vec3(-3.2,.25,-2.45)-vP,c=vec3(3.0,.25,-2.55)-vP;return max(0.,dot(N,a)/length(a)+.18)/(1.+1.3*dot(a,a))+max(0.,dot(N,b)/length(b)+.18)/(1.+1.3*dot(b,b))+max(0.,dot(N,c)/length(c)+.18)/(1.+1.3*dot(c,c));}
void main(){float r=vU.z,s=vU.y;float k4=exp2(-2.*floor(vL.x+.5)),m_=s*vE.w;vec4 t=mix(texture2D(uStr,vec2(vU.x*vU.w*6.*k4+r*7.37,s*.98+.01)),texture2D(uStr,vec2(vU.x*vU.w*1.5*k4+r*3.91,s*.98+.01)),vL.y);float ed=min(vU.x,1.-vU.x)*vU.w,a=t.a*smoothstep(0.,.004,ed+.0035*t.r)*smoothstep(0.,.010,m_-(vE.y<1.5?.040:vE.y<2.5?.030:.020)*fract(t.g*3.7+t.r*1.9)+.002);a=(a-.5)/max(fwidth(a),.16)+.62;if(a<.3)discard;
vec3 V=normalize(uE-vP),N=normalize(vN),S=normalize(vec3(uSun.x,.16,uSun.y)),T=normalize(vT);N=normalize(N+cross(T,N)*(t.g-.5)*1.3);if(dot(N,V)<0.)N=normalize(N-V*dot(N,V)*1.4);
float lum=(.26+1.25*t.r)*mix(.74,1.,max(smoothstep(.40,.60,vB.r),1.-smoothstep(.06,.18,vB.r))),dk=1.-smoothstep(.02,.16,vB.r),ao=mix(mix(.52,.40,dk),1.,smoothstep(0.,.30,s+.12*vE.x))*mix(.66,1.,vE.x);vec3 c=vB.rgb*lum*(.87+.26*fract(r*3.7))*mix(1.,.56,dk)*mix(vec3(.84,.86,.76),vec3(1.),dk);c=mix(c,c*vec3(1.22,1.21,1.17),smoothstep(.25,1.,s)*mix(.60,.10,dk));float ws=uSnow*smoothstep(.45,1.,N.y+.4*(t.g-.5))*.35*step(vE.y,2.5)*smoothstep(.35,.0,s);c=mix(c,vec3(.50,.55,.66),ws);
float nl=dot(N,S),tl=dot(T,S),df=clamp(nl*.66+.34,0.,1.)*mix(.60,1.,sqrt(max(0.,1.-tl*tl))),fw=fires(N);vec3 l=sky(normalize(N+T*.2),ao)+DSK*1.45*df*ao+HOT*uFire*fw*1.7*ao,o=c*l*2.3;
vec3 H1=normalize(V+S),H2=normalize(V+normalize(vec3(.3,1.,.2)));float th=dot(T,H1)+(t.g-.5)*.10,t2=dot(T,H2)+(t.g-.5)*.10,s1=pow(sqrt(max(0.,1.-th*th)),60.)*smoothstep(-.1,.4,nl),s2=pow(sqrt(max(0.,1.-t2*t2)),40.);o+=(DSK*s1*mix(.95,.34,dk)+AMB*s2*1.35)*(.075+c*1.1)*(.55+.9*t.r)*ao;
o+=c*DSK*1.5*pow(max(0.,-dot(V,S)*.6+.4),2.)*ao*smoothstep(.1,.8,s);gl_FragColor=vec4(film(o*uDim),clamp(a,0.,1.));}`;
// лист прядей: волосы сверху вниз, у каждого своя длина и блеск
function locks(gl){const W=1024,H=256,r=rnd_(777),cl=Array.from({length:40},()=>[r(),r()*30-15,r()]),d=new Uint8Array(W*H*4),Z=new Float32Array(W*H);for(let i=0;i<W*H;i++){d[i*4]=70;d[i*4+1]=128}
  for(let k=0;k<620;k++){const x0=r()*W,C_=cl[(x0/W*40)|0],l=(r()<.62?.76+.24*r():.40+.5*r())*H,lu=(26+150*Math.pow(r(),1.3))*(.62+.85*C_[0]),w0=1.15+1.25*r(),z=r()*.7+C_[2]*.5,a1=C_[1]*.6+(r()-.5)*9,p1=C_[2]*6.28+r()*.7,f1=1.6+C_[0]*2.,a2=(r()-.5)*5,p2=r()*6.28,g=r()*255;for(let y=0;y<H;y++){if(y>l)break;const v=y/H,x=x0+a1*Math.sin(p1+v*f1)+a2*Math.sin(p2+v*11),w=w0*Math.min(1,(l-y)/(H*.16)+.18);for(let i=Math.floor(x-w);i<=x+w;i++){const q=(i+.5-x)/w;if(q*q>1)continue;const j=y*W+((i%W)+W)%W,zz=z+.3*(1-q*q);if(zz<Z[j])continue;Z[j]=zz;const e=j*4,sh=.55+.45*Math.sqrt(1-q*q);d[e]=Math.min(255,lu*sh+18);d[e+1]=Math.max(0,Math.min(255,g*.5+(q*.5+.5)*127));d[e+3]=255}}}
  const t=gl.createTexture();gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,W,H,0,gl.RGBA,gl.UNSIGNED_BYTE,d);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);const e=gl.getExtension('EXT_texture_filter_anisotropic');if(e)gl.texParameterf(gl.TEXTURE_2D,e.TEXTURE_MAX_ANISOTROPY_EXT,4);gl.activeTexture(gl.TEXTURE0);return t}
function jal_(m){const n=m.n,P=i16(m.P),U=new Int8Array(un(m.U).buffer),N=un(m.N),D=un(m.D),E=un(m.E),B=un(m.B),W=un(m.W),b=new ArrayBuffer(n*40),f=new Float32Array(b),u=new Uint8Array(b);for(let i=0;i<n;i++){const o=i*10,q=i*40;for(let c=0;c<3;c++)f[o+c]=P[c*n+i]/m.ps;f[o+3]=U[i]/127;f[o+4]=U[n+i]/127;for(let c=0;c<4;c++){u[q+20+c]=N[c*n+i];u[q+24+c]=D[c*n+i];u[q+28+c]=E[c*n+i];u[q+32+c]=B[c*n+i];u[q+36+c]=W[c*n+i]}}return{b:u,n,I:u16(m.I)}}
// сбруя пересажена на новое тело: правим только её точки в прежней сетке
function tack_(T){T.forEach((t,l)=>{const m=KIND.horse.rig.lod[l],f=new Float32Array(m.b.buffer),I=u16(t.i),P=i16(t.p),n=I.length;for(let k=0;k<n;k++){const o=I[k]*13;for(let c=0;c<3;c++){f[o+c]=P[c*n+k]/8000;f[o+5+c]=0}}})}
// личное: масть, грива, отметины, длина шерсти и гривы, скорость
function face4_(b,e){if(!b.tk){const t=TERI[b.coat]||TERI[0],g=b.tint.map(v=>v/127.5),s=b.seed*13.7%1,cl=b.coat;b.tk={A:(()=>{const q=t[0].map((v,i)=>v*g[i]),l=q[0]*.3+q[1]*.59+q[2]*.11;return q.map(v=>v*1.03-l*.03)})(),P:t[1].map((v,i)=>v*(cl===2?g[i]:1)),M:(()=>{const q=b.hair.map(v=>v*v/65025*1.05+.0015),l=q[0]*.3+q[1]*.59+q[2]*.11,k=q[0]>.25?.20:.42;return q.map(v=>v*(1-k)+l*k)})(),ty:cl===3?2:cl===5?3:cl===2||cl===6?5:cl===4?4:1,w:cl===6?1:s<.11?.3:s<.17?.6:0}}
  b.wl=e.cold?1:0;const M=b.M,o=OZ.horse.cp*4,w=(k,...v)=>M.set(v,o+k*4),c=b.tk,kid=b.type==='foal',t=e.t||0,sh=((b.bl_??=b.seed*7)+t*.19)%1<.020||b.shut?1:0;b.li=(b.li??0)+(sh-(b.li??0))*.5;w(0,Math.max(-.14,Math.min(.14,-(b.yaw||0)*.10)),0,b.li,1);w(1,...c.A,c.ty);w(2,...c.M,c.w);w(3,...c.P,b.seed);w(4,(e.cold?2.1:1)*(kid?1.5:1),e.cold?.10:.02,b.tack?1:0,0);const L=b.L??b.F.L;w(5,Math.max(.18,Math.min(1.12,L)),Math.min(1,b.vv??0),kid?.62:1,kid?.7:1)}
