"""2026-11-14 中華街の打工 (docs/superpowers/specs/2026-11-14-chinatown-work-design.md §4–§7): four workplaces opening by the
kana seen (收銀: the numbers learned, 2026-11-19), at most one a day, a shift of ten left halfway waiting for its day, pay by the job and the grade (2% more a step up an area's 打工證), into the wallet."""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8832
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js, pre=()):
    return b.run([("nav", URL), ("wait", READY)] + list(pre) + [("eval", js)])[-1]

# a beginner in 入門 with n kana seen (kana(n)), no 円, no work yet, the town's clock at noon on a weekday; a job's runner caught
# (stub(job): its ctx in __ctx, nothing drawn) so the rules can be driven by hand
BEGIN = """const rec = () => ({ b: 2, due: addDays(todayStr(), 9), n: 2, ok: 2, ng: 0, s: 4, d: 5, last: addDays(todayStr(), -1) });
  const kana = (n) => { Object.keys(state.srs).filter((k) => k.startsWith('a:')).forEach((k) => delete state.srs[k]); REG.kana.slice(0, n).forEach((x) => { state.srs[x.key] = rec(); }); };
  state.storyV = 99; state.startChosen = true; state.stage = 'pre'; state.kanaKnown = false; state.srs = {}; kana(10);
  state.town = { done: {}, seen: {}, stops: {}, talks: {} }; state.koto.found = {}; state.purse = { spent: {}, book: {} }; state.cruise = { done: {}, on: null, res: {} }; state.work = { res: {} };
  ['nq_class', 'nq_taste', 'nq_wake'].forEach((k) => localStorage.removeItem(k));
  TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) }; saveState(); DAILY_CACHE = null;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const stub = (job, fresh) => { WORK.register(job, { run: (ctx) => { window.__ctx = ctx; }, lines: () => {} }); if (!fresh) state.work.res['2026-01-01'] = { place: job, done: 1, score: { 0: 0 } }; };   // fresh: never there before (the keeper's first word)
  const yard = () => document.querySelector('.yard');"""

def test_the_jobs_open_by_kana_seen(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ location.hash = '#/chinadori'; route(); await wait(200); const out = {};
      ['いらっしゃいませ', 'どうぞ', 'はい'].forEach((w) => { const v = REG.vocab.find((x) => x.w === w && x.lv === 'PRE_N5'); state.srs[v.key] = rec(); });
      for (const n of [4, 5, 14, 15, 29, 30, 45, 46]) { kana(n); out[n] = ['buns', 'counter', 'waiter', 'till'].filter((j) => WORK.can(j).ok).join(','); }
      kana(4); out.why = WORK.can('buns').why; state.kanaKnown = true; out.known = WORK.can('buns').ok;
      return JSON.stringify(out); })()"""))
    assert (r['4'], r['5'], r['14'], r['15'], r['29'], r['30'], r['45'], r['46']) == ('', 'buns', 'buns', 'buns,counter', 'buns,counter', 'buns,counter,waiter', 'buns,counter,waiter', 'buns,counter,waiter'), r   # 包包子 the first, 收銀 by the numbers (2026-11-19)
    assert '再學 1 個假名' in r['why'] and r['known'], r

def test_one_workplace_a_day_and_a_shift_left_halfway_waits(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('buns', true); stub('counter'); location.hash = '#/chinadori'; route(); await wait(200); const out = {};
      WORK.start(yard(), 'counter'); [0, 1, 2].forEach((k) => __ctx.right(k, 0)); out.done = WORK.today().done;
      window.__ctx = null; out.other = WORK.can('buns'); WORK.start(yard(), 'buns'); out.otherRan = Boolean(window.__ctx);
      WORK.start(yard(), 'counter'); out.resumed = __ctx.done; out.place = WORK.today().place;
      return JSON.stringify(out); })()"""))
    assert r['done'] == 3 and not r['other']['ok'] and '站櫃' in r['other']['why'] and not r['otherRan'], r
    assert r['resumed'] == 3 and r['place'] == 'counter', r

def test_a_shift_begun_before_closing_runs_to_its_end(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('counter'); TOWNEV.clock = { h: 18.98, day: new Date(2026, 10, 10) };
      location.hash = '#/chinadori'; route(); await wait(200); const out = { before: WORK.can('counter').ok };
      WORK.start(yard(), 'counter'); TOWNEV.clock = { h: 19.5, day: new Date(2026, 10, 10) };
      for (let k = 0; k < 10; k++) __ctx.right(k, 0); __ctx.finish(); await wait(100);
      out.yen = WORK.today().yen; document.querySelectorAll('.wk-result').forEach((x) => x.remove());
      TOWNEV.clock = { h: 19.5, day: new Date(2026, 10, 11) }; out.after = WORK.can('counter');
      return JSON.stringify(out); })()"""))
    assert r['before'] and r['yen'] == 110 and not r['after']['ok'] and '19' in r['after']['why'], r

def test_the_shift_keeps_the_day_it_began(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('counter'); location.hash = '#/chinadori'; route(); await wait(200);
      WORK.start(yard(), 'counter'); TOWNEV.clock = { h: 12, day: new Date(2026, 10, 11) };
      for (let k = 0; k < 10; k++) __ctx.right(k, 0); __ctx.finish(); await wait(100); document.querySelectorAll('.wk-result').forEach((x) => x.remove());
      return JSON.stringify(Object.fromEntries(Object.entries(state.work.res).filter(([, x]) => x.yen !== undefined).map(([d, x]) => [d, x.yen]))); })()"""))
    assert r == {'2026-11-10': 110}, r

def test_the_keeper_says_how_the_first_time(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('counter', true); location.hash = '#/chinadori'; route(); await wait(200); window.__ctx = null;
      WORK.start(yard(), 'counter'); await wait(300); const t = document.querySelector('.talk');
      return JSON.stringify({ talk: Boolean(t), ran: Boolean(window.__ctx), text: t ? t.textContent : '' }); })()"""))
    assert r['talk'] and not r['ran'] and 'わたして' in r['text'], r

# 2026-11-20, the user: the pay the job's own (站櫃 60, 包包子 80, 收銀 and 外場 100), the grade's on top. 2026-11-22, the user: one
# 打工證 for all the areas, its 經驗 each job's best shift (S 5, A 4, B 3, C 2, D 1; a job done again counts only if better; a gone
# job not at all), a step every 10 (新人 → 一人前 → ベテラン …); a step up, 2% more on all the pay after
def test_pay_grade_and_licence(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """
      const sc = (first) => Object.fromEntries(Array.from({ length: 10 }, (_, k) => [k, k < first ? 0 : 1]));
      const shift = (d, job, grade) => { state.work.res[d] = { place: job, done: 10, score: {}, yen: 1, grade }; }, out = { pays: [WORK.pay('counter', 'S').yen, WORK.pay('buns', 'B').yen, WORK.pay('waiter', 'E', 30).yen, WORK.pay('till', 'A', 10)] };
      out.grades = [10, 9, 8, 7, 5, 3, 2].map((n) => WORK.grade(sc(n))); out.none = [WORK.title(), WORK.ups(), WORK.xp()];
      shift('2026-11-01', 'buns', 'B'); shift('2026-11-02', 'counter', 'C'); shift('2026-11-03', 'till', 'A'); shift('2026-11-04', 'till', 'A'); shift('2026-11-05', 'till', 'D');   // 3 + 2 + 4: the A twice counted once
      shift('2026-11-06', 'shelf', 'S'); out.nine = [WORK.title(), WORK.ups(), WORK.xp(), WORK.pay('till', 'S').yen];   // a gone job's S no help
      shift('2026-11-07', 'counter', 'B');   // C → B: one more, ten
      out.ten = [WORK.title(), WORK.ups(), WORK.xp(), WORK.pay('till', 'S'), WORK.pay('counter', 'C').yen];
      ['waiter', 'buns', 'till', 'counter'].forEach((j, i) => shift('2026-11-1' + i, j, 'S')); out.twenty = [WORK.title(), WORK.ups(), WORK.xp(), WORK.pay('till', 'S').yen];
      out.ranks = [0, 9, 10, 19, 20, 30, 40, 99].map((x) => WORK.RANKS[WORK.rank(x)][0]);
      return JSON.stringify(out); })()"""))
    assert r['pays'][:3] == [110, 100, 130] and r['pays'][3] == {'base': 100, 'bonus': 30, 'tip': 10, 'raise': 0, 'pct': 0, 'yen': 140}, r
    assert r['grades'] == ['S', 'A', 'B', 'B', 'C', 'D', 'E'], r
    assert r['none'] == ['新人', 0, 0] and r['nine'] == ['新人', 0, 9, 150], r
    assert r['ten'][:3] == ['一人前', 1, 10] and r['ten'][3] == {'base': 100, 'bonus': 50, 'tip': 0, 'raise': 3, 'pct': 2, 'yen': 153} and r['ten'][4] == 71, r   # 150 × 1.02; 70 × 1.02
    assert r['twenty'] == ['ベテラン', 2, 20, 156], r   # 150 × 1.04
    assert r['ranks'] == ['新人', '新人', '一人前', '一人前', 'ベテラン', 'バイトリーダー', '達人', '達人'], r

# the shift that brings the card to 10: paid as it was, 升級！ (and what it gained) on its results; the next one 2% more
def test_the_tenth_point_steps_the_card_up(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + """ kana(46); stub('till'); location.hash = '#/chinadori'; route(); await wait(200);
      [['buns', 'S'], ['counter', 'A']].forEach(([job, g], i) => { state.work.res['2026-11-0' + (i + 1)] = { place: job, done: 10, score: {}, yen: 1, grade: g }; });   // 9
      WORK.start(yard(), 'till'); for (let k = 0; k < 10; k++) __ctx.right(k, 0); __ctx.finish(); await wait(200);
      const card = document.querySelector('.wk-result'), out = { yen: WORK.today().yen, text: card.textContent }; card.remove();
      TOWNEV.clock = { h: 12, day: new Date(2026, 10, 11) }; stub('counter'); WORK.start(yard(), 'counter'); for (let k = 0; k < 10; k++) __ctx.right(k, 0); __ctx.finish(); await wait(200);
      const c2 = document.querySelector('.wk-result'); Object.assign(out, { next: WORK.today().yen, raise: c2.textContent.includes('打工證加給（+2%）'), text2: c2.textContent }); c2.remove();
      DIARY.open('town'); await wait(100); document.querySelector('[data-diary="tab-work"]').click(); await wait(100); out.book = document.querySelector('.diary').textContent; DIARY.close();
      return JSON.stringify(out); })()"""))
    assert r['yen'] == 150 and '升級' in r['text'] and '一人前' in r['text'] and '經驗 14（+5）' in r['text'] and '駅前' in r['text'], r   # 駅前 opens with it
    assert r['next'] == 112 and r['raise'] and '經驗 15（+1）' in r['text2'], r   # 110 × 1.02; 站櫃 A → S: one more
    assert '打工證' in r['book'] and '一人前' in r['book'] and '總共打過 4 班' in r['book'] and '+2%' in r['book'] and '中華街' in r['book'] and '駅前' in r['book'], r

def test_the_pay_goes_into_the_wallet(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('counter'); location.hash = '#/chinadori'; route(); await wait(200);
      const before = yenEarned(); WORK.start(yard(), 'counter'); for (let k = 0; k < 10; k++) __ctx.right(k, k < 9 ? 0 : 1); __ctx.finish(); await wait(200);
      const card = document.querySelector('.wk-result'), out = { got: yenEarned() - before, card: Boolean(card), text: card ? card.textContent : '' };
      card.querySelector('.crr-ok').click(); await wait(100); DIARY.open('town'); await wait(100);
      out.tab = Boolean(document.querySelector('[data-diary="tab-work"]')); document.querySelector('[data-diary="tab-work"]').click(); await wait(100);
      out.book = document.querySelector('.diary').textContent; DIARY.close();
      return JSON.stringify(out); })()"""))
    assert r['got'] == 90 and r['card'] and '打工證' in r['text'] and '新人' in r['text'] and '經驗 4（+4）' in r['text'] and '再 6 點升「一人前」' in r['text'], r   # 9 of 10 at once: A, +30 on 站櫃's 60
    assert r['tab'] and '新人' in r['book'] and '總共打過 1 班' in r['book'] and '60 円' in r['book'], r

