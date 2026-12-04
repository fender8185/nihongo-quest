'use strict';
// ---------- 猫島 (2026-12-01; docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md §1.2, §2.3) ----------
// A little fishing island off みなと, seen side on as the places out of doors are (F: the line its quay's edge, its seawall and its
// houses stand on), by day and by night (hc). Only by boat — 健二's red fishing boat (the harbour's, x 470) moored at its concrete quay
// on the left: a tour's (a stop's go: 'boat', 71k_cruise.js), or the hero alone once t9 is done (ride: 健二 asks at the harbour in his
// hours there and takes him back from here at any hour, waiting by his boat meanwhile; nq_neko on this device while he is over here).
// Shut otherwise: PLACE_SHUT, and a reload or a typed URL lands on the harbour (placeLanding, 71c_town.js).
// Left to right: みなと's far shore on the horizon (its lighthouse); the quay, its bollards, the boat; the seawall (堤防) with an old
// black pine leaning over it and a bench under the pine; fish crates stacked, two low ones to sit on, a net heaped with its floats;
// the utility pole with its lamp and the hand-written sign 「ねこに えさを あげないで ください」; three old wooden houses under tin roofs
// (no one comes out), a stone wall before one; up the hill on the right stone steps to a little cat shrine — its red torii, its
// hokora, a pair of stone cats — a stone lantern at their foot. Ten cats about it all, each of its own coat and pose and doing
// something of its own when tapped (PLACE_USE). By night the pole's lamp, a window, the lantern, the boat's cabin and the far shore
// lit, the moon on the sea. 2026-12-02: the six on the ground sit where the hour has them, stroll about and do their own doings now and
// then while no tour is there (SPOTS, mount: docs/superpowers/specs/2026-12-02-nade-cats-design.md §4).
const NEKO = (() => {
  const F = 236, f = (n) => n.toFixed(1);
  const KEY = 'nq_neko';
  const local = () => { try { return localStorage.getItem(KEY) || ''; } catch (e) { return ''; } };
  const setLocal = (v) => { try { if (v) localStorage.setItem(KEY, v); else localStorage.removeItem(KEY); } catch (e) { /* no storage: this visit only */ } };
  // a colour by day and its own by night: the island's things far toward the night's blue (as the town's are), its cats less so (seen
  // about it still, dimmer); lighter ones staying lighter
  const nite = (c) => mixHex(c, '#1c1f44', 0.8), pet = (c) => mixHex(c, '#2a2e56', 0.58);
  const C = (c) => hc(c, nite(c)), S = (c) => hs(c, nite(c)), K = (c) => hc(c, pet(c)), KS = (c) => hs(c, pet(c));
  const KX = (cls, c, more = '') => hcx(cls, c, pet(c), more), KSX = (cls, c, more = '') => hsx(cls, c, pet(c), more);   // with a class of its own (a part that moves)
  const shade = (o) => `fill="#2b1c12" fill-opacity="${o}"`;
  const seq = (s) => () => ((s = (s * 9301 + 49297) % 233280) / 233280);   // a seeded stream: the island the same each time it is drawn

  // ---- where things are (land x, y down) ----
  const BOAT = { x: 200, y: 212 };   // 健二's boat: its middle, its gunwale (moored along the quay's edge)
  const BOLLARDS = [104, 292];
  const WALL = { x0: 300, x1: 452, top: 212 };   // the seawall: its ends, its top (sat on)
  const PINE = 462;   // the black pine's foot, behind the seawall's right end
  const BENCH = { x: 362, y: 288, foot: 58, w: 90 };   // the bench under the pine: its left end, its seat's top, its foot (Y up), how long
  const STACK = [[470, 3, ['#3f7ac8', '#e6a23c', '#3f7ac8']], [512, 2, ['#e6a23c', '#3f7ac8']]];   // the crates stacked: [left edge, how many, colours]
  const HAKO = [[474, '#3f7ac8'], [522, '#e6c23a']], HAKO_TOP = 268;   // the two low crates to sit on (upside down): left edges, their top
  const NET = [556, 642];   // the net heaped at the back
  const POLE = 652, SIGN = [622, 158, 58, 50];   // the utility pole; the sign wired to it: x, y, w, h
  const HOUSES = [{ x: 672, w: 112, h: 76, roof: '#a8503a', wall: '#6e5644', door: 740 }, { x: 794, w: 104, h: 104, roof: '#55788e', wall: '#806a54', door: 852, up: 1 },
    { x: 908, w: 58, h: 62, roof: '#6a8a5a', wall: '#776652', shed: 1 }];
  const STONE = [672, 738, 26];   // the stone wall before the first house: from x, to x, how high
  const STEPS = { x: 1046, top: 166, n: 7, w0: 96, w1: 52 };   // the stone steps up to the shrine: their middle, the landing's edge
  const BELL = [STEPS.x - 600, 370 - STEPS.top - (F - STEPS.top) / STEPS.n / 2];   // where one rings its bell: on the top step, in the hero's units
  const STATUES = [1000, 1092], LANTERN = 968;
  // the cats: [x, y (the ground or the thing under it), size, facing (1 right, -1 left)]
  const CAT_AT = { tora: [490, 170, 0.74, 1], mike: [704, 236 - STONE[2], 0.78, -1], kuro: [786, 330, 1.18, 1], shiro: [990, 266, 0.86, -1], chatora: [124, 306, 1.1, 1],
    hai: [1118, STEPS.top - 2, 0.7, -1], hachi: [842, 132, 0.66, 1], ko1: [584, 270, 0.86, 1], ko2: [630, 278, 0.82, -1], ko3: [676, 272, 0.82, 1] };
  // the six on the ground about the island (2026-12-02, spec §4): their spots — home first (CAT_AT, in its own pose), then two of their own
  // on the open concrete, sat on or curled up asleep there: [x, y, pose, facing]. Clear of the bench, the crates and the bollards, of 健二's
  // spot by his boat and where the hero comes up off it, and 60 px and more from any other cat's — and from ねこの会's stall (2026-12-03:
  // みかん's by the landing, where its table stands now, moved to the left of where the hero comes off the boat)
  const home = (id) => [CAT_AT[id][0], CAT_AT[id][1], 'home', CAT_AT[id][3]];
  const SPOTS = { kuro: [home('kuro'), [880, 296, 'sit', -1], [1040, 334, 'curl', -1]], shiro: [home('shiro'), [1130, 290, 'sit', -1], [930, 346, 'curl', 1]],
    chatora: [home('chatora'), [60, 338, 'curl', 1], [150, 356, 'sit', 1]], ko1: [home('ko1'), [600, 336, 'sit', 1], [324, 266, 'curl', 1]],
    ko2: [home('ko2'), [668, 334, 'curl', -1], [420, 352, 'sit', -1]], ko3: [home('ko3'), [740, 268, 'sit', 1], [512, 330, 'curl', -1]] };
  // the three up on a thing at home (2026-12-03: by their bond they come down to the hero, spec §8): their way down onto the quay from home
  // (the tabby off the crates' front, the calico off the stone wall, the grey one along the shrine's landing and down its steps; up the
  // same way back) and their size down there, as near as the others are (at home they are seen further off: smaller)
  const UP = { tora: { way: [[470, 252]], k: 1 }, mike: { way: [[704, 248]], k: 0.9 }, hai: { way: [[STEPS.x, STEPS.top], [STEPS.x, F + 10]], k: 0.88 } };
  const ARRIVE = [[BOAT.x - 604, 126], [BOAT.x - 584, 96]];   // off the boat onto the quay's edge, a few steps up it
  // ねこの会's stall (2026-12-03, docs/superpowers/specs/2026-12-03-nekojima-shop-adoption-design.md §2): its folding table down at the front
  // of the quay by the landing, right of where the hero comes up off the boat — on a 390 phone in sight as he steps off it, under 健二 and
  // clear of him; the cats' spots, the bench, the low crates and the bollards 60 px and more from it. x0–x1 its ends, foot its front feet,
  // top its top; block: where none walks (its table, in the hero's units — みお's place behind it kept out of it and of yRoute's margin round
  // it, so a walk of hers home ends there); front: where the hero stands to be served (left of its end, clear of its lantern)
  const STALL = { x0: 234, x1: 302, foot: 360, top: 334 };
  STALL.block = [STALL.x0 - 604, STALL.x1 + 4 - 600, 370 - STALL.foot - 4, 370 - STALL.foot + 10];
  STALL.front = [STALL.x0 - 630, 370 - STALL.foot + 8];

  // ---- the sea, the far shore, the hill ----
  function sea() {
    const r = seq(7); let town = '';
    for (let x = 16; x < 318; x += 7 + r() * 6) { const h = 2.4 + r() * 3, y = 113 - (x > 90 && x < 250 ? 3 + r() * 3 : r() * 2);
      town += `<rect x="${f(x)}" y="${f(y - h)}" width="${f(3 + r() * 3)}" height="${f(h)}" ${C(r() < 0.5 ? '#e8e2d6' : '#d8d2c4')}/>${r() < 0.55 ? `<rect class="lit" x="${f(x + 1)}" y="${f(y - h + 0.8)}" width="1.2" height="1.1"/>` : ''}`; }
    return `<path class="sea-far" d="M-20 108 H1220 V124 H-20 Z"/>
      <path class="isle" d="M-20 116 C20 108 50 101 92 102 C130 96 170 94 208 99 C242 94 280 100 312 107 C330 110 350 113 372 116 Z"/>${town}
      <g><rect x="252" y="98" width="3.4" height="14" ${C('#f4f1ea')}/><rect x="252" y="101" width="3.4" height="2.6" ${C('#d0453c')}/><rect x="252" y="106" width="3.4" height="2.6" ${C('#d0453c')}/><circle class="fx-blink glow" cx="253.7" cy="97" r="5" fill="#fff3b0"/></g>
      <path class="sea" d="M-20 122 H1220 V${F} H-20 Z"/>
      ${[[40, 150, 40], [180, 140, 30], [300, 168, 44], [120, 196, 36], [330, 214, 26], [60, 226, 30]].map(([x, y, l], i) => `<path class="glint" d="M${x} ${y} h${l}" style="--w:-${(i * 0.7).toFixed(1)}s"/>`).join('')}
      ${moonGlitter(170, 128, 226)}`;
  }
  // the island's hill behind the village and the shrine: green, its woods evergreen — pines and round trees, a few cherries in spring and
  // maples in autumn among them — rocks at its foot
  const HILL = [[452, F], [470, 206], [500, 168], [548, 128], [610, 96], [690, 70], [780, 50], [870, 36], [950, 34], [1030, 46], [1110, 66], [1170, 84], [1230, 96]];
  function hill() {
    let d = `M${HILL[0][0]} ${F} L${HILL[0][0]} ${HILL[0][1]}`;
    for (let i = 1; i < HILL.length - 1; i++) { const [x, y] = HILL[i], [nx, ny] = HILL[i + 1]; d += ` Q${x} ${y} ${f((x + nx) / 2)} ${f((y + ny) / 2)}`; }
    d += ` L1230 96 L1230 ${F} Z`;
    const lerp = (x) => { const i = Math.max(0, HILL.findIndex((q) => q[0] > x) - 1), [x0, y0] = HILL[i], [x1, y1] = HILL[i + 1] || HILL[i]; return y0 + (y1 - y0) * ((x - x0) / ((x1 - x0) || 1)); };
    const m = (typeof sceneDate === 'function' ? sceneDate() : new Date()).getMonth() + 1, leaves = typeof seasonLeaves === 'function' ? seasonLeaves(m) : ['#7fa86a', '#6f9a5c', '#8ab86e'];
    const turned = (m >= 3 && m <= 5) || (m >= 9 && m <= 11);   // the island's woods evergreen but a few cherries in spring, maples in autumn
    const r = seq(19); let woods = '';
    for (let x = 476; x < 1230; x += 10 + r() * 6) {
      const top = lerp(x);
      for (let row = 0; row < 3; row++) { const y = top + 8 + row * 18 + r() * 8; if (y > F - 30) continue;
        if (r() < 0.42) { const h = 16 + r() * 10; woods += `<path d="M${f(x)} ${f(y - h)} L${f(x + h * 0.32)} ${f(y + 2)} H${f(x - h * 0.32)} Z" ${C(r() < 0.5 ? '#3f6a4c' : '#4a7656')}/><path d="M${f(x)} ${f(y - h)} L${f(x + h * 0.32)} ${f(y + 2)} H${f(x)} Z" ${shade('.12')}/>`; }
        else { const rr = 6 + r() * 5, c = turned && r() < 0.14 ? leaves[Math.floor(r() * 2)] : r() < 0.5 ? '#5f8a5c' : '#6e9866'; woods += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(rr)}" ${C(c)}/><path d="${crescentD(x, y, rr, 20, 160)}" ${shade('.14')}/>`; } } }
    const rocks = [[476, F - 6, 14], [498, F - 14, 9], [1186, F - 10, 16], [1160, F - 4, 11]].map(([x, y, w]) => `<path d="M${x - w} ${y + 6} Q${x - w * 0.8} ${y - w * 0.5} ${x} ${y - w * 0.6} Q${x + w * 0.9} ${y - w * 0.4} ${x + w} ${y + 6} Z" ${C('#9a968c')}/><path d="M${x} ${y - w * 0.6} Q${x + w * 0.9} ${y - w * 0.4} ${x + w} ${y + 6} H${x + w * 0.3} Z" ${shade('.14')}/>`).join('');
    return `<path d="${d}" ${C('#7aa070')}/><path d="${d}" fill="#fff" style="opacity:calc(.08 * var(--day))"/>${woods}${rocks}`;
  }

  // ---- 健二's boat, as the harbour draws it (x 470, red): its hull with a white rail, its cabin with two windows (lit by night), the
  // mast with its light and derrick; it bobs at its moorings, two ropes to the quay's bollards (vessel: the boat alone, its ropes not; the
  // ride home with a cat aboard draws it so, 2026-12-03) ----
  const boat = () => `${vessel()}<path d="M${BOAT.x - 52} ${BOAT.y + 4} Q${BOAT.x - 80} ${BOAT.y + 14} ${BOLLARDS[0] + 2} ${F + 3} M${BOAT.x + 54} ${BOAT.y - 2} Q${BOAT.x + 74} ${BOAT.y + 12} ${BOLLARDS[1] - 2} ${F + 3}" fill="none" ${S('#c9b48a')} stroke-width="1.4"/>`;
  function vessel() {
    const { x, y } = BOAT, c = '#d0574b';
    return `<path d="M${x - 44} ${y + 23} h28 M${x - 8} ${y + 25.4} h22 M${x + 22} ${y + 22.6} h16" fill="none" ${S(c)} stroke-width="1.6" stroke-opacity=".22"/>
      <g class="fx-bob" style="animation-duration:3s"><path d="M${x + 30} ${y - 50} L${x + 57} ${y - 5}" ${S('#6e4f3a')} stroke-width=".8"/>
      <path d="M${x + 30} ${y} V${y - 50}" ${S('#6e4f3a')} stroke-width="3"/><path d="M${x + 25} ${y - 41} h10" ${S('#6e4f3a')} stroke-width="1.6"/><circle cx="${x + 30}" cy="${y - 51.6}" r="1.9" ${hc('#f6f3ec', '#fff0b0')}/><circle class="glow" cx="${x + 30}" cy="${y - 51.6}" r="9" fill="url(#glw)"/>
      <path d="M${x + 30} ${y - 46} l17 8.5" ${S('#d0453c')} stroke-width="2.6"/><path d="M${x + 47} ${y - 37.5} l3 1.5" ${S('#f6f3ec')} stroke-width="2.6"/><path d="M${x + 50} ${y - 36} v9 q0 2 -2 2" fill="none" ${S('#4a4a55')} stroke-width=".8"/>
      <rect x="${x - 14}" y="${y - 26}" width="34" height="27" rx="2" ${C('#f4f3ee')}/><rect x="${x + 14.6}" y="${y - 24}" width="5.4" height="25" ${shade('.08')}/><rect x="${x - 16}" y="${y - 28.4}" width="38" height="4" rx="1.6" ${C(c)}/><path d="M${x - 9} ${y - 28.4} v-7.4 M${x - 5} ${y - 28.4} l2.4 -5" ${S('#4a4a55')} stroke-width="1"/><circle cx="${x - 9}" cy="${y - 36.2}" r="1.1" ${C('#d0453c')}/>
      <rect x="${x - 9}" y="${y - 20}" width="10" height="8.6" rx="1" ${hc('#9fc6d6', '#ffe2a0')}/><rect x="${x + 4.6}" y="${y - 20}" width="9" height="8.6" rx="1" ${hc('#9fc6d6', '#ffe2a0')}/><path d="M${x - 7.6} ${y - 18.2} l3 -1 M${x + 6} ${y - 18.2} l3 -1" stroke="#fff" stroke-opacity=".6" stroke-width="1" stroke-linecap="round"/><circle class="glow" cx="${x + 3}" cy="${y - 15}" r="16" fill="url(#glw)"/>
      <path d="M${x - 60} ${y - 1} Q${x + 10} ${y + 2} ${x + 60} ${y - 6} L${x + 46} ${y + 20} H${x - 46} Z" ${C(c)}/><path d="M${x - 50} ${y + 13} H${x + 50} L${x + 46} ${y + 20} H${x - 46} Z" ${shade('.22')}/>
      <path d="M${x - 56} ${y + 4} Q${x + 10} ${y + 7} ${x + 55} ${y}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.4"/><path d="M${x - 59.4} ${y - 1} Q${x + 10} ${y + 2} ${x + 59.4} ${y - 6}" fill="none" ${S('#f4f3ee')} stroke-width="2.2"/>
      ${[-30, 0].map((d) => `<circle cx="${x + d}" cy="${y + 6.4}" r="2.8" fill="none" ${S('#2b2b33')} stroke-width="1.8"/>`).join('')}</g>`;
  }
  // a bollard on the quay (as the harbour's: a waist and a cap)
  const bollard = (x) => `<rect x="${x - 9}" y="${F + 11}" width="18" height="3" rx="1" ${C('#3a3a44')}/><path d="M${x - 6} ${F + 11.4} Q${x - 4.6} ${F + 7} ${x - 5.6} ${F + 3.4} H${x + 5.6} Q${x + 4.6} ${F + 7} ${x + 6} ${F + 11.4} Z" ${C('#4a4a55')}/><path d="M${x - 8.6} ${F + 4} Q${x - 8.6} ${F - 0.2} ${x} ${F - 0.2} Q${x + 8.6} ${F - 0.2} ${x + 8.6} ${F + 4} Z" ${C('#4a4a55')}/><path d="M${x - 3.4} ${F + 10.4} Q${x - 2.8} ${F + 7.4} ${x - 3.6} ${F + 5}" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="1"/>`;

  // ---- the seawall (its top sat on: PLACE_USE teibo) and the black pine behind its end, leaning out over it and the bench ----
  function seawall() {
    const { x0, x1, top } = WALL, joints = Array.from({ length: 3 }, (_, i) => x0 + (i + 1) * (x1 - x0) / 4);
    return `<rect x="${x0}" y="${top}" width="${x1 - x0}" height="${F - top}" ${C('#c4beb2')}/><rect x="${x0 - 1}" y="${top - 4}" width="${x1 - x0 + 2}" height="5" rx="1" ${C('#dcd6ca')}/>
      <path d="M${x0} ${top + 2} H${x1}" stroke="#2b1c12" stroke-opacity=".14" stroke-width="1.4"/><path d="${joints.map((x) => `M${f(x)} ${top} V${F}`).join(' ')}" ${S('#a8a296')} stroke-width="1"/>
      <path d="M${x0 + 14} ${top + 8} q3 6 1 13 M${x0 + 96} ${top + 6} q-2 7 1 14 M${x1 - 20} ${top + 9} q2 5 0 11" fill="none" stroke="#2b1c12" stroke-opacity=".1" stroke-width="1.2"/>
      <rect x="${x0}" y="${F - 6}" width="${x1 - x0}" height="6" fill="#4a6a5a" style="opacity:calc(.18 + .1 * var(--day))"/>`;
  }
  function pine() {
    const x = PINE, pad = (cx, cy, w, h) => `<path d="M${f(cx - w)} ${f(cy + h * 0.3)} Q${f(cx - w * 0.7)} ${f(cy - h)} ${f(cx - w * 0.1)} ${f(cy - h * 0.9)} Q${f(cx + w * 0.5)} ${f(cy - h * 1.2)} ${f(cx + w)} ${f(cy + h * 0.2)} Q${f(cx)} ${f(cy + h * 0.7)} ${f(cx - w)} ${f(cy + h * 0.3)} Z" ${C('#3c6448')}/><path d="M${f(cx - w * 0.8)} ${f(cy - h * 0.2)} Q${f(cx - w * 0.3)} ${f(cy - h * 0.95)} ${f(cx + w * 0.5)} ${f(cy - h * 0.7)}" fill="none" ${S('#5e8a62')} stroke-width="${f(h * 0.5)}" stroke-linecap="round"/><path d="M${f(cx - w * 0.9)} ${f(cy + h * 0.25)} Q${f(cx)} ${f(cy + h * 0.65)} ${f(cx + w * 0.95)} ${f(cy + h * 0.2)}" fill="none" ${S('#2c4a36')} stroke-width="1.6"/>`;
    return `<path d="M${x - 9} ${F} C${x - 6} ${F - 30} ${x - 2} ${F - 52} ${x - 18} ${F - 76} C${x - 34} ${F - 98} ${x - 58} ${F - 104} ${x - 82} ${F - 112} L${x - 80} ${F - 118} C${x - 52} ${F - 112} ${x - 26} ${F - 102} ${x - 10} ${F - 80} C${x + 4} ${F - 58} ${x + 6} ${F - 30} ${x + 9} ${F} Z" ${C('#6e5844')}/>
      <path d="M${x + 3} ${F - 4} C${x + 1} ${F - 30} ${x - 2} ${F - 56} ${x - 12} ${F - 74}" fill="none" ${shade('.18')} stroke-width="4"/><path d="M${x - 5} ${F - 20} l4 -2 M${x - 7} ${F - 44} l5 -1 M${x - 20} ${F - 82} l4 -3" ${S('#4a3a2c')} stroke-width="1.2"/>
      <path d="M${x - 20} ${F - 80} C${x - 8} ${F - 96} ${x + 10} ${F - 104} ${x + 30} ${F - 108}" fill="none" ${S('#6e5844')} stroke-width="4" stroke-linecap="round"/><path d="M${x - 50} ${F - 104} C${x - 60} ${F - 120} ${x - 52} ${F - 134} ${x - 40} ${F - 140}" fill="none" ${S('#6e5844')} stroke-width="3.4" stroke-linecap="round"/>
      <g class="nj-pine">${pad(x - 92, F - 112, 30, 10)}${pad(x - 58, F - 132, 26, 9)}${pad(x - 26, F - 104, 22, 8)}${pad(x + 30, F - 110, 24, 9)}${pad(x - 38, F - 146, 20, 8)}${pad(x + 4, F - 126, 18, 7)}</g>`;
  }

  // ---- fish crates (as the harbour's: a lit rim, hand holes, ribs), stacked; two upside down on the quay to sit on; the net heaped ----
  const crate = (x, y, c, up) => `<rect x="${x}" y="${y}" width="40" height="22" rx="2" ${C(c)}/><rect x="${x}" y="${up ? y + 17.6 : y}" width="40" height="4.4" rx="2" ${shade('.16')}/><path d="M${x + 2.4} ${up ? y + 2 : y + 4.9} h35.2" stroke="#fff" stroke-opacity=".4" stroke-width="1"/>
    <path d="M${x + 10} ${y + 8} V${y + 18} M${x + 20} ${y + 8} V${y + 18} M${x + 30} ${y + 8} V${y + 18}" stroke="#2b1c12" stroke-opacity=".12" stroke-width="1.4"/><rect x="${x + 3}" y="${y + 7}" width="5" height="2.6" rx="1.3" ${shade('.38')}/><rect x="${x + 32}" y="${y + 7}" width="5" height="2.6" rx="1.3" ${shade('.38')}/>`;
  function stack() {
    return STACK.map(([x, n, cs]) => cs.slice(0, n).map((c, i) => crate(x, F - 22 * (i + 1), c)).join('')).join('')
      + `<path d="M${STACK[1][0] - 1} ${F - 44} Q${STACK[1][0] + 20} ${F - 50} ${STACK[1][0] + 41} ${F - 44} L${STACK[1][0] + 43} ${F - 20} Q${STACK[1][0] + 38} ${F - 30} ${STACK[1][0] + 30} ${F - 34} Q${STACK[1][0] + 14} ${F - 30} ${STACK[1][0] + 2} ${F - 36} Z" ${C('#4f7a6a')} fill-opacity=".9"/>
      <path d="M${STACK[1][0] + 4} ${F - 44} l6 9 M${STACK[1][0] + 12} ${F - 46} l6 10 M${STACK[1][0] + 22} ${F - 47} l6 11 M${STACK[1][0] + 32} ${F - 46} l5 10" ${S('#2f5446')} stroke-width=".8"/>`;
  }
  function netHeap() {
    const [a, b] = NET, m = (a + b) / 2, mesh = Array.from({ length: 12 }, (_, i) => { const x = a + 4 + i * 6.6; return `M${f(x)} ${F - 2} L${f(x + 9)} ${f(F - 18 - Math.sin(i / 11 * Math.PI) * 10)}`; }).join(' ');
    return `${groundShade(m, F + 1, (b - a) / 2 + 4, 2.6)}<path d="M${a} ${F} Q${a + 6} ${F - 20} ${m - 12} ${F - 30} Q${m + 10} ${F - 36} ${b - 12} ${F - 22} Q${b} ${F - 12} ${b} ${F} Z" ${C('#4f7a6a')}/>
      <path d="${mesh}" ${S('#2f5446')} stroke-width=".8"/><path d="M${a + 8} ${F - 14} Q${m} ${F - 30} ${b - 10} ${F - 10}" fill="none" ${S('#e6c23a')} stroke-width="1.6"/>
      ${[[a + 14, F - 16], [m - 6, F - 28], [m + 16, F - 24], [b - 10, F - 12]].map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="4" ry="2.6" ${C('#f08a3a')}/><ellipse cx="${x - 1}" cy="${y - 0.8}" rx="1.6" ry=".8" fill="#fff" fill-opacity=".4"/>`).join('')}
      <path d="M${b - 4} ${F} a9 3.6 0 1 0 1 0 a6 2.4 0 1 0 1 0" fill="none" ${S('#c9b48a')} stroke-width="2"/>`;
  }

  // ---- the utility pole: its lamp out over the quay (lit by night), its wires off over the roofs; the hand-written sign wired to it ----
  function pole() {
    const x = POLE, [sx, sy, sw, sh] = SIGN;
    return `<rect x="${x - 3}" y="40" width="6" height="${F - 40}" ${C('#8a8274')}/><rect x="${x + 1}" y="40" width="2" height="${F - 40}" ${shade('.14')}/><path d="${[70, 110, 150, 190].map((y) => `M${x - 3} ${y} h6`).join(' ')}" ${S('#6e685c')} stroke-width="1"/>
      <rect x="${x - 22}" y="52" width="44" height="4" rx="1" ${C('#6e685c')}/>${[x - 18, x - 6, x + 6, x + 18].map((cx) => `<rect x="${cx - 1.6}" y="47" width="3.2" height="5" rx="1" ${C('#e8e4dc')}/>`).join('')}
      <path d="M${x - 18} 48 Q${x - 120} 70 ${x - 230} 60 M${x + 18} 48 Q${x + 120} 64 ${x + 250} 54 M${x - 6} 48 Q${x - 90} 64 ${x - 200} 52 M${x + 6} 48 Q${x + 100} 60 ${x + 230} 48" fill="none" ${S('#4a4a55')} stroke-width=".8"/>
      <path d="M${x - 2} 92 q-14 -2 -24 6" fill="none" ${S('#6e685c')} stroke-width="2.4"/><path d="M${x - 33} 96 h16 l-3 5 h-10 Z" ${C('#4a4a55')}/><rect x="${x - 30}" y="101" width="10" height="2.4" rx="1" ${hc('#e8e4dc', '#fff3c0')}/><circle class="glow" cx="${x - 25}" cy="104" r="40" fill="url(#glw)"/>
      <g transform="rotate(-2 ${sx + sw / 2} ${sy + sh / 2})"><path d="M${x - 3} ${sy + 10} h-4 M${x - 3} ${sy + sh - 10} h-4" ${S('#8a8a92')} stroke-width="1.2"/>
        <rect x="${sx}" y="${sy}" width="${sw}" height="${sh}" rx="2" ${C('#e8d8b2')}/><rect x="${sx}" y="${sy + sh - 4}" width="${sw}" height="4" rx="1.4" ${shade('.12')}/><path d="M${sx + 6} ${sy + 3} q20 -1.6 44 .8 M${sx + 4} ${sy + 25} q10 1 22 0" fill="none" ${S('#c8b48c')} stroke-width=".8"/>
        <g font-weight="800" text-anchor="middle" ${C('#3a2a20')} font-family="'Hiragino Maru Gothic ProN', 'Zen Maru Gothic', 'Hiragino Sans', 'Noto Sans JP', sans-serif">
          <text x="${sx + sw / 2}" y="${sy + 12}" font-size="8.6">ねこに えさを</text><text x="${sx + sw / 2}" y="${sy + 23}" font-size="8.6">あげないで</text><text x="${sx + sw / 2}" y="${sy + 34}" font-size="8.6">ください</text></g>
        <path d="M${sx + 18} ${sy + 42} q6 -5 12 0 q-6 5 -12 0 Z M${sx + 30} ${sy + 42} l4 -3 v6 Z" ${C('#5a7a96')}/><path d="M${sx + 16} ${sy + 37.6} l20 9 M${sx + 36} ${sy + 37.6} l-20 9" ${S('#c8322a')} stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="${sx + 45}" cy="${sy + 42}" r="4.2" fill="none" ${S('#3a2a20')} stroke-width="1"/><path d="M${sx + 41.8} ${sy + 39} l.6 -2.6 l1.8 1.6 M${sx + 48.2} ${sy + 39} l-.6 -2.6 l-1.8 1.6" fill="none" ${S('#3a2a20')} stroke-width="1"/><path d="M${sx + 43.6} ${sy + 42.4} q1.4 1 2.8 0" fill="none" ${S('#3a2a20')} stroke-width=".8"/></g>`;
  }

  // ---- the houses: old wooden walls (boards lapped, dark with years), tin roofs in rust red, faded blue and green with their ridges
  // and rust; frosted windows (one lit by night upstairs, one down), sliding doors shut, an eave over each; a propane pair, buoys hung
  // up, a polystyrene box of greens, a bucket — no one comes out ----
  function house({ x, w, h, roof, wall, door, up, shed }) {
    const top = F - h, boards = Array.from({ length: Math.floor(h / 6) }, (_, i) => `M${x} ${top + 4 + i * 6} H${x + w}`).join(' ');
    const rh = 24, ridge = top - rh, corr = Array.from({ length: Math.floor((w + 20) / 4.4) }, (_, i) => `M${f(x - 10 + i * 4.4)} ${top + 2} L${f(x - 4 + i * 4.3)} ${ridge + 1}`).join(' ');
    const roofD = shed ? `M${x - 8} ${top - 14} L${x + w + 8} ${top - 2} L${x + w + 8} ${top + 4} L${x - 8} ${top - 8} Z` : `M${x - 10} ${top + 3} H${x + w + 10} L${x + w + 2} ${ridge} H${x - 2} Z`;
    const win = (wx, wy, ww, wh, lit) => `<rect x="${wx - 1.6}" y="${wy - 1.6}" width="${ww + 3.2}" height="${wh + 3.2}" ${C('#5a4434')}/><rect x="${wx}" y="${wy}" width="${ww}" height="${wh}" ${C('#cdd8d6')}/>${lit ? `<rect class="lit" x="${wx}" y="${wy}" width="${ww}" height="${wh}"/>` : ''}
      <path d="M${wx + ww / 2} ${wy} v${wh} M${wx} ${wy + wh / 2} h${ww}" ${S('#5a4434')} stroke-width="1.2"/><path d="M${wx + 2} ${wy + 2} l4 5" stroke="#fff" stroke-opacity=".45" stroke-width="1.2" stroke-linecap="round"/>`;
    const doorArt = door ? `<path d="M${door - 6} ${F - 40} h40 l-4 -6 h-32 Z" ${C(roof)}/><rect x="${door}" y="${F - 38}" width="28" height="38" ${C('#5a4434')}/>${[0, 1].map((k) => `<rect x="${door + 2 + k * 12.4}" y="${F - 36}" width="11.6" height="34" ${C('#c9d4d2')}/>`).join('')}
      <path d="M${door + 2} ${F - 24.6} h24 M${door + 2} ${F - 13.2} h24 M${door + 7.8} ${F - 36} v34 M${door + 20.2} ${F - 36} v34" ${S('#5a4434')} stroke-width=".9"/><rect x="${door - 2}" y="${F - 2.4}" width="32" height="2.4" ${C('#9a9488')}/>` : '';
    const wins = up ? win(x + 12, top + 12, 26, 20, true) + win(x + 62, top + 12, 26, 20, false) + win(x + 10, F - 40, 30, 22, false) : shed ? '' : win(x + 14, top + 18, 30, 22, x < 700);
    const rust = [0.16, 0.42, 0.7, 0.88].map((t, i) => `<ellipse cx="${f(x + w * t)}" cy="${top - 2 - (i % 2) * 5}" rx="${6 + (i % 3) * 2}" ry="2.6" fill="#7a3a20" fill-opacity=".2"/>`).join('');
    return `<rect x="${x}" y="${top}" width="${w}" height="${h}" ${C(wall)}/><path d="${boards}" ${S('#2b1c12')} stroke-opacity=".22" stroke-width="1"/><rect x="${x}" y="${top}" width="${w}" height="${h}" fill="#fff" style="opacity:calc(.06 * var(--day))"/>
      <rect x="${x}" y="${top}" width="3" height="${h}" ${C('#4a3828')}/><rect x="${x + w - 3}" y="${top}" width="3" height="${h}" ${C('#4a3828')}/><rect x="${x}" y="${top}" width="${w}" height="5" ${shade('.18')}/>
      ${wins}${doorArt}
      ${shed ? `<path d="M${x} ${top - 8} L${x + w} ${top + 2} V${top} H${x} Z" ${C(wall)}/><path d="${roofD}" ${C(roof)}/><path d="${Array.from({ length: Math.floor((w + 16) / 4.4) }, (_, i) => { const px = x - 8 + i * 4.4, py = top - 14 + (px - x + 8) * 12 / (w + 16); return `M${f(px)} ${f(py)} v6`; }).join(' ')}" stroke="#2b1c12" stroke-opacity=".18" stroke-width="1"/>
        <rect x="${x + 14}" y="${F - 44}" width="26" height="44" ${C('#8a6e50')}/><path d="M${x + 20.5} ${F - 44} v44 M${x + 27} ${F - 44} v44 M${x + 33.5} ${F - 44} v44 M${x + 14} ${F - 30} h26" ${S('#5a4434')} stroke-width="1"/><circle cx="${x + 36}" cy="${F - 22}" r="1.3" ${C('#3a3a44')}/>`
        : `<path d="${roofD}" ${C(roof)}/><path d="${corr}" stroke="#2b1c12" stroke-opacity=".22" stroke-width="1.2"/><path d="${corr}" transform="translate(1.8 0)" stroke="#fff" stroke-opacity=".16" stroke-width=".9"/>${rust}<path d="M${x - 2} ${ridge} H${x + w + 2}" ${S('#3a3a44')} stroke-width="2.4"/><path d="M${x - 10} ${top + 3} H${x + w + 10}" stroke="#2b1c12" stroke-opacity=".25" stroke-width="1.6"/>`}`;
  }
  function village() {
    const [h1, h2, h3] = HOUSES, [s0, s1, sh] = STONE, stones = [];
    const r = seq(3); for (let row = 0; row < 3; row++) for (let x = s0 + (row % 2) * 7; x < s1 - 4;) { const w = 11 + r() * 7, y = F - sh + row * (sh / 3); stones.push(`<rect x="${f(x)}" y="${f(y + 0.6)}" width="${f(Math.min(w, s1 - x))}" height="${f(sh / 3 - 1.2)}" rx="2.4" ${C(['#a8a296', '#b6b0a4', '#9a958a'][Math.floor(r() * 3)])}/>`); x += w + 1.2; }
    const buoys = [0, 1, 2, 3].map((k) => `<circle cx="${h1.x + 60 + k * 9}" cy="${F - 56 + (k % 2) * 3}" r="3.6" ${C(['#f08a3a', '#e6c23a', '#3f7ac8', '#d0453c'][k])}/>`).join('');
    const propane = [0, 1].map((k) => { const x = h2.x + h2.w + 1 + k * 8; return `<rect x="${x}" y="${F - 26}" width="7" height="24" rx="3" ${C('#b8bcc4')}/><rect x="${x + 2}" y="${F - 30}" width="3" height="4" ${C('#6e7480')}/><rect x="${x + 4.6}" y="${F - 24}" width="1.6" height="20" ${shade('.12')}/>`; }).join('');
    const garden = `<rect x="${h3.x + 4}" y="${F - 12}" width="22" height="12" ${C('#f4f4f0')}/><path d="M${h3.x + 8} ${F - 12} q2 -8 5 -10 M${h3.x + 14} ${F - 12} q0 -9 4 -12 M${h3.x + 20} ${F - 12} q1 -7 4 -8" fill="none" ${S('#5a9a52')} stroke-width="2.2" stroke-linecap="round"/>`;
    const bucket = `<path d="M${h1.x + 90} ${F} l-2 -12 h12 l-2 12 Z" ${C('#5a8ab8')}/><path d="M${h1.x + 88} ${F - 12} q6 -6 12 0" fill="none" ${S('#8a8a92')} stroke-width=".8"/>`;
    return HOUSES.map(house).join('') + `<path d="M${s0} ${F} V${F - sh} H${s1} V${F} Z" ${C('#8a857a')}/>${stones.join('')}<path d="M${s0} ${F - sh} H${s1}" ${S('#6a8a5a')} stroke-width="2" stroke-dasharray="6 4 2 8"/>${buoys}<path d="M${h1.x + 56} ${F - 58} q18 6 34 0" fill="none" ${S('#c9b48a')} stroke-width=".8"/>${propane}${garden}${bucket}`;
  }

  // ---- the shrine up the hill: grass banks either side of the stone steps, the landing, the red torii, the hokora with its bell and
  // rope (its bell rung: njJinja) and little cat figures left at it, a pair of stone cats (狛猫) on their pedestals, a stone lantern
  // at the steps' foot (lit by night) ----
  function shrine() {
    const { x, top, n, w0, w1 } = STEPS, hstep = (F - top) / n;
    let steps = '';
    for (let i = 0; i < n; i++) { const yb = F - i * hstep, yt = yb - hstep, wb = w0 - (w0 - w1) * i / n, wt = w0 - (w0 - w1) * (i + 1) / n;
      steps += `<path d="M${f(x - wb / 2)} ${f(yb)} H${f(x + wb / 2)} L${f(x + wt / 2)} ${f(yt + 2.4)} H${f(x - wt / 2)} Z" ${C(i % 2 ? '#a8a49a' : '#b2aea4')}/><path d="M${f(x - wt / 2)} ${f(yt + 2.4)} H${f(x + wt / 2)} L${f(x + wt / 2 - 1)} ${f(yt)} H${f(x - wt / 2 + 1)} Z" ${C('#cfcbc0')}/>
        <path d="M${f(x - wb / 2 + 4)} ${f(yb - 1)} H${f(x + wb / 2 - 4)}" stroke="#2b1c12" stroke-opacity=".16" stroke-width="1.2"/>`; }
    const bank = (s) => `<path d="M${x + s * (w0 / 2 + 30)} ${F} L${x + s * (w0 / 2)} ${F} L${x + s * (w1 / 2)} ${top} L${x + s * (w1 / 2 + 46)} ${top - 4} Q${x + s * (w0 / 2 + 40)} ${top + 30} ${x + s * (w0 / 2 + 30)} ${F} Z" ${C('#6f9a64')}/>`;
    const [L, R] = STATUES, statue = (sx, s) => `<rect x="${sx - 9}" y="${top - 12}" width="18" height="12" ${C('#a8a49a')}/><rect x="${sx - 10}" y="${top - 13}" width="20" height="3" ${C('#bdb9ae')}/>
      <g transform="translate(${sx} ${top - 13}) scale(${s * 0.62} .62)">${catSit({ c: '#b4b0a6', m: '#9a968c', w: '#c4c0b6', ear: '#a8a49a', eye: '#8a867c', stone: 1 }, { shut: 1 })}<path d="M-6 -16.6 Q0 -14.6 6 -16.6 L4.4 -10 Q0 -8.4 -4.4 -10 Z" ${C('#d0453c')}/><path d="M-6 -16.6 Q0 -14.6 6 -16.6" fill="none" ${S('#a8352e')} stroke-width="1.2"/></g><path d="M${sx - 6} ${top - 3} q4 -2 8 0" fill="none" ${S('#6a8a5a')} stroke-width="1.6"/>`;
    const tx = x, kasagi = `M${tx - 33} ${top - 51} Q${tx} ${top - 47} ${tx + 33} ${top - 51} L${tx + 30} ${top - 46} Q${tx} ${top - 43} ${tx - 30} ${top - 46} Z`;
    const torii = `<path d="M${tx - 19} ${top} V${top - 44} M${tx + 19} ${top} V${top - 44}" ${S('#d0453c')} stroke-width="4"/><path d="M${tx - 26} ${top - 36} H${tx + 26}" ${S('#d0453c')} stroke-width="3"/>
      <path d="${kasagi}" ${C('#2b2b33')}/><path d="M${tx - 29} ${top - 46} Q${tx} ${top - 43} ${tx + 29} ${top - 46} L${tx + 28} ${top - 43} Q${tx} ${top - 40} ${tx - 28} ${top - 43} Z" ${C('#d0453c')}/>
      <rect x="${tx - 4}" y="${top - 42}" width="8" height="7" ${C('#2b2b33')}/><text x="${tx}" y="${top - 36.6}" text-anchor="middle" font-size="5.4" font-weight="700" ${hc('#e6c23a', '#8a7a4a')} ${SERIF}>猫</text>
      <path d="M${tx - 19} ${top} h-3 M${tx + 19} ${top} h3" ${S('#2b2b33')} stroke-width="2"/>`;
    const hk = `<rect x="${tx - 14}" y="${top - 8}" width="28" height="8" ${C('#9a968c')}/><rect x="${tx - 11}" y="${top - 24}" width="22" height="16" ${C('#a07850')}/><rect x="${tx - 6}" y="${top - 21}" width="12" height="13" ${C('#6e4f3a')}/><path d="M${tx} ${top - 21} v13" ${S('#4a3424')} stroke-width=".8"/>
      <path d="M${tx - 17} ${top - 23} L${tx} ${top - 33} L${tx + 17} ${top - 23} Z" ${C('#5a8a7a')}/><path d="M${tx - 17} ${top - 23} H${tx + 17}" ${S('#3a5a50')} stroke-width="1.4"/>
      <g data-fx="njJinja"><g class="nj-rope"><path d="M${tx} ${top - 25} v8" ${S('#d0453c')} stroke-width="1.2"/><path d="M${tx + 0.8} ${top - 25} v8" stroke="#fff" stroke-width=".6" stroke-dasharray="1 1"/><circle cx="${tx}" cy="${top - 26}" r="2.4" ${C('#e6c23a')}/></g></g>
      ${[[-9, 0], [-4.6, 1], [5, 0], [9.4, 1]].map(([dx, k]) => `<g transform="translate(${tx + dx} ${top - 8}) scale(.2)">${catSit(k ? { c: '#fbfaf6', w: '#fbfaf6', ear: '#f0b4ac', eye: '#3a3230' } : { c: '#f2c84a', m: '#d8a42a', w: '#fbf0d0', ear: '#f0b4ac', eye: '#3a3230' }, { maneki: 1 })}</g>`).join('')}`;
    const lantern = (lx) => { const b = F; return `${groundShade(lx, b + 1, 12, 2)}<rect x="${lx - 8}" y="${b - 6}" width="16" height="6" ${C('#a8a49a')}/><rect x="${lx - 3}" y="${b - 26}" width="6" height="20" ${C('#b2aea4')}/><rect x="${lx - 7}" y="${b - 30}" width="14" height="4" ${C('#a8a49a')}/>
      <rect x="${lx - 6}" y="${b - 42}" width="12" height="12" ${C('#b2aea4')}/><rect x="${lx - 3.4}" y="${b - 39.6}" width="6.8" height="7" ${hc('#5a564e', '#ffd98a')}/><circle class="glow" cx="${lx}" cy="${b - 36}" r="22" fill="url(#glw)"/>
      <path d="M${lx - 11} ${b - 42} L${lx} ${b - 51} L${lx + 11} ${b - 42} Z" ${C('#a8a49a')}/><circle cx="${lx}" cy="${b - 52}" r="2" ${C('#9a968c')}/>`; };
    return `${bank(-1)}${bank(1)}${steps}<rect x="${x - 62}" y="${top - 4}" width="124" height="6" ${C('#bdb9ae')}/><path d="M${x - 62} ${top + 1.6} H${x + 62}" stroke="#2b1c12" stroke-opacity=".16" stroke-width="1.4"/>
      ${hk}${torii}${statue(L, 1)}${statue(R, -1)}${lantern(LANTERN)}`;
  }

  // ---- ねこの会's stall (2026-12-03, spec §2): a folding table under a cream cloth with a paw printed on its front, set out with the goods —
  // the little sign 「ねこの会」 on its stand (a cat's ears on it), a teaser in a cup, a jar of treat sticks, a cardboard box, a bell ball —
  // みお behind it (drawn as the town's people are: castHtml, her hours); by night (18–21) a paper lantern hung from a bamboo pole at its left
  // corner, lit; out of her hours the table packed under a blue sheet tied round, no one there; on a tour none of it (t9's island as it
  // was). Its own layer, in front of her (by its feet), one with the hero and the cats. stallNow: '' (a tour), 'packed', 'open', 'lamp'.
  // 2026-12-03 (R12): the lantern drawn with the open stall, shown lit by nk-lit — at 18:00 in place (lampAt), the island not drawn anew ----
  const stallNow = () => (touring() ? '' : !NK.stallOpen() ? 'packed' : TOWNEV.now() >= 18 ? 'lamp' : 'open');
  function stall() {
    const st = stallNow(); if (!st) return '';
    const { x0, x1, foot, top } = STALL, hem = foot - 8, m = (x0 + x1) / 2, at = (k, y) => `translate(${f(x0 + k)} ${f(top + y)})`;
    const shadow = groundShade(m, foot + 1, (x1 - x0) / 2 + 6, 3), legs = `<path d="M${x0 + 4} ${hem - 2} V${foot} M${x1 - 4} ${hem - 2} V${foot}" ${S('#8a8a92')} stroke-width="2"/>`;
    if (st === 'packed') {   // under its sheet, a rope round it; the goods a lump under it
      const sheet = `M${x0 - 3} ${foot - 1.6} L${x0 - 2} ${top - 1} Q${x0 - 1} ${top - 8} ${x0 + 12} ${top - 9} Q${x0 + 24} ${top - 16} ${x0 + 38} ${top - 12} Q${x0 + 52} ${top - 15} ${x1 - 6} ${top - 8} Q${x1 + 1} ${top - 6} ${x1 + 2} ${top - 1} L${x1 + 3} ${foot - 1.6} Q${m} ${foot + 0.6} ${x0 - 3} ${foot - 1.6} Z`;
      return landProp(370 - foot, `<g class="nk-stall nk-packed">${shadow}<g class="nk-table">${legs}<path d="${sheet}" ${C('#4f78a6')}/><path d="M${x1 - 18} ${top - 10} Q${x1 - 10} ${top + 6} ${x1 - 14} ${foot - 2} H${x1 + 3} L${x1 + 2} ${top - 1} Q${x1 + 1} ${top - 6} ${x1 - 6} ${top - 8} Z" ${shade('.16')}/>
        <path d="M${x0 + 8} ${top - 6} q2 10 -1 ${hem - top + 4} M${x0 + 30} ${top - 12} q-3 14 2 ${hem - top + 8}" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.2"/>
        <path d="M${x0 + 14} ${top - 11} V${foot - 1} M${x1 - 16} ${top - 9} V${foot - 1} M${x0 - 2.4} ${top + 10} Q${m} ${top + 13} ${x1 + 2.4} ${top + 10}" fill="none" ${S('#d8c08a')} stroke-width="1.4"/></g></g>`, null, [x0 - 6, top - 20, x1 + 6, foot + 5]);
    }
    const scallops = Array.from({ length: 10 }, (_, i) => { const a = x1 + 1 - (i * (x1 - x0 + 2)) / 10, b = a - (x1 - x0 + 2) / 10; return `Q${f((a + b) / 2)} ${hem + 3.4} ${f(b)} ${hem}`; }).join(' ');
    const table = `<g class="nk-table">${legs}<path d="M${x0 - 1} ${top} L${x0 + 3} ${top - 4} H${x1 - 3} L${x1 + 1} ${top} Z" ${C('#fbf6ea')}/>
      <path d="M${x0 - 1} ${top} H${x1 + 1} V${hem} ${scallops} Z" ${C('#f1e5cc')}/><path d="M${x1 - 12} ${top} H${x1 + 1} V${hem} Q${x1 - 2.6} ${hem + 3.4} ${x1 - 5.8} ${hem} L${x1 - 12} ${hem} Z" ${shade('.08')}/>
      <path d="M${x0 - 1} ${top + 1.6} H${x1 + 1}" stroke="#2b1c12" stroke-opacity=".12" stroke-width="1.2"/>
      <g transform="translate(${f(m - 6)} ${f((top + hem) / 2 + 2)})" ${C('#e2a493')}><ellipse cx="0" cy="1.2" rx="4.6" ry="3.6"/><circle cx="-4.9" cy="-4" r="1.6"/><circle cx="-1.7" cy="-6.2" r="1.7"/><circle cx="1.7" cy="-6.2" r="1.7"/><circle cx="4.9" cy="-4" r="1.6"/></g></g>`;
    // on it, left to right: the sign (its board with ears, its two feet), the teaser in its cup, the jar of sticks, the box, the ball
    const sign = `<g class="nk-sign" transform="${at(2, -15)}"><path d="M2 11 l-1.4 3.2 M20 11 l1.4 3.2" ${S('#8a6e50')} stroke-width="1.2"/><path d="M1.6 2.6 L3.4 -2 L6.6 1.4 H15.4 L18.6 -2 L20.4 2.6 V11 H1.6 Z" ${C('#fffaf0')} stroke="#5f9a8c" stroke-width=".9"/>
        <text x="11" y="8.9" text-anchor="middle" font-size="5.2" font-weight="800" ${C('#2f5a52')} font-family="'Hiragino Maru Gothic ProN', 'Zen Maru Gothic', 'Hiragino Sans', 'Noto Sans JP', sans-serif">ねこの会</text></g>`;
    const teaser = `<g transform="${at(29, -2)}"><path d="M-0.4 -5 L-3.4 -24" ${S('#e2c79e')} stroke-width="1"/>${[[-5.6, -27.4, -30], [-3.4, -28.6, 0], [-1.4, -27.2, 30]].map(([x, y, a], i) => `<ellipse cx="${x}" cy="${y}" rx="1.4" ry="3.6" transform="rotate(${a} ${x} ${y})" ${C(i === 1 ? '#f6d04a' : '#f08ab0')}/>`).join('')}
        <path d="M-2.8 -6 H2.8 L2.2 0 H-2.2 Z" ${C('#5f9a8c')}/></g>`;
    const jar = `<g transform="${at(36, -2)}">${[['#f0a040', -1.6, -4], ['#e88aa0', 0, 0], ['#5ab0a8', 1.6, 4]].map(([c, x, a]) => `<rect x="${x - 0.7}" y="-12.4" width="1.4" height="9.4" rx=".5" transform="rotate(${a} ${x} -3)" ${C(c)}/>`).join('')}
        <rect x="-3" y="-6" width="6" height="6" rx="1.2" ${C('#d6e8ec')} fill-opacity=".85"/><path d="M-2.2 -5 v4" stroke="#fff" stroke-opacity=".7" stroke-width=".8"/></g>`;
    const box = `<g transform="${at(43, -2)}"><path d="M0 -9 L-2.6 -12.4 L1.4 -12 Z M13 -9 L15.8 -12 L11.8 -12.2 Z" ${C('#d8a86a')}/><rect x="0" y="-9.4" width="13" height="9.4" ${C('#c8955a')}/><path d="M0.6 -9.4 H12.4 L11.6 -7.6 H1.4 Z" ${C('#7a5232')}/>
        <path d="M6.5 -7.6 V0" stroke="#e8d3a8" stroke-width="1.4"/><rect x="0" y="-1.4" width="13" height="1.4" ${shade('.14')}/></g>`;
    const ball = `<g transform="${at(61, -5)}"><circle r="3.4" ${C('#e2574c')}/><path d="M-2.6 -1.6 A3 3 0 0 1 0.4 -3" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".9"/><circle cx="2.4" cy="-3.2" r="1.5" ${C('#e6c23a')}/></g>`;
    const lamp = `<g class="nk-lamp"><path d="M${x0 + 1.5} ${top - 1} V${top - 40} H${x0 + 9} V${top - 37}" fill="none" ${S('#c9b07a')} stroke-width="1.4"/>
        <circle class="glow" cx="${x0 + 9}" cy="${top - 29}" r="20" fill="url(#glw)"/><rect x="${x0 + 6.4}" y="${top - 37}" width="5.2" height="1.6" rx=".6" ${C('#2b2b33')}/>
        <g class="nk-lantern"><path d="M${x0 + 4.6} ${top - 35.4} Q${x0 + 3.4} ${top - 29} ${x0 + 4.6} ${top - 22.6} H${x0 + 13.4} Q${x0 + 14.6} ${top - 29} ${x0 + 13.4} ${top - 35.4} Z" ${hc('#d0453c', '#ff9466')}/>
        <path d="M${x0 + 4.2} ${top - 31.4} H${x0 + 13.8} M${x0 + 4} ${top - 27} H${x0 + 14}" stroke="#7a2a20" stroke-opacity=".35" stroke-width=".7"/><rect x="${x0 + 6.4}" y="${top - 22.8}" width="5.2" height="1.6" rx=".6" ${C('#2b2b33')}/></g></g>`;
    return landProp(370 - foot, `<g class="nk-stall nk-open${st === 'lamp' ? ' nk-lit' : ''}">${shadow}${table}<g class="nk-goods">${sign}${teaser}${jar}${box}${ball}</g>${lamp}</g>`, null, [x0 - 6, top - 44, x1 + 6, foot + 5]);
  }

  // ---- the cats (grown from 湯けむり通り's on ゆかた屋's step): a coat — { c: its colour, m: its stripes (a tabby's), w: its muzzle,
  // chest and paws, p: its patches (a calico's), tux: a tuxedo's white, ear, eye (two: odd eyes) } — and a pose, drawn about the spot
  // under it (y up negative) facing right; the parts that move their own classes (nj-tail, nj-head, nj-eo / nj-ec: eyes open / shut,
  // nj-mo: its mouth open, nj-paw, nj-body), each cat's own [data-fx] round it (fx). 2026-12-02 (嚕貓 v2: each its own look, small but
  // seen on a phone): pSide, the side (as seen) of a patched coat's coloured ear, over the patch of its colour (C8: the calico's black
  // ear sat over its orange patch) — the kitten's on its left, the calico's where its small black patch is drawn, on its right; notch:
  // the side of the ear with a さくら耳's V cut in it, the cat's own right on a tom (だいきち), its own left on a female (ぎん) (C17);
  // hook: だいきち's tail bent at its tip (かぎしっぽ); bob: ミケ's pom-pom bobtail, low behind its haunch (C15)
  const COAT = {
    tora: { c: '#a8865e', m: '#6a4e34', w: '#eee2cc', ear: '#e6a8a0', eye: '#c8a23a', notch: -1, hook: 1 },
    mike: { c: '#fbf7ef', w: '#fbf7ef', p: ['#e8964a', '#3a3230'], ear: '#f0b4ac', eye: '#c8a23a', bob: 1 },
    kuro: { c: '#36323c', w: '#36323c', ear: '#7a6068', eye: '#e8c23a', dark: 1 },
    shiro: { c: '#fbfaf6', w: '#fbfaf6', ear: '#f0b4ac', eye: ['#5aa0d8', '#e8c23a'] },
    chatora: { c: '#eaa452', m: '#c0702a', w: '#fbe8cc', ear: '#f0a8a0', eye: '#9ab83a' },
    hai: { c: '#8e96a2', m: '#747b88', w: '#c4c8d0', ear: '#d0a0a6', eye: '#7ab86a', notch: 1 },
    hachi: { c: '#36323c', w: '#fbfaf6', tux: 1, ear: '#7a6068', eye: '#e8c23a', dark: 1 },
    ko1: { c: '#a89e8c', m: '#6e6454', w: '#efe8dc', ear: '#f0b4ac', eye: '#6a9ad0' },
    ko2: { c: '#fbf7ef', w: '#fbf7ef', p: ['#e8964a', '#3a3230'], ear: '#f0b4ac', eye: '#6a9ad0', pSide: -1 },
    ko3: { c: '#fbfaf6', w: '#fbfaf6', p: ['#9aa0aa'], ear: '#f0b4ac', eye: '#6a9ad0' }
  };
  const ink = (co) => (co.dark ? '#c8c0b4' : '#4a3a2c');   // a face's lines (light on a black cat)
  const OUT = 'stroke="#2b1c12" stroke-opacity=".22" stroke-width=".7"';
  // a head seen from the front (its middle hx, hy; r round): ears pink inside (a coloured one, a notched one: the coat's pSide, notch),
  // the face, its markings, eyes open and shut, nose, ω mouth and an open one, whiskers and a blush. Facing us, it is never mirrored with
  // its body (C8): turned (co.face −1) round its own middle again in nj-hd, so its markings keep their side whichever way the cat goes
  // (NEKO's put turns it as one turns on its way). o: shut (asleep: the shut eyes shown), squint
  function head(co, hx, hy, r, o = {}) {
    const e = Array.isArray(co.eye) ? co.eye : [co.eye, co.eye], k = r / 8.8;
    const P = (x, y) => `${f(hx + x * k)} ${f(hy + y * k)}`, X = (s, pts) => pts.map(([x, y]) => P(-s * x, y));   // a left ear's points on side s (−1 left, 1 right)
    const pe = co.p && (co.p[1] || co.p[0]), ps = co.p ? (co.p[1] ? 1 : -1) : 0, side = co.pSide || ps;   // the coloured ear, over the patch of its colour (as drawn: a small dark one up on the right, a lone one on the left)
    // an ear, its pink and (a notched one) its V cut traced darker (nj-notch), together: the right one flicks whole (nj-ear). The cut is
    // about 4 px deep on a phone however small the head (fix round 1: だいきち's 2.5 px was hardly seen), to below the middle of the ear
    const cut = Math.min(5.2, 3.7 / k), vb = -10.8 + cut;   // the V's depth in the head's own units, where its point is
    const ear = (s) => { const n = co.notch === s, c = side === s && pe ? pe : co.c;
      const d = X(s, n ? [[-8.8, -1], [-9, -11], [-6.8, vb], [-4.9, -10.6], [-2.8, -6.6]] : [[-8.8, -1], [-8.2, -10], [-7.8, -11], [-7, -10.4], [-2.8, -6.6]]);
      return `<g${s > 0 ? ' class="nj-ear"' : ''}><path d="M${d[0]} L${d[1]} ${n ? 'L' : 'Q'}${d[2]} ${n ? 'L' : ''}${d[3]} L${d[4]} Z" ${K(c)} ${OUT}/>`
        + `<path d="M${X(s, n ? [[-7.4, -2.6], [-7.6, -4.6], [-5.6, -4.8]] : [[-7.6, -3.6], [-7.4, -8.2], [-4.6, -6]]).join(' L')} Z" ${K(co.ear)}/>`
        + (n ? `<path class="nj-notch" d="M${d[1]} L${d[2]} L${d[3]}" fill="none" stroke="#2b1c12" stroke-opacity=".3" stroke-width="${f(0.8 * k)}" stroke-linejoin="round"/>` : '') + '</g>'; };
    const face = `<ellipse cx="${f(hx)}" cy="${f(hy)}" rx="${f(8.8 * k)}" ry="${f(7.6 * k)}" ${K(co.c)} ${OUT}/>`;
    let marks = '';
    if (co.m) marks += `<path d="M${P(0, -7.2)} v2.6 M${P(-2.6, -7)} l.7 2.2 M${P(2.6, -7)} l-.7 2.2 M${P(-8.4, -1)} h2.6 M${P(-8.6, 1.4)} h2.4 M${P(8.4, -1)} h-2.6 M${P(8.6, 1.4)} h-2.4" fill="none" ${KS(co.m)} stroke-width="${f(1.1 * k)}" stroke-linecap="round"/>`;
    if (co.p) { const g = `<path d="M${P(-8.6, -2)} Q${P(-8, -7.4)} ${P(-2.4, -7.4)} Q${P(-1.6, -3)} ${P(-4.6, -1.4)} Q${P(-7, 0)} ${P(-8.6, -2)} Z" ${K(co.p[0])}/>${co.p[1] ? `<path d="M${P(1.6, -7.47)} A${f(8.8 * k)} ${f(7.6 * k)} 0 0 1 ${P(8.4, -2.27)} Q${P(6, -1.6)} ${P(4.6, -3.4)} Q${P(3, -4.8)} ${P(1.6, -7.47)} Z" ${K(co.p[1])}/>` : ''}`;
      marks += side === ps ? g : `<g transform="matrix(-1 0 0 1 ${f(2 * hx)} 0)">${g}</g>`; }
    if (co.tux) marks += `<path d="M${P(-3.6, 7.4)} Q${P(-4.6, 0.6)} ${P(0, -3.6)} Q${P(4.6, 0.6)} ${P(3.6, 7.4)} Q${P(0, 8.4)} ${P(-3.6, 7.4)} Z" ${K(co.w)}/>`;
    if (co.w && co.w !== co.c && !co.tux) marks += `<ellipse cx="${f(hx)}" cy="${f(hy + 3.6 * k)}" rx="${f(4.2 * k)}" ry="${f(3 * k)}" ${K(co.w)}/>`;
    const eye = (s, c) => `<ellipse cx="${f(hx + s * 3.3 * k)}" cy="${f(hy - 0.4 * k)}" rx="${f(1.4 * k)}" ry="${f((o.squint ? 0.8 : 1.8) * k)}" ${K(co.stone ? c : '#2a2620')}/>${co.stone ? '' : `<ellipse cx="${f(hx + s * 3.3 * k)}" cy="${f(hy - 0.4 * k)}" rx="${f(0.7 * k)}" ry="${f(1.2 * k)}" ${K(c)} fill-opacity=".55"/><circle cx="${f(hx + s * 3.3 * k + 0.4 * k)}" cy="${f(hy - 1.1 * k)}" r="${f(0.5 * k)}" fill="#fff"/>`}`;
    const open = `<g class="nj-eo"${o.shut ? ' style="opacity:0"' : ''}>${eye(-1, e[0])}${eye(1, e[1])}</g>`;
    const shut = `<path d="M${P(-4.8, 0)} q${f(1.5 * k)} ${f(1.4 * k)} ${f(3 * k)} 0 M${P(1.8, 0)} q${f(1.5 * k)} ${f(1.4 * k)} ${f(3 * k)} 0" fill="none" ${KSX('nj-ec', ink(co), o.shut ? '' : 'opacity:0')} stroke-width="${f(0.9 * k)}"/>`;
    const mouth = `<path d="M${P(-0.9, 2.2)} h${f(1.8 * k)} l${f(-0.9 * k)} ${f(1 * k)} Z" ${K(co.stone ? '#8a867c' : '#d98080')}/><path d="M${P(-1.6, 3.6)} q${f(0.8 * k)} ${f(0.8 * k)} ${f(1.6 * k)} 0 q${f(0.8 * k)} ${f(0.8 * k)} ${f(1.6 * k)} 0" fill="none" ${KSX('nj-mw', ink(co))} stroke-width="${f(0.8 * k)}"/>
      <path d="M${P(-1.6, 3.6)} Q${P(0, 7.4)} ${P(1.6, 3.6)} Z" ${KX('nj-mo', '#b84a4a', 'opacity:0')}/>`;
    const whisk = co.stone ? '' : `<path d="M${P(-6.4, 2)} l${f(-5 * k)} ${f(-1 * k)} M${P(-6.4, 3)} l${f(-5 * k)} ${f(0.8 * k)} M${P(6.4, 2)} l${f(5 * k)} ${f(-1 * k)} M${P(6.4, 3)} l${f(5 * k)} ${f(0.8 * k)}" ${KS(co.dark ? '#a8a098' : '#8a7a66')} stroke-width="${f(0.45 * k)}"/>`;
    const blush = co.stone || co.dark ? '' : `<ellipse cx="${f(hx - 5.6 * k)}" cy="${f(hy + 2.6 * k)}" rx="${f(1.7 * k)}" ry="${f(1 * k)}" fill="#f0a0a0" fill-opacity=".45"/><ellipse cx="${f(hx + 5.6 * k)}" cy="${f(hy + 2.6 * k)}" rx="${f(1.7 * k)}" ry="${f(1 * k)}" fill="#f0a0a0" fill-opacity=".45"/>`;
    return `<g class="nj-hd" data-hx="${f(hx)}"${co.face < 0 ? ` transform="${unturn(hx)}"` : ''}>${ear(-1)}${ear(1)}${face}${marks}${open}${shut}${mouth}${whisk}${blush}</g>`;
  }
  const unturn = (hx) => `matrix(-1 0 0 1 ${f(2 * hx)} 0)`;   // a head turned back round its middle (on a body facing left)
  // stripes across a body (a tabby's), within it: arcs at those x, from its top down a little (an [x, y]: from its own top there)
  const stripes = (co, xs, y, h) => (co.m ? `<path d="${xs.map((x) => { const [sx, sy] = Array.isArray(x) ? x : [x, y]; return `M${f(sx)} ${f(sy)} q1.4 ${f(h / 2)} -.6 ${f(h)}`; }).join(' ')}" fill="none" ${KS(co.m)} stroke-width="1.6" stroke-linecap="round"/>` : '');
  const patches = (co, spots) => (co.p ? spots.map(([x, y, rx, ry], i) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" ${K(co.p[i % co.p.length])}/>`).join('') : '');
  const white = (co) => (co.tux ? '#fbfaf6' : co.w);   // its paws' and chest's white (a tuxedo's its own)
  // a raised paw (its oval: at, its place and size; c, its colour): a black cat's edged light as its face's lines are (dimmed by night as
  // they are), so a paw up over its own black face or body is seen (2026-12-04)
  const upPaw = (co, c, at) => (co.dark && !co.tux ? `<ellipse ${at} ${K(c)}/><ellipse ${at} fill="none" ${KS(ink(co))} stroke-opacity=".5" stroke-width=".7"/>` : `<ellipse ${at} ${K(c)} ${OUT}/>`);
  // ---- its tail true to its coat in every pose (2026-12-04, the yard's cats' day): ミケ's a pom-pom bobtail (C15) at its rump, never a long
  // one — round tufts in its orange, the smaller ones out to side s (1: right of the rump, as sat facing us; −1: left of it, side on facing
  // right), swaying about where it joins it (its numbers written as the sat one's were: ミケ at home drawn as before); だいきち's tip bent
  // (かぎしっぽ: nj-hook) wherever its tail is out ----
  const pom = (co, x, y, s = 1) => { const c = K(co.p ? co.p[0] : co.c), g = (n) => String(Math.round(n * 10) / 10);
    return `<g class="nj-tail nj-bob" style="transform-origin:${s > 0 ? '0%' : '100%'} 50%">${[[0, 0, 3.2], [2.2, -2.2, 2], [2.8, 1.4, 1.9], [-0.8, -2.8, 1.8]].map(([dx, dy, r]) => `<circle cx="${g(x + s * dx)}" cy="${g(y + dy)}" r="${r}" ${c} ${OUT}/>`).join('')}`
      + `<circle cx="${g(x)}" cy="${g(y)}" r="2.6" ${c}/><path d="M${g(x + s * 0.2)} ${g(y - 1.6)} q${g(s * 1.6)} .6 ${g(s * 1.8)} 2.2" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width=".7" stroke-linecap="round"/></g>`; };
  // a point along a cubic c ([x0, y0, x1, y1, x2, y2, x3, y3]) at t (0–1), and its way there (a unit vector)
  const bz = (c, t) => { const u = 1 - t, w = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t];
    const dx = 3 * (u * u * (c[2] - c[0]) + 2 * u * t * (c[4] - c[2]) + t * t * (c[6] - c[4])), dy = 3 * (u * u * (c[3] - c[1]) + 2 * u * t * (c[5] - c[3]) + t * t * (c[7] - c[5])), l = Math.hypot(dx, dy) || 1;
    return [w[0] * c[0] + w[1] * c[2] + w[2] * c[4] + w[3] * c[6], w[0] * c[1] + w[1] * c[3] + w[2] * c[5] + w[3] * c[7], dx / l, dy / l]; };
  // だいきち's bent tip at the end of the tail along c: bend degrees off its way there (clockwise as drawn), hl long; none on another coat
  const hookD = (c, bend, hl = 3.6) => { const [x, y, tx, ty] = bz(c, 1), a = bend * Math.PI / 180; return `M${f(x)} ${f(y)} l${f((tx * Math.cos(a) - ty * Math.sin(a)) * hl)} ${f((tx * Math.sin(a) + ty * Math.cos(a)) * hl)}`; };
  const hookAt = (co, c, bend, hl, w = 3.2) => (co.hook ? `<path d="${hookD(c, bend, hl)}" fill="none" ${KSX('nj-hook', co.c)} stroke-width="${w}" stroke-linecap="round"/>` : '');
  // a tabby's rings across its tail along c, at ts (how far along it); none on another coat
  const rings = (co, c, ts, w = 3.2) => (co.m && ts.length ? `<path d="${ts.map((t) => { const [x, y, tx, ty] = bz(c, t), h = w * 0.42; return `M${f(x - ty * h)} ${f(y + tx * h)} l${f(ty * 2 * h)} ${f(-tx * 2 * h)}`; }).join(' ')}" ${KS(co.m)} stroke-width="1.2"/>` : '');
  // a tail side on along the cubic c from its root to its tip (3.2 wide, round): a tabby's rings at ring, だいきち's tip bent (bend, hl), its
  // edge traced as a body's (edge: lying over its body, where one colour on another would lose it); ミケ's bob at bob ([x, y, side])
  // instead — swaying about origin
  const sideTail = (co, { c, ring = [], bend = 100, hl, bob, origin, w = 3.2, edge }) => { if (co.bob) return pom(co, ...bob);
    const d = `M${f(c[0])} ${f(c[1])} C${c.slice(2).map(f).join(' ')}`;
    return `<g class="nj-tail" style="transform-origin:${origin}">${edge ? `<path d="${d}${co.hook ? ' ' + hookD(c, bend, hl) : ''}" fill="none" stroke="#2b1c12" stroke-opacity=".22" stroke-width="${w + 0.8}" stroke-linecap="round" stroke-linejoin="round"/>` : ''}`
      + `<path d="${d}" fill="none" ${KS(co.c)} stroke-width="${w}" stroke-linecap="round"/>${hookAt(co, c, bend, hl, w)}${rings(co, c, ring, w)}</g>`; };
  // a leg side on (as the walking one's): a short round stroke from its top (x0, y0) down to its foot (x1, y1), a white-tipped oval there —
  // the far one a shade darker (shadeOf), drawn behind its body
  const shadeOf = (co) => mixHex(co.c, '#2b1c12', 0.22);
  const limb = (co, x0, y0, x1, y1, far) => `<path d="M${x0} ${y0} L${x1} ${y1}" fill="none" ${KS(far ? shadeOf(co) : co.c)} stroke-width="2.6" stroke-linecap="round"/><ellipse cx="${f(x1 + 0.6)}" cy="${f(y1 + 0.6)}" rx="1.7" ry="1" ${K(white(co))} ${OUT}/>`;
  // sitting up, facing us (as the harbour's cat sits): its tail curled up at its side (nj-tail, swaying; だいきち's tip bent) — a bobtail's
  // pom-pom low behind its haunch instead (co.bob); o.groom: a paw up at its mouth (nj-paw), eyes shut, licking; o.bat: a paw raised to
  // swipe; o.maneki: a little beckoning figure (the shrine's)
  function catSit(co, o = {}) {
    const tc = [8, -2.4, 15.6, -2.4, 18.6, -8.6, 15.4, -15];
    const tail = co.bob ? pom(co, 10.4, -3.4)
      : `<g class="nj-tail" style="transform-origin:0% 100%"><path d="M8 -2.4 C15.6 -2.4 18.6 -8.6 15.4 -15" fill="none" ${KS(co.c)} stroke-width="3.2" stroke-linecap="round"/>${hookAt(co, tc, 115)}${co.m ? `<path d="M15.6 -6 l2.4 .4 M16.6 -10 l2.4 -.4" ${KS(co.m)} stroke-width="1.2"/>` : ''}${co.p ? `<path d="M17.4 -9.4 C17.8 -11.6 17 -13.6 15.4 -15" fill="none" ${KS(co.p[co.p.length - 1])} stroke-width="3.2" stroke-linecap="round"/>` : ''}</g>`;
    const body = `<path d="M-9 0 C-11 -8 -8.4 -16.4 0 -17 C8.4 -16.4 11 -8 9 0 Z" ${K(co.c)} ${OUT}/>${patches(co, [[5, -11, 3.6, 4.4], [-5.6, -6, 2.8, 3.4]])}${co.m ? `<path d="M-7.4 -9 q2 1 3 4 M7.4 -9 q-2 1 -3 4 M-8.4 -4 q2 .6 2.6 2.6 M8.4 -4 q-2 .6 -2.6 2.6" fill="none" ${KS(co.m)} stroke-width="1.2"/>` : ''}
      <path d="M-4.4 -15 Q0 -9.6 4.4 -15 Q3.4 -6 0 -4 Q-3.4 -6 -4.4 -15 Z" ${K(co.tux ? '#fbfaf6' : co.w)}/>`;
    const paws = `<ellipse cx="-3.7" cy="-1.3" rx="2.8" ry="1.6" ${K(co.tux ? '#fbfaf6' : co.w)} ${OUT}/>${o.groom || o.bat ? '' : `<ellipse cx="3.7" cy="-1.3" rx="2.8" ry="1.6" ${K(co.tux ? '#fbfaf6' : co.w)} ${OUT}/>`}`;
    const up = o.groom ? `<g class="nj-paw"><path d="M4 -9 Q6 -14 3.4 -19.6" fill="none" ${KS(co.c)} stroke-width="3.4" stroke-linecap="round"/>${upPaw(co, co.w, 'cx="3" cy="-20.4" rx="2.2" ry="1.6"')}</g>`
      : o.bat ? `<g class="nj-paw"><path d="M4 -9 Q9 -12 11 -17" fill="none" ${KS(co.c)} stroke-width="3.2" stroke-linecap="round"/>${upPaw(co, co.w, 'cx="11.4" cy="-17.8" rx="2" ry="1.6"')}</g>` : '';
    if (o.maneki) return `<path d="M-9 0 C-11 -8 -8.4 -16.4 0 -17 C8.4 -16.4 11 -8 9 0 Z" ${K(co.c)} ${OUT}/>${head(co, 0, -23, 8.8, { squint: 1 })}<path d="M6 -10 Q10 -16 8 -22" fill="none" ${KS(co.c)} stroke-width="3.4" stroke-linecap="round"/><circle cx="0" cy="-14" r="2" ${K('#e6c23a')}/>`;
    return `<ellipse cx="1" cy=".6" rx="13" ry="1.8" ${shade('.14')}/>${tail}<g class="nj-body">${body}${paws}</g><g class="nj-head">${head(co, 0, -23, 8.8, { shut: o.shut || o.groom })}${o.groom ? `<path d="M1 -19.4 q.8 1.6 1.8 0" ${KX('nj-lick', '#e87a8a')}/>` : ''}</g>${up}`;
  }
  // curled up asleep (on the crates, on a roof, on the ground): its body round, its head down on its paws at the front, the tail round its
  // front — a hook tail (co.hook: だいきち up on the crates, its own pose) hung over the edge, its tip bent; on flat ground (o.ground: PLAIN's,
  // 2026-12-04 — it hung 10 below its feet, into the lawn) laid round its front as any, its tip bent there; a bob (ミケ) at its rump
  function catCurl(co, o = {}) {
    const lay = [13, -4, 17, 1, 8.4, 2.4, -1.4, 1.6];
    const tail = co.bob ? pom(co, 13.8, -3.6)
      : co.hook && !o.ground ? `<g class="nj-tail" style="transform-origin:0% 0%"><path d="M11.4 -3.6 C16.4 -3.6 17.6 1 17 7.2" fill="none" ${KS(co.c)} stroke-width="3.2" stroke-linecap="round"/><path d="M17 7.2 L13 10.6" fill="none" ${KSX('nj-hook', co.c)} stroke-width="3.2" stroke-linecap="round"/>${co.m ? `<path d="M15.4 -2.4 l1.2 2.2 M17.6 2.4 l-2.4 .6" ${KS(co.m)} stroke-width="1.2"/>` : ''}</g>`
      : co.hook ? sideTail(co, { c: lay, ring: [0.36, 0.7], bend: 75, origin: '85% 0%', edge: 1 })
      : `<g class="nj-tail" style="transform-origin:85% 0%"><path d="M13 -4 C17 1 6 2.6 -6 1" fill="none" ${KS(co.c)} stroke-width="3.2" stroke-linecap="round"/>${co.m ? `<path d="M10 1.4 l1 -2.4 M4 2 l.6 -2.4" ${KS(co.m)} stroke-width="1.2"/>` : ''}</g>`;
    return `<ellipse cx="0" cy=".4" rx="15" ry="2" ${shade('.14')}/><g class="nj-body"><ellipse cx="1" cy="-6.6" rx="13.4" ry="7" ${K(co.c)} ${OUT}/>${stripes(co, [-2, 3, 8], -13, 6)}${patches(co, [[4, -9, 4.6, 3], [-3, -5, 3, 2.4]])}${co.tux ? `<path d="M-8 -1 Q-4 -5 2 -1 Z" ${K('#fbfaf6')}/>` : ''}</g>
      ${tail}
      <g class="nj-head">${head(co, -9.4, -8.6, 6.2, { shut: 1 })}</g><ellipse cx="-11" cy="-1.6" rx="3" ry="1.6" ${K(co.tux ? '#fbfaf6' : co.w)} ${OUT}/><path d="M-16 -20 h3 l-3 3.4 h3" fill="none" ${KSX('nj-zz', '#7a8aa8', 'opacity:0')} stroke-width=".9"/>`;
  }
  // stretching (伸び), side on: front legs out along the ground, chest down, rump and tail up; eyes screwed up
  function catStretch(co) {
    const tc = [-12, -17, -17, -24, -20, -30, -14, -36];
    return `<ellipse cx="2" cy=".4" rx="18" ry="1.8" ${shade('.14')}/>${co.bob ? pom(co, -12.8, -16.4, -1) : `<g class="nj-tail" style="transform-origin:100% 100%"><path d="M-12 -17 C-17 -24 -20 -30 -14 -36" fill="none" ${KS(co.c)} stroke-width="3.2" stroke-linecap="round"/>${hookAt(co, tc, 105)}${rings(co, tc, [0.4, 0.72])}</g>`}
      <g class="nj-body"><path d="M-14 0 V-8 C-15 -15 -12 -19 -6 -18 C2 -16 6 -9 12 -6 L19 -1.6 L19 0 H13 L9 -3 C4 -4 -2 -5 -6 -6 L-8 0 Z" ${K(co.c)} ${OUT}/>${stripes(co, [[-9.6, -17.6], [-5.2, -17.8], [-1.4, -16.2]], 0, 5)}${patches(co, [[-9.4, -12.4, 3, 2.6], [-1.4, -11.4, 2.8, 1.9]])}
        <path d="M12 -2 h8 M-14 -1 h5" ${KS(co.w)} stroke-width="2.4" stroke-linecap="round"/></g>
      <g class="nj-head">${head(co, 13, -10.6, 6.6, { squint: 1 })}</g>`;
  }
  // lying on its back in the sun (へそ天), side on: its belly up, its paws curled in the air (nj-paw), its head turned on its side at the
  // right (ears to the right, the face to us, eyes shut), its tail out along the ground to the left
  function catBelly(co) {
    const paw = (d, x, y) => `<path d="${d}" fill="none" ${KS(co.c)} stroke-width="3.6" stroke-linecap="round"/><circle cx="${x}" cy="${y}" r="2.1" ${K(co.w)} ${OUT}/>`, tc = [-12, -3, -18, -2, -22, -4, -26, -1];
    return `<ellipse cx="0" cy=".4" rx="18" ry="2" ${shade('.14')}/>${co.bob ? pom(co, -12.6, -4.4, -1) : `<g class="nj-tail" style="transform-origin:100% 50%"><path d="M-12 -3 C-18 -2 -22 -4 -26 -1" fill="none" ${KS(co.c)} stroke-width="3.2" stroke-linecap="round"/>${hookAt(co, tc, 120)}${co.m ? `<path d="M-17 -4.6 l.4 2.6 M-21.6 -4.2 l.4 2.4" ${KS(co.m)} stroke-width="1.2"/>` : ''}</g>`}
      <g class="nj-body"><ellipse cx="0" cy="-6" rx="13.4" ry="6.6" ${K(co.c)} ${OUT}/>${patches(co, [[-6, -3.4, 3.4, 2], [4.6, -2.6, 2.6, 1.6]])}<path d="M-10.6 -8.4 Q0 -14.4 10.6 -8.4 Q0 -5.2 -10.6 -8.4 Z" ${K(co.w)}/>${co.m ? `<path d="M-6 -1.2 q1 -2.6 0 -4.4 M-1 -.6 q1 -2.6 0 -4.6 M4 -1 q1 -2.4 0 -4.2" fill="none" ${KS(co.m)} stroke-width="1.5" stroke-linecap="round"/>` : ''}</g>
      <g class="nj-paw">${paw('M-7 -11 Q-9 -16 -6 -18.6', -6, -19)}${paw('M-3 -12.4 Q-3 -17 0 -18.4', 0, -18.8)}${paw('M5 -12.4 Q7 -17 10 -17', 10.4, -17)}${paw('M8.6 -10.6 Q12 -13 14 -11', 14.4, -10.8)}</g>
      <g transform="rotate(72 16 -6.6)"><g class="nj-head">${head(co, 16, -6.6, 6.6, { shut: 1 })}</g></g>`;
  }
  // crouched to pounce, side on: low, rump up a little, ears forward, eyes wide; the tail out behind, twitching
  function catCrouch(co) {
    const tc = [-9, -6, -14, -7, -17, -10, -19, -8];
    return `<ellipse cx="0" cy=".4" rx="12" ry="1.6" ${shade('.14')}/>${co.bob ? pom(co, -10.2, -5.6, -1) : `<g class="nj-tail" style="transform-origin:100% 100%"><path d="M-9 -6 C-14 -7 -17 -10 -19 -8" fill="none" ${KS(co.c)} stroke-width="2.8" stroke-linecap="round"/>${hookAt(co, tc, -120, 3.4, 2.8)}${rings(co, tc, [0.4, 0.75], 2.8)}</g>`}
      <g class="nj-body"><path d="M-10 0 V-5 C-10 -10 -4 -11 2 -9 C6 -8 8 -6 9 -3 L9 0 H5 L3 -2 H-4 L-6 0 Z" ${K(co.c)} ${OUT}/>${patches(co, [[-4, -8, 3.4, 2], [2, -7, 2.6, 1.8]])}${stripes(co, [[-6.4, -9.6], [-2.2, -10.2]], 0, 4)}</g>
      <g class="nj-head">${head(co, 9.6, -8, 6.4)}</g>`;
  }
  // a kitten on its side playing with a bit of rope (nj-paw batting at it)
  function catRoll(co) {
    const tc = [-9, -3, -13, -2, -15, -5, -17, -3];
    return `<ellipse cx="0" cy=".4" rx="12" ry="1.6" ${shade('.14')}/>${co.bob ? pom(co, -10, -4.2, -1) : `<g class="nj-tail" style="transform-origin:100% 50%"><path d="M-9 -3 C-13 -2 -15 -5 -17 -3" fill="none" ${KS(co.c)} stroke-width="2.6" stroke-linecap="round"/>${hookAt(co, tc, 115, 3.2, 2.6)}${rings(co, tc, [0.5], 2.6)}</g>`}
      <g class="nj-body"><ellipse cx="-1" cy="-4.6" rx="9.4" ry="4.8" ${K(co.c)} ${OUT}/>${patches(co, [[-3, -6, 3.4, 2.4], [3, -3.6, 2.4, 1.8]])}${stripes(co, [[-6, -8.4], [-2, -9.2], [2, -9]], 0, 3.4)}</g>
      <g class="nj-paw"><path d="M3 -8 l2 -5 M6 -7 l4 -4" ${KS(co.c)} stroke-width="2.4" stroke-linecap="round"/><path d="M5 -13.6 Q12 -18 16 -12" fill="none" ${KS('#e6c23a')} stroke-width="1.4"/></g>
      <g class="nj-head">${head(co, 9.4, -6.6, 6, { squint: 1 })}</g>`;
  }
  // a kitten sat up batting at a float hung off the net — the float the island's (FLOAT: there whether it is or not; 2026-12-02, B13:
  // it went with the kitten as it walked off), swung as it is hit (NEKO: nj-swing as the kitten's nj-bat begins)
  const catBat = (co) => catSit(co, { bat: 1 });
  const FLOAT = (() => { const [x, y, k] = CAT_AT.ko1; return [x + 14 * k, y - 34 * k, k]; })();   // where its cord hangs from, how big
  const float = () => { const [x, y, k] = FLOAT; return `<g class="nj-float"><path d="M${f(x)} ${f(y)} V${f(y + 12 * k)}" ${S('#c9b48a')} stroke-width="${f(0.8 * k)}"/><ellipse cx="${f(x)}" cy="${f(y + 14.4 * k)}" rx="${f(3.4 * k)}" ry="${f(2.6 * k)}" ${C('#f08a3a')}/></g>`; };
  // walking over to another spot (2026-12-02), side on: its body level, its head up at the front, its tail up behind; its legs stepping in
  // diagonal pairs (nj-leg, nj-leg2: css), the far two a shade darker, behind its body
  function catWalk(co) {
    const leg = (x, far, two) => `<g class="nj-leg${two ? ' nj-leg2' : ''}"><path d="M${x} -7.4 V-1.6" fill="none" ${KS(far ? mixHex(co.c, '#2b1c12', 0.22) : co.c)} stroke-width="2.6" stroke-linecap="round"/><ellipse cx="${x + 0.6}" cy="-1" rx="1.7" ry="1" ${K(co.w)} ${OUT}/></g>`;
    const tc = [-10.6, -11, -16, -12.6, -18.6, -18, -16, -24];
    return `<ellipse cx="1" cy=".4" rx="14" ry="1.6" ${shade('.14')}/>${co.bob ? pom(co, -11.4, -10.6, -1) : `<g class="nj-tail" style="transform-origin:100% 100%"><path d="M-10.6 -11 C-16 -12.6 -18.6 -18 -16 -24" fill="none" ${KS(co.c)} stroke-width="3" stroke-linecap="round"/>${hookAt(co, tc, 105, 3.6, 3)}${co.m ? `<path d="M-15.6 -12.5 l1.9 -1.8 M-18.2 -17.9 l2.6 -.4" ${KS(co.m)} stroke-width="1.2"/>` : ''}</g>`}
      ${leg(-4.6, 1, 1)}${leg(8.6, 1, 0)}<g class="nj-body"><path d="M-11.4 -8.6 C-12 -13.4 -6.4 -15.4 0 -15 C6 -14.6 10.4 -13 11.4 -9.4 C11.8 -6.4 8.4 -5.4 2 -5.6 C-4 -5.4 -10.6 -5 -11.4 -8.6 Z" ${K(co.c)} ${OUT}/>${stripes(co, [-6, -2, 2], -14.6, 5)}${patches(co, [[-5, -11, 4, 2.8], [4, -12, 3, 2]])}${co.w !== co.c ? `<path d="M6 -6.2 Q10 -6.4 11.2 -9.6 Q9 -8.4 6 -8.6 Z" ${K(co.w)}/>` : ''}</g>${leg(-7.6, 0, 0)}${leg(5.6, 0, 1)}
      <g class="nj-head">${head(co, 12.4, -17.4, 6.4)}</g>`;
  }
  // ---- 2026-12-04 (the yard's cats' day): four more, side on and facing right as the others, each in its coat (its stripes and patches on
  // its body, its tail as its coat has it: sideTail) ----
  // 香箱座り: a low round loaf, its paws tucked away under it (only a little white at its chest), its head up at the front facing us, eyes
  // half shut and content; its tail along its near side round to its front, its edge traced over the body (a bob: at its rump)
  function catLoaf(co) {
    const tc = [-12.6, -3, -15.2, 2.2, -4, 1.4, 5, -0.2];
    return `<ellipse cx="-1" cy=".4" rx="15" ry="2" ${shade('.14')}/>
      <g class="nj-body"><path d="M-14.4 0 C-15.8 -7 -11.6 -13.6 -3 -14 C5 -14.4 10.2 -10.6 10.6 -5 C10.8 -2 9.6 0 8 0 Z" ${K(co.c)} ${OUT}/>${stripes(co, [[-9.6, -11.4], [-5, -13.2], [-0.4, -13.8]], 0, 5)}${patches(co, [[-2.6, -9.8, 4.4, 2.8], [-10.2, -5.4, 2.6, 2.4]])}${co.w !== co.c || co.tux ? `<path d="M6.2 -6.8 Q9.8 -7.2 10.4 -4 Q8.2 -3.4 6.2 -5 Z" ${K(white(co))}/>` : ''}</g>
      ${sideTail(co, { c: tc, ring: [0.42, 0.68], bend: -100, bob: [-13.6, -4, -1], origin: '0% 0%', edge: 1 })}
      <g class="nj-head">${head(co, 8.6, -12.6, 6.8, { squint: 1 })}</g>`;
  }
  // scratching an ear with a hind foot (後腳抓癢): sat on its haunch side on, its front legs straight down, its near hind leg up from the
  // back of its haunch, the foot at its ear (nj-hind; clear of its back, so seen on a black cat too), its head tilted into it with its eyes
  // shut; its tail out behind along the ground
  function catScratch(co) {
    const tc = [-10.4, -2, -15, -1.2, -19, -1.4, -21.4, -3.8], hx = 3.8, hy = -17.6;
    return `<ellipse cx="-2" cy=".4" rx="13" ry="1.8" ${shade('.14')}/>${sideTail(co, { c: tc, ring: [0.42, 0.72], bend: 100, bob: [-10.8, -3.4, -1], origin: '100% 100%' })}${limb(co, 6, -8.6, 6.2, -1.6, 1)}
      <g class="nj-body"><path d="M-10 0 C-12 -5 -9.4 -10.6 -4 -12.6 C0.4 -14.2 6.2 -13.4 7.2 -8.4 C7.8 -5 7.2 -2 6.6 0 Z" ${K(co.c)} ${OUT}/>${stripes(co, [[-5.6, -12], [-1.6, -13.4]], 0, 4)}${patches(co, [[0.4, -9.4, 3, 2.4], [-7.2, -8.4, 2, 1.6]])}
        <ellipse cx="-5.4" cy="-4.8" rx="5.6" ry="4.6" ${K(co.c)} ${OUT}/>${co.m ? `<path d="M-8.4 -8.2 q1.6 1 1.8 3.2 M-4.6 -9.2 q1.4 1 1.4 3" fill="none" ${KS(co.m)} stroke-width="1.4" stroke-linecap="round"/>` : ''}${co.w !== co.c || co.tux ? `<path d="M4.4 -11 Q7.6 -10.6 7.2 -6.6 Q5.4 -7.6 4.4 -11 Z" ${K(white(co))}/>` : ''}</g>
      ${limb(co, 3.4, -8.2, 3.4, -1.6, 0)}<g transform="rotate(-18 ${hx} ${hy})"><g class="nj-head">${head(co, hx, hy, 7, { shut: 1 })}</g></g>
      <g class="nj-hind"><path d="M-9.4 -7.6 Q-9.8 -13.6 -6.8 -18.6" fill="none" ${KS(co.c)} stroke-width="2.8" stroke-linecap="round"/>${upPaw(co, white(co), 'cx="-6.2" cy="-19.6" rx="2.1" ry="1.4" transform="rotate(-50 -6.2 -19.6)"')}</g>`;
  }
  // drinking at the water's edge (喝水): crouched low side on, its front lower — its rump up behind, its back sloping down to its shoulders,
  // its front legs down to the edge — its head down and forward at the front, eyes half shut, the tip of a small pink tongue at its mouth
  // (nj-tongue); its tail low behind
  function catDrink(co) {
    const tc = [-10.8, -6, -15.4, -5, -18.8, -1.8, -22.8, -2.6], hx = 11.6, hy = -5.6, r = 6, k = r / 8.8, P = (x, y) => `${f(hx + x * k)} ${f(hy + y * k)}`;
    return `<ellipse cx="0" cy=".4" rx="14" ry="1.6" ${shade('.14')}/>${sideTail(co, { c: tc, ring: [0.42, 0.72], bend: -105, bob: [-11.8, -7.2, -1], origin: '100% 50%' })}${limb(co, 5.6, -5.4, 8.6, -1.6, 1)}
      <g class="nj-body"><path d="M-12.2 -1.4 C-14 -8.4 -10.6 -13.8 -5 -13.4 C0 -13 4.4 -10.4 7.4 -7 C8.8 -5.2 8 -2.4 6 -1.8 L-4 -1.2 Z" ${K(co.c)} ${OUT}/>${stripes(co, [[-9, -12.4], [-4.6, -13.2], [-0.4, -12.2]], 0, 4.4)}${patches(co, [[-2.8, -9.4, 3.6, 2.4], [-9, -5, 2.6, 2]])}
        <ellipse cx="-7.4" cy="-4.8" rx="5" ry="4.4" ${K(co.c)} ${OUT}/></g>${limb(co, -6, -2.6, -4, -1.4, 0)}
      ${limb(co, 3.4, -5.4, 6, -1.6, 0)}<g class="nj-head">${head(co, hx, hy, r, { squint: 1 })}<path d="M${P(-1, 5.4)} Q${P(-1.2, 9.2)} ${P(0, 9.4)} Q${P(1.2, 9.2)} ${P(1, 5.4)} Z" ${KX('nj-tongue', '#e87a8a')}/></g>`;
  }
  // clawing a tree (磨爪): up on its hind legs side on, stretched up and leaning right, its head up between its shoulders, both front legs
  // up and right past it, the paws high on a trunk just right of it (nj-paw, each its own); its tail hanging down behind
  function catClaw(co) {
    const tc = [-5.8, -6.4, -11, -6.2, -12.8, -2.6, -12.2, 1];
    // a front leg up the trunk (nj-paw): thick at its shoulder, a little thinner to its paw, the paw's white pads against the bark — the
    // near one dragged down half a beat after the far (css nj-claw)
    const arm = (x0, y0, x1, y1, far) => { const c = KS(far ? shadeOf(co) : co.c), mx = x0 + (x1 - x0) * 0.45, my = y0 + (y1 - y0) * 0.45;
      return `<g class="nj-paw"${far ? '' : ' style="animation-delay:-.45s"'}><path d="M${x0} ${y0} L${f(mx)} ${f(my)}" fill="none" ${c} stroke-width="${far ? 3.6 : 4}" stroke-linecap="round"/><path d="M${x0} ${y0} L${x1} ${y1}" fill="none" ${c} stroke-width="${far ? 2.8 : 3}" stroke-linecap="round"/>`
        + `<ellipse cx="${f(x1 + 0.5)}" cy="${f(y1 - 0.5)}" rx="2" ry="1.4" transform="rotate(-55 ${f(x1 + 0.5)} ${f(y1 - 0.5)})" ${K(white(co))} ${OUT}/></g>`; };
    return `<ellipse cx="-1" cy=".4" rx="11" ry="1.6" ${shade('.14')}/>${sideTail(co, { c: tc, ring: [0.4, 0.7], bend: -100, bob: [-9.6, -5, -1], origin: '100% 0%' })}${arm(5.4, -26.6, 11.8, -39.4, 1)}${limb(co, -4.6, -4.6, -5, -1.4, 1)}
      <g class="nj-body"><path d="M-8.4 -0.8 C-11.2 -7.4 -8.8 -17.6 -2.6 -22.6 C1.4 -25.8 8 -24.8 8.4 -20 C8.8 -14.6 6 -6.6 3.2 -0.8 Z" ${K(co.c)} ${OUT}/>${stripes(co, [[-7.6, -12.4], [-5, -17], [-1.6, -20.6]], 0, 4)}${patches(co, [[-1.4, -13.6, 3, 3.6], [-4.2, -16.8, 1.8, 2.2]])}
        <ellipse cx="-3.2" cy="-5.2" rx="5" ry="5" ${K(co.c)} ${OUT}/>${co.w !== co.c || co.tux ? `<path d="M5.6 -21.6 Q8.6 -16 5.8 -9.6 Q4.4 -15.6 5.6 -21.6 Z" ${K(white(co))}/>` : ''}</g>${limb(co, -1.6, -3.4, -0.4, -1.4, 0)}
      <g class="nj-head">${head(co, 1.6, -26.6, 7)}</g>${arm(8, -23.4, 13.8, -33.4, 0)}`;
  }
  const POSE = { tora: catCurl, mike: catSit, kuro: catStretch, shiro: (co) => catSit(co, { groom: 1 }), chatora: catBelly, hai: catSit, hachi: catCurl, ko1: catBat, ko2: catCrouch, ko3: catRoll };
  // away from home (spec §4): sat, curled up asleep (on the ground: だいきち's tail laid round it), on its way; and (2026-12-04, the yard's
  // cats' day) the island's own poses, each cat's — washing (groom), stretching, belly up, crouched (crouch), batting a rope on its side
  // (romp), a paw raised to swipe — and the four drawn for it: 香箱座り (loaf), a hind foot at an ear (scratch), drinking, clawing a tree
  const PLAIN = { sit: catSit, curl: (co) => catCurl(co, { ground: 1 }), walk: catWalk, groom: (co) => catSit(co, { groom: 1 }), stretch: catStretch, belly: catBelly,
    crouch: catCrouch, romp: catRoll, swipe: catBat, loaf: catLoaf, scratch: catScratch, drink: catDrink, claw: catClaw };
  const FX = (id) => 'nj' + id[0].toUpperCase() + id.slice(1);   // its moving part's name (PLACE_USE fx)
  // the cats on the ground before the walk's top (they stroll about); the island's nine one can stroke, each a layer of its own (drawn over
  // whoever stands behind them) — the six and the three up on a thing, who come down to the hero by their bond (2026-12-03, spec §8) — one
  // adopted gone from the island (§8.2); the tuxedo on the roof in the island's own drawing
  const GROUND_CATS = ['kuro', 'shiro', 'chatora', 'ko1', 'ko2', 'ko3'], ISLE = ['tora', 'mike', 'kuro', 'shiro', 'chatora', 'hai', 'ko1', 'ko2', 'ko3'];
  const here = () => ISLE.filter((id) => !NK.adopted(id));
  // where each of them is now and how: { x, y, pose (home: its own; sit, curl, walk), face, walk (on its way: its path) } — put at a spot
  // of its own as the island is drawn (settle), moved by its strolls (mount); the others at home till they come down to the hero (NEKOBOND)
  let at = {}, seeded = '';   // seeded: the band, the day and the tour the cats were last put at their spots for
  const busy = new Set();   // with the hero (NEKOBOND: greeting him, following him): out of the strolls and doings, kept where it is as the island is drawn anew
  const where = (id) => (at[id] ? [at[id].x, at[id].y] : CAT_AT[id].slice(0, 2));
  // the spot each on the ground has as the island is drawn: home while a tour is there (its lines name them where they are drawn: the one
  // asleep on the blue crate, the black one stretching); else picked by the hour's band (6–10, 10–14, 14–18, 18–6) and the day (a night's,
  // the day it began), seeded. Drawn anew in the band, the day and the tour it was last put for (2026-12-03, R12: みお's 10:00 and 21:00
  // redraws teleported the cats that had strolled), each stays where it is — one on its way at its way's end, sat down; in another band one
  // with the hero (busy) stays all the same (2026-12-03)
  const halted = (a) => { if (a.walk) { [a.x, a.y] = a.walk.end; a.walk = null; } if (a.pose === 'walk') a.pose = 'sit'; return a; };   // (left on its way: halt)
  const when = () => { const h = TOWNEV.now(), d = new Date(TOWNEV.today()); if (h < 6) d.setDate(d.getDate() - 1);
    return { band: h >= 6 && h < 10 ? 0 : h >= 10 && h < 14 ? 1 : h >= 14 && h < 18 ? 2 : 3, day: `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}` }; };
  const spotOf = (id, { band, day }) => { let s = 2166136261; for (const ch of `${id} ${band} ${day}`) s = Math.imul(s ^ ch.charCodeAt(0), 16777619); return SPOTS[id][(s >>> 0) % 3]; };   // FNV-1a
  // (fix round 1: one of the three left off its thing and nobody's — its way home cut short — drawn home again in its own pose; an
  // adopted cat held to no spot, nowhere on the island)
  function settle() {
    const w = when(), toured = CRUISE.bound('nekojima'), key = `${w.band} ${w.day} ${toured ? 'tour' : ''}`, gone = (id) => NK.adopted(id) && delete at[id];
    if (key === seeded && GROUND_CATS.every((id) => at[id] || NK.adopted(id))) { Object.values(at).forEach(halted); Object.keys(at).forEach((id) => { if (!gone(id) && offPerch(id)) delete at[id]; }); return; }
    seeded = key; at = toured ? {} : Object.fromEntries([...busy].filter((id) => at[id] && !NK.adopted(id)).map((id) => [id, halted(at[id])]));
    GROUND_CATS.forEach((id) => { if (at[id] || NK.adopted(id)) return; const [x, y, pose, face] = toured ? SPOTS[id][0] : spotOf(id, w); at[id] = { x, y, pose, face, walk: null }; });
  }
  const offPerch = (id) => Boolean(UP[id] && at[id]) && !busy.has(id) && at[id].pose !== 'home';   // one of the three off its thing, nobody's now
  const look = (id) => at[id] || { x: CAT_AT[id][0], y: CAT_AT[id][1], pose: 'home', face: CAT_AT[id][3] };
  // how big it is drawn: its own size; one of the three come down off its thing, as big as on the quay by the time it is down (UP)
  const size = (id, a = look(id)) => { const u = UP[id], k = CAT_AT[id][2]; if (!u || a.pose === 'home') return k; const y0 = CAT_AT[id][1], y1 = u.way[u.way.length - 1][1]; return k + (u.k - k) * Math.max(0, Math.min(1, (a.y - y0) / (y1 - y0))); };
  const placed = (id, a) => `translate(${f(a.x)} ${f(a.y)}) scale(${f(size(id, a) * a.face)} ${f(size(id, a))})`;
  const onFoot = (id) => (UP[id] ? UP[id].k : CAT_AT[id][2]);   // its size on the ground (the three come down off their things: UP) — the ride home, the yard (YCATS)
  const art = (id, pose, face = CAT_AT[id][3]) => (pose === 'home' ? POSE[id] : PLAIN[pose])(Object.assign({ face }, COAT[id]));   // facing left: its head turned back (head)
  // a cat where it is: its [data-fx] (what a tap sets moving), inside it the cat placed (nj-cat: moved whole — rolled over, walked off;
  // with its pose: nj-home in its own, nj-sit, nj-curl, nj-walk away from it, nj-asleep too where its own is curled up asleep (the tabby
  // on the crates, the tuxedo on the roof) — what its doings do goes by it, css)
  const catCls = (id, pose) => `nj-cat nj-${pose}${pose === 'home' && POSE[id] === catCurl ? ' nj-asleep' : ''}`;
  function cat(id) {
    const a = look(id);
    return `<g data-fx="${FX(id)}"><g transform="${placed(id, a)}"><g class="${catCls(id, a.pose)}">${art(id, a.pose, a.face)}</g></g></g>`;
  }
  const catBox = (id) => { const [x, y] = where(id), k = size(id), w = 26 * k, h = 40 * k; return [x - w, y - h, x + w, y + 4]; };   // where it is now

  // ---- the ground: old concrete all along — the quay's edge and its joints, cracks, weeds at the walls' feet ----
  function ground() {
    const joints = [150, 300, 450].map((x) => `M${x} ${F + 2} L${x - 12} 370`).join(' ');
    return `<rect x="-20" y="${F}" width="1240" height="134" ${C('#cec7b9')}/><path d="M${WALL.x1} ${F + 1} H1220" stroke="#2b1c12" stroke-opacity=".06" stroke-width="3"/>
      <path d="M-20 ${F + 2} H${WALL.x0}" ${S('#9a958a')} stroke-width="4"/><path d="${joints}" ${S('#b4aea2')} stroke-width="1"/><path d="M60 ${F + 40} l14 10 l-4 12 l10 9 M896 ${F + 96} l-10 12 l6 14" fill="none" stroke="#2b1c12" stroke-opacity=".12" stroke-width="1"/>
      ${[[WALL.x0 + 6, F + 1], [STEPS.x - 70, F + 1], [STEPS.x + 64, F + 1], [HOUSES[0].x - 4, F + 1], [HOUSES[2].x + 60, F + 1]].map(([x, y]) => `<path d="M${x} ${y} q2 -9 4 -2 M${x + 4} ${y} q3 -7 5 0 M${x + 8} ${y} q1 -6 3 0" fill="none" ${S('#7f9d6c')} stroke-width="1.6"/>`).join('')}
      <rect x="-20" y="${F}" width="1240" height="134" fill="#fff" style="opacity:calc(.05 * var(--day))"/>`;
  }
  // gulls over the sea (as the deck's: a beat of the wings, a long glide about) — by day only, as their cries (css nj-gulls: by the light;
  // 2026-12-02, A11: they flew over the island at night)
  const gull = (x, y, k) => `<g transform="translate(${x} ${y})"><g class="fx-gull" style="animation-delay:-${k * 5.5}s;animation-duration:${16 + k * 3}s"><g class="fx-wing gullwing" style="animation-delay:-${k * 0.2}s"><path d="M-13 0 q6.5 -8 13 0 q6.5 -8 13 0" ${S('#f6f6f2')} stroke-width="2.8" fill="none"/></g></g></g>`;

  function html() {
    settle();
    const front = here().map((id) => landProp(370 - where(id)[1], cat(id), null, catBox(id))).join(''), back = cat('hachi');
    return `<svg class="land tall nj-land" viewBox="0 -400 1200 770" preserveAspectRatio="xMidYMax slice">${GLOW_DEFS}
        ${sea()}${hill()}${pine()}${boat()}${seawall()}${stack()}${netHeap()}${village()}${pole()}${shrine()}${ground()}
        ${BOLLARDS.map(bollard).join('')}${lightPool(POLE - 25, F + 30, 90)}${lightPool(LANTERN, F + 8, 40)}${float()}${back}
        <g class="nj-gulls">${gull(120, -60, 0)}${gull(380, -120, 1)}${gull(860, -150, 2)}</g>
      </svg>
      ${benchProps(BENCH.x, BENCH.y, BENCH.foot, BENCH.w)}
      ${HAKO.map(([x, c]) => landProp(370 - HAKO_TOP - 22, `${groundShade(x + 20, HAKO_TOP + 23, 22, 2.4)}${crate(x, HAKO_TOP, c, 1)}`, null, [x - 2, HAKO_TOP - 2, x + 42, HAKO_TOP + 26])).join('')}
      ${stall()}
      ${front}
      ${yHeroHtml()}
      ${TOWNEV.castHtml('nekojima')}
      <div class="ysel"></div>`;
  }

  // ======== the cats about (2026-12-02; docs/superpowers/specs/2026-12-02-nade-cats-design.md §4) ========
  // While the island is shown off a tour: now and then (25–45 s) one of the six on the ground that is free gets up and walks to a free spot
  // of its own — its walking drawing facing its way, 40 px a second, round the bench and the crates as the hero goes (yRoute) — and takes
  // that spot's pose; sat down there, it curls up asleep 6 s later (換地方睡). A kitten's next sibling, free and sitting by it, sets off half
  // a second behind and trails it along its own way, settling beside it. Its layer (z-index 300 − Y) and its button go along with it, so a
  // tap lands on it and the hero's way over is worked out then (PLACE_USE); one tapped on its way stops where it is and sits. Every 12–20 s
  // a free cat does its own doing (its fxc) unasked: no words, its sound soft. Free: not tapped a moment ago nor being petted (NADE), not in
  // a doing, not walking, not the ginger one on her back in the sun. While any close-up is open neither a doing nor a stroll begins. Motion
  // reduced or a tour there: nothing moves. Every timer and frame stops as the island leaves the page, and while the page is hidden.
  // 2026-12-02 (the review, B10–B13): each doing by its pose (PLACE_USE: a curled one never meows nor tumbles), there sat first and curled
  // up later, home with its stretch or roll; their ways kept off the tops of the crates and the bench; the grey one off a while when it
  // walks off its close-up; the kitten's float the island's. 2026-12-03: one come to a new spot keeps it till it has curled up there (no
  // stroll takes it off again first: it sat a moment and walked off again, now and then); one with the hero (NEKOBOND, its kit) is
  // walked, stepped along his way and sat by it, and does nothing of its own meanwhile
  const KITTENS = ['ko1', 'ko2', 'ko3'], SPEED = 40, HOLD = 6000;   // land px a second; how long a tap keeps one the hero's
  const NEAR = 70, GAP = 40, BESIDE = 30;   // a kitten following: by where its sibling set off; held behind it, along its way; settled short of it
  let M = null, pace = 1;   // the island on the page: { yard, el: each cat's parts, t: timers by name, raf, held: when each was tapped, played }
  const offUntil = {};   // one walked off (the grey one off its close-up): when it is back (performance.now), kept across the island drawn anew
  const T = (ms) => ms * pace, rnd = (a, b) => a + Math.random() * (b - a);
  const alive = () => Boolean(M && M.yard.isConnected);
  const still = () => Boolean(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) || CRUISE.bound('nekojima');
  function later(name, ms, fn) {
    const m = M; clearTimeout(m.t.get(name));
    m.t.set(name, setTimeout(() => { m.t.delete(name); if (M !== m) return; if (!alive()) { halt(); return; } fn(); }, ms));
  }
  const drop = (name) => { clearTimeout(M.t.get(name)); M.t.delete(name); };
  // free of the island's own business: there (not walked off), not walking, not tapped a moment ago, not in a doing, not being petted (NADE);
  // free for a stroll or a doing of its own: and not with the hero (busy), not the ginger one on her back in the sun
  const loose = (id) => { const e = M.el[id], a = at[id]; return Boolean(e) && !offUntil[id] && !(a && a.walk) && performance.now() - (M.held[id] || -1e9) > HOLD && !e.fx.classList.length
    && ((typeof NADE === 'object' && NADE.now()) || {}).id !== id; };
  const free = (id) => loose(id) && !busy.has(id) && !(id === 'chatora' && look(id).pose === 'home');
  // what stands in the way on the quay (WALK_BLOCK.nekojima): the bench, its foot to a little behind it (as the park's), and the two low
  // crates — [X0, X1, Y0, Y1] in the hero's units; and the same for the cats' ways, the ground behind each kept clear up to a little past
  // where its top is seen (B11: one passing just behind them walked along their tops, its paws hidden behind them; the hero, a head
  // taller, is seen standing behind them). ねこの会's stall (2026-12-03) stands in the way too while it is on the quay (blocks: not on a tour),
  // the cats kept off behind its table up to past its goods
  const BLOCKS = [[BENCH.x - 604, BENCH.x + BENCH.w + 4 - 600, BENCH.foot - 6, BENCH.foot + 12], [HAKO[0][0] - 604, HAKO[1][0] + 44 - 600, 370 - HAKO_TOP - 22 - 4, 370 - HAKO_TOP - 22 + 16]];
  const TOPS = BLOCKS.map(([x0, x1, y0], i) => [x0, x1, y0, 370 - [BENCH.y - 26, HAKO_TOP][i] + 8]).concat([STALL.block.slice(0, 3).concat(370 - (STALL.top - 14) + 8)]);   // the bench's back, the crates' tops, the stall's goods
  const blocks = () => (stallNow() ? BLOCKS.concat([STALL.block]) : BLOCKS);
  // on the island's open ground: where the hero may walk, not in (nor by: yRoute's margin round them) what stands there, off those tops
  const onGround = ([x, y]) => { const X = x - 600, Y = 370 - y; return Math.abs(X) <= ycam.YW / 2 - 20 && Y >= 12 && Y <= walkTop('nekojima', X) && !walkBlocks('nekojima').concat(TOPS).some((b) => yIn([b[0] - 12, b[1] + 12, b[2] - 5, b[3] + 5], [X, Y])); };
  // 30 px and more from every other cat on the ground but those (where each is and where it is going; one adopted is not there)
  const clearOf = (q, skip) => Object.keys(at).filter((o) => !skip.includes(o) && !NK.adopted(o)).every((o) => [[at[o].x, at[o].y]].concat(at[o].walk ? [at[o].walk.end] : []).every(([x, y]) => Math.hypot(x - q[0], y - q[1]) >= 30));
  const spotsFor = (id) => SPOTS[id].filter((s) => Math.hypot(s[0] - at[id].x, s[1] - at[id].y) > 4 && clearOf(s, [id]));
  // a cat's way from p to q round what stands there and off those tops (yRoute), in the land's units; a way (its points) cut d px along
  // it; how long one is
  const route = (p, q) => yRoute('nekojima', [p[0] - 600, 370 - p[1]], [q[0] - 600, 370 - q[1]], false, TOPS).map(([X, Y]) => [X + 600, 370 - Y]);
  const upTo = (pts, d) => { const out = [pts[0]]; for (let i = 1; i < pts.length && d > 0; i++) { const [a, b] = [pts[i - 1], pts[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.min(1, d / l); out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]); d -= l; } return out; };
  const span = (pts) => pts.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
  // its layer where it is now (as landProp lays it: a box just its size, over whoever stands further back), its drawing turned its way
  // (its head not: turned back, C8), its button over it (as useBtnsHtml puts it)
  function put(id) {
    const e = M.el[id], a = at[id], [x0, y0, x1, y1] = catBox(id).map(Math.round);
    e.g.setAttribute('transform', placed(id, a));
    if (e.face !== a.face) { e.face = a.face; e.cat.querySelectorAll('.nj-hd').forEach((h) => (a.face < 0 ? h.setAttribute('transform', unturn(+h.dataset.hx)) : h.removeAttribute('transform'))); }
    e.svg.setAttribute('viewBox', `${x0} ${y0} ${x1 - x0} ${y1 - y0}`); e.svg.dataset.box = `${x0} ${370 - y1} ${x1 - x0} ${y1 - y0}`; e.svg.style.zIndex = String(300 - Math.round(370 - a.y)); yFitProp(e.svg);
    if (e.btn) { const p = useBtnAt('nekojima', e.t); Object.assign(e.btn.style, { marginLeft: `${p.left}px`, bottom: `${p.bottom}px`, width: `${p.width}px`, height: `${p.height}px`, zIndex: String(p.z) }); }
  }
  const draw = (id) => { const e = M.el[id], a = at[id]; e.cat.setAttribute('class', catCls(id, a.pose)); e.cat.innerHTML = art(id, a.pose, a.face); e.face = a.face; };
  // one on the ground (id: that one; else any) that is free up and off to a free spot of its own, its kitten sibling after it — false if
  // none can go; not one just come to a spot, sat there till it curls up (its curl to come)
  function strollNow(id) {
    if (!alive() || still()) return false;
    const can = (id ? [id] : GROUND_CATS).filter((c) => GROUND_CATS.includes(c) && free(c) && !M.t.has('curl ' + c) && spotsFor(c).length); if (!can.length) return false;
    const c = can[Math.floor(Math.random() * can.length)], ss = spotsFor(c), s = ss[Math.floor(Math.random() * ss.length)];
    walk(c, route([at[c].x, at[c].y], s), () => arrive(c, s[2], s[3]));
    const n = KITTENS.includes(c) && KITTENS[(KITTENS.indexOf(c) + 1) % 3];
    if (n && free(n)) later('follow ' + c, T(500), () => follow(n, c));
    return true;
  }
  // along a way (its points) in its walking drawing, v px a second; o.lead: a sibling's walk it trails — held GAP behind it along that
  // one's way while it walks (o.ahead: how far its own way runs before it joins it)
  function walk(id, pts, then, o = {}) {
    const a = at[id], seg = []; let len = 0;
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (d) { seg.push([pts[i - 1], pts[i], len, d]); len += d; } }
    if (!seg.length) { then(); return; }
    a.walk = Object.assign({ seg, len, d: 0, t: performance.now(), v: SPEED, then, end: pts[pts.length - 1], on: null }, o); a.pose = 'walk'; draw(id);
    if (!M.raf) M.raf = requestAnimationFrame(frame);
  }
  function frame(now) {
    const m = M; if (!m) return; m.raf = 0;
    if (!alive()) { halt(); return; }
    Object.keys(at).forEach((id) => {
      const a = at[id], w = a.walk; if (!w) return;
      const most = w.lead && at[w.after].walk === w.lead ? w.ahead + w.lead.d - GAP : w.len;   // a follower: never nearer its sibling than GAP while it walks
      w.d = Math.max(w.d, Math.min(w.len, most, w.d + Math.max(0, now - w.t) / 1000 * w.v)); w.t = now;
      const q = w.seg.find((s) => w.d <= s[2] + s[3]) || w.seg[w.seg.length - 1], k = (w.d - q[2]) / q[3];
      if (q !== w.on) { w.on = q; const dx = q[1][0] - q[0][0]; if (Math.abs(dx) > 1) a.face = dx < 0 ? -1 : 1; }   // round a corner: turned the new way
      a.x = q[0][0] + (q[1][0] - q[0][0]) * k; a.y = q[0][1] + (q[1][1] - q[0][1]) * k;
      if (w.d >= w.len) { a.walk = null; [a.x, a.y] = w.end; put(id); w.then(); } else put(id);
    });
    if (M === m && !m.raf && Object.values(at).some((a) => a.walk)) m.raf = requestAnimationFrame(frame);   // (one set off from a walk's end has asked already)
  }
  // there (B10, B14: it curled up the moment it got to a spot to sleep in; at home it was stretched or on its back at once): at home its
  // own pose, turned as it is drawn there — the black one's stretch and the ginger's roll played once as it settles into it (HOME_DO;
  // not while a close-up is open: no doing begins under one); anywhere else sat down first, curled up asleep 6 s later once left be, a
  // spot to sleep in or not
  const HOME_DO = { kuro: ['nj-yawn', 2200], chatora: ['nj-roll', 2000] };
  function arrive(id, pose, face) {
    const a = at[id], e = M.el[id], d = HOME_DO[id]; a.pose = pose === 'home' ? 'home' : 'sit'; if (pose === 'home') a.face = face;
    draw(id); put(id);
    if (pose !== 'home') curlSoon(id);
    else if (d && !petting()) { yReplay(e.fx, d[0], d[1]); M.played.add(e.fx); }
  }
  function curlSoon(id) { later('curl ' + id, T(6000), () => { const a = at[id]; if (a.pose !== 'sit') return; if (!free(id)) { curlSoon(id); return; } a.pose = 'curl'; draw(id); }); }
  // a kitten after its sibling, half a second behind — one sitting by where that one set off (as they sit at home, or one beside another
  // after a follow), not nearer where it is going than it was (a sibling coming its way it lets come): over to where it set off and on
  // along its way, trotting till GAP behind it and held there while it walks; there after it, BESIDE px short of it — clear of the others
  function follow(id, lead) {
    const L = at[lead].walk, F = [at[id].x, at[id].y]; if (!L || !free(id)) return;
    const from = L.seg[0][0], gone = (p) => Math.hypot(p[0] - L.end[0], p[1] - L.end[1]);
    if (Math.hypot(F[0] - from[0], F[1] - from[1]) > NEAR || gone(F) <= gone(from) || L.len < GAP) return;
    const near = route(F, from), trail = upTo([from, ...L.seg.map((s) => s[1])], L.len - BESIDE), stay = trail[trail.length - 1];
    if (!onGround(stay) || !clearOf(stay, [id, lead])) return;
    L.kit = id;
    walk(id, near.concat(trail.slice(1)), () => arrive(id, 'sit'), { v: SPEED * 1.5, lead: L, after: lead, ahead: span(near) });
  }
  // a cat's button touched: one on its way stops where it is and sits (its kitten sibling after it too), before the tap's way to it is
  // read (the yard's own listeners come before the page's); tapped, it is the hero's for a while
  function touched(e) {
    const b = e.target.closest && e.target.closest('.use-btn[data-use]'), id = b && b.dataset.use; if (!id || !M.el[id]) return;
    if (offUntil[id]) { e.stopPropagation(); e.preventDefault(); return; }   // walked off: none there to tap (its button hidden; one clicked in code)
    if (e.type === 'click') M.held[id] = performance.now();
    stop(id);
  }
  function stop(id) {
    const a = at[id], w = a && a.walk; if (!w) return;
    a.walk = null; a.pose = 'sit'; draw(id); put(id); drop('follow ' + id);
    if (w.kit) stop(w.kit);
  }
  // a close-up open (NADE): the island waits — no doing nor stroll begins under it (2026-12-02, the final review: another cat's meow or
  // purr over the petted one's purr, as if that one had meowed)
  const petting = () => typeof NADE === 'object' && Boolean(NADE.now());
  // one free cat's own doing unasked, as a tap plays it (its part given its fxc for its time; or its own unasked, idle: the tuxedo asleep
  // on the roof, woken only by a tap): no words, its sound soft
  function idleNow() {
    if (petting()) return;
    const can = Object.keys(CAT_AT).filter((id) => free(id) && M.el[id].t); if (!can.length) return;
    const e = M.el[can[Math.floor(Math.random() * can.length)]], t = e.t.idle || e.t, [s] = useSound('nekojima', t);
    yReplay(e.fx, t.fxc, t.ms || 1800); M.played.add(e.fx);
    if (s) SND.play(s, { vol: 0.25 });
  }
  const strolls = () => later('stroll', T(rnd(25000, 45000)), () => { if (!still() && !petting()) { perch(false); strollNow(); } strolls(); });
  // (fix round 1) one of the three left off its thing and nobody's (its way home cut short: tapped on it, the page hidden): home again in
  // its own pose — at once as the page is shown again (now), else walked back up at the next stroll
  function perch(now) {
    Object.keys(UP).forEach((id) => {
      const a = at[id]; if (!offPerch(id) || !M.el[id] || a.walk) return;
      if (now) { Object.assign(a, { x: CAT_AT[id][0], y: CAT_AT[id][1], pose: 'home', face: CAT_AT[id][3] }); draw(id); put(id); }
      else if (free(id)) { const h = home(id); walk(id, wayOf(id, where(id), h), () => arrive(id, 'home', h[3])); }
    });
  }
  const idles = () => later('idle', T(rnd(12000, 20000)), () => { if (!still()) idleNow(); idles(); });
  // the grey one walked off its close-up (NADE's nj-away on its part; B12: it was back in 3 s, through the stone cat beside it): up and off
  // to the right, away from the stone cat on its left, in its walking drawing, faded out on the hillside (nj-off) and gone (nj-gone) 30–60 s,
  // its button hidden meanwhile; then back from the right in its walking drawing, facing the way it sits (nj-on), and sat where it was.
  // Drawn anew while it is off: still gone, back on time; the page hidden or the island left meanwhile: back as the island is shown
  const OUT_MS = 2200;   // its walk off or back in (css nj-off, nj-on)
  function walkOff(id) {
    if (!M.el[id] || offUntil[id]) return;
    offUntil[id] = performance.now() + T(rnd(30000, 60000)); stray(id, 'off');
    later('gone ' + id, OUT_MS, () => stray(id, 'gone')); awaitBack(id);
  }
  function awaitBack(id) { later('back ' + id, Math.max(0, offUntil[id] - performance.now()), () => { stray(id, 'on'); later('home ' + id, OUT_MS, () => { delete offUntil[id]; stray(id, 'home'); }); }); }
  // (2026-12-03: off from where it is — come down to the hero, from there; back home again, its layer with it)
  function stray(id, how) {
    const e = M.el[id], home = how === 'home', off = how === 'off' || how === 'gone', face = off ? 1 : CAT_AT[id][3];
    if (how === 'on' && at[id]) { at[id] = { x: CAT_AT[id][0], y: CAT_AT[id][1], pose: 'home', face, walk: null }; put(id); }
    const [x, y] = off ? where(id) : CAT_AT[id];
    e.g.setAttribute('transform', placed(id, { x, y, face, pose: home ? 'home' : 'walk' })); e.cat.setAttribute('class', home ? catCls(id, 'home') : `nj-cat nj-walk nj-${how}`); e.cat.innerHTML = art(id, home ? 'home' : 'walk', face);
    if (e.btn) e.btn.hidden = !home;
  }
  // the kitten's float swung as it bats it at home (B13: the float the island's now, out of its drawing)
  function swing() { const fl = M.yard.querySelector('.nj-land .nj-float'); if (fl) { yReplay(fl, 'nj-swing', 1700); M.played.add(fl); } }
  // ねこの会's lantern hung and lit at 18:00 where the stall stands (2026-12-03, R12: the island not drawn anew for it, its cats left where
  // they are): lit as drawn after 18; else asked again at 18:00 (a second on at least), with the island's other timers — gone with it
  function lampAt() {
    const s = M.yard.querySelector('.land .nk-stall.nk-open'); if (!s) return;   // packed up, or none (a tour)
    const h = TOWNEV.now(); s.classList.toggle('nk-lit', h >= 18);
    if (h < 18) later('lamp', T(Math.max(1000, (18 - h) * 3600000)), lampAt);
  }
  // the page hidden: every timer and frame stopped, one on its way sat down where it is; shown again, it all begins anew
  function quiet() { const m = M; m.t.forEach(clearTimeout); m.t.clear(); cancelAnimationFrame(m.raf); cancelAnimationFrame(m.braf); m.raf = m.braf = 0; Object.keys(at).forEach(stop); }
  function wake() { if (alive() && !document.hidden) { perch(true); strolls(); idles(); lampAt(); Object.keys(offUntil).forEach(awaitBack); if (typeof NEKOBOND === 'object') NEKOBOND.wake(); } }
  // the island off the page: everything stopped, and the doings it played let be; NEKOBOND's watch on the hero let go with it
  function halt() {
    const m = M; if (!m) return; M = null;
    m.t.forEach(clearTimeout); cancelAnimationFrame(m.raf); cancelAnimationFrame(m.braf); m.played.forEach((p) => clearTimeout(p._fxT));
    m.gone.disconnect(); m.fxs.disconnect(); document.removeEventListener('visibilitychange', m.vis);
    Object.values(at).forEach((a) => { a.walk = null; }); if (typeof NEKOBOND === 'object') NEKOBOND.halt();
  }
  // the island drawn (renderOutside, every place: any other stops the one before): its cats' parts, the taps on them, the page hidden or
  // the island gone, the strolls and doings begun, and what its cats do by their bond (NEKOBOND: landed, off 健二's boat just now). Back at
  // the harbour off his boat: 健二 off it with the hero, and a cat come home with them its card (2026-12-03, spec §8.2: NK's, the ride's
  // fade gone first)
  function mount(yard, place) {
    halt();
    const landed = landing === place, came = aboard; landing = ''; aboard = '';
    if (place === 'harbor' && landed) { ashore(); if (came) setTimeout(() => { const y = document.querySelector('#view .yard'); if (y && y.dataset.place === 'harbor') NK.familyCard(came); }, T(1200)); }   // (still there: drawn anew meanwhile or not)
    if (place !== 'nekojima') return;
    const m = M = { yard, el: {}, t: new Map(), raf: 0, braf: 0, held: {}, played: new Set() };
    Object.keys(CAT_AT).forEach((id) => { const fx = yard.querySelector(`.land [data-fx="${FX(id)}"]`); if (fx) m.el[id] = { fx, g: fx.firstElementChild, cat: fx.querySelector('.nj-cat'), svg: fx.ownerSVGElement, btn: yard.querySelector(`.use-btn[data-use="${id}"]`), t: PLACE_USE.nekojima.find((q) => q.id === id && q.fxc), face: look(id).face }; });
    const touch = (e) => { if (M === m) touched(e); };
    yard.addEventListener('pointerdown', touch, true); yard.addEventListener('click', touch, true);
    m.vis = () => { if (M !== m) return; if (document.hidden) quiet(); else wake(); }; document.addEventListener('visibilitychange', m.vis);
    m.gone = new MutationObserver(() => { if (M === m && !yard.isConnected) halt(); }); m.gone.observe(yard.parentNode, { childList: true });
    // a doing begun on a part (whoever set it going — a tap, its own, a close-up's goodbye): the grey one walking off, the kitten batting
    m.fxs = new MutationObserver((rs) => rs.forEach((r) => { if (M !== m) return; const on = (c) => r.target.classList.contains(c) && !` ${r.oldValue || ''} `.includes(` ${c} `);
      if (r.target === (m.el.hai || {}).fx && on('nj-away')) walkOff('hai');
      if (r.target === (m.el.ko1 || {}).fx && on('nj-bat') && look('ko1').pose === 'home') swing(); }));
    ['hai', 'ko1'].forEach((id) => { if (m.el[id]) m.fxs.observe(m.el[id].fx, { attributes: true, attributeFilter: ['class'], attributeOldValue: true }); });
    Object.keys(offUntil).forEach((id) => { if (!m.el[id] || offUntil[id] <= performance.now()) delete offUntil[id]; else stray(id, 'gone'); });   // still off: drawn anew without it
    wake();
    if (typeof NEKOBOND === 'object') NEKOBOND.mount(yard, landed);
  }
  // ---- NEKOBOND's kit (2026-12-03, js/71z_neko_bond.js; spec §8): the island's cats as the bond moves them, in the land's units — those
  // drawn now (ids), where each is, free of the island's own business (free: there, not walking, not tapped a moment ago, not in a doing,
  // not being petted), held out of the strolls and doings (busy), its way somewhere (a raised one down off its thing first, up onto it
  // last), walked there (v px a second; quicker than a stroll, trotting), stepped along the hero's way in its walking drawing, sat facing a
  // way (aside: its head turned away), back to its round, into the boat; a spot clear for it; NEKO's timers and one frame, paced by
  // setPace and gone with the island (alive) ----
  const roundOf = (id) => { if (!SPOTS[id]) return home(id); const s = spotOf(id, when()); return clearOf(s, [id]) ? s : SPOTS[id].find((q) => clearOf(q, [id])) || s; };   // its spot for the hour (a raised one's: home)
  function wayOf(id, p, q) {
    const u = UP[id], foot = u && u.way[u.way.length - 1], isHome = (r) => Math.hypot(r[0] - CAT_AT[id][0], r[1] - CAT_AT[id][1]) < 1;
    if (!u || (isHome(p) && isHome(q))) return u ? [p, q] : route(p, q);
    if (isHome(p)) return [p, ...u.way, ...route(foot, q).slice(1)];
    if (isHome(q)) return [...route(p, foot), ...u.way.slice(0, -1).reverse(), q];
    return route(p, q);
  }
  function kit() {
    const m = M, ok = () => Boolean(m) && M === m && alive(), there = (id) => ok() && Boolean(m.el[id]);
    const own = (id) => at[id] || (at[id] = Object.assign({ walk: null }, look(id)));
    const trot = (id, v) => m.el[id].cat.classList.toggle('nj-trot', v > SPEED);
    return {
      ids: () => (ok() ? here().filter((id) => m.el[id]) : []), where, free: (id) => ok() && loose(id), gone: (id) => Boolean(offUntil[id]), still, alive: ok,
      busy: (id, on) => { if (on) busy.add(id); else busy.delete(id); },
      clear: (id, q) => onGround(q) && clearOf(q, [id]), way: wayOf,
      // the straight way from p to q on open ground all along (every 2 px: off what stands there and the crates' and the bench's tops)
      open: (p, q) => { const n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 2)); for (let i = 1; i <= n; i++) if (!onGround([p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n])) return false; return true; },
      walkTo: (id, q, then, v = SPEED) => { if (!there(id)) return; own(id); stop(id); walk(id, wayOf(id, where(id), q), then || (() => {}), { v }); trot(id, v); },
      step: (id, q, face, v) => { if (!there(id)) return; const a = own(id), was = a.pose; a.walk = null; [a.x, a.y] = q; a.pose = 'walk'; if (face) a.face = face; if (was !== 'walk') draw(id); put(id); trot(id, v); },
      sit: (id, face, aside) => {
        if (!there(id)) return; const a = own(id); a.walk = null;
        if (a.pose !== 'sit' || (face && face !== a.face)) { a.pose = 'sit'; if (face) a.face = face; draw(id); put(id); }
        m.el[id].cat.classList.toggle('nj-aside', Boolean(aside));
      },
      back: (id) => { if (!there(id)) return; busy.delete(id); const s = roundOf(id); own(id); stop(id); walk(id, wayOf(id, where(id), s), () => arrive(id, s[2], s[3])); },
      // adopted (spec §8.2): over to the quay's edge under the boat's deck and up into it, sat there — at once with motion reduced; no
      // button on it now
      aboard: (id) => {
        if (!there(id)) return; const a = own(id), e = m.el[id], deck = [BOAT.x - 24, BOAT.y + 2];
        const hop = () => { a.walk = null; [a.x, a.y] = deck; a.pose = 'sit'; a.face = 1; draw(id); put(id); if (!still()) yReplay(e.cat, 'nj-hop', 600); };
        if (e.btn) e.btn.hidden = true;
        if (still()) { hop(); return; }
        stop(id); walk(id, wayOf(id, where(id), [deck[0], F + 8]), hop, { v: SPEED * 3 }); trot(id, SPEED * 3);
      },
      later: (name, ms, fn) => { if (ok()) later('bond ' + name, T(ms), fn); },
      drop: (name) => { if (ok()) drop('bond ' + name); },
      // (one waiting stands: asked again meanwhile — as the hero's own frame moves him — it was put off frame after frame, never run)
      frame: (fn) => { if (!ok() || m.braf) return; m.braf = requestAnimationFrame((t) => { m.braf = 0; if (ok()) fn(t); }); }
    };
  }

  // ---- by boat: 健二's off a tour (the fade, then there off his boat) — over to the island (nq_neko: here, brought by him) and back.
  // No ferry while a tour is under way (2026-12-01, the review): 健二 is then the trip's (its stops' cast) and the hero goes over and back
  // with its group (go: 'boat'), never alone — no group left on the island, no offer at the harbour mid-trip; a flag left from a ride he
  // never came back from (out by the menu) is let go as a tour's boat takes him (off, CRUISE.travel) ----
  const touring = () => Boolean(CRUISE.current());
  const away = () => local() === '1' && !touring();
  const open = () => away() || CRUISE.bound('nekojima');   // a reload, a typed URL, a tap: only with someone to have brought him
  const off = () => setLocal('');
  const sailed = () => { const F2 = TOWN.FERRY; return Boolean(F2 && ((state.cruise || {}).done || {})[F2.after]); };   // the trip that first took them over (t9) done
  // the ferryman met at the harbour once that trip is done (ruling R8: drawn there by his hours though none of his town events was had —
  // TOWNEV.here); there only, not on the beach nor in the 居酒屋
  const met = (id, place) => place === 'harbor' && sailed() && id === (TOWN.FERRY || {}).who;
  // (nq_neko changed as the screen has faded out, not before: a redraw of the island meanwhile — the talk closing draws the hour's changes —
  // would find it shut and land him on the harbour, his way off the boat lost)
  // (2026-12-03, spec §8.2: a cat come home with him — adopted at the boat — in the boat with him in the fade, its card at the harbour)
  let landing = '', aboard = '';   // where his boat has just brought the hero (ride → mount); the cat come home with him then
  function ride(to, cat) {
    const faded = CRUISE.fade(`⛵ 搭健二的船${to === 'nekojima' ? '去' : '回'}${TOWNEV.PLACE_NAME[to]}`, () => { setLocal(to === 'nekojima' ? '1' : ''); yh.arrive = { from: 'boat', to }; landing = to; aboard = cat || ''; go(PLACE_ROUTE[to]); });
    const v = faded && cat && [...document.querySelectorAll('.cruise-travel')].pop(); if (v) v.insertAdjacentHTML('beforeend', aboardArt(cat));
  }
  // under the fade's line: 健二's boat at sea, the hero on its deck and the cat sat at his feet beside him, both in the boat behind its side
  // (a chibi's limbs never stretched: no arms round it). Its sea, its waves and its sky lit as the hour (css .nj-aboard: the island's night
  // sea colours by night); the boat, the hero and the cat as drawn
  function aboardArt(id) {
    const { x, y } = BOAT, s = 0.36, hx = x - 46, k = onFoot(id) * 0.92;
    const hero = HERO.svg({ wear: state.wear, look: state.look, front: true }).replace('<svg ', `<svg x="${f(hx - 60 * s)}" y="${f(y + 8 - 200 * s)}" width="${f(120 * s)}" height="${f(210 * s)}" `);
    const sea = `<path class="nj-sea" d="M${x - 80} ${y + 6} H${x + 80} V${y + 40} H${x - 80} Z" fill="#4f86b8"/><path class="nj-wave" d="M${x - 66} ${y + 28} h18 M${x - 20} ${y + 33} h26 M${x + 30} ${y + 27} h20" stroke="#dff0fa" stroke-opacity=".7" stroke-width="1.4" stroke-linecap="round"/>`;
    return `<div class="nj-aboard" aria-hidden="true"><svg viewBox="${x - 74} ${y - 84} 148 120">${sea}${hero}<g data-cat="${id}" transform="translate(${x - 26} ${y + 6}) scale(${f(k)})">${art(id, 'sit', 1)}</g>${vessel()}</svg></div>`;
  }
  // back at the harbour in his boat: 健二 comes off it with the hero, a step behind him by the boat, then over to his net in his hours there
  // or off along the quay out of them (TOWNLIFE.land; 2026-12-02, A12: he stood at his net off the screen already, or was gone after 14:00)
  function ashore() { const F2 = TOWN.FERRY, way = WAYS['boat>harbor']; if (!F2 || !way || touring()) return; const [X, Y] = way.in()[0]; TOWNLIFE.land(F2.who, [X - 30, Y - 6]); }
  // 健二's question, when he has one (TOWNEV.talk): at the harbour in his hours there (10–21 by CAST.kenji.hours, asked of now — not
  // merely that he is drawn there) once that trip is done, to sail over; on the island he brought the hero to, to sail back; none on a
  // tour — the hero's replies picked as a keeper's are, each on to his word ([Japanese, 中文]: TOWN.FERRY). Back from the island (the boat
  // tapped or he, then yes): a cat at five paws come along is talked of first (2026-12-03, spec §8.2: NEKOBOND.leave), then his 乗れ
  function ask(id, place) {
    const F2 = TOWN.FERRY; if (!F2 || id !== F2.who || touring()) return null;
    const yard = () => document.querySelector('#view .yard'), said = (l, then) => TALK.open(yard(), F2.who, [[F2.who, l[0], l[1]]], then || null, null, { ev: true });
    const sail = (to) => (cat) => said(F2.go, () => ride(to, cat)), inPort = () => (TOWNEV.whereIs(F2.who, TOWNEV.now(), TOWNEV.today()) || {}).place === 'harbor';
    const back = () => { const go = sail('harbor'); if (!(typeof NEKOBOND === 'object' && NEKOBOND.leave(yard(), go))) go(); };
    if (place === 'harbor' && sailed() && inPort()) return { ask: F2.ask, pick: [[...F2.yes, sail('nekojima'), 'boat'], [...F2.no, () => said(F2.fine), 'later']] };
    if (place === 'nekojima' && away()) return { ask: F2.back, pick: [[...F2.yes, back, 'boat'], [...F2.notYet, () => said(F2.waits), 'stay']] };
    return null;
  }
  // his boat tapped (PLACE_USE fune): off a tour, over to him for his question; a tour's (its group here), they go back together
  function boatTap(yard) {
    const k = yard.querySelector('.npc[data-npc="kenji"]');
    if (away() && k) { TOWNEV.talk(k); return; }
    toast('健二的漁船：導覽的最後，大家一起坐這艘船回みなと漁港。', 3600);
  }
  const shutSay = () => (sailed() ? '猫島只能坐健二的船去：10:00〜21:00 到漁港找他。' : '猫島只能坐船去。');
  // ねこの会's stall tapped (PLACE_USE nkStall): みお there, her talk (NK); packed up, when she is there
  const stallTap = (yard) => (NK.stallOpen() ? NK.talk(yard) : toast('ねこの会的攤位收起來了：みお 10:00〜21:00 在這裡擺攤。', 3600));
  // what is said aloud here, for the generator (talkLines): 健二's and the hero's replies
  function lines(add) { const F2 = TOWN.FERRY; if (!F2) return; [F2.ask, F2.back, F2.go, F2.fine, F2.waits].forEach((l) => add(F2.who, l[0])); [F2.yes, F2.no, F2.notYet].forEach((l) => add('hero', l[0])); }
  return { F, BOAT, BOLLARDS, WALL, PINE, BENCH, HAKO, HAKO_TOP, NET, POLE, SIGN, HOUSES, STONE, STEPS, BELL, STATUES, LANTERN, CAT_AT, ARRIVE, FX, catBox, GROUND_CATS,
    COAT,   // the cats' coats, for their close-ups (NADE, 2026-12-02)
    art, size: onFoot,   // a cat drawn side on in its coat (pose home, sit, curl, walk; face −1: turned left) and its size on the ground: the yard's (YCATS, 2026-12-03)
    SPOTS, where, mount, strollNow, setPace: (k) => { pace = k > 0 ? k : 1; },   // the cats about (2026-12-02): strollNow and setPace for tests
    poseOf: (id) => (CAT_AT[id] ? look(id).pose : null),   // an island cat's pose now (home, sit, curl, walk; NADE: a sleeper opens asleep), else null
    BLOCKS, blocks, route,   // what stands in the way on the quay (blocks: now, the stall's table with them off a tour); a cat's way between two spots, round it and off the crates' and the bench's tops (tests)
    STALL, stallNow, stallTap,   // ねこの会's stall (2026-12-03): where it stands, how it is now ('' on a tour, packed, open, lamp), tapped
    ISLE, kit,   // the island's nine one can stroke; NEKOBOND's kit for the island on the page (2026-12-03, spec §8)
    html, away, open, off, met, ride, ask, boatTap, shutSay, lines };
})();

