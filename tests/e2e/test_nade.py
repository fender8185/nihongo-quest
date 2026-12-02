"""2026-12-02 (docs/superpowers/specs/2026-12-02-nade-cats-design.md §3, §5, §6): 嚕貓 — a cat you can reach, tapped, walks the hero
over, greets him in the scene and opens a close-up of its own (NADE): its kind as the title, the stage (the hero's head and shoulders at
the back, the cat lying in front by the place's own backdrop), the hero's line in a bubble, 中文 and 「またね」. 「またね」 (or Escape)
says goodbye and the cat answers in the scene; a route change shuts it at once and silently. Thirteen cats open it (猫島's nine within
reach and the town's four); the roof cat and the awning cat do not. It fits every screen, holds when the yard is drawn anew behind it,
and is drawn still when motion is reduced. Its lines are the hero's, voiced, and checked.
Petted (§3.4–3.7, Task 2): strokes raise each cat's mood by its character and it answers past each mark; the back with the fur counts
more; the belly by character (the trap, loved, a swat, a kitten's play); the tail; walking off; a kitten's pounce; a sleeper woken; part
names; a stroke slid off the stage or cancelled; no sound; five rounds leaving nothing running; never over the eating or a talk; the
parts touched where they are drawn.
猫島's cats about (§4, Task 3): the six on the ground at spots of their own by the hour's band; a stroll with its layer and button going
along; one tapped on its way stops; a kitten's sibling following; all still at home on a tour and with motion reduced; their own doings
now and then; nothing left running once the island is left.
The final review's fixes: a toast never seen over the card (kept out of sight behind it and shown again as it shuts); what the hero
still had to say dropped as a cat walks off; the island waiting while a close-up is open; one doing a part at a time (hai's walk off)."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8822
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=90)[-1]

# the page's helpers (as test_cruise_places.py's): motion reduced so walks are over at once; to a place at an hour of the world (h) in
# the light of day or night; the close-up's card, its title and the hero's line (readings left out), a use button tapped
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place, h = 10, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(50); return f(); };
  const text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
  const plain = (s) => s.replace(/\\{([^|}]+)\\|[^}]+\\}/g, '$1');
  const card = () => document.querySelector('.nade-card'), title = () => text(document.querySelector('.nade-title')), said = () => text(document.querySelector('.nade-say'));
  const tap = (id) => { const b = y() && y().querySelector(`.use-btn[data-use="${id}"]`); if (b) b.click(); return Boolean(b); };"""
# a main-course account past t9 (猫島's trip) with 健二 having brought the hero over (nq_neko), no tour under way, no town event waiting
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm9';
  state.met = { koharu: 1, mugi: 1 }; state.town = { done: { 'm1-6': '2026-11-09', 'm1-7': '2026-11-09' }, seen: {}, stops: { castle: 1 }, talks: {} };
  state.cruise = { done: { t9: '2026-11-09' }, on: null }; saveState(); DAILY_CACHE = null;
  localStorage.removeItem('nq_wake'); localStorage.removeItem('nq_cruise_force'); localStorage.removeItem('nq_cruise_told'); localStorage.setItem('nq_neko', '1'); TOWN.EVENTS = [];
  """ + KIT
# the same with motion as the page has it (no reduced-motion override): to see that a check of stillness can fail
OVERRIDE = "const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));"
MOTION = FRESH.replace(OVERRIDE, "")
assert OVERRIDE in FRESH and MOTION != FRESH
PARTS = ['nade-head', 'nade-ears', 'nade-eyes', 'nade-mouth', 'nade-whiskers', 'nade-blush', 'nade-tail', 'nade-paws', 'nade-body']   # spec §3.3: each moving part a group of its own

def test_tapping_a_cat_on_the_island_opens_its_close_up(b):
    # spec §3.1, §3.6: the tabby asleep on the crates tapped — the hero goes over, it purrs in the scene, and the close-up opens: キジトラ, the
    # stage drawn, the bubble empty (a sleeper: no line till it wakes, its 「Zz」 up), 「またね」 in focus, star-eyed; the calico tapped next
    # replaces it, and the hero opens with one of his open lines
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12); const btn = tap('tora'); const opened = await until(() => card(), 3000);
      const t = { btn, opened: Boolean(opened), title: title(), svg: Boolean(document.querySelector('.nade-stage svg')), bubble: text(document.querySelector('.nade-bubble')),
        focus: Boolean(document.activeElement && document.activeElement.classList.contains('nade-ok')), now: NADE.now(), pops: [...document.querySelectorAll('.nade-pop')].map((e) => e.textContent.trim()),
        dialog: card() && [card().getAttribute('role'), card().getAttribute('aria-label')], parts: """ + json.dumps(PARTS) + """.map((c) => document.querySelectorAll('.nade-stage svg .' + c).length) };
      tap('mike'); await until(() => card() && title().includes('三毛猫'), 3000);
      const m = { title: title(), said: said(), opens: TOWN.NADE.say.open.map((l) => plain(l[0])), cards: document.querySelectorAll('.nade-card').length, now: NADE.now() };
      NADE.close('route'); return JSON.stringify({ t, m, errs }); })()"""))
    t, m = r['t'], r['m']
    assert t['btn'] and t['opened'] and 'キジトラ' in t['title'] and t['svg'], t
    assert t['bubble'] == '' and 'Zz' in t['pops'] and t['focus'] and t['dialog'] == ['dialog', '摸貓'], t
    assert t['parts'] == [1] * len(PARTS), dict(zip(PARTS, t['parts']))   # head, ears, eyes, mouth, whiskers, blush, tail, paws, body: one group each
    n = t['now']
    assert n['id'] == 'tora' and n['pose'] == 'loaf' and n['eyes'] == 'shut' and n['face'] == 'drool' and n['leaving'] is False and n['purr'] == 0, n
    assert '三毛猫' in m['title'] and m['said'] in m['opens'] and m['cards'] == 1 and m['now']['id'] == 'mike' and m['now']['eyes'] == 'open', m
    assert r['errs'] == [], r

def test_every_reachable_cat_opens_and_the_others_do_not(b):
    # spec §3.1, §5: the thirteen — 猫島's nine within reach and the harbour's, 月の湯's, 公民館's and ゆかた屋's — each opens its close-up with
    # its own kind; the roof cat (hachi) and the town's awning cat keep only their tap
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {};
      for (const [id, c] of Object.entries(NADE.CATS)) {
        NADE.close('route'); await go(c.place, 12);
        const t = (PLACE_USE[c.place] || []).find((q) => q.fx === c.fx);
        if (!t || !tap(t.id)) { out[id] = 'no button'; continue; }
        await until(() => card(), 3000);
        out[id] = { place: c.place, title: title(), want: plain(TOWN.NADE.kind[c.kind][0]), now: (NADE.now() || {}).id || null };
      }
      NADE.close('route');
      await go('nekojima', 12); tap('hachi'); await wait(3000); const hachi = Boolean(card());
      await go('town', 12); const awning = tap('cat'); await wait(3000); const awn = Boolean(card());
      return JSON.stringify({ out, n: Object.keys(NADE.CATS).length, hachi, awning, awn, errs }); })()"""))
    assert r['n'] == 13, r
    want = {'tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3', 'minato', 'sento', 'kominkan', 'yudori'}
    assert set(r['out']) == want, r['out'].keys()
    for k, x in r['out'].items():
        assert isinstance(x, dict) and x['now'] == k and x['want'] and x['want'] in x['title'], (k, x)
    assert {x['place'] for x in r['out'].values()} == {'nekojima', 'harbor', 'sento', 'kominkan', 'yudori'}, r['out']
    assert not r['hachi'] and r['awning'] and not r['awn'], r
    assert r['errs'] == [], r

def test_mata_ne_says_goodbye_and_the_cat_answers_in_the_scene(b):
    # spec §3.1: 「またね」 — the hero says 「また 来るね。」 at once (Ruling R1: a plain line, no 〜), the card goes about a second later and
    # the cat plays its own doing in the scene; Escape on a fresh card the same; a route change shuts it at once, no line said
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12);
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx) fx.push(e.dataset.fx + '.' + [...e.classList].join('.')); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      const spoken = [], realS = speakAs; speakAs = (who, ja, cry) => { spoken.push([who, ja]); return realS(who, ja, cry); };
      const byeRaw = TOWN.NADE.say.bye[0][0], bye = plain(byeRaw);   // as said (its marks), as the bubble shows it (no readings)
      const round = async (id, how) => { NADE.open(y(), id); await until(() => card(), 2000); fx.length = 0; spoken.length = 0; const t0 = Date.now();
        if (how === 'button') document.querySelector('.nade-ok').click(); else document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
        await until(() => said() === bye, 300); const line = { said: said(), at: Date.now() - t0, spoken: spoken.slice() };
        await until(() => !card(), 2000); const gone = Date.now() - t0; await wait(50);
        return { line, gone, cardGone: !card(), fx: fx.slice(), fxc: NADE.CATS[id].fx + '.' + NADE.CATS[id].fxc }; };
      const button = await round('kuro', 'button'), esc = await round('shiro', 'escape');
      NADE.open(y(), 'mike'); await until(() => card(), 2000); spoken.length = 0; fx.length = 0; location.hash = '#/harbor'; await wait(80);
      const routed = { cardGone: !card(), spoken: spoken.filter((s) => plain(s[1]) === bye), fx: fx.filter((f) => f.startsWith('njMike')) };
      speakAs = realS; return JSON.stringify({ button, esc, routed, bye, byeRaw, errs }); })()"""))
    assert r['bye'] == 'また 来るね。', r['bye']   # the goodbye's wording, readings left out
    for k in ('button', 'esc'):
        x = r[k]
        assert x['line']['said'] == r['bye'] and x['line']['at'] <= 300 and ['hero', r['byeRaw']] in x['line']['spoken'], (k, x)   # shown and said at once, in his voice
        assert x['cardGone'] and 600 <= x['gone'] <= 2000, (k, x)   # about a second after the line
        assert any(f.startswith(x['fxc'].split('.')[0] + '.') and x['fxc'].split('.')[1] in f.split('.') for f in x['fx']), (k, x)   # its own doing in the scene
    assert r['routed'] == {'cardGone': True, 'spoken': [], 'fx': []}, r['routed']
    assert r['errs'] == [], r

def test_the_close_up_fits_every_screen(b):
    # spec §3.2: at every size the title, the whole stage, the bubble and the button row are on the screen from the start, nothing scrolls
    # sideways; at 360×640 the stage is at least 300 px wide and it stops growing about 420 px on a tablet or a laptop; a phone turned
    # sideways (844×390) scrolls inside the card to reach 「またね」. A toast that comes up meanwhile (公民館's cat's word, say) is never
    # seen over it: kept out of sight while it is open (the final review's Important 1, Ruling R5)
    sizes = [(360, 640, True), (390, 844, True), (430, 932, True), (320, 568, True), (375, 667, True), (375, 553, True), (768, 1024, False), (1280, 800, False)]
    # as it opens (the sleeper: its bubble empty), then with the longest line in the bubble and its Chinese shown under it, and a toast up
    # (up: shown by toast(); seen: and to be seen — not hidden, not faded out; over: seen where the card is)
    measure = """(async () => { const out = [], text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
      for (const worst of [false, true]) {
        if (worst) { NADE.run('say', 'tail'); const z = document.querySelector('.nade-zh-btn'); if (z.getAttribute('aria-pressed') !== 'true') z.click(); toast('布告欄上在找的貓……就坐在布告欄底下嘛！', 4000); }
        else { NADE.close('route'); NADE.open(document.querySelector('#view .yard'), 'tora'); }
        await new Promise((q) => setTimeout(q, 300));
        const R = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
        const T = () => { const t = document.getElementById('toast'), cs = getComputedStyle(t), a = R('#toast'), c = R('.nade-card'), seen = t.classList.contains('show') && cs.visibility !== 'hidden' && +cs.opacity > 0;
          return { up: t.classList.contains('show'), seen, over: seen && a[0] < c[2] && a[2] > c[0] && a[1] < c[3] && a[3] > c[1], at: a }; };
        out.push({ worst, vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, said: text(document.querySelector('.nade-say')), zh: text(document.querySelector('.nade-zh')),
          title: R('.nade-title'), stage: R('.nade-stage'), bubble: R('.nade-bubble'), foot: R('.nade-foot'), ok: R('.nade-ok'), toast: worst ? T() : null }); }
      return JSON.stringify(out); })()"""
    steps = [("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + " await go('nekojima', 12); return 1; })()")]
    for w, h, mobile in sizes:
        steps += [("metrics", (w, h, mobile)), ("eval", measure)]
    steps += [("metrics", (844, 390, True)), ("eval", """(async () => { NADE.close('route'); NADE.open(document.querySelector('#view .yard'), 'tora'); await new Promise((q) => setTimeout(q, 300));
      const ok = document.querySelector('.nade-ok'); ok.scrollIntoView({ block: 'nearest' }); await new Promise((q) => setTimeout(q, 150));
      const r = ok.getBoundingClientRect(); return JSON.stringify({ vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, ok: [r.left, r.top, r.right, r.bottom] }); })()""")]
    out = b.run(steps, timeout=120)
    for (w, h, _), s in zip(sizes, out[1:-1]):
        for x in json.loads(s):
            assert x['vw'] == w and x['sw'] <= x['vw'], (w, h, x)
            assert not x['worst'] or (x['said'] and x['zh']), (w, h, x)   # the worst case is what it says it is
            for k in ('title', 'stage', 'bubble', 'foot'):
                l, t, rr, bb = x[k]
                assert l >= 0 and t >= 0 and rr <= x['vw'] and bb <= x['vh'], (w, h, k, x)   # on the screen from the start, no scrolling
            if x['worst']: assert x['toast']['up'] and not x['toast']['seen'] and not x['toast']['over'], (w, h, 'a toast seen over the card', x)   # one is up, yet not to be seen
            sw = x['stage'][2] - x['stage'][0]
            if (w, h) == (360, 640): assert sw >= 300, (w, h, sw)
            assert sw <= 430, (w, h, sw)   # stops growing on a tablet, a laptop
    land = json.loads(out[-1])
    l, t, rr, bb = land['ok']
    assert land['sw'] <= land['vw'] and l >= 0 and t >= 0 and rr <= land['vw'] and bb <= land['vh'], land   # 「またね」 reached inside the card

# the toast as a learner sees it: up (shown by toast()), and seen (not hidden, not faded out) — what it says, else ''
SEEN = """const tst = document.getElementById('toast'), seen = () => { const cs = getComputedStyle(tst); return tst.classList.contains('show') && cs.visibility !== 'hidden' && +cs.opacity > 0 ? tst.textContent : ''; };"""

def test_a_greetings_toast_never_covers_the_card(b):
    # the final review's Important 1 (Ruling R5): shiro tapped as a learner taps it — the hero goes over, its greeting's toast goes up (three
    # lines on an SE) and the card opens 0.9 s later — on a 320×568 iPhone SE and a 360×640 phone: from the moment it opens till the
    # toast's own time is out (4.6 s from the tap), its title is on the screen with no toast over it, nor over any of the card, though the
    # toast is up behind it all that while
    js = """(async () => { %s %s await go('nekojima', 12); const want = PLACE_USE.nekojima.find((q) => q.id === 'shiro').toast;
      const R = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
      const meets = (a, c) => a[0] < c[2] && a[2] > c[0] && a[1] < c[3] && a[3] > c[1];
      const btn = tap('shiro'), t0 = Date.now(); await until(() => card(), 4000); const opened = Date.now() - t0, out = [];
      while (Date.now() - t0 < 4900) { const a = R(tst), title = R(document.querySelector('.nade-title')), s = Boolean(seen());
        out.push({ ms: Date.now() - t0, up: tst.classList.contains('show') && tst.textContent === want, seen: s, overTitle: s && meets(a, title), overCard: s && meets(a, R(card())), title, open: Boolean(card()) });
        await wait(100); }
      NADE.close('route'); return JSON.stringify({ btn, opened, vw: innerWidth, vh: innerHeight, out }); })()"""
    for w, h in ((320, 568), (360, 640)):
        r = json.loads(ev(b, js % (FRESH, SEEN), pre=[("metrics", (w, h, True))]))
        s = r['out']
        assert r['btn'] and r['opened'] <= 3000 and s and all(x['open'] for x in s), (w, h, r)
        assert s[0]['up'] and sum(x['up'] for x in s) >= 10, (w, h, [(x['ms'], x['up']) for x in s])   # its toast up behind it as it opens, and on (so this can fail)
        for x in s:
            l, t, rr, bb = x['title']
            assert l >= 0 and t >= 0 and rr <= r['vw'] and bb <= r['vh'], (w, h, x)   # the title on the screen …
            assert not x['seen'] and not x['overTitle'] and not x['overCard'], (w, h, x)   # … and no toast over it, nor over the card

