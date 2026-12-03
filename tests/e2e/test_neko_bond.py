"""2026-12-03 (docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §8; plan Task 6): 猫島's cats by their bond (NEKOBOND,
js/71z_neko_bond.js; NEKO draws and walks them). Off 健二's boat the free cat with the most paws (2 and more; ties as the island lists them)
comes over near the landing and sits facing the hero, and goes back to its round once he walks off or 15 s on; the one with the most paws
(4 and more) follows him 50–70 px behind along his own way, sat when he stops, waiting while another cat's card is open — ぎん 110–130 px,
sat looking away while he faces it. Leaving by boat (the boat or 健二, then yes) with a cat at 5 paws following: 健二's line, みお's for that
cat (from her stall) and her question — yes: her goodbye to it, the ride with it aboard, at the harbour its family card, home in the yard
and gone from the island; wait: hers, and it follows again next time; two home already: her three lines, it stays; after 21:00 (ruling
R14) 健二's line and the hero's own word for it; with motion reduced nothing walks and the island's first cat at 5 is talked of all the
same; on t9's tour none of it."""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8844
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=150)[-1]

# a main-course account past t9 with 健二 having brought the hero over (as test_nade.py's FRESH), みお met, an empty state.neko; motion
# reduced (KIT's override; MOTION: as the page has it). clean(): state.neko anew, みお met; bond({ id: paws }): those paws (none today);
# land(h): over in 健二's boat from the harbour at h (NEKO.ride: a landing); NEKO's and CRUISE's waits a tenth and a third of their length
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place, h = 12, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const until = async (f, ms = 10000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(40); return f(); };"""
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm9';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: { kenji: 1 }, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: { t9: '2026-11-09' }, on: null }; saveState(); DAILY_CACHE = null;
  localStorage.removeItem('nq_wake'); localStorage.removeItem('nq_cruise_force'); localStorage.removeItem('nq_cruise_told'); localStorage.setItem('nq_neko', '1'); TOWN.EVENTS = [];
  """ + KIT + """
  const clean = () => { state.neko = defaultState().neko; state.neko.met = todayStr(); state.purse = { spent: {}, book: {} }; state.cruise.res = { t1: { yen: 5000 } }; saveState(); };
  const bond = (o) => { Object.entries(o).forEach(([id, n]) => { NK.saw(id); state.neko.bond[id].paws = n; state.neko.bond[id].day = '2000-01-01'; }); saveState(); };
  const land = async (h = 12, light = 'day') => { await go('harbor', h, light); NEKO.ride('nekojima'); await until(() => y() && y().dataset.place === 'nekojima', 8000); await wait(400); };
  NEKO.setPace(0.1); CRUISE.setPace(0.3);
  const hero = () => [yh.X + 600, 370 - yh.Y], apart = (id) => Math.hypot(NEKO.where(id)[0] - hero()[0], NEKO.where(id)[1] - hero()[1]);
  const part = (id) => y().querySelector(`.land [data-fx="${NEKO.FX(id)}"]`), btn = (id) => y().querySelector(`.use-btn[data-use="${id}"]`);
  const pose = (id) => { const p = part(id), c = p && p.querySelector('.nj-cat'); return c ? (/nj-(sit|curl|walk)/.exec(c.getAttribute('class')) || [0, 'home'])[1] : null; };
  const facing = (id) => (part(id).firstElementChild.getAttribute('transform').includes('scale(-') ? -1 : 1);
  const walking = () => Boolean(y().querySelector('.yhero.walk, .yhero.run'));
  const stroll = async (to) => { yHeroWalk(y(), to); await until(() => !walking(), 6000); await wait(60); };
  const settled = (id) => until(() => pose(id) === 'sit' && !walking(), 12000);
  const text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.replace(/\\s+/g, ' ').trim(); };
  const card = () => document.querySelector('.talk-card'), said = () => text(card() && card().querySelector('.talk-ja'));
  const replies = () => [...document.querySelectorAll('.talk-card [data-choose]')].map((x) => x.dataset.go + ':' + text(x));
  const press = (el) => { if (!el) throw new Error('nothing there to tap'); const q = el.getBoundingClientRect(), hit = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2);
    if (!hit || !el.contains(hit)) throw new Error('a finger at its middle lands on ' + (hit ? hit.tagName + '.' + hit.getAttribute('class') : 'nothing'));
    hit.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window })); };
  const next = async () => { const c = card(); document.querySelector('.talk').click(); await until(() => card() !== c, 4000); await wait(40); };
  const pick = async (go) => { const c = card(); press(document.querySelector(`.talk-card [data-go="${go}"]`)); await until(() => card() !== c || said() !== '', 3000); await wait(60); };
  // what is said from now on, by whom (speakAs: each line as it shows, its marks as written)
  const spoken = []; const realS = speakAs; speakAs = (who, ja, cry) => { spoken.push([who, ja]); return realS(who, ja, cry); };
  const caps = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('cruise-travel')) { const s = n.querySelector('.nj-aboard [data-cat]');
    caps.push({ text: (n.querySelector('span') || n).textContent.trim(), aboard: s ? s.dataset.cat : null, hero: Boolean(n.querySelector('.nj-aboard svg svg')) }); } }))).observe(document.body, { childList: true });
  const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
  // home by boat from here: the boat tapped, 健二's question, yes (then the talk, line by line: each as said, with whose it is)
  const leave = async (via = 'boat') => { spoken.length = 0;
    if (via === 'boat') press(btn('fune')); else press(y().querySelector('.npc[data-npc="kenji"]'));
    await until(() => card(), 8000); await wait(60); const asked = { ja: said(), replies: replies() }; await pick('boat'); await next(); return asked; };
  // at the harbour with a cat come home: its family card up (over whatever comes next, till a tap or 3.2 s) — seen and tapped shut
  const ashore = async () => { await until(() => y() && y().dataset.place === 'harbor', 8000); const c = await until(() => document.querySelector('.got.nk-family'), 4000);
    if (c) { c.click(); await until(() => !document.querySelector('.got.nk-family'), 2000); } return Boolean(c); };
  """
