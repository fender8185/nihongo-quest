"""test build (2026-11-13): 円 spent (YEN) — a thing with a menu (PLACE_USE buy → TOWN.MENU) opens it in Japanese, the prices
read out above them; bought, the 円 go (state.purse.spent, this device's sum), the hero orders it in Japanese and the keeper says the
price (a machine just takes the coins), then he has it (sat down to it in the 食堂, a can down the chute, into the bath); the first
of each is stamped into 美食手帳 (a tab of 町の手帳). No 円 yet: the menu says how to come by some."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8818
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def ev(b, js):
    return b.run([("nav", URL), ("wait", READY), ("eval", js)], timeout=90)[-1]

# a main-course account at 12 noon (the 食堂 and the bakery open), a trip done for 5,000 円 (or none: yen = 0); motion reduced
def fresh(yen):
    return f"""state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm2';
  state.met = {{ koharu: 1, mugi: 1 }}; state.town = {{ done: {{}}, seen: {{}}, stops: {{ station: 1, sento: 1, shrine: 1, castle: 1 }}, talks: {{}} }}; TOWN.EVENTS = [];
  state.cruise = {{ done: {{}}, on: null, res: {yen and "{ t1: { first: 20, asks: 20, koto: 40, yen: " + str(yen) + ", grade: 0, day: '2026-11-10' } }" or "{}"} }}; state.purse = {{ spent: {{}}, book: {{}} }}; saveState(); DAILY_CACHE = null;
  const mm = window.matchMedia; window.matchMedia = (q) => (/reduced-motion/.test(q) ? {{ matches: true }} : mm.call(window, q));
  const wait = (ms) => new Promise(q => setTimeout(q, ms)), y = () => document.querySelector('#view .yard');
  const go = async (place) => {{ TOWNEV.clock = {{ h: 12, day: new Date(2026, 10, 10) }}; location.hash = '#/' + place; document.getElementById('view').innerHTML = ''; route(); await wait(300); }};
  const use = (id) => {{ y().querySelector(`.use-btn[data-use="${{id}}"]`).click(); }};
  const menu = () => [...document.querySelectorAll('button.mc-item')].map((b) => [b.dataset.item, b.disabled]);
  const learn = (...ws) => {{ const t = todayStr(); REG.vocab.filter((v) => ws.includes(jaPlain(v.w))).forEach((v) => {{ state.srs[v.key] = {{ b: 3, due: addDays(t, 9), n: 4, ok: 4, ng: 0, s: 9, d: 5, last: addDays(t, -2), intro: addDays(t, -20), lrn: addDays(t, -2) }}; }}); saveState(); }};
  learn('お茶', 'コーラ', 'コーヒー', 'ジュース', '水', 'カレー', 'うどん', '牛丼', '魚', '鶏肉', 'おにぎり', '味噌汁', 'お風呂', '牛乳', 'パン');   // ラーメン not (からあげ定食: 鶏肉)
  const talk = async () => {{ const said = []; while (document.querySelector('.talk-card')) {{ said.push(document.querySelector('.talk-ja').textContent.trim()); document.querySelector('.talk').click(); await wait(40); }} return said; }};"""

def test_no_yen_yet_the_menu_shows_but_says_how_to_come_by_some(b):
    r = json.loads(ev(b, "(async () => { " + fresh(0) + """ await go('street'); use('vend'); await wait(100);
      return JSON.stringify({ items: menu(), none: !!document.querySelector('.mc-none'), spent: yenSpent() }); })()"""))
    assert [i[0] for i in r['items']] == ['cola', 'coffee', 'juice', 'water'] and all(d for _, d in r['items']), r   # all there, none to be had
    assert r['none'] and r['spent'] == 0, r

def test_a_can_from_the_machine_costs_its_price_and_goes_into_the_book(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('street'); use('vend'); await wait(100);
      const price = document.querySelector('.mc-item[data-item="cola"] .mc-price').textContent, zh0 = document.querySelector('.menu-card').classList.contains('zh');
      document.querySelector('[data-act="yen-zh"]').click(); const zh1 = document.querySelector('.menu-card').classList.contains('zh');
      document.querySelector('.mc-item[data-item="cola"]').click(); await wait(300);
      return JSON.stringify({ price, zh0, zh1, talk: !!document.querySelector('.talk-card'), modal: !!document.querySelector('.mc-item'), bal: yenBalance(), book: Object.keys(state.purse.book) }); })()"""))
    assert r['price'] == 'ひゃくよんじゅうえん140円' and not r['zh0'] and r['zh1'], r   # the price read out above it; the Chinese on a tap
    assert not r['talk'] and not r['modal'] and r['bal'] == 4860 and r['book'] == ['cola'], r   # a machine: no talk

