"""2026-12-01 (docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md §1.2, §2): the places the cruise's trips t7–t10 go to —
ロイヤル・かもめ号's deck (#/deck, out of doors, side on) and its dining room 「レストラン かもめ」 (#/dining, a room at 45°), up and
down the gangway at みなと漁港 while a tour is aboard, and nowhere near them otherwise: a tap on the ramp, a typed URL or a reload
then lands on the quay with 「現在不能上船」."""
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
