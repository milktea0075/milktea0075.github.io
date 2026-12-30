---
title: 06 用 Database Insights 找出慢查詢和鎖
date: 2026-12-30
tags:
  - rds
  - postgresql
  - 監控
draft: false
---

> 對應單元：Amazon RDS 4-1、4-2

網頁變慢時，第一個念頭常常是「換大一點的機器」。這篇用同一台最小的 `db.t4g.micro`，先找出是哪個查詢在拖，再決定要不要花錢。

## 一、10 個人看評論，每人等 11.5 秒

用 `pgbench` 模擬 10 個人同時看某門課最新的 20 則評論，連續 2 分鐘。平均等 11.5 秒，整座資料庫每秒處理不到 1 次。

打開 Database Insights，長條超過虛線。虛線是 vCPU 數量，這台是 2，超過代表有人在排隊：

![[rds-6-01-load-before.jpg]]

往下看熱門 SQL，最花時間的就是那個查詢。它沒有索引可以用，每次都要把 100 萬筆翻一遍。

## 二、加一個索引

```sql
CREATE INDEX CONCURRENTLY reviews_course_created_idx
  ON reviews (course, created_at);
```

`CONCURRENTLY` 讓網站在建索引時還能寫評論，代價是建得比較慢，這次花 23.9 秒。

| | 加索引前 | 加索引後 |
|---|---|---|
| 平均等待 | 11,517.5 毫秒 | 1.5 毫秒 |
| 每秒完成 | 0.87 次 | 6,549 次 |
| 2 分鐘完成 | 114 次 | 781,887 次 |

![[rds-6-02-bench-after.jpg]]

規格沒有換，也沒有多花錢。

## 三、評論送不出去，是誰卡住

另一種「慢」和 CPU 無關。一個視窗開了交易、改了 1 號評論，忘記結束；網站要改同一筆，就一直等。

Database Insights 看得到等待類型 `Lock:transactionid`，所以知道是在等鎖：

![[rds-6-03-lock.jpg]]

但它沒有說是誰擋住的，這要自己問資料庫：

```sql
SELECT a.pid AS waiting, b.pid AS blocking, b.usename, b.state
FROM pg_stat_activity a
JOIN pg_stat_activity b ON b.pid = ANY(pg_blocking_pids(a.pid));
```

![[rds-6-04-blocking.jpg]]

源頭是一條 `idle in transaction` 的連線：交易開著，卻沒在做事。用 `pg_terminate_backend` 中斷它，網站那邊的更新馬上完成。

## 我學到的

- 先找最花時間的查詢，再談換機器。
- 監控畫面會告訴你「在等什麼」，不一定會告訴你「在等誰」。
- 中斷連線會取消它沒完成的修改，動手前先確認它在做什麼。

上一篇：[[08-database/05-rds-private-database|05 把資料庫搬上 AWS]]　下一篇：[[08-database/07-rds-restore-switch|07 回到刪除前一刻，再換回原本的位址]]