# a keeper's choices (2026-11-20, the user: no blue button — picked as a reply in the talk): what the hero would say, each where it goes
PICKS = """const picks = async (id) => { document.querySelector(`.npc[data-npc="${id}"]`).click(); for (let i = 0; i < 60 && !document.querySelector('.talk'); i++) await wait(100); await wait(300);
    const t = document.querySelector('.talk'), b = t ? [...t.querySelectorAll('[data-choose]')].map((x) => { const zh = x.querySelector('small'); return x.dataset.go + ':' + x.textContent.replace(zh ? zh.textContent : '', '').trim() + (zh ? '／' + zh.textContent : ''); }) : [];
    if (t && t.querySelector('.btn-primary')) b.push('blue'); TALK.close && TALK.close(); document.querySelectorAll('.talk').forEach((x) => x.remove()); return b; };"""

def test_the_owners_offer_work_when_it_is_open(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + PICKS + """ state.town.done = { cn1: '2026-11-01', cn2: '2026-11-01', cnw: '2026-11-01', cn3: '2026-11-01', cn4: '2026-11-01' };
      kana(14); location.hash = '#/chinadori'; route(); await wait(400); const out = { four: await picks('zhou') };
      kana(15); route(); await wait(400); out.five = await picks('zhou'); kana(5);
      location.hash = '#/chinatown'; route(); await wait(400); out.wang = await picks('wang');   // five kana: 包包子 the first job (2026-11-19)
      return JSON.stringify(out); })()"""))
    assert r['four'] == [], r   # only a chat: straight into it, no choice
    assert r['five'] == ['work:はい、てつだいます。／好，我來幫忙。', 'chat:ちょっと よっただけです。／只是順道過來看看。'], r   # yes to her てつだって くれる？ (in 入門: the Chinese shown under each)
    assert [x.split('／')[0] for x in r['wang']] == ['order:メニュー、みせて ください。', 'work:アルバイト、させて ください。', 'chat:ちょっと よっただけです。'], r   # his shop's greeting: work asked for

def test_the_generator_has_the_choices(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ const all = talkLines().map(([w, l]) => w + ':' + l);
      return JSON.stringify(['ちょっと よっただけです。', 'メニュー、みせて ください。', 'はい、おねがいします。', 'アルバイト、させて ください。', 'はい、はたらきます。', 'はい、てつだいます。', 'はい、いま いきます！', 'はい、つくります！']
        .map((l) => 'hero:' + l).filter((x) => !all.includes(x))); })()"""))
    assert r == [], r

# 2026-11-20, the user: the board out on the outer street (by the gate, not in 大通り), and it says what each of the four jobs is
def test_the_board_lists_the_four_jobs(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(15); location.hash = '#/chinadori'; route(); await wait(300); const inner = Boolean(document.querySelector('.use-btn[data-use="board"]'));
      location.hash = '#/chinatown'; route(); await wait(300); const out = Boolean(document.querySelector('.use-btn[data-use="board"]')) && Boolean(document.querySelector('[data-fx="wkboard"]'));
      document.querySelector('.use-btn[data-use="board"]').click(); for (let i = 0; i < 60 && !document.querySelector('.wk-board'); i++) await wait(100);
      const card = document.querySelector('.wk-board'), rows = [...card.querySelectorAll('.wk-job')].map((x) => [x.dataset.job, x.classList.contains('ok')]);
      const text = card.textContent, does = [...card.querySelectorAll('.wk-does')].filter((x) => x.textContent.length > 10).length; CLASS.close();
      state.work.res['2026-11-10'] = { place: 'counter', done: 4, score: {} }; WORK.board(yard()); const today = document.querySelector('.wk-board').textContent; CLASS.close();
      return JSON.stringify({ inner, out, does, rows, text, today }); })()"""))
    assert not r['inner'] and r['out'] and r['does'] == 4, r
    assert r['rows'] == [['buns', True], ['counter', True], ['waiter', False], ['till', False]], r
    assert all(w in r['text'] for w in ['底薪 80 円', '底薪 60 円', '底薪 100 円', '打工證：新人']), r
    assert all(w in r['text'] for w in ['包包子', '站櫃', '外場', '收銀', '30', '「いくら」「円」和數字']) and '今天' in r['today'] and '站櫃' in r['today'], r

def test_the_board_names_the_words_still_needed(b):   # 外場's kana seen, its three 入門 words not: not ✓ yet, the words said
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(30); location.hash = '#/chinadori'; route(); await wait(300);
      const row = () => document.querySelector('.wk-job[data-job="waiter"]'); WORK.board(yard()); await wait(100); const out = { ok: row().classList.contains('ok'), text: row().textContent }; CLASS.close();
      ['いらっしゃいませ', 'どうぞ', 'はい'].forEach((w) => { const v = REG.vocab.find((x) => x.w === w && x.lv === 'PRE_N5'); state.srs[v.key] = rec(); });
      WORK.board(yard()); await wait(100); out.then = row().classList.contains('ok'); CLASS.close(); return JSON.stringify(out); })()"""))
    assert r['ok'] is False and '3 個入門單字' in r['text'] and '可以做' not in r['text'] and r['then'] is True, r

def test_chen_asks_at_five_kana(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ const ids = () => TOWNEV.due().map((e) => e.id).filter((id) => id.startsWith('cn'));
      state.town.done = { cn1: '2026-11-01' }; kana(5); const before = ids();
      state.town.done.cn2 = '2026-11-02'; kana(4); const four = ids(); kana(5); const five = ids();
      return JSON.stringify({ before, four, five }); })()"""))
    assert 'cnw' not in r['before'] and 'cnw' not in r['four'] and r['five'][0] == 'cnw', r

def test_the_generator_has_the_street_lines(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ const all = talkLines().map(([w, l]) => w + ':' + l);
      return JSON.stringify(['zhang:…いらっしゃい。はたらく？', 'zhou:あら、いらっしゃい。てつだって くれる？', 'huang:はやく！ おみせ、てつだって！', 'zhang:ラベルを よく みて。', 'chen:ねえ、バイト しない？'].filter((x) => !all.includes(x))); })()"""))
    assert r == [], r

# a job been to before (no first-day word); kana-only 入門 words learned
HELP = """const earlier = (job) => { state.work.res['2026-01-01'] = { place: job, done: 1, score: { 0: 0 } }; };   // been there before: no first-day word
  const words = (ws) => ws.forEach((w) => { const v = REG.vocab.find((x) => x.w === w && x.lv === 'PRE_N5'); state.srs[v.key] = rec(); });"""

# a new version (each push) waits while a job's card is up (2026-11-17: the page reloaded itself mid-shift, like a crash)
def test_no_new_version_put_on_while_a_job_card_is_up(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + """ kana(46); earlier('counter'); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter'); await wait(300);
      const n = () => window.__re || 0; reloadPage = () => { window.__re = n() + 1; }; swUpdated = true; const out = { card: Boolean(document.querySelector('.wk-counter')) };
      updateIfCalm(); out.up = n(); CLASS.close(); updateIfCalm(); out.shut = n(); return JSON.stringify(out); })()"""))
    assert r == {'card': True, 'up': 0, 'shut': 1}, r

# ---- 站櫃 (らんらん, 周おばあさん): a customer says what they want; hand it over (two of it) ----
COUNTER = """const vocab = (r) => { const v = REG.vocab.find((x) => x.r === r && (x.lv === 'PRE_N5' || x.lv === 'N5')); state.srs[v.key] = rec(); };
  const num = (w, r) => { const v = REG.vocab.find((x) => x.w === w && x.r === r); state.srs[v.key] = rec(); };   // a number word learned
  const nums = () => [['一', 'いち'], ['二', 'に'], ['三', 'さん'], ['四', 'よん'], ['五', 'ご'], ['六', 'ろく'], ['七', 'なな'], ['八', 'はち'], ['九', 'きゅう'], ['十', 'じゅう'], ['百', 'ひゃく'], ['千', 'せん'], ['円', 'えん']].forEach(([w, r]) => num(w, r));
  const serve = async () => { const t = JOBS.counter.now(), g = document.querySelector(`.wk-good[data-good="${t.good[0]}"]`); g.click(); if (t.kind === 'two') { await wait(150); g.click(); } await wait(900); };"""

def test_counter_offers_only_readable_goods(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + COUNTER + """ kana(15);
      const runs = Array.from({ length: 6 }, () => JOBS.counter.make()).flat();
      return JSON.stringify({ goods: [...new Set(runs.flatMap((t) => t.goods.map((g) => g[0])))].sort(), kinds: [...new Set(runs.map((t) => t.kind))], four: runs.every((t) => t.goods.length === 4 && t.goods.some((g) => g[0] === t.good[0])) }); })()"""))
    assert set(r['goods']) <= {'かさ', 'すし', 'いす', 'こけし'} and len(r['goods']) == 4 and r['kinds'] == ['name'] and r['four'], r

def test_counter_offers_a_good_with_a_small_kana(b):   # せっけん: its っ read as the つ seen
    r = json.loads(ev(b, "(async () => { " + BEGIN + COUNTER + """ kana(46);
      const runs = Array.from({ length: 10 }, () => JOBS.counter.make()).flat(); return JSON.stringify({ soap: runs.some((t) => t.goods.some((g) => g[0] === 'せっけん')) }); })()"""))
    assert r == {'soap': True}, r

# 2026-11-19, the user: 周 keeps the listening, no reckoning — two of it once ふたつ is learned, a price never (that is 收銀's)
def test_counter_asks_two_once_learned_and_never_a_price(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + COUNTER + """ kana(46); vocab('ふたつ'); vocab('いくら'); nums();
      const runs = Array.from({ length: 8 }, () => JOBS.counter.make()).flat(); return JSON.stringify({ kinds: [...new Set(runs.map((t) => t.kind))].sort() }); })()"""))
    assert r == {'kinds': ['name', 'two']}, r

# 2026-11-19, the user: a shift should begin with how it is played and what it asks of you, then はい／いいえ — はたらく opens the
# rules card; はい begins the shift, いいえ leaves it be; the keepers' first word keeps only what they say in Japanese
def test_working_starts_with_the_rules_and_a_yes(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('counter'); location.hash = '#/chinadori'; route(); await wait(300); window.__ctx = null;
      document.querySelector('.npc[data-npc="zhou"]').click(); for (let i = 0; i < 60 && !document.querySelector('.talk [data-go="work"]'); i++) await wait(100); await wait(300);
      document.querySelector('.talk [data-go="work"]').click(); await wait(200);   // the hero says it; a tap on
      const said = document.querySelector('.talk .talk-ja').textContent.trim(), early = Boolean(document.querySelector('.wk-rules')); document.querySelector('.talk').click();
      for (let i = 0; i < 30 && !document.querySelector('.wk-rules'); i++) await wait(100);
      const card = document.querySelector('.wk-rules'), text = card ? card.textContent : '', btn = (a) => document.querySelector(`.wk-rules [data-rules="${a}"]`);
      const out = { said: said.startsWith('はい、てつだいます。') && !early, card: Boolean(card), ran: Boolean(window.__ctx), name: text.includes('站櫃'), how: text.includes('玩法'), uses: text.includes('需要的能力'), pay: text.includes('底薪 60 円'), secs: text.includes('5 秒'),
        yes: btn('yes') && btn('yes').textContent.includes('はい'), no: btn('no') && btn('no').textContent.includes('いいえ'), blue: card.querySelectorAll('.btn-primary').length };
      btn('no').click(); await wait(300); Object.assign(out, { gone: !document.querySelector('.wk-rules'), ranNo: Boolean(window.__ctx), day: WORK.today() });
      WORK.intro(yard(), 'counter'); await wait(200); btn('yes').click(); await wait(300); Object.assign(out, { ranYes: Boolean(window.__ctx), shut: !document.querySelector('.wk-rules') });
      kana(4); WORK.intro(yard(), 'counter'); await wait(200); out.closed = !document.querySelector('.wk-rules');   // not open to this learner: why, and no card
      out.zhOnly = Object.values(TOWN.WORK.first).flat().filter((l) => !l[1]).length;
      return JSON.stringify(out); })()"""))
    assert r == {'said': True, 'card': True, 'ran': False, 'name': True, 'how': True, 'uses': True, 'pay': True, 'secs': True, 'yes': True, 'no': True, 'blue': 0, 'gone': True, 'ranNo': False, 'day': None, 'ranYes': True, 'shut': True, 'closed': True, 'zhOnly': 0}, r

