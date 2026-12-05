"""2026-12-03 (docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §10, §6.3; plan Task 7): the cats adopted on 猫島 live in
the yard (#/outside; YCATS, js/71z_yardcats.js). Each is drawn as the island draws it (NEKO.art, side on, its own coat) in an svg.land of its
own — NEKO's nj- CSS for its parts and doings — scaled by the yard's depth (yScale) and layered 300 − Y with the hero and the wares, its button
(PLACE_USE.yard) going along with it. By day each sits at a spot of the yard (the door step, under the tree, the lawn by the path, beside the
mailbox; on the 縁台 asleep, by the pond watching the koi (じーっ), beside the stone lantern and the tanuki while they are put out), strolls to
another now and then. 2026-12-05 (the yard's cats' day): each awake and asleep by turns (never both asleep apart, bar a cuddle), by night as
by day — by night by the door step, asleep in its bed; at rest awake a blink, a look, an ear, its tail now and then; its next thing by its
nature (YCATS.weights): ambles over open lawn, a trot, a wash, 香箱座り, a scratch, the tree clawed, a drink at the pond, a kitten's pounce,
swipe and romp; noses touched, a cuddle, a chase; one sat by the hero standing still; words over them one at a time. As the hero comes out of
the door or home along a way the first of them awake and free comes to him and sits by him (by night too; not with motion reduced). A tap
walks him over and opens its card over a yard backdrop (NADE_ART BG yard): five paws of five, the treat as on the island, the notebook's
family line, and 「またね」 answered by the yard's cat. With motion reduced nothing walks."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
from test_nade import PET, MID
from test_nade_goods import GOODS, BOND
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8845
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=150)[-1]

# the page's helpers (as test_neko_bond.py's): motion reduced (KIT's override; MOTION: as the page has it); to a place at an hour of the world
# in the light of day or night; out(h): out of the house's door into the yard at h
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place, h = 12, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const until = async (f, ms = 10000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(40); return f(); };
  const text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
  const plain = (s) => s.replace(/\\{([^|}]+)\\|[^}]+\\}/g, '$1');
  const card = () => document.querySelector('.nade-card');"""
# a main-course account (as test_nade.py's FRESH) with no yard wares put out; home(...ids): those cats adopted (five paws each, みお met, in
# that order), none for none; wares({ id: [x, y] }): those yard wares had and put out there; out(h): out of the door at h; now(id) and the
# like: the yard's cat as YCATS has it, its layer, its button; apart(id): from the hero; walking(): the hero on the move; finger(el): a finger's
# tap at an element's middle (it must land on it); errs: the page's errors
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm9';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: {}, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: { t9: '2026-11-09' }, on: null }; Object.keys(state.placed).forEach((k) => { if (state.placed[k].w === 'Y') delete state.placed[k]; }); saveState(); DAILY_CACHE = null;
  localStorage.removeItem('nq_wake'); localStorage.removeItem('nq_cruise_force'); localStorage.removeItem('nq_cruise_told'); TOWN.EVENTS = [];
  """ + KIT + """
  const home = (...ids) => { state.neko = defaultState().neko; state.neko.met = todayStr(); ids.forEach((id, i) => { NK.saw(id); Object.assign(state.neko.bond[id], { paws: 5, day: '2000-01-01' }); state.neko.home.push({ id, on: '2026-11-0' + (i + 1) }); }); saveState(); };
  const wares = (o) => { Object.entries(o).forEach(([id, [x, q]]) => { state.owned[id] = 1; state.placed[id] = { w: 'Y', x, y: q }; }); saveState(); };
  const out = async (h = 12, light = 'day') => { yh.X = 0; yh.Y = 150; yh.fromDoor = true; await go('outside', h, light); };
  const now = (id) => YCATS.now(id), btn = (id) => y().querySelector(`.use-btn[data-use="${id}"]`), layer = (id) => { const e = YCATS.el(id); return e && e.ownerSVGElement; };
  const apart = (id) => { const p = YCATS.where(id); return Math.hypot(p[0] - yh.X, p[1] - yh.Y); };
  const door = (id) => { const p = YCATS.where(id); return Math.hypot(p[0] - YCATS.DOOR[0], p[1] - YCATS.DOOR[1]); };
  const walking = () => Boolean(y().querySelector('.yhero.walk, .yhero.run'));
  const still = (ids) => until(() => !walking() && ids.every((id) => now(id) && now(id).pose !== 'walk'), 15000);
  // a stroll asked for as soon as it may go (its doing done, curled up) — to that spot: one there already off elsewhere first; one a stroll of
  // its own takes there meanwhile, there
  const stroll = async (id, to) => { let ok = false, off = Boolean(to) && now(id).spot === to;
    await until(() => { if (ok) return true; if (off) { off = !YCATS.strollNow(id); return false; } if (to && (now(id).spot === to || (now(id).goal && YCATS.spots()[to] && now(id).goal[0] === YCATS.spots()[to].X))) return (ok = true); return (ok = YCATS.strollNow(id, to)); }, 20000); return ok; };
  const finger = (el) => { if (!el) throw new Error('nothing there to tap'); const q = el.getBoundingClientRect(), hit = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2);
    if (!hit || !el.contains(hit)) throw new Error('a finger at its middle lands on ' + (hit ? hit.tagName + '.' + hit.getAttribute('class') : 'nothing'));
    hit.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window })); };
  // the poses a cat goes through from now on, each with its time (ms from now) and the spot it is at then
  const poses = (id) => { const r = [], t0 = performance.now(); let last = null; const tick = () => { const n = now(id); if (n && n.pose + n.spot !== last) { last = n.pose + n.spot; r.push([n.pose, Math.round(performance.now() - t0), n.spot]); } r.timer = setTimeout(tick, 15); }; tick(); return r; };
  const TWO = ['ko1', 'kuro'], errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
  // (fix round 1) boxes on the screen: R(el), touching(a, b) — overlapping by more than half a pixel; lands(el): a finger at its middle lands on
  // it; onPath(id): on the path (LANE) itself; hide(h): the page hidden or shown (as the browser tells YCATS); feet(id): how high its drawing's
  // feet are over the ground at its X, Y (the hero's px: up on a thing, or hopping down off it)
  const R = (e) => e.getBoundingClientRect(), touching = (a, c) => a.left < c.right - 0.5 && c.left < a.right - 0.5 && a.top < c.bottom - 0.5 && c.top < a.bottom - 0.5;
  const lands = (el) => { const q = R(el), hit = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2); return Boolean(hit) && el.contains(hit); };
  const onPath = (id) => { const n = now(id), [c, w] = stripAt(LANE, n.Y); return Math.abs(n.X - c) < w; };
  const hide = (h) => { if (h) Object.defineProperty(document, 'hidden', { value: true, configurable: true }); else delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); };
  const feet = (id) => { const s = layer(id), r = R(s), k = new DOMMatrix(getComputedStyle(s).transform).a, z = r.height / (52 * k), ground = r.top + r.height * 46 / 52 + now(id).lift * z;
    return (ground - R(s.querySelector('.nj-cat')).bottom) / z; };
  // (2026-12-05) once(f): a wait's check kept true once it has been (until asks it again at its end: a thing begun is not begun twice);
  // act(id, key): a thing of its begun as soon as it can be (YCATS.act); doing(id, key): that, or under way of its own already; turn(id): its
  // turn group (its small motions' classes); states(id): its pose, mode, thing and spot from now on, each with its time (ms from now);
  // popsOf(): the words popping up over the yard from now on, each with its time
  const once = (f) => { let ok = false; return () => ok || (ok = Boolean(f())); };
  const act = (id, k, ms = 10000) => until(once(() => YCATS.act(id, k)), ms), turn = (id) => YCATS.el(id).firstElementChild;
  const doing = (id, k, ms = 15000) => until(once(() => YCATS.now(id).act === k || YCATS.act(id, k)), ms);
  const states = (id) => { const r = [], t0 = performance.now(); let last = null; const tick = () => { const n = now(id); if (n) { const s = [n.pose, n.mode, n.act, n.spot].join(); if (s !== last) { last = s; r.push([n.pose, n.mode, n.act, Math.round(performance.now() - t0), n.spot]); } } r.timer = setTimeout(tick, 15); }; tick(); return r; };
  const popsOf = () => { const r = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) r.push([n.textContent, Math.round(performance.now())]); }))).observe(y().querySelector('.yworld'), { childList: true }); return r; };
  """
OVERRIDE = "const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));"
MOTION = FRESH.replace(OVERRIDE, "")   # the cats walk: motion as the page has it
assert OVERRIDE in FRESH and MOTION != FRESH
CATS = ['ko1', 'kuro']

def test_no_cats_until_adopted(b):
    # §10: none adopted, none in the yard — no layer, no button, nowhere; one adopted (こてつ): it alone, drawn and with its button
    r = json.loads(ev(b, "(async () => { " + FRESH + """ home(); await out(12);
      const none = { layers: y().querySelectorAll('svg.land.yc-cat').length, btns: NEKO.ISLE.filter((id) => btn(id)).length, where: YCATS.where('ko1'), el: YCATS.el('ko1'), now: YCATS.now('ko1') };
      home('ko1'); await out(12);
      const one = { layers: y().querySelectorAll('svg.land.yc-cat').length, btns: NEKO.ISLE.filter((id) => btn(id)), where: Boolean(YCATS.where('ko1')), el: Boolean(YCATS.el('ko1')), other: YCATS.where('kuro'), otherEl: YCATS.el('kuro') };
      return JSON.stringify({ none, one, errs }); })()"""))
    assert r['none'] == {'layers': 0, 'btns': 0, 'where': None, 'el': None, 'now': None}, r['none']
    assert r['one'] == {'layers': 1, 'btns': ['ko1'], 'where': True, 'el': True, 'other': None, 'otherEl': None}, r['one']
    assert r['errs'] == [], r['errs']

def test_two_cats_live_in_the_yard(b):
    # §10, §10a: two at home — each in an svg.land of its own with NEKO's nj- classes (its [data-fx] the island's name for it, its nj-cat in a
    # pose of the yard's), drawn NEKO.size × yScale(Y) × one yard factor (the same for both), z-index 300 − Y; 60 px and more apart; on a
    # 390 × 844 phone just out of the door both buttons are in view, over the cat each is for, and a finger at a button's middle lands on it
    js = "(async () => { " + FRESH + """ home('ko1', 'kuro'); await out(12); await wait(200);
      const one = (id) => { const e = YCATS.el(id), s = e.ownerSVGElement, c = e.querySelector('.nj-cat'), [X, Y] = YCATS.where(id), m = new DOMMatrix(getComputedStyle(s).transform), b0 = btn(id),
        r = b0.getBoundingClientRect(), l = s.querySelector('.nj-cat').getBoundingClientRect(), hit = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
        return { land: s.matches('svg.land'), fx: e.dataset.fx, want: NEKO.FX(id), cls: c.getAttribute('class'), ratio: m.a / (NEKO.size(id) * yScale(Y)), z: +getComputedStyle(s).zIndex, zWant: 300 - Math.round(Y),
          inView: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight, hits: Boolean(hit) && b0.contains(hit), over: r.left < l.right && l.left < r.right && r.top < l.bottom && l.top < r.bottom }; };
      const [a, c] = ['ko1', 'kuro'].map((id) => YCATS.where(id));
      return JSON.stringify({ ko1: one('ko1'), kuro: one('kuro'), apart: Math.hypot(a[0] - c[0], a[1] - c[1]), errs }); })()"""
    r = json.loads(b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=120)[-1])
    for id in CATS:
        x = r[id]
        assert x['land'] and x['fx'] == x['want'] and 'nj-cat' in x['cls'].split() and any(p in x['cls'].split() for p in ('nj-sit', 'nj-curl', 'nj-home')), (id, x)
        assert x['z'] == x['zWant'], (id, x)   # 300 − Y, with the hero and the wares
        assert x['inView'] and x['hits'] and x['over'], (id, x)   # its button in view, over it, taking a finger's tap
    assert abs(r['ko1']['ratio'] - r['kuro']['ratio']) < 0.01 and r['ko1']['ratio'] > 1.5, r   # one yard factor: the depth's scale and its own size
    assert r['apart'] >= 60, r
    assert r['errs'] == [], r['errs']

def test_they_stroll_sit_and_curl(b):
    # §10 (the island's doings); 2026-12-05 (the yard's cats' day): a stroll takes クロ from its spot to another of the yard's, walking (its
    # drawing facing its way, its button going along with it); there it sits, awake — it curls up only for a nap, never just for having sat
    # a while (it did 6 s after it sat down before): all along, curled up is asleep (mode nap) and asleep is curled up. Off to sleep, it
    # curls up (where it is, or at a resting spot first) and is asleep (YCATS at a tenth of its pace)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); await still(TWO);
      const S = states('kuro'), track = []; let from = null, went = false; await until(() => went || ((from = now('kuro').spot), (went = YCATS.strollNow('kuro'))), 20000);   // (where it set off from)
      while (now('kuro').pose === 'walk') { const n = now('kuro'), b0 = btn('kuro').getBoundingClientRect(), l = layer('kuro').querySelector('.nj-cat').getBoundingClientRect();
        track.push([n.X, n.Y, n.face, Math.round((b0.left + b0.right) / 2 - (l.left + l.right) / 2)]); await wait(40); }
      const there = now('kuro'); await wait(1500); const slept = await until(once(() => now('kuro').mode === 'nap' || YCATS.act('kuro', 'nap')), 20000); await until(() => now('kuro').pose === 'curl', 15000); await wait(100); clearTimeout(S.timer);   // (asleep of its own meanwhile, or now)
      return JSON.stringify({ went, from, track, there, S, slept, end: now('kuro'), spots: YCATS.spots(), errs }); })()"""))
    t = r['there']
    assert r['went'] and t['spot'] and t['spot'] != r['from'], (r['went'], r['from'], t, r['S'])   # to another spot (from one, or from open lawn)
    sp = r['spots'][t['spot']]
    assert abs(t['X'] - sp['X']) < 0.5 and abs(t['Y'] - sp['Y']) < 0.5, (t, sp)   # at that spot
    assert t['pose'] == 'sit' and t['mode'] == 'up', t   # sat there, awake
    tr = r['track']
    assert len(tr) >= 5 and all(abs(p[3]) <= 14 for p in tr), tr[:8]   # its button with it all the way
    turns = [(tr[i + 5][0] - tr[i][0], tr[i + 5][2]) for i in range(len(tr) - 5) if abs(tr[i + 5][0] - tr[i][0]) > 1 and tr[i][2] == tr[i + 5][2]]
    assert all((dx > 0) == (face > 0) for dx, face in turns), turns   # facing its way (over 0.2 s with no turn in it)
    bad = [e for e in r['S'] if (e[0] == 'curl') != (e[1] == 'nap')]
    assert bad == [], (bad, r['S'])   # curled up only asleep, and asleep only curled up
    assert r['slept'] and r['end']['pose'] == 'curl' and r['end']['mode'] == 'nap', (r['slept'], r['end'])   # off to sleep: curled up
    assert r['errs'] == [], r['errs']

