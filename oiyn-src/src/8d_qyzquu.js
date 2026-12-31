/* қыз қуу: девушка скачет вперёд, жигит догоняет. Догнал до поворота — его взяла; не догнал — на обратном пути она гонит его камчой. Пары выезжают по очереди */
const QYZC=[[150,40,46],[38,84,120],[120,60,130],[30,104,84],[168,112,40]];
// зрители у поля: трое верхом и десять пеших, со стороны аула
function crowd(mal,g,r){for(let i=0;i<3;i++){const q=horseman(mal,'paluan',r,{hat:1});q.team=-2;q.home=[(i-1)*7+(i?9:-14),-(g.LZ+8)-r()*2];[q.X,q.Z]=q.home;q.a=(r()-.5)*.4;q.seed=r()*9;g.L.push(q)}
  ['tore','bala','qyz','tore','bala','tore','qyz','bala','tore','bala'].forEach((n,i)=>{const p=person(n,r,{seat:[-9+i*1.9+(r()-.5)*.8,-(g.LZ+5.5)-(i&1)*.9-r()*.6],mood:r()*9});[p.X,p.Z]=p.seat;p.a=0;g.P.push(p)})}
function watch(g,dt,eye_,set){for(const q of g.L)if(q.team===-2){steer(g,q,dt,q.home[0]+cl((eye_[0]-q.home[0])*.35,-6,6),q.home[1],1.6,{near:1.4,face:cl(Math.atan2(eye_[0]-q.X,eye_[1]-q.Z),-1,1)});set(q,g.cheer>1?{hr:[-.27,1.0+.05*Math.sin(g.T*8+q.seed),.05],gr:.9}:{})}
  for(const p of g.P){const[x,z]=p.seat;if(!goTo(p,dt,x,z,p.k==='bala'?2.3:1.35,.15)){live(p,dt);continue}face_(p,dt,eye_[0]*.6,eye_[1],3);const c=g.cheer>.4&&(g.cheer>4.5||p.q>.3),t=g.T+p.q*3;live(p,dt,{...gaze(p,eye_[0],1.4,eye_[1]),...(c?(p.k==='bala'||p.q<.5?HURRAY(p,t,p.k==='bala'?1.4:.5):CLAP(p,t)):(g.T*.11+p.mood)%1>.85?{hr:[-.20*p.h,1.35*p.h,.45*p.h],gr:-.3}:{})})}}
function qyzquu(mal,G,r){const k=G.R/42,g={name:'qyzquu',G,r,t:0,T:0,mode:'wait',L:[],P:[],LX:30*k,LZ:15*k,cheer:0,pair:0,s:null};g.X0=-g.LX+3;g.PX=g.LX-6;
  for(let i=0;i<3;i++){const c=QYZC[(i+(r()*5|0))%5],girl=horseman(mal,'qyz',r,{hat:1,C:c,horse:{tack:1+i%3,type:'mare'}}),boy=horseman(mal,'paluan',r,{hat:1,C:[[84,66,50],[62,70,84],[92,52,42]][i],D:[36,30,30],horse:{tack:4}});
    [girl,boy].forEach((q,t)=>{q.team=t;q.i=i;q.seed=r()*9;q.home=[-g.LX-2.5-t*2.6,-4.5-i*3];[q.X,q.Z]=q.home;q.a=1.57;g.L.push(q)})}
  crowd(mal,g,r);return g}
