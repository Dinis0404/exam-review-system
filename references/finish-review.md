# Finish review — the gate before delivery

Run after `scripts/qa_check.py` passes, before you report delivery. The
mechanical gate catches broken code; this catches a page that works but
isn't finished. Two rules hold the whole thing up:

- **You are the reviewer now, not the author.** Step out of the build: reopen
  the actual file, render it, and judge what is there — not what you intended.
  Your memory of building it is optimism, not evidence.
- **Unreviewed is unfinished.** A page you haven't walked through at both
  widths with the personas below is not ready to hand to a student.

## 1. Evidence first

A viewport you never looked at is a viewport you didn't inspect. Open the page
(browser or local server) and capture/check **both widths — 1280px and 390px —**
before judging anything. Batch the checks: fix everything one look shows, then
look again. Never judge motion or layout from a single element.

If you genuinely cannot render (no browser, no tooling), say so in the first
line of the delivery message: `⚠️ 降級:未做瀏覽器實測,僅通過靜態檢查`.
**A silent degraded review is a failed review.**

## 2. Walk the page as four students

For each persona, write down what *broke for them* — not generic concerns.

| Persona | Question that decides pass/fail |
|---|---|
| 考前一夜慌張的學生 | In 5 seconds from page open, is the entry to what they need tonight obvious? Is the 考試範圍/今晚順序 visible without hunting? |
| 公車上手機刷的學生 (390px) | Every tap target ≥44px? No horizontal scroll? State (score, progress, deck position) survives a refresh? |
| 鍵盤/讀屏學生 | Can they reach every tab, option and input by keyboard? Does score feedback announce (`aria-live`)? Is anything conveyed by colour alone? |
| 亂來的壓力測試者 | Empty submit, rapid double-clicks, weird unicode in cloze input, 簡體 vs 繁體, refresh mid-quiz — page stays sane, never shows a fake "passed"? |

## 3. Content fidelity spot-check

- Counts match what you planned: questions, blanks, cards (qa_check reports
  them — compare against your scope map, and against the previous version when
  regenerating).
- Spot-check 3 answers + explanations against the source marking; every practice
  item traces to their materials or is flagged as supplementary.
- The "seen = free marks" items from the exam outline actually appear somewhere
  (memorization cards or strategy tab). Deleting them is a defect.

## 4. Craft floor (quick pass)

Contrast (body ≥7:1, muted ≥4.5:1 labels only) · all five states on interactive
elements · more space above a heading than below · card grammar (barely there,
two levels max) · motion budget (three places max, reduced-motion keeps
feedback) · empty states are concrete · themed selection/focus/scrollbar ·
buttons are verb + benefit. Full numbers: `design-craft.md`.

## 5. Disposition

Return exactly one word, derived from the evidence, never from feelings:

- **fix** — apply the ordered fixes (max 8, most important first, each one line
  with a location), then **re-verify against the file**: reopen, recheck each
  fix at both widths. Saying "fixed" without re-looking is not evidence; a fix
  you cannot see in the re-check is unresolved. At most 2 fix rounds — then
  deliver with the remaining items listed honestly.
- **ship** — only when the fix list is empty. In the delivery message include
  one **keep line**: what is working so well that any future edit must not
  dilute it (e.g. "the 三步閉環 recite flow — don't restructure it").

Two rounds not enough and the defect is structural (wrong section mix, broken
scope coverage)? Go back to the workflow step the problem belongs to, not more
cosmetic passes. No praise, no summary prose inside the review — the delivery
message (step 6 of SKILL.md) is where the report goes.
