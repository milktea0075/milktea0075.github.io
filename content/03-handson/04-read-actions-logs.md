---
title: 04 看懂 Actions 紅叉
date: 2026-12-16
tags:
  - github-actions
  - 除錯
  - 學習筆記
draft: false
---

> 對應影片：手打課 3-2（動作 44～53）

上一篇 [[03-handson/03-github-actions-deploy|03 Actions 自動部署]] 讓網站自己上線了。這一節故意把文章寫壞，練習從紅叉一路追到是哪一行出錯。

## 一、先看正常的長什麼樣子

先推一篇普通的短文當對照。用 `gh run view` 在終端機也看得到這次 run 的兩站：

![[handson-3-2-runview.png]]

## 二、故意寫壞：title 少一個引號

`title: "壞掉的標題` 少了結尾引號。Git 不會檢查內容，照樣存得進去、推得上去。推完之後 build 失敗，deploy 沒有執行：

![[handson-3-2-fail.png]]

這裡我學到一件很安心的事：**build 失敗，網站不會壞**。deploy 寫了 `needs: build`，前一站沒過就不跑，網站停在上一個好的版本。

## 三、一層一層追到錯誤

Actions 分頁 → 那一次 run → build → 紅叉的 Build Quartz → 紀錄。終端機版本是 `gh run view --log-failed`：

![[handson-3-2-log.png]]

錯誤說 `Invalid frontmatter: deficient indentation (3:1)`，指向第 3 行。可是我寫壞的是第 2 行？原因是引號沒關，YAML 以為字串還沒結束，讀到第 3 行才發現不對。**錯誤指的位置常常在真正出錯的下一行**，這個以後看設定檔錯誤也用得到。

## 四、修好就再推一次

補上引號、commit、push，不用去 GitHub 按重跑，新的 run 自己會開始。紅叉之後接著就是綠勾：

![[handson-3-2-actions-all.png]]

## 自我檢查

1. 推了一篇壞掉的文章，網站會變成壞的嗎？（不會，deploy 不跑）
2. 錯誤說第 3 行，但我只改了第 2 行，為什麼？（引號沒關，下一行才被發現）
3. 修好之後要去 GitHub 按重跑嗎？（不用，push 就會跑新的）

下一篇：[[03-handson/05-add-test-stage|05 加上 test 站]]
