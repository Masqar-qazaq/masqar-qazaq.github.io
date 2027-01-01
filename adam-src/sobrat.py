# собрать adam.js из частей: python3 sobrat.py
import glob,json,gzip
D='/home/claude/adam/';j=open(D+'adam.json').read()
s="// люди аула. Тела и кожа — MakeHuman (CC0), движения — mocap.cs.cmu.edu (созданы при поддержке NSF EIA-0196217). Исходники — adam-src\n(()=>{\n"+''.join(open(p,encoding='utf8').read() for p in sorted(glob.glob(D+'js/[0-9]*_*.js')))+"setup("+j+");api.more=more;globalThis.ADAM=api;for(const q of globalThis.ADAMQ||[])more(q)})();\n"
open(D+'adam.js','w',encoding='utf8').write(s);print('adam.js',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ')
