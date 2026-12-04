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
  // at the harbour with a cat come home: its family card up (over whatever comes next, till a tap or 5 s) — seen and tapped shut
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
    # §8.2: こてつ at 5 paws following; the boat tapped, 健二's 「かえるか？」, yes — 健二's 「その ねこ、ついて きたぞ。」 (R19), then みお's line for
    # こてつ and her question (the hero's yes and wait), each in its speaker's voice; yes: the hero's 「はい、いっしょに 帰ります。」, her goodbye to
    # こてつ, こてつ into the boat, 健二's 乗れ and the ride with こてつ aboard (the fade's picture); at the harbour the family card —
    # こてつが 家族に なりました！, its Chinese, its face; NK.home() has it, and back on 猫島 it is not drawn and has no button. The screen review
    # round 2 (item 4): under its Chinese, where it will live — 「うちの 庭で くらします。」 and 「牠會住在你家的院子。」 (TOWN.NK.adopt.lives, not
    # said aloud), quieter than the name line (smaller); the whole card in sight on an SE upright and sideways (320 × 568, 568 × 320): its face,
    # then its four lines in order under it, none over another nor over the face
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
      const famLines = fam ? [...fam.querySelector('.got-text').children].map((e) => text(e)) : [], famSizes = fam ? [...fam.querySelector('.got-text').children].map((e) => parseFloat(getComputedStyle(e).fontSize)) : [];
      fam && fam.click(); await wait(400);
      const ride = caps.slice(), home = NK.home(); await land(12); const isle = { drawn: Boolean(part('ko1')), button: Boolean(btn('ko1')), others: Boolean(part('ko2')) };
      const lives = TOWN.NK.adopt.lives, livesSaid = talkLines().some(([, ja]) => Boolean(lives) && ja === lives[0]);
      return JSON.stringify({ asked, talk, picks, yes, take, adoptedThen, inBoat, go1, ride, famText, famZh, famFace, famLines, famSizes, lives, livesSaid, home, isle, spoken, errs }); })()"""))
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
    assert r['famLines'] == ['こてつが 家族に なりました！', '虎鐵成為家人了！', 'うちの 庭で くらします。', '牠會住在你家的院子。'], r['famLines']   # under its Chinese, its own Chinese under it
    sz = r['famSizes']
    assert len(sz) == 4 and abs(sz[2] - 15) <= 1 and abs(sz[3] - 13) <= 1 and sz[2] < sz[0], sz   # quieter than the name line: about 15 px, its Chinese 13
    assert r['home'] == ['ko1'] and r['isle'] == {'drawn': False, 'button': False, 'others': True}, r   # home; gone from the island
    assert r.get('lives') == ['うちの {庭|にわ}で くらします。', '牠會住在你家的院子。'] and r['livesSaid'] is False, (r.get('lives'), r['livesSaid'])   # where it lives: not said aloud
    assert r['errs'] == [], r['errs']
    # the whole card in sight on an SE upright and sideways: its face and its four lines inside the screen, the lines in order under the face,
    # none over another nor over it; nothing to scroll sideways
    fit = """(async () => { document.querySelectorAll('.got').forEach((g) => g.remove()); NK.familyCard('ko1'); await new Promise((q) => setTimeout(q, 900));
      const c = document.querySelector('.got.nk-family'), R = (e) => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom].map((v) => Math.round(v * 10) / 10); };
      const out = { vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, face: R(c.querySelector('.got-art > svg')), lines: [...c.querySelector('.got-text').children].map(R) }; c.click(); return JSON.stringify(out); })()"""
    sizes = [(320, 568), (568, 320)]
    steps = [("nav", URL), ("wait", READY)]
    for w, h in sizes:
        steps += [("metrics", (w, h, True)), ("eval", fit)]
    out = b.run(steps, timeout=60)
    for (w, h), s in zip(sizes, out):
        x = json.loads(s)
        inside = lambda q: q[0] >= -0.5 and q[1] >= -0.5 and q[2] <= x['vw'] + 0.5 and q[3] <= x['vh'] + 0.5
        assert x['vw'] == w and x['sw'] <= w and len(x['lines']) == 4, (w, h, x)
        assert inside(x['face']) and all(inside(q) for q in x['lines']), (w, h, 'in sight', x)
        assert x['face'][3] <= x['lines'][0][1] + 0.5, (w, h, 'its lines under its face, clear of it', x)
        assert all(x['lines'][i][3] <= x['lines'][i + 1][1] + 0.5 for i in range(3)), (w, h, 'its lines in order, none over another', x)
    # its four lines get time to be read (the screen review, round 2): still up at 4.5 s, shut by itself by 5.6 s (a 獲得 popup: 3.2 s)
    stay = """(async () => { document.querySelectorAll('.got').forEach((g) => g.remove()); const at = (ms) => new Promise((q) => setTimeout(q, ms));
      NK.familyCard('ko1'); await at(4500); const up = Boolean(document.querySelector('.got.nk-family:not(.out)')); await at(1100);
      const gone = !document.querySelector('.got.nk-family'); NK.familyCard('ko1'); await at(300); document.querySelector('.got.nk-family').click(); await at(400);
      return JSON.stringify({ up, gone, tapped: !document.querySelector('.got.nk-family') }); })()"""
    x = json.loads(b.run([("nav", URL), ("wait", READY), ("eval", stay)], timeout=60)[-1])
    assert x == {'up': True, 'gone': True, 'tapped': True}, x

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

# ======== fix round 1 (the task review) ========
# the low crates' and the bench's tops as seen (test_nade.py's): from a cat's feet just before them to a little past their top, in the
# hero's units [X0, X1, Y0, Y1]
def topbands(g):
    H, HT, B = g['hako'], g['top'], g['bench']
    return [[H[0][0] - 600, H[-1][0] + 40 - 600, 370 - (HT + 22), 370 - HT + 6], [B['x'] - 600, B['x'] + B['w'] - 600, 370 - (B['y'] + 24), 370 - (B['y'] - 26) + 6]]

def test_the_follower_keeps_off_the_bench_and_crate_tops(b):
    # B11 with the bond (Important 1): the hero walks off the landing along Y 96 to X 40 — behind the bench, round the low crates by their
    # corners — こてつ following: every animation frame of it clear of both tops (none within 8 px of either's span with its feet between
    # theirs and a little past their top), though he walks in them; it ends with him
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 4 });
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      const s = [], h = []; let on = true; const tick = () => { const [x, yy] = NEKO.where('ko1'); s.push([x - 600, 370 - yy]); h.push([yh.X, yh.Y]); if (on) requestAnimationFrame(tick); };
      requestAnimationFrame(tick); yHeroWalk(y(), [40, 96]); await until(() => !walking(), 8000); await settled('ko1'); on = false;
      return JSON.stringify({ s, h, geo: { hako: NEKO.HAKO, top: NEKO.HAKO_TOP, bench: NEKO.BENCH }, apart: apart('ko1'), hero: [yh.X, yh.Y], errs }); })()"""))
    bands = topbands(r['geo'])
    on_top = lambda X, Y: [k for k, (x0, x1, y0, y1) in enumerate(bands) if y0 <= Y <= y1 and x0 - 8 <= X <= x1 + 8]
    assert {k for p in r['h'] for k in on_top(*p)} == {0, 1}, r['h'][::10]   # he walked behind both (so this can fail)
    assert abs(r['hero'][0] - 40) < 2 and r['apart'] < 90, r   # there, the cat with him
    assert [p for p in r['s'] if on_top(*p)] == [], [p for p in r['s'] if on_top(*p)][:10]   # never on either's top
    assert r['errs'] == [], r['errs']

