// где пастись: клетки по полединицы, в каждой — далеко ли до ближайшей юрты; поляны — там, где в местных метрах просторнее всего
const CELL=.5,SIDE=181,HALF=45;
function room(W){const D=new Float32Array(SIDE*SIDE).fill(99),put=(x,z,r)=>{const i0=Math.floor((x-r+HALF)/CELL)-1,i1=Math.ceil((x+r+HALF)/CELL)+1,j0=Math.floor((z-r+HALF)/CELL)-1,j1=Math.ceil((z+r+HALF)/CELL)+1;for(let j=Math.max(0,j0);j<=Math.min(SIDE-1,j1);j++)for(let i=Math.max(0,i0);i<=Math.min(SIDE-1,i1);i++){const d=Math.hypot(i*CELL-HALF-x,j*CELL-HALF-z)-r,k=j*SIDE+i;if(d<D[k])D[k]=d}};
  for(let j=0;j<W.n*7;j+=7)put(W.f[j],W.f[j+1],W.f[j+2]*1.05);for(const[x,z,r]of W.blocks)put(x,z,r);if(W.turf)for(let x=-6;x<=6;x+=.25)for(let z=-6;z<=6;z+=.25)if(W.turf(x,z)>.03)put(x,z,.15);const a=CELL,b=CELL*1.41421,S=SIDE;
  for(let j=0;j<S;j++)for(let i=0;i<S;i++){const k=j*S+i;let d=D[k];if(i)d=Math.min(d,D[k-1]+a);if(j){d=Math.min(d,D[k-S]+a);if(i)d=Math.min(d,D[k-S-1]+b);if(i<S-1)d=Math.min(d,D[k-S+1]+b)}D[k]=d}
  for(let j=S-1;j>=0;j--)for(let i=S-1;i>=0;i--){const k=j*S+i;let d=D[k];if(i<S-1)d=Math.min(d,D[k+1]+a);if(j<S-1){d=Math.min(d,D[k+S]+a);if(i<S-1)d=Math.min(d,D[k+S+1]+b);if(i)d=Math.min(d,D[k+S-1]+b)}D[k]=d}return D}
// расселить стада: косяк и верблюды внутри аула, табуны — в степи за крайними юртами, по кругу
function settle(W){const D=room(W),S=SIDE,r=rnd_(W.n*7+31),H=[],C=[],EDGE=new Float32Array(72);let edge=0;const sec=(x,z)=>(Math.floor(Math.atan2(x,z)/6.28318*72)+72)%72;
  for(let j=0;j<W.n*7;j+=7){const l=Math.hypot(W.f[j],W.f[j+1]),q=sec(W.f[j],W.f[j+1]);edge=Math.max(edge,l);for(const k of[-2,-1,0,1,2]){const i=(q+k+72)%72;EDGE[i]=Math.max(EDGE[i],l)}}
  for(let j=2;j<S-2;j++)for(let i=2;i<S-2;i++){const x=i*CELL-HALF,z=j*CELL-HALF,l=Math.hypot(x,z);if(l<3.2||l>40.5)continue;const s=W.ell(x,z),m=(D[j*S+i]-.12)/s;if(m>5)C.push([x,z,m,l,s,l>EDGE[sec(x,z)]+3*s])}
  // R0 — какого размера круг хотим; соседние стада не налезают друг на друга
  const best=(R0,ok,score)=>{let q=null,v=-1e9;for(const c of C){if(!ok(c))continue;const w=score(c);if(w>v&&H.every(h=>Math.hypot(h.x-c[0],h.z-c[1])>h.R*h.s+(Math.min(R0,c[2]-3)+4)*c[4])){v=w;q=c}}return q},
    add=(kind,c,R,n,o)=>H.push(herd(kind,c[0],c[1],Math.min(R,c[2]-3),c[4],n,(r()*1e9)|0,{big:W.grow,...o}));
  const inner=Math.min(edge+2.5,24);let c;
  // косяк — самая просторная поляна недалеко от дерева
  if(c=best(17,c=>c[3]<inner&&c[2]>10,c=>Math.min(c[2],20)-c[3]*.62))add('horse',c,17,Math.max(5,Math.min(9,c[2]*.48|0)),{foals:.6,near:1});
  if(c=best(13,c=>c[3]<inner&&c[2]>9,c=>Math.min(c[2],16)-c[3]*.55))add('camel',c,13,Math.max(3,Math.min(6,c[2]*.36|0)),{near:1});
  for(let k=0;k<(W.n<40?0:4);k++)if(c=best(11,c=>c[3]<inner&&c[2]>8.5,c=>Math.min(c[2],13)-c[3]*.35-r()*2))add(k===1?'camel':'horse',c,11,k===1?3:4,{foals:.5,near:1});
  // степь вокруг
  const N=W.n<40?2:W.own?4:8;for(let k=0;k<N;k++){const a=k/N*6.28318+.5+r()*.3,cam=k%3===1;if(c=best(cam?26:32,c=>c[5]&&c[2]>22&&Math.abs(veer_(Math.atan2(c[0],c[1])-a))<.42,c=>-c[3]*3+Math.min(c[2],40)*.12))add(cam?'camel':'horse',c,cam?26:32,cam?7:13,{foals:.45})}
  return H}
