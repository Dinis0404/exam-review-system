# 智學網 / 澳門智慧教學平台 真題抽取指南

從學生已登入的「澳門智慧教學平台」（smartedu.dsedj.gov.mo，內含智學網/zhixue 報告體系）直接抽取**真實考卷**：題目、官方答案、知識點、解析、學生作答對錯。比拍照靠譜：答案是官方的（不用辨認手寫標記），數學公式自帶 LaTeX（不用 OCR）。

## 前提與邊界

- 需要 `browser-use:control-browser` skill（ZCode 內建瀏覽器）。
- **學生自己登入**（賬號密碼/一戶通/掃碼都不碰），全程在已登入的會話裏操作。
- 報告頁的 JWT token 約 1 天有效，且只能在那個瀏覽器會話裏用——抽取必須一次性在同一會話完成，抓下來的 JSON 存盤後就不再依賴平臺。
- 門戶地址必須帶尾斜杠：`https://smartedu.dsedj.gov.mo/htm-portal/`（無尾斜杠 404）。

## 導航路徑

1. 打開 `https://smartedu.dsedj.gov.mo/htm-portal/`，等學生登入。
2. 登入後進 **成績報告**（SPA，URL 形如
   `https://smartedu.dsedj.gov.mo/activitystudy/web-report/index.html?from=web-container_top#/`）。
3. 點 **「試卷題目&解析」** 功能卡（路由 `#/zxb-report/public-list/exam/analysis`），得到歷次考試列表（另有「作業報告」分頁）。列表項是考試名 + 日期。
4. 對列表項做 DOM click（此 SPA 對 Playwright 定位點擊易超時，用 evaluate 裏 `dispatchEvent(new MouseEvent("click",{bubbles:true}))` 沿父層冒泡 4–5 層最穩）。點擊後當前頁會跳到 legacy 組件頁：
   ```
   /htm-legacy-component-iframe/?innerUrl=...zhixuebao/zhixuebao/transcript/analysis/main/?examId=<eid>&classId=undefined&paperId=<pid>&subjectCode=<code>&token=<JWT>&nonce=...
   ```
   `examId`/`paperId` 就在 URL 裏，考試名可在點擊前從列表項文本記下。
5. 題目內容在頁內 **一層 iframe**（`document.querySelector("iframe")`）中，是 **服務端渲染的靜態 HTML**（Smarty 模板）——沒有題目 JSON API，DOM 就是數據源，直接 evaluate 抽取。

## 頁面 DOM 地圖（analysis iframe 內）

| 內容 | 選擇器 |
|---|---|
| 題型分隔（單選題/填空題/主觀題…） | `.analytic_total > p.title`（首行才是題型名，後面可能附溫馨提示） |
| 每題塊 | `.tk_analytic_item`（`hd` = 題號，`bd` = 題干+選項+解析入口） |
| 題號 | `.hd [id^=jumpTo_]` 的文本 |
| questionId | 解析容器的 `.box[data-id]` 或 `em` 的 onclick `QuestionParse.showDetail(this,'<qid>','<topicSetId>','<n>')` |
| 題干 | `.bd .ml15 > div:first-child` |
| 選項 | `.bd table td`（文本以 `A.`–`D.` 開頭） |
| **數學公式** | `img[data-latex]` —— `data-latex` 是 **URL-encoded LaTeX**，`decodeURIComponent` 即得，如 `y%3D%5Csqrt%7B3%7Dx%2B1` → `y=\sqrt{3}x+1` |
| 無 latex 的圖片 | 幾何圖/題圖只有 PNG（`bj.download.cycore.cn/question/...png`），保留 URL 標記，之後下載轉 base64 嵌入 |
| 解析內容 | `.box[data-id]` **服務端已預渲染**（隱藏也能用 `textContent` 讀），無需點開「查看解析」 |
| 作答對錯 | `.answer-info-content .cont span[title]`：class `right1`=對、`wrong1`=錯、其他（如 `half1`）=半對；`title`=題號 |

解析 box 的文本按標籤分段：`知識點：` / `老師評語：` / `正確答案：` / `試題解析：` / `知識點解析`。注意：純 `innerText` 對隱藏元素可能返回空，**一律用 `textContent`**。`知識點解析` 段尾會混入掌握度按鈕文字（「完全不懂/還不太懂/看懂了」），切掉 `完全不懂` 之後的部分即可。

