"""2026-12-03 (docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §4.3, §6.1; Task 3 of the plan): the 嚕貓 card's tray
of the goods the hero has (NADE_GOODS, js/71z_nade_goods.js) — a slot a kept good and the treats with their count, between the stage and the
foot (a phone held sideways: the middle of the right column), none without goods; a slot tapped takes its good (lit), tapped again puts it
back, another swaps; the treat greyed with 「あした」 once this cat has had its treat today — and three of the goods' plays, each cat's
reactions by its 最愛 and dislike (mood +20 / +10 / −10; the treat +15, +25 for a cat whose 最愛 it is): the treat held still by the mouth
(くんくん, ペロペロ, about 3 s, ペロリ; moved over 12 px: きょとん, the lick waits), the box set down (じーっ, ぴょん, すっぽり — ぎん's ツーン
first, あずき's peeks, みかん stuck), the zabuton (ふみふみ, すやすや; だいきち's 10 s untouched, こてつ's ケリケリ); with motion reduced
every play still happens and counts.
Task 4: the other three — the teaser in the hand (wiggled in reach of the paws about 1 s: the crouch, フリフリ, シュッ; pulled away in the
0.4 s before it lands: スカッ, else パシッ and カプカプ; こてつ's こてん after five; だいきち's ふぁ〜, ぎん's ツーン), the brush (strokes with the
fur lift tufts, ふわふわ, four a brushing and a 毛玉; one against the fur a dislike; ミケ's ペシッ, あずき's カプッ) and the bell ball (thrown
with コロコロ and its bell, chased and batted, チリン; ミケ on and on; クロ's fetch, パクッ and ポトッ; おもち's ビクッ, its fur puffed)."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
from test_nade import FRESH, MOTION, PET, MID
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8843
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"
SHOTS = os.environ.get('NADE_SHOTS')   # a folder: the reviewer's pictures saved there as the tests run

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)], timeout=120)[-1]

# the goods had (window.NG): own(goods, treats, fed) — a fresh state.neko with these kept goods, this many treats held and these cats fed
# today; a slot, the tray's slots as they show (lit, greyed, the treat's count, its あした and 明天), a good taken (as its slot tapped), the
# session's counts; clock(): the pops as they rise, each with its time (ms) and NADE.now() then; at(log, key, i): the i-th one's time
GOODS = """
  const own = (goods = [], treats = 0, fed = []) => { state.neko = defaultState().neko; goods.forEach((g) => { state.neko.goods[g] = todayStr(); });
    if (treats) state.neko.treats.got[kotoDevice()] = treats; fed.forEach((c) => { state.neko.fed[c] = todayStr(); }); saveState(); };
  const slot = (id) => document.querySelector(`.nade-slot[data-good="${id}"]`), take = (id) => NADE.run('goods', 'take', id), sess = () => NADE.run('goods', 'session');
  const shown = (e) => Boolean(e) && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0;
  const slots = () => [...document.querySelectorAll('.nade-tray .nade-slot')].map((b) => { const t = b.querySelector('.nade-tmr'), z = t && t.querySelector('small'), r = b.getBoundingClientRect();
    return { id: b.dataset.good, on: b.getAttribute('aria-pressed') === 'true', off: b.disabled, n: (b.querySelector('.nade-n') || {}).textContent || '', tmr: shown(t) ? text(t.querySelector('b')) : '',
      zh: shown(z) ? z.textContent : '', pic: (b.querySelector('svg.pic') || { dataset: {} }).dataset.good || '', w: r.width, h: r.height }; });
  const clock = () => { const r = [], t0 = performance.now(); new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => {
    if (e.nodeType === 1 && e.dataset && e.dataset.pop) r.push(Object.assign({ key: e.dataset.pop, t: Math.round(performance.now() - t0) }, NADE.now())); }))).observe(document.querySelector('.nade-pops'), { childList: true }); return r; };
  const at = (r, k, i = 0) => { const x = r.filter((e) => e.key === k)[i]; return x ? x.t : null; };
  const props = () => document.querySelectorAll('.nade-stage .nade-goods .nade-prop').length;
  const onStage = () => { const p = document.querySelector('.nade-stage .nade-goods .nade-prop'), s = document.querySelector('.nade-stage').getBoundingClientRect(), r = p && p.getBoundingClientRect();   // a good set down: on the stage
    return Boolean(r) && r.width > 20 && r.left >= s.left - 1 && r.right <= s.right + 1 && r.top >= s.top - 1 && r.bottom <= s.bottom + 1; };
  const press = (el) => { const q = el.getBoundingClientRect(), hit = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2);   // a finger's tap at its middle
    if (!hit || !el.contains(hit)) throw new Error('a finger at its middle lands on ' + (hit ? hit.tagName + '.' + hit.getAttribute('class') : 'nothing')); hit.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window })); };
  const inCat = () => ({ box: Boolean(document.querySelector('.nade-cat .nade-box')), cushion: Boolean(document.querySelector('.nade-cat .nade-cushion')) });   // a good drawn in the cat
  // Task 4's: the teaser's feathers (its wand's tip, stage units), the ball where it lies (none while carried); trail(): the cat's states as
  // they change, each with its time (performance.now()); onPop(key, f): f() as that pop rises — before any timer after it (a MutationObserver's
  // turn comes first); tapAt(pt): a finger's tap on the stage at pt
  const tip = () => { const w = document.querySelector('.nade-stage .nade-goods .nade-wand'); return w ? [+w.dataset.x, +w.dataset.y] : null; };
  const ballAt = () => { const e = document.querySelector('.nade-stage .nade-goods .nade-ball'); return e ? [+e.dataset.x, +e.dataset.y] : null; };
  const trail = () => { const r = []; new MutationObserver(() => { const n = NADE.now(), l = r[r.length - 1]; if (n && (!l || ['pose', 'paws', 'mouth', 'eyes', 'fur'].some((k) => l[k] !== n[k]))) r.push(Object.assign({ t: performance.now() }, n)); })
    .observe(document.querySelector('.nade-cat'), { attributes: true, childList: true }); return r; };
  const onPop = (key, f) => { const o = new MutationObserver((ms) => { if (ms.some((m) => [...m.addedNodes].some((e) => e.dataset && e.dataset.pop === key))) { o.disconnect(); f(); } }); o.observe(document.querySelector('.nade-pops'), { childList: true }); };
  const tapAt = (pt) => { const c = PT.toC(pt); PT.P('pointerdown', ...c); PT.P('pointerup', ...c); };
  // the teaser in the hand: the finger down at the stage's [180, 300], the feathers' offset from it read off the wand; to(pt): the feathers
  // moved to pt; wiggle(pt, done): to and fro about pt (7 units each way) every 25 ms till done() (ms at most); lift: the finger up
  const grip = () => { const f = [180, 300]; PT.P('pointerdown', ...PT.toC(f)); const t = tip(), off = t ? [t[0] - f[0], t[1] - f[1]] : [0, 0]; let last = f;
    const to = (pt) => { last = [pt[0] - off[0], pt[1] - off[1]]; PT.P('pointermove', ...PT.toC(last)); };
    const wiggle = async (pt, done, ms = 8000) => { const t0 = performance.now(); let i = 0; while (!done() && performance.now() - t0 < ms) { to([pt[0] + (i++ % 2 ? 7 : -7), pt[1]]); await wait(25); } return done(); };
    return { off, to, wiggle, lift: () => PT.P('pointerup', ...PT.toC(last)) }; };
  window.NG = { own, slot, take, sess, slots, clock, at, props, onStage, press, inCat, tip, ballAt, trail, onPop, tapAt, grip };
"""
KITTED = FRESH + PET + GOODS    # motion reduced (as test_nade.py's FRESH)
MOVING = MOTION + PET + GOODS   # with motion as the page has it
EMPTY = {'plays': {}, 'pounce': 0, 'fetch': 0, 'brushings': 0, 'peeks': 0, 'still10': False}
ALL = ['jarashi', 'brush', 'hako', 'zabuton', 'ball']
ORDER = ['oyatsu', 'jarashi', 'brush', 'hako', 'zabuton', 'ball']   # NK.GOODS's

def test_no_tray_without_goods(b):
    # spec §6.1: hidden when the hero has none — no tray, the foot right under the stage, nothing held, the session's counts at none; a cat
    # fed today with no treats held, still none; and opening its card makes the cat's bond record (Ruling R10: NK.saw — met in a card)
    r = json.loads(ev(b, "(async () => { " + KITTED + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      await go('nekojima', 16); own(); const before = Boolean(state.neko.bond.kuro); await fresh('kuro');
      const a = { tray: Boolean(document.querySelector('.nade-tray')), held: NADE_GOODS.held(), sess: sess(), bond: Boolean(state.neko.bond.kuro), next: document.querySelector('.nade-stage').nextElementSibling.className };
      own([], 0, ['mike']); await fresh('mike'); const b2 = { tray: Boolean(document.querySelector('.nade-tray')), bond: Boolean(state.neko.bond.mike) };
      NADE.close('route'); return JSON.stringify({ before, a, b2, errs }); })()"""))
    assert r['before'] is False and r['a']['bond'] is True and r['b2']['bond'] is True, r   # R10: met in a card
    assert r['a'] == {'tray': False, 'held': None, 'sess': EMPTY, 'bond': True, 'next': 'nade-foot'}, r['a']
    assert r['b2']['tray'] is False and r['errs'] == [], r