OVERRIDE = "const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));"
MOTION = FRESH.replace(OVERRIDE, "")   # the cats walk (NEKO's strolls, NEKOBOND): motion as the page has it
assert OVERRIDE in FRESH and MOTION != FRESH
plain = lambda s: re.sub(r'\{([^|}]+)\|[^}]+\}', r'\1', s)

def nk(b):
    return json.loads(ev(b, "JSON.stringify(TOWN.NK.adopt)"))

def test_a_two_paw_cat_greets_off_the_boat(b):
    # §8.1: off 健二's boat the free island cat with the most paws (2 and more) comes over near the landing — within 80 px of the hero —
    # and sits facing him; a tie goes by the island's order (chatora before ko1; みかん gets up off her back in the sun for it); one with a
    # paw never comes. He walks off (300 px): it goes back to a spot of its round. Landed again and left be: it goes back 15 s after it sat
    # (NEKO at a tenth: 1.5 s)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ chatora: 2, ko1: 2, shiro: 1 });
      await land(12); const first = NEKOBOND.greeter(); await until(() => pose('chatora') === 'sit' && apart('chatora') < 80, 15000);
      const sat = { greeter: NEKOBOND.greeter(), pose: pose('chatora'), apart: Math.round(apart('chatora')), face: facing('chatora'), toHim: Math.sign(hero()[0] - NEKO.where('chatora')[0]) || 1,
        others: ['ko1', 'shiro'].map((id) => apart(id) < 80) };
      await stroll([yh.X + 300, 124]); const offAt = Date.now(); await until(() => !NEKOBOND.greeter(), 4000); const left = { greeter: NEKOBOND.greeter(), ms: Date.now() - offAt };
      const mine = () => NEKO.SPOTS.chatora.some((s) => s[0] === NEKO.where('chatora')[0] && s[1] === NEKO.where('chatora')[1]); await until(() => pose('chatora') !== 'walk' && mine(), 20000);
      const round = { at: NEKO.where('chatora'), pose: pose('chatora') };
      await land(12); await until(() => pose('chatora') === 'sit' && apart('chatora') < 80, 15000); const t0 = Date.now(); await until(() => !NEKOBOND.greeter(), 8000); const stayed = Date.now() - t0;
      await wait(300); const after = { pose: pose('chatora'), apart: Math.round(apart('chatora')) };
      clean(); bond({ shiro: 1 }); await land(12); await wait(1500); const one = { greeter: NEKOBOND.greeter(), near: apart('shiro') < 80 };
      return JSON.stringify({ first, sat, left, round, spots: NEKO.SPOTS.chatora, stayed, after, one, errs }); })()"""))
    assert r['first'] == 'chatora', r   # the tie by the island's order: chatora, not ko1
    s = r['sat']
    assert s['greeter'] == 'chatora' and s['pose'] == 'sit' and s['apart'] < 80 and s['face'] == s['toHim'], s   # by him, sat facing him
    assert s['others'] == [False, False], s   # ko1 (2, later in the order) and shiro (1) do not come to him
    assert r['left']['greeter'] is None and r['left']['ms'] < 1500, r['left']   # he walked off: it goes
    assert any(sp[:2] == r['round']['at'] for sp in r['spots']), r['round']   # back at a spot of its own
    assert 1200 <= r['stayed'] <= 4000, r['stayed']   # left be: 15 s (1.5 s at a tenth)
    assert r['after']['pose'] == 'walk' or r['after']['apart'] > 80, r['after']   # on its way back
    assert r['one'] == {'greeter': None, 'near': False}, r['one']   # a paw is not enough
    assert r['errs'] == [], r['errs']

def test_a_four_paw_cat_follows(b):
    # §8.1: a cat at 4 paws greets and follows: the hero walks 300 px along the quay; the follower ends 50–70 px behind him, on his way
    # (its Y his, its X between where he set off and where he stopped), sat — trotting after him meanwhile, along his way, never ahead of
    # him. With another cat's card open (kuro's) he walks 200 px back and it waits, sat where it was; the card shut, it follows on
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 4, kuro: 3 });
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      await stroll([-200, 124]); await settled('ko1'); const start = [yh.X, yh.Y], track = [];
      yHeroWalk(y(), [start[0] + 300, 124]); while (walking() || pose('ko1') === 'walk') { track.push([yh.X, NEKO.where('ko1')[0] - 600, 370 - NEKO.where('ko1')[1], pose('ko1')]); await wait(40); }
      await settled('ko1'); const end = [yh.X, yh.Y], at = NEKO.where('ko1'), done = { follower: NEKOBOND.follower(), pose: pose('ko1'), apart: apart('ko1'), X: at[0] - 600, Y: 370 - at[1], face: facing('ko1') };
      NADE.open(y(), 'kuro'); await until(() => NADE.now(), 3000); const before = NEKO.where('ko1');
      await stroll([yh.X - 200, 124]); await wait(1500); const during = { at: NEKO.where('ko1'), pose: pose('ko1'), card: (NADE.now() || {}).id };
      NADE.close('route'); await until(() => pose('ko1') === 'walk', 4000); await settled('ko1'); const after = { apart: apart('ko1'), X: NEKO.where('ko1')[0] - 600, Y: 370 - NEKO.where('ko1')[1], heroX: yh.X };
      return JSON.stringify({ start, end, track, done, before, during, after, errs }); })()"""))
    d, (sx, sy), (ex, ey) = r['done'], r['start'], r['end']
    assert abs(ex - sx - 300) < 2 and abs(ey - 124) < 1, r   # he walked 300 px
    assert d['follower'] == 'ko1' and d['pose'] == 'sit' and 50 <= d['apart'] <= 70, d   # 50–70 px behind him, sat
    assert abs(d['Y'] - 124) <= 3 and sx - 1 <= d['X'] <= ex, d   # on his way
    assert d['face'] == 1, d   # facing him (he is on its right)
    moving = [t for t in r['track'] if t[3] == 'walk']
    assert len(moving) >= 5 and all(t[1] <= t[0] + 1 for t in moving), r['track'][:12]   # after him, never ahead of him
    assert r['during']['card'] == 'kuro' and r['during']['pose'] == 'sit' and r['during']['at'] == r['before'], r['during']   # it waits under another cat's card
    a = r['after']
    assert 50 <= a['apart'] <= 70 and abs(a['Y'] - 124) <= 3 and a['X'] > a['heroX'], a   # then on after him (he went left: it is right of him)
    assert r['errs'] == [], r['errs']

