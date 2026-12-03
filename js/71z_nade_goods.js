'use strict';
// ---------- 嚕貓's goods (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §4.3, §6.1, §10a) ----------
// The card's tray of the goods the hero has of ねこの会's (NK, js/71z_nk.js) — a slot a kept good and the treats with their count, between
// the stage and the foot (a phone held sideways: the middle of the right column), none without goods. NADE (js/71z_nade.js) opens it with
// a kit of its internals and hands it the stage's finger while a good is out. A slot tapped takes its good (lit), tapped again puts it back,
// another swaps; the treat greyed with 「あした」 once this cat has had its treat today (a tap on it takes nothing). The goods' plays, each
// cat answering by its 最愛 and dislike (NK.CATS; kit.played applies §4.3's mood and what that finds out):
// - the treat (oyatsu, in the hand: the finger is its own): the stick at the finger, its tip held still by the mouth (the face's box) —
//   くんくん, ペロペロ, about 3 s of licking, ペロリ: a treat used (NK.feed: its treat for today), a play; moved over 12 px mid-lick, きょとん,
//   and the lick waits till it is held still again (what it licked kept); みかん rolls belly-up after it (ゴロン);
// - the box (hako, set down: the stage's touches left to petting): beside the cat — it looks (じーっ), hops in (ぴょん: the box sliding over
//   under it, grown to its size there in 0.3 s) and sits in it
//   (すっぽり: a play), its head over the rim to be petted; ぎん looks away first (ツーン, its head turned from it) and gets in 2 s on;
//   あずき goes down out of sight and peeks (ひょこっ) every 1–2 s, a tap on its head as it peeks a play (once a peek); みかん is stuck
//   (ムギュッ) and climbs out, its dislike; tapped in the tray again, the box is taken away and the cat comes out;
// - the 座布団 (zabuton, set down): in front of the cat — it steps on, kneads (ふみふみ) and lies down asleep (すやすや: a play; a touch wakes
//   it as a sleeper and it stays on it; asleep there its mood does not fall, R15); だいきち, left untouched 10 s from lying down or from the
//   finger's last lift, purrs (the card's purr and ゴロゴロ: still10); こてつ kicks it away on its back (ケリケリ), its dislike;
// - the teaser (jarashi, in the hand: the finger is its own): its feathers by the finger, its eyes after them; wiggled in reach of its paws
//   (NADE_ART.reach, as a kitten's pounce at a finger) 1 s, it crouches (low, its rump up, its eyes wide), wiggles its rump (フリフリ) and
//   pounces (シュッ, its paws up); 0.4 s on it lands — the feathers pulled out of its reach meanwhile (or let go of), it misses (スカッ: a
//   play and 5 more) and is crouched again; else it catches them (パシッ, its paws on them) and nibbles them (カプカプ: a play), then up.
//   Each a pounce; こてつ flops after its fifth (こてん) and is up again 2 s on;
// - the brush (in the hand, the finger petting as ever: NADE): drawn at the finger; a stroke NADE counts on the back, the head or a cheek
//   (brushed) with the fur lifts tufts of its fur that float off (ふわふわ) — every fourth of the session a brushing (a play, a 毛玉: NK.fluff,
//   one a cat a day) —, one against the fur (on the back: up or in) a dislike stroke (NADE's huff), the count kept;
// - the bell ball (thrown: the stage's touches its throws): it waits at the stage's foot; let go of, the finger rolls it there along the
//   floor (コロコロ, its bell); the cat dashes at it, its paws up, and bats it on (チリン, the bell: a play) — ミケ again and again (its show,
//   one play a throw) — where it is left for the next throw; クロ picks it up (パクッ, the ball in its mouth) and brings it to the foot
//   (ポトッ: a fetch, a play).
// A good it dislikes (shun) answers the first touch or throw with the cat's own answer — だいきち's yawn (ふぁ〜) and ぎん's ツーン at the
// teaser, ミケ's swat (ペシッ) and あずき's bite (カプッ) at the brush, おもち startled (ビクッ, its fur puffed) by the ball, みかん stuck in
// the box, こてつ kicking the cushion off — −10, and goes back in the tray (none is lost: only a treat licked up is used), and so does the
// good out as the cat walks off — out of its box, off its cushion, up from its crouch first (leaving: none carried off). A sleeper is
// woken by the first use of a good. With motion reduced nothing hops, slides, rolls, wiggles or floats (CSS; the kicked cushion gone at
// once), the waits are kept (the 1 s, the 0.4 s) and every play counts. The session's counts (session(): the plays of each good, pounces,
// fetches, brushings, peeks, still10) make the fifth paw's needs (needs(): its 最愛 played, its condition met — NADE asks NK.earn with them).
// The screen review round 2 (2026-12-04): a good taken that wants a way of holding it has its tip in the card's top pill (TIPS) till it works
const NADE_GOODS = (() => {
  const TOMORROW = ['あした', '明天'], NS = 'http://www.w3.org/2000/svg';
  const f1 = (v) => (Math.round(v * 10) / 10).toString();
  let kit = null, tray = null, sess = null, hand = null, combed = 0;   // the card's kit, its tray, the session's counts, the good out (its slot lit) and its play's state, the session's brush strokes with the fur
  let taught = {}, tipped = null;   // the goods that have worked in this card (their tips not shown again in it); the good whose tip is up
  const fresh = () => ({ plays: {}, pounce: 0, fetch: 0, brushings: 0, peeks: 0, still10: false });
  const live = (h) => Boolean(kit) && hand === h && !kit.st().leaving;   // its play still going: the same good out, the cat not walking off
  const cat = () => NK.CATS[kit.id] || {};
  function play(g, how) { if (how === 'play') sess.plays[g] = (sess.plays[g] || 0) + 1; kit.played(g, how); }
  // a point on the face's box (fx, fy: a share of it across and down) — where a pop is for (its side of the head)
  const faceAt = (fx, fy) => { const [x0, y0, x1, y1] = kit.headBox(); return [x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy]; };
  const mouth = () => faceAt(0.5, 0.62);
  // a thing on the stage over the cat (the kit's layer): a good set down (NADE_ART.prop; placed by tf inside it: its own CSS moves it about
  // its foot), the stick in the hand
  function onStage(cls, svg, tf) { const g = document.createElementNS(NS, 'g'); g.setAttribute('class', cls); g.innerHTML = tf ? `<g transform="${tf}">${svg}</g>` : svg; kit.layer.appendChild(g); return g; }
  // the good in the hand drawn at the finger (at; none: off the stage) — the treat's stick, the brush (HELD: its class and drawing)
  function inHand(h, at) {
    if (!at) { if (h.drawn) h.drawn.remove(); h.drawn = null; return; }
    if (!h.drawn) h.drawn = onStage(...HELD[h.id]);
    h.drawn.setAttribute('transform', `translate(${f1(at[0])} ${f1(at[1])})`);
  }
  // the finger the good is in (e: its event — none, the window left: that finger let go of all the same)
  const mine = (h, e) => h.ptr != null && (!e || e.pointerId === h.ptr);
  // woken by a good, its own answer to come (not wake's chance of a yawn: だいきち's is its answer to the teaser)
  function rouse(at) { if (!kit.asleep()) return; kit.wake(at); kit.stop('yawn'); }
  // a moment of motion on the cat drawn (CSS: none with motion reduced), its class off again ms on — and all of the goods' off at once as a
  // good is put back (settle: none left on the cat to hold off the card's own later on — its walk-off, a roll, a hop; the review)
  const catEl = () => kit.stage.querySelector('.nade-cat'), MOMENTS = ['nade-hop', 'nade-furi', 'nade-leap', 'nade-biku', 'nade-dash', 'nade-home'];
  function moment(cls, ms) { const g = catEl(); if (!g) return; g.classList.remove(cls); void g.getBoundingClientRect(); g.classList.add(cls); kit.after(ms, () => g.classList.remove(cls), 'g-' + cls); }
  function settle() { const g = catEl(); if (g) g.classList.remove(...MOMENTS); MOMENTS.forEach((c) => kit.stop('g-' + c)); }

  // ======== the tray ========
  function open(k) {
    close(); kit = k; sess = fresh(); combed = 0; taught = {}; tipped = null;
    const have = NK.GOODS.filter((g) => NK.has(g.id)); if (!have.length) return null;
    tray = document.createElement('div'); tray.className = 'nade-tray'; tray.setAttribute('role', 'group'); tray.setAttribute('aria-label', '道具');
    tray.innerHTML = have.map((g) => `<button type="button" class="nade-slot" data-good="${g.id}" aria-pressed="false"></button>`).join('');
    tray.addEventListener('click', (e) => { const b = e.target.closest('.nade-slot'); if (b && kit === k) take(b.dataset.good); });
    mark(); return tray;
  }
  // each slot as it is: lit while its good is out; the treats' count; greyed with あした (明天 with 中文 on) once this cat has had its treat
  function mark() {
    if (!tray) return;
    tray.querySelectorAll('.nade-slot').forEach((b) => {
      const id = b.dataset.good, g = NK.GOODS.find((x) => x.id === id), on = Boolean(hand && hand.id === id), treat = id === 'oyatsu', done = treat && NK.fedToday(kit.id), n = treat ? NK.treats() : 0;
      b.setAttribute('aria-pressed', String(on)); b.classList.toggle('nade-on', on); b.classList.toggle('nade-done', done); b.disabled = done;
      b.setAttribute('aria-label', `${g.zh}${treat ? ` ×${n}` : ''}${done ? `（${TOMORROW[1]}）` : ''}`);
      b.innerHTML = NK.pic(id) + (treat ? `<b class="nade-n">${n}</b>` : '') + (done ? `<span class="nade-tmr"><b lang="ja">${TOMORROW[0]}</b><small lang="zh-Hant">${TOMORROW[1]}</small></span>` : '');
    });
  }
  // a slot tapped: what is out put back; its good taken unless it was the one out
  function take(id) {
    if (!kit || !tray || kit.st().leaving) return;
    const b = tray.querySelector(`.nade-slot[data-good="${id}"]`); if (!b || b.disabled) return;
    const was = hand && hand.id; put();
    if (was === id) return;
    hand = { id }; mark(); if (TIPS[id] && !taught[id]) { tipped = id; kit.tip(TIPS[id]); }
    const p = PLAYS[id]; if (p && p.take) p.take(hand);
  }
  // the good out put back in the tray: its play over (the box taken away, the cushion, the stick), the cat's moments with it settled, its tip off
  function put() { const h = hand; if (!h) return; hand = null; untip(); const p = PLAYS[h.id]; if (p && p.put) p.put(h); settle(); mark(); }
  // the tips (Chinese, as the card's own 「摸摸看」): how to use a good a first-time player would not guess, up (kit.tip: NADE's pill) from
  // its taking till it first works in this card (worked: the treat's sniff — or its lick —, the teaser's crouch, a brush stroke with the fur,
  // a throw, or the cat's dislike answer to it); taken again in this card, none (nothing kept: the next card teaches again); put back or
  // another taken, off. The box and the cushion play by themselves: none
  const TIPS = { oyatsu: '按住，拿到牠嘴邊不要動', jarashi: '在牠面前晃一晃', brush: '順著毛，從頭往後梳', ball: '點一下地上，把球滾過去' };
  const untip = () => { if (tipped) { tipped = null; kit.tip(null); } };
  function worked(id) { taught[id] = true; if (tipped === id) untip(); }

  // ======== the treat: in the hand ========
  const TIP = [-9, -35];   // the stick's tip from the finger (stage units): up by it, toward the mouth
  const STICK = '<g transform="rotate(-14)"><rect x="-7.5" y="-26" width="15" height="62" rx="5" fill="#f0a040" stroke="#b86e1c" stroke-width="2.2"/><rect x="-5" y="-2" width="10" height="22" rx="2.4" fill="#fffaf0"/><circle cx="0" cy="9" r="3" fill="#e88aa0"/>'
    + '<path d="M-7.5 -18 h15" stroke="#b86e1c" stroke-width="1.6" stroke-dasharray="2.2 1.8"/><path d="M-6.4 -26 Q0 -42 6.4 -26 Z" fill="#f2c98a" stroke="#c8904a" stroke-width="1.6" stroke-linejoin="round"/></g>';
  const tipOf = (at) => [at[0] + TIP[0], at[1] + TIP[1]];
  const byMouth = (at) => { const [x, y] = tipOf(at), b = kit.headBox(); return x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3]; };
  const OYATSU = {
    down(h, at, e) {   // (a finger's down: NADE's one primary pointer — a last one whose lift was lost given up)
      stopLick(h); h.ptr = e.pointerId; h.px = [e.clientX, e.clientY]; h.at = at; h.near = byMouth(at); h.licked = h.licked || 0;
      if (kit.asleep()) kit.wake(tipOf(at));
      inHand(h, at); kit.follow(tipOf(at)); still(h); return true;
    },
    move(h, at, e) {
      if (!mine(h, e)) return false;
      if (e.pointerType === 'mouse' && !(e.buttons & 1)) return OYATSU.up(h, at, e);   // its button let go outside the window
      h.at = at; inHand(h, at); kit.follow(tipOf(at));
      const near = byMouth(at), was = h.near; h.near = near;
      if (Math.hypot(e.clientX - h.px[0], e.clientY - h.px[1]) > 12) {   // moved: a new place to be held still at; mid-lick, きょとん
        h.px = [e.clientX, e.clientY];
        if (h.lick) { stopLick(h); kit.hold('eyes', 'wide', 900); kit.pop('kyoton', mouth()); }
        still(h);
      } else if (near && !was && !h.lick) { h.px = [e.clientX, e.clientY]; still(h); }   // nudged into the mouth's reach: held still there from now
      return true;
    },
    up(h, at, e) {
      if (!mine(h, e)) return false;
      h.ptr = null; stopLick(h); kit.stop('g-still'); inHand(h, null); kit.follow(null); return true;
    },
    put(h) { stopLick(h); kit.stop('g-still'); inHand(h, null); kit.follow(null); }
  };
  // held still by the mouth half a second: a sniff the first time (くんくん) and its tongue out (ペロペロ) a moment on — the rest of 3 s
  function still(h) {
    kit.after(500, () => {
      if (!live(h) || h.ptr == null || !byMouth(h.at)) return;
      if (h.sniffed) { lick(h); return; }
      h.sniffed = true; worked('oyatsu'); kit.hold('eyes', 'wide', 600); kit.pop('kunkun', mouth());
      kit.after(600, () => { if (live(h) && h.ptr != null && byMouth(h.at)) lick(h); }, 'g-still');
    }, 'g-still');
  }
  function lick(h) {
    const left = 3000 - h.licked; h.lick = performance.now(); worked('oyatsu');
    kit.hold('mouth', 'lick', left + 300); kit.hold('eyes', 'squint', left + 300); kit.pop('perope', mouth());
    kit.after(left, () => { if (live(h)) licked(h); }, 'g-lick');
  }
  function stopLick(h) {   // what it licked kept (unpaced ms), its tongue in
    if (!h.lick) return;
    h.licked += (performance.now() - h.lick) / kit.T(1); h.lick = 0; kit.stop('g-lick');
    kit.hold('mouth', 'rest', 1); kit.hold('eyes', 'rest', 1);
  }
  // licked up (ペロリ): a treat used, its treat today given, the stick gone, a play; みかん's own answer to it, belly-up (ゴロン)
  function licked(h) {
    h.lick = 0; kit.hold('mouth', 'lick', 700); kit.pop('perori', mouth());
    const fed = NK.feed(kit.id); put(); if (!fed) return;
    play('oyatsu', 'play');
    if (kit.id === 'chatora') kit.after(500, () => kit.roll(true), 'g-roll');
  }

  // ======== the box: set down ========
  // its place beside the cat (on our left) — [x, y, sx, sy] of the box drawn by itself about its foot (NADE_ART.boxAt's), as an svg
  // transform and as a css one — and its middle
  const BESIDE = [64, 437, 0.38, 0.38], BOX_AT = [64, 404];
  const svgAt = ([x, y, sx, sy]) => `translate(${x} ${y}) scale(${sx} ${sy}) translate(-180 -437)`, cssAt = ([x, y, sx, sy]) => `translate(${x}px, ${y}px) scale(${sx}, ${sy}) translate(-180px, -437px)`;
  const HAKO = {
    take(h) {
      if (kit.asleep()) kit.wake(faceAt(0.85, 0));
      h.box = onStage('nade-prop', NADE_ART.prop('hako'), svgAt(BESIDE));
      if (kit.id === 'hai') {   // ぎん: ツーン, its head turned from the box (on our left), and in all the same
        kit.turn(8, 2000); kit.hold('eyes', 'shut', 2000); kit.hold('mouth', 'pout', 2000); kit.pop('tsun', faceAt(0.9, 0)); kit.after(2000, () => hop(h), 'g-box'); return;
      }
      kit.hold('eyes', 'wide', 1000); kit.follow(BOX_AT); kit.pop('jiito', BOX_AT); kit.after(1000, () => hop(h), 'g-box');
    },
    // あずき peeking: a tap on its head a play and a peek (once a peek); the touch petting as well
    down(h, at) { if (h.peek && !h.tapped && kit.headParts.includes(kit.zoneAt(at))) { h.tapped = true; sess.peeks++; kit.hold('eyes', 'squint', 600); play('hako', 'play'); } return false; },
    put(h) { if (h.box) h.box.remove(); kit.follow(null); if (['box', 'boxhide', 'stuck'].includes(kit.st().pose)) { kit.set('peek', false); kit.set('pose', 'loaf'); } }
  };
  // its hop (ぴょん): the box set down slides over to the cat's place and grows to its size under the cat in it (0.3 s: NADE_ART.boxAt), the
  // cat lifted off the ground and down again meanwhile (the box scales, the cat is never stretched) — then the cat is in it, the box set down
  // gone (the screen review, 2026-12-04: the small box beside it was at once a much bigger one under it). With motion reduced, in at once
  function hop(h) {
    if (!live(h)) return;
    const pose = cat().hate === 'hako' ? 'stuck' : kit.id === 'ko2' ? 'boxhide' : 'box', g = !kit.still && h.box && h.box.firstElementChild;
    kit.follow(null); kit.pop('pyon', faceAt(0.1, 0)); moment('nade-hop', 300);   // (its lift: still with motion reduced, nade-still)
    if (!g || !g.animate) { into(h, pose); return; }
    g.animate([{ transform: cssAt(BESIDE) }, { transform: cssAt(NADE_ART.boxAt(kit.id, pose)) }], { duration: kit.T(300), easing: 'ease-out', fill: 'forwards' });
    kit.after(300, () => into(h, pose), 'g-box');
  }
  // in: すっぽり (a play); あずき down out of sight, to peek; a cat it is too small for stuck in it — ムギュッ, its dislike — and out again
  function into(h, pose) {
    if (!live(h)) return;
    if (h.box) h.box.remove(); h.box = null;
    kit.set('peek', false); kit.set('pose', pose);
    if (pose === 'boxhide') { kit.after(1000 + Math.random() * 1000, () => peek(h), 'g-peek'); return; }
    kit.after(pose === 'stuck' ? 400 : 500, () => {
      if (!live(h)) return;
      if (pose === 'box') { kit.pop('suppori', faceAt(0.9, 0.3)); play('hako', 'play'); return; }
      kit.hold('eyes', 'wide', 1500); kit.pop('mugyu', faceAt(0.9, 0.3)); play('hako', 'hate'); kit.after(1500, () => { if (live(h)) put(); }, 'g-box');
    }, 'g-box');
  }
  // あずき's ears and eyes up over the rim (ひょこっ) 0.8 s, then down; again 1–2 s from the last
  function peek(h) {
    if (!live(h)) return;
    h.peek = true; h.tapped = false; kit.set('peek', true); kit.pop('hyokko', faceAt(0.9, 0), { ms: 800 });
    kit.after(800, () => { if (!live(h)) return; h.peek = false; kit.set('peek', false); }, 'g-duck');
    kit.after(1000 + Math.random() * 1000, () => peek(h), 'g-peek');
  }

  // ======== the 座布団: set down ========
  const PAWS_AT = [120, 392];   // by its front paws (a pop's side)
  const ZABUTON = {
    take(h) {
      if (kit.asleep()) kit.wake(faceAt(0.85, 0));
      h.cush = onStage('nade-prop', NADE_ART.prop('zabuton', kit.id));
      const hates = cat().hate === 'zabuton'; kit.after(hates ? 600 : 500, () => (hates ? kick(h) : step(h)), 'g-zabu');
    },
    // a finger on the stage: the 10 s untouched begin again as it lifts (the touch petting as well; one asleep woken by it)
    down(h, at, e) { h.touch = e.pointerId; kit.stop('g-still10'); return false; },
    up(h, at, e) { if (h.touch != null && (!e || e.pointerId === h.touch)) { h.touch = null; if (h.lying) still10(h); } return false; },
    put(h) { if (h.cush) h.cush.remove(); kit.stop('g-still10'); if (kit.st().pose === 'zabuton') { kit.set('pose', 'loaf'); if (kit.asleep()) kit.wake(faceAt(0.85, 0)); } }
  };
  // on it, kneading (ふみふみ), then lying down asleep (すやすや): a play
  function step(h) {
    if (!live(h)) return;
    if (h.cush) h.cush.remove(); h.cush = null;
    kit.set('pose', 'zabuton'); kit.hold('paws', 'knead', 1400); kit.pop('fumi', PAWS_AT);
    kit.after(1400, () => { if (!live(h)) return; h.lying = true; kit.sleep(); play('zabuton', 'play'); if (h.touch == null) still10(h); }, 'g-zabu');
  }
  // だいきち's condition (still10): left untouched 10 s on it, it purrs — the card's purr, all of it (R15), ゴロゴロ — and, met with no play, a
  // paw asked for (kit.earn)
  function still10(h) {
    if (sess.still10 || cat().cond !== 'still10') return;
    kit.after(10000, () => { if (!live(h)) return; sess.still10 = true; kit.purr(); kit.pop('goro', faceAt(0.9, 0.3)); kit.earn(); }, 'g-still10');
  }
  // こてつ: on its back, its hind legs at it (ケリケリ) — its dislike — the cushion off the stage, back in the tray; in its loaf again
  function kick(h) {
    if (!live(h)) return;
    const was = kit.st().pose, c = h.cush; h.cush = null;
    if (was !== 'belly') kit.set('pose', 'belly');
    kit.kick(); kit.hold('ears', 'flat', 1500); play('zabuton', 'hate');
    if (c) { if (kit.still) c.remove(); else { c.classList.add('nade-kicked'); kit.after(600, () => c.remove(), 'g-kicked'); } }
    put();
    if (was !== 'belly') kit.after(900, () => { if (kit && !kit.st().leaving && kit.st().pose === 'belly') kit.set('pose', was); }, 'g-kick');
  }

  // ======== the teaser: in the hand ========
  // its feathers up from the finger toward the cat (stage units), its wand on down through the finger; in reach of its paws (as a kitten's
  // pounce at a finger: NADE_ART.reach, as it is drawn now); wiggled: more than WIGGLE units in all in the second
  const LURE = [-16, -40], WIGGLE = 6, lureOf = (at) => [at[0] + LURE[0], at[1] + LURE[1]], inReach = (pt) => Boolean(pt) && NADE_ART.reach(kit.id, kit.st(), pt);
  const FEATHERS = [['#f08ab0', -40], ['#f6d04a', -14], ['#5ab0a8', 12], ['#f08ab0', 38]];   // as ねこの会's picture: four, fanned, a bell at the tip
  // the teaser about the finger: its feathers at [tx, ty] from it (LURE, or in the cat's paws), its wand bowed a little from its grip
  function wandArt([tx, ty]) {
    const hx = -LURE[0] * 0.9, hy = -LURE[1] * 0.9, n = Math.hypot(tx - hx, ty - hy) || 1, a = Math.atan2(ty - hy, tx - hx) * 180 / Math.PI;
    const d = `M${f1(hx)} ${f1(hy)} Q${f1((hx + tx) / 2 - (ty - hy) / n * 8)} ${f1((hy + ty) / 2 + (tx - hx) / n * 8)} ${f1(tx)} ${f1(ty)}`;
    return `<path d="${d}" fill="none" stroke="#8a6a4a" stroke-width="5" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#e0c08e" stroke-width="2.6" stroke-linecap="round"/>`
      + `<path d="M${f1(hx)} ${f1(hy)} L${f1(hx + (tx - hx) * 0.48)} ${f1(hy + (ty - hy) * 0.48)}" stroke="#8a5e3a" stroke-width="8" stroke-linecap="round"/>`
      + FEATHERS.map(([c, da]) => `<ellipse cx="${f1(tx)}" cy="${f1(ty - 12)}" rx="3.6" ry="12" transform="rotate(${f1(a + 90 + da)} ${f1(tx)} ${f1(ty)})" fill="${c}" stroke="#fff" stroke-width=".9"/>`).join('')
      + `<circle cx="${f1(tx)}" cy="${f1(ty)}" r="4.6" fill="#e6c23a" stroke="#9a7a1a" stroke-width="1"/>`;
  }
  // the teaser at the finger (at; none: off the stage) — its feathers' place kept on it (data-x, data-y), in the cat's paws while it holds them
  function wand(h, at) {
    if (!at) { if (h.wand) h.wand.remove(); h.wand = null; return; }
    if (!h.wand) h.wand = onStage('nade-wand', '');
    const t = h.caught ? NADE_ART.grab(kit.id, kit.st()) : lureOf(at), d = [t[0] - at[0], t[1] - at[1]], k = `${f1(d[0])} ${f1(d[1])}`;
    if (h.wand.dataset.d !== k) { h.wand.dataset.d = k; h.wand.innerHTML = wandArt(d); }
    h.wand.setAttribute('transform', `translate(${f1(at[0])} ${f1(at[1])})`); h.wand.dataset.x = f1(t[0]); h.wand.dataset.y = f1(t[1]);
  }
  const JARASHI = {
    take(h) { h.since = 0; h.moved = 0; },
    down(h, at, e) {   // (NADE's one primary pointer: a last one whose lift was lost given up)
      h.ptr = e.pointerId; h.at = at; h.lure = lureOf(at);
      rouse(h.lure); wand(h, at);
      if (cat().hate === 'jarashi') { if (!h.hated) shun(h, 'jarashi', h.lure); return true; }
      kit.stop('g-stand'); if (!h.caught) kit.follow(h.lure); tease(h); return true;
    },
    move(h, at, e) {
      if (!mine(h, e)) return false;
      if (e.pointerType === 'mouse' && !(e.buttons & 1)) return JARASHI.up(h, at, e);   // its button let go outside the window
      const was = h.lure; h.at = at; h.lure = lureOf(at); wand(h, at);
      if (h.hated) return true;
      if (!h.caught) kit.follow(h.lure);
      if (h.jump && !inReach(h.lure)) h.away = true;   // pulled out of its reach as it springs
      h.moved += Math.hypot(h.lure[0] - was[0], h.lure[1] - was[1]); tease(h); return true;
    },
    up(h, at, e) {
      if (!mine(h, e)) return false;
      h.ptr = null; h.lure = null; wand(h, null); if (h.jump) h.away = true;
      if (!h.hated) { kit.follow(null); if (!h.busy) rest(h); }
      return true;
    },
    // put back: nothing of its play left — up from its crouch or its flop, its paws down and its mouth shut at once (the review: not its
    // pounce's, its grab's or its nibble's still held)
    put(h) {
      wand(h, null); ['g-lure', 'g-pounce', 'g-nibble', 'g-stand'].forEach((k) => kit.stop(k)); kit.follow(null);
      kit.hold('paws', 'rest', 1); kit.hold('mouth', 'rest', 1); if (h.flop) kit.hold('eyes', 'rest', 1);
      if (kit.st().pose === 'crouch' || h.flop) kit.set('pose', 'loaf');
    }
  };
  // the feathers in its reach and wiggled: 1 s of it and it springs; out of its reach the second begins again as they come back; held still
  // through it, again
  function tease(h) {
    if (h.busy || h.ptr == null || h.hated) return;
    if (!inReach(h.lure)) { h.since = 0; kit.stop('g-lure'); return; }
    if (h.since) return;
    h.since = performance.now(); h.moved = 0;
    kit.after(1000, () => { h.since = 0; if (!live(h) || h.busy || h.ptr == null || !inReach(h.lure)) return; if (h.moved < WIGGLE) tease(h); else spring(h); }, 'g-lure');
  }
  // it springs: crouched (low, its rump up, its eyes wide) unless it is already, its rump wiggled (フリフリ), then シュッ
  function spring(h) {
    h.busy = true; kit.stop('g-stand'); worked('jarashi');
    if (kit.st().pose === 'crouch') { furi(h); return; }
    kit.set('pose', 'crouch'); kit.after(300, () => furi(h), 'g-pounce');
  }
  function furi(h) {
    if (!live(h)) return;
    moment('nade-furi', 600); kit.pop('furi', faceAt(0.92, 0));
    kit.after(600, () => leap(h), 'g-pounce');
  }
  // シュッ: its paws up at the feathers — unless they are out of its reach by now (crouched, it waits on) —, landing 0.4 s on
  function leap(h) {
    if (!live(h)) return;
    if (h.ptr == null || !inReach(h.lure)) { idle(h); return; }
    h.jump = true; h.away = false; kit.hold('paws', 'pounce', 700); moment('nade-leap', 400); kit.pop('shu', h.lure);
    kit.after(400, () => land(h), 'g-pounce');
  }
  // landed: a pounce, and a play — missed (スカッ: the feathers pulled out of its reach as it sprang, or let go of), crouched again and 5
  // more; or caught (パシッ: its paws on them, the feathers in them) and nibbled (カプカプ) a second, then up. こてつ flops after its fifth
  function land(h) {
    if (!live(h)) return;
    h.jump = false; sess.pounce++;
    const five = cat().cond === 'pounce5' && sess.pounce === 5;
    if (h.away || h.ptr == null || !inReach(h.lure)) {
      kit.hold('paws', 'rest', 300); play('jarashi', 'play'); kit.mood(5); kit.pop('suka', h.lure || faceAt(0.5, 1));
      if (five) kit.after(400, () => flop(h), 'g-pounce'); else idle(h);
      return;
    }
    h.caught = true; kit.hold('paws', 'grab', 1300); wand(h, h.at); play('jarashi', 'play'); kit.pop('pashi', NADE_ART.grab(kit.id, kit.st()));
    kit.after(300, () => { if (!live(h)) return; kit.hold('mouth', 'bite', 1000); kit.pop('kapukapu', mouth()); }, 'g-nibble');
    kit.after(1300, () => { if (!live(h)) return; h.caught = false; if (h.ptr != null) wand(h, h.at); if (five) { flop(h); return; } stand(); idle(h); }, 'g-pounce');
  }
  // こてつ's fifth: flopped onto its back, played out — こてん (its own pop, Ruling R16; みお's 「こてんって ねちゃう」), its eyes shut and its paws
  // still (no kneading, no ふみふみ), not asleep (no すやすや, nothing to wake it) — up again 2 s on, its eyes open as it gets up, teased on
  function flop(h) {
    if (!live(h)) return;
    h.flop = true; kit.hold('eyes', 'shut', 2400); kit.hold('paws', 'rest', 2400); kit.set('pose', 'belly'); kit.pop('flop', faceAt(0.1, 0));
    kit.after(2000, () => { if (!live(h)) return; h.flop = false; kit.set('pose', 'loaf'); kit.hold('eyes', 'rest', 1); kit.hold('paws', 'rest', 1); idle(h); }, 'g-pounce');
  }
  const stand = () => { if (kit.st().pose === 'crouch') kit.set('pose', 'loaf'); };
  // done springing: teased on if the finger is still there, else up again in a while
  function idle(h) { h.busy = false; if (h.ptr == null) rest(h); else tease(h); }
  // let be: crouched, it gets up 1.2 s on (unless the teaser is back meanwhile)
  function rest(h) { h.since = 0; kit.stop('g-lure'); if (kit.st().pose === 'crouch') kit.after(1200, () => { if (live(h) && h.ptr == null && !h.busy) stand(); }, 'g-stand'); }

  // ======== the brush: in the hand ========
  // as ねこの会's picture: a pink head, a cream pad of grey bristles, a wooden handle — its head at the finger, its handle up and out
  const BRUSH_ART = '<g transform="rotate(-38)"><path d="M16 0 H52" stroke="#8a5e36" stroke-width="10" stroke-linecap="round"/><path d="M18 0 H50" stroke="#c8905a" stroke-width="5.4" stroke-linecap="round"/>'
    + '<ellipse rx="22" ry="17" fill="#e88aa0" stroke="#b8607a" stroke-width="2.2"/><ellipse rx="16.6" ry="12" fill="#f8f2e6"/>'
    + [[-9, -6], [0, -7], [9, -6], [-12, 0], [-4, 0], [4, 0], [12, 0], [-9, 6], [0, 7], [9, 6]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.7" fill="#a8a29a"/>`).join('') + '</g>';
  const HELD = { oyatsu: ['nade-stick', STICK], brush: ['nade-brush', BRUSH_ART] };   // the goods drawn in the hand at the finger (inHand): their class, their drawing
  const BRUSHED = ['back', 'head', 'cheek'];   // the parts it brushes (the rest petted as ever)
  // the finger petting as ever (NADE: a sleeper woken by it) — but on a cat that dislikes the brush, the brush's first touch on it (pressed
  // there or slid onto it) is its answer (shun), and that finger pets nothing more till it lifts (the review): pressed on the cat, NADE never
  // had it (true); slid on from the backdrop, NADE lets go of it (kit.drop); the brush drawn at it till it goes back in the tray
  const BRUSH = {
    down(h, at, e) { h.ptr = e.pointerId; inHand(h, at); return shunned(h, at, false); },
    move(h, at, e) { if (!mine(h, e)) return false; inHand(h, at); return shunned(h, at, true); },
    up(h, at, e) { if (mine(h, e)) { h.ptr = null; inHand(h, null); } return false; },
    put(h) { inHand(h, null); }
  };
  function shunned(h, at, slid) {
    if (cat().hate !== 'brush' || h.hated || !kit.zoneAt(at)) return false;
    rouse(at); if (slid) kit.drop();
    shun(h, 'brush', at); return true;
  }
  // a stroke NADE counts (its part; k, its way along it — on the back with the fur 1.5, against it a half; at: the finger): with the brush
  // out, on the back, the head or a cheek — against the fur (k under 1) 'against' (NADE's dislike stroke), else tufts of its fur float off
  // (ふわふわ), and every fourth of the session a brushing: a play, a 毛玉 (NK.fluff: one a cat a day) — 'with'; '' for any other
  function brushed(zone, k, at) {
    const h = hand; if (!kit || !h || h.id !== 'brush' || h.hated || !BRUSHED.includes(zone)) return '';
    if (k < 1) return 'against';
    worked('brush'); tufts(at); kit.pop('fuwa', at);
    if (++combed % 4 === 0) { sess.brushings++; NK.fluff(kit.id); play('brush', 'play'); }
    return 'with';
  }
  // three tufts of its fur off the stroke (its coat's colours), 1.2 s — floated up and off (CSS: kept where they are with motion reduced)
  function tufts(at) {
    if (!at) return;
    for (let i = 0; i < 3; i++) {
      const g = onStage('nade-tuft', NADE_ART.tuft(kit.id, i), `translate(${f1(at[0] + (i - 1) * 18)} ${f1(at[1] - 22 - (i % 2) * 12)}) rotate(${(i - 1) * 28})`);
      g.style.setProperty('--nade-tx', `${(i - 1) * 16}px`); kit.after(1200, () => g.remove());
    }
  }

  // ======== the bell ball: thrown ========
  const FOOT = [180, 425], FLOOR = [18, 392, 342, 426], ROLL = 600;   // where it waits (the stage's foot, in front of the cat); where it rolls ([x0, y0, x1, y1])
  const onFloor = ([x, y]) => [Math.max(FLOOR[0], Math.min(FLOOR[2], x)), Math.max(FLOOR[1], Math.min(FLOOR[3], y))];
  const bell = () => SND.play('suzu', { vol: 0.5, rate: 4 / 3 });   // its bell: ちゃちゃ's (the small bell at its own pitch)
  // the ball to a point (stage units; null: off the floor): there at once (data-x, data-y), rolled there from where it was over ms (CSS, at
  // the card's pace, spinning its way: none with motion reduced)
  function ballTo(h, to, ms) {
    const from = h.spot; h.spot = to;
    if (!to) { if (h.ball) h.ball.remove(); h.ball = null; return; }
    if (!h.ball) h.ball = onStage('nade-ball', `<g class="nade-ball-in"><circle r="22" fill="none"/>${NADE_ART.prop('ball')}</g>`);   // (its box even about its middle: it spins about it)
    const b = h.ball; b.setAttribute('transform', `translate(${f1(to[0])} ${f1(to[1])})`); b.dataset.x = f1(to[0]); b.dataset.y = f1(to[1]);
    if (!from || !ms) return;
    [['dx', `${f1(from[0] - to[0])}px`], ['dy', `${f1(from[1] - to[1])}px`], ['spin', `${f1((from[0] - to[0]) / 13 * 57.3)}deg`], ['roll', `${Math.round(kit.T(ms))}ms`]].forEach(([k, v]) => b.style.setProperty('--nade-' + k, v));
    b.classList.remove('nade-rolls'); void b.getBoundingClientRect(); b.classList.add('nade-rolls');
  }
  const BALL = {
    take(h) { ballTo(h, FOOT); },
    down(h, at, e) { h.ptr = e.pointerId; return true; },   // the stage's touches are its throws
    move(h, at, e) { return mine(h, e); },
    up(h, at, e) { if (!mine(h, e)) return false; h.ptr = null; if (at && !h.busy) toss(h, at); return true; },
    // put back: off the floor, and nothing of its chase left on the cat — its paws down, no ball in its mouth (the review), its fur flat (its
    // dash and home: settled with the rest, put)
    put(h) { ballTo(h, null); kit.stop('g-ball'); kit.hold('paws', 'rest', 1); kit.hold('mouth', 'rest', 1); if (kit.st().fur === 'puff') kit.set('fur', 'flat'); kit.follow(null); }
  };
  // thrown (the finger let go: where, on the floor): rolled there (コロコロ, its bell) — a sleeper woken by it —, then after it; おもち
  // startled a moment on (its dislike)
  function toss(h, at) {
    const to = onFloor(at); h.busy = true; worked('ball');
    rouse(to);
    ballTo(h, to, ROLL); kit.pop('korokoro', to); bell(); kit.follow(to);
    if (cat().hate === 'ball') { kit.after(250, () => { if (live(h)) shun(h, 'ball', to); }, 'g-ball'); return; }
    kit.after(ROLL, () => chase(h), 'g-ball');
  }
  // after it: a dash its way (CSS: the cat drawn up to 60 units toward it and back; none with motion reduced), its paws up; then クロ brings it
  // back, any other bats it on
  function chase(h) {
    if (!live(h)) return;
    if (kit.st().pose === 'belly') kit.set('pose', 'loaf');   // off its back for it
    dash(h.spot); kit.hold('paws', 'pounce', 350); kit.hold('eyes', 'wide', 700);
    kit.after(350, () => (cat().cond === 'fetch3' ? bring(h) : bat(h)), 'g-ball');
  }
  // batted on (チリン, its bell) 56 units further from the cat (back toward it at the floor's end), the cat home again — a throw's first bat
  // its play; ミケ at it again and again (its show: three bats a throw)
  function bat(h) {
    if (!live(h)) return;
    const [x, y] = h.spot, s = x >= 180 ? 1 : -1, on = x + s * 56 >= FLOOR[0] && x + s * 56 <= FLOOR[2];
    ballTo(h, [on ? x + s * 56 : x - s * 56, y], 400); bell(); home(); kit.follow(h.spot);
    if (!h.bats) play('ball', 'play');
    kit.pop('chirin', h.spot, { ms: 700 }); h.bats = (h.bats || 0) + 1;
    if (kit.id === 'mike' && h.bats < 3) { kit.after(800, () => chase(h), 'g-ball'); return; }
    h.bats = 0; h.busy = false;
  }
  // クロ: picked up (パクッ: off the floor, in its mouth), brought back and dropped at the foot (ポトッ) — a fetch, a play
  function bring(h) {
    if (!live(h)) return;
    ballTo(h, null); kit.hold('mouth', 'ball', 900); kit.pop('paku', mouth()); home();
    kit.after(900, () => { if (!live(h)) return; kit.hold('mouth', 'rest', 1); ballTo(h, FOOT); kit.follow(FOOT); sess.fetch++; play('ball', 'play'); kit.pop('poto', FOOT); h.busy = false; }, 'g-ball');
  }
  function dash(at) { const g = catEl(); if (!g || !at) return; g.style.setProperty('--nade-cx', `${f1(Math.max(-60, Math.min(60, (at[0] - 180) * 0.45)))}px`); g.classList.remove('nade-home'); g.classList.add('nade-dash'); }
  function home() { const g = catEl(); if (!g || !g.classList.contains('nade-dash')) return; g.classList.remove('nade-dash'); g.classList.add('nade-home'); kit.after(400, () => g.classList.remove('nade-home'), 'g-nade-home'); }

  // ======== a good it dislikes (§4.3), at the first touch or throw: its own answer, −10, the good back in the tray a moment on ========
  // だいきち yawns at the teaser (ふぁ〜) and ぎん turns its head from it (ツーン); ミケ swats the brush (ペシッ) and あずき bites it (カプッ);
  // おもち startles at the ball (ビクッ: its fur puffed, flat again as the ball goes). (みかん's box and こてつ's cushion: their plays above)
  const SHUN = {
    tora: () => { kit.hold('mouth', 'yawn', 1200); kit.hold('eyes', 'shut', 1200); kit.pop('fuwaa', faceAt(0.1, 0)); },
    hai: (at) => { const r = at[0] > faceAt(0.5, 0)[0]; kit.turn(r ? -8 : 8, 1400); kit.hold('eyes', 'shut', 1400); kit.hold('mouth', 'pout', 1400); kit.pop('tsun', faceAt(r ? 0.1 : 0.9, 0)); },
    mike: (at) => { kit.hold('paws', 'swat', 700); kit.hold('mouth', 'meow', 700); kit.hold('ears', 'flat', 1500); kit.pop('peshi', at); SND.play('pon'); },
    ko2: (at) => { kit.hold('paws', 'grab', 700); kit.hold('mouth', 'bite', 700); kit.pop('kapu', at); SND.play('pon'); },
    shiro: () => { kit.set('fur', 'puff'); kit.hold('eyes', 'wide', 1500); kit.hold('ears', 'flat', 1500); moment('nade-biku', 400); kit.pop('biku', faceAt(0.1, 0)); }
  };
  function shun(h, g, at) {
    h.hated = true; worked(g); (SHUN[kit.id] || (() => {}))(at); play(g, 'hate');
    kit.after(g === 'ball' ? 1500 : 1000, () => { if (live(h)) put(); }, 'g-shun');
  }

  // ======== the fifth paw's needs this card (spec §4.2, §4.3; NADE asks NK.earn with them) — a read, nothing found out by it: fav — its 最愛
  // played (ぶち, none of its own: its condition); cond — its condition met (none: met): 10 s untouched on the zabuton, three fetches, two
  // brushings, five pounces, three peeks, every good tried on it (ぶち: over any days); met — a condition of its own met (NADE has it found
  // out: NK.found, the notebook's ✓) ========
  const MET = { still10: (s) => s.still10, fetch3: (s) => s.fetch >= 3, brush2: (s) => s.brushings >= 2, pounce5: (s) => s.pounce >= 5, peek3: (s) => s.peeks >= 3, all6: () => NK.triedAll(kit.id) };
  function needs() {
    if (!kit) return { fav: false, cond: false, met: false };
    const c = cat(), met = Boolean(c.cond && MET[c.cond] && MET[c.cond](sess)), cond = c.cond ? met : true;
    return { fav: c.fav ? (sess.plays[c.fav] || 0) >= 1 : cond, cond, met };
  }

  // the goods with their plays
  const PLAYS = { oyatsu: OYATSU, jarashi: JARASHI, brush: BRUSH, hako: HAKO, zabuton: ZABUTON, ball: BALL };
  // the stage's finger, handed over while a good is out: true when its play used it (NADE pets with it otherwise)
  const hands = (k) => (at, e) => { const h = hand, p = h && PLAYS[h.id]; return Boolean(kit && p && p[k] && p[k](h, at, e)); };
  const held = () => (hand ? hand.id : null);
  // the cat walks off (NADE's leave, as it starts): the good out back in the tray — out of its box, off its cushion, up from its crouch, its
  // fur flat first (the review: never carried off in it)
  const leaving = () => put();
  // the card shut: nothing out, nothing kept but the session's counts (read till the next card opens)
  function close() { hand = null; kit = null; tray = null; tipped = null; }
  function session() { const s = sess || fresh(); return Object.assign({}, s, { plays: Object.assign({}, s.plays) }); }
  return { open, take, held, down: hands('down'), move: hands('move'), up: hands('up'), brushed, leaving, close, session, needs };
})();
