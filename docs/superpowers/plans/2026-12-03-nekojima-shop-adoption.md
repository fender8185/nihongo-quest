# 猫島's ねこの会 stall, cat goods, bonds and adoption: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to carry out this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A ねこの会 stall on 猫島 selling six cat goods, plays with them in the 嚕貓 card, lasting bonds (0–5 paws), adoption of up to two island cats, and adopted cats living in the yard. Pushed to `test` as nq-v1.22.2-test.4.

**Architecture:**
- `NK` (new js/71z_nk.js) owns `state.neko` and its rules, plus みお's stall: talk, goods modal and notebook.
- `NADE_GOODS` (new js/71z_nade_goods.js) owns the card's tray and plays. NADE hands it a kit of internals.
- `NEKOBOND` (new js/71z_neko_bond.js) owns the island's greeting, following and adoption, driving NEKO through a small kit.
- `YCATS` (new js/71z_yardcats.js) owns the cats in the yard, using NEKO's exported side-on art.

**Tech stack:**
- Classic scripts sharing one global scope; SVG scenes.
- e2e tests: Python with tests/e2e/cdp.py (headless Chrome).
- Node: scripts/check-events.js and `node --test tests/`.

**Spec:** docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md. Its lines (§7, §8.2) and tables (§3.1, §4.3, §7.3) are copied **verbatim**; this plan names them and does not repeat them.

## Global Constraints
- **Branch:** `test` only. Never main. Commit per task with the message given. Never push; the controller pushes.
- **Versions:** EVENTS_VERSION 104; sw.js CACHE `'nq-v1.22.2-test.4'`. Task 1 sets both.
  - Each new script goes into index.html and sw.js's precache list.
  - Load order: 71z_nk.js after 71z_nade_art.js; 71z_nade_goods.js before 71z_nade.js; 71z_neko_bond.js and 71z_yardcats.js after 71z_neko.js.
- **CSS prefixes:** `nade-` (card), `nj-` (island), `nk-` (stall, goods list, notebook, family card), `yc-` (yard cats).
- **Sizes:** 320×568, 360×640, 375×667, 390×844, 430×932, 768×1024, 1280×800, and 844×390 landscape.
  - Buttons and options are visible from the start.
  - No sideways scroll (`scrollWidth <= clientWidth`).
- **Japanese:**
  - Natural Japanese.
  - Voiced lines carry no 〜, no repeats and no leading interjections.
  - Every line has its Chinese and passes check-events (ruby marks, glosses).
  - Every voiced line reaches `talkLines()` through a `lines(add)` hook.
- **Reduced motion:** nothing walks or loops, but every state change and every count still happens.
- **File sizes:** js/71z_nade.js stays under about 700 lines; js/71z_neko.js under about 900.
- **Tests:**
  - Each task runs its own e2e file alone: `.venv/bin/python3 -I tests/e2e/<file>.py`.
  - Node: `node scripts/check-events.js && node --test tests/`.
  - Don't run scripts/test.sh; the controller runs it at the end. Add each new e2e file to test.sh's `e2e=(…)` list.
  - Taps go through `elementFromPoint` at the target's middle. Timing goes through the pace hooks (`NADE.setPace`, `NEKO.setPace`, `YCATS.setPace`) with margins.
  - Reach 猫島 as test_nade.py's FRESH does: `nq_neko`, `state.cruise.done.t9`, `go('nekojima', h)`.
- **Shots for the reviewer:** save to the scratchpad folder the controller names in the dispatch, and name them in the report.

## Review Focus
1. **Two devices.** One buys treats and earns paws, the other does too and adopts a third cat while offline. The merge must keep paws at their max, count treats per device, and keep the first two adopted. Pin it in Task 1.
2. **A player who has never earned yen, at the stall.** Rows are disabled and YEN's note shows; nothing can be bought. Pin it in Task 2.
3. **SE 320×568 and landscape 844×390 with the tray, paws and 手帳.** The title row, tray, hearts, 中文 and またね are all in view with no sideways scroll. Pin it in Tasks 3 and 5.
4. **Midnight during a session.** The date at the trigger decides: a paw earned before midnight does not block one after it. Pin it in Task 5.
5. **Leaving with a 5-paw follower after 21:00 (no みお), or through 健二's talk instead of the boat.** Adoption is still offered, with the hero's own line. Pin it in Task 6.

