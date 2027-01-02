# пешком и верхом (Арсен 02.01.2027): python3 patch_jol.py что куда
# страница уже с этим блоком — меняет сам блок на свежий page.js, остальное не трогает
import sys,re,os
src,dst=sys.argv[1:3];s=open(src,encoding='utf8').read();D=os.path.dirname(os.path.abspath(__file__))
page='\n'.join(open(D+'/'+f,encoding='utf8').read().rstrip('\n') for f in('page.js','ride.js','kamera.js'))+'\n'
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:100]);s=s.replace(a,b)
HEAD='/* ---------- пешком и верхом (просьба Арсена 02.01.2027) ---------- */'
ICON={'walk':'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="13.2" cy="3.900" r="1.900"/><path d="M12.800 8.300l-1.500 6.200 3 3.100.9 4.200M11.300 14.500l-1.400 3.600-3.200 3.300M12.800 8.300l-3.600 1.800-1.300 3.300M12.800 8.300l2.200 3.200 3 1.100"/></svg>',
 'ride':'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.500 21c.200-3.600 1.600-6 4.300-7.900-2 .900-3.400 1.900-4.700 1.800-1.400-.100-2.200-1.400-1.700-2.600 1.300-3.100 3.100-5.800 6.300-7.100L11 2.600l2.500 1.900c4.300 1.300 6.300 5.200 6.300 10 0 2.300-.400 4.400-1 6.500"/><path d="M10.500 8.300h.010"/></svg>'}
