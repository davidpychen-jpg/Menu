// ============================================================
//  sw.js — 阿明師鑊氣熱炒 PWA Service Worker
// ------------------------------------------------------------
//  策略說明：
//  - 只快取「同網域」的靜態檔案（HTML / manifest / icons），
//    確保離線或訊號不穩時，網站架構跟圖示仍能顯示。
//  - 菜單圖片、Tailwind CDN、Google Fonts、Supabase API 等
//    「跨網域」請求一律不攔截、不快取，直接放行給瀏覽器處理，
//    避免 opaque response 快取失敗，或快取到過期的第三方資源。
//  - 每次更新網站內容後，記得把 CACHE_NAME 的版本號往上加一碼
//    （例如 v1 → v2），瀏覽器才會清掉舊快取、抓取新版本。
// ============================================================

const CACHE_NAME = 'aming-hotspot-cache-v1';

const APP_SHELL_FILES = [
  './',
  './index.html',
  './manifest.json',
  './icons/icon-72x72.png',
  './icons/icon-96x96.png',
  './icons/icon-128x128.png',
  './icons/icon-144x144.png',
  './icons/icon-152x152.png',
  './icons/icon-180x180.png',
  './icons/icon-192x192.png',
  './icons/icon-384x384.png',
  './icons/icon-512x512.png',
  './icons/icon-192x192-maskable.png',
  './icons/icon-512x512-maskable.png'
];

// ── 安裝階段：預先快取 App Shell ──
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(APP_SHELL_FILES))
      .then(() => self.skipWaiting())
  );
});

// ── 啟用階段：清除舊版本的快取 ──
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) =>
      Promise.all(
        cacheNames
          .filter((name) => name !== CACHE_NAME)
          .map((name) => caches.delete(name))
      )
    ).then(() => self.clients.claim())
  );
});

// ── 攔截請求 ──
self.addEventListener('fetch', (event) => {
  const requestUrl = new URL(event.request.url);

  // 只處理同網域的請求，跨網域（CDN／圖片／Supabase）一律放行不攔截
  if (requestUrl.origin !== self.location.origin) {
    return;
  }

  // 網頁導覽請求（例如直接輸入網址、重新整理）：
  // 優先嘗試連網取得最新版本，失敗（離線）時才退回快取的首頁
  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request).catch(() => caches.match('./index.html'))
    );
    return;
  }

  // 其他同網域的靜態資源：快取優先，快取沒有才連網並存入快取
  event.respondWith(
    caches.match(event.request).then((cachedResponse) => {
      if (cachedResponse) return cachedResponse;

      return fetch(event.request).then((networkResponse) => {
        return caches.open(CACHE_NAME).then((cache) => {
          cache.put(event.request, networkResponse.clone());
          return networkResponse;
        });
      });
    }).catch(() => caches.match('./index.html'))
  );
});
