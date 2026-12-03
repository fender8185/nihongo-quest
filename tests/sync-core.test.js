const test = require('node:test'); const assert = require('node:assert/strict');
const C = require('../sync-core.js');
const base = () => ({ v: 3, updatedAt: '2026-10-24T01:00:00.000Z',
  aiConfig: { provider: 'gemini', geminiKey: 'g1', openaiKey: 'o1' },
  ttsConfig: { deepgramKey: 'd1', openaiKey: 'o2' }, srs: { a: 1 } });

test('stripSecrets removes the device-local AI and TTS configs entirely and does not mutate input', () => {
  const s = base(); s.aiConfig.openaiUrl = 'http://evil.example'; const out = C.stripSecrets(s);
  assert.equal(out.aiConfig, null); assert.equal(out.ttsConfig, null);
  assert.deepEqual(out.srs, { a: 1 }); assert.equal(out.v, 3);
  assert.equal(s.aiConfig.geminiKey, 'g1'); assert.equal(s.aiConfig.openaiUrl, 'http://evil.example');
});
test('stripSecrets tolerates null configs', () => {
  const out = C.stripSecrets({ v: 3, aiConfig: null, ttsConfig: null });
  assert.equal(out.aiConfig, null); assert.equal(out.ttsConfig, null);
});
test('keepLocalSecrets always prefers the local AI/TTS configs over whatever the cloud carries', () => {
  const inc = base(); inc.aiConfig = { provider: 'openai', openaiUrl: 'http://evil.example', openaiKey: '' }; inc.settings = { dailyGoal: 9 };
  const out = C.keepLocalSecrets(inc, base());
  assert.deepEqual(out.aiConfig, base().aiConfig); assert.deepEqual(out.ttsConfig, base().ttsConfig);
  assert.equal(out.settings.dailyGoal, 9, 'non-local fields come from incoming');
  assert.equal(inc.aiConfig.openaiUrl, 'http://evil.example', 'input not mutated');
});
test('keepLocalSecrets with null local keeps incoming; with null incoming configs uses local', () => {
  assert.equal(C.keepLocalSecrets(base(), null).aiConfig.geminiKey, 'g1');
  const out = C.keepLocalSecrets({ v: 3, aiConfig: null, ttsConfig: null }, base());
  assert.equal(out.aiConfig.geminiKey, 'g1'); assert.equal(out.ttsConfig.deepgramKey, 'd1');
  const none = C.keepLocalSecrets({ v: 3 }, { v: 3, aiConfig: null, ttsConfig: null });
  assert.equal(none.aiConfig, undefined);
});
test('buildPushPayload', () => {
  const p = C.buildPushPayload(base(), 'dev-1');
  assert.deepEqual(Object.keys(p).sort(), ['device_id', 'state', 'updated_at']);
  assert.equal(p.updated_at, '2026-10-24T01:00:00.000Z'); assert.equal(p.device_id, 'dev-1');
});
test('normalizeEmail', () => { assert.equal(C.normalizeEmail('  Foo@Example.COM '), 'foo@example.com'); });
test('isEmptyProgress is true only when srs, dailyLogs and examHistory are all empty', () => {
  assert.equal(C.isEmptyProgress({ v: 3 }), true);
  assert.equal(C.isEmptyProgress({ v: 3, srs: {}, vocab: [], dailyLogs: {}, examHistory: [] }), true);
  assert.equal(C.isEmptyProgress({ v: 3, srs: { a: {} } }), false);
  assert.equal(C.isEmptyProgress({ v: 3, vocab: [{}] }), true, 'custom cards are gone (1.0.34): an old copy holding only them has no progress');
  assert.equal(C.isEmptyProgress({ v: 3, dailyLogs: { '2026-10-24': {} } }), false);
  assert.equal(C.isEmptyProgress(null), true);
});

test('sameStamp compares timestamps by instant, not by spelling', () => {
  assert.equal(C.sameStamp('2026-10-26T03:00:00.123Z', '2026-10-26T03:00:00.123+00:00'), true);
  assert.equal(C.sameStamp('2026-10-26T03:00:00.123Z', '2026-10-26T03:00:00.124Z'), false);
  assert.equal(C.sameStamp(null, '2026-10-26T03:00:00.123Z'), false);
  assert.equal(C.sameStamp(null, null), false);
});
test('pullDecision: no cloud row → push', () => {
  assert.equal(C.pullDecision({ everSynced: true, pendingSync: false, lastPulledUpdatedAt: 'x' }, { updatedAt: '2026' }, null), 'push');
  assert.equal(C.pullDecision({ everSynced: false }, { updatedAt: '2026' }, null), 'push');
});
test('pullDecision: a device that never synced adopts the cloud unless the cloud is empty and local has progress', () => {
  const meta = { everSynced: false, pendingSync: true, lastPulledUpdatedAt: null };
  assert.equal(C.pullDecision(meta, { srs: { a: 1 } }, { state: { v: 3 }, updated_at: '2000-01-01T00:00:00Z' }), 'push');
  assert.equal(C.pullDecision(meta, { srs: { a: 1 } }, { state: { srs: { b: 1 } }, updated_at: '2000-01-01T00:00:00Z' }), 'adopt');
  assert.equal(C.pullDecision(meta, { v: 3 }, { state: { v: 3 }, updated_at: '2000-01-01T00:00:00Z' }), 'adopt');
});
test('pullDecision: cloud unchanged since our base → push when pending, otherwise idle', () => {
  const cloud = { state: { srs: {} }, updated_at: '2026-10-26T03:00:00.123+00:00' };
  const base = '2026-10-26T03:00:00.123Z';
  assert.equal(C.pullDecision({ everSynced: true, pendingSync: true, lastPulledUpdatedAt: base }, { updatedAt: '2026-10-26T04:00:00Z' }, cloud), 'push');
  assert.equal(C.pullDecision({ everSynced: true, pendingSync: false, lastPulledUpdatedAt: base }, { updatedAt: '2026-10-26T04:00:00Z' }, cloud), 'idle');
});
test('pullDecision: cloud moved since our base → adopt it, or conflict when local changes are pending; local clock is irrelevant', () => {
  const cloud = { state: { srs: {} }, updated_at: '2000-01-01T00:00:00Z' };   // "older" than local by its clock
  const base = '2026-10-26T03:00:00.123Z';
  assert.equal(C.pullDecision({ everSynced: true, pendingSync: false, lastPulledUpdatedAt: base }, { updatedAt: '2099-01-01T00:00:00Z' }, cloud), 'adopt');
  assert.equal(C.pullDecision({ everSynced: true, pendingSync: true, lastPulledUpdatedAt: base }, { updatedAt: '2099-01-01T00:00:00Z' }, cloud), 'conflict');
  assert.equal(C.pullDecision({ everSynced: true, pendingSync: false, lastPulledUpdatedAt: null }, { updatedAt: '2099-01-01T00:00:00Z' }, cloud), 'adopt');
});

