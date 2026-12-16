---
title: 06 用 branch 和 PR 改文章
date: 2026-12-16
tags:
  - git
  - 多人協作
  - 學習筆記
draft: false
---

> 對應影片：手打課 5-1（動作 61～71）

現在 main 一推，網站就更新。那寫到一半的文章放哪？答案是開一條 branch。這一節用 branch 寫〈關於我〉，再用 PR 合進 main。

## 一、branch：另開一本草稿簿

```powershell
git switch -c update-about
```

從 main 現在這一筆分出一條線。在這條線上存檔，main 完全不受影響：

![[handson-5-1-graph.png]]

切回 main 看，content 裡沒有〈關於我〉；切回 update-about，檔案又回來。第一次看到檔案「消失又出現」有點嚇到，其實是資料夾跟著切到那條線的樣子：

![[handson-5-1-main.png]]

## 二、PR：合併申請單

把 branch 推上去（`git push -u origin update-about`），再發一張 PR 申請合進 main。PR 最有用的是 **Files changed**：合併前逐行確認這次改了什麼。

![[handson-5-1-files.png]]

一個人寫部落格也值得用 PR，因為它逼我在上線前再看一次。我的 PR：https://github.com/milktea0075/study-blog/pull/1

## 三、合併之後，記得同步和收乾淨

合併是在 GitHub 上發生的，電腦的 main 不知道，所以：

| 指令 | 做什麼 |
|---|---|
| `git switch main` + `git pull` | 把合併後的 main 拉回來 |
| `git branch -d update-about` | 刪本機的線（-d 只刪已合併的，比較安全） |
| `git fetch --prune` | 把 GitHub 上已刪的 branch 從電腦記憶清掉 |

用 `log --graph` 看，線分出去、又在合併那一筆併回來：

![[handson-5-1-clean.png]]

## 我的心得

在 [[02-course/01-devops-course-reflection|課程心得]] 裡我寫過「開分支 → PR → review → merge」的流程，那時只是背下來。這次自己走一遍，最大的收穫是理解 main 為什麼要保持乾淨：它就是正在線上跑的版本。這跟維運上「正式環境不直接改，先在測試環境改好、審過再上」是同一件事。

## 自我檢查

1. 切回 main 時〈關於我〉不見了，是被刪掉嗎？（沒有，它在另一條線上）
2. GitHub 上合併後，電腦的 main 會自動更新嗎？（不會，要 pull）
3. `git branch -d` 和 `-D` 差在哪？（-d 只刪已合併的；-D 強制）

下一篇：[[03-handson/07-leaked-file-recovery|07 推錯敏感檔的補救]]
