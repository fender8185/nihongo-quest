# 嚕貓 v2 and the review fixes: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to carry out this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A cat-only petting close-up with 13 distinct, named cats, plus every fix from the player's-eye review, pushed to `test` as nq-v1.22.2-test.3.

**Architecture:**
- The work stays inside the existing vanilla-JS PWA.
- The card's art moves into a new js/71z_nade_art.js. js/71z_nade.js keeps the engine.
- Island scene behaviour stays in js/71z_neko.js. Town cat drawings stay in their place files.
- Cruise staging stays in js/71k_cruise.js and events.js.

**Tech stack:**
- Classic scripts sharing one global scope; SVG scenes.
- e2e tests: Python with tests/e2e/cdp.py (headless Chrome).
- Node checks: scripts/check-events.js and tests/events.test.js.

**Spec:** docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md
**Reference art:** docs/superpowers/specs/assets/2026-12-02-nade-v2-mock.html

## Global Constraints
- **Branch:** `test` only. Never main. Commit per task. Never push; the controller pushes.
- **Versions:** EVENTS_VERSION 103; sw.js CACHE `'nq-v1.22.2-test.3'`. Add new script files to index.html and to sw.js's precache list.
- **CSS:** new classes prefixed: `nade-` for the card, `nj-` for the island, `talk-` for the talk card.
- **Sizes:** 320×568, 360×640, 375×667, 390×844, 430×932, 768×1024, 1280×800, and 844×390 landscape.
  - The title, options and buttons are visible from the start.
  - No sideways scroll.
- **Japanese:** natural. Voiced lines carry no 〜, no repeats and no leading interjections. Laughs and cries are SFX.
- **Chibi:** no drawn arms on the hero; a floating hand only. The card has no hero at all now.
- **Reduced motion:** no looping motion; state changes still show.
- **Tests:**
  - Each task's e2e file runs alone: `.venv/bin/python3 -I tests/e2e/<file>.py`.
  - Node checks: `node scripts/check-events.js && node --test tests/events.test.js`.
  - Do not run scripts/test.sh; the controller runs it once at the end.
  - Taps in new tests go through `elementFromPoint` at the target's middle. Don't use `.click()` on a found element, because it skips hit-testing (B4).

## Review Focus
1. **A 320×568 reply card with a wrong pick.** `.talk-why` grows the card; every option must still be reachable by scrolling.
2. **A cat tapped mid-walk, or while curled, then 「またね」.** The card's opening state matches the scene, and the scene answer fits the pose. Pin it in Task 5.
3. **A real finger rubbing the chin or a cheek while the head leans.** The strokes keep counting. Pin it in Task 5 with a 56-unit to-and-fro chin rub and a 30-unit cheek rub at 150 px/s.
4. **Landscape 844×390.** The card's column layout shows the title, hearts, 中文 and またね without scrolling. Pin it in Task 4.
5. **Every one of the 13 cats reachable by a real tap at 390×844 and 320×568,** at its place and hours. Pin it in Task 3.

---

### Task 1: Talk cards that fit an SE, and the line fixes (A1, A7, A9, A10, A15)

**Files:**
- Modify: css/app.css (`.talk`, `.talk-card` around lines 1306–1400).
- Modify: events.js (the lines in spec §4 A7, A9, A10, A15).
- Create: tests/e2e/test_talk_fit.py. Add it to scripts/test.sh beside the cruise tests.
- Modify: tests/events.test.js, if a line test pins old text.

**Interfaces:**
- Consumes: TALK (js/7x talk code), and TOWN.CRUISE trips and TOWN.EVENTS `ask` items.
- Produces: nothing new.

- [ ] **Step 1: write the failing test** `test_every_reply_card_fits_or_scrolls_on_an_se`.
  - At 320×568 mobile, open each `ask` of trips t1–t10 and of every TOWN.EVENTS event in the place where it is played. Use `TALK.open` on the yard with that line list.
  - Assert, for each card:
    - the first option's top is at most 568;
    - after scrolling `.talk`, each option's bottom can be brought to at most 568;
    - the same after one wrong pick adds `.talk-why`.
  - Also assert that at 360×640, 390×844 and 768×1024 every option is visible without scrolling, as today.
