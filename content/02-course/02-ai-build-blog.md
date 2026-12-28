---
title: 02 交給 AI 建好部落格（第二章）
date: 2026-12-14
tags:
  - devops
  - git
  - agent
draft: false
---

這是我學習講義的第二章。第一章在 [[02-course/01-devops-course-reflection|網工班 DevOps 課程心得]] 裡整理了「寫稿、歸檔、交稿、印刷、上架」五站，這一章是真的把部落格架起來，並且看懂 AI agent 每一步存了什麼。

## 聊天 AI 和 agent 差在哪

以前我用 AI 的方式是問問題、拿到一串步驟，再自己照著打指令。agent 不一樣，它會直接在我的電腦上安裝軟體、建資料夾、執行指令、看錯誤訊息再自己修。我這次就是讓 agent 在桌機和筆電上各裝了一次 Git、Obsidian 和 GitHub CLI，連 Google 雲端硬碟的捷徑都是它建的。

我只做兩件事：

1. **登入**：GitHub 給我一組短代碼，我在瀏覽器登入、輸入代碼、按 Authorize。密碼從頭到尾沒有給過 agent。
2. **按允許前先看**：它每次要動我的電腦前會先問我，我看清楚它要在哪個資料夾做什麼才同意。

## 兩張設計圖和一張守則

- **建置 Prompt**：告訴 agent 要建好什麼：三層資料夾、規則檔、公開倉庫、自動建置、README 和驗收清單。
- **發文 Prompt**：每寫完一篇交一次：補標籤和連結、收進 wiki、公開前檢查、commit、給我報告、等我回 OK 才 push。
- **AGENTS.md**：給 agent 的工地守則。它不記得昨天聊過什麼，但每次動手前都會先讀這份檔案。

我覺得最重要的一條規則是「文章只連文章」。wiki 不會上網站，文章如果連到 wiki，讀者點下去會是一片空白。

## Git 的六個動作

| 動作 | 指令 | 我的理解 |
|---|---|---|
| 建立倉庫 | `git init`、`git clone` | 開一個存檔槽，電腦一份、GitHub 一份 |
| 追加檔案 | `git add` | 把要存的檔案放進清單，被 .gitignore 擋住的永遠進不來 |
| 推入存檔 | `git commit`、`git push` | commit 是在電腦存一格，push 才送上 GitHub |
| 觀看紀錄 | `git log` | 所有存檔排成一條時間線 |
| 比較存檔 | `git diff` | 看兩格之間哪幾行加了、哪幾行刪了 |
| 拉下存檔 | `git pull` | 把 GitHub 上的新存檔拉回電腦 |

改壞了就用 `git revert`，它會新增一格「撤回」，舊紀錄還在，所以永遠找得到是哪一步出錯。

## 我卡住的地方

- **Actions 額度**：我以為 GitHub Actions 額度用完就不能自動建站。後來查到公開倉庫用標準機器跑是免費的，不吃額度。
- **兩台電腦**：桌機和筆電要同步。文章靠 Git，打開 Obsidian 會自動 pull；raw 和 wiki 不能上 GitHub，所以放在 Google 雲端硬碟，再用捷徑連進部落格資料夾。
- **倉庫名稱**：一開始倉庫叫 my-blog，網址多了一層 /my-blog。照講義改成「帳號.github.io」之後，網址就是 https://milktea0075.github.io 。

## 看報告：我是審查的人

agent 說「完成」不代表真的建好。我照驗收清單一項一項看：網站打得開、標籤頁和搜尋都在、GitHub 倉庫裡找不到 raw 和 wiki，最新一次流水線三站全綠。發文時我看四件事：改了什麼、wiki 收了什麼、檢查結果、這次要推入存檔的檔案清單。

下一章要學跟別人一起改：branch 和 PR。

下一篇：[[02-course/03-ai-agent-collab|第三章：讓三個 AI 在 GitHub 上自己開卡、接卡、互相驗收]]