def test_wares_become_spots(b):
    # §10, decision 4: with the 縁台 and the pond put out, こてつ goes up onto the 縁台 (its feet on the seat) — 2026-12-05: there awake, sat;
    # off to sleep there, curled up on it; クロ goes beside the pond and sits watching the koi — 「じーっ」 once as it sits there — and stays
    # sat a while. The 縁台 put away: こてつ comes down and goes to a spot of the yard's. With no 縁台 out, none to go to. (The cat not looked
    # at held still meanwhile: its part given a class — not free, as test_nade.py holds the island's. YCATS at its own pace: no nap nor thing
    # of their own meanwhile)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ engawa: [-250, 70], pond: [260, 60] }); home('ko1', 'kuro'); YCATS.setPace(1); await out(12);
      const hold = (id, on) => YCATS.el(id).classList.toggle('nqt-held', on); hold('ko1', true); await still(TWO);   // (こてつ held from its greeting on: no stroll of its own)
      const keys = Object.keys(YCATS.spots()), P = poses('kuro'), pops = [];
      const seen = new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) pops.push([n.textContent, now('kuro').spot]); }))); seen.observe(y().querySelector('.yworld'), { childList: true });
      const toP = await stroll('kuro', 'pond');
      await until(() => now('kuro').spot === 'pond' && now('kuro').pose !== 'walk', 20000); const byP = now('kuro'); await wait(1600); clearTimeout(P.timer); seen.disconnect();
      await until(() => now('kuro').pose !== 'walk', 15000); if (now('kuro').spot === 'engawa') { await stroll('kuro', 'mailbox'); await until(() => now('kuro').spot === 'mailbox' && now('kuro').pose !== 'walk', 15000); }   // (a stroll of its own took it onto the 縁台: off it)
      hold('ko1', false); hold('kuro', true); const upE = await stroll('ko1', 'engawa'); await until(() => now('ko1').spot === 'engawa' && now('ko1').pose !== 'walk', 20000); await wait(100); const onE = now('ko1');
      const slept = await act('ko1', 'nap', 5000); await until(() => now('ko1').pose === 'curl', 5000); const asleep = now('ko1');
      delete state.placed.engawa; saveState(); yardDraw(y()); await until(() => now('ko1').spot !== 'engawa', 3000); const down = now('ko1'); await still(['ko1']); const after = now('ko1');
      const again = YCATS.strollNow('ko1', 'engawa'), left = Object.keys(YCATS.spots()); hold('kuro', false);
      return JSON.stringify({ keys, upE, onE, slept, asleep, k: yScale(70), toP, byP, P, kp: yScale(60), pops, down, after, again, spots: left, errs, ko1: now('ko1'), kuro: now('kuro') }); })()"""))
    assert r['errs'] == [], r['errs']
    assert {'engawa', 'pond'} <= set(r['keys']), r['keys']
    e, k = r['onE'], r['k']
    assert r['upE'] and e['spot'] == 'engawa' and e['pose'] == 'sit' and e['mode'] == 'up' and e['lift'] > 0, (e, r['upE'], r['kuro'], r['P'][-4:])   # up on it, awake
    s = r['asleep']
    assert r['slept'] and s['spot'] == 'engawa' and s['pose'] == 'curl' and abs(s['lift'] - e['lift']) < 0.01, (r['slept'], s, e)   # asleep up there: curled up on it
    fx, fy = e['X'], e['Y'] + e['lift']
    assert -250 - 104 * k < fx < -250 + 104 * k and 70 + 30 * k < fy < 70 + 72 * k, (fx, fy, k)   # its feet on the 縁台's seat, not on the lawn before it
    p, kp = r['byP'], r['kp']
    assert r['toP'] and p['spot'] == 'pond' and p['lift'] == 0 and 132 * kp < abs(p['X'] - 260) < 132 * kp + 40 and (p['face'] > 0) == (260 > p['X']), p   # beside it, facing it
    at_pond = [e for e in r['P'] if e[2] == 'pond']
    assert at_pond and all(e[0] in ('sit', 'home') for e in at_pond), r['P']   # sat watching: it does not curl up there
    left = next((e[1] for e in r['P'] if e[1] > at_pond[0][1] and e[2] != 'pond'), None)
    assert left is None or left - at_pond[0][1] >= 550, r['P']   # and kept there a while (6 s: 0.6 s at a tenth) before any stroll
    assert [p[0] for p in r['pops'] if p[1] == 'pond'] == ['じーっ'], r['pops']   # じーっ once as it sits there
    assert r['down']['spot'] != 'engawa' and r['down']['lift'] == 0 and r['after']['spot'] in r['spots'] and r['after']['spot'] != 'engawa', r   # off it, to a spot of the yard's
    assert r['again'] is False and 'engawa' not in r['spots'], r
    assert r['errs'] == [], r['errs']

def test_at_night_they_stay_up_by_the_door(b):
    # §10, decision 5; 2026-12-05 (was: both curled up by the door step all night, walking there at 18:00): no going to bed at 18:00 — across
    # it (YCATS at its own pace) neither walks. By night they live on by the door step — at 21:00 both awake, and for a while (at a tenth of
    # its pace) every way either goes ends within 150 px of the step. A nap is in its bed within 80 px of the step, curled up, its button
    # clear of 進屋's and taking a finger's tap; the other stays up meanwhile (never both asleep)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(1); await out(17.9997); await still(TWO); await wait(300);
      const Ps = TWO.map(poses); TOWNEV.clock = { h: 18.0003, day: new Date(2026, 10, 10) }; await wait(2500); Ps.forEach((P) => clearTimeout(P.timer));
      YCATS.setPace(0.1); await out(21, 'night'); await wait(300);
      const first = TWO.map((id) => Object.assign({ door: door(id) }, now(id))), far = [], t0 = Date.now(), D = YCATS.DOOR;
      while (Date.now() - t0 < 4000) { TWO.forEach((id) => { const n = now(id), q = n.goal; far.push([id, Math.round(Math.max(door(id), q ? Math.hypot(q[0] - D[0], q[1] - D[1]) : 0))]); }); await wait(50); }
      const slept = await until(once(() => now('kuro').mode === 'nap' || YCATS.act('kuro', 'nap')), 20000); await until(() => now('kuro').pose === 'curl' && now('kuro').goal === null, 15000); await wait(100);   // (asleep of its own meanwhile, or now)
      const bed = Object.assign({ door: door('kuro'), enter: touching(R(btn('kuro')), R(y().querySelector('.house .enter'))), lands: lands(btn('kuro')), other: YCATS.act('ko1', 'nap'), ko1: now('ko1').mode }, now('kuro'));
      return JSON.stringify({ first, far: far.sort((p, q) => q[1] - p[1]).slice(0, 3), slept, bed, Ps, errs }); })()"""))
    assert all(x['mode'] == 'up' and x['pose'] != 'curl' and x['door'] <= 150 for x in r['first']), r['first']   # awake by the door step
    assert r['far'][0][1] <= 150, r['far']   # every way by the step
    x = r['bed']
    assert r['slept'] and x['pose'] == 'curl' and x['mode'] == 'nap' and str(x['spot']).startswith('bed') and x['door'] < 80, x   # asleep in its bed by the step
    assert not x['enter'] and x['lands'], x   # (fix round 1, Minor 7) its button clear of 進屋's, taking a finger's tap
    assert x['other'] is False and x['ko1'] == 'up', x   # the other stays up
    assert all(e[0] != 'walk' for P in r['Ps'] for e in P), r['Ps']   # no going to bed at 18:00
    assert r['errs'] == [], r['errs']

def test_wares_over_the_beds(b):
    # fix round 1 (Important 1, Minor 7): each bed by night is on open lawn by the door step. The stone lantern put over the step's bed and the
    # tanuki over the lawn's below it (both where 擺設 lets them stand): each cat asleep by night (2026-12-05: one at a time, never both)
    # curls up in its bed within 80 px of the door step, its button clear of the wares (their drawing, their tap) and of 進屋's, a finger at its
    # middle landing on it, the wares' own taps free, the two beds 30 px apart. Put out by night with the yard on the page (擺設, another
    # device: the wares drawn anew), one over a bed: the cat asleep there off to a bed still open, walking there, curled up in it (YCATS at its
    # own pace: no nap of its own between, none run out meanwhile)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ stonelantern: [-40, 170], tanuki: [-55, 140] }); home('ko1', 'kuro'); YCATS.setPace(1); await out(20, 'night'); await wait(400);
      const look = (id) => { const r0 = R(btn(id)), art = R(layer(id).querySelector('.nj-cat')), ws = [...y().querySelectorAll('.yware')];
        return { id, pose: now(id).pose, mode: now(id).mode, spot: now(id).spot, door: door(id), at: YCATS.where(id), ware: ws.filter((w) => touching(r0, R(w))).map((w) => w.dataset.ware), art: ws.filter((w) => touching(art, R(w))).map((w) => w.dataset.ware),
          enter: touching(r0, R(y().querySelector('.house .enter'))), lands: lands(btn(id)) }; };
      const taps = () => [...y().querySelectorAll('.yware')].map((w) => [w.dataset.ware, lands(w)]);
      const sleep = async (id) => { await act(id, 'nap', 20000); await until(() => now(id).pose === 'curl', 15000); await wait(100); const x = look(id); await act(id, 'wake', 5000); await until(() => now(id).act === null && now(id).pose === 'sit', 8000); return x; };
      const put = { cats: [await sleep('ko1'), await sleep('kuro')], taps: taps() };
      delete state.placed.stonelantern; delete state.placed.tanuki; saveState(); yardDraw(y()); await wait(300); await still(TWO);
      await act('ko1', 'nap', 20000); await until(() => now('ko1').pose === 'curl' && now('ko1').goal === null, 15000); const open = YCATS.where('ko1'), P = poses('ko1');
      wares({ stonelantern: [-40, 170] }); yardDraw(y()); await wait(300); await until(() => now('ko1').pose === 'curl' && now('ko1').goal === null, 20000); await wait(100); clearTimeout(P.timer);
      return JSON.stringify({ put, open, moved: [look('ko1')], taps: taps(), P, errs }); })()"""))
    for x in r['put']['cats'] + r['moved']:
        assert x['pose'] == 'curl' and x['mode'] == 'nap' and str(x['spot']).startswith('bed') and x['door'] < 80, x   # asleep in its bed by the door step
        assert x['ware'] == [] and x['art'] == [] and not x['enter'] and x['lands'], x   # clear of the wares and 進屋, its button taking a tap
    assert all(ok for _, ok in r['put']['taps'] + r['taps']), (r['put']['taps'], r['taps'])   # the wares' taps free
    a, c = r['put']['cats'][0]['at'], r['put']['cats'][1]['at']
    assert ((a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2) ** 0.5 >= 30, (a, c)   # 30 px apart
    assert any(e[0] == 'walk' for e in r['P']), r['P']   # the lantern put over its bed: off to another, walking there
    m = r['moved'][0]['at']
    assert ((m[0] - r['open'][0]) ** 2 + (m[1] - r['open'][1]) ** 2) ** 0.5 > 1, (m, r['open'])   # in another bed
    assert r['errs'] == [], r['errs']

def test_every_spot_clear_of_the_taps(b):
    # fix round 2: with the stone lantern, the tanuki and the pond put out low on the lawn (where a cat beside one is drawn biggest), at
    # every spot there is (the yard's own and the one beside each ware) each cat at home — クロ, the biggest of all, and こてつ — has its
    # button, at its own size, clear of every ware's tap, the mailbox's and 進屋's, a finger at its middle landing on it; each ware keeps its
    # spot (moved off, not dropped) and its own tap. (YCATS.setSpot: one put at a spot at once, the other at the spot furthest from it)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ wares({ stonelantern: [-200, 40], tanuki: [60, 40], pond: [260, 60] }); home('ko1', 'kuro'); await out(12); await wait(200);
      const taps = () => [...y().querySelectorAll('.yware')].map((w) => [w.dataset.ware, w]).concat([['mailbox', y().querySelector('.mailbox .mbox')], ['enter', y().querySelector('.house .enter')]]);
      const sp = YCATS.spots(), d = (p, q) => Math.hypot(p.X - q.X, p.Y - q.Y), res = [];
      for (const k of Object.keys(sp)) for (const id of TWO) {
        const other = TWO.find((o) => o !== id), far = Object.keys(sp).filter((q) => q !== k).sort((p, q) => d(sp[q], sp[k]) - d(sp[p], sp[k]))[0];
        YCATS.setSpot(other, far); const ok = YCATS.setSpot(id, k); await wait(40); const r0 = R(btn(id));
        res.push({ k, id, ok, at: YCATS.where(id).map(Math.round), over: taps().filter(([, t]) => touching(r0, R(t))).map(([n]) => n), lands: lands(btn(id)) });
      }
      return JSON.stringify({ keys: Object.keys(sp), res, wareTaps: taps().map(([n, t]) => [n, lands(t)]), errs }); })()"""))
    assert {'door', 'tree', 'lawn', 'mailbox', 'stonelantern', 'tanuki', 'pond'} <= set(r['keys']), r['keys']   # every spot kept
    assert len(r['res']) == 2 * len(r['keys']) and all(x['ok'] for x in r['res']), r['res']
    bad = [x for x in r['res'] if x['over'] or not x['lands']]
    assert bad == [], bad   # each button clear of every tap, taking a finger's
    assert all(ok for _, ok in r['wareTaps']), r['wareTaps']
    assert r['errs'] == [], r['errs']

