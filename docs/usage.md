# 使用說明（自己和 AI 看的）

網站：https://milktea0075.github.io

這個倉庫是我的 Obsidian 筆記庫，也是部落格的原始碼。我在 Obsidian 寫文章，推上 GitHub 之後，GitHub Actions 會用 Quartz 把 `content/` 做成網站，再放上 GitHub Pages。

## 資料夾

| 資料夾 | 內容 | 公開嗎 |
|---|---|---|
| `content/` | 部落格文章（`01-start/`、`02-course/`、`03-handson/` 三個系列）和圖片（`attachments/`） | 公開 |
| `raw/` | 原始素材，連到 Google 雲端硬碟 | 不公開 |
| `wiki/` | AI 整理的概念頁，連到 Google 雲端硬碟 | 不公開 |
| `templates/` | Obsidian 文章模板 | 不會變成網頁 |
| `AGENTS.md` | 給 AI 的工作守則 | 倉庫裡看得到 |
| `.github/workflows/deploy.yml` | 流水線：build → test → deploy | 倉庫裡看得到 |

## 兩台電腦

| 電腦 | 部落格位置 |
|---|---|
| 桌機 | `C:\Users\milkt\文件\my-blog` |
| 筆電 | `C:\Users\TMP-214\Documents\my-blog` |

文章靠 Git 同步：Obsidian 打開時會自動 pull，之後每 10 分鐘 pull 一次。raw、wiki 靠 Google 雲端硬碟同步。換電腦寫之前先等它 pull 完。

## 寫一篇文章

1. 在 Obsidian 新增筆記（會放進 `content/inbox`），插入範本「文章模板」。
2. 寫完後，請 AI agent「照 AGENTS.md 的發文流程幫我發文：檔名＿＿＿」。它會補標籤和連結、收進 wiki、檢查、commit，並給你報告。
3. 看報告，沒問題回「OK」，它才 push。
4. 自己發也可以：Obsidian 按 Ctrl+P →「Git: Commit-and-sync with specific message」，說明寫清楚這次改了什麼。

## 流水線燈號

push 之後到倉庫的 Actions 分頁看：

- **build**：把文章做成網站。frontmatter 寫壞通常在這站紅。
- **test**：檢查每篇文章都有 `title` 和 `date`。沒過就不上架。
- **deploy**：放上 GitHub Pages。

紅叉期間網站停在上一版，不會壞掉。請 AI 讀那一步的紀錄、用白話說明，再修好重推。

## 驗收清單

全部打勾才算建好：

- [ ] 打開 https://milktea0075.github.io ，首頁顯示「ZAVIER 的學習筆記」
- [ ] 首頁連得到兩篇文章，點進去內容正常
- [ ] 右上角搜尋打「Git」找得到文章
- [ ] 文章底下的標籤點得進去，標籤頁列出同標籤的文章
- [ ] 文章右側有關係圖（Graph view）
- [ ] GitHub 倉庫的檔案列表裡**沒有** `raw`、`wiki`、`.obsidian`
- [ ] Actions 分頁最新一次 run 的 build、test、deploy 三站都是綠勾
- [ ] 兩台電腦的 Obsidian 都打得開 `raw`、`wiki`，裡面的檔案一樣
- [ ] 在其中一台改一個字、Commit-and-sync，另一台重開 Obsidian 後看得到
