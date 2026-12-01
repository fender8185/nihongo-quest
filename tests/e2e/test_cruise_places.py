"""2026-12-01 (docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md §1.2, §2): the places the cruise's trips t7–t10 go to —
ロイヤル・かもめ号's deck (#/deck, out of doors, side on) and its dining room 「レストラン かもめ」 (#/dining, a room at 45°), up and
down the gangway at みなと漁港 while a tour is aboard, and nowhere near them otherwise: a tap on the ramp, a typed URL or a reload
then lands on the quay with 「現在不能上船」. 猫島 (#/nekojima, out of doors): a tour goes out to it and back by boat (go: 'boat'),
and once t9 is done 健二 takes the hero over in his boat in his hours at the harbour and back from the island at any hour; no one
gets there otherwise."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8821
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=90)[-1]

# the page's helpers (as test_cruise.py's): motion reduced so walks are over at once; to a place at an hour of the world (h) in the
# light of day or night (light: the theme, which the sky and the sea follow); through the talks and on along the bar (drive) — the
# places in the order they come and the stops seen; the tour's own waits a twentieth of their length (fast)
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place, h = 10, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(50); return f(); };
  const drive = async (done, ms = 60000) => { const seen = [], order = [], t0 = Date.now(); let sat = 0;
    while (!done() && Date.now() - t0 < ms) {
      const p = y() && y().dataset.place; if (p && order[order.length - 1] !== p) order.push(p);
      sat = Math.max(sat, document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel').length);
      const card = document.querySelector('.talk-card');
      if (card) { if (card.classList.contains('asking')) { const o = card.querySelector('.talk-opt:not(.wrong) .talk-pick'); if (o) o.click(); } else document.querySelector('.talk').click(); await wait(15); continue; }
      const b = document.querySelector('#view .cr-takahashi .ev-mark'); if (b) { seen.push(document.querySelector('.cruise-bar .cb-t').textContent); b.closest('.tourist').click(); await wait(40); continue; }
      await wait(60); }
    const p = y() && y().dataset.place; if (p && order[order.length - 1] !== p) order.push(p);
    return { seen, order, sat }; };
  const fast = () => CRUISE.setPace(0.05);
  const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };
  const tourists = () => [...document.querySelectorAll('#view .tourist')];"""
# a main-course account at m7 (t7's unit), ムギ met, 高橋 met (m1-7), no town event waiting
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm7';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: {}, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: {}, on: null }; saveState(); DAILY_CACHE = null;
  localStorage.removeItem('nq_wake'); localStorage.removeItem('nq_cruise_force'); localStorage.removeItem('nq_cruise_told'); TOWN.EVENTS = [];
  """ + KIT
# a trip of the test's own round the ship (spec §1.2, as t7 will go): up the gangway to the deck, through its door into the dining
# room to sit down to lunch, out on deck again and down the gangway — 高橋's line at each stop; the group set down before one of
# them (aboard: its stop, where they wait). Pushed after t6: all thirteen aboard
SHIP = """const line = ['takahashi', 'はい、こちらです。', '來，這邊請。'];
  const stop = (id, place, hero, crowd, o = {}) => Object.assign({ id, at: place, title: '站' + id, hero, crowd, lines: [line] }, o);
  const SHIPTRIP = { id: 'tz', u: 'm7', title: '船の中', stops: [stop('hi', 'harbor', [180, 56], [40, 40]), stop('dk', 'deck', [-250, 60], [-370, 66]),
    stop('dn', 'dining', [4.2, 9.8], [12, 10], { room: true, seat: true }), stop('dk2', 'deck', [300, 60], [190, 66]), stop('bye', 'harbor', [180, 56], [40, 40], { bye: true })] };
  const aboard = (id, place) => { if (!TOWN.CRUISE.TRIPS.some((t) => t.id === 'tz')) TOWN.CRUISE.TRIPS.push(SHIPTRIP);
    state.cruise.on = { trip: 'tz', step: SHIPTRIP.stops.findIndex((s) => s.id === id), stop: id, place, score: {} }; saveState(); };"""
# a page loaded anew keeps the test's trip: put back into TOWN.CRUISE.TRIPS from localStorage as soon as the page's scripts have run,
# before the app draws the route it opened on (__tripIn: 'early' — or 'late', and the test knows its reload proves nothing)
INJ = """(() => { const add = () => { try { const s = localStorage.getItem('e2e_trip'); if (!s || typeof TOWN !== 'object' || !TOWN.CRUISE) return; const t = JSON.parse(s);
    if (!TOWN.CRUISE.TRIPS.some((x) => x.id === t.id)) { TOWN.CRUISE.TRIPS.push(t); window.__tripIn = document.querySelector('#view .yard') ? 'late' : 'early'; } } catch (e) { window.__tripIn = 'error ' + e.message; } };
  document.addEventListener('readystatechange', add); document.addEventListener('DOMContentLoaded', add); })();"""

def test_the_gangway_takes_the_group_up_only_while_the_tour_is_aboard(b):
    # spec §1.2: docked at the harbour, the gangway is a way next door — they all walk up after the hero and down again, no fade
    # (no .cruise-travel) — harbour → deck → dining (seated) → deck → harbour; while the tour is not aboard the ramp says no
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const travels = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('cruise-travel')) travels.push(location.hash); }))).observe(document.body, { childList: true });
      fast(); aboard('dk', 'harbor'); await go('harbor'); const ramp = !!y().querySelector('.way-btn[data-act="go-place"][data-to="deck"]');
      const d = await drive(() => !!state.cruise.done.tz, 150000);
      const box = document.querySelector('.cr-result'); if (box) box.querySelector('.crr-ok').click(); await wait(200);
      while (document.querySelector('.talk-card')) { document.querySelector('.talk').click(); await wait(30); }
      const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      state.cruise.on = { trip: 't1', step: 1, stop: 'ship', place: 'harbor', score: {} }; saveState(); await go('harbor');   // docked, the group on the quay, their next stop there
      const btn = y().querySelector('.way-btn[data-to="deck"]'), shut = { btn: !!btn, aboard: CRUISE.aboard() }; if (btn) { btn.click(); await wait(300); }
      Object.assign(shut, { hash: location.hash, place: y().dataset.place, toasts: toasts.slice(), pop: [...y().querySelectorAll('.ypop')].map((e) => e.textContent) });
      state.cruise.on.place = 'town'; saveState(); await go('harbor'); toasts.length = 0;   // the group off in the town: the ship still in, not aboard
      const away = { btn: !!y().querySelector('.way-btn[data-to="deck"]'), aboard: CRUISE.aboard() }; y().querySelector('.way-btn[data-to="deck"]').click(); await wait(300);
      Object.assign(away, { hash: location.hash, toasts: toasts.slice() });
      state.cruise.on = null; saveState(); await go('harbor');   // no trip under way: no ship in, no ramp, both shut
      const none = { btn: !!y().querySelector('.way-btn[data-to="deck"]'), deck: PLACE_SHUT.deck(), dining: PLACE_SHUT.dining() }; toast = realT;
      return JSON.stringify(Object.assign(d, { ramp, travels, done: Object.keys(state.cruise.done), shut, away, none, errs })); })()"""))
    assert r['ramp'], r   # the ship in: its gangway a way up
    assert r['order'] == ['harbor', 'deck', 'dining', 'deck', 'harbor'] and r['travels'] == [], r   # walked up and down, no fade
    assert r['seen'] == ['站dk', '站dn', '站dk2', '站bye'] and r['sat'] >= 13 and r['done'] == ['tz'], r
    assert r['shut']['btn'] and not r['shut']['aboard'] and r['shut']['hash'] == '#/harbor' and r['shut']['place'] == 'harbor', r['shut']
    assert '現在不能上船' in r['shut']['toasts'] and 'のれない…' in r['shut']['pop'], r['shut']
    assert r['away']['btn'] and not r['away']['aboard'] and r['away']['hash'] == '#/harbor' and '現在不能上船' in r['away']['toasts'], r['away']
    assert r['none'] == {'btn': False, 'deck': True, 'dining': True}, r['none']
    assert r['errs'] == [], r

