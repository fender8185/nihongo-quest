"""test build (2026-11-12): the cruise ship (CRUISE) — once a unit (t1 = m1 round the whole town, t2 = m2 白鷺城 and the 居酒屋),
after meeting 高橋 (m1-7); far out off みなと漁港, tapped it asks first (a long one), then comes in; 高橋 and the passengers (a group
that only grows: t2 brings マイク) come down and crowd round; the stops one after another — next door all walking over together,
further off by bus or on foot, into the 食堂 and the 居酒屋 to sit down — seen off at the end. Kept with the progress
(state.cruise): left halfway they wait where they are. docs/superpowers/specs/2026-11-12-cruise-tour-design.md"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8817
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=90)[-1]

# the page's helpers: motion reduced so walks and the ship's run in are over at once (the passengers still come down one at a
# time; mm: the real one); to a place at 10 in the morning, through the talks and on along the bar (drive), the ship called in
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place) => { TOWNEV.clock = { h: 10, day: new Date(2026, 10, 10) }; location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const people = () => [...document.querySelectorAll('#view .tourist')].map((e) => e.dataset.who);
  const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(50); return f(); };
  // through the talks (a reply choice: the options in turn till the right one) and on along the bar, till done() or stuck
  const drive = async (done, ms = 60000) => { const seen = [], places = new Set(), t0 = Date.now(); let sat = 0;
    while (!done() && Date.now() - t0 < ms) {
      if (y()) places.add(y().dataset.place); sat = Math.max(sat, document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel').length);
      const card = document.querySelector('.talk-card');
      if (card) { if (card.classList.contains('asking')) { const o = card.querySelector('.talk-opt:not(.wrong) .talk-pick'); if (o) o.click(); } else document.querySelector('.talk').click(); await wait(15); continue; }
      const b = document.querySelector('#view .cr-takahashi .ev-mark'); if (b) { seen.push(document.querySelector('.cruise-bar .cb-t').textContent); b.closest('.tourist').click(); await wait(40); continue; }   // 高橋's 「！」
      await wait(60); }
    return { seen, places: [...places].sort(), sat }; };
  const call = async () => { await go('harbor'); document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click(); await until(() => document.querySelector('.talk-card')); };
  // the tour's own waits (the ship's coming and going, a meal's five seconds, a ride, the walks' delays) a twentieth of their real
  // length (CRUISE.setPace): for a test that does not measure them — a whole trip in seconds, not a minute
  const fast = () => CRUISE.setPace(0.05);"""
# a main-course account at m2 (past t1's m1), ムギ met, 高橋 met at the castle (m1-7), no town event waiting
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm2';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: {}, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: {}, on: null }; saveState(); DAILY_CACHE = null;
  localStorage.removeItem('nq_wake'); localStorage.removeItem('nq_cruise_force'); localStorage.removeItem('nq_cruise_told'); TOWN.EVENTS = [];
  """ + KIT
# a trip of the test's own (2026-11-23, docs/superpowers/specs/2026-11-23-cruise-t3-t6-design.md §1.1–§1.3): t1's stops put
# aside for stops written here — 高橋's line, and a reply choice where asked — and the group set down before one of them (at: the
# next stop, where they wait, the replies so far)
TRY = """const T1 = TOWN.CRUISE.TRIPS[0], line = ['takahashi', 'はい、こちらです。', '來，這邊請。'], reply = { ask: '回答', opts: [['はい。', 1], ['いいえ。', 0, '不對']], pt: 'm1' };
  const stop = (id, place, hero, crowd, { ask, ...o } = {}) => Object.assign({ id, at: place, title: '站' + id, hero, crowd, lines: ask ? [line, reply] : [line] }, o);
  const at = (id, place, score = {}) => { state.cruise.on = { trip: 't1', step: T1.stops.findIndex((s) => s.id === id), stop: id, place, score }; saveState(); };
  const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };
  const tourists = () => [...document.querySelectorAll('#view .tourist')];"""
# みなと駅's platform, then by train to the harbour (spec §1.1); 奥社's 茶屋 for a meal out of doors (§1.2); by bus to 稲荷神社,
# 白鷺城 and 稲荷神社 again (§1.3)
TRAIN = """[stop('hi', 'harbor', [180, 56], [40, 40]), stop('pf', 'platform', [300, 64], [150, 50], { ask: 1 }),
  stop('tr', 'harbor', [-200, 56], [-330, 44], { go: 'train', ask: 1 }), stop('bye', 'harbor', [180, 56], [40, 40], { bye: true })]"""
MEAL = """[stop('hi', 'harbor', [180, 56], [40, 40]), stop('ok', 'oku', [330, 80], [460, 96], { eat: true, ask: 1 }),
  stop('nx', 'oku', [-100, 80], [-230, 90], { ask: 1 }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })]"""
BUS = """[stop('hi', 'harbor', [180, 56], [40, 40]), stop('sh', 'shrine', [300, 62], [180, 54], { go: 'bus' }), stop('cs', 'castle', [90, 60], [230, 54], { go: 'bus' }),
  stop('sh2', 'shrine', [300, 62], [180, 54], { go: 'bus' }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })]"""
# a whole trip through, every reply right at once (the one its stop's data marks right, wherever the card shows it): the places in
# the order they come, the most sat down at each, the town's people seen at each (there or brought out), the stops on along the bar
RIGHT = """const right = (card) => { const t = CRUISE.current(), s = t && t.stops.find((x) => x.id === state.cruise.on.stop), ask = (card.querySelector('.talk-name span') || {}).textContent;
    const L = s && s.lines.find((l) => !Array.isArray(l) && l.ask === ask), k = L ? L.opts.findIndex((o) => o[1]) : -1; return card.querySelector(`.talk-opt[data-pick="${k}"] .talk-pick`); };
  const tour = async (done, look, ms = 240000) => { const seen = [], order = [], sat = {}, folk = {}, t0 = Date.now();   // look(place): a peek each step
    while (!done() && Date.now() - t0 < ms) {
      const p = y() && y().dataset.place; if (p && look) await look(p);
      if (p) { if (order[order.length - 1] !== p) order.push(p); sat[p] = Math.max(sat[p] || 0, document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel').length);
        folk[p] = [...new Set((folk[p] || []).concat([...document.querySelectorAll('#view [data-npc], #view .cr-extra')].map((e) => e.dataset.npc || (/npc-(\\w+)/.exec(e.className) || [])[1])))]; }
      const card = document.querySelector('.talk-card');
      if (card) { if (card.classList.contains('asking')) { const o = right(card); if (!o) return { stuck: (card.querySelector('.talk-name span') || {}).textContent, seen, order }; o.click(); } else document.querySelector('.talk').click(); await wait(15); continue; }
      const b = document.querySelector('#view .cr-takahashi .ev-mark'); if (b) { seen.push(document.querySelector('.cruise-bar .cb-t').textContent); b.closest('.tourist').click(); await wait(40); continue; }
      await wait(60); }
    return { seen, order, sat, folk }; };
  const trip = (id) => TOWN.CRUISE.TRIPS.find((t) => t.id === id);
  const asks = (t) => t.stops.flatMap((s) => s.lines).filter((l) => !Array.isArray(l));"""

def titles(b, k):
    return [s['title'] for s in json.loads(ev(b, f"JSON.stringify(TOWN.CRUISE.TRIPS[{k}].stops)"))]

def test_no_ship_till_takahashi_is_met_and_the_course_is_there(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ state.town.done = {}; saveState(); await go('harbor');
      const before = !!y().querySelector('.cruise-ship');
      state.town.done = { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }; state.currentUnit = 'm0'; saveState(); await go('harbor'); const early = !!y().querySelector('.cruise-ship');
      state.currentUnit = 'm2'; saveState(); await go('harbor');
      return JSON.stringify({ before, early, far: !!y().querySelector('.cruise-ship.far'), call: !!y().querySelector('.cruise-call'), trip: (CRUISE.waiting() || {}).id }); })()"""))
    assert r == {'before': False, 'early': False, 'far': True, 'call': True, 'trip': 't1'}, r

def test_tapped_it_asks_first_then_comes_in_and_they_come_down_one_by_one(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ await go('harbor'); document.querySelector('.cruise-call').click(); await wait(100);
      const asked = (document.querySelector('.modal') || {}).textContent || ''; document.querySelector('[data-act=close-modal]').click(); await wait(100);
      const still = !!y().querySelector('.cruise-ship.far') && !state.cruise.on;
      document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click(); await wait(400);
      const docked = !y().querySelector('.cruise-ship.far') && !!y().querySelector('.cruise-ramp');
      await wait(2000); const early = people().filter((id) => id !== 'takahashi').length;
      await until(() => document.querySelector('.talk-card'));
      return JSON.stringify({ asked: /20.30 分鐘/.test(asked) && /中途可以離開/.test(asked), still, docked, early, all: people().sort(), on: state.cruise.on }); })()"""))
    assert r['asked'] and r['still'] and r['docked'] and 0 < r['early'] < 8, r   # asked first (等一下: still out there); then down in turn
    assert r['all'] == sorted(['takahashi', 'kaneda', 'umeko', 'yuta', 'rina', 'yoshimoto', 'ken', 'ai', 'michiyama']), r
    assert r['on'] == {'trip': 't1', 'step': 0, 'stop': 'hello', 'place': 'harbor', 'score': {}}, r   # its replies tallied as they come (score); the next stop by its id too

def test_trip_one_goes_right_round_the_town_into_the_shokudo_and_back(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); await call(); const d = await drive(() => !!state.cruise.done.t1, 150000);
      await wait(300); const box = document.querySelector('.cr-result'), res = state.cruise.res.t1;
      const shown = box && { stamp: box.querySelector('.crr-stamp b').textContent, nums: [...box.querySelectorAll('i[data-n]')].map((x) => x.textContent), rank: box.querySelector('.crr-rank').textContent };
      box.querySelector('.crr-ok').click(); await wait(200); const intro = (document.querySelector('.talk-card') || {}).textContent || '';
      while (document.querySelector('.talk-card')) { document.querySelector('.talk').click(); await wait(30); }
      const kb = () => document.querySelector('.yard-tools .study-koto'), koto = kb().textContent, act = kb().dataset.act;
      kb().click(); const yen = { text: kb().querySelector('span').textContent, cls: kb().className }; kb().click(); const back = kb().querySelector('span').textContent;
      await go('harbor');
      return JSON.stringify(Object.assign(d, { done: state.cruise.done, on: state.cruise.on, ship: !!y().querySelector('.cruise-ship'), errs, res, found: state.koto.found['cruise-t1'],
        shown, intro, koto, act, yen, back, kotoNow: kotoBalance(), bal: yenBalance(), asks: TOWN.CRUISE.TRIPS[0].stops.flatMap((s) => s.lines).filter((l) => !Array.isArray(l)).length })); })()"""))
    assert r['seen'] == titles(b, 0)[1:], r   # every stop after the first (that one begins by itself) on along the bar, ムギ's too
    assert r['places'] == ['beach', 'harbor', 'park', 'shokudo', 'street', 'town', 'yard'] and r['sat'] >= 4, r   # round the whole map; sat down in the 食堂
    assert list(r['done']) == ['t1'] and r['on'] is None and not r['ship'] and r['errs'] == [], r   # the next one comes another day (on the test site: at once)
    res = r['res']   # each reply once: right at once 2 言靈, after one wrong 1, the last 0; N5's pay 5,000 円 and 200 a grade up
    assert res['asks'] == r['asks'] and res['koto'] == r['found'] and res['yen'] == 5000 + 200 * res['grade'] and r['bal'] == res['yen'], r
    assert r['shown']['stamp'] == 'EDCBAS'[res['grade']], r
    assert r['shown']['nums'] == [str(res['first']), str(res['koto']), '5,000'] + (['{:,}'.format(200 * res['grade'])] if res['grade'] else []) + ['{:,}'.format(res['yen'])] and '見習いガイド' in r['shown']['rank'], r
    assert 'お礼' in r['intro'], r   # the wallet's first 円: 高橋 says what it is
    assert r['act'] == 'purse' and r['yen']['text'] == '{:,}'.format(res['yen']) and 'yen' in r['yen']['cls'] and r['back'] == str(r['kotoNow']), r   # 言靈 ↔ 円 up top

def test_trip_two_brings_mike_by_bus_to_the_castle_and_into_the_izakaya(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); CRUISE.skipTo('t2'); await go('harbor'); document.querySelector('.cruise-call').click(); await wait(100);
      const asked = document.querySelector('.modal').textContent; document.querySelector('[data-act=cruise-start]').click();
      await until(() => document.querySelector('.talk-card')); const party = people().length;
      const d = await drive(() => !!state.cruise.done.t2, 150000);
      return JSON.stringify(Object.assign(d, { asked: /マイク/.test(asked), party, done: Object.keys(state.cruise.done).sort(), errs })); })()"""))
    assert r['asked'] and r['party'] == 10, r   # the eight, マイク, 高橋
    assert r['seen'] == titles(b, 1)[1:] and r['places'] == ['castle', 'harbor', 'izakaya'] and r['sat'] >= 6, r
    assert r['done'] == ['t1', 't2'] and r['errs'] == [], r

def test_left_halfway_they_wait_where_they_are_even_after_a_reload(b):
    out = b.run([("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + """ fast(); await call();
      await drive(() => state.cruise.on && state.cruise.on.place === 'town', 80000); await until(() => document.querySelector('#view .cr-takahashi .ev-mark'));
      return JSON.stringify(state.cruise.on); })()"""), ("nav", URL), ("wait", READY), ("eval", """(async () => {
      const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard'), people = () => document.querySelectorAll('#view .tourist').length;
      const go = async (place) => { location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
      const on = state.cruise.on; await go('harbor'); const harbor = { ship: !!y().querySelector('.cruise-ship:not(.far)'), people: people(), bar: y().querySelector('.cruise-bar').textContent };
      await go('town'); const t0 = Date.now(); while (!y().querySelector('.cr-takahashi .ev-mark') && Date.now() - t0 < 2000) await wait(50);   // up once the camera has gone over to them (frameAll's pan, 0.48 s; 2026-12-01)
      const town = { people: people(), bar: y().querySelector('.cruise-bar').textContent };
      return JSON.stringify({ on, harbor, town }); })()""")], timeout=120)
    was, r = json.loads(out[-2]), json.loads(out[-1])
    assert was['trip'] == 't1' and was['place'] == 'town' and r['on'] == was, r   # kept with the progress
    assert r['harbor'] == {'ship': True, 'people': 0, 'bar': '遊客在小鎮等你'}, r   # the ship still in; they wait in town
    assert r['town']['people'] == 9 and '「！」' in r['town']['bar'], r   # on by 高橋's 「！」

def test_off_next_door_they_come_along_off_further_they_stay(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ fast(); await call(); await drive(() => state.cruise.on.step >= 1, 20000);
      await until(() => document.querySelector('#view .cr-takahashi .ev-mark'));
      await go('beach'); await wait(200); const beach = { people: people().length, place: state.cruise.on.place };
      await go('castle'); const castle = { people: people().length, bar: (y().querySelector('.cruise-bar') || {}).textContent || '' };
      return JSON.stringify({ beach, castle, place: state.cruise.on.place }); })()"""))
    assert r['beach'] == {'people': 9, 'place': 'beach'}, r   # harbour → beach: next door, they tag along
    assert r['castle'] == {'people': 0, 'bar': '遊客在海邊等你'} and r['place'] == 'beach', r   # by bus on his own: they stay

def test_the_test_site_tools_call_the_next_one_and_begin_again(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ state.town.done = {}; state.currentUnit = 'm0'; saveState();
      const t = CRUISE.force(); await go('harbor'); const forced = { trip: t.id, far: !!y().querySelector('.cruise-ship.far') };
      CRUISE.skipTo('t2'); const skipped = { done: Object.keys(state.cruise.done), waiting: CRUISE.waiting().id };
      CRUISE.reset(); return JSON.stringify({ forced, skipped, reset: state.cruise }); })()"""))
    assert r == {'forced': {'trip': 't1', 'far': True}, 'skipped': {'done': ['t1'], 'waiting': 't2'}, 'reset': {'done': {}, 'on': None, 'res': {}}}, r

def test_takahashi_is_met_early_and_his_castle_desk_is_empty_while_he_is_out_with_them(b):
    r = json.loads(ev(b, """(async () => { const ev = TOWN.EVENTS, m1 = ev.filter((e) => e.u === 'm1').map((e) => e.id);
      const opens = ev.find((e) => e.id === 'm1-6').opens, host = ev.find((e) => e.id === 'm1-7');
      return JSON.stringify({ order: m1.slice(0, 3), opens, host: [host.who, host.at], needs: TOWN.CRUISE.TRIPS[0].needs }); })()"""))
    assert r == {'order': ['m1-1', 'm1-6', 'm1-7'], 'opens': 'castle', 'host': ['takahashi', 'castle'], 'needs': 'm1-7'}, r   # second and third in m1
    r = json.loads(ev(b, "(async () => { " + FRESH + """ state.town.seen = { takahashi: 1 }; saveState(); await go('castle'); const before = !!y().querySelector('.npc[data-npc=takahashi]');
      state.cruise.on = { trip: 't1', step: 3, place: 'harbor' }; saveState(); await go('castle');
      return JSON.stringify({ before, after: !!y().querySelector('.npc[data-npc=takahashi]') }); })()"""))
    assert r == {'before': True, 'after': False}, r
    # 2026-11-13: an event of his waiting at the castle comes first — he is there for it while they wait elsewhere (not when
    # they are at the castle with him)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ state.town.seen = { takahashi: 1 }; TOWN.EVENTS = [{ id: 'x-taka', u: 'm1', who: 'takahashi', at: 'castle', title: 't', lines: [['takahashi', 'こんにちは。', '你好。']] }];
      state.cruise.on = { trip: 't1', step: 3, place: 'harbor' }; saveState(); await go('castle'); const waits = !!y().querySelector('.npc[data-npc=takahashi]');
      state.cruise.on = { trip: 't2', step: 2, place: 'castle' }; saveState(); await go('castle');
      return JSON.stringify({ waits, with: !!y().querySelector('.npc[data-npc=takahashi]') }); })()"""))
    assert r == {'waits': True, 'with': False}, r

def test_the_trip_under_way_is_kept_by_its_stops_ids(b):
    # 2026-11-13: a trip rewritten later (a stop added) carries on from the same stop; each reply counted once all the same;
    # one begun before the ids (step and scores by number) is put by id; a shop on the way opens only where they are
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const t1 = TOWN.CRUISE.TRIPS[0];
      state.cruise.on = { trip: 't1', step: 3, place: 'harbor', score: { '1.5': 0, '3.9': 2 } }; saveState(); await go('harbor');
      const moved = Object.assign({}, state.cruise.on); await until(() => !document.querySelector('.talk-card'));
      t1.stops.splice(1, 0, Object.assign({}, t1.stops[1], { id: 'extra' }));   // a stop added before it
      await go('harbor'); const bar = document.querySelector('.cruise-bar .cb-t').textContent;
      const away = TOWNEV.shopState('shokudo'); state.cruise.on.place = 'shokudo'; const there = TOWNEV.shopState('shokudo');
      return JSON.stringify({ stop: moved.stop, score: moved.score, bar, want: t1.stops[4].title, away, there }); })()"""))
    s = r['score']
    assert r['stop'] == 'cat' and sorted(s) == ['cat.0', 'ship.0'] and s['ship.0'] == 0 and s['cat.0'] == 2, r   # by id now
    assert r['bar'] == r['want'], r   # still the same stop, a stop before it added
    assert r['away'] != 'open' and r['there'] == 'open', r   # 10 o'clock, before the 食堂's hours: open only with them in it

def test_together_they_speak_as_one_quick_retort_a_laugh_is_a_laugh_and_a_cry_is_not_read(b):
    # 2026-11-13, the user: one even voice reading みんな's さむい and あはは, or 吉本's いたい, sounded like a robot
    r = json.loads(ev(b, """(async () => { const asked = [], fx = [], realE = engineBlob, realF = window.fetch;
      engineBlob = async (text, g, opt) => { asked.push(opt && opt.cast); return null; };
      window.fetch = async (url) => { fx.push(String(url)); return new Response(new Uint8Array(10), { status: 404 }); };
      const cfg = ttsConfig; ttsConfig = () => Object.assign({}, cfg(), { engine: 'cloud' });
      await speakAs('all', 'さむっ！'); const chorus = asked.splice(0);
      await speakAs('all', 'あはは！'); await speakAs('yoshimoto', 'いたい！ いたい！ カニが…！', 'ouch');
      engineBlob = realE; window.fetch = realF; ttsConfig = cfg;
      const listed = []; CRUISE.lines((who, ja) => listed.push([who, ja]));
      const of = (ja) => listed.filter((l) => l[1] === ja).map((l) => l[0]);
      const sam = TOWN.CRUISE.TRIPS[0].stops.flatMap((s) => s.lines).find((l) => Array.isArray(l) && l[0] === 'all' && l[1] === 'さむっ！');
      return JSON.stringify({ chorus, others: asked, fx: fx.map((u) => u.replace(/^.*\//, '')), samu: of('さむっ！'), laugh: of('あはは！'), ouch: of('いたい！ いたい！ カニが…！'),
        snd: sam[3], all: listed.some((l) => l[0] === 'all') }); })()"""))
    five = ['kaneda', 'umeko', 'rina', 'yoshimoto', 'ken']
    assert r['chorus'] == five + [None] and r['others'] == [], r   # five of them at once (no clips here: then as any line); the laugh and the cry: no voice
    assert r['fx'] == ['laugh-2.m4a', 'ouch-1.m4a'], r
    assert sorted(set(r['samu'])) == sorted(five) and r['laugh'] == [] and r['ouch'] == [] and not r['all'], r   # the generator makes each chorus voice's clip, no laugh or cry
    assert r['snd'] == {'snd': 'brr'}, r   # a cold gust under it

def test_the_tour_has_its_own_music_where_the_passengers_are_and_the_ship_its_horn(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const played = [], realP = SND.play; SND.play = (n, o) => { played.push(n); };
      fast(); await call(); SND.play = realP;
      const at = (r) => CRUISE.tune(r), on = state.cruise.on;
      const here = at('harbor'), there = at('town'); on.place = 'izakaya'; const iz = at('izakaya'); on.place = 'harbor';
      const rec = MUSIC.RECORDS.find((x) => x.id === 'minato');
      return JSON.stringify({ here, there, iz, horn: played.filter((n) => n === 'shiphorn').length, steps: played.includes('steps-wood'), rec: rec && [rec.place, rec.file], mine: MUSIC.have ? null : 0 }); })()"""))
    assert r['here'] == 'minato' and r['there'] == '' and r['iz'] == '', r   # with them, not elsewhere; the 居酒屋 keeps its own
    assert r['horn'] == 2 and r['steps'] and r['rec'] == ['cruise', 'music/minato-1.m4a'], r   # far out and as it docks; down the gangway

