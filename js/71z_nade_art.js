'use strict';
// ---------- 嚕貓 v2's art (2026-12-02, docs/superpowers/specs/2026-12-02-nade-v2-review-fixes-design.md §1.3, §2) ----------
// The close-up's cat (NADE, js/71z_nade.js) drawn alone on a 360 × 440 stage in the town's flat style: each of the thirteen facing us in a
// loaf, its head big (a kitten smaller, its head bigger for it), ported from the mock (docs/superpowers/specs/assets/2026-12-02-nade-v2-
// mock.html: cat(), BODY, HEADS, RUFF, EARL_N, TAILS, the accessories) with §1.3's amendments — a name and a look of its own (LOOKS); the
// scene's sides as seen (Task 3: ミケ's black ear over its black patch on the right, あずき's on the left; おもち's blue eye on the left;
// ぶち's grey patch and ear on the left; だいきち's さくら耳 on the left, ぎん's on the right; しお's grey ear on the right); だいきち's hook
// showing (C14); ミケ's bobtail low behind its haunch (C15); しお's narrow crown (C16); ちゃちゃ's 茶白, its collar and bell (C10); ゆず on a
// folded towel (C7); なつ's obi bow (C23). Every state the card shows (cat: its state; part: one part of it drawn anew), where a finger
// finds each part as it is drawn now (zones: the head's lean only half the drawing's), its face's box (the card's pops keep off it), and
// the places behind it by day and by night (bg: the close-up's own backdrops, moved here from js/71z_nade.js)
const NADE_ART = (() => {
  const f1 = (v) => (Math.round(v * 10) / 10).toString();
  const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16), ch = [n >> 16, (n >> 8) & 255, n & 255];
    return '#' + ch.map((c) => Math.round(k < 0 ? c * (1 + k) : c + (255 - c) * k)).map((c) => c.toString(16).padStart(2, '0')).join(''); };
  const lineOf = (co) => (co.dark ? '#18161c' : shade(co.c, -0.46));   // its outline: its own colour gone dark (on a black coat, near black)
  const inkOf = (co) => (co.dark ? '#e2dacd' : '#4a3a2c');   // its face's lines (light on a black cat)
  const HEART = 'M0 5 C-9 -1 -11 -8 -5.6 -10.6 C-2.6 -12 0 -10 0 -7.6 C0 -10 2.6 -12 5.6 -10.6 C11 -8 9 -1 0 5 Z';
  const S = (d, c, wd, extra = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${wd}" stroke-linecap="round" stroke-linejoin="round"${extra ? ' ' + extra : ''}/>`;
  const mirror = (g) => `<g transform="translate(360 0) scale(-1 1)">${g}</g>`;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  let seq = 0;

  // ======== the thirteen: a coat (colours: c its fur, w its bib and paws, m a tabby's stripes, p its patches — the first the bigger, a
  // calico's black the second — pm the stripes on a patch, ear the pink inside, eye, earL / earR an ear in another colour as seen, tail)
  // and a look (lk: its shapes, its accessories, its own eyes, mouth and ears at rest) ========
  const LOOKS = {
    tora: { co: { c: '#a8865e', m: '#6a4e34', w: '#eee2cc', ear: '#e6a8a0', eye: '#c8a23a' }, lk: { body: 'chubby', head: 'jowl', tail: 'hook', notch: 'L', eyes: 'half' } },
    mike: { co: { c: '#fbf7ef', w: '#fbf7ef', p: ['#e8964a', '#3a3230'], ear: '#f0b4ac', eye: '#c8a23a', earR: '#3a3230' }, lk: { tail: 'bob', lashes: 1, mouth: 'meow' } },
    kuro: { co: { c: '#36323c', w: '#36323c', ear: '#7a6068', eye: '#e8c23a', dark: 1 }, lk: { body: 'slim', head: 'slim', tail: 'long', star: 1 } },
    shiro: { co: { c: '#fbfaf6', w: '#fbfaf6', ear: '#f0b4ac', eye: ['#5aa0d8', '#e8c23a'] }, lk: { body: 'fluffy', head: 'fluffy', tail: 'plume', earTuft: 1 } },
    chatora: { co: { c: '#eaa452', m: '#c0702a', w: '#fbe8cc', ear: '#f0a8a0', eye: '#9ab83a' }, lk: { body: 'chubby', head: 'jowl', eyes: 'squint', mouth: 'smile', rosy: 1 } },
    hai: { co: { c: '#8e96a2', m: '#747b88', w: '#c4c8d0', ear: '#d0a0a6', eye: '#7ab86a' }, lk: { body: 'slim', head: 'slim', tail: 'long', notch: 'R', bigEars: 1, eyes: 'side', look: [7, 1], ears: 'soft', tilt: 6, mouth: 'pout' } },
    ko1: { co: { c: '#a89e8c', m: '#6e6454', w: '#efe8dc', ear: '#f0b4ac', eye: '#6a9ad0' }, lk: { kitten: 1, ahoge: 1, tail: 'stub', bigEars: 1, eyes: 'wide', mouth: 'meow' } },
    ko2: { co: { c: '#fbf7ef', w: '#fbf7ef', p: ['#e8964a', '#3a3230'], ear: '#f0b4ac', eye: '#6a9ad0', flip: 1, earL: '#3a3230' }, lk: { kitten: 1, maro: 1, tail: 'stub', bigEars: 1 } },
    ko3: { co: { c: '#fbfaf6', w: '#fbfaf6', p: ['#9aa0aa'], ear: '#f0b4ac', eye: '#6a9ad0', earL: '#9aa0aa' }, lk: { kitten: 1, patchEye: 'L', tail: 'stub', bigEars: 1, tilt: -8 } },
    minato: { co: { c: '#f6f2ea', w: '#f6f2ea', p: ['#a0a6b0'], pm: '#6f7580', ear: '#ecaaa4', eye: '#b8973e', crown: 1, earR: '#a0a6b0' }, lk: { body: 'chubby', head: 'jowl', acc: 'marine', mouth: 'meow' } },
    sento: { co: { c: '#e6a65a', m: '#c27c3a', w: '#f6e6cc', ear: '#ecaaa4', eye: '#c8a23a' }, lk: { towel: 1, rosy: 1 } },
    kominkan: { co: { c: '#fbf8f2', w: '#fbf8f2', p: ['#e6a65a'], pm: '#c27c3a', ear: '#ecaaa4', eye: '#8fb04a', chashiro: 1, earL: '#e6a65a', earR: '#e6a65a', tail: '#e6a65a', tm: '#c27c3a' }, lk: { acc: 'bell', polite: 1 } },
    yudori: { co: { c: '#e8a050', m: '#c8803a', w: '#e8a050', ear: '#ecaaa4', eye: '#d0a03a', earL: '#c8803a', earR: '#c8803a', tail: '#c8803a' }, lk: { body: 'slim', acc: 'obi', lashes: 1 } }
  };

  // ======== its shapes (stage units; a grown cat's, a kitten's drawn smaller about its feet — KB — its head bigger for it — KH) ========
  const BODY = {
    round: 'M64 404 C60 336 112 290 180 290 C248 290 300 336 296 404 C294 420 268 428 180 428 C92 428 66 420 64 404 Z',
    chubby: 'M50 404 C44 328 104 284 180 284 C256 284 316 328 310 404 C308 422 276 430 180 430 C84 430 52 422 50 404 Z',
    slim: 'M82 404 C80 340 122 292 180 292 C238 292 280 340 278 404 C276 420 254 428 180 428 C106 428 84 420 82 404 Z',
    fluffy: 'M58 404 L52 396 L59 389 L54 378 L64 371 L61 358 L73 352 C88 310 132 288 180 288 C228 288 272 310 287 352 L299 358 L296 371 L306 378 L301 389 L308 396 L302 404 C300 422 270 430 180 430 C90 430 60 422 58 404 Z',
    // on its back (へそ天, seen from above): the belly up, its head at the top facing us, its front paws folded on its chest, its hind feet up
    belly: 'M70 380 C66 316 110 276 180 276 C250 276 294 316 290 380 C288 420 250 436 180 436 C110 436 72 420 70 380 Z'
  };
  // its back as touched (spec §1.4, C3): over its shoulder and down its side, on our left as seen — an ellipse [x, y, rx, ry, turn] fitted
  // inside each body's outline, 3 units in from it all round (the other side its mirror); on its back, its sides by the belly
  const BACK = { round: [106, 360, 28, 60, 30], chubby: [98, 360, 34, 64, 30], slim: [116, 368, 24, 52, 15], fluffy: [104, 360, 28, 64, 30], belly: [108, 354, 30, 60, 15] };
  const HALO = { round: [180, 360, 122, 74], chubby: [180, 358, 136, 78], slim: [180, 362, 104, 72], fluffy: [180, 360, 130, 76], belly: [180, 356, 118, 84] };   // its fur puffed: round each body
  const HEADS = {
    round: 'M180 128 C238 128 282 162 286 210 L297 230 L285 236 L294 256 L277 263 C263 290 222 308 180 308 C138 308 97 290 83 263 L66 256 L75 236 L63 230 L74 210 C78 162 122 128 180 128 Z',
    jowl: 'M180 132 C238 132 280 162 286 208 L303 231 L290 238 L301 259 L282 268 C268 299 224 314 180 314 C136 314 92 299 78 268 L59 259 L70 238 L57 231 L74 208 C80 162 122 132 180 132 Z',
    slim: 'M180 130 C232 130 272 160 278 206 L288 228 L278 234 L284 252 L270 260 C256 288 220 306 180 308 C140 306 104 288 90 260 L76 252 L82 234 L72 228 L82 206 C88 160 128 130 180 130 Z'
  };
  HEADS.fluffy = HEADS.round;
  const FACE = { round: [66, 180, 294, 306], jowl: [57, 180, 303, 314], slim: [72, 180, 288, 306] };   // the face's box (pops keep off it)
  FACE.fluffy = FACE.round;
  const RUFF = (() => { const p = []; for (let i = 0; i <= 34; i++) { const a = (-28 + i * (236 / 34)) * Math.PI / 180, r = i % 2 ? 0.91 : 1; p.push(`${(180 + Math.cos(a) * 128 * r).toFixed(1)} ${(250 + Math.sin(a) * 92 * r).toFixed(1)}`); } return 'M' + p.join(' L') + ' Z'; })();
  const EARL = 'M86 190 C80 152 86 116 102 98 C116 102 144 122 156 142 Z', EARLi = 'M99 170 C99 146 103 124 109 114 C119 120 134 134 142 148 Z';
  const EARL_N = 'M86 190 C80 154 84 128 93 110 L104 119 L111 101 C124 108 144 124 156 142 Z', EARLi_N = 'M99 170 C99 150 102 134 106 126 C116 130 132 138 142 148 Z';   // さくら耳: its tip cut in a V
  const EAR_TURN = { up: [0, 0, 0], soft: [-12, 0, 2], flat: [-54, 6, 16], flick: [-24, 0, 2] };   // [turn about its foot, dx, dy]: soft, イカ耳 (flat), a flick
  // the tails by type (C14: だいきち's hook ends out past its paw, x 250 or more), and what each does: sway (at rest), up (happy), thump
  // (annoyed, slapped on the ground); round the front (drawn over the body) or up behind it (back)
  const TAILS = {
    wrap: { sway: 'M288 396 C316 398 318 421 278 424 C254 425 238 423 226 421', w: 20.6 },
    hook: { sway: 'M288 396 C318 398 322 423 288 425 C278 426 270 425 266 423 L258 406', w: 20.6 },
    long: { sway: 'M272 384 C328 372 340 300 320 250 C314 236 299 236 301 249', w: 14.6, back: 1 },
    plume: { sway: 'M268 380 C330 366 346 294 318 252 C308 238 291 242 297 257', w: 33, back: 1 },
    stub: { sway: 'M282 404 C300 402 308 390 304 378', up: 'M284 392 C304 378 314 358 308 338', thump: 'M282 410 C300 413 316 415 326 420', w: 18 },
    bob: { w: 0 }
  };
  const TAIL_UP = 'M276 372 C330 350 340 290 314 260 C306 250 293 254 297 265', TAIL_THUMP = 'M286 400 C310 404 326 408 332 414';
  const BELLY_TAIL = { sway: 'M232 414 C270 420 316 416 338 398', up: 'M250 410 C292 396 316 366 312 334', thump: 'M236 412 C270 418 300 420 322 416' }, BELLY_STUB = 'M236 420 C256 424 270 420 276 412';
  const GRAB = { loaf: [180, 350], belly: [180, 300], crouch: [180, 362] };   // where clamped paws hold what they grab (crouched: under its chin)
  // ---- the goods it is with (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §6.1), a grown cat's size (a
  // kitten's about its feet, KB): a cardboard box — its front x0–x1 from its rim down to the ground, its open top back to bx0–bx1 at back —
  // as it fits one (box, boxhide) or as it is too small for みかん (stuck: its sides bowed out by her); a 座布団, sat on at CUSHION_TOP ----
  const BOXES = { box: { x0: 56, x1: 304, rim: 320, bx0: 72, bx1: 288, back: 298 }, stuck: { x0: 92, x1: 268, rim: 348, bx0: 104, bx1: 256, back: 332 } };
  // the bell ball (as ねこの会's picture: red, its shade, a yellow stripe, a gold bell tied on with a ribbon), about 0 0 — on the floor its bell
  // up on our right (BALL), in a mouth hanging under it (BALL_HUNG)
  const BELL = (x, y) => `<circle cx="${x}" cy="${y}" r="4.7" fill="#e6c23a" stroke="#9a7a1a" stroke-width="1"/><path d="M${f1(x - 2.4)} ${f1(y + 1.2)} h4.8" stroke="#9a7a1a" stroke-width="1.1"/><circle cx="${x}" cy="${f1(y + 2.8)}" r=".9" fill="#9a7a1a"/>`;
  const BALL_BODY = '<circle r="13" fill="#e2574c" stroke="#8a2a24" stroke-width="2"/><path d="M-11.1 6.4 A13 13 0 0 0 12 5 A15.4 15.4 0 0 1 -11.1 6.4 Z" fill="#b8403a"/>'
    + '<path d="M-12.6 -2.4 Q0 3.5 12.8 -2.9" stroke="#f6d04a" stroke-width="2.8" fill="none"/><path d="M-8.4 -7.1 A9.4 9.4 0 0 1 -1.9 -11.8" stroke="#fff" stroke-opacity=".6" stroke-width="2.1" fill="none" stroke-linecap="round"/>';
  const BALL = BALL_BODY + '<path d="M8.3 -9.6 Q11.8 -11.6 13.5 -14.3" stroke="#d0453c" stroke-width="1.9" fill="none"/>' + BELL(15.1, -16.8);
  const BALL_HUNG = BALL_BODY + '<path d="M9 9.4 Q11 13 10.4 16" stroke="#d0453c" stroke-width="1.9" fill="none"/>' + BELL(10.4, 20.6);
  const CUSHION_TOP = 406, kbY = (y) => 428 + 0.7 * (y - 428), khY = (y) => 352 + 0.86 * (y - 308);   // a kitten's feet's (KB) and head's (KH) scale, upright
  // the whole cat's shift up onto the cushion (lift), its head's down into the box (sink: as it peeks its ears and eyes over the rim, else
  // its ears' tips alone) — stage units, read by the drawing and the zones alike (R16)
  const liftOf = (lk, pose) => (pose === 'zabuton' ? Math.round(((lk.kitten ? kbY(CUSHION_TOP) : CUSHION_TOP) - 428) * 10) / 10 : 0);
  const rimOf = (lk) => (lk.kitten ? kbY(BOXES.box.rim) : BOXES.box.rim);   // the box's rim on the stage
  // ---- crouched to pounce (the teaser): its head DROP lower (a kitten's KD), its body squat about its feet (SQUAT), its front paws flat and
  // apart; its rump up behind its head, over its ears' tips, its tail up off it (rumpOf: stage units) ----
  const DROP = 36, KD = 31, SQUAT = 'translate(180 428) scale(1.06 .8) translate(-180 -428)', squat = ([x, y, rx, ry, ...m]) => [180 + 1.06 * (x - 180), 428 + 0.8 * (y - 428), rx * 1.06, ry * 0.8, ...m];
  function rumpOf(lk) {
    const k = lk.kitten ? 0.74 : 1, tip = 168 - 70 * (lk.bigEars ? 1.12 : 1), ear = lk.kitten ? khY(tip) + KD : tip + DROP;   // its ears' tips, crouched
    const top = ear - 30 * k, rx = 96 * k, ry = 58 * k, cy = top + ry, x = 180 + rx * 0.6, y = cy - ry * 0.74;
    const tail = lk.tail === 'stub' ? `M${f1(x)} ${f1(y)} C${f1(x + 8)} ${f1(y - 10)} ${f1(x + 14)} ${f1(y - 22)} ${f1(x + 10)} ${f1(y - 32)}`
      : `M${f1(x)} ${f1(y)} C${f1(x + 30 * k)} ${f1(y - 28 * k)} ${f1(x + 4 * k)} ${f1(y - 62 * k)} ${f1(x + 26 * k)} ${f1(y - 94 * k)} C${f1(x + 32 * k)} ${f1(y - 102 * k)} ${f1(x + 44 * k)} ${f1(y - 98 * k)} ${f1(x + 38 * k)} ${f1(y - 86 * k)}`;
    return { cx: 180, cy, rx, ry, top, tail, w: (TAILS[lk.tail || 'wrap'].w || 0) * (lk.kitten ? 0.8 : 1), bob: lk.tail === 'bob' ? [x - 2, y - 6] : null };
  }
  function sinkOf(lk, st) {
    if (st.pose === 'crouch') return lk.kitten ? KD : DROP;
    if (st.pose !== 'boxhide') return 0;
    const rim = rimOf(lk), hy = (y) => (lk.kitten ? khY(y) : y);   // its eyes' foot, its ears' tips (as drawn: a kitten's bigger eyes, big ears)
    return Math.round((st.peek ? rim - 3 - hy(214 + 24 * (lk.kitten ? 1.16 : 1)) : rim - 24 - hy(168 - 70 * (lk.bigEars ? 1.12 : 1))) * 10) / 10;
  }
  // ---- what the drawing and the zones both read (Task 4's review, R16: one place each, so where a finger finds a part never drifts from
  // where it is drawn) ----
  // an ear's turn [degrees about its foot, dx, dy] in the state's ears: the one flicked turned out, the other up
  const earTurnOf = (ears, side) => EAR_TURN[ears === 'flick' + side ? 'flick' : ears.startsWith('flick') ? 'up' : ears] || EAR_TURN.up;
  // the tail as it is held now: its type's path for what it does (on its back, out along the ground), its width, behind the body or round its
  // front; a bobtail's pom-pom spot instead of a path
  function tailOf(lk, st) {
    if (st.pose === 'crouch') { const R = rumpOf(lk); return R.bob ? { bob: R.bob, back: true, w: 0, stage: true } : { d: R.tail, w: R.w, back: true, stage: true }; }   // up off its rump (stage units)
    const T = TAILS[lk.tail || 'wrap'], k = st.tail, belly = st.pose === 'belly';
    if (lk.tail === 'bob') return { bob: belly ? [262, 412] : k === 'up' ? [300, 372] : [298, 398], back: !belly, w: T.w };
    return { d: belly ? (lk.tail === 'stub' ? BELLY_STUB : BELLY_TAIL[k]) : T[k] || (k === 'up' ? TAIL_UP : k === 'thump' ? TAIL_THUMP : T.sway), w: T.w, back: !belly && (k === 'up' || (k === 'sway' && Boolean(T.back))) };
  }
  // the paws as drawn and touched: the front two — on the ground (rest; a polite one's close together), kneading (one pressed down, the other
  // up: CSS presses them in turn), one turned up showing its pads (up: on our left as seen; upR: on our right, the one touched), a swat out
  // at the finger, both clamped (grab) on what they hold — each { leg: its path from the body, mitt: [x, y, turn, rx, ry] (its top) or pads:
  // [x, y, turn, r] (turned up), stripes: a tabby's on that leg, hit: where a finger finds it, if not at its middle }; on its back its hind
  // feet up too (pads, not touched); lw: the legs' width; paw / pad: the touched shapes' size; knead: the two marks by kneading paws.
  // (2026-12-03) Both up as it pounces, its pads at us (pounce: its legs no longer than a paw turned up); crouched, flat on the ground and
  // apart, or clamped under its chin (grab: on the teaser's feathers)
  const POUNCE = [{ leg: 'M152 372 L130 322', pads: [126, 312, -14, 25] }, { leg: 'M208 372 L230 322', pads: [234, 312, 14, 25] }];
  function pawsOf(lk, pose, paws) {
    const [pa, pb] = lk.polite ? [158, 202] : [146, 214], rx = lk.polite ? 22 : 25;
    if (pose === 'boxhide') return { lw: 34, paw: [26, 17], pad: 27, knead: [], hind: [], front: [] };   // down in its box: none in sight
    if (pose === 'crouch') return { lw: 34, paw: [27, 15], pad: 25, knead: [], hind: [], front: paws === 'pounce' ? POUNCE
      : paws === 'grab' ? [{ leg: `M${pa} 414 L164 372`, mitt: [164, 362, 34, 22, 15] }, { leg: `M${pb} 414 L196 372`, mitt: [196, 362, -34, 22, 15] }] : [{ mitt: [pa - 18, 421, 0, rx + 2] }, { mitt: [pb + 18, 421, 0, rx + 2] }] };
    if (BOXES[pose]) {   // in a box (or stuck in one): its front paws over the rim, at rest or kneading on it
      const y = BOXES[pose].rim + 6, [qa, qb] = pose === 'stuck' ? [134, 226] : lk.polite ? [128, 232] : [118, 242], k = paws === 'knead';
      return { lw: 34, paw: [26, 17], pad: 27, knead: [qa - 30, y - 8, qb + 30, y - 16], hind: [], front: [{ mitt: [qa, y + (k ? 4 : 0), 0, lk.polite ? 22 : 24] }, { mitt: [qb, y - (k ? 6 : 0), 0, lk.polite ? 22 : 24] }] };
    }
    if (pose !== 'belly') return { lw: 34, paw: [lk.polite ? 23 : 26, 17], pad: 27, knead: [pa - 32, 394, pb + 32, 386], hind: [], front: {
      rest: [{ mitt: [pa, 418, 0, rx] }, { mitt: [pb, 418, 0, rx] }],
      knead: [{ mitt: [pa, 422, 0, rx] }, { mitt: [pb, 410, 0, rx] }],
      up: [{ leg: 'M144 370 L102 340', stripes: 'M114.6 359 L123.4 346.4 M128.6 368 L137.4 355.4', pads: [88, 330, 0, 27], hit: [88, 332] }, { mitt: [pb, 418, 0, rx] }],
      upR: [{ mitt: [pa, 418, 0, rx] }, { leg: 'M216 370 L258 340', stripes: 'M245.4 359 L236.6 346.4 M231.4 368 L222.6 355.4', pads: [272, 330, 0, 27], hit: [272, 332] }],
      swat: [{ mitt: [pa, 418, 0, rx] }, { leg: 'M206 396 L258 334', mitt: [266, 324, -40, 24, 16] }],
      grab: [{ leg: `M${pa} 410 L164 356`, mitt: [162, 348, 34, 22, 15] }, { leg: `M${pb} 410 L196 356`, mitt: [198, 348, -34, 22, 15] }],
      pounce: POUNCE
    }[paws] };
    return { lw: 30, paw: [22, 16], pad: 25, knead: [112, 296, 248, 308], hind: [{ leg: 'M110 414 L84 384', pads: [74, 372, -30, 22], sole: 1 }, { leg: 'M250 414 L276 384', pads: [286, 372, 30, 22], sole: 1 }], front: {
      rest: [{ leg: 'M120 300 L136 318', mitt: [138, 322, 20, 21, 14] }, { leg: 'M240 300 L224 318', mitt: [222, 322, -20, 21, 14] }],
      knead: [{ leg: 'M120 300 L134 312', mitt: [136, 314, 20, 21, 14] }, { leg: 'M240 300 L226 326', mitt: [224, 330, -20, 21, 14] }],
      up: [{ leg: 'M120 300 L100 278', pads: [92, 268, -20, 24] }, { leg: 'M240 300 L224 318', mitt: [222, 322, -20, 21, 14] }],
      upR: [{ leg: 'M120 300 L136 318', mitt: [138, 322, 20, 21, 14] }, { leg: 'M240 300 L260 278', pads: [268, 268, 20, 24] }],
      swat: [{ leg: 'M120 300 L136 318', mitt: [138, 322, 20, 21, 14] }, { leg: 'M240 300 L282 280', mitt: [292, 276, -60, 21, 14] }],
      grab: [{ leg: 'M122 300 L164 304', mitt: [166, 302, 50, 20, 14] }, { leg: 'M238 300 L196 304', mitt: [194, 302, -50, 20, 14] }],
      pounce: [{ leg: 'M120 300 L100 278', pads: [92, 268, -20, 24] }, { leg: 'M240 300 L260 278', pads: [268, 268, 20, 24] }]
    }[paws] };
  }

  // ======== what is drawn: a state ({ pose, eyes, mouth, ears, tail, paws, tilt, look, chin, press, blush }) with the look's own at rest
  // ('rest' or none: its own eyes, mouth and ears; tilt: toward the finger, ±8°, on its own; look: its pupils, ±5) ========
  // (pose, 2026-12-03: in a box, down in one — peek: its eyes up over the rim —, stuck in one, on the 座布団, crouched to pounce — its eyes
  // wide whatever else they would be —; mouth: a ball in it; paws: both up, pouncing; fur: puffed, startled)
  const STATES = {
    pose: ['loaf', 'belly', 'box', 'boxhide', 'stuck', 'zabuton', 'crouch'], eyes: ['open', 'wide', 'half', 'side', 'squint', 'shut', 'blink'], mouth: ['w', 'meow', 'smile', 'blep', 'lick', 'bite', 'pout', 'yawn', 'ball'],
    ears: ['up', 'soft', 'flat', 'flickL', 'flickR'], tail: ['sway', 'up', 'thump'], paws: ['rest', 'knead', 'up', 'upR', 'swat', 'grab', 'pounce'], fur: ['flat', 'puff']
  };
  function resolve(id, s = {}) {
    const lk = (LOOKS[id] || {}).lk || {}, own = (v, d, ok) => (v === undefined || v === null || v === 'rest' || !ok.includes(v) ? d : v), pose = STATES.pose.includes(s.pose) ? s.pose : 'loaf';
    const look = lk.look || (s.look ? s.look.map((v) => clamp(v, -5, 5)) : [0, 0]);   // its own glance (ぎん's, to the side), else after the finger
    return { pose, eyes: pose === 'crouch' ? 'wide' : own(s.eyes, lk.eyes || 'open', STATES.eyes), mouth: own(s.mouth, lk.mouth || 'w', STATES.mouth), ears: own(s.ears, lk.ears || 'up', STATES.ears),
      tail: own(s.tail, 'sway', STATES.tail), paws: own(s.paws, 'rest', STATES.paws), tilt: clamp(Number(s.tilt) || 0, -8, 8), look, chin: Boolean(s.chin), press: Boolean(s.press), blush: Boolean(s.blush), peek: Boolean(s.peek),
      fur: s.fur === 'puff' ? 'puff' : 'flat' };
  }
  // the head's whole turn: its own (ぶち's, ぎん's), toward the finger, and on its back a little to one side
  const turnOf = (lk, st) => (lk.tilt || 0) + st.tilt + (st.pose === 'belly' ? -10 : 0);
  const KB = 'translate(180 428) scale(.7) translate(-180 -428)', KH = 'translate(180 352) scale(.86) translate(-180 -308)';
  const headT = (lk, st) => { const s = sinkOf(lk, st); return `${s ? `translate(0 ${f1(s)}) ` : ''}${lk.kitten ? KH + ' ' : ''}rotate(${f1(turnOf(lk, st))} 180 304)`; };

  // ---- the parts, each its own (drawn anew alone: part) ----
  function build(id, state, uid) {
    const { co, lk } = LOOKS[id], st = resolve(id, state), u = uid || `na${++seq}`, belly = st.pose === 'belly';
    const L = lineOf(co), ink = inkOf(co), fur = co.c, w = co.w || co.c, tailC = co.tail || co.c, tm = co.tm || co.m;
    const P = {};
    P.shadow = `<ellipse cx="180" cy="${lk.towel ? 431 : 428}" rx="${lk.kitten ? 94 : belly ? 140 : lk.towel ? 150 : 132}" ry="${lk.kitten ? 9 : lk.towel ? 8 : 11}" fill="#4a3a2a" opacity=".16"/>`;
    P.towel = lk.towel ? `<g class="nade-towel"><rect x="34" y="408" width="292" height="28" rx="10" fill="#f7f3ea" stroke="#b9ae9c" stroke-width="2"/>${S('M42 417 H318 M42 428 H318', '#ddd4c4', 1.6)}${S('M40 422.5 H320', '#7a9cc8', 3.6)}${S('M288 410 v24', '#ddd4c4', 2)}</g>` : '';
    // the tail: by its type and what it does; up behind the body, or round its front (the bobtail's pom-pom low behind its haunch: C15);
    // its fur puffed (2026-12-03: ビクッ), a third thicker again and ragged
    const pf = st.fur === 'puff';
    const tailArt = () => {
      const t = tailOf(lk, st), k = st.tail;
      if (t.bob) { const c = co.p ? co.p[0] : tailC, [bx, by] = t.bob, z = pf ? 1.3 : 1, ps = [[0, 0, 15], [11, -8, 9], [12, 7, 9], [-3, -13, 8], [2, 13, 8]].map(([dx, dy, r]) => [f1(bx + dx * z), f1(by + dy * z), r * z]);
        return { back: t.back, root: [bx - 10, by], art: ps.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${f1(r + 2.2)}" fill="${L}"/>`).join('') + ps.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${f1(r)}" fill="${c}"/>`).join('') + thumpAt(k, bx + 18, by + 16) }; }
      const d = t.d, wd = t.w * (pf ? 1.7 : 1);
      let g = (pf ? `<path d="${d}" fill="none" stroke="${L}" stroke-width="${f1(wd + 13)}" stroke-dasharray="2.6 3.4"/>` : '') + S(d, L, wd + 5) + S(d, tailC, wd);
      if (tm) g += `<path d="${d}" pathLength="100" fill="none" stroke="${tm}" stroke-width="${wd}" stroke-dasharray="6 9"/>`;
      if (co.crown) g += `<path d="${d}" pathLength="100" fill="none" stroke="${co.p[0]}" stroke-width="${wd}" stroke-linecap="round" stroke-dasharray="20 80" stroke-dashoffset="20"/>`;   // its tip grey, nothing at its root
      if (lk.tail === 'plume' && k === 'sway' && !belly) g += S('M336 300 l9 -3 M337 318 l10 1 M330 338 l9 5 M322 262 l8 -6', L, 2.4);
      const xy = d.trim().split(/[\sA-Z]+/).filter(Boolean).map(Number);
      return { back: t.back, art: g + thumpAt(k, xy[xy.length - 2], xy[xy.length - 1]), root: xy.slice(0, 2) };
    };
    const thumpAt = (k, x, y) => (k === 'thump' ? S(`M${f1(x - 16)} ${f1(y - 14)} l-9 -6 M${f1(x)} ${f1(y - 19)} v-10 M${f1(x + 16)} ${f1(y - 14)} l8 -6`, ink, 2.8, 'opacity=".5"') : '');
    const tl = tailArt(), crouch = st.pose === 'crouch';
    P.tailB = tl.back && !crouch ? tl.art : ''; P.tailF = tl.back ? '' : tl.art; P.root = tl.root;
    // its fur puffed: a ring of tufts behind its body (as it sits or lies) and behind its head, a shade bigger than each
    const halo = ([cx, cy, rx, ry], a0, a1, n) => { const p = []; for (let i = 0; i <= n; i++) { const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180, r = i % 2 ? 1 : 1.14; p.push(`${f1(cx + Math.cos(a) * rx * r)} ${f1(cy + Math.sin(a) * ry * r)}`); }
      return `<path d="M${p.join(' L')} Z" fill="${fur}" stroke="${L}" stroke-width="2.4" stroke-linejoin="round"/>`; };
    P.puffB = pf ? halo(HALO[belly ? 'belly' : lk.body || 'round'], 168, 372, 28) : '';
    P.puffH = pf ? halo([180, 220, { jowl: 132, slim: 116, fluffy: 142 }[lk.head] || 126, lk.head === 'fluffy' ? 112 : 100], 140, 400, 34) : '';
    // crouched: its rump up behind its head (its fur, a patch, a tabby's stripes) and its tail up off it — stage units, over its crown —,
    // wiggled as one (フリフリ: CSS) about the rump's foot
    P.rump = '';
    if (crouch) { const R = rumpOf(lk), e = `cx="${R.cx}" cy="${f1(R.cy)}" rx="${f1(R.rx)}" ry="${f1(R.ry)}"`, sw = f1(6.4 * R.rx / 88), x = (a) => f1(R.cx + R.rx * a), y = (a) => f1(R.top + R.ry * a);
      const coat = (co.p ? `<ellipse cx="${x(0.5)}" cy="${y(0.36)}" rx="${f1(R.rx * 0.5)}" ry="${f1(R.ry * 0.56)}" fill="${co.p[0]}"/>` : '') + (co.m ? S(`M${x(-0.45)} ${y(0.08)} q${f1(-R.rx * 0.06)} ${f1(R.ry * 0.3)} 0 ${f1(R.ry * 0.6)} M${R.cx} ${y(0)} v${f1(R.ry * 0.64)} M${x(0.45)} ${y(0.08)} q${f1(R.rx * 0.06)} ${f1(R.ry * 0.3)} 0 ${f1(R.ry * 0.6)}`, co.m, sw) : '');
      P.rump = `<g class="nade-rump" style="transform-origin:${R.cx}px ${f1(R.cy + R.ry)}px">${pf ? halo([R.cx, R.cy, R.rx, R.ry], 160, 380, 18) : ''}<defs><clipPath id="u${u}"><ellipse ${e}/></clipPath></defs><ellipse ${e} fill="${fur}"/>`
        + `<g clip-path="url(#u${u})">${coat}</g><ellipse ${e} fill="none" stroke="${L}" stroke-width="2.6"/><g class="nade-tail" style="transform-origin:${f1(tl.root[0])}px ${f1(tl.root[1])}px">${tl.art}</g></g>`; }
    // the body: a loaf seen from the front (on its back: from above), its markings, a bib, the chest's white heart
    const BD = belly ? BODY.belly : BODY[lk.body || 'round'];
    let bm = '';
    if (co.m) bm += S('M70 362 q16 4 22 18 M68 386 q16 2 20 16 M84 336 q14 6 18 18 M290 362 q-16 4 -22 18 M292 386 q-16 2 -20 16 M276 336 q-14 6 -18 18', co.m, 6.4);
    if (co.chashiro) bm += `<ellipse class="nade-bpatch" cx="96" cy="326" rx="56" ry="40" transform="rotate(-24 96 326)" fill="${co.p[0]}"/><ellipse class="nade-bpatch" cx="282" cy="398" rx="58" ry="38" fill="${co.p[0]}"/>`;   // 茶白: its shoulder on our left, its flank on our right (C10)
    else if (co.crown) bm += `<ellipse class="nade-bpatch" cx="272" cy="360" rx="36" ry="30" fill="${co.p[0]}"/>`;
    else if (co.p && lk.patchEye) bm += `<ellipse class="nade-bpatch" cx="${lk.patchEye === 'R' ? 256 : 104}" cy="380" rx="34" ry="28" fill="${co.p[0]}"/>`;
    else if (co.p) { const g = `<ellipse class="nade-bpatch" cx="98" cy="382" rx="46" ry="36" fill="${co.p[0]}"/>${co.p[1] ? `<ellipse class="nade-bpatch" cx="274" cy="352" rx="38" ry="30" fill="${co.p[1]}"/>` : ''}`; bm += co.flip ? mirror(g) : g; }
    const tummy = co.dark ? shade(fur, 0.12) : w !== fur ? w : shade(fur, 0.35);
    if (belly) bm += `<ellipse cx="180" cy="362" rx="66" ry="60" fill="${tummy}"/>`;
    else if (w !== fur) bm += `<path d="M136 318 C150 300 210 300 224 318 C232 352 214 398 180 406 C146 398 128 352 136 318 Z" fill="${w}"/>`;
    P.body = `<defs><clipPath id="b${u}"><path d="${BD}"/></clipPath></defs><path d="${BD}" fill="${fur}"/><g clip-path="url(#b${u})">${bm}</g><path d="${BD}" fill="none" stroke="${L}" stroke-width="2.6" stroke-linejoin="round"/>`
      + (lk.star && !belly ? `<path d="${HEART}" transform="translate(180 342) scale(1.3)" fill="#ece6dc"/>` : '');
    // what it wears at its neck, under its chin: ちゃちゃ's red collar and gold bell, しお's sailor neckerchief, なつ's obi bow (C23)
    P.neck = '';
    if (lk.acc === 'bell') P.neck = S('M104 296 Q180 336 256 296', '#c8402f', 11) + `<g class="nade-bell"><circle cx="180" cy="326" r="11" fill="#f0c43c" stroke="#b08a1e" stroke-width="2"/>${S('M170 327 H190', '#b08a1e', 2)}<circle cx="180" cy="332" r="2.2" fill="#7a5a10"/></g>`;
    if (lk.acc === 'marine') { const tri = 'M118 292 L242 292 L180 358 Z';
      P.neck = `<defs><clipPath id="n${u}"><path d="${tri}"/></clipPath></defs><path d="${tri}" fill="#3f6fb0" stroke="#2a4f86" stroke-width="2" stroke-linejoin="round"/><g clip-path="url(#n${u})">${S('M110 314 H250 M110 329 H250 M110 344 H250', '#fff', 4.4)}</g><ellipse cx="180" cy="296" rx="13" ry="8" fill="#2f5a96"/>`; }
    if (lk.acc === 'obi') { const wing = 'M180 318 C164 296 126 296 122 316 C120 336 160 340 180 318 Z';
      P.neck = S('M112 300 Q180 328 248 300', '#2e3f6e', 13) + `<g class="nade-bow"><path d="M175 322 L162 352 L176 347 Z M185 322 L198 351 L185 346 Z" fill="#2e3f6e" stroke="#1e2a4e" stroke-width="2" stroke-linejoin="round"/>
        ${[0, 1].map((k) => { const g = `<path d="${wing}" fill="#2e3f6e" stroke="#1e2a4e" stroke-width="2" stroke-linejoin="round"/>`; return k ? mirror(g) : g; }).join('')}
        ${S('M136 312 l6 4 M146 306 l5 6 M224 312 l-6 4 M214 306 l-5 6', '#e8e4f4', 2, 'opacity=".8"')}<ellipse cx="180" cy="318" rx="10" ry="9" fill="#e0607a" stroke="#b8405a" stroke-width="1.6"/></g>`; }
    if (lk.kitten) P.neck = P.neck ? `<g transform="${KB}">${P.neck}</g>` : '';
    // the head: its ears (one notched: さくら耳; one coloured over the patch of its colour), a longhair's ruff, its shape and markings
    const HD = HEADS[lk.head || 'round'];
    P.ears = ['L', 'R'].map((side) => {
      const t = earTurnOf(st.ears, side), n = lk.notch === side, big = lk.bigEars ? 1.12 : 1, fill = (side === 'L' ? co.earL : co.earR) || fur;
      const g = `<g transform="translate(${t[1]} ${t[2]}) rotate(${t[0]} 122 168) translate(122 168) scale(${big}) translate(-122 -168)"><path${n ? ' class="nade-notch"' : ''} d="${n ? EARL_N : EARL}" fill="${fill}" stroke="${L}" stroke-width="2.4" stroke-linejoin="round"/><path d="${n ? EARLi_N : EARLi}" fill="${co.ear}"/>${lk.earTuft ? S('M114 152 l7 -16 M122 158 l9 -14', '#fff', 2.4) : ''}</g>`;
      return `<g class="nade-ear nade-ear-${side.toLowerCase()}" style="transform-origin:${side === 'L' ? 122 : 238}px 168px">${side === 'L' ? g : mirror(g)}</g>`;
    }).join('');
    let hm = '';
    if (co.crown) hm += `<path class="nade-patch" d="M112 146 C138 126 222 126 248 146 C232 166 204 178 180 178 C156 178 128 166 112 146 Z" fill="${co.p[0]}"/>${S('M180 132 V170 M154 138 Q157 152 158 166 M206 138 Q203 152 202 166', co.pm, 5)}`;   // しお: a narrow crown (C16)
    else if (co.chashiro) hm += `<path class="nade-patch" d="M62 214 C68 156 116 128 180 128 C244 128 292 156 298 214 C274 196 246 186 218 184 L180 150 L142 184 C114 186 86 196 62 214 Z" fill="${co.p[0]}"/>${S('M112 152 q6 12 6 24 M248 152 q-6 12 -6 24 M140 140 q4 10 4 20 M220 140 q-4 10 -4 20', co.pm, 5)}`;   // ちゃちゃ: a ginger cap over its ears, split by a white blaze
    else if (co.p && lk.patchEye) hm += `<ellipse class="nade-patch" cx="${lk.patchEye === 'R' ? 224 : 136}" cy="212" rx="40" ry="36" fill="${co.p[0]}"/>`;
    else if (co.p && lk.maro) { const g = `<ellipse class="nade-patch" cx="104" cy="146" rx="36" ry="24" fill="${co.p[0]}"/><ellipse class="nade-patch" cx="256" cy="146" rx="36" ry="24" fill="${co.p[1]}"/>`; hm += co.flip ? mirror(g) : g; }
    else if (co.p) { const g = `<path class="nade-patch" d="M70 214 C72 162 112 130 164 128 C170 152 162 178 140 190 C118 200 92 204 70 214 Z" fill="${co.p[0]}"/>${co.p[1] ? `<path class="nade-patch" d="M198 128 C244 132 280 156 290 196 C268 194 242 184 226 170 C212 158 202 144 198 128 Z" fill="${co.p[1]}"/>` : ''}`; hm += co.flip ? mirror(g) : g; }
    if (co.m) hm += S('M180 138 V170 M158 142 Q162 156 163 170 M202 142 Q198 156 197 170', co.m, 6.4) + S('M68 222 L96 228 M70 242 L95 243 M292 222 L264 228 M290 242 L265 243', co.m, 5.6);
    if (w !== fur) hm += `<path d="M146 262 C146 242 164 236 180 242 C196 236 214 242 214 262 C214 284 198 297 180 297 C162 297 146 284 146 262 Z" fill="${w}"/>`;
    hm += `<path d="M272 262 C256 290 220 306 180 306 C214 300 246 286 264 262 Z" fill="#3a2a20" fill-opacity=".07"/>`;
    P.skull = `${lk.head === 'fluffy' ? `<path d="${RUFF}" fill="${fur}" stroke="${L}" stroke-width="2.4" stroke-linejoin="round"/>` : ''}<defs><clipPath id="h${u}"><path d="${HD}"/></clipPath></defs><path d="${HD}" fill="${fur}"/><g clip-path="url(#h${u})">${hm}</g><path d="${HD}" fill="none" stroke="${L}" stroke-width="2.6" stroke-linejoin="round"/>`;
    // the eyes (a kitten's bigger): open, wide, half (drowsy lids), side (the cold side-glance), blink (a slow one, a sliver left), squint
    // (^ ^), shut (asleep, and chin up); lids of the face's own fur and markings; its pupils where it looks (nade-pupil: the finger)
    const K = lk.kitten ? 1.16 : 1, eyeC = (k) => (Array.isArray(co.eye) ? co.eye[k] : co.eye), [lx, ly] = st.look, e = st.chin ? 'shut' : st.eyes;
    const eye = (x, k) => { const y = 214, o = x < 180 ? -1 : 1, rx = 21 * K, ry = 24 * K;
      const lash = (px, py, dir) => (lk.lashes ? S(`M${f1(px)} ${f1(py)} l${o * 7} ${dir} M${f1(px - o * 4)} ${f1(py + 2)} l${o * 6} ${dir + 4}`, ink, 2.6) : '');
      if (e === 'squint') return S(`M${x - 16} ${y + 7} Q${x} ${y - 11} ${x + 16} ${y + 7}`, ink, 5);
      if (e === 'shut') return S(`M${x - 16} ${y - 1} Q${x} ${y + 13} ${x + 16} ${y - 1}`, ink, 4.6) + lash(x + o * 16, y - 1, 3);
      const wide = e === 'wide', pw = (wide ? 12 : 8.6) * K, ph = (wide ? 17 : 15) * K;
      let g = `<ellipse cx="${x}" cy="${y}" rx="${f1(rx)}" ry="${f1(ry)}" fill="#231e1a"/><ellipse class="nade-iris" cx="${x}" cy="${y + 1}" rx="${f1(rx - 3)}" ry="${f1(ry - 3)}" fill="${eyeC(k)}"/><ellipse cx="${x}" cy="${f1(y + 12 * K)}" rx="${f1(12 * K)}" ry="${f1(6.5 * K)}" fill="#fff" opacity=".22"/>`
        + `<g class="nade-pupil" transform="translate(${f1(lx)} ${f1(ly)})"><ellipse cx="${x}" cy="${y + 2}" rx="${f1(pw)}" ry="${f1(ph)}" fill="#1b1815"/></g>`
        + `<g class="nade-glint" transform="translate(${f1(lx * 0.5)} ${f1(ly * 0.4)})"><circle cx="${f1(x - 6 * K)}" cy="${f1(y - 8 * K)}" r="${f1((wide ? 7.4 : 6.6) * K)}" fill="#fff"/><circle cx="${f1(x + 7 * K)}" cy="${f1(y + 9 * K)}" r="${f1(3 * K)}" fill="#fff"/></g>`;
      if (e === 'half' || e === 'side' || e === 'blink') { const sd = e === 'side', bl = e === 'blink';
        // the lid's edge from the outer corner to the inner: drowsy (half) droops at the outer corner, the cold glance (side) lies flat, the
        // slow blink all but shut; the lid itself the face as it is there (its fur, a patch over it)
        const ox = x + o * (rx + 2), ix = x - o * (rx + 2), oy = bl ? y + 12 : sd ? y + 2 : y + 4, iy = bl ? y + 10 : sd ? y + 2 : y - 5, cy = bl ? y + 14 : sd ? y + 1 : y + 3, lid = `M${f1(ox)} ${oy} Q${x} ${cy} ${f1(ix)} ${iy} L${f1(ix)} ${f1(y - ry - 5)} L${f1(ox)} ${f1(y - ry - 5)} Z`;
        g += `<defs><clipPath id="l${u}${k}"><path d="${lid}"/></clipPath></defs><g clip-path="url(#l${u}${k})"><path d="${HD}" fill="${fur}"/>${hm}</g>` + S(`M${f1(ox)} ${oy} Q${x} ${cy} ${f1(ix)} ${iy}`, ink, sd ? 3.8 : 3.2) + lash(ox - o, oy, 1); }
      else g += lash(x + o * (rx - 3), y - 12 * K, -5);
      return g; };
    P.eyes = eye(140, 0) + eye(220, 1);
    // the nose and mouth: ω, a meow, a smile, a blep, a lick, a bite (its fangs), a pout, a yawn
    const W = S('M165 260 Q172.5 270 180 262 Q187.5 270 195 260', ink, 3);
    const MOUTH = { w: W, pout: S('M171 266 Q180 263 189 266', ink, 3),
      blep: `<path d="M175 265 Q175 277 180 278 Q185 277 185 265 Z" fill="#f08a96" stroke="#c8606e" stroke-width="1.4"/>${W}`,
      smile: '<path d="M163 259 Q180 292 197 259 Q180 266 163 259 Z" fill="#8a3438"/><path d="M170 273 Q180 266 190 273 Q187 284 180 285 Q173 284 170 273 Z" fill="#f08a96"/>',
      meow: '<path d="M167 261 Q180 258 193 261 Q190 282 180 284 Q170 282 167 261 Z" fill="#8a3438"/><path d="M173 276 Q180 271 187 276 Q185 283 180 283 Q175 283 173 276 Z" fill="#f08a96"/>',
      lick: `<path d="M180 264 Q177 282 189 283 Q198 282 194 268 Q187 270 180 264 Z" fill="#f08a96" stroke="#c8606e" stroke-width="1.4"/>${S('M186 271 Q188 277 191 279', '#c8606e', 1.2)}${W}`,
      bite: '<path d="M164 260 Q180 256 196 260 Q192 285 180 287 Q168 285 164 260 Z" fill="#8a3438"/><path d="M172 279 Q180 274 188 279 Q186 286 180 286 Q174 286 172 279 Z" fill="#f08a96"/><path d="M168 261 L171.6 273 L175 260.4 Z M185 260.4 L188.4 273 L192 261 Z" fill="#fffdf8"/>',
      yawn: '<path d="M160 258 Q180 251 200 258 Q200 302 180 306 Q160 302 160 258 Z" fill="#8a3438"/><path d="M167 291 Q180 281 193 291 Q191 304 180 304 Q169 304 167 291 Z" fill="#f08a96"/><path d="M164 259 L167.6 270 L171 258.2 Z M189 258.2 L192.4 270 L196 259 Z" fill="#fffdf8"/>',
      ball: `<path d="M160 259 Q180 254 200 259 Q198 292 180 296 Q162 292 160 259 Z" fill="#8a3438"/><g transform="translate(180 279) scale(1.05)">${BALL_HUNG}</g><path d="M165 260 L168.6 271 L172 259.4 Z M188 259.4 L191.4 271 L195 260 Z" fill="#fffdf8"/>` };
    P.mouth = `<path d="M171 244 Q180 240 189 244 Q186 253 180 255 Q174 253 171 244 Z" fill="${co.dark ? '#c98896' : '#ee8f98'}"/>${S('M180 255 V262', ink, 2.6)}${MOUTH[st.mouth]}`;
    P.whiskers = `<path d="M122 250 L72 240 M122 257 L70 258 M124 264 L76 275 M238 250 L288 240 M238 257 L290 258 M236 264 L284 275" stroke="${co.dark ? '#ece6dc' : '#8a7868'}" stroke-opacity="${co.dark ? 0.85 : 0.6}" stroke-width="1.8" stroke-linecap="round"/>`;
    const bo = st.blush || lk.rosy ? (co.dark ? 0.42 : 0.66) : (co.dark ? 0.16 : 0.26);
    P.blush = `<ellipse cx="111" cy="248" rx="15" ry="8.5" fill="#f49aa6" opacity="${bo}"/><ellipse cx="249" cy="248" rx="15" ry="8.5" fill="#f49aa6" opacity="${bo}"/>`;
    P.maro = lk.maro ? '<ellipse cx="138" cy="177" rx="10" ry="7" fill="#3a3230"/><ellipse cx="222" cy="177" rx="10" ry="7" fill="#3a3230"/>' : '';
    P.ahoge = lk.ahoge ? S('M176 134 C170 112 184 98 196 106 C204 112 198 124 189 118', L, 8.4) + S('M176 134 C170 112 184 98 196 106 C204 112 198 124 189 118', fur, 4.6) : '';
    P.chin = st.chin ? S('M150 288 Q180 312 210 288', L, 2.4, 'opacity=".35"') : '';   // chin up: the face raised, its jaw seen under it
    // the paws: on the ground (or, on its back, folded on its chest, its hind feet up), kneading, one turned up showing its pads (pressed:
    // squished), a swat, both clamped (grab); each in its own group (CSS: kneading; the hind feet's kicks)
    const pad = co.dark ? '#9a6474' : '#f4a3ad', pl = co.dark ? '#7a4a58' : '#d98892';
    const mitt = (x, y, a = 0, rx = 25, ry = 15) => `<g transform="translate(${x} ${y}) rotate(${a})"><ellipse rx="${rx}" ry="${ry}" fill="${w}" stroke="${L}" stroke-width="2.4"/>${S(`M-8 ${-ry + 8} v7 M6 ${-ry + 8} v7`, L, 2.2)}</g>`;
    const pads = (x, y, a = 0, r = 27, sq = 1, cls = 'nade-pads') => `<g class="${cls}" transform="translate(${x} ${y}) rotate(${a})"><circle r="${r}" fill="${w}" stroke="${L}" stroke-width="2.4"/>
      <g transform="translate(0 6) scale(${sq})"><path d="M-12 0 C-12 -10 12 -10 12 0 C12 10 5 16 0 16 C-5 16 -12 10 -12 0 Z" fill="${pad}" stroke="${pl}" stroke-width="1.3"/></g>
      ${[[-17, -11], [-6.6, -20], [6.6, -20], [17, -11]].map(([dx, dy]) => `<ellipse cx="${dx}" cy="${dy}" rx="5.4" ry="6.4" fill="${pad}" stroke="${pl}" stroke-width="1.2"/>`).join('')}</g>`;
    const leg = (d, wd = 34) => S(d, L, wd) + S(d, fur, wd - 4.8);
    const paw = (inner, cls = '') => `<g class="nade-paw${cls}">${inner}</g>`;
    const PW = pawsOf(lk, st.pose, st.paws), sq = st.press ? 0.86 : 1;
    const one = (e, cls) => paw((e.leg ? leg(e.leg, PW.lw) : '') + (e.stripes && co.m ? S(e.stripes, co.m, 4.6) : '') + (e.pads ? pads(...e.pads, e.sole ? 1 : sq, e.sole ? 'nade-sole' : undefined) : mitt(...e.mitt)), cls);
    P.paws = PW.front.map((e) => one(e)).join('') + PW.hind.map((e) => one(e, ' nade-hind')).join('');
    if (st.paws === 'knead' && PW.knead.length) { const [x1, y1, x2, y2] = PW.knead; P.paws += S(`M${x1} ${y1} q-6 -6 -3 -14 M${x2} ${y2} q6 -6 3 -14`, ink, 2.4, 'opacity=".35"'); }
    P.purr = S('M50 352 q-7 12 0 24 M40 346 q-10 18 0 36 M310 352 q7 12 0 24 M320 346 q10 18 0 36', '#fff', 3.4);
    return { P, st, lk, co, u };
  }
  // ---- the goods it is with, drawn (grown cat's units: a kitten's put about its feet by KB): the box in two — behind the cat (its shadow,
  // its back flap, its side flaps folded out, the dark inside) and in front of it (its face: tape over the rim, a paw stamped on it), stuck:
  // its sides bowed out — and the 座布団 (its side, its plump top, a tassel at each corner, a stitch at its middle) ----
  function boxArt(kind) {
    const { x0, x1, rim, bx0, bx1, back } = BOXES[kind], L = '#8a5e36', bow = kind === 'stuck' ? 9 : 0, mid = (rim + 436) / 2, line = `stroke="${L}" stroke-width="2.4" stroke-linejoin="round"`;
    const flap = (a, b, c, d) => `<path d="M${a} L${b} L${c} L${d} Z" fill="#d6a468" ${line}/>`;
    const behind = `<ellipse cx="180" cy="436" rx="${(x1 - x0) / 2 + 16}" ry="4" fill="#4a3a2a" opacity=".18"/><path d="M${bx0} ${back} L${bx0 - 6} ${back - 34} L${bx1 + 6} ${back - 34} L${bx1} ${back} Z" fill="#dcae72" ${line}/>`
      + flap(`${x0} ${rim}`, `${bx0} ${back}`, `${bx0 - 34} ${back - 12}`, `${x0 - 32} ${rim - 4}`) + flap(`${x1} ${rim}`, `${bx1} ${back}`, `${bx1 + 34} ${back - 12}`, `${x1 + 32} ${rim - 4}`)
      + `<path d="M${bx0} ${back} H${bx1} L${x1} ${rim} H${x0} Z" fill="#6e4a2a"/>`;
    const face = bow ? `M${x0} ${rim} Q${x0 - bow * 2} ${mid} ${x0 + 3} 436 H${x1 - 3} Q${x1 + bow * 2} ${mid} ${x1} ${rim} Z` : `M${x0} ${rim} H${x1} V436 H${x0} Z`, px = x0 + 40, py = rim + (436 - rim) * 0.62;
    const front = `<path d="${face}" fill="#c8955a" stroke="${L}" stroke-width="2.6" stroke-linejoin="round"/><rect x="171" y="${rim}" width="18" height="${Math.round((436 - rim) * 0.34)}" fill="#ead8b0"/>${S(`M${x0 + 4} ${rim + 3} H${x1 - 4}`, '#e0b47a', 2.4)}`
      + `<g fill="#8a5e36" fill-opacity=".5"><ellipse cx="${px}" cy="${py}" rx="9" ry="7.4"/>${[[-10, -9], [-4, -15], [4, -15], [10, -9]].map(([dx, dy]) => `<circle cx="${px + dx}" cy="${py + dy}" r="3.4"/>`).join('')}</g>`
      + (bow ? S(`M${x0 + 10} ${rim + 14} q8 4 4 12 M${x1 - 10} ${rim + 14} q-8 4 -4 12`, L, 2, 'opacity=".5"') : '');
    return { behind: `<g class="nade-box">${behind}</g>`, front: `<g class="nade-box">${front}</g>` };
  }
  const CUSHION = (() => { const L = '#323c6c', gold = '#e6c23a', line = `stroke="${L}" stroke-width="2.4" stroke-linejoin="round"`;
    return `<g class="nade-cushion"><ellipse cx="180" cy="436" rx="166" ry="4" fill="#4a3a2a" opacity=".18"/><path d="M20 412 Q22 438 50 438 H310 Q338 438 340 412 Z" fill="#46548a" ${line}/>`
      + `<path d="M20 412 Q22 393 56 392 H304 Q338 393 340 412 Q338 429 304 431 H56 Q22 429 20 412 Z" fill="#5a6aa8" ${line}/>${S('M54 400 Q120 396 196 397', '#fff', 2.6, 'opacity=".3"')}`
      + [[20, 412, -1], [340, 412, 1]].map(([x, y, o]) => `${S(`M${x} ${y} l${o * 8} 9 M${x} ${y} l${o * 2} 12`, gold, 2.6)}<circle cx="${x}" cy="${y}" r="4.6" fill="${gold}" stroke="#a8861e" stroke-width="1.2"/>`).join('')
      + S('M174 406 l12 8 M186 406 l-12 8', gold, 2.2) + '</g>'; })();
  const SWEAT = '<path d="M270 132 q10 14 0 22 q-10 -8 0 -22 Z M294 160 q7 10 0 16 q-7 -6 0 -16 Z" fill="#a8d4ee" stroke="#5a9ac0" stroke-width="1.6"/>';   // stuck: a drop or two by its head
  // a good as drawn on the stage by itself (NADE_GOODS: the box set down beside the cat, the cushion in front of it): a grown cat's size,
  // else this kitten's (id); the ball about 0 0, one size for all
  function prop(name, id) {
    if (name === 'ball') return BALL;
    const s = name === 'hako' ? (({ behind, front }) => behind + front)(boxArt('box')) : name === 'zabuton' ? CUSHION : '';
    return s && id && LOOKS[id] && LOOKS[id].lk.kitten ? `<g transform="${KB}">${s}</g>` : s;
  }
  // the box drawn by itself (prop('hako'): a grown cat's, about its foot 180 437) placed as the box is in a cat's pose in it — [x, y, sx, sy]
  // for translate(x y) scale(sx sy) translate(-180 -437): a grown cat's as drawn, a kitten's smaller about its feet (KB), one too small
  // for the cat (stuck) its front's width and height (NADE_GOODS slides the box set down to it as the cat hops in: no jump in its size)
  function boxAt(id, pose) {
    const B = BOXES.box, S = pose === 'stuck' ? BOXES.stuck : B, kit = Boolean(LOOKS[id] && LOOKS[id].lk.kitten), k = kit ? 0.7 : 1;
    return [180, kit ? 428 + 0.7 * (437 - 428) : 437, k * (S.x1 - S.x0) / (B.x1 - B.x0), k * (436 - S.rim) / (436 - B.rim)];
  }
  // a tuft of its fur off the brush (ふわふわ), about 0 0: its coat's colours by turns (i) — its fur, a patch's, its stripes'; a black coat's
  // with a sheen and a light rim, to be seen on it
  function tuft(id, i = 0) {
    const co = (LOOKS[id] || LOOKS.shiro).co, cs = [co.dark ? shade(co.c, 0.22) : co.c].concat(co.p || [], co.m ? [co.m] : []), line = co.dark ? '#d6d0e0' : lineOf(co);
    return `<path d="M-12 4.5 Q-15 -6 -6 -9 Q-1.5 -16.5 6 -10.5 Q15 -10.5 13.5 0 Q18 7.5 7.5 9 Q1.5 13.5 -4.5 9 Q-12 12 -12 4.5 Z" fill="${cs[i % cs.length]}" stroke="${line}" stroke-width="1.6" stroke-linejoin="round"/>${S('M-4.5 0 q4.5 -4.5 9 -1.5', line, 1.3, 'opacity=".55"')}`;
  }
  // the whole cat: its parts in their groups (the card redraws one alone, CSS moves them) — nade-fig (the purr's shake), nade-body (its
  // breath), nade-tail (its sway), nade-head (its turn: the transform tilt() gives) with nade-ears, nade-eyes, nade-mouth, nade-blush and
  // nade-whiskers in it, nade-paws (kneading), nade-purr (shown while it purrs)
  // With a good (2026-12-03): in its box, the box behind it, its shoulders in the open top, the box's face over the rest of it and its head
  // and paws over the rim (no tail); down in it, its head cut at the rim and behind the face; stuck in one too small, all of it there and the
  // box's face over its middle, its sides bulging past it, a drop or two of sweat; on the 座布団, the cushion under it and all of it lifted.
  // ゆず's towel stays where it lies in its loaf, on the ground under the good (the review: not stacked on the cushion). Crouched (the
  // teaser): its rump and its tail behind it all, its body squat, its head and what it wears at its neck down. Its fur puffed: a ring of
  // tufts behind its body (not in a box) and one behind its head (in the head's group: it turns with it)
  function cat(id, state = {}, uid) {
    if (!LOOKS[id]) return '';
    const { P, st, lk, u } = build(id, state, uid), kb = (s) => (lk.kitten && s ? `<g transform="${KB}">${s}</g>` : s);
    const face = `<g class="nade-blush">${P.blush}</g>${P.maro}<g class="nade-eyes">${P.eyes}</g><g class="nade-mouth">${P.mouth}</g><g class="nade-whiskers">${P.whiskers}</g>`;
    const root = `style="transform-origin:${P.root[0]}px ${P.root[1]}px"`, body = `<g class="nade-body">${P.body}</g>`;
    const head = `<g class="nade-head" transform="${headT(lk, st)}">${P.puffH}<g class="nade-ears">${P.ears}</g>${P.skull}${st.chin ? `<g transform="translate(0 -12)">${face}</g>${P.chin}` : face}${P.ahoge}</g>`;
    const paws = kb(`<g class="nade-paws">${P.paws}</g>`), purr = `<g class="nade-purr">${P.purr}</g>`, p = st.pose;
    if (p === 'crouch') { const d = sinkOf(lk, st);   // its rump behind it all; its body squat; what it wears at its neck down with its head
      return `<g class="nade-fig">${P.shadow}${kb(P.towel)}${P.rump}${kb(`<g transform="${SQUAT}">${P.puffB}${body}</g>`)}${d && P.neck ? `<g transform="translate(0 ${f1(d)})">${P.neck}</g>` : P.neck}${head}${paws}${purr}</g>`; }
    if (p === 'boxhide' || BOXES[p]) {
      const B = boxArt(p === 'stuck' ? 'stuck' : 'box'), { x0, x1, rim, bx0, bx1, back } = BOXES.box, under = kb(P.towel);
      if (p === 'boxhide') return `<g class="nade-fig"><defs><clipPath id="r${u}"><rect width="360" height="${f1(rimOf(lk))}"/></clipPath></defs>${under}${kb(B.behind)}<g clip-path="url(#r${u})">${head}</g>${kb(B.front)}${purr}</g>`;
      if (p === 'stuck') return `<g class="nade-fig">${under}${kb(B.behind + body)}${P.neck}${kb(B.front)}${head}${paws}${SWEAT}${purr}</g>`;
      return `<g class="nade-fig">${under}${kb(`${B.behind}<defs><clipPath id="o${u}"><path d="M${x0} ${rim} L${bx0} ${back} H${bx1} L${x1} ${rim} Z"/></clipPath></defs><g clip-path="url(#o${u})">${body}</g>`)}${P.neck}${kb(B.front)}${head}${paws}${purr}</g>`;
    }
    const lift = liftOf(lk, p), on = p === 'zabuton', all = `${P.shadow}${on ? '' : kb(P.towel)}${kb(`<g class="nade-tail nade-tail-b" ${root}>${P.tailB}</g>${P.puffB}${body}<g class="nade-tail nade-tail-f" ${root}>${P.tailF}</g>`)}${P.neck}
      ${head}
      ${paws}${purr}`;
    return `<g class="nade-fig">${on ? kb(P.towel) + kb(CUSHION) : ''}${lift ? `<g transform="translate(0 ${f1(lift)})">${all}</g>` : all}</g>`;
  }
  // one part drawn anew (what goes inside its group): ears, eyes, mouth, blush, paws, tail-b / tail-f (its two places: behind the body, round
  // its front)
  function part(id, state, name, uid) {
    if (!LOOKS[id]) return '';
    const { P } = build(id, state, uid);
    return { ears: P.ears, eyes: P.eyes, mouth: P.mouth, blush: P.blush, paws: P.paws, 'tail-b': P.tailB, 'tail-f': P.tailF }[name] || '';
  }
  // its pupils where it looks ([dx, dy], ±5), on a drawing already up (its eyes followed without drawing them anew)
  function look(root, [lx, ly]) {
    const x = clamp(lx, -5, 5), y = clamp(ly, -5, 5);
    root.querySelectorAll('.nade-pupil').forEach((g) => g.setAttribute('transform', `translate(${f1(x)} ${f1(y)})`));
    root.querySelectorAll('.nade-glint').forEach((g) => g.setAttribute('transform', `translate(${f1(x * 0.5)} ${f1(y * 0.4)})`));
  }

  // ======== where things are on the stage as drawn now (stage units) ========
  const turn = ([x, y, rx, ry, a, ...m], deg, [cx, cy] = [180, 304]) => { const r = deg * Math.PI / 180, dx = x - cx, dy = y - cy; return [cx + dx * Math.cos(r) - dy * Math.sin(r), cy + dx * Math.sin(r) + dy * Math.cos(r), rx, ry, a + deg, ...m]; };
  const small = ([x, y, rx, ry, a, ...m], k, [ax, ay], [bx, by] = [ax, ay]) => [ax + k * (x - bx), ay + k * (y - by), rx * k, ry * k, a, ...m];
  const r1 = ([x, y, rx, ry, a, ...m]) => [x, y, rx, ry, a].map((v) => Math.round(v * 10) / 10).concat(m);
  // a tail's way as points along it (its path's ends and between), each a circle as wide as the tail
  function along(d, wd) {
    const n = d.match(/-?\d+(?:\.\d+)?|[A-Za-z]/g), out = []; let i = 0, at = [0, 0], cmd = '';
    const num = () => Number(n[i++]);
    while (i < n.length) {
      if (/[A-Za-z]/.test(n[i])) cmd = n[i++];
      if (cmd === 'M') { at = [num(), num()]; out.push(at); }
      else if (cmd === 'L') { const p = [num(), num()]; out.push([(at[0] + p[0]) / 2, (at[1] + p[1]) / 2], p); at = p; }
      else if (cmd === 'C') { const c1 = [num(), num()], c2 = [num(), num()], p = [num(), num()];
        for (const t of [0.25, 0.5, 0.75, 1]) { const q = 1 - t; out.push([0, 1].map((j) => q * q * q * at[j] + 3 * q * q * t * c1[j] + 3 * q * t * t * c2[j] + t * t * t * p[j])); }
        at = p; }
      else i++;
    }
    return out.map(([x, y]) => [x, y, wd / 2 + 6, wd / 2 + 6, 0]);
  }
  // each part a finger can touch, as ellipses [x, y, rx, ry, turn(, side as seen: 'L' | 'R')]: the head's parts (the crown, the ears,
  // the cheeks, the chin, the nose) leant half as much as the head is drawn (spec §1.4) — chin up, the chin raised and the jaw seen under
  // it; the body's: the chest (its bib), the back (over the shoulders and down its sides, inside its outline: BACK), the front paws' tops,
  // the pads (one turned up), the belly (on its back), the tail as it is held
  // (2026-12-03: all of it lifted onto the 座布団; in a box only its head's parts, down in one as it peeks its crown and ears, none while
  // it is down out of sight; crouched, its head's parts down, its chest and back squat, its tail up off its rump)
  function zones(id, state = {}) {
    if (!LOOKS[id]) return {};
    const { lk } = LOOKS[id], st = resolve(id, state), belly = st.pose === 'belly', kit = Boolean(lk.kitten), lift = liftOf(lk, st.pose), sink = sinkOf(lk, st);
    const dy = (z, d) => (d ? [z[0], Math.round((z[1] + d) * 10) / 10, ...z.slice(2)] : z);
    const H = (z) => { const q = turn(z, turnOf(lk, st) / 2); return dy(r1(kit ? small(q, 0.86, [180, 352], [180, 308]) : q), lift + sink); };
    const B = (z) => dy(r1(kit ? small(z, 0.7, [180, 428]) : z), lift);
    const ear = (side) => { const t = earTurnOf(st.ears, side), z = turn([112, 140, 22, 36, -16], t[0], [122, 168]);
      const q = [z[0] + t[1], z[1] + t[2], z[2] * (lk.bigEars ? 1.12 : 1), z[3] * (lk.bigEars ? 1.12 : 1), z[4]]; return side === 'L' ? [...q, 'L'] : [360 - q[0], q[1], q[2], q[3], -q[4], 'R']; };
    const up = st.chin ? -12 : 0, Z = {
      head: [H([180, 158, 64, 30, 0])], ear: [H(ear('L')), H(ear('R'))],
      cheek: [H([96, 250 + up, 30, 28, 0, 'L']), H([264, 250 + up, 30, 28, 0, 'R'])], chin: [H(st.chin ? [180, 288, 32, 20, 0] : [180, 292, 30, 15, 0])], nose: [H([180, 249 + up, 15, 11, 0])]
    };
    if (st.pose === 'boxhide') return st.peek ? { head: Z.head, ear: Z.ear } : {};
    if (BOXES[st.pose]) return Z;
    const SQ = st.pose === 'crouch' ? squat : (z) => z;   // crouched: its body squat (its chest and back with it)
    if (!belly) Z.chest = [B(SQ([180, 358, 34, 42, 0]))]; else Z.belly = [B([180, 362, 62, 54, 0])];
    const [bx, by, brx, bry, ba] = BACK[belly ? 'belly' : lk.body || 'round'];
    Z.back = [B(SQ([bx, by, brx, bry, ba, 'L'])), B(SQ([360 - bx, by, brx, bry, -ba, 'R']))];
    const PW = pawsOf(lk, st.pose, st.paws), at = (e, xy) => { const [x, y] = e.hit || xy; return [x, y, x < 180 ? 'L' : 'R']; };
    Z.paw = PW.front.filter((e) => e.mitt).map((e) => { const [x, y, s] = at(e, e.mitt); return B([x, y, PW.paw[0], PW.paw[1], 0, s]); });
    Z.pads = PW.front.filter((e) => e.pads).map((e) => { const [x, y, s] = at(e, e.pads); return B([x, y, PW.pad, PW.pad, 0, s]); });
    const tl = tailOf(lk, st), TB = tl.stage ? r1 : B;   // crouched: its tail up off its rump, in stage units
    Z.tail = tl.bob ? [TB([tl.bob[0] + 4, tl.bob[1], 22, 22, 0])] : along(tl.d, tl.w).map(TB);
    return Z;
  }
  // within reach of its paws (a finger held still by a kitten, the teaser's feathers): 80 units of a front paw at rest, as it is drawn now
  const reach = (id, state, [x, y]) => (zones(id, Object.assign({}, state, { paws: 'rest' })).paw || []).some(([px, py]) => Math.hypot(x - px, y - py) <= 80);
  const ORDER = ['pads', 'nose', 'ear', 'chin', 'cheek', 'head', 'paw', 'tail', 'chest', 'belly', 'back'];   // the first whose shape holds a point: the small ones first
  // a box as drawn on the head (its whole turn, a kitten's head): [x0, y0, x1, y1] — the face's (face), the head's middle and its size
  // [x, y, r] (head); where clamped paws hold what they grab [x, y] (grab)
  function corners(id, state, box) {
    const { lk } = LOOKS[id], st = resolve(id, state), [x0, y0, x1, y1] = box, d = liftOf(lk, st.pose) + sinkOf(lk, st), pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => { const q = turn([x, y, 0, 0, 0], turnOf(lk, st)); return lk.kitten ? small(q, 0.86, [180, 352], [180, 308]) : q; });
    return [Math.min(...pts.map((p) => p[0])), Math.min(...pts.map((p) => p[1])) + d, Math.max(...pts.map((p) => p[0])), Math.max(...pts.map((p) => p[1])) + d].map((v) => Math.round(v * 10) / 10);
  }
  function face(id, state = {}) {   // chin up: its face drawn 12 higher, and so its box
    if (!LOOKS[id]) return null; const [x0, y0, x1, y1] = FACE[LOOKS[id].lk.head || 'round'];
    return corners(id, state, [x0, resolve(id, state).chin ? y0 - 12 : y0, x1, y1]);
  }
  // the head as drawn, all of it (Task 4's review, R14: pops keep off it), in boxes [x0, y0, x1, y1] after the head's whole turn (a kitten's
  // smaller about its feet): its outline's dome over the face (as wide as it is at the face's top), the rest of it cheek to cheek (jaw), its
  // face's, each ear's in its state (its outline's points and handles: the curve inside them), a longhair's ruff, an アホ毛
  const DOME = { round: [81, 128, 279, 180], jowl: [82, 132, 278, 180], slim: [89, 130, 271, 180] }, JAW = { round: [63, 180, 297, 308], jowl: [57, 180, 303, 314], slim: [72, 180, 288, 308] };
  DOME.fluffy = DOME.round; JAW.fluffy = JAW.round;
  const EAR_PTS = [[86, 190], [80, 152], [86, 116], [102, 98], [116, 102], [144, 122], [156, 142]], RUFF_BOX = [52, 158, 308, 342], AHOGE = [166, 94, 208, 138];
  function headBoxes(id, state = {}) {
    if (!LOOKS[id]) return [];
    const { lk } = LOOKS[id], st = resolve(id, state), T = turnOf(lk, st), d = liftOf(lk, st.pose) + sinkOf(lk, st);
    const place = (pts) => { const q = pts.map(([x, y]) => { const r = turn([x, y, 0, 0, 0], T); return lk.kitten ? small(r, 0.86, [180, 352], [180, 308]) : r; });
      return [Math.min(...q.map((p) => p[0])), Math.min(...q.map((p) => p[1])) + d, Math.max(...q.map((p) => p[0])), Math.max(...q.map((p) => p[1])) + d].map((v) => Math.round(v * 10) / 10); };
    const box = ([x0, y0, x1, y1]) => place([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]);
    const ear = (side) => { const [a, dx, dy] = earTurnOf(st.ears, side), big = lk.bigEars ? 1.12 : 1, r = a * Math.PI / 180;
      return place(EAR_PTS.map(([x, y]) => { const u = (x - 122) * big, v = (y - 168) * big, ex = 122 + u * Math.cos(r) - v * Math.sin(r) + dx, ey = 168 + u * Math.sin(r) + v * Math.cos(r) + dy; return side === 'L' ? [ex, ey] : [360 - ex, ey]; })); };
    const hd = lk.head || 'round';
    return [box(DOME[hd]), box(JAW[hd]), face(id, state), ear('L'), ear('R')].concat(hd === 'fluffy' ? [box(RUFF_BOX)] : [], lk.ahoge ? [box(AHOGE)] : []);
  }
  function head(id, state = {}) { if (!LOOKS[id]) return null; const [x0, y0, x1, y1] = corners(id, state, [100, 136, 260, 296]); return [(x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 2 * 1.4]; }
  function grab(id, state = {}) { if (!LOOKS[id]) return null; const { lk } = LOOKS[id], st = resolve(id, state), [x, y] = GRAB[st.pose] || GRAB.loaf, d = liftOf(lk, st.pose); return lk.kitten ? [180 + 0.7 * (x - 180), 428 + 0.7 * (y - 428) + d] : [x, y + d]; }
  const tilt = (id, state = {}) => (LOOKS[id] ? headT(LOOKS[id].lk, resolve(id, state)) : '');

  // ======== where it is: the place behind it (0 to its ledge, E) and what it sits on (E–440), by day or by night (body --day; night:
  // true or false holds it so) — its things at the sides and up top, where the cat in the middle leaves them in sight ========
  const E = 226, INK = '#2b1c12';
  const dn = (a, b) => `style="fill:color-mix(in srgb,${a} calc(var(--day)*100%),${b})"`, dns = (a, b) => `style="stroke:color-mix(in srgb,${a} calc(var(--day)*100%),${b})"`;
  const NIGHT = 'style="opacity:calc(1 - var(--day))"', DAY = 'style="opacity:var(--day)"';
  const stars = `<g fill="#fff" ${NIGHT}>${[[24, 26], [62, 12], [300, 22], [338, 58], [262, 10], [14, 82], [348, 104], [44, 56]].map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${i % 3 ? 1.2 : 1.8}"/>`).join('')}</g>`;
  // 猫島 and the harbour: the sky and the sea, the far shore on the horizon (from the island: みなと and its lighthouse; from the harbour:
  // the island's green hill), gulls by day, the moon on the sea by night; the quay's old concrete, its edge, its joints, a weed
  const sea = (far) => `<rect width="360" height="${E}" ${dn('#bfe0f4', '#1b2050')}/>${stars}<rect y="128" width="360" height="${E - 128}" ${dn('#62a8d2', '#141a44')}/>
    ${far}<path d="M0 128 H360" ${dns('#9acbe3', '#232a5c')} stroke-width="2.4"/><path d="M14 158 h30 M300 150 h36 M26 196 h24 M306 192 h28 M40 218 h18" stroke="#fff" stroke-opacity=".42" stroke-width="2.4" stroke-linecap="round"/>
    <g ${DAY}><path d="M24 62 q8 -9 16 0 q8 -9 16 0 M290 40 q6 -7 12 0 q6 -7 12 0" fill="none" stroke="#f6f6f2" stroke-width="2.6" stroke-linecap="round"/></g>
    <g ${NIGHT}><circle cx="318" cy="52" r="14" fill="#fff6d8"/><path d="M298 146 h40 M304 166 h28 M310 186 h18" stroke="#fff6d8" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/></g>`;
  const quay = `<path d="M0 ${E} H360 V440 H0 Z" ${dn('#cec7b9', '#3a3c5c')}/><path d="M0 ${E + 3} H360" ${dns('#a39d90', '#2a2c4a')} stroke-width="6"/><path d="M0 ${E + 10} H360" stroke="#fff" stroke-opacity=".18" stroke-width="2"/>
    <path d="M114 ${E + 8} L96 440 M272 ${E + 8} L290 440" stroke="${INK}" stroke-opacity=".12" stroke-width="2"/><path d="M24 300 l14 10 l-4 12 l10 9" fill="none" stroke="${INK}" stroke-opacity=".12" stroke-width="1.6"/>
    <path d="M334 ${E + 6} q2 -12 5 -2 M340 ${E + 6} q3 -10 6 0 M346 ${E + 6} q1 -8 4 0" fill="none" ${dns('#7f9d6c', '#2c3c48')} stroke-width="2.4" stroke-linecap="round"/>`;
  const boards = (top, edge, lines, ys) => `<path d="M0 ${E} H360 V440 H0 Z" ${dn(...top)}/><path d="M0 ${E + 3} H360" ${dns(...edge)} stroke-width="6"/><path d="M0 ${E + 12} H360" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><path d="${ys.map((y) => `M0 ${y} H360`).join(' ')}" ${dns(...lines)} stroke-width="2.4"/>`;
  const BG = {
    nekojima: { back: () => sea(`<path d="M0 128 V120 L16 117 V112 H36 V120 L56 116 H74 V124 L90 122 V128 Z" ${dn('#a8b8c4', '#272c58')}/><path d="M22 116 L24 92 H30 L32 116 Z" ${dn('#f4f1ea', '#3a3e66')}/><path d="M23 100 H31 M23 108 H31" stroke="#d0453c" stroke-width="2.6"/><circle cx="27" cy="90" r="6" fill="#fff3b0" ${NIGHT}/>`), front: quay },
    harbor: { back: () => sea(`<path d="M262 128 C280 112 306 104 330 106 C346 108 356 116 362 128 Z" ${dn('#8fb08a', '#1d2a40')}/><path d="M296 110 l4 -9 l4 9 M318 106 l5 -11 l5 11" ${dn('#5f8a5c', '#162236')}/>`), front: quay },
    // 月の湯: its wooden front, lattice windows (lit by night) either side, the tiled wainscot; the wooden bench the cat sleeps on
    sento: { back: () => `<rect width="360" height="${E}" ${dn('#7a5236', '#3a2a34')}/><path d="${Array.from({ length: 10 }, (_, i) => `M0 ${12 + i * 14} H360`).join(' ')}" stroke="${INK}" stroke-opacity=".16" stroke-width="2"/>
        ${[8, 290].map((x) => `<rect x="${x - 6}" y="24" width="74" height="96" ${dn('#5a3b28', '#2a2030')}/><rect x="${x}" y="30" width="62" height="84" ${dn('#cfe6ec', '#ffd98a')}/><path d="${Array.from({ length: 6 }, (_, k) => `M${x + 5 + k * 10.4} 30 v84`).join(' ')} M${x} 58 h62 M${x} 86 h62" ${dns('#6e4a2c', '#3a2c40')} stroke-width="3"/>`).join('')}
        <rect y="138" width="360" height="${E - 138}" ${dn('#e8f0f2', '#4a5070')}/><path d="${[0, 1, 2, 3].map((i) => `M0 ${138 + i * 22} H360`).join(' ')} ${Array.from({ length: 16 }, (_, i) => `M${i * 24} 138 V${E}`).join(' ')}" ${dns('#b8cdd4', '#3a405e')} stroke-width="1.6"/>`,
      front: boards(['#d8b07a', '#5a4a46'], ['#b88a54', '#3a2e34'], ['#c09060', '#463a3e'], [270, 318, 368, 418]) },
    // 公民館: its plastered front, a window (warm by night), and the notice board's edge on the right — the さがしています poster of this very
    // cat on it (C24: its face 茶白, its collar and bell, as the scene's); the boards of its veranda
    kominkan: { back: () => `<rect width="360" height="${E}" ${dn('#efe6d2', '#3c3a56')}/><rect y="196" width="360" height="${E - 196}" ${dn('#d9cdb4', '#33324e')}/>
        <rect x="6" y="30" width="58" height="84" ${dn('#8a6a48', '#3a2c40')}/><rect x="12" y="36" width="46" height="72" ${dn('#cfe2ea', '#ffd98a')}/><path d="M35 36 v72 M12 72 h46" ${dns('#8a6a48', '#3a2c40')} stroke-width="3"/>
        <rect x="282" y="20" width="84" height="160" ${dn('#8a6a48', '#3a2c40')}/><rect x="290" y="28" width="76" height="144" ${dn('#d9b98c', '#463a4e')}/>${Array.from({ length: 14 }, (_, i) => `<circle cx="${294 + (i * 37) % 64}" cy="${32 + (i * 53) % 136}" r="1.2" fill="#8a6a48" fill-opacity=".45"/>`).join('')}
        <g transform="rotate(3 326 92)"><rect x="296" y="40" width="58" height="96" fill="#fffdf6"/><text x="325" y="58" text-anchor="middle" font-size="10.4" font-weight="800" fill="#c8453a" font-family="'Hiragino Maru Gothic ProN', 'Zen Maru Gothic', sans-serif">さがして</text><text x="325" y="71" text-anchor="middle" font-size="10.4" font-weight="800" fill="#c8453a" font-family="'Hiragino Maru Gothic ProN', 'Zen Maru Gothic', sans-serif">います</text>
          <path d="M313 106 l4 -10 l4 6 h8 l4 -6 l4 10 q0 10 -12 10 q-12 0 -12 -10 Z" fill="#fbf8f2" stroke="#c8a27a" stroke-width="1"/><path d="M313 106 l4 -10 l4 6 h8 l4 -6 l4 10 q-5 -2.6 -8.4 -2 l-3.6 3.6 l-3.6 -3.6 q-3.2 -.6 -8.4 2 Z" fill="#e6a65a"/>
          <circle cx="320" cy="107" r="1.6" fill="#2a2730"/><circle cx="330" cy="107" r="1.6" fill="#2a2730"/><path d="M316.4 112.6 q8.6 3 17.2 0" fill="none" stroke="#c8402f" stroke-width="2"/><circle cx="325" cy="114.4" r="1.8" fill="#f0c43c"/><text x="325" y="131" text-anchor="middle" font-size="10" font-weight="700" fill="#3b2a1c" font-family="sans-serif">ねこ</text></g>`,
      front: boards(['#b98a5a', '#4a3a40'], ['#8e6440', '#2c2230'], ['#9a7046', '#3a2e38'], [268, 314, 364, 414]) },
    // ゆかた屋: its wooden lattice front (warm by night), its sign up on the left, the indigo noren's edge on the right; the stone step the
    // cat sleeps on
    yudori: { back: () => `<rect width="360" height="${E}" ${dn('#6e5236', '#2a2234')}/><rect y="20" width="360" height="176" ${dn('#ead9b8', '#ffd98a')}/><path d="${Array.from({ length: 30 }, (_, i) => `M${6 + i * 12} 20 v176`).join(' ')}" ${dns('#5a3e2a', '#3a2c30')} stroke-width="4"/>
        <rect y="0" width="360" height="20" ${dn('#4f5868', '#1c1e38')}/><rect y="196" width="360" height="${E - 196}" ${dn('#8a6a48', '#2a2234')}/>
        <rect x="12" y="30" width="40" height="128" rx="3" ${dn('#3e2c22', '#1c1626')}/><text font-size="26" font-weight="700" text-anchor="middle" fill="#f4efe4" font-family="'Hiragino Mincho ProN', 'Noto Serif JP', serif"><tspan x="32" y="64">ゆ</tspan><tspan x="32" y="96">か</tspan><tspan x="32" y="128">た</tspan></text>
        <path d="M290 20 h70 v94 h-70 Z" fill="#26407a"/><path d="M314 20 v94 M338 20 v94" stroke="#1c2e5a" stroke-width="2"/><circle cx="326" cy="60" r="12" fill="none" stroke="#f4efe4" stroke-width="3"/>`,
      front: `<path d="M0 ${E} H360 V440 H0 Z" ${dn('#b4ad9f', '#3a3a56')}/><path d="M0 ${E + 3} H360" ${dns('#8f887a', '#2a2a44')} stroke-width="6"/><path d="M0 ${E + 12} H360" stroke="#fff" stroke-opacity=".2" stroke-width="2"/><path d="M64 ${E + 8} L52 440 M200 ${E + 8} L204 440 M318 ${E + 8} L332 440 M0 330 H360" stroke="${INK}" stroke-opacity=".12" stroke-width="2.4"/>` },
    // the yard (2026-12-03, an adopted cat's, spec §6.3): the cottage's clapboard wall — a window with its shutters and its box of flowers on
    // the left (lit by night), the door's frame and its lamp (lit by night) on the right, the stone footing — and the lawn before it, its tufts
    // and a few flowers in it
    yard: { back: () => `<rect width="360" height="${E}" ${dn('#f1e3c6', '#34304e')}/><path d="${Array.from({ length: 14 }, (_, i) => `M0 ${14 + i * 14} H360`).join(' ')}" ${dns('#dccaa6', '#2a2746')} stroke-width="2"/>
        <rect x="0" y="34" width="10" height="92" ${dn('#5f8a7a', '#26304a')}/><rect x="94" y="34" width="10" height="92" ${dn('#5f8a7a', '#26304a')}/><rect x="12" y="32" width="80" height="96" rx="4" ${dn('#fbf6ec', '#46426a')}/>
        <rect x="18" y="38" width="68" height="84" rx="3" ${dn('#cfe9f8', '#ffd98a')}/><path d="M52 38 v84 M18 80 h68" ${dns('#fbf6ec', '#46426a')} stroke-width="4"/><path d="M26 46 l12 14" stroke="#fff" stroke-opacity=".5" stroke-width="3" stroke-linecap="round" ${DAY}/>
        <rect x="10" y="130" width="84" height="14" rx="3" ${dn('#8a5a3a', '#3a2c40')}/>${[[18, '#e86f5e'], [30, '#f2c94c'], [42, '#e58fa8'], [54, '#ffffff'], [66, '#e86f5e'], [78, '#f2c94c'], [88, '#e58fa8']].map(([x, c], i) => `<circle cx="${x + 2}" cy="${129 - (i % 2) * 2}" r="5" ${dn('#5f9a4a', '#22354a')}/><circle cx="${x}" cy="${126 - (i % 2) * 3}" r="3.6" ${dn(c, '#5a4a6a')}/>`).join('')}
        <rect x="288" y="8" width="72" height="${E - 22}" ${dn('#fbf6ec', '#46426a')}/><rect x="300" y="20" width="60" height="${E - 34}" ${dn('#7a4b2e', '#2e2236')}/><path d="M300 92 h60 M300 156 h60" ${dns('#6a4026', '#261c2e')} stroke-width="3"/><circle cx="310" cy="128" r="3.4" fill="#e6c25a"/>
        <rect x="262" y="58" width="16" height="22" rx="3" ${dn('#3a3a44', '#26263a')}/><rect x="265" y="62" width="10" height="14" rx="2" ${dn('#e8dcb4', '#ffd98a')}/><circle cx="270" cy="69" r="30" fill="#ffd98a" ${NIGHT} fill-opacity=".28"/>
        <rect y="${E - 16}" width="360" height="16" ${dn('#b9b1a3', '#3a3a58')}/><path d="M60 ${E - 16} v16 M150 ${E - 16} v16 M240 ${E - 16} v16 M330 ${E - 16} v16" stroke="${INK}" stroke-opacity=".14" stroke-width="2"/>`,
      front: `<path d="M0 ${E} H360 V440 H0 Z" ${dn('#8fc486', '#223a3c')}/><path d="M0 ${E} H360 V${E + 12} H0 Z" fill="${INK}" fill-opacity=".1"/>
        ${[[30, 268], [96, 300], [300, 262], [332, 318], [20, 372], [340, 400], [70, 420]].map(([x, y]) => `<path d="M${x - 7} ${y} q2 -9 2 -14 q3 6 4 13 q2 -9 6 -12 q-1 8 1 13 Z" ${dn('#6e9a5c', '#1a2e34')}/>`).join('')}
        ${[[54, 284, '#ffffff'], [314, 290, '#f2c94c'], [26, 404, '#e58fa8']].map(([x, y, c]) => `<circle cx="${x}" cy="${y}" r="3.4" ${dn(c, '#4a4a6a')}/><circle cx="${x}" cy="${y}" r="1.3" ${dn('#e6c25a', '#3a3a58')}/>`).join('')}` }
  };
  function bg(place, night) {
    const B = BG[place] || BG.nekojima;
    return `<g class="nade-bg"${night === undefined ? '' : ` style="--day:${night ? 0 : 1}"`}>${B.back()}${B.front}</g>`;
  }

  return { LOOKS, STATES, ORDER, HEART, resolve, cat, part, look, zones, reach, face, headBoxes, head, grab, tilt, bg, prop, boxAt, tuft, PLACES: Object.keys(BG) };
})();
