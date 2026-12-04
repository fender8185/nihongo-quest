"""2026-12-02 (docs/superpowers/specs/2026-12-02-nade-cats-design.md; v2 the same day, docs/superpowers/specs/2026-12-02-nade-v2-review-
fixes-design.md §1): 嚕貓 — one of the thirteen cats you can reach, tapped, walks the hero over and its close-up (NADE) opens as he gets
there: no greeting, no toast, no line. The card is the cat alone (NADE_ART's front-facing loaf, by its place's backdrop), titled by its name
with its kind under it (ruby), five hearts for its mood's marks, 中文 and 「またね」; nothing on it said aloud — the cat's sounds and doings
are pops over the stage (their Chinese with 中文 on, beside its head, never over its face nor each other) and a part's name where it is
first touched. 「またね」 (or Escape) shuts it at once and the cat answers in the scene with the doing of its pose there; a route change shuts
it silently. It fits every size (a phone held sideways: a column beside the stage), holds when the yard is drawn anew behind it, is drawn
still when motion is reduced, and matches each cat's scene drawing side for side.
Petted (today's engine until its rework): strokes raise each cat's mood by its character and it answers past each mark; the back with the
fur counts more; the belly by character (the trap, loved, a swat, a kitten's play); the tail; walking off; a kitten's pounce; a sleeper
woken; part names; a stroke slid off the stage or cancelled; no sound; five rounds leaving nothing running; never over the eating or a talk;
the parts touched where they are drawn.
猫島's cats about (§4, Task 3 of the first round): the six on the ground at spots of their own by the hour's band; a stroll with its layer
and button going along; one tapped on its way stops; a kitten's sibling following; all still at home on a tour and with motion reduced; their
own doings now and then; nothing left running once the island is left; and the review's fixes to the cats in the scenes (§3)."""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8822
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=90)[-1]

# the page's helpers (as test_cruise_places.py's): motion reduced so walks are over at once; to a place at an hour of the world (h) in
# the light of day or night; the close-up's card and its title (readings left out), a use button tapped
KIT = """const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? { matches: true } : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place, h = 10, light = 'day') => { state.settings.theme = light; TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; sceneTick(); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
  const until = async (f, ms = 20000) => { const t0 = Date.now(); while (!f() && Date.now() - t0 < ms) await wait(50); return f(); };
  const text = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
  const plain = (s) => s.replace(/\\{([^|}]+)\\|[^}]+\\}/g, '$1');
  const card = () => document.querySelector('.nade-card'), title = () => text(document.querySelector('.nade-title'));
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
PARTS = ['nade-head', 'nade-ears', 'nade-eyes', 'nade-mouth', 'nade-whiskers', 'nade-blush', 'nade-tail-b', 'nade-tail-f', 'nade-paws', 'nade-body']   # spec §1.3: each moving part a group of its own (the tail's two places: behind the body, round its front)

def test_tapping_a_cat_on_the_island_opens_its_close_up(b):
    # spec §1.1–1.3: the tabby asleep on the crates tapped — the hero goes over and its close-up opens: its name and kind (だいきち, キジトラ),
    # the stage drawn — the cat alone, each moving part a group of its own — asleep (its eyes shut, 「すやすや」 up till it wakes), 「またね」
    # in focus, no hero and nothing said; the calico tapped next replaces it (ミケ, 三毛猫), its eyes open
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const spoken = [], realS = speakAs; speakAs = (who, ja, cry) => { spoken.push([who, ja]); return realS(who, ja, cry); };
      await go('nekojima', 12); const btn = tap('tora'); const opened = await until(() => card(), 3000);
      const t = { btn, opened: Boolean(opened), title: title(), svg: Boolean(document.querySelector('.nade-stage svg')), hero: document.querySelectorAll('.nade-scene :is(.nade-hero, .nade-bubble, .nade-hand)').length,
        focus: Boolean(document.activeElement && document.activeElement.classList.contains('nade-ok')), now: NADE.now(), stay: [...document.querySelectorAll('.nade-pop.nade-stay')].map((e) => e.dataset.pop),
        dialog: card() && [card().getAttribute('role'), card().getAttribute('aria-label')], parts: """ + json.dumps(PARTS) + """.map((c) => document.querySelectorAll('.nade-stage svg .' + c).length) };
      tap('mike'); await until(() => card() && title().includes('三毛猫'), 3000);
      const m = { title: title(), cards: document.querySelectorAll('.nade-card').length, now: NADE.now() };
      NADE.close('route'); speakAs = realS; return JSON.stringify({ t, m, spoken, errs }); })()"""))
    t, m = r['t'], r['m']
    assert t['btn'] and t['opened'] and 'だいきち' in t['title'] and 'キジトラ' in t['title'] and t['svg'] and t['hero'] == 0, t
    assert t['stay'] == ['suya'] and t['focus'] and t['dialog'] == ['dialog', '摸貓'], t
    assert t['parts'] == [1] * len(PARTS), dict(zip(PARTS, t['parts']))   # each moving part one group
    n = t['now']
    assert n['id'] == 'tora' and n['pose'] == 'loaf' and n['eyes'] == 'shut' and n['leaving'] is False and n['purr'] == 0, n
    assert 'ミケ' in m['title'] and '三毛猫' in m['title'] and m['cards'] == 1 and m['now']['id'] == 'mike' and m['now']['eyes'] == 'open', m
    assert r['spoken'] == [] and r['errs'] == [], r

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

# ======== 嚕貓 v2's card (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §1.1–1.3, §1.6, §2; Task 4) ========
NAMES = {'tora': 'だいきち', 'mike': 'ミケ', 'kuro': 'クロ', 'shiro': 'おもち', 'chatora': 'みかん', 'hai': 'ぎん', 'ko1': 'こてつ', 'ko2': 'あずき', 'ko3': 'ぶち',
         'minato': 'しお', 'sento': 'ゆず', 'kominkan': 'ちゃちゃ', 'yudori': 'なつ'}
plain_py = lambda s: re.sub(r'\{([^|}]+)\|[^}]+\}', r'\1', s)
# where a finger would touch something of the page (its middle, if elementFromPoint finds it there; else null): the cdp 'tap' step's point
MID = """window.mid = (sel) => { const e = typeof sel === 'string' ? document.querySelector(sel) : sel; if (!e) return null; const r = e.getBoundingClientRect(), x = r.left + r.width / 2, yy = r.top + r.height / 2, h = document.elementFromPoint(x, yy); return h && e.contains(h) ? [x, yy] : null; };"""

def test_the_card_has_no_hero_and_titles_the_cat_by_name(b):
    # spec §1.1, §1.2 (C1, C2, C9, C11): each of the thirteen opens a card with no hero in it (no bust, bubble, line, face nor hand) titled by
    # its name (TOWN.NADE.name, ≈19 px, bold) with its kind under it (≥14 px; ruby over its kanji: 三毛猫 with みけねこ over it, ちゃちゃ's 茶白
    # with ちゃしろ); with 中文 tapped on, the name's and the kind's Chinese too (「大吉・虎斑貓」), not before; nothing on it said aloud
    setup = "(async () => { " + FRESH + MID + """ window.__errs = []; window.addEventListener('error', (e) => window.__errs.push(String(e.message)));
      window.__spoken = []; const realS = speakAs; speakAs = (who, ja, cry) => { window.__spoken.push([who, ja]); return realS(who, ja, cry); };
      window.__shown = (e) => Boolean(e) && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0; await go('nekojima', 12); return 1; })()"""
    look = """(async () => { const id = '%s'; NADE.close('route'); NADE.open(document.querySelector('#view .yard'), id); await new Promise((q) => setTimeout(q, 60));
      const t = (e) => { if (!e) return ''; const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
      const nm = document.querySelector('.nade-name'), kd = document.querySelector('.nade-kind'), ja = kd && kd.querySelector('[lang="ja"]');
      return JSON.stringify({ name: t(nm), size: nm && parseFloat(getComputedStyle(nm).fontSize), weight: nm && +getComputedStyle(nm).fontWeight, kind: t(ja), kindSize: ja && parseFloat(getComputedStyle(ja).fontSize),
        rubies: ja ? [...ja.querySelectorAll('ruby')].map((q) => [q.firstChild.textContent, (q.querySelector('rt') || {}).textContent]) : null, zhOff: window.__shown(document.querySelector('.nade-tzh')),
        hero: document.querySelectorAll('.nade-scene :is(.nade-hero, .nade-bubble, .nade-say, .nade-hand, .nade-face, .es-brow)').length }); })()"""
    zh = """(async () => { await new Promise((q) => setTimeout(q, 40)); const z = document.querySelector('.nade-tzh'), t = (e) => { const q = e.cloneNode(true); q.querySelectorAll('rt').forEach((r) => r.remove()); return q.textContent.trim(); };
      return JSON.stringify(window.__shown(z) ? t(z) : null); })()"""
    steps = [("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", setup)]
    for cid in NAMES:
        steps += [("eval", look % cid), ("tap", "mid('.nade-zh-btn')"), ("eval", zh)]
    steps.append(("eval", """JSON.stringify({ name: TOWN.NADE.name, kind: Object.fromEntries(Object.entries(NADE.CATS).map(([k, c]) => [k, TOWN.NADE.kind[c.kind]])), ids: Object.keys(NADE.CATS), spoken: window.__spoken, errs: window.__errs })"""))
    res = b.run(steps, timeout=120)
    r = json.loads(res[-1])
    assert sorted(r['ids']) == sorted(NAMES) and r['errs'] == [] and r['spoken'] == [], {k: r[k] for k in ('ids', 'errs', 'spoken')}
    o = {}
    for i, k in enumerate(NAMES):
        x = json.loads(res[1 + 2 * i]); x['zhOn'] = json.loads(res[2 + 2 * i]); o[k] = x
        nm, kd = r['name'][k], r['kind'][k]
        assert x['name'] == NAMES[k] == nm[0] and 18 <= x['size'] <= 20 and x['weight'] >= 700, (k, x)
        assert x['kind'] == plain_py(kd[0]) and x['kindSize'] >= 14, (k, x)
        assert x['rubies'] == [list(m) for m in re.findall(r'\{([^|}]+)\|([^|}]+)', kd[0])], (k, x['rubies'], kd)
        assert x['hero'] == 0 and not x['zhOff'] and x['zhOn'] == nm[1] + '・' + kd[1], (k, x)
    assert o['tora']['zhOn'] == '大吉・虎斑貓' and o['mike']['rubies'] == [['三毛猫', 'みけねこ']] and o['kominkan']['rubies'] == [['茶白', 'ちゃしろ']], o

def test_the_card_fits_every_size_with_everything_visible(b):
    # spec §1.2 (C12, C22; Review focus 4): at the eight sizes the title, the whole stage, the 中文 pill, the five hearts and 「またね」 are on
    # the screen from the start, nothing scrolls (the page sideways, the card at all), and 「またね」 is at least 44 px tall; upright the
    # foot is one row (at 320 too) under the stage; on a phone held sideways (844 × 390) the stage is on the left and the title, hearts,
    # 中文 and またね in a column to its right. The worst case: しお (its name and kind the longest with their Chinese), 中文 tapped on
    sizes = [(320, 568, True), (360, 640, True), (375, 667, True), (390, 844, True), (430, 932, True), (768, 1024, False), (1280, 800, False), (844, 390, True)]
    measure = """(async () => { const R = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map((v) => Math.round(v * 10) / 10); };
      const c = document.querySelector('.nade-card'); return JSON.stringify({ vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, pressed: document.querySelector('.nade-zh-btn').getAttribute('aria-pressed'),
        title: R('.nade-title'), stage: R('.nade-stage'), svg: R('.nade-stage svg'), zh: R('.nade-zh-btn'), hearts: R('.nade-hearts'), ok: R('.nade-ok'), tzh: R('.nade-tzh'), scroll: [c.scrollHeight - c.clientHeight, c.scrollWidth - c.clientWidth] }); })()"""
    opened = "(async () => { NADE.close('route'); NADE.open(document.querySelector('#view .yard'), 'minato'); await new Promise((q) => setTimeout(q, 200)); return 1; })()"
    steps = [("nav", URL), ("wait", READY), ("eval", "(async () => { " + FRESH + MID + " await go('harbor', 12); return 1; })()")]
    for w, h, mobile in sizes:
        steps += [("metrics", (w, h, mobile)), ("eval", opened), ("eval", measure), ("tap", "mid('.nade-zh-btn')"), ("eval", "new Promise((q) => setTimeout(() => q(1), 80))"), ("eval", measure)]
    out = b.run(steps, timeout=120)
    inside = lambda x, k: x[k] and x[k][0] >= -0.5 and x[k][1] >= -0.5 and x[k][2] <= x['vw'] + 0.5 and x[k][3] <= x['vh'] + 0.5
    for i, (w, h, _) in enumerate(sizes):
        first, on = json.loads(out[2 + 4 * i]), json.loads(out[4 + 4 * i])
        assert on['pressed'] == 'true', (w, h, 'the 中文 pill took no tap', on)
        for x in (first, on):
            assert x['vw'] == w and x['sw'] <= w and max(x['scroll']) <= 1, (w, h, x)   # nothing scrolls
            for k in ('title', 'stage', 'zh', 'hearts', 'ok'):
                assert inside(x, k), (w, h, k, x)   # on the screen from the start
            assert x['ok'][3] - x['ok'][1] >= 44 and x['zh'][3] - x['zh'][1] >= 40, (w, h, x)   # 「またね」 ≥ 44 px tall
            sw_, sh_ = x['svg'][2] - x['svg'][0], x['svg'][3] - x['svg'][1]
            assert abs(sh_ / sw_ - 440 / 360) < 0.02 and abs(x['stage'][2] - x['stage'][0] - sw_) <= 1, (w, h, x)   # the whole stage, 360 × 440
            if (w, h) == (844, 390):
                assert all(x[k][0] >= x['stage'][2] - 0.5 for k in ('title', 'zh', 'hearts', 'ok')), (w, h, 'a column to its right', x)
            else:
                mids = [(x[k][1] + x[k][3]) / 2 for k in ('zh', 'hearts', 'ok')]
                assert max(mids) - min(mids) <= 6 and min(x[k][1] for k in ('zh', 'hearts', 'ok')) >= x['stage'][3] - 0.5 and x['title'][3] <= x['stage'][1] + 0.5, (w, h, 'one row under the stage', x)
        assert inside(on, 'tzh'), (w, h, 'its Chinese seen', on)
        if (w, h) == (360, 640): assert first['stage'][2] - first['stage'][0] >= 300, first
        assert first['stage'][2] - first['stage'][0] <= 430, (w, h, first)   # stops growing on a tablet, a laptop

