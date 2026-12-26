const CACHE_NAME = "citizen-college-v1";
const OFFLINE_URL = "/offline/";
const STATIC_ASSETS = [
  "/",
  "/offline/",
  "/static/css/main.css",
  "/static/js/app.js",
  "/static/js/pwa.js",
  "/static/images/citizen-logo.jpg",
  "/static/icons/icon-192.png",
  "/static/icons/icon-512.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET" || req.url.includes("/admin/") || req.url.includes("/push/")) {
    return;
  }
  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok && (req.url.includes("/static/") || req.mode === "navigate")) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, copy));
        }
        return res;
      })
      .catch(() => caches.match(req).then((cached) => cached || caches.match(OFFLINE_URL)))
  );
});

self.addEventListener("push", (event) => {
  let data = {
    title: "Citizen International Notice",
    body: "A new notice has been published. Tap to view.",
    url: "/notices/",
    icon: "/static/icons/icon-192.png",
    badge: "/static/icons/favicon.png"
  };
  if (event.data) {
    try {
      data = Object.assign(data, event.data.json());
    } catch (e) {
      data.body = event.data.text();
    }
  }
  event.waitUntil(
    self.registration.showNotification(data.title, {
      body: data.body,
      icon: data.icon || "/static/icons/icon-192.png",
      badge: data.badge || "/static/icons/favicon.png",
      tag: data.tag || "citizen-notice",
      data: { url: data.url || "/notices/" }
    })
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const targetUrl = (event.notification.data && event.notification.data.url) || "/notices/";
  event.waitUntil(
    clients.matchAll({ type: "window", includeUncontrolled: true }).then((windowClients) => {
      for (const client of windowClients) {
        if (client.url.includes(targetUrl) && "focus" in client) {
          return client.focus();
        }
      }
      if (clients.openWindow) {
        return clients.openWindow(targetUrl);
      }
    })
  );
});
