"""2026-12-03 (docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md; Task 1 of the plan): ねこの会 on 猫島 — what is under the
stall, before any of it is drawn. NK (js/71z_nk.js), the rules on state.neko: the six goods bought with the wallet's 円 (kept ones once, treats
up to ten, 'yen' short of 円 or with none earned), a treat a cat a day, the paws (one a day, the fifth only with the 最愛 played and the
condition met), what is found, tried and brushed, the two cats an island may send home (never a town cat), today's hint in its order; the
state's own shape (normalised, nothing a later build wrote dropped) and the two lines said at the counter, as filled.
Task 2 (§1.3, §2, §3.2, §5, §7): the stall on the quay in sight as the hero steps off 健二's boat, clear of the cats' spots; みお there 10–21
(a paper lantern by night, the table packed after 21, nothing on t9's tour); her introduction once, the notebook given, then her greeting and
four picks; buying each good (the lines said, the 円 paid, a kept one once, treats to ten, nothing with none earned); the notebook's thirteen
pages; today's hint in its order; the two modals at every size; her lines for the generator."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8842
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=90)[-1]

# a main-course account past t9 (猫島's trip) with 健二 having brought the hero over (nq_neko), as test_nade.py's: the page's helpers
# (motion reduced; to a place at an hour of the world) and an empty state.neko; yen(n) puts n 円 earned on the wallet
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place, h = 10, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };"""
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm9';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: {}, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: { t9: '2026-11-09' }, on: null }; saveState(); DAILY_CACHE = null;
  localStorage.removeItem('nq_wake'); localStorage.removeItem('nq_cruise_force'); localStorage.removeItem('nq_cruise_told'); localStorage.setItem('nq_neko', '1'); TOWN.EVENTS = [];
  """ + KIT + """
  const clean = (earned = 5000) => { state.neko = defaultState().neko; state.purse = { spent: {}, book: {} }; delete state.refunds; state.cruise.res = earned ? { t1: { yen: earned } } : {}; saveState(); };
  const bump = (cat) => { state.neko.bond[cat].day = '2000-01-01'; };
  """  # bump: yesterday's paw, a new day for it

def test_nk_rules(b):
    # the goods: each bought once with the 円 paid (a kept one 'owned' again; treats to ten, then 'full'); 'yen' short of 円 and with none
    # earned (a refund alone leaves the balance, not the earning); a treat a cat a day; one paw a day, the fifth only with both needs;
    # two cats home at most, only the island's
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}; clean(5000);
      out.ids = NK.GOODS.map((g) => [g.id, g.price, g.kind]); out.before = { has: NK.GOODS.map((g) => NK.has(g.id)), met: NK.met(), treats: NK.treats() };
      out.first = NK.GOODS.map((g) => NK.buy(g.id)); out.paid = 5000 - yenBalance(); out.again = NK.GOODS.map((g) => NK.buy(g.id)); out.after = NK.GOODS.map((g) => NK.has(g.id));
      out.treatsNow = NK.treats(); out.bought = Object.keys(state.neko.goods).sort();
      const ten = []; while (NK.treats() < 10 && ten.length < 20) ten.push(NK.buy('oyatsu')); out.ten = ten.length; out.full = NK.buy('oyatsu'); out.treats10 = NK.treats(); out.paidTen = 5000 - yenBalance();
      clean(5000); state.purse.spent.local = 4900; out.short = [NK.buy('ball'), NK.buy('oyatsu'), yenBalance()];
      clean(0); state.refunds = { local: 1000 }; out.none = [yenEarned(), yenBalance(), NK.buy('ball'), NK.has('ball')];
      clean(5000); out.feed0 = NK.feed('tora'); NK.buy('oyatsu'); NK.buy('oyatsu'); out.fed = [NK.fedToday('tora'), NK.feed('tora'), NK.fedToday('tora'), NK.treats(), NK.feed('tora'), NK.feed('mike'), NK.treats(), NK.feed('kuro')];
      state.neko.fed.tora = '2000-01-01'; out.fedYesterday = [NK.fedToday('tora'), NK.fedToday('mike')];
      clean(5000); const s = (r70, fav, cond) => ({ r70, fav, cond }); const paw = []; out.p0 = [NK.paws('tora'), NK.pawToday('tora')];
      paw.push(NK.earn('tora', s(false, true, true))); paw.push(NK.earn('tora', s(true, false, false))); out.p1 = [NK.paws('tora'), NK.pawToday('tora'), NK.earn('tora', s(true, true, true))];
      for (let i = 0; i < 3; i++) { bump('tora'); paw.push(NK.earn('tora', s(true, false, false))); }
      out.p4 = [NK.paws('tora'), NK.pawToday('tora'), NK.earn('tora', s(true, true, true))]; bump('tora');
      out.need5 = [NK.earn('tora', s(true, false, false)), NK.earn('tora', s(true, true, false)), NK.earn('tora', s(true, false, true)), NK.earn('tora', s(false, true, true)), NK.paws('tora')];
      out.last = [NK.earn('tora', s(true, true, true)), NK.paws('tora'), NK.pawToday('tora')]; bump('tora'); out.more = [NK.earn('tora', s(true, true, true)), NK.paws('tora')]; out.paw = paw; out.unknown = NK.earn('nobody', s(true, true, true));
      clean(5000); out.adopt = [NK.adopt('minato'), NK.adopt('tora'), NK.adopt('tora'), NK.adopt('mike'), NK.adopt('kuro'), NK.home(), NK.adopted('tora'), NK.adopted('kuro'), NK.adopt('sento'), NK.adopt('nobody')];
      out.homeShape = state.neko.home.map((h) => [h.id, /^\\d{4}-\\d\\d-\\d\\d$/.test(h.on)]);
      out.errs = errs; return JSON.stringify(out); })()"""))
    assert r['ids'] == [['oyatsu', 100, 'used'], ['jarashi', 300, 'kept'], ['brush', 500, 'kept'], ['hako', 200, 'kept'], ['zabuton', 800, 'kept'], ['ball', 300, 'kept']], r   # the six, in the spec's order
    assert r['before'] == {'has': [False] * 6, 'met': False, 'treats': 0}, r
    assert r['first'] == ['ok'] * 6 and r['paid'] == 2200, r   # each bought, the 円 paid (100 + 300 + 500 + 200 + 800 + 300)
    assert r['again'] == ['ok', 'owned', 'owned', 'owned', 'owned', 'owned'] and r['after'] == [True] * 6, r   # a kept good once; the treat again
    assert r['treatsNow'] == 2 and r['bought'] == ['ball', 'brush', 'hako', 'jarashi', 'zabuton'], r   # the treats counted, not kept as goods
    assert r['ten'] == 8 and r['full'] == 'full' and r['treats10'] == 10 and r['paidTen'] == 3100, r   # up to ten held (2,200 and the nine more treats at 100), then 'full' with nothing paid
    assert r['short'] == ['yen', 'ok', 0], r   # 100円 left: a 300円 ball 'yen', a 100円 treat ok
    assert r['none'] == [0, 1000, 'yen', False], r   # a refund is a balance, not an earning: none earned, none bought
    assert r['feed0'] is False and r['fed'] == [False, True, True, 1, False, True, 0, False], r   # no treat none given; once a cat a day; a treat used each
    assert r['fedYesterday'] == [False, True], r
    assert r['p0'] == [0, False] and r['paw'][0] is None and r['p1'] == [1, True, None], r   # no 70 no paw; the first with it; no second the same day
    assert r['paw'][1:] == ['paw'] * 4 and r['p4'] == [4, True, None], r   # paws 1–4 a day each with the 70
    assert r['need5'] == [None, None, None, None, 4], r   # the fifth needs the 70, the 最愛 and the condition together
    assert r['last'] == ['last', 5, True] and r['more'] == [None, 5] and r['unknown'] is None, r
    assert r['adopt'] == [False, True, False, True, False, ['tora', 'mike'], True, False, False, False], r   # two island cats; a third, a town cat, home already: no
    assert r['homeShape'] == [['tora', True], ['mike', True]] and r['errs'] == [], r