## 抽取腳本（已實測，23 題數學卷全對）

**IAB 執行注意**：`tab.playwright.evaluate(src)` 對函數字符串**不會自動調用**，必須傳 `"(" + src + ")()"`（IIFE）。腳本在**頂層頁面**執行（內部自己取 iframe 的 document）。

```js
// 智學網試題解析抽取器 v2 — 修復：題干完整（剔除選項表，與順序無關）+ 我的答案
// 在報告頁頂層執行（IIFE 形式調用）
() => {
  const f = document.querySelector("iframe");
  const doc = f.contentDocument || f.contentWindow.document;
  const decode = (s) => { try { return decodeURIComponent(s); } catch { return s; } };

  const inline = (el) => {
    let s = "";
    const w = (n) => {
      if (n.nodeType === 3) { s += n.textContent.replace(/\\s+/g, " "); return; }
      if (n.nodeType !== 1) return;
      if (n.tagName === "IMG") {
        const lx = n.getAttribute("data-latex");
        s += lx ? "$" + decode(lx) + "$" : "[圖片]";
        return;
      }
      if (n.tagName === "BR") { s += " "; return; }
      for (const c of n.childNodes) w(c);
    };
    w(el);
    return s.replace(/ {2,}/g, " ").trim();
  };

  const isOptionTable = (el) =>
    el.tagName === "TABLE" &&
    [...el.querySelectorAll("td")].some(td => /^[A-D]\\.\\s*/.test(td.textContent.trim()));

  const rich = (el, skipOptionTables) => {
    if (!el) return "";
    let out = "";
    const walk = (n) => {
      if (n.nodeType === 3) { out += n.textContent.replace(/\\s+/g, " "); return; }
      if (n.nodeType !== 1) return;
      if (n.tagName === "IMG") {
        const lx = n.getAttribute("data-latex");
        out += lx ? " $" + decode(lx) + "$ " : " [圖片:" + (n.getAttribute("src") || "") + "] ";
        return;
      }
      if (n.tagName === "BR") { out += "\\n"; return; }
      if (n.tagName === "TABLE") {
        if (skipOptionTables && isOptionTable(n)) return; // 題干裏剔除選項表
        const tds = [...n.querySelectorAll("td")];
        if (tds.length && tds.some(td => /^[A-D]\\./.test(td.textContent.trim()))) {
          tds.forEach(td => out += "\\n  " + inline(td));
          return;
        }
        out += "\\n" + inline(n) + "\\n";
        return;
      }
      for (const c of n.childNodes) walk(c);
    };
    walk(el);
    return out.replace(/ {2,}/g, " ").trim();
  };

  const items = [...doc.querySelectorAll(".tk_analytic_item")];
  if (!items.length) return { error: "no .tk_analytic_item found" };
  const container = items[0].closest(".analytic_main") || doc.body;
  const typeOf = new Map();
  let cur = null;
  const cleanType = (t) => (t || "").split("\\n")[0].trim();
  const walkTypes = (el) => {
    for (const c of el.children) {
      if (c.classList.contains("analytic_total")) {
        const t = c.querySelector("p.title");
        if (t) cur = t.textContent.trim();
      } else if (c.classList.contains("tk_analytic_item")) {
        const num = c.querySelector("[id^=jumpTo_]");
        if (num) typeOf.set(num.textContent.trim(), cur);
      }
      walkTypes(c);
    }
  };
  walkTypes(container);

  const statusOf = {};
  doc.querySelectorAll(".answer-info-content .cont span[title]").forEach(sp => {
    const n = sp.getAttribute("title").trim();
    const c = sp.className;
    statusOf[n] = /right/i.test(c) ? "correct" : /wrong/i.test(c) ? "wrong" : "half";
  });

  const parseBox = (box) => {
    if (!box) return {};
    const raw = box.textContent.replace(/\\s+/g, " ");
    const grab = (label, nextLabels) => {
      const i = raw.indexOf(label);
      if (i < 0) return "";
      let end = raw.length;
      for (const nl of nextLabels) {
        const j = raw.indexOf(nl, i + label.length);
        if (j >= 0) end = Math.min(end, j);
      }
      return raw.slice(i + label.length, end).trim();
    };
    const after = ["我的答案：", "老師評語：", "正確答案：", "試題解析：", "知識點解析"];
    return {
      knowledge: grab("知識點：", after),
      myAnswer: grab("我的答案：", ["老師評語：", "正確答案：", "試題解析：", "知識點解析"]),
      teacherComment: grab("老師評語：", ["正確答案：", "試題解析：", "知識點解析"]),
      correctAnswer: grab("正確答案：", ["試題解析：", "知識點解析"]),
      analysis: grab("試題解析：", ["知識點解析"]),
      knowledgeAnalysis: grab("知識點解析", []).split("完全不懂")[0].trim(),
    };
  };

  const examTitle = (doc.body.textContent.match(/([^\\n>]*?)\\s*閱卷時間/) || [])[1] || "";

  const questions = items.map((item) => {
    const numEl = item.querySelector("[id^=jumpTo_]");
    const number = numEl ? numEl.textContent.trim() : "?";
    const qidEl = item.querySelector(".box[data-id]");
    const qid = qidEl ? qidEl.getAttribute("data-id") : "";
    const bd = item.querySelector(".bd");
    const ml = bd ? bd.querySelector(".ml15") : null;
    // 題干 = ml15 全部內容但剔除選項表（與選項/句子的先後順序無關）
    const stem = ml ? rich(ml, true) : (bd ? rich(bd, true) : "");
    const options = {};
    if (bd) {
      bd.querySelectorAll("td").forEach(td => {
        const m = td.textContent.trim().match(/^([A-D])\\./);
        if (m) options[m[1]] = inline(td).replace(/^[A-D]\\./, "").trim();
      });
    }
    return {
      number, type: cleanType(typeOf.get(number)), qid,
      stem, options,
      status: statusOf[number] || "",
      ...parseBox(qidEl),
    };
  });

  return { examTitle: examTitle.trim(), count: questions.length, questions };
}
```