# the final review's I-1 (2026-11-25): はい shuts the rules card (CLASS.close), which draws the place anew at once when it is out of date
# (an hour turned while the card was up) — the keeper's first word opens in the place as it is drawn now, never in the old one taken
# off the page (nothing shown, the shift never begun); tapped through, 站櫃's card
def test_yes_on_the_rules_begins_the_first_shift_after_a_redraw(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      location.hash = '#/chinadori'; route(); await wait(300); const old = yard();
      WORK.intro(yard(), 'counter'); await wait(200); yard().dataset.sig = 'stale';   // the hour turned while the rules card was up
      document.querySelector('.wk-rules [data-rules="yes"]').click(); await wait(300);
      const t = document.querySelector('.talk'), out = { redrawn: yard() !== old, talk: Boolean(t) && t.textContent.includes('わたして') };
      for (let i = 0; i < 40 && !document.querySelector('.wk-counter'); i++) { const k = document.querySelector('.talk'); if (k) k.click(); await wait(150); }
      out.card = Boolean(document.querySelector('.wk-counter')); CLASS.close(); return JSON.stringify(out); })()"""))
    assert r == {'redrawn': True, 'talk': True, 'card': True}, r

# 2026-11-15, the user: the thing asked for was printed in the bubble and on the counter both — matching the same kana, nothing
# heard; now the word in the bubble is a blank to listen to (tap it to hear it again), shown once handed over or after two misses
def test_the_customers_word_is_heard_not_read(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); earlier('counter'); window.__said = []; window.speakAs = (w, l) => { __said.push(w + ':' + l); return Promise.resolve(); };
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100);
      const t = JOBS.counter.now(), bub = () => document.querySelector('.wk-bub b').textContent, out = { kind: t.kind, hidden: !bub().includes(t.good[0]) };
      out.icon = Boolean(document.querySelector('.wk-bub .wk-ear svg')) && !document.querySelector('.wk-bub').textContent.includes('🔊');   // the app's speaker, not 🔊 (2026-11-20)
      __said = []; document.querySelector('.wk-bub .wk-ear').click(); await wait(100); out.again = __said.includes(t.who + ':' + t.good[0] + 'を ください。');
      const wrong = [...document.querySelectorAll('.wk-good')].find((g) => g.dataset.good !== t.good[0]); wrong.click(); await wait(100); out.oneMiss = !bub().includes(t.good[0]);
      wrong.click(); await wait(100); out.twoMiss = bub().includes(t.good[0]);
      return JSON.stringify(out); })()"""))
    assert r == {'kind': 'name', 'hidden': True, 'icon': True, 'again': True, 'oneMiss': True, 'twoMiss': True}, r

# 2026-11-20, the user: 20 s was too long — 5, and from the end of their asking: none of it lost while the word is still being said
def test_the_counter_clock_starts_once_the_customer_has_asked(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); earlier('counter'); window.speakAs = (w, l) => (l.endsWith('ください。') ? wait(800) : Promise.resolve());
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100);
      const bar = () => parseFloat(document.querySelector('.wk-counter .wk-pat').style.getPropertyValue('--p')); await wait(500); const out = { asking: bar() === 1 };
      await wait(1300); out.after = bar() > 0.7 && bar() < 0.9;   // about a second of five gone
      return JSON.stringify(out); })()"""))
    assert r == {'asking': True, 'after': True}, r

def test_the_word_shows_once_handed_over(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); earlier('counter'); window.speakAs = () => Promise.resolve();
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100);
      const t = JOBS.counter.now(); document.querySelector(`.wk-good[data-good="${t.good[0]}"]`).click(); await wait(100);
      return JSON.stringify({ shown: document.querySelector('.wk-bub b').textContent.includes(t.good[0] + 'を ください') }); })()"""))
    assert r == {'shown': True}, r

def test_a_counter_shift_pays(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); vocab('ふたつ'); vocab('いくら'); nums(); earlier('counter'); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter'); await wait(1200); const out = { card: Boolean(document.querySelector('.wk-counter')) };
      for (let k = 0; k < 10; k++) { for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100); await serve(); }
      for (let i = 0; i < 40 && !document.querySelector('.wk-result'); i++) await wait(100); const t = state.work.res['2026-11-10'];
      return JSON.stringify(Object.assign(out, { yen: t.yen, grade: t.grade })); })()"""))
    assert r == {'card': True, 'yen': 110, 'grade': 'S'}, r

# 2026-11-19, the user: every job timed, as 外場 is — a customer's patience under them (5 s at the counter, 2026-11-20), from their asking;
# a wrong thing handed costs some; 💦 あの、すみません！ then 💢 ちょっと！ (外場's words, in their voice); at none, いいです！ and
# off they go, the thing they wanted lit, the task lost (3), the next customer up
def test_a_counter_customer_out_of_patience_goes(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); earlier('counter'); window.__said = []; window.speakAs = (w, l) => { __said.push(w + ':' + l); return Promise.resolve(); };
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100);
      const t = JOBS.counter.now(), bar = () => parseFloat(document.querySelector('.wk-counter .wk-pat').style.getPropertyValue('--p')), cust = () => document.querySelector('.wk-counter .wk-cust');
      const out = { full: bar() > 0.95 }; [...document.querySelectorAll('.wk-good')].find((g) => g.dataset.good !== t.good[0]).click(); await wait(100); out.cost = bar() < 0.82;
      let moods = new Set(); JOBS.pat.scale = 0.08; for (let i = 0; i < 80 && !(0 in WORK.today().score); i++) { moods.add(cust().dataset.mood); await wait(25); } JOBS.pat.scale = 1;
      Object.assign(out, { moods: [...moods].filter(Boolean).sort(), sign: cust().querySelector('.wk-emo').textContent, score: WORK.today().score[0],
        again: __said.includes(t.who + ':あの、すみません！'), hey: __said.includes(t.who + ':ちょっと！'), out: __said.some((x) => x === t.who + ':いいです！' || x === t.who + ':もう いいです！'),
        lit: (document.querySelector('.wk-good.wk-hint') || {}).dataset.good === t.good[0] });
      for (let i = 0; i < 40 && JOBS.counter.now() === t; i++) await wait(100); for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100);
      Object.assign(out, { next: document.querySelector('.wk-counter .wk-n').textContent, fresh: bar() > 0.95 && !cust().dataset.mood });
      return JSON.stringify(out); })()"""))
    assert r == {'full': True, 'cost': True, 'moods': ['mad', 'meh'], 'sign': '💢', 'score': 3, 'again': True, 'hey': True, 'out': True, 'lit': True, 'next': '2／10', 'fresh': True}, r

def test_the_counter_card_fits_a_phone(b):
    r = json.loads(b.run([("metrics", (360, 640)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); vocab('いくら'); nums(); earlier('counter');
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter'); await wait(1500);
      const c = document.querySelector('.wk-counter .cls-card').getBoundingClientRect(), goods = [...document.querySelectorAll('.wk-good')].map((x) => x.getBoundingClientRect());
      return JSON.stringify({ bottom: c.bottom <= innerHeight + 1, side: c.left >= 0 && c.right <= innerWidth + 1, goods: goods.length === 4 && goods.every((q) => q.width >= 60 && q.height >= 60),
        tags: document.querySelectorAll('.wk-counter .wk-good small').length }); })()""")])[-1])
    assert r == {'bottom': True, 'side': True, 'goods': True, 'tags': 0}, r   # no prices at the counter (2026-11-20, the user: those are 收銀's)

def test_the_generator_has_the_counter_lines(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ const all = talkLines().map(([w, l]) => w + ':' + l), sayer = JOBS.counter.sayer;
      return JSON.stringify([sayer('かさ') + ':かさを ください。', sayer('かさ') + ':かさを ふたつ ください。', 'hero:いらっしゃいませ！', 'hero:ありがとうございました！'].filter((x) => !all.includes(x))); })()"""))
    assert r == [], r

# ---- 收銀 (ふく, 張さん): 2026-11-19, the user — 張's tasks to 包包子, his shop the money: a thing's price, then two (or one of it
# twice) summed, spelled in pieces; open once いくら, 円 and the numbers are learned. 2026-11-20, the user: prices to the yen (tens
# and ones), never three things (that is reckoning) ----
TILL = """const tiles = () => [...document.querySelectorAll('.wk-till .wk-tile')];
  const ready = async () => { for (let i = 0; i < 60 && !(tiles().length && !tiles().some((x) => x.disabled)); i++) await wait(100); };   // the next customer's pieces up
  const pay = async () => { const t = JOBS.till.now(); for (const p of t.parts) { tiles().find((x) => x.dataset.p === p && !x.disabled).click(); await wait(60); } await wait(900); };"""

def test_the_till_opens_once_the_numbers_are_learned(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + COUNTER + """ kana(46); const out = { bare: WORK.can('till') }; vocab('いくら');
      [['円', 'えん'], ['十', 'じゅう'], ['百', 'ひゃく'], ['千', 'せん'], ['二', 'に'], ['三', 'さん'], ['四', 'よん'], ['五', 'ご'], ['六', 'ろく'], ['七', 'なな'], ['八', 'はち']].forEach(([w, r]) => num(w, r));
      out.one = WORK.can('till'); num('九', 'きゅう'); out.all = WORK.can('till').ok;
      return JSON.stringify(out); })()"""))
    assert not r['bare']['ok'] and '「いくら」' in r['bare']['why'] and '「九」' in r['bare']['why'], r
    assert not r['one']['ok'] and r['one']['why'] == '先學會「九」，就能來收銀。' and r['all'], r

def test_a_till_shift_is_four_of_one_then_six_of_two(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + COUNTER + """ kana(46); vocab('ふたつ'); const runs = Array.from({ length: 30 }, () => JOBS.till.make()), all = runs.flat();
      return JSON.stringify({ many: [...new Set(runs.map((t) => t.map((x) => x.things.length).join('')))], kinds: [...new Set(all.map((t) => t.kind))].sort(),
        sums: all.every((t) => t.sum === t.things.reduce((a, g) => a + g[2], 0) && t.parts.join('') === YEN.reading(t.sum)),
        twice: all.filter((t) => t.kind === 'two').every((t) => t.things.length === 2 && t.things[0] === t.things[1]),
        apart: all.filter((t) => t.kind === 'sum').every((t) => new Set(t.things).size === t.things.length) }); })()"""))
    assert r == {'many': ['1111222222'], 'kinds': ['one', 'sum', 'two'], 'sums': True, 'twice': True, 'apart': True}, r

