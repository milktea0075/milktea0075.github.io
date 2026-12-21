---
title: 08 CloudWatch Agent：把網站日誌送上雲端
date: 2026-12-21
tags:
  - aws
  - 監控
  - 日誌
draft: false
---

> 對應影片：AWS 上雲實作 單元 8

上一章的指標只看得到機器外面，例如 CPU。記憶體用量、磁碟和網站自己的存取日誌，要在機器裡裝 CloudWatch Agent 才送得上來。

我做的事：

- 給 EC2 的角色多掛一個 CloudWatch Agent 用的政策，再用課程倉庫的腳本裝好 Agent。
- 故意打幾個不存在的網址製造 404，nginx 的存取日誌（JSON 格式）就出現在 CloudWatch Logs。
- 用 Logs Insights 依網址統計 4xx 的次數。
- 做一個**指標篩選**：日誌裡 `status >= 400` 的每一行算 1，變成一個新指標，再對它設警示（5 分鐘內 5 次以上就通知）。
- 在 CWAgent 指標裡看到記憶體使用率，大約 35%。

## 我學到的

- **日誌也能變成指標**：一旦變成數字，就能像 CPU 一樣畫圖、設警示。
- **JSON 日誌比純文字好查**：欄位直接用 `$.status` 取，不用寫正規表示式。
