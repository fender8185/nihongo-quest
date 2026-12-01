"""test build (2026-11-09): the town's events — when the next one opens (the unit passed, or the one studied learned far enough;
no days between them, 2026-11-10), who is where by the hour, the mark on the one waiting, the talk with reply choices, the 言靈
for finishing; the bed (2026-11-10): after the day's practice a sleep moves the world on to 8, 12, 17 or 20 o'clock for the day."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8812
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)])[-1]

# a main-course account at m1, nothing learned; helpers: a study day, an m-unit begun, fake events in place of the real ones
FRESH = """state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm1';
  state.srs = {}; state.dailyLogs = {}; state.town = { done: {}, seen: {}, stops: {} }; saveState(); DAILY_CACHE = null; localStorage.removeItem('nq_wake'); TOWNEV.clock = null;
  const study = (...ds) => ds.forEach((d) => { state.dailyLogs[d] = { date: d, vocabCount: 3, grammarCount: 2, quizCount: 0, bonusCount: 0, minutes: 2, topics: [], mistakeTopics: [] }; });
  const begin = (u) => { const g = REG.grammar.find((x) => x.u === u); state.srs['g:' + g.id] = { n: 1, last: '2026-11-01' }; };
  const fake = (list) => { TOWN.EVENTS = list.map(([id, u, who, at, more]) => Object.assign({ id, u, who, at, title: id, lines: [[who, 'はい。', '是。']] }, more || {})); };
  const learn = (u, f) => { const gs = REG.grammar.filter((x) => x.u === u); gs.slice(0, Math.ceil(gs.length * f)).forEach((g) => { state.srs['g:' + g.id] = { n: 1, last: '2026-11-01' }; }); };
  const doneToday = (yes) => { dayProgress = () => (yes ? { done: 3, left: 0, total: 3 } : { done: 1, left: 2, total: 3 }); };
  const ids = () => TOWNEV.due().map((e) => e.id);"""

def test_first_event_needs_the_unit_begun(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['a1', 'm1', 'kenta', 'town']]);
      const before = ids(); begin('m1'); return JSON.stringify({ before, after: ids() }); })()"""))
    assert r == {'before': [], 'after': ['a1']}, r

def test_events_of_the_unit_studied_open_as_its_grammar_is_learned(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake(['a1', 'a2', 'a3', 'a4', 'a5'].map((id) => [id, 'm1', 'kenta', 'town']));
      const at = [ids()]; begin('m1'); at.push(ids()); learn('m1', 0.4); at.push(ids()); learn('m1', 1); at.push(ids());
      return JSON.stringify(at); })()"""))
    assert r == [[], ['a1'], ['a1', 'a2', 'a3'], ['a1', 'a2', 'a3', 'a4', 'a5']], r   # the first once begun, then one more each fifth learned

def test_no_study_days_between_events(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['a1', 'm1', 'kenta', 'town'], ['a2', 'm1', 'kenta', 'town', { after: 'a1' }], ['b1', 'm2', 'kenta', 'town']]);
      learn('m1', 1); const first = ids(); TOWNEV.finish('a1'); const sameDay = ids();
      state.currentUnit = 'm3'; begin('m3'); const passed = ids();
      return JSON.stringify({ first, sameDay, passed }); })()"""))
    assert r == {'first': ['a1'], 'sameDay': ['a2'], 'passed': ['a2', 'b1']}, r   # the next is open the day one is done; units passed open whole

def test_pre_stage_only_reaches_m0(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['p1', 'm0', 'miku', 'town'], ['a1', 'm1', 'kenta', 'town']]);
      state.stage = 'pre'; state.currentUnit = 'm1'; const none = ids(); state.srs['k:a'] = { n: 1 };
      return JSON.stringify({ reached: TOWNEV.reachedIdx(), none, then: ids() }); })()"""))
    assert r == {'reached': 0, 'none': [], 'then': ['p1']}, r   # m0 begins with anything learned

def test_one_waiting_and_a_closed_place_lets_the_next_through(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['c1', 'm1', 'hina', 'town'], ['c2', 'm1', 'kenta', 'town']]); learn('m1', 1);
      const wd = new Date(2026, 10, 10), we = new Date(2026, 10, 14);   /* a Tuesday, a Saturday */
      const w = (h, d) => { const x = TOWNEV.waiting(h, d); return x && [x.ev.id, x.place, x.spot]; };
      return JSON.stringify({ morning: w(10, wd), evening: w(17, wd), weekend: w(10, we), night: w(3, wd) }); })()"""))
    assert r == {'morning': ['c2', 'town', 'bakery'], 'evening': ['c1', 'town', 'flowers'], 'weekend': ['c1', 'town', 'flowers'], 'night': None}, r

def test_an_event_waiting_two_study_days_finds_its_host_at_any_hour(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['c1', 'm1', 'hina', 'town'], ['n1', 'm1', 'kenta', 'town', { after: 'c1', when: 'night' }]]); begin('m1');
      const wd = new Date(2026, 10, 10), w = (h) => { const x = TOWNEV.waiting(h, wd); return x && [x.ev.id, x.spot]; };
      const soon = w(9); study('2026-11-02'); const one = w(9); study('2026-11-03'); const two = w(9);
      return JSON.stringify({ soon, one, two }); })()"""))
    assert r == {'soon': None, 'one': None, 'two': ['c1', 'flowers']}, r   # two study days on, 陽菜 waits at her shop whatever the hour

def test_open_hours_wrap_past_midnight(b):
    r = json.loads(ev(b, "JSON.stringify([TOWNEV.isOpen('izakaya', 0.5), TOWNEV.isOpen('izakaya', 12), TOWNEV.isOpen('izakaya', 20), TOWNEV.isOpen('bakery', 13.9), TOWNEV.isOpen('bakery', 14), TOWNEV.isOpen('beach', 3)])"))
    assert r == [True, False, True, True, False, True], r

def test_finishing_gives_10_koto_once(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['a1', 'm1', 'kenta', 'town', { lines: [['kenta', 'はい。', '是。'], ['miku', 'うん。', '嗯。']] }]]); begin('m1');
      const k0 = kotoBalance(); TOWNEV.finish('a1'); const k1 = kotoBalance(); TOWNEV.finish('a1');
      return JSON.stringify({ gain: k1 - k0, again: kotoBalance() - k1, done: state.town.done.a1 === todayStr(), seen: state.town.seen, due: ids() }); })()"""))
    assert r == {'gain': 10, 'again': 0, 'done': True, 'seen': {'kenta': 1, 'miku': 1}, 'due': []}, r

def test_an_old_save_without_town_loads(b):
    js = """(() => { const s = JSON.parse(JSON.stringify(state)); delete s.town; const n = normalizeState(s);
      return JSON.stringify({ town: n.town }); })()"""
    r = json.loads(ev(b, js))
    assert r == {'town': {'done': {}, 'seen': {}, 'stops': {}, 'talks': {}}}, r

# ---- the town: its shops, their hours, the people where their hours put them ----
TOWN_AT = """const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const toastText = () => [...document.querySelectorAll('#toast, .toast')].map(t => t.textContent).join(' ');
  const go = async (place, h, day) => { TOWNEV.clock = { h, day: day || new Date(2026, 10, 10) }; localStorage.removeItem('nq_hero'); location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); };"""

def test_town_has_the_new_shops(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); await go('town', 12);
      return JSON.stringify([...y().querySelectorAll('.town-shop')].map(e => e.dataset.shop)); })()"""))
    assert r == ['salon', 'bakery', 'shokudo', 'cafe', 'flowers', 'izakaya', 'goods'], r

def test_a_shop_whose_owner_you_have_not_met_is_still_preparing(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); await go('town', 12);
      const shut = y().querySelector('.shop-front[data-shop="flowers"]').classList.contains('closed'); y().querySelector('.town-shop[data-shop="flowers"]').click(); await wait(100);
      return JSON.stringify({ shut, toast: toastText(), hina: !!y().querySelector('.npc-hina') }); })()"""))
    assert r['shut'] and '準備中' in r['toast'] and not r['hina'], r

def test_a_closed_shop_says_its_hours(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.kenta = 1; await go('town', 3);
      const shut = y().querySelector('.shop-front[data-shop="bakery"]').classList.contains('closed'); y().querySelector('.town-shop[data-shop="bakery"]').click(); await wait(100);
      const night = toastText(); await go('town', 9); const open = !y().querySelector('.shop-front[data-shop="bakery"]').classList.contains('closed');
      return JSON.stringify({ shut, night, open, kenta: !!y().querySelector('.npc-kenta') }); })()"""))
    assert r['shut'] and '6' in r['night'] and '14' in r['night'] and r['open'] and r['kenta'], r

def test_people_stand_where_their_hours_say(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.hina = 1; state.met = { koharu: 1 };
      await go('town', 17); const eve = [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort();
      await go('town', 10); const morning = [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort();
      await go('town', 10, new Date(2026, 10, 14)); const sat = [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort();
      return JSON.stringify({ eve, morning, sat }); })()"""))
    assert r == {'eve': ['hina', 'koharu'], 'morning': ['koharu'], 'sat': ['hina', 'koharu']}, r   # 陽菜 at school on a weekday morning

def test_the_izakaya_is_shut_by_day(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); await go('town', 12);
      return JSON.stringify(y().querySelector('.shop-front[data-shop="izakaya"]').classList.contains('closed')); })()"""))
    assert r is True, r

def test_someone_with_nothing_on_says_a_word_of_the_units_reached(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.kenta = 1;
      TOWN.CHAT.kenta = [['m0', 'いらっしゃい！', '歡迎光臨！'], ['m9', 'まだだよ。', '還沒。']]; await go('town', 9);
      y().querySelector('.npc-kenta').click(); let t = null; for (let i = 0; i < 120 && !t; i++) { await wait(50); t = document.querySelector('.talk'); }
      const chat = t.querySelector('[data-go="chat"]'); if (chat) { chat.click(); await wait(50); t.click(); await wait(50); t = document.querySelector('.talk'); }   // the baker sells bread (2026-11-13): おしゃべり, not ちゅうもん — said, then a tap
      return JSON.stringify({ name: t.querySelector('.talk-name').textContent, ja: t.querySelector('.talk-ja').textContent.trim() }); })()"""))
    assert r['name'].startswith('森 健太') and r['ja'] == 'いらっしゃい！', r