def test_nk_found_tried_fluff_and_the_days_hint(b):
    # what is found (kept), the goods tried (all six: triedAll), a brushing one a cat a day; the day's hint — the cats met in a card (a
    # bond record), the most paws first, ties as the cats are listed, a cat's second after its first, kept for the day, then the allTold line.
    # None met yet (the final review: asked straight off the boat, she said all told till midnight): the allTold line, nothing kept for the
    # day — a cat met in a card later that day, asked again: its first hint
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}; clean(5000); const H = TOWN.NK.hints, line = (id, n) => H[id][n][0];
      const n0 = NK.hint(); out.noneMet = [n0.id, n0.ja === TOWN.NK.allTold[0], NK.hint().id, state.neko.hint];
      NK.saw('kuro'); const k0 = NK.hint(); out.thenMet = [k0.id, k0.n, k0.ja === line('kuro', 0), state.neko.hint && [state.neko.hint.id, state.neko.hint.day === todayStr()], NK.hint().ja === k0.ja]; clean(5000);
      NK.found('tora', 'fav'); NK.found('tora', 'fav'); NK.found('tora', 'cond'); NK.found('tora', 'bogus'); out.found = { tora: state.neko.bond.tora, other: !!state.neko.bond.mike };
      NK.tried('ko3', 'ball'); NK.tried('ko3', 'ball'); NK.tried('ko3', 'sofa'); out.tried1 = [state.neko.bond.ko3.tried.slice(), NK.triedAll('ko3'), NK.triedAll('mike')];
      NK.GOODS.forEach((g) => NK.tried('ko3', g.id)); out.tried6 = [state.neko.bond.ko3.tried.length, NK.triedAll('ko3')];
      out.fluff = [NK.fluff('shiro'), NK.fluff('shiro'), state.neko.bond.shiro.fluff]; state.neko.bond.shiro.fluffDay = '2000-01-01'; out.fluff2 = [NK.fluff('shiro'), state.neko.bond.shiro.fluff];
      clean(5000); NK.saw('mike'); NK.saw('mike'); NK.saw('tora'); NK.saw('nobody'); out.saw = [Object.keys(state.neko.bond).sort(), state.neko.bond.mike.paws, state.neko.bond.mike.hints];
      state.neko.bond.mike.paws = 2; state.neko.bond.kuro = Object.assign({}, state.neko.bond.mike, { paws: 2 }); state.neko.bond.minato = Object.assign({}, state.neko.bond.mike, { paws: 3 });
      const h1 = NK.hint(), h1b = NK.hint(); out.day1 = [h1.id, h1.n, h1.ja === line('minato', 0), h1b.ja === h1.ja, state.neko.bond.minato.hints, state.neko.hint.id];
      const days = []; for (let d = 0; d < 7; d++) { state.neko.hint.day = '2000-01-0' + (d + 1); const h = NK.hint(); days.push([h.id, h.n]); }   // a new day each time
      out.days = days; state.neko.hint.day = '2000-02-01'; const t = NK.hint(); out.told = [t.id, t.ja === TOWN.NK.allTold[0], t.zh === TOWN.NK.allTold[1]]; const t2 = NK.hint(); out.told2 = t2.id;
      out.hints = Object.fromEntries(Object.entries(state.neko.bond).map(([k, v]) => [k, v.hints]));
      out.errs = errs; return JSON.stringify(out); })()"""))
    assert r['noneMet'] == [None, True, None, None], r   # none met in a card: nothing to tell yet, the allTold line — not kept for the day
    assert r['thenMet'] == ['kuro', 0, True, ['kuro', True], True], r   # a cat met that day, asked again: its first hint, kept for the day
    assert r['found']['tora']['fav'] and r['found']['tora']['cond'] and not r['found']['tora']['hate'] and not r['found']['other'], r   # found once kept; a made-up kind ignored
    assert r['tried1'] == [['ball'], False, False], r   # a good once; one that is no good not at all
    assert r['tried6'] == [6, True] and r['fluff'] == [True, False, 1] and r['fluff2'] == [True, 2], r   # all six tried; a 毛玉 a cat a day
    assert r['saw'] == [['mike', 'tora'], 0, 0], r   # met in a card: a record with its defaults, a made-up cat none
    assert r['day1'] == ['minato', 0, True, True, 1, 'minato'], r   # the most paws first (3), its first hint, asked again the same, kept for the day
    assert r['days'] == [['minato', 1], ['mike', 0], ['mike', 1], ['kuro', 0], ['kuro', 1], ['tora', 0], ['tora', 1]], r   # a day each: paws 3, 2 (the list's order on a tie), 0; a cat's second after its first
    assert r['told'] == [None, True, True] and r['told2'] is None, r   # all told: the line
    assert set(r['hints'].values()) == {2} and r['errs'] == [], r

def test_neko_state_is_normalised_and_what_a_later_build_wrote_is_kept(b):
    # state.neko: a fresh state has it empty; a loaded one is made well-formed (days that are days, sums that are numbers, paws 0–5, at most
    # two home, none twice, a bad hint none) and a key this build does not know — of the neko or of a cat's bond — is kept (the 1.0.34 rule)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const out = { fresh: normalizeState({}).neko };
      const n = normalizeState({ neko: { met: 5, goods: { ball: '2026-12-01', brush: 3 }, treats: { got: { A: '3', B: -2 }, used: { A: 1 } }, fed: { tora: '2026-12-02', mike: 'x' }, later: { x: 1 },
        bond: { tora: { paws: 9, day: 'nope', tried: ['ball', 'ball', 3], fav: 1, mystery: 7 }, mike: 'bad' },
        home: [{ id: 'tora', on: '2026-12-01' }, { id: 'tora', on: '2026-12-09' }, { id: 'mike' }, { id: 'kuro', on: '2026-12-03' }, 7], hint: { day: 'bad', id: 'tora', n: 0 } } }).neko;
      out.n = n; out.good = normalizeState({ neko: { hint: { day: '2026-12-03', id: 'tora', n: 1 }, home: [{ id: 'kuro', on: '2026-12-03' }] } }).neko;
      return JSON.stringify(out); })()"""))
    assert r['fresh'] == {'met': '', 'goods': {}, 'treats': {'got': {}, 'used': {}}, 'fed': {}, 'bond': {}, 'home': [], 'hint': None}, r
    n = r['n']
    assert n['met'] == '' and n['goods'] == {'ball': '2026-12-01'} and n['treats'] == {'got': {'A': 3, 'B': 0}, 'used': {'A': 1}} and n['fed'] == {'tora': '2026-12-02'}, n
    assert n['later'] == {'x': 1}, n   # a key of a later build kept
    assert list(n['bond']) == ['tora'] and n['bond']['tora'] == {'paws': 5, 'day': '', 'fav': False, 'hate': False, 'cond': False, 'tried': ['ball'], 'fluff': 0, 'fluffDay': '', 'hints': 0, 'mystery': 7}, n
    assert n['home'] == [{'id': 'tora', 'on': '2026-12-01'}, {'id': 'mike', 'on': ''}] and n['hint'] is None, n   # two, the first of each, none twice
    assert r['good']['hint'] == {'day': '2026-12-03', 'id': 'tora', 'n': 1} and r['good']['home'] == [{'id': 'kuro', 'on': '2026-12-03'}], r