test('mergeStates keeps the record answered later for each item, and takes the rest of a record-level union', () => {
  const local = { v: 3, updatedAt: '2026-10-26T10:00:00.000Z', settings: { dailyGoal: 5 }, srs: { 'v:a': { b: 2, last: '2026-10-26', n: 3, due: '2026-10-29' }, 'v:c': { b: 1, last: '2026-10-25', n: 1, due: '2026-10-26' } },
    dailyLogs: { '2026-10-26': { vocabCount: 10, grammarCount: 2 } }, mistakes: [{ id: 'm1', key: 'v:a' }], completedUnits: ['m1'], hidden: ['x1'], lessonSeen: ['m1:0', 'm3:2'], customGrammar: [{ id: 'c1' }], statsFmt: { 'v-meaning': { ok: 5, ng: 1 } } };
  const cloud = { v: 3, updatedAt: '2026-10-26T11:00:00.000Z', settings: { dailyGoal: 9 }, srs: { 'v:b': { b: 3, last: '2026-10-26', n: 4, due: '2026-11-01' }, 'v:c': { b: 2, last: '2026-10-26', n: 2, due: '2026-10-28' } },
    dailyLogs: { '2026-10-26': { vocabCount: 4, grammarCount: 8 }, '2026-10-25': { vocabCount: 3 } }, mistakes: [{ id: 'm2', key: 'v:b' }], completedUnits: ['m2'], hidden: ['x1', 'x2'], lessonSeen: ['m1:0', 'm2:1'], customGrammar: [{ id: 'c2' }], statsFmt: { 'v-meaning': { ok: 2, ng: 3 }, 'v-cloze': { ok: 1, ng: 0 } } };
  const m = C.mergeStates(local, cloud);
  assert.deepEqual(Object.keys(m.srs).sort(), ['v:a', 'v:b', 'v:c']);
  assert.equal(m.srs['v:c'].n, 2, 'the record answered later wins');
  assert.deepEqual(m.dailyLogs, { '2026-10-26': { vocabCount: 10, grammarCount: 8 }, '2026-10-25': { vocabCount: 3 } });
  assert.deepEqual(m.mistakes.map(x => x.id).sort(), ['m1', 'm2']);
  assert.deepEqual(m.completedUnits.sort(), ['m1', 'm2']); assert.deepEqual(m.hidden.sort(), ['x1', 'x2']);
  assert.deepEqual(m.lessonSeen.sort(), ['m1:0', 'm2:1', 'm3:2'], 'lesson sections already shown are a set: union');
  assert.deepEqual(m.customGrammar.map(x => x.id).sort(), ['c1', 'c2']);
  assert.deepEqual(m.statsFmt, { 'v-meaning': { ok: 5, ng: 3 }, 'v-cloze': { ok: 1, ng: 0 } });
  assert.equal(m.settings.dailyGoal, 9, 'scalar fields come from the side saved later');
  assert.ok(m.updatedAt > cloud.updatedAt, 'merged state carries a fresh stamp');
  assert.equal(local.srs['v:b'], undefined, 'inputs untouched');
});
test('mergeStates: a record with no `last` loses to one that has it; equal `last` → more answers wins', () => {
  const a = { updatedAt: '2026-10-26T10:00:00.000Z', srs: { k: { n: 5 }, j: { n: 2, last: '2026-10-26' } } };
  const b = { updatedAt: '2026-10-26T09:00:00.000Z', srs: { k: { n: 1, last: '2026-10-20' }, j: { n: 3, last: '2026-10-26' } } };
  const m = C.mergeStates(a, b);
  assert.equal(m.srs.k.n, 1); assert.equal(m.srs.j.n, 3);
});
test('mergeStates merges stageTests, unitAiNotes, same-day today quotas, deduplicates mistakes by key/prompt, and isEmptyProgress checks stageTests', () => {
  const a = {
    updatedAt: '2026-05-01T10:00:00.000Z',
    srs: { 'v-1': { b: 4, due: '2026-05-10', n: 5, ok: 4, ng: 1, s: 10, d: 5, last: '2026-05-01' } },
    stageTests: { pre: [{ date: '2026-04-29', correct: 16, total: 20, passed: true }], p1: [{ date: '2026-04-30', correct: 20, total: 30, passed: false }] },
    unitAiNotes: { m1: '筆記 A', m2: '舊 M2' },
    today: { date: '2026-05-01', newV: 8, newG: 1, newK: 3, newL: 0, newR: 0, newC: 2, newA: 5 },
    mistakes: [{ id: 'mk_device_a', key: 'v-1', kind: 'v', prompt: '食べる', chosen: '喝', answer: '吃', exp: '', ts: 100, count: 2, mastered: false }],
  };
  const b = {
    updatedAt: '2026-05-01T12:00:00.000Z',
    srs: { 'v-1': { b: 5, due: '2026-05-20', n: 6, ok: 5, ng: 1, s: 20, d: 4, last: '2026-05-01' } },
    stageTests: { pre: [{ date: '2026-05-01', correct: 19, total: 20, passed: true }, { date: '2026-04-29', correct: 16, total: 20, passed: true }] },
    unitAiNotes: { m2: '新 M2', m3: '筆記 B' },
    today: { date: '2026-05-01', newV: 3, newG: 2, newK: 1, newL: 1, newR: 0, newC: 0, newA: 2 },
    mistakes: [{ id: 'mk_device_b', key: 'v-1', kind: 'v', prompt: '食べる', chosen: '走', answer: '吃', exp: '', ts: 200, count: 1, mastered: false }],
  };
  const m = C.mergeStates(a, b);
  assert.equal(m.stageTests.pre.length, 2, 'deduplicates identical stageTest entries');
  assert.equal(m.stageTests.pre[0].date, '2026-05-01', 'newest stageTest stays first');
  assert.equal(m.stageTests.p1.length, 1, 'preserves stageTest from older side');
  assert.deepEqual(m.unitAiNotes, { m1: '筆記 A', m2: '新 M2', m3: '筆記 B' });
  assert.deepEqual(m.today, { date: '2026-05-01', newV: 8, newG: 2, newK: 3, newL: 1, newR: 0, newC: 2, newA: 5 });
  assert.equal(m.mistakes.length, 1, 'deduplicates mistakes across devices by key/prompt');
  assert.equal(m.mistakes[0].count, 2, 'keeps max mistake count');
  assert.equal(m.mistakes[0].mastered, true, 'marks mistake mastered when merged srs has no rl');
  assert.equal(C.isEmptyProgress({ stageTests: { pre: [{ date: '2026-05-01', correct: 18, total: 20, passed: true }] } }), false);
});
test('mergeStates unions same-day answered keys', () => {
  const a = { updatedAt: '2026-10-30T01:00:00.000Z', srs: {}, today: { date: '2026-10-30', newV: 1, ans: ['v:a', 'v:b'] } };
  const b = { updatedAt: '2026-10-30T02:00:00.000Z', srs: {}, today: { date: '2026-10-30', newV: 2, ans: ['v:b', 'g:c'] } };
  assert.deepEqual(C.mergeStates(a, b).today.ans, ['v:b', 'g:c', 'v:a']);
  assert.equal(C.mergeStates(a, b).today.newV, 2);
});