W=dict(
kk=dict(walk='Жаяу',ride='Атпен',getOn='Атқа міну',getOff='Аттан түсу',gait=['Аяң','Желіс','Шабыс'],saddle='Ат ертеліп жатыр…',walkHelp='Сол жақтағы шеңбер — жүру, оң жақтағысы — бұрылу. Айналаңызды көру үшін экранды саусақпен сырғытыңыз. Киіз үйге есігінен кіресіз.',walkKeys='W A S D — жүру, сол және оң көрсеткілер — бұрылу. Айналаңызды көру үшін тінтуірді басып жылжытыңыз. Киіз үйге есігінен кіресіз.',rideHelp='Сол жақтағы шеңберді жоғары итерсеңіз — аяң, желіс, шабыс. Оң жақтағысы — бұрылу. Киіз үйдің қасына тоқтап, аттан түсіп, ішіне кіресіз.',rideKeys='W — аяң, басып тұрсаңыз желіс пен шабыс, S — тоқтату, сол және оң көрсеткілер — бұрылу. Киіз үйдің қасына тоқтап, аттан түсіп, ішіне кіресіз.'),
ru=dict(walk='Пешком',ride='Верхом',getOn='Сесть верхом',getOff='Спешиться',gait=['Шаг','Рысь','Галоп'],saddle='Седлаем коня…',walkHelp='Левый круг — идти, правый — поворот. Чтобы осмотреться, ведите пальцем по экрану. В юрту входите прямо через дверь.',walkKeys='W A S D — идти, стрелки влево и вправо — поворот. Чтобы осмотреться, ведите мышью с нажатой кнопкой. В юрту входите прямо через дверь.',rideHelp='Левый круг вверх — шаг, рысь, галоп. Правый — поворот. У юрты остановитесь, спешьтесь и входите.',rideKeys='W — шаг, держите дольше — рысь и галоп, S — остановиться, стрелки влево и вправо — поворот. У юрты остановитесь, спешьтесь и входите.'),
en=dict(walk='Walk',ride='Ride',getOn='Mount',getOff='Dismount',gait=['Walk','Trot','Gallop'],saddle='Saddling the horse…',walkHelp='Left circle to walk, right circle to turn. Drag across the screen to look around. Walk through the door of a yurt to go inside.',walkKeys='W A S D to walk, left and right arrows to turn. Drag with the mouse to look around. Walk through the door of a yurt to go inside.',rideHelp='Push the left circle up to walk, trot and gallop. Right circle to turn. Stop by a yurt, dismount and go inside.',rideKeys='W to walk, hold it to trot and gallop, S to stop, left and right arrows to turn. Stop by a yurt, dismount and go inside.'),
de=dict(walk='Zu Fuß',ride='Zu Pferd',getOn='Aufsitzen',getOff='Absitzen',gait=['Schritt','Trab','Galopp'],saddle='Das Pferd wird gesattelt…',walkHelp='Linker Kreis: gehen. Rechter Kreis: drehen. Zum Umsehen über den Bildschirm wischen. In eine Jurte gehen Sie einfach durch die Tür.',walkKeys='W A S D: gehen, Pfeile links und rechts: drehen. Zum Umsehen mit der Maus ziehen. In eine Jurte gehen Sie einfach durch die Tür.',rideHelp='Linken Kreis nach oben: Schritt, Trab, Galopp. Rechter Kreis: lenken. Halten Sie an einer Jurte, sitzen Sie ab und gehen Sie hinein.',rideKeys='W: Schritt, länger halten: Trab und Galopp, S: anhalten, Pfeile links und rechts: lenken. Halten Sie an einer Jurte, sitzen Sie ab und gehen Sie hinein.'),
tr=dict(walk='Yürü',ride='Ata bin',getOn='Ata bin',getOff='Attan in',gait=['Adeta','Tırıs','Dörtnal'],saddle='At eyerleniyor…',walkHelp='Sol daire yürümek, sağ daire dönmek içindir. Etrafa bakmak için parmağınızı ekranda kaydırın. Bir çadıra kapısından girersiniz.',walkKeys='W A S D: yürüyüş, sol ve sağ oklar: dönüş. Etrafa bakmak için fareyle sürükleyin. Bir çadıra kapısından girersiniz.',rideHelp='Sol daireyi yukarı itin: adeta, tırıs, dörtnal. Sağ daire dönmek içindir. Bir çadırın yanında durun, attan inip içeri girin.',rideKeys='W: adeta, basılı tutun: tırıs ve dörtnal, S: durmak, sol ve sağ oklar: dönüş. Bir çadırın yanında durun, attan inip içeri girin.'),
ar=dict(walk='سيرًا',ride='على الخيل',getOn='اركب',getOff='ترجّل',gait=['مشي','خبب','عدو'],saddle='نُسرج الحصان…',walkHelp='الدائرة اليسرى للمشي، واليمنى للدوران. لتنظر حولك مرِّر إصبعك على الشاشة. ادخل أي خيمة من بابها.',walkKeys='W A S D للمشي، والسهمان الأيسر والأيمن للدوران. لتنظر حولك اسحب بالفأرة. ادخل أي خيمة من بابها.',rideHelp='ادفع الدائرة اليسرى إلى أعلى: مشي ثم خبب ثم عدو. واليمنى للدوران. قف عند خيمة وترجّل وادخلها.',rideKeys='W للمشي، واستمر بالضغط للخبب والعدو، وS للتوقف، والسهمان الأيسر والأيمن للدوران. قف عند خيمة وترجّل وادخلها.'))
if HEAD in s:
    i=s.index(HEAD);j=s.index('/* ---------- внутри юрты:',i);s=s[:i]+page.rstrip('\n')+'\n\n'+s[j:]