def test_the_group_waits_aboard_while_the_hero_goes_down_alone(b):
    # the hero down the gangway on his own while the tour's next stop is on the ship (the dining room): they stay aboard and wait for
    # him (else, come down after him, they could not go up again: the quay with the dining room next is not aboard); with the quay
    # next (the farewell) they come down after him as next door
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); aboard('dn', 'deck'); await go('deck'); await wait(300);
      const down = async () => { y().querySelector('.way-btn[data-to="harbor"]').click(); await until(() => y() && y().dataset.place === 'harbor', 8000); await wait(500); };
      await down(); const off = { people: tourists().length, place: state.cruise.on.place, bar: (y().querySelector('.cruise-bar') || {}).textContent || '', aboard: CRUISE.aboard() };
      y().querySelector('.way-btn[data-to="deck"]').click(); await until(() => y() && y().dataset.place === 'deck', 8000); await wait(500);
      const back = { people: tourists().length, place: state.cruise.on.place };
      const d = await drive(() => y().dataset.place === 'dining' && state.cruise.on.stop === 'dk2' && !document.querySelector('.talk-card'), 60000);
      aboard('bye', 'deck'); await go('deck'); await wait(300); await down();
      const last = { people: tourists().length, place: state.cruise.on.place };
      return JSON.stringify({ off, back, order: d.order, last, errs }); })()"""))
    assert r['off'] == {'people': 0, 'place': 'deck', 'bar': '遊客在郵輪甲板等你', 'aboard': True}, r['off']   # they wait on deck
    assert r['back'] == {'people': 14, 'place': 'deck'} and r['order'][-1] == 'dining', r   # back up to them, and on into the dining room
    assert r['last'] == {'people': 14, 'place': 'harbor'} and r['errs'] == [], r   # the quay next: down after him

def test_a_reload_on_the_ship_keeps_you_aboard_while_the_tour_is_and_lands_you_on_the_quay_after(b):
    # spec §2.1: reloaded on the deck with the tour aboard, the deck again and the group there; the trip done, #/deck or #/dining typed
    # (or reloaded) is the quay with the note — never an empty ship
    out = b.run([("inject", INJ), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SHIP + """ localStorage.setItem('e2e_trip', JSON.stringify(SHIPTRIP));
        aboard('dn', 'deck'); await go('deck'); await wait(600);
        return JSON.stringify({ place: y().dataset.place, people: tourists().length }); })()"""),
      ("nav", "about:blank"), ("nav", URL + "#/deck"), ("wait", READY), ("eval", """(async () => { const wait = (ms) => new Promise((q) => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
        for (let i = 0; i < 40 && !(y() && document.querySelector('#view .tourist')); i++) await wait(100); await wait(300);
        return JSON.stringify({ tripIn: window.__tripIn || '', hash: location.hash, place: y() && y().dataset.place, people: document.querySelectorAll('#view .tourist').length, on: state.cruise.on,
          bar: (document.querySelector('.cruise-bar') || {}).textContent || '' }); })()"""),
      ("eval", """(async () => { const wait = (ms) => new Promise((q) => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
        const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
        state.cruise.done.tz = '2026-11-10'; state.cruise.on = null; saveState(); await wait(200);   // the trip seen off
        const typed = async (h) => { toasts.length = 0; location.hash = h; await wait(600); return { hash: location.hash, place: y() && y().dataset.place, toasts: toasts.slice(), ship: !!(y() && y().querySelector('.dk-land, .dn-land')) }; };
        const dining = await typed('#/dining'), deck = await typed('#/deck'); toast = realT; await wait(300);
        return JSON.stringify({ dining, deck }); })()"""),
      ("nav", "about:blank"), ("nav", URL + "#/dining"), ("wait", READY), ("eval", """(async () => { await new Promise((q) => setTimeout(q, 500)); const y = document.querySelector('#view .yard');
        return JSON.stringify({ hash: location.hash, place: y && y.dataset.place, toast: document.getElementById('toast').textContent }); })()""")], timeout=150)
    was, back, typed, again = (json.loads(x) for x in out)
    assert was == {'place': 'deck', 'people': 14}, was   # the group on deck (and 高橋)
    assert back['tripIn'] == 'early' and back['hash'] == '#/deck' and back['place'] == 'deck', back   # reloaded aboard: the deck again
    assert back['people'] == 14 and back['on']['place'] == 'deck' and back['on']['stop'] == 'dn' and '站dn' in back['bar'], back   # they are there, the tour carries on
    for k in ('dining', 'deck'):
        x = typed[k]
        assert x['hash'] == '#/harbor' and x['place'] == 'harbor' and not x['ship'] and '現在不能上船' in x['toasts'], (k, x)   # the trip done: the quay, said why
    assert again == {'hash': '#/harbor', 'place': 'harbor', 'toast': '現在不能上船'}, again   # a reload on #/dining after: the same

def test_thirteen_sit_down_to_the_buffet(b):
    # spec §2.2: 「レストラン かもめ」's four round tables seat four each — the thirteen sit down to lunch (seat), none on another's seat,
    # 高橋 standing by; five seconds at it (the bar says they are eating, no 「！」); a passenger tapped has a word for the meal (EAT)
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const seats = []; PLACE_USE.dining.filter((t) => t.kind === 'seat').forEach((t) => t.seats.forEach((q) => { const p = isoXY(q[0], q[1], q[2]); if (!seats.some((s) => Math.hypot(s[0] - p[0], s[1] - p[1]) < 1)) seats.push(p); }));
      fast(); aboard('dn', 'deck'); await go('deck', 12);
      await drive(() => state.cruise.on.place === 'dining', 30000); CRUISE.setPace(1);   // in through the door; the meal's five seconds as they are
      await drive(() => state.cruise.on.stop === 'dk2' && !document.querySelector('.talk-card'), 60000); await wait(200);
      const bar = document.querySelector('.cruise-bar').textContent, mark = !!document.querySelector('#view .cr-takahashi .ev-mark');
      const sat = [...document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel')], xy = sat.map(XY); let near = Infinity;
      xy.forEach((p, i) => xy.forEach((q, j) => { if (i < j) near = Math.min(near, Math.hypot(p[0] - q[0], p[1] - q[1])); }));
      const one = sat[0], id = one.dataset.who, realS = speakAs, heard = []; speakAs = (w, l) => { heard.push([w, l]); return Promise.resolve(); };
      one.click(); await wait(150); speakAs = realS;
      const eat = (TOWN.CRUISE.EAT[id] || []).filter((l) => !l[3] || [].concat(l[3].at).includes('dining')).map((l) => l[1]);
      await wait(5200); const later = !!document.querySelector('#view .cr-takahashi .ev-mark');
      return JSON.stringify({ seats: seats.length, place: y().dataset.place, sat: sat.length, near: Math.round(near), standing: tourists().filter((e) => !e.matches('.bench, .kneel')).map((e) => e.dataset.who),
        bar, mark, id, word: heard[0] && heard[0][1], eat, later, errs }); })()"""))
    assert r['seats'] >= 16, r   # 4 tables × 4: the thirteen, the hero and 高橋 each a seat of their own
    assert r['place'] == 'dining' and r['sat'] == 13 and r['standing'] == ['takahashi'], r
    assert r['near'] >= 30, r   # none on top of another
    assert '用餐' in r['bar'] and not r['mark'], r   # five seconds at the meal
    assert r['word'] in r['eat'], r   # a word for the meal, one said in the dining room
    assert r['later'] and r['errs'] == [], r   # on after five seconds

