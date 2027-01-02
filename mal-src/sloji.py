# сложить новые сетки (төбет, тазы, верблюд, лошадь) в out/it2.json
import json
t=json.load(open('/home/claude/itter/it2.json'));t['camel']=json.load(open('/home/claude/tuie/tuie2.json'));t['horse']=json.load(open('/home/claude/jylqy/jylqy2.json'));json.dump(t,open('/home/claude/mal_j/out/it2.json','w'),separators=(',',':'))
