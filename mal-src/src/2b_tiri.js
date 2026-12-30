// «живая» шкура: подробная лепка запечена в картинки (рельеф, затенение, пряди шерсти, маски масти), грива и хвост — прядями
const VT=`precision highp float;precision highp sampler2D;attribute vec3 aP,aD;attribute vec2 aU;attribute vec4 aN,aB,aW,aE,aI,aJ;uniform mat4 uM;uniform sampler2D uPose;uniform vec2 uPs;uniform float uT;uniform vec3 uNd;varying vec4 vP,vN,vF,vR,vU,c0,c1,c2,c3,c4,c5;
vec4 tx(float b,float k){return texture2D(uPose,vec2((b*3.+k+.5)*uPs.x,(aJ.x+.5)*uPs.y));}
vec4 cx(float k){return texture2D(uPose,vec2((120.+k+.5)*uPs.x,(aJ.x+.5)*uPs.y));}
// куда лежит шерсть
vec3 lay(vec3 p){float hd=smoothstep(1.02,1.12,p.z)*smoothstep(1.3,1.4,p.y),lg=clamp((.86-p.y)/.22,0.,1.),nk=clamp((p.z-.62)/.25,0.,1.)*(1.-hd)*(1.-lg);vec3 f=mix(vec3(0.,-.28,-1.),vec3(0.,-.75,-.75),nk);return mix(mix(f,vec3(0.,-1.,-.10),lg),-uNd,hd);}
void main(){vec4 b=floor(aB*255.+.5);vec4 A=tx(b.x,0.)*aW.x+tx(b.y,0.)*aW.y,B=tx(b.x,1.)*aW.x+tx(b.y,1.)*aW.y,C=tx(b.x,2.)*aW.x+tx(b.y,2.)*aW.y;if(aW.z>0.){A+=tx(b.z,0.)*aW.z+tx(b.w,0.)*aW.w;B+=tx(b.z,1.)*aW.z+tx(b.w,1.)*aW.w;C+=tx(b.z,2.)*aW.z+tx(b.w,2.)*aW.w;}
vec4 q=vec4(aP,1.);vec3 n=aN.xyz*2.-1.,p=vec3(dot(A,q),dot(B,q),dot(C,q)),f=lay(aP);float m=floor(aE.z*255.+.5),fx=aE.y;n=vec3(dot(A.xyz,n),dot(B.xyz,n),dot(C.xyz,n));f=vec3(dot(A.xyz,f),dot(B.xyz,f),dot(C.xyz,f));
if(m>.5&&m<1.5){float rg=aE.w;vec3 d=aD*mix(1.,mix(aJ.y,max(aJ.y,.75),rg),smoothstep(0.,.3,fx)),r=vec3(dot(A.xyz,d),dot(B.xyz,d),dot(C.xyz,d));vec3 g=vec3(A.x,B.x,C.x)*d.x+vec3(0.,d.y,d.z);p+=mix(g,r,rg);}
if(fx>0.){float s=fx*fx*aJ.y;p+=vec3(sin(uT*1.7+aJ.w*40.+aP.z*6.)*.030*s,.05*aJ.z*s,-.16*aJ.z*s+sin(uT*2.3+aJ.w*70.+aP.z*4.)*.014*s);}
float c=cos(aI.w),s=sin(aI.w);vec3 W=vec3(aI.x,0.,aI.y)+aI.z*vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);gl_Position=uM*vec4(W,1.);vP=vec4(W,aE.x);vN=vec4(normalize(vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s)),fx);vF=vec4(normalize(vec3(f.x*c+f.z*s,f.y,f.z*c-f.x*s)),m);vR=vec4(aP+aD,aJ.w);vU=vec4(aU,aI.z,0.);
c0=cx(0.);c1=cx(1.);c2=cx(2.);c3=cx(3.);c4=cx(4.);c5=cx(5.);}`;
const FT=`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec4 vP,vN,vF,vR,vU,c0,c1,c2,c3,c4,c5;uniform vec3 uE,uNd,uEy;uniform vec2 uSun;uniform vec4 uTx;uniform float uFire,uDim,uSnow;uniform sampler2D uA,uK,uH,uRug;${LIGHT}
float nz(vec2 p){return texture2D(uRug,p).r-.5;}
float ala(vec3 p){return texture2D(uRug,vec2(p.z*.10+p.x*.10+vR.w*4.1,p.y*.11-p.x*.09+vR.w*6.7)).r*.66+texture2D(uRug,vec2(p.z*.29-p.y*.2+vR.w*1.7,p.y*.26+p.x*.24+vR.w*2.9)).r*.34;}
// яблоки серой масти: светлые пятна с тёмными перемычками
float dap(vec2 p){vec2 i=floor(p),f=p-i;float a=9.,b=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(float(x),float(y)),h=fract(sin(dot(i+g,vec2(127.1,311.7))+vec2(0.,1.7))*43758.5),d=g+.5+(h-.5)*.7-f;float r=dot(d,d);if(r<a){b=a;a=r;}else if(r<b)b=r;}return smoothstep(.46,.16,sqrt(a));}
vec3 heaven(vec3 r,vec3 S){float u=clamp(r.y,-.3,1.);vec3 c=mix(AMB*2.6+DSK*.55,AMB*1.5,smoothstep(0.,.55,u));c+=DSK*2.4*pow(max(0.,dot(r,S)*.5+.5),5.)*(1.-smoothstep(.25,.8,u));return mix(vec3(.030,.034,.018),c,smoothstep(-.06,.06,r.y));}
void main(){float m=floor(vF.w+.5),D=length(uE-vP.xyz)/vU.z,nr=1.-smoothstep(3.,11.,D);vec3 V=normalize(uE-vP.xyz),N=normalize(vN.xyz),S=normalize(vec3(uSun.x,.16,uSun.y)),p=vR.xyz,F=normalize(vF.xyz),c;float ao=1.,sh=.10,al=1.,fz=1.,gl=0.,h_=0.;
// рамка развёртки прямо из картинки на экране
vec3 q1=dFdx(vP.xyz),q2=dFdy(vP.xyz);vec2 s1=dFdx(vU.xy),s2=dFdy(vU.xy);
if(m<.5){if(dot(N,V)<-.2)discard;vec4 t=texture2D(uA,vU.xy),k=texture2D(uK,vU.xy);vec3 a=cross(q2,N),b=cross(N,q1),T=a*s1.x+b*s2.x,B=a*s1.y+b*s2.y;float g=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));vec2 e=(t.xy*255./127.5-1.)*1.;N=normalize(T*g*e.x+B*g*e.y+N*sqrt(max(0.,1.-dot(e,e))));ao=t.z;
float hd=smoothstep(1.02,1.12,p.z)*smoothstep(1.25,1.36,p.y),lg=clamp((.86-p.y)/.22,0.,1.)*(1.-hd),nk=clamp((p.z-.60)/.16,0.,1.)*(1.-hd-lg),bd=1.-hd-lg-nk;vec3 ho=p-vec3(0.,uEy.y,uEy.z);float hs=dot(ho,uNd),hh=ho.y*uNd.z-ho.z*uNd.y;
float h=h_=t.w-.5,h2=(nz(vec2(p.z*2.2+p.y*.6,p.y*21.+p.z*5.+p.x*17.))*bd+nz(vec2((p.y-p.z)*15.+p.x*9.,(p.y+p.z)*1.6))*nk+nz(vec2(p.x*24.+p.z*23.,p.y*2.3))*lg+nz(vec2(hh*27.+p.x*16.,hs*3.1))*hd)*nr;float z=nz(vec2(p.z*.9+p.y*.4,p.y*1.3+p.x));
// масть: корпус, светлый низ, ремень по спине, тёмные ноги и храп
c=mix(c0.rgb,c2.rgb,k.z*c2.a);c*=1.+z*.34;c=mix(c,c1.rgb,k.y*c3.a);if(c4.x>.01){float d=dap(vec2(p.z*14.+z*.5,p.y*14.+p.x*6.+z*.5)),w=c4.x*smoothstep(.66,.98,p.y)*(1.-hd)*(1.-smoothstep(.45,.95,p.z)*.75);c*=mix(1.,.80+.34*d,w);}
float pt=k.x*c1.a;c=mix(c,c1.rgb*(1.+z*.5),pt);
if(c4.y>.01)c=mix(c,vec3(.36,.345,.33),c4.y*(1.-pt)*(1.-hd*.75)*(.52+z*.42+h2*.55+h*.28));
// белые отметины: пятна алы, лысина, чулки
float wh=0.;if(c0.a>.01)wh=smoothstep(.0,.03,ala(p)-(.72-.34*c0.a)+h*.05);if(c4.z>.01){float w=c4.z*(.020+.012*smoothstep(.10,-.05,hs)+.010*smoothstep(.2,.3,hs))+z*.012;wh=max(wh,hd*(1.-smoothstep(w,w+.006,abs(p.x)))*smoothstep(-.02,.03,hh+.02)*smoothstep(-.09,-.05,hs)*(1.-smoothstep(.12+.22*c4.z,.20+.22*c4.z,hs)));}
if(c4.w>.01){float i=p.z>0.?(p.x>0.?1.:2.):(p.x>0.?4.:8.),on=step(.5,mod(floor(c4.w/i+.01),2.));wh=max(wh,on*(1.-smoothstep(.27,.295,p.y+h*.012+z*.10+.10*fract(vR.w*i*3.7))));}c=mix(c,vec3(.60,.57,.52),wh);
if(p.z>.44)c=mix(c,c3.rgb*.8,(1.-smoothstep(.016,.034,abs(p.x)))*smoothstep(1.40,1.44,p.y-(p.z-.47)*.60)*(1.-smoothstep(1.10,1.16,p.z)));c*=1.+h*.30+h2*.24;c*=mix(.62,1.,smoothstep(.15,.75,ao));sh=.085*(1.+h*2.2+h2*1.6)*c5.z;N=normalize(N+cross(N,F)*(h2*.26+h*.05));
// голая кожа, копыто
float sk=k.w;if(p.y<.12&&p.y<.095+.02*sin(p.x*60.)){c=mix(c,mix(vec3(.040,.034,.028),vec3(.16,.12,.085),wh)*(1.+nz(vec2(p.y*9.,p.x*2.))*.7),smoothstep(.3,.5,sk));sh=mix(sh,.12,sk);fz=mix(fz,.3,sk);}else{c=mix(c,mix(vec3(.017,.013,.012),vec3(.26,.15,.13),wh*.8)*(1.+h*.4),sk*.96);sh=mix(sh,.16,sk);fz=mix(fz,.35,sk);}
// глаз
if(hd>.5){vec3 d=vec3(abs(p.x),p.yz)-uEy;float x=dot(d,uNd),y=d.y*uNd.z-d.z*uNd.y,u=x/.0235,r=1.-u*u;if(r>0.&&abs(y)<.024){y+=.24*x;float up=.0140*pow(r,.72)*(1.-c5.y),lo=-.0106*pow(r,.85)*(1.-c5.y),in_=smoothstep(-.0010,.0008,min(up-y,y-lo));if(in_>0.){float q=length(vec2(x*.96,y+.0005)),pu=smoothstep(1.12,.86,length(vec2(x/.0092,(y+.0004)/.0050)));vec3 i=mix(vec3(.050,.024,.011),vec3(.016,.008,.005),smoothstep(.006,.0135,q))*(1.+.5*nz(vec2(atan(y,x)*1.3,q*9.)));i=mix(i,vec3(.05,.034,.028),smoothstep(.0145,.0165,q));i=mix(i,vec3(.0025,.003,.0045),pu);i*=.45+.55*smoothstep(.0,.006,up-y);
c=mix(c,i,in_);gl=in_;sh=mix(sh,0.,in_);fz=mix(fz,0.,in_);ao=mix(ao,1.,in_);}}}
}else{float mp=log2(max(max(length(s1),length(s2))*uTx.x,1.));vec4 t=texture2D(uH,vU.xy);al=t.a*(1.+mp*.22);float ed=smoothstep(0.,.05,vN.w);if(al<.38)discard;if(dot(N,V)<0.&&m<1.5)N=reflect(N,V);vec3 a=cross(q2,N),b=cross(N,q1);F=normalize(a*s1.y+b*s2.y);ao=vP.w;float l=t.r;c=c3.rgb*(.42+1.15*l)*(1.+.5*nz(vec2(vU.x*9.,vR.w)));c=mix(c,c*1.35+.01,smoothstep(.55,1.,vN.w)*.5);sh=.055*(.2+1.8*l*l);N=normalize(N+cross(N,F)*(l-.5)*.9);fz=.30;}
float w=uSnow*smoothstep(.35,1.,N.y+.6*nz(p.zy*1.3)+.35*nz(p.zx*9.))*(m>.5?.35:.55)*(1.-gl);c=mix(c,vec3(.50,.55,.66),w);sh*=1.-w;
// свет: небо, заря, земля, очаги
float up=N.y*.5+.5,sd=dot(N,S),sa=mix(.25,1.,ao);vec3 l=AMB*1.06*mix(.24,1.,up)*ao+DSK*1.05*pow(max(0.,dot(N,normalize(S+vec3(0.,.35,0.)))*.5+.5),2.4)*ao+DSK*2.15*max(0.,sd*.90+.10)*sa+vec3(.030,.032,.016)*(1.-up)*.75*ao+vec3(.95,.84,.68)*.016*ao;
vec3 f1=vec3(1.45,.25,3.55)-vP.xyz,f2=vec3(-3.2,.25,-2.45)-vP.xyz,f3=vec3(3.0,.25,-2.55)-vP.xyz;float w1=max(0.,dot(N,f1)/length(f1)+.22)/(1.+1.3*dot(f1,f1)),w2=max(0.,dot(N,f2)/length(f2)+.22)/(1.+1.3*dot(f2,f2)),w3=max(0.,dot(N,f3)/length(f3)+.22)/(1.+1.3*dot(f3,f3));vec3 fi=HOT*uFire*(w1+w2+w3);l+=fi*1.7*sa;
float nv=max(0.,dot(N,V)),fr=pow(1.-nv,3.2);vec3 o=c*l*2.3;
// блеск шерсти вдоль волоса и мягкий светлый край
vec3 H1=normalize(V+S),H2=normalize(V+vec3(.18,1.,.12));float a1=dot(F,H1),a2=dot(F,H2),g1=sqrt(max(0.,1.-a1*a1)),g2=sqrt(max(0.,1.-a2*a2)),pw=m>.5?46.:26.;vec3 sc=mix(vec3(1.),c*3.2+.12,.55);
o+=sh*sc*(DSK*4.6*pow(g1,pw)*max(0.,sd*.7+.3)+AMB*2.9*pow(g2,pw*.7)*max(0.,N.y*.6+.4)+fi*.9*pow(g1,8.))*sa*2.;
o+=(AMB*.75*up+DSK*.85*max(0.,dot(N,S)*.5+.5))*fr*fz*ao*(.30+c*1.9)*(1.+.6*uSnow);
if(m<.5){vec3 rr=reflect(-V,N),h1=normalize(V+S),h3=normalize(V+vec3(.10,1.,.05));float gs=c5.z*(1.-gl)*(1.-w)*(1.+h_*1.6);vec3 hv=mix(vec3(.020,.022,.014),AMB*2.0+DSK*1.6*pow(max(0.,dot(rr,S)*.5+.5),4.),smoothstep(-.75,.75,rr.y));o+=hv*(.022+.16*pow(1.-nv,4.))*ao*gs+(DSK*.85*pow(max(0.,dot(N,h1)),8.)+AMB*.80*pow(max(0.,dot(N,h3)),9.))*sa*gs*(.20+c*2.4);}
// заря просвечивает кончики волос
if(m>.5)o+=c*DSK*3.4*pow(max(0.,-dot(V,S)),4.)*vN.w*ao;
if(gl>0.){vec3 R=reflect(-V,N);float f0=.028+.26*pow(1.-nv,5.);vec3 e=heaven(R,S)*f0+DSK*9.*pow(max(0.,dot(R,normalize(S+vec3(0.,.22,0.)))),220.)+AMB*5.*pow(max(0.,dot(R,normalize(vec3(.3,1.,.35)))),120.)+fi*5.*pow(max(0.,dot(R,normalize(f1))),40.);o=mix(o,o+e*2.3,gl);}
gl_FragColor=vec4(film(o*uDim),m>.5?clamp((al-.38)*2.6+.25,0.,1.):1.);}`;