---

### Task 1: `state.neko`, NK's rules, 健二's hours, the data and the versions

**Files:**
- Modify: js/40_core.js. Add `neko` to defaultState (near 364–377). Add a `neko` block to normalizeState (the `obj()`/`num()` pattern, 443–466).
- Modify: sync-core.js. Add a `neko` branch in mergeStates (172), per spec §9.
- Create: js/71z_nk.js. This task covers NK's state API and rules only; Task 2 adds the UI.
- Modify: events.js:
  - EVENTS_VERSION 104;
  - `CAST.kenji.hours`, per spec §1.4;
  - `CAST.mio`: name 藤井 みお, kana ふじい みお, role ねこの会, a HERO look per §1.1, bio, hours `[[10, 21, 'nekojima', 'stall']]`;
  - `TOWN.SPOTS.nekojima.stall`;
  - `TOWN.NK`, shape below;
  - the new `TOWN.NADE.pop` keys of spec §6.1, each `[ja, zh]`. Reuse existing keys where the word is the same (check `fuwa`).
- Modify: js/80_tts.js. Add `CAST_VOICE.mio`: a female voice plus rate (and pitch) that no other entry uses.
- Modify: js/71z_neko.js. Update `shutSay` and the comment at `ask` to 10:00〜21:00.
- Modify: scripts/check-events.js. Check TOWN.NK:
  - the goods' ids and prices are whole yen;
  - the cats table's ids are NADE cats, and fav/hate are goods ids;
  - every cond is one of `still10 fetch3 brush2 pounce5 peek3 all6`;
  - every line has its Chinese and ruby marks;
  - `mio` has a CAST_VOICE.
- Modify: index.html and sw.js. Set CACHE to `'nq-v1.22.2-test.4'`, and add the js/71z_nk.js tag and its precache entry.
- Modify: tests/e2e/test_cruise_places.py (252–274, 276+, 412–431) and tests/e2e/test_cruise.py (545–556, 918–931, 1249–1252). Their 14:00 and 16:00 "no 健二 at the harbour" assertions move to 21:00. Keep the beach at 8.
- Test:
  - tests/sync-core.test.js;
  - tests/events.test.js;
  - new tests/e2e/test_nekojima_shop.py (PORT 8842), added to scripts/test.sh.

**Interfaces:**
- Consumes:
  - `yenSpend(n)`, `yenEarned()`, the yen balance, `todayStr()`, `saveState()`, `deviceId` (as `purse.spent` uses it);
  - `TOWN.NK`, `TOWN.NADE`.
- Produces (js/71z_nk.js, global `NK`):
  - **Data:**
    - `NK.GOODS: [{ id, ja, zh, price, kind: 'used'|'kept' }]`, in spec §3.1's order.
    - `NK.CATS: { [catId]: { fav: goodId|null, hate: goodId|null, cond: string|null, adopt: boolean } }`, per spec §4.3. `adopt` is true for the 9 island cats.
  - **みお and goods:**
    - `NK.met(): boolean` and `NK.meet(): void`.
    - `NK.has(goodId): boolean`. For `'oyatsu'` this means `NK.treats() > 0`.
    - `NK.treats(): number` is Σgot − Σused.
    - `NK.buy(goodId): 'ok'|'owned'|'full'|'yen'`. It pays through yenSpend. `'yen'` means short of yen, or `yenEarned() === 0`. `'full'` means 10 treats are held.
  - **Treats:**
    - `NK.fedToday(catId): boolean`.
    - `NK.feed(catId): boolean`. It is false if no treat is held or the cat was fed today.
  - **Paws:**
    - `NK.paws(catId): 0..5` and `NK.pawToday(catId): boolean`.
    - `NK.earn(catId, sess: { r70, fav, cond }): null|'paw'|'last'` applies spec §4.2:
      - one paw a day, by `todayStr()` at the call;
      - paws 1–4 need `r70`;
      - paw 5 needs `r70 && fav && cond`.
      - The caller passes `fav = cond` for ぶち, and `cond = true` for a cat whose cond is null.
  - **Discoveries:**
    - `NK.found(catId, 'fav'|'hate'|'cond'): void`.
    - `NK.tried(catId, goodId): void` and `NK.triedAll(catId): boolean` (all six tried).
    - `NK.fluff(catId): boolean`, true when counted (one a cat a day).
  - **Adoption:**
    - `NK.home(): string[]`.
    - `NK.adopt(catId): boolean`. It is false when two are home already, the cat is not an island cat, or it is adopted already.
    - `NK.adopted(catId): boolean`.
  - **Hints:**
    - `NK.hint(): { id, n, ja, zh }` is today's hint, per spec §7.3, kept for the day.
    - Once all are told it returns `{ id: null, ja, zh }` with the allTold line.
