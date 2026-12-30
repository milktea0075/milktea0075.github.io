---
title: 6. AWS 上雲：把課程網站搬上雲
date: 2026-12-21
tags:
  - aws
  - 雲端
---

跟著「企業新事業部上雲」的主控台實作影片，在新版 AWS 專案帳號裡，從開一本帳本開始，一路把課程網站放上 EC2、接上監控，最後練習網站出事時怎麼查、做完怎麼把資源清乾淨。全部在 AWS 主控台裡點，區域都是雪梨（ap-southeast-2）。

照順序讀：

1. [[06-aws/01-project-and-budget|01 建立專案：新事業部先拿到自己的帳本]]（單元 1）
2. [[06-aws/02-invite-members|02 邀請成員：讓同事進到同一個專案]]（單元 2）
3. [[06-aws/03-codespaces-docker|03 Codespaces＋Docker：先在雲端開發機把網站跑起來]]（單元 3）
4. [[06-aws/04-s3-photos|04 S3：課堂照片放進私有儲存桶]]（單元 4）
5. [[06-aws/05-vpc-network|05 VPC：替網站圍出自己的網路]]（單元 5）
6. [[06-aws/06-ec2-website|06 EC2：把課程網站開起來]]（單元 6）
7. [[06-aws/07-cloudwatch-sns|07 CloudWatch 與 SNS：網站出事會有人知道]]（單元 7）
8. [[06-aws/08-cloudwatch-agent-logs|08 CloudWatch Agent：把網站日誌送上雲端]]（單元 8）
9. [[06-aws/09-incident-investigation|09 事故調查：網站突然連不上，是誰改了什麼]]（單元 9）

延伸：把前面用滑鼠點出來的環境改寫成範本，再讓部落格自己上線

- [[06-aws/11-cloudformation|11 CloudFormation：把整套環境寫成一份檔案]]
- [[06-aws/12-cicd-pipeline|12 CI/CD：文章推上去，網站自己更新]]

## 跟前面系列的關係

[[05-monitoring/index|監控課]]是自己架 Prometheus 盯網站；這個系列換成雲端內建的監控（CloudWatch），比較兩條路各自要顧什麼。[[04-container/index|容器課]]學的 Dockerfile，到第三章會再用一次，網站最後也是用容器跑在 EC2 上。
