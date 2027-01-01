/* ---------- жизнь семьи. Место — в метрах юрты ----------
   Каждые три часа по часам телефона у них другое дело (Арсен 01.01.2027: «каждые 3–4 часа хотя бы меняли свои роли: сиську сосали… мамка уходила на охоту»):
   oiyn — играют с клубком, emu — мать кормит, angda — она на охоте, котята одни, olja — принесла мышь, juynu — умываются. Посидел в юрте подольше — дело сменится само */
const KUN=['angda','olja','emu','oiyn','juynu','angda','emu','oiyn'],SC_T={oiyn:[80,70],emu:[70,55],angda:[55,45],olja:[65,50],juynu:[60,40]};
const kezek=(d=new Date)=>KUN[((d.getHours()/3|0)+(d.getDate()%2?4:0))%8]; // через день расписание сдвинуто: в тот же час — другое дело
const CATCOL={sur:{A:[.245,.190,.130],B:[.040,.030,.024],t:0,w:1,iris:[.19,.22,.05]},sary:{A:[.49,.225,.078],B:[.27,.092,.026],t:0,w:1,iris:[.34,.20,.04]},qara:{A:[.022,.019,.019],B:[.016,.014,.014],t:1,w:1,iris:[.27,.25,.05]},ala:{A:[.46,.200,.068],B:[.026,.021,.019],t:2,w:2,iris:[.17,.23,.06]},kok:{A:[.150,.154,.168],B:[.070,.074,.086],t:0,w:0,iris:[.30,.23,.04]},aqsary:{A:[.49,.225,.078],B:[.30,.11,.03],t:0,w:2,iris:[.30,.22,.05]}};
const YARN=[[.42,.030,.032],[.036,.085,.30],[.40,.19,.025],[.030,.20,.15],[.36,.05,.16]];
function cat3_(seed,x,z,a,o){const r=rnd_(seed*7919|0);for(let i=0;i<4;i++)r();return{kind:'mysyq',kid:0,size:1.06,wx:x,wz:z,a,v:0,v1:0,w:[0,0],m:0,ph:r(),d:0,d1:0,t:r()*50,seed:r(),sd:r()<.5?1:-1,r,yaw:0,nod:0,see:1,tl:.6,tl1:.6,lf:0,gr:0,pose:'',M:new Float32Array(COLS*4),F:anaS(),bt:1+r()*3,blink:0,job:null,lod:0,pupil:.40,hit:0,...o}}
// o: {x,z,R — где им место; y — высота кошмы; r0 — ближе к очагу нельзя; n — сколько котят}
function litter(seed,o){const r=rnd_(seed*104729|0);for(let i=0;i<5;i++)r();const pick=l=>l[r()*l.length|0],Y_=o.y??.033,u=Math.atan2(o.x,o.z),R=o.R||.56,F={...o,R,y:o.y??.033,t:0,r,cats:[],balls:[],fight:null};
  const mk=o.mine?['sur','sary','qara','kok','ala']:pick([['sur','sary','ala'],['ala','sary','qara'],['sary','aqsary','sur'],['kok','sur','qara'],['sur','aqsary','qara']]),M=F.ma=cat3_(seed+.11,o.x+Math.sin(u)*R*.50,o.z+Math.cos(u)*R*.50,u+Math.PI+(r()<.5?1:-1)*1.02,{coat2:CATCOL[mk[0]],d:1,d1:1,tl:.1,tl1:.1,act:'boq',turn:25+r()*40,fy:Y_});F.u=u;M.sd=Math.sin(M.a-u)>0?1:-1;M.home=[M.wx,M.wz,M.a];M.y_=Y_;F.cats.push(M);
  const n=o.n||(o.mine?4:3+(r()<.6?1:0)),KS=kidS();for(let i=0;i<n;i++){const a=u+Math.PI+(i-(n-1)/2)*.8,q=R*(.30+.3*r());F.cats.push(cat3_(seed+i*1.7+2.3,o.x+Math.sin(a)*q,o.z+Math.cos(a)*q,r()*6,{kid:1,fy:Y_,size:.47+.05*r(),F:KS,coat2:{...CATCOL[mk[o.mine?i+1:i%3]],iris:pick([[.13,.20,.17],[.17,.22,.10],[.24,.21,.06]])},pupil:.50,d:i===2?SIT:0}))}
  const a=u+Math.PI;F.balls.push({x:o.x+Math.sin(a)*R*.35,y:F.y+.027,z:o.z+Math.cos(a)*R*.35,r:.027,vx:.25*(r()-.5),vz:.25*(r()-.5),q:[0,0,0,1],c:pick(YARN),line:[],by:null});basta(F,o.scene||kezek(),1);return F}
