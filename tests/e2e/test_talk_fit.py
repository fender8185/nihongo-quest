"""2026-12-02 (docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §4 A1): a reply card (TALK's 「我」 with the options to
pick) on an iPhone SE, 320×568. Its options in the narrow column beside the face wrapped to three to five lines, the card ran off the
foot of the screen, and the talk (fixed over the whole screen) could not be scrolled: an option out of reach, and a reply card has no
way out but a pick. Now the talk scrolls (overflow-y), and below 340 px the face goes over the options, which take the card's whole
width. Every reply choice there is — the cruise's trips (t1–t10) and the town's events — opened where it is played (its place's yard;
one place after another, all its asks there), as TALK opens it: at 320×568 its first option shows from the start, every option can
be scrolled to and tapped, and the same once a wrong pick has added why (.talk-why); an event's card again as 町の手帳 replays it (on
the page, not in a yard: a card at the foot of the screen, which must scroll from its top). At 360×640, 390×844 and 768×1024 every
option shows at once, as before, and on a phone on its side (844×390) too (a yard's words from 12 px down on so short a screen, not
72). A finger's drag scrolls a tall card, though the yard round it takes no touch gestures; a tap beside a card still goes on. Taps
are a finger's: what elementFromPoint finds at the middle of the thing gets the click."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
from websockets.sync.client import connect as ws_connect
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8841
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

# a main-course account at m10 with every trip done (no ship in, no tour about) and 猫島 open (健二 brought the hero over: nq_neko);
# the liner's deck and dining room open as while a tour is aboard (CRUISE.aboard); no town event waiting (their asks kept: EV).
# window.__T: every reply choice (ASKS: id, the place it is played, who opens it, the line) by place, and the sweep that opens them
SETUP = """(() => {
  const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm10';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: {}, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: Object.fromEntries(TOWN.CRUISE.TRIPS.map((t) => [t.id, '2026-11-01'])), on: null }; saveState(); DAILY_CACHE = null;
  ['nq_wake', 'nq_cruise_force', 'nq_cruise_told', 'nq_cruise_more'].forEach((k) => localStorage.removeItem(k)); localStorage.setItem('nq_neko', '1');
  CRUISE.aboard = () => true;
  const EV = TOWN.EVENTS.slice(); TOWN.EVENTS = [];
  const ASKS = [];
  TOWN.CRUISE.TRIPS.forEach((t) => t.stops.forEach((s) => s.lines.forEach((l, i) => { if (!Array.isArray(l) && l.ask) ASKS.push({ id: `${t.id}/${s.id}#${i}`, trip: t.id, at: s.at, who: 'takahashi', l }); })));
  EV.forEach((e) => e.lines.forEach((l, i) => { if (!Array.isArray(l) && l.ask) ASKS.push({ id: `${e.id}#${i}`, ev: true, at: e.at, who: e.who, l }); }));
  const BY = {}; ASKS.forEach((a) => (BY[a.at] = BY[a.at] || []).push(a));
  const wait = (ms) => new Promise((q) => setTimeout(q, ms)), y = () => document.querySelector('#view .yard'), R = (e) => e.getBoundingClientRect();
  const go = async (place) => { state.settings.theme = 'day'; TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = PLACE_ROUTE[place]; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const still = (el) => el.getAnimations({ subtree: true }).forEach((a) => { try { a.finish(); } catch (e) { /* one that never ends */ } });   // talkIn's 14 px rise over
  // a finger at the middle of el: what the browser finds there (elementFromPoint) — el or in it — on the screen
  const hits = (el) => { const r = R(el), x = r.left + r.width / 2, yy = r.top + r.height / 2; if (x < 0 || x > innerWidth || yy < 0 || yy > innerHeight) return null;
    const h = document.elementFromPoint(x, yy); return h && (h === el || el.contains(h)) ? [h, x, yy] : null; };
  const tap = (el) => { const t = hits(el); if (!t) return false; t[0].dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: t[1], clientY: t[2] })); return true; };
  const whole = (el) => { const r = R(el); return r.top >= -0.5 && r.bottom <= innerHeight + 0.5 && Boolean(hits(el)); };
  // shown as the card opens: whole on the screen, its bottom edge at most 3 px past the foot (360×640's m15-5, as before the fix), tappable
  const shown = (el) => { const r = R(el); return r.top >= -0.5 && Math.round(r.bottom) <= innerHeight + 3 && Boolean(hits(el)); };
  // scrolled to as a finger would (the talk's own scroll): whole on the screen and tappable there
  const bring = (talk, el) => { let r = R(el); if (r.bottom > innerHeight) talk.scrollTop += r.bottom - innerHeight + 1; r = R(el); if (r.top < 0) talk.scrollTop += r.top - 1; return whole(el); };
  const sideways = (talk) => talk.scrollWidth > talk.clientWidth + 1 || document.documentElement.scrollWidth > innerWidth + 1;
  // one reply choice opened in root as TALK opens it: [the first option (top, bottom) shown as it opens; all at once; each scrolled to;
  // after a finger's wrong pick (the wrong one scrolled to first): why shown, each option and why scrolled to, how far the talk scrolls]
  function one(a, root) {
    TALK.open(root, a.who, [a.l], null, null, { ev: true });
    const talk = document.querySelector('.talk'), card = talk && talk.querySelector('.talk-card.asking'); if (!card) { TALK.close(); return { id: a.id, none: true }; }
    still(card); talk.scrollTop = 0;
    const picks = () => [...talk.querySelectorAll('.talk-opt .talk-pick')], ps = picks(), f = R(ps[0]);
    const o = { id: a.id, trip: a.trip, at: a.at, first: [Math.round(f.top), Math.round(f.bottom)], low: Math.round(Math.max(...ps.map((p) => R(p).bottom))),
      firstOk: f.top <= innerHeight && whole(ps[0]), atOnce: ps.every(shown), side: sideways(talk) };
    o.reach = ps.every((p) => bring(talk, p));
    talk.scrollTop = 0; const k = a.l.opts.findIndex((q) => !q[1]), btn = talk.querySelector(`.talk-opt[data-pick="${k}"] .talk-pick`);
    o.tapped = Boolean(btn) && bring(talk, btn) && tap(btn);
    const c2 = talk.querySelector('.talk-card'), why = talk.querySelector('.talk-why'); if (c2) still(c2);
    o.why = Boolean(why) && Boolean(talk.querySelector(`.talk-opt.wrong[data-pick="${k}"]`));
    o.reach2 = o.why && [...picks(), why].every((p) => bring(talk, p)); o.side2 = sideways(talk); o.over2 = talk.scrollHeight - talk.clientHeight;
    TALK.close(); return o;
  }
  // every place in turn, each of its asks opened in its yard (where: the place drawn); then each town event's again on the page, as the
  // book replays it
  async function sweep() {
    const rows = [], where = {};
    for (const p of Object.keys(BY).sort()) { await go(p); where[p] = y() ? y().dataset.place : null; if (where[p] !== p) continue; BY[p].forEach((a) => rows.push(one(a, y()))); }
    ASKS.filter((a) => a.ev).forEach((a) => rows.push(Object.assign(one(a, document.body), { id: 'book ' + a.id, ask: a.id })));
    return JSON.stringify({ w: innerWidth, h: innerHeight, n: ASKS.length, trips: [...new Set(ASKS.filter((a) => a.trip).map((a) => a.trip))], events: ASKS.filter((a) => a.ev).length, where, rows });
  }
  window.__T = { ASKS, BY, go, one, sweep, still, hits, tap, whole, shown, bring, y, R, wait };
  return Object.keys(BY).length; })()"""

def at(b, w, h, js):   # the page at w×h (a phone's, 2×) set up, then js; one run: the viewport set holds for that run's session only
    return json.loads(b.run([("metrics", (w, h)), ("nav", URL), ("wait", READY), ("eval", SETUP), ("eval", js)], timeout=90)[-1])

def sweep(b, w, h):
    r = at(b, w, h, "__T.sweep()")
    assert r['w'] == w and r['h'] == h, (r['w'], r['h'])
    assert [p for p, got in r['where'].items() if got != p] == [], r['where']   # every place drawn: its asks opened where they are played
    assert set(f't{k}' for k in range(1, 11)) <= set(r['trips']) and r['events'] >= 300, (r['trips'], r['events'])   # t1–t10 and the town's events, all of them
    assert len([x for x in r['rows'] if not x['id'].startswith('book ')]) == r['n'], (len(r['rows']), r['n'])
    assert not [x for x in r['rows'] if x.get('none')], [x['id'] for x in r['rows'] if x.get('none')][:10]
    return r

def fits_or_scrolls(r):
    # each card's first option whole on the screen as it opens; every option scrolled to, whole and tappable; a wrong one found and
    # picked by a finger; after it, every option and why it was wrong scrolled to; no sideways scroll, before or after
    rows, w, h = r['rows'], r['w'], r['h']
    bad = {k: [(x['id'], x['first'], x['low']) for x in rows if not x.get(k)] for k in ('firstOk', 'reach', 'tapped', 'why', 'reach2')}
    bad['sideways'] = [x['id'] for x in rows if x['side'] or x['side2']]
    trips = {}   # the cards that fail, by trip (the review's A1 counts: t3 3/21, t5 5/23, …, t10 12/22), the town's events (ev) and the book's
    for x in rows:
        if not all(x.get(k) for k in ('firstOk', 'reach', 'tapped', 'why', 'reach2')): t = x.get('trip') or ('book' if x['id'].startswith('book ') else 'ev'); trips[t] = trips.get(t, 0) + 1
    print(f'      {w}×{h}:', len(rows), 'cards;', sum(1 for x in rows if x['low'] > h), 'scrolled to their last option; lowest option at', max(x['low'] for x in rows), '; failing', trips or 'none')
    assert not any(bad.values()), (w, h, {k: v[:8] for k, v in bad.items() if v})

def test_every_reply_card_fits_or_scrolls_on_an_se(b):
    # spec §4 A1: at 320×568 each card's first option shows from the start; every option can be scrolled to and tapped; the same after one
    # wrong pick has added why; no sideways scroll. In its place's yard (words up top) and as the book replays it (on the page, at the foot)
    fits_or_scrolls(sweep(b, 320, 568))

def test_from_360_up_every_option_shows_at_once(b):
    # spec §4 A1: at 360 wide and up nothing changes — every option shown as the card opens, without scrolling: whole and tappable (at
    # 360×640 m15-5's last one has its bottom edge 3 px past the foot, as before the fix: 3 px is let by, no more); on a phone on its side
    # too (844×390, ruling R1: the yard's words up top from 12 px on so short a screen, not 72). After a wrong pick every option and why
    # it was wrong scrolled to (the talk scrolls now); no sideways scroll, before or after
    for w, h in ((360, 640), (390, 844), (768, 1024), (844, 390)):
        r = sweep(b, w, h)
        bad = [(x['id'], x['first'], x['low']) for x in r['rows'] if not x['atOnce'] or x['side'] or x['side2']]
        assert not bad, (w, h, bad[:12])
        for key in ('reach', 'tapped', 'why', 'reach2'):
            assert not [x['id'] for x in r['rows'] if not x[key]], (w, h, key, [x['id'] for x in r['rows'] if not x[key]][:12])
        print(f'      {w}×{h}:', len(r['rows']), 'cards; lowest option at', max(x['low'] for x in r['rows']))

def test_below_340_the_face_goes_over_options_the_cards_whole_width(b):
    # spec §4 A1: at 320 a reply card's face above its options, the options the card's whole width (inside its padding); at 360 the face
    # beside them as before
    out = {}
    for w, h in ((320, 568), (360, 640)):
        out[w] = at(b, w, h, """(async () => { const T = __T, a = T.ASKS.find((x) => x.id.startsWith('t10/')); await T.go(a.at);
          TALK.open(T.y(), a.who, [a.l], null, null, { ev: true }); const c = document.querySelector('.talk-card.asking'); T.still(c);
          const f = T.R(c.querySelector('.talk-face')), o = T.R(c.querySelector('.talk-opts')), cs = getComputedStyle(c), inner = c.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
          const r = { faceBottom: f.bottom, faceLeft: f.left, faceRight: f.right, optsTop: o.top, optsLeft: o.left, optsW: o.width, inner, w: innerWidth }; TALK.close(); return JSON.stringify(r); })()""")
    s, m = out[320], out[360]
    assert s['w'] == 320 and m['w'] == 360, out
    assert s['faceBottom'] <= s['optsTop'] + 0.5 and s['optsLeft'] <= s['faceLeft'] + 0.5, s   # the face over the options, not beside them
    assert s['optsW'] >= s['inner'] - 1, s   # the options across the card
    assert m['faceRight'] <= m['optsLeft'] + 0.5 and m['optsW'] < m['inner'] - 60, m   # 360: beside the face, as before

def test_a_tap_beside_the_card_still_goes_on(b):
    # the whole screen is the talk (the user, 2026-11: taps beside the card sent the hero off): a finger on the backdrop — what
    # elementFromPoint finds there is the talk itself — goes on to the next line, and past the last one ends it; in the yard (the card up
    # top, a tap below it) and on the page (the card at the foot, a tap above it); a reply card's backdrop does nothing (pick first)
    r = at(b, 320, 568, """(async () => { const T = __T, out = {}; await T.go('harbor');
      for (const [k, root, at] of [['yard', () => T.y(), (c) => [8, innerHeight - 8]], ['page', () => document.body, (c) => [8, 8]]]) {
        let ended = false; TALK.open(root(), 'takahashi', [['takahashi', 'はい、こちらです。', '來，這邊請。'], ['takahashi', '{船|ふね|船}は あちらです。', '船在那邊。']], () => { ended = true; }, null, { ev: true });
        const talk = document.querySelector('.talk'), ja = () => ((document.querySelector('.talk-ja') || {}).textContent || '').trim(), [x, yy] = at();
        const h = document.elementFromPoint(x, yy), first = ja();
        h.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: x, clientY: yy })); const second = ja();
        const h2 = document.elementFromPoint(x, yy); h2.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: x, clientY: yy }));
        out[k] = { backdrop: h === talk, first, second, ended, gone: !document.querySelector('.talk') }; }
      const a = T.ASKS.find((q) => q.id.startsWith('t10/')); TALK.open(T.y(), a.who, [a.l], null, null, { ev: true });
      const talk = document.querySelector('.talk'), h = document.elementFromPoint(8, innerHeight - 8); h.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: 8, clientY: innerHeight - 8 }));
      out.ask = { backdrop: h === talk, still: Boolean(document.querySelector('.talk-card.asking')) }; TALK.close();
      return JSON.stringify(Object.assign(out, { w: innerWidth, h: innerHeight })); })()""")
    assert (r['w'], r['h']) == (320, 568), r
    for k in ('yard', 'page'):
        x = r[k]
        assert x['backdrop'], (k, x)   # the finger lands on the talk's backdrop, not the scene under it
        assert 'こちらです' in x['first'] and '船' in x['second'] and x['ended'] and x['gone'], (k, x)   # on, then over
    assert r['ask']['backdrop'] and r['ask']['still'], r['ask']   # a reply card waits for its pick

def test_a_finger_drag_scrolls_a_tall_card(b):
    # the yard takes no touch gestures of its own (.yard: touch-action none, for its camera); the talk in it scrolls under a finger all the
    # same (a scroll container lets panning through again): a finger dragged up a reply card taller than an SE's screen (a wrong pick's
    # why under it) brings its last option and why onto the screen — in the yard, and on the page as the book replays one: the card of
    # each with the most to scroll after a wrong pick (over2), found by a sweep. Its own CDP session: a touch screen
    # (Emulation.setTouchEmulationEnabled) and a drag (Input.synthesizeScrollGesture, touch)
    ws = ws_connect(b.ws_url, max_size=None, open_timeout=30); n = [0]
    def call(m, p=None):
        n[0] += 1; ws.send(json.dumps({'id': n[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(ws.recv(timeout=90))
            if r.get('id') == n[0]:
                assert 'error' not in r, (m, r['error'])
                return r['result']
    def ev(js):
        r = call('Runtime.evaluate', {'expression': js, 'returnByValue': True, 'awaitPromise': True})
        assert 'exceptionDetails' not in r, r['exceptionDetails']
        return r['result'].get('value')
    try:
        call('Page.enable'); call('Page.addScriptToEvaluateOnNewDocument', {'source': 'window.NQ_E2E = 1'})
        call('Emulation.setDeviceMetricsOverride', {'width': 320, 'height': 568, 'deviceScaleFactor': 2, 'mobile': True}); call('Emulation.setTouchEmulationEnabled', {'enabled': True, 'maxTouchPoints': 1})
        call('Page.navigate', {'url': URL}); t0 = time.time()
        while time.time() - t0 < 90:
            try:
                if ev(READY): break
            except AssertionError: pass
            time.sleep(0.2)
        ev(SETUP); rows = json.loads(ev("__T.sweep()"))['rows']; out = {}
        for root in ('yard', 'page'):
            tall = max((x for x in rows if x['id'].startswith('book ') == (root == 'page')), key=lambda x: x['over2']); aid = tall.get('ask', tall['id'])
            pt = json.loads(ev(f"""(async () => {{ const T = __T, a = T.ASKS.find((x) => x.id === {json.dumps(aid)}); await T.go(a.at);
              TALK.open({'T.y()' if root == 'yard' else 'document.body'}, a.who, [a.l], null, null, {{ ev: true }}); const talk = document.querySelector('.talk'); T.still(talk);
              const k = a.l.opts.findIndex((q) => !q[1]), btn = talk.querySelector(`.talk-opt[data-pick="${{k}}"] .talk-pick`), tapped = T.bring(talk, btn) && T.tap(btn); T.still(talk); talk.scrollTop = 0;
              const why = talk.querySelector('.talk-why');   // dragged from the middle of the screen: on the card
              return JSON.stringify({{ x: innerWidth / 2, y: innerHeight / 2, tapped, over: talk.scrollHeight - talk.clientHeight, whyLow: why ? T.R(why).bottom : null, w: innerWidth }}); }})()"""))
            call('Input.synthesizeScrollGesture', {'x': pt['x'], 'y': pt['y'], 'yDistance': -300, 'gestureSourceType': 'touch', 'speed': 1200}); time.sleep(0.3)
            after = json.loads(ev("""(() => { const T = __T, talk = document.querySelector('.talk'), why = talk.querySelector('.talk-why'), last = [...talk.querySelectorAll('.talk-pick')].pop();
              const o = JSON.stringify({ top: talk.scrollTop, why: Boolean(why) && T.whole(why), last: T.whole(last) }); TALK.close(); return o; })()"""))
            out[root] = dict(pt, **after, id=tall['id'])
    finally:
        ws.close()
    print('      dragged:', {root: (x['id'], x['over']) for root, x in out.items()})
    for root, x in out.items():
        assert x['w'] == 320 and x['tapped'] and x['over'] > 20 and x['whyLow'] > 568, (root, x)   # picked wrong; taller than the screen: why under its foot
        assert x['top'] >= x['over'] - 1 and x['why'] and x['last'], (root, x)   # dragged to its end: why and the last option on the screen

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
                failed += 1; print("FAIL", t.__name__, "-", str(err)[:900])
    finally:
        srv.terminate()
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