- [ ] **Step 2: run it.** Expect FAIL on t3, t5–t10 cards (A1 counts).
- [ ] **Step 3: implement.**
  - `.talk`: `overflow-y: auto; overscroll-behavior: contain; max-height: 100vh; max-height: 100dvh`.
  - Keep a tap anywhere on the backdrop going on.
  - Below 340 px wide (container or media query): the reply card's face moves above the options, and the options take the full width.
- [ ] **Step 4: run the test.** Expect PASS.
- [ ] **Step 5: lines.** Apply spec §4 A7, A9, A10 and A15 exactly. Run `node scripts/check-events.js && node --test tests/events.test.js` and expect PASS. Run tests/e2e/test_cruise.py and expect ALL PASS: the trips still play.
- [ ] **Step 6: commit** with the message 「test: 對話卡在 SE 上能捲動、選項不再被切掉；幾句台詞修正」.

### Task 2: Cruise staging (A2, A3, A4, A5, A6, A8, A11, A12, A14, the cruise toast on 猫島)

**Files:**
- Modify: js/71k_cruise.js (the speaker to the front, and the marker, during a line; 健二 landing; A14's bubble order).
- Modify: events.js (t7–t10 stops' `cam`, spots and `move` for A3, A4, A5).
- Modify: js/71z_ship.js (t7 lunch chef framing, if needed).
- Modify: js/71c_town.js (soba camera on entry, A6; no redraw while seated, A8; pot steam, A8; the cruise toast not on 猫島).
- Modify: js/71z_neko.js (gulls by day only, A11; the bell tap's `go` at the top of the steps, A5).
- Modify: css/app.css.
- Tests: tests/e2e/test_cruise.py and test_cruise_places.py.

**Interfaces:**
- Consumes: CRUISE's line hooks (where a tour line opens and closes), TALK.
- Produces: a CSS class `cr-speaking` on the speaking `.tourist` (or cast element) while their line is open.

- [ ] **Step 1: write the failing tests.**
  - `test_the_speaker_comes_to_the_front_while_talking`:
    - For every line in t7–t10 at 390×844 (pace as in the trip tests), when the line opens, the speaker carries `cr-speaking`.
    - An `elementsFromPoint` grid over the speaker's box finds them on top in at least 70% of points.
    - The class is gone when the line closes.
  - `test_t7_to_t10_speakers_are_in_frame`: each line's speaker box is at least 60% inside the 390×844 viewport when the line opens.
  - `test_the_t7_chef_is_in_view_at_lunch`.
  - `test_the_neko_shrine_bell_is_rung_at_the_top`:
    - During t9's bell lines, ゆうた and the hero stand on the top step's band.
    - The off-tour 貓神社 tap walks the hero to the top.
  - `test_entering_soba_in_genzos_hours_shows_him` (at 390).
  - `test_soba_is_not_redrawn_while_the_hero_sits_and_the_pot_is_cold_out_of_hours`.
  - `test_kenji_lands_with_you_back_from_the_island`.
  - `test_no_gulls_on_the_island_at_night`.
  - `test_ais_reply_waits_for_kens_bubble`.
  - `test_the_cruise_toast_is_not_shown_on_the_island`.
- [ ] **Step 2: run them.** Expect FAIL.
- [ ] **Step 3: implement** spec §4 A2–A6, A8, A11, A12, A14 and the toast rule.
  - The front-of-clump rule is generic, for every trip. The marker is a small ▼ over the head, prefixed `cr-`.
- [ ] **Step 4: run** test_cruise.py and test_cruise_places.py. Expect ALL PASS, including the old trip tests.
- [ ] **Step 5: commit** with the message 「test: 導覽時說話的人站到前面、t7–t10 說話的人在畫面內、主廚入鏡、神社在台階上搖鈴、そば処一進門看到源三、健二陪你下船、夜裡島上沒有海鷗」.

### Task 3: The scene's cats (B1, B4, B5, B10–B14, C8, the scene features, ちゃちゃ's 茶白)

**Files:**
- Modify: js/71z_neko.js (doings by pose; arriving; route margins; hai's walk-off; ko1's float; no head flip; black ear over black patch; hook tail and notches; bobtail).
- Modify: js/71c_town.js (しお's neckerchief in `harborCat`; ゆず on a folded towel at 月の湯).
- Modify: js/71n_class.js (ちゃちゃ: 茶白 coat, red collar and gold bell, the poster's face).
- Modify: js/71y_yudori.js (なつ's obi bow; the 「花月」 tag clear of the cat).
- Modify: js/71b_places.js, or the cats' PLACE_USE, for the `go` spots beside the town cats (B5).
- Modify: css/app.css (doings keyed by pose).
- Modify: tests/e2e/test_nade.py (scene part), tests/e2e/test_cruise_places.py (`test_every_cat_answers_a_tap`, now tapped by coordinates).

**Interfaces:**
- Produces `NEKO.poseOf(id)`, returning `'walk' | 'sit' | 'curl' | 'home'` for an island cat, or `null`. Task 5 uses it to open asleep or in the belly pose.
- The report must state the final sides at 390 (viewer's left or right) of:
  - mike's and ko2's black ear and black patch;
  - shiro's blue eye;
  - ko3's grey eye patch;
  - tora's and hai's ear notches;
  - minato's grey ear.

  Task 4 must match them.

- [ ] **Step 1: write the failing tests.**
  - `test_a_curled_cat_never_meows_or_tumbles`: force each island cat into `curl` (NEKO.strollNow to a curl spot, or NEKO.setPace). Run its doing and its greeting. Assert no `meow` sound, and none of nj-pounce, nj-tumble, nj-roll, nj-yawn, nj-stretch.
  - `test_arriving_at_a_curl_spot_sits_first`.
  - `test_home_doings_play_once_on_arriving_home`.
  - `test_walkers_keep_off_the_crate_and_bench_tops`: sample walks at 7:00, the ko1 route of B11.
  - `test_hai_stays_away_a_while_and_comes_back_clear_of_the_statue`.
  - `test_ko1s_float_stays_when_ko1_walks`.
  - `test_heads_facing_us_do_not_mirror`: a walking cat's head markings keep their side.
  - `test_every_cat_can_be_tapped_by_a_finger`: at 390×844 and 320×568, at each place in hours, `elementFromPoint` at the middle of each of the 13 cats' buttons returns that button. A trusted tap opens its card.
  - `test_the_hero_stands_beside_the_town_cats`: the cat's box isn't covered by the hero after arrival.
  - Feature checks:
    - しお's scene drawing has the neckerchief;
    - ゆず has the towel under it;
    - ちゃちゃ has the 茶白 coat and the bell, and the poster face matches;
    - なつ has the bow;
    - だいきち has the hook and notch;
    - ミケ has the bobtail;
    - ぎん has the notch.
- [ ] **Step 2: run them.** Expect FAIL.
- [ ] **Step 3: implement** spec §3.
- [ ] **Step 4: run** tests/e2e/test_nade.py and tests/e2e/test_cruise_places.py. Expect ALL PASS.
- [ ] **Step 5: commit** with the message 「test: 島上睡著的貓不再喵喵叫翻跟斗、走路不踩箱子、ゆかた屋的貓點得到、主角站在貓旁邊；每隻貓在場景裡的特徵」.

### Task 4: The card v2: art, layout and content (spec §1.1–1.3, §1.6 text, §2, §5)

**Files:**
- Create: js/71z_nade_art.js:
  - the front-facing cat, ported from the mock's `cat()` with spec §1.3's amendments;
  - the per-cat look table;
  - every state the spec lists;
  - today's per-place `BG` backdrops, with day and night, moved here.
- Modify: js/71z_nade.js:
  - the card DOM: no hero bust, bubble, faces or hand;
  - title (name, and kind with ruby);
  - 5 hearts; 中文 pressed state; またね ≥44 px; the 「摸摸看」 hint;
  - the landscape column;
  - HTML pop and label layers;
  - zones following the new drawing, wired to today's engine.
- Modify: index.html and sw.js (the new script; CACHE `nq-v1.22.2-test.3`); events.js (TOWN.NADE `name`, `pop`, `part`, `kind.chashiro`; remove `say`; EVENTS_VERSION 103); scripts/check-events.js and tests/events.test.js; js/71c_town.js (`talkLines` without NADE); css/app.css.
- Modify: tests/e2e/test_nade.py (the card tests).

**Interfaces:**
- Consumes: Task 3's reported sides.
- Produces:
  - `NADE_ART.cat(id, state) → svg string`;
  - `NADE_ART.zones(id, state) → {zone: [shapes]}`;
  - `NADE_ART.bg(place, night)`.
  - Card hooks for Task 5: `pop(key, at)` and `label(part, at)`, which read TOWN.NADE; hearts set from the mood.

- [ ] **Step 1: write the failing tests.**
  - `test_the_card_has_no_hero_and_titles_the_cat_by_name`: 13 cats; name, and kind with ruby.
  - `test_the_card_fits_every_size_with_everything_visible`: the 8 sizes, including 844×390 in its column layout.
  - `test_hearts_follow_the_mood_marks`.
  - `test_pops_and_labels_show_chinese_only_with_zhongwen`.
  - `test_reduced_motion_draws_the_card_still` (falsifiable, as test.2's).
  - `test_the_cats_match_their_scene_sides`: Task 3's sides.
  - The content checks in tests/events.test.js:
    - names, pops and parts are well-formed;
    - `say` is gone;
    - `talkLines` has no NADE entries.
- [ ] **Step 2: run them.** Expect FAIL.
- [ ] **Step 3: implement.**
  - Compare the cats against the mock lineup at 390×844.
  - Save a contact sheet of all 13 in the task's shots folder for the review.
- [ ] **Step 4: run** tests/e2e/test_nade.py and the node checks. Expect PASS.
- [ ] **Step 5: commit** with the message 「test: 嚕貓特寫改版：只剩貓、正面大特寫、13 隻各有名字和樣子、愛心、擬聲擬態語」.

### Task 5: The card v2: touch and characters (spec §1.4–1.6)

**Files:**
- Modify: js/71z_nade.js (engine), css/app.css, tests/e2e/test_nade.py.

**Interfaces:**
- Consumes:
  - Task 4's `NADE_ART`, `pop` and `label`, and the hearts;
  - Task 3's `NEKO.poseOf(id)`.

- [ ] **Step 1: write the failing tests.**
  - `test_a_natural_chin_rub_keeps_counting_while_the_head_leans`: a 56-unit to-and-fro rub at 150 px/s for 5 s on mike's chin takes its mood past 70.
  - `test_a_small_cheek_rub_counts` (30 units).
  - `test_marks_wait_one_and_a_half_seconds`: a steady head rub reaches the belly no sooner than about 6 s.
  - `test_back_and_chest_strokes_count_with_fur_direction`.
  - `test_gin_warms_once_after_a_pause_and_its_eyes_do_not_follow`.
  - `test_gin_leaves_on_the_fifth_quick_stroke_not_after_a_pause`.
  - `test_a_curled_cat_opens_asleep_and_wakes_on_the_first_touch`.
  - `test_mikan_at_home_opens_belly_up`.
  - `test_paws_by_character`: relaxed → pads and ぷにぷに; chatty → ペシッ; kitten → カプッ; ぎん → ツーン; else サッ. The labels are まえあし or にくきゅう.
  - `test_no_slow_blink_while_busy_and_leaving_looks_cross`.
  - `test_eyes_follow_the_finger`.
  - `test_purr_vibrates_where_supported`: stub `navigator.vibrate`; at most one call per 150 ms; none under reduced motion.
  - `test_each_pop_fires_for_its_cause` (spec §1.6).
- [ ] **Step 2: run them.** Expect FAIL.
- [ ] **Step 3: implement** spec §1.4–1.6.
- [ ] **Step 4: run** tests/e2e/test_nade.py and test_cruise_places.py. Expect ALL PASS.
- [ ] **Step 5: commit** with the message 「test: 嚕貓：摸下巴和臉頰會算、反應放慢、傲嬌的ぎん會撒嬌一下、睡著的貓先叫醒、肉球依個性反應、眼睛跟著手指」.