def test_every_thing_on_deck_answers_a_tap(b):
    # spec §2.1, §2.2: each thing to use on deck (the loungers, the pool, the telescope, the lifebuoy, the bell, the railing, the
    # bridge's door) and in the dining room (the tables' seats, the buffet, the portholes, the chandelier) does something when
    # tapped — the hero sits down, its part moves, words pop up or a note says what it is; and each has its sound; the places' own
    # backgrounds by day and by night
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.settings.ambientVol = 1; saveState();
      const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      const view = document.getElementById('view'), pops = [], fx = [];
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) pops.push(n.textContent); }))).observe(view, { childList: true, subtree: true });
      new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx && e.classList.length) fx.push(e.dataset.fx + '.' + [...e.classList].join('.')); })).observe(view, { attributes: true, attributeFilter: ['class'], subtree: true });
      const tapAll = async (place) => { const out = {};
        for (const t of PLACE_USE[place].filter((q) => !q.when || q.when())) {
          const btn = y().querySelector(`.use-btn[data-use="${t.id}"]`); if (!btn) { out[t.id] = 'no button'; continue; }
          pops.length = 0; toasts.length = 0; fx.length = 0; btn.click(); await wait(1500);
          out[t.id] = { pops: pops.slice(), toasts: toasts.slice(), fx: fx.slice(), sat: !!document.querySelector('#view .yhero.bench'), snd: useSound(place, t).filter(Boolean) }; }
        return out; };
      aboard('dn', 'dining'); await go('deck', 12); const amb = { deck: [SND.scene(), SND.layers()] };   // the group in the dining room: the deck the hero's alone
      const deck = await tapAll('deck');
      await go('deck', 22, 'night'); amb.deckNight = [SND.scene(), SND.layers()]; const rail = y().querySelector('.use-btn[data-use="rail"]'); pops.length = 0; if (rail) { rail.click(); await wait(1500); } const railNight = pops.slice();
      aboard('dk', 'harbor'); await go('dining', 12); amb.dining = [SND.scene(), SND.layers()];   // the group on the quay, the deck next (aboard): the dining room empty (from the deck they would come in after the hero)
      const dining = await tapAll('dining'); toast = realT;
      const known = async (n) => Boolean(SND.SYNTH[n]) || (await fetch('sounds/' + n + '-1.m4a', { method: 'HEAD' })).ok, silent = [];
      for (const [p, o] of [['deck', deck], ['dining', dining]]) for (const [id, x] of Object.entries(o)) { if (!x.snd || !x.snd.length) silent.push(p + '.' + id); else for (const n of x.snd) if (!(await known(n))) silent.push(p + '.' + id + ':' + n); }
      return JSON.stringify({ deck, dining, railNight, amb, silent, ids: { deck: PLACE_USE.deck.map((t) => t.id), dining: PLACE_USE.dining.map((t) => t.id) }, errs }); })()"""))
    did = lambda x: isinstance(x, dict) and (x['pops'] or x['toasts'] or x['fx'] or x['sat'])
    for place in ('deck', 'dining'):
        for k, x in r[place].items():
            assert did(x), (place, k, x)   # each does something when tapped
    deck, dining = r['deck'], r['dining']
    assert {'pool', 'scope', 'ukiwa', 'bell', 'rail', 'bridge'} <= set(r['ids']['deck']) and sum(1 for k in r['ids']['deck'] if k.startswith('chair')) >= 3, r['ids']
    assert all(deck[k]['sat'] for k in deck if k.startswith('chair')), deck   # the loungers: sat on
    assert 'とおくまで みえる！' in deck['scope']['pops'] and 'はいれません…' in deck['bridge']['pops'], deck
    assert any(f.startswith('dkpool.') for f in deck['pool']['fx']) and any(f.startswith('dkbell.') for f in deck['bell']['fx']), deck   # the water splashes, the bell swings
    assert deck['rail']['pops'] and r['railNight'] and r['railNight'] != deck['rail']['pops'], r   # the sea by day, the town's lights by night
    assert sum(1 for k in r['ids']['dining'] if k.startswith('table')) == 4 and {'buffet', 'mado', 'lamp'} <= set(r['ids']['dining']), r['ids']
    assert all(dining[k]['sat'] for k in dining if k.startswith('table')), dining
    assert 'なんでも とれる！' in dining['buffet']['pops'] and dining['mado']['pops'] and dining['lamp']['pops'], dining
    assert r['silent'] == [], r   # each a sound there is
    amb = r['amb']
    assert amb['deck'] == ['deck', ['gulls', 'waves', 'wind']] and amb['deckNight'] == ['deck', ['waves', 'wind']], amb   # the sea, the wind, gulls by day
    assert amb['dining'] == ['dining', ['restaurant', 'waves']], amb   # the room's murmur, the sea faint through the hull
    assert r['errs'] == [], r

# 猫島 (spec §1.2, §2.3): a trip of the test's own out to the island by boat for a meal on the pier (eat) and back by boat, seen off
# at the harbour — sail(stop, where the group is) sets it under way (SHIP's stop())
NJ = """const NJTRIP = { id: 'tn', u: 'm9', title: '猫島', stops: [stop('hi', 'harbor', [180, 56], [40, 40]),
    stop('nj', 'nekojima', [-40, 40], [-150, 34], { go: 'boat', eat: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'boat', bye: true })] };
  const sail = (id, place) => { if (!TOWN.CRUISE.TRIPS.some((t) => t.id === 'tn')) TOWN.CRUISE.TRIPS.push(NJTRIP);
    state.cruise.on = { trip: 'tn', step: NJTRIP.stops.findIndex((s) => s.id === id), stop: id, place, score: {} }; saveState(); };"""
# with KIT: offGround — those standing (not sat down) off the place's walkable ground (past its sides, off its front or top, in a
# thing); 健二 (where he stands) and his talk — the card's line, its replies (data-go: what each leads to), one picked and said
NJKIT = """const offGround = (place) => { const lim = ycam.YW / 2 - 20, bs = walkBlocks(place);
    return tourists().filter((e) => !e.matches('.bench, .kneel')).map((e) => [e.dataset.who, ...XY(e).map(Math.round)]).filter(([, X, Y]) => Math.abs(X) > lim || Y < 12 || Y > walkTop(place, X) || bs.some((k) => yIn(k, [X, Y]))); };
  const kenji = () => y() && y().querySelector('.npc[data-npc="kenji"]'), on = () => { const k = kenji(); return k ? XY(k).map(Math.round) : null; };
  const card = () => document.querySelector('.talk-card'), said = () => { const c = card(), j = c && c.querySelector('.talk-ja'); if (!j) return ''; const q = j.cloneNode(true); q.querySelectorAll('rt').forEach((e) => e.remove()); return q.textContent.trim(); };   // its words (readings left out)
  const replies = () => [...document.querySelectorAll('.talk-card [data-choose]')].map((x) => x.dataset.go + ':' + x.textContent.trim());
  const reply = async (go) => { document.querySelector(`.talk-card [data-go="${go}"]`).click(); await wait(150); const me = said(); document.querySelector('.talk').click(); await wait(200); return me; };
  const ask = async () => { kenji().click(); await until(() => card(), 4000); await wait(100); return { ja: said(), replies: replies() }; };
  const caps = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('cruise-travel')) caps.push(n.textContent.trim()); }))).observe(document.body, { childList: true });"""

def test_a_boat_trip_goes_out_and_comes_back_by_sea(b):
    # spec §1.2: a stop gone to by boat — 「⛵ 大家一起搭船去〇〇」, the screen fades, and they come up off the pier there (猫島); back at
    # みなと漁港 off 健二's boat. On arrival every passenger is on the place's walkable ground; the meal on the pier (eat) sits some on
    # the island's seats (the seawall, the bench, the fish crates) and stands the rest round in a ring, and the ring holds while they eat
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); sail('nj', 'harbor'); await go('harbor', 12); await until(() => document.querySelector('#view .cr-takahashi .ev-mark'), 8000);
      const bar = (document.querySelector('.cruise-bar .cb-go') || {}).textContent || '';
      window.matchMedia = mm; CRUISE.next();   // walking in off the pier as they do
      await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(60); const first = tourists().map((e) => XY(e).map(Math.round)), hero = [Math.round(yh.X), Math.round(yh.Y)];
      await until(() => card(), 20000); await until(() => !document.querySelector('#view .tourist.walk, #view .tourist.run'), 15000); const there = offGround('nekojima');
      while (card()) { const c = card(); if (c.classList.contains('asking')) c.querySelector('.talk-opt .talk-pick').click(); else document.querySelector('.talk').click(); await wait(30); }   // the stop's talk: the meal after it
      await until(() => /用餐/.test((document.querySelector('.cruise-bar') || {}).textContent || ''), 4000);
      const seats = PLACE_USE.nekojima.filter((t) => t.kind === 'sit').flatMap((t) => t.seats), sat = [...document.querySelectorAll('#view .tourist.bench')].map((e) => Math.round(XY(e)[0]));
      const ringNow = () => Object.fromEntries(tourists().filter((e) => !e.matches('.bench, .cr-takahashi')).map((e) => [e.dataset.who, XY(e).map(Math.round)])), ring = ringNow(), meal = offGround('nekojima');
      await wait(2500); const held = ringNow(), heldOff = offGround('nekojima');   // a while at it (the tour's waits a twentieth: many a jostle)
      await until(() => document.querySelector('#view .cr-takahashi .ev-mark'), 15000); CRUISE.next();
      await until(() => y() && y().dataset.place === 'harbor', 8000); await wait(60); const home = tourists().map((e) => XY(e).map(Math.round)), quay = [Math.round(yh.X), Math.round(yh.Y)];
      await until(() => card(), 20000); await until(() => !document.querySelector('#view .tourist.walk, #view .tourist.run'), 15000); const back = offGround('harbor');
      window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q)); await drive(() => !!state.cruise.done.tn, 60000);   // seen off
      return JSON.stringify({ bar, caps, first, hero, there, seats, sat, ring, held, meal, heldOff, home, quay, back, done: Object.keys(state.cruise.done), crowd: NJTRIP.stops[1].crowd, errs }); })()"""))
    assert r['bar'] == '搭船去猫島', r
    assert r['caps'] == ['⛵ 大家一起搭船去猫島', '⛵ 大家一起搭船去みなと漁港'], r   # ⛵ both ways, the screen faded
    assert len(r['first']) == 14 and all(abs(x - r['hero'][0]) < 60 for x, _ in r['first']), r   # 高橋 and the thirteen up off the pier round the hero
    assert r['there'] == [] and r['meal'] == [] and r['heldOff'] == [], r   # on the island's walkable ground, standing at the meal too
    assert len(r['seats']) >= 6 and set(r['sat']) <= set(r['seats']) and len(set(r['sat'])) == len(r['sat']), r   # the seawall, the bench, the crates: one to a seat
    assert len(r['sat']) == min(13, len(r['seats'])) and len(r['ring']) == 13 - len(r['sat']), r   # a seat each while there are any, the rest standing
    cx, cy = r['crowd']
    for ring in (r['ring'], r['held']):
        xs, ys = [p[0] for p in ring.values()], [p[1] for p in ring.values()]
        assert min(xs) < cx < max(xs) and min(ys) < cy < max(ys), r   # round the crowd's spot — and still, a while later
    assert sorted(r['held']) == sorted(r['ring']) and all(abs(r['held'][k][0] - p[0]) <= 30 and abs(r['held'][k][1] - p[1]) <= 12 for k, p in r['ring'].items()), r   # each a step or two about their own place in it, none drifting off
    assert len(r['home']) == 14 and all(abs(x - r['quay'][0]) < 60 for x, _ in r['home']) and r['back'] == [], r   # off 健二's boat at the harbour, on its ground
    assert r['done'] == ['tn'] and r['errs'] == [], r

