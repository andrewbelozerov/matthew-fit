const CACHE='matthew-fit-'+self.registration.scope+'-1.6.5';
const ASSETS=["./index.html", "./manifest.webmanifest", "./icons/apple-touch-icon.png", "./icons/favicon.ico", "./icons/favicon.svg", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/maskable-192.png", "./icons/maskable-512.png"];
// No skipWaiting: do not replace the running app while a profile is being edited.
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(CACHE);
 try{
  const requests=ASSETS.map(a=>new Request(new URL(a,self.registration.scope),{cache:'reload'}));
  const responses=await Promise.all(requests.map(r=>fetch(r)));
  if(responses.some(r=>!r.ok))throw Error('Incomplete release');
  if(!(await responses[0].clone().text()).includes('<meta name="fit-build" content="1.6.5">'))throw Error('Wrong HTML release');
  await Promise.all(requests.map((r,i)=>cache.put(r,responses[i])));
 }catch(e){await caches.delete(CACHE);throw e}
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 const prefix='matthew-fit-'+self.registration.scope+'-';
 await Promise.all((await caches.keys()).filter(k=>k.startsWith(prefix)&&k!==CACHE).map(k=>caches.delete(k)));
 await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
 const r=event.request,u=new URL(r.url),scope=new URL(self.registration.scope);
 if(r.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 const isApp=u.pathname===scope.pathname||u.pathname===new URL('./index.html',scope).pathname;
 if(r.mode==='navigate'&&isApp){event.respondWith(caches.open(CACHE).then(c=>c.match(new URL('./index.html',scope))).then(r=>r||fetch(event.request)));return;}
 if(ASSETS.some(a=>new URL(a,scope).href===u.href))event.respondWith(caches.open(CACHE).then(c=>c.match(r)).then(hit=>hit||fetch(r)));
});
