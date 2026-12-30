// нарисовать юрту d: draw — всё плотное, до остального мира; glow — пламя, пар и дым, после него. o.dt — сколько прошло
function draw(d,t,o={}){
  if(gl!==C.gl||!gl||!P.thing)init();if(!d.vb)pour(d);d.W=world(d);const E=INV([d.x,d.z,d.a],d.s,C.eye),dt=o.dt||0;d.E=E;d.guest=d.inside?E:null;if(d.out){const q=Math.hypot(E[0],E[2]),near=q<6.5&&E[1]<3;if(near&&!d.met)d.came=t+.4;d.met=near||d.met&&q<9;d.guest=near?E:null}/* к костру подлетели — здороваются */d.now=t;d.open=o.shut?0:Math.min(1,(d.open||0)+(o.still?1:dt*1.25));
  for(const q of d.kisi)q.step(t,dt);OLIK.fill(0);let k=0;for(const q of d.kisi){if(q.small||q.only)continue;if(k>NS*4-8)break;const h=q.B.Hd,c=q.out(P34(h,[0,(q.m.chin+q.m.top)/2,q.m.hc])),b=q.out(P34(q.B.Ch,[0,(q.m.hip[1]+q.m.sl[1])/2+.02,q.m.hip[2]]));q.me=k/4+.5;OLIK.set([b[0],b[1],b[2],.205*q.m.h/1.7,c[0],c[1],c[2],.125*(q.m.top-q.m.chin)/.24],k);k+=8}for(const b of d.balls||[]){if(k>NS*4-4)break;OLIK.set(b,k);k+=4}d.shade=OLIK;
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.disable(gl.BLEND);thingsOf(d,t,E);peopleOf(d,t,E)}
const glow=(d,t)=>{if(gl&&d.vb&&d.W)flames(d,t,d.E)};
const api={draw:(d,t,o)=>{draw(d,t,o);if(!o?.part)glow(d,t)},solid:draw,glow,spill,build,ot,soot,SAKI,Mason,ZAT,shell,rug,get gl(){return gl},init,KISI,Kisi,BASTY,ON,SOL,TON,ROOF:ceil,reset(){gl=null;P={}}};
return api}