# ---- the one waiting: its mark, the way to it, a word on entering 書房 ----
def test_one_mark_on_the_waiting_person(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'kenta', 'town'], ['a2', 'm1', 'lin', 'town']]); begin('m1'); state.town.seen.lin = 1;
      await go('town', 9); const marks = [...y().querySelectorAll('.ev-mark')].map(m => m.closest('.npc').dataset.npc);
      return JSON.stringify({ marks, people: [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort() }); })()"""))
    assert r == {'marks': ['kenta'], 'people': ['kenta', 'lin']}, r   # 健太 not met yet, there for his event

def test_no_red_dot_points_the_way_to_someone_waiting(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'mugi', 'beach']]); begin('m1'); state.met = { koharu: 1, mugi: 1 };
      const dots = []; for (const p of ['outside', 'street', 'town', 'beach']) { await go(p, 9); dots.push(y().querySelectorAll('.ev-dot').length); }
      const mark = [...y().querySelectorAll('.ev-mark')].map((m) => m.closest('.npc').dataset.npc);
      return JSON.stringify({ dots, mark }); })()"""))
    assert r == {'dots': [0, 0, 0, 0], 'mark': ['mugi']}, r   # (2026-11-10, the user) people find them themselves: only the ！ over the one waiting

def test_entering_the_study_says_nothing_about_who_waits_where(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'kenta', 'town'], ['n1', 'm1', 'nakamura', 'izakaya', { when: 'night' }]]); begin('m1');
      state.met = { koharu: 1, mugi: 1 }; const said = []; toast = (m) => said.push(m); TOWNEV.clock = { h: 9, day: new Date(2026, 10, 10) };
      const look = async () => { location.hash = '#/today'; document.getElementById('view').innerHTML = ''; route(); await wait(400); };
      doneToday(false); await look(); doneToday(true); await look(); TOWNEV.clock = null; return JSON.stringify(said); })()"""))
    assert r == [], r   # (2026-11-10, the user) less pressure: 町の手帳 says how many are open, nothing says where

# ---- the talk: several people, reply choices, glosses, the Chinese folded away, done ----
TALK_EV = """fake([['a1', 'm1', 'kenta', 'town', { title: '試吃', lines: [['kenta', '{経済|けいざい|經濟}だ！', '是經濟！'],
      { ask: '回答健太', opts: [['はい。', 1, '是。'], ['いいえ。', 0, '不對喔']], pt: 'm1' }, ['miku', 'よし！', '好！']] }]]); begin('m1');
  await go('town', 9); const k0 = kotoBalance(); y().querySelector('.npc-kenta').click();
  let t = null; for (let i = 0; i < 120 && !t; i++) { await wait(50); t = document.querySelector('.talk'); }
  const card = () => ({ name: t.querySelector('.talk-name') && t.querySelector('.talk-name').firstChild.textContent, ja: t.querySelector('.talk-ja') && t.querySelector('.talk-ja').textContent.trim(),
    opts: [...t.querySelectorAll('.talk-opt')].sort((a, b) => a.dataset.pick - b.dataset.pick).map(o => o.className.includes('wrong') ? 'x' : '-').join(''), why: (t.querySelector('.talk-why') || {}).textContent || '' });"""

def test_a_line_shows_its_gloss_and_folds_the_chinese(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + TALK_EV + """
      const first = { gloss: t.querySelector('.talk-gloss').textContent, hidden: t.querySelector('.talk-zh').classList.contains('hide'), ja: card().ja };
      t.querySelector('[data-talk="zh"]').click(); const shown = !t.querySelector('.talk-zh').classList.contains('hide');
      return JSON.stringify({ first, shown, still: card().name }); })()"""))
    assert '經濟' in r['first']['gloss'] and r['first']['hidden'] and r['first']['ja'].startswith('経済'), r
    assert r['shown'] and r['still'] == '森 健太', r   # 中文 opens the Chinese, the line stays

def test_a_wrong_reply_shakes_and_stays(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + TALK_EV + """
      t.click(); await wait(30); const ask = card(); t.click(); await wait(30); const tapped = card();
      t.querySelector('.talk-opt[data-pick="1"]').click(); await wait(30); const wrong = card();
      return JSON.stringify({ ask, tapped, wrong }); })()"""))
    assert r['ask']['opts'] == '--' and r['ask']['name'] == '我', r   # the hero's turn: two replies
    assert r['tapped']['opts'] == '--', r   # a tap beside them does not go on
    assert r['wrong']['opts'] == '-x' and r['wrong']['why'] == '不對喔', r

def test_reply_choices_are_shown_in_an_order_of_their_own_which_stays_on_a_wrong_try(b):
    # 2026-11-13: events.js lists the right reply first (all of them); shown as written, the first was always right
    r = json.loads(ev(b, """(async () => { const wait = (ms) => new Promise(q => setTimeout(q, ms)), firsts = new Set(); let kept = true;
      const L = [{ ask: '?', opts: [['あ', 1, 'a'], ['い', 0, 'i'], ['う', 0, 'u'], ['え', 0, 'e']], pt: 'm1' }];
      for (let n = 0; n < 12; n++) {
        TALK.open(document.body, 'kenta', L, null, null, { ev: true }); await wait(10);
        const seq = () => [...document.querySelectorAll('.talk-opt')].map((o) => o.dataset.pick).join('');
        const was = seq(), tried = document.querySelector('.talk-opt:not([data-pick="0"])'); firsts.add(was[0]); tried.click(); await wait(10);
        const shook = [...document.querySelectorAll('.talk-opt.shake')].map((o) => o.dataset.pick).join('');
        if (seq() !== was || shook !== tried.dataset.pick) kept = false; TALK.close();
      }
      return JSON.stringify({ firsts: [...firsts].length, kept }); })()"""))
    assert r['firsts'] >= 2 and r['kept'], r   # the right one not always first; a wrong try leaves the order as it was and shakes the one tried

def test_a_finger_on_the_waiting_persons_mark_opens_their_talk(b):
    # 2026-11-30 (the user from the phone, on 高橋's: 點不太到): the 「！」 let a tap through to the lawn behind it, and the hero walked
    # there; now on it or about it is theirs (markHost). A trusted tap (the browser's own hit-testing, as a finger's) on its top
    # (never theirs before) or just outside it: their talk and nothing else, on a phone and on a wide screen
    for w, h in ((390, 664), (1280, 800)):
        for where in ('top', 'out'):
            setup = "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'kenta', 'town']]); begin('m1'); await go('town', 9);
              const n = y().querySelector('.npc-kenta'); yCamTo(y(), +n.dataset.x); await wait(400);
              window.__acts = []; Object.keys(ACTIONS).forEach((k) => { const f = ACTIONS[k]; ACTIONS[k] = (el, e) => { window.__acts.push(k + ':' + (el.dataset.npc || el.dataset.to || el.dataset.use || '')); return f(el, e); }; });
              const r = n.querySelector('.ev-mark').getBoundingClientRect(), R = r.width / 2; window.__wait = wait; window.__d = Math.round(r.width);
              window.__pt = [Math.round(r.left + R), Math.round(r.top + R + (""" + ("-.6 * R" if where == 'top' else "-(R + 5)") + """))]; return 1; })()"""
            went = """(async () => { const t0 = Date.now(); while (!document.querySelector('.talk') && Date.now() - t0 < 5000) await __wait(50);
              return JSON.stringify({ acts: __acts, talk: !!document.querySelector('.talk'), d: __d, pt: __pt }); })()"""
            r = json.loads(b.run([("metrics", (w, h, w < 600)), ("nav", URL), ("wait", READY), ("eval", setup), ("tap", "window.__pt"), ("eval", went)])[-1])
            assert r['acts'] == ['npc-talk:kenta'] and r['talk'], (w, h, where, r)

def test_the_right_reply_is_said_and_the_event_finishes_with_10_koto(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + TALK_EV + """
      t.click(); await wait(30); t.querySelector('.talk-opt[data-pick="0"]').click(); await wait(30); const said = card();
      t.click(); await wait(30); const next = card(); t.click(); await wait(400);
      return JSON.stringify({ said, next, open: !!document.querySelector('.talk'), done: !!state.town.done.a1, gain: kotoBalance() - k0, mark: !!y().querySelector('.ev-mark'), seen: state.town.seen }); })()"""))
    assert r['said']['name'] == '我' and r['said']['ja'] == 'はい。' and r['said']['opts'] == '', r
    assert r['next']['name'] == '美玖' and r['next']['ja'] == 'よし！', r
    assert not r['open'] and r['done'] and r['gain'] == 10 and not r['mark'] and r['seen'] == {'kenta': 1, 'miku': 1}, r

