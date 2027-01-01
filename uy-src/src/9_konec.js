// нарисовать юрту d: draw — всё плотное, до остального мира; glow — пламя, пар и дым, после него. o.dt — сколько прошло
function draw(d,t,o={}){
  if(gl!==C.gl||!gl||!P.thing)init();if(!d.vb)pour(d);d.W=world(d);const E=INV([d.x,d.z,d.a],d.s,C.eye),dt=o.dt||0;d.E=E;d.guest=d.inside?E:null;if(d.out){const q=Math.hypot(E[0],E[2]),near=q<6.5&&E[1]<3;if(near&&!d.met)d.came=t+.4;d.met=near||d.met&&q<9;d.guest=near?E:null}/* к костру подлетели — здороваются */d.now=t;d.open=o.shut?0:Math.min(1,(d.open||0)+(o.still?1:dt*1.25));
  for(const q of d.kisi)q.step(t,dt);OLIK.fill(0);let k=0;for(const q of d.kisi){if(q.small||q.only||!q.B)continue;if(k>NS*4-8)break;const h=q.B.Hd,c=q.out(P34(h,[0,(q.m.chin+q.m.top)/2,q.m.hc])),b=q.out(P34(q.B.Ch,[0,(q.m.hip[1]+q.m.sl[1])/2+.02,q.m.hip[2]]));q.me=k/4+.5;OLIK.set([b[0],b[1],b[2],.205*q.m.h/1.7,c[0],c[1],c[2],.125*(q.m.top-q.m.chin)/.24],k);k+=8}for(const b of d.balls||[]){if(k>NS*4-4)break;OLIK.set(b,k);k+=4}d.shade=OLIK;
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.disable(gl.BLEND);thingsOf(d,t,E);peopleOf(d,t,E);catsOf(d,t,dt,E)}
// свет юрты для чужих рисовальщиков (кошки — mal.js, люди — adam.js): те же числа, что в light()
const mul44=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
const glim=(d,t,E)=>{const w=d.out,l=d.lamp;return{M:mul44(C.M,d.W),E,L:[.035*Math.sin(t*7.3),(w?.50:.42)+.03*Math.sin(t*11),.035*Math.sin(t*6.1+1)],L2:l?[l[0]+.004*Math.sin(t*8),l[1],l[2]]:[0,-9,0],S:d.shade,out:[w?1:0,d.K||1,w?w[0]:0,w?w[1]:1],F:d.fire*(.93+.07*Math.sin(t*9.1)*Math.sin(t*5.3)+.055*Math.sin(t*21.7)),lamp:l?l[3]*(.96+.04*Math.sin(t*12.7)):0,day:d.sky??.16,dim:d.show??1}};
function catsOf(d,t,dt,E){const K=d.catAt&&C.mal?.cats;if(!K)return;d.fam??=K.make(d.key*13+(d.o.turn||0)*7+3,{...d.catAt,r0:.56,mine:d.o.cats===true});d.fam.kisi=d.kisi.filter(q=>!q.only).map(q=>[q.x,q.z]);K.draw(d.fam,glim(d,t,E),t,dt)}
const glow=(d,t)=>{if(gl&&d.vb&&d.W)flames(d,t,d.E)};
const api={draw:(d,t,o)=>{draw(d,t,o);if(!o?.part)glow(d,t)},solid:draw,glow,spill,build,ot,soot,SAKI,Mason,ZAT,shell,rug,get gl(){return gl},init,KISI,Kisi,BASTY,ON,SOL,TON,ROOF:ceil,reset(){gl=null;P={}}};
return api}
