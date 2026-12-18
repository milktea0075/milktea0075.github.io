---
title: 02 Prometheus 定時抓數字，用 rate 看出多忙
date: 2026-12-18
tags:
  - prometheus
  - promql
  - 監控
draft: false
---

> 對應影片：監控課 2-1、2-2（動作 11～19）

9113 上的數字只有「這一秒」。要知道網站最近怎麼樣，得有人定時去抓、連同時間存起來，這就是 Prometheus 的工作。

## 一、告訴 Prometheus：抓誰、多久抓一次

新增 `prometheus/prometheus.yml`：

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

scrape_configs:
  - job_name: cxcxc-web
    static_configs:
      - targets: ["cxcxc-exporter:9113"]
```

- `scrape_interval`：多久抓一次。實務常見 15 秒，練習調成 5 秒才不用乾等。
- `evaluation_interval`：多久檢查一次告警規則，下一篇才用到。
- `job_name`：之後每個數字都會帶著 `job="cxcxc-web"`，監控很多網站時靠它分辨。
- `targets` 只寫到埠號，Prometheus 會自己補上 `/metrics`。

設定寫成文字檔的好處是能放進 Git，換台機器一模一樣重建。

## 二、把 Prometheus 加進同一組

```yaml
  cxcxc-prometheus:
    image: prom/prometheus:v3.5.0
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus:/etc/prometheus:ro
```

Prometheus 啟動時會去 `/etc/prometheus` 找設定，所以把整個資料夾掛過去。`up -d` 之後 `ps` 列出三個容器，全部 Up。

## 三、先確認真的抓到了

設定寫好不代表抓得到。打開 9090，Status → Target health：

![[monitoring-2-1-targets.png]]

`1 / 1 up`、State 是 UP，後面查到的數字才可信。如果是 DOWN，這頁會寫錯在哪，通常是縮排或 targets 打錯。

## 四、用查詢問問題

在 Query 頁打式子、按 Execute：

| 問題 | 查詢 | 我查到的 |
|---|---|---|
| 網站活著嗎？ | `nginx_up` | 1 |
| 總共來過多少請求？ | `nginx_http_requests_total` | 31，再按一次變 33 |
| 現在每秒幾個請求？ | `rate(nginx_http_requests_total[1m])` | 約 0.2 |

累計數**只會變大**，說得出「總共」，說不出「現在忙不忙」。`rate(...[1m])` 會拿最近一分鐘頭尾的累計數相減、除以秒數，得到平均每秒幾個請求。

沒人逛網站為什麼還有 0.2？因為 Prometheus 每 5 秒抓一次，exporter 每次都去讀狀態頁，也算一個請求：一分鐘 12 次 ÷ 60 秒 = 0.2。這個數字跟設定對得起來，反而讓我更相信它。

## 五、畫成圖，看曲線跳起來

切到 Graph、範圍調成 15m，是一條貼著 0.2 的平線。我連續連網站 15 次，再按 Execute：

![[monitoring-2-2-graph.png]]

曲線跳到約 0.47，一分鐘後才降回 0.2。因為 rate 看的是最近一分鐘的平均，那陣流量要整個離開這一分鐘，曲線才會回來。

## 這一篇的重點

- `prometheus.yml` 寫清楚抓誰、多久抓一次；先看 Target health 是 UP
- 累計數（counter）要配 `rate` 才看得出現在多忙
- rate 有「一分鐘的尾巴」，流量過去後曲線會慢慢降

上一篇：[[05-monitoring/01-nginx-status-and-exporter|01 讓網站自己報數字]]　下一篇：[[05-monitoring/03-alert-rules|03 告警規則]]　回到系列：[[05-monitoring/index|5. 監控課]]