# the pieces: the thousands (せん, に＋せん, さん＋ぜん), the hundreds (さんびゃく, ろっぴゃく, はっぴゃく), the tens (はち＋じゅう), the ones
# (4: よ), えん — among ひゃく's other sounds, せん／ぜん, ろく by ろっ, はち by はっ (はっ by はち), いち before a bare ひゃく, せん or じゅう; every
# price and sum ふく's shelves come to, and none of those sums ends in a 4, 7 or 9
def test_every_sum_is_spelled_with_its_sound_changes(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ const sp = JOBS.till.spell, has = (n, ...ps) => ps.every((p) => sp(n).tiles.includes(p)), ps = TOWN.WORK.fuku.map((g) => g[2]);
      const ns = [...new Set([...Array.from({ length: 40 }, (_, i) => (i + 1) * 100), ...Array.from({ length: 99 }, (_, i) => i + 1), ...ps, ...ps.flatMap((a) => ps.map((c) => a + c))])];
      const bad = ns.filter((n) => { const t = sp(n), near = t.tiles.filter((x) => !t.parts.includes(x)); return t.parts.join('') !== YEN.reading(n) || new Set(near).size !== near.length || t.tiles.length > 12 || !t.parts.every((p) => t.tiles.includes(p)); });
      return JSON.stringify({ bad, parts: [1700, 3200, 600, 198, 2360, 14].map((n) => sp(n).parts.join('|')), ones: [...new Set(ps.flatMap((a) => ps.map((c) => (a + c) % 10)))].sort(),
        near: [has(600, 'ろっ', 'ろく', 'ぴゃく', 'ひゃく', 'びゃく'), has(800, 'はち'), has(100, 'いち'), has(1000, 'いち', 'ぜん'), has(3200, 'せん'), has(1700, 'ぜん'), has(10, 'いち'), has(180, 'はっ', 'いち'), has(4, 'よん')] }); })()"""))
    assert r == {'bad': [], 'parts': ['せん|なな|ひゃく|えん', 'さん|ぜん|に|ひゃく|えん', 'ろっ|ぴゃく|えん', 'ひゃく|きゅう|じゅう|はち|えん', 'に|せん|さん|びゃく|ろく|じゅう|えん', 'じゅう|よ|えん'],
                 'ones': [0, 3, 5, 6, 8], 'near': [True] * 9}, r

def test_a_sum_is_spelled_piece_by_piece(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TILL + """ kana(46); vocab('いくら'); nums(); earlier('till'); window.__said = []; window.speakAs = (w, l) => { __said.push(w + ':' + l); return Promise.resolve(); };
      state.work.res['2026-11-10'] = { place: 'till', done: 7, score: { 0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0 } };   // the eighth customer: two things
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'till'); await ready();
      const t = JOBS.till.now(), out = { kind: t.kind, things: document.querySelectorAll('.wk-till .wk-goods .wk-good').length, tags: [...document.querySelectorAll('.wk-till .wk-good small')].reduce((a, x) => a + parseInt(x.textContent, 10), 0) === t.sum,
        asked: document.querySelector('.wk-till .wk-bub').textContent.includes('ぜんぶで いくらですか'), slots: document.querySelectorAll('.wk-till .wk-spell i').length === t.parts.length };
      const bad = tiles().find((x) => !t.parts.includes(x.dataset.p)); bad.click(); await wait(100); bad.click(); await wait(100);
      out.hint = tiles().some((x) => x.classList.contains('wk-hint') && x.dataset.p === t.parts[0]);
      for (const p of t.parts) { tiles().find((x) => x.dataset.p === p && !x.disabled).click(); await wait(60); }
      await wait(400); out.said = __said.includes('hero:ぜんぶで ' + YEN.reading(t.sum) + 'です。'); out.misses = WORK.today().score[7];
      return JSON.stringify(out); })()"""))
    assert r == {'kind': 'sum', 'things': 2, 'tags': True, 'asked': True, 'slots': True, 'hint': True, 'said': True, 'misses': 2}, r

def test_a_till_shift_pays(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TILL + """ kana(46); vocab('ふたつ'); vocab('いくら'); nums(); earlier('till'); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'till'); const out = { card: Boolean(document.querySelector('.wk-till')) };
      for (let k = 0; k < 10; k++) { await ready(); await pay(); }
      for (let i = 0; i < 40 && !document.querySelector('.wk-result'); i++) await wait(100); const t = state.work.res['2026-11-10'];
      return JSON.stringify(Object.assign(out, { yen: t.yen, grade: t.grade, place: t.place })); })()"""))
    assert r == {'card': True, 'yen': 150, 'grade': 'S', 'place': 'till'}, r

# the till's customers wait as long as their things take: 30 s for one, 45 for two; at none they go, the sum shown whole
def test_a_till_customer_out_of_patience_goes(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TILL + """ kana(46); vocab('いくら'); nums(); earlier('till'); window.__said = []; window.speakAs = (w, l) => { __said.push(w + ':' + l); return Promise.resolve(); };
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'till'); await ready();
      const t = JOBS.till.now(), bar = () => parseFloat(document.querySelector('.wk-till .wk-pat').style.getPropertyValue('--p'));
      const bad = tiles().find((x) => !t.parts.includes(x.dataset.p)); bad.click(); await wait(100); const out = { cost: bar() < 0.91 && bar() > 0.85 };
      JOBS.pat.scale = 0.02; for (let i = 0; i < 80 && !(0 in WORK.today().score); i++) await wait(25); JOBS.pat.scale = 1;
      Object.assign(out, { score: WORK.today().score[0], out: __said.some((x) => x === t.who + ':いいです！' || x === t.who + ':もう いいです！'),
        whole: [...document.querySelectorAll('.wk-till .wk-spell b')].map((x) => x.textContent).join('') === YEN.reading(t.sum), shut: tiles().every((x) => x.disabled) });
      await ready(); out.next = document.querySelector('.wk-till .wk-n').textContent;
      return JSON.stringify(out); })()"""))
    assert r == {'cost': True, 'score': 3, 'out': True, 'whole': True, 'shut': True, 'next': '2／10'}, r

def test_the_till_card_fits_a_phone(b):
    r = json.loads(b.run([("metrics", (360, 640)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + BEGIN + HELP + COUNTER + TILL + """ kana(46); vocab('いくら'); nums(); earlier('till');
      state.work.res['2026-11-10'] = { place: 'till', done: 9, score: Object.fromEntries(Array.from({ length: 9 }, (_, k) => [k, 0])) };   // two things
      TOWN.WORK.fuku = [['こめ', '米', 1480], ['ぎょうざ', '餃子', 880]];   // 2,360: the most pieces
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'till'); await ready(); await wait(300);
      const c = document.querySelector('.wk-till .cls-card'), q = c.getBoundingClientRect(), ts = tiles().map((x) => x.getBoundingClientRect());
      return JSON.stringify({ n: ts.length, bottom: q.bottom <= innerHeight + 1, side: q.left >= 0 && q.right <= innerWidth + 1, tiles: ts.every((t) => t.height >= 36 && t.right <= q.right && t.bottom <= innerHeight) }); })()""")])[-1])
    assert r == {'n': 12, 'bottom': True, 'side': True, 'tiles': True}, r

# the test site's switch (2026-11-19, the user had never met a price): 收銀 open whatever is learned
# — the kana too (2026-11-20: on a device still in 入門, under 46 seen, 張 never offered it, the switch on or not)
def test_the_test_site_can_open_the_till(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(30); const out = { before: WORK.can('till').ok, offer0: WORK.offer('zhang', 'chinadori') };
      out.on = JOBS.till.numsTool(); out.open = WORK.can('till').ok; out.offer = WORK.offer('zhang', 'chinadori'); out.off = JOBS.till.numsTool(); out.after = WORK.can('till').ok;
      return JSON.stringify(out); })()"""))
    assert [r['before'], r['offer0'], r['open'], r['offer'], r['after']] == [False, None, True, 'till', False] and '不看學過沒' in r['on'] and '恢復' in r['off'], r

def test_the_generator_has_the_till_lines(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ const all = talkLines().map(([w, l]) => w + ':' + l);
      return JSON.stringify(['kaneda:これ、いくらですか。', 'kaneda:ぜんぶで いくらですか。', 'mike:これを ふたつ ください。', 'hero:きゅうじゅうはちえんです。', 'hero:ぜんぶで にせんさんびゃくろくじゅうえんです。',
        'hero:ぜんぶで ひゃくきゅうじゅうろくえんです。', 'zhang:…ゆっくりで いい。まちがえないで。', 'zhang:よし。'].filter((x) => !all.includes(x))); })()"""))
    assert r == [], r

# ---- 包包子 (福明, 王): 2026-11-15, the user — a close-up of the hero making the bun; six cells of kana, a kana said, tap it: the
# bun one step on, that cell a new kana, the next said; thirty taps = five buns; all right in time, five buns in the steamer ----
BUNS = """const make = async () => { location.hash = '#/chinatown'; route(); await wait(300); earlier('buns'); WORK.start(yard(), 'buns'); await wait(300); };
  const idle = async () => { for (let i = 0; i < 60 && JOBS.buns.now() && JOBS.buns.now().wait; i++) await wait(50); };
  const tap = async (right) => { await idle(); const n = JOBS.buns.now(), keys = [...document.querySelectorAll('.wk-key')];
    (right ? keys.find((x) => x.dataset.k === n.target) : keys.find((x) => x.dataset.k !== n.target)).click(); await wait(40); };
  const step = () => Number(document.querySelector('.wk-closeup').dataset.step), basic = new Set(REG.kana.slice(0, 46).map((x) => x.ch));"""

def test_the_bun_board_says_a_kana_on_it(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.__said = []; window.speak = (t) => { __said.push(t); return Promise.resolve(); }; window.speakAs = () => Promise.resolve();
      await make(); const n = JOBS.buns.now(), keys = [...document.querySelectorAll('.wk-key')].map((x) => x.dataset.k);
      return JSON.stringify({ six: keys.length === 6 && new Set(keys).size === 6, on: keys.includes(n.target), said: __said[__said.length - 1] === n.target, basic: keys.every((c) => basic.has(c)),
        twins: keys.includes('お') && keys.includes('を'), step: step(), steamer: document.querySelectorAll('.wk-steamer .wk-done').length }); })()"""))
    assert r == {'six': True, 'on': True, 'said': True, 'basic': True, 'twins': False, 'step': 0, 'steamer': 0}, r

def test_a_right_tap_moves_the_bun_and_swaps_the_cell(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.__said = []; window.speak = (t) => { __said.push(t); return Promise.resolve(); }; window.speakAs = () => Promise.resolve();
      await make(); const t = JOBS.buns.now().target, at = [...document.querySelectorAll('.wk-key')].findIndex((x) => x.dataset.k === t);
      await tap(true); const keys = [...document.querySelectorAll('.wk-key')].map((x) => x.dataset.k), n = JOBS.buns.now();
      return JSON.stringify({ step: step(), swapped: keys[at] !== t, six: new Set(keys).size === 6, next: n.target !== t && keys.includes(n.target) && __said[__said.length - 1] === n.target, tap: n.tap }); })()"""))
    assert r == {'step': 1, 'swapped': True, 'six': True, 'next': True, 'tap': 1}, r

def test_a_miss_sets_the_bun_askew_and_twice_lights_the_cell(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      await make(); const t = JOBS.buns.now().target; await tap(false); const out = { step: step(), askew: document.querySelector('.wk-closeup').classList.contains('flaw'), hint: Boolean(document.querySelector('.wk-key.wk-hint')) };
      await tap(false); out.lit = document.querySelector('.wk-key.wk-hint').dataset.k === t; out.same = JOBS.buns.now().target === t;
      return JSON.stringify(out); })()"""))
    assert r == {'step': 0, 'askew': True, 'hint': False, 'lit': True, 'same': True}, r

def test_three_taps_are_one_task_and_thirty_pay(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      await make(); const day = () => state.work.res['2026-11-10']; await tap(true); await tap(true); const out = { two: day().done }; await tap(true); out.three = day().done;
      for (let i = 3; i < 30; i++) await tap(true);
      for (let i = 0; i < 60 && !document.querySelector('.wk-result'); i++) await wait(100);
      return JSON.stringify(Object.assign(out, { done: day().done, yen: day().yen, grade: day().grade })); })()"""))
    assert r == {'two': 0, 'three': 1, 'done': 10, 'yen': 130, 'grade': 'S'}, r

def test_a_shift_resumed_starts_at_its_tap(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      state.work.res['2026-11-10'] = { place: 'buns', done: 7, score: { 0: 0, 1: 0, 2: 1, 3: 3, 4: 9, 5: 9, 6: 1 } }; await make();   // a perfect bun, an askew one (three misses in its last three: finished, not late — the review, 2026-11-20), a late one (9), half of one
      return JSON.stringify({ tap: JOBS.buns.now().tap, step: step(), askew: document.querySelector('.wk-closeup').classList.contains('flaw'), steamer: document.querySelectorAll('.wk-steamer .wk-done').length,
        shiny: document.querySelectorAll('.wk-steamer .wk-done.ok').length, ugly: document.querySelectorAll('.wk-steamer .wk-done.ugly').length, clock: getComputedStyle(document.querySelector('.wk-clock')).display !== 'none' }); })()"""))
    assert r == {'tap': 21, 'step': 3, 'askew': True, 'steamer': 3, 'shiny': 1, 'ugly': 1, 'clock': True}, r

def test_all_right_in_time_fills_the_steamer(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      await make(); for (let i = 0; i < 30; i++) await tap(true); await wait(300);
      return JSON.stringify({ gold: document.querySelector('.wk-buns .cls-card').classList.contains('wk-shine-all'), buns: document.querySelectorAll('.wk-steamer .wk-done.ok').length,
        said: document.querySelector('.wk-say').textContent.includes('てんさい') }); })()"""))
    assert r == {'gold': True, 'buns': 5, 'said': True}, r

def test_a_miss_keeps_the_steamer_plain(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      await make(); await tap(false); for (let i = 0; i < 30; i++) await tap(true); await wait(300);
      return JSON.stringify({ gold: document.querySelector('.wk-buns .cls-card').classList.contains('wk-shine-all') }); })()"""))
    assert r == {'gold': False}, r

