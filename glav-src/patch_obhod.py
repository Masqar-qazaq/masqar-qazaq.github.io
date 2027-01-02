# люди обходят коня и гостя сами; дрон и пеший не проходят сквозь кору (просьба Арсена 02.01.2027: «можно прям вовнутрь дерева зайти… люди коня не могут обойти»)
# сами функции — в jol-src/page.js (girth, offBark, barriers, wayround, behind_), здесь вызовы. python3 patch_obhod.py было.html стало.html. Второй раз не применять
import sys
p,o=sys.argv[1:3];s=open(p,encoding='utf8').read()
if 'T.bark=a' in s:sys.exit('уже применено: '+p)
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
# форма ствола: модель уже посчитана, запоминаем её до первого шага гостя
put("{const[a,b]=bole(T);load('bole',a);","{const[a,b]=bole(T);T.bark=a;T.girth=null;load('bole',a);")
# полёт: у земли стенка по коре, выше прежняя
put("d=Math.hypot(X_,Z_)||.001,m=1.16-.078*Math.min(5,y)+.42*Math.exp(-y/.40);if(d<m){x=a+X_/d*m;z=b+Z_/d*m}}",
    "d=Math.hypot(X_,Z_)||.001,m=1.16-.078*Math.min(5,y)+.42*Math.exp(-y/.40);if(d<m){x=a+X_/d*m;z=b+Z_/d*m}if(T&&y<2.2)[x,z]=offBark(x,z,Math.max(1,Math.floor(y*10)),.14)}")
# конь стоит или гость стоит: новая дорога сразу идёт мимо
put("function detours(a,b,g){const L=[];","function detours(a,b,g){const L=[];for(const q of bars_)if(!q.go){const k=q.B>1?[.95,0,-.85]:[0];for(const l of k){const[x,z]=glob_(q,l,0),r=q.W*q.s;if(far2(...a,x,z)>r+g&&far2(...b,x,z)>r+g)L.push([x,z,r])}}")
# идёт по дороге: впереди конь — сворачивает заранее; обойти негде — стоит и смотрит, потом идёт по другим делам
put("while(d<.30*p.s&&i<n-1){i++;x=P[i*2]-p.x;z=P[i*2+1]-p.z;d=Math.sqrt(x*x+z*z)}p.i=i;",
    "const past=()=>p.gd>0&&d<3.2*p.s&&(P[i*2+2]-P[i*2])*x+(P[i*2+3]-P[i*2+1])*z<0&&sight_(p,P[i*2+2],P[i*2+3]);while(i<n-1&&(d<.30*p.s||past())){i++;x=P[i*2]-p.x;z=P[i*2+1]-p.z;d=Math.sqrt(x*x+z*z)}p.i=i;if(p.gd>0&&(p.gd-=dt)<=0){p.gk=-1;p.gt=null}\n"
    "  const W=bars_.length?wayround(p,P,i,n):null;if(W===0){p.v*=Math.exp(-dt*8);p.a+=veer(Math.atan2(p.gb.x-p.x,p.gb.z-p.z)-p.a)*(1-Math.exp(-dt*3));if((p.tup=(p.tup||0)+dt)>1.2+p.q*1.6){p.tup=0;p.P=null;p.wait=.05}return}p.tup=0;\n"
    "  // обошёл, а между ним и его дорогой юрта: дальше новой дорогой, с того места, где стоит\n"
    "  if(!W&&p.gd>0&&!sight_(p,P[i*2],P[i*2+1])&&!(p.B>=0&&i>=n-2)){if(crew.plans<3){crew.plans++;const e=p.B>=0?porch(p.B,1.34):[P[n*2-2],P[n*2-1]],N=byway([p.x,p.z],e,p.s);p.gd=0;if(N){if(p.B>=0)N.push(...porch(p.B,1.10),...porch(p.B,.45));p.P=N;p.i=1}else{p.P=null;p.wait=.1}}return}")
put("  const t=veer(Math.atan2(x,z)-p.a);p.a+=t*(1-Math.exp(-dt*(p.v0>2?9:6)));const goal=p.v0*","  if(W){x=W[0]-p.x;z=W[1]-p.z;d=Math.sqrt(x*x+z*z)||1e-4;p.off=Math.max(p.off||0,.8)}\n  const t=veer(Math.atan2(x,z)-p.a);p.a+=t*(1-Math.exp(-dt*(p.v0>2||W?9:6)));const goal=p.v0*")
# шагает, а с места не сходит (прижало к стене или к другому): через две с половиной секунды бросает эту дорогу и идёт другой. Было и раньше: человек топтался у стены до 18 секунд
put("const m=Math.min(d,p.v*p.s*dt);p.x+=x/d*m;p.z+=z/d*m}","const m=Math.min(d,p.v*p.s*dt);p.x+=x/d*m;p.z+=z/d*m;if((W||p.gd>0)&&p.i>2&&!(p.B>=0&&p.i>=n-3))unwall_(p);if((p.kt=(p.kt||0)+dt)>1.25){p.kn=p.v>.3&&Math.hypot(p.x-(p.kx??9),p.z-(p.kz??9))<.25*p.s?(p.kn||0)+1:0;p.kx=p.x;p.kz=p.z;p.kt=0;if(p.kn>1){p.kn=0;p.P=p.gt=null;p.wait=.05+crew.rnd()*.3;p.thru=2}}}")
# дети за старшим
put("if(p.ox_||p.oz_){const k=Math.exp(-dt*.7);p.ox_*=k;p.oz_*=k}p.x=x+(p.ox_||0);p.z=z+(p.oz_||0);","if(p.ox_||p.oz_){const k=Math.exp(-dt*.7);p.ox_*=k;p.oz_*=k}if(p.gd>0&&(p.gd-=dt)<=0){p.gk=-1;p.gt=null}if(!(bars_.length&&p.up>=1&&behind_(p,x,z,p.x,p.z,dt))){p.x=x+(p.ox_||0);p.z=z+(p.oz_||0)}if(p.gd>0||Math.abs(p.ox_||0)+Math.abs(p.oz_||0)>.12*p.s){const X=p.x,Z=p.z;unwall_(p);p.ox_=(p.ox_||0)+p.x-X;p.oz_=(p.oz_||0)+p.z-Z}")
# у коня встречным тесно: дольше полсекунды не толкаются
put("if(a.jam>1.3){a.jam=0;a.thru=1.6}","if(a.jam>(a.gd>0?.5:1.3)){a.jam=0;a.thru=1.6}")
put("if(c.t-c.at>.4)lookout();","if(c.t-c.at>.4)lookout();barriers();")
open(o,'w',encoding='utf8').write(s);print('обходят коня:',p)