def test_on_the_main_road_they_keep_to_the_pavement_and_a_bus_pulls_in_at_the_stop(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ fast(); await call();
      await drive(() => state.cruise.on && state.cruise.on.step >= 18, 120000);
      await until(() => document.querySelector('#view .cr-takahashi .ev-mark')); document.querySelector('#view .cr-takahashi .ev-mark').closest('.tourist').click();
      await until(() => document.querySelector('.talk-card')); await wait(400);
      const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };
      const ys = [...document.querySelectorAll('#view .tourist')].map((e) => XY(e)[1]);
      return JSON.stringify({ place: y().dataset.place, step: state.cruise.on.step, bus: !!y().querySelector('.cr-bus'), road: ys.filter((Y) => Y > STREET.road[0] && Y < STREET.road[1]).length }); })()"""))
    assert r['place'] == 'street' and r['bus'] and r['road'] == 0, r   # the far pavement (Y 116–134), not the road

def test_at_the_table_they_eat_a_while_and_each_has_a_word_when_tapped(b):
    # 2026-11-13, the user: sat down and spread out they could each be talked to; 下一站 shows 用餐中 for five seconds
    r = json.loads(ev(b, "(async () => { " + FRESH + """ fast(); await call(); await drive(() => state.cruise.on && state.cruise.on.step >= 13, 120000); CRUISE.setPace(1);   // its meal's five seconds as they are
      await drive(() => state.cruise.on && state.cruise.on.step >= 14 && !document.querySelector('.talk-card'), 120000);
      await wait(200); const bar = document.querySelector('.cruise-bar').textContent, btn = !!document.querySelector('#view .cr-takahashi .ev-mark');
      const sat = document.querySelector('#view .tourist.bench:not(.cr-takahashi)'), id = sat && sat.dataset.who;
      const realS = speakAs, heard = []; speakAs = (w, l) => { heard.push([w, l]); return Promise.resolve(); };
      sat.click(); await wait(100); speakAs = realS;
      const word = heard[0] && heard[0][1], eat = (TOWN.CRUISE.EAT[id] || []).map((l) => l[1]);
      await wait(5200); const later = !!document.querySelector('#view .cr-takahashi .ev-mark');
      return JSON.stringify({ place: y().dataset.place, bar, btn, id, word, eat, later }); })()"""))
    assert r['place'] == 'shokudo' and '用餐' in r['bar'] and not r['btn'], r
    assert r['word'] in r['eat'], r   # a word for the table
    assert r['later'], r   # on after five seconds

def test_the_pay_goes_by_the_share_right_at_once_and_the_courses_level(b):
    r = json.loads(ev(b, """(() => { const t1 = TOWN.CRUISE.TRIPS[0], sc = (n0, n1, n2) => Object.fromEntries([...Array(n0).fill(0), ...Array(n1).fill(1), ...Array(n2).fill(2)].map((m, k) => [`1.${k}`, m]));
      const pick = (x) => [x.first, x.asks, x.koto, x.yen, x.grade];
      return JSON.stringify({ all: pick(CRUISE.result(t1, sc(20, 0, 0))), most: pick(CRUISE.result(t1, sc(17, 2, 1))), half: pick(CRUISE.result(t1, sc(10, 5, 5))), none: pick(CRUISE.result(t1, sc(2, 4, 14))),
        n4: CRUISE.result(Object.assign({}, t1, { u: DATA.UNITS.find((u) => u.lv === 'N4').id }), sc(20, 0, 0)).yen, n3: CRUISE.result(Object.assign({}, t1, { u: DATA.UNITS.find((u) => u.lv === 'N3').id }), sc(0, 0, 20)).yen,
        ranks: [0, 1, 2, 3, 7, 8, 14, 15, 33].map(CRUISE.rankOf) }); })()"""))
    assert r['all'] == [20, 20, 40, 6000, 5] and r['most'] == [17, 20, 36, 5800, 4] and r['half'] == [10, 20, 25, 5400, 2] and r['none'] == [2, 20, 8, 5000, 0], r   # S A C E
    assert r['n4'] == 8000 and r['n3'] == 10000, r
    assert r['ranks'] == ['', '見習いガイド', '見習いガイド', 'ガイド', 'ガイド', 'ベテランガイド', 'ベテランガイド', '主任ガイド', '主任ガイド'], r

def test_a_train_takes_the_group_to_the_harbour(b):
    # 2026-11-23 (spec §1.1): a stop the group goes to by train — the screen fades under 「🚃 …」, then they all come in from the
    # side the station is on (みなと漁港: its sign to みなと駅, at the left edge) and over to the stop, on the harbour's ground
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + " T1.stops = " + TRAIN + """; at('pf', 'platform'); await go('platform');
      await drive(() => state.cruise.on.stop === 'tr', 30000); await until(() => document.querySelector('#view .cr-takahashi .ev-mark'));
      const bar = (document.querySelector('.cruise-bar .cb-go') || {}).textContent || '';
      window.matchMedia = mm; CRUISE.next(); const cap = (document.querySelector('.cruise-travel') || {}).textContent || '';   // walking in as they do
      await until(() => y() && y().dataset.place === 'harbor', 8000); const first = tourists().map((e) => Math.round(XY(e)[0]));
      await until(() => document.querySelector('.talk-card'), 20000); await until(() => !document.querySelector('#view .tourist.walk, #view .tourist.run'), 15000);
      const lim = ycam.YW / 2 - 20, bs = walkBlocks('harbor'), off = tourists().map((e) => [e.dataset.who, ...XY(e)]).filter(([, X, Y]) => Math.abs(X) > lim || Y < 12 || Y > walkTop('harbor', X) || bs.some((k) => yIn(k, [X, Y])));
      return JSON.stringify({ bar, cap, place: y().dataset.place, first, off, on: state.cruise.on }); })()"""))
    assert r['bar'] == '搭電車去みなと漁港' and r['cap'] == '🚃 大家一起搭電車去みなと漁港' and r['place'] == 'harbor', r
    assert len(r['first']) == 9 and all(x < -500 for x in r['first']), r   # 高橋 and the eight, in from the station's side
    assert r['off'] == [] and r['on']['place'] == 'harbor' and r['on']['stop'] == 'tr', r   # on the harbour's ground for the stop

def test_an_outdoor_meal_seats_them_on_benches_and_locks(b):
    # 2026-11-23 (spec §1.2): a meal out of doors (eat) — one to each seat of the place's (奥社: the 茶屋's 縁台), the rest
    # standing round in a loose ring; five seconds over it before the next stop, as at a table; on a phone's screen any of them
    # tapped, sat or standing, has a word for the meal
    out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + TRY + " T1.stops = " + MEAL + """; at('ok', 'oku'); await go('oku');
      await drive(() => state.cruise.on.stop === 'nx', 30000); const t0 = Date.now(); await wait(150);
      const seats = PLACE_USE.oku.filter((t) => t.kind === 'sit').flatMap((t) => t.seats), sat = [...document.querySelectorAll('#view .tourist.bench')].map((e) => Math.round(XY(e)[0]));
      const ring = tourists().filter((e) => !e.matches('.bench, .cr-takahashi')).map(XY), lock = { bar: document.querySelector('.cruise-bar').textContent, mark: !!document.querySelector('#view .cr-takahashi .ev-mark') };
      CRUISE.next(); await wait(200); lock.went = state.cruise.on.stop !== 'nx' || !!document.querySelector('.talk-card, .cruise-travel');
      const realS = speakAs, heard = []; speakAs = (w, l) => { heard.push([w, l]); return Promise.resolve(); };
      const tap = (e) => { if (!e) return null; const r = [...e.querySelectorAll('.head')].map((h) => h.getBoundingClientRect()).find((q) => q.width > 0), x = (r.left + r.right) / 2, yy = (r.top + r.bottom) / 2;   // where a finger lands: on the head (the one shown, as they face)
        const hit = document.elementFromPoint(x, yy), w = hit && hit.closest('.tourist'); if (w) hit.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: x, clientY: yy })); return w ? [w.dataset.who, w.matches('.bench')] : null; };
      const taps = [tap(document.querySelector('#view .tourist.bench')), tap(tourists().find((e) => !e.matches('.bench, .cr-takahashi')))]; await wait(100); speakAs = realS;
      const eat = (id) => (TOWN.CRUISE.EAT[id] || []).filter((l) => l[0] === 'm1').map((l) => l[1]);
      await until(() => document.querySelector('#view .cr-takahashi .ev-mark'), 8000); const later = Date.now() - t0;
      CRUISE.next(); const went = await until(() => document.querySelector('.talk-card'), 5000);
      return JSON.stringify({ seats, sat, ring, lock, taps, eats: heard.map(([w, l]) => eat(w).includes(l)), later, went: !!went, w: innerWidth }); })()""")], timeout=90)
    r = json.loads(out[-1])
    assert r['w'] == 390 and len(r['seats']) >= 2 and sorted(r['sat']) == sorted(r['seats']), r   # one to a seat, all taken (no one of the town sits at 奥社)
    cx, cy = 442, 96   # the crowd's spot (112 from the hero at most)
    xs, ys = [p[0] for p in r['ring']], [p[1] for p in r['ring']]
    assert len(r['ring']) == 8 - len(r['sat']) and min(xs) < cx < max(xs) and min(ys) < cy < max(ys), r   # the rest stand round it
    assert '用餐' in r['lock']['bar'] and not r['lock']['mark'] and not r['lock']['went'], r   # at it five seconds: not on yet
    assert r['taps'][0] and r['taps'][0][1] and r['taps'][1] and not r['taps'][1][1] and len(r['eats']) == 2 and all(r['eats']), r   # sat or standing: a word for the meal
    assert 4800 < r['later'] < 6500 and r['went'], r
    # a seat one of the town sits on (西村, on 駅前's bench 10–16) is not theirs: the others only, one each
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ state.town.seen.nishimura = 1;
      T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), stop('st', 'station', [60, 76], [-60, 72], { eat: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
      at('st', 'station'); await go('station'); await drive(() => state.cruise.on.stop === 'bye', 30000); await wait(150); const her = document.querySelector('#view .npc-nishimura');
      return JSON.stringify({ her: her && [her.matches('.bench'), Math.round(npcAt(her))], sat: [...document.querySelectorAll('#view .tourist.bench')].map((e) => Math.round(XY(e)[0])),
        seats: PLACE_USE.station.filter((t) => t.kind === 'sit').flatMap((t) => t.seats) }); })()"""))
    assert r['her'] == [True, -355] and sorted(r['sat']) == sorted(x for x in r['seats'] if x != -355), r

def test_the_tour_opens_a_bus_stop_it_takes_them_to(b):
    # 2026-11-23 (spec §1.3): a bus stop the story has not opened yet (稲荷神社: m8-1's) is opened by the group arriving there with
    # the tour, said once; 白鷺城 (open already) says nothing; the story's own opening still waits to be played
    r = json.loads(ev(b, "(async () => { const story = TOWN.EVENTS; " + FRESH + TRY + " T1.stops = " + BUS + """; fast(); at('sh', 'harbor'); await go('harbor');
      const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      const before = Boolean(state.town.stops.shrine), d = await drive(() => state.cruise.on.stop === 'bye', 90000); toast = realT;
      TOWN.EVENTS = story; state.currentUnit = 'm9';   // the course past m8: its events open
      return JSON.stringify({ before, stops: state.town.stops, opened: toasts.filter((m) => /導覽/.test(m)), places: d.places, seen: d.seen,
        due: TOWNEV.due().some((e) => e.id === 'm8-1'), done: Boolean(state.town.done['m8-1']) }); })()"""))
    assert not r['before'] and r['stops'] == {'castle': 1, 'shrine': 1}, r   # open from now on: the bus takes the hero there himself
    assert r['opened'] == ['跟著導覽認識了稲荷神社，之後可以自己搭公車來'], r   # once, there; not for 白鷺城, open already, nor the second time
    assert r['places'] == ['castle', 'harbor', 'shrine'] and r['seen'] == ['站sh', '站cs', '站sh2'], r
    assert r['due'] and not r['done'], r   # m8-1 (陽菜, opening it in the story) still to come