def test_a_line_in_chinese_only_shows_no_japanese(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'lin', 'town', { lines: [['lin', '', '（用中文）你好！']] }]]); begin('m1');
      await go('town', 12); y().querySelector('.npc-lin').click(); let t = null; for (let i = 0; i < 120 && !t; i++) { await wait(50); t = document.querySelector('.talk'); }
      return JSON.stringify({ ja: !!t.querySelector('.talk-ja'), zh: t.querySelector('.talk-zh').textContent, hidden: t.querySelector('.talk-zh').classList.contains('hide'), btn: !!t.querySelector('[data-talk="zh"]') }); })()"""))
    assert r == {'ja': False, 'zh': '（用中文）你好！', 'hidden': False, 'btn': False}, r

def test_every_written_event_plays_to_its_end(b):
    # events.js as written: each event opens in the talk, every line shows (furigana, no stray braces), each reply choice is
    # answered right first time, and the last line closes it
    r = json.loads(ev(b, """(() => { const root = document.body, bad = [];
      for (const e of TOWN.EVENTS) {
        let ended = false, guard = 0; TALK.open(root, e.who, e.lines, () => { ended = true; }, null, { ev: true });
        while (!ended && guard++ < 200) {
          const t = document.querySelector('.talk'); if (/[{}|]/.test(t.textContent)) bad.push(e.id + ': ' + t.textContent.slice(0, 40));
          const opts = t.querySelectorAll('.talk-opt'); if (opts.length) { const L = e.lines.find((l, i) => !Array.isArray(l) && t.querySelector('.talk-name span').textContent === l.ask);
            t.querySelector(`.talk-opt[data-pick="${L.opts.findIndex((o) => o[1])}"]`).click(); } else t.click();
        }
        if (!ended) bad.push(e.id + ': did not end');
      }
      return JSON.stringify({ n: TOWN.EVENTS.length, bad }); })()"""))
    assert r['n'] >= 5 and r['bad'] == [], r

# ---- pass 1: まんぷく食堂 and 居酒屋とり吉, walked into ----
def test_the_shokudo_is_walked_into_while_open_and_left_by_its_door(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.tome = 1; state.town.seen.go = 1; await go('town', 12);
      y().querySelector('.town-shop[data-shop="shokudo"]').click(); for (let i = 0; i < 100 && location.hash !== '#/shokudo'; i++) await wait(50); await wait(300);
      const inside = { place: y().dataset.place, room: !!y().querySelector('.indoor-land'), indoor: y().classList.contains('indoor'), people: [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort() };
      y().querySelector('.way-btn[data-to="town"]').click(); for (let i = 0; i < 100 && location.hash !== '#/town'; i++) await wait(50);
      return JSON.stringify({ inside, back: location.hash }); })()"""))
    assert r['inside'] == {'place': 'shokudo', 'room': True, 'indoor': True, 'people': ['go', 'tome']} and r['back'] == '#/town', r

def test_the_izakaya_lets_you_in_only_at_night(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.teppei = 1; await go('town', 12);
      y().querySelector('.town-shop[data-shop="izakaya"]').click(); await wait(200); const day = { hash: location.hash, toast: toastText() };
      await go('town', 20); y().querySelector('.town-shop[data-shop="izakaya"]').click(); for (let i = 0; i < 100 && location.hash !== '#/izakaya'; i++) await wait(50); await wait(300);
      return JSON.stringify({ day, night: location.hash, teppei: !!y().querySelector('.npc-teppei') }); })()"""))
    assert r['day']['hash'] == '#/town' and '18' in r['day']['toast'], r
    assert r['night'] == '#/izakaya' and r['teppei'], r

def test_a_shop_opens_its_door_the_first_time_an_event_waits_inside(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['s1', 'm1', 'tome', 'shokudo']]); begin('m1'); await go('town', 12);
      const st = TOWNEV.shopState('shokudo'), dot = !!y().querySelector('.ev-dot');
      y().querySelector('.town-shop[data-shop="shokudo"]').click(); for (let i = 0; i < 100 && location.hash !== '#/shokudo'; i++) await wait(50); await wait(300);
      return JSON.stringify({ st, mark: [...y().querySelectorAll('.ev-mark')].map(m => m.closest('.npc').dataset.npc) }); })()"""))
    assert r == {'st': 'open', 'mark': ['tome']}, r

def test_people_indoors_are_drawn_closer_up_than_in_town(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.tome = 1; state.town.seen.go = 1; state.town.seen.kenta = 1;
      const k = (sel) => Number(/scale\(([\d.]+)\)/.exec(y().querySelector(sel).style.transform)[1]);
      await go('town', 12); const town = k('.npc-kenta'); await go('shokudo', 12); const room = k('.npc-tome'), hero = k('.yhero');
      return JSON.stringify({ town, room, hero }); })()"""))
    assert r['town'] < 0.5 and r['room'] > 0.6 and r['hero'] > 0.6, r   # the counter comes to their middle, not over their heads

# ---- review fixes (pass 0) ----
def test_mugi_hosts_nothing_before_he_has_knocked(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['k1', 'm1', 'kenta', 'town'], ['g1', 'm1', 'mugi', 'beach'], ['k2', 'm1', 'kenta', 'town']]); learn('m1', 1);
      state.met = { koharu: Date.now() - 86400000 }; state.koto.sets = { dev: 1 }; state.town.done.k1 = '2026-11-01'; study('2026-11-02', '2026-11-03', '2026-11-04', '2026-11-05', '2026-11-06');
      const wd = new Date(2026, 10, 10), w = (h) => { const x = TOWNEV.waiting(h, wd); return x && x.ev.id; };
      return JSON.stringify({ due: ids(), noon: w(12), late: w(23), visitor: NPC.visitor() }); })()"""))
    assert r == {'due': ['k2'], 'noon': 'k2', 'late': 'k2', 'visitor': 'mugi'}, r   # not 'g1' before he knocks; the one after him goes on

def test_the_town_redraws_when_an_event_ends_and_when_the_hour_moves_on(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + TALK_EV + """
      t.click(); await wait(30); t.querySelector('.talk-opt[data-pick="0"]').click(); await wait(30); t.click(); await wait(30); t.click(); await wait(400);
      const shut = y().querySelector('.shop-front[data-shop="bakery"]').classList.contains('closed');
      TOWNEV.clock = { h: 23, day: new Date(2026, 10, 10) }; sceneMinute(); await wait(300);
      return JSON.stringify({ shut, kenta: !!y().querySelector('.npc-kenta'), place: y().dataset.place }); })()"""))
    assert r == {'shut': False, 'kenta': False, 'place': 'town'}, r   # 健太 met: his bakery open at once; at 23 he has gone home

def test_tapping_someone_who_has_left_says_so(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.kenta = 1; await go('town', 9);
      const k = y().querySelector('.npc-kenta'); TOWNEV.clock = { h: 23, day: new Date(2026, 10, 10) }; k.click(); await wait(200);
      return JSON.stringify({ toast: toastText(), talk: !!document.querySelector('.talk') }); })()"""))
    assert '離開' in r['toast'] and not r['talk'], r

# ---- pass 2: the bus, 駅前, 町の手帳 ----
BUS = """const board = async () => { for (let i = 0; i < 120 && !document.querySelector('.bus-board'); i++) await wait(50); return document.querySelector('.bus-board'); };"""

def test_the_bus_goes_to_a_stop_opened_and_back(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + BUS + """ fake([]); state.town.stops.station = 1; state.town.seen.harada = 1; await go('street', 12);
      y().querySelector('[data-act="bus-stop"]').click(); const bd = await board();
      const stops = [...bd.querySelectorAll('[data-bus]')].map(x => [x.dataset.bus, x.disabled]);
      bd.querySelector('[data-bus="station"]').click(); for (let i = 0; i < 120 && location.hash !== '#/station'; i++) await wait(50); await wait(300);
      const there = { place: y().dataset.place, harada: !!y().querySelector('.npc-harada') };
      y().querySelector('[data-act="bus-stop"]').click(); const bd2 = await board(); const back = [...bd2.querySelectorAll('[data-bus]')].filter(x => !x.disabled).map(x => x.dataset.bus);
      bd2.querySelector('[data-bus="street"]').click(); for (let i = 0; i < 120 && location.hash !== '#/street'; i++) await wait(50);
      return JSON.stringify({ stops, there, back, home: location.hash }); })()"""))
    assert r['stops'] == [['station', False], ['sento', True], ['shrine', True], ['castle', True], ['kominkan', False], ['chinatown', False]], r   # 公民館, 中華街: open from the first day (2026-11-14)
    assert r['there'] == {'place': 'station', 'harada': True} and r['back'] == ['street', 'kominkan', 'chinatown'] and r['home'] == '#/street', r

# 2026-11-14 (新手第一週): 公民館 and 中華街 are on the line from the first day, open before meeting anyone
def test_on_the_first_day_the_bus_goes_to_the_hall_and_chinatown(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + BUS + """ fake([]); await go('street', 12);
      y().querySelector('[data-act="bus-stop"]').click(); const bd = await board();
      return JSON.stringify({ open: [...bd.querySelectorAll('[data-bus]')].filter(x => !x.disabled).map(x => x.dataset.bus), note: bd.textContent.includes('還沒有開通') }); })()"""))
    assert r == {'open': ['kominkan', 'chinatown'], 'note': False}, r

def test_taro_waits_by_the_bus_stop_in_the_morning(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.taro = 1; await go('street', 9); const am = !!y().querySelector('.npc-taro');
      await go('street', 15); const pm = !!y().querySelector('.npc-taro'); return JSON.stringify({ am, pm }); })()"""))
    assert r == {'am': True, 'pm': False}, r