def test_the_tray_shows_the_goods(b):
    # spec §6.1: a slot a kept good and the treats with their count, in the goods' order (NK.GOODS), each its picture (NK.pic) and at least
    # 44 × 44; a slot tapped (a finger's tap at its middle) takes its good — lit —, another swaps, tapped again it is put back; with fewer
    # goods fewer slots; the treat greyed with 「あした」 (明天 with 中文 on) once this cat has had its treat today, and a tap on it takes
    # nothing; 「またね」 with a good out puts it back and closes as ever
    look = "(async () => { await new Promise((q) => setTimeout(q, 80)); return JSON.stringify({ slots: NG.slots(), held: NADE_GOODS.held(), card: Boolean(document.querySelector('.nade-card')) }); })()"
    tap = lambda g: ("tap", "mid('.nade-slot[data-good=\"%s\"]')" % g)
    steps = [("nav", URL), ("wait", READY), ("metrics", (390, 844, True)),
             ("eval", "(async () => { " + KITTED + MID + " await go('nekojima', 16); own(" + json.dumps(ALL) + ", 3); await fresh('kuro'); return 1; })()"),
             ("eval", look), tap('hako'), ("eval", look), tap('zabuton'), ("eval", look), tap('zabuton'), ("eval", look),
             ("eval", "(async () => { NG.own(['hako', 'zabuton'], 2, ['kuro']); await PT.fresh('kuro'); return 1; })()"), ("eval", look), tap('oyatsu'), ("eval", look),
             ("tap", "mid('.nade-zh-btn')"), ("eval", look), ("eval", "(() => { NG.take('hako'); return 1; })()"), ("eval", look), ("tap", "mid('.nade-ok')"), ("eval", look)]
    out = b.run(steps, timeout=120)
    first, hako, swap, back, few, greyTap, zh, out_, bye = [json.loads(out[i]) for i in (1, 2, 3, 4, 6, 7, 8, 10, 11)]
    s = first['slots']
    assert [x['id'] for x in s] == ORDER and [x['pic'] for x in s] == ORDER, s   # all six, in order, each its picture
    assert s[0]['n'] == '3' and all(x['n'] == '' for x in s[1:]) and not any(x['on'] or x['off'] or x['tmr'] for x in s), s   # the treats' count
    assert all(x['w'] >= 44 and x['h'] >= 44 for x in s) and first['held'] is None, s
    assert hako['held'] == 'hako' and [x['id'] for x in hako['slots'] if x['on']] == ['hako'], hako   # taken: lit
    assert swap['held'] == 'zabuton' and [x['id'] for x in swap['slots'] if x['on']] == ['zabuton'], swap   # another: swapped
    assert back['held'] is None and not any(x['on'] for x in back['slots']), back   # tapped again: put back
    assert [x['id'] for x in few['slots']] == ['oyatsu', 'hako', 'zabuton'], few
    t = few['slots'][0]
    assert t['off'] and t['tmr'] == 'あした' and t['zh'] == '' and t['n'] == '2', t   # fed today: greyed, あした
    assert greyTap['held'] is None and not greyTap['slots'][0]['on'], greyTap   # a tap takes nothing
    assert zh['slots'][0]['zh'] == '明天', zh['slots'][0]
    assert out_['held'] == 'hako', out_
    assert bye['card'] is False and bye['held'] is None, bye   # またね: put back, closed

def test_the_tray_fits_every_size(b):
    # Review Focus 3 (spec §6.1): at the eight sizes, with all six goods (the treat greyed: あした) — しお's card (the longest title) — the
    # title, the whole stage, the tray (each slot ≥ 44 × 44), the hearts, 中文 and 「またね」 are in view from the start, 中文 off and on,
    # with nothing scrolling (the page sideways, the card at all); upright the tray between the stage and the foot, a phone held sideways
    # (844 × 390) the tray in the right column between the title and the foot
    sizes = [(320, 568, True), (360, 640, True), (375, 667, True), (390, 844, True), (430, 932, True), (768, 1024, False), (1280, 800, False), (844, 390, True)]
    measure = """(async () => { await new Promise((q) => setTimeout(q, 80)); const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map((v) => Math.round(v * 10) / 10); }, q = (s) => R(document.querySelector(s));
      const c = document.querySelector('.nade-card'); return JSON.stringify({ vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, title: q('.nade-title'), stage: q('.nade-stage'), tray: q('.nade-tray'),
        slots: [...document.querySelectorAll('.nade-slot')].map(R), zh: q('.nade-zh-btn'), hearts: q('.nade-hearts'), ok: q('.nade-ok'), foot: q('.nade-foot'), tmr: NG.slots()[0], scroll: [c.scrollHeight - c.clientHeight, c.scrollWidth - c.clientWidth] }); })()"""
    opened = "(async () => { NADE.close('route'); NADE.open(document.querySelector('#view .yard'), 'minato'); await new Promise((q) => setTimeout(q, 200)); return 1; })()"
    steps = [("nav", URL), ("wait", READY), ("eval", "(async () => { " + KITTED + MID + " await go('harbor', 12); own(" + json.dumps(ALL) + ", 4, ['minato']); return 1; })()")]
    for w, h, mobile in sizes:
        steps += [("metrics", (w, h, mobile)), ("eval", opened), ("eval", measure), ("tap", "mid('.nade-zh-btn')"), ("eval", measure)]
    out = b.run(steps, timeout=150)
    inside = lambda x, r: r and r[0] >= -0.5 and r[1] >= -0.5 and r[2] <= x['vw'] + 0.5 and r[3] <= x['vh'] + 0.5
    for i, (w, h, _) in enumerate(sizes):
        first, on = json.loads(out[2 + 3 * i]), json.loads(out[3 + 3 * i])
        assert on['tmr']['zh'] == '明天' and first['tmr']['zh'] == '' and first['tmr']['tmr'] == 'あした', (w, h, first['tmr'], on['tmr'])   # the 中文 pill took the tap
        for x in (first, on):
            assert x['vw'] == w and x['sw'] <= w and max(x['scroll']) <= 1, (w, h, 'nothing scrolls', x)
            for k in ('title', 'stage', 'tray', 'zh', 'hearts', 'ok'):
                assert inside(x, x[k]), (w, h, k, 'in view', x)
            assert len(x['slots']) == 6 and all(inside(x, s) and s[2] - s[0] >= 44 and s[3] - s[1] >= 44 for s in x['slots']), (w, h, x['slots'])
            if (w, h) == (844, 390):
                assert x['tray'][0] >= x['stage'][2] - 0.5 and x['tray'][1] >= x['title'][3] - 0.5 and x['tray'][3] <= x['foot'][1] + 0.5, (w, h, 'the right column\'s middle', x)
            else:
                assert x['tray'][1] >= x['stage'][3] - 0.5 and x['tray'][3] <= x['foot'][1] + 0.5, (w, h, 'between the stage and the foot', x)