// где тело давит на кошму: кость, точка на ней, радиус
const SPOTS=[...['FrontToe_L','FrontToe_R','BackToe_L','BackToe_R'].map(n=>[n,[0,0,.004],.0125]),...['FrontLeg2_L','FrontLeg2_R'].map(n=>[n,[0,-.006,0],.018]),...['BackLeg3_L','BackLeg3_R'].map(n=>[n,[0,-.006,0],.016]),['wolfhound',[0,-.045,.01],.046],['spine1',[0,-.045,.055],.044],['spine2',[0,-.045,.03],.044],['Tail2',[0,-.02,0],.016],['Tail3',[0,-.035,0],.015],['Tail4',[0,-.035,0],.014],['Tail5',[0,-.03,0],.012],['Head',[0,-.01,.02],.036]];
const dist2=(a,b)=>Math.hypot(a.wx-b.wx,a.wz-b.wz);
// чего касаться нельзя: мать (вдоль тела), очаг, край коврика
function fence(F,x,z,m){const M=F.ma;if(!M.hid){const s=Math.sin(M.a),c=Math.cos(M.a),X=x-M.wx,Z=z-M.wz,t=Math.max(-.13,Math.min(.17,X*s+Z*c)),u=X-s*t,v=Z-c*t,d=Math.hypot(u,v)||1e-4,q=.066+m;if(d<q){x+=u/d*(q-d);z+=v/d*(q-d)}}let X2=x-F.x,Z2=z-F.z,l=Math.hypot(X2,Z2),k=F.R-m*.4;if(l>k){x=F.x+X2/l*k;z=F.z+Z2/l*k}const r0=F.r0||.5,h=Math.hypot(x,z);if(h<r0+m){x*=(r0+m)/h;z*=(r0+m)/h}return[x,z]}
// бежать к точке: v — метров в секунду
function run2(b,F,x,z,v,dt){const dx=x-b.wx,dz=z-b.wz,d=Math.hypot(dx,dz),t=veer_(Math.atan2(dx,dz)-b.a);b.act=null;b.d1=0;b.pose='';const turn=Math.max(-9*dt,Math.min(9*dt,t*(1-Math.exp(-dt*10))*1.4));b.a+=turn;const w=v*Math.max(.15,Math.cos(t))*Math.min(1,d/.05+.15)*(b.d>.1?0:1);b.v+=(w-b.v)*(1-Math.exp(-dt*7));return d}
const halt=(b,dt)=>{b.v*=Math.exp(-dt*9);if(b.v<.01)b.v=0};
const face2=(b,x,z,dt,k=7)=>{const t=veer_(Math.atan2(x-b.wx,z-b.wz)-b.a);b.a+=t*(1-Math.exp(-dt*k));return Math.abs(t)};
// удар лапой по точке p; f — что случится в миг удара
function swat(b,p,dt,f){if(b.hu===undefined||b.hu<0)return false;b.hu+=dt/.26;b.hit=Math.sin(Math.min(1,b.hu)*Math.PI);const q=mysIn(b,p);b.aim=[q[0]*.9,Math.max(.02,q[1]+.05*(1-b.hit)),Math.min(.235*(b.kid?.95:1),q[2])];b.hk=q[0]>0?'FL':'FR';if(b.hu>.5&&!b.hd){b.hd=1;f?.()}if(b.hu>=1){b.hu=-1;b.hit=0;b.hd=0}return true}
const poke=(b)=>{if(!(b.hu>=0)){b.hu=0;b.hd=0}},toy_=F=>F.toy&&F.toy.by!==F.ma?F.toy:F.balls[0];
const JOB={
  // клубок: подкрался, прыгнул, поколотил, погнался
  ball(b,F,dt){const J=b.job,o=toy_(F),d=Math.hypot(o.x-b.wx,o.z-b.wz),r=b.r,sp=Math.hypot(o.vx,o.vz),go=(s,T)=>{J.st=s;J.T=T;J.t=0};J.t+=dt;b.to=[o.x,o.y,o.z];J.all=(J.all||0)+dt;
    if(J.st===undefined)go(d<.20||sp>.15?'go':'go',0);
    if(J.st==='go'){const lim=.235;if(d>lim||sp>.25){run2(b,F,o.x,o.z,sp>.2||d>.4?1.15:.55,dt);if(sp>.12&&d<.10)go('bat',2+r()*3|0)}else{halt(b,dt);if(d<.13)go('bat',2+r()*3|0);else go('stalk',.8+r()*.9)}}
    else if(J.st==='stalk'){halt(b,dt);b.act='stalk';face2(b,o.x,o.z,dt);b.wig=so((J.t-J.T*.35)/.25);b.flat=.5;if(J.t>J.T){go('leap',.36+d*.35);J.p=[b.wx,b.wz]}}
    else if(J.st==='leap'){b.act='leap';b.flat=.7;const u=Math.min(1,J.t/J.T),A=b.a,k=Math.max(0,d),e=so(u);b.au=u;b.air=.17*4*u*(1-u);if(!J.e){const q=Math.atan2(o.x-b.wx,o.z-b.wz);J.e=[o.x-Math.sin(q)*.055,o.z-Math.cos(q)*.055]}b.wx=J.p[0]+(J.e[0]-J.p[0])*e;b.wz=J.p[1]+(J.e[1]-J.p[1])*e;if(u>=1){b.air=0;J.e=null;b.act=null;if(r()<.50&&d<.12&&!o.by){o.by=b;b.act='back';b.sd=r()<.5?1:-1;go('hug',2.4+r()*2.2)}else{const q=b.a+(r()-.5)*1.1,w=.55+r()*.55;o.vx=Math.sin(q)*w;o.vz=Math.cos(q)*w;go('go',0)}}}
    else if(J.st==='hug'){halt(b,dt);b.act='back';b.kick=J.t%1.5<.95?19:5;b.hr=o.r/b.size*.95;b.hold=[0,.044/1+.088+o.r/b.size*.55,.050];b.flat=.4;if(J.t>J.T){o.by=null;const q=b.a+(r()-.5)*2;o.vx=Math.sin(q)*(.5+r()*.4);o.vz=Math.cos(q)*(.5+r()*.4);b.act=null;go('go',0)}}
    else{ // bat
      if(d>.135&&!(b.hu>=0)){go('go',0);return}halt(b,dt);b.act=null;face2(b,o.x,o.z,dt);if(d<.060){const q=Math.atan2(o.x-b.wx,o.z-b.wz);b.wx-=Math.sin(q)*.10*dt;b.wz-=Math.cos(q)*.10*dt}
      if(!swat(b,[o.x,o.y,o.z],dt,()=>{const q=Math.atan2(o.x-b.wx,o.z-b.wz)+(r()-.5)*1.3,w=J.T<=1?.5+r()*.5:.13+r()*.16;o.vx+=Math.sin(q)*w;o.vz+=Math.cos(q)*w;J.T--})&&(J.w=(J.w??.1)-dt)<0){if(J.T<=0){go(r()<.35?'stalk':'go',.8+r()*.6)}else{poke(b);J.w=.10+r()*.45}}}
    if(J.all>J.max&&J.st!=='leap'&&J.st!=='hug')b.job=null},
  // борьба двоих
  fight(b,F,dt){const D=F.fight;if(!D||D.A!==b&&D.B!==b){b.job=null;return}if(D.A!==b)return;const{A,B}=D,r=F.r,go=(s,T)=>{D.st=s;D.T=T;D.t=0},d=dist2(A,B);D.t+=dt;A.to=[B.wx,F.y+.05,B.wz];B.to=[A.wx,F.y+.05,A.wz];
    if(D.st==='meet'){if(d>.17){run2(A,F,B.wx,B.wz,.8,dt);run2(B,F,A.wx,A.wz,.6,dt)}else{halt(A,dt);halt(B,dt);const t=face2(A,B.wx,B.wz,dt)+face2(B,A.wx,A.wz,dt);if(t<.5&&D.t>.2)go(r()<.35?'bow':'box',r()<.35?.9:.8+r()*.8)}if(D.t>6)F.fight=null}
    else if(D.st==='bow'){halt(A,dt);halt(B,dt);face2(A,B.wx,B.wz,dt);face2(B,A.wx,A.wz,dt);A.act='bow';B.act=D.t>.35?'stalk':null;B.wig=1;if(D.t>D.T)go('box',.7+r()*.6)}
    else if(D.st==='box'){for(const[p,q]of[[A,B],[B,A]]){halt(p,dt);p.act='rear';p.flat=.5;face2(p,q.wx,q.wz,dt,9)}const k=(d-.112)*Math.min(1,dt*6),s=Math.sin(A.a),c=Math.cos(A.a);A.wx+=s*k*.5;A.wz+=c*k*.5;B.wx-=s*k*.5;B.wz-=c*k*.5;if(D.t>D.T){if(r()<.5){D.A=B;D.B=A}D.sg=r()<.5?1:-1;D.A.sd=D.sg;go('roll',2.6+r()*3)}}
    else if(D.st==='roll'){halt(A,dt);halt(B,dt);A.act='back';A.kick=D.t%1.7<1?21:7;A.hold=[D.sg*.020,.165,.070];A.hr=.050;A.flat=B.flat=.6;B.act='over';
      // верхний — поперёк нижнего, передние лапы у него на груди
      const ta=A.a+D.sg*1.25+.18*Math.sin(D.t*2.1),h=mysAt(A,'spine2',[0,0,.02]),q=.135*B.size,x=h[0]-Math.sin(ta)*q,z=h[2]-Math.cos(ta)*q,k=1-Math.exp(-dt*9);B.a+=veer_(ta-B.a)*k;B.wx+=(x-B.wx)*k;B.wz+=(z-B.wz)*k;A.a+=D.sg*.35*dt*Math.sin(D.t*1.3);if(D.t>D.T)go(r()<.72?'flee':'meet',0)}
    else if(D.st==='flee'){ // один удирает по кругу, другой догоняет
      if(!D.T){D.T=1.8+r()*1.9;D.w=r()<.5?1:-1;D.R=r()<.5;B.act=null;A.act=null}const p=D.R?A:B,q=D.R?B:A,an=Math.atan2(p.wx-F.x,p.wz-F.z)+D.w*.75,x=F.x+Math.sin(an)*F.R*.80,z=F.z+Math.cos(an)*F.R*.80;if(D.t>(p===A?.25:0))run2(p,F,x,z,1.35,dt);else{p.act=null;halt(p,dt)}if(D.t>.32)run2(q,F,p.wx,p.wz,1.42,dt);else{q.act=null;halt(q,dt)}if(D.t>.9&&d<.13||D.t>D.T){if(d<.3&&r()<.75&&(D.n=(D.n||0)+1)<4)go(r()<.5?'box':'meet',.6+r()*.6);else{F.fight=null}}}},
  // мамин хвост
  tail(b,F,dt){const J=b.job,M=F.ma,p=mysAt(M,'Tail5',[0,-.030,0]),d=Math.hypot(p[0]-b.wx,p[2]-b.wz),r=b.r;J.t=(J.t||0)+dt;M.flick=1;b.to=p;if(J.st==='leap'){const u=Math.min(1,(J.u+=dt/.34));b.act='leap';b.au=u;b.air=.10*4*u*(1-u);b.wx+=(J.e[0]-b.wx)*Math.min(1,dt*9);b.wz+=(J.e[1]-b.wz)*Math.min(1,dt*9);if(u>=1){b.act=null;b.air=0;J.st='';if(r()<.5)b.job=null}return}
    if(d>.135){run2(b,F,p[0],p[2],.5,dt);if(J.t>7)b.job=null;return}halt(b,dt);face2(b,p[0],p[2],dt);b.act=null;if(!swat(b,p,dt)&&(J.w=(J.w??.4)-dt)<0){const q=r();if(q<.20&&J.t>2.5){J.st='leap';J.u=0;J.e=[p[0]-Math.sin(b.a)*.05,p[2]-Math.cos(b.a)*.05]}else{poke(b);J.w=.25+r()*.9}}if(J.t>J.max)b.job=null},
  // к матери: она вылизывает ему голову
  mama(b,F,dt){const J=b.job,M=F.ma,s=Math.sin(M.a),c=Math.cos(M.a),w=J.w??=(b.r()<.5?1:-1),x=M.wx+s*.215+c*w*.055,z=M.wz+c*.215-s*w*.055,d=Math.hypot(x-b.wx,z-b.wz);J.t=(J.t||0)+dt;if(!J.in){if(d>.045){run2(b,F,x,z,.45,dt);J.q=(J.q||0)+dt;if(J.q>6)b.job=null;J.t=0;return}J.in=1;J.t=0}halt(b,dt);face2(b,M.wx,M.wz,dt,5);b.d1=SIT;b.to=null;M.lick=b;b.squint=.75;b.tilt1=.25*Math.sin(b.t*4.2);if(J.t>J.max){b.job=null;b.squint=0;M.lick=null}},
  // скачет боком, выгнув спину
  hop(b,F,dt){const J=b.job;J.t=(J.t||0)+dt;halt(b,dt);b.act='crab';b.flat=.3;const k=J.w??=(b.r()<.5?1:-1),v=.26*Math.abs(Math.sin(b.t*9.5));b.wx+=Math.cos(b.a)*k*v*dt;b.wz-=Math.sin(b.a)*k*v*dt;b.a+=k*.5*dt;if(J.t>J.max){b.act=null;b.job=null}},
  sit(b,F,dt){const J=b.job;J.t=(J.t||0)+dt;halt(b,dt);b.act=null;b.d1=SIT;b.pose=J.g?'groom':'';if(J.t>J.max)b.job=null},
  // сосёт: у каждого своё место у живота
  emu(b,F,dt){const J=b.job,M=F.ma;if(M.hid||M.go||M.act!=='emiz'){b.job=null;b.act=null;b.squint=0;return}J.t=(J.t||0)+dt;const L=F.cats.filter(c=>c.kid),n=L.length,i=L.indexOf(b),zs=(i-(n-1)/2)*.056-.012,T=mysAt(M,zs<-.045?'spine1':'spine2',[0,-.078,zs<-.045?zs+.0922:zs-.0154]),a=M.a+M.sd*Math.PI/2+M.sd*((i-(n-1)/2)*.10),out=[Math.sin(a),Math.cos(a)],ta=a+Math.PI;
    if(!J.in){const x=T[0]+out[0]*.155,z=T[2]+out[1]*.155,d=Math.hypot(x-b.wx,z-b.wz);if(d>.035&&J.t<9){run2(b,F,x,z,d>.3?.95:.42,dt);return}halt(b,dt);b.act=null;if(Math.abs(veer_(ta-b.a))>.25){b.a+=veer_(ta-b.a)*(1-Math.exp(-dt*6));return}J.in=1;J.t=0}
    halt(b,dt);b.act='emu';b.to=null;b.a+=veer_(ta-b.a)*(1-Math.exp(-dt*5));const N=mysAt(b,'Head',[0,-.012,.052]),k=1-Math.exp(-dt*5);b.wx+=(T[0]+out[0]*.006-N[0])*k;b.wz+=(T[2]+out[1]*.006-N[2])*k;b.squint=.94;if(J.t>J.max){b.job=null;b.act=null;b.squint=0}},
  // сидит у края кошмы и ждёт мать у двери
  kut(b,F,dt){const J=b.job;J.t=(J.t||0)+dt;const q=J.q??=(b.r()-.5)*.9,a=Math.atan2(-F.x,2.6-F.z)+q,x=F.x+Math.sin(a)*F.R*.80,z=F.z+Math.cos(a)*F.R*.80;if(!J.in&&Math.hypot(x-b.wx,z-b.wz)>.05&&J.t<5){run2(b,F,x,z,.7,dt);return}J.in=1;halt(b,dt);b.act=null;b.d1=SIT;b.to=F.ma.hid?[0,.35,2.9]:[F.ma.wx,.2,F.ma.wz];face2(b,b.to[0],b.to[2],dt,4);b.tilt1=.22*Math.sin(b.t*.9)*(Math.sin(b.t*.37)>0?1:0);if(J.t>J.max)b.job=null},
  // бродит, нюхает
  kez(b,F,dt){const J=b.job;J.t=(J.t||0)+dt;if(!J.p){const a=b.r()*6.28,q=F.R*(.25+.55*b.r());J.p=[F.x+Math.sin(a)*q,F.z+Math.cos(a)*q];J.w=0}const d=Math.hypot(J.p[0]-b.wx,J.p[1]-b.wz);b.act=null;b.to=[J.p[0],F.y,J.p[1]];if(d>.05&&J.w===0)run2(b,F,J.p[0],J.p[1],.26,dt);else{halt(b,dt);J.w+=dt;b.to=[b.wx+Math.sin(b.a)*.11,F.y,b.wz+Math.cos(b.a)*.11];if(J.w>1.1+b.seed)J.p=null}if(J.t>J.max)b.job=null},
  // мать вернулась: бегут к ней, хвост трубой
  qarsy(b,F,dt){const J=b.job,M=F.ma;J.t=(J.t||0)+dt;const d=dist2(b,M);b.act=null;b.to=[M.wx,.18,M.wz];if(d>.20){const q=fence(F,M.wx,M.wz,.03);run2(b,F,q[0],q[1],1.15,dt);if(Math.hypot(q[0]-b.wx,q[1]-b.wz)<.06){halt(b,dt);face2(b,M.wx,M.wz,dt)}}else{halt(b,dt);face2(b,M.wx,M.wz,dt)}b.tl1=1;if(J.t>J.max||M.hid){b.job=null;b.tl1=.6}}
};
// ---------- распорядок: кто начинает следующее дело и когда ----------
// дорога матери от кошмы к двери: вдоль стены за спинами сидящих, через порог и за юрту
function jol_(F){const a0=F.u,q0=Math.hypot(F.x,F.z),P=[],n=Math.max(1,Math.ceil(Math.abs(a0)/.32));for(let i=1;i<=n;i++){const a=a0*(1-i/n),q=Math.min(1.98,Math.max(1.72,q0+.28));if(Math.abs(a)<.18)break;P.push([Math.sin(a)*q,Math.cos(a)*q])}for(const p of P)for(const q of F.kisi||[]){const x=p[0]-q[0],z=p[1]-q[1],d=Math.hypot(x,z)||.01;if(d<.62){p[0]+=x/d*(.62-d);p[1]+=z/d*(.62-d);const R=Math.hypot(p[0],p[1]);if(R>2.3){p[0]*=2.3/R;p[1]*=2.3/R}}}P.push([0,2.40],[0,3.45],[Math.sign(F.x||1)*1.9,4.25]);return P}
const kir_=F=>{const[x,z,a]=F.ma.home;return[...jol_(F).reverse(),[x-Math.sin(a)*.34,z-Math.cos(a)*.34],[x,z]]};
// пол под лапами: своя кошма, войлок, порог, земля за дверью
const edge_=(a,b,x)=>so((x-a)/(b-a));
function pol_(F,x,z){const s=Math.sin(F.u),c=Math.cos(F.u),X=x-F.x,Z=z-F.z,q=Math.max(Math.abs(X*c-Z*s),Math.abs(X*s+Z*c)),k=1-edge_(F.R*1.01,F.R*1.01+.05,q),h=edge_(2.60,2.74,z)*(1-edge_(3.02,3.16,z)),o=edge_(3.0,3.2,z);return Math.max(F.y*k+.014*(1-k)*(1-o),.078*h)}
function basta(F,n,first){const M=F.ma,r=F.r,K=F.cats.filter(c=>c.kid),T=SC_T[n];F.sc={n,t:0,T:T[0]+r()*T[1]};
  // недоигранное доигрывают, но недолго
  for(const b of K)if(b.job&&b.job.n!=='fight')b.job.max=Math.min(b.job.max??9,(b.job.all||b.job.t||0)+1.2);if(F.fight)F.fight.n=9;
  const lie=()=>{M.go=null;M.hid=0;[M.wx,M.wz,M.a]=M.home;M.d=M.d1=1;M.v=0;M.y_=F.y};
  if(first){if(n==='angda'){M.hid=1;M.act=null;M.d=M.d1=0;const P=jol_(F);[M.wx,M.wz]=P[P.length-1]}else{lie();M.act=n==='emu'?'emiz':n==='olja'?'sfinks':'boq'}if(n==='olja')F.toy=mouse_(F,F.x,F.z);if(n==='emu')K.forEach(b=>{b.job={n:'emu',max:30+r()*50,in:1};const s=M.a+M.sd*Math.PI/2;b.wx=M.wx+Math.sin(s)*.19;b.wz=M.wz+Math.cos(s)*.19;b.a=s+Math.PI;b.d=b.d1=0});return}
  if(n==='emu')M.pz='emiz';if(n==='oiyn')M.pz='boq';if(n==='juynu')M.pz='boq';
  // ушла на охоту; добычу, если осталась, забирает с собой
  if(n==='angda'){M.pz=null;M.act=null;M.d1=0;M.up=1;const P=jol_(F);if(F.toy){const o=F.toy,q=Math.atan2(o.x-M.wx,o.z-M.wz);P.unshift([o.x-Math.sin(q)*.17,o.z-Math.cos(q)*.17]);M.take=1}M.go={P,i:0,v:.50,then:()=>{M.hid=1;M.v=0;if(F.toy&&F.toy.by===M)F.toy=null}}}
  // вернулась с мышью
  if(n==='olja'){F.toy=mouse_(F,0,9);F.toy.by=M;const P=kir_(F),i=P.length-2;P.splice(i,0,[F.x,F.z]);const B=P[0];M.hid=0;[M.wx,M.wz]=B;M.a=Math.atan2(P[1][0]-B[0],P[1][1]-B[1]);M.y_=0;M.act=null;M.d=M.d1=0;M.drop=i;M.go={P,i:1,v:.52,then:()=>{M.pz='sfinks';M.d1=1}}}
  if((n==='emu'||n==='oiyn'||n==='juynu')&&M.hid){const P=kir_(F),B=P[0];M.hid=0;[M.wx,M.wz]=B;M.a=Math.atan2(P[1][0]-B[0],P[1][1]-B[1]);M.y_=0;M.act=null;M.d=M.d1=0;M.go={P,i:1,v:.52,then:()=>{M.d1=1}}}}