def test_nk_lines_at_the_counter_as_filled(b):
    # the hero's order and みお's price line: the good's name in 「…を ください。」 (the treat's own 「おやつを 一本 ください。」), the price read
    # out as the menus' keepers read it, its Chinese with 日圓
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const out = {}; NK.GOODS.forEach((g) => { out[g.id] = [NK.orderLine(g.id), NK.priceLine(g.id)]; }); out.none = [NK.orderLine('sofa'), NK.priceLine('sofa')];
      return JSON.stringify(out); })()"""))
    assert r['oyatsu'] == [['おやつを {一本|いっぽん} ください。', '請給我一條零食。'], ['はい、{100円|ひゃくえん}です。どうぞ。', '好的，100 日圓。請拿去。']], r
    assert r['zabuton'] == [['{座布団|ざぶとん|坐墊}を ください。', '請給我坐墊。'], ['はい、{800円|はっぴゃくえん}です。どうぞ。', '好的，800 日圓。請拿去。']], r
    assert r['hako'][0] == ['{段|だん|紙箱}ボール{箱|ばこ}を ください。', '請給我紙箱。'] and r['hako'][1][0] == 'はい、{200円|にひゃくえん}です。どうぞ。', r
    assert r['brush'][1][0] == 'はい、{500円|ごひゃくえん}です。どうぞ。' and r['ball'][1][0] == 'はい、{300円|さんびゃくえん}です。どうぞ。', r   # 300: the sound change
    assert r['none'] == [None, None], r

# Task 2: the talk on the page (its line, readings left out; the hero's replies with where each leads; on a tap; one picked and said), the
# stall's button and a visit to it (tapped: the hero over to the front of its table, her talk), anything open shut; t9's group at a stop on
# the island (as test_nade.py's TOUR9)
NKKIT = """const text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.replace(/\\s+/g, ' ').trim(); };
  const plain = (s) => s.replace(/\\{([^|}]+)\\|[^}]+\\}/g, '$1');
  const until = async (f, ms = 8000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(40); return f(); };
  const card = () => document.querySelector('.talk-card'), said = () => text(card() && card().querySelector('.talk-ja'));
  const replies = () => [...document.querySelectorAll('.talk-card [data-choose]')].map((x) => x.dataset.go + ':' + text(x));
  const on = async () => { const c = card(); document.querySelector('.talk').click(); await until(() => card() !== c, 2000); await wait(30); };
  const press = (el) => { if (!el) throw new Error('nothing there to tap'); const q = el.getBoundingClientRect(), hit = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2);
    if (!hit || !el.contains(hit)) throw new Error('a finger at its middle lands on ' + (hit ? hit.tagName + '.' + hit.getAttribute('class') : 'nothing'));
    hit.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window })); };   // a finger's tap: on what is there (an icon's or a drawing's part too)
  const stall = () => y() && y().querySelector('.use-btn[data-use="nkStall"]');
  const visit = async () => { press(stall()); await until(() => card(), 6000); await wait(60); };
  const pick = async (go) => { press(document.querySelector(`.talk-card [data-go="${go}"]`)); await wait(60); const me = said(); await on(); return me; };
  const popup = () => document.querySelector('.got.nk-got');
  const shut = () => { TALK.close(); document.querySelectorAll('.got').forEach((g) => g.remove()); closeModal(); };
  const R = (e) => { if (!e) return null; const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom].map((v) => Math.round(v * 10) / 10); };"""
TOUR9 = """const tour9 = (sid) => { CRUISE.skipTo('t9'); const t = TOWN.CRUISE.TRIPS.find((x) => x.id === 't9'), k = t.stops.findIndex((s) => s.id === sid);
    state.cruise.on = { trip: 't9', step: k, stop: sid, place: 'nekojima', score: Object.fromEntries(t.stops.slice(0, k).flatMap((s) => s.lines.filter((l) => !Array.isArray(l)).map((l, j) => [s.id + '.' + j, 0]))) };
    saveState(); return CRUISE.bound('nekojima'); };"""
SIZES = [(320, 568, True), (360, 640, True), (375, 667, True), (390, 844, True), (430, 932, True), (768, 1024, False), (1280, 800, False), (844, 390, True)]
OVERRIDE = "const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));"
MOTION = FRESH.replace(OVERRIDE, "")   # the cats about walk (NEKO's strolls): motion as the page has it
assert OVERRIDE in FRESH and MOTION != FRESH

def test_the_stall_is_seen_off_the_boat(b):
    # spec §2: off 健二's boat at 12:00 (NEKO.ride from the harbour), on a 390 × 844 phone and at 1280 × 800, the stall's button is on the
    # screen and a finger at its middle lands on it (not on みお, a cat or 健二); the stall stands in the hero's way (a walk block) and no
    # cat's spot — home or its own — is within 60 px of that block, nor the bench's or the low crates' block, nor a bollard's foot
    for w, h, mobile in [(390, 844, True), (1280, 800, False)]:
        r = json.loads(b.run([("metrics", (w, h, mobile)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
            clean(5000); await go('harbor', 12); NEKO.ride('nekojima'); await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(500);
            const bt = stall(), q = R(bt), mid = q && [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2], hit = mid && document.elementFromPoint(mid[0], mid[1]);
            const blk = NEKO.STALL && NEKO.STALL.block, gap = (X, Y) => Math.hypot(Math.max(blk[0] - X, 0, X - blk[1]), Math.max(blk[2] - Y, 0, Y - blk[3]));
            const spots = blk ? Object.entries(NEKO.SPOTS).flatMap(([id, ss]) => ss.map((s) => [id, s[0], s[1], Math.round(gap(s[0] - 600, 370 - s[1]))])).concat(Object.entries(NEKO.CAT_AT).map(([id, c]) => [id, c[0], c[1], Math.round(gap(c[0] - 600, 370 - c[1]))])) : [];
            return JSON.stringify({ vw: innerWidth, vh: innerHeight, place: y().dataset.place, btn: q, hit: hit ? [hit.tagName, hit.className, hit.dataset ? hit.dataset.use || hit.dataset.npc || '' : ''] : null, mine: Boolean(bt && hit && bt.contains(hit)),
              things: blk ? NEKO.BLOCKS.map((k) => Math.round(Math.hypot(Math.max(0, k[0] - blk[1], blk[0] - k[1]), Math.max(0, k[2] - blk[3], blk[2] - k[3])))).concat(NEKO.BOLLARDS.map((x) => Math.round(gap(x - 600, 370 - (NEKO.F + 14))))) : [],
              blocked: blk ? walkBlocks('nekojima').some((k) => JSON.stringify(k) === JSON.stringify(blk)) : false, near: spots.filter((s) => s[3] < 60), errs }); })()""")], timeout=120)[-1])
        assert r['place'] == 'nekojima' and r['btn'], (w, h, r)
        x0, y0, x1, y1 = r['btn']
        assert x0 >= 0 and y0 >= 0 and x1 <= r['vw'] and y1 <= r['vh'], (w, h, 'the stall off the screen', r)
        assert r['mine'], (w, h, 'a finger at its middle lands elsewhere', r)
        assert r['blocked'] and r['near'] == [], (w, h, r)   # walked round; no cat's spot within 60 px of it
        assert len(r['things']) == 4 and min(r['things']) >= 60, (w, h, r)   # the bench, the low crates, the two bollards 60 px and more off
        assert r['errs'] == [], r

def test_mio_is_there_10_to_21(b):
    # spec §1.4, §2: みお behind her table 10:00–21:00 (12:00), a paper lantern hung at the table's corner by night (19:30), none in sight by
    # day; at 21:30 she is gone and the table packed under its cover (still there, still in the way); with t9's group on the island no stall
    # at all, no みお, nothing in the way, no button (t9 as it was)
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + TOUR9 + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      clean(5000); const look = () => { const s = y().querySelector('.nk-stall'), t = y().querySelector('.nk-table'), l = y().querySelector('.nk-lamp .nk-lantern');
        return { mio: Boolean(y().querySelector('.npc-mio')), stall: Boolean(s), open: Boolean(y().querySelector('.nk-stall.nk-open')), packed: Boolean(y().querySelector('.nk-stall.nk-packed')),
          lamp: Boolean(l && l.getBoundingClientRect().width > 0), table: R(t), lampAt: R(l), btn: Boolean(stall()), blocks: walkBlocks('nekojima').length, opened: NK.stallOpen() }; };
      await go('nekojima', 12); const noon = look(); await go('nekojima', 19.5, 'night'); const eve = look(); await go('nekojima', 21.5, 'night'); const late = look();
      await go('nekojima', 9); const morning = look();
      const bound = tour9('jinja'); await go('nekojima', 12); const tour = look();
      return JSON.stringify({ noon, eve, late, morning, bound, tour, errs }); })()"""))
    noon, eve, late, morning, tour = r['noon'], r['eve'], r['late'], r['morning'], r['tour']
    assert noon['mio'] and noon['open'] and not noon['packed'] and not noon['lamp'] and noon['btn'] and noon['blocks'] == 3 and noon['opened'], noon   # by day: she and her table, no lantern
    assert eve['mio'] and eve['open'] and eve['lamp'] and eve['opened'], eve   # 19:30: the lantern up
    t, l = eve['table'], eve['lampAt']
    lx = (l[0] + l[2]) / 2
    assert t[0] - 2 <= lx <= t[0] + (t[2] - t[0]) * 0.3 and l[3] <= t[1] + 2, eve   # hung at its left corner, over the table
    assert not late['mio'] and late['packed'] and not late['open'] and not late['lamp'] and late['blocks'] == 3 and not late['opened'], late   # 21:30: packed up, she is gone
    assert not morning['mio'] and morning['packed'] and not morning['opened'], morning   # before 10 as after 21
    assert r['bound'] and not tour['mio'] and not tour['stall'] and not tour['btn'] and tour['blocks'] == 2 and not tour['opened'], tour   # t9's tour: none of it
    assert r['errs'] == [], r

def test_her_introduction_once_then_her_picks(b):
    # spec §1.3, §7.1, §7.2: the first time, a tap on the stall walks the hero to the front of its table and みお says her nine lines (in her
    # voice) — then the notebook's popup (「獲得 ねこ手帳」) and she is met today; a tap on her afterwards is the same as on her stall: her
    # greeting and the hero's four replies, in their order; 「ちょっと よっただけです。」 said, her 「また いつでも どうぞ。」 and the talk ends
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      clean(5000); await go('nekojima', 12); const spoken = [], realS = speakAs; speakAs = (who, ja, cry) => { spoken.push([who, ja]); return realS(who, ja, cry); };
      const before = NK.met(); await visit(); const at = [Math.round(yh.X), Math.round(yh.Y)], name = text(card() && card().querySelector('.talk-name'));
      const lines = []; for (let i = 0; i < 14 && card(); i++) { lines.push(said()); await on(); }
      await until(() => popup(), 3000); const got = text(popup() && popup().querySelector('.got-text')), art = Boolean(popup() && popup().querySelector('.got-art svg')), met = state.neko.met;
      popup().click(); await until(() => !popup(), 2000);
      press(y().querySelector('.npc-mio')); await until(() => card(), 6000); await wait(60);
      const hello = said(), picks = replies(), at2 = [Math.round(yh.X), Math.round(yh.Y)], bye = await pick('bye'), last = said(); await on(); const after = Boolean(card());
      speakAs = realS; return JSON.stringify({ before, at, name, lines, got, art, met, today: todayStr(), hello, picks, at2, bye, last, after, spoken, front: NEKO.STALL && NEKO.STALL.front, errs }); })()"""))
    nk = json.loads(ev(b, "JSON.stringify(TOWN.NK)"))
    plain = lambda s: __import__('re').sub(r'\{([^|}]+)\|[^}]+\}', r'\1', s)
    assert r['before'] is False and r['name'].startswith('藤井 みお'), r
    assert r['lines'] == [plain(l[0]) for l in nk['intro']], r['lines']   # her nine lines, in order
    assert r['at'] == r['front'] and r['at2'] == r['front'], r   # the hero at the front of her table both times
    assert r['got'].startswith('獲得') and 'ねこ手帳' in r['got'] and r['art'] and r['met'] == r['today'], r   # the notebook given; met today
    assert ['mio', nk['intro'][0][0]] in r['spoken'] and ['mio', nk['intro'][8][0]] in r['spoken'], r['spoken'][:3]   # in her voice
    assert r['hello'] == plain(nk['hello'][0]), r
    assert r['picks'] == [f"{k}:{plain(nk['picks'][k][0])}" for k in ('goods', 'book', 'hint', 'bye')], r['picks']   # §7.2's order
    assert r['bye'] == plain(nk['picks']['bye'][0]) and r['last'] == plain(nk['byeLine'][0]) and r['after'] is False, r
    assert r['errs'] == [], r

