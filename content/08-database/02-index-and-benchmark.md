---
title: 02 用索引加快查詢：從 381 毫秒到 0.16 毫秒
date: 2026-12-28
tags:
  - postgresql
  - 索引
  - 效能
draft: false
---

> 對應影片：4-1、4-2（動作 19～29）

[[08-database/01-setup-transaction-permission|上一篇]]的評論表只有四筆，怎麼查都快。這次放進 100 萬筆練習評論，看看變慢之後怎麼找原因、怎麼修，修了又要付出什麼代價。

| 10 個人同時查「某門課最新 20 則」 | 加索引前 | 加索引後 |
|---|---|---|
| 平均每次等待 | 381 毫秒 | 0.16 毫秒 |
| 每秒完成次數 | 26 次 | 約 61,800 次 |
| 資料庫怎麼找 | 整張表讀完 | 用索引直接找到 |

## 一、先看它怎麼找

不要一變慢就加索引，先在查詢前面加 `EXPLAIN ANALYZE`，資料庫會真的執行一次，列出每一步花多久：

```sql
EXPLAIN ANALYZE
SELECT * FROM reviews
WHERE course = 'aws-saa' AND status = '公開'
ORDER BY created_at DESC
LIMIT 20;
```

結果很長，只看這幾行：

```
->  Parallel Seq Scan on reviews  (actual time=0.082..53.509 rows=107708.33 loops=3)
      Filter: ((course = 'aws-saa'::text) AND (status = '公開'::text))
      Rows Removed by Filter: 225626
Execution Time: 77.535 ms
```

關鍵字是 `Parallel Seq Scan`：為了 20 則評論，把 100 萬筆從頭讀到尾，花了 77.5 毫秒。一個人查還好，用 `pgbench` 模擬 10 個人同時查，大家互相搶，平均要等 381 毫秒。

## 二、加上索引

```sql
CREATE INDEX reviews_course_created_idx
ON reviews (course, created_at);
```

索引像書後面的索引頁。這裡先照課程分好，再照時間排，順序和查詢一樣：先指定課程，再要最新的。

![[db-2-02-index-scan.jpg]]

變成 `Index Scan Backward`，從最新的往回拿 20 筆就停，執行只要 0.046 毫秒。前後用同樣的查詢、人數和時間各量一次，才能說是索引的功勞。

**索引不是萬能的。** 搜尋內容中間的字：

```sql
SELECT * FROM reviews WHERE content LIKE '%架構圖%';
```

又回到整張表讀完，121 毫秒。這個索引只管課程和時間，幫不上內容搜尋。

## 三、索引的代價

每寫一筆評論，所有索引都要跟著更新。多加四個索引後，寫入從每秒 31,632 筆降到 27,842 筆，少了約 12%。評論表是 189 MB，加那四個索引之前，主鍵和剛才的索引已經占 52 MB。

## 四、加索引時，網站還在收評論

一般的 `CREATE INDEX` 建立期間，別人不能寫入這張表。我一邊建索引，一邊用應用程式的帳號送一則評論：

![[db-2-03-insert-waiting.jpg]]

左下角一直在等，最後花了 15.1 秒，等索引建完才寫進去。對使用者來說，就是按下送出後一直轉圈圈。

加上 `CONCURRENTLY` 再做一次：

```sql
CREATE INDEX CONCURRENTLY reviews_content_idx ON reviews (content);
```

![[db-2-04-insert-58ms.jpg]]

索引還在建，評論 58 毫秒就寫進去了。正式環境要用這種。要注意中途失敗會留下一個不能用的索引，得先刪掉再重建。

## 五、刪掉沒人用的索引

資料庫有記錄每個索引被用過幾次：

![[db-2-05-index-usage.jpg]]

有用的那個用了 61 萬多次，後來加的五個不是 0 次就是 1 次，全部刪掉。`reviews_pkey` 次數也少，但它是主鍵，負責保證編號不重複，不能刪。正式環境要觀察久一點，有些查詢一個月才跑一次。

## 我學到的

- 先看查詢計畫再動手，不要用猜的。
- 索引用寫入速度和空間換查詢速度，不是越多越好。
- 加索引這件事本身也會影響使用者，線上要用 `CONCURRENTLY`。

上一篇：[[08-database/01-setup-transaction-permission|01 開一座資料庫]]　下一篇：[[08-database/03-backup-and-restore|03 用備份救回來]]　回到系列：[[08-database/index|8. 資料庫課]]
