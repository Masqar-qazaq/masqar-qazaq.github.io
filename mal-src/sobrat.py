# собрать mal.js из частей: python3 sobrat.py
import glob
D='/home/claude/mal/';d=open(D+'out/mal.json').read();parts=[open(p,encoding='utf8').read() for p in sorted(glob.glob(D+'src/[0-9]*_*.js'))]
s="// лошади и верблюды у аула. Модели, шкуры и часть движений — из открытой игры 0 A.D. © Wildfire Games (http://www.wildfiregames.com/), лицензия CC BY-SA 3.0 (http://creativecommons.org/licenses/by-sa/3.0/); переделаны для этого сайта, переделки под той же лицензией. Исходники — mal-src\n(()=>{\n"+''.join(parts)+"setup("+d+");globalThis.MAL=api})();\n"
open(D+'mal.js','w',encoding='utf8').write(s);import gzip;print('mal.js',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ')