def test_buying_the_goods(b):
    # spec §3.2: her pick 「おもちゃを 見せて ください。」 opens the goods list; each row tapped — the list shuts, the hero's order and her price
    # (its reading over it, coins), the 円 paid; a kept good's popup (獲得 and its name), the treats' toast (おやつ ×n). Bought, a kept good's
    # row says もってる and takes no tap; ten treats held, the hero's order and her 「おやつは もう たくさん ありますよ。」, nothing paid. With no
    # 円 ever earned every row is shut and the menus' own note says how to earn some
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      clean(5000); state.neko.met = todayStr(); saveState(); await go('nekojima', 12);
      await visit(); await pick('goods'); const listed = [...document.querySelectorAll('#modalRoot .nk-item')].map((e) => e.dataset.good), title = text(document.querySelector('#modalRoot .modal-title'));
      const purse = text(document.querySelector('#modalRoot .mc-purse')), out = {};
      for (const g of NK.GOODS) {
        if (!document.querySelector('#modalRoot .nk-item')) NK.shop();
        const paid0 = yenSpent(), row = document.querySelector(`#modalRoot .nk-item[data-good="${g.id}"]`), price = text(row.querySelector('.mc-price')), rt = [...row.querySelectorAll('.mc-price small')].map((e) => e.textContent);
        press(row); await until(() => card(), 3000); await wait(40); const shut0 = !document.querySelector('#modalRoot .modal');
        const order = said(); await on(); const keeper = said(), reading = [...card().querySelectorAll('.talk-ja rt')].map((e) => e.textContent), coins = paid0;
        await on(); await wait(150); const p = popup(), toastT = document.getElementById('toast').textContent;
        out[g.id] = { shut0, order, keeper, reading, rt, price, paid: yenSpent() - paid0, popup: p ? text(p.querySelector('.got-text')) : null, art: Boolean(p && p.querySelector('.got-art svg')), toast: toastT };
        if (p) { p.click(); await until(() => !popup(), 2000); }
      }
      NK.shop(); const rows = Object.fromEntries([...document.querySelectorAll('#modalRoot .nk-item')].map((e) => [e.dataset.good, [e.disabled, text(e)]]));
      while (NK.treats() < 10) NK.buy('oyatsu'); const paid10 = yenSpent(); NK.shop(); const ten = document.querySelector('#modalRoot .nk-item[data-good="oyatsu"]'), tenOff = ten.disabled;
      press(ten); await until(() => card(), 3000); await wait(40); const fullOrder = said(); await on(); const fullLine = said(); await on(); const full = { order: fullOrder, line: fullLine, paid: yenSpent() - paid10, treats: NK.treats(), off: tenOff };
      shut(); clean(0); state.neko.met = todayStr(); saveState(); NK.shop(); const none = { note: text(document.querySelector('#modalRoot .mc-none')), rows: [...document.querySelectorAll('#modalRoot .nk-item')].map((e) => e.disabled) };
      shut(); return JSON.stringify({ listed, title, purse, out, rows, full, none, errs }); })()"""))
    nk = json.loads(ev(b, "JSON.stringify({ nk: TOWN.NK, lines: NK.GOODS.map((g) => [g.id, NK.orderLine(g.id), NK.priceLine(g.id), YEN.reading(g.price)]) })"))
    plain = lambda s: __import__('re').sub(r'\{([^|}]+)\|[^}]+\}', r'\1', s)
    assert r['listed'] == ['oyatsu', 'jarashi', 'brush', 'hako', 'zabuton', 'ball'] and r['title'] == 'ねこの会' and '5,000' in r['purse'], r   # her pick: the list, the wallet in its head
    price = {'oyatsu': 100, 'jarashi': 300, 'brush': 500, 'hako': 200, 'zabuton': 800, 'ball': 300}
    for gid, order, keeper, reading in nk['lines']:
        o = r['out'][gid]
        assert o['shut0'] and o['order'] == plain(order[0]) and o['keeper'] == plain(keeper[0]), (gid, o)   # the list shut; the hero's order, her price
        assert reading in o['reading'] and o['rt'] == [reading] and o['paid'] == price[gid], (gid, o)   # the price read over it (talk and row); paid
        if gid == 'oyatsu':
            assert o['popup'] is None and o['toast'] == 'おやつ ×1', (gid, o)   # the treats: a toast
        else:
            assert o['popup'] and o['popup'].startswith('獲得') and o['art'], (gid, o)   # a kept good: its popup
    for gid in price:
        off, label = r['rows'][gid]
        if gid == 'oyatsu':
            assert off is False and 'もってる' not in label, (gid, r['rows'])   # treats: again
        else:
            assert off is True and 'もってる' in label, (gid, r['rows'])   # kept: once
    f = r['full']
    assert f['off'] is False and f['order'] == plain(nk['nk']['order']['oyatsu'][0]) and f['line'] == plain(nk['nk']['full'][0]) and f['paid'] == 0 and f['treats'] == 10, f   # ten held: her line, nothing paid
    assert r['none']['note'] == '錢包裡還沒有円。帶一趟郵輪導覽，就能拿到導遊費。' and r['none']['rows'] == [True] * 6, r['none']   # no 円 earned: all shut, YEN's note
    assert r['errs'] == [], r

def test_the_goods_list_comes_back_after_a_purchase(b):
    # the screen review round 2 (item 3): a row bought — the list shut for the hero's order and her price (or, ten treats held, her 「もう
    # たくさん」) as ever, then the goods list again as it is now: the wallet down by the price, a kept good's row もってる, the treats' ×n; 中文
    # as it was as the row was tapped; till × — a kept good's 獲得 over it (a finger on a row finds the popup), tapped away the list under it as
    # it was; the treats' toast. Past her hours as the talk ends (21:00): no list, みお gone and her table packed at once — the 獲得 all the same
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}, row = (g) => document.querySelector(`#modalRoot .nk-item[data-good="${g}"]`);
      const list = () => { const m = document.querySelector('#modalRoot .nk-shop'); if (!m) return null;
        return { purse: text(document.querySelector('#modalRoot .mc-purse')), jarashi: text(row('jarashi')), jaOff: row('jarashi').disabled, held: text(row('oyatsu').querySelector('.nk-held')),
          zh: m.classList.contains('zh'), pressed: document.querySelector('#modalRoot .zh-btn').getAttribute('aria-pressed') }; };
      const onRow = () => { const e = row('ball'); if (!e) return null; const q = e.getBoundingClientRect(), h = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2); return !h ? null : h.closest('.got') ? 'popup' : e.contains(h) ? 'list' : 'other'; };
      const shown = () => { const t = document.getElementById('toast'); return t.classList.contains('show') ? t.textContent : ''; };
      // a row tapped: the talk (the list meanwhile), its two lines, then what is up as it ends
      const buy = async (g) => { if (!row(g)) return { missing: g, after: null }; press(row(g)); await until(() => card(), 3000); await wait(40); const during = { list: list(), modal: modalOpen() }, lines = [said()]; await on(); lines.push(said()); await on(); await wait(150);
        return { during, lines, after: list(), popup: Boolean(document.querySelector('.got.nk-got')), on: onRow(), toast: shown() }; };
      const away = async () => { const p = document.querySelector('.got.nk-got'); if (p) { p.click(); await until(() => !document.querySelector('.got'), 2000); await wait(60); } };
      clean(5000); state.neko.met = todayStr(); saveState(); await go('nekojima', 12);
      await visit(); await pick('goods'); out.first = list();
      out.teaser = await buy('jarashi'); await away(); out.teaser.then = { list: list(), on: onRow() };
      out.treat = await buy('oyatsu');
      if (list()) press(document.querySelector('#modalRoot .zh-btn')); await wait(40); out.zhOn = list(); out.ball = await buy('ball'); await away();
      while (NK.treats() < 10) NK.buy('oyatsu'); const paid = yenSpent(); closeModal(); NK.shop(); await wait(40);
      out.full = await buy('oyatsu'); Object.assign(out.full, { paid: yenSpent() - paid, held10: NK.treats(), line: plain(TOWN.NK.full[0]) });
      closeModal(); await wait(60);
      // 20:58, her hours ending: the box bought, and 21:00 as the talk ends
      await go('nekojima', 20.98); const y0 = y(); await visit(); await pick('goods');
      press(row('hako')); await until(() => card(), 3000); await wait(40); TOWNEV.clock = { h: 21.0, day: new Date(2026, 10, 10) }; await on(); await on();
      await until(() => y() !== y0, 1500); await wait(120);
      out.late = { list: list(), modal: modalOpen(), redrawn: y() !== y0, mio: Boolean(y().querySelector('.npc-mio')), packed: Boolean(y().querySelector('.nk-stall.nk-packed')), popup: Boolean(document.querySelector('.got.nk-got')), had: NK.has('hako') };
      shut(); out.errs = errs; return JSON.stringify(out); })()"""))
    f = r['first']
    assert f and '5,000' in f['purse'] and 'もってる' not in f['jarashi'] and not f['jaOff'] and f['held'] == '' and not f['zh'], f
    t = r['teaser']
    assert t['during'] == {'list': None, 'modal': False} and len(t['lines']) == 2, t   # shut for the talk, as ever
    a = t['after']
    assert a and 'もってる' in a['jarashi'] and a['jaOff'] and '4,700' in a['purse'], t   # the list again: the teaser had, the wallet 300 down
    assert t['popup'] and t['on'] == 'popup', t   # its 獲得 over the list
    assert t['then'] == {'list': a, 'on': 'list'}, t['then']   # tapped away: the list under it as it was
    tr = r['treat']
    assert tr['during']['list'] is None and tr['after'] and tr['after']['held'] == '×1' and '4,600' in tr['after']['purse'] and tr['toast'] == 'おやつ ×1' and not tr['popup'], tr   # the list back with ×1
    assert r['zhOn']['zh'] and r['zhOn']['pressed'] == 'true', r['zhOn']
    bl = r['ball']
    assert bl['after'] and bl['after']['zh'] and bl['after']['pressed'] == 'true' and '4,300' in bl['after']['purse'] and bl['popup'], bl   # 中文 as it was
    fu = r['full']
    assert fu['lines'][1] == fu['line'] and fu['paid'] == 0 and fu['held10'] == 10 and fu['after'] and fu['after']['held'] == '×10' and not fu['popup'], fu   # her line, then the list
    l = r['late']
    assert l == {'list': None, 'modal': False, 'redrawn': True, 'mio': False, 'packed': True, 'popup': True, 'had': True}, l   # past her hours: no list, she is gone
    assert r['errs'] == [], r['errs']

