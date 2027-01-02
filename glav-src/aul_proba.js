// расстановка юрт без страницы: node aul_proba.js дерево.json [дерево2.json …]. Дерево снимает aul_dump.js
const fs=require('fs');
const seed=n=>{let a=n>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const SUN=2.2; // направление двери: в пробе любое
const core=(g,k,n)=>g===1?-.86:1.1+g*1.9+k/n*6.28318;
function mk(C){const{RINGS,FIRM,WIDE}=C,UP=1;
 const old=function(t){const R=t.rows,seq=new Int32Array(t.n),who=[],st=[0],out=[],rnd=seed(t.n+7);let c=0;
  while(st.length){const i=st.pop();seq[i]=c++;const k=t.kids[i];for(let j=k.length-1;j>=0;j--)st.push(k[j])}
  for(let i=0;i<t.n;i++)if(!(R[i][7]>1))who.push(i);who.sort((a,b)=>t.depth[a]-t.depth[b]||seq[a]-seq[b]);
  const put=(i,a,r,w,g=t.depth[i])=>{out.push([Math.sin(a)*r,Math.cos(a)*r,w/2*(g<0?1:.95+rnd()*.1),i,g])};let Q=0;
  for(let q=1.15;;q*=.96){Q=q;
    out.length=0;const gens=[];for(const i of who)(gens[t.depth[i]]??=[]).push(i);if(UP)[gens[0],gens[1]]=[gens[1],gens[0]];
    const S=t.tags.map(g=>({a:g.a,az:Math.atan2(g.p[0],g.p[2]),w:0}));for(const i of who){const s=S.find(s=>s.a===R[i][2]);if(s)s.w+=(WIDE[t.depth[i]]||WIDE.at(-1))**2}
    S.sort((a,b)=>a.az-b.az);const sum=S.reduce((a,s)=>a+s.w,0);let at=0;for(const s of S){s.w=.1+s.w/sum*(6.28318-.1*S.length);s.c=at+s.w/2;at+=s.w}
    let turn=0,best=-1e9;for(let k=0;k<90;k++){const d=k*.0698,v=S.reduce((a,s)=>a+s.w*Math.cos(s.c+d-s.az),0);if(v>best){best=v;turn=d}}for(const s of S)s.c+=turn;
    let r=3.9;gens.forEach((G,g)=>{const w=(WIDE[g]||WIDE.at(-1))*(g>FIRM?q:1),cell=w*1.24;
      if(g<RINGS.length){G.forEach((i,k)=>put(i,core(g,k,G.length),r,w,-1));r+=w*.55+.62;return}
      const by=S.map(()=>[]),free=[];for(const i of G){const k=S.findIndex(s=>s.a===R[i][2]);(k<0?free:by[k]).push(i)}
      let n=1;S.forEach((s,k)=>{n=Math.max(n,Math.ceil(by[k].length*cell/((s.w-.07)*(r+n*cell*.45))))});const th=n*cell*.9;
      S.forEach((s,k)=>{const L=by[k],m=L.length;if(!m)return;const arc=(s.w-.07)*(r+th/2),lay=Math.max(1,Math.min(n,Math.round(th/Math.sqrt(arc*th/m)))),cols=Math.ceil(m/lay);
        L.forEach((i,j)=>{const y=j%lay,x=j/lay|0;put(i,s.c+((x+.5+(lay>1?(y&1?.25:-.25):0)+(rnd()-.5)*.16)/cols-.5)*(s.w-.07),r+(y+.5+(rnd()-.5)*.16)/lay*th,w)})});
      free.forEach((i,k)=>put(i,S[k%S.length].c+S[k%S.length].w/2,r+th/2,w));r+=th+.16+w*.35});
    if(r<32||q<.4)break}
  return{out,q:Q}};
 return{old}}
const KON={tana:{RINGS:[1,1,5],FIRM:5,WIDE:[1.5,1.3,1.2,1.1,1,.95,.70,.58,.49,.42,.37,.33]},masqar:{RINGS:[1,1,1,1,1,2],FIRM:6,WIDE:[1.5,1.3,1.3,1.2,1.1,1,.95,.70,.58,.49,.42,.37,.33]}};
// просвет между карнизами в поперечниках юрты; дверь свободна ли на 2,2 метра вперёд
function mera(out,skip=0){const n=out.length,G=new Map,key=(x,z)=>x*4096+z,c=1.7;out.forEach((o,i)=>{const k=key(Math.floor(o[0]/c),Math.floor(o[1]/c));(G.get(k)??G.set(k,[]).get(k)).push(i)});
  const near=new Float64Array(n).fill(9),door=new Float64Array(n).fill(9);let pairs=[0,0,0,0];
  for(let i=0;i<n;i++){const a=out[i],X=Math.floor(a[0]/c),Z=Math.floor(a[1]/c);for(let dx=-1;dx<2;dx++)for(let dz=-1;dz<2;dz++)for(const j of G.get(key(X+dx,Z+dz))||[]){if(j===i)continue;const b=out[j],x=b[0]-a[0],z=b[1]-a[1],d=Math.hypot(x,z),w=a[2]+b[2],g=(d-1.05*w)/w;if(g<near[i])near[i]=g;if(j>i&&(a[4]>=0||b[4]>=0)){if(g<0)pairs[0]++;else if(g<.1)pairs[1]++;else if(g<.16)pairs[2]++;else if(g<.27)pairs[3]++}
    const s=Math.sin(SUN),k=Math.cos(SUN),al=x*s+z*k,sd=Math.abs(x*k-z*s);if(al>0&&sd<b[2]*1.05+.17*a[2]){const q=(al-a[2]-b[2]*1.05)/a[2]*3;if(q<door[i])door[i]=q}}}
  const A=[...near.keys()].filter(i=>out[i][4]>=0).map(i=>near[i]).sort((a,b)=>a-b),D=[...door].sort((a,b)=>a-b),p=q=>A[Math.min(A.length-1,A.length*q|0)];
  return{юрт:n,край:+Math.max(...out.map(o=>Math.hypot(o[0],o[1]))).toFixed(2),слиплись:pairs[0],уже06м:pairs[1],уже1м:pairs[2],уже16м:pairs[3],хуже:+p(0).toFixed(3),десятая:+p(.1).toFixed(2),средняя:+p(.5).toFixed(2),'перед дверью меньше 2,2 м, %':+(100*D.filter(v=>v<2.2).length/n).toFixed(1)}}
module.exports={mk,KON,mera,seed,core};
if(require.main===module)for(const p of process.argv.slice(2)){const t=JSON.parse(fs.readFileSync(p)),C=KON[t.n<5000?'tana':'masqar'];const a=mk(C).old(t);console.log(p,'q',a.q.toFixed(3),JSON.stringify(mera(a.out)))}
