// земля поделена на клетки: чем дальше от глаз, тем клетка крупнее, а кустиков на экране столько же.
// Уровень k — ячейка .0094·2^k единиц; плитка — 16×16 ячеек. Что где растёт, считаем один раз на плитку
const C0=.0094,CN=16,LV=9,TS=256;
function Tiles(W,plant=null){const all=new Map,tmp=[0,0,0];let age=0;
  // W: ell(x,z) — единиц в метре; foot(x,z) — вытоптано ли (1 — целая трава), lit(x,z,o) — свет юрт, dark(x,z,e) — в тени ли юрты от заката
  function build(k,i,j){if(plant)return plant(k,i,j,age);const c=C0*2**k;let F=new Float32Array(TS*6);const B=new Uint8Array(F.buffer);let n=0;const o=[0,0,0],at=new Int16Array(TS).fill(-1);
    for(let b=0;b<CN;b++)for(let a=0;a<CN;a++){const X=i*CN+a,Z=j*CN+b,x=(X+.12+.76*h2(X,Z,k*7+1))*c,z=(Z+.12+.76*h2(X,Z,k*7+2))*c,e=W.ell(x,z),ft=W.foot(x,z,.35*c);if(ft<.40)continue;jer_(x,z,tmp);
      const m=tmp[0],u=tmp[1],v=tmp[2],ta=sm(.58,.72,ns(x/e*.9+31,z/e*.9+7)); // ta — кочка повыше среди низкой травы
      if(h2(X,Z,k*7+3)>=sm(.30,.95,ft)*(.80+.20*sm(.05,.5,m)))continue;at[b*CN+a]=n;const f=n++*6,y=f*4;F[f]=x;F[f+1]=z;F[f+2]=e;F[f+3]=(.060+.060*m+.055*ta*(.4+m)+.030*v)*e*(.25+.75*sm(.45,1,ft));
      B[y+16]=h2(X,Z,k*7+4)*255;B[y+17]=h2(X,Z,k*7+5)*255;B[y+18]=cl(.5+(.5-m)*.62+(v-.5)*.25+(1-ft)*.25)*255;B[y+19]=W.dark(x,z,e)*255;W.lit(x,z,o);B[y+20]=o[0];B[y+21]=o[1];B[y+22]=o[2];B[y+23]=k*17}
    F=F.slice(0,n*6);return{k,i,j,F,at,n,x:(i+.5)*CN*c,z:(j+.5)*CN*c,R:CN*c*.76,c,e:W.ell((i+.5)*CN*c,(j+.5)*CN*c),age}}
  // какие плитки видны сейчас: v — взгляд, budget — сколько новых можно посчитать за кадр
  function pick(v,budget){age++;const L=[],E=v.eye,Y=E[1],want=[],side=[];
    for(let k=0;k<LV;k++){const c=C0*2**k,sz=CN*c,far=Math.min(v.far*.26,c*1.69/v.kap);if(c*1.69<v.s0*.060)continue;const r=Math.sqrt(Math.max(0,far*far-Y*Y));if(far<=Y)continue;
      for(let i=Math.floor((E[0]-r)/sz);i<=Math.floor((E[0]+r)/sz);i++)for(let j=Math.floor((E[2]-r)/sz);j<=Math.floor((E[2]+r)/sz);j++){const x=(i+.5)*sz,z=(j+.5)*sz,R=sz*.76,H=Math.hypot(x-E[0],z-E[2]),d0=Math.hypot(Math.max(0,H-R),Y),d1=Math.hypot(H+R,Y),key=(k*16384+i+8192)*16384+j+8192;let t=all.get(key);
          const e=t?t.e:W.ell(x,z),n0=Math.max(v.s0*e*.86,v.kap*d0),n1=Math.max(v.s0*e*1.16,v.kap*d1);if(n1<c*.594||n0>c*1.682||d0>v.far*e)continue;
          const X=x-E[0],Z=z-E[2],D=X*v.F[0]-Y*v.F[1]+Z*v.F[2],rr=R+.25*e;const q1=Math.abs(X*v.R[0]-Y*v.R[1]+Z*v.R[2]),q2=Math.abs(X*v.U[0]-Y*v.U[1]+Z*v.U[2]);if(D<-rr||q1>D*v.lx+rr*v.qx||q2>D*v.ly+rr*v.qy){if(t)t.age=Math.max(t.age,age-60);else if(D>-rr*2&&q1<D*v.lx*1.9+rr*3)side.push([d0,k,i,j,key]);continue}
          if(!t){want.push([d0,k,i,j,key]);continue}t.age=age;t.d=d0;if(t.n)L.push(t)}}
    want.sort((a,b)=>a[0]-b[0]);const t0=v.clock();for(let q=0;q<want.length;q++){if(q>=budget||q>2&&v.clock()-t0>v.ms)break;const[d,k,i,j,key]=want[q],t=build(k,i,j);t.d=d;t.age=age;all.set(key,t);if(t.n)L.push(t)}
    // что вот-вот войдёт в кадр, сеем заранее, если осталось время
    if(want.length<budget&&side.length&&v.clock()-t0<v.ms*.5){side.sort((a,b)=>a[0]-b[0]);for(let q=0;q<side.length&&q<6&&v.clock()-t0<v.ms*.8;q++){const[d,k,i,j,key]=side[q],t=build(k,i,j);t.d=d;t.age=age;all.set(key,t)}}
    if(all.size>900){const O=[...all].sort((a,b)=>a[1].age-b[1].age);for(let q=0;q<O.length-600;q++)all.delete(O[q][0])}
    L.sort((a,b)=>a.d-b.d);L.wait=want.length;return L}
  return{pick,clear(){all.clear()},get size(){return all.size},all}}