- `TOWN.NK` shape (events.js):
  - `goods: [[id, ja, zh, price, kind]]`;
  - `cats: { id: { fav, hate, cond } }`;
  - `intro: [[ja, zh] ×9]`;
  - `hello`;
  - `picks: { goods, book, hint, bye }`, each `[ja, zh]`;
  - `byeLine`;
  - `order: { oyatsu: [ja, zh], any: [ja with {N}, zh with {N}] }`;
  - `price: [ja with {P}, zh with {Z}]`;
  - `full`;
  - `hints: { id: [[ja, zh], [ja, zh]] }` for all 13 cats;
  - `allTold`;
  - `adopt: { kenji, leave: { id: [ja, zh] } ×9, ask, yes, wait, take: { id } ×9, waitAns, full: [×3], hero: { id } ×9, family: [ja, zh with {N}] }`;
  - `label: { paw: ['なかよし', '感情變好了'], last: ['だいすき', '最喜歡你了'] }`.

  The lines are spec §7.1, §7.2, §7.3 and §8.2, verbatim. The nine-cat lines put each name in place of (name).

- [ ] **Step 1: write the failing tests.**
  - tests/sync-core.test.js, `neko merge`. Each spec §9 rule is one assertion, including:
    - home `[{tora, d1}, {mike, d2}]` merged with `[{tora, d1}, {kuro, d3}]` gives `['tora', 'mike']`;
    - treats `got {A: 3}` with `{A: 2, B: 4}` gives `{A: 3, B: 4}`;
    - bond `{paws: 3, fav: true}` merged with `{paws: 4, tried: ['ball']}` gives `{paws: 4, fav: true, tried: ['ball']}`.
  - tests/events.test.js:
    - TOWN.NK has spec §3.1's 6 goods and prices;
    - spec §4.3's cats table matches exactly;
    - 13 cats × 2 hints, and 9 leave / take / hero lines;
    - every entry has its zh.
  - test_nekojima_shop.py, `test_nk_rules` (a page with state set; no UI):
    - `NK.buy` returns `'ok'` for each good, then `'owned'` for kept goods;
    - treats reach 10, then `'full'`; with `yenEarned() === 0`, `'yen'`;
    - `NK.feed` works once a cat a day;
    - `NK.earn` gives one paw a day, and paw 5 only with `fav && cond`;
    - `NK.adopt` accepts two cats, then refuses; it refuses town cats.
  - test_cruise_places.py, `test_kenji_ferries_10_to_21`:
    - 20:00 at the harbour: 健二 offers 「ねこじま、いくか？」;
    - 21:00: not at the harbour, and he is at the izakaya;
    - 8:00: at the beach;
    - the shut note reads 「…10:00〜21:00…」.
- [ ] **Step 2: run them and watch them fail** with `NK is not defined`, the missing `TOWN.NK` and the old hours.
- [ ] **Step 3: implement** the state, the merge, NK's API, the data, the hours, the check-events rules and the versions.
- [ ] **Step 4: run them and watch them pass.**
  - `node scripts/check-events.js && node --test tests/`.
  - `.venv/bin/python3 -I tests/e2e/test_nekojima_shop.py`.
  - tests/e2e/test_cruise_places.py and tests/e2e/test_cruise.py in full.
- [ ] **Step 5: commit** 「test: 猫島認養（一）：存檔裡的好感和貓用品、健二開船到 21 點、ねこの会的資料」.

### Task 2: みお and her stall: the talk, the goods list, the notebook and today's hint

**Files:**
- Modify: js/71z_neko.js:
  - draw the stall (spec §2) on the quay by the landing;
  - give it the PLACE_USE thing `nkStall` (name 「ねこの会」) and its walk block (NEKO.BLOCKS, WALK_BLOCK.nekojima);
  - move a cat's spot, not its home, if the stall needs the room.
  - The stall is packed after 21:00 (no みお) and absent during a tour.
  - みお is drawn as the town's people are, at her spot.