def test_a_toast_kept_behind_the_card_comes_back_as_it_shuts(b):
    # Ruling R5: a toast up as the card opens is kept — out of sight behind it, it runs out there — and shown again for 3 s as the card
    # shuts with 「またね」 (shiro's, its greeting's) or as the cat walks off (hai's); one that comes up while the card is open (CRUISE's word
    # of the day, say) the same; one still up as it shuts, a moment from its end, is up its 3 s after; a route change (the hero gone
    # elsewhere) brings none back
    r = json.loads(ev(b, "(async () => { " + PETTING + SEEN + """ await go('nekojima', 12); const out = {}, word = (id) => PLACE_USE.nekojima.find((q) => q.id === id).toast;
      const gone = () => until(() => !tst.classList.contains('show'), 6000), clear = () => { clearTimeout(toastTimer); tst.classList.remove('show'); tst.textContent = ''; };
      const shut = async (how) => { if (how === 'bye') document.querySelector('.nade-ok').click(); else touch('back'); await until(() => !card(), 6000); const t0 = Date.now(); await wait(300); return { back: seen(), t0 }; };
      const opened = () => ({ up: tst.classList.contains('show') ? tst.textContent : '', seen: seen() });
      tap('shiro'); await until(() => card(), 4000); let at = opened(); await gone(); const ranOut = Boolean(card());
      let x = await shut('bye'); await wait(1700); out.shiro = { at, ranOut, back: x.back, still: seen() }; await gone(); out.shiro.lasted = Date.now() - x.t0;
      tap('hai'); await until(() => card(), 4000); at = opened(); await gone(); x = await shut('left'); out.hai = { at, back: x.back }; clear();
      NADE.open(y(), 'kuro'); await until(() => card(), 2000); toast('漁港外的海上，好像來了一艘好大的郵輪！', 400); await wait(150); at = opened(); await gone();
      x = await shut('bye'); out.mid = { at, back: x.back }; clear();
      toast('布告欄上在找的貓……就坐在布告欄底下嘛！', 1500); NADE.open(y(), 'kuro'); await until(() => card(), 2000); await wait(1250); x = await shut('bye'); await wait(2000); out.quick = { back: x.back, still: seen() }; clear();
      NADE.open(y(), 'kuro'); await until(() => card(), 2000); toast('漁港外的海上，好像來了一艘好大的郵輪！', 300); await gone(); NADE.close('route'); await wait(400); out.route = seen();
      return JSON.stringify({ out, shiro: word('shiro'), hai: word('hai') }); })()"""))
    o, cruise, poster = r['out'], '漁港外的海上，好像來了一艘好大的郵輪！', '布告欄上在找的貓……就坐在布告欄底下嘛！'
    assert o['shiro']['at'] == {'up': r['shiro'], 'seen': ''} and o['shiro']['ranOut'], o['shiro']   # up as it opened, out of sight; run out behind it
    assert o['shiro']['back'] == r['shiro'] and o['shiro']['still'] == r['shiro'] and 2500 <= o['shiro']['lasted'] <= 4500, o['shiro']   # back after 「またね」, its 3 s
    assert o['hai'] == {'at': {'up': r['hai'], 'seen': ''}, 'back': r['hai']}, o['hai']   # back as it walks off
    assert o['mid'] == {'at': {'up': cruise, 'seen': ''}, 'back': cruise}, o['mid']   # one come up while it was open
    assert o['quick'] == {'back': poster, 'still': poster}, o['quick']   # shut a moment before its end: up its 3 s after, not a blink
    assert o['route'] == '', o['route']   # gone elsewhere: none back

def test_the_yard_redrawn_behind_it_keeps_the_close_up_and_its_goodbye(b):
    # Review focus 2: a minute tick (or a talk closing) draws the yard anew while the close-up is open — it stays open with its cat, and
    # 「またね」 sends the cat's doing to the yard now on the page, with no error
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12); tap('tora'); await until(() => card(), 3000); await wait(2700);   // its greeting in the scene over
      const old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() && y() !== old, 4000); await wait(200);
      const kept = { redrawn: y() !== old && !old.isConnected, card: Boolean(card()), id: (NADE.now() || {}).id };
      const part = y().querySelector('.land [data-fx="njTora"]'), seen = []; new MutationObserver(() => seen.push(part.className.baseVal || part.getAttribute('class') || '')).observe(part, { attributes: true, attributeFilter: ['class'] });
      document.querySelector('.nade-ok').click(); await until(() => !card(), 2500); await wait(100);
      return JSON.stringify({ kept, gone: !card(), seen, errs }); })()"""))
    assert r['kept'] == {'redrawn': True, 'card': True, 'id': 'tora'}, r
    assert r['gone'] and any('nj-purr' in s.split() for s in r['seen']), r   # its purr on the new yard's tabby
    assert r['errs'] == [], r

def test_reduced_motion_draws_the_close_up_still(b):
    # spec §3.8 (Ruling R3): motion reduced, nothing on it moves — no entrance, no bump of the bubble as a line comes, no word rising —
    # sampled 50 ms after it opens on a cat that speaks while a word pops, the whole drawn all the same; the page with motion has them
    # (so this can fail)
    js = """(async () => { %s await go('nekojima', 12); NADE.open(y(), 'kuro'); NADE.run('pop', 'ニャー', [180, 300]); await wait(50);
      const s = document.querySelector('.nade-scene');
      return JSON.stringify({ anims: s.getAnimations({ subtree: true }).map((a) => a.animationName || a.constructor.name), said: said(), pop: [...document.querySelectorAll('.nade-pop')].map((e) => e.textContent),
        drawn: document.querySelectorAll('.nade-stage svg .nade-head, .nade-stage svg .nade-body, .nade-stage svg .nade-tail').length }); })()"""
    still, moving = json.loads(ev(b, js % FRESH)), json.loads(ev(b, js % MOTION))
    assert still['anims'] == [] and still['said'] and still['pop'] == ['ニャー'] and still['drawn'] == 3, still
    assert moving['said'] and moving['pop'] == ['ニャー'] and {'talkIn', 'kotoBump', 'nadeRise'} <= set(moving['anims']), moving   # with motion: the entrance, the bump, the rise

# how far the cat's drawing reaches on its stage (stage units): every shape's own outline sampled along it, half its stroke out either side
# (what is clipped — a coat's markings — left out: its clip, the body or the head, is measured)
EXT = """const ext = () => { const svg = document.querySelector('.nade-stage svg'), inv = svg.getScreenCTM().inverse(); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    svg.querySelectorAll('.nade-cat :is(path, ellipse, circle, rect)').forEach((el) => {
      if (el.closest('defs, [clip-path]')) return;
      const m = inv.multiply(el.getScreenCTM()), cs = getComputedStyle(el), h = cs.stroke && cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) * Math.hypot(m.a, m.b) / 2 : 0, L = el.getTotalLength(), n = Math.max(12, Math.ceil(L / 4));
      for (let i = 0; i <= n; i++) { const q = el.getPointAtLength(L * i / n), p = new DOMPoint(q.x, q.y).matrixTransform(m); x0 = Math.min(x0, p.x - h); y0 = Math.min(y0, p.y - h); x1 = Math.max(x1, p.x + h); y1 = Math.max(y1, p.y + h); } });
    return [x0, y0, x1, y1]; };"""

def test_the_cat_stays_whole_inside_its_stage(b):
    # fix round 1 (the review's Important 1): nothing of the cat is cut off by the stage's edges — in both poses, every tail and paw
    # state, the ears every way with the head leant as far as it goes either way, a grown cat and a kitten (each part's reach its own,
    # so each part's states in turn cover every mix of them)
    r = json.loads(ev(b, "(async () => { " + FRESH + EXT + """ await go('nekojima', 12); const out = {};
      for (const id of ['kuro', 'ko1']) for (const pose of ['loaf', 'belly']) {
        const runs = [].concat(['sway', 'thump', 'up'].map((v) => [['tail', v]]), ['rest', 'knead', 'swat', 'clamp', 'lick'].map((v) => [['paws', v]]),
          ...['up', 'flick', 'flat'].map((e) => [-12, 0, 12].map((l) => [['ears', e], ['lean', l]])));
        let u = [1e9, 1e9, -1e9, -1e9];
        for (const run of runs) { NADE.close('route'); NADE.open(y(), id); NADE.run('pose', pose); run.forEach(([k, v]) => NADE.run(k, v));
          const e = ext(); u = [Math.min(u[0], e[0]), Math.min(u[1], e[1]), Math.max(u[2], e[2]), Math.max(u[3], e[3])]; }
        out[id + ' ' + pose] = u.map((v) => Math.round(v * 10) / 10); }
      NADE.close('route'); return JSON.stringify(out); })()"""))
    assert len(r) == 4, r
    for k, (x0, y0, x1, y1) in r.items():
        assert x0 >= 0 and y0 >= 0 and x1 <= 360 and y1 <= 420, (k, r[k])   # its reach: left, top, right, foot

def test_the_petting_lines_are_voiced_and_checked(b):
    # spec §6: every line the hero says petting is in talkLines() as his (so 生成 makes the clips); the eight parts are named; every cat's
    # kind has its title; the checker passes them (node scripts/check-events.js, run by scripts/test.sh)
    r = json.loads(ev(b, "(async () => { " + FRESH + """
      const all = talkLines().map((l) => l[0] + '|' + l[1]), says = Object.entries(TOWN.NADE.say).flatMap(([k, ls]) => ls.map((l) => l[0]));
      return JSON.stringify({ missing: says.filter((ja) => !all.includes('hero|' + ja)), n: says.length, keys: Object.keys(TOWN.NADE.say).sort(), part: Object.keys(TOWN.NADE.part).sort(),
        kinds: Object.values(NADE.CATS).map((c) => c.kind).filter((k) => !TOWN.NADE.kind[k]), pairs: [].concat(...Object.values(TOWN.NADE.say), Object.values(TOWN.NADE.part), Object.values(TOWN.NADE.kind)).filter((l) => !(l[0] && l[1])) }); })()"""))
    assert r['missing'] == [] and r['n'] >= 18, r
    assert r['keys'] == sorted(['open', 'stroke', 'purr', 'fumi', 'suri', 'roll', 'belly', 'bite', 'tail', 'leave', 'bye', 'kitten', 'caught', 'wake']), r['keys']
    assert r['part'] == sorted(['head', 'ear', 'cheek', 'chin', 'back', 'tail', 'paw', 'belly']), r['part']
    assert r['kinds'] == [] and r['pairs'] == [], r
    chk = subprocess.run(['node', os.path.join(ROOT, 'scripts', 'check-events.js')], capture_output=True, text=True, cwd=ROOT)
    assert chk.returncode == 0 and 'nade' not in chk.stdout, chk.stdout[-2000:]

# ======== petting (spec §3.4–3.7, Task 2): every NADE timer at a tenth (NADE.setPace(0.1)) ========
# the finger: pointer events (pointerId 1, primary) dispatched where they land on the screen, 10 px apart; the stage's units to the
# screen (toC). stroke(zone, n, dir): n strokes of 60 stage units — a part wide enough: n presses, each 64 units along it through its
# middle (the back: head to tail when dir is 1, tail to head when -1); a small one: one press back and forth in it, n × 60 + 4 units in
# all — and what NADE.now() said just before each lift. touch(zone): a tap at its middle. watch(): the words that rise (their text, the
# Chinese under them and whether it shows, the mood then), the hero's faces in turn, and the cat's pose and paws as they change (with the
# mood then). spy(): the lines said aloud, and SND.play's sounds
PET = """
  const toC = ([x, y]) => { const m = document.querySelector('.nade-stage svg').getScreenCTM(); return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; };
  const P = (type, x, y, on) => (on || document.elementFromPoint(x, y) || document.body).dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, composed: true,
    pointerId: 1, isPrimary: true, pointerType: 'touch', button: 0, buttons: /up|cancel/.test(type) ? 0 : 1, clientX: x, clientY: y }));
  const along = (xs, y) => { const out = []; for (let i = 0; i + 1 < xs.length; i++) { const a = toC([xs[i], y]), b = toC([xs[i + 1], y]), k = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 10));
    for (let j = i ? 1 : 0; j <= k; j++) out.push([a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k]); } return out; };
  const stroke = (zone, n = 1, dir = 1) => {
    const seen = [], aim = () => { const c = NADE.spot(zone), s = NADE.run('stageXY', c[0], c[1]), inZ = (x) => NADE.run('zoneAt', [x, s[1]]) === zone;   // the part as drawn now (a head leant)
      let L = s[0], R = s[0]; while (L > 0 && inZ(L - 1)) L--; while (R < 360 && inZ(R + 1)) R++; return [L + 2, R - 2, s[1]]; };
    const press = (xs, y0) => { const pts = along(xs, y0); P('pointerdown', ...pts[0]); pts.slice(1).forEach((p) => P('pointermove', ...p)); seen.push(NADE.now()); P('pointerup', ...pts[pts.length - 1]); };
    const [L, R, y0] = aim();
    if (R - L >= 66) for (let i = 0; i < n; i++) { const [l, r, y] = aim(), m = (l + r) / 2; press(dir > 0 ? [m - 32, m + 32] : [m + 32, m - 32], y); }
    else { const xs = [L]; let need = n * 60 + 4, x = L, to = R; while (need > 0) { const d = Math.min(Math.abs(to - x), need); x += Math.sign(to - x) * d; need -= d; xs.push(x); to = to === R ? L : R; } press(xs, y0); }
    return seen; };
  const touch = (zone) => { const c = NADE.spot(zone); P('pointerdown', ...c); P('pointerup', ...c); };
  const txt = (e) => { const q = e.cloneNode(true); q.querySelectorAll('rt, small').forEach((x) => x.remove()); return q.textContent.trim(); };
  const watch = () => { const r = { pops: [], faces: [], cat: [] }, cat = document.querySelector('.nade-cat');
    new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.nodeType !== 1) return; const z = e.querySelector('.nade-pop-zh');
      r.pops.push({ cls: String(e.className), text: txt(e), zh: z ? z.textContent : '', zhShown: Boolean(z) && getComputedStyle(z).display !== 'none', mood: (NADE.now() || {}).mood }); }))).observe(document.querySelector('.nade-pops'), { childList: true });
    new MutationObserver(() => r.faces.push(document.querySelector('.nade-hero').dataset.face)).observe(document.querySelector('.nade-hero'), { attributes: true, attributeFilter: ['data-face'] });
    new MutationObserver(() => { const n = NADE.now(); if (n) r.cat.push({ pose: cat.dataset.pose, paws: cat.dataset.paws, mood: n.mood }); }).observe(cat, { attributes: true });
    return r; };
  const spy = () => { const r = { said: [], played: [] }, realS = speakAs, realP = SND.play;
    speakAs = (who, ja, cry) => { r.said.push([who, plain(ja)]); return realS(who, ja, cry); }; SND.play = (n, o) => { r.played.push([n, o || null]); return realP(n, o); }; return r; };
  const L1 = (k) => plain(TOWN.NADE.say[k][0][0]), count = (r, k) => r.said.filter((s) => s[1] === L1(k)).length;
  const fresh = async (id) => { NADE.close('route'); NADE.open(y(), id); await until(() => card(), 2000); NADE.setPace(0.1); };
  NADE.setPace(0.1);