def test_a_cat_with_more_paws_takes_over(b):
    # §8.1, one at most, the most paws (Minor 7): ko1 at 4 follows; kuro come to 4 too (a tie, kuro first in the island's order) changes
    # nothing; kuro at 5 takes over — it comes to him and follows, ko1 goes back to a spot of its own. It takes over once it is free: one
    # mid-stroll as it comes to 5 walks on to its spot and sits first (NEKO's loose; probed 2026-12-04: up to 4 s alone, more under the
    # full run's load — the 3 s this waited failed whenever kuro was strolling)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 4 });
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      bond({ kuro: 4 }); await wait(1200); const tie = NEKOBOND.follower();
      bond({ kuro: 5 }); await until(() => NEKOBOND.follower() === 'kuro', 15000); const over = NEKOBOND.follower();
      await until(() => pose('kuro') === 'sit' && apart('kuro') < 80, 20000);
      const mine = () => NEKO.SPOTS.ko1.some((s) => s[0] === NEKO.where('ko1')[0] && s[1] === NEKO.where('ko1')[1]); await until(() => pose('ko1') !== 'walk' && mine(), 20000);
      return JSON.stringify({ tie, over, kuro: { apart: apart('kuro'), pose: pose('kuro') }, ko1: { spot: mine(), pose: pose('ko1') }, errs }); })()"""))
    assert r['tie'] == 'ko1' and r['over'] == 'kuro', r   # a tie changes nothing; more paws take over
    assert r['kuro']['apart'] < 80 and r['kuro']['pose'] == 'sit', r   # kuro with him
    assert r['ko1']['spot'] and r['ko1']['pose'] != 'walk', r   # ko1 back at a spot of its own
    assert r['errs'] == [], r['errs']

def test_gin_walks_off_and_comes_back_to_follow(b):
    # §8.1 with ぎん's プイッ (Minor 7): ぎん at 4 following walks off (its card's walk-off: nj-away in the scene) — let go at once, out of
    # sight, no button; back home 30–60 s later (3–6 s at a tenth) it comes down to him again and follows — he walks off away from it (it
    # came from his right; facing it he would have it sat looking away), it ends 110–130 px behind him
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ hai: 4 });
      await land(12); await until(() => NEKOBOND.follower() === 'hai', 20000); await settled('hai');
      yReplay(part('hai'), 'nj-away', 4200); await until(() => !NEKOBOND.follower(), 2000); const off = { follower: NEKOBOND.follower(), btn: btn('hai').hidden };
      const shown = () => getComputedStyle(part('hai').querySelector('.nj-cat')).display !== 'none'; await until(() => !shown(), 4000); const gone = !shown();
      await until(() => NEKOBOND.follower() === 'hai', 20000); const back = NEKOBOND.follower(); await stroll([-520, 110]); await settled('hai');
      return JSON.stringify({ off, gone, back, apart: apart('hai'), btn: btn('hai').hidden, errs }); })()"""))
    assert r['off'] == {'follower': None, 'btn': True} and r['gone'], r   # let go, out of sight, no button
    assert r['back'] == 'hai' and 110 <= r['apart'] <= 130 and r['btn'] is False, r   # back: after him again
    assert r['errs'] == [], r['errs']

