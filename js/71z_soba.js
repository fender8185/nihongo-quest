'use strict';
// ---------- そば処しらさぎ (2026-12-01; docs/superpowers/specs/2026-12-01-cruise-t7-t10-design.md §2.4) ----------
// 源三's (TOWN.CAST.genzo) soba shop by 白鷺城: a small shop's front on the castle's map outside the gate on its left, the cherry's side
// — the cherry over its roof, its wooden sign 「そば処 しらさぎ」, its deep indigo noren 「そば」 — walked into (#/soba) and seen at 45° as
// the 食堂 (ISO): the 土間's stone floor; the counter and its stools before the kitchen, 源三 behind it at lunch cutting the noodles (his
// hands at it over the counter, round chibi hands on their own as 源さん's: no arms), the pot steaming on the back counter, the wooden
// tags of the menu hung over it; the 小上がり's tatami raised at the front, two low tables and their cushions on it, shoes left at its
// edge; his shogi board in the back corner (tapped while he is in: 「一局、どうじゃ？」, only that) under the wall clock; a latticed
// window onto the castle (its sky by day, the castle lit up by night: sb-night, by the clock outside), his 急がば回れ in a hanging
// scroll; the door, its noren seen from inside. 源三 is there 11–14 (his hours; at 月の湯 16–22 as ever) — out of them its door says when
// it opens (PLACE_SHUT) and so do its tags inside (a typed #/soba: the shop without him, as #/sushi) — and open whatever the hour to a
// tour's group lunching there, 源三 brought out for it (CRUISE.opens; t10).
const SOBA = (() => {
  const f = (n) => n.toFixed(2), r1 = (n) => n.toFixed(1);
  // the room (floor units, ISO): the kitchen's back counter along the right wall; the counter before 源三, its stools before it
  // (whoever sits there faces it); the 小上がり raised at the front right, its two low tables, the cushions about them; the shogi board
  // in the back corner, the cushions either side of it; the kitchen's door at the back
  const BACK = [4.8, 18.6, 0, 0.85], COUNTER = [5.4, 19.2, 2.9, 3.9], TOP = 1.95;
  const STOOLS = [6.2, 7.8, 9.4, 11.0, 12.6, 14.2, 15.8, 17.4].map((u) => [u, 4.7, 'bench back turn']);
  const AGARI = [12.6, 22, 7.6, 16], AG_H = 0.6;
  const TABLES = [[13.8, 16.6, 10.2, 12.4], [18.4, 21.2, 10.2, 12.4]];
  const ZABUTON = TABLES.flatMap(([u0, u1, v0, v1]) => [[u0 + 0.6, v0 - 0.85, 'kneel turn flip'], [u1 - 0.6, v0 - 0.85, 'kneel turn flip'], [u0 + 0.6, v1 + 0.85, 'kneel back turn'], [u1 - 0.6, v1 + 0.85, 'kneel back turn']]);
  const SHOGI = [1.8, 3.0, 1.4, 2.6], KITCHEN = [19.4, 21.2];
  // the window onto the castle and the scroll on the left wall [v0, v1, h0, h1]; the clock over the shogi board [v, h]
  const WIN = [3.8, 8.2, 2.8, 5.8], SCROLL = [9.0, 10.6, 3.0, 6.4], CLOCK = [1.95, 6.0];
  const POT = [6.6, 0.42];   // the noodles' pot on the stove (u, v), its steam
  // the wooden tags hung over the kitchen: what there is and its price (そばゆ: on the house)
  const TAGS = [['ざるそば', '700'], ['かけそば', '600'], ['天ぷらそば', '1300'], ['きつねうどん', '700'], ['そばゆ', 'サービス']], TAG_U = 5.8, TAG_W = 1.62;
  // 源三: in his shop by his hours (11–14); the shop serving then, or to a tour's group on its way in for lunch (t10)
  const genzoHere = (h = TOWNEV.now()) => (TOWNEV.whereIs('genzo', h, TOWNEV.today()) || {}).place === 'soba';
  const open = () => genzoHere();
  const serving = () => open() || CRUISE.opens('soba');
  // come in by the door while 源三 is in by his hours (no tour's group on its way in with the hero): the camera on his counter from the
  // first (LOOK: its middle, his menu over it, the hero's spot in sight on a phone's 390), and the hero walks in up to it (IN) — not left
  // by the door with the shogi corner on the screen (2026-12-02, A6)
  const welcome = () => genzoHere() && !CRUISE.bound('soba');
  const LOOK = 60, IN = [8.2, 6.0];
  const sig = () => (serving() ? 's' : '');   // TOWNEV.sig of the castle and the shop: drawn anew as it opens or shuts
  // the hours it keeps, from 源三's there
  const shutSay = () => { const [a, b] = ((TOWN.CAST.genzo || {}).hours || []).find((x) => x[2] === 'soba') || [11, 14]; return `そば処しらさぎ ${a}:00〜${b}:00 營業。`; };
  const spot = () => { const s = (TOWN.SPOTS.soba || {}).kitchen || { u: 10.2, v: 1.75 }; return [s.u, s.v]; };
  const day = () => sceneClock(lightHour()).day >= 0.5;   // the light out of the window: words by it

  // ---- the room ----
  // 源三's hands at the noodles before him (CSS: sb-hands): the left holding the 駒板 (the guide board) down on the folded sheet, the right
  // bringing the wide soba knife down along it, cut after cut — round mittens in his skin's colour, nothing joining them to him; on the
  // counter's top where the cut noodles meet the sheet, straight below him on the screen, clear of his face
  function hands(u, v) {
    const [x, y] = isoPt(u + 1.45, v + 1.62, TOP + 0.08), skin = ((TOWN.CAST.genzo || {}).look || {}).skin || '#e8bd98', sh = mixHex(skin, '#5a3a28', 0.28);
    const mitt = (cx, cy, r) => `<circle cx="${r1(cx)}" cy="${r1(cy)}" r="${r}" fill="${skin}" stroke="${mixHex(skin, '#5a3a28', 0.45)}" stroke-width=".8"/><path d="M${r1(cx - r * 0.7)} ${r1(cy + r * 0.45)} A${r} ${r} 0 0 0 ${r1(cx + r * 0.85)} ${r1(cy + r * 0.2)}" fill="none" stroke="${sh}" stroke-width="1.3" stroke-linecap="round"/><circle cx="${r1(cx - r * 0.35)}" cy="${r1(cy - r * 0.4)}" r="${r1(r * 0.3)}" fill="#fff" fill-opacity=".35"/>`;
    // the board along the cut (the floor's v: down-left on the screen), the knife's blade standing on its edge beside it, its handle on top
    const along = (k) => [-0.894 * k, 0.447 * k];
    const [ax, ay] = along(13), koma = `M${r1(x - 7 - ax)} ${r1(y - 1 - ay)} L${r1(x - 7 + ax)} ${r1(y - 1 + ay)} l-3.6 -1.8 L${r1(x - 10.6 - ax)} ${r1(y - 2.8 - ay)} Z`;
    const [bx, by] = along(11), blade = `M${r1(x - bx)} ${r1(y - by)} L${r1(x + bx)} ${r1(y + by)} l0 -11 L${r1(x - bx)} ${r1(y - by - 11)} Z`;
    return `<g class="sb-hands" aria-hidden="true"><g class="sb-koma"><path d="${koma}" fill="#e8d2a4" stroke="#c9a873" stroke-width=".6"/>${mitt(x - 11, y - 3, 6)}</g>
      <g class="sb-knife"><path d="${blade}" fill="#dfe3e8" stroke="#9aa0a8" stroke-width=".7"/><path d="M${r1(x - bx * 0.7)} ${r1(y - by * 0.7 - 2)} L${r1(x + bx * 0.7)} ${r1(y + by * 0.7 - 2)}" stroke="#fff" stroke-opacity=".7" stroke-width="1.2"/>
        <path d="M${r1(x - bx * 0.6)} ${r1(y - by * 0.6 - 12.4)} L${r1(x + bx * 0.6)} ${r1(y + by * 0.6 - 12.4)}" stroke="#5a3a24" stroke-width="3.4" stroke-linecap="round"/>${mitt(x + 2, y - 15, 5.6)}</g></g>`;
  }
  // the noodle board on the counter before 源三: the sheet folded over, the cut noodles in a row beside it, flour about, the rolling pin
  // along its back
  function board(u) {
    const u0 = u + 0.05, u1 = u + 2.7, v0 = 3.0, v1 = 3.82, cut = u + 1.5;
    return iBox('#d9bd8a', u0, v0, TOP, u1, v1, TOP + 0.08, { top: '#ead4a6', fv: '#c9a873', fu: '#b8955f' })
      + iOnF(TOP + 0.08, `<rect x="${f(u + 0.35)}" y="3.1" width="${f(cut - u - 0.4)}" height=".62" rx=".04" fill="#d6c6a2"/><rect x="${f(u + 0.35)}" y="3.1" width="${f(cut - u - 0.4)}" height=".12" fill="#c4b28c"/>
        <path d="M${f(u + 0.45)} 3.42 H${f(cut - 0.12)}" stroke="#bfae88" stroke-width=".03"/>
        <rect x="${f(cut)}" y="3.1" width="${f(u1 - cut - 0.18)}" height=".62" fill="#cdbc96"/><path d="${Array.from({ length: Math.floor((u1 - cut - 0.2) / 0.05) }, (_, i) => `M${f(cut + 0.03 + i * 0.05)} 3.1 v.62`).join(' ')}" stroke="#ad9a74" stroke-width=".018"/>
        ${[[0.3, 3.86], [0.9, 3.05], [1.3, 3.78], [2.3, 3.05], [2.0, 3.8]].map(([d, q]) => `<circle cx="${f(u + d)}" cy="${q}" r=".04" fill="#fbf8f0"/>`).join('')}`)
      + iCyl(u + 0.1, 3.04, 0.05, TOP + 0.08, TOP + 0.18, '#c9a06a', '#ddb87e') + `<path d="M${iPt(u + 0.1, 3.04, TOP + 0.14)} L${iPt(u1 - 0.1, 3.04, TOP + 0.14)}" stroke="#c9a06a" stroke-width="3.2" stroke-linecap="round"/><path d="M${iPt(u + 0.1, 3.04, TOP + 0.17)} L${iPt(u1 - 0.1, 3.04, TOP + 0.17)}" stroke="#ead0a0" stroke-width="1" stroke-linecap="round"/>`;
  }
  // a customer's place on the counter: a cup of tea, the shichimi's little gourd, chopsticks on their rest
  const place = (u) => { const v = COUNTER[3] - 0.32, [x, y] = isoPt(u, v, TOP);
    return iCyl(u - 0.25, v, 0.13, TOP, TOP + 0.36, '#e9e0cc', '#a8c070') + `<path d="M${r1(x + 7)} ${r1(y + 2)} q-2.4 -3 0 -5.4 q2.4 2.4 0 5.4 Z M${r1(x + 7)} ${r1(y - 3.4)} q-1.6 -2 0 -3.6 q1.6 1.6 0 3.6 Z" fill="#c8453a"/><path d="M${r1(x - 4)} ${r1(y + 6)} l12 -4.4 M${r1(x - 3)} ${r1(y + 7)} l12 -4.4" stroke="#c9a06a" stroke-width="1.2" stroke-linecap="round"/>`; };
  // a pendant lamp of paper over the counter: its cord up out of sight, its round white shade lit warm, its light on what is under it
  const lamp = (u, v, h = 6.3) => { const [x, y] = isoPt(u, v, h);
    return `<path d="M${r1(x)} ${r1(y - 90)} V${r1(y - 10)}" stroke="#2b2b33" stroke-width="1.1"/><rect x="${r1(x - 4)}" y="${r1(y - 12)}" width="8" height="3" fill="#3a2a1c"/><ellipse cx="${r1(x)}" cy="${r1(y)}" rx="12" ry="10" fill="#fbf1d8"/><path d="M${r1(x - 11)} ${r1(y - 3)} q11 3 22 0 M${r1(x - 11.6)} ${r1(y + 1)} q11.6 3 23.2 0 M${r1(x - 10)} ${r1(y + 5)} q10 2.6 20 0" fill="none" stroke="#e8d2a4" stroke-width=".8"/><path d="M${r1(x + 4)} ${r1(y - 8)} a12 10 0 0 1 0 17 a7 9 0 0 0 0 -17 Z" fill="#c9a06a" fill-opacity=".25"/><rect x="${r1(x - 4)}" y="${r1(y + 9)}" width="8" height="2.4" fill="#3a2a1c"/><circle cx="${r1(x)}" cy="${r1(y + 8)}" r="48" fill="url(#glw)" opacity=".5"/>`; };
  // the window onto the castle (left wall): the sky, 白鷺城's white walls and grey roofs, a cherry's branch; by night the sky dark and the
  // castle lit up (sb-night: by the clock outside, the room's own light held), the lattice and frame over it
  function windowArt() {
    const [v0, v1, h0, h1] = WIN, w = v1 - v0, x = -v1, top = -h1, hh = h1 - h0, X = (k) => f(x + k * w), Y = (k) => f(top + k * hh);
    const castle = (lit) => `<path d="M${X(0.08)} ${Y(1)} V${Y(0.62)} H${X(0.46)} V${Y(1)} Z" fill="${lit ? '#fbeec8' : '#f6f3ec'}"/><path d="M${X(0.02)} ${Y(0.64)} L${X(0.12)} ${Y(0.5)} H${X(0.42)} L${X(0.52)} ${Y(0.64)} Z" fill="${lit ? '#3a3e60' : '#6a7486'}"/>
      <path d="M${X(0.16)} ${Y(0.5)} V${Y(0.32)} H${X(0.38)} V${Y(0.5)} Z" fill="${lit ? '#fbeec8' : '#f6f3ec'}"/><path d="M${X(0.1)} ${Y(0.34)} L${X(0.19)} ${Y(0.2)} H${X(0.35)} L${X(0.44)} ${Y(0.34)} Z" fill="${lit ? '#3a3e60' : '#6a7486'}"/>
      ${[0.18, 0.27, 0.36].map((k) => `<rect x="${X(k)}" y="${Y(0.72)}" width=".14" height=".22" fill="${lit ? '#ffd27a' : '#5a5f6a'}"/>`).join('')}`;
    const day = `<rect x="${x}" y="${top}" width="${f(w)}" height="${f(hh)}" fill="#bfe0f4"/><rect x="${x}" y="${Y(0.62)}" width="${f(w)}" height="${f(hh * 0.38)}" fill="#cfe8f6"/>
      <path d="M${X(0.55)} ${Y(0.3)} q.3 -.18 .6 -.04 q.24 -.16 .5 0" fill="#fff" fill-opacity=".9"/>${castle(false)}
      <path d="M${X(1)} ${Y(0.1)} Q${X(0.8)} ${Y(0.16)} ${X(0.66)} ${Y(0.3)}" stroke="#6b4a2f" stroke-width=".09" fill="none"/>${[[0.7, 0.24], [0.78, 0.15], [0.86, 0.22], [0.94, 0.12], [0.74, 0.34], [0.9, 0.3]].map(([a, b]) => `<circle cx="${X(a)}" cy="${Y(b)}" r=".17" fill="#f2b8c6"/>`).join('')}`;
    const night = `<g class="sb-night"><rect x="${x}" y="${top}" width="${f(w)}" height="${f(hh)}" fill="#1a2350"/>${[[0.6, 0.1], [0.84, 0.36], [0.7, 0.5], [0.94, 0.18], [0.5, 0.2]].map(([a, b], i) => `<circle cx="${X(a)}" cy="${Y(b)}" r="${i % 2 ? 0.03 : 0.045}" fill="#fff"/>`).join('')}
      <circle cx="${X(0.27)}" cy="${Y(0.62)}" r="1.2" fill="#ffe2a0" fill-opacity=".22"/>${castle(true)}<path d="M${X(1)} ${Y(0.1)} Q${X(0.8)} ${Y(0.16)} ${X(0.66)} ${Y(0.3)}" stroke="#2a2440" stroke-width=".09" fill="none"/>${[[0.7, 0.24], [0.78, 0.15], [0.86, 0.22], [0.94, 0.12], [0.74, 0.34], [0.9, 0.3]].map(([a, b]) => `<circle cx="${X(a)}" cy="${Y(b)}" r=".17" fill="#6a4a62"/>`).join('')}</g>`;
    const bars = `<path d="${Array.from({ length: 9 }, (_, i) => `M${f(x + (i + 1) * w / 10)} ${top} v${f(hh)}`).join(' ')}" stroke="#4a3424" stroke-width=".07"/><path d="M${x} ${Y(0.5)} h${f(w)}" stroke="#4a3424" stroke-width=".06"/>`;
    return iOnL(`${day}${night}${bars}<rect x="${x}" y="${top}" width="${f(w)}" height="${f(hh)}" fill="none" stroke="#3a2a1c" stroke-width=".16"/><path d="M${X(0.02)} ${Y(0.06)} l.9 1.3" stroke="#fff" stroke-opacity=".4" stroke-width=".08"/>`, 0.02)
      + wallL('#3a2a1c', v0 - 0.12, v1 + 0.12, h0 - 0.22, h0 - 0.02, 0.18, { top: '#5e4430' });
  }
  function sobaHtml() {
    isoProps = [];
    const [cu, cv] = spot(), on = serving();
    // the tags over the kitchen hung from a rail, each a board standing off the wall, its name down it, its price at its foot — while
    // 源三 is away, a 準備中 plate hung over them
    const tags = wallR('#4a3424', TAG_U - 0.3, TAG_U + TAGS.length * TAG_W, 6.5, 6.66, 0.16) + TAGS.map(([n, p], i) => { const u = TAG_U + i * TAG_W, k = [...n].length, fs = k > 5 ? 0.3 : k > 4 ? 0.34 : 0.4;
      return wallR('#d9bd8a', u, u + 0.96, 3.95, 6.45, 0.07, { top: '#e8d2a4', fv: '#e9d3a6', fu: '#bfa070' }) + iOnV(0.07, `<rect x="${f(u + 0.06)}" y="-6.38" width=".84" height="2.36" fill="none" stroke="#b08a56" stroke-width=".03"/>${vText(f(u + 0.48), -6.3, n, fs, `font-weight="700" fill="#2b1c12" ${SERIF}`)}<text x="${f(u + 0.48)}" y="-4.12" text-anchor="middle" font-size="${p === 'サービス' ? 0.18 : 0.22}" font-weight="700" fill="#a8241c" ${SERIF}>${/^\d+$/.test(p) ? p + '円' : p}</text>`); }).join('')
      + (on ? '' : iOnV(0.3, `<path d="M${f(TAG_U + 3.6)} -6.6 l-.5 .5 M${f(TAG_U + 3.6)} -6.6 l.5 .5" stroke="#3a2a1c" stroke-width=".04"/><rect x="${f(TAG_U + 3.1)}" y="-6.12" width="1" height="1.9" rx=".06" fill="#f3e7cc" stroke="#8a6a46" stroke-width=".04"/>${vText(f(TAG_U + 3.6), -6.02, '準備中', 0.42, `font-weight="800" fill="#a8241c" ${SERIF}`)}`));
    // the shop's name on a dark board over the kitchen's door
    const plaque = wallR('#3a2a1c', 14.3, 18.5, 5.0, 6.3, 0.12, { top: '#5e4430', fv: '#3a2a1c', fu: '#2b1c12' }) + iOnV(0.12, `<rect x="14.42" y="-6.18" width="3.96" height="1.06" fill="none" stroke="#c9a873" stroke-width=".03"/><text x="16.4" y="-5.38" text-anchor="middle" font-size=".5" font-weight="700" fill="#f3e7cc" letter-spacing=".04" ${SERIF}>そば処 しらさぎ</text>`);
    // the kitchen's door at the back: dark inside, a short white noren with そば in indigo
    const kitchen = iOnV(0, `<rect x="${KITCHEN[0]}" y="-4.1" width="${f(KITCHEN[1] - KITCHEN[0])}" height="4.1" fill="#2a221c"/>`) + frameR(KITCHEN[0], KITCHEN[1], 4.1, '#3a2a1c')
      + iOnV(0.3, [0, 1].map((k) => { const x = KITCHEN[0] + 0.06 + k * 0.9; return `<g class="fx-sway" style="animation-duration:3.6s;animation-delay:-${k * 0.7}s"><path d="M${f(x)} -4.02 h.86 v1.3 h-.86 Z" fill="#f3efe6"/>${vText(f(x + 0.43), -3.8, k ? 'ば' : 'そ', 0.5, `font-weight="700" fill="#26407a" ${SERIF}`)}</g>`; }).join(''));
    // the left wall: the clock over the shogi corner, the window, the scroll 「急がば回れ」, the door with its noren seen from inside
    const clock = (() => { const [x, y] = isoPt(0.06, CLOCK[0], CLOCK[1]); return `<g transform="translate(${r1(x)} ${r1(y)}) matrix(1 -.5 0 1 0 0)"><circle r="12" fill="#3a2a1c"/><circle r="10" fill="#fbf8f0"/>${[0, 90, 180, 270].map((d) => `<path d="M0 -8.4 v1.6" stroke="#3a2a1c" stroke-width="1" transform="rotate(${d})"/>`).join('')}<path d="M0 0 V-5.4" stroke="#2b2b33" stroke-width="1.6" stroke-linecap="round" style="transform-box:fill-box;transform-origin:50% 100%;transform:rotate(var(--hh, 0deg))"/><path d="M0 0 V-7.6" stroke="#2b2b33" stroke-width="1" stroke-linecap="round" style="transform-box:fill-box;transform-origin:50% 100%;transform:rotate(var(--mm, 0deg))"/><circle r="1.2" fill="#2b2b33"/><path d="M-3 13 h6 l-1 10 h-4 Z" fill="#3a2a1c"/><circle cy="23" r="3" fill="#c9a050"/></g>`; })();
    const scroll = (() => { const [v0, v1, h0, h1] = SCROLL; return wallL('#5e6a7a', v0, v1, h0, h1, 0.05, { top: '#6e7a8a', fv: '#5e6a7a', fu: '#4e5a6a' })
      + iOnL(`<rect x="${-v1 + 0.16}" y="${-h1 + 0.4}" width="${f(v1 - v0 - 0.32)}" height="${f(h1 - h0 - 0.8)}" fill="#f6f1e4"/>${vText(f(-(v0 + v1) / 2), -h1 + 0.5, '急がば回れ', 0.44, `font-weight="800" fill="#2b1c12" ${SERIF}`)}<rect x="${f(-(v0 + v1) / 2 + 0.12)}" y="${f(-h0 - 0.66)}" width=".2" height=".2" fill="#c8322a"/>
        <rect x="${-v1 - 0.06}" y="${-h1 - 0.12}" width="${f(v1 - v0 + 0.12)}" height=".14" rx=".05" fill="#3a2a1c"/><rect x="${-v1 - 0.06}" y="${-h0 - 0.04}" width="${f(v1 - v0 + 0.12)}" height=".16" rx=".06" fill="#3a2a1c"/><path d="M${f(-(v0 + v1) / 2)} ${-h1 - 0.12} l-.5 -.6 M${f(-(v0 + v1) / 2)} ${-h1 - 0.12} l.5 -.6" stroke="#3a2a1c" stroke-width=".03"/>`, 0.06); })();
    const door = iOnL('<rect x="-14.8" y="-4.62" width="2.8" height="4.62" fill="#2a2a3a"/><rect x="-14.66" y="-4.5" width="1.28" height="4.38" fill="#e8dcc0" opacity=".85"/><rect x="-13.3" y="-4.5" width="1.28" height="4.38" fill="#e8dcc0" opacity=".85"/><rect x="-14.66" y="-4.5" width="1.28" height="4.38" fill="#1a2350" fill-opacity=".6" class="sb-night"/><rect x="-13.3" y="-4.5" width="1.28" height="4.38" fill="#1a2350" fill-opacity=".6" class="sb-night"/>'
      + `<path d="${[-14.4, -14.1, -13.8, -13.55, -13.05, -12.75, -12.45, -12.15].map((x) => `M${x} -4.5 v4.38`).join(' ')} M-14.66 -2.3 h2.64" stroke="#4a3424" stroke-width=".05"/><path d="M-14.66 -4.5 v4.38 M-12.02 -4.5 v4.38 M-13.38 -4.5 v4.38" stroke="#3a2a1c" stroke-width=".09"/>`, 0.03) + frameL(12, 14.8, 4.62, '#3a2a1c')
      + iOnL([0, 1].map((k) => `<g class="fx-sway" style="animation-duration:3.4s;animation-delay:-${k * 0.8}s"><path d="M${f(-14.72 + k * 1.36)} -4.5 h1.3 v1.5 h-1.3 Z" fill="#26407a"/></g>`).join(''), 0.36);
    // the floor: the 土間's stone slabs; the 小上がり's tatami raised (its frame, its mats' edges), the cushions on it, shoes left at its edge
    const [a0, a1, w0, w1] = AGARI;
    const slabs = iOnF(0, `<path d="${Array.from({ length: 9 }, (_, i) => `M0 ${f(1.8 * (i + 1))} H${ISO.RW}`).join(' ')} ${Array.from({ length: 10 }, (_, i) => Array.from({ length: 9 }, (_, j) => `M${f(2.4 * i + (j % 2) * 1.2)} ${f(1.8 * j)} v1.8`).join(' ')).join(' ')}" stroke="#7f786c" stroke-width=".05"/>`);
    const agari = iBox('#5e4430', a0, w0, 0, a1, w1, AG_H, { top: '#c2c48e', fv: '#4e3826', fu: '#46301f' })
      + iOnF(AG_H, `<path d="${[[a0, 17.3], [17.3, a1]].map(([p, q]) => Array.from({ length: 30 }, (_, i) => p + 0.16 + i * 0.22).filter((x) => x < q - 0.1).map((x) => `M${f(x)} ${w0} V${w1}`).join(' ')).join(' ')}" stroke="#a8ac76" stroke-width=".025" stroke-opacity=".8"/>
        <path d="M17.3 ${w0} V${w1} M${a0} 11.8 H${a1}" fill="none" stroke="#5a6238" stroke-width=".09"/><rect x="${a0}" y="${w0}" width="${f(a1 - a0)}" height="${f(w1 - w0)}" fill="none" stroke="#5e4430" stroke-width=".22"/>
        ${ZABUTON.map(([u, v]) => `<rect x="${f(u - 0.675)}" y="${f(v - 0.675)}" width="1.35" height="1.35" rx=".21" fill="#2a3858"/>`).join('')}`)
      + iOnF(AG_H + 0.06, ZABUTON.map(([u, v]) => `<rect x="${f(u - 0.675)}" y="${f(v - 0.675)}" width="1.35" height="1.35" rx=".21" fill="#3f527a" stroke="#34446a" stroke-width=".02"/><rect x="${f(u - 0.525)}" y="${f(v - 0.525)}" width="1.05" height="1.05" rx=".18" fill="#4a5e8a"/><path d="M${f(u - 0.12)} ${f(v)} h.24 M${f(u)} ${f(v - 0.12)} v.24" stroke="#e9d6a8" stroke-width=".06" stroke-linecap="round"/>`).join(''));
    const shoes = [[12.0, 13.0, '#5a3a2a'], [12.05, 14.0, '#2b2b33'], [11.95, 15.0, '#c8453a']].map(([u, v, c]) => [0, 0.36].map((d) => iBox(c, u - 0.32, v + d - 0.12, 0, u + 0.32, v + d + 0.12, 0.16, { top: mixHex(c, '#ffffff', 0.18) })).join('')).join('');
    const land = `<svg class="land indoor-land iso sb-land" viewBox="0 -530 1200 900" preserveAspectRatio="xMidYMax slice" style="height:900px">${GLOW_DEFS}${ISO_DEFS}
      ${isoShell({ floor: '#9a9286', seam: '#9a9286', wallL: '#efe4cc', wallR: '#f3e9d3', wainL: '#5e4430', wainR: '#664a34', batten: '#47331f', trim: '#3a2a1c', edgeU: '#6e665a', edgeV: '#7a7266', capU: '#e6dcc6', capV: '#ece2cc', top: '#ddd2bc' })}
      ${slabs}${iOnF(0, `<rect x="${BACK[0]}" y="0" width="${f(ISO.RW - BACK[0])}" height="${COUNTER[3]}" fill="#6e6458"/>`)}
      ${kitchen}${tags}${plaque}${clock}${windowArt()}${scroll}${door}${agari}${shoes}
      ${[7.0, 11.6, 16.2].map((u) => lamp(u, 3.4)).join('')}
    </svg>`;
    // the kitchen's back counter: the stove and the noodles' pot steaming (sbnabe: boiling up when looked at) — its fire out and the pot cold
    // while the shop is shut (2026-12-02, A8) — the bowls stacked, the つゆ's pot, the shichimi, the stacked せいろ at its end
    const [b0, b1, , bv1] = BACK, [pu, pv] = POT;
    const back = iBox('#6e4a30', b0, 0, 0, b1, bv1, 1.75, { top: '#a8825a', fv: '#5e3e24', fu: '#4e3220' })
      + iOnV(bv1, Array.from({ length: Math.floor((b1 - b0) / 1.6) }, (_, i) => `<rect x="${f(b0 + 0.2 + i * 1.6)}" y="-1.5" width="1.3" height=".55" fill="none" stroke="#3e2818" stroke-width=".04"/><rect x="${f(b0 + 0.75 + i * 1.6)}" y="-1.3" width=".2" height=".06" fill="#c9a06a"/>`).join(''))
      + iBox('#2b2b33', pu - 0.6, 0.06, 1.75, pu + 0.6, 0.8, 1.98, { top: '#3a3a44' }) + (on ? (() => { const [x, y] = isoPt(pu, pv, 1.98); return `<ellipse cx="${r1(x)}" cy="${r1(y + 1)}" rx="15" ry="5" fill="#e8592e" opacity=".55"/>`; })() : '')
      + iCyl(pu, pv, 0.46, 1.98, 2.9, '#c9ccd2', '#e2e5ea') + iCylSh(pu, pv, 0.46, 1.98, 2.9, 0.16) + (() => { const [x, y] = isoPt(pu, pv, 2.9), rx = 0.46 * ISO.U * Math.SQRT2; return `<ellipse cx="${r1(x)}" cy="${r1(y)}" rx="${r1(rx * 0.86)}" ry="${r1(rx * 0.43)}" fill="#d8e6ea"/><ellipse cx="${r1(x)}" cy="${r1(y + 0.6)}" rx="${r1(rx * 0.62)}" ry="${r1(rx * 0.28)}" fill="#f4f8f8"/><path d="M${r1(x + rx * 0.4)} ${r1(y - 1)} l12 -16" stroke="#9aa0a8" stroke-width="1.6" stroke-linecap="round"/><rect x="${r1(x - rx - 3)}" y="${r1(y + 3)}" width="4" height="2.4" rx="1" fill="#9aa0a8"/><rect x="${r1(x + rx - 1)}" y="${r1(y + 3)}" width="4" height="2.4" rx="1" fill="#9aa0a8"/>`; })()
      + `<g data-fx="sbnabe">${on ? iSteam(pu, pv, 2.9, 0.4, 7) + iSteam(pu - 0.2, pv, 2.95, 1.9, 6) : ''}<g class="sb-boil">${[[-8, 0], [0, -4], [8, 1]].map(([dx, dy], i) => { const [x, y] = isoPt(pu, pv, 2.95); return `<ellipse class="sb-puff" cx="${r1(x + dx)}" cy="${r1(y - 10 + dy)}" rx="9" ry="6" fill="#fff" style="animation-delay:${(i * 0.18).toFixed(2)}s"/>`; }).join('')}</g></g>`
      + [12.4, 13.2].map((u) => [0, 1, 2, 3].map((j) => iCyl(u, 0.45, 0.32, 1.75 + j * 0.16, 1.88 + j * 0.16, '#2f2a34', j === 3 ? '#c0442e' : '#3a3440')).join('')).join('')
      + iCyl(14.6, 0.45, 0.3, 1.75, 2.4, '#8a5a36', '#6a4428') + iCylSh(14.6, 0.45, 0.3, 1.75, 2.4, 0.14) + iCyl(14.6, 0.45, 0.12, 2.4, 2.5, '#6a4428', '#5a3a20')
      + iCyl(15.6, 0.42, 0.1, 1.75, 2.15, '#c8453a', '#a8302a') + iCyl(16.0, 0.42, 0.1, 1.75, 2.2, '#2f5a3a', '#3f6a48')
      + [0, 1, 2, 3].map((k) => iBox('#3a2420', 17.2, 0.1, 1.75 + k * 0.2, 18.4, 0.78, 1.93 + k * 0.2, { top: k === 3 ? '#d6b26a' : '#4a2e26', fv: '#3a2420', fu: '#2e1c18' })).join('');
    // the counter: dark wood, its top plank; the noodle board before 源三, his hands at it while he is there; the customers' places
    const [l0, l1, lv0, lv1] = COUNTER;
    const counter = iBox('#6e4a30', l0, lv0, 0, l1, lv1, TOP - 0.15, { top: '#7a5434', fv: '#5e3e24', fu: '#4e3220' })
      + iOnV(lv1, `<rect x="${l0}" y="-.18" width="${f(l1 - l0)}" height=".18" fill="#1c120a" fill-opacity=".3"/>${Array.from({ length: Math.floor((l1 - l0) / 1.55) }, (_, i) => `<path d="M${f(l0 + 0.78 + i * 1.55)} -.2 V${f(-TOP + 0.2)}" stroke="#4e3220" stroke-width=".05"/>`).join('')}`)
      + iBox('#b8875a', l0 - 0.1, lv0 - 0.05, TOP - 0.15, l1, lv1 + 0.12, TOP, { top: '#c99a64', fv: '#a8784a', fu: '#8e6440' })
      + iOnF(TOP, `<path d="M${l0} ${f(lv1 - 0.04)} H${l1}" stroke="#e0b880" stroke-opacity=".7" stroke-width=".05"/><path d="${[0.2, 0.55, 0.85].map((d) => `M${l0} ${f(lv0 + d)} C${f(l0 + 5)} ${f(lv0 + d + 0.06)} ${f(l1 - 5)} ${f(lv0 + d - 0.06)} ${l1} ${f(lv0 + d)}`).join(' ')}" fill="none" stroke="#b8875a" stroke-width=".03"/>`)
      + [7.0, 11.6, 16.2].map((u) => { const [x, y] = isoPt(u, 3.4, TOP); return `<ellipse cx="${r1(x)}" cy="${r1(y)}" rx="40" ry="12" fill="#fff3c8" opacity=".28"/>`; }).join('')
      + board(cu) + [6.2, 9.4, 14.2, 17.4].map(place).join('') + (on ? hands(cu, cv) : '');
    // the 小上がり's two low tables: dark wood on short legs, a pot of tea, cups, the shichimi, a chopstick holder
    const table = ([u0, u1, v0, v1]) => [[u0 + 0.2, v0 + 0.2], [u1 - 0.32, v0 + 0.2], [u0 + 0.2, v1 - 0.32], [u1 - 0.32, v1 - 0.32]].map(([u, v]) => iBox('#3a2418', u, v, AG_H, u + 0.12, v + 0.12, AG_H + 0.45)).join('')
      + iBox('#5e3e24', u0, v0, AG_H + 0.45, u1, v1, AG_H + 0.57, { top: '#6e4a30' }) + iOnF(AG_H + 0.57, `<path d="M${u0} ${f(v1 - 0.03)} H${f(u1 - 0.03)} V${v0}" fill="none" stroke="#8a6040" stroke-width=".05"/>`)
      + iCyl(u0 + 0.9, v0 + 0.8, 0.26, AG_H + 0.57, AG_H + 0.92, '#5a6a5a', '#6a7a6a') + iCylSh(u0 + 0.9, v0 + 0.8, 0.26, AG_H + 0.57, AG_H + 0.92, 0.14) + iCyl(u0 + 1.5, v0 + 0.6, 0.12, AG_H + 0.57, AG_H + 0.86, '#e9e0cc', '#a8c070')
      + iCyl(u1 - 0.7, v0 + 0.7, 0.13, AG_H + 0.57, AG_H + 1.0, '#c9a06a', '#ddb87e') + (() => { const [x, y] = isoPt(u1 - 0.7, v0 + 0.7, AG_H + 1.0); return `<path d="M${r1(x - 2)} ${r1(y)} l-1 -9 M${r1(x)} ${r1(y)} v-10 M${r1(x + 2)} ${r1(y)} l1 -9" stroke="#e8d2a4" stroke-width="1" stroke-linecap="round"/>`; })()
      + iCyl(u1 - 1.3, v1 - 0.6, 0.1, AG_H + 0.57, AG_H + 0.8, '#c8453a', '#a8302a');
    // the shogi board in the back corner: on its four short legs, the 9 × 9 lines, a game left half played; the cushions either side
    const [s0, s1, t0, t1] = SHOGI, sm = (s0 + s1) / 2;
    const shogi = [[sm, t0 - 0.75], [sm, t1 + 0.75]].map(([u, v]) => iBox('#5a3a5a', u - 0.55, v - 0.5, 0, u + 0.55, v + 0.5, 0.18, { top: '#7a4a7a' }) + iOnF(0.18, `<path d="M${f(u - 0.1)} ${f(v)} h.2 M${f(u)} ${f(v - 0.1)} v.2" stroke="#e9d6a8" stroke-width=".05"/>`)).join('')
      + [[s0 + 0.12, t0 + 0.12], [s1 - 0.24, t0 + 0.12], [s0 + 0.12, t1 - 0.24], [s1 - 0.24, t1 - 0.24]].map(([u, v]) => iBox('#a8743f', u, v, 0, u + 0.12, v + 0.12, 0.22)).join('')
      + `<g data-fx="sbshogi">${iBox('#e0b86a', s0, t0, 0.22, s1, t1, 0.66, { top: '#eccb84', fv: '#d0a458', fu: '#c09048' })}`
      + iOnF(0.66, `<path d="${Array.from({ length: 10 }, (_, i) => `M${f(s0 + 0.06 + i * (s1 - s0 - 0.12) / 9)} ${f(t0 + 0.06)} V${f(t1 - 0.06)} M${f(s0 + 0.06)} ${f(t0 + 0.06 + i * (t1 - t0 - 0.12) / 9)} H${f(s1 - 0.06)}`).join(' ')}" stroke="#8a6030" stroke-width=".018"/>
        ${[[0, 0], [2, 0], [4, 1], [6, 0], [8, 0], [1, 2], [3, 2], [5, 3], [7, 2], [2, 6], [4, 6], [6, 5], [0, 8], [3, 8], [5, 7], [8, 8]].map(([i, j]) => { const u = s0 + 0.06 + (i + 0.5) * (s1 - s0 - 0.12) / 9, v = t0 + 0.06 + (j + 0.5) * (t1 - t0 - 0.12) / 9; return `<path d="M${f(u - 0.045)} ${f(v + 0.05)} h.09 l.01 -.07 l-.055 -.045 l-.055 .045 Z" fill="#f6e8c6" stroke="#8a6030" stroke-width=".012"/>`; }).join('')}`) + '</g>';
    const props = isoProp([b0, b1, 0, bv1], back, 3.4) + isoProp([l0 - 0.1, l1, lv0 - 0.05, lv1 + 0.12], counter, 2.7)
      + STOOLS.map(([u, v]) => isoProp([u - 0.42, u + 0.42, v - 0.42, v + 0.42], iStool(u, v, { foot: '#21160f', footTop: '#2e1e14', post: '#2e1e14', side: '#a8743f', top: '#c58a54', wood: true }), 1.05)).join('')
      + TABLES.map((t) => isoProp(t, table(t), AG_H + 1.0)).join('') + isoProp([s0 - 0.1, s1 + 0.1, t0 - 1.3, t1 + 1.3], shogi, 0.8);
    return `${land}${isoLay(props)}${indoorRest('soba', 'castle')}`;
  }

  // ---- the shop's front on 白鷺城's map (castleHtml's land, F its ground): its wall over dark boards, its tiled roof (the castle's grey),
  // its wooden sign, the latticed window, the lattice door — the noren 「そば」 out while open, else a 準備中 plate; a paper lantern lit by
  // night while open; the stone step ----
  const X0 = 22, X1 = 146, DOOR = [96, 140];
  let ground = 236;   // the castle's ground the front was drawn on (castleHtml's F): sync draws it there again
  function front(F) {
    ground = F;
    const T = F - 74, on = serving(), glass = on ? hc('#e8dcc0', '#ffd98a') : hc('#e8dcc0', '#2c2e52'), [d0, d1] = DOOR, dm = (d0 + d1) / 2;
    const boards = Array.from({ length: Math.floor((X1 - X0) / 6) }, (_, i) => `M${X0 + 3 + i * 6} ${F - 28} V${F - 4}`).join(' ');
    const tiles = [8, 15, 22].map((d) => `M${X0 - 12 + d * 0.62} ${T - d + 2} H${X1 + 14 - d * 0.5}`).join(' ') + ' ' + Array.from({ length: 21 }, (_, i) => { const x = X0 - 6 + i * 7; return `M${x} ${T + 1} l3 -6`; }).join(' ');
    const sign = `<rect x="${X0 + 14}" y="${T + 3}" width="${X1 - X0 - 28}" height="15" rx="1" ${hc('#5e4430', '#2a2234')}/><rect x="${X0 + 16}" y="${T + 5}" width="${X1 - X0 - 32}" height="11" rx="1" fill="none" ${hs('#c9a873', '#5a4a52')} stroke-width=".8"/><rect x="${X0 + 14}" y="${T + 16}" width="${X1 - X0 - 28}" height="2" fill="#1c120a" fill-opacity=".3"/>
      <text x="${(X0 + X1) / 2}" y="${T + 14.2}" text-anchor="middle" font-size="9.4" font-weight="800" letter-spacing=".6" ${hc('#f6efe0', '#e8d8b0')} ${SERIF}>そば処 しらさぎ</text>`;
    const wx0 = X0 + 8, wx1 = X0 + 60, win = `<rect x="${wx0 - 2}" y="${F - 57}" width="${wx1 - wx0 + 4}" height="30" ${hc('#4a3424', '#1e1a30')}/><rect x="${wx0}" y="${F - 55}" width="${wx1 - wx0}" height="24" ${glass}/><rect x="${wx0}" y="${F - 55}" width="${wx1 - wx0}" height="3" fill="#1c120a" fill-opacity=".18"/>
      <path d="${Array.from({ length: 12 }, (_, i) => `M${(wx0 + 4.3 + i * 4.3).toFixed(1)} ${F - 55} V${F - 31}`).join(' ')}" ${hs('#5e4430', '#2a2440')} stroke-width="1.8"/><rect x="${wx0 - 4}" y="${F - 29}" width="${wx1 - wx0 + 8}" height="3" ${hc('#5e4430', '#2a2440')}/>`;
    const door = `<rect x="${d0}" y="${F - 60}" width="${d1 - d0}" height="60" ${hc('#3a2a1c', '#1e1a30')}/>${[d0 + 3, dm].map((x) => `<rect x="${x}" y="${F - 57}" width="${(d1 - d0) / 2 - 3}" height="54" ${glass}/>`).join('')}
      <path d="${[d0 + 3, dm].flatMap((x) => [1, 2, 3, 4].map((k) => `M${(x + k * ((d1 - d0) / 2 - 3) / 5).toFixed(1)} ${F - 57} V${F - 3}`)).join(' ')} M${d0 + 3} ${F - 30} H${d1 - 3}" ${hs('#5e4430', '#2a2440')} stroke-width="1.3"/>
      <path d="M${dm} ${F - 57} V${F - 3}" ${hs('#3a2a1c', '#1e1a30')} stroke-width="2.4"/><rect x="${d0 + 3}" y="${F - 57}" width="${d1 - d0 - 6}" height="3" fill="#1c120a" fill-opacity=".25"/><rect x="${dm - 3.4}" y="${F - 33}" width="1.4" height="7" rx=".6" ${hc('#c9a050', '#5a4a3a')}/>`;
    // the noren: two deep indigo panels on a rod, そ and ば in white; 準備中 instead when shut
    const noren = on ? `<g class="sb-noren"><rect x="${d0 + 1}" y="${F - 33}" width="${d1 - d0 - 2}" height="5" fill="#1c120a" fill-opacity=".14"/><path d="M${d0 - 3} ${F - 60} H${d1 + 3}" ${hs('#5e4430', '#2a2440')} stroke-width="2.4"/>
      ${[[d0, 'そ'], [dm + 1, 'ば']].map(([x, ch], k) => `<g class="fx-sway" style="animation-duration:3.8s;animation-delay:-${k * 0.9}s"><path d="M${x} ${F - 59} h${(d1 - d0) / 2 - 1} v28 h${-((d1 - d0) / 2 - 1)} Z" ${hc('#1f3466', '#182650')}/><path d="M${x} ${F - 59} h${(d1 - d0) / 2 - 1} v3 h${-((d1 - d0) / 2 - 1)} Z" fill="#fff" fill-opacity=".12"/><text x="${x + (d1 - d0) / 4 - 0.5}" y="${F - 40}" text-anchor="middle" font-size="13" font-weight="800" fill="#f6f3ec" ${SERIF}>${ch}</text></g>`).join('')}</g>`
      : `<g class="sb-junbi"><path d="M${dm} ${F - 56} l-5 6 M${dm} ${F - 56} l5 6" ${hs('#3a2a1c', '#1e1a30')} stroke-width=".8"/><rect x="${dm - 7}" y="${F - 50}" width="14" height="24" rx="1.2" ${hc('#e8cf9a', '#6a5a52')}/>${vText(dm, F - 48.4, '準備中', 6.2, `font-weight="800" ${hc('#3b2a1c', '#2b2230')} ${SERIF}`)}</g>`;
    // a paper lantern by the door (そば on it), lit while open; the stone step; the light on the ground by night while open
    const lx = X0 + 69, ly = F - 44, lantern = `<path d="M${lx} ${ly - 12} v3" fill="none" ${hs('#3a2c22', '#1c1830')} stroke-width="1.4"/><g class="fx-sway" style="animation-duration:4s"><rect x="${lx - 3.4}" y="${ly - 11}" width="6.8" height="2.4" fill="#2b2b33"/><ellipse cx="${lx}" cy="${ly}" rx="6.6" ry="9.6" ${on ? hc('#d8443a', '#ff8a6a') : hc('#d8443a', '#5a3a4a')}/><path d="M${lx - 6.2} ${ly - 3.6} q6.2 2 12.4 0 M${lx - 6.6} ${ly} q6.6 2 13.2 0 M${lx - 6.2} ${ly + 3.6} q6.2 2 12.4 0" fill="none" stroke="#9a2a24" stroke-width=".6"/>${vText(lx, ly - 6.4, 'そば', 5.4, `font-weight="800" fill="#fbf3e4" ${SERIF}`)}<rect x="${lx - 3.4}" y="${ly + 9}" width="6.8" height="2.4" fill="#2b2b33"/></g>${on ? `<circle class="glow" cx="${lx}" cy="${ly}" r="24" fill="url(#glw)"/>` : ''}`;
    const step = `<path d="M${d0 - 4} ${F} h${d1 - d0 + 8} l-2 4 h${-(d1 - d0 + 4)} Z" ${hc('#c9c2b4', '#2e2e4e')}/><path d="M${d0 - 2} ${F + 4} h${d1 - d0 + 4} v3 h${-(d1 - d0 + 4)} Z" ${hc('#9a958a', '#1c1d3e')}/>`;
    return `<g class="sb-front" data-open="${on ? 1 : ''}">
      <path d="M${X1} ${F} L${X1 + 9} ${F - 5} V${T - 6} L${X1} ${T} Z" ${hc('#d6ccb8', '#262848')}/><path d="M${X1} ${F} L${X1 + 9} ${F - 5} V${F - 31} L${X1} ${F - 28} Z" ${hc('#4e3826', '#1e1a34')}/>
      <rect x="${X0}" y="${T}" width="${X1 - X0}" height="${F - T}" ${hc('#f3ede0', '#3a3c62')}/><rect x="${X0}" y="${F - 28}" width="${X1 - X0}" height="28" ${hc('#5e4430', '#2a2440')}/><path d="${boards}" ${hs('#47331f', '#1e1a30')} stroke-width=".8"/><rect x="${X0}" y="${F - 29}" width="${X1 - X0}" height="2" ${hc('#3a2a1c', '#1e1a30')}/>
      <rect x="${X0 - 2}" y="${F - 4}" width="${X1 - X0 + 4}" height="4" ${hc('#a39d92', '#1c1d3e')}/><rect x="${X0}" y="${T}" width="${X1 - X0}" height="12" fill="#2b1c12" fill-opacity=".14"/>
      <path d="M${X0 - 12} ${T + 2} L${X0 + 4} ${T - 24} H${X1 + 4} L${X1 + 18} ${T - 5} L${X1 + 14} ${T + 2} Z" ${hc('#4a5468', '#181a36')}/><path d="${tiles}" ${hs('#3a4254', '#101128')} stroke-width="1"/><path d="M${X1 + 4} ${T - 24} L${X1 + 18} ${T - 5}" ${hs('#5e6a80', '#1e2244')} stroke-width="1.6"/>
      <rect x="${X0 + 2}" y="${T - 28}" width="${X1 - X0 + 4}" height="5" rx="2" ${hc('#3a4254', '#141530')}/><circle cx="${X0 + 3}" cy="${T - 26}" r="3.6" ${hc('#3a4254', '#141530')}/><circle cx="${X1 + 5}" cy="${T - 26}" r="3.6" ${hc('#3a4254', '#141530')}/>
      <path d="M${X0 - 12} ${T + 2} H${X1 + 14}" ${hs('#2e3444', '#101128')} stroke-width="3.6"/>${Array.from({ length: 20 }, (_, i) => `<circle cx="${X0 - 9 + i * 7.2}" cy="${T + 3}" r="1.6" ${hc('#3a4254', '#141530')}/>`).join('')}
      ${sign}${win}<g class="sb-door">${door}${step}${noren}</g>${lantern}
      ${on ? `${lightPool(dm, F + 12, 60)}${lightPool((wx0 + wx1) / 2, F + 8, 40)}` : ''}</g>`;
  }
  // the front opened or shut in place, as the tour has it (2026-12-01, the final review: t10 past 源三's hours — open from 迷路's end, lunch
  // there next; shut once the group is led out) — on any save, and as the group follows the hero out (CRUISE.mount: the castle drawn while
  // they were still in the shop): its noren and its part of the castle's sig kept in step, 白鷺城 not drawn anew under the tour by the talk
  // closing or the minute's tick (the group snapped to their slots, a walk to the door cut short) — as ICHIBA.sync keeps the harbour's
  function sync() {
    const y = document.querySelector('#view .yard[data-place="castle"]'), fr = y && y.querySelector('.sb-front'), on = serving();
    if (!fr || (fr.dataset.open === '1') === on) return;
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.innerHTML = front(ground); fr.replaceWith(g.firstElementChild);
    y.dataset.sig = y.dataset.sig.replace(/^[^|]*/, sig());
  }
  saveHooks.push(() => sync());
  // 源三's shogi board tapped (PLACE_USE shogi): while he is in, his word — 一局、どうじゃ？ — and nothing more; away, the hero looks at it
  const SHOGI_SAY = ['{一局|いっきょく|一盤（棋）}、どうじゃ？', '來一盤如何？'];
  function shogiTap(yard) {
    if (yard.querySelector('.npc-genzo')) { TALK.open(yard, 'genzo', [['genzo', ...SHOGI_SAY]], null, null, { ev: true }); return; }
    const [x, y] = isoPt((SHOGI[0] + SHOGI[1]) / 2, (SHOGI[2] + SHOGI[3]) / 2, 1.2);
    yPop(yard, x, y - 10, 'しょうぎばん…'); toast('將棋盤：源三的寶貝。他在店裡的時候，點了他會邀你下一盤。', 3600);
  }
  const lines = (add) => add('genzo', SHOGI_SAY[0]);   // said aloud: the generator's (talkLines)
  return { BACK, COUNTER, TOP, STOOLS, AGARI, AG_H, TABLES, ZABUTON, SHOGI, KITCHEN, WIN, SCROLL, CLOCK, POT, TAGS, TAG_U, TAG_W, X0, X1, DOOR,
    genzoHere, open, serving, welcome, LOOK, IN, sig, shutSay, spot, day, html: sobaHtml, front, sync, shogiTap, lines };
})();

