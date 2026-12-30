// лица вблизи: брови не «домиком», рот там, где он у этой головы
const calmFace=f=>{const a="el(e-vec2(.002,.0205*q+e.x*-.14),vec2(.0180,.0036)*q)";return(f.includes(a)?f.replace(a,"el(e-vec2(.001,.0196*q+e.x*.16-e.x*e.x*9.),vec2(.0185,.0036)*q)"):f).replace("pt<1.5&&uFc.w<.5","pt<1.5")};
const api=C=>{const pa=Paint(C);let F=[],list=[],bits_=[],up=1;
  const A={MAN,Body,posture,reach,pa,spotOf,euler,RX,RY,RZ,mul3,app,slerp3,rnd:rnd_,person,live,kures,kuresStep,asyq,asyqStep,langi,langiStep,gul,gulStep,PLAN,get fields(){return F},set fields(v){F=v},get list(){return list},
    // площадки: [{x, z, s, a, R, big, doors}] — двери в метрах площадки
    world(L){F=field(L)},reset(){pa.reset()},
    step(dt,e){for(const G of F){const p=e.sees(G.x,G.z,(G.R+2)*G.s);G.px=p*G.s;G.seen=G.px>1.4;const near=G.seen;
      // первый раз и пока смотрят издалека — игра уже идёт; движение выключено — тоже сразу на местах
      if(e.calm){const w=PLAN(G,e);if(G.fresh||G.out||(G.g?.name??null)!==w){G.out=G.fresh=0;G.g=w?say_(G,w):null;if(G.g)for(let i=0;i<70+G.k*25;i++)GAMES[w][1](G.g,1/30,e)}continue}
      if(!G.met){G.met=1;if(G.px<60)G.seen=false}if(G.fresh>0)G.fresh-=dt;tend(G,Math.min(dt,.05),e);G.seen=near}},
    pick(e){list=[];bits_=[];up=e.up;const M=C.M,E=C.eye;for(const G of F){const g=G.g;if(!G.seen||!g)continue;const s=G.s*e.up,S=Math.sin(G.a),c=Math.cos(G.a);for(const p of g.P){if(!(p.show>0)||p.hold>0||!p.b.G[0])continue;const x=G.x+s*(p.X*c+p.Z*S),z=G.z+s*(p.Z*c-p.X*S),R=1.3*s,w=M[3]*x+M[7]*s+M[11]*z+M[15];if(w<-R)continue;const X=M[0]*x+M[4]*s+M[8]*z+M[12],Y=M[1]*x+M[5]*s+M[9]*z+M[13];if(Math.abs(X)>w+R*e.kx||Math.abs(Y)>w+R*e.ky)continue;const px=e.px*s/Math.max(.02,Math.hypot(x-E[0],E[1]-s,z-E[2]));if(px<1.2)continue;list.push({k:p.k,lod:px>36*e.fine?0:1,x:G.x,z:G.z,s,a:G.a,M:p.show<1||p.big!==1?scaled(p):p.b.M,hat:p.hat||e.cold,C:p.C,D:p.D,px,wx:x,wz:z,h:p.h*p.big,man:1,lift:g.name==='kures'&&Math.max(Math.abs(p.X),Math.abs(p.Z))<2.7?.034:.012,p})}
        if(g.bits&&G.px>14)for(const b of g.bits){const[X,Y,Z]=b.p;bits_.push({x:G.x+s*(X*c+Z*S),y:Y*s,z:G.z+s*(Z*c-X*S),r:b.r*s,h:b.h,k:b.k,c:b.c,t:b.t||0})}}
      if(list.length>ROWS_){list.sort((a,b)=>b.px-a.px);list.length=ROWS_}list.sort((a,b)=>(a.k<b.k?-1:a.k>b.k?1:0)||a.lod-b.lod);return list},
    draw(e){for(const G of F)if(G.seen&&G.g?.name==='kures')pa.carpet(G.x,G.z,G.s*up,G.a,2.75,G.g.roll,e);const n=list.length?pa.draw(list,e):0;if(bits_.length)pa.bits(bits_,e);return n},
    // куда идти смотреть: место за зрителями
    show(){return F.find(G=>G.seen&&G.g?.name==='kures'&&!G.out)},busy(G){return!!G.g},
    bump(x,y,z,m){for(const b of list){if(y>1.95*b.s*b.h+.04)continue;const r=.36*b.s+m,X=x-b.wx,Z=z-b.wz,d=X*X+Z*Z;if(d<r*r){const l=Math.sqrt(d)||.001;return[b.wx+X/l*r,b.wz+Z/l*r]}}return null}};return A};
// рост и появление: сжать вокруг места, где человек стоит
const TMP=new Map;function scaled(p){let o=TMP.get(p);if(!o){if(TMP.size>400)TMP.clear();TMP.set(p,o=new Float32Array(NB*12))}const M=p.b.M,k=p.big*p.show,T=[p.X,0,p.Z];for(let i=0;i<NB;i++)for(let r=0;r<3;r++){const q=i*12+r*4;o[q]=M[q]*k;o[q+1]=M[q+1]*k;o[q+2]=M[q+2]*k;o[q+3]=M[q+3]*k+T[r]*(1-k)}return o}
