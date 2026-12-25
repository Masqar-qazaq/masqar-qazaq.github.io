/* Хранит на телефоне последнюю копию страницы: дерево открывается и на слабом интернете, и совсем без него, и когда GitHub не отвечает.
   Есть связь — показываем свежую страницу. Не докачалась за 3,5 секунды — показываем сохранённую, а свежая ляжет на её место к следующему разу.
   Имена в копии зашифрованы так же, как на сайте. Музыка, погода и счётчик идут мимо. */
const BOX='masqar',KEY=self.registration.scope,HOME=new URL(KEY).pathname;
const keep=async a=>{try{if(a.ok)await(await caches.open(BOX)).put(KEY,a)}catch{}};
const kept=async()=>{try{return await(await caches.open(BOX)).match(KEY)}catch{}};
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil((async()=>{if(!await kept())await keep(await fetch(KEY,{cache:'force-cache'}))})().catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==self.location.origin||u.pathname!==HOME&&u.pathname!==HOME+'index.html')return;
  const net=fetch(r),full=net.then(async a=>{await keep(a.clone());return a});
  e.waitUntil(full.catch(()=>{}));
  e.respondWith(r.mode==='navigate'?(async()=>{const old=await kept();if(!old)return net;
    return Promise.race([full.then(a=>a.ok?a:old).catch(()=>old),new Promise(f=>setTimeout(()=>f(old),3500))])})():full)});