def test_at_the_shokudo_he_orders_in_japanese_tome_says_the_price_and_he_sits_down_to_it(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('shokudo'); use('menu'); await wait(100);
      document.querySelector('.mc-item[data-item="curry"]').click(); await wait(100);
      const who = document.querySelector('.talk-name').firstChild.textContent, said = await talk(); await wait(300);
      await wait(1700); const es = document.querySelector('.eat-scene'), look = [], first = es.querySelector('.es-face').dataset.mood;
      while (es.querySelector('.es-face').dataset.mood === 'drool') { look.push(es.querySelector('.es-say').textContent); es.querySelector('.es-ok').click(); await wait(60); }   // how good it looks, then いただきます
      const screen = es && { mood: es.querySelector('.es-face').dataset.mood, name: es.querySelector('.es-name').textContent, done: es.classList.contains('done'), taken: es.querySelector('.es-face').dataset.taken, bg: es.querySelector('.es-face').dataset.bg, scene: !!es.querySelector('.es-stage .es-bust svg') && !es.querySelector('.es-stage .arm'), ok: !es.querySelector('.es-ok').hidden, left: !!es.querySelector('.es-left') };
      const rave = []; while (document.querySelector('.eat-scene')) { rave.push(document.querySelector('.es-say').textContent); document.querySelector('.es-ok').click(); await wait(60); } await wait(400);
      return JSON.stringify({ who, said, bal: yenBalance(), sat: !!yh.use, book: state.purse.book.curry || '', screen, rave, first, look, looks: TOWN.MENU.shokudo.items[0][4].look.map((l) => l[0].replace(/\{([^|}]+)\|[^}]+\}/g, '$1')), says: TOWN.MENU.shokudo.items[0][4].say.map((l) => l[0].replace(/\{([^|}]+)\|[^}]+\}/g, '$1')), gone: !document.querySelector('.eat-scene'), stamp: !!document.querySelector('.yen-stamp'), today: state.purse.today }); })()"""))
    assert r['said'] == ['カレーを ください。', 'はいよ！ 500円ごひゃくえんね。'], r
    assert r['bal'] == 4500 and r['sat'] and r['book'], r
    assert r['screen'] == {'name': 'カレー', 'done': True, 'taken': '3', 'bg': 'shokudo', 'scene': True, 'ok': True, 'left': False, 'mood': 'bliss'}, r   # had on a screen of its own: across the table, three spoonfuls till gone (no arms)
    assert r['first'] == 'drool' and [x.replace(' ', '') for x in r['look']] == [x.replace(' ', '') for x in r['looks']], r   # star-eyed, how good it looks first
    assert [x.replace(' ', '') for x in r['rave']] == [x.replace(' ', '') for x in r['says']], r   # then he goes on about it, a line a tap
    assert r['gone'] and r['stamp'] and r['today']['f'] == 1 and r['today']['d'] == 0, r   # the first カレー: stamped

def test_every_food_and_drink_is_had_its_own_way_through_a_whole_meal(b):
    # 2026-11-14, the user: the 「七種吃法」 preview for every one — a spoon, chopsticks, a fork, a pick, a skewer, bitten, a straw, tipped up, a cup
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """
      const items = Object.values(TOWN.MENU).flatMap((mu) => mu.items).filter((it) => /^[fd]$/.test((it[4] || {}).k)), bad = [], ways = {};
      const host = document.createElement('div'); host.className = 'es-face'; host.innerHTML = '<svg class="es-stage" viewBox="0 0 360 420"></svg>'; document.body.appendChild(host);
      for (const it of items) {
        const svg = host.querySelector('svg'), sc = EATSCENE.mount(svg, it, YEN.pic(it), true), w = EATSCENE.way(it); (ways[w] = ways[w] || []).push(it[0]);
        const moods = new Set(), takens = [];
        for (let ms = 0; ms <= EATSCENE.MEAL + 800; ms += 100) { sc.at(ms); moods.add(host.dataset.mood); takens.push(+host.dataset.taken); if (/NaN|undefined/.test(svg.innerHTML)) { bad.push(it[0] + '@' + ms); break; } }
        if (takens[takens.length - 1] !== EATSCENE.N || takens.some((t, i) => i && t < takens[i - 1])) bad.push(it[0] + ':taken');
        if (!moods.has('bliss') || !moods.has('drool')) bad.push(it[0] + ':moods');
        sc.stop();
      }
      host.remove(); const where = Object.fromEntries(Object.keys(TOWN.MENU).map((m) => [m, YEN.where(m)]));
      return JSON.stringify({ n: items.length, bad, ways, where, bgs: EATSCENE.BG }); })()"""))
    assert r['n'] == 67 and not r['bad'], r   # 41, 稲荷山の茶屋's three, 中華街's seven (2026-11-14: 福明's four, 龍鳳飯店's three), the station's five (2026-11-22), みなと寿司's four and the 朝市's 焼きホタテ (2026-11-23), 湯の花温泉's 温泉まんじゅう and 温泉たまご (2026-11-23), そば処しらさぎ's four (2026-12-01)
    wh = r['where']   # each where it is had: its own backdrop (2026-11-14, the user)
    assert (wh['shokudo'], wh['izakaya'], wh['cafe'], wh['milk'], wh['vend'], wh['bakery']) == ('shokudo', 'izakaya', 'cafe', 'sento', 'street', 'bakery'), wh
    assert all(wh[m] == 'fair' for m in ('yakisoba', 'takoyaki', 'wataame', 'ringoame', 'chocobanana')) and wh['chaya'] == 'chaya' and set(wh.values()) <= set(r['bgs']), wh
    assert wh['sushi'] == 'sushi' and wh['ichiba'] == 'ichiba', wh   # at みなと寿司's counter; at the 朝市, the harbour behind (2026-11-23)
    assert wh['yunohanado'] == 'yudori' and wh['tamago'] == 'yubatake', wh   # before ゆのはな堂 on 湯けむり通り; by the 湯畑's steam (2026-11-23)
    assert wh['soba'] == 'soba', wh   # at 源三's counter in そば処しらさぎ (2026-12-01)
    w = r['ways']
    assert set(w) == {'spoon', 'chop', 'fork', 'pick', 'kushi', 'bite', 'straw', 'tip', 'cup'}, w
    assert {'curry', 'kakigori', 'jagabata'} <= set(w['spoon']) and {'ramen', 'udon', 'gyudon', 'sakana', 'yakisoba', 'inari', 'kitsune'} <= set(w['chop']), w
    assert w['fork'] == ['cake'] and w['pick'] == ['takoyaki'] and set(w['straw']) == {'soda', 'juice', 'tapioca'}, w   # 中華街 (2026-11-14): 珍珠奶茶 through its straw
    assert {'cola', 'coffee', 'water', 'ramune', 'milk', 'oolong'} <= set(w['tip']) and set(w['cup']) == {'kohi', 'ocha', 'miso', 'amazake', 'jasmine', 'agari'}, w
    assert {'gyoza', 'shoronpo', 'chukasoba'} <= set(w['chop']) and {'butaman', 'gomadango'} <= set(w['bite']) and wh['butaman'] == wh['ryuho'] == 'chinatown', w
    assert {'nigiri', 'tekka', 'tamagozushi', 'hotate'} <= set(w['chop']), w   # みなと寿司 by chopsticks, the scallop off its shell (2026-11-23)
    assert 'onsenmanju' in w['bite'] and 'onsentamago' in w['spoon'], w   # the まんじゅう bitten, the egg out of its cup by spoon (2026-11-23)
    assert {'zaru', 'kake', 'tensoba', 'kitsune2'} <= set(w['chop']), w   # そば処しらさぎ's by chopsticks (2026-12-01)
    assert set(w['kushi']) == {'yakitori', 'gyukushi', 'ichigoame', 'budouame'} and {'melonpan', 'onigiri', 'ringoame', 'suika', 'wataame'} <= set(w['bite']), w

# a backdrop's night glow keeps its own strength (2026-11-24, fix round 1): NIGHT is an inline style (opacity by the hour), and an
# opacity attribute on the same element lost to it — by night the glow covered its part of the scene at full strength (the street's
# machine since 1.17.0, 桜の間's shoji): every one of them a group round its glow, no element with both
def test_night_glows_keep_their_own_opacity(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """
      const it = TOWN.MENU.vend.items[0], host = document.createElement('div'); host.className = 'es-face'; host.innerHTML = '<svg class="es-stage" viewBox="0 0 360 420"></svg>'; document.body.appendChild(host);
      const bad = []; EATSCENE.BG.forEach((k) => { const svg = host.querySelector('svg'), sc = EATSCENE.mount(svg, it, YEN.pic(it), true, k);
        svg.querySelectorAll('[style][opacity]').forEach((e) => { if (/opacity/.test(e.getAttribute('style'))) bad.push(k + ':' + e.tagName); }); sc.stop(); });
      host.remove(); return JSON.stringify({ bad, n: EATSCENE.BG.length }); })()"""))
    assert r['bad'] == [] and r['n'] >= 15, r

def test_the_tea_house_at_the_oku_sells_inari_kitsune_udon_and_amazake_by_day(b):
    # 2026-11-14: 稲荷山の茶屋 at the top of the 千本鳥居, 9–17; had before the hills under its red parasol
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ state.town.stops = { shrine: 1 }; saveState(); await go('oku');
      const btn = !!y().querySelector('.use-btn[data-use="chaya"]'); use('chaya'); await wait(100); const items = menu();
      document.querySelector('.mc-item[data-item="inari"]').click(); await wait(100); const said = await talk(); await wait(1700);
      const es = document.querySelector('.eat-scene'), bg = es && es.querySelector('.es-face').dataset.bg; while (document.querySelector('.eat-scene')) { document.querySelector('.es-ok').click(); await wait(40); }
      TOWNEV.clock = { h: 20, day: new Date(2026, 10, 10) }; location.hash = '#/oku'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      return JSON.stringify({ btn, items, said, bg, bal: yenBalance(), night: !!y().querySelector('.use-btn[data-use="chaya"]') }); })()"""))
    assert r['btn'] and [i for i, _ in r['items']] == ['inari', 'kitsune', 'amazake'] and not any(d for _, d in r['items']), r
    assert r['said'][0].startswith('いなり') and r['said'][1].startswith('はい、300円') and r['bg'] == 'chaya' and r['bal'] == 4700, r
    assert not r['night'], r   # shut by night

