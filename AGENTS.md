# AGENTS.md：給 AI 助理的工作規則

這個資料夾是我的 Obsidian 筆記庫，也是 Quartz 部落格的原始碼。
任何 AI（Claude、Codex 等）幫我做事前，先讀完這份規則。

## 資料夾分工

| 資料夾 | 用途 | 會不會公開 |
|---|---|---|
| `raw/` | 原始素材：講義重點、截圖、上課隨手記。只收不改 | 不會（.gitignore 擋掉，放在 Google 雲端硬碟同步） |
| `wiki/` | LLM Wiki：AI 整理的概念頁，一個概念一頁，含 `index.md`、`log.md` | 不會（.gitignore 擋掉，放在 Google 雲端硬碟同步） |
| `content/` | 我寫的部落格文章，審查後發佈 | 會，推上 GitHub 後變成網頁 |
| `templates/` | Obsidian 模板 | 會推上 GitHub，但不會變成網頁 |

`raw/`、`wiki/` 在兩台電腦上都是連到雲端硬碟的捷徑（junction）。不要刪除、移動或重建這兩個捷徑。

## 檔名規則

- 文章：放進所屬系列資料夾，檔名用「兩位數順序-英文主題.md」，例如 `content/03-handson/08-team-repo-pr.md`（數字決定側欄順序，英文檔名讓網址不含全形標點）。新草稿先放 `content/inbox/`（`draft: true` 不會上網），發文時再搬進系列。
- 系列：`01-start/`（從這裡開始）、`02-course/`（課程主線）、`03-handson/`（手打課），每個資料夾的 `index.md` 是系列頁，title 前面加系列編號；文章 title 前面加 `01`、`02` 這類閱讀順序。
- 圖片：`content/attachments/文章主題-說明.png`。
- wiki 概念頁：`wiki/概念名稱.md`，例如 `wiki/git-revert.md`。一個概念只會有一頁。

## 不能公開的東西

下面這些絕對不能出現在 `content/` 或任何會 commit 的檔案裡：

- 帳號 ID（GitHub 帳號名稱除外）、金鑰、token、密碼、`.env` 這類設定檔
- Email、電話、地址、客戶或同學的個資
- 沒有遮住個資的截圖
- 課程講義的原文或截圖（講義標示「僅供個人學習使用，請勿轉傳」），只能放在 `raw/`
- `raw/`、`wiki/` 裡的任何檔案

## wiki/ 的規則

1. 一頁只講一個概念。新概念開新頁，舊概念補進原來那頁。
2. 每頁開頭有 frontmatter：`tags`、`sources`（出自 raw/ 或 content/ 的哪個檔）、`updated`。
3. 概念之間用 `[[雙中括號]]` 互相連結；wiki 可以連回文章當出處。
4. 新增頁面後，把它加進 `wiki/index.md`。
5. 每次新增或修改，在 `wiki/log.md` 最上面記一行：日期、改了什麼、為什麼。
6. 回答問題時只根據 raw/、wiki/、content/ 裡的紀錄，並說出處；紀錄裡沒有的，要明說「筆記裡沒有」，不要自己編。

## content/ 的規則

1. 每篇文章都要有 frontmatter：`title`、`date`（YYYY-MM-DD）、`tags`（2～3 個）。`index.md` 例外，只要 `title`。流水線的 test 站會檢查這兩項，少了就不會上架。
2. AI 起草的文章一律加 `draft: true`，我審查後才改成 `false`。
3. 標籤用小寫英文或中文、不要有空格，例如 `git`、`多人協作`。
4. 文章只連文章：用 `[[雙中括號]]` 連到其他文章，不要連到 wiki（wiki 不上網站，連過去會點不開）。
5. 圖片放 `content/attachments/`。

## 發文流程（我說「幫我發文」時照做）

1. 補齊 frontmatter（標題、日期、2～3 個標籤）。
2. 找出它跟舊文章的關係，加上雙向連結。
3. 把重要概念收進 wiki（照 wiki 規則），註明出自哪篇文章。
4. 公開前檢查：上面「不能公開的東西」逐項看過，並確認 `git status` 裡沒有 raw、wiki。
5. 照存檔規則 commit，先不要 push。
6. 給我報告：改了什麼、wiki 收了什麼、檢查結果、`git status` 列出要交出去的檔案、這次 commit 的差異摘要。我要改的地方改完再存一個 commit。
7. 等我回「OK」才 push；GitHub Actions 全部綠勾後，告訴我文章網址。

## 存檔規則（Git）

1. 一個 commit 只做一件事。
2. commit 說明用中文，寫清楚這次改了什麼、為什麼改，例如「新增文章：Git 分支練習」。不要只寫「更新」。
3. 改壞了用 `git revert` 回去，不要刪掉紀錄重來，不要 force push。
4. push 前先告訴我要推哪些 commit，我同意才推。
5. 開始工作前先 `git pull`，因為我有兩台電腦會輪流寫。
6. 自己的部落格直接在 `main` 上 commit；跟別人合作的倉庫要開 branch、發 PR。

## 禁止

- 不要刪除 raw/ 的任何檔案。
- 不要關掉或刪掉流程檔裡的 test 檢查來讓 Actions 變綠；先說明哪裡壞、打算怎麼修，我同意再改。
- 不要把金鑰寫進流程檔。
