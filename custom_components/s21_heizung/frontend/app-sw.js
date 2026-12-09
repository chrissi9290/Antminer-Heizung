/* Hauszentrale-App: schlanker Service Worker – nur damit sich die Seite als App installieren lässt.
   Nichts wird zwischengespeichert: alle Werte kommen immer live von Home Assistant. */
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", () => {});
