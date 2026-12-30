const LIGHT=`vec3 film(vec3 c){return pow(1.-exp(-c*3.2),vec3(.4545));}const vec3 AMB=vec3(.040,.053,.082),DSK=vec3(.105,.056,.036),HOT=vec3(1.,.47,.15);`;
// кости лежат в картинке uPose: строка — зверь, по три точки на кость
const VS=`precision highp float;precision highp sampler2D;attribute vec3 aP,aD;attribute vec2 aU;attribute vec4 aN,aB,aW,aE,aI,aJ,aC,aH;uniform mat4 uM;uniform sampler2D uPose;uniform vec2 uPs;uniform float uT;uniform vec4 uTile,uHair;varying vec3 vP,vN,vR;varying vec4 vU,vC,vH;
vec4 tx(float b,float k){return texture2D(uPose,vec2((b*3.+k+.5)*uPs.x,(aJ.x+.5)*uPs.y));}
void main(){vec4 b=floor(aB*255.+.5);vec4 A=tx(b.x,0.)*aW.x+tx(b.y,0.)*aW.y,B=tx(b.x,1.)*aW.x+tx(b.y,1.)*aW.y,C=tx(b.x,2.)*aW.x+tx(b.y,2.)*aW.y;if(aW.z>0.){A+=tx(b.z,0.)*aW.z+tx(b.w,0.)*aW.w;B+=tx(b.z,1.)*aW.z+tx(b.w,1.)*aW.w;C+=tx(b.z,2.)*aW.z+tx(b.w,2.)*aW.w;}
vec4 q=vec4(aP,1.);vec3 n=aN.xyz*2.-1.,p=vec3(dot(A,q),dot(B,q),dot(C,q));float m=floor(aE.z*255.+.5),fx=aE.y;
if(m>.5&&m<1.5){vec3 d=aD*mix(1.,mix(aJ.y,max(aJ.y,.75),aE.w),smoothstep(0.,.3,fx)),r=vec3(dot(A.xyz,d),dot(B.xyz,d),dot(C.xyz,d));vec3 g=vec3(A.x,B.x,C.x)*d.x+vec3(0.,d.y,d.z);p+=mix(g,r,aE.w);}
else n=normalize(vec3(dot(A.xyz,n),dot(B.xyz,n),dot(C.xyz,n)));
if(fx>0.){float s=fx*fx*aJ.y;p+=vec3(sin(uT*1.7+aJ.w*40.+aP.z*6.)*.030*s,.05*aJ.z*s,-.16*aJ.z*s+sin(uT*2.3+aJ.w*70.)*.012*s);}
float c=cos(aI.w),s=sin(aI.w);vec3 W=vec3(aI.x,0.,aI.y)+aI.z*vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);gl_Position=uM*vec4(W,1.);vP=W;vN=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vR=aP+aD;
vU=vec4(m>.5?uHair.xy+aU*uHair.zw:floor(vec2(mod(aC.a*255.+.5,2.),(aC.a*255.+.5)*.5))*uTile.xy+aU*uTile.xy,m,aI.z);vC=vec4(aC.rgb*2.,aN.w);vH=vec4(aH.rgb,fx);}`;
const FS=`precision highp float;varying vec3 vP,vN,vR;varying vec4 vU,vC,vH;uniform vec3 uE,uEye;uniform vec2 uSun;uniform float uFire,uDim,uSnow,uFade;uniform sampler2D uCoat,uRug;${LIGHT}
void main(){float m=floor(vU.z+.5),D=length(uE-vP)/vU.w,nr=1.-smoothstep(5.,18.,D);vec4 t=texture2D(uCoat,vU.xy);vec3 c,N=normalize(vN),V=normalize(uE-vP);N*=sign(dot(N,V)+1e-4);float sh=0.,ao=vC.a;
float z=texture2D(uRug,vec2(vR.z*1.3+vR.y*.5,vR.y*2.2+vR.x)*1.1).r,y=texture2D(uRug,vec2(vR.z*3.+vR.y*7.,vR.y*15.-vR.z*2.+vR.x*9.)).r;
if(m>.5){t.a*=mix(1.,smoothstep(.02,.26,vH.a+.4*(y-.5)),uFade);if(t.a<.45)discard;c=vH.rgb*vH.rgb*(.22+1.0*t.r*t.r)*mix(1.,.62+.76*z,uFade);sh=mix(.17,.05,uFade)*t.r;N=normalize(N+vec3(0.,.35,0.));ao*=mix(.92,.80,uFade);}
else{c=t.rgb*t.rgb*vC.rgb;c*=1.+(y-.5)*.55*nr+(z-.5)*.35;sh=.13+.20*y*nr;float e=length(vec3(abs(vR.x),vR.yz)-uEye);if(e<.030){float k=smoothstep(.019,.014,e);c=mix(c,vec3(.010,.007,.005),k)+vec3(.55,.52,.50)*smoothstep(.0050,.0025,length(vec3(abs(vR.x),vR.yz)-uEye-vec3(.004,.0065,.0045)))*nr;sh=mix(sh,.25,k);}}
float w=uSnow*smoothstep(.35,1.,N.y+.35*(z-.5)+.25*(y-.5)*nr)*(m>.5?.30:.50);c=mix(c,vec3(.50,.55,.66),w);sh*=1.-w;
vec3 S=normalize(vec3(uSun.x,.16,uSun.y)),l=AMB*(.66+.34*N.y)*1.25*ao+DSK*max(0.,dot(N,S)+.10)*1.35*mix(.45,1.,ao)+vec3(.95,.84,.68)*.020*ao;
vec3 f1=vec3(1.45,.25,3.55)-vP,f2=vec3(-3.2,.25,-2.45)-vP,f3=vec3(3.0,.25,-2.55)-vP;float w1=max(0.,dot(N,f1)/length(f1)+.18)/(1.+1.3*dot(f1,f1)),w2=max(0.,dot(N,f2)/length(f2)+.18)/(1.+1.3*dot(f2,f2)),w3=max(0.,dot(N,f3)/length(f3)+.18)/(1.+1.3*dot(f3,f3));l+=HOT*uFire*(w1+w2+w3)*1.7*mix(.4,1.,ao);
float fr=pow(1.-max(0.,dot(N,V)),3.);vec3 o=c*l*2.3+(AMB*.55+DSK*.30)*fr*ao*(.25+.5*uSnow);vec3 h=normalize(V+S),k=normalize(V+normalize(vec3(.3,1.,.2)));o+=sh*(DSK*2.6*pow(max(0.,dot(N,h)),22.)+AMB*1.1*pow(max(0.,dot(N,k)),14.)+HOT*uFire*(w1+w2+w3)*.3*pow(max(0.,dot(N,V)),6.))*ao;
gl_FragColor=vec4(film(o*uDim),m>.5?clamp((t.a-.45)*4.+.3,0.,1.):1.);}`;
