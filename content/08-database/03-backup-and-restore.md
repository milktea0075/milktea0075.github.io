---
title: 03 資料表被刪掉，用備份救回來
date: 2026-12-28
tags:
  - postgresql
  - 備份
  - 維運
draft: false
---

> 對應影片：5-1、5-2（動作 30～38）

資料卷防的是容器被刪。如果有人下了 `DROP TABLE`，資料卷裡的資料也會跟著不見。這篇真的把 100 萬筆的評論表刪掉，再救回來。

## 一、備份，並且打開來看

```bash
docker compose exec cxcxc-db pg_dump -U postgres -Fc -f /backup/reviews.dump reviews
docker compose exec cxcxc-db pg_restore --list /backup/reviews.dump
```

備份檔 13 MB。第二行列出內容，確認表、資料、索引和權限都在。備份做錯，通常到要還原那天才會發現，所以存完就先檢查。

## 二、刪掉它

真實的誤刪不會剛好發生在備份完的那一刻，所以我先再新增三筆，總共 1,000,009 筆，然後刪掉整張表：

![[db-3-01-table-gone.jpg]]

`relation "reviews" does not exist`，評論表不見了。

## 三、還原，然後記得 ANALYZE

```bash
docker compose exec cxcxc-db pg_restore -U postgres -d reviews /backup/reviews.dump
docker compose exec cxcxc-db psql -U postgres -d reviews -c "ANALYZE reviews;"
```

還原只花 2.4 秒。但第二行不能省：還原會放回資料和索引，不會放回統計資料，資料庫不知道該不該用索引。我在前後各壓測一次：

| 10 個人同時查最新 20 則 | 平均等待 |
|---|---|
| 剛還原完 | 280 毫秒 |
| 跑過 `ANALYZE` | 0.19 毫秒 |

資料都回來了，網站卻慢得像沒有索引，如果不知道這件事，很容易以為還原失敗。

## 四、說清楚救回多少

| | 筆數 |
|---|---|
| 刪除前 | 1,000,009 |
| 還原後 | 1,000,006 |
| 備份之後才寫進來的 | 少了 3 筆 |

備份只能回到備份的那一刻。多久備份一次，就等於最多願意損失多久的資料。

## 五、整台主機壞掉呢？

在原本的資料庫還原會成功，有一部分是因為帳號本來就在。所以再開一座全新的資料庫，什麼都沒有，重做一次。

這時會發現少了東西：**帳號不在備份裡**。帳號屬於整座伺服器，`pg_dump` 只備份一個資料庫，要另外匯出：

```bash
docker compose exec cxcxc-db pg_dumpall -U postgres --globals-only -f /backup/globals.sql
```

還原的順序固定是**先帳號、後資料**，因為資料備份裡有「把權限給 cxcxc_app」這一步，帳號不存在就會報錯。

最後用程式自己的帳號，從另一個容器連過去查：

```
 current_user |  count
--------------+---------
 cxcxc_app    | 1000006
```

筆數一致，程式換過去就能用。用管理帳號查得到，不代表程式也查得到。

`globals.sql` 裡有密碼雜湊，不能進 Git。另外，這次兩份備份都和資料庫放在同一台，正式環境一定要另存一份到別的地方。

## 我學到的

- 資料卷不是備份。
- 沒有還原過的備份，不能算有備份。
- 還原完要做兩件事：`ANALYZE`，以及核對筆數。

上一篇：[[08-database/02-index-and-benchmark|02 用索引加快查詢]]　下一篇：[[08-database/04-locks-slow-queries-alerts|04 找出誰卡住資料庫]]　回到系列：[[08-database/index|8. 資料庫課]]
