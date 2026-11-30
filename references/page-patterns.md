# Page Patterns & Conventions

Details for building the review page. The engine code lives in `assets/quiz-engine-template.html`; this file covers content structure and sourcing.

## Page skeleton

```text
<header>  title, scope chips (one chip per exam section, seen items bolded)
<nav>     tab row (sticky, horizontally scrollable on phones)
<tabs>    ① teaching topics  ② ⚡ memorization cards  ③ practice (cloze)
          ④ practice (MCQ)   ⑤ reading/notices       ⑥ writing guide
<footer>  material sources line
```

For a **single-topic deep dive**, drop tabs: one scroll page with `h2` sections — comparison table first (the taxonomy the student's teacher uses), detailed rules, trap list, exam-sentence patterns, then drills.

## Teaching sections that worked

- **Open with a concrete phenomenon, never with the discipline.** First block = a case, a sentence from their own worksheet, or a question their exam actually asks. ❌ Never open with 學科定義 + 發展史 + 本課結構 — readers with no prior experience skip it, and it anchors the tab to the subject instead of the student.
- **Assume zero knowledge.** Start with "what is X" in 3 numbered rules before any example.
- **首現自檢 (first-appearance check):** read from the top to any sentence; at that sentence the student must already know every term it uses. A rule that leans on a term introduced later is a prerequisite bug — introduce it, or cut it.
- One comparison/summary table per concept (e.g. certainty ladder, formality ladder, full-vs-partial inversion). Tables beat paragraphs for revision.
- Every rule gets 1–3 example sentences copied **from the student's own handout or textbook** (they will recognize them — that familiarity is the value).
- Mark every non-obvious trap with a red `⚠️` inline warning inside the rule box.
- End each teaching tab with a highlighted `.memo` box: "要背" formulas condensed to ~10 lines.

## Memorization cards tab

7±2 cards, each one compact table or list:

1. Core formulas list (numbered, one line each)
2. The hardest distinction as a mini-table with emoji/feeling anchors (e.g. `must have done` = "certainly did 😎")
3. Q&A response rules (`Must I…? → No, you needn't`)
4. Trigger-word checklist (memorize verbatim)
5. "Red lights" — the traps they'll actually hit, stated as ❌→✓ pairs
6. Exam-day reminders (which sections are seen = free marks)
7. Unseen-question strategy (one tactic per unseen section)

## Practice catalog

| Form | When to use | Engine |
|---|---|---|
| **Typed cloze from seen passages** | passages the exam quotes; make MANY meaningful blanks (content words from the tested vocab list), each with a Chinese hint | `CLOZES` |
| **MCQ with explanations** | worksheets they already have (pick the instructive ones) + self-made items covering gaps; group by topic, ~8–25 per group | `QUIZZES` |
| **Classification drill** | when the topic has a 2–3 way taxonomy (full/partial/no inversion; active/passive; which tense) — trains the judgment step | classify mode |
| **Ordering / matching** | timelines, event sequences — implement as MCQ with the correct order as an option | MCQ |

Content-sourcing rules:

- Cloze answers must be the **exact word in the original text**; hint = the Chinese meaning plus (for grammar-bearing words) the required form (`影響(單數動詞)`).
- Reuse their worksheet questions when the marking is clear; write fresh items for gaps the worksheet doesn't cover.
- Every MCQ explanation: the rule name + why the right option wins + why the tempting wrong one loses. One to two sentences.
- Badge items taken verbatim from a worksheet (the student recognizes them: "we did this one in class").

## Question quality rules (how to write items, not just where to put them)

- **Options never leak the answer.** All options of one MCQ are roughly equal
  length, same grammatical shape, same register. "All of the above" and the
  longest option are banned distractors. Distractors come from the *misconceptions
  the student actually has* (the trap the worksheet marked, the option they
  circled wrongly) — not from random noise.
- **Test judgment, not mechanical recall — except where the exam itself tests
  recall.** 默寫/cloze exists because the exam format is recall; MCQs should
  test compare / cause→effect / predict / pick-the-rule / spot-the-trap. A
  question whose answer is "memorize the textbook line" belongs in the
  memorization cards, not the MCQ bank.
- **Predict-then-check beats reveal.** Any item where the student could guess
  the answer should first make them commit: typed cloze already does this
  (type → check → reveal). For worked examples (STEM), reveal one step at a
  time and ask the student to predict each next step before showing it. A
  student who reads with the answer already visible has practiced nothing.
- **Volume by time, not count.** One practice group should be answerable in
  ≤10 minutes. Estimate total answering time; cut items rather than diluting
  explanations. Two deep "spot the trap" items beat eight shallow ones.
- **Open/self-check items ship with criteria.** Anything not auto-graded ( essay
  outlines, translation) gets a reference answer AND a 3-point self-check list
  AND the 1–2 most common wrong answers to compare against. Without criteria a
  self-checked item teaches guessing.

## Feedback & mastery (evidence, not vibes)

Feedback and progress indicators follow one law: **saying/feeling "I know it"
is not evidence; only answers are.** Adapted rules:

- **Hint cascade, never a straight answer.** Cloze fail path: wrong (1st try) →
  show the hint again + first character (2nd try) → reveal (3rd try, marked red,
  pushed to 錯題本). MCQ wrong → explanation cites the rule, not just "正確答案
  是 B". Each verdict names what would have earned the mark — "差一步" advice.
- **錯題本 (wrong-answer book):** every failed item lands in a persistent list
  (localStorage) with its topic and a 重練 mode. Graduation rule borrowed from
  spaced-retest evidence: answering correctly **the same day** moves it to
  「待畢業」; it leaves the book only when answered correctly **on a later day**.
  Same-day retry is a retry, not independent evidence.
- **掌握度 chip per group** shows only evidence states: 未開始 / 鞏固中 (some
  correct answers today) / 已掌握 (all items correct **and** 錯題本 empty for
  that group). Never a percentage confidence, never "大部分都對就顯示已掌握" —
  the denominator is every required item.
- **Empty scope never shows mastery**: a group with no items shows 未開始, never
  已掌握. A score element with zero answered questions renders no score at all.

Data shape (engine built into `dark-hub-template.html`):

```js
// localStorage "ers_progress_v1" — try/catch wrapped; absent storage = no-op
{ wrong:  { qid: { n: 2, ts: 1732800000, pending: true } }, // pending = answered right today
  right:  { qid: "2026-11-29" },  // last-correct day; graduation needs a LATER day
  groups: { groupId: { seen: true } } }
```

## Answer-key fidelity

Handwritten markings on worksheets are the answer key — students cross-check. Confidence order: clear marking → standard-grammar answer → skip. If a marked answer is ungrammatical (e.g. a wrong option circled), either correct it in the explanation or drop the item entirely. Never present a wrong rule as right.

## Design conventions (matches the bundled template)

- CSS custom properties, light + dark via `@media (prefers-color-scheme: dark)`; nothing hardcodes light or dark colors.
- Accent color varies per deliverable (indigo for full review, violet for topic deep-dive) so the student can tell pages apart.
- Font stack: `"Segoe UI","Microsoft JhengHei","PingFang TC","Noto Sans TC",system-ui`.
- Interactive targets ≥ 44px on touch; option buttons full-width on narrow screens (`grid minmax(240px,1fr)`).
- `@media print`: hide buttons/nav, force all panels visible — some students print the memo cards.
- Score chips use `aria-live="polite"`; results text in the student's language.
- Inline `<input>` cloze blanks: underline style, `Enter` jumps to next blank, auto-check trims+lowercases, wrong-but-filled marks red, "顯示答案" fills dashed-amber.

## Deliverable checklist

- [ ] Every material page read (count images vs reads)
- [ ] Seen/unseen mapping stated in the reply
- [ ] Teaching assumes zero knowledge; memo cards present
- [ ] Every practice item has an explanation; answers match the key
- [ ] MCQ options equal-length; no recall-only MCQs; ≤10min per group
- [ ] `python -I scripts/qa_check.py <file>` → GATE: PASS (waive WARNs with reasons)
- [ ] Finish review walked (both widths, four personas) → ship disposition
- [ ] File saved next to materials, named in the student's language
- [ ] No personal data (names/class numbers) baked into a page that will be shared