def test_a_greeter_sits_clear_of_the_mailbox(b):
    # fix round 2: one coming to him from beside the mailbox sits by him where its button is clear of the mailbox's tap and 進屋's — not the
    # nearest seat to it if its button would be over the mailbox there
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.1); await out(12); await still(['kuro']); const set = YCATS.setSpot('kuro', 'mailbox');
      await out(12); await until(() => now('kuro').pose === 'sit' && now('kuro').spot === null && apart('kuro') < 80 && !walking(), 15000); await wait(100); const r0 = R(btn('kuro'));
      return JSON.stringify({ set, g: now('kuro'), apart: apart('kuro'), mbox: touching(r0, R(y().querySelector('.mailbox .mbox'))), enter: touching(r0, R(y().querySelector('.house .enter'))), lands: lands(btn('kuro')), errs }); })()"""))
    assert r['set'] and r['g']['pose'] == 'sit' and r['g']['spot'] is None and r['apart'] < 80, r   # it came to him
    assert not r['mbox'] and not r['enter'] and r['lands'], r   # its button clear of the mailbox's and 進屋's
    assert r['errs'] == [], r['errs']

def test_doings_where_they_rest(b):
    # fix round 1 (Ruling R18; Minors 1, 5); 2026-12-05 (the yard's cats' day): one asleep only stirs in its sleep (an ear, its tail's tip or a
    # resettle) — up on the 縁台 by day, in its bed by night; one awake at a spot plays its own doing in its home pose (decision 2: こてつ bats
    # at its butterfly) and sits again; by the pond, sat watching the koi, だいきち's purr played sat, never curled up (YCATS.doNow: one's doing
    # now, as its own thing would; YCATS at its own pace: a nap watched is long, none runs out meanwhile)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ engawa: [-250, 70], pond: [260, 60] }); home('ko1', 'tora'); YCATS.setPace(1); await out(12); await still(['ko1', 'tora']);
      const hold = (id, on) => YCATS.el(id).classList.toggle('nqt-held', on);
      while (['engawa', 'pond'].includes(now('tora').spot)) { await stroll('tora'); await still(['ko1', 'tora']); }   // (だいきち off the wares' spots: こてつ's, then its own)
      const fxs = (id) => { const r0 = []; new MutationObserver(() => r0.push(YCATS.el(id).getAttribute('class') || '')).observe(YCATS.el(id), { attributes: true, attributeFilter: ['class'] }); return r0; };
      // its doing now, its timers begun anew first (the page hidden and shown: no stroll nor doing of its own meanwhile), one of its own
      // caught playing done first
      const play = async (id, ms = 3000) => { hide(true); hide(false); await until(() => !YCATS.el(id).getAttribute('class'), 4000); const F = fxs(id), P = poses(id); let did = false; await until(() => did || (did = YCATS.doNow(id)), 5000); await wait(ms);
        clearTimeout(P.timer); return { did, fx: F.filter((c) => c), P, end: now(id).pose }; };
      const up = (id) => until(() => { const n = now(id); if (n.mode === 'nap') YCATS.act(id, 'wake'); return n.mode === 'up' && n.act === null && n.pose !== 'walk'; }, 20000);   // (awake and at rest — one on its way to sleep woken once curled up: then held, it stays up)
      await up('tora'); hold('tora', true);   // (だいきち awake, held: こてつ may sleep)
      await stroll('ko1', 'engawa'); await until(() => now('ko1').spot === 'engawa' && now('ko1').pose !== 'walk', 20000); await act('ko1', 'nap'); await until(() => now('ko1').pose === 'curl', 5000); const onE = await play('ko1');
      await up('ko1'); const sp = YCATS.spots(), t = YCATS.where('tora'), to = ['lawn', 'door', 'tree', 'mailbox'].find((k) => sp[k] && Math.hypot(sp[k].X - t[0], sp[k].Y - t[1]) >= 60);
      await stroll('ko1', to); await until(() => now('ko1').spot === to && now('ko1').pose === 'sit' && now('ko1').act === null, 20000); const lawn = await play('ko1');
      await act('ko1', 'nap'); await until(() => now('ko1').pose === 'curl' && now('ko1').goal === null, 15000); hold('ko1', true); hold('tora', false);   // (こてつ asleep, held: だいきち stays up, never both asleep)
      await stroll('tora', 'pond'); await until(() => now('tora').spot === 'pond' && now('tora').pose === 'sit' && now('tora').act === null, 20000); const pond = await play('tora', 3600);
      // (by night: だいきち awake first, held, and put at a spot by the step 110–150 px from it — off こてつ's bed, within 78 px of the step
      // (the door spot is its bed) — then こてつ woken and off to sleep at once; 2026-12-05, the 1.23.0 check: before, だいきち sent to the door
      // spot as night came, or dozing off just then, kept こてつ up, by chance)
      await out(20, 'night'); await wait(300); await up('tora'); hold('tora', true);
      const D = YCATS.DOOR, k1 = YCATS.where('ko1'), sp2 = YCATS.spots(), toD = (s) => Math.hypot(s.X - D[0], s.Y - D[1]);
      const parked = YCATS.setSpot('tora', Object.keys(sp2).find((k) => toD(sp2[k]) >= 110 && toD(sp2[k]) <= 150 && Math.hypot(sp2[k].X - k1[0], sp2[k].Y - k1[1]) >= 60));
      await up('ko1'); await act('ko1', 'nap', 20000); await until(() => now('ko1').pose === 'curl' && now('ko1').goal === null, 15000); const bed = now('ko1').spot; const night = await play('ko1');
      return JSON.stringify({ onE, lawn, pond, night, bed, parked, errs }); })()"""))
    STIR = ('nj-flick', 'nj-twitch', 'nj-settle')
    assert r['parked'], r   # だいきち by the step, off こてつ's bed
    for k in ('onE', 'night'):
        x = r[k]
        assert x['did'] and x['fx'] and x['fx'][0].split()[0] in STIR and all(e[0] == 'curl' for e in x['P']) and x['end'] == 'curl', (k, x)   # a stir in its sleep
    assert str(r['bed']).startswith('bed'), r['bed']   # by night asleep in its bed
    x = r['lawn']
    assert x['did'] and 'nj-bat' in x['fx'][0].split() and [e[0] for e in x['P']][:3] == ['sit', 'home', 'sit'] and x['end'] == 'sit', x   # its doing, then sat again
    x = r['pond']
    assert x['did'] and 'nj-purr' in x['fx'][0].split() and all(e[0] == 'sit' for e in x['P']) and x['end'] == 'sit', x   # purring sat, still sat
    assert r['errs'] == [], r['errs']

def test_gin_walks_off_its_card(b):
    # fix round 1 (Minor 2): ぎん walking off its card (NADE's nj-away on its part in the yard, as on 猫島) gets up and walks off to the
    # yard's spot furthest from the hero (of those open to it: 60 px from the other cat)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('hai', 'kuro'); YCATS.setPace(0.1); await out(12); await still(['hai', 'kuro']); YCATS.el('kuro').classList.add('nqt-held');
      const from = now('hai'), k = YCATS.where('kuro'), far = (s) => Math.hypot(s.X - yh.X, s.Y - yh.Y);
      const want = Object.entries(YCATS.spots()).filter(([key, s]) => key !== from.spot && Math.hypot(s.X - k[0], s.Y - k[1]) >= 60).sort((p, q) => far(q[1]) - far(p[1]))[0][0];
      NADE.open(y(), 'hai', { at: 'yard' }); await until(() => card(), 3000); const P = poses('hai'); NADE.close('left');
      await until(() => now('hai').pose === 'walk', 3000); const walked = now('hai').pose === 'walk'; await until(() => now('hai').pose !== 'walk', 15000); clearTimeout(P.timer);
      return JSON.stringify({ from, want, walked, end: now('hai'), P, hero: [yh.X, yh.Y], errs }); })()"""))
    assert r['walked'] and r['end']['spot'] == r['want'], r   # walked off to the spot furthest from him
    assert r['errs'] == [], r['errs']

def test_down_off_the_engawa_with_a_hop(b):
    # fix round 1 (Minor 3): off the 縁台 こてつ hops down as it hopped up — its drawing from up on the seat down to the lawn over a moment, no
    # drop in one frame — its layer (and so its button) on the ground from its first step (2026-12-05: up there sat, or asleep, curled up)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ engawa: [-250, 70] }); home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); await still(TWO);
      while (now('kuro').spot === 'engawa') { await stroll('kuro'); await still(TWO); } YCATS.el('kuro').classList.add('nqt-held');   // (クロ off the 縁台, then held)
      await stroll('ko1', 'engawa'); await until(() => now('ko1').spot === 'engawa' && now('ko1').pose !== 'walk', 20000); await wait(700);   // (up there, its hop up done: sat, or asleep curled up)
      YCATS.setPace(1); hide(true); hide(false); await wait(100);   // (its timers begun anew at full pace: no stroll of its own before this one)
      const up = { feet: feet('ko1'), lift: now('ko1').lift }, track = []; let went = false; await until(() => went || (went = YCATS.strollNow('ko1')), 5000);
      const t0 = performance.now(); while (performance.now() - t0 < 900) { track.push([Math.round(performance.now() - t0), feet('ko1'), now('ko1').lift, now('ko1').pose]); await new Promise((q) => requestAnimationFrame(q)); }
      return JSON.stringify({ up, went, track, errs }); })()"""))
    up, tr = r['up'], r['track']
    assert r['went'] and up['lift'] > 10 and abs(up['feet'] - up['lift']) < 4, up   # up on the seat
    assert tr[0][1] > 0.7 * up['lift'] and all(e[2] == 0 for e in tr), tr[:4]   # still up as it sets off, its layer on the ground
    steps = [tr[i][1] - tr[i + 1][1] for i in range(len(tr) - 1)]
    assert max(steps) < 0.6 * up['lift'] and any(0.25 * up['lift'] < e[1] < 0.75 * up['lift'] for e in tr), (steps, tr)   # down over a moment, not in a frame
    assert all(abs(e[1]) < 4 for e in tr if e[0] >= 700), tr[-4:]   # on the lawn (its walking legs' feet: a px or two off its X, Y)
    assert r['errs'] == [], r['errs']

def test_one_stopped_on_the_path_goes_on(b):
    # fix round 1 (Minor 4): one stopped on its way on the path — the page hidden meanwhile, or tapped (a finger) — sits there; the page shown
    # again, or its card shut and it free again, it walks off the path to a spot of the yard's at once (not at some stroll later on)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1'); YCATS.setPace(0.1); await out(12); await still(['ko1']);
      const across = async () => { if (now('ko1').spot !== 'mailbox') { await stroll('ko1', 'mailbox'); await until(() => now('ko1').spot === 'mailbox' && now('ko1').pose !== 'walk', 20000); }
        let went = false; await until(() => went || (went = YCATS.strollNow('ko1')), 20000); return until(() => onPath('ko1'), 10000); };
      const hid = { path: await across() }; hide(true); Object.assign(hid, { on: onPath('ko1'), stopped: now('ko1') }); await wait(400); hid.still = now('ko1');
      hide(false); await until(() => now('ko1').pose === 'walk', 1000); hid.walked = now('ko1').pose === 'walk'; await until(() => now('ko1').pose !== 'walk', 15000); hid.end = now('ko1'); hid.off = !onPath('ko1');
      const tap = { path: await across() }; Math.random = () => 0.999; YCATS.setPace(1);   // (no stroll of its own from here on: its timer 45 s off)
      finger(btn('ko1')); Object.assign(tap, { on: onPath('ko1'), stopped: now('ko1') }); await until(() => card(), 8000); tap.card = Boolean(card()); await wait(300); tap.held = now('ko1');
      document.querySelector('.nade-ok').click(); await until(() => now('ko1').pose === 'walk', 12000); tap.walked = now('ko1').pose === 'walk'; await until(() => now('ko1').pose !== 'walk', 15000); tap.end = now('ko1'); tap.off = !onPath('ko1');
      return JSON.stringify({ hid, tap, spots: Object.keys(YCATS.spots()), errs }); })()"""))
    for k in ('hid', 'tap'):
        x = r[k]
        assert x['path'] and x['on'] and x['stopped']['pose'] == 'sit', (k, x)   # stopped on the path, sat
        assert x['walked'] and x['end']['spot'] in r['spots'] and x['off'], (k, x)   # then off to a spot
    h = r['hid']
    assert abs(h['still']['X'] - h['stopped']['X']) < 0.5 and abs(h['still']['Y'] - h['stopped']['Y']) < 0.5, h   # still there while hidden
    t = r['tap']
    assert t['card'] and abs(t['held']['X'] - t['stopped']['X']) < 0.5 and abs(t['held']['Y'] - t['stopped']['Y']) < 0.5, t   # kept there under its card
    assert r['errs'] == [], r['errs']

def test_a_greeting_when_the_hero_comes_out(b):
    # §10, decision 1: out of the door, the first adopted cat that is free comes to him and sits within 80 px, facing him — the other stays
    # where it was; home along the path from the bus stop, the same where he walks in to, and home from the beach (the far path first: it waits
    # for him there). Tapped there (a finger), its card opens awake and 「またね」 has its own doing in the yard (こてつ's bat). 2026-12-05: by
    # night too, one awake comes to him (YCATS at its own pace: none asleep meanwhile)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(1); await out(12); const kuro0 = YCATS.where('kuro'); YCATS.el('kuro').classList.add('nqt-held');   // (held: no stroll of its own meanwhile — one sent to him would be on its way already)
      await until(() => now('ko1').pose === 'sit' && apart('ko1') < 80 && !walking(), 15000); const g = Object.assign({ apart: apart('ko1'), toHim: Math.sign(yh.X - now('ko1').X) }, now('ko1'));
      const kuro = { moved: Math.hypot(YCATS.where('kuro')[0] - kuro0[0], YCATS.where('kuro')[1] - kuro0[1]), apart: apart('kuro') };
      await go('street', 12); yh.arrive = { from: 'street', to: 'yard' }; await go('outside', 12); await until(() => !walking() && now('ko1').pose === 'sit' && apart('ko1') < 80, 15000);
      const lane = Object.assign({ apart: apart('ko1'), hero: [yh.X, yh.Y], toHim: Math.sign(yh.X - now('ko1').X) }, now('ko1'));
      await go('beach', 12); yh.arrive = { from: 'beach', to: 'yard' }; await go('outside', 12); await until(() => !walking() && !y().querySelector('.yhero:is(.out, .climb)') && now('ko1').pose === 'sit' && apart('ko1') < 80, 15000);
      const far = Object.assign({ apart: apart('ko1'), hero: [yh.X, yh.Y], toHim: Math.sign(yh.X - now('ko1').X) }, now('ko1'));
      finger(btn('ko1')); await until(() => card(), 8000); const opened = Object.assign({ at: YCATS.where('ko1'), yard: now('ko1').pose }, NADE.now());
      const fx = []; new MutationObserver(() => fx.push(YCATS.el('ko1').getAttribute('class') || '')).observe(YCATS.el('ko1'), { attributes: true, attributeFilter: ['class'] });
      document.querySelector('.nade-ok').click(); await until(() => fx.some((c) => c.includes('nj-')), 3000);
      await out(21, 'night'); await until(() => !walking() && TWO.some((id) => now(id).act === 'greet' && now(id).pose === 'sit' && apart(id) < 80), 15000);
      const nid = TWO.find((id) => now(id).act === 'greet'), night = nid ? Object.assign({ id: nid, apart: apart(nid), toHim: Math.sign(yh.X - now(nid).X) }, now(nid)) : null;
      return JSON.stringify({ g, kuro, lane, far, opened, fx, night, errs }); })()"""))
    g = r['g']
    assert g['pose'] == 'sit' and g['apart'] < 80 and g['face'] == g['toHim'] and g['spot'] is None, g   # by him, facing him
    assert r['kuro']['moved'] < 0.5, r['kuro']   # the second stays where it was
    l, f = r['lane'], r['far']
    assert l['pose'] == 'sit' and l['apart'] < 80 and l['face'] == l['toHim'] and abs(l['hero'][0] - -11) < 2 and abs(l['hero'][1] - 56) < 2, l
    assert f['pose'] == 'sit' and f['apart'] < 80 and f['face'] == f['toHim'] and abs(f['hero'][0] - -360) < 2 and abs(f['hero'][1] - 120) < 2, f   # home from the beach (the far path first): it waited for him there
    o = r['opened']
    assert o['id'] == 'ko1' and o['asleep'] is False and o['yard'] in ('sit', 'home'), o   # sat (or at its doing): awake in its card
    assert 'nj-bat' in [c for c in r['fx'] if c][0].split(), r['fx']   # its own doing, in the yard
    n = r['night']
    assert n and n['mode'] == 'up' and n['pose'] == 'sit' and n['apart'] < 80 and n['face'] == n['toHim'] and n['spot'] is None, n   # by night too: by him, facing him
    assert r['errs'] == [], r['errs']