def test_hearts_follow_the_mood_marks(b):
    # spec §1.5: five hearts at the card's foot, one for each mark reached — 30, 50, 70, 85 and its roll (95 for the black cat, 60 for
    # みかん; both sat awake at 20:00) — each kept till the mood falls 5 under its mark, as the marks' own answers (its mood held: no falling
    # meanwhile; set at once, its marks not waiting on each other)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ await go('nekojima', 20); const H = () => document.querySelector('.nade-hearts'), out = {};
      for (const [id, steps] of [['kuro', [20, 32, 52, 72, 86, 96, 92, 89, 81, 79, 66, 64, 46, 44, 26, 24]], ['chatora', [30, 58, 61, 72, 86, 56, 54]]]) {
        NADE.close('route'); NADE.open(y(), id); await until(() => card(), 2000); NADE.setPace(1000); const at0 = [H().querySelectorAll('.nade-hrt.on').length, H().querySelectorAll('.nade-hrt').length];
        out[id] = { at0, steps: steps.map((v) => { NADE.run('mood', v); return [v, H().querySelectorAll('.nade-hrt.on').length, H().getAttribute('aria-label'), (NADE.now() || {}).hearts]; }) }; }
      NADE.close('route'); NADE.setPace(1); return JSON.stringify(out); })()"""))
    want = {'kuro': [0, 1, 2, 3, 4, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0], 'chatora': [1, 2, 3, 4, 5, 3, 2]}
    for k, x in r.items():
        assert x['at0'] == [0, 5], (k, x)   # five, none filled as it opens
        assert [s[1] for s in x['steps']] == want[k], (k, x['steps'])
        assert all(s[2] == f'心情 {s[1]}/5' and s[3] == s[1] for s in x['steps']), (k, x['steps'])

def test_pops_and_labels_show_chinese_only_with_zhongwen(b):
    # spec §1.2, §1.6 (C19, C21): every pop of §1.6 (TOWN.NADE.pop) rises as fixed-size HTML over the stage — its Japanese ≈20 px bold, its
    # Chinese ≈12 px under it only with 中文 on — and a part's name (TOWN.NADE.part, ≈13 px, ruby) at the touch point, its Chinese the same
    # (where they go: the two tests after this)
    one = """(async () => { const out = { pops: {}, labels: {} }, sz = (e) => e ? [parseFloat(getComputedStyle(e).fontSize), +getComputedStyle(e).fontWeight, getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0] : null;
      for (const k of Object.keys(TOWN.NADE.pop)) { const el = NADE.run('pop', k, [250, 140]); if (!el) { out.pops[k] = null; continue; }
        const ja = el.querySelector('[lang="ja"]'), zh = el.querySelector('.nade-pop-zh'); out.pops[k] = { ja: ja && ja.textContent, zh: zh && zh.textContent, jaSz: sz(ja), zhSz: sz(zh) }; el.remove(); }
      for (const k of Object.keys(TOWN.NADE.part)) { const el = NADE.run('label', k, [180, 300]); if (!el) { out.labels[k] = null; continue; }
        const ja = el.querySelector('[lang="ja"]'), zh = el.querySelector('.nade-label-zh'), q = ja && ja.cloneNode(true); if (q) q.querySelectorAll('rt').forEach((e) => e.remove());
        out.labels[k] = { ja: q && q.textContent, rt: ja && [...ja.querySelectorAll('rt')].map((e) => e.textContent), zh: zh && zh.textContent, jaSz: sz(ja), zhSz: sz(zh) }; el.remove(); }
      return JSON.stringify(out); })()"""
    open_ = "(async () => { " + FRESH + MID + """ await go('nekojima', 16); NADE.close('route'); NADE.open(y(), 'kuro'); await until(() => card(), 2000); NADE.setPace(1000); return JSON.stringify([TOWN.NADE.pop, TOWN.NADE.part]); })()"""
    out = b.run([("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", open_), ("eval", one), ("tap", "mid('.nade-zh-btn')"), ("eval", one)], timeout=90)
    (pops, parts), off, on = json.loads(out[0]), json.loads(out[1]), json.loads(out[2])
    assert sorted(off['pops']) == sorted(pops) and sorted(off['labels']) == sorted(parts), off
    for k, (ja, zh) in pops.items():
        a, z = off['pops'][k], on['pops'][k]
        assert a and z and a['ja'] == z['ja'] == ja and a['zh'] == z['zh'] == zh, (k, a, z)
        assert 19 <= a['jaSz'][0] <= 21 and a['jaSz'][1] >= 700 and a['jaSz'][2], (k, a)   # ≈20 px, bold
        assert not a['zhSz'][2] and z['zhSz'][2] and 11.5 <= z['zhSz'][0] <= 12.5, (k, a, z)   # its Chinese only with 中文 on, ≈12 px
    for k, (ja, zh) in parts.items():
        a, z = off['labels'][k], on['labels'][k]
        assert a and z and a['ja'] == z['ja'] == plain_py(ja) and a['zh'] == z['zh'] == zh, (k, a, z)
        assert a['rt'] == re.findall(r'\{[^|}]+\|([^|}]+)', ja), (k, a)   # {鼻|はな}: its reading over it
        assert 12.5 <= a['jaSz'][0] <= 13.5 and a['jaSz'][2] and not a['zhSz'][2] and z['zhSz'][2], (k, a, z)

# the twelve sent at once (their causes about the cat) and what each pop covers on the screen
CROWD = """const crowd = async (id, pose) => { const keys = ['goro', 'uttori', 'fumi', 'suri', 'kunkun', 'piku', 'puni', 'kapu', 'patan', 'nya', 'koten', 'chirin'],
      at = [[300, 200], [100, 120], [140, 410], [300, 200], [180, 250], [110, 140], [90, 330], [200, 300], [320, 400], [270, 90], [180, 160], [180, 330]];
    NADE.close('route'); NADE.open(document.querySelector('#view .yard'), id); await new Promise((q) => setTimeout(q, 60)); NADE.setPace(1000); NADE.run('pose', pose);   // (みかん opens on its back at noon: in the loaf too)
    document.querySelectorAll('.nade-pop').forEach((e) => e.remove());   // a sleeper's すやすや off: twelve of our own
    const R = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, first = NADE.run('pop', keys[0], at[0]), firstR = first && R(first);
    keys.slice(1).forEach((k, i) => NADE.run('pop', k, at[i + 1])); await new Promise((q) => setTimeout(q, 30));
    return { head: NADE.run('headBoxes'), face: NADE.run('faceBox'), mid: (() => { const h = NADE_ART.head(id, NADE.now()); const m = document.querySelector('.nade-stage svg').getScreenCTM(); return m.a * h[0] + m.e; })(),
      stage: R(document.querySelector('.nade-stage')), first: firstR, pops: [...document.querySelectorAll('.nade-pops .nade-pop')].map(R) }; };"""

def test_pops_find_clear_space_off_the_head(b):
    # spec §1.2 (C20, D3; Task 4's review, R14): twelve pops sent at once on each of the thirteen, sitting and on its back (its head turned) —
    # none over its head as drawn (its outline, its face, its ears as they are, an アホ毛) nor over another, all inside the stage, none down
    # by its paws; on every cat in either pose at least three find room; the first (its cause on the right) in the sky over the right ear
    r = json.loads(ev(b, "(async () => { " + FRESH + CROWD + """ await go('nekojima', 12); const out = {};
      for (const id of Object.keys(NADE.CATS)) for (const pose of ['loaf', 'belly']) out[id + ' ' + pose] = await crowd(id, pose);
      NADE.close('route'); NADE.setPace(1); return JSON.stringify(out); })()""", pre=[("metrics", (390, 844, True))]))
    meet = lambda p, q: p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
    assert len(r) == 26, r.keys()
    for k, x in r.items():
        ps, st, head = x['pops'], x['stage'], x['head']
        top, foot = min(q[1] for q in head), max(q[3] for q in head)
        assert len(ps) >= 3, (k, 'room for at least three', len(ps))
        for i, p in enumerate(ps):
            assert not any(meet(p, q) for q in head + [x['face']]), (k, 'over the head', p, head)
            assert p[0] >= st[0] - 0.5 and p[2] <= st[2] + 0.5 and p[1] >= st[1] - 0.5 and p[3] <= st[3] + 0.5, (k, 'off the stage', p, st)
            assert (p[1] + p[3]) / 2 <= foot, (k, 'beside or over the head, not down by its paws', p, foot)
            for q in ps[i + 1:]:
                assert not meet(p, q), (k, 'two over each other', p, q)
        f = x['first']
        assert f and f[3] <= top + 0.5 and (f[0] + f[2]) / 2 > x['mid'], (k, 'the first in the sky over the ear on its side', f, top, x['mid'])

def test_labels_one_at_a_time_and_never_over_a_pop(b):
    # spec §1.2 (Task 4's review, R15): a part's name where the finger is — one at a time (a second takes the first one's place), just above
    # the point; where above would cover a pop, just below it instead; and pops sent while a name shows keep off it
    r = json.loads(ev(b, "(async () => { " + FRESH + """ await go('nekojima', 16); NADE.open(y(), 'kuro'); await until(() => card(), 2000); NADE.setPace(1000);
      const R = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, live = () => [...document.querySelectorAll('.nade-labels .nade-label')];
      const toC = ([x, yy]) => { const m = document.querySelector('.nade-stage svg').getScreenCTM(); return [m.a * x + m.c * yy + m.e, m.b * x + m.d * yy + m.f]; };
      const clear = () => document.querySelectorAll('.nade-label, .nade-pop').forEach((e) => e.remove());
      NADE.run('label', 'head', [180, 160]); const one = R(live()[0]), t1 = toC([180, 160]); NADE.run('label', 'ear', [110, 140]); const two = live().map((e) => e.dataset.part);
      clear(); const p = NADE.run('pop', 'goro', [100, 120]), pr = R(p), pc = NADE.run('stageXY', (pr[0] + pr[2]) / 2, (pr[1] + pr[3]) / 2), touch = [pc[0], pc[1] + 40];
      const lab = NADE.run('label', 'ear', touch), lr = lab && R(lab), tc = toC(touch);
      clear(); const l2 = NADE.run('label', 'head', [250, 120]), l2r = l2 && R(l2); ['goro', 'fumi', 'suri', 'kunkun', 'piku', 'nya', 'koten', 'chirin'].forEach((k) => NADE.run('pop', k, [250, 120]));
      const pops = [...document.querySelectorAll('.nade-pops .nade-pop')].map(R); NADE.close('route');
      return JSON.stringify({ one, t1, two, pr, lr, tc, l2r, pops }); })()"""))
    meet = lambda p, q: p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
    assert (r['one'][1] + r['one'][3]) / 2 < r['t1'][1], r   # just above the finger
    assert r['two'] == ['ear'], r   # the second took the first one's place
    assert r['lr'] and not meet(r['lr'], r['pr']) and (r['lr'][1] + r['lr'][3]) / 2 > r['tc'][1], r   # above was the pop's: below the finger
    assert r['l2r'] and r['pops'] and not any(meet(p, r['l2r']) for p in r['pops']), r   # the pops keep off the name showing

def test_with_motion_the_card_opens_as_the_hero_gets_to_the_cat(b):
    # spec §1.1 (Task 4's review, Minor 7): with motion (the walk taking its time), the harbour's しお tapped by a finger from across the quay —
    # no card while the hero walks; it opens as he gets to his spot beside the cat (within a few px of its go), within 350 ms of his arrival;
    # no toast, no word over the cat, no greeting in the scene, nothing said. Timed in the page as it happens (Task 5's review, 13): each of
    # his steps as the walk sets it (yh's X, then Y: caught by setters, with the time and whether the card is up), the card as it is put on
    # the page — no frames sampled after the fact, no polling in the timing
    setup = "(async () => { " + MOTION + T3 + """ await T3.go('harbor', 12); const g = window.__w = { steps: [], toasts: [], pops: [], spoken: [], open: null, go: PLACE_USE.harbor.find((q) => q.id === 'cat').go };
      const realT = toast; toast = (m, ms) => { g.toasts.push(m); return realT(m, ms); }; const realS = speakAs; speakAs = (who, ja, cry) => { g.spoken.push([who, ja]); return realS(who, ja, cry); };
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) g.pops.push(n.textContent);
        if (n.classList && n.classList.contains('nade-scene') && !g.open) g.open = { t: performance.now(), at: [yh.X, yh.Y] }; }))).observe(document.body, { childList: true, subtree: true });
      let X = yh.X, Y = yh.Y; g.from = [X, Y];
      Object.defineProperty(yh, 'X', { configurable: true, enumerable: true, get: () => X, set: (v) => { X = v; } });
      Object.defineProperty(yh, 'Y', { configurable: true, enumerable: true, get: () => Y, set: (v) => { Y = v; g.steps.push([performance.now(), X, Y, Boolean(document.querySelector('.nade-scene'))]); } });
      g.rec = T3.rec(); return 1; })()"""
    check = """(async () => { const g = window.__w; await T3.until(() => g.open, 12000); await T3.wait(300); NADE.close('route');
      const X = yh.X, Y = yh.Y; delete yh.X; delete yh.Y; yh.X = X; yh.Y = Y;   // his own again
      const near = (f) => Math.abs(f[1] - g.go[0]) <= 2 && Math.abs(f[2] - g.go[1]) <= 2, i = g.steps.findIndex(near), arrived = i >= 0 ? g.steps[i][0] : null;
      return JSON.stringify({ go: g.go, from: g.from, t0: g.t0, arrived, open: g.open, early: g.steps.slice(0, Math.max(0, i)).filter((f) => f[3]).length, walking: i, toasts: g.toasts, pops: g.pops, spoken: g.spoken,
        fx: g.rec.fx.filter((f) => f.startsWith('hcat.')), snd: g.rec.snd.slice() }); })()"""
    out = b.run([("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", setup), ("tap", "(() => { const p = T3.aim('cat'); window.__w.t0 = performance.now(); return p; })()"), ("eval", check)], timeout=60)
    r = json.loads(out[-1])
    assert r['open'] and r['arrived'] is not None, r
    assert ((r['from'][0] - r['go'][0]) ** 2 + (r['from'][1] - r['go'][1]) ** 2) ** 0.5 >= 60 and r['arrived'] - r['t0'] >= 300 and r['walking'] >= 10, r   # a walk of its own, step by step (so this can fail)
    assert r['early'] == 0 and r['open']['t'] >= r['arrived'] - 1, r   # no card while he walks
    assert abs(r['open']['at'][0] - r['go'][0]) <= 3 and abs(r['open']['at'][1] - r['go'][1]) <= 3 and r['open']['t'] - r['arrived'] <= 350, r   # there, and at once
    assert r['toasts'] == [] and r['pops'] == [] and r['spoken'] == [] and r['fx'] == [] and r['snd'] == [], r   # no greeting, word, toast or line

def test_reduced_motion_draws_the_card_still(b):
    # spec §1.3 (D2; as test.2's): with motion the card comes in, the cat breathes, blinks and sways its tail, a pop rises, and it purrs
    # with a little shake; motion reduced, nothing on the card moves at all (no animation over it, sampled as it opens with a pop up and
    # again purring), yet what it shows still changes — its eyes, its ears, a heart filled, on its back — (so this can fail: the page with
    # motion has them)
    js = """(async () => { %s await go('nekojima', 16); NADE.open(y(), 'kuro'); await until(() => card(), 2000); NADE.setPace(1000);
      NADE.run('pop', 'nya', [260, 120]); await wait(80); const s = document.querySelector('.nade-scene'), names = () => [...new Set(s.getAnimations({ subtree: true }).map((a) => a.animationName || a.constructor.name))];
      const a0 = names(), cat = () => document.querySelector('.nade-cat'), eyes0 = cat().querySelector('.nade-eyes').innerHTML, ears0 = cat().querySelector('.nade-ears').innerHTML;
      NADE.run('mood', 52); await wait(80); const a1 = names();
      NADE.run('eyes', 'shut'); NADE.run('ears', 'flat'); const d1 = Object.assign({}, cat().dataset), changed = [eyes0 !== cat().querySelector('.nade-eyes').innerHTML, ears0 !== cat().querySelector('.nade-ears').innerHTML]; NADE.run('mood', 72);
      NADE.run('pose', 'belly'); const pose = cat().dataset.pose;
      return JSON.stringify({ a0, a1, changed, d1, pose, hearts: document.querySelectorAll('.nade-hrt.on').length, pops: document.querySelectorAll('.nade-pop').length,
        drawn: document.querySelectorAll('.nade-stage svg :is(.nade-head, .nade-body, .nade-tail)').length }); })()"""
    still, moving = json.loads(ev(b, js % FRESH)), json.loads(ev(b, js % MOTION))
    assert still['a0'] == [] and still['a1'] == [], still
    assert still['changed'] == [True, True] and still['d1']['eyes'] == 'shut' and still['d1']['ears'] == 'flat' and still['pose'] == 'belly' and still['hearts'] == 3, still
    assert still['pops'] >= 1 and still['drawn'] >= 3, still
    assert {'talkIn', 'nadeBreathe', 'nadeSway', 'nadeBlink', 'nadeRise'} <= set(moving['a0']) and 'nadePurr' in moving['a1'], moving   # with motion: they are there

def test_the_cats_match_their_scene_sides(b):
    # spec §1.3 (C8, C16, C17; Task 3's sides at 390 × 844): the card is the scene's cat up close — as seen: ミケ's black ear over its black
    # patch on the right, あずき's on the left; おもち's blue eye on the left; ぶち's grey patch and grey ear on the left; だいきち's notched ear
    # (its own right) on the left, ぎん's (its own left) on the right; しお's grey ear on the right; ちゃちゃ's ginger shoulder on the left, its
    # flank and tail on the right. Measured in the card against its head's (its body's) middle, and the same sides in the scene's own
    # drawing where it marks them (the island's cats, しお)
    card = """(async () => { const out = {}, mid = (e) => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; };
      const side = (els, from) => { els = [...els].filter((e) => e.getBoundingClientRect().width > 0); if (!els.length) return null; return Math.round((els.reduce((a, e) => a + mid(e), 0) / els.length - mid(from)) * 10) / 10; };
      const ear = (c) => { const e = [...document.querySelectorAll('.nade-cat .nade-ears > g')].filter((g) => [...g.querySelectorAll('path')].some((p) => p.getAttribute('fill') === c)); return e.length === 1 ? (e[0].classList.contains('nade-ear-l') ? 'l' : e[0].classList.contains('nade-ear-r') ? 'r' : '?') : e.length; };
      const at = async (id) => { NADE.close('route'); NADE.open(document.querySelector('#view .yard'), id); await new Promise((q) => setTimeout(q, 120)); return document.querySelector('.nade-cat'); };
      for (const id of ['mike', 'ko2', 'shiro', 'ko3', 'tora', 'hai', 'minato', 'kominkan']) { const c = await at(id), hd = c.querySelector('.nade-head'), bd = c.querySelector('.nade-body');
        out[id] = { black: side(hd.querySelectorAll('.nade-patch[fill="#3a3230"]'), hd), blackEar: ear('#3a3230'), blue: side(hd.querySelectorAll('.nade-iris[fill="#5aa0d8"]'), hd),
          grey: side(hd.querySelectorAll('.nade-patch[fill="#9aa0aa"]'), hd), greyEar: ear('#9aa0aa'), notch: side(hd.querySelectorAll('.nade-notch'), hd), shioEar: ear('#a0a6b0'),
          ginger: [...bd.querySelectorAll('.nade-bpatch[fill="#e6a65a"]')].map((e) => [side([e], bd), Math.round(e.getBoundingClientRect().top)]).sort((p, q) => p[1] - q[1]).map((p) => p[0]),
          tail: side(c.querySelectorAll('.nade-tail'), bd) }; }
      NADE.close('route'); return JSON.stringify(out); })()"""
    scene = "(async () => { " + SIDE + """ await T3.go('nekojima', 12); const s = { mike: side('mike', '#3a3230'), ko2: side('ko2', '#3a3230'), shiro: side('shiro', '#5aa0d8'), ko3: side('ko3', '#9aa0aa'), tora: rel('tora', '.nj-notch'), hai: rel('hai', '.nj-notch') };
      await T3.go('harbor', 12); const hc = T3.y().querySelector('[data-fx="hcat"] .hchead'), hd = hc.getBoundingClientRect(), ears = [...hc.children].slice(0, 2).map((e) => { const q = e.getBoundingClientRect(); return [(q.left + q.right) / 2 - (hd.left + hd.right) / 2, e.getAttribute('style') || e.getAttribute('fill') || '']; });
      s.shioGrey = (ears.find((e) => e[1].includes('#a0a6b0')) || [null])[0]; return JSON.stringify(s); })()"""
    out = b.run([("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", "(async () => { " + FRESH + T3 + SIDE + " await go('nekojima', 16); return 1; })()"), ("eval", card), ("eval", scene)], timeout=90)
    c, s = json.loads(out[1]), json.loads(out[2])
    L, R = (lambda v: v is not None and v < -1), (lambda v: v is not None and v > 1)
    assert R(c['mike']['black']) and c['mike']['blackEar'] == 'r', c['mike']
    assert L(c['ko2']['black']) and c['ko2']['blackEar'] == 'l', c['ko2']
    assert L(c['shiro']['blue']), c['shiro']
    assert L(c['ko3']['grey']) and c['ko3']['greyEar'] == 'l', c['ko3']
    assert L(c['tora']['notch']) and R(c['hai']['notch']), (c['tora'], c['hai'])
    assert c['minato']['shioEar'] == 'r', c['minato']
    assert len(c['kominkan']['ginger']) == 2 and L(c['kominkan']['ginger'][0]) and R(c['kominkan']['ginger'][1]) and R(c['kominkan']['tail']), c['kominkan']   # the shoulder (higher) left, the flank right; the tail right
    for k, cv in (('mike', c['mike']['black']), ('ko2', c['ko2']['black']), ('shiro', c['shiro']['blue']), ('ko3', c['ko3']['grey']), ('tora', c['tora']['notch']), ('hai', c['hai']['notch'])):
        assert s[k] is not None and (s[k] > 0) == (cv > 0), (k, 'card', cv, 'scene', s[k])   # the scene's side
    assert s['shioGrey'] is not None and s['shioGrey'] > 0, s

def test_a_card_cat_opens_its_card_on_arrival_with_no_greeting(b):
    # spec §1.1 (C13; Task 3's review, hand-off 2): one of the thirteen tapped by a finger — the hero goes over beside it and on arrival
    # its card opens at once: no greeting in the scene (its part given no class, no sound, no word over it), no toast (おもち's, ぎん's and
    # the 公民館 cat's poster were), no line said; ハチ (no card of its own) still wakes to a tap with its sleepy 「ニャ…？」
    rec = """(() => { const r = window.__g = { toasts: [], pops: [], spoken: [], t0: 0, opened: 0 }, realT = window.__realT || (window.__realT = toast); toast = (m, ms) => { r.toasts.push(m); return realT(m, ms); };
      const realS = window.__realS || (window.__realS = speakAs); speakAs = (who, ja, cry) => { r.spoken.push([who, ja]); return realS(who, ja, cry); };
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('ypop')) r.pops.push(n.textContent); if (n.classList && n.classList.contains('nade-scene') && !r.opened) r.opened = performance.now(); }))).observe(document.body, { childList: true, subtree: true });
      r.rec = T3.rec(); return 1; })()"""
    steps = [("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", "(async () => { " + FRESH + T3 + " return 1; })()")]
    cats = [('nekojima', 'shiro', 'shiro'), ('nekojima', 'hai', 'hai'), ('nekojima', 'tora', 'tora'), ('harbor', 'cat', 'minato'), ('kominkan', 'neko', 'kominkan'), ('nekojima', 'hachi', None)]
    for place, bid, want in cats:
        steps += [("eval", "(async () => { NADE.close('route'); await T3.go('%s', 12); return 1; })()" % place), ("eval", rec),
                  ("tap", "(() => { const p = T3.aim('%s'); window.__g.t0 = performance.now(); return p; })()" % bid),
                  ("eval", """(async () => { const g = window.__g, want = %s; await T3.until(() => want ? NADE.now() && NADE.now().id === want : g.rec.fx.some((f) => f.startsWith('njHachi.nj-wake')), 4000); await T3.wait(1200);
                    const fx = want ? g.rec.fx.filter((f) => f.startsWith((NADE.CATS[want] || {}).fx + '.')) : g.rec.fx.filter((f) => f.startsWith('njHachi.'));
                    const r = { id: (NADE.now() || {}).id || null, after: g.opened ? Math.round(g.opened - g.t0) : null, toasts: g.toasts, pops: g.pops, spoken: g.spoken, fx, snd: g.rec.snd.slice() }; NADE.close('route'); return JSON.stringify(r); })()""" % json.dumps(want))]
    out = [json.loads(x) for x in b.run(steps, timeout=90)[1:] if isinstance(x, str)]
    for (place, bid, want), x in zip(cats, out):
        if want:
            assert x['id'] == want and x['after'] is not None and x['after'] <= 350, (want, x)   # its card, at once on arrival (no 0.9 s greeting first)
            assert x['toasts'] == [] and x['pops'] == [] and x['spoken'] == [] and x['fx'] == [] and x['snd'] == [], (want, x)   # no greeting, no toast, no line
        else:
            assert x['id'] is None and any(f.startswith('njHachi.nj-wake') for f in x['fx']) and 'ニャ…？' in x['pops'], x   # ハチ: as before

def test_the_answer_to_mata_ne_fits_the_cats_pose(b):
    # spec §1.1, §3.1 (Task 3's review, hand-off 1): 「またね」 tapped by a finger — the card goes and the cat answers in the scene with the
    # doing of the pose it is in there (PLACE_USE's, as a tap there plays it): sat, its sat doing (みかん's tail swished, not its roll; a
    # kitten's meow, not its pounce or tumble); curled up asleep, an ear, its tail's tip or a resettle and a purr at most — no home doing,
    # never a meow
    find = "(async () => { " + MOTION + T3 + MID + """ const want = { chatora: 'sit', ko2: 'sit', ko1: 'curl', kuro: 'curl' }, found = {};
      for (let d = 0; d < 40 && Object.keys(found).length < 4; d++) for (const h of [8, 12, 16, 20]) { await T3.go('nekojima', h, d); Object.entries(want).forEach(([id, p]) => { if (!found[id] && T3.pose(id) === p) found[id] = [h, d, p]; }); }
      return JSON.stringify(found); })()"""
    found = json.loads(b.run([("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", find)], timeout=120)[-1])
    assert sorted(found) == ['chatora', 'ko1', 'ko2', 'kuro'], found
    steps = []
    for cid, (h, d, pose) in found.items():
        steps += [("eval", """(async () => { NADE.close('route'); NEKO.setPace(0.1); await T3.go('nekojima', %d, %d); Object.keys(NEKO.CAT_AT).filter((o) => o !== '%s').forEach((o) => T3.part(o).classList.add('nqt-held'));
                    NADE.open(T3.y(), '%s'); await T3.until(() => document.querySelector('.nade-card'), 3000); window.__r = T3.rec(); return T3.pose('%s'); })()""" % (h, d, cid, cid, cid)),
                  ("tap", "mid('.nade-ok')"),
                  ("eval", """(async () => { const id = '%s', r = window.__r; await T3.until(() => !document.querySelector('.nade-card'), 3000); await T3.until(() => r.fx.some((f) => f.startsWith(NEKO.FX(id) + '.')), 3000); await T3.wait(200);
                    const x = { gone: !document.querySelector('.nade-card'), fx: r.fx.filter((f) => f.startsWith(NEKO.FX(id) + '.')).map((f) => f.split('.')[1].split('@')[0]), snd: r.snd.slice(), pose: T3.pose(id) };
                    Object.keys(NEKO.CAT_AT).forEach((o) => T3.part(o).classList.remove('nqt-held')); NEKO.setPace(1); return JSON.stringify(x); })()""" % cid)]
    res = b.run(steps, timeout=120)
    out = {cid: json.loads(res[i * 2 + 1]) for i, cid in enumerate(found)}
    for cid, x in out.items():
        pose = found[cid][2]
        assert x['gone'] and x['pose'] == pose and x['fx'], (cid, x)
        if pose == 'sit':
            assert x['fx'][0] == {'chatora': 'nj-swish', 'ko2': 'nj-meow'}[cid], (cid, x)   # its sat doing, not its home one (the roll, the pounce)
        else:
            assert x['fx'][0] in ('nj-flick', 'nj-twitch', 'nj-settle') and set(x['snd']) <= {'purr'}, (cid, x)   # asleep: a stir, a purr at most, never a meow

def test_mata_ne_shuts_the_card_and_the_cat_answers_in_the_scene(b):
    # spec §1.1: 「またね」 — the card goes at once (nothing said) and the cat does its doing in the scene, the one of the pose it is in there
    # (PLACE_USE's, as asked then); Escape on a fresh card the same; a route change shuts it at once, nothing played
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12);
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx) fx.push(e.dataset.fx + '.' + [...e.classList].join('.')); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      const spoken = [], realS = speakAs; speakAs = (who, ja, cry) => { spoken.push([who, ja]); return realS(who, ja, cry); };
      const own = (id) => (NEKO.poseOf(id) === 'curl' ? ['nj-flick', 'nj-twitch', 'nj-settle'] : [PLACE_USE.nekojima.find((q) => q.id === id).fxc]);
      const round = async (id, how) => { NADE.open(y(), id); await until(() => card(), 2000); fx.length = 0; spoken.length = 0; const want = own(id), t0 = Date.now();
        if (how === 'button') document.querySelector('.nade-ok').click(); else document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
        await until(() => !card(), 2000); const gone = Date.now() - t0; await wait(80);
        return { gone, cardGone: !card(), fx: fx.slice(), want, part: NADE.CATS[id].fx, spoken: spoken.slice() }; };
      const button = await round('kuro', 'button'), esc = await round('shiro', 'escape');
      NADE.open(y(), 'mike'); await until(() => card(), 2000); spoken.length = 0; fx.length = 0; location.hash = '#/harbor'; await wait(80);
      const routed = { cardGone: !card(), spoken: spoken.slice(), fx: fx.filter((f) => f.startsWith('njMike')) };
      speakAs = realS; return JSON.stringify({ button, esc, routed, errs }); })()"""))
    for k in ('button', 'esc'):
        x = r[k]
        assert x['cardGone'] and x['gone'] <= 300 and x['spoken'] == [], (k, x)   # at once, nothing said
        assert any(f.split('.')[0] == x['part'] and set(f.split('.')[1:]) & set(x['want']) for f in x['fx']), (k, x)   # its doing in the scene, by its pose
    assert r['routed'] == {'cardGone': True, 'spoken': [], 'fx': []}, r['routed']
    assert r['errs'] == [], r

