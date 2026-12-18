---
title: 5. 監控課：用 Prometheus 盯住網站
date: 2026-12-18
tags:
  - prometheus
  - 監控
---

跟著「服務監控的主流路線：Prometheus」的跟著打影片，替一個 nginx 網站接上整條監控路線：網站交出數字、exporter 翻譯、Prometheus 定時抓下來，最後在網站掛掉或流量暴增時自己喊出來。

照順序讀：

1. [[05-monitoring/01-nginx-status-and-exporter|01 讓網站自己報數字：狀態頁和 exporter]]（1-1、1-2）
2. [[05-monitoring/02-prometheus-scrape-and-rate|02 Prometheus 定時抓數字，用 rate 看出多忙]]（2-1、2-2）
3. [[05-monitoring/03-alert-rules|03 告警規則：網站掛了、流量暴增都會喊]]（3-1、3-2）

## 跟容器課的關係

[[04-container/05-web-service-and-checker|容器課 05]] 我自己用 curl 每 10 秒打一次 `/healthz`，算是土法煉鋼的監控。這門課換成業界主流的做法：數字有時間、能查詢、能畫圖，告警規則也寫成檔案。

## 這系列的練習環境

講義原本在 GitHub Codespaces 裡做。我的筆電 Docker Desktop 沒開 Windows 的虛擬機器平台，引擎起不來，所以跟容器課一樣，把每個動作寫成腳本放到 GitHub Actions 的 Ubuntu 機器上跑（Docker Engine 29.4.2），每一步的輸出都存下來對照，網頁用無頭瀏覽器截圖。指令完全一樣，換到 Codespaces 也能照打。
