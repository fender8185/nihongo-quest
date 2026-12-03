"""2026-12-03 (docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md; Task 1 of the plan): ねこの会 on 猫島 — what is under the
stall, before any of it is drawn. NK (js/71z_nk.js), the rules on state.neko: the six goods bought with the wallet's 円 (kept ones once, treats
up to ten, 'yen' short of 円 or with none earned), a treat a cat a day, the paws (one a day, the fifth only with the 最愛 played and the
condition met), what is found, tried and brushed, the two cats an island may send home (never a town cat), today's hint in its order; the
state's own shape (normalised, nothing a later build wrote dropped) and the two lines said at the counter, as filled."""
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
    # bond record), the most paws first, ties as the cats are listed, a cat's second after its first, kept for the day, then the allTold line
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}; clean(5000); const H = TOWN.NK.hints, line = (id, n) => H[id][n][0];
      const n0 = NK.hint(); out.noneMet = [n0.id, n0.ja === TOWN.NK.allTold[0], NK.hint().id]; clean(5000);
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
    assert r['noneMet'] == [None, True, None], r   # none met in a card: nothing to tell yet, the allTold line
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

TESTS = [f for n, f in sorted(globals().items()) if n.startswith('test_') and callable(f)]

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
