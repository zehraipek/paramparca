/* Paramparça: internet varken hep en yeni sürümü getirir, yokken son kaydedileni açar. */
const DEPO = "paramparca";
const DOSYALAR = ["./", "manifest.json", "icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(DEPO).then(d => d.addAll(DOSYALAR)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", e => {
  const istek = e.request;
  if (istek.method !== "GET" || !istek.url.startsWith(self.registration.scope)) return;
  const sayfa = istek.mode === "navigate";
  e.respondWith((async () => {
    const depo = await caches.open(DEPO);
    try {
      const cevap = await fetch(sayfa ? "./" : istek, { cache: "no-cache" });
      if (cevap.ok) await depo.put(sayfa ? "./" : istek, cevap.clone());
      return cevap;
    } catch (hata) {
      return (await depo.match(sayfa ? "./" : istek)) || Response.error();
    }
  })());
});