def test_reload_mid_train_or_meal_resumes_without_double_score(b):
    # 2026-11-23 (the review): the page reloaded under the train's caption, or over a meal out of doors — the trip takes up again
    # at the stop it was at, the replies given kept and none given twice
    def twice(stops, first, place, step):
        return b.run([("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + TRY + " T1.stops = " + stops + "; at('" + first + "', '" + place + "', { 'hi.0': 0 }); await go('" + place + """');
          await drive(() => state.cruise.on.stop !== '""" + first + """', 30000); await until(() => !document.querySelector('.talk-card')); await wait(400);
          """ + step + """
          return JSON.stringify({ on: state.cruise.on, bar: document.querySelector('.cruise-bar').textContent, cap: (document.querySelector('.cruise-travel') || {}).textContent || '' }); })()"""),
          ("nav", URL), ("wait", READY), ("eval", "(async () => { const on = JSON.parse(JSON.stringify(state.cruise.on)); TOWN.EVENTS = []; " + KIT + TRY + " T1.stops = " + stops + """;
          await go(on.place); const sat = document.querySelectorAll('#view .tourist.bench').length, bar = [...document.querySelectorAll('.cruise-bar span')].map((e) => e.textContent);
          await drive(() => state.cruise.on.stop === 'bye', 60000);
          return JSON.stringify({ on, sat, bar, after: state.cruise.on, place: y().dataset.place }); })()""")], timeout=120)
    # the train: the platform's stop done, the caption up (a second and a half, walking as it is) and the page gone under it
    out = twice(TRAIN, 'pf', 'platform', "window.matchMedia = mm; CRUISE.next();")
    was, r = json.loads(out[0]), json.loads(out[1])
    assert '🚃' in was['cap'] and was['on']['stop'] == 'tr' and was['on']['place'] == 'platform' and sorted(was['on']['score']) == ['hi.0', 'pf.0'], was
    assert r['on'] == was['on'] and r['bar'][1:3] == ['站tr', '搭電車去みなと漁港'], r   # still on the platform, the train still to take
    assert r['place'] == 'harbor' and r['after']['stop'] == 'bye' and sorted(r['after']['score']) == ['hi.0', 'pf.0', 'tr.0'], r
    assert {k: r['after']['score'][k] for k in was['on']['score']} == was['on']['score'], r   # those given before, as they were
    # the meal: its talk over, the five seconds at it not
    out = twice(MEAL, 'ok', 'oku', "")
    was, r = json.loads(out[0]), json.loads(out[1])
    assert '用餐' in was['bar'] and was['on']['stop'] == 'nx' and was['on']['place'] == 'oku' and sorted(was['on']['score']) == ['hi.0', 'ok.0'], was
    assert r['on'] == was['on'] and r['sat'] >= 2 and r['bar'][1] == '站nx', r   # sat down again at the meal, the next stop next
    assert r['after']['stop'] == 'bye' and sorted(r['after']['score']) == ['hi.0', 'nx.0', 'ok.0'], r
    assert {k: r['after']['score'][k] for k in was['on']['score']} == was['on']['score'], r

# the four who join one a trip from t3 (spec §1.4): the trip each comes down on last, and its unit (one trip a unit)
NEW = {'hikaru': ['t3', 'm3'], 'mizuno': ['t4', 'm4'], 'miyoko': ['t5', 'm5'], 'ajimura': ['t6', 'm6']}

def test_four_new_passengers_join_one_a_trip_with_their_own_voice(b):
    # 2026-11-23 (spec §1.4): one more a trip — ひかる on t3, 水野 on t4, ミヨコ on t5, 味村 on t6 — each drawn in the hero's parts,
    # in a voice no one else on a tour has (all 30 Chirp 3 HD voices are someone's already: theirs said its own way, as
    # 日本語教室's), with words from their own trip's unit on; aboard from that trip only (a trip not written yet: none)
    r = json.loads(ev(b, """(() => { const C = TOWN.CRUISE, P = C.PEOPLE, NEW = """ + json.dumps(NEW) + """;
      const tIdx = (id) => C.TRIPS.findIndex((t) => t.id === id), uIdx = (u) => TOWNEV.unitIdx(u), name = (w) => (CAST_VOICE[w] || [])[0];
      const heard = new Set(['hero', 'takahashi', ...Object.keys(P)]);   // whom a tour hears: the passengers, the hero, 高橋, anyone on a trip
      C.TRIPS.forEach((t) => t.stops.forEach((s) => { (s.lines || []).forEach((l) => { if (Array.isArray(l)) heard.add(l[0]); }); (s.after || []).forEach((l) => heard.add(l[0])); Object.keys(s.cast || {}).forEach((w) => heard.add(w)); }));
      const full = (v) => JSON.stringify([v[0], v[1] || 1, v[2] || 0, v[3] || 0]);   // a voice as it is made and played
      return JSON.stringify(Object.fromEntries(Object.entries(NEW).map(([id, [trip, u]]) => { const p = P[id] || {}, v = CAST_VOICE[id] || [], lk = p.look || {}, wear = p.wear || {};
        return [id, { from: p.from, named: Boolean(p.name && p.kana && p.role),
          look: Object.keys(HERO.LOOK0).filter((k) => HERO.norm(lk)[k] !== lk[k]), wear: ['head', 'face', 'neck', 'back', 'body'].filter((k) => wear[k] && !HERO.slots.includes(wear[k])),
          chirp: Boolean(v[0]) && !OLD_VOICE.test(v[0]), shared: [...heard].filter((w) => w !== id && name(w) === v[0]), same: Object.keys(CAST_VOICE).filter((w) => w !== id && full(CAST_VOICE[w]) === full(v)),
          first: ['OFF', 'SAY', 'EAT'].map((k) => (C[k][id] || []).map((l) => l[0]).sort((a, c) => uIdx(a) - uIdx(c))[0] || ''),
          aboard: C.TRIPS.filter((t) => CRUISE.party(t).includes(id)).map((t) => t.id), due: C.TRIPS.filter((t) => tIdx(trip) >= 0 && tIdx(t.id) >= tIdx(trip)).map((t) => t.id),
          unit: (C.TRIPS.find((t) => t.id === trip) || { u }).u }]; }))); })()"""))
    for id, (trip, u) in NEW.items():
        p = r[id]
        assert p['from'] == trip and p['named'] and p['look'] == [] and p['wear'] == [], (id, p)   # every part one the hero's drawing has
        assert p['chirp'] and p['shared'] == [] and p['same'] == [], (id, p)   # a Chirp 3 HD voice no one on a tour has, and no one's as it is
        assert p['first'] == [u, u, u] and p['unit'] == u, (id, p)   # off the ship, chatting and at a meal: from their own trip's unit
        assert p['aboard'] == p['due'], (id, p)   # on their own trip and the ones after, never before

def test_the_old_members_have_something_new_to_say_each_unit(b):
    # 2026-11-23 (spec §1.4): the chatter grows with the learner — each of the nine who came on t1 and t2 has something new to say
    # on each trip from t3 to t6, in that unit's grammar
    r = json.loads(ev(b, """(() => { const C = TOWN.CRUISE, old = Object.keys(C.PEOPLE).filter((id) => ['t1', 't2'].includes(C.PEOPLE[id].from));
      return JSON.stringify({ old, missing: old.flatMap((id) => ['m3', 'm4', 'm5', 'm6'].filter((u) => !(C.SAY[id] || []).some((l) => l[0] === u)).map((u) => `${id} ${u}`)) }); })()"""))
    assert sorted(r['old']) == sorted(['umeko', 'kaneda', 'yuta', 'rina', 'yoshimoto', 'ken', 'ai', 'michiyama', 'mike']), r
    assert r['missing'] == [], r

# the thirteen (2026-12-01, spec §1.1: no one new from t7 on) and the unit each trip from t7 practises; who leads it
THIRTEEN = ['umeko', 'kaneda', 'yuta', 'rina', 'yoshimoto', 'ken', 'ai', 'michiyama', 'mike', 'hikaru', 'mizuno', 'miyoko', 'ajimura']
LEADS = {'m7': ['mizuno'], 'm8': ['yoshimoto'], 'm9': ['ken', 'ai'], 'm10': ['michiyama']}

def test_every_passenger_has_something_new_for_m7_to_m10(b):
    # 2026-12-01 (spec §1.1): the same thirteen carry every trip from t7 on, each with something new on each of t7–t10 in that unit's
    # grammar — coming off the ship (OFF: the one said is the latest that fits the trip's unit, so each trip's is its own) and
    # chattering (SAY), the trip's leader a little more; every line with its Chinese
    r = json.loads(ev(b, """(() => { const C = TOWN.CRUISE, U = ['m7', 'm8', 'm9', 'm10'], ids = Object.keys(C.PEOPLE), ui = (u) => TOWNEV.unitIdx(u);
      const off = (id, u) => (C.OFF[id] || []).filter((l) => ui(l[0]) <= ui(u)).pop();   // as CRUISE says it, coming off on a trip of unit u
      const said = (k, id, u) => (C[k][id] || []).filter((l) => l[0] === u);
      return JSON.stringify({ ids, units: U.map(ui),
        off: ids.flatMap((id) => U.filter((u) => (off(id, u) || [])[0] !== u).map((u) => `${id} ${u}`)),
        say: ids.flatMap((id) => U.filter((u) => !said('SAY', id, u).length).map((u) => `${id} ${u}`)),
        lead: Object.fromEntries(U.map((u) => [u, Object.fromEntries(ids.map((id) => [id, said('SAY', id, u).length]))])),
        zh: ids.flatMap((id) => ['OFF', 'SAY'].flatMap((k) => U.flatMap((u) => said(k, id, u)))).filter((l) => !(l[1] && l[2])).map((l) => l[1]) }); })()"""))
    assert sorted(r['ids']) == sorted(THIRTEEN) and all(i >= 0 for i in r['units']), r   # no one new; the four units in the course
    assert r['off'] == [], r['off']   # coming off on t7–t10: a word of that unit
    assert r['say'] == [], r['say']   # chattering on t7–t10: something of that unit
    for u, leads in LEADS.items():   # the leader a little more than the others on their own trip
        assert all(r['lead'][u][w] >= 2 and r['lead'][u][w] > max(n for id, n in r['lead'][u].items() if id not in leads) for w in leads), (u, r['lead'][u])
    assert r['zh'] == [], r['zh']

def test_every_passenger_has_a_word_at_each_new_meal(b):
    # 2026-12-01 (spec §1.1, §2–§6): the four new meals — the liner's buffet (t7, dining), the 緣日's stalls being set up (t8, the
    # shrine), bento on 猫島's pier (t9), 源三's soba (t10) — each of the thirteen has a word for that meal there (EAT, its at), said
    # by that trip's unit; every one with its Chinese
    r = json.loads(ev(b, """(() => { const C = TOWN.CRUISE, ids = Object.keys(C.PEOPLE), ui = (u) => TOWNEV.unitIdx(u);
      const MEALS = { dining: 'm7', shrine: 'm8', nekojima: 'm9', soba: 'm10' }, at = (l) => (l[3] ? [].concat(l[3].at) : []);
      const there = (id, p) => (C.EAT[id] || []).filter((l) => ui(l[0]) <= ui(MEALS[p]) && at(l).includes(p));   // as CRUISE picks one at a meal there on that trip
      return JSON.stringify({ ids, drawn: Object.keys(MEALS).filter((p) => TOWN.PLACES.includes(p)),
        missing: ids.flatMap((id) => Object.keys(MEALS).filter((p) => !there(id, p).length).map((p) => `${id} ${p}`)),
        zh: ids.flatMap((id) => Object.keys(MEALS).flatMap((p) => there(id, p))).filter((l) => !(l[1] && l[2])).map((l) => l[1]) }); })()"""))
    assert sorted(r['ids']) == sorted(THIRTEEN) and r['drawn'] == ['dining', 'shrine', 'nekojima', 'soba'], r
    assert r['missing'] == [], r['missing']
    assert r['zh'] == [], r['zh']

def test_trip_three_rides_the_train_back_and_eats_bento_on_the_platform(b):
    # 2026-11-23 (spec §2): t3「電車に 乗って」— ひかる comes down last; by bus to 駅前 (its stop opened by the tour), up through the
    # gate to the platform, where ハル sells the group her 駅弁 and they eat them there out of doors (eat), then home by train to the
    # harbour; every reply right at once: grade S. His photos go off with a shutter's カシャ (a sound there is)
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); CRUISE.skipTo('t3'); await call(); const party = people(), t = trip('t3');
      // after the 駅弁's talk: ひかる, new today, sat down to his dream 駅弁; after the 電車 stop's: their train in at 二番線, doors open,
      // the other track empty, the timetable held, no 搭車 button for the hero (2026-11-23, the review)
      let meal = null, board = null; const quiet = () => !document.querySelector('.talk-card'), on = () => state.cruise.on || {};
      const look = async (p) => { if (p !== 'platform' || !quiet()) return; const g = (k) => y().querySelector(`.pf-train[data-track="${k}"]`);
        if (!meal && on().stop === 'densha') meal = { hikaru: !!document.querySelector('#view .cr-hikaru.bench') };
        if (!board && on().stop === 'bye') board = { now: PLATFORM.now(), open: g(2).classList.contains('open'), two: g(2).style.transform, one: g(1).style.transform, btn: !!y().querySelector('.pf-board') }; };
      const d = await tour(() => !!state.cruise.done.t3, look);
      const photos = t.stops.flatMap((s) => s.lines).filter((l) => Array.isArray(l) && l[0] === 'hikaru' && l[3] && l[3].snd === 'shutter').length;
      return JSON.stringify(Object.assign(d, { party: party.length, last: CRUISE.party(t).slice(-1)[0], errs, res: state.cruise.res.t3, asks: asks(t).length, pts: asks(t).map((a) => a.pt),
        eats: t.stops.filter((s) => s.eat).map((s) => [s.at, Object.keys(s.cast || {})]), photos, shutter: typeof SND.SYNTH.shutter, stops: state.town.stops, meal, board })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 11 and r['last'] == 'hikaru', r   # the eight, マイク, ひかる (down last), 高橋
    assert r['seen'] == titles(b, 2)[1:] and r['order'] == ['harbor', 'station', 'platform', 'harbor'], r   # by bus, up the stairs, home by train
    assert r['eats'] == [['platform', ['haru']]] and 'haru' in r['folk']['platform'] and r['sat']['platform'] >= 4 and r['meal'] == {'hikaru': True}, r   # ハル's 駅弁 on the benches, ひかる among those sat
    bd = r['board']   # the みなと港 train standing at 二番線 with its doors open while they board; 1番線 empty
    assert bd['now'] == {'track': 2, 'to': 'minatoko', 'kind': bd['now']['kind'], 'phase': 'stop'} and bd['open'] and bd['two'] == 'translateX(0px)' and '1400px' in bd['one'] and not bd['btn'], bd
    assert r['asks'] >= 20 and r['pts'].count('m3') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S
    assert r['photos'] >= 2 and r['shutter'] == 'function' and r['stops'].get('station') == 1, r

def test_trip_four_bathes_by_the_rules_and_lunches_at_rairai(b):
    # 2026-11-23 (spec §3): t4「月の湯と 中華街」— 水野 comes down last; by bus to 月の湯 (松's rules; its stop opened by the tour),
    # by bus to 中華街 (王 making 豚まん), through the 牌樓 into 大通り and in to らいらいけん, sat down at its tables (黄), home by bus
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); CRUISE.skipTo('t4'); await call(); const party = people(), t = trip('t4');
      // at らいらいけん after its talk: 水野, new today (his appetite the joke), sat at a table — tapped, a word for the meal (EAT), not chatter
      let mz = null, op = null; const look = async (p) => { if (p === 'rairai' && op === null) op = CRUISE.opens('rairai'); if (mz || p !== 'rairai' || document.querySelector('.talk-card') || (state.cruise.on || {}).stop !== 'bye') return;
        const e = document.querySelector('#view .cr-mizuno'), realS = speakAs, heard = []; if (!e) return; speakAs = (w, l) => { heard.push(l); return Promise.resolve(); };
        e.click(); await wait(30); speakAs = realS; mz = { sat: e.matches('.bench'), heard }; };
      const d = await tour(() => !!state.cruise.done.t4, look), of = (k) => (TOWN.CRUISE[k].mizuno || []).map((l) => l[1]);
      return JSON.stringify(Object.assign(d, { party: party.length, last: CRUISE.party(t).slice(-1)[0], errs, res: state.cruise.res.t4, asks: asks(t).length, pts: asks(t).map((a) => a.pt),
        seat: t.stops.filter((s) => s.seat).map((s) => s.at), stops: state.town.stops, mz, eat: of('EAT'), say: of('SAY'), op: [op, CRUISE.opens('rairai')] })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['op'] == [True, False], r   # らいらいけん the tour's while it lunches there (WORK.can refuses 外場 then: release review), its own again after
    assert r['party'] == 12 and r['last'] == 'mizuno', r   # ひかる and 水野 aboard now
    assert r['seen'] == titles(b, 3)[1:] and r['order'] == ['harbor', 'sento', 'chinatown', 'chinadori', 'rairai', 'harbor'], r
    assert r['seat'] == ['rairai'] and r['sat']['rairai'] >= 9, r   # all らいらいけん's stools taken (nine), the rest standing by
    mz = r['mz']   # 水野 among them, the newcomer seated first
    assert mz and mz['sat'] and len(mz['heard']) == 1 and mz['heard'][0] in r['eat'] and mz['heard'][0] not in r['say'], mz
    assert all(w in r['folk'][p] for p, w in [('sento', 'matsu'), ('chinatown', 'wang'), ('chinadori', 'zhou'), ('rairai', 'huang')]), r
    assert r['asks'] >= 20 and r['pts'].count('m4') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5 and r['stops'].get('sento') == 1, r

def test_a_meal_has_words_for_what_is_eaten_there_only(b):
    # 2026-11-23 (the ruling): a word at a meal about a dish (t2's やきとり and からあげ at the 居酒屋, 梅子's cold tea …) carries where
    # it is eaten (EAT's at) and is said there only — never at らいらいけん's tables, where the others' are; at the 居酒屋 it still is
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ T1.u = 'm4';   // t1's eight, their words up to m4
      const tagged = Object.entries(TOWN.CRUISE.EAT).flatMap(([id, ls]) => ls.filter((l) => l[3]).map((l) => [id, l[1], [].concat(l[3].at)]));
      const heard = async (place, mid) => { T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), mid, stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
        at(mid.id, place); await go(place); await drive(() => state.cruise.on.stop === 'bye', 30000); await wait(100);
        const realS = speakAs, out = [], sat = document.querySelectorAll('#view .tourist.bench').length; speakAs = (w, l) => { out.push([w, l]); return Promise.resolve(); };
        for (let n = 0; n < 24; n++) for (const id of ['rina', 'yoshimoto', 'umeko']) { const e = document.querySelector(`#view .cr-${id}`); if (e) { e.click(); await wait(5); } }
        speakAs = realS; return { out, sat }; };
      const rl = await heard('rairai', stop('rl', 'rairai', [11.6, 9.6], [12.4, 10.8], { room: true, seat: true }));
      const iz = await heard('izakaya', stop('iz', 'izakaya', [7, 8.6], [12, 9], { room: true, seat: true }));
      const eat = (w) => (TOWN.CRUISE.EAT[w] || []).map((l) => l[1]), isTagged = (w, l) => tagged.some((x) => x[0] === w && x[1] === l);
      return JSON.stringify({ tagged, rl: { sat: rl.sat, n: rl.out.length, notEat: rl.out.filter(([w, l]) => !eat(w).includes(l)), tagged: rl.out.filter(([w, l]) => isTagged(w, l)) },
        iz: { n: iz.out.length, tagged: [...new Set(iz.out.filter(([w, l]) => isTagged(w, l)).map(([w, l]) => l))] } }); })()"""))
    t = r['tagged']
    assert any('やきとり' in l and at == ['izakaya'] for _, l, at in t) and any('からあげ' in l for _, l, at in t) and any('ラーメン' in l for _, l, at in t), t   # the dishes named
    assert all(at and all(isinstance(p, str) for p in at) for _, _, at in t), t
    assert r['rl']['sat'] == 8 and r['rl']['n'] == 72 and r['rl']['notEat'] == [] and r['rl']['tagged'] == [], r['rl']   # sat at らいらいけん: words for a meal, none about another's dish
    assert r['iz']['n'] == 72 and len(r['iz']['tagged']) >= 2, r['iz']   # at the 居酒屋 its own come up

def test_every_train_the_tour_takes_comes_in_by_its_station(b):
    # 2026-11-23 (the review of the train): a stop gone to by train (go: 'train') arrives by that place's station (WAYS' train>place:
    # where one steps in off a train) — check-events cannot see WAYS
    r = json.loads(ev(b, """(() => JSON.stringify(TOWN.CRUISE.TRIPS.flatMap((t) => t.stops.filter((s) => s.go === 'train').map((s) => [t.id, s.id, s.at, Boolean(WAYS['train>' + s.at])]))))()"""))
    assert r and all(w for _, _, _, w in r), r

def test_after_hours_the_tour_still_goes_in_to_lunch(b):
    # 2026-11-23: らいらいけん's door shut after 20:00 (PLACE_SHUT) opens for the tour on its way in (CRUISE.opens), as the town's shops
    # do for it — the group would else stand in 大通り for ever; on one's own at that hour it stays shut
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), stop('dr', 'chinadori', [40, 60], [-40, 50]),
        stop('rl', 'rairai', [11.6, 9.6], [12.4, 10.8], { room: true, seat: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
      at('dr', 'chinadori'); await go('chinadori'); TOWNEV.clock = { h: 21, day: new Date(2026, 10, 10) };
      const before = PLACE_SHUT.rairai(), d = await drive(() => state.cruise.on.stop === 'bye', 30000);
      const alone = (() => { const on = state.cruise.on; state.cruise.on = null; const s = PLACE_SHUT.rairai(); state.cruise.on = on; return s; })();
      return JSON.stringify({ before, places: d.places, stop: state.cruise.on.stop, alone }); })()"""))
    assert r['before'] and r['alone'], r   # shut at 21:00, to anyone on their own
    assert 'rairai' in r['places'] and r['stop'] == 'bye', r   # in to lunch with the tour all the same

def test_the_morning_market_stands_six_to_ten(b):
    # 2026-11-23 (spec §1.6): みなと漁港's 朝市 every morning 6:00–10:00 — three stalls (fish, dried fish, the grill), their keepers
    # behind them, a few shoppers, more gulls; none at 5:59 nor at 10:00 sharp; a trip under way with its stop at the harbour flagged
    # market (t6) has them whatever the hour — standing as the ship comes in. Never over the gangway, the shop's door nor the ground
    # walked on
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """
      const look = async (h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
        return { stalls: [...y().querySelectorAll('.ic-stall')].map((g) => g.dataset.stall), btns: ['sakana', 'himono', 'yaki'].filter((id) => y().querySelector(`.use-btn[data-use="${id}"]`)),
          keepers: [...y().querySelectorAll('.ic-market .stall-keeper')].map((g) => g.dataset.keeper), shoppers: y().querySelectorAll('.ic-shopper').length, gulls: y().querySelectorAll('.ic-gull').length }; };
      const hours = {}; for (const h of [5 + 59 / 60, 6, 9 + 59 / 60, 10, 15]) hours[h.toFixed(2)] = await look(h);
      const fn = [5 + 59 / 60, 6, 9 + 59 / 60, 10, 15].map((h) => ICHIBA.open(h, false)).concat([ICHIBA.open(15, true), ICHIBA.open(3, true)]);
      // a trip under way, at a stop of the harbour flagged market: at 15:00 the stalls stand; the same trip unflagged: none
      T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40], { market: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
      at('hi', 'harbor'); const tour = await look(15);
      const box = (e) => { const q = e.getBBox(); return [q.x, q.y, q.x + q.width, q.y + q.height]; }, cross = (a, c) => a[0] < c[2] && c[0] < a[2] && a[1] < c[3] && c[1] < a[3];
      const stalls = [...y().querySelectorAll('.ic-stall')].map(box), ramp = box(y().querySelector('.cruise-ramp')), door = box(y().querySelector('.su-door'));
      const clear = { ramp: stalls.every((s) => !cross(s, ramp)), door: stalls.every((s) => !cross(s, door)), ground: stalls.every((s) => s[3] <= 370 - walkTop('harbor') + 1) };   // behind the ground walked on
      T1.stops[0].market = undefined; const plain = await look(15);
      // the ship called in at 15:00 for a trip whose first stop is the market's: they stand as it comes in, the harbour not drawn anew
      state.cruise.on = null; T1.stops[0].market = true; saveState(); await look(15); const yd = y(), before = yd.querySelectorAll('.ic-stall').length;
      document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click(); await wait(300);
      const arrived = { same: y() === yd, stalls: yd.querySelectorAll('.ic-stall').length, btns: yd.querySelectorAll('.use-btn[data-use="yaki"]').length, sig: yd.dataset.sig === TOWNEV.sig('harbor') };
      return JSON.stringify({ hours, fn, tour, plain, clear, before, arrived }); })()"""))
    h = r['hours']
    assert h['5.98']['stalls'] == [] and h['10.00']['stalls'] == [] and h['15.00']['stalls'] == [] and h['5.98']['btns'] == [] and h['10.00']['btns'] == [], h   # 5:59, 10:00 sharp, the afternoon: none
    for k in ('6.00', '9.98'):
        m = h[k]
        assert m['stalls'] == ['sakana', 'himono', 'yaki'] and m['btns'] == ['sakana', 'himono', 'yaki'], (k, m)   # three, each a thing to tap
        assert m['keepers'] == ['sakanaya', 'himonoya', 'hamayaki'] and m['shoppers'] >= 2 and m['gulls'] >= 3, (k, m)   # someone behind each; shoppers; more gulls
    assert r['fn'] == [False, True, True, False, False, True, True], r['fn']
    assert r['tour']['stalls'] == ['sakana', 'himono', 'yaki'] and r['plain']['stalls'] == [], r   # a t6 market stop at 15:00: standing
    assert r['clear'] == {'ramp': True, 'door': True, 'ground': True}, r['clear']
    assert r['before'] == 0 and r['arrived'] == {'same': True, 'stalls': 3, 'btns': 1, 'sig': True}, r

def test_a_save_as_the_market_packs_up_leaves_who_comes_at_ten_to_the_minute(b):
    # 2026-11-23 (review): at 10:00 the 朝市 packs up, みなと寿司's noren goes out and 健二 comes to the harbour; a save before the
    # minute's tick puts the market away and the noren out in place (ICHIBA.sync) but leaves who stands where to that tick — the
    # harbour then drawn anew, 健二 in it
    r = json.loads(ev(b, "(async () => { " + FRESH + """ state.town.seen.kenji = 1; saveState();
      TOWNEV.clock = { h: 9 + 59 / 60, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      const yd = y(), before = { stalls: yd.querySelectorAll('.ic-stall').length, kenji: !!yd.querySelector('.npc-kenji') };
      TOWNEV.clock = { h: 10, day: new Date(2026, 10, 10) }; saveState();
      const saved = { same: y() === yd, stalls: yd.querySelectorAll('.ic-stall').length, noren: !!yd.querySelector('.su-front .su-noren'), behind: yd.dataset.sig !== TOWNEV.sig('harbor') };
      sceneMinute(); await until(() => y() && y() !== yd, 6000); await wait(300);
      return JSON.stringify({ before, saved, after: { kenji: !!y().querySelector('.npc-kenji'), sig: y().dataset.sig === TOWNEV.sig('harbor') } }); })()"""))
    assert r['before'] == {'stalls': 3, 'kenji': False}, r
    assert r['saved'] == {'same': True, 'stalls': 0, 'noren': True, 'behind': True}, r   # put away in place, the noren out; who stands where left to the tick
    assert r['after'] == {'kenji': True, 'sig': True}, r   # the minute's tick: drawn anew, 健二 at the harbour

def test_minato_sushi_opens_off_the_harbour(b):
    # 2026-11-23 (spec §1.5): みなと寿司 beside the 漁協, in by its door on the harbour; 源さん behind the counter 10–14 and 17–21, his
    # hands at work; in the break or by night its door says when it opens, and in the shop then 源さん is away and its menu shut,
    # saying when it opens — never an empty card. Its seats: enough for the tour, none on top of another, none where he stands
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const toasts = [], realT = toast; toast = (m, ms) => { toasts.push(m); return realT(m, ms); };
      const at = async (place, h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
      const cards = () => ({ menu: !!document.querySelector('.menu-card'), talk: !!document.querySelector('.talk-card') });
      await at('harbor', 12); const open12 = { noren: !!y().querySelector('.su-front .su-noren'), shut: !!y().querySelector('.su-front .su-junbi') };
      y().querySelector('.use-btn[data-use="sushi"]').click(); await until(() => y() && y().dataset.place === 'sushi', 8000); await wait(300);
      const inside = { place: y().dataset.place, hash: location.hash, gen: !!y().querySelector('.npc-gen'), hands: !!y().querySelector('.su-hands'), menu: !!y().querySelector('.use-btn[data-use="menu"]'), fuda: !!y().querySelector('.use-btn[data-use="fuda"]') };
      y().querySelector('.npc-gen').click(); await until(() => document.querySelector('.talk-card'), 5000);
      const hello = { who: (document.querySelector('.talk-name') || {}).textContent || '', picks: [...document.querySelectorAll('.talk-card [data-choose]')].map((x) => x.dataset.go) }; TALK.close();
      toasts.length = 0; await at('harbor', 15); const shut15 = { noren: !!y().querySelector('.su-front .su-noren'), shut: !!y().querySelector('.su-front .su-junbi') };
      y().querySelector('.use-btn[data-use="sushi"]').click(); await wait(1500); const door15 = { place: y().dataset.place, toast: toasts.slice() };
      const away = async (h) => { toasts.length = 0; await at('sushi', h); const o = { gen: !!y().querySelector('.npc-gen'), hands: !!y().querySelector('.su-hands'), menu: !!y().querySelector('.use-btn[data-use="menu"]') };
        const f = y().querySelector('.use-btn[data-use="fuda"]'); o.fuda = !!f; if (f) { f.click(); await wait(1600); } return Object.assign(o, cards(), { toast: toasts.slice() }); };
      const in15 = await away(15), in22 = await away(22), in8 = await away(8);
      toast = realT;
      const u = TOWN.SPOTS.sushi.counter, me = isoXY(u.u, u.v), seats = []; PLACE_USE.sushi.filter((t) => t.kind === 'seat').forEach((t) => t.seats.forEach((q) => { const p = isoXY(q[0], q[1], q[2]); if (!seats.some((s) => Math.hypot(s[0] - p[0], s[1] - p[1]) < 1)) seats.push(p); }));
      let near = Infinity; seats.forEach((p, i) => seats.forEach((q, j) => { if (i < j) near = Math.min(near, Math.hypot(p[0] - q[0], p[1] - q[1])); }));
      return JSON.stringify({ open12, inside, hello, shut15, door15, in15, in22, in8, seats: seats.length, near: Math.round(near), gen: Math.round(Math.min(...seats.map((p) => Math.hypot(p[0] - me[0], p[1] - me[1])))),
        hours: TOWN.CAST.gen.hours.map((x) => x.slice(0, 3)) }); })()"""))
    assert r['hours'] == [[10, 14, 'sushi'], [17, 21, 'sushi']], r['hours']
    assert r['open12'] == {'noren': True, 'shut': False} and r['shut15'] == {'noren': False, 'shut': True}, r   # its noren out while open; 準備中 in the break
    assert r['inside'] == {'place': 'sushi', 'hash': '#/sushi', 'gen': True, 'hands': True, 'menu': True, 'fuda': False}, r['inside']   # in off the harbour; 源さん at work
    assert '源' in r['hello']['who'] and r['hello']['picks'] == ['order', 'chat'], r['hello']   # tapped: 點餐 or 閒聊, as the town's keepers
    hours = '（營業時間 10:00–14:00、17:00–21:00）。'
    assert r['door15']['place'] == 'harbor' and 'みなと寿司 準備中，17:00 開店' + hours in r['door15']['toast'], r['door15']   # the break: shut, and when it opens
    for k, want in (('in15', 'みなと寿司 準備中，17:00 開店'), ('in22', 'みなと寿司 今天的營業結束了，明天 10:00 開店'), ('in8', 'みなと寿司 準備中，10:00 開店')):
        x = r[k]
        assert not x['gen'] and not x['hands'] and not x['menu'] and x['fuda'], (k, x)   # 源さん away, the menu's tags shut
        assert not x['menu'] and not x['talk'] and want + hours in x['toast'], (k, x)   # no empty card: a toast with when it opens next (8:00: today, not tomorrow)
    assert r['seats'] >= 13 and r['near'] >= 30 and r['gen'] >= 30, r   # room for the thirteen of t6; the 30 px a seat; not where 源さん stands