def test_a_treat(b):
    # spec §6.1, §4.3: the stick held still by the mouth — くんくん, then ペロペロ (its tongue out), and about 3 s of licking on ペロリ: one
    # treat used, its treat today given (NK.fedToday), the slot greyed with あした, nothing held, a play (+15: クロ 20 → 35), the treat tried;
    # moved under 12 px it licks on, over 12 px mid-lick: きょとん and the lick waits — held still again it licks what was left; みかん
    # rolls belly-up after it (ゴロン; +25, its 最愛 found), しお has +25 and stays sat; a sleeper is woken by it (ピクッ) and the play goes on
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const K = 0.25, out = {}, R0 = Math.random; await go('nekojima', 16); own([], 6);
      const lick = async (id, k = K) => { await fresh(id); NADE.setPace(k); const L = clock(), m0 = NADE.now(); take('oyatsu'); const lit = slots()[0].on, c = PT.toC(PT.spotXY('chin')); PT.P('pointerdown', ...c); return { L, m0, lit, c }; };
      let x = await lick('kuro'); const t0 = NK.treats(); await until(() => at(x.L, 'perori') !== null, 8000); await wait(30); PT.P('pointerup', ...x.c); await wait(30);
      out.kuro = { m0: x.m0, lit: x.lit, keys: x.L.map((e) => e.key), t: ['kunkun', 'perope', 'perori'].map((k) => at(x.L, k)), licking: (x.L.find((e) => e.key === 'perope') || {}).mouth,
        after: NADE.now(), slot: slots()[0], held: NADE_GOODS.held(), treats: [t0, NK.treats()], fed: NK.fedToday('kuro'), sess: sess(), tried: state.neko.bond.kuro.tried.slice(), stick: document.querySelectorAll('.nade-goods .nade-stick').length };
      x = await lick('mike', 0.5); await until(() => at(x.L, 'perope') !== null, 8000); await wait(600);
      PT.P('pointermove', x.c[0] + 5, x.c[1] + 3); await wait(80); const jig = { kyoton: at(x.L, 'kyoton'), mouth: NADE.now().mouth };
      for (let i = 0; i < 4; i++) { PT.P('pointermove', x.c[0] + (i % 2 ? 5 : 27), x.c[1] + 3); await wait(160); }
      const moved = { kyoton: at(x.L, 'kyoton'), mouth: NADE.now().mouth, perori: at(x.L, 'perori') };
      await until(() => at(x.L, 'perori') !== null, 8000); PT.P('pointerup', x.c[0] + 5, x.c[1] + 3);
      out.mike = { jig, moved, perope: x.L.filter((e) => e.key === 'perope').map((e) => e.t), perori: at(x.L, 'perori'), sess: sess() };
      await go('nekojima', 20); x = await lick('chatora'); await until(() => at(x.L, 'goron') !== null, 8000); PT.P('pointerup', ...x.c); await wait(30);
      out.mikan = { m0: x.m0, keys: x.L.map((e) => e.key), goron: x.L.find((e) => e.key === 'goron'), now: NADE.now(), fav: state.neko.bond.chatora.fav };
      await go('harbor', 12); x = await lick('minato'); await until(() => at(x.L, 'perori') !== null, 8000); await wait(30); const shio = NADE.now(); await wait(300); PT.P('pointerup', ...x.c);
      out.shio = { m0: x.m0, now: shio, later: NADE.now().pose, keys: x.L.map((e) => e.key), fav: state.neko.bond.minato.fav };
      Math.random = () => 0.9; await go('nekojima', 12); x = await lick('tora'); const woke = NADE.now(); await until(() => at(x.L, 'perori') !== null, 8000); await wait(30); PT.P('pointerup', ...x.c); Math.random = R0;
      out.tora = { m0: x.m0, woke, keys: x.L.map((e) => e.key), now: NADE.now() };
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    k = r['kuro']
    assert k['lit'] and k['m0']['mood'] == 20 and k['keys'].index('kunkun') < k['keys'].index('perope') < k['keys'].index('perori'), k
    tk, tp, tr = k['t']
    assert k['licking'] == 'lick' and 0.9 * 750 <= tr - tp <= 750 + 700, k['t']   # about 3 s of licking (at a quarter of the pace)
    assert k['treats'] == [6, 5] and k['fed'] is True and k['held'] is None and k['stick'] == 0, k   # a treat used, its treat for today
    assert k['slot']['off'] and k['slot']['tmr'] == 'あした' and not k['slot']['on'] and k['slot']['n'] == '5', k['slot']
    assert k['after']['mood'] == 35 and k['sess']['plays'] == {'oyatsu': 1} and k['tried'] == ['oyatsu'], k   # a play: +15
    m = r['mike']
    assert m['jig']['kyoton'] is None and m['jig']['mouth'] == 'lick', m   # under 12 px: it licks on
    assert m['moved']['kyoton'] is not None and m['moved']['mouth'] != 'lick' and m['moved']['perori'] is None, m   # over 12 px: きょとん, the lick waits
    assert len(m['perope']) >= 2 and 0.3 * 1500 <= m['perori'] - m['perope'][-1] <= 0.85 * 1500 + 300, m   # held still again: the rest of it
    assert m['perori'] - m['perope'][0] >= 1500 + 400 and m['sess']['plays'] == {'oyatsu': 1}, m
    mk = r['mikan']
    assert mk['m0']['pose'] == 'loaf' and mk['m0']['mood'] == 30 and mk['keys'].index('perori') < mk['keys'].index('goron'), mk
    assert mk['goron']['pose'] == 'belly' and mk['now']['pose'] == 'belly' and mk['now']['mood'] == 52.5 and mk['fav'] is True, mk   # ゴロン, +25 (half of it past 50), its 最愛 found
    s = r['shio']
    assert s['m0']['mood'] == 20 and s['now']['mood'] == 45 and s['later'] == 'loaf' and 'goron' not in s['keys'] and s['fav'] is True, s   # +25, no roll
    t = r['tora']
    assert t['m0']['asleep'] and t['woke']['asleep'] is False and t['woke']['mood'] == 15 and t['keys'][0] == 'piku' and 'perori' in t['keys'] and t['now']['mood'] == 30, t
    assert r['errs'] == [], r['errs']

def test_the_box(b):
    # spec §6.1, §4.3: the box set down beside the cat — it looks (じーっ, its eyes wide), hops in (ぴょん) and sits in it (すっぽり: a play,
    # +10), the box under it (pose box) and only its head's parts to be touched: a head stroke still counts; tapped in the tray again the box
    # is taken away and it comes out. ぎん looks away first (ツーン) and gets in about 2 s on (+20, its 最愛); あずき goes down out of sight
    # (boxhide) and peeks (ひょこっ) every 1–2 s — a tap on its head as it peeks a play and a peek (once a peek, none while it is down); みかん
    # is stuck (ムギュッ) and climbs out: its dislike, −10, the box back in the tray
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const K = 0.25, out = {}; await go('nekojima', 16); own(['hako']);
      await fresh('kuro'); NADE.setPace(K); let L = clock(); const hops = [], hop = () => { const g = document.querySelector('.nade-cat.nade-hop'); if (g) hops.push(g.getAnimations().map((a) => a.animationName).join()); };
      new MutationObserver(hop).observe(document.querySelector('.nade-cat'), { attributes: true, attributeFilter: ['class'] }); const k0 = NADE.now(); take('hako'); const beside = props(), besideIn = onStage(); await until(() => at(L, 'suppori') !== null, 8000); await wait(30);
      const inBox = NADE.now(), zs = Object.fromEntries(['head', 'ear', 'cheek', 'chin', 'nose', 'chest', 'back', 'paw', 'tail', 'belly', 'pads'].map((z) => [z, Boolean(NADE.spot(z))]));
      const s1 = sess(), propsIn = props(); PT.stroke('head', 1); const stroked = NADE.now(); take('hako'); await wait(30);
      out.kuro = { k0, beside, besideIn, propsIn, keys: L.map((e) => e.key), jiito: L.find((e) => e.key === 'jiito'), pyon: L.find((e) => e.key === 'pyon'), inBox, zs, s1, stroked, out: NADE.now(), held: NADE_GOODS.held(), on: slots().filter((x) => x.on).length, props: props(), hops };
      await go('nekojima', 12); await fresh('hai'); NADE.setPace(K); L = clock(); take('hako'); await wait(250); const turned = NADE.now(); await until(() => at(L, 'suppori') !== null, 8000); await wait(30);
      out.hai = { keys: L.map((e) => e.key), tsun: L.find((e) => e.key === 'tsun'), turned, gap: at(L, 'pyon') - at(L, 'tsun'), now: NADE.now(), fav: state.neko.bond.hai.fav, sess: sess() };
      await go('nekojima', 16); await fresh('ko3'); NADE.setPace(K); L = clock(); take('hako'); await until(() => at(L, 'suppori') !== null, 8000); NADE.run('mood', 70); await wait(400);
      const boxed = NADE.now(); take('hako'); await until(() => at(L, 'goron') !== null, 4000); await wait(30);
      out.buchi = { boxed, out: NADE.now(), goron: L.find((e) => e.key === 'goron') };
      await go('nekojima', 16); await fresh('ko2'); NADE.setPace(0.5); L = clock(); const a0 = NADE.now().mood; take('hako'); await until(() => at(L, 'pyon') !== null, 8000); await wait(20); const hid = NADE.now();
      await until(() => NADE.now().peek, 6000); const head = NADE.spot('head'); PT.touch('head'); const p1 = Object.assign(sess(), { mood: NADE.now().mood }); PT.touch('head'); const p2 = sess();
      await until(() => !NADE.now().peek, 6000); const down = { spot: NADE.spot('head'), zone: NADE.run('zoneAt', NADE.run('stageXY', ...head)) }; PT.P('pointerdown', ...head); PT.P('pointerup', ...head); const p3 = sess();
      await until(() => NADE.now().peek, 6000); PT.touch('head'); const p4 = sess(); await wait(2600);
      out.azuki = { a0, hid, p1, p2, down, p3, p4, hyokko: L.filter((e) => e.key === 'hyokko').map((e) => [e.t, e.pose, e.peek]), fav: state.neko.bond.ko2.fav };
      await go('nekojima', 20); await fresh('chatora'); NADE.setPace(K); L = clock(); const m0 = NADE.now().mood; take('hako'); await until(() => at(L, 'mugyu') !== null, 8000); const stuck = NADE.now();
      await until(() => NADE.now().pose === 'loaf', 8000); await wait(30);
      out.mikan = { m0, keys: L.map((e) => e.key), mugyu: L.find((e) => e.key === 'mugyu'), stuck, after: NADE.now(), held: NADE_GOODS.held(), on: slots().filter((x) => x.on).length, hate: state.neko.bond.chatora.hate, tried: state.neko.bond.chatora.tried.slice(), sess: sess(), props: props() };
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    k = r['kuro']
    assert k['beside'] == 1 and k['besideIn'] and k['propsIn'] == 0 and k['keys'].index('jiito') < k['keys'].index('pyon') < k['keys'].index('suppori'), k   # set down beside it; then in it
    assert k['jiito']['eyes'] == 'wide' and k['jiito']['pose'] == 'loaf' and k['pyon']['pose'] == 'box' and any('nadeHop' in h for h in k['hops']), k   # looks, hops in (with motion: a hop)
    assert k['inBox']['pose'] == 'box' and k['inBox']['mood'] == 30 and k['s1']['plays'] == {'hako': 1}, k   # すっぽり: a play, +10
    assert k['zs'] == {'head': True, 'ear': True, 'cheek': True, 'chin': True, 'nose': True, 'chest': False, 'back': False, 'paw': False, 'tail': False, 'belly': False, 'pads': False}, k['zs']
    assert k['stroked']['strokes'] == k['inBox']['strokes'] + 1 and k['stroked']['mood'] == 42, k['stroked']   # a head stroke counts in the box (+12)
    assert k['out']['pose'] == 'loaf' and k['held'] is None and k['on'] == 0 and k['props'] == 0, k   # taken away: it comes out
    h = r['hai']
    assert h['tsun']['pose'] == 'loaf' and h['tsun']['eyes'] == 'shut' and h['keys'].index('tsun') < h['keys'].index('pyon'), h   # ツーン first
    assert 0.9 * 500 <= h['gap'] <= 500 + 700 and h['now']['pose'] == 'box' and h['now']['mood'] == 30 and h['fav'] is True and h['sess']['plays'] == {'hako': 1}, h   # in about 2 s on: +20
    assert h['tsun']['tilt'] == 8 and h['turned']['tilt'] == 8 and h['turned']['pose'] == 'loaf' and h['now']['tilt'] == 0, h   # its head turned from the box (on our left) through its ツーン, then back
    bu = r['buchi']
    assert bu['boxed']['pose'] == 'box' and bu['boxed']['hearts'] == 3 and bu['out']['pose'] == 'belly' and bu['out']['hearts'] == 4 and bu['goron']['pose'] == 'belly', bu   # its roll (60) kept while in the box, rolled on out
    a = r['azuki']
    assert a['hid']['pose'] == 'boxhide' and a['hid']['peek'] is False, a['hid']   # down out of sight
    assert a['p1']['peeks'] == 1 and a['p1']['plays'] == {'hako': 1} and a['p1']['mood'] == a['a0'] + 20 and a['fav'] is True, a   # a peek tapped: a play, +20
    assert a['p2']['peeks'] == 1 and a['down']['spot'] is None and a['down']['zone'] is None and a['p3']['peeks'] == 1 and a['p4']['peeks'] == 2, a   # once a peek; none while down
    hy = a['hyokko']
    assert len(hy) >= 4 and all(p == 'boxhide' and pk for _, p, pk in hy), hy
    gaps = [q[0] - p[0] for p, q in zip(hy, hy[1:])]
    assert all(0.9 * 500 <= g <= 1000 + 400 for g in gaps), gaps   # every 1–2 s (at half the pace)
    m = r['mikan']
    assert m['keys'].index('jiito') < m['keys'].index('pyon') <= m['keys'].index('mugyu') and m['mugyu']['pose'] == 'stuck' and m['stuck']['pose'] == 'stuck', m   # stuck
    assert m['after']['pose'] == 'loaf' and m['after']['mood'] == m['m0'] - 10 and m['held'] is None and m['on'] == 0 and m['props'] == 0, m   # climbs out: −10, back in the tray
    assert m['hate'] is True and m['tried'] == ['hako'] and m['sess']['plays'] == {}, m
    assert r['errs'] == [], r['errs']

