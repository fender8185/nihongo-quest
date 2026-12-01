# 嚕貓（なでなで）and 猫島's cats about — design

Date: 2026-12-02.

The user asked whether the cats walk and can be played with, and suggested a petting animation: 「嚕貓動畫🤔這應該非常吸引使用者」. They chose option B: a petting close-up, plus the cats walking about on 猫島. Their instruction was 「好照你建議的完成後推上test」: decide as recommended, build it, and push to `test` as `nq-v1.22.2-test.2` with no approval stops.

## 1. Goal

Petting a cat should be something a learner comes back to do for its own sake: warm, a little surprising, different for each cat. It should also leave a few Japanese words behind.

Success looks like this:
- tapping a cat you can reach opens a close-up where your finger strokes it;
- the cat answers where and how it is stroked: it purrs louder, squints, leans in, kneads, head-bumps and rolls over, and the belly may be a trap;
- each cat has a character of its own;
- 猫島 feels alive, with cats getting up and settling somewhere else;
- nothing here costs or earns anything, and nothing is saved.

## 2. What is there now

- **猫島 (js/71z_neko.js).** Ten cats, each fixed at one spot in one pose (`CAT_AT`, `POSE`, `COAT`). They have idle motion: tails sway, sleepers breathe, the white one grooms.
  - A tap walks the hero over (`go`), he crouches or looks up, and a pop shows the cat's say.
  - The cat then plays its one CSS reaction (`fx`/`fxc`, css `nj-*` around app.css:3400).
  - There is no touching and no second reaction.
- **Cats elsewhere in town**, each a `do` thing in PLACE_USE:
  - the harbour cat (`harbor` 'cat', fx `hcat`);
  - 月の湯's cat asleep on the bench (`sento` 'cat', fx `scat`, drawn in js/71c_town.js ~2321);
  - 公民館's poster cat (`kominkan` 'neko', fx `kcat`);
  - the cat on ゆかた屋's step (`yudori` 'neko', js/71y_yudori.js:512).
  - The town's awning cat (`town` 'cat') and 猫島's roof cat (`hachi`) are out of reach. They stay as they are.
- **The eating close-up** (EATSCENE, js/71m_eat.js, opened by YEN.eat in js/71l_yen.js) is the model for the new one.
  - It is an overlay card (`.eat-scene`, `.es-card`, app.css:541) with a 360 × 420 stage.
  - On the stage: the hero's head and shoulders (`heroArt`, from `HERO.head(look, 'bust')`) with mood faces (`face(m, t)`: drool, hold, bliss…), and floating hearts.
  - Below the stage: a speech bubble with ruby, a 中文 toggle and a button.

## 3. The close-up (NADE)

### 3.1 Opening and closing

- **Which cats.** The close-up opens for these 13:
  - 猫島: tora, mike, kuro, shiro, chatora, hai, ko1, ko2, ko3;
  - the town: the harbour cat, 月の湯's cat, 公民館's poster cat, ゆかた屋's cat.
  - Not for hachi (on the roof) or the town's awning cat. They keep their current tap.
