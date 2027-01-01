// распаковка сеток, скелетов и движений
const un=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),i16=s=>new Int16Array(un(s).buffer),u16=s=>new Uint16Array(un(s).buffer),NB=27,NC=10,BONES=NB+NC*2,PAR0=144,COLS=160,ROWS=40;
// точка: место, развёртка, нормаль, кости, веса, вещество — 36 байт
function mesh_(m,P_,N_){const n=m.n,P=i16(P_||m.P),U=u16(m.U),N=un(N_||m.N),B=un(m.B),W=un(m.W),E=un(m.E),b=new ArrayBuffer(n*36),f=new Float32Array(b),u=new Uint8Array(b);
  for(let i=0;i<n;i++){const o=i*9,q=i*36;for(let c=0;c<3;c++){f[o+c]=P[c*n+i]/8000;u[q+20+c]=N[c*n+i]}f[o+3]=U[i]/65535;f[o+4]=U[n+i]/65535;for(let c=0;c<4;c++){u[q+24+c]=B[c*n+i];u[q+28+c]=W[c*n+i];u[q+32+c]=E[c*n+i]}}return{b:u,I:u16(m.I),n}}
// сдвиги лица: моргнуть, улыбнуться, заговорить
function face_(m){const n=m.n,a=[un(m.bl),un(m.sm),un(m.tk)],u=new Uint8Array(n*12);for(let i=0;i<n;i++)for(let k=0;k<3;k++)for(let c=0;c<3;c++)u[i*12+k*4+c]=a[k][c*n+i];return u}
const MUTE=new Set([9,10,11,16,17,18,22,26]); // пальцы и носки в записях не двигались
function clip_(c){const n=c.n,q=i16(c.Q),K=[];for(let i=0;i<NB;i++)if(!MUTE.has(i))K.push(i);const Q=new Float32Array(n*NB*4),R=new Float32Array(n*3),k=K.length;for(let i=0;i<NB;i++)for(let f=0;f<n;f++)Q[(f*NB+i)*4+3]=1;
  K.forEach((i,j)=>{for(let f=0;f<n;f++){const o=(f*NB+i)*4;let s=1;for(let a=0;a<3;a++){const v=q[(f*3+a)*k+j]/32767;Q[o+a]=v;s-=v*v}Q[o+3]=Math.sqrt(Math.max(0,s))}});for(let i=0;i<n*3;i++)R[i]=c.R[i]/1000;return{n,T:c.T,d:c.d,v:c.d/c.T,Q,R,h:c.h}}
