# AGENTS.md：給 AI 助理的工作規則

這個資料夾是我的 Obsidian 筆記庫，也是 Quartz 部落格的原始碼。
任何 AI（Claude、Codex 等）幫我整理筆記前，先讀完這份規則。

## 資料夾分工

| 資料夾 | 用途 | 會不會公開 |
|---|---|---|
| `raw/` | 原始素材：講義重點、截圖、上課隨手記 | 不會（.gitignore 擋掉） |
| `wiki/` | LLM Wiki：一個概念一頁，AI 整理、AI 查詢用 | 不會（.gitignore 擋掉） |
| `content/` | 部落格文章，由我審查後發佈 | 會，推上 GitHub 後變成網頁 |
| `templates/` | Obsidian 模板 | 會推上 GitHub，但不會變成網頁 |

## wiki/ 的規則

1. 一頁只講一個概念，檔名就是概念名稱，例如 `wiki/git-rebase.md`。
2. 每頁開頭要有 frontmatter：`tags`、`sources`（出自 raw/ 的哪個檔）、`updated`。
3. 概念之間用 `[[雙括號連結]]` 互相引用；新增頁面後，要把它加進 `wiki/index.md`。
4. 每次新增或修改，在 `wiki/log.md` 最上面加一行：日期、改了什麼、為什麼。
5. 只根據 raw/ 和 wiki/ 裡的紀錄回答；紀錄裡沒有的，要明說「筆記裡沒有」，不要自己編。

## content/ 的規則

1. AI 可以幫我起草文章，但草稿一律加 `draft: true`，由我審查後才改成 `false`。
2. 文章放在 `content/posts/`，用 `templates/文章模板.md` 的格式。
3. 標籤用小寫英文或中文，不要加空格，例如 `git`、`多人協作`。
4. 引用 wiki 的觀念時，把重點改寫進文章，不要直接連到 wiki/（wiki 不公開，連了會壞掉）。
5. 圖片放 `content/attachments/`。

## 禁止

- 不要把帳號、密碼、token、講義原文或有浮水印的檔案放進 content/。
- 不要刪除 raw/ 的任何檔案。
