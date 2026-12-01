'use strict';
// ---------- ロイヤル・かもめ号 aboard: its deck and its dining room 「レストラン かもめ」 (2026-12-01;
// docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md §1.2, §2.1, §2.2) ----------
// The liner みなと漁港 has docked (CRUISE.shipSvg: its white decks and navy glass, the gold line, the red funnel with its black top and
// gold gull, the orange lifeboats, flags dressed overall) seen from on board — open while a tour is aboard (CRUISE.aboard; else shut,
// PLACE_SHUT, and a reload or a typed URL lands on the quay: placeLanding). Up its gangway off the quay and down it again, a way next
// door (WAYS harbor>deck, deck>harbor), the passengers after the hero.
// The deck (#/deck), side on as the places out of doors (F: the line its railing and its deck house stand on): over the white railing
// the harbour's water and みなと across it — the town along the shore and up its hill, the shrine's torii, 白鷺城 on its far hill, the
// red lighthouse at the end of its breakwater (its beam sweeping by night, the town's windows lit). On the deck, left to right: the
// gangway's gate 「乗下船口」, two lifeboats on their davits, a lifebuoy, the telescope (free: 無料), the pool (its water swaying, a ring
// afloat) with loungers and parasols behind it, the deck house — the restaurant's doors, the ship's bell, the door to the bridge
// 「関係者以外 立入禁止」 (only drawn: not to be gone through) — the wheelhouse over it with its mast, the funnel smoking now and then;
// flags dressed overall from the masthead, lit by night.
// The dining room (#/dining), a room at 45° as the town's (ISO): the buffet along its right wall under heat lamps — curry, salad,
// karaage, roast beef carved by the chef (drawn: no one of the town, no name, never speaking; his hands at it over the counter as 源さん's
// are), sushi, fruit, cake — four round tables in white cloths with four chairs each (16: the thirteen, the hero and 高橋 a seat of their
// own), portholes onto the sea in its left wall (the night outside laid over the day's by the clock: dn-night) beside the door out on
// deck, the menu's easel by it, palms in two corners, a chandelier hung over the middle of the room, 「レストラン かもめ」 in gold over
// the buffet.
const SHIP = (() => {
  const F = 236, f = (n) => n.toFixed(1), r1 = (n) => n.toFixed(1);
  const day = () => sceneClock(lightHour()).day >= 0.5;   // the light the scenes are drawn in (the sea, the lights): words by it
  // the ship's own colours, as CRUISE's shipArt has them: its white (and in shade), its glass (lit by night), the gold line, the navy, the red
  const W = hc('#f7f5ef', '#4c4e78'), Wd = hc('#e4e1d8', '#3c3e66'), GLASS = hc('#36557a', '#ffd98a'), GOLD = hs('#d9b25a', '#8a7a4a'), GOLDF = hc('#d9b25a', '#8a7a4a');
  const NAVY = hc('#22355c', '#141a38'), RED = hc('#c8453a', '#5a2030'), ORANGE = hc('#f08a3c', '#6a3a2a'), TEAK = hc('#b9824e', '#3a2c40'), RAIL = hc('#f6f4ee', '#5a5c88');
  const shadeR = 'fill="#2b1c12" fill-opacity=".1"';

  // ---- the deck (land x, y down) ----
  const GATE = [34, 112], BUOY = 142, BOATS = [[178, 302], [326, 450]], SCOPE = 478, LAMPS = [314, 848];
  const POOL = { back: 286, front: 330, b: [516, 724], fr: [500, 740] };   // its rim: the far edge's ends and the near edge's (the nearer, the wider)
  const CHAIRS = [548, 620, 692], CHAIR = { foot: 260, top: 246 }, PARASOLS = [584, 656];   // the loungers' middles (a seat each), their foot, their seat's top
  const HOUSE = 884, DOOR = [906, 984], BRIDGE_DOOR = [1120, 1154], BELL = 1082;

  // the far shore: the mountains (snow on the highest in winter), the green hills, the woods on them
  const ridge = (pts, base) => { let d = `M${pts[0][0]} ${base} L${pts[0][0]} ${pts[0][1]}`; for (let i = 1; i < pts.length - 1; i++) { const [x, y] = pts[i], [nx, ny] = pts[i + 1]; d += ` Q${x} ${y} ${f((x + nx) / 2)} ${f((y + ny) / 2)}`; } const [lx, ly] = pts[pts.length - 1]; return `${d} L${lx} ${ly} L${lx} ${base} Z`; };
  const lerp = (P, x) => { const i = Math.max(0, P.findIndex((q) => q[0] > x) - 1), [x0, y0] = P[i], [x1, y1] = P[i + 1] || P[i]; return y0 + (y1 - y0) * ((x - x0) / ((x1 - x0) || 1)); };
  const FARR = [[-20, 66], [70, 30], [170, 56], [300, 10], [420, 46], [520, 26], [640, 58], [760, 4], [880, 40], [1000, 18], [1120, 50], [1220, 34]];
  const HILL = [[-20, 104], [60, 92], [150, 100], [250, 82], [330, 68], [420, 92], [520, 102], [600, 98], [690, 76], [770, 60], [850, 84], [960, 98], [1080, 90], [1220, 100]];
  // a seeded stream of numbers: the town the same each time it is drawn
  const seq = (s) => () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  function shore() {
    const m = (typeof sceneDate === 'function' ? sceneDate() : new Date()).getMonth() + 1, winter = m === 12 || m <= 2;
    const snow = winter ? FARR.filter(([, y]) => y < 20).map(([x, y]) => `<path d="M${x - 22} ${y + 15} Q${x - 6} ${y - 1} ${x} ${y + 1} Q${x + 6} ${y - 1} ${x + 22} ${y + 15} q-8 -4 -11 2 q-5 -5 -9 0 q-5 -4 -8 -2 Z" ${hc('#f6f8fc', '#5a6090')}/>`).join('') : '';
    const rnd = seq(41); let woods = '';
    for (let x = -10; x < 900; x += 11) { const y = lerp(HILL, x); if (rnd() < 0.18) continue; const r = 4 + rnd() * 3.4;
      woods += `<circle cx="${f(x + rnd() * 6)}" cy="${f(y + 6 + rnd() * 9)}" r="${f(r)}" ${rnd() < 0.5 ? hc('#5f8a64', '#142034') : hc('#6e9870', '#16243a')}/>`; }
    return `<path d="${ridge(FARR, 124)}" ${hc('#b4c3d4', '#1e2448')}/>${snow}<rect x="-20" y="40" width="1240" height="84" fill="#fff" style="opacity:calc(.16 * var(--day))"/>
      <path d="${ridge(HILL, 124)}" ${hc('#7fa184', '#18243e')}/>${woods}<rect x="-20" y="96" width="1240" height="28" fill="#fff" style="opacity:calc(.1 * var(--day))"/>`;
  }
  // みなと along its shore and up the hill: houses (white walls, tiled roofs, a window or two lit by night), a block of flats, the
  // street lamps along the front; the shrine's red torii in the green; 白鷺城 on its hill (lit up by night)
  function town() {
    const rnd = seq(23), walls = ['#f4efe4', '#ece4d2', '#f2e8d6', '#e2e8ec', '#f0e0cc'], roofs = ['#4f5d78', '#6e5a48', '#b4543c', '#3f5a6a', '#5a5f6e', '#8a3a30'];
    let g = '';
    // rows: [the foot of their walls, from x, to x]: along the water, then up the hill's slope (fewer as it rises)
    [[104, 150, 470, 0.5], [104, 660, 860, 0.45], [110, 120, 560, 0.4], [114, -10, 470, 0.15], [116, 640, 880, 0.3], [122, -10, 470, 0], [122, 620, 890, 0]].forEach(([fy, a, b, skip]) => {
      for (let x = a; x < b;) { const w = 9 + rnd() * 8, h = 6 + rnd() * 5; if (rnd() < skip) { x += w + 3; continue; }
        const wc = walls[Math.floor(rnd() * walls.length)], rc = roofs[Math.floor(rnd() * roofs.length)], ty = fy - h, flat = rnd() < 0.18;
        g += `<rect x="${f(x)}" y="${f(ty)}" width="${f(w)}" height="${f(h)}" ${hc(wc, '#2a2c50')}/><rect x="${f(x + w - 2.4)}" y="${f(ty)}" width="2.4" height="${f(h)}" fill="#2b1c12" fill-opacity=".1"/>`
          + (flat ? `<rect x="${f(x - 0.6)}" y="${f(ty - 1.6)}" width="${f(w + 1.2)}" height="1.8" ${hc('#8a8f99', '#1c1e3c')}/>` : `<path d="M${f(x - 1.4)} ${f(ty + 0.4)} L${f(x + w * 0.5)} ${f(ty - 4.2)} L${f(x + w + 1.4)} ${f(ty + 0.4)} Z" ${hc(rc, '#1c1e3c')}/>`)
          + `<rect x="${f(x + 2)}" y="${f(ty + 2)}" width="2.2" height="2" ${hc('#8aa0b0', '#20223e')}/><rect class="lit" x="${f(x + 2)}" y="${f(ty + 2)}" width="2.2" height="2" style="opacity:calc(${rnd() < 0.7 ? '.04 + .96' : '0'} * (1 - var(--day)))"/>`
          + (w > 13 ? `<rect x="${f(x + w - 6)}" y="${f(ty + 2)}" width="2.2" height="2" ${hc('#8aa0b0', '#20223e')}/><rect class="lit" x="${f(x + w - 6)}" y="${f(ty + 2)}" width="2.2" height="2" style="opacity:calc(${rnd() < 0.6 ? '1' : '0'} * (1 - var(--day)))"/>` : '');
        x += w + 1.5 + rnd() * 3; }
    });
    // a block of flats and the 漁協's long shed on the front, their windows in rows
    const flats = (x, y, w, h) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" ${hc('#eceae2', '#2c2e54')}/><rect x="${x + w - 3}" y="${y}" width="3" height="${h}" fill="#2b1c12" fill-opacity=".1"/>`
      + Array.from({ length: Math.floor(h / 5) - 1 }, (_, r) => Array.from({ length: Math.floor(w / 5) - 1 }, (_, c) => `<rect class="lit" x="${x + 3 + c * 5}" y="${y + 3 + r * 5}" width="2" height="2" style="opacity:calc(${(c * 3 + r * 7) % 5 ? '.06 + .94' : '.03'} * (1 - var(--day)))"/>`).join('')).join('');
    g += flats(392, 90, 24, 32) + flats(700, 96, 20, 26) + `<rect x="220" y="114" width="46" height="8" ${hc('#c9a06a', '#2a2440')}/><path d="M216 114 L243 108 L270 114 Z" ${hc('#5a6470', '#15163a')}/>`;
    // the street lamps along the front: small lights by night
    g += [40, 120, 200, 290, 360, 440, 660, 740, 820].map((x) => `<circle class="glow" cx="${x}" cy="121" r="5" fill="url(#glw)"/><circle cx="${x}" cy="120.4" r=".9" fill="#ffe9b0" style="opacity:calc(1 - var(--day))"/>`).join('');
    // the torii up the green (稲荷神社's), trees about it; 白鷺城 on the far hill: its stone base, white walls, three tiers of grey roofs
    g += `<g>${[[318, 72, 5], [344, 74, 6], [326, 64, 4]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" ${hc('#4f7a58', '#121e34')}/>`).join('')}
      <path d="M327 76 V66 M337 76 V66" ${hs('#d0453c', '#5a2030')} stroke-width="1.8"/><path d="M323.5 64.6 Q332 63.4 340.5 64.6" fill="none" ${hs('#d0453c', '#5a2030')} stroke-width="2"/><path d="M325 67.6 H339" ${hs('#d0453c', '#5a2030')} stroke-width="1.2"/></g>`;
    g += `<g><ellipse class="glow" cx="770" cy="44" rx="34" ry="26" fill="url(#glw)"/>
      <path d="M752 64 L756 56 H784 L788 64 Z" ${hc('#b4aea2', '#3a3a5a')}/><rect x="758" y="46" width="24" height="10" ${hc('#f6f4ee', '#b8b4d8')}/><path d="M753 47.6 L759 42.4 H781 L787 47.6 Z" ${hc('#6a7486', '#2a2c50')}/>
      <rect x="762" y="36" width="16" height="7" ${hc('#f6f4ee', '#b8b4d8')}/><path d="M758 37.4 L764 32.4 H776 L782 37.4 Z" ${hc('#6a7486', '#2a2c50')}/><rect x="765.5" y="28" width="9" height="5" ${hc('#f6f4ee', '#b8b4d8')}/>
      <path d="M762 29.4 L770 22.4 L778 29.4 Z" ${hc('#6a7486', '#2a2c50')}/><circle cx="764.4" cy="28" r=".9" ${hc('#d9b25a', '#8a7a4a')}/><circle cx="775.6" cy="28" r=".9" ${hc('#d9b25a', '#8a7a4a')}/>
      ${[761, 767, 773, 779].map((x) => `<rect x="${x}" y="49" width="1.6" height="2.4" ${hc('#5a5248', '#ffe2a0')}/>`).join('')}</g>`;
    return g;
  }
  // the water across to the shore: its far band, the harbour's water, glints by day, the moon's glitter by night, two fishing boats
  // riding at anchor; the breakwater out to the red lighthouse — its lamp lit by night, its beam sweeping
  const boatArt = (x, y, c, k) => `<g class="fx-bob" style="animation-delay:-${k * 0.9}s;animation-duration:${2.8 + k * 0.5}s"><path d="M${x + 6} ${y - 18} V${y - 2}" ${hs('#6e4f3a', '#2c2440')} stroke-width="1.4"/><path d="M${x + 6} ${y - 16} l8 4" ${hs('#d0453c', '#5a2030')} stroke-width="1.4"/>
      <rect x="${x - 6}" y="${y - 10}" width="12" height="9" rx="1" ${hc('#f4f3ee', '#4a4c72')}/><rect x="${x - 4}" y="${y - 8}" width="3.6" height="3" ${hc('#9fc6d6', '#ffe2a0')}/><rect x="${x + 1}" y="${y - 8}" width="3.6" height="3" ${hc('#9fc6d6', '#ffe2a0')}/>
      <path d="M${x - 20} ${y - 1} Q${x} ${y + 1} ${x + 20} ${y - 3} L${x + 15} ${y + 6} H${x - 15} Z" ${hc(c, '#2a2c50')}/><path d="M${x - 19} ${y} Q${x} ${y + 2} ${x + 19} ${y - 2}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1"/></g>
    <path d="M${x - 16} ${y + 7} h12 M${x + 2} ${y + 8} h10" ${hs('#ffffff', '#5a6aa0')} stroke-width="1" stroke-opacity=".5"/>`;
  function sea() {
    return `<path class="sea-far" d="M-20 122 H1220 V132 H-20 Z"/><path class="sea" d="M-20 130 H1220 V${F} H-20 Z"/>
      <rect x="-20" y="130" width="1240" height="26" fill="#fff" style="opacity:calc(.08 * var(--day))"/>
      ${[[60, 150, 34], [250, 176, 46], [430, 140, 28], [520, 206, 40], [700, 160, 36], [820, 196, 30], [120, 214, 44], [380, 226, 30]].map(([x, y, l], i) => `<path class="glint" d="M${x} ${y} h${l}" style="--w:-${(i * 0.7).toFixed(1)}s"/>`).join('')}
      ${moonGlitter(700, 132, 230)}
      ${town()}
      <path d="M462 126 L612 121 L618 128 L462 132 Z" ${hc('#b4ad9e', '#2a2c48')}/>${Array.from({ length: 9 }, (_, k) => `<path d="M${470 + k * 16} 126 v4.4" ${hs('#9a958a', '#20223e')} stroke-width=".8"/>`).join('')}
      <g><path d="M597 123 L599.4 86 H604.6 L607 123 Z" ${hc('#f4f1ea', '#4a4c72')}/>${[0, 1, 2].map((k) => `<path d="M${597.6 + k * 0.6} ${96 + k * 9.6} H${606.4 - k * 0.6} V${100.4 + k * 9.6} H${597.6 + k * 0.6} Z" ${hc('#d0453c', '#5a2030')}/>`).join('')}
        <path d="M603.4 86 H604.6 L607 123 H604.6 Z" fill="#2b1c12" fill-opacity=".1"/><rect x="597.4" y="84" width="9.2" height="2" ${hc('#3a4254', '#1c2240')}/><rect x="599" y="78.4" width="6" height="5.6" ${hc('#cfe6ec', '#fff3b0')}/>
        <path d="M598.4 78.6 Q602 72.4 605.6 78.6 Z" ${hc('#d0453c', '#5a2030')}/><circle class="glow" cx="602" cy="81" r="16" fill="url(#glw)"/>
        <path class="glow fx-sweep" d="M602 81 L860 40 L860 122 Z" fill="url(#dkBeam)" style="transform-origin:602px 81px;opacity:calc((1 - var(--day)) * .5)"/></g>
      ${boatArt(390, 150, '#3f7ac8', 0)}${boatArt(800, 174, '#d0574b', 1)}`;
  }
  // ---- the liner's own: the funnel (behind), the wheelhouse with its mast, the flags dressed overall, the lifeboats, the deck house ----
  // the funnel as the harbour's (leaning the same way): red, its black top, the gold band and the gold gull; smoke now and then
  function funnel() {
    const puffs = [[1050, -102, 9, 0], [1044, -106, 12, 0.5], [1056, -104, 8, 1.0], [1048, -110, 10, 1.5]].map(([x, y, r, d]) => `<circle class="dk-puff" cx="${x}" cy="${y}" r="${r}" fill="#fff" style="animation-delay:${d}s"/>`).join('');
    return `<g aria-hidden="true">${puffs}</g>
      <path d="M970 56 L997 -92 H1097 L1088 56 Z" ${RED}/><path d="M1068 -92 H1097 L1088 56 H1058 Z" ${shadeR}/><path d="M979 46 L1003 -86" stroke="#fff" stroke-opacity=".22" stroke-width="4" stroke-linecap="round"/>
      <path d="M997 -92 H1097 L1095.6 -70 H993 Z" ${hc('#2b2b33', '#121226')}/><path d="M994 -93.6 H1100" ${hs('#3a3a44', '#1c1c34')} stroke-width="3"/><path d="M993.6 -73.4 H1095.6" ${GOLD} stroke-width="1.6"/>
      <path d="M1016 -30 q12 -15 24 0 q12 -15 24 0" fill="none" ${GOLD} stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="M981 -4 H1091.6" ${GOLD} stroke-width="3.6"/>`;
  }
  // the wheelhouse over the deck house: its long band of windows under a visor, the bridge wing out at its left with its green light,
  // the name in gold on navy under the windows; on its roof the mast — yard, radar turning, horn, the masthead light
  function wheelhouse() {
    const mull = Array.from({ length: 15 }, (_, k) => { const x = 932 + k * 19; return `M${x} 64 L${x - 4} 96`; }).join(' ');
    return `<rect x="890" y="40" width="330" height="9" ${Wd}/><rect x="900" y="48" width="320" height="82" ${W}/>
      <path d="M914 58 H1220 V64 H910 Z" ${Wd}/><rect x="918" y="63" width="302" height="34" ${GLASS}/><path d="${mull}" ${hs('#f7f5ef', '#4c4e78')} stroke-width="2"/>
      <path d="M930 66 L948 66 L928 94 L910 94 Z M1040 66 L1052 66 L1032 94 L1020 94 Z" fill="#fff" style="opacity:calc(.22 * var(--day))"/><rect x="918" y="94" width="302" height="3" fill="#2b1c12" fill-opacity=".16"/>
      <path d="M868 100 H912 V96 H872 Z" ${Wd}/><path d="M870 96 V86 M880 96 V86 M890 96 V86 M900 96 V86" ${hs('#f7f5ef', '#5a5c88')} stroke-width="1.4"/><path d="M868 86 H912" ${hs('#f7f5ef', '#5a5c88')} stroke-width="1.8"/>
      <rect x="871" y="88" width="6" height="7" rx="1" ${hc('#3f9a6a', '#5ad07a')}/><circle class="glow" cx="874" cy="91" r="12" fill="url(#glw)"/>
      <rect x="958" y="104" width="168" height="16" rx="2" ${NAVY}/><rect x="960.5" y="106.5" width="163" height="11" rx="1.4" fill="none" ${GOLD} stroke-width=".8"/>
      <text x="1042" y="116" text-anchor="middle" font-size="10.4" font-weight="800" letter-spacing="2.6" ${GOLDF} font-family="system-ui, sans-serif">ROYAL KAMOME</text>
      <rect x="900" y="124" width="320" height="6" fill="#2b1c12" fill-opacity=".1"/>
      <path d="M1168 40 V-50" ${hs('#e9e6dc', '#4a4c72')} stroke-width="3.2"/><path d="M1150 -28 H1186" ${hs('#e9e6dc', '#4a4c72')} stroke-width="2.4"/><rect x="1160" y="2" width="16" height="4" ${Wd}/>
      <g class="dk-radar"><rect x="1150" y="-6" width="36" height="5" rx="2" ${hc('#3a3a44', '#1c1c34')}/></g><path d="M1168 -1 V2" ${hs('#3a3a44', '#1c1c34')} stroke-width="2"/>
      <path d="M1170 18 h8 l4 -3 v8 l-4 -3 h-8 Z" ${hc('#c9c4b8', '#3a3c5e')}/><circle cx="1168" cy="-53" r="3.4" ${hc('#f6f3ec', '#fff3c0')}/><circle class="glow" cx="1168" cy="-53" r="14" fill="url(#glw)"/>`;
  }
  // flags dressed overall from the masthead down to the first davit, little pennants in turn (as the harbour's), the lights strung with
  // them lit by night
  function flagLine() {
    const P0 = [1168, -50], C = [640, 126], P1 = [184, 146], at = (t) => [0, 1].map((i) => (1 - t) * (1 - t) * P0[i] + 2 * (1 - t) * t * C[i] + t * t * P1[i]), n = 36;
    const cols = ['#d0453c', '#e6c23a', '#3f7ac8', '#4f9a6a', '#f6f4ee'];
    let flags = '', lamps = '';
    for (let k = 0; k < n; k++) { const t = (k + 0.5) / n, [x, y] = at(t);
      flags += `<g class="fx-sway" style="animation-duration:${(2.2 + (k % 4) * 0.3).toFixed(1)}s;animation-delay:-${(k * 0.37).toFixed(2)}s"><path d="M${f(x - 3.4)} ${f(y)} h6.8 l-3.4 8.4 Z" ${hc(cols[k % cols.length], '#3a3458')}/></g>`;
      if (k % 2) { const [lx, ly] = at((k + 1) / n); lamps += `<circle cx="${f(lx)}" cy="${f(ly + 0.6)}" r="1.4" fill="#ffe9b0" style="opacity:calc(1 - var(--day))"/><circle class="glow" cx="${f(lx)}" cy="${f(ly)}" r="7" fill="url(#glw)"/>`; } }
    return `<path d="M${P0} Q${C} ${P1}" fill="none" ${hs('#4a4a55', '#2a2c50')} stroke-width=".9"/>${flags}${lamps}`;
  }
  // the lifeboats hung out over the side on their white davits, orange as the harbour sees them: their covered tops, a white band,
  // windows, the ship's name and their numbers; a gull on a davit's head
  function boats() {
    return BOATS.map(([x0, x1], k) => {
      const da = x0 + 12, db = x1 - 12, davit = (x, s) => `<path d="M${x} ${F} V146 Q${x} 134 ${x + s * 12} 134" fill="none" ${hs('#f7f5ef', '#5a5c88')} stroke-width="4.4" stroke-linecap="round"/><path d="M${x + 1.4} ${F} V146" stroke="#2b1c12" stroke-opacity=".1" stroke-width="1.4"/><circle cx="${x + s * 12}" cy="135" r="2.2" ${hc('#c9c4b8', '#3a3c5e')}/>`;
      return `${davit(da, 1)}${davit(db, -1)}<path d="M${da + 12} 136 V164 M${db - 12} 136 V164" ${hs('#4a4a55', '#2a2c50')} stroke-width="1"/>
        <path d="M${x0} 176 V170 Q${x0 + 2} 162 ${x0 + 14} 162 H${x1 - 14} Q${x1 - 2} 162 ${x1} 170 V176 Z" ${ORANGE}/><path d="M${x0 + 6} 165 Q${(x0 + x1) / 2} 158 ${x1 - 6} 165" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>
        ${Array.from({ length: 6 }, (_, i) => `<rect x="${x0 + 18 + i * 16}" y="166.6" width="9" height="5" rx="1.6" ${hc('#36557a', '#2a2c50')}/>`).join('')}
        <path d="M${x0 - 3} 176 H${x1 + 3} Q${x1 + 4} 182 ${x1 - 6} 192 Q${x1 - 12} 198 ${x1 - 24} 198 H${x0 + 24} Q${x0 + 12} 198 ${x0 + 6} 192 Q${x0 - 4} 182 ${x0 - 3} 176 Z" ${ORANGE}/>
        <rect x="${x0 - 2}" y="176" width="${x1 - x0 + 4}" height="3.4" ${W}/><path d="M${x0 + 4} 189 H${x1 - 4}" stroke="#2b1c12" stroke-opacity=".14" stroke-width="2"/>
        <text x="${x0 + 14}" y="187.6" font-size="6.4" font-weight="800" ${hc('#22355c', '#c9c2e8')} font-family="system-ui, sans-serif">ROYAL KAMOME</text><text x="${x1 - 10}" y="188" text-anchor="middle" font-size="7.4" font-weight="800" ${hc('#22355c', '#c9c2e8')} font-family="system-ui, sans-serif">${k + 1}</text>`;
    }).join('') + `<g transform="translate(${BOATS[1][1] - 12} 132)"><path d="M-6 0 Q-3 -6 3 -5 Q7 -3 6 1 Q3 3 -2 2.4 Z" ${hc('#f6f6f2', '#7a7ea8')}/><path d="M-4 -1 Q0 -4 4 -2 Q1 1 -4 -1 Z" ${hc('#b4bac4', '#5a5e88')}/><circle cx="4.6" cy="-4.6" r="2.6" ${hc('#f6f6f2', '#7a7ea8')}/><circle cx="5.4" cy="-5.2" r=".6" fill="#2b2420"/><path d="M7 -4.6 l3 .6 l-3 .8 Z" ${hc('#e6c23a', '#5a4a3a')}/></g>`;
  }
  // the deck house at the right end: the restaurant's doors under a navy awning with its name over them, brass lamps either side, a
  // potted palm; a row of windows; the ship's bell on its bracket; the bridge's door, its plate 「関係者以外 立入禁止」; the gold line
  function house() {
    const [d0, d1] = DOOR, dm = (d0 + d1) / 2, [b0, b1] = BRIDGE_DOOR, bm = (b0 + b1) / 2;
    const scallops = Array.from({ length: 10 }, (_, i) => `M${d0 - 8 + i * 9.6} 162 q4.8 5 9.6 0`).join(' ');
    const lamp = (x) => `<path d="M${x} 178 h-3" ${hs('#a8823e', '#4a3a3a')} stroke-width="1.4"/><rect x="${x - 6}" y="174" width="6" height="10" rx="1.4" ${hc('#f4e6c4', '#ffe2a0')}/><path d="M${x - 7} 174 h8 M${x - 7} 184 h8" ${hs('#a8823e', '#4a3a3a')} stroke-width="1.4"/><circle class="glow" cx="${x - 3}" cy="179" r="20" fill="url(#glw)"/>`;
    return `<rect x="${HOUSE}" y="128" width="${1220 - HOUSE}" height="${F - 128}" ${W}/><rect x="${HOUSE}" y="128" width="${1220 - HOUSE}" height="6" ${Wd}/><rect x="${HOUSE}" y="${F - 8}" width="${1220 - HOUSE}" height="8" ${Wd}/>
      <path d="M${HOUSE} ${F - 10} H1220" ${GOLD} stroke-width="1.8"/><rect x="${HOUSE}" y="128" width="4" height="${F - 128}" fill="#2b1c12" fill-opacity=".08"/>
      <rect x="${d0 - 6}" y="136" width="${d1 - d0 + 12}" height="17" rx="2" ${NAVY}/><rect x="${d0 - 4}" y="138" width="${d1 - d0 + 8}" height="13" rx="1.4" fill="none" ${GOLD} stroke-width=".7"/>
      <path d="M${d0 + 1} 146.4 q2.6 -3 5.2 0 q2.6 -3 5.2 0" fill="none" ${GOLD} stroke-width="1.6" stroke-linecap="round"/>
      <text x="${dm + 6}" y="148.6" text-anchor="middle" font-size="9.4" font-weight="700" ${GOLDF} ${SERIF}>レストラン かもめ</text>
      <path d="M${d0 - 10} 153 H${d1 + 10} L${d1 + 13} 162 H${d0 - 13} Z" ${NAVY}/><path d="${scallops}" ${NAVY}/><path d="M${d0 - 12} 161.6 H${d1 + 12}" ${GOLD} stroke-width="1"/><path d="M${d0 - 10} 154.4 H${d1 + 10}" stroke="#fff" stroke-opacity=".18" stroke-width="1.6"/>
      <rect x="${d0}" y="164" width="${d1 - d0}" height="${F - 164}" ${hc('#8a6a3a', '#3a3048')}/>
      ${[d0 + 4, dm + 1].map((x) => `<rect x="${x}" y="168" width="${(d1 - d0) / 2 - 5}" height="${F - 170}" ${hc('#cfe0e6', '#ffd98a')}/><rect x="${x}" y="168" width="${(d1 - d0) / 2 - 5}" height="${F - 170}" fill="#ffe8b0" style="opacity:calc(.25 * var(--day))"/><path d="M${x + 3} 172 l9 14" stroke="#fff" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/>`).join('')}
      <path d="M${dm - 3} 196 h-10 M${dm + 4} 196 h10" ${hs('#d9b25a', '#8a7a4a')} stroke-width="2.2" stroke-linecap="round"/><path d="M${d0} 168 H${d1}" stroke="#2b1c12" stroke-opacity=".2" stroke-width="2"/>
      ${lamp(d0 - 6)}${lamp(d1 + 12)}
      ${[1004, 1036].map((x) => `<rect x="${x}" y="150" width="26" height="26" rx="5" ${hc('#e4e1d8', '#3c3e66')}/><rect x="${x + 2.4}" y="152.4" width="21.2" height="21.2" rx="4" ${GLASS}/><path d="M${x + 5} 156 l7 10" stroke="#fff" stroke-opacity=".4" stroke-width="1.6" stroke-linecap="round"/>`).join('')}
      <g data-fx="dkbell"><path d="M${BELL + 12} 140 h-12 v4" fill="none" ${hs('#a8823e', '#4a3a3a')} stroke-width="2.4"/><rect x="${BELL + 10}" y="136" width="4" height="10" rx="1" ${hc('#a8823e', '#4a3a3a')}/>
        <g class="dk-bell"><path d="M${BELL - 7} 166 Q${BELL - 7} 148 ${BELL} 147 Q${BELL + 7} 148 ${BELL + 7} 166 L${BELL + 9} 170 H${BELL - 9} Z" ${hc('#d9a83a', '#7a6438')}/><path d="M${BELL - 8} 168 H${BELL + 8}" ${hs('#b8862a', '#5a4a30')} stroke-width="1.6"/>
          <path d="M${BELL - 4.6} 151 Q${BELL - 5.4} 158 ${BELL - 5.6} 165" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round"/><rect x="${BELL - 1.4}" y="144" width="2.8" height="4" ${hc('#b8862a', '#5a4a30')}/>
          <path d="M${BELL} 170 V190" ${hs('#e8dcc0', '#6a6488')} stroke-width="1.6"/><path d="M${BELL - 1.6} 182 l1.6 2 l1.6 -2 l-1.6 2 Z M${BELL - 1.6} 186 l1.6 2 l1.6 -2" fill="none" ${hs('#c9b48a', '#5a5478')} stroke-width=".8"/><circle cx="${BELL}" cy="192" r="2.2" ${hc('#e8dcc0', '#6a6488')}/></g></g>
      <rect x="${b0 - 3}" y="164" width="${b1 - b0 + 6}" height="${F - 164}" rx="7" ${Wd}/><rect x="${b0}" y="167" width="${b1 - b0}" height="${F - 167}" rx="5" ${W}/><rect x="${b0}" y="167" width="3" height="${F - 167}" fill="#2b1c12" fill-opacity=".08"/>
      <circle cx="${bm}" cy="179" r="5.6" ${hc('#c9c4b8', '#3a3c5e')}/><circle cx="${bm}" cy="179" r="4" ${GLASS}/><path d="M${bm - 2} 177 l2.4 2.4" stroke="#fff" stroke-opacity=".5" stroke-width="1"/>
      <rect x="${bm - 35}" y="145" width="70" height="15" rx="1.4" fill="#fbfaf6"/><rect x="${bm - 34}" y="146" width="68" height="13" rx="1" fill="none" stroke="#c8322a" stroke-width="1"/>
      <text x="${bm}" y="155.6" text-anchor="middle" font-size="7" font-weight="800" fill="#2b2b33" font-family="'Hiragino Sans', 'Noto Sans JP', sans-serif">関係者以外 <tspan fill="#c8322a">立入禁止</tspan></text>
      <circle cx="${bm}" cy="199" r="7.4" fill="#fbfaf6"/><circle cx="${bm}" cy="199" r="6.2" fill="#c8322a"/><rect x="${bm - 4.2}" y="197.6" width="8.4" height="2.8" rx=".6" fill="#fbfaf6"/>
      <path d="M${b1 - 4} 214 h-6" ${hs('#9aa0a8', '#3a3c5e')} stroke-width="2.4" stroke-linecap="round"/><rect x="${b0 - 4}" y="${F - 3}" width="${b1 - b0 + 8}" height="3" ${hc('#c9c4b8', '#3a3c5e')}/>`;
  }
  // the gangway's gate at the deck's left end: its posts, the gate swung open, the canopy over it with 「乗下船口」 under it; through it
  // the top of the gangway going down — its handrails and treads — out of sight under the deck's edge
  function gate() {
    const [a, b] = GATE, m = (a + b) / 2;
    const treads = Array.from({ length: 6 }, (_, i) => { const t = i / 6, y = 206 + t * 30, xa = a + 6 - t * 26, xb = b - 10 - t * 26; return `M${f(xa)} ${f(y)} H${f(xb)}`; }).join(' ');
    return `<path d="M${a + 4} 204 L${b - 6} 204 L${b - 32} ${F + 2} L${a - 22} ${F + 2} Z" ${hc('#c9c2b4', '#3a3c62')}/><path d="${treads}" stroke="#2b1c12" stroke-opacity=".22" stroke-width="1.2"/>
      <path d="M${a + 2} 190 L${a - 26} 226 M${b - 4} 190 L${b - 30} 226" fill="none" ${hs('#f7f5ef', '#6a6c98')} stroke-width="2.2"/><path d="M${a + 2} 190 V204 M${b - 4} 190 V204" ${hs('#f7f5ef', '#6a6c98')} stroke-width="1.6"/>
      <path d="M${a - 4} ${F} V146 M${b + 4} ${F} V146" ${hs('#e9e6dc', '#4a4c72')} stroke-width="2.4"/>
      <path d="M${a - 10} 148 L${a} 136 H${b} L${b + 10} 148 Z" ${NAVY}/>${Array.from({ length: 5 }, (_, i) => `<path d="M${a + 4 + i * 17} 136.6 L${a - 2 + i * 19.4} 148 H${a + 7 + i * 19.4} L${a + 12 + i * 17} 136.6 Z" ${hc('#f6f4ee', '#4c4e78')}/>`).join('')}
      <path d="${Array.from({ length: 9 }, (_, i) => `M${a - 10 + i * 11.4} 148 q5.7 5 11.4 0`).join(' ')}" ${NAVY}/><path d="M${a - 10} 148 H${b + 10}" ${GOLD} stroke-width="1"/>
      <rect x="${a + 6}" y="152" width="${b - a - 12}" height="15" rx="1.6" ${NAVY}/><text x="${m}" y="163" text-anchor="middle" font-size="9.4" font-weight="700" fill="#fbfaf6" font-family="'Hiragino Sans', 'Noto Sans JP', sans-serif">乗下船口</text>
      <path d="M${a + 12} 152 V148 M${b - 12} 152 V148" ${hs('#d9b25a', '#8a7a4a')} stroke-width="1"/>
      <rect x="${a - 4}" y="196" width="5" height="${F - 196}" ${RAIL}/><rect x="${b - 1}" y="196" width="5" height="${F - 196}" ${RAIL}/><circle cx="${a - 1.5}" cy="195" r="3" ${GOLDF}/><circle cx="${b + 1.5}" cy="195" r="3" ${GOLDF}/>
      <path d="M${b - 1} 200 l-12 -3 V229 l12 3" fill="none" ${hs('#f7f5ef', '#6a6c98')} stroke-width="1.6"/><path d="M${b - 13} 205 l12 3 M${b - 13} 213 l12 3 M${b - 13} 221 l12 3" ${hs('#f7f5ef', '#6a6c98')} stroke-width="1"/>`;
  }
  // the white railing along the back (the world's left edge to the gate, the gate to the deck house): stanchions, two wires, the teak
  // cap rail, the toe board; the deck's lamps on it (lit by night), the lifebuoy on it by the gate
  function railing() {
    const run = ([a, b]) => { let st = ''; for (let x = a + 8; x < b - 2; x += 24) st += `<rect x="${x - 1.5}" y="198" width="3" height="${F - 198}" ${RAIL}/><rect x="${x + 0.6}" y="198" width=".9" height="${F - 198}" fill="#2b1c12" fill-opacity=".1"/>`;
      return `<path d="M${a} 209 H${b} M${a} 221 H${b}" ${hs('#dcd8d0', '#5a5c88')} stroke-width="1.2"/>${st}<rect x="${a}" y="230" width="${b - a}" height="${F - 230}" ${RAIL}/>`
        + `<rect x="${a}" y="192" width="${b - a}" height="6" rx="2" ${TEAK}/><path d="M${a} 193.4 H${b}" stroke="#fff" stroke-opacity=".3" stroke-width="1"/><rect x="${a}" y="196.6" width="${b - a}" height="1.4" fill="#2b1c12" fill-opacity=".2"/>`; };
    const lamp = (x) => `<rect x="${x - 2}" y="178" width="4" height="${F - 178}" ${RAIL}/><rect x="${x - 4}" y="${F - 4}" width="8" height="4" ${hc('#c9c4b8', '#3a3c5e')}/><circle cx="${x}" cy="172" r="6.4" ${hc('#f4f1ea', '#ffe9b0')}/><path d="M${x - 5} 168 a6.4 6.4 0 0 1 6 -2.6" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.2"/><rect x="${x - 3}" y="177" width="6" height="2.4" ${hc('#a8823e', '#4a3a3a')}/><circle class="glow" cx="${x}" cy="172" r="30" fill="url(#glw)"/>`;
    return run([-20, GATE[0] - 4]) + run([GATE[1] + 4, HOUSE]) + LAMPS.map(lamp).join('');
  }
  const buoy = () => `<g data-fx="dkbuoy"><g class="dk-buoy"><path d="M${BUOY - 6} 196 h12" ${hs('#9aa0a8', '#3a3c5e')} stroke-width="2"/><circle cx="${BUOY}" cy="211" r="11" fill="none" ${hs('#f06a2c', '#6a3028')} stroke-width="6"/>
      <path d="M${BUOY + 7.8} 203.2 A11 11 0 0 1 ${BUOY + 7.8} 218.8 M${BUOY - 7.8} 203.2 A11 11 0 0 0 ${BUOY - 7.8} 218.8" fill="none" ${hs('#f7f5ef', '#8a8cb0')} stroke-width="6"/>
      <circle cx="${BUOY}" cy="211" r="14" fill="none" ${hs('#e8dcc0', '#6a6488')} stroke-width=".8" stroke-dasharray="4 3"/><path d="M${BUOY - 6} 205 a8 8 0 0 1 6 -2.6" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.4"/></g></g>`;
  // the deck: teak planks along the ship (their seams nearer and wider apart as they come to us, butted in turn), the white waterway at
  // the railing's foot; lamplight pooled on it by night
  function floor() {
    let d = '', y = F + 5, k = 0, joints = '';
    while (y < 372) { const h = 5 + k * 0.85; y += h; d += `M-20 ${f(y)} H1220 `; const w = 70 + k * 14; for (let x = -20 + ((k * 37) % w); x < 1220; x += w) joints += `M${f(x)} ${f(y - h)} v${f(h)} `; k++; }
    return `<rect x="-20" y="${F}" width="1240" height="${370 - F + 4}" ${hc('#c99a62', '#3c3452')}/><path d="${d}" fill="none" ${hs('#a8784a', '#2c2640')} stroke-width="1"/><path d="${joints}" fill="none" ${hs('#a8784a', '#2c2640')} stroke-width=".8"/>
      <rect x="-20" y="${F}" width="1240" height="5" ${hc('#ebe6dc', '#45476e')}/><rect x="-20" y="${F + 5}" width="1240" height="2.4" fill="#2b1c12" fill-opacity=".1"/>
      <path d="M-20 ${F + 16} H1220 M-20 ${F + 44} H1220" stroke="#fff" stroke-width="5" style="opacity:calc(.05 * var(--day))"/>
      ${LAMPS.map((x) => lightPool(x, F + 14, 60)).join('')}${lightPool((DOOR[0] + DOOR[1]) / 2, F + 12, 70)}`;
  }
  // the pool: the deck's tiled rim round it, the tiles down its far side, the water — light swaying over it, ripples, a ring afloat —
  // the ladder's rails at its far right, lit from inside by night; splashed (dkpool), drops up out of it
  function pool() {
    const { back: bk, front: fr, b: [b0, b1], fr: [f0, f1] } = POOL, bm = (b0 + b1) / 2, ins = (q) => [b0 + (f0 - b0) * q + 8 - 2 * q, b1 + (f1 - b1) * q - 8 + 2 * q];
    const water = `M${f0 + 8} ${fr - 5} L${b0 + 6} ${bk + 5} H${b1 - 6} L${f1 - 8} ${fr - 5} Z`;
    const waves = Array.from({ length: 6 }, (_, i) => { const y = bk + 14 + i * 5.6, [xa, xb] = ins((y - bk) / (fr - bk)); let p = `M${f(xa + 4)} ${f(y)}`; for (let x = xa + 4; x < xb - 14; x += 14) p += ` q3.5 -2 7 0 t7 0`; return p; }).join(' ');
    return `<defs><clipPath id="dkPoolClip"><path d="${water}"/></clipPath><radialGradient id="dkPoolGlow"><stop offset="0" stop-color="#9af2ff" stop-opacity=".75"/><stop offset=".6" stop-color="#5ad6f0" stop-opacity=".3"/><stop offset="1" stop-color="#5ad6f0" stop-opacity="0"/></radialGradient></defs>
      <path d="M${f0 - 6} ${fr + 4} L${b0 - 5} ${bk - 3} H${b1 + 5} L${f1 + 6} ${fr + 4} Z" ${hc('#eef3f4', '#4e5684')}/><path d="M${f0 - 6} ${fr + 4} L${b0 - 5} ${bk - 3} H${b1 + 5} L${f1 + 6} ${fr + 4}" fill="none" stroke="#2b1c12" stroke-opacity=".12" stroke-width="1"/>
      <path d="${Array.from({ length: 19 }, (_, i) => `M${f(b0 - 4 + i * (b1 - b0 + 8) / 18)} ${bk - 3} v4`).join(' ')}" ${hs('#c4d4da', '#3a4270')} stroke-width=".8"/>
      <path d="${water}" ${hc('#4fb8d0', '#1f5c86')}/>
      <g clip-path="url(#dkPoolClip)"><rect x="${b0}" y="${bk + 4}" width="${b1 - b0}" height="9" ${hc('#3f9ab8', '#1a4a6e')}/><path d="${Array.from({ length: 22 }, (_, i) => `M${b0 + i * 10} ${bk + 4} v9`).join(' ')} M${b0} ${bk + 8.5} H${b1}" ${hs('#6cc4dc', '#2a5a80')} stroke-width=".6"/>
        <rect x="${f0}" y="${bk + 12}" width="${f1 - f0}" height="${fr - bk}" ${hc('#62cce0', '#2a6a98')}/><path d="M${f0} ${fr - 10} H${f1}" stroke="#2b1c12" stroke-opacity=".06" stroke-width="10"/>
        <g class="dk-sway"><path d="${waves}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.3" stroke-linecap="round"/></g>
        <ellipse class="glow" cx="${bm}" cy="${(bk + fr) / 2 + 4}" rx="${(f1 - f0) / 2}" ry="${(fr - bk) / 2}" fill="url(#dkPoolGlow)"/>
        ${[0, 1, 2].map((k) => `<ellipse class="fx-ripple" cx="${bm - 60 + k * 58}" cy="${bk + 24 + (k % 2) * 8}" rx="12" ry="2.4" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1" style="animation-delay:-${(k * 1.2).toFixed(1)}s"/>`).join('')}</g>
      <g class="fx-bob" style="animation-duration:3.4s"><ellipse cx="${bm - 58}" cy="${bk + 26}" rx="11" ry="4.4" fill="none" ${hs('#f27a9a', '#6a3a58')} stroke-width="4"/><path d="M${bm - 66} ${bk + 23.4} a11 4.4 0 0 1 6 -2 M${bm - 50} ${bk + 28.6} a11 4.4 0 0 1 -6 2" fill="none" ${hs('#f7f5ef', '#8a8cb0')} stroke-width="4"/></g>
      ${[b1 - 34, b1 - 22].map((x) => `<path d="M${x} ${bk + 14} V${bk - 4} Q${x} ${bk - 12} ${x - 6} ${bk - 12} Q${x - 11} ${bk - 12} ${x - 11} ${bk - 6}" fill="none" ${hs('#d8dde2', '#6a6c98')} stroke-width="2"/>`).join('')}
      <path d="M${b1 - 34} ${bk + 4} H${b1 - 22} M${b1 - 34} ${bk + 9} H${b1 - 22}" ${hs('#d8dde2', '#6a6c98')} stroke-width="1.2"/>
      <g data-fx="dkpool">${[[-10, 0, 3], [-4, -2, 2.4], [4, -1, 3.2], [10, 1, 2.2], [0, 2, 2.8], [-14, 2, 2], [14, 3, 2.4]].map(([dx, dy, r], i) => `<circle class="dk-drop" cx="${bm + dx * 1.6 - 6}" cy="${fr - 9 + dy}" r="${r}" ${hc('#e6f8fc', '#9ad8f0')} style="--dx:${dx * 1.4}px;animation-delay:${(i % 3) * 0.06}s"/>`).join('')}</g>`;
  }
  // the telescope by the railing (free: 無料), seen side on: its pedestal and foot, the viewer on its yoke looking out to sea — its hood
  // and lens at the front, the eyepiece and its rubber cup at the back, toward the one looking; panned about when looked through (dkscope)
  const scope = () => { const x = SCOPE; return `${groundShade(x, F + 9, 14, 2.6)}<path d="M${x - 9} ${F + 8} h18 l-2 -4 h-14 Z" ${hc('#2f4a7a', '#1c2240')}/><path d="M${x - 4} ${F + 4} L${x - 2.6} 214 H${x + 2.6} L${x + 4} ${F + 4} Z" ${hc('#2f4a7a', '#1c2240')}/><path d="M${x + 1.6} ${F + 4} L${x + 1.2} 214 H${x + 2.6} L${x + 4} ${F + 4} Z" fill="#000" fill-opacity=".15"/>
      <rect x="${x - 6}" y="221" width="12" height="9" rx="1" fill="#fbfaf6"/><text x="${x}" y="228" text-anchor="middle" font-size="5.6" font-weight="800" fill="#c8322a" font-family="'Hiragino Sans', 'Noto Sans JP', sans-serif">無料</text>
      <path d="M${x - 5} 215 L${x - 3.4} 207 M${x + 5} 215 L${x + 3.4} 207" ${hs('#9aa0a8', '#3a3c5e')} stroke-width="2"/><path d="M${x - 6} 215 H${x + 6}" ${hs('#9aa0a8', '#3a3c5e')} stroke-width="2.4"/>
      <g data-fx="dkscope"><g class="dk-scope"><g transform="rotate(-12 ${x} 205)">
        <rect x="${x - 14}" y="199" width="27" height="12" rx="4" ${hc('#2f4a7a', '#1c2240')}/><path d="M${x - 12} 201.4 H${x + 10}" stroke="#fff" stroke-opacity=".3" stroke-width="1.4" stroke-linecap="round"/><rect x="${x - 14}" y="208" width="27" height="3" rx="1.4" fill="#000" fill-opacity=".16"/>
        <path d="M${x - 14} 197 h-7 l-1 -2 v20 l1 -2 h7 Z" ${hc('#22355c', '#141a38')}/><ellipse cx="${x - 21.6}" cy="205" rx="1.6" ry="8" ${hc('#8fd0f0', '#ffe9b0')}/><path d="M${x - 22} 199 l1 3" stroke="#fff" stroke-opacity=".8" stroke-width=".8"/>
        <rect x="${x + 12}" y="202" width="7" height="6" rx="1.6" ${hc('#c9ccd2', '#4a4c72')}/><rect x="${x + 18}" y="201" width="4" height="8" rx="1.8" ${hc('#2b2b33', '#121226')}/></g>
        <circle cx="${x}" cy="206" r="2.4" ${hc('#c9ccd2', '#4a4c72')}/></g></g>`; };
  // the loungers behind the pool, sat on (PLACE_USE): their white frames on little legs, the striped cushion with its back raised at
  // the right end, a rolled towel at the other; and the parasols between them, a small table under each with a cool drink on it
  const lounger = (c, k) => { const y = CHAIR.foot, x0 = c - 32, x1 = c + 32, st = ['#3f7ac8', '#e6a23c', '#4f9a6a'][k % 3];
    const stripes = Array.from({ length: 6 }, (_, i) => `<rect x="${x0 + 3 + i * 7.4}" y="${y - 17}" width="3.7" height="4.6" ${hc(st, '#3a3458')}/>`).join('');
    return `${groundShade(c, y + 1, 36, 3)}<path d="M${x0 + 4} ${y} v-8 M${x0 + 16} ${y} v-8 M${x1 - 18} ${y} v-8 M${x1 - 6} ${y} v-8" ${hs('#e9e6dc', '#4a4c72')} stroke-width="2"/><rect x="${x0}" y="${y - 12}" width="${x1 - x0 - 8}" height="4" rx="1.4" ${RAIL}/>
      <rect x="${x0 + 1}" y="${y - 17}" width="${x1 - x0 - 12}" height="5" rx="2" ${hc('#fbfaf6', '#5a5c88')}/>${stripes}
      <path d="M${x1 - 12} ${y - 12} L${x1 - 12} ${y - 17} L${x1 + 4} ${y - 35} L${x1 + 9} ${y - 32} L${x1 - 6} ${y - 12} Z" ${hc('#fbfaf6', '#5a5c88')}/><path d="M${x1 - 9} ${y - 18} L${x1 + 5} ${y - 33} M${x1 - 5} ${y - 15} L${x1 + 7} ${y - 29}" ${hs(st, '#3a3458')} stroke-width="2.6"/>
      <path d="M${x1 - 6} ${y - 10} L${x1 + 8} ${y - 31}" ${hs('#e9e6dc', '#4a4c72')} stroke-width="2"/><rect x="${x0 + 2}" y="${y - 21}" width="9" height="5" rx="2.4" ${hc(['#f27a9a', '#5ac8c0', '#f2c94c'][k % 3], '#4a3a58')}/><path d="M${x0 + 5} ${y - 21} v5 M${x0 + 8} ${y - 21} v5" stroke="#fff" stroke-opacity=".6" stroke-width=".8"/>`; };
  const parasol = (p, k) => { const c = ['#d0453c', '#3f7ac8'][k % 2], top = 180, rim = 200;
    const panels = [-36, -18, 0, 18].map((dx, i) => i % 2 ? '' : `<path d="M${p} ${top} L${p + dx} ${rim} Q${p + dx + 9} ${rim + 2} ${p + dx + 18} ${rim} Z" ${hc('#fbfaf6', '#5a5c88')}/>`).join('');
    return `${groundShade(p, 263, 20, 2.6)}<path d="M${p} ${top} V262" ${hs('#e9e6dc', '#4a4c72')} stroke-width="2"/>
      <ellipse cx="${p}" cy="250" rx="11" ry="3" ${hc('#f4f1ea', '#55578a')}/><path d="M${p - 6} 262 l3 -11 M${p + 6} 262 l-3 -11" ${hs('#e9e6dc', '#4a4c72')} stroke-width="1.4"/>
      <path d="M${p + 3} 249.6 l1 -9 h4 l1 9 Z" fill="#f2b04a" fill-opacity=".9"/><path d="M${p + 7} 241 l3 -6" ${hs('#e8536a', '#6a3a58')} stroke-width="1"/><circle cx="${p + 9}" cy="241" r="2" ${hc('#f2e06a', '#6a6440')}/>
      <path d="M${p - 38} ${rim} Q${p - 30} ${top + 6} ${p} ${top} Q${p + 30} ${top + 6} ${p + 38} ${rim} Z" ${hc(c, '#3a2c48')}/>${panels}
      <path d="${Array.from({ length: 8 }, (_, i) => `M${p - 38 + i * 9.5} ${rim} q4.75 4 9.5 0`).join(' ')}" ${hc(c, '#3a2c48')}/><path d="M${p - 36} ${rim - 1} Q${p} ${rim + 3} ${p + 36} ${rim - 1}" fill="none" stroke="#2b1c12" stroke-opacity=".12" stroke-width="1.4"/>
      <circle cx="${p}" cy="${top - 2}" r="2.4" ${hc('#d9b25a', '#8a7a4a')}/>`; };
  // a potted palm by the restaurant's doors
  const palm = (x) => `${groundShade(x, F + 9, 12, 2.4)}<path d="M${x - 8} ${F + 8} h16 l-2 -14 h-12 Z" ${W}/><path d="M${x - 9} ${F - 6} h18" ${hs('#d9b25a', '#8a7a4a')} stroke-width="1.6"/>
    ${[[-16, -12], [-10, -20], [0, -24], [10, -20], [16, -12], [-4, -16], [6, -15]].map(([dx, dy], i) => `<path d="M${x} ${F - 7} Q${x + dx * 0.4} ${F - 7 + dy * 0.9} ${x + dx} ${F - 7 + dy}" fill="none" ${hs(i % 2 ? '#4f8a54' : '#5f9a5c', '#16283a')} stroke-width="${i % 2 ? 2.6 : 3.2}" stroke-linecap="round"/>`).join('')}`;
  // gulls over the deck
  const gull = (x, y, k) => `<g transform="translate(${x} ${y})"><g class="fx-gull" style="animation-delay:-${k * 5.5}s;animation-duration:${16 + k * 3}s"><g class="fx-wing gullwing" style="animation-delay:-${k * 0.2}s"><path d="M-13 0 q6.5 -8 13 0 q6.5 -8 13 0" ${hs('#f6f6f2', '#9a9ec8')} stroke-width="2.8"/></g><path d="M-5.6 .7 Q0 -1.5 5.6 .4 Q0 2.8 -5.6 .7 Z" ${hc('#f6f6f2', '#9a9ec8')}/><path d="M5.6 .2 l2.2 .6 l-2.2 .7 Z" ${hc('#e6a23c', '#5a4a3a')}/></g></g>`;
  const DECK_DEFS = '<defs><linearGradient id="dkBeam"><stop offset="0" stop-color="#fff6cc" stop-opacity=".9"/><stop offset="1" stop-color="#fff6cc" stop-opacity="0"/></linearGradient></defs>';
  function deckHtml() {
    const gm = (GATE[0] + GATE[1]) / 2, dm = (DOOR[0] + DOOR[1]) / 2;
    return `<svg class="land tall dk-land" viewBox="0 -400 1200 770" preserveAspectRatio="xMidYMax slice">${GLOW_DEFS}${DECK_DEFS}
        ${shore()}${sea()}${funnel()}${wheelhouse()}${flagLine()}${boats()}${house()}${gate()}${railing()}${buoy()}${floor()}${palm(DOOR[0] - 14)}${palm(DOOR[1] + 16)}${pool()}${scope()}
        ${gull(260, -40, 0)}${gull(700, -90, 1)}${gull(980, 10, 2)}
      </svg>
      ${PARASOLS.map((p, k) => landProp(370 - 262, parasol(p, k), null, [p - 42, 172, p + 42, 266])).join('')}
      ${CHAIRS.map((c, k) => landProp(370 - CHAIR.foot, lounger(c, k), null, [c - 36, 220, c + 44, 264])).join('')}
      ${yHeroHtml()}
      ${TOWNEV.castHtml('deck')}
      <button type="button" class="thing way-btn way-edge" data-act="go-place" data-to="harbor" aria-label="下船（回みなと漁港）" style="margin-left:${gm - 600 - 32}px;bottom:${370 - F + 4}px"><span class="tag">${ySign('wave', '下船')}</span></button>
      <button type="button" class="thing way-btn way-edge" data-act="go-place" data-to="dining" aria-label="進レストラン かもめ" style="margin-left:${dm - 600 - 32}px;bottom:${370 - F + 4}px"><span class="tag">${ySign('door', 'レストラン')}</span></button>
      <div class="ysel"></div>`;
  }

  // ---- the dining room (floor units, ISO) ----
  // the back counter on the right wall; the buffet's counter before it (its top TOP high), the chef between; what is laid out along it
  // [what, from u, to u]; the four tables [u, v] (their cloth CLOTH round, the chairs SIT out from their middles); the portholes along
  // the left wall [v], their middle PORT_H up, PORT_R round; the chandelier [u, v, h]
  const BACK = [1.4, 20.6, 0, 0.85], COUNTER = [2.0, 19.8, 2.3, 3.4], TOP = 1.6, CHEF = [10.85, 1.45];
  const DISHES = [['plates', 2.2, 4.2], ['curry', 4.4, 6.5], ['salad', 6.6, 8.6], ['karaage', 8.7, 10.7], ['beef', 10.8, 13.2], ['sushi', 13.3, 15.3], ['fruit', 15.4, 17.4], ['cake', 17.5, 19.7]];
  const LAMPS_AT = [5.45, 7.6, 9.4, 14.6, 16.4, 18.6];   // the heat lamps' u: over the dishes, none over the chef (his head is there on the screen)
  const TAGS = { curry: 'カレー', salad: 'サラダ', karaage: 'からあげ', beef: 'ローストビーフ', sushi: 'おすし', fruit: 'フルーツ', cake: 'ケーキ' };
  const TABLES = [[8.2, 7.6], [15.6, 7.6], [8.2, 12.6], [15.6, 12.6]], CLOTH = 1.05, SIT = 1.55;
  const PORTS = [2.2, 4.9, 7.6, 10.3], PORT_H = 4.5, PORT_R = 0.82, LAMP = [11.9, 10.1, 7.7];
  const PALMS = [[0.9, 1.0], [21.0, 14.8]], EASEL = [1.1, 11.1];   // the potted palms in two corners; the menu's easel by the door
  // whoever sits at a table, by where their chair is: [u, v, h, how they face] (facing the table: as the town's rooms' seats)
  const SEATS = ([u, v]) => [[u, v - SIT, 0, 'bench turn flip'], [u - SIT, v, 0, 'bench turn'], [u + SIT, v, 0, 'bench back turn flip'], [u, v + SIT, 0, 'bench back turn']];
  const CHEF_LOOK = { face: 'round', skin: '#f3d1b5', cheeks: 'soft', fringe: 'none', sides: 'above', hairBack: 'short', hairTop: 'none', hairColor: '#3b2f2a', eyes: 'happy', eyeColor: '#2a2730', brows: 'soft', mouth: 'smile', beard: 'mustache',
    topStyle: 'chef', top: '#f6f4ee', bottomStyle: 'pants', bottom: '#2b2b33', shoeStyle: 'loafer', shoe: '#2b2b33' };
  const pt = (u, v, h) => isoPt(u, v, h).map((n) => +n.toFixed(1));
  // a dining chair, its seat at (u, v), its sitter facing the table (face: +v, -v, +u, -u): gilt legs, the navy velvet seat, the back
  // on the side away from the table (a gilt frame round its velvet)
  function chair(u, v, face) {
    const w = 0.42, c = '#2f4a7a', gilt = '#c9a050', legs = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => iBox(iShade(gilt, 0.2), u + a * 0.32 - 0.05, v + b * 0.32 - 0.05, 0, u + a * 0.32 + 0.05, v + b * 0.32 + 0.05, 0.75)).join('');
    const seat = iBox(gilt, u - w, v - w, 0.72, u + w, v + w, 0.78) + iBox(c, u - w + 0.03, v - w + 0.03, 0.78, u + w - 0.03, v + w - 0.03, 0.9, { top: '#3a5890' });
    let back = '';
    if (face === '+v') back = iBox(gilt, u - w, v - w, 0.9, u + w, v - w + 0.12, 2.2) + iOnV(v - w + 0.12, `<rect x="${(u - w + 0.08).toFixed(2)}" y="-2.08" width="${(2 * w - 0.16).toFixed(2)}" height="1.04" rx=".12" fill="${c}"/><path d="M${(u - 0.2).toFixed(2)} -1.9 q.2 .1 .4 0" stroke="#fff" stroke-opacity=".2" stroke-width=".03" fill="none"/>`);
    else if (face === '-v') back = iBox(gilt, u - w, v + w - 0.12, 0.9, u + w, v + w, 2.2) + iOnV(v + w, `<rect x="${(u - w + 0.08).toFixed(2)}" y="-2.08" width="${(2 * w - 0.16).toFixed(2)}" height="1.04" rx=".12" fill="${c}"/>`);
    else if (face === '+u') back = iBox(gilt, u - w, v - w, 0.9, u - w + 0.12, v + w, 2.2) + iOnL(`<rect x="${(-(v + w) + 0.08).toFixed(2)}" y="-2.08" width="${(2 * w - 0.16).toFixed(2)}" height="1.04" rx=".12" fill="${iShade(c, 0.15)}"/>`, u - w + 0.12);
    else back = iBox(gilt, u + w - 0.12, v - w, 0.9, u + w, v + w, 2.2) + iOnL(`<rect x="${(-(v + w) + 0.08).toFixed(2)}" y="-2.08" width="${(2 * w - 0.16).toFixed(2)}" height="1.04" rx=".12" fill="${iShade(c, 0.15)}"/>`, u + w);
    const far = face === '+v' || face === '+u';   // its back behind its seat as we see it
    return far ? back + legs + seat : legs + seat + back;
  }
  // a round table in a white cloth falling to the floor (its folds, its hem in shade), laid for four — plates with a gold rim, napkins
  // folded, glasses — a little vase of flowers and a candle in its middle
  function table([u, v]) {
    const [x, y] = pt(u, v, 1.45), rx = CLOTH * ISO.U * Math.SQRT2, ry = rx / 2, [, yb] = pt(u, v, 0), fold = Array.from({ length: 7 }, (_, i) => { const a = Math.PI * (0.1 + i * 0.13); return `M${f(x - Math.cos(a) * rx)} ${f(y + Math.sin(a) * ry)} V${f(yb + Math.sin(a) * ry - 2)}`; }).join(' ');
    const place = (du, dv) => { const [px, py] = pt(u + du, v + dv, 1.45); return `<ellipse cx="${px}" cy="${py}" rx="7.4" ry="3.6" fill="#fbf8f2" stroke="#d9b25a" stroke-width=".7"/><ellipse cx="${px}" cy="${py}" rx="4.6" ry="2.1" fill="none" stroke="#e8e2d4" stroke-width=".6"/>`; };
    const [vx, vy] = pt(u, v, 1.45);
    return `<path d="M${f(x - rx)} ${f(y)} V${f(yb - 1)} A${f(rx)} ${f(ry)} 0 0 0 ${f(x + rx)} ${f(yb - 1)} V${f(y)} Z" fill="#ece5d8"/><path d="M${f(x + rx * 0.3)} ${f(y + ry * 0.95)} V${f(yb + ry * 0.95 - 1)} A${f(rx)} ${f(ry)} 0 0 0 ${f(x + rx)} ${f(yb - 1)} V${f(y)} A${f(rx)} ${f(ry)} 0 0 1 ${f(x + rx * 0.3)} ${f(y + ry * 0.95)} Z" fill="#2b1c12" fill-opacity=".08"/>
      <path d="${fold}" stroke="#d8cfbe" stroke-width="1"/><path d="M${f(x - rx)} ${f(yb - 1)} A${f(rx)} ${f(ry)} 0 0 0 ${f(x + rx)} ${f(yb - 1)}" fill="none" stroke="#c9bfa8" stroke-width="1.6"/>
      <ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(rx)}" ry="${f(ry)}" fill="#fbf8f2"/><ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(rx - 3)}" ry="${f(ry - 1.6)}" fill="none" stroke="#efe8da" stroke-width=".8"/>
      ${place(0, -0.62)}${place(-0.62, 0)}${place(0.62, 0)}${place(0, 0.62)}
      ${[[0.35, -0.42], [-0.42, 0.35]].map(([du, dv]) => { const [gx, gy] = pt(u + du, v + dv, 1.45); return `<path d="M${gx - 1.6} ${gy} l-.6 -6 h4.4 l-.6 6 Z" fill="#e6f2f6" fill-opacity=".85" stroke="#b8c8d0" stroke-width=".4"/>`; }).join('')}
      <path d="M${vx - 2.4} ${vy} l-.8 -6 h6.4 l-.8 6 Z" fill="#cfe6ec" fill-opacity=".9"/><path d="M${vx} ${vy - 6} q-3 -5 -6 -7 M${vx} ${vy - 6} q2 -6 6 -8 M${vx} ${vy - 6} v-9" fill="none" stroke="#4f7a4a" stroke-width=".9"/>
      <circle cx="${vx - 6}" cy="${vy - 13}" r="2.4" fill="#e8536a"/><circle cx="${vx + 6}" cy="${vy - 14}" r="2.2" fill="#f2b04a"/><circle cx="${vx}" cy="${vy - 16}" r="2.4" fill="#f27a9a"/>`;
  }
  // a porthole in the left wall: its brass rim and bolts, the sea through its glass — by day the sky, the sea, a far shore; by night
  // the dark sea under the moon (dn-night, by the clock outside) — the glass's sheen; a tied-back curtain either side
  function porthole(v) {
    const h = PORT_H, R = PORT_R, sea = `<circle cx="${-v}" cy="${-h}" r="${R * 0.78}" fill="#9fd0ea"/><path d="M${-v - R} ${-h + 0.08} H${-v + R} V${-h + R} H${-v - R} Z" fill="#4f9ac8"/><path d="M${-v - 0.5} ${-h + 0.02} q.2 -.12 .4 -.04 q.2 -.1 .44 -.02 Z" fill="#7fa184"/><path d="M${-v - 0.5} ${-h + 0.3} h.4 M${-v + 0.1} ${-h + 0.45} h.3" stroke="#fff" stroke-opacity=".7" stroke-width=".04"/>`;
    const night = `<g class="dn-night"><path d="M${-v - R} ${-h - R} H${-v + R} V${-h + R} H${-v - R} Z" fill="#1a2350"/><path d="M${-v - R} ${-h + 0.08} H${-v + R} V${-h + R} H${-v - R} Z" fill="#101838"/><circle cx="${-v + 0.28}" cy="${-h - 0.3}" r=".12" fill="#fff6cc"/><path d="M${-v + 0.2} ${-h + 0.2} h.18 M${-v + 0.16} ${-h + 0.36} h.26" stroke="#fff6cc" stroke-opacity=".7" stroke-width=".04"/><circle cx="${-v - 0.4}" cy="${-h - 0.4}" r=".03" fill="#fff"/><circle cx="${-v - 0.1}" cy="${-h - 0.55}" r=".025" fill="#fff"/></g>`;
    const bolts = Array.from({ length: 8 }, (_, i) => { const a = i * Math.PI / 4; return `<circle cx="${(-v + Math.cos(a) * R * 1.08).toFixed(2)}" cy="${(-h + Math.sin(a) * R * 1.08).toFixed(2)}" r=".045" fill="#8a6a2a"/>`; }).join('');
    const drape = (s) => `<path d="M${(-v + s * (R + 0.2)).toFixed(2)} ${-h - R - 0.5} q${(s * 0.3).toFixed(2)} ${R + 0.4} ${(s * -0.05).toFixed(2)} ${2 * R + 0.5} l${(s * 0.32).toFixed(2)} .1 q${(s * 0.14).toFixed(2)} ${-(R + 0.3)} ${(s * 0.06).toFixed(2)} ${-(2 * R + 0.6)} Z" fill="#2f4a7a"/><circle cx="${(-v + s * (R + 0.3)).toFixed(2)}" cy="${(-h + 0.15).toFixed(2)}" r=".07" fill="#d9b25a"/>`;
    return iOnL(`<defs><clipPath id="dnPort${Math.round(v * 10)}"><circle cx="${-v}" cy="${-h}" r="${R}"/></clipPath></defs><circle cx="${-v}" cy="${-h}" r="${R + 0.2}" fill="#c9a050"/><circle cx="${-v}" cy="${-h}" r="${R + 0.2}" fill="none" stroke="#8a6a2a" stroke-width=".05"/>
      <g clip-path="url(#dnPort${Math.round(v * 10)})"><path d="M${-v - R} ${-h - R} H${-v + R} V${-h + R} H${-v - R} Z" fill="#cfe8f4"/>${sea}${night}<path d="M${-v - R} ${-h - 0.2} L${-v - 0.1} ${-h - R}" stroke="#fff" stroke-opacity=".35" stroke-width=".14"/></g>
      <circle cx="${-v}" cy="${-h}" r="${R}" fill="none" stroke="#e8c870" stroke-width=".08"/>${bolts}${drape(-1)}${drape(1)}`, 0.02);
  }
  // what is laid out along the buffet, at its middle (u, v on the counter's top): silver chafing dishes, bowls, platters, the cake stand
  function dish(id, u, v) {
    const [x, y] = pt(u, v, TOP), F2 = (n) => n.toFixed(1);
    const chafer = (fill, bits) => `<ellipse cx="${x}" cy="${y + 2}" rx="17" ry="6" fill="#9aa0a8"/><path d="M${x - 17} ${y + 2} v-4 h34 v4" fill="#c9ccd2"/><ellipse cx="${x}" cy="${y - 2}" rx="17" ry="6" fill="#e2e5ea"/><ellipse cx="${x}" cy="${y - 2}" rx="14" ry="4.6" fill="${fill}"/>${bits}<path d="M${x - 14} ${y - 6} Q${x} ${y - 24} ${x + 14} ${y - 6}" fill="#d8dce2" fill-opacity=".85" stroke="#a8aeb8" stroke-width=".6"/><circle cx="${x}" cy="${y - 16}" r="1.6" fill="#a8aeb8"/>`;
    if (id === 'plates') return [0, 1, 2, 3, 4, 5].map((k) => `<ellipse cx="${x - 2}" cy="${y - k * 1.6}" rx="10" ry="3.6" fill="${k % 2 ? '#f4f1ea' : '#fbf9f4'}" stroke="#d8d2c4" stroke-width=".5"/>`).join('') + `<ellipse cx="${x - 2}" cy="${y - 9.6}" rx="7" ry="2" fill="none" stroke="#d9b25a" stroke-width=".6"/>` + [0, 1, 2].map((k) => `<rect x="${x + 9 + k * 3}" y="${y - 3 - k}" width="2.4" height="7" rx="1" fill="#f6f2e8" stroke="#d8d2c4" stroke-width=".4"/>`).join('');
    if (id === 'curry') return chafer('#a8642a', `<path d="M${x - 8} ${y - 3} q2 -1.4 4 0 M${x + 2} ${y - 1.4} q2 -1.4 4 0 M${x - 2} ${y - 4} q1.6 -1 3.2 0" stroke="#e6a23c" stroke-width="1.2" fill="none"/><circle cx="${x - 5}" cy="${y - 1}" r="1.2" fill="#f2c94c"/><circle cx="${x + 6}" cy="${y - 3}" r="1.1" fill="#d0574b"/>`) + `<path d="M${x + 8} ${y - 4} l9 -8" stroke="#c9ccd2" stroke-width="1.6" stroke-linecap="round"/>`;
    if (id === 'salad') return `<ellipse cx="${x}" cy="${y + 1}" rx="14" ry="5" fill="#2b1c12" fill-opacity=".08"/><path d="M${x - 15} ${y - 4} Q${x - 13} ${y + 5} ${x} ${y + 5} Q${x + 13} ${y + 5} ${x + 15} ${y - 4} Z" fill="#d8eef4" fill-opacity=".8" stroke="#b8d4dc" stroke-width=".6"/>
      <ellipse cx="${x}" cy="${y - 4}" rx="15" ry="5" fill="#cfe6ec"/>${[[-8, -6, '#7fbf5a'], [-2, -8, '#5fa64a'], [5, -6, '#8ccf6a'], [9, -4, '#5fa64a'], [-5, -3, '#9ad070'], [2, -4, '#6ab858']].map(([dx, dy, c]) => `<circle cx="${x + dx}" cy="${y + dy}" r="3.4" fill="${c}"/>`).join('')}
      ${[[-4, -7, '#e0453a'], [6, -8, '#e0453a'], [0, -3, '#f2c94c'], [-9, -4, '#e0453a']].map(([dx, dy, c]) => `<circle cx="${x + dx}" cy="${y + dy}" r="1.6" fill="${c}"/>`).join('')}<path d="M${x + 10} ${y - 8} l6 -9 M${x + 12} ${y - 7} l6 -9" stroke="#c9ccd2" stroke-width="1.2" stroke-linecap="round"/>`;
    if (id === 'karaage') return `<ellipse cx="${x}" cy="${y}" rx="17" ry="6" fill="#fbf8f2" stroke="#d9b25a" stroke-width=".6"/>${[[-9, -2], [-3, -3], [3, -2], [9, -2], [-6, 1], [0, 1], [6, 1]].map(([dx, dy], i) => `<path d="M${x + dx - 3.4} ${y + dy} q-.4 -3.6 3 -4 q3.6 -.4 3.8 3 q.2 2.4 -3.4 2.6 q-3 .2 -3.4 -1.6 Z" fill="${i % 3 ? '#c9822e' : '#b8701e'}"/><path d="M${x + dx - 1.4} ${y + dy - 2.6} q1 -.6 2 0" stroke="#e8b868" stroke-width=".7" fill="none"/>`).join('')}
      <path d="M${x + 11} ${y - 5} l4 -2 l1.4 4 Z" fill="#f2e06a"/><path d="M${x - 16} ${y - 4} q6 -4 12 -2" stroke="#d88a3a" stroke-width="3" stroke-linecap="round" fill="none"/><path d="M${x - 17} ${y - 5} l-2 -2" stroke="#e0453a" stroke-width="1.4" stroke-linecap="round"/>`;
    if (id === 'beef') { const [bx, by] = pt(CHEF[0] + 1.3, CHEF[1] + 1.4, TOP);
      return `<path d="M${bx - 18} ${by + 1} l4 -5 h28 l-4 5 Z" fill="#c9a06a"/><path d="M${bx - 18} ${by + 1} h28 v2 h-28 Z" fill="#8a6a40"/><ellipse cx="${bx + 2}" cy="${by - 7}" rx="10" ry="7" fill="#5a3020"/><ellipse cx="${bx - 6}" cy="${by - 7}" rx="5" ry="6.6" fill="#d86a6a"/><ellipse cx="${bx - 6}" cy="${by - 7}" rx="3" ry="4.2" fill="#e8908a"/><path d="M${bx - 1} ${by - 13} q6 -1 10 2" stroke="#7a4430" stroke-width="1.2" fill="none"/>
        ${[0, 1, 2].map((k) => `<path d="M${bx - 16 + k * 4} ${by - 1} q-2 -5 1 -8 l2.4 .6 q-2.4 3.4 -.6 7.6 Z" fill="${k % 2 ? '#e8908a' : '#d86a6a'}" stroke="#5a3020" stroke-width=".5"/>`).join('')}`; }
    if (id === 'sushi') return `<path d="M${x - 20} ${y + 2} l4 -7 h32 l-4 7 Z" fill="#1c1c24"/><path d="M${x - 20} ${y + 2} h32 v2 h-32 Z" fill="#8a2a24"/>${Array.from({ length: 10 }, (_, i) => { const r = Math.floor(i / 5), c = i % 5, sx = x - 15 + c * 6.4 + r * 2.6, sy = y - 2 - r * 3.2, top = ['#f08a5a', '#d23e36', '#f4d24a', '#f26a4e', '#f4efe4'][(i + r) % 5]; return `<rect x="${sx}" y="${sy - 1.2}" width="5.2" height="2.6" rx="1" fill="#fbf7ef"/><rect x="${sx - 0.4}" y="${sy - 2.8}" width="6" height="2.2" rx="1" fill="${top}"/>`; }).join('')}<path d="M${x + 13} ${y - 5} q2 -2 4 0" fill="#6ab858"/>`;
    if (id === 'fruit') return `<ellipse cx="${x}" cy="${y}" rx="17" ry="6" fill="#c9a06a"/><ellipse cx="${x}" cy="${y - 1}" rx="15" ry="5" fill="#a8743f"/>${[[-9, -4, '#f2a13a'], [-3, -6, '#f2a13a'], [8, -4, '#e8536a']].map(([dx, dy, c]) => `<circle cx="${x + dx}" cy="${y + dy}" r="3.6" fill="${c}"/>`).join('')}
      ${[[2, -4], [4, -6], [3, -2], [5, -4], [1, -6]].map(([dx, dy]) => `<circle cx="${x + dx}" cy="${y + dy}" r="1.5" fill="#7a3a8a"/>`).join('')}<path d="M${x - 14} ${y - 2} q5 -7 10 0 Z" fill="#9ad070"/><path d="M${x - 13} ${y - 2} q4 -5 8 0 Z" fill="#f2b8a0"/>
      ${[[11, -1], [13, -4]].map(([dx, dy]) => `<path d="M${x + dx} ${y + dy} q-2 -3 0 -4 q2 1 0 4 Z" fill="#e0453a"/>`).join('')}<path d="M${x + 6} ${y - 9} l-1 -6 l2 3 l1 -4 l1 4 l2 -3 l-1 6 Z" fill="#5fa64a"/><ellipse cx="${x + 7}" cy="${y - 6}" rx="3.4" ry="4" fill="#e8b84a"/>`;
    if (id === 'cake') return `<ellipse cx="${x}" cy="${y + 1}" rx="13" ry="4.4" fill="#e2e5ea"/><path d="M${x - 1} ${y + 1} v-6" stroke="#c9ccd2" stroke-width="2"/><ellipse cx="${x}" cy="${y - 5}" rx="11" ry="3.8" fill="#e2e5ea"/>
      <path d="M${x - 9} ${y - 6} v-9 h18 v9 Z" fill="#fbf4ea"/><ellipse cx="${x}" cy="${y - 15}" rx="9" ry="3" fill="#fffaf2"/><path d="M${x - 9} ${y - 10.6} h18" stroke="#f2b8a0" stroke-width="1.6"/>${[-5, 0, 5].map((dx) => `<path d="M${x + dx} ${y - 15.4} q-1.6 -3 0 -4 q1.6 1 0 4 Z" fill="#e0453a"/>`).join('')}
      ${[[-15, -1, '#7a4a30'], [15, -1, '#f2b8c6']].map(([dx, dy, c]) => `<path d="M${x + dx - 3} ${y + dy} v-5 h6 v5 Z" fill="${c}"/><ellipse cx="${x + dx}" cy="${y + dy - 5}" rx="3" ry="1.2" fill="#fffaf2"/>`).join('')}`;
    return '';
  }
  // the chef's hands at the carving board (as 源さん's over his counter: round chibi hands on their own, no arms): the left on the fork
  // holding the roast still, the right drawing the knife through it (CSS: dn-knife)
  function hands() {
    const [x, y] = pt(CHEF[0] + 1.25, CHEF[1] + 1.35, TOP + 0.1), skin = CHEF_LOOK.skin, sh = mixHex(skin, '#5a3a28', 0.28);
    const mitt = (cx, cy, r) => `<circle cx="${r1(cx)}" cy="${r1(cy)}" r="${r}" fill="${skin}" stroke="${mixHex(skin, '#5a3a28', 0.45)}" stroke-width=".8"/><path d="M${r1(cx - r * 0.7)} ${r1(cy + r * 0.45)} A${r} ${r} 0 0 0 ${r1(cx + r * 0.85)} ${r1(cy + r * 0.2)}" fill="none" stroke="${sh}" stroke-width="1.3" stroke-linecap="round"/><circle cx="${r1(cx - r * 0.35)}" cy="${r1(cy - r * 0.4)}" r="${r1(r * 0.3)}" fill="#fff" fill-opacity=".35"/>`;
    return `<g class="dn-hands" aria-hidden="true"><g class="dn-fork"><path d="M${x - 10} ${y - 2} l3 9 M${x - 12} ${y - 1.4} l3 9" stroke="#c9ccd2" stroke-width="1.1" stroke-linecap="round"/>${mitt(x - 12, y - 5, 5.6)}</g>
      <g class="dn-knife"><path d="M${x + 1} ${y - 9} l-6 15" stroke="#e8ecf0" stroke-width="2.6" stroke-linecap="round"/><path d="M${x + 0.4} ${y - 9.4} l-6 15" stroke="#9aa0a8" stroke-width=".6"/><path d="M${x + 2} ${y - 11.6} l2 -5" stroke="#3a2c22" stroke-width="2.6" stroke-linecap="round"/>${mitt(x + 4, y - 15, 5.4)}</g></g>`;
  }
  // a potted palm in a corner: its white pot with a gilt rim, its fronds arching out; and the chalk menu on its easel by the door,
  // 「本日の バイキング」 and what there is, facing into the room
  const pottedPalm = ([u, v]) => { const [x, y] = pt(u, v, 1.1);
    return iCyl(u, v, 0.42, 0, 1.1, '#ece6da', '#5a4030') + iCylSh(u, v, 0.42, 0, 1.1, 0.14) + iCyl(u, v, 0.45, 1.0, 1.1, '#c9a050', '#5a4030')
      + [[-34, -40, 0], [-22, -58, 1], [-6, -68, 0], [10, -64, 1], [26, -52, 0], [38, -32, 1], [-30, -18, 1], [26, -22, 0]].map(([dx, dy, k]) => `<path d="M${x} ${y} Q${x + dx * 0.25} ${y + dy * 0.95} ${x + dx} ${y + dy}" fill="none" stroke="${k ? '#4f8a54' : '#5f9a5c'}" stroke-width="${k ? 3 : 3.8}" stroke-linecap="round"/>`
        + `<path d="M${f(x + dx * 0.55)} ${f(y + dy * 0.82)} l${dx > 0 ? 5 : -5} 3.4 M${f(x + dx * 0.78)} ${f(y + dy * 0.93)} l${dx > 0 ? 4.4 : -4.4} 3.4" stroke="#3f7a44" stroke-width="1.3" stroke-linecap="round"/>`).join(''); };
  const easel = ([u, v]) => { const w = 0.55, L = -(v + w), items = ['カレー', 'おすし', 'からあげ', 'ケーキ'];
    return iBox('#6e4a30', u - 0.05, v - w + 0.04, 0, u + 0.05, v - w + 0.12, 2.4) + iBox('#6e4a30', u - 0.05, v + w - 0.12, 0, u + 0.05, v + w - 0.04, 2.4)
      + iOnL(`<rect x="${f(L)}" y="-2.62" width="${2 * w}" height="1.58" rx=".05" fill="#5a3a24"/><rect x="${f(L + 0.07)}" y="-2.55" width="${f(2 * w - 0.14)}" height="1.44" fill="#2f4a3a"/>
        <text x="${-v}" y="-2.3" text-anchor="middle" font-size=".19" font-weight="700" fill="#f4efe4" ${SERIF}>本日の</text><text x="${-v}" y="-2.02" text-anchor="middle" font-size=".25" font-weight="800" fill="#f2d27a" ${SERIF}>バイキング</text>
        ${items.map((n, i) => `<text x="${f(L + 0.14)}" y="${f(-1.76 + i * 0.17)}" font-size=".13" fill="#f4efe4" fill-opacity=".9" font-family="'Hiragino Sans', 'Noto Sans JP', sans-serif">・${n}</text>`).join('')}
        <path d="M${f(-v + 0.12)} -1.5 q.1 -.16 .2 0 q.1 -.16 .2 0" fill="none" stroke="#f2b8c6" stroke-width=".03"/>`, u + 0.06)
      + iBox('#5a3a24', u - 0.06, v - w, 1.02, u + 0.06, v + w, 1.08); };
  // a heat lamp over the buffet: its cord from the ceiling, its shade, the warm light on what is under it
  const heat = (u) => { const [x, y] = pt(u, 2.85, 3.7), [, fy] = pt(u, 2.85, TOP), [, cy] = pt(u, 2.85, ISO.RH);
    return `<path d="M${x} ${cy} V${y - 8}" stroke="#2b2b33" stroke-width="1.1"/><path d="M${x - 9} ${y} L${x - 4} ${y - 9} H${x + 4} L${x + 9} ${y} Z" fill="#3a3a44"/><path d="M${x - 6} ${y - 7} h4" stroke="#fff" stroke-opacity=".25" stroke-width="1"/><ellipse cx="${x}" cy="${y}" rx="9" ry="2.6" fill="#ff9a4a"/><ellipse cx="${x}" cy="${y + 0.6}" rx="5" ry="1.4" fill="#ffd0a0"/>
      <path d="M${x - 9} ${y} L${x - 22} ${fy - 2} H${x + 22} L${x + 9} ${y} Z" fill="#ffb060" opacity=".12"/><ellipse cx="${x}" cy="${fy - 2}" rx="26" ry="7" fill="#ffb060" opacity=".22"/>`; };
  // the chandelier hung from the ceiling over the middle of the room: its chain, gilt arms, candle lamps, crystal drops; its glow
  // (dnlamp: the drops catch the light, twinkling)
  function chandelier() {
    const [x, y] = pt(...LAMP), arms = [-26, -13, 0, 13, 26];
    return `<g data-fx="dnlamp"><circle cx="${x}" cy="${y + 6}" r="90" fill="url(#glw)" opacity=".5"/><path d="M${x} ${y - 90} V${y - 26}" stroke="#a8823e" stroke-width="1.6" stroke-dasharray="3 1.4"/><ellipse cx="${x}" cy="${y - 26}" rx="6" ry="2.4" fill="#c9a050"/>
      <path d="M${x} ${y - 24} V${y + 4}" stroke="#c9a050" stroke-width="2.6"/><ellipse cx="${x}" cy="${y + 4}" rx="8" ry="3" fill="#c9a050"/><path d="M${arms.map((dx) => `M${x} ${y - 2} Q${x + dx * 0.7} ${y + 10 - Math.abs(dx) * 0.1} ${x + dx} ${y - 2}`).join(' ')}" fill="none" stroke="#c9a050" stroke-width="1.8"/>
      ${arms.map((dx, i) => `<rect x="${x + dx - 1.6}" y="${y - 10 - (i % 2) * 2}" width="3.2" height="7" fill="#fbf6e8"/><ellipse cx="${x + dx}" cy="${y - 12 - (i % 2) * 2}" rx="2" ry="3.2" fill="#ffd98a"/><circle cx="${x + dx}" cy="${y - 12 - (i % 2) * 2}" r="7" fill="#fff2c8" opacity=".5"/>`).join('')}
      <g class="dn-drops">${[-30, -22, -15, -8, 0, 8, 15, 22, 30].map((dx, i) => `<path d="M${x + dx} ${y + 2 + Math.abs(dx) * 0.08} v${4 + (i % 3) * 2}" stroke="#e6f2f8" stroke-width=".6"/><path d="M${x + dx} ${y + 6 + (i % 3) * 2 + Math.abs(dx) * 0.08} l-1.4 2.4 l1.4 2.6 l1.4 -2.6 Z" fill="#eaf6fc" class="dn-drop" style="animation-delay:${(i * 0.13).toFixed(2)}s"/>`).join('')}</g>
      <path d="M${x - 4} ${y + 6} l4 10 l4 -10 Z" fill="#c9a050"/><circle cx="${x}" cy="${y + 18}" r="1.8" fill="#eaf6fc"/></g>`;
  }
  function diningHtml() {
    isoProps = [];
    const [c0, c1, cv0, cv1] = COUNTER, [b0, b1, , bv1] = BACK;
    // the walls: the sign over the buffet — 「レストラン かもめ」 in gold on navy with the gull — two pictures (the liner at sea,
    // みなと's lighthouse at dusk), brass sconces; the left wall's portholes, the door out on deck with 「デッキ」 over it
    const sign = wallR('#22355c', 7.2, 15.2, 5.6, 6.9, 0.1, { top: '#2f4470', fv: '#22355c', fu: '#1a2848' }) + iOnV(0.1, `<rect x="7.3" y="-6.82" width="7.8" height="1.14" fill="none" stroke="#d9b25a" stroke-width=".04"/>
      <path d="M7.7 -6.18 q.16 -.2 .32 0 q.16 -.2 .32 0" fill="none" stroke="#d9b25a" stroke-width=".08" stroke-linecap="round"/><text x="11.5" y="-5.92" text-anchor="middle" font-size=".62" font-weight="700" fill="#e8c870" letter-spacing=".04" ${SERIF}>レストラン かもめ</text>`);
    const picture = (u0, u1, inner) => wallR('#8a6a3a', u0, u1, 4.4, 5.9, 0.08, { top: '#a8823e', fv: '#9a7a46', fu: '#7a5a2a' }) + iOnV(0.08, `<rect x="${u0 + 0.12}" y="-5.78" width="${(u1 - u0 - 0.24).toFixed(2)}" height="1.26" fill="#f4efe4"/>${inner}`);
    const shipPic = picture(1.6, 4.4, '<rect x="1.8" y="-5.66" width="2.4" height=".7" fill="#9fd0ea"/><rect x="1.8" y="-4.98" width="2.4" height=".34" fill="#3f7ac8"/><path d="M2.2 -5.02 h1.7 l-.14 .2 h-1.44 Z" fill="#22355c"/><path d="M2.3 -5.02 v-.18 h1.5 v.18 M2.5 -5.2 v-.14 h1 v.14" fill="#f7f5ef"/><path d="M3.05 -5.34 v-.2 h.16 v.2 Z" fill="#c8453a"/>');
    const lightPic = picture(17.6, 20.4, '<rect x="17.8" y="-5.66" width="2.4" height=".82" fill="#f2b880"/><rect x="17.8" y="-4.86" width="2.4" height=".22" fill="#5a6aa0"/><path d="M19.4 -4.86 v-.6 h.1 v.6 Z" fill="#f4f1ea"/><path d="M19.38 -5.22 h.14 v.12 h-.14 Z M19.38 -5 h.14 v.08 h-.14 Z" fill="#c8453a"/><circle cx="18.4" cy="-5.1" r=".2" fill="#ffd27a"/>');
    const sconce = (u) => wallR('#c9a050', u - 0.12, u + 0.12, 4.7, 5.0, 0.12) + (() => { const [x, y] = pt(u, 0.2, 5.2); return `<path d="M${x - 5} ${y + 4} L${x - 3} ${y - 4} H${x + 3} L${x + 5} ${y + 4} Z" fill="#fbf0d8"/><circle cx="${x}" cy="${y}" r="26" fill="url(#glw)" opacity=".45"/>`; })();
    const door = iOnL('<rect x="-14.3" y="-4.5" width="1.8" height="4.5" fill="#f4efe4"/><rect x="-14.3" y="-.5" width="1.8" height=".5" fill="#c9a050"/><circle cx="-13.4" cy="-3.3" r=".42" fill="#c9a050"/><circle cx="-13.4" cy="-3.3" r=".32" fill="#9fd0ea"/><circle cx="-13.4" cy="-3.3" r=".32" fill="#1a2350" class="dn-night"/><path d="M-12.75 -2.3 h-.3" stroke="#a8823e" stroke-width=".1" stroke-linecap="round"/>', 0.03)
      + frameL(12.5, 14.3, 4.5, '#6e3e2a') + wallL('#22355c', 12.6, 14.2, 4.85, 5.4, 0.06) + iOnL('<text x="-13.4" y="-4.94" text-anchor="middle" font-size=".44" font-weight="700" fill="#e8c870" font-family="\'Hiragino Sans\', \'Noto Sans JP\', sans-serif">デッキ</text>', 0.07);
    const stripe = (w) => `<rect x="${w < 0 ? w : 0}" y="-7.42" width="${Math.abs(w)}" height=".12" fill="#c9a050"/><rect x="${w < 0 ? w : 0}" y="-7.3" width="${Math.abs(w)}" height=".3" fill="#22355c"/><rect x="${w < 0 ? w : 0}" y="-7" width="${Math.abs(w)}" height=".05" fill="#c9a050"/>`;
    const band = iOnL(stripe(-ISO.RD), 0.01) + iOnV(0.01, stripe(ISO.RW));
    // the carpet: navy, a gold lattice, its border along the walls
    const lattice = Array.from({ length: 24 }, (_, i) => `M${i - 6} 0 L${i + 10} ${ISO.RD} M${i + 10} 0 L${i - 6} ${ISO.RD}`).join(' ');
    const carpet = iOnF(0, `<defs><clipPath id="dnFloor"><rect x="0" y="0" width="${ISO.RW}" height="${ISO.RD}"/></clipPath></defs><g clip-path="url(#dnFloor)"><path d="${lattice}" stroke="#c9a050" stroke-opacity=".22" stroke-width=".05"/></g>
      <rect x=".5" y=".5" width="${ISO.RW - 1}" height="${ISO.RD - 1}" fill="none" stroke="#8a2a30" stroke-width=".36"/><rect x=".8" y=".8" width="${ISO.RW - 1.6}" height="${ISO.RD - 1.6}" fill="none" stroke="#c9a050" stroke-opacity=".5" stroke-width=".06"/>
      ${TABLES.map(([u, v]) => `<ellipse cx="${u + 0.3}" cy="${v + 0.3}" rx="1.4" ry="1.4" fill="#0e1830" fill-opacity=".35"/>`).join('')}`);
    const land = `<svg class="land indoor-land iso dn-land" viewBox="0 -530 1200 900" preserveAspectRatio="xMidYMax slice" style="height:900px">${GLOW_DEFS}${ISO_DEFS}
      ${isoShell({ floor: '#2c3f6a', seam: '#2c3f6a', wallL: '#efe4cf', wallR: '#f4ead6', wainL: '#6e3e2a', wainR: '#77452f', batten: '#4e2a1c', trim: '#c9a050', edgeU: '#4a3326', edgeV: '#553a2c', capU: '#e8dcc4', capV: '#ede2cc', top: '#ddd0b6' })}
      ${carpet}${band}${sign}${shipPic}${lightPic}${sconce(5.9)}${sconce(16.6)}${PORTS.map(porthole).join('')}${door}
    </svg>`;
    // the counters: the back one on the wall (bowls, the coffee urn, the juice), the buffet's (its wooden front in panels with brass,
    // its white top), what is on it with a tent card each, the chef's hands at the carving board
    const back = iBox('#77452f', b0, 0, 0, b1, bv1, 1.75, { top: '#f4efe4', fv: '#6a3c28', fu: '#5a3020' })
      + iOnV(bv1, Array.from({ length: Math.floor((b1 - b0) / 1.6) }, (_, i) => `<rect x="${(b0 + 0.2 + i * 1.6).toFixed(2)}" y="-1.5" width="1.3" height="1.1" fill="none" stroke="#c9a050" stroke-opacity=".5" stroke-width=".04"/>`).join(''))
      + iCyl(3.2, 0.42, 0.3, 1.75, 2.75, '#c9ccd2', '#e2e5ea') + iCylSh(3.2, 0.42, 0.3, 1.75, 2.75, 0.16) + iBox('#9aa0a8', 3.42, 0.37, 2.0, 3.62, 0.47, 2.1)
      + [6.0, 6.7].map((u, k) => iBox(['#f2a13a', '#7fbf5a'][k], u - 0.25, 0.2, 1.75, u + 0.25, 0.65, 2.6, { top: '#e6f2f6' })).join('')
      + [9.0, 13.6, 17.4].map((u) => [0, 1, 2].map((k) => iCyl(u, 0.45, 0.32, 1.75 + k * 0.14, 1.87 + k * 0.14, '#ece6da', '#fbf8f2')).join('')).join('')
      + [15.2, 19.6].map((u) => iCyl(u, 0.45, 0.22, 1.75, 2.15, '#cfe6ec', '#e6f2f6')).join('');
    const tag = (id, a, b) => { if (!TAGS[id]) return ''; const u = (a + b) / 2, [x, y] = pt(u, cv1 - 0.1, TOP), w = TAGS[id].length * 4 + 6;
      return `<path d="M${x - w / 2} ${y} l2 -7 h${w - 4} l2 7 Z" fill="#fbf8f2" stroke="#d8d2c4" stroke-width=".4"/><text x="${x}" y="${y - 1.6}" text-anchor="middle" font-size="4" font-weight="700" fill="#2b2b33" font-family="'Hiragino Sans', 'Noto Sans JP', sans-serif">${TAGS[id]}</text>`; };
    const counter = iBox('#7a4a30', c0, cv0, 0, c1, cv1, TOP - 0.12, { top: '#7a4a30', fv: '#6e3e2a', fu: '#5a3020' })
      + iOnV(cv1, `${Array.from({ length: Math.floor((c1 - c0) / 1.48) }, (_, i) => `<rect x="${(c0 + 0.2 + i * 1.48).toFixed(2)}" y="-1.28" width="1.2" height="1.04" fill="none" stroke="#c9a050" stroke-opacity=".55" stroke-width=".05"/>`).join('')}<rect x="${c0}" y="-.16" width="${(c1 - c0).toFixed(2)}" height=".16" fill="#c9a050"/>`)
      + iBox('#f4f1ea', c0 - 0.06, cv0 - 0.04, TOP - 0.12, c1 + 0.04, cv1 + 0.08, TOP, { top: '#fbf9f4', fv: '#e6e2d8', fu: '#d6d2c8' })
      + iOnF(TOP, `<path d="M${c0} ${(cv1 + 0.04).toFixed(2)} H${c1}" stroke="#d9b25a" stroke-width=".06"/><path d="M${c0 + 0.5} ${(cv0 + 0.3).toFixed(2)} C${c0 + 5} ${(cv0 + 0.5).toFixed(2)} ${c1 - 6} ${(cv0 + 0.2).toFixed(2)} ${c1 - 0.5} ${(cv0 + 0.4).toFixed(2)}" fill="none" stroke="#e8e2d4" stroke-width=".04"/>`)
      + DISHES.map(([id, a, b]) => { const u = (a + b) / 2, v = (cv0 + cv1) / 2, [x, y] = id === 'beef' ? pt(CHEF[0] + 1.3, CHEF[1] + 1.4, TOP) : pt(u, v, TOP); return `<g transform="translate(${x} ${y}) scale(1.3) translate(${-x} ${-y})">${dish(id, u, v)}</g>`; }).join('') + DISHES.map(([id, a, b]) => tag(id, a, b)).join('')
      + iSteam(5.45, 2.85, TOP + 0.3, 0.4, 5) + iSteam(12.0, 2.75, TOP + 0.4, 2.0, 4) + hands() + LAMPS_AT.map(heat).join('');
    const props = isoProp([b0, b1, 0, bv1], back, 3.0) + isoProp([c0 - 0.06, c1 + 0.04, cv0 - 0.04, cv1 + 0.08], counter, 2.8)
      + TABLES.map((tb) => isoProp([tb[0] - CLOTH, tb[0] + CLOTH, tb[1] - CLOTH, tb[1] + CLOTH], table(tb), 1.9)).join('')
      + TABLES.flatMap((tb) => SEATS(tb).map(([u, v], k) => isoProp([u - 0.45, u + 0.45, v - 0.45, v + 0.45], chair(u, v, ['+v', '+u', '-u', '-v'][k]), 2.3))).join('')
      + isoProp([LAMP[0] - 0.5, LAMP[0] + 0.5, LAMP[1] - 0.5, LAMP[1] + 0.5], chandelier(), LAMP[2])
      + PALMS.map((q) => isoProp([q[0] - 0.45, q[0] + 0.45, q[1] - 0.45, q[1] + 0.45], pottedPalm(q), 2.4)).join('') + isoProp([EASEL[0] - 0.1, EASEL[0] + 0.12, EASEL[1] - 0.6, EASEL[1] + 0.6], easel(EASEL), 2.6);
    const laid = isoLay(props);
    // the chef behind the carving board: drawn as the town's people are, standing still at his work, not to be tapped
    const [cx, cy] = isoXY(...CHEF), chef = `<div class="hero npc dn-chef" aria-hidden="true" style="transform:translate(${cx.toFixed(1)}px,${(-cy).toFixed(1)}px) scale(${ISO.k.toFixed(3)});z-index:${isoZ(...CHEF)}">${HERO.svg({ look: CHEF_LOOK, wear: { head: 'bakerhat' } })}</div>`;
    return `${land}${laid}${chef}${indoorRest('dining', 'deck')}`;
  }
  const gate1 = () => (GATE[0] + GATE[1]) / 2, door1 = () => (DOOR[0] + DOOR[1]) / 2;
  return { F, GATE, BUOY, BOATS, SCOPE, POOL, CHAIRS, CHAIR, PARASOLS, HOUSE, DOOR, BRIDGE_DOOR, BELL, COUNTER, BACK, TABLES, SEATS, PORTS, PORT_H, LAMP, PALMS, EASEL, CHEF, day, gate: gate1, door: door1, deckHtml, diningHtml };
})();

// ---- what stands in the way: on deck the pool, the loungers, the telescope's foot (the railing and the deck house are its top:
// WALK_TOP.deck); in the dining room the counters, each table with its chairs, the palms, the menu's easel ----
WALK_BLOCK.deck = [[SHIP.POOL.fr[0] - 606, SHIP.POOL.fr[1] - 594, 370 - SHIP.POOL.front - 4, 370 - SHIP.POOL.back + 3],
  [SHIP.CHAIRS[0] - 636, SHIP.CHAIRS[2] - 556, 370 - SHIP.CHAIR.foot - 6, 370 - SHIP.CHAIR.foot + 8], [SHIP.SCOPE - 612, SHIP.SCOPE - 588, 370 - SHIP.F - 12, 370 - SHIP.F + 4]];
WALK_BLOCK.dining = [[SHIP.BACK[0], SHIP.BACK[1], 0, SHIP.COUNTER[3] + 0.1], ...SHIP.TABLES.map(([u, v]) => [u - 1.95, u + 1.95, v - 1.95, v + 1.95]),
  ...SHIP.PALMS.map(([u, v]) => [u - 0.5, u + 0.5, v - 0.5, v + 0.5]), [SHIP.EASEL[0] - 0.3, SHIP.EASEL[0] + 0.3, SHIP.EASEL[1] - 0.65, SHIP.EASEL[1] + 0.65]];

// ---- the things to use on deck (spec §2.1): the loungers (sat on), the pool (a splash), the telescope (far off), the lifebuoy, the bell
// (rung), the railing (the sea; by night the town's lights), the bridge's door (not to be gone through) ----
PLACE_USE.deck = (() => {
  const { F, CHAIRS, CHAIR, POOL, SCOPE, BUOY, BELL, BRIDGE_DOOR } = SHIP, mid = (POOL.fr[0] + POOL.fr[1]) / 2;
  return [
    { id: 'rail', name: '欄杆', box: [496, 186, 880, 232], kind: 'do', go: (tap) => [Math.max(-96, Math.min(272, tap.x)), 126], back: 1, pose: 'look', pick: () => (SHIP.day() ? ['うみが きれい！', ''] : ['まちの あかりが きれい…', '']) },
    ...CHAIRS.map((c, i) => ({ id: 'chair' + i, name: '躺椅', box: [c - 34, 222, c + 40, 262], kind: 'sit', seats: [c - 600], top: 370 - CHAIR.top, dep: 370 - CHAIR.foot, say: ['いい きもち〜', 'のんびり…', 'ふう…'][i] })),
    { id: 'pool', name: '泳池', box: [POOL.fr[0], POOL.back - 4, POOL.fr[1], POOL.front + 4], kind: 'do', go: [mid - 606, 28], back: 1, pose: 'crouch', say: 'パシャパシャ！', fx: 'dkpool', fxc: 'splash', ms: 1400 },
    { id: 'scope', name: '望遠鏡', box: [SCOPE - 16, 188, SCOPE + 16, F + 10], kind: 'do', go: [SCOPE - 600, 114], back: 1, pose: 'look', say: 'とおくまで みえる！', fx: 'dkscope', fxc: 'turn', ms: 2400, over: 1,
      toast: () => (SHIP.day() ? '望遠鏡（無料：免費）：看得到みなと的紅色燈塔，山上還有小小的白鷺城。' : '望遠鏡（無料：免費）：みなと小鎮的燈火，還有燈塔一圈一圈掃過海面的光。') },
    { id: 'ukiwa', name: '救生圈', box: [BUOY - 15, 194, BUOY + 15, 228], kind: 'do', go: [BUOY - 600, 124], back: 1, pose: 'reach', say: 'うきわだ！', fx: 'dkbuoy', fxc: 'sway', ms: 1800, over: 1, toast: '救生圈（救命浮き輪）：掛在欄杆上，有人落海時丟下去用。' },
    { id: 'bell', name: '船鐘', box: [BELL - 14, 134, BELL + 16, 196], kind: 'do', go: [BELL - 600, 124], back: 1, pose: 'reach', say: 'カーン、カーン！', fx: 'dkbell', fxc: 'ring', ms: 2000, toast: '船鐘（号鐘）：以前船上用鐘聲報時，起霧看不見的時候也敲它，讓附近的船知道這裡有船。' },
    { id: 'bridge', name: '操舵室的門', box: [BRIDGE_DOOR[0] - 5, 162, BRIDGE_DOOR[1] + 5, F + 2], kind: 'do', go: [(BRIDGE_DOOR[0] + BRIDGE_DOOR[1]) / 2 - 600, 124], back: 1, pose: 'reach', say: 'はいれません…',
      toast: '門上寫著「関係者以外 立入禁止」：船員以外的人不能進去。上面是操舵室（駕駛台）。' }];
})();
// ---- in the dining room (spec §2.2): the tables' seats (four each), the buffet, the portholes (the sea, by day or by night), the
// chandelier ----
PLACE_USE.dining = (() => {
  const { TABLES, SEATS, COUNTER: [c0, c1, cv0, cv1], PORTS, PORT_H, LAMP } = SHIP, [lx, ly] = isoPt(...LAMP);
  const hull = (u0, u1, v0, v1, h0, h1) => [[u0, v0, h1], [u1, v0, h1], [u1, v0, h0], [u1, v1, h0], [u0, v1, h0], [u0, v1, h1]].map((q) => isoPt(...q));   // a box's outline as seen (hit)
  return [
    ...TABLES.map(([u, v], i) => ({ id: 'table' + i, name: '餐桌', box: isoBBox(u - 1.1, u + 1.1, v - 1.1, v + 1.1, 1.3, 1.6), kind: 'seat', say: 'いただきます！', seats: SEATS([u, v]) })),
    { id: 'buffet', name: '自助餐檯', box: isoBBox(c0, c1, cv0, cv1, 0, 2.5), hit: hull(c0, c1, cv0, cv1, 0, 2.5), kind: 'do', go: isoXY(7.4, 4.6), face: 'back turn', pose: 'look', say: 'なんでも とれる！',
      toast: 'バイキング（自助餐）：カレー、サラダ、からあげ、おすし、フルーツ、ケーキ，還有主廚現切的ローストビーフ（烤牛肉），想吃什麼就拿什麼。' },
    { id: 'mado', name: '舷窗', box: isoBBox(0, 0.1, PORTS[1] - 1.1, PORTS[2] + 1.1, PORT_H - 1.1, PORT_H + 1.1), hit: [[0, PORTS[1] - 1.1, PORT_H + 1.1], [0, PORTS[2] + 1.1, PORT_H + 1.1], [0, PORTS[2] + 1.1, PORT_H - 1.1], [0, PORTS[1] - 1.1, PORT_H - 1.1]].map((q) => isoPt(...q)),
      kind: 'do', go: isoXY(1.6, 6.2), face: 'back turn flip', pose: 'look', pick: () => (SHIP.day() ? ['うみが みえる！', ''] : ['よるの うみ…', '']) },
    { id: 'lamp', name: '吊燈', box: [Math.round(lx - 44), Math.round(ly - 30), Math.round(lx + 44), Math.round(ly + 24)], kind: 'do', go: isoXY(LAMP[0] + 0.4, LAMP[1] + 0.2), face: 'back turn', pose: 'look', say: 'きらきら…', fx: 'dnlamp', fxc: 'twinkle', ms: 2000 }];
})();
