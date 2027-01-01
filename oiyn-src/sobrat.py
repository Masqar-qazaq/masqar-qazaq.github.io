# собрать oiyn.js из частей: python3 sobrat.py
import glob,gzip
D='/home/claude/oiyn/';d=open(D+'out/oiyn.json').read();parts=[open(p,encoding='utf8').read() for p in sorted(glob.glob(D+'src/[0-9]*_*.js'))]
s="// игры у аула: күрес на кошме, асық, ләңгі, тюльпаны. Тела людей — MakeHuman (CC0). Исходники — oiyn-src\n(()=>{\n"+''.join(parts)+"setup("+d+");globalThis.OIYN=api})();\n"
open(D+'oiyn.js','w',encoding='utf8').write(s);print('oiyn.js',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ')
import subprocess,sys
q=subprocess.run(['node','--check',D+'oiyn.js'],capture_output=True,text=True)
if q.returncode:print('ОШИБКА В КОДЕ',q.stderr[-700:]);sys.exit(1)