def test_the_town_notebook_lists_people_met_and_replays_without_koto(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'kenta', 'town', { title: '試吃', lines: [['kenta', 'はい。', '是。']] }]]); state.town.seen.kenta = 1; state.town.done.a1 = '2026-11-01'; state.koto.found['ev-a1'] = 10;
      const k0 = kotoBalance(); DIARY.open(); document.querySelector('.diary [data-diary="tab-town"]').click(); await wait(50);
      const cover = document.querySelector('.diary').textContent; document.querySelector('.diary [data-page-of="kenta"]').click(); await wait(50);
      const book = document.querySelector('.diary').textContent; document.querySelector('.diary [data-replay="a1"]').click(); await wait(50);
      const talk = !!document.querySelector('.talk'), gone = !document.querySelector('.diary'); document.querySelector('.talk').click(); await wait(50);
      const page = document.querySelector('.diary .tb-page');
      return JSON.stringify({ kenta: cover.includes('森 健太') && book.includes('森 健太'), title: book.includes('試吃'), talk, gone, back: !!page && page.dataset.id === 'kenta', koto: kotoBalance() - k0 }); })()"""))
    assert r == {'kenta': True, 'title': True, 'talk': True, 'gone': True, 'back': True, 'koto': 0}, r   # back on his page

# 2026-11-10 (the user): a page each, turned over; those not met yet have theirs too, all of it blurred; each page keeps the talks had
def test_the_town_notebook_has_a_page_for_everyone_blurred_until_met_with_the_talks_had(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([['a1', 'm1', 'kenta', 'town', { title: '試吃', lines: [['kenta', '{新|あたら}しいパン！', '新麵包！'], ['miku', 'おいしい！', '好吃！'], { ask: '回答', opts: [['はい。', 1, '是。'], ['いいえ。', 0, '不對']], pt: 'm1' }] }]]);
      state.town.seen = { kenta: 1, miku: 1 }; state.town.done.a1 = '2026-11-01';
      DIARY.open('town'); const d = () => document.querySelector('.diary'), page = () => d().querySelector('.tb-page');
      const n = Object.keys(TOWN.CAST).length, head = d().querySelector('.tb-count').textContent;
      d().querySelector('[data-page-of="kenta"]').click(); await wait(30); const kenta = { id: page().dataset.id, blur: page().classList.contains('blur'), text: page().textContent };
      d().querySelector('[data-diary="1"]').click(); await wait(30); const next = page().dataset.id;
      DIARY.close(); DIARY.open('town', 'nakamura'); const stranger = { blur: page().classList.contains('blur'), named: page().textContent.includes('中村') };
      DIARY.open('town', 'miku'); const miku = page().textContent.includes('試吃');
      DIARY.close(); return JSON.stringify({ n, head, kenta, next, stranger, miku }); })()"""))
    assert r['head'] == '1 / %d' % (r['n'] + 1), r   # the cover, then a page each
    assert r['kenta']['id'] == 'kenta' and r['kenta']['blur'] is False and all(w in r['kenta']['text'] for w in ['森 健太', 'パン屋', '試吃', '新麵包！', '好吃！', 'はい。']), r   # the talk had: their lines and the hero's answer
    assert r['next'] != 'kenta' and r['stranger'] == {'blur': True, 'named': False}, r   # turned over; one not met: there, blurred, no name
    assert r['miku'] is True, r   # a talk one spoke in is on their page too

def test_an_event_at_a_bus_stop_waits_for_the_stop_to_open(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['s1', 'm1', 'kobayashi', 'station'], ['t1', 'm1', 'kenta', 'town']]); learn('m1', 1);
      const before = ids(); state.town.stops.station = 1; return JSON.stringify({ before, after: ids() }); })()"""))
    assert r == {'before': ['t1'], 'after': ['s1', 't1']}, r

# ---- pass 4: 月の湯 ----
def test_the_bus_goes_to_the_bathhouse_once_its_stop_is_open(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + BUS + """ fake([]); state.town.stops = { station: 1, sento: 1 }; state.town.seen.matsu = 1; await go('street', 16);
      y().querySelector('[data-act="bus-stop"]').click(); const bd = await board(); bd.querySelector('[data-bus="sento"]').click();
      for (let i = 0; i < 120 && location.hash !== '#/sento'; i++) await wait(50); await wait(300);
      return JSON.stringify({ place: y().dataset.place, art: !!y().querySelector('.sento-land'), matsu: !!y().querySelector('.npc-matsu'), stop: !!y().querySelector('[data-act="bus-stop"]') }); })()"""))
    assert r == {'place': 'sento', 'art': True, 'matsu': True, 'stop': True}, r

# ---- pass 8: 稲荷神社 and its 緣日 by night ----
def test_the_shrine_holds_its_festival_by_night_with_people_in_yukata(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.stops = { station: 1, shrine: 1 }; state.town.seen.chihaya = 1; state.town.seen.tatsu = 1;
      await go('shrine', 12); const day = { place: y().dataset.place, stalls: !!y().querySelector('.shrine-land .ennichi'), people: [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort() };
      await go('shrine', 20); const night = { stalls: !!y().querySelector('.shrine-land .ennichi'), people: [...y().querySelectorAll('.npc')].map(e => e.dataset.npc).sort(), yukata: y().querySelector('.npc-chihaya').innerHTML !== day.html };
      return JSON.stringify({ day, night, dress: [TOWNEV.look('hina', 'shrine', 20).topStyle, TOWNEV.look('chihaya', 'shrine', 20).topStyle] }); })()"""))
    assert r['day'] == {'place': 'shrine', 'stalls': False, 'people': ['chihaya']}, r
    assert r['night']['stalls'] and r['night']['people'] == ['chihaya', 'tatsu'], r
    assert r['dress'] == ['yukata', 'hakui'], r   # 陽菜 in a yukata for the festival; 千早 works it in her miko's white and red

def test_the_bus_goes_on_to_the_castle_and_its_guide(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + BUS + """ fake([]); state.town.stops = { station: 1, castle: 1 }; state.town.seen.takahashi = 1; await go('station', 11);
      y().querySelector('[data-act="bus-stop"]').click(); const bd = await board(); const list = [...bd.querySelectorAll('[data-bus]')].filter(x => !x.disabled).map(x => x.dataset.bus);
      bd.querySelector('[data-bus="castle"]').click(); for (let i = 0; i < 120 && location.hash !== '#/castle'; i++) await wait(50); await wait(300);
      return JSON.stringify({ list, place: y().dataset.place, art: !!y().querySelector('.castle-land'), guide: !!y().querySelector('.npc-takahashi') }); })()"""))
    assert r == {'list': ['street', 'castle', 'kominkan', 'chinatown'], 'place': 'castle', 'art': True, 'guide': True}, r

# ---- the test site's tools in 町の手帳 (the user: try every stage's people on the test site) ----
def test_the_test_site_notebook_meets_everyone_sets_the_hour_and_plays_any_event(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)); const k0 = kotoBalance();
      DIARY.open('town'); const d = () => document.querySelector('.diary');
      const tools = !!d().querySelector('.town-tools'), listed = d().querySelectorAll('[data-try]').length;
      d().querySelector('[data-tool="meet"]').click(); await wait(30);
      const seen = Object.keys(TOWN.CAST).filter(id => TOWN.CAST[id].art !== 'npc').every(id => state.town.seen[id]), stops = Object.keys(state.town.stops).sort();
      d().querySelector('[data-tool="hour"][data-h="20"]').click(); const h = TOWNEV.clock && TOWNEV.clock.h;
      d().querySelector('[data-try="m10-3"]').click(); await wait(50); const talk = document.querySelector('.talk .talk-name').textContent;
      while (document.querySelector('.talk')) { const t = document.querySelector('.talk'), o = t.querySelectorAll('.talk-opt'); if (o.length) { const L = TOWN.EVENTS.find(e => e.id === 'm10-3').lines.find(l => !Array.isArray(l) && l.ask === t.querySelector('.talk-name span').textContent); t.querySelector(`.talk-opt[data-pick="${L.opts.findIndex(x => x[1])}"]`).click(); } else t.click(); await wait(10); }
      const after = { done: !!state.town.done['m10-3'], koto: kotoBalance() - k0, back: !!document.querySelector('.diary .town-tools') };
      d().querySelector('[data-tool="hour"][data-h="now"]').click();
      return JSON.stringify({ tools, listed, seen, stops, h, talk, after, real: TOWNEV.clock }); })()"""))
    assert r['tools'] and r['listed'] >= 55 and r['seen'] and r['stops'] == ['castle', 'chinatown', 'kominkan', 'sento', 'shrine', 'station'], r
    assert r['h'] == 20 and r['talk'].startswith('ソフィア'), r
    assert r['after'] == {'done': False, 'koto': 0, 'back': True} and r['real'] is None, r   # a try gives nothing and marks nothing done

# ---- the bed (2026-11-10): after the day's practice, a sleep to 8, 12, 17 or 20 o'clock; the time holds for the day ----
NEAR = """const real = () => { const d = new Date(); return d.getHours() + d.getMinutes() / 60; };
  const near = (a, x) => Math.abs(((a - x) % 24 + 36) % 24 - 12) < 0.1;"""

def test_the_bed_offers_the_times_only_after_the_days_practice(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ const said = []; toast = (m) => said.push(m); closeModal();
      doneToday(false); NAP.offer(); const before = { modal: !!document.querySelector('#modalRoot .modal'), said: said.join(' ') };
      doneToday(true); NAP.offer(); const opts = [...document.querySelectorAll('#modalRoot [data-act="nap-to"]')].map((x) => [Number(x.dataset.h), x.textContent.trim()]);
      closeModal(); return JSON.stringify({ before, opts }); })()"""))
    assert r['before']['modal'] is False and '今日練習' in r['before']['said'], r
    assert r['opts'] == [[8, '早上 8 點'], [12, '中午 12 點'], [17, '傍晚 5 點'], [20, '晚上 8 點']], r

def test_sleeping_moves_the_world_on_and_holds_it_for_the_day(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + NEAR + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)); const said = []; toast = (m) => said.push(m); doneToday(true);
      const r0 = near(sceneHour(), real()); NAP.to(20); const night = near(sceneHour(), 20), o1 = JSON.parse(localStorage.getItem('nq_wake')).off;
      NAP.to(8); const morning = near(sceneHour(), 8), o2 = JSON.parse(localStorage.getItem('nq_wake')).off;
      const ahead = Math.abs(sceneDate().getTime() - Date.now() - o2 * 3600000) < 5000; await wait(1000);
      localStorage.setItem('nq_wake', JSON.stringify({ day: '2026-01-01', off: o2 })); const back = near(sceneHour(), real());
      return JSON.stringify({ r0, night, morning, on: o1 > 0 && o2 > o1, ahead, back, said: said.join(' ') }); })()"""))
    assert {k: r[k] for k in ['r0', 'night', 'morning', 'on', 'ahead', 'back']} == {'r0': True, 'night': True, 'morning': True, 'on': True, 'ahead': True, 'back': True}, r
    assert '晚上 8 點' in r['said'] and '早上 8 點' in r['said'], r   # 晚上 → 早上 is the next morning: always on; the next day the phone's own time

def test_the_time_slept_to_stays_when_the_app_is_opened_again(b):
    out = b.run([("nav", URL), ("wait", READY), ("eval", "localStorage.setItem('nq_wake', JSON.stringify({ day: todayStr(), off: 5 })); '1'"),
                 ("nav", URL), ("wait", READY), ("eval", "(() => { " + NEAR + " const r = near(sceneHour(), real() + 5); localStorage.removeItem('nq_wake'); return JSON.stringify(r); })()")])
    assert json.loads(out[-1]) is True, out

def test_the_sleep_menu_marks_none_of_its_times(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ doneToday(true); state.met = { koharu: 1, mugi: 1 }; TOWNEV.clock = { h: 9.5, day: new Date(2026, 10, 10) };
      fake([['n1', 'm1', 'nakamura', 'izakaya', { when: 'night' }]]); begin('m1'); NAP.offer();
      const times = [...document.querySelectorAll('#modalRoot [data-act="nap-to"]')].map((x) => [Number(x.dataset.h), x.children.length]); closeModal();
      TOWNEV.clock = null; return JSON.stringify(times); })()"""))
    assert r == [[8, 0], [12, 0], [17, 0], [20, 0]], r   # the four times, none marked (2026-11-10)

