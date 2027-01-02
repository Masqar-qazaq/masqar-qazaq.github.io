# собрать mal.js из частей: python3 sobrat.py
import glob
D='/home/claude/mal_j/';d=open(D+'out/mal.json').read().strip();q=open(D+'out/it.json').read().strip();d=d[:-1]+','+q[1:];d=d[:-1]+',"mysyq2":'+open(D+'out/mysyq2.json').read().strip()+',"it2":'+open(D+'out/it2.json').read().strip()+'}';parts=[open(p,encoding='utf8').read() for p in sorted(glob.glob(D+'src/[0-9]*_*.js'))]
s="// лошади, верблюды, собаки и кошки у аула. Модели и шкуры лошадей, скелеты верблюда и собак и часть движений — из открытой игры 0 A.D. © Wildfire Games (http://www.wildfiregames.com/), лицензия CC BY-SA 3.0 (http://creativecommons.org/licenses/by-sa/3.0/); переделаны для этого сайта, переделки под той же лицензией. Исходники — mal-src\n(()=>{\n"+''.join(parts)+"setup("+d+");globalThis.MAL=api})();\n"
open(D+'mal.js','w',encoding='utf8').write(s);import gzip;print('mal.js',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ')
