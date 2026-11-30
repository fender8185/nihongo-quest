"""2026-11-27 (test.5, Task 3): 作答畫面的新樣式「A 極簡版」(A2，the user's pick) — 16 px 的進度條和騎在填色前端的梅花珠、夜晚原樣的題數（白天是書籤標籤）、
題型小色標、圓角選項卡和選項的數字圓章、結果的上緣色條和圓圈裡的 ✓／×、平的琥珀色下一題；白天和夜晚的對比都至少 4.5:1；減少動態時珠子和圓圈都不動。

The user: 「我希望目前答題的那個進度條可以粗一點然後有一點風格，現在的每日練習的作答介面有些太像工程師用的沒有包裝過」; of the mockups 「A不錯但有點太花了尤其
是選項的那個線」, 「剩下幾分鐘之幾的那個底色如果是夜晚版太顯眼了跟原本一樣」; the pick 「A2A極簡版」.

The final fix (2026-11-28, the final review's Minor 4): a browser without color-mix() (Safari before 16.2) still draws the kind label's fill — plain colours,
the same as the mixes' — with its text and 新's ink 4.5:1 by day and by night: test_without_color_mix_the_kind_label_keeps_its_fill_and_its_text_stays_readable."""
import asyncio, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import websockets
from cdp import Browser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8838
URL = f"http://127.0.0.1:{PORT}/"
READY = "typeof state === 'object' && !!state.updatedAt && typeof speakScript === 'function'"