def test_the_bed_can_be_moved_but_not_put_away(b):
    r = json.loads(ev(b, """(() => { const s = JSON.parse(JSON.stringify(state)); delete s.placed.bed; const n = normalizeState(s);
      return JSON.stringify({ fixed: !!WARES.find((w) => w.id === 'bed').fixed, back: !!n.placed.bed }); })()"""))
    assert r == {'fixed': True, 'back': True}, r

def test_a_tap_on_the_bed_lies_down_and_asks_how_long_to_sleep(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)); doneToday(true); state.met = { koharu: 1, mugi: 1 }; closeModal();
      location.hash = '#/bedroom'; document.getElementById('view').innerHTML = ''; route(); await wait(500);
      document.querySelector('[data-act="ware-use"][data-ware="bed"]').click();
      let m = null; for (let i = 0; i < 100 && !m; i++) { await wait(60); m = document.querySelector('#modalRoot [data-act="nap-to"]'); }
      const asleep = !!document.querySelector('.study .hero.sleep'); closeModal(); return JSON.stringify({ menu: !!m, asleep }); })()"""))
    assert r == {'menu': True, 'asleep': True}, r

def test_the_way_to_bed_is_not_marked(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)); state.met = { koharu: 1, mugi: 1 }; TOWNEV.clock = { h: 9.5, day: new Date(2026, 10, 10) };
      fake([['n1', 'm1', 'nakamura', 'izakaya', { when: 'night' }]]); begin('m1'); doneToday(true);
      const look = async (hash) => { location.hash = hash; document.getElementById('view').innerHTML = ''; route(); await wait(400); };
      await look('#/today'); const door = document.querySelectorAll('.calls').length; await look('#/bedroom'); const bed = document.querySelectorAll('.calls').length;
      TOWNEV.clock = null; return JSON.stringify({ door, bed }); })()"""))
    assert r == {'door': 0, 'bed': 0}, r

def test_the_front_door_says_its_letters_not_the_events_open(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const wait = (ms) => new Promise(q => setTimeout(q, ms)); state.met = { koharu: 1, mugi: 1 };
      fake([['a1', 'm1', 'kenta', 'town'], ['a2', 'm1', 'kenta', 'town', { after: 'a1' }], ['a3', 'm1', 'kenta', 'town', { after: 'a2' }]]); learn('m1', 1);
      location.hash = '#/today'; document.getElementById('view').innerHTML = ''; route(); await wait(400);
      return JSON.stringify(document.querySelector('[data-thing="door"]').getAttribute('aria-label')); })()"""))
    assert r.startswith('出門') and '件事' not in r, r

def test_the_town_notebook_says_how_many_are_open_not_who_or_where(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ fake([['n1', 'm1', 'nakamura', 'izakaya', { when: 'night' }], ['n2', 'm1', 'nakamura', 'izakaya', { after: 'n1' }]]); learn('m1', 1); state.town.seen.nakamura = 1;
      DIARY.open('town'); const w = document.querySelector('.diary .tb-wait'); const t = w ? w.textContent : ''; DIARY.close && DIARY.close();
      return JSON.stringify(t); })()"""))
    assert '2 件' in r and '中村' not in r and '居酒屋' not in r, r

def test_a_weekend_of_sleeps_meets_every_event_open(b):
    r = json.loads(ev(b, "(() => { " + FRESH + """ state.currentUnit = 'm6'; learn('m6', 1); state.met = { koharu: 1, mugi: 1 };
      const run = (day) => { state.town = { done: {}, seen: {}, stops: {} }; let moved = true;
        while (moved) { moved = false; for (const h of TOWN.WAKE) { let w; while ((w = TOWNEV.waiting(h, day) || TOWNEV.classWaiting(h, day))) { TOWNEV.finish(w.ev.id); moved = true; } } }   // 日本語教室's wait beside the town's (2026-11-14)
        return TOWN.EVENTS.filter((e) => TOWNEV.unitIdx(e.u) <= TOWNEV.unitIdx('m6') && !state.town.done[e.id]).map((e) => e.id); };
      return JSON.stringify({ sat: run(new Date(2026, 10, 14)), tue: run(new Date(2026, 10, 10)) }); })()"""))
    assert r == {'sat': [], 'tue': []}, r   # weekdays only practice; a weekend (or any day) of sleeps meets them all

def test_the_shrine_festival_runs_until_23(b):
    r = json.loads(ev(b, "JSON.stringify([TOWNEV.isOpen('ennichi', 22.5), TOWNEV.isOpen('ennichi', 23), (TOWNEV.whereIs('hina', 22.5, new Date(2026, 10, 10)) || {}).place, (TOWNEV.whereIs('tatsu', 22.5) || {}).place])"))
    assert r == [True, False, 'shrine', 'shrine'], r

# ---- the scenes (2026-11-10, the user: the bus came from behind the stop; one could walk up onto the buildings) ----
def test_the_bus_pulls_up_on_the_road_in_front_of_the_stop(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ state.town.stops = { station: 1, sento: 1, shrine: 1, castle: 1 }; const out = {};
      for (const p of ['street', 'station', 'sento', 'shrine', 'castle']) { await go(p, 12); busCome(y()); await wait(50); const bus = y().querySelector('.bus'), at = BUS_AT[p];
        out[p] = { front: parseFloat(bus.style.bottom) < at.Y - 20, over: Number(bus.style.zIndex) > 300 - at.Y, road: parseFloat(bus.style.bottom) === BUS_LANE[p] };
        document.querySelectorAll('.bus-board').forEach((x) => x.remove()); }
      return JSON.stringify(out); })()"""))
    want = {'front': True, 'over': True, 'road': True}
    assert all(v == want for v in r.values()), r   # on the road, nearer than the stop and drawn over it

def test_the_hero_never_walks_up_onto_the_buildings(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ state.town.stops = { station: 1, sento: 1, shrine: 1, castle: 1 }; const out = {};
      for (const p of ['street', 'beach', 'town', 'station', 'sento', 'shrine', 'castle']) { await go(p, 12);
        await new Promise((q) => yHeroWalk(y(), [0, 220], q)); out[p] = Math.round(yh.Y); }
      localStorage.setItem('nq_hero', JSON.stringify({ castle: { X: 0, Y: 200 } })); yPlace = 'yard'; location.hash = '#/castle'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      out.kept = Math.round(yh.Y); return JSON.stringify(out); })()"""))
    top = {'street': 134, 'beach': 118, 'town': 126, 'station': 128, 'sento': 128, 'shrine': 128, 'castle': 128, 'kept': 128}
    assert all(r[k] <= v for k, v in top.items()), r   # the ground in front of the buildings, not on them (a spot kept from before too)

# ---- what stands in the way (2026-11-10, the user: he walked about as if every place were flat ground) ----
def test_the_hero_walks_round_a_table_and_a_tap_on_one_sends_him_beside_it(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); await go('shokudo', 12);
      const blocks = walkBlocks('shokudo'), inside = (q) => { const [u, v] = isoUV(q[0], q[1]); return blocks.some((k) => u > k[0] && u < k[1] && v > k[2] && v < k[3]); };
      [yh.X, yh.Y] = isoXY(9.5, 5.1); yHeroPlace(y()); const seen = []; let on = true;
      const watch = () => { if (!on) return; seen.push([yh.X, yh.Y]); requestAnimationFrame(watch); }; requestAnimationFrame(watch);
      await new Promise((q) => yHeroWalk(y(), isoXY(9.5, 12), q)); on = false;
      const there = isoUV(yh.X, yh.Y).map((c) => Math.round(c * 10) / 10), through = seen.some(inside);
      await new Promise((q) => yHeroWalk(y(), isoXY(9.5, 8.5), q));
      return JSON.stringify({ there, through, steps: seen.length > 5, tapped: inside([yh.X, yh.Y]) }); })()"""))
    assert r == {'there': [9.5, 12], 'through': False, 'steps': True, 'tapped': False}, r   # round the table and its chairs, not over them; a tap on it: beside it

# ---- the ground underfoot (2026-11-11, the user: he walked straight at everything and never knew where the paths were) ----
def test_the_hero_crosses_the_road_at_the_crossing_and_keeps_to_the_paths(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); const out = {};
      const walk = async (place, from, to, free) => { await go(place, 12); [yh.X, yh.Y] = from; yHeroPlace(y()); const seen = []; let on = true;
        const watch = () => { if (!on) return; seen.push([yh.X, yh.Y]); requestAnimationFrame(watch); }; requestAnimationFrame(watch);
        await new Promise((q) => yHeroWalk(y(), to, q, free)); on = false; return seen; };
      let seen = await walk('street', [-300, 125], [-300, 40]);   // over the road from the far pavement to the near one
      out.jaywalk = seen.some(([X, Y]) => Y > STREET.road[0] + 2 && Y < STREET.road[1] - 2 && (X < 320 || X > 430)); out.across = Math.round(yh.Y);
      seen = await walk('street', [-300, 40], [-300, 44]); out.short = seen.every(([X]) => Math.abs(X + 300) < 2);   // along the pavement: straight
      seen = await walk('park', [-300, 60], [PARK_PATH, 222], true);   // the way up to the town: by the steps
      const steps = (Y) => { const [c, hw] = stripAt(WALK_GROUND.park.ways[0], Y); return [c - hw, c + hw]; };
      out.steps = seen.filter(([, Y]) => Y > 140).every(([X, Y]) => X >= steps(Y)[0] - 2 && X <= steps(Y)[1] + 2);
      out.yard = yRoute('yard', [0, 214], [-200, 20]).length > 2 && yRoute('yard', [-300, 100], [300, 100]).length === 2;   // down the path, then over the lawn; a hop across: straight
      return JSON.stringify(out); })()"""))
    assert r == {'jaywalk': False, 'across': 40, 'short': True, 'steps': True, 'yard': True}, r

