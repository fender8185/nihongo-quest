"""2026-12-01 (docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md §1.2, §2): the places the cruise's trips t7–t10 go to —
ロイヤル・かもめ号's deck (#/deck, out of doors, side on) and its dining room 「レストラン かもめ」 (#/dining, a room at 45°), up and
down the gangway at みなと漁港 while a tour is aboard, and nowhere near them otherwise: a tap on the ramp, a typed URL or a reload
then lands on the quay with 「現在不能上船」. 猫島 (#/nekojima, out of doors): a tour goes out to it and back by boat (go: 'boat'),
and once t9 is done 健二 takes the hero over in his boat in his hours at the harbour and back from the island at any hour; no one
gets there otherwise. そば処しらさぎ (#/soba, a room at 45°): its door on 白鷺城's map left of the gate, open at lunch while 源三 is in
(11:00–14:00), else shut with the hours it keeps — and open whatever the hour to a tour's group lunching there."""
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
    # spec §2.3: t9 done, 健二 at the harbour in his hours there (10–21) asks 「ねこじま、いくか？」 — はい: over in his boat (⛵, free);
    # いいえ: he lets it be and the hero stays. Before t9, or anywhere else (the beach at 8), his ordinary word; at 21 he is not there
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.town.seen = { kenji: 1 }; saveState();
      await go('harbor', 12); const before = await ask(); TALK.close();
      state.cruise.done.t9 = '2026-11-09'; saveState();
      await go('beach', 8); const beach = await ask(); TALK.close();
      await go('harbor', 21); const late = !!kenji();
      await go('harbor', 12); const offer = await ask(); const no = await reply('later'); const after = { ja: said(), hash: location.hash, neko: localStorage.getItem('nq_neko') }; TALK.close(); await wait(300);
      const stays = { hash: location.hash, place: y().dataset.place };
      const yen = yenBalance(); await ask(); const yes = await reply('boat'); const go1 = said(); document.querySelector('.talk').click();
      await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(300);
      return JSON.stringify({ before, beach, late, offer, no, after, stays, yes, go1, caps, hash: location.hash, place: y().dataset.place, neko: localStorage.getItem('nq_neko'), paid: yen - yenBalance(), hero: [Math.round(yh.X), Math.round(yh.Y)], errs }); })()"""))
    assert 'ねこじま' not in r['before']['ja'] and r['before']['replies'] == [], r   # before t9: his own word
    assert 'ねこじま' not in r['beach']['ja'] and r['beach']['replies'] == [], r   # on the beach at 8: not there to sail
    assert not r['late'], r   # at 21 he is not at the harbour (his hours there end then)
    assert r['offer']['ja'] == 'ねこじま、いくか？' and r['offer']['replies'] == ['boat:はい、おねがいします。', 'later:いいえ、また こんど。'], r
    assert r['no'] == 'いいえ、また こんど。' and r['after']['ja'] == 'そうか。' and r['after']['hash'] == '#/harbor' and not r['after']['neko'], r
    assert r['stays'] == {'hash': '#/harbor', 'place': 'harbor'}, r   # いいえ: still at the harbour
    assert r['yes'] == 'はい、おねがいします。' and r['go1'] == '乗れ。' and r['caps'] and r['caps'][-1].startswith('⛵') and '猫島' in r['caps'][-1], r
    assert r['hash'] == '#/nekojima' and r['place'] == 'nekojima' and r['neko'] == '1' and r['paid'] == 0, r   # over in his boat, free
    assert r['hero'][0] < -250 and r['errs'] == [], r   # up off the pier at the island's left

def test_kenji_ferries_10_to_21(b):
    # 2026-12-03 (spec §1.4): 健二 takes the hero over from the harbour 10:00-21:00 (was 10-14): at 20:00 he stands there and offers
    # 「ねこじま、いくか？」; at 21:00 he is not at the harbour and is at the izakaya (21-23); the beach at 8 is his as ever; and the
    # shut island's note says 10:00〜21:00
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.town.seen = { kenji: 1 }; state.cruise.done.t9 = '2026-11-09'; saveState();
      await go('harbor', 20); const evening = { kenji: !!kenji(), offer: await ask() }; TALK.close();
      await go('harbor', 21); const nine = { kenji: !!kenji(), ask: NEKO.ask('kenji', 'harbor') };
      await go('izakaya', 21); const izakaya = !!kenji();
      await go('beach', 8); const beach = !!kenji();
      const hours = TOWN.CAST.kenji.hours.map((h) => h.slice(0, 3)), at = (h) => (TOWNEV.whereIs('kenji', h, new Date(2026, 10, 10)) || {}).place;
      return JSON.stringify({ evening, nine, izakaya, beach, hours, places: [at(9.9), at(10), at(20.9), at(21), at(22.9)], shut: NEKO.shutSay(), errs }); })()"""))
    assert r['evening']['kenji'] and r['evening']['offer']['ja'] == 'ねこじま、いくか？', r   # 20:00: at the harbour, offering the ride
    assert r['nine'] == {'kenji': False, 'ask': None}, r   # 21:00: not at the harbour, no offer
    assert r['izakaya'] and r['beach'], r   # at the izakaya from 21; the beach at 8 is his morning
    assert r['hours'] == [[5, 10, 'beach'], [10, 21, 'harbor'], [21, 23, 'izakaya']] and r['places'] == ['beach', 'harbor', 'harbor', 'izakaya', 'izakaya'], r
    assert '10:00〜21:00' in r['shut'] and '14:00' not in r['shut'], r   # the shut island's note
    assert r['errs'] == [], r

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
    # spec §2.3: 8–12 cats about the island in coats and poses of their own, each with a doing of its own (its part: fx) and a sound
    # (meow, purr); the bench, the seawall and the fish crates sat on, the shrine bowed to, the sign read, 健二's boat; the island's
    # sounds — the sea, gulls by day, a cat now and then. 2026-12-02 (嚕貓 v2, §1.1): a cat within reach tapped opens its close-up as the
    # hero gets there — no greeting in the scene, no word, no toast (shut before the next tap); the one up on the roof, out of reach,
    # still wakes to a tap with its own doing and word.
    # Each tapped as a finger taps it (2026-12-02, B4: .click() never knew what was over a button): the camera over its button, a trusted
    # tap where elementFromPoint finds that button — a cat's at its middle, a thing's where no cat's button is over it — at 390 × 844
    setup = "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ window.__errs = []; window.addEventListener('error', (e) => window.__errs.push(String(e.message)));
      state.settings.ambientVol = 1; saveState(); localStorage.setItem('nq_neko', '1');   // as if 健二 had brought the hero over
      const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      const view = document.getElementById('view'), pops = [], fx = [];
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) pops.push(n.textContent); }))).observe(view, { childList: true, subtree: true });
      new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx && e.classList.length) fx.push(e.dataset.fx + '.' + [...e.classList].join('.')); })).observe(view, { attributes: true, attributeFilter: ['class'], subtree: true });
      await go('nekojima', 12); const amb = { day: [SND.scene(), SND.layers(), SND.later('nekojima').map((x) => x[0])] };
      // the camera over a thing's button (held there), and where a finger touches that button: a cat's middle, else the first spot of it
      // (a 7 × 7 grid over it) no other button is over — null if none
      const aim = (id) => { const t = PLACE_USE.nekojima.find((q) => q.id === id), btn = y().querySelector(`.use-btn[data-use="${id}"]`); if (!btn) return null;
        YCAM.free = true; yCamTo(y(), (parseFloat(btn.style.marginLeft) + parseFloat(btn.style.width) / 2) * ycam.YW / 1200);
        const r = btn.getBoundingClientRect(), hit = (x, yy) => { const e = document.elementFromPoint(x, yy); return Boolean(e && btn.contains(e)); };
        const pts = [[0.5, 0.5]].concat(NEKO.CAT_AT[id] ? [] : [...Array(49).keys()].map((k) => [(k % 7 + 0.5) / 7, (Math.floor(k / 7) + 0.5) / 7]));
        const p = pts.map(([a, c]) => [r.left + r.width * a, r.top + r.height * c]).find(([x, yy]) => hit(x, yy)); return p || null; };
      window.__t = { y, go, wait, card, aim, toasts, pops, fx, realT, amb, out: {},
        reset: () => { NADE.close('route'); TALK.close(); pops.length = 0; toasts.length = 0; fx.length = 0; },
        took: (id) => { const t = PLACE_USE.nekojima.find((q) => q.id === id); return { name: t.name, fx: t.fx || '', did: fx.slice(), pops: pops.slice(), toasts: toasts.slice(), sat: !!document.querySelector('#view .yhero.bench'), talk: !!card(), nade: (NADE.now() || {}).id || null, snd: useSound('nekojima', t).filter(Boolean), part: !!(t.fx && y().querySelector(`.land [data-fx="${t.fx}"]`)), tapped: Boolean(window.__aimed) }; } };
      return JSON.stringify(PLACE_USE.nekojima.filter((q) => !q.when || q.when()).map((t) => t.id)); })()"""
    ids = json.loads(b.run([("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", setup)], timeout=90)[-1])
    steps = []
    for tid in ids:
        steps += [("eval", "(() => { window.__t.reset(); window.__aimed = null; return 1; })()"), ("tap", "(window.__aimed = window.__t.aim('%s'))" % tid),
                  ("eval", "(async () => { await window.__t.wait(1500); window.__t.out['%s'] = window.__t.took('%s'); return 1; })()" % (tid, tid))]
    steps.append(("eval", """(async () => { const T = window.__t, out = T.out; NADE.close('route'); TALK.close(); await T.go('nekojima', 22, 'night'); T.amb.night = [SND.scene(), SND.layers()]; toast = T.realT;
      const known = async (n) => Boolean(SND.SYNTH[n]) || (await fetch('sounds/' + n + '-1.m4a', { method: 'HEAD' })).ok, silent = [];
      for (const [id, x] of Object.entries(out)) { if (!x.snd || !x.snd.length) silent.push(id); else for (const n of x.snd) if (!(await known(n))) silent.push(id + ':' + n); }
      return JSON.stringify({ out, amb: T.amb, silent, errs: window.__errs }); })()"""))
    r = json.loads(b.run(steps, timeout=90)[-1])
    assert all(x['tapped'] for x in r['out'].values()), {k: x['tapped'] for k, x in r['out'].items()}   # each where a finger touches it
    cats = {k: x for k, x in r['out'].items() if isinstance(x, dict) and x['name'].endswith('貓')}
    assert 8 <= len(cats) <= 12, r['out'].keys()
    assert len({x['fx'] for x in cats.values()}) == len(cats) and all(x['fx'] and x['part'] for x in cats.values()), cats   # each its own moving part
    for k, x in cats.items():
        assert set(x['snd']) <= {'meow', 'purr'} and x['snd'], (k, x)   # the cats' own sounds (as they answer 「またね」, their doings now and then)
        if k == 'hachi': assert any(f.startswith(x['fx'] + '.') for f in x['did']) and x['pops'] and not x['nade'], (k, x)   # out of reach: it wakes, a word pops up
        else: assert x['nade'] == k and x['did'] == [] and x['pops'] == [] and x['toasts'] == [], (k, x)   # its close-up at once: no greeting, no word, no toast
    assert 'hachi' in cats and len(cats) == 10, cats.keys()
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
    # itself (10:00–21:00): 20:30 yes, 21:00 none. One ride at a time: a second asked for while the first fades is let be
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + NJ + NJKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.town.seen = {}; saveState();
      await go('harbor', 12); const before = { kenji: !!kenji(), ask: NEKO.ask('kenji', 'harbor') };
      state.cruise.done.t9 = '2026-11-09'; saveState();
      await go('harbor', 12); const noon = Object.assign({ kenji: !!kenji() }, await ask()); TALK.close();
      await go('harbor', 20.5); const late = { kenji: !!kenji(), ask: !!NEKO.ask('kenji', 'harbor') };
      await go('harbor', 21); const closing = { kenji: !!kenji(), ask: NEKO.ask('kenji', 'harbor') };
      await go('beach', 8); const beach = { kenji: !!kenji() };
      await go('harbor', 12); const c0 = caps.length; NEKO.ride('nekojima'); NEKO.ride('harbor');   // the second while the first fades
      await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(500);
      const once = { caps: caps.slice(c0), place: y().dataset.place, hash: location.hash, neko: localStorage.getItem('nq_neko') };
      return JSON.stringify({ before, noon, late, closing, beach, once, errs }); })()"""))
    assert r['before'] == {'kenji': False, 'ask': None}, r   # t9 not done, nothing seen: not there for this learner
    assert r['noon']['kenji'] and r['noon']['ja'] == 'ねこじま、いくか？' and r['noon']['replies'] == ['boat:はい、おねがいします。', 'later:いいえ、また こんど。'], r
    assert r['late'] == {'kenji': True, 'ask': True} and r['closing'] == {'kenji': False, 'ask': None}, r   # 20:30 still; at 21:00 gone, no offer
    assert r['beach'] == {'kenji': False}, r   # met at the harbour only
    assert r['once'] == {'caps': ['⛵ 搭健二的船去猫島'], 'place': 'nekojima', 'hash': '#/nekojima', 'neko': '1'}, r   # one ride, the first
    assert r['errs'] == [], r

