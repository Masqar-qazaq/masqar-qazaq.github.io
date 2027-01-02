// кто во что одет и как живёт
const rigs_=J=>{for(const s in J.rig||{}){const v=Float32Array.from(J.rig[s]);RIG[s]={v,k:v[(B_.cL)*3+1]/.49,h:v[1]}}D.hb=Object.assign(D.hb||{},J.hb)};
const D={};let RIG={},CL={};
// вторая рука — зеркало первой: место и нормаль по x наоборот, кости правые, обход граней обратный
const pair_=m=>{const n=m.n,b=new Uint8Array(n*72),I=new Uint16Array(m.I.length*2);b.set(m.b);b.set(m.b,n*36);const f=new Float32Array(b.buffer);for(let i=n;i<n*2;i++){f[i*9]*=-1;const q=i*36;b[q+20]=255-b[q+20];for(let c=24;c<28;c++){const k=b[q+c];b[q+c]=k>4&&k<12?k+7:k>11&&k<19?k-7:k>18&&k<23?k+4:k>22?k-4:k}}I.set(m.I);for(let i=0;i<m.I.length;i+=3){I[m.I.length+i]=m.I[i]+n;I[m.I.length+i+1]=m.I[i+2]+n;I[m.I.length+i+2]=m.I[i+1]+n}return{b,I,n:n*2}};
function setup(J){D.J=J;D.body={};D.hat={};D.head={of:{}};rigs_(J);for(const k in J.clip)CL[k]=clip_(J.clip[k]);
  const pic=s=>{const im=new Image;im.src='data:image/webp;base64,'+s;return im};
  D.pic=pic;bodies_(J);
  D.head.mo=J.head.lod.map(face_);for(const k in J.head.of){const h=J.head.of[k];D.head.of[k]={...h,mesh:J.head.lod.map((m,i)=>mesh_(m,h.P[i],h.N[i])),pic:pic(h.tex)}}
  D.hand={};for(const s in J.rig)D.hand[s]=J.hand.lod.map(m=>mesh_(m,m.of[s].P,m.of[s].N));D.palm={};for(const k in J.hand.tex)D.palm[k]=pic(J.hand.tex[k]);hats_(J);D.shash=pic(J.shash);D.oyu=pic(J.oyu);if(J.kol){const k=J.kol;D.kol={jeng:pair_(mesh_(k.jeng)),hand:pair_(mesh_(k.hand)),tex:{S:k.tex.S,a:pic(k.tex.a)},skin:pic(k.skin),strap:k.strap}}}