def test_a_tap_opens_the_card_over_the_yard(b):
    # §6.3, §10, decision 6 (a phone, 390 × 844, motion reduced): こてつ, curled up at its spot, tapped by a finger — the hero goes over beside
    # it and its card opens over the yard's backdrop (the lawn and the house's wall), asleep as it is drawn there; its paws five of five, a
    # 70 reached earns nothing more (no word, no chime, no print bouncing); 手帳 opens its page with the day it came home; the treat works as on
    # the island (it wakes for it: 15, licked up, +15, one used, its treat for today); 「またね」 by a finger: the card gone and the yard's
    # こてつ stirs (curled: an ear, its tail's tip or a resettle)
    setup = "(async () => { " + FRESH + PET + GOODS + BOND + MID + """ home('ko1', 'kuro'); state.neko.treats.got[kotoDevice()] = 3; saveState(); await out(12); await wait(200);
      window.__t = { at: YCATS.where('ko1'), pose: now('ko1').pose }; return JSON.stringify(window.__t); })()"""
    look = """(async () => { const T = window.__t; await new Promise((q) => setTimeout(q, 200)); const c = document.querySelector('.nade-card'), back = c && c.querySelector('.nade-back');
      const as = (pl) => { const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.innerHTML = NADE_ART.bg(pl); return g.innerHTML; };   // (as the page writes it out)
      return JSON.stringify({ card: Boolean(c), back: back ? back.innerHTML : '', want: as('yard'), isle: as('nekojima'), now: NADE.now(), at: YCATS.where('ko1'), was: T.at, hero: [yh.X, yh.Y],
        prints: NB.prints(), book: Boolean(c && c.querySelector('.nade-book')) }); })()"""
    rest = """(async () => { const wait = (ms) => new Promise((q) => setTimeout(q, ms)), until = async (f, ms = 8000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(40); return f(); };
      const out = {}, R0 = Math.random; Math.random = () => 0.9;   // (no yawn as it wakes: its mouth free for the stick)
      const m0 = NADE.now().mood, t0 = NK.treats(), L = NG.clock(); NG.take('oyatsu'); const c = PT.toC(PT.spotXY('chin')); PT.P('pointerdown', ...c);
      await until(() => NG.at(L, 'perori') !== null, 8000); await wait(30); PT.P('pointerup', ...c); Math.random = R0;
      out.treat = { m0, m1: NADE.now().mood, treats: [t0, NK.treats()], fed: NK.fedToday('ko1'), keys: L.map((e) => e.key) };
      NADE.run('mood', 75); await wait(100); out.r70 = { bond: NADE.now().bond, prints: NB.prints(), word: Boolean(document.querySelector('.nade-bond-label')), sfx: NB.sfx.slice() };
      document.querySelector('.nade-book').click(); await until(() => document.querySelector('.nk-sheet'), 3000); const fam = document.querySelector('.nk-sheet .nk-family');
      out.book = { family: fam ? fam.textContent : '', name: (document.querySelector('.nk-sheet') || {}).textContent || '' }; closeModal(); await until(() => !modalOpen(), 3000);
      window.__fx = []; new MutationObserver(() => window.__fx.push(YCATS.el('ko1').getAttribute('class') || '')).observe(YCATS.el('ko1'), { attributes: true, attributeFilter: ['class'] });
      return JSON.stringify(out); })()"""
    bye = """(async () => { await new Promise((q) => setTimeout(q, 300)); return JSON.stringify({ card: Boolean(document.querySelector('.nade-card')), fx: window.__fx, pose: YCATS.now('ko1').pose, errs: window.__e || [] }); })()"""
    # (fix round 1, Minor 6) a second treat the same day: its slot greyed with あした, a finger's tap on it taking nothing, none used
    again = """(async () => { await new Promise((q) => setTimeout(q, 300)); const b0 = document.querySelector('.nade-slot[data-good="oyatsu"]'), t = b0 && b0.querySelector('.nade-tmr b');
      const take = NADE.run('goods', 'take', 'oyatsu');
      return JSON.stringify({ off: Boolean(b0 && b0.disabled), tmr: t ? t.textContent.trim() : '', held: NADE_GOODS.held(), treats: NK.treats(), fed: NK.fedToday('ko1'), card: Boolean(document.querySelector('.nade-card')) }); })()"""
    res = b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", "window.__e = []; window.addEventListener('error', (e) => window.__e.push(String(e.message))); 1"), ("eval", setup),
                 ("tap", "mid('.use-btn[data-use=\"ko1\"]')"), ("eval", look), ("eval", rest), ("tap", "mid('.nade-slot[data-good=\"oyatsu\"]')"), ("eval", again), ("tap", "mid('.nade-ok')"), ("eval", bye)], timeout=150)
    s, o, x, g, e = json.loads(res[1]), json.loads(res[2]), json.loads(res[3]), json.loads(res[4]), json.loads(res[5])
    assert g == {'off': True, 'tmr': 'あした', 'held': None, 'treats': 2, 'fed': True, 'card': True}, g   # (Minor 6) none the second time
    assert s['pose'] == 'curl', s   # (motion reduced: as it lies at its spot)
    assert o['card'] and o['back'] == o['want'] != o['isle'] and o['now']['id'] == 'ko1' and o['now']['asleep'] is True, {k: v for k, v in o.items() if k not in ('back', 'want', 'isle')}   # over the yard, asleep as drawn there
    assert o['at'] == o['was'] and abs(o['hero'][0] - o['at'][0]) < 60 and abs(o['hero'][1] - o['at'][1]) < 30, o   # he beside it, it held where it was
    assert o['now']['bond'] == 5 and o['prints'] == ['on'] * 5 and o['book'], o
    assert x['r70'] == {'bond': 5, 'prints': ['on'] * 5, 'word': False, 'sfx': []}, x['r70']   # nothing past five
    assert x['book']['family'] and 'こてつ' in x['book']['name'], x['book']   # its page, with the day it came home
    t = x['treat']
    assert t['m0'] == 0 and t['keys'][0] == 'piku' and t['keys'].index('kunkun') < t['keys'].index('perori') and t['m1'] == 30, t   # asleep: woken (15), then +15
    assert t['treats'] == [3, 2] and t['fed'] is True, t
    assert not e['card'] and e['fx'] and e['fx'][0].split()[0] in ('nj-flick', 'nj-twitch', 'nj-settle') and e['pose'] == 'curl', e   # its answer in the yard: a stir
    assert e['errs'] == [], e['errs']

def test_reduced_motion_keeps_them_still(b):
    # §10: with motion reduced they keep still — no greeting as he comes out, no stroll, no doing (YCATS at a twentieth of its pace: its
    # strolls and doings would have come many times over), a stroll asked for refused; at 18:00 both are put at the door step curled up,
    # never walking there
    r = json.loads(ev(b, "(async () => { " + FRESH + """ home('ko1', 'kuro'); YCATS.setPace(0.05); await out(17.9995); await wait(100);
      const look = () => TWO.map((id) => ({ at: YCATS.where(id), pose: now(id).pose, spot: now(id).spot, cls: YCATS.el(id).getAttribute('class') || '', t: layer(id).style.transform }));
      const first = look(); const Ps = TWO.map(poses); await wait(3000); const second = look(); const asked = YCATS.strollNow('ko1');
      TOWNEV.clock = { h: 18, day: new Date(2026, 10, 10) }; await until(() => TWO.every((id) => now(id).pose === 'curl' && door(id) < 80), 6000); Ps.forEach((P) => clearTimeout(P.timer));
      return JSON.stringify({ first, second, asked, end: TWO.map((id) => ({ pose: now(id).pose, door: door(id) })), Ps, errs }); })()"""))
    assert r['first'] == r['second'], (r['first'], r['second'])   # nothing moved, nothing done
    assert all(x['spot'] for x in r['first']), r['first']   # each at a spot of its own: none came to him
    assert r['asked'] is False, r
    assert all(x['pose'] == 'curl' and x['door'] < 80 for x in r['end']), r['end']   # put by the door step at 18:00
    assert all(e[0] != 'walk' for P in r['Ps'] for e in P), r['Ps']   # never walking
    assert r['errs'] == [], r['errs']

def test_a_redraw_keeps_them_where_they_are(b):
    # the yard drawn anew (a minute's tick with who is about changed): each cat drawn where it was, as it was (one at its doing as it was
    # before it) — one on its way at its way's end, sat down — its layer and button in the new yard. (Fix round 1, Minor 6) no greeting
    # again: the one that came to him as he came out, strolled off to a spot meanwhile, stays there as the yard is drawn anew (nor does the
    # other come; none walks the moment after — a stroll's timer begun anew is seconds off). 2026-12-05: at YCATS's own pace (no nap nor thing
    # of their own in the moment watched); one at a thing as before it, sat; awake or asleep as it was
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(1); await out(12); await still(TWO);
      const redraw = async () => { const old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() && y() !== old, 4000); await wait(60); return !old.isConnected; };
      const greeter = TWO.find((id) => now(id).spot === null && apart(id) < 80), sp = YCATS.spots(), o2 = YCATS.where(TWO.find((id) => id !== greeter));
      const far = ['tree', 'mailbox'].find((k) => sp[k] && Math.hypot(sp[k].X - o2[0], sp[k].Y - o2[1]) >= 60); await stroll(greeter, far); await until(() => now(greeter).spot === far && now(greeter).pose !== 'walk', 20000); await still(TWO);
      const off = { greeter, at: now(greeter), apart: apart(greeter) }; const G = TWO.map(poses); off.gone = await redraw(); await wait(1500); G.forEach((P) => clearTimeout(P.timer)); off.P = G; off.after = now(greeter);
      await stroll('kuro'); await still(TWO); TWO.forEach((id) => YCATS.el(id).classList.add('nqt-held'));   // (held: no stroll of its own between this look and the redraw; the new yard's parts are fresh)
      const was = TWO.map((id) => now(id)); const gone = await redraw(); const kept = TWO.map((id) => now(id));
      const drawn = TWO.map((id) => Boolean(YCATS.el(id)) && y().contains(YCATS.el(id)) && Boolean(btn(id)));
      await stroll('kuro'); await wait(150); const to = YCATS.now('kuro').goal; await redraw(); const mid = now('kuro');
      return JSON.stringify({ off, was, gone, kept, drawn, to, mid, errs }); })()"""))
    o = r['off']
    assert o['greeter'] and o['gone'] and o['at']['spot'] and o['apart'] > 80, o   # it came to him, then strolled off to a spot
    assert all(e[0] != 'walk' for P in o['P'] for e in P) and abs(o['after']['X'] - o['at']['X']) < 0.5 and abs(o['after']['Y'] - o['at']['Y']) < 0.5, o   # no greeting again
    assert r['gone'], r
    for a, k in zip(r['was'], r['kept']):
        assert abs(a['X'] - k['X']) < 0.5 and abs(a['Y'] - k['Y']) < 0.5 and a['spot'] == k['spot'], (a, k)   # where it was
        assert k['pose'] == a['pose'] or (a['pose'] not in ('sit', 'curl') and k['pose'] == 'sit'), (a, k)   # as it was (one at its doing or a thing: as before it, sat)
        assert k['mode'] == a['mode'], (a, k)   # awake or asleep as it was (2026-12-05)
    assert r['drawn'] == [True, True], r['drawn']
    m, to = r['mid'], r['to']
    assert to and m['pose'] == 'sit' and abs(m['X'] - to[0]) < 0.5 and abs(m['Y'] - to[1]) < 0.5, (m, to)   # at its way's end, sat down
    assert r['errs'] == [], r['errs']

def test_awake_and_asleep_by_turns(b):
    # 2026-12-05 (the yard's cats' day): each awake a while and then asleep, by turns (YCATS at a fiftieth of its pace: its minutes in
    # seconds) — each goes to sleep and wakes again; never both asleep apart (both asleep only curled up side by side: a cuddle); asleep is
    # curled up, and waking a stretch first. Its nap kept as the yard is drawn anew (curled up where it was, asleep); back after its nap's
    # end, it is awake
    r = json.loads(ev(b, "(async () => { " + MOTION + """ const C = ['ko2', 'kuro']; home(...C); YCATS.setPace(0.02); await out(12); await still(C);
      const log = [], drawn = { ko2: [], kuro: [] }; C.forEach((id) => { const e = layer(id).querySelector('.nj-cat'); new MutationObserver(() => drawn[id].push(e.getAttribute('class') || '')).observe(e, { attributes: true, attributeFilter: ['class'] }); });
      const t0 = performance.now(), flip = { ko2: new Set(), kuro: new Set() }, last = {};   // (watched till each has gone to sleep and woken again, 40 s at most: final review, I-4)
      while (performance.now() - t0 < 40000) { const row = C.map((id) => { const n = now(id); return [n.mode, n.pose, Math.round(n.X), Math.round(n.Y)]; }); log.push(row);
        C.forEach((id, i) => { if (last[id] && last[id] !== row[i][0]) flip[id].add(last[id] + '>' + row[i][0]); last[id] = row[i][0]; });
        if (C.every((id) => flip[id].has('up>nap') && flip[id].has('nap>up'))) break; await wait(25); }
      YCATS.setPace(0.05); for (const id of C) if (now(id).mode === 'nap') await act(id, 'wake', 8000); await until(() => now('kuro').mode === 'up' && now('kuro').act === null, 8000);   // (a nap begun afresh)
      const slept = await act('kuro', 'nap', 15000); await until(() => now('kuro').pose === 'curl' && now('kuro').goal === null, 15000);
      const before = now('kuro'), old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() && y() !== old, 4000); await wait(60); const kept = now('kuro');
      await go('street', 12); await wait(9000); await go('outside', 12); await wait(100); const back = now('kuro');
      return JSON.stringify({ log, drawn, slept, before, kept, back, errs }); })()"""))
    log = r['log']
    for i, id in enumerate(('ko2', 'kuro')):
        ms = [s[i][0] for s in log]
        flips = [(ms[j], ms[j + 1]) for j in range(len(ms) - 1) if ms[j] != ms[j + 1]]
        assert ('up', 'nap') in flips and ('nap', 'up') in flips, (id, flips)   # to sleep, and up again
        bad = [s[i] for s in log if (s[i][0] == 'nap') != (s[i][1] == 'curl')]
        assert not bad, (id, bad[:5])   # asleep is curled up
        seq = [c.split()[1] for c in r['drawn'][id] if len(c.split()) > 1]
        woke = [seq[j + 1] for j in range(len(seq) - 1) if seq[j] == 'nj-curl' and seq[j + 1] != 'nj-curl']
        assert woke and all(w == 'nj-stretch' for w in woke), (id, seq)   # waking: a stretch first
    both = [s for s in log if s[0][0] == 'nap' and s[1][0] == 'nap']
    assert all(((s[0][2] - s[1][2]) ** 2 + (s[0][3] - s[1][3]) ** 2) ** 0.5 <= 31 for s in both), both[:5]   # never both asleep apart (a cuddle: side by side)
    k, k0 = r['kept'], r['before']
    assert r['slept'] and k0['mode'] == 'nap' and k['mode'] == 'nap' and k['pose'] == 'curl' and abs(k['X'] - k0['X']) < 0.5 and abs(k['Y'] - k0['Y']) < 0.5, (k0, k)   # drawn anew: asleep on
    assert r['back']['mode'] == 'up' and r['back']['pose'] != 'curl', r['back']   # back after its nap: awake
    assert r['errs'] == [], r['errs']

def test_they_wander_onto_open_lawn(b):
    # 2026-12-05 (the yard's cats' day): an amble takes one to open lawn 60–150 px off that is no spot of the yard's, a trot 100–200 px off —
    # by day on the lawn about the house (X −100..100, Y 80..210: in sight from the door on a phone), off the path, its button clear of 進屋's
    # and the mailbox's (taking a finger's tap there), 60 px and more from the other cat and where it is going (the hero's figure taking no
    # finger meanwhile: one behind him is not what this is about)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); await still(TWO); y().querySelector('.yhero').style.pointerEvents = 'none';
      const res = [];
      for (let i = 0; i < 6; i++) {
        const id = TWO[i % 2], o = TWO[(i + 1) % 2], k = i % 3 === 2 ? 'dash' : 'amble'; let from = null;
        if (now(id).mode === 'nap') await act(id, 'wake', 8000);   // (one asleep woken first — and woken again if it goes to sleep meanwhile: a noon nap at a tenth runs 6–13 s)
        // (where it sat down read as it sits — its drawing's class changed — before a nap due at a tenth's pace can take it off to a resting spot)
        let started = false, done = null; const mo = new MutationObserver(() => { const n = now(id); if (!started || done || n.pose === 'walk') return; const r0 = R(btn(id));
          done = { n, path: onPath(id), enter: touching(r0, R(y().querySelector('.house .enter'))), mbox: touching(r0, R(y().querySelector('.mailbox .mbox'))), lands: lands(btn(id)) }; });
        mo.observe(layer(id).querySelector('.nj-cat'), { attributes: true, attributeFilter: ['class'] });
        const ok = await until(once(() => { if (now(id).mode === 'nap') YCATS.act(id, 'wake'); from = [now(id).X, now(id).Y]; return (started = YCATS.act(id, k)); }), 40000); if (!ok) { mo.disconnect(); res.push({ id, k, ok }); continue; }
        const g = now(id).goal, on = now(o), apart = Math.min(Math.hypot(g[0] - on.X, g[1] - on.Y), on.goal ? Math.hypot(g[0] - on.goal[0], g[1] - on.goal[1]) : 1e9);
        await until(() => done, 20000); mo.disconnect(); await wait(40); const n = done ? done.n : now(id);
        res.push({ id, k, ok, from, g, off: Math.hypot(g[0] - from[0], g[1] - from[1]), apart, spot: n.spot, at: [n.X, n.Y], path: done && done.path, enter: done && done.enter, mbox: done && done.mbox, lands: done && done.lands });
      }
      return JSON.stringify({ res, errs }); })()"""))
    goals = set()
    for x in r['res']:
        assert x['ok'], x
        lo, hi = (60, 150) if x['k'] == 'amble' else (100, 200)
        X, Y = x['g']
        assert lo - 0.5 <= x['off'] <= hi + 0.5 and -100 <= X <= 100 and 80 <= Y <= 210, x   # so far off, on the lawn about the house
        assert abs(x['at'][0] - X) < 0.5 and abs(x['at'][1] - Y) < 0.5 and x['spot'] is None, x   # there: open lawn, no spot
        assert not x['path'] and not x['enter'] and not x['mbox'] and x['lands'], x   # off the path, its button clear of the taps, taking a finger's
        assert x['apart'] >= 60 - 0.5, x   # 60 px from the other cat and its goal
        goals.add((round(X), round(Y)))
    assert len(r['res']) == 6 and len(goals) >= 5, goals   # here and there, not a few points
    assert r['errs'] == [], r['errs']

