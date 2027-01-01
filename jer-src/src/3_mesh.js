// трава — узкие карточки, на каждой нарисован пучок былинок (4_atlas.js). aB — место в кустике, высота 0..1, край; aC — куда клонится, рост, какая
// n карточек, k коленцев, R — насколько кустик шире своей ячейки, c0..c1 — какие рисунки брать
function sward(n,k,R,sd,c0,c1){const r=rnd_(sd),V=[],I=[];for(let b=0;b<n;b++){const q=Math.sqrt((b+.5)/n)*R,a=b*2.39996+r()*.9,x=Math.sin(a)*q,z=Math.cos(a)*q,la=a+(r()-.5)*2.8,ln=.06+.40*r()*r()+.16*q/R,h=(.62+.38*r())*(1.06-.22*q/R),s=(c0+(r()*(c1-c0+1)|0)+.02+.96*r()),o=V.length/8;
    for(let j=0;j<=k;j++)for(const e of[-1,1])V.push(x,z,j/k,e,Math.sin(la)*ln,Math.cos(la)*ln,h,s);
    for(let j=0;j<k;j++){const p=o+j*2;I.push(p,p+1,p+2,p+1,p+3,p+2)}}
  return{V:new Float32Array(V),I:new Uint16Array(I)}}
// куст: n карточек веером из одного корня; размеры — в долях роста
function star(n,k,ln,sd){const r=rnd_(sd),V=[],I=[];for(let b=0;b<n;b++){const a=b*6.2831853/n+r()*.6,L=ln*(.6+.8*r()),h=.82+.18*r(),o=V.length/8;for(let j=0;j<=k;j++)for(const e of[-1,1])V.push(Math.sin(a)*.10,Math.cos(a)*.10,j/k,e,Math.sin(a)*L,Math.cos(a)*L,h,(b+.5)/n);for(let j=0;j<k;j++){const p=o+j*2;I.push(p,p+1,p+2,p+1,p+3,p+2)}}return{V:new Float32Array(V),I:new Uint16Array(I)}}