def test_a_bench_is_drawn_over_the_hero_behind_it_and_under_him_in_front(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); await go('park', 12);
      const z = (el) => Number(getComputedStyle(el).zIndex), bench = [...y().querySelectorAll('.land.prop')].find((e) => e.style.zIndex === '250'), h = y().querySelector('.yhero');
      yh.X = -350; yh.Y = 90; yHeroPlace(y()); const behind = z(bench) > z(h); yh.Y = 30; yHeroPlace(y()); const front = z(h) > z(bench);
      return JSON.stringify({ behind, front, taps: getComputedStyle(bench).pointerEvents }); })()"""))
    assert r == {'behind': True, 'front': True, 'taps': 'none'}, r

def test_someone_at_a_bench_sits_on_it_between_its_back_and_its_seat(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.stops = { station: 1 }; Object.keys(TOWN.CAST).forEach((id) => { state.town.seen[id] = 1; });
      await go('station', 12); const p = [...y().querySelectorAll('.npc.bench')], z = (el) => Number(getComputedStyle(el).zIndex), layers = [...y().querySelectorAll('.land.prop')].map(z);
      return JSON.stringify({ sitting: p.length, between: p.every((e) => layers.some((l) => l > z(e)) && layers.some((l) => l < z(e))) }); })()"""))
    assert r == {'sitting': 1, 'between': True}, r

# ---- things to use in the places (round 4, 2026-11-10, the user: more things the hero can do something with) ----
# a thing used; one sold (2026-11-13: the bath, おみくじ — YEN's menu) paid for first, from a wallet given the 円, its order talked through
USE = """const use = async (id, ms) => { if (!yenEarned()) state.cruise.res = { t0: { yen: 9999 } };
  const ws = new Set(Object.values(TOWN.MENU).flatMap((mu) => mu.items.map((it) => (it[4] || {}).w))); REG.vocab.forEach((v) => { if (ws.has(jaPlain(v.w)) && !state.srs[v.key]) state.srs[v.key] = { b: 3, due: todayStr(), n: 1, ok: 1, ng: 0, s: 1, d: 5, last: todayStr(), intro: todayStr() }; });   // its word learned
  y().querySelector(`.use-btn[data-use="${id}"]`).click(); await wait(60);
  const m = document.querySelector('button.mc-item:not(:disabled)'); if (m) { m.click(); await wait(60); while (document.querySelector('.talk-card')) { document.querySelector('.talk').click(); await wait(30); } }
  await wait(ms || 2600); };"""

def test_the_swing_seats_the_hero_and_swings_with_him_and_a_walk_gets_him_off(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); await go('park', 15); await use('swing0');
      const h = y().querySelector('.yhero'), swing = y().querySelector('.land [data-fx="swing0"]');
      const on = { bench: h.classList.contains('bench'), both: h.classList.contains('ride-swing') && swing.classList.contains('ride-swing'), x: Math.round(yh.X) };
      await new Promise((q) => yHeroWalk(y(), [300, 40], q));
      return JSON.stringify({ on, off: h.classList.contains('ride-swing') || swing.classList.contains('ride-swing') || h.classList.contains('bench'), at: [Math.round(yh.X), Math.round(yh.Y)], use: yh.use }); })()"""))
    assert r == {'on': {'bench': True, 'both': True, 'x': -80}, 'off': False, 'at': [300, 40], 'use': None}, r

def test_a_seat_someone_sits_on_is_left_for_the_free_one(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); state.town.stops = { station: 1 }; Object.keys(TOWN.CAST).forEach((id) => { state.town.seen[id] = 1; });
      await go('station', 12); const someone = y().querySelectorAll('.npc.bench').length; await use('benchL');
      const h = y().querySelector('.yhero'), z = Number(h.style.zIndex), layers = [...y().querySelectorAll('.land.prop')].map((e) => Number(e.style.zIndex));
      return JSON.stringify({ someone, x: Math.round(yh.X), sat: h.classList.contains('bench'), between: layers.some((l) => l > z) && layers.some((l) => l < z), kept: JSON.parse(localStorage.getItem('nq_hero')).station.Y < 66 }); })()"""))
    assert r == {'someone': 1, 'x': -310, 'sat': True, 'between': True, 'kept': True}, r   # 鈴木 on the left seat: the right one; kept where he got on

def test_the_slide_goes_up_the_ladder_and_down_to_its_foot(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); await go('park', 15); let top = 0; const seen = setInterval(() => { top = Math.max(top, yh.Y); }, 30);
      await use('slide', 5200); clearInterval(seen); return JSON.stringify({ top: top > 200, at: [Math.round(yh.X), Math.round(yh.Y)], use: yh.use, sliding: y().querySelector('.yhero').classList.contains('sliding') }); })()"""))
    assert r == {'top': True, 'at': [-385, 112], 'use': None, 'sliding': False}, r

def test_the_shrine_bell_rings_and_the_omikuji_tells_a_fortune(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); state.town.stops = { shrine: 1 }; await go('shrine', 12);
      await use('bell', 2000); const rung = y().querySelector('.land [data-fx="bell"]').classList.contains('ring'), words = [...y().querySelectorAll('.ypop')].map((e) => e.textContent);
      await use('kuji', 2200); const fortune = [...y().querySelectorAll('.ypop')].map((e) => e.textContent).pop();
      return JSON.stringify({ rung, words, fortune: KUJI.some(([k]) => k === fortune), toast: toastText().includes('おみくじ') }); })()"""))
    assert r['rung'] and 'カランカラン' in r['words'] and r['fortune'] and r['toast'], r

def test_the_festival_stalls_are_there_only_at_the_festival_and_the_bath_takes_him_in_and_out(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); state.town.stops = { shrine: 1, sento: 1 }; await go('shrine', 12); const day = !!y().querySelector('.use-btn[data-use="kingyo"]');
      await go('shrine', 20); const night = !!y().querySelector('.use-btn[data-use="kingyo"]');
      await go('sento', 15); await use('bath', 1600); const inside = y().querySelector('.yhero').classList.contains('out'); await wait(2800);
      return JSON.stringify({ day, night, inside, back: !y().querySelector('.yhero').classList.contains('out'), words: [...y().querySelectorAll('.ypop')].map((e) => e.textContent) }); })()"""))
    assert r == {'day': False, 'night': True, 'inside': True, 'back': True, 'words': ['♨ いい湯だった〜', 'おなか すいた〜！']}, r   # out of the bath hungry (2026-11-13)

# ---- 2026-11-10 (the user's go-ahead on the screen suggestions): calmer dots, the night, a sky of each place's own ----
def test_a_things_dot_goes_once_it_has_been_tried_and_stays_gone(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); localStorage.removeItem('nq_used'); await go('park', 15);
      const dot = (id) => getComputedStyle(y().querySelector(`.use-btn[data-use="${id}"]`), '::after').display;
      const before = [dot('swing0'), dot('fountain')]; await use('swing0', 600); const after = [dot('swing0'), dot('fountain')];
      await go('park', 15); return JSON.stringify({ before, after, again: [dot('swing0'), dot('fountain')], kept: JSON.parse(localStorage.getItem('nq_used')) }); })()"""))
    assert r == {'before': ['block', 'block'], 'after': ['none', 'block'], 'again': ['none', 'block'], 'kept': {'park.swing0': 1}}, r

def test_by_night_the_sky_is_deep_blue_with_faint_stars_and_the_moon_lights_the_land(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]);
      const look = async (h) => { sceneHour = () => h; sceneTick(); await go('street', h); const sky = y().querySelector('.sky'), p = document.createElement('i');
        p.style.opacity = 'var(--md)'; sky.appendChild(p); const md = Number(getComputedStyle(p).opacity); p.remove();
        return { md: Math.round(md * 100) / 100, faint: sky.querySelectorAll('.night .faint circle').length, blue: getComputedStyle(sky).backgroundImage.includes('rgb(12, 18, 51)') }; };
      return JSON.stringify({ night: await look(21), day: await look(12) }); })()"""))
    assert r['night'] == {'md': 0.2, 'faint': 78, 'blue': True}, r   # a fifth of the land's daylight colour by night; the sky deep blue, not black
    assert r['day']['md'] == 1, r

def test_each_place_has_clouds_of_its_own_and_gulls_over_the_sea(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.stops = { shrine: 1 }; const out = {};
      for (const p of ['outside', 'beach', 'town', 'shrine']) { await go(p, 12); const s = y().querySelector('.sky'), f = s.querySelector('.fliers');
        out[p] = { clouds: [...s.querySelectorAll('.clouds .cloud')].map((c) => c.style.top).join(' '), birds: f ? f.className.replace('fliers', '').trim() : '', fliers: f ? f.children.length : 0 }; }
      return JSON.stringify(out); })()"""))
    assert len({r[p]['clouds'] for p in r}) == 4, r   # no two places with the same clouds
    assert [(r[p]['birds'], r[p]['fliers']) for p in ('outside', 'beach', 'town', 'shrine')] == [('', 0), ('gull', 3), ('', 0), ('crow', 3)], r

