# главный экран: ряд «Полетать, Пешком, Верхом» от края до края поля поиска, внизу, под ним одна строка подсказки; дерево стоит выше, знамёна и знак на стволе не закрыты;
# «Остановить движение» — значок паузы рядом с датой; высота берётся у самой страницы (просьба Арсена 02.01.2027: «3 надписи… немножко не по центру… приоритеты сам расставь»)
# python3 patch_glav.py было.html стало.html. Второй раз не применять
import sys
p,o=sys.argv[1:3];s=open(p,encoding='utf8').read()
if 'const ROW=48' in s:sys.exit('уже применено: '+p)
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
# --- вид
put(".pair{display:flex;flex-wrap:wrap;gap:8px}\n#when{flex:1 1 143px;max-width:230px;margin-left:auto;",
    ".pair{display:flex;flex-wrap:wrap;gap:8px}#mine,#absent{flex:1 1 auto}/* каждый ряд доходит до обоих краёв поля поиска */\n"
    "#moves{flex:none;width:44px;padding:0;display:grid;place-items:center;background:#16203ab8}#moves[hidden]{display:none}#moves .go,#moves.main .pau{display:none}#moves.main .go{display:inline}#moves.main{background:var(--felt);color:var(--deep)}\n"
    "#when{flex:2 1 143px;")
put("[dir=rtl] #when{margin:0 auto 0 0;text-align:right;","[dir=rtl] #when{text-align:right;")
put("min-height:44px;margin:-9px 0;padding:0 13px;background:#16203ab8}#folk b{","min-height:44px;margin:-4px 0;padding:0 13px;background:#16203ab8}.bar:has(+#lead>#folk:not([hidden])){align-items:end}#folk b{")
put("#whole,#yurt{position:absolute;z-index:1;right:16px;bottom:60px;background:#16203ae0;padding:0 16px}",
    "#whole,#yurt{position:absolute;z-index:1;right:16px;bottom:60px;background:#16203ae0;padding:0 16px;white-space:nowrap}#whole.mid,#yurt.mid,#enter.mid{left:50%;right:auto;transform:translateX(-50%)}")
put(" #top{padding:12px 0 0 16px;width:300px;gap:6px}"," #top{padding:12px 0 0 16px;width:300px;gap:6px;right:auto}") # по-арабски шапка вставала справа, под кнопки и карточку
put("#hint:not(:empty)::before{","@media(max-width:639px){#hint{font-size:16px}}\n#hint:not(:empty)::before{")
a=s.index("#roam{position:absolute;z-index:1;right:16px;bottom:76px;display:flex;gap:8px}");z=s.index(".shot #roam,.asks #roam",a)
s=s[:a]+'''#roam{position:absolute;z-index:1;right:16px;bottom:76px;display:grid;grid-template-columns:repeat(3,minmax(max-content,1fr));gap:8px}#roam[hidden]{display:none}
#roam button{display:flex;align-items:center;justify-content:center;gap:8px;background:#16203ae0;padding:0 14px 0 12px;white-space:nowrap}#onfoot svg{margin:0 -3px}
/* на телефоне ряд стоит ровно под полем поиска; у открытого человека остаются одни значки */
#roam.full{left:16px;right:16px;max-width:528px;margin:0 auto}#roam.full button{min-height:48px;padding:0 6px;gap:7px}
@media(max-width:374px){#roam.full button{font-size:16px;gap:5px;padding:0 4px}#roam.full svg{width:21px;height:21px}}@media(max-width:339px){#roam.full{gap:6px}#roam.full button{font-size:15px;gap:4px;padding:0 3px}}
#roam.slim{gap:0;grid-template-columns:repeat(3,46px);border-radius:6px;background:#16203ae0}#roam.slim button{padding:0;background:none}#roam.slim span{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}#roam.slim #onfoot svg{margin:0}
'''+s[z:]
# --- разметка: пауза и пуск
put('<button id="moves" hidden>Қозғалысты қосу</button>','<button id="moves" hidden><svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" aria-hidden="true"><path class="pau" d="M7.200 5.500h3.200v13H7.200zM13.600 5.500h3.200v13h-3.200z"/><path class="go" d="M8 5.200l10.500 6.800L8 18.800z"/></svg></button>')
put("$('moves').textContent=$('still').textContent=calm?L.moveOn:L.moveOff;for(const e of","stillWord();for(const e of")
put("b.hidden=!quiet.matches&&!calm;b.textContent=$('still').textContent=calm?L.moveOn:L.moveOff;rouse();","b.hidden=!quiet.matches&&!calm;stillWord();rouse();")
put("$('moves').onclick=()=>{mem.set({move:calm?1:0});motion(calm)};","function stillWord(){const s=calm?L.moveOn:L.moveOff,b=$('moves');$('still').textContent=b.title=s;b.setAttribute('aria-label',s)} // на главном экране значок, словами — в панели под датой\n$('moves').onclick=()=>{mem.set({move:calm?1:0});motion(calm)};")
# --- подсказка в одну строку
import re
NEW={'kk':'Әр жарық, әр киіз үй — бір адам. Түртіп көріңіз.','ru':'Огонёк и юрта — это человек. Коснитесь любого.','en':'Every light and yurt is a person. Tap any of them.',
     'de':'Jedes Licht, jede Jurte ist ein Mensch. Einfach antippen.','tr':'Her ışık, her çadır bir insandır. Birine dokunun.','ar':'كل ضوء وكل خيمة إنسان. المس أيًّا منها.'}