"""
PETTING = FRESH + PET

def test_head_strokes_raise_a_sweet_cats_mood_through_its_answers(b):
    # spec §3.5–3.7: the black cat (sweet) stroked on the head, 12 a stroke from 20 — past 30 it purrs (the level (mood − 30) / 70),
    # past 50 its eyes go ^ ^, the hearts begin and the hero says his purr line once, past 70 it kneads and he says fumi, past 85 one
    # スリスリ and suri, at 95 it rolls over (roll); his face is ^ ^ (hold) while he strokes and heart-eyed (bliss) from 70; left alone
    # past 2 s its mood falls, never under the 20 it began at
    r = json.loads(ev(b, "(async () => { " + PETTING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12); await fresh('kuro'); const w = watch(), s = spy(), start = NADE.now().mood, steps = [];
      for (let i = 0; i < 7; i++) { const during = stroke('head', 1)[0]; steps.push({ during, after: NADE.now() }); await wait(20); }
      await until(() => count(s, 'roll') > 0, 4000);
      const lows = []; await until(() => { const n = NADE.now(); lows.push(n.mood); return n.mood <= 20; }, 6000); await wait(400); lows.push(NADE.now().mood);
      return JSON.stringify({ start, steps, lines: ['purr', 'fumi', 'suri', 'roll'].map((k) => count(s, k)), suri: w.pops.filter((p) => p.text === 'スリスリ').length,
        hearts: w.pops.filter((p) => /nade-heart/.test(p.cls)).map((p) => p.mood), knead: w.cat.filter((c) => c.paws === 'knead').map((c) => c.mood), lows, errs }); })()"""))
    assert r['start'] == 20, r['start']
    for st in r['steps']:
        n, d = st['after'], st['during']
        assert abs(n['purr'] - max(0, (n['mood'] - 30) / 70)) <= 0.05, st   # the purr's level follows the mood
        if n['mood'] > 30: assert n['purr'] > 0, st
        assert n['eyes'] == ('squint' if n['mood'] >= 50 else 'half' if n['mood'] >= 30 else 'open'), st
        assert d['face'] == ('bliss' if d['mood'] >= 70 else 'hold'), st   # while he strokes
    assert [st['after']['mood'] for st in r['steps']] == [32, 44, 56, 68, 80, 92, 100], r['steps']
    assert r['steps'][-1]['after']['pose'] == 'belly' and all(st['after']['pose'] == 'loaf' for st in r['steps'][:-1]), r['steps']
    assert r['lines'] == [1, 1, 1, 1], r['lines']   # purr, fumi, suri, roll: once each
    assert r['suri'] == 1, r
    assert r['hearts'] and r['hearts'][0] >= 50 and min(r['hearts']) >= 45, r['hearts']   # hearts from 50 up (and on till under 45)
    assert r['knead'] and r['knead'][0] >= 70 and min(r['knead']) >= 65, r['knead']
    assert min(r['lows']) == 20 and r['lows'][-1] == 20 and r['lows'][0] < 100, r['lows']   # it falls, to where it began and no lower
    assert r['errs'] == [], r

def test_with_the_fur_counts_more_on_the_back(b):
    # spec §3.4: the back stroked head to tail counts 1.5 times, tail to head 0.5 — the black cat likes its back (8): 12 and 4 a stroke
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12);
      await fresh('kuro'); stroke('back', 2, 1); const withFur = NADE.now().mood; await fresh('kuro'); stroke('back', 2, -1); const against = NADE.now().mood;
      return JSON.stringify({ withFur, against }); })()"""))
    assert r == {'withFur': 44, 'against': 28}, r

def test_the_belly_is_a_trap_for_a_sweet_cat(b):
    # spec §3.5: the black cat on its back, its belly held 1.2 s — its paws clamp the hand, 「ガブッ」, the hero's > < face and his
    # 「いたっ！」 (a word that rises, never read out), then he says bite; it rolls back into the loaf and licks a paw, its mood 45
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('kuro'); stroke('head', 7); const on = NADE.now().pose, w = watch(), s = spy();
      const c = NADE.spot('belly'); P('pointerdown', ...c); await wait(260); P('pointerup', ...c);
      await until(() => count(s, 'bite') > 0, 3000); await until(() => NADE.now().pose === 'loaf', 2000);
      const back = w.cat.slice(Math.max(0, w.cat.findIndex((x) => x.pose === 'belly'))).find((x) => x.pose === 'loaf'), paws = w.cat.map((x) => x.paws);
      return JSON.stringify({ on, pops: w.pops.map((p) => p.text), faces: w.faces, said: s.said, bite: count(s, 'bite'), back, paws, now: NADE.now() }); })()"""))
    assert r['on'] == 'belly', r
    assert 'ガブッ' in r['pops'] and 'いたっ！' in r['pops'], r['pops']
    assert 'ouch' in r['faces'], r['faces']
    assert not any('いたっ' in x[1] for x in r['said']), r['said']   # his ouch is not read out
    assert r['bite'] == 1, r['said']
    assert 'clamp' in r['paws'] and 'lick' in r['paws'], r['paws']
    assert r['back'] and r['back']['mood'] == 45, r['back']   # rolled back with its mood at 45

def test_chatora_loves_her_belly(b):
    # spec §3.5: the ginger one (belly) rolls over at 60; strokes on her belly raise her mood (loved); held 1.2 s she purrs fully, the
    # hero's eyes turn to hearts and he says belly once — and nothing bites
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('chatora'); const w = watch(), s = spy(), start = NADE.now().mood;
      stroke('chin', 3); const rolled = NADE.now(); stroke('belly', 1); const rubbed = NADE.now();
      const c = NADE.spot('belly'); P('pointerdown', ...c); await wait(220); const held = NADE.now(); P('pointerup', ...c);
      await until(() => count(s, 'belly') > 0, 3000); await wait(200);
      return JSON.stringify({ start, rolled, rubbed, held, belly: count(s, 'belly'), pops: w.pops.map((p) => p.text) }); })()"""))
    assert r['start'] == 30 and r['rolled']['mood'] == 66 and r['rolled']['pose'] == 'belly', r
    assert r['rubbed']['mood'] == 78 and r['rubbed']['pose'] == 'belly', r['rubbed']
    assert r['held']['purr'] == 1 and r['held']['face'] == 'bliss' and r['held']['mood'] == 90, r['held']
    assert r['belly'] == 1 and 'ガブッ' not in r['pops'] and 'ニャッ！' not in r['pops'], r

def test_the_chatty_cat_swats_and_meows(b):
    # spec §3.5, §3.7: the calico (chatty) meows at 50, 70 and 85 (SND's meow, at its own pitch); on its back, its belly held: one swat,
    # 「ニャッ！」, back in the loaf with its mood at 40
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('mike'); const w = watch(), s = spy(), meows = [];
      for (let i = 0; i < 7; i++) { stroke('chin', 1); s.played.filter((p) => p[0] === 'meow').slice(meows.length).forEach((p) => meows.push([NADE.now().mood, p[1]])); }
      const on = NADE.now().pose, c = NADE.spot('belly'); P('pointerdown', ...c); await wait(220); P('pointerup', ...c); await until(() => NADE.now().pose === 'loaf', 2000);
      return JSON.stringify({ meows, on, back: w.cat.slice(Math.max(0, w.cat.findIndex((x) => x.pose === 'belly'))).find((x) => x.pose === 'loaf'), paws: w.cat.map((x) => x.paws), pops: w.pops.map((p) => p.text), more: s.played.filter((p) => p[0] === 'meow').length }); })()"""))
    assert [m[0] for m in r['meows']] == [56, 80, 92] and all(m[1] is None for m in r['meows']), r['meows']
    assert r['on'] == 'belly' and 'swat' in r['paws'] and 'ニャッ！' in r['pops'], r
    assert r['back'] and r['back']['mood'] == 40 and r['more'] == 3, r

def test_the_tail_is_not_to_be_touched(b):
    # spec §3.5: a touch on the tail — it thumps, the ears go flat, the mood falls 15 and the hero says his tail line, once however often;
    # the black cat (from 20) touched there till its mood is 0 walks off: 「プイッ」, his leave line, the card gone and, it not being the
    # grey one, nothing played in the scene
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12);
      await fresh('kuro'); let s = spy(); stroke('head', 4); const before = NADE.now().mood; touch('tail'); const one = NADE.now(); await wait(120); touch('tail'); const two = NADE.now();
      await until(() => count(s, 'tail') > 0, 3000); await wait(500); const tail = count(s, 'tail');
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx) fx.push(e.dataset.fx + '.' + String(e.className.baseVal || e.className)); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      await fresh('kuro'); s = spy(); const w = watch(); touch('tail'); const a = NADE.now().mood; await wait(120); touch('tail'); const gone = NADE.now();
      await until(() => !card(), 4000); await wait(200);
      return JSON.stringify({ before, one, two, tail, a, gone, closed: !card(), leave: count(s, 'leave'), bye: count(s, 'bye'), pops: w.pops.map((p) => p.text), fx }); })()"""))
    assert r['before'] == 68 and r['one']['mood'] == 53 and r['two']['mood'] == 38, r
    assert r['one']['ears'] == 'flat' and r['tail'] == 1, r
    assert r['a'] == 5 and r['gone']['mood'] == 0 and r['gone']['leaving'] is True, r
    assert r['closed'] and r['leave'] == 1 and r['bye'] == 0 and 'プイッ' in r['pops'], r
    assert not any('nj-away' in f for f in r['fx']), r['fx']   # only the grey one walks off in the scene

def test_hai_leaves_after_five_strokes(b):
    # spec §3.5, §3.1: the grey tabby (tsundere) lets itself be stroked five times and walks off — 「プイッ」, the hero's sad face, his
    # leave line; the card gone, it walks away in the scene (nj-away), no goodbye said; a touch on its back sends it off at once
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12);
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx === 'njHai') fx.push(String(e.className.baseVal || e.className)); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      await fresh('hai'); const w = watch(), s = spy(); stroke('head', 4); const four = NADE.now(); stroke('head', 1); const five = NADE.now();
      await until(() => count(s, 'leave') > 0, 3000); await until(() => !card(), 4000); await wait(300);
      const first = { four, five, pops: w.pops.map((p) => p.text), leave: count(s, 'leave'), bye: count(s, 'bye'), closed: !card(), away: fx.some((c) => /nj-away/.test(c)) };
      await fresh('hai'); touch('back'); const back = NADE.now(); await until(() => !card(), 4000);
      return JSON.stringify({ first, back, closed: !card() }); })()"""))
    f = r['first']
    assert f['four']['leaving'] is False and f['five']['leaving'] is True and f['five']['face'] == 'aww', f
    assert 'プイッ' in f['pops'] and f['leave'] == 1 and f['bye'] == 0 and f['closed'] and f['away'], f
    assert r['back']['leaving'] is True and r['closed'], r

def test_walking_off_drops_the_lines_still_waiting(b):
    # the final review's Important 2 (spec §3.5: プイッ, it walks off in about 1.2 s, the hero says his leave line, the card shuts): the
    # black cat stroked at once to its roll (purr, fumi, suri and roll waiting their turns), then its tail poked every 0.75 s till it walks
    # off — what was still waiting is dropped (the cat gone, none of it is said); his leave line is the next line he says after 「プイッ」, once
    # it is off the stage, and the only one; the card shuts on that line's time, about 3 s from プイッ (all of it at a quarter of NADE's pace)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('kuro'); NADE.setPace(0.25);
      const log = [], t0 = performance.now(), at = () => Math.round(performance.now() - t0), realS = speakAs;
      speakAs = (who, ja, cry) => { log.push(['said', plain(ja), at()]); return realS(who, ja, cry); };
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.nodeType === 1 && e.textContent.trim() === 'プイッ') log.push(['pop', 'プイッ', at()]); }))).observe(document.querySelector('.nade-pops'), { childList: true });
      stroke('head', 7); const top = NADE.now(); let pokes = 0;
      while (!NADE.now().leaving && pokes < 30) { touch('tail'); pokes++; await wait(190); }
      await until(() => !card(), 8000); const closed = at(); speakAs = realS;
      return JSON.stringify({ top, pokes, log, closed, gone: !card(), lines: Object.fromEntries(['purr', 'fumi', 'suri', 'roll', 'tail', 'leave', 'bye'].map((k) => [k, L1(k)])) }); })()"""))
    log, ln = r['log'], r['lines']
    assert r['top']['mood'] == 100 and r['top']['pose'] == 'belly' and r['gone'], r   # its roll reached; the card gone in the end
    pui = [i for i, x in enumerate(log) if x[0] == 'pop']
    assert len(pui) == 1, log
    said = [x for x in log if x[0] == 'said']
    after = [x for x in log[pui[0] + 1:] if x[0] == 'said']
    assert [x[1] for x in after] == [ln['leave']], (after, log)   # his leave line the next and the only one said after プイッ
    dropped = [k for k in ('purr', 'fumi', 'suri', 'roll', 'tail') if not any(x[1] == ln[k] for x in said)]
    assert dropped, (said, log)   # some were still waiting as it walked off (so this can fail), never said
    t_pui, t_leave = log[pui[0]][2], after[0][2]
    assert 250 <= t_leave - t_pui <= 1000, (t_pui, t_leave, log)   # once it is off the stage (1.2 s; here 0.3 s)
    assert r['closed'] - t_pui <= 1600, (t_pui, r['closed'], log)   # the card shut about 3 s after プイッ (here 0.8 s), not after all that was waiting

def test_a_kitten_pounces_on_a_still_hand(b):
    # spec §3.5: a kitten watching a hand held still 0.7 s by its paws pounces on it — its paws clamp it, 「カプッ」, and the hero says
    # caught; pounced on again within 10 s he says nothing more
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('ko2'); const w = watch(), s = spy();
      const c = NADE.spot('paw'); P('pointerdown', ...c); await wait(150); const first = { paws: document.querySelector('.nade-cat').dataset.paws, kapu: w.pops.filter((p) => p.text === 'カプッ').length };
      await until(() => count(s, 'caught') > 0, 3000); await wait(450); P('pointerup', ...c); await wait(300);
      return JSON.stringify({ first, kapu: w.pops.filter((p) => p.text === 'カプッ').length, caught: count(s, 'caught'), paws: w.cat.map((x) => x.paws) }); })()"""))
    assert r['first'] == {'paws': 'clamp', 'kapu': 1}, r
    assert r['kapu'] >= 2 and r['caught'] == 1, r   # a second pounce, no second line

