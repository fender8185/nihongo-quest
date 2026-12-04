"""2026-12-03 (docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §10, §6.3; plan Task 7): the cats adopted on 猫島 live in
the yard (#/outside; YCATS, js/71z_yardcats.js). Each is drawn as the island draws it (NEKO.art, side on, its own coat) in an svg.land of its
own — NEKO's nj- CSS for its parts and doings — scaled by the yard's depth (yScale) and layered 300 − Y with the hero and the wares, its button
(PLACE_USE.yard) going along with it. By day each sits at a spot of the yard (the door step, under the tree, the lawn by the path, beside the
mailbox; on the 縁台 asleep, by the pond watching the koi (じーっ), beside the stone lantern and the tanuki while they are put out), strolls to
another now and then, sits and curls up 6 s later; by night (18–6) both curl up by the door step, and at 18:00 they walk there. As the hero
comes out of the door or home along a way the first of them that is free comes to him and sits by him (not by night, not with motion
reduced). A tap walks him over and opens its card over a yard backdrop (NADE_ART BG yard): five paws of five, the treat as on the island, the
notebook's family line, and 「またね」 answered by the yard's cat. With motion reduced nothing walks."""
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
    # §10 (the island's doings): a stroll takes クロ from its spot to another of the yard's, walking (its drawing facing its way, its button
    # going along with it); there it sits, kept there (no doing nor stroll meanwhile), and curls up 6 s after it sat down (YCATS at a tenth
    # of its pace: 0.6 s)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); await still(TWO);
      const P = poses('kuro'), track = []; let from = null, went = false; await until(() => went || ((from = now('kuro').spot), (went = YCATS.strollNow('kuro'))), 20000);   // (where it set off from)
      while (now('kuro').pose === 'walk') { const n = now('kuro'), b0 = btn('kuro').getBoundingClientRect(), l = layer('kuro').querySelector('.nj-cat').getBoundingClientRect();
        track.push([n.X, n.Y, n.face, Math.round((b0.left + b0.right) / 2 - (l.left + l.right) / 2)]); await wait(40); }
      const there = now('kuro'); await until(() => now('kuro').pose === 'curl', 10000); await wait(50); clearTimeout(P.timer);
      return JSON.stringify({ went, from, track, there, P, spots: YCATS.spots(), errs }); })()"""))
    t = r['there']
    assert r['went'] and r['from'] and t['spot'] and t['spot'] != r['from'], (r['went'], r['from'], t, r['P'])   # to another spot
    sp = r['spots'][t['spot']]
    assert abs(t['X'] - sp['X']) < 0.5 and abs(t['Y'] - sp['Y']) < 0.5, (t, sp)   # at that spot
    tr = r['track']
    assert len(tr) >= 5 and all(abs(p[3]) <= 14 for p in tr), tr[:8]   # its button with it all the way
    turns = [(tr[i + 5][0] - tr[i][0], tr[i + 5][2]) for i in range(len(tr) - 5) if abs(tr[i + 5][0] - tr[i][0]) > 1 and tr[i][2] == tr[i + 5][2]]
    assert all((dx > 0) == (face > 0) for dx, face in turns), turns   # facing its way (over 0.2 s with no turn in it)
    seq = r['P']
    k = next((i for i, e in enumerate(seq) if e[0] == 'curl' and e[2] == t['spot'] and any(x[0] == 'walk' for x in seq[:i])), None)   # its curling up there
    assert k is not None and seq[k - 1][0] == 'sit' and seq[k - 1][2] == t['spot'], seq
    assert 500 <= seq[k][1] - seq[k - 1][1] <= 1100, seq   # curled 6 s (0.6 s) after it sat down there
    assert r['errs'] == [], r['errs']

def test_wares_become_spots(b):
    # §10, decision 4: with the 縁台 and the pond put out, こてつ goes up onto the 縁台 and sleeps on its top (its feet on the seat, curled
    # up); クロ goes beside the pond and sits watching the koi — 「じーっ」 once as it sits there — and stays sat. The 縁台 put away: こてつ
    # comes down and goes to a spot of the yard's. With no 縁台 out, none to go to. (The cat not looked at held still meanwhile: its part
    # given a class — not free, as test_nade.py holds the island's)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ engawa: [-250, 70], pond: [260, 60] }); home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12);
      const hold = (id, on) => YCATS.el(id).classList.toggle('nqt-held', on); hold('ko1', true); await still(TWO);   // (こてつ held from its greeting on: no stroll of its own)
      const keys = Object.keys(YCATS.spots()), P = poses('kuro'), pops = [];
      const seen = new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) pops.push([n.textContent, now('kuro').spot]); }))); seen.observe(y().querySelector('.yworld'), { childList: true });
      const toP = await stroll('kuro', 'pond');
      await until(() => now('kuro').spot === 'pond' && now('kuro').pose !== 'walk', 20000); const byP = now('kuro'); await wait(1600); clearTimeout(P.timer); seen.disconnect();
      await until(() => now('kuro').pose !== 'walk', 15000); if (now('kuro').spot === 'engawa') { await stroll('kuro', 'mailbox'); await until(() => now('kuro').spot === 'mailbox' && now('kuro').pose !== 'walk', 15000); }   // (a stroll of its own took it onto the 縁台: off it)
      hold('ko1', false); hold('kuro', true); const upE = await stroll('ko1', 'engawa'); await until(() => now('ko1').spot === 'engawa' && now('ko1').pose === 'curl', 20000); const onE = now('ko1');
      delete state.placed.engawa; saveState(); yardDraw(y()); await until(() => now('ko1').spot !== 'engawa', 3000); const down = now('ko1'); await still(['ko1']); const after = now('ko1');
      const again = YCATS.strollNow('ko1', 'engawa'), left = Object.keys(YCATS.spots()); hold('kuro', false);
      return JSON.stringify({ keys, upE, onE, k: yScale(70), toP, byP, P, kp: yScale(60), pops, down, after, again, spots: left, errs, ko1: now('ko1'), kuro: now('kuro') }); })()"""))
    assert r['errs'] == [], r['errs']
    assert {'engawa', 'pond'} <= set(r['keys']), r['keys']
    e, k = r['onE'], r['k']
    assert r['upE'] and e['spot'] == 'engawa' and e['pose'] == 'curl' and e['lift'] > 0, (e, r['upE'], r['kuro'], r['P'][-4:])   # up on it, asleep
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