// что дальше: по ходу дела, а не по жребию
const KEIIN={oiyn:r=>r()<.55?'angda':'emu',emu:r=>r()<.5?'juynu':'angda',angda:r=>r()<.72?'olja':'emu',olja:()=>'angda',juynu:r=>r()<.6?'oiyn':'emu'};
function ana_(F,dt){const M=F.ma,g=M.go;F.sc.t+=dt;if(!g&&F.sc.t>F.sc.T){let n=KEIIN[F.sc.n](F.r);if(F.sc.n==='olja'){F.fed=1}else if(F.sc.n==='angda'&&F.fed){n='emu';F.fed=0}basta(F,n);return}
  if(M.hid){M.v=0;return}
  if(g){M.pose='';if(M.d>.04){M.v=0;return}const p=g.P[g.i],last=g.i===g.P.length-1;
    // нагибается: взять добычу или положить её перед котятами
    if(M.bend_>0){M.to=null;M.bend_-=dt;M.v*=Math.exp(-dt*10);M.down=(M.down||0)+((M.bend_>.25?1.35:0)-(M.down||0))*(1-Math.exp(-dt*9));if(M.bend_<.5&&M.bend_+dt>=.5){if(M.take){if(F.toy){F.toy.by=M;M.take=0}}else if(F.toy&&F.toy.by===M){F.toy.by=null;F.toy.vx=Math.sin(M.a)*.12;F.toy.vz=Math.cos(M.a)*.12}}if(M.bend_<=0)g.i++;return}
    const d=Math.hypot(p[0]-M.wx,p[1]-M.wz);run2(M,F,p[0],p[1],g.v*(last&&d<.25?.7:1),dt);M.to=g.i>=g.P.length-3&&F.sc.n!=='angda'?[F.x,F.y,F.z]:null;
    if(d<(last?.03:.12)||last&&d<.10&&M.v<.05){if(M.take&&g.i===0||M.drop===g.i&&F.toy?.by===M){M.bend_=1.0;M.drop=0;return}if(last){M.go=null;M.v=0;g.then?.()}else g.i++}return}
  M.v*=Math.exp(-dt*9);if(M.v<.01)M.v=0;
  // легла дома: довернуться и принять позу
  if(M.d1===1){const t=veer_(M.home[2]-M.a);M.a+=t*(1-Math.exp(-dt*2.2));if(M.d>.96&&!M.act)M.act=M.pz||'boq'}
  if(M.act&&M.pz&&M.act!==M.pz&&M.pz==='emiz')M.act='emiz';if(F.sc.n!=='emu'&&M.act==='emiz')M.act=M.pz&&M.pz!=='emiz'?M.pz:'boq'}