test('mergeStates keeps the older copy\'s answered list items on the merged list', () => {
  const older = { updatedAt: '2026-10-30T01:00:00.000Z', srs: {}, today: { date: '2026-10-30', ans: ['v:3', 'x:elsewhere'], plan: { lists: { newV: ['v:3', 'v:4'], kept: ['v:9'] } } } };
  const newer = { updatedAt: '2026-10-30T02:00:00.000Z', srs: {}, today: { date: '2026-10-30', ans: ['v:1'], plan: { lists: { newV: ['v:1', 'v:2'], kept: [] } } } };
  const plan = C.mergeStates(older, newer).today.plan;
  assert.deepEqual(plan.lists.newV, ['v:1', 'v:2']);   // the newer list itself
  assert.deepEqual(plan.lists.kept, ['v:3']);          // answered on the older list; v:4 was not answered, v:9 not today
  assert.deepEqual(newer.today.plan.lists.kept, []);   // inputs untouched
  const solo = { updatedAt: '2026-10-30T03:00:00.000Z', srs: {}, today: { date: '2026-10-30', ans: ['v:5'] } };
  assert.deepEqual(C.mergeStates(older, solo).today.plan.lists, older.today.plan.lists);   // only one copy has a list: kept as it is
});

test('mergeStates adds up 言靈 per device, gives a day bonus once and charges a purchase once', () => {
  const a = { updatedAt: '2026-11-07T01:00:00.000Z', srs: {}, koto: { sets: { phone: 3, pc: 1 }, days: ['2026-11-06'], gift: 0 }, owned: { clock: { paid: 1, on: '2026-11-06' } } };
  const b = { updatedAt: '2026-11-07T02:00:00.000Z', srs: {}, koto: { sets: { phone: 2, pc: 4 }, days: ['2026-11-06', '2026-11-07'], gift: 100 }, owned: { clock: { paid: 1, on: '2026-11-07' }, cactus: { paid: 6, on: '2026-11-07' } } };
  const m = C.mergeStates(a, b);
  assert.deepEqual(m.koto.sets, { phone: 3, pc: 4 });   // each device only ever adds to its own count
  assert.deepEqual(m.koto.days.slice().sort(), ['2026-11-06', '2026-11-07']);
  assert.equal(m.koto.gift, 100);
  assert.deepEqual(Object.keys(m.owned).sort(), ['cactus', 'clock']);
  assert.equal(m.owned.clock.paid, 1);
  assert.deepEqual(a.koto.sets, { phone: 3, pc: 1 }, 'inputs untouched');
});
test('mergeStates keeps the larger count of each day and device for answering and listening, and each letter once', () => {
  const a = { updatedAt: '2026-11-08T01:00:00.000Z', srs: {}, koto: { daySets: { '2026-11-08': { phone: 5, pc: 1 } }, days: [], listen: { '2026-11-08': { phone: 3 } }, mail: { opening: 10 }, sets: {}, gift: 0 } };
  const b = { updatedAt: '2026-11-08T02:00:00.000Z', srs: {}, koto: { daySets: { '2026-11-08': { phone: 4, pc: 6 }, '2026-11-07': { pc: 2 } }, days: ['2026-11-08'], listen: { '2026-11-07': { pc: 9 } }, mail: {}, sets: { pc: 3 }, gift: 0 } };
  const m = C.mergeStates(a, b);
  assert.deepEqual(m.koto.daySets, { '2026-11-08': { phone: 5, pc: 6 }, '2026-11-07': { pc: 2 } });
  assert.deepEqual(m.koto.listen, { '2026-11-08': { phone: 3 }, '2026-11-07': { pc: 9 } });
  assert.deepEqual(m.koto.mail, { opening: 10 });   // a letter's 言靈 once, whichever device took it
  assert.deepEqual(m.koto.sets, { pc: 3 });
  assert.deepEqual(m.koto.days, ['2026-11-08']);
  assert.deepEqual(a.koto.daySets, { '2026-11-08': { phone: 5, pc: 1 } }, 'inputs untouched');
});
test('mergeStates keeps what each one-time find brought once, whichever device found it', () => {
  const k = { daySets: {}, days: [], listen: {}, mail: {}, sets: {}, gift: 0 };
  const a = { updatedAt: '2026-11-07T01:00:00.000Z', srs: {}, koto: Object.assign({}, k, { found: { 'witch-2026': 100 } }) };
  const b = { updatedAt: '2026-11-07T02:00:00.000Z', srs: {}, koto: Object.assign({}, k) };
  assert.deepEqual(C.mergeStates(a, b).koto.found, { 'witch-2026': 100 });   // the newer copy never had it (an older build)
  const c = { updatedAt: '2026-11-07T03:00:00.000Z', srs: {}, koto: Object.assign({}, k, { found: { 'witch-2026': 100 } }) };
  assert.deepEqual(C.mergeStates(a, c).koto.found, { 'witch-2026': 100 });   // both devices caught the witch: 100, not 200
});
test('mergeStates keeps 言靈 and purchases that only one copy has', () => {
  const a = { updatedAt: '2026-11-07T01:00:00.000Z', srs: {}, koto: { sets: { phone: 2 }, days: [] }, owned: { fan: { paid: 8, on: '2026-11-07' } } };
  const b = { updatedAt: '2026-11-07T02:00:00.000Z', srs: {} };
  const m = C.mergeStates(a, b);
  assert.deepEqual(m.koto.sets, { phone: 2 });
  assert.deepEqual(m.owned, { fan: { paid: 8, on: '2026-11-07' } });
  const n = C.mergeStates({ updatedAt: '2026-11-07T01:00:00.000Z', srs: {} }, { updatedAt: '2026-11-07T02:00:00.000Z', srs: {} });
  assert.equal(n.koto, undefined); assert.equal(n.owned, undefined);   // neither copy had any: nothing invented
});
test('mergeStates: the town events done, people met and bus stops opened on either device are all kept', () => {
  const a = { updatedAt: '2026-11-10T10:00:00.000Z', town: { done: { 'm0-1': '2026-11-09' }, seen: { miku: 1 }, stops: {} } };
  const b = { updatedAt: '2026-11-10T09:00:00.000Z', town: { done: { 'm0-2': '2026-11-10' }, seen: { kenta: 1 }, stops: { station: 1 } } };
  const m = C.mergeStates(a, b);
  assert.deepEqual(m.town.done, { 'm0-1': '2026-11-09', 'm0-2': '2026-11-10' });
  assert.deepEqual(m.town.seen, { miku: 1, kenta: 1 });
  assert.deepEqual(m.town.stops, { station: 1 });
  assert.deepEqual(C.mergeStates({ updatedAt: '2026-11-10T10:00:00.000Z' }, b).town.done, { 'm0-2': '2026-11-10' }, 'an old save without town keeps the other side');
});
test('mergeStates: a place first arrived at on either device stays arrived — 湯の花\'s greeting is said once (2026-11-23)', () => {
  const a = { updatedAt: '2026-11-23T10:00:00.000Z', town: { done: {}, seen: {}, stops: {}, arrived: { onsen: 1 } } };
  const b = { updatedAt: '2026-11-23T09:00:00.000Z', town: { done: {}, seen: { akari: 1 }, stops: {} } };
  assert.deepEqual(C.mergeStates(a, b).town.arrived, { onsen: 1 });
  assert.deepEqual(C.mergeStates(b, a).town.arrived, { onsen: 1 }, 'the copy saved later without it does not drop it');
  const c = { updatedAt: '2026-11-23T11:00:00.000Z', town: { done: {}, seen: {}, stops: {}, arrived: { yudori: 1 } } };
  assert.deepEqual(C.mergeStates(a, c).town.arrived, { onsen: 1, yudori: 1 });
  assert.deepEqual(C.mergeStates(a, b).town.seen, { akari: 1 }, 'the people met stay the people met');
  assert.equal(C.mergeStates(b, { updatedAt: '2026-11-23T08:00:00.000Z', town: { done: {} } }).town.arrived, undefined, 'neither arrived anywhere: nothing invented');
});
test('mergeStates: a town key either copy has is kept, the later copy\'s where both do — 漢字陷阱, a later build\'s key (2026-11-23)', () => {
  const older = { updatedAt: '2026-11-23T10:00:00.000Z', town: { done: {}, seen: {}, stops: {}, traps: { 手紙: 1 }, later: { k: 1 }, both: 'old' } };
  const newer = { updatedAt: '2026-11-23T11:00:00.000Z', town: { done: {}, seen: {}, stops: {}, both: 'new' } };
  const m = C.mergeStates(older, newer);
  assert.deepEqual(m.town.traps, { 手紙: 1 });
  assert.deepEqual(m.town.later, { k: 1 }, 'a key only the copy saved earlier has (a device on an older build saved later) is not lost');
  assert.equal(m.town.both, 'new');
});
test('mergeStates: how often the hero chatted with each person keeps the larger count (2026-11-12)', () => {
  const a = { updatedAt: '2026-11-12T10:00:00.000Z', town: { done: {}, seen: {}, stops: {}, talks: { kenta: 3, miku: 1 } } };
  const b = { updatedAt: '2026-11-12T09:00:00.000Z', town: { done: {}, seen: {}, stops: {}, talks: { kenta: 5, tome: 2 } } };
  assert.deepEqual(C.mergeStates(a, b).town.talks, { kenta: 5, miku: 1, tome: 2 });
  assert.deepEqual(C.mergeStates(b, a).town.talks, { kenta: 5, miku: 1, tome: 2 });
  assert.deepEqual(C.mergeStates({ updatedAt: '2026-11-12T10:00:00.000Z', town: { done: {} } }, b).town.talks, { kenta: 5, tome: 2 });
});