- Modify: js/71z_nk.js. Add the UI below, `NK.lines(add)`, and the six goods' pictures. The pictures are flat, in PICS_TOWN's style, and readable at 40 px; the goods list, the tray and the notebook all use them.
- Modify: js/71c_town.js. TOWNEV.talk hands `mio` to `NK.talk(yard)`, and talkLines() calls `NK.lines`.
- Modify: css/app.css, for the `nk-` modal rows, the notebook pages and the popup in `.got`'s look.
- Test: tests/e2e/test_nekojima_shop.py.

**Interfaces:**
- Consumes: Task 1's NK API and TOWN.NK; `openModal`, `yenIcon`, `yenStr`, YEN's `priceTag` style; `TALK.open`; `speakAs`; `SND`.
- Produces:
  - `NK.talk(yard): void` plays her introduction once (§7.1, which ends with the notebook popup and `NK.meet()`), then her greeting and the four picks (§7.2).
  - `NK.shop(): void` is the goods modal (§3.2).
  - `NK.book(catId?): void` is the notebook (§5), opened at catId's page.
  - `NK.stallOpen(): boolean` is true for 10 ≤ hour < 21 when not on a tour.
  - `NK.pic(goodId): string` is the good's SVG markup (viewBox 0 0 40 40).
  - `NK.lines(add): void` covers every voiced TOWN.NK line, in みお's voice, the hero's or 健二's.

- [ ] **Step 1: write the failing tests** in test_nekojima_shop.py.
  - `test_the_stall_is_seen_off_the_boat`:
    - at 390×844 and at 1280×800, after `NEKO.ride('nekojima')` from the harbour at 12:00, `.use-btn[data-use="nkStall"]` is inside the viewport, and `elementFromPoint` at its middle hits it.
    - No cat spot is within 60 px of the stall's block.
  - `test_mio_is_there_10_to_21`:
    - at 12:00 `.npc-mio` is present;
    - at 19:30 the paper lantern hangs at the table's corner;
    - at 21:30 she is absent and the stall is drawn packed;
    - on t9's tour there is no stall.
  - `test_her_introduction_once_then_her_picks`:
    - the first talk's lines equal TOWN.NK.intro, then the popup shows, and `state.neko.met === todayStr()`;
    - the next talk is the greeting plus 4 picks, in §7.2's order.
  - `test_buying_the_goods`:
    - for each good, the talk shows the hero's order line and her price line with its reading;
    - yen spent rises by the price; kept goods' rows then show もってる, disabled;
    - treats stop at 10 with TOWN.NK.full;
    - **(Review Focus 2)** a fresh account with no yen earned gets every row disabled and YEN's note.
  - `test_the_notebook`:
    - 13 pages in order; a cat never met shows 「？」 and its place;
    - `NK.found('tora', 'fav')` shows the zabuton's picture;
    - an adopted cat's page has its 家族 line.
  - `test_todays_hint`:
    - the order follows §7.3;
    - the same hint repeats the same day; the next day gives the next one;
    - when all have been told, the allTold line.
  - `test_the_modals_fit_every_size`: all 8 sizes; rows, the 中文 toggle and the close button in view; no sideways scroll.
  - `test_her_lines_reach_talkLines`: every TOWN.NK voiced line appears with its speaker's voice.
- [ ] **Step 2: run them and watch them fail.**
- [ ] **Step 3: implement.** Save shots of the stall at 390 and 1280, the goods list and a notebook page.
- [ ] **Step 4: run them and watch them pass.** Run test_nekojima_shop.py and test_nade.py in full, plus the node checks.
- [ ] **Step 5: commit** 「test: 猫島認養（二）：ねこの会的攤位、志工みお、買貓用品、ねこ手帳、每日提示」.

### Task 3: The card's tray, and the treat, the box and the zabuton

**Files:**
- Create: js/71z_nade_goods.js (global `NADE_GOODS`).
- Modify: js/71z_nade.js:
  - `open` builds the kit and calls `NADE_GOODS.open(kit)`;
  - `down/moved/lift` hand the event to NADE_GOODS while a good is held;
  - `end` calls `NADE_GOODS.close()`;
  - add the `RUN.goods` test hook.
