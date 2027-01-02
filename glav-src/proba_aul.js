// расстановка юрт прямо из страницы: node proba_aul.js страница.html дерево.json tana|masqar
const fs=require('fs'),{mera}=require('./aul_proba.js');const[,,P,D]=process.argv;
const s=fs.readFileSync(P,'utf8'),a=s.indexOf('const RINGS='),b=s.indexOf('// дальние юрты рисуем первыми');const t=JSON.parse(fs.readFileSync(D));
const seed=n=>{let a=n>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const V=new Function('seed','SUN','DYE','UP',s.slice(a,b)+';return village')(seed,2.2,Array.from({length:99},()=>[1,2,3]),1);
t.tags=t.tags.map(g=>({...g}));t.depth=Int32Array.from(t.depth);const q=process.hrtime.bigint(),A=V(t),ms=Number(process.hrtime.bigint()-q)/1e6;
const out=[];for(let i=0;i<A.n;i++)out.push([A.f[i*7],A.f[i*7+1],A.f[i*7+2],A.who[i],A.f[i*7+4],0,A.f[i*7+3]]);const M=mera(out);
// дверь: сколько метров до соседской стены там, куда она смотрит на самом деле
let n=0,z=0;const G=new Map;out.forEach((o,i)=>{const k=Math.floor(o[0]/1.7)*4096+Math.floor(o[1]/1.7);(G.get(k)??G.set(k,[]).get(k)).push(i)});
for(const o of out){const S=Math.sin(o[6]),C=Math.cos(o[6]);let m=99;for(let u=-1;u<2;u++)for(let v=-1;v<2;v++)for(const j of G.get((Math.floor(o[0]/1.7)+u)*4096+Math.floor(o[1]/1.7)+v)||[]){const b=out[j];if(b===o)continue;const x=b[0]-o[0],y=b[1]-o[1],l=x*S+y*C,e=Math.abs(x*C-y*S),R=b[2]*1.05;if(l>0&&e<R+.13*o[2])m=Math.min(m,(l-Math.sqrt(Math.max(0,R*R-e*e))-o[2])/o[2]*3)}if(m<1.5)z++;if(m<2.2)n++}
console.log(P.slice(-28),D.slice(5),ms.toFixed(0)+' мс',JSON.stringify(M),'дверь: меньше 1,5 м у',(100*z/out.length).toFixed(1)+'%, меньше 2,2 м у',(100*n/out.length).toFixed(1)+'%','радиус крайних',Math.min(...out.map(o=>o[2])).toFixed(3));