# 2026-11-19, the user: every job timed, as 外場 is — each bun on its own clock (the bar by the speaker, from its first step; 15 s, 2026-11-20): out, the
# rest of its tasks lost, 王's おそい！, the bun a sorry lump on the board (2026-11-20, the user: an ugly bun for one not finished)
# that goes into the steamer so, and the next bun is begun; no gold for that shift
def test_a_bun_past_its_clock_goes_in_ugly_and_the_next_begins(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); window.speak = () => Promise.resolve(); window.__said = []; window.speakAs = (w, l) => { __said.push(w + ':' + l); return Promise.resolve(); };
      await make(); const bar = () => parseFloat(document.querySelector('.wk-clock').style.getPropertyValue('--p'));
      await tap(true); await tap(true); await wait(400); const out = { running: bar() < 1 && bar() > 0.9 };
      JOBS.pat.scale = 0.01; for (let i = 0; i < 40 && JOBS.buns.now() && JOBS.buns.now().tap < 6; i++) await wait(50); JOBS.pat.scale = 1;
      Object.assign(out, { tap: JOBS.buns.now().tap, score: Object.assign({}, WORK.today().score), said: __said.includes('wang:おそい！'), lump: JOBS.buns.now().lump && document.querySelector('.wk-closeup').classList.contains('lump'),
        steamer: document.querySelectorAll('.wk-steamer .wk-done').length, red: document.querySelector('.wk-clock').dataset.mood === 'mad' });
      await idle(); await wait(300); Object.assign(out, { fresh: bar() > 0.95 && document.querySelector('.wk-clock').dataset.mood === 'ok', step: step(), board: !document.querySelector('.wk-closeup').classList.contains('lump'),
        ugly: document.querySelectorAll('.wk-steamer .wk-done.ugly').length, after: document.querySelectorAll('.wk-steamer .wk-done').length });
      for (let i = 6; i < 30; i++) await tap(true); await wait(300);
      Object.assign(out, { gold: document.querySelector('.wk-buns .cls-card').classList.contains('wk-shine-all'), grade: WORK.today().grade });
      return JSON.stringify(out); })()"""))
    assert r == {'running': True, 'tap': 6, 'score': {'0': 9, '1': 9}, 'said': True, 'lump': True, 'steamer': 0, 'red': True, 'fresh': True, 'step': 0, 'board': True, 'ugly': 1, 'after': 1, 'gold': False, 'grade': 'B'}, r

def test_buns_only_while_wang_is_there(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); TOWNEV.clock = { h: 21, day: new Date(2026, 10, 10) }; const night = WORK.can('buns');
      TOWNEV.clock = { h: 12, day: new Date(2026, 10, 10) }; return JSON.stringify({ night, noon: WORK.can('buns').ok }); })()"""))
    assert not r['night']['ok'] and '王' in r['night']['why'] and r['noon'], r

def test_the_bun_card_fits_a_phone(b):
    r = json.loads(b.run([("metrics", (360, 640)), ("nav", URL), ("wait", READY), ("eval", "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); await make(); await wait(200);
      const card = document.querySelector('.wk-buns .cls-card'), keys = [...document.querySelectorAll('.wk-key')].map((x) => x.getBoundingClientRect()), c = card.getBoundingClientRect();
      const ear = document.querySelector('.wk-krow .wk-ear'), svg = ear.querySelector('svg'), out = { fits: card.scrollHeight <= card.clientHeight + 1 && c.bottom <= innerHeight + 1, side: c.left >= 0 && c.right <= innerWidth + 1,
        keys: keys.length === 6 && keys.every((q) => q.width >= 60 && q.height >= 48), ear: Boolean(svg) && !ear.textContent.includes('🔊') && svg.getBoundingClientRect().width >= 18 && ear.getBoundingClientRect().width >= 40 };   // the app's speaker, not 🔊 (2026-11-20, the user)
      CLASS.close(); WORK.intro(yard(), 'buns'); await wait(200); const rules = document.querySelector('.wk-rules').textContent; out.rules = rules.includes('15 秒') && !rules.includes('🔊');
      return JSON.stringify(out); })()""")])[-1])
    assert r == {'fits': True, 'side': True, 'keys': True, 'ear': True, 'rules': True}, r

# 2026-11-19, the user: 張's tasks to 包包子 — the first job, at five kana seen: four cells of those while under twelve are seen
def test_buns_open_at_five_kana_on_a_board_of_four(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(5); window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve(); window.__errs = []; window.addEventListener('error', (e) => __errs.push(String(e.message)));
      const out = { can: WORK.can('buns').ok }, keys = () => [...document.querySelectorAll('.wk-key')].map((x) => x.dataset.k), mine = (ks) => ks.length === 4 && new Set(ks).size === 4 && ks.every((c) => 'あいうえお'.includes(c));
      await make(); out.four = mine(keys()) && document.querySelector('.wk-keys').classList.contains('four');
      for (let i = 0; i < 12; i++) await tap(true); out.still = mine(keys()) && JOBS.buns.now().tap === 12;
      CLASS.close(); delete state.work.res['2026-11-10']; kana(12); await make(); out.six = keys().length;
      return JSON.stringify(Object.assign(out, { errs: __errs })); })()"""))
    assert r == {'can': True, 'four': True, 'still': True, 'six': 6, 'errs': []}, r

# 2026-11-20, the user: 包包子 back to kana only (張's words that came in with test.31 out again), hiragana and katakana both — the
# board from every 清音 seen, a kana never beside its other script (あ／ア sound the same), never a word, however many are learned
def test_the_bun_board_has_hiragana_and_katakana_and_no_words(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ REG.kana.filter((x) => x.seion).forEach((x) => { state.srs[x.key] = rec(); }); words(['これ', 'それ', 'あれ', 'どれ', 'ここ']);
      window.__said = []; window.speak = (t) => { __said.push(t); return Promise.resolve(); }; window.speakAs = () => Promise.resolve();
      const kata = (c) => c >= 'ァ' && c <= 'ヶ', hira = (c) => (kata(c) ? String.fromCharCode(c.charCodeAt(0) - 0x60) : c), boards = [];
      await make(); for (let i = 0; i < 24; i++) { await idle(); boards.push([...document.querySelectorAll('.wk-key')].map((x) => x.dataset.k)); await tap(true); }
      const all = boards.flat();
      return JSON.stringify({ six: boards.every((k) => k.length === 6), kata: all.some(kata), hira: all.some((c) => !kata(c)), kana: all.every((c) => c.length === 1),
        apart: boards.every((k) => new Set(k.map(hira)).size === 6 && !(k.map(hira).includes('お') && k.map(hira).includes('を'))), saidKata: __said.some(kata), words: __said.filter((t) => t.length > 1) }); })()"""))
    assert r == {'six': True, 'kata': True, 'hira': True, 'kana': True, 'apart': True, 'saidKata': True, 'words': []}, r

# ---- the final review's findings (2026-11-15) ----
def test_a_shift_closed_at_its_last_moment_is_still_paid(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); earlier('counter'); window.__errs = []; window.addEventListener('error', (e) => __errs.push(String(e.message)));
      window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve(); location.hash = '#/chinadori'; route(); await wait(300);
      const on = async () => { for (let i = 0; i < 40 && !document.querySelector('.wk-cust.on'); i++) await wait(100); };
      WORK.start(yard(), 'counter'); for (let k = 0; k < 9; k++) { await on(); await serve(); }
      await on(); const t = JOBS.counter.now(); document.querySelector(`.wk-good[data-good="${t.good[0]}"]`).click(); CLASS.close();   // the tenth, and the card shut at once
      await wait(1500); document.querySelectorAll('.wk-result').forEach((x) => x.remove()); const d = state.work.res['2026-11-10'];
      const again = WORK.start(yard(), 'counter'); await wait(300);
      return JSON.stringify({ yen: d.yen, again, errs: __errs }); })()"""))
    assert r == {'yen': 110, 'again': False, 'errs': []}, r

def test_one_who_knows_kana_already_can_do_every_job(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + """ kana(0); state.kanaKnown = true; window.__errs = []; window.addEventListener('error', (e) => __errs.push(String(e.message)));
      window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve(); const out = {};
      out.buns = WORK.can('buns').ok; out.counter = JOBS.counter.make().every((t) => t.good && t.goods.length === 4);
      out.waiter = WORK.can('waiter').ok; out.till = WORK.can('till').ok;
      return JSON.stringify(Object.assign(out, { errs: __errs })); })()"""))
    assert r == {'buns': True, 'counter': True, 'waiter': False, 'till': False, 'errs': []}, r   # 外場 still wants its 入門 words, 收銀 its numbers

def test_a_card_shut_and_opened_again_follows_the_new_one(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + """ kana(46); earlier('buns'); window.speak = () => Promise.resolve(); window.speakAs = () => new Promise((ok) => setTimeout(ok, 400));
      location.hash = '#/chinatown'; route(); await wait(300); WORK.start(yard(), 'buns'); await wait(300);
      for (let i = 0; i < 6; i++) await tap(true);   // a bun done: 王's word, then the next — due after the card is shut
      CLASS.close(); WORK.start(yard(), 'buns'); await wait(1200);
      return JSON.stringify({ tap: JOBS.buns.now().tap, step: step(), steamer: document.querySelectorAll('.wk-steamer .wk-done').length, cards: document.querySelectorAll('.wk-buns').length }); })()"""))
    assert r == {'tap': 6, 'step': 0, 'steamer': 1, 'cards': 1}, r

# ---- each line said to its end (2026-11-18, the user: in the jobs out on the street the voices were cut off by the next customer —
# each line stops the one before): the next customer, the next thing, the card shut, only once the line before is over ----
TALK = """window.__cut = []; window.__said = []; let talking = null;   // a line cut short by the next one (or by the card shut); every line begun, in order
  const says = (ms) => (w, l) => { if (talking) __cut.push(talking); __said.push(w + ':' + l); const me = talking = w + ':' + l; return new Promise((ok) => setTimeout(() => { if (talking === me) talking = null; ok(); }, ms)); };
  const talk = (asMs, kanaMs) => { window.speakAs = says(asMs); window.speak = (t) => says(kanaMs)('', t); window.stopSpeaking = () => { if (talking) __cut.push(talking + '（停）'); talking = null; }; };
  const hush = async () => { for (let i = 0; i < 80 && talking; i++) await wait(50); };
  const upTo = (job, n) => { state.work.res['2026-11-10'] = { place: job, done: n, score: Object.fromEntries(Array.from({ length: n }, (_, k) => [k, 0])) }; };"""

def test_the_till_says_each_line_to_its_end(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TILL + TALK + """ kana(46); vocab('いくら'); nums(); earlier('till'); talk(700, 400); upTo('till', 8);
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'till'); const R = Math.random; Math.random = () => 0.1;   // 張's word after each
      for (let k = 0; k < 2; k++) { await ready(); await hush(); const t = JOBS.till.now(); for (const p of t.parts) { tiles().find((x) => x.dataset.p === p && !x.disabled).click(); await wait(60); } await wait(200); }
      for (let i = 0; i < 100 && !document.querySelector('.wk-result'); i++) await wait(100); Math.random = R; const S = TOWN.WORK.say.till;
      return JSON.stringify({ cut: __cut, shut: !document.querySelector('.wk-till'), paid: state.work.res['2026-11-10'].yen > 0, end: __said[__said.length - 1] === S.who + ':' + S.end[0] }); })()"""))
    assert r == {'cut': [], 'shut': True, 'paid': True, 'end': True}, r   # 張's last word the last line, heard to its end before the card shut (parked 4)

def test_the_counter_says_each_line_to_its_end(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TALK + """ kana(46); earlier('counter'); talk(700, 400); upTo('counter', 8);
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter'); const R = Math.random; Math.random = () => 0.1;   // 周's word after each
      for (let k = 0; k < 2; k++) { for (let i = 0; i < 60 && !document.querySelector('.wk-cust.on'); i++) await wait(100); await hush();
        const t = JOBS.counter.now(); document.querySelector(`.wk-good[data-good="${t.good[0]}"]`).click(); await wait(200); }
      for (let i = 0; i < 80 && !document.querySelector('.wk-result'); i++) await wait(100); Math.random = R; const S = TOWN.WORK.say.counter;
      return JSON.stringify({ cut: __cut, shut: !document.querySelector('.wk-counter'), paid: state.work.res['2026-11-10'].yen > 0, end: __said[__said.length - 1] === S.who + ':' + S.end[0] }); })()"""))
    assert r == {'cut': [], 'shut': True, 'paid': True, 'end': True}, r   # 周's last word the last line, heard to its end before the card shut (parked 4)