old=re.findall(r"\btouch:'([^']*)'",s);assert len(old)==6,len(old)
for k,a in zip(('kk','ru','en','de','tr','ar'),old):
    assert {'kk':'адам','ru':'человек','en':'person','de':'Mensch','tr':'insand','ar':'إنسان'}[k] in a,a
    put("touch:'"+a+"'","touch:'"+NEW[k]+"'")
# --- размеры: с иконки айфон называет высоту вместе с полоской часов (на 62 больше), и картинка выходила сплющенной, а ряд кнопок уезжал вверх
put("function size(){w=innerWidth;h=innerHeight;","function size(){w=B.clientWidth||innerWidth;h=B.clientHeight||innerHeight;")
put("addEventListener('resize',()=>{size()});","addEventListener('resize',()=>{size()});if(window.ResizeObserver)new ResizeObserver(()=>{if(B.clientWidth&&B.clientHeight&&(B.clientWidth!==w||B.clientHeight!==h))size()}).observe(B);")
# --- где что стоит
put("function free(){if(fly)return{l:0,t:58,r:w,b:h-24};",'''// низ главного экрана на телефоне: строка подсказки, над ней ряд из трёх кнопок высотой ROW, дерево начинается выше
const ROW=48,sole=()=>{const t=$('hint').getBoundingClientRect();return t.height&&$('hint').textContent?h-t.top+10:47};
function free(){if(fly)return{l:0,t:58,r:w,b:h-24};''')
put("o=$('own'),r={l:0,t:t+10,r:w,b:h-(B.classList.contains('shot')?78:46)},wide=broad.matches;","o=$('own'),wide=broad.matches,r={l:0,t:t+10,r:w,b:B.classList.contains('shot')?h-78:wide||B.classList.contains('has')?h-46:Math.min(h-46,Math.max(h-sole()-ROW-8,t+250))};")
a=s.index("function offer(){const r=free();");z=s.index("// к юрте открытого человека",a)
s=s[:a]+'''function offer(){const r=free(),big=broad.matches,has=B.classList.contains('has'),t=$('hint').getBoundingClientRect(),b=$('roam'),W=$('whole'),Y=$('yurt'),c=$('enter');
  W.hidden=!touched||!T;Y.hidden=touched||!gl||sel<0||!(aul?.of[sel]>=0);b.hidden=!T||!gl;
  // full — телефон, главный экран: ряд во всю ширину; slim — открыт человек или узкий экран лёг набок: значки, слева от них «Показать юрту»
  const full=!has&&!big,side=w-r.r+(w>=900&&r.r===w?32:16),low=full?sole():Math.max(h-r.b+12,t.height&&$('hint').textContent?h-t.top+12:0),k=W.hidden?Y:W,set=(e,y,x)=>{e.classList.toggle('mid',full);e.style.bottom=y+'px';e.style.right=full?'':x+'px'};
  b.className=full?'full':w<900&&(has||w<760)?'slim':'';b.style.bottom=low+'px';b.style.right=full?'':side+'px';
  let up=low+(full?ROW:b.offsetHeight||44)+8;if(!k.hidden){const q=$('top').getBoundingClientRect(),x=side+(b.offsetWidth?b.offsetWidth+8:0),on=!full&&w-x-k.offsetWidth>=(q.bottom>h-up?q.right+8:16);set(k,on?low+((b.offsetHeight||44)-k.offsetHeight)/2:up,on?x:side);if(!on)up+=52}set(c,up,side)}
'''+s[z:]
# имена предков не заходят под ряд кнопок
put("const r=free(),L0=seven?path.slice(-8):path,list=[];r.t=Math.max(r.t,$('top').getBoundingClientRect().bottom+8);","const r=free(),L0=seven?path.slice(-8):path,list=[];r.t=Math.max(r.t,$('top').getBoundingClientRect().bottom+8);if(gl&&w<900&&!B.classList.contains('shot'))r.b-=56;")
put("if(!T||grow<1)return;const r=free(),box=[];","if(!T||grow<1)return;const r=free(),box=[];if(sel<0&&!fly&&!broad.matches&&!$('whole').hidden)r.b-=52;")
open(o,'w',encoding='utf8').write(s);print('главный экран выровнен:',p)
