'use strict';
// ---------- the cats come home: the yard's adopted cats (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §10) ----------
// Each cat adopted on 猫島 (NK.home(): two at most, in the order they came) lives in the yard (#/outside), drawn as the island draws it
// (NEKO.art: side on, in its own coat) at the island's size against the hero (NEKO.size × yScale × YF): each its own layer — an svg.land, so
// 猫島's nj- CSS moves its parts and plays its doings — z-index 300 − Y with the hero and the wares, its button (PLACE_USE.yard, below) going
// along with it. Its spots: the door step, under the tree, the lawn by the path, beside the mailbox; on the 縁台, by the pond (じーっ at the
// koi as it sits there), beside the stone lantern and the tanuki while those are put out. 2026-12-05 (the yard's cats' day): each lives a day
// of its own, by night as by day — awake a while, then a nap, by turns (its own lengths, by the hour; never both asleep, bar a cuddle), asleep
// curled up where it is or on a resting spot (by night in its bed by the door step), waking with a stretch and a yawn; awake, it blinks,
// looks about, flicks an ear or swishes its tail as it rests, and every 8–20 s does its next thing by its nature (WANT) — an amble over the
// open lawn (stopping to sniff it), a spot, a trot, a wash, a stretch, a yawn, belly up in the sun, 香箱座り, a scratch, a meow, a purr, a
// kitten's pounce, swipe at a butterfly or romp, clawing the tree, a drink at the pond, its island doing; with the other, noses touched (ぎん
// turning away), a kitten's chase, curled up beside one asleep; or it sits by the hero while he stands still. By night it keeps by the door
// step. As the hero comes out of the door or home along a way, the first of them awake and free trots to where he walks in to and sits by him
// there, facing him. A tap walks him over and opens its card over the yard (NADE: at 'yard', spec §6.3); one tapped stops where it is, and is
// kept there while its card is open (one asleep wakes once it is shut). Motion reduced: each put where it is to be, curled up at its spot (by
// night in its bed) — nothing walks, nothing is done, no greeting. The yard drawn anew keeps them where they were (as 猫島's R12: one on its
// way at its way's end, sat down) and a nap going; a ware put away or moved, or put out where one is, it goes to another spot. Every timer and
// frame stops as the yard leaves the page, and while the page is hidden.
const YCATS = (() => {
  const YF = 2.85;   // drawn NEKO.size × yScale(Y) × YF: against the hero as the island's are (こてつ sat beside him there: 0.48 of his height)
  const SPEED = 40, TROT = 140, HOLD = 6000;   // px a second strolling, trotting; how long a tap keeps one the hero's
  const DOOR = [0, 207];   // the door step's foot (the cottage's two stone steps, X ±21 from Y 207 up to the house)
  // the yard's spots by day [X, Y, face] (the hero's units): the door step, under the tree, the lawn by the path, beside the mailbox — 60 px
  // and more apart, off the path (LANE) and the way out at its foot, all in sight from the door on a phone; each nudged along (NUDGE, px)
  // till the button of every cat at home is clear of the taps there (fix round 2: beside the mailbox クロ's 8 px further off it)
  const SPOTS = { door: [-30, 186, 1], tree: [-96, 204, 1], lawn: [-46, 112, 1], mailbox: [104, 146, -1] }, NUDGE = [0, 4, -4, 8, -8, 12, -12, 16, -16];
  // the house's taps a cat's button keeps off (fix round 1, Minor 7), [X0, X1, Y0, Y1]: 進屋 (.sky .house .enter: the house 140 × 130 from Y 218
  // up, drawn 1.15× from its foot's middle, the button 4 px in at its sides and 14 below its top; a pixel to spare) and the mailbox's (.mbox)
  const TAPS = [[-77, 77, 217, 352], [22, 90, 150, 214]];
  // by night each its bed by the door step, within 80 px of it (decision 5): the first home's at the step's side, the second's on the lawn
  // below it — or, a ware put over one, the open lawn nearest it there (BEDS: every 6 px within 78 px of the step), 30 px from the other's;
  // failing all, the nearest open lawn further off
  const BED = [[-30, 186], [-48, 152]];
  // by a ware put out (yardPlaced), in its drawing's units (as big as it is drawn there: yScale): beside it — its drawing's half width, how
  // deep in, how it rests there (by the pond, sat watching the koi) — or on it (the 縁台's seat left of its tea: along it, how high its top).
  // Beside it GAPS px past its side, the first that leaves the buttons clear (low on the lawn a big cat's is wider than 20 px from its middle)
  const BY = { pond: [132, 17, 'sit'], stonelantern: [42, 2, 'curl'], tanuki: [54, 2, 'curl'] }, ON = { engawa: [-50, 48] }, GAPS = [20, 24, 28, 32, 36, 40];
  // each cat's own doing — in its island home pose (だいきち's a curl: awake, it purrs sat), [pose, fxc, ms, sound] (CSS nj-…) — and asleep a stir
  const OWN = { tora: ['curl', 'nj-purr', 2600, 'purr'], mike: ['home', 'nj-meow', 1800, 'meow'], kuro: ['home', 'nj-yawn', 2200, 'meow'], shiro: ['home', 'nj-blink', 2600, 'purr'],
    chatora: ['home', 'nj-roll', 2000, 'purr'], hai: ['home', 'nj-snub', 1400, 'meow'], ko1: ['home', 'nj-bat', 1800, 'meow'], ko2: ['home', 'nj-pounce', 1400, 'meow'], ko3: ['home', 'nj-tumble', 1600, 'meow'] };
  const STIR = ['nj-flick', 'nj-twitch', 'nj-settle'];
  // the butterfly a kitten bats at, sat with a paw up (こてつ's home pose, any kitten's swipe; as on the island it bats the net's float): over
  // its raised paw, its wings beating (yc-) — in the yard's light as all else (hc/hs: its own yellow by day, by night a dim moth, not the one
  // bright thing in the dark yard: re-review, I-2)
  const WING = 'M17 -27 q-7.6 -6.8 -8.8 -.6 q.8 3.6 8.8 .6 Z M17 -27 q7.6 -6.8 8.8 -.6 q-.8 3.6 -8.8 .6 Z';
  const FLY = `<g class="yc-fly"><g class="yc-wing"><path d="${WING}" ${hc('#ffe27a', '#77705e')}/><path d="${WING}" ${hs('#c8962a', '#4a4238')} stroke-width=".6"/>`
    + `<circle cx="12.6" cy="-28.4" r="1.1" ${hc('#e8963a', '#6a5448')}/><circle cx="21.4" cy="-28.4" r="1.1" ${hc('#e8963a', '#6a5448')}/></g><path d="M17 -29.6 v5" ${hs('#5a4632', '#2e2a33')} stroke-width="1"/></g>`;
  // ---- 2026-12-05 (the yard's cats' day) ----
  // awake (up) a while, then asleep (nap), by turns — seconds, its own (だいきち dozes more, a kitten plays more), each length by the hour
  // (HOURLY): early morning and evening up longer and napping less, the early afternoon the other way, the small hours napping longer
  const KITS = ['ko1', 'ko2', 'ko3'], LONG = { up: [60, 180], nap: [60, 120] }, LONGS = { tora: { up: [40, 100], nap: [120, 240] }, kit: { up: [90, 200], nap: [40, 90] } };
  const HOURLY = (h, m) => { const edge = (h >= 5 && h < 8) || (h >= 17 && h < 21), noon = h >= 11 && h < 15; return m === 'up' ? (edge ? 1.3 : noon ? 0.8 : 1) : edge ? 0.7 : noon ? 1.5 : h < 5 ? 1.3 : 1; };
  // its next thing (every 8–20 s, awake, at rest and free), by weight: [the base, each cat's own] — by the hour, and 0 where it cannot be now
  // (weights). An amble to open lawn 60–150 px off (now and then stopping on the way to sniff it); a spot of the yard's; a trot 100–200 px
  // off (twice as often at dusk); washing; a stretch; a yawn; belly up (by day; most at midday); 香箱座り; a scratch; a meow; a purr; a
  // kitten's pounce, swipe at the butterfly, romp with a bit of rope; clawing the tree; a drink while the pond is out; its own island doing;
  // with the other: noses touched (ぎん starts none), a chase (a kitten's), curled up beside it asleep (ぎん none, nor beside it); sat by the
  // hero standing still
  const WANT = { amble: [4, { kuro: 6, hai: 4, tora: 2 }], spot: [2], dash: [0.5, { kuro: 1.5, ko1: 3, ko2: 3, ko3: 3 }], groom: [2, { shiro: 6, tora: 1 }],
    stretch: [1, { kuro: 3, chatora: 2 }], yawn: [1], belly: [1, { chatora: 5, ko1: 0, ko2: 0, ko3: 0 }], loaf: [2, { tora: 5, shiro: 3 }], scratch: [1, { hai: 2 }],
    meow: [0.5, { mike: 4 }], purr: [0.5, { tora: 3 }], pounce: [0, { ko2: 5, ko1: 3, ko3: 1 }], swipe: [0, { ko1: 5, ko2: 1 }], romp: [0, { ko3: 5, ko1: 1, ko2: 1 }],
    claw: [1, { kuro: 4 }], drink: [1], own: [1], nose: [1, { mike: 2, hai: 0 }], chase: [0, { ko2: 4, ko1: 3, ko3: 2 }], cuddle: [1, { hai: 0 }], sitby: [1, { mike: 3, hai: 0.3 }] };
  // as it rests awake (sat, 香箱座り, by him, stopped on an amble), every 3–7 s: [a class on its turn group, weight, ms] — a blink (おもち's a
  // slow one, and the most), a look one way and back, an ear flicked, its tail swished
  const TICS = [['yc-blink', 3, 400], ['yc-look', 3, 1600], ['yc-ear', 2, 700], ['yc-swish', 2, 1200]], SLOW = ['yc-blink', 6, 1500];
  // the yard's own tree (71c_town.js): its trunk X −134..−128 over its foot (Y 219.4); clawing it, one stands at the lawn's top just before it
  // on either side, facing it, claw's paws (PAW of its units ahead of its feet) over the trunk
  const TRUNK = -131, PAW = 13.3;
  // where one gone to sleep by day naps if not where it is: the 縁台 put out, the door step, under the tree, the lawn; the seats about the
  // hero [dX, dY] (greeting him, sat by him)
  const RESTS = ['engawa', 'door', 'tree', 'lawn'], SEATS = [[-46, 0], [46, 0], [-40, -26], [40, -26], [-40, 26], [40, 26]];

  // where each is and how: { X, Y (the hero's units: on the ground under it), lift (px it is up on a thing), pose (sit, curl, walk, home: its
  // doing's; a thing's: groom, loaf…), was (its pose before its doing), face, spot (the key of the one it is at; null: elsewhere), rest (curl
  // or sit: how it rests at its spot, motion reduced), walk, mode (up, nap), until (Date.now() as its mode ends), act (the thing it is at, or
  // null), by (the one it waits on: a nose, a chase) } — kept across the yard drawn anew: settled, the band, the day and who is home they were
  // put for; left: when the yard last left the page; popAt, sndAt: the last words over one, the last sound
  let at = {}, settled = '', M = null, pace = 1, left = -1e9, popAt = -1e9, sndAt = -1e9;   // M: the yard on the page { yard, el: each cat's parts, t: timers by name, raf, held: when each was tapped, the hero: him, still, moved }
  const T = (ms) => ms * pace, rnd = (a, b) => a + Math.random() * (b - a);
  const still = () => Boolean(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const alive = () => Boolean(M && M.yard.isConnected);
  const home = () => NK.home().filter((id) => OWN[id]);
  const night = () => { const h = TOWNEV.now(); return h >= 18 || h < 6; };
  const when = () => { const h = TOWNEV.now(), d = new Date(TOWNEV.today()); if (h < 6) d.setDate(d.getDate() - 1);
    return `${h >= 6 && h < 10 ? 0 : h >= 10 && h < 14 ? 1 : h >= 14 && h < 18 ? 2 : 3} ${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
  const seed = (s) => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };   // FNV-1a
  const scale = (id, a) => NEKO.size(id) * yScale(a.Y) * YF;
  const kit = (id) => KITS.includes(id), other = (id) => Object.keys(at).find((o) => o !== id) || null;
  const span = (id, m) => { const r = (id === 'tora' ? LONGS.tora : kit(id) ? LONGS.kit : LONG)[m]; return T(rnd(r[0], r[1]) * 1000 * HOURLY(TOWNEV.now(), m)); };   // a mode's length, ms
  const shuffle = (xs) => { const r = xs.slice(); for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; } return r; };
  // its button's box with it at X, Y (up lift on a thing), the hero's units [X0, X1, Y0, Y1] (box: as PLACE_USE has it)
  const btnAt = (id, X, Y, lift = 0) => { const k = NEKO.size(id) * yScale(Y) * YF, w = Math.max(34, 40 * k) / 2, h = Math.max(30, 38 * k) / 2, c = Y + lift + 15 * k; return [X - w, X + w, c - h, c + h]; };

  // ---- the ground: open lawn for a cat to be at — in the yard, out of (and off) what stands there, off the path and the way out at its
  // foot, about it (a small cat's button) clear of every ware's drawing; its own button clear of the taps (clearAt); the hero's footing
  // beside one ----
  const meets = (a, b) => a[0] < b[1] && b[0] < a[1] && a[2] < b[3] && b[2] < a[3];
  const wareBox = (id, p) => { const [x0, y0, w, h] = YARD.ART[id].box, k = yScale(p.y); return [p.x + x0 * k, p.x + (x0 + w) * k, p.y - (y0 + h) * k, p.y - y0 * k]; };   // [X0, X1, Y0, Y1]
  const onLawn = ([X, Y], skip) => { const [c, w] = stripAt(LANE, Y);
    return Math.abs(X) <= YARD_HALF - 30 && Y >= 16 && Y <= walkTop('yard', X) - 4 && Math.abs(X - c) > w + 14 && !yIn([-60, 10, -10, 26], [X, Y])
      && !walkBlocks('yard').some((b) => yIn([b[0] - 12, b[1] + 12, b[2] - 5, b[3] + 5], [X, Y])) && yardPlaced().every(({ id, p }) => id === skip || !meets([X - 17, X + 17, Y - 4, Y + 30], wareBox(id, p))); };
  const footing = ([X, Y]) => Math.abs(X) <= YARD_HALF - 20 && Y >= 12 && Y <= walkTop('yard', X) && !walkBlocks('yard').some((b) => yIn(b, [X, Y]));
  // its button there (at its size: btnAt, up lift on a thing) clear of the house's taps (TAPS) and of every ware's (its drawing's box) but the
  // one it is up on (skip: on it, its button over it by design); clearAll: so for every cat at home (a spot is any one's to go to)
  const clearAt = (id, X, Y, lift = 0, skip) => { const b = btnAt(id, X, Y, lift); return !TAPS.some((t) => meets(b, t)) && yardPlaced().every((o) => o.id === skip || !meets(b, wareBox(o.id, o.p))); };
  const clearAll = (X, Y, lift, skip) => home().every((id) => clearAt(id, X, Y, lift, skip));
  // 60 px and more (d) from the other cat: where it is and where it is going
  const clearOf = (q, id, d = 60) => Object.keys(at).filter((o) => o !== id).every((o) => [[at[o].X, at[o].Y]].concat(at[o].walk ? [[at[o].walk.to.X, at[o].walk.to.Y]] : []).every(([x, y]) => Math.hypot(x - q[0], y - q[1]) >= d));
  // where it goes on its own (2026-12-05): by night by the door step, within 150 px of it; a move of its own (an amble, a trot, a pounce, a
  // chase) besides on the lawn about the house, X −100..100 (in sight from the door on a 390 × 844 phone, the yard drawn 1.56× there: ±150
  // was not, nor ±120), by day Y 80..210
  // (n: night() read once by a caller that asks of many points — the hour off the clock is costly on a phone: final review, I-3)
  const near = (q, n = night()) => !n || Math.hypot(q[0] - DOOR[0], q[1] - DOOR[1]) <= 150;
  // (2026-12-05, the screen review) on the screen: X at least m px in from either side of what the camera shows (ycam: its middle, how much
  // of the world) — from the door on a phone the tree's trunk is just past the left side (X −117 there on a 390 × 844, −131 the trunk), so
  // the tree is clawed and the pond drunk at only while there in sight, and words over one only while they fit on the screen
  const seen = (X, m = 0) => typeof ycam !== 'object' || !ycam.W || Math.abs(X - ycam.x) <= ycam.W / 2 - m;
  const inRange = (q, n = night()) => near(q, n) && Math.abs(q[0]) <= 100 && (n || (q[1] >= 80 && q[1] <= 210));
  const LAWN = []; for (let X = -100; X <= 100; X += 5) for (let Y = 210; Y >= 57; Y -= 6) LAWN.push([X, Y]);
  // open lawn to go to: in range, lo–hi px from `from` (where it is), its button clear of the taps (clearAll), 60 px from the other cat and
  // its goal (apart: not on a move with the other), 30 px from the hero (not sat in his figure: final review, M-8) — one at random; null if none
  const offHim = (q) => Math.hypot(q[0] - yh.X, q[1] - yh.Y) >= 30;
  const lawn = (id, lo, hi, from = [at[id].X, at[id].Y], apart = true) => { const n = night();
    return shuffle(LAWN.filter((q) => { const d = Math.hypot(q[0] - from[0], q[1] - from[1]); return d >= lo && d <= hi && inRange(q, n); }))
      .find((q) => offHim(q) && onLawn(q) && clearAll(q[0], q[1]) && (!apart || clearOf(q, id))) || null; };
  // the spots there are now, { key: { X, Y, face, rest, lift } }: the yard's own on open lawn, and one by or on each ware put out that has
  // one — beside it on the side toward the yard's middle first, the other if that is not open — each where the button of every cat at home
  // is clear of the taps (clearAll; fix round 2); one with none such left out while it is so (as one with a ware put over it)
  function spots() {
    const out = {}, S = (X, Y, face, rest = 'curl', lift = 0) => ({ X, Y, face, rest, lift });
    Object.entries(SPOTS).forEach(([key, [X, Y, face]]) => { const d = NUDGE.find((dx) => onLawn([X + dx, Y]) && clearAll(X + dx, Y)); if (d !== undefined) out[key] = S(X + d, Y, face); });
    yardPlaced().forEach(({ id, p }) => {
      const k = yScale(p.y);
      if (ON[id]) { const X = p.x + ON[id][0] * k, lift = ON[id][1] * k; if (onLawn([X, p.y - 12], id) && clearAll(X, p.y - 1, lift, id)) out[id] = S(X, p.y - 1, 1, 'curl', lift); return; }   // up on it (its layer just before it), got to from before it
      const b = BY[id]; if (!b) return;
      const Y = p.y + b[1] * k, q = [p.x > 0 ? -1 : 1, p.x > 0 ? 1 : -1].flatMap((s) => GAPS.map((g) => [s, p.x + s * (b[0] * k + g)])).find(([, X]) => onLawn([X, Y]) && clearAll(X, Y));
      if (q) out[id] = S(q[1], Y, -q[0], b[2]);
    });
    return out;
  }
  // the spots it may go to now: not its own, 60 px from the other cat, by night by the door step — [key, spot]
  const places = (id) => { const n = night(); return Object.entries(spots()).filter(([k, s]) => k !== at[id].spot && clearOf([s.X, s.Y], id) && near([s.X, s.Y], n)); };
  // the beds now (by who is home, in order): each on open lawn (onLawn), its button (as big as it is there) clear of every ware's drawing
  // (its tap) and of the house's taps (TAPS), 30 px from the bed before it; { id: { X, Y, face (to the step), rest, lift, spot (bed0, bed1) } }
  const GRID = []; for (let X = -150; X <= 150; X += 6) for (let Y = 100; Y <= 210; Y += 6) GRID.push([X, Y]);
  const toDoor = (q) => Math.hypot(q[0] - DOOR[0], q[1] - DOOR[1]), BEDS = GRID.filter((q) => toDoor(q) <= 78), FAR = GRID.filter((q) => toDoor(q) > 78).sort((p, q) => toDoor(p) - toDoor(q));
  function beds() {
    const out = {};
    home().forEach((id, i) => {
      const want = BED[i] || BED[0], made = Object.values(out), by = (q) => Math.hypot(q[0] - want[0], q[1] - want[1]);
      const ok = (q) => onLawn(q) && clearAt(id, q[0], q[1]) && made.every((o) => Math.hypot(q[0] - o.X, q[1] - o.Y) >= 30);
      const q = [want].concat(BEDS.slice().sort((p, r) => by(p) - by(r)), FAR).find(ok) || want;
      out[id] = { X: q[0], Y: q[1], face: q[0] > DOOR[0] ? -1 : 1, rest: 'curl', lift: 0, spot: 'bed' + i };
    });
    return out;
  }
  const atBed = (a, b) => Boolean(a && b) && a.spot === b.spot && Math.hypot(a.X - b.X, a.Y - b.Y) < 1;

  // ---- each put where it is to be as the yard is drawn: at a spot picked by the band (6–10, 10–14, 14–18, by night) and the day (seeded, as
  // 猫島's), 60 px from the other's — awake, sat (by night one by the door step), unless mid-nap: curled up there (by night in its bed). Motion
  // reduced, as it rests there (by night in its bed, curled up). In the band, the day and with the cats it was put for — or drawn anew a moment
  // after the yard left (2026-12-05: the hour gone past a band as it was redrawn) — each where it is, a nap run out meanwhile woken from ----
  function settle() {
    const ids = home(), who = ids.join(), key = `${when()} ${who}`, t = Date.now(), again = !still() && performance.now() - left < 1500 && settled.endsWith(` ${who}`);
    if ((key === settled || again) && ids.every((id) => at[id])) { settled = key; if (!still()) ids.forEach((id) => fresh(id, t)); return; }
    const was = at, bs = night() ? beds() : null, sp = spots(); settled = key; at = {};
    ids.forEach((id) => {
      const o = was[id], nap = !still() && Boolean(o) && o.mode === 'nap' && o.until > t;   // mid-nap: asleep on
      if (night() && (still() || nap)) { at[id] = Object.assign({ pose: 'curl', walk: null, mode: 'nap', until: nap ? o.until : t + span(id, 'nap'), act: null }, bs[id]); return; }
      const ss = Object.entries(sp).filter(([, s]) => clearOf([s.X, s.Y], id) && near([s.X, s.Y])), [k, s] = ss.length ? ss[seed(`${id} ${key}`) % ss.length] : ['door', { X: SPOTS.door[0], Y: SPOTS.door[1], face: 1, rest: 'curl', lift: 0 }];
      const pose = still() ? s.rest : nap ? 'curl' : 'sit', mode = pose === 'curl' ? 'nap' : 'up';
      at[id] = { X: s.X, Y: s.Y, face: s.face, lift: s.lift, rest: s.rest, spot: k, pose, walk: null, mode, until: nap ? o.until : t + span(id, mode), act: null };
    });
    const zz = ids.filter((id) => at[id].mode === 'nap').sort((p, q) => at[p].until - at[q].until);   // never both asleep apart: the one to wake first awake now
    if (!still() && zz.length > 1) Object.assign(at[zz[0]], { mode: 'up', pose: 'sit', until: t + span(zz[0], 'up') });
  }
  // drawn in again: a nap run out meanwhile woken from (sat where it lay), a time awake run out begun anew — it starts awake
  const fresh = (id, t) => { const a = at[id]; if (a.until > t) return; if (a.mode === 'nap') { a.mode = 'up'; if (a.pose === 'curl') a.pose = 'sit'; } a.until = t + span(id, 'up'); };
  // one stopped on its way or at a thing as the yard leaves the page (drawn anew: there so) — at its way's end; at a thing, as it was before
  // it: sat, or asleep curled up
  const halted = (a) => {
    if (a.walk) { const s = a.walk.to; Object.assign(a, { X: s.X, Y: s.Y, face: s.face || a.face, lift: s.lift || 0, rest: s.rest || a.rest, spot: s.spot || null, walk: null }); a.pose = 'sit'; }
    if (a.was) { a.pose = a.was; a.was = null; }
    if (a.pose !== 'sit' && a.pose !== 'curl') a.pose = 'sit';
    if (a.mode === 'nap') a.pose = 'curl';
    a.act = null; a.by = null; a.sip = 0;
  };

  // ---- its layer: the cat placed (its feet at X, Y + lift), as big as it is drawn there, over those further back; turned its way; its button
  // over it (useBtnAt), over its layer ----
  const cls = (a) => `nj-cat nj-${a.pose}`;
  const artOf = (id, a) => NEKO.art(id, a.pose, a.face) + ((a.pose === 'home' && id === 'ko1') || (a.pose === 'swipe' && kit(id)) ? FLY : '');
  const layer = (id) => { const a = at[id]; return `<svg class="land yc-cat" data-cat="${id}" viewBox="-34 -46 68 52" aria-hidden="true"><g data-fx="${NEKO.FX(id)}"><g transform="scale(${a.face} 1)"><g class="${cls(a)}">${artOf(id, a)}</g></g></g></svg>`; };
  // its button's box (land units, as PLACE_USE's): over it as it is drawn (40 of its units across: as wide as it is on its way), 34 × 30 at least
  const box = (id) => { const a = at[id]; if (!a) return [0, 0, 0, 0]; const [X0, X1, Y0, Y1] = btnAt(id, a.X, a.Y, a.lift); return [X0 + 600, 370 - Y1, X1 + 600, 370 - Y0].map(Math.round); };
  // (2026-12-05) over the foot of the tree's tap where it meets it (at the trunk, §5: the crown still the tree's)
  const TREE = PLACE_USE.yard.find((t) => t.id === 'tree');
  function put(id) {
    const e = M.el[id], a = at[id], z = Math.max(300 - Math.round(a.Y), a.sip || 0);   // (lapping at the pond: over it)
    Object.assign(e.svg.style, { transform: `translate(${a.X.toFixed(1)}px,${(-(a.Y + a.lift)).toFixed(1)}px) scale(${scale(id, a).toFixed(3)})`, zIndex: String(z) });
    if (!e.btn) return;
    const b = box(id), p = useBtnAt('yard', { box: b }), t = TREE && TREE.box, up = t && meets([b[0], b[2], b[1], b[3]], [t[0], t[2], t[1], t[3]]) ? useBtnAt('yard', TREE).z + 1 : 0;
    Object.assign(e.btn.style, { marginLeft: `${p.left}px`, bottom: `${p.bottom}px`, width: `${p.width}px`, height: `${p.height}px`, zIndex: String(Math.max(z + 2, up)) });
  }
  function draw(id) { const e = M.el[id], a = at[id]; e.g.setAttribute('transform', `scale(${a.face} 1)`); e.cat.setAttribute('class', cls(a) + (e.cat.classList.contains('nj-hop') ? ' nj-hop' : '')); e.cat.innerHTML = artOf(id, a); }   // (a hop up on a thing played on)

  // ---- its timers (named: one replaces the last), paced by setPace, gone with the yard; free: there, not on its way, not tapped a moment ago,
  // no doing on its part, not in the card open; idle: free, awake and at no thing ----
  function later(name, ms, fn) {
    const m = M; clearTimeout(m.t.get(name));
    m.t.set(name, setTimeout(() => { m.t.delete(name); if (M !== m) return; if (!alive()) { halt(); return; } fn(); }, ms));
  }
  const drop = (name) => { clearTimeout(M.t.get(name)); M.t.delete(name); };
  const petting = () => typeof NADE === 'object' && Boolean(NADE.now());
  const free = (id) => { const e = M && M.el[id], a = at[id]; return Boolean(e && a) && !a.walk && performance.now() - (M.held[id] || -1e9) > HOLD && !e.fx.classList.length && ((typeof NADE === 'object' && NADE.now()) || {}).id !== id; };
  const idle = (id) => free(id) && at[id].mode === 'up' && !at[id].act;
  const asleep = (id) => Boolean(at[id]) && (at[id].mode === 'nap' || at[id].act === 'doze');   // asleep, or on its way to sleep
  // words over it (TOWN.NADE's pop), now and then (odds): one at a time in the yard, 6 s and more after the last; its sound, soft, one in
  // 15 s for both (15 s of the clock's, at any pace: the test site's 5 倍速 no noisier)
  function pop(id, key, odds = 1) {
    const a = at[id], w = TOWN.NADE.pop[key][0]; if (!a || !M || Math.random() >= odds || M.yard.querySelector('.ypop') || performance.now() - popAt < T(6000)) return;
    if (!seen(a.X, (w.length * 13 + 24) / 2 / ((typeof ycam === 'object' && ycam.z) || 1))) return;   // (its pill, 13 px a kana on the screen, cut by the screen's side)
    popAt = performance.now(); yPop(M.yard, a.X + 600, 370 - (a.Y + a.lift + 40 * scale(id, a)), w);
  }
  const sound = (name) => { if (performance.now() - sndAt < 15000) return; sndAt = performance.now(); SND.play(name, { vol: 0.25 }); };

  // ---- on its way: over to `to` ({ X, Y, face, rest, lift, spot }) in its walking drawing at v px a second (a trot quicker: nj-trot), round
  // what stands there (yRoute) — down off a thing first (hopping down, as it hopped up), to before one it goes up onto — its layer and button
  // with it every frame, turned each way it goes; there it sits and rests (o.done: what it does there instead). o.sniff: stopped a while on
  // the way, sniffing the lawn; o.leap: a pounce's leap ----
  function walk(id, to, v = SPEED, o = {}) {
    const a = at[id], goal = to.lift ? [to.X, to.Y - 10] : [to.X, to.Y], pts = yRoute('yard', [a.X, a.Y], goal), seg = [], up = a.lift; let len = 0;
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (d) { seg.push([pts[i - 1], pts[i], len, d]); len += d; } }
    a.lift = 0; a.spot = null; a.was = null; drop('settle ' + id); untic(id);
    if (!seg.length) { arrive(id, to, o.done); return; }
    a.walk = { seg, len, d: 0, t: performance.now(), v, to, on: null, done: o.done, sniff: o.sniff ? len * rnd(0.35, 0.65) : -1, halt: 0 }; a.pose = 'walk'; draw(id); put(id);
    M.el[id].cat.classList.toggle('nj-trot', v > SPEED);
    if (o.leap) yReplay(M.el[id].g, 'yc-leap', 320);
    if (up && !still()) hopDown(id, up);
    if (!M.raf) M.raf = requestAnimationFrame(frame);
  }
  // down off a thing as it sets off (fix round 1, Minor 3): its layer and button on the ground at once, its drawing from up there (its
  // units: up px at its size) down to it with a hop — yc-down on the part turning it (draw leaves that one's class be)
  function hopDown(id, up) { const e = M.el[id]; e.g.style.setProperty('--yc-up', `${(up / scale(id, at[id])).toFixed(2)}px`); yReplay(e.g, 'yc-down', 520); }
  // stopped on an amble (2026-12-05): its legs still (yc-halt), its head down sniffing the lawn for as long (yc-sniff, --yc-ms), くんくん now and then
  function sniff(id, w, now) { const ms = T(rnd(1500, 3000)), g = M.el[id].g; w.halt = now + ms; g.style.setProperty('--yc-ms', `${Math.round(ms)}ms`); g.classList.add('yc-halt', 'yc-sniff'); pop(id, 'kunkun', 1 / 3); }
  const unsniff = (id) => M.el[id].g.classList.remove('yc-halt', 'yc-sniff');
  // a small motion still playing (a look, a blink…: yReplay's class on its turn group) let go as it sets off or takes a pose (final review, M-6)
  const untic = (id) => { const g = M.el[id].g; if (g._fxC && TICS.some((q) => q[0] === g._fxC)) { clearTimeout(g._fxT); g.classList.remove(g._fxC); g._fxC = null; } };
  function frame(now) {
    const m = M; if (!m) return; m.raf = 0;
    if (!alive()) { halt(); return; }
    Object.keys(at).forEach((id) => {
      const a = at[id], w = a.walk; if (!w || !m.el[id]) return;
      if (w.halt) { w.t = now; if (now < w.halt) return; w.halt = 0; unsniff(id); }   // sniffing the lawn, then on
      w.d = Math.min(w.len, w.d + Math.max(0, now - w.t) / 1000 * w.v); w.t = now;
      if (w.sniff >= 0 && w.d >= w.sniff) { w.d = w.sniff; w.sniff = -1; sniff(id, w, now); }
      const q = w.seg.find((s) => w.d <= s[2] + s[3]) || w.seg[w.seg.length - 1], k = (w.d - q[2]) / q[3];
      if (q !== w.on) { w.on = q; const dx = q[1][0] - q[0][0]; if (Math.abs(dx) > 1 && Math.sign(dx) !== a.face) { a.face = Math.sign(dx); draw(id); m.el[id].cat.classList.toggle('nj-trot', w.v > SPEED); } }   // round a corner: turned the new way
      a.X = q[0][0] + (q[1][0] - q[0][0]) * k; a.Y = q[0][1] + (q[1][1] - q[0][1]) * k;
      if (w.d >= w.len) { a.walk = null; arrive(id, w.to, w.done); } else put(id);
    });
    if (M === m && !m.raf && Object.values(at).some((a) => a.walk)) m.raf = requestAnimationFrame(frame);
  }
  // there: sat down facing the spot's way (asleep: curled up) — up onto a thing with a hop — and on with what it came for (done), else at rest
  function arrive(id, to, done) {
    const a = at[id], e = M.el[id];
    Object.assign(a, { X: to.X, Y: to.Y, face: to.face || a.face, lift: to.lift || 0, rest: to.rest || a.rest, spot: to.spot || null, pose: a.mode === 'nap' ? 'curl' : 'sit', walk: null });
    unsniff(id); draw(id); put(id);
    if (to.lift && !still()) yReplay(e.cat, 'nj-hop', 600);
    if (done) done(); else rest(id);
  }
  // come to a spot of the yard's: by the pond じーっ at the koi (TOWN.NADE's pop), then at rest
  const there = (id) => { if (at[id].spot === 'pond') pop(id, 'jiito'); rest(id); };
  const coming = () => Boolean(M.yard.querySelector('.yhero:is(.walk, .run, .out, .climb)'));   // the hero on his way (in)
  function waitHim(id) { later('settle ' + id, T(1000), () => (coming() ? waitHim(id) : rest(id))); }
  // a thing it is at given up (a tap, the page hidden, a ware put out, ぎん off): its timers, the other let go of waiting on it, sat again
  // (asleep: curled up); its next thing 8–20 s on — one on its way to sleep, its nap asked again a second on (doze: once it is free; final
  // review, I-1: else it would never nap again while the yard is on the page)
  function cancel(id) {
    const a = at[id]; if (!a || !M) return;
    const dozing = a.act === 'doze';
    drop('act ' + id); drop('settle ' + id); unsniff(id); if (a.sip) sip(id, false);
    const o = other(id); if (o && at[o].by === id) { at[o].by = null; if (at[o].act === 'wait') rest(o); }
    const p = a.mode === 'nap' ? 'curl' : 'sit'; a.act = null; a.by = null; a.was = null;
    if (!a.walk && a.pose !== p) { a.pose = p; draw(id); }
    if (a.mode === 'up' && !still()) later('next ' + id, T(rnd(8000, 20000)), () => next(id));
    if (dozing && a.mode === 'up' && !still()) later('life ' + id, T(1000), () => doze(id));
  }
  // one touched (its button; the yard's own listeners come before the page's): it stops where it is and sits (asleep: curls up), at no
  // thing, before the tap's way over to it is read; tapped, it is the hero's a while (HOLD) and while its card is open
  function stop(id) { const a = at[id]; if (!a) return; cancel(id); if (!a.walk) return; a.walk = null; a.pose = a.mode === 'nap' ? 'curl' : 'sit'; draw(id); put(id); }

  // ---- its day (2026-12-05): awake and asleep by turns (life: its mode's end; never both asleep apart — a nap due while the other sleeps
  // waits 20–40 s; due at a thing, till it is free), its small motions, a stir now and then asleep, its next thing at rest ----
  const rhythm = (id) => { const a = at[id]; later('life ' + id, Math.max(still() ? T(5000) : 0, a.until - Date.now()), () => (still() ? rhythm(id) : a.mode === 'nap' ? waking(id) : doze(id))); };
  function doze(id) {
    const a = at[id], o = other(id);
    if (o && asleep(o)) { a.until = Date.now() + T(rnd(20000, 40000)); rhythm(id); return; }
    if (!idle(id)) { later('life ' + id, T(1000), () => doze(id)); return; }
    if (!nap(id)) later('life ' + id, T(rnd(3000, 6000)), () => doze(id));   // (its bed taken by the other: up a little more)
  }
  // to sleep: by night to its bed by the door step (the other sat on it or going there: up 3–6 s more, then asked again — final review,
  // I-2: else curled up over it; false); by day half the time where it is (on a resting spot already, there), else to a resting spot first —
  // curled up there (だいきち purring once), asleep for its nap's length
  function nap(id) {
    const a = at[id], curl = () => { a.act = null; a.mode = 'nap'; a.until = Date.now() + span(id, 'nap'); rhythm(id); a.pose = 'curl'; draw(id); if (id === 'tora') { yReplay(M.el[id].fx, 'nj-purr', T(2600)); sound('purr'); } };
    if (night()) { const b = beds()[id]; if (!b) return false;   // (sent back to 猫島 meanwhile: no bed by the step; re-review, M-3)
      if (atBed(a, b)) { a.act = 'doze'; curl(); return true; }
      if (!clearOf([b.X, b.Y], id, 30)) return false;
      a.act = 'doze'; walk(id, b, SPEED, { done: curl }); return true; }
    a.act = 'doze';
    const rs = Object.entries(spots()).filter(([k, s]) => RESTS.includes(k) && clearOf([s.X, s.Y], id));
    if (Math.random() < 0.5 || RESTS.includes(a.spot) || !rs.length) curl(); else { const [k, s] = rs[Math.floor(Math.random() * rs.length)]; walk(id, Object.assign({ spot: k }, s), SPEED, { done: curl }); }
    return true;
  }
  // its nap's end (once free: its card shut), or woken by its card: a stretch (2 s), a yawn, then sat
  function waking(id) { if (!free(id)) { later('life ' + id, T(1000), () => waking(id)); return; } rouse(id); }
  function rouse(id) {
    const a = at[id]; if (!a || a.mode !== 'nap') return false;
    a.mode = 'up'; a.until = Date.now() + span(id, 'up'); rhythm(id); a.act = 'wake'; a.pose = 'stretch'; draw(id);
    later('act ' + id, T(2000), () => sat(id, 'wake', 'yc-yawn', 1600, 'fuwaa', 1 / 2));
    return true;
  }
  // at rest awake, sat: its next thing 8–20 s on (next: one by weight, if it is idle then)
  function rest(id) {
    const a = at[id]; if (!a || !M || a.mode === 'nap') return;
    drop('act ' + id); a.act = null; a.by = null; a.was = null; if (a.sip) sip(id, false);
    if (a.pose !== 'sit') { a.pose = 'sit'; draw(id); }
    later('next ' + id, T(rnd(8000, 20000)), () => next(id));
  }
  function next(id) {
    if (!still() && idle(id)) { const ws = weights(id); let r = Math.random() * Object.values(ws).reduce((s, w) => s + w, 0); const k = Object.keys(ws).find((q) => (r -= ws[q]) < 0); if (k && ACTS[k](id)) return; }
    later('next ' + id, T(rnd(8000, 20000)), () => next(id));
  }
  // every 3–7 s, at rest awake (sat, 香箱座り, by him, stopped on an amble — not on its way, asleep, at another thing, at a doing, in its card):
  // one of its small motions (TICS: not a look while it sniffs) on its turn group, its [data-fx] left free (NADE, free read that one's)
  function tics(id) {
    later('tic ' + id, T(rnd(3000, 7000)), () => {
      const a = at[id], w = a.walk, e = M.el[id];
      if (!still() && a.mode === 'up' && !e.fx.classList.length && ((NADE.now() || {}).id !== id) && (w ? w.halt > 0 : (a.pose === 'sit' || a.pose === 'loaf') && [null, 'loaf', 'sitby', 'greet'].includes(a.act))) {
        const list = TICS.map((q) => (id === 'shiro' && q[0] === 'yc-blink' ? SLOW : q)).filter((q) => !w || q[0] !== 'yc-look');
        let r = Math.random() * list.reduce((s, q) => s + q[1], 0); const [c, , ms] = list.find((q) => (r -= q[1]) < 0) || list[0];
        if (c === 'yc-look') e.g.style.setProperty('--yc-dir', Math.random() < 0.5 ? '1' : '-1');
        yReplay(e.g, c, T(ms));
      }
      tics(id);
    });
  }
  function stirs(id) {   // asleep, every 10–20 s: an ear, its tail's tip or a resettle (as by night before), purring softly
    later('stir ' + id, T(rnd(10000, 20000)), () => { const a = at[id]; if (!still() && a.mode === 'nap' && a.pose === 'curl' && free(id)) { yReplay(M.el[id].fx, STIR[Math.floor(Math.random() * STIR.length)], T(1600)); sound('purr'); } stirs(id); });
  }
  // its day begun (the yard drawn, the page shown again): its mode's end, its small motions, its stirs, its next thing — one on its way to
  // sleep stopped meanwhile, curled up where it is
  function life(id) {
    const a = at[id]; rhythm(id); tics(id); stirs(id);
    if (a.mode === 'nap') { if (a.pose !== 'curl' && !a.walk) { a.pose = 'curl'; draw(id); } } else if (!a.act && !a.walk) later('next ' + id, T(rnd(8000, 20000)), () => next(id));
  }

  // ---- what it does (WANT; ACTS) ----
  // a pose held a while (its loop in css: nj-<pose>), words over it now and then as it begins, then sat again
  function poseFor(id, p, ms, word, odds = 1, end = rest) { const a = at[id]; untic(id); a.act = p; a.pose = p; draw(id); if (word) pop(id, word, odds); later('act ' + id, T(ms), () => end(id)); return true; }
  // sat, a moment of its own on its turn group (a yawn, a meow, a purr: cls), its words now and then, its sound
  function sat(id, act, c, ms, word, odds, snd) { const a = at[id]; a.act = act; if (a.pose !== 'sit') { a.pose = 'sit'; draw(id); } yReplay(M.el[id].g, c, T(ms)); pop(id, word, odds); if (snd) sound(snd); later('act ' + id, T(ms), () => rest(id)); return true; }
  const go = (id, act, to, v, o) => { at[id].act = act; walk(id, to, v, o); return true; };
  const amble = (id, lo = 60, hi = 150) => { const q = lawn(id, lo, hi); return Boolean(q) && go(id, 'amble', { X: q[0], Y: q[1], lift: 0, spot: null }, rnd(30, 40), { sniff: Math.random() < 0.4 }); };
  const dash = (id) => { const q = lawn(id, 100, 200); return Boolean(q) && go(id, 'dash', { X: q[0], Y: q[1], lift: 0, spot: null }, TROT); };
  const toSpot = (id, to) => { const ss = places(id).filter(([k]) => !to || k === to); if (!ss.length) return false; const [k, s] = ss[Math.floor(Math.random() * ss.length)]; return go(id, 'spot', Object.assign({ spot: k }, s), SPEED, { done: () => there(id) }); };
  // a kitten's pounce: crouched (its rump wiggling) 1.2 s, then a leap 24–36 px its way onto open lawn (シュッ), sat there
  const hop = (id) => { const a = at[id]; return shuffle([24, 28, 32, 36]).map((d) => [a.X + a.face * d, a.Y]).find((q) => inRange(q) && offHim(q) && onLawn(q) && clearAll(q[0], q[1]) && clearOf(q, id)) || null; };
  function pounce(id) {
    const a = at[id], q = hop(id); if (!q) return false;
    a.act = 'pounce'; a.pose = 'crouch'; draw(id);
    later('act ' + id, T(1200), () => { pop(id, 'shu'); walk(id, { X: q[0], Y: q[1], face: a.face, lift: 0, spot: null }, Math.abs(q[0] - a.X) / 0.3, { leap: 1 }); });
    return true;
  }
  // clawing the tree: at the trunk (the side nearer it first), facing it, its paws on the bark 3–4 s (ガリガリ), then sat there
  const trunk = (id) => { const a = at[id], Y = walkTop('yard', TRUNK) - 4, s = NEKO.size(id) * yScale(Y) * YF;
    return [-1, 1].map((side) => ({ X: TRUNK + side * PAW * s, Y, face: -side, lift: 0, spot: null })).filter((p) => onLawn([p.X, p.Y]) && clearAll(p.X, p.Y) && clearOf([p.X, p.Y], id) && near([p.X, p.Y]))
      .sort((p, q) => Math.abs(p.X - a.X) - Math.abs(q.X - a.X))[0] || null; };
  const claw = (id) => { const p = trunk(id); return Boolean(p) && go(id, 'claw', p, SPEED, { done: () => poseFor(id, 'claw', rnd(3000, 4000), 'gari') }); };
  // a drink at the pond put out: at its spot beside it, facing it, lapping 4–6 s (ピチャピチャ) — stepped up to its edge as it laps, its tongue at
  // the water (sip: its drawing eased forward, yc-sip, --yc-reach; its layer just over the pond's, flat on the ground), back as it sits
  const pond = (id) => { const s = spots().pond; return s && near([s.X, s.Y]) && clearOf([s.X, s.Y], id) ? s : null; };
  const drink = (id) => { const s = pond(id); return Boolean(s) && go(id, 'drink', Object.assign({ spot: 'pond' }, s), SPEED, { done: () => { sip(id, true); poseFor(id, 'drink', rnd(4000, 6000), 'picha', 1, sipped); } }); };
  // drunk: back from the edge — its drawing eased back (yc-sip off: the css's .45 s, the clock's) still over the pond's stones — then sat, its
  // layer down at its own depth (re-review, M-1: before, it was drawn behind the stones for that while)
  const sipped = (id) => { M.el[id].g.classList.remove('yc-sip'); later('act ' + id, 460, () => rest(id)); };
  function sip(id, on) {
    const a = at[id], e = M.el[id], w = on && yardPlaced().find((o) => o.id === 'pond'), s = scale(id, a);
    if (w) e.g.style.setProperty('--yc-reach', `${(Math.max(0, Math.abs(w.p.x - a.X) - 112 * yScale(w.p.y) - 11.6 * s) / s).toFixed(2)}px`);   // (the water inside its ring of stones 112 of the pond's units out; the tongue 11.6 of its own ahead)
    a.sip = w ? 301 - Math.round(w.p.y) : 0; e.g.classList.toggle('yc-sip', Boolean(w)); put(id);
  }
  // its own island doing (as its doing at home, in its home pose: だいきち's purr sat), its sound; then sat again
  function own(id) {
    const a = at[id], [p, fxc, ms, snd] = OWN[id];
    a.act = 'own'; a.was = a.pose; a.pose = p === 'curl' ? 'sit' : p; draw(id); yReplay(M.el[id].fx, fxc, T(ms)); sound(snd);
    later('act ' + id, T(ms), () => rest(id));
    return true;
  }
  // ---- with the other: beside it lo–hi px off on its side nearer this one (the far side if that is not open), on open lawn, the buttons clear ----
  const by = (id, o, lo, hi) => { const a = at[id], b = at[o], d = rnd(lo, hi), s = Math.sign(a.X - b.X) || 1; return [s, -s].map((k) => [b.X + k * d, b.Y]).find((q) => onLawn(q) && clearAll(q[0], q[1]) && near(q)) || null; };
  // noses touched: over to sit 24–30 px from it (awake and free, kept there meanwhile), the two turned to each other — sat, the tail curls up
  // the side a cat faces, so each its tail on its far side (facing each other, the two tails crossed over the other's face) — both heads
  // leaned in till they meet (yc-nose: --yc-dir −1, toward the other; --yc-lean, half the gap between their heads each, in its units) —
  // ぎん approached turns away (its nj-snub) and ambles off 100 px and more; then each goes on
  function nose(id) {
    const o = other(id); if (!o || !idle(o)) return false;
    const q = by(id, o, 24, 30); if (!q) return false;
    const a = at[id], b = at[o]; b.act = 'wait'; b.by = id;
    return go(id, 'nose', { X: q[0], Y: q[1], face: Math.sign(q[0] - b.X) || 1, lift: 0, spot: null }, SPEED, { done: () => {
      if (b.by !== id) { rest(id); return; }   // gone meanwhile (a tap)
      const f = Math.sign(b.X - a.X) || 1; if (b.face !== f) { b.face = f; draw(o); }
      const sa = scale(id, a), sb = scale(o, b), gap = Math.max(0, Math.abs(a.X - b.X) - 8.8 * (sa + sb)) / 2;
      const lean = (c, k) => { const g = M.el[c].g; g.style.setProperty('--yc-dir', '-1'); g.style.setProperty('--yc-lean', `${(gap / k + 0.6).toFixed(2)}px`); yReplay(g, 'yc-nose', T(1200)); };
      a.act = 'nose'; lean(id, sa); later('act ' + id, T(1200), () => rest(id));
      if (o === 'hai') { yReplay(M.el[o].fx, 'nj-snub', T(1400)); later('act ' + o, T(1400), () => { b.by = null; b.act = null; if (!amble(o, 100, 150) && !amble(o, 100, 220)) rest(o); }); return; }
      lean(o, sb); later('act ' + o, T(1200), () => rest(o)); } });
  }
  // a kitten's chase: the other off at a trot to open lawn 100–200 px away, this one after it 0.4 s on, to sit 30 px from it (the open lawn
  // there nearest it), facing it
  function chase(id) {
    const o = other(id); if (!o || !(kit(id) || kit(o)) || !idle(o)) return false;
    const a = at[id], b = at[o], q = lawn(o, 100, 200, [b.X, b.Y], false); if (!q) return false;
    b.by = id; go(o, 'chased', { X: q[0], Y: q[1], lift: 0, spot: null }, TROT); a.act = 'chase';
    later('act ' + id, T(400), () => {
      const n = night(), p = [...Array(12).keys()].map((i) => [q[0] + 30 * Math.cos(i * Math.PI / 6), q[1] + 30 * Math.sin(i * Math.PI / 6)]).filter((r) => inRange(r, n) && offHim(r) && onLawn(r) && clearAll(r[0], r[1]))   // (in range: final review, M-2)
        .sort((u, v) => Math.hypot(u[0] - a.X, u[1] - a.Y) - Math.hypot(v[0] - a.X, v[1] - a.Y))[0];
      if (p) walk(id, { X: p[0], Y: p[1], face: Math.sign(q[0] - p[0]) || a.face, lift: 0, spot: null }, TROT); else rest(id);
    });
    return true;
  }
  // curled up beside the other asleep (neither ぎん): over to 26–30 px from it, curled up the way it lies — both asleep 30–60 s, the one come
  // to it waking first (its nap put past this one's)
  function cuddle(id) {
    const o = other(id), b = o && at[o]; if (!b || b.mode !== 'nap' || b.walk || b.lift || o === 'hai' || id === 'hai') return false;
    const q = by(id, o, 26, 30); if (!q) return false;
    const a = at[id];
    return go(id, 'cuddle', { X: q[0], Y: q[1], face: b.face, lift: 0, spot: null }, SPEED, { done: () => {
      if (b.mode !== 'nap' || b.walk || Math.hypot(a.X - b.X, a.Y - b.Y) > 31) { rest(id); return; }   // woken meanwhile, or moved off (final review, M-1)
      Object.assign(a, { act: null, mode: 'nap', until: Date.now() + T(rnd(30000, 60000)), pose: 'curl' }); rhythm(id); draw(id);
      b.until = Math.max(b.until, a.until + T(rnd(5000, 15000))); rhythm(o); } });
  }
  // ---- sat by the hero: he has stood still 8 s (no card open) — one awake (never both) to the nearest seat about him (greet's), facing him,
  // ミケ meowing once; there while he stands (40 s at most), on with its day as he walks ----
  const seat = (id, [hx, hy]) => { const a = at[id]; return SEATS.map(([dx, dy]) => [hx + dx, hy + dy]).filter((q) => onLawn(q) && clearAt(id, q[0], q[1]) && clearOf(q, id, 30))
    .sort((p, r) => Math.hypot(p[0] - a.X, p[1] - a.Y) - Math.hypot(r[0] - a.X, r[1] - a.Y))[0] || null; };
  const stood = () => Boolean(M) && performance.now() - M.still >= T(8000), byHim = () => Object.values(at).some((c) => c.act === 'sitby' || c.act === 'greet');
  const sitSeat = (id, n = night()) => { const q = seat(id, [yh.X, yh.Y]); return q && (!n || near(q, true)) ? q : null; };   // (by night by the step only: re-review, I-1)
  function sitby(id) {
    const q = sitSeat(id); if (!q) return false;
    const t0 = performance.now();
    return go(id, 'sitby', { X: q[0], Y: q[1], face: yh.X < q[0] ? -1 : 1, lift: 0, spot: null }, SPEED, { done: () => {
      if (M.moved > t0) { rest(id); return; }   // he walked on meanwhile
      at[id].act = 'sitby'; if (id === 'mike') { yReplay(M.el[id].g, 'yc-meow', T(1400)); pop(id, 'nya', 1 / 2); sound('meow'); }
      later('act ' + id, T(40000), () => rest(id)); } });
  }
  // ---- out of its range and not by him — by night over 150 px from the door step; by day off the yard's middle (X ±100, Y 80–210) and at no
  // spot of the yard's: after a greeting at a gate or a sit-by far off once he has walked on, night come as it was busy far off (re-review,
  // I-1: before, it stayed there till a move of its own happened to bring it, minutes off the screen) — idle so 3 s (watch), it goes back:
  // to the nearest spot of the yard's in range (by day X ±120), else to open lawn in range ----
  const astray = (id) => { const a = at[id], q = [a.X, a.Y]; return (night() ? !near(q, true) : !a.spot && !inRange(q, false)) && Math.hypot(a.X - yh.X, a.Y - yh.Y) > 90; };
  function back(id) {
    const a = at[id], n = night(), far = (s) => Math.hypot(s.X - a.X, s.Y - a.Y), [k, s] = places(id).filter(([, q]) => n || Math.abs(q.X) <= 120).sort(([, p], [, q]) => far(p) - far(q))[0] || [];
    if (k) return go(id, 'spot', Object.assign({ spot: k }, s), SPEED, { done: () => there(id) });
    const q = lawn(id, 0, 1200); return Boolean(q) && go(id, 'amble', { X: q[0], Y: q[1], lift: 0, spot: null }, SPEED);
  }
  // the hero watched (every 0.5 s): on his way, those sat by him go on with their day; still since when (nothing moved, no card open); one
  // astray and idle 3 s, back
  function watch() {
    const h = M.yard.querySelector('.yhero'), p = `${yh.X.toFixed(1)} ${yh.Y.toFixed(1)}`;
    if (!h || h.matches('.walk, .run, .out, .climb') || p !== M.him) { M.him = p; M.moved = M.still = performance.now(); Object.keys(at).forEach((id) => { if (at[id].act === 'sitby' && !at[id].walk) rest(id); }); }
    else if (petting()) M.still = performance.now();
    home().forEach((id) => { if (!at[id] || !idle(id) || !astray(id)) { M.away[id] = 0; return; } if (!M.away[id]) M.away[id] = performance.now(); else if (performance.now() - M.away[id] >= T(3000)) { M.away[id] = 0; back(id); } });
    later('hero', T(500), watch);
  }
  const ACTS = { amble: (id) => amble(id), spot: (id) => toSpot(id), dash, groom: (id) => poseFor(id, 'groom', rnd(4000, 7000), 'perope', 1 / 3), stretch: (id) => poseFor(id, 'stretch', 2000),
    yawn: (id) => sat(id, 'yawn', 'yc-yawn', 1600, 'fuwaa', 1 / 2), belly: (id) => poseFor(id, 'belly', rnd(8000, 20000), 'goron', 1 / 2), loaf: (id) => poseFor(id, 'loaf', rnd(20000, 60000)),
    scratch: (id) => poseFor(id, 'scratch', 2000, 'kaki'), meow: (id) => sat(id, 'meow', 'yc-meow', 1400, 'nya', 1 / 2, 'meow'), purr: (id) => sat(id, 'purr', 'yc-purr', 4000, 'goro', 1 / 3, 'purr'),
    pounce, swipe: (id) => poseFor(id, 'swipe', 2500), romp: (id) => poseFor(id, 'romp', rnd(3000, 5000)), claw, drink, own, nose, chase, cuddle, sitby };
  // its wants now (WANT): by the hour — belly up by day only (6–17), more at midday; trots twice as often at dusk — and 0 where it cannot
  // be: no open lawn, spot, leap, trunk or pond for it; the other not awake and free (a nose, a chase), not asleep (a cuddle), no kitten in
  // a chase; the hero not still 8 s, or one by him already
  function weights(id) {
    const o = other(id), b = o && at[o], h = TOWNEV.now(), out = {};
    Object.entries(WANT).forEach(([k, [w, own = {}]]) => { out[k] = own[id] !== undefined ? own[id] : w; });
    if (!(h >= 6 && h < 17)) out.belly = 0; else if (h >= 11 && h < 15) out.belly *= 1.5;
    if (h >= 17 && h < 21) out.dash *= 2;
    const no = (k, f) => { if (out[k] > 0 && !f()) out[k] = 0; };
    no('amble', () => lawn(id, 60, 150)); no('spot', () => places(id).length); no('dash', () => lawn(id, 100, 200)); no('pounce', () => hop(id));
    no('claw', () => { const p = trunk(id); return p && seen(p.X, 20) && seen(TRUNK, 6); }); no('drink', () => { const s = pond(id); return s && seen(s.X, 20); });   // (in sight: seen)
    no('nose', () => b && idle(o) && by(id, o, 24, 30)); no('chase', () => b && (kit(id) || kit(o)) && idle(o) && lawn(o, 100, 200, [b.X, b.Y], false));
    no('cuddle', () => b && b.mode === 'nap' && !b.walk && !b.lift && o !== 'hai' && by(id, o, 26, 30)); no('sitby', () => stood() && !byHim() && sitSeat(id, !(h >= 6 && h < 18)));
    return out;
  }

  // ---- the hero come in (out of the door, home along a way: into, where he walks in to): the first at home awake and free trots over and
  // sits by him there, facing him — the nearest of a few seats about him on open lawn, its button clear of the taps there (fix round 2), 30
  // px from the other cat — and waits there for him (by night too, 2026-12-05) ----
  function greet(into) {
    const id = home().find(idle); if (!id) return;
    const q = seat(id, into); if (!q) return;
    go(id, 'greet', { X: q[0], Y: q[1], face: into[0] < q[0] ? -1 : 1, rest: 'curl', lift: 0, spot: null }, TROT, { done: () => { at[id].act = 'greet'; waitHim(id); } });
  }
  // ---- motion reduced, by night (18–6) to bed by the door step: put there curled up as it is free (its card shut, its doing done); asked
  // again at 18:00 and at 6:00 (a second on at least), with the yard's timers. With motion, no going to bed at 18:00 (2026-12-05): a nap by
  // night is in its bed ----
  function nightAt() {
    const h = TOWNEV.now(), n = h >= 18 || h < 6;
    if (n && still()) toBed();
    if (n && !still()) home().forEach((id) => { const a = at[id]; if (a && idle(id) && !near([a.X, a.Y], true)) toSpot(id); });   // (night come, one awake and free off by the step: final review, M-3)
    later('night', T(Math.max(1000, (n ? (h >= 18 ? 30 - h : 6 - h) : 18 - h) * 3600000)), nightAt);
  }
  function toBed() {
    const bs = beds();
    home().forEach((id) => {
      const a = at[id], b = bs[id]; if (!a || atBed(a, b)) return;
      if (!free(id)) { later('bed', T(1000), toBed); return; }
      Object.assign(a, b, { pose: 'curl', mode: 'nap', walk: null }); draw(id); put(id);
    });
  }
  // ---- a ware put out, moved or put away (擺設, another device), the page shown again, a tapped one's card shut: one up on a ware or by it
  // whose spot is gone or moved, one asleep in its bed by night (motion reduced: any by night) whose bed a ware is now over (its bed moved:
  // beds), or one elsewhere off open lawn or with its button over a tap (a ware now stands there; stopped on its way on the path) — off to its
  // bed so, else to a spot of the yard's (by night by the door step; asleep, a resting spot: curled up there; none, open lawn) — put there
  // with motion reduced; one not free, once it is ----
  function rewares() {
    const all = spots(), bs = night() ? beds() : {};
    Object.keys(at).forEach((id) => {
      const a = at[id], inBed = /^bed/.test(a.spot || ''), b = night() && (still() || (a.mode === 'nap' && inBed)) ? bs[id] : null, s = a.spot && all[a.spot];
      if (a.walk || (b ? atBed(a, b) : s ? Math.hypot(s.X - a.X, s.Y - a.Y) < 1 : (!a.spot || inBed) && onLawn([a.X, a.Y]) && clearAt(id, a.X, a.Y))) return;   // (in its bed, at its spot, on open lawn with its button clear)
      if (!free(id)) { later('wares', T(1000), rewares); return; }
      const nap = a.mode === 'nap', ss = Object.entries(all).filter(([k, q]) => (still() || !nap || RESTS.includes(k)) && clearOf([q.X, q.Y], id) && near([q.X, q.Y])), [k, q] = b ? [b.spot, b] : ss[Math.floor(Math.random() * ss.length)] || [];
      if (still()) { if (k) { Object.assign(a, q, { spot: k, pose: q.rest, mode: q.rest === 'curl' ? 'nap' : 'up', walk: null }); draw(id); put(id); } return; }
      cancel(id);
      const done = nap ? () => {} : () => there(id), p = !k && lawn(id, 0, 400);   // (asleep: curled up there, its nap on)
      if (k) walk(id, Object.assign({ spot: k }, q), SPEED, { done }); else if (p) walk(id, { X: p[0], Y: p[1], lift: 0, spot: null }, SPEED, { done });
    });
  }

  // ---- ぎん walked off its close-up (NADE's nj-away on its part, as 猫島's; fix round 1, Minor 2): up at once (its card shut; awake) and off
  // to the yard's spot furthest from him, of those open to it (not its own, 60 px from the other cat; by night by the door step) — with motion
  // reduced it stays ----
  function walkOff(id) {
    const a = at[id]; if (!a || !alive() || still()) return;
    if (a.walk || (NADE.now() || {}).id === id) { later('away ' + id, T(500), () => walkOff(id)); return; }
    const far = (s) => Math.hypot(s.X - yh.X, s.Y - yh.Y), [k, s] = places(id).sort((p, q) => far(q[1]) - far(p[1]))[0] || [];
    if (!k) return;
    cancel(id); if (a.mode === 'nap') { a.mode = 'up'; a.until = Date.now() + span(id, 'up'); rhythm(id); }
    go(id, 'spot', Object.assign({ spot: k }, s), SPEED, { done: () => there(id) });
  }
  // ---- one touched (its button; fix round 1, Minor 4): once its card has been open and is shut — or none came (its hold run out, the hero
  // not on his way to it) — one left off open lawn (stopped on its way on the path) off to a spot (rewares: once it is free); one asleep as
  // its card opened up and stretching once its answer to 「またね」 is done (2026-12-05) ----
  function afterTap(id, opened = false) {
    later('tap ' + id, T(500), () => { const a = at[id], open = (NADE.now() || {}).id === id; if (open && a.mode === 'nap') a.rouse = true;
      if (open || (!opened && (performance.now() - (M.held[id] || -1e9) <= HOLD || coming()))) { afterTap(id, opened || open); return; }
      rewares(); if (a.rouse) { a.rouse = false; roused(id); } });
  }
  function roused(id) { const a = at[id]; if (!a || still() || a.mode !== 'nap' || a.walk) return; if (M.el[id].fx.classList.length) { later('rouse ' + id, T(300), () => roused(id)); return; } rouse(id); }

  // ---- the page hidden: every timer and frame stopped, one on its way sat down where it is, one at a thing as before it; shown again, all
  // begun anew — one stopped off open lawn (on the path) off to a spot, a ware changed meanwhile seen to (rewares). The yard off the page
  // (another place, drawn anew): all stopped, one on its way at its way's end, one at a thing as it was before it ----
  function quiet() { const m = M; Object.keys(at).forEach(stop); m.t.forEach(clearTimeout); m.t.clear(); cancelAnimationFrame(m.raf); m.raf = 0; }
  function wake() { if (!alive() || document.hidden) return; rewares(); nightAt(); if (still()) return; Object.keys(at).forEach(life); watch(); }
  function halt() {
    const m = M; if (!m) return; M = null; left = performance.now();
    m.t.forEach(clearTimeout); cancelAnimationFrame(m.raf); m.gone.disconnect(); m.wares.disconnect(); m.fxs.disconnect(); document.removeEventListener('visibilitychange', m.vis);
    Object.values(at).forEach(halted);
  }
  // the yard drawn (renderOutside, every place: any other stops the one before): its cats put where they are to be, drawn, their buttons
  // over them, the taps on them watched, the page hidden or the yard gone, its wares changed, a doing on a part (ぎん's walk off); their day
  // and the night begun (wake: the wares seen to first); and into (he has just come in: where he walks in to) the greeting
  function mount(yard, place, into) {
    halt();
    if (place !== 'yard') return;
    settle();
    const ids = home(), w = yard.querySelector('.yworld'); if (!ids.length || !w) return;
    w.insertAdjacentHTML('beforeend', ids.map(layer).join(''));
    const m = M = { yard, el: {}, t: new Map(), raf: 0, held: {}, away: {}, him: '', still: performance.now(), moved: performance.now() };
    ids.forEach((id) => { const svg = w.querySelector(`svg.yc-cat[data-cat="${id}"]`), fx = svg.firstElementChild; m.el[id] = { svg, fx, g: fx.firstElementChild, cat: fx.querySelector('.nj-cat'), btn: yard.querySelector(`.use-btn[data-use="${id}"]`) }; put(id); });
    const touch = (e) => { if (M !== m) return; const b = e.target.closest && e.target.closest('.use-btn[data-use]'), id = b && b.dataset.use; if (!id || !m.el[id]) return;
      if (e.type === 'click') m.held[id] = performance.now(); else if (!(at[id] && at[id].walk)) return;   // (a finger down on one at rest — a pan, maybe — leaves it at what it does till a tap: re-review, M-2)
      stop(id); afterTap(id); };
    yard.addEventListener('pointerdown', touch, true); yard.addEventListener('click', touch, true);
    m.vis = () => { if (M !== m) return; if (document.hidden) quiet(); else wake(); }; document.addEventListener('visibilitychange', m.vis);
    m.gone = new MutationObserver(() => { if (M === m && !yard.isConnected) halt(); }); m.gone.observe(yard.parentNode, { childList: true });
    m.wares = new MutationObserver(() => { if (M === m) rewares(); }); const wr = yard.querySelector('.ywares'); if (wr) m.wares.observe(wr, { childList: true });
    m.fxs = new MutationObserver((rs) => rs.forEach((r) => { if (M === m && r.target.classList.contains('nj-away') && !` ${r.oldValue || ''} `.includes(' nj-away ')) walkOff(r.target.ownerSVGElement.dataset.cat); }));
    ids.forEach((id) => m.fxs.observe(m.el[id].fx, { attributes: true, attributeFilter: ['class'], attributeOldValue: true }));
    wake();
    if (into && !still()) greet(into);
  }

  // ---- a tap on one (PLACE_USE.yard, one an adopted cat): the hero beside it on his side (the other if that is no footing), as far off as
  // it is big there; before one up on a thing, looking up at it — and its card, opened over the yard (yDo: cardAt). What it does as its card
  // is shut, by how it is now: asleep a stir (だいきち its purr), awake its own ----
  function beside(id) {
    const a = at[id]; if (!a) return [yh.X, yh.Y];
    const d = 120 * yScale(a.Y), side = yh.X <= a.X ? -1 : 1, Y = a.lift ? a.Y - 12 : a.Y;
    return [[a.X + side * d, Y], [a.X - side * d, Y]].find(footing) || [a.X + side * d, Y];
  }
  const doing = (id) => { const a = at[id]; return a && a.pose === 'curl' && OWN[id][0] !== 'curl' ? [STIR[Math.floor(Math.random() * STIR.length)], 1600, 'purr'] : OWN[id].slice(1); };
  const get = (f) => ({ get: f, enumerable: true });
  PLACE_USE.yard.push(...Object.keys(OWN).map((id) => Object.defineProperties({ id, kind: 'do', fx: NEKO.FX(id), card: id, cardAt: 'yard', when: () => NK.adopted(id) }, {
    name: get(() => TOWN.NADE.name[id][0]), box: get(() => box(id)), go: get(() => beside(id)),
    pose: get(() => (at[id] && at[id].lift ? 'look' : 'crouch')), fxc: get(() => doing(id)[0]), ms: get(() => doing(id)[1]), snd: get(() => doing(id)[2]) })));

  // (tests) one free cat — awake at rest, or asleep (up at once) — off to a spot of its own now (to: that spot's key), false if none can go;
  // one free cat's own doing now (asleep: a stir), true if it played
  function strollNow(id, to) {
    if (!alive() || still()) return false;
    const can = (id ? [id] : Object.keys(at)).filter((c) => at[c] && free(c) && !at[c].act); if (!can.length) return false;
    const c = can[Math.floor(Math.random() * can.length)], a = at[c]; if (!places(c).some(([k]) => !to || k === to)) return false;
    if (a.mode === 'nap') { a.mode = 'up'; a.until = Date.now() + span(c, 'up'); rhythm(c); }
    return toSpot(c, to);
  }
  function doNow(only) {
    if (!alive() || still()) return false;
    const can = (only ? [only] : Object.keys(at)).filter((c) => at[c] && free(c) && !at[c].act); if (!can.length) return false;
    const id = can[Math.floor(Math.random() * can.length)], a = at[id];
    if (a.mode === 'nap') { if (a.pose !== 'curl') return false; yReplay(M.el[id].fx, STIR[Math.floor(Math.random() * STIR.length)], T(1600)); sound('purr'); return true; }
    return own(id);
  }
  // (tests) a thing of its now if it can be (WANT's, 'nap', 'wake'): true if begun
  function act(id, key) {
    const a = at[id]; if (!M || !a || !alive() || still()) return false;
    if (key === 'wake') return a.mode === 'nap' && free(id) ? rouse(id) : false;
    if (key === 'nap') { const o = other(id); return idle(id) && !(o && asleep(o)) && nap(id); }
    if (!ACTS[key] || !idle(id) || !(weights(id)[key] > 0)) return false;
    return ACTS[key](id);
  }
  // (the test site: 町の手帳's tools, 2026-12-05) the things one can be asked to do there, in its words, and why it may not do one now; tool:
  // that one does it now (act), else the reason, as a toast's words
  const TOOL = [['amble', '散步'], ['dash', '小跑'], ['spot', '換個位子'], ['groom', '理毛'], ['stretch', '伸懶腰'], ['yawn', '打哈欠'], ['belly', '翻肚子'], ['loaf', '香箱坐'],
    ['scratch', '後腳抓癢'], ['meow', '喵喵叫'], ['purr', '呼嚕'], ['claw', '磨爪'], ['drink', '喝水'], ['pounce', '撲過去'], ['swipe', '抓蝴蝶'], ['romp', '玩繩子'], ['own', '招牌動作'],
    ['nose', '碰鼻子'], ['chase', '追著跑'], ['cuddle', '靠著睡'], ['sitby', '坐到主角旁'], ['nap', '睡覺'], ['wake', '醒來']];
  const WHY = { claw: '樹要在畫面裡：讓主角往左走一點，或用手指把院子往右拖', drink: '要先擺出池子，而且池子在畫面裡', belly: '只在白天（6–17 點）', pounce: '只有小貓會，而且面前要有空草地',
    swipe: '只有小貓會', romp: '只有小貓會', nose: '另一隻要醒著、沒在忙（ぎん 不會主動去碰）', chase: '要有小貓，另一隻要醒著、沒在忙', cuddle: '另一隻要在睡（ぎん 不靠著睡）',
    sitby: '主角要先站著不動 8 秒', nap: '另一隻正在睡：兩隻不會同時睡', amble: '附近沒有空草地', dash: '附近沒有空草地', spot: '沒有空著的位子' };
  function tool(id, key) {
    const n = NK.name(id)[0], what = (TOOL.find((t) => t[0] === key) || [key, key])[1];
    if (!alive() || !at[id] || !home().includes(id)) return '要在院子裡才行：先回院子再按';
    if (still()) return '這台裝置開了「減少動態」，院子的貓不會動';
    if (act(id, key)) return `${n}：${what}（闔上手帳就看得到）`;
    if (key === 'wake') return asleep(id) ? `${n} 正要躺下或正在忙：等一下再按` : `${n} 沒在睡`;
    if (key === 'nap' && asleep(id)) return `${n} 已經在睡了`;
    if (asleep(id)) return `${n} 在睡覺：先按「醒來」`;
    if (!idle(id)) return `${n} 正在忙：等一下再按`;
    return `${n} 現在不能${what}：${WHY[key] || '等一下再按'}`;
  }
  return { mount, DOOR,   // (DOOR: the door step's foot, tests)
    TOOL, tool, pace: () => pace,   // (the test site's tools: the things, one done now; the timers' pace, 1 or 0.2)
    where: (id) => (home().includes(id) && at[id] ? [at[id].X, at[id].Y] : null),   // where one at home is (the hero's units), else null
    el: (id) => (M && M.el[id] ? M.el[id].fx : null),   // its part in the yard on the page (NADE: its sleep, its answer to 「またね」), else null
    strollNow, doNow, act, setPace: (k) => { pace = k > 0 ? k : 1; },   // (tests: a stroll now, one's doing now, a thing now, the timers' pace)
    weights: (id) => (M && at[id] && home().includes(id) ? weights(id) : null),   // (tests: its wants now)
    setSpot: (id, key) => { const a = at[id], s = spots()[key]; if (!M || !a || !s) return false; cancel(id); const pose = still() ? s.rest : a.mode === 'nap' ? 'curl' : 'sit';
      Object.assign(a, s, { spot: key, pose, walk: null, was: null }); if (still()) a.mode = pose === 'curl' ? 'nap' : 'up'; draw(id); put(id); return true; },   // (tests: one put at a spot at once, as it rests there: asleep or not)
    spots, now: (id) => { const a = home().includes(id) && at[id]; return a ? { X: a.X, Y: a.Y, lift: a.lift, pose: a.pose, face: a.face, spot: a.spot, goal: a.walk ? [a.walk.to.X, a.walk.to.Y] : null, mode: a.mode, act: a.act || null } : null; } };   // (tests)
})();
