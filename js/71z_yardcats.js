'use strict';
// ---------- the cats come home: the yard's adopted cats (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §10) ----------
// Each cat adopted on 猫島 (NK.home(): two at most, in the order they came) lives in the yard (#/outside), drawn as the island draws it
// (NEKO.art: side on, in its own coat) at the island's size against the hero (NEKO.size × yScale × YF): each its own layer — an svg.land, so
// 猫島's nj- CSS moves its parts and plays its doings — z-index 300 − Y with the hero and the wares, its button (PLACE_USE.yard, below) going
// along with it. By day it sits at a spot of the yard — the door step, under the tree, the lawn by the path, beside the mailbox; on the 縁台
// asleep, by the pond watching the koi (じーっ once as it sits there), beside the stone lantern and beside the tanuki while those are put out
// — and curls up asleep 6 s after it sat down (by the pond it keeps watching); it strolls to another spot now and then (25–45 s, 40 px a
// second, round what stands there: yRoute) and does its own doing every 12–20 s in its island home pose (こてつ bats at a butterfly: no float
// here), one asleep up a moment for it. By night (18–6) both curl up by the door step: at 18:00 they walk there (one whose card is open or
// that is busy, once it is free). As the hero comes out of the door or home along a way, the first of them that is free trots to where he
// walks in to and sits by him there, facing him (not by night). A tap walks him over and opens its card over the yard (NADE: at 'yard', spec
// §6.3); one tapped stops where it is, and is kept there while its card is open. Motion reduced: each put where it is to be — nothing walks,
// no doing, no greeting. The yard drawn anew keeps them where they were (as 猫島's R12: one on its way at its way's end, sat down); a ware
// put away or moved, or put out where one is, it goes to another spot. Every timer and frame stops as the yard leaves the page, and while
// the page is hidden.
const YCATS = (() => {
  const YF = 2.85;   // drawn NEKO.size × yScale(Y) × YF: against the hero as the island's are (こてつ sat beside him there: 0.48 of his height)
  const SPEED = 40, TROT = 140, HOLD = 6000;   // px a second strolling, trotting to him; how long a tap keeps one the hero's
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
  // each cat's own doing — in its island home pose (だいきち's a curl: it purrs curled up), [pose, fxc, ms, sound] (CSS nj-…) — and asleep a stir
  const OWN = { tora: ['curl', 'nj-purr', 2600, 'purr'], mike: ['home', 'nj-meow', 1800, 'meow'], kuro: ['home', 'nj-yawn', 2200, 'meow'], shiro: ['home', 'nj-blink', 2600, 'purr'],
    chatora: ['home', 'nj-roll', 2000, 'purr'], hai: ['home', 'nj-snub', 1400, 'meow'], ko1: ['home', 'nj-bat', 1800, 'meow'], ko2: ['home', 'nj-pounce', 1400, 'meow'], ko3: ['home', 'nj-tumble', 1600, 'meow'] };
  const STIR = ['nj-flick', 'nj-twitch', 'nj-settle'];
  // the butterfly こてつ bats at in its home pose (as on the island it bats the net's float): over its raised paw, its wings beating (yc-)
  const FLY = '<g class="yc-fly"><g class="yc-wing"><path d="M17 -27 q-7.6 -6.8 -8.8 -.6 q.8 3.6 8.8 .6 Z M17 -27 q7.6 -6.8 8.8 -.6 q-.8 3.6 -8.8 .6 Z" fill="#ffe27a" stroke="#c8962a" stroke-width=".6"/>'
    + '<circle cx="12.6" cy="-28.4" r="1.1" fill="#e8963a"/><circle cx="21.4" cy="-28.4" r="1.1" fill="#e8963a"/></g><path d="M17 -29.6 v5" stroke="#5a4632" stroke-width="1" stroke-linecap="round"/></g>';

  // where each is and how: { X, Y (the hero's units: on the ground under it), lift (px it is up on a thing), pose (sit, curl, walk, home: its
  // doing's), was (its pose before the doing), face, spot (the key of the one it is at; null: by the hero), rest (curl or sit: how it rests
  // there), walk } — kept across the yard drawn anew: settled, the band, the day and who is home they were put for
  let at = {}, settled = '', M = null, pace = 1;   // M: the yard on the page { yard, el: each cat's parts, t: timers by name, raf, held: when each was tapped }
  const T = (ms) => ms * pace, rnd = (a, b) => a + Math.random() * (b - a);
  const still = () => Boolean(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const alive = () => Boolean(M && M.yard.isConnected);
  const home = () => NK.home().filter((id) => OWN[id]);
  const night = () => { const h = TOWNEV.now(); return h >= 18 || h < 6; };
  const when = () => { const h = TOWNEV.now(), d = new Date(TOWNEV.today()); if (h < 6) d.setDate(d.getDate() - 1);
    return `${h >= 6 && h < 10 ? 0 : h >= 10 && h < 14 ? 1 : h >= 14 && h < 18 ? 2 : 3} ${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
  const seed = (s) => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };   // FNV-1a
  const scale = (id, a) => NEKO.size(id) * yScale(a.Y) * YF;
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

  // ---- each put where the hour has it as the yard is drawn: by night in its bed by the door step, curled up; by day at a spot picked by the
  // band (6–10, 10–14, 14–18) and the day (seeded, as 猫島's), 60 px from the other's, as it rests there — in the band, the day and with the
  // cats it was put for, each where it is ----
  function settle() {
    const ids = home(), key = `${when()} ${ids.join()}`;
    if (key === settled && ids.every((id) => at[id])) return;
    settled = key; at = {};
    const bs = night() ? beds() : null;
    ids.forEach((id) => {
      if (night()) { at[id] = Object.assign({ pose: 'curl', walk: null }, bs[id]); return; }
      const ss = Object.entries(spots()).filter(([, s]) => clearOf([s.X, s.Y], id)), [k, s] = ss.length ? ss[seed(`${id} ${key}`) % ss.length] : ['door', { X: SPOTS.door[0], Y: SPOTS.door[1], face: 1, rest: 'curl', lift: 0 }];
      at[id] = { X: s.X, Y: s.Y, face: s.face, lift: s.lift, rest: s.rest, spot: k, pose: s.rest, walk: null };
    });
  }
  // one stopped on its way or at its doing as the yard leaves the page (drawn anew: there so) — at its way's end, sat; as it was before it
  const halted = (a) => { if (a.walk) { const s = a.walk.to; Object.assign(a, { X: s.X, Y: s.Y, face: s.face, lift: s.lift, rest: s.rest, spot: s.spot, walk: null }); } if (a.pose === 'walk') a.pose = 'sit'; if (a.was) { a.pose = a.was; a.was = null; } };

  // ---- its layer: the cat placed (its feet at X, Y + lift), as big as it is drawn there, over those further back; turned its way; its button
  // over it (useBtnAt), over its layer ----
  const cls = (a) => `nj-cat nj-${a.pose}`;
  const artOf = (id, a) => NEKO.art(id, a.pose, a.face) + (a.pose === 'home' && id === 'ko1' ? FLY : '');
  const layer = (id) => { const a = at[id]; return `<svg class="land yc-cat" data-cat="${id}" viewBox="-34 -46 68 52" aria-hidden="true"><g data-fx="${NEKO.FX(id)}"><g transform="scale(${a.face} 1)"><g class="${cls(a)}">${artOf(id, a)}</g></g></g></svg>`; };
  // its button's box (land units, as PLACE_USE's): over it as it is drawn (40 of its units across: as wide as it is on its way), 34 × 30 at least
  const box = (id) => { const a = at[id]; if (!a) return [0, 0, 0, 0]; const [X0, X1, Y0, Y1] = btnAt(id, a.X, a.Y, a.lift); return [X0 + 600, 370 - Y1, X1 + 600, 370 - Y0].map(Math.round); };
  function put(id) {
    const e = M.el[id], a = at[id], z = 300 - Math.round(a.Y);
    Object.assign(e.svg.style, { transform: `translate(${a.X.toFixed(1)}px,${(-(a.Y + a.lift)).toFixed(1)}px) scale(${scale(id, a).toFixed(3)})`, zIndex: String(z) });
    if (e.btn) { const p = useBtnAt('yard', { box: box(id) }); Object.assign(e.btn.style, { marginLeft: `${p.left}px`, bottom: `${p.bottom}px`, width: `${p.width}px`, height: `${p.height}px`, zIndex: String(z + 2) }); }
  }
  function draw(id) { const e = M.el[id], a = at[id]; e.g.setAttribute('transform', `scale(${a.face} 1)`); e.cat.setAttribute('class', cls(a)); e.cat.innerHTML = artOf(id, a); }

  // ---- its timers (named: one replaces the last), paced by setPace, gone with the yard; free: there, not on its way, not tapped a moment ago,
  // not at a doing, not in the card open ----
  function later(name, ms, fn) {
    const m = M; clearTimeout(m.t.get(name));
    m.t.set(name, setTimeout(() => { m.t.delete(name); if (M !== m) return; if (!alive()) { halt(); return; } fn(); }, ms));
  }
  const drop = (name) => { clearTimeout(M.t.get(name)); M.t.delete(name); };
  const petting = () => typeof NADE === 'object' && Boolean(NADE.now());
  const free = (id) => { const e = M && M.el[id], a = at[id]; return Boolean(e && a) && !a.walk && performance.now() - (M.held[id] || -1e9) > HOLD && !e.fx.classList.length && ((typeof NADE === 'object' && NADE.now()) || {}).id !== id; };

  // ---- on its way: over to a spot (to: { X, Y, face, rest, lift, spot }) in its walking drawing at v px a second (trotting quicker), round
  // what stands there (yRoute) — down off a thing first (hopping down, as it hopped up), to before one it goes up onto — its layer and
  // button with it every frame, turned each way it goes; there it sits ----
  function walk(id, to, v = SPEED) {
    const a = at[id], goal = to.lift ? [to.X, to.Y - 10] : [to.X, to.Y], pts = yRoute('yard', [a.X, a.Y], goal), seg = [], up = a.lift; let len = 0;
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (d) { seg.push([pts[i - 1], pts[i], len, d]); len += d; } }
    a.lift = 0; a.spot = null; a.was = null; drop('settle ' + id);
    if (!seg.length) { arrive(id, to); return; }
    a.walk = { seg, len, d: 0, t: performance.now(), v, to, on: null }; a.pose = 'walk'; draw(id); put(id);
    M.el[id].cat.classList.toggle('nj-trot', v > SPEED);
    if (up && !still()) hopDown(id, up);
    if (!M.raf) M.raf = requestAnimationFrame(frame);
  }
  // down off a thing as it sets off (fix round 1, Minor 3): its layer and button on the ground at once, its drawing from up there (its
  // units: up px at its size) down to it with a hop — yc-down on the part turning it (draw leaves that one's class be)
  function hopDown(id, up) { const e = M.el[id]; e.g.style.setProperty('--yc-up', `${(up / scale(id, at[id])).toFixed(2)}px`); yReplay(e.g, 'yc-down', 520); }
  function frame(now) {
    const m = M; if (!m) return; m.raf = 0;
    if (!alive()) { halt(); return; }
    Object.keys(at).forEach((id) => {
      const a = at[id], w = a.walk; if (!w || !m.el[id]) return;
      w.d = Math.min(w.len, w.d + Math.max(0, now - w.t) / 1000 * w.v); w.t = now;
      const q = w.seg.find((s) => w.d <= s[2] + s[3]) || w.seg[w.seg.length - 1], k = (w.d - q[2]) / q[3];
      if (q !== w.on) { w.on = q; const dx = q[1][0] - q[0][0]; if (Math.abs(dx) > 1 && Math.sign(dx) !== a.face) { a.face = Math.sign(dx); draw(id); m.el[id].cat.classList.toggle('nj-trot', w.v > SPEED); } }   // round a corner: turned the new way
      a.X = q[0][0] + (q[1][0] - q[0][0]) * k; a.Y = q[0][1] + (q[1][1] - q[0][1]) * k;
      if (w.d >= w.len) { a.walk = null; arrive(id, w.to); } else put(id);
    });
    if (M === m && !m.raf && Object.values(at).some((a) => a.walk)) m.raf = requestAnimationFrame(frame);
  }
  // there: sat down facing the spot's way — up onto a thing with a hop; by the pond じーっ at the koi (TOWN.NADE's pop) — and kept there
  // 6 s (settleSoon: no stroll takes one just come to a spot off again first — as 猫島's, it sat a moment and went), where it rests curled
  // asleep then once left be; a greeter kept by where he walks in to till he is in (home along the far path he comes a while after it)
  function arrive(id, to) {
    const a = at[id], e = M.el[id];
    Object.assign(a, { X: to.X, Y: to.Y, face: to.face, lift: to.lift, rest: to.rest, spot: to.spot, pose: 'sit', walk: null }); draw(id); put(id);
    if (to.lift && !still()) yReplay(e.cat, 'nj-hop', 600);
    if (to.spot === 'pond') yPop(M.yard, a.X + 600, 370 - (a.Y + 40 * scale(id, a)), TOWN.NADE.pop.jiito[0]);
    if (to.greet) waitHim(id); else settleSoon(id);
  }
  const coming = () => Boolean(M.yard.querySelector('.yhero:is(.walk, .run, .out, .climb)'));   // the hero on his way (in)
  function waitHim(id) { later('settle ' + id, T(1000), () => (coming() ? waitHim(id) : settleSoon(id))); }
  function settleSoon(id) { later('settle ' + id, T(6000), () => { const a = at[id]; if (!a || a.pose !== 'sit' || a.rest === 'sit') return; if (!free(id)) { settleSoon(id); return; } a.pose = 'curl'; draw(id); }); }
  // one on its way touched (its button; the yard's own listeners come before the page's): it stops and sits where it is, before the tap's
  // way over to it is read; tapped, it is the hero's a while (HOLD) and while its card is open
  function stop(id) { const a = at[id]; if (!a || !a.walk) return; a.walk = null; a.pose = 'sit'; draw(id); put(id); }

  // ---- strolls and doings ----
  const strolls = () => later('stroll', T(rnd(25000, 45000)), () => { if (!still() && !petting() && !night()) strollNow(); strolls(); });
  const idles = () => later('idle', T(rnd(12000, 20000)), () => { if (!still() && !petting()) doNow(); idles(); });
  // one at home (id: that one; else any) that is free up and off to a free spot of its own (to: that spot's key) — not one just come to a
  // spot, sat there till it curls up; false if none can go (by night none)
  function strollNow(id, to) {
    if (!alive() || still() || night()) return false;
    const can = (id ? [id] : Object.keys(at)).filter((c) => at[c] && free(c) && !M.t.has('settle ' + c)); if (!can.length) return false;
    const c = can[Math.floor(Math.random() * can.length)], ss = Object.entries(spots()).filter(([k, s]) => k !== at[c].spot && (!to || k === to) && clearOf([s.X, s.Y], c));
    if (!ss.length) return false;
    const [k, s] = ss[Math.floor(Math.random() * ss.length)];
    walk(c, Object.assign({ spot: k }, s)); return true;
  }
  // one free cat's own doing unasked (only: that one; not one just come to a spot, nor one waiting for him: settling): by day in its island
  // home pose (one curled up gets up a moment for it: decision 2), then as it was (sat: curled up 6 s on) — one asleep on the 縁台 only
  // stirring, one by the pond staying sat watching (だいきち's purr played sat: Ruling R18); by night a stir in its sleep; no words, its sound
  // soft. True if it played
  function doNow(only) {
    const can = (only ? [only] : Object.keys(at)).filter((c) => at[c] && free(c) && !M.t.has('settle ' + c)); if (!can.length) return false;
    const id = can[Math.floor(Math.random() * can.length)], a = at[id], e = M.el[id];
    if (night() || (a.pose === 'curl' && a.spot === 'engawa')) { if (a.pose !== 'curl') return false; yReplay(e.fx, STIR[Math.floor(Math.random() * STIR.length)], 1600); SND.play('purr', { vol: 0.25 }); return true; }
    const [own, fxc, ms, snd] = OWN[id], pose = own === 'curl' && a.rest === 'sit' ? 'sit' : own;
    a.was = a.pose; a.pose = pose; draw(id); yReplay(e.fx, fxc, ms); SND.play(snd, { vol: 0.25 });
    later('own ' + id, ms, () => { if (a.pose !== pose || !a.was) return; a.pose = pose === 'curl' ? 'curl' : ((NADE.now() || {}).id === id ? 'sit' : a.was); a.was = null; draw(id); if (a.pose === 'sit' && a.rest !== 'sit') settleSoon(id); });   // (its card opened meanwhile: awake)
    return true;
  }

  // ---- the hero come in (out of the door, home along a way: into, where he walks in to): the first at home that is free trots over and
  // sits by him there, facing him — the nearest of a few seats about him on open lawn, its button clear of the taps there (fix round 2), 30
  // px from the other cat — and waits there for him ----
  function greet(into) {
    const id = home().find(free); if (!id) return;
    const a = at[id], seats = [[-46, 0], [46, 0], [-40, -26], [40, -26], [-40, 26], [40, 26]].map(([dx, dy]) => [into[0] + dx, into[1] + dy]).filter((q) => onLawn(q) && clearAt(id, q[0], q[1]) && clearOf(q, id, 30));
    const q = seats.sort((p, r) => Math.hypot(p[0] - a.X, p[1] - a.Y) - Math.hypot(r[0] - a.X, r[1] - a.Y))[0]; if (!q) return;
    walk(id, { X: q[0], Y: q[1], face: into[0] < q[0] ? -1 : 1, rest: 'curl', lift: 0, spot: null, greet: true }, TROT);
  }
  // ---- by night (18–6) to bed by the door step: each as it is free (its card shut, its doing done) walks there — put there with motion
  // reduced; asked again at 18:00 and at 6:00 (a second on at least), with the yard's timers ----
  function nightAt() {
    const h = TOWNEV.now(), n = h >= 18 || h < 6;
    if (n) toBed();
    later('night', T(Math.max(1000, (n ? (h >= 18 ? 30 - h : 6 - h) : 18 - h) * 3600000)), nightAt);
  }
  function toBed() {
    const bs = beds();
    home().forEach((id) => {
      const a = at[id], b = bs[id]; if (!a || atBed(a, b) || (a.walk && atBed(a.walk.to, b))) return;
      if (!free(id)) { later('bed', T(1000), toBed); return; }
      if (still()) { Object.assign(a, b, { pose: 'curl', walk: null }); draw(id); put(id); } else walk(id, b);
    });
  }
  // ---- a ware put out, moved or put away (擺設, another device), the page shown again, a tapped one's card shut: one up on a ware or by it
  // whose spot is gone or moved, one by night whose bed a ware is now over (its bed moved: beds), or one by day off open lawn or with its
  // button over a tap (a ware now stands there; stopped on its way on the path) — off to its bed by night, by day to a spot of the yard's
  // (put there with motion reduced; one not free, once it is) ----
  function rewares() {
    const all = spots(), bs = night() ? beds() : {};
    Object.keys(at).forEach((id) => {
      const a = at[id], s = a.spot && all[a.spot], b = bs[id];
      if (a.walk || (b ? atBed(a, b) : s ? Math.hypot(s.X - a.X, s.Y - a.Y) < 1 : (!a.spot || /^bed/.test(a.spot)) && onLawn([a.X, a.Y]) && clearAt(id, a.X, a.Y))) return;   // (by day: in its bed, by him or stopped, on open lawn, its button clear)
      if (!free(id)) { later('wares', T(1000), rewares); return; }
      const ss = Object.entries(all).filter(([, q]) => clearOf([q.X, q.Y], id)), [k, q] = b ? [b.spot, b] : ss[Math.floor(Math.random() * ss.length)] || [];
      if (!k) return;
      if (still()) { Object.assign(a, q, { spot: k, pose: q.rest, walk: null }); draw(id); put(id); } else walk(id, Object.assign({ spot: k }, q));
    });
  }

  // ---- ぎん walked off its close-up (NADE's nj-away on its part, as 猫島's; fix round 1, Minor 2): up at once (its card shut) and off to
  // the yard's spot furthest from him, of those open to it (not its own, 60 px from the other cat) — by day; by night and with motion
  // reduced it stays ----
  function walkOff(id) {
    const a = at[id]; if (!a || !alive() || still() || night()) return;
    if (a.walk || (NADE.now() || {}).id === id) { later('away ' + id, T(500), () => walkOff(id)); return; }
    const far = (s) => Math.hypot(s.X - yh.X, s.Y - yh.Y), [k, s] = Object.entries(spots()).filter(([q, p]) => q !== a.spot && clearOf([p.X, p.Y], id)).sort((p, q) => far(q[1]) - far(p[1]))[0] || [];
    if (k) walk(id, Object.assign({ spot: k }, s));
  }
  // ---- one touched (its button; fix round 1, Minor 4): once its card has been open and is shut — or none came (its hold run out, the hero
  // not on his way to it) — one left off open lawn (stopped on its way on the path) off to a spot (rewares: once it is free) ----
  function afterTap(id, seen = false) {
    later('tap ' + id, T(500), () => { const open = (NADE.now() || {}).id === id;
      if (open || (!seen && (performance.now() - (M.held[id] || -1e9) <= HOLD || coming()))) afterTap(id, seen || open); else rewares(); });
  }

  // ---- the page hidden: every timer and frame stopped, one on its way sat down where it is; shown again, all begun anew — one stopped off
  // open lawn (on the path) off to a spot, a ware changed meanwhile seen to (rewares). The yard off the page (another place, drawn anew): all
  // stopped, one on its way at its way's end, one at its doing as it was ----
  function quiet() { const m = M; m.t.forEach(clearTimeout); m.t.clear(); cancelAnimationFrame(m.raf); m.raf = 0; Object.keys(at).forEach((id) => { stop(id); if (at[id].was) { halted(at[id]); draw(id); } }); }
  function wake() { if (alive() && !document.hidden) { rewares(); strolls(); idles(); nightAt(); Object.keys(at).forEach((id) => { if (at[id].pose === 'sit' && at[id].rest !== 'sit') settleSoon(id); }); } }
  function halt() {
    const m = M; if (!m) return; M = null;
    m.t.forEach(clearTimeout); cancelAnimationFrame(m.raf); m.gone.disconnect(); m.wares.disconnect(); m.fxs.disconnect(); document.removeEventListener('visibilitychange', m.vis);
    Object.values(at).forEach(halted);
  }
  // the yard drawn (renderOutside, every place: any other stops the one before): its cats put where they are to be, drawn, their buttons
  // over them, the taps on them watched, the page hidden or the yard gone, its wares changed, a doing on a part (ぎん's walk off); strolls,
  // doings and the night begun (wake: the wares seen to first); and into (he has just come in: where he walks in to) the greeting
  function mount(yard, place, into) {
    halt();
    if (place !== 'yard') return;
    settle();
    const ids = home(), w = yard.querySelector('.yworld'); if (!ids.length || !w) return;
    w.insertAdjacentHTML('beforeend', ids.map(layer).join(''));
    const m = M = { yard, el: {}, t: new Map(), raf: 0, held: {} };
    ids.forEach((id) => { const svg = w.querySelector(`svg.yc-cat[data-cat="${id}"]`), fx = svg.firstElementChild; m.el[id] = { svg, fx, g: fx.firstElementChild, cat: fx.querySelector('.nj-cat'), btn: yard.querySelector(`.use-btn[data-use="${id}"]`) }; put(id); });
    const touch = (e) => { if (M !== m) return; const b = e.target.closest && e.target.closest('.use-btn[data-use]'), id = b && b.dataset.use; if (!id || !m.el[id]) return; if (e.type === 'click') m.held[id] = performance.now(); stop(id); afterTap(id); };
    yard.addEventListener('pointerdown', touch, true); yard.addEventListener('click', touch, true);
    m.vis = () => { if (M !== m) return; if (document.hidden) quiet(); else wake(); }; document.addEventListener('visibilitychange', m.vis);
    m.gone = new MutationObserver(() => { if (M === m && !yard.isConnected) halt(); }); m.gone.observe(yard.parentNode, { childList: true });
    m.wares = new MutationObserver(() => { if (M === m) rewares(); }); const wr = yard.querySelector('.ywares'); if (wr) m.wares.observe(wr, { childList: true });
    m.fxs = new MutationObserver((rs) => rs.forEach((r) => { if (M === m && r.target.classList.contains('nj-away') && !` ${r.oldValue || ''} `.includes(' nj-away ')) walkOff(r.target.ownerSVGElement.dataset.cat); }));
    ids.forEach((id) => m.fxs.observe(m.el[id].fx, { attributes: true, attributeFilter: ['class'], attributeOldValue: true }));
    wake();
    if (into && !still() && !night()) greet(into);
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

  return { mount, DOOR,   // (DOOR: the door step's foot, tests)
    where: (id) => (home().includes(id) && at[id] ? [at[id].X, at[id].Y] : null),   // where one at home is (the hero's units), else null
    el: (id) => (M && M.el[id] ? M.el[id].fx : null),   // its part in the yard on the page (NADE: its sleep, its answer to 「またね」), else null
    strollNow, doNow, setPace: (k) => { pace = k > 0 ? k : 1; },   // (tests: a stroll now, one's doing now, the timers' pace)
    setSpot: (id, key) => { const a = at[id], s = spots()[key]; if (!M || !a || !s) return false; Object.assign(a, s, { spot: key, pose: s.rest, walk: null, was: null }); drop('settle ' + id); draw(id); put(id); return true; },   // (tests: one put at a spot at once, as it rests there)
    spots, now: (id) => { const a = home().includes(id) && at[id]; return a ? { X: a.X, Y: a.Y, lift: a.lift, pose: a.pose, face: a.face, spot: a.spot, goal: a.walk ? [a.walk.to.X, a.walk.to.Y] : null } : null; } };   // (tests)
})();
