---
title: 09 互相審查 PR 與合併衝突
date: 2026-12-16
tags:
  - git
  - github
  - 協作
  - 學習筆記
draft: false
---

> 對應影片：手打課 6-2（動作 90～104）

上一篇三個人各自發了 PR，這一篇要把它們一個一個合回 main。三個人都在名錄的同一個位置加一行，一定會撞在一起，這就是合併衝突。

## 一、先審查，再合併

審查組員的 PR，打開 Files changed 看三件事：

1. 只多了他自己那一行
2. 其他人的行一行都沒少
3. 沒有殘留的 `<<<<<<<`、`=======`、`>>>>>>>`

都對才按 Approve，有問題就留意見，不要直接核准。

![[handson-6-2-approve.png]]

## 二、衝突是怎麼來的

Git 能自動合併「不同位置」的修改，但三個人都在表頭下面加一行，改的是同一個位置，Git 不知道要留誰的，只好停下來讓人決定。

**先合併的人沒事，後合併的人負責解。** 講義的情境是組員先合併、我來解；我們組實際是我的 PR 最先合併，所以變成兩位組員各自解。

## 三、在自己的 branch 解衝突

```
git fetch
git merge origin/main
notepad 名錄.md
```

檔案裡會出現：

```
<<<<<<< HEAD
（自己 branch 的那一行）
=======
（main 上已經有的那一行）
>>>>>>> origin/main
```

名錄是每人一行，所以全部留下，把三行標記刪掉、存檔，再：

```
git add 名錄.md
git commit -m "解決衝突：兩行都留"
git push
```

這裡的 `git add` 意思是「這個檔的衝突我處理好了」。推上去之後，PR 頁的衝突警告就消失了。

後來的組員要解兩次：第一次 main 只有我那行，等第二個 PR 合併後，main 多了一行，他就要再 merge 一次，三行都留。

![[handson-6-2-files3.png]]

## 四、收尾：同步 main、刪掉用完的 branch

![[handson-6-2-pull.png]]

刪本機 branch 時第一次被拒絕了：

![[handson-6-2-prune-fail.png]]

`git branch -d` 只刪合併過的 branch，它拿 branch 跟追蹤的遠端那條比。GitHub 上的 add-zavier 已經刪了，但本機還記著舊的 `origin/add-zavier`，Git 就以為還沒合完。`git fetch --prune` 清掉這些過期的書籤後，再刪一次就成功：

![[handson-6-2-delete.png]]

被拒絕時不要直接改用 `-D` 強制刪，先確認是不是真的還沒合併。

## 五、全組的成果

![[handson-6-2-graph.png]]

`git log --graph` 看得到三條線從「新增名錄.md」分出去，各自解完衝突，再一條一條合回 main。

## 小問答

1. 為什麼只有後合併的人要解衝突？（先合併的已經進了 main，後面的人要決定怎麼跟新的 main 合）
2. 解完衝突為什麼要 `git add`？（告訴 Git 衝突處理好了，commit 才會完成合併）
3. `git branch -d` 說 not fully merged，第一步做什麼？（先 `git fetch --prune`，不要直接 `-D`）

---

手打課到這裡全部完成：從一個人在自己電腦存檔，到一組人透過 PR 合作改同一個倉庫。