const bodies_=J=>{for(const k in J.body){const b=J.body[k];D.body[k]={...b,mesh:b.lod.map(m=>mesh_(m)),pic:b.tex.map(t=>({S:t.S,a:D.pic(t.a)})),E:b.etek&&Etek(b)}}},hats_=J=>{for(const k in J.hat)D.hat[k]=J.hat[k].map(m=>mesh_(m))},more=J=>{rigs_(J);bodies_(J);hats_(J);for(const k in J.head||{}){const h=J.head[k];D.head.of[k]={...h,mesh:D.J.head.lod.map((m,i)=>mesh_(m,h.P[i],h.N[i])),pic:D.pic(h.tex)}}for(const k in J.hand||{})D.hand[k]=J.hand[k].map(m=>mesh_(m));for(const k in J.palm||{})D.palm[k]=D.pic(J.palm[k]);if(J.tone)D.tone=J.tone;if(J.malda)D.malda=J.malda}; // more — сидящие и малыш, отдельным файлом otyr.js
const so=x=>x<=0?0:x>=1?1:x*x*(3-2*x),hash=(a,b)=>{const x=Math.sin(a*127.1+b*311.7)*43758.5453;return x-Math.floor(x)};
const lin=c=>c.map(v=>Math.pow(v/255,2.2));
// цвета халатов — приглушённые краски, как у крашеного сукна и бархата
const SHAPAN=[[42,58,98],[96,44,38],[86,70,46],[44,70,56],[74,50,72],[64,58,52],[112,56,40],[36,72,84],[98,82,56],[52,44,46]],KESTE=[[112,30,30],[40,32,30],[140,104,46],[28,40,70],[70,50,34]];
const MEN_FUR=[[.150,.070,.024],[.016,.013,.012],[.21,.115,.045],[.20,.19,.175],[.075,.050,.034]];
// кто есть кто на странице: 0 мужчина, 1 женщина, 2 старик, 3 мальчик, 4 девочка, 5 батыр
// бархат камзолов
const KAMZOL=[[92,24,32],[30,40,78],[26,62,50],[70,34,76],[34,30,34],[112,44,26],[24,66,84]],WHITE=[.60,.58,.53];
const GATE_=[.78,.12]; // насколько отводится плечо и сгибается локоть, когда копьё перекрывает дверь
const MEN_=['er','jigit','keng','uzyn','myqty','jas']; // шесть разных лиц, у каждого свои усы
const WHO_={0:r=>{const head=MEN_[Math.min(5,r(11)*6|0)],t=.90+.16*r(12);return{body:'er',head,beard:'murt_'+head,hat:'borik',hatW:'tymaq',hand:'m',skin:[t,t*(.985+.03*r(13)),t*(.97+.05*r(13))]}}, // усы у каждого: «раньше казахи все усатые были» (Арсен 31.12.2026)

 2:r=>{const head=r(11)<.5?'ata':'ata2';return{tayaq:r(13)<.72?-1:1,it1:'tayaq',body:'qart',head,beard:'saqal_'+head,hat:head==='ata'?'qalpaq':'qalpaq_ata2',hatW:head==='ata'?'qalpaq':'qalpaq_ata2',hand:'o',walk:'walko',idle:'idleo',hair:[.30,.29,.27],grey:.9}},
 5:(r,p)=>{const sd=p&&p.D&&p.D[0]>185?-1:1;return{buff:1,proud:1,spear:sd,body:'batyr',head:'batyr',beard:'murt_batyr',hat:'dulyga',hatW:'dulyga',hand:'m',brim:.03,it1:'naiza',it2:sd>0?'qalqan_r':'qalqan'}}, // sd: в какой руке копьё (+1 — в левой, x>0), щит на другой
 3:r=>({body:'bala',head:'ul',hat:'taqiya_ul',hatW:'tymaq_ul',fur:r(5)<.6?[.215,.094,.034]:[.22,.140,.070],hand:'f',walk:'walkk',running:'runk',idle:'idlek'}),
 6:r=>({body:'boyjet',head:r(11)<.5?'kelin':'zha',hat:'taqiya_boi',hatW:'taqiya_boi',beard:'uki_boi',hair_:'shash_boi',it1:'ortim_boi',hand:'f',walk:'walkf',idle:'idlef',shirt:WHITE,top:lin(KAMZOL[r(6)*KAMZOL.length|0])}),
 4:r=>({body:'qyzbala',head:'qyz',hat:'taqiya_qyz',hatW:'borik_qyz',beard:'uki_qyz',hair_:'shash_qyz',it1:'ortim_qyz',hand:'f',walk:'walkk',running:'runk',idle:'idlek',shirt:WHITE,top:lin(KAMZOL[r(6)*KAMZOL.length|0])}),
 1:r=>({body:'ayel',head:r(11)<.30?'zha':r(11)<.58?'ana':r(11)<.82?'kelin':'aje',hat:null,hatW:null,hand:'f',walk:'walkf',idle:'idlef',brim:.043,shirt:WHITE,top:lin(KAMZOL[r(6)*KAMZOL.length|0]),orn:r(7)<.5?[.52,.34,.11]:[.46,.44,.40],boot:[.10,.035,.024],headk:1.03})};