- **The way in.** It is the same walk as now:
  1. A tap sends the hero over; he crouches or looks.
  2. The cat's in-scene greeting plays (its `fxc`, at most about 1.5 s) and its say pops.
  3. After the say (yDo's `open`: 900 ms), `NADE.open(yard, id)` opens the close-up.
  - Exception: hai's greeting must not walk it away. It greets by turning its head away (`nj-snub`, about 1.2 s) with a 「…」 pop, and its `nj-away` plays only after a close-up it left (§3.5).
  - 公民館's cat keeps its toast.
- **The way out.**
  - The 「またね」 button: the hero says the `bye` line, the card closes about 1 s later, and the in-scene cat plays its own reaction (`fxc`) once.
  - The cat leaving (§3.5) closes it too.
  - A route change (`hashchange`) closes it at once with no line.
  - A tap outside the card does nothing, so a stroke that slides off the stage never closes it.
  - Escape closes it as the button does.
- **Not with the 円 screens.** It never opens while an `.eat-scene` or a talk is open. Like any thing, it can't be reached while a talk card is up.
- **Nothing is saved.** No state, no sync, no points. `USED.mark` still marks the thing as tried, as every thing is.

### 3.2 Layout and sizes

- **The overlay.** It is laid out like `.eat-scene`: fixed, centred, dimmed behind, the `talkIn` entrance. All classes are prefixed `nade-`.
- **The card holds, top to bottom:**
  1. the cat's kind as a title (Japanese with ruby, e.g. 「{三毛猫|みけねこ}」);
  2. the stage;
  3. the bubble (the hero's line, ruby; the Chinese under it when 中文 is on);
  4. a row with the 中文 toggle and the 「またね」 button.
- **Stage size.**
  - At 360×640 the stage is at least 300 px wide.
  - At every size, the title, the whole stage, the bubble and the button row are on the screen from the start, with no scrolling.
  - On tablets and wide screens the card stops growing at about 420 px.
  - The sizes checked: phones 360–430 px wide, iPhone SE 320×568 and 375×667, a tablet at 768×1024, and wide at 1280×800.
  - The page never scrolls sideways.
- **Touch.** The stage has `touch-action: none`, so a stroke never scrolls or zooms the page.

### 3.3 The picture

- **The stage.** It uses the same 360 × 420 frame as EATSCENE.
  - The hero's head and shoulders sit at the back. Use EATSCENE's own art and faces: export `heroArt` and `face` (and the heart path) from EATSCENE rather than copying them.
  - The cat lies in front, filling the lower part of the stage. It is about 300 units wide, with its head at least 90 units across.
- **The backdrop.** Each place gets its own simple backdrop, behind the hero, by day and by night:
  - 猫島 and the harbour: sky, sea and a concrete edge;
  - 月の湯: the bath-house's wooden bench and tiles;
  - 公民館: a wooden floor and the notice board's edge;
  - ゆかた屋: stone paving and a shop's step.
- **The cat's two poses.** Both are drawn in the town's flat style: flat colours, a soft shade, and the island's thin outline.
  - **香箱座り (the loaf)**, facing us.
    - Its head is big, in chibi proportion like the hero.
    - Its body lies to one side so the back is long and plain to stroke, and the tail curls round.
    - Its front paws are tucked or showing, with toe lines.
  - **へそ天 (on its back)**: belly up, paws curled in the air, head on its side looking at us.
- **The parts that move,** each in its own group so CSS and JS can move it alone:
  - head: tilts and leans toward the hand;
  - ears: forward, a flick, or flat (イカ耳);
  - eyes: open, wide, half, ^ ^ squint, a slow blink, shut;
  - mouth: ω, a meow, a little bite;
  - whiskers;
  - blush;
  - body: breathing;
  - tail: sway, thump, up and quivering;
  - front paws: kneading, a swat, a clamp.
- **Coats.**
  - 猫島's cats take theirs from NEKO's `COAT`: stripes for a tabby, patches for a calico, the tuxedo's white, odd eyes, the light ink on a black cat.
  - The four town cats take theirs from their own drawings, matched by colour and pattern.
- **The hand.** While a finger or mouse is down on the stage, a round mitten hand in the hero's skin colour follows it. There is no arm or sleeve (memory: chibi limbs don't stretch; a floating hand). It tilts along the stroke, and the cat's paws can hold it (§3.5).
- **Hearts.** From mood 50 up, hearts rise from the cat's head; the higher the mood, the more often.

### 3.4 Touch

- **Zones.** These are drawn shapes in stage units, defined with the art, one set per pose:
  - head (between and above the eyes), ear, cheek (both), chin, back, tail, paw;
  - belly, in the へそ天 pose only.
- **A stroke.** Every 60 stage units of pointer travel inside one zone while the pointer is down counts as one stroke. Changing zone or lifting the pointer starts the count again.
- **Direction on the back.** A stroke from head to tail (with the fur) counts 1.5 times; against the fur, 0.5.
- **The pointer.** It is read with pointer events and converted to stage units (`getScreenCTM().inverse()`), so the zones hold at every size.
- **Part names.** The first time a zone is touched in a close-up, a small label rises from the finger. It shows the Japanese, with the Chinese under it when 中文 is on. It is never voiced. The names are in `TOWN.NADE.part` (§6).

### 3.5 Mood and what the cat does

- **Mood** is a number from 0 to 100.
  - It starts at the cat's character value (below).
  - Each stroke adds the zone's gain for that character.
  - After 2 s with no stroke it falls by 3 a second, down to the start value.
- **Gains** per stroke, by how much the cat likes the zone: loved +12, liked +8, neutral +3, disliked −15. Things that happen once are written in the table.

| character | start | loved | liked | neutral | disliked | belly (on its back) | cats |
|---|---|---|---|---|---|---|---|
| sweet | 20 | head, cheek | chin, back | ear, paw | tail | **trap** | kuro, shiro, 公民館's |
| chatty | 20 | chin, cheek | head | back, ear | tail, paw | a swat | mike, the harbour cat |
| belly | 30 | belly, chin | head, back, cheek | paw, ear | tail | loved | chatora |
| tsundere | 10 | — | head | cheek, chin | back, tail, belly | — (never rolls over) | hai |
| kitten | 25 | — | head, back (+6) | everything else | tail | play | ko1, ko2, ko3 |
| sleepy | 0, asleep | as sweet | | | | trap | tora, 月の湯's, ゆかた屋's |

**Thresholds,** each with 5 points of hysteresis:
- **30:** half-shut eyes; the purr starts (§3.7).
- **50:**
  - ^ ^ eyes;
  - its head leans toward the hand (up to 12°);
  - hearts begin;
  - the hero's `purr` line, once.
- **70:**
  - kneading (フミフミ), shown as a katakana pop;
  - a slow blink about every 4 s;
  - the hero's `fumi` line, once.
- **85:** one head-bump (スリスリ) against the hand, and the hero's `suri` line, once.
- **95:** it rolls onto its back (へそ天), with the `roll` line.
  - The belly character rolls at 60.
  - A kitten rolls at 60, to play.
  - The tsundere never rolls.

**On its back,** touching the belly for 1.2 s:
- **Belly character:** it loves it. The mood rises as for a loved zone, it purrs fully, the hero's eyes turn to hearts, and he says `belly` once.
- **Trap** (sweet and sleepy):
  1. The front paws clamp the hand, the back legs kick twice, and 「ガブッ」 pops.
  2. The hero's face goes > < (a new face, `ouch`) and 「いたっ！」 pops by him, not voiced (memory: no flat TTS for emotion).
  3. After 1 s he says `bite`.
  4. The cat rolls back into the loaf and licks a paw for 2 s (照れ隠し). Mood is set to 45.
- **Chatty:** one swat, 「ニャッ！」, rolls back, mood 40.
- **Kitten:**
  1. Its back legs kick and 「カプッ」 pops.
  2. The hero says `caught`, at most once every 10 s.
  3. It stays on its back to play.

**The tail,** for every character, when touched:
- the tail thumps twice;
- the ears go flat for 1.5 s;
- mood −15;
- the hero's `tail` line, once per close-up.

**Leaving.**
- The tsundere leaves after 5 strokes in all, or at once on a disliked touch.
- Any other cat leaves if a disliked touch takes its mood to 0.
- When a cat leaves:
  1. 「プイッ」 pops.
  2. It turns and walks off the stage in about 1.2 s.
  3. The hero says `leave`.
  4. The card closes. In the scene, hai plays `nj-away`; any other cat that left just stays where it is.

**A kitten's play.**
- Its eyes and head follow the pointer while the pointer is down on the stage (and while hovering, with a mouse).
- When a pointer that is down stays still for 0.7 s within reach of its paws, it pounces on the hand with both paws, 「カプッ」 pops, and the hero says `caught` (at most once every 10 s).
- Strokes add mood as in the table.

**A sleepy cat** opens with its eyes shut and a 「Zz」. The first touch anywhere wakes it: its eyes go half-open, the hero says `wake`, and its mood goes to 15. From then on it acts as sweet.

**For tests.** Mood, pose and what is showing can be read with `NADE.now()`, which returns `{ id, mood, pose, eyes, ears, mouth, leaving, purr, face }`.

### 3.6 The hero

- **Lines.** Every line he says is voiced in his own voice (`speakAs('hero', ja)`) and shown in the bubble.
  - He opens with an `open` line (a kitten's: `kitten`; a sleepy cat's: none until it wakes).
  - Liked or loved strokes give a `stroke` line now and then: at most one every 5 s, chosen at random, never the same one twice in a row.
  - The once-only lines (`purr`, `fumi`, `suri`, `roll`, `belly`, `bite`, `tail`, `leave`, `caught`, `wake`) come when their moment comes. If one falls during another line, it waits its turn.
- **Faces** (EATSCENE's face box):
  - `drool` (star eyes) as it opens;
  - `hold` (^ ^) while stroking;
  - `bliss` (hearts) from mood 70;
  - the new `ouch` (> < with a wobbly mouth) at a bite;
  - a new `aww` (sad brows, a small mouth) when a cat leaves.
- **The cat's own sounds** are written, never voiced: ゴロゴロ, ニャー, フミフミ, スリスリ, ガブッ, カプッ, プイッ, ニャッ！, Zz. Their sound is the SFX (§3.7).

### 3.7 Sound

- **The purr** is a new seamless loop, `purr-loop`.
  - It is made by scripts/make-sounds.py from the same CC0 Freesound recording as `purr` (656500), as a longer cut with its end crossfaded into its start. It is written to `sounds/purr-loop-1.m4a`.
  - It plays through SND with its own gain:
    - a new `SND.loop(name)` returns `{ set(v), stop() }`, with v from 0 to 1, ramped over 0.3 s;
    - v is 0 below mood 30, then rises in a line to 1 at 100;
    - it stops when the card closes.
  - Like every SND sound, it follows 設定 › 環境音 (none at 0) and ducks under spoken Japanese.
- **Meows:** `SND.play('meow')`.
  - A chatty cat meows at 50, 70 and 85.
  - A kitten mews at a higher rate (about 1.5).
- **A bite, swat or pounce:** one short soft sound already in the set (`plop` or `pon`).
- **No audio in tests.** The tests read the purr's target level (`NADE.now().purr`), never the audio.

### 3.8 Reduced motion and access

- **Reduced motion** (`prefers-reduced-motion`):
  - no CSS motion;
  - every state still shows as a still drawing (eyes, pose, paws);
  - the hand still follows the finger;
  - hearts appear without rising;
  - the purr still plays.
- **Access:**
  - the card is `role="dialog"` with `aria-label="摸貓"`;
  - 「またね」 gets the focus when it opens;
  - Escape closes it.

## 4. 猫島's cats about

These rules hold only while the hero is on 猫島 **and no tour is there** (`!CRUISE.bound('nekojima')`). During t9, the cats stay at their home spots, so the trip's lines (the cat asleep on the blue crate, the stretching black cat) stay true.

**Where they are.** Tora, mike, hai and hachi, the cats up on things, never move. The six ground cats (kuro, shiro, chatora, ko1, ko2, ko3) each have:
- their **home spot** (today's `CAT_AT`, with their own pose);
- **two more ground spots** on the open concrete, each with a plain pose: sitting or curled asleep.

The spots are chosen so no two cats overlap. When the island is drawn, each ground cat is at a spot picked from its three by the hour band (6–10, 10–14, 14–18, 18–6) and the day. The pick is seeded, so every redraw within a band puts it in the same place.

**Strolls.**
- **When.** While the island is shown, every 25–45 s one ground cat gets up, chosen at random from those that are free. A cat counts as free when it is:
  - not being tapped or petted;
  - not walking;
  - not in a reaction;
  - not chatora on her back. She sunbathes; she can still have a band spot.
- **The walk.** The cat walks to a free spot of its own: a new small side-on walking drawing (`catWalk`) with its legs stepping (CSS), facing its way, at about 40 land px a second. On arrival it takes the spot's pose. A cat that sits down there curls up asleep 6 s later (「換地方睡」).
- **Kittens.** When a kitten strolls, the next kitten, if free, follows it 0.5 s later, about 30 px behind, and settles beside it.
- **Keeping up with the walk.** While a cat moves:
  - its layer's z-index (`300 − y`) follows it;
  - its use button (`.use-btn[data-use]`: margin-left, bottom, z-index) follows it too;
  - a tap therefore lands on it, and the hero's `go` toward it is worked out from where it is at that moment.
- **Tapping a walking cat** stops it on the spot. It sits, and the usual way in (§3.1) follows.

**Idle doings.** While the island is shown, every 12–20 s one free cat plays its own reaction (`fxc`) unprompted: a yawn, a roll, a meow, a groom. This adds no pop, and at most a soft meow or purr.

**Housekeeping.**
- There are no strolls and no idle doings when motion is reduced. Band spots still apply.
- Everything stops when the island's yard leaves the page or the page is hidden. No timer or animation frame outlives it.
- It is started from `renderOutside`, as `NEKO.mount(y, place)`, beside CRUISE.mount and the others.

## 5. Cats and characters

| cat | where | kind (title) | character |
|---|---|---|---|
| tora | 猫島, curled on the crates | キジトラ | sleepy |
| mike | 猫島, on the stone wall | {三毛猫\|みけねこ} | chatty |
| kuro | 猫島, stretching | {黒猫\|くろねこ} | sweet |
| shiro | 猫島, grooming, odd eyes | {白猫\|しろねこ} | sweet |
| chatora | 猫島, on her back | {茶\|ちゃ}トラ | belly |
| hai | 猫島, by the stone cat | サバトラ | tsundere |
| ko1, ko2, ko3 | 猫島, kittens | {子猫\|こねこ} | kitten |
| harbour cat | みなと | by its coat | chatty |
| 月の湯's cat | on the bench | {茶\|ちゃ}トラ | sleepy |
| 公民館's cat | under the notice board | by its coat | sweet |
| ゆかた屋's cat | on the step | by its coat | sleepy |

"By its coat": the implementer names it from its drawing (キジトラ, サバトラ, {三毛猫|みけねこ}, ハチワレ, {黒猫|くろねこ}, {白猫|しろねこ}, {茶|ちゃ}トラ…).

## 6. Content (`TOWN.NADE` in events.js)

All lines are `[Japanese, Chinese]`, with kanji marked `{漢字|かな}`. They are written for every level: plain, natural and short. The voiced `say` lines carry no 〜, no repeated words and no leading interjection (memory: the TTS reads those flat); the expressive sounds stay in the unvoiced pops.

`say`, the hero's lines, voiced:

| key | lines |
|---|---|
| open | 「かわいい ねこだね。」 好可愛的貓喔。 · 「なでても いい？」 可以摸摸你嗎？ |
| stroke | 「{毛\|け}が ふわふわだね。」 毛好蓬鬆喔。 · 「いい{子\|こ}だね。」 好乖喔。 · 「ここが すきなの？」 你喜歡這裡嗎？ · 「きもちいい？」 舒服嗎？ |
| purr | 「ゴロゴロ いってるね。」 牠在呼嚕呼嚕呢。 |
| fumi | 「ふみふみ してるね。」 牠在踩踩呢。 |
| suri | 「すりすり してくれたね。」 牠蹭我了呢。 |
| roll | 「おなかを {見\|み}せてくれた。」 牠露出肚子給我看了。 |
| belly | 「おなかも ふわふわだね。」 肚子也軟綿綿的呢。 |
| bite | 「かわいいから、ゆるして あげる。」 你這麼可愛，就原諒你吧。 |
| tail | 「しっぽは いやだった？ ごめんね。」 不喜歡被摸尾巴嗎？對不起喔。 |
| leave | 「{行\|い}っちゃった。」 牠走掉了。 |
| bye | 「また {来\|く}るね。」 我會再來的。 |
| kitten | 「こっちに おいで。」 過來這邊喔。 |
| caught | 「つかまっちゃった。」 被抓住了。 |
| wake | 「おきた？ おはよう。」 醒了嗎？早安。 |

`part`, the labels, never voiced:

| key | label |
|---|---|
| head | {頭\|あたま} 頭 |
| ear | {耳\|みみ} 耳朵 |
| cheek | ほっぺ 臉頰 |
| chin | あご 下巴 |
| back | せなか 背 |
| tail | しっぽ 尾巴 |
| paw | にくきゅう 肉球 |
| belly | おなか 肚子 |

`kind`, the titles: as in §5, each with its Chinese (キジトラ 虎斑貓, 三毛猫 三花貓, 黒猫 黑貓, 白猫 白貓, 茶トラ 橘貓, サバトラ 灰色虎斑貓, 子猫 小貓…).

Checks and versions:
- `scripts/check-events.js` checks `TOWN.NADE`, as it checks other lines:
  - kanji marked;
  - every Japanese with its Chinese;
  - each `say` key that §3.6 names is present.
- `NADE.lines(add)` adds every `say` line as the hero's to `talkLines()`, so 生成 makes the clips.
- EVENTS_VERSION becomes 102.

## 7. Build notes

- **New file:** `js/71z_nade.js` (NADE), loaded after js/71z_soba.js and precached by sw.js. Classic script; it shares globals as the others do.
- **NADE's interface:**
  - `NADE.open(yard, id)`;
  - `NADE.close()`;
  - `NADE.now()` (for tests);
  - `NADE.lines(add)`;
  - `NADE.CATS`: each cat's coat, character, kind and place.
- **EATSCENE** exports its hero bust, faces and heart path for NADE. The eating screen must look exactly as before; test_yen's eat-scene tests are the check.
- **NEKO:**
  - `catWalk`, the spots and their bands, `NEKO.mount` (strolls and idle doings);
  - PLACE_USE cats: `open` to NADE for the reachable ones, and `box`/`go` that follow a cat that has moved (read at tap time).
- **The town cats' PLACE_USE entries** (js/71b_places.js, js/71y_yudori.js) get `open: (y) => NADE.open(y, <id>)`.
- **SND:** `SND.loop`, and `purr-loop` in make-sounds.py. CC0: the same recording, credited in the script as now.
- **Versions:** sw.js CACHE `nq-v1.22.2-test.2`; EVENTS_VERSION 102.
- **CSS:** new classes prefixed `nade-`; NEKO's new ones keep `nj-`.

## 8. Tests

A new e2e file, `tests/e2e/test_nade.py`, joins the explicit list in scripts/test.sh. It uses its own free port. Pointer strokes are dispatched as PointerEvents along paths in stage units.

1. **Opening on 猫島.** On 猫島 (t9 done, no tour), tapping tora walks the hero over. The close-up opens with 「キジトラ」, the stage and a bubble.
   - tora starts asleep, and a touch wakes it (`wake`).
2. **Head strokes on a sweet cat.**
   - Mood rises; past 30 the purr target is above 0.
   - Past 50: ^ ^ eyes and the `purr` line, once.
   - Past 85: one スリスリ.
   - Past 95: へそ天.
3. **The trap.** Holding the belly 1.2 s on a sweet cat on its back:
   - 「ガブッ」;
   - the hero's `ouch` face;
   - the `bite` line;
   - back in the loaf with mood 45.
4. **chatora's belly** raises her mood, with no bite.
5. **The tail:** mood −15, and the `tail` line once.
6. **hai leaves** after 5 head strokes:
   - the card closes;
   - `nj-away` plays in the scene;
   - no `bye` line.
7. **A kitten's pounce.** A pointer held still near its paws for 0.7 s: it pounces, `caught` is said, and not again within 10 s.
8. **「またね」:**
   - the `bye` line;
   - the card gone;
   - the purr stopped (target 0, loop stopped);
   - the in-scene cat's reaction plays.
9. **Sizes.**
   - At 360×640, 390×844, 430×932, 320×568, 375×667, 768×1024 and 1280×800: title, stage, bubble and buttons are all on the screen, and nothing scrolls sideways.
   - At 360×640 the stage is at least 300 px wide.
10. **Reduced motion:** it opens, strokes still count, and nothing animates.
11. **A stroll** (a test hook starts one at once): the cat's position changes along the way, and its use button and z-index follow. A tap mid-walk stops it.
12. **On a tour** (t9 bound to 猫島): no strolls, and every cat is at its home spot.
13. **Town cats.** The harbour, 月の湯, 公民館 and ゆかた屋 cats each open it with their kind. hachi and the awning cat don't.
14. **Lines.** `talkLines()` holds every `say` line as the hero's. check-events passes.
15. **No leftovers.** After the island is left, no stroll timer or frame runs, so a test can watch the old yard detached.

Each task's own tests stay green with the old suites: test_cruise_places (猫島), test_yen (eating), test_town_events and test_cruise (t9). The full scripts/test.sh gives ALL_OK before the push.

## 9. Not in this round

- The 貓咪手帳 (option C): names, closeness, stamps, a cat's saved state.
- Haptics.
- New cats.
- Cats outside 猫島 walking.
- Petting hachi or the awning cat.
