---
title: 4. 容器課：從拉取到交付
date: 2026-12-17
tags:
  - docker
  - 學習筆記
---

跟著「從拉取到交付：容器指令講義」的跟著打影片，把一個 Quartz 部落格從「別人做好的 Node 環境」一路變成「自己的映像檔」，再交給同事一行指令跑起來。

照順序讀：

1. [[04-container/01-images-and-containers|01 映像檔與容器：拉下來、跑起來、收乾淨]]（1-1、1-2）
2. [[04-container/02-logs-exec-volumes|02 看紀錄、進容器、把資料掛出來]]（2-1、2-2）
3. [[04-container/03-dockerfile-and-slim|03 寫 Dockerfile，再把映像檔瘦身]]（3-1、3-2）
4. [[04-container/04-registry-and-compose|04 推上映像倉庫，改用 compose 管理]]（4-1、4-2）
5. [[04-container/05-web-service-and-checker|05 自己寫 Dockerfile，再讓兩個服務用名字找到對方]]（5-1～5-3）

延伸：上線前先檢查安不安全

- [[04-container/06-trivy-security-scan|06 上線前資安檢查：用 Trivy 把 66 個漏洞修到 0]]

## 這系列的練習環境

講義原本是在 GitHub Codespaces 裡做。我這次是把同樣的指令寫成一支腳本，放到 GitHub Actions 的 Ubuntu 雲端機器上跑（Docker Engine 29.4.2），每一步的輸出都存下來對照。需要瀏覽器的步驟改用 `curl` 和無頭瀏覽器截圖。指令本身完全一樣，換到 Codespaces 或自己電腦上的 Docker Desktop 都能照打。
