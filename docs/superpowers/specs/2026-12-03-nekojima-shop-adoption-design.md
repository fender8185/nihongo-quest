# 猫島's ねこの会 stall, cat goods, bonds and adoption (cats come home to the yard) — nq-v1.22.2-test.4

## 0. Why, and the rules of this round
- **What the user asked for (2026-12-03), after nq-v1.22.2-test.3 (嚕貓 v2):**
  - 「貓島開個商店，賣和貓咪互動的商品好了」
  - 「我知道了好感滿的話可以把那隻貓貓帶回家養，但要讓好感滿需要一些特殊道具，而且最多只能養兩隻🤔，好感滿的話就會說貓貓跟著你不肯離開然後就帶回家了」
  - Asked where adopted cats live, they chose **the yard first; 書房 next round** (「先住院子，書房下一輪」).
  - 「每隻貓貓需要的可能不一樣，你發想一下看怎麼樣才能讓使用者感覺有趣」 — answered with the design below (each cat's 最愛, a few dislikes and conditions; bonds shown in the world; one small play per item; a daily cap).
  - Then: 「好來試試吧，接下都照你的建議來直到全部完成並推上test」 — no approval stops from here to the push.
- **The work:** everything in §1–§10. Push to `test` as **nq-v1.22.2-test.4**. Never touch main.
- **Global rules (from the owner's standing rules):**
  - Natural Japanese, written as real speakers say it.
  - Voiced lines carry no 〜, no repeats and no leading interjections; laughs and cries are SFX.
  - Chibi limbs are never stretched.
  - Every size: 320×568, 360×640, 375×667, 390×844, 430×932, 768×1024, 1280×800 and 844×390. Options and buttons are visible from the start, with no sideways scroll.
  - New CSS classes are prefixed: `nade-` (the card), `nj-` (猫島), `nk-` (the stall, the goods list, the notebook), `yc-` (cats in the yard).
  - EVENTS_VERSION 104; sw.js CACHE `nq-v1.22.2-test.4`; new script files are precached and loaded in index.html.
  - Every new voiced line is registered for 生成 through a `lines(add)` hook, as YEN, NEKO and CRUISE do.
- **The cats:** the 13 card cats of test.3 (js/71z_nade.js `CATS`). The 9 island cats can be adopted; the 4 town cats (しお minato, ゆず sento, ちゃちゃ kominkan, なつ yudori) belong to their places and cannot. ハチ (hachi, on the roof) has no card and is out of this round.

## 1. Story: ねこの会 and 藤井 みお
**1.1 Who.** 「ねこの会」 cares for 猫島's cats (the さくら耳 notches on だいきち and ぎん are its marks). Its volunteer **藤井 みお** (ふじい みお, id `mio`, role ねこの会) comes over on 健二's boat and keeps a stall on the quay. Nobody lives on the island, as t9 said; she comes and goes with the boat.
- Look: a woman in her thirties, short hair under a cap, an apron with a paw print (HERO look object, as the town's people).
- Voice: a female voice + rate (+ pitch) that no other person uses (check CAST_VOICE), gentle and bright.

**1.2 It fits t9 as it is (t9 is not changed).**
- t9's sign 「ねこに えさを あげないで ください」 stays, and so does the lesson. She explains the rule: people's food is bad for cats; ねこの会's own treats are allowed, one a cat a day.
- t9's 「島の ねこは、連れて 帰れないよ」 stays true: normally you can't. She tells the exception: when a cat chooses you, ねこの会 lets it go home with you, two a person at most. This is the in-world reason for the owner's limit of two.

**1.3 Meeting her.** The first time the hero is on 猫島 alone (not on a tour) after t9, at the stall's hours, a tap on her or her stall opens her introduction (§7.1). It ends with her gift, the ねこ手帳 (§5), shown by `gotItem`-style popup. Until she is met, the stall's goods and the hints are not offered; after it, her talk offers the picks of §7.2.

**1.4 Hours.** 健二 takes the hero over from the harbour **10:00–21:00** (was 10–14), and みお keeps the stall 10:00–21:00. After 21:00 the stall is packed (the table under a cloth, no person) and the hero can still go back with 健二 (he waits on the island at any hour, as today).
- `CAST.kenji.hours` becomes `[[5, 10, 'beach', 'shore'], [10, 21, 'harbor', 'net'], [21, 23, 'izakaya', 'seat1']]`: his beach mornings stay whole (events m5-5 and m20-2 are hosted there), the izakaya gets 21–23.
- I proposed 7:00–21:00 to the owner; 7–10 would take his beach mornings and with them those two events, so the morning stays his. Cost: no trip to 猫島 before 10:00; m22-3 (teppei's izakaya night) may play between 19 and 21 with 健二's lines while he is still at the harbour.
- NEKO.shutSay / PLACE_SHUT's note becomes 「猫島只能坐健二的船去：10:00〜21:00 到漁港找他。」, and the comment at NEKO's ask follows.
- Tests that assert 14:00 (or 16:00) without him at the harbour move to 21:00; the 19–23 izakaya assertions, if any, move to 21–23.

## 2. The stall (猫島)
- **Where:** on the quay by the boat landing, so that on a 390×844 phone the stall is in view as the hero steps off the boat (ARRIVE). It keeps 60 px clear of the cats' SPOTS, the bench, the crates and the bollards — the rule the island's spots already follow; move a cat's spot (not its home) if the stall needs the room. Its walk block is added to NEKO.BLOCKS / WALK_BLOCK.nekojima so the hero and the cats walk round it.
- **What:** a folding table with a cream cloth printed with a paw, the goods set out on it (a box, a ball, a teaser in a cup, a few treat sticks), a small sign 「ねこの会」 on a stand, and みお behind it. By night (18–21) a paper lantern hangs at the table's corner; after 21 the table is covered and she is gone.
- **Taps:** her, or the stall (a PLACE_USE thing `nkStall`, name 「ねこの会」), walk the hero to the front of the table and open her talk (§7.2). During a tour the stall is not there (t9 is unchanged).

## 3. The goods
**3.1 The six goods (bought with 円; ids are fixed):**

| id | Japanese (ruby) | 中文 | price | kind |
|---|---|---|---|---|
| `oyatsu` | ねこの会の おやつ (sold by the stick, 「一本」) | 貓之會的零食 | 100円 a stick | used up: one a cat a day; at most 10 held |
| `jarashi` | ねこじゃらし | 逗貓棒 | 300円 | kept |
| `brush` | ブラシ | 梳子 | 500円 | kept |
| `hako` | {段|だん}ボール{箱|ばこ} | 紙箱 | 200円 | kept |
| `zabuton` | {座布団|ざぶとん} | 坐墊 | 800円 | kept |
| `ball` | {鈴|すず}の ボール | 鈴鐺球 | 300円 | kept |

- A kept good is bought once; its row then shows 「もってる」 and cannot be bought again. Treats can be bought while fewer than 10 are held; at 10 her line is 「おやつは もう たくさん ありますよ。」.
- **The learned-word rule does not apply to the goods** (most of their names are not course words: ブラシ, おやつ, 座布団, ねこじゃらし). Every row is open once みお is met.
- The daily food caps (YEN `LIMIT`) do not apply.
- Each good has a small picture (the goods list, the card's tray, the notebook), drawn flat in the style of PICS_TOWN, readable at 40 px.

**3.2 Buying.** Her pick 「おもちゃを {見|み}せて ください。」 opens the goods list. It is its own modal (the goods are not food: no TOWN.MENU entry, no eat scene), built with the menus' look: `openModal` with the wallet (`yenIcon` + `yenStr`) and the 中文 toggle in its head, rows of picture + name in ruby + the price's reading (YEN's `priceTag` style), a row disabled when the yen is short or none has been earned (YEN's own rule and note).
- A row tapped: the modal closes; a talk plays the hero's 「〇〇を ください。」 (the treat: 「おやつを 一本 ください。」) and her 「はい、{P}です。どうぞ。」 ({P} the price's reading, as YEN's keeper lines) with the 'coins' sound; the yen is paid through `yenSpend`; then a popup with the `.got` look (burst, the good's picture, 「獲得 〇〇」) for a kept good, or a toast 「おやつ ×n」 for treats.
- Both lines are voiced (registered for 生成). The goods are not WARES and do not go through `gotItem` (it needs a WARE id); the popup is the goods module's own, in `gotItem`'s look.

## 4. Bonds: なかよし (0–5 paws)
**4.1 What it is.** Every card cat (13) has a lasting bond of 0–5 paws, kept in `state.neko` (§9) and synced. It is not the hearts: the hearts stay the card's mood of the moment (test.3), the paws are how close the cat and the hero have become over days.
- Shown as five small paw prints in the card's title row (empty or filled) and in the notebook.

**4.2 Earning a paw (the rules):**
- **At most one paw a cat a day** (the device's local date, `todayStr()`).
- **Paws 1–4:** the first time that day the cat's mood reaches 70 (the third heart) in a card session.
- **Paw 5 (the last):** the same, and, in that same session, the cat's 最愛 played at least once (§6.1), and the cat's condition (§4.3) met.
- **A session that ends with the cat walking off** (ぎん's プイッ, a dislike's walk-off) earns nothing; another session later that day may.
- **The moment:** the paw fills with a bounce and a soft chime, and the label 「なかよし」 shows (中文 on: 「感情變好了」). At paw 5 of an island cat the label is 「だいすき」 and the cat starts to follow (§8).

**4.3 Each cat's 最愛, dislike and condition**

| cat | island clue (what it does there) | 最愛 | dislike (its reaction) | condition for paw 5 |
|---|---|---|---|---|
| だいきち tora | asleep on the blue crate | `zabuton` | `jarashi`: a big yawn 「ふぁ〜」, ignores it | on the zabuton it kneads, lies down and sleeps; it must not be touched for 10 s from lying down (it purrs ゴロゴロ at the end) |
| ミケ mike | sits on the stone wall, chatty | `ball` (chases it, チリンチリン) | `brush`: 「ペシッ」, swats it away | — |
| クロ kuro | stretching (t9's black cat) | `ball` (brings it back in its mouth) | — | the ball brought back 3 times in the session |
| おもち shiro | longhaired, grooming itself | `brush` | `ball`: 「ビクッ」, its fur puffs up | two brushings in the session (8 strokes with the fur) |
| みかん chatora | belly-up | `oyatsu` (licks it, then rolls belly-up) | `hako`: too round to fit, 「ムギュッ」 | — |
| ぎん hai | at the top of the shrine steps | `hako` (looks away 「ツーン」, gets in all the same) | `jarashi`: 「ツーン」 | — (its nature is the test: the fifth stroke in a row still sends it off, as in test.3, so most of its 70 must come from goods) |
| こてつ ko1 | batting the float on the net | `jarashi` | `zabuton`: kicks it away, 「ケリケリ」 | five pounces in the session; then it flops 「こてん」 |
| あずき ko2 | crouched to pounce | `hako` (hides, then peeks 「ひょこっ」) | `brush`: 「カプッ」 | three peeks tapped in the session |
| ぶち ko3 | rolling, curious | none of its own | — | every one of the six goods played with it at least once, over any days |
| しお minato (town) | — | `oyatsu` | — | — (not adoptable) |
| ゆず sento (town) | — | `zabuton` | — | — (not adoptable) |
| ちゃちゃ kominkan (town) | — | `ball` | — | — (not adoptable) |
| なつ yudori (town) | — | `brush` | — | — (not adoptable) |

- ぶち's 最愛 rule for paw 5 is its condition alone (no single 最愛).
- A paw is given at the moment its needs are met in the session; a walk-off later in that session does not take it back.
- A good that is neither the cat's 最愛 nor its dislike is **liked**.
- Mood per play (§6.1): 最愛 +20, liked +10, dislike −10 (and the reaction; the good goes back to the tray). The treat is +15 for any cat, +25 for みかん.
- The test.3 petting rules, characters, hearts, pops and walk-offs are unchanged.

## 5. The ねこ手帳 (cat notebook)
- みお's gift at the first meeting. Opened from her pick 「ねこ{手帳|てちょう}を {見|み}せて ください。」 and from a small 「手帳」 button in the card's title row (at this cat's page; the button is not there before みお is met).
- A modal (the look of the menus' modal), one page a cat, swiped or tabbed in ORDER: the 9 island cats, then the 4 town cats. A cat never met in a card shows only 「？」 and its place.
- A page: the cat's face (NADE_ART's head), its name and place, the five paws, 「だいすき」 (its 最愛's picture, or 「？？？」 until it has been played with it), 「にがて」 (its dislike's picture, 「？？？」, or 「なし」 once all six goods have been tried on it), the condition (her hint's text once she has told it, ✓ once met), the 毛玉 count (brushings, §6.2), and for an adopted cat 「〇月〇日に 家族に なりました」.
- Japanese with ruby; Chinese under each line when 中文 is on (the menus' toggle).

## 6. The goods in the card
**6.1 The tray, holding and plays**
- **The tray:** a row of the goods the hero has (kept goods, and the treat with its count) between the stage and the foot (portrait); in landscape 844×390, the middle of the right column. Hidden when the hero has none. Each slot is at least 44×44 with its picture; the treat's slot is greyed with 「あした」 when this cat has had its treat today.
- **Holding:** a slot tapped takes the good (the slot lights up); tapped again it is put back; another slot swaps. While a good is held, the stage's touches drive the good's play instead of petting. 「またね」 puts it back and closes as today.
- **A play** is one complete use, which counts for §4: the pounce, the chase or fetch, a brushing (4 strokes with the fur), a treat licked up, getting into the box (for あずき: a peek tapped), settling on the zabuton.
- **The six plays:**
  - `jarashi` (in the hand): the feather tip follows the finger on the stage. The cat's eyes follow it; after the tip wiggles within reach for about a second the cat crouches, wiggles its rump 「フリフリ」 and pounces 「シュッ」 — paws up at the tip. Pulled away in the 0.4 s before the pounce lands: it misses 「スカッ」 and crouches again (a play, +5 more mood); not pulled away: it catches the tip 「パシッ」 and nibbles 「カプカプ」 (a play).
  - `brush` (in the hand): strokes on the back, head or cheeks as petting, but each stroke **with the fur** (the back: downward or outward, test.3's rule) lifts tufts that float off 「ふわふわ」; four such strokes are a brushing (a play). Against the fur it counts as a dislike stroke.
  - `oyatsu` (in the hand): the stick held near the mouth (within the head's box); the cat sniffs 「くんくん」 then licks 「ペロペロ」 while the finger stays still (moves under 12 px); about 3 s of licking finish the stick 「ペロリ」 (a play, one treat used, the cat's treat for today given). If the finger moves too much, it stops and waits 「きょとん」.
  - `hako` (set down): the box appears beside the cat on the stage; the cat looks 「じーっ」, hops in 「ぴょん」 and sits in it 「すっぽり」 (a play) — head and front paws over the rim, and the head, cheeks and chin can be petted there. ぎん first looks away 「ツーン」 for about 2 s, then gets in. あずき ducks out of sight and peeks 「ひょこっ」 every 1–2 s; a tap on its head while it peeks is a play. みかん tries, gets stuck 「ムギュッ」 and climbs out (its dislike). Tapped in the tray again: the box is taken away and the cat comes out.
  - `zabuton` (set down): the cushion appears in front of the cat; it steps on, kneads 「ふみふみ」 and lies down (a play), eyes shut 「すやすや」; petting works as for a sleeper. だいきち's condition counts from lying down (10 s untouched → 「ゴロゴロ」). こてつ kicks it away 「ケリケリ」 (its dislike).
  - `ball` (thrown): the ball waits at the stage's foot; a tap or flick on the stage rolls it there 「コロコロ」 with the bell (`SND.play('suzu')`, as ちゃちゃ's bell). Each cat chases it and bats it 「チリン」 (a play); ミケ bats it on and on; クロ picks it up 「パクッ」 and brings it back to the foot 「ポトッ」 (a fetch, a play); おもち startles 「ビクッ」 with its fur puffed (its dislike).
- **Under reduced motion** every play still happens and counts, with the motion dropped (as test.3's card): the states change at once.
- **New card states** (NADE_ART, through its state names; the drawing and the zones keep sharing one geometry): a crouch (low, rump up, eyes wide), the pounce (paws up), in a box (the box drawn over the body; the head and paws over its rim), hidden in a box (ears and eyes only, for the peek), on the zabuton (the loaf over the cushion), a ball in the mouth, fur puffed, stuck half in a box; and the six goods drawn on the stage.
- **New pops** (TOWN.NADE keys, the Japanese never written in the engine): フリフリ, シュッ, スカッ, パシッ, カプカプ, ふわふわ (the brush's; the existing `fuwa` if it is the same word), ペロペロ, ペロリ, きょとん, じーっ, ぴょん, すっぽり, ひょこっ, ムギュッ, コロコロ, パクッ, ポトッ, ビクッ, ゴロン. Existing ones are reused: くんくん, ふみふみ, すやすや, ゴロゴロ, ケリケリ, こてん, ツーン, ペシッ, カプッ, チリン, ふぁ〜.

**6.2 毛玉.** A brushing that completes on a cat adds one to that cat's 毛玉 count (at most one a cat a day), shown in the notebook.

**6.3 Where the card opens.** As today, plus the yard (§10): an adopted cat's card opens over a yard backdrop (`NADE_ART` BG `yard`: the lawn and the house's wall, by day and by night). Opened in the yard, the card reads the cat's sleep from its yard element and plays its 「またね」 answer on its yard element (today both look for the cat at its own place only).

## 7. みお's talk
**7.1 Her introduction (once).** Lines, in order (her voice; the Chinese as given):
1. 「こんにちは！ ねこの会の {藤井|ふじい}です。」 — 你好！我是貓之會的藤井。
2. 「この {島|しま}の ねこの おせわを して います。」 — 我在照顧這座島上的貓。
3. 「{人|ひと}の {食|た}べものは、ねこの からだに よくないんです。」 — 人吃的東西對貓的身體不好。
4. 「でも、ねこの会の おやつなら、一日 一本 あげても いいですよ。」 — 不過貓之會的零食，一天可以給一條喔。
5. 「それから、ふつうは ねこを {連|つ}れて {帰|かえ}れません。」 — 還有，一般是不能把貓帶回家的。
6. 「でも、ねこが あなたを えらんだら、{家族|かぞく}に なれます。」 — 不過，如果貓選了你，就能成為家人。
7. 「ひとり 二ひきまで ですけどね。」 — 不過一個人最多兩隻就是了。
8. 「これ、ねこ{手帳|てちょう}です。どうぞ！」 — 這是貓手帳，請收下！ (the notebook given here)
9. 「ねこの ことで わからない ことが あったら、{聞|き}いて くださいね。」 — 關於貓有什麼不懂的，就來問我喔。

**7.2 Her picks afterwards** (her greeting 「いらっしゃい！ ねこたち、{元気|げんき}ですよ。」 — 歡迎！貓咪們都很好喔。, then the hero's replies):
- 「おもちゃを {見|み}せて ください。」 → the goods list (§3.2).
- 「ねこ{手帳|てちょう}を {見|み}せて ください。」 → the notebook (§5).
- 「ねこの こと、{教|おし}えて ください。」 → today's hint (§7.3).
- 「ちょっと よっただけです。」 → her 「また いつでも どうぞ。」 and the talk ends.

**7.3 Today's hint.** One a day, kept for the day (asked again, she repeats it). It is the first not yet told of: the hints of the cats the hero has met in a card, the one with the most paws first, each cat's 最愛 hint before its second one. All told: 「みんな、あなたに {会|あ}えるのを {楽|たの}しみに して いますよ。」 — 大家都很期待見到你喔。 A told hint is kept (the notebook shows the condition's text from it).

| cat | 最愛 hint | second hint |
|---|---|---|
| だいきち | 「だいきちは いつも はこの {上|うえ}で ねて いますね。ふかふかの ものが すきなんですよ。」 — だいきち總是在箱子上睡覺吧。牠喜歡軟綿綿的東西喔。 | 「だいきちが ねる ときは、さわらないで {見|み}て いて あげて ください。」 — だいきち要睡的時候，請別摸牠，在旁邊看著就好。 |
| ミケ | 「ミケは {音|おと}が {出|で}る おもちゃが {大好|だいす}き。チリンって {鳴|な}る ものとか。」 — ミケ最喜歡會發出聲音的玩具，像是會叮鈴響的東西。 | 「ミケは あごの {下|した}を なでられるのが すきですよ。」 — ミケ喜歡被摸下巴下面喔。 |
| クロ | 「クロは ボールを {投|な}げると、{持|も}って きて くれるんですよ。{犬|いぬ}みたいでしょう。」 — 丟球給クロ，牠會叼回來喔，很像狗吧。 | 「クロは {三回|さんかい}くらい {持|も}って くると、{満足|まんぞく}するんです。」 — クロ大概叼回來三次就會滿足了。 |
| おもち | 「おもちは {毛|け}が {長|なが}いから、ブラシで とかして あげると {喜|よろこ}びますよ。」 — おもち的毛很長，用梳子幫牠梳，牠會很開心喔。 | 「{毛|け}の {流|なが}れに そって、ゆっくり とかして あげて くださいね。」 — 請順著毛的方向慢慢梳喔。 |
| みかん | 「みかんは {食|た}べるのが {大好|だいす}き。おやつを あげたら、きっと おなかを {見|み}せますよ。」 — みかん最愛吃了。給牠零食，牠一定會露出肚子喔。 | 「みかんは おなかを なでても {怒|おこ}らない、めずらしい ねこなんです。」 — みかん是摸肚子也不會生氣的稀有貓。 |
| ぎん | 「ぎんは せまい ところが すきなんです。はことか。」 — ぎん喜歡窄窄的地方，像是箱子。 | 「ぎんは、さわられすぎると いなくなっちゃうんです。{少|すこ}しだけに して あげて ください。」 — ぎん被摸太多就會跑掉，請只摸一點點就好。 |
| こてつ | 「こてつは うごく ものを {追|お}いかけるのが {大好|だいす}き。ねこじゃらしで あそんで あげて ください。」 — こてつ最喜歡追會動的東西，請用逗貓棒陪牠玩。 | 「こてつは つかれるまで あそぶと、こてんって ねちゃうんですよ。」 — こてつ玩到累了，就會咚一聲睡著喔。 |
| あずき | 「あずきは かくれんぼが すきなんです。はこが あると、すぐ {入|はい}りますよ。」 — あずき喜歡玩捉迷藏，有箱子就會馬上鑽進去喔。 | 「かくれた あずきが {顔|かお}を {出|だ}したら、なでて あげて ください。」 — 躲起來的あずき探出頭的時候，請摸摸牠。 |
| ぶち | 「ぶちは {新|あたら}しい ものが {大好|だいす}き。いろいろな おもちゃを {見|み}せて あげて ください。」 — ぶち最喜歡新東西，請給牠看看各種玩具。 | 「ぶちは、ぜんぶの おもちゃで あそんだら、きっと なかよしに なれますよ。」 — 用全部的玩具陪ぶち玩過，一定能變成好朋友喔。 |
| しお | 「{港|みなと}の しおは、おやつが {大好|だいす}きなんですって。」 — 聽說港口的しお最喜歡零食了。 | 「しおは あごの {下|した}が すきみたいですよ。」 — しお好像喜歡下巴下面喔。 |
| ゆず | 「{月|つき}の{湯|ゆ}の ゆずは、ふかふかの {上|うえ}で ねるのが すきらしいですよ。」 — 聽說月の湯的ゆず喜歡睡在軟綿綿的東西上。 | 「ゆずは {頭|あたま}を なでられるのが すきみたいです。」 — ゆず好像喜歡被摸頭。 |
| ちゃちゃ | 「{公民館|こうみんかん}の ちゃちゃは、{鈴|すず}の {音|おと}が すきみたいです。」 — 公民館的ちゃちゃ好像喜歡鈴鐺的聲音。 | 「ちゃちゃは ほっぺを なでられるのが すきなんですって。」 — 聽說ちゃちゃ喜歡被摸臉頰。 |
| なつ | 「ゆかた{屋|や}の なつは、ブラシで とかされるのが すきだそうです。」 — 聽說ゆかた屋的なつ喜歡被梳毛。 | 「なつは {頭|あたま}を なでられるのが すきみたいです。」 — なつ好像喜歡被摸頭。 |

(The second hints of ミケ, みかん and the town cats name parts their test.3 characters love: chatty → chin, belly → belly, sweet and sleepy → head or cheek.)

## 8. Bonds in the island scene, and adoption
**8.1 What the island cats do by paws** (NEKO; not during a tour, not under reduced motion, not while a card is open):
- Ties between cats go by the island list's order: tora, mike, kuro, shiro, chatora, hai, ko1, ko2, ko3.
- **Paws ≥ 2 — a greeting:** each time the hero lands by boat, the free island cat with the most paws (≥ 2, not adopted) walks to him near the landing and sits facing him; it goes back to its round when he walks off, or after 15 s.
- **Paws ≥ 4 — following:** the free island cat with the most paws (≥ 4, not adopted; one at most) follows the hero about the island, 50–70 px behind on his path, and sits when he stops. While a card is open with another cat it sits and waits. ぎん follows 110–130 px behind, and when the hero faces it, it sits and looks away.
- **Paw 5:** it follows as at 4, and does not stop.
- A cat that follows is drawn and tapped as any island cat (its PLACE_USE box follows it).

**8.2 Adoption at the boat.** When the hero leaves by boat (taps the boat or 健二 and says yes to going back) with an island cat at paw 5 that is not adopted (under reduced motion: any such cat; it is taken to have come along), before the ride:
- **Fewer than two adopted:**
  - 健二: 「お、その ねこ、ついて きたぞ。」 — 喔，那隻貓跟過來了。
  - みお: 「(name)、あなたから はなれませんね。」 — (name)離不開你呢。 (one line a cat, nine lines)
  - みお: 「ねこが あなたを えらんだんです。いっしょに {帰|かえ}りますか？」 — 是貓選了你。要一起回去嗎？
  - The hero's choice: 「はい、いっしょに {帰|かえ}ります。」 or 「もう {少|すこ}し {待|ま}って ください。」
  - Yes: みお 「(name)を、よろしく おねがいします。」 — (name)就拜託你了。 (nine lines); the cat hops into the boat; the ride's fade shows it on board; on arrival a card 「(name)が {家族|かぞく}に なりました！」 (中文: 「(name)成為家人了！」) with its face; the cat is added to `state.neko.home` and lives in the yard from now on (§10).
  - Wait: みお 「わかりました。また {来|き}て あげて くださいね。」 — 好的。請再來看牠喔。 The cat sits on the quay as the boat leaves; it greets and follows again next time.
- **Two already adopted:**
  - みお: 「この{子|こ}、ついて きちゃいましたね。」 — 這孩子跟過來了呢。
  - みお: 「でも、ねこの会の きまりで、ひとり 二ひきまで なんです。」 — 可是貓之會的規定，一個人最多兩隻。
  - みお: 「ごめんなさい。また {会|あ}いに {来|き}て あげて くださいね。」 — 對不起，請再來看看牠喔。
  - The cat stays (it sits on the quay); it greets and follows on later visits.
- An adopted cat is gone from 猫島 (NEKO does not draw it; its PLACE_USE entry is gone). みお is there at the boat for these talks when the stall is open; after 21:00 健二 says his line and the hero's choice is made with no lines of hers (「(name)、いっしょに {帰|かえ}ろう。」 the hero's own, voiced).

## 9. State and sync: `state.neko`
- A new top-level key, made by `normalizeState`, merged by sync-core:
  - `met`: the day みお was met ('' before).
  - `goods`: `{ [goodId]: day }` — kept goods and the day each was bought.
  - `treats`: `{ got: { [deviceId]: n }, used: { [deviceId]: n } }` — held = Σgot − Σused (per device, as `purse.spent`).
  - `fed`: `{ [catId]: day }` — the day each cat last had its treat.
  - `bond`: `{ [catId]: { paws, day, fav, hate, cond, tried: [goodIds], fluff, fluffDay, hints } }` — paws 0–5; day = the day of the last paw; fav/hate/cond = found; tried = goods used on it (a play or a dislike's reaction); hints = how many of its two hints were told.
  - `home`: `[{ id, on }]` — adopted cats in order, two at most.
  - `hint`: `{ day, id, n }` — today's hint.
- **Merge** (another device's copy): met = the earlier non-empty day; goods = union (earlier day); treats = per device max of got and of used; fed = per cat the later day; bond per cat: paws max, day later, fav/hate/cond OR, tried union, fluff max, fluffDay later, hints max; home = union by id ordered by `on`, the first two kept (any others stay at paw 5 on the island); hint = the later day's.
- Node tests for normalize and merge.

## 10. The yard: adopted cats at home
- Each adopted cat lives in the yard (#/outside), drawn with NEKO's side-on art in its own coat, at about the scale of the island's cats against the yard's hero.
- **Spots:** the door step, under the tree, the lawn by the path, beside the mailbox; and beside or on yard wares when placed: on the 縁側 (`engawa`, asleep), beside the pond (`pond`, watching the koi 「じーっ」), beside the stone lantern and the tanuki. The same 60 px rule, clear of the hero's paths and the wares' taps.
- **Doings:** the island's (strolls every 25–45 s between spots at 40 px/s, sit then curl after 6 s, its own doing every 12–20 s; each cat's home pose from the island — こてつ bats at a butterfly, as it has no float). By night (18–6) both curl up by the door step. Under reduced motion they keep still.
- **Greeting:** when the hero comes out to the yard, the first adopted cat that is free walks to him and sits.
- **A tap** walks the hero over and opens the card over the yard's backdrop (§6.3); paws stay full; the goods work as on the island.
- 書房 (the room) is next round.

## 10a. Architecture (files and what each owns)
- **js/71z_nk.js — `NK`** (new): `state.neko`'s reads and writes and its rules (§4, §9): paws, the day's paw, discoveries, conditions, treats, goods owned, the adopted list, today's hint; and みお's stall: her talk and picks, the goods modal and buying, the popup, the notebook modal; its `lines(add)` for 生成.
- **js/71z_nade_goods.js — `NADE_GOODS`** (new, loaded before 71z_nade.js): the tray and the six plays (§6). NADE hands it, at open, a small kit of its internals (the card's state, hold/pop/label, mood, timers) and passes it the stage's pointer events while a good is held; it reports each play to NADE, which applies §4 through `NK`. 71z_nade.js stays under about 700 lines.
- **js/71z_nade_art.js — `NADE_ART`**: the new cat states (§6.1) and BG `yard`, through its existing state names and shared geometry. The goods' own stage drawings may live in NADE_GOODS.
- **js/71z_neko.js — `NEKO`**: adopted cats left out of 猫島; the stall drawn, blocked and tapped; the greeting and following (§8.1) and the adoption at the boat (§8.2). It exports the side-on cat drawing (its art by id, pose and facing, and the coats) for the yard. Bond behaviour may move to a new js/71z_neko_bond.js if NEKO passes about 900 lines.
- **js/71z_yardcats.js — `YCATS`** (new): the yard's adopted cats (§10), mounted from renderOutside as NEKO is, its cats inside `svg.land` elements so the `nj-` CSS applies, sized by `yScale`, layered `300 − Y` with the hero and the wares, its taps opening the card in the yard (§6.3).
- **js/40_core.js / js/sync-core.js**: `state.neko`'s default, normalising and merge (§9).
- **events.js**: CAST `mio` (look, hours `[[10, 21, 'nekojima', 'stall']]`, her spot in TOWN.SPOTS.nekojima), 健二's hours, the goods (`TOWN.NK.goods`), her lines and the hints (`TOWN.NK`), the new pops in TOWN.NADE; EVENTS_VERSION 104. scripts/check-events.js checks them (every line has its Chinese, ruby marks, the voice).
- **js/80_tts.js**: CAST_VOICE `mio`.

## 11. Testing
- e2e (new tests in tests/e2e/test_nekojima_shop.py, and test_nade.py for the card):
  - the hours (健二 at the harbour 10–21, the izakaya 21–23), the stall drawn and tapped, her introduction once, the notebook given;
  - buying each good (yen paid, kept goods once, treats to 10), the lines said;
  - each play (its states and pops) and each cat's 最愛, dislike and condition; the paw rules (one a day, 70 mood, the 5th's needs, a walk-off earns nothing);
  - the notebook's pages and discoveries; today's hint order;
  - greeting, following, ぎん's distance; adoption with room, the wait choice, and with two at home; the adopted cat gone from the island;
  - the yard's cats drawn, walking, tapped to the card; night and reduced motion;
  - the tray, the notebook and the goods list at all eight sizes (no sideways scroll, the buttons in view).
- Node: `state.neko`'s normalize and merge; check-events for the new lines and goods.
- Shots for the reviewers (scratchpad): the stall at 390 and 1280; the goods list; each play; the notebook; the adoption talk; the yard with two cats by day and night.

## 12. Not in this round
- Cats in 書房 (next round); giving an adopted cat back or swapping; adopting the town cats; buying with 言靈; any paid item (IAP).