def test_small_motions_while_awake(b):
    # 2026-12-05 (the yard's cats' day): at rest awake, now and then a blink, a look one way and back, an ear flicked, its tail swished — each a
    # class a moment on its turn group (yc-blink, yc-look, yc-ear, yc-swish), gone again, its [data-fx] never given one (free, NADE read
    # that); none on its way (but stopped to sniff on an amble), none at another thing, none asleep (YCATS at a fifth of its pace: its own day a
    # while, then sat by the still hero a while — at rest all the while — then off on a stroll, then asleep)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.2); await out(12); await still(['kuro']);
      const rec = [], fxc = [];
      new MutationObserver(() => { const n = now('kuro'); rec.push({ c: (turn('kuro').getAttribute('class') || '').split(' ').filter(Boolean), pose: n.pose, mode: n.mode, act: n.act, t: Math.round(performance.now()) }); }).observe(turn('kuro'), { attributes: true, attributeFilter: ['class'] });
      new MutationObserver(() => fxc.push(YCATS.el('kuro').getAttribute('class') || '')).observe(YCATS.el('kuro'), { attributes: true, attributeFilter: ['class'] });
      await wait(9000); if (now('kuro').mode === 'nap') await act('kuro', 'wake', 8000);   // (its own day a while; then sat by him a while, at rest all the while)
      const sat = await doing('kuro', 'sitby', 15000); await until(() => now('kuro').act === 'sitby' && now('kuro').goal === null, 15000); await wait(5000);
      const walked = await until(once(() => YCATS.strollNow('kuro')), 20000); await until(() => now('kuro').pose !== 'walk', 20000);
      if (now('kuro').mode === 'nap') await act('kuro', 'wake', 8000); const slept = await act('kuro', 'nap', 20000); await until(() => now('kuro').pose === 'curl' && now('kuro').goal === null, 15000);   // (a nap begun afresh)
      const t1 = Math.round(performance.now()); await wait(5000);
      return JSON.stringify({ rec, fxc, sat, walked, slept, t1, end: now('kuro'), errs }); })()"""))
    TIC = ('yc-blink', 'yc-look', 'yc-ear', 'yc-swish')
    rec, starts = r['rec'], []
    for i, x in enumerate(rec):
        prev = set(rec[i - 1]['c']) if i else set()
        starts += [dict(x, tic=c, i=i) for c in x['c'] if c in TIC and c not in prev]
    assert len({s['tic'] for s in starts}) >= 3 and len(starts) >= 4, [(s['tic'], s['pose']) for s in starts]   # its small motions, of several kinds
    assert all(any(s['tic'] not in x['c'] for x in rec[s['i'] + 1:]) for s in starts), starts[-2:]   # each a moment: gone again
    rest = lambda s: s['mode'] == 'up' and ((s['pose'] == 'sit' and s['act'] in (None, 'sitby', 'greet')) or (s['pose'] == 'loaf' and s['act'] == 'loaf') or (s['pose'] == 'walk' and 'yc-halt' in s['c']))
    bad = [s for s in starts if not rest(s)]
    assert bad == [], bad[:4]   # at rest awake only: none on its way (but stopped to sniff), none at another thing, none asleep
    assert r['sat'] and r['walked'] and r['slept'] and r['end']['mode'] == 'nap' and not [s for s in starts if s['t'] > r['t1']], (r['sat'], r['walked'], r['slept'], r['end'])   # asleep a while: none
    assert not any('yc-' in c for c in r['fxc']), r['fxc']   # its [data-fx] never given one
    assert r['errs'] == [], r['errs']

def test_each_cat_by_its_nature(b):
    # 2026-12-05 (the yard's cats' day; YCATS.weights: its wants now, WANT's with every condition): おもち washes most (its own most, and the
    # most of all); みかん belly up its own most by day, more at midday, never by night; the kittens pounce (where they face open lawn), romp
    # and swipe — the grown cats never; ぎん never starts a nose touch nor a cuddle, nor is one curled up beside it; clawing waits for the
    # trunk to be free of the other cat, a drink for a pond put out
    r = json.loads(ev(b, "(async () => { " + MOTION + """ YCATS.setPace(1); const W = {}, P = {}, mid = {};
      const two = async (a, c, h = 12, light = 'day') => { home(a, c); await out(h, light); await still([a, c]); };
      for (const [a, c] of [['shiro', 'chatora'], ['kuro', 'mike'], ['tora', 'hai'], ['ko1', 'ko2'], ['ko3', 'kuro']]) { await two(a, c); W[a] = W[a] || YCATS.weights(a); W[c] = W[c] || YCATS.weights(c); }
      for (const id of ['ko1', 'ko2', 'ko3']) { await two(id, 'kuro'); YCATS.el('kuro').classList.add('nqt-held'); P[id] = 0;
        for (let i = 0; i < 12 && !P[id]; i++) { P[id] = YCATS.weights(id).pounce; if (!P[id]) { if (!(await act(id, 'dash', 3000))) await act(id, 'amble', 10000); await still([id]); } } }   // (where it faces open lawn: a trot or two on)
      await two('chatora', 'kuro', 9); mid.am = YCATS.weights('chatora'); await out(13); mid.noon = YCATS.weights('chatora'); await out(21, 'night'); mid.night = YCATS.weights('chatora');
      await two('kuro', 'ko1'); YCATS.el('ko1').classList.add('nqt-held'); YCATS.setSpot('ko1', 'mailbox'); const clawFree = YCATS.weights('kuro').claw; YCATS.setSpot('ko1', 'tree'); const clawTaken = YCATS.weights('kuro').claw;
      const dry = YCATS.weights('kuro').drink; YCATS.setSpot('ko1', 'mailbox'); wares({ pond: [260, 60] }); yardDraw(y()); await wait(300); const wet = YCATS.weights('kuro').drink;
      await two('kuro', 'hai'); const hai = YCATS.weights('hai'); await act('hai', 'nap', 15000); await until(() => now('hai').pose === 'curl' && now('hai').goal === null, 15000); const toHai = YCATS.weights('kuro').cuddle;
      await two('kuro', 'mike'); YCATS.setSpot('mike', 'lawn'); await act('mike', 'nap', 15000); await until(() => now('mike').pose === 'curl' && now('mike').goal === null, 15000); const toMike = YCATS.weights('kuro').cuddle;   // (asleep on the lawn: room beside it)
      return JSON.stringify({ W, P, mid, clawFree, clawTaken, dry, wet, hai, toHai, toMike, errs }); })()"""))
    W = r['W']
    s = W['shiro']
    assert s['groom'] == max(s.values()) and all(s['groom'] > W[i]['groom'] for i in W if i != 'shiro'), (s, {i: W[i]['groom'] for i in W})   # おもち washes most
    c = W['chatora']
    assert c['belly'] == max(c.values()) and c['belly'] > 0, c   # みかん: belly up its own most by day
    m = r['mid']
    assert m['am']['belly'] == max(m['am'].values()) and 0 < m['am']['belly'] < m['noon']['belly'] and m['night']['belly'] == 0, m   # its most at 9 too, more at midday, never by night
    for id in ('ko1', 'ko2', 'ko3'):
        assert W[id]['romp'] > 0 and r['P'][id] > 0 and W[id]['belly'] == 0, (id, W[id], r['P'])   # a kitten pounces and romps
    assert W['ko1']['swipe'] > 0 and W['ko2']['swipe'] > 0 and r['P']['ko2'] > r['P']['ko1'] > r['P']['ko3'], (W['ko1'], W['ko2'], r['P'])   # and swipes; あずき pounces most
    for id in ('tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai'):
        assert W[id]['pounce'] == W[id]['romp'] == W[id]['swipe'] == 0, (id, W[id])   # a grown cat never
    assert r['hai']['nose'] == 0 and r['hai']['cuddle'] == 0 and r['toHai'] == 0 and r['toMike'] > 0, (r['hai'], r['toHai'], r['toMike'])   # ぎん: none of it
    assert r['clawFree'] > 0 and r['clawTaken'] == 0, (r['clawFree'], r['clawTaken'])   # the trunk free of the other cat
    assert r['dry'] == 0 and r['wet'] > 0, (r['dry'], r['wet'])   # a pond put out
    assert r['errs'] == [], r['errs']

def test_claw_at_the_tree(b):
    # 2026-12-05 (§5): クロ clawing the yard's tree (a 390 × 844 phone, the hero a little way toward it): over to the trunk, stood at the lawn's
    # top just before it, facing it, in its claw pose (ガリガリ over it), its paws over the trunk on the screen; then sat there. A finger on
    # the tree's crown still lands on the tree, and one at the middle of クロ's button on クロ. (The screen review) only while the trunk is in
    # sight: from the door, where it is just past the screen's left side, クロ does not go to it
    js = "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.5); await out(12); await still(['kuro']); const fromDoor = YCATS.weights('kuro').claw, camAt = ycam.x;
      yh.X = -40; yh.Y = 150; yh.fromDoor = false; await go('outside', 12); await still(['kuro']); const seen = popsOf();
      const ok = await doing('kuro', 'claw'); await until(() => now('kuro').pose === 'claw', 15000); await wait(150);
      const n = Object.assign({ s: NEKO.size('kuro') * yScale(now('kuro').Y) * 2.85 }, now('kuro')), tb = R(y().querySelector('[data-fx="ytree"] .trunk')), paws = [...layer('kuro').querySelectorAll('.nj-paw')].map(R);
      const cr = R(y().querySelector('[data-fx="ytree"] .crown')), tree = y().querySelector('.use-btn[data-use="tree"]'), hit = document.elementFromPoint((cr.left + cr.right) / 2, cr.top + cr.height * 0.4);
      const res = { ok, n, trunk: [tb.left, tb.top, tb.right, tb.bottom], paws: paws.map((q) => [q.left, q.top, q.right, q.bottom]), crown: Boolean(hit) && tree.contains(hit), cat: lands(btn('kuro')), seen, fromDoor, camAt, vw: innerWidth };
      await until(() => now('kuro').pose === 'sit', 6000); res.after = now('kuro'); res.errs = errs; return JSON.stringify(res); })()"""
    r = json.loads(b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=150)[-1])
    assert r['fromDoor'] == 0 and abs(r['camAt']) < 20, (r['fromDoor'], r['camAt'])   # from the door the trunk is out of sight: not clawed
    n = r['n']
    assert r['ok'] and n['pose'] == 'claw' and n['act'] == 'claw' and abs(n['Y'] - 210) < 0.5 and abs(abs(n['X'] + 131) - 13.3 * n['s']) < 0.5, (r['ok'], n)   # at the lawn's top just before it, its paws (13.3 of its units ahead) at the trunk's middle
    assert (n['face'] > 0) == (n['X'] < -131), n   # facing the trunk
    t = r['trunk']
    assert len(r['paws']) == 2 and all(p[0] < t[2] and t[0] < p[2] and p[1] < t[3] and t[1] < p[3] for p in r['paws']), (r['paws'], t)   # both paws over the trunk on the screen
    assert 'ガリガリ' in [p[0] for p in r['seen']], r['seen']
    assert r['crown'] and r['cat'], r   # a finger on the crown: the tree; at the middle of its button: クロ
    a = r['after']
    assert a['pose'] == 'sit' and abs(a['X'] - n['X']) < 0.5 and abs(a['Y'] - n['Y']) < 0.5, a   # then sat there
    assert r['errs'] == [], r['errs']

