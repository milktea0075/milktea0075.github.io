---
title: 01 開一座資料庫：資料不會掉、改錯能反悔、程式刪不了表
date: 2026-12-28
tags:
  - postgresql
  - docker
  - 資料庫
draft: false
---

> 對應影片：1-1～3-2（動作 01～18）

網站要開始收評論，需要一座資料庫。開起來很快，難的是後面三件事：容器重建資料不能掉、改錯了要能反悔、程式出錯時不能把整張表刪掉。

## 一、用 compose 開資料庫

```yaml
services:
  cxcxc-db:
    image: postgres:18.7
    environment:
      POSTGRES_DB: reviews
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d reviews"]
      interval: 5s
```

這幾行各擋一個問題：

- **版本寫死 18.7**：不寫版本，哪天重建可能換成別的大版本，舊資料檔不一定打得開。
- **密碼寫成變數**：真正的值放在 `.env`，而 `.env` 被 `.gitignore` 擋住，不會進 Git。
- **資料放資料卷**：容器刪掉，資料還在。
- **健康檢查**：`Up` 只代表程式在跑，`healthy` 才代表真的能連。

`docker compose up -d` 之後，等 `docker compose ps` 出現 `healthy` 就完成了。

## 二、主機不要填 localhost

再開一個 pgAdmin（網頁版的資料庫工具）去連它。這裡最容易填錯的是主機：對 pgAdmin 來說，`localhost` 是它自己的容器，不是資料庫。要填 compose 裡的服務名稱 `cxcxc-db`。

從另一個容器連進去，也順便證明這份連線資訊交給別人是能用的。連上後第一件事是確認自己在哪裡、是誰：

```sql
SELECT current_database(), current_user, version();
```

## 三、規則寫在表上

```sql
CREATE TABLE reviews (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  course text NOT NULL,
  reviewer text NOT NULL,
  content text NOT NULL,
  source text NOT NULL DEFAULT '官網留言',
  status text NOT NULL DEFAULT '待審核'
    CHECK (status IN ('待審核', '公開', '隱藏')),
  created_at timestamptz NOT NULL DEFAULT now()
);
```

檢查如果只寫在程式裡，換一支程式就可能繞過。寫在表上，不管誰寫入都要遵守：不能空白、狀態只能是三種之一、新評論自動是「待審核」。

## 四、忘了寫條件，還能反悔

`DELETE` 忘了寫 `WHERE`，會把整張表清空。先用 `BEGIN` 開始一個交易，確認之前都不算數：

```sql
BEGIN;
DELETE FROM reviews;
SELECT count(*) FROM reviews;   -- 0
```

![[db-1-01-delete-in-transaction.jpg]]

三筆評論變成 0 筆。發現不對，`ROLLBACK` 取消：

![[db-1-02-rollback.jpg]]

三筆都回來了。如果已經 `COMMIT`，就只能靠[[08-database/03-backup-and-restore|備份]]。

接著把資料庫容器刪掉再重開，評論還是三筆，剛才改成「公開」的那一筆也沒有變回去。資料確實在資料卷裡，不在容器裡。

## 五、程式用自己的帳號

程式不要直接用 `postgres` 這個最高權限帳號。另外開一個，只給它做事需要的權限：

```sql
GRANT SELECT, INSERT, UPDATE ON reviews TO cxcxc_app;
```

沒有給刪除。不要的評論改成「隱藏」就好，紀錄還在。

權限對不對，要測**不該成功的事**。用這個帳號新增評論，成功；再用它刪表：

![[db-1-03-drop-denied.jpg]]

`must be owner of table reviews`，被擋下來就是對的。

## 我學到的

- 容器可以隨時刪掉重來，前提是資料放在資料卷。
- 改重要資料先 `BEGIN`，看過結果再 `COMMIT`。
- 測權限要測會不會被擋，只測成功的情況看不出給太多。

下一篇：[[08-database/02-index-and-benchmark|02 用索引加快查詢]]　回到系列：[[08-database/index|8. 資料庫課]]
