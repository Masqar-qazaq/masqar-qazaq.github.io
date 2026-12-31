const LIGHT=`vec3 film(vec3 c){return pow(1.-exp(-c*3.2),vec3(.4545));}const vec3 AMB=vec3(.040,.053,.082),DSK=vec3(.105,.056,.036),HOT=vec3(1.,.47,.15);`;
// кости лежат в картинке uPose: строка — зверь, по три точки на кость
const VS=`precision highp float;precision highp sampler2D;attribute vec3 aP,aD;attribute vec2 aU;attribute vec4 aN,aB,aW,aE,aI,aJ,aC,aH;uniform mat4 uM;uniform sampler2D uPose;uniform vec2 uPs;uniform float uT;uniform vec4 uTile,uHair;uniform float uPet;varying vec3 vP,vN,vR;varying vec4 vU,vC,vH;varying vec4 vK;varying float vT;
vec4 tx(float b,float k){return texture2D(uPose,vec2((b*3.+k+.5)*uPs.x,(aJ.x+.5)*uPs.y));}
void main(){vec4 b=floor(aB*255.+.5);vec4 A=tx(b.x,0.)*aW.x+tx(b.y,0.)*aW.y,B=tx(b.x,1.)*aW.x+tx(b.y,1.)*aW.y,C=tx(b.x,2.)*aW.x+tx(b.y,2.)*aW.y;if(aW.z>0.){A+=tx(b.z,0.)*aW.z+tx(b.w,0.)*aW.w;B+=tx(b.z,1.)*aW.z+tx(b.w,1.)*aW.w;C+=tx(b.z,2.)*aW.z+tx(b.w,2.)*aW.w;}
vec4 q=vec4(aP,1.);vec3 n=aN.xyz*2.-1.,p=vec3(dot(A,q),dot(B,q),dot(C,q));float m=floor(aE.z*255.+.5),fx=aE.y;
if(m>.5&&m<1.5){float rg=uPet>0.?1.:aE.w;vec3 d=aD*mix(1.,uPet>0.?aJ.y:mix(aJ.y,max(aJ.y,.75),rg),smoothstep(0.,.3,fx)),r=vec3(dot(A.xyz,d),dot(B.xyz,d),dot(C.xyz,d));vec3 g=vec3(A.x,B.x,C.x)*d.x+vec3(0.,d.y,d.z);p+=mix(g,r,rg);}
if(m<.5||m>1.5||uPet>0.)n=normalize(vec3(dot(A.xyz,n),dot(B.xyz,n),dot(C.xyz,n)));
if(fx>0.){float s=fx*fx*aJ.y;p+=vec3(sin(uT*1.7+aJ.w*40.+aP.z*6.)*.030*s,.05*aJ.z*s,-.16*aJ.z*s+sin(uT*2.3+aJ.w*70.)*.012*s);}
float c=cos(aI.w),s=sin(aI.w);vec3 W=vec3(aI.x,0.,aI.y)+aI.z*vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);gl_Position=uM*vec4(W,1.);vP=W;vN=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vR=aP+aD;
vT=aH.a*255.;vU=vec4(m>2.5?aU:m>.5?uHair.xy+aU*uHair.zw:floor(vec2(mod(aC.a*255.+.5,2.),(aC.a*255.+.5)*.5))*uTile.xy+aU*uTile.xy,m,aI.z);vC=vec4(aC.rgb*2.,aN.w);vH=vec4(aH.rgb,fx);vK=vec4(aJ.w,step(127.5,aH.a*255.)+2.*step(3.5,aC.a*255.),mod(aH.a*255.,128.)/127.,aE.w);}`;
const FS=`precision highp float;varying vec3 vP,vN,vR;varying vec4 vU,vC,vH;varying vec4 vK;varying float vT;uniform vec3 uE,uHd,uEd;uniform sampler2D uOrn;uniform vec4 uNose;uniform vec4 uEye,uIris,uHair;uniform float uPet;uniform vec2 uSun;uniform float uFire,uDim,uSnow,uFade;uniform sampler2D uCoat,uRug;${LIGHT}
// собаки и кошки: лист хранит не цвет, а маски (тень, светлые места, маска с кожей), цвета у каждого свои, пятна — из шума по телу
float ala(vec3 p){return texture2D(uRug,vec2(p.z*.108+p.x*.10+vK.x*4.1,p.y*.118-p.x*.09+vK.x*6.7)).r*.62+texture2D(uRug,vec2(p.z*.31-p.y*.2+vK.x*1.7,p.y*.28+p.x*.24+vK.x*2.9)).r*.38;}
vec3 pelt(vec3 p,vec4 t,float y,float z,float hair){vec3 A=vC.rgb*vC.rgb*.25,B=vH.rgb*vH.rgb,q=p-uHd;float bl=smoothstep(.024,.012,abs(q.x)+(z-.5)*.02)*step(.0,q.y)*step(.03,q.z)*step(.45,fract(vK.x*5.7)),g=max(t.g,bl*step(uPet,1.5)),h=1.-smoothstep(.10,.30,length(q)*uPet),
v=ala(p*uPet)+.13*h+.10*smoothstep(-.30,-.42,p.z*uPet)-.34*smoothstep(-.005,-.045,q.y*uPet)*smoothstep(-.05,.02,q.z*uPet)*(1.-smoothstep(.25,.36,length(q)*uPet))-(.63-.15*fract(vK.x*7.3))+(y-.5)*.05,pt=smoothstep(.0,.03,v);vec3 c=mix(mix(A,B,g),mix(A,B,pt*(1.-.92*g)),step(.5,vK.y-2.*step(1.5,vK.y)));
float sk=smoothstep(.62,.88,t.b)*(1.-hair),mk=clamp(t.b*2.38,0.,1.)*(1.-sk)*vK.z*(1.-hair);c=mix(c,uPet>1.5?c*.20:vec3(.020,.015,.012),mk);c*=.52+.96*t.r;return mix(c,mix(vec3(.016,.012,.011),vec3(.40,.115,.10),smoothstep(.6,.9,t.r)),sk);}
void main(){float m=floor(vU.z+.5),D=length(uE-vP)/vU.w,nr=1.-smoothstep(5.,18.,D);vec4 t=texture2D(uCoat,vU.xy);vec3 c,N=normalize(vN),V=normalize(uE-vP);N*=sign(dot(N,V)+1e-4);float sh=0.,ao=vC.a;
float z=texture2D(uRug,vec2(vR.z*1.3+vR.y*.5,vR.y*2.2+vR.x)*1.1).r,y=texture2D(uRug,vec2(vR.z*3.+vR.y*7.,vR.y*15.-vR.z*2.+vR.x*9.)).r;
if(m>2.5){ // сбруя: көрпе с каймой и мүйіз по углам, кожа, серебро, подушка седла
vec2 q=vU.xy;float k=floor(vT+.5),n1=.75+.5*z;vec3 A=k<.5?vec3(.33,.030,.032):k<1.5?vec3(.035,.055,.20):k<2.5?vec3(.030,.12,.070):vec3(.050,.040,.036),L=vec3(.60,.52,.38);
if(m<3.5){vec2 e=min(q,1.-q)*vec2(.78,1.62);float d=min(e.x,e.y),u=e.x<e.y?q.y*13.:q.x*6.3;c=A;c=mix(c,L,smoothstep(.014,.010,abs(d-.022))+smoothstep(.010,.006,abs(d-.125)));if(d>.03&&d<.12)c=mix(vec3(.035,.026,.024),mix(c,L,.9),texture2D(uOrn,vec2(u,1.-(d-.03)/.09)).r*nr+.35*(1.-nr));c*=n1;}
else if(m<4.5){c=vec3(.082,.040,.020)*n1;sh=.10;}
else if(m<5.5){c=vec3(.42,.41,.39)*(.55+.9*y);sh=.75;}
else{c=(k<.5?vec3(.040,.060,.21):vec3(.30,.040,.036))*n1;}
if(m<3.5||m>5.5)sh=0.;}
else if(uPet>0.){vec3 p=vR*uPet;y=texture2D(uRug,vec2(p.z*4.+p.y*9.,p.y*19.-p.z*3.+p.x*11.)).r;float y2=texture2D(uRug,vec2(p.y*13.-p.x*7.,p.z*11.+p.y*4.)).r;N=normalize(N+(vec3(y,z,y2)-.5)*(m>.5?.35:uFade)*nr);
if(m>.5){float k=(vU.y-uHair.y)/uHair.w*1.1-.04;t.a*=smoothstep(.0,.42,k+.40*(y-.5));if(t.a<.45)discard;c=pelt(vR,vec4(.5,vC.a,0.,1.),y,z,1.)*(.72+.50*t.r);sh=.06;ao=vK.w;}
else{c=pelt(vR,t,y,z,0.);c*=1.+(y-.5)*.62*nr+(z-.5)*.22;sh=.07+.10*y*nr;float wet=smoothstep(.62,.88,t.b);sh=mix(sh,.55,wet);
// нос и глаза: миндалевидный разрез, тёмный ободок, радужка, зрачок, блик
{float q=length((vR-uNose.xyz)*vec3(1.,1.25,1.))/uNose.w,k=1.-smoothstep(.80,1.0,q);if(k>0.){c=mix(c,uIris.a>.5&&fract(vK.x*3.3)<.6?vec3(.36,.14,.12):vec3(.017,.013,.012),k);sh=mix(sh,.60,k);}}
vec3 d=(vec3(abs(vR.x),vR.yz)-uEye.xyz)/uEye.w;if(dot(d,d)<.0009){float cat=uIris.a,hh=d.x*uEd.z-d.z*uEd.x,vv=d.y+hh*.16-d.z*0.,lid=(cat>.5?.0128:vv>0.?.0098:.0085)*(1.-pow(min(1.,abs(hh)/.0158),2.2))-abs(vv)-max(0.,abs(hh)-.0148)*4.,rim=smoothstep(-.0036,-.0018,lid),in_=smoothstep(-.0010,.0006,lid);
if(vK.y>1.5)c=mix(c,vec3(.014,.010,.009),smoothstep(.0021,.0011,abs(vv+.0032-hh*hh*16.))*step(abs(hh),.0145));else{c=mix(c,vec3(.012,.009,.008),rim);if(in_>0.){float rr=length(vec2(hh,vv));vec3 ir=uIris.rgb*(.5+.8*smoothstep(.003,.012,rr))*(1.-.75*smoothstep(.0100,.0125,rr));float pu=cat>.5?smoothstep(.0044,.0030,length(vec2(hh,vv*.36))):smoothstep(.0062,.0050,rr);vec3 i=mix(mix(vec3(.20,.16,.13),ir,1.-smoothstep(.0130,.0142,rr)),vec3(.004),pu);i*=.62+.38*smoothstep(.0,.006,lid);i+=vec3(.62,.60,.58)*smoothstep(.0032,.0016,length(vec2(hh+.0030,vv-.0038)))*nr;c=mix(c,i,in_);sh=mix(sh,.45,in_);ao=mix(ao,1.,in_);}}}}}
else if(m>.5){t.a*=mix(1.,smoothstep(.02,.26,vH.a+.4*(y-.5)),uFade);if(t.a<.45)discard;c=vH.rgb*vH.rgb*(.22+1.0*t.r*t.r)*mix(1.,.62+.76*z,uFade);sh=mix(.17,.05,uFade)*t.r;N=normalize(N+vec3(0.,.35,0.));ao*=mix(.92,.80,uFade);}
else{c=t.rgb*t.rgb*vC.rgb;c*=1.+(y-.5)*.55*nr+(z-.5)*.35;sh=.13+.20*y*nr;float e=length(vec3(abs(vR.x),vR.yz)-uEye.xyz);if(e<.030){float k=smoothstep(.019,.014,e);c=mix(c,vec3(.010,.007,.005),k)+vec3(.55,.52,.50)*smoothstep(.0050,.0025,length(vec3(abs(vR.x),vR.yz)-uEye.xyz-vec3(.004,.0065,.0045)))*nr;sh=mix(sh,.25,k);}}
float w=uSnow*smoothstep(.35,1.,N.y+.35*(z-.5)+.25*(y-.5)*nr)*(uPet>0.?.20:m>.5&&m<2.5?.30:.50);if(m>2.5)w*=.7;c=mix(c,vec3(.50,.55,.66),w);sh*=1.-w;
vec3 S=normalize(vec3(uSun.x,.16,uSun.y)),l=AMB*(.66+.34*N.y)*1.25*ao+DSK*max(0.,dot(N,S)+.10)*1.35*mix(.45,1.,ao)+vec3(.95,.84,.68)*.020*ao;
vec3 f1=vec3(1.45,.25,3.55)-vP,f2=vec3(-3.2,.25,-2.45)-vP,f3=vec3(3.0,.25,-2.55)-vP;float w1=max(0.,dot(N,f1)/length(f1)+.18)/(1.+1.3*dot(f1,f1)),w2=max(0.,dot(N,f2)/length(f2)+.18)/(1.+1.3*dot(f2,f2)),w3=max(0.,dot(N,f3)/length(f3)+.18)/(1.+1.3*dot(f3,f3));l+=HOT*uFire*(w1+w2+w3)*1.7*mix(.4,1.,ao);
float fr=pow(1.-max(0.,dot(N,V)),3.);vec3 o=c*l*2.3+(AMB*.55+DSK*.30)*fr*ao*(.25+.5*uSnow);vec3 h=normalize(V+S),k=normalize(V+normalize(vec3(.3,1.,.2)));o+=sh*(DSK*2.6*pow(max(0.,dot(N,h)),22.)+AMB*1.1*pow(max(0.,dot(N,k)),14.)+HOT*uFire*(w1+w2+w3)*.3*pow(max(0.,dot(N,V)),6.))*ao;
gl_FragColor=vec4(film(o*uDim),m>.5&&m<2.5?clamp((t.a-.45)*4.+.3,0.,1.):1.);}`;