- Modify: js/71z_nade_art.js:
  - new poses `box` (the box drawn over the body, the head and paws over its rim), `boxhide` (ears and eyes only, the peek), `stuck` and `zabuton` (the loaf over the cushion);
  - the zones follow through the shared geometry. In `box` and `boxhide` only the head's zones are live.
- Modify: css/app.css: `.nade-tray`, the slots, and the landscape right-column grid.
- Modify: index.html and sw.js: js/71z_nade_goods.js, before 71z_nade.js.
- Test: new tests/e2e/test_nade_goods.py (PORT 8843), added to scripts/test.sh.

**Interfaces:**
- Consumes: Task 1's `NK.has/treats/fedToday/feed/tried/found`, `NK.CATS` and `NK.GOODS`; Task 2's `NK.pic` for the slots.
- Produces:
  - `NADE_GOODS.open(kit): HTMLElement|null` returns the tray, or null when the hero has no goods.
  - `NADE_GOODS.held(): string|null`.
  - `NADE_GOODS.down(at, e)`, `.move(at, e)` and `.up(at, e)` each return a boolean, true when the event was used.
  - `NADE_GOODS.close(): void`.
  - `NADE_GOODS.session(): { plays: {goodId: n}, pounce, fetch, brushings, peeks, still10 }`.
  - The kit (NADE.open builds it):
    - `{ id, ch, stage, layer /* <g> over the cat, stage units 360×440 */, still }`;
    - `st()` and `set(k, v)` (a card state, then redraw);
    - `hold(k, v, ms)`, `pop(key, at, o)`, `label(part, at)`;
    - `mood(delta)` (through setMood and raise, so the marks answer);
    - `after(ms, f, key)`, `ready(key, ms)`, `T(ms)`, `zoneAt(at)`, `headBox()`;
    - `played(goodId, how: 'play'|'hate')`.
  - `played` applies spec §4.3's mood per play: 最愛 +20, liked +10, hate −10; the treat +15, or +25 for its 最愛. It also calls `NK.tried`, and `NK.found` for fav and hate.
  - `NADE.run('goods', name, ...args)` forwards to test hooks: `take(goodId)`, `session()`.

- [ ] **Step 1: write the failing tests** in test_nade_goods.py. Use test_nade.py's PET helpers, copied or imported.
  - `test_no_tray_without_goods`, then `test_the_tray_shows_the_goods`:
    - one slot per kept good, plus the treat with its count;
    - every slot is at least 44×44.
  - `test_the_tray_fits_every_size` (Review Focus 3): at all 8 sizes, the tray, hearts, 中文 and またね are in view, with no sideways scroll.
  - `test_a_treat`:
    - held still by the mouth: くんくん, ペロペロ, then after about 3 s ペロリ;
    - treats drop by 1, `NK.fedToday`, and the slot is greyed with あした;
    - a move over 12 px mid-lick: きょとん, and the lick waits;
    - みかん: ゴロン into the belly pose; mood +25 for みかん, +15 for others.
  - `test_the_box`:
    - じーっ, ぴょん, すっぽり; pose `box`; head strokes still count in the box;
    - ぎん: ツーン first, in after about 2 s;
    - あずき: `boxhide`, ひょこっ every 1–2 s, and a head tap while it peeks counts `peeks`;
    - みかん: ムギュッ, `stuck`, then back out, with mood −10;
    - taken back from the tray: the cat comes out.
  - `test_the_zabuton`:
    - ふみふみ, lies down, すやすや;
    - だいきち left untouched 10 s: ゴロゴロ and `still10` true; a touch restarts the 10 s;
    - こてつ: ケリケリ and a hate, and the cushion is gone.
  - `test_reduced_motion_still_counts`: every play above completes and counts.
- [ ] **Step 2: run them and watch them fail.**
- [ ] **Step 3: implement.** Save shots of the tray at 390 and 844×390, the cat in the box, ぎん's ツーン, あずき's peek, みかん stuck, and the zabuton.
- [ ] **Step 4: run them and watch them pass.** Run test_nade_goods.py and test_nade.py in full, plus the node checks.
- [ ] **Step 5: commit** 「test: 嚕貓卡片的道具列：零食、紙箱、坐墊」.

