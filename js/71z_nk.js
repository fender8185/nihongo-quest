'use strict';
// ---------- ねこの会 on 猫島 (2026-12-03: docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §3, §4, §7.3, §9) ----------
// What the hero has of the cat-care volunteer's stall and of the cats' bonds, kept in state.neko (js/40_core.js; merged by sync-core.js):
// the goods bought (six: the treats counted, the rest kept once), the treat each cat has had today, each of the thirteen cats' bond —
// 0–5 paws, at most one a day — and what has been found out about it, the cats adopted (two at most, the island's nine) and the day's
// hint. The names, prices, each cat's 最愛, dislike and condition, and the lines are TOWN.NK (events.js).
// みお's stall (2026-12-03, Task 2: spec §1.3, §3, §5, §7; NEKO draws it): her talk — her introduction once, the notebook given, then her
// greeting and four picks —, the goods list bought from with 円, the popup of a good had, the ねこ手帳 (a page a cat), today's hint, the
// goods' pictures, and every line said there for the generator.
const NK = (() => {
  const K = () => TOWN.NK;
  const GOODS = K().goods.map(([id, ja, zh, price, kind]) => ({ id, ja, zh, price, kind }));
  // the thirteen cats of the card, the island's nine first (the order ties go by); adopt: a cat of the island may come home
  const ISLAND = ['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3'];
  const CATS = Object.fromEntries(Object.entries(K().cats).map(([id, c]) => [id, { fav: c.fav, hate: c.hate, cond: c.cond, adopt: ISLAND.includes(id) }]));
  const TREATS_MAX = 10, HOME_MAX = 2, PAWS_MAX = 5;
  const good = (id) => GOODS.find((g) => g.id === id) || null;
  // state.neko as it is now (read live: a sync or a reload replaces state); a copy with none (an older one) is given the empty one
  function S() {
    const n = state.neko || (state.neko = {});
    if (!n.goods) n.goods = {}; if (!n.fed) n.fed = {}; if (!n.bond) n.bond = {}; if (!Array.isArray(n.home)) n.home = [];
    if (!n.treats) n.treats = { got: {}, used: {} }; if (!n.treats.got) n.treats.got = {}; if (!n.treats.used) n.treats.used = {};
    if (typeof n.met !== 'string') n.met = '';
    return n;
  }
  const tell = () => { if (typeof saveState === 'function') saveState(); };
  const rec = (cat) => { const b = S().bond; return b[cat] || null; };
  // a cat's bond record, made with its defaults the first time (met in a card, or its first paw)
  function make(cat) {
    if (!CATS[cat]) return null;
    const b = S().bond;
    if (!b[cat]) b[cat] = { paws: 0, day: '', fav: false, hate: false, cond: false, tried: [], fluff: 0, fluffDay: '', hints: 0 };
    return b[cat];
  }
  function saw(cat) { if (CATS[cat] && !rec(cat)) { make(cat); tell(); } }
  const met = () => Boolean(S().met);
  function meet() { if (!met()) { S().met = todayStr(); tell(); } }
  const treats = () => Math.max(0, kotoSum(S().treats.got) - kotoSum(S().treats.used));
  const has = (id) => (id === 'oyatsu' ? treats() > 0 : Boolean(S().goods[id]));
  // a good bought with the wallet's 円: 'ok'; a kept good already had 'owned'; ten treats held 'full'; the 円 short, or none earned yet 'yen'
  // (the same rule as the menus); null: no such good
  function buy(id) {
    const g = good(id); if (!g) return null;
    if (g.kind === 'kept' && S().goods[id]) return 'owned';
    if (g.kind === 'used' && treats() >= TREATS_MAX) return 'full';
    if (yenEarned() <= 0 || yenBalance() < g.price) return 'yen';
    if (g.kind === 'kept') S().goods[id] = todayStr();
    else { const dev = kotoDevice(), got = S().treats.got; got[dev] = (Number(got[dev]) || 0) + 1; }
    yenSpend(g.price);   // saves
    return 'ok';
  }
  const fedToday = (cat) => S().fed[cat] === todayStr();
  // a treat given: one used up (this device's sum), the day's treat of that cat gone; false: none held, or it has had its treat today
  function feed(cat) {
    if (!CATS[cat] || treats() <= 0 || fedToday(cat)) return false;
    const dev = kotoDevice(), used = S().treats.used; used[dev] = (Number(used[dev]) || 0) + 1;
    S().fed[cat] = todayStr(); tell(); return true;
  }
  const paws = (cat) => (rec(cat) ? Math.min(PAWS_MAX, Number(rec(cat).paws) || 0) : 0);
  const pawToday = (cat) => Boolean(rec(cat)) && rec(cat).day === todayStr() && paws(cat) > 0;
  // a card session's end of its work (spec §4.2): sess = { r70: the mood reached 70, fav: the 最愛 played, cond: the condition met }, worked
  // out by the caller (ぶち: fav = cond; a cat with no condition: cond true). One paw a day; paws 1–4 need r70, the fifth all three.
  // 'paw' (1–4), 'last' (the fifth), null (none: it has one today, is full, or the session did not earn it)
  function earn(cat, sess) {
    const b = make(cat), s = sess || {}; if (!b) return null;
    const p = paws(cat); if (p >= PAWS_MAX || pawToday(cat) || !s.r70) return null;
    if (p + 1 === PAWS_MAX && !(s.fav && s.cond)) return null;
    b.paws = p + 1; b.day = todayStr(); tell();
    return b.paws === PAWS_MAX ? 'last' : 'paw';
  }
  // why a paw asked for at its 70 was not given (the screen review round 2, 2026-12-04; NADE says it, once a card): 'today' — today's
  // given already, under five (first); 'more' — four, the fifth's needs not met in this card (sess, as earn's); null — five (full, or come
  // home), or none in the way. A read: nothing kept
  function why(cat, sess) {
    const p = paws(cat), s = sess || {}; if (!CATS[cat] || p >= PAWS_MAX) return null;
    return pawToday(cat) ? 'today' : p + 1 === PAWS_MAX && !(s.fav && s.cond) ? 'more' : null;
  }
  // what the hero has found out about a cat: its 最愛 ('fav'), its dislike ('hate'), its condition ('cond')
  function found(cat, what) {
    const b = make(cat); if (!b || !['fav', 'hate', 'cond'].includes(what) || b[what] === true) return;
    b[what] = true; tell();
  }
  function tried(cat, id) {
    const b = make(cat); if (!b || !good(id) || b.tried.includes(id)) return;
    b.tried.push(id); tell();
  }
  const triedAll = (cat) => Boolean(rec(cat)) && GOODS.every((g) => rec(cat).tried.includes(g.id));
  // a brushing counted on a cat's 毛玉, one a cat a day: true when it counted
  function fluff(cat) {
    const b = make(cat); if (!b || b.fluffDay === todayStr()) return false;
    b.fluff = (Number(b.fluff) || 0) + 1; b.fluffDay = todayStr(); tell(); return true;
  }
  const home = () => S().home.map((h) => h.id);
  const adopted = (cat) => S().home.some((h) => h.id === cat);
  // an island cat taken home: false when two are home already, it is not of the island, or it is home
  function adopt(cat) {
    if (!CATS[cat] || !CATS[cat].adopt || adopted(cat) || S().home.length >= HOME_MAX) return false;
    S().home.push({ id: cat, on: todayStr() }); make(cat); tell(); return true;
  }
  // today's hint (spec §7.3), kept for the day: of the cats met in a card (a bond record), the one with the most paws first (ties as
  // CATS lists them), the first of them with a hint not yet told; its next one. None left: the allTold line, id null — not kept, so a cat
  // met in a card later that day has its hint then (the final review: asked before any card, she said all told till midnight)
  function hint() {
    const day = todayStr(), h = S().hint, line = (id, n) => ({ id, n, ja: K().hints[id][n][0], zh: K().hints[id][n][1] });
    const told = () => ({ id: null, ja: K().allTold[0], zh: K().allTold[1] });
    if (h && h.day === day && h.id && K().hints[h.id] && K().hints[h.id][h.n]) return line(h.id, h.n);
    const order = Object.keys(CATS), pick = order.filter((id) => rec(id) && (Number(rec(id).hints) || 0) < 2).sort((a, b) => paws(b) - paws(a) || order.indexOf(a) - order.indexOf(b))[0];
    if (!pick) return told();
    const n = Number(rec(pick).hints) || 0;
    rec(pick).hints = n + 1; S().hint = { day, id: pick, n }; tell();
    return line(pick, n);
  }
  // the two lines said at the counter when a good is bought, as filled (the next task voices each): the hero's order — the treat's own, else
  // 「{good}を ください。」 — and みお's with the price read out as YEN does
  function orderLine(id) {
    const g = good(id); if (!g) return null;
    if (id === 'oyatsu') return K().order.oyatsu.slice();
    return [K().order.any[0].replace('{N}', g.ja), K().order.any[1].replace('{N}', g.zh)];
  }
  function priceLine(id) {
    const g = good(id); if (!g) return null;
    return [K().price[0].replace('{P}', YEN.priceMark(g.price)), K().price[1].replace('{Z}', `${yenStr(g.price)} 日圓`)];
  }

  // ======== みお and her stall (2026-12-03, Task 2) ========
  const MARK = /\{([^|}]+)\|([^|}]+)(?:\|([^}]+))?\}/g;
  const ruby = (s) => esc(s).replace(MARK, '<ruby>$1<rt>$2</rt></ruby>'), plain = (s) => String(s).replace(MARK, '$1');
  const zhOf = (s) => `<small class="nk-zh" lang="zh-Hant">${esc(s)}</small>`;   // a line's Chinese under it (the 中文 toggle)
  // her stall out: her hours (CAST.mio, 10–21) and no tour on (t9's 猫島 as it was)
  const stallOpen = () => !CRUISE.current() && ((TOWNEV.whereIs('mio', TOWNEV.now(), TOWNEV.today()) || {}).place === 'nekojima');
  const yardNow = () => document.querySelector('#view .yard');
  const say = (yard, ls, done) => TALK.open(yard || document.body, 'mio', ls, done || null, null, { ev: true });
  // her talk (spec §7.1, §7.2), the hero at the front of her table: the first time her nine lines — the notebook given (its popup) and she
  // is met; then her greeting and the hero's four replies, each on to its own: the goods list, the notebook, today's hint, her goodbye
  function talk(yard) {
    if (!yard || !yard.isConnected) return;
    const L = K(), her = (l) => () => say(yard, [['mio', l[0], l[1]]]);
    if (!met()) { say(yard, L.intro.map(([ja, zh]) => ['mio', ja, zh]), () => { meet(); got('techo'); }); return; }
    say(yard, [['mio', L.hello[0], L.hello[1], { pick: [[...L.picks.goods, () => shop(), 'goods'], [...L.picks.book, () => book(), 'book'],
      [...L.picks.hint, () => { const h = hint(); her([h.ja, h.zh])(); }, 'hint'], [...L.picks.bye, her(L.byeLine), 'bye']] }]]);
  }
  // a tap on her (TOWNEV.talk): as on her stall — the hero to the front of its table, then her talk
  function visit(yard) { const b = yard && yard.querySelector('.use-btn[data-use="nkStall"]'); if (b) sceneUse(b); else talk(yard); }

  // ---- the goods list (spec §3.2): the menus' look — the wallet and 中文 up in its head, a row a good (its picture, its name in ruby, the
  // price read out over it), shut where the 円 are short or none was ever earned (YEN's rule, its note), a kept one had: もってる ----
  let zh = false, shown = null, page = 0;   // the 中文 shown; the modal up (shop, book); the notebook's page
  const OWNED = ['もってる', '已經有了'];
  const priceTag = (n) => `<span class="mc-price"><small>${YEN.reading(n)}</small><b>${yenStr(n)}円</b></span>`;
  const zhBtn = (act) => `<button type="button" class="zh-btn" data-act="${act}" aria-pressed="${zh}">${zh ? '收起中文' : '中文'}</button>`;
  const wide = () => window.innerHeight < 500;   // a phone held sideways: two columns, a wider modal (every row in sight)
  function shop() { zh = false; drawShop(); }
  function drawShop() {
    shown = 'shop';
    const bal = yenBalance(), none = yenEarned() <= 0;
    const row = (g) => {
      const kept = g.kind === 'kept' && has(g.id), n = g.kind === 'used' ? treats() : 0;
      return `<button type="button" class="mc-item nk-item${kept ? ' nk-kept' : ''}" data-act="nk-buy" data-good="${g.id}"${kept || none || bal < g.price ? ' disabled' : ''}><span class="mc-pic">${pic(g.id, true)}${n ? `<i class="nk-held" title="手上有 ${n} 條">×${n}</i>` : ''}</span>
        <span class="mc-name">${ruby(g.ja)}</span>${kept ? `<span class="nk-have">${ruby(OWNED[0])}</span>` : priceTag(g.price)}<span class="mc-zh" lang="zh-Hant">${esc(g.zh)}${kept ? `・${OWNED[1]}` : ''}</span></button>`;
    };
    openModal('ねこの会', `<div class="menu-card nk-shop${zh ? ' zh' : ''}" lang="ja">${none ? '<p class="mc-none">錢包裡還沒有円。帶一趟郵輪導覽，就能拿到導遊費。</p>' : ''}
      <div class="mc-list">${GOODS.map(row).join('')}</div></div>`, { width: wide() ? 640 : 380, noFocus: true,
      head: `<div class="mc-top nk-top"><span class="mc-purse">${yenIcon()}${yenStr(Math.max(0, bal))} 円</span>${zhBtn('nk-zh')}</div>` });
    YEN.fitNames(document.querySelector('#modalRoot .nk-shop'));
  }
  // a row tapped: the list shut, the hero's order and her price (its reading over it, coins) — paid — then the list again as it is now,
  // 中文 as it was (the screen review round 2, 2026-12-04: each purchase ended the shopping, six taps a treat), and over it the good's popup,
  // or for the treats their count; ten treats held: his order and her 「もう たくさん」, nothing paid, then the list. Her stall shut as the
  // talk ends (21:00): none — 猫島 drawn as the hour has it (TALK's close). Bought meanwhile elsewhere: the list as it is now
  function buyTap(id) {
    const g = good(id); if (!g) return;
    const r = buy(id); if (r !== 'ok' && r !== 'full') { drawShop(); return; }
    closeModal(); shown = null;
    const again = () => { const y = yardNow(); if (y && y.dataset.place === 'nekojima' && stallOpen()) drawShop(); };
    const [o, oz] = orderLine(id), ls = [['hero', o, oz]];
    if (r === 'full') { ls.push(['mio', K().full[0], K().full[1]]); say(yardNow(), ls, again); return; }
    const [p, pz] = priceLine(id); ls.push(['mio', p, pz, { snd: 'coins' }]);
    say(yardNow(), ls, () => { again(); if (g.kind === 'kept') got(id); else toast(`おやつ ×${treats()}`, 2600); });
  }
  // a good had, or the notebook given: gotItem's look (a WARE's only), its own — the burst, the sparkles, its picture, 獲得 and its name;
  // a cat come home (2026-12-03, spec §8.2: at the harbour off 健二's boat): its face, 「(name)が 家族に なりました！」 and its Chinese — and
  // under them, quieter, where it will live: 「うちの 庭で くらします。」 and its Chinese (TOWN.NK.adopt.lives; the screen review round 2). A tap
  // or 3.2 s shuts it (ms) — the family card's four lines 5 s
  const SPARKS = [[-120, -90, 0], [130, -70, 0.3], [-90, 80, 0.6], [110, 100, 0.15], [0, -150, 0.45], [-160, 10, 0.75], [160, 20, 0.9]];
  const BOOK = ['ねこ{手帳|てちょう}', '貓手帳'];
  function popup(cls, label, art, words, ms = 3200) {
    document.querySelectorAll('.got').forEach((x) => x.remove());
    const el = document.createElement('div'); el.className = `got ${cls}`; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', label);
    el.innerHTML = `<div class="got-burst" aria-hidden="true"></div><div class="got-art">${art}</div>${SPARKS.map(([x, y, d]) => `<i class="got-spark" style="--x:${x}px;--y:${y}px;--w:${d}s"></i>`).join('')}
      <div class="got-text">${words}</div>`;
    document.body.appendChild(el); playSfx('up');
    let gone = false; const close = () => { if (gone) return; gone = true; el.classList.add('out'); setTimeout(() => el.remove(), 260); };
    el.addEventListener('click', close); setTimeout(close, ms);
  }
  function got(id) { const g = good(id), [ja, zh2] = g ? [g.ja, g.zh] : BOOK; popup('nk-got', `獲得${zh2}`, pic(id), `<span>獲得</span><b lang="ja">${ruby(ja)}</b><small>${esc(zh2)}</small>`); }
  function familyCard(cat) {
    const [ja, zh2] = K().adopt.family, [nj, nz] = name(cat), line = [ja.replace('{N}', nj), zh2.replace('{N}', nz)], [lj, lz] = K().adopt.lives;
    popup('nk-family', `${line[1]}${lz}`, face(cat), `<b lang="ja">${ruby(line[0])}</b><small>${esc(line[1])}</small>
      <p class="nk-lives" lang="ja">${ruby(lj)}</p><small class="nk-lives-zh" lang="zh-Hant">${esc(lz)}</small>`, 5000);
  }

  // ---- a cat come along as the hero leaves by boat (2026-12-03, Task 6: spec §8.2; NEKOBOND's leave, before 健二's 乗れ): 健二 sees it;
  // みお, at her stall (10–21, she speaks from it), says it won't leave him and asks — the hero's yes: her goodbye to it, it comes home;
  // wait: hers, it stays. Two home already: her three lines (the club's rule), it stays. After her hours (ruling R14): 健二's line and the
  // hero's own word to it, 「(name)、いっしょに 帰ろう。」 (it comes home) or 「また 来るね。」 (it stays) — two home already, that one only.
  // done(adopted) ----
  function adoptTalk(yard, cat, done) {
    const A = K().adopt, L = (who, l) => [who, l[0], l[1]], ken = L('kenji', A.kenji), end = (ok) => () => done(Boolean(ok));
    const talk = (ls, then) => TALK.open(yard || document.body, 'kenji', ls, then || null, null, { ev: true });
    const take = () => { const ok = adopt(cat); say(yard, [L('mio', A.take[cat])], end(ok)); };
    if (home().length >= HOME_MAX) { if (stallOpen()) say(yard, A.full.map((l) => L('mio', l)), end(false)); else talk([ken, L('hero', A.later)], end(false)); return; }
    if (stallOpen()) talk([ken, L('mio', A.leave[cat]), [...L('mio', A.ask), { pick: [[...A.yes, take, 'adopt'], [...A.wait, () => say(yard, [L('mio', A.waitAns)], end(false)), 'wait']] }]]);
    else talk([[...ken, { pick: [[...A.hero[cat], () => done(adopt(cat)), 'adopt'], [...A.later, end(false), 'later']] }]]);
  }

  // ---- the ねこ手帳 (spec §5): a page a cat in CATS' order (the island's nine, then the town's four), its name on a tab along the top (a
  // row that scrolls) and ‹ › — a cat never met in a card only 「？」 and its place; one met: its face (NADE_ART's), its name and place, its
  // five paws, だいすき (its 最愛's picture once found; ぶち, all six tried: ぜんぶ), にがて (its dislike's once found, なし once all six tried),
  // なかよしの コツ (her second hint once told, ✓ its condition met), its 毛玉, and a cat come home the day it did ----
  const ORDER = Object.keys(CATS);
  const WORD = { fav: ['だいすき', '最喜歡'], hate: ['にがて', '不喜歡'], tip: ['なかよしの コツ', '變親近的訣竅'], fluff: ['{毛玉|けだま}', '梳下來的毛球'], none: ['なし', '沒有'], all: ['ぜんぶ', '每一樣都喜歡'] };
  const UNKNOWN = '<span class="nk-unknown">？？？</span>';
  const name = (id) => (TOWN.NADE.name || {})[id] || [id, ''];
  // its place, [Japanese, its Chinese or '']: where it lives — a cat come home 「うちの 庭」 (TOWN.NK.yard; the final review: it read 猫島,
  // then the map's Chinese 院子 among the page's Japanese places — the screen review), else where its card has it (the map's name)
  const placeOf = (id) => (adopted(id) ? K().yard : [TOWNEV.PLACE_NAME[(NADE.CATS[id] || {}).place] || '', '']);
  // the day a cat came home, read out: {12月|じゅうにがつ}{3日|みっか} (a day's own word, else the number and にち)
  const DAYS = { 1: 'ついたち', 2: 'ふつか', 3: 'みっか', 4: 'よっか', 5: 'いつか', 6: 'むいか', 7: 'なのか', 8: 'ようか', 9: 'ここのか', 10: 'とおか', 14: 'じゅうよっか', 20: 'はつか', 24: 'にじゅうよっか' };
  const ONES = ['', 'いち', 'に', 'さん', 'よん', 'ご', 'ろく', 'しち', 'はち', 'く'], MONTHS = ['', 'いち', 'に', 'さん', 'し', 'ご', 'ろく', 'しち', 'はち', 'く', 'じゅう', 'じゅういち', 'じゅうに'];
  const dayRead = (d) => DAYS[d] || `${['', 'じゅう', 'にじゅう', 'さんじゅう'][Math.floor(d / 10)]}${ONES[d % 10]}にち`;
  function family(on) {
    const m = /^\d{4}-(\d\d)-(\d\d)$/.exec(on || ''), M = m ? Number(m[1]) : 0, D = m ? Number(m[2]) : 0;
    return M && D ? [`{${M}月|${MONTHS[M]}がつ}{${D}日|${dayRead(D)}}に {家族|かぞく}に なりました`, `${M} 月 ${D} 日成為家人`] : ['{家族|かぞく}に なりました', '成為家人了'];
  }
  // its face: the card's drawing, its head and ears in a square (a kitten's head lower and smaller: NADE_ART's own boxes)
  function face(id) {
    const bs = NADE_ART.headBoxes(id).filter(Boolean); if (!bs.length) return '';
    const x0 = Math.min(...bs.map((q) => q[0])), y0 = Math.min(...bs.map((q) => q[1])), x1 = Math.max(...bs.map((q) => q[2])), y1 = Math.max(...bs.map((q) => q[3])), s = Math.max(x1 - x0, y1 - y0) + 16;
    return `<svg viewBox="${Math.round((x0 + x1 - s) / 2)} ${Math.round((y0 + y1 - s) / 2)} ${Math.round(s)} ${Math.round(s)}" aria-hidden="true">${NADE_ART.cat(id, {}, `nkf${id}`)}</svg>`;
  }
  // a paw print (here and in the card's title row: NADE's prints are drawn with it)
  const PAW = '<svg viewBox="0 0 20 20" aria-hidden="true"><ellipse cx="10" cy="13.4" rx="5.2" ry="4.4"/><circle cx="3.9" cy="8.2" r="2.1"/><circle cx="7.6" cy="4.6" r="2.2"/><circle cx="12.4" cy="4.6" r="2.2"/><circle cx="16.1" cy="8.2" r="2.1"/></svg>';
  function sheet(id) {
    const b = rec(id), [wj, wz] = placeOf(id), where = ruby(wj);   // (its Chinese, a cat come home's 我家院子: on the Chinese line under it)
    if (!b) return `<div class="nk-sheet nk-unmet" data-cat="${id}"><p class="nk-q" aria-label="還沒遇見">？</p><p class="nk-where">${where}</p>${wz ? zhOf(wz) : ''}</div>`;
    const c = CATS[id], H = K().hints[id], [ja, zhName] = name(id), p = paws(id), all = triedAll(id), fam = S().home.find((h) => h.id === id);
    const word = (w) => `${ruby(w[0])}${zhOf(w[1])}`, row = (cls, w, val) => `<div class="nk-row ${cls}"><dt>${word(w)}</dt><dd>${val}</dd></div>`;
    const goodIs = (gid) => `<span class="nk-good">${pic(gid)}<span>${ruby(good(gid).ja)}${zhOf(good(gid).zh)}</span></span>`;
    const fav = c.fav ? (b.fav ? goodIs(c.fav) : UNKNOWN) : all ? word(WORD.all) : UNKNOWN;
    const hate = c.hate && (b.hate || all) ? goodIs(c.hate) : all ? word(WORD.none) : UNKNOWN;
    const tip = (Number(b.hints) || 0) >= 2 ? `<span class="nk-hint">${ruby(H[1][0])}${c.cond && b.cond ? '<b class="nk-ok" aria-label="做到了">✓</b>' : ''}${zhOf(H[1][1])}</span>` : UNKNOWN;
    const fluff = `${Number(b.fluff) || 0}こ${zhOf(`${Number(b.fluff) || 0} 個`)}`, [fj, fz] = fam ? family(fam.on) : [];
    return `<div class="nk-sheet" data-cat="${id}"><div class="nk-who"><span class="nk-face">${face(id)}</span><div class="nk-id"><p class="nk-name">${esc(ja)}<span class="nk-where">${where}</span></p>${zhOf([zhName, wz].filter(Boolean).join('・'))}
        <p class="nk-paws" role="img" aria-label="なかよし ${p}/5">${Array.from({ length: 5 }, (_, k) => `<i class="nk-paw${k < p ? ' on' : ''}">${PAW}</i>`).join('')}</p>
        ${fam ? `<p class="nk-family"><span class="nk-fam">${ruby(fj)}</span>${zhOf(fz)}</p>` : ''}</div></div>
      <dl class="nk-rows">${row('nk-fav', WORD.fav, fav)}${row('nk-hate', WORD.hate, hate)}${row('nk-tip', WORD.tip, tip)}${row('nk-fluff', WORD.fluff, fluff)}</dl></div>`;
  }
  // opened (catId: at its page; else the first met, else the first). The tabs and ‹ › up in its head with 中文 and the close button, in
  // sight whatever the page below them (with 中文 on a page may scroll on a small phone); the modal one height whatever the page (css), so
  // they stay where they are as the pages turn — on a phone held sideways in the title's row
  function book(cat) { zh = false; const i = ORDER.indexOf(cat); page = i >= 0 ? i : Math.max(0, ORDER.findIndex((id) => rec(id))); drawBook(); }
  function drawBook() {
    shown = 'book';
    const tabs = ORDER.map((id, k) => `<button type="button" class="nk-tab${k === page ? ' on' : ''}" role="tab" aria-selected="${k === page}" data-act="nk-page" data-cat="${id}">${rec(id) ? esc(name(id)[0]) : '？'}</button>`).join('');
    const arrow = (d, label, off) => `<button type="button" class="nk-turn" data-act="nk-turn" data-d="${d}" aria-label="${label}"${off ? ' disabled' : ''}>${d < 0 ? '‹' : '›'}</button>`;
    openModal(plain(BOOK[0]), `<div class="nk-book${zh ? ' zh' : ''}${wide() ? ' nk-wide' : ''}" lang="ja">${sheet(ORDER[page])}</div>`, { width: wide() ? 640 : 420, noFocus: true,
      head: `<div class="nk-bar">${arrow(-1, '上一頁', !page)}<div class="nk-tabs" role="tablist">${tabs}</div>${arrow(1, '下一頁', page >= ORDER.length - 1)}</div><div class="mc-top nk-top">${zhBtn('nk-zh')}</div>` });
    // its tab in the middle of the row, by where each is on the screen (2026-12-03, the review: offsetLeft is from the modal's backdrop —
    // on a tablet, a laptop the row scrolled to its end, the tab out of sight)
    const row = document.querySelector('#modalRoot .nk-tabs'), on = row && row.querySelector('.nk-tab.on');
    if (on) { const r = row.getBoundingClientRect(), t = on.getBoundingClientRect(); row.scrollLeft += (t.left + t.right) / 2 - (r.left + r.right) / 2; }
  }
  const turn = (d) => { page = Math.max(0, Math.min(ORDER.length - 1, page + d)); SND.play('page', { vol: 0.7 }); drawBook(); };
  const toPage = (cat) => { const i = ORDER.indexOf(cat); if (i < 0) return; page = i; drawBook(); };
  const toggleZh = () => { zh = !zh; if (shown === 'shop' && modalOpen()) drawShop(); else if (shown === 'book' && modalOpen()) drawBook(); };
  // the goods list or the notebook open: 猫島 not drawn anew under it meanwhile (sceneHeld; its redraw would shut it: route's closeModal) —
  // drawn as the hour has it as soon as it is shut (closeModal)
  const held = () => Boolean(document.querySelector('#modalRoot :is(.nk-shop, .nk-book)'));

  // ---- the goods' pictures (spec §3.1: the goods list, the card's tray, the notebook): flat, as the town's own (PICS_TOWN), in sight at 40
  // px — a shadow under each (.ps), on a disc for the list (.pd) ----
  const PICS = {
    // three treat sticks fanned, each its colour, a label, the notch to tear it open
    oyatsu: '<ellipse class="ps" cx="20" cy="35.6" rx="12" ry="1.8"/>' + [['#e88aa0', '#c8607a', -22], ['#5ab0a8', '#3a8a82', 22], ['#f0a040', '#c87a20', 0]].map(([c, d, a]) => `<g transform="rotate(${a} 20 34)"><rect x="17" y="8" width="6" height="26" rx="1.8" fill="${c}"/><path d="M17 11 h6" stroke="${d}" stroke-width="1.2" stroke-dasharray="1 .8"/><rect x="18" y="16" width="4" height="9.6" rx="1" fill="#fffaf0"/><circle cx="20" cy="20.8" r="1.2" fill="${d}"/><path d="M18 13 v18" stroke="#fff" stroke-opacity=".35" stroke-width=".8"/></g>`).join(''),
    // a teaser: its handle, its wand, feathers at its tip and a little bell
    jarashi: '<ellipse class="ps" cx="17" cy="36" rx="9" ry="1.6"/><path d="M8.6 35 L25.4 13.4" stroke="#d8b888" stroke-width="2" stroke-linecap="round"/><path d="M8.6 35 L12.4 30.1" stroke="#8a5e3a" stroke-width="3.2" stroke-linecap="round"/>'
      + [['#f08ab0', -58], ['#f6d04a', -22], ['#5ab0a8', 14], ['#f08ab0', 50]].map(([c, a]) => `<ellipse cx="28.6" cy="8.6" rx="2.3" ry="6.4" transform="rotate(${a} 26 12.6)" fill="${c}"/>`).join('') + '<circle cx="25.4" cy="13.4" r="2.2" fill="#e6c23a"/><path d="M24.4 13.8 h2" stroke="#9a7a1a" stroke-width=".7"/>',
    // a slicker brush: its head of bristles, its wooden handle
    brush: '<ellipse class="ps" cx="21" cy="36" rx="11" ry="1.7"/><path d="M22 21 L32.6 33.4" stroke="#b8804a" stroke-width="5" stroke-linecap="round"/><path d="M23 21.4 L32 32" stroke="#e0b07a" stroke-width="1.2" stroke-linecap="round"/>'
      + '<ellipse cx="15.6" cy="15" rx="11" ry="8.6" transform="rotate(-38 15.6 15)" fill="#e88aa0"/><ellipse cx="15" cy="14.4" rx="8.4" ry="6.2" transform="rotate(-38 15 14.4)" fill="#f8f2e6"/>'
      + [[11, 12], [14, 10], [17, 8.4], [12.4, 15.6], [15.4, 13.6], [18.4, 11.6], [14, 19], [17, 17], [20, 15]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r=".9" fill="#a8a29a"/>`).join(''),
    // a cardboard box, open: its flaps up, the inside dark, a strip of tape, a paw stamped on it
    hako: '<ellipse class="ps" cx="20" cy="35.4" rx="15" ry="1.8"/><path d="M13 13 L33 13 L36 5.6 L16 5.6 Z" fill="#dcae72"/><path d="M5 18 L13 13 L9 7.4 L1.8 12 Z" fill="#d6a468"/>'
      + '<path d="M5 18 L13 13 H33 L27 18 Z" fill="#6e4a2a"/><path d="M27 18 L33 13 V29 L27 34 Z" fill="#a87a48"/><rect x="5" y="18" width="22" height="16" fill="#c8955a"/><path d="M27 18 L33 13 L37 16.6 L31 21.6 Z" fill="#e0b47a"/>'
      + '<path d="M16 18 v6" stroke="#ead8b0" stroke-width="2.4"/><g fill="#8a5e36" fill-opacity=".55"><ellipse cx="16" cy="29" rx="2.4" ry="2"/><circle cx="13" cy="26.4" r=".95"/><circle cx="14.8" cy="25" r=".95"/><circle cx="17.2" cy="25" r=".95"/><circle cx="19" cy="26.4" r=".95"/></g>',
    // a 座布団 seen from above a little: its face plump, its sides, a tassel at each corner, tied in the middle
    zabuton: '<ellipse class="ps" cx="20" cy="34.4" rx="16" ry="2"/><path d="M4.4 24.6 L19 31.6 L35.6 23.4 V26.4 L19 34.6 L4.4 27.6 Z" fill="#46548a"/>'
      + '<path d="M4.4 24.6 Q11 18 21 15.4 Q29 19.6 35.6 23.4 Q28 29.6 19 31.6 Q10 28.6 4.4 24.6 Z" fill="#5a6aa8"/><path d="M9 23.6 Q15 19.4 21 17.8" stroke="#fff" stroke-opacity=".3" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
      + [[4.4, 24.6], [21, 15.4], [35.6, 23.4], [19, 31.6]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.7" fill="#e6c23a"/>`).join('') + '<path d="M18.4 22.4 l2.4 2 M20.8 22.4 l-2.4 2" stroke="#e6c23a" stroke-width="1.1" stroke-linecap="round"/>',
    // a red ball, its stripe, a gold bell tied on with a ribbon
    ball: '<ellipse class="ps" cx="18" cy="35.6" rx="10.6" ry="1.8"/><circle cx="17.6" cy="23" r="11" fill="#e2574c"/><path d="M8.2 28.4 A11 11 0 0 0 27.8 27 A13 13 0 0 1 8.2 28.4 Z" fill="#b8403a"/>'
      + '<path d="M7 21 Q17.6 26 28.4 20.6" stroke="#f6d04a" stroke-width="2.4" fill="none"/><path d="M10.6 17 A8 8 0 0 1 16 13" stroke="#fff" stroke-opacity=".6" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
      + '<path d="M24.6 14.6 Q27.6 13 29 10.6" stroke="#d0453c" stroke-width="1.6" fill="none"/><circle cx="30.4" cy="8.6" r="4" fill="#e6c23a"/><path d="M28.4 9.6 h4" stroke="#9a7a1a" stroke-width=".9"/><circle cx="30.4" cy="11" r=".8" fill="#9a7a1a"/><path d="M28.6 6.6 a2.6 2.6 0 0 1 2.4 -1.2" stroke="#fff" stroke-opacity=".7" stroke-width=".8" fill="none"/>',
    // the ねこ手帳: a teal cover with a cat's face on it, its pages' edge, its band
    techo: '<ellipse class="ps" cx="20" cy="36.4" rx="12" ry="1.6"/><rect x="11" y="6" width="21" height="29" rx="2" fill="#f4ead6"/><rect x="9" y="5" width="21" height="29" rx="2" fill="#5f9a8c"/><path d="M30 8 v25" stroke="#e0d4bc" stroke-width="1"/>'
      + '<path d="M13.6 23.6 Q13 16.6 15 14 L16.6 17.4 Q19.4 16.6 22.2 17.4 L23.8 14 Q25.8 16.6 25.2 23.6 Q19.4 27.6 13.6 23.6 Z" fill="#fffaf0"/><circle cx="17.2" cy="21" r="1" fill="#3a3230"/><circle cx="21.6" cy="21" r="1" fill="#3a3230"/><path d="M18.6 23.2 q.8 .7 1.6 0" stroke="#3a3230" stroke-width=".7" fill="none"/>'
      + '<rect x="25.6" y="5" width="2.4" height="29" fill="#3f7f72"/>'
  };
  // a good's picture (40 × 40; disc: on the list's round backdrop)
  const pic = (id, disc) => (PICS[id] ? `<svg class="pic nk-pic" viewBox="0 0 40 40" data-good="${id}" aria-hidden="true">${disc ? '<circle class="pd" cx="20" cy="20" r="19"/>' : ''}${PICS[id]}</svg>` : '');

  // every line said aloud at the stall, as said, in its speaker's voice (talkLines → the generator): みお's — her nine, her greeting and
  // goodbye, a price for each good, ten treats held, the hints, all told, her lines at the boat (§8.2) —, the hero's — his four replies, an
  // order for each good, his replies at the boat, his own word to each cat and his 「また 来るね。」 (R14) —, 健二's at the boat
  function lines(add) {
    const L = K(), A = L.adopt || {};
    L.intro.forEach((l) => add('mio', l[0]));
    [L.hello, L.byeLine, L.full, L.allTold, A.ask, A.waitAns, ...(A.full || [])].forEach((l) => l && add('mio', l[0]));
    Object.values(L.picks).forEach((l) => add('hero', l[0]));
    GOODS.forEach((g) => { add('hero', orderLine(g.id)[0]); add('mio', priceLine(g.id)[0]); });
    Object.values(L.hints).forEach((hs) => hs.forEach((l) => add('mio', l[0])));
    ['leave', 'take'].forEach((k) => Object.values(A[k] || {}).forEach((l) => add('mio', l[0])));
    [A.yes, A.wait, A.later, ...Object.values(A.hero || {})].forEach((l) => l && add('hero', l[0]));
    if (A.kenji) add('kenji', A.kenji[0]);
  }
  // the test site's cat tools (2026-12-04, 町の手帳's 測試用): one action, saved, its toast's text. kind: down / up / four / five (a cat's paws, its
  // "given today" cleared — a card's mood 70 gives the next paw today; an adopted cat's change nothing), today (every paw's day and every
  // treat's), goods (every kept good, ten treats), home (the adopted back on the island, their records kept), isle5 (the island's nine not
  // adopted at five paws)
  function tool(kind, cat) {
    const nm = (id) => name(id)[0], setPaws = (id, n) => { const b = make(id); b.paws = n; b.day = ''; };
    if (kind === 'down' || kind === 'up' || kind === 'four' || kind === 'five') {
      if (!CATS[cat]) return '沒有這隻貓';
      if (adopted(cat)) return `${nm(cat)}已經是家人了（爪印 5/5）。要調爪印，請先按「認養的貓回猫島」`;
      const p = paws(cat), n = kind === 'down' ? Math.max(0, p - 1) : kind === 'up' ? Math.min(PAWS_MAX, p + 1) : kind === 'four' ? 4 : PAWS_MAX;
      setPaws(cat, n); tell();
      return `${nm(cat)}：爪印 ${n}/5${n < PAWS_MAX ? '（今天還能再拿一個）' : ''}`;
    }
    if (kind === 'today') { Object.values(S().bond).forEach((b) => { b.day = ''; }); S().fed = {}; tell(); return '清除了今天的限制：每隻貓今天都能再給爪印、再吃零食'; }
    if (kind === 'goods') {
      GOODS.filter((g) => g.kind === 'kept').forEach((g) => { S().goods[g.id] = todayStr(); });
      const dev = kotoDevice(), got = S().treats.got, short = TREATS_MAX - treats(); if (short > 0) got[dev] = (Number(got[dev]) || 0) + short;
      tell(); return `道具全拿了，零食 ${treats()} 條`;
    }
    if (kind === 'home') { const ids = home(); S().home = []; tell(); return ids.length ? `${ids.map(nm).join('、')}回猫島了（爪印還是 5 個，可以再認養）` : '沒有認養的貓在院子裡'; }
    if (kind === 'isle5') { const ids = ISLAND.filter((id) => !adopted(id)); ids.forEach((id) => setPaws(id, PAWS_MAX)); tell(); return `島上 ${ids.length} 隻貓都有 5 個爪印了（今天還能再給）`; }
    return '';
  }
  return { tool, name, rec, make, GOODS, CATS, met, meet, saw, has, treats, buy, fedToday, feed, paws, pawToday, earn, why, found, tried, triedAll, fluff, home, adopt, adopted, hint, orderLine, priceLine,
    stallOpen, talk, visit, shop, buyTap, book, turn, toPage, toggleZh, held, got, pic, PAW, lines,
    adoptTalk, familyCard };   // a cat come along as the hero leaves by boat; one come home, its card (2026-12-03, spec §8.2)
})();
// the stall's modals' buttons (data-act): a good bought, the 中文 toggle, the notebook's tabs and ‹ ›
Object.assign(ACTIONS, { 'nk-buy': (el) => NK.buyTap(el.dataset.good), 'nk-zh': () => NK.toggleZh(), 'nk-page': (el) => NK.toPage(el.dataset.cat), 'nk-turn': (el) => NK.turn(Number(el.dataset.d)) });