def test_touched_on_its_way_to_sleep_it_naps_again(b):
    # final review, I-1: by night クロ (at a twentieth of its pace) goes off to sleep of its own — its way to its bed by the step caught, a
    # finger put on it there (it stops and sits); then, once free, it goes to sleep again (before: it stayed up the rest of the visit)
    js = "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.05); await out(21, 'night'); await still(['kuro']);
      if (now('kuro').mode === 'nap') await act('kuro', 'wake', 8000); await until(() => now('kuro').mode === 'up' && now('kuro').act === null, 8000); YCATS.setSpot('kuro', 'tree');
      let caught = null; const t0 = performance.now(); while (performance.now() - t0 < 40000) { const n = now('kuro'); if (n.act === 'doze' && n.pose === 'walk') { caught = n; break; } await wait(5); }
      const b = btn('kuro'); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, pointerId: 7 })); b.dispatchEvent(new PointerEvent('pointercancel', { bubbles: true, pointerId: 7 }));
      const stopped = now('kuro'), slept = await until(() => now('kuro').mode === 'nap', 20000);
      return JSON.stringify({ caught, stopped, slept, n: now('kuro'), errs }); })()"""
    r = json.loads(b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=150)[-1])
    assert r['caught'] and r['caught']['goal'], r   # on its own way to sleep
    assert r['stopped']['pose'] == 'sit' and r['stopped']['act'] is None and r['stopped']['goal'] is None and r['stopped']['mode'] == 'up', r['stopped']   # stopped by the finger
    assert r['slept'] and r['n']['pose'] == 'curl', r['n']   # and asleep again later
    assert r['errs'] == [], r['errs']

def test_a_bed_taken_by_the_other(b):
    # final review, I-2: by night クロ sat (香箱座り) on こてつ's bed (the door step's spot: the first home's bed) — こてつ does not go to sleep
    # over it, nor anywhere else; クロ gone off, it goes to sleep in its bed, 30 px and more from クロ
    js = "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(1); await out(21, 'night'); await still(['ko1', 'kuro']);
      const ready = async (id) => { if (now(id).mode === 'nap') await act(id, 'wake', 8000); return until(() => now(id).mode === 'up' && now(id).act === null && now(id).pose === 'sit', 10000); };
      await ready('ko1'); await ready('kuro'); YCATS.setSpot('ko1', 'mailbox'); YCATS.setSpot('kuro', 'door'); await wait(50);
      const lf = await act('kuro', 'loaf', 5000), taken = await act('ko1', 'nap', 3000), mid = now('ko1');
      YCATS.setSpot('kuro', 'tree'); await wait(50); const free = await act('ko1', 'nap', 8000); await until(() => now('ko1').pose === 'curl' && now('ko1').goal === null, 15000);
      const a = now('ko1'), c = now('kuro'); return JSON.stringify({ lf, taken, mid, free, ko1: a, kuro: c, apart: Math.hypot(a.X - c.X, a.Y - c.Y), door: YCATS.spots().door, errs }); })()"""
    r = json.loads(b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=150)[-1])
    assert r['lf'] and not r['taken'] and r['mid']['mode'] == 'up' and r['mid']['act'] is None and r['mid']['goal'] is None, r   # its bed taken: up still, not on its way
    k, d = r['ko1'], r['door']
    assert r['free'] and k['mode'] == 'nap' and k['pose'] == 'curl' and abs(k['X'] - d['X']) < 0.5 and abs(k['Y'] - d['Y']) < 0.5, (k, d)   # then asleep in its bed
    assert r['apart'] >= 30, r['apart']
    assert r['errs'] == [], r['errs']

def test_weights_ask_the_hour_a_few_times(b):
    # final review, I-3: a cat's wants now (YCATS.weights, every 8–20 s for each cat at rest) ask the town's hour a few times, not once for each
    # bit of lawn looked at — on a phone's own clock (no test clock) each asking builds a date format (2,017 asks a time before: 40 ms)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(1); await out(12); await still(['ko1', 'kuro']);
      TOWNEV.clock = null; const real = TOWNEV.now; let calls = 0; TOWNEV.now = function () { calls++; return real.apply(this, arguments); };
      const w = YCATS.weights('kuro'); TOWNEV.now = real; const t0 = performance.now(); for (let i = 0; i < 20; i++) YCATS.weights('kuro'); const ms = (performance.now() - t0) / 20;
      return JSON.stringify({ calls, w: Boolean(w), ms, errs }); })()"""))
    assert r['w'] and 0 < r['calls'] <= 20, r   # a few asks
    assert r['ms'] < 8, r   # (0.25 ms on a desktop; 41.5 before)
    assert r['errs'] == [], r['errs']

def test_words_only_on_the_screen(b):
    # 2026-12-05 (the screen review): words over a cat only while they fit on the screen — on a 390 × 844 phone with the hero off to the
    # right, ぎん under the tree (off the screen's left side) scratches with no カキカキ over it; with him back to the left (the yard drawn anew,
    # ぎん kept where it was), in sight, the same scratch has it (YCATS at a fifth of its pace: 1.2 s between words)
    js = "(async () => { " + MOTION + """ home('hai'); YCATS.setPace(0.2); yh.X = 110; yh.Y = 150; yh.fromDoor = false; await go('outside', 12); await still(['hai']);
      const ready = async () => { if (now('hai').mode === 'nap') await act('hai', 'wake', 8000); return until(() => now('hai').mode === 'up' && now('hai').act === null && now('hai').pose === 'sit', 10000); };
      const box = () => { const q = R(layer('hai').querySelector('.nj-cat')); return [Math.round(q.left), Math.round(q.right)]; };
      await ready(); YCATS.setSpot('hai', 'tree'); await wait(100); let seen = popsOf(); const off = box(), s1 = await act('hai', 'scratch', 6000);
      await until(() => now('hai').pose !== 'scratch', 4000); await wait(300); const offPops = seen.slice(), offNow = now('hai');
      yh.X = -40; yh.Y = 150; yh.fromDoor = false; await go('outside', 12); await still(['hai']); await wait(1300); await ready(); seen = popsOf();
      const on = box(), s2 = await act('hai', 'scratch', 6000); await until(() => seen.some((p) => p[0] === 'カキカキ'), 3000);
      return JSON.stringify({ off, s1, offPops, offNow, on, s2, onPops: seen, vw: innerWidth, errs }); })()"""
    r = json.loads(b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=150)[-1])
    assert r['off'][1] < 0 and r['s1'] and r['offNow']['spot'] == 'tree', r   # off the screen's left side, scratching there
    assert 'カキカキ' not in [p[0] for p in r['offPops']], r['offPops']   # no words over it there
    assert 0 <= r['on'][0] and r['on'][1] <= r['vw'] and r['s2'], r   # in sight
    assert 'カキカキ' in [p[0] for p in r['onPops']], r['onPops']
    assert r['errs'] == [], r['errs']

def test_drink_at_the_pond(b):
    # 2026-12-05 (§5): no pond out, no drink; with the pond put out, クロ goes for a drink — at its spot beside the pond's end, facing it,
    # lapping (drink: its tongue out, nj-tongue), stepped up to its edge as it laps (its tongue over the pond, drawn over it), ピチャピチャ over
    # it; then sat there
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.5); await out(12); await still(['kuro']);
      const none = YCATS.weights('kuro').drink; wares({ pond: [200, 60] }); yardDraw(y()); await wait(300); const seen = popsOf();
      const ok = await doing('kuro', 'drink'); await until(() => now('kuro').pose === 'drink', 20000); await wait(600);
      const n = now('kuro'), sp = YCATS.spots().pond, tongue = layer('kuro').querySelectorAll('.nj-tongue').length, pw = y().querySelector('.yware[data-ware="pond"]');
      const wet = touching(R(layer('kuro').querySelector('.nj-tongue')), R(pw)), over = +getComputedStyle(layer('kuro')).zIndex > +getComputedStyle(pw).zIndex;
      await until(() => now('kuro').pose === 'sit', 8000); await wait(600);
      return JSON.stringify({ none, ok, n, sp, tongue, wet, over, seen, after: now('kuro'), back: touching(R(layer('kuro').querySelector('.nj-cat')), R(pw)), errs }); })()"""))
    n, sp = r['n'], r['sp']
    assert r['none'] == 0, r['none']   # no pond, no drink
    assert r['ok'] and n['pose'] == 'drink' and n['spot'] == 'pond' and abs(n['X'] - sp['X']) < 0.5 and abs(n['Y'] - sp['Y']) < 0.5, (n, sp)   # at its spot
    assert (n['face'] > 0) == (200 > n['X']) and r['tongue'] == 1, (n, r['tongue'])   # facing it, lapping
    assert r['wet'] and r['over'] and not r['back'], r   # its tongue over the pond, drawn over it; back off it as it sits
    assert 'ピチャピチャ' in [p[0] for p in r['seen']], r['seen']
    assert r['after']['pose'] == 'sit' and r['after']['spot'] == 'pond', r['after']   # then sat there
    assert r['errs'] == [], r['errs']