# the toast as a learner sees it: up (shown by toast()), and seen (not hidden, not faded out) — what it says, else ''
SEEN = """const tst = document.getElementById('toast'), seen = () => { const cs = getComputedStyle(tst); return tst.classList.contains('show') && cs.visibility !== 'hidden' && +cs.opacity > 0 ? tst.textContent : ''; };"""

def test_a_toast_kept_behind_the_card_comes_back_as_it_shuts(b):
    # Ruling R5 (v2: a card cat's tap puts up no toast of its own, spec §1.1): a toast that comes up while the card is open (CRUISE's word of
    # the day, say) is kept — out of sight behind it, it runs out there — and shown again for 3 s as the card shuts with 「またね」 or as the
    # grey one walks off; one up as it opens, a moment from its end, is up its 3 s after; a route change (the hero gone elsewhere) brings
    # none back; and the tap that opens a card puts none up
    r = json.loads(ev(b, "(async () => { " + PETTING + SEEN + """ await go('nekojima', 12); const out = {};
      const gone = () => until(() => !tst.classList.contains('show'), 6000), clear = () => { clearTimeout(toastTimer); tst.classList.remove('show'); tst.textContent = ''; };
      const shut = async (how) => { if (how === 'bye') document.querySelector('.nade-ok').click(); else touch('back'); await until(() => !card(), 6000); const t0 = Date.now(); await wait(300); return { back: seen(), t0 }; };
      const opened = () => ({ up: tst.classList.contains('show') ? tst.textContent : '', seen: seen() });
      clear(); tap('shiro'); await until(() => card(), 4000); await wait(200); out.tapped = opened(); NADE.close('route'); clear();
      NADE.open(y(), 'kuro'); await until(() => card(), 2000); toast('漁港外的海上，好像來了一艘好大的郵輪！', 400); await wait(150); const at = opened(); await gone();
      let x = await shut('bye'); await wait(1700); out.mid = { at, back: x.back, still: seen() }; await gone(); out.mid.lasted = Date.now() - x.t0; clear();
      NADE.open(y(), 'hai'); await until(() => card(), 2000); toast('漁港外的海上，好像來了一艘好大的郵輪！', 300); await gone(); x = await shut('left'); out.hai = { back: x.back }; clear();
      toast('布告欄上在找的貓……就坐在布告欄底下嘛！', 1500); NADE.open(y(), 'kuro'); await until(() => card(), 2000); await wait(1250); x = await shut('bye'); await wait(2000); out.quick = { back: x.back, still: seen() }; clear();
      NADE.open(y(), 'kuro'); await until(() => card(), 2000); toast('漁港外的海上，好像來了一艘好大的郵輪！', 300); await gone(); NADE.close('route'); await wait(400); out.route = seen();
      return JSON.stringify(out); })()"""))
    cruise, poster = '漁港外的海上，好像來了一艘好大的郵輪！', '布告欄上在找的貓……就坐在布告欄底下嘛！'
    assert r['tapped'] == {'up': '', 'seen': ''}, r['tapped']   # a card cat's tap: no toast
    m = r['mid']
    assert m['at'] == {'up': cruise, 'seen': ''} and m['back'] == cruise and m['still'] == cruise and 2500 <= m['lasted'] <= 4500, m   # out of sight while open; back after 「またね」, its 3 s
    assert r['hai'] == {'back': cruise}, r['hai']   # back as it walks off
    assert r['quick'] == {'back': poster, 'still': poster}, r['quick']   # shut a moment before its end: up its 3 s after, not a blink
    assert r['route'] == '', r['route']   # gone elsewhere: none back