def test_the_notebook(b):
    # spec §5: the notebook's thirteen pages in the cats' order (its tabs, and ‹ › through them); a cat never met in a card only 「？」 and its
    # place; one met — its face, its name, five paws (as many filled as it has), its 最愛 「？？？」 till found, then its picture (だいきち's
    # 座布団), its dislike, what she told of it (✓ once met), its 毛玉; a cat come home its 家族 line by the day it came, the yard its place
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      clean(5000); state.neko.met = todayStr(); saveState(); await go('nekojima', 12);
      const page = () => document.querySelector('#modalRoot .nk-sheet'), cur = () => (page() || {}).dataset && page().dataset.cat;
      NK.book(); const tabs = [...document.querySelectorAll('#modalRoot .nk-tab')].map((t) => [t.dataset.cat, text(t)]), order = [cur()];
      for (let i = 0; i < 12; i++) { press(document.querySelector('#modalRoot .nk-turn[data-d="1"]')); await wait(20); order.push(cur()); }
      const lastNext = document.querySelector('#modalRoot .nk-turn[data-d="1"]').disabled;
      const unmet = {}; for (const id of Object.keys(NK.CATS)) { NK.book(id); unmet[id] = { cat: cur(), text: text(page()), face: Boolean(page().querySelector('.nk-face svg')) }; }
      NK.saw('tora'); const met0 = (NK.book('tora'), { text: text(page()), fav: text(page().querySelector('.nk-fav')), face: Boolean(page().querySelector('.nk-face svg')), paws: page().querySelectorAll('.nk-paw').length, filled: page().querySelectorAll('.nk-paw.on').length });
      state.neko.bond.tora.paws = 2; NK.found('tora', 'fav'); NK.book('tora'); const fav = { pic: [...page().querySelectorAll('.nk-fav [data-good]')].map((e) => e.dataset.good), filled: page().querySelectorAll('.nk-paw.on').length, hate: text(page().querySelector('.nk-hate')) };
      NK.found('tora', 'hate'); state.neko.bond.tora.hints = 2; NK.found('tora', 'cond'); state.neko.bond.tora.fluff = 3; NK.book('tora');
      const more = { hate: [...page().querySelectorAll('.nk-hate [data-good]')].map((e) => e.dataset.good), tip: text(page().querySelector('.nk-tip dd')), done: Boolean(page().querySelector('.nk-tip .nk-ok')), fluff: text(page().querySelector('.nk-fluff')), family: page().querySelector('.nk-family') };
      NK.saw('ko3'); NK.GOODS.forEach((g) => NK.tried('ko3', g.id)); NK.book('ko3'); const ko3 = { fav: text(page().querySelector('.nk-fav')), hate: text(page().querySelector('.nk-hate')) };
      NK.saw('mike'); state.neko.home = [{ id: 'mike', on: '2026-12-03' }]; saveState(); NK.book('mike'); const home = text(page().querySelector('.nk-family .nk-fam'));
      // its place, and the Chinese line under its name and place (shown with 中文 on), with 中文 off and on
      const at = () => { const w = page().querySelector('.nk-where'), z = page().querySelector('.nk-name + .nk-zh'), q = w.getBoundingClientRect();
        return { ja: text(w), rt: [...w.querySelectorAll('rt')].map((e) => e.textContent).join(), zh: z ? z.textContent : '', zhShown: Boolean(z) && getComputedStyle(z).display !== 'none', under: Boolean(z) && z.getBoundingClientRect().top >= q.bottom - 1 }; };
      const homeAt = at(); NK.toggleZh(); homeAt.on = at(); NK.toggleZh();
      const kt = document.querySelector('#modalRoot .nk-tab[data-cat="kuro"]'); kt.scrollIntoView({ block: 'nearest', inline: 'nearest' }); press(kt); await wait(20); const tabbed = cur();
      shut(); return JSON.stringify({ tabs, order, lastNext, unmet, met0, fav, more: Object.assign(more, { family: Boolean(more.family) }), ko3, home, homeAt, yard: TOWN.NK.yard || null, tabbed, names: TOWN.NADE.name, places: Object.fromEntries(Object.entries(NADE.CATS).map(([id, c]) => [id, TOWNEV.PLACE_NAME[c.place]])), tip: TOWN.NK.hints.tora[1][0], errs }); })()"""))
    ids = ['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3', 'minato', 'sento', 'kominkan', 'yudori']
    plain = lambda s: __import__('re').sub(r'\{([^|}]+)\|[^}]+\}', r'\1', s)
    assert [t[0] for t in r['tabs']] == ids and all(t[1] == '？' for t in r['tabs']), r['tabs']   # thirteen tabs in order; none met yet: 「？」
    assert r['order'] == ids and r['lastNext'] is True, r['order']   # › through them in order, none past the last
    for cid, u in r['unmet'].items():
        assert u['cat'] == cid and '？' in u['text'] and r['places'][cid] in u['text'] and r['names'][cid][0] not in u['text'] and not u['face'], (cid, u)   # 「？」 and its place only
    m = r['met0']
    assert r['names']['tora'][0] in m['text'] and m['face'] and m['paws'] == 5 and m['filled'] == 0 and '？？？' in m['fav'], m   # met: its face and name, five paws, its 最愛 not yet found
    assert r['fav']['pic'] == ['zabuton'] and r['fav']['filled'] == 2 and '？？？' in r['fav']['hate'], r['fav']   # found: the 座布団; two paws filled
    mo = r['more']
    assert mo['hate'] == ['jarashi'] and mo['tip'].startswith(plain(r['tip'])) and mo['done'] and '3' in mo['fluff'] and mo['family'] is False, mo   # its dislike, her hint (✓ met), three 毛玉
    assert 'なし' in r['ko3']['hate'] and 'ぜんぶ' in r['ko3']['fav'], r['ko3']   # ぶち, all six tried: no dislike, loves them all
    assert r['home'] == '12月3日に 家族に なりました', r['home']   # come home on 12-03
    # its place the yard now, where it lives (the final review: it read 猫島) — in Japanese, うちの 庭 with its reading (TOWN.NK.yard; the
    # screen review: 院子, the map's Chinese, sat among the page's Japanese places), 我家院子 under it with 中文 on
    ha, yd = r['homeAt'], r['yard']
    assert yd == ['うちの {庭|にわ}', '我家院子'] and r['places']['mike'] == '猫島', r
    assert ha['ja'] == plain(yd[0]) and ha['rt'] == 'にわ' and '院子' not in ha['ja'] and not ha['zhShown'] and '我家院子' in ha['zh'], ha
    assert ha['on']['ja'] == ha['ja'] and ha['on']['zhShown'] and ha['on']['zh'] == r['names']['mike'][1] + '・' + yd[1] and ha['on']['under'], ha
    assert r['tabbed'] == 'kuro' and r['errs'] == [], r

def test_todays_hint(b):
    # spec §7.3: her pick 「ねこの こと、教えて ください。」 — today's hint, the same asked again the same day; of the cats met in a card the one
    # with the most paws first (しお 3, ミケ 2, だいきち 0), a cat's 最愛 hint before its second, one a day; all told: her allTold line
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      clean(5000); state.neko.met = todayStr(); ['mike', 'minato', 'tora'].forEach((c) => NK.saw(c)); state.neko.bond.mike.paws = 2; state.neko.bond.minato.paws = 3; saveState(); await go('nekojima', 12);
      const ask = async () => { await visit(); const me = await pick('hint'), her = said(); await on(); return [me, her, Boolean(card())]; };
      const first = await ask(), again = await ask(), days = [];
      for (let d = 0; d < 6; d++) { state.neko.hint.day = '2000-01-0' + (d + 1); days.push((await ask())[1]); }
      shut(); return JSON.stringify({ first, again, days, H: TOWN.NK.hints, ask: TOWN.NK.picks.hint[0], told: TOWN.NK.allTold[0], errs }); })()"""))
    plain = lambda s: __import__('re').sub(r'\{([^|}]+)\|[^}]+\}', r'\1', s)
    H = r['H']
    assert r['first'] == [plain(r['ask']), plain(H['minato'][0][0]), False], r['first']   # the most paws first, its 最愛 hint; the talk over
    assert r['again'][1] == r['first'][1], r   # the same again today
    assert r['days'] == [plain(x) for x in (H['minato'][1][0], H['mike'][0][0], H['mike'][1][0], H['tora'][0][0], H['tora'][1][0], r['told'])], r['days']   # a new one each day, then all told
    assert r['errs'] == [], r

