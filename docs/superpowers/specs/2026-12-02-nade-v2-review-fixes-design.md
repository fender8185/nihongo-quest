# 嚕貓 v2 (a cat-only close-up; 13 cats with names and looks of their own) and the review round's fixes — nq-v1.22.2-test.3

## 0. Why, and the rules of this round
- **What the user asked for, after trying nq-v1.22.2-test.2:**
  - 「貓目前的互動好像太沒有吸引力了，重點是貓不是人，人可以拔掉，只需要貓咪就可以了」
  - 「好像可以讓每隻貓更有特色一點」
  - Asked what the card's Japanese should become, they chose **cat onomatopoeia**.
  - They then asked for a player's-eye review of everything new: 「再跑一輪新加的畫面和人物角色以及有動畫的地方，看看有沒有什麼不合理的地方」.
  - Then: 「好啊你再針對你發現的問題做修正 有什麼問題照你的來 完成後推上test」.
- **The work:** build the redesign and fix every finding, except the ones ruled out in §6. Push to `test` as **nq-v1.22.2-test.3**. Never touch main.
- **Reference art:** docs/superpowers/specs/assets/2026-12-02-nade-v2-mock.html (`cat()`, `BG`, `CATS`).
  - Port its shapes, as amended by §2.
  - Today's per-place backdrops (js/71z_nade.js `BG`, with day and night) stay. The mock's daytime backdrops are only stand-ins.