### Task 4: The teaser, the brush and the bell ball

**Files:**
- Modify: js/71z_nade_goods.js.
- Modify: js/71z_nade_art.js: the pose `crouch`, the paws `pounce`, the mouth `ball`, and a new state `fur: 'flat'|'puff'`.
- Modify: css/app.css.
- Test: tests/e2e/test_nade_goods.py.

**Interfaces:**
- Consumes: Task 3's kit and `played`.
- Produces: `session().pounce`, `.fetch` and `.brushings` counts; `NK.fluff` called on each completed brushing.

- [ ] **Step 1: write the failing tests.**
  - `test_the_teaser`:
    - the tip wiggling within reach for about 1 s: crouch, then フリフリ, then the pounce シュッ;
    - pulled away within 0.4 s: スカッ, a play with +5 more;
    - not pulled away: パシッ and カプカプ, a play;
    - こてつ after 5 pounces: こてん;
    - だいきち: ふぁ〜 as a hate; ぎん: ツーン as a hate; the teaser goes back to the tray.
  - `test_the_brush`:
    - strokes with the fur give ふわふわ tufts, and 4 of them make a brushing;
    - a stroke against the fur is a dislike stroke;
    - おもち: `brushings === 2` after 8;
    - a brushing adds 毛玉 once a cat a day;
    - ミケ: ペシッ as a hate; あずき: カプッ as a hate.
  - `test_the_ball`:
    - a tap rolls it there: コロコロ and `SND.play('suzu')`;
    - a cat chases and bats it: チリン, a play; ミケ bats again;
    - クロ: パクッ, the mouth `ball`, back to the foot, ポトッ, `fetch + 1`;
    - おもち: ビクッ with `fur: 'puff'`, as a hate.
  - `test_reduced_motion_still_counts`: extended to these three.
- [ ] **Step 2: run them and watch them fail.**
- [ ] **Step 3: implement.** Save shots of the crouch, the pounce, the brush's tufts, クロ carrying the ball, and おもち puffed.
- [ ] **Step 4: run them and watch them pass.** Run test_nade_goods.py and test_nade.py in full, plus the node checks.
- [ ] **Step 5: commit** 「test: 嚕貓卡片的道具：逗貓棒、梳子、鈴鐺球」.

### Task 5: Bonds in the card: the paws, the 手帳 button, and the rules

**Files:**
- Modify: js/71z_nade.js:
  - the title row: 5 paw icons and the 「手帳」 button (when `NK.met()`) opening `NK.book(id)`;
  - `NK.earn(id, sess)` is called when mark 70 rises and on each `played`;
  - a walk-off ends the session with no earn after it;
  - the moment: the paw fills with a bounce, `playSfx('up')`, and the label TOWN.NK.label.paw, or .last at paw 5.
- Modify: js/71z_nade_goods.js: build `sess.fav` and `sess.cond` from the session and NK.CATS:
  - still10 → `still10`;
  - fetch3 → `fetch ≥ 3`;
  - brush2 → `brushings ≥ 2`;
  - pounce5 → `pounce ≥ 5`;
  - peek3 → `peeks ≥ 3`;
  - all6 → `NK.triedAll(id)`;
  - null → true.
  - `fav` is `plays[fav] ≥ 1`. For ぶち, fav = cond.
  - Each met condition calls `NK.found(id, 'cond')`.
- Modify: css/app.css: `.nade-paws` and `.nade-book`.
- Test: tests/e2e/test_nade_goods.py.

**Interfaces:**
- Consumes: Task 1's `NK.earn/paws/pawToday/found/book`, and Task 3–4's `session()`.
- Produces: `NADE.now().paws`.

- [ ] **Step 1: write the failing tests.**
  - `test_the_title_row`:
    - 5 paws, with NK.paws(id) of them filled;
    - the 手帳 button shows only after みお is met, and opens this cat's page;
    - the title row fits at 320×568 and 844×390 (Review Focus 3).
  - `test_one_paw_a_day_at_the_third_heart`:
    - mood to 70: paws 1, なかよし and the chime;
    - again the same day: still 1;
    - with `todayStr` stubbed to the next day: 2.
  - `test_the_fifth_paw_per_cat`: for each of the 9 island cats and しお, at paws 4 and mood 70:
    - without 最愛: no paw;
    - with 最愛 but no condition: no paw;
    - both: paw 5 and だいすき.
  - `test_a_walk_off_earns_nothing`: ぎん's fifth stroke in a row sends it off, and no paw follows in that session.
  - `test_midnight_during_a_session` (Review Focus 4):
    - a paw earned under day 1;
    - `todayStr` flips to day 2 mid-session, and a 最愛 play with mood still ≥ 70 earns the next paw.
  - `test_discoveries_are_kept`: bond.fav, bond.hate, bond.cond and `tried` after the matching plays.