// ---- what stands in the way: the kitchen and its counter, the stools before it, the shogi corner, the 小上がり ----
WALK_BLOCK.soba = [[4.6, 22, 0, 3.95], [5.7, 17.9, 3.95, 5.15], [1.2, 3.6, 0.1, 3.9], SOBA.AGARI.slice()];
// ---- the shop's door on 白鷺城's map (PLACE_USE.castle's soba, js/71b_places.js): its box over the door as the front draws it, down
// to its step, and the spot before it, from SOBA.DOOR (2026-12-01, the final review: no literals of the door there) ----
Object.assign(PLACE_USE.castle.find((t) => t.id === 'soba'), { box: [SOBA.DOOR[0] - 2, 184, SOBA.DOOR[1] + 2, 240], go: [(SOBA.DOOR[0] + SOBA.DOOR[1]) / 2 - 600, 122] });
// ---- the things to use in the shop (spec §2.4): the stools (the one before 源三 first: where one sits down to what was ordered), the
// low tables and their cushions, the tags to order from (shut while 源三 is away, saying when it opens), the shogi board, the clock,
// the pot, the window, the scroll ----
PLACE_USE.soba = (() => {
  const { STOOLS, TABLES, ZABUTON, AG_H, SHOGI, CLOCK, WIN, SCROLL, POT, TAG_U, TAG_W, TAGS } = SOBA, shut = () => !SOBA.serving();
  const [cu, cv] = SOBA.spot(), u1 = TAG_U + TAGS.length * TAG_W - 0.6, TAGS_HIT = [[TAG_U - 0.3, 6.7], [u1, 6.7], [u1, 3.9], [TAG_U - 0.3, 3.9]].map(([u, h]) => isoPt(u, 0.05, h));
  const near = (q) => Math.hypot(q[0] - cu - 1.45, q[1] - cv);
  return [
    ...STOOLS.map(([u, v, how], i) => ({ id: 'stool' + i, name: '吧台座位', box: isoBBox(u - 0.48, u + 0.48, v - 0.45, v + 0.45, 0, 1.2), kind: 'seat', say: 'おなか すいた…！', seats: [[u, v, 0.2, how]] }))
      .sort((a, b) => near(a.seats[0]) - near(b.seats[0])),
    ...TABLES.map(([u0, u1t, v0, v1], i) => ({ id: 'table' + i, name: '矮桌', box: isoBBox(u0, u1t, v0, v1, AG_H + 0.45, AG_H + 0.6), kind: 'seat', say: 'いただきます！', seats: ZABUTON.slice(i * 4, i * 4 + 4).map(([u, v, how]) => [u, v, AG_H, how]) })),
    ...ZABUTON.map(([u, v, how], i) => ({ id: 'zabuton' + i, name: '坐墊', box: isoBBox(u - 0.75, u + 0.75, v - 0.75, v + 0.75, AG_H, AG_H + 0.7), kind: 'seat', say: 'よいしょ…', seats: [[u, v, AG_H, how]] })),
    // the tags take a tap on the wall they hang on (hit: its slanted strip), never by 源三's head under them
    { id: 'menu', name: '木牌菜單', box: isoBBox(TAG_U - 0.3, u1, 0, 0.1, 3.9, 6.7), hit: TAGS_HIT, kind: 'do', go: isoXY(8.6, 5.7), face: 'back turn', pose: 'look', buy: 'soba', when: () => !shut() },
    { id: 'fuda', name: '木牌菜單', box: isoBBox(TAG_U - 0.3, u1, 0, 0.1, 3.9, 6.7), hit: TAGS_HIT, kind: 'do', go: isoXY(8.6, 5.7), face: 'back turn', pose: 'look', when: shut, pick: () => ['じゅんびちゅう…', SOBA.shutSay()] },
    { id: 'shogi', name: '將棋盤', box: isoBBox(SHOGI[0], SHOGI[1], SHOGI[2], SHOGI[3], 0, 1.0), kind: 'do', go: isoXY(2.4, 4.6), face: 'back turn', pose: 'look', open: (y) => SOBA.shogiTap(y) },
    { id: 'clock', name: '掛鐘', box: isoBBox(0, 0.1, CLOCK[0] - 0.6, CLOCK[0] + 0.6, CLOCK[1] - 1.2, CLOCK[1] + 0.6), kind: 'do', go: isoXY(0.9, 4.6), face: 'back turn flip', pose: 'look',
      pick: () => { const h = TOWNEV.now(); return ['いま なんじ…？', `掛鐘：${Math.floor(h)} 點 ${String(Math.floor((h % 1) * 60)).padStart(2, '0')} 分`]; } },
    // the pot: boiling while the shop serves; shut, cold — nothing of boiling said, but when it opens, as its tags say (2026-12-02, A8: read
    // as it is tapped, the room perhaps drawn while it was open: the hour's changes held while the hero sat)
    { id: 'nabe', name: '煮麵鍋', box: isoBBox(POT[0] - 0.7, POT[0] + 0.7, 0, 0.9, 1.75, 3.6), kind: 'do', go: isoXY(POT[0] + 1.2, 5.7), face: 'back turn', pose: 'look', fxc: 'boil', ms: 2000,
      get say() { return shut() ? 'じゅんびちゅう…' : 'ぐつぐつ…'; }, get fx() { return shut() ? '' : 'sbnabe'; }, get snd() { return shut() ? '' : undefined; },
      toast: () => (shut() ? SOBA.shutSay() : '煮麵的大鍋：滾水大火煮，蕎麥麵只煮一下下，撈起來就馬上沖冷水。') },
    { id: 'mado', name: '窗戶', box: isoBBox(0, 0.1, WIN[0], WIN[1], WIN[2], WIN[3]), kind: 'do', go: isoXY(1.6, 6.0), face: 'back turn flip', pose: 'look', pick: () => (SOBA.day() ? ['おしろが みえる！', ''] : ['おしろが ひかってる…', '']) },
    { id: 'kakejiku', name: '掛軸', box: isoBBox(0, 0.1, SCROLL[0], SCROLL[1], SCROLL[2], SCROLL[3]), kind: 'do', go: isoXY(1.6, 9.8), face: 'back turn flip', pose: 'look',
      pick: () => ['いそがば まわれ…', '掛軸「急がば回れ」：源三最愛的諺語。越急的時候越要走穩當的路（欲速則不達）。'] }];
})();
