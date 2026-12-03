'use strict';
// ---------- 猫島's cats by their bond (2026-12-03: docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §8; plan Task 6) ----------
// What the island's cats do by their paws (NK) — off a tour, with motion, no card open; NEKO draws and walks them (its kit, NEKO.kit()),
// NEKOBOND decides. The hero landed off 健二's boat: the free one with the most paws (2 and more; ties as the island lists them: tora,
// mike, kuro, shiro, chatora, hai, ko1, ko2, ko3) comes over to near where he lands and sits facing him, and goes back to its round once he
// walks off (120 px from where he landed) or 15 s on. The free one with the most paws (4 and more; one at most — a greeter with 4 stays on
// as it) follows him about the island along his own way (the trail: where his feet have been, a way round what stands there where he
// jumps), 60 px behind him; sat when he stops, sat waiting while a card is open, while it is tapped or doing something; ぎん 120 px behind,
// and sat looking away while he faces it. As he leaves by boat (健二's question, yes), a cat at 5 paws following him — with motion reduced
// the island's first at 5, taken to have come along — is talked of (NK.adoptTalk) before his 乗れ: adopted, it hops into the boat and
// rides home with him; else it sits on the quay as the boat goes. Its timers and frame are NEKO's (gone with the island, paced by
// NEKO.setPace), its watch on him let go with the island too (NEKO.halt → halt); with no cat at 2 paws nothing of it runs.
const NEKOBOND = (() => {
  const GREET = 2, FOLLOW = 4, FULL = 5;
  const BEHIND = 60, ALOOF = 120;   // how far behind him along his way it keeps; ぎん
  const OFF = 120, STAY = 15000;   // the greeter goes back: he is this far from where he landed (decision 7), or it has sat by him this long
  const TROT = 140, RUN = 260;   // px a second: after him at the least, trotting; catching up with him stood still, at the most
  // a greeter's seat by where he lands: on the side it comes from, a little nearer us than him (land units from his feet)
  const SEATS = [[44, 28], [-44, 28], [56, 4], [-56, 4], [26, 40], [-26, 40]];
  let K = null, mo = null, last = null;   // NEKO's kit for the island on the page; the watch on the hero; his feet the frame before
  let landAt = null, greeter = null, follower = null, leaving = false;   // where he landed; { id, sat }; { id, pts, cum, s, t, hv, sat, aside }; the boat's talk on
  const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
  const side = (p, q) => (q[0] >= p[0] ? 1 : -1);   // facing from p toward q
  const feet = () => { const q = yh.use ? yh.use.up : [yh.X, yh.Y]; return [q[0] + 600, 370 - q[1]]; };   // the hero's feet in the land's units (sat on a thing: where he got up onto it)
  const paws = (id) => (NK.adopted(id) ? 0 : NK.paws(id));
  const ours = (id) => Boolean((greeter && greeter.id === id) || (follower && follower.id === id));
  const carded = () => typeof NADE === 'object' && Boolean(NADE.now());
  // the one with the most paws (min and more), free or ours already; ties as the island lists them (the sort keeps their order)
  const top = (min) => K.ids().filter((id) => paws(id) >= min && (ours(id) || K.free(id))).sort((a, b) => paws(b) - paws(a))[0] || null;
  const bonded = () => K.ids().some((id) => paws(id) >= GREET);
  const walkedOff = () => Boolean(landAt) && dist(feet(), landAt) > OFF;

  // the island drawn (NEKO.mount; landed: off 健二's boat just now): a landing begins anew — a greeter comes; drawn anew (the hour's
  // redraw) a greeter on its way is at its seat (NEKO kept it where it was going) and one following goes on along its trail from where it
  // is (anew from there only if it is not where the trail has it: a way anew bent round what stands there, and it shifted)
  // (fix round 1: any drawing of the island ends a boat's talk — gone by boat, or left by the menu, the talk shut with the page: it was
  // kept on, and nothing followed him for the rest of the visit)
  function mount(yard, landed) {
    K = NEKO.kit(); if (mo) mo.disconnect(); mo = null; last = null; leaving = false;
    if (landed) { greeter = follower = null; NEKO.ISLE.forEach((id) => K.busy(id, false)); const [X, Y] = NEKO.ARRIVE[1]; landAt = [X + 600, 370 - Y]; }
    if (K.still() || !bonded()) { drop(); return; }
    const h = yard.querySelector('.yhero'); if (h) { mo = new MutationObserver(go); mo.observe(h, { attributes: true, attributeFilter: ['style'] }); }
    if (landed) greet();
    else if (greeter && !greeter.sat) greeted(greeter.id);
    else if (greeter) K.later('greet', STAY, back);
    if (follower) { if (dist(along(follower, follower.s)[0], K.where(follower.id)) > 2) rejoin(); go(); }
    tick();
  }
  function drop() { [greeter, follower].forEach((r) => { if (r && K) K.busy(r.id, false); }); greeter = follower = null; }
  // the island off the page (NEKO.halt; the final review: the watch was let go only at the next mount): the watch on him and the island's
  // kit let go — who greets and who follows kept for the island drawn anew (mount)
  function halt() { if (mo) mo.disconnect(); mo = null; last = null; K = null; }
  // the page shown again (NEKO's wake): what was under way goes on
  function wake() {
    if (!K || !K.alive() || leaving) return;
    if (greeter && !greeter.sat) greet(greeter.id); else if (greeter) K.later('greet', STAY, back);
    if (follower) go();
    if (greeter || follower || bonded()) tick();
  }

  // ---- the greeting: over to its seat by where he lands, trotting, and sat facing him — the nearest seat on open ground, clear of the
  // other cats and of 健二 and みお as they are drawn (up from their feet: a cat there was hidden behind みお at her stall) ----
  function greet(id = top(GREET)) {
    if (!id) return;
    const p = K.where(id), seat = SEATS.map(([dx, dy]) => [landAt[0] + dx, landAt[1] + dy]).filter((q) => K.clear(id, q) && !people().some((s) => inFigure(s, q))).sort((a, b) => dist(a, p) - dist(b, p))[0];
    if (!seat) { if (greeter && greeter.id === id) { greeter = null; K.busy(id, false); } return; }   // (none clear: no greeting)
    greeter = { id, sat: false }; K.busy(id, true);
    K.walkTo(id, seat, () => greeted(id), TROT);
  }
  // 健二's feet by his boat, みお's at her stall while she is there (NK.stallOpen: 10–21; the final review: after 21 a seat was kept clear of
  // her all the same)
  const people = () => Object.entries(TOWN.SPOTS.nekojima || {}).filter(([k]) => k !== 'stall' || NK.stallOpen()).map(([, s]) => [s.X + 600, 370 - s.Y]);
  const inFigure = ([x, feet], [qx, qy]) => Math.abs(qx - x) < 40 && qy > feet - 90 && qy < feet + 16;   // within one's figure, or just before its feet
  function greeted(id) {
    if (!greeter || greeter.id !== id) return;
    greeter.sat = true; K.sit(id, side(K.where(id), feet()));
    if (paws(id) >= FOLLOW) { greeter = null; follow(id); return; }   // with 4 paws: on after him from there (decision 3)
    if (walkedOff()) back(); else K.later('greet', STAY, back);
  }
  // to its round (NEKO: its spot for the hour) — not from under its own card, nor tapped a moment ago: a second later
  function back() {
    if (!greeter) return; const id = greeter.id;
    if (carded() || !K.free(id)) { K.later('greet', 1000, back); return; }
    greeter = null; K.drop('greet'); K.back(id);
  }

  // ---- following: along the trail of where his feet have been, from where it is (a way round what stands between) ----
  function follow(id) { follower = { id, pts: [], cum: [], s: 0, t: 0, hv: 0, sat: false, aside: false }; K.busy(id, true); rejoin(); go(); }
  function rejoin() {
    const f = follower; f.pts = K.way(f.id, K.where(f.id), feet()); f.cum = [0]; f.s = 0;
    for (let i = 1; i < f.pts.length; i++) f.cum.push(f.cum[i - 1] + dist(f.pts[i - 1], f.pts[i]));
  }
  // his feet put on the trail's end — straight on where that is open ground all along; else a cat's way round what stands there (a jump, as
  // a redraw sets him down elsewhere; him behind the bench or the low crates — the cats keep off their tops (B11; fix round 1: it walked
  // along them on his heels, its paws hidden behind them) — to the nearest it may go, him stood on one of those); what is behind it let go
  function extend(f, q) {
    const end = f.pts[f.pts.length - 1], d = dist(end, q); if (d < 2) return;
    const add = (r) => { const z = f.pts[f.pts.length - 1], l = dist(z, r); if (l < 0.5) return; f.cum.push(f.cum[f.cum.length - 1] + l); f.pts.push(r); };
    if (d <= 40 && K.open(end, q)) add(q); else K.way(f.id, end, q).slice(1).forEach(add);
    while (f.pts.length > 2 && f.cum[1] < f.s - 2) { f.pts.shift(); f.cum.shift(); }
  }
  // the trail's point s px along it, and which way it goes there (0: straight up or down it)
  function along(f, s) {
    let i = 0; while (i < f.pts.length - 2 && f.cum[i + 1] < s) i++;
    const a = f.pts[i], b = f.pts[i + 1] || a, k = Math.max(0, Math.min(1, (s - f.cum[i]) / ((f.cum[i + 1] - f.cum[i]) || 1)));
    return [[a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k], Math.abs(b[0] - a[0]) > 0.5 ? Math.sign(b[0] - a[0]) : 0];
  }
  // he faces it: turned its way (not seen from behind), near enough to see it
  const faced = (p, q) => !yh.back && (p[0] < q[0] ? yh.flip : !yh.flip) && dist(p, q) < 260;
  // one frame of it after him: true while it moves. As fast as he goes (his trail's growth, smoothed) and a little more the further it is
  // from where it keeps (it keeps up as he runs: it was off the screen behind him), trotting at the least; to him stood still, a run at most
  function trail(now, q) {
    const f = follower, id = f.id, dt = f.t ? Math.min(0.1, (now - f.t) / 1000) : 0; f.t = now;
    if (K.gone(id)) { K.busy(id, false); follower = null; return false; }   // walked off (ぎん's プイッ): back home a while later, free
    const p = K.where(id), sit = (face, aside) => { if (!f.sat || f.aside !== aside) { K.sit(id, face, aside); f.sat = true; f.aside = aside; } };
    if (carded() || leaving || !K.free(id)) { sit(0, false); f.hv = 0; return false; }   // a card open, the boat's talk, tapped, doing something: it waits
    const L0 = f.cum[f.cum.length - 1]; extend(f, q);
    const L = f.cum[f.cum.length - 1], ahead = L - f.s;
    if (dt) f.hv = f.hv * 0.6 + Math.min(900, (L - L0) / dt) * 0.4;
    if (ahead > 20 && dist(p, q) < 0.6 * ahead) { rejoin(); return true; }   // he came back by it: from where it is, not round his loop
    if (id === 'hai' && faced(p, q)) { sit(side(p, q), true); return false; }   // ぎん, looked at: sat, its head turned away
    const goal = Math.max(f.s, L - (id === 'hai' ? ALOOF : BEHIND)), err = goal - f.s;
    if (err < 0.5) { sit(side(p, q), false); return false; }   // as far behind as it keeps: sat facing him
    const v = Math.min(Math.max(TROT, f.hv) + 3 * err, Math.max(RUN, f.hv * 1.3));
    f.s = Math.min(goal, f.s + v * dt); f.sat = false; f.aside = false;
    const [r, dir] = along(f, f.s); K.step(id, r, dir, v);
    return true;
  }
  // a frame (NEKO's), while he moves or one of them does: the greeter turned to him, or back to its round once he walks off; the follower on
  const go = () => { if (K && (greeter || follower)) K.frame(frame); };
  function frame(now) {
    const q = feet(), moved = !last || dist(q, last) > 0.3; last = q;
    if (greeter && greeter.sat) { if (walkedOff()) back(); else if (moved) K.sit(greeter.id, side(K.where(greeter.id), q)); }
    const on = Boolean(follower) && trail(now, q);
    if (moved || on) go();
  }
  // now and then: a greeter stopped on its way (tapped there) taken as come; one come to 4 paws (a card shut) or back from walking off
  // begins to follow (none while a card is open); one with more paws than the follower takes over from it (that one back to its round);
  // the follower looks again whether it may go on (a card shut, its doing over, its tap a while ago: he may be standing still, so no frame
  // of his asks)
  function tick() {
    if (!K || !K.alive()) return;
    if (greeter && !greeter.sat && !leaving && !carded() && K.free(greeter.id)) greeted(greeter.id);
    const id = !leaving && !carded() && top(FOLLOW);
    if (id && (!follower || (id !== follower.id && paws(id) > paws(follower.id))) && !(greeter && greeter.id === id && !greeter.sat)) {
      if (follower) K.back(follower.id);
      if (greeter && greeter.id === id) { greeter = null; K.drop('greet'); }
      follow(id);
    } else if (follower) go();
    K.later('tick', 1000, tick);
  }

  // ---- leaving by boat (NEKO.ask, 健二's question answered yes; depart(cat): his 乗れ and the ride, the cat aboard): a cat at 5 paws
  // following him — or on its way over to greet him (fix round 1: it was let be; the follower first) — or with motion reduced the island's
  // first at 5, is talked of first: adopted, into the boat; else sat on the quay, facing the boat. false: none, the ride is NEKO's ----
  function leave(yard, depart) {
    if (!K || !K.alive() || CRUISE.current()) return false;
    const by = [follower, greeter].map((r) => r && r.id).find((c) => c && paws(c) >= FULL);
    const id = K.still() ? K.ids().find((c) => paws(c) >= FULL) : by;
    if (!id) return false;
    leaving = true; K.drop('greet');
    if (greeter && greeter.id !== id) back();
    [follower, greeter].forEach((r) => { if (r && (r === follower || r.id === id)) K.sit(r.id); });   // (one on its way stopped: not come and following under the talk)
    NK.adoptTalk(yard, id, (adopted) => {
      [greeter, follower].forEach((r) => { if (r && r.id !== id) K.busy(r.id, false); });   // any other let be
      greeter = follower = null; K.busy(id, true);   // (with the boat now: nothing of its own till it goes — the next landing lets it be)
      if (adopted) K.aboard(id); else K.sit(id, side(K.where(id), [NEKO.BOAT.x, NEKO.BOAT.y]));
      depart(adopted ? id : undefined);
    });
    return true;
  }

  return { mount, wake, leave, halt,
    greeter: () => (greeter ? greeter.id : null), follower: () => (follower ? follower.id : null) };   // (tests: who greets, who follows)
})();
