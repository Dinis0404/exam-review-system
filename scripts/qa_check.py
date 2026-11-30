#!/usr/bin/env python3
"""GATE-style static QA for single-file exam-review HTML pages.

Usage:  python -I qa_check.py <page.html> [more.html ...]

Checks (mechanical layer only — the fresh-eyes review in
references/finish-review.md is the judgement layer and still runs after this):

  F1  UTF-8 + <meta charset> present (first 1 KiB)
  F2  Zero external resources: <script src>/<img src>/<link href>/media src
      pointing at http(s):// or //host (plain <a href> credit links are fine)
  F3  JS syntax via `node --check` (WARN + skip if node is absent)
  F4  getElementById('x') / ("x") targets all exist as id="x" in the HTML
  F5  No duplicate id=""
  F6  Data arrays present and non-empty (QUIZZES / CLOZES / DECK / JUDGE_Q /
      MEM ...); empty = FAIL; item counts reported for the delivery message
  F7  Cloze markers: {{ }} balanced; missing |hint = WARN
  F8  Tag balance for div/section/details/table/... outside <script>/<style>
  W1  Size target < 300 KB
  W2  Score/result elements use aria-live

Output ends with exactly one line:  GATE: PASS | GATE: FAIL <n> | GATE: ERROR
Exit code 0 on PASS, 1 on FAIL, 2 on ERROR. WARNs never block, but every WARN
you waive must be named with a reason in your delivery message.
"""

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

FAILS = []
WARNS = []
INFOS = []

def fail(msg): FAILS.append(msg)
def warn(msg): WARNS.append(msg)
def info(msg): INFOS.append(msg)

SCRIPT_RE = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S)
STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S)
RES_ATTR_RE = re.compile(
    r"""<(?:script|img|iframe|audio|video|source|track|embed)\b[^>]*?\bsrc\s*=\s*["']([^"']+)["']"""
    r"""|<link\b[^>]*?\bhref\s*=\s*["']([^"']+)["']""",
    re.I)
ARRAY_START_RE = re.compile(r"\b(?:const|var|let)\s+([A-Z][A-Z0-9_]{1,40})\s*=\s*([\[{])")
CLOZE_RE = re.compile(r"\{\{([^{}]*)\}\}")
BALANCE_TAGS = ("div", "section", "details", "table", "nav", "header", "footer",
                "button", "ul", "ol", "form", "main", "article")

def strip_scripts_styles(html):
    return SCRIPT_RE.sub("", STYLE_RE.sub("", html))