def test_short_of_yen_a_thing_cannot_be_had_and_the_bath_takes_its_fee(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ state.purse.spent = { other: 4600 }; saveState(); await go('shokudo'); use('menu'); await wait(100);
      const can = menu().filter(([, d]) => !d).map(([i]) => i); closeModal(); state.purse.spent = {}; saveState();
      await go('sento'); use('bath'); await wait(100); document.querySelector('.mc-item[data-item="bath"]').click(); await wait(100);
      const said = await talk(); await wait(200);
      return JSON.stringify({ can, said, bal: yenBalance(), out: y().querySelector('.yhero').classList.contains('out') }); })()"""))
    assert r['can'] == ['onigiri', 'miso', 'ocha'], r   # 400 円 left: only those
    assert r['said'] == ['大人おとな 一人ひとり、おねがいします。', '480円よんひゃくはちじゅうえんです。ごゆっくり どうぞ。'] and r['bal'] == 4520 and r['out'], r   # the fee paid, into the bath

def test_a_thing_is_on_the_menu_once_its_word_is_learned(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('shokudo'); use('menu'); await wait(100);
      const lock = [...document.querySelectorAll('.mc-item.locked')].map((x) => x.querySelector('.mc-lock').textContent), sold = menu().map(([i]) => i);
      return JSON.stringify({ lock, sold }); })()"""))
    assert r['lock'] == ['學會「ラーメン」這個字，就能點'] and 'ramen' not in r['sold'] and 'curry' in r['sold'], r   # ラーメン not learned yet