else:
    rep('/* ---------- внутри юрты: у каждой юрты открывается дверь',page.rstrip('\n')+'\n\n/* ---------- внутри юрты: у каждой юрты открывается дверь')
    # главный экран: вместо одной кнопки — ряд
    m=re.search(r'<button id="pilot" hidden>(<svg.*?</svg>)<span data-w="fly">([^<]*)</span></button>',s,re.S);assert m
    drone=m.group(1);s=s.replace(m.group(0),'<div id="roam" hidden><button id="pilot">'+drone+'<span data-w="fly">'+m.group(2)+'</span></button><button id="onfoot">'+ICON['walk']+'<span data-w="walk">Жаяу</span></button><!--ride--></div>')
    s=s.replace('#pilot{position:absolute;z-index:1;right:16px;bottom:76px;display:flex;align-items:center;gap:9px;background:#16203ae0;padding:0 16px 0 12px}','''#roam{position:absolute;z-index:1;right:16px;bottom:76px;display:flex;gap:8px}#roam[hidden]{display:none}
#roam button{display:flex;align-items:center;gap:8px;background:#16203ae0;padding:0 15px 0 11px;white-space:nowrap}
@media(max-width:420px){#roam{left:16px}#roam button{flex:1 1 auto;justify-content:center;padding:0 7px 0 5px;gap:6px}}@media(max-width:360px){#roam button{font-size:15px;gap:4px}#roam svg{width:20px;height:20px}}''')
    for c in'shot asks airs tunes tallies tales posts dives sprouts flies locks'.split():rep('.'+c+' #pilot','.'+c+' #roam')
    # в пути: слева время года, посередине — чем движемся, справа — вернуться
    rep('<button id="mez" hidden></button>\n  <button id="land" data-w="land">Қайту</button>','<div id="bar"><button id="mez" hidden></button><div id="ways" role="group"><button data-k="0" data-l="fly" aria-pressed="true">'+drone+'</button><button data-k="1" data-l="walk" aria-pressed="false">'+ICON['walk']+'</button><!--ride--></div><button id="land" data-w="land">Қайту</button></div>')
    rep('#mez{position:absolute;top:calc(14px + env(safe-area-inset-top));left:16px;padding-right:34px;','''#bar{position:absolute;top:calc(14px + env(safe-area-inset-top));left:16px;right:16px;display:flex;align-items:center;gap:8px;direction:ltr}
#ways{display:flex;margin:0 auto;border-radius:6px;background:#16203ae0;pointer-events:auto}#ways button{width:46px;padding:0;display:grid;place-items:center;background:none}#ways button.main{background:#fff6ea;color:#16203a}.home_ #ways{visibility:hidden}
@media(max-width:400px){#bar{gap:5px}#ways button{width:40px}}
#mez{padding-right:34px;''')
    rep('#land{position:absolute;top:calc(14px + env(safe-area-inset-top));right:16px;background:#16203ae0;pointer-events:auto}','#land{background:#16203ae0;pointer-events:auto;white-space:nowrap}')
    rep('@media (max-height:520px){#flyHelp{top:20px;left:150px;right:150px}}','@media (max-height:520px) and (min-width:560px){#flyHelp{top:68px;left:170px;right:170px}}')
    for k,w in W.items():
        m=re.compile(r"\n(?:"+k+r":|W\."+k+r"=)\{").search(s,s.index('const W={'));assert m and m.start()<s.index('/* ---------- состояние ---------- */'),k;j=m.end();q=lambda v:"'"+v.replace("'","\\'")+"'"
        add=','.join(f"{n}:"+('['+','.join(q(x) for x in v)+']' if isinstance(v,list) else q(v)) for n,v in w.items())
        s=s[:j]+add+','+s[j:]
    rep("for(const e of document.querySelectorAll('[data-w]'))e.textContent=L[e.dataset.w];","for(const e of document.querySelectorAll('[data-w]'))e.textContent=L[e.dataset.w];for(const e of document.querySelectorAll('[data-l]'))e.setAttribute('aria-label',L[e.dataset.l]);")
    rep("const b=$('pilot'),t=$('hint')","const b=$('roam'),t=$('hint')")
    rep("$('pilot').onclick=takeoff;","$('pilot').onclick=()=>roam(0);$('onfoot').onclick=()=>roam(1);for(const b of $('ways').children)b.onclick=()=>{b.blur();roam(+b.dataset.k)};")
    # движение
    rep("nest.of===aul)return dwell(dt);const q=fly,p=q.p,v=q.v;","nest.of===aul)return dwell(dt);if(fly.to)return alight(dt);if(fly.way)return tread(dt);const q=fly,p=q.p,v=q.v;")
    rep("function touchdown(){if(!fly)return;fly=null;","function touchdown(){if(!fly)return;fly=null;gst=null;ways();")
    rep("flown=0}\nfunction touchdown()","flown=0;ways()}\nfunction touchdown()")
    rep("?Math.max(.003,Math.min(.05,.09*nest.q.s)):.05:.2","?Math.max(.003,Math.min(.05,.09*nest.q.s)):fly?.way?Math.max(.004,Math.min(.05,(fly.way>1?.45:.13)*fly.s)):.05:.2")
    rep("  stroll(dt);pasture(dt);seek_(dt);","  stroll(dt);greet(dt);pasture(dt);seek_(dt);")
    rep("draw(now);write(now);","draw(now);write(now);hail();")
    rep("c.plans=0;if(c.t-c.at>.4)lookout();const E=eye;","c.plans=0;if(c.t-c.at>.4)lookout();const E=gst?[gst.x,gst.h,gst.z]:eye;")
    rep("  if(oiynKit&&played===plays&&oiynKit.hazard?.(p.x,p.z)){p.v*=Math.exp(-dt*9);return} // скачут — пропустить","  if(oiynKit&&played===plays&&oiynKit.hazard?.(p.x,p.z)){p.v*=Math.exp(-dt*9);return} // скачут — пропустить\n  if(p.sl&&!p.sl.run&&gst){p.v*=Math.exp(-dt*6);p.a+=veer(Math.atan2(gst.x-p.x,gst.z-p.z)-p.a)*(1-Math.exp(-dt*3.5));return} // здоровается с гостем")
    rep("malKit.step(calm?0:dt,{eye,flies:!!fly,fast:!!fly&&Math.hypot(...fly.v)>1.1*ell(eye[0],eye[2]),","malKit.step(calm?0:dt,{eye:gst?[gst.x,gst.h,gst.z]:eye,guest:gst,flies:!!fly,fast:gst?gst.ride&&gst.v>3.2:!!fly&&Math.hypot(...fly.v)>1.1*ell(eye[0],eye[2]),")
    # двери: пеший входит и выходит своими ногами
    rep("if(uyOk()){if(fly){if(fly.u>=1){","if(uyOk()){if(fly?.way||fly?.to){const b=fly.way===1&&!fly.to&&doorway();if(b){k=b[0];far=b[1]}}else if(fly){if(fly.u>=1){")
    rep("const n=furnish(k);if(!n)return;if(!fly)takeoff();fly.u=1;","const n=furnish(k);if(!n)return;if(fly?.way===1)return stepIn(n);if(!fly)takeoff();fly.u=1;")
    rep("function leave(){const n=nest;if(!n?.on||n.go)return;const E=n.E;","function leave(){const n=nest;if(!n?.on||n.go)return;const E=n.E;if(fly.way){n.go={P:[E,[E[0]*.35,1.50,Math.max(1.9,Math.min(2.35,E[2]+.3))],[0,1.20,3.0],[0,1.52,3.75],[0,EYE,4.6]],t:0,T:calm?.01:2.3,a:fly.a,e:fly.e,in:0,foot:1};return latch()}")
    rep("const to=g.in?[0,1.02,-.35]:[0,E[1]-.1-1.6*soft01((E[2]-3.2)/3),E[2]+9]","const to=g.in?[0,1.02,-.35]:[0,E[1]-.1-(g.foot?0:1.6*soft01((E[2]-3.2)/3)),E[2]+9]")
    rep("(g.in?pit+(.11-pit)*soft01(u*2-1):pit)","(g.in?pit+((g.tilt||.11)-pit)*soft01(u*2-1):pit)")
    rep("G=[(c*X*.85-s*Z)*1.5,up*.8,(-s*X*.85-c*Z)*1.5];","way=q.way,G=[(c*X*.85-s*Z)*(way?1.25:1.5),way?0:up*.8,(-s*X*.85-c*Z)*(way?1.25:1.5)];if(way)q.te=Math.max(-1.35,Math.min(1.2,q.te-up*.85*dt));")
    rep("y=E[1]+V[1]*dt,z=E[2]+V[2]*dt;\n    const door=","y=way?E[1]+(1.55-E[1])*(1-Math.exp(-dt*5)):E[1]+V[1]*dt,z=E[2]+V[2]*dt;\n    const door=")
    rep("if(door&&z>2.1)y=Math.min(y,1.3);","if(door&&z>2.1)y=Math.min(y,way?1.42:1.3);")
    rep("if(y<top&&d<R_){if(top-y<.16&&top<1.05)y+=","if((way||y<top)&&d<R_){if(!way&&top-y<.16&&top<1.05)y+=")
    rep("p=q.p=outof(H,[E[0],E[1]+b,E[2]]);q.far=4;","p=q.p=outof(H,[E[0],E[1]+b,E[2]]);if(q.way)passing(q,n,g,E);q.far=4;")
    # плавность: пешему и конному нужны ровные кадры, поэтому качество убавляется раньше; если телефон сам держит 30 кадров (режим энергосбережения), убавлять бесполезно — возвращаем всё как было
    rep("let lush=1,last=0,slow=0,turn=0,before=9,need=.028,","let lush=1,last=0,slow=0,turn=0,before=9,need=.028,tied=0,eased=null,easy=0,tries=5,")
    rep("if(slow>need&&sharp>.45&&++turn>45){turn=0;if(fly&&lush>0){lush-=.5;return}if(slow>before*.92){sharp=Math.min(1,sharp*1.25);need=slow*1.2;before=9}else{before=slow;sharp*=.8}grid()}","if(tied&&slow<.019)tied=0;if(slow>(tied||(fly?.way?Math.min(need,.0205):need))){easy=0;if(sharp>.45&&++turn>45){turn=0;eased??=[lush,sharp,slow];if(fly&&lush>0){lush-=.5;return}if(slow>before*.92){need=Math.max(.028,slow*1.2);tied=slow*1.2;before=9;if(slow>eased[2]*.92){lush=eased[0];sharp=eased[1]}else sharp=Math.min(1,sharp*1.25);eased=null}else{before=slow;sharp*=.8}grid()}}\n    else if(tries&&(sharp<1||lush<1)&&(slow<.0178||tied&&slow<tied*.86)&&++easy>150){easy=0;tries--;if(sharp<1){sharp=Math.min(1,sharp*1.25);grid()}else lush=Math.min(1,lush+.5);before=9;eased=null}")
    rep("if(sel>=0&&gl&&!near&&flagAt<0){pen.lineWidth=1;","if(sel>=0&&gl&&!near&&!fly&&flagAt<0){pen.lineWidth=1;") # линии к столбику имён в пути не нужны: самого столбика нет
    # имена над юртами: пешему — только ближние, в метрах места
    rep("if(c>Math.min(1,cam.d*.3)&&c<cam.d*(land?1.9:1.12)&&","if(c>(fly?.way?1.2*fly.s:Math.min(1,cam.d*.3))&&c<(fly?.way?17*fly.s:cam.d*(land?1.9:1.12))&&")
    rep("near_.set(i,v);const[x,y,c]=where(i);if(c<.3)continue;","near_.set(i,v);const[x,y,c]=where(i);if(c<(fly?.way?fly.s:.3))continue;")
    # для проверок
    rep("globalThis.masqar={","globalThis.masqar={roam,arrival,footing,nudge,get gst(){return gst},get quality(){return{lush,sharp,slow,need,tied,eased}},greet,hail,")