test('a packed state opens to the same state, a tenth of the size or less; a plain one passes through', async () => {
  const big = { v: 3, updatedAt: '2026-11-11T01:00:00.000Z', srs: {} };
  for (let i = 0; i < 3000; i++) big.srs['v:n5a-' + i] = { b: 3, due: '2026-12-02', n: 7, ok: 6, ng: 1, st: 1, last: '2026-11-20', lapse: 0, intro: '2026-10-30', s: 21.4, d: 5.12, f: { 'v-meaning': [2, 0], 'v-cloze': [2, 0] } };
  const packed = await C.packState(big);
  assert.equal(C.isPacked(packed), true); assert.equal(C.isPacked(big), false); assert.equal(C.isPacked(null), false);
  assert.ok(JSON.stringify(packed).length * 10 <= JSON.stringify(big).length, `packed ${JSON.stringify(packed).length} of ${JSON.stringify(big).length}`);
  assert.deepEqual(await C.unpackState(packed), big);
  const plain = { v: 3, srs: { a: 1 } };
  assert.equal(await C.unpackState(plain), plain); assert.equal(await C.unpackState(null), null);
});

test('a pack shows n, resetAt, day and owned outside the gzip, and never packs an older pack inside', async () => {
  const s = { v: 3, srs: { a: {}, b: {} }, dailyLogs: { '2026-11-02': {}, '2026-11-10': {}, '2026-11-09': {} }, owned: { obake: { paid: 30 } }, resetAt: '2026-11-01T00:00:00.000Z' };
  const p = await C.packState(s);
  assert.deepEqual([p.n, p.resetAt, p.day, p.owned], [2, '2026-11-01T00:00:00.000Z', '2026-11-10', { obake: { paid: 30 } }]);
  const empty = await C.packState({ v: 3 });
  assert.deepEqual([empty.n, empty.resetAt, empty.day, empty.owned], [0, '', '', {}]);
  // an app before 1.9.0 kept a pulled pack's fields in its own progress: they are left out, the rest goes in
  const kept = Object.assign({}, p, { v: 3, srs: { c: {} } });
  const again = await C.packState(kept);
  assert.deepEqual(await C.unpackState(again), { v: 3, srs: { c: {} }, resetAt: s.resetAt, owned: s.owned });
  assert.deepEqual(C.withoutPack(kept), { v: 3, srs: { c: {} }, resetAt: s.resetAt, owned: s.owned });
});