def test_two_foods_and_a_drink_a_day_then_he_is_full(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('shokudo');
      const buy = async (id) => { use('menu'); await wait(100); document.querySelector(`.mc-item[data-item="${id}"]`).click(); await wait(100); const said = await talk(); await wait(1700); while (document.querySelector('.eat-scene')) { document.querySelector('.es-ok').click(); await wait(40); } return said; };
      await buy('onigiri'); await buy('miso'); const bal = yenBalance();
      use('menu'); await wait(100); const banner = !!document.querySelector('.mc-today'), full = document.querySelector('.mc-item[data-item="curry"]').classList.contains('full');
      document.querySelector('.mc-item[data-item="curry"]').click(); await wait(100); const said = await talk(), after = yenBalance();
      await go('street'); use('vend'); await wait(100); document.querySelector('.mc-item[data-item="cola"]').click(); await wait(1700); const es = document.querySelector('.eat-scene'); const drink = es && es.classList.contains('drink'); while (document.querySelector('.eat-scene')) { document.querySelector('.es-ok').click(); await wait(40); }
      use('vend'); await wait(100); document.querySelector('.mc-item[data-item="water"]').click(); await wait(100); const said2 = await talk();
      return JSON.stringify({ bal, banner, full, said, after, drink, said2, end: yenBalance(), today: state.purse.today }); })()"""))
    assert r['bal'] == 5000 - 150 - 100 and not r['banner'] and r['full'], r   # how many more today not shown (the user), the rest marked 吃不下了
    assert r['said'] == ['まだ おなかが いっぱいです。', 'また あした どうぞ！'] and r['after'] == r['bal'], r   # full: nothing paid
    assert r['drink'] and r['said2'] == ['もう のめません。'] and r['today']['f'] == 2 and r['today']['d'] == 1, r   # one drink, then no more
    assert r['end'] == r['bal'] - 140, r

def test_the_food_book_shows_what_has_been_had(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ state.purse.book = { melonpan: '2026-11-11', ocha: '2026-11-12' }; saveState(); await go('town');
      DIARY.open('food'); await wait(50); const t = document.querySelector('.diary');
      const pages = [...t.querySelectorAll('.fb-menu')].map((x) => [x.querySelector('h4').textContent, x.querySelectorAll('.fb-item').length]);
      return JSON.stringify({ tab: !!t.querySelector('[data-diary="tab-food"]'), count: t.querySelector('.fb-count').textContent, had: [...t.querySelectorAll('.fb-item.had .fb-name')].map((x) => x.textContent), pages,
        stalls: SHRINE_STALLS.filter(([id]) => TOWN.MENU[id]).reduce((n, [id]) => n + TOWN.MENU[id].items.length, 0) }); })()"""))
    assert r['tab'] and r['count'].startswith('吃過、用過 2 / ') and sorted(r['had']) == sorted(['お茶ちゃ', 'メロンパン']), r
    fair = [p for p in r['pages'] if p[0].startswith('縁日')]
    assert len(fair) == 1 and fair[0][1] == r['stalls'] == 13 and not any(p[0] in ('やきそば', 'たこやき', 'りんごあめ') for p in r['pages']), r   # the stalls: one page (2026-11-13, the user)

