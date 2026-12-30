// распаковка игроков: сетка, часть тела и вещество, веса костей
const un=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
function mesh_(m){const n=m.n,P=new Int16Array(un(m.P).buffer),E=un(m.E),B=un(m.B),W=un(m.W),I=new Uint16Array(un(m.I).buffer),S=28,b=new ArrayBuffer(n*S),f=new Float32Array(b),u=new Uint8Array(b),N=new Float32Array(n*3),key=new Map,own=new Int32Array(n);
  for(let i=0;i<n;i++){for(let c=0;c<3;c++)f[i*7+c]=P[c*n+i]/8000;u[i*S+16]=E[i];u[i*S+17]=0;u[i*S+18]=E[n+i];for(let c=0;c<4;c++){u[i*S+20+c]=B[c*n+i];u[i*S+24+c]=W[c*n+i]}const k=P[i]+','+P[n+i]+','+P[2*n+i]+','+(E[i]>>4===4?E[i]:E[i]&15);if(!key.has(k))key.set(k,i);own[i]=key.get(k)}
  for(let t=0;t<I.length;t+=3){const v=[I[t],I[t+1],I[t+2]],p=v.map(i=>[f[i*7],f[i*7+1],f[i*7+2]]),a=[0,1,2].map(c=>p[1][c]-p[0][c]),q=[0,1,2].map(c=>p[2][c]-p[0][c]),x=[a[1]*q[2]-a[2]*q[1],a[2]*q[0]-a[0]*q[2],a[0]*q[1]-a[1]*q[0]];for(const i of v)for(let c=0;c<3;c++)N[own[i]*3+c]+=x[c]}
  for(let i=0;i<n;i++){const o=own[i]*3,l=Math.hypot(N[o],N[o+1],N[o+2])||1;for(let c=0;c<3;c++)u[i*S+12+c]=Math.round((N[o+c]/l+1)*127.5)}return{b:u,I,n}}