def test_a_kitten_on_its_back_plays_with_the_hand_on_its_belly(b):
    # spec §3.5: a kitten rolls over at 60, to play; its belly rubbed 1.2 s — its back legs kick, 「カプッ」, the hero's caught line —
    # and it stays on its back, playing again while the hand stays
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('ko1'); const w = watch(), s = spy(); stroke('head', 6); const rolled = NADE.now();
      const kicks = []; new MutationObserver(() => kicks.push(document.querySelector('.nade-cat').classList.contains('nade-kick'))).observe(document.querySelector('.nade-cat'), { attributes: true, attributeFilter: ['class'] });
      const c = NADE.spot('belly'), s0 = NADE.run('stageXY', c[0], c[1]), rub = along([s0[0] - 20, s0[0] + 20], s0[1]); P('pointerdown', ...rub[0]);
      for (let k = 0; k < 26; k++) { (k % 2 ? rub.slice().reverse() : rub).forEach((p) => P('pointermove', ...p)); await wait(12); }   // rubbing, never still
      const played = NADE.now(); P('pointerup', ...rub[0]); await until(() => count(s, 'caught') > 0, 3000);
      return JSON.stringify({ rolled, played, kapu: w.pops.filter((p) => p.text === 'カプッ').length, kicked: kicks.includes(true), caught: count(s, 'caught') }); })()"""))
    assert r['rolled']['pose'] == 'belly' and r['rolled']['mood'] == 61, r   # 25 + 6 × 6
    assert r['kapu'] >= 1 and r['kicked'] and r['caught'] == 1 and r['played']['pose'] == 'belly', r

def test_a_sleepy_cat_wakes_at_the_first_touch(b):
    # spec §3.5: the tabby asleep on the crates (sleepy) opens with its eyes shut and its Zz; the first touch anywhere wakes it — its
    # eyes half open, the hero's wake line, its mood 15
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('tora'); const s = spy(), asleep = NADE.now(), zz = document.querySelectorAll('.nade-pop').length;
      touch('back'); const woke = NADE.now(); await until(() => count(s, 'wake') > 0, 3000);
      return JSON.stringify({ asleep, zz, woke, zzAfter: [...document.querySelectorAll('.nade-pop')].filter((e) => e.textContent.includes('Zz')).length, wake: count(s, 'wake') }); })()"""))
    assert r['asleep']['eyes'] == 'shut' and r['asleep']['mood'] == 0 and r['zz'] == 1, r
    assert r['woke']['eyes'] == 'half' and r['woke']['mood'] == 15 and r['zzAfter'] == 0 and r['wake'] == 1, r

def test_part_names_rise_once_a_close_up(b):
    # spec §3.4: the first touch on a part sends its name up from the finger — once a close-up — with its Chinese under it while 中文 is
    # on; never read out
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('kuro'); document.querySelector('.nade-zh-btn').click(); const w = watch(), s = spy();
      for (const z of ['head', 'chin', 'back', 'paw', 'head', 'chin', 'back', 'paw']) { touch(z); await wait(40); }
      await wait(200);
      return JSON.stringify({ labels: w.pops.filter((p) => /nade-label/.test(p.cls)), want: ['head', 'chin', 'back', 'paw'].map((z) => [plain(TOWN.NADE.part[z][0]), TOWN.NADE.part[z][1]]), said: s.said.map((x) => x[1]) }); })()"""))
    assert [[l['text'], l['zh']] for l in r['labels']] == r['want'], (r['labels'], r['want'])   # each once, in turn, its Chinese under it
    assert all(l['zhShown'] for l in r['labels']), r['labels']
    assert not any(w[0] in x for w in r['want'] for x in r['said']), r['said']   # never read out

def test_a_stroke_that_leaves_the_stage_or_is_cancelled_lets_go(b):
    # Review focus 1: a finger pressed on the stage, slid off the card and lifted over the page (or the stroke cancelled, as an iOS edge
    # swipe does) lets go — the hand gone, no stroke going on, and a finger then passing over the cat strokes nothing
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('kuro');
      const hand = () => { const h = document.querySelector('.nade-hand'); return Boolean(h && h.hasAttribute('data-on') && getComputedStyle(h).display !== 'none'); };
      const passOver = () => { const c = NADE.spot('back'), s = NADE.run('stageXY', c[0], c[1]); along([s[0] - 32, s[0] + 32, s[0] - 32, s[0] + 32], s[1]).forEach((p) => P('pointermove', ...p)); };
      const out = {};
      for (const how of ['up', 'cancel']) {
        const c = NADE.spot('back'), card0 = card().getBoundingClientRect(); P('pointerdown', ...c); P('pointermove', c[0] + 8, c[1]); const shown = hand();
        if (how === 'up') { const far = [Math.max(2, card0.left - 6), Math.max(2, card0.top - 6)]; for (let k = 1; k <= 12; k++) P('pointermove', c[0] + (far[0] - c[0]) * k / 12, c[1] + (far[1] - c[1]) * k / 12); P('pointerup', ...far, document.body); }
        else P('pointercancel', c[0] + 8, c[1], document.querySelector('.nade-stage svg'));
        const m0 = NADE.now().mood; passOver(); out[how] = { shown, hidden: !hand(), down: NADE.run('down'), mood: [m0, NADE.now().mood] };
      }
      return JSON.stringify(out); })()"""))
    for how in ('up', 'cancel'):
        x = r[how]
        assert x['shown'] and x['hidden'] and x['down'] is False and x['mood'][0] == x['mood'][1], (how, x)

def test_petting_works_with_no_sound_and_reports_its_purr(b):
    # Review focus 3: 環境音 at 0 — SND.loop hands back a handle that does nothing, and petting still raises the mood and reports its purr
    r = json.loads(ev(b, "(async () => { " + PETTING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      state.settings.ambientVol = 0; SND.volume(); await go('nekojima', 12); await fresh('kuro'); stroke('head', 3); const n = NADE.now(), loops = SND.loops();
      const h = SND.loop('purr-loop'); h.set(1); h.stop(); await wait(300);
      return JSON.stringify({ n, loops, after: SND.loops(), errs }); })()"""))
    assert r['n']['mood'] == 56 and abs(r['n']['purr'] - 26 / 70) < 0.01, r
    assert r['loops'] == 0 and r['after'] == 0 and r['errs'] == [], r

def test_five_rounds_of_petting_leave_nothing_running(b):
    # Review focus 5: opened, stroked to a purr and closed with 「またね」 five times — one card at a time, the purr loop on while it purrs;
    # then no card, no loop, no NADE timer, and no animation frame asked for by NADE over the next second
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); const rounds = [];
      for (let i = 0; i < 5; i++) { await fresh('kuro'); stroke('head', 2); rounds.push({ cards: document.querySelectorAll('.nade-card').length, loops: SND.loops(), purr: NADE.now().purr });
        document.querySelector('.nade-ok').click(); await until(() => !card(), 3000); }
      const raf = window.requestAnimationFrame; let ours = 0; window.requestAnimationFrame = (f) => { if (/71z_nade/.test(String(new Error().stack))) ours++; return raf.call(window, f); };
      await wait(1000); window.requestAnimationFrame = raf;
      return JSON.stringify({ rounds, cards: document.querySelectorAll('.nade-card, .nade-scene').length, loops: SND.loops(), timers: NADE.run('timers'), ours }); })()"""))
    assert len(r['rounds']) == 5 and all(x['cards'] == 1 and x['loops'] == 1 and abs(x['purr'] - 14 / 70) < 0.01 for x in r['rounds']), r['rounds']
    assert r['cards'] == 0 and r['loops'] == 0 and r['timers'] == 0 and r['ours'] == 0, r

def test_it_never_opens_over_the_eating_or_a_talk(b):
    # spec §3.1 (Task 1's review, carried): never over the 円 screens' eating card or a talk — and it opens as soon as neither is up
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); const out = {};
      for (const cls of ['eat-scene', 'talk-card']) { const d = document.createElement('div'); d.className = cls; document.body.appendChild(d); NADE.open(y(), 'kuro'); out[cls] = Boolean(card()); d.remove(); }
      NADE.open(y(), 'kuro'); out.free = Boolean(card()); NADE.close('route'); return JSON.stringify(out); })()"""))
    assert r == {'eat-scene': False, 'talk-card': False, 'free': True}, r

def test_the_zones_follow_the_head_and_the_tail_as_drawn(b):
    # Task 1's review, carried: where a touch lands follows what is drawn — the tail raised (nothing left of it on the ground), the head
    # leant (its ears with it), a paw out in a swat
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('kuro'); const st = (c) => NADE.run('stageXY', c[0], c[1]), at = (p) => NADE.run('zoneAt', p);
      const low = st(NADE.spot('tail')); NADE.run('tail', 'up'); const high = st(NADE.spot('tail'));
      const ear0 = st(NADE.spot('ear')); NADE.run('lean', 12); const ear1 = st(NADE.spot('ear'));
      const swatAt = [216, 322], before = at(swatAt); NADE.run('paws', 'swat'); const after = at(swatAt);
      return JSON.stringify({ low, high, lowNow: at(low), highNow: at(high), ear0, ear1, ear1Now: at(ear1), before, after }); })()"""))
    assert r['lowNow'] != 'tail' and r['highNow'] == 'tail' and r['high'][1] < r['low'][1] - 40, r   # raised: up there, not on the ground
    assert ((r['ear1'][0] - r['ear0'][0]) ** 2 + (r['ear1'][1] - r['ear0'][1]) ** 2) ** 0.5 > 5 and r['ear1Now'] == 'ear', r
    assert r['before'] != 'paw' and r['after'] == 'paw', r

# ======== 猫島's cats about (spec §4, Task 3) ========
# lay(id): a cat on the ground where NEKO has it (land units), its layer's middle (data-box) and z-index with the z-index it should have
# (300 − Y), its button's middle and style against the one useBtnsHtml would draw now; pose(id): what it is drawn doing (home: its own
# pose; sit, curl, walk); all(): every cat where NEKO has it; doings(): the cats' parts given a class ([data-fx] and its classes) and the
# words popped up from now on. NEKO.setPace(k): NEKO's timers set after it at k of their length (the loops begun with the island
# keep theirs)
ABOUT = """const GROUND = NEKO.GROUND_CATS, own = (f) => /^nj(Tora|Mike|Kuro|Shiro|Chatora|Hai|Hachi|Ko[123])\\./.test(f);
  const part = (id) => y().querySelector(`.land [data-fx="${NEKO.FX(id)}"]`), layer = (id) => part(id).ownerSVGElement, btn = (id) => y().querySelector(`.use-btn[data-use="${id}"]`);
  const lay = (id) => { const [x, yy] = NEKO.where(id), l = layer(id), b = btn(id), [x0, , w] = l.dataset.box.split(' ').map(Number), q = document.createElement('div');
    q.innerHTML = useBtnsHtml('nekojima', (t) => t.id === id); const f = q.firstElementChild.style;
    return { x, y: yy, lx: x0 + w / 2, lz: +l.style.zIndex, wz: 300 - Math.round(370 - yy), bx: parseFloat(b.style.marginLeft) + parseFloat(b.style.width) / 2 + 600, at: [l.style.left, l.style.bottom],
      btn: [b.style.marginLeft, b.style.bottom, b.style.width, b.style.height, b.style.zIndex].join(' '), fresh: [f.marginLeft, f.bottom, f.width, f.height, f.zIndex].join(' ') }; };
  const pose = (id) => (/nj-(sit|curl|walk)/.exec(part(id).querySelector('.nj-cat').getAttribute('class')) || [0, 'home'])[1];
  const all = () => Object.fromEntries(Object.keys(NEKO.CAT_AT).map((id) => [id, NEKO.where(id)]));
  const doings = () => { const r = { fx: [], pops: [] }, view = document.getElementById('view');
    new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx && e.classList.length) r.fx.push(e.dataset.fx + '.' + [...e.classList].join('.')); })).observe(view, { attributes: true, attributeFilter: ['class'], subtree: true });
    new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) r.pops.push(n.textContent); }))).observe(view, { childList: true, subtree: true });
    return r; };"""
# t9's group at one of its stops on the island (as test_cruise.py's DOWN): 猫島 bound for the tour
TOUR9 = """const tour9 = (sid) => { CRUISE.skipTo('t9'); const t = TOWN.CRUISE.TRIPS.find((x) => x.id === 't9'), k = t.stops.findIndex((s) => s.id === sid);
    state.cruise.on = { trip: 't9', step: k, stop: sid, place: 'nekojima', score: Object.fromEntries(t.stops.slice(0, k).flatMap((s) => s.lines.filter((l) => !Array.isArray(l)).map((l, j) => [s.id + '.' + j, 0]))) };
    saveState(); return CRUISE.bound('nekojima'); };"""

def test_ground_cats_sit_by_the_hour_band_and_keep_to_it_on_a_redraw(b):
    # spec §4: off a tour each of the six on the ground sits at one of its three spots (home, or two of its own on the open concrete) picked
    # by the hour's band (6–10, 10–14, 14–18, 18–6) and the day — at 8, 12, 16 and 20 at one of its own, drawn there in that spot's pose
    # (its layer and its button over it, its z-index 300 − Y), some away from home, no two cats within 30 px; drawn anew within the band
    # (13:00 after 12:00; a minute's redraw at 20:00) the same; every spot on the island's walkable ground, clear of the bench and the crates
    r = json.loads(ev(b, "(async () => { " + FRESH + ABOUT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {};
      for (const h of [8, 12, 13, 16, 20]) { await go('nekojima', h); out[h] = { at: all(), drawn: Object.fromEntries(GROUND.map((id) => [id, Object.assign(lay(id), { pose: pose(id) })])) }; }
      const old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() && y() !== old, 4000); await wait(200); const again = all();
      const blocks = walkBlocks('nekojima'), off = Object.entries(NEKO.SPOTS).flatMap(([id, ss]) => ss.filter(([x, yy]) => { const X = x - 600, Y = 370 - yy;
        return Math.abs(X) > ycam.YW / 2 - 20 || Y < 12 || Y > walkTop('nekojima', X) || blocks.some((k) => yIn([k[0] - 12, k[1] + 12, k[2] - 5, k[3] + 5], [X, Y])); }).map((s) => [id, ...s]));
      return JSON.stringify({ out, again, spots: NEKO.SPOTS, home: NEKO.CAT_AT, off, errs }); })()"""))
    spots, home = r['spots'], r['home']
    assert sorted(spots) == sorted(['kuro', 'shiro', 'chatora', 'ko1', 'ko2', 'ko3']) and all(len(s) == 3 for s in spots.values()), spots
    for k, s in spots.items():
        assert s[0][:2] == home[k][:2] and s[0][2] == 'home' and {x[2] for x in s[1:]} <= {'sit', 'curl'}, (k, s)   # home first, then two plain
    assert r['off'] == [], r['off']   # on the walkable ground, clear of the bench and the crates (round them as the walkers keep)
    away = set()
    for h in ('8', '12', '16', '20'):
        at, drawn = r['out'][h]['at'], r['out'][h]['drawn']
        for k, s in spots.items():
            hit = [p for p in s if p[:2] == at[k]]
            assert hit, (h, k, at[k], s)   # at one of its own
            d = drawn[k]
            assert d['pose'] == hit[0][2], (h, k, d, hit[0])   # in that spot's pose
            assert abs(d['lx'] - d['x']) <= 1 and abs(d['bx'] - d['x']) <= 1 and d['lz'] == d['wz'] and d['btn'] == d['fresh'], (h, k, d)   # drawn there, its button over it
            if hit[0][2] != 'home': away.add(k)
        ids = sorted(at)
        for i, a in enumerate(ids):
            for c in ids[i + 1:]:
                assert ((at[a][0] - at[c][0]) ** 2 + (at[a][1] - at[c][1]) ** 2) ** 0.5 >= 30, (h, a, c, at[a], at[c])   # none on another
    assert len(away) >= 2, away   # some away from home in a band or another
    assert r['out']['13']['at'] == r['out']['12']['at'] and r['again'] == r['out']['20']['at'], r   # the same within a band, drawn anew
    assert r['errs'] == [], r

def test_a_cat_strolls_and_its_button_and_layer_go_with_it(b):
    # spec §4: with motion, the black cat sent off (NEKO.strollNow) walks to another spot of its own — drawn walking, its layer moving along
    # with it, its button over it all the way (where useBtnsHtml would put it, its middle within 4 px of the cat) and its z-index 300 − Y at
    # every step — and there sits down (home: its own pose; 2026-12-02, B10: sat first at a spot to sleep in too); sat down, it is curled
    # up asleep 6 s later (NEKO's pace a tenth for that)
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12); NEKO.setPace(0.1); const from = NEKO.where('kuro'), began = NEKO.strollNow('kuro'), samples = [];
      for (let i = 0; i < 10; i++) { await wait(200); samples.push(Object.assign(lay('kuro'), { pose: pose('kuro') })); }
      await until(() => pose('kuro') !== 'walk', 30000); const there = Object.assign(lay('kuro'), { pose: pose('kuro') });
      if (there.pose === 'sit') await until(() => pose('kuro') === 'curl', 3000); const after = pose('kuro');
      NEKO.setPace(1); return JSON.stringify({ from, began, samples, there, after, spots: NEKO.SPOTS.kuro, errs }); })()"""))
    assert r['began'] is True, r
    s = r['samples']
    assert all(x['pose'] == 'walk' for x in s), s   # under way all 2 s (its shortest walk 100 px, at 40 px a second)
    steps = [((a['x'] - c['x']) ** 2 + (a['y'] - c['y']) ** 2) ** 0.5 for a, c in zip(s, s[1:])]
    assert all(4 <= d <= 13 for d in steps), steps   # on along its way, about 8 px every 0.2 s
    assert len({tuple(x['at']) for x in s}) >= 8, [x['at'] for x in s]   # its layer moving with it
    for x in s:
        assert abs(x['lx'] - x['x']) <= 4 and abs(x['bx'] - x['x']) <= 4 and x['lz'] == x['wz'] and x['btn'] == x['fresh'], x
    t = r['there']
    hit = [p for p in r['spots'] if p[:2] == [t['x'], t['y']]]
    assert hit and hit[0][:2] != r['from'] and t['pose'] == ('home' if hit[0][2] == 'home' else 'sit'), (t, r['spots'], r['from'])   # at another of its own: sat (B10), or home in its own pose
    assert t['lz'] == t['wz'] and t['btn'] == t['fresh'], t
    assert r['after'] == ('curl' if t['pose'] == 'sit' else t['pose']), r   # 換地方睡
    assert r['errs'] == [], r

