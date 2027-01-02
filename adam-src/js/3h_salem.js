// ---------- амандасу (просьба Арсена 02.01.2027: «люди здороваются»): правая ладонь ложится на грудь, лёгкий поклон; дети машут рукой ----------
// p.sal — доля 0…1, p.salk: 1 — ладонь на груди, 2 — машет; у старика с палкой в правой здоровается левая
function salem_(s,rig,P,dt,p,t){const w=Math.min(1,p.sal),k=rig.k,v=rig.v,HB=D.hb[s.sk],sd=s.look.tayaq<0?1:-1,i0=sd>0?5:12,L=sd>0,G2=gm_(P,2),O2=om_(P,2),ny=v[B_.neck*3+1],cz=v[2*3+2],at=(x,y,z)=>va(O2,mv3(G2,vs([x*k,ny+y*k,cz+z*k],bv_(v,2)))),ax=q=>mv3(G2,q);
  const q=[];for(let j=0;j<7;j++)q.push(P.q.slice((i0+j)*4,(i0+j)*4+4));let g;
  if(p.salk===2){const u=Math.sin(t*9.5+s.look.q*9);g={p:at(sd*(.30+.05*u),.16,.16),o:{n:ax([sd*-.10,.05,1]),f:ax([sd*(.10+.30*u),1,.05])},e:[sd*.80,-.60,-.10],gr:'flat'}}
  else g={p:at(-sd*.045,-.185,.165),o:{n:ax([-sd*.10,-.05,-1]),f:ax([-sd*.90,.42,.05])},e:[sd*.72,-.68,.16],gr:'flat'};
  const a=side_(sd,{[L?'L':'R']:AT3(g.p),[L?'oL':'oR']:g.o,[L?'gL':'gR']:g.gr,[L?'eL':'eR']:g.e},HB,k,WEE.rest);reach_(s,P,v,a,k,dt);
  if(w<.99)for(let j=0;j<7;j++){const o=(i0+j)*4,Q=[P.q[o],P.q[o+1],P.q[o+2],P.q[o+3]];for(let n=0;n<4;n++)P.q[o+n]=q[j][n];lerpq(P,i0+j,Q,w)}}