def test_the_zabuton(b):
    # spec §6.1, §4.3: the cushion set down in front of the cat — it steps on (pose zabuton), kneads (ふみふみ) and lies down asleep (すやすや
    # kept up: a play, +10); a touch wakes it as a sleeper and it stays on the cushion; taken back: off it. だいきち (its 最愛: +20) left untouched
    # 10 s from lying down purrs (ゴロゴロ) — the session's still10 —, a touch puts the 10 s back to the finger's lift; こてつ kicks it away
    # (ケリケリ, on its back): its dislike, −10, the cushion gone and back in the tray
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const K = 0.25, out = {}, R0 = Math.random; await go('nekojima', 16); own(['zabuton']);
      await fresh('kuro'); NADE.setPace(K); let L = clock(); const k0 = NADE.now().mood; take('zabuton'); const front = props(), frontIn = onStage(); await until(() => at(L, 'suya') !== null, 8000); await wait(30);
      const lying = NADE.now(), stay = [...document.querySelectorAll('.nade-pop.nade-stay')].map((e) => e.dataset.pop), s1 = sess(), propsOn = props(); await wait(1200); const later = NADE.now();
      PT.touch('head'); await wait(30); const woke = NADE.now(); take('zabuton'); await wait(30);
      out.kuro = { k0, front, frontIn, propsOn, keys: L.map((e) => e.key), fumi: L.find((e) => e.key === 'fumi'), lying, later, stay, s1, woke, off: NADE.now(), held: NADE_GOODS.held() };
      Math.random = () => 0.9; await go('nekojima', 12); const ticks = []; Object.defineProperty(navigator, 'vibrate', { configurable: true, writable: true, value: (ms) => { ticks.push(ms); return true; } });
      const settle = async () => { await fresh('tora'); NADE.setPace(0.2); const L = clock(); take('zabuton'); await until(() => at(L, 'suya') !== null, 8000); return { L, t: performance.now(), lay: NADE.now() }; };
      let x = await settle(); let met = null, then = null; await until(() => { if (!met && sess().still10) { met = performance.now(); then = Object.assign(NADE.now(), { loops: SND.loops(), ticks: ticks.length }); } return met; }, 8000); await wait(30);
      out.tora = { keys: x.L.map((e) => e.key), took: met - x.t, goro: x.L.filter((e) => e.key === 'goro').map((e) => e.t), suya: at(x.L, 'suya'), lay: x.lay, then, now: NADE.now(), fav: state.neko.bond.tora.fav, sess: sess() };
      x = await settle(); await wait(1000); PT.touch('head'); const lift = performance.now(); met = null;
      await until(() => { if (!met && sess().still10) met = performance.now(); return met; }, 8000);
      out.tora2 = { fromLay: met - x.t, fromLift: met - lift, pose: NADE.now().pose };
      Math.random = R0; await go('nekojima', 16); await fresh('ko1'); NADE.setPace(K); L = clock(); const c0 = NADE.now().mood; take('zabuton'); await until(() => at(L, 'keri') !== null, 8000); const kick = NADE.now();
      await wait(600); await until(() => NADE.now().pose === 'loaf' && !props(), 4000);
      out.ko1 = { c0, keys: L.map((e) => e.key), kick, after: NADE.now(), props: props(), held: NADE_GOODS.held(), on: slots().filter((x) => x.on).length, hate: state.neko.bond.ko1.hate, sess: sess() };
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    k = r['kuro']
    assert k['front'] == 1 and k['frontIn'] and k['propsOn'] == 0 and k['keys'].index('fumi') < k['keys'].index('suya') and k['fumi']['paws'] == 'knead' and k['fumi']['pose'] == 'zabuton', k   # on it, kneading
    assert k['lying']['pose'] == 'zabuton' and k['lying']['eyes'] == 'shut' and k['lying']['asleep'] and k['stay'] == ['suya'], k   # lies down asleep
    assert k['lying']['mood'] == k['k0'] + 10 and k['s1']['plays'] == {'zabuton': 1}, k   # a play: +10
    assert k['later']['mood'] == k['lying']['mood'] and k['later']['asleep'], k   # asleep on it: its mood does not fall (R15)
    assert k['woke']['asleep'] is False and k['woke']['pose'] == 'zabuton' and k['off']['pose'] == 'loaf' and k['held'] is None, k   # woken, still on it; taken back: off
    t = r['tora']
    assert t['keys'][0] == 'piku' and t['fav'] is True and t['sess']['plays'] == {'zabuton': 1} and t['sess']['still10'] is True and t['now']['pose'] == 'zabuton', t
    assert 0.95 * 2000 <= t['took'] <= 2000 + 900 and any(abs(g - t['suya'] - 2000) <= 900 and g - t['suya'] >= 1900 for g in t['goro']), t   # 10 s untouched: ゴロゴロ
    assert t['then']['mood'] == t['lay']['mood'] == 35 and t['now']['mood'] == 35, t   # its mood unchanged through the 10 s (R15)
    assert t['then']['purr'] == 1 and t['then']['loops'] == 1 and t['then']['ticks'] >= 1 and t['now']['purr'] == 1, t   # and it purrs: the card's purr, a tick in the hand
    t2 = r['tora2']
    assert 0.95 * 2000 <= t2['fromLift'] <= 2000 + 900 and t2['fromLay'] >= 1000 + 1900 and t2['pose'] == 'zabuton', t2   # a touch: from its lift again
    c = r['ko1']
    assert 'keri' in c['keys'] and c['kick']['pose'] == 'belly' and c['after']['pose'] == 'loaf' and c['props'] == 0, c   # kicked away on its back
    assert c['after']['mood'] == c['c0'] - 10 and c['held'] is None and c['on'] == 0 and c['hate'] is True and c['sess']['plays'] == {}, c
    assert r['errs'] == [], r['errs']