# 2026-11-20, the user: 美食手帳 and 打工證 on plain paper (the grid too busy), and the food pictures out of place — the classroom
# picture book's .bk-page rules (150 px pictures, centred text) hit the notebook's page of the same name
def test_the_food_book_is_plain_paper_with_its_pictures_in_their_rings(b):
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ state.purse.book = { melonpan: '2026-11-11' }; saveState(); await go('town');
      DIARY.open('food'); await wait(50); const t = document.querySelector('.diary'), pg = t.querySelector('.bk-page'), ring = t.querySelector('.fb-item.had .fb-pic'), p = ring.querySelector('svg').getBoundingClientRect(), o = ring.getBoundingClientRect();
      const out = { grid: getComputedStyle(pg).backgroundImage !== 'none', inside: p.left >= o.left && p.right <= o.right, align: getComputedStyle(pg).textAlign };
      t.querySelector('[data-diary="tab-town"]').click(); await wait(50); out.town = getComputedStyle(document.querySelector('.diary .bk-page')).backgroundImage !== 'none'; DIARY.close(); return JSON.stringify(out); })()"""))
    assert r == {'grid': False, 'inside': True, 'align': 'start', 'town': True}, r

def test_prices_are_read_out_with_their_sound_changes(b):
    r = json.loads(ev(b, "JSON.stringify([100, 120, 130, 150, 300, 480, 600, 750, 800, 1000, 3000, 8000, 104, 9999].map(YEN.reading))"))
    assert r == ['ひゃくえん', 'ひゃくにじゅうえん', 'ひゃくさんじゅうえん', 'ひゃくごじゅうえん', 'さんびゃくえん', 'よんひゃくはちじゅうえん', 'ろっぴゃくえん', 'ななひゃくごじゅうえん',
                 'はっぴゃくえん', 'せんえん', 'さんぜんえん', 'はっせんえん', 'ひゃくよえん', 'きゅうせんきゅうひゃくきゅうじゅうきゅうえん'], r

def test_buying_leaves_the_cruise_pay_and_lines_for_the_generator(b):
    r = json.loads(ev(b, """(() => { const l = []; YEN.lines((w, ja) => l.push([w, ja]));
      return JSON.stringify({ n: l.length, tome: l.filter(([w]) => w === 'tome').length, hero: l.filter(([w]) => w === 'hero').length, all: talkLines().filter(([w, ja]) => w === 'teppei' && /へい！/.test(ja)).length }); })()"""))
    assert r['tome'] == 11 and r['all'] == 5, r   # each thing with a keeper: the hero's order and their price, 「また あした どうぞ」 and their greeting

def test_the_test_sites_tools_give_yen_open_every_menu_and_empty_the_stomach(b):
    r = json.loads(ev(b, "(async () => { " + fresh(0) + """ await go('town');   // 127.0.0.1: the test site
      DIARY.open('town'); await wait(50); const tool = (t) => document.querySelector(`.diary [data-tool="${t}"]`).click();
      tool('yen-gift'); const bal = yenBalance(); tool('yen-all'); await wait(50); DIARY.close();
      await go('shokudo'); use('menu'); await wait(100); const locked = document.querySelectorAll('.mc-item.locked').length; closeModal();
      state.purse.today = { day: dateStr(TOWNEV.today()), f: 2, d: 1 }; saveState(); DIARY.open('town'); await wait(50); tool('yen-full'); const today = state.purse.today || null;
      tool('yen-all'); const back = YEN.allOpen(); DIARY.close();
      return JSON.stringify({ bal, locked, today, back }); })()"""))
    assert r == {'bal': 10000, 'locked': 0, 'today': None, 'back': False}, r   # +10,000 円; ラーメン open too; the day's foods and drinks gone; back to words first

def test_a_keeper_tapped_asks_order_or_chat(b):
    # 2026-11-13, the user: food bought from the one who sells it; one with words of their own now asks 點餐 or 閒聊
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ state.town.seen = { tome: 1 }; saveState(); await go('shokudo');   // トメ met
      const tap = async () => { y().querySelector('.npc[data-npc="tome"]').click(); await wait(300); return document.querySelector('.talk-card'); };
      let c = await tap(); const first = { ja: c.querySelector('.talk-ja').textContent.trim(), picks: [...c.querySelectorAll('[data-choose]')].map((x) => x.dataset.go + ':' + x.textContent.trim()), blue: c.querySelectorAll('.btn-primary').length };
      c.querySelector('[data-go="order"]').click(); await wait(150); const said = document.querySelector('.talk-card .talk-ja').textContent.trim(), early = !!document.querySelector('.mc-item');
      document.querySelector('.talk').click(); await wait(150); const opened = !!document.querySelector('.mc-item[data-item="curry"]'); closeModal();
      c = await tap(); c.querySelector('[data-go="chat"]').click(); await wait(150); document.querySelector('.talk').click(); await wait(150);
      const chat = document.querySelector('.talk-card'), talked = chat && chat.querySelector('[data-choose]') === null && chat.querySelector('.talk-name').firstChild.textContent;
      return JSON.stringify({ first, said: said.startsWith('メニュー、みせて ください。') && !early, menu: opened, talked }); })()"""))
    assert r['first']['ja'].startswith('いらっしゃい') and r['first']['picks'] == ['order:メニュー、みせて ください。', 'chat:ちょっと よっただけです。'] and r['first']['blue'] == 0, r   # in Japanese (the user); a reply picked, no blue (2026-11-20)
    assert r['said'] and r['menu'] and r['talked'] == '大山 トメ', r   # 點餐: the hero asks, a tap, her menu; 閒聊: a word as before

def test_the_bath_and_omikuji_once_a_day_and_out_of_the_bath_he_is_hungry_again(b):
    # 2026-11-13, the user: the bath and おみくじ once a day each; a bath makes him hungry — the day's foods and drinks begin anew
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ state.purse.today = { day: dateStr(TOWNEV.today()), f: 2, d: 1 }; saveState();
      const buy = async (id) => { document.querySelector(`.mc-item[data-item="${id}"]`).click(); await wait(100); return talk(); };
      await go('sento'); use('bath'); await wait(100); await buy('bath'); await wait(300); const after = Object.assign({}, state.purse.today); await wait(4500);   // out of the bath again
      use('bath'); await wait(100); const full = document.querySelector('.mc-item[data-item="bath"]').matches('.full[data-k="b"]'); const again = await buy('bath');
      await go('shrine'); use('kuji'); await wait(100); await buy('kuji'); await wait(2500); use('kuji'); await wait(100); const kuji = await buy('kuji');
      return JSON.stringify({ after, full, again, kuji, today: state.purse.today, bal: yenBalance() }); })()"""))
    assert r['after']['f'] == 0 and r['after']['d'] == 0 and r['after']['b'] == 1, r   # full before; out of the bath, hungry
    assert r['full'] and r['again'] == ['今日きょうは もう おふろに 入はいりました。', 'また あした どうぞ！'], r
    assert r['kuji'] == ['今日きょうは もう ひきました。'] and r['today']['o'] == 1 and r['bal'] == 5000 - 480 - 100, r   # once each, paid once each

def test_while_he_eats_the_back_button_keeps_the_page(b):
    # 2026-11-13, the user: watched to the end — no going elsewhere while it is up
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('street'); use('vend'); await wait(100);
      document.querySelector('.mc-item[data-item="cola"]').click(); await wait(1700); const up = !!document.querySelector('.eat-scene');
      const bg = document.querySelector('.eat-scene .es-face').dataset.bg; location.hash = '#/today'; await wait(300); const kept = location.hash, still = !!document.querySelector('.eat-scene'), place = y() && y().dataset.place;
      while (document.querySelector('.eat-scene')) { document.querySelector('.es-ok').click(); await wait(40); }
      location.hash = '#/today'; await wait(300);
      return JSON.stringify({ up, bg, kept, still, place, after: location.hash }); })()"""))
    assert r == {'up': True, 'bg': 'street', 'kept': '#/street', 'still': True, 'place': 'street', 'after': '#/today'}, r   # a can from the machine: had in the street, not at the 食堂's table (2026-11-14, the user)