def test_the_yard_redrawn_behind_it_keeps_the_close_up_and_its_goodbye(b):
    # Review focus 2: a minute tick (or a talk closing) draws the yard anew while the close-up is open — it stays open with its cat, and
    # 「またね」 sends the cat's doing to the yard now on the page, with no error
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 12); tap('tora'); await until(() => card(), 3000);
      const old = y(); old.dataset.sig = 'x'; sceneMinute(); await until(() => y() && y() !== old, 4000); await wait(200);
      const kept = { redrawn: y() !== old && !old.isConnected, card: Boolean(card()), id: (NADE.now() || {}).id };
      const part = y().querySelector('.land [data-fx="njTora"]'), seen = []; new MutationObserver(() => seen.push(part.className.baseVal || part.getAttribute('class') || '')).observe(part, { attributes: true, attributeFilter: ['class'] });
      document.querySelector('.nade-ok').click(); await until(() => !card(), 2500); await wait(100);
      return JSON.stringify({ kept, gone: !card(), seen, errs }); })()"""))
    assert r['kept'] == {'redrawn': True, 'card': True, 'id': 'tora'}, r
    assert r['gone'] and any('nj-purr' in s.split() for s in r['seen']), r   # its purr on the new yard's tabby
    assert r['errs'] == [], r

# how far the cat's drawing reaches on its stage (stage units): every shape's own outline sampled along it, half its stroke out either side
# (what is clipped — a coat's markings — left out: its clip, the body or the head, is measured)
EXT = """const ext = () => { const svg = document.querySelector('.nade-stage svg'), inv = svg.getScreenCTM().inverse(); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    svg.querySelectorAll('.nade-cat :is(path, ellipse, circle, rect)').forEach((el) => {
      if (el.closest('defs, [clip-path], .nade-purr')) return;   // what is clipped (its clip measured instead); the purr's marks (shown only as it purrs, in the stage anyway)
      const m = inv.multiply(el.getScreenCTM()), cs = getComputedStyle(el), h = cs.stroke && cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) * Math.hypot(m.a, m.b) / 2 : 0, L = el.getTotalLength(), n = Math.max(12, Math.ceil(L / 4));
      for (let i = 0; i <= n; i++) { const q = el.getPointAtLength(L * i / n), p = new DOMPoint(q.x, q.y).matrixTransform(m); x0 = Math.min(x0, p.x - h); y0 = Math.min(y0, p.y - h); x1 = Math.max(x1, p.x + h); y1 = Math.max(y1, p.y + h); } });
    return [x0, y0, x1, y1]; };"""

def test_the_cat_stays_whole_inside_its_stage(b):
    # (fix round 1's; v2's art, spec §1.3): nothing of the cat is cut off by the stage's edges (360 × 440) — each of the thirteen as it opens,
    # and a cat of each tail's kind (long, stub, hook, plume, bob; a kitten; ぶち, its head tilted of its own) through every state: both poses,
    # every tail and paw state (either paw turned up), the ears every way with the head turned as far as it goes either way
    r = json.loads(ev(b, "(async () => { " + FRESH + EXT + """ await go('nekojima', 12); const out = {}, U = (u, e) => [Math.min(u[0], e[0]), Math.min(u[1], e[1]), Math.max(u[2], e[2]), Math.max(u[3], e[3])];
      for (const id of Object.keys(NADE.CATS)) { NADE.close('route'); NADE.open(y(), id); out[id + ' rest'] = ext().map((v) => Math.round(v * 10) / 10); }
      for (const id of ['kuro', 'ko1', 'ko3', 'tora', 'shiro', 'mike', 'hai']) for (const pose of ['loaf', 'belly']) {
        const runs = [].concat(['sway', 'thump', 'up'].map((v) => [['tail', v]]), ['rest', 'knead', 'up', 'upR', 'swat', 'grab'].map((v) => [['paws', v]]),
          ...['up', 'soft', 'flat', 'flickL', 'flickR'].map((e) => [-8, 0, 8].map((l) => [['ears', e], ['lean', l]])));
        let u = [1e9, 1e9, -1e9, -1e9];
        for (const run of runs) { NADE.close('route'); NADE.open(y(), id); NADE.run('pose', pose); run.forEach(([k, v]) => NADE.run(k, v)); u = U(u, ext()); }
        out[id + ' ' + pose] = u.map((v) => Math.round(v * 10) / 10); }
      NADE.close('route'); return JSON.stringify(out); })()"""))
    assert len(r) == 13 + 14, r
    for k, (x0, y0, x1, y1) in r.items():
        assert x0 >= 0 and y0 >= 0 and x1 <= 360 and y1 <= 440, (k, r[k])   # its reach: left, top, right, foot

def test_nothing_on_the_card_is_said_aloud_and_its_words_are_checked(b):
    # spec §1.1, §5: the hero's petting lines are gone — TOWN.NADE has no say, NADE hands the generator nothing (talkLines() lists none of
    # the card's words: no pop, name nor part said by anyone); every cat has its name and its kind; the checker passes them
    r = json.loads(ev(b, "(async () => { " + FRESH + """
      const N = TOWN.NADE, words = new Set([...Object.values(N.pop), ...Object.values(N.name), ...Object.values(N.part)].map((l) => l[0])), listed = talkLines();
      return JSON.stringify({ say: 'say' in N, lines: 'lines' in NADE, said: listed.filter((l) => words.has(l[1])), names: Object.keys(NADE.CATS).filter((id) => !N.name[id]), kinds: Object.values(NADE.CATS).map((c) => c.kind).filter((k) => !N.kind[k]) }); })()"""))
    assert r == {'say': False, 'lines': False, 'said': [], 'names': [], 'kinds': []}, r
    chk = subprocess.run(['node', os.path.join(ROOT, 'scripts', 'check-events.js')], capture_output=True, text=True, cwd=ROOT)
    assert chk.returncode == 0 and 'nade' not in chk.stdout, chk.stdout[-2000:]

# ======== petting (spec §3.4–3.7, Task 2; §1.4–1.6, Task 5): every NADE timer at a tenth (NADE.setPace(0.1)) ========
# the finger: pointer events (pointerId 1, primary) dispatched where they land on the screen, 10 px apart (way: stage points to such
# screen points; drag: a press along them); the stage's units to the screen (toC). stroke(zone, n, dir): n strokes — 30 stage units on a
# small part (a cheek, the chin, the nose, an ear, a paw, the pads), 60 on any other — a part long enough: n presses, each 4 units more
# than a stroke along it through its middle (sideways; the back down its side when dir is 1, with the fur, up it when -1); a short one: one
# press back and forth in it, n strokes' worth and 4 units — and what NADE.now() said just before each lift. touch(zone): a tap at its
# middle. rub(mid, span, pps, secs, each): a finger rubbing to and fro over span units sideways through mid, pps screen px a second (3 px a
# step, each after its time) for secs of its motion (each(): after every step, false to stop), its travel in stage units. watch(): what
# rises over the stage — pops (their key, text, the Chinese under them and whether it shows), the floating hearts, part names — with the
# mood and NADE.now() then, and the cat's pose, paws, mouth, eyes and ears as they change (with the mood then). spy(): anything said aloud (none should
# be), and SND.play's sounds. window.PT: these, for a test run as several steps (a finger's tap between them)
PET = """
  const toC = ([x, y]) => { const m = document.querySelector('.nade-stage svg').getScreenCTM(); return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; };
  const P = (type, x, y, on) => (on || document.elementFromPoint(x, y) || document.body).dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, composed: true,
    pointerId: 1, isPrimary: true, pointerType: 'touch', button: 0, buttons: /up|cancel/.test(type) ? 0 : 1, clientX: x, clientY: y }));
  const way = (pts) => { const out = []; for (let i = 0; i + 1 < pts.length; i++) { const a = toC(pts[i]), b = toC(pts[i + 1]), k = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 10));
    for (let j = i ? 1 : 0; j <= k; j++) out.push([a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k]); } return out; };
  const along = (xs, y) => way(xs.map((x) => [x, y]));
  const drag = (pts, lift = true) => { const ps = way(pts); P('pointerdown', ...ps[0]); ps.slice(1).forEach((p) => P('pointermove', ...p)); if (lift) P('pointerup', ...ps[ps.length - 1]); return ps[ps.length - 1]; };
  const SMALL = ['cheek', 'chin', 'nose', 'ear', 'paw', 'pads'], spotXY = (zone) => NADE.run('stageXY', ...NADE.spot(zone));
  const stroke = (zone, n = 1, dir = 1) => {
    const seen = [], need = SMALL.includes(zone) ? 30 : 60, len = need + 4, down = zone === 'back', pt = (s, v) => (down ? [s[0], v] : [v, s[1]]);
    const aim = () => { const s = spotXY(zone), inZ = (v) => NADE.run('zoneAt', pt(s, v)) === zone;   // the part as drawn now (a head leant)
      let A = down ? s[1] : s[0], B = A; while (A > 0 && inZ(A - 1)) A--; while (B < (down ? 440 : 360) && inZ(B + 1)) B++; return [A + 2, B - 2, s]; };
    const press = (vs, s) => { const pts = way(vs.map((v) => pt(s, v))); P('pointerdown', ...pts[0]); pts.slice(1).forEach((p) => P('pointermove', ...p)); seen.push(NADE.now()); P('pointerup', ...pts[pts.length - 1]); };
    const [A, B, s0] = aim();
    if (B - A >= len + 2) for (let i = 0; i < n; i++) { const [a, b, s] = aim(), m = (a + b) / 2; press(dir > 0 ? [m - len / 2, m + len / 2] : [m + len / 2, m - len / 2], s); }
    else { const vs = [A]; let left = n * need + 4, v = A, to = B; while (left > 0) { const d = Math.min(Math.abs(to - v), left); v += Math.sign(to - v) * d; left -= d; vs.push(v); to = to === B ? A : B; } press(vs, s0); }
    return seen; };
  const touch = (zone) => { const c = NADE.spot(zone); P('pointerdown', ...c); P('pointerup', ...c); };
  const rub = async (mid, span, pps, secs, each) => {
    const a = toC([mid[0] - span / 2, mid[1]]), b = toC([mid[0] + span / 2, mid[1]]), L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.round(pps * secs / 3), at = () => [a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L];
    let s = 0, dir = 1, moved = 0; P('pointerdown', ...at());
    for (let i = 0; i < n; i++) { s += dir * 3; if (s > L) { s = 2 * L - s; dir = -1; } else if (s < 0) { s = -s; dir = 1; } P('pointermove', ...at()); moved += 3 * span / L; if (each && each() === false) break; await wait(3000 / pps); }
    P('pointerup', ...at()); return moved; };
  const txt = (e) => { const q = e.cloneNode(true); q.querySelectorAll('rt, small').forEach((x) => x.remove()); return q.textContent.trim(); };
  const watch = () => { const r = { pops: [], cat: [] }, cat = document.querySelector('.nade-cat');
    const seen = new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.nodeType !== 1) return; const z = e.querySelector('.nade-pop-zh, .nade-label-zh');
      r.pops.push({ cls: String(e.className), key: e.dataset.pop || e.dataset.part || '', text: txt(e), zh: z ? z.textContent : '', zhShown: Boolean(z) && getComputedStyle(z).display !== 'none', mood: (NADE.now() || {}).mood, st: NADE.now() }); })));
    ['.nade-pops', '.nade-floats', '.nade-labels'].forEach((sel) => seen.observe(document.querySelector(sel), { childList: true }));
    new MutationObserver(() => { const n = NADE.now(); if (n) r.cat.push({ pose: cat.dataset.pose, paws: cat.dataset.paws, mouth: cat.dataset.mouth, eyes: cat.dataset.eyes, ears: cat.dataset.ears, mood: n.mood }); }).observe(cat, { attributes: true });
    return r; };
  const spy = () => { const r = { said: [], played: [] }, realS = speakAs, realP = SND.play;
    speakAs = (who, ja, cry) => { r.said.push([who, plain(ja)]); return realS(who, ja, cry); }; SND.play = (n, o) => { r.played.push([n, o || null]); return realP(n, o); }; return r; };
  const fresh = async (id) => { NADE.close('route'); NADE.open(y(), id); await until(() => card(), 2000); NADE.setPace(0.1); };
  window.PT = { toC, P, way, drag, stroke, touch, rub, watch, spy, fresh, spotXY };
  NADE.setPace(0.1);
"""
PETTING = FRESH + PET

def test_head_strokes_raise_a_sweet_cats_mood_through_its_answers(b):
    # spec §1.4, §1.5: the black cat (sweet, awake at home at 16:00) stroked on the head on and on, 12 a stroke from 20 and half that past
    # 50 — past 30 it purrs (the level (mood − 30) / 70) and ゴロゴロ pops, its eyes half shut; past 50 its eyes go ^ ^ and the hearts rise;
    # past 70 it kneads (ふみふみ), past 85 one スリスリ, at 95 it rolls over (ゴロン) — each answer once, in turn, its eyes by the marks
    # reached; left alone past 2 s its mood falls, never under the 20 it began at; nothing said
    r = json.loads(ev(b, "(async () => { " + PETTING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 16); await fresh('kuro'); const w = watch(), s = spy(), start = NADE.now().mood, steps = [];
      for (let i = 0; i < 60 && NADE.now().pose !== 'belly'; i++) { stroke('head', 1); steps.push({ after: NADE.now() }); await wait(30); }
      const rolled = NADE.now(), lows = []; await until(() => { const n = NADE.now(); lows.push(n.mood); return n.mood <= 20; }, 6000); await wait(400); lows.push(NADE.now().mood);
      return JSON.stringify({ start, steps, rolled, keys: w.pops.map((p) => p.key), hearts: w.pops.filter((p) => /nade-heart/.test(p.cls)).map((p) => p.mood), knead: w.cat.filter((c) => c.paws === 'knead').map((c) => c.mood), lows, said: s.said, errs }); })()"""))
    assert r['start'] == 20, r['start']
    for st in r['steps']:
        n = st['after']
        assert abs(n['purr'] - max(0, (n['mood'] - 30) / 70)) <= 0.05, st   # the purr's level follows the mood
        if n['mood'] > 30: assert n['purr'] > 0, st
        assert n['eyes'] == ('squint' if n['hearts'] >= 2 else 'half' if n['hearts'] >= 1 else 'open') or (n['eyes'] == 'blink' and n['hearts'] >= 3), st   # by the marks reached (from 70 a slow blink now and then)
        assert (n['pose'] == 'belly') == (n['hearts'] == 5 and n['mood'] >= 95), st   # on its back only at its roll (95: its fifth heart), never before it
    assert [st['after']['mood'] for st in r['steps'][:7]] == [32, 44, 53, 59, 65, 71, 77], r['steps'][:7]   # half of it past 50
    # the loop strokes till it is on its back: its roll, waiting its turn (1.5 s after the 85's), rises in the wait between two strokes or in
    # the stroke after its time is up — whichever comes first (the race that made this flaky: Task 4) — so every step but the last is in its loaf
    assert r['rolled']['pose'] == 'belly' and r['rolled']['hearts'] == 5 and all(st['after']['pose'] == 'loaf' for st in r['steps'][:-1]), r['rolled']   # on its back at its roll, the fifth heart
    keys = [k for k in r['keys'] if k in ('goro', 'fumi', 'suri', 'goron')]
    assert keys == ['goro', 'fumi', 'suri', 'goron'], r['keys']   # its answers, once each, in turn
    assert r['hearts'] and r['hearts'][0] >= 50 and min(r['hearts']) >= 45, r['hearts']   # hearts from 50 up (and on till under 45)
    assert r['knead'] and r['knead'][0] >= 70 and min(r['knead']) >= 65, r['knead']
    assert max(r['lows']) == 100 and min(r['lows']) == 20 and r['lows'][-1] == 20, r['lows']   # from its top it falls, to where it began and no lower
    assert r['said'] == [] and r['errs'] == [], r

def test_the_belly_is_a_trap_for_a_sweet_cat(b):
    # spec §1.5 (today's trap; the hero gone): the black cat on its back, its belly held 1.2 s — its paws clamp the finger (grab) and
    # 「カプッ」, its back legs kicking (「ケリケリ」); it rolls back into the loaf with its mood at 45 and licks a paw (its pads up, its
    # tongue out); nothing said
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('kuro'); NADE.run('mood', 96); const on = NADE.now().pose, w = watch(), s = spy();
      const c = NADE.spot('belly'); P('pointerdown', ...c); await wait(260); P('pointerup', ...c);
      await until(() => w.pops.some((p) => p.key === 'kapu'), 3000); await until(() => NADE.now().pose === 'loaf', 2000); await wait(300);
      const back = w.cat.slice(Math.max(0, w.cat.findIndex((x) => x.pose === 'belly'))).find((x) => x.pose === 'loaf');
      return JSON.stringify({ on, keys: w.pops.map((p) => p.key), said: s.said, back, cat: w.cat }); })()"""))
    assert r['on'] == 'belly', r
    assert 'kapu' in r['keys'] and 'keri' in r['keys'] and r['said'] == [], r
    assert any(x['paws'] == 'grab' for x in r['cat']) and any(x['paws'] == 'up' and x['mouth'] == 'lick' for x in r['cat']), r['cat']
    assert r['back'] and r['back']['mood'] == 45, r['back']   # rolled back with its mood at 45

def test_chatora_loves_her_belly(b):
    # spec §1.5: the ginger one (belly; sat at 20:00, in the loaf at its own 30) rolls over at 60 (「ゴロン」), her chin stroked; strokes on
    # her belly raise her mood (loved: 12, half of it past 50); held 1.2 s she purrs fully, her mood up as for a stroke — and nothing bites
    # or swats; a finger off her belly, the full purr is over
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 20); await fresh('chatora'); const w = watch(), start = NADE.now();
      for (let i = 0; i < 20 && NADE.now().pose !== 'belly'; i++) { stroke('chin', 1); await wait(40); }
      const rolled = NADE.now(); stroke('belly', 1); const rubbed = NADE.now();
      const c = NADE.spot('belly'); P('pointerdown', ...c); await wait(220); const held = NADE.now(); P('pointermove', ...PT.toC(PT.spotXY('chin'))); const off = NADE.now(); P('pointerup', ...c); await wait(200);
      return JSON.stringify({ start, rolled, rubbed, held, off, keys: w.pops.map((p) => p.key), paws: w.cat.map((x) => x.paws) }); })()"""))
    assert r['start']['mood'] == 30 and r['start']['pose'] == 'loaf', r['start']
    assert r['rolled']['pose'] == 'belly' and r['rolled']['mood'] >= 60 and 'goron' in r['keys'], r
    assert r['rubbed']['mood'] == min(100, r['rolled']['mood'] + 6) and r['rubbed']['pose'] == 'belly', (r['rolled'], r['rubbed'])
    assert r['held']['purr'] == 1 and r['held']['mood'] == min(100, r['rubbed']['mood'] + 6), r['held']
    assert r['off']['purr'] < 1, r['off']   # the full purr is the belly's
    assert 'kapu' not in r['keys'] and 'swat' not in r['paws'] and 'grab' not in r['paws'], r

def test_the_chatty_cat_swats_and_meows(b):
    # spec §1.5, §1.6: the calico (chatty) stroked on the chin meows at 50, 70 and 85 (SND's meow at its own pitch, 「ニャー」); on its back,
    # its belly held: one swat (「ペシッ」) — its ears flat, its eyes its own, not ^ ^ (B9) — and back in the loaf with its mood at 40
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('mike'); const w = watch(), s = spy(), meows = [];
      for (let i = 0; i < 40 && NADE.now().hearts < 4; i++) { stroke('chin', 1); await wait(30); s.played.filter((p) => p[0] === 'meow').slice(meows.length).forEach((p) => meows.push([NADE.now().hearts, p[1]])); }
      await wait(60); s.played.filter((p) => p[0] === 'meow').slice(meows.length).forEach((p) => meows.push([NADE.now().hearts, p[1]])); NADE.run('mood', 96);
      const on = NADE.now().pose, c = NADE.spot('belly'); P('pointerdown', ...c); await wait(220); P('pointerup', ...c); await until(() => NADE.now().pose === 'loaf', 2000);
      return JSON.stringify({ meows, on, back: w.cat.slice(Math.max(0, w.cat.findIndex((x) => x.pose === 'belly'))).find((x) => x.pose === 'loaf'), paws: w.cat.map((x) => x.paws), cat: w.cat, keys: w.pops.map((p) => p.key), more: s.played.filter((p) => p[0] === 'meow').length }); })()"""))
    assert [m[0] for m in r['meows']] == [2, 3, 4] and all(m[1] is None for m in r['meows']), r['meows']   # at 50, 70 and 85 (its second, third and fourth heart)
    assert r['keys'].count('nya') == 3 and 'mya' not in r['keys'], r['keys']
    assert r['on'] == 'belly' and 'swat' in r['paws'] and 'peshi' in r['keys'], r
    swats = [x for x in r['cat'] if x['paws'] == 'swat']
    assert swats and all(x['ears'] == 'flat' and x['eyes'] != 'squint' for x in swats), swats   # no mixed signals as it swats
    assert r['back'] and r['back']['mood'] == 40 and r['more'] == 3, r

def test_the_tail_is_not_to_be_touched(b):
    # spec §1.5, §1.6: a touch on the tail — it thumps (「パタンパタン」), the ears go flat, the mood falls 15; the black cat (from 20) touched
    # there till its mood is 0 walks off: 「プイッ」, the card gone and, it not being the grey one, nothing played in the scene; nothing said
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16);
      await fresh('kuro'); let s = spy(); stroke('head', 4); const before = NADE.now().mood; touch('tail'); const one = NADE.now(); await wait(120); touch('tail'); const two = NADE.now();
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx) fx.push(e.dataset.fx + '.' + String(e.className.baseVal || e.className)); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      await fresh('kuro'); s = spy(); const w = watch(); touch('tail'); const a = NADE.now().mood; await wait(120); touch('tail'); const gone = NADE.now();
      await until(() => !card(), 4000); await wait(200);
      return JSON.stringify({ before, one, two, a, gone, closed: !card(), said: s.said, keys: w.pops.map((p) => p.key), fx }); })()"""))
    assert r['before'] == 59 and r['one']['mood'] == 44 and r['two']['mood'] == 29, r   # 20, 32, 44, 53, 59 (half past 50); 15 off each touch
    assert r['one']['ears'] == 'flat' and r['one']['tail'] == 'thump', r
    assert r['a'] == 5 and r['gone']['mood'] == 0 and r['gone']['leaving'] is True, r
    assert r['closed'] and r['said'] == [] and 'pui' in r['keys'] and 'patan' in r['keys'], r
    assert not any('nj-away' in f for f in r['fx']), r['fx']   # only the grey one walks off in the scene

