/**
 * sw.js
 * -----
 * 「探索大阪」PWA 的 Service Worker。
 *
 * 快取策略：
 *  1. App Shell（index.html、manifest.json、icons）：
 *     採用 Cache First，安裝時預先快取，離線也能打開網站骨架。
 *  2. 外部 CDN 資源（Tailwind、FontAwesome、Google Fonts）：
 *     採用 Stale-While-Revalidate，先用快取加速顯示，同時在背景更新。
 *  3. Unsplash 等圖片：
 *     採用 Stale-While-Revalidate，離線時仍可顯示先前看過的圖片。
 *  4. 其他請求：一律走網路優先（Network First），失敗才退回快取。
 */

const CACHE_VERSION = "v1";
const APP_SHELL_CACHE = `osaka-app-shell-${CACHE_VERSION}`;
const RUNTIME_CACHE = `osaka-runtime-${CACHE_VERSION}`;

// 需要在安裝階段預先快取的「App Shell」核心檔案
const APP_SHELL_FILES = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icons/icon-72x72.png",
  "./icons/icon-96x96.png",
  "./icons/icon-128x128.png",
  "./icons/icon-144x144.png",
  "./icons/icon-152x152.png",
  "./icons/icon-192x192.png",
  "./icons/icon-384x384.png",
  "./icons/icon-512x512.png",
  "./icons/icon-maskable-192x192.png",
  "./icons/icon-maskable-512x512.png",
  "./icons/apple-touch-icon.png",
  "./icons/favicon-16x16.png",
  "./icons/favicon-32x32.png",
  "./icons/favicon.ico",
];

// ---------- install：預先快取 App Shell ----------
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(APP_SHELL_CACHE)
      .then((cache) => cache.addAll(APP_SHELL_FILES))
      .then(() => self.skipWaiting())
  );
});

// ---------- activate：清除舊版本快取 ----------
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter(
              (key) => key !== APP_SHELL_CACHE && key !== RUNTIME_CACHE
            )
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

// 判斷是否為本站 App Shell 的請求
function isAppShellRequest(url) {
  return url.origin === self.location.origin;
}

// 判斷是否為需要 stale-while-revalidate 的外部資源
// （字型 / CSS / JS CDN、以及 Unsplash 圖片）
function isRuntimeCacheable(url) {
  const cacheableHosts = [
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "cdnjs.cloudflare.com",
    "cdn.tailwindcss.com",
    "images.unsplash.com",
  ];
  return cacheableHosts.includes(url.hostname);
}

// Cache First：適合幾乎不變的本地 App Shell 檔案
async function cacheFirst(request) {
  const cached = await caches.match(request);
  if (cached) return cached;
  try {
    const response = await fetch(request);
    const cache = await caches.open(APP_SHELL_CACHE);
    cache.put(request, response.clone());
    return response;
  } catch (err) {
    // 導覽請求離線時退回快取的首頁
    if (request.mode === "navigate") {
      const fallback = await caches.match("./index.html");
      if (fallback) return fallback;
    }
    throw err;
  }
}

// Stale-While-Revalidate：適合外部 CDN 與圖片資源
async function staleWhileRevalidate(request) {
  const cache = await caches.open(RUNTIME_CACHE);
  const cached = await cache.match(request);

  const networkFetch = fetch(request)
    .then((response) => {
      if (response && response.status === 200) {
        cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => cached);

  return cached || networkFetch;
}

// Network First：其他一般請求
async function networkFirst(request) {
  try {
    const response = await fetch(request);
    const cache = await caches.open(RUNTIME_CACHE);
    cache.put(request, response.clone());
    return response;
  } catch (err) {
    const cached = await caches.match(request);
    if (cached) return cached;
    throw err;
  }
}

// ---------- fetch：依請求種類分派快取策略 ----------
self.addEventListener("fetch", (event) => {
  const { request } = event;

  // 只處理 GET 請求，避免快取到表單送出等非冪等請求
  if (request.method !== "GET") return;

  const url = new URL(request.url);

  if (isAppShellRequest(url)) {
    event.respondWith(cacheFirst(request));
  } else if (isRuntimeCacheable(url)) {
    event.respondWith(staleWhileRevalidate(request));
  } else {
    event.respondWith(networkFirst(request));
  }
});