def test_the_machine_sells_cola_in_a_can_and_the_tea_is_had_at_the_shokudo(b):
    # 2026-11-13, the user: a cup of hot tea did not look like a machine's — the tea to the 食堂, cola in the machine (learned first)
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('street'); use('vend'); await wait(100);
      const can = document.querySelector('.mc-item[data-item="cola"] .mc-pic svg').innerHTML.includes('#d42a2e'); closeModal();
      delete state.srs[REG.vocab.find((v) => jaPlain(v.w) === 'コーラ').key]; saveState(); use('vend'); await wait(100);
      const lock = [...document.querySelectorAll('.mc-item.locked .mc-lock')].map((x) => x.textContent); closeModal();
      await go('shokudo'); use('menu'); await wait(100); const tea = !!document.querySelector('.mc-item[data-item="ocha"]');
      return JSON.stringify({ can, lock, tea, vend: TOWN.MENU.vend.items.map((i) => i[0]) }); })()"""))
    assert r['can'] and r['lock'] == ['學會「コーラ」這個字，就能點'] and r['tea'] and 'ocha' not in r['vend'], r

def test_the_festival_has_seven_stalls_six_selling_something_to_eat(b):
    # 2026-11-13, the user: seven or eight stalls at the 緣日, cotton candy, takoyaki and the like — more to eat
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ learn('りんご', '氷', 'バナナ');
      const at = async (h) => { TOWNEV.clock = { h, day: new Date(2026, 10, 10) }; location.hash = '#/shrine'; document.getElementById('view').innerHTML = ''; route(); await wait(300); };
      await at(12); const day = SHRINE_STALLS.filter(([id]) => y().querySelector(`.use-btn[data-use="${id}"]`)).length;
      await at(20); const night = SHRINE_STALLS.filter(([id]) => y().querySelector(`.use-btn[data-use="${id}"]`)).map(([id]) => id), menus = night.filter((id) => TOWN.MENU[id]);
      use('kakigori'); await wait(100); const cold = menu().map(([i]) => i); closeModal();
      use('takoyaki'); await wait(100); document.querySelector('.mc-item[data-item="takoyaki"]').click(); await wait(100);
      const who = [], said = []; let face = false;
      while (document.querySelector('.talk-card')) { who.push(document.querySelector('.talk-name').firstChild.textContent); face = face || !!document.querySelector('.talk-card svg'); said.push(document.querySelector('.talk-ja').textContent.trim()); document.querySelector('.talk').click(); await wait(40); }
      await wait(1700);
      const es = document.querySelector('.eat-scene'), name = es && es.querySelector('.es-name').textContent; while (document.querySelector('.eat-scene')) { document.querySelector('.es-ok').click(); await wait(40); }
      const l = []; YEN.lines((w, ja) => l.push(w));
      const ids = SHRINE_STALLS.map((st) => st[5]), drawn = [...y().querySelectorAll('.land .stall-keeper')].map((g) => g.dataset.keeper), all = []; talkLines().forEach(([w]) => all.push(w));
      const sells = SHRINE_STALLS.filter(([id]) => TOWN.MENU[id]).every(([id, , , , , k]) => TOWN.MENU[id].keeper[0] === k);
      return JSON.stringify({ day, night, menus, cold, who, face, said, name, bal: yenBalance(), keepers: ids.map((k) => l.filter((w) => w === k).length), drawn, ids, sells, scoop: all.filter((w) => w === 'ojiisan').length, voiced: ids.every((k) => CAST_VOICE[k] && TOWN.YATAI[k]) }); })()"""))
    assert r['day'] == 0 and len(r['night']) == 7 and r['menus'] == ['yakisoba', 'takoyaki', 'wataame', 'ringoame', 'kakigori', 'chocobanana'], r   # only at the festival; all but the goldfish sell something
    assert r['cold'] == ['kakigori', 'ramune'], r   # shaved ice, and ラムネ to drink (レモン, すいか not learned: theirs locked)
    assert r['who'] == ['我', 'たこやき屋のお兄さん'] and r['face'] and r['said'] == ['たこやきを ください。', 'はい、500円ごひゃくえんです！ あついですよ！'] and r['bal'] == 4500, r
    assert r['name'] == 'たこやき', r   # had on its own screen
    assert r['keepers'] == [0, 4, 2, 2, 4, 5, 2] and r['scoop'] == 1 and r['voiced'], r   # each one's prices and 「また あした」 for the generator, in their own voices; the goldfish's old man his word
    assert r['drawn'] == r['ids'] and len(set(r['ids'])) == 7 and r['sells'], r   # someone behind every counter (2026-11-13, the user), the one who says its prices