- **Finding IDs** (A = cruise and places, B = cats in scene and card, C = the redesign mock) come from the review. They are summarised in §7.
- **Global rules (from the owner's standing rules):**
  - Natural Japanese.
  - No emotion carried by 〜, repeats or leading interjections in voiced lines; laughs and cries are SFX.
  - Chibi limbs are never stretched.
  - Every size, from 320×568 up to 1280×800, with options visible from the start and no sideways scroll.
  - New CSS classes are prefixed (`nade-` for the card, `nj-` for the island).
  - EVENTS_VERSION 103; sw.js CACHE `nq-v1.22.2-test.3`.

## 1. The card (NADE v2)
**1.1 Flow (C13)**
- A tap on one of the 13 cats walks the hero over, as today. On arrival the card opens at once:
  - no in-scene greeting;
  - no toast;
  - no hero line.
- 「またね」, Escape and hashchange close it, as today.
- On 「またね」 the cat answers in the scene with a doing that fits its scene pose (§3.1).
- The hero's 18 voiced lines go:
  - TOWN.NADE.say is removed, along with its checker rules;
  - `talkLines()` no longer includes NADE lines;
  - NADE.lines returns `[]`, or is removed.
- Nothing in the card is voiced. Sounds are SFX only: the purr loop, meows, the bell.

**1.2 Layout**
- **Title** (visible from the start):
  - the cat's **name** (≈19 px, bold);
  - under it, the **kind** at ≥14 px, with ruby where it has kanji (C11), e.g. 三毛猫 with みけねこ over it.
  - With 中文 on, the name's and the kind's Chinese also show, e.g. 「大吉・虎斑貓」.
- **Stage:** viewBox 360×440. The cat is the whole stage. There is no hero bust, no speech bubble and no mitten hand.
  - Where the finger touches, a soft press ring shows.
  - Until the first touch, a hint pill 「摸摸看」 shows (C21).
- **Foot row:**
  - the 中文 pill, with a clearly pressed look when on;
  - **5 hearts** showing the mood marks (§1.5);
  - a small 「またね」 pill, **≥44 px tall** (C22).
  - At 320 wide it must fit on one row.
- **Landscape** (width > height and height < 500): the stage on the left, and a column on the right with the title, hearts, 中文 and またね (C12). Everything is visible from the start.
- **Pops** (onomatopoeia) and **part labels** are HTML over the stage, at fixed sizes:
  - Japanese pop ≈20 px bold; its Chinese ≈12 px, shown only with 中文 on;
  - labels ≈13 px.
  - Pops sit in clear space beside the head, never over the face (C20). Two pops never overlap (D3).
  - Labels sit at the touch point and fade.

**1.3 The cats' looks (port mock2 `cat()` with these amendments)**
- **Every cat faces us, in a loaf.**
  - Head big, and kittens smaller with bigger heads, as in the mock.
  - The cat breathes (body scaleY ≈1.015, ~3.2 s), blinks every 3–6 s when awake, and its tail sways.
  - An ear flicks now and then.
  - The pupils follow the finger, up to ~5 units (not ぎん's, §1.6).
  - Reduced motion: no looping motion; states still change.
- **What the art draws:**
  - eyes: open, wide, half, side, squint, shut, blink;
  - mouth: ω, meow, smile, blep, lick, bite, pout, yawn;
  - ears: up, soft, flat (イカ耳, for dislike only, C18), and a flick of either ear;
  - a head tilt toward the finger, up to 8°;
  - chin-up: the face raised, eyes shut;
  - the belly pose: on its back, facing us, paws up, belly showing;
  - paws: rest, knead (alternating presses), one paw turned up showing its pads, swat, grab (both paws clamp);
  - the tail by type (wrap, hook, bob, plume, long, stub): sway, up (happy), thump (annoyed);
  - a purr shake while it purrs (±0.6 px; none under reduced motion).
- **Per cat.** The name and its 中文 are content in events.js (`TOWN.NADE.name`). The table follows; "own right" and "own left" are the cat's.

| id (place) | name 中文 | kind | look |
|---|---|---|---|
| tora (島) | だいきち 大吉 | キジトラ | chubby, jowls, drowsy lids; a hook tail whose hook shows (ends at x ≥250, C14); さくら耳 on its own right ear (a tom, C17) |
| mike (島) | ミケ 小三花 | 三毛猫 | chatty, mouth often open, lashes; a pom-pom bobtail low behind the haunch (C15); its black ear sits over the black head patch (C8) |
| kuro (島) | **クロ** 小黑 (t9 names it, C1) | 黒猫 | slim, a small white heart on the chest, a long tail held up |
| shiro (島) | おもち 麻糬 | 白猫 | longhair ruff and plume tail; odd eyes |
| chatora (島) | みかん 橘子 | 茶トラ | chubby, smiling |
| hai (島) | ぎん 小銀 | サバトラ | slim, side-glance lids, a pout; さくら耳 on its own left ear (a female, C17) |
| ko1 (島) | こてつ 虎鐵 | 子猫 | tabby kitten with an アホ毛 |
| ko2 (島) | あずき 紅豆 | 子猫 | calico kitten; 麻呂眉 dots on white, small head patches over the ears |
| ko3 (島) | ぶち 小斑 (C9: not ころ) | 子猫 | white kitten with a grey eye patch; tilts its head |
| minato (港) | **しお** 小鹽 (t1 names it, C2) | サバ白 | the grey patch as a narrow crown, as in the scene (C16); its right ear grey; a blue-and-white sailor neckerchief |
| sento (月の湯) | ゆず 柚子 | 茶トラ | rosy cheeks (ぬくぬく); **lies on a folded towel** on the bench, never wearing one (C7) |
| kominkan (公民館) | ちゃちゃ 茶茶 (C9) | **茶白** (new kind `chashiro`: {茶白\|ちゃしろ} 橘白貓, C10) | white with ginger patches; a red collar with a gold bell; sits politely |
| yudori (ゆかた屋) | なつ 小夏 (C9: not あんず) | 茶トラ | darker ears and tail, lashes; an **obi-style bow**, not a triangle scarf (C23) |

- **Must match each cat's scene drawing (§3.2):**
  - which side the calicos' black ear is on;
  - おもち's eye colours;
  - ぶち's patch;
  - the ear notches;
  - しお's crown.
- The card is the scene's cat seen up close. Today the scene flips some heads; §3.2 stops that.

**1.4 Touch**
- **Zones follow what is drawn:**
  - head (the crown, between and below the ears);
  - ears, L and R;
  - cheeks, L and R;
  - chin (under the mouth);
  - nose;
  - **back** (C3): strokes over the shoulders and down the sides of the body. Downward or outward counts as with the fur (×1.5), upward as against it (×0.5);
  - **chest** (C3): the bib;
  - front paws: the top of a paw;
  - belly (belly pose only);
  - tail.
- **Stroke counting (B6):**
  - Travel through the **head's parts** (head, ears, cheeks, chin, nose) adds up as one, and the stroke is credited to the part with the most travel in it.
  - An exit from a zone shorter than 300 ms keeps the travel.
  - A stroke is **30 units** on the small parts (cheek, chin, nose, ear, paw) and **60** on the others.
  - Hit zones lean at most half as much as the drawing.
  - A natural 56-unit to-and-fro chin rub, and a 30-unit cheek rub, must keep counting while the head leans.
- **Pace (B8):**
  - Gains past mood 50 are halved.
  - After a mark fires (50/70/85/95/roll), the next mark can't fire for **1.5 s**.

**1.5 Mood and characters**
- **Keep:** today's gains (loved +12, liked +8, neutral +3, disliked −15), the marks with ±5 hysteresis, the 2 s decay, the belly hold of 1.2 s, the kitten's pounce, and the six characters.
- **New zones by character:**
  - back: as today's back rules;
  - chest: liked by sweet, belly and sleepy; neutral for the others.
- **Hearts:** one per mark reached (30, 50, 70, 85, 95 or roll); they fall with hysteresis.
- **ぎん, tsundere (B7, C6):**
  - Its eyes don't follow the finger.
  - A run of strokes with gaps under 3 s counts toward leaving; the 5th in a run brings 「プイッ」 and it walks off. A pause of 3 s or more resets the run.
  - Once per card, after such a pause with mood ≥30, it leans into the finger: 「スリスリ」, mood +10. Then 「ツーン」, turning its head away.
  - Back, belly and tail touches are dislikes: −15 with イカ耳. It leaves only at mood 0, like the others.
- **Asleep in the scene, asleep in the card (B2, C5):**
  - A cat whose scene pose is curled or asleep opens asleep: eyes shut and a 「すやすや」 pop that stays.
  - The first touch wakes it with 「ピクッ」, then half eyes, and the floor rises as today's wake does.
  - This covers today's sleepy cats and any island cat in `nj-curl` at that moment. ゆず and なつ are asleep in their scenes.
  - A sleepy cat that is awake in the scene opens drowsy (half eyes).
- **みかん (B3):** at its home spot, where it is belly-up in the scene, it opens in the belly pose at its roll mood.
- **Paws (C4, B15):**
  - Touching the top of a paw labels it まえあし.
  - A cat at mood ≥50, and neither chatty nor tsundere, turns the paw up and its pads show. Pressing the pads now labels にくきゅう and pops 「ぷにぷに」 as they squish.
  - Otherwise:
    - chatty cats swat: 「ペシッ」, a dislike;
    - kittens grab and nip: 「カプッ」, play;
    - ぎん pulls away: 「ツーン」;
    - the rest pull back: 「サッ」, neutral.
- **No mixed signals (B9):**
  - No slow blink while busy (trap, swat, bite, grab) or with ears flat.
  - When leaving: ears flat, a pout, eyes away, then walking off.
- **Android vibration:** while the cat purrs (level ≥0.3), each counted stroke gives one 8 ms `navigator.vibrate` tick, at most one per 150 ms. Only where the API exists, and none under reduced motion.

**1.6 Pops (the card's Japanese), each with its 中文**
- Always ふみふみ in hiragana (C19). Each pop fires for its cause:

| Pop | 中文 | Cause |
|---|---|---|
| ゴロゴロ | 呼嚕呼嚕 | the purr starts |
| うっとり | 陶醉 | chin-up bliss |
| ふみふみ | 踩奶 | kneading |
| スリスリ | 蹭蹭 | a nuzzle, and ぎん's lean-in |
| ゴロン | 翻肚 | rolling over |
| くんくん | 嗅嗅 | the nose touched; one time in five, クシュン 哈啾 |
| ペロッ | 舔一下 | at 85 or more, with the finger resting on the chin or nose |
| ピクッ | 抖一下 | an ear touched, or waking |
| ぷにぷに | 軟Q軟Q | pads pressed |
| サッ | 縮回去 | a paw pulled back |
| ペシッ | 啪 | a swat |
| カプッ | 咬一口 | a bite or nip |
| ケリケリ | 踢踢 | the trap's kicks |
| パタンパタン | 甩尾巴 | the tail thumping in annoyance |
| ふわぁ | 打哈欠 | a yawn on waking, now and then |
| すやすや | 睡得香 | asleep |
| ツーン | 哼，不理你 | turning away |
| プイッ | 別過頭 | turning away |
| スタスタ | 走掉了 | walking off |
| ニャー | 喵～ | chatty cats' meows |
| ミャッ | 喵！ | kittens' meows |
| こてん | 歪頭 | ぶち's head tilt |
| チリン | 叮鈴 | ちゃちゃ's bell, on head strokes |
| ぬくぬく | 暖呼呼 | ゆず, on opening |
| ふわふわ | 蓬鬆 | おもち's back and head |

- **Part labels** (Japanese with ruby, 中文 with 中文 on):
  あたま 頭, みみ 耳朵, ほっぺ 臉頰, あご 下巴, {鼻|はな} 鼻子, せなか 背, むね 胸口, まえあし 前腳, にくきゅう 肉球, おなか 肚子, しっぽ 尾巴.
- All of this text lives in `TOWN.NADE` (events.js), and check-events checks it (§5).

## 2. Amendments to the mock (already folded into §1.3)
- Names: C1, C2, C9.
- だいきち opens asleep (C5).
- The paw raise only when allowed (C4).
- ゆず's towel is under it (C7).
- Black ears over black patches, matching the scene (C8).
- The ちゃちゃ coat (C10).
- Furigana on the kind (C11).
- The landscape column (C12).
- The hook and bobtail placement (C14, C15).
- しお's crown (C16).
- Notch sides (C17).
- Ears up when stroked (C18).
- The extra pops and glosses (C19).
- Pop placement (C20).
- The 中文 pressed look and the 「摸摸看」 hint (C21).
- またね 44 px (C22).
- なつ's bow (C23).
- The 公民館 poster stays, with the new coat (C24).
- Day and night backdrops (C25).

## 3. The scene
**3.1 猫島's cats (js/71z_neko.js)**
- **Doings by pose (B1).**
  - A curled cat's doing is an ear flick, a tail twitch or a resettle. Its sound is a soft purr at most, and it never meows.
  - A sitting cat has its own doings: blink, yawn (kuro), a meow (mike and the kittens), a tail swish.
  - The home-pose doings play only in the home pose: ko2's pounce, ko3's tumble, chatora's roll, kuro's stretch, hai's snub.
  - The same applies to the greeting on a tap and to the answer after 「またね」.
- **Arriving (B10, B14).**
  - At a curl spot: it sits first, then curls 6 s later.
  - At home: the stretch (kuro) or the roll (chatora) plays once, then it settles into its home pose.
  - Keep t9's held stretch for the tour.
- **Furniture (B11).** Routes keep clear of the low crates' and the bench's top band, so no frame shows a cat's feet along a crate or bench top.
- **hai's walk-off (B12).** It stays away 30–60 s and comes back from the side away from the stone 狛猫.
- **ko1's float (B13)** is drawn as part of the island (the net), not of ko1.
- **No head flip (C8).** Heads that face us don't mirror when the body flips to walk or for a cat's home facing; only the body and tail flip. Black ears sit over black patches (mike, ko2).
- **Features in the scene:**
  - だいきち's hook tail and ear notch;
  - ミケ's bobtail;
  - ぎん's notch;
  - small but visible at 390.
- **Gulls (A11).** 猫島's `fx-gull` show only by day.
- **The cruise toast** 「漁港外的海上，好像來了一艘好大的郵輪！」 never shows on 猫島 (B's outside note). It shows where the harbour's sea is in view, as before.

**3.2 The town cats**
- **しお (harbour):** the sailor neckerchief in its scene drawing (js/71c_town.js `harborCat`).
- **ゆず (月の湯):** asleep on a folded towel on the bench, cheeks rosy (js/71c_town.js).
- **ちゃちゃ (公民館), in js/71n_class.js:**
  - the 茶白 coat in the scene, on the 「さがしています」 poster face and in the card;
  - a red collar with a gold bell.
- **なつ (ゆかた屋):** the obi-style bow (js/71y_yudori.js).
- **ゆかた屋's cat can be reached (B4).** The 「花月」 way tag no longer covers the cat's button at any size or hour. Move the tag clear of the step, or the cat's button above it.
- **The hero stands beside the cat (B5),** as 猫島's `beside()` does: 月の湯 [-214, 66], 公民館 [-286, 128] and the harbour [-80, 82] (the review quoted the old spots, [-270, 50] and [-318, 118], which are where the hero covered the cats). The cat's greeting and its answer stay visible.

## 4. Cruise, places and talk
- **A1 (live on main too).** At 844×390 (landscape) every option must also show from the start (Task 1 review, R1): short screens get a smaller yard top pad.
  - `.talk` gets `overflow-y: auto; overscroll-behavior: contain; max-height: 100dvh` (with a 100vh fallback), so a tall card can be scrolled.
  - Below 340 px wide, a reply card stacks the face above the options, and the options run full width.
  - At 320×568, every reply card in t1–t10 and the town events must have:
    - its first option visible from the start;
    - every option reachable;
    - the same after a wrong pick adds `.talk-why`.
  - At 360 wide and up, nothing changes.
- **A2.** When a tour line opens, its speaker is raised to the front of the clump (z-order) with a small marker over the head until the line closes. Applies to every trip.
- **A3.** At 390×844, each t7–t10 line's speaker box is at least 60% inside the frame when the line opens. Fix the stops named in §7 through `cam` or the speaker's spot.
- **A4.** At t7's lunch, the chef and carving board are in the 390 frame.
- **A5.** 猫島's shrine bell is rung at the top of the steps:
  - t9's ねこの 神社 moves ゆうた and the hero up for the bell lines;
  - the off-tour 貓神社 tap goes to the top.
- **A6.** Entering そば処 in 源三's hours starts the camera on the counter (源三 in frame at 390).
- **A7.** Rewrite:
  - events.js:3759 → 「ガイドさんは、{何|なに}を お{願|ねが}いする つもりですか？」 (中文 「導遊你打算許什麼願？」)
  - 3652 → 「びんが {割|わ}れて いるわ。」 (中文 「罐子破掉了。」). The rule against a leading interjection outranks this spec's first wording, 「あら…」 (Task 1 review, R3).
  - 3641 → 「たこやきは、わたしに まかせて おいて！ {大阪|おおさか}の {味|あじ}や！」 (中文 「章魚燒就交給我吧！這可是大阪的味道！」)
- **A8.** While the hero sits in そば処, an hour change doesn't redraw the room. It is held until he stands. Out of 源三's hours the pot doesn't steam, and its tap says nothing about boiling.
- **A9.** The new soba menu hero lines lose 「ずずっ！」 and 「ふうふう」 (plain sentences; the older menus are out of scope).
- **A10.** t9 約定's prompt becomes 「健二一直在整理漁網，沒在聽。…」.
- **A12.** Back from 猫島 by ferry, 健二 lands by the boat with the hero, then walks to his spot, or walks off if out of hours.
- **A14.** In 健 and 愛's paired stepping-off lines, 愛's reply bubble waits until 健's has gone.
- **A15:**
  - ひかる OFF m9: 撮る 予定 → 「撮る つもりです」.
  - t10 chizu: 「さっき、案内所で」 → 「今、そこの 案内所で」.
  - 吉本 m9 OFF and SAY stay in Kansai, e.g. 「…と 思てるねん」.
  - 道山 EAT m7: a line that fits him seated.
  - 味村 OFF m7: drop 好不好 from its 中文.
  - 吉本 m7 「かれー」 is a kept pun.

## 5. Content and checks
- **TOWN.NADE gains:**
  - `name { id: [japanese, 中文] }` for all 13;
  - `pop { key: [japanese, 中文] }` for §1.6;
  - `part` updated (まえあし, むね, {鼻|はな}…);
  - `kind.chashiro`.
- **TOWN.NADE loses `say`.**
- check-events validates names, pops and parts as unvoiced text: readings well-formed, Chinese present, no 〜.
- `talkLines()` keeps no NADE entries.

## 6. Ruled out (with the cost if wrong)
- **A13** (no food on the meal tables; 「いただきます！」 at an empty table) is the existing design for all meals since t3. Cost: plain tables.
- **The older menus' 「ふうふう」** (released content) stay. Cost: one flat line per older menu.

## 7. The findings this answers
See scratchpad review-round/consolidated.md for the evidence. The main items are listed here so the spec stands alone.
- **A1:** SE 320×568 reply cards overflow with no scroll (t3 3/21, t5 5/23, t6 5/22, t7 10/22, t8 8/21, t9 5/21, t10 12/22).
- **A2:** speakers less than 50% visible in 127 of 238 lines (t9 約定 健/愛; t10 道山's opening; t8 吉本; t7 水野).
- **A3:** speakers out of the 390 frame:
  - t7 操舵室 水野 and リナ;
  - t7 lunch 愛;
  - t8 屋台 リナ;
  - t8 準備 金田;
  - t10 そば処 道山's punchline.
- **A4–A15:** as in §4.
- **B1–B15:** as in §1 and §3.
- **C1–C25:** as in §1–§2.