def test_the_modals_fit_every_size(b):
    # global sizes: the goods list and the notebook (its fullest page: an adopted cat, all of it found) at the eight sizes — their buttons
    # (the 中文 toggle, the close button; the notebook's tabs and ‹ ›) and every row on the screen from the start; with 中文 on, their
    # buttons still in sight and the head on one line (the rows may scroll up and down under them on a small phone); nothing ever scrolls
    # sideways (the page, the modal's body)
    measure = """(async () => { await new Promise((q) => setTimeout(q, 120)); const R = (e) => { if (!e) return null; const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom].map((v) => Math.round(v * 10) / 10); };
      const m = document.querySelector('#modalRoot .modal'), body = document.querySelector('#modalRoot .modal-body'), zb = document.querySelector('#modalRoot [data-act="nk-zh"]');
      return JSON.stringify({ vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, side: body ? body.scrollWidth - body.clientWidth : 99, modal: R(m), body: R(body),
        head: [...document.querySelectorAll('#modalRoot .modal-head :is(.modal-title, .mc-purse, [data-act="nk-zh"])')].map((e) => Math.round(e.getBoundingClientRect().height)),
        rows: [...document.querySelectorAll('#modalRoot :is(.nk-item, .nk-row, .nk-family)')].map(R), ctl: [...document.querySelectorAll('#modalRoot :is(.nk-turn, .nk-tabs, [data-act="nk-zh"], .modal-head [data-act="close-modal"])')].map(R),
        on: zb ? zb.getAttribute('aria-pressed') : null }); })()"""
    shop = "(async () => { closeModal(); NK.shop(); return 1; })()"
    book = "(async () => { closeModal(); NK.book('tora'); return 1; })()"
    steps = [("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + NKKIT + """ clean(5000); state.neko.met = todayStr(); NK.saw('tora'); Object.assign(state.neko.bond.tora, { paws: 5, fav: true, hate: true, cond: true, hints: 2, fluff: 12 });
        state.neko.home = [{ id: 'tora', on: '2026-12-03' }]; NK.buy('brush'); NK.buy('oyatsu'); saveState(); await go('nekojima', 12); return 1; })()""")]
    for w, h, mobile in SIZES:
        for open_ in (shop, book):
            steps += [("metrics", (w, h, mobile)), ("eval", open_), ("eval", measure), ("tap", "(() => { const q = document.querySelector('#modalRoot [data-act=\"nk-zh\"]').getBoundingClientRect(); return [(q.left + q.right) / 2, (q.top + q.bottom) / 2]; })()"), ("eval", measure)]
    out = b.run(steps, timeout=180)   # the evals' values: the set-up's, then each modal's opening and its two measures
    inside = lambda x, q: q and q[0] >= -0.5 and q[1] >= -0.5 and q[2] <= x['vw'] + 0.5 and q[3] <= x['vh'] + 0.5
    k = 1
    for w, h, _ in SIZES:
        for name in ('shop', 'book'):
            first, on = json.loads(out[k + 1]), json.loads(out[k + 2]); k += 3
            assert on['on'] == 'true', (w, h, name, '中文 took no tap', on)
            assert len(first['rows']) == (6 if name == 'shop' else 5) and len(first['ctl']) == (2 if name == 'shop' else 5), (w, h, name, first)
            for x in (first, on):
                assert x['vw'] == w and x['sw'] <= w and x['side'] <= 1, (w, h, name, 'sideways', x)
                assert inside(x, x['modal']) and all(inside(x, q) for q in x['ctl']), (w, h, name, 'a button off the screen', x)
                assert max(x['head']) <= 40, (w, h, name, 'its head wrapped', x)   # the title, the wallet, 中文 each on one line
            seen = lambda q: q[0] >= first['body'][0] - 0.5 and q[1] >= first['body'][1] - 0.5 and q[2] <= first['body'][2] + 0.5 and q[3] <= first['body'][3] + 0.5
            assert all(seen(q) for q in first['rows']), (w, h, name, 'a row out of sight from the start', first)   # in the modal's body as shown, not scrolled off

def test_her_lines_reach_talkLines(b):
    # every line said aloud at the stall, filled as said, for the generator (talkLines), in its speaker's voice: みお's (her nine, her greeting,
    # her goodbye, a price for each good, ten treats held, the twenty-six hints, all told, her adoption lines), the hero's (his four replies,
    # an order for each good, his adoption replies and his own goodbye to each cat), 健二's at the boat
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const all = talkLines(), N = TOWN.NK, A = N.adopt, want = [];
      N.intro.forEach((l) => want.push(['mio', l[0]])); [N.hello, N.byeLine, N.full, N.allTold, A.ask, A.waitAns, ...A.full].forEach((l) => want.push(['mio', l[0]]));
      Object.values(N.picks).forEach((l) => want.push(['hero', l[0]])); NK.GOODS.forEach((g) => { want.push(['hero', NK.orderLine(g.id)[0]]); want.push(['mio', NK.priceLine(g.id)[0]]); });
      Object.values(N.hints).forEach((hs) => hs.forEach((l) => want.push(['mio', l[0]]))); ['leave', 'take'].forEach((k) => Object.values(A[k]).forEach((l) => want.push(['mio', l[0]])));
      [A.yes, A.wait, ...Object.values(A.hero)].forEach((l) => want.push(['hero', l[0]])); want.push(['kenji', A.kenji[0]]);
      const missing = want.filter(([w, ja]) => !all.some(([a, b]) => a === w && b === ja)), templ = all.filter(([, ja]) => /\\{[NPZ]\\}/.test(ja));
      return JSON.stringify({ n: want.length, missing, templ }); })()"""))
    assert r['n'] == 9 + 4 + 2 + 3 + 4 + 12 + 26 + 18 + 2 + 9 + 1, r['n']
    assert r['missing'] == [] and r['templ'] == [], r   # each as said, none with its placeholder

