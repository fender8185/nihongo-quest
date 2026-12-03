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
// - the box (hako, set down: the stage's touches left to petting): beside the cat — it looks (じーっ), hops in (ぴょん) and sits in it
//   (すっぽり: a play), its head over the rim to be petted; ぎん looks away first (ツーン, its head turned from it) and gets in 2 s on;
//   あずき goes down out of sight and peeks (ひょこっ) every 1–2 s, a tap on its head as it peeks a play (once a peek); みかん is stuck
//   (ムギュッ) and climbs out, its dislike; tapped in the tray again, the box is taken away and the cat comes out;
// - the 座布団 (zabuton, set down): in front of the cat — it steps on, kneads (ふみふみ) and lies down asleep (すやすや: a play; a touch wakes
//   it as a sleeper and it stays on it; asleep there its mood does not fall, R15); だいきち, left untouched 10 s from lying down or from the
//   finger's last lift, purrs (the card's purr and ゴロゴロ: still10); こてつ kicks it away on its back (ケリケリ), its dislike.
// A good it dislikes goes back in the tray (none is lost: only a treat licked up is used), and so does the good out as the cat walks off —
// out of its box, off its cushion first (leaving: none carried off). A sleeper is woken by the first use of a good.
// With motion reduced nothing hops or slides (CSS; the kicked cushion gone at once), the waits are kept and every play counts. The session's
// counts (session(): the plays of each good, pounces, fetches, brushings, peeks, still10) are for the paws (Task 5); Task 4 adds the teaser,
// the brush and the ball to PLAYS
const NADE_GOODS = (() => {
  const TOMORROW = ['あした', '明天'], NS = 'http://www.w3.org/2000/svg';
  const f1 = (v) => (Math.round(v * 10) / 10).toString();
  let kit = null, tray = null, sess = null, hand = null;   // the card's kit, its tray, the session's counts, the good out (its slot lit) and its play's state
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
  // a moment of motion on the cat drawn (CSS: none with motion reduced)
  function moment(cls, ms) { const g = kit.stage.querySelector('.nade-cat'); if (!g) return; g.classList.remove(cls); void g.getBoundingClientRect(); g.classList.add(cls); kit.after(ms, () => g.classList.remove(cls), 'g-' + cls); }

  // ======== the tray ========
  function open(k) {
    close(); kit = k; sess = fresh();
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
    hand = { id }; mark();
    const p = PLAYS[id]; if (p && p.take) p.take(hand);
  }
  // the good out put back in the tray: its play over (the box taken away, the cushion, the stick)
  function put() { const h = hand; if (!h) return; hand = null; const p = PLAYS[h.id]; if (p && p.put) p.put(h); mark(); }

  // ======== the treat: in the hand ========
  const TIP = [-9, -35];   // the stick's tip from the finger (stage units): up by it, toward the mouth
  const STICK = '<g transform="rotate(-14)"><rect x="-7.5" y="-26" width="15" height="62" rx="5" fill="#f0a040" stroke="#b86e1c" stroke-width="2.2"/><rect x="-5" y="-2" width="10" height="22" rx="2.4" fill="#fffaf0"/><circle cx="0" cy="9" r="3" fill="#e88aa0"/>'
    + '<path d="M-7.5 -18 h15" stroke="#b86e1c" stroke-width="1.6" stroke-dasharray="2.2 1.8"/><path d="M-6.4 -26 Q0 -42 6.4 -26 Z" fill="#f2c98a" stroke="#c8904a" stroke-width="1.6" stroke-linejoin="round"/></g>';
  const tipOf = (at) => [at[0] + TIP[0], at[1] + TIP[1]];
  const byMouth = (at) => { const [x, y] = tipOf(at), b = kit.headBox(); return x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3]; };
  function stick(h, at) {
    if (!at) { if (h.stick) h.stick.remove(); h.stick = null; return; }
    if (!h.stick) h.stick = onStage('nade-stick', STICK);
    h.stick.setAttribute('transform', `translate(${f1(at[0])} ${f1(at[1])})`);
  }
  const OYATSU = {
    down(h, at, e) {   // (a finger's down: NADE's one primary pointer — a last one whose lift was lost given up)
      stopLick(h); h.ptr = e.pointerId; h.px = [e.clientX, e.clientY]; h.at = at; h.near = byMouth(at); h.licked = h.licked || 0;
      if (kit.asleep()) kit.wake(tipOf(at));
      stick(h, at); kit.follow(tipOf(at)); still(h); return true;
    },
    move(h, at, e) {
      if (h.ptr == null || e.pointerId !== h.ptr) return false;
      if (e.pointerType === 'mouse' && !(e.buttons & 1)) return OYATSU.up(h, at, e);   // its button let go outside the window
      h.at = at; stick(h, at); kit.follow(tipOf(at));
      const near = byMouth(at), was = h.near; h.near = near;
      if (Math.hypot(e.clientX - h.px[0], e.clientY - h.px[1]) > 12) {   // moved: a new place to be held still at; mid-lick, きょとん
        h.px = [e.clientX, e.clientY];
        if (h.lick) { stopLick(h); kit.hold('eyes', 'wide', 900); kit.pop('kyoton', mouth()); }
        still(h);
      } else if (near && !was && !h.lick) { h.px = [e.clientX, e.clientY]; still(h); }   // nudged into the mouth's reach: held still there from now
      return true;
    },
    up(h, at, e) {
      if (h.ptr == null || (e && e.pointerId !== h.ptr)) return false;
      h.ptr = null; stopLick(h); kit.stop('g-still'); stick(h, null); kit.follow(null); return true;
    },
    put(h) { stopLick(h); kit.stop('g-still'); stick(h, null); kit.follow(null); }
  };
  // held still by the mouth half a second: a sniff the first time (くんくん) and its tongue out (ペロペロ) a moment on — the rest of 3 s
  function still(h) {
    kit.after(500, () => {
      if (!live(h) || h.ptr == null || !byMouth(h.at)) return;
      if (h.sniffed) { lick(h); return; }
      h.sniffed = true; kit.hold('eyes', 'wide', 600); kit.pop('kunkun', mouth());
      kit.after(600, () => { if (live(h) && h.ptr != null && byMouth(h.at)) lick(h); }, 'g-still');
    }, 'g-still');
  }
  function lick(h) {
    const left = 3000 - h.licked; h.lick = performance.now();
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
  const BESIDE = 'translate(64 437) scale(.38) translate(-180 -437)', BOX_AT = [64, 404];   // its place beside the cat (on our left) and its middle
  const HAKO = {
    take(h) {
      if (kit.asleep()) kit.wake(faceAt(0.85, 0));
      h.box = onStage('nade-prop', NADE_ART.prop('hako'), BESIDE);
      if (kit.id === 'hai') {   // ぎん: ツーン, its head turned from the box (on our left), and in all the same
        kit.turn(8, 2000); kit.hold('eyes', 'shut', 2000); kit.hold('mouth', 'pout', 2000); kit.pop('tsun', faceAt(0.9, 0)); kit.after(2000, () => hop(h), 'g-box'); return;
      }
      kit.hold('eyes', 'wide', 1000); kit.follow(BOX_AT); kit.pop('jiito', BOX_AT); kit.after(1000, () => hop(h), 'g-box');
    },
    // あずき peeking: a tap on its head a play and a peek (once a peek); the touch petting as well
    down(h, at) { if (h.peek && !h.tapped && kit.headParts.includes(kit.zoneAt(at))) { h.tapped = true; sess.peeks++; kit.hold('eyes', 'squint', 600); play('hako', 'play'); } return false; },
    put(h) { if (h.box) h.box.remove(); kit.follow(null); if (['box', 'boxhide', 'stuck'].includes(kit.st().pose)) { kit.set('peek', false); kit.set('pose', 'loaf'); } }
  };
  // in: すっぽり (a play); あずき down out of sight, to peek; a cat it is too small for stuck in it — ムギュッ, its dislike — and out again
  function hop(h) {
    if (!live(h)) return;
    if (h.box) h.box.remove(); h.box = null; kit.follow(null);
    const pose = cat().hate === 'hako' ? 'stuck' : kit.id === 'ko2' ? 'boxhide' : 'box';
    kit.set('peek', false); kit.set('pose', pose); moment('nade-hop', 450); kit.pop('pyon', faceAt(0.1, 0));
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
  // だいきち's condition (still10): left untouched 10 s on it, it purrs — the card's purr, all of it (R15), ゴロゴロ
  function still10(h) {
    if (sess.still10 || cat().cond !== 'still10') return;
    kit.after(10000, () => { if (!live(h)) return; sess.still10 = true; kit.purr(); kit.pop('goro', faceAt(0.9, 0.3)); }, 'g-still10');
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

  // the goods with plays (Task 4 adds the teaser, the brush and the ball); one without, taken, only lit
  const PLAYS = { oyatsu: OYATSU, hako: HAKO, zabuton: ZABUTON };
  // the stage's finger, handed over while a good is out: true when its play used it (NADE pets with it otherwise)
  const hands = (k) => (at, e) => { const h = hand, p = h && PLAYS[h.id]; return Boolean(kit && p && p[k] && p[k](h, at, e)); };
  const held = () => (hand ? hand.id : null);
  // the cat walks off (NADE's leave, as it starts): the good out back in the tray — out of its box, off its cushion first (the review: never
  // carried off in it)
  const leaving = () => put();
  // the card shut: nothing out, nothing kept but the session's counts (read till the next card opens)
  function close() { hand = null; kit = null; tray = null; }
  function session() { const s = sess || fresh(); return Object.assign({}, s, { plays: Object.assign({}, s.plays) }); }
  return { open, take, held, down: hands('down'), move: hands('move'), up: hands('up'), leaving, close, session };
})();
