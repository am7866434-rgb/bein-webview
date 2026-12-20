// LIVE SAT OS — service worker (network-first للصفحات والبيانات)
var C = "livesat-v3";

self.addEventListener("install", function (e) {
  self.skipWaiting();
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k !== C) return caches.delete(k);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;

  var url = new URL(req.url);
  var isPage = req.mode === "navigate" ||
               /\.(html|json|webmanifest)$/i.test(url.pathname) ||
               url.pathname.endsWith("/");

  if (isPage) {
    // شبكة أولًا — لو فشلت نرجع للكاش
    e.respondWith(
      fetch(req).then(function (res) {
        var cl = res.clone();
        caches.open(C).then(function (c) { c.put(req, cl); });
        return res;
      }).catch(function () {
        return caches.match(req).then(function (r) { return r || caches.match("./index.html"); });
      })
    );
    return;
  }

  // ملفات ثابتة — كاش أولًا
  e.respondWith(
    caches.match(req).then(function (r) {
      return r || fetch(req).then(function (res) {
        var cl = res.clone();
        caches.open(C).then(function (c) { c.put(req, cl); });
        return res;
      });
    })
  );
});