def test_scratch_and_loaf(b):
    # 2026-12-05: a scratch — its hind foot at its ear (scratch, nj-hind) 2 s, カキカキ over it, then sat; 香箱座り (loaf) a while, its small
    # motions going on meanwhile (a blink, a look, an ear, its tail), then sat again (YCATS at a fifth of its pace)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('hai'); YCATS.setPace(0.2); await out(12); await still(['hai']); const seen = popsOf(), S = states('hai');
      if (now('hai').mode === 'nap') await act('hai', 'wake', 8000);   // (one asleep woken first)
      const sc = await doing('hai', 'scratch'), scr = { pose: now('hai').pose, hind: layer('hai').querySelectorAll('.nj-hind').length }; await until(() => now('hai').pose === 'sit', 5000);
      const tics = []; new MutationObserver(() => { const c = turn('hai').getAttribute('class') || ''; if (/yc-(blink|look|ear|swish)/.test(c)) tics.push([c, now('hai').pose]); }).observe(turn('hai'), { attributes: true, attributeFilter: ['class'] });
      if (now('hai').mode === 'nap') await act('hai', 'wake', 8000); const lf = await doing('hai', 'loaf'), loaf = now('hai'); await until(() => now('hai').pose !== 'loaf', 20000); clearTimeout(S.timer);
      return JSON.stringify({ sc, scr, seen, lf, loaf, tics, after: now('hai'), S, errs }); })()"""))
    assert r['sc'] and r['scr'] == {'pose': 'scratch', 'hind': 1}, r['scr']   # its hind foot at its ear
    assert 'カキカキ' in [p[0] for p in r['seen']], r['seen']
    S = r['S']
    k = next(i for i, e in enumerate(S) if e[0] == 'scratch')
    assert S[k + 1][0] == 'sit' and 300 <= S[k + 1][3] - S[k][3] <= 700, S[k:k + 2]   # 2 s (0.4 s), then sat
    assert r['lf'] and r['loaf']['pose'] == 'loaf' and r['loaf']['act'] == 'loaf', r['loaf']
    assert len([t for t in r['tics'] if t[1] == 'loaf']) >= 2, r['tics']   # its small motions going on as it lies so
    assert r['after']['pose'] == 'sit', r['after']   # then sat again
    assert r['errs'] == [], r['errs']

def test_two_cats_together(b):
    # 2026-12-05 (§4): noses — ミケ over to sit 24–30 px from クロ, the two turned to each other (sat, each its tail on its far side), both
    # heads leaned in toward the other (yc-nose); curled up together — クロ asleep, ミケ over to curl up 26–30 px beside it, both asleep and
    # curled up side by side (the one time), ミケ waking first; ぎん approached for a nose touch turns away (nj-snub) and ambles off 100 px
    # and more; a kitten's chase — the other off at a trot, the kitten trotting after it a moment on (0.4 s), sat 30 px from it, facing it
    r = json.loads(ev(b, "(async () => { " + MOTION + """
      const rec = (ids) => { const r0 = []; ids.forEach((id) => [turn(id), layer(id).querySelector('.nj-cat'), YCATS.el(id)].forEach((e, k) => new MutationObserver(() => r0.push([id, k, e.getAttribute('class') || '', Math.round(performance.now())])).observe(e, { attributes: true, attributeFilter: ['class'] }))); return r0; };
      // (each part begun with both awake and at no thing: the hero nudged — one sat by him goes on with its day, and none comes for a while —
      // one asleep woken: ぎん's 20 s by him at half the pace outlasted a 15 s ask)
      const calm = async (ids) => { yh.X += 0.25; await wait(320); for (const id of ids) if (now(id).mode === 'nap') await act(id, 'wake', 8000);
        await until(() => ids.every((id) => now(id).mode === 'up' && now(id).act === null), 12000); };
      home('mike', 'kuro'); YCATS.setPace(0.5); await out(12); await still(['mike', 'kuro']); await calm(['mike', 'kuro']);
      const nosed = await doing('mike', 'nose'), leant = await until(() => turn('mike').classList.contains('yc-nose') && turn('kuro').classList.contains('yc-nose'), 15000);
      const nose = { nosed, leant, m: now('mike'), k: now('kuro') };
      YCATS.setPace(0.1); await until(() => now('mike').act === null && now('kuro').act === null, 8000); await act('kuro', 'nap', 15000); await until(() => now('kuro').pose === 'curl' && now('kuro').goal === null, 15000);
      const cud = await doing('mike', 'cuddle'); await until(() => now('mike').pose === 'curl' && now('mike').goal === null, 15000); const both = [now('mike'), now('kuro')];
      await until(() => now('mike').mode === 'up' || now('kuro').mode === 'up', 15000); const first = { mike: now('mike').mode, kuro: now('kuro').mode };
      home('kuro', 'hai'); YCATS.setPace(0.5); await out(12); await still(['kuro', 'hai']); await calm(['kuro', 'hai']); const H = rec(['hai']);
      const toHai = await doing('kuro', 'nose'); await until(() => H.some((e) => e[1] === 2 && e[2].includes('nj-snub')), 15000); const h0 = YCATS.where('hai');
      await until(() => now('hai').act === 'amble', 5000); const hg = now('hai').goal; await until(() => now('hai').pose !== 'walk', 20000);
      const gin = { toHai, snub: H.some((e) => e[1] === 2 && e[2].includes('nj-snub')), off: hg && Math.hypot(hg[0] - h0[0], hg[1] - h0[1]), hai: now('hai') };
      home('ko2', 'kuro'); YCATS.setPace(0.5); await out(12); await still(['ko2', 'kuro']); await calm(['ko2', 'kuro']); const Q = rec(['ko2', 'kuro']);
      const ch = await doing('ko2', 'chase'), kg = now('kuro').goal; await wait(400); await still(['ko2', 'kuro']);
      const trot = (id) => (Q.find((e) => e[0] === id && e[1] === 1 && e[2].includes('nj-trot')) || [])[3] || null;
      const chase = { ch, kg, ko2: now('ko2'), kuro: now('kuro'), trots: [trot('kuro'), trot('ko2')] };
      return JSON.stringify({ nose, cud, both, first, gin, chase, errs }); })()"""))
    x = r['nose']
    m, k = x['m'], x['k']
    assert x['nosed'] and x['leant'], x   # both heads leaned in
    assert 24 - 0.5 <= abs(m['X'] - k['X']) <= 30 + 0.5 and abs(m['Y'] - k['Y']) < 0.5, x   # sat 24–30 px from it
    assert m['face'] == (-1 if k['X'] > m['X'] else 1) and k['face'] == -m['face'], x   # turned to each other: each its tail on its far side
    a, c = r['both']
    assert r['cud'] and a['mode'] == c['mode'] == 'nap' and a['pose'] == c['pose'] == 'curl' and 26 - 0.5 <= abs(a['X'] - c['X']) <= 30 + 0.5 and abs(a['Y'] - c['Y']) < 0.5, r['both']   # both asleep side by side
    assert r['first'] == {'mike': 'up', 'kuro': 'nap'}, r['first']   # the one come to it wakes first
    g = r['gin']
    assert g['toHai'] and g['snub'] and g['off'] and g['off'] >= 100 - 0.5, g   # ぎん turns away and ambles off
    q = r['chase']
    assert q['ch'] and q['kg'] and abs(q['kuro']['X'] - q['kg'][0]) < 0.5, q   # the other off to where it ran
    t0, t1 = q['trots']
    assert t0 and t1 and 150 <= t1 - t0 <= 600, q['trots']   # both at a trot, the kitten 0.4 s (0.2 s) after it
    d = ((q['ko2']['X'] - q['kuro']['X']) ** 2 + (q['ko2']['Y'] - q['kuro']['Y']) ** 2) ** 0.5
    dx = q['kuro']['X'] - q['ko2']['X']
    assert 29 <= d <= 31 and (abs(dx) < 1 or q['ko2']['face'] == (1 if dx > 0 else -1)), (d, q)   # sat 30 px from it, facing it (straight behind or before it: either way)
    assert r['errs'] == [], r['errs']

def test_one_comes_to_sit_by_the_still_hero(b):
    # 2026-12-05 (§4): the hero stood still 8 s in the yard (not walking, no card open) — not before — ミケ comes over and sits by him (one of
    # the seats about him greet's), facing him, and meows (yc-meow); the other does not come too (never both); it stays while he stands, and
    # as he walks it goes on with its day, not sat by him any more (YCATS at a tenth of its pace)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ const C = ['mike', 'kuro']; home(...C); YCATS.setPace(0.1); yh.X = 60; yh.Y = 110; yh.fromDoor = false; await go('outside', 12); await still(C);
      const early = YCATS.act('mike', 'sitby'), meow = []; new MutationObserver(() => meow.push(turn('mike').getAttribute('class') || '')).observe(turn('mike'), { attributes: true, attributeFilter: ['class'] });
      if (now('mike').mode === 'nap') await act('mike', 'wake', 8000);   // (one asleep woken first)
      const came = await doing('mike', 'sitby', 15000); await until(() => now('mike').goal === null && now('mike').pose === 'sit', 15000); await wait(100);   // (asked as soon as he has stood still 8 s: 0.8 s)
      const by = Object.assign({ apart: apart('mike'), dY: now('mike').Y - yh.Y, toHim: Math.sign(yh.X - now('mike').X), other: YCATS.weights('kuro').sitby, otherAct: YCATS.act('kuro', 'sitby') }, now('mike'));
      await wait(1500); const stays = now('mike'); yHeroWalk(y(), [yh.X + 120, yh.Y]); await until(() => now('mike').act !== 'sitby', 3000); const left = now('mike');
      return JSON.stringify({ early, came, by, stays, left, meow, errs }); })()"""))
    assert r['early'] is False, r['early']   # not before he has stood still 8 s
    x = r['by']
    assert r['came'] and x['act'] == 'sitby' and x['pose'] == 'sit' and x['face'] == x['toHim'], x   # by him, facing him
    assert 45.5 <= x['apart'] <= 48 and round(abs(x['dY'])) in (0, 26), x   # at one of the seats about him (greet's)
    assert x['other'] == 0 and x['otherAct'] is False, x   # never both
    assert any('yc-meow' in c for c in r['meow']), r['meow']   # ミケ meows
    s = r['stays']
    assert s['act'] == 'sitby' and abs(s['X'] - x['X']) < 0.5 and abs(s['Y'] - x['Y']) < 0.5, s   # there while he stands
    assert r['left']['act'] != 'sitby', r['left']   # as he walks, on with its day
    assert r['errs'] == [], r['errs']

def test_one_pop_at_a_time(b):
    # 2026-12-05 (§6): words over the cats one at a time in the yard, 6 s and more apart — ぎん's scratch with カキカキ; again 2 s on, without
    # it (6 s not yet past); 6 s on, ぎん and クロ scratching at once: one カキカキ; never two pops up at once (YCATS at its own pace)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('hai', 'kuro'); YCATS.setPace(1); await out(12); await still(['hai', 'kuro']); YCATS.el('kuro').classList.add('nqt-held');
      const seen = popsOf(), most = [], tick = setInterval(() => most.push(y().querySelectorAll('.ypop').length), 25);
      await act('hai', 'scratch', 10000); const t1 = performance.now(); await until(() => now('hai').pose === 'sit', 5000); await wait(300);
      await act('hai', 'scratch', 5000); await until(() => now('hai').pose === 'sit', 5000);
      await until(() => performance.now() - t1 > 6300, 8000); YCATS.el('kuro').classList.remove('nqt-held'); const both = [YCATS.act('hai', 'scratch'), YCATS.act('kuro', 'scratch')];
      await until(() => now('hai').pose === 'sit' && now('kuro').pose === 'sit', 5000); await wait(300); clearInterval(tick);
      return JSON.stringify({ seen, both, most: Math.max(...most), errs }); })()"""))
    kaki = [p for p in r['seen'] if p[0] == 'カキカキ']
    assert r['both'] == [True, True], r['both']
    assert len(kaki) == 2 and kaki[1][1] - kaki[0][1] >= 6000, r['seen']   # one, none 2 s on, one of two at once 6 s on
    assert r['most'] <= 1, r['most']   # never two at once
    assert r['errs'] == [], r['errs']

def test_woken_by_its_card(b):
    # 2026-12-05 (§1): one asleep in the yard (YCATS's nap) tapped by a finger — its card opens asleep, as it lies there; 「またね」 by a finger,
    # its answer a stir in its sleep, and then it wakes: a stretch, then sat, awake (its card opened as before: its nap is over)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.5); yh.X = 60; yh.Y = 110; yh.fromDoor = false; await go('outside', 12); await still(['kuro']);
      await act('kuro', 'nap', 15000); await until(() => now('kuro').pose === 'curl' && now('kuro').goal === null, 15000); const before = now('kuro');
      const drawn = [], e = layer('kuro').querySelector('.nj-cat'); new MutationObserver(() => drawn.push((e.getAttribute('class') || '').split(' ')[1])).observe(e, { attributes: true, attributeFilter: ['class'] });
      finger(btn('kuro')); await until(() => card(), 8000); const opened = NADE.now(); await wait(300);
      document.querySelector('.nade-ok').click(); await until(() => now('kuro').mode === 'up' && now('kuro').pose === 'sit' && now('kuro').act === null, 10000);
      return JSON.stringify({ before, opened, drawn, end: now('kuro'), errs }); })()"""))
    assert r['before']['mode'] == 'nap' and r['before']['pose'] == 'curl', r['before']
    assert r['opened'] and r['opened']['asleep'] is True, r['opened']   # its card opened asleep
    seq = [c for i, c in enumerate(r['drawn']) if c and (i == 0 or c != r['drawn'][i - 1])]
    assert 'nj-stretch' in seq and seq[seq.index('nj-stretch') + 1:][:1] == ['nj-sit'], seq   # once it is shut: a stretch, then sat
    assert r['end']['mode'] == 'up' and r['end']['pose'] == 'sit', r['end']   # awake
    assert r['errs'] == [], r['errs']

POSES = ['sit', 'curl', 'walk', 'groom', 'stretch', 'belly', 'crouch', 'romp', 'swipe', 'loaf', 'scratch', 'drink', 'claw']

def test_every_pose_for_every_coat(b):
    # 2026-12-04 (the yard's cats' day, task 1): every pose away from home (NEKO's PLAIN) for each of the island's nine, facing right and
    # left, drawn as the yard draws it (its svg's box: x −34..34, y −46..6, the feet on y 0): its body and its head (head(): turned back
    # round its own middle facing left), all of it in the box (2 px for its strokes; 12 below); ミケ's tail its pom-pom bob in every pose,
    # nothing longer; だいきち's tail out with its tip bent (nj-hook) in every pose, and asleep on the ground (curl) laid along it, not hung
    # into the lawn as off the crates at home (that one still hung); the new poses' moving parts: the hind leg at the ear (scratch), the
    # tongue (drink), both front paws up the trunk (claw)
    r = json.loads(ev(b, "(async () => { " + FRESH + """
      const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), res = [], P = %s;
      svg.setAttribute('viewBox', '-34 -46 68 52'); svg.style.cssText = 'position:fixed;left:0;top:0;width:340px;height:260px;z-index:9999'; document.body.appendChild(svg);
      const box = (e) => { const q = e.getBBox(); return [q.x, q.y, q.x + q.width, q.y + q.height].map((v) => Math.round(v * 10) / 10); };
      const draw = (id, pose, face) => { svg.innerHTML = `<g class="nqt-w"><g data-fx="${NEKO.FX(id)}"><g transform="scale(${face} 1)"><g class="nj-cat nj-${pose}">${NEKO.art(id, pose, face)}</g></g></g></g>`; return svg.querySelector('.nj-cat'); };
      for (const id of NEKO.ISLE) for (const pose of P) for (const face of [1, -1]) {
        let c; try { c = draw(id, pose, face); } catch (e) { res.push({ id, pose, face, err: String(e) }); continue; }
        const hd = c.querySelector('.nj-head .nj-hd');
        res.push({ id, pose, face, body: Boolean(c.querySelector('.nj-body')), head: Boolean(hd), turned: Boolean(hd && hd.getAttribute('transform')), box: box(svg.querySelector('.nqt-w')),
          tails: [...c.querySelectorAll('.nj-tail')].map((t) => { const q = box(t); return { bob: t.classList.contains('nj-bob'), hook: Boolean(t.querySelector('.nj-hook')), w: q[2] - q[0], h: q[3] - q[1],
            len: Math.max(0, ...[...t.querySelectorAll('path')].map((p) => p.getTotalLength())) }; }),
          bobs: c.querySelectorAll('.nj-bob').length, hooks: c.querySelectorAll('.nj-hook').length,
          hind: [...c.querySelectorAll('.nj-hind')].map(box), tongue: [...c.querySelectorAll('.nj-tongue')].map(box), paws: [...c.querySelectorAll('.nj-paw')].map(box) });
      }
      const isle = draw('tora', 'home', 1), hung = box(isle.querySelector('.nj-hook')); svg.remove();
      return JSON.stringify({ res, hung, errs }); })()""" % json.dumps(POSES)))
    out = r['res']
    assert len(out) == 9 * len(POSES) * 2, len(out)
    bad = [x for x in out if x.get('err')]
    assert bad == [], [(x['id'], x['pose'], x['face'], x['err'][:80]) for x in bad][:12]
    for x in out:
        k = (x['id'], x['pose'], x['face'])
        assert x['body'] and x['head'], k   # its body, and its head (head())
        assert x['turned'] == (x['face'] < 0), (k, x['turned'])   # facing left: its head turned back round its own middle (its markings kept)
        x0, y0, x1, y1 = x['box']
        assert x0 >= -36 and x1 <= 36 and y0 >= -48 and y1 <= 12, (k, x['box'])   # in the yard's box
        assert x['tails'], k   # a tail (or a bob) in every pose
        if x['id'] == 'mike':
            assert all(t['bob'] for t in x['tails']), (k, x['tails'])   # ミケ: its pom-pom bob, every pose
            assert all(t['w'] <= 10 and t['h'] <= 10 and t['len'] <= 8 for t in x['tails']), (k, x['tails'])   # no tail longer than the bob
        else:
            assert x['bobs'] == 0, k
        if x['id'] == 'tora':
            assert all(t['hook'] for t in x['tails']), (k, x['tails'])   # だいきち: its tail's tip bent, every pose
        else:
            assert x['hooks'] == 0, k
    curl = [x for x in out if x['id'] == 'tora' and x['pose'] == 'curl']
    assert all(x['box'][3] <= 4 for x in curl), [x['box'] for x in curl]   # asleep on the ground: its tail along it, not hung into the lawn
    assert r['hung'][3] > 8, r['hung']   # at home off the crates: hung over their edge still
    for x in out:
        k = (x['id'], x['pose'], x['face'])
        if x['pose'] == 'scratch':
            assert len(x['hind']) == 1, (k, x['hind'])   # the hind leg raised to its ear
        if x['pose'] == 'drink':
            assert len(x['tongue']) == 1, (k, x['tongue'])   # its tongue at the water
        if x['pose'] == 'claw':
            assert len(x['paws']) == 2 and all(-46 <= p[1] <= -32 and 10 <= p[2] <= 19 for p in x['paws']), (k, x['paws'])   # both front legs up and right, their paws high up the trunk
    assert r['errs'] == [], r['errs']

