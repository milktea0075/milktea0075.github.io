---
title: 05 加上 test 站
date: 2026-12-16
tags:
  - github-actions
  - ci
  - 學習筆記
draft: false
---

> 對應影片：手打課 4-1（動作 54～60）

上一篇 [[03-handson/04-read-actions-logs|04 看懂 Actions 紅叉]] 是 build 自己壞掉。但有些文章 build 得出來、卻不合格，例如沒有標題。這一節在流程裡加一站 test，專門擋這種情況。

## 一、為什麼 build 過了還要 test

build 只管「做不做得出網頁」。少了 title 的文章照樣做得出來，只是網站上會多一個沒標題的頁面。test 是**我自己定的規則**：每篇都要有 title 和 date。

## 二、先修舊的，再加規則

首頁本來只有 title，如果直接上規則，首頁自己就會被擋。所以先幫首頁補 date，再改流程檔。改流程檔前用 `git diff` 逐行看：

![[handson-4-1-diff.png]]

test 站做的事很單純：把 content 底下每個 .md 找出來，用 `grep` 檢查有沒有 `title:` 和 `date:` 開頭的行，缺了就印出檔名並 `exit 1`（告訴 GitHub 這一步失敗）。`deploy` 從 `needs: build` 改成 `needs: test`，三站就排成一條線：

![[handson-4-1-green.png]]

## 三、驗證規則真的擋得住

推一篇只有 date 的文章。這次 build 是綠的，test 紅叉，deploy 沒跑：

![[handson-4-1-fail.png]]

test 的紀錄直接寫出是哪個檔缺了什麼：

![[handson-4-1-log.png]]

補上 title 再推，三站全綠，最後把練習文章刪掉。

## 我的心得

我的主部落格其實也有 test 站（用 Python 檢查 frontmatter），之前只是知道它在，這次自己從零加一次，才懂它為什麼要排在 build 和 deploy 中間。這就是 CI 的精神：**每次推送都自動檢查，不合格的東西上不了線**。跟網路設備改設定前先跑一次語法檢查是一樣的道理。

## 自我檢查

1. 一篇文章沒有 title，build 會失敗嗎？（不一定，所以才需要 test）
2. test 失敗時，網站會更新嗎？（不會，deploy 等 test）
3. 為什麼要先幫首頁補 date？（不然規則一上線就擋到自己）

下一篇：[[03-handson/06-branch-and-pr|06 用 branch 和 PR 改文章]]