def test_an_abandoned_boat_talk_lets_it_follow_again(b):
    # Minor 2: こてつ at 5 following; the boat, yes, 健二's line — and the hero leaves the talk by the menu (the yard) and comes back to the
    # island: こてつ follows him again, and leaving by boat it is talked of again
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ ko1: 5 });
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); await settled('ko1');
      await leave('boat'); const first = said(); await go('yard', 12); const away = Boolean(card());
      await go('nekojima', 12); await until(() => NEKOBOND.follower() === 'ko1', 6000); const again = NEKOBOND.follower(); await settled('ko1');
      await leave('boat'); const second = said();
      return JSON.stringify({ first, away, again, second, errs }); })()"""))
    assert r['first'] == plain(A['kenji'][0]) and not r['away'], r   # the talk begun, then left by the menu
    assert r['again'] == 'ko1' and r['second'] == plain(A['kenji'][0]), r   # following again, and talked of again
    assert r['errs'] == [], r['errs']

def test_a_five_paw_greeter_on_its_way_is_talked_of(b):
    # Minor 3: ぎん at 5 coming down from the shrine to greet him — he goes straight to the boat and says yes before it gets there: it is
    # talked of all the same (健二's line, みお's for ぎん), and yes takes it home
    A = nk(b)
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ hai: 5 });
      await land(12); const coming = { greeter: NEKOBOND.greeter(), follower: NEKOBOND.follower() };
      await leave('boat'); const talk = [said()]; await next(); talk.push(said()); await next(); await pick('adopt'); await next(); await next();
      return JSON.stringify({ coming, talk, adopted: NK.adopted('hai'), errs }); })()"""))
    assert r['coming'] == {'greeter': 'hai', 'follower': None}, r   # on its way, not following yet
    assert r['talk'] == [plain(A['kenji'][0]), plain(A['leave']['hai'][0])] and r['adopted'], r
    assert r['errs'] == [], r['errs']