def test_a_walk_off_leaves_the_good(b):
    # the review (Important 1): a cat walking off in a good's pose steps out of it first — ぎん stroked a fifth time in a row in its box (its
    # 最愛), and on the cushion: in its loaf as it goes, no box nor cushion drawn in the cat walking off (to its end), the good back in the tray.
    # Task 4's fix round (Minor 5c): ぎん brushed a fifth time in a row, the finger still on it — the brush off the stage and back in the tray
    # as it goes, none of the brush nor its tufts in the cat
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}; await go('nekojima', 12); own(['hako', 'zabuton']);
      const off = async (good, ready) => { await fresh('hai'); NADE.setPace(0.25); const L = clock(), seen = []; take(good); await until(() => ready(L), 8000); await wait(30);
        if (NADE.now().asleep) { PT.touch('head'); await wait(30); }
        const was = NADE.now().pose; new MutationObserver(() => seen.push(Object.assign(inCat(), { walking: Boolean(document.querySelector('.nade-cat.nade-leave')), leaving: Boolean((NADE.now() || {}).leaving) }))).observe(document.querySelector('.nade-cat'), { attributes: true, childList: true, subtree: true });
        for (let i = 0; i < 5 && !NADE.now().leaving; i++) { PT.stroke('head', 1); await wait(20); }
        const left = Object.assign(NADE.now(), inCat(), { held: NADE_GOODS.held(), on: slots().filter((x) => x.on).length, props: props() });
        await until(() => !card(), 6000); return { was, left, walked: seen.filter((x) => x.walking).length, carried: seen.filter((x) => x.leaving && (x.box || x.cushion)).length, gone: !card() }; };
      out.box = await off('hako', (L) => at(L, 'suppori') !== null);
      out.cushion = await off('zabuton', (L) => at(L, 'suya') !== null);
      own(['brush']); await fresh('hai'); NADE.setPace(0.25); take('brush'); const seen = [];
      new MutationObserver(() => seen.push({ inCat: Boolean(document.querySelector('.nade-cat :is(.nade-brush, .nade-tuft)')), leaving: Boolean((NADE.now() || {}).leaving) })).observe(document.querySelector('.nade-cat'), { attributes: true, childList: true, subtree: true });
      for (let i = 0; i < 4; i++) { PT.stroke('head', 1); await wait(20); }
      const s = PT.spotXY('head'), held = PT.drag([[s[0] - 34, s[1]], [s[0] + 34, s[1]]], false);   // the fifth stroke in a row, the finger left on it
      out.brush = { left: { leaving: NADE.now().leaving, held: NADE_GOODS.held(), on: slots().filter((x) => x.on).length, brush: document.querySelectorAll('.nade-stage .nade-brush').length } };
      PT.P('pointerup', ...held); await until(() => !card(), 6000); out.brush.inCat = seen.filter((x) => x.inCat).length; out.brush.gone = !card();
      out.errs = errs; return JSON.stringify(out); })()"""))
    for k in ('box', 'cushion'):
        x = r[k]
        assert x['was'] == ('box' if k == 'box' else 'zabuton') and x['left']['leaving'] and x['gone'], (k, x)   # in it, then walked off
        assert x['left']['pose'] == 'loaf' and not x['left']['box'] and not x['left']['cushion'] and x['left']['held'] is None and x['left']['on'] == 0 and x['left']['props'] == 0, (k, x)   # out of it first, the good in the tray
        assert x['walked'] >= 1 and x['carried'] == 0, (k, x)   # nothing carried off as it walks
    br = r['brush']   # the fix round (Minor 5c): ぎん brushed five times in a row walks off, the brush in the finger as it goes
    assert br['left'] == {'leaving': True, 'held': None, 'on': 0, 'brush': 0} and br['inCat'] == 0 and br['gone'], br   # the brush back in the tray, none of it in the cat
    assert r['errs'] == [], r['errs']

def test_the_treat_nudged_in_and_let_go(b):
    # the review (Minor 1, 6): the stick held just short of the mouth's reach (the face's box) is not licked; nudged into it by under 12 px
    # it is sniffed (くんくん) and licked; mid-lick, a lift outside the stage, a window blur or 「またね」 (a finger's tap) — the stick gone,
    # the lick stopped, no treat used nor its treat for today given, nothing left running
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}; await go('nekojima', 16); own([], 6);
      await fresh('kuro'); NADE.setPace(0.25); await until(() => !document.querySelector('.nade-scene').getAnimations().length, 3000);   // the card in place (talkIn over): its points where they stay
      let L = clock(); take('oyatsu'); const fb = NADE.run('faceBox'), u = PT.toC([1, 0])[0] - PT.toC([0, 0])[0];   // px a stage unit
      const short = [(fb[0] + fb[2]) / 2 + 9 * u, fb[3] + (35 + 4) * u]; PT.P('pointerdown', ...short); await wait(450); const before = { keys: L.map((e) => e.key) };
      PT.P('pointermove', short[0], short[1] - 8 * u); await until(() => at(L, 'perope') !== null, 3000); PT.P('pointerup', short[0], short[1] - 8 * u);
      out.nudge = { before, keys: L.map((e) => e.key), moved: 8 * u };
      const lick = async (id) => { await fresh(id); NADE.setPace(0.25); const L = clock(), c = PT.toC(PT.spotXY('chin')); take('oyatsu'); PT.P('pointerdown', ...c); await until(() => at(L, 'perope') !== null, 3000); return { L, c }; };
      const after = (L, id) => ({ stick: document.querySelectorAll('.nade-goods .nade-stick').length, mouth: NADE.now().mouth, held: NADE_GOODS.held(), treats: NK.treats(), fed: NK.fedToday(id), perori: at(L, 'perori') });
      let x = await lick('kuro'); const s = document.querySelector('.nade-stage').getBoundingClientRect(); PT.P('pointermove', s.left + s.width / 2, s.top - 40); PT.P('pointerup', s.left + s.width / 2, s.top - 40);
      await wait(30); const outside = after(x.L, 'kuro'); await wait(1000); out.outside = Object.assign(outside, { later: after(x.L, 'kuro') });
      x = await lick('mike'); window.dispatchEvent(new Event('blur')); await wait(30); const blur = after(x.L, 'mike'); await wait(1000); out.blur = Object.assign(blur, { later: after(x.L, 'mike') });
      x = await lick('shiro'); press(document.querySelector('.nade-ok')); await wait(30); out.bye = { card: Boolean(card()), timers: NADE.run('timers'), treats: NK.treats(), fed: NK.fedToday('shiro'), held: NADE_GOODS.held() }; await wait(1000); out.bye.later = NK.treats();
      out.errs = errs; return JSON.stringify(out); })()"""))
    n = r['nudge']
    assert n['before']['keys'] == [] and 'kunkun' in n['keys'] and 'perope' in n['keys'] and n['moved'] < 12, n   # just short: nothing; nudged in: sniffed, licked
    for k, cat in (('outside', 'kuro'), ('blur', 'mike')):
        x = r[k]
        for y in (x, x['later']):
            assert y['stick'] == 0 and y['mouth'] != 'lick' and y['treats'] == 6 and y['fed'] is False and y['perori'] is None, (k, y)   # let go: no stick, no lick, nothing fed
        assert x['held'] == 'oyatsu', (k, x)   # still in the hand for the next press
    y = r['bye']
    assert y['card'] is False and y['timers'] == 0 and y['treats'] == 6 and y['later'] == 6 and y['fed'] is False and y['held'] is None, y   # またね: nothing used, nothing running
    assert r['errs'] == [], r['errs']

NEAR, FAR = [180, 398], [36, 96]   # the teaser's feathers in reach of a cat's paws (in front of them), and far out of it (the sky on the left)

