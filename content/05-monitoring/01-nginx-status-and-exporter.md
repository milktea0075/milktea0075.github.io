---
title: 01 讓網站自己報數字：狀態頁和 exporter
date: 2026-12-18
tags:
  - prometheus
  - nginx
  - 監控
draft: false
---

> 對應影片：監控課 1-1、1-2（動作 01～10）

要監控一個網站，第一步不是裝監控，而是讓網站**交出數字**。這篇先把網站開起來，再讓它開一個只給內部看的狀態頁，最後接一個翻譯員，把數字轉成 Prometheus 看得懂的格式。

## 一、先看懂網站怎麼被開起來

練習範本的 `compose.yaml` 一開始只有一個服務 `cxcxc-web`（nginx）。監控之前先讀懂四件事：

| 設定 | 跟監控的關係 |
|---|---|
| `name: cxcxc` | 之後加的監控服務都在同一組，網路叫 `cxcxc_default`，彼此用名字找得到 |
| `image: nginx:1.30.9-alpine` | 版本鎖死，出事查得到是哪一版 |
| `ports: "8080:80"` | 訪客從主機 8080 進來，接到容器的 80 |
| `volumes: ...:ro` | 設定檔留在自己資料夾，掛進去唯讀；改設定不用重做映像檔 |

```
docker compose up -d
docker compose ps
```

`ps` 看到 `cxcxc-cxcxc-web-1` 是 Up、`8080->80`。但**容器在跑不等於訪客看得到**，所以還要從訪客的角度打開 8080 一次（我用 curl 拿到 `HTTP 200`）。

## 二、開一個只給內部看的狀態頁

nginx 本身就能報「目前幾個連線、總共收了幾個請求」，叫 `stub_status`。這些數字不該給訪客看，所以開在另一個埠 8081：

```nginx
server {
    listen 8081;
    location /stub_status {
        stub_status;
    }
}
```

`compose.yaml` 的 `ports` 也要多一行 `"8081:8081"`。這裡有個小陷阱：**改了 ports 要用 `up -d`**，Docker 才會重建容器（輸出寫 Recreated）；只打 `restart` 是重開舊容器，8081 不會出現。

打開 `localhost:8081/stub_status`，只有短短四行：

![[monitoring-1-2-stub-status.png]]

`server accepts handled requests` 底下第三個數字，就是到目前為止的請求數。

## 三、exporter：把 nginx 的話翻成 Prometheus 的話

Prometheus 只讀得懂自己規定的格式（一行一個「名稱 數字」）。nginx 官方做好了翻譯工具 `nginx-prometheus-exporter`，只要告訴它狀態頁在哪：

```yaml
  cxcxc-exporter:
    image: nginx/nginx-prometheus-exporter:1.5.1
    environment:
      SCRAPE_URI: http://cxcxc-web:8081/stub_status
    ports:
      - "9113:9113"
    depends_on:
      - cxcxc-web
```

- **environment** 是啟動時交給容器的設定。同一個映像檔，換個網址就能讀別的網站。
- 網址寫 `cxcxc-web`，不是 `localhost`。這就是容器課學到的：容器裡的 localhost 是它自己，同一組服務要用**服務名稱**找對方。

再 `up -d` 一次，這次只有 exporter 是新開的，網站那行寫 Running，沒被重建。加監控不能讓網站停下來。

## 四、認得兩個最重要的數字

打開 `localhost:9113/metrics`，在一堆說明裡找這兩行：

```
nginx_http_requests_total 2
nginx_up 1
```

| 名稱 | 意思 |
|---|---|
| `nginx_up` | exporter 讀得到狀態頁就是 1，讀不到是 0，等於「網站活著嗎」 |
| `nginx_http_requests_total` | 累計請求數，就是狀態頁第三個數字 |

我自己當訪客連了 5 次，請求數從 3 變成 9。多出來的 1 是 exporter 自己去讀狀態頁那一次，所以就算沒人逛網站，這個數字也會慢慢長。

## 這一篇的重點

- 監控的第一步是讓服務交出數字；內部數字開在訪客碰不到的埠
- 改了 ports 要 `up -d` 重建，`restart` 不夠
- exporter 負責翻譯，用環境變數告訴它去哪裡讀；容器之間用服務名稱

下一篇：[[05-monitoring/02-prometheus-scrape-and-rate|02 Prometheus 定時抓數字，用 rate 看出多忙]]　回到系列：[[05-monitoring/index|5. 監控課]]