// сапоги: чёрная, тёмно-бордовая и тёмно-бурая кожа; светло-коричневая вблизи казалась босой ногой (02.01.2027)
const BOOT_=u=>u<.46?[.020,.015,.013]:u<.74?[.060,.015,.012]:[.036,.021,.013];
// человек страницы -> наряд; q — его личное число
const lum_=c=>c[0]*.3+c[1]*.55+c[2]*.15;
function dress_(p,B){const q=p.q??hash(p.x??1,p.z??2),r=i=>hash(q*97+i,i*3.3);const L={...(WHO_[p.k]?.(r,p)||{}),...(p.look||{})};if(L.head&&!D.head.of[L.head])L.head='er';return{q,r,body:'er',head:'er',hat:'borik',hand:'m',beard:null,brim:.0,main:lin(p.C||SHAPAN[r(1)*SHAPAN.length|0]),trim:lin(p.D||KESTE[r(2)*KESTE.length|0]),orn:lum_(lin(p.D||[0,0,0]))>.13?[.16,.030,.022]:[.52,.34,.11],shirt:[.50,.47,.41],boot:BOOT_(r(3)),pant:r(4)<.5?[.045,.042,.045]:[.070,.055,.040],fur:MEN_FUR[r(5)*MEN_FUR.length|0],top:lin(SHAPAN[r(6)*SHAPAN.length|0]),hair:[.022,.017,.015],grey:0,skin:[1,1,1],...L,...(L.orn&&lum_(lin(p.D||[0,0,0]))>.13?{orn:[.16,.030,.022]}:{})}}
function buff_(s){const g=s.look,rig=RIG[s.sk];
  if(g.buff>0){const b=g.buff,v=rig.v,M=s.M,sc=(i,sx,sz,px,pz,dx)=>{const o=i*12;for(let t=0;t<3;t++){const a=M[o+t*4],c=M[o+t*4+2];M[o+t*4+3]+=a*((1-sx)*px+dx)+c*(1-sz)*pz;M[o+t*4]=a*sx;M[o+t*4+2]=c*sz}};
    const tx=1+.20*b,tz=1+.15*b,cz=v[B_.sp2*3+2];sc(B_.sp1,1+.09*b,1+.08*b,0,cz,0);for(const i of[B_.sp2,B_.clL,B_.clR])sc(i,tx,tz,0,cz,0);sc(B_.neck,1+.16*b,1+.16*b,0,v[B_.neck*3+2],0);sc(B_.pelvis,1+.05*b,1+.05*b,0,v[2],0);
    for(const[u,L]of[[B_.uaL,[B_.uaL,B_.laL,B_.haL,B_.faL,B_.fbL,B_.thL]],[B_.uaR,[B_.uaR,B_.laR,B_.haR,B_.faR,B_.fbR,B_.thR]]]){const px=v[u*3],pz=v[u*3+2],dx=(tx-1)*px,dz=0,k=1+.22*b;for(const i of L)sc(i,k,k,px,pz+(tz-1)*(pz-cz)*0,dx)}
    for(const[u,L]of[[B_.tL,[B_.tL,B_.cL,B_.fL,B_.oL]],[B_.tR,[B_.tR,B_.cR,B_.fR,B_.oR]]]){const k=1+.13*b;for(const i of L)sc(i,k,k,v[u*3],v[u*3+2],0)}}}