# そば処しらさぎ (spec §2.4), with KIT: the toasts and the words popping up caught; 源三 (where he stands, as drawn); its door on 白鷺城's
# map tapped at an hour — where the hero is then, 源三 and where his spot behind the counter is (SPOTS.soba.kitchen), what was said
SBKIT = """const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
  const pops = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) pops.push(n.textContent); }))).observe(document.getElementById('view'), { childList: true, subtree: true });
  const genzo = () => y() && y().querySelector('.npc-genzo'), kitchen = () => { const k = TOWN.SPOTS.soba.kitchen; return isoXY(k.u, k.v).map(Math.round); };
  const door = async (h) => { await go('castle', h); const btn = y().querySelector('.use-btn[data-use="soba"]'); if (!btn) return { btn: false };
    toasts.length = 0; pops.length = 0; btn.click(); await until(() => (y() && y().dataset.place === 'soba') || toasts.length, 8000); await wait(400);
    const g = genzo(); return { btn: true, place: y().dataset.place, hash: location.hash, genzo: g ? XY(g).map(Math.round) : null, kitchen: kitchen(), toasts: toasts.slice(), pops: pops.slice() }; };"""

def test_the_soba_shop_opens_off_the_castle_at_lunch_with_genzo(b):
    # spec §2.4: そば処しらさぎ's door on 白鷺城's map, left of the gate — at 11:00 and at 13:59 the hero goes in (#/soba) and 源三 is behind
    # its counter (SPOTS.soba.kitchen); at 10:59 and at 14:00 the door says 「じゅんびちゅう…」 and the hours it keeps; at 16:00 源三 is at
    # 月の湯 as ever and not in the shop (typed: the shop without him, ruling R9)
    r = json.loads(ev(b, "(async () => { " + FRESH + SBKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const t = PLACE_USE.castle.find((q) => q.id === 'soba'), at = {};
      for (const [k, h] of [['11:00', 11], ['13:59', 13 + 59 / 60], ['10:59', 10 + 59 / 60], ['14:00', 14]]) at[k] = await door(h);
      state.town.seen.genzo = 1; saveState(); await go('sento', 16); const sento = !!genzo();
      await go('soba', 16); const shop = { place: y().dataset.place, genzo: !!genzo(), where: (TOWNEV.whereIs('genzo', 16, TOWNEV.today()) || {}).place };
      toast = realT; return JSON.stringify({ box: t ? t.box : null, at, sento, shop, errs }); })()"""))
    assert r['box'] and r['box'][2] < 150, r   # its door on the castle's map left of the gate (its stone base from x 150)
    for k in ('11:00', '13:59'):
        x = r['at'][k]
        assert x['btn'] and x['place'] == 'soba' and x['hash'] == '#/soba' and x['genzo'] == x['kitchen'] and not x['toasts'], (k, x)   # in; 源三 behind his counter
    for k in ('10:59', '14:00'):
        x = r['at'][k]
        assert x['btn'] and x['place'] == 'castle' and x['hash'] == '#/castle' and x['toasts'] == ['そば処しらさぎ 11:00〜14:00 營業。'] and 'じゅんびちゅう…' in x['pops'], (k, x)   # shut: when it opens
    assert r['sento'] and r['shop'] == {'place': 'soba', 'genzo': False, 'where': 'sento'} and r['errs'] == [], r   # 16:00: at 月の湯, not in the shop

def test_soba_is_bought_and_eaten_by_the_menus_rules(b):
    # spec §2.4 (TOWN.MENU.soba): on a new account (m2: N5 not yet passed) ざるそば 700 and かけそば 600 are there from the first — the
    # course's そば is 「旁邊」, no word to learn — 天ぷらそば 1,300 once 天ぷら is learned, きつねうどん 700 once うどん is; bought from 源三 (the
    # price said his way, 〜じゃ), paid in 円, had at his counter on a screen of its own (≥3 lines of how it looks, ≥5 of how it is),
    # stamped into 美食手帳 the first time; two foods a day — the third he is too full for, nothing paid
    r = json.loads(ev(b, "(async () => { " + FRESH + SBKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.currentUnit = 'm2'; state.cruise.res = { t1: { first: 20, asks: 20, koto: 40, yen: 5000, grade: 0, day: '2026-11-10' } }; state.purse = { spent: {}, book: {} }; saveState();
      const learn = (...ws) => { const d = todayStr(); REG.vocab.filter((v) => ws.includes(jaPlain(v.w))).forEach((v) => { state.srs[v.key] = { b: 3, due: addDays(d, 9), n: 4, ok: 4, ng: 0, s: 9, d: 5, last: addDays(d, -2), intro: addDays(d, -20), lrn: addDays(d, -2) }; }); saveState(); };
      const menu = async () => { closeModal(); y().querySelector('.use-btn[data-use="menu"]').click(); await until(() => document.querySelector('.menu-card'), 6000); await wait(100);
        return [...document.querySelectorAll('.menu-card .mc-item')].map((e) => (e.classList.contains('locked') ? 'locked:' + e.querySelector('.mc-lock').textContent : e.dataset.item + (e.disabled ? ':off' : ''))); };
      const talk = async () => { const said = []; while (document.querySelector('.talk-card')) { said.push([document.querySelector('.talk-name').firstChild.textContent, document.querySelector('.talk-ja').textContent.trim()]); document.querySelector('.talk').click(); await wait(40); } return said; };
      const eat = async () => { await until(() => document.querySelector('.eat-scene'), 6000); const es = document.querySelector('.eat-scene'); if (!es) return null; const o = { bg: es.querySelector('.es-face').dataset.bg, look: 0, say: 0 };
        while (es.querySelector('.es-face').dataset.mood === 'drool') { o.look += 1; es.querySelector('.es-ok').click(); await wait(60); }
        while (document.querySelector('.eat-scene')) { o.say += 1; document.querySelector('.es-ok').click(); await wait(60); } return o; };
      const buy = async (id) => { await menu(); document.querySelector(`.mc-item[data-item="${id}"]`).click(); await wait(100); const said = await talk(), had = await eat(); await wait(300); return { said, had, stamp: !!document.querySelector('.yen-stamp'), bal: yenBalance() }; };
      await go('soba', 12); const first = await menu();
      const zaru = await buy('zaru'), book = Object.keys(state.purse.book);
      learn('天ぷら'); const second = await menu();
      const ten = await buy('tensoba');
      await menu(); document.querySelector('.mc-item[data-item="kake"]').click(); await wait(100); const full = await talk(), after = yenBalance();
      learn('うどん'); const fourth = await menu(); closeModal();
      const items = TOWN.MENU.soba.items.map((it) => [it[0], it[3], EATSCENE.way(it), (it[4].look || []).length, (it[4].say || []).length, Boolean(YEN.pic(it)), it[4].w || '']);
      toast = realT; return JSON.stringify({ first, zaru, book, second, ten, full, after, fourth, items, keeper: TOWN.MENU.soba.keeper[0], where: YEN.where('soba'), errs }); })()"""))
    assert r['first'] == ['zaru', 'kake', 'locked:學會「てんぷら」這個字，就能點', 'locked:學會「うどん」這個字，就能點'], r['first']   # the two soba from the first
    assert r['zaru']['said'] == [['我', 'ざるそばを ください。'], ['源三', 'よし。700円ななひゃくえんじゃ。']] and r['zaru']['bal'] == 4300, r['zaru']   # ordered, 源三's price, paid
    assert r['zaru']['had']['bg'] == 'soba' and r['zaru']['had']['look'] >= 3 and r['zaru']['had']['say'] >= 5, r['zaru']   # had at his counter
    assert r['zaru']['stamp'] and r['book'] == ['zaru'], r   # into 美食手帳
    assert r['second'][:3] == ['zaru', 'kake', 'tensoba'] and r['second'][3].startswith('locked:'), r['second']   # 天ぷら learned: 天ぷらそば
    assert r['ten']['bal'] == 3000 and r['ten']['had']['bg'] == 'soba' and r['ten']['had']['look'] >= 3 and r['ten']['had']['say'] >= 5, r['ten']
    assert r['full'] == [['我', 'まだ おなかが いっぱいです。'], ['源三', 'また あした どうぞ！']] and r['after'] == 3000, r   # two foods today: full, nothing paid
    assert r['fourth'] == ['zaru', 'kake', 'tensoba', 'kitsune2'], r['fourth']   # うどん learned: きつねうどん
    assert r['keeper'] == 'genzo' and r['where'] == 'soba' and r['errs'] == [], r
    assert {i[0]: (i[1], i[6]) for i in r['items']} == {'zaru': (700, ''), 'kake': (600, ''), 'tensoba': (1300, '天ぷら'), 'kitsune2': (700, 'うどん')}, r['items']
    assert all(i[2] == 'chop' and i[3] >= 3 and i[4] >= 5 and i[5] for i in r['items']), r['items']   # by chopsticks, drawn, ≥3 looks and ≥5 words each

