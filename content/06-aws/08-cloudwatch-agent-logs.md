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

## 實作步驟

1. IAM → 角色 course-site-role →「新增許可」→ 連接 `CloudWatchAgentServerPolicy`（現在共兩個政策）。
2. EC2 Instance Connect 連上機器，執行課程倉庫的安裝腳本：

```bash
cd /srv/course-site
sudo bash aws/setup-cloudwatch-agent.sh
```

看到 `"status": "running"`、`"configstatus": "configured"` 就成功了。

![[aws-8-02-agent-running.jpg]]

3. 製造幾筆紀錄：

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://localhost/no-such-page   # 404，跑三次
curl -s -o /dev/null -w '%{http_code}\n' http://localhost/aws-saa.html   # 200
sudo tail -2 /var/log/course-site/access.json                           # 每行是一筆 JSON
```

4. CloudWatch →「日誌群組」，出現 `course-site/nginx-access` 和 `course-site/nginx-error`。
5. 「Logs Insights」選 nginx-access，在查詢後面加上：

```
| filter status >= 400 | stats count(*) as errors by uri, status
```

![[aws-8-05-insights.jpg]]

6. 回到 nginx-access 日誌群組 →「指標篩選條件」→ 建立：模式 `{ $.status >= 400 }`，命名空間 course-site、指標 HTTP4xxErrors、值 1、預設值 0。

![[aws-8-07-metric-details.jpg]]

7. 對這個新指標建警示：統計「總和」、5 分鐘、≥ 5，通知 course-site-alarms。用 `for` 迴圈打 10 次錯誤網址就能測。
8. 「指標」→ CWAgent 命名空間，可以看到 `mem_used_percent`（記憶體使用率）。

![[aws-8-12-mem-metric.jpg]]

## 我學到的

- **日誌也能變成指標**：一旦變成數字，就能像 CPU 一樣畫圖、設警示。
- **JSON 日誌比純文字好查**：欄位直接用 `$.status` 取，不用寫正規表示式。
