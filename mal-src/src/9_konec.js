// api: страница даёт холст, взгляд и юрты, здесь — стада и всё, что с ними происходит
const api=C=>{const pa=Paint(C);let H=[],list=[],tick=0,mounts=[];
  const hoofs={horse:['Hoof_L','Hoof_R','Hoof_back_L','Hoof_back_R'],camel:['Hoof_L','Hoof_R','Hoof_back_L','Hoof_back_R']};for(const k in BREED)hoofs[k]=['FrontToe_L','FrontToe_R','BackToe_L','BackToe_R'];
  const A={KIND,COATS,WOOL,along,trek,whither,kosh,trail,get way(){return WAY},frame:frame_,pa,mix:mix_,clear:clear_,unit:unit_,bend,bones,joint,herd,settle,room,yards,steed,saddle,arena,track,get mounts(){return mounts},set mounts(v){mounts=v},gait(h,dt,e){h.t+=dt;motion(h,h.B[0],dt,e,1e6,1e6,1e6)},pose:pose_,live,scare,get herds(){return H},set herds(v){H=v},
    // мир: f и n — юрты аула (x, z, радиус …), ell — сколько единиц в метре, blocks — что ещё обходить, grow — насколько подросли жеребята
    reset(){pa.reset()},
    world(W){H=settle(W);list=[];kennel(W,H);return H},get pets(){return IT},get homes(){return HOMES},kennel,itStep,itPose,pup,BREED,
    // один шаг жизни: dt — секунды, e — {eye, flies, fast, cold, calm, puff, grow, sees(x,z,r) → пикселей в метре или 0}
    step(dt,e){waft(dt);if(WAY)WAY.cool-=dt;if(dt>0)plough();for(const h of H){const p=e.sees(h.x,h.z,(h.R+3)*h.s);h.px=p*h.s;h.seen=h.px>1.1;if(!h.seen){if(h.B[1]&&e.grow!==undefined)for(const b of h.B)if(b.mom&&Math.abs(b.big-e.grow)>.04)grown(b,e.grow);h.far=(h.far||0)+dt;if(dt>0)kosh(h,dt,e,0);continue}if(h.far>1.3&&h.R0)scatter(h);h.far=0;
        // подрастают на глазах медленно, а новой весной — только пока не видно
        if(e.grow!==undefined)for(const b of h.B)if(b.mom&&e.grow>b.big+.03)grown(b,Math.min(e.grow,b.big+.05));if(dt>0)live(h,dt,e);else if(!h.set){h.set=1;live(h,.016,{...e,flies:0})}}itStep(dt,e)},
    // кого рисуем: ближние подробно, дальние просто; поза дальних считается через кадр
    pick(e){tick++;list=[];const M=C.M,E=C.eye,sees=(b,x,z,s,k)=>{const R=1.7*s*k,w=M[3]*x+M[7]*s*k+M[11]*z+M[15];if(w<-R)return;const X=M[0]*x+M[4]*s*k+M[8]*z+M[12],Y=M[1]*x+M[5]*s*k+M[9]*z+M[13];if(Math.abs(X)>w+R*e.kx||Math.abs(Y)>w+R*e.ky)return;const px=e.px*s/Math.max(.02,Math.hypot(x-E[0],E[1]-s*k,z-E[2]));b.px=px;if(px*k<1.1)return;b.x=x;b.z=z;b.s=s;b.L=b.F.L*(e.cold?1.12:1);b.vv=b.w?b.w[1]*b.m+.3*b.w[0]*b.m:0;b.lod=px*Math.max(k,.36)>46*e.fine?0:1;return 1},
        feet=(b,z0)=>{const g=KIND[b.kind].rig;b.feet=hoofs[b.kind].map(n=>{const i=g.id[n]*12,v=g.pivot,k=g.id[n]*3,p=[v[k],.0,v[k+2]+z0];return[0,1,2].map(t=>b.M[i+t*4]*p[0]+b.M[i+t*4+1]*p[1]+b.M[i+t*4+2]*p[2]+b.M[i+t*4+3])})};
      for(const h of mounts.length?H.concat(mounts):H){if(!h.seen)continue;for(const b of h.B){if(!sees(b,h.x+b.X*h.s,h.z+b.Z*h.s,h.s*e.up,1))continue;const px=b.px;if(b.gone!==0||b.due<=tick){pose_(h,b,e);b.gone=0;b.due=tick+(px>38?1:px>12?2:4)}if(px>70*e.fine)feet(b,.05);else b.feet=null;list.push(b)}}
      for(const b of IT){const k=b.pet*1.25;if(!sees(b,b.wx,b.wz,b.s0*b.size*e.up*so(b.up),k))continue;const px=b.px*k;if(b.gone!==0||b.due<=tick){itPose(b,e);b.gone=0;b.due=tick+(px>16?1:px>7?2:4)}if(px>40*e.fine)feet(b,.012);else b.feet=null;list.push(b)}
      if(list.length>ROWS){list.sort((a,b)=>b.px*(b.pet||1)-a.px*(a.pet||1));list.length=ROWS}list.sort((a,b)=>(a.kind<b.kind?-1:a.kind>b.kind?1:0)||a.lod-b.lod||(a.tack?1:0)-(b.tack?1:0));return list},
    draw(e){return list.length?pa.draw(list,e):0},haze(e){if(SHANG.length)pa.dust(SHANG,e)},get dust(){return SHANG},shade(e,men){pa.shade(men?.length?list.concat(men):list,e)},get list(){return list},
    // на пути ли зверь: для полёта и для людей
    bump(x,y,z,m){for(const b of list){if(b.pet||y>(b.kind==='camel'?2.15:b.tack?2.55:1.6)*b.s*b.size+.04)continue;const S=Math.sin(b.a),c=Math.cos(b.a),k=b.s*b.size,X=x-b.x,Z=z-b.z,r=.52*k+m;if(X*X+Z*Z>(r+.8*k)*(r+.8*k))continue;const t=Math.max(-.7*k,Math.min(.8*k,X*S+Z*c)),u=X-S*t,v=Z-c*t,d=Math.hypot(u,v);if(d<r){const q=d>1e-4?r/d:0;return q?[b.x+S*t+u*q,b.z+c*t+v*q]:[b.x+S*t+c*r,b.z+c*t-S*r]}}return null}};
  return A};
api.v=4; // страница не возьмёт из памяти телефона копию старее
