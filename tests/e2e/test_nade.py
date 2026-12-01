"""2026-12-02 (docs/superpowers/specs/2026-12-02-nade-cats-design.md §3, §5, §6): 嚕貓 — a cat you can reach, tapped, walks the hero
over, greets him in the scene and opens a close-up of its own (NADE): its kind as the title, the stage (the hero's head and shoulders at
the back, the cat lying in front by the place's own backdrop), the hero's line in a bubble, 中文 and 「またね」. 「またね」 (or Escape)
says goodbye and the cat answers in the scene; a route change shuts it at once and silently. Thirteen cats open it (猫島's nine within
reach and the town's four); the roof cat and the awning cat do not. It fits every screen, holds when the yard is drawn anew behind it,
and is drawn still when motion is reduced. Its lines are the hero's, voiced, and checked."""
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
        const runs = [].concat(['sway', 'thump', 'up'].map((v) => [['tail', v]]), ['rest', 'knead', 'swat', 'clamp'].map((v) => [['paws', v]]),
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
