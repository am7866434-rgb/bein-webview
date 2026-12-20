var C="livesat-v1";
self.addEventListener("install",function(e){
  e.waitUntil(caches.open(C).then(function(c){return c.addAll(["./","./index.html","./app-info.json","./data.json"])}).catch(function(){}));
  self.skipWaiting();
});
self.addEventListener("activate",function(e){self.clients.claim()});
self.addEventListener("fetch",function(e){
  if(e.request.method!=="GET")return;
  e.respondWith(caches.match(e.request).then(function(r){
    return r||fetch(e.request).then(function(res){
      var cl=res.clone();caches.open(C).then(function(c){c.put(e.request,cl)});return res;
    }).catch(function(){return r});
  }));
});
