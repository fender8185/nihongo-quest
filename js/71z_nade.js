'use strict';
// ---------- 嚕貓 (なでなで, 2026-12-02; docs/superpowers/specs/2026-12-02-nade-cats-design.md §3, §5, §6) ----------
// A cat within reach tapped (PLACE_USE's open: the hero over to it, its greeting in the scene, its say) opens a close-up of its own,
// laid out as the eating one (EATSCENE): an overlay card with the cat's kind as its title, a 360 × 420 stage — the place's backdrop by
// day or night, the hero's head and shoulders at the back (EATSCENE's own bust and faces), the cat lying in front of him — the hero's
// line in a bubble (ruby; the Chinese under it on 中文) and 「またね」. The cat is one drawing in the town's flat style (flat colours, a
// soft shade, a thin outline) coloured by its coat — 猫島's from NEKO.COAT, the town's four from their own drawings — in two poses,
// 香箱座り (the loaf: facing us, its back long to one side, the tail round its front) and へそ天 (on its back), every part that moves a
// group of its own (head, ears, eyes, mouth, whiskers, blush, tail, paws, body) redrawn alone. 「またね」 or Escape: the hero's goodbye, the card gone a
// second later and the cat's own doing in the scene (on the yard on the page then: one drawn anew meanwhile is the one); a route
// change: gone at once, nothing said. Nothing is kept: no state, no points. Thirteen cats (CATS); 猫島's roof cat and the town's awning
// cat are out of reach and keep their tap
const NADE = (() => {
  const f1 = (v) => (Math.round(v * 10) / 10).toString();
  const MARK = /\{([^|}]+)\|([^|}]+)(?:\|([^}]+))?\}/g;
  const ruby = (s) => esc(s).replace(MARK, '<ruby>$1<rt>$2</rt></ruby>'), plain = (s) => String(s).replace(MARK, '$1');
  const calm = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  let pace = 1;
  const T = (ms) => ms * pace;   // every timer here (NADE.setPace: tests)
  const LN = (k) => ((typeof TOWN === 'object' && TOWN.NADE) || {})[k] || {};
  const INK = '#2b1c12', lum = (c) => (parseInt(c.slice(1, 3), 16) * 0.299 + parseInt(c.slice(3, 5), 16) * 0.587 + parseInt(c.slice(5, 7), 16) * 0.114) / 255;
  const line = (c) => (lum(c) < 0.3 ? mixHex(c, '#ffffff', 0.26) : mixHex(c, INK, 0.42));   // a part's outline: its own colour gone dark (the island's thin line); on a black coat, lighter (a paw over its chin still seen)

  // ======== the cats (spec §5): where each is (its place), its coat, its character, its kind (TOWN.NADE.kind: the title), its part in
  // the scene (fx) and its own doing there (fxc: its greeting, played again as it is left) ========
  // the town's four, from their drawings: the harbour's white with grey tabby patches (a cap on its head, its right ear, its flank, its
  // tail's tip; 71c_town.js harborCat), 月の湯's ginger tabby asleep on the bench and 公民館's sitting under the notice board (cream
  // muzzle, chest and paws; 71c_town.js, 71n_class.js), ゆかた屋's orange one asleep on the step, darker at its ears and tail (71y_yudori.js)
  const TOWN_COAT = {
    minato: { c: '#f6f2ea', w: '#f6f2ea', p: ['#a0a6b0'], pm: '#6f7580', ear: '#ecaaa4', eye: '#b8973e', cap: 1, earR: '#a0a6b0' },
    sento: { c: '#e6a65a', m: '#c27c3a', w: '#f6e6cc', ear: '#ecaaa4', eye: '#c8a23a' },
    kominkan: { c: '#e6a65a', m: '#c27c3a', w: '#f6e6cc', ear: '#ecaaa4', eye: '#8fb04a' },
    yudori: { c: '#e8a050', m: '#c8803a', w: '#e8a050', ear: '#ecaaa4', eye: '#d0a03a', earL: '#c8803a', earR: '#c8803a', tail: '#c8803a' }
  };
  // what the close-up adds to an island coat: the calico's black left ear (as NEKO's head has it), where the patches lie (loaf, belly:
  // [x, y, rx, ry, turn, colour's index]), a kitten's other way round
  const LOOK = {
    mike: { earL: '#3a3230', pl: [[214, 282, 44, 26, -12, 0], [300, 334, 30, 40, 18, 1], [158, 292, 16, 14, 0, 1]], pb: [[168, 382, 30, 15, 0, 0], [266, 376, 34, 18, 10, 1]] },
    ko2: { earR: '#3a3230', flip: 1, pl: [[250, 290, 40, 26, 8, 1], [194, 306, 22, 18, 0, 0], [296, 352, 22, 26, 0, 0]], pb: [[150, 380, 26, 14, 0, 1], [250, 378, 36, 16, -6, 0]] },
    ko3: { pl: [[236, 286, 42, 24, -6, 0]], pb: [[230, 380, 40, 16, 0, 0]] },
    minato: { pl: [[290, 318, 34, 40, 14, 0]], pb: [[262, 376, 34, 18, 6, 0]] }
  };
  const coatOf = (id) => Object.assign({}, typeof NEKO === 'object' && NEKO.COAT[id] ? NEKO.COAT[id] : TOWN_COAT[id], LOOK[id] || {});
  const island = (id, char, kind, fxc) => ({ place: 'nekojima', coat: coatOf(id), char, kind, fx: NEKO.FX(id), fxc });
  const CATS = {
    tora: island('tora', 'sleepy', 'kijitora', 'nj-purr'),
    mike: island('mike', 'chatty', 'mike', 'nj-meow'),
    kuro: island('kuro', 'sweet', 'kuro', 'nj-yawn'),
    shiro: island('shiro', 'sweet', 'shiro', 'nj-blink'),
    chatora: island('chatora', 'belly', 'chatora', 'nj-roll'),
    hai: island('hai', 'tsundere', 'sabatora', 'nj-snub'),
    ko1: island('ko1', 'kitten', 'koneko', 'nj-bat'),
    ko2: island('ko2', 'kitten', 'koneko', 'nj-pounce'),
    ko3: island('ko3', 'kitten', 'koneko', 'nj-tumble'),
    minato: { place: 'harbor', coat: coatOf('minato'), char: 'chatty', kind: 'sabashiro', fx: 'hcat', fxc: 'purr' },
    sento: { place: 'sento', coat: coatOf('sento'), char: 'sleepy', kind: 'chatora', fx: 'scat', fxc: 'purr' },
    kominkan: { place: 'kominkan', coat: coatOf('kominkan'), char: 'sweet', kind: 'chatora', fx: 'kcat', fxc: 'purr' },
    yudori: { place: 'yudori', coat: coatOf('yudori'), char: 'sleepy', kind: 'chatora', fx: 'neko', fxc: 'stir' }
  };
  const START = { sweet: 20, chatty: 20, belly: 30, tsundere: 10, kitten: 25, sleepy: 0 };   // the mood each character starts at (spec §3.5)

  // ======== the cat drawn (stage units). Its head in its own units (its middle at 0 0, 120 across), set on the body by the pose ========
  const HEAD = 'M-60 6 C-61 -27 -34 -50 0 -50 C34 -50 61 -27 60 6 C59 18 56 25 51 30 L57 33 L48 35 C40 42 22 46 0 46 C-22 46 -40 42 -48 35 L-57 33 L-51 30 C-56 25 -59 18 -60 6 Z';   // round, wider than tall, a tuft of cheek either side
  const EX = 25, EY = 4;   // the eyes' middles (either side) and height
  const inkOf = (co) => (co.dark ? '#d8d0c4' : '#3a2c24');
  const eyeC = (co, s) => (Array.isArray(co.eye) ? co.eye[s < 0 ? 0 : 1] : co.eye);
  // an ear (the left one; the right is it mirrored): its outer colour, its pink inside; turned about its foot (flick, flat)
  const EAR = 'M-56 -10 C-58 -38 -56 -62 -50 -77 Q-46.6 -85.4 -39.6 -79.6 C-29 -69 -20 -56 -13 -44 Z', EAR_IN = 'M-48.6 -22 C-49.6 -42 -48.6 -58 -45.4 -68.6 Q-43.4 -73.4 -39.4 -69.6 C-33 -62 -27 -54 -22 -45 Z';
  function ears(co, state) {
    const turn = { up: [0, 0], flick: [0, 26], flat: [-64, -64] }[state] || [0, 0];
    const one = (s, a, c) => `<g transform="scale(${s} 1)"><g transform="rotate(${a} -34 -36)${state === 'flat' ? ' translate(-2 8)' : ''}"><path d="${EAR}" fill="${c}" stroke="${line(c)}" stroke-width="2.2" stroke-linejoin="round"/><path d="${EAR_IN}" fill="${co.ear}"/>${co.dark ? '' : `<path d="M-44 -30 l3 -14 M-38 -34 l2 -10" stroke="${mixHex(co.ear, '#ffffff', 0.4)}" stroke-width="1.6" stroke-linecap="round"/>`}</g></g>`;
    const earL = co.earL || (co.p && !co.cap && !co.flip ? co.p[1] || co.p[0] : co.c), earR = co.earR || co.c;
    return one(1, turn[0], earL) + one(-1, turn[1], earR);
  }
  // the face's markings (kept inside its outline): a tabby's stripes (its brow's M, its cheeks), a calico's patches (flip: the other way),
  // a cap (the harbour's), a muzzle, a soft shade under the cheek
  function face(co, uid) {
    let s = '';
    if (co.m) s += `<path d="M0 -49.4 V-31 M-11.6 -47.8 Q-9.8 -40 -9 -32.4 M11.6 -47.8 Q9.8 -40 9 -32.4" fill="none" stroke="${co.m}" stroke-width="5" stroke-linecap="round"/><path d="M-60.6 -3 L-46.6 -.4 M-60 9 L-48 9.8 M60.6 -3 L46.6 -.4 M60 9 L48 9.8" stroke="${co.m}" stroke-width="4.4" stroke-linecap="round"/>`;
    if (co.p && co.cap) s += `<path d="M-46 -32 C-34 -52 34 -52 46 -32 C32 -22 14 -19 0 -19 C-14 -19 -32 -22 -46 -32 Z" fill="${co.p[0]}"/>${co.pm ? `<path d="M0 -48.6 V-24 M-11 -47 Q-9.6 -36 -9 -25.6 M11 -47 Q9.6 -36 9 -25.6 M-24 -43 Q-21 -36 -20.4 -29.6 M24 -43 Q21 -36 20.4 -29.6" fill="none" stroke="${co.pm}" stroke-width="3.4" stroke-linecap="round"/>` : ''}`;
    else if (co.p) { const k = co.flip ? -1 : 1, a = co.p[0], b = co.p[1];
      s += `<g transform="scale(${k} 1)"><path d="M-61 12 C-64 -20 -44 -48 -10 -50 C-3 -36 -5 -16 -13 -6 C-20 4 -36 15 -61 12 Z" fill="${a}"/>${b ? `<path d="M15 -49.4 C37 -48 55 -34 59.4 -12 C46 -14 32 -21 24 -31 C18.6 -38 15.4 -44 15 -49.4 Z" fill="${b}"/>` : ''}</g>`; }
    if (co.w && co.w !== co.c) s += `<path d="M-25 25 C-25 12 -12 9 0 14 C12 9 25 12 25 25 C25 36 13 42 0 42 C-13 42 -25 36 -25 25 Z" fill="${co.w}"/>`;
    s += `<path d="M54 10 C52 30 34 43 0 44.6 C28 40 46 28 54 10 Z" fill="${INK}" fill-opacity=".06"/>`;
    return `<defs><clipPath id="${uid}"><path d="${HEAD}"/></clipPath></defs><path d="${HEAD}" fill="${co.c}"/><g clip-path="url(#${uid})">${s}</g><path d="${HEAD}" fill="none" stroke="${line(co.c)}" stroke-width="2.2" stroke-linejoin="round"/>`;
  }
  // the eyes: open, wide (big pupils), half (drowsy, the lids half down), squint (^ ^), blink (a slow one: shut but for a sliver), shut (asleep)
  function eyes(co, state) {
    const ink = inkOf(co);
    const one = (s) => { const x = s * EX, c = eyeC(co, s);
      if (state === 'squint') return `<path d="M${x - 11} ${EY + 5} Q${x} ${EY - 9} ${x + 11} ${EY + 5}" fill="none" stroke="${ink}" stroke-width="3.8" stroke-linecap="round"/>`;
      if (state === 'shut') return `<path d="M${x - 11} ${EY + 1} Q${x} ${EY + 10} ${x + 11} ${EY + 1}" fill="none" stroke="${ink}" stroke-width="3.6" stroke-linecap="round"/>`;
      if (state === 'blink') return `<path d="M${x - 9} ${EY + 3.4} Q${x} ${EY + 7.4} ${x + 9} ${EY + 3.4}" fill="none" stroke="${c}" stroke-width="3" stroke-linecap="round"/><path d="M${x - 12.4} ${EY + 2.6} Q${x} ${EY - 2.6} ${x + 12.4} ${EY + 2.6}" fill="none" stroke="${ink}" stroke-width="3.6" stroke-linecap="round"/>`;
      if (state === 'half') return `<ellipse cx="${x}" cy="${EY + 4}" rx="11.4" ry="7.4" fill="#241f1b"/><ellipse cx="${x}" cy="${EY + 4.6}" rx="9.4" ry="5.8" fill="${c}"/><ellipse cx="${x}" cy="${EY + 4.8}" rx="4.4" ry="5" fill="#1d1a17"/><circle cx="${x - 3.6}" cy="${EY + 2.6}" r="2.2" fill="#fff"/><path d="M${x - 12.6} ${EY + 5} Q${x} ${EY - 6.4} ${x + 12.6} ${EY + 5}" fill="none" stroke="${ink}" stroke-width="3.2" stroke-linecap="round"/>`;   // drowsy: the lids down over round eyes, not a sideways look
      const w = state === 'wide' ? 1.22 : 1.08, pw = state === 'wide' ? 8 : 5.2, ph = state === 'wide' ? 11.4 : 9.2;
      return `<ellipse cx="${x}" cy="${EY}" rx="${f1(11.5 * w)}" ry="${f1(13.5 * w)}" fill="#241f1b"/><ellipse cx="${x}" cy="${EY + 1}" rx="${f1(9.6 * w)}" ry="${f1(11.5 * w)}" fill="${c}"/><ellipse cx="${x}" cy="${EY + 1.6}" rx="${pw}" ry="${ph}" fill="#1d1a17"/>
        <circle cx="${f1(x - 4 * w)}" cy="${f1(EY - 4.8 * w)}" r="${f1(3.9 * w)}" fill="#fff"/><circle cx="${f1(x + 4.2 * w)}" cy="${f1(EY + 5.6 * w)}" r="${f1(1.8 * w)}" fill="#fff"/>${state === 'wide' ? `<circle cx="${x + 5}" cy="${EY - 6}" r="1.3" fill="#fff"/>` : ''}`; };
    return one(-1) + one(1);
  }
  // the nose and mouth: ω, a meow (open, its tongue), a little bite (its fangs)
  function mouth(co, state) {
    const ink = inkOf(co), nose = `<path d="M-6.6 14 Q0 11.8 6.6 14 Q3.8 20.4 0 21.4 Q-3.8 20.4 -6.6 14 Z" fill="${co.dark ? '#c48290' : '#e98a92'}"/><path d="M0 21.2 V24.6" stroke="${ink}" stroke-width="2.4" stroke-linecap="round"/>`;
    if (state === 'meow') return nose + '<path d="M-9.4 24.4 Q0 22.4 9.4 24.4 Q7.8 40 0 41.2 Q-7.8 40 -9.4 24.4 Z" fill="#8a3438"/><path d="M-5.4 35.6 Q0 31.6 5.4 35.6 Q4 40.4 0 40.8 Q-4 40.4 -5.4 35.6 Z" fill="#f08a96"/>';
    if (state === 'bite') return nose + '<path d="M-12 24 Q0 21.4 12 24 Q9.4 37.6 0 38.6 Q-9.4 37.6 -12 24 Z" fill="#8a3438"/><path d="M-4.6 35 Q0 32.4 4.6 35 Q2.8 38 0 38.2 Q-2.8 38 -4.6 35 Z" fill="#f08a96"/><path d="M-8 24.2 L-5.6 31 L-3.4 23.6 Z M3.4 23.6 L5.6 31 L8 24.2 Z" fill="#fffdf8"/>';
    return nose + `<path d="M-11.6 23.6 Q-5.8 31.6 0 24.6 Q5.8 31.6 11.6 23.6" fill="none" stroke="${ink}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>`;
  }
  const whiskers = (co) => `<path d="M-27 20 L-71 12 M-27 25.6 L-73 26.4 M-27 31 L-69 40 M27 20 L71 12 M27 25.6 L73 26.4 M27 31 L69 40" stroke="${co.dark ? '#ece6dc' : '#8a7868'}" stroke-opacity="${co.dark ? 0.8 : 0.6}" stroke-width="1.7" stroke-linecap="round"/>`;
  const blush = (co) => `<ellipse cx="-38" cy="20" rx="10" ry="5.6" fill="#f49aa6" fill-opacity="${co.dark ? 0.32 : 0.55}"/><ellipse cx="38" cy="20" rx="10" ry="5.6" fill="#f49aa6" fill-opacity="${co.dark ? 0.32 : 0.55}"/>`;

  // ---- the two poses: where the head sits (its middle, its turn), the body, its markings, the tail, the paws ----
  const POSE = {
    // 香箱座り, facing us: the head at the front left, the body lying back to the right (the back long and plain), the paws tucked
    // under the chest, the tail round the front
    loaf: {
      head: [128, 312, 0, 1.16],
      body: 'M80 400 C64 392 62 360 82 340 C110 300 150 274 200 268 C250 262 300 270 322 300 C342 326 344 376 328 394 C322 400 312 400 300 400 Z',
      bib: 'M92 400 C86 380 96 362 126 360 C156 362 166 380 160 400 Z',
      more: (co) => `<path d="M306 396 C262 398 246 350 268 324 C284 306 312 308 326 322" fill="none" stroke="${line(co.c)}" stroke-opacity=".5" stroke-width="2.2" stroke-linecap="round"/><path d="M306 396 C262 398 246 350 268 324 C256 356 266 384 306 396 Z" fill="${INK}" fill-opacity=".06"/>`,
      stripes: [[206, 268], [234, 265], [262, 268], [290, 280]],
      shade: 'M80 400 C130 386 260 384 328 394 L326 400 Z',
      ground: [200, 402, 146, 9]
    },
    // へそ天, on its back: the belly up, the paws curled in the air, the head at the left end on its side looking at us, the tail out
    belly: {
      head: [108, 322, -55, 1.04],
      body: 'M116 362 C110 330 150 308 206 306 C262 304 300 326 300 356 C300 384 266 400 206 400 C150 400 120 388 116 362 Z',
      bib: 'M132 346 C140 322 178 316 208 316 C246 316 276 326 284 346 C264 354 236 358 208 358 C176 358 150 354 132 346 Z',
      more: () => '',
      stripes: [[170, 396], [200, 400], [230, 400], [260, 394]],
      shade: 'M120 372 C160 396 250 398 296 372 C292 392 260 400 206 400 C152 400 124 390 120 372 Z',
      ground: [206, 401, 132, 8]
    }
  };
  // a coat's spots on a body (clipped to it), its stripes across it
  function marks(co, pose, uid) {
    const P = POSE[pose], spots = (pose === 'loaf' ? co.pl : co.pb) || (co.p ? (pose === 'loaf' ? [[230, 286, 42, 24, -8, 0], [300, 336, 30, 38, 16, 1]] : [[160, 380, 30, 14, 0, 0], [262, 376, 32, 16, 8, 1]]) : []);
    let s = spots.map(([x, y, rx, ry, a, i]) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" transform="rotate(${a} ${x} ${y})" fill="${co.p[i % co.p.length]}"/>`).join('');
    if (co.pm) s += spots.map(([x, y, rx, ry, a]) => `<g transform="rotate(${a} ${x} ${y})"><path d="M${x - rx * 0.4} ${y - ry * 0.8} q4 ${f1(ry * 0.7)} 0 ${f1(ry * 1.5)} M${x} ${y - ry * 0.9} q4 ${f1(ry * 0.8)} 0 ${f1(ry * 1.7)} M${x + rx * 0.4} ${y - ry * 0.8} q4 ${f1(ry * 0.7)} 0 ${f1(ry * 1.5)}" fill="none" stroke="${co.pm}" stroke-width="4" stroke-linecap="round"/></g>`).join('');
    if (co.m) s += pose === 'loaf' ? `<path d="${P.stripes.map(([x, y]) => `M${x} ${y - 4} q8 18 2 36`).join(' ')} M318 318 q-14 6 -18 20 M314 346 q-14 4 -18 16" fill="none" stroke="${co.m}" stroke-width="6" stroke-linecap="round"/>`
      : `<path d="${P.stripes.map(([x, y]) => `M${x} ${y} q-6 -16 -2 -30`).join(' ')}" fill="none" stroke="${co.m}" stroke-width="6" stroke-linecap="round"/>`;
    return s ? `<defs><clipPath id="${uid}"><path d="${P.body}"/></clipPath></defs><g clip-path="url(#${uid})">${s}</g>` : '';
  }
  function body(co, pose, uid) {
    const P = POSE[pose], belly = co.w !== co.c ? co.w : mixHex(co.c, '#ffffff', co.dark ? 0.1 : 0.26);
    return `<path d="${P.body}" fill="${co.c}"/>${marks(co, pose, uid)}${pose === 'belly' || co.w !== co.c ? `<path d="${P.bib}" fill="${pose === 'belly' ? belly : co.w}"/>` : ''}${P.more(co)}
      <path d="${P.shade}" fill="${INK}" fill-opacity=".1"/><path d="${P.body}" fill="none" stroke="${line(co.c)}" stroke-width="2.2" stroke-linejoin="round"/>`;
  }
  // the tail: its path for the pose and state — sway (at rest: round the front, or out along the ground), thump (flat, slapping: two
  // strokes where it lands), up (raised, its tip hooked) — a tabby's rings along it, a patched coat's tip in the patch's colour
  const TAIL = {
    loaf: { sway: 'M318 382 C328 400 282 404 240 401 C212 399 194 396 186 384', thump: 'M320 382 C312 402 262 403 224 400 C212 399 204 398 196 396', up: 'M316 306 C330 272 336 238 326 214 C322 204 312 202 306 210' },
    belly: { sway: 'M290 378 C314 392 338 392 338 362 C338 350 330 344 323 350', thump: 'M290 382 C308 396 322 400 340 398', up: 'M292 374 C322 360 334 330 326 304 C323 296 316 294 312 300' }
  };
  function tail(co, pose, state) {
    const d = (TAIL[pose] || TAIL.loaf)[state] || TAIL[pose].sway, c = co.tail || co.c, tip = co.p ? co.p[co.p.length - 1] : '';
    let s = `<path d="${d}" fill="none" stroke="${line(c)}" stroke-width="25" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${c}" stroke-width="20.6" stroke-linecap="round"/>`;
    if (co.m) s += `<path d="${d}" pathLength="100" fill="none" stroke="${co.m}" stroke-width="20.6" stroke-dasharray="0 10 7 9 7 9 7 9 7 9 7 9 7 100"/>`;
    if (tip) s += `<path d="${d}" pathLength="100" fill="none" stroke="${tip}" stroke-width="20.6" stroke-linecap="round" stroke-dasharray="20 80" stroke-dashoffset="20"/>${co.pm ? `<path d="${d}" pathLength="100" fill="none" stroke="${co.pm}" stroke-width="20.6" stroke-dasharray="0 84 4 5 4 100"/>` : ''}`;
    s += `<path d="${d}" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="5" stroke-linecap="round" transform="translate(-1 -5)"/>`;
    if (state === 'thump') { const [x, y] = pose === 'loaf' ? [190, 394] : [326, 392]; s += `<path d="M${x - 14} ${y - 13} l-9 -6 M${x} ${y - 17} v-10 M${x + 14} ${y - 13} l8 -6" stroke="${INK}" stroke-opacity=".5" stroke-width="2.8" stroke-linecap="round"/>`; }
    return s;
  }
  // a paw at x y (its toes toward the turn a): a round mitten with two toe lines; pads (にくきゅう) when its underside shows
  function paw(co, x, y, a = 0, pads = false, r = 1) {
    const c = co.w || co.c, pad = co.dark ? '#7a4a58' : '#f4a0ae';
    return `<g transform="translate(${x} ${y}) rotate(${a}) scale(${r})"><ellipse rx="20" ry="13" fill="${c}" stroke="${line(c)}" stroke-width="2.2"/>${pads
      ? `<ellipse cy="3" rx="7.4" ry="5.4" fill="${pad}"/><circle cx="-10" cy="-4.6" r="3.2" fill="${pad}"/><circle cx="-3.6" cy="-8.4" r="3.2" fill="${pad}"/><circle cx="3.6" cy="-8.4" r="3.2" fill="${pad}"/><circle cx="10" cy="-4.6" r="3.2" fill="${pad}"/>`
      : `<path d="M-6 -8 V-1 M6 -8 V-1" stroke="${line(c)}" stroke-opacity=".7" stroke-width="2" stroke-linecap="round"/>`}</g>`;
  }
  const leg = (co, d, c = co.c) => `<path d="${d}" fill="none" stroke="${line(c)}" stroke-width="24" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${c}" stroke-width="19.6" stroke-linecap="round"/>`;
  // the paws: rest (tucked; on its back, curled in the air), knead (one pressing), swat (one out at the hand), clamp (both together, holding)
  function paws(co, pose, state) {
    const fur = co.w !== co.c ? co.w : co.c;
    if (pose === 'loaf') {
      if (state === 'knead') return `${paw(co, 100, 380, -14, true)}${paw(co, 152, 398)}<path d="M72 374 q-6 -6 -3 -14 M128 376 q6 -6 3 -14" fill="none" stroke="${INK}" stroke-opacity=".35" stroke-width="2.4" stroke-linecap="round"/>`;
      if (state === 'swat') return `${paw(co, 102, 396)}${leg(co, 'M170 392 C182 370 196 346 210 330', fur)}${paw(co, 216, 322, -34, true)}`;
      if (state === 'clamp') return `${leg(co, 'M104 396 C102 384 104 374 108 366', fur)}${leg(co, 'M152 396 C156 384 154 374 150 366', fur)}${paw(co, 110, 360, 30)}${paw(co, 148, 360, -30)}`;
      return paw(co, 102, 396) + paw(co, 152, 398);
    }
    const back = [[262, 322, 'C262 300 264 288 266 278', 266, 274, 175], [288, 332, 'C294 310 300 298 304 288', 304, 284, 205]];
    const up = { rest: [[184, 322, 'C180 300 176 288 174 280', 174, 276, 150], [210, 314, 'C210 294 208 282 206 272', 206, 268, 165], ...back],
      knead: [[184, 322, 'C182 298 180 280 178 266', 178, 262, 180], [210, 314, 'C212 292 212 274 212 260', 212, 256, 180], ...back],
      swat: [[184, 322, 'C166 300 150 286 134 276', 130, 272, 120], [210, 314, 'C210 294 208 282 206 272', 206, 268, 165], ...back],
      clamp: [[184, 322, 'C184 302 188 290 194 282', 192, 278, 196], [210, 314, 'C208 298 204 290 200 282', 206, 278, 164], [262, 322, 'C258 308 260 298 266 292', 266, 288, 176], [288, 332, 'C292 318 296 308 300 302', 300, 298, 196]] }[state] || [];
    return up.map(([x, y, d, px, py, a], i) => leg(co, `M${x} ${y} ${d}`) + paw(co, px, py, a, true, i < 2 ? 0.86 : 0.92)).join('');
  }
  // a kitten: the whole of it smaller about where it lies (k), its head bigger for its body (head)
  const KIT = { k: 0.84, at: [200, 404], head: 1.12 };
  const headAt = (pose, lean, kit) => { const [hx, hy, ha, hk] = POSE[pose].head; return `translate(${hx} ${hy}) rotate(${f1(ha + lean)}) scale(${f1(hk * (kit ? KIT.head : 1) * 1000) / 1000})`; };
  // the whole cat in a pose, each moving part in its group (the head's own parts inside it)
  function catArt(cat, st, uid, kit) {
    const co = cat.coat, P = POSE[st.pose], [gx, gy, grx, gry] = P.ground;
    const art = `<ellipse cx="${gx}" cy="${gy}" rx="${grx}" ry="${gry}" fill="${INK}" fill-opacity=".16"/>
      <g class="nade-body">${body(co, st.pose, uid + 'b')}</g><g class="nade-tail">${tail(co, st.pose, st.tail)}</g>
      <g class="nade-head" transform="${headAt(st.pose, st.lean, kit)}"><g class="nade-ears">${ears(co, st.ears)}</g>${face(co, uid + 'h')}<g class="nade-blush">${blush(co)}</g>
        <g class="nade-eyes">${eyes(co, st.eyes)}</g><g class="nade-mouth">${mouth(co, st.mouth)}</g><g class="nade-whiskers">${whiskers(co)}</g></g><g class="nade-paws">${paws(co, st.pose, st.paws)}</g>`;
    return kit ? `<g transform="translate(${KIT.at[0]} ${KIT.at[1]}) scale(${KIT.k}) translate(${-KIT.at[0]} ${-KIT.at[1]})">${art}</g>` : art;
  }

  // ======== where it is: a backdrop behind the hero (0 to the ledge, E) and what the cat lies on (E–420), by day or by night (body
  // --day); its things at the sides and up top, where the hero (in the middle) leaves them in sight ========
  const E = 226;
  const dn = (a, b) => `style="fill:color-mix(in srgb,${a} calc(var(--day)*100%),${b})"`, dns = (a, b) => `style="stroke:color-mix(in srgb,${a} calc(var(--day)*100%),${b})"`;
  const NIGHT = 'style="opacity:calc(1 - var(--day))"', DAY = 'style="opacity:var(--day)"';
  const stars = `<g fill="#fff" ${NIGHT}>${[[24, 26], [62, 12], [300, 22], [338, 58], [262, 10], [14, 82], [348, 104], [44, 56]].map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${i % 3 ? 1.2 : 1.8}"/>`).join('')}</g>`;
  // 猫島 and the harbour: the sky and the sea, the far shore on the horizon (from the island: みなと and its lighthouse; from the harbour:
  // the island's green hill), gulls by day, the moon on the sea by night; the quay's old concrete, its edge, its joints, a weed
  const sea = (far) => `<rect width="360" height="${E}" ${dn('#bfe0f4', '#1b2050')}/>${stars}<rect y="128" width="360" height="${E - 128}" ${dn('#62a8d2', '#141a44')}/>
    ${far}<path d="M0 128 H360" ${dns('#9acbe3', '#232a5c')} stroke-width="2.4"/><path d="M14 158 h30 M300 150 h36 M26 196 h24 M306 192 h28 M40 218 h18" stroke="#fff" stroke-opacity=".42" stroke-width="2.4" stroke-linecap="round"/>
    <g ${DAY}><path d="M24 62 q8 -9 16 0 q8 -9 16 0 M290 40 q6 -7 12 0 q6 -7 12 0" fill="none" stroke="#f6f6f2" stroke-width="2.6" stroke-linecap="round"/></g>
    <g ${NIGHT}><circle cx="318" cy="52" r="14" fill="#fff6d8"/><path d="M298 146 h40 M304 166 h28 M310 186 h18" stroke="#fff6d8" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/></g>`;
  const quay = `<path d="M0 ${E} H360 V420 H0 Z" ${dn('#cec7b9', '#3a3c5c')}/><path d="M0 ${E + 3} H360" ${dns('#a39d90', '#2a2c4a')} stroke-width="6"/><path d="M0 ${E + 10} H360" stroke="#fff" stroke-opacity=".18" stroke-width="2"/>
    <path d="M114 ${E + 8} L98 420 M272 ${E + 8} L288 420" stroke="${INK}" stroke-opacity=".12" stroke-width="2"/><path d="M24 300 l14 10 l-4 12 l10 9" fill="none" stroke="${INK}" stroke-opacity=".12" stroke-width="1.6"/>
    <path d="M334 ${E + 6} q2 -12 5 -2 M340 ${E + 6} q3 -10 6 0 M346 ${E + 6} q1 -8 4 0" fill="none" ${dns('#7f9d6c', '#2c3c48')} stroke-width="2.4" stroke-linecap="round"/>`;
  const boards = (top, edge, lines, ys) => `<path d="M0 ${E} H360 V420 H0 Z" ${dn(...top)}/><path d="M0 ${E + 3} H360" ${dns(...edge)} stroke-width="6"/><path d="M0 ${E + 12} H360" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><path d="${ys.map((y) => `M0 ${y} H360`).join(' ')}" ${dns(...lines)} stroke-width="2.4"/>`;
  const BG = {
    nekojima: { back: () => sea(`<path d="M0 128 V120 L16 117 V112 H36 V120 L56 116 H74 V124 L90 122 V128 Z" ${dn('#a8b8c4', '#272c58')}/><path d="M22 116 L24 92 H30 L32 116 Z" ${dn('#f4f1ea', '#3a3e66')}/><path d="M23 100 H31 M23 108 H31" stroke="#d0453c" stroke-width="2.6"/><circle cx="27" cy="90" r="6" fill="#fff3b0" ${NIGHT}/>`), front: quay },
    harbor: { back: () => sea(`<path d="M262 128 C280 112 306 104 330 106 C346 108 356 116 362 128 Z" ${dn('#8fb08a', '#1d2a40')}/><path d="M296 110 l4 -9 l4 9 M318 106 l5 -11 l5 11" ${dn('#5f8a5c', '#162236')}/>`), front: quay },
    // 月の湯: its wooden front, lattice windows (lit by night) either side, the tiled wainscot; the wooden bench the cat sleeps on
    sento: { back: () => `<rect width="360" height="${E}" ${dn('#7a5236', '#3a2a34')}/><path d="${Array.from({ length: 10 }, (_, i) => `M0 ${12 + i * 14} H360`).join(' ')}" stroke="${INK}" stroke-opacity=".16" stroke-width="2"/>
        ${[8, 290].map((x) => `<rect x="${x - 6}" y="24" width="74" height="96" ${dn('#5a3b28', '#2a2030')}/><rect x="${x}" y="30" width="62" height="84" ${dn('#cfe6ec', '#ffd98a')}/><path d="${Array.from({ length: 6 }, (_, k) => `M${x + 5 + k * 10.4} 30 v84`).join(' ')} M${x} 58 h62 M${x} 86 h62" ${dns('#6e4a2c', '#3a2c40')} stroke-width="3"/>`).join('')}
        <rect y="138" width="360" height="${E - 138}" ${dn('#e8f0f2', '#4a5070')}/><path d="${[0, 1, 2, 3].map((i) => `M0 ${138 + i * 22} H360`).join(' ')} ${Array.from({ length: 16 }, (_, i) => `M${i * 24} 138 V${E}`).join(' ')}" ${dns('#b8cdd4', '#3a405e')} stroke-width="1.6"/>`,
      front: boards(['#d8b07a', '#5a4a46'], ['#b88a54', '#3a2e34'], ['#c09060', '#463a3e'], [270, 318, 368]) },
    // 公民館: its plastered front, a window (warm by night), and the notice board's edge on the right — the さがしています poster of this very
    // cat on it; the boards of its veranda
    kominkan: { back: () => `<rect width="360" height="${E}" ${dn('#efe6d2', '#3c3a56')}/><rect y="196" width="360" height="${E - 196}" ${dn('#d9cdb4', '#33324e')}/>
        <rect x="6" y="30" width="58" height="84" ${dn('#8a6a48', '#3a2c40')}/><rect x="12" y="36" width="46" height="72" ${dn('#cfe2ea', '#ffd98a')}/><path d="M35 36 v72 M12 72 h46" ${dns('#8a6a48', '#3a2c40')} stroke-width="3"/>
        <rect x="282" y="20" width="84" height="160" ${dn('#8a6a48', '#3a2c40')}/><rect x="290" y="28" width="76" height="144" ${dn('#d9b98c', '#463a4e')}/>${Array.from({ length: 14 }, (_, i) => `<circle cx="${294 + (i * 37) % 64}" cy="${32 + (i * 53) % 136}" r="1.2" fill="#8a6a48" fill-opacity=".45"/>`).join('')}
        <g transform="rotate(3 326 92)"><rect x="296" y="40" width="58" height="96" fill="#fffdf6"/><text x="325" y="58" text-anchor="middle" font-size="10.4" font-weight="800" fill="#c8453a" font-family="'Hiragino Maru Gothic ProN', 'Zen Maru Gothic', sans-serif">さがして</text><text x="325" y="71" text-anchor="middle" font-size="10.4" font-weight="800" fill="#c8453a" font-family="'Hiragino Maru Gothic ProN', 'Zen Maru Gothic', sans-serif">います</text>
          <path d="M313 106 l3 -10 l5 6 h8 l5 -6 l3 10 q0 12 -12 12 q-12 0 -12 -12 Z" fill="#e6a65a"/><circle cx="320" cy="104" r="1.6" fill="#2a2730"/><circle cx="330" cy="104" r="1.6" fill="#2a2730"/><text x="325" y="131" text-anchor="middle" font-size="10" font-weight="700" fill="#3b2a1c" font-family="sans-serif">ねこ</text></g>`,
      front: boards(['#b98a5a', '#4a3a40'], ['#8e6440', '#2c2230'], ['#9a7046', '#3a2e38'], [268, 314, 364]) },
    // ゆかた屋: its wooden lattice front (warm by night), its sign up on the left, the indigo noren's edge on the right; the stone step the
    // cat sleeps on
    yudori: { back: () => `<rect width="360" height="${E}" ${dn('#6e5236', '#2a2234')}/><rect y="20" width="360" height="176" ${dn('#ead9b8', '#ffd98a')}/><path d="${Array.from({ length: 30 }, (_, i) => `M${6 + i * 12} 20 v176`).join(' ')}" ${dns('#5a3e2a', '#3a2c30')} stroke-width="4"/>
        <rect y="0" width="360" height="20" ${dn('#4f5868', '#1c1e38')}/><rect y="196" width="360" height="${E - 196}" ${dn('#8a6a48', '#2a2234')}/>
        <rect x="12" y="30" width="40" height="128" rx="3" ${dn('#3e2c22', '#1c1626')}/><text font-size="26" font-weight="700" text-anchor="middle" fill="#f4efe4" font-family="'Hiragino Mincho ProN', 'Noto Serif JP', serif"><tspan x="32" y="64">ゆ</tspan><tspan x="32" y="96">か</tspan><tspan x="32" y="128">た</tspan></text>
        <path d="M290 20 h70 v94 h-70 Z" fill="#26407a"/><path d="M314 20 v94 M338 20 v94" stroke="#1c2e5a" stroke-width="2"/><circle cx="326" cy="60" r="12" fill="none" stroke="#f4efe4" stroke-width="3"/>`,
      front: `<path d="M0 ${E} H360 V420 H0 Z" ${dn('#b4ad9f', '#3a3a56')}/><path d="M0 ${E + 3} H360" ${dns('#8f887a', '#2a2a44')} stroke-width="6"/><path d="M0 ${E + 12} H360" stroke="#fff" stroke-opacity=".2" stroke-width="2"/><path d="M64 ${E + 8} L54 420 M200 ${E + 8} L204 420 M318 ${E + 8} L330 420 M0 330 H360" stroke="${INK}" stroke-opacity=".12" stroke-width="2.4"/>` }
  };

  // ======== the close-up open: cur (null when none) ========
  let cur = null, uidN = 0;
  const $ = (s) => cur && cur.el.querySelector(s);
  // the stage drawn whole: the backdrop, the hero (his face set on his bust), what the cat lies on, the cat
  function draw() {
    const B = BG[cur.cat.place] || BG.nekojima, st = cur.st;
    cur.svg.innerHTML = `<g class="nade-back">${B.back()}</g><g class="nade-hero" data-face="${st.face}" transform="translate(36 0) scale(.8)">${EATSCENE.bust(state.look)}<g class="nade-face">${EATSCENE.face(st.face).art}</g></g>
      <g class="nade-front">${B.front}</g><g class="nade-cat" data-pose="${st.pose}">${catArt(cur.cat, st, cur.uid, cur.kit)}</g>`;
  }
  const part = (cls, html) => { const g = cur && cur.svg.querySelector('.' + cls); if (g) g.innerHTML = html; };
  // the parts, each redrawn alone (spec §3.3); Task 2's mood drives them
  function pose(name) { if (!cur || !POSE[name]) return; cur.st.pose = name; const g = cur.svg.querySelector('.nade-cat'); g.dataset.pose = name; g.innerHTML = catArt(cur.cat, cur.st, cur.uid + (++uidN), cur.kit); }
  function eyes_(s) { if (!cur) return; cur.st.eyes = s; part('nade-eyes', eyes(cur.cat.coat, s)); }
  function ears_(s) { if (!cur) return; cur.st.ears = s; part('nade-ears', ears(cur.cat.coat, s)); }
  function mouth_(s) { if (!cur) return; cur.st.mouth = s; part('nade-mouth', mouth(cur.cat.coat, s)); }
  function tail_(s) { if (!cur) return; cur.st.tail = s; part('nade-tail', tail(cur.cat.coat, cur.st.pose, s)); }
  function paws_(s) { if (!cur) return; cur.st.paws = s; part('nade-paws', paws(cur.cat.coat, cur.st.pose, s)); }
  function lean(deg) { if (!cur) return; cur.st.lean = Math.max(-12, Math.min(12, deg)); const g = cur.svg.querySelector('.nade-head'); if (g) g.setAttribute('transform', headAt(cur.st.pose, cur.st.lean, cur.kit)); }
  function heroFace(m) { if (!cur) return; cur.st.face = m; const g = cur.svg.querySelector('.nade-hero'); g.dataset.face = m; g.querySelector('.nade-face').innerHTML = EATSCENE.face(m).art; }

  // ---- the hero's lines: one at a time in the bubble, said in his voice; one asked for while another shows waits its turn; never the
  // same line of a key twice running ----
  const holdFor = (ja) => T(1300 + 110 * plain(ja).replace(/\s/g, '').length);
  function show([ja, zh]) {
    const p = $('.nade-say'), z = $('.nade-zh'), b = $('.nade-bubble'); if (!p) return;
    p.innerHTML = ruby(ja); z.textContent = zh || ''; z.hidden = !cur.zh || !zh;
    speakAs('hero', ja);
    if (!cur.still) { b.classList.remove('nade-pop-in'); void b.offsetWidth; b.classList.add('nade-pop-in'); }
  }
  function next() {
    if (!cur) return; const l = cur.q.shift(); cur.lineT = 0;
    if (!l) return;
    show(l); cur.lineT = setTimeout(next, holdFor(l[0]));
  }
  function say(key) {
    const ls = LN('say')[key]; if (!cur || cur.closing || !ls || !ls.length) return;   // its goodbye said: nothing more
    let i = Math.floor(Math.random() * ls.length);
    if (ls.length > 1 && i === cur.last[key]) i = (i + 1 + Math.floor(Math.random() * (ls.length - 1))) % ls.length;
    cur.last[key] = i; cur.q.push(ls[i]);
    if (!cur.lineT) next();
  }
  // a word that rises over the stage, never read out: the cat's sounds (katakana), a part's name (its Chinese under it on 中文); stay:
  // until taken off (the sleeper's Zz)
  function pop(text, [x, y], o = {}) {
    const box = $('.nade-pops'); if (!box) return null;
    const el = document.createElement('span'); el.className = 'nade-pop' + (o.stay ? ' nade-stay' : '');
    el.style.left = `${f1(x / 3.6)}%`; el.style.top = `${f1(y / 4.2)}%`; el.lang = 'ja';
    el.innerHTML = ruby(text) + (o.zh ? `<small class="nade-pop-zh" lang="zh-Hant">${esc(o.zh)}</small>` : '');
    box.appendChild(el);
    if (!o.stay) setTimeout(() => el.remove(), T(o.ms || 1400));
    return el;
  }
  // stage units from a point on the screen, and back
  function stageXY(cx, cy) { const svg = cur && cur.svg, m = svg && svg.getScreenCTM(); if (!m) return [NaN, NaN]; const p = new DOMPoint(cx, cy).matrixTransform(m.inverse()); return [p.x, p.y]; }
  function clientXY(x, y) { const m = cur.svg.getScreenCTM(), p = new DOMPoint(x, y).matrixTransform(m); return [p.x, p.y]; }

  // ======== where a touch lands (spec §3.4): each pose's zones in stage units — ellipses [x, y, rx, ry, turn]; the head's worked out
  // from its own (where it sits in the pose); a kitten's those of its smaller drawing (zones()); the first whose shape holds the point,
  // the small ones first ========
  const HEAD_ZONES = { head: [[0, -28, 34, 18, 0]], ear: [[-38, -56, 13, 22, -16], [38, -56, 13, 22, 16]], cheek: [[-44, 17, 16, 17, 0], [44, 17, 16, 17, 0]], chin: [[0, 40, 22, 11, 0]] };
  const BODY_ZONES = {
    loaf: { back: [[232, 280, 34, 17, -6], [276, 284, 30, 18, 10], [312, 310, 18, 24, 30]], tail: [[300, 398, 26, 12, 0], [246, 401, 30, 10, 0], [196, 393, 16, 12, 0]], paw: [[102, 396, 22, 13, 0], [152, 398, 22, 13, 0]] },
    belly: { belly: [[210, 336, 74, 22, 0]], back: [[208, 384, 84, 13, 0]], tail: [[312, 388, 22, 13, 0], [334, 366, 12, 18, 0]], paw: [[174, 276, 16, 15, 0], [206, 268, 16, 15, 0], [266, 274, 16, 15, 0], [304, 284, 16, 15, 0]] }
  };
  const r1 = (z) => z.map((v) => Math.round(v * 10) / 10);
  const onHead = (pose, [x, y, rx, ry, a], boost) => { const [hx, hy, ha, hk0] = POSE[pose].head, hk = hk0 * boost, r = ha * Math.PI / 180; return [hx + hk * (x * Math.cos(r) - y * Math.sin(r)), hy + hk * (x * Math.sin(r) + y * Math.cos(r)), rx * hk, ry * hk, a + ha]; };
  const shrink = ([x, y, rx, ry, a]) => [KIT.at[0] + KIT.k * (x - KIT.at[0]), KIT.at[1] + KIT.k * (y - KIT.at[1]), rx * KIT.k, ry * KIT.k, a];
  const zonesOf = (kit) => Object.fromEntries(Object.keys(BODY_ZONES).map((p) => {
    const Z = {}, fit = (z) => r1(kit ? shrink(z) : z);
    Object.entries(BODY_ZONES[p]).forEach(([k, ls]) => { Z[k] = ls.map(fit); });
    Object.entries(HEAD_ZONES).forEach(([k, ls]) => { Z[k] = ls.map((z) => fit(onHead(p, z, kit ? KIT.head : 1))); });
    return [p, Z]; }));
  const ZONES = zonesOf(false), ZONES_KIT = zonesOf(true);   // ZONES[pose][name]; a kitten's in ZONES_KIT
  const zones = () => (cur && cur.kit ? ZONES_KIT : ZONES);
  const ORDER = ['ear', 'chin', 'cheek', 'head', 'paw', 'tail', 'belly', 'back'];
  const inside = ([px, py], [x, y, rx, ry, a]) => { const r = -a * Math.PI / 180, dx = px - x, dy = py - y, u = dx * Math.cos(r) - dy * Math.sin(r), v = dx * Math.sin(r) + dy * Math.cos(r); return (u / rx) ** 2 + (v / ry) ** 2 <= 1; };
  function zoneAt(pt, pose = cur ? cur.st.pose : 'loaf') { const Z = zones()[pose]; return ORDER.find((k) => (Z[k] || []).some((z) => inside(pt, z))) || null; }
  const SLEEP_AT = [70, 232];   // the sleeper's Zz, over its head

  // ======== opening and closing ========
  function open(yard, id) {
    const cat = CATS[id]; if (!cat || !yard || !yard.isConnected) return;
    if (document.querySelector('.eat-scene, .talk-card')) return;   // not over the 円 screens or a talk
    if (cur) end();   // one already open: replaced quietly
    const kind = LN('kind')[cat.kind] || [cat.kind, ''], still = calm();
    const el = document.createElement('div'); el.className = 'nade-scene' + (still ? ' nade-still' : '');
    el.innerHTML = `<div class="nade-card" role="dialog" aria-modal="true" aria-label="摸貓"><p class="nade-title" lang="ja">${ruby(kind[0])}</p>
      <div class="nade-stage"><svg viewBox="0 0 360 420" role="img" aria-label="${esc(plain(kind[0]))}"></svg><div class="nade-pops" aria-hidden="true"></div></div>
      <div class="nade-bubble" aria-live="polite"><p class="nade-say" lang="ja"></p><p class="nade-zh" hidden></p></div>
      <div class="nade-foot"><button type="button" class="zh-btn nade-zh-btn" aria-pressed="false">中文</button><button type="button" class="btn btn-primary nade-ok" lang="ja">またね</button></div></div>`;
    document.body.appendChild(el);
    const sleepy = cat.char === 'sleepy';
    cur = { id, cat, el, svg: el.querySelector('svg'), uid: `nd${++uidN}`, kit: cat.char === 'kitten', still, zh: false, q: [], lineT: 0, last: {}, closing: false, byeT: 0,
      st: { mood: START[cat.char] || 0, pose: 'loaf', eyes: sleepy ? 'shut' : 'open', ears: 'up', mouth: 'w', tail: 'sway', paws: 'rest', lean: 0, face: 'drool', leaving: false, purr: 0 } };
    draw();
    const me = cur, ok = el.querySelector('.nade-ok'), zb = el.querySelector('.nade-zh-btn');
    ok.addEventListener('click', () => { if (cur === me) close('bye'); });
    zb.addEventListener('click', () => { if (cur !== me) return; me.zh = !me.zh; zb.setAttribute('aria-pressed', String(me.zh)); el.classList.toggle('nade-zh-on', me.zh); const z = el.querySelector('.nade-zh'); z.hidden = !me.zh || !z.textContent; });
    me.key = (e) => { if (e.key === 'Escape' && cur === me) { e.preventDefault(); e.stopPropagation(); close('bye'); } };
    me.route = () => { if (cur === me) close('route'); };
    document.addEventListener('keydown', me.key, true); window.addEventListener('hashchange', me.route);
    ok.focus({ preventScroll: true });
    if (sleepy) me.zz = pop('Zz', SLEEP_AT, { stay: true });   // asleep: nothing said till it wakes
    else say(cat.char === 'kitten' ? 'kitten' : 'open');
  }
  // the cat's doing in the scene, on the yard on the page now (drawn anew meanwhile: that one), as a tap there plays it (yDo): its part
  // moving for its time, its sound (sound: its goodbye's, not a walk off)
  const useOf = (cat) => (PLACE_USE[cat.place] || []).find((q) => q.fx === cat.fx) || {};
  function answer(cat, cls, ms, sound) {
    const y = document.querySelector('#view .yard'), el = y && y.dataset.place === cat.place && y.querySelector(`.land [data-fx="${cat.fx}"]`); if (!el) return;
    el.classList.remove(cls); void el.getBoundingClientRect(); el.classList.add(cls);
    clearTimeout(el._fxT); el._fxT = setTimeout(() => el.classList.remove(cls), T(ms));
    if (sound && useOf(cat).id) SND.use(cat.place, useOf(cat));
  }
  function end() {
    if (!cur) return; const c = cur; cur = null;
    clearTimeout(c.lineT); clearTimeout(c.byeT);
    document.removeEventListener('keydown', c.key, true); window.removeEventListener('hashchange', c.route);
    c.el.remove();
  }
  // bye: the hero's goodbye at once, the card a second later, the cat's own doing in the scene; left: the cat walked off (hai's nj-away
  // in the scene, any other just stays); route: at once, nothing said
  function close(how = 'bye') {
    if (!cur) return;
    const me = cur, cat = me.cat;
    if (how === 'bye') {
      if (me.closing) return; me.closing = true;
      me.el.querySelector('.nade-ok').disabled = true; me.q = []; clearTimeout(me.lineT); me.lineT = 0;
      const bye = (LN('say').bye || [])[0]; if (bye) show(bye);
      me.byeT = setTimeout(() => { if (cur !== me) return; end(); answer(cat, cat.fxc, useOf(cat).ms || 1800, true); }, T(1000));
      return;
    }
    if (how === 'route') stopSpeaking();
    end();
    if (how === 'left' && me.id === 'hai') answer(cat, 'nj-away', 4200);
  }
  // what is said aloud here, for the generator (talkLines): the hero's lines
  function lines(add) { Object.values(LN('say')).forEach((ls) => ls.forEach((l) => add('hero', l[0]))); }
  const now = () => (cur ? { id: cur.id, mood: cur.st.mood, pose: cur.st.pose, eyes: cur.st.eyes, ears: cur.st.ears, mouth: cur.st.mouth, leaving: cur.st.leaving, purr: cur.st.purr, face: cur.st.face } : null);
  // a zone's middle on the screen (tests: where to touch)
  function spot(zone) { if (!cur) return null; const z = (zones()[cur.st.pose][zone] || [])[0]; return z ? clientXY(z[0], z[1]) : null; }
  // the internal parts by name, for tests and the screenshots (a page script)
  const RUN = { pose, eyes: eyes_, ears: ears_, mouth: mouth_, tail: tail_, paws: paws_, lean, heroFace, say, pop, stageXY, zoneAt };
  return { open, close, now, lines, CATS, spot, setPace: (k) => { pace = k > 0 ? k : 1; }, run: (name, ...a) => (RUN[name] ? RUN[name](...a) : undefined) };
})();
