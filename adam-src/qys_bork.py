# переделать зимние шапки в готовом adam.json, не трогая остального: python3 qys_bork.py
import json,gzip,sys
sys.argv=['x'];from vyvoz_ad import *
from shashy import crown
J=json.load(open('/home/claude/adam/adam.json'))
for n,f in dict(tymaq=lambda l:tymaq('er',l),tymaq_ul=lambda l:tymaq('ul',l,cards=90,shells=6),borik_qyz=lambda l:borik('qyz',l,cards=100,shells=6),taqiya_qyz=lambda l:taqiya('qyz',l,grow=.0075),shash_qyz=lambda l:crown('qyz',l)).items():
    J['hat'][n]=[hat(f(l)) for l in(0,1)];q=json.dumps(J['hat'][n],separators=(',',':'));print(n,len(q)//1024,'КБ, сжатый',len(gzip.compress(q.encode()))//1024)
s=json.dumps(J,separators=(',',':'));open('/home/claude/adam/adam.json','w').write(s);print('adam.json',len(s)//1024,'КБ')
