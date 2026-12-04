const test = require('node:test'); const assert = require('node:assert/strict');
const { check, loadTown, loadWares } = require('../scripts/check-events');

// a tiny course: three N5 units, a word at each level, one grammar item in m3
const DATA = {
  UNITS: [{ id: 'm1', lv: 'N5' }, { id: 'm2', lv: 'N5' }, { id: 'm3', lv: 'N5' }, { id: 'm7', lv: 'N4' }],
  VOCAB: [{ w: '花', r: 'はな', lv: 'N5' }, { w: '食べる', r: 'たべる', lv: 'N5' }, { w: '経済', r: 'けいざい', lv: 'N3' }, { w: 'これ', r: 'これ', lv: 'PRE_N5' }, { w: 'お風呂', r: 'おふろ', lv: 'N5' }],
  GRAMMAR: [{ id: 'g1', u: 'm3' }]
};
const CAST = { miku: { name: '美玖', hours: [[7, 20, 'town', 'bakeryIn']] }, kenta: { name: '健太', hours: [[5, 21, 'town', 'bakery']] } };
const SPOTS = { town: { bakery: {}, bakeryIn: {} } };
const ev = (o) => Object.assign({ id: 'e1', u: 'm1', who: 'miku', at: 'town', title: 't', lines: [['miku', 'これ、なに？', '這是什麼？']] }, o);
const town = (events, extra) => Object.assign({ CAST, SPOTS, PLACES: ['town', 'beach'], NAMES: ['美玖'], EVENTS: events }, extra);
const kinds = (probs) => [...new Set(probs.map(p => p.split(':')[0]))].sort();

