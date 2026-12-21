---
title: 07 CloudWatch 與 SNS：網站出事會有人知道
date: 2026-12-21
tags:
  - aws
  - 監控
draft: false
---

> 對應影片：AWS 上雲實作 單元 7

網站上線後要有人盯。這章接了三種監控，全部把通知送到同一個 SNS 主題，再寄到信箱：

1. **CPU 警示**：CPU 超過 80% 就通知。
2. **狀態檢查警示**：機器的系統或執行個體檢查失敗就通知。
3. **金絲雀（Synthetics canary）**：每 5 分鐘從雪梨開一次瀏覽器去打網站，模擬真的使用者。

最後故意把 CPU 吃滿，確認警示真的會寄信。

## 實作步驟

**通知管道**

1. SNS →「主題」→「建立主題」，類型選「標準」，名稱 course-site-alarms。

![[aws-7-01-topic.jpg]]

2. 主題裡「建立訂閱」，通訊協定 Email，端點填自己信箱。
3. 去信箱點「Confirm subscription」，回 SNS「訂閱」頁按重新整理，狀態要變成「已確認」。

**主機警示**

4. CloudWatch →「警示」→「建立警示」→ 選取指標 EC2 → 每個執行個體指標 → course-site-web 的 `CPUUtilization`。
5. 統計「平均」、期間 5 分鐘，條件「大於 80」；動作選「警示中」時通知 course-site-alarms，命名 course-site-cpu-high。

![[aws-7-05-cpu-threshold.jpg]]

6. 同樣方式再建一個 `StatusCheckFailed` ≥ 1 的警示，命名 course-site-status-check。（剛開機幾分鐘內可能還找不到這個指標，稍等就好。）

**從外面看：金絲雀**

7. CloudWatch → Application Signals →「Synthetics 金絲雀」→ 建立，藍圖選「活動訊號監控」，網址填課程頁。
8. 排程每 5 分鐘、只勾 Chrome；「警示」區勾選建立成功率警示並通知 course-site-alarms。

![[aws-7-09-canary-schedule.jpg]]

9. 建好後三個警示都應該是「好」。

![[aws-7-14-three-alarms.jpg]]

**故意讓 CPU 爆掉**

10. 用 EC2 Instance Connect 連上機器，執行：

```bash
timeout 600 yes > /dev/null &
timeout 600 yes > /dev/null &
top    # 看兩個 yes 各吃快 100% CPU，按 q 離開
```

11. 約 5～10 分鐘後，course-site-cpu-high 變成「警示中」，信箱收到 ALARM 信。

![[aws-7-18-alarm-email.jpg]]

## 我學到的

- **指標 → 警示 → 通知**是三件不同的事：CloudWatch 收數字，警示看門檻，SNS 負責把訊息送到人手上。
- **從裡面看 vs 從外面看**：主機狀態正常，不代表使用者連得到；金絲雀補上「外面看」這一塊。
- **Email 訂閱要先點確認信**，不然警示響了也收不到。
- 和 [[05-monitoring/index|監控課]]自己架 Prometheus 比，雲端內建的不用自己顧伺服器，但每個金絲雀、每個警示都要算錢。
