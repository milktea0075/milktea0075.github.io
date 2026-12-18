---
title: 03 告警規則：網站掛了、流量暴增都會喊
date: 2026-12-18
tags:
  - prometheus
  - 告警
  - 監控
draft: false
---

> 對應影片：監控課 3-1、3-2（動作 20～29）

有圖還不夠，總不能一直盯著。這篇讓 Prometheus 自己判斷「出事了」，在使用者發現之前先喊出來。

## 一、把「網站掛了」寫成規則

怎樣算掛了？exporter 讀不到狀態頁，`nginx_up` 會變 0。新增 `prometheus/alert-rules.yml`：

```yaml
groups:
  - name: cxcxc-web
    rules:
      - alert: CxcxcWebDown
        expr: nginx_up == 0
        for: 30s
        annotations:
          summary: cxcxc-web 網站沒有回應
```

- `expr` 就是 Query 頁能查的式子，**查得到東西就代表條件成立**。
- `for: 30s`：要持續 30 秒才算數。只閃一下就喊，大家很快就不理告警了。

Prometheus 只讀 `prometheus.yml`，所以還要在裡面加 `rule_files: [alert-rules.yml]`，再 `docker compose restart cxcxc-prometheus`。這次只改了掛進去的檔案，restart 就夠，之前抓的數字也還在。Alerts 頁會看到 `INACTIVE (1)`：規則在、目前沒事。

## 二、故意把網站停掉

```
docker compose stop cxcxc-web
```

我每 2 秒記一次告警狀態：

| 停掉後 | 狀態 |
|---|---|
| 7 秒 | Pending（黃色：條件成立，正在等滿 30 秒） |
| 38 秒 | Firing（紅色：正式喊出來） |

![[monitoring-3-1-pending.png]]

![[monitoring-3-1-firing.png]]

`docker compose start cxcxc-web` 之後，大約 6 秒就回到 Inactive。要記得：**告警只會喊，不會修**，停掉的網站要有人去救。

第一次跑的時候我錯過了 Pending。原因是截圖程式設成「網頁完全沒有連線才拍」，Prometheus 的網頁會一直更新，每張圖都要等 30 秒逾時，拍到時已經 Firing 了。改成載入完就拍、每 2 秒記一次狀態，才把三個階段都記下來。

## 三、第二條規則：流量暴增

平常每秒約 0.2 個請求，門檻設 5：平常碰不到，真的暴增一定超過。

```yaml
      - alert: CxcxcTrafficSpike
        expr: rate(nginx_http_requests_total[1m]) > 5
        for: 30s
        annotations:
          summary: cxcxc-web 每秒請求數超過 5
```

restart 之後變成 `INACTIVE (2)`。接著用一行迴圈不停連網站：

```
while true; do curl -s -o /dev/null localhost:8080; done
```

`-s -o /dev/null` 是不顯示進度、把網頁丟掉，所以終端機看起來像卡住，這是正常的。

![[monitoring-3-2-spike.png]]

曲線從 0.2 一路衝到每秒約 222 個請求（雲端機器跑得比講義實測的一百多還快）。告警 16 秒後就 Pending，再等滿 30 秒變 Firing，群組顯示 `FIRING (1)`、`INACTIVE (1)`：

![[monitoring-3-2-pending.png]]

按 Ctrl+C 停掉迴圈後，rate 慢慢降回 0.2，告警也回到 Inactive。

## 四、延伸練習：我試了三題

| 試什麼 | 結果 | 學到 |
|---|---|---|
| 流量門檻從 5 改成 1，每秒連約 3 次 | 21 秒 Pending、51 秒 Firing | 門檻太低，一點正常流量就會吵 |
| 網站掛掉的 `for` 從 30s 改成 10s | 4 秒 Pending、15 秒 Firing | 快是快，但重開一下、閃一下也會被喊 |
| 查 `nginx_connections_active` 再跑迴圈 | 一直是 1 | curl 一次只開一條連線、用完就關，要很多人同時連才會變大 |

試完都改回原本的 5 和 30s。

## 五、收工

```
docker compose down
```

三個容器和 `cxcxc_default` 網路一起刪掉。設定檔都留在資料夾，下次 `up -d` 就一模一樣開回來。最後我把四份檔案跟範本的完整版逐行比對，內容一致。

## 這一篇的重點

- 告警規則就是「查得到東西就喊」的查詢，加上 `for` 避免一閃而過
- 告警三階段：Inactive → Pending → Firing，恢復後自己回到 Inactive
- 門檻和 `for` 都是取捨：太敏感會被忽略，太遲鈍會晚發現

上一篇：[[05-monitoring/02-prometheus-scrape-and-rate|02 Prometheus 定時抓數字]]　回到系列：[[05-monitoring/index|5. 監控課]]
