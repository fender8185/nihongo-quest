'use strict';
// ---------- 嚕貓 (なでなで, 2026-12-02; v2 the same day: docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §1) ----------
// One of the thirteen cats within reach tapped (PLACE_USE's card: the hero over beside it) opens its close-up at once — no greeting in the
// scene, no toast, no line (§1.1): an overlay card titled by its name (TOWN.NADE.name) with its kind under it (ruby; their Chinese with
// 中文 on), the stage (360 × 440: the cat alone, facing us in a loaf by its place's backdrop by day or night — NADE_ART, js/71z_nade_art.js)
// and at its foot 中文, five hearts (its mood's marks) and 「またね」; on a short screen held sideways, the stage on the left and the rest
// in a column beside it. 「またね」 or Escape: the card gone at once and the cat's doing in the scene by the pose it is in there (PLACE_USE's,
// as a tap plays it); a route change: gone, nothing played. Nothing is kept: no state, no points. Nothing on it is said aloud: the cat's
// sounds and doings are pops (TOWN.NADE.pop, their Chinese with 中文 on) and sound effects (the purr's loop, a meow, a pon). Thirteen cats
// (CATS); 猫島's roof cat and the town's awning cat are out of reach and keep their tap.
// Petted (§1.4–1.6; today's way, its touch and characters reworked next): a finger on the stage (a soft ring where it is; 「摸摸看」 till
// the first touch); every 60 stage units along one part a stroke, its gain by the cat's character (CHAR); its mood (0–100) answered at 30,
// 50, 70, 85 and its roll — eyes, hearts, kneading, スリスリ, へそ天, the belly by character, the tail, walking off, a kitten's pounce —
// with pops beside its head and a part's name where it is first touched, and its purr (SND.loop) as loud as it is pleased
const NADE = (() => {
  const f1 = (v) => (Math.round(v * 10) / 10).toString();
  const MARK = /\{([^|}]+)\|([^|}]+)(?:\|([^}]+))?\}/g;
  const ruby = (s) => esc(s).replace(MARK, '<ruby>$1<rt>$2</rt></ruby>');
  const calm = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  let pace = 1;
  const T = (ms) => ms * pace;   // every timer here (NADE.setPace: tests)
  const LN = (k) => ((typeof TOWN === 'object' && TOWN.NADE) || {})[k] || {};

  // ======== the cats (spec §1.3): where each is (its place), its character, its kind (TOWN.NADE.kind: under its name) and its part in
  // the scene (fx: what answers 「またね」 there). Its look is the art's (NADE_ART.LOOKS) ========
  const island = (id, char, kind) => ({ place: 'nekojima', char, kind, fx: NEKO.FX(id) });
  const CATS = {
    tora: island('tora', 'sleepy', 'kijitora'),
    mike: island('mike', 'chatty', 'mike'),
    kuro: island('kuro', 'sweet', 'kuro'),
    shiro: island('shiro', 'sweet', 'shiro'),
    chatora: island('chatora', 'belly', 'chatora'),
    hai: island('hai', 'tsundere', 'sabatora'),
    ko1: island('ko1', 'kitten', 'koneko'),
    ko2: island('ko2', 'kitten', 'koneko'),
    ko3: island('ko3', 'kitten', 'koneko'),
    minato: { place: 'harbor', char: 'chatty', kind: 'sabashiro', fx: 'hcat' },
    sento: { place: 'sento', char: 'sleepy', kind: 'chatora', fx: 'scat' },
    kominkan: { place: 'kominkan', char: 'sweet', kind: 'chashiro', fx: 'kcat' },
    yudori: { place: 'yudori', char: 'sleepy', kind: 'chatora', fx: 'neko' }
  };
  // the characters: the mood each starts at; the parts it loves (+12 a stroke), likes (+8; a kitten's +6) and dislikes (−15, at the
  // touch) — any other part neutral (+3: the nose, the chest, the pads till the characters are reworked); the mood it rolls over at (the
  // grey one never); what its belly does once it is on its back, held 1.2 s: loved (belly), the trap (sweet, the sleepers), a swat
  // (chatty), play (a kitten). A sleeper is asleep till touched, then sweet from 15
  const SWEET = { start: 20, loved: ['head', 'cheek'], liked: ['chin', 'back'], disliked: ['tail'], roll: 95, belly: 'trap' };
  const CHAR = {
    sweet: SWEET,
    chatty: { start: 20, loved: ['chin', 'cheek'], liked: ['head'], disliked: ['tail', 'paw'], roll: 95, belly: 'swat' },
    belly: { start: 30, loved: ['belly', 'chin'], liked: ['head', 'back', 'cheek'], disliked: ['tail'], roll: 60, belly: 'love' },
    tsundere: { start: 10, loved: [], liked: ['head'], disliked: ['back', 'tail', 'belly'], roll: Infinity, belly: '' },
    kitten: { start: 25, loved: [], liked: ['head', 'back'], disliked: ['tail'], roll: 60, belly: 'play', like: 6 },
    sleepy: Object.assign({}, SWEET, { start: 0 })
  };
  const GAIN = { loved: 12, liked: 8, neutral: 3, disliked: -15 };
  const likes = (ch, z) => (ch.loved.includes(z) ? 'loved' : ch.liked.includes(z) ? 'liked' : ch.disliked.includes(z) ? 'disliked' : 'neutral');

  // ======== the close-up open: cur (null when none); the cat drawn by its state (NADE_ART.cat), a part of it drawn anew alone as what
  // it shows changes, named on it for CSS (data-eyes …: what is drawn, its own at rest) ========
  let cur = null, uidN = 0;
  const catG = () => cur.svg.querySelector('.nade-cat');
  const PARTS = ['eyes', 'ears', 'mouth', 'tail', 'paws'];
  function name(g) { const r = NADE_ART.resolve(cur.id, cur.st); PARTS.forEach((k) => { g.dataset[k] = r[k]; }); g.dataset.pose = r.pose; }
  function draw() {
    cur.svg.innerHTML = `<g class="nade-back">${NADE_ART.bg(cur.cat.place)}</g><g class="nade-cat">${NADE_ART.cat(cur.id, cur.st, cur.uid + (++uidN))}</g>`;
    name(catG()); purrMark();
  }
  // a part drawn anew alone (spec §1.3): eyes, ears, mouth, blush, paws; the tail with the rest (it moves between behind the body and
  // round its front, and sways about its root there)
  function redo(k) { const g = catG(), e = g.querySelector('.nade-' + k); if (e) e.innerHTML = NADE_ART.part(cur.id, cur.st, k, cur.uid + (++uidN)); name(g); }
  function set(k, v) { if (!cur || cur.st[k] === v) return; cur.st[k] = v; if (k === 'tail') pose(cur.st.pose); else redo(k); }
  function pose(p) { if (!cur || !['loaf', 'belly'].includes(p)) return; cur.st.pose = p; const g = catG(); g.innerHTML = NADE_ART.cat(cur.id, cur.st, cur.uid + (++uidN)); name(g); }
  const eyes_ = (s) => set('eyes', s), ears_ = (s) => set('ears', s), mouth_ = (s) => set('mouth', s), tail_ = (s) => set('tail', s), paws_ = (s) => set('paws', s);
  function blush_(on) { if (!cur || cur.st.blush === on) return; cur.st.blush = on; redo('blush'); }
  // its head turned toward the finger (±8°; drawn so: NADE_ART.tilt) and its pupils after it (±5 units)
  function lean(deg) { if (!cur) return; const d = Math.max(-8, Math.min(8, deg)); if (Math.abs(d - cur.st.tilt) < 0.05 && d) return; cur.st.tilt = d; const g = cur.svg.querySelector('.nade-head'); if (g) g.setAttribute('transform', NADE_ART.tilt(cur.id, cur.st)); }
  function gaze(pt) {
    if (!pt) { cur.st.look = null; NADE_ART.look(cur.svg, [0, 0]); return; }
    const [hx, hy] = NADE_ART.head(cur.id, cur.st), dx = pt[0] - hx, dy = pt[1] - hy, d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 90) * 5;
    cur.st.look = [dx / d * k, dy / d * k]; NADE_ART.look(cur.svg, cur.st.look);
  }

  // ---- every timer of a close-up, paced (NADE.setPace); a named one replaces its last; all of them cleared as it closes ----
  const pending = new Set();
  function stop(key) { const me = cur, id = me && me.keys[key]; if (!id) return; clearTimeout(id); pending.delete(id); me.ids.delete(id); delete me.keys[key]; }
  function after(ms, f, key) {
    const me = cur; if (!me) return 0;
    if (key) stop(key);
    const id = setTimeout(() => { pending.delete(id); me.ids.delete(id); if (key && me.keys[key] === id) delete me.keys[key]; if (cur === me) f(); }, T(ms));
    pending.add(id); me.ids.add(id); if (key) me.keys[key] = id;
    return id;
  }
  const since = (t) => performance.now() - t;   // against T(ms), paced as the timers

  // ======== the words over the stage (spec §1.2, §1.6), HTML at fixed sizes, never read out. pop(key, at): TOWN.NADE.pop[key] — its
  // Japanese, its Chinese under it with 中文 on — in clear space off its head as drawn (Task 4's review, R14: its face, its ears as they are,
  // an アホ毛; NADE_ART.headBoxes): the sky above it first, over the ear on the side of at (stage units: the cause's place), then beside the
  // head on that side, then on the other; never over another pop for as long as both are up (D3: each keeps the room it rises through, its
  // Chinese line in it), a part's name or the hint while it shows; none if there is no such room; stay: up till taken off (a sleeper's
  // すやすや). label(part, at): TOWN.NADE.part[part] where the finger is — one at a time (R15: a new one takes the place of the one
  // showing), just above the point, or just below it where above would cover a pop or leave the stage; fading ========
  const RISE = 26;   // px a pop rises (CSS nadeRise)
  const boxIn = (el, host) => { const a = el.getBoundingClientRect(), b = host.getBoundingClientRect(); return [a.left - b.left, a.top - b.top, a.right - b.left, a.bottom - b.top]; };
  const meets = (p, q) => p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3];
  const rooms = (layer, sel) => [...layer.querySelectorAll(sel)].map((e) => [e.dataset.x0 - 1, e.dataset.y0 - 1, +e.dataset.x1 + 1, +e.dataset.y1 + 1]);   // what each word up takes (a pixel between words)
  const keep = (el, r) => { [el.dataset.x0, el.dataset.y0, el.dataset.x1, el.dataset.y1] = [Math.floor(r[0]), Math.floor(r[1]), Math.ceil(r[2]), Math.ceil(r[3])]; };
  const pc = (v, of) => `${(v / of * 100).toFixed(3)}%`;   // a place on the layer, as a share of it (it grows and shrinks with the card)
  function pop(key, at, o = {}) {
    const me = cur, box = me && me.el.querySelector('.nade-pops'), l = LN('pop')[key]; if (!box || !l || !at) return null;
    const el = document.createElement('span'); el.className = 'nade-pop nade-measure' + (o.stay ? ' nade-stay' : ''); el.dataset.pop = key;
    el.innerHTML = `<b lang="ja">${ruby(l[0])}</b><small class="nade-pop-zh" lang="zh-Hant">${esc(l[1])}</small>`;
    box.appendChild(el);
    const W = box.clientWidth, H = box.clientHeight, k = W / 360, w = el.offsetWidth, h = el.offsetHeight, up = me.still || o.stay ? 0 : RISE;   // its most: its Chinese shown
    el.classList.remove('nade-measure');
    const head = NADE_ART.headBoxes(me.id, me.st).map(([x0, y0, x1, y1]) => [x0 * k - 3, y0 * k - 3, x1 * k + 3, y1 * k + 3]), [, , , earL, earR] = head;
    const top = Math.min(...head.map((q) => q[1])), foot = Math.max(...head.map((q) => q[3]));
    const mid = NADE_ART.head(me.id, me.st)[0] * k, side = at[0] * k < mid ? -1 : 1, hint = me.el.querySelector('.nade-hint:not([hidden])');
    const taken = rooms(box, '.nade-pop').concat(rooms(me.el.querySelector('.nade-labels'), '.nade-label'), hint ? [boxIn(hint, box)] : []);
    const ear = side < 0 ? earL : earR, aims = [[(ear[0] + ear[2]) / 2, top - h / 2], [side < 0 ? ear[0] - w / 2 : ear[2] + w / 2, ear[3]], [side < 0 ? earR[2] + w / 2 : earL[0] - w / 2, ear[3]]];
    let best = null;
    for (let cy = h / 2 + up + 1; cy <= H - h / 2 - 1; cy += 6) for (let cx = w / 2 + 2; cx <= W - w / 2 - 2; cx += 6) {
      const room = [cx - w / 2, cy - h / 2 - up, cx + w / 2, cy + h / 2];
      const tier = room[3] <= top ? 0 : cy <= foot ? ((cx < mid ? -1 : 1) === side ? 1 : 2) : -1;   // the sky over it; beside it on its side; on the other (never down by its paws)
      if (tier < 0 || head.some((q) => meets(room, q)) || taken.some((q) => meets(room, q))) continue;
      const d = tier * 1e5 + Math.hypot(cx - aims[tier][0], cy - aims[tier][1]);
      if (!best || d < best[0]) best = [d, cx, cy, room];
    }
    if (!best) { el.remove(); return null; }
    const [, cx, cy, room] = best;
    el.style.left = pc(cx - w / 2, W); el.style.top = pc(cy - h / 2, H); keep(el, room);
    if (!o.stay) after(o.ms || 1400, () => el.remove());
    return el;
  }
  function label(part, at) {
    const me = cur, box = me && me.el.querySelector('.nade-labels'), l = LN('part')[part]; if (!box || !l || !at) return null;
    box.querySelectorAll('.nade-label').forEach((e) => e.remove());   // one at a time
    const el = document.createElement('span'); el.className = 'nade-label'; el.dataset.part = part;
    el.innerHTML = `<b lang="ja">${ruby(l[0])}</b><small class="nade-label-zh nade-measure" lang="zh-Hant">${esc(l[1])}</small>`;
    box.appendChild(el);
    const W = box.clientWidth, H = box.clientHeight, k = W / 360, w = el.offsetWidth, h = el.offsetHeight;   // its most: its Chinese shown
    el.querySelector('.nade-measure').classList.remove('nade-measure');
    const pops = rooms(me.el.querySelector('.nade-pops'), '.nade-pop'), x = Math.max(2, Math.min(W - w - 2, at[0] * k - w / 2));
    const fits = (y) => y >= 2 && y + h <= H - 2 && !pops.some((q) => meets([x, y, x + w, y + h], q));
    const y = [(at[1] - 40) * k - h / 2, (at[1] + 40) * k - h / 2].find(fits);   // just above the finger, else just below it
    if (y === undefined) { el.remove(); return null; }
    el.style.left = pc(x, W); el.style.top = pc(y, H); keep(el, [x, y, x + w, y + h]);
    after(1600, () => el.remove());
    return el;
  }
  // stage units from a point on the screen, and back; a point by its head (dx, dy from its middle, in a head 120 across)
  function stageXY(cx, cy) { const svg = cur && cur.svg, m = svg && svg.getScreenCTM(); if (!m) return [NaN, NaN]; const p = new DOMPoint(cx, cy).matrixTransform(m.inverse()); return [p.x, p.y]; }
  function clientXY(x, y) { const m = cur.svg.getScreenCTM(), p = new DOMPoint(x, y).matrixTransform(m); return [p.x, p.y]; }
  const atHead = (dx, dy) => { const [hx, hy, r] = NADE_ART.head(cur.id, cur.st), k = r / 60; return [hx + dx * k, hy + dy * k]; };

  // ======== where a touch lands (spec §1.4): the parts as drawn now (NADE_ART.zones: ellipses [x, y, rx, ry, turn, side] in stage units,
  // the head's leant half as much as it is); the first whose shape holds the point, the small ones first ========
  const zones = (p) => (cur ? NADE_ART.zones(cur.id, p ? Object.assign({}, cur.st, { pose: p }) : cur.st) : {});
  const inside = ([px, py], [x, y, rx, ry, a]) => { const r = -a * Math.PI / 180, dx = px - x, dy = py - y, u = dx * Math.cos(r) - dy * Math.sin(r), v = dx * Math.sin(r) + dy * Math.cos(r); return (u / rx) ** 2 + (v / ry) ** 2 <= 1; };
  function zoneAt(pt, p) { const Z = zones(p); return NADE_ART.ORDER.find((k) => (Z[k] || []).some((z) => inside(pt, z))) || null; }
  const sideAt = (pt, zone) => ((zones()[zone] || []).find((z) => inside(pt, z)) || [])[5] || 'R';

  // ======== the mood: a stroke adds the part's gain for the cat's character; past each mark — 30, 50, 70, 85 and where it rolls over (95
  // for one that never does) — it answers and a heart fills at its foot; it takes them back only 5 under each (spec §1.5); left 2 s, it
  // falls 3 a second to where it began ========
  const MARKS = [30, 50, 70, 85, 'roll'];
  const rollAt = (ch) => (Number.isFinite(ch.roll) ? ch.roll : 95);
  function setMood(v, falling) {
    const me = cur; me.st.mood = Math.max(0, Math.min(100, v));
    if (!falling) after(2000, fall, 'fall');
    MARKS.forEach((k) => {
      if (cur !== me) return;
      const at = k === 'roll' ? rollAt(me.ch) : k, was = Boolean(me.on[k]), is = was ? me.st.mood >= at - 5 : me.st.mood >= at;
      if (is === was) return;
      me.on[k] = is;
      if (is) rise(k); else if (k === 'roll') roll(false);
    });
    if (cur === me) { hearts(); look(); }
  }
  function fall() { const me = cur; if (me.st.leaving || me.st.mood <= me.floor) return; setMood(Math.max(me.floor, me.st.mood - 1), true); after(1000 / 3, fall, 'fall'); }
  // the hearts at its foot: one a mark reached
  function hearts() {
    const me = cur, n = MARKS.filter((k) => me.on[k]).length, box = me.el.querySelector('.nade-hearts'); if (!box) return;
    box.setAttribute('aria-label', `心情 ${n}/5`); [...box.children].forEach((h, i) => h.classList.toggle('on', i < n));
  }
  // past a mark: 30 — ゴロゴロ (its eyes half shut, the purr's start); 50 — the hearts rising off its head; 70 — it kneads (ふみふみ),
  // blinks slowly now and then; 85 — one スリスリ; its roll. A chatty cat or a kitten meows at 50, 70 and 85
  function rise(k) {
    const me = cur;
    if (k === 30) pop('goro', atHead(70, 12));
    if (k === 50) heart();
    if (k === 70) { const p = (zones().paw || [])[0]; pop('fumi', p ? [p[0], p[1]] : atHead(-60, 40)); blinkSoon(); }
    if (k === 85) suri();
    if (k === 'roll' && Number.isFinite(me.ch.roll)) roll(true);
    if ((me.cat.char === 'chatty' || me.kit) && (k === 50 || k === 70 || k === 85)) meow();
  }
  // what shows, from the mood's marks, and what a moment holds (fx: a reaction's eyes, ears, mouth, tail, paws); at rest its own (rest)
  function look() {
    const me = cur, on = me.on, fx = me.fx;
    eyes_(fx.eyes || (me.asleep ? 'shut' : on[50] ? 'squint' : on[30] || me.woke ? 'half' : 'rest'));
    ears_(fx.ears || 'rest'); mouth_(fx.mouth || 'rest'); tail_(fx.tail || 'sway'); paws_(fx.paws || (on[70] ? 'knead' : 'rest')); blush_(Boolean(on[50]));
    purr();
  }
  function hold(k, v, ms) { const me = cur; me.fx[k] = v; look(); after(ms, () => { if (me.fx[k] === v) delete me.fx[k]; look(); }, 'fx-' + k); }
  // the purr (spec §1.6): none under 30, then up in a line to all of it at 100 (all of it as a belly that loves it is rubbed; none as it
  // walks off) — its loop, as loud as that; quiet while the page is hidden; drawn shaking a little (CSS: data-purr)
  function purr() {
    const me = cur, st = me.st, v = st.leaving ? 0 : me.full ? 1 : Math.max(0, (st.mood - 30) / 70);
    st.purr = Math.round(v * 1000) / 1000;
    if (v > 0 && !me.loop) me.loop = SND.loop('purr-loop');
    const out = document.hidden ? 0 : st.purr;
    if (me.loop && me.heard !== out) { me.heard = out; me.loop.set(out); }
    purrMark();
  }
  function purrMark() { const g = cur && cur.svg.querySelector('.nade-cat'); if (g) g.toggleAttribute('data-purr', cur.st.purr > 0); }
  // from 50 the hearts rise off its head, the higher its mood the more often
  function heart() {
    const me = cur; if (!me.on[50] || me.st.leaving) return;
    const box = me.el.querySelector('.nade-floats'), [x, y] = atHead(-40 + Math.random() * 80, -76 + Math.random() * 16), el = document.createElement('span');
    el.className = 'nade-heart'; el.style.left = `${f1(x / 3.6)}%`; el.style.top = `${f1(y / 4.4)}%`;
    el.innerHTML = `<svg viewBox="-12 -13 24 20" aria-hidden="true"><path d="${NADE_ART.HEART}" fill="#f2708a" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
    box.appendChild(el); after(1600, () => el.remove());
    after(1700 - 1100 * Math.min(1, (me.st.mood - 50) / 50), heart, 'heart');
  }
  function blinkSoon() { after(3600 + Math.random() * 900, () => { if (!cur.on[70] || cur.st.leaving) return; if (!cur.fx.eyes) hold('eyes', 'blink', 450); blinkSoon(); }, 'blink'); }
  function meow() { SND.play('meow', cur.kit ? { rate: 1.5 } : undefined); hold('mouth', 'meow', 600); pop('nya', atHead(66, -60)); }
  // スリスリ: one head-bump against the finger (its head leant over to it, pushed at it: CSS), its tail up and quivering
  function suri() {
    const me = cur, [hx, hy] = atHead(0, 0), p = me.ptr ? me.ptr.at : me.lastAt || [hx + 80, hy - 30], dx = p[0] - hx, dy = p[1] - hy, d = Math.hypot(dx, dy) || 1, g = catG();
    pop('suri', atHead(dx < 0 ? -64 : 64, -66));
    me.bump = dx < 0 ? -8 : 8; lean(me.bump); hold('tail', 'up', 1500);
    g.style.setProperty('--nade-bx', `${f1(dx / d * 12)}px`); g.style.setProperty('--nade-by', `${f1(dy / d * 12)}px`);
    g.classList.remove('nade-suri'); void g.getBoundingClientRect(); g.classList.add('nade-suri');
    after(900, () => { g.classList.remove('nade-suri'); me.bump = 0; follow(me.ptr && me.ptr.in ? me.ptr.at : null); }, 'suri');
  }
  // onto its back (へそ天) or back into the loaf; the finger under it finds what is there now
  function roll(on) {
    const me = cur, g = catG(); if (on === (me.st.pose === 'belly')) return;
    if (!on) me.full = false;
    stop('belly'); if (me.ptr) { me.ptr.zone = null; me.ptr.travel = 0; }
    g.classList.remove('nade-rolling'); void g.getBoundingClientRect(); g.classList.add('nade-rolling'); after(500, () => g.classList.remove('nade-rolling'), 'rolling');
    pose(on ? 'belly' : 'loaf');
  }
  // its back legs kicking, twice (CSS: nade-hind)
  function kick() { const g = catG(); g.classList.remove('nade-kick'); void g.getBoundingClientRect(); g.classList.add('nade-kick'); after(900, () => g.classList.remove('nade-kick'), 'kick'); }

  // ======== what it does as it is touched ========
  // a stroke (60 units along one part): its gain — the back with the fur (head to tail) 1.5 times, against it a half; the grey one walks
  // off at its fifth
  function stroke(zone, dir) {
    const me = cur, like = likes(me.ch, zone);
    if (me.busy || me.asleep || me.st.leaving) return;
    if (like === 'disliked') { dislike(zone); return; }
    me.strokes++;
    if (me.cat.char === 'tsundere' && me.strokes >= 5) { leave(); return; }
    const g = (like === 'liked' && me.ch.like) || GAIN[like];
    setMood(me.st.mood + g * (zone === 'back' ? (dir < 0 ? 0.5 : 1.5) : 1));
  }
  // the finger on a part: its name where it is the first time a close-up; an ear flicks; a part it dislikes, at once; its belly, on its
  // back, waited on 1.2 s
  function touch(zone, at, quiet) {
    const me = cur;
    if (!me.seen[zone]) { me.seen[zone] = true; label(zone, at); }
    if (quiet || me.busy || me.st.leaving) return;
    if (zone === 'ear') hold('ears', 'flick' + sideAt(at, 'ear'), 320);
    if (likes(me.ch, zone) === 'disliked') dislike(zone);
    else if (zone === 'belly' && me.st.pose === 'belly') after(1200, bellyHold, 'belly');
  }
  // a part it dislikes (the tail, for every cat): its tail thumps twice, its ears go flat 1.5 s, its mood falls 15; taken to 0 it walks
  // off — the grey one at the first such touch
  function dislike() {
    const me = cur; if (since(me.huffAt) < T(700)) return;   // one huff at a time
    me.huffAt = performance.now();
    if (me.cat.char === 'tsundere') { leave(); return; }
    hold('tail', 'thump', 700); hold('ears', 'flat', 1500);
    setMood(me.st.mood - 15);
    if (cur === me && me.st.mood <= 0) leave();
  }
  // the sleeper's first touch, anywhere: awake, its eyes half open, its すやすや gone; 15, and from then on as a sweet cat
  function wake() { const me = cur; me.asleep = false; me.woke = true; me.floor = 15; if (me.zz) { me.zz.remove(); me.zz = null; } setMood(15); }
  // its belly held 1.2 s, on its back, by its character
  function bellyHold() {
    const me = cur, p = me.ptr; if (me.st.pose !== 'belly' || me.busy || me.st.leaving || !p || p.zone !== 'belly') return;
    ({ love, trap, swat, play }[me.ch.belly] || (() => {}))();
  }
  // loved: all of the purr, the mood up as for a loved part
  function love() { const me = cur; me.full = true; setMood(me.st.mood + GAIN.loved); }
  // the trap (a sweet cat, a sleeper): its paws clamp the finger, its back legs kick twice, カプッ; it rolls back into the loaf at 45 and
  // licks a paw 2 s (照れ隠し)
  function trap() {
    const me = cur; me.busy = true; me.held = true;
    hold('paws', 'grab', 1300); hold('mouth', 'bite', 1000); kick();
    pop('kapu', atHead(34, -70)); SND.play('pon');
    after(1300, () => { me.busy = false; me.held = false; setMood(45); if (cur !== me) return; hold('paws', 'up', 2000); hold('mouth', 'lick', 2000); });
  }
  // a chatty cat's swat: a meow, back into the loaf at 40
  function swat() {
    const me = cur; me.busy = true;
    hold('paws', 'swat', 700); hold('mouth', 'meow', 700); hold('ears', 'flat', 900); pop('nya', atHead(40, -70)); SND.play('pon');
    after(700, () => { me.busy = false; setMood(40); });
  }
  // a kitten's play: its back legs kick, カプッ; still on its back, the finger still there: again
  function play() {
    const me = cur; me.busy = true;
    kick(); hold('mouth', 'bite', 700); pop('kapu', atHead(44, -60)); SND.play('pon');
    after(800, () => { me.busy = false; onBelly(); });
  }
  const onBelly = () => { const p = cur.ptr; if (p && p.zone === 'belly' && cur.st.pose === 'belly') after(1200, bellyHold, 'belly'); };   // the finger still on it: waited on again
  // a kitten and a finger held still within reach of its paws: it stares (wide eyes) and, 0.7 s on, pounces — its paws clamp it, カプッ;
  // a finger still held still is pounced on again
  const reach = () => { const me = cur, p = me.ptr; return Boolean(p && p.in && !me.busy && !me.st.leaving && (NADE_ART.zones(me.id, Object.assign({}, me.st, { paws: 'rest' })).paw || []).some(([x, y]) => Math.hypot(p.at[0] - x, p.at[1] - y) <= 80)); };
  function still() {
    const me = cur; if (!me.kit) return;
    if (me.fx.eyes === 'wide' && !me.busy) { delete me.fx.eyes; look(); }
    after(300, () => { if (reach()) hold('eyes', 'wide', 1600); }, 'stare');
    after(700, () => { if (reach()) pounce(); }, 'still');
  }
  function pounce() {
    const me = cur, [x, y] = NADE_ART.grab(me.id, me.st); me.busy = true; me.held = true; stop('belly');
    hold('paws', 'grab', 1100); hold('mouth', 'bite', 900); hold('eyes', 'wide', 1100);
    pop('kapu', [x + 30, y - 48]); SND.play('pon');
    after(1100, () => { me.busy = false; me.held = false; if (me.ptr) { still(); onBelly(); } });
  }
  // walking off: プイッ, it turns and walks off the stage (1.2 s), and the card closes once it is gone
  function leave() {
    const me = cur, g = catG(); if (me.st.leaving) return;
    me.st.leaving = true; me.busy = true; me.held = false; me.full = false; me.ptr = null;
    ['still', 'stare', 'belly', 'heart', 'blink', 'fall', 'suri'].forEach(stop);
    me.el.querySelector('.nade-ok').disabled = true;
    me.fx = {}; me.bump = 0; lean(0); look(); ring();
    pop('pui', atHead(0, -86));
    g.classList.add('nade-leave');
    after(1200, () => { g.classList.add('nade-gone'); after(300, () => close('left')); });
  }

  // ======== the finger: a soft ring where it is on the stage (ring); its head toward it (from 50, up to 8°; a kitten's always, its eyes
  // after it too, a mouse's hover as well) ========
  function ring() {
    const me = cur, r = me && me.el.querySelector('.nade-ring'); if (!r) return;
    const p = !me.st.leaving && me.ptr && me.ptr.in ? me.ptr.at : null;
    r.hidden = !p; if (p) { r.style.left = `${f1(p[0] / 3.6)}%`; r.style.top = `${f1(p[1] / 4.4)}%`; }
  }
  function follow(pt) {
    const me = cur; if (me.st.leaving || me.bump) return;
    if (!pt || !(me.kit || me.on[50])) { if (me.st.tilt) lean(0); if (me.kit) gaze(null); return; }
    const [hx] = NADE_ART.head(me.id, me.st);
    lean(me.st.tilt + (8 * Math.max(-1, Math.min(1, (pt[0] - hx) / 90)) - me.st.tilt) * 0.3);
    if (me.kit) gaze(pt);
  }

  // ======== the finger (spec §1.4): pressed on the stage (held to it: setPointerCapture), moved, lifted or cancelled anywhere — or a
  // mouse's button found up (let go outside the window), or the window left. Every 60 stage units along one part a stroke; another part
  // or a lift starts the count again ========
  function down(e) {
    const me = cur; if (me.st.leaving || me.ptr || e.isPrimary === false || e.button > 0) return;
    e.preventDefault();
    try { e.currentTarget.setPointerCapture(e.pointerId); } catch (err) { /* a pointer the browser no longer holds */ }
    const at = stageXY(e.clientX, e.clientY);
    me.ptr = { id: e.pointerId, at, zone: null, travel: 0, dx: 0, still: at, in: true }; me.touched = true;
    const hint = me.el.querySelector('.nade-hint'); if (hint) hint.hidden = true;   // 「摸摸看」 till the first touch
    const woke = me.asleep;
    if (woke) wake();
    if (cur !== me) return;
    track(at, woke); still(); look();
  }
  function track(at, quiet) {
    const me = cur, p = me.ptr, last = p.at, on = at[0] >= 0 && at[0] <= 360 && at[1] >= 0 && at[1] <= 440;
    const zone = on ? zoneAt(at) : null;
    p.in = on;
    if (zone !== p.zone) { if (p.zone === 'belly') stop('belly'); p.zone = zone; p.travel = 0; p.dx = 0; if (zone) touch(zone, at, quiet); }
    else if (zone) {
      p.travel += Math.hypot(at[0] - last[0], at[1] - last[1]); p.dx += at[0] - last[0];
      if (p.travel >= 60) { p.travel -= 60; const dir = p.dx < 0 ? -1 : 1; p.dx = 0; stroke(zone, dir); }
    }
    if (cur !== me || me.ptr !== p) return;
    p.at = at; me.lastAt = at;
    if (Math.hypot(at[0] - p.still[0], at[1] - p.still[1]) > 4) { p.still = at; still(); }
    follow(on ? at : null); ring();
  }
  function moved(e) {
    const me = cur, p = me.ptr;
    if (!p) { if (me.kit && e.pointerType === 'mouse' && me.stage.contains(e.target) && !me.st.leaving) follow(stageXY(e.clientX, e.clientY)); return; }   // a kitten watches a mouse go by
    if (e.pointerId !== p.id) return;
    if (e.pointerType === 'mouse' && !(e.buttons & 1)) { lift(); return; }
    track(stageXY(e.clientX, e.clientY));
  }
  function lift(e) {
    const me = cur, p = me && me.ptr; if (!p || (e && e.pointerId !== p.id)) return;
    if (p.zone === 'belly') stop('belly');
    me.ptr = null; me.full = false; stop('still'); stop('stare');
    if (me.fx.eyes === 'wide' && !me.busy) delete me.fx.eyes;
    follow(null); ring(); look();
  }

  // ======== opening and closing ========
  // a toast up now (toast()): what it says, else ''. While a close-up is open toasts are out of sight (CSS: over its title on a small
  // phone); the last one up as it opens or while it is open (CRUISE's word of the day) is kept and shown again, 3 s, as it shuts
  const toastUp = () => { const t = document.getElementById('toast'); return t && t.classList.contains('show') ? t.textContent : ''; };
  const HRT = `<svg class="nade-hrt" viewBox="-12 -13 24 20" aria-hidden="true"><path d="${NADE_ART.HEART}"/></svg>`;
  function open(yard, id) {
    const cat = CATS[id]; if (!cat || !yard || !yard.isConnected) return;
    if (document.querySelector('.eat-scene, .talk-card')) return;   // not over the 円 screens or a talk
    const kept = (cur && cur.toast) || toastUp();   // CRUISE's word of the day; or the one a card it replaces kept
    if (cur) end();   // one already open: replaced quietly
    const nm = LN('name')[id] || [id, ''], kind = LN('kind')[cat.kind] || [cat.kind, ''], still = calm(), ch = CHAR[cat.char] || SWEET, zh = [nm[1], kind[1]].filter(Boolean).join('・');
    const el = document.createElement('div'); el.className = 'nade-scene' + (still ? ' nade-still' : '');
    el.innerHTML = `<div class="nade-card" role="dialog" aria-modal="true" aria-label="摸貓"><div class="nade-title"><p class="nade-name" lang="ja">${esc(nm[0])}</p><p class="nade-kind"><span lang="ja">${ruby(kind[0])}</span><span class="nade-tzh" lang="zh-Hant">${esc(zh)}</span></p></div>
      <div class="nade-stage"><svg viewBox="0 0 360 440" role="img" aria-label="${esc(nm[0])}"></svg><div class="nade-floats" aria-hidden="true"></div><div class="nade-pops" aria-hidden="true"></div><div class="nade-labels" aria-hidden="true"></div>
        <span class="nade-ring" hidden></span><span class="nade-hint">摸摸看</span></div>
      <div class="nade-foot"><button type="button" class="zh-btn nade-zh-btn" aria-pressed="false">中文</button><span class="nade-hearts" role="img" aria-label="心情 0/5">${HRT.repeat(5)}</span><button type="button" class="nade-ok" lang="ja">またね</button></div></div>`;
    document.body.appendChild(el);
    const sleepy = cat.char === 'sleepy';
    cur = { id, cat, ch, el, svg: el.querySelector('svg'), stage: el.querySelector('.nade-stage'), uid: `nd${++uidN}`, kit: cat.char === 'kitten', still, zh: false,
      keys: {}, ids: new Set(), on: {}, fx: {}, seen: {},
      asleep: sleepy, woke: false, touched: false, full: false, held: false, busy: false, bump: 0, ptr: null, lastAt: null, strokes: 0, floor: ch.start,
      huffAt: -1e9, loop: null, heard: -1, toast: kept,
      st: { mood: ch.start, pose: 'loaf', eyes: sleepy ? 'shut' : 'rest', ears: 'rest', mouth: 'rest', tail: 'sway', paws: 'rest', tilt: 0, look: null, blush: false, leaving: false, purr: 0 } };
    draw(); hearts();
    const me = cur, ok = el.querySelector('.nade-ok'), zb = el.querySelector('.nade-zh-btn');
    ok.addEventListener('click', () => { if (cur === me) close('bye'); });
    zb.addEventListener('click', () => { if (cur !== me) return; me.zh = !me.zh; zb.setAttribute('aria-pressed', String(me.zh)); el.classList.toggle('nade-zh-on', me.zh); });
    me.key = (e) => { if (e.key === 'Escape' && cur === me) { e.preventDefault(); e.stopPropagation(); close('bye'); } };
    me.route = () => { if (cur === me) close('route'); };
    me.move = (e) => { if (cur === me) moved(e); }; me.up = (e) => { if (cur === me) lift(e); }; me.blur = () => { if (cur === me) lift(); }; me.vis = () => { if (cur === me) purr(); };
    me.stage.addEventListener('pointerdown', (e) => { if (cur === me) down(e); });
    me.stage.addEventListener('pointerleave', () => { if (cur === me && !me.ptr && me.kit) follow(null); });
    document.addEventListener('keydown', me.key, true); window.addEventListener('hashchange', me.route);
    document.addEventListener('pointermove', me.move); document.addEventListener('pointerup', me.up); document.addEventListener('pointercancel', me.up);
    window.addEventListener('blur', me.blur); document.addEventListener('visibilitychange', me.vis);
    const te = document.getElementById('toast');   // one put up while it is open: the one kept now
    if (te) { me.toasts = new MutationObserver(() => { const s = toastUp(); if (s) me.toast = s; }); me.toasts.observe(te, { attributes: true, attributeFilter: ['class'], childList: true, characterData: true, subtree: true }); }
    ok.focus({ preventScroll: true });
    if (sleepy) me.zz = pop('suya', atHead(70, -40), { stay: true });   // asleep: すやすや till it wakes
  }
  // the cat's doing in the scene, on the yard on the page now (drawn anew meanwhile: that one), as a tap there plays it (yDo): its part
  // moving for its time by the pose it is in there (PLACE_USE's — 猫島's read it as they are asked: a curled one stirs, a sat one does its
  // sat doing; Task 3's review, hand-off 1), its sound (sound: its goodbye's, not a walk off)
  const useOf = (cat) => (PLACE_USE[cat.place] || []).find((q) => q.fx === cat.fx) || {};
  function answer(cat, cls, ms, sound) {
    const y = document.querySelector('#view .yard'), el = y && y.dataset.place === cat.place && y.querySelector(`.land [data-fx="${cat.fx}"]`); if (!el || !cls) return;
    yReplay(el, cls, T(ms));
    if (sound && useOf(cat).id) SND.use(cat.place, useOf(cat));
  }
  function end() {
    if (!cur) return; const c = cur; cur = null;
    c.ids.forEach((id) => { clearTimeout(id); pending.delete(id); }); c.ids.clear();
    if (c.loop) c.loop.stop();
    document.removeEventListener('keydown', c.key, true); window.removeEventListener('hashchange', c.route);
    document.removeEventListener('pointermove', c.move); document.removeEventListener('pointerup', c.up); document.removeEventListener('pointercancel', c.up);
    window.removeEventListener('blur', c.blur); document.removeEventListener('visibilitychange', c.vis);
    if (c.toasts) c.toasts.disconnect();
    c.el.remove();
  }
  // bye: the card gone at once and the cat's doing in the scene by its pose there (a cat walking off: as left); left: the cat walked off
  // (hai's nj-away in the scene, any other just stays); route: gone, nothing played. Shut by either of the first two, the toast it kept is
  // shown again, 3 s from then (still up, its time put back to 3 s: not a blink); a route change (the hero gone elsewhere) shows none
  function close(how = 'bye') {
    if (!cur) return;
    const me = cur, cat = me.cat, again = () => { if (me.toast) toast(me.toast, 3000); };
    if (how === 'bye' && me.st.leaving) how = 'left';
    end();
    if (how === 'bye') { const u = useOf(cat), cls = u.fxc; answer(cat, cls, u.ms || 1800, true); again(); }
    if (how === 'left') { if (me.id === 'hai') answer(cat, 'nj-away', 4200); again(); }
  }
  const now = () => { if (!cur) return null; const r = NADE_ART.resolve(cur.id, cur.st);
    return { id: cur.id, mood: cur.st.mood, pose: r.pose, eyes: r.eyes, ears: r.ears, mouth: r.mouth, tail: r.tail, paws: r.paws, tilt: cur.st.tilt, leaving: cur.st.leaving, purr: cur.st.purr, hearts: MARKS.filter((k) => cur.on[k]).length }; };
  // a part's middle on the screen as it is drawn now (tests: where to touch)
  function spot(zone) { if (!cur) return null; const z = (zones()[zone] || [])[0]; return z ? clientXY(z[0], z[1]) : null; }
  // its face's box on the screen now (tests: pops keep off it)
  function faceBox() { if (!cur) return null; const [x0, y0, x1, y1] = NADE_ART.face(cur.id, cur.st), a = clientXY(x0, y0), b = clientXY(x1, y1); return [a[0], a[1], b[0], b[1]]; }
  // the head's boxes on the screen now (tests: pops keep off all of it)
  const headBoxes = () => (cur ? NADE_ART.headBoxes(cur.id, cur.st).map(([x0, y0, x1, y1]) => { const a = clientXY(x0, y0), b = clientXY(x1, y1); return [a[0], a[1], b[0], b[1]]; }) : null);
  // the internal parts by name, for tests and the screenshots (a page script): the parts, a pop, a label, the mood set (as strokes would
  // take it there), a finger down or not, the timers still waiting
  const RUN = { pose, eyes: eyes_, ears: ears_, mouth: mouth_, tail: tail_, paws: paws_, lean, pop, label, stageXY, zoneAt, faceBox, headBoxes,
    mood: (v) => { if (cur) setMood(v); }, down: () => Boolean(cur && cur.ptr), timers: () => pending.size };
  return { open, close, now, CATS, spot, setPace: (k) => { pace = k > 0 ? k : 1; }, run: (n, ...a) => (RUN[n] ? RUN[n](...a) : undefined) };
})();