def test_kenji_takes_you_to_the_cat_island_after_trip_nine_in_his_hours(b):
    # spec §2.3: t9 done, 健二 at the harbour in his hours there (10–14) asks 「ねこじま、いくか？」 — はい: over in his boat (⛵, free);
    # いいえ: he lets it be and the hero stays. Before t9, or anywhere else (the beach at 8), his ordinary word; at 16 he is not there
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.town.seen = { kenji: 1 }; saveState();
      await go('harbor', 12); const before = await ask(); TALK.close();
      state.cruise.done.t9 = '2026-11-09'; saveState();
      await go('beach', 8); const beach = await ask(); TALK.close();
      await go('harbor', 16); const late = !!kenji();
      await go('harbor', 12); const offer = await ask(); const no = await reply('later'); const after = { ja: said(), hash: location.hash, neko: localStorage.getItem('nq_neko') }; TALK.close(); await wait(300);
      const stays = { hash: location.hash, place: y().dataset.place };
      const yen = yenBalance(); await ask(); const yes = await reply('boat'); const go1 = said(); document.querySelector('.talk').click();
      await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(300);
      return JSON.stringify({ before, beach, late, offer, no, after, stays, yes, go1, caps, hash: location.hash, place: y().dataset.place, neko: localStorage.getItem('nq_neko'), paid: yen - yenBalance(), hero: [Math.round(yh.X), Math.round(yh.Y)], errs }); })()"""))
    assert 'ねこじま' not in r['before']['ja'] and r['before']['replies'] == [], r   # before t9: his own word
    assert 'ねこじま' not in r['beach']['ja'] and r['beach']['replies'] == [], r   # on the beach at 8: not there to sail
    assert not r['late'], r   # at 16 he is not at the harbour
    assert r['offer']['ja'] == 'ねこじま、いくか？' and r['offer']['replies'] == ['boat:はい、おねがいします。', 'later:いいえ、また こんど。'], r
    assert r['no'] == 'いいえ、また こんど。' and r['after']['ja'] == 'そうか。' and r['after']['hash'] == '#/harbor' and not r['after']['neko'], r
    assert r['stays'] == {'hash': '#/harbor', 'place': 'harbor'}, r   # いいえ: still at the harbour
    assert r['yes'] == 'はい、おねがいします。' and r['go1'] == '乗れ。' and r['caps'] and r['caps'][-1].startswith('⛵') and '猫島' in r['caps'][-1], r
    assert r['hash'] == '#/nekojima' and r['place'] == 'nekojima' and r['neko'] == '1' and r['paid'] == 0, r   # over in his boat, free
    assert r['hero'][0] < -250 and r['errs'] == [], r   # up off the pier at the island's left

def test_on_the_island_kenji_waits_by_his_boat_and_takes_you_back_at_any_hour(b):
    # spec §2.3: on the island off a tour 健二 waits by his boat whatever the hour (20:00: none of his hours); a reload keeps the hero
    # there; his boat tapped, or he, asks 「かえるか？」 — はい: back to みなと漁港 off his boat (nq_neko gone); いいえ: he waits on
    out = b.run([("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
        state.town.seen = { kenji: 1 }; state.cruise.done.t9 = '2026-11-09'; saveState(); await go('harbor', 12); NEKO.ride('nekojima');
        await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(300);
        await go('nekojima', 20, 'night'); const night = { at: on(), boat: TOWN.SPOTS.nekojima.boat, hour: TOWNEV.now() };
        return JSON.stringify(Object.assign(night, { errs })); })()"""),
      ("nav", "about:blank"), ("nav", URL + "#/nekojima"), ("wait", READY), ("eval", "(async () => { " + KIT + NJKIT + """ for (let i = 0; i < 40 && !(y() && kenji()); i++) await wait(100);
        return JSON.stringify({ hash: location.hash, place: y() && y().dataset.place, at: on(), toast: document.getElementById('toast').textContent }); })()"""),
      ("eval", "(async () => { " + KIT + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
        const k = await ask(); const stay = await reply('stay'); const waits = { hash: location.hash, at: on() }; TALK.close();
        const boat = y().querySelector('.use-btn[data-use="fune"]'); boat.click(); await until(() => card(), 6000); await wait(100); const viaBoat = { ja: said(), replies: replies() };
        const yes = await reply('boat'); const go1 = said(); document.querySelector('.talk').click();
        await until(() => y() && y().dataset.place === 'harbor', 8000); await wait(300);
        return JSON.stringify({ k, stay, waits, viaBoat, yes, go1, caps, hash: location.hash, neko: localStorage.getItem('nq_neko'), hero: [Math.round(yh.X), Math.round(yh.Y)], from: WAYS['boat>harbor'] ? WAYS['boat>harbor'].in().map((q) => q.map(Math.round)) : null, errs }); })()""")], timeout=150)
    night, reload, back = (json.loads(x) for x in out)
    assert night['hour'] == 20 and night['at'] and abs(night['at'][0] - night['boat']['X']) < 30, night   # by his boat at 20:00
    assert reload['hash'] == '#/nekojima' and reload['place'] == 'nekojima' and reload['at'], reload   # a reload: still on the island, he there
    assert back['k']['ja'] == 'かえるか？' and back['k']['replies'] == ['boat:はい、おねがいします。', 'stay:いいえ、もう すこし います。'], back
    assert back['stay'] == 'いいえ、もう すこし います。' and back['waits']['hash'] == '#/nekojima' and back['waits']['at'], back   # he waits on
    assert back['viaBoat']['ja'] == 'かえるか？' and len(back['viaBoat']['replies']) == 2, back   # his boat tapped: the same question
    assert back['yes'] == 'はい、おねがいします。' and back['go1'] == '乗れ。' and back['caps'] and back['caps'][-1].startswith('⛵'), back
    assert back['hash'] == '#/harbor' and not back['neko'] and back['errs'] == [], back   # back at みなと漁港
    assert back['from'] and abs(back['hero'][0] - back['from'][1][0]) < 40, back   # off his boat there

def test_every_cat_answers_a_tap(b):
    # spec §2.3: 8–12 cats about the island in coats and poses of their own, each one to tap with a doing of its own (its part: fx) and
    # a sound (meow, purr); the bench, the seawall and the fish crates sat on, the shrine bowed to, the sign read, 健二's boat; the
    # island's sounds — the sea, gulls by day, a cat now and then
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.settings.ambientVol = 1; saveState(); localStorage.setItem('nq_neko', '1');   // as if 健二 had brought the hero over
      const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      const view = document.getElementById('view'), pops = [], fx = [];
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) pops.push(n.textContent); }))).observe(view, { childList: true, subtree: true });
      new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx && e.classList.length) fx.push(e.dataset.fx + '.' + [...e.classList].join('.')); })).observe(view, { attributes: true, attributeFilter: ['class'], subtree: true });
      await go('nekojima', 12); const amb = { day: [SND.scene(), SND.layers(), SND.later('nekojima').map((x) => x[0])] };
      const out = {};
      for (const t of PLACE_USE.nekojima.filter((q) => !q.when || q.when())) {
        const btn = y().querySelector(`.use-btn[data-use="${t.id}"]`); if (!btn) { out[t.id] = 'no button'; continue; }
        pops.length = 0; toasts.length = 0; fx.length = 0; TALK.close(); btn.click(); await wait(1500);
        out[t.id] = { name: t.name, fx: t.fx || '', did: fx.slice(), pops: pops.slice(), toasts: toasts.slice(), sat: !!document.querySelector('#view .yhero.bench'), talk: !!card(), snd: useSound('nekojima', t).filter(Boolean), part: !!(t.fx && y().querySelector(`.land [data-fx="${t.fx}"]`)) }; }
      TALK.close(); await go('nekojima', 22, 'night'); amb.night = [SND.scene(), SND.layers()]; toast = realT;
      const known = async (n) => Boolean(SND.SYNTH[n]) || (await fetch('sounds/' + n + '-1.m4a', { method: 'HEAD' })).ok, silent = [];
      for (const [id, x] of Object.entries(out)) { if (!x.snd || !x.snd.length) silent.push(id); else for (const n of x.snd) if (!(await known(n))) silent.push(id + ':' + n); }
      return JSON.stringify({ out, amb, silent, errs }); })()"""))
    cats = {k: x for k, x in r['out'].items() if isinstance(x, dict) and x['name'].endswith('貓')}
    assert 8 <= len(cats) <= 12, r['out'].keys()
    assert len({x['fx'] for x in cats.values()}) == len(cats) and all(x['fx'] and x['part'] for x in cats.values()), cats   # each its own moving part
    for k, x in cats.items():
        assert any(f.startswith(x['fx'] + '.') for f in x['did']) and x['pops'], (k, x)   # tapped: it does something, a word pops up
        assert set(x['snd']) <= {'meow', 'purr'} and x['snd'], (k, x)   # the cats' own sounds
    assert len({tuple(x['did'][0].split('.')[1:]) for x in cats.values()}) >= 4, cats   # purring, rolling over, walking off, a meow … not all alike
    things = {k: x for k, x in r['out'].items() if k not in cats}
    assert all(isinstance(x, dict) for x in things.values()), things   # each has its button
    assert {'bench', 'jinja', 'fuda', 'fune'} <= set(things), things.keys()
    sits = [k for k, x in things.items() if x['sat']]
    assert 'bench' in sits and len(sits) >= 3, things   # the bench, and the seawall and the crates (for a meal on the pier)
    assert things['jinja']['pops'] and things['fuda']['toasts'] and 'ねこに えさを あげないで ください' in ''.join(things['fuda']['toasts'] + things['fuda']['pops']), things
    assert things['fune']['talk'] or things['fune']['pops'], things   # 健二's boat: his question
    assert r['silent'] == [], r   # each a sound there is
    assert r['amb']['day'][0] == 'nekojima' and 'waves' in r['amb']['day'][1] and 'gulls' in r['amb']['day'][1] and 'meow' in r['amb']['day'][2], r['amb']
    assert r['amb']['night'][0] == 'nekojima' and 'waves' in r['amb']['night'][1] and 'gulls' not in r['amb']['night'][1], r['amb']
    assert r['errs'] == [], r

