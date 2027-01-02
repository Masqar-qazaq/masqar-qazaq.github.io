// снимает расстановку юрт: node aul_dump.js корень адрес вывод.json
const {chromium}=require('/opt/npm-tools/node_modules/playwright');const http=require('http'),fs=require('fs'),path=require('path');const[,,R,U,out]=process.argv;
const T={'.js':'text/javascript','.html':'text/html','.webmanifest':'application/json','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.mp3':'audio/mpeg'};
const srv=http.createServer((q,r)=>{let f=path.join(R,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});r.end(d)})});
(async()=>{await new Promise(r=>srv.listen(0,r));const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true,locale:'ru'});await ctx.route('**/*',r=>/127\.0\.0\.1|^data:|^blob:/.test(r.request().url())?r.continue():r.abort());
const p=await ctx.newPage();p.setDefaultTimeout(400000);p.on('pageerror',e=>console.log('ERR '+e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}${U}`);await p.waitForFunction(()=>globalThis.masqar&&masqar.state.T);await p.waitForFunction(()=>masqar.au?.n||masqar.state.T,null,{timeout:60000}).catch(()=>{});await p.waitForTimeout(3000);
const d=await p.evaluate(()=>{const M=masqar,t=M.state.T;return{n:t.n,deep:t.deep,tags:t.tags.map(g=>({a:g.a,p:[...g.p]})),depth:[...t.depth],size:[...t.size],kids:t.kids.map(k=>[...k]),rows:t.rows.map(r=>[0,0,r[2],0,0,0,0,r[7]]),f:[...t.aul.f],who:[...t.aul.who]}});
fs.writeFileSync(out,JSON.stringify(d));console.log(d.n,d.deep,d.tags.length,d.f.length/7);await b.close();srv.close()})().catch(e=>{console.log('СБОЙ',e.message);process.exit(1)});
