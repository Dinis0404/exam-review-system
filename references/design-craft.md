# Design craft — quantified rules

Read before building or restyling any page. These are numbers, not vibes: a
study page is an *Operate* surface (a tool used at 11pm before an exam), so
legibility and speed beat decoration everywhere. Two sources of discipline:
keep the interface 90–95% neutral and let content carry the colour; move only
where motion explains something.

## Tokens — write these once, use them everywhere

Never invent one-off values. If the bundled template already defines tokens,
reuse them verbatim; do not add a second scale.

- **Spacing** (margins, gaps, padding): `4 8 12 16 24 32 48 64 96 128` px. Nothing else.
- **Type scale** (px/line-height): body `16/26`; secondary `14/20` labels+meta only,
  never paragraphs; h3 `20/28`, h2 `28/38`, h1 `36/48`. Each level ≥1.3× the next.
  Nothing under 13px anywhere. Line length ≤ 62 characters (Chinese ≈ 31 全角).
  Headings: size and tighter tracking carry emphasis — avoid 700+ weights.
- **Radius**: one small (6px), one large (14px). No third value.
- **Motion**: feedback in ≤150ms, hover-out faster than hover-in (150/120ms), press 90ms;
  one ease `cubic-bezier(.2,.8,.2,1)`; no bounce, no overshoot ("no curve passes its mark").

## Contrast & colour

- Body text on its ground ≥ **7:1**; muted text ≥ **4.5:1** and only for labels,
  dates, meta — never for content a student must read. Placeholder ≥ 4.5:1.
- **Highlight by contrast, never by colour**: no coloured marker backgrounds or
  side-bars behind text that means "important". Importance = weight, size, position,
  or the ⚠️ pattern already in the templates.
- One accent colour per page (the templates ship one). The accent appears once per
  card/fragment — the thing being worked on — never a row of green dots.
- Dark mode is designed, not inverted: explicitly pick the dark ground/elevation
  tokens; dark-on-dark UI is a defect. Ship both tracks: default follows
  `prefers-color-scheme`, plus a manual toggle that writes `data-theme` and shares
  the same two token sets. Students study in dark rooms and bright buses.
- Themed browser surfaces ship with the design: `::selection`, focus rings,
  caret colour, scrollbar (thin, token-coloured), `font-variant-numeric: tabular-nums`
  for scores/timers. Cheapest "built, not assembled" signal there is.

## Cards (flip cards, question cards, memo cards)

- **The card is barely there**: one step off the page ground, 1px border at 8–14%
  ink, generous padding (24px), no shadow at rest. Hover = lift 2px, nothing else.
- **Two levels, never three**: page → card → content. Never card inside card
  inside panel; if you need a box inside a box, you needed a list or a divider.
- Card title one line; 8px gap; body ≤ 2 lines at 16/24 (expand on flip/details
  instead of shrinking font). Muted small text is for labels only.
- Emoji inside card **content** (memory anchors like 😎 on a rule) are teaching
  material — keep them. Emoji as the UI's icon system (navigation, buttons) is
  banned: use inline SVG or text labels.
- If a fade/gradient crops content, it's wrong: **a fade never crops the point.**

## Motion budget

The whole page moves in at most three places — an entrance, one authored moment
(the flip reveal, or a completion state), and the hover layer — **and nothing
else moves**. No scroll-triggered fade/rise/stagger; no tilt; nothing follows
the pointer; nothing autoplays.

- Animate `transform` and `opacity` only — never width/height/top/left/margin/padding.
- Exits faster than entrances. Feedback that confirms an action stays legible.
- **Reduced motion = fewer and gentler, never off**: under
  `prefers-reduced-motion: reduce`, drop entrances/flips/parallax but keep short
  opacity/colour feedback. A global `transition: none`/`0.01ms` kill that destroys
  "your answer was recorded" feedback is a defect.
- Every state must be complete without motion: content readable at rest, without
  script. **Motion only ever adds to a page that is already whole** — answers and
  explanations live in the HTML/JS data, not behind an animation gate.

## States — all five, every interactive element

`hover`, `disabled`, `loading` (instant for offline pages: pressed/success/failed
feedback on submit), `error` (wrong answer ≠ disabled input — keep it editable),
`empty`. For this product the two students actually hit:

- **Empty practice group / empty 錯題本**: write the concrete state, not 「暫無內容」:
  「錯題本還是空的——答錯一題它就會出現在這裡」. An empty state names what will
  appear here and what to do next.
- **All-answered**: show the score, what it means, and the next action
  (重練錯題 → 回速記卡 → 明天再測).

## Copy

- Buttons = verb + what the student gets, 1–5 words: 「開始背誦」「顯示答案」,
  not 「確定」. Controls name their action.
- Errors name the problem and the recovery: 「至少填一個答案再交卷」 not 「輸入錯誤」.
- Rhetorical devices have budgets: a contrast frame (「不是X,而是Y」) at most twice
  per page; virtue words (輕鬆/快速掌握/一學就會) zero — let the content prove it.
- Never fabricate exam facts to fill a gap: mark assumptions inline
  (e.g. `<!-- data-assumed: 範圍未指明年份,按上學期 -->`) or leave the slot empty.

## Refuse list (anti-slop, adapted to study pages)

Same-size icon+title+text card grids as the page skeleton · nested cards ·
gradient/glow text · glassmorphism panels · hard offset shadows · monospace as
a "technical" costume · coloured side-bars as section markers · decorative
scrollbar-hijacking · a third button style · centring a short block alone in a
tall empty screen (fill it or merge it up).