def test_the_island_is_shut_to_a_typed_url_before_anyone_took_you(b):
    # spec §2.3: 猫島 only by boat — t9 not done and no tour there: a typed #/nekojima (or a reload on it) lands on みなと漁港 with a word
    # why; a tour's group merely next for it, the same; its group there (or the hero brought by 健二) opens it; back from it, shut again
    out = b.run([("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
        const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
        const typed = async (h) => { toasts.length = 0; location.hash = h; await wait(600); return { hash: location.hash, place: y() && y().dataset.place, toasts: toasts.slice(), isle: !!(y() && y().querySelector('.nj-land')) }; };
        await go('town', 12); const fresh = await typed('#/nekojima');
        sail('nj', 'harbor'); await go('town', 12); const next = await typed('#/nekojima');   // the island next for the tour, its group still at the harbour
        sail('nj', 'nekojima'); await go('town', 12); const tour = await typed('#/nekojima');   // its group there
        state.cruise.on = null; saveState(); localStorage.setItem('nq_neko', '1'); await go('town', 12); const brought = await typed('#/nekojima');
        localStorage.removeItem('nq_neko'); await go('town', 12); const after = await typed('#/nekojima'); toast = realT;
        localStorage.setItem('nq_cruise_told', dateStr(sceneDate()));   // the far ship's word told already on the real day the reload is on (its toast would come over ours)
        return JSON.stringify({ fresh, next, tour, brought, after, errs }); })()"""),
      ("nav", "about:blank"), ("nav", URL + "#/nekojima"), ("wait", READY), ("eval", """(async () => { await new Promise((q) => setTimeout(q, 600)); const y = document.querySelector('#view .yard');
        return JSON.stringify({ hash: location.hash, place: y && y.dataset.place, toast: document.getElementById('toast').textContent }); })()""")], timeout=120)
    r, reload = (json.loads(x) for x in out)
    for k in ('fresh', 'next', 'after'):
        x = r[k]
        assert x['hash'] == '#/harbor' and x['place'] == 'harbor' and not x['isle'] and any('猫島' in m for m in x['toasts']), (k, x)   # the harbour, said why
    for k in ('tour', 'brought'):
        x = r[k]
        assert x['hash'] == '#/nekojima' and x['place'] == 'nekojima' and x['isle'], (k, x)   # open: its group there, or 健二 brought the hero
    assert reload['hash'] == '#/harbor' and reload['place'] == 'harbor' and '猫島' in reload['toast'], reload   # a reload with no one to have brought him: the same
    assert r['errs'] == [], r

def test_on_a_tour_kenji_is_the_trips_and_never_sails_the_hero_off_alone(b):
    # 2026-12-01 (the review, fix round 1): while a tour is under way there is no ferry — 健二 brought out at the harbour for a stop (as
    # t9 has him) asks no 「ねこじま、いくか？」; on the island with the tour's group, a flag left from a ride the hero never came back from
    # (out by the menu) neither draws 健二 by his boat nor lets his boat take the hero off alone: the tour goes on, back by boat with them,
    # and its boat lets the flag go (the island shut again after)
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      state.town.seen = {}; state.cruise.done.t9 = '2026-11-09'; saveState(); fast();
      NJTRIP.stops[0].cast = { kenji: [-160, 104] }; sail('hi', 'harbor'); await go('harbor', 12);   // the tour's first stop has 健二 over for it
      await drive(() => state.cruise.on.stop === 'nj' && !card(), 30000); await wait(200);
      const harbor = { kenji: !!kenji(), at: on(), ask: NEKO.ask('kenji', 'harbor') }; Object.assign(harbor, await ask()); TALK.close();
      localStorage.setItem('nq_neko', '1'); sail('bye', 'nekojima'); await go('nekojima', 20);   // the group on the island, back by boat next; a stale flag
      const isle = { place: y().dataset.place, kenji: !!kenji(), ask: NEKO.ask('kenji', 'nekojima'), away: NEKO.away(), open: NEKO.open() };
      toasts.length = 0; y().querySelector('.use-btn[data-use="fune"]').click(); await wait(1500);
      const tapped = { hash: location.hash, place: y().dataset.place, talk: !!card(), on: state.cruise.on && state.cruise.on.place, caps: caps.length, toasts: toasts.slice() };
      await drive(() => !!state.cruise.done.tn, 60000); await wait(200);
      const box = document.querySelector('.cr-result'); if (box) box.querySelector('.crr-ok').click(); await wait(200); TALK.close();
      const after = { done: Object.keys(state.cruise.done).sort(), neko: localStorage.getItem('nq_neko'), caps: caps.slice() };
      location.hash = '#/nekojima'; await wait(600); after.typed = location.hash; toast = realT;
      return JSON.stringify({ harbor, isle, tapped, after, errs }); })()"""))
    h, isle, tapped, after = r['harbor'], r['isle'], r['tapped'], r['after']
    assert h['kenji'] and h['ask'] is None and 'ねこじま' not in h['ja'] and h['replies'] == [], h   # brought out for the stop: his own word, no ferry
    assert isle['place'] == 'nekojima' and not isle['kenji'] and isle['ask'] is None and not isle['away'] and isle['open'], isle   # open for the group, no 健二 by the boat
    assert tapped['hash'] == '#/nekojima' and tapped['place'] == 'nekojima' and not tapped['talk'] and tapped['on'] == 'nekojima' and tapped['caps'] == 0, tapped
    assert any('大家一起' in m for m in tapped['toasts']), tapped   # his boat: they all go back on it at the tour's end
    assert after['done'] == ['t9', 'tn'] and after['caps'] == ['⛵ 大家一起搭船去みなと漁港'], after   # the tour went on, back by boat with them
    assert not after['neko'] and after['typed'] == '#/harbor' and r['errs'] == [], r   # the stale flag let go: the island shut again