def test_tapping_a_walking_cat_stops_it_and_opens_its_close_up(b):
    # spec §4, §3.1: the black cat tapped on its way — it stops where it is (still 500 ms on) and sits, the hero walks over beside it (his
    # way read from where it stopped) and its close-up opens: 黒猫
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12); const began = NEKO.strollNow('kuro'); await wait(1000); const walking = pose('kuro');
      tap('kuro'); const at = NEKO.where('kuro'); await wait(500); const still = NEKO.where('kuro'), sat = pose('kuro');
      const opened = Boolean(await until(() => card(), 6000));
      const r = { began, walking, at, still, sat, opened, hero: [yh.X, yh.Y], title: title(), now: NADE.now(), want: plain(TOWN.NADE.kind.kuro[0]), errs }; NADE.close('route'); return JSON.stringify(r); })()"""))
    assert r['began'] is True and r['walking'] == 'walk', r
    assert r['at'] == r['still'] and r['sat'] == 'sit', r   # stopped where it was, sat down
    (x, yy), (hx, hy) = r['at'], r['hero']
    assert abs(hx - (x - 600)) <= 70 and abs(hy - (370 - yy)) <= 6, r   # the hero beside it
    assert r['opened'] and r['want'] == '黒猫' and r['want'] in r['title'] and r['now']['id'] == 'kuro', r
    assert r['errs'] == [], r

def test_a_kitten_strolls_and_the_next_follows(b):
    # spec §4 (fix round 1: it trails, never overtaking): at 16:00 ko1 sits 65 px from its sibling ko2. Sent off away from ko2 (to its spot
    # by the seawall: Math.random held high as it picks), ko2 sets off half a second after it to where ko1 set off, then along ko1's own way:
    # at every sample farther from its end than ko1 from its own, and farther from ko1's end than ko1 (never ahead of it); keeping up (40 px
    # behind or so once caught up, never on it); there after ko1, settled about 30 px behind it, beside it. Sent towards ko2 (Math.random
    # low: the sibling comes to it), or at 12:00 with ko2 180 px off, ko2 stays where it is
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const send = (k) => { const r0 = Math.random; Math.random = () => k; try { return NEKO.strollNow('ko1'); } finally { Math.random = r0; } };
      await go('nekojima', 16); const at0 = { ko1: NEKO.where('ko1'), ko2: NEKO.where('ko2') }, t0 = Date.now(), began = send(0.999), track = [];
      while (Date.now() - t0 < 30000) { const t = Date.now() - t0; track.push({ t, a: NEKO.where('ko1'), b: NEKO.where('ko2'), pa: pose('ko1'), pb: pose('ko2') }); if (t > 1500 && pose('ko1') !== 'walk' && pose('ko2') !== 'walk') break; await wait(40); }
      const stays = async (h, k) => { await go('nekojima', h); const p = NEKO.where('ko2'), s = send(k); await wait(2000); const q = NEKO.where('ko2'); return { s, moved: Math.hypot(q[0] - p[0], q[1] - p[1]), apart: Math.hypot(p[0] - NEKO.SPOTS.ko1[1][0], p[1] - NEKO.SPOTS.ko1[1][1]) }; };
      const toward = await stays(16, 0), far = await stays(12, 0.999);
      return JSON.stringify({ at0, began, track, toward, far, errs }); })()"""))
    dist = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5
    tr, at0 = r['track'], r['at0']
    assert r['began'] is True and dist(at0['ko1'], at0['ko2']) <= 70, r
    end_a, end_b = tr[-1]['a'], tr[-1]['b']
    off = next((x['t'] for x in tr if dist(x['b'], at0['ko2']) > 0.5), None)
    assert off is not None and 400 <= off <= 1500, off   # off half a second after it
    there_a = next(x['t'] for x in tr if x['pa'] != 'walk'); there_b = next((x['t'] for x in tr if x['t'] > off and x['pb'] != 'walk'), None)
    assert there_b is not None and there_b > there_a and tr[-1]['pb'] in ('sit', 'curl'), (there_a, there_b, tr[-1])   # there after it
    # ko1's way as sampled (its points, how far along each is); where a point lies along it (how far along, how far off it)
    way, S = [x['a'] for x in tr], [0.0]
    for u, v in zip(way, way[1:]): S.append(S[-1] + dist(u, v))
    def along(p):
        best = (1e9, 0.0)
        for i, (u, v) in enumerate(zip(way, way[1:])):
            dx, dy = v[0] - u[0], v[1] - u[1]; L2 = dx * dx + dy * dy
            k = 0 if not L2 else max(0, min(1, ((p[0] - u[0]) * dx + (p[1] - u[1]) * dy) / L2)); e = dist(p, [u[0] + dx * k, u[1] + dy * k])
            if e < best[0] - 1e-9: best = (e, S[i] + L2 ** 0.5 * k)
        return best
    joined = next((i for i, x in enumerate(tr) if dist(x['b'], at0['ko1']) < 3), None)
    assert joined is not None, [x['b'] for x in tr][:40]   # to where ko1 set off …
    assert max(along(x['b'])[0] for x in tr[joined:]) <= 2.5, max(along(x['b'])[0] for x in tr[joined:])   # … and on along its own way
    s_end = along(end_b)[1]
    for i, x in enumerate(tr):
        if x['pa'] != 'walk': continue
        mine = (dist(x['b'], at0['ko1']) + s_end) if i < joined else s_end - along(x['b'])[1]   # ko2's way left (to where ko1 set off, at the least)
        assert mine > S[-1] - S[i], (i, x, mine, S[-1] - S[i])   # farther from its end than ko1 from its own
        assert dist(x['b'], end_a) > dist(x['a'], end_a), (i, x)   # farther from ko1's end than ko1 …
        if i >= joined: assert S[i] - along(x['b'])[1] >= 35, (i, x, S[i] - along(x['b'])[1])   # … never nearer it along its way than 35 px
    gaps = [dist(x['a'], x['b']) for x in tr if x['pa'] == 'walk' and x['t'] > off]
    assert min(gaps) >= 25 and min(gaps) <= 45, (min(gaps), gaps)   # kept up, never on it
    assert 25 <= dist(end_a, end_b) <= 35, (end_a, end_b)   # settled about 30 px behind it
    for k in ('toward', 'far'):
        assert r[k]['s'] is True and r[k]['moved'] < 0.5, (k, r[k])   # the sibling stays where it is
    assert r['far']['apart'] > 150, r['far']
    assert r['errs'] == [], r

def test_on_a_tour_the_cats_keep_still_at_home(b):
    # spec §4: off a tour at 16:00 some cats are away from home; with t9's group on the island (CRUISE.bound) at the same hour every cat is
    # at home as the trip's lines have them (the one asleep on the blue crate, the black one stretching), none walks (NEKO.strollNow: false)
    # and none does a thing of its own — 3 s at a tenth of NEKO's pace, with motion on
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + TOUR9 + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const homeNow = () => Object.keys(NEKO.CAT_AT).filter((id) => JSON.stringify(NEKO.where(id)) !== JSON.stringify(NEKO.CAT_AT[id].slice(0, 2)));
      await go('nekojima', 16); const awayOff = homeNow();
      NEKO.setPace(0.1); const bound = tour9('jinja'); await go('nekojima', 16); const d = doings(), p0 = all(), away = homeNow(), poses = GROUND.map(pose);
      const tried = [NEKO.strollNow(), NEKO.strollNow('kuro')]; await wait(3000); NEKO.setPace(1);
      return JSON.stringify({ awayOff, bound, still: CRUISE.bound('nekojima'), away, poses, tried, same: JSON.stringify(all()) === JSON.stringify(p0), fx: d.fx.filter(own), errs }); })()"""))
    assert r['awayOff'], r   # off a tour some are elsewhere at this hour (so this can fail)
    assert r['bound'] and r['still'] and r['away'] == [] and r['poses'] == ['home'] * 6, r   # at home, in their own poses
    assert r['tried'] == [False, False] and r['same'] and r['fx'] == [], r
    assert r['errs'] == [], r

def test_nothing_runs_once_the_island_is_left(b):
    # spec §4: the hero off to the harbour (1) with two strolls under way and the cats doing their own (NEKO at a twentieth of its pace),
    # (2) with none walking, only its next stroll and doing waiting (its own pace) — every timer and animation frame NEKO asked for (a
    # doing's end too) is done with or called off at once, none is asked for from then on, nothing about the old island's cats' layers
    # changes (their place, size, z-index, drawing) and nothing goes wrong
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const raf = window.requestAnimationFrame, caf = window.cancelAnimationFrame, st = window.setTimeout, ct = window.clearTimeout, ours = () => /71z_neko/.test(String(new Error().stack));
      const timers = new Set(), frames = new Set(); let left = false, asked = 0;
      window.setTimeout = (f, ms, ...a) => { const mine = ours(); const id = st.call(window, (...q) => { timers.delete(id); return f(...q); }, ms, ...a); if (mine) { timers.add(id); if (left) asked++; } return id; };
      window.clearTimeout = (id) => { timers.delete(id); return ct.call(window, id); };
      window.requestAnimationFrame = (f) => { const mine = ours(); const id = raf.call(window, (t) => { frames.delete(id); return f(t); }); if (mine) { frames.add(id); if (left) asked++; } return id; };
      window.cancelAnimationFrame = (id) => { frames.delete(id); return caf.call(window, id); };
      const leave = async (stroll) => {
        left = false; await go('nekojima', 12); const began = stroll ? [NEKO.strollNow('kuro'), NEKO.strollNow('shiro')] : []; await wait(stroll ? 1200 : 200);
        const old = y(), walking = GROUND.filter((id) => pose(id) === 'walk'), changes = [], mo = new MutationObserver((ms) => ms.forEach((m) => { if (m.attributeName !== 'class') changes.push(m.attributeName); }));
        GROUND.forEach((id) => mo.observe(layer(id), { attributes: true, subtree: true }));
        const before = { timers: timers.size, frames: frames.size };
        left = true; location.hash = '#/harbor'; await wait(60); const pending = { timers: timers.size, frames: frames.size };
        await wait(2000); mo.disconnect();
        return { began, walking, before, pending, asked, gone: !old.isConnected, place: y() && y().dataset.place, changes }; };
      NEKO.setPace(0.05); const one = await leave(true); asked = 0; NEKO.setPace(1); const two = await leave(false);
      Object.assign(window, { requestAnimationFrame: raf, cancelAnimationFrame: caf, setTimeout: st, clearTimeout: ct });
      return JSON.stringify({ one, two, errs }); })()"""))
    one, two = r['one'], r['two']
    assert one['began'] == [True, True] and one['walking'] and one['before']['timers'] > 0 and one['before']['frames'] > 0, one   # under way (so this can fail)
    assert two['walking'] == [] and two['before']['timers'] >= 2 and two['before']['frames'] == 0, two   # its next stroll and doing waiting
    for x in (one, two):
        assert x['gone'] and x['place'] == 'harbor', x
        assert x['pending'] == {'timers': 0, 'frames': 0} and x['asked'] == 0 and x['changes'] == [], x   # nothing left over, nothing new
    assert r['errs'] == [], r

def test_idle_doings_come_now_and_then(b):
    # spec §4: with motion, now and then (every 12–20 s; here at a tenth of NEKO's pace) a cat left be does its own doing — its part given
    # its own class (PLACE_USE's fxc) by the pose it is in then (2026-12-02, B1: at home its own; sat, its own sat doing; curled up, an ear,
    # its tail's tip or a resettle — so the tuxedo asleep on the roof, its own unasked: ruling R11) — with no words popping up
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + T3 + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      NEKO.setPace(0.1); await T3.go('nekojima', 12); const d = doings(), rec = T3.rec(); await wait(5000); NEKO.setPace(1);
      return JSON.stringify({ fx: rec.fx, pops: d.pops, errs }); })()"""))
    home = {'njTora': 'nj-purr', 'njMike': 'nj-meow', 'njKuro': 'nj-yawn', 'njShiro': 'nj-blink', 'njChatora': 'nj-roll', 'njHai': 'nj-snub', 'njKo1': 'nj-bat', 'njKo2': 'nj-pounce', 'njKo3': 'nj-tumble'}
    sat = {'njKuro': 'nj-yawn', 'njShiro': 'nj-blink', 'njChatora': 'nj-swish', 'njKo1': 'nj-meow', 'njKo2': 'nj-meow', 'njKo3': 'nj-meow'}
    assert r['fx'], r   # some cat did something
    for f in r['fx']:
        k, rest = f.split('.', 1); cls, pose = rest.split('@')
        asleep = pose == 'curl' or k == 'njHachi'   # curled up asleep: away from home, or the tuxedo at home on the roof
        want = (cls if cls in ('nj-flick', 'nj-twitch', 'nj-settle') else None) if asleep else home[k] if pose == 'home' else sat[k] if pose == 'sit' else None
        assert cls == want, (f, pose)   # its own, by its pose
    assert r['pops'] == [] and r['errs'] == [], r   # no words

def test_the_island_waits_while_a_close_up_is_open(b):
    # the final review's Minor 3: with motion and NEKO at a tenth of its pace, the black cat's close-up open — for 5 s (50 s of the island's
    # time: a doing every 12–20 s, a stroll every 25–45 s) no cat does a doing of its own, none plays its sound (no other cat's meow or purr
    # over the petted one's) and none gets up to stroll; the card shut, the doings come again
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      NEKO.setPace(0.1); await go('nekojima', 12); const played = [], realP = SND.play; SND.play = (n, o) => { played.push(n); return realP(n, o); };
      NADE.open(y(), 'kuro'); await until(() => card(), 2000); const d = doings(), walked = new Set(), t0 = Date.now();
      while (Date.now() - t0 < 5000) { GROUND.forEach((id) => { if (pose(id) === 'walk') walked.add(id); }); await wait(100); }
      const during = { open: Boolean(card()), fx: d.fx.filter(own), played: played.slice(), walked: [...walked] };
      NADE.close('route'); d.fx.length = 0; played.length = 0; await until(() => d.fx.filter(own).length > 0, 6000);
      const after = { fx: d.fx.filter(own), played: played.slice() }; NEKO.setPace(1); SND.play = realP;
      return JSON.stringify({ during, after, errs }); })()"""))
    assert r['during'] == {'open': True, 'fx': [], 'played': [], 'walked': []}, r['during']   # all still under it
    assert r['after']['fx'] and r['errs'] == [], r   # its doings again once it is shut