- [ ] **Step 2: run them and watch them fail.**
- [ ] **Step 3: implement.** Save shots of the paws at 390 and 844×390, and the だいすき moment.
- [ ] **Step 4: run them and watch them pass.** Run test_nade_goods.py and test_nade.py in full, plus the node checks.
- [ ] **Step 5: commit** 「test: 嚕貓卡片的好感腳印：一天一格、第五格要最愛和條件、手帳按鈕」.

### Task 6: 猫島 by bond: the greeting, following, and adoption at the boat

**Files:**
- Create: js/71z_neko_bond.js (global `NEKOBOND`).
- Modify: js/71z_neko.js:
  - `NEKO.kit()` for NEKOBOND (below);
  - `NEKO.mount` calls `NEKOBOND.mount(yard)` on 猫島;
  - adopted cats are neither drawn nor in PLACE_USE;
  - the leave path (the boat's `fune`, or 健二's back pick, then yes) calls `NEKOBOND.leave(yard, go)` before `ride('harbor')`;
  - the ride's fade shows the cat aboard;
  - after arrival at the harbour, the family card.
- Modify: js/71z_nk.js: `NK.adoptTalk(yard, catId, done)` plays spec §8.2's lines, for each case.
- Modify: css/app.css: `.nk-family`.
- Modify: index.html and sw.js: js/71z_neko_bond.js.
- Test: new tests/e2e/test_neko_bond.py (PORT 8844), added to scripts/test.sh.

**Interfaces:**
- Consumes: Task 1's `NK.paws/home/adopt/adopted`; NEKO's private walk, put, arrive and free (exposed through the kit); `yh` (sampled each frame to build the hero's trail).
- Produces:
  - `NEKO.kit(): { ids(), where(id), free(id), busy(id, on), walkTo(id, [x, y], then), sit(id, face) }`. Land units; `busy` keeps a cat out of the strolls and doings.
  - `NEKOBOND.mount(yard): void`.
  - `NEKOBOND.leave(yard, go): boolean` is true when it takes over the departure.
  - `NEKOBOND.greeter(): string|null` and `NEKOBOND.follower(): string|null` (test hooks).
  - `NK.adoptTalk(yard, catId, done(adopted: boolean)): void`.

- [ ] **Step 1: write the failing tests** (with motion and `NEKO.setPace`, unless the test says otherwise).
  - `test_a_two_paw_cat_greets_off_the_boat`:
    - after `ride('nekojima')`, the top cat with 2 or more paws comes within 80 px of the hero and sits;
    - it goes back once he walks away, or after 15 s;
    - ties go by spec §8.1's order.
  - `test_a_four_paw_cat_follows`:
    - the hero walks 300 px; the follower ends 50–70 px behind him, on his path;
    - it sits when he stops; it waits while another cat's card is open.
  - `test_gin_follows_far_and_looks_away`: ぎん follows 110–130 px behind; when the hero faces it, it sits looking away.
  - `test_adoption_with_room`:
    - tap the boat, then yes: 健二's line, then みお's leave line for that cat, then the ask;
    - pick yes: her take line, then the ride; at the harbour, the family card with the name;
    - `NK.home()` includes the cat, and back on 猫島 it is not drawn and has no `.use-btn`.
  - `test_adoption_wait`: the waitAns line; the cat is not adopted and follows again after the next landing.
  - `test_adoption_full`: with two adopted, her three lines; the cat is not adopted.
  - `test_after_21_or_through_kenji` (Review Focus 5):
    - at 21:30: 健二's line, then the hero's own line for the cat; yes adopts it;
    - leaving through 健二's talk on the island instead of the boat: the same flow.
  - `test_reduced_motion_adoption`: nothing walks, and leaving with a 5-paw cat still plays the talk.
  - `test_a_tour_keeps_them_still`: on t9's tour there is no greeting, following or adoption.
- [ ] **Step 2: run them and watch them fail.**
- [ ] **Step 3: implement.** Save shots of a greeting, following, the adoption talk, the family card and the refusal.
- [ ] **Step 4: run them and watch them pass.** Run test_neko_bond.py, test_nade.py and test_cruise_places.py in full, plus the node checks.
- [ ] **Step 5: commit** 「test: 猫島的貓會迎接、跟著主角，好感滿了在船邊認養（最多兩隻）」.

### Task 7: Adopted cats in the yard

**Files:**
- Create: js/71z_yardcats.js (global `YCATS`).
- Modify: js/71z_neko.js: export `NEKO.art(id, pose, face): string`, the side-on markup for pose sit/curl/walk/home in the cat's coat (today's drawing functions; no island constants).
- Modify: js/71a_yard.js: renderOutside calls `YCATS.mount(y, place)` after `NEKO.mount`.
- Modify: js/71b_places.js:
  - yDo passes `{ at: t.cardAt }` to `NADE.open`;
  - the yard's PLACE_USE gains YCATS's cat entries: getters for box and go, `card: id`, `cardAt: 'yard'`.