# a trip of the test's own (as t10 will go): the group at 白鷺城, lunch at そば処しらさぎ next (a room's seats: seat), back by bus — 源三
# brought out for it (cast) whatever the hour (SHIP's stop())
SB = """const SBTRIP = { id: 'tb', u: 'm10', title: '白鷺城', stops: [stop('hi', 'harbor', [180, 56], [40, 40]), stop('cs', 'castle', [-380, 60], [-250, 56], { go: 'bus' }),
    stop('sb', 'soba', [6.4, 9.6], [9.0, 8.2], { room: true, seat: true, cast: { genzo: [TOWN.SPOTS.soba.kitchen.u, TOWN.SPOTS.soba.kitchen.v] } }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })] };
  const tour = (id, place) => { if (!TOWN.CRUISE.TRIPS.some((t) => t.id === 'tb')) TOWN.CRUISE.TRIPS.push(SBTRIP);
    state.cruise.on = { trip: 'tb', step: SBTRIP.stops.findIndex((s) => s.id === id), stop: id, place, score: {} }; saveState(); };"""

def test_a_tour_lunches_at_the_soba_shop_whatever_the_hour(b):
    # spec §2.4: at 20:00 (源三's hours there are 11–14) the shop is open to a tour's group with its lunch there next — its door lets
    # them in, 源三 is brought out behind his counter (his hands at the noodles), the thirteen sit down; the tour seen off, it is shut again
    r = json.loads(ev(b, "(async () => { " + FRESH + SHIP + SBKIT + SB + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); tour('sb', 'castle'); await go('castle', 20, 'night');
      const before = { shut: PLACE_SHUT.soba(), open: SOBA.open(), opens: CRUISE.opens('soba') };   // the group at the castle, the shop next
      const d = await drive(() => y() && y().dataset.place === 'soba' && state.cruise.on.stop === 'bye' && !document.querySelector('.talk-card'), 60000); await wait(200);
      const g = genzo(), there = { place: y().dataset.place, hour: TOWNEV.now(), shut: PLACE_SHUT.soba(), genzo: g ? XY(g).map(Math.round) : null, kitchen: kitchen(), hands: !!y().querySelector('.land .sb-hands'),
        sat: document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel').length, standing: tourists().filter((e) => !e.matches('.bench, .kneel')).map((e) => e.dataset.who) };
      await drive(() => !!state.cruise.done.tb, 90000); await wait(200);
      const box = document.querySelector('.cr-result'); if (box) box.querySelector('.crr-ok').click(); await wait(200); TALK.close();
      toast = realT; return JSON.stringify({ before, order: d.order, there, done: Object.keys(state.cruise.done), after: { shut: PLACE_SHUT.soba(), hour: TOWNEV.now() }, errs }); })()"""))
    assert r['before'] == {'shut': False, 'open': False, 'opens': True}, r['before']   # 20:00: not his hours, open for the tour
    assert r['order'][:2] == ['castle', 'soba'] and r['there']['place'] == 'soba' and r['there']['hour'] == 20 and not r['there']['shut'], r
    assert r['there']['genzo'] == r['there']['kitchen'] and r['there']['hands'], r['there']   # brought out behind his counter, at the noodles
    assert r['there']['sat'] == 13 and r['there']['standing'] == ['takahashi'], r['there']   # the thirteen sat down, 高橋 by them
    assert r['done'] == ['tb'] and r['after'] == {'shut': True, 'hour': 20} and r['errs'] == [], r   # seen off: shut again

def test_the_shogi_board_has_genzos_word_only_when_he_is_in(b):
    # spec §2.4: 源三's shogi board in the shop's corner — tapped while he is in (12:00), his word 「一局、どうじゃ？」 and nothing more (no
    # game); while he is away (16:00, at 月の湯) only looked at — a word of the hero's, no word of his
    r = json.loads(ev(b, "(async () => { " + FRESH + SBKIT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const tap = async () => { TALK.close(); toasts.length = 0; pops.length = 0; const btn = y().querySelector('.use-btn[data-use="shogi"]'); if (!btn) return null; btn.click();
        await until(() => document.querySelector('.talk-card') || toasts.length, 6000); await wait(500); const c = document.querySelector('.talk-card');
        const out = { who: c ? c.querySelector('.talk-name').firstChild.textContent : '', ja: c ? c.querySelector('.talk-ja').textContent.trim() : '', toasts: toasts.slice(), pops: pops.slice() };
        if (c) { document.querySelector('.talk').click(); await wait(200); out.more = !!document.querySelector('.talk-card'); } return out; };
      await go('soba', 12); const inn = await tap();
      await go('soba', 16); const out = await tap();
      toast = realT; return JSON.stringify({ inn, out, errs }); })()"""))
    assert r['inn'] and r['inn']['who'] == '源三' and '一局' in r['inn']['ja'] and 'どうじゃ' in r['inn']['ja'] and not r['inn']['more'], r['inn']   # his word, only that
    assert r['out'] and r['out']['who'] == '' and r['out']['pops'] and r['out']['toasts'], r['out']   # away: the board only looked at
    assert r['errs'] == [], r

