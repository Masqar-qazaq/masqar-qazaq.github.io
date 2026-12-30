# собрать uy.js из частей: python3 sobrat.py [куда]
import sys,json,re
D='/home/claude/uy/src/';out=sys.argv[1] if len(sys.argv)>1 else '/home/claude/uy/uy.js'
import glob
parts=[open(p,encoding='utf8').read() for p in sorted(glob.glob(D+'[0-9]*_*.js'))]
kisi=open('/home/claude/uy/kisi.json').read()
s="// юрта изнутри: убранство, люди и их занятия. Собирает /home/claude/uy/sobrat.py, править части в src\n(()=>{\nconst KISI="+kisi+";\n"+''.join(parts)+"globalThis.UY=UY})();\n"
open(out,'w',encoding='utf8').write(s);print('uy.js',len(s)//1024,'КБ')
