/* Nihongo Quest service worker: versioned app-shell cache, cache-first for same-origin GETs. */
const CACHE = 'nq-v1.22.2-test.4';
const AUDIO_CACHE = 'nq-audio';   // 雲端音檔 heard so far, and the gramophone's records: kept across releases
// A clip's two addresses: R2, where the app fetches it since 1.0.29, and the Supabase bucket R2 is a copy of, which the
// app falls back to and which every clip cached before 1.0.29 is filed under
const AUDIO_HOST = 'https://audio.nihongoquest.app/';
const AUDIO_PATH = '/storage/v1/object/public/JPY_audio/';
const AUDIO_SUPABASE = 'https://pwudaariihdshiwqbkfx.supabase.co' + AUDIO_PATH;
// The page is cached as './' only: Cloudflare answers /index.html with a redirect, and a redirected response cannot
// answer a navigation
const PRECACHE = [
  './',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './css/app.css',
  './js/conj.js',
  './js/40_core.js',
  './js/45_text.js',
  './js/50_questions.js',
  './js/52_more_questions.js',
  './js/60_session.js',
  './js/70_app.js',
  './js/71_today.js',
  './js/71a_yard.js',
  './js/71b_places.js',
  './js/71c_town.js',
  './js/71d_wares.js',
  './js/71e_room.js',
  './js/71f_hero.js',
  './js/71g_shop.js',
  './js/71h_stages.js',
  './js/71i_chat.js',
  './js/71j_life.js',
  './js/71k_cruise.js',
  './js/71l_yen.js',
  './js/71m_eat.js',
  './js/71n_class.js',
  './js/71o_china.js',
  './js/71p_write.js',
  './js/71q_dori.js',
  './js/71r_work.js',
  './js/71s_jobs.js',
  './js/71t_passers.js',
  './js/71u_hall.js',
  './js/71v_rairai.js',
  './js/71w_eki.js',
  './js/71w_platform.js',
  './js/71w_bento.js',
  './js/71w_window.js',
  './js/71w_lost.js',
  './js/71w_taxi.js',
  './js/71w_ride.js',
  './js/71x_sushi.js',
  './js/71y_onsen.js',
  './js/71y_yudori.js',
  './js/71y_yubatake.js',
  './js/71y_ryokan.js',
  './js/71y_annai.js',
  './js/71y_nakai.js',
  './js/71y_miyage.js',
  './js/71y_front.js',
  './js/71z_ship.js',
  './js/71z_neko.js',
  './js/71z_soba.js',
  './js/71z_nade_art.js',
  './js/71z_nk.js',
  './js/71z_nade_goods.js',
  './js/71z_nade.js',
  './js/71z_neko_bond.js',
  './js/71z_yardcats.js',
  './js/72_course.js',
  './js/73_vocab.js',
  './js/74_mistakes.js',
  './js/75_exam.js',
  './js/76_tools.js',
  './js/77_settings.js',
  './js/78_kanji.js',
  './js/79_stats.js',
  './js/80_tts.js',
  './js/81_ai.js',
  './js/82_sound.js',
  './js/83_safety.js',
  './js/84_store.js',
  './js/85_sync.js',
  './js/90_init.js',
  './js/30_report.js',
  './vendor/supabase.js',
  './sync-core.js',
  './config.js',
  './data.js?v=30',
  './data-n3.js?v=4',
  './events.js?v=104',
  './pics.js?v=16',
  './kana-strokes.js?v=1'
];
// Versioned, immutable files: when the previous cache already holds the same URL, copy it instead of downloading
const IMMUTABLE = /\?v=\d+$/;

self.addEventListener('install', (event) => {
  // cache: 'reload' bypasses the HTTP cache (GitHub Pages sends max-age=600) so a new release never precaches a stale index.html
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    const fresh = [];
    for (const u of PRECACHE) {
      if (IMMUTABLE.test(u)) { const old = await caches.match(u); if (old) { await cache.put(u, old); continue; } }
      fresh.push(new Request(u, { cache: 'reload' }));
    }
    await cache.addAll(fresh);
    await self.skipWaiting();   // 1.4.1: a new version takes over at once (the page moves over to it at a calm moment)
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE && k !== AUDIO_CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const r2 = req.url.startsWith(AUDIO_HOST);
  if (r2 || url.pathname.includes(AUDIO_PATH)) {   // a clip is immutable (named by its hash): cache first, forever
    event.respondWith(caches.open(AUDIO_CACHE).then(async (cache) => {
      const match = (key) => cache.match(key, { ignoreVary: true });   // by address alone: R2 answers "Vary: Origin"
      const hit = (await match(req)) || (r2 && await match(AUDIO_SUPABASE + req.url.slice(AUDIO_HOST.length)));
      if (hit) return hit;
      const res = await fetch(req, { cache: 'no-store' });   // past the browser's own cache: Cloudflare marks a 404 good for 4 hours, so a clip asked for before it was made stayed missing that long (2026-11-12)
      if (res && res.ok) cache.put(req, res.clone());
      return res;
    }));
    return;
  }
  if (url.origin === self.location.origin && /\/(music|sounds)\//.test(url.pathname)) {   // the gramophone's records and 環境音's files: named by version, kept like the clips
    event.respondWith(caches.open(AUDIO_CACHE).then(async (cache) => {
      const hit = await cache.match(req); if (hit) return hit;
      const res = await fetch(req);
      if (res && res.ok) cache.put(req, res.clone());
      return res;
    }));
    return;
  }
  if (url.origin !== self.location.origin) return; // Supabase, fonts, APIs: network only
  event.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy));
        }
        return res;
      }).catch(() => (req.mode === 'navigate' ? caches.match('./') : undefined));
    })
  );
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
});