def page(b, w, h, js, touch=None, reduce=False):
    """js evaluated in b's page, opened at w×h: a phone's emulation (scale 2, a touch screen: no hover, a coarse pointer) up to 600 px wide
    unless touch says otherwise, a desktop's beyond; motion reduced (prefers-reduced-motion) when asked. One CDP session from the metrics
    to the value, so the emulation holds throughout"""
    mobile = w <= 600 if touch is None else touch
    async def go():
        async with websockets.connect(b.ws_url, max_size=None) as ws:
            n = 0
            async def call(m, p=None):
                nonlocal n; n += 1; k = n
                await ws.send(json.dumps({"id": k, "method": m, "params": p or {}}))
                while True:
                    r = json.loads(await ws.recv())
                    if r.get("id") == k:
                        if "error" in r: raise RuntimeError(f"{m}: {r['error']}")
                        return r.get("result", {})
            async def ev(src):
                r = await call("Runtime.evaluate", {"expression": src, "returnByValue": True, "awaitPromise": True})
                if "exceptionDetails" in r: raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", "eval error"))
                return r["result"].get("value")
            await call("Page.enable"); await call("Page.addScriptToEvaluateOnNewDocument", {"source": "window.NQ_E2E = 1"})
            await call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 2 if mobile else 1, "mobile": mobile})
            await call("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5} if mobile else {"enabled": False})
            await call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce" if reduce else "no-preference"}]})
            await call("Storage.clearDataForOrigin", {"origin": URL.rstrip("/"), "storageTypes": "all"})   # a fresh install each time (a test opens the page more than once)
            await call("Page.navigate", {"url": URL})
            for _ in range(450):
                try:
                    if await ev(READY): break
                except Exception: pass
                await asyncio.sleep(0.1)
            return await ev(js)
    return asyncio.run(go())

# a main-course account at week 1 (nothing learned); colours read as [r, g, b, a] — rgb(), rgba() or color(srgb …), as color-mix() gives — and
# WCAG ratios of a text's colour (over what it sits on) to what it sits on (the flat backgrounds of the element and its ancestors, composed)
KIT = r"""const wait = (ms) => new Promise((r) => setTimeout(r, ms)), box = (el) => el.getBoundingClientRect();
  const theme = (t) => { state.settings.theme = t; saveState(); applyTheme(); };
  speak = () => Promise.resolve(); speakScript = () => Promise.resolve();   // no voice: a listening question's progress line stays put
  state.stage = 'main'; state.kanaKnown = true; state.introSeen = true; state.storyV = 9; state.startChosen = true; state.currentUnit = 'm1'; saveState(); DAILY_CACHE = null;
  const rgba = (s) => { let m = String(s).match(/^rgba?\(([^)]+)\)$/); if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    m = String(s).match(/^color\(srgb ([^)]+)\)$/); if (m) { const p = m[1].split(/[\s\/]+/).filter(Boolean).map(Number); return [p[0] * 255, p[1] * 255, p[2] * 255, p.length > 3 ? p[3] : 1]; } return null; };
  const over = (t, b) => [0, 1, 2].map((i) => t[i] * t[3] + b[i] * (1 - t[3])).concat(1);
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round((Math.max(x, y) + .05) / (Math.min(x, y) + .05) * 100) / 100; };
  const hex = (c) => c && '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  const bgOf = (el) => { const chain = []; for (let n = el; n; n = n.parentElement) chain.unshift(n); let c = [255, 255, 255, 1];
    chain.forEach((n) => { const k = rgba(getComputedStyle(n).backgroundColor); if (k && k[3] > 0) c = over(k, c); }); return c; };
  const read = (el, prop = 'color') => ratio(over(rgba(getComputedStyle(el)[prop]), bgOf(el)), bgOf(el));   // its text (or a stroke: prop) on what it sits on
  // an item asked as the current card, a question of it given or built, its preview skipped, the fonts in
  const ask = async (item, q) => { startSession('items', { items: [item, item] }); route(); const e = currentEntry(); e.preview = false; e.autoPlayed = true;
    e.q = q || makeQuestion(item, {}); renderPractice(); window.scrollTo(0, 0); await wait(60); if (document.fonts) await document.fonts.ready; return e; };
  const word = (w) => REG.vocab.find((v) => v.builtin && jaPlain(v.w) === w);
  const done = () => { SESSION = null; document.body.classList.remove('practicing'); };"""
PHONE, WIDE = (390, 664), (1280, 800)
KIND = {'v': ('單字', '#b8463a'), 'g': ('文法', '#3e5f8e'), 'l': ('聽力', '#477754'), 'r': ('閱讀', '#6b4d8a'), 'k': ('漢字', '#8a6620'), 'a': ('假名', '#a94a63'), 'c': ('變化練習', '#2f6f73'), 'm': ('錯題本', '#55525e')}

def _hx(s): return [int(s[i:i + 2], 16) for i in (1, 3, 5)]
def near(a, b, tol=2.5): return a is not None and all(abs(x - y) <= tol for x, y in zip(_hx(a), _hx(b)))
def mix(a, b, p): x, y = _hx(a), _hx(b); return '#' + ''.join('%02x' % round(x[i] * p + y[i] * (1 - p)) for i in range(3))
def kind_fill(k, t): return KIND[k][1] if t == 'day' else mix(KIND[k][1], '#1c1e38', .76)   # 課程's covers: full by day, 76% under the night lamps

# the bar (prBarHtml): 16 px, the bead (24 px) centred on the fill's end at 0%, 50% and 100%, in sight (not clipped, nothing over it) and inside
# the strip's gaps (clear of ✕ and the count); a plain .bar elsewhere keeps its 8 px, its border and its clipped fill; the 模擬考 keeps its bar
def test_the_bar_is_16px_with_its_bead_at_the_fills_end(b):
    js = "(async () => { " + KIT + """ theme('night'); await ask(word('学校'), makeVocabQuestion(word('学校'), { forceFmt: 'v-meaning' })); const sc = sessionCount, out = {};
      for (const pct of [0, 50, 100]) { window.sessionCount = () => ({ before: pct, n: Math.max(1, pct), total: 100 }); SESSION.barPct = pct; renderPractice(); await wait(30); document.querySelectorAll('.pq-bead').forEach((x) => x.getAnimations().forEach((a) => a.finish()));   // the bead's pop as it turns (2026-11-30) over
        const bar = document.querySelector('.pr-top > .bar'), fill = bar.firstElementChild, bead = fill.querySelector('.pq-bead'), B = box(bar), F = box(fill), D = box(bead);
        const x = box(document.querySelector('.pr-top > .btn-icon')), c = box(document.querySelector('.pr-top > .pr-count')), hit = document.elementFromPoint(D.left + D.width / 2, D.top + D.height / 2);
        out[pct] = { h: B.height, fill: Math.round(F.width / B.width * 100), x: Math.round((D.left + D.width / 2 - F.right) * 2) / 2, y: Math.round((D.top + D.height / 2 - B.top - B.height / 2) * 2) / 2,
          size: [D.width, D.height], seen: hit === bead, clear: D.left >= x.right && D.right <= c.left }; }
      window.sessionCount = sc; done();
      const plain = document.createElement('div'); plain.className = 'bar'; plain.innerHTML = '<span style="width:50%"></span>'; document.body.appendChild(plain);
      out.plain = { h: box(plain).height, over: getComputedStyle(plain).overflowX, border: getComputedStyle(plain).borderTopWidth }; plain.remove();
      window.speak = () => Promise.resolve(); window.speakScript = () => Promise.resolve(); location.hash = '#/exam'; route(); await wait(300); startExam(); await wait(600);
      const xb = document.querySelector('#view .pr-top > .bar');
      out.exam = { bar: xb ? [xb.className, box(xb).height] : null, card: Boolean(document.querySelector('#view .q-card')), pq: document.querySelectorAll('#view [class*="pq-"]').length };
      return JSON.stringify(out); })()"""
    for w, h in (PHONE, WIDE):
        r = json.loads(page(b, w, h, js))
        for pct in ('0', '50', '100'):
            x = r[pct]
            assert x['h'] == 16 and x['fill'] == int(pct) and x['x'] == 0 and x['y'] == 0 and x['size'] == [24, 24] and x['seen'] and x['clear'], (w, h, pct, x)
        assert r['plain'] == {'h': 8, 'over': 'hidden', 'border': '1px'}, (w, h, r['plain'])   # other bars as before
        assert r['exam'] == {'bar': ['bar', 8], 'card': True, 'pq': 0}, (w, h, r['exam'])   # the 模擬考's runner keeps today's look

# the count (prCountHtml): by night today's plain count — no background, no padding, its weight (the user: the pill was too bright by night);
# by day a quiet book label (--label, 2 px 9 px, bold); its text the same; 4.5:1 either way
def test_the_count_is_plain_by_night_and_a_label_by_day(b):
    js = "(async () => { " + KIT + """ await ask(word('学校'), makeVocabQuestion(word('学校'), { forceFmt: 'v-meaning' })); const out = {};
      for (const t of ['night', 'day']) { theme(t); renderPractice(); const c = document.querySelector('.pr-top > .pr-count'), cs = getComputedStyle(c), bg = rgba(cs.backgroundColor);
        out[t] = { text: c.textContent.trim(), bg: bg[3] ? hex(bg) : 'none', pad: cs.padding, weight: cs.fontWeight, ratio: read(c) }; }
      done(); return JSON.stringify(out); })()"""
    for w, h in (PHONE, WIDE):
        r = json.loads(page(b, w, h, js))
        n, d = r['night'], r['day']
        assert n['bg'] == 'none' and n['pad'] == '0px' and n['weight'] == '400' and n['ratio'] >= 4.5, (w, h, n)
        assert d['bg'] == '#f6efdf' and d['pad'] == '2px 9px' and d['weight'] == '700' and d['ratio'] >= 4.5, (w, h, d)
        assert n['text'] == d['text'] and '/' in n['text'], (w, h, r)

# every kind the app asks — 單字 文法 聽力 閱讀 漢字 假名 變化練習 錯題本 — a small filled label at the head of the label row naming it, in its
# colour (by night dimmed as 課程's covers are), its text 4.5:1 on its fill; the row's own text without the kind's word; 新 an outline in the
# kind's ink, 4.5:1 on the page. By night and by day
KINDS_JS = "(async () => { " + KIT + """ const t = todayStr(), out = {};
      const mk = (id, prompt, answer) => ({ id, cat: '單字', prompt, answer, wrong: '', why: '', count: 1, streak: 0, mastered: false, note: '', date: t });
      state.mistakes = [mk('mk_a', 'さくら', '櫻花'), mk('mk_b', 'うめ', '梅花'), mk('mk_c', 'もも', '桃子'), mk('mk_d', 'きく', '菊花')];
      const g = REG.grammar.find((x) => x.u === 'm1' && (x.t || 'choice') === 'choice'), c = REG.drills[0];
      const kinds = { v: [word('学校'), makeVocabQuestion(word('学校'), { forceFmt: 'v-meaning' })], g: [g, makeQuestion(g, { choiceOnly: true })], l: [REG.listen.find((x) => x.lv === 'N5')],
        r: [REG.read.find((x) => x.lv === 'N5')], k: [REG.kanji.find((x) => x.lv === 'N5')], a: [REG.kana[0]], c: [c, makeQuestion(c, { choiceOnly: true })] };
      const look = () => { const lab = document.querySelector('.q-card > .q-label'), tag = lab.firstElementChild, rest = tag.nextElementSibling, chip = lab.querySelector('.chip-accent');
        const page = bgOf(document.querySelector('.q-card')), cc = chip && getComputedStyle(chip);
        return { kind: document.querySelector('.q-card').dataset.pqKind, tag: tag.classList.contains('pq-kind-tag') ? tag.textContent : null, fill: hex(rgba(getComputedStyle(tag).backgroundColor)), ratio: read(tag),
          rest: rest ? rest.textContent : '', label: currentEntry().q.label,
          chip: chip ? { text: chip.textContent, bg: rgba(cc.backgroundColor)[3], edge: hex(rgba(cc.borderTopColor)), ink: hex(rgba(cc.color)), ratio: ratio(rgba(cc.color), page) } : null }; };
      for (const th of ['night', 'day']) { theme(th); out[th] = {};
        for (const [k, [it, q]] of Object.entries(kinds)) { await ask(it, q); out[th][k] = look(); }
        startSession('mistakes'); route(); renderPractice(); await wait(30); out[th].m = look(); }
      done(); return JSON.stringify(out); })()"""

def check_kinds(r, where):
    for t in ('night', 'day'):
        assert sorted(r[t]) == sorted(KIND), (where, t, sorted(r[t]))
        for k, (name, _) in KIND.items():
            x = r[t][k]
            assert x['kind'] == k and x['tag'] == name and x['ratio'] >= 4.5, (where, t, k, x)
            assert near(x['fill'], kind_fill(k, t)), (where, t, k, x['fill'], kind_fill(k, t))
            assert not x['rest'].startswith(name) and x['label'] == f"{name} · {x['rest']}", (where, t, k, x)   # the row's text: the label without its kind
            if k != 'm':   # a new item's 新: an outline in the kind's ink (the notebook's card has no 新)
                c = x['chip']
                assert c and c['text'] == '新' and c['bg'] == 0 and c['edge'] == c['ink'] and c['ratio'] >= 4.5, (where, t, k, c)

def test_each_kind_has_its_label_in_its_colour(b):
    for w, h in (PHONE, WIDE):
        check_kinds(json.loads(page(b, w, h, KINDS_JS)), (w, h))

# the final review's Minor 4: --pq-kind-c and --pq-kind-ink were color-mix() in a custom property with no fallback, so a browser without it (Safari
# before 16.2, Chrome before 111) drew the label with no fill and its cream text vanished on the page by day. A browser without color-mix()
# is made here by renaming the function in the stylesheet itself (every use of it: a property that uses it is dropped as an old browser drops
# it, a custom property that holds it stays valid and draws nothing, and the @supports that guards the mixes is false), the page's own sheet
# switched off for the copy: the label's fill, its text and 新's ink are then the plain colours — the same as the mixes' to within a rounding
NOMIX = """(async () => { const link = document.querySelector('link[rel="stylesheet"][href*="app.css"]'), css = await (await fetch(link.href)).text(), n = css.split('color-mix(').length - 1;
  const style = document.createElement('style'); style.textContent = css.split('color-mix(').join('color-mixx('); document.head.appendChild(style); link.disabled = true;
  const probe = document.createElement('div'); probe.setAttribute('data-pq-kind', 'v'); probe.style.background = 'color-mix(in srgb, red, blue)'; document.body.appendChild(probe);
  const out = { n, own: getComputedStyle(probe).getPropertyValue('--pq-kind-c').trim() }; probe.remove(); out.kinds = JSON.parse(await (""" + KINDS_JS + """)); return JSON.stringify(out); })()"""

def test_without_color_mix_the_kind_label_keeps_its_fill_and_its_text_stays_readable(b):
    r = json.loads(page(b, *PHONE, NOMIX))
    assert r['n'] >= 100 and not r['own'].startswith('color-mix'), (r['n'], r['own'])   # the stylesheet had color-mix() all over; the label's variable now holds a plain colour
    check_kinds(r['kinds'], 'without color-mix')

# each option's number (the options' own .kbd) a quiet badge where there is a keyboard and a fine pointer — 1–4, a 22 px circle at the
# option's left and in its middle, 4.5:1; answered, the right one's in --ok, the picked wrong one's in --bad, 4.5:1 — and none on a touch
# screen (2026-11-11, the user; Ruling 37): not on a word question, a kana glyph question or a reading question's panel, at a phone's sizes
# and a tablet's; the key hint 按 1–4 作答 with the badges. By night and by day
def test_option_numbers_show_with_a_keyboard_and_never_on_a_touch_screen(b):
    js = "(async () => { " + KIT + """ const v = word('学校'), out = {};
      const nums = () => [...document.querySelectorAll('.q-card .opt')].map((o) => { const n = o.querySelector(':scope > .kbd'), cs = getComputedStyle(n), N = box(n), O = box(o);
        return { text: n.textContent, shown: cs.display !== 'none', size: [N.width, N.height], round: cs.borderTopLeftRadius === '50%', left: Math.round(N.left - O.left),
          mid: Math.abs((N.top + N.bottom) / 2 - (O.top + O.bottom) / 2) <= 1, ratio: cs.display !== 'none' ? read(n) : 0 }; });
      const hint = () => { const k = document.querySelector('.pr-actions .kbd-hint'); return Boolean(k) && getComputedStyle(k).display !== 'none'; };
      for (const th of ['night', 'day']) { theme(th); const e = await ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })); out[th] = { word: nums(), hint: hint() };
        await ask(REG.kana[0], makeQuestion(REG.kana[0], { forceFmt: 'a-read' })); out[th].glyph = nums(); out[th].glyphOpts = Boolean(document.querySelector('.opts.glyph'));
        await ask(REG.read.find((x) => x.lv === 'N5')); out[th].reading = nums();
        const e2 = await ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })), pick = (e2.q.answer + 1) % 4; answerCurrent(pick); await wait(30);
        const badge = (i) => { const n = document.querySelectorAll('.q-card .opt')[i].querySelector('.kbd'), cs = getComputedStyle(n); return { shown: cs.display !== 'none', bg: hex(rgba(cs.backgroundColor)), ratio: cs.display !== 'none' ? read(n) : 0 }; };
        const root = getComputedStyle(document.documentElement);
        out[th].answered = { right: badge(e2.q.answer), wrong: badge(pick), okv: root.getPropertyValue('--ok').trim(), badv: root.getPropertyValue('--bad').trim() }; }
      done(); return JSON.stringify(out); })()"""
    for (w, h, touch) in ((390, 664, True), (430, 740, True), (768, 1024, True), (390, 664, False), (1280, 800, False)):
        r = json.loads(page(b, w, h, js, touch=touch))
        for t in ('night', 'day'):
            x = r[t]
            assert x['glyphOpts'] and x['hint'] == (not touch), (w, h, touch, t, x)
            for k in ('word', 'glyph', 'reading'):
                assert [o['text'] for o in x[k]] == ['1', '2', '3', '4'], (w, h, touch, t, k, x[k])
                assert all(o['shown'] != touch for o in x[k]), (w, h, touch, t, k, x[k])   # four with a keyboard, none on a touch screen
            if touch:
                assert not x['answered']['right']['shown'] and not x['answered']['wrong']['shown'], (w, h, touch, t, x['answered'])
                continue
            for o in x['word'] + x['reading']:
                assert o['size'] == [22, 22] and o['round'] and 10 <= o['left'] <= 18 and o['mid'] and o['ratio'] >= 4.5, (w, h, t, o)
            assert all(o['size'] == [22, 22] and o['round'] and o['ratio'] >= 4.5 for o in x['glyph']), (w, h, t, x['glyph'])   # in the corner
            a = x['answered']
            assert near(a['right']['bg'], a['okv']) and near(a['wrong']['bg'], a['badv']) and a['right']['ratio'] >= 4.5 and a['wrong']['ratio'] >= 4.5, (w, h, t, a)

# the result's head (phone's panel and the box under the options on a wide screen): ✓ or × in a 28 px circle of --ok／--bad, its stroke in
# --pq-on-mark (3:1 at least: a mark, not text), the head's words 4.5:1 on the panel; a 4 px ok／bad edge along its rounded top (a top border
# of the slip's own 14 px corner curve, no flat strip: fix round 1); 下一題 flat amber, its words 4.5:1; the circle pops in (in the panel once
# it has risen). Right and wrong, by night and by day
def test_the_result_heads_circle_right_and_wrong(b):
    js = "(async () => { " + KIT + """ const v = word('学校'), out = {};
      for (const th of ['night', 'day']) { theme(th); for (const right of [true, false]) { const e = await ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' }));
        answerCurrent(right ? e.q.answer : (e.q.answer + 1) % 4); await wait(30);
        const sheet = document.querySelector('.fb-sheet'), slip = sheet || document.querySelector('.q-card .feedback'), head = slip.querySelector('.fb-head'), svg = head.querySelector(':scope > svg:first-child');
        const cs = getComputedStyle(svg), edge = getComputedStyle(slip, '::before'), next = document.getElementById('btnNext'), ncs = getComputedStyle(next), root = getComputedStyle(document.documentElement);
        const mark = right ? '--ok' : '--bad';   // its size as laid out (it is mid-pop now: scaled)
        out[th + (right ? 'Right' : 'Wrong')] = { sheet: Boolean(sheet), cls: head.className, size: [cs.width, cs.height], round: cs.borderTopLeftRadius === '50%', fill: hex(rgba(cs.backgroundColor)), want: root.getPropertyValue(mark).trim(),
          stroke: ratio(rgba(cs.color), rgba(cs.backgroundColor)), words: read(head.querySelector(':scope > span')),
          edge: [edge.content !== 'none', edge.borderTopWidth, hex(rgba(edge.borderTopColor)), edge.borderTopLeftRadius, edge.borderTopRightRadius, parseFloat(edge.height) >= 14, rgba(edge.backgroundColor)[3], getComputedStyle(slip).borderTopLeftRadius],
          next: [hex(rgba(ncs.backgroundColor)), hex(rgba(ncs.color)), ratio(rgba(ncs.color), rgba(ncs.backgroundColor))], pop: svg.getAnimations().map((a) => a.animationName) }; } }
      done(); return JSON.stringify(out); })()"""
    for w, h in (PHONE, WIDE):
        r = json.loads(page(b, w, h, js))
        for k, x in r.items():
            right = k.endswith('Right')
            assert x['sheet'] == (w <= 600) and x['cls'] == ('fb-head ok' if right else 'fb-head bad'), (w, h, k, x)
            assert x['size'] == ['28px', '28px'] and x['round'] and near(x['fill'], x['want']) and x['stroke'] >= 3, (w, h, k, x)
            assert x['words'] >= 4.5, (w, h, k, x)
            e = x['edge']   # drawn, 4 px, ok／bad, along the slip's own 14 px corners, as tall as they are, no fill
            assert e[0] and e[1] == '4px' and near(e[2], x['want']) and e[3] == e[4] == e[7] == '14px' and e[5] and e[6] == 0, (w, h, k, x)
            assert x['next'][0] == '#f0a660' and x['next'][1] == '#2e1c12' and x['next'][2] >= 4.5, (w, h, k, x)
            assert x['pop'] == ['iconPop'], (w, h, k, x)   # ✓ and × alike

# motion reduced (prefers-reduced-motion): the bar's fill — and the bead riding it — does not slide to its new place, and the result's circle
# does not pop; without it, both play (1.0.41's slide, the circle after the panel's rise)
def test_the_bead_and_the_circle_follow_reduced_motion(b):
    js = "(async () => { " + KIT + """ const v = word('学校'); const e = await ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })); answerCurrent(e.q.answer); await wait(30);
      const svg = document.querySelector(':is(.fb-sheet, .q-card) .fb-head > svg'), out = { pop: svg.getAnimations().map((a) => a.animationName) };
      nextQuestion(); await wait(30); const fill = document.querySelector('.pr-top > .bar > span'), cs = getComputedStyle(fill);
      out.slide = { cls: fill.className, names: fill.getAnimations().map((a) => a.animationName), ease: cs.transitionDuration };
      done(); return JSON.stringify(out); })()"""
    for w, h in (PHONE, WIDE):
        moving = json.loads(page(b, w, h, js))
        assert moving['pop'] == ['iconPop'] and moving['slide']['cls'] == 'slide' and moving['slide']['names'] == ['barSlide'], (w, h, moving)
        still = json.loads(page(b, w, h, js, reduce=True))
        assert still['pop'] == [] and still['slide']['names'] == [] and still['slide']['ease'] == '0s', (w, h, still)

# nothing moves on the answer, right or wrong (fix round 1): the label row's top, the instruction, the question and the options stay put —
# a new item (新 turning into dots), a review answered right and missed (錯題複習 comes), one missed into a leech (錯題複習 and 常錯 come), a
# word on the ladder missed into a leech (常錯 comes to a row already two lines at 360: it goes on one line, holding its height), a leech, an
# encore and a 再練一次 copy missed. Every chip is set into the row's line, so a row of chips is a line tall (20.8 px, a phone's and — since 2026-11-30 — a wide screen's,
# BASE's height for a row with no chip), and before the answer no row wraps where BASE's did not (BASE: a chip's row 26.8, two lines 41.8).
# At 360, 375, 390, 412 and 430 wide and 1280; words asked by their kanji (one asked by its reading: test_wide_screens_keep_the_options_put),
# measured once the answer's pop is over
def test_nothing_moves_on_the_answer(b):
    js = "(async () => { " + KIT + """ const out = {}, t = todayStr(), v = word('勉強'), w2 = word('手紙');
      const rec = (o) => Object.assign({ b: 2, s: 5, d: 5, due: t, n: 3, ok: 3, ng: 0, st: 2, last: addDays(t, -5), lapse: 0, intro: addDays(t, -20), f: {} }, o);
      const tops = () => Object.fromEntries([...document.querySelectorAll('.q-card > :is(.q-label, .q-instr, .q-stem), .q-card .opt')].flatMap((el, i) => {
        const r = box(el), k = el.className.split(' ')[0] + i, top = [k, Math.round(r.top * 10) / 10];
        return el.matches('.opt') ? [top, ['h ' + k, Math.round(r.height * 10) / 10]] : [top]; }));   // the options' heights too (the re-review's nit)
      const row = () => Math.round(box(document.querySelector('.q-card > .q-label')).height * 10) / 10;
      const g = REG.grammar.find((x) => unitTag(x) === '第 1–2 週・格助詞' && (x.t || 'choice') === 'choice' && (makeQuestion(x, { choiceOnly: true }) || {}).fmt === 'g-choice');
      const cases = [['newRight', v, null, {}, true], ['newWrong', v, null, {}, false], ['reviewRight', w2, rec({}), {}, true], ['reviewWrong', w2, rec({}), {}, false],
        ['toLeech', w2, rec({ lapse: 3 }), {}, false], ['ladderToLeech', w2, rec({ rl: 1, lapse: 3 }), {}, false], ['leech', w2, rec({ rl: 1, lapse: 5, leech: true }), {}, false],
        ['encore', w2, rec({}), { encore: true }, false], ['redo', w2, rec({}), { requeued: true }, false]];
      // a phone: a grammar question on the ladder whose row is two lines at 360 (its unit's name, 錯題複習, the dots under) missed into a leech —
      // 常錯 would fill the dots' line (its options at the foot; on a wide screen its filled blank re-lays the sentence, BASE's own move)
      if (innerWidth <= 600) cases.push(['grammarLadderToLeech', g, rec({ rl: 1, lapse: 3 }), {}, false]);
      for (const [k, it, srs, flags, right] of cases) { if (srs) state.srs[it.key] = srs; else delete state.srs[it.key];
        const e = await ask(it, it.kind === 'g' ? makeQuestion(it, { choiceOnly: true }) : makeVocabQuestion(it, { forceFmt: 'v-meaning' })); Object.assign(e, flags); renderPractice(); await wait(30);
        const before = tops(), r0 = row(); answerCurrent(right ? e.q.answer : (e.q.answer + 1) % 4); await wait(1100); const after = tops();
        out[k] = { reveal: Boolean(e.q.revealHtml), rows: [r0, row()], moved: Object.keys(before).filter((n) => after[n] === undefined || Math.abs(after[n] - before[n]) > 0.5).map((n) => n + ' ' + Math.round((after[n] - before[n]) * 10) / 10) }; }
      // the row no wider than BASE's: 「單字」N5 · 例句填空 on the ladder or as an encore is one line at 360 (BASE's 26.8; the label at its first
      // width wrapped it to 41.8 — the review); drawn only, not answered (a fill-in's blank is filled on the answer)
      const m = word('毎晩'); out.cloze = {};
      for (const [k, srs, flags] of [['ladder', rec({ rl: 1, lapse: 1 }), {}], ['encore', rec({}), { encore: true }]]) { state.srs[m.key] = srs;
        const e = await ask(m, makeVocabQuestion(m, { forceFmt: 'v-cloze' })); Object.assign(e, flags); renderPractice(); await wait(30); out.cloze[k] = [e.q.label, row()]; }
      done(); return JSON.stringify(out); })()"""
    for w, h in ((360, 640), (375, 553), (390, 664), (412, 780), (430, 740), WIDE):
        r = json.loads(page(b, w, h, js))
        line = 20.8   # 13 px wide too since 2026-11-30 (the wide practice type a step up; 19.2 at its 12 before)
        cloze = r.pop('cloze')
        assert all(lab == '單字 · N5 · 例句填空' and h_ == line for lab, h_ in cloze.values()), (w, h, cloze)
        for k, x in r.items():
            assert not x['reveal'] and x['moved'] == [], (w, h, k, x)
        assert r['newRight']['rows'] == [line, line] and r['reviewRight']['rows'] == [line, line], (w, h, r)   # 新 a line tall, so are the dots
        for k in ('encore', 'redo', 'reviewWrong'):
            assert r[k]['rows'][0] == line, (w, h, k, r[k])   # a chip's row before the answer one line, as BASE's (26.8)
        assert r['leech']['rows'][0] == (35.8 if w <= 375 else line), (w, h, r['leech'])   # at 360 and 375 two lines, as BASE's (41.8); one line from 390, as BASE's (26.8)
        if w <= 600:
            x = r['grammarLadderToLeech']
            assert x['rows'][0] == (35.8 if w == 360 else line), (w, h, x)   # two lines at 360 (BASE 41.8), one from 375 (BASE 26.8)
            if w == 360: assert x['rows'][1] == line, (w, h, x)   # answered: one line, its height of before held under it

# every text in sight on the practice screens 4.5:1 to what it sits on (the mockup's walker, mock/tools/checks.js: a gradient behind counts each
# of its colours, the worst wins; opacity counted; text covered by the result panel, or drawn by ::before/::after or in an SVG, not seen),
# by night and by day, on a phone and a wide screen — a word, a grammar, a listening and a reading question, before and after a wrong answer
# (a right one for the word), a tile question before and given up, the word, grammar and kana previews and the 常錯 card; the result's
# chips (連對 3 and 這次記住了 in its head, 升到熟悉 and 已移出錯題本 by the level's dots: a phone's panel read at its top and at its end) and a
# spelled conjugation's miss (你的答案 with its wrong character marked) — each of those walked (fix round 1). Not the controls put out of
# use on purpose (WCAG's inactive components): the answer's other options faded, the used tiles, a 確定 not yet lit
WALK = r"""const toC = (s) => { s = String(s || '').trim(); if (s === 'transparent') return [0, 0, 0, 0]; return rgba(s); };
  const split = (s) => { const out = []; let d = 0, cur = ''; for (const ch of s) { if (ch === '(') d++; else if (ch === ')') d--; if (ch === ',' && d === 0) { out.push(cur.trim()); cur = ''; } else cur += ch; } if (cur.trim()) out.push(cur.trim()); return out; };
  const grads = (img, size) => { const out = []; out.cover = false; if (!img || img === 'none') return out; const ls = split(img), ss = split(size || 'auto');
    ls.forEach((l, i) => { const sz = ss[i % ss.length] || 'auto'; if (sz.split(/\s+/).some((v) => /^[\d.]+px$/.test(v) && parseFloat(v) <= 3)) return;
      const cs = []; const re = /rgba?\([^)]*\)|color\(srgb [^)]*\)|transparent/g; let m; while ((m = re.exec(l))) { const c = toC(m[0]); if (c) cs.push(c); }
      if (cs.length && cs.every((c) => c[3] >= 1) && /^linear-gradient/.test(l) && /^(auto|100% 100%|auto auto)$/.test(sz.trim())) out.cover = true; out.push(...cs); }); return out; };
  const mixC = (x, y, o) => [0, 1, 2].map((i) => x[i] * o + y[i] * (1 - o)).concat(1);
  const lows = () => { const bad = [], seen = new Set(), walked = [], tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n = 0;
    for (let t = tw.nextNode(); t; t = tw.nextNode()) { if (!t.textContent.trim()) continue; const el = t.parentElement;
      if (!el || el.closest('svg, script, style, template, .faded, button:disabled:not(.opt), .koto-coin, .pq-combo')) continue;   // 連對 N: in the fill's box, on the track ahead of it — its own test reads it on what it sits on (test_the_bead_blooms_over_the_set_and_the_run_rides_beside_it)
      const cs = getComputedStyle(el); if (cs.visibility !== 'visible' || cs.display === 'none') continue;
      const rg = document.createRange(); rg.selectNodeContents(t); const r = [...rg.getClientRects()].find((x) => x.width > 1 && x.height > 1); if (!r) continue;
      const cx = r.left + Math.min(r.width / 2, 8), cy = r.top + r.height / 2; if (cx < 0 || cy < 0 || cx > innerWidth || cy > innerHeight) continue;
      const top = document.elementFromPoint(cx, cy); if (!top || !(top === el || el.contains(top) || top.contains(el))) continue;
      const chain = []; for (let k = el; k && k.nodeType === 1; k = k.parentElement) chain.unshift(k);
      let set = [[255, 255, 255, 1]]; const fades = [];
      for (const k of chain) { const s = getComputedStyle(k), op = parseFloat(s.opacity); if (op < 1) fades.push({ op, out: set[0] });
        const bc = toC(s.backgroundColor); if (bc && bc[3] > 0) set = set.map((b) => over(bc, b));
        const gs = grads(s.backgroundImage, s.backgroundSize); if (gs.length) { const next = gs.cover ? [] : set.slice(); set.forEach((b) => gs.forEach((g) => next.push(over(g, b)))); set = next.slice(0, 96); } }
      const fg = toC(cs.color); if (!fg) continue; let worst = 99;
      for (const b of set) { let f = over(fg, b), bb = b; for (let i = fades.length - 1; i >= 0; i--) { f = mixC(f, fades[i].out, fades[i].op); bb = mixC(bb, fades[i].out, fades[i].op); } worst = Math.min(worst, ratio(f, bb)); }
      n++; walked.push((el.closest('mark') ? 'mark:' : '') + t.textContent.trim()); const key = el.className + '|' + t.textContent.trim().slice(0, 10);
      if (worst < 4.5 && !seen.has(key)) { seen.add(key); bad.push([t.textContent.trim().slice(0, 12), worst, String(el.className).slice(0, 40)]); } }
    return { n, bad, walked }; };"""
def test_every_text_on_the_practice_screens_reads_at_4_5_by_day_and_night(b):
    js = "(async () => { " + KIT + WALK + """ const out = {}, v = word('毎晩'), w2 = word('手紙'), cj = REG.grammar.find((x) => x.t === 'conj' && x.g === '5' && x.f === 'te'),
        g = REG.grammar.find((x) => x.u === 'm3' && x.lv === 'N5' && (x.t || 'choice') === 'choice' && x.why),
        l = REG.listen.find((x) => x.lv === 'N5' && x.t === 'dialog'), rd = REG.read.find((x) => x.lv === 'N5'), ord = REG.grammar.find((x) => x.lv === 'N5' && (makeQuestion(x, { forceFmt: 'g-order' }) || {}).fmt === 'g-order');
      const check = async (name, draw) => { await draw(); await wait(1100); const r = lows(); out[name] = r; };
      const wrong = async (it, q) => { const e = await ask(it, q); answerCurrent((e.q.answer + 1) % e.q.options.length); };
      for (const th of ['night', 'day']) { theme(th);
        await check(th + ':word', () => ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })));
        await check(th + ':wordWrong', () => wrong(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })));
        await check(th + ':wordRight', async () => { const e = await ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })); answerCurrent(e.q.answer); });
        await check(th + ':grammar', () => ask(g, makeQuestion(g, { choiceOnly: true })));
        await check(th + ':grammarWrong', () => wrong(g, makeQuestion(g, { choiceOnly: true })));
        await check(th + ':listen', () => ask(l));
        await check(th + ':listenWrong', () => wrong(l));
        await check(th + ':reading', () => ask(rd));
        await check(th + ':readingWrong', () => wrong(rd));
        await check(th + ':tiles', () => ask(ord, makeQuestion(ord, { forceFmt: 'g-order' })));
        await check(th + ':tilesGiven', async () => { await ask(ord, makeQuestion(ord, { forceFmt: 'g-order' })); finishCustom(currentEntry(), false, '（看了答案）'); });
        for (const [k, it] of [['wordPreview', v], ['grammarPreview', REG.grammar.find((x) => x.u === 'm1' && lessonSecKey(x))], ['kanaPreview', REG.kana[0]]]) {
          await check(th + ':' + k, async () => { startSession('items', { items: [it, it] }); route(); const e = currentEntry(); e.preview = true; e.previewDone = false; e.autoPlayedPreview = true; renderPractice(); }); }
        await check(th + ':relearn', async () => { const t = todayStr(); state.srs[v.key] = { b: 1, s: 1, d: 5, due: t, n: 6, ok: 2, ng: 4, st: 0, last: addDays(t, -1), lapse: 4, intro: addDays(t, -30), leech: true, rl: 0, f: {} };
          startSession('items', { items: [v, v] }); route(); renderPractice(); delete state.srs[v.key]; });
        // the result's chips: a run of three (連對 3), a 再練一次 copy answered right (這次記住了), a level reached (升到熟悉), out of the notebook
        const chips = async () => { const e = await ask(w2, makeVocabQuestion(w2, { forceFmt: 'v-meaning' })); SESSION.combo = 2; answerCurrent(e.q.answer); await wait(1100);
          Object.assign(e, { lvUp: '熟悉', requeued: true, mistakeDone: true }); renderPractice(); };
        await check(th + ':resultChips', chips);
        await check(th + ':resultChipsEnd', async () => { await chips(); const body = document.querySelector('.fb-sheet-body'); if (body) body.scrollTop = 1e6; else window.scrollTo(0, 1e6); });
        // a spelled conjugation missed: 你的答案 with its first wrong character marked
        await check(th + ':spelledMiss', async () => { state.settings.conjInput = 'tiles'; srsAnswer(cj.key, true); state.srs[cj.key].b = 1; const e = await ask(cj, makeGrammarQuestion(cj, {}));
          finishCustom(e, false, answerKana(JConj.conjVerb(cj.v, cj.g, cj.f)).slice(0, -1) + 'た'); });
        // the summary in the same look (2026-11-30): a set with a miss (its list of misses under it)
        await check(th + ':summary', async () => { const e = await ask(v, makeVocabQuestion(v, { forceFmt: 'v-meaning' })); answerCurrent((e.q.answer + 1) % 4); SESSION.idx = SESSION.entries.length; renderPractice(); renderPractice(); }); }   // drawn again: at rest (its cards pop in later, 2026-11-30)
      done(); return JSON.stringify(out); })()"""
    for w, h in (PHONE, WIDE):
        r = json.loads(page(b, w, h, js))
        assert len(r) == 2 * 19, (w, h, sorted(r))
        bad = {k: x['bad'] for k, x in r.items() if x['bad']}
        assert not bad, (w, h, bad)
        assert all(x['n'] >= 8 for x in r.values()), (w, h, {k: x['n'] for k, x in r.items()})   # each screen's text was walked
        for t in ('night', 'day'):   # the result's chips and the marked character among them
            seen = r[t + ':resultChips']['walked'] + r[t + ':resultChipsEnd']['walked']
            assert all(any(s.startswith(c) for s in seen) for c in ('連對 3', '這次記住了', '升到熟悉', '已移出錯題本')), (w, h, t, seen)
            assert any(s.startswith('mark:') for s in r[t + ':spelledMiss']['walked']), (w, h, t, r[t + ':spelledMiss']['walked'])

# 2026-11-30 (the user: 「好全都改，有問題的照你的建議來」, the eleven points of the practice screen's review):
# 1. before the answer 發音 and 例句 (and R) read only what the card shows — the word asked for its meaning, a 漢字寫法's reading, a 換句話說's
#    word, a 句意拼貼's sentence; 讀音, 中翻日, 看圖選字, 例句填空, a kana's sound and a kanji's reading read their answer out. A listening
#    question's 再聽一次 is its only play button before the answer (the 發音 under it did the same)
def test_before_the_answer_no_sound_gives_it_away(b):
    js = "(async () => { " + KIT + """ const out = {}, said = []; speak = (t) => { said.push(t); return Promise.resolve(); }; speakScript = () => { said.push('[script]'); return Promise.resolve(); }; toast = () => {};
      const w = word('学校'), g = REG.grammar.find((x) => x.u === 'm3' && x.lv === 'N5' && (x.t || 'choice') === 'choice' && x.why), zh = REG.grammar.find((x) => x.zt && x.lv === 'N5');
      const kj = REG.kanji.find((x) => x.lv === 'N5'), ka = REG.kana[3], l = REG.listen.find((x) => x.lv === 'N5' && x.t === 'dialog');
      const cases = [['v-meaning', w, makeVocabQuestion(w, { forceFmt: 'v-meaning' })], ['v-reading', w, makeVocabQuestion(w, { forceFmt: 'v-reading' })], ['v-recall', w, makeVocabQuestion(w, { forceFmt: 'v-recall' })],
        ['v-pic', w, makeVocabQuestion(w, { forceFmt: 'v-pic' })], ['v-cloze', w, makeVocabQuestion(w, { forceFmt: 'v-cloze' })], ['v-listen', w, makeVocabQuestion(w, { forceFmt: 'v-listen' })],
        ['a-read', ka, makeQuestion(ka, { forceFmt: 'a-read' })], ['k-read', kj, makeQuestion(kj, { forceFmt: 'k-read' })], ['g-choice', g, makeQuestion(g, { forceFmt: 'g-choice' })],
        ['g-zh', zh, makeQuestion(zh, { forceFmt: 'g-zh' })], ['l-dialog', l, null]];
      const btns = () => ['replay', 'speak-example'].filter((a) => document.querySelector('#view > .pr-actions [data-act="' + a + '"]'));
      for (const [k, it, q] of cases) { const e = await ask(it, q); said.length = 0; const before = btns(); ACTIONS.replay();
        out[k] = { fmt: e.q.fmt, before, said: said.slice() }; }
      const e = await ask(w, makeVocabQuestion(w, { forceFmt: 'v-reading' })); answerCurrent((e.q.answer + 1) % 4); await wait(30);
      out.answered = [...document.querySelectorAll('.fb-sheet > .pr-actions .btn')].map((x) => x.dataset.act);
      // a new word's, a new kana's and 常錯's 再看一次 card read their word with 發音 whatever question comes after them (e.q: a kana's is
      // 怎麼讀, 再看一次's 中翻日 here) — the review's catch: they toasted
      const card = async (it, q, relearn) => { const t = todayStr(); if (relearn) state.srs[it.key] = { b: 1, s: 1, d: 5, due: t, n: 6, ok: 2, ng: 4, st: 0, last: addDays(t, -1), lapse: 4, intro: addDays(t, -30), leech: true, rl: 0, f: {} };
        startSession('items', { items: [it, it] }); route(); const x = currentEntry(); if (q) x.q = q; x.preview = true; x.previewDone = false; x.autoPlayedPreview = true; renderPractice(); await wait(30);
        said.length = 0; const btn = document.querySelector('#view [data-act="replay"]'); if (btn) btn.click(); delete state.srs[it.key]; return [x.q.fmt, Boolean(btn), said.slice()]; };
      out.previews = { word: await card(w), kana: await card(ka, makeQuestion(ka, { forceFmt: 'a-read' })), relearn: await card(w, makeVocabQuestion(w, { forceFmt: 'v-recall' }), true) };
      done(); return JSON.stringify(out); })()"""
    r = json.loads(page(b, 390, 664, js))
    assert all(x['fmt'] == k for k, x in r.items() if k not in ('answered', 'l-dialog', 'previews')), r
    assert r['v-meaning']['before'] == ['replay', 'speak-example'] and r['v-meaning']['said'] == ['学校'], r['v-meaning']   # the word the card shows
    for k in ('v-reading', 'v-recall', 'v-pic', 'v-cloze', 'a-read', 'k-read', 'g-choice'):
        assert r[k]['before'] == [] and r[k]['said'] == [], (k, r[k])   # nothing to tap, and R reads nothing
    assert r['v-listen']['before'] == ['speak-example'] and r['v-listen']['said'] == ['学校'], r['v-listen']   # R and 再聽一次 play the word heard
    assert r['g-zh']['before'] == ['replay'] and len(r['g-zh']['said']) == 1 and r['g-zh']['said'][0], r['g-zh']   # the sentence on the card
    assert r['l-dialog']['before'] == [] and r['l-dialog']['said'] == ['[script]'], r['l-dialog']
    assert r['answered'][:3] == ['replay', 'speak-example', 'slip'], r['answered']   # answered: all of them, pinned over 下一題
    p = r['previews']
    assert p['word'][1:] == [True, ['学校']] and p['kana'] == ['a-read', True, ['え']] and p['relearn'] == ['v-recall', True, ['学校']], p

# 2. in a phone's result panel the tool row stays over 下一題, out of the part that scrolls: 手滑，不算 in sight and tapped where it shows after
#    a miss of a word, a listening question and a grammar one, on an SE, a 390 and a 430 phone (it sat 51–280 px under the panel's fold)
def test_the_result_panels_tool_row_stays_over_next(b):
    js = "(async () => { " + KIT + """ const out = {}, w = word('学校'), g = REG.grammar.find((x) => x.u === 'm3' && x.lv === 'N5' && (x.t || 'choice') === 'choice' && x.why), l = REG.listen.find((x) => x.lv === 'N5' && x.t === 'dialog');
      for (const [k, it, q] of [['word', w, makeVocabQuestion(w, { forceFmt: 'v-meaning' })], ['listen', l, null], ['grammar', g, makeQuestion(g, { forceFmt: 'g-choice' })]]) {
        const e = await ask(it, q); answerCurrent((e.q.answer + 1) % e.q.options.length); await wait(60);
        const slip = document.querySelector('.fb-sheet > .pr-actions [data-act="slip"]'), next = document.getElementById('btnNext'), body = document.querySelector('.fb-sheet-body');
        const r = slip && box(slip), c = r && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        out[k] = { slip: Boolean(slip), above: r ? r.bottom <= box(next).top + 0.5 && r.top >= box(document.querySelector('.fb-sheet')).top : false, hit: Boolean(c && c.closest('[data-act="slip"]')), inBody: Boolean(body.querySelector('.pr-actions')) }; }
      done(); return JSON.stringify(out); })()"""
    for w, h in ((375, 553), (390, 664), (430, 740)):
        r = json.loads(page(b, w, h, js, reduce=True))
        assert all(x == {'slip': True, 'above': True, 'hit': True, 'inBody': False} for x in r.values()), (w, h, r)

# 3. answered on a wide screen nothing over the options moves either: a word asked by its reading shows its kanji in the result under them (it
#    pushed them 101 px down), a filled blank that takes another line gives way in the stem (54 px), 我不會 filling 排序's line keeps the line's
#    height (44 px); and the tool row is in the result's head line, not after the card
def test_wide_screens_keep_the_options_put(b):
    js = "(async () => { " + KIT + """ const out = {}, w = word('学校');
      const tops = () => [...document.querySelectorAll('.q-card .opt, .q-card :is(.order-tile, .spell-tile)')].map((el) => Math.round(box(el).top * 2) / 2);
      const gs = ['g:gx_m15_19', 'g:m27-16'].map((k) => REG.byKey.get(k)), o = REG.byKey.get('g:m9-22');
      const cases = [['word', w, makeVocabQuestion(w, { forceFmt: 'v-meaning' })]].concat(gs.map((g, i) => ['blank' + i, g, makeQuestion(g, { forceFmt: 'g-choice' })]), [['order', o, makeQuestion(o, { forceFmt: 'g-order' })]]);
      const stemH = () => { const st = document.querySelector('.q-card > .q-stem'); return st ? box(st).height : 0; };   // 排序 has none: its sentence is its line
      for (const [k, it, q] of cases) { const e = await ask(it, q); const t0 = tops(), h0 = stemH();
        if (e.q.custom) document.querySelector('.q-card [data-act="custom-giveup"]').click(); else answerCurrent((e.q.answer + 1) % e.q.options.length); await wait(60);
        out[k] = { fmt: e.q.fmt, moved: tops().map((t, i) => t - t0[i]).filter((d) => Math.abs(d) > 0.5), n: t0.length, stem: Math.round(stemH() - h0),
          held: Boolean(document.querySelector('.q-card > .q-stem.pq-held')), reveal: Boolean(document.querySelector('.q-card .feedback > .q-stem.word')), tools: [...document.querySelectorAll('.q-card .feedback > .pq-htools .btn')].map((x) => x.dataset.act), after: Boolean(document.querySelector('#view > .pr-actions')) }; }
      done(); return JSON.stringify(out); })()"""
    for w, h in ((768, 1024), (1280, 800)):
        r = json.loads(page(b, w, h, js, touch=w <= 1024, reduce=True))
        assert all(x['moved'] == [] and x['n'] >= 4 and x['stem'] == 0 for x in r.values()), (w, h, r)
        assert r['word']['fmt'] == 'v-meaning' and r['word']['reveal'] and r['order']['fmt'] == 'g-order', (w, h, r)
        assert r['blank0']['held'] or r['blank1']['held'], (w, h, r)   # a filled blank did take another line here, and the stem held
        assert all(x['tools'][:2] == ['replay', 'slip'] or x['tools'][:3] == ['replay', 'speak-example', 'slip'] for x in r.values()), (w, h, r)
        assert not any(x['after'] for x in r.values()), (w, h, r)   # no tool row of its own after the card once answered

# 4–8. one accent: 確定 under the pieces the amber of 下一題, 48 px tall at the row's right on a phone; 再聽一次 and a blank's hint in the warm ink
#      (by day and by night), 排序's 我不會 worded as the others; the summary's 再練一組 the same amber, its card the practice card's paper. The
#      wide type a step up (the instruction 16, the label 13)
def test_one_accent_and_the_amber_main_buttons(b):
    js = "(async () => { " + KIT + """ const out = {}, o = REG.grammar.find((x) => x.lv === 'N5' && (makeQuestion(x, { forceFmt: 'g-order' }) || {}).fmt === 'g-order'),
        zh = REG.grammar.find((x) => x.zt && x.lv === 'N5'), l = REG.listen.find((x) => x.lv === 'N5' && x.t === 'dialog'), g = REG.grammar.find((x) => x.u === 'm3' && x.lv === 'N5' && (x.t || 'choice') === 'choice' && x.why);
      const cs = (sel, p = 'color') => { const el = document.querySelector(sel); return el ? getComputedStyle(el)[p] : null; };
      for (const th of ['night', 'day']) { theme(th); const t = out[th] = {};
        await ask(zh, makeQuestion(zh, { forceFmt: 'g-zh' })); t.off = [document.querySelector('.tile-ok').disabled, cs('.tile-ok', 'opacity')];   // not yet: a quiet chip, whole (no dimmed amber)
        for (let i = 0; i < 8 && document.querySelector('.tile-ok').disabled; i++) { const tile = document.querySelector('.q-card .order-tiles [data-act]:not(:disabled)'); if (!tile) break; tile.click(); }
        t.ok = [cs('.tile-ok', 'backgroundColor'), Math.round(box(document.querySelector('.tile-ok')).height), document.querySelector('.tile-ok').textContent.trim(), document.querySelector('.tile-ok').disabled];
        t.okRight = Math.round(box(document.querySelector('.q-card')).right - box(document.querySelector('.tile-ok')).right);
        await ask(o, makeQuestion(o, { forceFmt: 'g-order' })); t.giveUp = document.querySelector('[data-act="custom-giveup"]').textContent.trim();
        await ask(l); t.play = cs('.speak-big');
        await ask(g, makeQuestion(g, { forceFmt: 'g-choice' })); t.blank = cs('.q-stem .blank'); t.instr = cs('.q-card > .q-instr', 'fontSize'); t.label = cs('.q-card > .q-label', 'fontSize');
        const e = await ask(word('学校'), makeVocabQuestion(word('学校'), { forceFmt: 'v-meaning' })); answerCurrent(e.q.answer); t.next = cs('#btnNext', 'backgroundColor');
        SESSION.idx = SESSION.entries.length; renderPractice(); t.again = cs('.pq-sum [data-act="again"]', 'backgroundColor'); t.sum = cs('.pq-sum', 'backgroundColor'); }
      done(); return JSON.stringify(out); })()"""
    amber = 'rgb(240, 166, 96)'
    for w, h in (PHONE, WIDE):
        r = json.loads(page(b, w, h, js, reduce=True))
        for th, ink, paper in (('night', 'rgb(242, 178, 122)', 'rgb(46, 49, 85)'), ('day', 'rgb(160, 73, 27)', 'rgb(255, 253, 247)')):
            x = r[th]
            assert x['ok'][0] == amber and not x['ok'][3] and x['next'] == amber and x['again'] == amber and x['ok'][2] == '確定', (w, h, th, x)
            assert x['off'] == [True, '1'], (w, h, th, x)
            assert x['ok'][1] >= (48 if w <= 600 else 42) and x['okRight'] <= 24, (w, h, th, x)   # big, at the row's right
            assert x['play'] == ink and x['blank'] == ink and x['sum'] == paper, (w, h, th, x)
            assert x['giveUp'] == '我不會，看答案', (w, h, th, x)
            assert x['instr'] == '16px' and x['label'] == '13px', (w, h, th, x)   # a phone's sizes, and a wide screen's since 2026-11-30

# 6. a tall wide screen (an iPad upright) starts the card lower, the same for every card of the set and before and after the answer
def test_a_tall_wide_screen_starts_the_card_lower(b):
    js = "(async () => { " + KIT + """ const out = {}, w = word('学校');
      const top = () => Math.round(box(document.querySelector('#view > .q-card')).top);
      let e = await ask(w, makeVocabQuestion(w, { forceFmt: 'v-meaning' })); out.q = top(); answerCurrent(e.q.answer); await wait(30); out.a = top();
      e = await ask(w); e.preview = true; e.previewDone = false; e.autoPlayedPreview = true; renderPractice(); await wait(30); out.p = top(); out.bar = Math.round(box(document.querySelector('.pr-top')).top);
      done(); return JSON.stringify(out); })()"""
    tall = json.loads(page(b, 768, 1024, js, touch=True, reduce=True))
    short = json.loads(page(b, 1280, 800, js, reduce=True))
    assert tall['q'] == tall['a'] == tall['p'] and short['q'] == short['a'] == short['p'], (tall, short)
    assert tall['q'] - short['q'] >= 60 and tall['bar'] == short['bar'], (tall, short)   # lower by min(10vh, (h − 860) / 2) = 82 px; the bar where it was

# 9–11. the answer sounds rendered offline: a right answer about 8 dB under a voice clip's −14 (its loudest 50 ms; it was −28), a miss softer,
#       a 連對 10 and the fanfare 2 dB or more over a right answer (they were under it), a 言靈's 叮 and a tile's tick where a phone plays them,
#       nothing clipping
def test_the_answer_sounds_are_louder_and_the_rewards_loudest(b):
    js = """(async () => { const out = {};
      const stat = (buf) => { const d = buf.getChannelData(0), win = Math.round(buf.sampleRate * 0.05); let pk = 0, mx = 0;
        for (let i = 0; i < d.length; i++) pk = Math.max(pk, Math.abs(d[i]));
        for (let i = 0; i + win < d.length; i += win) { let s = 0; for (let j = i; j < i + win; j++) s += d[j] * d[j]; mx = Math.max(mx, Math.sqrt(s / win)); }
        const db = (x) => Math.round(20 * Math.log10(x) * 10) / 10; return [db(mx), db(pk)]; };
      for (const k of ['ok', 'up', 'bad', 'streak', 'fanfare', 'coin', 'tap', 'pair', 'miss']) { const oc = new OfflineAudioContext(1, 48000 * 2, 48000); SFX.mute = false; sfxCtx = oc; playSfx(k, 0); out[k] = stat(await oc.startRendering()); }
      sfxCtx = null; return JSON.stringify(out); })()"""
    r = json.loads(page(b, 390, 664, js))
    ok = r['ok'][0]
    assert -24 <= ok <= -18 and r['up'][0] >= ok - 1.5, r
    assert ok - 8 <= r['bad'][0] < ok and r['miss'][0] < r['bad'][0], r
    assert r['streak'][0] >= ok + 2 and r['fanfare'][0] >= ok + 2, r
    assert r['coin'][0] >= -30 and r['pair'][0] >= -30 and r['tap'][0] >= -38, r
    assert all(pk <= -3 for _, pk in r.values()), r

# the bar's three ideas (2026-11-30, the user: 「恩你說的三個都做」) — four words asked as reviews (no encores), by their meaning; HEX: a
# custom property's colour as [r, g, b, 1]
REVIEWS = """ const t = todayStr(), ws = ['学校', '手紙', '毎晩', '先生'].map(word);
      ws.forEach((v) => { state.srs[v.key] = { b: 2, s: 5, d: 5, due: t, n: 3, ok: 3, ng: 0, st: 2, last: addDays(t, -5), intro: addDays(t, -20), f: {} }; }); saveState();
      const at = async () => { const e = currentEntry(); e.preview = false; e.autoPlayed = true; e.q = makeVocabQuestion(e.item, { forceFmt: 'v-meaning' }); renderPractice(); await wait(30); return e; };
      const HEX = (s) => { s = String(s).trim(); return [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)).concat(1); };"""

# a miss that brings its 再練一次 grows the total: the bar holds where it was (it slid back 2–3% before), the count says +1 over its right end
# (in the screen, rising and fading: pqPlus), a draw again within its 1.8 s keeps it (picked up where it was: a negative delay), 手滑，不算
# takes it away with the 再練一次, the next question has none and the bar goes on; a right answer says nothing
def test_a_miss_holds_the_bar_and_the_count_says_plus_one(b):
    js = "(async () => { " + KIT + REVIEWS + """ startSession('items', { items: ws }); route();
      const fill = () => parseFloat(document.querySelector('.pr-top > .bar > span').style.width), cnt = () => document.querySelector('.pr-top > .pr-count').firstChild.textContent.trim();
      const plus = () => { const p = document.querySelector('.pr-top > .pr-count > .pq-plus'), c = document.querySelector('.pr-top > .pr-count'); if (!p) return null; const anim = getComputedStyle(p).animationName; p.style.animationPlayState = 'paused'; p.getAnimations().forEach((a) => { a.currentTime = 1000; }); const P = box(p), C = box(c); p.getAnimations().forEach((a) => a.play()); p.style.animationPlayState = '';
        return { text: p.textContent, anim, delay: parseFloat(p.style.animationDelay || '0'), inside: P.left >= 0 && P.right <= innerWidth && P.top >= 0, over: P.bottom <= C.top + 1.5 && Math.abs(P.right - C.right) <= 0.5 }; };
      let e = await at(); answerCurrent(e.q.answer); await wait(30); const right = plus(); nextQuestion();
      e = await at(); const before = { bar: fill(), count: cnt() };
      answerCurrent((e.q.answer + 1) % 4); await wait(30); const after = { bar: fill(), count: cnt(), plus: plus() };
      await wait(200); renderPractice(); const again = plus();
      ACTIONS.slip(); await wait(30); const slip = { bar: fill(), count: cnt(), plus: plus() };   // 手滑，不算: the 再練一次 taken back, and its +1
      nextQuestion(); await at(); const next = { bar: fill(), plus: plus() }; done();
      return JSON.stringify({ right, before, after, again, slip, next }); })()"""
    for w, h in ((360, 640), PHONE, WIDE):
        r = json.loads(page(b, w, h, js))
        assert r['right'] is None, (w, h, r)   # a right answer: no +1
        assert r['before'] == {'bar': 25, 'count': '2 / 4'} and r['after']['count'] == '2 / 5' and r['after']['bar'] == 25, (w, h, r)   # held (1 / 5 = 20% before)
        assert r['after']['plus'] == {'text': '+1', 'anim': 'pqPlus', 'delay': 0, 'inside': True, 'over': True}, (w, h, r['after'])
        assert r['again'] and r['again']['text'] == '+1' and r['again']['delay'] < -150, (w, h, r['again'])   # drawn again: kept, its fade picked up
        assert r['slip'] == {'bar': 25, 'count': '2 / 4', 'plus': None}, (w, h, r['slip'])
        assert r['next'] == {'bar': 50, 'plus': None}, (w, h, r['next'])

# the bead a bud under 34%, half open under 67%, in bloom from there, a pop on the draw it turns (pq-turn) only; 連對 N from three on, ahead of
# the bead on the track up to 64% (連對 12 still whole on it at 360) and behind it in the fill from 65%, on the bar's own line (the row's height
# never changes), 4.5:1 or more by day and night; on the answer that makes it a pop (pq-pop, not on a draw again), on 連對 10 the bead's glow
# and the tag's (pq-glow, pq-big); a miss takes it away
def test_the_bead_blooms_over_the_set_and_the_run_rides_beside_it(b):
    js = "(async () => { " + KIT + REVIEWS + """ const out = {};
      for (const th of ['night', 'day']) { theme(th); await ask(ws[0], makeVocabQuestion(ws[0], { forceFmt: 'v-meaning' })); const sc = sessionCount;
        const draw = (pct, combo) => { window.sessionCount = () => ({ before: pct, n: pct + 1, total: 100 }); SESSION.combo = combo; renderPractice();
          const bar = document.querySelector('.pr-top > .bar'), bead = bar.querySelector('.pq-bead'), tag = bar.querySelector('.pq-combo'), B = box(bar), D = box(bead), T = tag && box(tag);
          const side = !T ? null : T.left >= D.right + 4 && T.right <= B.right ? 'ahead' : T.right <= D.left - 4 && T.left >= B.left ? 'behind' : 'over';
          const ink = tag && rgba(getComputedStyle(tag).color), top = getComputedStyle(document.querySelector('.pq-top'));
          const contrast = !tag ? null : side === 'ahead' ? read(tag) : Math.min(ratio(ink, HEX(top.getPropertyValue('--pq-fill-a'))), ratio(ink, HEX(top.getPropertyValue('--pq-fill-b'))));
          return [bead.className.replace('pq-bead ', ''), tag ? tag.textContent : null, side, !T || (Math.abs(T.top - B.top) < 0.5 && Math.abs(T.height - 16) < 0.5), box(document.querySelector('.pr-top')).height, contrast]; };
        SESSION.barPct = null; delete SESSION.beadStage;
        out[th] = { steps: [draw(10, 0), draw(10, 2), draw(40, 3), draw(40, 3), draw(64, 12), draw(66, 12), draw(90, 12)] }; window.sessionCount = sc;
        let e = await ask(ws[0], makeVocabQuestion(ws[0], { forceFmt: 'v-meaning' })); SESSION.combo = 2; answerCurrent(e.q.answer); await wait(30);
        const tagOf = () => { const x = document.querySelector('.pr-top .pq-combo'); return x ? [x.textContent, x.className] : null; };
        out[th].three = tagOf(); renderPractice(); out[th].calm = tagOf();
        e = await ask(ws[1], makeVocabQuestion(ws[1], { forceFmt: 'v-meaning' })); SESSION.combo = 9; answerCurrent(e.q.answer); await wait(30);
        out[th].ten = [tagOf(), document.querySelector('.pr-top .pq-bead').className];
        e = await ask(ws[2], makeVocabQuestion(ws[2], { forceFmt: 'v-meaning' })); SESSION.combo = 5; answerCurrent((e.q.answer + 1) % 4); await wait(30); out[th].miss = tagOf(); done(); }
      return JSON.stringify(out); })()"""
    for w, h in ((360, 640), WIDE):
        r = json.loads(page(b, w, h, js))
        for th in ('night', 'day'):
            x = r[th]; s = x['steps']
            assert [p[:3] for p in s] == [['pq-bud', None, None], ['pq-bud', None, None], ['pq-half pq-turn', '連對 3', 'ahead'], ['pq-half', '連對 3', 'ahead'],
                ['pq-half', '連對 12', 'ahead'], ['pq-half', '連對 12', 'behind'], ['pq-full pq-turn', '連對 12', 'behind']], (w, h, th, s)
            assert all(p[3] for p in s) and len({p[4] for p in s}) == 1, (w, h, th, s)   # on the bar's line; the row as tall with it or without
            assert all(p[5] >= 4.5 for p in s if p[5] is not None), (w, h, th, s)
            assert x['three'] == ['連對 3', 'pq-combo pq-pop'] and x['calm'] == ['連對 3', 'pq-combo'], (w, h, th, x)
            assert x['ten'][0] == ['連對 10', 'pq-combo pq-pop pq-big'] and 'pq-glow' in x['ten'][1], (w, h, th, x['ten'])
            assert x['miss'] is None, (w, h, th, x)

# a set played to its end: the bar's bloom flies from the last card's bead into the day's ring as the summary opens (a fixed .pq-fly, moving),
# gone in about a second and the ring bumped (pq-ring-pop); none with motion reduced, none for a set left with ✕, none from a bar out of sight
def test_a_finished_set_flies_its_bloom_into_the_days_ring(b):
    js = "(async () => { " + KIT + REVIEWS + """ startSession('items', { items: ws.slice(0, 2) }); route();
      for (let i = 0; i < 2; i++) { const e = await at(); answerCurrent(e.q.answer); await wait(30); nextQuestion(); }
      await wait(50); const fly = document.querySelector('body > .pq-fly'), flying = { sum: Boolean(document.querySelector('#view .pq-sum')), fly: Boolean(fly), pos: fly ? getComputedStyle(fly).position : null, moving: fly ? fly.getAnimations().length : 0 };
      await wait(1200); const landed = { gone: !document.querySelector('.pq-fly'), pop: document.querySelector('.pq-sum .ring').classList.contains('pq-ring-pop') }; done();
      window.confirm = () => true; startSession('items', { items: ws }); route(); const e = await at(); answerCurrent(e.q.answer); await wait(30); exitPractice();
      await wait(50); const quit = { sum: Boolean(document.querySelector('#view .pq-sum')), fly: Boolean(document.querySelector('.pq-fly')) }; done();
      // the bar out of sight as the set ends (a wide screen scrolled down under a long result): no flight from off the screen
      startSession('items', { items: ws.slice(0, 1) }); route(); const e1 = await at(); answerCurrent(e1.q.answer); await wait(30);
      document.querySelector('#view > .pr-top').style.transform = 'translateY(-600px)'; nextQuestion(); await wait(50);
      const away = { sum: Boolean(document.querySelector('#view .pq-sum')), fly: Boolean(document.querySelector('.pq-fly')) }; done();
      return JSON.stringify({ flying, landed, quit, away }); })()"""
    for w, h in (PHONE, WIDE):
        r = json.loads(page(b, w, h, js))
        assert r['flying'] == {'sum': True, 'fly': True, 'pos': 'fixed', 'moving': 1} and r['landed'] == {'gone': True, 'pop': True}, (w, h, r)
        assert r['quit'] == {'sum': True, 'fly': False} and r['away'] == {'sum': True, 'fly': False}, (w, h, r['quit'], r['away'])
        still = json.loads(page(b, w, h, js, reduce=True))
        assert still['flying']['sum'] and not still['flying']['fly'] and not still['landed']['pop'], (w, h, still)

# 2026-11-30 (the user took four of the summary's ideas: 「1-4就好了，都照你的建議來」, then asked for more life in it: 「彩帶紙片我不太喜歡」,
# the harvest's words coming in one by one, 正確率 and 作答時長 counting up as Duolingo's do):
# 1. a teacher's stamp by the title of a set played to its end — はなまる for 全對 (5 or more, no miss), よくできました from 80%, がんばりました
#    under it, none on a set left with ✕; hidden at first, thumped down at 0.3 s with the stamp's sound and a jolt of the card; its red ink 4.5:1
#    and more on the card by day and by night; clear of the line under the title and of the ring
# 2. the harvest straight under the title, said in words (「6 個字升到熟悉」) whose number counts up as its chips come in one by one; 已熟練's
#    chips in gold (4.5:1); a 叮 a step up for each chip that rose, after the stamp and after the fanfare of a 全對
# 3. the numbers as four cards on one line (on a 360 phone too) — 正確率, 作答時間 (m:ss), 最長連對, 新學 — hidden, then popping in and counting
#    up from 0 to a run of ticks after the harvest; 100% shines gold; a miss its 再練一次 got right marked 這次記住了, one left with ✕ before it
#    came back not
# 4. the ring says what the set added (+N%), none when it added nothing
# 5. a 全對 lets fall 桜 petals (26) and gold glints (7), not paper bits, in a fixed layer that goes when they are down
# Played once: a redraw shows everything in place with no sound; motion reduced: in place at once, no sound
SUMSETS = REVIEWS + """ const more = ['電車', '学生'].map(word); more.forEach((v) => { state.srs[v.key] = { b: 2, s: 5, d: 5, due: t, n: 3, ok: 3, ng: 0, st: 2, last: addDays(t, -5), intro: addDays(t, -20), f: {} }; }); saveState();
      const six = ws.concat(more), sfx = []; let t0 = 0; playSfx = (k, step) => { sfx.push([k, step == null ? null : step, Math.round(performance.now() - t0)]); return 0; };
      const run = async (items, miss) => { items.forEach((v) => { state.srs[v.key] = { b: 2, s: 5, d: 5, due: t, n: 3, ok: 3, ng: 0, st: 2, last: addDays(t, -5), intro: addDays(t, -20), f: {} }; }); state.mistakes = []; saveState();   // each set from the same start
        startSession('items', { items }); route();
        for (let k = 0; k < 40 && !document.querySelector('#view .pq-sum'); k++) { const e = await at(); answerCurrent(miss.includes(k) ? (e.q.answer + 1) % e.q.options.length : e.q.answer); await wait(20);
          if (SESSION.idx === SESSION.entries.length - 1) { sfx.length = 0; t0 = performance.now(); } nextQuestion(); await wait(10); } };
      const since = () => performance.now() - t0, until = (ms) => wait(Math.max(0, ms - since()));
      const card = () => document.querySelector('#view .pq-sum'), stampOf = () => { const st = card().querySelector('.pq-stamp'); return st ? { kind: st.className.match(/pq-stamp-(\\w+)/)[1], wait: st.classList.contains('pq-wait'), label: st.getAttribute('aria-label') } : null; };
      const geo = () => { const st = card().querySelector('.pq-stamp'), sub = card().querySelector('.page-sub'), ring = card().querySelector('.ring'), R = box(st), G = box(ring), C = box(card());
        const cy = R.top + R.height / 2, half = st.offsetHeight / 2, rg = document.createRange(); rg.selectNodeContents(sub); const glyph = [...rg.getClientRects()][0];
        return { clearOfSub: cy + half <= glyph.top + 3, clearOfRing: R.left + R.width / 2 + st.offsetWidth / 2 <= G.left, inCard: R.left >= C.left && R.top >= C.top }; };
      const cards = () => { const cs = [...card().querySelectorAll('.pq-cards .pq-sc')], tops = new Set(cs.map((x) => Math.round(box(x).top)));
        return { labels: cs.map((x) => x.querySelector('.pq-sc-l').textContent.trim()), values: cs.map((x) => x.querySelector('.pq-sc-v').textContent.trim()), held: cs.filter((x) => x.classList.contains('pq-hold')).length,
          oneLine: tops.size === 1, fit: cs.every((x) => [...x.children].every((c) => c.scrollWidth <= c.clientWidth + 1)) && cs.every((x) => box(x).right <= box(card()).right) }; };
      const head = () => { const b = card().querySelector('.pq-harvest-big'); return b ? { text: b.textContent, held: b.querySelectorAll('.pq-hp.pq-hold').length, n: Number((b.querySelector('.pq-hn') || {}).textContent) } : null; };
      const ringUp = () => { const u = card().querySelector('.pq-ring-up'), want = ringPct(dayProgress()) - SESSION.ringFrom; return { text: u ? u.textContent : null, want: want > 0 ? '+' + want + '%' : null }; };
      const redo = () => [...card().parentElement.querySelectorAll('.pq-sum .list .list-item')].map((x) => Boolean(x.querySelector('.pq-redo')));"""

def test_the_summary_stamps_the_set_says_its_harvest_and_counts_up_its_cards(b):
    js = "(async () => { " + KIT + SUMSETS + """ const out = {};
      theme('night'); await run(six, []);
      out.allRight = { at0: stampOf(), title: card().querySelector('.page-title').textContent, cards0: cards(), head0: head() };
      await until(1000); out.allRight.petals = { i: document.querySelectorAll('.pq-petals > i').length, b: document.querySelectorAll('.pq-petals > b').length, fixed: document.querySelector('.pq-petals') ? getComputedStyle(document.querySelector('.pq-petals')).position : null };
      await until(1420); out.allRight.head1 = head(); out.allRight.cards1 = cards();
      await until(3300); const st = card().querySelector('.pq-stamp');
      Object.assign(out.allRight, { at1: stampOf(), thud: st.classList.contains('pq-thud'), opacity: getComputedStyle(st).opacity, geo: geo(), second: card().children[1].className, head2: head(),
        cards2: cards(), shine: card().querySelector('.pq-sc-acc').classList.contains('pq-sc-shine'), ring: ringUp(), sfx: sfx.slice(), jolted: card().classList.contains('pq-jolt') });
      await until(5900); out.allRight.petalsGone = !document.querySelector('.pq-petals');
      const ink = {}; for (const th of ['night', 'day']) { theme(th); SESSION.entries.find((e) => e.lvUp).lvUp = '已熟練'; sfx.length = 0; renderPractice(); await wait(50);
        const c = card(), s2 = c.querySelector('.pq-stamp'), bg = bgOf(c), inkC = rgba(getComputedStyle(s2).color);
        const sc = [...c.querySelectorAll('.pq-sc')].flatMap((x) => [read(x.querySelector('.pq-sc-l')), read(x.querySelector('.pq-sc-v'))]);
        ink[th] = { stamp: ratio(over(inkC, bg), bg), gold: read(c.querySelector('.harvest .chip.pq-gold')), big: read(c.querySelector('.pq-harvest-big')), up: c.querySelector('.pq-ring-up') ? read(c.querySelector('.pq-ring-up')) : 99,
          title: read(c.querySelector('.page-title')), cards: Math.min(...sc), redraw: stampOf(), held: c.querySelectorAll('.pq-hold').length, values: cards().values, sfx: sfx.length }; }
      out.ink = ink; done(); theme('night');
      await run(six, [1]); await until(2900); out.one = { stamp: stampOf(), sfx: sfx.slice(), redo: redo(), values: cards().values }; done();
      await run(six, [0, 1, 2]); await until(2900); out.three = { stamp: stampOf(), redo: redo(), cards: cards() }; done();
      window.confirm = () => true; startSession('items', { items: six }); route(); { const e = await at(); answerCurrent((e.q.answer + 1) % e.q.options.length); await wait(20); }
      sfx.length = 0; t0 = performance.now(); exitPractice(); await until(1800); out.quit = { stamp: stampOf(), redo: redo(), sfx: [...new Set(sfx.map((x) => x[0]))], values: cards().values }; done();
      return JSON.stringify(out); })()"""
    for w, h in (PHONE, (360, 640), WIDE):
        r = json.loads(page(b, w, h, js))
        a = r['allRight']
        assert a['title'] == '全對！' and a['at0'] == {'kind': 'maru', 'wait': True, 'label': 'はなまる'}, (w, h, a)
        assert a['cards0']['held'] == 4 and a['cards0']['values'] == ['0%', '0:00', '0', '0'] and a['head0'] == {'text': '0 個字升到熟悉', 'held': 1, 'n': 0}, (w, h, a['cards0'], a['head0'])
        assert a['petals'] == {'i': 26, 'b': 7, 'fixed': 'fixed'} and a['petalsGone'], (w, h, a['petals'], a['petalsGone'])
        assert a['head1']['held'] == 0 and 1 <= a['head1']['n'] <= 5 and a['cards1']['held'] == 4, (w, h, a['head1'], a['cards1'])   # counting up with its chips; the cards still to come
        assert a['at1'] == {'kind': 'maru', 'wait': False, 'label': 'はなまる'} and a['thud'] and float(a['opacity']) == 1 and a['jolted'], (w, h, a)
        assert a['geo'] == {'clearOfSub': True, 'clearOfRing': True, 'inCard': True}, (w, h, a['geo'])
        assert 'harvest' in a['second'] and a['head2'] == {'text': '6 個字升到熟悉', 'held': 0, 'n': 6}, (w, h, a['second'], a['head2'])
        c2 = a['cards2']
        assert c2['labels'] == ['正確率', '作答時間', '最長連對', '新學'] and c2['held'] == 0 and c2['oneLine'] and c2['fit'], (w, h, c2)
        assert c2['values'][0] == '100%' and re.fullmatch(r'\d+:\d\d', c2['values'][1]) and c2['values'][2:] == ['6', '0'] and a['shine'], (w, h, c2, a['shine'])
        assert a['ring']['text'] == a['ring']['want'], (w, h, a['ring'])
        kinds = [x[0] for x in a['sfx']]
        assert kinds[:8] == ['stamp', 'fanfare'] + ['pair'] * 6 and set(kinds[8:]) == {'tap'} and len(kinds) >= 13 and [x[1] for x in a['sfx'][2:8]] == [0, 1, 2, 3, 4, 5], (w, h, a['sfx'])
        at = {k: [x[2] for x in a['sfx'] if x[0] == k] for k in ('stamp', 'fanfare', 'pair', 'tap')}
        assert 250 <= at['stamp'][0] <= 500 and at['fanfare'][0] - at['stamp'][0] >= 330 and at['pair'][0] - at['fanfare'][0] >= 600 and at['tap'][0] - at['pair'][-1] >= 150, (w, h, a['sfx'])   # the fanfare lasts 0.75 s
        assert all(y - x >= 50 for x, y in zip(at['pair'], at['pair'][1:])) and all(y - x >= 60 for x, y in zip(at['tap'], at['tap'][1:])), (w, h, a['sfx'])
        for th, k in r['ink'].items():
            assert k['redraw'] == {'kind': 'maru', 'wait': False, 'label': 'はなまる'} and k['sfx'] == 0 and k['held'] == 0 and k['values'][0] == '100%', (w, h, th, k)
            assert min(k['stamp'], k['gold'], k['big'], k['up'], k['title'], k['cards']) >= 4.5, (w, h, th, k)
        assert r['one']['stamp']['kind'] == 'yoku' and r['one']['stamp']['label'] == 'よくできました' and r['one']['values'][0] == '86%', (w, h, r['one'])
        one = [x[0] for x in r['one']['sfx']]
        assert one[:2] == ['stamp', 'pair'] and 'fanfare' not in one and one[-1] == 'tap' and r['one']['redo'] == [True], (w, h, r['one'])
        assert r['three']['stamp']['kind'] == 'gan' and r['three']['stamp']['label'] == 'がんばりました' and r['three']['redo'] == [True, True, True], (w, h, r['three'])
        assert r['three']['cards']['oneLine'] and r['three']['cards']['fit'] and r['three']['cards']['values'][0] == '67%', (w, h, r['three'])
        assert r['quit']['stamp'] is None and r['quit']['redo'] == [False] and 'stamp' not in r['quit']['sfx'] and r['quit']['values'][0] == '0%', (w, h, r['quit'])
    still = json.loads(page(b, *PHONE, js, reduce=True))
    a = still['allRight']
    assert a['at0'] == {'kind': 'maru', 'wait': False, 'label': 'はなまる'} and a['sfx'] == [] and a['cards0']['held'] == 0 and a['cards0']['values'][0] == '100%', a
    assert a['head0'] == {'text': '6 個字升到熟悉', 'held': 0, 'n': 6} and a['petals']['i'] == 0, a

# The release review (2026-12-01):
# 1. a summary left while it still plays (回到首頁 at 0.45 s, with a 全對's fanfare, chips and cards to come) says nothing more over the next
#    page: no fanfare, no petals from that page's title, no counting ticks (#view stays for every page: the summary's own card is asked)
# 2. 這次記住了 only on a miss its own 再練一次 got right with no miss of the item after it: a later miss of the word in another format (a
#    換個方式再考) or of the same question takes it off every line of the word, the later miss's own line too; a later right answer leaves it
def test_a_summary_left_goes_quiet_and_remembered_is_said_only_when_it_held(b):
    js = "(async () => { " + KIT + SUMSETS + """ const out = {};
      await run(six, []); await until(450);
      const left = Math.round(since()); document.querySelector('#view .pq-top [data-act="close-summary"]').click(); await wait(30);
      out.home = !document.querySelector('#view .pq-sum'); await until(1100); out.petals = document.querySelectorAll('.pq-petals > i').length;
      await until(3600); out.after = sfx.filter((x) => x[2] >= left); out.before = sfx.filter((x) => x[2] < left).map((x) => x[0]); done();
      const lines = async (later) => { await run(six, [1]); const r0 = SESSION.results.find((x) => !x.ok && !x.requeued), first = redo();
        if (later) { const q2 = later === 'same' ? r0.q : makeVocabQuestion(r0.q.item, { forceFmt: 'v-recall' });   // its own prompt (「信」的日文); v-reading's is v-meaning's
          SESSION.results.push({ key: q2.key, ok: later === 'right', q: q2, chosen: later === 'right' ? q2.answer : (q2.answer + 1) % q2.options.length }); renderPractice(); await wait(30); }
        const r = { first, now: redo() }; done(); return r; };
      out.alone = await lines(''); out.otherMiss = await lines('other'); out.sameMiss = await lines('same'); out.otherRight = await lines('right');
      return JSON.stringify(out); })()"""
    r = json.loads(page(b, *PHONE, js))
    assert r['home'] and r['before'] in (['stamp'], []) and r['after'] == [] and r['petals'] == 0, r   # (the stamp at 0.3 s: before it, or not at all)
    assert r['alone'] == {'first': [True], 'now': [True]}, r['alone']
    assert r['otherMiss'] == {'first': [True], 'now': [False, False]}, r['otherMiss']   # its own line and the later miss's
    assert r['sameMiss'] == {'first': [True], 'now': [False]}, r['sameMiss']   # the same question: the one line
    assert r['otherRight'] == {'first': [True], 'now': [True]}, r['otherRight']

TESTS = [f for n, f in sorted(globals().items()) if n.startswith('test_') and callable(f)]
if __name__ == "__main__":
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "tests", "e2e", "serve.py"), str(PORT), "--bind", "127.0.0.1"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    only = sys.argv[1:]
    failed = 0
    try:
        for t in TESTS:
            if only and t.__name__ not in only: continue
            err = None
            for attempt in (1, 2):   # a second try with a fresh browser absorbs load-related flakiness
                with Browser() as b:
                    try:
                        t(b); print("ok  ", t.__name__ + (" (retry)" if attempt == 2 else "")); err = None; break
                    except Exception as e:
                        err = e
            if err is not None:
                failed += 1; print("FAIL", t.__name__, "-", str(err)[:600])
    finally:
        srv.terminate()
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
