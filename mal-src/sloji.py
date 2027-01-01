# сложить новые сетки (төбет, тазы, верблюд) в out/it2.json
import json
t=json.load(open('/home/claude/itter/it2.json'));t['camel']=json.load(open('/home/claude/tuie/tuie2.json'));json.dump(t,open('/home/claude/mal_a/out/it2.json','w'),separators=(',',':'))
