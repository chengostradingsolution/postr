self.addEventListener('install', event => {
  event.waitUntil(
    caches.open('chengos-pos-v1').then(cache => {
      return cache.addAll([
        '/',
        '/login/',
        '/static/posAPP/assets/bootstrap/css/bootstrap.min.css',
        '/static/posAPP/assets/material-admin/css/style.css'
      ]);
    })
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(response => {
      return response || fetch(event.request);
    })
  );
});
