// страница даёт людей аула (место, куда идут, с какой скоростью) — здесь они становятся живыми
const api=C=>{const pa=Paint(C),S=new WeakMap;let list=[];
  const born=p=>{const look=dress_(p),b=D.body[look.body];return{look,sk:b.sk,P:Pose(),M:new Float32Array(COLS*4),ph:look.q,go:0,rn:0,talk:0,nod:0,yaw:0,lid:0,smile:.25,mouth:0,gx:0,gy:0,wink:1+look.q*4,mv:[0,0,0],ox:p.x,oz:p.z,oa:p.a,gt:0,tx:0,ty:0}};
  // моргание и взгляд: глаза бегут первыми, голова догоняет
  function face(s,p,e,dt){s.wink-=dt;if(s.wink<-.16){s.wink=1.6+5*Math.random();if(Math.random()<.15)s.wink=.12}s.lid=s.wink<0?Math.sin(Math.min(1,-s.wink/.16)*3.1416):0;s.lid=Math.max(s.lid,s.look.squint||0);
    if((s.gt-=dt)<0){s.gt=.5+2.6*Math.random();s.tx=(Math.random()-.5)*.34;s.ty=(Math.random()-.6)*.16}const w=Math.max(-.34,Math.min(.34,((p.look2??p.yaw??0)-s.yaw*.9)*.5));s.gx+=(Math.max(-.40,Math.min(.40,s.tx+w))-s.gx)*(1-Math.exp(-dt*18));s.gy+=(s.ty-s.gy)*(1-Math.exp(-dt*18));
    const say=s.talk>.4&&p.says;s.mouth+=((say?Math.max(0,Math.sin(e.t*9+s.look.q*9)*.5+Math.sin(e.t*15.7)*.35+.15):0)-s.mouth)*(1-Math.exp(-dt*14));s.smile+=((p.smile??(p.pal?.45:.22))-s.smile)*(1-Math.exp(-dt*2))}
  return{D,CL,RIG,v:1,
    // L: [{p, lod}] — ближние люди; e: {t,sun,fire,dim,snow}; dt — секунды
    pick(L,e,dt){list=[];for(const{p,lod,s:scale}of L.slice(0,ROWS)){let s=S.get(p);if(!s){s=born(p);S.set(p,s)}const k=scale??p.s,rk=k*(s.look.size||1);s.s=rk;const dx=(p.x-s.ox)/rk,dz=(p.z-s.oz)/rk,da=p.a-s.oa;if(Math.hypot(dx,dz)>1.5||dt<=0){s.mv[0]=s.mv[1]=s.mv[2]=0;if(s.c&&Math.hypot(dx,dz)>1.5)s.c.on=0}else{const c=Math.cos(s.oa),q=Math.sin(s.oa);s.mv[0]=dx*c-dz*q;s.mv[1]=dx*q+dz*c;s.mv[2]=Math.atan2(Math.sin(da),Math.cos(da))}
        s.ox=s.x=p.x;s.oz=s.z=p.z;s.oa=s.a=p.a;s.lod=lod;const tk=p.pal&&(p.v||0)<.1?1:0;s.talk+=((tk?(p.says?1:.0):0)-s.talk)*(1-Math.exp(-dt*3));face(s,p,e,Math.min(.1,dt));pose_(s,p,e,Math.min(.1,dt));paint_(s,p,e);s.ok=0;s.who=p;list.push(s)}return list},
    draw(e){return pa.draw(list,e)},done(){return list.filter(s=>s.ok).map(s=>s.who)},can(k){return !!WHO_[k]},reset(){pa.reset()},ready:()=>pa.ready(),get list(){return list}}};