def test_hai_leaves_after_five_strokes(b):
    # spec §1.5 (today's): the grey tabby (tsundere) lets itself be stroked five times and walks off — 「プイッ」; the card gone, it walks away
    # in the scene (nj-away), nothing said; a touch on its back sends it off at once
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12);
      const fx = []; new MutationObserver((ms) => ms.forEach((m) => { const e = m.target; if (e.dataset && e.dataset.fx === 'njHai') fx.push(String(e.className.baseVal || e.className)); })).observe(document.getElementById('view'), { attributes: true, attributeFilter: ['class'], subtree: true });
      await fresh('hai'); const w = watch(), s = spy(); stroke('head', 4); const four = NADE.now(); stroke('head', 1); const five = NADE.now();
      await until(() => !card(), 4000); await wait(300);
      const first = { four, five, keys: w.pops.map((p) => p.key), said: s.said, closed: !card(), away: fx.some((c) => /nj-away/.test(c)) };
      await fresh('hai'); touch('back'); const back = NADE.now(); await until(() => !card(), 4000);
      return JSON.stringify({ first, back, closed: !card() }); })()"""))
    f = r['first']
    assert f['four']['leaving'] is False and f['five']['leaving'] is True, f
    assert 'pui' in f['keys'] and f['said'] == [] and f['closed'] and f['away'], f
    assert r['back']['leaving'] is True and r['closed'], r

def test_walking_off_shuts_the_card_once_the_cat_is_gone(b):
    # spec §1.5 (the final review's Important 2; v2: nothing said): the black cat stroked to its roll, then its tail poked till it walks off —
    # 「プイッ」 once, it walks off the stage (1.2 s) and the card shuts as it is gone (at a quarter of NADE's pace: about 0.4 s after プイッ)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('kuro'); NADE.setPace(0.25); const s = spy();
      const log = [], t0 = performance.now(), at = () => Math.round(performance.now() - t0);
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.nodeType === 1 && e.dataset.pop === 'pui') log.push(['pop', 'pui', at()]); }))).observe(document.querySelector('.nade-pops'), { childList: true });
      NADE.run('mood', 100); const top = NADE.now(); let pokes = 0;
      while (!NADE.now().leaving && pokes < 30) { touch('tail'); pokes++; await wait(190); }
      await until(() => !card(), 8000); const closed = at();
      return JSON.stringify({ top, pokes, log, closed, gone: !card(), said: s.said }); })()"""))
    log = r['log']
    assert r['top']['mood'] == 100 and r['top']['pose'] == 'belly' and r['gone'], r   # its roll reached; the card gone in the end
    assert [x[1] for x in log] == ['pui'], log
    assert 250 <= r['closed'] - log[0][2] <= 800 and r['said'] == [], (r['closed'], log)   # once it is off the stage

def test_a_kitten_pounces_on_a_still_hand(b):
    # spec §1.5: a kitten's paw touched (under 50) — it grabs the finger and nips it (its paws clamp it: grab, 「カプッ」); the finger held
    # still on there 0.7 s, it is pounced on again
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('ko2'); const w = watch();
      const c = NADE.spot('paw'); P('pointerdown', ...c); await wait(50); const first = { paws: document.querySelector('.nade-cat').dataset.paws, kapu: w.pops.filter((p) => p.key === 'kapu').length };
      await wait(700); P('pointerup', ...c); await wait(300);
      return JSON.stringify({ first, kapu: w.pops.filter((p) => p.key === 'kapu').length }); })()"""))
    assert r['first'] == {'paws': 'grab', 'kapu': 1}, r
    assert r['kapu'] >= 2, r   # a second pounce

def test_a_kitten_on_its_back_plays_with_the_hand_on_its_belly(b):
    # spec §1.5 (today's): a kitten rolls over at 60, to play; its belly rubbed 1.2 s — its back legs kick, 「カプッ」 — and it stays on its
    # back, playing again while the finger stays
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('ko1'); const w = watch(); NADE.run('mood', 61); const rolled = NADE.now();
      const kicks = []; new MutationObserver(() => kicks.push(document.querySelector('.nade-cat').classList.contains('nade-kick'))).observe(document.querySelector('.nade-cat'), { attributes: true, attributeFilter: ['class'] });
      const c = NADE.spot('belly'), s0 = NADE.run('stageXY', c[0], c[1]), sweep = along([s0[0] - 20, s0[0] + 20], s0[1]); P('pointerdown', ...sweep[0]);
      for (let k = 0; k < 26; k++) { (k % 2 ? sweep.slice().reverse() : sweep).forEach((p) => P('pointermove', ...p)); await wait(12); }   // rubbing, never still
      const played = NADE.now(); P('pointerup', ...sweep[0]); await wait(300);
      return JSON.stringify({ rolled, played, kapu: w.pops.filter((p) => p.key === 'kapu').length, kicked: kicks.includes(true) }); })()"""))
    assert r['rolled']['pose'] == 'belly' and r['rolled']['mood'] == 61, r   # its roll at 60
    assert r['kapu'] >= 1 and r['kicked'] and r['played']['pose'] == 'belly', r

def test_a_sleepy_cat_wakes_at_the_first_touch(b):
    # spec §1.5 (the sleepers): the tabby asleep on the crates (sleepy) opens with its eyes shut and 「すやすや」 up; the first touch
    # anywhere wakes it — 「ピクッ」, its eyes half open, すやすや gone, its mood 15; nothing said
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 12); await fresh('tora'); const s = spy(), w = watch(), asleep = NADE.now(), zz = [...document.querySelectorAll('.nade-pop.nade-stay')].map((e) => e.dataset.pop);
      touch('back'); const woke = NADE.now(); await wait(100);
      return JSON.stringify({ asleep, zz, woke, keys: w.pops.map((p) => p.key), zzAfter: document.querySelectorAll('.nade-pop.nade-stay').length, said: s.said }); })()"""))
    assert r['asleep']['eyes'] == 'shut' and r['asleep']['mood'] == 0 and r['zz'] == ['suya'], r
    assert r['woke']['eyes'] == 'half' and r['woke']['mood'] == 15 and r['zzAfter'] == 0 and 'piku' in r['keys'] and r['said'] == [], r

def test_part_names_rise_once_a_close_up(b):
    # spec §1.2, §1.6 (today's: once a close-up): the first touch on a part puts its name (TOWN.NADE.part) where the finger is, with its
    # Chinese under it while 中文 is on; never read out
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('kuro'); document.querySelector('.nade-zh-btn').click(); const w = watch(), s = spy();
      for (const z of ['head', 'chin', 'back', 'paw', 'head', 'chin', 'back', 'paw']) { touch(z); await wait(40); }
      await wait(200);
      return JSON.stringify({ labels: w.pops.filter((p) => /nade-label/.test(p.cls)), want: ['head', 'chin', 'back', 'paw'].map((z) => [plain(TOWN.NADE.part[z][0]), TOWN.NADE.part[z][1]]), said: s.said }); })()"""))
    assert [[l['text'], l['zh']] for l in r['labels']] == r['want'], (r['labels'], r['want'])   # each once, in turn, its Chinese under it
    assert all(l['zhShown'] for l in r['labels']), r['labels']
    assert r['said'] == [], r['said']   # never read out

def test_a_stroke_that_leaves_the_stage_or_is_cancelled_lets_go(b):
    # Review focus 1: a finger pressed on the stage, slid off the card and lifted over the page (or the stroke cancelled, as an iOS edge
    # swipe does) lets go — its ring gone, no stroke going on, and a finger then passing over the cat strokes nothing
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('kuro');
      const hand = () => { const h = document.querySelector('.nade-ring'); return Boolean(h && !h.hidden && getComputedStyle(h).display !== 'none'); };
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
      state.settings.ambientVol = 0; SND.volume(); await go('nekojima', 16); await fresh('kuro'); stroke('head', 3); const n = NADE.now(), loops = SND.loops();
      const h = SND.loop('purr-loop'); h.set(1); h.stop(); await wait(300);
      return JSON.stringify({ n, loops, after: SND.loops(), errs }); })()"""))
    assert r['n']['mood'] == 53 and abs(r['n']['purr'] - 23 / 70) < 0.01, r   # 20, 32, 44, 53 (half past 50)
    assert r['loops'] == 0 and r['after'] == 0 and r['errs'] == [], r

def test_five_rounds_of_petting_leave_nothing_running(b):
    # Review focus 5: opened, stroked to a purr and closed with 「またね」 five times — one card at a time, the purr loop on while it purrs;
    # then no card, no loop, no NADE timer, and no animation frame asked for by NADE over the next second
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const rounds = [];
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
    # spec §1.4: where a touch lands follows what is drawn — みかん's (sat at 20:00, in the loaf) tail held up (nothing of it left round its
    # front), its head turned (its ears with it, half as far), a paw out in a swat
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 20); await fresh('chatora'); const st = (c) => NADE.run('stageXY', c[0], c[1]), at = (p) => NADE.run('zoneAt', p);
      const tailMid = () => { const z = NADE_ART.zones('chatora', NADE.now()).tail; return z[Math.floor(z.length / 2)].slice(0, 2); };   // a point along it, halfway
      const low = tailMid(); NADE.run('tail', 'up'); const high = tailMid();
      const ear0 = st(NADE.spot('ear')); NADE.run('lean', 8); const ear1 = st(NADE.spot('ear'));
      const swatAt = NADE_ART.zones('chatora', Object.assign({}, NADE.now(), { paws: 'swat' })).paw[1].slice(0, 2), before = at(swatAt); NADE.run('paws', 'swat'); const after = at(swatAt);
      return JSON.stringify({ low, high, lowNow: at(low), highNow: at(high), ear0, ear1, ear1Now: at(ear1), before, after }); })()"""))
    assert r['lowNow'] != 'tail' and r['highNow'] == 'tail' and r['high'][1] < r['low'][1] - 40, r   # raised: up there, not round its front
    assert ((r['ear1'][0] - r['ear0'][0]) ** 2 + (r['ear1'][1] - r['ear0'][1]) ** 2) ** 0.5 > 5 and r['ear1Now'] == 'ear', r
    assert r['before'] != 'paw' and r['after'] == 'paw', r

# ======== 嚕貓 v2's touch and characters (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §1.4–1.6; Task 5) ========
# 猫島 on the tests' day: at 16:00 クロ, おもち, ミケ, ぎん and あずき awake at home, こてつ and ぶち sat, だいきち asleep on its crates, みかん
# curled up asleep; at noon クロ, おもち and ぶち curled up asleep, みかん belly-up at home; at 20:00 クロ and みかん sat

def test_a_natural_chin_rub_keeps_counting_while_the_head_leans(b):
    # spec §1.4 (B6): ミケ's chin (it loves it there; a small part: a stroke for every 30 units) rubbed to and fro over 56 units at 150 px a
    # second, 5 s of the finger's motion, at the card's own pace — its mood past 70, a stroke counted for every 30 units all along (none
    # lost as its head leans to the finger, nor as its chin lifts in bliss from 70), its head leaning as it goes
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('mike'); NADE.setPace(1);
      const tilts = [], travel = await rub(spotXY('chin'), 56, 150, 5, () => { tilts.push(NADE.now().tilt); });
      const n = NADE.now(); NADE.close('route'); return JSON.stringify({ n, travel, tilt: Math.max(...tilts.map(Math.abs)) }); })()""", pre=[("metrics", (390, 844, True))]))
    assert r['n']['mood'] > 70, r   # past 70
    assert r['travel'] > 600 and r['n']['strokes'] >= r['travel'] / 30 - 2, r   # a stroke for every 30 units of it (60-unit strokes, or travel lost on the way, fall short)
    assert r['tilt'] >= 1, r   # its head leant to the finger as it went

def test_a_small_cheek_rub_counts(b):
    # spec §1.4 (B6): a cheek is a small part — 30 units along it make a stroke: クロ's left cheek (it loves it there) given one 32-unit pass
    # goes up 12 (20 → 32; with 60-unit strokes it stayed at 20); from 52 (its head leaning to the finger from 50) a rub to and fro over 30
    # units, four passes, counts four (6 each, half of 12 past 50: 76), its head leant to the finger on the left
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('kuro'); const c = spotXY('cheek');
      drag([[c[0] - 16, c[1]], [c[0] + 16, c[1]]]); const one = NADE.now();
      await fresh('kuro'); NADE.run('mood', 52); const tilts = [], ps = way([[c[0] - 15, c[1]], [c[0] + 15, c[1]], [c[0] - 15, c[1]], [c[0] + 15, c[1]], [c[0] - 15, c[1]], [c[0] - 13, c[1]]]);
      P('pointerdown', ...ps[0]); ps.slice(1).forEach((p) => { P('pointermove', ...p); tilts.push(NADE.now().tilt); }); const four = NADE.now(); P('pointerup', ...ps[ps.length - 1]);
      NADE.close('route'); return JSON.stringify({ at: c, one, four, tilt: Math.min(...tilts) }); })()"""))
    assert r['at'][0] < 180, r   # the left cheek, as seen
    assert r['one']['mood'] == 32 and r['one']['strokes'] == 1, r['one']   # one pass of 32 units: a stroke
    assert r['four']['mood'] == 76 and r['four']['strokes'] == 4, r['four']   # four passes of 30: four strokes
    assert r['tilt'] < -1, r   # its head leant to the finger, on its left as seen, as it went

def test_marks_wait_one_and_a_half_seconds(b):
    # spec §1.4 (B8): クロ's head rubbed steadily (to and fro over 64 units at 500 px a second, at the card's own pace) — its mood is up at
    # once, but each mark waits 1.5 s after the one before: its hearts fill one at a time, 1.5 s or more apart, and it rolls onto its back no
    # sooner than about 6 s into the rub (and by 9.5 s, still rubbed)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('kuro'); NADE.setPace(1); const marks = [], t0 = performance.now(); let n0 = 0, belly = null, top = 0;
      new MutationObserver(() => { const n = NADE.now(); if (n && n.hearts !== n0) { n0 = n.hearts; marks.push([Math.round(performance.now() - t0), n.hearts]); } }).observe(document.querySelector('.nade-hearts'), { attributes: true });
      await rub(spotXY('head'), 64, 500, 9.5, () => { const n = NADE.now(); top = Math.max(top, n.mood); if (n.pose === 'belly') { belly = Math.round(performance.now() - t0); return false; } });
      NADE.close('route'); return JSON.stringify({ marks, belly, top }); })()""", pre=[("metrics", (390, 844, True))]))
    m = r['marks']
    assert [x[1] for x in m] == [1, 2, 3, 4, 5], m   # one at a time, none taken back meanwhile
    assert all(q[0] - p[0] >= 1450 for p, q in zip(m, m[1:])), m   # 1.5 s at least between two
    assert r['top'] == 100 and r['belly'] is not None and 5900 <= r['belly'] <= 9500, r   # on its back no sooner than about 6 s in

def test_back_and_chest_strokes_count_with_fur_direction(b):
    # spec §1.4, §1.5 (C3): the back is over the shoulders and down the sides of the body, all of it on the cat as drawn (each band inside
    # its body's outline: every cat, either pose); a stroke down a side goes with the fur (1.5 times), up it against (a half), out from the
    # middle with it (1.5 times) — クロ likes its back (8): two strokes down, 20 → 44; up, 20 → 28; みかん (sat at 20:00; it likes its back)
    # stroked outward once, 30 → 42. The chest, its bib: liked by a sweet cat (クロ: 20 → 28), neutral for a chatty one (ミケ: 20 → 23)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = { inside: {} };
      for (const id of Object.keys(NADE.CATS)) for (const pose of ['loaf', 'belly']) { NADE.close('route'); NADE.open(y(), id); NADE.run('pose', pose);
        const svg = document.querySelector('.nade-stage svg'), body = svg.querySelector('.nade-body > path'), m = body.getScreenCTM().inverse().multiply(svg.getScreenCTM());
        out.inside[id + ' ' + pose] = NADE_ART.zones(id, NADE.now()).back.map(([x, yy, rx, ry, a]) => { let off = 0; const t = a * Math.PI / 180;
          for (let k = 0; k < 360; k += 10) { const s = k * Math.PI / 180, u = rx * Math.cos(s), v = ry * Math.sin(s); if (!body.isPointInFill(new DOMPoint(x + u * Math.cos(t) - v * Math.sin(t), yy + u * Math.sin(t) + v * Math.cos(t)).matrixTransform(m))) off++; }
          return off; }); }
      await fresh('kuro'); stroke('back', 2, 1); out.down = NADE.now().mood; await fresh('kuro'); stroke('back', 2, -1); out.up = NADE.now().mood;
      await go('nekojima', 20); await fresh('chatora'); const c = spotXY('back'); out.ends = [NADE.run('zoneAt', [c[0] + 32, c[1]]), NADE.run('zoneAt', [c[0] - 32, c[1]]), c[0] < 180];
      drag([[c[0] + 32, c[1]], [c[0] - 32, c[1]]]); out.outward = NADE.now().mood;
      await go('nekojima', 16); await fresh('kuro'); stroke('chest', 1); out.sweet = NADE.now().mood; await fresh('mike'); stroke('chest', 1); out.chatty = NADE.now().mood;
      NADE.close('route'); return JSON.stringify(out); })()"""))
    assert len(r['inside']) == 26 and all(v == [0, 0] for v in r['inside'].values()), {k: v for k, v in r['inside'].items() if v != [0, 0]}   # on the cat as drawn
    assert r['down'] == 44 and r['up'] == 28, r   # with the fur 12 a stroke, against it 4
    assert r['ends'] == ['back', 'back', True] and r['outward'] == 42, r   # its left side stroked to the left: out from its middle, with the fur
    assert r['sweet'] == 28 and r['chatty'] == 23, r

