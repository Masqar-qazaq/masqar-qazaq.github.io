# жер: трава былинками, земля, тени. Меняет обе страницы; второй раз не применять
import sys,re,hashlib
a,b=sys.argv[1:3];s=open(a,encoding='utf8').read();assert 'jerGot' not in s,'уже на месте'
up='' if 'name:"main"' in s else ''
def rep(o,n,k=1):
    global s
    assert s.count(o)==k,(s.count(o),o[:90]);s=s.replace(o,n)
pre='../' if "'../mal.js?v=" in s else ''
num=hashlib.sha256(open('/home/claude/jer/jer.js','rb').read()).hexdigest()[:8]
# 1. холст света юрт нужен и траве
rep('footMap=B_;for(const[n,e,Q]of','footMap=B_;litMap=A;for(const[n,e,Q]of')
# 2. сам набор и кадр
JS=open('/home/claude/jer/page.js',encoding='utf8').read().replace('@PRE@',pre).replace('@NUM@',num)
rep('/* ---------- пальцы и мышь ---------- */',JS+'\n/* ---------- пальцы и мышь ---------- */')
# 3. трава: новая, пока её нет — прежняя
rep('function grass(tm,dim,now){if(!GT.tuft||!GT.foot||!sods)return;','function grass(tm,dim,now){if(!GT.tuft||!GT.foot||!sods||sward(tm,dim,now))return;')
# 3б. земля в небе страницы
rep('p=P.sky;gl.useProgram(p.p);gl.depthMask(false);','const Js=!dive?.on&&crew?.of===aul&&jer()?.sky(SH.sky);p=Js||P.sky;gl.useProgram(p.p);if(Js)jerKit.bind(p,(T?soft01(grow):1)*(dim?.45:1),flick(now));gl.depthMask(false);')
rep("afar('huts',aul.n);spills('near',aul.m);shades();","jerShade();afar('huts',aul.n);spills('near',aul.m);shades();")
# 4. потеря видеопамяти
rep('tiriKit?.reset();for(const k in GT)','tiriKit?.reset();jerKit?.reset();for(const k in GT)')
rep('globalThis.masqar={','globalThis.masqar={get jer(){return jerKit},')
open(b,'w',encoding='utf8').write(s);print('правка на месте',b)