// мышь: лёгкая, скользит, от удара подлетает
function mouse_(F,x,z){return{kind:'tyshqan',x,y:F.y+.013,z,r:.0165,vx:0,vz:0,vy:0,ya:F.r()*6,sp:0,ro:.5,q:[0,0,0,1],c:[.105,.080,.060],by:null}}
function mstep_(F,o,dt){const M=F.ma;if(o.by===M){const p=mysAt(M,'Head',[0,-.023,.060]),a=M.a+(M.yaw||0)*.9;o.x=p[0];o.y=p[1]-.006;o.z=p[2];o.ya=a+Math.PI/2;o.ro=.15*Math.sin(F.t*7);o.sp=0;o.held=1}else if(o.by){const b=o.by,p=mysAt(b,'spine2',[0,-.082-o.r/b.size*.5,.055]),k=1-Math.exp(-dt*16);o.x+=(p[0]-o.x)*k;o.y+=(p[1]-o.y)*k;o.z+=(p[2]-o.z)*k;o.vx=o.vz=o.vy=0;o.ya=b.a+1.2+.3*Math.sin(b.t*9);o.ro+=dt*2;o.held=1}
  else{o.held=0;const g=F.y+.0135,s=Math.hypot(o.vx,o.vz);if(s>.45&&o.y<g+.002&&!o.hop){o.vy=.42+s*.45;o.sp=(F.r()-.5)*22;o.hop=1}if(s<.1)o.hop=0;o.vy-=6.5*dt;o.y+=o.vy*dt;if(o.y<g){o.y=g;o.vy=Math.abs(o.vy)>.25?-o.vy*.25:0;const f=Math.exp(-dt*4.2);o.vx*=f;o.vz*=f;o.sp*=Math.exp(-dt*7);o.ro+=(.5-o.ro)*(1-Math.exp(-dt*6))}else o.ro+=o.sp*.3*dt;o.ya+=o.sp*dt;o.x+=o.vx*dt;o.z+=o.vz*dt;[o.x,o.z]=fence(F,o.x,o.z,o.r);for(const b of F.cats){if(!b.kid||b.act==='leap'||b.act==='back')continue;const X=o.x-b.wx,Z=o.z-b.wz,d=Math.hypot(X,Z),m=.038+o.r;if(d<m&&d>1e-5){o.x+=X/d*(m-d);o.z+=Z/d*(m-d)}}}
  {const a=o.ya/2,b=o.ro/2,c=Math.cos(a),s=Math.sin(a),C=Math.cos(b),S=Math.sin(b);o.q=[s*S*0+0,s*C,c*S,c*C];o.q[0]=s*S}}
