/* 六级真题通 · PWA Service Worker
   应用壳与题库预缓存；音频首次播放时整文件缓存，之后离线也能拖动播放。
   注意：每次升级发布网页版时请更新 VERSION。 */
'use strict';

var VERSION = 'cet6-pwa-v14';
var PRECACHE = [
  './',
  './index.html',
  './manifest.webmanifest',
  './assets/style.css',
  './assets/app.js',
  './data/papers.js',
  './data/jingting.js',
  './data/analysis.js',
  './data/dict.js',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(VERSION)
      .then(function (cache) { return cache.addAll(PRECACHE); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys()
      .then(function (keys) {
        return Promise.all(keys.filter(function (key) {
          return key.indexOf('cet6-pwa-') === 0 && key !== VERSION;
        }).map(function (key) { return caches.delete(key); }));
      })
      .then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('message', function (event) {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
});

function rangeNotSatisfiable(total) {
  return new Response('', {
    status: 416,
    statusText: 'Range Not Satisfiable',
    headers: { 'Content-Range': 'bytes */' + total }
  });
}

function sliceCachedAudio(response, rangeHeader) {
  return response.blob().then(function (blob) {
    var total = blob.size;
    var match = /^bytes=(\d*)-(\d*)$/.exec(String(rangeHeader || '').trim());
    if (!match) return rangeNotSatisfiable(total);
    var start;
    var end;
    if (!match[1] && !match[2]) return rangeNotSatisfiable(total);
    if (!match[1]) {
      var suffix = Number(match[2]);
      start = Math.max(0, total - suffix);
      end = total - 1;
    } else {
      start = Number(match[1]);
      end = match[2] === '' ? total - 1 : Math.min(Number(match[2]), total - 1);
    }
    if (!isFinite(start) || !isFinite(end) || start < 0 || start >= total || end < start) {
      return rangeNotSatisfiable(total);
    }
    var headers = {
      'Content-Type': response.headers.get('Content-Type') || 'audio/mpeg',
      'Content-Length': String(end - start + 1),
      'Content-Range': 'bytes ' + start + '-' + end + '/' + total,
      'Accept-Ranges': 'bytes'
    };
    return new Response(blob.slice(start, end + 1), {
      status: 206,
      statusText: 'Partial Content',
      headers: headers
    });
  });
}

function cachedAudio(request) {
  var url = new URL(request.url);
  var cacheKey = new Request(url.origin + url.pathname, { method: 'GET' });
  var rangeHeader = request.headers.get('range');

  return caches.open(VERSION).then(function (cache) {
    return cache.match(cacheKey).then(function (cached) {
      if (cached) {
        return rangeHeader ? sliceCachedAudio(cached, rangeHeader) : cached;
      }
      /* 请求头去掉 Range，先拿完整文件并写入缓存；iPhone 首次播放需要 200 响应。 */
      return fetch(cacheKey).then(function (response) {
        if (!response.ok) return response;
        return cache.put(cacheKey, response.clone()).then(function () {
          return rangeHeader ? sliceCachedAudio(response, rangeHeader) : response;
        });
      }).catch(function () {
        return new Response('', { status: 503, statusText: 'Offline' });
      });
    });
  });
}

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  /* 页面导航使用 App Shell，离线也可直接打开。 */
  if (request.mode === 'navigate') {
    event.respondWith(
      caches.match('./index.html').then(function (cached) {
        return cached || fetch(request);
      })
    );
    return;
  }

  if (/\.mp3$/i.test(url.pathname)) {
    event.respondWith(cachedAudio(request));
    return;
  }

  /* 更新清单必须实时取网络，不能被旧缓存挡住。 */
  if (/\/update\.json$/i.test(url.pathname)) {
    event.respondWith(fetch(request, { cache: 'no-store' }));
    return;
  }

  event.respondWith(
    caches.match(request).then(function (cached) {
      if (cached) return cached;
      return fetch(request).then(function (response) {
        if (response && response.ok && response.status === 200 && response.type === 'basic') {
          var copy = response.clone();
          caches.open(VERSION).then(function (cache) { cache.put(request, copy); });
        }
        return response;
      });
    })
  );
});