// отдельные растения: 0 — высокий куст травы, 1 — ковыль, 2 — жусан, 3 — колосья, 4 — цветы, 5 — тюльпаны красные, 6 — жёлтые
function Planter(W){const tmp=[0,0,0],o=[0,0,0];return(k,i,j,age)=>{const c=C0*2**k,at=new Int16Array(TS).fill(-1);let F=new Float32Array(TS*6);const B=new Uint8Array(F.buffer);let n=0;
  for(let b=0;b<CN;b++)for(let a=0;a<CN;a++){const X=i*CN+a,Z=j*CN+b,r=h2(X,Z,k*7+103),x=(X+.1+.8*h2(X,Z,k*7+101))*c,z=(Z+.1+.8*h2(X,Z,k*7+102))*c,e=W.ell(x,z),ft=W.foot(x,z,.5*c);if(ft<.80||r>.94)continue;jer_(x,z,tmp);const m=tmp[0],u=tmp[1],R=Math.hypot(x,z),q=h2(X,Z,k*7+104),w=h2(X,Z,k*7+105);
    const kv=sm(.40,.66,ns(x*.19+11,z*.19+11)*.6+ns(x*.7+3,z*.7+3)*.4)*sm(3,8,R),tu=sm(.46,.62,ns(x*.23+7,z*.23+7)*.62+ns(x*.9+2,z*.9+2)*.38)*sm(5,12,R),gu=sm(.52,.64,ns(x*.8+40,z*.8+40)*.6+ns(x*2.9+8,z*2.9+8)*.4),ju=sm(.50,.60,u)*(1.1-m);
    let s=-1;if(q<kv*.62)s=1;else if(w<tu*.93)s=ns(x*.13+4,z*.13+4)+(w*7%1-.5)*.12>.56?6:5;else if(q<.62&&r<ju*.55)s=2;else if(q>.62&&q<.78&&w<gu*.8)s=4;else if(q>.78&&q<.86&&m>.3)s=3;else if(r<.15+.16*m)s=0;if(s<0)continue;
    at[b*CN+a]=n;const f=n++*6,y=f*4,H=[.24,.50,.27,.46,.24,.27,.26][s]*(.72+.56*h2(X,Z,k*7+106))*(.55+.45*sm(.8,1,ft));F[f]=x;F[f+1]=z;F[f+2]=e;F[f+3]=H*e;B[y+16]=h2(X,Z,k*7+107)*255;B[y+17]=h2(X,Z,k*7+108)*255;B[y+18]=cl(.5+(.5-m)*.62+(tmp[2]-.5)*.25)*255;B[y+19]=W.dark(x,z,e)*255;W.lit(x,z,o);B[y+20]=o[0];B[y+21]=o[1];B[y+22]=o[2];B[y+23]=k*16+s}
  F=F.slice(0,n*6);return{k,i,j,F,at,n,x:(i+.5)*CN*c,z:(j+.5)*CN*c,R:CN*c*.76,c,e:W.ell((i+.5)*CN*c,(j+.5)*CN*c),age}}}
