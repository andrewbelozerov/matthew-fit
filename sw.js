const namespace="matthew-fit-{scope}-", suffix="-1.6.12-rc1", files=[["icons/apple-touch-icon.png","fb23a8b2ddb42f581047e22793c4ef3e67ad8c108b57ad74e0a6c28497a57e73",["image/png"]],["icons/favicon.ico","3b6e08e4fa6c763748ba48d0a407575e2e4283989a7b3fc59306cc812bc32548",["image/vnd.microsoft.icon","image/x-icon","image/ico"]],["icons/favicon.svg","1491c0d4ae50eef12f0212d268990f1a09332ca89e59045fc90550a8d25af59f",["image/svg+xml"]],["icons/icon-192.png","d7ab91e9a2b4f5121670ebd5097ac658e028b51c158408ccc9bffbc06aba9c2a",["image/png"]],["icons/icon-512.png","80350f304a5c191da3deaccf8c10b7797d3df1e18587e2cb2559b7d3d343f346",["image/png"]],["icons/maskable-192.png","994ca710a9c098d595ab1c347e45ba18798255a47327c33f3c54c548bace4294",["image/png"]],["icons/maskable-512.png","87740d4e97b8df4f0eb988ef23d53b609b8ac5ac2ce9aaa4c48907ead1799199",["image/png"]],["index.html","794e9d143dc754eba779837276dd98495d020bb0dad793200e6c1f545f02fdea",["text/html"]],["manifest.webmanifest","4d82f523774fd9c5a1416bc5d141dbd73d87d9ad32edc069c79a7bf6603cd705",["application/manifest+json","application/json"]]];
const revision="669a804b86a03e5e168f1111771f510453e92199541ebe3ba9b65a84eaf67a91";
// Generated from the common template. Release URLs are resolved within this app only.
const scope = self.registration.scope;
const prefix = namespace.replace('{scope}', scope);
const key = prefix + 'verified-' + revision + suffix;
const entries = new Map(files.map(([path, hash, types]) => [
  new URL(path,scope).href, {hash,types}
]));
const shell = new URL('index.html',scope).href;
const downloads = new Map();

async function download(url) {
  const expected = entries.get(url);
  for (let attempt=0; attempt<2; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(), 20000);
    try {
      const response = await fetch(url,{cache:'no-store',redirect:'error',
        credentials:'same-origin',signal:controller.signal});
      const mime = (response.headers.get('content-type')||'').split(';')[0].trim().toLowerCase();
      if(response.status!==200 || response.redirected || response.url!==url ||
         !expected.types.includes(mime)) throw Error('Unexpected response for '+url);
      const bytes = await response.clone().arrayBuffer();
      const digest = new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
      const hex = Array.from(digest,b=>b.toString(16).padStart(2,'0')).join('');
      if(hex!==expected.hash) throw Error('Release mismatch at '+url);
      return response;
    } catch(e) {
      if(attempt || !(e instanceof TypeError || e.name==='AbortError')) throw e;
    } finally { clearTimeout(timer); }
  }
}
self.addEventListener('install',event=>event.waitUntil((async()=>{
  // A unique key per asset set AND template. Never delete the active cache here.
  const cache=await caches.open(key);
  try {
    for(const url of entries.keys()) await cache.put(url,await download(url));
  } catch(e) {
    await caches.delete(key);
    throw e;
  }
})()));
// Activation waits for all old clients, including any open profile editors.
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  for(const name of await caches.keys()) {
    if(name.startsWith(prefix) && name!==key) await caches.delete(name);
  }
  await self.clients.claim();
})()));
async function serve(url) {
  try {
    const cache=await caches.open(key);
    const hit=await cache.match(url);
    if(hit) return hit;
    if(!downloads.has(url)) {
      const repair=download(url).then(async response=>{
        await cache.put(url,response.clone());
        return response;
      }).finally(()=>downloads.delete(url));
      downloads.set(url,repair);
    }
    return (await downloads.get(url)).clone();
  } catch(e) {
    return new Response('Не удалось загрузить файл. Проверь соединение и открой приложение ещё раз.',
      {status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store'}});
  }
}
self.addEventListener('fetch',event=>{
  const r=event.request;
  if(r.method!=='GET'||!r.url.startsWith(scope)) return;
  const url=new URL(r.url);
  if(r.mode==='navigate') {
    url.search='';
    if(url.href===scope || url.href===shell) return event.respondWith(serve(shell));
  }
  if(entries.has(r.url)) event.respondWith(serve(r.url));
});