if '<!--ride-->' in s: # верховой режим: кнопки, имя аллюра, затемнение, сойти и сесть
    rep('<!--ride--></div>\n<button id="enter"','<button id="onhorse">'+ICON['ride']+'<span data-w="ride">Атпен</span></button></div>\n<button id="enter"')
    rep('<!--ride--></div><button id="land"','<button data-k="2" data-l="ride" aria-pressed="false">'+ICON['ride']+'</button></div><button id="land"')
    rep('<div id="fly" hidden>','<div id="dark"></div>\n<div id="fly" hidden>\n  <b id="gait" aria-live="polite"></b>')
    rep('<path d="M52 18l8-8 8 8M52 102l8 8 8-8M18 52l-8 8 8 8M102 52l8 8-8 8"/>','<path d="M52 18l8-8 8 8M52 102l8 8 8-8"/><path class="side" d="M18 52l-8 8 8 8M102 52l8 8-8 8"/>')
    m=re.search(r'(<div class="stick" id="stickR".*?<svg[^>]*>)<path d=',s,re.S);assert m;s=s.replace(m.group(0),m.group(1)+'<path class="side" d=',1)
    rep("#ways{display:flex;",""".rides .stick .side{display:none}#gait{position:absolute;left:0;width:160px;bottom:calc(166px + env(safe-area-inset-bottom));text-align:center;font-size:17px;text-shadow:0 0 8px #0a0e1c,0 0 3px #0a0e1c;opacity:0;transition:opacity .35s}.rides #gait.on{opacity:1}@media (hover:hover) and (pointer:fine){#gait{left:16px;bottom:28px;text-align:left}}
#dark{position:absolute;inset:0;z-index:2;background:#0a0e1c;opacity:0;transition:opacity .22s;pointer-events:none}#dark.on{opacity:1}
@media(max-width:350px){#ways button{width:36px!important}}
#ways{display:flex;""")
    rep("$('onfoot').onclick=()=>roam(1);","$('onfoot').onclick=()=>roam(1);$('onhorse').onclick=()=>roam(2);")
    rep("if(fly.to)return alight(dt);if(fly.way)return tread(dt);","if(fly.to)return alight(dt);if(fly.leap)return leapOn(dt);if(fly.way)return fly.way>1?gallop(dt):tread(dt);if(atym)rider(dt);")
    rep("(fly.way>1?.45:.13)*fly.s","(fly.way>1&&!fly.leap?.45:.13)*fly.s")
    # бегущие стайкой дети тоже отходят от гостя
    rep("-p.a)*(1-Math.exp(-dt*8));p.x=x;p.z=z;p.s=ell(x,z)*p.u}","-p.a)*(1-Math.exp(-dt*8));if(p.ox_||p.oz_){const k=Math.exp(-dt*.7);p.ox_*=k;p.oz_*=k}p.x=x+(p.ox_||0);p.z=z+(p.oz_||0);p.s=ell(x,z)*p.u}")
    rep("fly=null;gst=null;ways();","fly=null;gst=null;if(atym){atym=null;oiynKit?.guest?.(0,null)}ways();")
    rep("function latch(){const b=$('enter'),on=!!(nest?.on&&!nest.go);b.hidden=","function latch(){const b=$('enter'),on=!!(nest?.on&&!nest.go),d=!nest?.on&&!nest?.go&&fly?.deed;if(d||fly?.leap||fly?.way===2){b.hidden=!d;if(d){b.textContent=L[d];b.classList.add('main')}B.classList.remove('home_');return}b.hidden=")
    rep("$('enter').onclick=()=>nest?.on?leave():enter(hutAt);","$('enter').onclick=()=>doDeed()||(nest?.on?leave():enter(hutAt));")
    rep("get gst(){return gst},get quality()","get gst(){return gst},get atym(){return atym},bring,getOn,getOff,gallop,deeds,get quality()")