def test_the_lantern_lights_in_place_at_18(b):
    # R12 (the review): at 17:59 the lantern hangs out of sight; past 18:00 it is lit where the stall stands (NEKO's lampAt, at the
    # island's pace) — the island not drawn anew for it (the same .yard, its sig the same), no cat moved
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const all = () => JSON.stringify(Object.fromEntries(Object.keys(NEKO.CAT_AT).map((id) => [id, NEKO.where(id)])));
      const look = () => { const l = y().querySelector('.nk-lamp .nk-lantern'); return { lit: Boolean(y().querySelector('.nk-stall.nk-lit')), shown: Boolean(l && l.getBoundingClientRect().width > 0) }; };
      clean(5000); NEKO.setPace(0.001); await go('nekojima', 17.99, 'night'); const y0 = y(), cats0 = all(), sig0 = y().dataset.sig, before = look();
      TOWNEV.clock = { h: 18.01, day: new Date(2026, 10, 10) }; sceneMinute(); await until(() => look().lit, 3000); await wait(50);
      const after = Object.assign(look(), { same: y() === y0, cats: all() === cats0, sig: TOWNEV.sig('nekojima') === sig0 });
      NEKO.setPace(1); return JSON.stringify({ before, after, errs }); })()"""))
    assert r['before'] == {'lit': False, 'shown': False}, r   # 17:59: none in sight
    assert r['after'] == {'lit': True, 'shown': True, 'same': True, 'cats': True, 'sig': True}, r   # 18:01: lit in place, nothing drawn anew
    assert r['errs'] == [], r

def test_a_strolled_cat_stays_where_it_is_when_the_island_is_drawn_anew(b):
    # R12 (the review): クロ walks off to another spot of its own at 20:58 (NEKO.strollNow; the others held) and sits there; at 21:00 みお
    # goes and the island is drawn anew (her table packed) — the same band, the same day: クロ is where it went, every cat where it was.
    # One on its way as the island is drawn anew: at its way's end (a spot of its own), sat down
    r = json.loads(ev(b, "(async () => { " + MOTION + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const all = () => JSON.stringify(Object.fromEntries(Object.keys(NEKO.CAT_AT).map((id) => [id, NEKO.where(id)])));
      const hold = () => Object.keys(NEKO.CAT_AT).filter((o) => o !== 'kuro').forEach((o) => { const p = y().querySelector(`.land [data-fx="${NEKO.FX(o)}"]`); if (p) p.classList.add('nqt-held'); });
      const send = async () => { for (let i = 0; i < 60; i++) { if (NEKO.strollNow('kuro')) return true; await wait(100); } return false; };
      const anew = async () => { const old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() && y() !== old, 6000); await wait(80); };
      clean(5000); await go('nekojima', 20.97); NEKO.setPace(0.1); hold(); const y0 = y(), from = NEKO.where('kuro');
      const began = await send(); await until(() => NEKO.poseOf('kuro') !== 'walk', 20000); await wait(50); const there = NEKO.where('kuro'), before = all();
      TOWNEV.clock = { h: 21.0, day: new Date(2026, 10, 10) }; sceneMinute(); await until(() => y() && y() !== y0, 6000); await wait(80);
      const after = { redrawn: y() !== y0, at: NEKO.where('kuro'), same: all() === before, pose: NEKO.poseOf('kuro'), mio: Boolean(y().querySelector('.npc-mio')), packed: Boolean(y().querySelector('.nk-stall.nk-packed')) };
      hold(); const began2 = await send(); await wait(150); const mid = NEKO.where('kuro'), walking = NEKO.poseOf('kuro'); await anew();
      const k = NEKO.where('kuro'), end = { at: k, pose: NEKO.poseOf('kuro'), spot: NEKO.SPOTS.kuro.some((q) => q[0] === k[0] && q[1] === k[1]) };
      NEKO.setPace(1); return JSON.stringify({ began, from, there, after, began2, mid, walking, end, errs }); })()"""))
    assert r['began'] and r['there'] != r['from'], r   # it went
    a = r['after']
    assert a['redrawn'] and not a['mio'] and a['packed'], r   # 21:00: drawn anew, みお gone, her table packed
    assert a['at'] == r['there'] and a['same'] and a['pose'] != 'walk', r   # where it went, every cat where it was
    assert r['began2'] and r['walking'] == 'walk', r   # on its way again
    e = r['end']
    assert e['spot'] and e['pose'] == 'sit' and e['at'] != r['mid'], r   # drawn anew on its way: at its way's end, sat down
    assert r['errs'] == [], r