def test_the_test_sites_yard_tools(b):
    # 2026-12-05: the test site's 町の手帳 (127.0.0.1 counts as one) has a row for the yard's cats — a select of those at home, one of the 23
    # things they do, 做這個 (that one does it now in the yard behind the book, or a toast says why not: the tree out of sight from the door)
    # and 5 倍速 (their day five times as fast; 恢復正常速度 back); none at home, it says so; 320 × 568: the row in the screen, no sideways scroll
    js = "(async () => { " + MOTION + """ home('hai', 'ko1'); YCATS.setPace(1); await out(12); await still(['hai', 'ko1']);
      const sec = () => document.querySelector('.diary .town-tools'), tb = (k) => [...sec().querySelectorAll('[data-tool="yc"]')].find((x) => x.dataset.k === k);
      const pick = async (sel, v) => { const s = sec().querySelector(sel); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); await wait(40); };
      const tap = async (k) => { tb(k).click(); await wait(60); return document.getElementById('toast').textContent; };
      if (now('hai').mode === 'nap') await act('hai', 'wake', 8000); await until(() => now('hai').mode === 'up' && now('hai').act === null && now('hai').pose === 'sit', 10000);
      DIARY.open('town'); await wait(80); const res = {};
      res.cats = [...sec().querySelectorAll('select.yct-cat option')].map((o) => o.value); res.acts = [...sec().querySelectorAll('select.yct-act option')].map((o) => o.value);
      await pick('select.yct-cat', 'hai'); await pick('select.yct-act', 'scratch'); res.scratch = [await tap('do'), now('hai').act, sec().querySelector('select.yct-act').value];
      await until(() => now('hai').act === null, 5000); await pick('select.yct-act', 'claw'); res.claw = [await tap('do'), now('hai').act];
      res.pace = [tb('pace').textContent, await tap('pace'), YCATS.pace(), tb('pace').textContent]; res.back = [await tap('pace'), YCATS.pace(), tb('pace').textContent];
      DIARY.close(); home(); await out(12); DIARY.open('town'); await wait(80); res.none = sec().textContent.includes('還沒有認養的貓') && !sec().querySelector('select.yct-cat'); DIARY.close();
      home('hai', 'ko1'); await out(12); return JSON.stringify(Object.assign(res, { errs })); })()"""
    narrow = """(async () => { DIARY.open('town'); await new Promise((q) => setTimeout(q, 80)); const sec = document.querySelector('.diary .town-tools'), W = innerWidth;
      const row = [...sec.querySelectorAll('[data-tool="yc"], select.yct-cat, select.yct-act')], bad = row.filter((x) => { const q = x.getBoundingClientRect(); return q.left < -0.5 || q.right > W + 0.5; }).length;
      return JSON.stringify({ n: row.length, bad, docW: document.documentElement.scrollWidth <= W + 1 }); })()"""
    r = b.run([("metrics", (390, 844, True)), ("nav", URL), ("wait", READY), ("eval", js), ("metrics", (320, 568, True)), ("eval", narrow)], timeout=150)
    o, f = json.loads(r[0]), json.loads(r[-1])
    assert o['cats'] == ['hai', 'ko1'] and len(o['acts']) == 23 and {'claw', 'drink', 'scratch', 'loaf', 'nap', 'wake'} <= set(o['acts']), (o['cats'], o['acts'])
    assert o['scratch'][0].startswith('ぎん：後腳抓癢') and o['scratch'][1:] == ['scratch', 'scratch'], o['scratch']   # done now; the chosen kept
    assert '樹要在畫面裡' in o['claw'][0] and o['claw'][1] is None, o['claw']   # from the door the tree is out of sight: why not
    assert o['pace'][0] == '5 倍速' and '5 倍速' in o['pace'][1] and o['pace'][2:] == [0.2, '恢復正常速度'], o['pace']
    assert '恢復正常速度' in o['back'][0] and o['back'][1:] == [1, '5 倍速'], o['back']
    assert o['none'], o
    assert f['n'] == 4 and f['bad'] == 0 and f['docW'], f   # the row in a 320-wide screen
    assert o['errs'] == [], o['errs']

def test_a_greeter_far_off_comes_back(b):
    # 2026-12-05 re-review, I-1: home from the beach, the greeter sits by him at the far gate (326 px from the step); once he has walked on
    # (to the door step) it is out of its range and not by him, and goes back — by night to within 150 px of the step, by day into the
    # yard's middle (X ±120) or a spot — within a few seconds, not whenever a move of its own happens to bring it (12–30 s at 5× before)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.2); const res = {};
      for (const [h, light] of [[21, 'night'], [12, 'day']]) {
        await go('beach', h, light); yh.arrive = { from: 'beach', to: 'yard' }; await go('outside', h, light);
        await until(() => !walking() && !y().querySelector('.yhero:is(.out, .climb)') && TWO.some((id) => now(id).act === 'greet' && now(id).pose === 'sit' && apart(id) < 80), 15000);
        const id = TWO.find((c) => now(c).act === 'greet'); if (!id) { res[light] = { none: TWO.map(now) }; continue; }
        const at0 = YCATS.where(id); yh.X = 0; yh.Y = 160; const t0 = Date.now();   // he walks on, to the door step
        const ok = await until(() => now(id).pose !== 'walk' && (light === 'night' ? door(id) <= 152 : Math.abs(now(id).X) <= 120 || Boolean(now(id).spot)), 16000);
        res[light] = { id, at0, ok, ms: Date.now() - t0, n: now(id), door: door(id) }; }
      YCATS.setPace(1); return JSON.stringify(Object.assign(res, { errs })); })()"""))
    for light in ('night', 'day'):
        o = r[light]
        assert 'none' not in o, (light, o)
        assert abs(o['at0'][0]) > 250, (light, o)   # it greeted him at the far gate
        assert o['ok'], (light, o)   # and came back once he had walked on
    assert r['errs'] == [], r['errs']

def test_a_moth_by_night(b):
    # re-review, I-2: こてつ's butterfly is drawn in the yard's light as all else is (hc: its day colours by day, dim ones by night) — by
    # night not the one bright thing in the dark yard
    r = json.loads(ev(b, "(async () => { " + MOTION + """ const res = {};
      for (const [h, light] of [[12, 'day'], [21, 'night']]) {
        home('ko1'); YCATS.setPace(0.5); await out(h, light); await still(['ko1']); await wait(400);
        if (now('ko1').mode === 'nap') await act('ko1', 'wake', 8000); await until(() => now('ko1').mode === 'up' && !now('ko1').act && now('ko1').pose === 'sit', 15000);
        const ok = await doing('ko1', 'swipe', 15000); await until(() => layer('ko1').querySelector('.yc-wing path'), 5000); await wait(200);
        const wing = layer('ko1').querySelector('.yc-wing path'), dot = layer('ko1').querySelector('.yc-wing circle');
        res[light] = { ok, wing: wing && getComputedStyle(wing).fill, dot: dot && getComputedStyle(dot).fill }; }
      return JSON.stringify(Object.assign(res, { errs })); })()"""))
    def rgb(c):   # 'rgb(r, g, b)' or a color-mix's 'color(srgb r g b)' (0–1)
        v = c[c.index('(') + 1:c.index(')')].replace(',', ' ').split()
        return [float(x) * 255 if c.startswith('color(') else float(x) for x in (v[1:4] if c.startswith('color(') else v[:3])]
    lum = lambda c: sum(rgb(c)) / 3
    d, n = r['day'], r['night']
    assert d['ok'] and n['ok'], r
    assert all(abs(x - y) < 3 for x, y in zip(rgb(d['wing']), (255, 226, 122))), d   # by day its own yellow
    assert lum(n['wing']) < 150 and lum(n['dot']) < 120, n   # by night dim, as the yard is
    assert r['errs'] == [], r['errs']

def test_back_from_the_pond_over_its_stones(b):
    # re-review, M-1: its drink done, the cat eases back from the water's edge (0.45 s) still drawn over the pond's stones, and only then sits
    # with its layer down at its own depth — never drawn behind the stones while it is still stepped toward the water
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.5); await out(12); await still(['kuro']);
      wares({ pond: [200, 60] }); yardDraw(y()); await wait(300);
      const ok = await doing('kuro', 'drink'); await until(() => now('kuro').pose === 'drink', 20000);
      const pw = y().querySelector('.yware[data-ware="pond"]'), pz = +getComputedStyle(pw).zIndex, rec = []; let on = true;
      const tick = () => { const c = layer('kuro').querySelector('.nj-cat'), tx = parseFloat(String(getComputedStyle(c).translate).split(' ')[0]) || 0;
        rec.push([Math.round(tx * 10) / 10, +getComputedStyle(layer('kuro')).zIndex, now('kuro').pose]); if (on) requestAnimationFrame(tick); }; tick();
      await until(() => now('kuro').pose === 'sit', 12000); await wait(700); on = false;
      return JSON.stringify({ ok, pz, n: rec.length, reach: Math.max(...rec.map((q) => Math.abs(q[0]))), bad: rec.filter(([tx, z]) => Math.abs(tx) > 1 && z <= pz).slice(0, 6), after: now('kuro'), errs }); })()"""))
    assert r['ok'] and r['reach'] > 3, r   # it stepped up to the water
    assert r['bad'] == [], r   # and was never behind the stones while still stepped toward it
    assert r['after']['pose'] == 'sit' and r['after']['spot'] == 'pond', r['after']
    assert r['errs'] == [], r['errs']

def test_a_finger_down_to_pan_leaves_it_be(b):
    # re-review, M-2: a finger put down on a cat at rest (to pan the yard, maybe: no tap follows) leaves it at what it does; one walking
    # stops under the finger (so a tap's click lands on it), as before
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro', 'ko1'); YCATS.setPace(0.5); await out(12); await still(['kuro', 'ko1']); await wait(400);
      for (const id of ['kuro', 'ko1']) { if (now(id).mode === 'nap') await act(id, 'wake', 8000); await until(() => now(id).mode === 'up' && !now(id).act && now(id).pose === 'sit', 15000); }
      const down = (id) => btn(id).dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, pointerType: 'touch' }));
      await doing('kuro', 'loaf'); await until(() => now('kuro').pose === 'loaf', 8000); down('kuro'); await wait(500); const rest = now('kuro');
      await doing('ko1', 'amble'); await until(() => now('ko1').pose === 'walk', 8000); await wait(300); down('ko1'); await wait(200); const walker = now('ko1');
      return JSON.stringify({ rest, walker, card: Boolean(card()), errs }); })()"""))
    assert r['rest']['act'] == 'loaf' and r['rest']['pose'] == 'loaf', r['rest']   # at rest: left at its 香箱座り
    assert r['walker']['pose'] == 'sit' and r['walker']['goal'] is None, r['walker']   # on its way: stopped under the finger
    assert not r['card'], r
    assert r['errs'] == [], r['errs']

def test_a_cat_sent_back_by_night(b):
    # re-review, M-3: a cat sent back to 猫島 (the test site's row, a sync) while the yard is up by night: asked to nap it has no bed by the
    # step any more — no error, it stays up till the yard is drawn anew
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.5); await out(21, 'night'); await still(TWO); await wait(400);
      for (const id of TWO) { if (now(id).mode === 'nap') await act(id, 'wake', 8000); }
      await until(() => TWO.every((id) => now(id).mode === 'up' && !now(id).act && now(id).pose !== 'walk'), 15000);
      state.neko.home = state.neko.home.filter((h) => h.id !== 'kuro'); saveState();
      let threw = null; try { YCATS.act('kuro', 'nap'); } catch (e) { threw = String(e); }
      await wait(2500); return JSON.stringify({ threw, errs }); })()"""))
    assert r['threw'] is None, r
    assert r['errs'] == [], r['errs']

def test_asleep_its_tail_lies_still(b):
    # re-review, M-5: curled up asleep in the yard its tail lies still (awake it sways, njTail) — but for a stir's twitch of its tip
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('kuro'); YCATS.setPace(0.5); await out(12); await still(['kuro']); await wait(400);
      if (now('kuro').mode === 'nap') await act('kuro', 'wake', 8000); await until(() => now('kuro').mode === 'up' && !now('kuro').act && now('kuro').pose === 'sit', 15000);
      const anim = () => getComputedStyle(layer('kuro').querySelector('.nj-cat .nj-tail')).animationName;
      const awake = anim(); await act('kuro', 'nap', 8000); await until(() => now('kuro').pose === 'curl', 15000); await wait(300); const asleep = anim();
      yReplay(YCATS.el('kuro'), 'nj-twitch', 1600); await wait(100); const twitch = anim();
      return JSON.stringify({ awake, asleep, twitch, errs }); })()"""))
    assert r['awake'] == 'njTail', r   # awake: its tail sways
    assert r['asleep'] == 'none', r   # asleep: still
    assert r['twitch'] == 'njTwitch', r   # but for a stir
    assert r['errs'] == [], r['errs']

def test_a_trot_runs(b):
    # re-review, M-6: in the yard a trot is quick (a dash, a chase, coming to greet him: 140 a second), so its legs step quick and long
    # (ycRun .1 s, ±34°) — not 猫島's trot (njStep .2 s at 60 a second), under which it glided; a stroll keeps njStep's .32 s
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko3', 'kuro'); YCATS.setPace(1); await out(15); await still(['ko3', 'kuro']); await wait(400);
      const leg = (id) => { const l = layer(id).querySelector('.nj-walk .nj-leg'), c = l && getComputedStyle(l); return c ? [c.animationName, c.animationDuration] : null; };
      for (const id of ['ko3', 'kuro']) { if (now(id).mode === 'nap') await act(id, 'wake', 8000); await until(() => now(id).mode === 'up' && !now(id).act && now(id).pose === 'sit', 15000); }
      await doing('ko3', 'dash'); await until(() => now('ko3').pose === 'walk', 8000); await wait(100); const trotLeg = leg('ko3');
      await doing('kuro', 'amble'); await until(() => now('kuro').pose === 'walk', 8000); await wait(100); const strollLeg = leg('kuro');
      return JSON.stringify({ trotLeg, strollLeg, errs }); })()"""))
    assert r['trotLeg'] == ['ycRun', '0.1s'], r
    assert r['strollLeg'] == ['njStep', '0.32s'], r
    assert r['errs'] == [], r['errs']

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