def test_thirteen_sit_down_to_lunch_at_minato_sushi(b):
    # 2026-11-23 (spec §5, for t6): by t6 the group is thirteen (the eight, マイク, ひかる, 水野, ミヨコ, 味村); a lunch stop at みなと寿司
    # (seat) sits all thirteen at its counter and tables, none closer than 30 px to another — a trip of the test's own after t5 and t6
    # (stand-ins for them till they are written: whoever joins on them is aboard)
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ const C = TOWN.CRUISE;
      ['t5', 't6'].forEach((id, k) => { if (!C.TRIPS.some((t) => t.id === id)) C.TRIPS.push({ id, u: ['m5', 'm6'][k], title: id, stops: [] }); });
      C.TRIPS.push({ id: 'tz', u: 'm6', title: '昼', stops: [stop('hi', 'harbor', [180, 56], [40, 40]), stop('su', 'sushi', [6.4, 9.4], [8.4, 9.6], { room: true, seat: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })] });
      state.currentUnit = 'm6'; state.cruise.on = { trip: 'tz', step: 1, stop: 'su', place: 'harbor', score: {} }; saveState();
      TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      const d = await drive(() => state.cruise.on.stop === 'bye' && y().dataset.place === 'sushi' && !document.querySelector('.talk-card'), 60000); await wait(300);
      const sat = [...document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel')], xy = sat.map(XY); let near = Infinity;
      xy.forEach((p, i) => xy.forEach((q, j) => { if (i < j) near = Math.min(near, Math.hypot(p[0] - q[0], p[1] - q[1])); }));
      return JSON.stringify({ party: CRUISE.party(C.TRIPS.find((t) => t.id === 'tz')).length, place: y().dataset.place, sat: sat.length, near: Math.round(near), aji: !!document.querySelector('#view .cr-ajimura.bench'),
        standing: tourists().filter((e) => !e.matches('.bench, .kneel')).map((e) => e.dataset.who), gen: !!document.querySelector('#view .npc-gen') }); })()"""))
    assert r['party'] == 13 and r['place'] == 'sushi', r
    assert r['sat'] == 13 and r['aji'] and r['standing'] == ['takahashi'], r   # every one of them sat down (味村 too); 高橋 standing by
    assert r['near'] >= 30 and r['gen'], r

def test_trip_five_climbs_to_oku_and_eats_at_the_chaya(b):
    # 2026-11-23 (spec §4): t5「千本鳥居」— ミヨコ comes down last; by bus to 稲荷神社, its stop not opened by the story yet (m8-1):
    # the tour opens it; 道山 lost at the 千本鳥居's mouth (as ミヨコ saw coming) and found; up through the torii to 奥社, lunch at its
    # 茶屋 out of doors (eat) — ミヨコ, new today, on its 縁台, the rest standing round, the おかみ there — down again, home by bus;
    # every reply right at once: grade S
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      fast(); CRUISE.skipTo('t5'); const shut = !state.town.stops.shrine; await call(); const party = people(), t = trip('t5');
      const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };
      const quiet = () => !document.querySelector('.talk-card'), on = () => state.cruise.on || {}, at = (id) => { const e = document.querySelector(`#view .cr-${id}`); return e && XY(e); };
      // 道山 during the 千本鳥居's talk (away by the torii's mouth) and after it (back with them); at the 茶屋 after its talk: who sits
      let lost = null, found = null, meal = null; const look = async (p) => {
        const s = (trip('t5').stops.find((x) => x.id === on().stop) || {});
        if (!lost && p === 'shrine' && on().stop === 'senbon' && !quiet()) lost = { me: at('michiyama'), crowd: s.crowd };
        if (!found && p === 'shrine' && on().stop === 'okusha' && quiet()) found = { me: at('michiyama'), crowd: trip('t5').stops.find((x) => x.id === 'senbon').crowd };
        if (!meal && p === 'oku' && on().stop === 'gezan' && quiet()) meal = { sat: [...document.querySelectorAll('#view .tourist.bench')].map((e) => e.dataset.who), seats: PLACE_USE.oku.filter((x) => x.kind === 'sit').flatMap((x) => x.seats).length,
          chaya: !!y().querySelector('.use-btn[data-use="chaya"]'), bar: document.querySelector('.cruise-bar').textContent }; };
      const d = await tour(() => !!state.cruise.done.t5, look);
      return JSON.stringify(Object.assign(d, { shut, party: party.length, last: CRUISE.party(t).slice(-1)[0], errs, res: state.cruise.res.t5, asks: asks(t).length, pts: asks(t).map((a) => a.pt),
        eats: t.stops.filter((s) => s.eat).map((s) => s.at), stops: state.town.stops, lost, found, meal, says: [...new Set(t.stops.flatMap((s) => s.lines).filter((l) => Array.isArray(l)).map((l) => l[0]))] })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 13 and r['last'] == 'miyoko', r   # the eight, マイク, ひかる, 水野, ミヨコ (down last), 高橋
    assert r['seen'] == titles(b, 4)[1:] and r['order'] == ['harbor', 'shrine', 'oku', 'shrine', 'harbor'], r   # by bus, up through the torii, down, home by bus
    assert r['shut'] and r['stops'].get('shrine') == 1, r   # 稲荷神社's stop: shut before, opened by the tour
    lost, found = r['lost'], r['found']
    assert lost and abs(lost['me'][0] - lost['crowd'][0]) > 50 and found and abs(found['me'][0] - found['crowd'][0]) < 60, r   # 道山 away by the torii, then back with them
    assert r['eats'] == ['oku'] and r['meal']['chaya'] and '用餐' in r['meal']['bar'], r['meal']   # the 茶屋 open, a meal out of doors
    assert 'miyoko' in r['meal']['sat'] and len(r['meal']['sat']) == r['meal']['seats'] and r['sat']['oku'] == r['meal']['seats'], r['meal']   # its 縁台 full, ミヨコ on it; the rest round
    assert 'chihaya' in r['says'] and 'chaya' in r['says'] and 'chihaya' in r['folk']['shrine'], r   # 千早 at the hall, the 茶屋's おかみ
    assert r['asks'] >= 20 and r['pts'].count('m5') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S

def test_trip_six_walks_the_market_and_lunches_at_the_sushi_bar(b):
    # 2026-11-23 (spec §5): t6「朝市と すし」at 15:00 — no 朝市 at that hour, yet its stalls stand all the time the group is at the
    # harbour (its stops there flagged market) and are gone again after; the market's keepers speak at their stalls; 味村 comes down
    # last; lunch at みなと寿司 in 源さん's break (brought out), all thirteen sat at its counter and tables; every reply right at once: S
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const at15 = async (place) => { TOWNEV.clock = { h: 15, day: new Date(2026, 10, 10) }; location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
      fast(); CRUISE.skipTo('t6'); state.currentUnit = 'm6'; saveState(); await at15('harbor'); const before = y().querySelectorAll('.ic-stall').length;
      document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click(); await until(() => document.querySelector('.talk-card'));
      const party = people(), t = trip('t6'), stalls = {}, names = new Set();
      const look = async (p) => { const c = document.querySelector('.talk-card:not(.asking) .talk-name'); if (c) names.add(c.firstChild.textContent);
        if (p === 'harbor') { const n = y().querySelectorAll('.ic-stall').length; stalls[n] = (stalls[n] || 0) + 1; } };
      const d = await tour(() => !!state.cruise.done.t6, look);
      await at15('harbor'); const after = y().querySelectorAll('.ic-stall').length;
      return JSON.stringify(Object.assign(d, { before, after, stalls, names: [...names], party: party.length, last: CRUISE.party(t).slice(-1)[0], errs, res: state.cruise.res.t6, asks: asks(t).length, pts: asks(t).map((a) => a.pt),
        seat: t.stops.filter((s) => s.seat).map((s) => s.at), market: t.stops.filter((s) => s.at === 'harbor').map((s) => Boolean(s.market)), h: TOWNEV.clock.h })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 14 and r['last'] == 'ajimura', r   # thirteen now, 味村 down last; 高橋
    assert r['seen'] == titles(b, 5)[1:] and r['order'] == ['harbor', 'sushi', 'harbor'], r   # the market, in next door to lunch, out again
    assert r['h'] == 15 and r['before'] == 0 and r['after'] == 0 and r['market'] and all(r['market']), r   # none at 15:00 before or after
    assert list(r['stalls']) == ['3'], r['stalls']   # all the time they are at the harbour: the three stalls
    assert all(n in r['names'] for n in ['魚屋のおじさん', '干物屋のおばあさん', '浜焼きのお姉さん', '源さん']), r['names']   # the keepers say their own lines
    assert r['seat'] == ['sushi'] and r['sat']['sushi'] == 13 and 'gen' in r['folk']['sushi'], r   # all thirteen sat; 源さん there in his break
    assert r['asks'] >= 20 and r['pts'].count('m6') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S

# ---- t7–t10 (2026-12-01, docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md): no one new from t7 on (§1.1) ----
# a fade's line as the screen goes over to a place further off (a bus, a boat): the trip's rides; XY: where one stands
RIDES = """const fades = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('cruise-travel')) fades.push(n.textContent); }))).observe(document.body, { childList: true });
  const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };"""

def test_trip_seven_shows_the_ship_from_deck_to_dining_room_and_back_down(b):
    # spec §3: t7「船の 中へ」— the thirteen come down (no one new: no join) and 水野 leads them back up: the gangway a way next
    # door (walked, no fade) onto the liner's deck — its stops there on its open floor, none in its pool, on its loungers or at the
    # telescope's foot — in through its door to 「レストラン かもめ」, all thirteen sat at its tables, out on deck again, down the
    # gangway and seen off; every reply right at once: grade S
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + RIDES + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      if (!trip('t7')) return JSON.stringify({ stuck: 'no t7 in TRIPS' }); fast(); CRUISE.skipTo('t7'); await call(); const party = people(), t = trip('t7'), bad = [];
      const look = async (p) => { if (p !== 'deck' || !document.querySelector('.talk-card')) return;   // on deck, a talk on: where each stands
        document.querySelectorAll('#view .tourist').forEach((e) => { const q = XY(e); if (q[1] < 14 || q[1] > walkTop('deck', q[0]) || walkBlocks('deck').some((k) => yIn(k, q))) bad.push([state.cruise.on.stop, e.dataset.who, q.map(Math.round)]); }); };
      const d = await tour(() => !!state.cruise.done.t7, look);
      return JSON.stringify(Object.assign(d, { party: party.length, join: t.join || null, errs, fades, bad: bad.slice(0, 6), res: state.cruise.res.t7, asks: asks(t).length, pts: asks(t).map((a) => a.pt),
        seat: t.stops.filter((s) => s.seat).map((s) => s.at) })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 14 and r['join'] is None, r   # the thirteen and 高橋: no one new
    assert r['seen'] == titles(b, 6)[1:] and r['order'] == ['harbor', 'deck', 'dining', 'deck', 'harbor'], r   # up the gangway, in to lunch, out, down
    assert r['fades'] == [], r   # walked up and down the gangway: no ride's fade
    assert r['seat'] == ['dining'] and r['sat']['dining'] == 13, r   # all thirteen at the buffet's tables
    assert r['bad'] == [], r   # on deck, everyone on its open floor
    assert r['asks'] >= 20 and r['pts'].count('m7') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S

def test_trip_eight_readies_the_festival_by_day_and_eats_at_the_stalls(b):
    # spec §4, §1.4: t8「お祭りの 準備」at 10:00 — 吉本 leads; by bus to 稲荷神社, where the 緣日's stalls stand by day, their keepers
    # behind them, all the time the group is there (every stop there flagged ennichi, one run of them) — 千早 brought out, the
    # keepers speaking at their stalls; lunch at the stalls out of doors (eat), nowhere to sit there: all thirteen stand round the
    # crowd's spot in a ring; home by bus; at that hour before and after, no stalls; every reply right at once: grade S
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + RIDES + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const stalls = () => { const signs = [...y().querySelectorAll('.ennichi text')].map((e) => e.textContent); return SHRINE_STALLS.filter((q) => signs.includes(q[3])).length; };
      if (!trip('t8')) return JSON.stringify({ stuck: 'no t8 in TRIPS' }); fast(); CRUISE.skipTo('t8'); await go('shrine'); const before = stalls();
      await call(); const party = people(), t = trip('t8'), k = t.stops.findIndex((s) => s.eat), ms = t.stops[k] || {}, nx = t.stops[k + 1] || {}, up = {}, names = new Set(); let meal = null;
      const look = async (p) => { const c = document.querySelector('.talk-card:not(.asking) .talk-name'); if (c) names.add(c.firstChild.textContent);
        if (p === 'shrine') { const n = stalls(); up[n] = (up[n] || 0) + 1; }
        if (!meal && p === 'shrine' && (state.cruise.on || {}).stop === nx.id && !document.querySelector('.talk-card')) {   // the meal's talk over: at it
          const ring = [...document.querySelectorAll('#view .tourist:not(.cr-takahashi)')];
          meal = { n: ring.length, sat: ring.filter((e) => e.matches('.bench, .kneel')).length, xy: ring.map(XY), bar: document.querySelector('.cruise-bar').textContent }; } };
      const d = await tour(() => !!state.cruise.done.t8, look);
      await go('shrine'); const after = stalls(), shrine = t.stops.map((s, i) => [i, s]).filter(([, s]) => s.at === 'shrine');
      return JSON.stringify(Object.assign(d, { before, after, up, names: [...names], meal, fades, party: party.length, join: t.join || null, errs, res: state.cruise.res.t8, asks: asks(t).length,
        pts: asks(t).map((a) => a.pt), n: SHRINE_STALLS.length, eat: [ms.at, ms.hero, ms.crowd], flagged: shrine.length > 0 && shrine.every(([, s]) => s.ennichi),
        run: shrine.every(([i], j) => i === shrine[0][0] + j), h: TOWNEV.clock.h })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 14 and r['join'] is None, r   # the thirteen and 高橋: no one new
    assert r['seen'] == titles(b, 7)[1:] and r['order'] == ['harbor', 'shrine', 'harbor'], r
    assert len(r['fades']) == 2 and all('公車' in f for f in r['fades']), r   # by bus there and back
    assert r['h'] == 10 and r['before'] == 0 and r['after'] == 0, r   # 10:00 with no trip there: no stalls
    assert r['flagged'] and r['run'] and list(r['up']) == [str(r['n'])], r['up']   # every moment they are there: every stall
    assert all(w in r['names'] for w in ['千早', 'たこやき屋のお兄さん', 'わたあめ屋のおばさん', 'かき氷屋のお兄さん', 'チョコバナナ屋のお姉さん']) and 'chihaya' in r['folk']['shrine'], r['names']
    m, (at, hero, crowd) = r['meal'], r['eat']
    assert at == 'shrine' and m and m['n'] == 13 and m['sat'] == 0 and '用餐' in m['bar'], m   # nowhere to sit: all thirteen standing at it
    cx, cy = hero[0] + (1 if crowd[0] > hero[0] else -1) * min(112, abs(crowd[0] - hero[0])), crowd[1]
    xs, ys = [p[0] for p in m['xy']], [p[1] for p in m['xy']]
    assert min(xs) < cx < max(xs) and min(ys) < cy < max(ys), (cx, cy, m)   # round the crowd's spot
    assert r['asks'] >= 20 and r['pts'].count('m8') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S

# where each tourist stands that is no place to stand on 猫島 (during a talk at stop): off its ground, in a thing, or on one of its cats on
# the ground (NEKO.catBox: the cat's width, its ground line ± a little) — up the shrine's steps only ゆうた, and the hero, at ねこの 神社 (its
# bell rung at the top, 2026-12-02, A5; ruling R9: no one else, and not at another stop)
NJ_BAD = """const njBad = (stop) => { const cats = NEKO.GROUND_CATS.map((id) => { const [x0, , x1, y1] = NEKO.catBox(id); return [x0 - 600, x1 - 600, 370 - y1]; });
    const bell = (who, q) => stop === 'jinja' && (who === 'yuta' || who === 'hero') && Boolean(yOnFlight('nekojima', q)), me = ['hero', Math.round(yh.X), Math.round(yh.Y)];
    return [...document.querySelectorAll('#view .tourist')].filter((e) => !e.matches('.bench, .kneel')).map((e) => [e.dataset.who, ...XY(e).map(Math.round)])
      .filter(([who, X, Y]) => !bell(who, [X, Y]) && (Y < 14 || Y > walkTop('nekojima', X) || walkBlocks('nekojima').some((k) => yIn(k, [X, Y])) || cats.some(([a, c, g]) => X > a && X < c && Math.abs(Y - g) < 10)))
      .concat(yOnFlight('nekojima', me.slice(1)) && !bell('hero', me.slice(1)) ? [me] : []); };"""

def test_trip_nine_sails_to_the_cat_island_and_back(b):
    # spec §5, §2.3: t9「猫島」— 健・愛 lead (no one new); over in 健二's boat (⛵) to 猫島, he by his boat at every stop there; the
    # stops on the island on its open floor (none in a thing, off its ground or on a cat); the cat shrine, then the bento on the pier
    # (eat: 愛's wish for a cat said first — マイク's 「わたしも 飼おうかな」 at the meal follows it): the island's seats taken, the rest in
    # a ring round the crowd's spot; back by boat (⛵), seen off; every reply right at once: grade S. Afterwards 健二, met now (ruling R8),
    # offers the island at the harbour at 12:00 (R5: the offer after a real t9)
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + RIDES + NJ_BAD + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      if (!trip('t9')) return JSON.stringify({ stuck: 'no t9 in TRIPS' }); fast(); CRUISE.skipTo('t9'); await call(); const party = people(), t = trip('t9'), bad = [];
      const k = t.stops.findIndex((s) => s.eat), nx = t.stops[k + 1] || {}, seats = PLACE_USE.nekojima.filter((q) => q.kind === 'sit').flatMap((q) => q.seats).length; let meal = null;
      const look = async (p) => { const card = document.querySelector('.talk-card');
        if (p === 'nekojima' && card) njBad(state.cruise.on.stop).forEach((q) => bad.push([state.cruise.on.stop, ...q]));   // a talk on the island: where each stands
        if (!meal && p === 'nekojima' && (state.cruise.on || {}).stop === nx.id && !card) {   // the bento's talk over: at it
          const ring = [...document.querySelectorAll('#view .tourist:not(.cr-takahashi)')];
          meal = { n: ring.length, sat: ring.filter((e) => e.matches('.bench')).length, xy: ring.filter((e) => !e.matches('.bench')).map(XY), bar: document.querySelector('.cruise-bar').textContent }; } };
      const d = await tour(() => !!state.cruise.done.t9, look); await wait(300);
      const box = document.querySelector('.cr-result'); if (box) box.querySelector('.crr-ok').click(); await wait(200);
      while (document.querySelector('.talk-card')) { document.querySelector('.talk').click(); await wait(30); }   // 高橋's word with the first pay
      // 健二 at the harbour at noon (his hours there), met now: his question
      TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(400);
      const kj = y().querySelector('.npc[data-npc="kenji"]'); let offer = null;
      if (kj) { kj.click(); await until(() => document.querySelector('.talk-card'), 4000); await wait(100); const j = document.querySelector('.talk-card .talk-ja'), q = j && j.cloneNode(true); if (q) q.querySelectorAll('rt').forEach((e) => e.remove());
        offer = { ja: q ? q.textContent.trim() : '', replies: [...document.querySelectorAll('.talk-card [data-choose]')].map((x) => x.dataset.go + ':' + x.textContent.trim()) }; }
      const reveal = t.stops.findIndex((s) => s.lines.some((l) => Array.isArray(l) && l[0] === 'ai' && /飼/.test(l[1])));
      return JSON.stringify(Object.assign(d, { party: party.length, join: t.join || null, errs, fades, bad: bad.slice(0, 6), meal, seats, eat: [k, t.stops[k] && t.stops[k].at, (t.stops[k] || {}).crowd, (t.stops[k] || {}).hero], reveal,
        kenji: t.stops.filter((s) => s.at === 'nekojima').map((s) => Boolean((s.cast || {}).kenji)), boats: t.stops.filter((s) => s.go === 'boat').map((s) => s.at),
        res: state.cruise.res.t9, asks: asks(t).length, pts: asks(t).map((a) => a.pt), offer })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 14 and r['join'] is None, r   # the thirteen and 高橋: no one new
    assert r['seen'] == titles(b, 8)[1:] and r['order'] == ['harbor', 'nekojima', 'harbor'], r   # over to the island, home again
    assert r['fades'] == ['⛵ 大家一起搭船去猫島', '⛵ 大家一起搭船去みなと漁港'] and r['boats'] == ['nekojima', 'harbor'], r   # by 健二's boat both ways
    assert r['kenji'] and all(r['kenji']) and 'kenji' in r['folk']['nekojima'] and 'kenji' in r['folk']['harbor'], r   # 健二 there for them
    assert r['bad'] == [], r   # on the island, everyone on its open ground (not in the sea, a thing or a cat)
    k, at, crowd, hero = r['eat']
    assert at == 'nekojima' and 0 <= r['reveal'] < k, r   # the bento on the island, after 愛 has said she wants a cat
    m = r['meal']
    assert m and m['n'] == 13 and m['sat'] == min(13, r['seats']) and '用餐' in m['bar'], m   # the island's seats taken, the rest standing
    cx, cy = hero[0] + (1 if crowd[0] > hero[0] else -1) * min(112, abs(crowd[0] - hero[0])), crowd[1]
    xs, ys = [p[0] for p in m['xy']], [p[1] for p in m['xy']]
    assert len(xs) == 13 - m['sat'] and min(xs) < cx < max(xs) and min(ys) < cy < max(ys), (cx, cy, m)   # the rest in a ring round the crowd's spot
    assert r['asks'] >= 20 and r['pts'].count('m9') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S
    assert r['offer'] and r['offer']['ja'] == 'ねこじま、いくか？' and r['offer']['replies'] == ['boat:はい、おねがいします。', 'later:いいえ、また こんど。'], r['offer']   # 健二's ferry from now on

def test_trip_ten_finds_michiyama_and_lunches_at_genzos_soba_shop(b):
    # spec §6, §2.4: t10「白鷺城の 道」at 16:00 — 道山 leads; by bus to 白鷺城, where he goes missing (lost: away from the group all its
    # talk) and is found (back with them as it ends); in next door to そば処しらさぎ for lunch although its hours (11–14) are over: 源三 there
    # behind his counter, the thirteen sat down; out to the castle again, home by bus; every reply right at once: grade S. t10 the last
    # trip written: the licence then says the next is being got ready (spec §1.3)
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + RIDES + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const at16 = async (place) => { TOWNEV.clock = { h: 16, day: new Date(2026, 10, 10) }; location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
      if (!trip('t10')) return JSON.stringify({ stuck: 'no t10 in TRIPS' }); fast(); CRUISE.skipTo('t10'); await at16('harbor');
      document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click(); await until(() => document.querySelector('.talk-card'));
      const party = people(), t = trip('t10'), quiet = () => !document.querySelector('.talk-card'), on = () => state.cruise.on || {};
      const li = t.stops.findIndex((s) => s.lost), ls = t.stops[li] || {}, si = t.stops.findIndex((s) => s.at === 'soba'), after = (i) => (t.stops[i + 1] || {}).id;
      const me = () => { const e = document.querySelector('#view .cr-michiyama'); return e && XY(e).map(Math.round); }, hx = (s) => s.hero[0] + Math.sign(s.crowd[0] - s.hero[0]) * Math.min(112, Math.abs(s.crowd[0] - s.hero[0]));
      let lost = null, found = null, shop = null;
      const look = async (p) => {
        if (!lost && p === 'castle' && on().stop === ls.id && !quiet()) lost = { me: me(), cx: hx(ls), who: (ls.lost || [])[0] };   // the stop he is lost at: its talk on
        if (!found && p === 'castle' && on().stop === after(li) && quiet()) found = { me: me(), cx: hx(ls) };   // its talk over: back with them
        if (!shop && p === 'soba' && on().stop === after(si) && quiet()) shop = { hour: TOWNEV.now(), genzo: !!y().querySelector('.npc-genzo'), sat: document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel').length,
          standing: [...document.querySelectorAll('#view .tourist')].filter((e) => !e.matches('.bench, .kneel')).map((e) => e.dataset.who) }; };
      const d = await tour(() => !!state.cruise.done.t10, look); await wait(300);
      const box = document.querySelector('.cr-result'); if (box) box.querySelector('.crr-ok').click(); await wait(200);
      return JSON.stringify(Object.assign(d, { party: party.length, join: t.join || null, errs, fades, lost, found, shop, li, si, last: TOWN.CRUISE.TRIPS[TOWN.CRUISE.TRIPS.length - 1].id,
        res: state.cruise.res.t10, asks: asks(t).length, pts: asks(t).map((a) => a.pt), card: CRUISE.card(), all: CRUISE.allWritten(), soba: t.stops[si] && { room: !!t.stops[si].room, seat: !!t.stops[si].seat, cast: Object.keys(t.stops[si].cast || {}) } })); })()"""))
    assert r.get('stuck') is None and r['errs'] == [], r
    assert r['party'] == 14 and r['join'] is None, r   # the thirteen and 高橋: no one new
    assert r['seen'] == titles(b, 9)[1:] and r['order'] == ['harbor', 'castle', 'soba', 'castle', 'harbor'], r   # by bus, in to lunch next door, out, home
    assert len(r['fades']) == 2 and all('公車' in f for f in r['fades']), r   # by bus there and back (the shop's door walked through)
    lost, found = r['lost'], r['found']
    assert 0 < r['li'] < r['si'] and lost and lost['who'] == 'michiyama' and abs(lost['me'][0] - lost['cx']) > 400, r   # 道山 far off all the talk, before lunch
    assert found and abs(found['me'][0] - found['cx']) < 160, r   # and back with them as it ends (a step or two about: they shuffle)
    assert r['soba'] == {'room': True, 'seat': True, 'cast': ['genzo']}, r['soba']
    s = r['shop']   # at 16:00, after his hours there: 源三 behind his counter all the same, the thirteen sat down, 高橋 standing by
    assert s and s['hour'] == 16 and s['genzo'] and s['sat'] == 13 and s['standing'] == ['takahashi'] and 'genzo' in r['folk']['soba'], s
    assert r['asks'] >= 20 and r['pts'].count('m10') > len(r['pts']) / 2, r
    assert r['res']['asks'] == r['asks'] and r['res']['first'] == r['asks'] and r['res']['grade'] == 5, r   # S
    assert r['last'] == 't10' and r['all'] and '準備中' in r['card'] and '再帶' not in r['card'], r['card']   # every trip written done: the next being got ready