def test_the_goods_list_and_the_notebook_hold_the_island_as_mio_goes(b):
    # the review (⚠️): at 21:00 みお goes and 猫島 is drawn anew — not while her goods list or the notebook is open (route's closeModal shut
    # either in the player's hands): the island waits, and is drawn anew as it is shut — at once, as a talk's close draws it (the screen
    # review, 2026-12-04: she stood at her stall up to the next minute's tick, 60 s): the list shut by its ×, the notebook by Escape, she is
    # gone with no tick. The 嚕貓 card is not held: drawn anew behind it, it stays open and its cat answers 「またね」 on the island drawn anew
    r = json.loads(ev(b, "(async () => { " + FRESH + NKKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const tick = async (h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneMinute(); await wait(400); }, out = {};
      const look = (y0) => ({ modal: modalOpen(), redrawn: y() !== y0, mio: Boolean(y().querySelector('.npc-mio')), packed: Boolean(y().querySelector('.nk-stall.nk-packed')) });
      for (const what of ['shop', 'book']) {
        clean(5000); state.neko.met = todayStr(); NK.saw('tora'); saveState(); await go('nekojima', 20.98); const y0 = y();
        if (what === 'shop') NK.shop(); else NK.book('tora');
        await tick(21.0); const held = { same: y() === y0, open: Boolean(document.querySelector('#modalRoot .modal')), mio: Boolean(y().querySelector('.npc-mio')) };
        if (what === 'shop') press(document.querySelector('#modalRoot .modal-head [data-act="close-modal"]'));
        else document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }));
        await until(() => y() !== y0, 1500); await wait(60); const shut = look(y0);
        await tick(21.02);
        out[what] = { held, shut, after: { redrawn: y() !== y0, mio: Boolean(y().querySelector('.npc-mio')), packed: Boolean(y().querySelector('.nk-stall.nk-packed')) } };
      }
      clean(5000); await go('nekojima', 20.98); const y0 = y(); NADE.open(y(), 'kuro'); await until(() => document.querySelector('.nade-card'), 3000);
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx === 'njKuro' && e.classList.length) fx.push([...e.classList].join('.')); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      await tick(21.0); const nade = { redrawn: y() !== y0, open: Boolean(document.querySelector('.nade-card')) };
      press(document.querySelector('.nade-ok')); await wait(400); nade.answered = fx.slice(); nade.shut = !document.querySelector('.nade-card');
      return JSON.stringify({ out, card: nade, errs }); })()"""))
    for what in ('shop', 'book'):
        o = r['out'][what]
        assert o['held'] == {'same': True, 'open': True, 'mio': True}, (what, o)   # held while open: not drawn anew, みお still there
        assert o['shut'] == {'modal': False, 'redrawn': True, 'mio': False, 'packed': True}, (what, o)   # shut: drawn anew at once, no minute's tick
        assert o['after'] == {'redrawn': True, 'mio': False, 'packed': True}, (what, o)   # and so at the next minute
    c = r['card']
    assert c['redrawn'] and c['open'] and c['shut'] and any(f.startswith('nj-') for f in c['answered']), r   # the card holds over it; answered on the new island
    assert r['errs'] == [], r

def test_the_notebooks_tab_and_bar_hold_at_every_size(b):
    # the review: at the eight sizes, opened at a page in the middle (みかん) and after a › tap (ぎん), the page's tab is inside the row of
    # tabs (in sight: on a tablet, a laptop its row scrolled to its end); and its bar (‹ tabs ›) stays where it is between a page as full as
    # a page gets (ぎん: adopted, all found), a sparse one (ミケ) and one never met (しお) — 中文 off and on. The screen review (2026-12-04): a
    # tab the row cuts by ‹ or › showed a fragment (だいきち's き); the row fades out at both ends (a mask), its first tab clear of the fade
    # with the row at its start and its last at its end, ‹ and › still taking a finger at their middle
    measure = """(async () => { const R = (e) => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom].map((v) => Math.round(v * 10) / 10); };
      const strip = () => { const row = document.querySelector('#modalRoot .nk-tabs'), s = getComputedStyle(row), tabs = row.querySelectorAll('.nk-tab'), hit = (d) => { const e = document.querySelector(`#modalRoot .nk-turn[data-d="${d}"]`), q = e.getBoundingClientRect(), h = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2); return Boolean(h) && e.contains(h); };
        return { mask: s.maskImage || s.webkitMaskImage || '', row: R(row), first: R(tabs[0]), last: R(tabs[tabs.length - 1]), arrows: [hit(-1), hit(1)] }; };
      const tabIn = () => { const row = R(document.querySelector('#modalRoot .nk-tabs')), t = R(document.querySelector('#modalRoot .nk-tab.on')); return t[0] >= row[0] - 0.5 && t[2] <= row[2] + 0.5; };
      const bar = () => R(document.querySelector('#modalRoot .nk-bar'))[1], out = {};
      closeModal(); NK.book('chatora'); await new Promise((q) => setTimeout(q, 40)); out.mid = [tabIn(), document.querySelector('#modalRoot .nk-tab.on').dataset.cat];
      const nx = document.querySelector('#modalRoot .nk-turn[data-d="1"]'), q = nx.getBoundingClientRect(), hit = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2); if (hit && nx.contains(hit)) hit.click();
      await new Promise((q) => setTimeout(q, 40)); out.next = [tabIn(), document.querySelector('#modalRoot .nk-tab.on').dataset.cat];
      for (const zh of [false, true]) { const ys = []; for (const id of ['hai', 'mike', 'minato']) { closeModal(); NK.book(id); if (zh) NK.toggleZh(); await new Promise((q) => setTimeout(q, 30)); ys.push(bar()); } out[zh ? 'zh' : 'ja'] = ys; }
      closeModal(); NK.book('ko2'); await new Promise((q) => setTimeout(q, 30)); out.mid2 = strip();
      closeModal(); NK.book('tora'); await new Promise((q) => setTimeout(q, 30)); out.start = strip();
      closeModal(); NK.book('yudori'); await new Promise((q) => setTimeout(q, 30)); out.end = strip();
      closeModal(); return JSON.stringify(out); })()"""
    steps = [("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + NKKIT + """ clean(5000); state.neko.met = todayStr(); ['hai', 'mike', 'chatora', 'tora'].forEach((c) => NK.saw(c));
        Object.assign(state.neko.bond.hai, { paws: 4, fav: true, hate: true, cond: true, hints: 2, fluff: 12 }); state.neko.home = [{ id: 'hai', on: '2026-12-31' }]; saveState(); await go('nekojima', 12); return 1; })()""")]
    for w, h, mobile in SIZES:
        steps += [("metrics", (w, h, mobile)), ("eval", measure)]
    out = [json.loads(x) for x in b.run(steps, timeout=180)[1:]]
    for (w, h, _), x in zip(SIZES, out):
        assert x['mid'] == [True, 'chatora'] and x['next'] == [True, 'hai'], (w, h, 'its tab out of sight', x)
    for (w, h, _), x in zip(SIZES, out):
        assert len(set(x['ja'])) == 1 and len(set(x['zh'])) == 1, (w, h, 'the bar moved between pages', x)
    clear = 'rgba(0, 0, 0, 0)'
    for (w, h, _), x in zip(SIZES, out):
        s, e, m = x['start'], x['end'], x['mid2']
        for k, q in (('start', s), ('end', e), ('mid', m)):
            g = q['mask']
            assert g.startswith('linear-gradient(to right, ' + clear) and g.endswith(clear + ')'), (w, h, k, 'the row fades out at both ends', g)
            assert q['arrows'] == [True, True], (w, h, k, '‹ and › take a finger at their middle', q)
        assert s['first'][0] >= s['row'][0] + 19.5 and e['last'][2] <= e['row'][2] - 19.5, (w, h, 'its first and last tabs clear of the fade (20 px) at its ends', s, e)

def test_the_test_sites_cat_tools(b):
    # the test site's 町の手帳 (127.0.0.1 counts as the test site): a cat row (a select of the thirteen by name, its 「爪印 n/5」, −1 +1 設成 4
    # 設成 5) and four more tools; a paw tool also clears that cat's "given today"; 清除今天的限制 clears every paw's day and every treat's;
    # 道具全拿 owns the kept goods and ten treats; an adopted cat's paw tools change nothing (and say so); 認養的貓回猫島 sends the adopted
    # home to the island (the yard drawn anew as the book shuts); 島上全部 5 個爪印 the nine (not the town's four); 320 × 568: no sideways scroll
    js = """(async () => { """ + FRESH + NKKIT + """ clean(5000); NK.meet(); await go('outside', 10);
      const out = {}, book = () => document.querySelector('.diary'), sec = () => book() && book().querySelector('.town-tools');
      const btn = (k) => [...sec().querySelectorAll('[data-tool="nk"]')].find((x) => x.dataset.k === k);
      const tap = async (k) => { btn(k).scrollIntoView({ block: 'center' }); press(btn(k)); await wait(40); return document.getElementById('toast').textContent; };
      const shown = () => (sec().querySelector('.nk-paws') || {}).textContent;
      const pickCat = async (id) => { const s = sec().querySelector('select.nk-pick'); s.value = id; s.dispatchEvent(new Event('change', { bubbles: true })); await wait(40); };
      DIARY.open('town'); await wait(60);
      out.row = Boolean(sec() && sec().querySelector('select.nk-pick')) && ['down', 'up', 'four', 'five', 'today', 'goods', 'home', 'isle5'].every((k) => Boolean(btn(k)));
      const sel = sec().querySelector('select.nk-pick'); out.opts = [...sel.options].map((o) => o.value).join(); out.optText = sel.options[2].textContent; out.chosen = sel.value;
      out.t0 = shown();
      out.up = [await tap('up'), NK.paws('kuro'), NK.rec('kuro') ? NK.rec('kuro').day : null, shown()];
      out.four = [await tap('four'), NK.paws('kuro'), shown()];
      out.down = [await tap('down'), NK.paws('kuro'), shown()];
      out.five = [await tap('five'), NK.paws('kuro'), shown()];
      await pickCat('mike'); out.mikeShown = shown(); await pickCat('kuro'); out.keeps = [sec().querySelector('select.nk-pick').value, shown()];
      NK.make('shiro'); NK.rec('shiro').paws = 2; NK.rec('shiro').day = todayStr(); state.neko.fed.shiro = todayStr(); state.neko.fed.tora = todayStr();
      out.today = [await tap('today'), NK.pawToday('shiro'), NK.fedToday('shiro'), NK.fedToday('tora'), NK.paws('shiro')];
      out.goods = [await tap('goods'), NK.GOODS.every((g) => NK.has(g.id)), NK.treats()];
      NK.adopt('mike'); NK.make('mike').paws = 5; await pickCat('mike');
      out.adoptedShown = shown();
      for (const k of ['down', 'up', 'four']) out['ad' + k] = [await tap(k), NK.paws('mike')];
      out.home = [await tap('home'), NK.home().length, NK.adopted('mike'), NK.paws('mike')];
      NK.adopt('mike'); saveState(); DIARY.close(); await go('outside', 10); const drawn = () => Boolean(document.querySelector('#view .yard svg.yc-cat[data-cat="mike"]')); out.drawnBefore = drawn();
      DIARY.open('town'); await wait(60); await tap('home'); DIARY.close(); await wait(400); out.drawnAfter = drawn();
      ['kuro', 'mike', 'tora', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3', 'minato', 'sento'].forEach((c) => { NK.make(c).paws = 1; NK.rec(c).day = todayStr(); });
      DIARY.open('town'); await wait(60); out.isle = [await tap('isle5')];
      out.isle.push(['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3'].map((c) => NK.paws(c)).join(), ['minato', 'sento'].map((c) => NK.paws(c)).join(), NK.pawToday('tora'));
      return JSON.stringify(out); })()"""
    steps = [("nav", URL), ("wait", READY), ("eval", js), ("metrics", (320, 568, True)), ("eval", """(async () => { DIARY.open('town'); await new Promise((q) => setTimeout(q, 80)); const sec = document.querySelector('.diary .town-tools'), W = innerWidth;
      const bad = [...sec.querySelectorAll('button, select')].filter((x) => { const q = x.getBoundingClientRect(); return q.left < -0.5 || q.right > W + 0.5; }).length;
      const nk = [...sec.querySelectorAll('[data-tool="nk"], select.nk-pick')].length;
      return JSON.stringify({ bad, nk, secW: sec.scrollWidth <= sec.clientWidth + 1, docW: document.documentElement.scrollWidth <= W + 1 }); })()""")]
    r = b.run(steps, timeout=120)
    o, f = json.loads(r[0]), json.loads(r[-1])
    assert o['row'], ('the cat row and the eight buttons', o)
    assert o['opts'].split(',')[:9] == ['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3'] and len(o['opts'].split(',')) == 13, o['opts']
    assert o['chosen'] == 'kuro' and '（' in o['optText'], o
    assert o['t0'] == '爪印 0/5', o
    assert o['up'][1] == 1 and o['up'][2] != 'today' and o['up'][3] == '爪印 1/5' and o['up'][0].startswith('クロ：爪印 1/5'), o['up']
    assert o['four'][1:] == [4, '爪印 4/5'] and o['four'][0].startswith('クロ：爪印 4/5（今天還能再拿一個）'), o['four']
    assert o['down'][1:] == [3, '爪印 3/5'] and o['down'][0].startswith('クロ：爪印 3/5'), o['down']
    assert o['five'][1:] == [5, '爪印 5/5'], o['five']
    assert o['mikeShown'] == '爪印 0/5' and o['keeps'] == ['kuro', '爪印 5/5'], o
    assert o['today'][1:] == [False, False, False, 2], o['today']
    assert o['goods'][1:] == [True, 10] and '10' in o['goods'][0], o['goods']
    assert o['adoptedShown'] == '家人', o
    for k in ('addown', 'adup', 'adfour'):
        assert o[k][1] == 5 and '回猫島' in o[k][0], (k, o[k])
    assert o['home'][1:] == [0, False, 5], o['home']
    assert o['drawnBefore'] is True and o['drawnAfter'] is False, ('the returned cat leaves the yard when the book shuts', o)
    assert o['isle'][1] == '5,5,5,5,5,5,5,5,5' and o['isle'][2] == '1,1' and o['isle'][3] is False, o['isle']
    assert f['bad'] == 0 and f['nk'] == 9 and f['docW'] and f['secW'], ('320 x 568', f)

TESTS =[f for n, f in sorted(globals().items()) if n.startswith('test_') and callable(f)]

if __name__ == "__main__":
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "tests", "e2e", "serve.py"), str(PORT), "--bind", "127.0.0.1"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    only = sys.argv[1:]
    failed = 0
    try:
        for t in TESTS:
            if only and t.__name__ not in only: continue
            err = None
            for attempt in (1, 2):   # a second try with a fresh browser absorbs load-related flakiness
                with Browser() as b:
                    try:
                        t(b); print("ok  ", t.__name__ + (" (retry)" if attempt == 2 else "")); err = None; break
                    except Exception as e:
                        err = e
            if err is not None:
                failed += 1; print("FAIL", t.__name__, "-", str(err)[:2500])
    finally:
        srv.terminate()
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
