# ZAVIER 的學習筆記

網工班學員的 DevOps 學習部落格：用 Obsidian 寫筆記，push 到 GitHub 之後自動檢查、建置、上線。

**網站：https://milktea0075.github.io**

![部落格首頁](docs/images/home.png)

## 從哪裡開始讀

網站左邊的目錄照閱讀順序編號，第一次來建議這樣讀：

| 系列 | 內容 | 從這篇開始 |
|---|---|---|
| 1. 從這裡開始 | 為什麼要寫學習部落格 | [01 為什麼要寫學習部落格](https://milktea0075.github.io/01-start/01-why-learning-blog) |
| 2. 課程主線：網工班 DevOps | 課堂心得，照章節排 | [01 課程心得（第一章）](https://milktea0075.github.io/02-course/01-devops-course-reflection) |
| 3. 手打課：Git 與 CI/CD | 跟著打影片，從本機 Git 一路做到自動部署、PR 和資安補救，每篇都有實際截圖 | [01 Git 三個區域與 revert](https://milktea0075.github.io/03-handson/01-git-three-areas-and-revert) |

手打課的練習網站另外放在 [study-blog](https://github.com/milktea0075/study-blog)（[網站](https://milktea0075.github.io/study-blog/)）。

## 這個網站怎麼運作

```mermaid
flowchart LR
  A[Obsidian<br>在本機寫稿] -->|git push| B[GitHub<br>milktea0075.github.io]
  B --> C1
  subgraph P[GitHub Actions 流水線]
    direction LR
    C1[build<br>Quartz 做成網頁] --> C2[test<br>檢查標題和日期] --> C3[deploy<br>上架]
  end
  C3 --> D[GitHub Pages<br>公開網站]
```

- **只公開該公開的**：素材（raw）和概念卡（wiki）只留在自己電腦，用 `.gitignore` 擋住，不會進倉庫。
- **不合格就不上線**：test 站檢查每篇文章都有標題和日期；任何一站失敗，網站停在上一個好的版本。
- **每次修改都有紀錄**：一件事一個 commit，改壞了用 `git revert` 撤回，不刪歷史。

## 用到的工具

| 工具 | 用途 |
|---|---|
| [Obsidian](https://obsidian.md) | 用 Markdown 寫筆記 |
| Git / GitHub | 版本紀錄、雲端備份、PR |
| [Quartz 5](https://quartz.jzhao.xyz) | 把 Markdown 轉成網站（[GitHub Action 版](https://github.com/quartz-community/action)） |
| GitHub Actions | build → test → deploy 自動流程 |
| GitHub Pages | 網站主機 |
| AI agent（Claude） | 補標籤和連結、整理概念卡、發文前檢查，規則寫在 [AGENTS.md](AGENTS.md) |

## 里程碑

| 日期 | 完成了什麼 |
|---|---|
| 2026-12-14 | 部落格上線，寫完課程心得和第一篇；流水線加上 test 站 |
| 2026-12-16 | 手打課 1-1～3-1：本機 Git、推上 GitHub、Actions 自動部署 |
| 2026-12-16 | 手打課 3-2～5-2：看懂紅叉、加 test 站、branch 和 PR、推錯敏感檔的補救 |

## 倉庫裡有什麼

| 位置 | 內容 |
|---|---|
| `content/` | 網站文章：`01-start/`、`02-course/`、`03-handson/` 三個系列，圖片在 `attachments/` |
| `.github/` | 流水線設定和 test 檢查腳本 |
| `quartz.config.yaml`、`quartz/styles/` | 網站設定和樣式 |
| `templates/` | Obsidian 文章模板 |
| `AGENTS.md`、`CLAUDE.md` | 給 AI 助理的工作規則 |
| `docs/usage.md` | 自己用的操作說明：兩台電腦同步、發文步驟、驗收清單 |