function pose_(s,p,e,dt){const g=s.look,rig=RIG[s.sk],P=s.P,v=p.v||0,run=s.run;clear_(P);
  // скорость -> шаг: чем медленнее, тем короче; фаза идёт от пройденного пути, ступня не скользит
  const W=CL[g.walk||'walk'],R=CL[g.running||'run'],vw=W.v,go=v<.04?0:Math.min(1,Math.pow(v/vw,.55)),rn=so((v-vw*1.25)/(R.v*.95-vw*1.25)),d=(W.d*(1-rn)+R.d*rn)*Math.max(.35,go);s.go+=(go-s.go)*(1-Math.exp(-dt*9));s.rn+=(rn-s.rn)*(1-Math.exp(-dt*6));if(v>.02)s.ph+=v*dt/d;const w=s.go,rr=s.rn;
  const t=e.t*(.92+.16*g.q)+g.q*50,I=CL[g.idle||'idle'],o=g.bent||0;
  const add=(c,u,k,m)=>{if(!c||k<=.002)return;const y=P.r[1];mix_(P,c,u,k,m);P.r[1]=y+(P.r[1]-y)*rig.h/c.h};
  const talk=s.talk;const tk=talk*(.40+.22*g.q);add(I,t/I.T,(1-w)*(1-tk)*(1-o));if(o)add(CL.idleo,t/CL.idleo.T,(1-w)*(1-tk)*o);if(tk>0){const T=CL[g.q<.5?'talk':'talk2'];add(T,t/T.T,(1-w)*tk)}
  if(w>0){add(W,s.ph,w*(1-rr)*(1-o));if(o)add(CL.walko,s.ph,w*(1-rr)*o);if(rr>0)add(R,s.ph,w*rr)}unit_(P);
  // дыхание, поклон в дверях, поворот головы к гостю
  const br=Math.sin(t*1.5)*.012;turn_(P,B_.sp2,1,0,0,br);turn_(P,B_.neck,1,0,0,-br*.8);const bow=(p.bow||0)*(p.fl>0||p.dip?1:.30)*(p.fl>0||p.dip?1:so(((p.bow||0)-.35)/.5));if(bow>0){turn_(P,B_.sp1,1,0,0,bow*.42);turn_(P,B_.sp2,1,0,0,bow*.30);turn_(P,B_.neck,1,0,0,bow*.1)}
  const sal=p.sal>.01?p.sal:0;if(sal){const q=sal*(p.salk===2?.15:g.spear||g.tayaq?.5:1);turn_(P,B_.sp1,1,0,0,.13*q);turn_(P,B_.sp2,1,0,0,.11*q);turn_(P,B_.neck,1,0,0,-.03*q);turn_(P,B_.head,1,0,0,-.10*q)}
  const yaw=p.yaw||0;s.yaw=yaw;turn_(P,B_.sp2,0,1,0,yaw*.16);turn_(P,B_.neck,0,1,0,yaw*.36);turn_(P,B_.head,0,1,0,yaw*.40);turn_(P,B_.head,1,0,0,s.nod);
  // плечи опущены, как у спокойного человека
  turn_(P,B_.clL,0,0,1,-.07);turn_(P,B_.clR,0,0,1,.07);turn_(P,B_.uaL,0,0,1,.045);turn_(P,B_.uaR,0,0,1,-.045);
  // пальцы чуть живые
  for(const[a,b,c]of[[B_.faL,B_.fbL,1],[B_.faR,B_.fbR,-1]]){const k=.10+.08*Math.sin(t*.7+c)+(g.grip&&c<0?.9:0);turn_(P,a,0,0,1,-c*k);turn_(P,b,0,0,1,-c*k*1.2)}
  // страж держится прямо: грудь вперёд, голова поднята; рука со стороны копья отведена настолько, насколько копьё наклонено к двери
  if(g.proud){turn_(P,B_.sp1,1,0,0,-.05);turn_(P,B_.sp2,1,0,0,-.10);turn_(P,B_.neck,1,0,0,-.05);turn_(P,B_.head,1,0,0,-.07)}
  if(g.spear){const c=s.shut=(s.shut??1)+((p.gate>0.5?0:1)-(s.shut??1))*(1-Math.exp(-dt*3.2)),sd=g.spear;turn_(P,sd>0?B_.uaL:B_.uaR,0,0,1,sd*GATE_[0]*c);turn_(P,sd>0?B_.laL:B_.laR,0,0,1,sd*GATE_[1]*c);for(const b of sd>0?[B_.faL,B_.fbL]:[B_.faR,B_.fbR])turn_(P,b,0,0,1,sd*.9)}
  if(g.hold)g.hold(P,s,p,e);
  bones_(rig.v,P,s.M,0);let tk_=null;if(g.tayaq){tk_=tayaq_(s,rig,P,dt,w,w<.06&&talk<.3&&g.q<.55&&!(p.fl>0));bones_(rig.v,P,s.M,0)}
  if(sal&&!g.spear){salem_(s,rig,P,dt,p,t);bones_(rig.v,P,s.M,0)}
  if(g.spear){const sd=g.spear,c=s.shut,a=-sd*.50*c,ca=Math.cos(a),sa=Math.sin(a),k=rig.k,fx=sd*(.30-.18*c)*k,fz=.15*k,o=47*12,M=s.M,R=P.r;M[o]=ca;M[o+1]=-sa;M[o+2]=0;M[o+3]=fx+(R?R[0]:0);M[o+4]=sa;M[o+5]=ca;M[o+6]=0;M[o+7]=0;M[o+8]=0;M[o+9]=0;M[o+10]=1;M[o+11]=fz+(R?R[2]:0)}
  // голова чуть крупнее мерки: под шапкой и в халате глаз иначе видит её маленькой
  {const z=(g.headk||1.05),o=B_.head*12,i=B_.head*3,v=rig.v;for(let t=0;t<3;t++){const a=s.M[o+t*4],b=s.M[o+t*4+1],c=s.M[o+t*4+2];s.M[o+t*4]=a*z;s.M[o+t*4+1]=b*z;s.M[o+t*4+2]=c*z;s.M[o+t*4+3]+=(1-z)*(a*v[i]+b*v[i+1]+c*v[i+2])}}
  // богатырское сложение (g.buff 0..1): грудь и плечи шире, руки, шея и ноги толще — кости те же, тело раздаётся от своих осей
  if(g.buff>0)buff_(s);
  // ступни на земле: ниже всех опущенная касается травы
  const f=(i,y,z)=>{spot_(P,i,rig.v,rig.v[i*3],y,rig.v[B_.fL*3+2]+z,V3);return V3[1]},k=rig.k,lo=Math.min(f(B_.fL,0,-.055*k),f(B_.oL,0,.20*k),f(B_.fL,0,.12*k),f(B_.fR,0,-.055*k),f(B_.oR,0,.20*k),f(B_.fR,0,.12*k)),up=lo*(1-.55*rr);P.r[1]-=up;for(let i=0;i<NB;i++)P.O[i*3+1]-=up;for(let i=0;i<NB;i++)s.M[i*12+7]-=up;if(tk_)tayaqM_(s.M,tk_,up);
  const b=D.body[g.body];if(b.E)sway_(b,s,rig,P,dt,s.mv,s.M,0)}
// личные цвета и лицо — за костями
function paint_(s,p,e){const M=s.M,g=s.look,o=PAR0*4,h=D.head.of[g.head],put=(k,c,a)=>{M[o+k*4]=c[0];M[o+k*4+1]=c[1];M[o+k*4+2]=c[2];M[o+k*4+3]=a};put(0,g.main,.045);put(1,g.trim,0);put(2,g.orn,0);put(3,g.shirt,0);put(4,g.boot,0);put(5,g.pant,0);put(6,g.fur,0);put(7,g.top,0);put(8,g.hair,g.grey);put(9,g.skin,h.eye[1]+(g.brim||.05)*(h.top-h.eye[1])/.115);put(10,[s.lid,s.smile,s.mouth],p.snow||0);put(11,[s.gx,s.gy,g.q],g.bare?-9:h.eye[1]-.135*(h.top-h.eye[1])/.115);put(12,g.palm||g.skin,s.sed?1:0);put(13,[s.me??-9,s.fl??-9,g.bare?h.eye[1]:0],0)}
