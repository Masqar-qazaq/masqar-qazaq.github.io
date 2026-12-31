// игрок: кости лежат в картинке uPose, строка — человек, по три точки на кость; краски, узоры и лицо рисует шейдер людей аула
const AVS=`precision highp float;precision highp sampler2D;attribute vec3 aP;attribute vec4 aN,aK,aB,aW,aI,aJ,aC,aD;uniform mat4 uM;uniform sampler2D uPose;uniform vec2 uPs;uniform vec3 uNk,uE;varying vec3 vP,vN,vR,vD;varying vec4 vC,vK;
vec4 tx(float b,float k){return texture2D(uPose,vec2((b*3.+k+.5)*uPs.x,(aJ.x+.5)*uPs.y));}
void main(){float b=floor(aK.x*255.+.5),part=floor(b/16.),mat=b-part*16.;float hat=mod(aJ.y,2.);vec3 q=aP;if(mat>11.5){mat=mat<12.5?3.:1.;if(hat<.5)q=uNk;}else if(hat>.5&&mat>.5&&mat<1.5&&part>.5&&part<1.5)q=uNk;
vec4 i=floor(aB*255.+.5),A=tx(i.x,0.)*aW.x+tx(i.y,0.)*aW.y,B=tx(i.x,1.)*aW.x+tx(i.y,1.)*aW.y,C=tx(i.x,2.)*aW.x+tx(i.y,2.)*aW.y;if(aW.z>0.){A+=tx(i.z,0.)*aW.z+tx(i.w,0.)*aW.w;B+=tx(i.z,1.)*aW.z+tx(i.w,1.)*aW.w;C+=tx(i.z,2.)*aW.z+tx(i.w,2.)*aW.w;}
vec4 h=vec4(q,1.);vec3 n=aN.xyz*2.-1.,p=vec3(dot(A,h),dot(B,h),dot(C,h));n=normalize(vec3(dot(A.xyz,n),dot(B.xyz,n),dot(C.xyz,n)));
float c=cos(aI.w),s=sin(aI.w);vec3 W=vec3(aI.x,0.,aI.y)+aI.z*vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);gl_Position=uM*vec4(W,1.);if(part>3.5&&part<5.5&&aJ.y<1.5){vec4 k=uM*vec4(W+normalize(W-uE)*.11*aI.z,1.);gl_Position.z=k.z/k.w*gl_Position.w;}vP=W;vN=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vR=aP;vC=vec4(aC.rgb,0.);vD=aD.rgb;vK=vec4(mat,part,aK.z,aI.z);}`;
// мелкие вещи: асық, ләңгі, цветы — точки с объёмом; aI — место и размер, aC — цвет и вид
const SVS=`attribute vec2 aQ;attribute vec4 aI,aC,aJ;uniform mat4 uM;uniform vec3 uR,uU;varying vec2 vQ;varying vec4 vC;void main(){float c=cos(aJ.x),s=sin(aJ.x);vec2 q=vec2(aQ.x*c-aQ.y*s,aQ.x*s+aQ.y*c)*vec2(1.,aJ.y);vQ=aQ;vC=aC;gl_Position=uM*vec4(aI.xyz+(uR*q.x+uU*q.y)*aI.w,1.);}`;
const SFS=`precision mediump float;varying vec2 vQ;varying vec4 vC;uniform float uDim;void main(){float k=floor(vC.a*255.+.5),r=length(vQ),a=1.;vec3 c=vC.rgb*vC.rgb;
if(k<.5){if(r>1.)discard;c*=.55+.75*(vQ.y*.5+.5);}
else if(k<1.5){vec2 q=vQ;float w=.62+.30*sin((q.y+1.)*1.25);if(abs(q.x)>w||q.y<-.95||q.y>.55+.35*abs(sin(q.x*5.2)))discard;c*=.60+.55*(q.y*.5+.5)-.25*smoothstep(.0,.10,.05-abs(fract(q.x*1.5+.5)-.5)*.1);}
else if(k<2.5){float t=atan(vQ.x,vQ.y);if(r>.62+.38*abs(sin(t*4.5+r*3.)))discard;c*=.5+.8*(1.-r);}
else if(k<3.5){if(abs(vQ.x)>1.||abs(vQ.y)>1.)discard;c*=.7+.4*(vQ.x*.5+.5);}
else{vec2 q=vQ;float w=.80-.34*exp(-q.x*q.x*9.)+.10*q.x;if(abs(q.x)>.98||abs(q.y)>w||length(max(abs(q)-vec2(.70,.45),0.))>.34)discard;c*=.55+.62*smoothstep(-.9,.9,q.y)-.30*exp(-q.x*q.x*14.)*(.5-.5*q.y);}
vec3 l=c*vec3(.30,.30,.36);gl_FragColor=vec4(pow(1.-exp(-l*uDim*3.2),vec3(.4545)),a);}`;