def test_a_redraw_keeps_the_follower_with_him(b):
    # R12 with the bond: the island drawn anew while こてつ follows him — in the same band (13:30) and in the next (14:12, the others put at
    # their spots for it) — it is drawn where it sat (not at a spot of its own), still his, and goes on after him: he walks 300 px, it ends
    # 50–70 px behind him
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 4 });
      await land(13); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1'); await stroll([-200, 124]); await settled('ko1');
      const redraw = async (h, to) => { const old = y(), was = NEKO.where('ko1'); TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; old.dataset.sig = 'x'; sceneMinute();
        await until(() => y() && y() !== old, 4000); await wait(60); const now = NEKO.where('ko1');
        const x = { moved: Math.hypot(now[0] - was[0], now[1] - was[1]), home: NEKO.SPOTS.ko1.some((s) => s[0] === now[0] && s[1] === now[1]), follower: NEKOBOND.follower(), drawn: Boolean(part('ko1')) };
        await stroll(to); await settled('ko1'); x.apart = apart('ko1'); return x; };
      const same = await redraw(13.5, [100, 124]), band = await redraw(14.2, [-200, 124]);
      return JSON.stringify({ same, band, errs }); })()"""))
    for k in ('same', 'band'):
        x = r[k]
        assert x['follower'] == 'ko1' and x['drawn'] and x['moved'] < 0.5 and not x['home'], (k, x)   # drawn where it sat, still his
        assert 50 <= x['apart'] <= 70, (k, x)   # and on after him
    assert r['errs'] == [], r['errs']

def test_gin_follows_far_and_looks_away(b):
    # §8.1: ぎん at 4 paws comes down off the shrine and follows 110–130 px behind; the hero turned back to face it, it sits — its head
    # turned away (nj-aside) — and comes no nearer; he walks on away from it, it follows again
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ hai: 4 });
      await land(12); await until(() => NEKOBOND.follower() === 'hai', 20000); await settled('hai');
      await stroll([-200, 124]); await settled('hai'); await stroll([100, 124]); await settled('hai');
      const behind = { apart: apart('hai'), Y: 370 - NEKO.where('hai')[1], X: NEKO.where('hai')[0] - 600, heroX: yh.X, aside: part('hai').querySelector('.nj-cat').classList.contains('nj-aside') };
      await stroll([yh.X - 30, 124]); await wait(400); const at = NEKO.where('hai');
      const looked = { flip: yh.flip, pose: pose('hai'), aside: part('hai').querySelector('.nj-cat').classList.contains('nj-aside'), apart: apart('hai') };
      await wait(1200); const still = { at: NEKO.where('hai'), was: at, aside: part('hai').querySelector('.nj-cat').classList.contains('nj-aside') };
      await stroll([yh.X + 200, 124]); await settled('hai'); const again = { apart: apart('hai'), aside: part('hai').querySelector('.nj-cat').classList.contains('nj-aside'), pose: pose('hai') };
      return JSON.stringify({ behind, looked, still, again, errs }); })()"""))
    b0 = r['behind']
    assert 110 <= b0['apart'] <= 130 and abs(b0['Y'] - 124) <= 3 and b0['X'] < b0['heroX'] and not b0['aside'], b0   # 110–130 px behind him, on his way
    lk = r['looked']
    assert lk['flip'] is True and lk['pose'] == 'sit' and lk['aside'], lk   # he faces it: sat, looking away
    assert r['still']['at'] == r['still']['was'] and r['still']['aside'], r['still']   # and no nearer while he does
    assert 110 <= r['again']['apart'] <= 130 and not r['again']['aside'] and r['again']['pose'] == 'sit', r['again']   # he walks away: after him again
    assert r['errs'] == [], r['errs']

