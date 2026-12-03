'use strict';
// ---------- ねこの会 on 猫島 (2026-12-03: docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §3, §4, §7.3, §9) ----------
// What the hero has of the cat-care volunteer's stall and of the cats' bonds, kept in state.neko (js/40_core.js; merged by sync-core.js):
// the goods bought (six: the treats counted, the rest kept once), the treat each cat has had today, each of the thirteen cats' bond —
// 0–5 paws, at most one a day — and what has been found out about it, the cats adopted (two at most, the island's nine) and the day's
// hint. Rules only: no drawing here (the stall's talk and the notebook are the next task's). The names, prices, each cat's 最愛, dislike and
// condition, and the lines are TOWN.NK (events.js).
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
  // CATS lists them), the first of them with a hint not yet told; its next one. None left: the allTold line, id null.
  function hint() {
    const day = todayStr(), h = S().hint, line = (id, n) => ({ id, n, ja: K().hints[id][n][0], zh: K().hints[id][n][1] });
    const told = () => ({ id: null, ja: K().allTold[0], zh: K().allTold[1] });
    if (h && h.day === day) return h.id && K().hints[h.id] && K().hints[h.id][h.n] ? line(h.id, h.n) : told();
    const order = Object.keys(CATS), pick = order.filter((id) => rec(id) && (Number(rec(id).hints) || 0) < 2).sort((a, b) => paws(b) - paws(a) || order.indexOf(a) - order.indexOf(b))[0];
    if (!pick) { S().hint = { day, id: null, n: 0 }; tell(); return told(); }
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
  return { GOODS, CATS, met, meet, saw, has, treats, buy, fedToday, feed, paws, pawToday, earn, found, tried, triedAll, fluff, home, adopt, adopted, hint, orderLine, priceLine };
})();