function pickJob(b,F,near){const r=F.r,K=F.cats.filter(c=>c.kid),free=K.filter(c=>!c.job&&c!==b),has=n=>K.some(c=>c.job?.n===n),M=F.ma,n=F.sc.n,home=!M.hid&&!M.go&&M.act;b.pose='';
  if(!M.hid&&M.go){if(n==='angda'){if(r()<.6)return b.job={n:'kut',max:4+r()*6}}else if(M.go.i>2)return b.job={n:'qarsy',max:6}}
  if(n==='emu'&&home&&M.act==='emiz'){if(!(b.rest>F.t)){b.rest=F.t+40+r()*50;return b.job={n:'emu',max:22+r()*40}}if(K.filter(c=>c.job?.n==='emu').length<2)b.rest=0;return b.job=r()<.5?{n:'hop',max:.9+r()*.8}:{n:'sit',max:2+r()*3,g:r()<.5}}
  if(n==='angda'&&M.hid){const q=r();if(q<.20&&K.filter(c=>c.job?.n==='kut').length<2)return b.job={n:'kut',max:5+r()*8};if(q<.36)return b.job={n:'kez',max:5+r()*7}}
  if(n==='juynu'){const q=r();if(!has('mama')&&home&&q<.75)return b.job={n:'mama',max:7+r()*6};if(q<.90)return b.job={n:'sit',max:5+r()*7,g:r()<.75}}
  if(!has('ball')&&r()<.72)return b.job={n:'ball',max:9+r()*12};
  if(!F.fight&&(free.length||K.length<4)){const q=free[0]||K.find(c=>c!==b&&(c.job?.n==='sit'||c.job?.n==='tail'));if(q&&r()<.75){q.act=null;q.hit=0;q.hu=-1;F.fight={A:b,B:q,st:'meet',T:0,t:0};b.job={n:'fight'};q.job={n:'fight'};return}}
  const q=r();if(q<.34&&!has('tail')&&home)return b.job={n:'tail',max:5+r()*7};if(q<.50&&!has('mama')&&home&&n!=='olja')return b.job={n:'mama',max:3.5+r()*3.5};if(q<.68)return b.job={n:'hop',max:.9+r()*.8};b.job={n:'sit',max:1.6+r()*2.6,g:r()<.45&&!near}}