def test_gin_warms_once_after_a_pause_and_its_eyes_do_not_follow(b):
    # spec §1.5 (B7, C6): ぎん (its card at a quarter of its pace) — its eyes never follow the finger (its pupils kept where its own glance has
    # them, wherever the finger goes); four strokes in a run (42), a pause of 3 s or more (its run begun again), then a stroke: it leans into
    # the finger (「スリスリ」, its head toward it), its mood up 10 for that stroke, then 「ツーン」 — its head turned away from the finger, its
    # eyes shut; another pause and stroke: no second lean-in (once a card), the stroke's own 8
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('hai'); NADE.setPace(0.25); const w = watch(), pup = () => [...document.querySelectorAll('.nade-cat .nade-pupil')].map((g) => g.getAttribute('transform'));
      const eyes0 = pup(); P('pointerdown', ...toC([330, 80])); way([[330, 80], [30, 80], [180, 30]]).slice(1).forEach((p) => P('pointermove', ...p));   // over the sky about its head: nothing stroked
      const moved = { pup: pup(), look: NADE.now().look, mood: NADE.now().mood }; P('pointerup', ...toC([180, 30]));
      stroke('head', 4); const four = NADE.now(); await wait(900); const before = NADE.now().mood; stroke('head', 1); const lean = NADE.now(); await Promise.resolve(); const leanKeys = w.pops.map((p) => p.key);
      await until(() => w.pops.some((p) => p.key === 'tsun'), 2000); await wait(30); const snub = Object.assign({ pup: pup() }, NADE.now());
      await wait(900); const before2 = NADE.now().mood; stroke('head', 1); const again = NADE.now(); await wait(100); const last = pup();
      NADE.close('route'); return JSON.stringify({ eyes0, moved, four, before, lean, leanKeys, snub, before2, again, keys: w.pops.map((p) => p.key), last }); })()"""))
    e0 = r['eyes0']
    assert len(e0) == 2 and r['moved']['pup'] == e0 and r['moved']['look'] == [7, 1] and r['moved']['mood'] == 10 and r['last'] == e0, r   # its own glance, wherever the finger is (and after its ツーン)
    assert r['four']['mood'] == 42 and not r['four']['leaving'], r['four']
    assert 30 <= r['before'] < 42 and r['lean']['mood'] == r['before'] + 10 and 'suri' in r['leanKeys'] and r['lean']['tilt'] > 0, r   # it leans into the finger (on its right), 10 up
    keys = r['keys']
    assert 'tsun' in keys and keys.index('tsun') > keys.index('suri') and r['snub']['tilt'] < 0 and r['snub']['eyes'] == 'shut', r   # then its head turned away, its eyes shut
    assert keys.count('suri') == 1 and r['again']['mood'] == r['before2'] + 8 and not r['again']['leaving'], r   # once a card

def test_gin_leaves_on_the_fifth_quick_stroke_not_after_a_pause(b):
    # spec §1.5 (B7): ぎん (at a quarter of its pace) walks off at the fifth stroke of a run — strokes less than 3 s apart; a pause of 3 s or
    # more begins the run again: four, a pause, four more — still here; one more — 「プイッ」 and off it goes. Its back, its tail and its belly
    # are dislikes (15 off, its ears flat: イカ耳) and it leaves only at 0, as the others: from 40 a touch on its back leaves it at 25, ears
    # flat, still here; its tail then, 10; its back again, 0 — off
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); await fresh('hai'); NADE.setPace(0.25); const w = watch();
      stroke('head', 4); const a = NADE.now(); await wait(900); stroke('head', 4); const b = NADE.now(); stroke('head', 1); const c = NADE.now(); await wait(0); const keys = w.pops.map((p) => p.key);
      await fresh('hai'); NADE.setPace(0.25); NADE.run('mood', 40); touch('back'); const d = NADE.now(); await wait(200); touch('tail'); const e = NADE.now(); await wait(200); touch('back'); const f = NADE.now();
      NADE.close('route'); return JSON.stringify({ a, b, c, keys, d, e, f }); })()"""))
    assert not r['a']['leaving'] and not r['b']['leaving'] and r['c']['leaving'], r   # never five in a run till the last
    assert r['keys'].count('pui') == 1, r['keys']
    assert r['d']['mood'] == 25 and r['d']['ears'] == 'flat' and not r['d']['leaving'], r['d']
    assert r['e']['mood'] == 10 and not r['e']['leaving'] and r['f']['mood'] == 0 and r['f']['leaving'], r

def test_a_curled_cat_opens_asleep_and_wakes_on_the_first_touch(b):
    # spec §1.5 (B2, C5; the ruling: asleep in the card when drawn asleep in the scene as the player saw it): クロ curled up asleep at noon,
    # tapped by a finger — its card opens asleep: its eyes shut, 「すやすや」 up and staying, its mood 0; the first touch wakes it with
    # 「ピクッ」 — its eyes half open, すやすや gone, its mood 15 and no lower as it is left (its floor). Sat at 20:00, the same cat opens awake
    # (its own eyes, no すやすや, its own 20). だいきち asleep at home on its crates (nj-asleep) opens asleep; its scene's drawing awake
    # (nj-asleep taken off), drowsy — not asleep (its eyes open, no すやすや) nor a sleeper as it begins (its 0): 15, and no lower (its mood
    # set to 20 falls back to 15 and stays). ゆず and なつ, asleep in their scenes, open asleep
    rec = """(async () => { const id = '%s'; await T3.until(() => NADE.now() && NADE.now().id === id, 4000); await T3.wait(80);
      return JSON.stringify({ now: NADE.now(), stay: [...document.querySelectorAll('.nade-pop.nade-stay')].map((e) => e.dataset.pop) }); })()"""
    wake = """(async () => { const w = PT.watch(); PT.touch('back'); const woke = NADE.now(); await T3.wait(400);
      const r = { woke, later: NADE.now(), keys: w.pops.map((p) => p.key), stay: document.querySelectorAll('.nade-pop.nade-stay').length }; NADE.close('route'); return JSON.stringify(r); })()"""
    to = lambda place, h, js='': "(async () => { NADE.close('route'); await T3.go('%s', %d); %s return 1; })()" % (place, h, js)
    shut = "(() => { NADE.close('route'); return 1; })()"
    steps = [("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", "(async () => { " + PETTING + T3 + " return 1; })()"),
             ("eval", to('nekojima', 12)), ("eval", "T3.pose('kuro')"), ("tap", "T3.aim('kuro')"), ("eval", rec % 'kuro'), ("eval", wake),
             ("eval", to('nekojima', 20)), ("eval", "T3.pose('kuro')"), ("tap", "T3.aim('kuro')"), ("eval", rec % 'kuro'), ("eval", shut),
             ("eval", to('nekojima', 12)), ("tap", "T3.aim('tora')"), ("eval", rec % 'tora'), ("eval", shut),
             ("eval", to('nekojima', 12, "T3.part('tora').querySelector('.nj-cat').classList.remove('nj-asleep');")), ("tap", "T3.aim('tora')"), ("eval", rec % 'tora'),
             ("eval", "(async () => { NADE.run('mood', 20); await T3.until(() => NADE.now().mood <= 15, 4000); await T3.wait(400); return NADE.now().mood; })()"), ("eval", shut),
             ("eval", to('sento', 12)), ("tap", "T3.aim('cat')"), ("eval", rec % 'sento'), ("eval", shut),
             ("eval", to('yudori', 12)), ("tap", "T3.aim('neko')"), ("eval", rec % 'yudori'), ("eval", shut)]
    o = [json.loads(x) if isinstance(x, str) and x[:1] == '{' else x for x in b.run(steps, timeout=120)]
    curled, woke, sat, awake, tora, drowsy, floor, sento, yudori = o[2], o[4], o[6], o[7], o[10], o[13], o[14], o[17], o[20]
    assert curled == 'curl' and o[3]['now']['eyes'] == 'shut' and o[3]['now']['asleep'] and o[3]['now']['mood'] == 0 and o[3]['stay'] == ['suya'], o[3]   # asleep, as in its scene
    assert woke['woke']['eyes'] == 'half' and woke['woke']['mood'] == 15 and 'piku' in woke['keys'] and woke['stay'] == 0 and woke['later']['mood'] == 15, woke
    assert sat == 'sit' and awake['now']['eyes'] == 'open' and not awake['now']['asleep'] and awake['now']['mood'] == 20 and awake['stay'] == [], awake
    assert tora['now']['eyes'] == 'shut' and tora['stay'] == ['suya'], tora
    assert drowsy['now']['eyes'] != 'shut' and not drowsy['now']['asleep'] and drowsy['stay'] == [] and drowsy['now']['mood'] == 15 and floor == 15, (drowsy, floor)   # drowsy: awake, at 15 and no lower
    for x in (sento, yudori):
        assert x['now']['eyes'] == 'shut' and x['stay'] == ['suya'], x

def test_mikan_at_home_opens_belly_up(b):
    # spec §1.5 (B3): みかん at its home spot (belly-up there in the scene at noon), tapped by a finger — its card opens with it on its back at
    # its roll mood (60: three hearts — 30, 50 and its roll), purring (「ゴロゴロ」 as it opens), the little hearts rising off its head as for
    # any cat past 50, and stays so as it is left (no lower than it opened at); sat at 20:00 it opens in the loaf at its own 30 — no heart,
    # no purr, none rising
    watch_ = """(() => { window.__pops = []; window.__floats = 0; if (!window.__mo) { window.__mo = new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.nodeType === 1 && e.dataset && e.dataset.pop) window.__pops.push(e.dataset.pop); if (e.nodeType === 1 && e.classList.contains('nade-heart')) window.__floats++; })));
      window.__mo.observe(document.body, { childList: true, subtree: true }); } return 1; })()"""
    rec = """(async () => { await T3.until(() => NADE.now() && NADE.now().id === 'chatora', 4000); await T3.wait(80); const first = NADE.now(); await T3.wait(600);
      const r = { pose: T3.pose('chatora'), first, later: NADE.now(), pops: window.__pops.slice(), floats: window.__floats }; NADE.close('route'); return JSON.stringify(r); })()"""
    steps = [("nav", URL), ("wait", READY), ("metrics", (390, 844, True)), ("eval", "(async () => { " + PETTING + T3 + " await T3.go('nekojima', 12); return 1; })()"),
             ("eval", watch_), ("tap", "T3.aim('chatora')"), ("eval", rec),
             ("eval", "(async () => { await T3.go('nekojima', 20); return 1; })()"), ("eval", watch_), ("tap", "T3.aim('chatora')"), ("eval", rec)]
    out = b.run(steps, timeout=90)
    home, sat = json.loads(out[2]), json.loads(out[5])
    f = home['first']
    assert home['pose'] == 'home' and f['pose'] == 'belly' and f['mood'] == 60 and f['hearts'] == 3 and f['purr'] > 0 and 'goro' in home['pops'], home
    assert home['later']['pose'] == 'belly' and home['later']['mood'] == 60 and home['floats'] >= 2, home   # it stays so, left be, its hearts rising
    f = sat['first']
    assert sat['pose'] == 'sit' and f['pose'] == 'loaf' and f['mood'] == 30 and f['hearts'] == 0 and f['purr'] == 0 and 'goro' not in sat['pops'] and sat['floats'] == 0, sat

def test_paws_by_character(b):
    # spec §1.5 (C4, B15), §1.6: the top of a paw touched (its name まえあし where the finger is), by character — クロ, relaxed at 50 or more,
    # turns it up, its pads showing; its pads pressed, にくきゅう and 「ぷにぷに」 as they squish (squished while the finger is on them, not
    # after); under 50 it pulls it back, 「サッ」 (neutral: its mood as it was); ミケ (chatty) swats, 「ペシッ」 — a dislike: 15 off, its ears
    # flat; a kitten (あずき, 25) grabs the finger and nips, 「カプッ」, and from 50 turns its paw up; ぎん pulls away, 「ツーン」 (its eyes
    # shut, its mood as it was)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {}, part = (w) => w.pops.filter((p) => /nade-label/.test(p.cls)).map((p) => p.text), pops = (w) => w.pops.filter((p) => /nade-pop/.test(p.cls)).map((p) => p.key);
      const one = async (id, mood) => { await fresh(id); if (mood) NADE.run('mood', mood); await wait(20); const w = watch(), m0 = NADE.now().mood; touch('paw'); const n = NADE.now(); await wait(20); return { w, m0, n }; };
      let x = await one('kuro', 52); const c = NADE.spot('pads'); if (c) P('pointerdown', ...c); const pressed = NADE.now(); await wait(20); if (c) P('pointerup', ...c); await wait(20);
      out.relaxed = { paws: x.n.paws, pads: Boolean(c), pressed: pressed.press, after: NADE.now().press, parts: part(x.w), pops: pops(x.w), m: [x.m0, x.n.mood] };
      x = await one('kuro'); out.shy = { paws: x.n.paws, parts: part(x.w), pops: pops(x.w), m: [x.m0, x.n.mood] };
      x = await one('mike'); out.chatty = { paws: x.n.paws, ears: x.n.ears, parts: part(x.w), pops: pops(x.w), m: [x.m0, x.n.mood] };
      x = await one('ko2'); out.kitten = { paws: x.n.paws, mouth: x.n.mouth, parts: part(x.w), pops: pops(x.w), m: [x.m0, x.n.mood] };
      x = await one('ko2', 52); out.kitten50 = { paws: x.n.paws, pops: pops(x.w) };
      x = await one('hai'); out.gin = { paws: x.n.paws, eyes: x.n.eyes, parts: part(x.w), pops: pops(x.w), m: [x.m0, x.n.mood] };
      NADE.close('route'); return JSON.stringify(out); })()"""))
    rx, shy, ch, kt, gin = r['relaxed'], r['shy'], r['chatty'], r['kitten'], r['gin']
    assert rx['paws'] == 'up' and rx['pads'] and rx['pressed'] is True and rx['after'] is False and 'puni' in rx['pops'] and rx['m'][0] == rx['m'][1], rx
    assert rx['parts'] == ['まえあし', 'にくきゅう'], rx['parts']
    assert shy['paws'] == 'rest' and 'sa' in shy['pops'] and shy['m'] == [20, 20] and shy['parts'] == ['まえあし'], shy
    assert ch['paws'] == 'swat' and ch['ears'] == 'flat' and 'peshi' in ch['pops'] and ch['m'] == [20, 5] and ch['parts'] == ['まえあし'], ch
    assert kt['paws'] == 'grab' and kt['mouth'] == 'bite' and 'kapu' in kt['pops'] and kt['m'] == [25, 25] and kt['parts'] == ['まえあし'], kt
    assert r['kitten50']['paws'] == 'up' and 'kapu' not in r['kitten50']['pops'], r['kitten50']
    assert gin['paws'] not in ('up', 'upR') and gin['eyes'] == 'shut' and 'tsun' in gin['pops'] and gin['m'] == [10, 10] and gin['parts'] == ['まえあし'], gin

def test_no_slow_blink_while_busy_and_leaving_looks_cross(b):
    # spec §1.5 (B9): from 70 a cat blinks slowly now and then (NADE.run('blink'): one asked for now) — never while it is busy (the trap's
    # grab and bite, a swat) nor with its ears flat: クロ at 90 blinks (so this can fail), its tail touched (ears flat) it does not, nor in the
    # trap's grab on its back; ミケ at 90 blinks, and not as it swats a finger on its paw. Walking off: its ears flat, a pout, its eyes away
    # from the finger — 「プイッ」 — and only then the walk off the stage (「スタスタ」)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {}, blink = () => { const ok = NADE.run('blink'); return [ok, NADE.now().eyes]; };
      await fresh('kuro'); NADE.run('mood', 90); out.calm = blink(); await wait(80);
      touch('tail'); out.flat = [NADE.now().ears].concat(blink()); await wait(200);
      NADE.setPace(0.5); NADE.run('mood', 100); const c = NADE.spot('belly'); P('pointerdown', ...c); await until(() => NADE.now().paws === 'grab', 2000); out.trap = [NADE.now().paws].concat(blink()); P('pointerup', ...c);
      await fresh('mike'); NADE.run('mood', 90); out.mike = blink(); await wait(80); touch('paw'); out.swat = [NADE.now().paws].concat(blink());
      await fresh('kuro'); const w = watch(), g = document.querySelector('.nade-cat'); touch('tail'); await wait(120); touch('tail'); await Promise.resolve();
      out.leaving = Object.assign({ walking: g.classList.contains('nade-leave'), keys: w.pops.map((p) => p.key) }, NADE.now()); await until(() => g.classList.contains('nade-leave'), 2000); await wait(20);
      out.walk = w.pops.map((p) => p.key); NADE.close('route'); return JSON.stringify(out); })()"""))
    assert r['calm'] == [True, 'blink'] and r['mike'] == [True, 'blink'], r   # calm, from 70: it does
    assert r['flat'][0] == 'flat' and r['flat'][1] is False and r['flat'][2] != 'blink', r['flat']
    assert r['trap'][0] == 'grab' and r['trap'][1] is False and r['trap'][2] != 'blink', r['trap']
    assert r['swat'][0] == 'swat' and r['swat'][1] is False and r['swat'][2] != 'blink', r['swat']
    lv = r['leaving']
    assert lv['leaving'] and lv['ears'] == 'flat' and lv['mouth'] == 'pout' and lv['eyes'] == 'side' and lv['look'][0] < -2, lv   # cross, its eyes away from the finger (on its tail, to the right)
    assert 'pui' in lv['keys'] and 'suta' not in lv['keys'] and not lv['walking'], lv   # プイッ first, not yet walking
    assert r['walk'].index('suta') > r['walk'].index('pui'), r['walk']   # then off it walks

