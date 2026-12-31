/* площадки: где какая игра и когда; люди приходят от ближних дверей и расходятся к ним же */
const GAMES={kures:[kures,kuresStep,5.4],asyq:[asyq,asyqStep,4.4],langi:[langi,langiStep,2.7],gul:[gul,gulStep,6.2]};
// чему быть на площадке в этот день: R — её размер. Пока цветут тюльпаны — собирают цветы, летом күрес и ләңгі, весной и осенью асық
const PLAN=(G,e)=>{const d=e.day,R=G.R;if(R>=5&&R<5.6)return'kures';if(e.snow>.22||d<92||d>=318)return null;if(R<4)return d>=100&&d<305?'langi':null;if(R<5)return d<158||d>=242?'asyq':'langi';if(e.tulip>.06)return'gul';if(d<146)return null;if(R<5.6)return d<305?'kures':null;return d>=242?'asyq':'langi'};
function field(W){return W.map((s,k)=>({...s,k,g:null,px:0,seen:0,r:rnd_(k*977+((s.x*100)|0)*31+((s.z*100)|0)),out:0}))}
const say_=(G,n)=>{const g=GAMES[n][0](G.r);g.roll=1;return g};
// выйти из дверей: двери — точки площадки, откуда видно середину
function arrive(G,g){const D=G.doors||[];if(!D.length)return;g.P.forEach((p,i)=>{const d=D[i%D.length];p.X=d[0]+(G.r()-.5)*.3;p.Z=d[1]+(G.r()-.5)*.3;p.a=Math.atan2(-p.X,-p.Z);p.hold=.15+Math.floor(i/D.length)*.85+G.r()*.5;p.show=0;p.foot=[null,null]});if(g.name==='gul')for(const p of g.P){p.mode='go';p.fast=1}if(g.name==='kures'||g.name==='langi')g.t=0;g.roll=0}
function tend(G,dt,e){const want=PLAN(G,e);let g=G.g;
  if(!G.seen){if(g?.name!==want||G.out){G.g=want?say_(G,want):null;G.out=0}return}
  if(!g){if(want){G.g=g=say_(G,want);arrive(G,g);G.fresh=25}else return}
  const calm_=!(g.name==='kures'&&/throw|pin|rise/.test(g.mode));if(g.name!==want&&calm_)G.out=1;
  if(G.out){let n=0;const D=G.doors||[];g.P.forEach((p,i)=>{if(p.gone_)return;n++;p.door??=D.length?D.reduce((a,b)=>Math.hypot(a[0]-p.X,a[1]-p.Z)<=Math.hypot(b[0]-p.X,b[1]-p.Z)?a:b):[p.X*3,p.Z*3];if(goTo(p,dt,p.door[0],p.door[1],p.k==='bala'?2.5:1.45,.35))p.gone_=1;p.show=Math.max(0,Math.min(1,(Math.hypot(p.door[0]-p.X,p.door[1]-p.Z)-.25)/.5));live(p,dt,{});});g.bits&&(g.bits.length=0);g.roll=Math.max(0,(g.roll??1)-dt/2.2);if(!n&&g.roll<=0){G.g=null;G.out=0}return}
  if(g.name==='kures')g.roll=Math.min(1,g.roll+dt/2.4);
  for(const p of g.P){if(p.hold>0)p.hold-=dt;else if(p.show<1)p.show=Math.min(1,p.show+dt*2.2)}
  GAMES[g.name][1](g,dt,e)}
