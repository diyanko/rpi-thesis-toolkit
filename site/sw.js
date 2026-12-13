// Keeps the guide and the tools working without internet after a first visit.
// The website build fills VERSION (a hash of the files below) and FILES (the
// pages, styles, scripts, fonts and drawings, not PDFs or downloads), so every
// deploy that changes the site gets a new cache and the old one is removed.
// With internet, every request goes to the network first, so readers never see
// an old page; the saved copy is used only when the network fails. Other sites
// (the download counter, the feedback form, page counts) are never touched.
"use strict";
var VERSION = "";
var FILES = [];
var CACHE = "rpi-thesis-" + VERSION;
var SKIP = /\.(pdf|cls|zip)$/i;  // downloads stay downloads

self.addEventListener("install", function (event) {
  event.waitUntil(caches.open(CACHE).then(function (cache) {
    return cache.addAll(FILES.map(function (file) { return new Request(file, { cache: "no-cache" }); }));
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener("activate", function (event) {
  event.waitUntil(caches.keys().then(function (names) {
    return Promise.all(names.filter(function (name) {
      return name.indexOf("rpi-thesis-") === 0 && name !== CACHE;
    }).map(function (name) { return caches.delete(name); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener("fetch", function (event) {
  var request = event.request;
  var url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== location.origin || request.headers.has("range")
      || url.pathname.indexOf(new URL("./", location.href).pathname) !== 0 || SKIP.test(url.pathname)) return;
  event.respondWith(fetch(request).then(function (response) {
    if (response.ok && response.type === "basic") {
      var copy = response.clone();
      caches.open(CACHE).then(function (cache) { return cache.put(request, copy); });
    }
    return response;
  }).catch(function (error) {
    return caches.open(CACHE).then(function (cache) {
      return cache.match(request, { ignoreSearch: true }).then(function (saved) {
        if (saved || !url.pathname.endsWith("/")) return saved;
        return cache.match(url.pathname + "index.html");
      });
    }).then(function (saved) {
      if (saved) return saved;
      throw error;
    });
  }));
});
