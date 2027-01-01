# собрать jer.js: python3 sobrat.py
import glob,subprocess,sys
S=[open(f,encoding='utf8').read() if f.endswith('.js') else 'const ZHER=`'+open(f,encoding='utf8').read().strip().replace('`','')+'`;\n' for f in sorted(glob.glob('/home/claude/jer/src/*.*'))]
h='/* Жер: трава, земля и тени аула. Всё растёт и рисуется на самом телефоне, готовых картинок здесь нет. */\n'
o=h+"globalThis.JER=(()=>{'use strict';\n"+''.join(S)+"return api})();\n"
open('/home/claude/jer/jer.js','w',encoding='utf8').write(o)
r=subprocess.run(['node','--check','/home/claude/jer/jer.js'],capture_output=True,text=True)
print('ошибка' if r.returncode else 'собрано',len(o.encode())//1024,'КБ',r.stderr[:600]);sys.exit(r.returncode)