function litterStep(F,dt,e){const r=F.r,M=F.ma,E=e.eye||[9,9,9],near=Math.hypot(E[0]-F.x,E[1]-F.y,E[2]-F.z)<2.1;F.t+=dt;M.flick=0;M.lick_=M.lick;M.lick=null;ana_(F,dt);const home=!M.hid&&!M.go&&!!M.act;
  for(const b of F.cats){b.t+=dt;b.squint=b.kid?0:b.squint;b.tilt1=0;b.flat=0;if(!b.kid)continue;if(b.job&&!home&&(b.job.n==='tail'||b.job.n==='mama'||b.job.n==='emu')){b.job=null;b.act=null;b.squint=0}if(!b.job)pickJob(b,F,near);if(b.job&&b.job.n==='fight'&&F.fight?.A!==b&&F.fight?.B!==b)b.job=null;if(b.job)JOB[b.job.n](b,F,dt);if(b.job?.n!=='ball'&&b.job?.n!=='tail'){b.hit=0;b.hu=-1}if(!b.job&&b.act){b.act=null}}
  // расталкиваем, держим на коврике
  const K=F.cats.filter(c=>c.kid);for(const b of K){const air=b.act==='leap';b.wx+=Math.sin(b.a)*b.v*dt;b.wz+=Math.cos(b.a)*b.v*dt;for(const q of K){if(q===b||air||F.fight&&(F.fight.A===b||F.fight.B===b)&&(F.fight.A===q||F.fight.B===q))continue;if(b.job?.n==='emu'&&b.job.in&&q.job?.n==='emu'&&q.job.in)continue;const x=b.wx-q.wx,z=b.wz-q.wz,d=Math.hypot(x,z),m=.095;if(d<m&&d>1e-5){b.wx+=x/d*(m-d)*Math.min(1,dt*8);b.wz+=z/d*(m-d)*Math.min(1,dt*8)}}if(!b.job?.in||b.job.n!=='mama'&&b.job.n!=='emu')[b.wx,b.wz]=fence(F,b.wx,b.wz,air?.0:.028)}
  // мать: следит за вознёй, поглядывает на гостя и медленно моргает ему
  M.wx+=M.go||M.v>0?Math.sin(M.a)*M.v*dt:0;M.wz+=M.go||M.v>0?Math.cos(M.a)*M.v*dt:0;M.y_+=(pol_(F,M.wx+Math.sin(M.a)*.05,M.wz+Math.cos(M.a)*.05)-M.y_)*(1-Math.exp(-dt*11));
  if(home){const act=F.sc.n==='emu'?K.filter(b=>b.job?.n==='emu')[F.t/5.3%4|0]||K[0]:F.fight?F.fight.A:K.find(b=>b.job?.n==='ball')||K[0];F.mt=(F.mt||0)-dt;if(F.mt<0){F.mt=2+r()*4;const q=r();M.at_=M.lick_?'lick':near&&q<.45?'guest':q<.9?'kid':'far'}if(M.lick_&&M.at_!=='lick')M.at_='lick';if(!M.lick_&&M.at_==='lick')M.at_='kid';const tr=K.find(b=>b.job?.n==='tail');const L=M.lick_;M.down=(M.down||0)+((L?1:0)-(M.down||0))*(1-Math.exp(-dt*4));M.to=L?[L.wx,F.y+.095,L.wz]:M.at_==='guest'?E:M.at_==='kid'?(tr&&r()<.3?[tr.wx,F.y+.05,tr.wz]:[act.wx,F.y+.05,act.wz]):null;M.squint=L?.45:M.act==='emiz'&&M.at_!=='guest'?.35+.45*Math.pow(Math.max(0,Math.sin(F.t*.31)),3):M.at_==='guest'?.95*Math.pow(Math.max(0,Math.sin(F.t*.9)),8):.10;if((M.turn-=dt)<0){M.turn=25+r()*45;if(M.act!=='emiz')M.act=M.act==='boq'?'sfinks':'boq'}M.tl1=M.flick?.5:.1;M.tilt1=L?.12*Math.sin(F.t*7.5):0;M.nd=L?.12*Math.sin(F.t*7.5):0}else{M.squint=.05;M.nd=M.tilt1=0;if(!(M.bend_>0))M.down=(M.down||0)*Math.exp(-dt*6);M.tl1=.75;if(M.hid)M.to=null}
  if(F.toy)mstep_(F,F.toy,dt);
  // клубок катится
  for(const o of F.balls){if(o.by&&o.by.act!=='back')o.by=null;const px=o.x,pz=o.z;if(o.by){const b=o.by,p=mysAt(b,'spine2',[0,-.075-o.r/b.size*.55,.045]),k=1-Math.exp(-dt*16);o.x+=(p[0]-o.x)*k;o.y+=(p[1]-o.y)*k;o.z+=(p[2]-o.z)*k;o.vx=o.vz=0;const a=dt*3*Math.sin(b.t*7);spin_(o,[1,0,.3],a)}
    else{const f=Math.exp(-dt*1.25);o.vx*=f;o.vz*=f;const v=Math.hypot(o.vx,o.vz);if(v<.015)o.vx=o.vz=0;o.x+=o.vx*dt;o.z+=o.vz*dt;o.y+=(F.y+o.r*.97-o.y)*(1-Math.exp(-dt*14));const[x,z]=fence(F,o.x,o.z,o.r);const nx=x-o.x,nz=z-o.z,l=Math.hypot(nx,nz);if(l>1e-5){const q=(o.vx*nx+o.vz*nz)/l;if(q<0){o.vx-=1.55*q*nx/l;o.vz-=1.55*q*nz/l}o.x=x;o.z=z}for(const b of K){if(b.act==='leap'||b.act==='back')continue;const X=o.x-b.wx,Z=o.z-b.wz,d=Math.hypot(X,Z),m=.040+o.r;if(d<m&&d>1e-5){o.x+=X/d*(m-d);o.z+=Z/d*(m-d);o.vx+=X/d*(.05+b.v*.5)*Math.min(1,dt*20);o.vz+=Z/d*(.05+b.v*.5)*Math.min(1,dt*20)}}
      const s=Math.hypot(o.x-px,o.z-pz);if(s>1e-6)spin_(o,[(o.z-pz)/s,0,-(o.x-px)/s],s/o.r)}
    // нитка тянется следом
    const L=o.line,n=L.length,y=F.y+.0018;if(!n){for(let i=0;i<16;i++)L.push(o.x-.22+i*.0147,y,o.z+.03*Math.sin(i*.6))}const q=L.length,X=o.x-L[q-3],Z=o.z-L[q-1],d=Math.hypot(X,Z);if(d>.016){if(d<.2)L.push(o.x,y,o.z);else L.length=0}while(L.length>3*64)L.splice(0,3)}
  for(const b of F.cats){move2(b,dt);}}