test('mergeStates keeps a letter come or read on either device (the mailbox lives with the progress since 2026-11-11)', () => {
  const a = { v: 3, updatedAt: '2026-11-11T01:00:00.000Z', mail: { got: { room: '2026-11-01' }, read: { room: '2026-11-02' } } };
  const b = { v: 3, updatedAt: '2026-11-11T02:00:00.000Z', mail: { got: { room: '2026-11-01', opening: '2026-11-10' }, read: {} } };
  const m = C.mergeStates(a, b);
  assert.deepEqual(m.mail, { got: { room: '2026-11-01', opening: '2026-11-10' }, read: { room: '2026-11-02' } });
  assert.equal(C.mergeStates({ v: 3 }, { v: 3 }).mail, undefined);
});

test('mergeStates: the cruise trips done on either device are kept; the one under way is the later trip, further on, unless done (2026-11-12)', () => {
  const a = { v: 3, updatedAt: '2026-11-12T01:00:00.000Z', cruise: { done: { t1: '2026-11-10' }, on: { trip: 't2', step: 4, place: 'castle' } } };
  const b = { v: 3, updatedAt: '2026-11-12T02:00:00.000Z', cruise: { done: {}, on: { trip: 't1', step: 9, place: 'town' } } };
  assert.deepEqual(C.mergeStates(a, b).cruise, { done: { t1: '2026-11-10' }, on: { trip: 't2', step: 4, place: 'castle', score: {} }, res: {} });   // t1 done on a: b's t1 under way goes
  const c = { v: 3, updatedAt: '2026-11-12T03:00:00.000Z', cruise: { done: { t1: '2026-11-10' }, on: { trip: 't2', step: 7, place: 'izakaya' } } };
  assert.deepEqual(C.mergeStates(a, c).cruise.on, { trip: 't2', step: 7, place: 'izakaya', score: {} });   // the same trip: the further one
  const d = { v: 3, updatedAt: '2026-11-12T04:00:00.000Z', cruise: { done: { t1: '2026-11-10', t2: '2026-11-12' }, on: null } };
  assert.deepEqual(C.mergeStates(a, d).cruise, { done: { t1: '2026-11-10', t2: '2026-11-12' }, on: null, res: {} });
  assert.equal(C.mergeStates({ v: 3 }, { v: 3 }).cruise, undefined);
});

test('mergeStates: the cruise pay of either device is kept (the better of two for one trip); the replies of the trip under way are put together (2026-11-13)', () => {
  const a = { v: 3, updatedAt: '2026-11-13T01:00:00.000Z', cruise: { done: { t1: '2026-11-10' }, on: { trip: 't2', step: 3, place: 'castle', score: { '1.2': 0, '2.1': 1 } }, res: { t1: { yen: 5400, grade: 2 } } } };
  const b = { v: 3, updatedAt: '2026-11-13T02:00:00.000Z', cruise: { done: { t1: '2026-11-10' }, on: { trip: 't2', step: 5, place: 'castle', score: { '2.1': 2, '4.3': 0 } }, res: { t1: { yen: 5200, grade: 1 } } } };
  const m = C.mergeStates(a, b).cruise;
  assert.deepEqual(m.res, { t1: { yen: 5400, grade: 2 } });   // the better pay
  assert.deepEqual(m.on, { trip: 't2', step: 5, place: 'castle', score: { '1.2': 0, '2.1': 2, '4.3': 0 } });   // the replies of both, the newer copy's where both have one
});

test('mergeStates: 円 spent is kept per device (each one only grows) and 美食手帳 keeps everything had, on the day first had (2026-11-13)', () => {
  const a = { v: 3, updatedAt: '2026-11-13T01:00:00.000Z', purse: { spent: { phone: 600, pad: 130 }, book: { curry: '2026-11-12', ocha: '2026-11-13' } } };
  const b = { v: 3, updatedAt: '2026-11-13T02:00:00.000Z', purse: { spent: { phone: 480 }, book: { ocha: '2026-11-11', bath: '2026-11-13' } } };
  assert.deepEqual(C.mergeStates(a, b).purse, { spent: { phone: 600, pad: 130 }, book: { curry: '2026-11-12', ocha: '2026-11-11', bath: '2026-11-13' } });
  assert.equal(C.mergeStates({ v: 3 }, { v: 3 }).purse, undefined);
  const g = C.mergeStates({ v: 3, updatedAt: '2026-11-13T01:00:00.000Z', purse: { spent: {}, book: {}, gift: 20000 } }, { v: 3, updatedAt: '2026-11-13T02:00:00.000Z', purse: { spent: {}, book: {}, gift: 10000 } }).purse;
  assert.equal(g.gift, 20000);   // the test site's 円 only grows
});

test('mergeStates: the gifts had (2026-11-22, once a day each): the later day of each; a purse key this build does not know kept', () => {
  const a = { v: 3, updatedAt: '2026-11-22T01:00:00.000Z', purse: { spent: {}, book: {}, gifts: { tamago: '2026-11-22', manju: '2026-11-20' }, later: { x: 1 } } };
  const b = { v: 3, updatedAt: '2026-11-22T02:00:00.000Z', purse: { spent: {}, book: {}, gifts: { tamago: '2026-11-21', manju: '2026-11-21' } } };
  const p = C.mergeStates(a, b).purse;
  assert.deepEqual(p.gifts, { tamago: '2026-11-22', manju: '2026-11-21' });
  assert.deepEqual(p.later, { x: 1 });
});