def test_eyes_follow_the_finger(b):
    # spec §1.3: every cat's pupils follow the finger, up to 5 units — クロ under 50 (its head not yet turned to it): the finger to the right
    # of its head, they look right; taken round over its head to the left, left; up over its head, up — never past 5, the pupils drawn so;
    # the finger lifted, back to the middle; こてつ (a kitten) the same; ぎん's never (its own side glance kept). The finger only ever on the
    # sky about it (nothing stroked or touched: no sniff, no sneeze)
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {}, pup = () => [...document.querySelectorAll('.nade-cat .nade-pupil')].map((g) => (g.getAttribute('transform').match(/-?[\\d.]+/g) || []).map(Number));
      for (const id of ['kuro', 'ko1', 'hai']) { await fresh(id); const [hx, hy] = NADE_ART.head(id, NADE.now()), R = [340, hy - 40], L = [20, hy - 40], U = [hx, 30], o = {};
        P('pointerdown', ...toC(R)); o.right = [NADE.now().look, pup(), NADE.now().tilt, NADE.run('zoneAt', R)];
        way([R, [340, 30], [20, 30], L]).slice(1).forEach((p) => P('pointermove', ...p)); o.left = [NADE.now().look, pup(), NADE.now().mood];
        way([L, [20, 30], U]).slice(1).forEach((p) => P('pointermove', ...p)); o.up = [NADE.now().look, pup()];
        P('pointerup', ...toC(U)); o.lifted = [NADE.now().look, pup()]; out[id] = o; }
      NADE.close('route'); return JSON.stringify(out); })()"""))
    near = lambda p, q: abs(p[0] - q[0]) <= 0.06 and abs(p[1] - q[1]) <= 0.06
    for cid in ('kuro', 'ko1'):
        o = r[cid]
        for k in ('right', 'left', 'up', 'lifted'):
            look, pups = o[k][0], o[k][1]
            assert (look[0] ** 2 + look[1] ** 2) ** 0.5 <= 5.01 and len(pups) == 2 and all(near(p, look) for p in pups), (cid, k, o[k])   # never past 5, drawn so
        assert o['right'][0][0] > 2 and o['left'][0][0] < -2 and o['up'][0][1] < -2 and o['lifted'][0] == [0, 0], (cid, o)
    assert r['kuro']['right'][2] == 0 and r['kuro']['right'][3] is None and r['kuro']['left'][2] == 20, r['kuro']   # its head not turned under 50: its eyes alone (nothing touched)
    for k in ('right', 'left', 'up', 'lifted'):
        assert r['hai'][k][0] == [7, 1] and r['hai'][k][1] == [[7, 1], [7, 1]], (k, r['hai'][k])   # ぎん: its own glance

def test_purr_vibrates_where_supported(b):
    # spec §1.5: where the page can vibrate (navigator.vibrate, stubbed), while the cat purrs (0.3 or more) each stroke counted gives one 8 ms
    # tick, at most one in 150 ms — six strokes at once, one; three 200 ms apart, three; under 0.3, none; with motion reduced, none at all;
    # where there is no vibrate, none and nothing amiss (the strokes counted as ever)
    js = """(async () => { %s const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const calls = []; Object.defineProperty(navigator, 'vibrate', { configurable: true, writable: true, value: (ms) => { calls.push([performance.now(), ms]); return true; } });
      await go('nekojima', 16); await fresh('kuro'); NADE.run('mood', 60); const purr = NADE.now().purr; stroke('head', 6); const burst = calls.length;
      for (let i = 0; i < 3; i++) { await wait(200); stroke('head', 1); } const spaced = calls.length - burst, all = calls.slice();
      await fresh('kuro'); NADE.run('mood', 30); calls.length = 0; stroke('head', 1); const low = [calls.length, NADE.now().purr];
      Object.defineProperty(navigator, 'vibrate', { configurable: true, writable: true, value: undefined }); await fresh('kuro'); NADE.run('mood', 60); const m0 = NADE.now().mood; stroke('head', 2); const none = [m0, NADE.now().mood];
      NADE.close('route'); return JSON.stringify({ purr, burst, spaced, all, low, none, errs }); })()"""
    moving, still = json.loads(ev(b, js % (MOTION + PET))), json.loads(ev(b, js % (FRESH + PET)))
    m = moving
    assert m['purr'] >= 0.3 and m['burst'] == 1 and m['spaced'] == 3, m   # one a stroke while it purrs, at most one in 150 ms
    assert all(c[1] == 8 for c in m['all']) and all(q[0] - p[0] >= 149 for p, q in zip(m['all'], m['all'][1:])), m['all']
    assert m['low'][0] == 0 and m['low'][1] < 0.3, m['low']   # under 0.3: none
    assert m['none'][1] > m['none'][0] and m['errs'] == [], m   # no vibrate: none, the strokes still counted
    assert still['burst'] == 0 and still['spaced'] == 0 and still['errs'] == [], still   # motion reduced: none

# what each pop is for (spec §1.6): what the cat is at as it rises (NADE.now() then; cause: what the test did; kick, walk: the card's
# kick and walk-off going on)
POP_CAUSE = {
    'goro': lambda e: e['mood'] >= 30, 'uttori': lambda e: e['chin'] and e['cause'] == 'chin', 'fumi': lambda e: e['paws'] == 'knead',
    'suri': lambda e: e['mood'] >= 85 or e['id'] == 'hai', 'goron': lambda e: e['pose'] == 'belly',
    'kunkun': lambda e: e['cause'] in ('nose', 'treat'), 'kushun': lambda e: e['cause'] == 'nose', 'pero': lambda e: e['mouth'] == 'lick' and e['mood'] >= 85 and e['cause'] == 'rest',
    'piku': lambda e: e['ears'] in ('flickL', 'flickR') or (e['cause'] == 'wake' and e['eyes'] == 'half'), 'puni': lambda e: e['press'] and e['cause'] == 'pads',
    'sa': lambda e: e['cause'] == 'paw' and e['paws'] == 'rest' and e['mood'] < 50, 'peshi': lambda e: e['paws'] == 'swat', 'kapu': lambda e: e['paws'] == 'grab' or e['mouth'] == 'bite',
    'keri': lambda e: e['kick'], 'patan': lambda e: e['tail'] == 'thump', 'fuwaa': lambda e: e['mouth'] == 'yawn', 'suya': lambda e: e['eyes'] == 'shut' and e['asleep'],
    'tsun': lambda e: e['id'] == 'hai' and e['eyes'] == 'shut', 'pui': lambda e: e['leaving'] and not e['walk'], 'suta': lambda e: e['leaving'] and e['walk'],
    'nya': lambda e: e['id'] in ('mike', 'minato') and e['mouth'] == 'meow', 'mya': lambda e: e['id'] in ('ko1', 'ko2', 'ko3') and e['mouth'] == 'meow',
    'koten': lambda e: e['id'] == 'ko3' and e['cause'] == 'touch',
    'chirin': lambda e: (e['id'] == 'kominkan' and e['cause'] == 'strokes') or e['cause'] == 'ball',   # ちゃちゃ's bell; the ball batted (Task 4)
    'nuku': lambda e: e['id'] == 'sento' and e['cause'] == 'open', 'fuwa': lambda e: (e['id'] == 'shiro' and e['cause'] == 'strokes') or e['cause'] == 'brush',   # おもち's fur; the brush's tufts
    # the goods' (2026-12-03, spec §6.1): the treat licked (its tongue out), licked up, the finger moved off mid-lick; the box looked at (its
    # eyes wide), hopped into, sat in; あずき peeking up out of it; みかん stuck in it
    'perope': lambda e: e['cause'] == 'treat' and e['mouth'] == 'lick', 'perori': lambda e: e['cause'] == 'treat' and e['mouth'] == 'lick',
    'kyoton': lambda e: e['cause'] == 'treat' and e['mouth'] != 'lick', 'jiito': lambda e: e['cause'] == 'box' and e['eyes'] == 'wide',
    'pyon': lambda e: e['cause'] == 'box' and e['pose'] in ('box', 'boxhide', 'stuck'), 'suppori': lambda e: e['cause'] == 'box' and e['pose'] == 'box',
    'hyokko': lambda e: e['id'] == 'ko2' and e['pose'] == 'boxhide' and e['peek'], 'mugyu': lambda e: e['id'] == 'chatora' and e['pose'] == 'stuck',
    # Task 4's: the teaser — crouched (its rump wiggling), its paws up as it springs, missed (crouched again, its paws down), its paws on the
    # feathers, nibbling them, こてつ flopped after its fifth (on its back, its eyes shut: Ruling R16's own pop); the ball — thrown, in クロ's
    # mouth, dropped at the foot, おもち's fur puffed
    'furi': lambda e: e['cause'] == 'teaser' and e['pose'] == 'crouch', 'shu': lambda e: e['cause'] == 'teaser' and e['paws'] == 'pounce',
    'flop': lambda e: e['id'] == 'ko1' and e['cause'] == 'teaser' and e['pose'] == 'belly' and e['eyes'] == 'shut' and e['paws'] != 'knead',
    'suka': lambda e: e['cause'] == 'teaser' and e['pose'] == 'crouch' and e['paws'] == 'rest', 'pashi': lambda e: e['cause'] == 'teaser' and e['paws'] == 'grab',
    'kapukapu': lambda e: e['cause'] == 'teaser' and e['mouth'] == 'bite', 'korokoro': lambda e: e['cause'] == 'ball',
    'paku': lambda e: e['cause'] == 'ball' and e['mouth'] == 'ball', 'poto': lambda e: e['cause'] == 'ball' and e['id'] == 'kuro' and e['mouth'] != 'ball',
    'biku': lambda e: e['cause'] == 'ball' and e['fur'] == 'puff'}

def test_each_pop_fires_for_its_cause(b):
    # spec §1.6: every pop of the card's, each for its cause, as a learner brings it about (pointer events on the stage; NADE.run('mood') only
    # to set a mood strokes would take it to) — and never for anything else: ゴロゴロ as it starts purring (30); ふみふみ as it kneads (70);
    # スリスリ, its nuzzle (85); ゴロン as it rolls onto its back; the trap's カプッ and ケリケリ; パタンパタン, its tail thumping; ピクッ, an ear,
    # and a sleeper waking; くんくん at its nose, one time in five クシュン (Math.random held each way); ペロッ from 85, a finger resting on its
    # chin; サッ, a paw pulled back; ぷにぷに, its pads pressed; うっとり, its chin up in bliss; ニャー, a chatty cat's meow; ミャッ, a kitten's;
    # ペシッ, the chatty one's swat; a kitten's nip, カプッ; ツーン and プイッ, ぎん turning away (from its paw touched; walking off); スタスタ,
    # walking off; すやすや, asleep; ふわぁ, a yawn on waking (Math.random held low); こてん, ぶち's head tilt, for a part it likes (its head —
    # not as its tail or its paw is touched: a thump or a nip then); チリン, ちゃちゃ's bell (with its sound); ぬくぬく, ゆず as it opens
    # (beside its すやすや, not over it); ふわふわ, おもち's head and back. The goods' (2026-12-03, Task 3): the treat by the mouth — くんくん,
    # ペロペロ, きょとん (the finger moved mid-lick), ペロリ, and みかん's ゴロン after it —; the box — じーっ, ぴょん, すっぽり, あずき's ひょこっ,
    # みかん's ムギュッ. Task 4's: the teaser wiggled in reach of the paws — フリフリ, シュッ, then スカッ (pulled away as it springs) or パシッ and
    # カプカプ; こてつ's own こてん after five (flop: its eyes shut, not kneading) —; the brush's ふわふわ; the ball — コロコロ, チリン (ぶち), クロ's
    # パクッ and ポトッ, おもち's ビクッ
    r = json.loads(ev(b, "(async () => { " + PETTING + """ const log = [], R0 = Math.random, snd = spy(); let cause = '';
      new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.nodeType !== 1 || !e.dataset || !e.dataset.pop) return; const g = document.querySelector('.nade-cat'), q = e.getBoundingClientRect();
        log.push(Object.assign({ key: e.dataset.pop, cause, kick: g.classList.contains('nade-kick'), walk: g.classList.contains('nade-leave'), box: [q.left, q.top, q.right, q.bottom] }, NADE.now())); }))).observe(document.body, { childList: true, subtree: true });
      const open = async (id, place, h) => { cause = 'open'; NADE.close('route'); await go(place, h); NADE.open(y(), id); await until(() => card(), 2000); NADE.setPace(0.1); await wait(20); };
      await open('kuro', 'nekojima', 16); cause = 'strokes'; for (let i = 0; i < 60 && NADE.now().pose !== 'belly'; i++) { stroke('head', 1); await wait(30); }
      cause = 'trap'; let c = NADE.spot('belly'); P('pointerdown', ...c); await until(() => log.some((x) => x.key === 'keri'), 2000); await wait(20); P('pointerup', ...c); await wait(200);
      await open('kuro', 'nekojima', 16); cause = 'tail'; touch('tail'); await wait(100); cause = 'ear'; touch('ear'); await wait(100);
      cause = 'nose'; Math.random = () => 0.5; touch('nose'); await wait(150); Math.random = () => 0.05; touch('nose'); await wait(20); Math.random = R0; await wait(100);
      await open('kuro', 'nekojima', 16); cause = 'paw'; touch('paw'); await wait(120); cause = 'mood'; NADE.run('mood', 52); await wait(20); cause = 'paw'; touch('paw'); await wait(20);
      cause = 'pads'; c = NADE.spot('pads'); P('pointerdown', ...c); await wait(20); P('pointerup', ...c); await wait(20);
      cause = 'mood'; NADE.run('mood', 90); await wait(20); cause = 'rest'; c = NADE.spot('chin'); P('pointerdown', ...c); await until(() => log.some((x) => x.key === 'pero'), 2000); await wait(20); P('pointerup', ...c);
      await open('kuro', 'nekojima', 16); cause = 'mood'; NADE.run('mood', 72); await wait(20); cause = 'chin'; stroke('chin', 1); await wait(20);
      await open('mike', 'nekojima', 16); cause = 'mood'; NADE.run('mood', 52); await wait(20); cause = 'paw'; touch('paw'); await wait(20);
      await open('ko1', 'nekojima', 16); cause = 'mood'; NADE.run('mood', 52); await wait(20); await open('ko1', 'nekojima', 16); cause = 'paw'; touch('paw'); await wait(20);
      await open('hai', 'nekojima', 16); cause = 'paw'; touch('paw'); await wait(400); cause = 'strokes'; stroke('head', 5); await until(() => !card(), 3000);
      Math.random = () => 0.01; await open('tora', 'nekojima', 16); cause = 'wake'; touch('back'); await wait(250); Math.random = R0;
      await open('ko3', 'nekojima', 16); cause = 'tail'; touch('tail'); await wait(100); cause = 'paw'; touch('paw'); await wait(250); cause = 'touch'; touch('head'); await wait(20);
      await open('kominkan', 'kominkan', 12); cause = 'strokes'; const heard = snd.played.length; stroke('head', 1); await wait(20); const bell = snd.played.slice(heard).map((p) => [p[0], p[1] && p[1].rate]);
      await open('sento', 'sento', 12);
      await open('shiro', 'nekojima', 16); cause = 'strokes'; stroke('head', 1); await wait(200); stroke('back', 1); await wait(20);
      state.neko = defaultState().neko; state.neko.goods.hako = todayStr(); state.neko.treats.got[kotoDevice()] = 4; saveState();
      const lick = async (id, place, h, k) => { await open(id, place, h); cause = 'treat'; NADE.run('goods', 'take', 'oyatsu'); const t = PT.toC(PT.spotXY('chin')); P('pointerdown', ...t);
        if (k) { await until(() => log.some((x) => x.key === 'perope' && x.id === id), 3000); P('pointermove', t[0] + 26, t[1]); await until(() => log.some((x) => x.key === 'kyoton'), 2000); }
        await until(() => log.some((x) => x.key === (id === 'chatora' ? 'goron' : 'perori') && x.id === id), 5000); await wait(20); P('pointerup', ...t); };
      await lick('kuro', 'nekojima', 16, true); await lick('chatora', 'nekojima', 20);
      const box = async (id, h, key) => { await open(id, 'nekojima', h); cause = 'box'; NADE.run('goods', 'take', 'hako'); await until(() => log.some((x) => x.key === key && x.id === id), 4000); await wait(20); };
      await box('kuro', 16, 'suppori'); await box('ko2', 16, 'hyokko'); await box('chatora', 20, 'mugyu');
      ['jarashi', 'brush', 'ball'].forEach((g) => { state.neko.goods[g] = todayStr(); }); saveState();
      const tease = async (id, enough, pull) => { await open(id, 'nekojima', 16); cause = 'teaser'; NADE.run('goods', 'take', 'jarashi'); const f = [180, 300]; P('pointerdown', ...toC(f));
        const w = document.querySelector('.nade-goods .nade-wand'), off = [+w.dataset.x - f[0], +w.dataset.y - f[1]], to = (p) => P('pointermove', ...toC([p[0] - off[0], p[1] - off[1]]));
        if (pull) new MutationObserver((ms, o) => { if (log.some((x) => x.key === 'shu' && x.id === id)) { o.disconnect(); to([36, 96]); } }).observe(document.querySelector('.nade-pops'), { childList: true });
        for (let i = 0; i < 500 && !enough(); i++) { to([180 + (i % 2 ? 7 : -7), 398]); await wait(20); } P('pointerup', ...toC(f)); await wait(20); };
      await tease('kuro', () => log.some((x) => x.key === 'suka'), true); await tease('kuro', () => log.some((x) => x.key === 'kapukapu'));
      await tease('ko1', () => log.some((x) => x.key === 'flop' && x.id === 'ko1'));
      await open('kuro', 'nekojima', 16); cause = 'brush'; NADE.run('goods', 'take', 'brush'); stroke('back', 1); await wait(20);
      const roll = async (id, key) => { await open(id, 'nekojima', 16); cause = 'ball'; NADE.run('goods', 'take', 'ball'); const t = toC([290, 412]); P('pointerdown', ...t); P('pointerup', ...t);
        await until(() => log.some((x) => x.key === key && x.id === id), 4000); await wait(20); };
      await roll('ko3', 'chirin'); await roll('kuro', 'poto'); await roll('shiro', 'biku');
      NADE.close('route'); return JSON.stringify({ log, bell, keys: Object.keys(TOWN.NADE.pop) }); })()"""))
    YARD = ('gari', 'kaki', 'picha')   # (2026-12-05: the yard's cats' own — clawing, scratching, lapping — over the yard, never on the card)
    assert sorted(POP_CAUSE) == sorted(k for k in r['keys'] if k not in YARD), sorted(set(r['keys']) ^ set(POP_CAUSE) ^ set(YARD))   # every pop of TOWN.NADE has its cause here
    seen = {}
    for e in r['log']:
        seen.setdefault(e['key'], []).append(e)
    for k, ok in POP_CAUSE.items():
        assert seen.get(k), (k, 'never rose')
        bad = [{x: e.get(x) for x in ('id', 'cause', 'mood', 'eyes', 'ears', 'mouth', 'paws', 'pose', 'chin', 'press', 'leaving', 'walk', 'kick')} for e in seen[k] if not ok(e)]
        assert not bad, (k, 'rose for something else', bad[:3])
    assert {e['cause'] for e in seen['piku']} >= {'ear', 'wake'} and len(seen['fuwa']) >= 2, (seen['piku'], seen['fuwa'])   # an ear and waking; おもち's head and its back
    nose = [e for e in seen['kunkun'] if e['cause'] == 'nose']
    assert len(nose) == 1 and len(seen['kushun']) == 1, (seen['kunkun'], seen['kushun'])   # at its nose one sniff, one sneeze, by Math.random
    assert any(k == 'suzu' and abs(rate - 4 / 3) < 0.01 for k, rate in r['bell']), r['bell']   # ちゃちゃ's bell heard as well: the small bell, at its own pitch
    (zz,), (nk,) = [e['box'] for e in seen['suya'] if e['id'] == 'sento'], [e['box'] for e in seen['nuku']]
    assert not (zz[0] < nk[2] and nk[0] < zz[2] and zz[1] < nk[3] and nk[1] < zz[3]), (zz, nk)   # ぬくぬく beside すやすや, not over it

def test_walking_off_looks_away_from_the_finger_to_the_end(b):
    # spec §1.5 (B9; Task 5's review, fix round 1, 1 and 2): the touch that walks a cat off the first of its card — its eyes go away from that
    # finger, whichever side it is on: クロ at 10, its tail (on its right as seen) poked, looks to its left; ミケ at 10, its left paw touched (a
    # swat: a dislike), looks to its right; and its cross look — ears flat, a pout, its eyes away, its paws still — holds till it is gone
    # (nothing it held before, as the poke's flat ears, let run out on it). At half the card's pace
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {};
      const off = async (id, zone) => { await fresh(id); NADE.setPace(0.5); NADE.run('mood', 10); const c = spotXY(zone), hx = NADE_ART.head(id, NADE.now())[0], g = document.querySelector('.nade-cat'), seen = [];
        touch(zone); const first = NADE.now();
        while (card() && !g.classList.contains('nade-gone')) { const n = NADE.now(); if (n) seen.push([n.ears, n.mouth, n.eyes, n.paws, n.look[0]]); await wait(40); }
        await until(() => !card(), 3000); return { side: c[0] < hx ? 'L' : 'R', first, seen }; };
      out.kuro = await off('kuro', 'tail'); out.mike = await off('mike', 'paw');
      return JSON.stringify(out); })()"""))
    for cid, side in (('kuro', 'R'), ('mike', 'L')):
        x = r[cid]
        assert x['side'] == side and x['first']['leaving'] and x['first']['mood'] == 0, (cid, x['first'])   # the first touch walked it off
        away = (lambda v: v < -2) if side == 'R' else (lambda v: v > 2)
        assert away(x['first']['look'][0]), (cid, x['first']['look'])   # its eyes away from the finger
        assert len(x['seen']) >= 5 and all(e[:4] == ['flat', 'pout', 'side', 'rest'] and away(e[4]) for e in x['seen']), (cid, x['seen'])   # the same to the end

