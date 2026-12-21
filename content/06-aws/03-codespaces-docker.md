---
title: 03 Codespaces＋Docker：先在雲端開發機把網站跑起來
date: 2026-12-21
tags:
  - aws
  - docker
draft: true
---

> 對應影片：AWS 上雲實作 單元 3

上雲之前，先確定網站本身能用容器跑起來。這次不用自己的電腦，而是在 GitHub 對課程倉庫開一個 Codespace，瀏覽器裡就有 VS Code 和終端機。

```bash
docker build -t course-site .
docker run -d --name course-site -p 8080:80 course-site
```

Codespaces 會自動把 8080 埠轉成一個網址，打開就看得到課程頁。

## 我學到的

- **Codespaces 是雲端的開發機**：不必在自己電腦裝 Docker，換台電腦也能接著做。費用算在自己 GitHub 帳號的免費額度裡，閒置會自動停。
- **照片故意是破圖**：`.dockerignore` 不讓照片進映像。映像只放程式和網頁，照片這種常變動的內容放 S3，上線時再同步進來（第四、六章）。
- 跟 [[04-container/index|容器課]]一樣是 Dockerfile 打包；第六章 EC2 開機時跑的就是同一份。