function qyzStep(g,dt,e){const{L,r}=g,next=m=>{g.mode=m;g.t=0},W=new Map,set=(q,w)=>W.set(q,w),A=L.find(q=>q.team===0&&q.i===g.pair),B=L.find(q=>q.team===1&&q.i===g.pair),X0=g.X0,PX=g.PX;g.t+=dt;g.T+=dt;g.cheer=Math.max(0,g.cheer-dt);
  const gap=()=>{const f=FWD(A.a);return(A.X-B.X)*f[0]+(A.Z-B.Z)*f[1]},
    // объехать шест: точки по дуге, потом обратная дорожка
    lap=(q,R,v,o)=>{const P=[[PX-2.5,R],[PX+R*.9,R*.45],[PX+R*.9,-R*.45],[PX-2.5,-R],[X0-4,-2.6]];q.wp??=0;const[x,z]=P[q.wp],d=steer(g,q,dt,x,z,q.wp>0&&q.wp<4?Math.min(v,6.8):v,{near:.2,brake:9,acc:3.8,pal:o});if(q.wp<4&&(d<2.6||q.wp<3&&q.X>x+1&&q.wp<1))q.wp++;return q.wp};
  for(const q of L)if(q.team>=0&&q.i!==g.pair||q.team>=0&&(g.mode==='wait'||g.mode==='home'))steer(g,q,dt,q.home[0],q.home[1],g.mode==='home'&&q.i===g.pair?4.2:2.4,{near:.8,face:1.57});
  if(g.mode==='wait'){if(g.t>2.5){for(const q of[A,B]){q.wp=0}g.caught=r()<.5;g.kiss=0;g.hit=0;next('call')}}
  else if(g.mode==='call'){const a=steer(g,A,dt,X0,2.6,2.6,{near:.7,face:1.57}),b=steer(g,B,dt,X0-4.5,3.2,2.6,{near:.7,face:1.57,pal:A});if(g.t>2.5&&(a<1&&b<1.2||g.t>11)){g.cheer=2;next('out')}}
  else if(g.mode==='out'||g.mode==='back'){const out=g.mode==='out',lead=out?A:B,tail=out?B:A,d=gap();
    if(out){lap(A,4.6,g.caught&&!g.kiss?7.6:9.0,B);
      if(g.t<(g.caught?.35:.9))steer(g,B,dt,X0-4.5,3.2,0,{pal:A});
      else if(g.kiss>0&&g.kiss<1.3||g.caught&&A.wp<1){const l=LFT(A.a),f=FWD(A.a),v=cl(A.v+(d-.15)*1.5,3,12.6);steer(g,B,dt,A.X+l[0]*1.18+f[0]*2.5,A.Z+l[1]*1.18+f[1]*2.5,v,{near:.1,brake:9,acc:7,pal:A});B.wp=A.wp;
        if(Math.abs(d)<.7&&Math.hypot(A.X-B.X,A.Z-B.Z)<2||g.kiss>0){if(!g.kiss)g.cheer=7;g.kiss+=dt;const k=sm(g.kiss/.35)*(1-sm((g.kiss-.95)/.35)),p=A.D?fromw(B,[A.b.x,A.b.s*1.9,A.b.z]):[-.6,.5,0];set(B,{side:.42*k,twist:-.3*k,hr:lerp3([-.2,.3,.3],[cl(p[0],-.8,.1),.55,cl(p[2],-.25,.5)],k),gr:-.7,hy:-.9*k,hk:14,lean:.3});set(A,{side:.16*k,hy:.8*k,lean:.45})}
        else{set(B,{lean:.62,rise:.9});B.whip=0}}
      else{B.wp=Math.max(B.wp||0,0);if(g.kiss>=1.3){// его взяла: дальше рядом, шагом пошире
          const l=LFT(A.a),f=FWD(A.a);steer(g,B,dt,A.X+l[0]*1.5+f[0]*2,A.Z+l[1]*1.5+f[1]*2,cl(A.v+d*1.2,2,10),{near:.1,brake:9,pal:A});set(B,{hr:[-.27,.98+.05*Math.sin(g.T*8),.05],gr:.9,rise:.5})}
        else{// не догнал: у шеста срезает и уходит вперёд
          lap(B,2.6,A.wp<1?Math.max(6,A.v-.9+cl(d-4.5,-1,1)):9.4,A);const c=(g.T*1.6+B.seed)%2;if(c<1&&B.wp<1){set(B,{hr:[-.32,.45+.40*Math.sin(c*6.28),-.10],gr:.9,lean:.6});B.whip=1}else B.whip=0}}
      if(A.wp>=3&&(g.kiss>=1.3||B.wp>=3||g.t>30))next('back')}
    else{ // обратно
      if(g.kiss>=1.3){lap(A,4.6,6.2,B);const l=LFT(A.a),f=FWD(A.a);steer(g,B,dt,A.X+l[0]*1.5+f[0]*2,A.Z+l[1]*1.5+f[1]*2,cl(A.v+d*1.2,2,9),{near:.1,brake:9,pal:A});set(B,g.t<3?{hr:[-.27,.98+.05*Math.sin(g.T*8),.05],gr:.9,rise:.4}:{});set(A,{hy:.5})}
      else{lap(B,2.6,8.7,A);const D=-d,l=LFT(B.a),f=FWD(B.a);if(A.wp<3)lap(A,4.6,9.6,B);else steer(g,A,dt,B.X-l[0]*1.2-f[0]*.3+f[0]*2.5,B.Z-l[1]*1.2-f[1]*.3+f[1]*2.5,cl(B.v+(D-.9)*1.4,4,11.8),{near:.1,brake:9,acc:5,pal:B});A.wp=Math.max(A.wp,B.wp>=4?4:A.wp);
        const close=D<2.3&&Math.hypot(A.X-B.X,A.Z-B.Z)<3;if(close){if(!g.hit)g.cheer=7;g.hit+=dt;const c=(g.hit*2.3)%1,sw=Math.sin(c*6.28);set(A,{hl:[.50,.55+.42*sw,.34+.2*Math.cos(c*6.28)],gl:.9,twist:.35,side:-.22,lean:.5,hk:18});A.lash=1;set(B,{lean:.9,rise:.3,hy:.9*(Math.sin(g.T*2.1)>.3),side:-.12})}else{A.lash=0;set(A,{lean:.6,rise:.9});set(B,{lean:.7,rise:.9,hy:1.0*(Math.sin(g.T*1.7)>.2)})}}
      if(lead.X<X0+1&&lead.wp>=4||g.t>32){A.lash=0;B.whip=0;g.cheer=Math.max(g.cheer,4);next('home')}}}
  else if(g.mode==='home'){if(g.t<4&&g.kiss<1.3)set(A,{hl:[.27,1.0+.05*Math.sin(g.T*9),.05],gl:.9,rise:.4});if(g.t>7){g.pair=(g.pair+1)%3;next('wait')}}
  const eye_=g.mode==='wait'||g.mode==='home'?[X0,0]:[A.X,A.Z];watch(g,dt,eye_,set);
  for(const q of L){place3(g,q);const w=W.get(q)||{};if(w.hy===undefined){const t=veer(Math.atan2(eye_[0]-q.X,eye_[1]-q.Z)-q.a);if(Math.abs(t)<2&&q!==A)w.hy=cl(t,-1,1)*.75}ride(q,dt,w)}}
// камча девушки: в левой руке
function lash(q,L){const b=q.b,W=q.p.b.wl;if(!W||!q.D)return;const d=nor3(v3(W,q.p.b.O[LAL])),h=add3(W,d,.07),t=add3(h,nor3([d[0]*.4+.3,Math.max(.15,d[1]),d[2]*.4+.5]),.36),e=add3(t,[.10,-.20+.06*Math.sin(q.p.t*9),.22],1);L.push({a:outw(b,h),b:outw(b,t),r:.011*b.s,c:[92,58,36]},{a:outw(b,t),b:outw(b,e),r:.007*b.s,c:[40,28,22]})}