def test_an_outdoor_meal_reached_by_following_seats_them_as_one_drawn_there(b):
    # 2026-11-23 (Task 1's open case; the review: in real motion): the group walked over next door (稲荷神社 → 奥社) to a meal out of
    # doors — they come in behind the hero by the tunnel they came through (not drawn at their places: that is reduced motion), walk
    # over and sit down on the place's seats (the 茶屋's 縁台), the rest standing round the crowd's spot, as a group drawn there
    # already does; five seconds at it after the talk
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), stop('sh', 'shrine', [300, 62], [180, 54]),
        stop('ok', 'oku', [330, 80], [460, 96], { eat: true, ask: 1 }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
      at('ok', 'shrine'); await go('shrine'); await until(() => document.querySelector('#view .cr-takahashi .ev-mark'));
      window.matchMedia = mm;   // real motion from here: the walk over, and in from the tunnel's mouth
      document.querySelector('#view .cr-takahashi .ev-mark').closest('.tourist').click();
      await until(() => y() && y().dataset.place === 'oku' && tourists().length === 9, 10000); const first = tourists().map((e) => Math.round(XY(e)[0]));
      await until(() => document.querySelector('.talk-card'), 30000);
      await drive(() => state.cruise.on.stop === 'bye', 30000); await wait(150);
      const bar = document.querySelector('.cruise-bar').textContent, mark = !!document.querySelector('#view .cr-takahashi .ev-mark');
      await until(() => !document.querySelector('#view .tourist.walk, #view .tourist.run'), 20000);
      const seats = PLACE_USE.oku.filter((t) => t.kind === 'sit').flatMap((t) => t.seats), sat = [...document.querySelectorAll('#view .tourist.bench')].map((e) => Math.round(XY(e)[0]));
      const ring = tourists().filter((e) => !e.matches('.bench, .cr-takahashi')).map(XY);
      return JSON.stringify({ place: y().dataset.place, on: state.cruise.on.place, first, seats, sat, ring, bar, mark, tunnel: OKU_TUNNEL }); })()"""))
    assert r['place'] == 'oku' and r['on'] == 'oku', r
    assert len(r['first']) == 9 and all(abs(x - r['tunnel']) <= 40 for x in r['first']), r   # 高橋 and the eight in by the tunnel's mouth
    assert len(r['seats']) >= 2 and sorted(r['sat']) == sorted(r['seats']), r   # walked over and sat down, one to a seat
    cx, cy = 442, 96   # the crowd's spot (112 from the hero at most)
    xs, ys = [p[0] for p in r['ring']], [p[1] for p in r['ring']]
    assert len(r['ring']) == 8 - len(r['sat']) and min(xs) < cx < max(xs) and min(ys) < cy < max(ys), r   # the rest stand round it
    assert '用餐' in r['bar'] and not r['mark'], r   # at it five seconds

def test_walking_in_to_a_meal_out_of_doors_one_sits_down_on_reaching_his_seat(b):
    # 2026-11-23 (the review): the walk in's own seating, in real motion — out of みなと寿司 onto the harbour for a meal there, the one
    # whose seat is the bollard by the shop's door gets there first and sits down at once, before the stop begins (the moment its
    # townsperson is brought out: bringOut), while the others still walk over
    # (the harbour first seen with this stop: come back to a place, they stand as at the last stop done there — rest)
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ T1.stops = [stop('su', 'sushi', [6.4, 9.4], [8.4, 9.6], { room: true }),
        stop('sea', 'harbor', [120, 70], [200, 80], { eat: true, cast: { tome: [60, 116] } }), stop('bye', 'harbor', [180, 56], [40, 40], { bye: true })];
      at('sea', 'sushi'); await go('sushi'); await until(() => document.querySelector('#view .cr-takahashi .ev-mark'));
      let begun = null; const mo = new MutationObserver(() => { if (!begun && y() && y().dataset.place === 'harbor' && y().querySelector('.cr-extra.npc-tome')) begun = [...document.querySelectorAll('#view .tourist.bench')].map((e) => [e.dataset.who, Math.round(XY(e)[0])]); });
      mo.observe(document.getElementById('view'), { childList: true, subtree: true });
      window.matchMedia = mm;   // real motion from here
      document.querySelector('#view .cr-takahashi .ev-mark').closest('.tourist').click();
      await until(() => y() && y().dataset.place === 'harbor' && tourists().length === 9, 10000); const first = tourists().map((e) => Math.round(XY(e)[0]));
      await until(() => begun, 15000); mo.disconnect();
      const seats = PLACE_USE.harbor.filter((t) => t.kind === 'sit').flatMap((t) => t.seats);
      return JSON.stringify({ first, begun, seats, door: (SUSHI.DOOR[0] + SUSHI.DOOR[1]) / 2 - 600 }); })()"""))
    assert len(r['first']) == 9 and all(abs(x - r['door']) <= 40 for x in r['first']), r   # in behind the hero by the shop's door
    near = min(r['seats'], key=lambda x: abs(x - r['door']))   # the bollard by the door (the other is far along the quay)
    assert r['begun'] is not None and [x for _, x in r['begun']] == [near], r   # sat on it as he got there, before the stop began; no one else yet

def test_an_outdoor_meal_with_nowhere_to_sit_stands_them_all_round(b):
    # 2026-11-23 (Task 1's open case): a meal out of doors where the place has no seats (the beach: no bench) — all of them stand
    # round in the ring, the five seconds and the words at a meal as anywhere, and on to the end of the trip
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), stop('pic', 'beach', [-200, 60], [-320, 70], { eat: true, ask: 1 }), stop('bye', 'harbor', [180, 56], [40, 40], { bye: true })];
      at('pic', 'beach'); await go('beach'); await drive(() => state.cruise.on.stop === 'bye', 30000); await wait(150);
      const seats = (PLACE_USE.beach || []).filter((t) => t.kind === 'sit').length, sat = document.querySelectorAll('#view .tourist.bench').length, ring = tourists().filter((e) => !e.matches('.cr-takahashi')).map(XY);
      const bar = document.querySelector('.cruise-bar').textContent, realS = speakAs, heard = []; speakAs = (w, l) => { heard.push([w, l]); return Promise.resolve(); };
      document.querySelector('#view .tourist.cr-umeko').click(); await wait(50); speakAs = realS;
      const word = (heard[0] || [])[1], eat = (TOWN.CRUISE.EAT.umeko || []).map((l) => l[1]);
      fast(); await drive(() => !!state.cruise.done.t1, 40000);
      return JSON.stringify({ seats, sat, ring, bar, word, eat, done: !!state.cruise.done.t1, errs }); })()"""))
    assert r['seats'] == 0 and r['sat'] == 0, r   # nowhere to sit, no one sat
    cx, cy = -312, 70   # the crowd's spot (112 from the hero at most)
    xs, ys = [p[0] for p in r['ring']], [p[1] for p in r['ring']]
    assert len(r['ring']) == 8 and min(xs) < cx < max(xs) and min(ys) < cy < max(ys), r   # all eight round it
    assert '用餐' in r['bar'] and r['word'] in r['eat'], r   # at it five seconds, a word for the meal
    assert r['done'] and r['errs'] == [], r   # on to the end all the same

def test_a_word_about_the_chayas_food_is_never_said_at_the_sushi_bar_nor_the_other_way(b):
    # 2026-11-23 (ruling 5): words at a meal about a dish carry where it is eaten — at 奥社's 茶屋 (いなり寿司, きつねうどん, 甘酒) and
    # at みなと寿司 (the sushi) — tapped at the one, never the other's
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ T1.u = 'm6'; TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) };   // t1's eight, their words up to m6
      const tag = (w, l) => { const L = (TOWN.CRUISE.EAT[w] || []).find((x) => x[1] === l); return L && L[3] ? [].concat(L[3].at) : null; };
      const heard = async (place, mid) => { T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), mid, stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
        at(mid.id, place); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); await drive(() => state.cruise.on.stop === 'bye', 30000); await wait(100);
        const realS = speakAs, out = []; speakAs = (w, l) => { out.push([w, l]); return Promise.resolve(); };
        for (let n = 0; n < 30; n++) for (const id of ['yuta', 'kaneda', 'rina', 'umeko', 'ken']) { const e = document.querySelector(`#view .cr-${id}`); if (e) { e.click(); await wait(5); } }
        speakAs = realS; return out.map(([w, l]) => tag(w, l)).filter(Boolean); };
      const oku = await heard('oku', stop('ok', 'oku', [330, 80], [460, 96], { eat: true })), sushi = await heard('sushi', stop('su', 'sushi', [9.4, 9.2], [11.2, 9.6], { room: true, seat: true }));
      const all = Object.values(TOWN.CRUISE.EAT).flat().filter((l) => l[3]).map((l) => [].concat(l[3].at));
      return JSON.stringify({ oku, sushi, tagged: { oku: all.filter((a) => a.includes('oku')).length, sushi: all.filter((a) => a.includes('sushi')).length } }); })()"""))
    assert r['tagged']['oku'] >= 4 and r['tagged']['sushi'] >= 4, r['tagged']   # the 茶屋's dishes and the sushi have their words
    assert r['oku'] and all('oku' in a for a in r['oku']), r['oku']   # at the 茶屋: its own come up, never the sushi's
    assert r['sushi'] and all('sushi' in a for a in r['sushi']), r['sushi']   # at the counter: the sushi's, never the 茶屋's

def test_the_tour_opens_the_chaya_for_its_meal_whatever_the_hour(b):
    # 2026-11-23 (t5): 奥社's 茶屋 keeps 9:00–17:00; the tour's meal there at 20:00 finds it open (its おかみ, its menu) as the town's
    # shops are for the group (CRUISE.opens) — on one's own at that hour it is shut
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ const look = async () => { TOWNEV.clock = { h: 20, day: new Date(2026, 10, 10) }; location.hash = '#/oku'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
        return { btn: !!y().querySelector('.use-btn[data-use="chaya"]'), noren: /茶屋<\\/text>/.test(y().querySelector('.oku-land').innerHTML) }; };
      const alone = await look();
      T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), stop('ok', 'oku', [330, 80], [460, 96], { eat: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })];
      at('ok', 'oku'); const tour = await look();
      return JSON.stringify({ alone, tour }); })()"""))
    assert r['alone'] == {'btn': False, 'noren': False}, r   # 20:00: shut
    assert r['tour'] == {'btn': True, 'noren': True}, r   # open for the group's meal

def test_townsfolk_on_a_trip_speak_in_their_own_voices_and_are_made_for_the_generator(b):
    # 2026-11-23 (ruling): the 朝市's keepers (TOWN.YATAI), 奥社's おかみ and 源さん speak on t5 and t6 — each line in that speaker's own
    # voice (CAST_VOICE), listed for the generator (talkLines: the cruise's lines, whose they are) and so made as a clip in that voice
    r = json.loads(ev(b, """(() => { const listed = talkLines(), keep = new Set(['chaya', 'sakanaya', 'himonoya', 'hamayaki', 'gen', 'chihaya']);
      const lines = TOWN.CRUISE.TRIPS.filter((t) => ['t5', 't6'].includes(t.id)).flatMap((t) => t.stops.flatMap((s) => s.lines)).filter((l) => Array.isArray(l) && keep.has(l[0]));
      return JSON.stringify({ who: [...new Set(lines.map((l) => l[0]))].sort(), voiceless: lines.filter((l) => !CAST_VOICE[l[0]]).map((l) => l[0]),
        unlisted: lines.filter((l) => !listed.some(([w, ja]) => w === l[0] && ja === l[1])).map((l) => l.slice(0, 2)) }); })()"""))
    assert r['who'] == sorted(['chaya', 'sakanaya', 'himonoya', 'hamayaki', 'gen', 'chihaya']), r
    assert r['voiceless'] == [] and r['unlisted'] == [], r

def test_market_shopper_keeps_clear_of_kenji_by_his_net(b):
    # 2026-11-23 (the review of the 朝市): 10:00–21:00 健二 stands by his net at the harbour's left (to 14:00 until 2026-12-03, ruling R1);
    # the 朝市 standing then (a t6 stop at the harbour at noon) puts its fish stall's end shopper between the fish and the dried fish
    # instead (ICHIBA.SPARE), clear of him and his stroll; before he comes, all three where they stand (ICHIBA.SHOPPERS)
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ state.town.seen.kenji = 1; saveState();
      T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40], { market: true }), stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })]; at('hi', 'harbor');
      const look = async (h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
        return { kenji: !!y().querySelector('.npc-kenji'), xs: [...y().querySelectorAll('.ic-shopper')].map((e) => XY(e)[0]) }; };
      const net = TOWN.SPOTS.harbor.net;
      return JSON.stringify({ noon: await look(12), eight: await look(8), at: ICHIBA.SHOPPERS.map((q) => q[0]), spare: ICHIBA.SPARE[0], net: [net.X, (net.roam || [70])[0]] }); })()"""))
    [kx, roam], at = r['net'], r['at']
    assert r['noon']['kenji'] and r['noon']['xs'] == [r['spare']] + at[1:], r   # 健二 at his net; the first shopper moved, three still
    assert all(abs(x - kx) >= 40 + roam for x in r['noon']['xs']), r   # none within his reach: 40 px and his stroll
    assert not r['eight']['kenji'] and r['eight']['xs'] == at, r   # before he comes: all three where they stand