def test_adoption_with_room(b):
    # §8.2: こてつ at 5 paws following; the boat tapped, 健二's 「かえるか？」, yes — 健二's 「お、その ねこ、ついて きたぞ。」, then みお's line for
    # こてつ and her question (the hero's yes and wait), each in its speaker's voice; yes: the hero's 「はい、いっしょに 帰ります。」, her goodbye to
    # こてつ, こてつ into the boat, 健二's 乗れ and the ride with こてつ aboard (the fade's picture); at the harbour the family card —
    # こてつが 家族に なりました！, its Chinese, its face; NK.home() has it, and back on 猫島 it is not drawn and has no button
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 5 });
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      const asked = await leave('boat'), talk = [];
      for (let i = 0; i < 3; i++) { talk.push(said()); if (i < 2) await next(); }
      const picks = replies(); await pick('adopt'); const yes = said(); await next(); const take = said(); const adoptedThen = NK.adopted('ko1'); await next();
      await until(() => pose('ko1') === 'sit' && NEKO.where('ko1')[1] < 230, 6000); const inBoat = { at: NEKO.where('ko1'), boat: [NEKO.BOAT.x, NEKO.BOAT.y], btn: Boolean(btn('ko1') && !btn('ko1').hidden) };
      const go1 = said(); await next();
      await until(() => y() && y().dataset.place === 'harbor', 8000); await until(() => document.querySelector('.got.nk-family'), 4000);
      const fam = document.querySelector('.got.nk-family'), famText = fam && text(fam.querySelector('.got-text b')), famZh = fam && text(fam.querySelector('.got-text small')), famFace = Boolean(fam && fam.querySelector('.got-art svg'));
      fam && fam.click(); await wait(400);
      const ride = caps.slice(), home = NK.home(); await land(12); const isle = { drawn: Boolean(part('ko1')), button: Boolean(btn('ko1')), others: Boolean(part('ko2')) };
      return JSON.stringify({ asked, talk, picks, yes, take, adoptedThen, inBoat, go1, ride, famText, famZh, famFace, home, isle, spoken, errs }); })()"""))
    assert r['asked']['ja'] == 'かえるか？' and r['asked']['replies'][0].startswith('boat:'), r['asked']
    assert r['talk'] == [plain(A['kenji'][0]), plain(A['leave']['ko1'][0]), plain(A['ask'][0])], r['talk']   # 健二, then みお's for こてつ, then her question
    assert r['picks'] == ['adopt:' + plain(A['yes'][0]), 'wait:' + plain(A['wait'][0])], r['picks']
    assert r['yes'] == plain(A['yes'][0]) and r['take'] == plain(A['take']['ko1'][0]) and r['adoptedThen'], r
    sp = r['spoken']
    for who, line in (('kenji', A['kenji'][0]), ('mio', A['leave']['ko1'][0]), ('mio', A['ask'][0]), ('hero', A['yes'][0]), ('mio', A['take']['ko1'][0])):
        assert [who, line] in sp, (who, line, sp)   # each in its speaker's voice
    ib = r['inBoat']
    assert abs(ib['at'][0] - (ib['boat'][0] - 24)) <= 2 and abs(ib['at'][1] - ib['boat'][1]) <= 4 and not ib['btn'], ib   # into the boat, no button on it
    assert r['go1'] == '乗れ。' and r['ride'][-1] == {'text': '⛵ 搭健二的船回みなと漁港', 'aboard': 'ko1', 'hero': True}, r['ride']   # the ride with it aboard, the hero with it
    assert r['famText'] == 'こてつが 家族に なりました！' and r['famZh'] == '虎鐵成為家人了！' and r['famFace'], r   # its family card
    assert r['home'] == ['ko1'] and r['isle'] == {'drawn': False, 'button': False, 'others': True}, r   # home; gone from the island
    assert r['errs'] == [], r['errs']

def test_adoption_wait(b):
    # §8.2: the hero's 「もう 少し 待って ください。」 — みお's 「わかりました。また 来て あげて くださいね。」, こてつ sits on the quay as the boat
    # leaves, not adopted, no family card; next time over it greets and follows again
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 5 });
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      await leave('boat'); await next(); await next(); await pick('wait'); const wait1 = said(); await next(); const ans = said(); await next();
      const quay = { pose: pose('ko1'), y: NEKO.where('ko1')[1], adopted: NK.adopted('ko1') }; const go1 = said(); await next();
      await until(() => y() && y().dataset.place === 'harbor', 8000); await wait(800); const fam = Boolean(document.querySelector('.got.nk-family')), ride = caps.slice();
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      return JSON.stringify({ wait1, ans, quay, go1, ride, fam, again: { follower: NEKOBOND.follower(), apart: apart('ko1') }, home: NK.home(), errs }); })()"""))
    assert r['wait1'] == plain(A['wait'][0]) and r['ans'] == plain(A['waitAns'][0]) and r['go1'] == '乗れ。', r
    assert r['quay']['pose'] == 'sit' and r['quay']['y'] > 236 and not r['quay']['adopted'], r['quay']   # sat on the quay as the boat goes
    assert r['ride'][-1] == {'text': '⛵ 搭健二的船回みなと漁港', 'aboard': None, 'hero': False} and not r['fam'] and r['home'] == [], r   # home with no cat aboard, no card
    assert r['again']['follower'] == 'ko1' and r['again']['apart'] < 80, r['again']   # it greets and follows again
    assert r['errs'] == [], r['errs']