def test_reduced_motion_keeps_them_still(b):
    # spec §4: motion reduced — no stroll (NEKO.strollNow: false) and no doing of their own (2.5 s at a tenth of NEKO's pace: 25 s); the
    # same with motion walks and does (so this can fail)
    js = """(async () => { %s NEKO.setPace(0.1); await go('nekojima', 12); const d = doings(), p0 = all(), s = [NEKO.strollNow(), NEKO.strollNow('ko3')]; await wait(2500); NEKO.setPace(1);
      return JSON.stringify({ s, fx: d.fx.filter(own), same: JSON.stringify(p0) === JSON.stringify(all()) }); })()"""
    still, moving = json.loads(ev(b, js % (FRESH + ABOUT))), json.loads(ev(b, js % (MOTION + ABOUT)))
    assert still == {'s': [False, False], 'fx': [], 'same': True}, still
    assert moving['s'][0] is True and not moving['same'] and moving['fx'], moving

# ======== the review's fixes to the cats in the scenes (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md
# §3; Task 3: B1, B4, B5, B10–B14, C8, each cat's own look) ========
# T3: helpers kept on the page between a test's steps (one with a finger's taps runs as several: the cdp 'tap' step between evals) —
# go(place, h, d): there at an hour of the day d days after the tests' own (2026-11-10); pose(id): what an island cat is drawn doing
# (its classes: home, sit, curl, walk); part, btn; aim(id): the camera held over a use button (or sel: a button of the page), its
# middle on the screen when a finger there would touch it (elementFromPoint says so: ruling 7, B4), else null — the 'tap' step's point;
# rec(): from then on each class an island cat's part is given ('njKo2.nj-pounce@curl': with its pose then; each record's own change —
# the next record's old value, or the classes now — as a class taken off that was not there still writes the attribute) and each sound
# (SND.use's, SND.play's); fig(): the hero's figure on the screen (what is drawn of him)
T3 = """window.T3 = (() => { const T = {}, y = () => document.querySelector('#view .yard');
    T.y = y; T.wait = (ms) => new Promise((q) => setTimeout(q, ms));
    T.until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await T.wait(50); return f(); };
    T.go = async (place, h = 12, d = 0, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10 + d) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await T.wait(300); };
    T.part = (id) => y().querySelector(`.land [data-fx="${NEKO.FX(id)}"]`); T.btn = (id) => y().querySelector(`.use-btn[data-use="${id}"]`);
    T.pose = (id) => { const c = T.part(id).querySelector('.nj-cat').getAttribute('class').split(' '); return ['sit', 'curl', 'walk'].find((p) => c.includes('nj-' + p)) || 'home'; };
    T.aim = (id, sel) => { const b = sel ? document.querySelector(sel) : T.btn(id); if (!b || b.hidden) return null; const p = y() && y().dataset.place;
      if (!sel && !DOWN[p] && !INDOOR.includes(p)) { YCAM.free = true; yCamTo(y(), (parseFloat(b.style.marginLeft) + parseFloat(b.style.width) / 2) * ycam.YW / 1200); }
      const r = b.getBoundingClientRect(), x = r.left + r.width / 2, yy = r.top + r.height / 2, e = document.elementFromPoint(x, yy); return e && b.contains(e) ? [x, yy] : null; };
    T.rec = () => { const r = { fx: [], snd: [] }, ids = Object.fromEntries(Object.keys(NEKO.CAT_AT).map((id) => [NEKO.FX(id), id]));
      new MutationObserver((ms) => ms.forEach((m, i) => { const e = m.target, id = e.dataset && ids[e.dataset.fx]; if (!id) return; const was = (m.oldValue || '').split(' '), next = ms.slice(i + 1).find((n) => n.target === e);
        (next ? (next.oldValue || '').split(' ') : [...e.classList]).filter((c) => c && !was.includes(c)).forEach((c) => r.fx.push(`${e.dataset.fx}.${c}@${T.pose(id)}`)); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], attributeOldValue: true, subtree: true });
      const u = SND.use, p = SND.play; SND.use = (place, t) => { r.snd.push(...useSound(place, t).filter(Boolean)); return u(place, t); }; SND.play = (n, o) => { r.snd.push(n); return p(n, o); };
      return r; };
    T.fig = () => { const u = [1e9, 1e9, -1e9, -1e9]; y().querySelectorAll('.yhero svg :is(path, ellipse, circle, rect, polygon)').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && r.height > 0) { u[0] = Math.min(u[0], r.left); u[1] = Math.min(u[1], r.top); u[2] = Math.max(u[2], r.right); u[3] = Math.max(u[3], r.bottom); } }); return u; };
    return T; })();"""
# where an island cat's marks are on its head as seen (C8): the middle (screen x) of what is drawn in that colour in its head, less the
# head's own middle (its box: ears, face and whiskers about it) — under 0 on the left as we see it, over 0 on the right; its facing (the
# sign of its drawing's x scale)
SIDE = """const side = (id, c) => { const hd = T3.part(id).querySelector('.nj-hd') || T3.part(id).querySelector('.nj-head'), r = hd.getBoundingClientRect(), mid = (r.left + r.right) / 2;
    const es = [...hd.querySelectorAll('*')].filter((e) => (e.getAttribute('style') || '').includes('--c:' + c)); if (!es.length) return null;
    const xs = es.map((e) => { const q = e.getBoundingClientRect(); return (q.left + q.right) / 2; }); return Math.round((xs.reduce((a, v) => a + v, 0) / xs.length - mid) * 10) / 10; };
  const facing = (id) => (T3.part(id).firstElementChild.getAttribute('transform').includes('scale(-') ? -1 : 1);
  const rel = (id, sel) => { const hd = T3.part(id).querySelector('.nj-hd'), e = T3.part(id).querySelector(sel); if (!hd || !e) return null; const q = hd.getBoundingClientRect(), m = e.getBoundingClientRect(); return Math.round(((m.left + m.right) - (q.left + q.right)) / 2 * 10) / 10; };"""
# a home doing out of its own pose (B1): never seen on one curled up asleep — the class, or what it moves
HOME_DOINGS = {'nj-pounce', 'nj-tumble', 'nj-roll', 'nj-yawn', 'nj-stretch'}
HOME_MOVES = {'njPounce', 'njTumble', 'njRoll', 'njStretch', 'njYawnHead', 'njMouth', 'njMeowHead', 'njPaddle', 'njBat'}

def test_a_curled_cat_never_meows_or_tumbles(b):
    # B1 (spec §3.1): each of the six on the ground curled up asleep at a spot of its own (an hour and a day that has it there) — its
    # doing unasked (every other cat held busy, NEKO at a tenth of its pace), its greeting to a finger's tap and its answer to 「またね」
    # (a finger's tap too) are an ear flicked, its tail's tip twitched or a resettle, a soft purr at most: no meow (sound or word), none
    # of the pounce, the tumble, the roll, the stretch or the yawn — the answer, given its home doing's name by the close-up (NADE),
    # drawn as the ear flick too (what moves: no pounce, tumble, roll, stretch, yawn nor open mouth)
    setup = "(async () => { " + MOTION + T3 + """ const found = {};
      for (let d = 0; d < 40 && Object.keys(found).length < 6; d++) for (const h of [8, 12, 16, 20]) {
        await T3.go('nekojima', h, d); NEKO.GROUND_CATS.forEach((id) => { if (!found[id] && T3.pose(id) === 'curl') found[id] = [h, d]; }); }
      return JSON.stringify(found); })()"""
    found = json.loads(b.run([("nav", URL), ("wait", READY), ("eval", setup)], timeout=120)[-1])
    assert sorted(found) == sorted(['kuro', 'shiro', 'chatora', 'ko1', 'ko2', 'ko3']), found
    out = {}
    for cid, (h, d) in found.items():
        prep = """(async () => { NEKO.setPace(0.1); NADE.close('route'); await T3.go('nekojima', %d, %d); const id = '%s', others = Object.keys(NEKO.CAT_AT).filter((o) => o !== id);
          others.forEach((o) => T3.part(o).classList.add('nqt-held')); const r = window.__r = T3.rec(), mine = () => r.fx.filter((f) => f.startsWith(NEKO.FX(id) + '.'));
          const pose = T3.pose(id); await T3.until(() => mine().length > 0, 5000); await T3.wait(100);
          const idle = { pose, fx: mine(), snd: r.snd.slice() }; r.fx.length = 0; r.snd.length = 0; window.__pops = [];
          new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) window.__pops.push(n.textContent); }))).observe(document.getElementById('view'), { childList: true, subtree: true });
          return JSON.stringify(idle); })()""" % (h, d, cid)
        greet = """(async () => { const id = '%s', r = window.__r; await T3.until(() => NADE.now() && NADE.now().id === id, 5000);
          const g = { open: (NADE.now() || {}).id === id, pose: T3.pose(id), fx: r.fx.filter((f) => f.startsWith(NEKO.FX(id) + '.')), snd: r.snd.slice(), pops: window.__pops.slice() };
          r.fx.length = 0; r.snd.length = 0; return JSON.stringify(g); })()""" % cid
        answer = """(async () => { const id = '%s', r = window.__r, p = T3.part(id); await T3.until(() => !document.querySelector('.nade-card'), 4000);
          await T3.until(() => p.classList.length > 0, 3000); await T3.wait(250);
          const an = (s) => [...p.querySelectorAll(s)].map((e) => getComputedStyle(e).animationName);
          const a = { pose: T3.pose(id), cls: [...p.classList], snd: r.snd.slice(), cat: an('.nj-cat'), head: an('.nj-head'), mouth: an('.nj-mo'), body: an('.nj-body'), ear: an('.nj-ear') };
          Object.keys(NEKO.CAT_AT).forEach((o) => T3.part(o).classList.remove('nqt-held')); NEKO.setPace(1); return JSON.stringify(a); })()""" % cid
        res = b.run([("eval", prep), ("tap", "T3.aim('%s')" % cid), ("eval", greet), ("tap", "T3.aim(null, '.nade-ok')"), ("eval", answer)], timeout=60)
        out[cid] = [json.loads(x) for x in res]
    # ハチ asleep on the roof (ruling R11): its own unasked a curled one's (every other cat held busy), a purr at most; tapped, it still wakes
    # with its sleepy chirp (the player woke it)
    hachi = b.run([("eval", """(async () => { NEKO.setPace(0.1); NADE.close('route'); await T3.go('nekojima', 12); const others = Object.keys(NEKO.CAT_AT).filter((o) => o !== 'hachi');
        others.forEach((o) => T3.part(o).classList.add('nqt-held')); const r = window.__r = T3.rec(), p = T3.part('hachi'), mine = () => r.fx.filter((f) => f.startsWith('njHachi.'));
        await T3.until(() => mine().length > 0, 5000); await T3.wait(250); const an = (sel) => [...p.querySelectorAll(sel)].map((e) => getComputedStyle(e).animationName);
        const idle = { fx: mine(), snd: r.snd.slice(), moves: [...an('.nj-ear'), ...an('.nj-tail'), ...an('.nj-cat')] }; window.__pops = [];
        new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) window.__pops.push(n.textContent); }))).observe(document.getElementById('view'), { childList: true, subtree: true });
        window.__hachiIdle = idle; return 1; })()"""), ("eval", "(() => { window.__r.fx.length = 0; window.__r.snd.length = 0; window.__pops.length = 0; return 1; })()"), ("tap", "T3.aim('hachi')"),
        ("eval", """(async () => { const r = window.__r; await T3.until(() => r.fx.some((f) => f.startsWith('njHachi.nj-wake')), 5000); await T3.wait(400);
        const tap = { fx: r.fx.filter((f) => f.startsWith('njHachi.')), snd: r.snd.slice(), pops: window.__pops.slice() };
        Object.keys(NEKO.CAT_AT).forEach((o) => T3.part(o).classList.remove('nqt-held')); NEKO.setPace(1); return JSON.stringify({ idle: window.__hachiIdle, tap }); })()""")], timeout=60)[-1]
    hachi = json.loads(hachi)
    cls = {f.split('.', 1)[1].split('@')[0] for f in hachi['idle']['fx']}
    assert cls and cls <= {'nj-flick', 'nj-twitch', 'nj-settle'} and set(hachi['idle']['snd']) <= {'purr'}, hachi['idle']   # asleep, unasked
    assert {'njEarFlick', 'njTwitch', 'njSettle'} & set(hachi['idle']['moves']), hachi['idle']   # and drawn so
    assert any(f.startswith('njHachi.nj-wake') for f in hachi['tap']['fx']) and 'ニャ…？' in hachi['tap']['pops'], hachi['tap']   # tapped: it wakes
    for cid, (idle, g, a) in out.items():
        assert idle['pose'] == 'curl' and idle['fx'], (cid, idle)   # curled up, and it did something of its own (so this can fail)
        for phase, x in (('idle', idle), ('greeting', g)):
            cls = {f.split('.', 1)[1].split('@')[0] for f in x['fx']}
            assert cls and cls <= {'nj-flick', 'nj-twitch', 'nj-settle'} and not cls & HOME_DOINGS, (cid, phase, x)
            assert 'meow' not in x['snd'] and set(x['snd']) <= {'purr'}, (cid, phase, x)
        assert g['open'] and g['pose'] == 'curl' and g['pops'] and not any(k in ''.join(g['pops']) for k in ('ニャ', 'ミャ', 'ミィ')), (cid, g)   # its word not a meow
        assert a['pose'] == 'curl' and a['cls'] and 'meow' not in a['snd'] and set(a['snd']) <= {'purr'}, (cid, a)
        assert not set(a['cat'] + a['head'] + a['mouth'] + a['body']) & HOME_MOVES and a['ear'] and set(a['ear']) == {'njEarFlick'}, (cid, a)   # its ear flicked, nothing else of it

# a sat cat's own doing (B1): its class, what its doing moves, its sound
SAT_DOING = {'kuro': 'nj-yawn', 'shiro': 'nj-blink', 'chatora': 'nj-swish', 'ko1': 'nj-meow', 'ko2': 'nj-meow', 'ko3': 'nj-meow'}
SAT_MOVES = {'kuro': {'head': 'njYawnHead', 'mouth': 'njMouth'}, 'shiro': {'eyes': 'njBlinkSat'}, 'chatora': {'tail': 'njSwish'},
             'ko1': {'head': 'njMeowHead', 'mouth': 'njMouth'}, 'ko2': {'head': 'njMeowHead', 'mouth': 'njMouth'}, 'ko3': {'head': 'njMeowHead', 'mouth': 'njMouth'}}
HOME_ONLY = {'njPounce', 'njTumble', 'njRoll', 'njStretch', 'njPaddle', 'njBat', 'njLick', 'njGroomHead', 'njPawDown', 'njSlow', 'njSlowShut'}