def test_each_trip_keeps_to_its_units_grammar(b):
    # 2026-11-23 (the review): a trip says nothing a later unit teaches — no 見える／聞こえる, 〜なくなる, 〜ようになる (m7) from t3 on, and t5 (m5) none of m6's
    # 前に・後で、から・ので、とき・ながら、〜たり
    r = json.loads(ev(b, """(() => { const text = (t) => t.stops.flatMap((s) => s.lines.flatMap((l) => (Array.isArray(l) ? [l[1]] : l.opts.map((o) => o[0]))).concat((s.after || []).map((a) => a[1]))).map((s) => s.replace(/\\{([^|}]+)\\|[^}]+\\}/g, '$1'));
      const trips = TOWN.CRUISE.TRIPS, t5 = trips.find((t) => t.id === 't5');
      const m7 = trips.filter((t) => ['t3', 't4', 't5', 't6'].includes(t.id)).flatMap((t) => text(t).filter((s) => /見え|聞こえ|なく ?な[りるっ]|よう ?に ?な[りるっ]/.test(s)).map((s) => [t.id, s]));
      const m6 = t5 ? text(t5).filter((s) => /前に|後で|ので|ながら|とき|[たっだ]り[、 ]|から[、。！？ね]|からです/.test(s)) : ['no t5'];
      // 2026-12-01 (t7, t8; spec §1.5): a reply has nothing a later unit teaches — t7 (m7) none of m8's てある・ておく (voiced 〜で
      // too, and 〜とく) on, t8 (m8) none of m9's 〜ようと思う・つもり・予定 or a plain 意向形 on — and what is said runs at most two units
      // ahead: neither has m11's 〜てあげる・〜てくれる・〜てもらう, m12's みたい・ようだ, m19's quotative 〜って, m28's こそ or m30's
      // しか〜ない, nor t7 m10's 〜たら・〜ば・〜なら (fix round 1: the m19, m28 and m30 patterns, the voiced て, the plain 意向形; fix round 2:
      // 意向形 after a kanji stem + おう, an i-row 一段 or a kana stem (がんばろう), 〜って after any plain form's last kana). Its
      // teeth: lines that must be caught (ミヨコ's old 「…なるって…」 among them) and look-alikes that must not. t9 (m9) and t10 (m10)
      // too, 2026-12-01 (Task 7): m19's 〜って after a kanji's own kana, る・た・だ, ない or いい only — a kana 五段 te-form (いって！
      // つくって！) no longer looks like it; m10's ば leaves 〜なければ (m5's) be; a plain 意向形 before か・ね・よ (行こうか) is caught.
      // Fix round 1 (task-7-findings): m19 takes an adjective too (寒いって, おいしいって, 行きたいって: the reviewer's pattern, ruling R18);
      // m10's ば leaves only 〜なければ なりません／ならない／いけません be (急がなければ、 is m10's own negative ば); m29's 〜という意味.
      // Known look-alikes no trip has: a kanji + こう／そう before か・ね・よ (向こうね, 高そうね: m12's そう) reads as m9 — telling them from 行こうね
      // would take a list of words. The final fix wave (2026-12-01): m10's ば leaves t5's wrong 〜なければ ありません be too (m5's, malformed); m12's
      // みたい leaves a む-verb's stem + たい be (住みたい, 読みたい, 飲みたい, 休みたい, 頼みたい: "want to", by the course's kanji — a noun ending in
      // one, 連休みたい, would be missed; a kana stem, やすみたい, still reads as m12)
      const plain = (s) => s.replace(/\\{([^|}]+)\\|[^}]+\\}/g, '$1'), replies = (t) => t.stops.flatMap((s) => s.lines.filter((l) => !Array.isArray(l)).flatMap((l) => l.opts.map((o) => plain(o[0]))));
      const LATE = { m8: /[てで] ?あ[るりっ]|[てで] ?お[くき]|[てで] ?おい[たてで]|[っん][とど][くきいけ]/,
        m9: /うと ?思|つもり|予定|(?:[\u4e00-\u9fff](?:[こごそぞとどのぼもろ]う|おう)|[いきぎしじちにひびみりえけげせぜてでねべめれ]よう|[\u4e00-\u9fff]よう|[ぁ-ん][ろぼごぞ]う)(?=[！。？、… かねよ]|$)/,
        m10: /たら[、 ！？。…]|(?:[えけげせてねべめ]|れ)ば(?! ?(?:な[らりる]|いけ|あり))[、 ！？。…]|(?<!よう)なら[、 ！？。…]/, m11: /[てで] ?(あげ|くれ|もら)/, m12: /(?<![住読飲休頼])みたい|ようだ|ようです/,
        m19: /(?:[\u4e00-\u9fff][うくぐすつぬぶむるい]|[るただ]|ない|いい|しい|たい)って(?:[…。、！？]| ?[言聞思])/, m28: /(?<!よう)こそ/, m29: /と ?いう ?意味/, m30: /しか[^、。！？]*(?:ない|ません|なかっ)/ };
      const caught = [['m19', '…{言|い}ったでしょう。{今日|きょう}、だれかが {泳|およ}げるように なるって…'], ['m19', 'いいって {言|い}いました'], ['m19', '{行|い}くって {言|い}いました'], ['m19', '{泳|およ}ぐって。'],
        ['m19', '{行|い}かないって。'], ['m28', '{今度|こんど}こそ {泳|およ}ぎます！'], ['m30', 'ゆうたくんしか {食|た}べられません。'], ['m8', 'もう {読|よ}んで あります'], ['m8', 'ここに {並|なら}んで おいて ください'],
        ['m9', 'いっしょに {泳|およ}ごう！'], ['m9', 'みんなで {食|た}べよう。'], ['m9', '{手伝|てつだ}おう！'], ['m9', 'また {会|あ}おう。'], ['m9', '{歌|うた}おう！'], ['m9', 'ここで {降|お}りよう！'], ['m9', '{早|はや}く {起|お}きよう！'], ['m9', 'がんばろう！'],
        ['m9', 'いっしょに {行|い}こうね。'], ['m9', 'そろそろ {帰|かえ}ろうか。'], ['m9', 'みんなで {食|た}べようよ！'],
        ['m10', '{高|たか}ければ、{買|か}いません。'], ['m10', 'まっすぐ {行|い}けば、{着|つ}きます。'], ['m10', '{雨|あめ}が {降|ふ}ったら、{行|い}きません。'], ['m10', 'そばなら、この {店|みせ}です。'],
        ['m10', '{急|いそ}がなければ、{間|ま}に{合|あ}いません。'], ['m10', '{少|すく}なければ、{買|か}います。'], ['m19', '{寒|さむ}いって。'], ['m19', 'おいしいって！'], ['m19', '{行|い}きたいって {言|い}いました'],
        ['m29', '「{急|いそ}がば {回|まわ}れ」は、ゆっくり {行|い}けと いう {意味|いみ}です。'], ['m12', '{迷路|めいろ|迷宮}みたいです…'], ['m12', 'ゆめみたい！']];
      const clean = ['ようこそ。', '{泳|およ}げるように なって いますよ！', 'さようなら！', 'ありがとう！', 'そう！', 'どう？', 'ほんとう？', '{行|い}って ください', 'しかし、{行|い}きません', '{待|ま}って！',
        'がんばって！', 'わかって います', '{行|い}きましょう！', 'おはよう！', 'さいこう！', 'きのう', 'でしょう？',
        'いって！', 'はいって！', 'つくって！', 'おくって！', 'ねむって。', '{行|い}かなければ なりません。', 'ありがとうね！', 'そうか。', 'ほんとうよ！',
        'まいって！', 'かって。', '{行|い}かなければ いけません。', '{食|た}べなければ ならない。', '{意味|いみ}が わかりません。',
        'しなければ ありません。', 'ここに {住|す}みたい！', '{読|よ}みたい {本|ほん}', '{見|み}たい！'];
      const teeth = { missed: caught.filter(([m, x]) => !LATE[m].test(plain(x))).map(([, x]) => x), false: clean.filter((x) => Object.values(LATE).some((re) => re.test(plain(x)))) };
      const past = (u, k) => Object.keys(LATE).filter((m) => TOWNEV.unitIdx(m) > TOWNEV.unitIdx(u) + k), new7 = trips.filter((t) => ['t7', 't8', 't9', 't10'].includes(t.id));
      const late = new7.flatMap((t) => [...past(t.u, 0).flatMap((m) => replies(t).filter((s) => LATE[m].test(s)).map((s) => [t.id, m, 'reply', s])),
        ...past(t.u, 2).flatMap((m) => text(t).filter((s) => LATE[m].test(s)).map((s) => [t.id, m, s]))]);
      return JSON.stringify({ m7, m6, late, teeth, have: new7.map((t) => t.id) }); })()"""))
    assert r['m7'] == [] and r['m6'] == [], r
    assert r['teeth'] == {'missed': [], 'false': []}, r['teeth']   # each pattern catches its own, none a look-alike
    assert r['have'] == ['t7', 't8', 't9', 't10'] and r['late'] == [], r

# ---- the final fix round (2026-11-25, task-8c: the cruise plan's parked list, by its ruling 4) ----
# parked 11 (Task 1): the group following the hero into a room for a meal sits down as it walks in (mount), before the stop's townsfolk
# are brought out to their spots (run's bringOut) — safe while no indoor meal stop has its townsfolk stand on a seat of its room: pinned
# here for every trip (within 14 px: the room's rule for a seat taken, seats())
def test_no_indoor_meal_stops_townsfolk_stand_on_a_seat(b):
    r = json.loads(ev(b, """(() => { const bad = [], n = [0, 0];
      TOWN.CRUISE.TRIPS.forEach((t) => t.stops.forEach((s) => { if (!s.seat || !s.room || !s.cast) return; n[0]++;
        const seats = (PLACE_USE[s.at] || []).filter((q) => q.kind === 'seat').flatMap((q) => q.seats);
        Object.entries(s.cast).forEach(([id, q]) => { n[1]++; const [X, Y] = isoXY(q[0], q[1]);
          seats.forEach((st) => { const [sx, sy] = isoXY(st[0], st[1], st[2]); if (Math.hypot(sx - X, sy - Y) <= 14) bad.push(`${t.id}.${s.id}:${id}@${st.join()}`); }); }); }));
      return JSON.stringify({ n, bad }); })()"""))
    assert r['n'] == [8, 8] and r['bad'] == [], r   # 8: t10's そば処しらさぎ (2026-12-01), 源三 at his kitchen spot

# parked 12 (Task 1): at a meal out of doors those standing round in the ring shuffle a step now and then — about their own place in it,
# never wandering off a step at a time (the jostle pulls them back): on the beach (nowhere to sit: all eight round), a hundred shuffles
def test_at_a_meal_out_of_doors_the_ring_holds_together(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ T1.stops = [stop('hi', 'harbor', [180, 56], [40, 40]), stop('pic', 'beach', [-200, 60], [-320, 70], { eat: true, ask: 1 }), stop('bye', 'harbor', [180, 56], [40, 40], { bye: true })];
      at('pic', 'beach'); await go('beach'); await drive(() => state.cruise.on.stop === 'bye', 30000); await wait(150);
      const ring = () => tourists().filter((e) => !e.matches('.cr-takahashi')), at0 = Object.fromEntries(ring().map((e) => [e.dataset.who, XY(e)]));
      window.matchMedia = mm; fast();   // real motion; the tour's waits — its shuffles among them — a twentieth: many in a few seconds
      let fx = 0, fy = 0, moved = 0; const t0 = Date.now();
      while (Date.now() - t0 < 12000) { ring().forEach((e) => { const [x, y0] = XY(e), [a, c] = at0[e.dataset.who], dx = Math.abs(x - a), dy = Math.abs(y0 - c); if (dx + dy > 2) moved++; fx = Math.max(fx, dx); fy = Math.max(fy, dy); }); await wait(80); }
      return JSON.stringify({ n: ring().length, moved: moved > 20, fx: Math.round(fx), fy: Math.round(fy) }); })()"""))
    assert r['n'] == 8 and r['moved'] and r['fx'] <= 20 and r['fy'] <= 9, r

# parked 14 (Task 3): the group's train berthed while the timetable's own is still gliding in at its track — its doors open once it has
# stopped (its glide over), never while it still moves (the flat 3 s it waited opened them mid-glide on a late berth)
def test_a_train_berthed_while_it_comes_in_opens_its_doors_once_it_has_stopped(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ window.matchMedia = mm; TOWNEV.clock = { h: 10, day: new Date(2026, 10, 10) }; PLATFORM.speed = 4;   // real motion: the trains glide
      location.hash = '#/platform'; document.getElementById('view').innerHTML = ''; route(); await wait(300); const pf = y();
      for (let i = 0; i < 1500 && !(PLATFORM.now() && PLATFORM.now().track === 2 && PLATFORM.now().phase === 'in'); i++) await wait(20);   // the timetable's 二番線 train on its way in
      const g = pf.querySelector('.pf-train[data-track="2"]'), moving = () => g.getAnimations().some((a) => a.transitionProperty === 'transform' && a.playState === 'running');
      await wait(150); const was = moving(); PLATFORM.berth(pf, 'minatoko');
      for (let i = 0; i < 600 && !g.classList.contains('open'); i++) await wait(5);
      const out = { was, open: g.classList.contains('open'), still: moving() }; PLATFORM.speed = 1; return JSON.stringify(out); })()"""))
    assert r == {'was': True, 'open': True, 'still': False}, r

# parked 16 (Task 4): 源さん behind his counter is tapped, not the menu's tags hung over him — of 25 points over him none takes the tags'
# tap, at 390×844 and 1280×800
def test_the_menu_tags_take_no_tap_over_gensan(b):
    out = {}
    for w, h in ((390, 844), (1280, 800)):
        out[w] = json.loads(b.run([("metrics", (w, h)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + """ TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) };
          location.hash = '#/sushi'; document.getElementById('view').innerHTML = ''; route(); await wait(500);
          const g = document.querySelector('#view .npc[data-npc="gen"]'), r = g.getBoundingClientRect(), hits = { menu: 0, gen: 0, other: 0 };
          for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { const e = document.elementFromPoint(r.left + r.width * (i + 0.5) / 5, r.top + r.height * (j + 0.5) / 5);
            if (e && e.closest('[data-use="menu"], [data-use="fuda"]')) hits.menu++; else if (e && e.closest('[data-npc="gen"]')) hits.gen++; else hits.other++; }
          return JSON.stringify(Object.assign(hits, { rect: [r.left, r.top, r.width, r.height].map(Math.round), inView: r.right > 0 && r.left < innerWidth })); })()""")])[-1])
    assert all(x['menu'] == 0 and x['inView'] and x['gen'] >= 17 for x in out.values()), out

# 2026-11-25 (the review of 2bd06dd, Critical 1): a passenger sat down in a room faces as the seat says, as the town's people do —
# the 居酒屋's stools their backs to us ('bench back turn'), its low table's cushions turned to the room's left ('kneel turn flip'):
# each seated passenger's back, turn and flip exactly the seat's (a comment had swallowed them: every one kept the facing of the walk)
def test_seated_in_a_room_each_faces_as_the_seat_says(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const t = TOWN.CRUISE.TRIPS.find((x) => x.id === 't2'), k = t.stops.findIndex((s) => s.id === 'yakitori');   // 開動: sat down
      state.cruise.on = { trip: 't2', step: k, stop: 'yakitori', place: 'izakaya', score: {} }; saveState(); await go('izakaya'); await wait(500);
      const seats = (PLACE_USE.izakaya || []).filter((q) => q.kind === 'seat').flatMap((q) => q.seats);
      const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };
      const sat = [...document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel')].map((e) => { const [X, Y] = XY(e);
        const q = seats.find((s) => { const [sx, sy] = isoXY(s[0], s[1], s[2]); return Math.hypot(sx - X, sy - Y) < 1.5; });
        return { who: e.dataset.who, how: q ? q[3] : null, has: ['back', 'turn', 'flip'].filter((c) => e.classList.contains(c)) }; });
      return JSON.stringify({ place: y() && y().dataset.place, sat }); })()"""))
    sat = r['sat']
    assert r['place'] == 'izakaya' and len(sat) >= 4 and all(x['how'] for x in sat), r   # each on one of the room's seats
    assert [x for x in sat if x['has'] != [c for c in ('back', 'turn', 'flip') if c in x['how'].split()]] == [], r   # each facing as its seat says
    hows = ' '.join(x['how'] for x in sat).split()
    assert 'back' in hows and 'turn' in hows and 'flip' in hows, r   # a stool and a cushion both taken: each kind checked

# a finger on 高橋's 「！」 (2026-11-30, the user from the phone: on trip 3 「按下一步很多會點不太到導遊頭上的驚嘆號」): the mark let a
# tap through to whatever was behind it — the lawn (the hero walked there), a thing, the bus stop, or over it at t4's 大通り the
# らいらいけん sign (way-edge, 9000) — and 0–5% of it reached him. Now on it or about it is his (markHost). A trusted tap (the
# browser's own hit-testing, as a finger's; not the button's own .click()) at each stop, on a different part of it each time — its
# top (never his before), its sides, just outside it, its middle: him and only him (every action the page has watched), the tour on
MARK_TAP = """window.__acts = []; window.__bar = ''; window.__k = 0; Object.assign(window, { __wait: wait, __right: right, __y: y });
  Object.keys(ACTIONS).forEach((k) => { const f = ACTIONS[k]; ACTIONS[k] = (el, e) => { const r = f(el, e); window.__acts.push(k + ':' + (el.dataset.who || el.dataset.to || el.dataset.use || el.dataset.npc || ''));
    window.__bar = (document.querySelector('.cruise-bar .cb-busy') || {}).textContent || ''; return r; }; });"""
MARK_STEP = """(async () => { const t0 = Date.now(), at = (m) => { const r = m.getBoundingClientRect(), R = r.width / 2, k = window.__k++ % 8;
    const d = [[0, -.6 * R], [-.6 * R, -.3 * R], [.6 * R, -.3 * R], [0, -(R + 5)], [-(R + 5), 0], [0, 0], [.5 * R, .5 * R], [0, -.9 * R]][k];
    return [Math.round(r.left + R + d[0]), Math.round(r.top + r.height / 2 + d[1])]; };
  while (!state.cruise.done['TRIP'] && Date.now() - t0 < 90000) {
    const card = document.querySelector('.talk-card');
    if (card) { if (card.classList.contains('asking')) { const o = __right(card); if (!o) break; o.click(); } else document.querySelector('.talk').click(); await __wait(15); continue; }
    if (document.querySelector('#view .cr-takahashi .ev-mark')) { await __wait(250); const m = document.querySelector('#view .cr-takahashi .ev-mark'); if (!m) continue;
      window.__pt = at(m); window.__acts = []; window.__bar = '';
      return JSON.stringify({ stop: state.cruise.on.stop, place: __y().dataset.place, d: Math.round(m.getBoundingClientRect().width), pt: window.__pt }); }
    await __wait(60); }
  window.__pt = null; return 'null'; })()"""
MARK_WENT = """(async () => { if (!window.__pt) return 'null'; const t0 = Date.now(); while (!window.__acts.length && Date.now() - t0 < 1500) await __wait(20);
  return JSON.stringify({ acts: window.__acts, bar: window.__bar }); })()"""

def test_a_finger_anywhere_on_takahashis_mark_takes_the_tour_on(b):
    for w, h, trip in ((430, 932, 't3'), (360, 640, 't3'), (430, 932, 't4')):   # the user's phone, a small one; t4: the sign over him in 大通り
        steps = [("metrics", (w, h, True)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + RIGHT + MARK_TAP + f" fast(); CRUISE.skipTo('{trip}'); await call(); return 1; }})()")]
        for _ in range(8): steps += [("eval", MARK_STEP.replace("TRIP", trip)), ("tap", "window.__pt"), ("eval", MARK_WENT)]
        out = b.run(steps + [("eval", f"JSON.stringify({{ done: !!state.cruise.done.{trip}, marks: TOWN.CRUISE.TRIPS.find((t) => t.id === '{trip}').stops.length - 1 }})")], timeout=120)
        taps = [(json.loads(s), json.loads(c)) for s, c in zip(out[1:-1:2], out[2:-1:2]) if json.loads(s)]
        end = json.loads(out[-1])
        assert end['done'] and len(taps) == end['marks'] == 6, (w, h, trip, end, taps)   # each stop after the first (that one begins by itself) on by a tap on the mark
        bad = [(s, c) for s, c in taps if c['acts'] != ['cruise-who:takahashi'] or c['bar'] != '導覽中…']
        assert bad == [], (w, h, trip, bad)   # on its top, its sides, just outside it: 高橋, and the tour under way at once

# 高橋 well in sight for his 「！」 (2026-12-01, the user: on the phone the 「！」 was at a side of the screen at most stops, 25–36 px
# in, and off it after t1's 公車站 — frameAll's framing of them all): it comes up with him in the screen's middle half, the camera
# over to him first where it must go (inSight), and stays put once up. Every stop of every trip, on the user's phone and a small
# one; where the camera can go no further (a street seen down its length, 大通り: none to move; a wide screen's world little wider
# than it) the 「！」 and the ring round it wholly in the scene. A talk is closed only once the hero is still and the camera's look
# over them all as it began (frameAll's 0.35 s glide) is done, as a person reading it would find them (the far path in from the
# beach is long over by then). x, w: the 「！」 across the scene, and the scene's width (not the window's: a wide one has the menu)
SIGHT = """const still = () => !document.querySelector('#view .yhero.walk, #view .yhero.run, #view .yhero.out, #view .yworld.glide'), rows = [], t0 = Date.now();
  if (!trip('TRIP')) return JSON.stringify({ stuck: 'no TRIP among the trips' }); fast(); CRUISE.skipTo('TRIP'); await call();
  while (!state.cruise.done.TRIP && Date.now() - t0 < 150000) {
    const card = document.querySelector('.talk-card');
    if (card) { await until(still, 4000); if (card.classList.contains('asking')) { const o = right(card); if (!o) break; o.click(); } else document.querySelector('.talk').click(); await wait(15); continue; }
    const m = document.querySelector('#view .cr-takahashi .ev-mark');
    if (m) { const sky = y().querySelector('.sky').getBoundingClientRect(), at = () => { const r = m.getBoundingClientRect(); return r.left + r.width / 2 - sky.left; }, x = at(); await wait(300);
      rows.push({ stop: state.cruise.on.stop, place: y().dataset.place, x: Math.round(x), moved: Math.round(at() - x), w: Math.round(sky.width), cam: Math.abs(ycam.x) < yCamMax() - 0.5 });
      m.closest('.tourist').click(); await wait(40); continue; }
    await wait(30); }
  return JSON.stringify({ done: !!state.cruise.done.TRIP, marks: trip('TRIP').stops.length - 1, rows });"""

def test_takahashis_mark_comes_up_with_him_well_in_sight(b):
    for w, h in ((430, 932), (360, 640)):   # the user's phone, a small one
        for trip in ('t1', 't2', 't3', 't4', 't5', 't6', 't7', 't8', 't9', 't10'):   # t7–t10 too (2026-12-01, ruling R13)
            r = json.loads(b.run([("metrics", (w, h, True)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + RIGHT + SIGHT.replace("TRIP", trip) + " })()")], timeout=200)[-1])
            assert r.get('done') and len(r['rows']) == r['marks'], (w, h, trip, r)   # every stop after the first (that one begins by itself) on by its 「！」
            off = [x for x in r['rows'] if not (x['w'] / 4 - 1 <= x['x'] <= 3 * x['w'] / 4 + 1 if x['cam'] else 24 <= x['x'] <= x['w'] - 24)]
            assert off == [], (w, h, trip, off)   # in the middle half (the camera at an end, or none to move: whole in the scene)
            assert sum(not x['cam'] for x in r['rows']) <= 1, (w, h, trip, r['rows'])   # that only where there is no camera (t4's 大通り)
            slid = [x for x in r['rows'] if abs(x['moved']) > 1]
            assert slid == [], (w, h, trip, slid)   # up where it stays: the camera got there first

# the camera's way over to him (real motion: t1's 公車站, after its talk 高橋 off the screen on a phone): a glide, slow in and slow
# out over a few frames, not a jump; the 「！」 and the bar's words for it up only as it gets there, within a second or so, and
# nothing moving after; the 「！」 in the screen's middle half
GLIDE = """(async () => { """ + FRESH + TRY + RIGHT + """ fast(); at('bus', 'street'); await go('street'); await until(() => document.querySelector('#view .cr-takahashi .ev-mark'), 5000);
  document.querySelector('#view .cr-takahashi').click(); await until(() => document.querySelector('.talk-card'), 8000);
  window.matchMedia = mm; let t0 = 0;
  while (document.querySelector('.talk-card')) { const card = document.querySelector('.talk-card'); t0 = performance.now();
    if (card.classList.contains('asking')) right(card).click(); else document.querySelector('.talk').click(); await wait(40); }
  const fr = [], busy = () => (document.querySelector('.cruise-bar .cb-busy') || {}).textContent || '', mark = () => document.querySelector('#view .cr-takahashi .ev-mark');
  let up = 0; while (performance.now() - t0 < 3000 && (!up || fr.length < up + 8)) { await new Promise(requestAnimationFrame); const m = mark();
    fr.push({ t: Math.round(performance.now() - t0), cam: +ycam.x.toFixed(2), m: !!m, busy: busy() }); if (m && !up) up = fr.length; }
  const m = mark(), r = m && m.getBoundingClientRect();
  return JSON.stringify({ fr, up, x: r ? Math.round(r.left + r.width / 2) : null, vw: innerWidth, stop: state.cruise.on.stop }); })()"""

def test_the_camera_glides_over_to_takahashi_and_then_his_mark_comes_up(b):
    r = json.loads(b.run([("metrics", (430, 932, True)), ("nav", URL), ("wait", READY), ("eval", GLIDE)], timeout=90)[-1])
    fr, up = r['fr'], r['up']
    assert r['stop'] == 'bye' and up, r   # the 公車站's talk over, the 「！」 up for the last stop
    before, after = fr[:up - 1], fr[up - 1:]
    cams = [f['cam'] for f in before]
    moves = [b2 - a for a, b2 in zip(cams, cams[1:]) if abs(b2 - a) > 0.01]
    assert len(moves) >= 5 and (all(d > 0 for d in moves) or all(d < 0 for d in moves)), fr   # a glide one way over frames, not a jump
    assert all(f['busy'] != '點高橋頭上的「！」' for f in before) and all(f['busy'] == '點高橋頭上的「！」' for f in after), fr   # the words with the mark
    assert len({f['cam'] for f in after}) == 1, fr   # still once it is up
    assert after[0]['t'] <= 1500, fr   # not long to wait
    assert r['vw'] / 4 - 1 <= r['x'] <= 3 * r['vw'] / 4 + 1, r   # him in the middle half

def test_after_the_last_written_trip_the_licence_and_the_harbour_say_more_is_coming(b):
    # 2026-12-01 (spec §1.3): every trip in TRIPS done — the notebook's licence says the next is being got ready (no 「再帶」), the
    # rank, table and pay rows stay; the harbour says so once, on a day after the last was done (not the day itself), and not again
    # after a reload (this device remembers it by the last trip's id). Written against the last trip in TRIPS, not t6
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const L = TOWN.CRUISE.TRIPS[TOWN.CRUISE.TRIPS.length - 1], D = (d) => ({ h: 10, day: new Date(2026, 10, d) });
      localStorage.removeItem('nq_cruise_more');
      const toasts = () => [...document.querySelectorAll('.toast')].map((e) => e.textContent).filter((t) => /準備中/.test(t));
      const go2 = async (d) => { TOWNEV.clock = D(d); location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
      // all but the last done: still 再帶 (or the top rank) — never 準備中
      state.cruise = { done: Object.fromEntries(TOWN.CRUISE.TRIPS.slice(0, -1).map((t) => [t.id, '2026-11-09'])), on: null, res: {} }; saveState();
      const before = CRUISE.card(), pre = CRUISE.allWritten(); await go2(10); const toast0 = toasts().length;
      state.cruise.done[L.id] = '2026-11-10'; saveState(); const card = CRUISE.card(), post = CRUISE.allWritten();
      await go2(10); const same = toasts().length;                       // the day the last was done
      await go2(11); const next = toasts().length;                       // a day after
      await go2(11); await go2(12); const again = toasts().length;       // not again
      return JSON.stringify({ pre, post, before, card, toast0, same, next, again, mem: localStorage.getItem('nq_cruise_more'), last: L.id, rows: (card.match(/<tr>/g) || []).length, n: TOWN.CRUISE.TRIPS.length }); })()"""))
    assert r['pre'] is False and r['post'] is True, r
    assert '準備中' not in r['before'] and '準備中' in r['card'] and '再帶' not in r['card'] and '已經是最高級' not in r['card'], r
    assert r['rows'] == r['n'] + 1 and '導覽' in r['card'], r   # the licence and the table stay (a row a trip, and the head's)
    assert r['toast0'] == 0 and r['same'] == 0, r   # nothing before, nothing on the day it was done
    assert r['next'] == 1 and r['again'] == 1 and r['mem'] == r['last'], r   # the next day once, then no more