const spin_=(o,a,w)=>{const s=Math.sin(w/2),c=Math.cos(w/2),l=l3(a)||1,x=a[0]/l*s,y=a[1]/l*s,z=a[2]/l*s,[X,Y,Z,W]=o.q;o.q=[c*X+x*W+y*Z-z*Y,c*Y-x*Z+y*W+z*X,c*Z+x*Y-y*X+z*W,c*W-x*X-y*Y-z*Z];const m=Math.hypot(...o.q);o.q=o.q.map(v=>v/m)};
// ход, посадка, взгляд, моргание
function move2(b,dt){const K=x=>1-Math.exp(-dt*x),B=BREED.mysyq,C=KIND.mysyq.rig,v=b.v/b.size,run=so((v-B.g[1])/(B.g[1]*.22)),trot=so((v-B.g[0])/(B.g[0]*.28))*(1-run);b.w[0]+=(trot-b.w[0])*K(9);b.w[1]+=(run-b.w[1])*K(9);b.m+=(so(v/(B.walk*.45))-b.m)*K(12);const sp=C.speed,cyc=(1-b.w[0]-b.w[1])*sp.walk*(.82+.30*Math.min(1.6,v/B.walk))+b.w[0]*sp.trot*(.8+.35*v/B.trot)+b.w[1]*sp.run*(.7+.35*v/B.run);b.ph=(b.ph+b.v*dt/(cyc*b.size*(b.kid?.84:1)))%1;
  {const q=b.d1-b.d,k=(q>0?1/2.6:-1/1.1)*dt*(b.kid?2.6:1);b.d=Math.abs(q)<=Math.abs(k)?b.d1:b.d+k}b.tl+=((b.tl1??.5)-b.tl)*K(3);b.gr+=((b.pose==='groom'&&Math.abs(b.d-SIT)<.02?1:0)-b.gr)*K(4);b.lf=0;
  let yaw=0,nod=0;const h=b.kid?.09:.16;if(b.to){const x=b.to[0]-b.wx,z=b.to[2]-b.wz,t=veer_(Math.atan2(x,z)-b.a),l=Math.max(.06,Math.hypot(x,z)-.06);if(Math.abs(t)<2.4){yaw=Math.max(-1.3,Math.min(1.3,t));nod=Math.max(-1.0,Math.min(.9,Math.atan2(b.to[1]-.03-(b.act==='boq'?.20:b.act==='emiz'?.15:b.act==='sfinks'?.165:b.d>.6?.12:b.d>.2?.19:.20)*b.size,l)));b.look2=[Math.max(-.30,Math.min(.30,(t-b.yaw)*.7)),Math.max(-.22,Math.min(.22,(nod-b.nod)*.5))]}}else{yaw=.5*Math.sin(b.t*.31+b.seed*40);b.look2=null}
  b.yaw+=(yaw-b.yaw)*K(b.kid?8:3.2);b.nod+=(nod+(b.nd||0)-b.nod)*K(b.kid?8:b.nd?14:3.2);b.see=1;b.tilt=(b.tilt||0)+((b.tilt1||0)-(b.tilt||0))*K(10);b.bt-=dt;if(b.bt<-.16)b.bt=1.5+((b.t*7.3+b.seed*13)%1)*4;b.blink+=(Math.max(b.squint||0,b.bt<0?1:0)-b.blink)*K(b.bt<0?40:6)}
function litterPose(F,dt){if(F.toy&&F.toy.by&&F.toy.by!==F.ma&&F.toy.by.act!=='back')F.toy.by=null;for(const b of F.cats){if(b.hid)continue;mysPose(b,dt);b.fl_=b.kid?F.y:b.y_;b.x=b.wx;b.z=b.wz;b.s=b.size;const g=KIND.mysyq.rig;const fy=b.kid?F.y:b.y_;for(let i=0;i<g.N;i++)b.M[i*12+7]+=fy/b.size;b.pose2=b.d>.6?'lie':'';b.M2=(b.up_||0)*b.size*(b.act==='leap'?1:0);b.spots=SPOTS.map(([n,q,r])=>{const p=mysAt(b,n,q);p[1]-=fy;p.push(r*b.size*(b.kid?1.2:1));return p})}}
