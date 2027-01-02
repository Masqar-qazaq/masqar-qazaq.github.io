# юрты больше не слипаются: между любыми двумя проходят человек и конь, дверь смотрит в проход (просьба Арсена 02.01.2027: «А вот здесь вот правда дома слиплись или мне кажется?»)
# python3 patch_aul.py было.html стало.html. Второй раз не применять
import sys
p,o=sys.argv[1:3];s=open(p,encoding='utf8').read()
if 'function apart(' in s:sys.exit('уже применено: '+p)
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# дверь: угол, который выбрала apart; у первых юрт прежний, он такой же, как на экране с паролем
put("out.forEach(([x,z,r,i,g,d],k)=>{const o=k*7;f[o]=x;f[o+1]=z;f[o+2]=r;f[o+3]=SUN+Math.PI+((g<0?k*.618%1:rnd())-.5)*.7;",
    "out.forEach(([x,z,r,i,g,d,y],k)=>{const o=k*7;f[o]=x;f[o+1]=z;f[o+2]=r;f[o+3]=SUN+Math.PI+(y??((g<0?k*.618%1:rnd())-.5)*.7);")
put("function village(t){\n",'''// юрты не слипаются: просвет между любыми двумя не меньше GAP поперечника (1,7 метра, пройдёт и конь), вдоль дверей ещё на ESIK шире.
// Каждая остаётся в кругу своего поколения; первые n0 юрт у ствола не сдвигаем
const GAP=.29,ESIK=.10;
function apart(out,ring,n0){const n=out.length,c=.5,G=new Map,P=[],sx=Math.sin(SUN),sz=Math.cos(SUN),key=(x,z)=>x*8192+z;
  out.forEach((o,i)=>{const k=key(Math.floor(o[0]/c),Math.floor(o[1]/c)),l=G.get(k);l?l.push(i):G.set(k,[i])});
  // пары соседей находим один раз, меньшую юрту приписываем большей
  for(let i=0;i<n;i++){const a=out[i],m=Math.ceil(4*a[2]/c),X=Math.floor(a[0]/c),Z=Math.floor(a[1]/c);for(let u=X-m;u<=X+m;u++)for(let v=Z-m;v<=Z+m;v++)for(const j of G.get(key(u,v))||[]){const b=out[j];if(b[2]>a[2]||b[2]===a[2]&&j<=i||i<n0&&j<n0)continue;const x=b[0]-a[0],z=b[1]-a[1],R=(a[2]+b[2])*2;if(x*x+z*z<R*R)P.push(i,j)}}
  for(let q=0,bad=1;bad&&q<60;q++){bad=0;for(let k=0;k<P.length;k+=2){const i=P[k],j=P[k+1],a=out[i],b=out[j],w=a[2]+b[2],far=w*(1.05+GAP+ESIK);let x=b[0]-a[0],z=b[1]-a[1];const q2=x*x+z*z;if(q2>=far*far)continue;
      const d=Math.sqrt(q2)||1e-3,e=(x*sx+z*sz)/d,D=w*(1.05+GAP+ESIK*e*e);if(d>=D)continue;if(D-d>.02*w)bad++;const m=(D-d)/d*(i<n0||j<n0?1:.5);x*=m;z*=m;if(j>=n0){b[0]+=x;b[1]+=z}if(i>=n0){a[0]-=x;a[1]-=z}}
    for(let i=n0;i<n;i++){const o=out[i],[lo,hi]=ring[i],r=Math.sqrt(o[0]*o[0]+o[1]*o[1]),k=r<lo?lo/r:r>hi?hi/r:1;if(k!==1){o[0]*=k;o[1]*=k}}}
  // дверь по-прежнему на восход, но смотрит в проход, а не в стену соседа
  const by=out.map(()=>[]);for(let k=0;k<P.length;k+=2){by[P[k]].push(P[k+1]);by[P[k+1]].push(P[k])}
  for(let i=n0;i<n;i++){const o=out[i],clear=y=>{const s=-Math.sin(SUN+y),t=-Math.cos(SUN+y);let m=9;for(const j of by[i]){const b=out[j],x=(b[0]-o[0])/o[2],z=(b[1]-o[1])/o[2],l=x*s+z*t,e=Math.abs(x*t-z*s),q=b[2]/o[2]*1.05;if(l>0&&e<q+.17)m=Math.min(m,l-Math.sqrt(Math.max(0,q*q-e*e*.8)))}return m};
    let y=o[6],v=clear(y);for(const k of[.14,-.14,.28,-.28,.42,-.42,.56,-.56]){if(v>1.9)break;const u=clear(k);if(u>v+.05){v=u;y=k}}o[6]=y}}
function village(t){
''')
put("who=[],st=[0],out=[],of=new Int32Array(t.n).fill(-1),rnd=seed(t.n+7);let c=0;","who=[],st=[0],out=[],ring=[],of=new Int32Array(t.n).fill(-1),rnd=seed(t.n+7);let c=0,n0=0;")
# сама расстановка: сначала подбираем размер, считая одни круги, и только потом ставим юрты — так быстрее прежнего
a=s.index("  else for(let q=1.15;;q*=.96){\n");z=s.index("    if(r<32||q<.4)break}\n",a);was=s[a:z]
for k in('const gens=[];for(const i of who)','// стороны арысов','let turn=0,best=-1e9','cell=w*1.24','th=n*cell*.9','lay=Math.max(1,Math.min(n','free.forEach('):assert k in was,k
side=was[was.index('    const gens=[];' if '    const gens=[];' in was else 'const gens=[];'):was.index('    let r=3.9;')].replace('    out.length=0;','')
s=s[:a]+'  else{\n    '+side.strip()+'''
    const by=gens.map(G=>{const b=S.map(()=>[]);b.free=[];for(const i of G){const k=S.findIndex(s=>s.a===R[i][2]);(k<0?b.free:b[k]).push(i)}return b});
    // подбираем размер юрт, чтобы аул уместился в круг 32, и тогда ставим
    for(let q=1.15,go=0;;q*=go?1:.96){let r=3.9;gens.forEach((G,g)=>{const w=(WIDE[g]||WIDE.at(-1))*(g>FIRM?q:1),cell=w*1.32;
        if(g<RINGS.length){if(go)G.forEach((i,k)=>{put(i,core(g,k,G.length),r,w,-1);n0=ring.push(0)});r+=w*.55+.62;return}
        let n=1;S.forEach((s,k)=>{n=Math.max(n,Math.ceil(by[g][k].length*cell/((s.w-.07)*(r+n*cell*.45))))});const th=n*cell*.9;
        if(go){S.forEach((s,k)=>{const L=by[g][k],m=L.length;if(!m)return;
            // рядов столько, чтобы самые близкие соседи стояли как можно дальше; где просторно, стоят вольнее
            let lay=1,far=0;for(let y=1;y<=n;y++){const e=th/y,c=(s.w-.07)*(r+e/2)/Math.ceil(m/y),v=y<2?c:Math.min(c,Math.hypot(c/2,e),2*e);if(v>far){far=v;lay=y}}const cols=Math.ceil(m/lay),loose=Math.max(.05,Math.min(.55,1-w*(1.05+GAP)/far));
            L.forEach((i,j)=>{const y=j%lay,x=j/lay|0;put(i,s.c+((x+.5+(lay>1?(y&1?.25:-.25):0)+(rnd()-.5)*loose)/cols-.5)*(s.w-.07),r+(y+.5+(rnd()-.5)*loose)/lay*th,w);ring.push([r+w*.45,r+th-w*.45])})});
          by[g].free.forEach((i,k)=>{put(i,S[k%S.length].c+S[k%S.length].w/2,r+th/2,w);ring.push([r,r+th])})}
        r+=th+.16+w*.35});
      if(go)break;if(r<32||q<.34)go=1}
    for(const o of out)if(o[4]>=0)o[6]=(rnd()-.5)*.7;apart(out,ring,n0)}
'''+s[z+len("    if(r<32||q<.4)break}\n"):]
open(o,'w',encoding='utf8').write(s);print('юрты раздвинуты:',p)