def test_the_teaser(b):
    # spec §6.1, §4.3 (decisions 1, 3): the teaser in the hand — its feathers by the finger, the cat's eyes after them; wiggled in reach of its
    # paws (as NADE's kitten pounce reaches: 80 units) about 1 s, it crouches (low, its rump up, its eyes wide), wiggles its rump (フリフリ) and
    # pounces (シュッ, its paws up). Pulled out of its reach in the 0.4 s before it lands, it misses (スカッ) and is crouched again — a play and
    # 5 more (クロ, liked: 20 → 35) — and springs again at the next wiggle; held there, it catches them (パシッ, its paws on them) and nibbles
    # them (カプカプ): a play (20 → 30); each a pounce. こてつ (its 最愛) flops after its fifth pounce (こてん: the flop's own pop, Ruling R16) —
    # on its back, its eyes shut, not kneading (no ふみふみ), not asleep — and, up again, is teased on.
    # だいきち yawns (ふぁ〜, woken first) and ぎん turns away (ツーン, its head from the feathers) at the first touch: their dislike, −10, the
    # teaser back in the tray
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const K = 0.5, NEAR = """ + json.dumps(NEAR) + ", FAR = " + json.dumps(FAR) + """, out = {}, R0 = Math.random; await go('nekojima', 16); own(['jarashi']);
      const start = async (id, k = K) => { await fresh(id); NADE.setPace(k); const L = clock(), T = trail(); take('jarashi'); const m0 = NADE.now().mood, g = grip(); return Object.assign(g, { L, T, m0, tip0: tip() }); };
      const pick = (L, k, i = 0) => L.filter((e) => e.key === k)[i] || null;
      let x = await start('kuro'); const reach = [NEAR, FAR, x.tip0].map((p) => NADE_ART.reach('kuro', NADE.now(), p));
      x.to([300, 330]); await wait(30); const look = NADE.now().look; const s0 = performance.now(); await x.wiggle(NEAR, () => at(x.L, 'kapukapu') !== null);
      out.catch = { reach, look, keys: x.L.map((e) => e.key), furi: pick(x.L, 'furi'), shu: pick(x.L, 'shu'), pashi: pick(x.L, 'pashi'), nibble: pick(x.L, 'kapukapu'), m0: x.m0,
        crouch: (x.T.find((e) => e.pose === 'crouch') || { t: 0 }).t - s0, land: at(x.L, 'pashi') - at(x.L, 'shu'), sess: sess(), tip: tip() };
      await until(() => NADE.now().pose === 'loaf', 4000); out.catch.after = NADE.now(); x.lift(); await wait(30); out.catch.lifted = tip();
      x = await start('kuro'); onPop('shu', () => x.to(FAR)); await x.wiggle(NEAR, () => at(x.L, 'shu') !== null); await until(() => at(x.L, 'suka') !== null, 3000); await wait(20);
      out.miss = { keys: x.L.map((e) => e.key), suka: pick(x.L, 'suka'), m0: x.m0, sess: sess(), gap: at(x.L, 'suka') - at(x.L, 'shu') };
      await x.wiggle(NEAR, () => at(x.L, 'pashi') !== null); out.miss.again = { keys: x.L.map((e) => e.key), sess: sess() }; x.lift();
      // the flop's time: from its pop (t0) to its getting up (t1: the first of its states after it not on its back); the pops as they rise, each
      // with its time
      x = await start('ko1', 0.25); const rose = []; new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((e) => { if (e.dataset && e.dataset.pop) rose.push([e.dataset.pop, performance.now()]); })))
        .observe(document.querySelector('.nade-pops'), { childList: true });
      let five = null, t0 = 0; onPop('flop', () => { five = sess(); t0 = performance.now(); }); await x.wiggle(NEAR, () => five, 15000);
      const flop = pick(x.L, 'flop'); await until(() => NADE.now().pose !== 'belly', 4000); const up = NADE.now(), t1 = (x.T.find((e) => e.t > t0 && e.pose !== 'belly') || { t: Infinity }).t;
      const during = rose.filter(([, t]) => t > t0 && t < t1).map(([k]) => k), lying = x.T.filter((e) => e.t >= t0 - 50 && e.t < t1 && e.pose === 'belly').map((e) => [e.eyes, e.paws]);
      await x.wiggle(NEAR, () => sess().pounce >= 6, 8000); x.lift();
      out.kotetsu = { five, flop, up, during, lying, koten: x.L.filter((e) => e.key === 'koten').length, shus: x.L.filter((e) => e.key === 'shu').length, sess: sess(), fav: state.neko.bond.ko1.fav };
      Math.random = () => 0.9; await go('nekojima', 12); x = await start('tora'); await wait(20); const tora = { keys: x.L.map((e) => e.key), fuwaa: pick(x.L, 'fuwaa'), held: NADE_GOODS.held() };
      await until(() => !NADE_GOODS.held(), 3000); await wait(20); x.lift(); Math.random = R0;
      out.tora = Object.assign(tora, { m0: x.m0, after: NADE.now(), back: NADE_GOODS.held(), on: slots().filter((s) => s.on).length, wand: Boolean(tip()), hate: state.neko.bond.tora.hate, tried: state.neko.bond.tora.tried.slice(), sess: sess() });
      x = await start('hai'); await wait(20); const hai = { keys: x.L.map((e) => e.key), tsun: pick(x.L, 'tsun'), now: NADE.now(), held: NADE_GOODS.held() };
      await until(() => !NADE_GOODS.held(), 3000); await wait(20); x.lift();
      out.hai = Object.assign(hai, { m0: x.m0, back: NADE_GOODS.held(), on: slots().filter((s) => s.on).length, wand: Boolean(tip()), hate: state.neko.bond.hai.hate, sess: sess() });
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    K = 0.5
    c = r['catch']
    assert c['reach'] == [True, False, False], c['reach']   # the paws' reach: in front of them in it; the sky and the first press's feathers out of it
    assert c['look'][0] > 0 and c['look'][1] > 0, c['look']   # its eyes after the feathers (out of its reach, down on our right)
    k = c['keys']
    assert k.index('furi') < k.index('shu') < k.index('pashi') < k.index('kapukapu'), k
    assert c['furi']['pose'] == 'crouch' and c['furi']['eyes'] == 'wide' and c['shu']['paws'] == 'pounce', c   # crouched, its eyes wide; its paws up
    assert c['pashi']['paws'] == 'grab' and c['nibble']['mouth'] == 'bite', c   # its paws on the feathers; nibbling them
    assert 0.9 * 1000 * K <= c['crouch'] <= (1000 + 500) * K, c['crouch']   # about 1 s of wiggling in its reach
    assert 0.9 * 400 * K <= c['land'] <= 400 * K + 300, c['land']   # the 0.4 s before it lands
    assert c['m0'] == 20 and c['pashi']['mood'] == 30 and c['sess']['pounce'] == 1 and c['sess']['plays'] == {'jarashi': 1}, c   # a pounce and a play: +10 (liked)
    assert c['after']['pose'] == 'loaf' and c['tip'] and c['lifted'] is None, c   # up again after its nibble; the finger lifted, the teaser off the stage
    m = r['miss']
    assert 'pashi' not in m['keys'][:m['keys'].index('suka')] and m['suka']['pose'] == 'crouch' and m['suka']['paws'] == 'rest', m   # missed, crouched again
    assert m['m0'] == 20 and m['suka']['mood'] == 35 and m['sess']['pounce'] == 1 and m['sess']['plays'] == {'jarashi': 1}, m   # a play and 5 more
    assert 0.9 * 400 * K <= m['gap'] <= 400 * K + 300, m['gap']
    a = m['again']
    assert a['keys'].count('shu') == 2 and 'pashi' in a['keys'] and a['sess']['pounce'] == 2 and a['sess']['plays'] == {'jarashi': 2}, a   # it springs again
    t5 = r['kotetsu']
    assert t5['five'] and t5['five']['pounce'] == 5 and t5['flop']['id'] == 'ko1' and t5['flop']['pose'] == 'belly' and t5['koten'] == 0, t5   # its fifth pounce: こてん (its own, the flop's), flopped
    assert t5['flop']['eyes'] == 'shut' and t5['lying'] and all(e == 'shut' and p != 'knead' for e, p in t5['lying']) and 'fumi' not in t5['during'], t5   # its eyes shut, no kneading, no ふみふみ
    assert t5['up']['pose'] == 'loaf' and not t5['up']['asleep'] and t5['shus'] >= 6 and t5['sess']['pounce'] >= 6 and t5['fav'] is True, t5   # up again (never asleep), teased on
    t = r['tora']
    assert t['m0'] == 0 and t['keys'][:2] == ['piku', 'fuwaa'] and t['fuwaa']['mouth'] == 'yawn' and t['held'] == 'jarashi', t   # woken, it yawns at it
    assert t['after']['mood'] == 5 and t['hate'] is True and t['tried'] == ['jarashi'] and t['sess']['plays'] == {} and t['sess']['pounce'] == 0, t   # its dislike: 15 → 5
    assert t['back'] is None and t['on'] == 0 and t['wand'] is False, t   # the teaser back in the tray
    h = r['hai']
    assert h['m0'] == 10 and h['tsun']['eyes'] == 'shut' and abs(h['tsun']['tilt']) == 8 and h['now']['mood'] == 0 and h['held'] == 'jarashi', h   # ツーン, its head turned away: −10
    assert h['hate'] is True and h['back'] is None and h['on'] == 0 and h['wand'] is False and h['sess']['plays'] == {}, h
    assert r['errs'] == [], r['errs']

def test_the_brush(b):
    # spec §6.1, §6.2 (decision 2): the brush in the hand — drawn at the finger while it is down; strokes on the back, the head or a cheek pet
    # as ever (a sweet cat's back with the fur: 12), and each with the fur (on the back, down or out) lifts tufts of its fur that float off
    # (ふわふわ); four such strokes in the session are a brushing — a play (+10), brushings + 1, a 毛玉 (one a cat a day: the next day another) —;
    # one against the fur is a dislike stroke (パタンパタン, its ears flat, −15, no tufts) and the count is kept. おもち (its 最愛): two
    # brushings in 8 strokes. ミケ swats it (ペシッ) and あずき bites it (カプッ) at its first touch on them (pressed there, or slid onto them from
    # the sky): their dislike, −10, the brush back in the tray, nothing petted
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}, D0 = todayStr; await go('nekojima', 16); own(['brush']);
      const tufts = () => document.querySelectorAll('.nade-stage .nade-goods .nade-tuft').length;   // up now (each 1.2 s: 0.3 s at this pace)
      await fresh('kuro'); NADE.setPace(0.25); let L = clock(); take('brush');
      const c = PT.toC(PT.spotXY('back')); PT.P('pointerdown', ...c); const drawn = Boolean(document.querySelector('.nade-goods .nade-brush')); PT.P('pointerup', ...c); const gone = !document.querySelector('.nade-goods .nade-brush');
      const steps = []; for (let i = 0; i < 3; i++) { const n = tufts(); PT.stroke('back', 1); steps.push({ tufts: tufts() - n, mood: NADE.now().mood, brushings: sess().brushings }); }
      const n3 = tufts(); PT.stroke('back', 1, -1); const t3 = tufts() - n3; await wait(20); const against = Object.assign(NADE.now(), { tufts: t3, keys: L.map((e) => e.key), sess: sess() });
      PT.stroke('back', 1); const fourth = Object.assign(sess(), { mood: NADE.now().mood, fluff: state.neko.bond.kuro.fluff });
      for (let i = 0; i < 4; i++) PT.stroke('head', 1); const eighth = Object.assign(sess(), { fluff: state.neko.bond.kuro.fluff });
      todayStr = () => '2099-01-01'; for (let i = 0; i < 4; i++) PT.stroke('head', 1); const nextDay = { fluff: state.neko.bond.kuro.fluff, brushings: sess().brushings }; todayStr = D0;
      out.kuro = { drawn, gone, steps, against, fourth, eighth, nextDay, fuwa: L.filter((e) => e.key === 'fuwa').length, tried: state.neko.bond.kuro.tried.slice() };
      await fresh('shiro'); NADE.setPace(0.25); take('brush'); for (let i = 0; i < 8; i++) PT.stroke('head', 1);
      out.shiro = Object.assign(sess(), { fav: state.neko.bond.shiro.fav, fluff: state.neko.bond.shiro.fluff });
      // slid onto it: the finger then rubbed to and fro on its head past the brush's going back (0.25 s at this pace) and let go — none of it
      // petting (the review, Minor 1: as one pressed on it)
      const hates = async (id, key, slide) => { await fresh(id); NADE.setPace(0.25); const L = clock(), m0 = NADE.now().mood, c = NADE.spot('head'); let rubbed = null; take('brush');
        if (slide) { PT.P('pointerdown', ...PT.toC([24, 110])); PT.P('pointermove', ...c); } else PT.touch('head'); await wait(20);
        const now = Object.assign(NADE.now(), { keys: L.map((e) => e.key), pop: L.find((e) => e.key === key) || null, held: NADE_GOODS.held() });
        if (slide) { const down = NADE.run('down'); for (let i = 0; i < 16; i++) { PT.P('pointermove', c[0] + (i % 2 ? 26 : -26), c[1]); await wait(25); } rubbed = Object.assign(NADE.now(), { down, keys: L.map((e) => e.key) }); PT.P('pointerup', ...c); }
        await until(() => !NADE_GOODS.held(), 3000); await wait(20);
        return { m0, now, rubbed, back: NADE_GOODS.held(), on: slots().filter((s) => s.on).length, brush: Boolean(document.querySelector('.nade-goods .nade-brush')), hate: state.neko.bond[id].hate, sess: sess() }; };
      out.mike = await hates('mike', 'peshi'); out.azuki = await hates('ko2', 'kapu', true);   // ミケ pressed on; あずき slid onto from the sky
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    k = r['kuro']
    assert k['drawn'] and k['gone'], k   # the brush at the finger while it is down
    assert all(s['tufts'] >= 1 for s in k['steps']) and [s['brushings'] for s in k['steps']] == [0, 0, 0] and k['fuwa'] >= 1, k['steps']   # with the fur: tufts, ふわふわ
    assert [s['mood'] for s in k['steps']] == [32, 44, 53], k['steps']   # petted as ever: its back with the fur, 12 (half of it past 50)
    a = k['against']
    assert a['tufts'] == 0 and 'patan' in a['keys'] and a['ears'] == 'flat' and a['mood'] == 38 and a['sess']['brushings'] == 0, a   # against the fur: a dislike stroke, −15
    f = k['fourth']
    assert f['brushings'] == 1 and f['plays'] == {'brush': 1} and f['fluff'] == 1 and f['mood'] == 55, f   # the fourth with the fur (the count kept): a brushing (+10), a 毛玉
    e = k['eighth']
    assert e['brushings'] == 2 and e['plays'] == {'brush': 2} and e['fluff'] == 1 and k['tried'] == ['brush'], e   # one 毛玉 a cat a day
    assert k['nextDay'] == {'fluff': 2, 'brushings': 3}, k['nextDay']   # the next day: another
    s = r['shiro']
    assert s['brushings'] == 2 and s['plays'] == {'brush': 2} and s['fav'] is True and s['fluff'] == 1, s   # おもち: two brushings in 8 strokes, its 最愛
    for key, cat, pop, part, want in (('mike', 'ミケ', 'peshi', 'paws', 'swat'), ('azuki', 'あずき', 'kapu', 'mouth', 'bite')):
        x = r[key]
        assert x['now']['pop'] and x['now'][part] == want and x['now']['held'] == 'brush' and x['now']['mood'] == x['m0'] - 10 and x['hate'] is True, (cat, x)   # its dislike: −10
        assert x['back'] is None and x['on'] == 0 and not x['brush'] and x['sess']['plays'] == {} and x['sess']['brushings'] == 0 and x['now']['strokes'] == 0, (cat, x)   # back in the tray, nothing petted
    rb = r['azuki']['rubbed']
    assert rb['down'] is False and rb['strokes'] == 0 and rb['mood'] == r['azuki']['m0'] - 10 and not {'piku', 'goro', 'fuwa'} & set(rb['keys']), rb   # slid on: that finger pets nothing till it lifts
    assert r['errs'] == [], r['errs']