test('mergeStates: the day\'s foods and drinks — the later day\'s, the more of each, counted since the bath once either copy has had it', () => {
  const at = (t, today) => ({ v: 3, updatedAt: `2026-11-13T0${t}:00:00.000Z`, purse: { spent: {}, book: {}, today } });
  assert.deepEqual(C.mergeStates(at(1, { day: '2026-11-13', f: 2, d: 0 }), at(2, { day: '2026-11-13', f: 1, d: 1, o: 1 })).purse.today, { day: '2026-11-13', f: 2, d: 1, b: 0, o: 1 });
  assert.deepEqual(C.mergeStates(at(1, { day: '2026-11-12', f: 2, d: 1 }), at(2, { day: '2026-11-13', f: 1, d: 0 })).purse.today, { day: '2026-11-13', f: 1, d: 0, b: 0, o: 0 });
  // full, then out of the bath hungry on one device: the full copy (saved earlier or later) does not undo it
  assert.deepEqual(C.mergeStates(at(1, { day: '2026-11-13', f: 2, d: 1 }), at(2, { day: '2026-11-13', f: 0, d: 0, b: 1 })).purse.today, { day: '2026-11-13', f: 0, d: 0, b: 1, o: 0 });
  assert.deepEqual(C.mergeStates(at(2, { day: '2026-11-13', f: 2, d: 1 }), at(1, { day: '2026-11-13', f: 1, d: 0, b: 1 })).purse.today, { day: '2026-11-13', f: 1, d: 0, b: 1, o: 0 });
});

test('mergeStates: 中華街\'s 漢字陷阱 seen through on either device are all kept (2026-11-14)', () => {
  const a = { updatedAt: '2026-11-14T10:00:00.000Z', town: { done: {}, seen: {}, stops: {}, traps: { 手紙: '2026-11-14' } } };
  const b = { updatedAt: '2026-11-14T09:00:00.000Z', town: { done: {}, seen: {}, stops: {}, traps: { 愛人: '2026-11-13' } } };
  assert.deepEqual(C.mergeStates(a, b).town.traps, { 手紙: '2026-11-14', 愛人: '2026-11-13' });
  assert.equal(C.mergeStates({ updatedAt: '2026-11-14T10:00:00.000Z', town: { done: {} } }, { updatedAt: '2026-11-14T09:00:00.000Z', town: { done: {} } }).town.traps, undefined);
});

test('mergeStates: the work of either device is kept, one record a day — finished beats unfinished, then more 円, then further on (2026-11-14)', () => {
  const at = (h, work) => ({ v: 3, updatedAt: `2026-11-14T0${h}:00:00.000Z`, work });
  const done = (place, yen) => ({ place, done: 10, score: {}, yen, grade: 'B', tip: 0 }), half = (place, n) => ({ place, done: n, score: {} });
  const a = at(1, { res: { '2026-11-12': done('shelf', 120), '2026-11-13': half('shelf', 4), '2026-11-14': done('counter', 130) } });
  const b = at(2, { res: { '2026-11-13': done('counter', 100), '2026-11-14': done('counter', 150), '2026-11-11': half('buns', 2) } });
  assert.deepEqual(C.mergeStates(a, b).work.res, { '2026-11-11': half('buns', 2), '2026-11-12': done('shelf', 120), '2026-11-13': done('counter', 100), '2026-11-14': done('counter', 150) });
  const c = at(3, { res: { '2026-11-13': half('deliver', 6) } }), d = at(4, { res: { '2026-11-13': half('shelf', 3) } });
  assert.deepEqual(C.mergeStates(c, d).work.res, { '2026-11-13': half('deliver', 6) });   // both under way, different places: the further on
  assert.deepEqual(C.mergeStates(d, c).work.res, { '2026-11-13': half('deliver', 6) });
  assert.equal(C.mergeStates({ v: 3 }, { v: 3 }).work, undefined);
});

test('mergeStates: the bun steps answered right are kept, the more of each (2026-11-14)', () => {
  const a = { v: 3, updatedAt: '2026-11-14T01:00:00.000Z', work: { res: {}, seenSteps: { kone: 3, marume: 1 } } };
  const b = { v: 3, updatedAt: '2026-11-14T02:00:00.000Z', work: { res: {}, seenSteps: { kone: 2, musu: 4 } } };
  assert.deepEqual(C.mergeStates(a, b).work.seenSteps, { kone: 3, marume: 1, musu: 4 });
});

test('mergeStates: a thing once a day (射的: oneADay.shateki) keeps the later day of either copy, whichever was saved later (2026-11-23)', () => {
  const at = (h, oneADay) => Object.assign({ v: 3, updatedAt: `2026-11-23T0${h}:00:00.000Z` }, oneADay ? { oneADay } : {});
  assert.deepEqual(C.mergeStates(at(1, { shateki: '2026-11-23' }), at(2, { shateki: '2026-11-22' })).oneADay, { shateki: '2026-11-23' });   // the newer copy holds the older day
  assert.deepEqual(C.mergeStates(at(2, { shateki: '2026-11-22' }), at(1, { shateki: '2026-11-23' })).oneADay, { shateki: '2026-11-23' });
  assert.deepEqual(C.mergeStates(at(1, { shateki: '2026-11-23' }), at(2)).oneADay, { shateki: '2026-11-23' });   // a copy without it (1.21.0's): kept
  assert.deepEqual(C.mergeStates(at(2, { manju: '2026-11-21' }), at(1, { shateki: '2026-11-20' })).oneADay, { manju: '2026-11-21', shateki: '2026-11-20' });   // each thing its own
  assert.equal(C.mergeStates(at(1), at(2)).oneADay, undefined);   // nothing invented
  // 交通費 (2026-11-25, ruling 37: oneADay.koutsuhi, the day an onsen shift paid back the ride up): the later day, either copy, either way
  assert.deepEqual(C.mergeStates(at(1, { koutsuhi: '2026-11-25', shateki: '2026-11-24' }), at(2, { shateki: '2026-11-25' })).oneADay, { koutsuhi: '2026-11-25', shateki: '2026-11-25' });
  assert.deepEqual(C.mergeStates(at(2, { shateki: '2026-11-25' }), at(1, { koutsuhi: '2026-11-25', shateki: '2026-11-24' })).oneADay, { koutsuhi: '2026-11-25', shateki: '2026-11-25' });
  assert.deepEqual(C.mergeStates(at(1, { koutsuhi: '2026-11-25' }), at(2, { koutsuhi: '2026-11-24' })).oneADay, { koutsuhi: '2026-11-25' });
  assert.deepEqual(C.mergeStates(at(2, { koutsuhi: '2026-11-24' }), at(1, { koutsuhi: '2026-11-25' })).oneADay, { koutsuhi: '2026-11-25' });
});

