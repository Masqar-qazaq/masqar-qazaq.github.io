# поменять номер jer.js и кусок страницы (page.js) на страницах, где земля уже стоит
import sys,re,hashlib
a,b=sys.argv[1:3];s=open(a,encoding='utf8').read();assert s.count("const JERJS=")==1,'сначала patch_jer.py'
pre='../' if "'../mal.js?v=" in s else '';num=hashlib.sha256(open('/home/claude/jer/jer.js','rb').read()).hexdigest()[:8]
i=s.index('/* ---------- жер: трава, земля и тени');j=s.index('/* ---------- пальцы и мышь ---------- */')
s=s[:i]+open('/home/claude/jer/page.js',encoding='utf8').read().replace('@PRE@',pre).replace('@NUM@',num)+'\n'+s[j:]
open(b,'w',encoding='utf8').write(s);print('жер',num,b)