def test_a_raised_cat_cut_short_goes_home(b):
    # Minor 6: だいきち at 2 greets him off the boat; he walks off and it heads back up to the crates — cut short on its way (the island drawn
    # anew in the same band; again, the page hidden on its way and shown) it is home again in its own pose: asleep on the crates, the hero's
    # way to it a step to its side, looking up
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); bond({ tora: 2 });
      const hide = (v) => { if (v) Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); else delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); };
      const look = () => { const t = PLACE_USE.nekojima.find((q) => q.id === 'tora'); return { at: NEKO.where('tora'), pose: pose('tora'), home: NEKO.CAT_AT.tora.slice(0, 2), back: t.back, hero: t.pose }; };
      const homeward = async () => { await land(12); await until(() => pose('tora') === 'sit' && apart('tora') < 80, 15000); await stroll([yh.X + 200, 124]); await until(() => pose('tora') === 'walk', 4000); await wait(500); };
      await homeward(); const old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() !== old, 4000); await wait(100); const redrawn = look();
      await homeward(); hide(true); await wait(200); const hidden = look(); hide(false); await wait(200); const shown = look();
      return JSON.stringify({ redrawn, hidden, shown, errs }); })()"""))
    for k in ('redrawn', 'shown'):
        x = r[k]
        assert x['at'] == x['home'] and x['pose'] == 'home' and x['back'] == 1 and x['hero'] == 'look', (k, x)   # home in its own pose
    assert r['hidden']['at'] != r['hidden']['home'], r['hidden']   # (stopped on its way while hidden: so this can fail)
    assert r['errs'] == [], r['errs']

def test_an_adopted_cat_keeps_no_spot(b):
    # Minor 8: こてつ adopted — the island drawn anew at an hour that had put it at a spot of its own away from home keeps none for it (no
    # spot of the island's held for a cat not there): not drawn, and NEKO has it nowhere but its unused home
    r = json.loads(ev(b, "(async () => { " + MOTION + """ clean(); let h0 = null;
      for (const h of [8, 12, 16, 20]) { await go('nekojima', h); const [x, yy] = NEKO.where('ko1'); if (x !== NEKO.CAT_AT.ko1[0] || yy !== NEKO.CAT_AT.ko1[1]) { h0 = h; break; } }
      const spot = NEKO.where('ko1'); state.neko.home = [{ id: 'ko1', on: todayStr() }]; saveState(); await go('nekojima', h0);
      return JSON.stringify({ h0, spot, where: NEKO.where('ko1'), home: NEKO.CAT_AT.ko1.slice(0, 2), drawn: Boolean(part('ko1')), errs }); })()"""))
    assert r['h0'] is not None, r   # an hour that has it away from home (so this can fail)
    assert not r['drawn'] and r['where'] == r['home'] and r['where'] != r['spot'], r
    assert r['errs'] == [], r['errs']

def test_a_greeter_may_sit_where_mio_stood_once_she_is_gone(b):
    # the final review (M4): a greeter's seat is kept clear of みお's figure at her stall only while she is there (NK.stallOpen, 10–21) —
    # こてつ at 2 paws, coming over from the right: at 12:00 it sits by him clear of her; at 21:30, her table packed and she gone, at the
    # seat nearest it, where she stood by day. Each landing on a page of its own (landed again on the same page, it would still be sat
    # at the seat it had: the nearest to it)
    js = lambda h, light: "(async () => { " + MOTION + """ const m = TOWN.SPOTS.nekojima.stall, her = [m.X + 600, 370 - m.Y];
      const inHer = (p) => Math.abs(p[0] - her[0]) < 40 && p[1] > her[1] - 90 && p[1] < her[1] + 16;   // within her figure, or just before her feet
      clean(); bond({ ko1: 2 }); await land(HOUR, 'LIGHT');
      const sat = await until(() => NEKOBOND.greeter() === 'ko1' && pose('ko1') === 'sit' && apart('ko1') < 80, 15000), at = NEKO.where('ko1');
      return JSON.stringify({ sat: Boolean(sat), at, inHer: inHer(at), open: NK.stallOpen(), mio: Boolean(y().querySelector('.npc-mio')), errs }); })()""".replace('HOUR', str(h)).replace('LIGHT', light)
    n, l = json.loads(ev(b, js(12, 'day'))), json.loads(ev(b, js(21.5, 'night')))
    assert n['sat'] and n['open'] and n['mio'] and not n['inHer'] and n['errs'] == [], n   # by day: by him, clear of her
    assert l['sat'] and not l['open'] and not l['mio'] and l['inHer'] and l['errs'] == [], l   # she is gone: the seat nearest it, where she stood

def test_the_watch_on_the_hero_ends_with_the_island(b):
    # the final review (M5): NEKOBOND's watch on the hero (a MutationObserver on his figure) is let go as the island leaves the page
    # (NEKO.halt), not kept on till the next landing; landed again, one watches him anew
    r = json.loads(ev(b, "(async () => { " + MOTION + """ const made = [], MO = window.MutationObserver;
      window.MutationObserver = class extends MO { constructor(f) { super(f); this.on = []; this.off = false; made.push(this); } observe(t, o) { this.on.push(t); return super.observe(t, o); } disconnect() { this.off = true; return super.disconnect(); } };
      const watching = () => made.filter((w) => !w.off && w.on.some((t) => t.classList && t.classList.contains('yhero'))).length;
      clean(); bond({ ko1: 4 }); await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); const there = watching();
      await go('harbor', 12); await wait(200); const gone = watching();
      await land(12); await until(() => NEKOBOND.follower() === 'ko1', 15000); const again = watching();
      window.MutationObserver = MO; return JSON.stringify({ there, gone, again, errs }); })()"""))
    assert r == {'there': 1, 'gone': 0, 'again': 1, 'errs': []}, r   # one watch on the island, none once it is gone, one again back there

def test_the_rides_picture_is_lit_as_the_hour(b):
    # the screen review (2026-12-04): the picture in the ride's fade with a cat aboard (NEKO's aboardArt) was day blue by night — a day's
    # photo in a night's fade. It is lit as the page's hour (--day), as the scenes are: by day as drawn (its sea #4f86b8, its sky #a9d4ee to
    # #e4f2fa); by night in the island's night sea colours at that hour (a fifth of each day colour in its night one: its sea about the
    # island's sea, its sky about the island's far sea) and its waves dimmed as the island's glints; the boat in its own colours either way
    # (as the hero and the cat: as they are drawn)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ clean(); const out = {};
      for (const [light, h] of [['day', 12], ['night', 22]]) {
        await go('nekojima', h, light); const isle = { sea: getComputedStyle(y().querySelector('.land .sea')).fill, far: getComputedStyle(y().querySelector('.land .sea-far')).fill };
        NEKO.ride('harbor', 'kuro'); const v = document.querySelector('.cruise-travel .nj-aboard'), sv = v && v.querySelector(':scope > svg');
        const sea = sv && sv.firstElementChild, wave = sea && sea.nextElementSibling;   // the picture's sea (the first thing drawn in it) and its waves (the next)
        const hull = v && [...v.querySelectorAll('.hc')].find((e) => e.style.getPropertyValue('--c').trim() === '#d0574b');
        out[light] = v ? { day: getComputedStyle(document.body).getPropertyValue('--day').trim(), sea: getComputedStyle(sea).fill, bg: getComputedStyle(sv).backgroundImage,
          wave: getComputedStyle(wave).strokeOpacity, hull: hull ? getComputedStyle(hull).fill : null, cat: Boolean(v.querySelector('[data-cat="kuro"]')), isle } : null;
        await until(() => y() && y().dataset.place === 'harbor', 8000); await until(() => !document.querySelector('.cruise-travel'), 6000); document.querySelectorAll('.got').forEach((g) => g.remove());
      }
      return JSON.stringify(out); })()"""))
    def rgbs(s):   # every colour in a computed value, as 0–255 channels (rgb() or color(srgb …))
        out = [tuple(float(v) for v in m) for m in re.findall(r'rgba?\(([\d.]+), ([\d.]+), ([\d.]+)', s or '')]
        out += [tuple(float(v) * 255 for v in m) for m in re.findall(r'color\(srgb ([\d.]+) ([\d.]+) ([\d.]+)', s or '')]
        return out
    near = lambda a, c, d: all(abs(p - q) <= d for p, q in zip(a, c))
    dy, nt = r['day'], r['night']
    assert dy and nt and dy['day'] == '1.000' and nt['day'] == '0.000' and dy['cat'] and nt['cat'], r
    assert near(rgbs(dy['sea'])[0], (79, 134, 184), 1.5) and [tuple(round(v) for v in c) for c in rgbs(dy['bg'])] == [(169, 212, 238), (228, 242, 250)] and float(dy['wave']) == 0.7, dy   # by day as drawn
    sea, isle, far = rgbs(nt['sea'])[0], rgbs(nt['isle']['sea'])[0], rgbs(nt['isle']['far'])[0]
    assert near(sea, isle, 8), (sea, isle, 'by night about the island\'s sea at that hour')
    top, low = rgbs(nt['bg'])
    assert max(top) < 100 and near(low, far, 16) and sum(top) < sum(low), (top, low, far, 'its sky by night: dark at the top, about the island\'s far sea low down')
    assert abs(float(nt['wave']) - 0.25) < 0.01, nt['wave']   # its waves dimmed as the island's glints
    assert rgbs(dy['hull'])[0] == rgbs(nt['hull'])[0] == (208.0, 87.0, 75.0), (dy['hull'], nt['hull'])   # the boat as drawn, by night too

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