- Modify: js/71z_nade.js: `NADE.open(yard, id, o = {})`. With `o.at === 'yard'`:
  - the backdrop is BG `yard`;
  - sleep is read from the YCATS element;
  - 「またね」's answer plays on the YCATS element.
- Modify: js/71z_nade_art.js: BG `yard` (the lawn and the house's wall), by day and night with `dn()`/`dns()`.
- Modify: css/app.css (`yc-`, if any).
- Modify: index.html and sw.js: js/71z_yardcats.js.
- Test: new tests/e2e/test_yard_cats.py (PORT 8845), added to scripts/test.sh.

**Interfaces:**
- Consumes: `NK.home()`, `NEKO.art`, `NEKO.COAT`, `yScale`, `yRoute('yard', …)`, `yardPlaced()`, `useBtnAt`.
- Produces:
  - `YCATS.mount(yard, place): void`;
  - `YCATS.where(id): [X, Y]|null` (hero units);
  - `YCATS.strollNow(id): void` and `YCATS.setPace(k): void`;
  - `YCATS.el(id): Element|null` (for NADE's answer and sleep).
- Spots (hero units; the implementer fixes them by shot):
  - the door step, under the tree, the lawn by the path, beside the mailbox;
  - for placed wares: on the engawa (asleep), beside the pond (じーっ), beside the stone lantern and the tanuki;
  - 60 px apart, clear of the LANE's middle, the door's entry spot (−60..10, −10..26) and the wares' taps.

- [ ] **Step 1: write the failing tests.**
  - `test_no_cats_until_adopted`.
  - `test_two_cats_live_in_the_yard`:
    - each is inside an `svg.land` with `nj-` classes, scaled by yScale, with `z-index` 300 − Y;
    - their buttons are in view at 390×844.
  - `test_they_stroll_sit_and_curl` (with motion, setPace): spots change; a cat curls 6 s after sitting.
  - `test_wares_become_spots`: with the engawa placed, a cat may sleep on it; with the pond, a cat sits by it with じーっ.
  - `test_at_night_they_curl_by_the_door`: at 20:00 both are curled within 80 px of the door step.
  - `test_a_greeting_when_the_hero_comes_out`: out of the door, the first free adopted cat comes within 80 px.
  - `test_a_tap_opens_the_card_over_the_yard`:
    - the hero walks over; `.nade-card` uses the yard backdrop; the paws are 5 of 5;
    - a treat works;
    - 「またね」 plays its answer on the yard cat.
  - `test_reduced_motion_keeps_them_still`.
- [ ] **Step 2: run them and watch them fail.**
- [ ] **Step 3: implement.** Save shots of the yard at 390 and 1280, by day and by night, with two cats, and a card over the yard.
- [ ] **Step 4: run them and watch them pass.** Run test_yard_cats.py, test_shop.py, test_nade.py and test_nade_goods.py in full, plus the node checks.
- [ ] **Step 5: commit** 「test: 認養的貓住進院子：散步、睡覺、迎接主角，點了打開嚕貓卡片」.