test('a clean event passes', () => {
  const e = ev({ lines: [['miku', '{花|はな}を{食|た}べる？', '吃花？'], ['kenta', '{美玖|みく}、だめ！', '美玖，不行！'],
    { ask: '回答', opts: [['はい。', 1], ['いいえ。', 0, '不對']], pt: 'm1' }] });
  assert.deepEqual(check(town([e]), DATA), []);
});
test('kanji outside the ruby marks is caught', () => {
  assert.deepEqual(kinds(check(town([ev({ lines: [['miku', '花です。', '是花。']] })]), DATA)), ['bare-kanji']);
});
test('a word above the event level needs a gloss', () => {
  assert.deepEqual(kinds(check(town([ev({ lines: [['miku', '{経済|けいざい}。', '經濟。']] })]), DATA)), ['level']);
  assert.deepEqual(check(town([ev({ lines: [['miku', '{経済|けいざい|經濟}。', '經濟。']] })]), DATA), []);
});
test('an unknown word needs a gloss unless it is a name', () => {
  assert.deepEqual(kinds(check(town([ev({ lines: [['miku', '{麺麭|ぱん}。', '麵包。']] })]), DATA)), ['unknown']);
  assert.deepEqual(check(town([ev({ lines: [['miku', '{美玖|みく}です。', '我是美玖。']] })]), DATA), []);
});
test('grammar from a later unit is caught', () => {
  const ask = (pt) => ev({ lines: [{ ask: 'q', opts: [['はい。', 1], ['いいえ。', 0, 'x']], pt }] });
  assert.deepEqual(kinds(check(town([ask('g1')]), DATA)), ['grammar']);   // g1 is m3's
  assert.deepEqual(kinds(check(town([ask('m2')]), DATA)), ['grammar']);
  assert.deepEqual(check(town([ask('m1')]), DATA), []);
});
test('a reply choice needs a right and a wrong answer, and the wrong one a reason', () => {
  const ask = (opts) => ev({ lines: [{ ask: 'q', opts, pt: 'm1' }] });
  assert.deepEqual(kinds(check(town([ask([['はい。', 1], ['うん。', 1]])]), DATA)), ['choice']);
  assert.deepEqual(kinds(check(town([ask([['はい。', 0, 'x'], ['うん。', 0, 'y']])]), DATA)), ['choice']);
  assert.deepEqual(kinds(check(town([ask([['はい。', 1], ['うん。', 0]])]), DATA)), ['choice']);
});
test('people, places and earlier events must exist', () => {
  assert.deepEqual(kinds(check(town([ev({ who: 'nobody' })]), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev({ at: 'moon' })]), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev({ after: 'e0' })]), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev({ lines: [['ghost', 'はい。', '是。']] })]), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev(), ev()]), DATA)), ['ref']);   // the same id twice
});
test('every unit up to the last written has events', () => {
  assert.deepEqual(kinds(check(town([ev(), ev({ id: 'e3', u: 'm3' })]), DATA)), ['gap']);   // m2 missing
});
test('chat lines are checked like event lines', () => {
  assert.deepEqual(kinds(check(town([ev()], { CHAT: { miku: [['m1', '花！', '花！']] } }), DATA)), ['bare-kanji']);
  assert.deepEqual(kinds(check(town([ev()], { CHAT: { ghost: [['m1', 'はい。', '是。']] } }), DATA)), ['ref']);
});
test('a line in Chinese only (empty Japanese) is fine', () => {
  assert.deepEqual(check(town([ev({ lines: [['miku', '', '（用中文）你好']] })]), DATA), []);
  assert.deepEqual(check(town([ev()], { CHAT: { miku: [['m1', '', '（用中文）你好']] } }), DATA), []);
});
test('an event must be hostable: its person is there by their hours, the place draws people, the spot exists', () => {
  assert.deepEqual(kinds(check(town([ev({ at: 'beach' })]), DATA)), ['host']);   // 美玖 is never on the beach
  assert.deepEqual(kinds(check(town([ev({ who: 'hero' })]), DATA)), ['ref']);   // the hero hosts nothing
  assert.deepEqual(kinds(check(town([ev()], { SPOTS: { town: { bakery: {} } } }), DATA)), ['host']);   // 美玖's spot is missing
  assert.deepEqual(kinds(check(town([ev({ at: 'station' })]), DATA)), ['ref']);   // a place not drawn yet
});
test('a word written after お／ご is found as the course has it (お風呂)', () => {
  assert.deepEqual(check(town([ev({ lines: [['miku', 'お{風呂|ふろ}です。', '是浴室。']] })]), DATA), []);
});
test('no event waits on one that only happens at night (a daytime player would never get past it)', () => {
  assert.deepEqual(kinds(check(town([ev({ when: 'night' }), ev({ id: 'e2', after: 'e1' })]), DATA)), ['night-chain']);
});
test('events.js itself passes against data.js', () => {
  const D = require('../scripts/data-file').load();
  assert.deepEqual(check(loadTown(), D, { chatMin: 10, wares: loadWares(), shifts: true }), []);
});
// ---- 2026-11-12: the town comes alive (docs/superpowers/specs/2026-11-12-town-life-design.md) ----
const said = (n, dots) => Array.from({ length: n }, (_, i) => ['miku', i < dots ? '……はい。' : 'はい。', '是。']);
test('「……」 in at most 12% of the event lines people say, 10% of their chat', () => {
  assert.deepEqual(kinds(check(town([ev({ lines: said(10, 2) })]), DATA)), ['ellipsis']);
  assert.deepEqual(check(town([ev({ lines: said(10, 1) })]), DATA), []);
  assert.deepEqual(check(town([ev({ lines: said(10, 1).concat([['hero', '……はい。', '是。'], ['hero', '……うん。', '嗯。']]) })]), DATA), []);   // the hero's own don't count
  const chat = (dots) => ({ CHAT: { miku: Array.from({ length: 10 }, (_, i) => ['m1', i < dots ? '……うん。' : 'うん。', '嗯。']) } });
  assert.deepEqual(kinds(check(town([ev()], chat(2)), DATA)), ['ellipsis']);
  assert.deepEqual(check(town([ev()], chat(1)), DATA), []);
});
test('a line\'s conditions are known and name what is there', () => {
  const w = (c) => kinds(check(town([ev()], { CHAT: { miku: [['m1', 'はい。', '是。', c]] } }), DATA, { wares: new Set(['catsuit']) }));
  [{ at: 'moon' }, { h: 'dawn' }, { days: 'sun' }, { after: 'zz' }, { fresh: 'zz' }, { talks: 0 }, { about: 'nobody' }, { look: 'nothing' }, { fest: 'xmas' }, { mood: 1 }, 'x']
    .forEach((c) => assert.deepEqual(w(c), ['when'], JSON.stringify(c)));
  assert.deepEqual(w({ at: ['town', 'beach'], h: ['am', 'night'], days: 'we', after: 'e1', talks: 3, look: 'catsuit', fest: 'halloween', about: 'kenta' }), []);
  assert.deepEqual(w({ look: 'any' }), []); assert.deepEqual(w({ look: 'hair' }), []);
});
test('everyone has ten things to say, two with no condition by their first event', () => {
  const lines = (n, more) => Array.from({ length: n }, () => ['m1', 'うん。', '嗯。']).concat(more || []);
  const plain = { CHAT: { miku: lines(10), kenta: lines(10) } }, o = { chatMin: 10 };
  assert.deepEqual(check(town([ev()], plain), DATA, o), []);
  assert.deepEqual(kinds(check(town([ev()], { CHAT: { miku: lines(9), kenta: lines(10) } }), DATA, o)), ['chat-min']);
  const late = Array.from({ length: 10 }, () => ['m2', 'うん。', '嗯。']);   // 美玖 is met in m1: nothing she can say then
  assert.deepEqual(kinds(check(town([ev()], { CHAT: { miku: late, kenta: lines(10) } }), DATA, o)), ['chat-min']);
  const ruled = Array.from({ length: 10 }, () => ['m1', 'うん。', '嗯。', { h: 'am' }]);
  assert.deepEqual(kinds(check(town([ev()], { CHAT: { miku: ruled, kenta: lines(10) } }), DATA, o)), ['chat-min']);
  assert.deepEqual(kinds(check(town([ev()]), DATA)), []);   // asked for only with chatMin
});
test('two who talk to each other are somewhere together; their lines are checked', () => {
  const pair = (p) => kinds(check(town([ev()], { PAIRS: [p] }), DATA));
  assert.deepEqual(pair([['miku', 'kenta'], 'm1', [['miku', 'パパ！', '爸爸！'], ['kenta', 'おう！', '喔！']]]), []);
  const apart = { miku: { name: '美玖', hours: [[7, 9, 'town', 'bakeryIn']] }, kenta: { name: '健太', hours: [[9, 21, 'town', 'bakery']] } };
  assert.deepEqual(kinds(check(town([ev()], { CAST: apart, PAIRS: [[['miku', 'kenta'], 'm1', [['miku', 'パパ！', '爸爸！']]]] }), DATA)), ['pair']);
  assert.deepEqual(pair([['miku', 'nobody'], 'm1', []]), ['pair']);
  assert.deepEqual(pair([['miku', 'kenta'], 'm1', [['tome', 'はい。', '是。']]]), ['pair']);
  assert.deepEqual(pair([['miku', 'kenta'], 'm1', [['miku', '花！', '花！']]]), ['bare-kanji']);
});
test('mutters are checked like chat', () => {
  assert.deepEqual(kinds(check(town([ev()], { MUTTER: { miku: [['m1', '{経済|けいざい}。', '經濟。']] } }), DATA)), ['level']);
  assert.deepEqual(kinds(check(town([ev()], { MUTTER: { ghost: [['m1', 'うん。', '嗯。']] } }), DATA)), ['ref']);
});
test('how far people stroll is 0 or [X, Y]', () => {
  const sp = (roam) => kinds(check(town([ev()], { SPOTS: { town: { bakery: {}, bakeryIn: { roam } } } }), DATA));
  assert.deepEqual(sp(0), []); assert.deepEqual(sp([30, 8]), []);
  assert.deepEqual(sp([1]), ['roam']); assert.deepEqual(sp('x'), ['roam']);
});
test('the things to wear are read from 古道具屋', () => {
  const w = loadWares(); assert.ok(w.has('catears') && w.has('wings') && w.has('geta') && !w.has('gramophone'));
});
test('every event can be met at one of the times the bed wakes to', () => {
  const late = { miku: { name: '美玖', hours: [[21, 23, 'town', 'bakeryIn']] }, kenta: CAST.kenta };
  assert.deepEqual(kinds(check(town([ev()], { CAST: late, WAKE: [8, 12, 17, 20] }), DATA)), ['wake']);
  assert.deepEqual(check(town([ev()], { WAKE: [8, 12, 17, 20] }), DATA), []);
});
test('a cruise stop is gone to by bus, train, boat or on foot, a meal at a table or out of doors; a trip is from the harbour back to it', () => {
  const trip = (...stops) => check(town([ev()], { PLACES: ['town', 'beach', 'harbor', 'platform', 'izakaya'], CRUISE: { PEOPLE: {}, OFF: {}, SAY: {}, TRIPS: [{ id: 't1', u: 'm1', title: 't',
    stops: stops.map((o, i) => Object.assign({ id: 's' + i, at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [] }, o)) }] } }), DATA).filter((p) => !/reply choices/.test(p));   // (20 a trip: not this test's)
  const bye = { bye: true };
  assert.deepEqual(trip({}, { at: 'platform', eat: true }, { go: 'train' }, { at: 'izakaya', go: 'bus', room: true, seat: true, hero: [4, 11], crowd: [7, 12] }, { go: 'walk', ...bye }), []);
  assert.deepEqual(trip({}, { go: 'boat' }, bye), []);   // by sea (猫島, t9; 2026-12-01)
  assert.deepEqual(kinds(trip({}, { go: 'rocket' }, bye)), ['cruise']);
  assert.deepEqual(kinds(trip({}, { at: 'izakaya', room: true, eat: true, hero: [4, 11], crowd: [7, 12] }, bye)), ['cruise']);   // in a room: its seats (seat)
  assert.deepEqual(kinds(trip({}, { at: 'platform', eat: 1 }, bye)), ['cruise']);
  assert.deepEqual(kinds(trip({ at: 'platform' }, { go: 'train', ...bye })), ['cruise']);   // begun at the harbour
  assert.deepEqual(kinds(trip({}, { at: 'platform', go: 'train', ...bye })), ['cruise']);   // seen off there
});
test('a passenger may join on a trip still to be written (after the last, t and its number), and speaks on none before it', () => {
  const cr = (people, lines = []) => kinds(check(town([ev()], { PLACES: ['town', 'beach', 'harbor'], CRUISE: { PEOPLE: people, SAY: {},
    OFF: Object.fromEntries(Object.keys(people).map((id) => [id, [['m1', 'はい。', '是。']]])),
    TRIPS: [{ id: 't1', u: 'm1', title: 't', stops: [{ id: 's0', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines, bye: true }] }] } }), DATA).filter((p) => !/reply choices/.test(p)));
  assert.deepEqual(cr({ a: { from: 't1', name: 'A' }, b: { from: 't2', name: 'B' }, c: { from: 't5', name: 'C' } }), []);   // t2, t5: to come
  assert.deepEqual(cr({ b: { from: 'x2', name: 'B' } }), ['cruise']);   // no trip, nor one to come
  assert.deepEqual(cr({ b: { from: 't1x', name: 'B' } }), ['cruise']);
  assert.deepEqual(cr({ b: { from: 't2', name: 'B' } }, [['b', 'はい。', '是。']]), ['cruise']);   // on t1 before joining
});
test('a cruise line (or a reply, as the hero says it) moves a passenger aboard or the hero to [X, Y], one or a list of them', () => {
  const moved = (line) => kinds(check(town([ev()], { PLACES: ['town', 'beach', 'harbor'], CRUISE: { PEOPLE: { a: { from: 't1', name: 'A' } }, OFF: { a: [['m1', 'はい。', '是。']] }, SAY: {}, TRIPS: [{ id: 't1', u: 'm1', title: 't',
    stops: [{ id: 's0', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [line], bye: true }] }] } }), DATA).filter((p) => !/reply choices/.test(p)));
  const reply = (move) => ({ ask: '回答', opts: [['はい。', 1], ['いいえ。', 0, '不對']], pt: 'm1', move });
  assert.deepEqual(moved(['a', 'はい。', '是。', { move: ['a', [10, 60]] }]), []);
  assert.deepEqual(moved(['a', 'はい。', '是。', { move: [['hero', [10, 60]], ['a', [30, 60]]] }]), []);   // the two of them (t9's shrine steps)
  assert.deepEqual(moved(reply([['hero', [10, 60]], ['a', [30, 60]]])), []);   // as the hero's reply is said
  assert.deepEqual(moved(['a', 'はい。', '是。', { move: ['b', [10, 60]] }]), ['cruise']);   // no one aboard called b
  assert.deepEqual(moved(['a', 'はい。', '是。', { move: [['hero', [10]]] }]), ['cruise']);   // not [X, Y]
  assert.deepEqual(moved(reply(['zz', [10, 60]])), ['cruise']);
});
test('a cruise line sounds with a sound there is: a file, or one made in 82_sound.js — its name quoted when it has a dash', () => {
  const said = (snd) => kinds(check(town([ev()], { PLACES: ['town', 'beach', 'harbor'], CRUISE: { PEOPLE: {}, OFF: {}, SAY: {}, TRIPS: [{ id: 't1', u: 'm1', title: 't',
    stops: [{ id: 's0', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [['hero', 'はい。', '是。', { snd }]], bye: true }] }] } }), DATA).filter((p) => !/reply choices/.test(p)));
  assert.deepEqual(said('shutter'), []);   // made: shutter: (c, to, v)
  assert.deepEqual(said('door-chime'), []);   // made: 'door-chime': (c, to, v)
  assert.deepEqual(said('bus'), []);   // a file: sounds/bus-1.m4a
  assert.deepEqual(said('door-bell'), ['ref']);
});
test('a word at a meal about what is eaten there is said there only: an EAT line\'s fourth is { at: a place or places }', () => {
  const cr = (eat) => kinds(check(town([ev()], { PLACES: ['town', 'beach', 'harbor', 'izakaya'], CRUISE: { PEOPLE: { a: { from: 't1', name: 'A' } }, SAY: {}, OFF: { a: [['m1', 'はい。', '是。']] }, EAT: { a: eat },
    TRIPS: [{ id: 't1', u: 'm1', title: 't', stops: [{ id: 's0', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [], bye: true }] }] } }), DATA).filter((p) => !/reply choices/.test(p)));
  assert.deepEqual(cr([['m1', 'おいしい！', '好吃！'], ['m1', 'やきとり！', '烤雞肉串！', { at: 'izakaya' }], ['m1', 'ねえ。', '欸。', { at: ['izakaya', 'beach'] }]]), []);
  assert.deepEqual(cr([['m1', 'やきとり！', '烤雞肉串！', { at: 'moon' }]]), ['cruise']);   // no such place
  assert.deepEqual(cr([['m1', 'やきとり！', '烤雞肉串！', 'izakaya']]), ['cruise']);   // not { at }
  assert.deepEqual(cr([['m1', 'やきとり！', '烤雞肉串！', { at: 'izakaya', h: 'am' }]]), ['cruise']);   // nothing but where
});
test('a stall keeper (YATAI) speaks on a trip only at a stop where their stall stands — the 朝市\'s at a stop flagged market', () => {
  const said = (who, YATAI, stop = {}) => kinds(check(town([ev()], { PLACES: ['town', 'beach', 'harbor', 'oku'], YATAI, CRUISE: { PEOPLE: {}, OFF: {}, SAY: {}, TRIPS: [{ id: 't1', u: 'm1', title: 't',
    stops: [{ id: 's0', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [] }, Object.assign({ id: 's1', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [[who, 'はい。', '是。']], after: [[who, 'ええ。']] }, stop),
      { id: 's2', at: 'harbor', title: 't', hero: [0, 50], crowd: [40, 40], lines: [], bye: true }] }] } }), DATA).filter((p) => !/reply choices/.test(p)));   // the harbour, the stop, the harbour
  const look = { face: 'round' }, market = { sakanaya: { at: 'harbor', market: true, name: '魚屋のおじさん', look } }, chaya = { chaya: { at: 'oku', name: '茶屋のおかみ', look } };
  assert.deepEqual(said('sakanaya', market, { market: true }), []);   // the 朝市's fish man at a stop it stands for
  assert.deepEqual(said('sakanaya', market), ['cruise']);   // the harbour, but no market there then
  assert.deepEqual(said('chaya', chaya, { at: 'oku' }), []);   // 奥社's おかみ at 奥社
  assert.deepEqual(said('chaya', chaya), ['cruise']);   // not at the harbour
  assert.deepEqual(said('sakanaya', { sakanaya: { name: '魚屋のおじさん', look } }, { market: true }), ['cruise']);   // a keeper who says no place
  assert.deepEqual(said('miku', market), []);   // someone of the town (brought out)
  assert.deepEqual(said('sakanaya', undefined, { market: true }), ['ref']);   // no such keeper
  assert.deepEqual(said('nobody', market, { market: true }), ['ref']);
  assert.deepEqual(said('miku', { x: { at: 'moon', name: 'X', look } }), ['ref']);   // a stall at no place there is
  assert.deepEqual(said('miku', { x: { at: 'oku', market: true, name: 'X', look } }), ['menu']);   // the 朝市 is at the harbour
});
test('away after an event that exists; helps at a shop someone keeps', () => {
  const cast = (o) => ({ CAST: { miku: Object.assign({ name: '美玖', hours: [[7, 20, 'town', 'bakeryIn']] }, o), kenta: { name: '健太', shop: 'bakery', hours: [[5, 21, 'town', 'bakery']] } } });
  assert.deepEqual(check(town([ev()], cast({ away: 'e1', helps: 'bakery' })), DATA), []);
  assert.deepEqual(kinds(check(town([ev()], cast({ away: 'zz' })), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev()], cast({ helps: 'moon' })), DATA)), ['ref']);
});
test('湯の花温泉\'s lines (TOWN.ONSEN) are checked: the 観光案内所\'s at m7 — a bare kanji, an above-level word, a tourist no one is, a line with no Chinese, a kind it does not practise (2026-11-24)', () => {
  const annai = (o) => ({ ONSEN: { welcome: ['ようこそ！', '歡迎！'], bell: ['はい。', '是。'], annai: Object.assign({ spots: { a: ['{花|はな}', '{花|はな}', '花', ''] },
    ask: { q1: ['kenta', 'time', '{花|はな}は {食|た}べられますか。', '花可以吃嗎？'] }, reply: { r: [['はい、{食|た}べられます。', '可以。'], ['はい、{食|た}べたいです。', '「想吃」不是「可以吃」。']] },
    fun: { f: { who: 'miku', q: ['ねえ。', '欸。'], right: ['はい。', '是。'], wrong: [['いいえ。', '不對。']], after: ['わあ！', '哇！'] } },
    say: { who: 'miku', ok: [['いいね！', '不錯！']], end: ['おつかれ！', '辛苦了！'] }, hi: ['こんにちは。', '你好。'] }, o) } });
  assert.deepEqual(check(town([ev()], annai({})), DATA), []);
  assert.deepEqual(kinds(check(town([ev()], annai({ ask: { q1: ['kenta', 'time', '花は {食|た}べられますか。', '花可以吃嗎？'] } })), DATA)), ['bare-kanji']);
  assert.deepEqual(kinds(check(town([ev()], annai({ reply: { r: [['{経済|けいざい}です。', '經濟。']] } })), DATA)), ['level']);   // N3 in a reply at m7: gloss it
  assert.deepEqual(check(town([ev()], annai({ reply: { r: [['{経済|けいざい|經濟}です。', '經濟。']] } })), DATA), []);
  assert.deepEqual(kinds(check(town([ev()], annai({ ask: { q1: ['nobody', 'time', 'はい。', '是。'] } })), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev()], annai({ say: { who: 'miku', end: ['おつかれ！', ''] } })), DATA)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], annai({ ask: { q1: ['kenta', 'sing', 'はい。', '是。'] } })), DATA)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], annai({ fun: { f: { who: 'miku', ask: 'q9', q: ['ねえ。', '欸。'], after: ['わあ！', '哇！'] } } })), DATA)), ['ref']);
  assert.deepEqual(kinds(check(town([ev()], { ONSEN: { welcome: ['{経済|けいざい}へ！', '歡迎！'] } }), DATA)), ['level']);   // the welcome: from the first unit
});
test('仲居\'s lines (TOWN.ONSEN.nakai) are checked at m8: a bare kanji, an above-level word, a thing the room does not draw, a guest no one is, a wrong reply with no reason, a check with no why; a shift spot is one drawn (2026-11-24)', () => {
  const D8 = Object.assign({}, DATA, { UNITS: DATA.UNITS.concat([{ id: 'm8', lv: 'N4' }]) });
  const nk = (o) => ({ ONSEN: { nakai: Object.assign({ do: { a: ['tea', true, '{花|はな}を {食|た}べて おいて ください。', '先把花吃了。'] },
    check: { tea: { want: true, q: ['{花|はな}は ありますか。', '有花嗎？'], yes: ['はい、あります。', '有。'], no: ['いいえ、ありません。', '沒有。'], fact: ['有花。', '沒有花。'], then: ['じゃあ、おねがいします。', '那就拜託了。'],
      form: [['はい、ある。', 'いいえ、ない。'], '要說「あります」。'] } },
    guest: { tea: ['kenta', ['{花|はな}ですね。', '是花呢。'], ['はい。', '是的。'], [['いいえ。', '是花。', 'fact']], ['わあ。', '哇。']] },
    self: { tea: ['あら、もう ありますね。', '哎呀，已經有了。'] }, say: { who: 'miku', miss: ['ちがいます。', '不對。'], ok: [['はい。', '好。']] } }, o) } });
  assert.deepEqual(check(town([ev()], nk({})), D8), []);
  assert.deepEqual(kinds(check(town([ev()], nk({ do: { a: ['tea', true, '花を {食|た}べて おいて ください。', '先把花吃了。'] } })), D8)), ['bare-kanji']);
  assert.deepEqual(kinds(check(town([ev()], nk({ self: { tea: ['{経済|けいざい}ですね。', '經濟呢。'] } })), D8)), ['level']);   // N3 at m8: gloss it
  assert.deepEqual(kinds(check(town([ev()], nk({ do: { a: ['moon', true, 'はい。', '好。'] } })), D8)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], nk({ guest: { tea: ['nobody', ['はい。', '是。'], ['はい。', '是。'], [], ['わあ。', '哇。']] } })), D8)), ['ref']);
  assert.deepEqual(kinds(check(town([ev()], nk({ guest: { tea: ['kenta', ['はい。', '是。'], ['はい。', '是。'], [['いいえ。', '', 'fact']], ['わあ。', '哇。']] } })), D8)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], nk({ check: { tea: { want: true, q: ['はい？', '是？'], yes: ['はい。', '是。'], no: ['いいえ。', '不。'], then: ['じゃあ。', '那。'] } } })), D8)), ['onsen']);
  const shifted = (spot, job = 'nakai') => Object.assign(nk({}), { CAST: Object.assign({}, CAST, { miku: Object.assign({}, CAST.miku, { shift: [job, 'town', spot] }) }) });
  assert.deepEqual(check(town([ev()], shifted('bakery')), D8), []);
  assert.deepEqual(kinds(check(town([ev()], shifted('moon')), D8)), ['host']);
  // fix round 1 (M-7): a shift's job is one of WORK's; an instruction's value fits its thing (a futon 1–3, a cushion 1–4, on/off a
  // boolean); a check says what she wants (a boolean) and its wrong form both ways; she finds seen to only what she can; every line its 中文
  assert.deepEqual(kinds(check(town([ev()], shifted('bakery', 'moon')), D8)), ['host']);
  assert.deepEqual(check(town([ev()], nk({ do: { a: ['futon', 3, 'はい。', '好。'], b: ['zabuton', 4, 'はい。', '好。'], c: ['window', false, 'はい。', '好。'] } })), D8), []);
  for (const v of [4, 0, 1.5]) assert.deepEqual(kinds(check(town([ev()], nk({ do: { a: ['futon', v, 'はい。', '好。'] } })), D8)), ['onsen'], `futon ${v}`);
  assert.deepEqual(kinds(check(town([ev()], nk({ do: { a: ['zabuton', 5, 'はい。', '好。'] } })), D8)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], nk({ do: { a: ['window', 'yes', 'はい。', '好。'] } })), D8)), ['onsen']);
  const ck = (o) => nk({ check: { tea: Object.assign({ want: true, q: ['はい？', '是？'], yes: ['はい。', '是。'], no: ['いいえ。', '不。'], fact: ['有。', '沒有。'], then: ['じゃあ。', '那。'] }, o) } });
  assert.deepEqual(check(town([ev()], ck({})), D8), []);
  assert.deepEqual(kinds(check(town([ev()], ck({ want: undefined })), D8)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], ck({ want: 'yes' })), D8)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], ck({ form: [['はい、ある。'], '要說「あります」。'] })), D8)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], nk({ self: { tv: ['あら、もう けして ありますね。', '哎呀，已經關了。'] } })), D8)), ['onsen']);   // the TV: not one she finds seen to
  assert.deepEqual(kinds(check(town([ev()], nk({ do: { a: ['tea', true, 'はい。', ''] } })), D8)), ['onsen']);   // no 中文
  assert.deepEqual(kinds(check(town([ev()], nk({ guest: { tea: ['kenta', ['{花|はな}ですね。', ''], ['はい。', '是的。'], [['いいえ。', '是花。', 'fact']], ['わあ。', '哇。']] } })), D8)), ['onsen']);
});
test('おみやげ屋\'s lines (TOWN.ONSEN.miyage) are checked at m11: a bare kanji, an above-level word, a customer no one is, a kind it does not practise, a good wanted that is not on the shelves, a wrong reply with no reason, a two-step customer with no replies, a line with no Chinese, a price that is no number (2026-11-24)', () => {
  const D11 = Object.assign({}, DATA, { UNITS: DATA.UNITS.concat([{ id: 'm11', lv: 'N4' }]) });
  const A = { who: 'kenta', kind: 'got', line: ['{花|はな}を ください。', '請給我花。'], want: ['flower'] };
  const B = { who: 'miku', kind: 'reply', line: ['はこを ください。', '請給我盒子。'], want: ['box'], then: ['つつんで もらえますか。', '可以幫我包嗎？'], reply: 'wrap' };
  const my = (o, cust = {}) => ({ ONSEN: { miyage: Object.assign({ goods: [['flower', '{花|はな}', 300, 0, '花', '花'], ['box', 'はこ', 600, 6, 'はこ', '盒子']],
    cust: Object.assign({ a: A, b: B }, cust), reply: { wrap: [['はい、つつみますね。', '好的，我幫您包。'], [['はい、つつんで もらいます。', '是請別人包。']]] },
    why: { other: '不是這個。' }, say: { who: 'miku', start: ['さあ！', '好！'], pick: ['あれ？', '咦？'] }, hi: ['いらっしゃいませ。', '歡迎光臨。'] }, o) } });
  assert.deepEqual(check(town([ev()], my({})), D11), []);
  assert.deepEqual(kinds(check(town([ev()], my({}, { a: Object.assign({}, A, { line: ['花を ください。', '請給我花。'] }) })), D11)), ['bare-kanji']);
  assert.deepEqual(kinds(check(town([ev()], my({}, { a: Object.assign({}, A, { line: ['{経済|けいざい}を ください。', '經濟。'] }) })), D11)), ['level']);   // N3 at m11: gloss it
  assert.deepEqual(kinds(check(town([ev()], my({}, { a: Object.assign({}, A, { who: 'nobody' }) })), D11)), ['ref']);
  assert.deepEqual(kinds(check(town([ev()], my({}, { a: Object.assign({}, A, { kind: 'sing' }) })), D11)), ['onsen']);
  assert.deepEqual(kinds(check(town([ev()], my({}, { a: Object.assign({}, A, { want: ['moon'] }) })), D11)), ['onsen']);   // not on the shelves
  assert.deepEqual(kinds(check(town([ev()], my({ reply: { wrap: [['はい、つつみますね。', '好。'], [['はい、つつんで もらいます。', '']]] } })), D11)), ['onsen']);   // a wrong reply's reason
  assert.deepEqual(kinds(check(town([ev()], my({}, { b: Object.assign({}, B, { reply: undefined }) })), D11)), ['onsen']);   // a favour asked, no replies to it
  assert.deepEqual(kinds(check(town([ev()], my({}, { b: Object.assign({}, B, { then: ['つつんで もらえますか。', ''] }) })), D11)), ['onsen']);   // no 中文
  assert.deepEqual(kinds(check(town([ev()], my({ goods: [['flower', '{花|はな}', 'three', 0, '花', '花'], ['box', 'はこ', 600, 6, 'はこ', '盒子']] })), D11)), ['onsen']);
});
test('おみやげ屋 (fix round 1, M-7): with the drawings given (pics) a good with none is caught; a customer who is someone but has no voice (CAST_VOICE, read from js/80_tts.js) is caught', () => {
  const D11 = Object.assign({}, DATA, { UNITS: DATA.UNITS.concat([{ id: 'm11', lv: 'N4' }]) });
  const A = { who: 'kenta', kind: 'got', line: ['{花|はな}を ください。', '請給我花。'], want: ['flower'] };
  const my = (o, cust = {}) => ({ ONSEN: { miyage: Object.assign({ goods: [['flower', '{花|はな}', 300, 0, '花', '花'], ['box', 'はこ', 600, 6, 'はこ', '盒子']],
    cust: Object.assign({ a: A }, cust), reply: {}, why: { other: '不是這個。' }, say: { who: 'miku', start: ['さあ！', '好！'] } }, o) } });
  const pics = new Set(['花', 'はこ']);
  assert.deepEqual(check(town([ev()], my({})), D11, { pics }), []);
  assert.deepEqual(kinds(check(town([ev()], my({ goods: [['flower', '{花|はな}', 300, 0, '花', '花'], ['box', 'はこ', 600, 6, 'なし', '盒子']] })), D11, { pics })), ['menu']);   // no drawing なし
  const quiet = Object.assign(my({}, { a: Object.assign({}, A, { who: 'quiet' }) }), { CAST: Object.assign({}, CAST, { quiet: { name: '靜', hours: [] } }) });
  assert.deepEqual(kinds(check(town([ev()], quiet), D11)), ['onsen']);   // someone (in CAST), no voice
});
test('フロント\'s lines (TOWN.ONSEN.front) are checked at m15: a bare kanji, an above-level word, a guest no one is, a wrong reply that turns no way (self, guest, thing, fact) or has no reason, a dinner time the book has not, a line with no Chinese; a guest of a job (TOWN.GUESTS) has a name, a look and a voice and is no one else (2026-11-24)', () => {
  const D15 = Object.assign({}, DATA, { UNITS: DATA.UNITS.concat([{ id: 'm15', lv: 'N4' }, { id: 'm16', lv: 'N4' }]) });
  const L = (ja) => [ja, '中文'];
  const P = { name: ['美玖', 'みく'], in: L('{美玖|みく}です。'), ebi: L('えびは？'), when: L('なんじ？'), late: L('まだ。'), dinner: [18, L('はい。')], bday: L('わあ！') };
  const RIGHT = [L('はい、ございます。'), [['はい、いらっしゃいます。', '浴衣是東西。', 'thing'], ['はい、おります。', '浴衣是東西。', 'thing']]];
  const LOOK = { face: 'mochi', skin: '#e8bd98' };
  const fr = (o = {}, top = {}) => Object.assign({ ONSEN: { front: Object.assign({ named: { miku: P }, like: { miku: [['美玖', 'みく']] }, memo: { ebi: L('えびが だめ') },
    rooms: [['sakura', '花', 'はな', '花', '{花|はな}の へや']], room: L('{P}、{R}です。'), times: [[18, 'ろくじ', '六點']],
    ask: { a: { who: 'kenta', kind: 'request', line: L('{花|はな}は ありますか。'), reply: 'r' } }, reply: { r: RIGHT },
    fun: { s: { who: 'rikishi', kind: 'request', line: L('すみません。'), reply: RIGHT, after: L('ごっつぁんです！') } },
    bday: L('おめでとう ございます。'), tip: 50, tipName: '心付け', keyWhy: '看台帳。', hi: { in: L('いらっしゃいませ。') }, ok: L('かしこまりました。'), thanks: L('どうも。'),
    say: Object.assign({ who: 'kenta', ok: [L('けっこう。')] }, ...['start', 'self', 'guest', 'thing', 'fact', 'key', 'lost', 'end', 'all'].map((k) => ({ [k]: L('はい。') }))) }, o) },
    GUESTS: { rikishi: { name: 'おすもうさん', look: LOOK } } }, top);
  assert.deepEqual(check(town([ev()], fr()), D15), []);
  assert.deepEqual(kinds(check(town([ev()], fr({ ask: { a: { who: 'kenta', kind: 'request', line: L('花は ありますか。'), reply: 'r' } } })), D15)), ['bare-kanji']);
  assert.deepEqual(kinds(check(town([ev()], fr({ ask: { a: { who: 'kenta', kind: 'request', line: L('{経済|けいざい}は？'), reply: 'r' } } })), D15)), ['level']);   // N3 at m15: gloss it
  assert.deepEqual(kinds(check(town([ev()], fr({ ask: { a: { who: 'nobody', kind: 'request', line: L('はい。'), reply: 'r' } } })), D15)), ['ref']);
  assert.deepEqual(kinds(check(town([ev()], fr({ ask: { a: { who: 'kenta', kind: 'sing', line: L('はい。'), reply: 'r' } } })), D15)), ['onsen']);   // a kind it does not practise
  assert.deepEqual(kinds(check(town([ev()], fr({ ask: { a: { who: 'kenta', kind: 'request', line: L('はい。'), reply: 'none' } } })), D15)), ['ref']);   // no such replies
  assert.deepEqual(kinds(check(town([ev()], fr({ reply: { r: [L('はい。'), [['いいえ。', '不對。', 'rude']]] } })), D15)), ['onsen']);   // turns no way
  assert.deepEqual(kinds(check(town([ev()], fr({ reply: { r: [L('はい。'), [['いいえ。', '', 'self']]] } })), D15)), ['onsen']);   // no reason
  assert.deepEqual(kinds(check(town([ev()], fr({ named: { miku: Object.assign({}, P, { dinner: [17, L('はい。')] }) } })), D15)), ['onsen']);   // a time the book has not
  assert.deepEqual(kinds(check(town([ev()], fr({ named: { miku: Object.assign({}, P, { ebi: ['えびは？', ''] }) } })), D15)), ['onsen']);   // no 中文
  assert.deepEqual(kinds(check(town([ev()], fr({ named: { miku: Object.assign({}, P, { in: ['はい。', '是。', ['m99', 'はい。', '是。']] }) } })), D15)), ['ref']);   // a later wording's unit
  assert.deepEqual(kinds(check(town([ev()], fr({}, { GUESTS: { rikishi: { name: 'おすもうさん' } } })), D15)), ['onsen']);   // a guest with no look
  assert.deepEqual(kinds(check(town([ev()], fr({}, { GUESTS: { rikishi: { name: 'おすもうさん', look: LOOK }, miku: { name: '美玖', look: LOOK } } })), D15)), ['ref']);   // someone of the town's
  assert.deepEqual(kinds(check(town([ev()], fr({ fun: { s: { who: 'sumo', kind: 'request', line: L('はい。'), reply: RIGHT, after: L('はい。') } } }, { GUESTS: { sumo: { name: 'おすもうさん', look: LOOK } } })), D15)), ['onsen']);   // no voice
});
test('フロント (fix round 1, M-5): 佐藤 has a word for each way a reply is wrong (self, guest, thing, fact) and for a wrong key, 道山, the start, ok, the end and all; a near name has its reading and is like a named guest; a named guest has a reading; the key\'s why and the tip\'s name are there', () => {
  const D15 = Object.assign({}, DATA, { UNITS: DATA.UNITS.concat([{ id: 'm15', lv: 'N4' }, { id: 'm16', lv: 'N4' }]) });
  const L = (ja) => [ja, '中文'], SAY = Object.assign({ who: 'kenta', ok: [L('けっこう。')] }, ...['start', 'self', 'guest', 'thing', 'fact', 'key', 'lost', 'end', 'all'].map((k) => ({ [k]: L('はい。') })));
  const P = { name: ['美玖', 'みく'], in: L('{美玖|みく}です。'), ebi: L('えびは？'), when: L('なんじ？'), late: L('まだ。'), dinner: [18, L('はい。')], bday: L('わあ！') };
  const RIGHT = [L('はい、ございます。'), [['はい、いらっしゃいます。', '浴衣是東西。', 'thing'], ['はい、おります。', '浴衣是東西。', 'thing']]];
  const fr = (o = {}) => ({ ONSEN: { front: Object.assign({ named: { miku: P }, like: { miku: [['美玖', 'みく']] }, memo: { ebi: L('えびが だめ') }, rooms: [['sakura', '花', 'はな', '花', '{花|はな}の へや']],
    room: L('{P}、{R}です。'), times: [[18, 'ろくじ', '六點']], ask: { a: { who: 'kenta', kind: 'request', line: L('{花|はな}は ありますか。'), reply: 'r' } }, reply: { r: RIGHT }, fun: {},
    bday: L('おめでとう ございます。'), tip: 50, tipName: '心付け', keyWhy: '看台帳。', say: SAY, hi: { in: L('いらっしゃいませ。') }, ok: L('かしこまりました。'), thanks: L('どうも。') }, o) } });
  const town2 = (o) => town([ev()], fr(o));
  assert.deepEqual(check(town2({}), D15), []);
  for (const k of ['self', 'guest', 'thing', 'fact', 'key', 'lost', 'start', 'end', 'all']) {
    const say = Object.assign({}, SAY); delete say[k]; assert.deepEqual(kinds(check(town2({ say }), D15)), ['onsen'], `no ${k}`);
  }
  assert.deepEqual(kinds(check(town2({ say: Object.assign({}, SAY, { ok: [] }) }), D15)), ['onsen'], 'no ok');
  assert.deepEqual(kinds(check(town2({ like: { miku: [['美玖']] } }), D15)), ['onsen']);   // a near name with no reading
  assert.deepEqual(kinds(check(town2({ like: { nobody: [['美玖', 'みく']] } }), D15)), ['ref']);   // like no named guest
  assert.deepEqual(kinds(check(town2({ named: { miku: Object.assign({}, P, { name: ['美玖'] }) } }), D15)), ['onsen']);   // a named guest with no reading
  assert.deepEqual(kinds(check(town2({ keyWhy: '' }), D15)), ['onsen']);
  assert.deepEqual(kinds(check(town2({ tipName: undefined }), D15)), ['onsen']);
  assert.deepEqual(kinds(check(town2({ rooms: [['sakura', '花', 'はな', '花', '花の間']] }), D15)), ['bare-kanji']);   // a room as said, its kanji marked
});
// the cruise plan's ruling 6 (parked 18 of the final fix; the user: no decoy may pass for the answer): with furigana hidden (全部隱藏) a
// reply reads as its kanji — no wrong option may then read the same as a right one (m7-3's {来|き}られる and m9-2's {来|き}よう／{来|く}よう
// were 来られる, 来よう: the answer's own look)
test('no wrong reply reads the same as the right one with the furigana hidden: the events and the cruise trips', () => {
  const T = loadTown(), shown = (s) => s.replace(/\{([^|}]+)\|[^}]+\}/g, '$1').replace(/\s+/g, ''), sets = [];
  const of = (where, ls) => (ls || []).forEach((l) => { if (!Array.isArray(l) && l.opts) sets.push([where, l.opts]); });
  T.EVENTS.forEach((e) => { of(e.id, e.lines); if (e.met) of(e.id + '.met', e.met.head); });
  T.CRUISE.TRIPS.forEach((t) => t.stops.forEach((s) => of(`${t.id}.${s.id}`, s.lines)));
  const bad = sets.filter(([, opts]) => { const right = opts.filter((o) => o[1]).map((o) => shown(o[0])); return opts.some((o) => !o[1] && right.includes(shown(o[0]))); }).map(([id]) => id);
  assert.ok(sets.length > 300, String(sets.length));
  assert.deepEqual(bad, []);
});
// parked 6 of the final fix (Task 6's re-review): the おみやげ屋's shift can always be made — check-events tries every mix of kinds a shift
// may ask for (MIYAGE.make's PLAIN and ONCE, read from js/71y_miyage.js) against the customers: with no one unable to choose (taste),
// or with every coin-spender one person, it says so
test('おみやげ屋: every shift make() may ask for has ten customers of ten people (opts.shifts), else it is caught', () => {
  const D = require('../scripts/data-file').load(), T = loadTown(), cust = T.ONSEN.miyage.cust;
  const without = (f) => { const t = loadTown(); t.ONSEN.miyage.cust = Object.fromEntries(Object.entries(cust).filter(([id, c]) => !f(id, c))); return t; };
  const shift = (t) => check(t, D, { shifts: true }).filter((p) => p.includes('miyage shift'));
  assert.deepEqual(shift(T), []);
  assert.ok(shift(without((id, c) => c.kind === 'taste')).length > 0);   // no one to taste first
  const one = loadTown(), b = Object.values(one.ONSEN.miyage.cust).filter((c) => c.kind === 'budget'), r = Object.values(one.ONSEN.miyage.cust).filter((c) => c.kind === 'reply');
  b.concat(r).forEach((c) => { c.who = b[0].who; });   // the coin's and the favour's customers all one person: never two of them in a shift
  assert.ok(shift(one).length > 0);
});
test('健二\'s boat (FERRY): its lines are checked as an event\'s, who sails waits on a spot drawn, after names a trip or one still to be written', () => {
  const F = { who: 'miku', after: 't2', ask: ['いくか？', '要去嗎？'], back: ['かえるか？', '要回去嗎？'], go: ['{花|はな}。', '花。'], fine: ['そうか。', '這樣啊。'],
    waits: ['おう。', '嗯。'], yes: ['はい。', '好。'], no: ['いいえ。', '不。'], notYet: ['まだ。', '還沒。'] };
  const ferry = (f, fy = ['beach', 'boat']) => check(town([ev()], { CAST: Object.assign({}, CAST, { miku: Object.assign({}, CAST.miku, { ferry: fy }) }), SPOTS: Object.assign({}, SPOTS, { beach: { boat: {} } }), FERRY: f }), DATA);
  assert.deepEqual(ferry(F), []);   // t2: one still to be written (no trips yet), its unit m2
  assert.deepEqual(kinds(ferry(Object.assign({}, F, { go: ['乗れ。', '上船吧。'] }))), ['bare-kanji']);   // a kanji left unmarked
  assert.deepEqual(kinds(ferry(Object.assign({}, F, { waits: ['{経済|けいざい}。', '經濟。'] }))), ['level']);   // above the trip's unit, not glossed
  assert.deepEqual(kinds(ferry(Object.assign({}, F, { fine: ['そうか。'] }))), ['ferry']);   // no Chinese
  assert.deepEqual(kinds(ferry(Object.assign({}, F, { who: 'nobody' }))), ['ref']);
  assert.deepEqual(kinds(ferry(Object.assign({}, F, { after: 'x9' }))), ['ferry']);   // no trip, nor one to come
  assert.deepEqual(kinds(ferry(F, ['beach', 'pier'])), ['ferry']);   // no such spot there
  assert.deepEqual(kinds(ferry(F, ['island', 'boat'])), ['ferry']);   // a place not drawn
});
// 嚕貓 v2 (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §1.6, §5): the card says nothing aloud; what it
// shows is unvoiced text, [Japanese, 中文] — the thirteen cats' names, §1.6's pops (the cats' sounds and doings), the eleven parts' names
// and the kinds — each well-formed: every kanji marked with a reading in kana (nothing of a mark left over), a word past the first unit
// glossed, its Chinese there, no 〜 in the Japanese
const NADE_NAMES = ['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3', 'minato', 'sento', 'kominkan', 'yudori'];
const NADE_POPS = ['goro', 'uttori', 'fumi', 'suri', 'goron', 'kunkun', 'kushun', 'pero', 'piku', 'puni', 'sa', 'peshi', 'kapu', 'keri', 'patan', 'fuwaa', 'suya', 'tsun', 'pui', 'suta', 'nya', 'mya', 'koten', 'chirin', 'nuku', 'fuwa', 'furi', 'shu', 'suka', 'pashi', 'kapukapu', 'perope', 'perori', 'kyoton', 'jiito', 'pyon', 'suppori', 'hyokko', 'mugyu', 'korokoro', 'paku', 'poto', 'biku', 'flop', 'gari', 'kaki', 'picha'];
const NADE_PARTS = ['head', 'ear', 'cheek', 'chin', 'nose', 'back', 'chest', 'paw', 'pads', 'belly', 'tail'];
test('嚕貓 v2 (NADE): names, pops and parts are unvoiced text, well-formed — kanji marked, readings in kana, Chinese there, no 〜; every one there; no say', () => {
  const of = (ks, l) => Object.fromEntries(ks.map((k) => [k, l]));
  const name = of(NADE_NAMES, ['たま', '小玉']), pop = of(NADE_POPS, ['ニャー', '喵～']), part = of(NADE_PARTS, ['{花|はな}', '花']), kind = { kuro: ['{黒猫|くろねこ|黑貓}', '黑貓'] };
  const nade = (o) => check(town([ev()], { NADE: Object.assign({ name, pop, part, kind }, o) }), DATA);
  const one = (g, k, l) => nade({ [g]: Object.assign({}, { name, pop, part, kind }[g], { [k]: l }) });
  const less = (g, k) => { const o = Object.assign({}, { name, pop, part }[g]); delete o[k]; return nade({ [g]: o }); };
  assert.deepEqual(nade({}), []);   // its 中文 may have a ～ (喵～): the rule is the Japanese side's
  assert.deepEqual(kinds(one('name', 'tora', ['大吉', '大吉'])), ['bare-kanji']);
  assert.deepEqual(kinds(one('part', 'nose', ['{経済|けいざい}', '經濟'])), ['level']);   // past the first unit, not glossed
  assert.deepEqual(kinds(one('kind', 'kuro', ['{黒猫|くろねこ}', '黑貓'])), ['unknown']);   // not in the course, not glossed
  assert.deepEqual(kinds(one('pop', 'nya', ['ニャー〜', '喵～'])), ['nade']);   // a 〜 in the Japanese
  assert.deepEqual(kinds(one('pop', 'goro', ['ゴロゴロ'])), ['nade']);   // no Chinese
  assert.deepEqual(kinds(one('name', 'shiro', ['おもち', ''])), ['nade']);
  assert.deepEqual(kinds(one('part', 'nose', ['{花|hana}', '花'])), ['nade']);   // a reading not in kana
  assert.deepEqual(kinds(one('part', 'head', ['あたま}', '頭'])), ['nade']);   // what is left of a mark
  for (const [g, ks] of [['name', NADE_NAMES], ['pop', NADE_POPS], ['part', NADE_PARTS]]) for (const k of ks) assert.deepEqual(kinds(less(g, k)), ['nade'], `${g} ${k}`);   // every one there
  assert.deepEqual(kinds(nade({ say: { open: [['かわいい！', '好可愛！']] } })), ['nade']);   // the hero's lines are gone (spec §1.1)
});
test('嚕貓 v2 (NADE): events.js has its names, pops and parts, the 公民館 cat\'s 茶白 and no say; talkLines() reads nothing of it', () => {
  const N = loadTown().NADE, fs = require('fs'), path = require('path');
  assert.equal(N.say, undefined);
  assert.deepEqual(Object.keys(N.name).sort(), [...NADE_NAMES].sort());
  assert.deepEqual(Object.keys(N.pop).sort(), [...NADE_POPS].sort());
  assert.deepEqual(Object.keys(N.part).sort(), [...NADE_PARTS].sort());
  assert.deepEqual([N.name.tora, N.name.kuro, N.name.minato, N.name.ko3, N.name.kominkan, N.name.yudori], [['だいきち', '大吉'], ['クロ', '小黑'], ['しお', '小鹽'], ['ぶち', '小斑'], ['ちゃちゃ', '茶茶'], ['なつ', '小夏']]);
  assert.deepEqual([N.pop.fumi, N.pop.nya, N.pop.puni], [['ふみふみ', '踩奶'], ['ニャー', '喵～'], ['ぷにぷに', '軟Q軟Q']]);   // ふみふみ in hiragana (C19)
  assert.deepEqual([N.part.head, N.part.ear, N.part.nose, N.part.paw, N.part.pads], [['あたま', '頭'], ['みみ', '耳朵'], ['{鼻|はな}', '鼻子'], ['まえあし', '前腳'], ['にくきゅう', '肉球']]);
  assert.equal(N.kind.chashiro[1], '橘白貓');
  const src = fs.readFileSync(path.join(__dirname, '..', 'js', '71c_town.js'), 'utf8'), body = (/\nfunction talkLines\(\) \{([\s\S]*?)\n\}/.exec(src) || [])[1];
  assert.ok(body && body.includes('CRUISE.lines(add)'), 'talkLines() not found');   // found (so this can fail)
  assert.ok(!/NADE/.test(body), 'talkLines() still reads NADE');
});