def test_a_festival_trip_puts_the_stalls_up_by_day_only_where_the_group_is(b):
    # 2026-12-01 (spec §1.4): the shrine's 緣日 stalls (SHRINE_STALLS) stand from 18:00; a trip whose stops at the shrine are flagged
    # ennichi has them up at 10:00 too — their keepers behind them, their things usable — while its group is there; the shrine at
    # 10:00 with no trip has none; the same trip at 20:00 shows each stall and each keeper once (not twice)
    r = json.loads(ev(b, "(async () => { " + FRESH + TRY + """ const C = TOWN.CRUISE; state.currentUnit = 'm6';
      C.TRIPS.push({ id: 'tf', u: 'm6', title: '祭', stops: [stop('hi', 'harbor', [180, 56], [40, 40]), stop('sh', 'shrine', [300, 62], [180, 54], { go: 'bus', ennichi: true }),
        stop('bye', 'harbor', [180, 56], [40, 40], { go: 'bus', bye: true })] });
      const ids = SHRINE_STALLS.map((s) => s[0]), who = SHRINE_STALLS.map((s) => s[5]);
      const seeAt = async (h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/shrine'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
        const v = y(); const signs = [...v.querySelectorAll('.ennichi text')].map((e) => e.textContent); return { stalls: SHRINE_STALLS.filter((q) => signs.filter((t) => t === q[3]).length === 1).length, extra: signs.length, keepers: v.querySelectorAll('.ennichi svg').length,
          use: ids.filter((id) => v.querySelector(`.use-btn[data-use="${id}"]`)).length, fox: Boolean(v.querySelector('.use-btn[data-use="fox"]')), lamps: v.querySelectorAll('.ennichi .glow, .ennichi [class*=chochin]').length }; };
      const none = await seeAt(10);
      state.cruise.on = { trip: 'tf', step: 1, stop: 'sh', place: 'shrine', score: {} }; saveState();
      const day = await seeAt(10), night = await seeAt(20), gone = (state.cruise.on = { trip: 'tf', step: 1, stop: 'sh', place: 'harbor', score: {} }, saveState(), await seeAt(10));
      return JSON.stringify({ n: ids.length, none, day, night, gone, on: CRUISE.ennichi(), keepersKnown: who.every((k) => TOWN.YATAI[k] && TOWN.YATAI[k].at === 'shrine') }); })()"""))
    n = r['n']
    assert r['keepersKnown'] and n >= 7, r
    assert r['none']['stalls'] == 0 and r['none']['use'] == 0 and r['none']['fox'], r   # 10:00, no trip: no stalls, the fox is there
    assert r['day']['stalls'] == n and r['day']['use'] == n and not r['day']['fox'], r   # 10:00 with the group at the shrine: every stall, usable
    assert r['day']['keepers'] >= n, r   # each with its keeper drawn
    assert r['night']['stalls'] == n and r['night']['extra'] == r['day']['extra'] and r['night']['use'] == n and r['night']['keepers'] == r['day']['keepers'], r   # 20:00: once each, none doubled
    assert r['gone']['stalls'] == 0 and r['gone']['use'] == 0, r   # the group elsewhere: the day's stalls are gone

def test_a_trip_with_no_new_member_passes_the_checker(b):
    # 2026-12-01 (spec §1.5): check-events takes a trip with no join, a stop gone to by boat and a shrine stop flagged ennichi — and
    # refuses ennichi anywhere but at the shrine
    script = """const { check, loadTown, loadWares } = require('./scripts/check-events');
      const D = require('./scripts/data-file').load(), T = loadTown(), tr = T.CRUISE.TRIPS, last = tr[tr.length - 1], t5 = tr.find((t) => t.id === 't5');
      const units = D.UNITS.map((u) => u.id), nextU = units[units.indexOf(last.u) + 1];
      const mk = (f) => { const t = JSON.parse(JSON.stringify(t5)); t.id = 'tz'; t.u = nextU; delete t.join; delete t.needs; f(t); T.CRUISE.TRIPS = tr.concat([t]); return check(T, D, { chatMin: 10, wares: loadWares() }); };
      const ok = mk((t) => { t.stops.find((s) => s.at === 'shrine').ennichi = true; t.stops[t.stops.length - 1].go = 'boat'; });
      const bad = mk((t) => { t.stops[0].ennichi = true; });
      const odd = mk((t) => { t.stops[1].go = 'rocket'; });
      console.log(JSON.stringify({ ok, bad, odd, nextU }));"""
    out = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-600:]
    r = json.loads(out.stdout.strip().splitlines()[-1])
    assert r['nextU'] and r['ok'] == [], r   # 0 problems
    assert any('ennichi' in p for p in r['bad']) and any('go is' in p for p in r['odd']), r   # and the checker still has teeth

# ---- the final fix wave of the t7–t10 round (2026-12-01, the whole-branch review: final-findings.md) ----
# I1: t10 at 16:00, past 源三's hours — the soba shop's front on 白鷺城's map follows the tour: open from 迷路's end (lunch there next),
# shut again once the group is led out of the shop. Swapped in place with its part of the castle's sig (SOBA.sync: on a save, and as
# the group follows him out — the castle drawn while they were still in the shop): neither the talk closing (TALK.close's look at the
# hour's changes) nor the minute's tick finds anything changed, and the castle is not drawn anew under the tour (the group snapped to
# their slots, the camera framed again, a walk to the door cut short). At the tour's own pace (the arrival's wait before the next
# stop: the moment to look in)
def test_the_castle_is_not_drawn_anew_as_the_soba_shop_opens_and_shuts_for_trip_ten(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + RIGHT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      if (!trip('t10')) return JSON.stringify({ stuck: 'no t10 in TRIPS' }); const t = trip('t10'), k = (id) => t.stops.findIndex((s) => s.id === id);
      CRUISE.skipTo('t10'); state.cruise.on = { trip: 't10', step: k('meiro'), stop: 'meiro', place: 'castle', score: {} }; saveState();
      TOWNEV.clock = { h: 16, day: new Date(2026, 10, 10) }; location.hash = '#/castle'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      // the castle as drawn against what it would be drawn with now, then the minute's tick: the same castle after it, or one drawn anew
      const check = () => { const v = y(), fr = v.querySelector('.sb-front'), drawn = v.dataset.sig.split('|')[0], live = TOWNEV.sig('castle').split('|')[0]; sceneMinute(); return { drawn, live, open: fr ? fr.dataset.open : null, kept: y() === v }; };
      const quiet = () => !document.querySelector('.talk-card'), on = () => state.cruise.on || {}; let out = null;
      const v0 = y(); await tour(() => on().stop === 'soba' && quiet(), null, 60000);   // 迷路's talk over: lunch at the shop next
      const meiro = Object.assign({ same: y() === v0 }, check());   // the castle the talk began in
      await tour(() => !!out || !!state.cruise.done.t10, async (p) => { if (!out && p === 'castle' && on().place === 'castle' && on().stop === 'chizu' && quiet()) out = check(); }, 90000);   // led out of the shop: before the next stop's talk
      return JSON.stringify({ meiro, out, hour: TOWNEV.now(), errs }); })()"""))
    assert r.get('stuck') is None and r['errs'] == [] and r['hour'] == 16, r
    assert r['meiro'] == {'same': True, 'drawn': 's', 'live': 's', 'open': '1', 'kept': True}, r['meiro']   # open for them: the castle as it was
    assert r['out'] == {'drawn': '', 'live': '', 'open': '', 'kept': True}, r['out']   # shut again behind them: the castle as it was

# M1, ruling R21: みなと寿司's and そば処しらさぎ's floating hands (su-hands, sb-hands) are drawn while the shop serves — its keeper's hours,
# or a tour's group with lunch there (CRUISE.opens) — but the keeper is there only in his hours or brought out by the tour's stop: at
# 16:00 with the group outside and lunch in there next, the shop serves with no one behind its counter — no hands; the group in the
# shop (drawn there already, as after a reload: the stop's townsfolk brought out with no walk over) — he and his hands; in his hours,
# his own
def test_a_keepers_hands_show_only_while_he_is_behind_his_counter(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const shown = () => { const h = y().querySelector('.su-hands, .sb-hands'); return h ? getComputedStyle(h).display !== 'none' : null; };
      const at = async (place, h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300);
        return { keeper: !!y().querySelector(place === 'sushi' ? '.npc-gen' : '.npc-genzo'), hands: shown() }; };
      const set = (tid, sid, place) => { const t = TOWN.CRUISE.TRIPS.find((x) => x.id === tid); state.cruise.on = { trip: tid, step: t.stops.findIndex((s) => s.id === sid), stop: sid, place, score: {} }; saveState(); };
      CRUISE.skipTo('t6'); set('t6', 'lunch', 'harbor'); const suOut = await at('sushi', 16);   // the group on the quay, lunch in the shop next
      set('t6', 'lunch', 'sushi'); const suIn = await at('sushi', 16);   // the group in the shop
      state.cruise.on = null; saveState(); const suOwn = await at('sushi', 12);   // 源さん's hours
      CRUISE.skipTo('t10'); set('t10', 'soba', 'castle'); const sbOut = await at('soba', 16);   // the group at the castle, lunch in the shop next
      set('t10', 'soba', 'soba'); const sbIn = await at('soba', 16);
      state.cruise.on = null; saveState(); const sbOwn = await at('soba', 12);   // 源三's hours
      return JSON.stringify({ suOut, suIn, suOwn, sbOut, sbIn, sbOwn }); })()"""))
    for k in ('suOut', 'sbOut'):
        assert r[k] == {'keeper': False, 'hands': False}, (k, r)   # no one behind the counter: no hands
    for k in ('suIn', 'suOwn', 'sbIn', 'sbOwn'):
        assert r[k] == {'keeper': True, 'hands': True}, (k, r)   # he and his hands at it

# ruling R21: the group drawn at a stop already, a townsperson of the stop who is about there by their hours (held where they are) is at
# the stop's spot at once, not walking over from theirs — 健二 at noon, his hours by his net, at t9's first stop's spot on the quay as the
# harbour is drawn
def test_drawn_there_already_a_stops_townsperson_about_there_is_at_its_spot_at_once(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + DOWN + """ state.town.seen = { kenji: 1 }; saveState(); down('t9', 'shima', 'harbor');   // 九度目 done, the boat next
      TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route();
      const e = document.querySelector('#view .npc[data-npc="kenji"]'), m = e && /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform), net = TOWN.SPOTS.harbor.net;
      return JSON.stringify({ at: m && [+m[1], -m[2]], walking: !!(e && e.matches('.walk, .run')), spot: TOWN.CRUISE.TRIPS.find((x) => x.id === 't9').stops[0].cast.kenji, net: [net.X, net.Y] }); })()"""))
    assert r['at'] and r['spot'] != r['net'] and not r['walking'], r   # by his hours at his net, the stop's spot elsewhere
    assert abs(r['at'][0] - r['spot'][0]) <= 1 and abs(r['at'][1] - r['spot'][1]) <= 1, r   # there at once as the harbour is drawn

# a page loaded anew at 16:00 from its first drawing on — the hour set as soon as the page's scripts have run, before the app draws the
# route it opened on (__clockIn: 'early' — or 'late', and the test knows its reload proves nothing)
AT16 = """(() => { const set = () => { if (window.__clockIn || typeof TOWNEV !== 'object') return; TOWNEV.clock = { h: 16, day: new Date(2026, 10, 10) }; window.__clockIn = document.querySelector('#view .yard') ? 'late' : 'early'; };
  document.addEventListener('readystatechange', set); document.addEventListener('DOMContentLoaded', set); })();"""
# the trip under way set down before one of its stops (its group at place, the replies before it given), kept for the reload
DOWN = """const down = (tid, sid, place) => { CRUISE.skipTo(tid); const t = TOWN.CRUISE.TRIPS.find((x) => x.id === tid), k = t.stops.findIndex((s) => s.id === sid);
    state.cruise.on = { trip: tid, step: k, stop: sid, place, score: Object.fromEntries(t.stops.slice(0, k).flatMap((s) => s.lines.filter((l) => !Array.isArray(l)).map((l, j) => [s.id + '.' + j, 0]))) }; saveState(); return state.cruise.on; };"""
# after the reload (高橋's 「！」 up: the camera gone over to them): who is there (the town's people by their class: drawn by the place,
# or brought out by the tour), where, the bar
LOOK = """const XY = (e) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/.exec(e.style.transform); return [+m[1], -m[2]]; };
  for (let i = 0; i < 40 && !(y() && document.querySelector('#view .tourist')); i++) await wait(100);
  await until(() => document.querySelector('#view .cr-takahashi .ev-mark'), 5000); await wait(100);
  const folk = (id) => { const e = document.querySelector('#view .npc-' + id); return e && { at: XY(e), extra: e.classList.contains('cr-extra') }; };
  const seen = () => ({ hash: location.hash, place: y() && y().dataset.place, people: people().length, sat: document.querySelectorAll('#view .tourist.bench, #view .tourist.kneel').length, bar: (document.querySelector('.cruise-bar') || {}).textContent || '' });"""

# spec §1.5, ruling R21 (the final review's M2): reloaded on 猫島 with t9's group there and the cat shrine next — the island again, the
# thirteen and 高橋 there, 健二 by his boat as the stop before had him (brought out again, with no walk over: CRUISE.mount → bringOut),
# and the tour goes on from the same stop, the replies given kept and none given twice
def test_a_reload_on_the_cat_island_mid_trip_nine_takes_up_the_tour_with_kenji_by_his_boat(b):
    out = b.run([("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + DOWN + """ const on = down('t9', 'jinja', 'nekojima'); await wait(600); return JSON.stringify(on); })()"""),
      ("nav", "about:blank"), ("nav", URL + "#/nekojima"), ("wait", READY), ("eval", "(async () => { " + KIT + LOOK + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
        const t = TOWN.CRUISE.TRIPS.find((x) => x.id === 't9'), was = seen(), kenji = folk('kenji'), spot = t.stops.find((s) => s.id === 'shima').cast.kenji, on = JSON.parse(JSON.stringify(state.cruise.on));
        fast(); await drive(() => state.cruise.on.stop !== 'jinja', 40000); await until(() => !document.querySelector('.talk-card'), 4000);
        return JSON.stringify({ was, kenji, spot, on, after: state.cruise.on, still: folk('kenji'), errs }); })()""")], timeout=150)
    set_, r = json.loads(out[0]), json.loads(out[1])
    assert r['was']['hash'] == '#/nekojima' and r['was']['place'] == 'nekojima' and r['was']['people'] == 14, r['was']   # the island, the thirteen and 高橋
    assert r['on'] == set_ and '「！」' in r['was']['bar'], r   # the tour where it was left, on by 高橋's 「！」
    kj = r['kenji']
    assert kj and kj['extra'] and abs(kj['at'][0] - r['spot'][0]) <= 1 and abs(kj['at'][1] - r['spot'][1]) <= 1, r   # 健二 by his boat, there at once
    assert r['after']['stop'] == 'bento' and r['after']['place'] == 'nekojima' and r['errs'] == [], r   # the shrine's stop done: the bento next
    assert {k: r['after']['score'][k] for k in set_['score']} == set_['score'] and len(r['after']['score']) > len(set_['score']), r   # the replies before kept, the shrine's added
    assert r['still'] and r['still']['extra'], r   # and 健二 there for the shrine's stop too

