"""2026-12-02 (docs/superpowers/specs/2026-12-02-nade-cats-design.md §3, §5, §6): 嚕貓 — a cat you can reach, tapped, walks the hero
over, greets him in the scene and opens a close-up of its own (NADE): its kind as the title, the stage (the hero's head and shoulders at
the back, the cat lying in front by the place's own backdrop), the hero's line in a bubble, 中文 and 「またね」. 「またね」 (or Escape)
says goodbye and the cat answers in the scene; a route change shuts it at once and silently. Thirteen cats open it (猫島's nine within
reach and the town's four); the roof cat and the awning cat do not. It fits every screen, holds when the yard is drawn anew behind it,
and is drawn still when motion is reduced. Its lines are the hero's, voiced, and checked.
Petted (§3.4–3.7, Task 2): strokes raise each cat's mood by its character and it answers past each mark; the back with the fur counts
more; the belly by character (the trap, loved, a swat, a kitten's play); the tail; walking off; a kitten's pounce; a sleeper woken; part
names; a stroke slid off the stage or cancelled; no sound; five rounds leaving nothing running; never over the eating or a talk; the
parts touched where they are drawn."""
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
    # sideways (844×390) scrolls inside the card to reach 「またね」
    sizes = [(360, 640, True), (390, 844, True), (430, 932, True), (320, 568, True), (375, 667, True), (375, 553, True), (768, 1024, False), (1280, 800, False)]
    # as it opens (the sleeper: its bubble empty), then with the longest line in the bubble and its Chinese shown under it
    measure = """(async () => { const out = [], text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
      for (const worst of [false, true]) {
        if (worst) { NADE.run('say', 'tail'); const z = document.querySelector('.nade-zh-btn'); if (z.getAttribute('aria-pressed') !== 'true') z.click(); toast('布告欄上在找的貓……就坐在布告欄底下嘛！', 4000); }
        else { NADE.close('route'); NADE.open(document.querySelector('#view .yard'), 'tora'); }
        await new Promise((q) => setTimeout(q, 300));
        const R = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
        out.push({ worst, vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, said: text(document.querySelector('.nade-say')), zh: text(document.querySelector('.nade-zh')),
          title: R('.nade-title'), stage: R('.nade-stage'), bubble: R('.nade-bubble'), foot: R('.nade-foot'), ok: R('.nade-ok'), toast: worst ? R('#toast') : null }); }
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
            if x['toast']: assert x['toast'][3] <= x['foot'][1] or x['toast'][1] >= x['foot'][3], (w, h, 'a toast over 「またね」', x)   # a greeting's toast kept clear of the buttons
            sw = x['stage'][2] - x['stage'][0]
            if (w, h) == (360, 640): assert sw >= 300, (w, h, sw)
            assert sw <= 430, (w, h, sw)   # stops growing on a tablet, a laptop
    land = json.loads(out[-1])
    l, t, rr, bb = land['ok']
    assert land['sw'] <= land['vw'] and l >= 0 and t >= 0 and rr <= land['vw'] and bb <= land['vh'], land   # 「またね」 reached inside the card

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