def test_at_night_they_curl_by_the_door(b):
    # §10, decision 5: at 20:00 both are curled up within 80 px of the door step, and stay there (no strolls by night). With the yard on the
    # page at 18:00 each walks to the door step and curls up; one whose card is open as the clock passes 18:00 stays where it is under it, and
    # once 「またね」 has had its answer there goes to the door step too
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.1); await out(20, 'night'); await wait(400);
      const night = TWO.map((id) => ({ pose: now(id).pose, door: door(id), enter: touching(R(btn(id)), R(y().querySelector('.house .enter'))), lands: lands(btn(id)) })); await wait(4000); const later = TWO.map((id) => ({ pose: now(id).pose, door: door(id) }));
      await out(17.9995); await still(TWO); const P = poses('ko1');
      NADE.open(y(), 'kuro', { at: 'yard' }); await until(() => card(), 3000); const kuroAt = YCATS.where('kuro');
      TOWNEV.clock = { h: 18, day: new Date(2026, 10, 10) }; await until(() => now('ko1').pose === 'curl' && door('ko1') < 80, 20000); clearTimeout(P.timer);
      const under = { ko1: { pose: now('ko1').pose, door: door('ko1') }, kuro: YCATS.where('kuro'), kuroAt, open: (NADE.now() || {}).id };
      const fx = []; new MutationObserver(() => fx.push(YCATS.el('kuro').getAttribute('class') || '')).observe(YCATS.el('kuro'), { attributes: true, attributeFilter: ['class'] });
      document.querySelector('.nade-ok').click(); await until(() => now('kuro').pose === 'walk', 15000); const left = { fx: fx.slice(), card: Boolean(card()) };
      await until(() => now('kuro').pose === 'curl' && door('kuro') < 80, 20000);
      return JSON.stringify({ night, later, P, under, left, end: TWO.map((id) => ({ pose: now(id).pose, door: door(id) })), errs }); })()"""))
    for k in ('night', 'later'):
        assert all(x['pose'] == 'curl' and x['door'] < 80 for x in r[k]), (k, r[k])   # curled up by the door step all night
    assert all(not x['enter'] and x['lands'] for x in r['night']), r['night']   # (fix round 1, Minor 7) each button clear of 進屋's, taking a finger's tap
    assert any(e[0] == 'walk' for e in r['P']), r['P']   # by day it was elsewhere: at 18:00 it walked there
    u = r['under']
    assert u['open'] == 'kuro' and u['ko1'] == {'pose': 'curl', 'door': u['ko1']['door']} and u['ko1']['door'] < 80, u   # the other one at the door
    assert abs(u['kuro'][0] - u['kuroAt'][0]) < 0.5 and abs(u['kuro'][1] - u['kuroAt'][1]) < 0.5, u   # kept where it is under its card
    assert not r['left']['card'] and any(c for c in r['left']['fx'] if c.startswith('nj-')), r['left']   # its answer to またね in the yard, then off to the door
    assert all(x['pose'] == 'curl' and x['door'] < 80 for x in r['end']), r['end']
    assert r['errs'] == [], r['errs']

def test_wares_over_the_beds(b):
    # fix round 1 (Important 1, Minor 7): each bed by night is on open lawn by the door step. The stone lantern put over the step's bed and the
    # tanuki over the lawn's below it (both where 擺設 lets them stand): both cats still curl up within 80 px of the door step, each its button
    # clear of the wares (their drawing, their tap) and of 進屋's, a finger at its middle landing on it, the wares' own taps free. Put out by
    # night with the yard on the page (擺設, another device: the wares drawn anew), one over a bed: the cat there off to a bed still open
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ stonelantern: [-40, 170], tanuki: [-55, 140] }); home('ko1', 'kuro'); YCATS.setPace(0.1); await out(20, 'night'); await wait(400);
      const look = () => TWO.map((id) => { const r0 = R(btn(id)), art = R(layer(id).querySelector('.nj-cat')), ws = [...y().querySelectorAll('.yware')];
        return { id, pose: now(id).pose, door: door(id), at: YCATS.where(id), ware: ws.filter((w) => touching(r0, R(w))).map((w) => w.dataset.ware), art: ws.filter((w) => touching(art, R(w))).map((w) => w.dataset.ware),
          enter: touching(r0, R(y().querySelector('.house .enter'))), lands: lands(btn(id)) }; });
      const taps = () => [...y().querySelectorAll('.yware')].map((w) => [w.dataset.ware, lands(w)]);
      const put = { cats: look(), taps: taps() };
      delete state.placed.stonelantern; delete state.placed.tanuki; saveState(); yardDraw(y()); await wait(300); await until(() => TWO.every((id) => now(id).pose === 'curl'), 20000);
      const open = TWO.map((id) => YCATS.where(id)), P = TWO.map(poses);
      wares({ stonelantern: [-40, 170] }); yardDraw(y()); await wait(300); await until(() => TWO.every((id) => now(id).pose === 'curl'), 20000); P.forEach((q) => clearTimeout(q.timer));
      return JSON.stringify({ put, open, moved: look(), taps: taps(), P, errs }); })()"""))
    for x in r['put']['cats'] + r['moved']:
        assert x['pose'] == 'curl' and x['door'] < 80, x   # curled up by the door step
        assert x['ware'] == [] and x['art'] == [] and not x['enter'] and x['lands'], x   # clear of the wares and 進屋, its button taking a tap
    assert all(ok for _, ok in r['put']['taps'] + r['taps']), (r['put']['taps'], r['taps'])   # the wares' taps free
    a, c = r['put']['cats'][0]['at'], r['put']['cats'][1]['at']
    assert ((a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2) ** 0.5 >= 30, (a, c)   # 30 px apart
    assert any(e[0] == 'walk' for q in r['P'] for e in q), r['P']   # the lantern put over a bed: off to another, walking there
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
    # fix round 1 (Ruling R18; Minors 1, 5): by day a cat curled up at a spot gets up for its own doing (decision 2: こてつ bats at its
    # butterfly) — but one asleep on the 縁台 only stirs in its sleep (an ear, its tail's tip or a resettle), and by night all only stir; one by
    # the pond stays sat watching the koi: だいきち's purr played sat there, never curled up (YCATS.doNow: one's doing now, as its timer would)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ engawa: [-250, 70], pond: [260, 60] }); home('ko1', 'tora'); YCATS.setPace(0.1); await out(12); await still(['ko1', 'tora']);
      const hold = (id, on) => YCATS.el(id).classList.toggle('nqt-held', on);
      while (['engawa', 'pond'].includes(now('tora').spot)) { await stroll('tora'); await still(['ko1', 'tora']); }   // (だいきち off the wares' spots: こてつ's, then its own)
      const fxs = (id) => { const r0 = []; new MutationObserver(() => r0.push(YCATS.el(id).getAttribute('class') || '')).observe(YCATS.el(id), { attributes: true, attributeFilter: ['class'] }); return r0; };
      // its doing now, its timers begun anew at full pace first (the page hidden and shown: no stroll nor doing of its own meanwhile), one of
      // its own caught playing done first
      const play = async (id, ms = 3000) => { YCATS.setPace(1); hide(true); hide(false); await until(() => !YCATS.el(id).getAttribute('class'), 4000); const F = fxs(id), P = poses(id); let did = false; await until(() => did || (did = YCATS.doNow(id)), 5000); await wait(ms);
        clearTimeout(P.timer); YCATS.setPace(0.1); return { did, fx: F.filter((c) => c), P, end: now(id).pose }; };
      hold('tora', true); await stroll('ko1', 'engawa'); await until(() => now('ko1').spot === 'engawa' && now('ko1').pose === 'curl', 20000); const onE = await play('ko1');
      const sp = YCATS.spots(), t = YCATS.where('tora'), to = ['lawn', 'door', 'tree', 'mailbox'].find((k) => sp[k] && Math.hypot(sp[k].X - t[0], sp[k].Y - t[1]) >= 60);
      await stroll('ko1', to); await until(() => now('ko1').spot === to && now('ko1').pose === 'curl', 20000); const lawn = await play('ko1');
      hold('ko1', true); hold('tora', false); await stroll('tora', 'pond'); await until(() => now('tora').spot === 'pond' && now('tora').pose === 'sit', 20000); const pond = await play('tora', 3600);
      await out(20, 'night'); await wait(300); const night = await play('ko1');
      return JSON.stringify({ onE, lawn, pond, night, errs }); })()"""))
    STIR = ('nj-flick', 'nj-twitch', 'nj-settle')
    for k in ('onE', 'night'):
        x = r[k]
        assert x['did'] and x['fx'] and x['fx'][0].split()[0] in STIR and all(e[0] == 'curl' for e in x['P']) and x['end'] == 'curl', (k, x)   # a stir in its sleep
    x = r['lawn']
    assert x['did'] and 'nj-bat' in x['fx'][0].split() and [e[0] for e in x['P']][:2] == ['curl', 'home'] and x['end'] == 'curl', x   # up for its doing, curled again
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
    # drop in one frame — its layer (and so its button) on the ground from its first step
    r = json.loads(ev(b, "(async () => { " + MOTION + """ wares({ engawa: [-250, 70] }); home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); await still(TWO);
      while (now('kuro').spot === 'engawa') { await stroll('kuro'); await still(TWO); } YCATS.el('kuro').classList.add('nqt-held');   // (クロ off the 縁台, then held)
      await stroll('ko1', 'engawa'); await until(() => now('ko1').spot === 'engawa' && now('ko1').pose === 'curl', 20000);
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
    # for him there). Tapped there (a finger), its card opens awake and 「またね」 has its own doing in the yard (こてつ's bat)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); const kuro0 = YCATS.where('kuro'); YCATS.el('kuro').classList.add('nqt-held');   // (held: no stroll of its own meanwhile — one sent to him would be on its way already)
      await until(() => now('ko1').pose === 'sit' && apart('ko1') < 80 && !walking(), 15000); const g = Object.assign({ apart: apart('ko1'), toHim: Math.sign(yh.X - now('ko1').X) }, now('ko1'));
      const kuro = { moved: Math.hypot(YCATS.where('kuro')[0] - kuro0[0], YCATS.where('kuro')[1] - kuro0[1]), apart: apart('kuro') };
      await go('street', 12); yh.arrive = { from: 'street', to: 'yard' }; await go('outside', 12); await until(() => !walking() && now('ko1').pose === 'sit' && apart('ko1') < 80, 15000);
      const lane = Object.assign({ apart: apart('ko1'), hero: [yh.X, yh.Y], toHim: Math.sign(yh.X - now('ko1').X) }, now('ko1'));
      await go('beach', 12); yh.arrive = { from: 'beach', to: 'yard' }; await go('outside', 12); await until(() => !walking() && !y().querySelector('.yhero:is(.out, .climb)') && now('ko1').pose === 'sit' && apart('ko1') < 80, 15000);
      const far = Object.assign({ apart: apart('ko1'), hero: [yh.X, yh.Y], toHim: Math.sign(yh.X - now('ko1').X) }, now('ko1'));
      finger(btn('ko1')); await until(() => card(), 8000); const opened = Object.assign({ at: YCATS.where('ko1'), yard: now('ko1').pose }, NADE.now());
      const fx = []; new MutationObserver(() => fx.push(YCATS.el('ko1').getAttribute('class') || '')).observe(YCATS.el('ko1'), { attributes: true, attributeFilter: ['class'] });
      document.querySelector('.nade-ok').click(); await until(() => fx.some((c) => c.includes('nj-')), 3000);
      return JSON.stringify({ g, kuro, lane, far, opened, fx, errs }); })()"""))
    g = r['g']
    assert g['pose'] == 'sit' and g['apart'] < 80 and g['face'] == g['toHim'] and g['spot'] is None, g   # by him, facing him
    assert r['kuro']['moved'] < 0.5, r['kuro']   # the second stays where it was
    l, f = r['lane'], r['far']
    assert l['pose'] == 'sit' and l['apart'] < 80 and l['face'] == l['toHim'] and abs(l['hero'][0] - -11) < 2 and abs(l['hero'][1] - 56) < 2, l
    assert f['pose'] == 'sit' and f['apart'] < 80 and f['face'] == f['toHim'] and abs(f['hero'][0] - -360) < 2 and abs(f['hero'][1] - 120) < 2, f   # home from the beach (the far path first): it waited for him there
    o = r['opened']
    assert o['id'] == 'ko1' and o['asleep'] is False and o['yard'] in ('sit', 'home'), o   # sat (or at its doing): awake in its card
    assert 'nj-bat' in [c for c in r['fx'] if c][0].split(), r['fx']   # its own doing, in the yard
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
    # other come; none walks the moment after — a stroll's timer begun anew is seconds off)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ home('ko1', 'kuro'); YCATS.setPace(0.1); await out(12); await still(TWO);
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
        assert k['pose'] == a['pose'] or (a['pose'] == 'home' and k['pose'] in ('sit', 'curl')), (a, k)   # as it was (one at its doing: as before it)
    assert r['drawn'] == [True, True], r['drawn']
    m, to = r['mid'], r['to']
    assert to and m['pose'] == 'sit' and abs(m['X'] - to[0]) < 0.5 and abs(m['Y'] - to[1]) < 0.5, (m, to)   # at its way's end, sat down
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
