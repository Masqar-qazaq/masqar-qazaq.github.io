# снимки лошадей: sh look.sh префикс столбцов w h  (V в переменной)
cd /home/claude/mal_j; node lab.js ${SC:-s_jy.js} pre/$1 $3 $4 ${5:-1} 2>&1 | grep -v "GL Driver\|404" | head -${LN:-12}; sh list.sh $1 $2