def test_every_thing_to_use_has_its_button_and_its_moving_part(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.stops = { station: 1, sento: 1, shrine: 1, castle: 1 }; const miss = [];
      CRUISE.aboard = () => true;   // the liner's deck and dining room open only while a tour is aboard (test_cruise_places.py): open for this look round
      localStorage.setItem('nq_neko', '1');   // 猫島 only once 健二 has brought the hero over (test_cruise_places.py): as if he had, for this look round
      for (const [p, list] of Object.entries(PLACE_USE)) { await go(p === 'yard' ? 'outside' : p, p === 'izakaya' ? 21 : 12);
        list.filter((t) => !t.when || t.when()).forEach((t) => { if (!y().querySelector(`.use-btn[data-use="${t.id}"]`)) miss.push(p + '.' + t.id); if (t.fx && !y().querySelector(`.land [data-fx="${t.fx}"]`)) miss.push(p + '.' + t.fx); }); }
      return JSON.stringify(miss); })()"""))
    assert r == [], r

def test_a_spot_kept_inside_a_thing_is_moved_off_it(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); const [X, Y] = isoXY(9, 3.6); localStorage.setItem('nq_hero', JSON.stringify({ izakaya: { X, Y } })); yPlace = 'yard';
      TOWNEV.clock = { h: 21, day: new Date(2026, 10, 14) }; location.hash = '#/izakaya'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      const [u, v] = isoUV(yh.X, yh.Y); return JSON.stringify({ u: Math.round(u * 10) / 10, off: walkBlocks('izakaya').every((k) => !(u > k[0] && u < k[1] && v > k[2] && v < k[3])) }); })()"""))
    assert r['off'] and abs(r['u'] - 9) < 0.6, r   # off the stools, in front of them

def test_the_two_rooms_are_seen_at_45_degrees_the_hero_stays_on_their_floor_and_sits_at_a_table(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); state.town.seen.tome = 1; state.town.seen.go = 1; await go('shokudo', 12);
      const iso = !!y().querySelector('.indoor-land.iso'), z = (el) => Number(el.style.zIndex), counter = [...y().querySelectorAll('.land.prop')].map(z).sort((a, b) => a - b);
      await new Promise((q) => yHeroWalk(y(), [600, 900], q)); const [u, v] = isoUV(yh.X, yh.Y);
      const cook = z(y().querySelector('.npc-go')), behind = counter.some((c) => c > cook);
      y()._at = null; await use('table0', 3200); const h = y().querySelector('.yhero'), sat = h.classList.contains('bench') && !h.classList.contains('back');
      const tableZ = Math.max(...[...y().querySelectorAll('.land.prop')].map(z).filter((c) => c > z(h)).slice(0, 1).concat([0]));
      return JSON.stringify({ iso, floor: u > 0 && u < ISO.RW && v > 0 && v < ISO.RD, behind, sat, under: tableZ > z(h) }); })()"""))
    assert r == {'iso': True, 'floor': True, 'behind': True, 'sat': True, 'under': True}, r   # the cook behind the counter; sat facing us behind a table

# 2026-11-26 (a tester: the seats too small for the Q版 people): the 居酒屋's 小上がり cushions half as big again — each wider than the
# head of whoever kneels on it (they were narrower), none over another or over the low table — and the people still kneel on their
# middles: 西村 there at night, the hero on a tap
def test_the_koagari_cushions_are_wider_than_a_head_and_people_still_kneel_on_them(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); state.town.seen.nishimura = 1; saveState(); await go('izakaya', 21);
      const tops = [...y().querySelectorAll('.indoor-land rect[fill="#7a4a8a"]')], boxes = tops.map((t) => { const [u, v, w, h] = ['x', 'y', 'width', 'height'].map((k) => Number(t.getAttribute(k))); return [u, u + w, v, v + h]; });
      const over = (a, c) => a[0] < c[1] - 1e-6 && c[0] < a[1] - 1e-6 && a[2] < c[3] - 1e-6 && c[2] < a[3] - 1e-6, table = [17, 19.8, 10.1, 12.4];
      const on = (u, v) => boxes.findIndex(([u0, u1, v0, v1]) => Math.abs(u - (u0 + u1) / 2) < 0.05 && Math.abs(v - (v0 + v1) / 2) < 0.05);
      const head = (el) => Math.max(...[...el.querySelectorAll('.head')].map((q) => q.getBoundingClientRect().width)), wider = (i, el) => Math.round(tops[i].getBoundingClientRect().width / head(el) * 100) / 100;
      const n = y().querySelector('.npc[data-npc="nishimura"]'), sp = TOWN.SPOTS.izakaya.seat3;
      const out = { n: tops.length, apart: boxes.every((a, i) => !over(a, table) && boxes.every((c, j) => i === j || !over(a, c))), nishimura: n ? { kneel: n.classList.contains('kneel'), on: on(sp.u, sp.v), wider: wider(on(sp.u, sp.v), n) } : null };
      await use('zabuton2'); const h = y().querySelector('.yhero'), [hx, hy] = isoXY(17.6, 13.2, 0.6);
      out.hero = { kneel: h.classList.contains('kneel'), at: Math.abs(yh.X - hx) < 0.5 && Math.abs(yh.Y - hy) < 0.5, on: on(17.6, 13.2), wider: wider(on(17.6, 13.2), h) };
      return JSON.stringify(out); })()"""))
    assert r['n'] == 4 and r['apart'], r   # four cushions, none over another or over the table
    assert r['nishimura']['kneel'] and r['nishimura']['on'] == 0 and r['nishimura']['wider'] >= 1.1, r   # 西村 on the first one's middle, it wider than her head (her bob: 1.14; 0.76 before)
    assert r['hero']['kneel'] and r['hero']['at'] and r['hero']['on'] == 2 and r['hero']['wider'] >= 1.1, r   # the hero, tapped there, on the third's (1.22; 0.81 before)

# ---- after round 7 (2026-11-10, the user's list) ----
def test_the_way_down_to_the_beach_is_long_small_along_the_far_path_and_a_tap_gets_there_at_once(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ state.met = { koharu: 1, mugi: 1 }; fake([]); await go('outside', 12);
      y().querySelector('.way-btn[data-to="beach"]').click(); const seen = []; for (let i = 0; i < 25; i++) { await wait(100); seen.push([yh.s, yh.climb]); }
      const small = seen.some(([s, c]) => s === 0.1 && c === 'hill'), still = location.hash; y().click(); for (let i = 0; i < 20 && location.hash !== '#/beach'; i++) await wait(50);
      return JSON.stringify({ small, still, then: location.hash }); })()"""))
    assert r == {'small': True, 'still': '#/outside', 'then': '#/beach'}, r   # small on the far path, not there yet; a tap: there

def test_the_curve_mirror_startles_then_opens_the_mirror(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + USE + """ fake([]); await go('street', 12); await use('mirror', 1000);
      const words = [...y().querySelectorAll('.ypop')].map((e) => e.textContent); await wait(2200);
      return JSON.stringify({ words, mirror: !!document.querySelector('.dress') }); })()"""))
    assert r == {'words': ['あ、映ってる！'], 'mirror': True}, r

def test_a_swipe_that_starts_on_someone_still_moves_the_view(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen.tome = 1; state.town.seen.go = 1; await go('shokudo', 12);
      const npc = y().querySelector('.npc-tome'), r = npc.getBoundingClientRect(), x = r.left + r.width / 2, yy = r.top + r.height * 0.5, cam = ycam.x;
      const pe = (type, el, cx) => el.dispatchEvent(new PointerEvent(type, { bubbles: true, clientX: cx, clientY: yy, pointerId: 7, pointerType: 'touch', isPrimary: true }));
      pe('pointerdown', document.elementFromPoint(x, yy), x); for (let k = 1; k <= 6; k++) pe('pointermove', y(), x + k * 15); pe('pointerup', y(), x + 90); await wait(400);
      return JSON.stringify({ moved: Math.abs(ycam.x - cam) > 40, talk: !!document.querySelector('.talk') }); })()"""))
    assert r == {'moved': True, 'talk': False}, r