FOOT = [180, 425]   # where the bell ball waits: the stage's foot, in front of the cat

def test_the_ball(b):
    # spec §6.1 (decision 4): the bell ball — taken, it waits at the stage's foot; a tap on the stage rolls it there (コロコロ and its bell,
    # SND.play('suzu')); the cat chases it and bats it on (チリン, the bell again): a play (ぶち, liked: 25 → 35), the ball left where it stopped
    # and thrown on from there by the next tap; ミケ (its 最愛) bats it on and on — one play a throw; クロ (its 最愛) picks it up (パクッ, the
    # ball in its mouth, none on the floor) and brings it back to the foot (ポトッ): a fetch and a play; おもち startles (ビクッ, its fur
    # puffed): its dislike, −10, the ball back in the tray and its fur flat again. A tap while it still rolls is no second throw (the review)
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const K = 0.5, out = {}; await go('nekojima', 16); own(['ball']);
      const start = async (id) => { await fresh(id); NADE.setPace(K); const L = clock(), T = trail(), s = PT.spy(); take('ball'); return { L, T, m0: NADE.now().mood, foot: ballAt(), bells: () => s.played.filter((p) => p[0] === 'suzu').length }; };
      const pick = (L, k) => L.find((e) => e.key === k) || null;
      let x = await start('ko3'); tapAt([300, 410]); await wait(20); const thrown = { ball: ballAt(), bells: x.bells(), keys: x.L.map((e) => e.key) };
      await until(() => sess().plays.ball === 1, 4000); const bat = { bells: x.bells(), sess: sess(), chirin: pick(x.L, 'chirin') }; await wait(1600 * K);
      const rest = ballAt(); tapAt([60, 404]); const again = ballAt(); await until(() => sess().plays.ball === 2, 4000);
      out.buchi = { m0: x.m0, foot: x.foot, thrown, bat, rest, again, sess: sess() };
      x = await start('ko3'); tapAt([300, 410]); await wait(100 * K); tapAt([60, 404]); const during = ballAt(); await until(() => sess().plays.ball === 1, 4000); await wait(1200 * K);
      out.twice = { during, plays: sess().plays, bells: x.bells(), korokoro: x.L.filter((e) => e.key === 'korokoro').length };
      x = await start('mike'); tapAt([300, 410]); await until(() => sess().plays.ball === 1, 4000); await wait(4000 * K);
      out.mike = { m0: x.m0, chirin: pick(x.L, 'chirin'), chirins: x.L.filter((e) => e.key === 'chirin').length, bells: x.bells(), sess: sess(), fav: state.neko.bond.mike.fav };
      x = await start('kuro'); let carried = 'none'; onPop('paku', () => { carried = ballAt(); }); tapAt([290, 412]); await until(() => at(x.L, 'poto') !== null, 5000); await wait(20);
      out.kuro = { m0: x.m0, keys: x.L.map((e) => e.key), paku: pick(x.L, 'paku'), poto: pick(x.L, 'poto'), carried, mouths: x.T.filter((e) => e.mouth === 'ball').length, ball: ballAt(), sess: sess(), fav: state.neko.bond.kuro.fav };
      await wait(400 * K); tapAt([80, 400]); await until(() => sess().fetch === 2, 5000); out.kuro.second = sess();
      x = await start('shiro'); tapAt([300, 410]); await until(() => at(x.L, 'biku') !== null, 3000); await wait(20); const puffed = NADE.now();
      await until(() => !NADE_GOODS.held(), 4000); await wait(20);
      out.shiro = { m0: x.m0, keys: x.L.map((e) => e.key), biku: pick(x.L, 'biku'), puffed, after: NADE.now(), ball: ballAt(), held: NADE_GOODS.held(), on: slots().filter((s) => s.on).length, hate: state.neko.bond.shiro.hate, sess: sess(), bells: x.bells() };
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    bu = r['buchi']
    assert bu['foot'] == FOOT and bu['thrown']['ball'] == [300, 410] and 'korokoro' in bu['thrown']['keys'] and bu['thrown']['bells'] == 1, bu   # waits at the foot; rolled there, its bell
    assert bu['bat']['chirin'] and bu['bat']['bells'] >= 2 and bu['bat']['sess']['plays'] == {'ball': 1} and bu['bat']['chirin']['mood'] == 35, bu['bat']   # chased, batted on: a play, +10
    assert bu['rest'] and bu['rest'] not in ([300, 410], FOOT) and bu['again'] == [60, 404] and bu['sess']['plays'] == {'ball': 2}, bu   # left where it stopped; thrown on from there
    m = r['mike']
    assert m['sess']['plays'] == {'ball': 1} and m['chirins'] >= 2 and m['bells'] >= 4 and m['chirin']['mood'] == 40 and m['fav'] is True, m   # on and on: its show, one play (+20)
    k = r['kuro']
    assert k['keys'].index('korokoro') < k['keys'].index('paku') < k['keys'].index('poto') and k['paku']['mouth'] == 'ball' and k['carried'] is None and k['mouths'] >= 1, k   # in its mouth
    assert k['poto']['mouth'] != 'ball' and k['ball'] == FOOT and k['sess']['fetch'] == 1 and k['sess']['plays'] == {'ball': 1} and k['poto']['mood'] == 40 and k['fav'] is True, k   # at the foot: a fetch
    assert k['second']['fetch'] == 2 and k['second']['plays'] == {'ball': 2}, k['second']
    s = r['shiro']
    assert s['keys'].index('korokoro') < s['keys'].index('biku') and s['biku']['fur'] == 'puff' and s['puffed']['mood'] == s['m0'] - 10 and s['hate'] is True, s   # ビクッ, puffed: −10
    assert s['ball'] is None and s['held'] is None and s['on'] == 0 and s['after']['fur'] == 'flat' and s['sess']['plays'] == {}, s   # the ball back in the tray
    t = r['twice']
    assert t['during'] == [300, 410] and t['plays'] == {'ball': 1} and t['bells'] == 2 and t['korokoro'] == 1, t   # a tap while it rolls: no second throw
    assert r['errs'] == [], r['errs']

