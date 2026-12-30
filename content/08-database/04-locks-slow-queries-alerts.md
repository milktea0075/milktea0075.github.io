---
title: 04 找出誰卡住資料庫，停掉時自動告警
date: 2026-12-28
tags:
  - postgresql
  - prometheus
  - 監控
draft: false
---

> 對應影片：6-1～7-1（動作 39～52）

使用者說「系統很慢」，可能是三種完全不同的狀況：有人卡住別人、某個查詢太耗資源，或是資料庫根本停了。這篇各做一次。

## 一、有人卡住別人

先製造問題。一個視窗開了交易、改了 1 號評論，然後忘記結束：

```sql
BEGIN;
UPDATE reviews SET status = '隱藏' WHERE id = 1;
```

這時應用程式也要改同一筆，就會一直等。用 `pg_blocking_pids` 找出是誰擋住誰：

![[db-4-01-blocking.jpg]]

等待的是 `cxcxc_app`，擋住它的是 62 號連線，狀態是 `idle in transaction`：交易開著，卻沒在做事。

要中斷的是**源頭**，不是正在等的人，不然下一個人來還是會卡：

```sql
SELECT pg_terminate_backend(62);
```

應用程式的更新馬上完成，不用重開整座資料庫。中斷會取消對方還沒完成的修改，所以動手前要先看清楚它在做什麼。

## 二、哪個查詢最耗資源

`pg_stat_statements` 會把所有查詢記成一本帳。它要在資料庫啟動時載入，所以要改 compose 再重開一次：

```yaml
    command: postgres -c shared_preload_libraries=pg_stat_statements
```

製造兩種流量後，依總耗時排序：

![[db-4-02-total-time.jpg]]

| 查詢 | 次數 | 單次 | 總共 | 怎麼改 |
|---|---|---|---|---|
| 最新 20 則評論 | 583,149 | 0.02 毫秒 | 10,707 毫秒 | 減少次數，例如把結果暫存一段時間 |
| 關鍵字搜尋 | 5 | 84.65 毫秒 | 423 毫秒 | 改查詢方式或換適合的索引 |

單看一次，關鍵字搜尋慢了幾千倍；看總共，最耗資源的反而是很快的那一個，因為它跑了 58 萬次。只看「哪個慢」會改錯地方。

## 三、資料庫停了，要自己知道

做法和[[05-monitoring/03-alert-rules|監控課的告警規則]]一樣，只是中間的翻譯換成 postgres-exporter：它用 SQL 去問資料庫的狀態，轉成 Prometheus 看得懂的數字。它登入用的是另一個帳號，只能看狀態，看不到評論內容。

```yaml
groups:
  - name: cxcxc-db
    rules:
      - alert: CxcxcDbDown
        expr: pg_up == 0
        for: 30s
```

`pg_up` 是 0，代表 exporter 還活著，但連不到資料庫。等 30 秒是為了避開短暫重開。

把資料庫停掉，約 6 秒後變成 PENDING，代表發現了，還在觀察：

![[db-4-03-pending.jpg]]

停掉後約 35 秒，變成 FIRING，正式告警：

![[db-4-04-firing.jpg]]

重新啟動資料庫，約 7 秒就回到 INACTIVE。這次只做到 Prometheus 畫面上的告警，還沒有接到信箱或通訊軟體。

最後用 `docker compose down` 收工。不要加 `-v`，加了會把資料卷一起刪掉。

## 我學到的

- 「很慢」要先分清楚是被卡住、查詢太重，還是服務停了。
- 找最耗資源的查詢，要看次數乘上單次時間。
- 告警要等一下再響，但也要確認它真的會響、恢復後真的會停。

上一篇：[[08-database/03-backup-and-restore|03 用備份救回來]]　下一篇：[[08-database/05-rds-private-database|05 把資料庫搬上 AWS]]　回到系列：[[08-database/index|8. 資料庫課]]
