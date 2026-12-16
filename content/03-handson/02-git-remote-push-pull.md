---
title: 02 推上 GitHub
date: 2026-12-16
tags:
  - git
  - github
  - 學習筆記
draft: false
---

> 對應影片：手打課 2-1（動作 29～35）

上一篇 [[03-handson/01-git-three-areas-and-revert|1-1、1-2　Git 三個區域、diff 和 revert]] 的紀錄都還只在我自己的電腦。這一節把它們送上 GitHub，讓雲端也有一份，在別的地方也能改。

## 一、遠端倉庫：雲端的另一本相簿

在 GitHub 開一個**空的**倉庫（名稱 study-blog、Public、什麼都不勾）。要空的，是因為我電腦裡已經有紀錄了，GitHub 那邊如果先多一個 README，兩本相簿的開頭就對不上。

## 二、git remote：告訴電腦遠端在哪

電腦不知道雲端倉庫的地址，要先登記：

```powershell
git remote add origin https://github.com/milktea0075/study-blog.git
git remote -v
```

`origin` 只是這個地址的小名，大家習慣這樣叫。旁邊那個 `upstream` 是建站時 Quartz 自動加的「範本原本的家」，不用管，我們只推 origin。

![[handson-2-1-remote.png]]

## 三、git push：把紀錄送上去

```powershell
git push -u origin main
```

`-u` 是「記住 main 對應到 origin 的 main」，之後只打 `git push` 就好。推完到 GitHub 看，五筆紀錄都在，而且檔案列表裡**沒有** raw 和 wiki，代表 .gitignore 真的擋住了：

![[handson-2-1-repo.png]]

![[handson-2-1-commits.png]]

## 四、fetch 和 pull：讓電腦跟上雲端

在 GitHub 網頁上也能直接改檔（右上鉛筆 → Commit changes），這會在雲端多一筆紀錄，但電腦不知道。

![[handson-2-1-webedit.png]]

這裡最容易誤會的是 `git status`：**它只拿電腦記得的舊消息比**。沒有先問過雲端，就算雲端多了一筆，它也會說 up to date。所以順序是：

| 指令 | 做什麼 | 比喻 |
|---|---|---|
| `git fetch` | 去雲端看看有沒有新紀錄，不動我的檔案 | 打電話問有沒有新貨 |
| `git status` | 這時才會說 behind by 1 commit | 對帳單 |
| `git pull` | 把新紀錄拿回來，合進我的檔案 | 把貨搬回家 |

pull 完再看 `git log`，網頁上那一筆已經在我電腦裡了：

![[handson-2-1-pull.png]]

## 五、我的心得

以前我只知道 add、commit、push 三連發，這次才弄懂 push 和 pull 是兩個方向，而 fetch 是「先問再說」。我有兩台電腦輪流寫部落格，開工前先 `git pull` 這條規則，就是為了不讓兩邊的紀錄分岔。

## 自我檢查

1. GitHub 開倉庫時為什麼不能勾 README？（遠端會多一筆紀錄，跟本機的歷史對不上）
2. 網頁上改了檔，電腦直接打 `git status` 會說什麼？（還是 up to date，因為沒先 fetch）
3. fetch 和 pull 差在哪？（fetch 只看不動檔案；pull 是 fetch 再合併進來）

下一篇：[[03-handson/03-github-actions-deploy|3-1　GitHub Actions 自動部署]]