// ---- the stone steps up to the shrine: a way up off the quay (FLIGHTS, 2026-12-02, A5) — to its bell on the top step and down again ----
FLIGHTS.nekojima = [{ x: NEKO.STEPS.x - 600, w0: NEKO.STEPS.w0, w1: NEKO.STEPS.w1, foot: 370 - NEKO.F, top: 370 - NEKO.STEPS.top }];
// ---- what stands in the way on the quay: the bench (its foot to a little behind it, as the park's), the two low crates, and ねこの会's
// stall while it is on the quay (NEKO.blocks: not on a tour, 2026-12-03) ----
Object.defineProperty(WALK_BLOCK, 'nekojima', { enumerable: true, configurable: true, get: () => NEKO.blocks() });

// ---- the things to use on 猫島 (spec §2.3): each cat (its own doing: purring, a meow, a yawn, a slow blink, rolling over, turning its
// head away, waking, batting, pouncing, tumbling), the bench, the seawall and the low crates (sat on — a meal on the pier: eat), the
// shrine (a bow, its bell), the sign (read), 健二's boat (back to みなと with him), ねこの会's stall (2026-12-03: みお's talk). 2026-12-02 (嚕貓;
// v2, spec §1.1): each cat within reach opens its close-up (NADE) as the hero gets to it — no greeting first, no word, no toast; its doing (fxc) answers 「またね」 and comes
// unasked now and then; the grey one walks off (nj-away) once it leaves its close-up; the tuxedo up on the roof is out of reach and keeps
// its tap ----
PLACE_USE.nekojima = (() => {
  const { F, CAT_AT, FX, catBox, GROUND_CATS, BENCH, WALL, HAKO, HAKO_TOP, SIGN, STEPS, BOAT } = NEKO;
  const near = (id, dx = -42) => { const [x, y] = CAT_AT[id]; return [x - 600 + dx, GROUND_CATS.includes(id) ? Math.max(16, 370 - y) : 122]; };   // beside one on the ground; a step to the side of one up on a thing (not in front of it: it hidden behind him)
  const box = (id) => { const [x0, y0, x1, y1] = catBox(id).map(Math.round), w = Math.max(34, x1 - x0), h = Math.max(30, y1 - y0), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; return [Math.round(cx - w / 2), Math.round(cy - h / 2), Math.round(cx + w / 2), Math.round(cy + h / 2)]; };
  // beside one on the ground where it is now: at home on the side its spot there was set for (home: that go); elsewhere as far off, on that
  // side if no other cat is within 40 px of it, else on whichever has more room — on the ground, out of the bench and the crates
  const beside = (id, home) => {
    const [x, y] = NEKO.where(id); if (x === CAT_AT[id][0] && y === CAT_AT[id][1]) return home.slice();
    const d = home[0] - (CAT_AT[id][0] - 600), Y = Math.max(16, 370 - y), lim = ycam.YW / 2 - 20;
    const room = (X) => Math.min(...NEKO.ISLE.filter((o) => o !== id && !NK.adopted(o)).map((o) => { const [ox, oy] = NEKO.where(o); return Math.hypot(ox - 600 - X, 370 - oy - Y); }));   // (an adopted one not there)
    const sides = [d, -d].map((dx) => x - 600 + dx).filter((X) => Math.abs(X) <= lim && !walkBlocks('nekojima').some((b) => yIn(b, [X, Y])));
    return [sides.find((X) => room(X) >= 40) ?? sides.sort((a, b) => room(b) - room(a))[0] ?? x - 600 + d, Y];
  };
  // away from home, each its doing by its pose there (2026-12-02, B1: asleep, the kittens tumbled, pounced and meowed, the black one
  // yawned, the ginger rolled about): sat, its own — the black one's yawn, the white one's slow blink, the ginger's tail swished, a
  // kitten's meow — purring but the kittens; curled up asleep, an ear flicked, its tail's tip twitched or a resettle, purring softly at
  // most, never a meow. What it does unasked (NEKO's idle) and as it answers a close-up's 「またね」 (NADE, its sound too): the home doings
  // (the pounce, the tumble, the roll, the stretch) in its own pose only. [fxc, ms, sound]
  const SAT = { kuro: ['nj-yawn', 2200, 'purr'], shiro: ['nj-blink', 2600, 'purr'], chatora: ['nj-swish', 1800, 'purr'], ko1: ['nj-meow', 1800, 'meow'], ko2: ['nj-meow', 1800, 'meow'], ko3: ['nj-meow', 1800, 'meow'] };
  const CURLED = ['nj-flick', 'nj-twitch', 'nj-settle'];
  const byPose = (t, id) => { const own = { fxc: t.fxc, ms: t.ms, snd: undefined }, [fxc, ms, snd] = SAT[id];
    const now = () => { const p = NEKO.poseOf(id); return p === 'home' ? own : p === 'curl' ? { fxc: CURLED[Math.floor(Math.random() * CURLED.length)], ms: 1600, snd: 'purr' } : { fxc, ms, snd }; };
    ['fxc', 'ms', 'snd'].forEach((k) => Object.defineProperty(t, k, { get: () => now()[k], enumerable: true })); };
  // the six on the ground walk about (NEKO.mount): their box and the hero's way to them read at the tap, from where they are then; what
  // they do by their pose then. The three up on a thing come down to the hero by their bond (2026-12-03, NEKOBOND): theirs read so too —
  // down off it, beside them, crouched to them (at home a step to the side, looking up). One adopted is gone from the island (§8.2)
  const cat = (id, name, more) => {
    const t = Object.assign({ id, name, box: box(id), kind: 'do', go: near(id), back: GROUND_CATS.includes(id) ? 0 : 1, pose: GROUND_CATS.includes(id) ? 'crouch' : 'look', fx: FX(id), over: 1 }, more);
    if (NEKO.ISLE.includes(id)) t.when = () => !NK.adopted(id);
    const home = t.go, up = () => !GROUND_CATS.includes(id) && NEKO.poseOf(id) === 'home', get = (f) => ({ get: f, enumerable: true });
    if (GROUND_CATS.includes(id)) { Object.defineProperties(t, { box: get(() => box(id)), go: get(() => beside(id, home)) }); byPose(t, id); }
    else if (NEKO.ISLE.includes(id)) Object.defineProperties(t, { box: get(() => box(id)), go: get(() => beside(id, home)), back: get(() => (up() ? 1 : 0)), pose: get(() => (up() ? 'look' : 'crouch')) });
    return t;
  };
  const nade = (id) => ({ card: id });   // its close-up (yDo opens it on arrival)
  return [
    cat('tora', '虎斑貓', Object.assign({ fxc: 'nj-purr', ms: 2600 }, nade('tora'))),
    cat('mike', '三花貓', Object.assign({ fxc: 'nj-meow', ms: 1800 }, nade('mike'))),
    cat('kuro', '黑貓', Object.assign({ fxc: 'nj-yawn', ms: 2200, go: near('kuro', -50) }, nade('kuro'))),
    cat('shiro', '白貓', Object.assign({ fxc: 'nj-blink', ms: 2600, go: near('shiro', 42) }, nade('shiro'))),
    cat('chatora', '橘貓', Object.assign({ fxc: 'nj-roll', ms: 2000, go: near('chatora', -50) }, nade('chatora'))),
    cat('hai', '灰貓', Object.assign({ fxc: 'nj-snub', ms: 1400, go: [STEPS.x - 600 + 40, 124] }, nade('hai'))),
    // the tuxedo asleep on the roof (ruling R11): woken by a tap, a sleepy chirp; unasked, asleep still — an ear, its tail, a resettle,
    // a soft purr at most
    cat('hachi', '黑白貓', { say: 'ニャ…？', fxc: 'nj-wake', ms: 2400, idle: { get fxc() { return CURLED[Math.floor(Math.random() * CURLED.length)]; }, ms: 1600, snd: 'purr' } }),
    cat('ko1', '小貓', Object.assign({ fxc: 'nj-bat', ms: 1800 }, nade('ko1'))),
    cat('ko2', '小貓', Object.assign({ fxc: 'nj-pounce', ms: 1400, go: near('ko2', 42) }, nade('ko2'))),
    cat('ko3', '小貓', Object.assign({ fxc: 'nj-tumble', ms: 1600, go: near('ko3', 44) }, nade('ko3'))),
    { id: 'bench', name: '長椅', box: [BENCH.x, BENCH.y - 28, BENCH.x + BENCH.w, BENCH.y + 24], kind: 'sit', seats: [BENCH.x + 30 - 600, BENCH.x + 70 - 600], top: 370 - BENCH.y, dep: BENCH.foot },
    { id: 'teibo', name: '堤防', box: [WALL.x0, WALL.top - 10, WALL.x1, F], kind: 'sit', seats: [20, 58, 96, 134].map((d) => WALL.x0 + d - 600), top: 370 - WALL.top, dep: 130, say: 'うみの かぜ…' },
    { id: 'hako', name: '魚箱', box: [HAKO[0][0], HAKO_TOP - 6, HAKO[1][0] + 40, HAKO_TOP + 24], kind: 'sit', seats: HAKO.map(([x]) => x + 20 - 600), top: 370 - HAKO_TOP, dep: 370 - HAKO_TOP - 22 },
    // up its steps to the top (FLIGHTS: by their foot), its bell rung there, not from below (2026-12-02, A5)
    { id: 'jinja', name: '貓神社', box: [STEPS.x - 64, STEPS.top - 60, STEPS.x + 64, F], kind: 'do', go: NEKO.BELL.slice(), back: 1, pose: 'bow', say: 'カランカラン', then: 'パンパン 🙏', fx: 'njJinja', fxc: 'nj-ring', ms: 2000,
      toast: '貓神社：島上的漁夫把貓當成守護神，祈求大漁和出海平安。兩邊不是狛犬，是一對石頭刻的貓（狛猫）；祠前放著大家供奉的小招財貓。' },
    { id: 'fuda', name: '牌子', box: [SIGN[0] - 4, SIGN[1] - 4, SIGN[0] + SIGN[2] + 4, SIGN[1] + SIGN[3] + 4], kind: 'do', go: [SIGN[0] + SIGN[2] / 2 - 600, 124], back: 1, pose: 'look', say: 'えさは だめ…',
      toast: '手寫的牌子：「ねこに えさを あげないで ください」——請不要餵貓。' },
    { id: 'fune', name: '健二的船', box: [BOAT.x - 62, BOAT.y - 56, BOAT.x + 62, F - 2], kind: 'do', go: NEKO.ARRIVE[0].slice(), back: 1, pose: 'look', open: (y) => NEKO.boatTap(y) },
    // ねこの会's stall (2026-12-03, spec §2): its table and its goods (みお behind it takes a tap on her as hers: TOWNEV.talk) — the hero to
    // the front of its table, turned to it, the bell of the ball on it, her talk; there but on a tour (packed up: a word of her hours)
    { id: 'nkStall', name: 'ねこの会', box: [NEKO.STALL.x0 - 4, NEKO.STALL.top - 32, NEKO.STALL.x1 + 2, NEKO.STALL.foot + 4], kind: 'do', go: NEKO.STALL.front.slice(), snd: 'suzu', when: () => Boolean(NEKO.stallNow()), open: (y) => NEKO.stallTap(y) }];
})();