// ねこの会's stall (TOWN.NK, 2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md): the data as the spec has it
const NK_CATS = { tora: ['zabuton', 'jarashi', 'still10'], mike: ['ball', 'brush', null], kuro: ['ball', null, 'fetch3'], shiro: ['brush', 'ball', 'brush2'], chatora: ['oyatsu', 'hako', null], hai: ['hako', 'jarashi', null],
  ko1: ['jarashi', 'zabuton', 'pounce5'], ko2: ['hako', 'brush', 'peek3'], ko3: [null, null, 'all6'], minato: ['oyatsu', null, null], sento: ['zabuton', null, null], kominkan: ['ball', null, null], yudori: ['brush', null, null] };
const ISLAND = ['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3'];
test('TOWN.NK (spec §3.1, §4.3): the six goods and their prices, the cats table exactly, two hints for each of the 13 cats', () => {
  const T = loadTown(), K = T.NK;
  assert.deepEqual(K.goods.map((g) => [g[0], g[3], g[4]]), [['oyatsu', 100, 'used'], ['jarashi', 300, 'kept'], ['brush', 500, 'kept'], ['hako', 200, 'kept'], ['zabuton', 800, 'kept'], ['ball', 300, 'kept']]);
  assert.deepEqual(K.goods.map((g) => g[2]), ['貓之會的零食', '逗貓棒', '梳子', '紙箱', '坐墊', '鈴鐺球']);
  assert.deepEqual(Object.fromEntries(Object.entries(K.cats).map(([id, c]) => [id, [c.fav, c.hate, c.cond]])), NK_CATS);
  assert.deepEqual(Object.keys(K.hints).sort(), Object.keys(NK_CATS).sort());
  Object.values(K.hints).forEach((h) => { assert.equal(h.length, 2); h.forEach((l) => assert.ok(l[0] && l[1])); });
  assert.deepEqual(K.hints.tora[0], ['だいきちは いつも はこの {上|うえ}で ねて いますね。ふかふかの ものが すきなんですよ。', 'だいきち總是在箱子上睡覺吧。牠喜歡軟綿綿的東西喔。']);
  assert.equal(K.intro.length, 9);
  ['leave', 'take', 'hero'].forEach((k) => { assert.deepEqual(Object.keys(K.adopt[k]).sort(), [...ISLAND].sort(), k); Object.values(K.adopt[k]).forEach((l) => assert.ok(l[0] && l[1])); });
  assert.equal(K.adopt.full.length, 3);
  assert.deepEqual(K.adopt.leave.tora, ['だいきち、あなたから はなれませんね。', '大吉離不開你呢。']);
  assert.deepEqual(K.adopt.hero.mike, ['ミケ、いっしょに {帰|かえ}ろう。', '小三花，一起回家吧。']);
  assert.deepEqual(K.label, { paw: ['なかよし', '感情變好了'], last: ['だいすき', '最喜歡你了'], today: ['また あした', '爪印一天一個，明天再來'], more: ['あと すこし', '還差一步，看看手帳'] });   // (today, more: why no paw came — the screen review round 2)
  assert.deepEqual(K.adopt.lives, ['うちの {庭|にわ}で くらします。', '牠會住在你家的院子。']);   // the family card: where it will live (the screen review round 2)
  assert.ok(K.order.any[0].includes('{N}') && K.price[0].includes('{P}') && K.price[1].includes('{Z}') && K.adopt.family[0].includes('{N}'));
});
test('TOWN.NK, the cast: 健二 at the harbour 10–21 and the izakaya 21–23, みお at the stall 10–21 with a voice; the new pops and the island\'s stall spot', () => {
  const T = loadTown();
  assert.deepEqual(T.CAST.kenji.hours, [[5, 10, 'beach', 'shore'], [10, 21, 'harbor', 'net'], [21, 23, 'izakaya', 'seat1']]);
  assert.deepEqual(T.CAST.mio.hours, [[10, 21, 'nekojima', 'stall']]);
  assert.equal(T.CAST.mio.name, '藤井 みお'); assert.equal(T.CAST.mio.role, 'ねこの会'); assert.ok(T.CAST.mio.look && T.CAST.mio.bio.length === 2);
  assert.ok(T.SPOTS.nekojima.stall && Number.isFinite(T.SPOTS.nekojima.stall.X));
  assert.deepEqual(loadTown().NADE.pop.fuwa, ['ふわふわ', '蓬鬆']);   // the brush's ふわふわ is the existing key
  const voices = require('fs').readFileSync(require('path').join(__dirname, '..', 'js', '80_tts.js'), 'utf8'), vs = [...voices.matchAll(/\b(\w+): \['(\w+(?:-\w)?)', ([\d.]+)(?:, (-?\d+), (-?\d+))?\]/g)].map((m) => `${m[2]} ${m[3]} ${m[4] || ''} ${m[5] || ''}`);
  const mio = vs[[...voices.matchAll(/\b(\w+): \['(\w+(?:-\w)?)', ([\d.]+)(?:, (-?\d+), (-?\d+))?\]/g)].findIndex((m) => m[1] === 'mio')];
  assert.ok(mio && vs.filter((v) => v === mio).length === 1, 'mio has a voice and pace no one else has');   // CAST_VOICE read from js/80_tts.js
});
test('TOWN.NK checks (scripts/check-events.js): a good with a price that is not whole yen, a cat table with an unknown good or condition, a line with no Chinese or a bare kanji, a missing hint and a missing voice are caught', () => {
  const real = loadTown(), good = () => JSON.parse(JSON.stringify(real.NK));
  const run = (f) => { const NK = good(); f(NK); return check(Object.assign({}, real, { NK }), require('../scripts/data-file').load()).filter((p) => /^nk:|^bare-kanji: nk|^level: nk|^unknown: nk/.test(p)); };
  assert.deepEqual(run(() => {}), []);
  assert.equal(run((N) => { N.goods[1][3] = 300.5; }).length, 1);
  assert.equal(run((N) => { N.goods[0][3] = 0; }).length, 1);
  assert.equal(run((N) => { N.goods[2][4] = 'bought'; }).length, 1);
  assert.equal(run((N) => { N.cats.tora.fav = 'sofa'; }).length, 1);
  assert.equal(run((N) => { N.cats.mike.hate = 'bell'; }).length, 1);
  assert.equal(run((N) => { N.cats.kuro.cond = 'sing9'; }).length, 1);
  assert.equal(run((N) => { N.cats.zzz = { fav: null, hate: null, cond: null }; }).length, 1);   // not a NADE cat
  assert.equal(run((N) => { delete N.cats.yudori; }).length, 1);
  assert.equal(run((N) => { N.hello = ['いらっしゃい！', '']; }).length, 1);
  assert.equal(run((N) => { N.byeLine = ['また来て。', 'x']; }).length, 1);
  assert.equal(run((N) => { N.hints.tora.pop(); }).length, 1);
  assert.equal(run((N) => { delete N.adopt.take.ko3; }).length >= 1, true);
  assert.equal(run((N) => { N.price[0] = 'はい、です。'; }).length, 1);
  assert.equal(run((N) => { N.order.any[0] = 'を ください。'; }).length, 1);
  // the screen review round 2: the card's words why no paw came (label today, more) and the family card's line where the cat will live
  // (adopt.lives) — each there, [Japanese, 中文], its kanji marked
  assert.equal(run((N) => { delete N.label.today; }).length, 1);
  assert.equal(run((N) => { N.label.more = ['あと すこし', '']; }).length, 1);
  assert.equal(run((N) => { delete N.adopt.lives; }).length, 1);
  assert.equal(run((N) => { N.adopt.lives = ['うちの 庭で くらします。', '牠會住在你家的院子。']; }).length, 1);   // 庭 bare
});
test('TOWN.NK: a voiced line opens with no exclamation followed by 、 ！ or … (お、 あっ！ ほら…) — answer words (はい、 うん、 ええ、) are fine, and the unvoiced (a good\'s name, the family card, the card\'s words) are not checked for it (2026-12-03, the final review: ruling R19)', () => {
  const real = loadTown(), D = require('../scripts/data-file').load();
  const run = (f) => { const NK = JSON.parse(JSON.stringify(real.NK)); f(NK); return check(Object.assign({}, real, { NK }), D).filter((p) => /^nk:/.test(p)); };
  assert.deepEqual(real.NK.adopt.kenji, ['その ねこ、ついて きたぞ。', '那隻貓跟過來了。']);   // R19: 健二's line without its 「お、」, nor its Chinese's 「喔，」
  assert.deepEqual(run(() => {}), []);
  assert.deepEqual(run((N) => { N.adopt.kenji[0] = 'お、その ねこ、ついて きたぞ。'; }), ['nk: nk adopt kenji: a voiced line opens with an exclamation: お、その ねこ、ついて きたぞ。']);   // the line as it was
  // each on a line of its own (one check a batch): みお's hints, the hero's own word to each cat
  const cats = Object.keys(real.NK.hints), mine = Object.keys(real.NK.adopt.hero), on = (N, i) => (i < cats.length ? N.hints[cats[i]][0] : N.adopt.hero[mine[i - cats.length]]);
  const EX = ['お、', 'あ、', 'え！', 'ああ、', 'おお！', 'ほら、', 'ねえ、', 'まあ、', 'さあ、', 'わあ！', 'へえ…', 'あら、', 'おや、', 'よし、', 'あっ！', 'おっ、', 'えー、', '{良|よ}し、'];   // the last read as said
  const caught = run((N) => EX.forEach((x, i) => { const l = on(N, i); l[0] = x + l[0]; }));
  assert.deepEqual(caught.map((p) => EX.find((x, i) => p.endsWith(`exclamation: ${x}${on(real.NK, i)[0]}`))), EX, caught.join('\n'));   // each caught, once
  const FINE = ['はい、', 'うん、', 'ええ、', 'こんにちは！ ', 'おもち、', 'あずきは ', 'おやつは '];   // answer words, a greeting, a cat's name, a word
  assert.deepEqual(run((N) => FINE.forEach((x, i) => { const l = on(N, i); l[0] = x + l[0]; })), []);
  assert.deepEqual(run((N) => { N.label.paw[0] = 'わあ！ なかよし'; N.adopt.family[0] = 'わあ、{N}が {家族|かぞく}に なりました！'; N.goods[5][1] = 'おお、ボール'; }), []);   // unvoiced: shown, not said
});