def count_top_level_items(js, pos, open_ch):
    """From pos (just after the opening bracket), count top-level elements.
    Tracks string literals so brackets inside text don't mislead."""
    close_ch = "]" if open_ch == "[" else "}"
    depth, items, i, n = 1, 0, pos, len(js)
    quote = None
    while i < n and depth > 0:
        ch = js[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in "'\"`":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
            if depth == 0:
                break
        elif ch == "," and depth == 1:
            items += 1
        i += 1
    if depth != 0:
        return None  # unbalanced — the array never closes
    return items + 1 if (i > pos) else 0

def check_page(path):
    print(f"\n== {os.path.basename(path)} ==")
    try:
        with io.open(path, encoding="utf-8") as f:
            html = f.read()
    except (UnicodeDecodeError, OSError) as e:
        fail(f"F1 读不到或非 UTF-8: {e}")
        return

    # F1 charset
    if "charset" not in html[:1024].lower():
        fail("F1 缺 <meta charset>")

    # F2 external resources
    for m in RES_ATTR_RE.finditer(html):
        url = (m.group(1) or m.group(2)).strip()
        low = url.lower()
        if low.startswith(("http://", "https://", "//")) and "w3.org" not in low[:60]:
            fail(f"F2 外部資源: {url[:80]}")

    # F4/F5 ids — searched in the WHOLE file: some ids are built inside JS
    # template literals (innerHTML) and only exist there.
    html_part = strip_scripts_styles(html)
    ids = re.findall(r'\bid="([^"]+)"', html)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        fail(f"F5 重複 id: {', '.join(dupes[:8])}")
    id_set = set(ids)
    js_all = "\n".join(SCRIPT_RE.findall(html))
    wanted = set()
    for m in re.finditer(r"getElementById\(\s*(['\"])((?:(?!\1).)*)\1\s*\)", js_all):
        wanted.add(m.group(2))
    missing = sorted(w for w in wanted if w not in id_set)
    if missing:
        fail(f"F4 JS 找不到的 id: {', '.join(missing[:10])}")

    # F6 data arrays: presence + non-empty + counts.
    # Empty [] = FAIL (data the page promises but never filled).
    # Empty {} = WARN only — runtime-populated objects (lookup maps) are legit.
    names = {}
    for m in ARRAY_START_RE.finditer(js_all):
        name = m.group(1)
        if name in names:
            continue
        n = count_top_level_items(js_all, m.end(), m.group(2))
        if n is None:
            fail(f"F6 資料陣列 {name} 括號不配對")
            names[name] = "?"
        elif n == 0:
            if m.group(2) == "[":
                fail(f"F6 空資料陣列: {name}(資料還沒填)")
                names[name] = 0
            else:
                warn(f"W6 空物件 {name}:若是運行時填充的映射可豁免,若是待填資料則要修")
                names[name] = 0
        else:
            names[name] = n
    if names:
        info("資料陣列: " + ", ".join(f"{k}={v}" for k, v in names.items()))
    else:
        warn("W6 沒有找到 ALL_CAPS 資料陣列(頁面應為資料驅動)")

    # F7 cloze markers — flag UNCLOSED {{ openers only. Raw {{ }} counts
    # mismatch legitimately because JS nests braces; a well-formed
    # {{answer|hint}} (even inside a comment) is fine.
    blanks = CLOZE_RE.findall(html)
    unclosed = []
    for m in re.finditer(r"\{\{", html):
        tail = html[m.start():m.start() + 300]
        if not re.match(r"\{\{[^{}]*\}\}", tail):
            unclosed.append(html[m.start():m.start() + 40])
    if unclosed:
        fail(f"F7 未閉合的挖空標記 x{len(unclosed)}: {unclosed[0]!r}")
    no_hint = [b for b in blanks if "|" not in b]
    if no_hint:
        warn(f"W7 {len(no_hint)} 個挖空沒有提示(應為 {{{{答案|提示}}}}): {no_hint[0][:30]}")
    if blanks:
        info(f"挖空總數: {len(blanks)}")

    # F8 tag balance in the HTML part
    for tag in BALANCE_TAGS:
        o = len(re.findall(r"<" + tag + r"[\s>]", html_part))
        c = len(re.findall(r"</" + tag + r">", html_part))
        if o != c:
            fail(f"F8 <{tag}> 不配對: 開 {o} / 关 {c}")

    # F3 node --check
    node = shutil.which("node")
    if not node:
        warn("W3 沒有 node,跳過 JS 語法檢查(人工檢查括號/引號配對,並在交付訊息聲明)")
    else:
        for i, body in enumerate(SCRIPT_RE.findall(html)):
            if not body.strip():
                continue
            fd, tmp = tempfile.mkstemp(suffix=".js")
            try:
                with io.open(fd, "w", encoding="utf-8") as tf:
                    tf.write(body)
                r = subprocess.run([node, "--check", tmp], capture_output=True,
                                   text=True, timeout=60)
                if r.returncode != 0:
                    fail(f"F3 JS 語法錯誤(script #{i + 1}): {r.stderr.strip()[:300]}")
            finally:
                os.unlink(tmp)

    # W1 size
    size_kb = os.path.getsize(path) / 1024
    if size_kb > 300:
        warn(f"W1 檔案 {size_kb:.0f} KB 超過 300KB 目標")
    else:
        info(f"大小: {size_kb:.0f} KB")

    # W2 aria-live
    if ("score" in html_part.lower() or "score" in js_all.lower()) and "aria-live" not in html:
        warn("W2 有計分元素但沒有 aria-live")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("GATE: ERROR")
        return 2
    for p in sys.argv[1:]:
        if not os.path.isfile(p):
            fail(f"檔案不存在: {p}")
            continue
        check_page(p)
    print()
    for w in WARNS:
        print(f"  [WARN] {w}")
    for x in FAILS:
        print(f"  [FAIL] {x}")
    if FAILS:
        print(f"GATE: FAIL {len(FAILS)}")
        return 1
    tail = f" ({len(WARNS)} warnings — 每條 WARN 豁免都要在交付訊息給理由)" if WARNS else ""
    print("GATE: PASS" + tail)
    return 0

if __name__ == "__main__":
    sys.exit(main())