# ruling 27 (Review Focus 5): at 周's counter (5 s of patience) a wrong thing handed as the customer's patience nears 0.6 — 周's word to
# its end, the customer's clock held meanwhile, then the miss's cost and their 「あの、すみません！」 after her word; nothing cut, to the end
def test_the_counter_keepers_word_after_a_miss_is_said_to_its_end(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TALK + """ kana(46); earlier('counter'); talk(700, 400); upTo('counter', 8);
      const sa = window.speakAs; window.__log = []; window.speakAs = (w, l) => { __log.push(w + ':' + l); return sa(w, l); };
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 60 && !document.querySelector('.wk-cust.on'); i++) await wait(100); await hush();
      const t = JOBS.counter.now(), bar = () => parseFloat(document.querySelector('.wk-counter .wk-pat').style.getPropertyValue('--p'));
      for (let i = 0; i < 300 && bar() > 0.72; i++) await wait(20);
      const from = __log.length, b0 = bar(); [...document.querySelectorAll('.wk-good')].find((g) => g.dataset.good !== t.good[0]).click(); await wait(350); const during = bar();   // read just before the tap (parked 5: a tick's drain between the wait and the tap is no flake)
      for (let i = 0; i < 100 && !__log.slice(from).some((l) => l === t.who + ':あの、すみません！'); i++) await wait(50); await hush();
      const out = { order: __log.slice(from, from + 2), held: during >= b0, bars: [b0, during] };
      const g = document.querySelector(`.wk-good[data-good="${t.good[0]}"]`); g.click(); if (t.kind === 'two') { await wait(150); g.click(); }
      for (let i = 0; i < 60 && !(JOBS.counter.now() !== t && document.querySelector('.wk-cust.on')); i++) await wait(100); await hush(); await serve();
      for (let i = 0; i < 100 && !document.querySelector('.wk-result'); i++) await wait(100);
      return JSON.stringify(Object.assign(out, { cut: __cut, shut: !document.querySelector('.wk-counter'), paid: state.work.res['2026-11-10'].yen > 0 })); })()"""))
    assert r['order'][0].startswith('zhou:') and r['order'][1].endswith(':あの、すみません！') and r['held'], r   # her word, then theirs; the clock held while she spoke
    assert r['cut'] == [] and r['shut'] and r['paid'], r

# N-1 (fix round 2): the voice lane is its card's — a wrong thing handed while the customer is still asking queues 周's word; the card
# shut at once and 站櫃 begun again: her old word is never said, nor printed in the new card, and the new shift's いらっしゃいませ and the
# next customer's asking are each said whole (the re-review's probe, rereview4_probe.py)
def test_a_shut_counter_card_says_nothing_more(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TALK + """ kana(46); earlier('counter'); talk(1500, 400);
      const sa = window.speakAs; window.__log = []; window.speakAs = (w, l) => { __log.push(w + ':' + l); return sa(w, l); };
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 200 && !(document.querySelector('.wk-cust.on') && JOBS.counter.now() && __log.some((l) => l.startsWith(JOBS.counter.now().who + ':'))); i++) await wait(30);
      const t = JOBS.counter.now(), Z = TOWN.WORK.say.counter, miss = Z.miss[0]; await wait(150);
      [...document.querySelectorAll('.wk-counter .wk-good')].find((g) => g.dataset.good !== t.good[0]).click(); await wait(100);
      CLASS.close(); const from = __log.length, c0 = __cut.length; WORK.start(yard(), 'counter'); await wait(4000);
      const s = document.querySelector('.wk-counter .wk-say'), out = { old: __log.slice(from).filter((l) => l === Z.who + ':' + miss).length, cut: __cut.slice(c0),
        say: s ? [s.textContent.includes(miss), s.classList.contains('bad')] : null, card: Boolean(document.querySelector('.wk-counter')), said: __log.slice(from) };
      CLASS.close(); return JSON.stringify(out); })()"""))
    assert r['old'] == 0 and r['cut'] == [] and r['say'] == [False, False] and r['card'], r
    assert r['said'][:1] == ['hero:いらっしゃいませ！'], r

# ruling 30 (fix round 2): with the test site's 無限次數 a shift begun again at once — an ended one's goodbye, still being said, never acts
# on the new card of the same job: 周's 站櫃 and ふく's 收銀 each keep their new card up, their own first customer at the counter (as
# test_ekimae's for 駅前)
def test_an_ended_counter_or_till_shifts_goodbye_never_touches_the_next_card(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + TILL + """ kana(46); vocab('いくら'); nums(); earlier('counter'); localStorage.setItem('nq_work_free', '1');
      window.speakAs = () => new Promise((ok) => setTimeout(ok, 300)); window.speak = () => Promise.resolve(); location.hash = '#/chinadori'; route(); await wait(300);
      const out = {}, last = (job) => { state.work.res['2026-11-10'] = { place: job, done: 9, score: Object.fromEntries(Array.from({ length: 9 }, (_, k) => [k, 0])) }; saveState(); };
      const look = (job) => [Boolean(document.querySelector('.wk-' + job)), (document.querySelector(`.wk-${job} .wk-n`) || {}).textContent || null, !document.querySelector(`.wk-${job} .wk-cust.bye`)];
      last('counter'); WORK.start(yard(), 'counter'); for (let i = 0; i < 60 && !document.querySelector('.wk-counter .wk-cust.on'); i++) await wait(100); await serve();
      for (let i = 0; i < 100 && WORK.today().yen === undefined; i++) await wait(20);
      await wait(200); CLASS.close(); WORK.start(yard(), 'counter'); await wait(4500);   // the old one's goodbye, still being said, ran out meanwhile
      out.counter = look('counter'); CLASS.close(); document.querySelectorAll('.wk-result').forEach((e) => e.remove());
      earlier('till'); last('till'); WORK.start(yard(), 'till'); await ready(); await pay();
      for (let i = 0; i < 100 && WORK.today().yen === undefined; i++) await wait(20);
      await wait(200); CLASS.close(); WORK.start(yard(), 'till'); await wait(4500);
      out.till = look('till'); CLASS.close(); document.querySelectorAll('.wk-result').forEach((e) => e.remove()); localStorage.removeItem('nq_work_free'); return JSON.stringify(out); })()"""))
    assert r == {'counter': [True, '1／10', True], 'till': [True, '1／10', True]}, r

def test_the_bun_keepers_last_word_is_said_to_its_end(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + BUNS + TALK + """ kana(46); talk(1500, 300); upTo('buns', 9); await make();
      for (let i = 0; i < 3; i++) { await hush(); await tap(true); }
      for (let i = 0; i < 80 && !document.querySelector('.wk-result'); i++) await wait(100);
      return JSON.stringify({ cut: __cut, shut: !document.querySelector('.wk-buns'), paid: state.work.res['2026-11-10'].yen > 0 }); })()"""))
    assert r == {'cut': [], 'shut': True, 'paid': True}, r

# 2026-11-18, the user: the jobs wanted a little music — 中華街の しごと while a street job's card is up, gone with the card
def test_a_street_job_plays_its_music_while_its_card_is_up(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + """ kana(46); earlier('counter'); state.settings.musicVol = 1; window.speak = () => Promise.resolve(); window.speakAs = () => Promise.resolve();
      location.hash = '#/chinadori'; route(); await wait(300); const out = { before: MUSIC.wants() };
      WORK.start(yard(), 'counter'); await wait(300); out.on = [MUSIC.wants(), MUSIC.playing()];
      CLASS.close(); await wait(800); out.shut = [MUSIC.wants(), MUSIC.playing()];
      return JSON.stringify(out); })()"""))
    assert r == {'before': '', 'on': ['chukagai', True], 'shut': ['', False]}, r

# ---- the test site's 無限次數 (2026-11-15, the user): shift after shift, any place, on this device; each kept with its pay ----
def test_the_test_site_can_work_without_end(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ kana(46); stub('buns'); stub('counter', true); state.work.res['2026-01-02'] = { place: 'counter', done: 1, score: { 0: 0 } }; location.hash = '#/chinadori'; route(); await wait(200);
      const shift = (job) => { WORK.start(yard(), job); for (let k = 0; k < 10; k++) __ctx.right(k, 0); __ctx.finish(); document.querySelectorAll('.wk-result').forEach((x) => x.remove()); };
      const out = {}; shift('buns'); out.limited = WORK.can('buns').ok; out.earned = yenEarned();
      out.msg = WORK.tool(); out.again = WORK.can('buns').ok && WORK.can('counter').ok; shift('counter'); shift('buns');
      const res = state.work.res; out.keys = Object.keys(res).filter((k) => k.startsWith('2026-11-10')).sort(); out.paid = yenEarned() > out.earned * 2.5; out.shifts = WORK.shifts();
      out.kept = Object.keys(normalizeState(JSON.parse(JSON.stringify(state))).work.res).filter((k) => k.startsWith('2026-11-10')).length;
      out.off = WORK.tool(); out.limitedAgain = WORK.can('counter').ok;
      return JSON.stringify(out); })()"""))
    assert not r['limited'] and r['again'] and r['paid'] and not r['limitedAgain'], r
    assert r['keys'] == ['2026-11-10', '2026-11-10#2', '2026-11-10#3'] and r['kept'] == 3 and r['shifts'] == 3, r
    assert '無限' in r['msg'] and '一天' in r['off'], r

# 2026-11-20, the user: should the cruise and the jobs share a page? — the cruise's guide licence on the 打工證 page too, its tab up
# once a trip is done (no shift needed), each trip with its grade and pay; the page plain paper
def test_the_licence_page_has_the_cruise_guide_too(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ state.cruise = { done: { t1: '2026-11-08' }, on: null, res: { t1: { first: 18, asks: 20, koto: 38, base: 5000, bonus: 800, yen: 5800, grade: 4, day: '2026-11-08' } } }; saveState();
      location.hash = '#/chinatown'; route(); await wait(300); DIARY.open('town'); await wait(100); const out = { tab: Boolean(document.querySelector('[data-diary="tab-work"]')) };
      document.querySelector('[data-diary="tab-work"]').click(); await wait(100); const t = document.querySelector('.diary');
      out.cards = [...t.querySelectorAll('.wk-card .wk-title')].map((x) => x.textContent); out.rank = t.querySelectorAll('.wk-card .wk-rank')[1].textContent;
      out.row = [...t.querySelectorAll('.wk-card')[1].nextElementSibling.querySelectorAll('tbody td')].map((x) => x.textContent); out.grid = getComputedStyle(t.querySelector('.bk-page')).backgroundImage !== 'none'; DIARY.close(); return JSON.stringify(out); })()"""))
    assert r == {'tab': True, 'cards': ['打工證', '郵輪導覽ガイド證'], 'rank': '見習いガイド', 'row': ['1', '環島一周', 'A', '5,800 円'], 'grid': False}, r

