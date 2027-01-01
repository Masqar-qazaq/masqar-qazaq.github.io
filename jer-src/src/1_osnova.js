// мелочи: сглаживание, случай, шум. Шум тот же, что у страницы (rug), только считает его процессор: по нему трава и земля знают одно и то же
const sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)},mix=(a,b,t)=>a+(b-a)*t,cl=x=>x<0?0:x>1?1:x;
const rnd_=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const h2=(x,y,k)=>{let h=Math.imul(x|0,374761393)^Math.imul(y|0,668265263)^Math.imul(k|0,1440662683);h=Math.imul(h^h>>>13,1274126177);h=Math.imul(h^h>>>15,0x2c1b3c6d);return((h^h>>>16)>>>0)/4294967296};
const LAT=(()=>{const r=rnd_(5);return Float32Array.from({length:1024},r)})();
const ns=(x,y)=>{x-=.0625;y-=.0625;const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*u*(u*(u*6-15)+10),b=v*v*v*(v*(v*6-15)+10),i0=i&31,i1=i+1&31,j0=(j&31)*32,j1=(j+1&31)*32;return(LAT[j0+i0]*(1-a)+LAT[j0+i1]*a)*(1-b)+(LAT[j1+i0]*(1-a)+LAT[j1+i1]*a)*b};
// что растёт на этом месте: влага, порода, мелкие пятна. Эта же функция есть в шейдере земли (SOIL_)
const jer_=(x,z,o)=>{o[0]=sm(.34,.66,ns(x*.42+3,z*.42+3)*.5+ns(x*1.7+9,z*1.7+9)*.3+ns(x*.11+5,z*.11+5)*.2);o[1]=ns(x*.85+17,z*.85+17)*.6+ns(x*3.3+2,z*3.3+2)*.4;o[2]=ns(x*6.1+4,z*6.1+4);return o};
// тот же шум, но сложенный по краям: n клеток на кусок
const LATN=(x,y,n)=>{const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*(3-2*u),b=v*v*(3-2*v),w=q=>(q%n+n)%n,g=(p,q)=>h2(w(p),w(q),n);return(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b};
