'use strict';
// ---------- 嚕貓 (なでなで, 2026-12-02; v2 the same day: docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §1) ----------
// One of the thirteen cats within reach tapped (PLACE_USE's card: the hero over beside it) opens its close-up at once — no greeting in the
// scene, no toast, no line (§1.1): an overlay card titled by its name (TOWN.NADE.name) with its kind under it (ruby; their Chinese with
// 中文 on), the stage (360 × 440: the cat alone, facing us in a loaf by its place's backdrop by day or night — NADE_ART, js/71z_nade_art.js)
// and at its foot 中文, five hearts (its mood's marks) and 「またね」; on a short screen held sideways, the stage on the left and the rest
// in a column beside it. 「またね」 or Escape: the card gone at once and the cat's doing in the scene by the pose it is in there (PLACE_USE's,
// as a tap plays it); a route change: gone, nothing played. Nothing is kept but its bond (NK: its record made as it opens, NK.saw; a paw
// now and then — the title row's prints, and 「手帳」 by them once みお is met: the bond below): no points.
// Nothing on it is said aloud: the cat's sounds and doings are pops (TOWN.NADE.pop, their Chinese with 中文 on) and sound effects (the
// purr's loop, a meow, a pon, a bell). Thirteen cats (CATS); 猫島's roof cat and the town's awning cat are out of reach and keep their tap.
// As it is in the scene it opens: asleep there, asleep here; みかん belly-up at home, on its back.
// Petted (§1.4–1.6): a finger on the stage (a soft ring where it is; 「摸摸看」 till the first touch); 30 stage units along a small part (a
// cheek, the chin, the nose, an ear, a paw) a stroke, 60 along any other — the head's parts one part for it, a slip off a part under 0.3 s
// not losing the way — its gain by the cat's character (CHAR), half of what goes past 50; its mood (0–100) answered at 30, 50, 70, 85 and its
// roll, 1.5 s at least between two — eyes, hearts, kneading, スリスリ, へそ天, the belly by character, the tail, walking off, a kitten's
// pounce, its paws, ぎん's ways — with pops beside its head (each for its cause) and a part's name where it is first touched; its eyes after
// the finger (not ぎん's), its purr (SND.loop) as loud as it is pleased and, while it purrs, a tick in the hand for a stroke. ねこの会's goods
// (2026-12-03): a tray of those the hero has over the foot, and their plays (NADE_GOODS, js/71z_nade_goods.js, with a kit of the card's: kitOf)
const NADE = (() => {
  const f1 = (v) => (Math.round(v * 10) / 10).toString();
  const MARK = /\{([^|}]+)\|([^|}]+)(?:\|([^}]+))?\}/g;
  const ruby = (s) => esc(s).replace(MARK, '<ruby>$1<rt>$2</rt></ruby>');
  const calm = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  let pace = 1;
  const T = (ms) => ms * pace;   // every timer here (NADE.setPace: tests)
  const LN = (k) => ((typeof TOWN === 'object' && TOWN.NADE) || {})[k] || {};

  // ======== the cats (spec §1.3): where each is (its place), its character, its kind (TOWN.NADE.kind: under its name), its part in the
  // scene (fx: what answers 「またね」 there) and its own pop (§1.6) — おもち's ふわふわ (its head and back stroked), ぶち's こてん (a finger
  // down: its head tilted over), ゆず's ぬくぬく (as it opens), ちゃちゃ's チリン (its head stroked: its bell). Its look is the art's ========
  const island = (id, char, kind, own) => ({ place: 'nekojima', char, kind, fx: NEKO.FX(id), own });
  const CATS = {
    tora: island('tora', 'sleepy', 'kijitora'),
    mike: island('mike', 'chatty', 'mike'),
    kuro: island('kuro', 'sweet', 'kuro'),
    shiro: island('shiro', 'sweet', 'shiro', 'fuwa'),
    chatora: island('chatora', 'belly', 'chatora'),
    hai: island('hai', 'tsundere', 'sabatora'),
    ko1: island('ko1', 'kitten', 'koneko'),
    ko2: island('ko2', 'kitten', 'koneko'),
    ko3: island('ko3', 'kitten', 'koneko', 'koten'),
    minato: { place: 'harbor', char: 'chatty', kind: 'sabashiro', fx: 'hcat' },
    sento: { place: 'sento', char: 'sleepy', kind: 'chatora', fx: 'scat', own: 'nuku' },
    kominkan: { place: 'kominkan', char: 'sweet', kind: 'chashiro', fx: 'kcat', own: 'chirin' },
    yudori: { place: 'yudori', char: 'sleepy', kind: 'chatora', fx: 'neko' }
  };
  // the characters (§1.5): the mood each starts at; the parts it loves (+12 a stroke), likes (+8; a kitten's +6) and dislikes (−15, at the
  // touch) — any other part neutral (+3: the nose, an ear, the pads; the chest but for a sweet cat, a sleeper and みかん); the mood it rolls
  // over at (ぎん never); what its belly does once it is on its back, held 1.2 s: loved (belly), the trap (sweet, the sleepers), a swat
  // (chatty), play (a kitten). A chatty cat's paw is a dislike: it swats at it (pawTouch has the others'). A sleeper is sweet once awake
  const SWEET = { start: 20, loved: ['head', 'cheek'], liked: ['chin', 'back', 'chest'], disliked: ['tail'], roll: 95, belly: 'trap' };
  const CHAR = {
    sweet: SWEET,
    chatty: { start: 20, loved: ['chin', 'cheek'], liked: ['head'], disliked: ['tail', 'paw'], roll: 95, belly: 'swat' },
    belly: { start: 30, loved: ['belly', 'chin'], liked: ['head', 'back', 'cheek', 'chest'], disliked: ['tail'], roll: 60, belly: 'love' },
    tsundere: { start: 10, loved: [], liked: ['head'], disliked: ['back', 'tail', 'belly'], roll: Infinity, belly: '' },
    kitten: { start: 25, loved: [], liked: ['head', 'back'], disliked: ['tail'], roll: 60, belly: 'play', like: 6 },
    sleepy: Object.assign({}, SWEET, { start: 0 })
  };
  const GAIN = { loved: 12, liked: 8, neutral: 3, disliked: -15 };
  const likes = (ch, z) => (ch.loved.includes(z) ? 'loved' : ch.liked.includes(z) ? 'liked' : ch.disliked.includes(z) ? 'disliked' : 'neutral');
  // the head's parts, one part for a stroke's way (§1.4, B6); the small parts, a stroke every 30 units along them (the rest 60)
  const HEAD = ['head', 'ear', 'cheek', 'chin', 'nose'], SMALL = ['cheek', 'chin', 'nose', 'ear', 'paw', 'pads'];
  const groupOf = (z) => (HEAD.includes(z) ? 'head' : z);

  // ======== the close-up open: cur (null when none); the cat drawn by its state (NADE_ART.cat), a part of it drawn anew alone as what
  // it shows changes, named on it for CSS (data-eyes …: what is drawn, its own at rest) ========
  let cur = null, uidN = 0;
  const catG = () => cur.svg.querySelector('.nade-cat');
  const PARTS = ['eyes', 'ears', 'mouth', 'tail', 'paws'];
  function name(g) { const r = NADE_ART.resolve(cur.id, cur.st); PARTS.forEach((k) => { g.dataset[k] = r[k]; }); g.dataset.pose = r.pose; }
  function draw() {
    cur.svg.innerHTML = `<g class="nade-back">${NADE_ART.bg(cur.at)}</g><g class="nade-cat">${NADE_ART.cat(cur.id, cur.st, cur.uid + (++uidN))}</g><g class="nade-goods"></g>`;
    name(catG()); purrMark();
  }
  // a part drawn anew alone (spec §1.3): eyes, ears, mouth, blush, paws (press: its pads squished); the tail and the chin with the rest (the
  // tail moves between behind the body and round its front, and sways about its root there; chin up, its face is raised)
  function redo(k) { const g = catG(), e = g.querySelector('.nade-' + k); if (e) e.innerHTML = NADE_ART.part(cur.id, cur.st, k, cur.uid + (++uidN)); name(g); }
  function set(k, v) {
    if (!cur || cur.st[k] === v) return;
    if (k === 'pose') { const was = free(); pose(v); if (!was && free() && !cur.st.leaving) marks(); return; }   // out of a box, off a cushion: its marks caught up (its roll)
    cur.st[k] = v; if (['tail', 'chin', 'peek', 'fur'].includes(k)) pose(cur.st.pose); else redo(k === 'press' ? 'paws' : k);
  }
  const free = () => ['loaf', 'belly'].includes(cur.st.pose);   // on the ground, free to roll: not in a box, on a cushion nor crouched
  // on its back or in its loaf — or with a good (NADE_GOODS: in a box, down in one, stuck in one, on the 座布団, crouched) — drawn anew whole (the full
  // purr is its belly's: gone with a change of pose)
  function pose(p) { if (!cur || !NADE_ART.STATES.pose.includes(p)) return; if (p !== cur.st.pose) cur.full = false; cur.st.pose = p; const g = catG(); g.innerHTML = NADE_ART.cat(cur.id, cur.st, cur.uid + (++uidN)); name(g); }
  const eyes_ = (s) => set('eyes', s), ears_ = (s) => set('ears', s), mouth_ = (s) => set('mouth', s), tail_ = (s) => set('tail', s), paws_ = (s) => set('paws', s);
  // its head turned toward the finger (±8°; drawn so: NADE_ART.tilt) and its pupils after it (±5 units) — not ぎん's: its own glance
  function lean(deg) { if (!cur) return; const d = Math.max(-8, Math.min(8, deg)); if (Math.abs(d - cur.st.tilt) < 0.05 && d) return; cur.st.tilt = d; const g = cur.svg.querySelector('.nade-head'); if (g) g.setAttribute('transform', NADE_ART.tilt(cur.id, cur.st)); }
  const ownGlance = () => Boolean(NADE_ART.LOOKS[cur.id].lk.look);
  function gaze(pt) {
    if (ownGlance()) return;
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
  // a thing it does now and then at most once in ms (paced): true, and its time kept, if it may now
  const ready = (k, ms) => { const me = cur; if (since(me.cool[k] || -1e9) < T(ms)) return false; me.cool[k] = performance.now(); return true; };

  // ======== the words over the stage (spec §1.2, §1.6), HTML at fixed sizes, never read out. pop(key, at): TOWN.NADE.pop[key] — its
  // Japanese, its Chinese under it with 中文 on — in clear space off its head as drawn (Task 4's review, R14: its face, its ears as they are,
  // an アホ毛; NADE_ART.headBoxes): the sky above it first, over the ear on the side of at (stage units: the cause's place), then beside the
  // head on that side, then on the other; never over another pop for as long as both are up (D3: each keeps the room it rises through, its
  // Chinese line in it), a part's name, the hint or a paw's word (the bond's) while it shows; none if there is no such room; stay: up till
  // taken off (a sleeper's すやすや); none while one of the same is still up — its time not yet out (its cause still happens: one word for it
  // on the stage at a time; one whose time is out but not yet taken off goes now). label(part, at):
  // TOWN.NADE.part[part] where the finger is — one at a time (R15: a new one takes the place of the one showing), just above the point,
  // or just below it where above would cover a pop (or the pill over the stage) or leave the stage; fading ========
  const RISE = 26;   // px a pop rises (CSS nadeRise)
  const boxIn = (el, host) => { const a = el.getBoundingClientRect(), b = host.getBoundingClientRect(); return [a.left - b.left, a.top - b.top, a.right - b.left, a.bottom - b.top]; };
  const meets = (p, q) => p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3];
  const rooms = (layer, sel) => [...layer.querySelectorAll(sel)].map((e) => [e.dataset.x0 - 1, e.dataset.y0 - 1, +e.dataset.x1 + 1, +e.dataset.y1 + 1]);   // what each word up takes (a pixel between words)
  const keep = (el, r) => { [el.dataset.x0, el.dataset.y0, el.dataset.x1, el.dataset.y1] = [Math.floor(r[0]), Math.floor(r[1]), Math.ceil(r[2]), Math.ceil(r[3])]; };
  const pc = (v, of) => `${(v / of * 100).toFixed(3)}%`;   // a place on the layer, as a share of it (it grows and shrinks with the card)
  function pop(key, at, o = {}) {
    const me = cur, box = me && me.el.querySelector('.nade-pops'), l = LN('pop')[key]; if (!box || !l || !at) return null;
    const same = [...box.querySelectorAll(`.nade-pop[data-pop="${key}"]`)], t = performance.now(); same.filter((e) => +e.dataset.end <= t).forEach((e) => e.remove());
    if (same.some((e) => e.isConnected)) return null;
    const el = document.createElement('span'); el.className = 'nade-pop nade-measure' + (o.stay ? ' nade-stay' : ''); el.dataset.pop = key;
    el.innerHTML = `<b lang="ja">${ruby(l[0])}</b><small class="nade-pop-zh" lang="zh-Hant">${esc(l[1])}</small>`;
    box.appendChild(el);
    const W = box.clientWidth, H = box.clientHeight, k = W / 360, w = el.offsetWidth, h = el.offsetHeight, up = me.still || o.stay ? 0 : RISE;   // its most: its Chinese shown
    el.classList.remove('nade-measure');
    const head = NADE_ART.headBoxes(me.id, me.st).map(([x0, y0, x1, y1]) => [x0 * k - 3, y0 * k - 3, x1 * k + 3, y1 * k + 3]), [, , , earL, earR] = head;
    const top = Math.min(...head.map((q) => q[1])), foot = Math.max(...head.map((q) => q[3]));
    const mid = NADE_ART.head(me.id, me.st)[0] * k, side = at[0] * k < mid ? -1 : 1, hint = me.el.querySelector('.nade-hint:not([hidden])');
    const word = me.el.querySelector('.nade-bond-label'), taken = rooms(box, '.nade-pop').concat(rooms(me.el.querySelector('.nade-labels'), '.nade-label'), [hint, word].filter(Boolean).map((e) => boxIn(e, box)));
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
    if (!o.stay) { el.dataset.end = t + T(o.ms || 1400); after(o.ms || 1400, () => el.remove()); }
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
    const pops = rooms(me.el.querySelector('.nade-pops'), '.nade-pop').concat([...me.el.querySelectorAll('.nade-hint:not([hidden])')].map((e) => boxIn(e, box))), x = Math.max(2, Math.min(W - w - 2, at[0] * k - w / 2));   // (and the pill: a good's tip up as it pets)
    const fits = (y) => y >= 2 && y + h <= H - 2 && !pops.some((q) => meets([x, y, x + w, y + h], q));
    const y = [(at[1] - 40) * k - h / 2, (at[1] + 40) * k - h / 2].find(fits);   // just above the finger, else just below it
    if (y === undefined) { el.remove(); return null; }
    el.style.left = pc(x, W); el.style.top = pc(y, H); keep(el, [x, y, x + w, y + h]);
    after(1600, () => el.remove());
    return el;
  }
  // stage units from a point on the screen, and back; a point by its head (dx, dy from its middle, in a head 120 across); its tail's middle
  function stageXY(cx, cy) { const svg = cur && cur.svg, m = svg && svg.getScreenCTM(); if (!m) return [NaN, NaN]; const p = new DOMPoint(cx, cy).matrixTransform(m.inverse()); return [p.x, p.y]; }
  function clientXY(x, y) { const m = cur.svg.getScreenCTM(), p = new DOMPoint(x, y).matrixTransform(m); return [p.x, p.y]; }
  const atHead = (dx, dy) => { const [hx, hy, r] = NADE_ART.head(cur.id, cur.st), k = r / 60; return [hx + dx * k, hy + dy * k]; };
  const atTail = () => { const z = zones().tail || []; return z.length ? z[z.length >> 1].slice(0, 2) : atHead(70, 0); };

  // ======== where a touch lands (spec §1.4): the parts as drawn now (NADE_ART.zones: ellipses [x, y, rx, ry, turn, side] in stage units,
  // the head's leant half as much as it is); the first whose shape holds the point, the small ones first ========
  const zones = (p) => (cur ? NADE_ART.zones(cur.id, p ? Object.assign({}, cur.st, { pose: p }) : cur.st) : {});
  const inside = ([px, py], [x, y, rx, ry, a]) => { const r = -a * Math.PI / 180, dx = px - x, dy = py - y, u = dx * Math.cos(r) - dy * Math.sin(r), v = dx * Math.sin(r) + dy * Math.cos(r); return (u / rx) ** 2 + (v / ry) ** 2 <= 1; };
  function zoneAt(pt, p) { const Z = zones(p); return NADE_ART.ORDER.find((k) => (Z[k] || []).some((z) => inside(pt, z))) || null; }
  const sideAt = (pt, zone) => ((zones()[zone] || []).find((z) => inside(pt, z)) || [])[5] || 'R';

  // ======== the mood (spec §1.4, §1.5): a stroke adds the part's gain for the cat's character, half of what of it goes past 50 (raise);
  // past each mark — 30, 50, 70, 85 and where it rolls over (95 for one that never does), lowest first — it answers and a heart fills at its
  // foot, each 1.5 s at least after the last (one due sooner waits its turn: B8); it takes them back only 5 under each; left 2 s, it falls 3
  // a second to where it began (its floor) — asleep on the 座布団, not at all (R15) ========
  const MARKS = [30, 50, 70, 85, 'roll'];
  const rollAt = (ch) => (Number.isFinite(ch.roll) ? ch.roll : 95), markAt = (ch, k) => (k === 'roll' ? rollAt(ch) : k);
  const raise = (g) => { const m = cur.st.mood, to = m + g; return g <= 0 || to <= 50 ? to : m >= 50 ? m + g / 2 : 50 + (to - 50) / 2; };
  function setMood(v, how) {   // how: 'fall' (its fall: no new wait for it), 'set' (tests: its marks at once)
    const me = cur; me.st.mood = Math.max(0, Math.min(100, v));
    if (how !== 'fall') after(2000, fall, 'fall');
    marks(how === 'set');
  }
  function marks(now) {
    const me = cur; let rose = false, wait = false;
    MARKS.slice().sort((a, b) => markAt(me.ch, a) - markAt(me.ch, b)).forEach((k) => {
      if (cur !== me || (k === 'roll' && !free())) return;   // in a box, on a cushion: its roll kept till it is out
      const at = markAt(me.ch, k), was = Boolean(me.on[k]), is = was ? me.st.mood >= at - 5 : me.st.mood >= at;
      if (is === was) return;
      if (!is) { me.on[k] = false; if (k === 'roll') roll(false); return; }
      if (!now && (rose || since(me.markAt) < T(1500))) { wait = true; return; }   // not yet: 1.5 s after the last
      me.on[k] = true; me.markAt = performance.now(); rose = true; rise(k);
    });
    if (cur !== me) return;
    if (wait) after(1500 - since(me.markAt) / pace, marks, 'mark');
    hearts(); look();
  }
  function fall() { const me = cur; if (me.st.leaving || me.st.mood <= me.floor || (me.asleep && me.st.pose === 'zabuton')) return; setMood(Math.max(me.floor, me.st.mood - 1), 'fall'); after(1000 / 3, fall, 'fall'); }
  // the hearts at its foot: one a mark reached
  function hearts() {
    const me = cur, n = MARKS.filter((k) => me.on[k]).length, box = me.el.querySelector('.nade-hearts'); if (!box) return;
    box.setAttribute('aria-label', `心情 ${n}/5`); [...box.children].forEach((h, i) => h.classList.toggle('on', i < n));
  }
  // ======== the bond (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §4; NK, js/71z_nk.js): its paws (0–5)
  // as prints in the title row (got: the one just given — its bounce, CSS: none with motion reduced). A paw asked for (NK.earn: one a day, at
  // its 70 risen this card — r70, kept for the card as its mood falls back —, the fifth with its 最愛 played and its condition met this card:
  // NADE_GOODS.needs, a condition of its own met found out here) as the 70 rises, at each play and as a condition is met with no play
  // (だいきち's 10 s: kit.earn); none once it walks off (one given before is kept, R9). Given: its print filled, a chime, its word. None at
  // its first 70 in a card (first; the screen review round 2): why (NK.why — today's given, the fifth's needs), its word 3 s ========
  function prints(got) {
    const box = cur.el.querySelector('.nade-bond'), n = NK.paws(cur.id);
    box.setAttribute('aria-label', `なかよし ${n}/5`); box.querySelectorAll('.nade-print').forEach((p, i) => { p.classList.toggle('nade-on', i < n); p.classList.toggle('nade-got', Boolean(got) && i === n - 1); });
  }
  function earn(first) {
    const me = cur; if (!me || me.st.leaving) return;
    const { fav, cond, met } = NADE_GOODS.needs(), s = { r70: me.r70, fav, cond }; if (met) NK.found(me.id, 'cond');
    const r = NK.earn(me.id, s), w = !r && first && NK.why(me.id, s);
    if (r) { prints(true); playSfx('up'); bondWord(TOWN.NK.label[r]); } else if (w) bondWord(TOWN.NK.label[w], 3000);
  }
  // its word (R17): なかよし — the fifth, だいすき (TOWN.NK.label), its Chinese with 中文 on — its own, up 2 s (why none came: ms, 3 s), nothing
  // moved for it, no pop or part's name over it; a new one takes the last one's place. Upright in the stage's top-left corner, its sky (the
  // screen review: under the prints it hid the kind line's start), or just under the pill where it would cover it there (place); a phone held
  // sideways (SIDE: the card's own layout, css) under the prints and 手帳, in the middle of the right column (the title's)
  const SIDE = '(orientation: landscape) and (max-height: 499px)';
  function bondWord([ja, zh], ms = 2000) {
    const side = Boolean(window.matchMedia && matchMedia(SIDE).matches), el = document.createElement('span');
    cur.el.querySelectorAll('.nade-bond-label').forEach((e) => e.remove());
    el.className = 'nade-bond-label'; el.setAttribute('aria-hidden', 'true'); el.innerHTML = `<b lang="ja">${ruby(ja)}</b><small class="nade-label-zh" lang="zh-Hant">${esc(zh)}</small>`;
    el.style.animationDuration = `${ms / 1000}s`; cur.el.querySelector(side ? '.nade-title' : '.nade-stage').appendChild(el); place(); after(ms, () => el.remove());
  }
  function place() { const w = cur.el.querySelector('.nade-stage > .nade-bond-label'), p = cur.el.querySelector('.nade-hint:not([hidden])'), q = p && boxIn(p, cur.stage); if (!w) return; w.style.top = ''; if (q && meets(boxIn(w, cur.stage), q)) w.style.top = `${Math.ceil(q[3]) + 4}px`; }
  // the pill over the stage (the screen review round 2): 「摸摸看」 (TRY) till the first touch, or a good's tip as NADE_GOODS has it (t: up till
  // that good first works in this card; none: TRY again on a stage never touched, else hidden)
  const TRY = '摸摸看', tip = (t) => { const el = cur.el.querySelector('.nade-hint'); el.textContent = t || TRY; el.classList.toggle('nade-tip', Boolean(t)); el.hidden = !t && cur.touched; place(); };
  // 「手帳」 tapped: the notebook at its page over the card (NK.book; CSS: the modal over it), the card inert under it — no Tab to its 「またね」,
  // no key on it — its own timers running on; shut however (its 關閉, the backdrop, Escape; a page turned is no shutting), the card as it was
  // and 手帳 in focus again
  function book(me, bk) {
    NK.book(me.id); if (!modalOpen() || me.book) return;
    me.el.inert = true;
    me.book = new MutationObserver(() => { if (modalOpen()) return; me.book.disconnect(); me.book = null; me.el.inert = false; if (cur === me) bk.focus({ preventScroll: true }); });
    me.book.observe(document.getElementById('modalRoot'), { childList: true });
  }
  // past a mark: 30 — ゴロゴロ (its eyes half shut, the purr's start); 50 — the hearts rising off its head; 70 — it kneads (a paw it had
  // turned up put down for it: look), blinks slowly now and then, and a paw is asked for (earn); 85 — one スリスリ; its roll (ゴロン). A chatty
  // cat meows at 50, 70 and 85 (ニャー), a kitten too (ミャッ)
  function rise(k) {
    const me = cur;
    if (k === 30) pop('goro', atHead(70, 12));
    if (k === 50) heart();
    if (k === 70) { if (me.fx.paws === 'up' || me.fx.paws === 'upR') { delete me.fx.paws; stop('fx-paws'); set('press', false); } blinkSoon(); const first = !me.r70; me.r70 = true; earn(first); }
    if (k === 85) suri();
    if (k === 'roll' && Number.isFinite(me.ch.roll)) roll(true);
    if ((me.cat.char === 'chatty' || me.kit) && (k === 50 || k === 70 || k === 85)) meow();
  }
  // what shows, from the mood's marks, and what a moment holds (fx: a reaction's eyes, ears, mouth, tail, paws, chin); at rest its own
  // (rest); a sleeper woken, or drowsy, its eyes half shut; from 70 its paws kneading when nothing else holds them and it is not crouched
  // (the teaser) — ふみふみ as it starts (not again for a kneading taken up again within 6 s)
  function look() {
    const me = cur, on = me.on, fx = me.fx, knead = !fx.paws && Boolean(on[70]) && me.st.pose !== 'crouch';
    eyes_(fx.eyes || (me.asleep ? 'shut' : on[50] ? 'squint' : on[30] || me.woke ? 'half' : 'rest'));
    ears_(fx.ears || 'rest'); mouth_(fx.mouth || 'rest'); tail_(fx.tail || 'sway'); paws_(fx.paws || (knead ? 'knead' : 'rest')); set('chin', Boolean(fx.chin)); set('blush', Boolean(on[50]));
    if (knead && !me.kneads && ready('fumi', 6000)) { const p = (zones().paw || [])[0]; pop('fumi', p ? [p[0], p[1]] : atHead(-60, 40)); }
    me.kneads = knead;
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
  // from 70 a slow blink now and then — never while it is busy (the trap, a swat, a bite, a grab) or its ears are flat (B9); true if it blinked
  function slowBlink() {
    const me = cur, fx = me.fx;
    if (!me.on[70] || me.st.leaving || fx.eyes || me.busy || fx.ears === 'flat' || ['grab', 'swat'].includes(fx.paws) || fx.mouth === 'bite') return false;
    hold('eyes', 'blink', 450); return true;
  }
  function blinkSoon() { after(3600 + Math.random() * 900, () => { if (!cur.on[70] || cur.st.leaving) return; slowBlink(); blinkSoon(); }, 'blink'); }
  function meow() { SND.play('meow', cur.kit ? { rate: 1.5 } : undefined); hold('mouth', 'meow', 600); pop(cur.kit ? 'mya' : 'nya', atHead(66, -60)); }
  // its head held turned (deg: a nuzzle's lean, ツーン's turn away, こてん's tilt) for ms, the finger not followed meanwhile; then what comes
  // after it (then), else its head after the finger again. One turn at a time: a new one takes the place of the last
  function turnHead(deg, ms, then) {
    const me = cur; me.bump = deg; lean(deg);
    after(ms, () => { me.bump = 0; if (then) then(); else follow(me.ptr && me.ptr.in ? me.ptr.at : null); }, 'turn');
  }
  // スリスリ: one head-bump against the finger (its head leant over to it, pushed at it: CSS), its tail up and quivering; then (then) what
  // comes after it
  function suri(then) {
    const me = cur, [hx, hy] = atHead(0, 0), p = me.ptr ? me.ptr.at : me.lastAt || [hx + 80, hy - 30], dx = p[0] - hx, dy = p[1] - hy, d = Math.hypot(dx, dy) || 1, g = catG();
    pop('suri', atHead(dx < 0 ? -64 : 64, -66)); hold('tail', 'up', 1500);
    g.style.setProperty('--nade-bx', `${f1(dx / d * 12)}px`); g.style.setProperty('--nade-by', `${f1(dy / d * 12)}px`);
    g.classList.remove('nade-suri'); void g.getBoundingClientRect(); g.classList.add('nade-suri'); after(900, () => g.classList.remove('nade-suri'), 'suri');
    turnHead(dx < 0 ? -8 : 8, 900, then);
  }
  // ツーン (ぎん): its head turned away from the finger (at), its eyes shut, a pout, 1.4 s
  function snub(at) {
    const away = at && at[0] > atHead(0, 0)[0] ? -8 : 8;
    hold('eyes', 'shut', 1400); hold('mouth', 'pout', 1400); pop('tsun', atHead(away * 8, -66)); turnHead(away, 1400);
  }
  // onto its back (へそ天: ゴロン) or back into the loaf — not in a box nor on a cushion; the finger under it finds what is there now
  function roll(on) {
    const me = cur, g = catG(); if (on === (me.st.pose === 'belly') || !free()) return;
    stop('belly'); if (me.ptr) { me.ptr.zone = null; me.ptr.group = null; }
    g.classList.remove('nade-rolling'); void g.getBoundingClientRect(); g.classList.add('nade-rolling'); after(500, () => g.classList.remove('nade-rolling'), 'rolling');
    pose(on ? 'belly' : 'loaf');
    if (on) pop('goron', atHead(-60, -60));
  }
  // its back legs kicking, twice (ケリケリ; CSS: nade-hind)
  function kick() { const g = catG(); g.classList.remove('nade-kick'); void g.getBoundingClientRect(); g.classList.add('nade-kick'); pop('keri', atHead(-60, 60)); after(900, () => g.classList.remove('nade-kick'), 'kick'); }

  // ======== what it does as it is touched ========
  // a stroke on a part (k: the back's with the fur 1.5, against it a half — with the brush out, against it a dislike: NADE_GOODS.brushed, its
  // tufts with it): its gain by the cat's character, half past 50; then a tick in the hand while it purrs, ちゃちゃ's bell, おもち's fur, its chin up in bliss; ぎん counts them (run)
  function stroke(zone, k = 1) {
    const me = cur, like = likes(me.ch, zone);
    if (me.busy || me.asleep || me.st.leaving) return;
    if (like === 'disliked' || NADE_GOODS.brushed(zone, k, me.lastAt) === 'against') { dislike(zone, me.lastAt); return; }
    me.strokes++;
    if (me.cat.char === 'tsundere' && run()) return;
    setMood(raise(((like === 'liked' && me.ch.like) || GAIN[like]) * k));
    if (cur !== me) return;
    buzz();
    if (me.cat.own === 'chirin' && zone === 'head') ding();
    if (me.cat.own === 'fuwa' && (zone === 'head' || zone === 'back') && ready('fuwa', 1500)) pop('fuwa', me.lastAt);
    if (zone === 'chin' && like !== 'neutral' && me.st.mood >= 70) bliss();
  }
  // ぎん's run (B7): a stroke under 3 s after the last goes on it, the fifth walks it off (プイッ); a pause of 3 s or more begins it again —
  // and once a card the first stroke after one, its mood 30 or more, it leans into the finger instead (スリスリ, 10 up), then turns its head
  // away (ツーン). True if it took the stroke
  function run() {
    const me = cur, r = me.run, paused = r.at > 0 && since(r.at) >= T(3000);
    if (!r.at || paused) r.n = 0;
    r.n++; r.at = performance.now();
    if (r.n >= 5) { leave(me.lastAt); return true; }
    if (!paused || me.leant || me.st.mood < 30) return false;
    me.leant = true; setMood(raise(10)); if (cur === me) suri(() => snub(me.lastAt));
    return true;
  }
  // a tick in the hand (navigator.vibrate, Android) for a stroke while it purrs (0.3 or more), 150 ms at least between; none where there is
  // no such thing, none with motion reduced
  function buzz() {
    const me = cur, t = performance.now();
    if (me.still || me.st.purr < 0.3 || typeof navigator.vibrate !== 'function' || t - me.buzzAt < 150) return;
    me.buzzAt = t; try { navigator.vibrate(8); } catch (e) { /* not allowed here */ }
  }
  // ちゃちゃ's bell, its head stroked: チリン and its sound (the small bell's file, made a quarter lower: played at its own pitch again), the
  // bell swung (CSS: nade-ding), once a second at most
  function ding() {
    const g = catG(); if (!ready('ding', 1000)) return;
    pop('chirin', atHead(-60, 70)); SND.play('suzu', { vol: 0.5, rate: 4 / 3 });
    g.classList.remove('nade-ding'); void g.getBoundingClientRect(); g.classList.add('nade-ding'); after(600, () => g.classList.remove('nade-ding'), 'ding');
  }
  // its chin stroked from 70 by one that likes it there: chin up, its eyes shut (うっとり as it lifts it), till 1.6 s after the last such stroke
  function bliss() { if (!cur.fx.chin) pop('uttori', atHead(-66, -60)); hold('chin', true, 1600); }
  // the finger on a part: its name where it is the first time a close-up; then what it does for it — a part it dislikes, at once; an ear
  // flicks (ピクッ); the nose sniffs (くんくん; one time in five, クシュン); a paw (pawTouch); its pads squish while pressed (ぷにぷに); its
  // belly, on its back, waited on 1.2 s; and ぶち, on a part it likes, tilts its head (こてん)
  function touch(zone, at, quiet) {
    const me = cur;
    if (!me.seen[zone]) { me.seen[zone] = true; label(zone, at); }
    if (zone === 'pads') set('press', true);
    if (quiet || me.busy || me.st.leaving) return;
    if (likes(me.ch, zone) === 'disliked') { dislike(zone, at); return; }
    if (zone === 'ear' && ready('ear', 600)) { hold('ears', 'flick' + sideAt(at, 'ear'), 320); pop('piku', at); }
    if (zone === 'nose' && ready('nose', 1000)) { const sneeze = Math.random() < 0.2; pop(sneeze ? 'kushun' : 'kunkun', at); if (sneeze) { hold('eyes', 'shut', 400); hold('mouth', 'meow', 400); } }
    if (zone === 'paw') pawTouch(at);
    if (zone === 'pads') { keepUp(); if (ready('puni', 500)) pop('puni', at); }
    if (zone === 'belly' && me.st.pose === 'belly') after(1200, bellyHold, 'belly');
    if (me.cat.own === 'koten' && likes(me.ch, zone) !== 'neutral') koten();
  }
  // the top of a paw touched (C4, B15): from 50 one neither chatty nor ぎん turns it up, its pads showing; under that a kitten grabs the
  // finger and nips it (its pounce); ぎん pulls it away (ツーン); the rest pull it back (サッ), as neutral as that. A chatty cat's: a dislike
  function pawTouch(at) {
    const me = cur, side = sideAt(at, 'paw'); if (!ready('paw', 900)) return;
    if (me.st.mood >= 50 && me.cat.char !== 'tsundere') { me.fx.paws = side === 'R' ? 'upR' : 'up'; look(); keepUp(); return; }
    if (me.kit) { pounce(); return; }
    const g = catG(); g.dataset.pull = side.toLowerCase(); after(400, () => { delete g.dataset.pull; }, 'pull');   // drawn tucked a moment (CSS)
    if (me.cat.char === 'tsundere') snub(at); else pop('sa', at);
  }
  // a paw turned up stays so 2.5 s, on while the finger is on its pads; down again, its pads unsquished
  function keepUp() {
    const me = cur, k = me.fx.paws; if (k !== 'up' && k !== 'upR') return;
    after(2500, () => { if (me.ptr && me.ptr.zone === 'pads') { keepUp(); return; } if (me.fx.paws === k) { delete me.fx.paws; set('press', false); look(); } }, 'fx-paws');
  }
  // a part it dislikes (the tail, for every cat; ぎん's back and belly too): its tail thumps twice (パタンパタン) — a chatty cat's paw: a swat
  // at the finger (ペシッ) — its ears go flat 1.5 s, no squint nor kneading meanwhile, its mood falls 15; taken to 0 it walks off
  function dislike(zone, at) {
    const me = cur; if (since(me.huffAt) < T(700)) return;   // one huff at a time
    me.huffAt = performance.now();
    if (zone === 'paw') { me.busy = true; hold('paws', 'swat', 700); hold('mouth', 'meow', 700); pop('peshi', at); SND.play('pon'); after(700, () => { me.busy = false; }); }
    else { hold('tail', 'thump', 700); hold('paws', 'rest', 1500); pop('patan', atTail()); }
    hold('ears', 'flat', 1500); hold('eyes', 'rest', 1500);
    setMood(me.st.mood - 15);
    if (cur === me && me.st.mood <= 0) leave(at);
  }
  // a sleeper's first touch, anywhere (at): ピクッ — awake, its eyes half open, its すやすや gone; 15 (no lower than it was: asleep on the
  // 座布団), and no lower from then on (a sleepy one sweet from then); now and then a yawn (ふわぁ)
  function wake(at) {
    const me = cur; me.asleep = false; me.woke = true; me.floor = Math.max(me.floor, 15); if (me.zz) { me.zz.remove(); me.zz = null; }
    pop('piku', at); setMood(Math.max(me.st.mood, 15));
    if (cur === me && Math.random() < 0.4) after(600, () => { hold('mouth', 'yawn', 1200); hold('eyes', 'shut', 1200); pop('fuwaa', atHead(-70, -20)); }, 'yawn');
  }
  // its belly held 1.2 s, on its back, by its character
  function bellyHold() {
    const me = cur, p = me.ptr; if (me.st.pose !== 'belly' || me.busy || me.st.leaving || !p || p.zone !== 'belly') return;
    ({ love, trap, swat, play }[me.ch.belly] || (() => {}))();
  }
  // loved: all of the purr, the mood up as for a loved part
  function love() { const me = cur; me.full = true; setMood(raise(GAIN.loved)); }
  // the trap (a sweet cat, a sleeper): its paws clamp the finger, its back legs kick twice, カプッ; it rolls back into the loaf at 45 and
  // licks a paw 2 s (照れ隠し)
  function trap() {
    const me = cur; me.busy = true; me.held = true;
    hold('paws', 'grab', 1300); hold('mouth', 'bite', 1000); kick();
    pop('kapu', atHead(34, -70)); SND.play('pon');
    after(1300, () => { me.busy = false; me.held = false; setMood(45); if (cur !== me) return; hold('paws', 'up', 2000); hold('mouth', 'lick', 2000); });
  }
  // a chatty cat's swat (ペシッ), a meow's open mouth, its ears flat and its own eyes (no ^ ^ under them): back into the loaf at 40
  function swat() {
    const me = cur; me.busy = true;
    hold('paws', 'swat', 700); hold('mouth', 'meow', 700); hold('ears', 'flat', 900); hold('eyes', 'rest', 900); pop('peshi', atHead(40, -70)); SND.play('pon');
    after(700, () => { me.busy = false; setMood(40); });
  }
  // a kitten's play: its back legs kick, カプッ; still on its back, the finger still there: again
  function play() {
    const me = cur; me.busy = true;
    kick(); hold('mouth', 'bite', 700); pop('kapu', atHead(44, -60)); SND.play('pon');
    after(800, () => { me.busy = false; onBelly(); });
  }
  const onBelly = () => { const p = cur.ptr; if (p && p.zone === 'belly' && cur.st.pose === 'belly') after(1200, bellyHold, 'belly'); };   // the finger still on it: waited on again
  // the finger held still: a kitten stares at it (wide eyes) and, 0.7 s on, pounces if it is within reach of its paws — its paws clamp it,
  // カプッ — and again while it stays so; from 85 any cat licks a finger resting on its chin or nose (ペロッ), now and then
  const reach = () => { const me = cur, p = me.ptr; return Boolean(p && p.in && !me.busy && !me.st.leaving && NADE_ART.reach(me.id, me.st, p.at)); };   // (the teaser's feathers too: NADE_GOODS)
  function still() {
    const me = cur;
    if (me.kit) { if (me.fx.eyes === 'wide' && !me.busy) { delete me.fx.eyes; look(); } after(300, () => { if (reach()) hold('eyes', 'wide', 1600); }, 'stare'); }
    after(700, () => {
      const p = me.ptr; if (!p || !p.in || me.busy || me.st.leaving) return;
      if (me.kit && reach()) pounce();
      else if (me.st.mood >= 85 && (p.zone === 'chin' || p.zone === 'nose')) { if (ready('pero', 1600)) { hold('mouth', 'lick', 900); pop('pero', p.at); } still(); }
    }, 'still');
  }
  function pounce() {
    const me = cur, [x, y] = NADE_ART.grab(me.id, me.st); me.busy = true; me.held = true; stop('belly');
    hold('paws', 'grab', 1100); hold('mouth', 'bite', 900); hold('eyes', 'wide', 1100);
    pop('kapu', [x + 30, y - 48]); SND.play('pon');
    after(1100, () => { me.busy = false; me.held = false; if (me.ptr) { still(); onBelly(); } });
  }
  // ぶち: its head tilted further over (こてん) a moment, 3 s at least between
  function koten() {
    const me = cur; if (me.busy || me.st.pose !== 'loaf' || !ready('koten', 3000)) return;
    pop('koten', atHead(-64, -66)); turnHead(-8, 900);
  }
  // walking off (B9): its ears flat, a pout, its eyes away from the finger (at: where it is now) — プイッ — and a moment on it turns and
  // walks off the stage (スタスタ, 1.2 s), the look kept to the end (what it held before let go of, not run out); the card closes once it
  // is gone
  function leave(at) {
    const me = cur, g = catG(); if (me.st.leaving) return;
    me.st.leaving = true; me.busy = true; me.held = false; me.full = false; me.ptr = null;
    NADE_GOODS.leaving();   // out of its box, off its cushion first, the good back in the tray: none carried off
    ['still', 'stare', 'belly', 'heart', 'blink', 'fall', 'turn', 'mark', 'yawn'].concat(Object.keys(me.keys).filter((k) => k.startsWith('fx-'))).forEach(stop);
    me.el.querySelector('.nade-ok').disabled = true;
    const away = at && at[0] > atHead(0, 0)[0] ? -1 : 1;
    me.fx = { ears: 'flat', mouth: 'pout', eyes: 'side', paws: 'rest' }; me.bump = 0; lean(0);
    if (!ownGlance()) { me.st.look = [away * 5, 1]; NADE_ART.look(me.svg, me.st.look); }
    look(); ring();
    pop('pui', atHead(away * 60, -86));
    after(500, () => { pop('suta', atHead(away * 60, -40)); g.classList.add('nade-leave'); after(1200, () => { g.classList.add('nade-gone'); after(300, () => close('left')); }); });
  }

  // ======== the finger: a soft ring where it is on the stage (ring); its head toward it (from 50, up to 8°; a kitten's always) and its eyes
  // after it (not ぎん's), a mouse's hover as well ========
  function ring() {
    const me = cur, r = me && me.el.querySelector('.nade-ring'); if (!r) return;
    const p = !me.st.leaving && me.ptr && me.ptr.in ? me.ptr.at : null;
    r.hidden = !p; if (p) { r.style.left = `${f1(p[0] / 3.6)}%`; r.style.top = `${f1(p[1] / 4.4)}%`; }
  }
  function follow(pt) {
    const me = cur; if (me.st.leaving || me.bump) return;
    if (!pt) { if (me.st.tilt) lean(0); gaze(null); return; }
    if (me.kit || me.on[50]) { const [hx] = NADE_ART.head(me.id, me.st); lean(me.st.tilt + (8 * Math.max(-1, Math.min(1, (pt[0] - hx) / 90)) - me.st.tilt) * 0.3); } else if (me.st.tilt) lean(0);
    gaze(pt);
  }

  // ======== the finger (spec §1.4): pressed on the stage (held to it: setPointerCapture), moved, lifted or cancelled anywhere — or a
  // mouse's button found up (let go outside the window), or the window left ========
  function down(e) {
    const me = cur; if (me.st.leaving || me.ptr || e.isPrimary === false || e.button > 0) return;
    e.preventDefault();
    try { e.currentTarget.setPointerCapture(e.pointerId); } catch (err) { /* a pointer the browser no longer holds */ }
    const at = stageXY(e.clientX, e.clientY), hint = me.el.querySelector('.nade-hint'); me.touched = true;
    if (hint && !hint.classList.contains('nade-tip')) hint.hidden = true;   // 「摸摸看」 till the first touch (a good's tip: till it works, tip)
    if (NADE_GOODS.held() && NADE_GOODS.down(at, e)) return;   // a good in the hand takes the finger (one set down only looks)
    me.ptr = { id: e.pointerId, at, zone: null, group: null, ways: {}, still: at, in: true };
    const woke = me.asleep;
    if (woke) wake(at);
    if (cur !== me) return;
    track(at, woke); still(); look();
  }
  // the finger here now: the part under it (its name, what it does, as it gets there) and its way along it — the head's parts one part for
  // this (the stroke the one most of the way was on; the step from one onto the next counted), a part left under 0.3 s ago taken up where
  // it was (ways: by part; off: when left)
  function track(at, quiet) {
    const me = cur, p = me.ptr, last = p.at, on = at[0] >= 0 && at[0] <= 360 && at[1] >= 0 && at[1] <= 440, zone = on ? zoneAt(at) : null, g = zone && groupOf(zone), t = performance.now();
    p.in = on;
    if (zone !== p.zone) {
      const across = g && g === p.group;
      if (p.zone === 'belly') { stop('belly'); me.full = false; purr(); }   // the full purr is the belly's
      if (p.zone === 'pads') set('press', false);
      if (p.group && p.group !== g) p.ways[p.group].off = t;
      if (g && g !== p.group) { const w = p.ways[g]; p.ways[g] = w && w.off && t - w.off < T(300) ? Object.assign(w, { off: 0 }) : { n: 0, by: {}, w: 0, off: 0 }; }
      p.zone = zone; p.group = g;
      if (zone) touch(zone, at, quiet);
      if (across && cur === me && me.ptr === p) along(p, zone, at[0] - last[0], at[1] - last[1], at);
    } else if (zone) along(p, zone, at[0] - last[0], at[1] - last[1], at);
    if (cur !== me || me.ptr !== p) return;
    p.at = at; me.lastAt = at;
    if (Math.hypot(at[0] - p.still[0], at[1] - p.still[1]) > 4) { p.still = at; still(); }
    follow(on ? at : null); ring();
  }
  // the way along a part (dx, dy) counted on it — on the back with its fur (its fur lies down and out from its middle: a way more down-or-out
  // than up-or-in 1.5 times, else a half); a stroke for the part most of it was on as there is enough of it (30 units a small part, else 60)
  function along(p, zone, dx, dy, at) {
    const w = p.ways[p.group], d = Math.hypot(dx, dy); if (!w || !d) return;
    w.n += d; w.by[zone] = (w.by[zone] || 0) + d;
    w.w += zone === 'back' ? d * ((sideAt(at, 'back') === 'L' ? -dx : dx) + dy >= 0 ? 1.5 : 0.5) : d;
    const lead = Object.keys(w.by).reduce((a, k) => (w.by[k] > w.by[a] ? k : a)), need = SMALL.includes(lead) ? 30 : 60;
    if (w.n < need) return;
    const k = w.w / w.n; w.n -= need; w.w = w.n * k; w.by = { [zone]: w.n };
    stroke(lead, k);
  }
  function moved(e) {
    const me = cur, p = me.ptr;
    if (NADE_GOODS.held() && NADE_GOODS.move(stageXY(e.clientX, e.clientY), e)) return;
    if (!p) { if (e.pointerType === 'mouse' && me.stage.contains(e.target) && !me.st.leaving) follow(stageXY(e.clientX, e.clientY)); return; }   // a mouse going by: its eyes after it
    if (e.pointerId !== p.id) return;
    if (e.pointerType === 'mouse' && !(e.buttons & 1)) { lift(); return; }
    track(stageXY(e.clientX, e.clientY));
  }
  function lift(e, goods) {   // (goods: let go of by NADE_GOODS itself — kit.drop: not handed back to it)
    if (!goods && NADE_GOODS.held() && NADE_GOODS.up(e ? stageXY(e.clientX, e.clientY) : null, e)) return;
    const me = cur, p = me && me.ptr; if (!p || (e && e.pointerId !== p.id)) return;
    if (p.zone === 'belly') stop('belly');
    me.ptr = null; me.full = false; stop('still'); stop('stare'); set('press', false);
    if (me.fx.eyes === 'wide' && !me.busy) delete me.fx.eyes;
    follow(null); ring(); look();
  }

  // ======== the goods (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §6.1, §10a): NADE_GOODS (js/71z_nade_
  // goods.js) plays them with this kit of the card's — its state, parts, words, mood (through raise: its marks answer), timers, eyes, its head
  // turned (turnHead), a roll, a kick, all of its purr (R15: as a loved belly's, a tick in the hand where it may), a sleeper woken or put to
  // sleep, the finger it pets with let go of (drop) —, each a no-op once the card is gone; headBox: the face's box as drawn now (NADE_ART.face);
  // headParts: the head's parts' names; played: a play's mood (§4.3: its 最愛 +20, liked +10, its dislike −10; the treat +15, +25 its 最愛),
  // what that finds out (NK), then a paw asked for (earn: the bond); earn: one asked for as a condition is met with no play ========
  function kitOf(me) {
    const on = (f) => (...a) => (cur === me ? f(...a) : undefined), id = me.id;
    return { id, ch: me.ch, stage: me.stage, layer: me.svg.querySelector('.nade-goods'), still: me.still, headParts: HEAD, st: () => me.st, T, set: on(set), hold: on(hold), pop: on(pop), label: on(label),
      after: on(after), stop: on(stop), ready: on(ready), zoneAt: on((at) => zoneAt(at)), headBox: on(() => NADE_ART.face(id, me.st)), follow: on(follow), turn: on(turnHead), roll: on(roll), kick: on(kick),
      purr: on(() => { me.full = true; purr(); buzz(); }), mood: on((d) => setMood(d > 0 ? raise(d) : me.st.mood + d)), asleep: () => me.asleep, wake: on((at) => { if (me.asleep) wake(at); }), sleep: on(sleep), drop: on(() => lift(null, true)),
      played: on((g, how) => { const fav = (NK.CATS[id] || {}).fav === g; setMood(how === 'hate' ? me.st.mood - 10 : raise(g === 'oyatsu' ? (fav ? 25 : 15) : fav ? 20 : 10)); NK.tried(id, g); if (how === 'hate') NK.found(id, 'hate'); else if (fav) NK.found(id, 'fav'); earn(); }),
      earn: on(() => earn()), tip: on(tip) };   // (tip: the pill's words for the good taken, or none)
  }
  // asleep again (on the 座布団): its eyes shut, すやすや up till a touch wakes it
  function sleep() { const me = cur; me.asleep = true; look(); if (!me.zz) me.zz = pop('suya', atHead(70, -40), { stay: true }); }

  // ======== opening and closing ========
  // a toast up now (toast()): what it says, else ''. While a close-up is open toasts are out of sight (CSS: over its title on a small
  // phone); the last one up as it opens or while it is open (CRUISE's word of the day) is kept and shown again, 3 s, as it shuts
  const toastUp = () => { const t = document.getElementById('toast'); return t && t.classList.contains('show') ? t.textContent : ''; };
  const HRT = `<svg class="nade-hrt" viewBox="-12 -13 24 20" aria-hidden="true"><path d="${NADE_ART.HEART}"/></svg>`;
  const PRINT = NK.PAW.replace('<svg ', '<svg class="nade-print" ');   // a paw print: the notebook's (NK.PAW)
  function open(yard, id, o = {}) {
    const cat = CATS[id]; if (!cat || !yard || !yard.isConnected) return;
    if (document.querySelector('.eat-scene, .talk-card')) return;   // not over the 円 screens or a talk
    const kept = (cur && cur.toast) || toastUp();   // CRUISE's word of the day; or the one a card it replaces kept
    if (cur) end();   // one already open: replaced quietly
    const nm = LN('name')[id] || [id, ''], kind = LN('kind')[cat.kind] || [cat.kind, ''], still = calm(), ch = CHAR[cat.char] || SWEET, zh = [nm[1], kind[1]].filter(Boolean).join('・');
    // as it is in its scene as it is tapped (B2, B3, C5): drawn asleep there (猫島's curled up, nj-curl, or asleep at home, nj-asleep; the
    // town's sleepers always), asleep — its mood 0; a sleeper awake there, drowsy — 15; みかん belly-up at home, on its back at its roll;
    // its floor where it begins. Opened in the yard (o.at, 2026-12-03, spec §6.3: an adopted cat), as it is drawn there and over the yard
    const at = o.at || cat.place, part = inScene(at, id, yard), drawn = part && part.querySelector('.nj-cat'), asleep = drawn ? drawn.matches('.nj-curl, .nj-asleep') : cat.char === 'sleepy';
    const drowsy = !asleep && cat.char === 'sleepy', belly = id === 'chatora' && !asleep && Boolean(drawn) && drawn.matches('.nj-home'), mood = asleep ? 0 : drowsy ? 15 : belly ? rollAt(ch) : ch.start;
    const el = document.createElement('div'); el.className = 'nade-scene' + (still ? ' nade-still' : '');
    // its title row: its name, its kind under it, its bond's five prints and — みお met — 「手帳」 (the notebook at its page: NK.book)
    el.innerHTML = `<div class="nade-card" role="dialog" aria-modal="true" aria-label="摸貓"><div class="nade-title"><p class="nade-name" lang="ja">${esc(nm[0])}</p><p class="nade-kind"><span lang="ja">${ruby(kind[0])}</span><span class="nade-tzh" lang="zh-Hant">${esc(zh)}</span></p>
        <p class="nade-bond" role="img">${PRINT.repeat(5)}</p>${NK.met() ? `<button type="button" class="nade-book" lang="ja" aria-label="ねこ手帳">${NK.pic('techo')}手帳</button>` : ''}</div>
      <div class="nade-stage"><svg viewBox="0 0 360 440" role="img" aria-label="${esc(nm[0])}"></svg><div class="nade-floats" aria-hidden="true"></div><div class="nade-pops" aria-hidden="true"></div><div class="nade-labels" aria-hidden="true"></div>
        <span class="nade-ring" hidden></span><span class="nade-hint">${TRY}</span></div>
      <div class="nade-foot"><button type="button" class="zh-btn nade-zh-btn" aria-pressed="false">中文</button><span class="nade-hearts" role="img" aria-label="心情 0/5">${HRT.repeat(5)}</span><button type="button" class="nade-ok" lang="ja">またね</button></div></div>`;
    document.body.appendChild(el);
    cur = { id, cat, at, ch, el, svg: el.querySelector('.nade-stage svg'), stage: el.querySelector('.nade-stage'), uid: `nd${++uidN}`, kit: cat.char === 'kitten', still, zh: false,
      keys: {}, ids: new Set(), on: {}, fx: {}, seen: {}, cool: {}, run: { n: 0, at: 0 }, leant: false, r70: false,
      asleep, woke: drowsy, touched: false, full: false, held: false, busy: false, bump: 0, ptr: null, lastAt: null, strokes: 0, floor: mood,
      huffAt: -1e9, markAt: -1e9, buzzAt: -1e9, loop: null, heard: -1, toast: kept, book: null,
      st: { mood, pose: belly ? 'belly' : 'loaf', eyes: asleep ? 'shut' : 'rest', ears: 'rest', mouth: 'rest', tail: 'sway', paws: 'rest', tilt: 0, look: null, chin: false, press: false, blush: false, peek: false, leaving: false, purr: 0 } };
    draw();
    const me = cur, ok = el.querySelector('.nade-ok'), zb = el.querySelector('.nade-zh-btn');
    NK.saw(id);   // met in a card (Ruling R10: its bond record made)
    const tray = NADE_GOODS.open(kitOf(me)); if (tray) el.querySelector('.nade-foot').before(tray);   // the goods the hero has (none: no tray)
    if (belly) { MARKS.forEach((k) => { me.on[k] = mood >= markAt(ch, k); }); look(); heart(); }   // its marks as it opens, on its back, purring, its hearts rising
    hearts(); prints();
    ok.addEventListener('click', () => { if (cur === me) close('bye'); });
    zb.addEventListener('click', () => { if (cur !== me) return; me.zh = !me.zh; zb.setAttribute('aria-pressed', String(me.zh)); el.classList.toggle('nade-zh-on', me.zh); });
    const bk = el.querySelector('.nade-book'); if (bk) bk.addEventListener('click', () => { if (cur === me) book(me, bk); });   // the notebook over the card, shut back to it
    me.key = (e) => { if (e.key === 'Escape' && cur === me && !modalOpen()) { e.preventDefault(); e.stopPropagation(); close('bye'); } };   // (the notebook up over it: its Escape)
    me.route = () => { if (cur === me) close('route'); };
    me.move = (e) => { if (cur === me) moved(e); }; me.up = (e) => { if (cur === me) lift(e); }; me.blur = () => { if (cur === me) lift(); }; me.vis = () => { if (cur === me) purr(); };
    me.stage.addEventListener('pointerdown', (e) => { if (cur === me) down(e); });
    me.stage.addEventListener('pointerleave', () => { if (cur === me && !me.ptr) follow(null); });
    document.addEventListener('keydown', me.key, true); window.addEventListener('hashchange', me.route);
    document.addEventListener('pointermove', me.move); document.addEventListener('pointerup', me.up); document.addEventListener('pointercancel', me.up);
    window.addEventListener('blur', me.blur); document.addEventListener('visibilitychange', me.vis);
    const te = document.getElementById('toast');   // one put up while it is open: the one kept now
    if (te) { me.toasts = new MutationObserver(() => { const s = toastUp(); if (s) me.toast = s; }); me.toasts.observe(te, { attributes: true, attributeFilter: ['class'], childList: true, characterData: true, subtree: true }); }
    ok.focus({ preventScroll: true });
    if (asleep) me.zz = pop('suya', atHead(70, -40), { stay: true });   // asleep: すやすや till it wakes
    if (cat.own === 'nuku') pop('nuku', atHead(-70, -40));   // ゆず, snug on its towel
    if (belly) pop('goro', atHead(70, 12));   // its purr as it opens
  }
  // the cat's doing in the scene, on the yard on the page now (drawn anew meanwhile: that one), as a tap there plays it (yDo): its part
  // moving for its time by the pose it is in there (PLACE_USE's — 猫島's read it as they are asked: a curled one stirs, a sat one does its
  // sat doing; Task 3's review, hand-off 1), its sound (sound: its goodbye's, not a walk off). Its part: its place's, or the yard's (at)
  const inScene = (at, id, yard) => (at === 'yard' ? YCATS.el(id) : yard.querySelector(`.land [data-fx="${CATS[id].fx}"]`));
  const useOf = (at, cat) => (PLACE_USE[at] || []).find((q) => q.fx === cat.fx) || {};
  function answer(me, cls, ms, sound) {
    const y = document.querySelector('#view .yard'), el = y && y.dataset.place === me.at && inScene(me.at, me.id, y); if (!el || !cls) return;
    yReplay(el, cls, T(ms));
    if (sound && useOf(me.at, me.cat).id) SND.use(me.at, useOf(me.at, me.cat));
  }
  function end() {
    if (!cur) return; const c = cur; cur = null; NADE_GOODS.close();
    c.ids.forEach((id) => { clearTimeout(id); pending.delete(id); }); c.ids.clear();
    if (c.loop) c.loop.stop();
    document.removeEventListener('keydown', c.key, true); window.removeEventListener('hashchange', c.route);
    document.removeEventListener('pointermove', c.move); document.removeEventListener('pointerup', c.up); document.removeEventListener('pointercancel', c.up);
    window.removeEventListener('blur', c.blur); document.removeEventListener('visibilitychange', c.vis);
    if (c.toasts) c.toasts.disconnect();
    if (c.book) c.book.disconnect();   // shut with the notebook still up over it (a route change): nothing to give back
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
    if (how === 'bye') { const u = useOf(me.at, cat), cls = u.fxc; answer(me, cls, u.ms || 1800, true); again(); }
    if (how === 'left') { if (me.id === 'hai') answer(me, 'nj-away', 4200); again(); }
  }
  const now = () => { if (!cur) return null; const r = NADE_ART.resolve(cur.id, cur.st);
    return { id: cur.id, mood: cur.st.mood, pose: r.pose, peek: r.peek, eyes: r.eyes, ears: r.ears, mouth: r.mouth, tail: r.tail, paws: r.paws, fur: r.fur, chin: r.chin, press: r.press, look: r.look, tilt: cur.st.tilt,
      leaving: cur.st.leaving, asleep: cur.asleep, purr: cur.st.purr, hearts: MARKS.filter((k) => cur.on[k]).length, strokes: cur.strokes, bond: NK.paws(cur.id) }; };   // (bond: its paws, 0–5)
  // a part's middle on the screen as it is drawn now (tests: where to touch)
  function spot(zone) { if (!cur) return null; const z = (zones()[zone] || [])[0]; return z ? clientXY(z[0], z[1]) : null; }
  // its face's box on the screen now (tests: pops keep off it)
  function faceBox() { if (!cur) return null; const [x0, y0, x1, y1] = NADE_ART.face(cur.id, cur.st), a = clientXY(x0, y0), b = clientXY(x1, y1); return [a[0], a[1], b[0], b[1]]; }
  // the head's boxes on the screen now (tests: pops keep off all of it)
  const headBoxes = () => (cur ? NADE_ART.headBoxes(cur.id, cur.st).map(([x0, y0, x1, y1]) => { const a = clientXY(x0, y0), b = clientXY(x1, y1); return [a[0], a[1], b[0], b[1]]; }) : null);
  // the internal parts by name, for tests and the screenshots (a page script): the parts, a pop, a label, the mood set at once (its marks
  // with it, none waiting on another), a slow blink asked for now (true if it blinked), a finger down or not, the way the finger has come
  // along the part it is on (n: units; by: on each of its parts), the timers still waiting; the goods' (NADE_GOODS): one taken as its slot is
  // tapped (take, id), the session's counts (session)
  const RUN = { pose, eyes: eyes_, ears: ears_, mouth: mouth_, tail: tail_, paws: paws_, lean, pop, label, stageXY, zoneAt, faceBox, headBoxes,
    mood: (v) => { if (cur) setMood(v, 'set'); }, blink: () => Boolean(cur && slowBlink()), down: () => Boolean(cur && cur.ptr),
    tally: () => { const p = cur && cur.ptr, w = p && p.group && p.ways[p.group]; return w ? { n: w.n, by: Object.assign({}, w.by) } : null; }, timers: () => pending.size,
    goods: (n, ...a) => ({ take: NADE_GOODS.take, session: NADE_GOODS.session }[n] || (() => undefined))(...a) };
  return { open, close, now, CATS, spot, setPace: (k) => { pace = k > 0 ? k : 1; }, run: (n, ...a) => (RUN[n] ? RUN[n](...a) : undefined) };
})();
