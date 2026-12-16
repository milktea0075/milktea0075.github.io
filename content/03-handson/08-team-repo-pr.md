---
title: 08 小組共用倉庫：各開 branch 發 PR
date: 2026-12-16
tags:
  - git
  - github
  - 協作
  - 學習筆記
draft: false
---

> 對應影片：手打課 6-1（動作 78～89）

前面都是一個人改自己的部落格，這一節開始兩個人改同一個倉庫。我當組長，開了一個小組名錄倉庫 [team-blog-directory](https://github.com/milktea0075/team-blog-directory)，每個人在自己的 branch 加上自己那一行，再發 PR 請組員看。

## 一、組長先準備好場地

| 動作 | 做什麼 | 為什麼 |
|---|---|---|
| 開倉庫 | 公開倉庫，附 README | 大家要有同一個地方改 |
| 建名錄 | 先寫好標題和表頭 | 組員只要在下面加一行 |
| 加協作者 | Settings → Collaborators 送邀請 | 公開倉庫人人看得到，但只有協作者能推 |

邀請送出去還不算數，組員要自己按 Accept。我實際遇到：邀請送出後馬上在 PR 指定他當審查者，指令沒報錯，但審查者欄位是空的；等他到信箱按了接受，再指定一次才成功。

## 二、clone：一個指令把倉庫搬回家

```
git clone https://github.com/milktea0075/team-blog-directory.git
```

clone 一次做了三件事：下載所有檔案和歷史、設好 `origin`、切到 main。所以不用像 2-1 那樣自己 `git remote add`。

![[handson-6-1-look.png]]

`git branch -a` 裡的 `remotes/origin/main` 是「GitHub 上的 main 停在哪」的書籤，不是我能直接改的線。

## 三、不直接改 main，先開自己的 branch

組內約定誰都不直接改 main。兩個人同時改 main 再推，後推的人會被擋下來，還得先處理別人的改動。

![[handson-6-1-branch.png]]

加上自己那一行、存一筆，用 `git log --graph --all` 看，這一筆只在 add-zavier 上，main 沒動：

![[handson-6-1-commit.png]]

## 四、push -u 和 PR

第一次推新的 branch 要加 `-u`，記住它對應 GitHub 上哪一條，之後只打 `git push` 就好。推完 GitHub 直接回一個開 PR 的網址：

![[handson-6-1-push.png]]

PR 是「請求把 add-zavier 合進 main」，開了之後 main 還沒變，要有人審查、按 Merge 才會合進去。

![[handson-6-1-pr.png]]

送審前先自己看 Files changed，確認只動了自己那一行，不要讓組員幫我抓多改的東西：

![[handson-6-1-files.png]]

## 小問答

1. 組員還沒接受邀請，他能 clone 嗎？能 push 嗎？（能 clone，不能 push）
2. 開了 PR，main 上已經有我那一行了嗎？（還沒有，要 Merge 才有）
3. 第一次推 branch 為什麼加 `-u`？（記住對應關係，之後直接 push、pull）

---

下一篇：[[03-handson/09-review-and-merge-conflict|09 互相審查 PR 與合併衝突]]。