def test_a_sat_cat_does_its_own_sat_doing(b):
    # B1 (spec §3.1; fix round 1, Minor 2): each of the six on the ground sat at a spot of its own (an hour and a day that has it there),
    # every other cat held busy, NEKO at a tenth of its pace — its doing unasked is its sat one and that only: the black one's yawn, the
    # white one's slow blink, the ginger's tail swished (each purring), a kitten's meow (with a meow) — drawn so (the yawning head and its
    # open mouth, the eyes' blink, the tail, the meowing head and mouth), never a home doing: no pounce, tumble, roll, stretch, paddle nor
    # bat, nor the white one's washing
    r = json.loads(ev(b, "(async () => { " + MOTION + T3 + """ const found = {}, out = {};
      for (let d = 0; d < 40 && Object.keys(found).length < 6; d++) for (const h of [8, 12, 16, 20]) {
        await T3.go('nekojima', h, d); NEKO.GROUND_CATS.forEach((id) => { if (!found[id] && T3.pose(id) === 'sit') found[id] = [h, d]; }); }
      NEKO.setPace(0.1);
      for (const [id, [h, d]] of Object.entries(found)) {
        await T3.go('nekojima', h, d); const others = Object.keys(NEKO.CAT_AT).filter((o) => o !== id); others.forEach((o) => T3.part(o).classList.add('nqt-held'));
        const rec = T3.rec(), p = T3.part(id), mine = () => rec.fx.filter((f) => f.startsWith(NEKO.FX(id) + '.')), pose = T3.pose(id);
        await T3.until(() => mine().length > 0, 5000); await T3.wait(250);
        const an = (sel) => [...p.querySelectorAll(sel)].map((e) => getComputedStyle(e).animationName);
        out[id] = { pose, fx: mine(), snd: rec.snd.slice(), moves: { cat: an('.nj-cat'), head: an('.nj-head'), mouth: an('.nj-mo'), eyes: an('.nj-eo').concat(an('.nj-ec')), tail: an('.nj-tail'), body: an('.nj-body'), paw: an('.nj-paw').concat(an('.nj-lick')) } };
        others.forEach((o) => T3.part(o).classList.remove('nqt-held')); }
      NEKO.setPace(1); return JSON.stringify({ found, out }); })()"""))
    assert sorted(r['found']) == sorted(SAT_DOING), r['found']
    for cid, x in r['out'].items():
        assert x['pose'] == 'sit' and [f.split('.', 1)[1].split('@')[0] for f in x['fx']] == [SAT_DOING[cid]], (cid, x)   # sat, its sat doing only
        for part, anim in SAT_MOVES[cid].items():
            assert anim in x['moves'][part], (cid, part, x['moves'])   # drawn so
        assert not HOME_ONLY & {a for v in x['moves'].values() for a in v}, (cid, x['moves'])   # no home doing out of its own pose
        assert x['snd'] == (['meow'] if cid.startswith('ko') else ['purr']), (cid, x['snd'])

def test_arriving_at_a_curl_spot_sits_first(b):
    # B10 (spec §3.1): one at home sent to its spot to sleep in (NEKO.strollNow, Math.random held as it picks: that spot) sits down as it
    # gets there and curls up asleep 6 s later once left be (NEKO at a tenth of its pace: 0.6 s, more if it does a doing of its own
    # meanwhile) — not curled up the moment it arrives
    r = json.loads(ev(b, "(async () => { " + MOTION + T3 + """ NEKO.setPace(0.1); const out = [];
      for (const id of ['ko3', 'kuro', 'shiro', 'ko1']) {
        const curl = NEKO.SPOTS[id].find((s) => s[2] === 'curl'); let ok = false;
        for (let d = 0; d < 12 && !ok; d++) for (const h of [8, 12, 16, 20]) { await T3.go('nekojima', h, d); if (T3.pose(id) === 'home') { ok = true; break; } }
        if (!ok) continue;
        const ss = NEKO.SPOTS[id].slice(1), k = ss.indexOf(curl), r0 = Math.random; Math.random = () => (k + 0.5) / ss.length; let began; try { began = NEKO.strollNow(id); } finally { Math.random = r0; }
        await T3.until(() => T3.pose(id) !== 'walk', 20000); const at = NEKO.where(id), first = T3.pose(id), t1 = Date.now();
        await T3.until(() => T3.pose(id) === 'curl', 7000); out.push({ id, began, at, curl: curl.slice(0, 2), first, curled: Date.now() - t1, final: T3.pose(id) }); }
      NEKO.setPace(1); return JSON.stringify(out); })()"""))
    there = [x for x in r if x['began'] and x['at'] == x['curl']]
    assert len(there) >= 2, r   # sent there and got there (so this can fail)
    for x in there:
        assert x['first'] == 'sit' and x['final'] == 'curl' and 300 <= x['curled'] <= 6000, x   # sat first, curled up later (later still if it did a doing of its own meanwhile: once left be)

def test_home_doings_play_once_on_arriving_home(b):
    # B14 (spec §3.1): the black one and the ginger one away from home sent home (Math.random held: home) — getting there each plays its
    # own once as it settles into its own pose: the black one's stretch (nj-yawn), the ginger's roll (nj-roll), given that class once as
    # it arrives and nothing else of its own in the 1.5 s after, nothing on the way
    r = json.loads(ev(b, "(async () => { " + MOTION + T3 + """ const out = {};
      for (const id of ['kuro', 'chatora']) {
        const home = NEKO.CAT_AT[id].slice(0, 2), clear = () => NEKO.GROUND_CATS.filter((o) => o !== id).every((o) => Math.hypot(NEKO.where(o)[0] - home[0], NEKO.where(o)[1] - home[1]) >= 30); let ok = false;
        for (let d = 0; d < 12 && !ok; d++) for (const h of [8, 12, 16, 20]) { await T3.go('nekojima', h, d); if (T3.pose(id) !== 'home' && clear()) { ok = true; break; } }
        const rec = T3.rec(), mine = () => rec.fx.filter((f) => f.startsWith(NEKO.FX(id) + '.'));
        const r0 = Math.random; Math.random = () => 0.01; let began; try { began = NEKO.strollNow(id); } finally { Math.random = r0; }
        await T3.until(() => T3.pose(id) !== 'walk', 20000); const onWay = mine().filter((f) => !f.endsWith('@home')), there = T3.pose(id); await T3.wait(1500);
        out[id] = { ok, began, there, at: NEKO.where(id), home, onWay, after: mine().filter((f) => f.endsWith('@home')) }; }
      return JSON.stringify(out); })()"""))
    want = {'kuro': 'nj-yawn', 'chatora': 'nj-roll'}
    for cid, x in r.items():
        assert x['ok'] and x['began'] is True and x['there'] == 'home' and x['at'] == x['home'], (cid, x)   # away, sent home, there
        assert x['onWay'] == [] and [f.split('.', 1)[1].split('@')[0] for f in x['after']] == [want[cid]], (cid, x)   # once, as it settles

# the low crates' and the bench's tops seen from behind (B11), in the hero's units, from where the island has them (NEKO.HAKO, HAKO_TOP,
# BENCH): [X0, X1] (what each spans: a crate 40 wide, the bench its length), [Y0, Y1] (from its feet — a crate's 22 below its top, the
# bench's legs 24 below its seat — to a little past its top — a crate's, the bench back's 26 over its seat: a cat's paws there are hidden
# behind it or along its top)
def topbands(g):
    H, HT, B = g['hako'], g['top'], g['bench']
    return [[H[0][0] - 600, H[-1][0] + 40 - 600, 370 - (HT + 22), 370 - HT + 6], [B['x'] - 600, B['x'] + B['w'] - 600, 370 - (B['y'] + 24), 370 - (B['y'] - 26) + 6]]

def test_walkers_keep_off_the_crate_and_bench_tops(b):
    # B11 (spec §3.1): at 7:00 the kitten at home by the net sent to its spot by the seawall (the review's walk: along the low crates' and
    # the bench's tops), its sibling trailing it — every frame of every cat on its way (each animation frame) clear of both tops: none
    # within 8 px of either's span with its paws between its feet and a little past its top; so every way between two spots of any of the
    # six (NEKO.route, every 2 px along it)
    r = json.loads(ev(b, "(async () => { " + MOTION + T3 + """ await T3.go('nekojima', 7); const at0 = NEKO.where('ko1'), home = NEKO.CAT_AT.ko1.slice(0, 2), s = [];
      const r0 = Math.random; Math.random = () => 0.999; let began; try { began = NEKO.strollNow('ko1'); } finally { Math.random = r0; }
      let on = true; const tick = () => { NEKO.GROUND_CATS.forEach((id) => { if (T3.pose(id) === 'walk') { const [x, yy] = NEKO.where(id); s.push([id, x - 600, 370 - yy]); } }); if (on) requestAnimationFrame(tick); }; requestAnimationFrame(tick);
      await T3.wait(500); await T3.until(() => NEKO.GROUND_CATS.every((id) => T3.pose(id) !== 'walk'), 25000); on = false;
      const ways = []; if (NEKO.route) NEKO.GROUND_CATS.forEach((id) => NEKO.SPOTS[id].forEach((p) => NEKO.SPOTS[id].forEach((q) => { if (p === q) return; const w = NEKO.route(p, q), pts = [];
        for (let i = 1; i < w.length; i++) { const n = Math.max(1, Math.ceil(Math.hypot(w[i][0] - w[i - 1][0], w[i][1] - w[i - 1][1]) / 2)); for (let j = 0; j <= n; j++) pts.push([w[i - 1][0] + (w[i][0] - w[i - 1][0]) * j / n - 600, 370 - (w[i - 1][1] + (w[i][1] - w[i - 1][1]) * j / n)]); }
        ways.push([id, p.slice(0, 2), q.slice(0, 2), pts]); })));
      return JSON.stringify({ at0, home, began, s, end: NEKO.where('ko1'), ways, route: Boolean(NEKO.route), geo: { hako: NEKO.HAKO, top: NEKO.HAKO_TOP, bench: NEKO.BENCH } }); })()"""))
    bands = topbands(r['geo'])
    along = lambda X, Y: [k for k, (x0, x1, y0, y1) in enumerate(bands) if y0 <= Y <= y1 and x0 - 8 <= X <= x1 + 8]
    assert r['began'] is True and r['at0'] == r['home'] and r['end'] == [324, 266] and len(r['s']) > 60, {k: r[k] for k in ('began', 'at0', 'home', 'end')}   # the review's walk
    assert [x for x in r['s'] if along(x[1], x[2])] == [], [x for x in r['s'] if along(x[1], x[2])][:12]
    assert r['route'] and len(r['ways']) == 36, len(r['ways'])
    for cid, p, q, pts in r['ways']:
        assert [pt for pt in pts if along(*pt)] == [], (cid, p, q, [pt for pt in pts if along(*pt)][:6])

def test_hai_stays_away_a_while_and_comes_back_clear_of_the_statue(b):
    # B12 (spec §3.1): ぎん walks off its close-up (a touch on its back): in the scene it gets up and goes off to the right in its walking
    # drawing (away from the stone cat on its left), fading out, and stays away 30–60 s (NEKO at a tenth of its pace: 3–6 s) — its button
    # hidden all that while, none for a finger there — then comes back from the right, never left of where it sits, and sits there again,
    # its button back where a finger touches it, NEKO counting it free: its own doing comes again unasked (the final review's Minor 4)
    r = json.loads(ev(b, "(async () => { " + MOTION + ABOUT + PET + T3 + """ NEKO.setPace(0.1); await T3.go('nekojima', 12); YCAM.free = true; yCamTo(y(), NEKO.CAT_AT.hai[0] - 600); await T3.wait(200);
      const p = T3.part('hai'), c = () => p.querySelector('.nj-cat'), hb = T3.btn('hai'), R = (e) => e.getBoundingClientRect(), home = R(c()), mid = (home.left + home.right) / 2;
      NADE.open(y(), 'hai'); await until(() => card(), 3000); NADE.setPace(1); touch('back'); await until(() => !card(), 8000); const t0 = Date.now(), s = [];
      while (Date.now() - t0 < 12000) { const k = c().getAttribute('class'), q = R(c()), cs = getComputedStyle(c());
        s.push({ t: Date.now() - t0, k, x: Math.round((q.left + q.right) / 2), op: +cs.opacity, disp: cs.display, hidden: hb.hidden });
        if (k.includes('nj-home') && Date.now() - t0 > 2500) break; await T3.wait(80); }
      await T3.wait(200); const back = T3.aim('hai'), others = Object.keys(NEKO.CAT_AT).filter((o) => o !== 'hai'); others.forEach((o) => T3.part(o).classList.add('nqt-held'));
      const rec = T3.rec(); await T3.until(() => rec.fx.some((f) => f.startsWith('njHai.')), 6000); const again = rec.fx.filter((f) => f.startsWith('njHai.'));
      others.forEach((o) => T3.part(o).classList.remove('nqt-held')); NEKO.setPace(1);
      return JSON.stringify({ mid: Math.round(mid), s, back, again, last: c().getAttribute('class') }); })()"""))
    s, mid = r['s'], r['mid']
    off = [x for x in s if 'nj-off' in x['k']]; gone = [x for x in s if x['disp'] == 'none']; on = [x for x in s if 'nj-on' in x['k']]
    assert off and s[0] is off[0] and 'nj-walk' in off[0]['k'] and off[-1]['x'] > off[0]['x'] + 10, s[:8]   # off to the right in its walking drawing
    assert gone and on and 2700 <= on[0]['t'] <= 6400, [(x['t'], x['k']) for x in s]   # away 3–6 s (30–60 s at its own pace)
    assert all(x['x'] >= mid - 4 for x in s if x['disp'] != 'none' and x['op'] > 0.05), (mid, [(x['t'], x['x'], x['op']) for x in s])   # never left of its spot: clear of the stone cat
    assert on[0]['x'] > mid + 10 and all(x['hidden'] for x in s if 'nj-home' not in x['k']), (mid, on[:3])   # back from the right; no button meanwhile
    assert 'nj-home' in r['last'] and r['back'], r   # sat there again, a finger reaches it
    assert r['again'] == ['njHai.nj-snub@home'], r['again']   # and free again: its own doing comes unasked (the only cat not held busy)

def test_ko1s_float_stays_when_ko1_walks(b):
    # B13 (spec §3.1): the float the kitten bats at hangs off the net as the island's own — drawn in the island, not in the kitten — and
    # stays hanging there as the kitten walks off; batting it at home (nj-bat) swings it (nj-swing), its meow away from home does not
    r = json.loads(ev(b, "(async () => { " + MOTION + T3 + """ let d0 = null; for (let d = 0; d < 12 && !d0; d++) for (const h of [8, 12, 16, 20]) { await T3.go('nekojima', h, d); if (T3.pose('ko1') === 'home') { d0 = [h, d]; break; } }
      YCAM.free = true; yCamTo(y(), NEKO.CAT_AT.ko1[0] - 600); await T3.wait(100);
      const fl = () => y().querySelector('.nj-land .nj-float'), R = (e) => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom].map(Math.round); };
      const f0 = fl(), inKitten = Boolean(T3.part('ko1').querySelector('.nj-float')), at0 = f0 && R(f0);
      yReplay(T3.part('ko1'), 'nj-bat', 1800); await T3.wait(60); const swung = Boolean(f0 && f0.classList.contains('nj-swing')); await T3.wait(1900);
      const r0 = Math.random; Math.random = () => 0.5; let began; try { began = NEKO.strollNow('ko1'); } finally { Math.random = r0; }
      await T3.wait(1200); const walking = T3.pose('ko1'), mid = fl() && R(fl());
      await T3.until(() => T3.pose('ko1') !== 'walk', 20000); yReplay(T3.part('ko1'), 'nj-meow', 1800); await T3.wait(60);
      return JSON.stringify({ d0, f0: Boolean(f0), inKitten, at0, swung, began, walking, mid, end: fl() && R(fl()), swungAway: Boolean(fl() && fl().classList.contains('nj-swing')), pose: T3.pose('ko1') }); })()"""))
    assert r['d0'] and r['f0'] and not r['inKitten'] and r['swung'], r   # the island's float, swung as it is batted at home
    assert r['began'] is True and r['walking'] == 'walk' and r['mid'] == r['at0'] and r['end'] == r['at0'], r   # still there as the kitten walks off
    assert r['pose'] in ('sit', 'curl') and not r['swungAway'], r   # its meow away from home swings nothing