def test_adoption_full(b):
    # §8.2: two home already (だいきち and ミケ): こてつ at 5 following — みお's three lines (the club's rule), no question; it stays. After
    # 21:00 (みお gone, R14) with two home: 健二's line and the hero's own 「また 来るね。」, no choice; it stays
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 5, tora: 5, mike: 5 }); state.neko.home = [{ id: 'tora', on: '2026-12-01' }, { id: 'mike', on: '2026-12-02' }]; saveState();
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      const drawn = { tora: Boolean(part('tora')), mike: Boolean(part('mike')) };
      await leave('boat'); const talk = []; for (let i = 0; i < 3; i++) { talk.push(said()); await next(); }
      const go1 = said(), quay = { pose: pose('ko1'), adopted: NK.adopted('ko1') }, mine = spoken.slice(); await next();
      await until(() => y() && y().dataset.place === 'harbor', 8000);
      await land(21.5, 'night'); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      await leave('boat'); const late = { line: said(), picks: replies() }; await next(); late.hero = said(); await next(); late.go = said(); late.adopted = NK.adopted('ko1');
      return JSON.stringify({ drawn, talk, go1, quay, home: NK.home(), mine, late, errs }); })()"""))
    assert r['drawn'] == {'tora': False, 'mike': False}, r   # the two at home are not on the island
    assert r['talk'] == [plain(l[0]) for l in A['full']] and r['go1'] == '乗れ。', r['talk']   # her three lines, then his 乗れ
    assert all(['mio', l[0]] in r['mine'] for l in A['full']) and ['kenji', A['kenji'][0]] not in r['mine'], r['mine']
    assert r['quay'] == {'pose': 'sit', 'adopted': False} and r['home'] == ['tora', 'mike'], r   # it stays
    lt = r['late']
    assert lt == {'line': plain(A['kenji'][0]), 'picks': [], 'hero': plain(A['later'][0]), 'go': '乗れ。', 'adopted': False}, lt   # after 21: his line, the hero's また来るね
    assert r['errs'] == [], r['errs']

def test_after_21_or_through_kenji(b):
    # ruling R14: at 21:30 (みお gone) 健二's line, then the hero's own two — 「こてつ、いっしょに 帰ろう。」 and 「また 来るね。」 — and none of
    # hers; his own yes takes it home. Leaving through 健二's talk on the island (a tap on him, not the boat) at 12:00: the same flow, ぶち
    # taken home. At 21:30 again 「また 来るね。」: it stays
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 5, ko3: 5 }); const out = {};
      await land(21.5, 'night'); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      out.late = { asked: await leave('boat'), line: said(), picks: replies() }; await pick('adopt'); out.late.hero = said(); await next(); out.late.adopted = NK.adopted('ko1'); out.late.go = said(); out.late.spoken = spoken.slice();
      await next(); out.late.card = await ashore();
      await land(12); await until(() => NEKOBOND.follower() === 'ko3', 15000); await settled('ko3');
      out.kenji = { asked: await leave('kenji'), talk: [said()] }; await next(); out.kenji.talk.push(said()); await next(); out.kenji.talk.push(said()); await pick('adopt'); await next(); await next();
      out.kenji.go = said(); out.kenji.adopted = NK.adopted('ko3'); await next(); out.kenji.card = await ashore();
      clean(); bond({ ko2: 5 }); await land(21.5, 'night'); await until(() => NEKOBOND.follower() === 'ko2', 15000); await settled('ko2');
      await leave('boat'); out.later = { picks: replies() }; await pick('later'); out.later.hero = said(); await next(); out.later.adopted = NK.adopted('ko2'); out.later.go = said();
      return JSON.stringify(Object.assign(out, { spoken, errs })); })()"""))
    late = r['late']
    assert late['asked']['ja'] == 'かえるか？' and late['line'] == plain(A['kenji'][0]), late   # 健二's line
    assert late['picks'] == ['adopt:' + plain(A['hero']['ko1'][0]), 'later:' + plain(A['later'][0])], late['picks']   # the hero's own two
    assert late['hero'] == plain(A['hero']['ko1'][0]) and late['adopted'] and late['go'] == '乗れ。' and late['card'], late   # his yes takes it home (its card at the harbour)
    assert ['hero', A['hero']['ko1'][0]] in late['spoken'] and not [w for w, _ in late['spoken'] if w == 'mio'], late['spoken']   # in his voice; none of hers
    k = r['kenji']
    assert k['asked']['ja'] == 'かえるか？' and k['talk'] == [plain(A['kenji'][0]), plain(A['leave']['ko3'][0]), plain(A['ask'][0])], k   # through 健二: the same flow
    assert k['go'] == '乗れ。' and k['adopted'] and k['card'], k
    lt = r['later']
    assert lt['hero'] == plain(A['later'][0]) and not lt['adopted'] and lt['go'] == '乗れ。', lt   # また 来るね: it stays
    assert ['hero', A['later'][0]] in r['spoken'], r['spoken']   # in his voice
    assert r['errs'] == [], r['errs']