def test_the_same_pop_never_twice_at_once(b):
    # spec §1.2, §1.6 (Task 5's review, fix round 1: the controller's 12, the reviewer's 3 and 8): while a pop is up, the same one again puts
    # up nothing new — its cause still happens: one key asked for twice at once, one shown (the second: none); a sleeper's すやすや never
    # twice; クロ's tail poked twice quick — 30 off its mood, its ears flat, one パタンパタン up. ふみふみ as it starts kneading, not again as it
    # takes it up again after its paw was turned up a moment. ペロッ now and then while a finger rests on its chin, never two up at once
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {}, up = (k) => document.querySelectorAll(`.nade-pop[data-pop="${k}"]`).length;
      await fresh('kuro'); NADE.setPace(1000); const a = NADE.run('pop', 'goro', [260, 120]), b = NADE.run('pop', 'goro', [100, 120]); out.twice = [Boolean(a), b === null, up('goro')];
      await go('nekojima', 12); await fresh('tora'); NADE.setPace(1000); out.zz = [NADE.run('pop', 'suya', [250, 120], { stay: true }) === null, up('suya')];
      await go('nekojima', 16); await fresh('kuro'); NADE.setPace(0.25); NADE.run('mood', 60); touch('tail'); await wait(220); touch('tail'); await Promise.resolve();
      out.pokes = { mood: NADE.now().mood, ears: NADE.now().ears, up: up('patan') };
      await fresh('kuro'); NADE.setPace(0.25); let w = watch(); NADE.run('mood', 72); const knead0 = NADE.now().paws; touch('paw'); const paw = NADE.now().paws;
      await until(() => NADE.now().paws === 'knead', 3000); await wait(100); out.fumi = { knead0, paw, again: NADE.now().paws, n: w.pops.filter((p) => p.key === 'fumi').length };
      await fresh('kuro'); NADE.setPace(1); NADE.run('mood', 90); w = watch(); const c = NADE.spot('chin'); P('pointerdown', ...c); let most = 0; const t0 = performance.now();
      while (performance.now() - t0 < 3200) { most = Math.max(most, up('pero')); await wait(50); } P('pointerup', ...c);
      out.pero = { n: w.pops.filter((p) => p.key === 'pero').length, most };
      NADE.close('route'); return JSON.stringify(out); })()"""))
    assert r['twice'] == [True, True, 1], r['twice']   # the second asked for while the first is up: none
    assert r['zz'] == [True, 1], r['zz']   # すやすや never twice
    assert r['pokes'] == {'mood': 30, 'ears': 'flat', 'up': 1}, r['pokes']   # both pokes did what they do; one word for them
    f = r['fumi']
    assert f['knead0'] == 'knead' and f['paw'] == 'up' and f['again'] == 'knead' and f['n'] == 1, f   # kneading again after its paw: no second ふみふみ
    assert 1 <= r['pero']['n'] <= 2 and r['pero']['most'] == 1, r['pero']   # in 3.2 s, at 1.6 s at most: once or twice, never two up

def test_a_slip_off_a_part_under_three_tenths_of_a_second_keeps_its_way(b):
    # spec §1.4 (B6; Task 5's review, fix round 1, 10): the finger 40 units along クロ's crown, off it into the sky above (no part) and back,
    # then 24 more along it — back within 0.3 s, the way is kept: 64 units, a stroke (20 → 32); back after more than 0.3 s, it begins again:
    # 24, no stroke (20). The card at twice its own pace (its 0.3 s 0.6 s), the slips 0.1 s and 1.2 s
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {};
      const slip = async (ms) => { await fresh('kuro'); NADE.setPace(2); const [x, y, , ry] = NADE_ART.zones('kuro', NADE.now()).head[0], A = [x - 24, y], B = [x + 16, y], C = [x + 40, y], sky = [x + 16, y - ry - 30];
        const zs = [A, B, sky, C].map((p) => NADE.run('zoneAt', p)), ps = way([A, B]); P('pointerdown', ...ps[0]); ps.slice(1).forEach((p) => P('pointermove', ...p));
        P('pointermove', ...toC(sky)); await wait(ms); P('pointermove', ...toC(B)); way([B, C]).slice(1).forEach((p) => P('pointermove', ...p)); const n = NADE.now(); P('pointerup', ...toC(C));
        return { zs, mood: n.mood, strokes: n.strokes }; };
      out.quick = await slip(100); out.slow = await slip(1200); NADE.close('route'); return JSON.stringify(out); })()"""))
    for k in ('quick', 'slow'):
        assert r[k]['zs'] == ['head', 'head', None, 'head'], (k, r[k])   # along its crown, off it onto no part, back on it
    assert r['quick']['mood'] == 32 and r['quick']['strokes'] == 1, r['quick']   # back within 0.3 s: 40 and 24, a stroke
    assert r['slow']['mood'] == 20 and r['slow']['strokes'] == 0, r['slow']   # back after it: 24 alone, none

def test_a_stroke_across_the_heads_parts_goes_to_the_one_most_of_it_was_on(b):
    # spec §1.4 (B6; Task 5's review, fix round 1, 9 and 10): the head's parts are one part for a stroke's way, the stroke the part's most of it
    # was on — クロ (it loves its cheeks: 12; its nose neutral: 3): 20 units on its nose, over to its left cheek (the eyes' way between, no
    # part: not counted) and 15 along it — a stroke, its nose's (20 → 23); 12 on its nose and 22 along its cheek — its cheek's (20 → 32);
    # neither part alone has the 30 a stroke there needs. And the step from its crown onto its ear (parts next to each other) is counted in
    r = json.loads(ev(b, "(async () => { " + PETTING + """ await go('nekojima', 16); const out = {};
      const across = async (onNose, onCheek) => { await fresh('kuro'); const Z = NADE_ART.zones('kuro', NADE.now()), n0 = Z.nose[0], c0 = Z.cheek[0], y = n0[1], edge = c0[0] + c0[2] - 3;
        const pts = [[n0[0] + onNose / 2, y], [n0[0] - onNose / 2, y], [edge, y], [edge - onCheek, y]], zs = pts.map((p) => NADE.run('zoneAt', p));
        const ps = way(pts); P('pointerdown', ...ps[0]); ps.slice(1).forEach((p) => P('pointermove', ...p)); const n = NADE.now(); P('pointerup', ...ps[ps.length - 1]);
        return { zs, mood: n.mood, strokes: n.strokes }; };
      out.nose = await across(20, 15); out.cheek = await across(12, 22);
      await fresh('kuro'); NADE.setPace(1000); const yc = NADE_ART.zones('kuro', NADE.now()).head[0][1] - 8; let x = 200; while (x < 300 && NADE.run('zoneAt', [x + 1, yc]) === 'head') x++;
      const A = [x - 2, yc], B = [x + 6, yc], zs = [NADE.run('zoneAt', A), NADE.run('zoneAt', B)]; P('pointerdown', ...toC(A)); P('pointermove', ...toC(B)); out.step = { zs, tally: NADE.run('tally') }; P('pointerup', ...toC(B));
      NADE.close('route'); return JSON.stringify(out); })()"""))
    for k in ('nose', 'cheek'):
        assert r[k]['zs'] == ['nose', 'nose', 'cheek', 'cheek'], (k, r[k])
    assert r['nose']['mood'] == 23 and r['nose']['strokes'] == 1, r['nose']   # most of it on its nose: the nose's 3
    assert r['cheek']['mood'] == 32 and r['cheek']['strokes'] == 1, r['cheek']   # most of it on its cheek: the cheek's 12
    st = r['step']
    assert st['zs'] == ['head', 'ear'] and st['tally'] and abs(st['tally']['n'] - 8) < 0.01 and abs(st['tally']['by'].get('ear', 0) - 8) < 0.01, st   # the step onto its ear: 8 units in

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
      // ko1's own way as it walked it (strollNow: NEKO.route from where it was to its spot); ko2's over to where ko1 set off (follow: from where it sat)
      const way = NEKO.route(at0.ko1, NEKO.where('ko1')), near = NEKO.route(at0.ko2, at0.ko1);
      const stays = async (h, k) => { await go('nekojima', h); const p = NEKO.where('ko2'), s = send(k); await wait(2000); const q = NEKO.where('ko2'); return { s, moved: Math.hypot(q[0] - p[0], q[1] - p[1]), apart: Math.hypot(p[0] - NEKO.SPOTS.ko1[1][0], p[1] - NEKO.SPOTS.ko1[1][1]) }; };
      const toward = await stays(16, 0), far = await stays(12, 0.999);
      return JSON.stringify({ at0, began, track, way, near, toward, far, errs }); })()"""))
    dist = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5
    tr, at0 = r['track'], r['at0']
    assert r['began'] is True and dist(at0['ko1'], at0['ko2']) <= 70, r
    end_a, end_b = tr[-1]['a'], tr[-1]['b']
    off = next((x['t'] for x in tr if dist(x['b'], at0['ko2']) > 0.5), None)
    assert off is not None and 400 <= off <= 1500, off   # off half a second after it
    there_a = next(x['t'] for x in tr if x['pa'] != 'walk'); there_b = next((x['t'] for x in tr if x['t'] > off and x['pb'] != 'walk'), None)
    assert there_b is not None and there_b > there_a and tr[-1]['pb'] in ('sit', 'curl'), (there_a, there_b, tr[-1])   # there after it
    # the ways as they were walked (the points of each walk: NEKO.route, as strollNow and follow gave them) — ko1's, and ko2's over to where
    # ko1 set off and on along ko1's (2026-12-03: it joined ko1's way at the first sample within 3 px of where ko1 set off, which could still
    # be on its way over, up to 3 px off ko1's: 2.7–2.9 px now and then; ko2 itself never off its way); where a point lies along a way
    # (how far off it, how far along); how far along its way ko1 was at each sample
    def cum(w):
        s = [0.0]
        for u, v in zip(w, w[1:]): s.append(s[-1] + dist(u, v))
        return s
    def on(w, S):
        def along(p):
            best = (1e9, 0.0)
            for i, (u, v) in enumerate(zip(w, w[1:])):
                dx, dy = v[0] - u[0], v[1] - u[1]; L2 = dx * dx + dy * dy
                k = 0 if not L2 else max(0, min(1, ((p[0] - u[0]) * dx + (p[1] - u[1]) * dy) / L2)); e = dist(p, [u[0] + dx * k, u[1] + dy * k])
                if e < best[0] - 1e-9: best = (e, S[i] + L2 ** 0.5 * k)
            return best
        return along
    way, near = r['way'], r['near']
    S = cum(way); along = on(way, S); whole = near + way[1:]; ko2 = on(whole, cum(whole)); over = cum(near)[-1]
    assert way[0] == at0['ko1'] and way[-1] == end_a and max(along(x['a'])[0] for x in tr) <= 0.5, (way, end_a)   # ko1 went that way, there
    assert near[0] == at0['ko2'] and near[-1] == at0['ko1'] and max(ko2(x['b'])[0] for x in tr) <= 0.5, max(ko2(x['b'])[0] for x in tr)   # ko2 only ever on its own way
    A = [along(x['a'])[1] for x in tr]
    joined = next((i for i, x in enumerate(tr) if ko2(x['b'])[1] >= over - 0.01), None)
    assert joined is not None, [x['b'] for x in tr][:40]   # to where ko1 set off (its way over ends there) …
    assert max(along(x['b'])[0] for x in tr[joined:]) <= 2.5, max(along(x['b'])[0] for x in tr[joined:])   # … and on along its own way
    s_end = along(end_b)[1]
    for i, x in enumerate(tr):
        if x['pa'] != 'walk': continue
        mine = (dist(x['b'], at0['ko1']) + s_end) if i < joined else s_end - along(x['b'])[1]   # ko2's way left (to where ko1 set off, at the least)
        assert mine > S[-1] - A[i], (i, x, mine, S[-1] - A[i])   # farther from its end than ko1 from its own
        assert dist(x['b'], end_a) > dist(x['a'], end_a), (i, x)   # farther from ko1's end than ko1 …
        if i >= joined: assert A[i] - along(x['b'])[1] >= 35, (i, x, A[i] - along(x['b'])[1])   # … never nearer it along its way than 35 px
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
        left = true; location.hash = '#/harbor'; await until(() => !old.isConnected, 3000); await wait(30); const pending = { timers: timers.size, frames: frames.size };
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
    # doing unasked (every other cat held busy, NEKO at a tenth of its pace) and its answer to 「またね」 (a finger's tap) are an ear
    # flicked, its tail's tip twitched or a resettle, a soft purr at most: no meow (sound or word), none of the pounce, the tumble, the
    # roll, the stretch or the yawn — drawn so (what moves: no pounce, tumble, roll, stretch, yawn nor open mouth). Tapped by a finger,
    # its card opens at once: no greeting in the scene at all (v2 §1.1)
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
          const a = { pose: T3.pose(id), cls: [...p.classList], snd: r.snd.slice(), cat: an('.nj-cat'), head: an('.nj-head'), mouth: an('.nj-mo'), body: an('.nj-body'), ear: an('.nj-ear'), tail: an('.nj-tail') };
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
        cls = {f.split('.', 1)[1].split('@')[0] for f in idle['fx']}
        assert cls and cls <= {'nj-flick', 'nj-twitch', 'nj-settle'} and not cls & HOME_DOINGS, (cid, 'idle', idle)
        assert 'meow' not in idle['snd'] and set(idle['snd']) <= {'purr'}, (cid, 'idle', idle)
        assert g['open'] and g['pose'] == 'curl' and g['fx'] == [] and g['snd'] == [] and g['pops'] == [], (cid, g)   # tapped: its card at once, no greeting in the scene (v2 §1.1)
        assert a['pose'] == 'curl' and len(a['cls']) == 1 and a['cls'][0] in ('nj-flick', 'nj-twitch', 'nj-settle') and 'meow' not in a['snd'] and set(a['snd']) <= {'purr'}, (cid, a)   # 「またね」: a curled one's stir (Task 3's hand-off 1)
        part, anim = {'nj-flick': ('ear', 'njEarFlick'), 'nj-twitch': ('tail', 'njTwitch'), 'nj-settle': ('cat', 'njSettle')}[a['cls'][0]]
        assert not set(a['cat'] + a['head'] + a['mouth'] + a['body']) & HOME_MOVES and anim in a[part], (cid, a)   # drawn as that stir, nothing of a home doing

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
    # 猫島 (beside()), not onto it: there what is drawn of him covers at most a tenth of the cat's button, and he is within 90 px of it, so
    # its answer to 「またね」 is seen; its close-up opens as he gets there (v2 §1.1)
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
        assert x['at'] == x['go'] and x['opened'], (place, x)   # there, and its close-up open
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
    # ruling 2 (B1): ゆず on 月の湯's bench and なつ on ゆかた屋's step sleep in their scenes — as they answer a close-up's 「またね」 (NADE plays
    # their PLACE_USE's sound) a purr at most, never a meow; tapped, no word over them (their card at once, v2 §1.1)
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const out = {};
      for (const [place, id] of [['sento', 'cat'], ['yudori', 'neko']]) { const t = PLACE_USE[place].find((q) => q.id === id); out[place] = { snd: useSound(place, t), say: t.say || null, card: t.card || null }; }
      return JSON.stringify(out); })()"""))
    for place, x in r.items():
        assert x['snd'] == ['purr'] and x['say'] is None and x['card'], (place, x)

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