# ---- the review round's fixes (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §3.1, §4) ----
# where someone is drawn (their figure: the middle of their box, as a tap takes them) and how much of it is on the screen; a button's
# middle (window.__mid, for the trusted tap after) and whether a finger there would land on it
SEEN = """const fig = (e) => { const r = e.getBoundingClientRect(); return [r.left + r.width * 0.27, r.top + r.height * 0.1, r.right - r.width * 0.23, r.bottom - r.height * 0.03]; };
  const shown = (e) => { if (!e) return 0; const b = fig(e), w = Math.max(0, Math.min(b[2], innerWidth) - Math.max(b[0], 0)), h = Math.max(0, Math.min(b[3], innerHeight) - Math.max(b[1], 0)); return +((w * h) / ((b[2] - b[0]) * (b[3] - b[1]))).toFixed(2); };
  const aim = (btn) => { const r = btn.getBoundingClientRect(); window.__mid = [r.left + r.width / 2, r.top + r.height / 2]; return document.elementFromPoint(...window.__mid) === btn; };"""

def test_entering_soba_in_genzos_hours_shows_him(b):
    # A6: at 12:00 (源三's hours there) the shop's door on 白鷺城's map tapped by a finger: on a phone's 390 × 844 the room opens on its
    # counter — 源三 behind it on the screen from the moment the room is drawn — and the hero walks in to it, in sight there too
    out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SBKIT + SEEN + """ window.matchMedia = mm;   // real motion: the walk in
        await go('castle', 12); const btn = y().querySelector('.use-btn[data-use="soba"]'); yCamTo(y(), parseFloat(btn.style.marginLeft) + parseFloat(btn.style.width) / 2); await wait(300);
        return JSON.stringify({ hit: aim(btn) }); })()"""),
      ("tap", "window.__mid"),
      ("eval", "(async () => { " + SEEN + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
        const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(30); return f(); };
        await until(() => y() && y().dataset.place === 'soba', 8000); await wait(60); const genzo = () => y().querySelector('.npc-genzo'), first = shown(genzo());
        await until(() => !y().querySelector('.yhero.walk, .yhero.run'), 6000); await wait(1200);
        return JSON.stringify({ place: y().dataset.place, h: TOWNEV.now(), first, genzo: shown(genzo()), hero: shown(y().querySelector('.yhero')) }); })()""")], timeout=120)
    tap, r = json.loads(out[0]), json.loads(out[-1])
    assert tap['hit'] and r['place'] == 'soba' and r['h'] == 12, (tap, r)
    assert r['first'] >= 0.95 and r['genzo'] >= 0.95, r   # 源三 on the screen as the room opens, and still once the hero is in
    assert r['hero'] >= 0.6, r   # the hero walked in to the counter, in sight

def test_soba_is_not_redrawn_while_the_hero_sits_and_the_pot_is_cold_out_of_hours(b):
    # A8: sat at the counter at 13:30, the clock past 14:00 (源三's hours over) does not draw the room anew under him — 源三 stays, he stays
    # sat — till he gets up: then it is (源三 gone). Out of 源三's hours the pot does not steam, and tapped (a finger at its middle) it
    # says nothing of boiling: no 「ぐつぐつ…」, no boil, its toast not about the boiling water
    out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SBKIT + SEEN + """ await go('soba', 13.5);
        const yard0 = y(), steam = () => y().querySelectorAll('[data-fx="sbnabe"] .fx-steam').length;
        useThing(y(), PLACE_USE.soba.find((q) => q.id === 'stool0')); await wait(300); const sat = !!y().querySelector('.yhero.bench'), steamed = steam();
        TOWNEV.clock = { h: 14.05, day: new Date(2026, 10, 10) }; sceneMinute(); await wait(400);
        window.__sm = sceneMinute; sceneMinute = () => {};   // the real 60 s tick (setInterval, any phase) must not redraw the room under this test: only its own calls (window.__sm) do
        const held = { same: y() === yard0, genzo: !!genzo(), sat: !!y().querySelector('.yhero.bench') };
        yHeroWalk(y(), isoXY(9, 9.5)); await wait(400); const up = { same: y() === yard0, sat: !!y().querySelector('.yhero.bench') };   // up and over the floor: not drawn anew at once
        window.__sm(); await until(() => y() !== yard0, 4000); await wait(300);   // the minute's tick: drawn anew now
        sceneMinute = window.__sm;   // the real one back
        const after = { redrawn: y() !== yard0, genzo: !!genzo(), steam: steam() };
        const btn = y().querySelector('.use-btn[data-use="nabe"]'); yCamTo(y(), parseFloat(btn.style.marginLeft) + parseFloat(btn.style.width) / 2); await wait(200);
        toasts.length = 0; pops.length = 0; window.__fx = []; new MutationObserver((ms) => ms.forEach((m) => { if (m.target.dataset && m.target.dataset.fx === 'sbnabe' && m.target.classList.length) window.__fx.push([...m.target.classList].join('.')); })).observe(y(), { attributes: true, attributeFilter: ['class'], subtree: true });
        window.__spy = { toasts, pops };
        return JSON.stringify({ sat, steamed, held, up, after, hit: aim(btn) }); })()"""),
      ("tap", "window.__mid"),
      ("eval", """(async () => { await new Promise((q) => setTimeout(q, 2200));
        return JSON.stringify({ pops: window.__spy.pops.slice(), toasts: window.__spy.toasts.slice(), fx: window.__fx.slice(), steam: document.querySelectorAll('#view [data-fx="sbnabe"] .fx-steam').length }); })()""")], timeout=120)
    r, tap = json.loads(out[0]), json.loads(out[-1])
    assert r['sat'] and r['steamed'] > 0, r   # at 13:30: sat at the counter, the pot steaming
    assert r['held'] == {'same': True, 'genzo': True, 'sat': True}, r['held']   # 14:00 while he sits: not drawn anew
    assert r['up'] == {'same': True, 'sat': False}, r['up']   # up: not drawn anew at once (ruling R5: over what he got up for)
    assert r['after']['redrawn'] and not r['after']['genzo'] and r['after']['steam'] == 0, r['after']   # the minute's tick after: drawn anew, 源三 gone, the pot cold
    assert r['hit'] and tap['steam'] == 0 and tap['fx'] == [], (r, tap)   # tapped: no steam, no boiling up
    assert 'ぐつぐつ…' not in tap['pops'] and not any(w in t for t in tap['toasts'] for w in ('滾', '煮麵', 'ぐつぐつ')), tap   # nothing said of boiling
    assert 'じゅんびちゅう…' in tap['pops'] and 'そば処しらさぎ 11:00〜14:00 營業。' in tap['toasts'], tap   # but when it opens, as the shut tags say

# sat at そば処's counter at 13:30, the clock then past 14:00 (源三's hours over: the room's redraw held while he sits); window.__yard0: the
# room as it was. Then a finger on a thing (its middle: window.__mid, for the trusted tap after) — real motion
SATE = """ window.matchMedia = mm;   // real motion
  await go('soba', 13.5); window.__yard0 = y(); useThing(y(), PLACE_USE.soba.find((q) => q.id === 'stool0')); await until(() => y().querySelector('.yhero.bench'), 6000); await wait(300);
  TOWNEV.clock = { h: 14.05, day: new Date(2026, 10, 10) }; sceneMinute(); await wait(300);
  window.__sm = sceneMinute; sceneMinute = () => {};   // the real 60 s tick must not redraw the room in these tests (each test is a fresh page: nav)
  const sat = { sat: !!y().querySelector('.yhero.bench'), same: y() === window.__yard0 };"""

def test_sat_through_the_hour_the_shogi_board_still_answers(b):
    # ruling R5 (the fix round): sat through 14:00, a finger on 源三's shogi board — he gets up and goes over, and the board's word comes:
    # the room not drawn anew as he gets there (its doing, 300 ms on, would find the room gone and do nothing). The minute's tick may still
    # come at any moment, as for anyone standing (the runner's second try absorbs one landing in these seconds)
    out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SBKIT + SEEN + SATE + """
        const btn = y().querySelector('.use-btn[data-use="shogi"]'); yCamTo(y(), parseFloat(btn.style.marginLeft) + parseFloat(btn.style.width) / 2); await wait(300);
        return JSON.stringify(Object.assign(sat, { hit: aim(btn) })); })()"""),
      ("tap", "window.__mid"),
      ("eval", """(async () => { const wait = (ms) => new Promise((q) => setTimeout(q, ms)), until = async (f, ms) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(50); return f(); };
        const card = await until(() => document.querySelector('.talk-card'), 6000), j = card && card.querySelector('.talk-ja'), q = j && j.cloneNode(true); if (q) q.querySelectorAll('rt, button').forEach((e) => e.remove());
        return JSON.stringify({ who: card ? card.querySelector('.talk-name').firstChild.textContent : '', ja: q ? q.textContent.trim() : '', same: document.querySelector('#view .yard') === window.__yard0 }); })()""")], timeout=120)
    r, tap = json.loads(out[0]), json.loads(out[-1])
    assert r == {'sat': True, 'same': True, 'hit': True}, r   # sat, 14:00 held under him; the board's middle takes a finger
    assert tap['who'] == '源三' and '一局' in tap['ja'] and tap['same'], tap   # up and over: his word, the room as it was

def test_sat_through_the_hour_the_way_out_goes_straight_to_the_castle(b):
    # ruling R5: sat through 14:00, a finger on the way out — he gets up, walks to the door, fades and is at 白鷺城: そば処 not drawn anew on the
    # way (源三 gone and the hero back un-faded for a moment before the castle)
    out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + SBKIT + SEEN + SATE + """
        const btn = y().querySelector('.way-btn[data-to="castle"]'); yCamTo(y(), parseFloat(btn.style.marginLeft) + 32); await wait(300);
        window.__yards = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('yard')) window.__yards.push(n.dataset.place); }))).observe(document.getElementById('view'), { childList: true });
        return JSON.stringify(Object.assign(sat, { hit: aim(btn) })); })()"""),
      ("tap", "window.__mid"),
      ("eval", """(async () => { const wait = (ms) => new Promise((q) => setTimeout(q, ms));
        for (let i = 0; i < 160 && !document.querySelector('#view .yard[data-place="castle"]'); i++) await wait(50);
        return JSON.stringify({ yards: window.__yards, hash: location.hash }); })()""")], timeout=120)
    r, way = json.loads(out[0]), json.loads(out[-1])
    assert r == {'sat': True, 'same': True, 'hit': True}, r
    assert way == {'yards': ['castle'], 'hash': '#/castle'}, way   # the next place drawn is the castle: the shop not drawn anew on the way out

def test_kenji_landing_is_not_left_halfway_by_a_hidden_page(b):
    # ruling R9 (the fix round): 健二 off his boat with the hero and on his way to his net when the page is hidden (another app over it; the
    # town's people stop) — back to it, he is at his net, his walk's end, and free: not held halfway along the quay
    r = json.loads(ev(b, "(async () => { " + FRESH + NJKIT + """ window.matchMedia = mm; TOWNLIFE.still = false;   // real motion, the town's people about
      state.town.seen = { kenji: 1 }; state.cruise.done.t9 = '2026-11-09'; saveState(); const net = TOWN.SPOTS.harbor.net;
      localStorage.setItem('nq_neko', '1'); await go('nekojima', 12); NEKO.ride('harbor');
      await until(() => y() && y().dataset.place === 'harbor', 8000); await wait(1000); const mid = on();   // on his way (he sets off a beat behind the hero)
      const hide = (v) => { if (v) Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); else delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); };
      hide(true); await wait(300); hide(false); await wait(1500);
      return JSON.stringify({ mid, at: on(), net: [net.X, net.Y] }); })()"""))
    assert r['mid'] and abs(r['mid'][0] - r['net'][0]) > 20, r   # caught on his way
    assert r['at'] and abs(r['at'][0] - r['net'][0]) <= 20 and abs(r['at'][1] - r['net'][1]) <= 14, r   # at his net after, not halfway

def test_kenji_lands_with_you_back_from_the_island(b):
    # A12: back from 猫島 in 健二's boat (the boat>harbor arrival), he comes off it with the hero — by the boat as the harbour is drawn — then
    # walks over to his net in his hours there (12:00), or off along the quay out of them (21:00: gone a while later)
    r = json.loads(ev(b, "(async () => { " + FRESH + NJKIT + """ window.matchMedia = mm; TOWNLIFE.still = false;   // real motion, the town's people about
      state.town.seen = { kenji: 1 }; state.cruise.done.t9 = '2026-11-09'; saveState(); const net = TOWN.SPOTS.harbor.net, land = WAYS['boat>harbor'].in()[0], out = {};
      for (const h of [12, 21]) {
        localStorage.setItem('nq_neko', '1'); await go('nekojima', h); NEKO.ride('harbor');
        await until(() => y() && y().dataset.place === 'harbor', 8000); await wait(80); const first = on();
        await wait(5000); out[h] = { first, later: on(), hero: [Math.round(yh.X), Math.round(yh.Y)] };
      }
      return JSON.stringify({ out, net: [net.X, net.Y], land }); })()"""))
    noon, late, net, land = r['out']['12'], r['out']['21'], r['net'], r['land']
    for x in (noon, late):
        assert x['first'] and abs(x['first'][0] - land[0]) < 70 and abs(x['first'][1] - land[1]) < 40, r   # off the boat with the hero
    assert noon['later'] and abs(noon['later'][0] - net[0]) <= 20 and abs(noon['later'][1] - net[1]) <= 14, r   # then over to his net (12:00: his hours there)
    assert late['later'] is None, r   # 21:00: off along the quay, gone

def test_no_gulls_on_the_island_at_night(b):
    # A11: 猫島's gulls fly over its sea by day only (as its gulls' cries do: SND's day layer) — by the light the island is drawn in
    # (永晝 at noon, 永夜 at 20:00; 跟著時間 follows the phone's own clock, which a test cannot set)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ localStorage.setItem('nq_neko', '1'); state.cruise.done.t9 = '2026-11-09'; saveState();
      const vis = (e) => { for (let q = e; q && q !== document.body; q = q.parentElement) { const cs = getComputedStyle(q); if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) < 0.02) return false; } return true; };
      const gulls = () => [...y().querySelectorAll('.nj-land .fx-gull')].filter(vis).length;
      await go('nekojima', 12, 'day'); const day = gulls(); await go('nekojima', 20, 'night'); const night = gulls();
      return JSON.stringify({ day, night }); })()"""))
    assert r['day'] >= 2 and r['night'] == 0, r

def test_the_cruise_toast_is_not_shown_on_the_island(b):
    # the ship far out off the harbour (t10's, waiting): its toast 「漁港外的海上，好像來了一艘好大的郵輪！」 never comes up on 猫島 (over the
    # cats' strip), and is still told where the harbour's sea is in view — at the harbour itself after
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      CRUISE.skipTo('t10'); localStorage.setItem('nq_neko', '1'); localStorage.removeItem('nq_cruise_told');
      await go('nekojima', 12); await wait(300); const isle = toasts.slice(); await go('harbor', 12); await wait(300); const harbor = toasts.slice(isle.length);
      toast = realT; return JSON.stringify({ waiting: (CRUISE.waiting() || {}).id, isle, harbor }); })()"""))
    assert r['waiting'] == 't10', r
    assert not any('郵輪' in t for t in r['isle']), r   # not on the island
    assert r['harbor'] == ['海上有一艘好大的郵輪！點它看看。'], r   # told at the harbour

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