def test_a_stall_sells_more_each_thing_opened_by_its_word(b):
    # 2026-11-13, the user: more at the shrine, a stall needn't sell one thing only — 牛くし・じゃがバター, いちご・ぶどうあめ,
    # レモンの かき氷, ひやし すいか, each opened by a word of N5–N4
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ learn('りんご', 'いちご');
      TOWNEV.clock = { h: 20, day: new Date(2026, 10, 10) }; location.hash = '#/shrine'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      use('ringoame'); await wait(100); const open = menu().map(([i]) => i), locked = [...document.querySelectorAll('.mc-item.locked .mc-lock')].map((x) => x.textContent); closeModal();
      const added = ['gyukushi', 'jagabata', 'ichigoame', 'budouame', 'lemonkori', 'suika'].map((id) => { const it = Object.values(TOWN.MENU).flatMap((m) => m.items).find((x) => x[0] === id); return it && [id, it[4].w, Boolean(PICS_TOWN[it[4].pic])]; });
      return JSON.stringify({ open, locked, added }); })()"""))
    assert r['open'] == ['ringoame', 'ichigoame'] and r['locked'] == ['學會「ぶどう」這個字，就能點'], r
    assert r['added'] == [['gyukushi', '牛肉', True], ['jagabata', 'じゃがいも', True], ['ichigoame', 'いちご', True], ['budouame', 'ぶどう', True], ['lemonkori', 'レモン', True], ['suika', 'すいか', True]], r

def test_sushi_and_scallops_are_bought_and_eaten(b):
    # 2026-11-23 (spec §1.5, §1.6): みなと寿司's menu from 源さん — にぎり（並）, てっかまき, たまご, あがり, each opened by its word (すし,
    # たまご, おちゃ) — and the 朝市's grill's 焼きホタテ (300 円); bought with 円, each had on a screen of its own where it is had, its own
    # way (chopsticks, the scallop off its shell, a teacup), three looks and five words at least
    r = json.loads(ev(b, "(async () => { " + fresh(5000) + """ await go('sushi'); use('menu'); await wait(100);
      const first = { items: [...document.querySelectorAll('.mc-item')].map((x) => x.dataset.item || 'locked'), lock: [...document.querySelectorAll('.mc-item.locked .mc-lock')].map((x) => x.textContent) };
      closeModal(); learn('寿司', '卵'); use('menu'); await wait(100); const open = menu();
      const eat = async () => { const es = document.querySelector('.eat-scene'); if (!es) return null; const o = { bg: es.querySelector('.es-face').dataset.bg, look: 0, say: 0 };
        while (es.querySelector('.es-face').dataset.mood === 'drool') { o.look += 1; es.querySelector('.es-ok').click(); await wait(60); }
        while (document.querySelector('.eat-scene')) { o.say += 1; document.querySelector('.es-ok').click(); await wait(60); } return o; };
      document.querySelector('.mc-item[data-item="nigiri"]').click(); await wait(100); const said = await talk(); await wait(1700); const nig = await eat(), bal1 = yenBalance();
      TOWNEV.clock = { h: 7, day: new Date(2026, 10, 10) }; location.hash = '#/harbor'; document.getElementById('view').innerHTML = ''; route(); await wait(300);
      use('yaki'); await wait(100); const stall = menu(); document.querySelector('.mc-item[data-item="hotate"]').click(); await wait(100);
      const who = [], said2 = []; while (document.querySelector('.talk-card')) { who.push(document.querySelector('.talk-name').firstChild.textContent); said2.push(document.querySelector('.talk-ja').textContent.trim()); document.querySelector('.talk').click(); await wait(40); }
      await wait(1700); const hot = await eat();
      const items = TOWN.MENU.sushi.items.concat(TOWN.MENU.ichiba.items).map((it) => [it[0], it[3], EATSCENE.way(it), (it[4].look || []).length, (it[4].say || []).length, Boolean(YEN.pic(it)), it[4].w || '']);
      return JSON.stringify({ first, open, said, nig, bal1, stall, who, said2, hot, bal: yenBalance(), items, keepers: [TOWN.MENU.sushi.keeper[0], TOWN.MENU.ichiba.keeper[0]] }); })()"""))
    assert r['first']['items'] == ['locked', 'locked', 'locked', 'agari'], r['first']   # おちゃ learned already; すし, たまご not yet
    assert r['first']['lock'] == ['學會「すし」這個字，就能點', '學會「すし」這個字，就能點', '學會「たまご」這個字，就能點'], r['first']
    assert r['open'] == [['nigiri', False], ['tekka', False], ['tamagozushi', False], ['agari', False]], r['open']   # learned: all four
    assert r['said'][0].startswith('並') and r['said'][0].endswith('にぎりを ください。') and '1,200円' in r['said'][1] and r['bal1'] == 3800, r   # ordered in Japanese, 源さん says the price
    assert r['nig']['bg'] == 'sushi' and r['nig']['look'] >= 3 and r['nig']['say'] >= 5, r['nig']   # at his counter
    assert r['stall'] == [['hotate', False]] and r['who'] == ['我', '浜焼きのお姉さん'] and r['said2'][0].startswith('焼') and '300円' in r['said2'][1], r
    assert r['hot']['bg'] == 'ichiba' and r['hot']['look'] >= 3 and r['hot']['say'] >= 5 and r['bal'] == 3500, r
    assert r['keepers'] == ['gen', 'hamayaki'], r
    ways = {i[0]: i[2] for i in r['items']}
    assert ways == {'nigiri': 'chop', 'tekka': 'chop', 'tamagozushi': 'chop', 'agari': 'cup', 'hotate': 'chop'}, ways   # chopsticks; the scallop off its shell; a teacup
    assert all(150 <= i[1] <= 1500 and i[3] >= 3 and i[4] >= 5 and i[5] for i in r['items']) and {i[0]: i[1] for i in r['items']}['hotate'] == 300, r['items']
    assert {i[0]: i[6] for i in r['items']} == {'nigiri': '寿司', 'tekka': '寿司', 'tamagozushi': '卵', 'agari': 'お茶', 'hotate': ''}, r['items']

# test.4's fix round (review Minor 8): a dish's Chinese under its name read at the scale's secondary level on a phone (14, as an example's
# Chinese is), and every menu with its Chinese out — the town's and らいらいけん's — whole at 360×640 and 375×553: nothing past its row or the
# card, nothing cut
def test_every_menus_chinese_reads_whole_on_a_phone(b):
    js = """(async () => { localStorage.setItem('nq_menu_all', '1'); const wait = (ms) => new Promise((q) => setTimeout(q, ms)), bad = [], sizes = new Set(); let n = 0;
      const check = (name) => { const body = document.querySelector('#modalRoot .modal-body'), bb = body.getBoundingClientRect(), m = document.querySelector('#modalRoot .modal').getBoundingClientRect(); n++;
        if (body.scrollWidth > body.clientWidth + 1 || m.left < -1 || m.right > innerWidth + 1) bad.push(name + ': past the screen');
        document.querySelectorAll('#modalRoot .mc-item').forEach((it, i) => { const r = it.getBoundingClientRect(); if (r.left < bb.left - 1 || r.right > bb.right + 1) bad.push(name + ':' + i + ' item');
          it.querySelectorAll('.mc-zh, .mc-name, .mc-price b, .mc-price small, .mc-lock').forEach((x) => { if (getComputedStyle(x).display === 'none') return; const q = x.getBoundingClientRect();
            if (x.classList.contains('mc-zh')) sizes.add(getComputedStyle(x).fontSize);
            if (x.scrollWidth > x.clientWidth + 1 || q.right > r.right + 1 || q.left < r.left - 1) bad.push(`${name}:${i} ${x.className} «${x.textContent}»`); }); }); };
      for (const m of Object.keys(TOWN.MENU)) { YEN.open(null, { buy: m }); await wait(20); YEN.toggleZh(); await wait(20); check(m); closeModal(); }
      RAIRAI.card(); await wait(20); RAIRAI.zh(document.querySelector('[data-act="rairai-zh"]')); await wait(20); check('rairai'); closeModal();
      localStorage.removeItem('nq_menu_all'); return JSON.stringify({ n, menus: Object.keys(TOWN.MENU).length + 1, bad, sizes: [...sizes] }); })()"""
    for w, h in ((360, 640), (375, 553)):
        r = json.loads(b.run([("metrics", (w, h)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=90)[-1])
        assert r['n'] == r['menus'] and r['n'] > 20 and r['bad'] == [] and r['sizes'] == ['14px'], (w, r)

# test.4's fix round 3: every dish's name whole on its line — every menu of the town's and らいらいけん's, at 375×553 and 390×664 — at 17
# px where it fits beside its price; where it doesn't, a px smaller (16) for that name only, or its price under it and the name the
# row's width (YEN.fitNames), and only then (at 17 beside its price it would break); the price still in its row. At 360×640 a name
# breaks only if it alone is wider than its box
def test_every_dishs_name_is_whole_on_its_line(b):
    js = """(async () => { localStorage.setItem('nq_menu_all', '1'); const wait = (ms) => new Promise((q) => setTimeout(q, ms)), out = [];
      const settled = async () => { await document.fonts.ready; await new Promise((q) => requestAnimationFrame(() => q())); };   // the web fonts in and a frame drawn before a card is read (the final fix of test.4: a fresh context's subsets still landing)
      const read = (menu) => document.querySelectorAll('#modalRoot .mc-item').forEach((it) => { const n = it.querySelector('.mc-name'); if (!n) return;
        const one = () => { const c = n.cloneNode(true); c.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;width:max-content'; it.appendChild(c); const W = c.getBoundingClientRect(); c.remove(); return W; };
        const W = one(), B = n.getBoundingClientRect(), I = it.getBoundingClientRect(), P = it.querySelector('.mc-price').getBoundingClientRect(), small = n.classList.contains('mc-name-s'), long = it.classList.contains('mc-long');
        const size = getComputedStyle(n).fontSize; n.classList.remove('mc-name-s'); it.classList.remove('mc-long'); const W17 = one().width, B17 = n.getBoundingClientRect().width;
        if (small) n.classList.add('mc-name-s'); if (long) it.classList.add('mc-long');
        out.push({ menu, name: n.textContent.replace(/\\s+/g, ''), size, lines: Math.round(B.height / W.height), fits: W.width <= B.width + 0.5, small, long, needed: W17 > B17 + 0.01,
          inside: P.left >= I.left - 1 && P.right <= I.right + 1 && P.bottom <= I.bottom + 1 && B.right <= I.right + 1 }); });
      RAIRAI.card(); await wait(30); await settled(); read('rairai'); closeModal(); await wait(10);
      for (const m of Object.keys(TOWN.MENU)) { YEN.open(null, { buy: m }); await wait(20); await settled(); read(m); closeModal(); }
      localStorage.removeItem('nq_menu_all'); return JSON.stringify({ menus: Object.keys(TOWN.MENU).length + 1, out }); })()"""
    for w, h in ((375, 553), (390, 664), (360, 640)):
        r = json.loads(b.run([("metrics", (w, h)), ("nav", URL), ("wait", READY), ("eval", js)], timeout=90)[-1]); out = r['out']
        assert len({x['menu'] for x in out}) == r['menus'] and len(out) > 60, (w, len(out))
        broke = [x for x in out if x['lines'] > 1]
        if w == 360: assert all(not x['fits'] for x in broke), (w, broke)   # only a name wider than its box
        else: assert broke == [], (w, broke)
        assert all(x['size'] == ('16px' if x['small'] else '17px') for x in out), (w, [x for x in out if x['size'] != '17px'])
        assert all(x['needed'] for x in out if x['small'] or x['long']), (w, [x for x in out if (x['small'] or x['long']) and not x['needed']])   # 17 kept where it fits
        assert all(x['inside'] for x in out), (w, [x for x in out if not x['inside']])
        names = {x['name'] for x in out}
        assert 'タピオカミルクティー' in names and 'マーボーどうふ' in names, (w, sorted(names))   # the two the review saw break, read whole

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