def test_kenji_counts_as_met_at_the_harbour_once_trip_nine_is_done_and_offers_only_in_his_hours(b):
    # ruling R8: with none of his town events had (nothing seen), 健二 is drawn at the harbour by his hours once t9 is done and offers the
    # ride — before t9 he is not there for this learner; met at the harbour only (not on the beach). His offer goes by his hours there
    # itself (10:00–14:00): 13:30 yes, 14:00 none. One ride at a time: a second asked for while the first fades is let be
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.town.seen = {}; saveState();
      await go('harbor', 12); const before = { kenji: !!kenji(), ask: NEKO.ask('kenji', 'harbor') };
      state.cruise.done.t9 = '2026-11-09'; saveState();
      await go('harbor', 12); const noon = Object.assign({ kenji: !!kenji() }, await ask()); TALK.close();
      await go('harbor', 13.5); const late = { kenji: !!kenji(), ask: !!NEKO.ask('kenji', 'harbor') };
      await go('harbor', 14); const closing = { kenji: !!kenji(), ask: NEKO.ask('kenji', 'harbor') };
      await go('beach', 8); const beach = { kenji: !!kenji() };
      await go('harbor', 12); const c0 = caps.length; NEKO.ride('nekojima'); NEKO.ride('harbor');   // the second while the first fades
      await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(500);
      const once = { caps: caps.slice(c0), place: y().dataset.place, hash: location.hash, neko: localStorage.getItem('nq_neko') };
      return JSON.stringify({ before, noon, late, closing, beach, once, errs }); })()"""))
    assert r['before'] == {'kenji': False, 'ask': None}, r   # t9 not done, nothing seen: not there for this learner
    assert r['noon']['kenji'] and r['noon']['ja'] == 'ねこじま、いくか？' and r['noon']['replies'] == ['boat:はい、おねがいします。', 'later:いいえ、また こんど。'], r
    assert r['late'] == {'kenji': True, 'ask': True} and r['closing'] == {'kenji': False, 'ask': None}, r   # 13:30 still; at 14:00 gone, no offer
    assert r['beach'] == {'kenji': False}, r   # met at the harbour only
    assert r['once'] == {'caps': ['⛵ 搭健二的船去猫島'], 'place': 'nekojima', 'hash': '#/nekojima', 'neko': '1'}, r   # one ride, the first
    assert r['errs'] == [], r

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
                failed += 1; print("FAIL", t.__name__, "-", str(err)[:600])
    finally:
        srv.terminate()
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