def test_reduced_motion_adoption(b):
    # §8.1, §8.2: motion reduced — nobody greets or follows, nothing walks (3 s); leaving by boat with だいきち and ぶち at 5, だいきち (the
    # island's first at 5) is taken to have come along: the talk plays for it, yes takes it home (the ride with it aboard, its card)
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ clean(); bond({ tora: 5, ko3: 5 });
      await land(12); const p0 = JSON.stringify(NEKO.ISLE.map((id) => NEKO.where(id))); await wait(3000);
      const still = { greeter: NEKOBOND.greeter(), follower: NEKOBOND.follower(), same: JSON.stringify(NEKO.ISLE.map((id) => NEKO.where(id))) === p0, walking: NEKO.ISLE.filter((id) => pose(id) === 'walk') };
      await leave('boat'); const talk = [said()]; await next(); talk.push(said()); await next(); talk.push(said()); await pick('adopt'); await next(); const take = said(); await next(); const go1 = said(); await next();
      await until(() => y() && y().dataset.place === 'harbor', 8000); await until(() => document.querySelector('.got.nk-family'), 4000);
      const fam = text(document.querySelector('.got.nk-family .got-text b'));
      return JSON.stringify({ still, talk, take, go1, caps, fam, home: NK.home(), adopted3: NK.adopted('ko3'), errs }); })()"""))
    assert r['still'] == {'greeter': None, 'follower': None, 'same': True, 'walking': []}, r['still']   # nothing walks
    assert r['talk'] == [plain(A['kenji'][0]), plain(A['leave']['tora'][0]), plain(A['ask'][0])], r['talk']   # だいきち's talk all the same
    assert r['take'] == plain(A['take']['tora'][0]) and r['go1'] == '乗れ。', r
    assert r['caps'] and r['caps'][-1]['aboard'] == 'tora' and r['fam'] == 'だいきちが 家族に なりました！', r
    assert r['home'] == ['tora'] and r['adopted3'] is False, r
    assert r['errs'] == [], r['errs']

# t9's group at one of its stops on the island (as test_nade.py's TOUR9)
TOUR9 = """const tour9 = (sid) => { CRUISE.skipTo('t9'); const t = TOWN.CRUISE.TRIPS.find((x) => x.id === 't9'), k = t.stops.findIndex((s) => s.id === sid);
    state.cruise.on = { trip: 't9', step: k, stop: sid, place: 'nekojima', score: Object.fromEntries(t.stops.slice(0, k).flatMap((s) => s.lines.filter((l) => !Array.isArray(l)).map((l, j) => [s.id + '.' + j, 0]))) };
    saveState(); return CRUISE.bound('nekojima'); };"""

def test_a_tour_keeps_them_still(b):
    # §8.1: with t9's group on the island (as it lands there, with motion) no cat greets or follows and none walks; 健二 asks nothing, so no
    # adoption — NEKOBOND's leave takes nothing over
    r = json.loads(ev(b, "(async () => { " + MOTION + TOUR9 + """ clean(); bond({ kuro: 5, tora: 5, ko1: 4 });
      const bound = tour9('jinja'); await go('nekojima', 12); NEKOBOND.mount(y(), true); const p0 = JSON.stringify(NEKO.ISLE.map((id) => NEKO.where(id))); await wait(3000);
      return JSON.stringify({ bound, greeter: NEKOBOND.greeter(), follower: NEKOBOND.follower(), same: JSON.stringify(NEKO.ISLE.map((id) => NEKO.where(id))) === p0,
        walking: NEKO.ISLE.filter((id) => pose(id) === 'walk'), ask: NEKO.ask('kenji', 'nekojima'), leave: NEKOBOND.leave(y(), () => {}), errs }); })()"""))
    assert r['bound'] and r['greeter'] is None and r['follower'] is None and r['same'] and r['walking'] == [], r   # nothing by the bond on a tour
    assert r['ask'] is None and r['leave'] is False and r['errs'] == [], r

def test_the_bond_lines_reach_talkLines(b):
    # every new voiced line for the generator, in its speaker's voice: the hero's 「また 来るね。」 (R14) with his own word to each cat
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const all = talkLines(), A = TOWN.NK.adopt;
      return JSON.stringify({ later: all.some(([w, ja]) => w === 'hero' && ja === A.later[0]), hero: Object.values(A.hero).every((l) => all.some(([w, ja]) => w === 'hero' && ja === l[0])), zh: A.later[1] }); })()"""))
    assert r == {'later': True, 'hero': True, 'zh': '我會再來看你的。'}, r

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