def test_heads_facing_us_do_not_mirror(b):
    # C8 (spec §3.1): a head drawn facing us is never mirrored with its body — the calico kitten walking home to the right (its body
    # turned right) and sat at home turned left: its black ear and patch on our left all the way; ぶち at home turned right and at its spot
    # to sleep in turned left: its grey patch on our left both ways
    r = json.loads(ev(b, "(async () => { " + MOTION + T3 + SIDE + """ const find = async (id, want) => { for (let d = 0; d < 12; d++) for (const h of [8, 12, 16, 20]) { await T3.go('nekojima', h, d);
        const [x, yy] = NEKO.where(id); if (x === want[0] && yy === want[1]) return true; } return false; };
      const out = { ko2: [], ko3: [] }; out.ko2found = await find('ko2', NEKO.SPOTS.ko2[2]);
      const r0 = Math.random; Math.random = () => 0.01; let began; try { began = NEKO.strollNow('ko2'); } finally { Math.random = r0; } out.began = began;
      let on = true; const tick = () => { if (T3.pose('ko2') === 'walk') out.ko2.push([facing('ko2'), side('ko2', '#3a3230')]); if (on) requestAnimationFrame(tick); }; requestAnimationFrame(tick);
      await T3.wait(300); await T3.until(() => T3.pose('ko2') !== 'walk', 20000); on = false; out.ko2.push([facing('ko2'), side('ko2', '#3a3230'), T3.pose('ko2')]);
      for (const spot of [NEKO.SPOTS.ko3[0], NEKO.SPOTS.ko3[2]]) if (await find('ko3', spot)) out.ko3.push([facing('ko3'), side('ko3', '#9aa0aa'), T3.pose('ko3')]);
      return JSON.stringify(out); })()"""))
    assert r['ko2found'] and r['began'] is True and len(r['ko2']) > 20, r
    assert {f for f, *_ in r['ko2']} == {1, -1} and r['ko2'][-1][2] == 'home', r['ko2'][-3:]   # both ways: on its way home and sat there
    assert all(s is not None and s < -1 for _, s, *__ in r['ko2']), r['ko2']   # its black ear and patch on our left all the way
    assert {f for f, *_ in r['ko3']} == {1, -1} and all(s is not None and s < -1 for _, s, __ in r['ko3']), r['ko3']

# the thirteen one can stroke: 猫島's nine within reach and the town's four, by their use buttons ([place, id])
CATS13 = [['nekojima', c] for c in ('tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3')] + [['harbor', 'cat'], ['sento', 'cat'], ['kominkan', 'neko'], ['yudori', 'neko']]
NADE_ID = {'harbor': 'minato', 'sento': 'sento', 'kominkan': 'kominkan', 'yudori': 'yudori'}

def test_every_cat_can_be_tapped_by_a_finger(b):
    # B4 (spec §3.2): on a 390 × 844 and a 320 × 568 phone, at 8, 12, 16 and 20 o'clock, each of the thirteen with the camera over it: the
    # middle of its button is what a finger there touches (elementFromPoint: no tag, nobody, nothing over it — ゆかた屋's was under 花月's
    # way tag at every size and hour, .click() never knew); on 湯けむり通り every button so at all eight sizes (ruling R12: 酒屋's under 射的's,
    # 甘味処's under ゆかた屋's, at every size since 1.22.0); and on the 390 one at noon a finger's tap there (trusted, hit-tested as one)
    # opens each one's close-up
    probe = """(async () => { const out = {}; let at = ''; for (const h of [8, 12, 16, 20]) for (const [place, id] of %s) { if (at !== place + h) { NADE.close('route'); await T3.go(place, h); at = place + h; }
        const p = T3.aim(id); out[`${place}.${id}.${h}`] = p ? 'ok' : (() => { const b = T3.btn(id); if (!b) return 'no button'; const q = b.getBoundingClientRect(), e = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
          return e ? (e.closest('button, .npc, .yhero') || e).outerHTML.slice(0, 100) : 'off the screen'; })(); }
      return JSON.stringify(out); })()""" % json.dumps(CATS13)
    steps = [("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + T3 + " return 1; })()")]
    for w, h in ((390, 844), (320, 568)):
        steps += [("metrics", (w, h, True)), ("eval", probe)]
    yud = """(async () => { const out = {}; for (const h of [8, 12, 16, 20]) { NADE.close('route'); await T3.go('yudori', h); T3.y().querySelectorAll('.use-btn').forEach((b) => { const id = b.dataset.use;
      out[`${id}.${h}`] = T3.aim(id) ? 'ok' : (() => { const q = b.getBoundingClientRect(), e = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); const w = e && (e.closest('button') || e); return w ? (w.getAttribute('data-use') || w.getAttribute('data-to') || w.tagName) : 'off the screen'; })(); }); }
      return JSON.stringify(out); })()"""
    more = [(390, 844, True), (320, 568, True), (360, 640, True), (375, 667, True), (430, 932, True), (768, 1024, False), (1280, 800, False), (844, 390, True)]
    for w, h, m in more:
        steps += [("metrics", (w, h, m)), ("eval", yud)]
    steps.append(("metrics", (390, 844, True)))
    for place, cid in CATS13:
        want = NADE_ID.get(place, cid)
        steps += [("eval", "(async () => { NADE.close('route'); await T3.go('%s', 12); return 1; })()" % place), ("tap", "T3.aim('%s')" % cid),
                  ("eval", "(async () => { await T3.until(() => NADE.now() && NADE.now().id === '%s', 4000); const n = (NADE.now() || {}).id || null; NADE.close('route'); return n; })()" % want)]
    out = b.run(steps, timeout=120)
    for (w, h), x in zip(((390, 844), (320, 568)), out[1:3]):
        bad = {k: v for k, v in json.loads(x).items() if v != 'ok'}
        assert bad == {}, (w, h, bad)
    for (w, h, _), x in zip(more, out[3:3 + len(more)]):
        bad = {k: v for k, v in json.loads(x).items() if v != 'ok'}
        assert len(json.loads(x)) >= 4 * 7 and bad == {}, ('yudori', w, h, bad)   # every button there takes its own tap: 花月's tag clear of the cat and of 花月's front, no shop over another's
    opened = out[3 + len(more) + 1::2]
    assert opened == [NADE_ID.get(p, c) for p, c in CATS13], list(zip(CATS13, opened))

def test_the_hero_stands_beside_the_town_cats(b):
    # B5 (spec §3.2): the harbour's, 月の湯's, 公民館's and ゆかた屋's cat tapped by a finger at 390 × 844 — the hero goes over beside it as on
    # 猫島 (beside()), not onto it: there (before its close-up opens) what is drawn of him covers at most a tenth of the cat's button, and he
    # is within 90 px of it; so its greeting and its answer are seen
    steps = [("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", "(async () => { " + FRESH + T3 + " return 1; })()")]
    town = [c for c in CATS13 if c[0] != 'nekojima']
    for place, cid in town:
        steps += [("eval", "(async () => { NADE.close('route'); await T3.go('%s', 12); return 1; })()" % place), ("tap", "T3.aim('%s')" % cid),
                  ("eval", """(async () => { const t = PLACE_USE['%s'].find((q) => q.id === '%s'); await T3.until(() => Math.abs(yh.X - t.go[0]) < 1 && Math.abs(yh.Y - t.go[1]) < 1, 3000); await T3.wait(150);
                    const c = T3.btn('%s').getBoundingClientRect(), f = T3.fig(), o = Math.max(0, Math.min(c.right, f[2]) - Math.max(c.left, f[0])) * Math.max(0, Math.min(c.bottom, f[3]) - Math.max(c.top, f[1]));
                    const r = { at: [yh.X, yh.Y], go: t.go, cover: Math.round(o / (c.width * c.height) * 100) / 100, apart: Math.round(Math.abs((f[0] + f[2]) / 2 - (c.left + c.right) / 2)), open: Boolean(document.querySelector('.nade-card')) };
                    await T3.until(() => document.querySelector('.nade-card'), 3000); r.opened = Boolean(document.querySelector('.nade-card')); NADE.close('route'); return JSON.stringify(r); })()""" % (place, cid, cid))]
    out = [json.loads(x) for x in b.run(steps, timeout=60)[2::2]]
    for (place, _), x in zip(town, out):
        assert x['at'] == x['go'] and not x['open'] and x['opened'], (place, x)   # there before its close-up opens, then it opens
        assert x['cover'] <= 0.1 and x['apart'] <= 90, (place, x)   # beside it, not on it

def test_each_cat_has_its_own_look_in_the_scene(b):
    # spec §3.1, §3.2 (嚕貓 v2's table): drawn in the scene and seen at 390 × 844 (each at least 3 px across both ways) — だいきち's hook tail
    # hung off the crates, its bent tip itself (nj-hook), and the さくら耳 cut in its own right ear (nj-notch: the cut itself, the left as we
    # see it; fix round 1: at least 3.8 px deep, it was 2.5 and hardly seen), ミケ's pom-pom bobtail (nj-bob), ぎん's cut in its own left ear
    # (the right as we see it, as deep); しお's blue-and-white sailor neckerchief, ゆず asleep on a folded towel on the bench (lying on it),
    # its cheeks rosy and rosier stroked, the cheeks and the towel's edge dimmed by night as the rest of 月の湯 (fix round 1: they glared),
    # ちゃちゃ white with ginger patches (茶白: not ゆず's ginger), its red collar and gold bell, the lost-cat poster's face the same; なつ's obi
    # bow. And the sides as we see them, which its close-up keeps (C8): ミケ's black ear over its black patch on the right, あずき's on the
    # left, おもち's blue eye on the left, ぶち's grey patch on the left, しお's grey ear on the right
    r = json.loads(ev(b, "(async () => { " + FRESH + T3 + SIDE + """ const R = (e) => { if (!e) return null; const q = e.getBoundingClientRect(); return [Math.round(q.width * 10) / 10, Math.round(q.height * 10) / 10]; };
      const fill = (root, c) => [...root.querySelectorAll('*')].filter((e) => (e.getAttribute('style') || '').includes('--c:' + c) || e.getAttribute('fill') === c);
      const out = {}; await T3.go('nekojima', 12); const p = (id) => T3.part(id);
      out.hook = R(p('tora').querySelector('.nj-hook')); out.notchTora = p('tora').querySelectorAll('.nj-notch').length; out.bob = R(p('mike').querySelector('.nj-bob')); out.notchHai = p('hai').querySelectorAll('.nj-notch').length;
      out.notchToraR = R(p('tora').querySelector('.nj-notch')); out.notchHaiR = R(p('hai').querySelector('.nj-notch'));
      out.sides = { toraNotch: rel('tora', '.nj-notch'), haiNotch: rel('hai', '.nj-notch'), mike: side('mike', '#3a3230'), shiro: side('shiro', '#5aa0d8'), ko2: side('ko2', '#3a3230'), ko3: side('ko3', '#9aa0aa') };
      await T3.go('harbor', 12); const hc = T3.y().querySelector('[data-fx="hcat"]'), hd = hc.querySelector('.hchead').getBoundingClientRect();
      out.scarf = R(hc.querySelector('.hcscarf')); out.sides.shio = (() => { const es = fill(hc.querySelector('.hchead'), '#a0a6b0'); const xs = es.map((e) => { const q = e.getBoundingClientRect(); return (q.left + q.right) / 2; }); return xs.length ? xs.reduce((a, v) => a + v, 0) / xs.length - (hd.left + hd.right) / 2 : null; })();
      await T3.go('sento', 12); const sc = T3.y().querySelector('[data-fx="scat"]'), tw = sc.querySelector('.stowel'), body = sc.querySelector('.fx-breathe path');
      out.towel = R(tw); out.onTowel = tw && body ? Math.round(body.getBoundingClientRect().bottom - tw.getBoundingClientRect().top) : null;
      const cheek = () => sc.querySelector('.blush ellipse'), edge = () => tw.querySelector('[fill="none"]'), paint = () => ({ blush: getComputedStyle(cheek()).fill, op: +getComputedStyle(cheek()).fillOpacity, edge: edge() ? getComputedStyle(edge()).stroke : null });
      out.yuzuDay = paint(); sc.classList.add('purr'); await T3.wait(700); out.yuzuPurr = paint(); sc.classList.remove('purr');
      await T3.go('sento', 21, 0, 'night'); const sc2 = T3.y().querySelector('[data-fx="scat"]'); out.yuzuNight = { blush: getComputedStyle(sc2.querySelector('.blush ellipse')).fill, edge: (() => { const e = sc2.querySelector('.stowel [fill="none"]'); return e ? getComputedStyle(e).stroke : null; })() };
      await T3.go('kominkan', 12); const kc = T3.y().querySelector('[data-fx="kcat"]'), board = T3.y().querySelector('[data-fx="keiji"]');
      out.chashiro = { white: fill(kc, '#fbf8f2').length, ginger: fill(kc, '#e6a65a').length, collar: R(kc.querySelector('.kccollar')), bell: R(kc.querySelector('.kcbell')) };
      const poster = [...board.querySelectorAll('text')].find((t) => t.textContent === 'さがしています').parentNode; out.poster = { white: fill(poster, '#fbf8f2').length, ginger: fill(poster, '#e6a65a').length, bell: fill(poster, '#f0c43c').length };
      await T3.go('yudori', 12); out.bow = R(T3.y().querySelector('[data-fx="neko"] .yd-bow'));
      return JSON.stringify(out); })()""", pre=[("metrics", (390, 844, True))]))
    seen = lambda wh: wh is not None and wh[0] >= 3 and wh[1] >= 3   # a shape (its box: what is filled, a line's stroke not counted)
    line = lambda wh: wh is not None and max(wh) >= 8   # a line drawn (the collar's band): long enough to see
    for k in ('hook', 'bob', 'scarf', 'towel', 'bow', 'notchToraR', 'notchHaiR'):
        assert seen(r[k]), (k, r[k], r)   # there, and seen on a phone
    assert r['notchTora'] == 1 and r['notchHai'] == 1 and r['notchToraR'][1] >= 3.8 and r['notchHaiR'][1] >= 3.8, r   # the cut about 4 px deep
    d, pu, n = r['yuzuDay'], r['yuzuPurr'], r['yuzuNight']
    assert 0.45 <= d['op'] <= 0.65 and pu['op'] >= 0.85, (d, pu)   # rosy at rest, rosier stroked (so the purr's blush shows)
    assert d['edge'] and n['edge'] and n['blush'] != d['blush'] and n['edge'] != d['edge'], (d, n)   # by night dimmed as the rest
    assert r['onTowel'] is not None and abs(r['onTowel']) <= 1.5, r   # lying on it, not in front of it
    k = r['chashiro']
    assert k['white'] >= 2 and k['ginger'] >= 2 and line(k['collar']) and seen(k['bell']), k   # 茶白, its collar and bell
    assert r['poster']['white'] >= 1 and r['poster']['ginger'] >= 1 and r['poster']['bell'] >= 1, r['poster']
    s = r['sides']
    assert s['toraNotch'] is not None and s['toraNotch'] < -1 and s['haiNotch'] is not None and s['haiNotch'] > 1, s   # the cut in だいきち's own right ear (our left), in ぎん's own left (our right)
    assert all(s[k] is not None for k in ('mike', 'ko2', 'shiro', 'ko3', 'shio')), s
    assert s['mike'] > 1 and s['ko2'] < -1 and s['shiro'] < -1 and s['ko3'] < -1 and s['shio'] > 1, s

def test_the_town_sleepers_never_meow(b):
    # ruling 2 (B1): ゆず on 月の湯's bench and なつ on ゆかた屋's step sleep in their scenes — tapped (and as they answer a close-up's
    # goodbye: NADE plays their PLACE_USE's sound) a purr at most, never a meow, and the word over them no meow either
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const out = {};
      for (const [place, id] of [['sento', 'cat'], ['yudori', 'neko']]) { const t = PLACE_USE[place].find((q) => q.id === id); out[place] = { snd: useSound(place, t), say: t.say }; }
      return JSON.stringify(out); })()"""))
    for place, x in r.items():
        assert x['snd'] == ['purr'] and not any(k in x['say'] for k in ('ニャ', 'ミャ', 'ミィ')), (place, x)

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