# spec §1.5, ruling R21, M1 (the final review's M2): reloaded at 16:00 in そば処しらさぎ with t10's group sat down to lunch there (道山's map
# at the castle next) — the shop again, the thirteen sat down and 高橋 by them, 源三 behind his counter as the lunch had him (past his
# hours: brought out again, with no walk over) and his hands at the noodles with him — the hands not without him — and the tour goes
# on from there: out to the castle for the map
def test_a_reload_in_the_soba_shop_mid_trip_ten_takes_up_the_tour_with_genzo_at_his_counter(b):
    out = b.run([("inject", AT16), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + DOWN + """ const on = down('t10', 'chizu', 'soba'); await wait(600); return JSON.stringify(on); })()"""),
      ("nav", "about:blank"), ("nav", URL + "#/soba"), ("wait", READY), ("eval", "(async () => { " + KIT + LOOK + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
        const t = TOWN.CRUISE.TRIPS.find((x) => x.id === 't10'), was = seen(), genzo = folk('genzo'), q = t.stops.find((s) => s.id === 'soba').cast.genzo, spot = isoXY(q[0], q[1]);
        const hands = () => getComputedStyle(y().querySelector('.sb-hands')).display !== 'none', withHim = hands(), on = JSON.parse(JSON.stringify(state.cruise.on));
        const standing = [...document.querySelectorAll('#view .tourist')].filter((e) => !e.matches('.bench, .kneel')).map((e) => e.dataset.who);
        const g = document.querySelector('#view .npc-genzo'), gone = g && (g.remove(), !hands()), back = g && (y().querySelector('.yworld').appendChild(g), hands());   // the hands not without him (M1)
        fast(); await drive(() => state.cruise.on.stop !== 'chizu', 40000); await until(() => !document.querySelector('.talk-card'), 4000);
        return JSON.stringify({ clock: window.__clockIn || '', hour: TOWNEV.now(), was, genzo, spot, withHim, gone, back, standing, on, after: state.cruise.on, place: y().dataset.place, errs }); })()""")], timeout=150)
    set_, r = json.loads(out[0]), json.loads(out[1])
    assert r['clock'] == 'early' and r['hour'] == 16, r   # drawn at 16:00 from the first: 源三 not there by his hours (11–14)
    assert r['was']['hash'] == '#/soba' and r['was']['place'] == 'soba' and r['was']['people'] == 14 and r['was']['sat'] == 13 and r['standing'] == ['takahashi'], r['was']   # the thirteen sat down, 高橋 by them
    assert r['on'] == set_ and '「！」' in r['was']['bar'], r   # the tour where it was left, on by 高橋's 「！」
    g = r['genzo']
    assert g and g['extra'] and abs(g['at'][0] - r['spot'][0]) <= 1 and abs(g['at'][1] - r['spot'][1]) <= 1, r   # 源三 at his counter, there at once
    assert r['withHim'] and r['gone'] and r['back'], r   # his hands at the noodles with him, and only with him
    assert r['after']['stop'] == 'tenshu' and r['place'] == 'castle' and r['errs'] == [], r   # out to the castle, 道山's map done: the keep next
    assert {k: r['after']['score'][k] for k in set_['score']} == set_['score'] and len(r['after']['score']) > len(set_['score']), r   # the replies before kept, the map's added

# ---- who speaks, in sight (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §4: A2–A5, A14) ----
# every trip, t1–t10 (ruling R7: the staging is every trip's, t1–t6 live on main), played through at a phone's 390 × 844 — motion
# reduced, so everyone is at their spot at once, as the player sees them once they have walked in; the tour's waits a twentieth — and
# every line looked at as it opens, the camera settled: whose it is (its 🔊's, else its name) and which of its stop's lines it is (li),
# where they are drawn (their figure: the middle of their box, as a tap takes them; css .hero.npc::before) — for one a line moves (move),
# where they stood as it opened (their transform before it, the observer's) — how much of it is on the screen, how much of it is theirs
# and not someone's drawn over them (a 7 × 9 grid of points below the card: the first person under each), who carries cr-speaking, their
# ▼ (a keeper's in the world: cr-mark-at); one of the town not at the stop (none drawn: offstage, as t1's 剛 in the 食堂's kitchen); at a
# reply to pick, who carries it; at t7's lunch the chef and his carving board; at t9's shrine ゆうた and the hero
SPOKE = """const names = {}; [TOWN.CRUISE.PEOPLE, TOWN.CAST, TOWN.YATAI || {}].forEach((g) => Object.keys(g).forEach((k) => { names[g[k].name] = names[g[k].name] || k; }));
  const said = (card) => { const j = card.querySelector('.talk-ja'); if (!j) return (card.querySelector('.talk-zh') || {}).textContent || ''; const q = j.cloneNode(true); q.querySelectorAll('rt, button').forEach((e) => e.remove()); return q.textContent.replace(/\\s+/g, ' ').trim(); };
  const elOf = (id) => document.querySelector(`#view .tourist[data-who="${id}"]`) || document.querySelector(`#view .npc-${id}`) || document.querySelector(`#view [data-keeper="${id}"]`);
  const fig = (e) => { const r = e.getBoundingClientRect(); return e.matches('[data-keeper]') ? [r.left, r.top, r.right, r.bottom] : [r.left + r.width * 0.27, r.top + r.height * 0.1, r.right - r.width * 0.23, r.bottom - r.height * 0.03]; };   // a stall's keeper: drawn into the land
  const shown = (b) => { const w = Math.max(0, Math.min(b[2], innerWidth) - Math.max(b[0], 0)), h = Math.max(0, Math.min(b[3], innerHeight) - Math.max(b[1], 0)); return +((w * h) / ((b[2] - b[0]) * (b[3] - b[1]))).toFixed(2); };
  const XYK = (t) => { const m = /translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)\\s*scale\\(([-\\d.]+)\\)/.exec(t || ''); return m ? [+m[1], -m[2], +m[3]] : null; };
  const before = (e, was) => { const [X1, Y1, k1] = XYK(e.style.transform), [X0, Y0, k0] = XYK(was), r = e.getBoundingClientRect(), z = r.width / (120 * k1);   // their figure where their transform then had them
    const fx = r.left + r.width / 2 + (X0 - X1) * z, fy = r.top + r.height * 200 / 210 - (Y0 - Y1) * z, w = 120 * k0 * z, h = 210 * k0 * z, L = fx - w / 2, T = fy - h * 200 / 210;
    return [L + w * 0.27, T + h * 0.1, L + w * 0.77, T + h * 0.97]; };
  const onTop = (e, by) => { const b = fig(e), c = document.querySelector('.talk-card'), cb = c ? c.getBoundingClientRect().bottom : 0; let self = 0, other = 0;   // by: who is over them, and their layer
    for (let i = 0; i < 7; i++) for (let j = 0; j < 9; j++) { const x = b[0] + (b[2] - b[0]) * (i + 0.5) / 7, yy = b[1] + (b[3] - b[1]) * (j + 0.5) / 9;
      if (x < 0 || x > innerWidth || yy < cb || yy > innerHeight) continue;
      const who = document.elementsFromPoint(x, yy).map((h) => !h.closest('.talk') && h.closest('#view .tourist, #view .npc')).find(Boolean);
      if (who === e) self++; else if (who) { other++; if (by) { const k = `${who.dataset.who || who.dataset.npc || who.getAttribute('class')}:${getComputedStyle(who).zIndex}`; by[k] = (by[k] || 0) + 1; } } }
    return self + other ? +(self / (self + other)).toFixed(2) : null; };
  const speaking = () => [...document.querySelectorAll('#view .cr-speaking')].map((e) => e.dataset.who || e.dataset.npc || e.dataset.keeper || (/npc-(\\w+)/.exec(e.getAttribute('class')) || [])[1] || e.getAttribute('class'));
  const settle = async () => { const t0 = Date.now(); let last = null; while (Date.now() - t0 < 3000) { const x = Math.round(ycam.x * 10); if (!document.querySelector('#view .yworld.glide') && x === last) return; last = x; await wait(100); } };
  const XY = (e) => e && XYK(e.style.transform).slice(0, 2).map(Math.round);
  let moved = new Map();   // since the card now up was drawn: who moved, their transform before (motion reduced: a line's move there at once)
  new MutationObserver((ms) => ms.forEach((m) => { if (m.type === 'childList') { if ([...m.addedNodes].some((n) => n.classList && n.classList.contains('talk-card'))) moved = new Map(); }
    else if (m.target.matches('#view .tourist') && !moved.has(m.target)) moved.set(m.target, m.oldValue); })).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['style'], attributeOldValue: true });
  const plain = (x) => x.replace(/\{([^|}]+)\|[^}]*\}/g, '$1').replace(/\s+/g, ' ').trim();
  const looks = [], done = {}, left = {}, errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
  for (const [trip, h] of [['t1', 10], ['t2', 10], ['t3', 10], ['t4', 10], ['t5', 10], ['t6', 10], ['t7', 10], ['t8', 10], ['t9', 10], ['t10', 16]]) {
    fast(); CRUISE.skipTo(trip); TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
    document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click();
    let last = null; const t0 = Date.now();
    while (!state.cruise.done[trip] && Date.now() - t0 < 180000) {
      const card = document.querySelector('.talk-card');
      if (card && card !== last) {
        last = card; const on = state.cruise.on || {}, s = (CRUISE.current() || { stops: [] }).stops.find((x) => x.id === on.stop) || {}, o = { trip, stop: on.stop, place: y().dataset.place };
        if (trip === 't9' && on.stop === 'jinja') Object.assign(o, { yuta: XY(elOf('yuta')), hero: [Math.round(yh.X), Math.round(yh.Y)] });
        if (card.classList.contains('asking')) { o.ask = (card.querySelector('.talk-name span') || {}).textContent; o.speaking = speaking(); looks.push(o);
          const k = right(card); if (!k) { looks.push({ stuck: o.ask }); break; } k.click(); await wait(15); continue; }
        await settle(); if (document.querySelector('.talk-card') !== card) continue;
        const nm = card.querySelector('.talk-name'), name = nm && nm.firstChild ? nm.firstChild.textContent : '', sb = card.querySelector('.talk-ja .talk-say');
        const who = (sb && sb.dataset.who) || names[name] || (name === '我' ? 'hero' : name === 'みんな' ? 'all' : name), e = who !== 'hero' && who !== 'all' ? elOf(who) : null;
        const full = said(card), li = (s.lines || []).findIndex((l) => Array.isArray(l) && l[0] === who && (l[1] ? plain(l[1]) === full : plain(l[2] || '') === full));
        Object.assign(o, { who, li, said: full.slice(0, 24), speaking: speaking(), lost: Boolean(s.lost && s.lost[0] === who), offstage: !e && who !== 'hero' && who !== 'all' && Boolean(TOWN.CAST[who]) && !(s.cast || {})[who] });
        if (e) { const was = moved.get(e), w = was && XYK(was), now = XYK(e.style.transform), moving = Boolean(w && now && Math.hypot(w[0] - now[0], w[1] - now[1]) > 1), b = moving ? before(e, was) : fig(e);
          const by = {}; Object.assign(o, { box: b.map(Math.round), shown: shown(b), moved: moving, keeper: e.matches('[data-keeper]'), top: e.matches('[data-keeper]') ? null : onTop(e, by), by, z: getComputedStyle(e).zIndex,
            mark: e.matches('[data-keeper]') ? Boolean(document.querySelector('#view .cr-mark-at')) : Boolean(e.querySelector(':scope > .cr-mark')) }); }
        else if (who !== 'hero' && who !== 'all') o.none = true;
        if (trip === 't7' && on.stop === 'lunch') { const c = document.querySelector('#view .dn-chef'), hd = document.querySelector('#view .dn-hands'); o.chef = c ? shown(fig(c)) : null; o.board = hd ? shown((({ left, top, right, bottom }) => [left, top, right, bottom])(hd.getBoundingClientRect())) : null; }
        looks.push(o); document.querySelector('.talk').click(); await wait(15); continue;
      }
      if (card) { await wait(20); continue; }
      const m = document.querySelector('#view .cr-takahashi .ev-mark'); if (m) { m.closest('.tourist').click(); await wait(40); continue; }
      await wait(50);
    }
    done[trip] = Boolean(state.cruise.done[trip]); await wait(200); left[trip] = speaking();   // the trip over: no one marked speaking
    const box = document.querySelector('.cr-result'); if (box) box.querySelector('.crr-ok').click(); await wait(150);
    while (document.querySelector('.talk-card')) { document.querySelector('.talk').click(); await wait(30); }   // 高橋's word with the pay
  }
  return JSON.stringify({ looks, done, left, errs });"""
_SPOKE = {}

def spoke(b):
    # played once per run: the ten trips take a few minutes (the tests below each read what they need of it)
    if not _SPOKE:
        out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + RIGHT + SPOKE + " })()")], timeout=1200)
        r = json.loads(out[-1])
        assert r['errs'] == [] and all(r['done'].values()) and not any('stuck' in o for o in r['looks']), {k: r[k] for k in ('errs', 'done')}
        _SPOKE.update(r)
    return _SPOKE

def test_the_speaker_comes_to_the_front_while_talking(b):
    # A2, generic — every trip, t1–t10 (ruling R7): a tour line's speaker — a passenger, 高橋, someone of the town (健二, 源三, 千早…), a
    # stall's keeper — carries cr-speaking (drawn over those about them, under the furniture before them) and a ▼ over the head while the
    # line is up, and not a moment after: no one at a reply to pick, nor when the hero or all of them speak, nor once the trip is over.
    # Where they are drawn, 70 % of their figure and more is theirs — none wholly under the card or off the screen (no grid point left: a
    # fail too) — but for one lost far off at the stop. One of the town not at the stop (none drawn: offstage, t1's 剛 calling from the
    # 食堂's kitchen) has neither
    r = spoke(b)
    lines = [o for o in r['looks'] if 'who' in o]
    assert {o['trip'] for o in lines} == {f't{k}' for k in range(1, 11)} and len(lines) > 600, len(lines)
    unseen = [o for o in lines if o.get('none') and not o['offstage']]
    assert not unseen, unseen[:5]   # every speaker drawn there but one of the town elsewhere
    wrong = [o for o in lines if o['speaking'] != ([] if o['who'] in ('hero', 'all') or o['offstage'] else [o['who']])]
    assert not wrong, (len(wrong), wrong[:6])   # the speaker only, the one before let go
    asks = [o for o in r['looks'] if 'ask' in o]
    assert asks and all(o['speaking'] == [] for o in asks), [o for o in asks if o['speaking']][:5]   # a reply to pick: no one
    assert r['left'] == {f't{k}': [] for k in range(1, 11)}, r['left']   # the trip over: no one
    unmarked = [o for o in lines if 'mark' in o and not o['mark']]
    assert not unmarked, (len(unmarked), unmarked[:6])   # the ▼ over each (a keeper's: in the world)
    lid = lambda o: f"{o['trip']}.{o['stop']}.{o['li']}"
    hidden = [o for o in lines if 'top' in o and not o['keeper'] and not o['lost'] and not o['moved'] and not (o['top'] is None and lid(o) in KNOWN_OFF) and (o['top'] is None or o['top'] < 0.7)]
    assert not hidden, (len(hidden), hidden[:6])   # on top of the clump: 70 % of their figure and more theirs (one a line moves off — 梅子 to the gangway — looked at in frame where it opened)

def test_t7_to_t10_speakers_are_in_frame(b):
    # A3: at 390 × 844 each line's speaker is on the screen as it opens — their figure 60 % in or more — but for one lost far off at the
    # stop (t10's 道山 on the phone from the castle's maze)
    r = spoke(b)
    out = [o for o in r['looks'] if o['trip'] in ('t7', 't8', 't9', 't10') and 'shown' in o and not o['lost'] and o['shown'] < 0.6]
    assert not out, (len(out), out[:6])

# t1–t6's lines whose speaker is off a 390 × 844 frame as it opens (motion reduced), trip.stop.line — each the same at 460a510, before this
# round (ruling R7: allow-listed with this comment, not fixed here; listed in the Task 2 report). Their stops' own framing, not the staging:
# t1's 高橋 by the harbour cat and in 大通り (the frame between the crowd's far side and him, wider than a phone's 250 px of land; at
# 大通り's bus stop its cam on the bus), 和子 and 林 out before their shops (beyond 高橋), 道山 sat at the 食堂's far table; t2's 鉄平 behind
# the 居酒屋's counter and t3's ハル at her bento stand (a stop's townsperson beyond the frame). t1's farewell — the camera ~175 px off — was
# fixed instead: the reduced-motion path's delayed framing no longer lands on a stop begun meanwhile (CRUISE.mount)
KNOWN_OFF = {'t1.cat.0', 't1.cat.4', 't1.cat.8', 't1.cat.10', 't1.vend.0', 't1.vend.3', 't1.bus.0', 't1.bus.5', 't1.flowers.1', 't1.goods.1', 't1.goods.5', 't1.goods.7',
             't1.eat.4', 't2.izakaya.0', 't2.izakaya.2', 't2.izakaya.5', 't2.menu.0', 't2.menu.2', 't2.menu.4', 't2.menu.9', 't2.yakitori.4', 't2.yakitori.5',
             't2.yakitori.11', 't2.kanpai.5', 't2.kanpai.8', 't3.ekiben.0', 't3.ekiben.3'}

def test_t1_to_t6_speakers_are_in_frame_but_for_the_known_misses(b):
    # ruling R7: the staging changes trips live on main — at 390 × 844 each t1–t6 line's speaker is on the screen as it opens (60 % in or
    # more), but for one lost far off and the known misses above (no new one; some of them come and go with the crowd's jitter)
    r = spoke(b)
    out = {f"{o['trip']}.{o['stop']}.{o['li']}" for o in r['looks'] if o['trip'] in ('t1', 't2', 't3', 't4', 't5', 't6') and 'shown' in o and not o['lost'] and o['shown'] < 0.6}
    assert out <= KNOWN_OFF, sorted(out - KNOWN_OFF)

def test_the_t7_chef_is_in_view_at_lunch(b):
    # A4: at t7's lunch in レストラン かもめ, the chef and his carving board in the 390 frame all the time they talk about him
    r = spoke(b)
    lunch = [o for o in r['looks'] if o['trip'] == 't7' and o['stop'] == 'lunch' and 'who' in o]
    assert lunch and all(o['chef'] is not None and o['chef'] >= 0.95 and o['board'] is not None and o['board'] >= 0.95 for o in lunch), [(o['who'], o['chef'], o['board']) for o in lunch]

# 猫島's shrine: its steps (NEKO.STEPS) — the top step's band, where one stands at the top: [X0, X1, Y0, Y1] in the hero's units
STEPS_TOP = """const ST = NEKO.STEPS, F = NEKO.F, hs = (F - ST.top) / ST.n, TOP = [ST.x - 600 - ST.w1 / 2, ST.x - 600 + ST.w1 / 2, 370 - ST.top - hs, 370 - ST.top + 4];
  const onTop = ([X, Y]) => X >= TOP[0] && X <= TOP[1] && Y >= TOP[2] && Y <= TOP[3];"""

def test_the_neko_shrine_bell_is_rung_at_the_top(b):
    # A5: t9's ねこの 神社 — ゆうた and the hero go up the stone steps to ring its bell (それっ！, its ask to put their hands together after) and
    # come back down to the others; off a tour, 貓神社 tapped walks the hero up to the top as well — up its steps, not over the bank beside
    # them (each point of his way above the quay's top within the steps), and down them again to go anywhere else
    r = spoke(b)
    top = json.loads(ev(b, "(async () => { " + STEPS_TOP + " return JSON.stringify(TOP); })()"))
    j = [o for o in r['looks'] if o['trip'] == 't9' and o['stop'] == 'jinja']
    on = lambda q: q and top[0] <= q[0] <= top[1] and top[2] <= q[1] <= top[3]
    ring = next((k for k, o in enumerate(j) if o.get('who') == 'yuta' and 'それ' in o['said']), None)
    assert ring is not None and j[ring + 1].get('ask'), [(o.get('who'), o.get('said'), o.get('ask')) for o in j]
    for o in j[ring:ring + 2]:
        assert on(o['yuta']) and on(o['hero']), (top, o)   # at the top for the bell and the hands put together
    back = next((o for o in j[ring + 2:] if o.get('who') == 'ai'), None)
    assert back and back['yuta'][1] <= 128 and back['hero'][1] <= 128, back   # down again with the others as 愛 says her wish
    # off a tour (t9 done, brought by 健二): 貓神社 tapped by a finger at its middle
    out = b.run([("metrics", (390, 844)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + STEPS_TOP + """ window.matchMedia = mm;   // real motion: the walk itself looked at
        state.cruise.done = { t9: '2026-11-09' }; saveState(); localStorage.setItem('nq_neko', '1'); TOWNLIFE.still = true;
        await go('nekojima'); yCamTo(y(), NEKO.STEPS.x - 600); await wait(200);
        const btn = y().querySelector('.use-btn[data-use="jinja"]'), r = btn.getBoundingClientRect(), mid = [r.left + r.width / 2, r.top + r.height / 2];
        window.__mid = mid; window.__way = []; const look = () => { window.__way.push([yh.X, yh.Y]); if (window.__way.length < 3000) requestAnimationFrame(look); }; requestAnimationFrame(look);
        return JSON.stringify({ mid, hit: document.elementFromPoint(...mid) === btn }); })()"""),
      ("tap", "window.__mid"),
      ("eval", "(async () => { " + STEPS_TOP + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');   // (motion as it is: real)
        const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(50); return f(); };
        await until(() => !document.querySelector('#view .yhero.walk, #view .yhero.run') && onTop([yh.X, yh.Y]), 6000); await wait(400);
        const at = [Math.round(yh.X), Math.round(yh.Y)], up = window.__way.slice(); window.__way.length = 0;
        yHeroWalk(y(), [-300, 60]); await until(() => !document.querySelector('#view .yhero.walk, #view .yhero.run'), 6000); await wait(200);
        const half = (Y) => (ST.w0 + (ST.w1 - ST.w0) * Math.max(0, Math.min(1, (Y - (370 - F)) / (F - ST.top)))) / 2 + 2;   // the steps' half width that high up
        const down = window.__way.slice(), off = (w) => w.filter(([X, Y]) => Y > walkTop('nekojima', X) + 2 && Math.abs(X - (ST.x - 600)) > half(Y));
        return JSON.stringify({ at, onTop: onTop(at), upOff: off(up).length, downOff: off(down).length, end: [Math.round(yh.X), Math.round(yh.Y)] }); })()""")], timeout=120)
    first, after = json.loads(out[0]), json.loads(out[-1])
    assert first['hit'], first   # its middle takes a finger's tap
    assert after['onTop'] and after['upOff'] == 0, after   # up at the top, by the steps
    assert after['downOff'] == 0 and after['end'][1] <= 128, after   # down the steps again on the way elsewhere

def test_ais_reply_waits_for_kens_bubble(b):
    # A14: 健 and 愛 step off the gangway one after the other — his word to her and hers back (OFF, every unit) — and her bubble comes up
    # only once his has gone, never both at once (each new one is raised over the one before it: the reply would read first). Their
    # words stepping off by what they say (the chatter about them may give either a word of their own meanwhile)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const seen = [], plain = (s) => s.replace(/\\{([^|}]+)\\|[^}]*\\}/g, '$1').replace(/\\s+/g, '');
      const off = (id) => plain(TOWN.CRUISE.OFF[id].filter((l) => TOWNEV.unitIdx(l[0]) <= TOWNEV.unitIdx('m7')).pop()[1]), words = { 'cr-ken': off('ken'), 'cr-ai': off('ai') };
      const said = (n) => { const q = n.cloneNode(true); q.querySelectorAll('rt').forEach((e) => e.remove()); return q.textContent.replace(/\\s+/g, ''); };
      const our = (n) => n.classList && n.classList.contains('ysay') && words[n.dataset.who] !== undefined && said(n) === words[n.dataset.who];
      new MutationObserver((ms) => ms.forEach((m) => { m.addedNodes.forEach((n) => { if (our(n)) seen.push(['+', n.dataset.who, Date.now()]); }); m.removedNodes.forEach((n) => { if (our(n)) seen.push(['-', n.dataset.who, Date.now()]); }); }))
        .observe(document.getElementById('view'), { childList: true, subtree: true });
      CRUISE.skipTo('t7'); await go('harbor'); document.querySelector('.cruise-call').click(); await wait(100); document.querySelector('[data-act=cruise-start]').click();
      await until(() => seen.filter((x) => x[0] === '-').length >= 2 || document.querySelector('.talk-card'), 25000);
      return JSON.stringify(seen); })()"""))
    ev_ = [(k, w) for k, w, _ in r]
    assert ('+', 'cr-ken') in ev_ and ('+', 'cr-ai') in ev_, r   # each says their word stepping off
    assert ev_.index(('+', 'cr-ai')) > ev_.index(('-', 'cr-ken')), r   # hers once his is gone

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
