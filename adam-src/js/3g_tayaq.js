// ---------- таяқ старика (просьба Арсена 01.01.2027: «сгорбленные ходят, ни на что не опираются»): конец палки стоит на земле, пока старик от него не уйдёт, потом переносится вперёд; кисть держит палку и идёт за ней ----------
// s.look.tayaq: +1 — в левой руке, −1 — в правой; палка — на своей, 48-й кости, начало осей у её нижнего конца
const TAYAQ=47*12;
function tayaq_(s,rig,P,dt,go,two){const k=rig.k,sd=s.look.tayaq,sc=s.s||1,c=Math.cos(s.a),S=Math.sin(s.a),loc=(X,Z)=>{const x=(X-s.x)/sc,z=(Z-s.z)/sc;return[x*c-z*S,x*S+z*c]},out=(x,z)=>[s.x+sc*(x*c+z*S),s.z+sc*(z*c-x*S)];
  const w2=s.oba=(s.oba??0)+((two?1:0)-(s.oba??0))*(dt>0?1-Math.exp(-dt*3):1),F=[sd*(.395-.335*w2)*k,(.34+.14*go+.16*w2)*k];let T=s.palka,l;
  if(!T||Math.hypot(...vs2_(loc(T.X,T.Z),F))>1.3*k){const[X,Z]=out(...F);T=s.palka={X,Z,u:1,l0:F.slice()}}
  let y=0;if(T.u>=1){l=loc(T.X,T.Z);if(l[1]<(.10-.16*go)*k||Math.hypot(l[0]-F[0],l[1]-F[1])>(.17+.45*go)*k||l[0]*sd<.02*k){T.u=0;T.l0=l.slice()}}
  if(T.u<1){T.u=Math.min(1,T.u+dt/(.50-.14*go));const e=so(T.u);l=[T.l0[0]+(F[0]-T.l0[0])*e,T.l0[1]+(F[1]-T.l0[1])*e];y=.085*k*Math.sin(Math.PI*T.u);if(T.u>=1)[T.X,T.Z]=out(...l)}
  // кисть: на палке, на высоте локтя; за концом палки идёт только отчасти — палка наклоняется
  const Lg=.965*k,h=[sd*(.325-.245*w2)*k,0,Math.max(.20*k,Math.min(.44*k,(.285+.10*w2)*k+.42*(l[1]-.22*k-.28*w2*k)))],dx=h[0]-l[0],dz=h[2]-l[1];h[1]=y*.6+Math.sqrt(Math.max(.2,Lg*Lg-dx*dx-dz*dz));const tip=[l[0],y,l[1]],d=vn_(vs(h,tip)),HB=D.hb[s.sk],v=rig.v,L=sd>0;
  const g={[L?'L':'R']:AT3(h),[L?'oL':'oR']:{t:d,n:[-sd*.86,0,-.35]},[L?'gL':'gR']:'rod',[L?'eL':'eR']:[sd*.62,-.72,-.45]},a=reach_(s,P,v,side_(sd,g,HB,k,WEE.rest),k,dt);
  // вторая ладонь ложится сверху
  if(w2>.02){const q=[6,7,8].map(i=>P.q.slice((i+(L?7:0))*4,(i+(L?7:0))*4+4)),p2=va(h,vk(d,.095*k)),g2={[L?'R':'L']:AT3([p2[0]-sd*.010*k,p2[1],p2[2]-.010*k]),[L?'oR':'oL']:{t:d,n:[sd*.70,-.20,-.66]},[L?'gR':'gL']:'rod',[L?'eR':'eL']:[-sd*.75,-.62,-.25]};reach_(s,P,v,side_(-sd,g2,HB,k,WEE.rest),k,dt);if(w2<.98)[6,7,8].forEach((i,n)=>setq(P,i+(L?7:0),mixq(Array.from(q[n]),[0,1,2,3].map(j=>P.q[(i+(L?7:0))*4+j]),w2)))}
  return{tip,C:a.C}}
const vs2_=(a,b)=>[a[0]-b[0],a[1]-b[1]];
// палка — от конца на земле через середину хвата; up — на сколько тело опустили на землю
function tayaqM_(M,K,up){const C=[K.C[0],K.C[1]-up,K.C[2]],R=al3([0,1,0],vs(C,K.tip));for(let r=0;r<3;r++){for(let c=0;c<3;c++)M[TAYAQ+r*4+c]=R[r*3+c];M[TAYAQ+r*4+3]=K.tip[r]}}