結果存成 `exam-<examId>.json`，之後的建站流程完全脫離平臺。

## 公式在復習頁裏的呈現（離綫規則內）

1. **默認**：`$...$` LaTeX 由你（模型）在生成數據時轉寫成簡明文本/符號（`√3`、`π/6`、分數寫成 `a/b`），簡單公式零成本且離綫可用。
2. **複雜公式/題圖**：下載 cycore.cn 的 PNG，**base64 data URI 嵌入** `<img>`（離綫可用，渲染和平臺一致）。單張幾 KB，整卷通常 < 200 KB，可接受；生成後檢查總體積。
3. 部署上綫的頁面才可考慮 CDN KaTeX（違反離綫規則，僅限用戶明確要部署且接受時）。

## 已知限制（如實告知學生）

- `試題解析` 常為「略」——官方只給答案不給過程，教學內容由你按知識點補寫（這正是本 skill 的強項）。
- 填空/主觀題的「正確答案」可能是步驟引用（如「①②」）或只有掃描圖，抽取率不是 100%（實測 23 題中 10 題有結構化答案）。
- **整卷合成一個大題組的卷**（如 Reading Quiz：20 題共用一篇閲讀）：頁面只有一個 topic 塊，短文在 stem 裏、答案鍵是 `1.D；2.A；…` 字串——生成練習時由你拆成逐題 MCQ。
- **競賽/不公開解析的卷**（如「愛國愛澳愛校」問答比賽）：只有題號沒有答案與對錯（`status` 全空、`correctAnswer` 全空），文件標註後可只當練習素材或跳過。
- 「如圖」的題，圖可能在原卷掃描（**考試原卷**功能）裏而不在解析頁——缺圖的題在頁面上標註「見原卷」或跳過插圖。
- `知識點` 是內地課標標籤（如「集合与常用逻辑用语」），對澳門課程可能不完全對口，教學時自行校正。
- 平臺頁面含學生姓名（如右上角），部署前照例清理個人信息。

## 錯題定向復習

`成績報告` 的 **錯題本** 走同一套報告組件（`getPaperStore/?url=/student/errorbook/&paperId=...` 已確認可用），抽取腳本同樣適用。用戶要「錯題復習」時：按 `status` 過濾 `wrong`/`half` 題，教學和練習全部圍繞錯題展開，正確題只進速覽表。