# кнопка «Камера» верхом (Арсен 02.01.2027: «как в GTA: нажал — следующий вид, по кругу»)
if 'id="kam"' not in s:
    CAM='<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.500" y="7" width="12.500" height="10.500" rx="2"/><path d="M15 11l6-3.300v9.100L15 13.500"/></svg>'
    rep('<b id="gait" aria-live="polite"></b>','<b id="gait" aria-live="polite"></b>\n  <b id="kamName" role="status"></b><button id="kam">'+CAM+'<span data-w="kam">Камера</span></button>')
    rep("#dark{position:absolute;inset:0;z-index:2;",'''#kam{position:absolute;right:16px;bottom:calc(178px + env(safe-area-inset-bottom));display:none;align-items:center;gap:8px;padding:0 14px 0 11px;background:#16203ae0;pointer-events:auto;white-space:nowrap}.rides #kam{display:flex}
#kamName{position:absolute;right:16px;bottom:calc(230px + env(safe-area-inset-bottom));font-size:17px;text-shadow:0 0 8px #0a0e1c,0 0 3px #0a0e1c;opacity:0;transition:opacity .35s}.rides #kamName.on{opacity:1}
@media(max-width:480px){#kam span{display:none}#kam{padding:0;width:52px;justify-content:center}}
@media (hover:hover) and (pointer:fine){#kam{bottom:28px}#kamName{bottom:80px}}
#dark{position:absolute;inset:0;z-index:2;''')
    KW=dict(kk=('Камера',['Арттан','Алыстан','Қырынан','Ер үстінен','Кино'],' «Камера» батырмасы көріністі ауыстырады.',' V — камера.'),
     ru=('Камера',['За спиной','Издалека','Сбоку','С седла','Кино'],' Кнопка «Камера» меняет вид.',' V — камера.'),
     en=('Camera',['Behind','From afar','From the side','From the saddle','Cinematic'],' The Camera button changes the view.',' V for camera.'),
     de=('Kamera',['Von hinten','Von weitem','Von der Seite','Aus dem Sattel','Kino'],' Die Taste „Kamera“ wechselt die Ansicht.',' V: Kamera.'),
     tr=('Kamera',['Arkadan','Uzaktan','Yandan','Eyerden','Sinema'],' Kamera düğmesi görünümü değiştirir.',' V: kamera.'),
     ar=('الكاميرا',['من الخلف','من بعيد','من الجانب','من السرج','سينما'],' زر الكاميرا يبدّل زاوية الرؤية.',' وV للكاميرا.'))
    for k,(a,b,h1,h2) in KW.items():
        o=W[k];old=','.join(f"{n}:'"+o[n].replace("'","\\'")+"'" for n in('rideHelp','rideKeys'));new=f"rideHelp:'"+(o['rideHelp']+h1).replace("'","\\'")+"',rideKeys:'"+(o['rideKeys']+h2).replace("'","\\'")+"',kam:'"+a+"',kams:["+','.join("'"+x+"'" for x in b)+']';rep(old,new)
    rep("$('onhorse').onclick=()=>roam(2);","$('onhorse').onclick=()=>roam(2);$('kam').onclick=()=>{$('kam').blur();nextKam()};addEventListener('keydown',e=>{if(e.code==='KeyV'&&!e.repeat&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&fly&&(fly.to||fly.way)===2){e.preventDefault();nextKam()}});")
    rep("if(fly?.room&&w<h)lens.x*=1+.17*fly.room;","if(fly?.room&&w<h)lens.x*=1+.17*fly.room;if(fly?.zoom)lens.x*=fly.zoom;")
    rep("(fly.way>1&&!fly.leap?.45:.13)*fly.s","(fly.way>1&&!fly.leap?fly.nr||.45:.13)*fly.s")
    rep("if(atym)rider(dt);","if(atym)rider(dt);if(fly.zoom)fly.zoom+=(1-fly.zoom)*(1-Math.exp(-dt*4));")
    # люди держатся вокруг всадника, а не вокруг камеры: она может стоять далеко впереди или смотреть вбок
    rep("let x,z,r,s;if(fly){const p=fly.p;r=Math.min(17,19*ell(p[0],p[2])+p[1]*1.7);","let x,z,r,s;if(fly?.way===2&&gst){r=Math.min(17,21*ell(gst.x,gst.z));x=gst.x+Math.sin(gst.a)*r*.45;z=gst.z+Math.cos(gst.a)*r*.45;s=ell(x,z)}else if(fly){const p=fly.p;r=Math.min(17,19*ell(p[0],p[2])+p[1]*1.7);")
    rep("globalThis.masqar={roam,","globalThis.masqar={get kam(){return kam},nextKam,ell,behind,reach_,seen_,heads_,roam,")
# нажали на другой способ посреди посадки в седло или в дверях — пересядем, как только доделаем (02.01.2027)
if 'later_();if(nest' not in s:rep("function hover(dt){if(nest&&","function hover(dt){later_();if(nest&&")
# тронул рули в самом начале взлёта — камера прыгала рывком к краю степи. Теперь долетаем быстрее и отдаём штурвал у края (02.01.2027)
if 'if(q.u<1&&(busy||thumbs.size))q.u=1;' in s:
    rep("if(q.u<1&&(busy||thumbs.size))q.u=1;","if(q.u<1&&(busy||thumbs.size)){if(Math.hypot(p[0],p[2])<43.5)q.u=1;else q.u=Math.min(.999,q.u+dt/3.6)} // пока далеко — долетаем вдвое быстрее, у края степи отдаём рули")
    rep("if(R_>44){x*=44/R_;z*=44/R_}","if(R_>44){const k=Math.max(44,Math.hypot(p[0],p[2])*Math.exp(-dt*.8))/R_;if(k<1){x*=k;z*=k}}")
open(dst,'w',encoding='utf8').write(s);print('жол',dst)
