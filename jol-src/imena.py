# имена верхнего уровня из page.js, ride.js, kamera.js не должны совпасть с именами остальной страницы: вторая функция молча затирает первую
import re,sys,os
D=os.path.dirname(os.path.abspath(__file__));js='\n'.join(open(D+'/'+f,encoding='utf8').read() for f in('page.js','ride.js','kamera.js'))
n=set(re.findall(r'(?m)^(?:async )?function (\w+)\(',js))
for l in js.splitlines():
    if l.startswith(('let ','const ')):
        d=0;cur=''
        for c in l[l.index(' ')+1:]:
            if c in'([{':d+=1
            if c in')]}':d-=1
            if c==',' and d==0:n|=set(re.findall(r'^\s*(\w+)\s*(?:=(?!=)|$)',cur));cur=''
            else:cur+=c
        n|=set(re.findall(r'^\s*(\w+)\s*(?:=(?!=)|$)',cur))
bad=0
for f in sys.argv[1:]:
    s=open(f,encoding='utf8').read();i=s.index('/* ---------- пешком и верхом');j=s.index('/* ---------- внутри юрты:',i);s=s[:i]+s[j:]
    for x in sorted(n):
        if re.search(r'(?m)^(?:async )?(?:function |const |let |var )(?:[^\n]*?[,;}\s])?'+x+r'\s*(?:=(?!=)|\()',s) and re.search(r'(?:^|[,;}\s])(?:function |const |let |var )'+x+r'\b|(?m:^(?:const|let) [^\n]*,'+x+r'=)',s):print('СОВПАЛО',f,x);bad=1
print('имена блока:',len(n),'совпадений нет' if not bad else 'ЕСТЬ');sys.exit(bad)