// a ticket's 払いもどし (2026-11-25): the 円 paid back, each device's own sum (refunds, top-level), merged as purse.spent — the larger of each
// device's, either copy, either way; a copy without it (1.21.0's, or before any refund) keeps it; nothing invented. By 1.21.0's own
// mergeStates (the fixture) it is a key it does not know: kept whole from whichever copy has it
test('mergeStates: the 円 paid back for tickets (refunds) keep each device\'s larger sum, kept by 1.21.0 too (2026-11-25)', () => {
  const at = (h, refunds) => Object.assign({ v: 3, updatedAt: `2026-11-25T0${h}:00:00.000Z` }, refunds ? { refunds } : {});
  assert.deepEqual(C.mergeStates(at(1, { d1: 680 }), at(2, { d1: 260, d2: 420 })).refunds, { d1: 680, d2: 420 });   // the newer copy holds d1's older sum
  assert.deepEqual(C.mergeStates(at(2, { d1: 260, d2: 420 }), at(1, { d1: 680 })).refunds, { d1: 680, d2: 420 });
  assert.deepEqual(C.mergeStates(at(1, { d1: 260 }), at(2)).refunds, { d1: 260 });   // a copy without it: kept
  assert.deepEqual(C.mergeStates(at(2), at(1, { d1: 260 })).refunds, { d1: 260 });
  assert.equal(C.mergeStates(at(1), at(2)).refunds, undefined);   // nothing invented
  const OLD = require('./fixtures/sync-core-1.21.0.js');
  for (const [a, b] of [[at(1, { d1: 260 }), at(2)], [at(2, { d1: 260 }), at(1)]]) { assert.deepEqual(OLD.mergeStates(a, b).refunds, { d1: 260 }); assert.deepEqual(OLD.mergeStates(b, a).refunds, { d1: 260 }); }
});

// the yukata (2026-11-25): the inn's given (innyukata) and ゆかた屋's bought (yukata) are owned ids like any ware — merged a union by id by
// 1.21.0's own mergeStates and by this build's, either copy newer; the look worn (topStyle 'innyukata', a style 1.21.0 does not know) is
// the newer copy's whole, as every look: nothing owned is lost, and a 1.21.0 device draws an unknown style as its default (HERO.norm)
test('mergeStates: the yukata owned (innyukata, yukata) survive 1.21.0\'s merge and this build\'s, either way (2026-11-25)', () => {
  const OLD = require('./fixtures/sync-core-1.21.0.js');
  const mine = (t) => ({ v: 3, updatedAt: t, owned: { innyukata: { paid: 0, on: '2026-11-25', gift: 'kagetsu' }, yukata: { paid: 0, on: '2026-11-25' }, tee: { paid: 24, on: '2026-11-01' } }, look: { topStyle: 'innyukata', top: '#d0574b' } });
  const theirs = (t) => ({ v: 3, updatedAt: t, owned: { tee: { paid: 24, on: '2026-11-01' }, beanie: { paid: 30, on: '2026-11-02' } }, look: { topStyle: 'hoodie', top: '#2f4a7a' } });
  for (const merge of [OLD.mergeStates, C.mergeStates]) {
    for (const [a, b] of [[mine('2026-11-25T10:00:00.000Z'), theirs('2026-11-25T11:00:00.000Z')], [mine('2026-11-25T12:00:00.000Z'), theirs('2026-11-25T11:00:00.000Z')]]) {
      for (const out of [merge(a, b), merge(b, a)]) {
        assert.deepEqual(Object.keys(out.owned).sort(), ['beanie', 'innyukata', 'tee', 'yukata']);
        assert.equal(out.owned.innyukata.gift, 'kagetsu');
        assert.equal(out.look.topStyle, a.updatedAt > b.updatedAt ? 'innyukata' : 'hoodie');   // the newer copy's look
      }
    }
  }
});

// Review Focus 4 of the onsen plan (2026-11-24, ruling 5): a device still on 1.21.0 merges a save holding the onsen jobs' records
// (annai, nakai, miyage, front — done, and one under way with what it keeps) and the once-a-day days (射的: oneADay.shateki; the welcome
// まんじゅう: purse.gifts.kangei; 交通費: oneADay.koutsuhi, 2026-11-25) with its own copy that has none of them — by 1.21.0's own
// mergeStates (its release commit's file, 892885c, kept as a fixture: tests/fixtures/sync-core-1.21.0.js — the final review's Minor 5, a
// shallow clone or an exported tree has no history to read it from) — and drops nothing, whichever copy was saved later; this build's too
test('mergeStates of 1.21.0 (892885c) and of this build keep the onsen jobs\' records and the once-a-day days, merged either way (2026-11-24)', () => {
  const OLD = require('./fixtures/sync-core-1.21.0.js');
  assert.equal(typeof OLD.mergeStates, 'function');
  const res = { '2026-11-01': { place: 'annai', done: 10, score: { 0: 0 }, yen: 260, grade: 'S', tip: 0 }, '2026-11-02': { place: 'nakai', done: 10, score: { 0: 1 }, yen: 240, grade: 'A', tip: 0 },
    '2026-11-03': { place: 'miyage', done: 10, score: {}, yen: 270, grade: 'B', tip: 5 }, '2026-11-04': { place: 'front', done: 3, score: { 0: 0, 1: 0, 2: 1 }, keep: { seed: 77 } } };
  const mine = (t) => ({ v: 3, updatedAt: t, srs: { a: 1 }, work: { res }, oneADay: { shateki: '2026-11-04', koutsuhi: '2026-11-04' }, purse: { spent: { d1: 300 }, book: { onsenmanju: '2026-11-01' }, gifts: { kangei: '2026-11-04' } } });
  const theirs = (t) => ({ v: 3, updatedAt: t, srs: { b: 1 }, work: { res: { '2026-10-01': { place: 'buns', done: 10, score: {}, yen: 80, grade: 'B', tip: 0 } } }, purse: { spent: { d2: 100 }, book: {} } });   // 1.21.0's own: none of them
  for (const [name, merge] of [['1.21.0', OLD.mergeStates], ['this build', C.mergeStates]]) {
    for (const [a, b] of [[mine('2026-11-24T10:00:00.000Z'), theirs('2026-11-24T11:00:00.000Z')], [mine('2026-11-24T12:00:00.000Z'), theirs('2026-11-24T11:00:00.000Z')]]) {
      for (const out of [merge(a, b), merge(b, a)]) {
        const why = `${name}: mine ${a.updatedAt}`;
        assert.deepEqual(Object.values(out.work.res).map((r) => r.place).sort(), ['annai', 'buns', 'front', 'miyage', 'nakai'], why);
        ['2026-11-01', '2026-11-02', '2026-11-03', '2026-11-04'].forEach((d) => assert.deepEqual(out.work.res[d], res[d], `${why} ${d}`));
        assert.deepEqual(out.oneADay, { shateki: '2026-11-04', koutsuhi: '2026-11-04' }, why);
        assert.deepEqual(out.purse.gifts, { kangei: '2026-11-04' }, why);
      }
    }
  }
});