def test_signs_are_written_down_a_character_at_a_time_and_the_balloon_never_leaves_marks(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); const out = { marks: 0 };
      for (let i = 0; i < 8; i++) { await go(['outside', 'beach', 'town', 'park'][i % 4], 12); if (y().textContent.includes('-->')) out.marks += 1; }
      await go('shokudo', 12); out.vertical = document.querySelectorAll('#view [writing-mode]').length; out.chars = [...y().querySelectorAll('.land text')].filter((t) => t.textContent === '親').length;
      return JSON.stringify(out); })()"""))
    assert r == {'marks': 0, 'vertical': 0, 'chars': 1}, r

# ---- a new player stays in (2026-11-10, the user): the front door holds until ムギ has brought the gramophone ----
def test_a_new_player_stays_in_until_mugi_has_brought_the_gramophone(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + """ const wait = (ms) => new Promise(q => setTimeout(q, ms));
      const look = async () => { location.hash = '#/today'; document.getElementById('view').innerHTML = ''; route(); await wait(600); };
      const tryOut = async () => { TALK.close(); document.querySelector('#view [data-thing="door"]').click(); let t = null;
        for (let i = 0; i < 70 && !t && location.hash === '#/today'; i++) { await wait(80); t = document.querySelector('.talk'); } return { hash: location.hash, said: t ? t.textContent : '' }; };
      state.met = {}; state.storyAt = Date.now(); await look(); const fresh = await tryOut();
      state.met = { koharu: Date.now() - 60000 }; await look(); const waiting = await tryOut();
      state.met = { koharu: Date.now() - 86400000, mugi: Date.now() - 86400000 }; await look(); TALK.close(); document.querySelector('#view [data-thing="door"]').click();
      for (let i = 0; i < 50 && location.hash === '#/today'; i++) await wait(100);
      return JSON.stringify({ fresh, waiting, out: location.hash }); })()"""))
    assert r['fresh']['hash'] == '#/today' and '練習' in r['fresh']['said'], r   # first: practise a little
    assert r['waiting']['hash'] == '#/today' and '狗' in r['waiting']['said'], r   # 小春 has been: someone else is coming
    assert r['out'] == '#/outside', r   # ムギ has been: out

# ---- the town's people dressed for their work (2026-11-10, the user: a miko should look like one at a glance; an izakaya's 大将) ----
def test_people_wear_what_their_work_calls_for(b):
    r = json.loads(ev(b, """(() => { const top = (id) => HERO.norm(TOWN.CAST[id].look).topStyle, art = (id, p) => TOWNEV.art(id, p);
      return JSON.stringify({ tops: Object.fromEntries(['chihaya', 'teppei', 'go', 'tome', 'harada', 'kobayashi', 'tatsu', 'nagisa', 'sano'].map((id) => [id, top(id)])),
        miko: ['hakama', 'kosode'].every((k) => art('chihaya', 'shrine').includes(k)), festival: TOWNEV.look('chihaya', 'shrine', 20).topStyle,
        taisho: ['nejiri', 'apron'].every((k) => art('teppei', 'izakaya').includes(k)), sold: HERO.OPTS.topStyle.some(([v]) => ['hakui', 'samue', 'chef', 'kappogi', 'jacket', 'happi', 'vest'].includes(v)) }); })()"""))
    assert r['tops'] == {'chihaya': 'hakui', 'teppei': 'samue', 'go': 'chef', 'tome': 'kappogi', 'harada': 'jacket', 'kobayashi': 'jacket', 'tatsu': 'happi', 'nagisa': 'vest', 'sano': 'jacket'}, r
    assert r['miko'] and r['festival'] == 'hakui' and r['taisho'] and r['sold'] is False, r   # the miko works the festival in her white and red; none of it in the wardrobe

# every one of the town's people is drawn as written (2026-11-24, fix round 1): a colour or part outside the hero's palettes is quietly
# swapped for the hero's own by HERO.norm (あかり's navy happi came out red, マリア wore the hero's skin) — each look survives it unchanged
def test_every_townsfolks_look_is_drawn_as_written(b):
    r = json.loads(ev(b, """JSON.stringify(Object.entries(TOWN.CAST).filter(([, c]) => c.look).map(([id, c]) => { const n = HERO.norm(c.look); return [id, Object.keys(n).filter((k) => n[k] !== c.look[k]).map((k) => k + '=' + c.look[k])]; }).filter(([, bad]) => bad.length))"""))
    assert r == [], r

def test_a_new_hero_and_the_young_people_have_round_soft_faces(b):
    r = json.loads(ev(b, """(() => { const n = HERO.norm(undefined), young = ['miku', 'hina', 'taro', 'kobayashi', 'misaki', 'alex', 'chihaya', 'sophia', 'nishimura', 'lin', 'go', 'kenta', 'nakamura', 'chen', 'maria'];
      return JSON.stringify({ hero: ['face', 'cheeks', 'fringe', 'sides', 'hairBack', 'hairTop', 'hairColor', 'topStyle', 'top', 'bottomStyle', 'bottom', 'shoeStyle', 'shoe'].map((k) => n[k]),
        young: young.filter((id) => !['chubby', 'mochi', 'round'].includes(TOWN.CAST[id].look.face)),
        kira: Object.keys(TOWN.CAST).filter((id) => (TOWN.CAST[id].look || {}).eyes === 'kira').concat([KOHARU_LOOK, GRANNY_LOOK].filter((l) => l.eyes === 'kira').map(() => 'npc')) }); })()"""))
    assert r['hero'] == ['chubby', 'blush', 'blunt', 'wisps', 'crop', 'bun', '#6b4a32', 'hoodie', '#d0574b', 'pants', '#2b2b33', 'sneaker', '#2b2b33'], r   # the user's pick: reads neither boy nor girl
    assert r['young'] == [] and r['kira'] == [], r   # 包子臉, 麻糬臉, 圓臉; no one in town with 水汪汪 eyes (the user: it breaks the spell)

# 2026-11-10, the user: ムギ marked on the beach did nothing when tapped — the people's buttons took no taps at all (the hero's
# pointer-events: none won over them); .click() in the other tests never asks what a finger would hit
def test_a_finger_on_someone_lands_on_them(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ state.met = { koharu: 1, mugi: 1 }; state.town.seen.kenta = 1; fake([['g1', 'm1', 'mugi', 'beach']]); learn('m1', 1);
      const hit = (sel) => { const el = y().querySelector(sel), r = el.getBoundingClientRect(), x = document.elementFromPoint(r.left + r.width / 2, r.top + r.height * 0.8); return Boolean(x && x.closest(sel)); };
      await go('beach', 12); const mugi = hit('.npc-mugi'); await go('town', 9); const kenta = hit('.npc-kenta');
      return JSON.stringify({ mugi, kenta }); })()"""))
    assert r == {'mugi': True, 'kenta': True}, r

# ---- the map joined up (2026-11-10, the user): beach | yard | town over harbor | street | park ----
def test_the_map_joins_up_all_round(b):
    r = json.loads(ev(b, """(() => { const pairs = [['yard', 'beach'], ['yard', 'town'], ['yard', 'street'], ['beach', 'harbor'], ['harbor', 'street'], ['street', 'park'], ['park', 'town']];
      return JSON.stringify({ ways: pairs.filter(([a, c]) => !(WAYS[a + '>' + c] && WAYS[c + '>' + a])), routes: ['harbor', 'park'].map((p) => PLACE_ROUTE[p]),
        hops: [TOWNEV.hop('harbor', 'town'), TOWNEV.hop('park', 'beach'), TOWNEV.hop('beach', 'street'), TOWNEV.hop('town', 'station'), TOWNEV.hop('harbor', 'izakaya')], names: [TOWNEV.PLACE_NAME.harbor, TOWNEV.PLACE_NAME.park] }); })()"""))
    assert r['ways'] == [] and r['routes'] == ['#/harbor', '#/park'], r
    assert r['hops'] == ['beach', 'town', 'yard', 'yard', 'beach'], r   # the next step on a shortest way (ties: the first way of a place)
    assert r['names'] == ['みなと漁港', 'ひだまり公園'], r

def test_the_harbor_and_the_park_have_their_ways_on_and_every_place_out_is_a_scene(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ state.town.stops = { station: 1, sento: 1, shrine: 1, castle: 1 }; const out = {};
      for (const p of ['harbor', 'park', 'beach', 'street', 'town', 'station', 'izakaya']) { await go(p, 20); out[p] = { ways: [...y().querySelectorAll('.way-btn')].map((w) => w.dataset.to).sort(), scene: document.body.classList.contains('scene') && document.body.classList.contains('outside') }; }
      await go('street', 12); y().querySelector('.way-btn[data-to="harbor"]').click(); for (let i = 0; i < 60 && location.hash !== '#/harbor'; i++) await wait(100);
      out.walked = location.hash; return JSON.stringify(out); })()"""))
    assert r['harbor']['ways'] == ['beach', 'street'] and r['park']['ways'] == ['street', 'town'], r
    assert 'harbor' in r['beach']['ways'] and {'harbor', 'park'} <= set(r['street']['ways']) and 'park' in r['town']['ways'], r
    assert all(r[p]['scene'] for p in ['harbor', 'park', 'beach', 'street', 'town', 'station', 'izakaya']), r   # the clock ticks and the page is the scene
    assert r['walked'] == '#/harbor', r

# 2026-11-10 (the user): the yard is a hilltop — far off below on its left the beach and the sea, on its right the hillside town,
# paths winding down to them — and its ways go off those sides; one walks the top, not out over its edge
def test_the_yards_left_is_the_shore_and_its_right_the_market(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ state.met = { koharu: 1, mugi: 1 };
      await go('outside', 12); const at = (to) => { const w = y().querySelector('.way-btn[data-to="' + to + '"]'); return [parseFloat(w.style.marginLeft) + 22, parseFloat(w.style.bottom)]; };
      const near = (to) => { const [x, bt] = at(to); return Math.abs(x - YARD_GATE[to][0]) < 30 && bt > 150; };
      const sides = { shore: !!y().querySelector('.land .yard-shore .sea'), market: !!y().querySelector('.land .yard-market'), beach: near('beach'), town: near('town') };
      await new Promise((q) => yHeroWalk(y(), [-520, 220], q)); sides.sea = Math.round(yh.Y); await new Promise((q) => yHeroWalk(y(), [520, 220], q)); sides.shops = Math.round(yh.Y);
      y().querySelector('.way-btn[data-to="beach"]').click(); for (let i = 0; i < 150 && location.hash !== '#/beach'; i++) await wait(80);
      sides.went = location.hash; yh.arrive = { from: 'town', to: 'yard' }; location.hash = '#/outside'; document.getElementById('view').innerHTML = ''; route(); sides.came = [Math.round(yh.X), Math.round(yh.Y)];
      return JSON.stringify(sides); })()"""))
    assert r == {'shore': True, 'market': True, 'beach': True, 'town': True, 'sea': 166, 'shops': 166, 'went': '#/beach', 'came': [480, 214]}, r   # the signs where the beach and the town are seen; back from the town, in from there

def test_hina_leaves_for_tokyo_and_comes_back_only_for_her_events(b):
    r = json.loads(ev(b, "(async () => { " + FRESH + TOWN_AT + """ fake([]); state.town.seen = { hina: 1, kazuko: 1 };
      const at = (h) => TOWNEV.here('town').map((p) => p.id + (p.host ? '!' : '')).filter((x) => /hina|kazuko/.test(x));
      TOWNEV.clock = { h: 10, day: new Date(2026, 10, 14) }; const before = at(10);   /* a Saturday: both at the flowers */
      state.town.done['m25-4'] = '2026-11-01'; const after = at(10);
      fake([['h1', 'm1', 'hina', 'town']]); learn('m1', 1); const back = at(10);
      fake([]); await go('town', 17); const shut = [!y().querySelector('.npc-hina'), !y().querySelector('.npc-kazuko')];
      y().querySelector('.town-shop[data-shop="flowers"]').click(); await wait(100); const said = toastText();
      await go('town', 10); y().querySelector('.town-shop[data-shop="flowers"]').click(); for (let i = 0; i < 40 && !document.querySelector('.talk-card'); i++) await wait(100);
      const name = (document.querySelector('.talk-card .talk-name') || {}).textContent || '';
      return JSON.stringify({ before, after, back, shut, said: said.includes('沒有人在顧店'), kazuko: name.includes('和子') }); })()"""))
    assert r == {'before': ['hina', 'kazuko'], 'after': ['kazuko'], 'back': ['hina!', 'kazuko'], 'shut': [True, True], 'said': True, 'kazuko': True}, r   # in Tokyo after m25-4; back for her event; 和子 at the shop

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
                failed += 1; print("FAIL", t.__name__, "-", str(err)[:400])
    finally:
        srv.terminate()
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