# the review (2026-11-20): the guide's rank by the trips done, as the cruise's own results count them — a trip with no pay kept
# (an old build's, or skipped to on the test site) still counts, its grade and pay a dash
def test_the_guide_card_counts_every_trip_done(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ state.cruise = { done: { t1: '2026-11-01', t2: '2026-11-02' }, on: null, res: { t2: { first: 20, asks: 20, koto: 40, base: 5000, bonus: 1000, yen: 6000, grade: 5, day: '2026-11-02' } } }; saveState();
      location.hash = '#/chinatown'; route(); await wait(300); DIARY.open('work'); await wait(100); const t = document.querySelector('.diary');
      const out = { next: t.querySelectorAll('.wk-card')[1].textContent.includes('再帶 1 趟'), rank: t.querySelectorAll('.wk-card .wk-rank')[1].textContent, rows: [...t.querySelectorAll('.wk-card')[1].nextElementSibling.querySelectorAll('tbody tr')].map((x) => [...x.children].map((c) => c.textContent).join('|')) }; DIARY.close(); return JSON.stringify(out); })()"""))
    assert r['next'] and r['rank'] == '見習いガイド' and len(r['rows']) == 2 and r['rows'][0].endswith('|—|—') and r['rows'][1].endswith('|S|6,000 円'), r

# the review (2026-11-20): a replay by the speaker at the counter is not the hero's time — the clock waits while it is said
def test_a_replay_at_the_counter_holds_the_clock(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + HELP + COUNTER + """ kana(46); earlier('counter'); let slow = false; window.speakAs = (w, l) => (slow && l.endsWith('ください。') ? wait(1500) : Promise.resolve());
      location.hash = '#/chinadori'; route(); await wait(300); WORK.start(yard(), 'counter');
      for (let i = 0; i < 30 && !document.querySelector('.wk-cust.on'); i++) await wait(100);
      const bar = () => parseFloat(document.querySelector('.wk-counter .wk-pat').style.getPropertyValue('--p')); await wait(300);
      slow = true; document.querySelector('.wk-counter .wk-ear').click(); const b0 = bar(); await wait(1000); const out = { held: Math.abs(bar() - b0) < 0.03 };
      await wait(1300); out.after = bar() < b0 - 0.08; return JSON.stringify(out); })()"""))
    assert r == {'held': True, 'after': True}, r

# the review (2026-11-20): a cell's new kana is weighed against the cells left, never a twin of one (い and イ); none to be had,
# the cell keeps its kana
def test_a_new_bun_cell_is_never_a_twin_of_another(b):
    r = json.loads(ev(b, """JSON.stringify([JOBS.buns.boardNew(['あ', 'い', 'う', 'え'], ['あ', 'い', 'う', 'え', 'イ'], 'あ'), JOBS.buns.boardNew(['あ', 'い', 'う', 'え'], ['あ', 'い', 'う', 'え', 'ア'], 'あ')])"""))
    assert r == ['あ', 'ア'], r

# ---- the text round (2026-11-26, test.4; the user: 「整面板都是字，字體太小」) ----
# the user's pick 「精簡＋折疊（建議）」: every job's rules card — three steps (①②③, 22 characters at most) under 玩法, then 「詳細規則
# （…）」 shut at first, holding every rule as it was: today's bullets kept here word for word (ruling 8: nothing lost)
HOW_BEFORE = {
  'counter': [
    '客人用日文說要買什麼（用聽的），從櫃台上把那樣東西拿給他。',
    '學過「ふたつ」：有客人會要兩個，就拿兩次。',
    '客人底下那條是耐心：客人說完要什麼，你有 5 秒，拿錯也會少一截；沒了客人就走人，這位算失敗。',
  ],
  'waiter': [
    '有「！」的就是在等你：客人頭上，或要帶位時的空桌子。點它走過去。',
    '聽客人說什麼，從下面三句選你要回的那句。帶位、點菜、端菜、結帳都靠你。',
    '客人頭上那條是耐心，越等越短；沒了客人就走人，店裡少一顆星。客滿時有人進門，先道歉請他等。',
  ],
  'buns': [
    '聽到哪個音，就在假名板上按哪個字；按對了包子就往下包一步。假名板上是你學過的平假名和片假名，發音像、字形像的會放在一起。',
    '按 30 下、包好 5 顆包子。每顆有 15 秒，喇叭旁邊那條就是；時間到還沒包好，這顆就變成醜包子進蒸籠、算失敗，接著包下一顆。全部按對又沒超時，王老闆會很激動。',
  ],
  'bento': [
    '電車停下來，車窗會一扇扇打開，乘客喊「すみません！」。點那扇窗，聽他要什麼、要幾個（先用聽的，按錯兩次字才會出來；喇叭可以再聽）。',
    '從箱子拿東西：點一下拿一個，點手上的放回去；拿好按「どうぞ」交給他。',
    '數東西：一般的東西用「つ」（ひとつ、ふたつ、みっつ），瓶子用「本」（いっぽん、にほん、さんぼん）；「A と B」是兩樣都要。學到形容詞以後，茶分熱的（あたたかい，橘色瓶蓋）和冷的（つめたい，藍色瓶蓋）。',
    '乘客問「〇〇、ありますか。」：箱子裡有就回「はい、あります。」，沒有就回「すみません、ありません。」。',
    '電車不等人：發車鈴響了就只剩 10 秒，車一開走，還沒拿到的乘客算失敗；全部遞完，車會提早開走。',
  ],
  'taxi': [
    '你坐在鈴木的副駕駛座，腿上是鎮上的地圖。前三位乘客會一路告訴你怎麼走：「つぎの 角を 右に 曲がって ください」「二つ目の 角を…」「まっすぐ 行って ください」「あの 〜の 前で 止めて ください」。',
    '左右是照車頭的方向：車子往地圖下面開的時候，「右」是地圖的左邊。到路口前按「左」「まっすぐ」「右」，到了按「止めて」。',
    '後兩位只說要去哪裡（〜まで お願いします），自己在地圖上找到那個地方、選路開過去；繞太遠客人會唸。',
    '每個路口有幾秒可以決定，沒選鈴木就直走；走錯客人會叫停，算一次失誤。到了以後看跳表，說出車資。沒失誤的話，客人有時會說「おつりは いいです」給你小費。',
  ],
  'lost': [
    '來的人會說把東西忘了：有時說了是什麼、忘在哪裡（電車に 財布を 忘れました），有時只說其中一樣。從「何を 忘れましたか」「どこに 忘れましたか」「どんな〜ですか」裡問他還沒說的；問已經說過的算一次失誤。',
    '「どんな〜ですか」問到的是兩個特徵，用「くて」「で」連起來：「黒くて、小さい 財布です」＝黑色的、小的錢包。顏色、大小、新舊、圓的方的都會出現。東西、地點、樣子都知道了，小林才會拿出東西。',
    '小林會從後面拿出四個同種類的東西，只有兩個特徵都對的才是。點它拿起來，按「これですか」交給客人。',
    '錢包和包包可能有兩個長得一樣：小林會說「同じのが 二つ…」，這時要問「中に 何が ありますか」，聽客人說裡面有什麼（中に カードと 写真が あります），點起來看裡面。四個都不是就按「すみません、ありません」。',
    '客人說完特徵才開始算耐心（25 秒），按錯會少一截。',
  ],
  'window': [
    '客人在窗口問一個問題：到哪一站多少錢、下一班往哪裡的車幾點、在幾號月台、快速車停不停某一站，或是要買票（先用聽的，答對或錯兩次才出現字）。',
    '答案都在窗口上面：路線圖上每一站的票價（上面大人、下面小孩，● 是快速車會停的站）、時鐘、發車標。看好了，從下面三句選你要回答的那句。',
    '買票：先在路線圖點客人要去的站，車票印出來，再說價錢：一張就說「…円です」，大人加小孩兩張就說「ぜんぶで …円です」。',
    '答案用假名寫，要自己把板子上的數字念出來：10:25 是「じゅうじ にじゅうごふん」，10 分、40 分是「じゅっぷん、よんじゅっぷん」，4 點「よじ」、7 點「しちじ」、9 點「くじ」、14 點「じゅうよじ」。',
    '客人說完話開始算耐心（20 秒），按錯也會少一截；按喇叭重聽時耐心會暫停。',
  ],
  'till': [
    '客人把要買的東西放上櫃台，每樣都有價格牌。只有一樣就問「これ、いくらですか。」，用字卡依序拼出價格的念法，例如 198円 → ひゃく｜きゅう｜じゅう｜はち｜えん。',
    '兩樣（或同一樣要「ふたつ」）就問「ぜんぶで いくらですか。」：自己加起來，拼出全部的錢，例如 248＋150 → さん｜びゃく｜きゅう｜じゅう｜はち｜えん。',
    '前 4 位買一樣，後 6 位買兩樣，不會更多。按錯一塊算一次失誤，錯兩次下一塊會亮。',
    '客人底下那條是耐心：買一樣 30 秒、兩樣 45 秒，按錯也會少一截；沒了客人就走人，這位算失敗。',
  ],
  'annai': [
    '遊客在窗口外問問題（先用聽的，答對或錯兩次才出現字；喇叭可以再聽）：幾點到幾點、多少錢、可不可以帶狗、小孩能不能玩、哪裡買得到毛巾、晚上看不看得到……',
    '答案都在頭上的「湯の花温泉 ごあんない」看板：六個地方的時間、價錢和規則（狗、小孩能不能進去，哪裡買得到毛巾）。看板每天都會換，要讀看板，背不起來。',
    '從下面三句選你要回答的那句：要跟看板上寫的一樣，說法也要對——「入れます」「買えます」「借りられます」「できます」「見られます」這些「可以…」的說法。',
    '看板上是 24 小時制：21:00 要說「夜九時（よる くじ）」，17:00 是「夕方五時」，10:00 是「午前十時」。',
    '遊客說完話開始算耐心（25 秒），按錯也會少一截；按喇叭重聽時耐心會暫停。',
  ],
  'nakai': [
    '跟女將千代一起準備三間客房：桜の間、菊の間、松の間。每間一開始，千代會先問房間現在的樣子（「お茶は 用意して ありますか」「電気は ついて いますか」）：看圖，從下面選你要回的那句。',
    '接著她會交代客人來之前要先做好的事（先用聽的，按喇叭可以再聽一次；做對或錯兩次才出現字）：「エアコンを つけて おいて ください」就點冷氣，「お布団を 二組 敷いて おいて ください」就在兩個地方鋪棉被。點錯東西算一次失誤，那樣東西會回到原樣。',
    '上面「お客様 到着まで」是客人到達前的倒數，千代說話、按喇叭重聽時會暫停；時間到了還沒做好的事算失敗。最後 10 秒會變紅。',
    '客人進房會說一句話（「あれ、窓が 開いて いますね」），選你要回的那句：事先做好的是「開けて おきました」——開く、つく這種東西自己變化的自動詞不能加「ておく」。',
    '睡在要鋪棉被的地方的貓，點牠就會走開，不算失誤。',
  ],
  'miyage': [
    '客人在櫃台前說要買什麼（先用聽的，按喇叭可以再聽一次；拿對、錯兩次或客人走了才出現字）：要送誰、送幾個人、收到過什麼、手上有多少錢……',
    '點背後貨架上的東西放上托盤（每樣一個；點托盤上的、或再點一次架上的，就放回去），放好按「どうぞ」交給客人。饅頭有 6 個裝和 12 個裝，看客人說幾個人。',
    '有的客人還會拜託你（「包んで もらえますか」）、兩手拿滿了，或是要送給長輩（さしあげる）：從下面選你要回的那句——看清楚是誰為誰做的（あげる・くれる・もらう）。',
    '拿不定主意的客人，可以請他試吃櫃台上的饅頭：「よかったら、食べて みて ください」。一位客人有兩步的話，兩步的失誤算在同一件裡。',
    '客人說完話開始算耐心（30 秒，回話 20 秒），拿錯、回錯會少一截；按喇叭重聽時耐心會暫停。',
  ],
  'front': [
    '客人走到櫃台說話（先用聽的，按喇叭可以再聽一次；答對、錯兩次或客人走了才出現字）：入住、行李、晚餐時間、要東西、問地方、問台帳上的事；早上的班還有退房。',
    '從下面選你要回的那句。先想「這是誰的動作」：客人的動作用尊敬語（なさる、いらっしゃる、お〜に なる），我們（旅館這一方）的動作用謙讓語（お〜する、おる、伺う）；東西、地方要說「ございます」——不能用「いらっしゃる」「おる」。',
    '入住：先打招呼，再在左邊的「予約台帳」找到客人的名字（名字上面有念法），看他住哪一間，點右邊那間的鑰匙。',
    '台帳上還有人數、晚餐時間和備註（お誕生日、えびが だめ……）：客人問的事，答案常常就在台帳上。',
    '佐藤先生站在你旁邊：選錯了，他會提醒你那是誰的動作。客人說完話開始算耐心（25 秒），選錯也會少一截；按喇叭重聽時耐心會暫停。退房只有早上的班（7–11 點）才有，下午的班（14–22 點）入住比較多。',
  ],
}
# every job open at once: the test site's switches (any place again, 駅前 and 湯の花 without their step and units, 收銀 without its numbers),
# a learner past 入門, 15:00 on a weekday (every keeper at their place)
ALL12 = """['nq_work_free', 'nq_work_eki', 'nq_work_onsen', 'nq_work_nums'].forEach((k) => localStorage.setItem(k, '1'));
  state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.currentUnit = 'm1'; TOWNEV.clock = { h: 15, day: new Date(2026, 10, 10) }; saveState();
  const JOBS12 = Object.keys(WORK.PLACES);"""

def test_every_rules_card_has_three_steps_and_its_rules_folded(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + ALL12 + """ location.hash = '#/chinadori'; route(); await wait(300); const out = {};
      for (const job of JOBS12) { const shown = WORK.intro(yard(), job); await wait(30); const c = document.querySelector('.wk-rules'), f = c && c.querySelector('details.wk-fold');
        out[job] = !c ? { shown } : { steps: [...c.querySelectorAll('.wk-steps li')].map((li) => li.textContent.slice(1)), nums: [...c.querySelectorAll('.wk-steps .wk-sn')].map((x) => x.textContent).join(''),
          head: c.querySelector('h4').textContent, sum: f ? f.querySelector('summary').textContent : '', open: f ? f.open : null, how: f ? [...f.querySelectorAll('.wk-how li')].map((li) => li.textContent) : [],
          kept: ['.wk-rhead .kr-face', '.wk-uses span', '.wk-pay', '.wk-ask', '[data-rules="yes"]', '[data-rules="no"]'].filter((q) => !c.querySelector(q)) };
        CLASS.close(); }
      return JSON.stringify(out); })()"""))
    assert sorted(r) == sorted(HOW_BEFORE), r
    for job, x in r.items():
        assert len(x.get('steps', [])) == 3 and all(0 < len(s) <= 22 for s in x['steps']) and x['nums'] == '①②③' and x['head'] == '玩法', (job, x)
        assert x['open'] is False and re.fullmatch(r'詳細規則（[^（）]+…）', x['sum']), (job, x)   # shut at first, naming what is in it
        assert x['how'] == HOW_BEFORE[job] and x['kept'] == [], (job, x)   # every rule as it was; the face, 需要的能力, the pay, はたらきますか？ はい／いいえ kept
    assert r['nakai']['steps'][2] == '客人進房時，選你要回的那句' and r['window']['steps'][2] == '從下面選你要回答的那句', r   # fix round: not 「回進房」; the 快速 question has two replies

# on a phone: shut, the whole card in sight at 390×664 with nothing to scroll, はい／いいえ in it; open at 375×553 (test.5, 2026-11-27 — the user:
# 「SE 上有 3 張打工說明卡要捲一下才看得到はい／いいえ」), はい／いいえ in sight at the card's foot with no scroll at all (a tap there lands on
# them), what is above them scrolling inside the card (wk-rbody: nearly all run past the screen open), the card itself never
def test_the_rules_cards_fit_a_phone(b):
    probe = "(async () => { " + BEGIN + ALL12 + """ location.hash = '#/chinadori'; route(); await wait(300); const out = {}, open = %s;
      const hit = (el) => { const q = el.getBoundingClientRect(), x = (q.left + q.right) / 2, y = (q.top + q.bottom) / 2; return q.top >= 0 && q.bottom <= innerHeight && document.elementFromPoint(x, y) === el; };
      for (const job of JOBS12) { WORK.intro(yard(), job); await wait(30); const card = document.querySelector('.wk-rules .cls-card'), f = card.querySelector('details.wk-fold'), body = card.querySelector('.wk-rbody');
        if (open) { f.querySelector('summary').click(); await wait(30); }
        const c = card.getBoundingClientRect();
        out[job] = { fold: f.open, inside: card.scrollHeight <= card.clientHeight + 1, body: body.scrollHeight > body.clientHeight + 1, onScreen: c.top >= 0 && c.bottom <= innerHeight, yes: hit(card.querySelector('[data-rules="yes"]')), no: hit(card.querySelector('[data-rules="no"]')),
          read: getComputedStyle(card.querySelector('.wk-steps li')).fontSize, how: getComputedStyle(card.querySelector('.wk-how li')).fontSize };
        CLASS.close(); }
      return JSON.stringify(out); })()"""
    shut = json.loads(b.run([("metrics", (390, 664)), ("nav", URL), ("wait", READY), ("eval", probe % 'false')])[-1])
    for job, x in shut.items():
        assert x == {'fold': False, 'inside': True, 'body': False, 'onScreen': True, 'yes': True, 'no': True, 'read': '16px', 'how': '16px'}, (job, x)
    opened = json.loads(b.run([("metrics", (375, 553)), ("nav", URL), ("wait", READY), ("eval", probe % 'true')])[-1])
    for job, x in opened.items():
        assert x['fold'] and x['onScreen'] and x['inside'] and x['yes'] and x['no'], (job, x)   # the card on the screen and never scrolled, はい／いいえ in sight
    assert sum(x['body'] for x in opened.values()) >= 10, opened   # (open, nearly all run past the screen: it is the body above the ask that scrolls)

# the user's pick 「每份一句＋規則折起來（建議）」: each area's 求人看板 says each job in one line (25 characters at most); under the jobs only
# the 打工證's line, the scoring (RULE), the area's hours and how to ask folded shut in 「規則」 (today's line and 「今天還沒打工」 as they were)
RULE_TEXT = '每份工作算最好的一次：S 5・A 4・B 3・C 2・D 1 點；每 10 點升一級，之後的薪水 +2%。'
def test_each_board_says_a_job_in_a_line_and_folds_its_rules(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + ALL12 + """ location.hash = '#/chinadori'; route(); await wait(300); const out = {};
      for (const area of ['chinatown', 'ekimae', 'onsen']) { WORK.board(area); await wait(30); const c = document.querySelector('.wk-board'), f = c.querySelector('details.wk-nfold');
        out[area] = { jobs: [...c.querySelectorAll('.wk-job')].map((x) => x.dataset.job), does: [...c.querySelectorAll('.wk-does')].map((x) => x.textContent), notes: [...c.querySelectorAll('.wk-note')].map((x) => x.textContent),
          today: (c.querySelector('.wk-today') || {}).textContent, sum: f && f.querySelector('summary').textContent, open: f && f.open, lines: f ? [...f.querySelectorAll('p')].map((p) => p.textContent) : [], hours: WORK.AREAS[area].hours,
          size: getComputedStyle(c.querySelector('.wk-does')).fontSize };
        CLASS.close(); }
      return JSON.stringify(out); })()"""))
    for area, x in r.items():
        assert len(x['does']) == len(x['jobs']) == 4 and all(10 < len(d) <= 25 for d in x['does']), (area, x)
        assert x['notes'] == ['打工證：新人・經驗 0（再 10 點升「一人前」）'] and x['today'] == '今天還沒打工。一天只能選一個地方打一班。', (area, x)
        assert x['sum'] == '規則' and x['open'] is False and x['lines'] == [RULE_TEXT, x['hours'], '點老闆，選要來打工的那句回話。'], (area, x)
    assert r['onsen']['does'][0] == '看頭上的看板，回答遊客的問題', r   # the user's own example

# the 打工證 page (町の手帳) folds its foot the same way: in sight the shifts done and the raise; the one-a-day rule and every area's hours
# in 「規則」, shut; the card over it keeps its RULE line
def test_the_licence_page_folds_its_rules(b):
    r = json.loads(ev(b, "(async () => { " + BEGIN + """ [['buns', 'S'], ['counter', 'S'], ['till', 'A'], ['waiter', 'B']].forEach(([job, g], i) => { state.work.res['2026-11-0' + (i + 1)] = { place: job, done: 10, score: {}, yen: 1, grade: g }; }); saveState();
      location.hash = '#/chinatown'; route(); await wait(300); DIARY.open('work'); await wait(150); const p = document.querySelector('.wk-book'), f = p.querySelector('details.wk-nfold');
      const out = { notes: [...p.querySelectorAll(':scope > .wk-note')].map((x) => x.textContent), sum: f.querySelector('summary').textContent, open: f.open, lines: [...f.querySelectorAll('p')].map((x) => x.textContent),
        want: Object.values(WORK.AREAS).map((A) => `${A.name}：${A.hours}`), lic: p.querySelector('.wk-lic small').textContent, last: p.lastElementChild === f };
      DIARY.close(); return JSON.stringify(out); })()"""))
    assert r['notes'] == ['總共打過 4 班・打工證加給 +2%'] and r['sum'] == '規則' and r['open'] is False and r['last'], r   # 17 經驗: 一人前, one step up
    assert r['lines'] == ['一天只能在一個地方打一班。'] + r['want'] and len(r['want']) == 3, r
    assert r['lic'] == RULE_TEXT, r   # the card's own rule line as it was

# test.4's fix round (review Minor 7): by night the rules card is the night's navy — ①②③, the headings, 「今天做到…」, the pay line and the
# notes (the place's name, 要開始打工嗎？) read 4.5:1 or more against it; by day their colours as before
def test_the_rules_card_reads_by_night(b):
    js = "(async () => { " + BEGIN + ALL12 + """ location.hash = '#/chinadori'; route(); await wait(300); const out = {};
      const lum = (c) => { const v = c.match(/\\d+(\\.\\d+)?/g).slice(0, 3).map(Number).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
      const ratio = (p, q) => { const x = lum(p), y = lum(q); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
      const parts = { steps: '.wk-sn', heads: 'h4', back: '.wk-back', pay: '.wk-pay', place: '.wk-rhead p span', ask: '.wk-ask span' };
      for (const theme of ['night', 'day']) { state.settings.theme = theme; applyTheme(); state.work.res[dateStr(TOWNEV.today())] = { place: 'front', done: 3, score: { 0: 0, 1: 0, 2: 0 } };
        WORK.intro(yard(), 'front'); await wait(30); const card = document.querySelector('.wk-rules .cls-card'), bg = getComputedStyle(card).backgroundColor;
        out[theme] = { mode: document.documentElement.dataset.theme, bg, parts: Object.fromEntries(Object.entries(parts).map(([k, q]) => { const c = getComputedStyle(card.querySelector(q)).color; return [k, [c, Math.round(ratio(c, bg) * 100) / 100]]; })) };
        CLASS.close(); delete state.work.res[dateStr(TOWNEV.today())]; }
      return JSON.stringify(out); })()"""
    r = json.loads(ev(b, js))
    assert r['night']['mode'] == 'dark' and all(v[1] >= 4.5 for v in r['night']['parts'].values()), r
    day = {k: v[0] for k, v in r['day']['parts'].items()}
    assert r['day']['mode'] == 'light' and day == {'steps': 'rgb(168, 36, 28)', 'heads': 'rgb(168, 36, 28)', 'back': 'rgb(168, 36, 28)', 'pay': 'rgb(106, 90, 78)', 'place': 'rgb(138, 122, 110)', 'ask': 'rgb(138, 122, 110)'}, r

# the final fix of test.4 (2026-11-26; the user: 「新的打工回答會跑版，版面會因為回覆導致版面向上擠壓」): at 張's till a piece tapped moves
# nothing — as the window's, the lost and found's and the taxi's (test_ekimae's moves_at: the jobs' dice seeded, every painted frame from
# the ask till they go at 390×664 and 375×553, nothing moved more than 1 px, the card's scroll unchanged) — round 2: every tile too, never
# stretched nor shifted, the spelled row's foot where it is (the sum on one line, its letters fitted; a sum too long even so grows up into
# the room held over it); on a later shift and on the job's first — on that, at 390×664, the 中文 under the hero's いらっしゃいませ in
# sight from the ask (fd02662 held a second line for the sum over the tiles: 歡迎光臨！ under the fold). The 4th to the 6th: one thing,
# then two summed (a wrong piece, two for the 5th — the next piece lit — then the sum)
def test_a_reply_moves_nothing_at_the_till(b):
    from test_ekimae import moves_at
    setup = BEGIN + HELP + COUNTER + TILL + """ kana(46); vocab('ふたつ'); vocab('いくら'); nums(); earlier('till'); JOBS.pat.scale = 30; LATERSHIFT
      location.hash = '#/chinadori'; route(); await wait(300); state.work.res[dateStr(TOWNEV.today())] = { place: 'till', done: 3, score: { 0: 0, 1: 0, 2: 0 } }; saveState(); SEED; WORK.start(yard(), 'till');"""
    play = """ const t0 = JOBS.till.now(), all = () => [...document.querySelectorAll('.wk-till .wk-tile')];
      for (let m = 0; m < (i % 2 ? 2 : 1); m++) { const x = all().find((y) => !t0.parts.includes(y.dataset.p) && !y.disabled); if (x) { x.click(); await wait(1500); } }
      for (const p of t0.parts) { const x = all().find((y) => y.dataset.p === p && !y.disabled); if (x) x.click(); await wait(450); }
      await until(() => JOBS.till.now() !== t0, 15000);"""
    bad = []
    for later in (True, False):   # earlier('till') leaves no shift paid: the first shift (the hero's 中文 under his lines); a later one has one
        bad += [('later' if later else 'first',) + x for x in moves_at(b, URL, READY, setup.replace('LATERSHIFT', "state.work.res['2026-10-04'] = { place: 'till', done: 10, score: {}, yen: 1, grade: 'S' };" if later else ''),
                '.wk-till', "(JOBS.till.now() || null)", "Boolean(JOBS.till.now()) && Boolean(document.querySelector('.wk-till .wk-tile:not(:disabled)'))",
                "JOBS.till.now() ? JOBS.till.now().kind + ':' + document.querySelectorAll('.wk-till .wk-spell b').length : '-'", play, 3, track=('.wk-tile',), foot=('.wk-spell',),
                inview='' if later else '.wk-me span')]
    assert bad == [], bad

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