// 猫島 (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §9): state.neko, merged rule by rule
const nk = (neko, at = '2026-12-03T01:00:00.000Z') => ({ v: 3, updatedAt: at, neko });
const lat = (a, b) => C.mergeStates(nk(a, '2026-12-03T01:00:00.000Z'), nk(b, '2026-12-03T02:00:00.000Z')).neko;
test('neko merge: met is the earlier non-empty day', () => {
  assert.equal(lat({ met: '2026-12-05' }, { met: '2026-12-03' }).met, '2026-12-03');
  assert.equal(lat({ met: '2026-12-03' }, { met: '' }).met, '2026-12-03');
  assert.equal(lat({ met: '' }, { met: '2026-12-04' }).met, '2026-12-04');
  assert.equal(lat({ met: '' }, { met: '' }).met, '');
});
test('neko merge: goods are a union, each on its earlier day', () => {
  assert.deepEqual(lat({ goods: { ball: '2026-12-04', brush: '2026-12-03' } }, { goods: { ball: '2026-12-02', hako: '2026-12-05' } }).goods, { ball: '2026-12-02', brush: '2026-12-03', hako: '2026-12-05' });
});
test('neko merge: treats are the larger of each device\'s got and used', () => {
  assert.deepEqual(lat({ treats: { got: { A: 3 }, used: { A: 1 } } }, { treats: { got: { A: 2, B: 4 }, used: { A: 2, B: 1 } } }).treats, { got: { A: 3, B: 4 }, used: { A: 2, B: 1 } });
});
test('neko merge: fed is the later day of each cat', () => {
  assert.deepEqual(lat({ fed: { tora: '2026-12-04', mike: '2026-12-01' } }, { fed: { tora: '2026-12-03', kuro: '2026-12-02' } }).fed, { tora: '2026-12-04', mike: '2026-12-01', kuro: '2026-12-02' });
});
test('neko merge: a bond takes the larger paws, the later days, any discovery, the tried goods of both, the more fluff and hints', () => {
  const b = lat({ bond: { tora: { paws: 3, fav: true }, mike: { paws: 1, day: '2026-12-01', fluff: 2, fluffDay: '2026-12-02', hints: 1, tried: ['ball'], hate: false, cond: true } } },
    { bond: { tora: { paws: 4, tried: ['ball'] }, mike: { paws: 0, day: '2026-12-03', fluff: 1, fluffDay: '2026-12-01', hints: 2, tried: ['brush', 'ball'], hate: true, cond: false }, kuro: { paws: 2 } } }).bond;
  assert.deepEqual(b.tora, { paws: 4, fav: true, tried: ['ball'] });
  assert.deepEqual(b.mike, { paws: 1, day: '2026-12-03', fluff: 2, fluffDay: '2026-12-02', hints: 2, tried: ['ball', 'brush'], hate: true, cond: true });
  assert.deepEqual(b.kuro, { paws: 2 });
});
test('neko merge: home is the union by id in the order adopted, the first two kept', () => {
  const h = lat({ home: [{ id: 'tora', on: '2026-12-01' }, { id: 'mike', on: '2026-12-02' }] }, { home: [{ id: 'tora', on: '2026-12-01' }, { id: 'kuro', on: '2026-12-03' }] }).home;
  assert.deepEqual(h.map((x) => x.id), ['tora', 'mike']);
  assert.deepEqual(h, [{ id: 'tora', on: '2026-12-01' }, { id: 'mike', on: '2026-12-02' }]);
  assert.deepEqual(lat({ home: [{ id: 'kuro', on: '2026-12-03' }] }, { home: [{ id: 'kuro', on: '2026-12-02' }] }).home, [{ id: 'kuro', on: '2026-12-02' }]);   // the same cat: the earlier day
});
test('neko merge: hint is the later day\'s; a copy with no neko leaves the other\'s whole; neither leaves none', () => {
  assert.deepEqual(lat({ hint: { day: '2026-12-03', id: 'tora', n: 0 } }, { hint: { day: '2026-12-04', id: 'mike', n: 1 } }).hint, { day: '2026-12-04', id: 'mike', n: 1 });
  assert.deepEqual(lat({ hint: { day: '2026-12-05', id: 'tora', n: 0 } }, { hint: { day: '2026-12-04', id: 'mike', n: 1 } }).hint, { day: '2026-12-05', id: 'tora', n: 0 });
  const only = { met: '2026-12-03', home: [{ id: 'tora', on: '2026-12-03' }] };
  assert.deepEqual(C.mergeStates(nk(only), { v: 3, updatedAt: '2026-12-03T02:00:00.000Z' }).neko, only);
  assert.equal(C.mergeStates({ v: 3 }, { v: 3 }).neko, undefined);
});
test('neko merge: the older copy\'s paws are never lost to a newer one with fewer', () => {
  assert.equal(C.mergeStates(nk({ bond: { tora: { paws: 5 } } }, '2026-12-03T01:00:00.000Z'), nk({ bond: { tora: { paws: 2 } } }, '2026-12-03T05:00:00.000Z')).neko.bond.tora.paws, 5);
});