def test_a_good_put_away_mid_play_leaves_nothing_running(b):
    # the review (fix round 1: Important 1, Minor 2): a good put back in the tray mid-play — the ball as ぶち dashes at it and as クロ carries
    # it (taken again at once: one ball, at the foot, none in its mouth), the teaser as it springs (シュッ) — leaves the cat as it was: none of
    # the goods' motion classes on it (at once, and once their time would be out), no paws up or in a grab, no ball in its mouth; the card's
    # own moments animate after it (the box's hop, ぎん's walk-off: their animation, not the goods'); the card shut, no timer left
    r = json.loads(ev(b, "(async () => { " + MOVING + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}, K = 0.5, g = () => document.querySelector('.nade-cat'), cls = () => [...g().classList]; await go('nekojima', 16); own(['ball', 'jarashi', 'hako']);
      const named = (c) => { const r = []; new MutationObserver(() => { if (g().classList.contains(c)) r.push(getComputedStyle(g()).animationName); }).observe(g(), { attributes: true, attributeFilter: ['class'] }); return r; };
      await fresh('ko3'); NADE.setPace(K); take('ball'); tapAt([300, 410]); await until(() => g().classList.contains('nade-dash'), 3000); take('ball');
      out.dash = { at: cls(), paws: NADE.now().paws }; await wait(1500 * K); out.dash.later = cls();
      const hops = named('nade-hop'); take('hako'); await until(() => NADE.now().pose === 'box', 4000); out.dash.hops = hops;
      await fresh('kuro'); NADE.setPace(K); take('ball'); tapAt([290, 412]); await until(() => NADE.now().mouth === 'ball', 4000); take('ball');
      out.carry = { mouth: NADE.now().mouth, paws: NADE.now().paws }; take('ball'); out.carry.again = { mouth: NADE.now().mouth, balls: document.querySelectorAll('.nade-stage .nade-goods .nade-ball').length, at: ballAt() };
      take('ball'); await wait(1500 * K); out.carry.later = cls();
      await fresh('kuro'); NADE.setPace(K); take('jarashi'); const x = grip(); await x.wiggle(""" + json.dumps(NEAR) + """, () => NADE.now().paws === 'pounce'); take('jarashi');
      out.leap = { paws: NADE.now().paws, pose: NADE.now().pose, at: cls() }; x.lift(); await wait(1500 * K); out.leap.later = cls();
      NADE.close('route'); out.leap.timers = NADE.run('timers');
      await go('nekojima', 12); await fresh('hai'); NADE.setPace(K); take('ball'); tapAt([300, 410]); await until(() => g().classList.contains('nade-dash'), 3000); take('ball'); await wait(1500 * K);
      const walks = named('nade-leave'); for (let i = 0; i < 5 && !NADE.now().leaving; i++) { PT.stroke('head', 1); await wait(20); }
      await until(() => !card(), 6000); out.walk = { walks, timers: NADE.run('timers') };
      out.errs = errs; return JSON.stringify(out); })()"""))
    d = r['dash']
    assert not {'nade-dash', 'nade-home'} & set(d['at']) and d['later'] == ['nade-cat'] and d['paws'] != 'pounce', d   # put away as it dashes: nothing of it left on the cat
    assert d['hops'] and all(h == 'nadeHop' for h in d['hops']), d['hops']   # the box's hop animates after it
    c = r['carry']
    assert c['mouth'] != 'ball' and c['paws'] != 'pounce' and c['later'] == ['nade-cat'], c   # put away as it carries it: no ball left in its mouth
    assert c['again'] == {'mouth': c['again']['mouth'], 'balls': 1, 'at': FOOT} and c['again']['mouth'] != 'ball', c['again']   # taken again at once: one ball, at the foot
    l = r['leap']
    assert l['paws'] not in ('pounce', 'grab') and l['pose'] == 'loaf' and not {'nade-leap', 'nade-furi'} & set(l['at']) and l['later'] == ['nade-cat'] and l['timers'] == 0, l   # the teaser put away as it springs: its paws down, up
    w = r['walk']
    assert w['walks'] and all(a == 'nadeLeave' for a in w['walks']) and w['timers'] == 0, w   # ぎん's walk-off animates; the card shut, no timer left
    assert r['errs'] == [], r['errs']

def test_reduced_motion_still_counts(b):
    # spec §6.1 (decision 8): motion reduced — no hop, no slide, nothing moving on the card — and every play above still happens and counts:
    # the treat licked up, into the box, あずき's peek tapped, みかん stuck, the zabuton and だいきち's 10 s, こてつ's kick (the cushion gone at
    # once). Task 4 (decision 5): the teaser's pounce — its waits kept (the 1 s wiggle, the 0.4 s before it lands), no rump wiggling —, a
    # brushing (its tufts drawn, not floating), the ball thrown (where it was tapped at once, no roll) and fetched
    r = json.loads(ev(b, "(async () => { " + KITTED + """ const errs = []; window.addEventListener('error', (e) => errs.push(String(e.message)));
      const out = {}, R0 = Math.random, anims = () => document.querySelector('.nade-scene').getAnimations({ subtree: true }).length; await go('nekojima', 16); own(['hako', 'zabuton'], 4);
      await fresh('kuro'); let L = clock(); take('oyatsu'); let c = PT.toC(PT.spotXY('chin')); PT.P('pointerdown', ...c); await until(() => at(L, 'perori') !== null, 6000); PT.P('pointerup', ...c);
      out.treat = { plays: sess().plays, fed: NK.fedToday('kuro'), still: document.querySelector('.nade-scene').classList.contains('nade-still') };
      await fresh('kuro'); L = clock(); const hops = [], hop = () => { const g = document.querySelector('.nade-cat.nade-hop'); if (g) hops.push(g.getAnimations().map((a) => a.animationName).join()); };
      new MutationObserver(hop).observe(document.querySelector('.nade-cat'), { attributes: true, attributeFilter: ['class'] });
      take('hako'); const a0 = anims(); await until(() => at(L, 'suppori') !== null, 6000); out.box = { plays: sess().plays, pose: NADE.now().pose, hops, anims: [a0, anims()] };
      await fresh('ko2'); take('hako'); await until(() => NADE.now().peek, 6000); PT.touch('head'); out.peek = sess();
      await go('nekojima', 20); await fresh('chatora'); L = clock(); const m0 = NADE.now().mood; take('hako'); await until(() => at(L, 'mugyu') !== null, 6000); await until(() => NADE.now().pose === 'loaf', 6000);
      out.stuck = { mood: [m0, NADE.now().mood], hate: state.neko.bond.chatora.hate };
      Math.random = () => 0.9; await go('nekojima', 12); await fresh('tora'); L = clock(); take('zabuton'); await until(() => at(L, 'suya') !== null, 6000); await until(() => sess().still10, 6000);
      out.zabuton = Object.assign(sess(), { pose: NADE.now().pose, anims: anims() }); Math.random = R0;
      await go('nekojima', 16); await fresh('ko1'); L = clock(); take('zabuton'); await until(() => at(L, 'keri') !== null, 6000); const gone = props();
      await until(() => NADE.now().pose === 'loaf', 4000); out.kick = { gone, hate: state.neko.bond.ko1.hate, anims: anims() };
      own(['jarashi', 'brush', 'ball']); await fresh('kuro'); L = clock(); const T = trail(); take('jarashi'); const g = grip(), s0 = performance.now(); let still = 0;
      await g.wiggle(""" + json.dumps(NEAR) + """, () => { still = Math.max(still, anims()); return at(L, 'pashi') !== null; }); g.lift();
      out.teaser = Object.assign(sess(), { crouch: (T.find((e) => e.pose === 'crouch') || { t: 0 }).t - s0, land: at(L, 'pashi') - at(L, 'shu'), furi: at(L, 'furi') !== null, anims: still });
      await fresh('kuro'); take('brush'); for (let i = 0; i < 4; i++) PT.stroke('back', 1);
      out.brush = Object.assign(sess(), { tufts: document.querySelectorAll('.nade-stage .nade-goods .nade-tuft').length, anims: anims() });
      await fresh('kuro'); take('ball'); tapAt([290, 412]); const at0 = ballAt(), thrownAnims = anims(); await until(() => sess().fetch === 1, 4000);
      out.ball = Object.assign(sess(), { at0, anims: [thrownAnims, anims()], foot: ballAt() });
      NADE.close('route'); out.errs = errs; return JSON.stringify(out); })()"""))
    assert r['treat'] == {'plays': {'oyatsu': 1}, 'fed': True, 'still': True}, r['treat']
    assert r['box']['plays'] == {'hako': 1} and r['box']['pose'] == 'box' and r['box']['hops'] and not any(r['box']['hops']) and r['box']['anims'] == [0, 0], r['box']   # in, no hop moving
    assert r['peek']['peeks'] == 1 and r['peek']['plays'] == {'hako': 1}, r['peek']
    assert r['stuck']['mood'][1] == r['stuck']['mood'][0] - 10 and r['stuck']['hate'] is True, r['stuck']
    z = r['zabuton']
    assert z['plays'] == {'zabuton': 1} and z['still10'] is True and z['pose'] == 'zabuton' and z['anims'] == 0, z
    assert r['kick']['gone'] == 0 and r['kick']['hate'] is True and r['kick']['anims'] == 0, r['kick']   # the cushion gone at once
    t = r['teaser']   # at the page's pace (0.1)
    assert t['pounce'] == 1 and t['plays'] == {'jarashi': 1} and t['furi'] and t['anims'] == 0, t   # crouched, its rump still, pounced: a play
    assert 0.9 * 100 <= t['crouch'] <= 100 + 150 and 0.9 * 40 <= t['land'] <= 40 + 150, t   # its waits kept: the 1 s wiggle, the 0.4 s
    br = r['brush']
    assert br['brushings'] == 1 and br['plays'] == {'brush': 1} and br['tufts'] >= 1 and br['anims'] == 0, br   # a brushing, its tufts still
    bl = r['ball']
    assert bl['at0'] == [290, 412] and bl['anims'] == [0, 0] and bl['fetch'] == 1 and bl['plays'] == {'ball': 1} and bl['foot'] == FOOT, bl   # there at once; fetched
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
                failed += 1; print("FAIL", t.__name__, "-", str(err)[:1500])
    finally:
        srv.terminate()
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
