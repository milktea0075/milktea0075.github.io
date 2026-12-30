---
title: 8. 資料庫課：PostgreSQL 與 Amazon RDS
date: 2026-12-28
tags:
  - postgresql
  - rds
  - 資料庫
draft: false
---

跟著「資料庫維運的主流路線：PostgreSQL」的跟著打影片，用 docker compose 開一座存放網站評論的資料庫，從建表、權限、索引、備份，一路做到資料庫停掉會自己告警。

照順序讀。

## 自己管：PostgreSQL

1. [[08-database/01-setup-transaction-permission|01 開一座資料庫：資料不會掉、改錯能反悔、程式刪不了表]]（1-1～3-2）
2. [[08-database/02-index-and-benchmark|02 用索引加快查詢：從 381 毫秒到 0.16 毫秒]]（4-1、4-2）
3. [[08-database/03-backup-and-restore|03 資料表被刪掉，用備份救回來]]（5-1、5-2）
4. [[08-database/04-locks-slow-queries-alerts|04 找出誰卡住資料庫，停掉時自動告警]]（6-1～7-1）

## 交給雲端：Amazon RDS

同樣的評論資料搬到 AWS，看哪些事 RDS 會代勞，哪些還是要自己顧。

5. [[08-database/05-rds-private-database|05 把資料庫搬上 AWS：外面連不進來，帳號只給需要的權限]]（RDS 1-1～3-2）
6. [[08-database/06-rds-insights-index-lock|06 用 Database Insights 找出慢查詢和鎖]]（RDS 4-1、4-2）
7. [[08-database/07-rds-restore-switch|07 回到刪除前一刻，再換回原本的位址]]（RDS 5-1、5-2）
8. [[08-database/08-rds-metrics-replica-cleanup|08 看懂監控指標、加一座唯讀複本，最後關掉]]（RDS 6-1～8-1）

## 這系列的練習環境

01～04：開倉庫、啟動資料庫和 pgAdmin 在 GitHub Codespaces 完成；之後的步驟換到另一台 4 核心的 Docker 環境，用同一份 `compose.yaml` 做完。文章裡的數字都是那台機器實際量到的，換一台會不一樣，看前後差多少就好。資料是隨機組出來的練習評論，不是真的學員留言。

05～08：在 AWS 雪梨區做，資料庫是 RDS for PostgreSQL 18.7，規格 `db.t4g.micro`，單一可用區。做完當天全部刪掉。

## 跟前面系列的關係

compose、資料卷和健康檢查在[[04-container/index|容器課]]用過，Prometheus 和告警規則在[[05-monitoring/index|監控課]]寫過，這次把它們用在資料庫上。
